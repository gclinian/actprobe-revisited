# W5b：RQ3 影像組別、ΔVision、對照、Visual Swap 與成本

## 結論（引用第 2 點時必須整點引用，不可只取判讀而略去打亂標籤的偏移）

1. **主要比較 ΔVision（M7 − M6，LSTM，主時點 c = 13，三個 seed 平均）= −0.019，95% CI [−0.058, +0.019]，97.5% CI [−0.064, +0.025]**（Same-scene AUROC，0–1 尺度，1,190 對、188 個場景）。區間包含 0，上界 0.019 低於實務門檻 δ = 0.03。
2. **判讀與必須一起引用的偏移（這一點不可拆開引用）。**
   - 依預先約定第 7 節，結論是「**增益有限（小於 δ）**」。第 6 節的檢查：Reproduction、影像對齊、Negative Control（修訂後標準）、Positive Control 都通過；Robustness 的方向**不一致**（seed、Probe、任務、時點的正負號不同）。依更動紀錄 2，方向不一致時「分開呈現並限制推論」，所以這個結論**只適用於預先約定的 LSTM、主時點 c = 13**。
   - 若採較嚴格的讀法（方向不一致算檢查未通過），結論會是「暫不判定」。兩種讀法都不支持「持續影像有改善」。
   - **打亂標籤後 M7 − M6 = −0.018 [−0.053, +0.017]，和 ΔVision 的 −0.019 一樣大**。所以主要比較的點估計，可能只是 running max 分數一個與標籤無關的偏移。這是看到結果後的觀察，不改變判讀，但引用「增益小於 δ」時必須同時引用這一點。
   - 方向分開呈現：c = 25 的 LSTM 是 +0.033 [−0.011, +0.075]，單獨看屬於「證據不足」；Logistic Regression 是 +0.008（c = 13）與 −0.004（c = 25）；c = 13 的十個任務 4 正 6 負。
3. **Visual Swap 只在 c = 25 顯示 M7 用到當下影像。** 把 V₁:ₜ 換成同場景另一次重複試驗的影像後，c = 25 的 AUROC 變化 −0.118 [−0.163, −0.073]；c = 13 是 −0.021 [−0.053, +0.012]，區間包含 0，與 0 無法區分。「20 次 repeat 全部下降」用的是同一批模型與配對，不是獨立證據。在 c = 25 用到影像，也沒有讓 M7 勝過 M6 到可以下結論的程度（+0.033，區間包含 0）。
4. 成本：持續影像（M7）每次 Policy Call 多一次影像編碼，約 9.35 ms（RTX 3090），25 次呼叫共約 234 ms；M6 只在第 0 次呼叫編碼，25 次共約 14 ms；不用影像的 M4 約 4 ms。
5. 在 c = 13，沒有任何 M1–M7 設定在同場景內高於免訓練的 STAC-Single（0.607）。c = 25 時，Logistic Regression 的 M4–M7（0.757–0.764）點估計略高於 STAC-Single（0.755），差值的區間都包含 0（第 5.3 節）。
6. Positive Control 通過：影像特徵的線性 Probe 判斷「被追蹤物體被抬高 2 cm」，AUROC 0.995 [0.993, 0.996]，同任務、同呼叫序的分層內 0.964 [0.956, 0.970]。但非線性的 Proprioception Probe 在分層內也有 0.957，影像只多 +0.007 [0.002, 0.012]（探索性，見 [`../04_controls/positive_control.md`](../04_controls/positive_control.md)）。所以影像特徵確實讀得出物體狀態，但就這個性質而言，影像與 Proprioception 大致冗餘。

單位：AUROC 與所有差值一律以 **0–1 尺度**表示（0.03 = 3 個百分點）。區間若未特別註明，是 95% percentile bootstrap，在各任務內以場景為單位重抽（[init]，主要區間）；[task] 是以任務為單位重抽。學習式模型的數字是三個 training seed 的平均（`comp.pairs`，同分容許 1e-6）。除另有註明外，數字的來源檔都在 `complementarity/results/03_rq3_vision/`，下文以檔名標示；Positive Control 的數字（第 1 節第 6 點、第 9 節）來自 `complementarity/results/04_controls/probe_auroc.csv`、`probe_differences.csv`，每折訓練場景數來自 `complementarity/results/00_foundation_calib/counts.csv`。

## 1. 主要比較：ΔVision

來源：`delta_vision_main.csv`（`contrast = M7 - M6, probe = lstm, c = 13`，`role = PRIMARY`）。

| 項目 | 值 |
|---|---|
| AUROC(M7)，AUROC(M6) | 0.571，0.589 |
| ΔVision = M7 − M6 | **−0.019** |
| 95% [init] | **[−0.058, +0.019]** |
| 97.5% [init]（Holm 用） | [−0.064, +0.025] |
| 95% [task] | [−0.061, +0.016] |
| 97.5% [task] | [−0.065, +0.021] |
| 配對 / 場景 / 任務 | 1,190 / 188 / 10 |
| 各 seed：M7 第 s 個 seed − M6 三 seed 平均 | −0.020 / −0.028 / −0.009 |
| 各 seed：M7 第 s 個 seed − M6 第 s 個 seed（同一個初始化 seed） | −0.014 / −0.055 / +0.012 |

**判讀規則（預先約定第 7 節，原文）**：

> 對 ΔFusion 與 ΔVision 各自報 95% CI（以場景為單位的 bootstrap）。
> | 區間下界大於 0 | 支持該設定有改善 |
> | 區間包含 0，且上界不低於實務門檻 δ | 證據不足 |
> | 檢查全部通過，且區間上界低於 δ | 增益有限（小於 δ） |
> | 檢查未通過 | 該問題暫不判定 |
> 實務門檻 δ = 0.03 AUROC（3 個百分點）。

**機械套用**：

| 規則 | 條件 | 本結果 | 是否符合 |
|---|---|---|---|
| 支持改善 | 下界 > 0 | 下界 −0.058 | 否 |
| 證據不足 | 包含 0 且上界 ≥ 0.03 | 上界 0.019 | 否 |
| 增益有限 | 檢查全部通過且上界 < 0.03 | 上界 0.019 < 0.03；檢查見下表 | **是**（Robustness 依更動紀錄 2 處理） |
| 暫不判定 | 檢查未通過 | 見下表 | 否（較嚴格的讀法下為是，見下文） |

各項檢查（預先約定第 6 節）：

