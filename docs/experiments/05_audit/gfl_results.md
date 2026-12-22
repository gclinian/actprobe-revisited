# 訓練輪次與資料量的補充實驗：結果的獨立重算（gfl_results）

- 性質：RQ4 的追加探索性訓練診斷（`docs/plan/PLAN_GF_LEARNING.md`）第 6 節步驟 7 的獨立重算。
- 查核對象：正式訓練 `gf_learning_v1` 的 2,460 個 fit 檔（server 上的 `fits/*.npz`、`*.pt`、`plan.json`、`logs/`、`DONE_K1`–`DONE_K4`），以及 commit `822ae03` 的 `complementarity/results/gf_learning_v1/` 全部 23 個檔案。另外核對了 server 輸出目錄中沒有提交的 `history.csv.gz`、`oof_scores.csv.gz`（本機未追蹤的副本與 server 副本 sha256 相同，也與 `manifest.json` 相同）。
- 方法：用我自己的程式在 server D 的 CPU 上重算（`nice -n 10`，`CUDA_VISIBLE_DEVICES` 為空）。程式與中間輸出只放在 scratch，不進 repo。沒有 import `gf_learning_eval`、`comp.gfl`、`comp.gf`。只用到：`rq3_data.load_dataset`、`make_split`（資料與切分）、`v4_train.fit_labels_v4`（只用來交叉核對我自己寫的置換第 0 組）、`comp.pairs.build_pairs(25)` 與 `boot_weights()`、`comp.v3.oof`（第一階段的參考分數）。子集、標籤、候選權重、選模、OOF、配對值、重抽統計、百分位、負對照、判讀、前向計算與雜湊都是我自己寫的。
- 原始 run 目錄、輸出目錄與 `gf25_v1` 都只讀，沒有改動任何檔案。
- 完成時間：2026-12-22 17:31（台北時間）。

## 1. 結論

**未通過**：1 項重大，3 項次要，3 項小意見。

- 所有 CSV、JSON 與圖的數字都與我從原始 fit 檔重算的值一致：選模 0 處不同，OOF 分數與配對值逐位元相同，`metrics.csv`、`contrasts.csv`、`perm_replicates.csv` 最大差 5.6e-16。八項判讀比較的負對照、判讀與「對照不穩定」的註記也都與我的結果相同。
- 重大的一項是 `tables_zh.md` 的 4 個儲存格寫錯了數字（第 3 節）。評估端自己在提交後也發現並回報了這一點。錯的只有這個檔案。

## 2. 我從計畫取用的定義

- 子集：每折、每任務，取該任務的 32 個訓練場景（`make_split` 的 `train_cells`），依場景編號排序，用 `default_rng([子集種子, fold, task_id]).permutation(32)` 排序後取前 8、16、24 個。100% 用該折全部的 train。
- part：0 = 本次訓練用到的 train，1 = validation，2 = test，3 = 沒用到的 train。
- 標籤：true = 真實成敗；置換第 r 組 = 先把 train 限定為子集，再分別在任務內打亂子集 train 與 validation，第 0 組用 `default_rng([20261220, fold, seed])`，第 1–4 組用 `default_rng([20261220, fold, seed, r])`；沒用到的 train 與 test 都是 NaN。`y_fit_sha` = NaN 換成 −1、轉 int8 之後的 sha1。
- 候選：A10 = 嚴格創新低才重設等待、連續 10 輪沒有新低就停止，取停止前的最低者；A100 = 最低 validation BCE，同值取最早；A-rank = 最高 validation AUROC，同分取 BCE 較低，再取較早；U700 = 14 個更新檢查點中最低的 validation BCE，同值取最早。輪次從 1 起算。
- 過度擬合跡象：第 100 輪 validation BCE 高於最低值，且第 100 輪 train BCE 低於最低值（最早的那一輪）所在輪次的 train BCE。
- 跨 4 格選模：A10、A100、U700 取該候選 validation BCE 最低的一格，同值取設定名稱較小者；A-rank 取 validation AUROC 最高者，同分依序取 BCE 較低、輪次較早、設定名稱較小者。
- 風險分數：選中的 fit、選中的候選，在有效呼叫 0–24 的逐次分數取最大值；每筆 episode 用 test 折含有它的那個 fit。
- 配對值：815 對，失敗端分數較高記 1，差距 ≤ 1e-6 記 0.5，其餘 0；每對先平均三個 seed，再對配對平均。區間：`boot_weights()["init"]`（2,000 次、種子 20261118）的加權平均，取 2.5 與 97.5 百分位。差值與差中之差都先逐對相減，共用同一組權重。
- 負對照與判讀：計畫第 5 節（未四捨五入）。水準條件 = 該比較用到的每個置換模型組區間下界 ≤ 0.5；差值條件 = 同一個比較在置換之下的區間包含 0。五組置換中有兩組以上不符合時加註「對照不穩定」。
- 計畫沒有寫明、我沿用評估程式的定義（只影響描述列）：「三組平均」= 每對先在各子集內平均 seed，再平均三個子集；描述性比較的清單與 `contrasts.csv` 的 `contrast` 欄文字一致（我依文字自己寫成線性組合）。

## 3. 發現

### 重大

**M1　`tables_zh.md` 有 4 個儲存格是置換第 0 組的數字，不是真實標籤的數字。** 我把 `tables_zh.md` 的 338 個數字儲存格逐一與我自己的值（×100、由未四捨五入的值四捨五入一次）比對，334 個相同，以下 4 個不同：

