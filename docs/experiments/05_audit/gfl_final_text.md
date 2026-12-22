# 查核：gf_learning_v1 結果的判讀、用語與四份稿件的一致性（第一輪）

- 查核者：gflexamtext（獨立查核，沒有參與撰寫）
- 時間：2026-12-22 18:08（台北時間）
- 查核的版本：`main` = `3aeb886`
- 結論：**未通過**（1 項 major、7 項 minor、4 項 nit）

## 1. 查核範圍與依據

- 依據：`complementarity/results/gf_learning_v1/contrasts.csv`、`metrics.csv`、`perm_replicates.csv`、`training_summary.csv`、`checks.json`；`docs/plan/PLAN_GF_LEARNING.md` 第 0、5、8、9 節與第 13 節全部紀錄；`docs/plan/PLAN_GATED_FUSION.md` 第 7 節；常設規則第 3 條。
- 逐句讀過的稿件：
  - `docs/report/main_rq4.tex`：摘要（第 79–87 行）、Sec. 6.1（`sec:gfl`）的說明段與 `%%% GL-RESULTS-BEGIN/END` 之間的結果段與兩張圖的說明（第 299–320 行）、Sec. 7 的答案與限制（第 329–346 行）、狀態表與時間表的新列（第 421、712–714 行）、新附錄 App. O（第 2184–2423 行）；另外用 `git diff 5f219e1~1 HEAD` 確認這次只刪掉佔位句與改寫實驗說明，沒有刪掉先前的數字或句子。
  - 四張圖（`docs/report/fig/fig_gfl_{A,B}_{main,full}.pdf`）用 `pdftotext` 取出文字：沒有判讀用詞。
  - `complementarity/results/gf_learning_v1/summary_zh.md`、`docs/experiments/14_gf_learning/README.md`（全文）；`tables_zh.md` 的表 2、表 3、表 4 的更正行。
  - 海報：`docs/poster/poster_content.json`（第 4 題、結論帶、限制行）、`poster_v5.tex`、`poster_v5_preview.png`，以及 `poster_v5.pptx` 的 `slide1.xml` 文字（本機用標準函式庫解壓讀取）。
  - `docs/研究報告整理_更新版.md` 全文，並與原稿 `docs/研究報告整理.md` 逐句 diff；對照 `docs/experiments/15_four_questions/ledger_A.md` 第 4 節、`ledger_B.md` 第 3–5 節。

## 2. 我自己推導的判讀（未四捨五入的值）

做法：在本機用 Python 標準函式庫讀 `contrasts.csv`（真實標籤列與 perm0 列）、`metrics.csv`（每個置換模型組的區間下界）與 `perm_replicates.csv`（五組置換的同一比較），依計畫第 5 節自己判定：水準條件 = 該比較用到的每個置換模型組下界 ≤ 0.5；差值條件 = 置換之下同一比較的區間含 0；第 0 組兩者都成立才判讀；下界 > 0 高於、上界 < 0 低於、其餘無法區分；五組中 ≥ 2 組違反時加註「對照不穩定」。每項用到的模型組：A-D10 = GF4、GF7 100% A10；A-D100 = B-D100 = GF4、GF7 100% A100；A-DD = 這四組；A-OWN7 = GF7 100% A10、A100；A-OWN4 = GF4 100% A10、A100；B-D25 = GF4、GF7 25% A100；B-DD = GF4、GF7 25% 與 100% A100。

| 比較 | 估計 [95% 區間]（×100） | 第 0 組對照 | 違反的置換組 | 我推導的讀法 | `contrasts.csv` |
|---|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, +0.6] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |
| A-D100 | −2.8 [−6.8, +1.0] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |
| A-DD | +0.4 [−0.4, +1.3] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |
| A-OWN7 | 0.0 [0.0, 0.0] | 成立 | 1、4 | 無法區分（下界 0 不大於 0）；對照不穩定 | 一致 |
| A-OWN4 | −0.4 [−1.3, +0.4] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |
| B-D25 | −2.9 [−7.5, +1.7] | 成立 | 無 | 無法區分；不加註 | 一致 |
| B-D100 | −2.8 [−6.8, +1.0] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |
| B-DD | +0.0 [−4.8, +4.9] | 成立 | 1、2、4 | 無法區分；對照不穩定 | 一致 |

