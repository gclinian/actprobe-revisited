# ReAP 的程式檢查（PLAN_1223_V4_DIAG 第 5.1 節）

- **地位：事後（post hoc）、探索性、只作描述。** 這份檢查在看過 V4 的結果（包括外洩檢查 `V4-E2-PERM-F0S0` 低於 50）之後才做。它不改變 E2 的任何數字或讀法，也不改變 V4 的判定（G(Hybrid)、I、Δ7 維持暫不判定）。
- 寫定時間：2026-12-20 15:55（台北時間）。
- 2026-12-20 19:30 更正（依查核 `docs/experiments/05_audit/v4d_reap.md` 的 M1、m2）：第 3 節原寫「目標為 1 的樣本全部是真成功 episode 的最後一次呼叫」，與程式不符。stage 2 的 318 個是 159 筆 episode 的最後一次與倒數第二次呼叫各 159 個，stage 1 另有 159 個（最後一次呼叫）。只改文字（摘要表第 3 列、第 3 節的「結束點」列與討論）；沒有任何數字改變，`facts.json` 沒有重跑。另把對平均值的「高於」改成「較大」（沒有區間的數值比較）。
- 讀過的程式：本 repo 的轉接程式（commit `a829862` 時已存在，沒有修改）`complementarity/scripts/v4_reap_common.py`、`v4_reap_perm.py`、`v4_reap_score.py`、`v4_reap_data.py`、`v4_reap_eval.py`、`complementarity/src/comp/v4_train.py`；server 上的官方程式 clone（ReAP commit `8cabd01`，只讀），下面以 `reap/...` 表示 `src/reap/...`。行號都是這些檔案目前的行號。
- 數字來源：`facts.json`、`aggregation_checks.json`（`complementarity/scripts/v4_diag_reap.py facts` 與 `aggregate`，commit `4adb2b9`，server 上只用 CPU）。這些數字是固定的 fold 0、seed 0 切分檔上的算術，或對已存分數檔的重算，沒有訓練或推論任何模型。
- 對照的定義：[`external_method.md`](../../../../../docs/experiments/11_final_v4/external_method.md) 第 8 節（以下簡稱「第 8 節」）。

## 摘要

| 項目 | 程式做的事 | 與第 8 節 | 會不會讓置換標籤的模型系統性偏離 50 |
|---|---|---|---|
| 1. 正類 | 各階段都以失敗為正類（風險越高越像失敗） | 一致 | 不會：方向錯誤會讓真實標籤模型也低於 50，但它是 70.6 |
| 2. 置換標籤的傳遞 | 置換標籤取代 stage 1 與 stage 2 的目標、類別權重、calibration 的成員與選模的 bTWA | 一致 | 本身不會；但見第 3 項 |
| 3. 仍來自真實 episode 的量 | episode 長度 `n_calls`、已存呼叫數 L、樣本數、結束點、bTWA 的時間與 calibration 的長度 | 一致（第 8.4 節已寫明長度不置換） | **可能**：目標為 1 的樣本全部落在 25 次呼叫內結束的真成功 episode 的結尾（stage 1：最後一次呼叫；stage 2：最後一次與倒數第二次呼叫）；沒有檢驗 |
| 4. 時間遮罩 | 前 25 次呼叫，每次呼叫一個樣本，資料準備、訓練、評分都一樣 | 一致 | 不會（815 對兩端都正好 25 次呼叫） |
| 5. 匯總 | episode 分數 = stage-2 sigmoid 在 call 0..24 的最大值 | 一致；已存分數逐位元重現 | 匯總只在評估端；換成 last、mean 的描述見 `aggregation.csv` |

## 1. 哪一類是正類

