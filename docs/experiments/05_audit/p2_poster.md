# 查核：P2-poster（海報加入第 8 節：第二階段的探索性追蹤）

**結論：通過。沒有 blocker，也沒有 major，只有 minor。** 第 8 節的每個數字都與 `official_table.csv` 同一 `id` 的 `_pts` 欄相同；第 7 節保留的數字逐字未變；措辭規則都有遵守；我自己重新編譯的海報是一頁 A0，沒有溢出或重疊，文字與 `docs/poster.pdf` 相同。

查核對象：commit `83c7ce9`（`docs/poster/poster.tex`、`docs/poster/fig/fig_p2_pairing.pdf`、`docs/poster.pdf`、`docs/poster_preview.png`）。我沒有修改這些檔案，只寫了這份筆記。

## 1. 數字

- 第 8 節，逐項對照 `_pts` 欄（沒有再進位，也沒有用進位後的數字相減）：
  - 初始影像 M6 − M4：+0.1 [−3.2, +3.3]（`A-13-wi-M6mM4`）、−6.4 [−10.6, −2.1]（`A-25-wi-M6mM4`）、−7.0 [−12.3, −1.6]（`A-13-cr-M6mM4`）、−10.8 [−16.3, −5.2]（`A-25-cr-M6mM4`）。四列都沒有 improves，所以「It improves under no pairing」正確。
  - 持續看影像：M7 − M6 +3.3 [−1.1, +7.5]（`A-25-wi-M7mM6`）、+5.3 [+1.8, +9.4]（`A-25-cr-M7mM6`）；M7 − M4 −3.1 [−7.7, +1.3]（`A-25-wi-M7mM4`）、−5.5 [−9.9, −1.4]（`A-25-cr-M7mM4`）。
  - ΔUpdate +0.3 [−1.3, +2.0]（`D-main`）；打亂標籤的 uF 59.6 [55.5, 64.0]（`D-B7-iii-uF`）。
  - π0.5：`F-sbs-26-*`、`F-sbs-50-*` 六列中五列「same direction: yes」（`F-sbs-26-M7mM4` 為 no），六列「intervals overlap: yes」。區間寬度比我用 note 中的寬度自己算：1.57、2.24、2.43（c′ = 26），1.90、2.13、1.88（c′ = 50），範圍 1.6–2.4，正確。250 步的初始影像 −18.8 [−26.8, −10.5]（`F-50-M6mM4`）。
  - 描述項：71.3（`E-25-path`）、69.6（`E-25-m4-rmax`，與 `A-25-wi-M4` 同值）、75.5（`E-25-stac`）。
  - 圖說：c = 13 / 130 步、c = 25 / 250 步；同場景 1,190 / 188、815 / 151；跨場景 26,062 / 480、15,713 / 376，都與 A 列的 `n_pairs`、`n_scenes`、`env_steps` 相同。
- 第 7 節：以 `git diff 19217fc 83c7ce9` 逐行比對，保留下來的數字（δ = 3、1,190 / 188、815、38.6 %、29.4 %、φ = 0.20 [0.14, 0.26]、ΔFusion −0.6 [−2.6, +1.2]、+1.6 [−0.2, +3.3]、ΔVision −1.9 [−5.8, +1.9]、打亂標籤 −1.8 [−5.3, +1.7]、Swap −11.8 [−16.3, −7.3] 與 −2.1 [−5.3, +1.2]、14.1 ms、233.7 ms）與判讀標籤一字未改；結論框文字未改。區塊 1–6 只改了位置與圖寬，文字未改。

## 2. 刪減與必要項目

- 工作者報告的 13 項刪改，我逐項與 diff 對照，全部屬實，沒有未報告的文字刪改。被刪的內容：500 scenes、單獨分數 60.7 / 57.8 / 59.2、差 9.1 [6.3, 12.3]、oracle 78.5 vs 83.4、fixes 31.7 / breaks 38.0、ActProbe +0.4 [−0.9, +1.7]、954,241 參數、ΔVision 的方向說明（mid-episode +3.3 移到第 8 節）、控制 48.2 / 50.0 與舉起物體的探針、「no M1–M7 beats STAC-Single」。
- 第 7 節必須保留的項目都在：兩個主要結果與判讀（ΔFusion「gain is limited (below δ)」、ΔVision「gain is limited (below δ)」並附「a stricter reading gives "not judged"」與「Neither reading supports an improvement」）、打亂標籤的 M7 − M6、Visual Swap、成本、圖。