違反的原因：第 1、2、4 組在 100% 的 A10 或 A100 置換模型組有下界高於 50（例如第 4 組 GF7 100% A10 的下界 54.5）；差值條件只有第 4 組的 A-DD 不成立（[−6.1, −0.4]）。第 0 組下界高於 50 的兩組（GF4 25% A10、GF7 25% U700）不被任何判讀比較用到。`training_summary.csv` 中真實標籤各組「有過度擬合跡象」的比例是 91.7%–100%，全部 41 組是 90%–100%，與文中一致。

## 3. 發現

### Major

**M1　A-DD、B-DD 在摘要與結論中沒有與兩組各自的變化並列（計畫第 5 節「A-DD、B-DD 一律與兩組各自的變化並列」；常設規則第 3 條）。**
- `main_rq4.tex` 第 86 行（摘要）：「the gated image comparison changes by \Vci{GL-A-DD} … and by \Vci{GL-B-DD} …, neither of which can be distinguished from zero」，沒有 A-OWN7 / A-OWN4 與 B-OWN7 / B-OWN4。
- `main_rq4.tex` 第 336 行（Sec. 7 的 RQ4 答案）：同樣只有 A-DD、B-DD。
- `研究報告整理_更新版.md` 第 18 行（摘要）與第 246 行（四、結論）：只寫兩項差中之差的讀法，沒有兩組各自的變化。
- `summary_zh.md` 第 241 行（第 6 節「可以說」的 B-DD 一條）：B-DD 單獨出現；同檔第 89 行有並列，但這一條沒有。
- 讀法本身都正確，這些句子也沒有寫成影像模型進步；但計畫把「一律並列」寫成固定規則，所以列為 major。修正只需在每處加一個子句，例如「GF7 的 A100 − A10 為 0.0（兩種規則選到同一份權重），GF4 為 −0.4；從 25% 到 100%，兩組各自 +7.2（僅描述）」，數字用巨集。

### Minor

1. `main_rq4.tex` 第 2420 行（App. O, Checks）仍寫 `history.csv.gz` 與 `oof_scores.csv.gz`「exceed the size limit of the repository and stay on the server」。這兩個檔在 `10dda23` 已分段提交，可以合併並比對 sha256；句子過時。留在 server 的只有 `oof_scores_perm_reps.csv.gz`。同段第 2421 行只寫重算「is recorded in gfl_results.md」，沒有寫結果，建議在重算第二輪之後補上。
2. 報告 Sec. 7 的 RQ4 答案（第 336 行）只寫「two exploratory training experiments」，沒有「added after all earlier results」；常設規則第 3 條要求地位隨結果出現（摘要第 86 行與限制段有「added after the freeze」）。
3. 海報（JSON、TeX、PPTX 三者相同）：第 4 題的答案「No difference can be distinguished from zero, also with long training or fewer training scenes」是一個無差異的結果，但限制行沒有寫新實驗的範圍（100 輪、4 格設定、這個門控模型、25–100% 的訓練場景、不外推到更多資料）；列註只有「100 epochs」與「25 % of training scenes」。報告與繁中更新版都有這些限制。
4. 海報只畫 A-D100 與 B-D25，沒有出現兩個主要讀法 A-DD、B-DD（`_rows_note` 說明了理由）；「fewer scenes」那一列回答的不是 B 的問題（資料增加時 Δ 是否改變）。讀法正確，但三份稿件的核心數字不同，見第 4 節。
5. 報告正文第一次用到 BCE（第 307 行圖說、第 319 行）時沒有定義；「grid cells」（第 319 行）在正文也沒有說明是 lr × weight decay 的 4 組設定。第 301 行用的是「validation loss」。建議第 301 行寫一次「validation loss (binary cross-entropy, BCE)」與「four grid cells of learning rate and weight decay」。
6. `研究報告整理_更新版.md` 的差異表不完整：摘要「但當偵測器已知動作指令與手臂狀態時」的「但」被刪掉，差異表沒有列出，與第 290 行「沒有列出的文字與原稿逐字相同」不符。
7. `研究報告整理_更新版.md` 中同一種讀法的用語不一致：第 240 行「兩者的差 +3.6 也與 0 無法區分」，其他差值都用組內的「目前無法確認差異」；第 179、198 行用「與 0 的差異（同樣）目前無法確認」。依計畫第 5 節，差值的「無法區分」在繁中稿統一寫成「目前無法確認差異」（水準對隨機的「與隨機排序無法區分」可以保留）。