- 官方慣例 `result = 1` 是成功：轉接程式 `self.result = (1 - d.fail)`（`v4_reap_common.py` 第 124 行）。
- 訓練目標：`progress_label` 對成功回傳 0，對失敗回傳 `clip(k / max(n_calls − 1, 1), 0, 1)`（`reap/data/preprocessing.py` 第 21–22 行；轉接程式的同一函式在 `v4_reap_common.py` 第 144–146 行）。所以兩個 stage 的 logit 都是「失敗風險」。
- 損失：`balanced_bce` 以 `results == 1` 給成功的權重，否則給失敗的權重（`reap/models/objective.py` 第 9–10 行）。
- 分數：stage-2 的 `p_logit.sigmoid()`（`reap/evaluation/scoring.py` 第 37 行），越高越像失敗。
- 選模：`EpisodeScores.failure` 是 `result == 0`（`reap/evaluation/thresholds.py` 第 46–48 行），bTWA 的正類是失敗（第 247 行 `labels.append(int(det.failure))`，第 267、278 行）。Calibration 只收成功（第 89–95 行）。
- 評估：配對值是「失敗端分數 > 成功端 + 1e-6 計 1」（`v4_reap_eval.py` 第 223–224、297 行，`comp.pairs.compare_scores`）。
- **與第 8 節**：一致（第 8.4、8.6、8.8 節）。
- **會不會讓置換模型偏離 50**：不會。全部階段方向相同；若某處方向反了，真實標籤的模型也會低於 50，但同一組 170 對上它是 70.6（`V4-E2-TRUE-F0S0`）。

## 2. 置換後的標籤傳到哪些量

置換標籤的產生：`v4_reap_perm.permuted_result`（第 56–66 行）呼叫 `comp.v4_train.fit_labels_v4(d, sp, 'perm', 0)`（`v4_train.py` 第 61–66 行，`default_rng([20261220, fold, seed])`，train 與 validation 各自在任務內置換），再在 `PermCtx`（第 69–74 行）把 `ctx.result` 整個換掉；test 列保留真實結果但不被任何訓練程式讀取（轉接程式拒絕建立 test 資料集，`v4_reap_common.py` 第 340–341 行）。之後凡是讀 `ctx.result` 的地方都拿到置換標籤：

| 量 | 程式位置 | fold 0、seed 0 的數字（`facts.json`） |
|---|---|---|
| Stage 1 目標 `label` | `v4_reap_common.py` 第 241–245 行 → `reap/training/stages.py` 第 51 行 | 標為失敗的 588 筆中，254 筆是真失敗、334 筆是真成功 |
| Stage 2 目標 `future_label` | `v4_reap_common.py` 第 252、257 行 → `stages.py` 第 76 行 | 同上 |
| BCE 的類別權重（stage 1） | `CallDataset.training_lambdas`（第 261–272 行，逐次呼叫的 `ctx.result`）→ `AdapterDataModule.class_lambdas`、`audit`（第 347–360 行）→ `reap/training/trainer.py` 第 95 行 → `stages.py` 第 42 行 | 真實：λ_success 1.4722、λ_fail 3.1178（31,131 與 14,700 次呼叫）；置換：1.4561、3.1927（31,476 與 14,355 次呼叫）。重算與 server 上兩個 run 的 `class_lambdas.json` 完全相同。train 共 45,831 次呼叫，少於官方抽樣上限 50,000，所以全部使用 |
| BCE 的類別權重（stage 2） | `stages.py` 第 65 行：取 stage-1 checkpoint 存的 `lambdas` | 與 stage 1 相同（兩個 run 的 predictor `class_lambdas.json` 都與 detector 相同） |
| Calibration（門檻擬合，只收成功） | `reap_split`：calibration 場景中 `ctx.result == 1` 的 episode（`v4_reap_common.py` 第 169 行） | 真實：143 筆，全為真成功；置換：153 筆，其中 **48 筆是真失敗**。40 個 calibration 場景中，32 個有真成功、37 個有置換後的成功。兩個檔案都與由場景重算的結果相同 |
| 選模的 bTWA（selection half） | `score_table` 讀樣本的 `result`（`reap/training/validation.py` 第 17 行）→ `select_validation_btwa`（第 28、38 行）→ `trainer.py` 第 225、231–233 行 | 240 筆 episode（與真實標籤相同的列）；標為失敗 81 筆、真失敗 71 筆，80 筆的標籤改變（置換是在整個 validation 部分內做的，所以 selection half 的失敗數不必相同） |
| Validation 損失（只記錄，不選模） | `trainer.py` 第 224 行，置換後的目標 | — |

