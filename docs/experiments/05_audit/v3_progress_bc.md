# 查核：v3 第 10 節補充分析的 (b) 進度相近配對與 (c) A 的動作量分數（獨立重算）

- 查核者：獨立 examiner（標籤 `pg_ver_bc`），只查 (b) 與 (c)；(a)、(d) 不在本次範圍。
- 時間：2026-12-18 01:05–01:15（台北時間）。對象：commit `e20b196`（實作者的結果、程式與文件）。規格：`docs/plan/PLAN_1223_V3.md` 第 10 節（含 10.2、10.3、10.5，及其依據的第 3、5、6 節）。
- 地位：被查核的四項都是 not pre-specified、看過 v3 結果之後才提出、只作描述。本查核不改任何結果檔、程式或文件；只新增這份紀錄。
- 只用 CPU（一台 lab server，`CUDA_VISIBLE_DEVICES=""`，執行緒限 4–6），沒有訓練、rollout、影像或推論。

**結論：通過。** 沒有 blocker、沒有 major；兩個 minor（見第 7 節）。

## 1. 獨立重算（項目 1）

自己寫的程式（只放在 server 的暫存資料夾 `$COMP_WORK/v3/progress_pg_ver_bc/`，不進 repo）。沒有 import `comp.v3_progress`，也沒有讀實作者的 `progress_by_pair.csv.gz` 作輸入。只透過既有 loader 讀資料：`comp.v3.episodes()`、`eligible` 的定義自己寫（E 且 n_calls ≥ c）、`comp.v3.oof()`、`comp.data.score_at()`（STAC-Single seed None；SAFE-LSTM、ActProbe seed 0、1、2，不用 `ens`）、`comp.rq3_data.load_dataset().P`、`comp.pairs.boot_weights()["init"]`（同一組 2,000 次重抽）。以下全部是自己的程式：

- 動作量：逐筆 episode、逐個間隔算 |p_t − p_{t−1}|（P 的前 3 維，float64），k = min(n_calls, c)；m_path = t = 1..k−1 的和，m_last5 = 最後五個間隔的和。另外確認資料集的 L 等於 min(n_calls, 25)，所以實作者用 L 與規格寫的 n_calls 在 c ≤ 25 時一致。
- σ：對每一筆 episode，取同任務、測試折不等於它的折、E 且在 c 合格的所有執行，自己寫的樣本標準差（除以 n − 1）。不讀任何標籤。
- 同場景配對：逐場景列出合格的失敗 × 合格的成功（c = 13 是 1,190 對 / 188 場景，c = 25 是 815 對 / 151 場景）。配對值 h 先在每個 seed 內算再平均（M 系列容差 1e-6；STAC-Single、動作量 0；SAFE-LSTM、ActProbe 1e-6）。
- 集合：`numpy.median`、`numpy.quantile(·, 1/3)`（linear），含等號，只在原始樣本算一次。
- 子集統計量：逐場景累加 Σ W_b[場景]·v_p ÷ Σ W_b[場景]；NEAR − ALL 與 M7 − M4、M7 − M6、M6 − M4 都在同一組重抽上逐次相減；95% percentile（2.5、97.5），非有限值剔除並計數。
- (c)：自己建立 A 的配對（同任務、同測試折、不同場景、兩者合格、兩個場景各至少兩次合格執行；c = 13 是 26,062 對 / 480 場景，c = 25 是 15,466 對 / 340 場景）。Peer 用「場景組合的 h 矩陣總和減去 i 的列與 j 的欄、加回 (i, j)，除以 (n_f − 1)(n_s − 1)」，PeerIncl 是整個矩陣的平均（與實作者的遮罩做法不同）。重抽權重 = 兩個場景抽中次數的乘積，統計量是加權的配對平均；R、兩個差值與 K 都在同一組重抽上相減。

**比對結果（最大絕對差）：**

| 比對 | 列數 | 點估計 | 區間上下界 | 數量與讀法 |
|---|---:|---:|---:|---|
| `progress_matched.csv`（auroc、near_minus_all、monitor_difference、task_count） | 208 | 0 | 5.8e-16 | 配對、場景、任務、剔除次數、讀法全部一致 |
| `a_motion_row.csv` | 64 | 0 | 1.1e-15 | 配對、場景、任務、剔除次數、讀法全部一致 |
| `progress_by_pair.csv.gz` 的 m、σ、g | 2,005 | 5.0e-12 | — | 差異來自該檔只存 12 位有效數字 |
| 同上，NEAR / FAR / NEAR3 / NEAR-L5 成員 | 2,005 | 不一致 0 列 | — | — |
| 同上，8 個分數的配對值 | 2,005 | 3.3e-13 | — | 同樣是存檔位數 |

