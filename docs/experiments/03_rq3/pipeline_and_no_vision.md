# W5a：RQ3 訓練與評估流程，以及不需影像的 M1、M2、M4

## 結果

- **流程已完成，可重複執行。** 從資料快取、切分、訓練、選格點、逐 episode 分數檔、配對評估，到 Visual Swap 與延遲量測，都已寫成指令。影像組別（M3、M5、M6、M7）只要等特徵檔出現，照「下一步」一節的指令執行即可，不必再寫程式。合成資料的 dry run 已把影像路徑完整跑過一次（見「影像路徑 dry run」）。
- **資料檢查通過**（預先約定 5.1）：3,000 筆 episode、A 取 `chunks_env` 第 0 列（被執行的那一列），與記錄的動作逐步比對，最大差 4.9e-4（float16 捨入）；其他 5 列的最大差至少 0.063。沒有 NaN；標籤與 episode 表一致。
- **自我測試全部通過**：植入訊號只被看得到該模態的組別找到；擬合程式碰不到測試場景；M6、M7 參數量相同（954,241）；只有一次呼叫的 episode，其摘要特徵為有限值。
- **M1、M2、M4（次要比較，不套用主要判讀規則）**：主時點 c = 13 的 Same-scene AUROC 都在 0.57–0.59 之間，和 RQ1 的 ActProbe full（0.592）、SAFE-LSTM（0.578）相近，低於 STAC-Single（0.607）。所有差值的 95% [init] 區間都包含 0，唯一例外是 c = 25 的 LSTM，M4 − M1 = −3.2 點 [−5.8, −0.6]。（以 [task] 區間看，另有一個例外：c = 13 的 LR，M1 − STAC-Single 為 [−7.4, −1.5]，見第 2 節。）但 Logistic Regression 在同一時點的方向相反（+2.1 點 [−1.1, +5.3]），兩種 Probe 方向不一致，依預先約定第 6 節分開呈現，不下結論。
- **Negative Control 機制測試（M4，c = 13，訓練與驗證場景的標籤在任務內打亂）**：0.471 [0.442, 0.498]。區間沒有包含 0.5，但落在 0.5 **以下**。洩漏只會讓分數高於 0.5，所以這不是洩漏的跡象；不過照字面看，這次測試沒有達到「區間包含 0.5」的標準。探索性分析：再加 10 個打亂 seed，得 0.474 [0.455, 0.494]。偏低與「同一場景中成功的試驗，前段動作變化較大」有關（獨立查核 `docs/experiments/05_audit/w2_rq3_pipeline.md` 第 4 節）；running max 讓它更明顯（3 個 seed：running max 0.471，逐次平均 0.488），但改用其他匯總方式時點估計多半也低於 0.5，所以不能說偏低只來自 running max。這個發現促成預先約定的更動紀錄 1（修訂 Negative Control 的通過標準）；M6、M7 的 Negative Control 結果見 [`results.md`](results.md) 第 3 節。
- **延遲**（只算監控器，一次呼叫，batch 1，200 次的中位數）：RTX 3090 上 M4 0.16 ms、M7 0.20 ms；CPU（server B 的 CPU，1 執行緒）上 M4 0.18 ms、M7 0.50 ms。

單位：AUROC 一律以 0–1 表示；差值以「點」表示（AUROC × 100）。區間若未特別註明，都是 95% percentile bootstrap，在各任務內以場景為單位重抽（[init]，主要區間）；[task] 是以任務為單位重抽。學習式模型的數字是三個 training seed 的平均。所有數字的來源檔都在 `complementarity/results/03_rq3_novision/`；查核後補上的少數事實（CPU 型號、log 時間範圍、epoch 數）在 `complementarity/results/03_rq3_vision/run_facts.json`。

**查核後的修訂（2026-12-16，W5b）**：依 `docs/experiments/05_audit/w2_rq3_pipeline.md` 第 9 節的 6 點修改：Negative Control 偏低的歸因（「結果」與第 5 節）、沒有結果檔的數字（第 4、13 節）、可重現性的說法（第 12 節）、「區間包含 0」加上 [init]（「結果」）、Visual Swap 第 0 次呼叫的偏離（第 8、9 節，程式已改正）、第 5 節補上「逐次標準差」一列。

## 1. 主要表：Same-scene AUROC（次要比較）

來源：`auroc_main.csv`。「LSTM」是預先約定 5.3 的 LSTM Probe（三個 seed 平均，± 為 seed 間標準差）；「LR」是 Logistic Regression Probe（無隨機性，只跑一次）。參考列是 RQ1 的既有監控器，用 `comp.pairs` 在同一組配對上重算，數值與 RQ1 表一致。

