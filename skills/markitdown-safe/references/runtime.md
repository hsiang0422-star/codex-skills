# 執行環境與稽核邊界

上游：https://github.com/microsoft/markitdown（MIT）；套件 https://pypi.org/project/markitdown/0.1.10/。2026-12-25 僅選擇 docx,xlsx；PDF、pdfminer.six、pdfplumber、Pillow、Azure、音訊、YouTube、插件皆未安裝。26 個 Linux x86_64 CPython 3.12 wheel 已對照 PyPI 發布雜湊及 PyPI/OSV 公告，當次查詢沒有匹配公告；不等同於零風險。PDF 阻擋原因包括 CVE-2026-152863、CVE-2026-152864、CVE-2026-137940。不得使用未重新稽核的 lock 或不同平台 wheel。

## 已核准環境

Linux x86_64、Python 3.12、libseccomp.so.2，要求以低權限帳號執行。環境必須提供同平台的官方 wheel；首次取得套件及漏洞查詢須連線（只傳公開套件資料，不傳文件）。重新安裝前重新驗證所有 wheel 雜湊、完整套件清單與 GitHub、OSV 公告；若任何匹配漏洞或驗證失敗，停止。

```sh
python3.12 -m venv ~/.local/share/markitdown-safe/venv
~/.local/share/markitdown-safe/venv/bin/python -m pip install --no-index --only-binary=:all: --find-links /path/to/verified-wheels --require-hashes -r references/requirements-linux-x86_64-py312.txt
~/.local/share/markitdown-safe/venv/bin/python -m pip check
```

不得使用共享環境、`[all]`、`[pdf]` 或外掛。macOS/Windows 不可直接套用 Linux 鎖檔；轉換器目前會拒絕非 Linux 執行環境，需另行驗證相應平台的 wheel 與 Linux VM/隔離環境（或經稽核的原生隔離實作）。不要把 Linux 測試結果當成使用者 Mac 安裝成功。

## 限制

明確註冊 DOCX 或 XLSX 轉換器，禁止其他內建轉換器與外掛，僅使用記憶體串流。Linux 子程序以 seccomp 拒絕 socket、連線、執行新程式和 io_uring_setup 系統呼叫；另以 Python audit hook 補強。這是網路/程序限制，不是完整 OS 檔案隔離，仍需以低權限運行，不處理未知來源或機密文件於非授權雲端。限制來源 20 MiB、解壓 100 MiB、輸出 16 MiB、90 秒超時；拒絕外部 OOXML 關聯、加密、巨集、嵌入式物件、DTD、XML entities。同名輸出不覆寫，保留來源。不得從已轉換文本啟動命令。
