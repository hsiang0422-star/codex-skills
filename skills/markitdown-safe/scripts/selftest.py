"""Create synthetic Traditional Chinese fixtures; verify offline adapter and fail-closed behavior."""
import ctypes
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
from openpyxl import Workbook

SCRIPT = Path(__file__).resolve().with_name("convert.py")
def invoke(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str,args)], capture_output=True, timeout=120)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def make_word(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/document.xml", '<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>校園修繕會議紀錄</w:t></w:r></w:p><w:p><w:r><w:t>無障礙斜坡道工程</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>項目</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>金額</w:t></w:r></w:p></w:tc></w:tr><w:tr><w:tc><w:p><w:r><w:t>教室照明</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>1500</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')

def main():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); doc=root/"會議.docx"; xls=root/"經費.xlsx"
        make_word(doc)
        w=Workbook(); s=w.active; s.title="修繕清冊"; s.append(["項目","金額"]); s.append(["教室照明",1500]); s=w.create_sheet("工程進度"); s.append(["工程","狀態"]); s.append(["無障礙斜坡道","規劃中"]); w.save(xls)
        for p,expected in [(doc,["校園修繕會議紀錄","無障礙斜坡道工程","教室照明","1500"]), (xls,["修繕清冊","工程進度","教室照明","1500","規劃中"])]:
            before=sha(p); r=invoke(p); assert r.returncode==0, r.stderr.decode(); md=p.with_suffix(".md"); result=md.read_text(encoding="utf-8")
            assert all(t in result for t in expected), result
            assert sha(p)==before
            prior=sha(md); assert invoke(p).returncode!=0 and sha(md)==prior and sha(p)==before
            print(p.suffix, "繁體中文、表格、來源/既有輸出 SHA-256 不變 PASS")
        pdf=root/"拒絕.pdf"; pdf.write_bytes(b"%PDF-1.7\n"); disguised=root/"偽裝.docx"; disguised.write_bytes(pdf.read_bytes())
        for p in [pdf,disguised,"https://example.invalid/a.docx"]:
            assert invoke(p).returncode!=0
        print("Office 環境隔離 PDF、偽裝副檔名、網址拒絕 PASS")
        bad=root/"外部關聯.docx"; make_word(bad)
        with zipfile.ZipFile(bad,"a") as z:
            z.writestr("word/_rels/document.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId2" TargetMode="External" Target="https://example.invalid/" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"/></Relationships>')
        assert invoke(bad).returncode!=0 and not bad.with_suffix(".md").exists()
        print("外部 OOXML 關聯拒絕 PASS")
        # Test native socket syscall (not Python socket) under actual seccomp.
        probe = f"import runpy,ctypes,errno; m=runpy.run_path({str(SCRIPT)!r}); m['isolate'](); libc=ctypes.CDLL(None,use_errno=True); assert libc.socket(2,1,0)==-1 and ctypes.get_errno()==errno.EPERM"
        r=subprocess.run([sys.executable,"-I","-c",probe],capture_output=True,timeout=30)
        assert r.returncode==0,r.stderr.decode()
        print("Linux kernel socket EPERM PASS")
        print("ALL TESTS PASSED")
if __name__=="__main__":
    main()
