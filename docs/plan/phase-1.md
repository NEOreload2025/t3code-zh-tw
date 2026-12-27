# Phase 1 台灣繁中 Custom Frontend 原型

## 動機與現況

NEO 已選定 Custom Frontend。Windows 的 T3 Code (Beta) 版本為 0.1.18。本機專案初始為空目錄，未連接遠端。上游基準為 pingdotgg/t3code 的 v0.1.18，commit `54edf6af83e72fefa86c2977afdd762b9075101c`。Web 的 `apps/web/gt.config.json` 控制語系清單，`packages/client-runtime/src/locales.ts` 提供選單名稱，`apps/web/src/i18n/initializeI18n.ts` 載入語系。

## 範圍與目標行為

只在本專案建立詞庫、GT 翻譯、原型建置腳本、測試與文件。以官方發行版的獨立副本建置 Web，優先涵蓋「設定 → 一般」和常用操作。選到「繁體中文（台灣）」後顯示台灣用語，保留英文、簡體中文及其他選項。未翻譯的訊息沿用英文。只在隔離的測試瀏覽器操作。

## 驗收準則

- 寫測試驗證官方英文識別碼、台灣詞庫與插值一致性，拒絕未知來源與覆寫既有目錄。執行 `python3 -m unittest discover -s tests -v`。
- 用 `python3 scripts/prepare.py` 從固定版本壓縮檔產生獨立副本，原始碼與既有語系保持不變。
- 用官方 Web 建置工具 `vp build` 產生含 `index.html` 和台灣翻譯的靜態前端。確認版本及對應翻譯資源。
- 在 Chromium 實際打開設定頁，操作語言選單，驗證繁中、簡中、英文切換及未翻譯英文回退。保留可重跑的指令及結果。
- 用 `git status --short --branch` 檢查交付範圍，獨立審查與 NEO 最終驗收另列。

## 已知陷阱與非目標

發行標籤與原始碼 manifest 的版本可能不同。不能把舊前端直接視為新版相容。第一階段不做升級 CLI、全量翻譯、原生選單或手機版。不寫入官方安裝目錄、日常設定或資料，不啟動真實後端、不推送、不發布。建置失敗保留原有檔案，改用新的獨立目錄重試。
