# t3code-zh-tw 版本紀錄

套件版本與 T3 Code 官方版本分開編號。每一版分別記錄已實測的相容範圍。

## v0.1.0（2026-12-27）

首版台灣繁中 Custom Frontend。已在 Windows 桌面版 T3 Code (Beta) **v0.1.18** 驗證，對應上游 [54edf6af83e7](https://github.com/pingdotgg/t3code/commit/54edf6af83e72fefa86c2977afdd762b9075101c)。

### 功能

- Web GT 共 11,905 個訊息 ID，搭配 47 個台灣用語詞條。涵蓋複數、序數、條件分支及行內元件。保留其他語系和英文回退。
- 支援手動選擇「繁體中文（台灣）」及 Windows 系統語言 `zh-Hant-TW`。保留使用者指定的語言及其他地區的回退規則。
- 提供 `check`、`diff`、`validate`、`apply`、`restore`。可比較版本差異、檢查譯文、建置獨立 Web 前端並還原前一份建置。

### 驗證與還原

- Python 28 項及 Vitest 4 項通過。Playwright 與 Windows Electron 均核對 11,905 筆打包譯文。已實測重啟、語言切換及回到官方內建前端。詳見 [Phase 3 報告](docs/report/phase-3.md)。
- 語言檔 SHA-256 為 `27a4d4206dff06bf91d1fe60304f9e668869d75442fd0a57a605f34d4a886f0e`。
- 本次驗證的 Web 前端 SHA-256 為 `b062abe6e7890c192b5f03e1c84dca3de648e1ef097192a438cbf44371f82d41`。Git 未收錄本機的建置和備份。新工作區需依 [README](README.md#新工作區準備) 建置。
- 回到官方介面請先選回原語言，再使用 [Restore Bundled Frontend](README.md#切回官方桌面介面)。CLI 的 `restore` 只切換專案內的 Web 建置。

原生選單、Mobile 及後端動態文字不在本版翻譯範圍內。官方升級後請先核對相容性，已實測的版本只有 v0.1.18。