## 3. 措辭規則

- ΔUpdate：先出現「not judged: a control failed」標籤，再出現數字；沒有單獨寫「排除 3 點以上的增益」；事後讀法沒有提；寫「No reading supports an improvement」。
- 第 8 節標題有「exploratory」，問句寫「Rules fixed in a dated addendum before the numbers」與「not an independent validation」。
- π0.5：寫「retrained on its own rollouts」「low power」「1.6–2.4× wider」，沒有說兩個 Policy 結果相同，也沒有用「zero-shot」。
- 描述項標為「Descriptive, not pre-specified」，只列數字，沒有比較結論。
- 沒有「vision is useless / works」或定位失誤時間的說法。結論框「The first image did not improve … under any pairing; later images did not lift it above that monitor (exploratory)」與表一致（M6 − M4 沒有 improves；M7 − M4 同場景無法區分、跨場景 lower）。
- 建議第 4 點與 Code and limits 的新句子都有加入。

## 4. 編譯與目視

- 我在 scratch 的新目錄用 `build_docs.sh` 的同一個 tectonic 與 `TECTONIC_CACHE_DIR` 只編譯海報：1 頁，2383.94 × 3370.39 pt（A0）。PDF metadata 只有 Creator tectonic / Producer xdvipdfmx。唯一的 overfull（15 pt，`\end{tcbposter}`）我用 `19217fc` 的舊原始碼另外編譯確認，修改前就有。
- 我的 PDF 與 `docs/poster.pdf` 的 `pdftotext -layout` 輸出完全相同（位元組只差在日期 / ID）；以 36 dpi 重畫的預覽與 `docs/poster_preview.png` 位元組相同（1192 × 1686）。`fig_p2_pairing.pdf` 與 `complementarity/figures/09_phase2_summary/` 的檔案相同。檔案都小於 3 MB。
- 50 dpi 全頁與 120 dpi 的區塊 1、2、7、8、底部兩框裁切我都看過：沒有溢出、重疊或被切掉的文字；第 7、8 節結論框與 Code and limits 的文字離框邊很近但在框內；三位作者的中文姓名都在；內文仍是 23 pt，圖說與 Code 框是原本的 22 pt。
- 隱私：tex 與 PDF 中沒有主機名、絕對路徑、e-mail；`gclinian` 只出現在原本就有的 repo 網址；「RTX 3090」是原本就有的 GPU 型號，不是識別碼。

## 5. Minor

1. 第 8 節的圖印出後內部文字約 8 pt（圖寬 0.53 欄、原生 7 吋放大約 1.2 倍），在 A0 上偏小；區塊 1、2 原有的圖也被縮小（0.80 → 0.66、0.50 → 0.44），圖例更小。與區塊 4 的圖同一級，不違反「內文不小於 23 pt」的限制，但可讀性下降。
2. 第 8 節第 2 點沒有寫出判讀詞；`A-25-cr-M7mM6` 依表是「improves」，海報只列數字。沒有違規，但讀者看不出這是唯一改善的一列（以及 summary 要求的附註：比較基準 M6 本身低於 M4——海報以「against the first-image monitor」與 M7 − M4 的數字間接表達）。
3. 圖的標題帶被裁掉，其中「mean of 3 training seeds」與 M4 / M6 / M7 的定義沒有出現在旁邊的圖說；被裁掉的文字仍留在 PDF 的文字層（看不到，`pdftotext` 抓得到「Vision by pairing (exploratory)…」）。
4. π0.5 的配對數（127–158）沒有寫；任務第 4 點的「pairs at both cutoffs」可能是要求寫出。
5. 建議第 4 點寫「scored like the monitor; … also labels that never see the outcomes」，報告工作區的版本是「scored exactly like the monitor; … add a control whose labels never see the outcomes」，意思相同，字面待統一。
6. 第 8 節標題 34 pt，其他標題 38 pt。
