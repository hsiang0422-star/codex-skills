---
name: my-github-skills
description: 當使用者要求取得、更新或使用其私人 GitHub 儲存庫 codex-skills 中的個人技能，而本機尚未安裝或需要取得最新版時，從 GitHub 取回並安裝對應技能。適用於跨電腦取用個人技能。
---

# 從 GitHub 取用我的技能

個人技能的 GitHub 來源是私人儲存庫 `hsiang0422-star/codex-skills`，技能位於 `skills/<英文名稱>/`。目前包含：

| 使用者可能使用的名稱 | 技能目錄 |
| --- | --- |
| Dashi PPT 視覺設計組合技能 | `dashi-ppt` |
| 學校公文擬稿 | `taiwan-school-official-writing` |
| 學校公告與圖片 | `idea-to-web-content` |
| 校園修繕照片月報 | `maintenance-photo-report` |
| 無障礙斜坡道網站更新 | `accessibility-ramp-site-update` |
| 臺南特教工程進度總覽 | `tnmr-project-progress-update` |
| A4 三折三角桌牌 | `a4-triangular-tent-cards` |
| 研習會議逐字稿詳細摘要 | `meeting-transcript-summary-drive` |
| FBA／PBS 行為事件評量 | `fba-pbs-event-assessment` |
| 會議電子簽到 | `meeting-signin` |

當使用者要求取用其中一項技能時，先確認本機個人技能目錄中是否已有完整技能，再檢查 GitHub 對應目錄的內容。若缺少或使用者要求最新版，從上述私人儲存庫安裝該技能的整個資料夾（包含 `SKILL.md`、`scripts/`、`references/`、`assets/` 等實際存在的檔案），而非只下載 `SKILL.md`。可使用已安裝的 `skill-installer`；它不覆蓋同名目錄，因此更新時先比對內容，將不同的本機版本備份，再以 GitHub 版本取代。不要覆蓋未備份的本機修改。確認新資料夾的 `SKILL.md` 可讀後，依最新內容完成使用者原本的任務。

私人儲存庫要求該電腦具有 GitHub 存取權。若 GitHub 尚未登入或此電腦沒有權限，說明需登入的帳號與目前停在哪一步；不要聲稱已同步。不要在技能檔案、命令或回覆中存放或顯示存取權杖、SSH 私鑰。Google 雲端硬碟的「技能資料夾」是另一份備份；GitHub 版本取用不會自動更新該雲端備份。
