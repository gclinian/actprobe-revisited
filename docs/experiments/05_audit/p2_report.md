# 查核：P2-report（課程報告加入第二階段）

**結論：通過（沒有 blocker 或 major），有 7 個 minor。** 數字、措辭規則、版面限制、建置與隱私都符合要求；minor 是措辭容易誤讀、B7 檢查的編號、超出指定行數等，見第 5 節。

查核對象：commit `844ad0e`（`docs/report/main.tex`、`docs/report/fig/fig_p2_*.pdf`、`docs/report.pdf`），與它前一個 commit 比對（`git diff 844ad0e^ 844ad0e`）。我沒有修改工作者的任何檔案，只寫了這份筆記。

## 1. 數字（全部與 `official_table.csv` 對照）

我把 diff 中新增文字、表與圖說的每個數字，依量、cutoff、配對與 Policy 對到同一 `id` 的列，points 直接比 `point_pts`、`lo_pts`、`hi_pts`（沒有再進位），配對數 / 場景數比 `n_pairs`、`n_scenes`。

- 摘要 (7)：−6.4（`A-25-wi-M6mM4`）、−18.8（`F-50-M6mM4`）、+0.3 [−1.3, +2.0]（`D-main`）。相符。
- 第 7 節新段落與 Reading：`A-13-wi-M6mM4`、`A-25-wi-M6mM4`、`A-13-cr-M6mM4`、`A-25-cr-M6mM4`、`A-25-wi-M7mM4`、`A-25-cr-M7mM4`、`A-13-wi-M7mM4`、`D-main`、`F-50-M6mM4`。+3.3 是第 7 節原有的數字。相符。
- 「六個差值有五個方向相同、區間都重疊、寬 1.6 到 2.4 倍」：我用 `F-sbs-*` 的 note 自己算了寬度比（2.43、1.57、2.24、1.90、2.13、1.88），也逐一檢查了方向與重疊（重疊最小的是 250 步的 M6 − M4：−0.1063 與 −0.1047）。結果與更動紀錄 5 相同。
- 表 8：12 個水準、12 個差值、4 個 D（含限定版）及其配對數 / 場景數（27,252 / 480、16,528 / 376、7,828 / 188、4,316 / 151），以及表頭的配對數，全部相符。
- 附錄 A.2：Logistic Regression 的 22 個差值與 D 的區間都包含 0（`A-LR-*`），所以「每個區間都包含 0」正確。`B-log-3m2` 是 +0.034 [+0.017, +0.051]，正號表示變差；`C-25-*` 的 0.472、0.524、0.489，以及 7（3–30）、1（0–3）、1（0–4）。都相符。
- 附錄 A.3：`D-B7-ii` 是 0，共 240 個模型；`D-B7-iii-diff/uF/uR`；`D-25-uF/uR`；`D-diag-bern-*-scene`；`D-diag-glob-*-scene/seed`；`D-diag-H` 是 not established；`D-diag-leak` 是 not suspected；`D-25-M4cur`、`D-25-uFmM4`、`D-25-cr`、`D-25-logloss`；`D-cost-*` 的 12 個值。「三種標籤做法下 uF − uR 的區間都包含 0」也正確（wt02、bern、glob）。
- 附錄 A.4：`E-13/25-path`、`E-13/25-last5`、`E-13/25-stac`、`E-13/25-m4-rmax`。相符。
- 附錄 A.5：`F-ctl-wt-*`、六個 `F-26/50-*` 差值、158 / 79 與 127 / 69、`F-share-26/50`（各 54 對）、`F-loto-50-M6mM4-hi`（9 / 9）與 range（−20.9 到 −14.7）、`F-loto-50-M7mM4-hi`（8 / 9）、`F-loto-26-M6mM4-lo`（4 / 10）、`F-49-M7mM6`、`F-LR-26-M7mM6`。相符。
- 四個圖表說明裡的配對數 / 場景數（含 same-task 的 27,252 / 480 與 16,528 / 376）相符。
- 背景事實：16 December 2026、更動紀錄 1–5 的時間順序、1,500 筆完成紀錄、三次完全相同的重複、141 筆失敗，與追加約定或表 7 相符。

**沒有發現與官方表不同的數字。**

## 2. 原有文字與數字

diff 中被刪掉的行只有：兩行原始碼註解（作者名的說明，依任務 A.8 改寫，pdfLaTeX 的 `\PackageError` 防護仍在）、五個圖寬、貢獻 (vi) 與建議 (4) 兩句（只在句尾加字，原文保留）。沒有刪掉任何一句正文，也沒有改到任何原有數字。工作者的報告列出了全部改動。浮動體間距改小後，原有圖表的位置有移動（例如 Fig. 1 移到第 3 頁），我看過每一頁，沒有問題。

## 3. 措辭規則

