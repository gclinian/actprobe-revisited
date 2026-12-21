# Gated Fusion 補充實驗（凍結後追加，探索性）

**地位：凍結後追加的探索性補充（exploratory supplement added after the freeze）。** 本實驗在 V4 的凍結時間（2026-12-21 18:00）之後才開始，是 RQ4 的補充。設定、比較、負對照與讀法都事先寫在 [`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md)（2026-12-21 21:48，早於任何程式與數字），執行紀錄在它的第 11 節。先前各階段的數字與結論都不變；V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不變；本實驗不與 E1、E2 合併下結論。

**從這裡開始讀**：一頁摘要 [`summary_zh.md`](../../../complementarity/results/gated_fusion/summary_zh.md)；兩張結果表 [`tables_zh.md`](../../../complementarity/results/gated_fusion/tables_zh.md)；結果資料夾的說明（環境、指令、版本、續跑）[`README.md`](../../../complementarity/results/gated_fusion/README.md)。

（本文件寫於 2026-12-21 23:00，台北時間。AUROC 與差值都 ×100、保留一位小數，各自由未四捨五入的值四捨五入一次；方括號是 95% percentile 區間。）

## 1. 問題與設計

三組 LSTM 監控器看相同的動作（A，每次 Policy 呼叫的 50 × 7 動作序列）、手臂狀態（P，8 維）、任務與時間資訊，在 c = 25 各自從頭訓練；差別只在兩個影像欄位放什麼（凍結的 DINOv3 ViT-B/16 特徵，外部與腕部相機，3,072 維）。

| 組別 | 第一個影像欄位 | 第二個影像欄位 | 情境 |
|---|---|---|---|
| GF4 | 固定為零 | 固定為零 | 全程看不到畫面 |
| GF6 | 初始畫面 V0 | 重複初始畫面 V0 | 只看過起點 |
| GF7 | 初始畫面 V0 | 當下畫面 Vt | 途中持續看畫面 |

比較都是「前者 − 後者」：C1 = GF7 − GF6 是**主比較**；C2 = GF7 − GF4、C3 = GF6 − GF4 是探索性比較；D1 = GF7 − M4、D2 = GF7 − M7、D3 = GF6 − M6、D4 = (GF7 − GF6) − (M7 − M6)、D5 = GF4 − M4 只描述（M4、M6、M7 是第一階段的模型）。

### 架構（計畫第 3 節）

```text
zA, zP, zV0, zVt = dropout(Linear_s((x_s − μ_s) / σ_s))      # 各自投影到 64 維，dropout 0.1
u  = concat(zA, zP)                                          # dropout 之後的值
g0 = sigmoid(gate0(u))                                       # Linear(128, 64)
gt = sigmoid(gatet(u))                                       # Linear(128, 64)
v0 = g0 * zV0 ;  vt = gt * zVt                               # 逐元素相乘
x  = concat(zA, zP, v0, vt, task_onehot_10, call_index / 50) # 267 維
logit = Linear(LSTM_256(x))                                  # 單層單向
```

`GatedMonitorLSTM`（[`comp/gf.py`](../../../complementarity/src/comp/gf.py)）繼承第一階段的 `MonitorLSTM`，只改 `embed`。兩個 gate 在原有模組之後才建立，所以同一個 torch seed 下，原有參數的初始值與 M6、M7 相同（測試 6b 確認）。

### 參數量

| 模型 | 參數量 | LSTM 輸入寬度 | 說明 |
|---|---|---|---|
| GF4、GF6、GF7 | 970,753 | 267 | 三組形狀相同（`fits.csv` 的 `n_params`，540 次都是這個值） |
| M6、M7（第一階段） | 954,241 | 267 | 少兩個 gate：2 × (128 × 64 + 64) = 16,512 |
| M4（第一階段） | 429,825 | 139 | 沒有影像投影，LSTM 輸入少 128 維 |

（M4、M6、M7 的參數量是用 `comp.rq3_models.MonitorLSTM` 與 `rq3_data.slot_dims` 在 server D 的 CPU 上建模型數出來的；M6、M7 與 GF 的值也記在 [`gf_code_train.md`](../05_audit/gf_code_train.md) 第 3 節。）

**GF4 是什麼。** GF4 用與 GF6、GF7 相同形狀的模型，但只讀取並標準化 A、P；兩個影像輸入在投影之後直接是零向量，不讀影像、不用影像的統計量，也不計算 gate。**為什麼有效容量較小。** 兩個影像投影（2 × 196,672 個參數）與兩個 gate（16,512 個）不在計算圖裡，沒有梯度，訓練前後逐位元不變（測試 6c）；LSTM 中接到那 128 個恆為零的輸入維度的權重也不影響輸出。依形狀推算，影響 GF4 輸出的參數是 A、P 投影、LSTM 中對應非零輸入的權重與輸出層，共 429,825 個，與 M4 的參數量相同；GF6、GF7 則用到全部 970,753 個。所以 C2、C3 同時混有「有沒有影像」與「容量不同」兩件事。

### 訓練與評估（計畫第 4、7 節）

- 5 折場景切分（每折 train / validation / test = 1,920 / 480 / 600），training seed 0、1、2，四格設定（學習率 {0.001, 0.0003} × weight decay {0.0001, 0.01}）；Adam、batch 64、最多 100 個 epoch、patience 10，保留 validation BCE 最低的 epoch。
- 標籤：`true`、`perm`（任務內置換）、`bern`（依失敗率抽 Bernoulli）；同一個（fold、seed）的三組共用同一套標籤。
- 選模：每個（標籤、組別、fold、seed）取 validation loss 最低的一格。Test 不參與選模。
- 分數：呼叫 0–24 的 sigmoid 最大值，OOF；同場景 AUROC 用 815 對（151 個場景、10 個任務），先逐對平均三個 seed 的得分再對配對平均；任務內以場景為單位重抽 2,000 次，所有比較共用同一組權重。

## 2. 執行了什麼

| 時間（2026-12-21，台北） | 內容 |
|---|---|
| 21:48 | 計畫寫定（`95870dd`） |
| 21:52 | 訓練端與評估端由兩個 agent 各自實作 |
| 22:04–22:08 | 評估端自我測試、訓練端單元測試、開工前檢查、試跑（server D） |
| 22:10–22:36 | 兩邊的獨立程式查核，第一輪都未通過，修正後第二輪通過（第 7 節） |
| 22:38:49–22:45:43 | 正式訓練 `gf25_v1`：540 次全部完成，沒有重啟、沒有錯誤 |
| 22:51:52–22:51:55 | 正式評估，只執行一次（commit `40ce400`） |

- **裝置**：540 次全部在 server D 的一張 NVIDIA GeForce RTX 4090（3 個 worker 共用），同一份程式（commit `fc11153`）、torch 2.10.0+cu128。`train_time_s` 合計 1092.7 秒（true 332.1 秒、perm 382.7 秒、bern 377.9 秒）。
- **次數**：3 組 × 5 折 × 3 seeds × 4 格 = 180 次（true），perm、bern 各 180 次，合計 540 次；選出 135 個模型。
- **選模：每格設定被選中的次數**（[`selected.csv`](../../../complementarity/results/gated_fusion/selected.csv)；135 個模型中沒有 validation loss 同值的情形）：

| 標籤 | 組別 | lr0.001_wd0.0001 | lr0.001_wd0.01 | lr0.0003_wd0.0001 | lr0.0003_wd0.01 |
|---|---|---|---|---|---|
| true | GF4 | 11 | 0 | 4 | 0 |
| true | GF6 | 5 | 1 | 8 | 1 |
| true | GF7 | 7 | 1 | 5 | 2 |
| perm | GF4 | 6 | 6 | 2 | 1 |
| perm | GF6 | 9 | 4 | 0 | 2 |
| perm | GF7 | 3 | 7 | 3 | 2 |
| bern | GF4 | 7 | 6 | 0 | 2 |
| bern | GF6 | 6 | 1 | 1 | 7 |
| bern | GF7 | 5 | 5 | 2 | 3 |
| 合計 | | 59 | 31 | 25 | 20 |

- **最佳 epoch（0 起算）**：135 個入選模型的最佳 epoch 在 0–27、執行的 epoch 數在 11–38；540 次全部是 0–40 與 11–51。

| 標籤 | 組別 | 最佳 epoch（最小 / 中位數 / 最大） | 最佳 epoch 為 0 的模型 | 執行的 epoch 數（最小 / 中位數 / 最大） |
|---|---|---|---|---|
| true | GF4 | 4 / 7 / 20 | 0 | 15 / 18 / 31 |
| true | GF6 | 0 / 1 / 8 | 2 | 11 / 12 / 19 |
| true | GF7 | 0 / 2 / 8 | 1 | 11 / 13 / 19 |
| perm | GF4 | 2 / 7 / 18 | 0 | 13 / 18 / 29 |
| perm | GF6 | 1 / 6 / 25 | 0 | 12 / 17 / 36 |
| perm | GF7 | 0 / 7 / 19 | 1 | 11 / 18 / 30 |
| bern | GF4 | 1 / 9 / 27 | 0 | 12 / 20 / 38 |
| bern | GF6 | 0 / 5 / 22 | 1 | 11 / 16 / 33 |
| bern | GF7 | 0 / 8 / 22 | 1 | 11 / 19 / 33 |

true 標籤下，GF6、GF7 的入選模型很早就到達最低的 validation loss（中位數 1 與 2），GF4 的中位數是 7。這只是對訓練過程的描述，沒有用在任何決定上。

- **gate 的統計**（true 標籤的 15 個入選模型，validation 的有效呼叫；只描述訓練，不是影像重要性的因果證據）：

| 組別 | gate | 15 個模型平均值的平均 | 平均值的範圍 | 最小值 | 最大值 |
|---|---|---|---|---|---|
| GF6 | g0（V0 欄） | 0.498 | [0.483, 0.506] | 0.0048 | 0.9987 |
| GF6 | gt（Vt 欄） | 0.499 | [0.484, 0.506] | 0.0032 | 0.9976 |
| GF7 | g0（V0 欄） | 0.496 | [0.484, 0.506] | 0.0013 | 0.9987 |
| GF7 | gt（Vt 欄） | 0.503 | [0.494, 0.513] | 0.00023 | 0.9996 |

GF6 與 GF7 各有 180 次訓練（三種標籤合計）；兩組的兩個 gate 的權重在 180 / 180 次中都有改變（`checks.json` 的 `counts.gate_changed_true`）。GF4 不計算 gate。

## 3. 結果

### 表 1　三組的同場景 AUROC（×100）

| 組別 | 兩個影像欄位 | true | perm（置換標籤） | bern（Bernoulli 標籤） |
|---|---|---|---|---|
| GF4 | 無（兩欄為零） | 71.9 [67.4, 76.0] | 48.1 [44.8, 51.5] | 53.9 [50.5, 57.4] |
| GF6 | V0、V0 | 63.8 [59.5, 68.2] | 46.2 [42.2, 50.1] | 52.9 [49.2, 56.4] |
| GF7 | V0、Vt | 68.6 [63.9, 73.0] | 50.7 [47.0, 54.7] | 52.5 [48.9, 56.2] |
| M4（第一階段，僅描述） | 無影像（A + P） | 69.6 [64.9, 74.0] | — | — |
| M6（第一階段，僅描述） | V0、V0 | 63.1 [58.8, 67.6] | — | — |
| M7（第一階段，僅描述） | V0、Vt | 66.4 [61.6, 71.0] | — | — |

### 表 2　比較（差值，點）

| 代號 | 比較 | 標籤 | 地位 | 差值 [95% 區間] | 水準條件 | 差值條件 | 負對照 | 判讀 |
|---|---|---|---|---|---|---|---|---|
| C1 | GF7 − GF6 | true | 主比較 | 4.8 [0.4, 8.7] | 成立 | 成立 | 成立 | 高於 |
| C2 | GF7 − GF4 | true | 探索性 | -3.3 [-7.3, 0.6] | 成立 | 成立 | 成立 | 無法區分 |
| C3 | GF6 − GF4 | true | 探索性 | -8.0 [-12.0, -3.9] | 成立 | 成立 | 成立 | 低於 |
| C1 | GF7 − GF6 | perm | 對照 | 4.5 [-0.3, 9.3] |  |  |  | 對照 |
| C2 | GF7 − GF4 | perm | 對照 | 2.6 [-2.0, 7.5] |  |  |  | 對照 |
| C3 | GF6 − GF4 | perm | 對照 | -1.9 [-5.9, 2.5] |  |  |  | 對照 |
| C1 | GF7 − GF6 | bern | 對照 | -0.4 [-4.6, 3.9] |  |  |  | 對照 |
| C2 | GF7 − GF4 | bern | 對照 | -1.5 [-6.4, 3.5] |  |  |  | 對照 |
| C3 | GF6 − GF4 | bern | 對照 | -1.1 [-5.3, 3.0] |  |  |  | 對照 |
| D1 | GF7 − M4 | true | 只描述 | -1.0 [-5.3, 3.0] |  |  |  | 僅描述 |
| D2 | GF7 − M7 | true | 只描述 | 2.2 [0.2, 4.1] |  |  |  | 僅描述 |
| D3 | GF6 − M6 | true | 只描述 | 0.7 [-1.9, 3.3] |  |  |  | 僅描述 |
| D4 | (GF7 − GF6) − (M7 − M6) | true | 只描述 | 1.5 [-1.6, 4.6] |  |  |  | 僅描述 |
| D5 | GF4 − M4 | true | 只描述 | 2.3 [0.5, 4.1] |  |  |  | 僅描述 |

### 各 seed 的值（只作描述）

各 seed 的同場景 AUROC（`metrics.csv` 的 `seed0`–`seed2` 與 `sd_seeds`）：

| 標籤 | 組別 | seed 0 | seed 1 | seed 2 | 三個 seed 的標準差（`sd_seeds`） |
|---|---|---|---|---|---|
| true | GF4 | 69.9 | 72.3 | 73.4 | 1.8 |
| true | GF6 | 62.9 | 63.8 | 64.8 | 1.0 |
| true | GF7 | 69.2 | 68.2 | 68.3 | 0.5 |
| perm | GF4 | 45.3 | 48.3 | 50.7 | 2.7 |
| perm | GF6 | 44.0 | 49.8 | 44.8 | 3.1 |
| perm | GF7 | 47.1 | 51.8 | 53.3 | 3.2 |
| bern | GF4 | 56.3 | 53.4 | 52.1 | 2.1 |
| bern | GF6 | 53.3 | 54.1 | 51.2 | 1.5 |
| bern | GF7 | 53.1 | 53.0 | 51.3 | 1.0 |
| true | M4（第一階段） | 67.7 | 70.1 | 70.9 | 1.7 |
| true | M6（第一階段） | 62.9 | 63.6 | 62.9 | 0.4 |
| true | M7（第一階段） | 66.9 | 66.6 | 65.8 | 0.6 |

各 seed 的差值（同一個 seed 的兩組相減；D4 省略）：

| 代號 | 標籤 | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| C1（GF7 − GF6） | true | 6.3 | 4.4 | 3.6 |
| C1（GF7 − GF6） | perm | 3.1 | 2.1 | 8.5 |
| C1（GF7 − GF6） | bern | -0.2 | -1.1 | 0.1 |
| C2（GF7 − GF4） | true | -0.7 | -4.0 | -5.0 |
| C2（GF7 − GF4） | perm | 1.8 | 3.5 | 2.6 |
| C2（GF7 − GF4） | bern | -3.3 | -0.4 | -0.9 |
| C3（GF6 − GF4） | true | -7.1 | -8.5 | -8.6 |
| C3（GF6 − GF4） | perm | -1.2 | 1.4 | -5.9 |
| C3（GF6 − GF4） | bern | -3.1 | 0.7 | -0.9 |
| D1（GF7 − M4） | true | 1.5 | -1.8 | -2.6 |
| D2（GF7 − M7） | true | 2.3 | 1.6 | 2.6 |
| D3（GF6 − M6） | true | -0.1 | 0.2 | 1.8 |
| D5（GF4 − M4） | true | 2.2 | 2.2 | 2.5 |

true 標籤下，C1 在三個 seed 都是正值，C3 在三個 seed 都是負值，C2 三個都是負值但大小不一。各 seed 沒有自己的區間，只作描述。

### 各任務（只作描述）

每個任務的平均配對值（即該任務內的同場景 AUROC，[`per_task.csv`](../../../complementarity/results/gated_fusion/per_task.csv)），沒有區間，任務之間的配對數差很多：

| 任務 | 配對 | 場景 | GF4 | GF6 | GF7 | GF7 − GF6 | GF7 − GF4 |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 20 | 4 | 71.7 | 51.7 | 35.0 | -16.7 | -36.7 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | 17 | 5 | 64.7 | 39.2 | 43.1 | 3.9 | -21.6 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | 93 | 19 | 73.1 | 55.2 | 74.2 | 19.0 | 1.1 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 142 | 29 | 54.9 | 53.3 | 47.9 | -5.4 | -7.0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_basket | 143 | 23 | 84.6 | 77.9 | 81.5 | 3.6 | -3.1 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | 140 | 21 | 85.0 | 81.2 | 75.6 | -5.6 | -9.4 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | 71 | 11 | 86.9 | 81.9 | 83.6 | 1.6 | -3.3 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate | 100 | 19 | 69.0 | 55.0 | 74.0 | 19.0 | 5.0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate | 83 | 19 | 51.4 | 42.6 | 61.4 | 18.9 | 10.0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | 6 | 1 | 16.7 | 44.4 | 16.7 | -27.8 | 0.0 |

GF7 − GF6 在 10 個任務中的方向不一致（點估計 6 個為正、4 個為負）；最小的任務只有 6 對、1 個場景。

## 4. 負對照

判定規則（計畫第 7 節，每一項 C 各自判定，用 perm 的結果）：水準條件是該比較的兩組在 perm 之下的區間下界都不高於 50；差值條件是 perm 之下的差值區間包含 0。兩個都成立才可以判讀，否則「暫不判定」。

| 比較 | perm 下第一組的下界 | perm 下第二組的下界 | 水準條件 | perm 差值 [95% 區間] | 差值條件 | 負對照 | true 的判讀 |
|---|---|---|---|---|---|---|---|
| C1（GF7 − GF6） | 47.0 | 42.2 | 成立 | 4.5 [-0.3, 9.3] | 成立 | 成立 | 高於 |
| C2（GF7 − GF4） | 47.0 | 44.8 | 成立 | 2.6 [-2.0, 7.5] | 成立 | 成立 | 無法區分 |
| C3（GF6 − GF4） | 42.2 | 44.8 | 成立 | -1.9 [-5.9, 2.5] | 成立 | 成立 | 低於 |

三項都成立。C1 的 perm 差值區間下界只比 0 低 0.3，而且 perm 之下的點估計與 true 的大小相近；依規則成立，但 perm 只有一組標籤，所以「成立」的份量有限（V4 的診斷顯示同類的對照在不同置換之間變動很大，見 [`12_v4_diagnostics`](../12_v4_diagnostics/README.md)）。

**bern 診斷**：計畫規定只在水準條件未成立時才用 bern 排查；這次三個水準條件都成立，所以沒有用到（`checks.json`：「no level condition fails: the diagnostic is not needed」）。只供參考：

| 組別 | bern AUROC [95% 區間] | perm AUROC [95% 區間] |
|---|---|---|
| GF4 | 53.9 [50.5, 57.4] | 48.1 [44.8, 51.5] |
| GF6 | 52.9 [49.2, 56.4] | 46.2 [42.2, 50.1] |
| GF7 | 52.5 [48.9, 56.2] | 50.7 [47.0, 54.7] |

bern 之下 GF4 的區間下界高於 50。bern 不屬於判定規則，這一點只記錄，不改變任何判定。perm、bern 之下的差值見表 2 的對照列。

## 5. 各比較的讀法

- **C1（主比較）**：GF7 − GF6 = 4.8 [0.4, 8.7]，負對照成立，下界大於 0，**高於**。這只支持：在這個 gate 模型下，更新影像比重複初始影像更有幫助。
- **C2（探索性）**：GF7 − GF4 = -3.3 [-7.3, 0.6]，負對照成立，區間包含 0，**無法區分**。所以不能說有影像的 GF7 勝過無影像的 GF4。
- **C3（探索性）**：GF6 − GF4 = -8.0 [-12.0, -3.9]，負對照成立，上界小於 0，**低於**。只放初始畫面的 GF6 低於 GF4；GF4 的有效容量較小（第 1 節），所以這個差同時混有影像與容量。

不寫「Vision 無用」「影像普遍無用」「模型理解任務」「gate 優於 ReAP」「架構不是原因」；兩個估計值不寫成「相同」；gate 的大小不當作影像重要性的證據。

## 6. 與第一階段模型的描述性比較（僅描述）

| 代號 | 比較 | 標籤 | 地位 | 差值 [95% 區間] | 水準條件 | 差值條件 | 負對照 | 判讀 |
|---|---|---|---|---|---|---|---|---|
| D1 | GF7 − M4 | true | 只描述 | -1.0 [-5.3, 3.0] |  |  |  | 僅描述 |
| D2 | GF7 − M7 | true | 只描述 | 2.2 [0.2, 4.1] |  |  |  | 僅描述 |
| D3 | GF6 − M6 | true | 只描述 | 0.7 [-1.9, 3.3] |  |  |  | 僅描述 |
| D4 | (GF7 − GF6) − (M7 − M6) | true | 只描述 | 1.5 [-1.6, 4.6] |  |  |  | 僅描述 |
| D5 | GF4 − M4 | true | 只描述 | 2.3 [0.5, 4.1] |  |  |  | 僅描述 |

這五列只列估計值與區間，不寫高於、低於或無法區分，理由：

- 參數量不同：GF 三組 970,753 個，M6、M7 954,241 個，M4 429,825 個（第 1 節）。
- LSTM 輸入寬度不同：GF4 是 267（其中 128 維恆為零），M4 是 139。
- 訓練裝置不同：本實驗全部在 RTX 4090；第一階段的 M4、M6、M7 在 server B 的 RTX 3090 上訓練（[`03_rq3/results.md`](../03_rq3/results.md) 的 GPU 說明）。
- 第一階段的模型在本實驗沒有自己的置換標籤對照。

評估程式先在同一組 815 對上重算 M4、M6、M7，與 [`official_table.csv`](../../../complementarity/results/09_phase2_summary/official_table.csv) 的 `A-25-wi-M4`、`A-25-wi-M6`、`A-25-wi-M7` 相差最多 1.1e-16（容許 1e-9），所以 D1–D5 用的是同一批既有分數。

## 7. 檢查

| 檢查 | 結果 | 來源 |
|---|---|---|
| 單元測試（計畫第 6 節；15 項，合成與真實資料，每項另有「必須失敗」的對照） | 全部通過（commit `da0ad50`，CPU） | [`unit_tests.json`](../../../complementarity/results/gated_fusion/unit_tests.json) |
| 開工前的資料檢查（計畫第 2 節；12 項） | 全部通過：3,000 筆、815 對 / 151 個場景 / 10 個任務、兩個資料檔的 sha256 與 V4 的 manifest 相同、切分與場景不重疊 | [`precheck.json`](../../../complementarity/results/gated_fusion/precheck.json) |
| 評估程式的自我測試 | 43 項全部通過（`239fc49`，與正式評估是同一個檔案） | `checks.json` → `completeness_gate.selftest` |
| 訓練端程式查核 [`gf_code_train.md`](../05_audit/gf_code_train.md) | 第一輪未通過：1 項重大（測試 2b 沒有走訓練實際使用的欄位對應，把 GF6 改成讀當下畫面時測試全部仍通過；程式本身是對的，查核者自己的前向計算相差最多 1.4e-7）、4 項次要（gate 輸入沒有測試、.pt 只檢查存在、status 不檢查型號一致、單 worker 時沒有 log）。修正在 `da0ad50`（`gf.py` 沒有改）；第二輪通過，17 種故意改錯的版本全部被測試擋下 | 計畫第 11 節 |
| 評估端程式查核 [`gf_code_eval.md`](../05_audit/gf_code_eval.md) | 第一輪未通過：1 項重大（只在訓練未完成時使用的 `--allow-incomplete` 模式，perm 已完成時仍把 C1–C3 記為暫不判定；正式模式是對的）、3 項次要（兩項自我測試通過的理由不是名稱所說的檢查、重跑保護只看「completed」、分數結構檢查失敗時不寫 gate_report.json）。修正在 `239fc49`；第二輪通過 | 計畫第 11 節 |
| 完整性閘門（讀任何分數之前） | 通過：540 個檔案全在、沒有多餘的檔；一個 code_sha、一個 GPU 型號、一個 commit、一個 torch 版本、一個參數量；45 組（標籤、fold、seed）的標籤各自唯一、perm 與 bern 都不等於 true、與重算相同；切分等於 `make_split` | [`checks.json`](../../../complementarity/results/gated_fusion/checks.json) |
| 配對 | 815 對、151 個場景、10 個任務；失敗端失敗、成功端成功且執行到 c、同一場景、兩端都找得到 | `checks.json` → `pairs` |
| 選模與 OOF | 135 個入選模型由第二份實作重現；9 個（標籤、組別）各 15 個模型，3,000 筆 episode 每個 seed 恰好一個分數 | `checks.json` → `selection`、`oof_coverage` |
| 正式評估 | 只執行一次（`eval_log.txt` 兩行：閘門通過、完成），沒有錯誤、沒有重跑、沒有改程式 | [`eval_log.txt`](../../../complementarity/results/gated_fusion/eval_log.txt) |
| 結果的獨立重算（計畫第 5 節步驟 7）[`gf_results.md`](../05_audit/gf_results.md) | 通過：0 項重大、0 項次要、2 項小意見。用自己的程式從 540 個 fit 檔重算；選模、OOF 分數、配對值、`metrics.csv`、`contrasts.csv` 逐位元相同（`per_task.csv` 差 1.1e-16），判讀相同；135 個入選模型的前向計算與存下的分數相差最多 3.9e-7 | 計畫第 11 節 |
| 結果文字、報告與海報的獨立查核 [`gf_final.md`](../05_audit/gf_final.md) | 通過：0 項重大、5 項次要、6 項細節。213 個巨集與文件中的每個「值 [下界, 上界]」都由未四捨五入的結果表重推，全部相符；次要都是紀錄的缺漏（含報告與海報早於結果查核三分鐘提交），已補上，沒有數字或判讀改變 | 計畫第 11 節 |

## 8. 限制

- 只有一個時點（c = 25）、一個 Policy、一個 benchmark；815 對是固定的測試配對，區間只反映場景的重抽（三個 seed 先逐對平均）。
- perm 只有一組標籤，「負對照成立」的份量有限；C1 的 perm 差值下界只比 0 低 0.3，點估計與 true 相近。
- GF4 的有效容量比 GF6、GF7 小；C2、C3 混有容量的差別。
- 與第一階段模型的比較混有參數量、輸入寬度與訓練裝置的差別，而且沒有自己的對照。
- 各任務的差異很大，配對數也很不平均；各任務的值只作描述。
- 本實驗在凍結之後才開始，只作為 RQ4 的探索性補充。

## 9. 如何重現

指令、版本與續跑方法在 [`complementarity/results/gated_fusion/README.md`](../../../complementarity/results/gated_fusion/README.md) 第 2、3、6 節；不連 server 重算兩張表的方法（五行定義與兩段程式）在同一檔的第 8 節。程式：[`comp/gf.py`](../../../complementarity/src/comp/gf.py)、[`gf_tests.py`](../../../complementarity/scripts/gf_tests.py)、[`gf_run.py`](../../../complementarity/scripts/gf_run.py)、[`gf_eval.py`](../../../complementarity/scripts/gf_eval.py)、[`gf_driver.sh`](../../../complementarity/tools/gf_driver.sh)、[`fetch_gf.sh`](../../../complementarity/tools/fetch_gf.sh)。在同一個 GPU 型號上重訓才能期待逐位元相同；正式評估已經執行過，再跑一次需要 `--rerun-reason`。

## 10. 給組員的人工核對

每一項只需要 repo 內的檔案，幾分鐘可以完成：

1. **從 `by_pair.csv.gz` 重算 C1**：用結果資料夾 README 第 8 節的標準函式庫程式，GF7 與 GF6 的 true 欄先逐對平均三個 seed，再對 815 對平均後相減；應得到 `contrasts.csv` 第一列的 0.047648261758691218（×100 四捨五入是 4.8）。
2. **打開 `fits.csv` 任意三列**：確認 `gpu_name` 是 RTX 4090、`status` 是 ok、`n_params` 是 970753；其中 `selected = 1` 的列，在 `selected.csv` 找到同一個 `id`。
3. **選模**：在 `selected.csv` 任選一列，確認 `cfg` 那一格的 validation loss 是四個 `val_loss_*` 欄中最小的。
4. **四捨五入**：`tables_zh.md` 任選一格，對照 `metrics.csv` 或 `contrasts.csv` 的未四捨五入值，×100 後四捨五入到一位小數。
5. **配對數**：`per_task.csv` 的 `n_pairs` 加總是 815，`n_cells` 加總是 151。
6. **負對照**：用 `metrics.csv` 的 perm 列與 `contrasts.csv` 的 perm 列，照第 4 節的兩個條件自己判一次，與 `contrasts.csv` 的 `level_ok`、`diff_ok` 比對。

## 11. 文件與檔案

| 檔案 | 內容 |
|---|---|
| [`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) | 計畫與事先寫定的規則；第 11 節是執行紀錄 |
| [`summary_zh.md`](../../../complementarity/results/gated_fusion/summary_zh.md) | 一頁摘要，含可貼進 RQ4 的段落 |
| [`tables_zh.md`](../../../complementarity/results/gated_fusion/tables_zh.md) | 兩張結果表（評估程式產生） |
| [`metrics.csv`](../../../complementarity/results/gated_fusion/metrics.csv)、[`contrasts.csv`](../../../complementarity/results/gated_fusion/contrasts.csv) | 未四捨五入的結果，0–1 尺度 |
| [`gf_code_train.md`](../05_audit/gf_code_train.md)、[`gf_code_eval.md`](../05_audit/gf_code_eval.md) | 兩邊程式的獨立查核（兩輪） |
| [`gf_results.md`](../05_audit/gf_results.md) | 結果的獨立重算紀錄（通過） |
| [`gf_final.md`](../05_audit/gf_final.md) | 結果文字、報告與海報的獨立查核（通過） |