| 行 | 位置 | 檔案寫的 | 正確（真實標籤） |
|---|---|---|---|
| 58 | 表 3、規則 A100、25% 的 GF7 − GF4 | 1.2 [-3.2, 5.8] | -2.9 [-7.5, 1.7] |
| 61 | 表 3、規則 A100、100% 的 GF7 − GF4 | 2.2 [-2.8, 7.0] | -2.8 [-6.8, 1.0] |
| 63 | 表 3、B-DD | 1.0 [-5.4, 7.2] | 0.0 [-4.8, 4.9] |
| 102 | 表 4、25% 子集 1 的 GF7 − GF4 | 1.2 [-3.2, 5.8] | -2.9 [-7.5, 1.7] |

- 檔案寫的值正是置換第 0 組的 B-D25、B-D100、B-DD。原因與評估端的說明一致：`tables_zh()` 用 `id` 建索引，而置換第 0 組的對照列與判讀列共用同一個 `id`，後面的對照列蓋過了真實標籤列。
- 影響：這是一個提交給讀者的結果檔，而且錯的正是 B 的主要讀法（B-DD）與兩項判讀比較，正負號也反了。同一檔案的表 2 是對的，所以這份表自相矛盾。`contrasts.csv`、`metrics.csv`、`checks.json`、圖 B 都正確，不受影響。
- 建議：由協調者決定。修正 `tables_zh()` 的索引（只取 `labels == "true"` 的列），從已經存在的 CSV 只重新產生 `tables_zh.md`，不重跑評估；改過的程式需要再查核。在那之前，任何文件都不要從表 3、表 4 取 B-D25、B-D100、B-DD。

### 次要

- **m1　計畫第 7 節列出的交付檔沒有全部進 repo。** `history.csv.gz`（6.75 MB）與 `oof_scores.csv.gz`（11.1 MB）超過 `leak_check.sh` 的 3 MB 上限，沒有提交，只留在 server 與本機的未追蹤副本（sha256 與 `manifest.json` 相同，我核對過內容）。數字不受影響，但結果資料夾的 README 必須寫明。
- **m2　`manifest.json` 列了 `oof_scores_perm_reps.csv.gz`（置換第 1–4 組的 OOF 分數），這個檔案沒有抓回、沒有提交，評估端的回報也沒有提到。** `by_pair.csv.gz` 只有 130 欄，沒有第 1–4 組。所以只靠 repo 裡的檔案，無法重算 `perm_replicates.csv` 與「對照不穩定」的計數（計畫第 11 節第 1 點要求「能由逐筆輸出重算每個差值」）。我從原始 fit 檔重算，結果相同。
- **m3　`plan.json` 記錄的計畫文件雜湊（3de2ffcc…，`f838656` 的版本）與現在的文件（0cefa8e8…）不同。** 我用 git 確認 `6e9746a` 之後計畫文件只有第 13 節增加了執行紀錄，第 0–12 節（設計、選模、比較、判讀規則）沒有任何改動。沒有規則被改，但結果資料夾的文件應寫明這一點，否則讀者會以為雜湊不符。

### 小意見

- n1　A-OWN7 與 A-OWN6 都是 0.0 [0.0, 0.0]：GF7、GF6 在 15 組（fold, seed）中 A10 與 A100 都選到同一份權重（選模我獨立確認）。依規則 A-OWN7 讀作「無法區分」（下界不大於 0、上界不小於 0），這是規則的機械結果。文字不可寫成「相同」；A-DD（+0.4）的估計值完全來自 GF4 自己的變化（A-OWN4 −0.4），必須與兩組各自的變化並列。
- n2　描述列 B-D25-pool 的上界是 −0.000138，四捨五入後顯示為「-0.0」；B-D75-pool 的上界 +0.000156 顯示為「0.0」。兩者都是描述列，不給讀法，但寫文字時不要把「-0.0」讀成「低於零」或改寫成 0。
- n3　評估端回報的「A10 在每一列 100% 觸發停止」「過度擬合跡象 0.90–1.0」與我重算的值相同；這兩個都是描述，不是判讀。

## 4. 查核項目與結果

### (a) 完整性與 meta

- `plan.json` 的四批 id 與我依第 3 節自己列出的 id 完全相同（540、240、720、960，共 2,460）。`fits/` 下 2,460 個 `.npz`、2,460 個 `.pt`，與預期的 id 一一對應，沒有多也沒有少。
- 我用 `plan.json` 的 settings 重算 `config_sha` = f31c21d1…，等於 `plan.json` 與每個 fit 的值。
- 每個 fit 的 meta：`run`、`id`、`labels`、`perm_rep`、`group`、`fraction`、`subset`、`subset_seed`、`fold`、`seed`、`cfg`、`batch`、`c`、`max_epochs` 都與檔名一致；`epochs_run` = 100、`status` = ok 全部成立（0 個例外）；`keys_sha` 等於資料檔的 keys 雜湊。
- 每批內與四批之間都只有一個 `code_sha`（00f050b3…）、一個 `runner_sha`（60c8fdde…）、一個 GPU 型號（RTX 4090）、一個 torch 版本（2.10.0+cu128）、一個裝置（cuda）。commit：K1 `fa02f4c`，K2、K3 `71d6575`，K4 `a046e45`。這三個 commit 的 `gfl.py`、`gf_learning.py` 的 sha256 都等於 meta 記錄的值，`git diff` 在 `complementarity/src`、`gf_learning.py`、`gf_learning_tests.py`、`gf_learning_driver.sh`、`env.sh` 上是空的。
- `part`：2,460 個都等於我自己的切分與子集（0 個不同）；`n_train` 等於我的子集筆數；子集逐層包含（15 組都成立）。
- 標籤：2,460 個 `y_fit_sha` 都等於我自己產生的標籤的雜湊（0 個不同），我的標籤在 test 列全是 NaN，所以雜湊相符也證明 test 列交給訓練程式的是 NaN。置換第 0 組：我自己的實作與 `fit_labels_v4`（子集切分）相同，100% 時也等於 `gf25_v1` 的置換標籤雜湊（15 組都相同）。同一格的 GF4 與 GF7 標籤與子集雜湊都相同（0 個不同）；每個（fold, seed, 比例）下 true 與置換 0–4 的六份標籤彼此不同（0 個違反）。
- `finished_at` 介於 14:59:03 與 16:58:57，都早於正式評估開始的 17:12:08。

