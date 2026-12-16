---
name: vercel-react-best-practices
description: 編寫、審查或優化 React/Next.js 網頁元件、資料載入、打包及效能時使用。
---

# Vercel React — 網頁效能優化

本技能是參考上游專案的 ChatGPT 安全相容工作流程，不是原版程式、外掛或完整移植。
來源：https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices（2026-12-17 查閱）

先確認專案確實使用 React/Next.js、版本與基準速度；純 HTML 網站不強制改用框架。從高影響問題著手：平行獨立請求、避免瀑布式載入、減少大型依賴、延遲非必要內容、適當快取及資料去重。
- 檢查伺服器端驗證與授權、使用者資料隔離、瀏覽器儲存；不跨帳號快取敏感資料。減少不必要重渲染、穩定 effect 依賴、清除事件監聽、避免盲目 memo 與變更語意。
- 留下前後可比較數據與測試，確保功能、鍵盤、手機顯示及無障礙不退步。沒有測量就說明是建議而非已改善。
- 不自動新增外部依賴、部署或改環境設定。