| 檢查 | 狀態 | 依據 |
|---|---|---|
| Reproduction | 通過 | W0，`docs/experiments/00_foundation/reproduction.md` |
| 影像對齊 | 通過 | W2a，`docs/experiments/01_rendering/pilot.md`、`full_render.md` |
| Positive Control | 通過：pooled 0.995 [0.993, 0.996] ≥ 0.80；分層 0.964 [0.956, 0.970]；影像已抽查。解讀已修正：非線性 Proprioception 分層 0.957，影像只多 +0.007 [0.002, 0.012]（探索性） | W6，`docs/experiments/04_controls/positive_control.md` |
| Negative Control（更動紀錄 1 修訂後） | 通過 | 第 3 節 |
| Robustness | **方向不一致**；依更動紀錄 2 分開呈現，推論只限 LSTM、c = 13 | 第 4 節 |

結論：上界低於 δ，檢查全部通過，所以結論是「**增益有限（小於 δ）**」。Robustness 一列的做法是「方向一致；不一致時分開呈現並限制推論」。依預先約定的更動紀錄 2（結果已知後記錄的讀法，不是新規則），各方向分開列在第 4 節，結論只適用於預先約定的 LSTM、主時點 c = 13。較嚴格的讀法把方向不一致視為「檢查未通過」，結論會是「暫不判定」。兩種讀法都不支持「持續影像有改善」。引用這個結論時，必須同時引用第 3 節的觀察：打亂標籤後 M7 − M6 = −0.018 [−0.053, +0.017]，與 ΔVision 一樣大。

97.5% 區間 [−0.064, +0.025] 的上界也低於 δ。沒有任何正面結果，所以不需要 Holm 校正的整體顯著性主張。

## 2. 輸入與訓練的確認

| 檢查 | 結果 | 來源 |
|---|---|---|
| 影像特徵檔 | (3000, 25, 3072) float16，3,000 筆全部建立，0 筆拒絕 | `vis_build.json` |
| 獨立重讀 | 與每筆 episode 的特徵檔逐值相同（0 筆不符）；補零正確；無 NaN；模型讀的 V₀（第 0 次呼叫的欄位）與特徵檔的第 0 次呼叫完全相同（0 筆不符）；每筆存的呼叫數 = min(n_calls, 25)（0 筆不符） | `vis_check.json` |
| 每筆的呼叫數 | 最少 15、最多 25；1,976 筆有 25 次；3,000 筆都至少有 13 次 | `vis_check.json` |
| M6、M7 架構 | 每次訓練啟動時都 assert：欄位與維度（A 350、P 8、V0 3072、Vt 3072）相同，參數量都是 954,241 | 訓練 log；`train_time_main.csv` 的 `n_params` |
| 訓練設定 | 與 M1、M2、M4 相同的格點（lr {1e-3, 3e-4} × wd {1e-4, 1e-2}）、三個 seed、最多 100 epoch、patience 10；LR 的 C ∈ {0.001, …, 10} | `rq3_train.py`、`rq3_models.py` |
| 數量 | M3、M5、M6、M7 × 2 個時點：480 個 LSTM、40 個 LR，全部完成 | `train_time_main.csv` |
| 自我測試（含本次修改） | 全部通過 | `selftest.json` |

訓練前先做了兩個程式修改，修改時還沒有任何影像組別的結果：

1. **Visual Swap 不換第 0 次呼叫**。預先約定換的是 V₁:ₜ。原本的程式把 Vt 欄位第 0 次呼叫的畫面也換掉（W5a 文件第 8 節，查核第 9 節第 6 點）。現在 LSTM 輸入與 LR 摘要都改成：第 0 次呼叫保留自己的畫面，第 1 到 c−1 次來自 donor。自我測試 `swap` 逐元素檢查：第 0 次是自己的、之後是 donor 的、A、P、V0 不變；M6 的分數在 swap 下逐位元不變。
2. **打亂標籤的配對**。打亂只取決於 (fold, training seed)，與組別無關，所以同一 (fold, seed) 的 M6 與 M7 用的是同一組打亂後的標籤。現在每個模型的 meta 都記錄標籤的指紋（`y_fit_sha`）。實際檢查（`negctl_pairing.csv`）：3 個 seed 的 15 組 (fold, seed) 與另外 10 個 seed 的 50 組，M6 與 M7 的標籤指紋全部相同，而不同 (fold, seed) 之間全部不同。

訓練行為（`run_facts.json`、`train_time_main.csv`）：影像組 LSTM 被選中的模型，最佳 epoch 的中位數是 1–2（M6、M7 為 1），所有影像組模型實際跑的 epoch 最多 19。也就是說，有影像輸入的 LSTM 在第 1、2 個 epoch 之後驗證損失就不再下降。M1、M2、M4 的中位數是 5–20。

## 3. Negative Control（預先約定第 6 節與更動紀錄 1）

做法：每個 fold 的訓練與驗證場景，其標籤在任務內打亂（亂數 `default_rng([20261217, fold, seed])`），M6 與 M7 用同一組打亂標籤；c = 13、五折、三個 seed，其餘設定與正式訓練完全相同；測試用真實標籤。另加 10 個打亂 seed（3–12）。

來源：`negctl_summary.csv`（由 `auroc_negctl_M6M7*.csv`、`contrasts_negctl_M6M7*.csv` 整理）、`aggdiag_negctl_M6M7*.csv`；同初始化 seed 相減的列來自 `delta_vision_negctl_M6M7.csv`、`delta_vision_negctl_M6M7_extra.csv`（`paired_seed*` 欄）。

「各 seed」欄的定義：AUROC 列是各 training seed 自己的 AUROC。差值列有兩種定義，分開列出：(a) **M7 第 s 個 seed − M6 三個（或十個）seed 的平均**（`contrasts_negctl_*.csv` 的 `seed*` 欄）；(b) **同初始化 seed 相減**，M7 第 s 個 seed − M6 第 s 個 seed，兩者用同一組打亂標籤（第 2 節）。兩種定義的 seed 平均相同，95% 區間也相同（都是同一組重抽樣本上的 seed 平均差）。

| 項目 | Same-scene AUROC 或差值 | 95% [init] | 97.5% [init] | 95% [task] | 各 seed |
|---|---|---|---|---|---|
| M7 打亂，seed 0–2 | 0.482 | [0.453, 0.512] | [0.449, 0.515] | [0.451, 0.508] | 0.490 / 0.463 / 0.493 |
| M6 打亂，seed 0–2 | 0.500 | [0.469, 0.530] | [0.465, 0.536] | [0.452, 0.559] | 0.506 / 0.482 / 0.513 |
| **M7 − M6 打亂，seed 0–2** | **−0.018** | **[−0.053, +0.017]** | [−0.057, +0.022] | [−0.084, +0.031] | (a) −0.010 / −0.038 / −0.007 |
| 同上，同初始化 seed 相減 | −0.018 | [−0.053, +0.017] | [−0.057, +0.022] | [−0.084, +0.031] | (b) −0.016 / −0.019 / −0.020（3 個都 < 0） |
| M7 打亂，seed 3–12（探索性加做） | 0.488 | [0.469, 0.507] | [0.467, 0.510] | [0.470, 0.503] | 0.455–0.527 |
| M6 打亂，seed 3–12 | 0.502 | [0.480, 0.524] | [0.477, 0.527] | [0.484, 0.520] | 0.472–0.532 |
| M7 − M6 打亂，seed 3–12 | −0.014 | [−0.035, +0.008] | [−0.038, +0.010] | [−0.031, +0.000] | (a) 10 個中 6 個 < 0 |
| 同上，同初始化 seed 相減 | −0.014 | [−0.035, +0.008] | [−0.038, +0.010] | [−0.031, +0.000] | (b) 10 個中 7 個 < 0（−0.066 到 +0.028） |