### (b) 候選權重與過度擬合跡象

- 從每個 fit 的 `hist` 與 `ucheck` 依第 2 節的定義重算四種候選的輪次、validation BCE、validation AUROC、是否停止、停止輪次與 U700 的更新次數，2,460 個 fit 與 meta 全部相同（0 個不同）。沒有 fit 缺少 A-rank。
- `hist` 的結構：輪次 1–100、每輪更新次數 = ceil(n_train / 64)、累積更新次數是其累加；`ucheck` 的 14 個檢查點正好在第 50、100、…、700 次更新，記錄的輪次等於該次更新所在的輪次。全部成立。
- 過度擬合跡象：2,460 個都與 meta 相同；`training_summary.csv` 41 列的比例、A10 停止比例、A10 停止輪次中位數與 A100 輪次中位數與我的值相差 0。例：真實標籤 100% 的 GF4 0.9333、GF6 1.0、GF7 1.0；置換第 0 組 GF4 25% 1.0、GF4 100% 0.9、GF7 25% 0.9833、GF7 100% 1.0。
- `n_val_pairs`：2,460 個 fit 的 meta 值與 `hist` 每一列的值，都等於我依各自的訓練標籤（置換 fit 用置換後的標籤）重算的 validation 配對數。

### (c) 選模

- 我選出 2,460 筆（41 個條件 × 15 組 fold、seed × 4 種規則），與 `selected.csv` 的 2,460 列逐列比對，選中的設定、候選輪次與 validation BCE 都相同（0 處不同）。`fits.csv` 的 `selected_*` 四欄也相同。

### (d) OOF 分數與配對值

- 164 個模型組（標籤、組別、比例、子集、規則），每個 seed 每筆 episode 恰好一個分數（0 個例外）；每個 fit 的 test part 正好是該 fold 的 600 筆。
- `oof_scores.csv.gz`（900,000 列，100 個模型組：真實標籤與置換第 0 組）與我的值最大差 0。
- 815 對、151 個場景、10 個任務；失敗端都失敗、成功端都成功、同一場景、成功端執行到第 25 次呼叫，全部成立。`by_pair.csv.gz` 的配對順序與列號與我的相同，130 欄（含三組平均與 6 個參考列）與我的 seed 平均配對值最大差 0。

### (e) metrics、contrasts、perm_replicates、per_seed、tables_zh

- `metrics.csv` 194 列（84 個真實標籤模型組、24 個三組平均、80 個置換模型組、6 個參考列）全部對上：點估計、區間、三個 seed 值與 seed 標準差最大差 5.6e-16；每列 815 / 151 / 10。
- `per_seed.csv` 194 列最大差 0。
- `contrasts.csv` 61 列（8 判讀、8 置換第 0 組對照、45 描述）最大差 6.9e-17；描述列的 id 集合與我的完全相同。
- `perm_replicates.csv` 120 列（40 個比較列、80 個水準列）最大差 5.6e-16，水準條件與差值條件的旗標全部相同。
- 八項判讀比較的水準條件、差值條件、負對照是否成立、讀法（中英）、五組置換中不符合的組數與「對照不穩定」註記，都與 `contrasts.csv` 和 `checks.json`（`controls`、`replicate_summary`）相同。
- `tables_zh.md`：338 個數字儲存格中 4 個不同，見 M1。其餘（表 1 的 18 格、表 2 的全部欄位、表 3 其他列、表 4 其他列、表 5、表 7）都相同；表 6 的比例與 `training_summary.csv` 相同。

### (f) 存下的分數來自存下的權重

- 我自己寫了一份函數式前向計算（不用任何模型類別：標準化 → 投影 → gate → LSTM 的 i、f、g、o 逐步計算 → 輸出層 → sigmoid，float64），讀 `.pt` 中候選對應的 state dict，對 3,000 筆 episode 重算逐次分數，與 npz 的 `percall` 比較（含 test 列）：
  - 真實標籤、A100、GF4 與 GF7、100% 與 25%（子集 1），全部 5 折 × 3 seed：60 個模型，最大差 4.8e-7。
  - 真實標籤、A10、100%、GF4、GF6、GF7：45 個模型，最大差 3.9e-7。
  - 隨機抽 12 個置換標籤的選中模型（各規則）：最大差 3.0e-7。
  - 隨機抽 12 個真實標籤的 A-rank 或 U700 選中模型：最大差 8.5e-7。
  - 全部 129 個：最大差 8.5e-7，test 列上最大差 8.0e-7；NaN 的位置都恰好是呼叫序號 ≥ min(L, 25)；state dict 的 sha1（我自己的雜湊）等於 `cand_key` 與 meta 的 `cand_state_sha1`。
