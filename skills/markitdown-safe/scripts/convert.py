"""Local DOCX/XLSX/PDF MarkItDown adapter with separate PDF runtime. Linux seccomp is required."""
import argparse
import ctypes
import errno
import io
import importlib.metadata
import re
import resource
import os
from pathlib import Path
import stat
import subprocess
import sys
import zipfile

MAX_INPUT = 20 * 1024 * 1024
MAX_EXPANDED = 100 * 1024 * 1024
MAX_OUTPUT = 16 * 1024 * 1024
FORMATS = {".docx": "word/document.xml", ".xlsx": "xl/workbook.xml"}
SUPPORTED = {*FORMATS, ".pdf"}
PDF_MAX_INPUT = 10 * 1024 * 1024
PDF_TIMEOUT = 35
PDF_CPU_SECONDS = 20
PDF_MAX_AS = 2 * 1024 * 1024 * 1024

def isolate():
    # Fail closed: network syscalls and child execution blocked at kernel level.
    if sys.platform != "linux":
        raise RuntimeError("此執行環境未驗證 Linux seccomp；停止轉換")
    lib = ctypes.CDLL("libseccomp.so.2", use_errno=True)
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_syscall_resolve_name.restype = ctypes.c_int
    lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_rule_add.restype = ctypes.c_int
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    lib.seccomp_load.restype = ctypes.c_int
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    ctx = lib.seccomp_init(0x7fff0000)
    if not ctx:
        raise RuntimeError("seccomp 初始化失敗")
    try:
        deny = 0x00050000 | errno.EPERM
        for name in ("socket", "socketpair", "connect", "bind", "listen", "accept", "accept4",
                     "sendto", "sendmsg", "sendmmsg", "execve", "execveat", "io_uring_setup"):
            nr = lib.seccomp_syscall_resolve_name(name.encode())
            if nr < 0 or lib.seccomp_rule_add(ctx, deny, nr, 0) != 0:
                raise RuntimeError("無法封鎖系統呼叫: " + name)
        if lib.seccomp_load(ctx) != 0:
            raise RuntimeError("無法啟用 seccomp")
    finally:
        lib.seccomp_release(ctx)
    # Secondary Python-level safeguard; no external calls or executable helpers.
    def audit(event, _args):
        if event.startswith("socket.") or event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
            raise PermissionError("外部網路與子程序已停用")
    sys.addaudithook(audit)

def preflight(data, ext):
    from defusedxml.ElementTree import fromstring
    if not data.startswith(b"PK\x03\x04"):
        raise ValueError("不是支援的 Office Open XML 檔案")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > 4000 or sum(i.file_size for i in entries) > MAX_EXPANDED:
            raise ValueError("壓縮檔超過安全處理限制")
        names = set()
        for item in entries:
            name = item.filename
            if name in names or name.startswith(("/", "\\")) or "\\" in name or ".." in name.split("/") or item.flag_bits & 1:
                raise ValueError("OOXML 路徑、重複項目或加密檔案不受支援")
            names.add(name)
            if item.file_size > MAX_INPUT or (item.file_size > 1024*1024 and item.file_size > 250 * max(item.compress_size, 1)):
                raise ValueError("壓縮項目超過安全限制")
            if stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError("拒絕符號連結")
            lower = name.lower()
            if any(s in lower for s in ("vbaproject", "externallinks/", "embeddings/", "activex/")):
                raise ValueError("拒絕巨集、外部工作表與嵌入式物件")
            if lower.endswith((".xml", ".rels")):
                root = fromstring(archive.read(item), forbid_dtd=True, forbid_entities=True, forbid_external=True)
                if lower.endswith(".rels"):
                    for rel in root:
                        mode = rel.attrib.get("TargetMode", "").lower()
                        target = rel.attrib.get("Target", "")
                        if mode == "external" or "://" in target or target.lower().startswith(("file:", "mailto:", "//", "\\\\")):
                            raise ValueError("拒絕外部 OOXML 關聯（含超連結）")
        if "[Content_Types].xml" not in names or FORMATS[ext] not in names:
            raise ValueError("副檔名和 OOXML 內容不一致")