判定（seed 0–2 是預先指定的版本）：

| 標準 | M7 | M6 | 判定 |
|---|---|---|---|
| (i) 原訂：95% [init] 區間包含 0.5 | [0.453, 0.512] 包含 | [0.469, 0.530] 包含 | 通過 |
| (ii) 修訂：區間下界不高於 0.5 | 0.453 ≤ 0.5 | 0.469 ≤ 0.5 | 通過 |
| (iii) 修訂：打亂後 M7 − M6 的區間包含 0 | [−0.053, +0.017] 包含 | — | 通過 |
| 洩漏警訊：打亂後 M7 明顯高於 M6 或高於 0.5 | 沒有（點估計都 ≤ 0.5，差值為負） | — | 無警訊 |

10 個額外 seed 的結果，三項標準也都成立。

(iv) 逐次平均的診斷（更動紀錄 1 第 3 點規定在區間整個低於 0.5 時報告；這裡沒有發生，仍依任務要求列出，不影響判定）：

| 匯總方式 | M7 打亂 seed 0–2 | M6 打亂 seed 0–2 | M7 打亂 seed 3–12 | M6 打亂 seed 3–12 |
|---|---|---|---|---|
| running max（預先約定） | 0.482 [0.453, 0.512] | 0.500 [0.469, 0.530] | 0.488 [0.469, 0.507] | 0.502 [0.480, 0.524] |
| 逐次平均 | 0.490 [0.460, 0.522] | **0.550 [0.514, 0.585]** | 0.500 [0.478, 0.522] | 0.520 [0.495, 0.544] |

一個要註明的觀察：M6 打亂標籤、改用逐次平均時，3 個 seed 的區間 [0.514, 0.585] 整個高於 0.5。這不是預先約定的計分方式，也不在通過標準內。10 個額外 seed 的同一個數字是 0.520 [0.495, 0.544]，區間包含 0.5，沒有重現。M6 不讀 Vt，所以這也不是影像路徑的洩漏。一個可能的來源（未驗證）：部分任務在第 0 次呼叫時物體仍在移動，同一場景的重複試驗 V₀ 不完全相同（`vis_v0_spread_by_task.csv`；見第 9 節），隨機函數對 V₀ 的差異會產生每個 episode 固定的偏移。

**與主要比較的關係（描述性，看到結果後的觀察）**：打亂後的 M7 − M6（−0.018）與真實標籤的 ΔVision（−0.019）幾乎相同；同初始化 seed 相減時三個 seed 都是負的（−0.016 / −0.019 / −0.020）。所以在這個架構與 running max 計分下，即使標籤沒有任何資訊，M7 也傾向略低於 M6。這不改變第 1 節的判讀，但引用「增益小於 δ」時必須同時引用這一點，讀者也不應把 −0.019 解讀成「影像有害」。

## 4. Robustness：方向（預先約定第 6 節）

通過標準：「方向一致；不一致時分開呈現並限制推論」。來源：`delta_vision_main.csv`、`delta_vision_directions_main.csv`、`delta_vision_per_task_main.csv`。

| 面向 | M7 − M6 的正負 | 一致嗎 |
|---|---|---|
| 三個 seed（同初始化 seed 相減） | −0.014 / −0.055 / +0.012：2 負 1 正 | 否 |
| 三個 seed（各 seed − M6 平均） | −0.020 / −0.028 / −0.009：3 負 | 是 |
| 兩種 Probe（c = 13） | LSTM −0.019；LR +0.008 [−0.019, +0.037] | 否 |
| 十個任務（LSTM，c = 13） | 4 正 6 負（配對數 447 對 743） | 否 |
| 兩個時點（LSTM，次要） | c = 13 −0.019；c = 25 +0.033 | 否 |

方向不一致，因此依規則與更動紀錄 2 分開呈現（下表與第 5 節），並把結論限制在「主時點、預先約定的 LSTM」。不能推論為「影像在任何時點、任何 Probe 都沒有幫助」。較嚴格的讀法（方向不一致算檢查未通過，結論「暫不判定」）只在第 1 節提一次；兩種讀法都不支持改善。

各任務的 ΔVision（三個 seed 平均的配對比例差；各任務配對很少，只看方向，不附區間）：

| 任務 | c = 13 配對 / 場景 | LSTM M7 − M6 | 各 seed（同初始化 seed） | LR M7 − M6 | c = 25 配對 / 場景 | LSTM M7 − M6（c = 25） |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3 turn on stove + moka | 30 / 6 | +0.022 | −0.067 / +0.033 / +0.100 | +0.067 | 20 / 4 | +0.033 |
| KITCHEN_SCENE4 black bowl in drawer | 20 / 5 | −0.067 | −0.050 / −0.100 / −0.050 | −0.050 | 17 / 5 | +0.157 |
| KITCHEN_SCENE6 mug in microwave | 96 / 19 | −0.142 | −0.115 / −0.104 / −0.208 | +0.042 | 93 / 19 | +0.161 |
| KITCHEN_SCENE8 both moka pots | 142 / 29 | +0.005 | −0.011 / −0.113 / +0.137 | −0.042 | 142 / 29 | −0.033 |
| LIVING_ROOM_SCENE1 alphabet soup + cream cheese | 167 / 23 | −0.026 | −0.012 / −0.048 / −0.018 | +0.042 | 143 / 23 | +0.044 |
| LIVING_ROOM_SCENE2 alphabet soup + tomato sauce | 140 / 21 | −0.057 | −0.043 / −0.100 / −0.029 | +0.043 | 140 / 21 | −0.102 |
| LIVING_ROOM_SCENE2 cream cheese + butter | 87 / 12 | −0.056 | −0.034 / −0.103 / −0.029 | −0.011 | 71 / 11 | −0.028 |
| LIVING_ROOM_SCENE5 two mugs on plates | 245 / 34 | +0.054 | +0.029 / +0.037 / +0.096 | +0.053 | 100 / 19 | +0.150 |
| LIVING_ROOM_SCENE6 white mug + chocolate pudding | 233 / 33 | −0.035 | −0.013 / −0.073 / −0.019 | −0.060 | 83 / 19 | +0.104 |
| STUDY_SCENE1 book in caddy | 30 / 6 | +0.117 | +0.200 / +0.033 / +0.117 | 0.000 | 6 / 1 | −0.111 |

