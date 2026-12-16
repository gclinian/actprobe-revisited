# X3 準備：π0.5 的影像、特徵、資料集、配對與訓練程式

**地位：探索性分析。** 第二階段的全部分析都是在看過第一階段結果之後才提出的（[`PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md) 開頭的「這些分析的地位」）。本文件是追加約定 C 與其更動紀錄 2 的資料準備。第一階段的兩個預先約定主要結果（ΔFusion、ΔVision）不受影響。

**本文件沒有任何監控器的結果**（重現的結果在 [`results.md`](results.md)）。 這一步沒有在完整格點上訓練監控器，沒有計算任何測試場景的 AUROC、配對值或差值。唯一訓練過的模型是一個 smoke test（第 7 節），只報它的驗證損失、epoch 數、時間與記憶體；它沒有對任何 episode 計分，訓練完就丟棄。π0.5 的重現由下一個工作項目執行，而且要等另一個項目（X2b）通過查核之後。

## 結果

| 項目 | 標準 | 實測 | 判定 | 來源（`complementarity/results/08_second_policy/`） |
|---|---|---|---|---|
| 影像還原：精確重播 | 每筆 settle 後狀態與紀錄逐位元相同、不需錨定、qpos 差 ≤ 1e-6；否則拒絕輸出 | **1,500 / 1,500 筆精確，拒絕 0 筆**；settle 差 0.0，錨定 0 次，qpos 最大差 1.19e-7 | 通過 | `render_status.json`、`frames_check.json` |
| 影像還原：Proprioception | 與 `call_state` 的位置、夾爪差 ≤ 1e-4 | 位置最大差 5.96e-8 m，夾爪 1.86e-9，姿態 1.19e-7 | 通過 | 同上 |
| 呼叫與影像數 | 每筆 min(n_calls, 50) 次呼叫 | 70,765 次呼叫（與盤點相同）、141,530 張影像、10.40 GB | 符合 | `frames_check.json` |
| 換一張 GPU 還原的影像 | 試跑 20 筆與盤點時在 rollout GPU 上的影像相比，差 ≤ 2 個灰階（第一階段的渲染雜訊） | 最大差 1 個灰階；1,978 張影像中 8 張有差，共 15 個像素 | 通過 | `frames_vs_probe_serverC_gpu0.json` |
| 影像特徵 | 編碼器 sanity；1,500 個特徵檔；無 NaN、無 float16 overflow | sanity 通過；1,500 / 1,500；overflow 0 | 通過 | `feats_sanity.json`、`feats_status.json` |
| 特徵重算（20 筆隨機 episode，917 次呼叫） | 與存下的特徵比較 | 最大差 0.00195（float16 的捨入量級）；換了 GPU 型號，0 / 20 筆逐位元相同 | 見第 2 節 | `feats_recompute.json` |
| 資料集 A、P | 與原始檔逐位元相同 | 1,500 / 1,500 筆 | 通過 | `dataset_check.json` |
| 標籤 | 1,359 成功 / 141 失敗 | 1,359 / 141，1,500 筆都與 `episodes.jsonl` 相同 | 通過 | 同上 |
| 折 | 每折 100 個場景、300 筆 episode；等於 SmolVLA 同場景的測試折 | 每折 100 / 300；1,500 / 1,500 筆的折等於 SmolVLA 同場景的折；訓練、驗證、測試場景與 SmolVLA 的 `splits.json` 完全相同（五折） | 通過 | 同上 |
| V₀ 在同場景重複試驗間相同 | 差不超過 1 個 float16 ulp（數值在 0.5 到 1 之間時為 4.9e-4） | 第 0 次呼叫的影像 500 / 500 個場景逐位元相同；V₀ 有 490 / 500 個場景逐位元相同，其餘 10 個場景最大差 4.9e-4，也就是 1 個 float16 ulp | 通過 | 同上、`v0_replicates.csv` |
| NaN | 無 | A、P、V 都沒有 NaN；超過 L 的部分全為 0 | 通過 | `dataset_build.json`、`dataset_check.json` |
| 時間順序（同追加約定 B1） | 每個輸入在該次呼叫當下已知 | 40 筆、2,130 次呼叫：每 5 步呼叫一次；Aₜ 前 k 步等於執行的動作（差 ≤ 4.9e-4）；其後是發出當下的計畫；Pₜ 等於該次呼叫讀到的觀測（差 0.0）；影像取自同一個觀測 | 通過 | `timeorder.json` |
| 配對（PairSet） | 與盤點相同：158 / 79 / 10，127 / 69 / 9，158 / 79，129 / 70 | 完全相同；`gi` 指向 `comp.pairs.cells()`，第一階段的 bootstrap 直接可用 | 通過 | `pairs_check.json` |
| 訓練程式 | 不改第一階段的檔案就能在 π0.5 上訓練 | `rq3_run.py` 用 `--root`、`--dataset`、`--vis`、`--cutoffs` 即可，不需要包裝程式；全部輸入的形狀與標準化檢查通過 | 通過 | `trainer_check.json`、`rq3_run_plan.txt` |
| Smoke test（M7，第 0 折，seed 0，c′ = 26，lr 1e-3、wd 1e-4） | 訓練完成 | 驗證損失 0.272，第 3 個 epoch 最佳，共 13 個 epoch，1.28 秒，GPU 記憶體峰值 979 MiB | 完成 | `smoke_model.json` |
| 完整重現的時間 | — | LSTM 840 個模型約 0.37 個模型小時（每個都跑滿 100 個 epoch 時 2.6）；4 個 worker 的牆鐘時間約 0.3 小時（最壞 0.85） | 推估 | `replication_estimate.json` |

## 名詞與符號

| 名詞 | 意思 |
|---|---|
| server A、B、C、D | 四台 server，依 `hosts.env` 中 `GPU_HOSTS` 的順序（第二階段的共同標記）。server B 是 parts 1-3 的 rollout 主機（π0.5 的 1,500 筆都在它的 GPU 1 上跑；它的 GPU 0 有故障，永遠不用）；server D 無法逐位元重現物理模擬（`01_rendering/pilot.md`，該文件的標記不同） |
| 呼叫、c′ | π0.5 每 5 個環境步呼叫一次 Policy，第 t 次呼叫在第 5t 步（t 從 0 起算）。cutoff c′ 表示用第 0 到第 c′−1 次呼叫。對齊後的時點 c′ = 2c：26（SmolVLA c = 13，主時點）與 50（c = 25）；對齊方式的敏感度 c′ = 2c − 1：25 與 49（追加約定更動紀錄 2） |
| A、P、V₀、Vₜ | 沿用原預先約定：A 是該次呼叫發出的 Action Chunk（被執行的第 0 列，50 步 × 7 維 = 350），P 是該次呼叫時 Policy 讀到的 Proprioception（8 維），V₀、Vₜ 是第 0 次與第 t 次呼叫的影像特徵（agent-view 與 wrist 兩個視角，Frozen DINOv3 ViT-B/16 的 CLS 與 patch 平均，共 3,072 維） |
| L | 一筆 episode 存下的呼叫數，min(n_calls, 50) |
| 精確重播 | 第一階段 `render_frames.py` 的規則：10 個 settle step 後的狀態與 float64 紀錄逐位元相同、全程不需錨定、重播 qpos 與紀錄差 ≤ 1e-6，同時重現的 Proprioception 與 `call_state` 差 ≤ 1e-4。不符合的 episode 拒絕輸出 |
| 渲染雜訊 | 同一個狀態渲染兩次時的差異：第一階段為最大 2 個灰階、只在極少數像素 |

## 1. 影像

**做法**：`complementarity/scripts/p5_render.py` 從自己的程式呼叫第一階段的 `comp.render.EpisodeRenderer`（沒有修改），對 1,500 筆 episode 重播第 0 到第 min(n_calls, 50)−1 次呼叫，存下兩個視角的影像。每筆都套用第一階段的精確重播規則；任何一筆不符合就記錄在 `errors.jsonl`、不寫影像檔。啟動時先做兩個只用 CPU 的主機自我檢查：第一階段的 `render_frames.host_selftest()`（SmolVLA 試跑 episode）與同樣的檢查套在第一筆 π0.5 試跑 episode 上；任一個不精確就整批停止。

**主機**：`gpu_status.sh` 每次的 PICK 都是 server C 的 GPU 0（RTX 4090），它是能精確重現物理模擬的主機之一（A、B、C），所以照用。三次執行的自我檢查都精確（settle 差 0.0、錨定 0 次、qpos 差 1.18e-7 與 1.19e-7；`render_status.json` 的 `host_runs`）。三次執行：4 筆測試（`--limit 4`）、盤點試跑的 20 筆（`--set pilot`）、其餘 1,476 筆（tmux `comp-p5render`，8 個 worker，882.8 秒，78.8 calls/s）。三次用的是同一個還原函式；中間只加了選項。

| 檢查 | 實測 |
|---|---|
| 有影像檔的 episode | 1,500 / 1,500；拒絕或錯誤 0 筆（`errors.jsonl` 沒有任何一行） |
| settle 後狀態與紀錄的差 | 最大 0.0（每一筆都逐位元相同） |
| 錨定次數 | 0 |
| 重播 qpos 與紀錄的最大差 | 1.19e-7 |
| Proprioception 與 `call_state` 的最大差 | 位置 5.96e-8 m、夾爪 1.86e-9、姿態 1.19e-7 |
| 觀測取樣的子步 | 全部在第 24 個子步（與 SmolVLA 相同） |
| 檔案內容（key、呼叫數 = min(n_calls, 50)、`call_idx`、`call_t` = 5i、形狀、沒有全黑影像） | 1,500 / 1,500 |
| 呼叫數 / 影像數 / 大小 | 70,765 / 141,530 / 10.40 GB |

來源：`render_status.json`（由 manifest 彙總）、`frames_check.json`（重新讀每一個影像檔）。

**GPU 型號的檢查（不是預先約定的檢查）**：盤點時的試跑影像是在 server B 的 GPU 1（RTX 3090，也就是 π0.5 rollout 用的 GPU）上渲染的。其中 199 次呼叫曾用 π0.5 本身重算紀錄中的影像嵌入來檢查：只用單一一次渲染時，199 次中 197 次逐位元相同；不同的 2 次改用另一次渲染後，2 次中 1 次逐位元相同，剩下 1 次無法證明（[`inventory.md`](inventory.md) 第 5 節）。這次在 RTX 4090 上重新渲染同樣 20 筆，逐像素比較：989 次呼叫、1,978 張影像中有 8 張不同，共 15 個像素（全部 1.30 億個像素中），差都是 1 個灰階；20 筆中 15 筆完全相同。這與同一張 GPU 渲染兩次的差異同一量級（盤點：最大 1 個灰階，2 張影像共 8 個像素）。來源：`frames_vs_probe_serverC_gpu0.json`、`.csv`。全部 1,500 筆的影像沒有逐一用 π0.5 本身檢查。

## 2. 影像特徵

**做法**：第一階段的 `scripts/extract_features.py` 已有 `--frames-dir` 與 `--feats-dir`，直接指向 `$COMP_WORK/pi05/frames` 與 `$COMP_WORK/pi05/feats/dinov3_vitb16`，所以不需要另寫 `p5_features.py`。同一個 Frozen DINOv3 ViT-B/16、同樣的特徵格式（`agent_cls`、`agent_pm`、`wrist_cls`、`wrist_pm`，各為 (n, 768) float16）。`gpu_status.sh` 的 PICK 是 server D 的 GPU 0（RTX 4090），照用（特徵不受 server D 物理模擬的問題影響）；以 `--watch` 與還原同時進行（tmux `comp-p5feats`），還原結束後 13 秒內完成。

| 檢查 | 實測 | 來源 |
|---|---|---|
| `--sanity`（權重與檔案相同；同一輸入兩次結果相同；不同影像特徵不同；無 NaN；無 overflow） | 全部通過；batch 1 與整批的 CLS 差 8.6e-6；特徵最大絕對值 5.68 | `feats_sanity.json` |
| 特徵檔 | 1,500 / 1,500，`COMPLETE`；float16 overflow 0 筆 | `feats_status.json` |
| 重算 20 筆隨機 episode（`default_rng(20261216)`，917 次呼叫，server B GPU 1，RTX 3090） | 與存下的特徵最大差 0.00195；轉成 float16 前的 float32 值與存下的值最大差也是 0.00195；逐位元相同 0 / 20 筆 | `feats_recompute.json`、`.csv` |

解讀：重算用的是另一個 GPU 型號（3090，抽取時是 4090），float32 的計算差異經 float16 捨入後在部分數值上進到相鄰的 float16 值。0.00195 是 float16 在 2 到 4 之間的間距，也是 4 到 8 之間間距的一半，所以差都在一次 float16 捨入以內。這次沒有在抽取用的同型 GPU 上重算，所以「同一張 GPU 逐位元重現」沒有驗證。

## 3. 資料集

**檔案**（`$COMP_WORK/pi05/rq3/`，由 `p5_build_dataset.py` 產生）：`dataset.npz`（56.6 MB）與 `vis_dinov3_vitb16.npy`（(1500, 50, 3072) float16，460.8 MB）。欄位名稱與慣例與 SmolVLA 的 `$COMP_WORK/rq3/dataset.npz` 相同，所以 `comp.rq3_data.load_dataset` 與 `comp.rq3_train` 不必修改：

| 欄位 | 內容 |
|---|---|
| A | (1500, 50, 350) float16：`chunks_env` 第 0 列（`meta.json` 的 `row_layout` 第 0 列為 "requested instruction, noise eps0 (EXECUTED)"）攤平，超過 L 為 0 |
| P | (1500, 50, 8) float32：`call_state`，超過 L 為 0 |
| L、n_calls | L = min(n_calls, 50)：最小 29、最大 50，787 筆為 50 |
| fail | 1 = 失敗；141 筆 |
| keys、stems | π0.5 的 key（與 SmolVLA 的 key **字串相同但指不同的 episode**） |
| task_id、tasks | tasks 是排序後的任務字串，與 SmolVLA 資料集的 `tasks` 完全相同；task_id 是它的索引。**不是** π0.5 `episodes.jsonl` 的 `task_id`（LIBERO 順序，盤點文件的各任務表用的是這個），後者另存為 `task_id_libero`，只供對照 |
| cell_id | (任務, init) 在 `comp.pairs.cells()` 中的索引（0–499），所以第一階段的 bootstrap 權重直接適用 |
| fold | SmolVLA 同一場景的測試折（`comp.data.folds()`）；沒有用到 π0.5 的任何成敗 |
| in_E、seed、init | in_E 全為 1（盤點：500 個場景的三筆重複試驗起始狀態完全相同）；seed 0–2；init 0–49 |

列的順序依（任務字串, init, seed）。

**檢查**（`p5_build_dataset.py check` 獨立重新讀原始檔、特徵檔與 SmolVLA 的資料，來源 `dataset_check.json`；建檔時的檢查在 `dataset_build.json` 與 `vis_build.json`）：

| 檢查 | 實測 |
|---|---|
| A、P 與原始檔逐位元相同，超過 L 為 0，L 與 n_calls 正確 | 1,500 / 1,500 |
| `chunks_env` 第 0 列的前 k 步與逐步動作 | 最大差 4.9e-4（float16 捨入；容許 1e-3）。第 1 列（空指令）在每筆 episode 中最大差的最小值 0.10，所以第 0 列才是被執行的那一列 |
| 每 5 步呼叫一次；n_calls、T 與 `episodes.jsonl` 相同 | 1,500 / 1,500 |
| 標籤與 `episodes.jsonl` 相同 | 1,500 / 1,500；成功 1,359、失敗 141 |
| cell_id、task_id 與任務字串、init 相符 | 1,500 / 1,500 |
| `tasks` 與 SmolVLA 資料集的 `tasks` 相同 | 是 |
| V 與特徵檔逐值相同；超過 L 為 0；V 的第 0 次呼叫等於特徵檔的第 0 列；無 NaN | 不符 0 筆 |
| 第 0 次呼叫的影像在同場景三筆之間 | 500 / 500 個場景逐位元相同 |
| V₀ 在同場景三筆之間 | 490 / 500 個場景逐位元相同；其餘 10 個最大差 4.9e-4（1 個 float16 ulp）。原因推測是批次組成：每筆 episode 的影像分批編碼，同一張影像在不同的 batch 形狀下 float32 結果有微小差異，經 float16 捨入後偶爾進到相鄰值。這是推論，沒有用實驗驗證 |

## 4. 折與驗證場景

| 測試折 | 場景 | episode | 訓練 / 驗證 / 測試 episode | 與 SmolVLA `splits.json` 的場景 |
|---|---:|---:|---|---|
| 0 | 100 | 300 | 960 / 240 / 300 | 訓練、驗證、測試場景都相同 |
| 1 | 100 | 300 | 960 / 240 / 300 | 同上 |
| 2 | 100 | 300 | 960 / 240 / 300 | 同上 |
| 3 | 100 | 300 | 960 / 240 / 300 | 同上 |
| 4 | 100 | 300 | 960 / 240 / 300 | 同上 |

每個場景沿用 SmolVLA 同一場景的測試折；驗證場景由第一階段的 `rq3_data.make_split`（同一個亂數種子、各任務內 20%）在 π0.5 資料上重新抽出，結果與 SmolVLA 的驗證場景完全相同（因為場景、任務與折都相同）。來源：`dataset_check.json`（`splits_equal_smolvla`）、`trainer_check.json`（`splits`）。

## 5. 時間順序（比照追加約定 B1）

**程式依據**：π0.5 的 rollout（`aprollout/rollout_pi05.py`）與 SmolVLA 共用 `vlafd.rollout.run_episode`：每次呼叫前先用目前的觀測取兩張影像與 8 維 `state`，呼叫 Policy，把被執行的 chunk 的前 `replan` = 5 步放進佇列，之後才 `env.step`；觀測永遠是前一個 env step 回傳的。記錄器（`rollout_pi0.LeanScorerRecorder`）在呼叫當下存下 `state`（→ `call_state`）與兩列 chunk 的 env 空間版本（→ `chunks_env`），並斷言第 0 列等於被執行的 chunk（`post_row0_maxdiff` ≤ 1e-6）。

在第 t 次呼叫（環境步數 5t）：

| 輸入 | 是什麼 | 何時已知 |
|---|---|---|
| Vₜ | Policy 在這次呼叫讀到的兩張影像：`env.step(action[5t − 1])` 回傳的觀測（第 0 次：最後一個 settle step 回傳的），在該 env step 的第 24 個子步取樣 | 呼叫之前 |
| Pₜ | 同一個觀測中的末端位置、姿態與夾爪 | 呼叫之前 |
| Aₜ | 這次呼叫**輸出**的 chunk（第 0 列，50 步 × 7 維）。前 k = min(5, T − 5t) 步接著被執行，其餘 45 步是發出當下的計畫，之後被下一次呼叫取代 | 呼叫的輸出 |

**資料抽查**：40 筆 episode（`default_rng(20261216)`），2,130 次呼叫。來源：`timeorder.json`（逐筆在 `timeorder_episodes.csv`）。

| 檢查 | 實測 | 判定 |
|---|---|---|
| 每 5 步呼叫一次（`call_t = 5i`），`replan = 5` | 40 / 40 筆 | 符合 |
| Aₜ 前 k 步 = 記錄的逐步動作 | 最大差 4.9e-4（float16 捨入） | 符合 |
| 每次呼叫被執行的步數 | 5；只有每筆最後一次呼叫可能是 1–4（不是最後一次而 k ≠ 5 的呼叫：0 次） | 符合 |
| Aₜ 第 k 步之後的計畫 vs. 那些步數實際被執行的動作（由後面的呼叫發出） | 2,090 次呼叫中沒有任何一次相同（差 ≤ 1e-3 的 0 次）；各呼叫最大差的最小值 0.023、中位數 0.56 | 後段是發出當下的計畫，不是執行紀錄 |
| Pₜ（t ≥ 1）= `env.step(action[5t − 1])` 的觀測：位置、夾爪 | 差 0.0、0.0 | 符合 |
| Pₜ 的姿態 = 由 `eef_quat[5t − 1]` 算出的 axis-angle | 最大差 2.5e-7（`eef_quat` 以 float32 儲存） | 符合 |
| Pₜ 與第一個動作執行之後的末端位置 `eef[5t]` | 差（各筆 episode 的中位數，再取 40 筆的中位數）6.2e-3 m | Pₜ 不是之後的狀態 |
| 影像檔、特徵檔的 `call_t` = episode 的 `call_t` | 40 / 40、40 / 40 | 符合 |
| 資料集的 A、P = 原始檔 | 40 / 40、40 / 40（全部 1,500 筆見第 3 節） | 符合 |
| 還原影像時一併重現的 Proprioception vs. `call_state`（全部 1,500 筆） | 位置 5.96e-8 m、夾爪 1.86e-9、姿態 1.19e-7；錨定 0；取樣子步一律第 24 步 | 影像與 Pₜ 來自同一個觀測 |

結論：第 t 次呼叫的 Aₜ、Pₜ、Vₜ 都在該次呼叫當下已知；在 cutoff c′ 評分（第 c′−1 次呼叫）時，監控器讀到的只有第 0 到第 c′−1 次呼叫當下已知的資訊。與 SmolVLA（X2a）唯一的差別是間隔 5 步而不是 10 步。

## 6. 配對

`comp.p5_data.build_pairs(c)` 回傳 `comp.pairs.PairSet`：同一場景中的（一次失敗, 一次成功），成功那次在 cutoff 時仍在執行（`n_calls ≥ c′`），規則與 `comp.pairs.build_pairs` 相同；`gi` 是 `comp.pairs.cells()` 的索引，所以 `comp.pairs.bootstrap`、`evaluate`、`difference` 用同一組 2,000 次重抽權重，直接適用。來源：`pairs_check.json`，逐對在 `pairs_c26.csv`、`pairs_c50.csv`、`pairs_c25.csv`、`pairs_c49.csv`，各任務在 `p5_pairs_by_task.csv`（任務依排序後的順序）。

| c′ | 對齊的 SmolVLA c | 環境步數 | 配對 / 場景 / 任務 | 盤點 | 各測試折的配對數（0–4） |
|---|---|---:|---|---|---|
| **26（主時點）** | 13 | 130 | **158 / 79 / 10** | 相同 | 36, 36, 28, 32, 26 |
| 50 | 25 | 250 | 127 / 69 / 9 | 相同 | 30, 24, 25, 27, 21 |
| 25（敏感度） | 13 | 125 | 158 / 79 / 10 | 相同 | 36, 36, 28, 32, 26 |
| 49（敏感度） | 25 | 245 | 129 / 70 / 9 | 相同 | 30, 25, 25, 27, 22 |

另外確認：每一對的失敗與成功都在同一個場景、標籤正確、成功那次在 cutoff 時仍在執行；c′ = 26 與 50 都成立的配對是 127 對、69 個場景（與盤點相同）。bootstrap 的機制只用**合成的**配對值檢查：全部配對值為 0.5 時點估計與四個區間端點都是 0.5；固定的亂數配對值下，程式庫的重抽分布與用權重矩陣直接算的結果差 0.0，沒有任何重抽是空的。

補充（不是預先約定的檢查）：第二階段的配對表程式 `comp.pairing.build_pair_table` 接受任何同格式的 episode 表；`comp.p5_data.episode_frame()` 提供 π0.5 的版本。它的 Within-scene 部分與上表的 PairSet 完全相同（四個 cutoff 都是），Cross-scene / Same-task 在 c′ = 26 為 2,899 / 3,057 對，c′ = 50 為 1,914 / 2,041 對。追加約定更動紀錄 2 把這些列為「若能沿用現有程式」的補充。

## 7. 訓練程式

**結論：不需要包裝程式。** `scripts/rq3_run.py` 已有 `--root`、`--dataset`、`--vis`、`--cutoffs`。訓練路徑上沒有任何地方用到 `rq3_data.T_MAX = 25` 或 `rq3_data.CUTOFFS = (13, 25)`：序列長度來自資料集（`DevData.T = A.shape[1] = 50`），`load_dataset` 只斷言 V 的形狀等於 (N, A 的長度, 3072)，`make_split` 讀資料集的 `fold` 與 `cell_id`，`write_splits` 寫在 `--root` 之下。`T_MAX` 只出現在 `rq3_build_dataset.py`、`rq3_selftest.py`、`ou_*.py`（這些不用在 π0.5 上）。`p5_run.py` 只是檢查與 smoke test，不是訓練的入口。

**檢查**（`p5_run.py check`，server B GPU 1，來源 `trainer_check.json`）：照 `rq3_run.do_train_worker` 的方式載入（`mmap_vis=False`，整個資料放上 GPU），對 M4、M6、M7 與 c′ = 26、50、25、49：

| 檢查 | 實測 |
|---|---|
| LSTM 輸入的形狀 | 每個欄位 (64, c′, 維度)；共用輸入 (64, c′, 11)（任務 one-hot 10 + 呼叫序號 ÷ 50） |
| 呼叫序號輸入的最後一個值 | (c′ − 1) / 50：c′ = 26 為 0.50，c′ = 50 為 0.98（SmolVLA c = 25 為 0.48） |
| 輸入與標準化統計量（只用訓練場景）有限 | 全部 |
| M6 的 Vₜ 欄位 = V₀；M7 的 Vₜ 欄位 ≠ V₀ | 是 |
| M6 與 M7 架構相同 | 參數量 954,241 |
| Logistic Regression 摘要特徵 | A 1,050 維、P 24 維、每個影像欄位 9,216 維（前 min(L, c′) 次呼叫的平均、最後一次、全距） |
| 測試標籤以 NaN 交給擬合程式；任務內打亂保持各任務的失敗數 | 是、是 |

**plan（不訓練，只列工作數）**：`rq3_run.py train ... --plan` 在 π0.5 的 root 上執行，輸出存在 `rq3_run_plan.txt`。主要 run（M4、M6、M7；LSTM 與 LR；c′ = 26、50、25、49）共 780 個工作（LSTM 720 = 3 組 × 4 時點 × 5 折 × 3 seed × 4 組超參數；LR 60 = 3 × 4 × 5），打亂標籤的 run（M6、M7，c′ = 26，LSTM）120 個工作。plan 的時間用的是預設值（每個 LSTM 30 秒），不是實測。

**Smoke test**（`p5_run.py smoke`，server B GPU 1，RTX 3090，來源 `smoke_model.json`）：M7、第 0 折、seed 0、c′ = 26、learning rate 1e-3、weight decay 1e-4，以 `rq3_train.fit_lstm` 訓練到 early stopping 結束。

| 量 | 值 |
|---|---|
| 訓練 / 驗證 episode | 960 / 240 |
| 最佳驗證損失（BCE，逐呼叫平均） | 0.272 |
| 最佳 epoch | 第 3 個（程式中 `best_epoch = 2`，從 0 起算） |
| 跑了幾個 epoch | 13（patience 10） |
| 訓練時間 | 1.28 秒（每個 epoch 0.098 秒） |
| GPU 記憶體峰值（`torch.cuda.max_memory_allocated`） | 979 MiB |

沒有對任何 episode 計分，模型沒有存檔。

**完整重現的時間推估**（`p5_run.py estimate`，來源 `replication_estimate.json`）：以 smoke test 的每個 epoch 時間為基準，依 c′ / 26 放大序列長度，依第一階段 M4、M6 相對於 M7 的每 epoch 時間比例（0.78、0.64）調整，epoch 數取第一階段的中位數（M4 20、M6 與 M7 12）。這些換算都是假設，不是量測。

| 工作 | 模型數 | 推估 |
|---|---:|---|
| LSTM：M4、M6、M7 × 4 個時點 × 5 折 × 3 seed × 4 組超參數 | 720 | — |
| LSTM：打亂標籤的 M6、M7，c′ = 26 | 120 | — |
| LSTM 合計 | 840 | 0.37 個模型小時（每個都跑滿 100 個 epoch：2.6） |
| LR：M4、M6、M7 × 4 個時點 × 5 折 | 60 | 約 0.2 個 CPU 小時（第一階段每個中位數 2–33 秒，這裡以 25 秒的一半計） |
| 牆鐘時間（4 個 worker 共用一張 GPU，再加上 LR） | | 約 0.3 小時（最壞 0.85 小時） |

不含每個模型結束後對全部 1,500 筆計分與存檔的時間、程序啟動與資料搬上 GPU 的時間（smoke test 中約 0.8 秒），也不含評估與 bootstrap。

## 8. 硬碟

| 位置（`$COMP_WORK/` 之下，不進 git） | 大小 |
|---|---|
| `pi05/frames/`（1,500 個影像檔與 manifest） | 10.40 GB |
| `pi05/feats/dinov3_vitb16/` | 0.44 GB |
| `pi05/rq3/`（`dataset.npz`、`vis_dinov3_vitb16.npy`） | 0.52 GB |
| `pi05/logs/` | 0.3 MB |
| 合計 `pi05/` | **11.36 GB**（預算 13 GB） |
| `pi05_probe/`（盤點的暫存，保留） | 0.29 GB |

`pi05_probe/` 保留，因為第 1 節的 GPU 型號檢查與盤點的 `emb` 檢查都以它的影像為參照，查核時可能需要重跑。

**注意**：完整重現會在 `pi05/rq3/runs/` 寫入每個模型的權重與逐次分數。依第一階段的檔案大小（M7 的 `.pt` 3.9 MB、M4 1.7 MB，逐次分數 0.15–0.3 MB），840 個 LSTM 約 3 GB，會超過本項目 13 GB 的預算。下一個工作項目需要自己的硬碟預算；影像檔訓練時用不到（特徵已抽好），若要騰出空間可以考慮刪除，但會失去重新編碼與影像檢查的依據。

## 9. 重現的指令（下一個工作項目）

在 server 上 `source <mirror>/complementarity/env.sh`；每次 GPU 工作前在本機跑 `bash complementarity/tools/gpu_status.sh 8000`，export 它 PICK 的變數，超過五分鐘的工作放進以 `comp-` 開頭的 tmux session，`nice -n 10`。

```bash
R=$COMP_WORK/pi05/rq3
P="nice -n 10 $COMP_PY -B complementarity/scripts/rq3_run.py"
OPT="--root $R --dataset $R/dataset.npz --vis $R/vis_dinov3_vitb16.npy"
# 主要 run：M4、M6、M7，LSTM 與 LR，對齊的 c' = 26、50 與敏感度 c' = 25、49（780 個工作）
$P train $OPT --run main --groups M4,M6,M7 --probes lstm,lr --cutoffs 26,50,25,49 --workers 4 --threads 1
# 打亂標籤（追加約定更動紀錄 2 的檢查）：M6、M7，c' = 26（120 個工作）
$P train $OPT --run negctl_M6M7 --groups M6,M7 --probes lstm --cutoffs 26 --shuffle-labels --workers 4 --threads 1
# 每筆 episode 只取它所屬測試折模型的分數（不需要配對；CPU）
E="nice -n 10 $COMP_PY -B complementarity/scripts/rq3_eval.py"
CUDA_VISIBLE_DEVICES="" $E scores --root $R --dataset $R/dataset.npz --run main --groups M4,M6,M7 --probes lstm,lr --cutoffs 26,50,25,49
CUDA_VISIBLE_DEVICES="" $E scores --root $R --dataset $R/dataset.npz --run negctl_M6M7 --groups M6,M7 --probes lstm --cutoffs 26
```

分數檔寫在 `$R/scores/<run>/<probe>-<group>-c<c′>.npz`（格式見 `rq3_eval.py` 開頭）。Same-scene AUROC 與差值用 `comp.pairs.evaluate(scores, comp.p5_data.build_pairs(c′), tol=1e-6)` 與 `comp.pairs.difference(...)`，**一定要傳入 PairSet 物件**（見第 10 節）。

本項目自己的步驟（已執行）：

```bash
export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>      # gpu_status.sh；只在 server A、B、C
$COMP_PY -B complementarity/scripts/p5_render.py --workers 8 --server-label <A|B|C>
CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_render.py --status --out-json $COMP_WORK/out/08_second_policy/render_status.json
CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py frames-vs-probe --tag _serverC_gpu0
CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py frames-check
export CUDA_VISIBLE_DEVICES=<i>                                 # gpu_status.sh
F="--frames-dir $COMP_WORK/pi05/frames --feats-dir $COMP_WORK/pi05/feats/dinov3_vitb16"
$COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 $F --sanity --out-json $COMP_WORK/out/08_second_policy/feats_sanity.json
$COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 $F --watch --poll 30
$COMP_PY -B complementarity/scripts/p5_selftest.py feats-recompute
export CUDA_VISIBLE_DEVICES=""
$COMP_PY -B complementarity/scripts/p5_build_dataset.py dataset
$COMP_PY -B complementarity/scripts/p5_build_dataset.py feats
$COMP_PY -B complementarity/scripts/p5_build_dataset.py check
$COMP_PY -B complementarity/scripts/p5_selftest.py timeorder
$COMP_PY -B complementarity/scripts/p5_selftest.py pairs
export CUDA_VISIBLE_DEVICES=<i>                                 # gpu_status.sh
$COMP_PY -B complementarity/scripts/p5_run.py check
$COMP_PY -B complementarity/scripts/p5_run.py smoke
CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_run.py estimate
# rq3_run_plan.txt：上面的 rq3_run.py train 指令加 --plan（只列工作數，不訓練）
```

## 10. 下一個工作項目不能假設的事

1. **不要用整數 cutoff 呼叫 `comp.pairs`。** `comp.pairs.evaluate(scores, 26)`、`difference(..., 26)`、`evaluate_new` 與 `build_pairs(26)` 會建立 **SmolVLA** 的配對。π0.5 的 key 與 SmolVLA 的 key 是同樣的字串（seed 0–2），所以可能不會報錯而得到錯的數字。一律傳入 `comp.p5_data.build_pairs(c′)` 的 PairSet。
2. **`rq3_eval.py` 只有 `scores` 可以用在 π0.5 上。** `report`、`vision`、`swap`、`aggdiag`、`explore`、`negsummary` 內部都呼叫 `CP.build_pairs(c)`（SmolVLA），`explore` 與 `report` 還會讀 SmolVLA 的偵測器分數（STAC-Single 等，π0.5 沒有）。這些需要自己的評估程式。
3. **`comp.pairing.eligible_pairs` 綁定 SmolVLA。** Cross-scene / Same-task 要用 `comp.pairing.build_pair_table(comp.p5_data.episode_frame(), c′, n_scenes_total=500)`（第 6 節）。
4. **資料集的 `task_id` 是排序後的任務順序**（與 SmolVLA 資料集相同），不是盤點表格用的 LIBERO 順序；兩者的對應在 `dataset.npz` 的 `task_id_libero`。
5. **呼叫序號輸入沒有改。** 共用輸入的呼叫序號仍是「序號 ÷ 50」（第一階段的程式），所以 c′ = 50 時範圍是 0 到 0.98，而 SmolVLA c = 25 是 0 到 0.48；在同一個環境步，π0.5 的值是 SmolVLA 的兩倍。這是「相同設定」的字面意思，沒有另外調整。
6. **`rq3_data.T_MAX` 仍是 25。** 訓練路徑不用它，但 `rq3_build_dataset.py`、`rq3_selftest.py`、`ou_eval.py`、`ou_selftest.py` 會用；不要把這些用在 π0.5 的資料上。
7. **影像是在 server C 的 RTX 4090 上還原的**，不是 rollout 用的 RTX 3090。試跑 20 筆與 3090 上的影像差不超過 1 個灰階（第 1 節），但全部 1,500 筆只有物理狀態的精確重播檢查，沒有逐一用 π0.5 本身檢查。
8. **特徵是在 server D 的 RTX 4090 上抽的**；在別的 GPU 型號上重算會有 float16 捨入量級的差（≤ 0.00195）。V₀ 在同場景三筆之間有 10 個場景不是逐位元相同（最大差 4.9e-4）。
9. **失敗很少**：141 筆，各測試折的測試 episode 中有 23 到 35 筆失敗；配對數只有 SmolVLA 的 13% 到 16%，任務 8（KITCHEN_SCENE8）占了 34% 到 43% 的配對（盤點文件）。追加約定更動紀錄 2 要求一併報各任務的值與每次排除一個任務後的差值。
10. **驗證場景與 SmolVLA 相同。** π0.5 的訓練、驗證、測試場景與 SmolVLA 的 `splits.json` 完全相同；`rq3_run.py train` 會在 `$COMP_WORK/pi05/rq3/splits.json` 另寫一份。
11. **硬碟**：見第 8 節，完整重現的模型檔約 3 GB，超過本項目的預算。
12. 這份資料只能用來重訓 M4、M6、M7；**One-Update 模型不在這一項之內**（追加約定更動紀錄 2）。

## 資源與執行紀錄

- GPU：每次啟動前都在本機執行 `gpu_status.sh`，表格已附加到 `complementarity/local/gpu_dispatch.log`，照 PICK 執行。
  - 影像還原（3 次啟動：4 筆測試、20 筆試跑、全部）：PICK 都是 server C GPU 0，它是唯一的 GPU；EGL 渲染不列在 `nvidia-smi` 的 compute 程序中，執行時 GPU 0 的記憶體用量約 2.0 GB。
  - 特徵 sanity 與抽取（2 次）：PICK 都是 server D GPU 0（唯一的 GPU）；`nvidia-smi` 確認抽取程序在 GPU 0（1,982 MiB）。
  - 特徵重算、訓練檢查、smoke test（3 次）：PICK 都是 server B GPU 1；`nvidia-smi` 以 GPU UUID 確認特徵重算與 smoke test 的程序在 GPU 1（1,794 MiB、1,452 MiB）。訓練檢查（`p5_run.py check`）這一次 GPU 啟動**沒有 `nvidia-smi` 的確認**：它在 45 秒內結束，取樣時沒有看到它，程式內也沒有記下 GPU UUID，所以不符合規則 2「每次啟動都確認」。它只由 `CUDA_VISIBLE_DEVICES=1` 與當時 dispatch 表的 PICK（server B 1）保證。這一點不影響任何數字。server B 的 GPU 0（EXCLUDED）沒有使用。
- 只用 CPU 的步驟（資料集、檢查、時間順序、配對、plan）在 server A 上執行，`CUDA_VISIBLE_DEVICES=""`、`nice -n 10`、BLAS 4 執行緒、至多 8 個 worker。
- 只讀 parts 1-3 run 目錄的 `data/pi05_nominal/campaign6_valid`、SmolVLA 的 episode 表與折（經 `comp.data`），以及 `$COMP_WORK/rq3/dataset.npz`、`splits.json`（唯讀）；所有輸出都在 `$COMP_WORK/pi05/` 與 `$COMP_WORK/out/08_second_policy/`。
- 程式：`complementarity/src/comp/p5_data.py`、`complementarity/scripts/p5_render.py`、`p5_build_dataset.py`、`p5_selftest.py`、`p5_run.py`；第一階段的檔案都沒有修改。

## 更正紀錄

2026-12-17，依查核筆記 [`p2_x3_prep.md`](../05_audit/p2_x3_prep.md) 第 9 節的三個 minor，數字沒有變動：

1. 第 1 節「199 次呼叫已用 π0.5 本身確認過」說得比數字多，改成單一一次渲染 197 / 199 逐位元相同，其餘依 [`inventory.md`](inventory.md) 第 5 節。
2. V₀ 的容許值改寫成「1 個 float16 ulp」（原本寫 float16 在 6 附近的間距 0.0039，太寬）；差異的原因（批次組成）標明是推論。
3. 訓練檢查那一次 GPU 啟動沒有 `nvidia-smi` 的確認，在「資源與執行紀錄」照實寫明。之後的訓練（[`results.md`](results.md)）在程式內記下 GPU UUID，或以 `nvidia-smi` 確認。
