# 獨立查核：四題版報告草稿 `docs/report/main_rq4.tex` 的數字與建置

- 查核者：examrnum（獨立查核，未參與撰寫）
- 對象：commit `053d0d8`（`main_rq4.tex`、`fig/fig_rq2_time.pdf`、`rq_report_figs.py`）、`3bf5177`（`report_map.md`），以及數字清單 `6109c33`（A 半）、`eadeeec`（B 半）
- 時間：2026-12-22 14:37（Asia/Taipei）
- 方法：全部用自己寫的程式（暫存區，不進 repo）直接讀結果表重算；不採用撰寫者的筆記。
- **結論：通過（0 個 major）**；7 個 minor、數個 nit，列在第 9 節，交由撰寫者修改。

## 1. 既有與新增的 `--check`

六支 `*_report_numbers.py --check` 全部通過（v3：3,319 個巨集；v4：342；v4d：1,806；gf：213；rqa：285 個巨集、133 個 id；rqb：94 個巨集、44 個 id，另含 7 列海報資料）。各檔之間沒有重複的 id（我自己的解析：七個巨集檔共 2,360 個 id，無重複定義）。

## 2. 自行由結果表重算的巨集

自己的程式（Decimal、ROUND_HALF_EVEN、由未四捨五入的原值取整一次）重算：

- **QA / QB 巨集 118 個 id**（另含 8 個既有 id 的對照），共 219 個欄位（值、區間端點、配對數、場景數），**0 個不符**。涵蓋正文每一張表：表 2（五個設定的 Cross-task、ActProbe、Lookup、ActProbe − Lookup 與區間，來源 `audit_CV/bootstrap.csv` 與 `rqa_audit_cv_seen.csv`）、表 3 上半（`rqa_scene_decomp.csv` 的 a、c、b−c 與區間）與下半（`perturb/S0_status.csv`、`S2_same_noise.csv`、`S1_rerun_floor.csv`）、圖 2 的六個點、表 5（`03_rq3_vision/auroc_main.csv` 的 M1–M7）、正文的 RQ4 數字（`04_controls/probe_auroc.csv`、`probe_differences.csv`、`swap_main_lstm_M7_repeats.csv`、`08_second_policy/inventory.json`、`gated_fusion/fits.csv`、`selected.csv`），以及摘要與結論用到的每一個 QA 巨集。衍生量也自行重算：GAPMAX4（第四小的 |seed 平均 − lookup|＝0.0362）、NWITHIN、XTASK 的最小與最大、LOST 的十個比例（1 −（b − 50）/（a − 50））、ABOVE-A/B、REPRO-MAXDIFF（`table1_repro.json` 九格中 bundled 平均與發表值的最大差 0.857）、PT-N-RUNS、SWAP-C25-SWAPPED（20 次的平均）、GF 的 epoch 中位數。
- **正文與兩個新附錄用到的 v3 / PG 巨集**：直接由 `final_1223_v3/main_table.csv`、`progress/progress_table.csv` 重算，150 個欄位 0 個不符（含摘要的 `PG-b-c25-MOTIONL5-NEAR`、`N-A-25-wi-M7mM4`）。`P2:` 巨集對照 `09_phase2_summary/official_table.csv`（F-26-M4/M7、G-stac-13/25 皆為 within-scene，與正文的說法一致）。
- **兩個複製表的來源**：在 server 上對 `ACTPROBE_AUDIT_ROOT` 下的 `results/audit_CV/metrics_summary.csv`、`results/rep_decomp/decomp_smolvla.csv` 計算 sha256，與 `rqa_audit_cv_seen.csv`、`rqa_scene_decomp.csv` 記錄的 sha256 相同；抽看的列（STAC-Single 的 a、b、c、b−c；pi0、OpenVLA 的 full、task_prior）逐字相同。
- 另確認：`rqa_scene_decomp.csv` 的 b（同場景）＝ `P2:G-stac-13/25`（60.67 / 75.46，區間相同），所以「71.0 → 60.7，差 −10.3」用的是同一組配對的分解。表 2 的星號（GR00T、OpenVLA）與 `bootstrap.csv` 的 episode 與 task 區間一致（π₀.₅ multi-stage 只有 task 區間排除 0，正確地沒有星號）。

