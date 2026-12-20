# 查核：V4 診斷 B 置換 replicate 執行程式（啟動 r ≥ 1 之前）

- 查核者：permreview（獨立查核，未參與製作）。
- 寫定時間：2026-12-20 16:05（台北時間）。
- **事後（post hoc）的探索性工作。** 這些診斷是在看過 V4 結果之後才提出的。原 V4 的判定不變：G(Hybrid)、I、Δ7 仍「暫不判定」。
- 範圍：[`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 4.1–4.3、4.6 節。查核對象：
  - [`v4_diag_perm_run.py`](../../../complementarity/scripts/v4_diag_perm_run.py)
  - [`v4_diag_perm_driver.sh`](../../../complementarity/tools/v4_diag_perm_driver.sh)
  - 兩支都在 commit `22fc709`，之後沒有再改。
  - `permutations/` 的三個結果檔，以及 [`permutations.md`](../12_v4_diagnostics/permutations.md)（commit `ed335a1`）。
- 本查核沒有算任何 replicate 的 test 數字，也沒有用 GPU。所有數值檢查都在 server B 上以 CPU 執行（`CUDA_VISIBLE_DEVICES=""`）。暫存檔放在 `$COMP_WORK/audit_tmp/permreview/`，不 commit。

## 判定：通過（0 個 major）

依目前的程式，可以直接啟動 r ≥ 1 的 replicate。下面的 minor 不影響任何數字。建議在啟動前或執行中處理。

## 1. 既有檔案沒有被改

- `git diff a829862 --name-status` 只有 `A`（新增），沒有任何 `M` 或 `D`。
- `complementarity/src/comp/*.py`、`complementarity/scripts/*.py`、`complementarity/tools/*` 中原有的檔案都沒有變動。`audit/results/` 中 `diagnostics/` 以外的檔案也沒有變動。
- `git diff 22fc709 HEAD` 對兩支新程式沒有差異。r = 0 是用這個版本跑的。server 上的 run.json 記錄 commit `22fc709`，launches 只有 1 次。mirror 目前在 `ed335a1`。

## 2. 逐行對照程式（runner 與原程式、計畫）

| 項目 | 結果 |
|---|---|
| r ≥ 1 的標籤 | `perm_labels` 與 `v4_train.fit_labels_v4` 的 perm 分支逐行相同：先 `RD.fit_labels`，再 train、validation 依序處理，任務 0..9，`np.sort(part[task == t])`，`y[idx] = y_true[rng.permutation(idx)]`。只把 rng 換成 `default_rng([20261224, r, fold, seed])`。r = 0 直接呼叫原函式。 |
| 四個條件共用標籤 | `RepCtx.labels` 的快取鍵是 (perm, fold, seed)，與 arm、group、設定無關。同一 worker 內四個條件與四格設定拿到同一個陣列。各 worker 獨立重建，但結果是決定性的。 |
| 配對池與排程 | `RepCtx` 只覆寫 `labels`。`Ctx.pool` 與 `Ctx.schedule` 繼承原程式，呼叫的是 `self.labels`，所以由 replicate 的標籤建出。`PairSchedule(pool, fold, seed, n_steps, arm)` 的抽樣種子仍是 `[20261222, fold, seed, epoch]`。 |
| 初始化與 batch 順序 | 用 `fit_v4` 原函式：`RT.seed_int(seed, fold, c)`，`torch.manual_seed` 與 Generator 都與 E1 相同。 |
| 設定、epoch、early stopping | `RT.grid_configs()` 與 `RT.probe_configs("lstm")`（四格），`--max-epochs` 預設是 `RT.MAX_EPOCHS`（100）。patience、batch 用 `fit_v4` 的預設值。λ 取自 `V4.ARM_LAMBDA`，c = 25。run.json 固定這些設定，續跑時設定不同就停止。 |
| 選模的輸入 | early stopping 與最佳 epoch 只看 `RT.eval_loss(sp.val, y)`，用的是置換後的 validation 標籤。meta 的 `val_loss` 與 E1 的定義相同。 |
| 不用 test | `fit_v4` 檢查 test 標籤是 NaN，並對 train、validation、配對池、validation 配對做 `assert_fit_indices`。test 列只在訓練後的 `score_lstm` 中被計分並寫進 `percall`，這和 E1 相同。runner 沒有任何讀取 `percall` 後算配對或 AUROC 的程式。 |
| 裝置 | 4 個 worker，`setup_torch(1)`，`threadpool_limits(1)`，與 E1 相同。`pick_device` 在沒有設定 `CUDA_VISIBLE_DEVICES` 時會停止。 |
| 與 E1 的差別 | 不存 `.pt`。meta 多了 `replicate`、`label_rng_seed`、`written_at`、`cuda_visible_devices`。模型 id 與 E1 相同。 |

driver（`v4_diag_perm_driver.sh`）：

- 依序處理：`for r in $(seq FIRST LAST)`。每個 replicate 用前景的 `train --rep r --workers 4` 跑完（parent 等所有 worker 結束），再以 `status` 確認 240 個 npz 都存在，然後才進入下一個。若沒有完成，就停止整個迴圈，不跳到下一個。
- 期限：`TZ=Asia/Taipei date -d "$DEADLINE"` 換算成 epoch。在每個 replicate **開始前**比較，過了期限就不開始新的 replicate。
- STOP：在每個 replicate 開始前檢查 `$ROOT/STOP` 與 `$COMP_WORK/STOP`。執行中的 worker 也會在每個模型之間檢查（runner 另外會看 replicate 資料夾內的 STOP）。
- 不做評估：driver 只呼叫 `status` 與 `train`。`status` 只計算檔案數。
- 結束時寫 `DONE`，內容是已完成的清單、原因、log 與 commit。沒有設定 `CUDA_VISIBLE_DEVICES` 就不會啟動。

## 3. 自己寫程式重算

### 3.1 標籤

我自己寫了任務內置換的程式，只沿用資料的讀取、切分與真實標籤（`RD.load_dataset`、`make_split`、`fit_labels`），也自己寫了 sha 的算法。

- **r = 0（15 個 fold × seed）**：用 `[20261220, f, s]` 算出的 sha，等於 E1 存檔 meta 中 16 個模型共同的 `y_fit_sha`（每個 (f, s) 都只有一個值），也等於 `label_checks.json` 的 `r00-s*`。15 / 15 相同。這表示我的實作與 E1 的做法一致。
- **r ≥ 1，隨機抽出的五組**（抽樣種子 20261220）：(39, 0, 2)、(7, 2, 1)、(36, 2, 0)、(37, 2, 2)、(1, 4, 0)。用 `[20261224, r, f, s]` 算出的 sha 與 `label_checks.json` 對應的值 5 / 5 相同。這五組的 test 標籤都是 NaN，各部分各任務的失敗數不變，與真實標籤不同的筆數是 824–852，sha 也與同一 (f, s) 的 r = 0 不同。
- **runner 的 `RepCtx`**（r = 7, f2, s1 與 r = 1, f4, s0，只建物件、不訓練）：
  - `labels` 與我算的 sha 相同，重複呼叫回傳的是同一個物件。
  - train 與 validation 的配對池，和我自己依 in_E、`n_calls ≥ 25`、同場景、兩端都有的條件建出的池完全相同。train 的配對數分別是 995 與 917，都在 CSV 列出的 r ≥ 1 最小、最大值之間。
  - hybrid 排程的 `sha1(100)` 等於用同一池重建的 `PairSchedule`，與 r = 0 的不同，排程用的池就是 replicate 的池。bce0 沒有排程。

### 3.2 r = 0 的模型與 E1 存檔逐位元比較（隨機 24 個）

- 從 `r00/models` 的 240 個檔中隨機抽 24 個（`random.Random(1224)`），兩種 arm、M4、M7、五折、三個 seed 都有抽到。
- 與 `$COMP_WORK/v4/e1/models` 的同名檔比較：
  - `percall` 的原始位元組相同，`part`、`keys_sha` 相同。
  - meta 除了新增的四個欄位與兩個計時欄位（`train_time_s`、`score_time_s`），**所有共同欄位都相同**，包括 `history`、`val_rank_history`、`train_rank_history`、`best_epoch`、`epochs_run`、`val_loss`、`y_fit_sha`、`sched_sha1`、`init_sha1`、`seed_int`、配對池大小、`n_pairs_used` 等。E1 meta 中的欄位都有出現。
  - 結果 24 / 24 相同。
- 全部 240 個：每個 (fold, seed) 只有一個 `y_fit_sha`（15 組）。meta 的 `cuda_visible_devices` 都是 `1`，GPU 型號都是 RTX 3090。
- `r0_check.json` 的 240 / 240 與最大差 0.0，和以上抽查一致。

### 3.3 文件中的數字

- `permutations.md` 第 4.2 節的排除表（10 列），與 `label_checks.json` 的 `excluded_by_real_episode_filters` 逐格相同。
- 配對池組成：我從 CSV 重算 15 個 fold × seed 的平均。
  - r = 0 train：903.2 / 485.9 / 417.3 / 987.7。
  - r ≥ 1 train：898.7 / 484.5 / 414.2 / 979.2。
  - val：227.0 / 127.9 / 99.1 / 256.4，以及 231.5 / 131.8 / 99.7 / 257.1。
  - 四類配對：113.1 / 433.7 / 326.2 / 114.7。
  - 以上全部相同。
- 比例：
  - 31%（603.2 / 1,920）、34%（161.6 / 480）。
  - 池中真實失敗的比例 54%、56%。
  - 真實成功的 L 平均 23.2–23.6。
  - L < 25 的比例 48.7–53.6%（文件寫「約 49–54%」）。
  - 以上都相符。
- 50 × T = 22,386 秒，約 6.2 小時，不超過 8 小時。依第 4.2 節的表，N = 50。N 還沒寫進計畫第 8 節。依第 4.2 節，N 必須在評估任何 r ≥ 1 之前寫入，由協調者負責。
- 文件沒有在暫不判定的量上加讀法或效果動詞，也寫明了是事後分析。

### 3.4 隱私

我用 `hosts.env` 中的主機名稱、NAS 主機、NAS 路徑，加上使用者名稱、`/home/`、`/mnt/`、`@`、GPU UUID、PCI 等字樣，掃過六個檔案與兩個 commit 的訊息。只在 driver 中出現 bash 的 `${#arr[@]}`，以及 commit 結尾的標準 co-author 行。沒有私人識別資訊。

## 4. Minor（不影響數字；建議處理）

1. **期限只在 replicate 之間檢查。**
   - 08:00 前開始的 replicate 會跑到結束，約多 7–8 分鐘。這個 replicate 會被 `DONE` 列為完成。
   - 計畫第 4.3 節寫「屆時……用已完整完成的 r = 1..k」，沒有說明「期限前開始、期限後才完成」的 replicate 算不算。
   - 建議在評估前把 k 的定義寫進第 8 節。例如：只算所有模型的 `written_at` 都早於期限的 replicate；或者明寫允許超出期限，把該 replicate 也算進去。這兩種寫法都不依結果的方向。
2. **GPU 的指定沒有程式保護。**
   - driver 只要求設定了 `CUDA_VISIBLE_DEVICES`，不會拒絕 server B 的 index 0。
   - `env.sh` 也沒有設定 `CUDA_DEVICE_ORDER=PCI_BUS_ID`，CUDA 的編號與 nvidia-smi 的編號是否一致，要靠執行中的人工確認。r = 0 執行時，製作者已用 nvidia-smi 確認在 index 1，meta 也記錄 `cuda_visible_devices = 1`。
   - 建議啟動 r ≥ 1 時，以 `export CUDA_VISIBLE_DEVICES=1` 啟動，並在第一個 replicate 開始後用 nvidia-smi 確認 4 個 worker 都在 index 1，把結果記進執行紀錄。或者在 driver 外先設定 `CUDA_DEVICE_ORDER=PCI_BUS_ID`。

## 5. Nit

1. driver 的 log 寫在 `$COMP_WORK/logs/`，這是專案共用的 log 位置，不在任務規定的診斷暫存資料夾內。內容只有時間與進度，不影響結果。
2. 第 4.6 節的「同一 (r, f, s) 的四個條件 `y_fit_sha` 相同」：r ≥ 1 目前只由程式結構保證。訓練結束後應從各 replicate 的 meta 實際核對，並寫進 `checks.md`。r = 0 已在本查核中核對過。
3. T 是在 server B 有其他工作（CPU 負載約 18）時量的，之後的 replicate 所需時間可能不同。製作者已註明這一點。

## 6. 結論

- r ≥ 1 的標籤、配對池、排程、種子、設定與選模輸入，都依計畫第 4.1 節的方式由程式產生。
- r = 0 與 E1 逐位元相同，抽查 24 個都與 E1 相同。
- driver 依序執行，遵守期限與 STOP，不評估 test。
- 沒有改動任何既有檔案。
- **判定：通過，可以啟動。**
