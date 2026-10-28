# 安裝與免 Token 使用

此 Skill 是規則，不包含模型，也不含任何 API Token。網頁採「使用者自己的 Gemini／ChatGPT 帳號」交接流程：複製指令、在自己的 AI 對話上傳音檔與 FBA DOCX、把回傳 JSON 貼回網頁。網站本身不代用作者的帳號或 Token。使用者上傳的原始音檔會由該 AI 平台接收；請依機構規範和平台資料設定處理。

## Gemini CLI（電腦端）

安裝 Gemini CLI 後，在終端機執行：

```sh
gemini skills install https://github.com/hsiang0422-star/codex-skills.git --path skills/fba-pbs-event-assessment
```

預設安裝到個人使用者範圍。若私人 GitHub 儲存庫要求權限，使用者需先登入有該儲存庫讀取權限的 GitHub 帳號。安裝後執行 `gemini skills list` 檢查，並在 Gemini CLI 對話中要求「依 FBA/PBS Skill 整理這些事件」。也可先檢視 SKILL.md，再執行安裝。

## Gemini 網頁版 / App

到 Gemini 的 **Customize → Skills → Create → Upload**，選擇此目錄的 `SKILL.md`，確認後按 **Create**。也可上傳根目錄直接含有 `SKILL.md` 的資料夾或 ZIP。建立後在 Gemini 對話上傳音檔及 DOCX，要求使用 FBA/PBS Skill。此方法使用每位使用者登入的 Gemini 帳號，不使用作者 Token。

## ChatGPT

若有 Codex / Agent Skills 支援的環境，可直接安裝此 Agent Skill。一般 ChatGPT 對話不能藉由貼上 GitHub URL 自動載入技能：最簡單做法是下載 `SKILL.md)，在對話附加檔案並說「依這份 FBA/PBS 工作規則處理附件」。若帳號 / 工作區仍提供自訂 GPT 建立功能，可將核心步驟放在 Instructions、SKILL.md 放 Knowledge；功能依帳號與工作區設定而異。

## 網頁操作

1. 開啟 FBA 事件紀錄頁，按「複製 FBA 程序」。
2. 點「開啟 Gemini」或「開啟 ChatGPT」，貼上指令並在該平台附上錄音與 DOCX。
3. 要求 AI 依範本輸出已填表格和指定 JSON。
4. 複製純 JSON，貼回網頁的「貼上 AI 回傳的 JSON」，再按「匯入 AI 結果」。
5. 核對所有欄位、姓名代碼及功能假設，再下載 CSV 或 Word 可讀表格。

若原始音檔不得交給雲端 AI，請勿上傳；改用機構核准的本機／地端轉錄後，再將去識別逐字稿送入核准的平台。