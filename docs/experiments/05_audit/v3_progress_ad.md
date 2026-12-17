# 查核：v3 第 10 節補充分析的 (a) B 的進度檢查、(d) 可排除的效果量、正式結果表與文件（獨立重算）

- 查核者：獨立 examiner（標籤 `pg_ver_ad`）。範圍：(a)、(d) 的獨立重算；`progress_table.csv` 整張；`docs/experiments/10_final_v3/progress.md` 整份；私人識別字與完整性。(b)、(c) 的數值重算由另一位 examiner 負責（`v3_progress_bc.md`），這裡只抽查 (b)、(c) 的表列能否追溯。
- 時間：2026-12-18 01:06–01:16（台北時間）。對象：commit `e20b196`（實作者的結果、程式與文件）。規格：`docs/plan/PLAN_1223_V3.md` 第 10 節（含 10.2、10.4、10.6、10.7、10.8，及其依據的第 3、5、6 節）。
- 地位：被查核的四項都是 not pre-specified、看過 v3 結果之後才提出、只作描述。本查核不改任何結果檔、程式或文件；只新增這份紀錄。
- 只用 CPU（一台 lab server，`CUDA_VISIBLE_DEVICES=""`，執行緒限 4），沒有訓練、rollout、影像或推論。

**結論：通過。** 沒有 blocker、沒有 major；三個 minor、三個 nit（見第 6 節）。

| 項目 | 判定 |
|---|---|
| (a) | 通過：全部組合、逐組合的 d_q、g_q、分箱、每一箱的 D 與數量、合併重現、M6 對照都與實作者一致（最大差 ≤ 5e-12）；c = 25 依序套用 10.4 得到第 3 列，與文件相同 |
| (d) | 通過：`bounds.csv` 七列逐欄重現；兩個 97.5% 上界由我自己找到的第一階段結果檔讀出，與 note 欄一致；措辭符合 10.6 |
| 正式結果表 | 通過：欄位、id、unit、points 進位、區間文字、讀法、追溯都正確；一個 nit |
| 文件 | 通過：291 個 id、328 個「數字－id」組合全部與表一致；讀法與用詞符合規則；重跑指令與人工核對指令可用；兩個 minor、兩個 nit |

## 1. (a) 獨立重算

自己寫的程式（本機只用 Python 標準函式庫；server 上只算動作量）。沒有 import `comp.v3_progress`，沒有用實作者的 `b_donor_progress_by_quad.csv.gz` 作輸入（只在最後拿來比對）。

- **動作量**（server，自己的迴圈）：`comp.rq3_data.load_dataset().P[..., :3]` 轉 float64，逐筆、逐個間隔算歐氏距離，k = min(n_calls, c)，m_path = t = 1..k−1 的和。與 `ou_diag.py` 的 `path_stats` 在 3,000 筆、c = 13 與 25 的最大差是 2.2e-16 與 8.9e-16。資料集的 L 是 min(n_calls, 25)（1,703 筆 L ≠ n_calls，都是 n_calls > 25），所以 `path_stats` 用 L、規格寫 n_calls，在 c ≤ 25 時結果一致。
- **對齊**：`B/episode_index.csv` 的 3,000 列與資料集逐列比對 key、fold、fail、n_calls、in_E，0 列不同。
- **母體**：合格 = in_E = 1 且 n_calls ≥ c；場景 = (task, init)；B 的場景 = 至少兩次合格失敗與兩次合格成功。逐場景列舉 (F, S, F′, S′)（F′ ≠ F 的失敗、S′ ≠ S 的成功）：c = 13 是 2,508 個組合 / 816 對，c = 25 是 1,412 個 / 510 對。
- **分數**：讀 `B/swap_scores.csv.gz`（monitor = M7 與 M6），h 的容差 1e-6，Matched_q、Reversed_q 逐 seed 算，d_q = 3 個 seed 的平均差。
- **σ**：每個 B 場景取它的折 f（場景內各筆的 fold 先確認相同），用同任務、fold ≠ f、合格的所有執行的 m_path 算樣本標準差（`statistics.stdev`，ddof = 1）。
- **g_q、分箱**：g_q = |m(F′) − m(S′)| ÷ σ，帶號值 (m(S′) − m(F′)) ÷ σ。q1、q2 用自己寫的 linear 分位數（與 `numpy.quantile` 預設相同的 (n − 1)p 內插）。T1：g ≤ q1；T2：q1 < g ≤ q2；T3：g > q2。
- **每一箱**：先在每一對 (F, S) 內平均落在這一箱的組合，再對有組合落在這一箱的配對平均（D、g、帶號值、Matched、Reversed 都一樣）；組合數、配對數、場景數、任務數直接計數。