- ΔUpdate 每次出現都先寫「not judged / 一項對照失敗」，出現在摘要、第 7 節、Limitations、Conclusion、A.3、A.6 與圖 8 的說明。事後補記的讀法只在 A.3 出現一次，標明是事後記錄，後面接「兩種讀法都不支持改善」。全文沒有單獨寫「排除 3 點以上的增益」。
- 「improves」只用在下界大於 0 的情形（A.2：跨場景、c = 25 的 M7 − M6）。
- 探索性的地位在摘要 (7)、第 7 節段落的標題與第一句、附錄標題與 A.1，以及三個圖與表 8 的說明裡都有寫明。第二階段的任何結果都沒有被稱為 pre-registered。
- 全文沒有說影像沒有用或有用，也沒有說監控器能定位失誤發生的時間。A.6 用否定句明確排除這些說法，A.4 也寫了「不顯示失誤何時發生」。
- π0.5：A.5 寫了 replicate 的定義、低檢定力、寬 1.6 到 2.4 倍，以及「不是兩個 Policy 的結果相同」。
- 未預先約定的項目都有標示：中段基準標為「a description」，診斷標為「Not pre-specified」，A.4 的標題寫「descriptive, not pre-specified」，次要列寫「listed, not interpreted」。

## 4. 建置、版面、隱私

- 我在全新的輸出目錄重新建置（tectonic，使用 `build_docs.sh` 的同一個 cache），得到 12 頁、444,642 bytes。逐頁比對 `pdftotext -layout` 的輸出，12 頁都與 `docs/report.pdf` 相同。兩個檔案的 bytes 不同，只因為建立時間不同。
- log 中沒有 undefined reference 或 citation，也沒有 overfull box。BibTeX 只有 `dinov3` 缺年份一個警告，這個警告原本就有，`main.bib` 也沒有被改動。
- 第 8 頁右欄依序是「Statement on AI assistance」段落的結尾，然後是「References」標題，所以正文在第 8 頁結束。參考文獻延續到第 9 頁右欄約中段，附錄 A 從那裡開始，到第 12 頁左欄約三分之一結束。以面積估算約 2.4 頁，不超過 2.5 頁。
- 12 頁都轉成 PNG 看過，第 10、11 頁另外用 200 dpi 放大看。沒有文字重疊，表格沒有超出邊界。第 1 頁有三位作者的中文姓名，CJK 字型已嵌入。圖表說明都包含 Policy、輸入、cutoff 的呼叫次數與環境步數、計分方式、配對數 / 場景數與區間的種類。
- PDF metadata 只有 Creator 與 Producer。PDF 本身、三個圖檔、以及 main.tex 的 diff 裡都沒有主機名、絕對路徑或 e-mail。三個圖檔與 `complementarity/figures/09_phase2_summary/` 中的檔案逐 byte 相同。檔案大小 445 KB。

## 5. Minor

1. **「improves … under no pairing」容易被讀反。** 這個寫法出現在摘要 (7)、第 7 節、A.2、A.6 與 Conclusion。Conclusion 寫成「the first image improved a monitor that already reads actions and proprioception under no pairing」，很容易被讀成「在沒有配對的情況下有改善」。這個寫法來自任務本身的指定文字，文法也正確，但建議改成「did not improve … under any pairing」。
2. **A.3 的 B7 檢查編號和追加約定不同。** 報告把打亂標籤寫成 (iv)、場景不重疊寫成 (iii)，但追加約定 B7、summary.md 與官方表（`D-B7-iii-*`）都是打亂標籤 = (iii)、場景不重疊 = (iv)。報告正文裡沒有用到「B7 (iii)」這個寫法，但讀者拿報告對照 repository 時會對不上。
3. **A.2 的「M7 − M6 improves only across scenes at c = 25」漏了 same-task。** same-task 配對也有改善（`A-25-st-M7mM6` +5.2 [+1.8, +9.1]）。summary.md 在 P2-index 查核時已經把同樣的寫法改成「跨場景（以及包含它們的 same-task）」。
4. **A.1 說更動紀錄 4「precede any of its monitors」不完全精確。** 更動紀錄 4 自己寫了，在那之前已經為了確認流程訓練過一個 π0.5 模型（只記錄了驗證損失）。
5. **摘要 (7) 約 5.5 行（任務要求最多 3 行），第 7 節的新段落約 17 行（要求 12–14 行）。** 第 8 頁的硬性限制仍然成立。工作者已自行報告。
6. **圖號順序。** π0.5 的圖是 Fig. 7，One-Update 的圖是 Fig. 8，但 A.3 在 A.5 之前。工作者已自行報告。
7. **圖字偏小。** 兩張雙欄的第二階段圖印在 0.6 倍欄寬，刻度字大約 5 pt，可以讀但很小。原有的 Fig. 2、3、4、5 也縮小了寬度。工作者已自行報告前者。