## 3. 正文每一個巨集呼叫與句子的對應（全部，不抽樣）

用程式列出正文（第 72–345 行）全部 202 個巨集呼叫、兩個新附錄（第 347–389 行）28 個，每一個附上前後文與巨集的註解（量、母體、截點、方向、地位），逐一比對。結果：0 個未定義；量、母體、時間點、正負號與「A − B」方向全部與巨集一致。逐項確認過的重點：

- 摘要 (2) 與第 4 節：71.0 是 contrast c（不同場景），60.7 是 b（同場景），差值是 b − c（同場景 − 不同場景），表 3 的「Same − different」方向相同。
- 第 4 節「Over 5 detectors, 46–59 %」：五個偵測器（STAC-Single、ActProbe、action-only、SAFE-MLP、SAFE-LSTM）；13 與 25 兩個截點分開。
- 第 5 節：NEAR 408 / 815 對、110 個場景；ActProbe NEAR − ALL 是逐次重抽的差值（不是由取整後的數字相減）。
- 第 6 節：M7 − M4（Early、Mid、NEAR）、ΔVision＝M7 − M6、置換標籤的 M7 − M6、swap（66.4 → 54.6，−11.8 是表中的差值而非兩個取整值相減）、GF：+4.8 與 −3.3、置換的 +4.5 同句出現，標題帶「exploratory supplement added after the freeze」。
- π₀.₅：F-26 是 26 次呼叫 × 5 步＝130 步、F-50 是 250 步；158 對、127 對 / 9 個任務正確。
- 讀法用詞：每一個「cannot be distinguished from zero / chance」「above / below zero」都與區間一致（自行核對下界與上界）；沒有「equal」「no effect」等用詞；沒有把置換值從真實值扣掉。
- 新實驗 A、B：只有設計描述（與 `PLAN_GF_LEARNING.md` 第 2、3、5 節一致：A10 / A100 / A-rank、25 / 50 / 75 / 100 %、置換對照在 25 與 100 %、同 815 對）與已存在的 gf25_v1 訓練描述（180 次全部提前停止、最多 51 輪、中位最佳輪次 8 / 2 / 3）；`GL-RESULTS` 區塊只有註解與一句「Results … are added after their formal evaluation.」，**沒有任何 A、B 的結果**。

## 4. 正文與兩個新附錄中直接打字的數字

用程式去掉巨集、引用、標籤、註解後列出所有數字，逐一判斷。沒有任何結果值是直接打字的。直接打字的只有：研究問題編號、M1–M7 / GF4–GF7 等名稱、AUROC 定義的構造例（2 敗 3 成、75）、60 % / 0.6 的 lookup 示例、讀法常數 ±3 與 95 %、設計常數（130 / 250 步、時間曲線的 50 / 130 / 180 / 250 步、位移 0.1 / 1 / 3 / 10 mm、預先登記的門檻 80、最多 25 次呼叫、gf25_v1 的 100 輪上限、新實驗的 100 輪、patience 10、25–100 %）、圖說的 2{,}000（Fig. 3 與表 5 圖說，沿用 main.tex）、日期（19 December 2026、mid-November 2026）。全部與來源一致；`main.tex` 對同樣的設計常數也是打字。整理稿的「40 cm」例子（ledger B 的 untraced 列）沒有進入報告。

## 5. main.tex 與 main_rq4.tex 的比較

