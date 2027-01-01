# t3code-zh-tw — T3 Code 台灣繁體中文介面

[![Validate and test](https://github.com/NEOreload2025/t3code-zh-tw/actions/workflows/ci.yml/badge.svg)](https://github.com/NEOreload2025/t3code-zh-tw/actions/workflows/ci.yml)

把 [T3 Code](https://github.com/pingdotgg/t3code) 的 Web 介面換成台灣繁體中文的非官方在地化套件，透過官方支援的 Custom Frontend 機制套用，不修改桌面程式本身。

- **已驗證相容 T3 Code v0.1.18**，Web 正式語言檔涵蓋官方 **11,905 個訊息 ID**，含複數、序數、條件分支及 React 元件
- 附翻譯檢查、跨版本比對、套用與還原工具，升級前先比對新舊版本訊息差異，不會默默套用未驗證的版本
- 沿用官方語言選單與英文回退機制；產品名稱、程式碼和部分技術名詞保留英文
- Electron 原生選單、Mobile 與後端產生的文字不在翻譯範圍內

> **非官方專案**：本專案由社群維護，與 T3 Tools Inc. 無關，未獲其背書。T3 Code 名稱與商標屬其所有者。自訂前端可讀取對話並操作已連線的環境，請只信任版本匹配且已審查的前端。

## English overview

**t3code-zh-tw** is an unofficial Traditional Chinese (Taiwan) localization for the T3 Code desktop application's Web frontend. It uses T3 Code's supported Custom Frontend feature and does not patch the desktop binary. The validated target is **T3 Code v0.1.18**: the catalog covers 11,905 Web message IDs, including structured messages and placeholders. Native menus, mobile, and server-generated text are outside its scope. The project includes translation validation, upstream comparison, and restoration tools. New upstream releases require review and desktop compatibility testing before support is claimed.

![T3 Code 一般設定頁面的繁體中文介面](docs/report/phase-3/zh-TW.png)

## 下載成品

如果 [Releases](https://github.com/NEOreload2025/t3code-zh-tw/releases) 中有標示相容 **T3 Code v0.1.18** 的 frontend ZIP，可在 Windows 直接使用，不需要 WSL、Python 或本機建置：

1. 先在 T3 Code「關於」確認桌面版本為 **0.1.18**，保存草稿並記下原語言及原本使用的前端。
2. 下載該 Release 的 frontend ZIP 與 SHA256SUMS。在 PowerShell 執行 `(Get-FileHash -Algorithm SHA256 -LiteralPath "下載的ZIP路徑").Hash`，將輸出與 SHA256SUMS 中同名 ZIP 的值逐字比對。校驗值可偵測檔案意外損壞，不能單獨證明來源可信。
3. 把 ZIP 解壓到會保留的資料夾。在 T3 Code 按 Ctrl+K，選 **Custom frontend → Configure…**，選擇解壓後包含 index.html 的 **frontend** 資料夾，確認來源後選 **Trust and Use**。
4. 選擇 **Settings → General → Display → Language → 繁體中文（台灣）**。要還原時，先選回原語言，再選 **Custom frontend → Restore bundled frontend**；若畫面空白，可按 Alt 使用 **View → Restore Bundled Frontend**。

自訂前端可讀取對話並操作已連線環境；只使用可信來源與相符版本。ZIP 中的前端不由本專案 CLI 管理，CLI 的 restore 不會還原它。若 Release 尚無此附件，請依下方流程從原始碼建置。

## 上游版本監看

[Check upstream stable](https://github.com/NEOreload2025/t3code-zh-tw/actions/workflows/upstream.yml) 每日及手動檢查上游 stable。執行摘要與 artifact 列出訊息 ID 的新增、移除、同 ID 改文，以及語系整合和 Desktop Bridge 檔案異動；完整程式碼差異連結也在報告中。發現新版本代表**待審查**，並不會自動更新相容標示。維護者須完成翻譯、建置、瀏覽器與對應桌面版本測試，再更新標示與發行產物。


## 快速開始

需要 WSL2 Linux x64 與 Python 3.12。第一次使用請先完成下方「新工作區準備」，之後在專案根目錄執行：

```bash
python3 -B -m scripts.zh_tw check v0.1.18 &&
python3 -B -m scripts.zh_tw validate &&
python3 -B -m scripts.zh_tw apply v0.1.18
```

建置完成後，依下方「Windows 桌面版啟用」把 Custom Frontend 指向產出的目錄，再到「設定 → 一般 → 顯示 → 語言」選「繁體中文（台灣）」。要切回官方介面，選 **View → Restore Bundled Frontend** 即可。

## 回報問題

翻譯錯誤、用詞建議或相容性問題，歡迎開 [Issue](../../issues/new/choose)。回報時請附上 T3 Code 版本、畫面截圖與建議譯法，會比只說「這句怪怪的」快很多。

## 授權

本儲存庫的翻譯、工具與文件採 [MIT License](LICENSE)。譯文所依據的上游 T3 Code 訊息，授權聲明見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

---

以下為完整操作手冊：套用、啟用、還原、升級檢查與驗證方式。

**套件 [v0.1.0](CHANGELOG.md)**　已驗證相容 T3 Code **v0.1.18**。本儲存庫提供翻譯、建置工具和測試。首次複製專案請先完成[新工作區準備](#新工作區準備)，再建置 Web 前端。已使用這份前端的人可直接參考[啟用方式](#windows-桌面版啟用)。

T3 Code **v0.1.18** 繁體中文（台灣）Custom Frontend。Web 正式語言檔涵蓋官方 **11,905 個訊息 ID**，含複數、序數、條件分支及 React 元件。沿用官方語言選單、其他語系及英文回退機制。產品名稱、程式碼和部分技術名詞保留英文。Electron 原生選單、Mobile、後端產生的文字及未經 GT 處理的字串不在這個數字內。

## 在既有工作區套用

使用 WSL2 Linux x64、Python 3.12，在本專案根目錄執行。先依桌面程式「關於」顯示的版本選擇標籤。下列範例適用於 v0.1.18，指令不會自動偵測或變更已安裝的版本。

```bash
python3 -B -m scripts.zh_tw check v0.1.18 &&
python3 -B -m scripts.zh_tw validate &&
python3 -B -m scripts.zh_tw apply v0.1.18
```

`apply` 使用已快取的官方壓縮檔、專案內工具和依賴，預設離線。它先驗證版本、官方檔案及完整翻譯，再於全新的 `.work/web-…` 副本建置 Web。檢查入口、版本、簡體和繁體資源，透過隔離的 Chromium 逐鍵比對打包譯文並切換語言。全部成功後才切換 **`.work/phase2b/current/`**。這是包含 `index.html` 和所有靜態檔案的完整目錄。重複套用若只改變 Vite 清單的欄位順序，會保留原本的前端和備份。建置副本及備份會保留，占用空間會隨建置次數增加。

**套用僅限本專案。** CLI 不會啟用桌面版 Custom Frontend。依[官方使用說明](https://github.com/pingdotgg/t3code/blob/v0.1.18/docs/user/custom-frontends.md)，自訂前端可讀取對話、操作已連線的環境，也能載入後續變更。請只信任版本匹配且已審查的前端。桌面版若已選定此目錄，檔案切換可能觸發視窗重新載入，請先保存草稿。

### Windows 桌面版啟用

確認桌面版為 **0.1.18** 且本機已建置前端。先保存草稿並記下原有的語言及前端。若已使用其他自訂前端，請保留它的來源，方便重新選回。

1. 在 WSL 專案根目錄執行 `wslpath -w "$PWD/.work/phase2b/current"`，複製輸出的整行 Windows 目錄路徑。
2. 在 T3 Code 主畫面按 `Ctrl+K`，搜尋 **Custom frontend**，選 **Configure…**。也可按 `Alt` 顯示原生選單，在 **View** 選 **Use Custom Frontend…**。貼上目錄路徑，確認來源後選 **Trust and Use**。首度載入請等視窗完成重載。
3. 按 `Ctrl+,` 打開 **Settings → General → Display → Language**，選 **繁體中文（台灣）**。要跟隨 Windows，請選 **系統預設**。Windows 介面語言為 `zh-Hant-TW` 時可辨識為台灣繁中。明確選定其他語言時仍沿用原設定。
4. 確認「設定 → 一般 → 顯示 → 語言」及「時間格式」正常顯示。若 WSL 路徑無法使用，先確認 Windows 可開啟該資料夾及其中的 `index.html`。需要暫時停用時，依下節切回內建介面。

### 切回官方桌面介面

先在「設定 → 一般 → 顯示 → 語言」選回原語言，關閉設定，再按 `Ctrl+K`，選「自訂前端 → 還原內建前端」或 **Custom frontend → Restore bundled frontend**。若畫面空白，可按 `Alt` 使用 **View → Restore Bundled Frontend**。桌面版會清除自訂路徑，語言偏好會保留。若原先使用另一個自訂前端，需另外選回它。

### 還原專案中的前一份 Web 建置

```bash
python3 -B -m scripts.zh_tw restore
```

- 目標是同一個 `.work/phase2b/current/`。還原前會核對目前前端及前一版的 SHA-256，並保存切換前的版本。因此再執行一次可切回。無須網路、翻譯來源或重新建置。原始碼、正式翻譯檔和桌面設定都不會跟著回退。
- 若結束碼為 `0`，但有清理暫存目錄或輸出結果的警告，請勿重跑 `restore`。可讀取 `.work/phase2b/current/.t3code-zh-tw.json`，用 `digest` 和 `previous` 確認目前及前一版的摘要。
- 還原至 Phase 2B 時，請依下方[舊版還原驗證](#舊版還原驗證)確認結果。該版尚未修正 Windows 台灣語言的自動辨識。
- 新工作區第一次套用沒有前一版，`restore` 會拒絕執行。當前開發工作區已另以驗證過的 Phase 1 產物建立起點。工具不會自行信任其他目錄的建置。
- 備份以內容摘要為目錄名，與 `current` 並列。完整性檢查涵蓋相對路徑及檔案內容，排除工具的根目錄中繼檔 `.t3code-zh-tw.json`。校驗可偵測意外變動，無法證明外來前端可信。不要手動編輯這些目錄。工具使用目錄鎖及 Linux `renameat2` 原子切換，拒絕覆寫未受管理的目錄或含連結的產物。
- 若要在 **T3 Code 桌面程式** 切回官方內建介面，使用 **View → Restore Bundled Frontend**。這與專案內的版本還原分開處理。

## 升級與離線檢查

```bash
python3 -B -m scripts.zh_tw diff v0.1.17 v0.1.18
python3 -B -m scripts.zh_tw check v0.1.18 --details
python3 -B -m scripts.zh_tw validate --catalog locales/reviewed/v0.1.18/zh-TW.F.json
```

- `check` 核對指定版本的英文訊息、GT 設定、語系解析、翻譯載入器、語言名稱與桌面選單。分開列出可沿用、目標缺少、同 ID 改文及待譯數量。只有 v0.1.18 有經驗證的建置流程。
- `diff` 接受兩個版本或英文 JSON 路徑。`--details` 列出新增、移除及同 ID 變動的前後文。ID 改變時分列移除與新增。
- `validate` 可核對部分語系檔，`--details` 列出英文回退項目。正式 `apply` 則要求 ID 完整。兩者共用重複鍵、未知 ID、空譯文、詞庫及 GT 結構檢查。元件與變數可依中文語序調整，但各分支內的名稱、數量、元件編號及程式碼內容須保留。
- 結束碼 `0` 代表成功，`1` 表示翻譯或相容性需處理，`2` 表示未知版本、輸入異常或執行失敗。遇到非零結束碼請先查明原因。

更新 T3 Code 後須使用對應版本的來源與 Bridge 驗證，經審查更新[版本清單](scripts/releases.py)、移植變動的翻譯並重新建置。未知版本會停止，舊前端不會自動更新。可沿用的 ID 數量無法保證桌面相容性。

## 驗證與重建

`apply` 的輸出會列出本次使用的 `.work/web-…` 目錄。以下的 `T3_TW_BUILD` 請使用該目錄的名稱。瀏覽器整合測試需可使用 localhost，使用一次性的測試環境。打包測試攔截網路請求並載入本機檔案。

```bash
export PATH="$PWD/.work/toolchain/node_modules/.bin:$PATH"
export XDG_CACHE_HOME="$PWD/.work/cache" XDG_DATA_HOME="$PWD/.work/data"
export PLAYWRIGHT_BROWSERS_PATH="$PWD/.work/browsers"
export APP_VERSION=0.1.18 CI=1
export RAYON_NUM_THREADS=2 UV_THREADPOOL_SIZE=2 T3CODE_WEB_SOURCEMAP=0
export NODE_OPTIONS=--max-old-space-size=4096 MALLOC_ARENA_MAX=2
unset VITE_HTTP_URL VITE_WS_URL
export T3_TW_BUILD=web-e6b2c08595b5
python3 -B -m unittest discover -s tests -v
python3 -B scripts/check_build.py
(
  cd ".work/$T3_TW_BUILD/apps/web" &&
  node_modules/.bin/vp test run --config scoped.config.ts --project browser src/components/zh-TW.browser.test.tsx
)
node tests/bundle.mjs --current
```

有指定 `T3_TW_BUILD` 時，省略 `--current` 可驗證該副本的 dist。若驗證已還原的 694 筆前端，加上 `--phase1`，使用保留的[初版翻譯](locales/phase1/zh-TW.json)。

### 舊版還原驗證

還原前記下目標備份的 SHA-256，也就是下列唯讀指令輸出的 `previous`。還原後再執行同一指令。它會重算目前目錄的摘要並核對中繼檔，確認輸出的 `digest` 與先前的 `previous` 相同即可。若已完成還原，可對照 [Phase 3 報告](docs/report/phase-3.md#重跑與產物)記錄的兩份摘要。

```bash
python3 -B -c "from scripts import frontend, prepare; print(frontend.current_state(prepare.WORK / 'phase2b'))"
```

**Phase 2B 的已知限制**　`node tests/bundle.mjs --current` 會檢查 Phase 3 新增的 `zh-Hant-TW` 自動辨識。還原至 Phase 2B 後，選「System default」會顯示英文，測試會在等待「語言」選單時逾時。若摘要符合目標，這個逾時屬於舊版的預期行為，請手動選「繁體中文（台灣）」。請勿因此重跑 `restore`，否則會再次切換版本。摘要不符或其他測試失敗仍須查明原因。

### 新工作區準備

Git 不包含 `.work/` 內的前端、工具鏈或備份。新工作區首次補資料需要網路。固定[官方 commit](https://github.com/pingdotgg/t3code/commit/54edf6af83e72fefa86c2977afdd762b9075101c) 的壓縮檔與[校驗值](scripts/prepare.py)不符時應停止。執行上方的環境變數設定後，另選未使用的副本名稱。

```bash
mkdir -p .work
curl -fLsS --no-clobber -o .work/t3code-54edf6af.tar.gz https://codeload.github.com/pingdotgg/t3code/tar.gz/54edf6af83e72fefa86c2977afdd762b9075101c
npm install --prefix .work/toolchain --cache .work/npm-cache --no-audit --no-fund --ignore-scripts --save-exact node-linux-x64@26.15.1 pnpm@12.26.0
python3 -B -m scripts.zh_tw check v0.1.18 --fetch
export T3_TW_BUILD=prepare-01
python3 -B scripts/prepare.py &&
(
  cd ".work/$T3_TW_BUILD" &&
  pnpm --filter @t3tools/monorepo --filter '@t3tools/web...' --filter @t3tools/desktop --filter @t3tools/server install --frozen-lockfile --ignore-scripts --store-dir ../store --reporter=append-only &&
  apps/web/node_modules/.bin/playwright install chromium --only-shell
)
```

接著執行上方 `apply`。要重跑全部跨版測試，另以 `check v0.1.16 --fetch` 和 `check v0.1.17 --fetch` 分別補齊舊版快取。舊版回傳 1 代表需複核。上游 Web manifest 仍標示 0.1.17，建置時使用標籤對應的 `APP_VERSION=0.1.18`。

## 資料與驗證記錄

- [版本紀錄](CHANGELOG.md)及[上游授權聲明](THIRD_PARTY_NOTICES.md)。
- [正式語言檔](locales/zh-TW.json)及[台灣詞庫](glossary/taiwan-terms.json)供日常檢查與建置使用。初版、試譯、草稿和審查稿保留作為本次整合依據。
- [Phase 1 原型](docs/report/phase-1.md)、[Phase 2A 跨版本檢查](docs/report/phase-2a.md)、[Phase 2B 套用與還原](docs/report/phase-2b.md)、[Phase 3 桌面實測](docs/report/phase-3.md)。
