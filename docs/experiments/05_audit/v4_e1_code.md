# 獨立查核：V4 實驗一（E1）的程式與流程（examiner e1code）

**地位：探索性（exploratory）。** 這份查核針對 V4 E1 的程式與執行流程，規格是 `docs/plan/PLAN_1223_V4.md` 第 2、3.1–3.6、5–8 節。查核寫於 2026-12-19 15:41（台北時間），對象是 commit `9da0522` 的程式與 server 上的模型檔、log。E1 的數字與讀法不因這份查核而改變。

## 結論

**通過，沒有 blocker 或 major 問題；有 3 個 minor。**

- 逐行對照規格與 `rq3_train.fit_lstm`：訓練、抽樣、重配、標籤、選模與評估都照規格實作（第 1 節），我沒有找到會改變任何結果的差異。
- 我用自己的程式（不呼叫 `comp.v4_train` 推導任何東西）重算了 4 組 (標籤, fold, seed) 的抽樣清單，以及 Hybrid、SS-c、ST-c 各自 100 個 epoch 的 sha1。9 個 sha1 都與 `fits.csv` 的 `sched_sha1` 相同；8 個 epoch 的 480 筆配對逐對相同。4 組置換與 Bernoulli 標籤的 `y_fit_sha` 也都相同。重配的性質逐項以數值確認（第 2 節）。
- 在 server B 以 CPU 重跑 `v4_tests.py`：10 項全部通過，`unit_tests.json` 的內容與執行者的檔案完全相同。重跑 C1 (i) 也通過，結果與 `c1_cpu.json` 完全相同。我做了 9 種突變，有 7 種至少被一項測試抓到；抓不到的 2 種見 minor 1（第 3 節）。
- 在 server B 的 RTX 3090 上，我依紀錄的設定重訓了兩組既有的模型（Hybrid M7、ST-c M4，fold 2、seed 1，各四格設定，共 8 個）。8 個模型的逐次分數（3,000 × 25）與存檔逐位元相同，meta 的 15 個欄位也全部相同（第 4 節）。
- 流程方面：BCE 欄的決定在 14:49:44 commit，第一個 Hybrid 模型檔在 14:50:17 寫出。訓練程式 `v4_train.py` 從第一次訓練到評估都沒有改過。評估只產生了一次結果（第 5 節）。

## 0. 我做了什麼、在哪裡

全部在 server B 執行。CPU 步驟都設 `CUDA_VISIBLE_DEVICES=""`；GPU 步驟用 RTX 3090、`CUDA_VISIBLE_DEVICES=1`，並以 `nvidia-smi` 確認程序在那張卡上（約 1.5 GB）。查核程式與輸出不進版控，放在 `$COMP_WORK/audit_tmp/v4_e1_code/`（24 MB）。log 在 `$COMP_WORK/logs/v4_e1_code_*.log`。

| 檔案 | 內容 |
|---|---|
| `aud_rederive.py` → `rederive.json` | 自己寫的配對池、抽樣、重配、置換與 Bernoulli 標籤；與 `fits.csv` 的 sha1 比對，並與訓練程式逐對比對 |
| `c2/unit_tests.json`、`c1/c1_cpu.json` | 重跑 `v4_tests.py` 與 `v4_tests.py --c1`（輸出到 scratch） |
| `aud_mutate.py` → `mutate.json` | 9 種突變（只在本程序內替換函式，不改 repo 的檔案） |
| `gpu/models/`、`gpu_compare.json` | RTX 3090 上的 8 個重訓模型，以及與存檔的比對 |

派 GPU 之前跑過兩次 `gpu_status.sh`（15:31、15:33）。兩次的 PICK 都是 server B 的第二張 RTX 3090（狀態 ok，0 MiB 使用中）；server B 的第一張 RTX 3090 標為 EXCLUDED，沒有使用。

## 1. 逐行對照（v4_train.py、v4_run.py、v4_eval.py、v4_tests.py）

