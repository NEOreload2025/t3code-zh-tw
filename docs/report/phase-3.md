# Phase 3 Windows 桌面實測與還原

2026-12-27 在指定主機依[驗收計畫](../plan/phase-3.md)完成自測。Windows 版 T3 Code (Beta) **0.1.18.0** 可直接載入 WSL 的繁中前端，保留語言設定並切回內建前端。[啟用與還原步驟](../../README.md#windows-桌面版啟用)適用於這次實測版本。

## 桌面操作結果

測試使用已安裝的 Windows 執行檔。用 Windows Node 24.16.0 啟動獨立程序，為子程序指定全新的暫存 `APPDATA`、`LOCALAPPDATA`、`USERPROFILE`、`T3CODE_HOME` 和對應的 Electron `--user-data-dir`，並設定 `T3CODE_DISABLE_AUTO_UPDATE=true`。核對測試視窗、renderer 的資料目錄及獨立設定檔後，以本機 pipe 操作 Electron 44.13.3 的實際畫面。沒有開放除錯連接埠。略過登入與 Agent 設定，未加入專案。

**證據範圍**　`.work/phase3/desktop.jsonl` 和截圖可核對文件語言、介面、入口、Bridge 自訂前端狀態及翻譯模組比對結果。Windows 偏好語言、`client-settings.json` 中的語言值、`desktop-settings.json` 中自訂路徑的寫入與清除、程序重啟、暫存資料清理及日常視窗狀態由實作者現場確認。這些系統與設定檔觀察值未另存為可獨立核實的紀錄。

| 操作 | 驗證結果 |
| --- | --- |
| 在內建首頁按 `Ctrl+K`，選 Custom frontend → Configure…，輸入 WSL 的 `.work/phase2b/current` 完整 UNC 路徑並確認 | `desktopBridge.isCustomFrontend()` 由 false 變 true。入口由 `index-DUCFexyl.js` 變成 `index-OBEzRNhk.js`，來源維持 `t3code://app` |
| Windows 偏好語言為 `zh-Hant-TW`，在「一般」選「系統預設」後重載，結束程序再啟動 | 儲存值為 `system`，重啟後仍為繁中首頁，文件語言為 `zh-TW`。[重啟後的設定畫面](phase-3/system.png) |
| 手動選「繁體中文（台灣）」、重載並切換「外觀」「聊天」「一般」 | 儲存值為 `zh-TW`，設定和導覽列顯示繁中。[手動選擇畫面](phase-3/zh-TW.png) |
| 重載後核對 Electron 資源及模組 | `zh-TW-Bsh4rD9r.js` 已載入。匯入該 URL 的預設匯出，與正式語言檔深度比對，11,905 筆全部一致 |
| 切換「中文（简体）」再切回原來的 English | 文件語言依序變成 `zh`、`en`。兩種語言的選單皆可操作 |
| 關閉設定，用 `Ctrl+K` 選 Custom frontend → Restore bundled frontend，再結束程序並重新啟動 | 已清除 `customFrontend`，Bridge 回傳 false，內建入口回到 `index-DUCFexyl.js`，原語言 English 保留 |

另以修正前的前端驗證直接從繁中還原的情形。內建介面回到英文，`client-settings.json` 仍保留 `zh-TW`。要完整回到原狀，請先選回原語言。原生 View 選單的備援路徑參考[官方說明](https://github.com/pingdotgg/t3code/blob/v0.1.18/docs/user/custom-frontends.md)，本次實際操作的是命令選單。

## Windows 語言辨識修正

Phase 2B 的建置可手動切換繁中，但「系統預設」在這台電腦顯示英文。Desktop Bridge 的 `getPreferredSystemLanguages()` 回傳 `["zh-Hant-TW"]`。原有比對只認得 `zh-TW`，且不將繁中標籤降級為簡中，因此回退英文。舊版在新增的 Vitest 測試回傳 `en`，Playwright 也未能等到繁中的語言控制項。

[建置腳本](../../scripts/prepare.py)在新副本沿用官方的正規化和語言順序。找不到完整匹配時，僅將基底標籤 `zh-hant-tw` 對應到可用的 `zh-TW`。不改動上游快取或翻譯檔。[瀏覽器測試](../../tests/zh-TW.browser.test.tsx)涵蓋底線、語言擴充、明確指定簡中、系統語言順序及香港、澳門等回退。[打包測試](../../tests/bundle.mjs)使用 `zh-Hant-TW`，在切換前端目錄前檢查「系統預設」。

## 重跑與產物

WSL2 Linux 6.6.87.2、Python 3.12.3、Node 26.15.1、pnpm 12.26.0。專案為 `~/projects/t3code-zh-tw`，本機 main 尚無 commit。官方來源固定於 `54edf6af83e72fefa86c2977afdd762b9075101c`。沿用 [README 的驗證步驟](../../README.md#驗證與重建)，本次建置副本為 `web-e6b2c08595b5`。

- `check v0.1.18`、`validate`、`apply v0.1.18`、`scripts/check_build.py` 均成功。離線安裝重用 1,398 個套件。建置有上游 CSS 設定棄用、瀏覽器外部模組、檔案大小和相依套件直接使用 eval 的警告。
- Python 28 項與 Vitest 4 項通過。Playwright 使用 Chromium 156.0.8078.4，分別驗證新副本及受管目錄。工作區內的測試紀錄位於 `.work/phase3/`，包含 `red.log`、`red-bundle.log`、`green.log`、`python.log`、`apply.log`、`current.log` 及桌面檢查摘錄 `desktop.jsonl`。
- 受管前端與新副本的 SHA-256 均為 `b062abe6e7890c192b5f03e1c84dca3de648e1ef097192a438cbf44371f82d41`。前一版備份已核對為 `d602f300799a02b25bd154374f42b94716bbb048a0ef36edbfb380046a0f2020`，是 Phase 2B 的全量翻譯。執行 CLI 的 `restore` 會退回修正前的判斷邏輯。
- 另在專案暫存目錄以這兩份真實建置執行兩次 `frontend.restore`。依序切回 Phase 2B、切回 Phase 3，摘要均正確，受管目錄未變。用 `T3_TW_BUILD=v0-1-18 node tests/bundle.mjs --phase1` 核對原有 694 筆初版及手動語言切換也通過。

隔離測試結束時，測試程序已關閉，Windows 暫存設定檔已清除。當時日常視窗維持同一程序及視窗代碼，尚未啟用自訂前端。未改寫安裝檔，未推送或發布。此次證據涵蓋指定版本、Windows 本機環境及上述 UI 操作，未逐畫面檢查所有譯文，未驗證其他版本、遠端連線或 WSL 後端工作流程。最終驗收由 NEO 決定。

## 獨立審查

審查者以 Node 22.23.2 獨立檢查打包後的語言判斷，82 項案例通過。11,905 筆譯文逐鍵相符，建置副本和受管前端各有 1,121 個產物檔，重算摘要一致。另核對 Python、Vitest、Playwright 紀錄及五張桌面截圖，未發現阻擋性程式問題。審查者未重建前端、操作桌面程式或讀取私人設定。

兩項文件建議已處理。P2 補列上方的現場確認項目與可複核證據。P3 在 [README](../../README.md#舊版還原驗證) 補上還原摘要核對方法，以及 Phase 2B 未支援 `zh-Hant-TW` 自動辨識時的預期測試結果。

## 日常套用與版本筆記

2026-12-27，NEO 在日常使用的 Windows 桌面版自行套用 Custom Frontend，回報完成。提供的截圖顯示「設定 → 一般」中的通知、側邊欄與操作確認已使用台灣繁中。截圖未收進專案。這次確認涵蓋畫面所示範圍。

| 項目 | 本次紀錄 |
| --- | --- |
| 官方相容版本 | T3 Code `v0.1.18`，上游 commit `54edf6af83e72fefa86c2977afdd762b9075101c` |
| 語言套件 | `t3code-zh-tw`，測試時預定的首版為 `v0.1.0`，定版資訊見[版本紀錄](../../CHANGELOG.md) |
| 正式譯文 | 11,905 個 Web 訊息 ID，[語言檔](../../locales/zh-TW.json)的 SHA-256 為 `27a4d4206dff06bf91d1fe60304f9e668869d75442fd0a57a605f34d4a886f0e` |
| 本機產物 | `.work/phase2b/current/` 與 Phase 3 實測副本摘要一致，前一份 Phase 2B 備份完整。兩份摘要見[重跑與產物](#重跑與產物) |
| 首次提交前的 Git 狀態 | 本機 `main` 尚無 commit、tag 或 remote。未推送 GitHub |

日常使用期間請保留 `.work/phase2b/current/`。專案的 `.gitignore` 排除了整個 `.work/`，即使日後推送原始碼，也需在新工作區重新建置或另行還原已驗證的產物。若只想切回官方介面，請使用[桌面版的還原功能](../../README.md#切回官方桌面介面)。

語言套件和官方版本分開編號。每次建立套件 tag 時，記下相容的官方版本、上游 commit、翻譯與建置摘要及測試結果。若同一官方版本只修正譯文，可將套件由 `v0.1.0` 升至 `v0.1.1`。官方改版後需重新驗證相容性。