成員對浮點誤差不敏感：除了恰好等於門檻的配對之外，g 與門檻的最小距離是 1.4e-4（遠大於 5e-12）。c = 25 有 815 對（奇數），中位數就是其中一對的 g，NEAR 與 NEAR-L5 各有一對恰好在門檻上，依規格「含等號」列入，所以 NEAR 是 408 對；c = 13 沒有配對落在門檻上。

## 2. 錨點（項目 2；用我自己的數字對照已存的檔案，不看 `checks.md`）

- (b) ALL：`official_table.csv` 的 A-13/25-wi-M4、M6、M7、M7mM4、M7mM6、M6mM4，G-stac-13/25，E-13/25-path，E-13/25-last5：點估計與上下界最大差 4.0e-16，配對、場景、任務數一致。`03_rq3_novision/auroc_main.csv`（run = reference）的 `safe_lstm`、`actprobe_full`，c = 13 與 25：最大差 2.2e-16，配對與場景數一致。
- (b) 逐對值：STAC-Single、SAFE-LSTM（`__mean`）、ActProbe（`__mean`）與 `00_foundation/pair_values_c{13,25}.csv` 完全相同（差 0），配對順序也相同。
- (c)：`A/contrasts.csv`（population = main）中 M4、M6、M7、STAC-Single、SAFE-LSTM 的 Own、Peer、PeerIncl、R，c = 13 與 25，最大差 6.7e-16，配對與場景數一致。K = R(M7) − R(M4) 也由我的程式重現：c = 13 是 −0.01503 [−0.02525, −0.00593]，c = 25 是 −0.01548 [−0.03147, +0.00036]，與 `A/contrasts.csv` 的 K 列相同。

## 3. 程式審閱（項目 3）

逐項對照 `complementarity/src/comp/v3_progress.py` 與 `complementarity/scripts/v3_progress.py` 的 `Ctx`、`sigma_check`、`b_prepare`、`b_anchors`、`b_stats`、`b_readings`、`c_item`：

- σ：`sigma_task_fold` 只用同任務、`fold != f`、`v3.eligible(c)`（E 且 n_calls ≥ c）的執行，`np.std(ddof=1)`；`sigma_check` 逐場景重算。m_path、m_last5 各有自己的 σ。沒有標籤進入 m 或 σ。符合 10.2。
- 門檻：`np.median`、`np.quantile(g, 1/3)`（預設 linear），`<=` 含等號，只在原始樣本算一次，重抽內不重算。FAR = 非 NEAR。符合 10.2。
- seed：`PG.pair_values_seeds` 先在每個 seed 內算配對值再 `.mean(0)`；SAFE-LSTM、ActProbe 逐 seed 讀 `CD.score_at(det, c, s)`，不用 `ens`。容差：M 系列 `v3.TOL` = 1e-6，其他用 `CD.tie_tol`（STAC-Single 0、學習式 1e-6），動作量 0。符合 10.2、10.3。
- NEAR − ALL：`diff_stat` 在同一組權重上逐次相減後取 percentile。符合 10.3 第 2 項。
- (c)：母體是 `v3.cross_pairs_A(c)`，Peer 的成員是 `v3.eligible(c)` 的場景成員，權重是 `boot_weights()["init"]` 的乘積規則（`estimate_many`，scheme init）。與 A 相同。
- 錨點在新統計量之前檢查，失敗時 `SystemExit`（`--small` 除外）。

單元測試（項目 3）：我在自己的暫存資料夾重跑 `v3_progress_tests.py --out <暫存>`，13 項全部通過，與 `unit_tests.json` 一致。對照 10.3 所列：分數 = −m 時 NEAR 比 ALL 靠近 0.5（有）、分數 = 失敗標籤時各子集都是 1（有，含每一次重抽）、隨機分數各子集約 0.5（有，門檻 0.04）、向量化與暴力列舉相同（有，對子集統計量；配對值與 Peer 另有真實資料切片的暴力比對）、σ 只用折外場景（有，改動折 f 的 m 不影響折 f 的 σ）、NEAR 至少一半（有）。另有 `path_stats` 與 `ou_diag.py` 在 3,000 筆、c = 13 與 25 完全相同的測試。這些測試涵蓋 10.3 列出的每一項。

## 4. `progress_table.csv`（項目 4）