- 巨集呼叫：main.tex 1,557 次、1,177 個不同的 (形式, id)；main_rq4.tex 1,782 次、1,335 個。main.tex 的每一個 (形式, id) 在新稿都還在，且次數都不少於原稿（0 個遺失）。
- main.tex 正文（第 72–310 行）中，新稿裡找不到原樣的行只有：舊章節標題、改寫的導讀句、狀態表的「Where」欄、交叉引用，以及結論與限制段（這兩段在新稿附錄 C.2 原樣保留）。
- **既有附錄逐行比較**（main.tex 第 311 行起 vs main_rq4.tex 第 347 行起，difflib 逐字）：除了插入的區塊，改動的行只有交叉引用（`Sec.~\ref{sec:stage1/2/3}` → 新的節或附錄、`Stage~2/3` → `Sec.~\ref{sec:rq4main}`、`App.~\ref{sec:stage3}`）、一處「Mid」的補字、表 7 圖說補「of the earlier phases (numbering used in the appendices)」、狀態表圖說補「Where: numbers are sections …」，以及狀態表新增一列「Exploratory supplements added after the freeze …：Gated fusion; training length and data amount (A, B)」。**沒有任何數字、表格內容、地位標籤或限定語被改動。**
- 插入的區塊（新附錄 A、B；C 的「Status of each analysis」與「Research questions of the earlier phases」；C.2 三階段版本的正文；D 的時間表新列「22 Dec, 13:46」；K.8；L.1）：逐行比對，凡是標「moved from the main text」的內容都與 main.tex 正文逐字相同，只有交叉引用與時態（We tell → The previous version told 等）不同。時間表新列與 `PLAN_GF_LEARNING.md` 第 13 節的紀錄（13:46，`6e9746a`）一致。

## 6. 建置

- tectonic（`-X compile --keep-logs`，輸出在暫存區）：成功，41 頁、letter。
- 正文在第 7 頁上方結束，參考文獻從第 7 頁開始（結果區塊仍空著），附錄 A 從第 8 頁開始；8 頁上限還有約 1.6 頁的空間。
- log：0 個 Overfull、0 個 Underfull、0 個未定義的參照或引用、0 個 Missing character；PDF 文字中沒有「??」。BibTeX 只有一個警告（`dinov3` 沒有年份），是既有的 `main.bib` 條目，main.tex 也有。三個「`h` float specifier changed to `ht`」是一般資訊。
- 以 110 dpi 轉成 PNG，逐頁看了第 1–8 頁：沒有重疊、截字或缺字；作者三個中文名正確顯示（林冠辰、邱品諺、蔡承恩）。

## 7. 數字清單（ledger）

- ledger_A：130 列（115 match、4 no source needed、11 列「match（整理稿寫兩位小數或寫成幅度，報告印一位小數或帶正負號）」），0 differs、0 untraced。ledger_B：75 列（70 match、4 定義、1 untraced：B16「40 cm」的假設例子，報告中沒有出現，處理正確）。
- 全部有巨集的列：清單的 rounded 與巨集印出的值一致（A 119 列、B 70 列，0 不符）。
- 每份各隨機抽 25 列（seed 7），對照來源檔：原值在來源檔中逐字出現，或是我在第 2 節已獨立重算的衍生量（XTASK、GAPMAX4、LOST、ABOVE、MAXDIFF、PT-N-RUNS、SWAPPED）。全部一致。

## 8. 新圖 `fig_rq2_time.pdf`

- 在 server 的鏡像 checkout 以 CPU 重跑 `rq_report_figs.py`，輸出在 `audit_tmp/examrnum/`：產生的 PDF 與 repo 中的檔案 sha256 相同（`04c58a36…`），可逐位元重現。
- 六個點（30 / 50 / 80 / 130 / 180 / 250 步）＝ `stac_time_curve.csv` 由 0–1 乘 100 取整一次：48.4 [44.3, 52.6]、50.9 [47.0, 54.9]、54.6 [50.2, 58.9]、60.7 [56.1, 65.0]、66.1 [61.8, 70.3]、75.5 [70.8, 80.0]；配對數 1,190 / 1,190 / 1,190 / 1,190 / 1,178 / 815。csv 與 `A4_matched_pairs.csv`（stac_single、ALL、E）逐列相同。
- 圖面：縱軸 40–86、刻度 40–80，x 軸為環境步數（括號內為呼叫數），50 的虛線並標「chance (50)」，誤差線是 [init] 95 % 區間，130 與 250 以菱形另色標示，圖說與正文的配對數一致。

## 9. 發現

### Major

無。

### Minor（應修正，但不會誤導讀者）

