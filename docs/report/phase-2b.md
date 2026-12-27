# Phase 2B 全量翻譯及可還原的 Custom Frontend

2026-12-27，依[本階段計畫](../plan/phase-2b.md)在指定主機執行。Windows `hostname.exe` 與 WSL 主機一致。工作區為 `~/projects/t3code-zh-tw`，本機 main 無 commit。使用 Ubuntu 24.04.4 LTS、WSL2 Linux 6.6.87.2、Python 3.12.3、Node 26.15.1、pnpm 12.26.0、Chromium 156.0.8078.4。

## 翻譯與檢查

- [原有 694 筆](../../locales/phase1/zh-TW.json)和[試譯 200 筆](../../locales/zh-TW.pilot-200.json)加上 [A 至 F 審查稿](../../locales/reviewed/v0.1.18/)，合計 11,905 筆。以官方英文的 ID 排序產生[正式語言檔](../../locales/zh-TW.json)，SHA-256 為 `27a4d4206dff06bf91d1fe60304f9e668869d75442fd0a57a605f34d4a886f0e`。沒有重複或缺少的 ID。保留原始草稿及 47 個詞條。
- 原本的驗證器無法處理 F 組全部 1,120 筆。[GT 驗證](../../scripts/prepare.py)逐分支核對文字、具名變數、數量標記、元件編號與類別、巢狀元素及 code 內容。原文的 `the workspace` 路徑說明允許翻作「工作區」。[測試](../../tests/test_gt.py)涵蓋變數跨分支錯置、元件更名、編號與型別、文字遺失和指令變動。
- `validate` 顯示 11,905/11,905，英文回退 0。這是 Web GT 的 ID 覆蓋率。未逐畫面人工驗收，也不涵蓋原生選單及執行階段產生的字串。
- `check v0.1.16` 可沿用 10,894 筆，該版有 351 筆待譯、4 個不同的整合檔案。`check v0.1.17` 可沿用 11,114 筆，該版有 323 筆待譯、2 個不同的整合檔案。兩版均回傳 1 並阻擋套用。未收錄版本回傳 2。只有 v0.1.18 通過。

## 建置與還原證據

依 [README](../../README.md) 設定環境及重跑。來源為 `54edf6af83e72fefa86c2977afdd762b9075101c`，來源壓縮檔的 SHA-256 沿用 Phase 1 的固定值。

1. 原有 v0.1.18 產物先以 Playwright 核對 694 筆並操作語言切換，再由 [frontend.activate](../../scripts/frontend.py) 將已驗證產物複製到全新的受管目錄，保留原建置。這項一次性的起始資料準備不會由 CLI 自動執行。
2. 首次 `apply` 因 pnpm 啟動失敗停在離線安裝，原有目錄的摘要未變。npm 安裝的 pnpm 啟動腳本未指定直譯器，Python 搜尋 PATH 時可能略過它。改為直接指定專案的 Linux x64 執行檔後，重用 1,398 個套件、下載 0 個，`vp build` 耗時 27.03 秒。建置保留上游的 CSS 選項棄用、zip.js、chunk 大小及 eval 警告。日誌位於 `.work/phase2b-apply-02.log`。
3. 新副本 `.work/web-6643bb87e521`。Web 入口 `index-bNi0P-Zp.js`，繁中 `zh-TW-Bsh4rD9r.js`，簡中 `zh-8EmicyTM.js`。使用 [Vitest](../../tests/zh-TW.browser.test.tsx) 驗證系統語言匹配、設定頁、英文回退、新譯文、複數、序數、條件分支及行內元件。使用 [Playwright](../../tests/bundle.mjs) 逐鍵核對正式打包內容，切換英文、台灣繁中、重新載入、簡中和英文。
4. 在同一個 `.work/phase2b/current` 先執行 `node tests/bundle.mjs --current`，再執行 `python3 -B -m scripts.zh_tw restore`、`node tests/bundle.mjs --current --phase1`，最後再執行一次 `restore` 和 `node tests/bundle.mjs --current`。三次均通過，依序比對 11,905、694、11,905 筆。每一版備份的目錄摘要都與原始 dist 相同。
5. 在 WSL 執行 `wslpath -w "$PWD/.work/phase2b/current"` 可取得 Windows 路徑。Windows PowerShell 透過該路徑讀取 index.html 和繁中 chunk，兩個檔案的 SHA-256 均與 WSL 相同。這僅驗證 Windows 檔案存取。未操作日常 T3 Code 或真實後端，未驗證 Electron 載入、監看更新或官方選單還原。

