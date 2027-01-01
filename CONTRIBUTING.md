# 貢獻指南

謝謝你願意幫忙讓 T3 Code 的繁體中文更好。

## 回報翻譯問題

開 Issue 時請附上 T3 Code 版本、出現位置（截圖最好）、目前譯文與建議譯法。台灣慣用詞優先於直譯，例如「設定」而非「設置」、「檔案」而非「文件」（指 file 時）。

## 修改譯文

- 正式語言檔在 `locales/zh-TW.json`，台灣詞庫在 `glossary/taiwan-terms.json`
- 改完請跑驗證，確認沒有重複鍵、未知 ID 或空譯文：

```bash
python3 -B -m scripts.zh_tw validate
```

- 元件與變數可依中文語序調整，但各分支內的名稱、數量、元件編號及程式碼內容須保留
- 產品名稱、程式碼和部分技術名詞保留英文

## 跟上游新版本

上游發新版後，先用 `diff` 比對訊息差異，再移植變動的翻譯：

```bash
python3 -B -m scripts.zh_tw diff v0.1.18 <新版本>
python3 -B -m scripts.zh_tw check <新版本> --details
```

未經驗證的版本不要直接宣稱相容；`check` 通過並實際建置、啟用確認後，再更新 README 的相容版本。