| c | 監控器 | Same-scene AUROC | [init] | [task] | 配對 / 場景 |
|---|---|---|---|---|---|
| 13 | M1（A）LSTM | 0.585 ± 0.008 | [0.546, 0.625] | [0.517, 0.662] | 1190 / 188 |
| 13 | M2（P）LSTM | 0.568 ± 0.017 | [0.530, 0.605] | [0.496, 0.660] | 1190 / 188 |
| 13 | M4（A + P）LSTM | 0.588 ± 0.015 | [0.549, 0.626] | [0.526, 0.654] | 1190 / 188 |
| 13 | M1 LR | 0.567 | [0.518, 0.613] | [0.506, 0.634] | 1190 / 188 |
| 13 | M2 LR | 0.592 | [0.546, 0.638] | [0.537, 0.653] | 1190 / 188 |
| 13 | M4 LR | 0.581 | [0.532, 0.628] | [0.535, 0.642] | 1190 / 188 |
| 13 | 參考：STAC-Single | 0.607 | [0.561, 0.650] | [0.541, 0.686] | 1190 / 188 |
| 13 | 參考：ActProbe full | 0.592 ± 0.002 | [0.553, 0.630] | [0.518, 0.672] | 1190 / 188 |
| 13 | 參考：SAFE-LSTM | 0.578 ± 0.010 | [0.540, 0.615] | [0.522, 0.647] | 1190 / 188 |
| 25 | M1 LSTM | 0.727 ± 0.010 | [0.685, 0.769] | [0.632, 0.811] | 815 / 151 |
| 25 | M2 LSTM | 0.687 ± 0.007 | [0.637, 0.735] | [0.598, 0.778] | 815 / 151 |
| 25 | M4 LSTM | 0.696 ± 0.017 | [0.649, 0.740] | [0.586, 0.798] | 815 / 151 |
| 25 | M1 LR | 0.736 | [0.686, 0.782] | [0.645, 0.818] | 815 / 151 |
| 25 | M2 LR | 0.701 | [0.647, 0.751] | [0.603, 0.793] | 815 / 151 |
| 25 | M4 LR | 0.757 | [0.709, 0.801] | [0.669, 0.843] | 815 / 151 |
| 25 | 參考：STAC-Single | 0.755 | [0.708, 0.800] | [0.680, 0.833] | 815 / 151 |
| 25 | 參考：ActProbe full | 0.740 ± 0.011 | [0.701, 0.777] | [0.667, 0.811] | 815 / 151 |
| 25 | 參考：SAFE-LSTM | 0.694 ± 0.012 | [0.649, 0.735] | [0.621, 0.761] | 815 / 151 |

各 seed 的數值（LSTM）：c = 13 時 M1 為 0.595 / 0.582 / 0.579，M2 為 0.576 / 0.548 / 0.579，M4 為 0.596 / 0.597 / 0.571；c = 25 時 M1 為 0.737 / 0.718 / 0.728，M2 為 0.679 / 0.691 / 0.691，M4 為 0.677 / 0.701 / 0.709。來源：`auroc_main.csv` 的 `seed0`–`seed2` 欄。

## 2. 差值（次要比較，不套用主要判讀規則）

來源：`contrasts_main.csv`。差值 = 前者 AUROC − 後者 AUROC，單位是點，在相同配對、相同重抽樣本上計算。LSTM 的差值是三個 seed 平均後相減；「各 seed」欄是每個 seed 減去對方的 seed 平均。

| c | Probe | 比較 | 差值（點） | [init] | [task] | 各 seed（點） |
|---|---|---|---|---|---|---|
| 13 | LSTM | M4 − M1（P 的幫助） | +0.3 | [−2.2, +2.7] | [−1.7, +1.9] | +1.0 / +1.2 / −1.5 |
| 13 | LR | M4 − M1 | +1.3 | [−1.9, +4.9] | [−2.0, +6.4] | — |
| 13 | LSTM | M1 − STAC-Single | −2.1 | [−6.9, +2.8] | [−6.6, +0.8] | −1.2 / −2.4 / −2.8 |
| 13 | LR | M1 − STAC-Single | −3.9 | [−8.9, +1.3] | [−7.4, −1.5] | — |
| 13 | LSTM | M1 − ActProbe full | −0.6 | [−5.0, +3.7] | [−6.3, +4.0] | +0.3 / −1.0 / −1.3 |
| 13 | LR | M1 − ActProbe full | −2.5 | [−7.1, +2.1] | [−7.1, +1.7] | — |
| 25 | LSTM | M4 − M1 | **−3.2** | **[−5.8, −0.6]** | [−5.9, −0.7] | −5.0 / −2.7 / −1.8 |
| 25 | LR | M4 − M1 | +2.1 | [−1.1, +5.3] | [0.0, +4.4] | — |
| 25 | LSTM | M1 − STAC-Single | −2.7 | [−6.9, +1.3] | [−7.5, +1.2] | −1.8 / −3.7 / −2.7 |
| 25 | LR | M1 − STAC-Single | −1.8 | [−6.4, +2.8] | [−7.1, +2.4] | — |
| 25 | LSTM | M1 − ActProbe full | −1.2 | [−4.4, +1.9] | [−4.5, +2.9] | −0.3 / −2.2 / −1.2 |
| 25 | LR | M1 − ActProbe full | −0.4 | [−4.4, +3.5] | [−4.6, +4.0] | — |

解讀（次要，只描述）：

- **Proprioception 有沒有幫助（M4 − M1）**：c = 13 時兩種 Probe 的區間都包含 0。c = 25 時兩種 Probe 方向相反：LSTM 的區間整個在 0 以下，LR 的點估計是正的。依預先約定第 6 節（Robustness：「方向一致；不一致時分開呈現並限制推論」），這裡不做結論。
- **完整 Action Chunk 是否勝過簡單的動作統計（M1 對 STAC-Single、ActProbe full）**：沒有證據。點估計都是負的（M1 較低），而且只有 c = 13 的 LR 對 STAC-Single 在 [task] 區間下整個低於 0（−3.9 點，[task] [−7.4, −1.5]；[init] [−8.9, +1.3] 包含 0）。
- 一個探索性的觀察（`aggdiag_main.csv`，事後才看，只供參考）：c = 25 時，把含 P 的 LSTM 改用逐次平均匯總，AUROC 會比 running max 高。M2 從 0.687 變成 0.735，M4 從 0.696 變成 0.739。M4 − M1 在 LSTM 是負的，可能有一部分來自匯總方式。正式數字一律用預先約定的 running max。