## 5. 次要比較（不套用主要判讀規則）

### 5.1 完整表：Same-scene AUROC

來源：`auroc_main.csv`。LSTM 為三個 seed 平均，± 為 seed 間標準差；LR 無隨機性，只跑一次。M1、M2、M4 的數字與 W5a 相同（同一批模型）。

| c | 組別 | LSTM | [init] | [task] | LR | [init] | [task] |
|---|---|---|---|---|---|---|---|
| 13 | M1（A） | 0.585 ± 0.008 | [0.546, 0.625] | [0.517, 0.662] | 0.567 | [0.518, 0.613] | [0.506, 0.634] |
| 13 | M2（P） | 0.568 ± 0.017 | [0.530, 0.605] | [0.496, 0.660] | 0.592 | [0.546, 0.638] | [0.537, 0.653] |
| 13 | M3（V₀ + V₁:ₜ） | 0.538 ± 0.005 | [0.506, 0.570] | [0.474, 0.619] | 0.592 | [0.548, 0.637] | [0.532, 0.646] |
| 13 | M4（A + P） | 0.588 ± 0.015 | [0.549, 0.626] | [0.526, 0.654] | 0.581 | [0.532, 0.628] | [0.535, 0.642] |
| 13 | M5（A + V₀ + V₁:ₜ） | 0.559 ± 0.011 | [0.522, 0.597] | [0.483, 0.651] | 0.582 | [0.533, 0.629] | [0.512, 0.654] |
| 13 | M6（A + P + V₀） | 0.589 ± 0.024 | [0.549, 0.627] | [0.515, 0.675] | 0.594 | [0.545, 0.641] | [0.558, 0.639] |
| 13 | M7（A + P + V₀ + V₁:ₜ） | 0.571 ± 0.010 | [0.532, 0.610] | [0.500, 0.644] | 0.603 | [0.556, 0.647] | [0.542, 0.664] |
| 13 | 參考：STAC-Single | 0.607 | [0.561, 0.650] | [0.541, 0.686] | | | |
| 13 | 參考：ActProbe full | 0.592 ± 0.002 | [0.553, 0.630] | [0.518, 0.672] | | | |
| 13 | 參考：SAFE-LSTM | 0.578 ± 0.010 | [0.540, 0.615] | [0.522, 0.647] | | | |
| 25 | M1 | 0.727 ± 0.010 | [0.685, 0.769] | [0.632, 0.811] | 0.736 | [0.686, 0.782] | [0.645, 0.818] |
| 25 | M2 | 0.687 ± 0.007 | [0.637, 0.735] | [0.598, 0.778] | 0.701 | [0.647, 0.751] | [0.603, 0.793] |
| 25 | M3 | 0.662 ± 0.019 | [0.614, 0.707] | [0.593, 0.719] | 0.736 | [0.689, 0.780] | [0.643, 0.820] |
| 25 | M4 | 0.696 ± 0.017 | [0.649, 0.740] | [0.586, 0.798] | 0.757 | [0.709, 0.801] | [0.669, 0.843] |
| 25 | M5 | 0.673 ± 0.014 | [0.625, 0.717] | [0.578, 0.752] | 0.758 | [0.711, 0.802] | [0.671, 0.838] |
| 25 | M6 | 0.631 ± 0.004 | [0.588, 0.676] | [0.512, 0.738] | 0.764 | [0.719, 0.808] | [0.675, 0.846] |
| 25 | M7 | 0.664 ± 0.006 | [0.616, 0.710] | [0.562, 0.747] | 0.761 | [0.713, 0.807] | [0.669, 0.844] |
| 25 | 參考：STAC-Single | 0.755 | [0.708, 0.800] | [0.680, 0.833] | | | |
| 25 | 參考：ActProbe full | 0.740 ± 0.011 | [0.701, 0.777] | [0.667, 0.811] | | | |
| 25 | 參考：SAFE-LSTM | 0.694 ± 0.012 | [0.649, 0.735] | [0.621, 0.761] | | | |

各 seed 的 LSTM 數值在 `auroc_main.csv` 的 `seed0`–`seed2` 欄。例如 c = 13：M6 0.584 / 0.616 / 0.568，M7 0.570 / 0.561 / 0.581。

描述：c = 25 時，有影像輸入的 LSTM（M3、M5、M6、M7）都低於不含影像的 M1；同樣的輸入用 LR，則與 M1、STAC-Single 相當。這和第 2 節的觀察一致：有影像的 LSTM 在 1、2 個 epoch 後就停止改善。

### 5.2 差值

來源：`delta_vision_main.csv`（M7 − M6、M5 − M1、M4 − M1）與 `contrasts_main.csv`（其餘）。差值 = 前者 − 後者，相同配對、相同重抽樣本。

| c | Probe | 比較 | 差值 | 95% [init] | 97.5% [init] | 95% [task] |
|---|---|---|---|---|---|---|
| 25 | LSTM | M7 − M6 | +0.033 | [−0.011, +0.075] | [−0.016, +0.080] | [−0.030, +0.104] |
| 13 | LR | M7 − M6 | +0.008 | [−0.019, +0.037] | [−0.022, +0.043] | [−0.027, +0.040] |
| 25 | LR | M7 − M6 | −0.004 | [−0.030, +0.024] | [−0.034, +0.029] | [−0.026, +0.014] |
| 13 | LSTM | M5 − M1（沒有 P 時影像的幫助） | −0.026 | [−0.063, +0.010] | [−0.070, +0.014] | [−0.044, −0.001] |
| 25 | LSTM | M5 − M1 | −0.055 | [−0.101, −0.011] | [−0.109, −0.005] | [−0.098, −0.014] |
| 13 | LR | M5 − M1 | +0.015 | [−0.020, +0.048] | [−0.024, +0.052] | [−0.018, +0.049] |
| 25 | LR | M5 − M1 | +0.022 | [−0.010, +0.055] | [−0.015, +0.059] | [−0.009, +0.051] |
| 13 | LSTM | M4 − M1（P 的幫助） | +0.003 | [−0.022, +0.027] | [−0.025, +0.031] | [−0.017, +0.019] |
| 25 | LSTM | M4 − M1 | −0.032 | [−0.058, −0.006] | [−0.062, −0.003] | [−0.059, −0.007] |
| 13 | LR | M4 − M1 | +0.013 | [−0.019, +0.049] | [−0.024, +0.053] | [−0.020, +0.064] |
| 25 | LR | M4 − M1 | +0.021 | [−0.011, +0.053] | [−0.014, +0.057] | [0.000, +0.044] |
| 13 | LSTM | M3 − M1（只看影像 vs 只看動作） | −0.047 | [−0.090, −0.005] | | [−0.073, −0.014] |
| 25 | LSTM | M3 − M1 | −0.065 | [−0.115, −0.016] | | [−0.105, −0.020] |
| 13 | LR | M3 − M1 | +0.024 | [−0.024, +0.077] | | [−0.007, +0.058] |
| 25 | LR | M3 − M1 | 0.000 | [−0.047, +0.043] | | [−0.045, +0.040] |

