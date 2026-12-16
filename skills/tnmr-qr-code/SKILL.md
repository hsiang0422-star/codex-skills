---
name: tnmr-qr-code
description: 為國立臺南特殊教育學校行政工作本機製作 QR Code，適用於網址、Google 表單、會議簽到、校園公告、文件連結、純文字及批次 CSV，輸出 PNG 或 SVG。使用者說「製作 QR Code」「網址轉 QR Code」「產生掃碼圖」時使用；避免把資料傳到外部 QR 服務。
---

# 南特 QR Code 製作

1. 確認使用者提供的原始網址或文字，保持完整 UTF-8 內容，網址不擅自縮短或改寫。若使用者希望掃碼打開網址，檢查網址是否有 http:// 或 https://；不自動存取私密表單或登入網址。不得把帳密、一次性驗證碼或非公開個資放進公開 QR Code。
2. 本機使用技能的 `scripts/make_qr.py`（需要 Node.js 與 Pillow；SVG 只需 Node.js）：
   - `python3 scripts/make_qr.py --text 'https://example.com' --output QR.png`
   - `python3 scripts/make_qr.py --input payload.txt --output QR.svg --level Q`
   - `python3 scripts/make_qr.py --csv items.csv --directory output`，CSV 使用 UTF-8、標頭 name,content；每列建立一個 PNG。
3. 保留黑白高對比和至少四模組白色安靜區，預設 M 修正、每模組 12 像素。不得拉伸、遮住定位圖案或裁切白邊。長網址若過密就建議放大列印。PDF/Word 可嵌入輸出的 PNG/SVG，不把標題放在安靜區內。
4. 檢查輸出存在且格式正確；如本機有 QR 解碼器，掃描核對內容與原文完全相同，否則標明尚未實際解碼，請使用者用手機掃描確認。交付 QR 圖、原始內容與必要說明；不要宣稱未完成的驗證已通過。
5. 也可直接開啟行政工具箱的 QR Code 製作頁（https://hsiang0422-star.github.io/tnmr-school-admin-toolbox/qr-code.html），其產生功能完全在瀏覽器本機執行。不可使用外部產生 API 或上傳表單內容。

限制：靜態 QR Code，沒有掃描統計、動態轉址或 Logo 遮罩；內容限 1000 UTF-8 位元組。若缺少本機必要工具或資料過長，明確說明並提供替代方式，不臆造 QR。