## 3. 各任務（次要）

來源：`per_task_main.csv`，值是三個 seed 平均的配對比例（LR 只有一次）。各任務的配對數很少，只供看方向，不附區間。任務名稱取 LIBERO-10 場景名的前段。

| 任務 | c = 13 配對 / 場景 | M1 LSTM | M2 LSTM | M4 LSTM | M1 LR | M2 LR | M4 LR |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3 turn on stove + moka | 30 / 6 | 0.489 | 0.522 | 0.533 | 0.300 | 0.467 | 0.567 |
| KITCHEN_SCENE4 black bowl in drawer | 20 / 5 | 0.300 | 0.500 | 0.283 | 0.400 | 0.700 | 0.400 |
| KITCHEN_SCENE6 mug in microwave | 96 / 19 | 0.500 | 0.517 | 0.476 | 0.542 | 0.604 | 0.562 |
| KITCHEN_SCENE8 both moka pots | 142 / 29 | 0.509 | 0.461 | 0.549 | 0.444 | 0.507 | 0.577 |
| LIVING_ROOM_SCENE1 alphabet soup + cream cheese | 167 / 23 | 0.707 | 0.687 | 0.669 | 0.677 | 0.683 | 0.665 |
| LIVING_ROOM_SCENE2 alphabet soup + tomato sauce | 140 / 21 | 0.774 | 0.790 | 0.774 | 0.700 | 0.564 | 0.671 |
| LIVING_ROOM_SCENE2 cream cheese + butter | 87 / 12 | 0.705 | 0.615 | 0.693 | 0.678 | 0.759 | 0.713 |
| LIVING_ROOM_SCENE5 two mugs on plates | 245 / 34 | 0.546 | 0.544 | 0.571 | 0.547 | 0.498 | 0.502 |
| LIVING_ROOM_SCENE6 white mug + chocolate pudding | 233 / 33 | 0.521 | 0.456 | 0.516 | 0.506 | 0.631 | 0.519 |
| STUDY_SCENE1 book in caddy | 30 / 6 | 0.433 | 0.556 | 0.456 | 0.700 | 0.600 | 0.633 |

| 任務 | c = 25 配對 / 場景 | M1 LSTM | M2 LSTM | M4 LSTM | M1 LR | M2 LR | M4 LR |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3 | 20 / 4 | 0.675 | 0.967 | 0.717 | 1.000 | 0.900 | 1.000 |
| KITCHEN_SCENE4 | 17 / 5 | 0.608 | 0.598 | 0.451 | 0.765 | 0.588 | 0.882 |
| KITCHEN_SCENE6 | 93 / 19 | 0.731 | 0.677 | 0.663 | 0.763 | 0.796 | 0.806 |
| KITCHEN_SCENE8 | 142 / 29 | 0.599 | 0.506 | 0.523 | 0.662 | 0.585 | 0.655 |
| LIVING_ROOM_SCENE1 | 143 / 23 | 0.844 | 0.790 | 0.825 | 0.860 | 0.769 | 0.839 |
| LIVING_ROOM_SCENE2 alphabet soup + tomato sauce | 140 / 21 | 0.852 | 0.810 | 0.855 | 0.836 | 0.807 | 0.871 |
| LIVING_ROOM_SCENE2 cream cheese + butter | 71 / 11 | 0.878 | 0.822 | 0.906 | 0.817 | 0.915 | 0.887 |
| LIVING_ROOM_SCENE5 | 100 / 19 | 0.683 | 0.547 | 0.627 | 0.640 | 0.570 | 0.660 |
| LIVING_ROOM_SCENE6 | 83 / 19 | 0.510 | 0.651 | 0.514 | 0.458 | 0.494 | 0.506 |
| STUDY_SCENE1 | 6 / 1 | 0.500 | 0.389 | 0.278 | 0.333 | 0.000 | 0.167 |

`per_task_main.csv` 也列出各 seed 在各任務的數值，可用來看 seed 間的差異。

## 4. 格點選擇、seed 差異與訓練時間

格點選擇（每個 group × cutoff 有 5 折 × 3 seed = 15 個 LSTM，依驗證損失挑選；LR 每個有 5 折）。來源：`grid_choice_main.csv`。

| c | 組別 | lr 1e-3, wd 1e-4 | lr 1e-3, wd 1e-2 | lr 3e-4, wd 1e-4 | lr 3e-4, wd 1e-2 | LR 選到的 C（次數） |
|---|---|---|---|---|---|---|
| 13 | M1 | 9 | 4 | 0 | 2 | 0.01 (3), 0.1 (2) |
| 13 | M2 | 13 | 1 | 1 | 0 | 0.01, 0.1, 1 (各 1), 10 (2) |
| 13 | M4 | 10 | 1 | 1 | 3 | 0.01 (3), 0.1 (2) |
| 25 | M1 | 9 | 2 | 4 | 0 | 0.1 (4), 1 (1) |
| 25 | M2 | 14 | 0 | 1 | 0 | 0.1 (1), 10 (4) |
| 25 | M4 | 10 | 2 | 3 | 0 | 0.1 (3), 1, 10 (各 1) |