### Nit

1. `研究報告整理_更新版.md` 差異表第 4 列的「原稿」欄寫「影像能幫助辨認物體是否抬高」，原稿是「是否已經抬高」。
2. `研究報告整理_更新版.md` 第 7 行的時間是 17:25，但 `3aeb886` 之後又改了「尚未完成或待確認」一節。
3. 海報列註「exploratory, added later」比規定的地位寫法短；意思相同，可保留。
4. 海報限制行「the report adds π_{0.5} for 04」可能被讀成第 4 題的全部列都有 π₀.₅；新實驗只有 SmolVLA（報告與繁中稿都有寫明）。

## 4. 逐項檢查（a）–（f）

- **(a) 判讀**：8 項判讀比較在報告（結果段、表 `tab:gfljudged`、App. O）、`summary_zh.md`、`14_gf_learning/README.md`、`tables_zh.md`、海報兩列與繁中更新版中，讀法都與第 2 節我推導的一致（全部「無法區分／cannot be distinguished from zero／目前無法確認差異」）。沒有暫不判定的量。「對照不穩定」的註記放在 7 項上，B-D25 沒有加，其他地方都沒有加錯。描述性的量（A-rank、U700、GF6、50% 與 75%、子集 2 與 3、合併、五組置換、各 seed、REG、REF-M）沒有判讀用詞或效果動詞；子集 2、3 中區間不含 0 的列只寫「區間不含 0／整段在 0 以下」並標描述，可以接受。
- **(b) 寫法限制**：A-DD 的點估計只來自 GF4、不是影像模型進步，報告、`summary_zh.md`、README 與繁中稿都寫到；但摘要與結論沒有並列各自的變化（M1）。「過度擬合的跡象」只用計畫的定義、報比例、標描述。結果段與 App. O 都限於測過的設定，並寫明不談更多資料；繁中稿寫明不外推、沒有在 π₀.₅ 上重做。A-rank 沒有被當成影像價值的證據（報告第 2274 行明寫）。沒有與 E1、E2 合併。沒有禁止的句子（grep：useless、understands、better than、not the reason、equal、相同、無用、縮小、進步都只出現在「不能說」的清單或無關的上下文）。+4.8 在報告第 297 行、表 `tab:gfldesc` 的說明、`summary_zh.md` 第 233 行、README 第 402 行、繁中稿第 18、204、246 行都與 −3.3 及置換的 +4.5 一起出現。先前的判讀（V4 三項暫不判定、`gf25_v1`）在報告 App. O 狀態段、README 第 3、402 行、`summary_zh.md` 第 233 行寫明不變。地位：除 minor 2 與 nit 3 之外每處都有。
- **(c) 摘要與結論**：兩個實驗的子句沒有說得比讀法多；RQ4 的答案（加入影像沒有確立能改善預測）仍有支持；限制段寫了 100 輪、4 格、一個門控模型、25–100%，以及 7 / 8 的對照不穩定。缺的只有 M1 的並列與 minor 2 的地位。
- **(d) 一致性**：見下面的差異清單。四題順序（任務難度、起始場景、手臂是否卡住、影像）與作者（林冠辰、邱品諺、蔡承恩，報告用 `\authornames` 以中文排版）四份一致；PPTX 與 LaTeX 版海報的第 4 題、結論帶與限制行逐字相同。
- **(e) 繁中更新版**：清單 A 第 4 節 9 條與清單 B 第 4 節 10 條共 19 條都已依清單建議的寫法套用（差異表第 2–4、6–13、15–18、21–23、25、27–29 列，以及第 5、19、26 列），自編的「40 公分」改成不帶數字的假想例（第 14 列）。LEVELS 的「39 種變體」寫成「多種變體」，理由寫在差異表（沒有巨集），可以接受。作者的章節結構與語氣保留，新內容只插在三.4 與文末。A、B 新小節的讀法正確，各自的變化在正文並列（第 217、223 行）。差異表缺一處、一處誤引（minor 6、nit 1）；用語不一致（minor 7）。
- **(f) 語言**：報告的新段落是平實英文，A10、A100、A-rank、U700 與對照在第 301 行第一次出現時都有一句說明；BCE 與 grid cells 沒有（minor 5）。中文文件是台灣用語的繁體中文。所有查核檔案都沒有 leverage、delve、quietly、load-bearing、honestly，也沒有 emoji。隱私：在這些檔案中搜尋 server 名稱、鏡像路徑、家目錄、使用者名稱與 e-mail，唯一的命中是公開的 GitHub 網址（既有，刻意的）。

