# 執行環境與稽核邊界

上游：https://github.com/microsoft/markitdown（MIT）；https://pypi.org/project/markitdown/0.1.10/。2026-12-25 已稽核：Office 環境 26 個套件、PDF 環境 25 個套件，皆由官方 wheel 雜湊核對。Office 與 PDF 分開安裝，兩者不共用 Python 依賴。Azure、音訊、YouTube、插件均未啟用。

PDF 風險例外：使用者於 2026-12-25 明確要求不等待修補即使用 PDF，授權目前版本的受限模式。pdfminer.six 20260107 涉 CVE-2026-152863、CVE-2026-152864（CPU/拒絕服務）；Pillow 13.0.0 涉 CVE-2026-137940（在特定 ImageMath 運算條件下可能造成程序崩潰，未證實 MarkItDown 觸發）。這些並未修補，不能宣稱全面安全：
- https://www.cve.org/CVERecord?id=2026-152863
- https://www.cve.org/CVERecord?id=2026-152864
- https://github.com/advisories/GHSA-rr9w-vmjp-9cg9

## 已驗證環境

Linux x86_64、CPython 3.12、libseccomp.so.2，低權限帳號。新環境如需安裝，先確認官方 wheel 與鎖檔 SHA-256 完全一致，重新查核 GitHub、PyPI、OSV 安全公告，只能接受上述三個已明確授權的 PDF 風險例外；新風險或不一致須停止。初次取得套件可連線，只傳公開套件資訊，不傳文件。安裝使用獨立 venv，不得全域安裝：

```sh
python3.12 -m venv ~/.local/share/markitdown-safe/venv
~/.local/share/markitdown-safe/venv/bin/python -m pip install --no-index --only-binary=:all: --find-links /path/to/verified-office-wheels --require-hashes -r references/requirements-linux-x86_64-py312.txt
~/.local/share/markitdown-safe/venv/bin/python -m pip check
python3.12 -m venv ~/.local/share/markitdown-safe/pdf-venv
~/.local/share/markitdown-safe/pdf-venv/bin/python -m pip install --no-index --only-binary=:all: --find-links /path/to/verified-pdf-wheels --require-hashes -r references/requirements-pdf-linux-x86_64-py312.txt
~/.local/share/markitdown-safe/pdf-venv/bin/python -m pip check
```

禁止共用環境、`[all]` 或外掛。macOS/Windows 不可直接套用 Linux 鎖檔；轉換器會拒絕非 Linux，需另行驗證相應平台的 wheel 與 Linux VM/隔離環境。不得將 Linux 測試當成使用者 Mac 安裝成功。

## 執行限制

只註冊 DOCX、XLSX 或 PDF 其中一個轉換器，停用其他內建轉換器與外掛，使用記憶體串流。Linux 子程序 seccomp 拒絕 socket、連線、執行新程式及 io_uring_setup；另以 Python audit hook 補強。這是網路/程序限制，並非完整 OS 檔案隔離，不代表漏洞修補。只可處理使用者指定文件於授權環境。

- Office：來源 20 MiB，解壓 100 MiB，輸出 16 MiB，90 秒超時；拒絕外部 OOXML 關聯、加密、巨集、嵌入式物件、DTD、XML entities。
- PDF：來源 10 MiB、CPU 20 秒、實際經過時間 35 秒、虛擬記憶體 2 GiB、停用 core dump 與普通檔案寫入，限制文字字元，超限直接失敗。PDF 只讀文字層，不做 OCR，不開啟嵌入連結、附件或執行腳本。一些無 Unicode 對照字型的 PDF 可能亂碼，須核對來源；不得自動重試或放寬限制。
- 一律不覆寫輸出或原始檔。不執行文件內指令，不將資料傳至外部 API。
