# 發行候選產物

本流程準備供人工審查的 ZIP，不會自動建立 Release 或上傳公開附件。專案版本和上游 T3 Code 版本分開記錄；新的上游版本須先完成相容驗證。

1. 在確認的提交上執行 GitHub Actions 的 **Validate and test**，並手動執行 **Build release candidate**。後者依固定上游 commit 與 SHA-256 準備來源，建置 Web，執行建置檢查、Vitest 和 Playwright 打包測試。
2. 從該次 run 的 artifact 下載 ZIP 和 SHA256SUMS，確認 run 指向預計發布的提交，並重新核對 ZIP 摘要、解壓內容及授權聲明。ZIP 的 frontend 資料夾包含 index.html 和完整靜態資源；build-info.json 記錄上游版本、commit、來源及翻譯摘要。
3. 對解壓後的前端，使用對應 Windows 桌面版本的隔離設定檔，驗證首次載入、繁中、語言切換、重啟和還原官方前端。記錄桌面版本、產物摘要、結果及限制。不得僅由瀏覽器測試推論 Desktop Bridge 相容。
4. 維護者完成獨立審查並確認發行版本後，才把相同 ZIP 和 SHA256SUMS 加到相應 GitHub Release。Release 說明需列出套件版本、相容桌面版本、上游 commit、變更、校驗方式與已知限制。

一般 push 的 CI 不會建置完整桌面程式，也不會自動修改相容版本。每日上游報告只是異動偵測；確認相容需要人工更新版本基準、測試及文件。