- 欄位與 `main_table.csv` 完全相同；293 個 id 都唯一、都以 `PG-` 開頭；`unit` 只用 `main_table.csv` 已有的字串。
- (b)、(c) 共 208 列：172 列有區間的值逐列等於來源列（`progress_matched.csv`、`a_motion_row.csv`；value、lo95、hi95 完全相同），points 欄等於原始值 × 100 一次進位到一位小數（half to even）；讀法依 10.2（AUROC 對 0.5、差值對 0）全部正確；36 列計數等於來源列。

## 5. 文件 `progress.md` 的 (b)、(c)（項目 5）

- 數字：第 1 節與第 3 節中附 id 的 240 個數字（含區間）逐一對到 `progress_table.csv` 的列與正確進位，沒有不一致。
- 步驟 0–7（c = 25；我由原始區間重新分類）：
  - 步驟 0：−m_path 在 NEAR 的下界 0.4734，不大於 0.5，不成立；文件寫不需加註，正確。
  - M4：NEAR 下界 0.5099 → 步驟 1；NEAR3 0.5023、NEAR-L5 0.5133 也都高於 → 步驟 7 不成立。SAFE-LSTM（0.5361、0.5198、0.5700）、ActProbe（0.5475、0.5238、0.5620）同樣是步驟 1、步驟 7 不成立。
  - M6：三種切法都是步驟 3，步驟 7 不成立。
  - M7：NEAR、NEAR3 是步驟 3，NEAR-L5 下界 0.5082 是步驟 1 → 步驟 7 成立。
  - STAC-Single：NEAR、NEAR-L5 是步驟 1，NEAR3 下界 0.4922 是步驟 3 → 步驟 7 成立。
  - 步驟 4：六個監控器的 NEAR − ALL 上界都 < 0，全部成立。步驟 2：無。步驟 5：不成立（只有 M6、M7 是步驟 3）。步驟 6：NEAR 上的三個差值都無法區分。
  - 文件的分類與上面完全一致；步驟 7 的兩句都加了「在其他切法下讀法不同」並列出，沒有撤下前句，也沒有由此下結論。沒有出現「扣掉動作量」「可以解釋」「大多」「沒有學到其他東西」，也沒有把無法區分寫成相同。
- 10.3 的限制都在：「動得少」常是失敗的表現、只能說「在這些配對上還剩多少」、不能說監控器錯或把進度說成原因、末端位置是 M4 本來就讀的、NEAR 是事後子集且配對數減半並列出流失、全體數字不能直接套用。
- (c)：表中並列 R(M4)、R(M6)、R(M7)、R(STAC-Single)、R(SAFE-LSTM) 與兩個動作量分數的 R；兩個差值依 10.2 用詞（三個無法區分、R(M7) − R(−m_last5) 在 c = 25 低於 0，並標明是敏感度）；明寫 K 仍是 A 唯一的主要對比，這一列不改變第 5 節的判讀。

## 6. 完整性（項目 6）

`git diff --name-status ebae79a HEAD` 只有 14 個新增檔（A），都在允許的位置：`audit/results/final_1223_v3/progress/` 的 10 個結果檔、3 個新程式檔、`docs/experiments/10_final_v3/progress.md`。沒有修改或刪除任何既有檔。結果檔、程式、文件與 manifest 中沒有主機名稱、絕對路徑或使用者名稱。

## 7. 發現

1. **minor**（`progress.md` 第 3 節的限制）：寫「沿用第 5 節」，但少了第 5 節限制的一句「R 為正也可能來自第一段的隨機 action」。這句對動作量分數的 R 也適用（R(−m_path) 為正）。修正：在「R 為正不能說成『看見失誤』」前補上這一句。
2. **minor**（`progress_table.csv` 的 `PG-c-c{13,25}-RM4mRMOTION*`、`PG-c-c{13,25}-RM7mRMOTION*` 四類列）：`scoring` 欄寫 "running max over calls 0..c-1"，但差值的一方是動作量分數（不取 running max，容差 0）。只影響描述欄，數值無誤。修正：改成同時描述兩邊的 scoring（例如 "M4/M7: running max over calls 0..c-1; motion score: -m over calls 0..c-1, tie tolerance 0"）。

## 8. 如何重跑本查核

在 server 的 mirror 中 `source complementarity/env.sh` 之後，以 `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B` 依序執行查核者的兩支程式（重算、比對），輸出在 `$COMP_WORK/v3/progress_pg_ver_bc/`（gitignored，不進 repo）；單元測試以 `v3_progress_tests.py --out $COMP_WORK/v3/progress_pg_ver_bc/tests` 重跑，不覆寫實作者的 `unit_tests.json`。