1. **`QA-N-BOOT` 的來源記錯分析**（`qa_numbers.tex` 的 QA-N-BOOT；用在 `main_rq4.tex` 第 144 行的 SmolVLA 區間說明與第 234 行圖 2 圖說）。值 2,000 正確，但記錄的來源是 `audit/results/audit_CV/bootstrap.csv`（ActProbe 公開資料稽核的 episode / task 重抽），不是 SmolVLA 的場景重抽。SmolVLA 的出處應是 `final_1223_v3/main_table.csv` 的 interval 欄（「2,000 resamples (seed 20261118): whole scenes resampled within task」）或 `09_phase2_summary/official_table.csv`。
2. **表 3 下半圖說**（第 224 行）：「outcome changed: share of scenes whose outcome differs from the rerun at 0 mm」。對「0 (rerun)」這一列，`QA-PT-FLIP-0` 是未位移重跑與**原始紀錄**比較（`S1_rerun_floor.csv`），不是與自己比較。建議圖說註明這一列的比較對象。
3. **第 190 行的母體用詞**：「same-task pairs across scenes, 138,782 pairs」。`A2_reference_auroc.csv` 的母體是全部同任務配對（contrast a，138,782 對，含 1,190 個同場景配對）；「across scenes」容易被讀成下一段的「different scenes」（contrast c，137,592 對）。建議寫「all same-task pairs」。
4. **ΔVision 旁的置換對照少了既有的限定語**（第 283 行）：main.tex（第 189、833 行）寫「With shuffled training labels M7 − M6 is −1.8 …, as large as ΔVision, so its point estimate may be a label-free offset」。新稿正文只印數值，「as large as ΔVision … label-free offset」只留在附錄 C.2 的舊正文。建議在正文補回這半句。
5. **表 3 上半、第 193 行的分解數字與圖 2 的圓點沒有地位標籤**：它們來自 replicated-scene study（earlier audit，exploratory，not pre-specified）；目前只有表 3 下半與第 190 行標了，圖 2 只標了兩個菱形是 pre-registered secondary。摘要最後一句有概括性的說明，但建議在表 3 圖說與圖 2 圖說各補一句。
6. **代號衝突**：新實驗叫 A、B（第 296 行、狀態表新列），而同一份報告的 v3 分析也叫 A、B（狀態表「S, A, B and their listed sensitivities」、第 289 行「analysis B」）。建議新實驗改稱「A（training length）/ B（data amount）」並在狀態表中寫全名，或改用其他代號。
7. **第 265 行 SAFE-LSTM 在 NEAR 上「also stays above chance」**：v3 計畫的規則（main.tex 第 395 行）要求高於 50 的監測器同時列出 ALL 值與 NEAR − ALL。ALL 值在表 4，但 SAFE 的 NEAR − ALL（`PG-b-c25-SAFE-NEARmALL`＝−10.8 [−14.4, −7.3]）沒有印出。建議與 ActProbe 一樣補上。

### Nit

- 摘要 (3)（第 81 行）寫「the last five policy calls」，定義與第 245 行是「the last five call intervals」（m_last5）。
- 第 239 行用 `\Vnp{QA-TC-S30}` 印「1,190 pairs at 130 steps」：值相同，但 130 步應用 `\Vnp{P2:G-stac-13}`。
- `QA-RQ1-NINE-SAME-MEANDIFF` 印成「$-0.0$」（與 main.tex 相同，原值 −0.033）。
- 第 296 行「All 180 … stopped early (180 of 180, …)」重複。
- 限制段（第 334 行）比 main.tex 少了「its same-task result depends on one task」與 E2 的限制；前者在第 183 行仍有，後者在附錄。屬內容取捨，列給內容查核者。
- `GL-RESULTS` 區塊的那一句會印在 PDF 上；交付前必須換成結果（計畫第 0 節第 5 點：對外稿件不留占位符）。

## 10. 規則 1 與隱私