| 前端 | 目錄 SHA-256，排除管理中繼資料 |
| --- | --- |
| 原有 694 筆 | `12a3ea3191ee01205330faab0525fd7c7b16578cbe148cd062d654405d96a005` |
| 全量 11,905 筆 | `d602f300799a02b25bd154374f42b94716bbb048a0ef36edbfb380046a0f2020` |

## 重複套用

第二次真正建置後，兩份 dist 只有 `.vite/manifest.json` 不同。逐鍵解析後確認 1,325 個清單項目完全相同，差異來自 Worker 的輸出順序。最初的逐位元比較把這項變動當成新版本，造成前一版指向另一份等效建置。已調整重複套用的比較，僅在判斷是否需要切換時排序清單的物件鍵。陣列順序及其他檔案仍須相同。備份及還原維持原始位元組核對。

已由已驗證的初版備份恢復版本順序。以第二個副本重現後驗證修正，再透過 `apply v0.1.18` 第三次完整建置（28.15 秒），產物逐鍵及語系切換測試通過，回報「前端內容相同，保留現有備份」。最後確認 current 是全量版，前一版為 694 筆。對應日誌為 `.work/phase2b-identical.log`。

## 驗收狀態

使用 `T3_TW_BUILD=web-6643bb87e521` 重跑 Python 自動化測試，23 項通過。Vitest 的 3 項瀏覽器測試均通過。可查閱 `.work/phase2b-tests-verified.log` 及 `.work/phase2b-final-browser.log`。[套用與還原測試](../../tests/test_phase2b.py)只在暫存工作區模擬異常，不破壞真實產物。實際瀏覽器與建置另外執行。獨立審查與 NEO 最終驗收分開記錄。未提交、推送或發布。

## 獨立審查與後續修正

獨立審查在相同主機及工作區重跑 23 項測試，確認 11,905 筆合併、694 筆原檔逐位元組保留、兩版建置摘要及版本防護。審查者只讀取既有建置與瀏覽器日誌，沒有自行重建或切換前端。發現一項 P2 問題，未發現其他阻擋項目。

切換成功後，如果暫存目錄清理失敗或標準輸出無法編碼中文，原先的 CLI 會回傳 2。使用者若因此重試 `restore`，版本就會再次切換。已在隔離目錄重現這兩種情況，也重現輸出裝置已滿時 Python 在結束前重試寫入而回傳 120 的情況。

[前端切換工具](../../scripts/frontend.py)現在保留原子切換結果。清理、釋放目錄鎖與成功訊息的輸出異常以警告處理。切換本身失敗仍回傳失敗碼並保留原版。若主控台僅支援 ASCII，會以英文提示勿重試還原。

修正後由實作者以 `T3_TW_BUILD=web-6643bb87e521 python3 -B -m unittest discover -s tests -v` 驗證，合計 28 項通過。新增 5 項測試涵蓋輸出編碼、純 ASCII 主控台、輸出裝置已滿、成功後清理異常、切換及清理同時失敗。日誌為 `.work/phase2b-post-review-tests.log`。另在隔離副本以兩份實際建置做還原，先以 ASCII 輸出切回 694 筆，再以 /dev/full 模擬標準輸出裝置已滿切回 11,905 筆。兩次皆回傳 0，警告及目錄摘要符合目標。受管前端和備份未變更。這次後續修正限於 CLI 及測試、文件，未重新建置 Web、未操作 Electron，亦未另作第二輪獨立審查。