**與實作者比對。**

| 比對 | c = 13 | c = 25 |
|---|---|---|
| 組合數（自己 / by-quad 檔） | 2,508 / 2,508，0 個缺 | 1,412 / 1,412，0 個缺 |
| 逐組合最大差：d_q、Matched、Reversed | 3.3e-13（by-quad 檔存 12 位有效數字） | 3.3e-13 |
| 逐組合最大差：g_q、帶號值 | 4.9e-12 | 5.0e-12 |
| 分箱不同的組合 | 0 | 0 |
| q1、q2 與 `b_donor_progress.csv` | 一致（差 ≤ 1e-15） | 一致 |
| 每一箱（T1、T2、T3、ALL；M7 與 M6）的 D、Matched、Reversed、平均 g、平均帶號值、四個計數 | 最大差 7.8e-16，計數完全相同 | 最大差 8.9e-16，計數完全相同 |

**合併重現與 M6 對照（自己算）。** 逐對 Matched、Reversed 與 `B/swap_by_pair.csv` 的 `matched`、`reversed`（M6 用 `M6_matched`、`M6_reversed`）比對：c = 13 的 816 列最大差 1.1e-16，c = 25 的 510 列最大差 1.1e-16（共 1,326 列）。合併的 D：c = 13 是 0.046466503…（`B/contrasts.csv` 差 6.9e-18），c = 25 是 0.226143790…（差 2.8e-17）。M6 在 T1、T2、T3 與合併的 D 都恰好是 0，`B/contrasts.csv` 中 M6 的 D 也是 0。

**自己套用 10.4 的順序規則（c = 25，M7，第一個符合的為準）。**

1. 任何一箱少於 20 個場景？T1 50、T2 53、T3 36，不符合。
2. 三箱 D 的最大與最小相差不超過 0.05？D = −0.0243、+0.1254、+0.5679，相差 0.592，不符合。
3. D(T1) < D(T2) < D(T3) 嚴格成立，D(T3) > 0，D(T1) = −0.024 ≤ D(T3)/2 = 0.284：**符合第 3 列**。

文件寫的是第 3 列，句子與 10.4 的原文相同（「D 在兩段外來畫面動作量差較大的組合較大。這同時符合『畫面中的進度差』與『畫面中的成敗線索』兩種解釋，這項分箱不能區分兩者。」），並寫明不改變 B 的「機制暫不判定」、不支持或推翻第 6 節的判讀表、D 在 T1 較小不能歸給其中任何一種解釋。限制段落「每一箱的配對數也比低錯配的一半更少」我也核對了：低錯配的一半在 c = 13 是 542 對、c = 25 是 327 對，各箱在 c = 13 是 437、507、392 對，在 c = 25 是 271、286、227 對，都較少。

## 2. (d) 獨立重算

自己的標準函式庫程式，只讀 `complementarity/results/09_phase2_summary/official_table.csv`（先確認 id 在表中唯一，所以「取第一次出現」與否不影響結果）。

- 七個候選 id 與 `bounds.csv` 的順序、內容相同。列入規則用來源列不進位的 lo95、hi95：六列 lo95 ≤ 0 ≤ hi95 列入；A-25-wi-M6mM4 的 hi95 = −0.0207 < 0，不列入。
- 來源的 `reading` 原文與 `bounds.csv`、`progress_table.csv` 的 VALUE 列逐字相同。
- X = hi95；X_pts 與 value、lo、hi 的 points 都等於 round(100 × 原始值, 1)。
- **兩個 97.5% 上界**：我自己在第一階段的結果檔中找 `init_hi_975`：`complementarity/results/02_rq2/fusion_diff.csv` 中 c = 13、calib = val、primary = True 的唯一一列（fusion = STAC-Single + SAFE-LSTM、minus = STAC-Single），值 0.013804 → 1.4 points；`complementarity/results/03_rq3_vision/delta_vision_main.csv` 中 run = main、probe = lstm、c = 13、role = PRIMARY 的唯一一列（contrast = M7 − M6），值 0.024804 → 2.5 points。兩列的 point 與 init_hi 也等於 `official_table.csv` 的 point 與 hi95（差 ≤ 1e-12）。note 欄是「97.5% [−0.029, +0.014]」「97.5% [−0.064, +0.025]」，一致。與 `bounds.csv` 的 `source_975_file`、`source_975_selector` 指向同一列。
- **δ 旗標**：措辭用的上界（兩個主要結果用 97.5%，其餘用 95%）≥ 0.03 的只有 A-13-wi-M6mM4（0.0332）與 A-25-wi-M7mM6（0.0749），與 `bounds.csv` 的 `reaches_delta` 相同。
- 我的重算與 `bounds.csv` 的 included、X、X_pts、value/lo/hi points、X975、X975_pts、reaches_delta、source_reading、n_pairs、n_scenes、wording_value 逐欄比對，七列全部一致。

