---
name: tnmr-anniversary-checkin-update
description: 更新「校慶來賓簽到」網站、Apps Script 後端、來賓 Google 試算表，或把網站入口加入南特行政工具箱。可跨電腦使用。
---

# 校慶來賓簽到更新技能

## 系統位置

- 個人技能備份：私人 GitHub 儲存庫 `hsiang0422-star/codex-skills`，本技能位於 `skills/tnmr-anniversary-checkin-update/`。
- 公開網站：`https://hsiang0422-star.github.io/tnmr-anniversary-checkin/`
- 網站原始碼儲存庫：`hsiang0422-star/tnmr-anniversary-checkin`（GitHub Pages 前端）。
- Apps Script 專案「校慶來賓簽到」：`https://script.google.com/home/projects/1OGEU1q3I9ZKsrvpw98lOqdKiJvD6CPpm-RNogbMfdVFULAXx0UM2y9Re/edit`
- Apps Script 網頁應用程式：`https://script.google.com/macros/s/AKfycbwU8bWwPQkK9LD1ILkyCDvAhhWn6OQcW-Lm0uujpLkFQXWUD4G81y0GM6r4raI795Z1/exec`
- 名單試算表：`https://docs.google.com/spreadsheets/d/1U19r9yoXrFTgBOXO4x8c_GXh8NAQ67xnFcCotSBGnnw/edit`
- 管理端和校長名單共用 Apps Script 與 Google 試算表；GitHub Pages 前端是公開入口。Apps Script 是資料同步與名單操作的後端。

## 跨電腦使用

1. 在另一台電腦以具有私人儲存庫存取權的 GitHub 帳號登入，並登入 Google 帳號 `yenju94@gmail.com`。
2. 若尚未安裝個人技能，請依 `my-github-skills` 技能從私人 `hsiang0422-star/codex-skills` 取得 `skills/tnmr-anniversary-checkin-update/`。
3. 以 Google 帳號開啟上方 Apps Script 專案網址，可直接查看及修改 `程式碼.gs`、`desk.html`、`view.html`；試算表的資料則從上方 Google 試算表管理。變更後儲存 Apps Script；若更新網頁邏輯或版面，建立新版本並更新既有網頁應用程式部署，保持原網址及現有存取設定。
4. GitHub Pages 的首頁或入口卡片，從 `hsiang0422-star/tnmr-anniversary-checkin` 修改。行政工具箱的網站清單在 `hsiang0422-star/tnmr-school-admin-toolbox` 的 `websites.html`；更新連結時保留「開啟網站」與「複製分享連結」按鈕。
5. 修改前先讀目前版本並確認部署狀態。只動使用者要求的欄位；發布後確認頁面與按鈕已更新。

## 目前確認的介面行為

- 簽到處管理需要輸入管理密碼；密碼只留在 Apps Script 的帳號管理流程，不得寫入技能或 GitHub 檔案。
- 校長名單及公開名單預覽依既有設定呈現；校長查閱名單提供致詞和已介紹勾選及上移、下移排序控制。
- 「已介紹」只讓單位／職稱及姓名文字呈現較淡灰色 `#8b928e`，不加刪除線；致詞、排序控制、序號和時間不變灰。
- 致詞勾選時整張卡片顯示紅色外框。
- 管理端刪除採保留資料並加刪除註記的方式，不可真的刪除試算表列；新增與編輯依現有程式即時同步到試算表。

## 資料與安全界線

- Google 試算表是來賓資料的正式來源。可在使用者要求時協助查找、整理或修改指定資料，但不得把姓名、職稱、簽到時間或其他來賓資料複製、匯出或提交到 GitHub。
- 本技能只保存系統定位及更新流程；不保存管理密碼、登入憑證、授權權杖或任何訪客名單資料。
- 不自行變更試算表分享範圍、Apps Script 執行身分、網頁存取權限或帳號。需要調整權限時，先依使用者的明確要求處理。
- 若 Apps Script 或試算表無法開啟，先確認是否登入 `yenju94@gmail.com`，再回報具體阻礙；不要猜測或另建一套新資料庫。
