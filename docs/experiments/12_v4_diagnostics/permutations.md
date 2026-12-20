# V4 診斷 B：置換標籤的重複（設定與檢查）

## 0. 狀態

- **事後（post hoc）的探索性分析。** 重複置換是在看過 V4 的結果（置換標籤下 I = −7.0）之後才提出的診斷。計畫寫在 [`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 4 節（commit `a829862`，早於本節任何新數字），執行前的設定在 [`prereg.md`](../../../audit/results/final_1223_v4/diagnostics/prereg.md)。
- **原 V4 的判定不變。** G(Hybrid)、I、Δ7 仍「暫不判定」，不論本節的結果如何。不拿真實標籤的 I 減去置換標籤的 I 當作校正，也不挑最接近 0 的聚合方式取代原指標。
- 本文件目前只有設定、r = 0 的重現、成本 T 與標籤、配對池的檢查。**r = 1..50 已於 2026-12-20 16:08 啟動（第 3.1 節），訓練中，尚未評估；結果一節是「尚未執行」。** 這裡沒有計算任何模型的 test 數字。
- 寫定時間：2026-12-20 16:01（台北時間）。

## 1. replicate 的定義

- 一個 replicate r = 240 次訓練：Hybrid 與 λ = 0 兩個 arm × M4、M7 × 五折 × training seed 0、1、2 × 四格設定（lr 1e-3、3e-4 × wd 1e-4、1e-2），c = 25。模型 id 與 E1 相同：`<arm>-perm-<group>-c25-f<fold>-s<seed>-<cfg>`。
- 標籤：train 與 validation 各自在任務內置換（各部分、各任務的失敗數不變），test 標籤是 NaN。
  - r = 0：`comp.v4_train.fit_labels_v4(d, sp, "perm", seed)`，亂數 `[20261220, fold, seed]`，就是 E1 用的那一組。
  - r ≥ 1：與上面的 perm 分支逐行相同（同樣的迴圈順序：先 train 後 validation，任務 0..9），只把亂數改成 `np.random.default_rng([20261224, r, fold, seed])`。
- 同一 (r, fold, seed) 的四個條件（2 個 arm × 2 個組別）與四格設定共用同一組標籤（meta 的 `y_fit_sha`）。

## 2. 與 E1 相同的部分

執行程式 [`complementarity/scripts/v4_diag_perm_run.py`](../../../complementarity/scripts/v4_diag_perm_run.py) 直接匯入既有程式，不複製、不修改：

- 訓練函式 `comp.v4_train.fit_v4`、配對池 `build_pool`、配對排程 `PairSchedule`（配對抽樣種子 20261222、每步 16 對、λ = 0.5）、模型初始化種子 `rq3_train.seed_int`、四格設定、最多 100 個 epoch、patience 10、以 validation BCE 做 early stopping 與選模。
- 配對池與排程由 replicate 自己的標籤重建（沿用 `v4_run.Ctx` 的建法，只換標籤函式）。
- 裝置與平行方式：server B 的 RTX 3090（index 1），4 個 worker 共用一張 GPU，`setup_torch(1)`（關閉 TF32、1 個執行緒），與 E1 相同。
- 不同之處只有兩點：標籤（第 1 節）；每個模型只存 npz（meta、逐次分數 `percall`、`part`、`keys_sha`），不存權重（.pt）。meta 另外加上 `replicate`、`label_rng_seed`、`written_at`、`cuda_visible_devices`。
- 可續跑（已完成的模型會略過）；`STOP` 檔（replicate 資料夾、`$COMP_WORK/v4/diag/perm/` 或 `$COMP_WORK`）會讓每個 worker 在目前的模型結束後停止；每個 replicate 的 `run.json` 固定設定，續跑時設定不同就停止。

依序執行多個 replicate 的腳本是 [`complementarity/tools/v4_diag_perm_driver.sh`](../../../complementarity/tools/v4_diag_perm_driver.sh)：一個 replicate 的 240 個 npz 都存在才算完成，完成後才開始下一個；過了期限（計畫：2026-12-21 08:00 台北時間）或有 STOP 檔就不再開始新的 replicate；結束時寫 `$COMP_WORK/v4/diag/perm/DONE`（完成的 replicate 與結束原因）。它只訓練，不評估任何 test 配對。期限與 STOP 兩條路徑已在暫存資料夾測過（沒有訓練任何模型）。

兩支程式在 commit `22fc709`，早於 r = 0 的執行。

## 3. r = 0 的重現與成本 T（計畫第 4.2 節第 1 步）

- 2026-12-20 15:52 依規定先列出四台 server 的 GPU 使用情況，選 server B 的 index 1（0 MiB 已用；index 0 是排除的那張，未使用）。執行中以 `nvidia-smi` 確認 4 個 worker 都在 index 1 的 bus 上，各約 1.1–1.5 GB；index 0 是 0 MiB。當時 server B 的 CPU 負載約 18（24 核），有其他工作在跑。
- 執行：15:53:14 第一個 worker 開始，16:00:41 最後一個模型寫出（台北時間），程式版本 `22fc709`，`CUDA_VISIBLE_DEVICES=1`，4 個 worker。
- **T = 447.7 秒**（約 7.5 分鐘；240 次訓練各自的訓練時間加總 1,605 秒）。
- 與 E1 存檔的 240 個 perm 模型逐一比較：240 個都存在，`percall` 逐位元相同（含 NaN 的位置），最大絕對差 0.0；`part`、`keys_sha`、`val_loss`、`best_epoch`、`epochs_run`、每個 epoch 的 loss（`history`）、`val_rank_history`、`y_fit_sha`、`sched_sha1`、`seed_int`、`init_sha1`、lr、wd、λ 都相同。**240 / 240 通過。**
- 依計畫第 4.2 節的表：50 × T = 22,386 秒 ≈ 6.2 小時 ≤ 8 小時。次數 N 由計畫第 8 節的紀錄鎖定，不在本文件決定。
- 結果檔：[`permutations/r0_check.json`](../../../audit/results/final_1223_v4/diagnostics/permutations/r0_check.json)。這一步只比較陣列，沒有計算任何 AUROC 或配對值。

### 3.1 鎖定 N 與啟動 r = 1..50（計畫第 4.2 節第 2 步、第 4.3 節）

- 2026-12-20 16:07 在計畫第 8 節寫入 N = 50（50 × T ≤ 8 小時，表的第一列），commit `509775c`；當時 r = 1 為 0/240，沒有任何 r ≥ 1 的模型。同一行事先定義第 4.3 節的 k：只計入 240 個模型都在期限 2026-12-21 08:00 之前寫完（meta 的 `written_at`）的 replicate；在期限前開始、期限後才完成的 replicate 不計入 k，另列。
- 2026-12-20 16:08 再列一次四台 server 的 GPU 使用情況，server B 的 index 1 為 0 MiB（index 0 是排除的那張，未使用）。
- 2026-12-20 16:08:23（台北時間）在 server B 的 tmux session `v4d_perm` 啟動 driver：replicate 1..50，期限 2026-12-21 08:00，`CUDA_DEVICE_ORDER=PCI_BUS_ID`、`CUDA_VISIBLE_DEVICES=1`，程式版本 `509775c`（執行程式與 driver 自 `22fc709` 起未改）。r = 1 於 16:08:26 開始。
- 啟動後約 1.5 分鐘確認：`nvidia-smi` 顯示 4 個 worker 都在 index 1 的 bus 上（各約 1.1 GB），index 0 是 0 MiB；4 個 worker 的環境都是 `CUDA_DEVICE_ORDER=PCI_BUS_ID`、`CUDA_VISIBLE_DEVICES=1`；r = 1 已寫出 43/240 個模型，紀錄檔有逐個模型的訓練紀錄。這裡只看了進度，沒有評估任何 test 數字。
- 預計完成：啟動時間 + 50 × T ≈ 2026-12-20 22:21（台北時間）。T 是在 server B 的 CPU 負載約 18 時量的，實際時間可能不同。
- 結束時 driver 寫 `$COMP_WORK/v4/diag/perm/DONE`（完成的 replicate 與結束原因）。

## 4. 標籤與配對池的檢查（計畫第 4.6 節，CPU）

範圍：r = 0..50，每一折、每個 training seed。結果檔：[`permutations/label_checks.json`](../../../audit/results/final_1223_v4/diagnostics/permutations/label_checks.json)、[`permutations/pool_by_true_outcome.csv`](../../../audit/results/final_1223_v4/diagnostics/permutations/pool_by_true_outcome.csv)。

### 4.1 標籤

全部通過（五折都是）：

- 各部分（train、validation）、各任務的失敗數與真實標籤相同；
- test 標籤全部是 NaN；
- 每個 replicate 的標籤都與真實標籤不同，也與同一 (fold, seed) 的其他 50 個 replicate 都不同；
- 每個 (r, fold, seed) 的 `y_fit_sha` 列在 `label_checks.json`；r = 0 的值與 E1 存檔 meta 的 `y_fit_sha` 相同（第 3 節逐一比較）。
- 由各 replicate 標籤建出的 train 與 validation 配對池都不含 test 場景，池中的 episode 都在該部分之內。

### 4.2 用到真實 episode 性質的篩選

配對池（`comp.v4_train.build_pool`）先取該部分中 `in_E == 1` 且 `n_calls ≥ 25` 的 episode，再依（置換後的）標籤分成失敗端與成功端，只留兩端都有的場景。前兩個條件是真實 episode 的性質，與標籤無關，所以在每個 replicate 都排除同一批 episode。依真實成敗分開（五折各自；每一折的 train 1,920 筆、validation 480 筆）：

| 折 | 部分 | 真實失敗 / 成功 | 被排除的真實失敗 | 被排除的真實成功 | 其中 `n_calls < 25`（失敗 / 成功） | 其中不在 E（失敗 / 成功） |
|---|---|---|---|---|---|---|
| 0 | train | 588 / 1332 | 35 | 722 | 0 / 659 | 35 / 125 |
| 1 | train | 607 / 1313 | 33 | 704 | 0 / 640 | 33 / 127 |
| 2 | train | 643 / 1277 | 38 | 700 | 0 / 640 | 38 / 122 |
| 3 | train | 586 / 1334 | 32 | 741 | 0 / 676 | 32 / 128 |
| 4 | train | 592 / 1328 | 32 | 775 | 0 / 712 | 32 / 128 |
| 0 | val | 168 / 312 | 8 | 164 | 0 / 145 | 8 / 32 |
| 1 | val | 158 / 322 | 10 | 188 | 0 / 171 | 10 / 30 |
| 2 | val | 135 / 345 | 6 | 183 | 0 / 166 | 6 / 34 |
| 3 | val | 176 / 304 | 13 | 175 | 0 / 162 | 13 / 27 |
| 4 | val | 171 / 309 | 9 | 144 | 0 / 125 | 9 / 31 |

（兩個條件會重疊，所以「其中」兩欄相加可能大於被排除的總數。）`n_calls < 25` 的 episode 全部是真實成功（提早完成任務而結束）；沒有任何真實失敗少於 25 次呼叫。

配對池依真實成敗的組成（15 個 fold × seed 的平均；r ≥ 1 是 50 個 replicate 的平均，各 (fold, seed) 的最小、最大見 CSV）：

| 部分 | 標籤 | 池中 episode | 其中真實失敗 | 其中真實成功 | 配對數 |
|---|---|---|---|---|---|
| train | r = 0 | 903.2 | 485.9 | 417.3 | 987.7 |
| train | r ≥ 1 平均 | 898.7 | 484.5 | 414.2 | 979.2 |
| val | r = 0 | 227.0 | 127.9 | 99.1 | 256.4 |
| val | r ≥ 1 平均 | 231.5 | 131.8 | 99.7 | 257.1 |

各部分整體的真實失敗比例約 31%（train，每折平均 603.2 / 1,920）與 34%（val），配對池中約 54%（train）與 56%（val）。r = 0 時 train 配對池的配對依兩端的真實成敗：失敗端真實失敗、成功端真實成功 113.1；兩端都是真實失敗 433.7；兩端都是真實成功 326.2；失敗端真實成功、成功端真實失敗 114.7（15 個 fold × seed 的平均）。

BCE 的遮罩（`rq3_train.DevData.inputs`）：每筆 episode 只有前 L = min(n_calls, 25) 次呼叫進入 BCE，L 也是真實 episode 的性質。真實失敗的 L 全部是 25；真實成功的 L 平均 23.2–23.6，train 中約 49–54% 的真實成功 L < 25（各折的數字在 `label_checks.json` 的 `bce_mask_L`）。

以上只是描述這些篩選與遮罩在置換標籤下仍帶有真實 episode 的資訊，不據此對 I 下任何結論。

### 4.3 選模與 test 資訊

依程式（`label_checks.json` 的 `code_facts`）：

- early stopping 與最佳 epoch 用 `rq3_train.eval_loss` 在 validation episode 上的 BCE，標籤是置換後的 fit 標籤；四格設定之間選 validation BCE 最小者（`v4_eval.select`，同值依設定名稱）。兩者都只用置換後的 validation 標籤。
- `fit_v4` 檢查 test 標籤是 NaN，並檢查 train、validation、配對池與 validation 配對都不在 test 場景（`Split.assert_fit_indices`）；test episode 只在訓練結束後由 `score_lstm` 計分。本次的 r = 0 與 E1 逐位元相同，也表示訓練與選模的輸入與 E1 一致。

## 5. 結果

尚未執行。N = 50 已在啟動前寫進計畫第 8 節；r = 1..50 正在訓練（第 3.1 節）。評估在訓練結束（或期限）之後只跑一次。

### 5.1 評估程序（程式已寫好並自我測試；尚未對任何 r ≥ 1 執行）

寫定時間：2026-12-20 16:44（台北時間）。事後（post hoc）的探索性分析；不論結果如何，原 V4 的判定不變。

- 程式：[`complementarity/scripts/v4_diag_perm_eval.py`](../../../complementarity/scripts/v4_diag_perm_eval.py)，commit `35755a8`。估計直接呼叫 `comp.v4_diag.replicate_estimates(<models>, 'perm')`（與 A 相同的選模、OOF、四種聚合、815 對、seed 平均、場景重抽），不複製、不修改。這支程式只加上 replicate 的集合、檢查、表格、跨 replicate 的摘要與第 4.5 節的描述用詞。
- replicate 的集合（計畫第 8 節 16:07 的定義）：依序看 r = 1..50。240 個模型檔都存在、且每個 meta 的 `written_at` 都早於 2026-12-21 08:00（台北時間）才計入 k；r = 1..k 必須連續。期限後才完成的 replicate 另列，不評估。r = 0 是 E1 的模型（`v4/e1/models`，perm），另列，不進入 r = 1..k 的摘要。
- 安全機制：r ≥ 1 的模型檔只有 `--final` 會打開，且 `$COMP_WORK/v4/diag/perm/DONE` 必須存在。`--final` 會在評估紀錄（`v4/diag/perm_eval_log.txt`，另複製到 `permutations/eval_log.txt`）寫一行；第二次 `--final` 必須給 `--rerun-reason`（理由寫進紀錄），否則拒絕。`--progress` 只數檔名。
- 先檢查、後估計：每個用到的 replicate 有 240 個模型；同一 (r, fold, seed) 的四個條件（含四格設定）只有一個 `y_fit_sha`，且等於 `label_checks.json` 的值；不同 r 的 `y_fit_sha` 都不同；`keys_sha` 與 `part` 等於資料集與該折的切分；每個 meta 都記錄 GPU 型號與 `cuda_visible_devices`（r = 0 的 E1 meta 沒有後者與 `written_at`，另註）；k ≥ 2，且用到的 replicate 都在 DONE 的完成清單中。任何一項不通過，只寫 `checks.json`，不計算任何估計。
- 輸出（`diagnostics/`）：`permutations.csv`（每個 replicate 一列，r = 0 標明；max 聚合下九個量的值、區間與重抽標準誤；條件 (a)–(d)；last、mean、last5 下的 I 與 G(Hybrid) 附區間；四種聚合下三個 seed 各自的 I；0–1 尺度、完整精度）；`permutations/` 下的 `by_fold_seed.csv`、`selected.csv`、`timing.csv`、`summary.json`、`summary_table.csv`、`descriptors.json`、`checks.json`、`manifest.json`、`eval_log.txt`。
- 摘要（r = 1..k，各聚合、各量）：中位數、平均、標準差（ddof 1）、最小、最大、負值次數、區間不含 0 的次數、各 replicate 重抽標準誤的中位數；每個 seed 的負值比例（第 4.7 節最後一點）；max 的 I 另列比 r = 0 的值小的次數。
- 描述用詞（`descriptors.json`，機械判斷，照第 4.5 節）：偏移重現（I < 0 的比例 ≥ 80%）；原單次結果在尾端（比 r = 0 的 I 小的比例 < 5%，且偏移重現不成立）；控制不穩（I 的跨 replicate 標準差 ≥ 重抽標準誤的中位數）；聚合方式（四種聚合各自 I < 0 的比例，依第 4.5 節的規則寫出「結果對聚合方式敏感」、「各種聚合都有偏移」或「只列表」）。分母是 k。「比 r = 0 小」用 r = 0 未四捨五入的值；另列以計畫寫的 −7.0（−0.070）計算的次數與判斷，兩者不同時兩個都報。k ≤ 10 時註明只作診斷、不估尾端機率。
- 自我測試（`--selftest`，server A 的 CPU，2026-12-20 16:44，commit `35755a8`；[`permutations/eval_selftest.json`](../../../audit/results/final_1223_v4/diagnostics/permutations/eval_selftest.json)）：(i) 只用 r = 0：`table_e1.csv` 的九列 `V4-E1-PERM-*`（值與區間）、`aggregation.csv` 中 perm 的 max 九列（值、區間、三個 seed）、`aggregation/estimates_detail.csv` 中 perm 四種聚合的全部值（含重抽標準誤、五折）都重現，最大絕對差 0.0；條件 (a)–(d) 與 `aggregation/conditions.json` 相同；r = 0 的 meta 檢查通過。(ii) 在記憶體中建的合成表上 43 項單元測試全部通過：摘要的各統計量；每個描述用詞成立與不成立的情況（包括剛好 80%、剛好 5%、標準差等於標準誤中位數、與 r = 0 同值不算「更小」）；k 的規則（全部準時、最後一個超過期限、剛好在期限、未完成、未開始、不連續、缺 `written_at`）；`--final` 的閘門。
- 另在暫存資料夾做過一次端到端測試（不 commit）：用 E1 的 r = 0 檔案複製出假的 r = 1、2、3（改 meta 的 `replicate`、`y_fit_sha`、`written_at`；r = 3 設在期限後），以 `--final` 跑完整流程：k = 2、r = 3 列為期限後完成，各輸出檔都寫出，r = 1、2 的列與 r = 0 完全相同；第二次 `--final` 被拒絕。測試檔已刪除。
- 2026-12-20 16:44 的進度（只數檔名）：r = 1..4 各 240/240，r = 5 為 145/240，DONE 不存在。沒有打開、也沒有評估任何 r ≥ 1 的模型檔。