- 四個 commit（`eadeeec`、`6109c33`、`053d0d8`、`3bf5177`）只新增檔案（A），沒有修改任何在 `6e9746a` 已存在的檔案。`6e9746a..HEAD` 之間，`audit/results/`、`complementarity/results/`、`wam/results/`、`main.tex`、`poster.tex`、`report.pdf`、`poster.pdf`、`研究報告整理.md`、既有的 `*_numbers.tex`、`v4d_perm_table.tex`、`main.bib` 都沒有變動（被修改的只有協調者的 `PLAN_GF_LEARNING.md` 與 `STATUS.md`）。
- 對這些 commit 的所有文字檔搜尋 server 名稱、NAS 路徑、`/home/`、`/mnt/`、`/tmp/`、使用者名稱、e-mail、GPU 型號：只在 `main_rq4.tex` 找到既有附錄原樣搬過來的「RTX 3090」等 GPU 型號與公開 repo 的網址（兩者 main.tex 都有），以及數值中的「3090」數字片段；沒有新增的私人識別資訊。`fig_rq2_time.pdf` 的 metadata 只有 Matplotlib 版本，沒有路徑或作者。commit 訊息沒有私人資訊。

## 11. 重現方式

暫存程式（不進 repo）：解析七個巨集檔、列出全部巨集呼叫與前後文、列出直接打字的數字、由結果表重算 QA / QB 與 v3 / PG 巨集、比較 main.tex 與 main_rq4.tex 的巨集與附錄、清單抽查。server 上只在 `audit_tmp/examrnum/` 寫入圖的重建結果，沒有啟動 GPU 工作，沒有讀 `gf_learning_v1` 或 `gf_learning_smoke`。

## 第 2 輪（2026-12-22 14:49，Asia/Taipei）

- 對象：commit `1fe847d`（`main_rq4.tex`、`rqa_report_numbers.py`、`qa_numbers.tex` 的報告與海報兩份、`ledger_A.md`、`ledger_A.csv`、`report_map.md`）。
- 方法：同第 1 輪，全部用自己的暫存程式重做；撰寫者的說明只用來找要看的地方。
- **結論：通過（0 個 major）**；第 1 輪的 7 個 minor 都已修好。新發現 1 個 minor、4 個 nit（見 R2-5）。

### R2-1. `--check` 與重算

- 六支 `*_report_numbers.py --check` 全部通過，巨集數與第 1 輪相同（v3 3,319、v4 342、v4d 1,806、gf 213、rqa 285 / 133 id、rqb 94 / 44 id）。`make_poster.py --check` 也通過。
- 第 1 輪的重算程式對目前的檔案重跑：QA / QB 共 219 個欄位 0 不符；正文與新附錄用到的 v3 / PG 巨集 150 個欄位 0 不符。
- 這次新用到的 id 只有 `PG-b-c25-SAFE-NEARmALL`。我直接對照 `final_1223_v3/progress/progress_table.csv` 第 115 列：原值 −0.10828 [−0.14398, −0.07286]，取整一次是 −10.8 [−14.4, −7.3]；c = 25、408 對、110 個場景。`PG-b-c25-SAFE-NEAR` 是 58.5 [53.6, 63.7]（第 111 列）。兩者都與巨集相同，也與第 267 行說的 Mid、NEAR、「NEAR 減 ALL」一致。

### R2-2. 第 1 輪 minor 的修正，逐項確認

1. **QA-N-BOOT**：來源已改成 `final_1223_v3/main_table.csv` 的 interval 欄，報告與海報兩份 `qa_numbers.tex` 相同。我自己數過：interval 欄含「scenes resampled within task」的 285 列，全部是「2,000 resamples」，所以值 2,000 不變。`ledger_A.csv` 那一列也已改成同一個來源。已修好。
2. **表 3 圖說**（第 226 行）：現在寫明「row 0: the rerun against the original recording」，也說明失敗率是 500 個場景合計、每個場景每個距離跑一次。這與 `S0_status.csv` 相符：每個距離 finished = 500，五個水準共 2,500 次。已修好。
3. **第 192 行**：已改成「all same-task pairs」。已修好。
4. **第 285 行**：已補回「as large as ΔVision, so its point estimate may be a label-free offset」，文字與 main.tex 相同；數值是 −1.8 [−5.3, +1.7] 和 −1.9 [−5.8, +1.9]。已修好。
5. **RQ2 的地位標籤**：第 4 節開頭（第 189 行）、表 3 圖說、圖 2 圖說都加上了標籤。圖 2 的其他點來自 `audit/results/rep/A4_matched_pairs.csv`，也就是 replicated-scene study，標籤正確。`P2:G-stac-13/25` 在 `v3_numbers.tex` 的標註是「pre-registered secondary (phase 1)」，所以菱形與同場景那一列的標籤也正確。已修好。
6. **代號衝突**：正文與狀態表都改成 training length / data amount，A、B 只留給 v3 的分析；選模規則仍叫 A10 / A100 / A-rank。已修好。
7. **SAFE-LSTM 的 NEAR − ALL**：已印出，數字見 R2-1。已修好。