兩種 Probe 之間方向相反（LSTM 負、LR 正）的情形：M5 − M1 在 c = 13 與 c = 25 都是；M4 − M1 只在 c = 25（LSTM −0.032、LR +0.021），c = 13 時兩種 Probe 都是正的（LSTM +0.003、LR +0.013）。依第 6 節分開呈現，不做結論。M4 − M1 的數字與 W5a 相同。

### 5.3 M7、M6 對 RQ1 的監控器

來源：`contrasts_main.csv`。

| c | Probe | 比較 | 差值 | 95% [init] | 95% [task] |
|---|---|---|---|---|---|
| 13 | LSTM | M7 − STAC-Single | −0.036 | [−0.086, +0.017] | [−0.085, −0.005] |
| 13 | LSTM | M7 − ActProbe full | −0.021 | [−0.066, +0.025] | [−0.082, +0.026] |
| 13 | LSTM | M7 − SAFE-LSTM | −0.007 | [−0.046, +0.032] | [−0.038, +0.010] |
| 13 | LSTM | M6 − STAC-Single | −0.017 | [−0.072, +0.037] | [−0.073, +0.028] |
| 13 | LSTM | M6 − ActProbe full | −0.003 | [−0.050, +0.045] | [−0.076, +0.062] |
| 13 | LSTM | M6 − SAFE-LSTM | +0.011 | [−0.034, +0.055] | [−0.023, +0.040] |
| 13 | LR | M7 − STAC-Single | −0.004 | [−0.055, +0.049] | [−0.035, +0.017] |
| 13 | LR | M7 − ActProbe full | +0.011 | [−0.034, +0.055] | [−0.019, +0.033] |
| 13 | LR | M7 − SAFE-LSTM | +0.025 | [−0.021, +0.071] | [−0.009, +0.059] |
| 13 | LR | M6 − STAC-Single | −0.013 | [−0.067, +0.046] | [−0.059, +0.026] |
| 13 | LR | M6 − ActProbe full | +0.002 | [−0.046, +0.050] | [−0.049, +0.055] |
| 13 | LR | M6 − SAFE-LSTM | +0.016 | [−0.030, +0.062] | [−0.016, +0.043] |
| 25 | LSTM | M7 − STAC-Single | −0.090 | [−0.141, −0.041] | [−0.152, −0.042] |
| 25 | LSTM | M7 − ActProbe full | −0.076 | [−0.117, −0.035] | [−0.129, −0.034] |
| 25 | LSTM | M7 − SAFE-LSTM | −0.029 | [−0.073, +0.011] | [−0.078, +0.011] |
| 25 | LSTM | M6 − STAC-Single | −0.123 | [−0.178, −0.067] | [−0.208, −0.059] |
| 25 | LSTM | M6 − ActProbe full | −0.108 | [−0.156, −0.062] | [−0.184, −0.040] |
| 25 | LSTM | M6 − SAFE-LSTM | −0.062 | [−0.112, −0.013] | [−0.144, −0.003] |
| 25 | LR | M7 − STAC-Single | +0.006 | [−0.040, +0.053] | [−0.045, +0.047] |
| 25 | LR | M7 − ActProbe full | +0.021 | [−0.019, +0.060] | [−0.012, +0.058] |
| 25 | LR | M7 − SAFE-LSTM | +0.067 | [+0.020, +0.115] | [+0.016, +0.097] |
| 25 | LR | M6 − STAC-Single | +0.010 | [−0.035, +0.053] | [−0.041, +0.052] |
| 25 | LR | M6 − ActProbe full | +0.025 | [−0.017, +0.067] | [−0.010, +0.064] |
| 25 | LR | M6 − SAFE-LSTM | +0.071 | [+0.022, +0.120] | [+0.014, +0.113] |

描述：沒有任何一個 M6 或 M7 的設定在 [init] 區間下明顯高於 STAC-Single。c = 25 的 LR 版 M6、M7 高於 SAFE-LSTM（下界 > 0），但 SAFE-LSTM 在 c = 25 本來就是 RQ1 中最低的監控器。

### 5.4 格點選擇

來源：`grid_choice_main.csv`。每個 group × 時點有 15 個 LSTM（5 折 × 3 seed）與 5 個 LR。

| c | 組別 | lr 1e-3, wd 1e-4 | lr 1e-3, wd 1e-2 | lr 3e-4, wd 1e-4 | lr 3e-4, wd 1e-2 | LR 選到的 C（次數） |
|---|---|---|---|---|---|---|
| 13 | M3 | 3 | 4 | 2 | 6 | 0.01 (3), 0.1 (2) |
| 13 | M5 | 5 | 2 | 3 | 5 | 0.01 (5) |
| 13 | M6 | 5 | 3 | 5 | 2 | 0.001 (1), 0.01 (3), 0.1 (1) |
| 13 | M7 | 3 | 2 | 5 | 5 | 0.001 (1), 0.01 (4) |
| 25 | M3 | 1 | 3 | 5 | 6 | 0.1 (3), 10 (2) |
| 25 | M5 | 7 | 0 | 6 | 2 | 0.1 (5) |
| 25 | M6 | 8 | 0 | 7 | 0 | 0.01 (1), 0.1 (3), 1 (1) |
| 25 | M7 | 5 | 1 | 6 | 3 | 0.01 (1), 0.1 (3), 1 (1) |

打亂標籤的 M6、M7（`grid_choice_negctl_M6M7.csv`）：lr 1e-3, wd 1e-4 被選 11 次與 12 次，lr 3e-4, wd 1e-4 被選 4 次與 3 次。

## 6. Same-scene Visual Swap（輔助）