Seed 間標準差（三個 seed 的 AUROC，LSTM）：0.007–0.017，見第 1 節表。

訓練時間（每個模型；LSTM 在 server B 的 GPU 1（RTX 3090）上，4 個 worker 共用這張 GPU；LR 在 CPU 上）。來源：`train_time_main.csv`。

| c | 組別 | 參數量 | LSTM 中位數 / 最長（秒） | 實際跑的 epoch 中位數 | 被選模型的最佳 epoch 中位數 | LR 中位數 / 最長（秒） |
|---|---|---|---|---|---|---|
| 13 | M1 | 363,713 | 2.3 / 5.0 | 19 | 7 | 8.6 / 33.0 |
| 13 | M2 | 341,825 | 2.8 / 7.5 | 27 | 15 | 1.1 / 1.4 |
| 13 | M4 | 429,825 | 2.5 / 7.5 | 20 | 5 | 33.0 / 46.9 |
| 25 | M1 | 363,713 | 3.1 / 7.2 | 20 | 7 | 19.0 / 46.0 |
| 25 | M2 | 341,825 | 5.1 / 10.0 | 30 | 20 | 0.03 / 1.6 |
| 25 | M4 | 429,825 | 3.4 / 10.1 | 20 | 7 | 2.4 / 15.5 |

全部 360 個 LSTM 與 30 個 LR 的訓練 log（`$COMP_WORK/logs/rq3_main.log`）第一個與最後一個時間戳是 00:03:38 與 00:12:12，相差約 8.6 分鐘（`complementarity/results/03_rq3_vision/run_facts.json`）。啟動前用一個 fold、一個 seed 的試跑估計時間（只在 log 中，沒有結果檔）；`--plan` 內建的預設值（每個 30 秒）高估很多（上表的中位數是 2–5 秒）。被選中的模型，最佳 epoch 的中位數在 5–20 之間（上表）；main run 中實際跑的 epoch 最多為 M1 46 個、M2 67 個、M4 53 個，沒有任何一個用滿 100 個（`run_facts.json`，由各模型檔的 meta 讀出）。

## 5. Negative Control

預先約定第 6 節：「在訓練折內隨機打亂成敗標籤後重新訓練 M7｜測試的 Same-scene AUROC 區間包含 0.5」。M7 需要影像，由 W5b 執行。這裡依任務要求，先用 M4、c = 13、五折、三個 seed 測試機制。做法：每個 fold 的訓練與驗證場景，其 episode 標籤在同一任務內隨機重排（任務的失敗率不變；亂數 `default_rng([20261217, fold, seed])`），測試場景用真實標籤評估。其餘設定（格點、早停、選擇）與正式訓練完全相同。

| 設定 | Same-scene AUROC | [init] 95% | [init] 97.5% | [task] 95% | 各 seed | 來源 |
|---|---|---|---|---|---|---|
| 預先指定：M4，3 個 seed（0–2） | **0.471** | **[0.442, 0.498]** | [0.440, 0.502] | [0.437, 0.502] | 0.473 / 0.453 / 0.486 | `auroc_negctl_M4.csv` |
| 探索性：M4，另外 10 個打亂 seed（3–12） | 0.474 | [0.455, 0.494] | [0.452, 0.497] | [0.435, 0.503] | 0.447–0.518，10 個中有 9 個低於 0.5 | `auroc_negctl_M4_extra.csv` |

**依字面判定**：95% [init] 區間的上界 0.498 < 0.5，「區間包含 0.5」**不成立**。偏離方向是**低於** 0.5。

為什麼不是洩漏：

- 洩漏（測試資訊進入擬合）會讓分數高於 0.5，這裡是低於。
- 程式層面的保護都已測試：擬合程式收到的標籤，測試 episode 一律是 NaN，並且有 assert；標準化統計、PCA、格點選擇只用訓練或驗證場景，也有 assert。自我測試把測試場景的輸入全部設成 NaN 後訓練，所有參數仍為有限值（第 6 節）。
- 一個資料層面的確認：M2 只看第一次呼叫的分數，得到的 Same-scene AUROC 恰為 0.500（`aggdiag_main.csv`）。同一場景的重複試驗在第 0 次呼叫時 proprioception 完全相同，符合預期。

偏低從哪裡來（探索性，`aggdiag_negctl_M4.csv`、`aggdiag_negctl_M4_extra.csv`）：同一批打亂標籤的模型，改用其他方式把逐次分數匯總成 episode 分數：

| 匯總方式 | 3 個 seed | 另外 10 個 seed |
|---|---|---|
| running max（預先約定） | 0.471 [0.442, 0.498] | 0.474 [0.455, 0.494] |
| 逐次平均 | 0.488 [0.458, 0.518] | 0.502 [0.477, 0.526] |
| 第 0 次呼叫 | 0.481 [0.448, 0.514] | 0.489 [0.459, 0.518] |
| 第 c−1 次呼叫 | 0.493 [0.462, 0.526] | 0.518 [0.496, 0.543] |
| 第 1 到 c−1 次呼叫的最大值 | 0.478 [0.449, 0.508] | 0.484 [0.463, 0.506] |
| 逐次標準差（sd over calls） | 0.496 [0.469, 0.525] | 0.474 [0.457, 0.492] |

