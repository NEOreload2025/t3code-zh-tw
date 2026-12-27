# Phase 1 執行回報

日期為 2026-12-26。本次目標及驗收方式見[工作計畫](../plan/phase-1.md)。工作區為 `~/projects/t3code-zh-tw`，初始空白，已建立本機 `main`，尚無 commit 和 remote。未提交、推送、發布或啟用桌面版自訂前端。

## 變更與證據入口

- [README](../../README.md)記錄版本、限制與完整重跑指令。[.gitignore](../../.gitignore)排除來源副本、建置產物、工具快取及 Python 快取。
- [翻譯檔](../../locales/zh-TW.json)提供 694 個 GT 識別碼，含 4 筆簡單插值。[詞庫](../../glossary/taiwan-terms.json)定義 47 個常用詞。訊息數量包含不同情境下的相同文案。
- [準備腳本](../../scripts/prepare.py)在全新副本註冊語系及顯示名稱。[Vite 設定](../../scripts/scoped.config.ts)沿用上游設定，縮小 Tailwind 掃描範圍。[建置檢查](../../scripts/check_build.py)核對入口和語系資源。
- [資料測試](../../tests/test_prepare.py)、[整合測試](../../tests/zh-TW.browser.test.tsx)、[產物測試](../../tests/bundle.mjs)分別檢查詞條、實際設定頁及正式建置。Web 產物在 `.work/v0-1-18/apps/web/dist/`，實測畫面在 `.work/v0-1-18/apps/web/taiwan-settings-bundle.png`。
- 官方來源為 [v0.1.18](https://github.com/pingdotgg/t3code/tree/54edf6af83e72fefa86c2977afdd762b9075101c)。`sha256sum .work/t3code-54edf6af.tar.gz` 得到 `915ef52299d9e83727f94eb292eba904a04f285bc705bd23a56189f351f8fdbf`。此值取自當次下載，作為本機重跑的基準。

## 實際驗證

下列指令的工作目錄與環境變數見 README。建置與瀏覽器測試依序執行。

| 項目 | 執行方式 | 觀察結果 |
| --- | --- | --- |
| 主機 | `/mnt/c/Windows/System32/hostname.exe`、`hostname` | 均符合指定的 Windows 主機名稱 |
| WSL | `uname -srmo`、`cat /etc/os-release` | `6.6.87.2-microsoft-standard-WSL2`，Ubuntu 24.04.4 LTS x86_64 |
| 安裝版 | PowerShell 讀取 T3 Code (Beta).exe 的 VersionInfo | ProductVersion 0.1.18.0、FileVersion 0.1.18 |
| 工具 | `node -v`、`pnpm -v`、`node_modules/.bin/vp --version`、`python3 --version` | v26.15.1、12.26.0、1.9.0、3.12.3 |
| 準備 | `python3 scripts/prepare.py` | `v0.1.18 zh-TW 694/11905`，47 詞條 |
| 依賴 | README 中的 pnpm 過濾安裝指令加上 `--offline` | `resolved 1398, reused 1398, downloaded 0, added 1398, done` |
| 資料 | `python3 -m unittest discover -s tests -v` | `Ran 4 tests`，`OK`。含未知輸入、覆寫、重複鍵、詞條、變數及原語系檢查 |
| Web 建置 | `node_modules/.bin/vp build --config scoped.config.ts` | `8362 modules transformed.`、`built in 29.39s`，日誌在 `.work/release-build.log` |
| 產物 | `python3 scripts/check_build.py` | `index-S_jG2kkg.js`、`zh-8EmicyTM.js`、`zh-TW-D4zABXkN.js`，694 筆 |
| 真實設定頁 | `node_modules/.bin/vp test run --config scoped.config.ts --project browser src/components/zh-TW.browser.test.tsx` | Vitest 5.1.2，`Tests 2 passed (2)`。含系統語言匹配、手動切換、缺漏英文回退 |
| 離線產物 | `node tests/bundle.mjs` | `Verified production translations: 694`、`156.0.8078.4 en → zh-TW → reload → zh → en OK`。繁中選單未水平溢出 |
| 原檔 | Python hashlib 比對獨立的原始副本與建置副本 | Web、Desktop 原有語系各 11/11 相同。lockfile、原 Vite 設定、Web 翻譯載入器、Desktop 語系程式內容也相同 |

## 版本與風險

依 [v0.1.16](https://github.com/pingdotgg/t3code/blob/v0.1.16/apps/web/src/i18n/translations/en.json)、[v0.1.17](https://github.com/pingdotgg/t3code/blob/v0.1.17/apps/web/src/i18n/translations/en.json) 與 [v0.1.18](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/web/src/i18n/translations/en.json) 的 Web 英文檔，在記憶體逐鍵比較本版譯文的 ID 及其英文訊息結構。相同的分別有 633、646、694 筆。未在較舊的 Desktop 上啟動前端，也未驗證未來版。

## 偏離、限制與待驗項目

- 初次同時執行建置和 UI 測試時 WSL Swap 滿載，已停止。分開跑時仍有大量套件目錄掃描。在隔離副本限定 Tailwind 掃描 Web 原始碼、兩個 HTML 入口及原有終端機來源後完成。正式產物保留上游 React 與 GT 編譯器，關閉 source map。曾用於診斷的副本不作為交付物。
- Web manifest 在此 tag 仍為 0.1.17，依標籤顯式指定 `APP_VERSION=0.1.18`。建置有 CSS 選項棄用、zip.js 的 Node url 模組、較大 chunk 及 speech-rule-engine 的 eval 警告。未做全站 UI、壓縮檔預覽或語音功能回歸。
- 上游原有 `apps/web/src/i18n/locales.test.ts` 包含未安裝繁中時 `zh-TW` 退回英文的預期。新增語系後應匹配繁中。保留原測試檔，使用本專案的整合測試驗證新預期，未宣稱跑過上游全套。
- 首版明確保留未翻譯訊息。未測試真實 Electron Bridge、Windows 開啟 WSL 目錄、登入、實機還原或自動升級。啟用前要先核對版本及信任來源。NEO 保留最終驗收。

## 獨立唯讀審查

乾淨工作階段重新確認 Windows 與 WSL 主機，執行 `git status -uall --short --branch`、`git diff --stat`、`python3 -B -m unittest discover -s tests -v` 和 `python3 -B scripts/check_build.py`。四項測試及產物檢查均通過。初始版本庫沒有 commit，12 個交付檔皆為未追蹤檔，審查前後狀態一致。審查者核對來源壓縮檔及 3,482 個上游檔案，原有檔案僅 Web 語系清單與共用語言名稱有預期差異，未發現阻擋原型的問題。

審查者未另行建置或操作 UI。已依其提醒在 README 分別說明新副本的測試起點、靜態檢查與打包譯文比對的差別。此審查不包含 Hermes 或 NEO 的正式放行。