做法（預先約定 5.4 與 W5a 文件第 8 節的 donor 規則）：固定已訓練的 M7（每個 fold、seed 依驗證損失選出的模型），測試時把每個 episode Vt 欄位第 1 到 c−1 次呼叫的畫面，換成同場景、屬於 E、不是自己、cutoff 內呼叫數不少於自己的另一次重複試驗的畫面，均勻抽樣、不看成敗；A、P、V₀ 與 Vt 的第 0 次呼叫不變。重複 20 次（`default_rng([20261216, repeat])`）。報告 20 次平均後的逐對差值（swap 後 − 原始，同一模型、同一配對）的 bootstrap 區間。

作為讀 swap 的對照，同一程序也套在 M6 上。M6 的 Vt 欄位填的是 V₀，從不讀當次畫面，所以 swap 必須完全沒有變化。

來源：`swap_main_lstm_M7.csv`、`swap_main_lstm_M6.csv`（各 repeat 在 `*_repeats.csv`）。

| 模型 | c | 原始 AUROC | swap 後（20 次平均） | 變化（swap − 原始） | 95% [init] | 95% [task] | 20 次中下降的次數 | 變化的 repeat 間標準差 | 配對中沒有合格 donor 的 receiver |
|---|---|---|---|---|---|---|---|---|---|
| M7 | 13 | 0.571 | 0.550 | **−0.021** | [−0.053, +0.012] | [−0.061, +0.017] | 20 | 0.012 | 0 / 1,063 |
| M7 | 25 | 0.664 | 0.546 | **−0.118** | [−0.163, −0.073] | [−0.179, −0.053] | 20 | 0.018 | 0 / 777 |
| M6（對照） | 13 | 0.589 | 0.589 | 0（每個分數的最大變化 0.0） | [0, 0] | [0, 0] | 0 | 0 | 0 / 1,063 |
| M6（對照） | 25 | 0.631 | 0.631 | 0（每個分數的最大變化 0.0） | [0, 0] | [0, 0] | 0 | 0 | 0 / 777 |

全部 3,000 筆 episode 中沒有合格 donor 的：c = 13 為 0 筆，c = 25 為 72 筆（都不在配對中，保留自己的序列）。重新計分的原始分數與存檔分數最大差 1.8e-7（M7），小於同分容許值 1e-6。

讀法：

- **M6 對照只檢查接線。** M6 的 Vt 欄位來源是 V₀，程式只在來源為 Vt 的欄位使用 donor，所以 M6 的變化依程式結構必定為 0。它只能抓到「欄位來源接錯」這類錯誤，不是對 swap 結果的獨立驗證；獨立重算見查核文件 `docs/experiments/05_audit/w3_rq3_vision.md` 第 6 節。
- **c = 25**：M7 明顯依賴自己的當次畫面。換成同場景另一次試驗的畫面後，AUROC 從 0.664 掉到 0.546，變化 −0.118 [−0.163, −0.073]，低於 M6 的 0.631。
- **c = 13**：變化 −0.021 [−0.053, +0.012]，區間包含 0，與 0 無法區分。所以在主時點，不能說 M7 的 AUROC 依賴當次畫面。
- 「20 次 repeat 全部下降」：20 次用的是同一批模型、同一批配對，只有 donor 不同，彼此不是獨立證據，不能當成額外的顯著性。
- swap 會製造不自然的動作與影像組合，所以這只是輔助解釋，不能當成「影像的增益」。

## 7. 成本：持續影像的每次呼叫延遲

來源：`cost.csv`。影像編碼器延遲來自 `complementarity/results/01_encoder/latency_dinov3_vitb16_rtx3090.json`：一次 Policy Call 兩張影像（agent 與 wrist），包含前處理與傳回主機，200 次的中位數。監控器延遲來自 `complementarity/results/03_rq3_novision/latency_gpu_and_cpu_serverB.json`：一次呼叫，batch 1，200 次的中位數。兩者都在 server B、GPU 1（RTX 3090）上量測。M6 與 M7 是同一個網路（欄位、維度、參數量相同），所以 M6 的監控器延遲取 M7 的量測值。

| 組別 | 影像編碼次數（每 25 次呼叫） | 第 0 次呼叫（ms） | 之後每次呼叫（ms） | 每 25 次呼叫（ms） | Same-scene AUROC，LSTM，c = 13 / c = 25 | 測得的增益 |
|---|---|---|---|---|---|---|
| M4（不用影像） | 0 | 0.16 | 0.16 | 4.0 | 0.588 / 0.696 | — |
| M6（只在第 0 次呼叫編碼） | 1 | 9.35 | 0.20 | 14.1 | 0.589 / 0.631 | — |
| M7（每次呼叫都編碼） | 25 | 9.35 | 9.35 | 233.7 | 0.571 / 0.664 | ΔVision：c = 13 −0.019 [−0.058, +0.019]；c = 25 +0.033 [−0.011, +0.075] |

M7 每次呼叫比 M6 多約 9.15 ms，幾乎全部來自影像編碼器（監控器本身 0.2 ms 以下）。Policy 每 10 個 env step 呼叫一次。這張表沒有計入渲染或相機擷取的時間，也沒有和 Policy 本身的推論時間比較。

## 8. 探索性分析（看過資料後才決定，不用於任何判讀）

來源：`exploratory.csv`（每一列都標示 `EXPLORATORY (after seeing data)`）。

### 8.1 改用逐次平均匯總（M6、M7，LSTM）

| c | M6 | M7 | M7 − M6 |
|---|---|---|---|
| 13 | 0.604 [0.561, 0.645] | 0.588 [0.541, 0.631] | −0.016 [−0.051, +0.024] |
| 25 | 0.723 [0.676, 0.769] | 0.717 [0.664, 0.768] | −0.006 [−0.045, +0.033] |

改用逐次平均後，兩者的 AUROC 都比 running max 高（c = 25 時 M6 從 0.631 變成 0.723），但 M7 − M6 的區間仍然包含 0。正式數字一律用預先約定的 running max。

### 8.2 免訓練分數：Action Chunk 的變化量

這是 W5a 的獨立查核者看資料時發現的現象（`docs/experiments/05_audit/w2_rq3_pipeline.md` 第 4 節）：同一場景內，成功的試驗在前幾次呼叫的 Action Chunk 變化較大。**這個分數是看過資料後才定義的，不是預先約定的監控器。**

定義：對每個 episode，取第 0 到 min(L, c)−1 次呼叫被執行的 Action Chunk A（350 維，env 空間），逐維度算各次呼叫之間的標準差（ddof 0），再把 350 個標準差相加。「標準化」版本先把每個維度除以它在全部 3,000 筆 episode 的有效呼叫上的標準差（不看標籤；包含測試 episode）。「負號」版本（變化越小，失敗分數越高）才是失敗分數的方向。同分只在完全相等時成立（tol 0）。