- **與第 8 節**：一致。第 8 節本身沒有寫置換的做法；PLAN_1223_V4 第 8 節 16:43 的寫定（與 `v4_reap_perm.py` 檔頭）說置換標籤取代程式讀取成敗的每一處，程式確實如此。
- **會不會讓置換模型偏離 50**：這一項本身不會。置換之後各部分各任務的失敗數不變（`labels_f0_s0.json` 有斷言），類別權重只小幅改變。Calibration 混入 48 筆真失敗、selection half 的標籤與真實不同，都只影響門檻與選中的步數，不直接決定分數的方向。

## 3. 置換時仍來自真實 episode 的量

| 量 | 程式位置 | 置換下的情形（fold 0 train，`facts.json` 的 `train_groups_perm`） |
|---|---|---|
| Episode 長度 `n_calls`（progress 目標的分母） | `v4_reap_common.py` 第 123、240–245、252、257 行 | 標為失敗的真失敗都是 50 次呼叫（目標 k / 49）；標為失敗的真成功 17–50 次（中位數 26） |
| 已存的呼叫數 L = min(n_calls, 25)（每筆 episode 的樣本數） | 第 122、221 行；類別權重的計數第 267 行 | 真失敗 L 都是 25；標為失敗的真成功中 129 筆 L < 25 |
| Stage 2 的樣本取捨 | 第 224 行：k = 24 而 episode 更長時不是訓練樣本 | 由真實長度決定 |
| 結束點（termination） | 第 252 行 `kf = min(k + 1, n_calls − 1)`；第 256 行最後一次呼叫的未來畫面是自己的畫面 | 標為失敗、在 25 次呼叫內結束的真成功有 159 筆；這些 episode 的 L = n_calls，stage 1 在最後一次呼叫的目標是 progress(n_calls − 1) = **1.0**（159 個樣本）。置換下 stage 2 有 **318 個目標為 1 的樣本，全部來自這 159 筆真成功 episode**：每筆的最後一次呼叫（k = n_calls − 1，kf = n_calls − 1）與倒數第二次呼叫（k = n_calls − 2，kf = n_calls − 1，輸入畫面是倒數第二次呼叫的畫面）各一個，318 = 2 × 159；k ≤ n_calls − 3 的樣本 kf ≤ n_calls − 2，目標小於 1；真失敗在 call 0..24 的目標最高 24 / 49 ≈ 0.49。真實標籤下沒有目標為 1 的樣本 |
| 平均目標（同第 10 節 P3） | 同上 | 標為失敗的真成功：stage 1 平均 0.440、stage 2 平均 0.470；標為失敗的真失敗：0.245、0.255 |
| BCE 權重的分布 | 類別權重 × 呼叫數 | 標為失敗的權重中，真成功占 0.279、真失敗占 0.221（佔全部權重的比例） |
| 選模的 bTWA 的時間 | `thresholds.py` 第 116、121–123 行（progress 對齊用 `len(scores)`）、第 245 行（偵測時間 = 第一次警報 / `len(scores)`） | `len(scores)` = 真實的 L：selection half 的真成功平均 L 23.4（169 筆中 88 筆 L < 25），真失敗都是 25 |
| Calibration 的長度 | `thresholds.py` 第 151–159 行（score horizon = L 的 10% 分位數取整） | 真實 21、置換 22 |
| 畫面與動作、動作正規化 | 第 134–137 行；`normalization.json` 由 train 列計算 | 與標籤無關 |
| Test 的評估 | `v4_reap_eval.py` 第 292、297 行 | 用真實成敗（設計如此） |