**措辭逐字對照 10.6。** 文件第 4 節先寫「以下每一句都限於：這個母體、這些已訓練的模型與這 10 個任務，以場景為單位重抽的區間」，再逐列寫「…區間與大於 X points 的增益不相容」；兩個主要結果用 97.5% 上界（1.4、2.5 points）並另列 95% 上界；A-13-wi-M6mM4、A-25-wi-M7mM6 加上「不能排除有實務意義的增益（δ = 3 points）」；有「來源表只有場景層級的區間；把任務也當成樣本時區間較寬，這張表不涵蓋」；寫明 X 是區間的上界，不是另外檢定的門檻。沒有「沒有效果」「相同」或等效的說法（唯一出現的是否定句「這些句子不表示影像沒有效果，也不表示兩個監控器相同」）。限定詞都在，符合規則。

## 3. 正式結果表 `progress_table.csv`

- 標題列與 `main_table.csv` 的標題列逐字相同（27 欄，順序相同）。293 列，id 唯一，全部以 `PG-` 開頭，與 `main_table.csv`、`official_table.csv` 的 id 都沒有重複。
- unit 只用 `count`、`AUROC (0-1)`、`difference in AUROC (0-1)`、`standardised distance`、`difference in standardised distance`、`absolute difference`，都在 `main_table.csv` 出現過。
- points：所有有 points 的值都等於 round(100 × 原始值, 1)，一位小數；用 Decimal 的 half-even 重算也完全一致。唯一接近 .x5 的是 `PG-b-c25-M4-NEAR3`（0.5625 → 56.2，half-even 正確）。count 列沒有 points、interval 留空（與 `main_table.csv` 相同）；沒有區間的非計數列 interval 是 `none (point estimate)`（與 `main_table.csv` 相同）；cutoff_env_steps = 10 × cutoff_calls。
- 讀法：所有有區間的 (a)–(c) 列，reading 依 10.2 由 lo95、hi95 決定（AUROC 對 0.5、差值對 0），逐列重算一致；(d) 的 VALUE 列照抄來源讀法；沒有區間的列寫 `point estimate only`（偏離 4 已記錄）。status 全部以「not pre-specified; proposed after the v3 results were seen; descriptive」開頭，(d) 另附來源地位。
- 追溯：(a) 的 58 列、(d) 的 27 列全部，加上我隨機抽的 (b)、(c) 20 列（亂數種子 7：例如 `PG-b-c25-NEARL5-NSCENES`、`PG-b-c13-STAC-NEARmALL`、`PG-b-c25-M7-NEARmALL`、`PG-c-c13-PEER-MOTIONL5`、`PG-b-c25-NEAR-M6mM4`、`PG-c-c13-OWN-M7`、`PG-b-c25-SAFE-NEAR3` 等），依 source_file 與 source_selector 找到唯一的來源列，value、區間、計數、reading 都一致。例外只有 `PG-a-c13-M6-MAXABSD`、`PG-a-c25-M6-MAXABSD`：selector 對到 M6 的四列（T1、T2、T3、ALL），值是四列 |D| 的最大值（都是 0），定義寫在 quantity 欄，但 selector 沒寫「最大值」（nit 1）。

## 4. 文件 `progress.md`