（本表在查核後補上最後兩列，並修正兩個重複捨入的數字：10 個 seed 的逐次平均上界 0.526、第 0 次呼叫 0.489 [0.459, 0.518]，直接由 `aggdiag_*.csv` 的原始值捨入一次。）

running max 在兩組 seed 都排除 0.5；逐次標準差在 10 個 seed 也排除 0.5；其他匯總方式的點估計也多半低於 0.5。所以偏低不只來自 running max。獨立查核（`docs/experiments/05_audit/w2_rq3_pipeline.md` 第 4 節）把輸入本身的變化當分數，發現同一場景中成功的試驗，前 13 次呼叫的 Action Chunk 變化較大（標準化 A 的逐次標準差加總：Same-scene AUROC 0.382 [0.336, 0.431]）。較合理的說法是：偏低與成功試驗前段動作變化較大有關；沒有標籤資訊的模型，輸出仍隨輸入起伏；running max 讓這個偏移更明顯（3 個 seed：running max 0.471，逐次平均 0.488）。

後續：這個發現促成預先約定的更動紀錄 1（2026-12-16，在任何影像組別訓練之前）：通過標準改為「區間下界不高於 0.5」，並新增「打亂標籤後 M7 − M6 的區間包含 0」。M6、M7 的 Negative Control 結果見 [`results.md`](results.md) 第 3 節。

## 6. 自我測試與資料檢查

`complementarity/scripts/rq3_selftest.py`，合成資料（1,200 筆 episode，200 個場景，10 個任務），CPU 約 90 秒。結果：全部通過（`selftest.json`）。

| 測試 | 內容 | 結果 |
|---|---|---|
| planted | 在 A、P 或「第 3 次以後的影像」（V₀ 看不到）植入訊號。看得到的組別要求 AUROC ≥ 0.80，看不到的 ≤ 0.70；LSTM 與 LR 都測 | 通過。影像訊號由 M3、M5、M7 找到（LSTM 0.87–0.94），M6 沒有找到（0.55），符合 M6 只看 V₀ 的設計 |
| no_test | 測試場景輸入設為 NaN 後擬合：參數、統計量、驗證損失皆為有限值；訓練集混入測試場景會被拒絕；未隱藏的測試標籤會被拒絕 | 通過 |
| m6_m7 | M6、M7 的欄位、輸入維度、state dict 形狀、參數量（954,241）完全相同 | 通過 |
| one_call | 只有一次呼叫的 episode，各組的摘要特徵為有限值，全距為 0 | 通過 |
| shuffle | 打亂標籤保持各任務失敗數、測試標籤仍隱藏、可重現 | 通過 |
| swap | 每個 donor 都在同場景、屬於 E、不是自己、cutoff 內的呼叫數不少於 receiver；可重現；不同 repeat 不同 | 通過 |

資料檢查（`dataset_check.json`，全部通過）：

| 項目 | 結果 |
|---|---|
| 來源 | campaign1_valid 1,000 筆、campaign2_valid 2,000 筆（只用這兩個 valid 目錄的 `episodes.jsonl`） |
| 形狀 | A (3000, 25, 350) float16，P (3000, 25, 8)；最多存 25 次呼叫，不足補 0 |
| 每筆的呼叫數 | 最少 15 次（所以 c = 13 時每筆都有 13 次呼叫） |
| 被執行的列 | campaign `meta.json` 的 `row_layout` 第 0 列為 "requested instruction, noise eps0 (EXECUTED)"；與 `action` 陣列逐步比對最大差 4.9e-4（容許 1e-3，float16 捨入）；其他 5 列的最大差中最小者為 0.063；沒有任何 episode 是別列比第 0 列更接近 |
| 標籤 | `episodes.jsonl` 的 success 與 `episodes.csv` 的 fail 完全相反；n_calls、T 一致；`call_t` 每 10 步一次 |
| NaN | 無 |

## 7. 影像路徑 dry run（合成特徵，不是結果）

為了證明影像組別可以直接執行，用**隨機產生的合成影像特徵**（檔名含 `SYNTHETIC`，放在獨立的 scratch 目錄，跑完已刪除）完整跑過一次。範圍是 M3、M5、M6、M7 × LSTM 與 LR × 5 折 × 1 seed × 4 個格點，每個模型 3 個 epoch。接著依序完成：產生分數檔、M7 − M6 差值、M7 的 Visual Swap（20 次）、刪除未選中的權重。每一步都正常結束，re-score 的原始分數與存檔分數最大差 1.2e-7（小於同分容許值 1e-6）。合成數字沒有意義，不列出。

觀察到的資源需求：影像組 LSTM worker 每個約佔 0.8–1.5 GB GPU 記憶體、2.5 GB 主記憶體；影像組 LR 每個模型約 25 秒（單執行緒 CPU）。

## 8. Visual Swap 的規則（給 W5b）

預先約定 5.4：固定已訓練的 M7，測試時把每個測試 episode 的 V₁:ₜ 換成同場景另一個 E 重複試驗的 V₁:ₜ，A、P、V₀ 不變，重複 20 次，報 AUROC 的變化與區間。補充決定如下：