- **與第 8 節**：一致。第 8.4 節寫明 T = 真正的 `n_calls`；PLAN_1223_V4 第 8 節 16:43 的寫定也說長度不置換。
- **會不會讓置換模型偏離 50**：**可能，但沒有檢驗。** 置換之後，訓練資料中目標最高（= 1）的樣本全部是在 25 次呼叫內結束的真成功 episode 的結尾樣本：stage 1 是最後一次呼叫，stage 2 是最後一次與倒數第二次呼叫（倒數第二次呼叫的輸入畫面不是最後一個畫面，目標取自結束點）；真失敗的樣本目標最高只到約 0.49。若模型學到「看起來像 episode 結尾的樣本 → 高風險」，test 中成功端（跑到 25 次以上、可能接近完成）的分數就會較大，配對值小於 50。這是由程式推得的機制，**不是**結果的解釋：E2 第 10 節依寫定的統計量描述了「長度」這條路徑，P1、P2a 不成立；這裡指出的「結束畫面」路徑沒有寫定的檢驗，也沒有重訓（例如把長度一起置換，或拿掉結束點的目標）。另外列出一個描述（`percall_profile.csv`，fold 0 的 170 對）：置換標籤的模型在成功端的平均逐次分數，從 call 13 起每一次都比失敗端的大（call 11 也較大；call 24：0.352 對 0.294）；真實標籤的模型相反（0.167 對 0.322）。這只是沒有區間的數值比較，不是判讀。

## 4. 時間遮罩（前 25 次呼叫，每次呼叫一個樣本）

- 資料準備：畫面快取只存每筆 episode 的 call 0..L − 1（`v4_reap_data.py` 第 8–13 行的說明，第 47–49 行逐次寫入）；`Ctx` 斷言快取索引的 L 與 offset 與資料集相同（`v4_reap_common.py` 第 130 行）。資料集中 L 的最大值是 25，且 L = min(n_calls, 25) 對全部 3,000 筆成立（`facts.json`）。
- 訓練：`CallDataset` 對每筆 episode 的 k = 0..L − 1 各建一個樣本（第 219–227 行），每次呼叫一個樣本，沒有 env step 層級的樣本。
- 評分：每筆 test episode 斷言分數的呼叫正好是 0..L − 1，再取 `k < 25`（`v4_reap_score.py` 第 85–92 行；`v4_reap_perm.py` 第 202–210 行）。
- 815 對：失敗端與成功端都正好有 25 次已存的呼叫（815 / 815）；失敗端的 `n_calls` 都是 50，成功端 25–50（中位數 31）。
- **與第 8 節**：一致（第 8.2、8.8 節）。**會不會讓置換模型偏離 50**：遮罩本身不會；兩端的已存呼叫數相同。

## 5. Episode 分數的匯總

- `score_c25 = max(predictor_score[k < 25])`（`v4_reap_score.py` 第 89–92 行；`v4_reap_perm.py` 第 206–209 行），評估程式直接讀這一欄（`v4_reap_eval.py` 第 202、292 行）。因為只有 call 0..24，這就是 running max 在 call 24 的值。
- 重算（`aggregation_checks.json`）：由 server 上已存的逐次分數（16 個 `.npz`）取最大值，與已存的 9,600 個 episode 分數逐位元相同（最大差 0）；配對值與 `by_pair.csv.gz`、`perm/by_pair_f0.csv.gz` 完全相同；`V4-E2-REAP`、`-S0`、`-S1`、`-S2`、`-PERM-F0S0`、`-TRUE-F0S0` 的值與區間上下界和 `table_e2.csv` 的最大差是 0。16 個已存 episode 分數檔的 sha256 與 `manifest.json` 相同。
- ReAP 的訓練是逐次呼叫的 BCE，訓練中沒有用到 max；max 只出現在評估端。
- **與第 8 節**：一致（第 8.8 節）。**會不會讓置換模型偏離 50**：換成 last 或 mean 的描述見 `aggregation.csv`（第 5.2 節，只作描述）。

## 沒有做的事與限制

- 只有 fold 0、seed 0、一次置換；沒有重訓任何模型，所以第 3 項的機制只是由程式推得的可能，沒有檢驗。
- 這份檢查沒有發現與第 8 節不一致的實作。
- ReAP 沒有同架構的無影像對照，這裡的任何內容都不能拆出影像的貢獻。