| c | 分數 | Same-scene AUROC | 95% [init] | 95% [task] | 減 STAC-Single | 95% [init] |
|---|---|---|---|---|---|---|
| 13 | 變化量（原始） | 0.405 | [0.358, 0.455] | [0.345, 0.463] | | |
| 13 | −變化量（原始） | 0.595 | [0.545, 0.642] | [0.537, 0.655] | −0.012 | [−0.063, +0.037] |
| 13 | 變化量（標準化） | 0.382 | [0.336, 0.431] | [0.306, 0.439] | | |
| 13 | −變化量（標準化） | 0.618 | [0.569, 0.664] | [0.561, 0.694] | +0.012 | [−0.037, +0.059] |
| 25 | 變化量（原始） | 0.297 | [0.246, 0.352] | [0.212, 0.383] | | |
| 25 | −變化量（原始） | 0.703 | [0.648, 0.754] | [0.617, 0.788] | −0.052 | [−0.108, +0.004] |
| 25 | 變化量（標準化） | 0.275 | [0.226, 0.328] | [0.201, 0.345] | | |
| 25 | −變化量（標準化） | 0.725 | [0.672, 0.774] | [0.655, 0.799] | −0.029 | [−0.087, +0.026] |

c = 13 的標準化版本 0.382 [0.336, 0.431] 與查核者的數字相同。描述：「動作 chunk 變化小」這個免訓練分數，在 c = 13 與 STAC-Single 相當（0.618 對 0.607），在 c = 25 略低。它是看過資料後才找到的，在這份資料上的數字會偏樂觀，需要在新的資料上確認才能當成監控器。它也提供第 3 節 Negative Control 偏移的一個可能解釋：沒有標籤資訊的模型，輸出仍隨輸入變化起伏，而成功的試驗輸入變化較大。

## 9. 限制

- **稀疏取樣**：所有模態都只在 Policy Call 的時刻取樣（每 10 個 env step 一次），不是連續的視覺監控。
- **最多 25 次呼叫**：影像只還原每筆 episode 的前 min(n_calls, 25) 次呼叫，所以只能評估 c ≤ 25。
- **模擬環境**：LIBERO-10 的模擬畫面，由記錄的 simulator state 以重播動作的方式還原（W2a）。
- **最終成敗，不是事件時間**：標籤是 episode 最後的成敗，沒有失敗發生的時間，所以不能把結果解讀為提前預警。
- **第 0 次呼叫時物體仍在移動**：`docs/experiments/01_rendering/full_render.md` 記錄任務 0、1、7 在第 0 次呼叫時物體仍在掉落（這是 Policy 實際看到的畫面）。另外，同一場景的重複試驗，第 0 次呼叫的影像特徵在 KITCHEN_SCENE3、4、6、8 與 STUDY_SCENE1 不完全相同（場景內最大 cosine 距離 0.006–0.048，場景間中位數 0.031–0.075；`vis_v0_spread_by_task.csv`），其他任務只有浮點誤差等級的差異（≤ 2e-7）。（第二階段第一批的補充：只看集合 E 時，同一場景各重複試驗的 V₀ 只有 float16 等級的差異，場景內最大 cosine 距離至多 1.2e-9；上述差異來自不在 E 的 250 筆 episode。見 `complementarity/results/06_pairing/initial_risk_identity.csv`。）所以在這些任務中，V₀ 本身可能已帶有一點和結果有關的資訊，M6 與 M7 都看得到。
- **架構**：有影像輸入的 LSTM 在 1、2 個 epoch 後就停止改善（第 2 節），c = 25 時低於只看動作的 M1；同樣的輸入用 LR 則沒有這個落差。主要比較的結論只適用於預先約定的這個 LSTM 架構與訓練預算，不能推廣成「影像特徵沒有資訊」。
- **打亂標籤時 M7 − M6 的偏移**：打亂標籤後 M7 − M6 約 −0.014 到 −0.018（區間包含 0），和主要比較的點估計同一個量級（第 3 節）。
- **訓練資料量**：每折 320 個訓練場景 × 6 個 seed = 1,920 筆 episode（每折 100 個測試場景，其餘 400 個場景的 20% 留作驗證；預先約定 5.3），而有影像輸入的 LSTM 在 1、2 個 epoch 後就停止改善。
- **Positive Control 通過，但影像與 Proprioception 大致冗餘**：影像特徵讀得出「物體被抬高」（分層 0.964 [0.956, 0.970]），但非線性 Proprioception 在分層內也有 0.957，影像只多 +0.007 [0.002, 0.012]（探索性；`docs/experiments/04_controls/positive_control.md`）。這說明影像組別在 c = 13 沒有超過 δ 的增益，不能歸因於「特徵沒抓到東西」或「特徵與狀態錯位」，但也不證明特徵含有預測最終成敗所需的資訊。
- **一個 Policy、一個模擬環境**：只有 SmolVLA 在 LIBERO-10。

## 10. 偏離、事後加做與注意事項

1. Visual Swap 改成不換第 0 次呼叫（照預先約定的 V₁:ₜ；W5a 程式原本也換第 0 次）。修改在任何影像結果產生之前完成。
2. Negative Control 依更動紀錄 1：M6 與 M7 都做，同一組打亂標籤。另加 10 個打亂 seed（任務要求「若成本低就做」）。
3. 加做的 M6 Visual Swap 是程式檢查（依程式結構必定為 0，只檢查欄位接線），不是預先約定的分析。
4. 探索性分析（第 8 節）與逐次平均的診斷（第 3 節 (iv)）都不影響任何判讀。
5. 成本表中 M6 的監控器延遲取 M7 的量測值（同一個網路）；沒有重新量測。
6. 沒有刪除任何模型或分數檔（沒有執行 `prune`），稽核者可以直接讀取。
7. GPU：主要訓練、兩次打亂標籤訓練都在 server B 的 GPU 1（RTX 3090）；兩次 Visual Swap 在 server D 的 GPU 0（RTX 4090）。每次啟動前都跑了 `gpu_status.sh` 並用它挑的 GPU。Swap 的分數在 4090 上重新計算原始分數，與 3090 上存的分數最大差 1.8e-7（M7）、2.4e-7（c = 13 的 M6）、3.6e-7（c = 25 的 M6），都小於同分容許值。
8. 打亂標籤表中「同初始化 seed 相減」的兩列，是獨立查核（`docs/experiments/05_audit/w3_rq3_vision.md` 第 8 節第 6 點）之後補的（W8b）：用 `rq3_eval.py vision` 對打亂標籤的 run 從存檔的分數檔重算（`comp.pairs`），只寫新檔 `delta_vision*_negctl_M6M7*.csv`，沒有改動任何既有結果檔；為此 `vision` 只在 `--run main` 時把 c = 13 LSTM 的 M7 − M6 標成 PRIMARY，打亂標籤的 run 標成 negative control。數字與查核者的 −0.016 / −0.019 / −0.020 相同。
9. 定稿（W8b，2026-12-16）：依查核的 7 個 minor 點修改第 1、3、4、5.2、6、9 節的文字，並把 Positive Control 的結果與更動紀錄 2 的讀法寫入。主要比較的數字沒有任何改變。