- **Donor 的選法**：在同一場景、屬於 E、不是自己的重複試驗中，只考慮 cutoff 內呼叫數 `min(n_calls, c)` 不少於 receiver 的那些，從中均勻抽一個。不看成敗。亂數 `default_rng([20261216, repeat])`，repeat = 0–19，receiver 依 episode 順序處理。
- 因為 donor 至少一樣長，不需要截斷或補值。配對中的 episode 都有至少 c 次呼叫（失敗的一律跑滿 50 次，成功的要 `n_calls ≥ c` 才進配對），所以配對中的 receiver 一定換到完整的序列。
- 沒有合格 donor 的 receiver 保留自己的序列，並計數（`n_without_donor`）。dry run 在 c = 13 時為 0。
- 每個 fold、seed 都用依驗證損失選出的那個格點模型。
- 第 0 次呼叫：W5a 的程式原本把 Vt 欄位第 0 次呼叫的畫面也換掉。預先約定換的是 V₁:ₜ，所以 W5b 在任何影像結果產生之前把它改成**第 0 次呼叫保留自己的畫面**，只換第 1 到 c−1 次（`rq3_train.DevData.inputs`、`rq3_data._slot_source`，自我測試 `swap` 檢查）。
- 輸出：每次 repeat 的 AUROC 變化（swap 後 − 原始，同一模型、同一配對），以及 20 次平均後的逐對差值的 bootstrap 區間（`swap_<run>_lstm_M7.csv`），另有各 repeat 的數值（`..._repeats.csv`）。

## 9. 方法細節與補充決定

依預先約定 5.1–5.3 實作；以下是預先約定沒有寫明、在這裡補上的細節：

| 項目 | 決定 |
|---|---|
| A | `chunks_env[:, 0]`（50 × 7，env 空間，float16 原值），攤平成 350 維。只有前 10 步被執行，但輸入是整個 chunk（與預先約定的定義相同） |
| P | `call_state`（8 維） |
| 共用輸入 | LSTM：任務 one-hot（10）與呼叫序號 ÷ 50 |
| 驗證場景 | 每個 fold 的非測試場景中，各任務取 `round(0.2 × 場景數)` 個，`default_rng([20261215, fold])`；所有組別、Probe、cutoff、seed 共用。不沿用 RQ1 的驗證部分。存於 `$COMP_WORK/rq3/splits.json` |
| 標準化 | 每個欄位各維度的平均與標準差，只用**訓練場景**（不含驗證場景）中 cutoff 內的有效呼叫計算；標準差下限 1e-6；存在模型的 buffer 中 |
| 投影 | 每個欄位一個線性層到 64 維，加 dropout 0.1，不加非線性（照預先約定字面） |
| 損失 | 每個 batch 對有效呼叫取平均的 BCE；驗證損失是所有驗證有效呼叫的平均 |
| Weight decay | `torch.optim.Adam` 的 `weight_decay`（L2 項，不是 AdamW） |
| 早停 | 驗證損失 patience 10，保留最佳 epoch 的權重 |
| 初始化 seed | `1000003 × (seed + 1) + 1009 × fold + c`；同一 (seed, fold, c) 下所有組別與格點相同 |
| 數值 | 關閉 TF32；float32 |
| LR 摘要 | 每個欄位在第 0 到 `min(L, c) − 1` 次呼叫上取平均、最後一次、全距（max − min）。標準化後做 PCA（whiten，每個欄位最多 32 個成分），兩者都只用訓練場景擬合；加上任務 one-hot；C ∈ {0.001, 0.01, 0.1, 1, 10}，依驗證場景的 log loss 挑選；只在訓練場景上擬合，不併入驗證場景重訓 |
| LR 不放呼叫序號 | 固定長度摘要沒有「當下的呼叫」。若放入「最後一次呼叫的序號」，會直接編碼 episode 長度（提早成功），所以不放 |
| LR 的 seed | lbfgs 與 full-SVD PCA 沒有隨機性，只跑一次（記為 seed 0），不是三個 |
| LR 的分數 | 每個 episode 一個機率，沒有逐次輸出，因此沒有 running max |
| LR 的訓練資料 | c = 25 時，提早成功的 episode 的摘要涵蓋到它結束為止（預先約定：「提早結束的 episode 貢獻它有的呼叫」）。測試配對中所有 episode 都至少有 c 次呼叫，所以不影響評估 |
| 同分 | 學習式分數一律 `|差| ≤ 1e-6`，LR 也一樣 |

**偏離與事後加做的分析（須標示）**：

1. Negative Control 這裡用 M4 跑（任務要求的機制測試）。預先約定指定的是 M7，由 W5b 執行。
2. 事後加做（探索性）：10 個額外的打亂 seed（`negctl_M4_extra`），以及其他匯總方式的分析（`aggdiag_*.csv`）。這兩項都是看到 Negative Control 偏低之後才決定的，不改變任何預先約定的數字。
3. LR 只有一次執行（見上表）。
4. Visual Swap 原本也換掉 Vt 第 0 次呼叫的畫面，與預先約定的 V₁:ₜ 不符（查核第 9 節第 6 點）。W5b 已在任何影像結果產生之前改正（第 8 節）；W5b 的 swap 結果都是改正後的版本。

## 10. 分數檔格式（給後續分析：Visual Swap、稽核、Score Fusion）

`$COMP_WORK/rq3/scores/<run>/<probe>-<group>-c<c>.npz`，probe = `lstm` 或 `lr`。目前有 `main`（M1、M2、M4 × 兩種 Probe × c = 13、25）、`negctl_M4`、`negctl_M4_extra`。

