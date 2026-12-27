# Phase 2A 檢查工具與交接

依[核准範圍](../plan/phase-2a.md)，只做 Web 語系比對及檢查。2026-12-26 由 Windows `hostname.exe` 及 WSL `hostname` 確認為指定的 Windows 主機。執行環境為 WSL2 Linux 6.6.87.2、Python 3.12.3，工作區 `~/projects/t3code-zh-tw`。本機 `main` 尚無 commit，所有專案檔案仍未追蹤，無法只靠 `git diff` 審查本版。

## 交付內容

- [CLI](../../scripts/zh_tw.py) 提供 `check`、`diff`、`validate`。驗證沿用 Phase 1 的 GT 變數和詞庫檢查。
- [版本來源](../../scripts/releases.py) 固定三個 commit 和各六個官方檔案的 Git blob ID。首次準備重用原始副本，另外補了八個缺少的檔案，快取約 1.8 MiB。預設離線，只有 `--fetch` 會補缺檔，遇到內容不符即停止。
- [測試](../../tests/test_phase2a.py) 含版本比對、完整性檢查、快取錯誤及失敗路徑。[README](../../README.md) 記錄操作與退出碼。
- 繁中基準維持原有 694 筆譯文、47 個詞條。未重建應用程式、變更使用者設定、套用或還原前端。

## 可重跑證據

在專案根目錄執行 `python3 -B -m scripts.zh_tw` 並接下列參數。

| 參數 | 觀察結果 | 退出碼 |
| --- | --- | --- |
| `check v0.1.16` | [64fe9a63cd58](https://github.com/pingdotgg/t3code/commit/64fe9a63cd58b36bf61ef950796c1a2f7fcfcbff) 可沿用 633/694，目標缺少 61，四個整合檔案不同 | 1 |
| `check v0.1.17` | [7d83e0cad934](https://github.com/pingdotgg/t3code/commit/7d83e0cad934e53da313b1e4e410695d9706669d) 可沿用 646/694，目標缺少 48，兩個整合檔案不同 | 1 |
| `check v0.1.18` | [54edf6af83e7](https://github.com/pingdotgg/t3code/commit/54edf6af83e72fefa86c2977afdd762b9075101c) 可沿用 694/694，基準相符 | 0 |
| `check v0.1.19` | 未收錄的測試輸入，停止判定 | 2 |
| `diff v0.1.16 v0.1.17` | 新增 228、移除 36、同 ID 變動 0、不變 11209 | 0 |
| `diff v0.1.17 v0.1.18` | 新增 791、移除 323、同 ID 變動 0、不變 11114 | 0 |
| `validate --details` | 驗證通過 694/11905，列出 11211 筆回退英文的原文 | 0 |

- `python3 -B -m unittest discover -s tests -p test_phase2a.py -v` 得到 `Ran 8 tests`、`OK`。
- `python3 -B -m unittest discover -s tests -v` 得到 `Ran 12 tests`、`OK`。
- `python3 -B scripts/check_build.py` 仍辨識出 Phase 1 的 `index-S_jG2kkg.js`、`zh-8EmicyTM.js` 和 `zh-TW-D4zABXkN.js`，694 筆。這是既有產物的靜態檢查。
- 另以 Python 直接讀取三份官方英文及繁中 JSON，比對 ID 與英文值，核對 CLI 的重用數和退出碼。原文變動案例使用小型測試資料，因為實際兩組相鄰版本都沒有同 ID 改文。

## 限制與後續

v0.1.16 和 v0.1.17 的共用語言名稱是字串，v0.1.18 改用含 native 與 english 的物件。現有原型只支援基準版本，舊版回傳 1 是預期的防護。整合檔案差異是複核線索，無法單憑這些差異判定 Electron 實際能否啟動。此輪未驗證實際桌面載入或升級，亦未建立 Phase 2B 的 apply、restore。

### 獨立審查交接（待執行）

審查者使用指定主機，先核對 Windows 主機與 WSL，再核對工作區。使用目前共用工作區的未追蹤檔，勿從空白分支另建副本。唯讀檢閱本報告、計畫及上述變更，核對 `git --no-optional-locks status --short --branch -uall`，重跑上述離線指令。另以獨立計數確認英文新增、移除、同 ID 改文、可重用數，檢查損壞的快取和未知版本能否被誤判為通過。只回報問題、證據與未驗項目，不修改檔案、不下載資料、不操作安裝版、不提交、不進入 Phase 2B。
