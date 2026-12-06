# GB 期末匯報準備指南（12/8 週二 11:15）

GB 的要求：25–30 分鐘匯報加 Q&A；12/11 交書面報告和 code workbench（.Rmd + .html）。評分項目是 content、delivery、visual design、teamwork、Q&A。

**檔案**
- 投影片：`docs/gb/GB_Final_Presentation.pptx`（PDF 備份：`.pdf`）
- 講稿：`docs/gb/GB_Speaker_Script.md` / `.docx`，備註欄裡也有
- 圖和程式碼：`analysis/GB_Final_Figures.Rmd` / `.html`

| 投影片 | 誰 | 內容 | 預估時間 |
|---|---|---|---|
| 1–7 | Yixuan | 開場、選數據集的理由、研究問題、實驗設計、資料準備、QC（測序深度、PCA） | 約 8 分鐘 |
| 8–15 | Jinyu | 課堂 pipeline 與調整、dispersion、DEG 數量、cutoff 穩健性、火山圖、heatmap、GO 富集 | 約 8.5 分鐘 |
| 16–23 | Yiwen | 進階分析（時間特異性、resilient vs susceptible、腦區重疊）、Kcnk2、驗證提案、局限、結論 | 約 9 分鐘 |
| 24 | 全體 | References / AI 與跨課聲明，Q&A 時停在這頁 | — |

講稿按每分鐘 125 字估算約 23.5 分鐘，加上指圖、停頓和交接，正好落在 26–28 分鐘。

## 時間線

- **今晚（12/6）：** InfoVis 優先（明天要講）。GB 這邊每人先讀自己的部分，對照圖確認每個數字。
- **12/7 晚上：** GB 三人完整排練一次並計時。排練後修改講稿，再排練一次。
- **12/8 上課前 15 分鐘：** 接投影機，用簡報者檢視（Presenter View）開 PPTX，確認字型和圖都正常顯示。

## 每人要做的事

1. **用自己的話改寫講稿。** GB 的 AI 政策寫明，不能直接複製貼上 AI 產出的內容，Q&A 時也可能要你解釋做法。講稿只是草稿，改成自己會說的句子，並確定每句都理解。
2. **讀懂自己負責的圖。** 每張圖都要能一句話講清楚：橫軸、縱軸、顏色各代表什麼，以及這張圖的結論。
3. **知道自己負責的程式碼。** 以下都在 `analysis/GB_Final_Figures.Rmd`，部分在 `analysis/run_analysis.R`：
   - Yixuan：樣本表和標籤審核（`scripts/verify_label_provenance.py`、`docs/metadata-content-matching.json`），以及 Rmd 的 design、libsize、PCA 段落。
   - Jinyu：`run_analysis.R`（過濾、size factor、DESeq2、contrast），以及 Rmd 的 dispersion、counts、volcano、heatmap、go 段落。
   - Yiwen：Rmd 的 5a–5d 段落（timecourse、rvs、overlap、kcnk2），以及驗證提案的邏輯和參考文獻（Heurteaux 2006、Mazella 2010）。
4. **練 Q&A。** 講稿最後有 10 題，已標好誰回答。每人把自己的題目練到 30 秒內講完。

## 講的時候要注意（容易被問倒的地方）

- **不要說「resilient 是完全不同的程式」。** 正確說法：susceptible 小鼠的變化方向相同，只是小得多（約 1/3）；resilient 小鼠的變化大約強 3 倍。
- **「ZT16 顯著、其他時間不顯著」不等於正式的交互作用檢定。** 主動說出這個 caveat，會加分。
- **Hb 的 translation / 核糖體結果要保守。** 可能受技術因素影響，而且在 2 倍 cutoff 下 Hb 的峰值會變小。
- **Kcnk2 的「矛盾」是提案的賣點。** 全身剔除 TREK-1 有抗憂鬱效果，我們看到的卻是 resilient 小鼠 SCN 在夜間升高，所以要用實驗區分「原因」和「代償」。
- **3D 大腦圖是示意圖**，來自 InfoVis 網站。

## 交接句（讓 teamwork 看起來順）

- Yixuan → Jinyu：「…it tells us group differences must be found gene by gene. Jinyu will now show that model.」
- Jinyu → Yiwen：「…Yiwen will now go beyond these standard plots.」

## 設備與備案

- 筆電、充電器、HDMI / USB-C 轉接頭、翻頁器。
- PPTX 和 PDF 各存一份到 USB 隨身碟和雲端。如果教室電腦沒有 Segoe UI / Georgia 字型，就用 PDF 播放。
- 每人講自己的投影片、自己翻頁。

## 書面報告與 workbench（12/11 11:15）

- 結構照 GB 指南：Introduction → Results（附圖，可直接用 `docs/gb/figures/`）→ Interpretation → Downstream proposal → References。
- **Code workbench：** 交 `analysis/GB_Final_Figures.Rmd` 和 `.html`（課堂 pipeline 的圖和進階分析）。也可以一起交 `analysis/Stress_RNAseq_Workbench.Rmd` 和 `.html`（資料審核和 DESeq2 模型）。重新產生 html 的方法：

```powershell
& 'D:\R-4.6.1\bin\Rscript.exe' scripts/render_gb_figures.R
```

- **AI 使用聲明：** 照 GB 政策，寫出用了哪個工具、連結、一兩句說明用途（投影片第 24 頁已有範例）。
- **跨課聲明：** 附上 `docs/Cross_Course_Statement.pdf`。記得先填好 Yiwen 的 NetID、GB 教授姓名和同意日期。
- **報告文字由組員自己寫，** 不要和 InfoVis 的報告共用段落（跨課聲明裡承諾過）。