- 差距在 1e-6 量級，來自 GPU float32 與 CPU float64 的運算差；比配對值的平手容差 1e-6 小，也不影響任何排序以外的量。

### (g) 外洩檢查（fold 0 與 fold 3）

- 25% 子集 1 的 fit（真實標籤與置換第 0 組、GF4 與 GF7、seed 0–2，共 24 個）：`.pt` 中的標準化緩衝值與我只用「本次訓練用到的 train 列」的有效呼叫算出的平均數與標準差（float64 累加、轉 float32、下限 1e-6）完全相同（最大差 0；A、P，GF7 另有 V0、Vt）。
- 改用其他列的統計量都明顯不同：全部 train 列至少差 0.0118（P）到 0.0453（V0）；子集加 validation 至少差 0.0085；子集加 test 至少差 0.0085。
- GF4 的影像緩衝值維持預設的 0 與 1（12 個都成立）；四個候選共用同一組緩衝值（24 個都成立）。
- 置換 fit 的 validation 配對依置換後的標籤產生：見 (b) 最後一點，2,460 個都成立。
- 沒有任何 fit 的標籤在 test 列有有限值：見 (a)，2,460 個 `y_fit_sha` 都等於 test 列為 NaN 的我的標籤。

### (h) 與先前實驗的回歸

- A10 候選在 100%、真實標籤下的 180 個 fit（3 組 × 5 折 × 3 seed × 4 格），逐次分數與 `gf25_v1` 同一（組別、fold、seed、設定）的 fit **逐位元相同**（180 / 180，最大差 0）；A10 的 validation BCE、最佳輪次、停止輪次與 `gf25_v1` 的整段歷史都相同（180 / 180）。
- 我對 `gf25_v1` 自己選模，與 `complementarity/results/gated_fusion/selected.csv` 的 45 筆相同；本回合 A10 的選模也與之相同（45 / 45）。
- 水準：本回合 A10 100% 的 GF4、GF6、GF7 與 `gated_fusion/metrics.csv` 相差不超過 3.3e-16（區間端點的浮點誤差）：GF4 71.9 [67.4, 76.0]、GF6 63.8 [59.5, 68.2]、GF7 68.6 [63.9, 73.0]。第一階段 M4、M6、M7 的參考列與 `gated_fusion/metrics.csv` 相差不超過 4.4e-16。REG-GF4、REG-GF6、REG-GF7 都是 0 [0, 0]。
- 差值：本回合的 A-E10（GF7 − GF6，A10）= 4.8 [0.4, 8.7]，A-D10（GF7 − GF4，A10）= −3.3 [−7.3, 0.6]，與 `gated_fusion/contrasts.csv` 的 C1、C2 相同（未四捨五入的值相同）；`gf25_v1` 置換之下的 C1 是 +4.5 [−0.3, 9.3]。這些在本回合只描述，`gf25_v1` 原有的判定不變。

### (i) 評估只執行一次

- `eval_log.txt`（repo 與 server 相同）只有兩行：17:12「gate passed」與 17:12「completed (23.3 s)」，同一次執行，commit `a71fd74`，mode formal。server 的執行紀錄：17:12:08 開始、17:12:34 結束，exit 0，stderr 空。17:11:37 那一次啟動因工作目錄錯誤，python 找不到程式檔就結束（stderr 一行），沒有留下任何 log 行或輸出。輸出目錄沒有先前評估被移走的資料夾。
- `gf_learning_eval.py` 在 `6325b23`（第二輪查核通過的版本）、`a71fd74`（評估時）與 HEAD 的 sha256 都是 7f4b901d…，與 `manifest.json` 相同；`6325b23..a71fd74` 之間這個檔案沒有差異。
- `manifest.json`：列出的 19 個檔案中，repo 裡有的 18 個 sha256 都相符（含本機未追蹤的兩個大檔），`oof_scores_perm_reps.csv.gz` 不在 repo（m2）。counts（2,460 fits、164 arms、815 / 151 / 10）、GPU 型號、批次、評估 commit 與我的值相同；`train_time_s_total` 等於 `fits.csv` 的加總。repo 與 server 輸出目錄的 25 個檔案 sha256 相同。
- `fits.csv` 2,460 列：id 集合與預期相同，候選欄位、過度擬合跡象、`n_val_pairs`、`n_train`、`y_fit_sha`、`finished_at`、訓練秒數、GPU、狀態與選中旗標全部與 meta 和我的重算相同。`history.csv.gz` 246,000 列，與 2,460 個 `hist` 全部比對（不只抽樣 30 個）最大差 0；`ucheck.csv.gz` 34,440 列最大差 0。

### (j) 圖

- 圖 B（看過 PNG）：實心點與區間等於 `metrics.csv` 的 A100 子集 1 與 100%（GF4 64.3、65.9、68.3、71.4；GF7 61.4、65.3、65.0、68.6），右格是真實標籤的 −2.9、−0.6、−3.3、−2.8 與其區間（不是置換的值）；空心記號等於子集 2、3 的值（例如 50% 子集 2 的差值 −6.7 [−11.2, −2.2]、75% 子集 3 的 −5.8 [−10.4, −1.0]）。有 50 的機率線與零線。
- 圖 A（看過 PNG）：我從 `hist` 重算 15 組（fold, seed）的中位數，例如 GF7、lr 1e-3、wd 1e-4 第 100 輪 validation BCE 1.547、train BCE 0.074；GF4 同一格 0.955、0.148；GF6 lr 3e-4、wd 1e-4 第 100 輪 1.136，都與圖上的曲線一致。底列的中位數刻度與選中輪次（GF4 A10 8、A100 8 且有一點在 77、A-rank 15 且範圍 1–98；GF6、GF7 A-rank 約 36、34；A10 停止輪次 21、12、12）與 `selected.csv`、`training_summary.csv` 一致。輪次從 1 標示。

