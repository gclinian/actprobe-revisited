# 第二批準備（X2a）：時間順序查核、One-Update 監控器 U、自我測試與試跑

**地位：探索性分析。** 第二批（只更新一次畫面）是在看過第一階段結果之後才提出的（[`PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md) 開頭的「這些分析的地位」）。第一階段的兩個預先約定主要結果（ΔFusion、ΔVision）不受本文件影響。

**第 1–11 節（X2a）不含 U 在測試場景上的任何數字**：沒有 AUROC、配對值、Log Loss 或差值，只報時間順序、程式正確性、驗證損失、時間與記憶體。**第 12 節（X2b）** 補上 B7 四項檢查在完整訓練後的結果；其中打亂標籤一項必須用測試場景的 AUROC（打亂標籤的模型）。ΔUpdate 與 B6 的結果在 [`results.md`](results.md)。

## 結果

| 項目 | 依據（追加約定） | 結果 | 來源 |
|---|---|---|---|
| 時間順序 | B1、B7 第一列 | **通過**。第 t 次呼叫的 Aₜ、Pₜ、Vₜ 都在該次呼叫當下已知；沒有任何輸入含有之後才知道的資訊（第 2 節） | `timeorder.json` |
| 等價（關閉 dropout、兩支都給 V₀） | B7 第二列 | **通過**。X2a：隨機初始化、一個已訓練的第一階段 M7 網路、4 個試跑的 U，分數最大差 0。X2b：完整訓練的 **240 個模型全部**（所有格點），最大差 0（標準 ≤ 1e−6），共 13,268,400 個值（第 12 節） | `selftest.json`、`v0_equivalence_main.csv`、`b7_checks.json` |
| 場景不重疊、測試標籤不進入訓練程式 | B7 第四列 | **通過**。五折的訓練、驗證、測試場景互不重疊；擬合程式拿到的測試標籤全是 NaN；X2b 重跑自我測試並逐一檢查 300 個模型檔的切分與標籤指紋（第 12 節） | `selftest.json`、`selftest_b7.json`、`b7_checks.json` |
| 打亂標籤 | B7 第三列 | **未通過**（X2b，第 12 節）。打亂後 uᶠ − uᴿ 的區間包含 0，但兩支的 Same-scene AUROC 區間下界都高於 0.5（uᶠ 0.596 [0.555, 0.640]，uᴿ 0.593 [0.554, 0.634]）。打亂用的標籤與第一階段同一 (fold, seed) 完全相同（15 / 15） | `one_update_negctl_negctl.csv`、`b7_checks.json` |
| 試跑時間與擴大規則 | B8 | 每個模型的中位數 3.0 秒；完整計畫 300 個模型估計 **0.25 GPU 小時**，最壞情況（每個都跑滿 100 個 epoch）2.6 GPU 小時，都在 8 GPU 小時以內。**依 B8：全部執行，不縮減** | `pilot_models.csv`、`pilot_estimate.json` |

所有來源檔都在 `complementarity/results/07_one_update/`。GPU 工作都在 server B 的 GPU 1（RTX 3090，與 RQ3 訓練相同；server 標記沿用 `03_rq3` 文件）上執行，啟動前都先跑過 `gpu_status.sh` 並依其 PICK 派工；只用 CPU 的步驟在 server A 上執行。

## 1. 問題

監控器已經讀了動作、Proprioception 與第一張畫面時，在評分那一刻把影像欄位從第一張畫面換成當下的畫面，同一個模型的失敗預測會不會變好？U 固定起點、時間、動作歷史與模型權重，只改評分那一次呼叫讀到的畫面，所以兩個分數的差別只來自那一張畫面。

符號沿用原預先約定：A 是該次 Policy Call 發出的 Action Chunk，P 是該次呼叫時 Policy 讀到的 Proprioception，V₀ 是第 0 次呼叫的影像特徵，Vₜ 是第 t 次呼叫的影像特徵（agent-view 與 wrist 兩個視角，Frozen DINOv3 ViT-B/16 的 CLS 與 patch 平均，共 3,072 維）。呼叫序號從 0 起算；cutoff c 表示使用第 0 到第 c−1 次呼叫，評分呼叫是第 c−1 次。L 是一筆 episode 存下的呼叫數（min(n_calls, 25)）。

## 2. 時間順序（B1）

### 2.1 結論

在第 t 次呼叫（環境步數 10t）：

| 輸入 | 是什麼 | 何時已知 |
|---|---|---|
| Vₜ | Policy 在這次呼叫讀到的兩張影像：`env.step(action[10t − 1])` 回傳的觀測（第 0 次呼叫：第 10 個、也就是最後一個 settle step 回傳的觀測）。robosuite 在該 env step 的第 24 個子步取樣，所以畫面介於記錄的 `sim_state[10t − 2]` 與 `sim_state[10t − 1]` 之間 | 呼叫之前 |
| Pₜ | 同一個觀測中的末端位置、姿態（axis-angle）與夾爪（8 維），就是 Policy 收到的 `state` | 呼叫之前 |
| Aₜ | Policy 在這次呼叫**輸出**的 Action Chunk（第 0 列，被執行的那一列，50 步 × 7 維，env 空間）。前 k = min(10, T − 10t) 步接著被執行（一般 k = 10；只有 episode 在這段結束時 k < 10），其餘 40 步是發出當下的計畫，之後被下一次呼叫取代、沒有被執行 | 呼叫的輸出，在第一個動作執行之前就已確定 |

沒有任何輸入是事後的執行紀錄：Aₜ 是發出的命令（包含沒被執行的後段計畫），不是記錄下來的實際動作；Pₜ 與 Vₜ 是 Policy 讀到的觀測，不是之後的狀態。

**因此，在第 c−1 次呼叫評分的監控器知道**：第 0 到第 c−1 次呼叫的 A、P、影像，任務名稱與呼叫序號，以及「這筆 episode 仍在執行到第 c−1 次呼叫」這件事。它不知道第 c−1 次呼叫所發出的 chunk 之後實際發生了什麼，也不知道最終成敗。U 的舊畫面支在第 0 到第 c−1 次都只讀 V₀；新畫面支在第 c−1 次多讀 V₍c−1₎，這張畫面在第 c−1 次呼叫當下已經存在。兩支讀到的資訊都在評分當下已知（B7 第一列通過）。

### 2.2 程式依據

| 依據 | 內容 |
|---|---|
| `audit/src/vlafd/rollout.py` `run_episode` | 迴圈中先用目前的 `obs` 取兩張影像與 `state`，呼叫 Policy，把輸出 chunk 的前 `replan` 步放進佇列，之後才 `env.step`。`obs` 永遠是前一個 env step 回傳的觀測 |
| `audit/src/aprollout/rollout_nominal.py` | `REPLAN = 10`；`ScorerRecorder` 在 Policy 呼叫當下記錄 `state`（→ `call_state`）與 6 列 chunk 的 env 空間版本（→ `chunks_env`），並檢查第 0 列等於被執行的那一列；`meta.json` 的 `row_layout` 第 0 列為 "requested instruction, noise eps0 (EXECUTED)" |
| `audit/src/vlafd/policy_smolvla.py` | 每次呼叫先 `policy.reset()` 再 `predict_action_chunk`：每次都重新產生一個 chunk，沒有跨呼叫的動作佇列 |
| `complementarity/scripts/rq3_build_dataset.py` | A = `chunks_env[:, 0]` 攤平；P = `call_state`；只讀兩個 valid campaign |
| `complementarity/src/comp/render.py`、[`01_rendering/pilot.md`](../01_rendering/pilot.md) | 影像由守護式重播還原，取的是第 i 次呼叫所用的那一個觀測；同時重現的 Proprioception 必須對上 `call_state` |

### 2.3 資料抽查

40 筆 episode（兩個 campaign 各 20 筆，`default_rng(20261216)` 抽樣），共 1,390 次呼叫；原始檔只讀。來源：`timeorder.json` 的 `summary`。

| 檢查 | 實測 | 判定 |
|---|---|---|
| 每 10 步呼叫一次（`call_t = 10i`），`replan = 10` | 40 / 40 筆 | 符合 |
| Aₜ 的前 k 步 = 記錄的逐步動作 `action[10t : 10t + k]` | 最大差 4.9e−4（float16 捨入） | 符合 |
| 每次呼叫被執行的步數 | 10；只有 episode 在該段結束時為 1–9 | 符合 |
| Aₜ 第 10 步之後的計畫 vs. 那些步數實際被執行的動作（由後面的呼叫發出） | 沒有任何一次呼叫相同（0 次差 ≤ 1e−3）；各呼叫最大差的最小值 0.024，中位數 1.98 | 後段是發出當下的計畫，不是執行紀錄 |
| 快取的 A、P（`rq3/dataset.npz`）= 原始檔的 `chunks_env[:, 0]`、`call_state` | 40 / 40 筆逐位元相同 | 符合 |
| Pₜ（t ≥ 1）= `env.step(action[10t − 1])` 的觀測：位置、夾爪 | 差 0.0、0.0 | 符合 |
| Pₜ（t ≥ 1）的姿態 = 由記錄的 `eef_quat[10t − 1]` 算出的 axis-angle | 最大差 2.4e−7（`eef_quat` 以 float32 儲存） | 符合 |
| Pₜ 與「這次呼叫第一個動作執行之後」的末端位置 `eef[10t]` | 中位數差 4.8e−3 m | Pₜ 不是之後的狀態 |
| 影像特徵檔、影像檔的 `call_t` = episode 的 `call_t` | 40 / 40 筆 | 符合 |
| 還原影像時一併重現的 Proprioception vs. `call_state`（全部 3,000 筆，`frames/manifest.jsonl`） | 位置最大差 6.0e−8 m、夾爪 1.9e−9、姿態 1.2e−7；需要錨定的 episode 0 筆；觀測取樣子步一律是第 24 步 | 影像與 Pₜ 來自同一個觀測 |

第 0 次呼叫的 P₀ 不在逐步陣列中（逐步陣列從第一個 Policy 動作之後開始記錄），它的對應由還原程式的檢查涵蓋（上表最後一列包含每筆 episode 的第 0 次呼叫）。

## 3. 模型 U 的定義（B2）

程式：`complementarity/src/comp/one_update.py`。

- **網路**：與 M6、M7 完全相同的 `comp.rq3_models.MonitorLSTM`：四個輸入欄位 A（350 維）、P（8 維）、V₀（3,072 維）、Vₜ（3,072 維），各自標準化後線性投影到 64 維（dropout 0.1），串接任務 one-hot（10 維）與呼叫序號 ÷ 50，單向 1 層 LSTM（hidden 256），線性層輸出 logit。參數量 954,241（程式以 assert 檢查；state dict 的名稱與形狀和第一階段已訓練的 M7 完全相同）。沒有分支 ID。
- **舊畫面支（stale，R）**：每一次呼叫的 Vₜ 欄位都填 V₀，LSTM 狀態 (hₜ, cₜ) 只沿著這條路徑往前走；舊畫面分數 sᴿₜ = sigmoid(head(hₜ))。輸入與 M6 相同。
- **新畫面支（fresh，F）**：第 t 次呼叫從舊畫面支在第 t−1 次之後的狀態 (hₜ₋₁, cₜ₋₁) 出發（t = 0 時為零狀態），只走一步，這一步的 Vₜ 欄位填當次畫面 Vₜ；A、P、V₀、共用輸入與權重完全相同。新畫面分數 sᶠₜ。t = 0 時兩者相同（V₀ 就是第 0 次的畫面）。
- 所以在 cutoff c 評分時，前 c−1 次呼叫的影像欄位都是 V₀，只有第 c−1 次呼叫分成兩支（B2 最後一點）。
- **實作**：`torch.nn.LSTM` 只回傳 hidden state，不回傳每一步的 cell state，所以舊畫面支一次走一步（c ≤ 25）；所有呼叫的新畫面那一步再合成一次批次計算。自我測試確認逐步計算與一次計算 M6 式輸入的結果相同（第 6 節 (b)）。
- **Dropout**（只在訓練時）：A、P、V₀ 欄位的投影只算一次，兩支共用同一個 dropout mask；新畫面支的 Vₜ 投影另外抽一次 dropout。這是追加約定沒有寫明的實作細節（補充決定 1），使兩支在訓練時也只差在 Vₜ 欄位。

## 4. 訓練（B3）

**標準化**：每個欄位每一維的平均與標準差只用**訓練場景**的 episode、cutoff 內的有效呼叫（t < min(L, c)）計算。A、P、V₀ 與 `rq3_train.slot_stats` 完全相同；Vₜ 欄位的統計量用兩支的輸入合併計算（B3），每一筆輸入權重相同（補充決定 2）：舊畫面支的輸入是每個有效呼叫的 V₀；新畫面支的輸入在主要設計是每個有效呼叫的 Vₜ，在 U-last 是 L ≥ c 的 episode 的 V₍c−1₎。

**兩種損失**（標籤 = 最終失敗，對 logit 計算 Binary Cross-Entropy，BCE）：

| 版本 | 定義 | 地位 |
|---|---|---|
| `every`（主要設計） | 每個有效呼叫 t < min(c, L)：0.5 × [BCE(sᴿₜ) + BCE(sᶠₜ)]，再對所有有效呼叫平均 | 主要；ΔUpdate 以它為準 |
| `last`（U-last，照字面） | 全部舊畫面的序列與「只有最後一次（第 c−1 次）是新畫面」的序列，各自的逐呼叫損失等權平均。等同於：舊畫面在 t < c−1 權重 1、在 t = c−1 權重 0.5；新畫面只在 t = c−1 權重 0.5，且只對 L ≥ c 的 episode；L < c 的 episode 兩條序列相同，只有舊畫面、權重 1 | 次要、敏感度分析 |

兩個版本在每個有效呼叫上的權重和都是 1，所以分母都是有效呼叫數。驗證損失用同一個式子算在驗證場景上。

**為什麼主要設計是 `every`**（引自追加約定 B3）：「若只在最後一次呼叫才有新畫面分支，c = 25 時新畫面分支只占損失的 1/50，而含影像的 LSTM 在 1 到 2 個 epoch 後就停止改善，這條路徑幾乎學不到東西，得到的無差異沒有意義。因此把同一個兩支損失用在每一個前綴（每次呼叫各自當作一次評分），評分時的計算方式不變。」兩個版本都報告、不依結果挑選；兩者方向不同時分開呈現並限制推論。（描述：試跑的四個模型的最佳 epoch 都是 0 起算的第 1 個，見第 7 節。這只是紀錄，不作為設計理由的佐證；主要設計在追加約定中、試跑之前就已決定。）

**其餘與 `rq3_train.fit_lstm` 逐步相同**：Adam（L2 weight decay），batch 64，最多 100 個 epoch，驗證損失 patience 10，保留最佳 epoch 的權重；格點 learning rate {1e−3, 3e−4} × weight decay {1e−4, 1e−2}，依驗證損失挑選（同分時依格點名稱，與第一階段相同）；training seed 0–2，初始化 seed 用同一個 `seed_int(seed, fold, c)`；每個 cutoff 各訓練一組；場景分組五折與驗證場景用 `rq3/splits.json` 的同一切分；測試 episode 的標籤以 NaN 交給擬合程式（有 assert）；打亂標籤的對照用 `rq3_data.fit_labels(shuffle=True)`，與第一階段同一個 (fold, seed) 的排列完全相同；TF32 關閉。

## 5. 計分（B4）

每個模型對**全部 3,000 筆** episode 存逐次分數，並記錄每筆在該折的角色（訓練、驗證、測試），格式與第一階段相同：

| 量 | 定義 |
|---|---|
| 舊畫面逐次分數 stale (N, c)、新畫面逐次分數 fresh (N, c) | sigmoid 後的分數，超過 L 的呼叫為 NaN |
| 當下分數 uᴿ、uᶠ | uᴿ = sᴿ₍c−1₎，uᶠ = sᶠ₍c−1₎；L < c 的 episode 沒有第 c−1 次呼叫，記為 NaN（不取 running max，B4） |
| running max（只作對照） | rᴿ = 前 c 次舊畫面分數的最大值；rᶠ = 前 c−1 次舊畫面分數與 sᶠ₍c−1₎ 的最大值 |
| 影像內容檢查（B6） | 新畫面那一步改填同場景另一次重複試驗在同一次呼叫的畫面；挑選規則與第一階段 Visual Swap 相同（`rq3_data.swap_donors`：同場景、屬於 E、不是自己、cutoff 內呼叫數不少於自己，不看成敗，`default_rng([20261216, repeat])`，20 次）；第 0 次呼叫保留自己的畫面 |
| 等價檢查（B7） | 新畫面那一步改填 V₀ |

每個 episode 的 uᴿ、uᶠ、rᴿ、rᶠ 只取**它所屬測試折的模型**的輸出（`ou_eval.py scores`）。新模型的分數不與舊的 M6、M7 分數直接相減（B4）；唯一的外部比較是同樣計分的 M4（B6），取第一階段已存的 `lstm-M4-c<c>.npz` 中 `percall_allfolds` 在該 episode 測試折、第 c−1 次呼叫的值。不看標籤的檢查已確認：這些逐次分數取 running max 後與檔中的 `score` 完全相同（最大差 0，c = 13 與 25；c = 25 時有第 24 次呼叫的 episode 為 1,976 筆）。來源：`m4_labelfree_check.csv`。「重現已發表的 M4 AUROC（0.588、0.696）」要用標籤，留給 X2b 在 `ou_eval.py report` 中執行。

## 6. 自我測試

`complementarity/scripts/ou_selftest.py`。模型測試用真實輸入，在 server B、GPU 1（RTX 3090）上 7 秒；評估程式只用合成分數。全部通過。來源：`selftest.json`（模型）、`selftest_eval.json`（評估程式）。

| 測試 | 內容 | 實測 | 判定 |
|---|---|---|---|
| params | U 的參數量；與第一階段已訓練 M7 的 state dict 比較 | 954,241；名稱與形狀完全相同 | 通過 |
| (a) 等價（B7） | eval 模式，新畫面那一步填 V₀，新畫面分數 vs. 舊畫面分數；全部 3,000 筆、c = 13 與 25（39,000 與 71,570 個值）；模型：隨機初始化、第一階段已訓練的 M7 網路（`lstm-M7-c25-f0-s0-lr0.001_wd0.0001`，同一架構）、4 個試跑的 U | 分數與 logit 的最大差都是 0（標準 ≤ 1e−6） | 通過 |
| (b) 逐步 = 一次 | 舊畫面支逐步計算 vs. `MonitorLSTM` 一次計算同樣的 M6 式輸入，同上 6 個模型、兩個 cutoff | 最大差 0 | 通過 |
| (c) 擾動 | 64 筆訓練 episode，c = 25，隨機初始化與第一階段 M7 網路兩個模型 | 見下表 | 通過 |
| (d) U-last 的梯度 | 損失對新畫面輸入的梯度：`last` 版本在第 c−1 次以外是否全為 0；`every` 版本是否每一次都不為 0（訓練 episode，c = 13：48 筆；c = 25：64 筆，其中 48 筆 L ≥ c） | `last`：第 0 到 c−2 次的梯度絕對值總和 0.0，第 c−1 次大於 0，L < c 的 episode 在第 c−1 次為 0.0；`every`：沒有任何一次為 0 | 通過 |
| (e) 場景不重疊、測試標籤（B7） | 五折：訓練 320、驗證 80、測試 100 個場景，互不重疊、合計 500；交給擬合程式的測試標籤（含打亂版本）全為 NaN；把第 0 折所有測試場景的 A、P、影像設成 NaN 後訓練兩個版本各 2 個 epoch；拿到未隱藏的測試標籤時拒絕；含測試場景的擬合索引被拒絕 | 五折全部符合；NaN 輸入下參數、標準化統計與驗證損失都是有限值；兩種拒絕都發生 | 通過 |
| (f) 可重現 | 同一 (seed, fold, c, 格點) 訓練兩次（3 個 epoch） | 權重與 3,000 筆的逐次分數逐位元相同；換 seed 則不同 | 通過 |
| (g) 打亂標籤 | 本程式的打亂標籤指紋（`y_fit_sha`）vs. 第一階段 `negctl_M6M7` 同一 (fold, seed) 的 8 個模型檔 | 15 / 15 個 (fold, seed) 相同；各任務失敗數不變；確實與真實標籤不同 | 通過 |

擾動測試（(c)，兩個模型的結果相同方向；數值為第一階段 M7 網路的 logit 變化）：

| 擾動 | 要求 | 實測 |
|---|---|---|
| 新畫面那一步在第 s 次（s = 1、12、24）的畫面 | 舊畫面支不變；新畫面支在其他呼叫不變；在第 s 次改變 | 0、0；2.01–3.09 |
| 資料中第 1–24 次呼叫的畫面 | 舊畫面支的輸入與輸出完全不變；新畫面支第 0 次不變、第 1 次以後改變 | 輸入相同、輸出變化 0；第 0 次 0；第 1 次以後每一次至少 1.79 |
| 第 s 次（s = 5、15）之後的 A、P 與新畫面輸入 | 第 0 到 s 次的兩支都不變；之後改變 | 0、0；每一次至少 2.41 |
| V₀ | 兩支都改變 | 每一筆至少 0.66、0.45 |

評估程式（`ou_eval.py`）只用合成分數測試（真實的配對結構、虛構的分數，沒有任何模型輸出）：

| 測試 | 結果 |
|---|---|
| 隨機分數的 AUROC 與區間 = `comp.pairs.evaluate` | 逐位相同（c = 13、25） |
| 分數相同時差值與區間 | 0，區間 [0, 0] |
| 完全正確的分數 vs. 常數分數 | AUROC 1 與 0.5，差 0.5，區間 [0.5, 0.5] |
| 差距 1e−7 的分數算同分 | AUROC 0.5 |
| Log Loss 與 Brier Score 的改善量（常數 0.5 vs. 0.95 / 0.05） | 與解析值 log 2 + log 0.95、0.25 − 0.05² 的差 < 1e−12；只用 cutoff 時仍在執行的 episode |
| 以 episode 為單位的場景重抽（常數值） | 點估計與區間都等於該常數 |
| 依驗證損失挑選格點、每筆 episode 取測試折模型的分數（假模型檔，數值編碼 fold、seed、格點） | 選到的都是最小者；取值正確；L < c 的 episode 為 NaN |
| 當下分數與 running max（手算的小例子） | 正確 |
| B9 判讀函式的五種情況 | 正確 |
| 與 `comp.pairing`（X1）的介面 | Within-scene 經由介面的結果與 `comp.pairs` 逐位相同；Within + Cross = Same-task（c = 13：1,190 + 26,062 = 27,252；c = 25：815 + 15,713 = 16,528）；相同分數的差值為 0 |

## 7. 試跑與擴大的決定（B8）

**設定**：第 0 折、seed 0、c = 25、主要設計 `every`、四組超參數，一次一個模型（1 個 worker），server B、GPU 1（RTX 3090）。來源：`pilot_models.csv`、`pilot_estimate.json`。

| 格點 | 訓練時間（秒） | 計分 3,000 筆（秒） | 跑的 epoch | 最佳 epoch（0 起算） | 驗證損失 | GPU 記憶體峰值：allocated / reserved（MiB） |
|---|---|---|---|---|---|---|
| lr 1e−3, wd 1e−4 | 3.8 | 0.05 | 12 | 1 | 0.514 | 978 / 1,578 |
| lr 1e−3, wd 1e−2 | 3.0 | 0.05 | 12 | 1 | 0.542 | 984 / 1,582 |
| lr 3e−4, wd 1e−4 | 3.0 | 0.05 | 12 | 1 | 0.525 | 982 / 1,582 |
| lr 3e−4, wd 1e−2 | 3.0 | 0.05 | 12 | 1 | 0.535 | 985 / 1,582 |

驗證損失是挑選格點用的量（驗證場景，`every` 版本的式子）。`pilot_models.csv` 另外列出兩支各自在驗證場景上的平均 BCE；那是一折、一個 seed、用來挑選的場景，不是 ΔUpdate，這裡不解讀。第一個模型多出約 0.8 秒，可能是這個程序第一次在 GPU 上執行的暖機（沒有另外驗證）。

**推估**（`pilot_estimate.json`）：完整計畫 = 2 個版本 × 2 個 cutoff × 5 折 × 3 seed × 4 組超參數 = 240 個模型，加上打亂標籤（`every`、c = 25）5 × 3 × 4 = 60 個，共 300 個。

| 推估方式 | 每個模型（秒） | 全部（GPU 小時） |
|---|---|---|
| 試跑中位數（訓練 + 計分；c = 13 也用 c = 25 的時間，序列較短，是上限） | 3.0 | 0.25 |
| 最壞情況：每個都跑滿 100 個 epoch，以試跑中最慢的每 epoch 時間（0.31 秒）計 | 31.5 | 2.6 |

**判定**（B8：「推估全部工作（主要設計、U-last、打亂標籤）在 8 個 GPU 小時內可完成就全部執行」；「擴大與否只看時間與程式是否正確，不看試跑結果的正負」）：兩種推估都在 8 GPU 小時以內，程式的自我測試全部通過，所以**全部執行，不縮減**。這個判定只用了時間與程式檢查。

磁碟：每個模型的結果檔加權重約 4.3 MiB，300 個約 1.25 GiB，在 `$COMP_WORK/ou/` 的 3 GB 預算內。試跑模型保留在 `$COMP_WORK/ou/runs/main/models/`，完整訓練會跳過它們接著跑。

## 8. 完整執行的指令（給 X2b）

在 server 上 `source <mirror>/complementarity/env.sh`。每次 GPU 工作前先在本機執行 `bash complementarity/tools/gpu_status.sh 8000`（4 個 worker，每個約 1.6 GB reserved 加上 CUDA context），export 它 PICK 的變數，並用 nvidia-smi 確認程序只在該 GPU 上。超過五分鐘的工作放進 tmux（名稱以 `comp-` 開頭；tmux 內要重新 `source env.sh`），輸出導向 `$COMP_WORK/logs/`。

```bash
P="nice -n 10 $COMP_PY -B"; O=$COMP_WORK/out/07_one_update
# 1) 完整訓練（主要設計與 U-last，c = 13、25，五折、三個 seed、四組超參數；會跳過試跑的 4 個模型）
$P complementarity/scripts/ou_run.py train --run main --variants every,last --cutoffs 13,25 --plan --estimate-from main
$P complementarity/scripts/ou_run.py train --run main --variants every,last --cutoffs 13,25 --workers 4
# 2) B7 打亂標籤（主要設計、c = 25）
$P complementarity/scripts/ou_run.py train --run negctl --variants every --cutoffs 25 --shuffle-labels --workers 4
# 3) B7 等價：每一個訓練好的模型（不看標籤）
$P complementarity/scripts/ou_run.py rescore --run main --mode v0 --out $O
# 4) B6 影像內容檢查（20 次 donor）
$P complementarity/scripts/ou_run.py rescore --run main --variants every,last --cutoffs 13,25 --mode donor
# 5) 逐 episode 分數檔（依驗證損失選格點；每筆取測試折模型）
$P complementarity/scripts/ou_eval.py scores --run main --variants every,last --cutoffs 13,25
$P complementarity/scripts/ou_eval.py scores --run negctl --variants every --cutoffs 25
# 6) B7 打亂標籤的判定，之後才是結果
$P complementarity/scripts/ou_eval.py negctl --run negctl --variants every --cutoffs 25 --out $O
$P complementarity/scripts/ou_eval.py report --run main --variants every,last --cutoffs 13,25 \
   --pairings within,cross,same_task --b7 <pass|fail> --out $O
# 本機：bash complementarity/tools/fetch_results.sh 07_one_update
```

`report` 的輸出：`one_update_scores.csv`（uᶠ、uᴿ、rᶠ、rᴿ、同樣計分的 M4、M4 running max 的 AUROC）、`one_update_paired_ci.csv`（ΔUpdate = uᶠ − uᴿ、rᶠ − rᴿ、uᶠ − M4、uᴿ − M4，95% 與 97.5% 的場景區間及任務區間、各 seed；只有 `every`、c = 25、Within-scene 那一列標為主要並附 B9 判讀）、`one_update_per_task.csv`、`one_update_calibration.csv`（Log Loss 與 Brier Score 的改善量，對象是 cutoff 時仍在執行的測試 episode，以場景為單位的區間）、`one_update_absdiff.csv`（|uᶠ − uᴿ| 的分布）、`one_update_donor.csv`、`one_update_m4_reproduction.csv`（先確認 M4 的 running max 重現已發表的 0.588 / 0.696，差距 < 1e−4）。`--b7` 在打亂標籤與等價檢查都看過之後才填 `pass` 或 `fail`。（X2b 修改：`pending` 已移除，`report` 沒有明確的 `pass` 或 `fail` 就中止，且必須與 `b7_checks.json` 一致；每一個 B9 判讀字串都附上它所依據的 B7 狀態。X2b 實際執行的完整指令見 [`results.md`](results.md) 第 9 節。）

注意：Cross-scene 與 Same-task 的配對與重抽來自 X1 的 `comp.pairing`（`eligible_pairs`、`estimate`），介面已用合成分數測過；Within-scene 一律用 `comp.pairs`。

## 9. 補充決定（追加約定沒有寫明的實作細節，在任何結果之前決定）

1. Dropout：A、P、V₀ 的投影兩支共用同一個 dropout mask，新畫面支的 Vₜ 投影另外抽一次（第 3 節）。
2. Vₜ 欄位的標準化統計量：兩支的輸入合併、每一筆權重相同；U-last 的新畫面輸入只有 L ≥ c 的 episode 的 V₍c−1₎（第 4 節）。
3. U-last 訓練時仍計算每一次呼叫的新畫面輸出，但只有第 c−1 次的權重不是 0；梯度測試確認其他呼叫的梯度為 0（第 6 節 (d)）。
4. 影像內容檢查的 donor 畫面取同一次呼叫，第 0 次保留自己的畫面（與第一階段 Visual Swap 相同）。
5. Log Loss 的機率截在 [1e−7, 1 − 1e−7]；每筆 episode 先對三個 seed 平均，再以場景為單位重抽（同 `comp.pairs` 的 2,000 組重抽權重套在 episode 上）。
6. 同樣計分的 M4 與 U 的差值另報同 seed 配對（seed s 減 seed s），兩者的 training seed 都是 0–2，初始化 seed 規則相同。

本文件不新增任何比較。追加約定 B6 中的 Logistic Regression 版本與成本量測沒有在這次寫成程式（不在 X2a 的範圍），由 X2b 決定如何執行。

## 10. X2a 留下的項目（X2b 已完成）

- **ΔUpdate（B5）、B6 的次要與輔助結果、B9 判讀、成本**：見 [`results.md`](results.md)。
- **B7 打亂標籤、B7 等價（全部模型）、B7 場景不重疊（重跑）**：見第 12 節。

## 11. 檔案

| 檔案 | 內容 |
|---|---|
| `complementarity/src/comp/one_update.py` | 模型 U：前向計算、兩種損失、標準化統計、訓練、計分、當下分數 |
| `complementarity/scripts/ou_run.py` | 訓練（可續跑、STOP 檔、多 worker）、donor 與 V₀ 重新計分、試跑摘要與推估 |
| `complementarity/scripts/ou_eval.py` | 挑選格點、逐 episode 分數檔、所有 B5–B7 的評估函式 |
| `complementarity/scripts/ou_selftest.py` | 時間順序抽查、模型自我測試、評估程式的合成測試 |
| `complementarity/results/07_one_update/` | `timeorder.json`、`selftest.json`、`selftest_eval.json`、`pilot_models.csv`、`pilot_estimate.json`、`m4_labelfree_check.csv` |
| `$COMP_WORK/ou/`（server，不進 git） | `runs/<run>/models/`（每個模型的結果檔與權重）、`scores/<run>/`、`selftest_pre_pilot.json`（試跑之前的同一組模型測試，結果相同） |

重跑本文件的數字：

```bash
P="nice -n 10 $COMP_PY -B"; O=$COMP_WORK/out/07_one_update
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/ou_selftest.py timeorder --n-per-campaign 20 --out-json $O/timeorder.json
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/ou_selftest.py evalsynth --out-json $O/selftest_eval.json
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/ou_eval.py m4check --cutoffs 13,25 --out $O
# GPU（先跑 gpu_status.sh）
$P complementarity/scripts/ou_run.py train --run main --variants every --cutoffs 25 --folds 0 --seeds 0 --workers 1 --threads 4
$P complementarity/scripts/ou_run.py pilot --run main --variants every --cutoffs 25 --folds 0 --seeds 0 --out $O
$P complementarity/scripts/ou_selftest.py model --threads 4 --trained $(ls $COMP_WORK/ou/runs/main/models/ou-every-c25-f0-s0-*.pt | paste -sd,) --out-json $O/selftest.json
```

## 12. B7 四項檢查（X2b，完整訓練之後、計算 ΔUpdate 之前）

**結論：四項中第三項（打亂標籤）未通過，所以 B7 未通過。依追加約定 B7（「未通過就不解讀 ΔUpdate」）與 B9（「B7 未通過 → 暫不判定」），ΔUpdate 的判讀是「暫不判定」。** 四項的判定由 `ou_eval.py b7` 寫進 `b7_checks.json`，時間在 `ou_eval.py report` 第一次計算 ΔUpdate 之前（`b7_checks.json` 22:36，`one_update_paired_ci.csv` 22:50，server 上的檔案時間）。`report` 必須明確給 `--b7 pass` 或 `--b7 fail`，且必須與 `b7_checks.json` 一致，否則中止。

| 檢查 | 通過標準（追加約定 B7） | 實測 | 判定 | 來源 |
|---|---|---|---|---|
| (i) 時間順序（B1） | 所有輸入在評分當下已知 | X2a 已查核（第 2 節），並經獨立查核重算（`docs/experiments/05_audit/p2_x2a_one_update_prep.md` 第 2 節） | 通過 | `timeorder.json` |
| (ii) 等價 | 關閉 dropout、兩支都給初始畫面時，分數差不超過 1e−6 | 主要 run 的 240 個模型（2 個版本 × 2 個 cutoff × 5 折 × 3 seed × 4 組格點，含未被選中的格點），全部 3,000 筆 episode 的每一次有效呼叫：最大差 0，共 13,268,400 個值 | 通過 | `v0_equivalence_main.csv` |
| (iii) 打亂標籤 | c = 25、主要設計、訓練標籤在任務內打亂後重新訓練：打亂後 uᶠ − uᴿ 的 95% CI 包含 0，**且**兩支的 AUROC 區間下界都不高於 0.5 | 依驗證損失選格點後（815 對、151 個場景、3 個 seed）：uᶠ − uᴿ = +0.003 [−0.029, +0.040]，包含 0；AUROC(uᶠ) = 0.596 [0.555, 0.640]，AUROC(uᴿ) = 0.593 [0.554, 0.634]，**兩個下界都高於 0.5** | **未通過** | `one_update_negctl_negctl.csv` |
| (iv) 場景不重疊 | 各折的訓練、驗證、測試場景互不重疊；測試標籤不進入訓練程式 | 自我測試重跑（`selftest_b7.json`，8 項全部通過，含 4 個完整訓練的模型）；主要 run 240 個與打亂標籤 run 60 個模型檔：每個檔的 train / val / test 劃分都等於該折的切分（不一致 0 個），標籤指紋都等於「測試 episode 為 NaN」的標籤（主要 run 未打亂、打亂 run 為第一階段的排列；不一致 0 個） | 通過 | `selftest_b7.json`、`b7_checks.json` |

**雙側讀法**（任務要求一併報告，不是通過標準）：兩支的 AUROC 區間都不包含 0.5。

**原因的排查**（不是預先指定的分析，只用來找原因，不用於任何結論；細節見 [`results.md`](results.md) 第 3 節）：

- 打亂標籤的訓練與正式訓練用同一套程式、同一個切分；標籤排列與第一階段相同（15 / 15）。
- 另外加訓 10 個打亂 seed（3–12，200 個模型）：AUROC(uᶠ) = 0.554 [0.523, 0.585]，AUROC(uᴿ) = 0.555 [0.526, 0.584]，下界仍高於 0.5；uᶠ − uᴿ = −0.001 [−0.030, +0.029]。
- 同一批打亂標籤的模型，用 running max 計分時是 0.490 [0.456, 0.526]（3 個 seed），用第 0 次呼叫的分數是 0.496 [0.460, 0.532]；偏高只出現在晚的呼叫（第 12 次、第 24 次）與逐次平均。
- 第一階段已存的打亂標籤 M6（c = 13）改用同樣的「當下分數」（第 12 次呼叫）時，也是 0.535 [0.503, 0.567]（另 10 個 seed 0.525 [0.503, 0.547]），下界同樣高於 0.5。第一階段的檢查用 running max，所以當時沒有看到。這表示偏移不是 U 或新畫面支特有的。
- 「偏離訓練分布的輸入，分數會被推向 0.5」這個假設沒有得到支持：打亂標籤模型的分數與輸入的離群程度是**負**相關（Spearman −0.15 到 −0.26）。
- 原因沒有找到。打亂後兩支一起偏高、差值的區間包含 0；後續排查顯示偏高不需要真實的成敗標籤，而「偏高來自任務之間的失敗率差異」這個假說依事先寫定的規則判為「未確立」（見 [`diagnosis.md`](diagnosis.md) 開頭結果清單的第 1 點）；這些都不改變「未通過」。
- 後續診斷（X2c，不是預先指定）：標籤完全不經過真實成敗、只依任務失敗率隨機產生時，偏高仍在（uᴿ 0.567 [0.534, 0.602]，uᶠ 0.582 [0.549, 0.616]），所以不懷疑外洩；跨任務打亂後降到 0.525，區間下界仍略高於 0.5。見 [`diagnosis.md`](diagnosis.md)。判定不變：B7 未通過。

**對 ΔUpdate 的影響**：依規則，ΔUpdate 只報數字、不判讀；B9 第二張表也不套用。

### 12.1 查核意見的處理（X2b，在任何真實分數的評估之前）

獨立查核（`docs/experiments/05_audit/p2_x2a_one_update_prep.md` 第 8 節）的 minor 問題：

| 問題 | 處理 |
|---|---|
| 1. 第 4 節的節號引用錯誤，且把試跑結果當成設計理由的佐證 | 已改：引用第 7 節，改成純描述（「只是紀錄，不作為設計理由的佐證」） |
| 2. `per_task_rows`、`donor_rows`、`cmd_negctl`、`m4_published_check`、`cmd_report` 沒有在合成分數上執行過 | `ou_selftest.py evalsynth` 新增 `end_to_end`：在 scratch 目錄寫入合成分數檔（`default_rng(20261216)` 的隨機分數；c = 13 的 `every` 讓 uᶠ = uᴿ），跑完整的 `report`（三種配對、`every`、`last`、`lr`）與 `negctl`。已知答案全部相符：AUROC 與 `comp.pairs.evaluate` 相同；ΔUpdate 與 `comp.pairs.bootstrap` 的差 < 1e−12（CSV 存 15 位有效數字）；分數相同時三種配對的差值與區間都是 0；複製 uᶠ 的 donor 檔差值為 [0, 0, 0]；每個配對都有 10 個任務的列；主要列只有一列且帶 B7 狀態；沒有 `--b7` 時 `report` 拒絕執行；M4 重現通過。來源：`selftest_eval.json`（`end_to_end.pass_ = true`） |
| 3. `verdict_b9` 在 B7 未定時前後不一致 | `verdict_b9` 現在只接受明確的 True / False（其他值丟出錯誤），每一個判讀字串都帶 `[B7: ...]`；合成測試確認 `None` 被拒絕 |
| 4. 只在試跑時用 nvidia-smi 確認 GPU | X2b 的每一次 GPU 啟動（完整訓練、V₀ 重新計分 / 自我測試 / donor、加訓打亂 seed、成本量測）都用 nvidia-smi 確認程序只在 PICK 的 GPU（server B 的 GPU 1）上 |
| 5、6 | 不需處理（文件已寫明；`gpu_log.csv` 不是本專案寫入的） |