| 項目 | 判定 | 依據 |
|---|---|---|
| BCE batch 的順序與產生器 | 照規格 | `fit_v4` 第 321、328 行：`torch.Generator().manual_seed(seed_int)`，每個 epoch `randperm`，與 `fit_lstm` 第 147、153 行相同 |
| λ = 0 的路徑 | 照規格 | `use_rank = lam > 0`（第 301 行）。λ = 0 時不呼叫 schedule，沒有配對的 forward，也不抽亂數。另外加的只有 `state_sha1`（不抽亂數）與 eval 模式下的 validation Ranking Loss（不抽亂數）。C1 (i)、C1 (ii) 都是逐位元相同 |
| 每個 step 的順序 | 照規格 | BCE forward（第 339 行）→ 配對 forward（第 350 行）→ `loss + lam * r` → `zero_grad` → 一次 `backward` → 一次 `opt.step()` |
| 抽樣清單 | 照規格 | `draw_epoch`：`default_rng([20261222, fold, seed, epoch])`；`cells` 由 `np.unique` 產生，依 `cell_id` 由小到大；F、S 依列號排序；先抽 `a`（size 480），再以陣列上界抽 `j`；組合是 (F[j // n_S], S[j % n_S])；第 s 個 step 用第 16s 到 16s + 15 筆（第 342–343 行）；epoch 由 0 起算。抽樣與組別、設定無關（schedule 的引數沒有組別與設定） |
| 配對 forward 的順序與模式 | 照規格 | `[f_1..f_k, s_1..s_k]`（第 348 行），在 `model.train()` 之下 |
| 對 masked logit 取最大值 | 照規格 | `masked_fill(mask <= 0, -inf).max` |
| Ranking 項與 λ | 照規格 | `softplus(s_succ − s_fail).mean()`；λ = 0.5（`ARM_LAMBDA`） |
| Early stopping 與選模 | 照規格 | 只看 validation BCE（第 367–373 行）。eval 的 `select` 依 (val_loss, cfg 名稱) 排序，與 `select_config` 相同。我用 `fits.csv` 重做 227 次選擇，0 次不同 |
| validation Ranking Loss | 照規格 | 池中全部配對等權，eval 模式，float64 平均；池空時為 NaN；不參與任何決定 |
| 測試分數 | 照規格 | `RT.score_lstm` 的 sigmoid，評估時取 call 0..24 的 running max（`RT.running_max_at`） |
| `setup_torch(1)` | 照規格 | worker 呼叫 `RT.setup_torch(a.threads)`，預設 1；`run.json` 固定設定 |
| 防外洩 | 照規格 | test 標籤是 NaN（第 300 行 assert）；配對池、validation 配對都經過 `assert_fit_indices`，並檢查只來自該部分 |
| 標籤做法 | 照規格 | perm：先 train 後 validation，任務 0..9，`idx` 排序，seed `[20261220, fold, seed]`。bern：`fit` 排序，p[部分, 任務] 在各部分分別計算，seed `[20261221, fold, seed]` |
| 新標籤下的池 | 照規格 | `Ctx.pool` 用該 scheme 的標籤建池；`fits.csv` 的 `pool_train_scenes` 隨標籤改變；沒有空的池（`rank_empty` 全部是 False） |
| 重配 | 照規格 | `lexsort((pos, cell))` 依（`cell_id`，位置）排序；b 取最大筆數，同數時取 `cell_id` 最小者；2b ≤ m 時位移 b；否則丟掉最大場景在排序中最後的 2b − m 筆，其餘位移 m − b。SS-c 與 ST-c 用同一個 `keep` |
| 評估 | 照規格 | 配對值是 `compare_scores(f, s, 1e-6)`，先在各 seed 分別計算，再平均 3 個 seed，最後平均 815 對；所有差值都是逐對相減後，再用同一組 `init` 權重（`bootstrap_distribution`）重抽；條件 (a)–(d) 與「暫不判定」依第 3.5 節，Bernoulli 診斷的條件與規格一字不差 |

`fits.csv` 的內部一致性（908 列）：每個 Hybrid、SS-c、ST-c 的訓練都滿足 `n_draws_run = epochs_run × 480` 與 `n_pairs_used = n_draws_run − n_dropped_run`；Hybrid 的 `n_dropped_run` 都是 0；λ = 0 的訓練沒有任何抽樣；75 個 (arm, 標籤, fold, seed) 各只有一個 `sched_sha1`；35 個 (標籤, fold, seed) 各只有一個 `y_fit_sha`；908 次都是 RTX 3090。

## 2. 自己的重算

| 對象 | 結果 |
|---|---|
| `sched_sha1`，100 個 epoch：Hybrid、SS-c、ST-c × (true, fold 0, seed 0) 與 (true, fold 3, seed 2)；Hybrid × (perm, fold 1, seed 1) 與 (bern, fold 4, seed 0) | 9/9 與 `fits.csv` 相同 |
| 上述 4 組的 epoch 0、1，逐對比對 480 筆 | 8/8 個 epoch 的 (f, s) 與訓練程式相同，重配與丟棄標記也相同 |
| `y_fit_sha`：perm (f0, s0)、(f2, s1)；bern (f0, s0)、(f4, s2) | 4/4 相同。perm 標籤中，各部分各任務的失敗數不變（改動的標籤分別是 834 與 822 筆）；test 都是 NaN |
| 重配的性質（8 個 epoch） | 留下的配對全部同任務、不同場景；成功端的出現次數不變；失敗端沒有改動；丟棄的集合正好是「最大場景在排序中最後的 2b − m 筆」；丟棄之後，最大場景的筆數都不超過留下筆數的一半，所以位移量足以讓兩端落在不同場景。例：fold 0、seed 0、epoch 0 的任務 0 是 m = 17、b = 10，丟 3 筆、位移 7；任務 9 只有一個場景，5 筆全部丟棄 |
| `n_dropped_run`：SS-c 與 ST-c 的 M4，fold 0 與 4，seed 0，四格設定，共 16 個 | 依各自實際跑過的 epoch 數自己計數，16/16 相同 |

位移的證明：排序後每個場景是連續的一段，長度 L ≤ b。第 k 筆加 b 之後一定超出自己那一段；要繞回同一段，必須 k ≥ 段首 + m − b，但 k < 段首 + L ≤ 段首 + b ≤ 段首 + m − b（因為 2b ≤ m）。所以不會繞回。丟棄之後的情形相同（留下 2(m − b) 筆，最大場景剩 m − b 筆，位移 m − b）。

## 3. 單元測試（C2）與 C1 (i) 的重跑

- 重跑 `v4_tests.py`：10 項全部通過，用時 61.8 秒。`tests` 的內容與執行者的 `unit_tests.json` 完全相同，包括 864,000 筆配對、卡方 p = 0.0679、各場景被抽中 432–541 次、重配丟棄比例 0.01362。
- 重跑 `v4_tests.py --c1`：通過，用時 178.4 秒。`groups` 的內容與執行者的 `c1_cpu.json` 完全相同（M4、M7 的逐次分數最大差 0，初始權重的 sha1 相同）。

突變測試（在同一個程序內替換 `comp.v4_train` 的一個函式，再跑相關的測試）：

| 突變 | 抓到嗎 |
|---|---|
| M1 RankNet 的符號相反 | 抓到（測試 2；測試 1 本來就抓不到，因為兩端相等時兩種符號都是 log 2） |
| M2 取最大值時不用 mask | 抓到（測試 3） |
| M3 成功端換成別的場景 | 抓到（測試 4） |
| M4 抽樣種子中 fold 與 seed 對調 | **沒抓到**（測試 4、5、6 都通過） |
| M5 重配位移 1 | 抓到（測試 7a、7b） |
| M6 丟棄最大場景的「最前」而不是「最後」2b − m 筆 | 只有合成的測試 7a 抓到；7b 沒抓到 |
| M7 train 與 validation 合併置換 | 抓到（測試 9） |
| M8 Bernoulli 的失敗率合併 train 與 validation 計算 | **沒抓到**（測試 9 通過） |
| M9 SS-c 不理會「無法重配」的標記 | 抓到（測試 8 的必須失敗輸入沒有失敗） |

M4 與 M8 沒有被單元測試抓到，但我在第 2 節的獨立重算確認實際的程式用的是規格的種子與各部分分別計算的失敗率，所以結果不受影響（見 minor 1）。

## 4. 在 RTX 3090 上重訓（決定性與來源）

server B 的 RTX 3090（`CUDA_VISIBLE_DEVICES=1`，1 個 worker），用 `v4_run.py train --root <scratch>` 與紀錄的設定重訓（15:33–15:35，共約 1 分 45 秒）：

| 模型 | 逐次分數（3,000 × 25） | meta 比對 |
|---|---|---|
| `hybrid-true-M7-c25-f2-s1`，四格設定 | 4/4 逐位元相同（最大差 0.0） | val_loss、best_epoch、epochs_run、history、兩種 ranking history、`y_fit_sha`、`sched_sha1`、`init_sha1`、`n_dropped_run`、`n_pairs_used`、GPU 型號、λ、lr、wd：全部相同 |
| `stc-true-M4-c25-f2-s1`，四格設定 | 4/4 逐位元相同（最大差 0.0） | 同上，全部相同（丟棄 84、175、154、186 筆，與存檔相同） |

原本的 run 是 4 個 worker 共用這張 GPU，我只用 1 個 worker，結果仍然逐位元相同。由此可知，同一張 RTX 3090 上的重訓不受並行數影響；這也支持 C1 (ii) 的結論。

## 5. 流程

台北時間 2026-12-19，依 server 上的檔案時間、log 與 git log：

| 時間 | 事件 |
|---|---|
| 14:42:16 | commit `117ad39`（`v4_train.py` 的最後一次修改） |
| 14:42:36 | `pair_pool.csv`、`c3.json` |
| 14:43:42 / 14:46:47 | C2 / C1 (i) |
| 14:47:42–14:48:06 | C1 (ii) 的 8 個 λ = 0 模型 |
| 14:49:05 | `4d45a55`（只改 `cmd_c1gpu` 的比較，與訓練無關） |
| 14:49:27 | `c1_gpu.json`（`bce_source` = stored） |
| 14:49:44 | `25d2bf1`：BCE 欄的決定與訓練順序寫進計畫第 8 節 |
| 14:50:17 | 第一個 Hybrid 模型檔（計時用的 fold 0、seed 0） |
| 14:53:09 | `72951f2`（只改評估時讀回 csv 的浮點解析） |
| 14:50:17–15:23:48 | 全部模型檔：Hybrid → SS-c / ST-c → 置換與 Bernoulli，與 14:49 寫定的順序一致 |
| 15:24:50 | `5e700ec`（評估略過不完整的組合） |
| 15:25:05–15:25:20 | 評估（`manifest.json` 記錄的 commit 是 `5e700ec`），所有結果檔都在這段時間寫出 |

- BCE 欄的決定（14:49:44）早於任何 Hybrid 模型與分數（14:50:17）。**確認。**
- 評估在全部訓練結束（15:23:48）之後才產生結果；模型目錄之後沒有新檔案（1,816 個檔案 = 908 × 2）。**確認。**
- `v4_train.py` 在 `117ad39` 之後沒有修改；`v4_run.py` 只改了 C1 (ii) 的比較；`v4_eval.py` 改了兩處，都不涉及定義、門檻或規則。從第一次訓練到評估，**沒有定義被更動**。
- `exp1_ranking.md` 第 9 節與 `manifest.json` 列的偏離，都與我看到的程式相符。沒列出的項目見 minor 2、3。

## 6. 發現

### Minor 1：單元測試抓不到兩種會改變數字的錯誤（`complementarity/scripts/v4_tests.py`）

- 證據：突變 M4（抽樣種子中 fold 與 seed 對調）通過測試 4、5、6；突變 M8（Bernoulli 失敗率合併兩部分計算）通過測試 9；突變 M6（丟棄最前而非最後的筆數）只被合成的測試 7a 抓到。原因：測試 6（第 121 行）只檢查「重算相同」與「換輸入會不同」，沒有把抽樣與規格的字面算法比對；測試 9（第 192 行）只檢查 Bernoulli 標籤是 0/1、可重現，沒有檢查失敗率在各部分分別計算。
- 影響：這次的結果沒有受影響。第 2 節的獨立重算確認了實際使用的種子、組合順序與標籤（9 個 sha1、4 個 `y_fit_sha` 都相同）。但之後若有人修改這些函式，C2 不會報錯。
- 修正：在 `v4_tests.py` 加兩項測試。(i) 用一段照規格逐字寫的獨立程式重算 fold 0、seed 0、epoch 0 的 480 筆，與 `draw_epoch` 逐筆比對。(ii) 用照規格寫的獨立程式產生 (fold 0, seed 0) 的 Bernoulli 標籤，與 `fit_labels_v4(..., "bern", 0)` 逐筆比對。另外在測試 7b 加入「丟棄集合 = 最大場景在排序中最後的 2b − m 筆」的檢查（第 2 節的做法）。

### Minor 2：偏離紀錄在兩個檔案之間不一致（`docs/experiments/11_final_v4/exp1_ranking.md` 第 134、141 行；`complementarity/scripts/v4_eval.py` 第 64 行）

- 證據：`exp1_ranking.md` 第 9 節列了 8 項，並寫「也記在 `manifest.json` 的 `deviations`」。但 `manifest.json` 只有前 5 項（來自 `v4_eval.py` 的 `DEVIATIONS`），第 6–8 項不在其中。第 6 項說程式修了「兩處」，但訓練期間（14:53:09）還有第三處修改 `72951f2`（評估讀回 csv 時改用 round-trip 浮點解析），沒有列出。三處修改都不涉及定義，也都早於任何 test 數字。
- 修正：把第 6 項改成三處修改並列出 `72951f2`，並把第 6–8 項加進 `manifest.json`（或把「也記在 manifest.json」改成「第 1–5 項也記在 manifest.json」）。不需要重跑。

### Minor 3：「評估只跑了一次」需要補一句（`docs/experiments/11_final_v4/exp1_ranking.md` 第 141 行）

- 證據：`5e700ec` 的 commit 時間是 15:24:50，在訓練結束（15:23:51）之後 59 秒、正式評估開始（15:25:05）之前 15 秒，而且它修的是「遇到 C1 (ii) 的不完整組合就停止」。可見在這之前 `v4_eval.py` 已經在真實的模型目錄上被叫起過一次，並在 `oof_scores` 停下來。依修正前的程式，停下來之前只寫出 `fits.csv`、`histories.json.gz`、`selected.csv`（只有 validation 的量），不會計算或印出任何配對值或估計量。所以 test 數字確實只產生過一次，規則沒有被違反。另外，執行者的回報提到，訓練期間曾在另一個 scratch 目錄用隨機分數的合成模型檔試跑評估，但 `exp1_ranking.md` 沒有記錄這件事。
- 修正：在第 9 節第 6 項補一句：「正式評估之前，`v4_eval.py` 曾在真實模型目錄上被叫起一次，在選模之後、計算任何 test 分數的配對值之前就停止；修正後只跑一次，所有 test 數字都來自這一次。另外曾在 scratch 目錄以隨機分數的合成模型檔試跑評估程式，輸出已刪除。」不需要重跑。

沒有 blocker 或 major：沒有任何結果是錯的，也沒有違反規格而可能改變結果的情形。