### (k) 事件順序

- 計畫 `6e9746a`（13:46）早於本回合第一份程式 `1d29931`（14:04）。
- 訓練端最後一次改程式 `37c4a42`（14:41），第二輪查核通過 `fa02f4c`（14:57），正式訓練 14:58:55 開始。評估端最後一次改程式 `6325b23`（15:04），第二輪查核通過 `a046e45`（15:48），早於正式評估（17:12）。
- 最後一個 fit 完成於 16:58:57，四個 `DONE` 都在，早於評估。
- 訓練的 45 個 log 檔沒有任何 AUROC 字樣，只記 train 與 validation 的候選輪次；`precheck.json`、`timing.json`、`timing_runs.json`、`unit_tests.json` 中與 AUROC 有關的只有合成資料與 validation 的值，沒有 test 的指標。
- `6e9746a` 之後計畫文件只增加第 13 節的紀錄（m3）。

### (l) 既有檔案沒有改動、隱私

- `git diff 6e9746a -- audit/results` 是空的；`git diff 6e9746a --stat -- complementarity/results` 只有 `gf_learning_v1/` 的 23 個新檔；`6e9746a` 已存在於 `complementarity/src`、`scripts`、`tools` 的檔案沒有一個被修改（只有新增）。server 上 `gf25_v1` 沒有任何檔案的修改時間晚於 12-21。
- 隱私：結果資料夾（gz 解壓、PDF 文字與字串、PNG 字串）與本回合的程式，對 server 名稱、儲存主機、鏡像路徑、本機使用者與主機名、`/home/`、`/Users/`、`/mnt/`、e-mail、GPU UUID、IPv4 掃描，0 筆。唯一的「/home/」出現在 `gf_learning_eval.py` 的隱私掃描程式本身，不是外洩。只有 GPU 型號名稱出現，這是允許的。

## 5. 我重算的主要數字（×100，四捨五入一次）

- 100%、真實標籤（A10 / A100 / A-rank / U700）：GF4 71.9 [67.4, 76.0] / 71.4 [66.9, 75.5] / 71.2 [67.2, 75.2] / 69.5 [64.8, 74.0]；GF6 63.8 [59.5, 68.2] / 63.8 [59.5, 68.2] / 63.3 [58.6, 67.7] / 62.5 [57.9, 67.1]；GF7 68.6 [63.9, 73.0] / 68.6 [63.9, 73.0] / 67.5 [62.9, 72.0] / 67.2 [62.5, 71.8]。
- A100、子集 1，25% / 50% / 75%：GF4 64.3 [59.8, 68.7] / 65.9 [60.9, 70.7] / 68.3 [63.3, 73.1]；GF7 61.4 [56.7, 66.0] / 65.3 [60.6, 70.0] / 65.0 [59.9, 69.9]。
- 八項判讀比較（置換第 0 組的負對照全部成立；讀法全部「無法區分」）：

| 代號 | 真實標籤 | 置換第 0 組 | 五組中不符合 | 註記 |
|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, 0.6] | 2.6 [−2.0, 7.5] | 3（第 1、2、4 組） | 對照不穩定 |
| A-D100 | −2.8 [−6.8, 1.0] | 2.2 [−2.8, 7.0] | 3（1、2、4） | 對照不穩定 |
| A-DD（A 主要讀法） | 0.4 [−0.4, 1.3] | −0.5 [−2.9, 2.0] | 3（1、2、4） | 對照不穩定 |
| A-OWN7 | 0.0 [0.0, 0.0] | 0.3 [−1.8, 2.6] | 2（1、4） | 對照不穩定 |
| A-OWN4 | −0.4 [−1.3, 0.4] | 0.8 [−0.7, 2.4] | 3（1、2、4） | 對照不穩定 |
| B-D25 | −2.9 [−7.5, 1.7] | 1.2 [−3.2, 5.8] | 0 | 無 |
| B-D100 | −2.8 [−6.8, 1.0] | 2.2 [−2.8, 7.0] | 3（1、2、4） | 對照不穩定 |
| B-DD（B 主要讀法） | 0.0 [−4.8, 4.9] | 1.0 [−5.4, 7.2] | 3（1、2、4） | 對照不穩定 |

- 第 1、2、4 組不符合的原因都是水準條件（100% 的置換模型組區間下界高於 50）；只有 A-DD 在第 4 組另外不符合差值條件（−3.2 [−6.1, −0.4]）。第 3 組全部符合。
- 兩組各自的變化（描述）：B-OWN7 7.2 [3.4, 10.9]、B-OWN4 7.2 [3.6, 10.9]；A-OWN6 0.0 [0.0, 0.0]。

## 6. 給協調者

- M1 需要處理：在 `tables_zh.md` 修正之前，報告、海報、整理稿與結果文件都不要從它的表 3、表 4 取 B-D25、B-D100、B-DD；正確的值在 `contrasts.csv`（`labels == true` 的列）與表 2。
- 修正 M1 時只重新產生 `tables_zh.md`，不重跑正式評估；改過的寫表程式需要另外查核。

## 第 2 輪（修正之後）