第 1 輪的 nit 也確認過：
- 摘要改成「call intervals」。
- 第 241 行與圖 2 改用 `\Vnp{P2:G-stac-13}`。「at every cutoff up to 130 steps」是 1,190 對，與 `stac_time_curve.csv` 前四列相同。
- −0.0 保留，理由是與 main.tex 一致。
- 「stopped early」的重複已刪除：現在寫 180 of the 180，最多 51 輪，與 `qb_numbers.tex` 相同。
- 限制段加上「carried mostly by one task」，與 main.tex 第 163 行一致。

### R2-3. 修改後的內容（新文字逐句核對）

- **第 231 行與第 328 行（位移）**：
  - FLIP-0P1 是 15.8%。FRESH 是 18.7%，它的定義是未位移的重跑與種子 2–5 的重複比較，結果不同的比例。
  - FLIPMFRESH-0P1 是 −2.9 [−6.0, +0.1]，方向是「位移後翻轉比例減 FRESH」，與句子裡兩個量出現的先後一致。
  - FAILDIFF 四個距離的區間是 0.1 mm [−4.0, +2.8]、1 mm [−3.8, +3.8]、3 mm [−5.0, +3.6]、10 mm [−1.4, +8.0]，全部含 0。所以「at any of the four distances … cannot be distinguished from zero」成立。
  - 句中沒有「about as often」「the failure rate of a scene is not」這類說法。
- **第 79、177、327 行（lookup）**：GAPMAX4 是第四小的 |ActProbe 種子平均 − lookup|，原值 0.036195，印成 3.6。「3.6 points or less (rounded)」在 4 / 5 個設定成立。
- **表 2 圖說**：補上的說明（最後一欄是 ensemble 差值，可能不等於兩欄相減）與 `bootstrap.csv` 的 `ens` 列一致。
- **第 147 行（Sec. 2 Status）**：
  - 凍結時間「18:00 on 21 December 2026」與 main.tex 第 1399、509 行一致。
  - 「earlier audit 與 replicated-scene study 在 phase 1 之前」與 `qa_numbers.tex` 的標註（before phase 1）一致。
  - 有一個 minor，見 R2-5 第 1 點。
- **摘要 (4)**：ΔFusion 與 ΔVision 在 Early 的讀法是「limited (below δ)」，ΔVision 在較嚴格的讀法下不判定。這與 main.tex 第 348 行一致。QA-DELTA 是 3。
- **第 317 行（π0.5）**：「most of the natural-input differences」對應 main.tex 的「five of six」（App. L.2 原樣保留），沒有寫數字，這樣處理可以接受。
- **巨集呼叫**：
  - 正文（第 72–345 行）共 207 次呼叫（第 1 輪 202 次），兩個新附錄 28 次，都沒有未定義。
  - main.tex 的 (形式, id) 有 1,177 個、1,557 次呼叫；main_rq4.tex 有 1,336 個、1,787 次。main.tex 的每個 (形式, id) 都還在，次數也沒有變少。