| 欄位 | 形狀 | 內容 |
|---|---|---|
| `keys` | (3000,) | `episodes.csv` 的 key，依 `episodes.csv` 列順序 |
| `test_fold` | (3000,) | 0–4，該 episode 所在的測試折 |
| `seeds` | (S,) | LSTM 為 0, 1, 2；LR 為 0 |
| `score` | (S, 3000) | 每個 episode 由其測試折模型給出的 cutoff 分數（LSTM 為逐次 sigmoid 在第 0 到 `min(c, L) − 1` 次的最大值） |
| `score_allfolds` | (5, S, 3000) | 每個 fold 的模型對全部 episode 的同一種分數（可做驗證部分的百分位校準） |
| `part` | (5, 3000) | 各 fold 模型下每個 episode 的角色：0 train、1 val、2 test |
| `percall_allfolds` | (5, S, 3000, c) | 逐次分數，episode 沒有的呼叫為 NaN（只有 LSTM） |
| `config`、`val_loss` | (5, S) | 選中的格點與其驗證損失 |

同名的 `.csv` 是長格式的測試分數（key, test_fold, seed, score），`.meta.json` 是每個 (fold, seed) 四個格點的驗證損失、訓練時間與 epoch 數。評估範例：

```python
import numpy as np
from comp import pairs as CP
z = np.load(f"{COMP_WORK}/rq3/scores/main/lstm-M1-c13.npz")
seeds = [dict(zip(z["keys"], z["score"][s])) for s in range(len(z["seeds"]))]
CP.evaluate_new(seeds, 13, tol=1e-6)
```

訓練好的模型：`$COMP_WORK/rq3/runs/<run>/models/<probe>-<group>-c<c>-f<fold>-s<seed>-<cfg>.npz`，內含 meta、逐次分數、part，以及資料順序的指紋 `keys_sha`。被選中的模型另有 `.pt`（LSTM 權重與標準化統計）或 `.pkl`（LR）；未選中的權重已用 `prune` 刪除。

## 11. 下一步：W5b 如何執行影像組別

**已執行（W5b）**：實際使用的指令、結果與判讀見 [`results.md`](results.md)。與下面的草稿不同之處：Negative Control 依更動紀錄 1 同時訓練 M6 與 M7（run `negctl_M6M7`），另做 M6 的 Visual Swap 對照；**沒有執行 `prune`**（模型檔全部保留給稽核）。

在 server 上 `source <mirror>/complementarity/env.sh`。每次 GPU 工作前，先在本機跑 `bash complementarity/tools/gpu_status.sh 6000`，並 export 它 PICK 的 `CUDA_VISIBLE_DEVICES`。超過五分鐘的工作放進 tmux（名稱以 `comp-` 開頭），輸出導向 `$COMP_WORK/logs/`。

```bash
P="nice -n 10 $COMP_PY -B"
O=$COMP_WORK/out/03_rq3_vision          # 自訂的輸出子目錄
# 1) 影像特徵 -> $COMP_WORK/rq3/vis_dinov3_vitb16.npy（約 460 MB；缺任何一筆就拒絕建立）
$P complementarity/scripts/rq3_build_dataset.py feats --tag dinov3_vitb16 --out-json $O/vis_check.json
# 2) 訓練 M3、M5、M6、M7（LSTM + LR，c = 13、25）。估計：LSTM 每個 3–10 s、LR 每個約 25 s，4 個 worker 約 20–30 分鐘
$P complementarity/scripts/rq3_run.py train --run main --groups M3,M5,M6,M7 --probes lstm,lr --cutoffs 13,25 --feats dinov3_vitb16 --plan
$P complementarity/scripts/rq3_run.py train --run main --groups M3,M5,M6,M7 --probes lstm,lr --cutoffs 13,25 --feats dinov3_vitb16 --workers 4
# 3) 預先約定的 Negative Control（M7，c = 13，五折、三個 seed）
$P complementarity/scripts/rq3_run.py train --run negctl_M7 --groups M7 --probes lstm --cutoffs 13 --shuffle-labels --feats dinov3_vitb16 --workers 4
# 4) Visual Swap（M7，20 次）
$P complementarity/scripts/rq3_run.py swap --run main --group M7 --probe lstm --cutoffs 13,25 --feats dinov3_vitb16
# 5) 評估：M7 - M6（LSTM、c = 13）是主要比較 ΔVision，判讀規則由 W5b 依預先約定第 7 節套用；其餘為次要
$P complementarity/scripts/rq3_eval.py report --run main --groups M1,M2,M3,M4,M5,M6,M7 --probes lstm,lr --cutoffs 13,25 \
   --contrasts M7-M6,M5-M1,M4-M1,M1-stac_single,M1-actprobe_full --label see_prereg_5.4 --out $O
$P complementarity/scripts/rq3_eval.py report --run negctl_M7 --groups M7 --probes lstm --cutoffs 13 --label negative_control --reference "" --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run negctl_M7 --groups M7 --cutoffs 13 --out $O       # 探索性脈絡
$P complementarity/scripts/rq3_eval.py swap --run main --group M7 --probe lstm --cutoffs 13,25 --out $O
# 6) 刪除未選中的權重（Swap 之後再做；被選中的 M7 權重要保留）
$P complementarity/scripts/rq3_eval.py prune --run main
$P complementarity/scripts/rq3_eval.py prune --run negctl_M7
# 7) 延遲（監控器本身）
$P complementarity/scripts/rq3_run.py latency --groups M4,M7 --out-json $O/latency.json
```

注意：

