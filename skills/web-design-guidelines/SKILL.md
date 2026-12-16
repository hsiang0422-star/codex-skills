---
name: web-design-guidelines
description: 審查 UI、UX、網站無障礙、手機排版與操作問題時使用。
---

# Web Design Guidelines — 無障礙檢查

本技能是參考上游專案的 ChatGPT 安全相容工作流程，不是原版程式、外掛或完整移植。
來源：https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines（2026-12-17 查閱）

確認要審查的網址、檔案或畫面範圍；先讀實際版本。檢查語意 HTML、標題層次、圖片替代文字、表單標籤與錯誤訊息、鍵盤可操作、可見焦點、對比、點按目標、放大與換行、減少動態以及載入/空狀態。
- 測試手機與桌面、鍵盤 Tab/Enter/Escape，必要時用可信且已安裝的工具檢查；不能實測時區分靜態發現。
- 按嚴重性列出問題、檔案/行號或可重現位置、影響、修正與驗證方式。不要因工具自動檢查通過就宣稱符合全部 WCAG 或法規。
- 不自動抓取會變動的遠端指令、不送出校內原始碼或個資；只在使用者指定範圍修正。