- **直接打字的數字**：重新掃描正文與新附錄。這次新增的只有日期與時間（18:00、21 December 2026）、「phase 1 / 2」、「four distances」（文字），以及圖 2 圖說原有的「130 steps」，沒有直接打字的結果值。
- **既有附錄**：`1fe847d` 在附錄裡只改了這些：
  - 交叉引用：`Sec.~\ref{sec:rq1/2/3}` 改成 `App.~\ref{…}`，共 5 處。
  - 狀態表兩格：post hoc 列的 Where 由 `App.~\ref{app:diag}` 改成 `\ref{app:diag}`，只是格式；新實驗列改成全名。
  - C.2 的標題加上「superseded」，開頭加了一句新舊題號的對照。
  - App. A 加上「not judged under the stricter reading」，與 main.tex 第 348 行一致。
  - 沒有改到任何數字、表格內容、地位標籤或限定語。

### R2-4. 建置

- tectonic 編譯成功，42 頁，letter 尺寸。
- 正文與 AI 聲明在第 7 頁結束，參考文獻從第 7 頁開始，附錄 A 從第 8 頁開始。新實驗的結果區塊仍是空的，8 頁上限還有餘裕。
- log：0 個 Overfull、0 個 Underfull、0 個未定義的參照或引用、0 個 Missing character，PDF 文字裡沒有「??」。
- BibTeX 只有既有的 `dinov3` 缺年份警告。其他警告只有 23 個「`h` changed to `ht`」和 3 個 caption 的 hypcap 資訊。
- 第 1–8 頁以 75 dpi 轉成 PNG 逐頁看過：沒有重疊、截字或缺字，三位作者的中文名正確。表 3、圖 2 的新圖說與第 5 頁 SAFE 那一句都完整顯示。

### R2-5. 新發現

**Major**：無。

**Minor**

1. **第 147 行 Sec. 2 的 phase 1 次要項目，比報告自己的狀態表多。** 這段寫「the Mid cutoff, the random swap, a shuffled-label control and a positive control (the lift probe …) as secondary」，但同一份報告的狀態表（第 408 行，沿用 main.tex 第 137 行）只把「Random visual swap」列為 pre-registered secondary。`PREREGISTRATION.md` 第 6 節也把 Positive Control 與 Negative Control 列為「檢查」，不是次要分析；Mid 是第 1 節的「次要時點」，這一項正確。這個說法不會降低任何地位，因為兩個控制都確實是事先約定的；而且 `v3_numbers.tex` 也把 `P2:G-negctl` 標成 pre-registered secondary。不過正文和狀態表互相矛盾。建議改成「as secondary, the Mid cutoff and the random swap; as pre-registered checks, a shuffled-label control and a positive control …」，或在狀態表補上同樣的內容。

**Nit**

- 第 79、177、327 行「the seed means of a lookup table」：lookup 沒有訓練種子（`rqa_audit_cv_seen.csv` 的 task_prior 列 n_seeds = 1）。建議寫成「the lookup table and the seed mean of ActProbe」。
- `ledger_A.md` 第 4-3 點的建議英文句還是舊寫法（「is within … points」），跟正文的新寫法不同步。只有第 4-2 點已更新。
- 第 231、328 行「the four distances」直接打成文字，但同一段已經用了 `\V{QA-PT-N-LEVELS}`。值相同，屬於設計常數。
- `GL-RESULTS` 的占位句仍會印在 PDF 上。依計畫第 0 節第 5 點，交付前必須換掉，並同時更新摘要與第 7 節 RQ4 的回答。

### R2-6. 規則 1 與隱私

- `1fe847d` 的七個檔案在 `6e9746a` 時都還不存在，是這個 workflow 新增的。
- 從 `6e9746a` 到 HEAD，`audit/results/`、`complementarity/results/`、`wam/results/`、`main.tex`、`poster.tex`、兩個 PDF、`研究報告整理.md`、既有的 `*_numbers.tex`、`main.bib`、`v4d_perm_table.tex` 都沒有變動。
- 對 `1fe847d` 的新增行與 commit 訊息搜尋 server 名稱、絕對路徑、使用者名稱、e-mail、GPU 型號：沒有找到。只有標準的 noreply 署名行。
- 圖 `fig_rq2_time.pdf` 從第 1 輪後沒有改動（sha256 前綴 `04c58a36`）。
