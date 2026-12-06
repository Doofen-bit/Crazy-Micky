# InfoVis 期末匯報準備指南（12/7 週一）

教授的要求可以濃縮成五點：**7 分鐘、三人都要講、直接用網站講（不用投影片）、先講目的、最後給 takeaway**。Peer review 佔匯報分數的 50%，所以要讓同學一聽就懂、記得住。

講稿：`docs/Final_Presentation_Script_7min.md`（Word 版：`.docx`）。分工如下：

| 部分 | 誰 | 內容 | 時間 |
|---|---|---|---|
| 1 | Yixuan | 目的 + 實驗介紹（網站最上方 → 實驗圖解） | 0:00–1:35 |
| 2 | Jinyu | 數據展示：跟著三步故事走 View 1–4，講結果 | 1:35–4:10 |
| 3 | Yi Yao | 設計選擇 + 程式與網頁怎麼做（點 3D 大腦示範聯動） | 4:10–6:10 |
| 4 | Yixuan | Takeaway（捲到網頁最底部） | 6:10–6:40 |

整場由 **Yixuan 操作電腦**，講稿裡 ▶ 開頭的行就是操作步驟。

## 今晚（12/6）

1. **各自讀自己的部分，計時。** 用手機計時大聲讀：Yixuan 第 1 部分 ≤ 1:35、第 4 部分 ≤ 0:30；Jinyu ≤ 2:35；Yi Yao ≤ 2:00。超時就刪，講稿末尾有「先刪哪裡」。
2. **改成自己的話。** 講稿是草稿。用自己習慣的說法改寫，Q&A 時才答得出來（GB 和 InfoVis 的 AI 政策都要求理解內容）。
3. **Yixuan 練熟操作。** 連續做一遍，不出錯：
   1. 網站在最上方，指向標題和「Made for readers with no biology background」
   2. 捲到「The experiment in 30 seconds」
   3. 點故事按鈕 1
   4. 下拉選單切到 Susceptible vs control，再切回 Resilient vs control
   5. 點故事按鈕 2
   6. 點故事按鈕 3
   7. 往上捲，點 3D 大腦上綠色的 Hb
   8. 滑鼠停在控制列的 "adjusted p" 上 2 秒
   9. 捲到最底部「The takeaway」
4. **三人完整排練兩次**（可以線上），目標 6:30–6:45，並練習交接句：
   - 「Jinyu will show what the data say.」
   - 「Yi Yao will explain how we designed and built this.」
5. **準備 Q&A。** 講稿最後有 9 題，已標好誰回答。每人把自己的題目練到能用一兩句話講完。

## 明天上課前（提早 10 分鐘）

- 筆電充滿電，帶充電器和 HDMI / USB-C 轉接頭。
- 關掉通知（Windows 專注模式），其他分頁和視窗全關。
- Chrome 打開 https://doofen-bit.github.io/Crazy-Micky/ ，先往下捲一遍讓資料全部載入，然後按 **Reset all**、回到頂部、F11 全螢幕、縮放 90%。
- 接上投影機後確認 View 1 和 View 2 並排可見。如果太擠，縮放改成 80%。
- **網路備案 1：** 第二個分頁開本機版。雙擊 `start_explorer.cmd`（需要 Python）→ http://localhost:8000。
- **網路備案 2：** `docs/Presentation.pdf` 裡有各個 View 的截圖，可以邊翻邊講。
- 計時：請一位同學或用手機，在 6:00 時給手勢。

## 現場

- 每人講完自己的部分後讓出位置；Yixuan 一直站在電腦旁。
- 互動出錯不要停下來修，照講稿繼續，下一個 ▶ 步驟依然有效。
- 結尾停在「The takeaway」畫面，直到 Q&A 結束。

## 提交（Gradescope，group submission）

教授要求以小組方式提交 **source code** 和 **GitHub Pages URL**。課程指南寫的期限是 12/11，最終報告也是那天交。

1. 由一人提交，在 Gradescope 裡把另外兩位加入小組。
2. 上傳：
   - **原始碼**：`Stress_Atlas_Source_Code.zip`（在 `Visualization` 資料夾裡，由 GitHub 版本打包），或用 Gradescope 的 GitHub 選項直接連 repo `Doofen-bit/Crazy-Micky`。
   - **網址**：https://doofen-bit.github.io/Crazy-Micky/ （`docs/Gradescope_Submission.md` 裡有可以複製的說明）。
   - **跨課聲明**：`docs/Cross_Course_Statement.pdf`。
3. 舊的 `Stress_Atlas_Submission.zip`（11/23）已經過時，不要上傳。

## 跨課聲明（兩門課共用同一數據集）

- 檔案：`docs/Cross_Course_Statement.md` / `.docx` / `.pdf`。
- **先填剩下的空格（▢）**：Yiwen Xu 的 NetID、GB 教授姓名、兩位教授同意的日期。在 `.docx` 裡改好後另存為 PDF。
- 四位相關同學（InfoVis 三人 + Yiwen Xu）看過並簽名。
- InfoVis 交到 Gradescope；GB 附在書面報告提交處，或照 GB 教授的指示交。
- 聲明的重點：**數據、預處理和 DESeq2 流程是共用的，兩邊都會註明；InfoVis 只評視覺化設計、互動和網站；GB 只評生物學分析、解讀和驗證提案；兩門課不交同一份文字或圖。**

## GB 匯報（12/8）提醒

- GB 要求 25–30 分鐘，內容是：選擇數據集的理由、DEG 與功能註釋、advanced analysis、downstream validation proposal，再加 .Rmd + .html workbench。**不要直接用 InfoVis 的 7 分鐘講稿。**
- 可以展示網站作為輔助工具，但要說明它是 InfoVis 的作品，GB 的重點是分析與解讀。
