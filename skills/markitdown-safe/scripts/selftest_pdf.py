"""Verify the isolated PDF adapter on a designated synthetic fixture with known text."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).resolve().with_name("convert.py")

def invoke(*args):
    return subprocess.run([sys.executable,"-I","-B",str(SCRIPT),*map(str,args)],capture_output=True,timeout=45)

def main():
    if len(sys.argv)<3:
        raise SystemExit("Usage: selftest_pdf.py synthetic.pdf expected-text [expected-text ...]")
    source=Path(sys.argv[1]); before=hashlib.sha256(source.read_bytes()).digest()
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td); target=folder/"output.md"
        r=invoke(source,"-o",target)
        assert r.returncode==0,r.stderr.decode()
        content=target.read_text(encoding="utf-8")
        assert all(t in content for t in sys.argv[2:]),content
        assert hashlib.sha256(source.read_bytes()).digest()==before
        digest=hashlib.sha256(target.read_bytes()).digest()
        assert invoke(source,"-o",target).returncode!=0
        assert hashlib.sha256(target.read_bytes()).digest()==digest
        bad=folder/"偽裝.pdf";bad.write_bytes(b"PK\x03\x04")
        assert invoke(bad).returncode!=0 and not bad.with_suffix(".md").exists()
        huge=folder/"超限.pdf";huge.write_bytes(b"%PDF-1.7\n"+b"0"*(10*1024*1024))
        assert invoke(huge).returncode!=0 and not huge.with_suffix(".md").exists()
        assert invoke("https://example.invalid/test.pdf").returncode!=0
        probe = f"import runpy,ctypes,errno; m=runpy.run_path({str(SCRIPT)!r}); m['isolate'](); libc=ctypes.CDLL(None,use_errno=True); assert libc.socket(2,1,0)==-1 and ctypes.get_errno()==errno.EPERM"
        r=subprocess.run([sys.executable,"-I","-B","-c",probe],capture_output=True,timeout=30)
        assert r.returncode==0,r.stderr.decode()
        print("PDF 繁體中文、來源/既有輸出 SHA-256、格式/大小/網址拒絕、核心 socket EPERM PASS")
if __name__=="__main__":
    main()