磁碟：`$COMP_WORK/rq3` 從 495 MB 增加到 5.1 GB（預算 6 GB）：影像特徵快取 440 MB，`runs/` 4.4 GB（包含所有格點的權重，未刪除），`scores/` 174 MB。

## 11. 如何重跑

在 server 上 `source <mirror>/complementarity/env.sh`。每次 GPU 工作前，在本機跑 `bash complementarity/tools/gpu_status.sh 8000`，並 export 它 PICK 的變數。超過五分鐘的工作放進以 `comp-` 開頭的 tmux session。

```bash
P="nice -n 10 $COMP_PY -B"; O=$COMP_WORK/out/03_rq3_vision
$P complementarity/scripts/rq3_selftest.py --threads 4 --out-json $O/selftest.json
$P complementarity/scripts/rq3_build_dataset.py feats --tag dinov3_vitb16 --out-json $O/vis_build.json
$P complementarity/scripts/rq3_build_dataset.py feats-check --tag dinov3_vitb16 --out-json $O/vis_check.json
# GPU
$P complementarity/scripts/rq3_run.py train --run main --groups M3,M5,M6,M7 --probes lstm,lr --cutoffs 13,25 --feats dinov3_vitb16 --workers 4 --threads 1
$P complementarity/scripts/rq3_run.py train --run negctl_M6M7 --groups M6,M7 --probes lstm --cutoffs 13 --shuffle-labels --feats dinov3_vitb16 --workers 4 --threads 1
$P complementarity/scripts/rq3_run.py train --run negctl_M6M7_extra --groups M6,M7 --probes lstm --cutoffs 13 --seeds 3,4,5,6,7,8,9,10,11,12 --shuffle-labels --feats dinov3_vitb16 --workers 4 --threads 1
$P complementarity/scripts/rq3_run.py swap --run main --group M7 --probe lstm --cutoffs 13,25 --feats dinov3_vitb16 --threads 2
$P complementarity/scripts/rq3_run.py swap --run main --group M6 --probe lstm --cutoffs 13,25 --feats dinov3_vitb16 --threads 2
# 評估（CPU）
$P complementarity/scripts/rq3_eval.py report --run main --groups M1,M2,M3,M4,M5,M6,M7 --probes lstm,lr --cutoffs 13,25 \
   --contrasts M7-M6,M5-M1,M4-M1,M3-M1,M7-stac_single,M7-actprobe_full,M7-safe_lstm,M6-stac_single,M6-actprobe_full,M6-safe_lstm \
   --label w5b_see_role --out $O
$P complementarity/scripts/rq3_eval.py vision --run main --probes lstm,lr --cutoffs 13,25 --contrasts M7-M6,M5-M1,M4-M1 --out $O
$P complementarity/scripts/rq3_eval.py report --run negctl_M6M7 --groups M6,M7 --probes lstm --cutoffs 13 --contrasts M7-M6 --label negative_control --reference "" --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run negctl_M6M7 --groups M6,M7 --cutoffs 13 --out $O
S=3,4,5,6,7,8,9,10,11,12
$P complementarity/scripts/rq3_eval.py report --run negctl_M6M7_extra --groups M6,M7 --probes lstm --cutoffs 13 --seeds $S --contrasts M7-M6 --label exploratory_negative_control_extra_seeds --reference "" --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run negctl_M6M7_extra --groups M6,M7 --cutoffs 13 --seeds $S --out $O
$P complementarity/scripts/rq3_eval.py negsummary --runs negctl_M6M7,negctl_M6M7_extra --out $O
# 同初始化 seed 相減的打亂標籤 M7 − M6（W8b 補上，只寫新檔）
$P complementarity/scripts/rq3_eval.py vision --run negctl_M6M7 --probes lstm --cutoffs 13 --contrasts M7-M6 --out $O
$P complementarity/scripts/rq3_eval.py vision --run negctl_M6M7_extra --probes lstm --cutoffs 13 --contrasts M7-M6 --out $O
$P complementarity/scripts/rq3_eval.py swap --run main --group M7 --probe lstm --cutoffs 13,25 --out $O
$P complementarity/scripts/rq3_eval.py swap --run main --group M6 --probe lstm --cutoffs 13,25 --out $O
$P complementarity/scripts/rq3_eval.py cost --run main --encoder-json $COMP_WORK/out/01_encoder/latency_dinov3_vitb16_rtx3090.json \
   --monitor-json $COMP_WORK/out/03_rq3_novision/latency_gpu_and_cpu_serverB.json --out $O
$P complementarity/scripts/rq3_eval.py explore --run main --cutoffs 13,25 --out $O
$P complementarity/scripts/rq3_figures.py --res $O --out $O/figures
# 本機：bash complementarity/tools/fetch_results.sh 03_rq3_vision；圖另複製到 complementarity/figures/03_rq3/
```

`run_facts.json`（訓練 log 的時間範圍、各組實際跑的 epoch、server B 的 CPU 型號、影像組被選模型的最佳 epoch）是用一段一次性的 python 從 `$COMP_WORK` 的 log 與 meta 讀出來的，沒有對應的腳本；內容都可從 `runs/main/models/*.npz` 的 meta 重新讀出。

在同一張 GPU 上重訓，分數可以逐位元重現（W5a 查核第 6 節）；換成不同裝置會有浮點差異。

## 12. 圖

- `complementarity/figures/03_rq3/fig_rq3_auroc.{pdf,png}`：M1–M7 在兩個時點的 Same-scene AUROC（LSTM 實心圓、LR 空心方塊，95% [init] 區間），灰色虛線與灰帶是 STAC-Single 的點估計與 95% [init] 區間，淡藍底色標出 M6、M7。
- `complementarity/figures/03_rq3/fig_rq3_delta.{pdf,png}`：差值的 forest plot（主要比較、次要的 M7 − M6、M5 − M1、打亂標籤的 M7 − M6、M7 與 M6 的 Visual Swap 效果），灰帶是 ±δ = ±0.03。

- `complementarity/figures/05_summary/fig_deltas.{pdf,png}`：報告與海報用的總結 forest plot（單位是 AUROC 點數，×100），含 ΔFusion、ΔVision 與 Visual Swap；數字與來源列在 `complementarity/results/05_summary/fig_deltas_values.csv`，程式 `complementarity/scripts/summary_figures.py`。

配色為 Okabe-Ito（色盲友善），每個檔案小於 500 KB。