- 同一個 run 目錄會檢查「是否打亂標籤」與「影像特徵檔」是否一致（`runs/<run>/run.json`），避免混用；要換設定就換 `--run`。
- 主要比較 ΔVision 用 `contrasts_main.csv` 中 `probe = lstm, contrast = M7 - M6, c = 13` 那一列（`init_lo`、`init_hi`、`init_lo_975`、`init_hi_975`）。
- 磁碟：`$COMP_WORK/rq3` 目前 495 MB。影像組的權重在 prune 之前約 1.8 GB，加上特徵快取 460 MB，峰值約 3 GB，仍在 5 GB 預算內。
- 任何工作都可以中斷後續跑：已完成的模型會被跳過。在 `$COMP_WORK/rq3/runs/<run>/STOP`、`$COMP_WORK/rq3/STOP` 或 `$COMP_WORK/STOP` 建檔，各 worker 會在做完手上的模型後停止。
- worker 的 BLAS 與 OpenMP 執行緒數受 `--threads` 限制（預設 1）。PCA 與 LR 若沒有這個限制，會吃掉整台共用機器的核心（見「問題紀錄」）。

## 12. 如何重跑本文件的全部數字

```bash
P="nice -n 10 $COMP_PY -B"; O=$COMP_WORK/out/03_rq3_novision
$P complementarity/scripts/rq3_build_dataset.py dataset --workers 8 --out-json $O/dataset_check.json
$P complementarity/scripts/rq3_selftest.py --threads 6 --out-json $O/selftest.json
# GPU（先跑 gpu_status.sh）
$P complementarity/scripts/rq3_run.py train --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25 --workers 4
$P complementarity/scripts/rq3_run.py train --run negctl_M4 --groups M4 --probes lstm --cutoffs 13 --shuffle-labels --workers 4
$P complementarity/scripts/rq3_run.py train --run negctl_M4_extra --groups M4 --probes lstm --cutoffs 13 --seeds 3,4,5,6,7,8,9,10,11,12 --shuffle-labels --workers 4
$P complementarity/scripts/rq3_eval.py report --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25 --contrasts M4-M1,M1-stac_single,M1-actprobe_full --label secondary --out $O
$P complementarity/scripts/rq3_eval.py report --run negctl_M4 --groups M4 --probes lstm --cutoffs 13 --label negative_control --reference "" --out $O
$P complementarity/scripts/rq3_eval.py report --run negctl_M4_extra --groups M4 --probes lstm --cutoffs 13 --seeds 3,4,5,6,7,8,9,10,11,12 --label exploratory_negative_control_extra_seeds --reference "" --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run main --groups M1,M2,M4 --cutoffs 13,25 --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run negctl_M4 --groups M4 --cutoffs 13 --out $O
$P complementarity/scripts/rq3_eval.py aggdiag --run negctl_M4_extra --groups M4 --cutoffs 13 --seeds 3,4,5,6,7,8,9,10,11,12 --out $O
$P complementarity/scripts/rq3_run.py latency --cpu --threads 1 --groups M4,M7 --out-json $O/latency_cpu_1thread.json
$P complementarity/scripts/rq3_run.py latency --groups M4,M7 --out-json $O/latency_gpu_and_cpu_serverB.json
# 本機：bash complementarity/tools/fetch_results.sh 03_rq3_novision
```

在同一張 GPU 上重訓，分數與存檔逐位元相同（獨立查核在 worker 用的同一張 GPU 上重訓兩次確認，`docs/experiments/05_audit/w2_rq3_pipeline.md` 第 6 節）。換成不同裝置（例如 CPU）會有浮點差異（查核：測試分數平均差 0.004–0.025），AUROC 可能在第三位小數上不同；分數檔與結果表以這次的執行為準。

## 13. 延遲

只算監控器本身，不含影像編碼器（影像編碼器的延遲見 `docs/experiments/01_rendering/encoder.md`）。一次 Policy Call，batch 1，LSTM 狀態沿用前一次；先暖機 50 次，再量 200 次，取中位數；權重為隨機值（延遲與權重數值無關）。單位為毫秒。

| 組別 | 參數量 | GPU：RTX 3090（server B，GPU 1） | CPU：server B，1 執行緒（單獨量測） | CPU：同一台，與 GPU 量測同一次執行 |
|---|---|---|---|---|
| M4 | 429,825 | 0.160 | 0.183 | 0.445 |
| M7 | 954,241 | 0.196 | 0.501 | 0.325 |

來源：GPU 與第三欄來自 `latency_gpu_and_cpu_serverB.json`；第二欄來自 `latency_cpu_1thread.json`。server B 的 CPU 是 Intel Core i9-12900KF（JSON 中只記為 `x86_64`；型號記錄在 `complementarity/results/03_rq3_vision/run_facts.json`）。CPU 的兩次量測相差到 2 倍左右，順序也不一致，反映共用機器當下的負載，所以只能說「CPU 上不到 1 ms」。

## 問題紀錄

- 第一次啟動 dry run 時，PCA 與 LR 的 BLAS 執行緒沒有被限制，在 server D 上每個 worker 大約用了 9 個核心，持續約 4 分鐘。發現後立刻停掉（只停自己的程序），之後所有腳本都在載入 numpy 之前限制執行緒數。正式訓練（server B）中 30 個 LR 模型是在修正前跑的，當時那台機器的負載很低（24 核中約 4–10）。修正不改變任何數字。
- `$COMP_WORK/rq3` 使用 495 MB（預算 5 GB）。