- 地位行：開頭寫明 not pre-specified、看過 v3 結果之後才提出、只作描述、不改變任何已寫定的判讀，並重申 B 的「機制暫不判定」、K 是 A 唯一的主要對比、加影像是否更好只由自然輸入的 M7 − M4 回答。
- 數字：用程式擷取文件中每一個「數字［區間］`PG-…`」：328 組、291 個不同 id，全部存在於表中；points 與區間上下界都等於表的 value_pts、lo_pts、hi_pts；計數完全相同；標準化距離的兩位小數與原始值一致。表中每一個 id 都在文件中出現。沒有直接接 id 的數字（第 4 節措辭中的 1.4、1.2、2.5、1.9、3.3、2.1、7.5、1.3，第 2 節的 1,326 對、組合數）我也逐一對過。
- 用詞：搜尋「相同、等效、一樣、卡住、大多、可以解釋、沒有學到、影像無用、沒有效果」與禁用的英文字，出現的「相同」都是重現或分類相同的意思，沒有一處把無法區分的差說成相同；沒有說監控器只偵測到卡住；沒有說 B 的機制已判定；沒有說影像有用或無用（NEAR 上的 M7 − M4 只在事後子集上描述，並寫明不表示影像無用）。(b) 的步驟 0–7 我也照 manifest 的數值走過一次，與文件一致。
- 偏離紀錄：文件第 5 節的九項與 `manifest.json` 的 `deviations_from_specification` 一致。我讀 (a)、(d) 的程式找到的不一致處：(i) `path_stats` 用 L 而非 n_calls，但規格允許直接呼叫 `path_stats`，且 c ≤ 25 時相同（我驗證過），不算偏離；(ii) `bounds_rows` 對 lo95 > 0 的列也判為不列入，10.6 沒有規定這種情況，七列都沒有觸發（nit 2）；(iii) (a) 的錨點在 `--small` 時不強制，已記錄在偏離 9；(iv) 10.7 列出的報告巨集檔 `docs/report/v3_progress_numbers.tex` 沒有產生，文件、checks、manifest 都沒有提到（minor 1，這是工作分工的結果，但應寫明）。
- 重跑：在 server 的 mirror（HEAD 與本機相同）上照文件執行單元測試（加 `--out` 到我的暫存資料夾，以免覆寫 server 上的 `unit_tests.json`）：13 項全部通過，exit 0。`--small`（以只含連結的暫存 `COMP_WORK` 執行，以免覆寫實作者的暫存輸出）：約 2 秒完成，exit 0；(b)、(c) 的錨點在 100 次重抽時不通過是預期的（區間不同），(a) 的錨點通過。照文件原樣執行單元測試會覆寫 server 輸出資料夾中的 `unit_tests.json`（文件沒有說明，nit 3）。
- 人工核對：第 8 節的兩段標準函式庫指令在本機照抄執行，印出 815、408、True、0.5400326797385662、110，以及 (d) 七列與兩個 97.5% 上界，都與文件所寫一致。server 上的 `v_M7` 指令印出 815、3.3e-13、0.5400326797385621；文件寫「約 1e-13 以下的差」，實際是 3.3e-13（minor 2，寫成「約 1e-12 以下」即可）。

## 5. 私人識別字與完整性

- 用 `complementarity/local/leak_patterns.txt` 掃描 `ebae79a` 之後新增的 15 個檔案（`.csv.gz` 解壓後掃描）與這段期間的 commit message：每個檔案 0 筆，commit message 0 筆。
- `git diff --name-status ebae79a HEAD`：只有新增（A）的檔案，位置都在 `audit/results/final_1223_v3/progress/`、`complementarity/src/comp/`、`complementarity/scripts/`、`docs/experiments/10_final_v3/`、`docs/experiments/05_audit/`。`main_table.csv`、`complementarity/results/`（含 `official_table.csv`）、`audit/results/final_1223_v3/{A,B,safe,foundation,figures,report_figs}`、`docs/report`、`docs/poster` 在 `ebae79a..HEAD` 沒有任何變更。

## 6. 發現

| 等級 | 項目 | 內容 | 建議修正 |
|---|---|---|---|
| minor 1 | 文件／偏離紀錄 | 10.7 要求的 `docs/report/v3_progress_numbers.tex` 沒有產生；文件、`checks.md`、`manifest.json` 都沒有提到 | 在第 5 節與 manifest 的偏離紀錄加一項：報告巨集由之後更新報告的人依 10.7 產生（本步驟不得改 `docs/report/`） |
| minor 2 | 文件第 8 節 | 寫「約 1e-13 以下的差」，實際印出 3.3e-13 | 改成「約 1e-12 以下」 |
| minor 3 | 文件第 4 節的 (d) 表 | 10.6 要求每一列有 Policy 與分析地位；表中沒有這兩欄（Policy 只在正文寫「全部是 SmolVLA」，A 列的地位「exploratory, fixed in the addendum before its number」沒有出現；`bounds.csv` 與 `progress_table.csv` 有） | 在表中加「分析地位」欄（或一句話列出各列地位），並註明 Policy = SmolVLA |
| nit 1 | 表 | `PG-a-c{13,25}-M6-MAXABSD` 的 selector 對到四列，沒有寫出「取四列 D 的絕對值的最大值」 | selector 加「bin=T1,T2,T3,ALL; max of absolute D」 |
| nit 2 | 程式 (d) | `bounds_rows` 對 lo95 > 0 的列判為不列入，10.6 未規定；沒有觸發 | 在偏離紀錄加一句，或在 docstring 註明 |
| nit 3 | 文件第 7 節 | 照原樣執行單元測試會覆寫 server 輸出資料夾中的 `unit_tests.json`（時間與 commit 會變） | 註明，或在指令加 `--out` 到暫存資料夾 |