- 查核者：gflexamres2（沒有參與修正）。完成時間：2026-12-22 18:12（台北時間）。
- 對象：修正的四個 commit `40b0de2`（`gf_learning_eval.py`）、`cb69e12`（重寫的 `tables_zh.md`、`superseded_tables/tables_zh.md`、`tables_fix.json`）、`10dda23`（兩個大檔的分段、`gf_learning_bigfiles.sh`、`fetch_gf_learning.sh`）、`3aeb886`（結果資料夾 README 與相關文件的句子）。
- 方法：本機用只靠 Python 標準函式庫的自寫程式讀 csv、比對表格與雜湊；server D 的 CPU（`nice -n 10`，`CUDA_VISIBLE_DEVICES` 為空）上跑自我測試、變異測試與 `--tables-only`，全部在我自己的 scratch 工作目錄（以 `COMP_WORK` 指向 scratch，`rq3` 與 `gf25_v1` 以唯讀連結取用）。真正的輸出目錄、run 目錄、`gf25_v1` 都只讀；我沒有寫入 server 的 `eval_selftest.json`。

### 結論

**通過**：0 項重大，1 項次要，4 項小意見。第 1 輪的 M1 已更正，m1–m3 都在結果資料夾的 README 寫明。

### (a) `gf_learning_eval.py` 的改動（`git diff 6325b23 HEAD`，+281 / −2，只有 `40b0de2` 一個 commit）

| hunk | 位置 | 內容 | 歸類 |
|---|---|---|---|
| `@@ -37,6 +37,13` | 模組說明 | `--tables-only --reason` 的說明 | 新模式 |
| `@@ -1879,10 +1886,14` | `tables_zh()` | 加 `con_true = con[con.labels == "true"]` 與「真實標籤列的 id 不重複」的 assert；表 3 的索引改用 `con_true` | 寫表查詢 |
| `@@ -1890,7 +1901,7` | `tables_zh()` | 表 4 的索引改用 `con_true` | 寫表查詢 |
| `@@ -1945,6 +1956,170` | `tables_zh()` 之後 | 新函式 `last_evaluation`、`tables_inputs`、`delta_cells_check`、`_private_hits`、`tables_only` 與三個常數 | 新模式 |
| `@@ -3149,6 +3324,93` | `_selftest_body()` | 三項新測試 | 自我測試 |
| `@@ -3162,7 +3424,9` | `main()` | `--tables-only` 加入互斥模式組、新選項 `--reason` | 新模式 |
| `@@ -3175,6 +3439,21` | `main()` | `--tables-only` 的分支（在 `evaluate()` 之前 return）；`--reason` 用在其他模式時拒絕 | 新模式 |

- 沒有任何 hunk 碰到閘門、標籤、子集、候選、選模、評分、配對、bootstrap、指標、比較、負對照與讀法、`evaluated_modes`、`move_previous`、`OUTPUT_FILES`。正式與 incomplete 模式的程式路徑沒有改。
- 我逐行讀了 `tables_only()` 與 `tables_inputs()`：讀 `eval_log.txt`、`manifest.json`、`checks.json`、`metrics.csv`、`contrasts.csv`、`perm_replicates.csv`、`training_summary.csv` 與舊的 `tables_zh.md`；不開 run 目錄、fit 檔或任何分數檔（`oof_scores*`、`by_pair.csv.gz`）。寫入的只有：把舊檔移到 `superseded_tables/tables_zh.md`、新的 `tables_zh.md`、`tables_fix.json`；不寫 `eval_log.txt`。它要求最後一行評估紀錄是完成的 formal、`tables_zh.md` 的 sha256 等於 `manifest.json`、`superseded_tables/tables_zh.md` 與 `tables_fix.json` 都還不存在；新表的 35 個差值格不等於真實標籤列時拒絕寫入。

### (b) 重寫後的 `tables_zh.md`

- 我自己寫的比對程式（不 import 評估程式，id 與模型組名由表的列名自己組出）把每個數字格與 `metrics.csv`、`contrasts.csv`（只取 `labels = true`；對照段只取 `perm0`）、`perm_replicates.csv`、`training_summary.csv` 由未四捨五入的值 ×100、四捨五入一次（Decimal、half-up）的結果比對。**560 個數字格，0 個不同**：表 1 18、表 2 差值 8 與「n / 5」8、對照段 8、表 3 52（另有場景數 16）、表 4 39、表 5 比較 40 與水準 80、表 6 246、表 7 45。另外 200 個非數字格（表 2、表 5 的條件旗標、讀法、我自己從 `perm_replicates.csv` 數的不符合組數、表 5 水準列與 `perm_replicates.csv` 的二次比對）也是 0 個不同。half-up 與 Python 格式化的結果在這份資料上沒有任何差別（0 個恰好在 .05 上的值）。`per_seed.csv` 與 `metrics.csv` 的 seed 欄 194 列逐字相同，三個 seed 的平均等於點估計。表 7 正好涵蓋 45 個描述列。（第 1 輪寫 338 格，計數範圍不同；這次把表 6 與場景數也算進去。）
- 同一支程式跑在 `superseded_tables/tables_zh.md` 上，正好找到第 58、61、63、102 行這 4 格，其餘 556 格相同，所以比對程式能抓到 M1。
- `diff superseded_tables/tables_zh.md tables_zh.md` 只有第 58、61、63、102 行，內容就是 M1 表中的「正確」欄。

### (c) 其他檔案沒有變動