## 5. 四份稿件之間的差異清單

1. **A、B 的核心數字不同**：報告正文與繁中更新版用主要讀法 A-DD +0.4 [−0.4, +1.3] 與 B-DD +0.0 [−4.8, +4.9]（815 對），並列各自的變化；海報（TeX 與 PPTX）只畫判讀比較 A-D100 −2.8 [−6.8, +1.0] 與 B-D25 −2.9 [−7.5, +1.7]（815 對），沒有 A-DD、B-DD。四份的讀法一致（都是無法區分）。
2. **B 的說法方向不同**：報告與繁中稿寫「訓練場景從 25% 增加到 100%」；海報寫「fewer scenes／fewer training scenes」（25%）。
3. **限制**：報告與繁中稿寫出 100 輪、4 格設定、這個門控模型、25–100%、不外推到更多資料；海報的限制行沒有這些（只在列註寫 100 epochs 與 25 %）。
4. **地位的寫法**：報告「exploratory training diagnostic added after all earlier results」（Sec. 7 答案只有 exploratory）；繁中稿「追加的探索性訓練診斷／原研究完成後追加」；海報「exploratory, added later」。意思一致，長短不同。
5. **「對照不穩定」的位置**：報告與繁中稿標在 A-DD、B-DD（及其他 5 項）；海報標在 A-D100 一列、B-D25 一列不標。依各自呈現的量都正確，沒有矛盾。
6. 四題順序、作者、樣本數（815 對、151 個場景）、正負號與區間：四份之間沒有不一致。LaTeX 版與 PPTX 版海報之間：沒有差異。

## 6. 結論

8 項判讀比較的讀法、對照判定與「對照不穩定」的註記，在所有稿件中都與我從 `contrasts.csv`、`metrics.csv`、`perm_replicates.csv` 推導的結果一致；沒有錯的數字，也沒有不允許的判讀用詞或禁止的句子。未通過的原因只有 M1：報告與繁中更新版的摘要與結論（以及 `summary_zh.md` 的一條）沒有把 A-DD、B-DD 與兩組各自的變化並列，違反計畫第 5 節的固定寫法。M1 修正後，minor 1–7 也建議一併處理，再做第二輪。