def verify_runtime(ext):
    def norm(name):
        return re.sub(r"[-_.]+", "-", name).lower()
    lockfile = "requirements-pdf-linux-x86_64-py312.txt" if ext == ".pdf" else "requirements-linux-x86_64-py312.txt"
    lock = Path(__file__).resolve().parent.parent / "references" / lockfile
    expected = dict((norm(line.split("==")[0]), line.split("==")[1].split()[0])
                    for line in lock.read_text(encoding="utf-8").splitlines() if line.strip())
    actual = {norm(d.metadata["Name"]): d.version for d in importlib.metadata.distributions()}
    if set(actual) - set(expected) - {"pip", "setuptools"} or any(actual.get(n) != v for n, v in expected.items()):
        raise RuntimeError("套件版本或清單與稽核鎖檔不一致")

def worker(ext):
    isolate()
    if ext not in SUPPORTED:
        raise ValueError("僅支援 DOCX/XLSX/PDF")
    verify_runtime(ext)
    limit = PDF_MAX_INPUT if ext == ".pdf" else MAX_INPUT
    if ext == ".pdf":
        resource.setrlimit(resource.RLIMIT_CPU, (PDF_CPU_SECONDS, PDF_CPU_SECONDS + 1))
        resource.setrlimit(resource.RLIMIT_AS, (PDF_MAX_AS, PDF_MAX_AS))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    data = sys.stdin.buffer.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError("檔案超過格式大小限制或檔案空白")
    if ext == ".pdf":
        if not re.match(rb"%PDF-[12]\.[0-9]", data[:8]):
            raise ValueError("副檔名和 PDF 內容不一致")
    else:
        preflight(data, ext)
    from markitdown import MarkItDown, StreamInfo, PdfLimits, __version__
    from markitdown.converters import DocxConverter, XlsxConverter, PdfConverter
    if __version__ != "0.1.10":
        raise RuntimeError("MarkItDown 版本未經稽核")
    if ext == ".pdf":
        md = MarkItDown(enable_builtins=False, enable_plugins=False, pdf_limits=PdfLimits(
            max_input_bytes=PDF_MAX_INPUT, max_chars_per_page=50000,
            max_total_chars=500000, max_output_chars=500000))
        md.register_converter(PdfConverter())
    else:
        md = MarkItDown(enable_builtins=False, enable_plugins=False)
        md.register_converter(DocxConverter() if ext == ".docx" else XlsxConverter())
    result = md.convert_stream(io.BytesIO(data), stream_info=StreamInfo(extension=ext))
    output = result.markdown.encode("utf-8")
    if not output.strip() or len(output) > MAX_OUTPUT:
        raise ValueError("轉換結果空白或超過 16 MiB")
    sys.stdout.buffer.write(output)

def run():
    parser = argparse.ArgumentParser(description="只接受本機 DOCX/XLSX/PDF；網路與外掛停用")
    parser.add_argument("source")
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    if "://" in args.source or args.source.lower().startswith("file:"):
        raise ValueError("網址不受支援")
    source = Path(args.source)
    ext = source.suffix.lower()
    if ext not in SUPPORTED:
        raise ValueError("只支援 .docx/.xlsx/.pdf")
    if not source.is_file() or source.is_symlink():
        raise ValueError("請指定本機一般檔案（不接受符號連結）")
    target = Path(args.output) if args.output else source.with_suffix(".md")
    if target.suffix.lower() != ".md" or target.exists() or target.is_symlink():
        raise ValueError("輸出必須為尚不存在的 .md 檔")
    limit = PDF_MAX_INPUT if ext == ".pdf" else MAX_INPUT
    with source.open("rb") as f:
        data = f.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError("檔案超過格式大小限制或檔案空白")
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    process = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--worker", ext],
                             input=data, capture_output=True, timeout=PDF_TIMEOUT if ext == ".pdf" else 90, env=env, check=False)
    if process.returncode:
        raise RuntimeError("轉換未完成： " + process.stderr.decode("utf-8", errors="replace")[-1000:])
    if not process.stdout.strip() or len(process.stdout) > MAX_OUTPUT:
        raise RuntimeError("轉換結果不合法")
    with target.open("xb") as f:
        f.write(process.stdout)
    print(str(target))

if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "--worker":
            worker(sys.argv[2])
        else:
            run()
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, subprocess.TimeoutExpired) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