- `manifest.json` 列的 19 個檔案：repo 中的 16 個（`tables_zh.md` 以 `superseded_tables/tables_zh.md` 代入）sha256 全部相同；`history.csv.gz`、`oof_scores.csv.gz` 用 `gf_learning_bigfiles.sh verify` 與我自己 `cat` 分段後的 sha256 都等於 `manifest.json`（`df71c2fc…`，6,752,851 bytes，3 段；`f9868ae7…`，11,120,527 bytes，5 段；每段最多 2,500,000 bytes），也等於 server 上的整檔；`oof_scores_perm_reps.csv.gz` 只在 server，sha256 等於 `manifest.json`（`024b7bfe…`）。
- server 輸出目錄的 28 個檔案中，25 個與 repo 的對應檔 sha256 相同，另 3 個是不以整檔提交的大檔（見上）。除了 `tables_zh.md`、`superseded_tables/`、`tables_fix.json`（17:59:38）之外，所有檔案的修改時間都不晚於 17:17:56（圖）。我查核前後各列一次輸出目錄所有檔案的 sha256，相同。
- `eval_log.txt` 仍是兩行（17:12 gate passed、17:12 completed，commit `a71fd74`，mode formal），repo 與 server 相同。
- `superseded_tables/tables_zh.md` 的 sha256 `b13b1d0d…` 等於 `manifest.json` 記錄的 `tables_zh.md`；新檔 `7dc4e13e…`。
- `tables_fix.json`：舊檔與新檔的 sha256、寫出舊檔的程式（`7f4b901d…`、`a71fd74`、17:12）、寫出新檔的程式（`a8a25c4d…`、`40b0de2`、`code_clean = true`）、4 個改動的行（58、61、63、102，舊與新）、35 格核對通過，全部正確；`inputs_sha256` 的 7 個檔案與 repo 的檔案相同。我在 scratch 重跑同一模式得到的紀錄，除了時間、原因、指令列與 commit 之外每個欄位都相同。

### (d) 自我測試、變異測試、在沒有 fit 檔的地方執行 `--tables-only`

- HEAD 的自我測試，從鏡像（當時在 `3aeb886`，執行中前進到 `36f20d0`，`gf_learning_eval.py` 的 sha256 都是 `a8a25c4d…`，工作目錄乾淨）執行：**59 / 59 通過**（265 秒），含 `tables_delta_cells_true_label`、`tables_only_mode`、`tables_only_needs_completed_formal`。
- 變異：把 scratch 中的程式複本的兩處 `con_true.itertuples()` 改回 `con.itertuples()`、刪掉 assert，跑自我測試：`tables_delta_cells_true_label` **失敗**（第 61、63 行），`tables_only` 拒絕寫入；共 57 項中 55 項通過，結束代碼 1。同一個變異程式對真實 csv（我的 scratch 複本）產生的表 sha256 是 `b13b1d0d…`，與原本寫錯的檔逐位元相同；HEAD 的程式產生 `7dc4e13e…`。
- `--tables-only`：在 scratch 的 `COMP_WORK` 中只放輸出目錄的小檔（csv、json、圖、`eval_log.txt`、`manifest.json`；`tables_zh.md` 放原本寫錯的那一份），沒有 `gated_fusion/`、沒有 fit 檔，也沒有任何分數檔與 `by_pair.csv.gz`。執行成功（「4 changed lines」「Delta cells checked 35」），新 `tables_zh.md` 的 sha256 是 `7dc4e13e…`，等於已提交的檔案；前後的 sha256 清單只差在 `tables_zh.md` 移到 `superseded_tables/`、新的 `tables_zh.md` 與 `tables_fix.json`；`eval_log.txt` 沒有新行。第二次呼叫被拒絕（代碼 3）。之後在同一個 scratch 目錄呼叫 `--formal`（沒有 `--rerun-reason`）被閘門拒絕（「an evaluation of this run already passed the gate」）；這個 scratch 目錄裡沒有任何 fit 或分數檔，所以不可能算出任何指標。

### (e) 第 1 輪的次要項目

- m1：結果資料夾 README 第 7 節的檔案表列出 3 段與 5 段、大小、`join` 與 `verify` 指令、合併後的 sha256 與 `manifest.json`、server 檔相同；我照著執行 `verify`，結果相符。
- m2：README 第 7 節寫明 `oof_scores_perm_reps.csv.gz` 依設計留在 server，`perm_replicates.csv` 與「對照不穩定」的組數只能在 server 上重算，不能只靠 repo。`summary_zh.md` 與 `docs/experiments/14_gf_learning/README.md` 有同樣的句子。
- m3：README 第 4 節寫明 `plan.json` 記錄的是 `f838656` 版本（`3de2ffcc…`，我用 `git show f838656:… | sha256sum` 核對相同）；我執行 `git diff 6e9746a HEAD -- docs/plan/PLAN_GF_LEARNING.md`：只有一段從第 191 行開始的新增（32 行），沒有刪除的行，與 README 的說法一致。
- README「tables_zh.md 的更正」一節的事實（4 行與新值、19 個 manifest 檔、`b13b1d0d…`、35 格、59 項、17:59、舊索引的程式重現原檔）都與我的結果相同，沒有寫查核結果。

### (f) 沒有再算任何 test 指標

- server 上所有 `eval_log.txt`（`audit_tmp` 我的目錄除外）：17:12 之後只有 `gf_learning_selftest/` 之下的合成資料子目錄（17:56–17:59，修正者的自我測試）。`gf_learning_v1` 的 `eval_log.txt` 仍是兩行，沒有 `superseded_<時間>/` 資料夾，閘門狀態不變（`evaluated_modes` = 兩次 formal，之後的 formal 需要 `--rerun-reason`，我在 scratch 複本上確認會被拒絕）。
- 17:12 之後有改動的 `audit_tmp` 目錄：`gflformal`（17:12，正式評估本身）、`gfldocs`、`gflexamres`、`gflreport`、`gfltables`（修正者）與我的。`gfltables` 的五個檔：修正後與舊索引的程式複本、`selftest.log`（合成資料）、`dry.py` 與 `mut_syn.py`。我讀了後兩支：只呼叫 `tables_inputs()`、`tables_zh()`、`delta_cells_check()`，讀的是評估已寫出的 csv 與 json，不讀分數或 fit 檔，不計算指標。
- run 目錄 `gf_learning_v1/` 沒有任何檔案晚於 17:02。

### (g) 既有檔案與隱私

- `git diff 6e9746a HEAD`：`audit/results/` 空；`complementarity/results/` 只有 `gf_learning_v1/` 之下的檔案；`6e9746a` 已存在於 `complementarity/src`、`scripts`、`tools` 與 `env.sh` 的檔案沒有一個被修改；`docs/report/main.tex`、`docs/poster/poster.tex`、`docs/report.pdf`、`docs/poster.pdf`、`docs/研究報告整理.md` 沒有改。server 上 `rq3/` 與 `gf25_v1/` 沒有晚於 12-21 的檔案。
- 隱私：`01ab69f` 之後改到的 17 個檔案（含修正的 4 個 commit）、兩個大檔解壓後的內容（246,001 行與 900,001 行），以及 commit 訊息，對 server 名稱、儲存主機、鏡像路徑與它的各段、本機使用者與主機名、家目錄、`/home/`、`/Users/`、`/mnt/`、e-mail、IPv4、GPU UUID 掃描：0 筆。唯一的「/home/」在 `gf_learning_eval.py` 的隱私掃描程式本身（`_private_hits` 與既有的 `privacy_scan`），不是外洩。

### 發現

**次要**

- **m4　`docs/experiments/README.md` 第 471 行仍寫「`tables_zh.md` 表 3、表 4 有 4 列寫錯，印成置換第 0 組的值」**，沒有說已更正。這句現在與檔案不符（讀者會以為表還是錯的）。不影響任何數字；它指向 `contrasts.csv` 是對的。修正者也列為待辦（不是它的檔案）。

**小意見**

- n4　結果資料夾 README 第 3 節最後一點說評估之後「每一次（不論模式）都要 `--rerun-reason`」；`--tables-only` 是例外（不算評估，要 `--reason`，而且 `superseded_tables/` 已存在時拒絕）。第 2 節的指令清單停在第 11 步，`--tables-only` 的指令只在開頭的更正一節。
- n5　`superseded_tables/` 與 `tables_fix.json` 不在 `OUTPUT_FILES`：若日後以 `--rerun-reason` 再評估，它們不會移進 `superseded_<時間>/`，`privacy_scan()` 也不掃 `tables_fix.json`（`tables_only()` 自己檢查新表與原因；我掃過 `tables_fix.json`，0 筆）。計畫不再評估，所以只記錄。
- n6　`fetch_gf_learning.sh`（本回合查核過的工具）在 `10dda23` 加了最後三步（`split`、`verify`、刪除本機的兩個整檔），註解改為「server 上不刪任何東西」。我讀過：不碰 server、不影響任何數字，與計畫第 13 節 17:48 的決定二一致；但這支工具的改動沒有另外的查核紀錄。
- n7　修正者重跑自我測試時覆寫了 server 的 `eval_selftest.json`（56 項 → 59 項的紀錄）。只有正式評估的閘門讀這個檔，正式評估不再執行，所以沒有影響；我自己的自我測試寫在 scratch，沒有再覆寫。

### 八項判讀比較（我從 `contrasts.csv`、`perm_replicates.csv` 重新推導負對照與讀法；×100，四捨五入一次）

| 代號 | 差值 [95% 區間] | 負對照（第 0 組） | 五組中不符合 | 讀法 |
|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, +0.6] | 成立 | 3（第 1、2、4 組），對照不穩定 | 無法區分 |
| A-D100 | −2.8 [−6.8, +1.0] | 成立 | 3（1、2、4），對照不穩定 | 無法區分 |
| A-DD（A 主要讀法） | +0.4 [−0.4, +1.3] | 成立 | 3（1、2、4），對照不穩定 | 無法區分 |
| A-OWN7 | 0.0 [0.0, 0.0] | 成立 | 2（1、4），對照不穩定 | 無法區分 |
| A-OWN4 | −0.4 [−1.3, +0.4] | 成立 | 3（1、2、4），對照不穩定 | 無法區分 |
| B-D25 | −2.9 [−7.5, +1.7] | 成立 | 0 | 無法區分 |
| B-D100 | −2.8 [−6.8, +1.0] | 成立 | 3（1、2、4），對照不穩定 | 無法區分 |
| B-DD（B 主要讀法） | 0.0 [−4.8, +4.9] | 成立 | 3（1、2、4），對照不穩定 | 無法區分 |

- 與第 1 輪的重算、`contrasts.csv`、`checks.json` 相同。A-DD 與 B-DD 要和兩組各自的變化並列（A-OWN7、A-OWN4；B-OWN7 7.2 [3.4, 10.9]、B-OWN4 7.2 [3.6, 10.9]，描述）。
- 給協調者：m4 只需在 `docs/experiments/README.md` 第 471 行改一句；本輪沒有需要重算或重跑的項目。
