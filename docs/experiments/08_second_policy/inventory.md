# X3 盤點：第二個 Policy（π0.5，LIBERO-10）能不能重現核心比較

**地位**：第二階段的全部分析都是探索性的（在看過第一階段結果之後才提出，見 [`PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md) 開頭）。本文件只是追加約定 C 要求的盤點（時間上限 60 分鐘），不訓練任何模型、不產生任何 AUROC，也不改動第一階段的兩個主要結果（ΔFusion、ΔVision）。

## 結論與建議

**追加約定 C 的四個條件，依本次量測全部成立，所以依規則建議「在 π0.5 上重現」，不改做 SmolVLA 的逐任務排除檢查。** 這個建議只在第一批（A）與第二批（B）都通過各自的查核之後才生效（追加約定 C 第一句：「選做一項（A、B 都通過查核之後）」）；本文件不判斷 A、B 是否通過。

追加約定 C 的原文：「做 π0.5 重現的條件（全部成立）：在對齊後的主時點至少有 100 對 Same-scene 配對、來自至少 50 個場景；20 筆試跑的影像完全重現；需要的欄位齊全；推估總時間不超過 6 小時。」「否則改做 SmolVLA 的逐任務排除檢查」「只做其中一項。」

| 條件 | 門檻 | 實測 | 判定 | 來源 |
|---|---|---|---|---|
| (1) 配對數 | 對齊後的主時點 ≥ 100 對、≥ 50 個場景 | 主時點 c = 13 對齊為 π0.5 的 c′ = 26：**158 對、79 個場景、10 個任務**。次要時點 c = 25（c′ = 50）：127 對、69 個場景、9 個任務 | 成立 | `inventory.json`（`pi05_pairs`） |
| (2) 20 筆試跑的影像完全重現 | 依第一階段的規則：settle 後狀態逐位元相同、不需錨定、重播 qpos 差 ≤ 1e-6 | **20 / 20 筆精確重播**（settle 差 0.0、錨定 0 次、qpos 最大差 1.19e-7）。另外用 π0.5 自己重算紀錄中的影像嵌入：只用一次渲染的影像時，199 次呼叫中 197 次逐位元相同；不同的 2 次改用另一次渲染的影像後，其中 1 次逐位元相同。剩下 1 次的影像嵌入差距小於負對照（見第 5 節） | 成立（附註見第 5 節） | `replay_state_serverA.json`、`replay_render_serverA_gpu1.json`、`emb_check_*.json` |
| (3) 需要的欄位齊全 | M4、M6、M7 與重播所需欄位都存在 | 全部存在，格式與 SmolVLA 的 episode 檔相同（第 4 節） | 成立 | 第 4 節；`inventory.json`（`per_episode_checks`） |
| (4) 推估總時間 | ≤ 6 小時 | 計算約 1.5 小時（還原與編碼約 25 分鐘、訓練約 20 分鐘，其餘為建資料與評估）；加上改寫程式、自我測試與獨立查核，估計合計約 3.5–4.5 小時 | 成立（含人工估計，見第 6 節） | 第 6 節 |

需要事先知道的限制（不改變判定，但影響重現結果的解讀）：

- **π0.5 的失敗很少**：1,500 筆中只有 141 筆失敗（9.4%），兼有成功與失敗的場景只有 79 個（SmolVLA 在 c = 13 有 188 個場景可配對）。配對數只有 SmolVLA 的 13%（c′ = 26：158 對 vs 1,190 對），區間會寬很多。
- **配對集中在一個任務**：任務 8（KITCHEN_SCENE8，兩個摩卡壺）在 c′ = 26 占 54 / 158 對（34%）、在 c′ = 50 占 54 / 127 對（43%）；任務 4 在 c′ = 50 沒有任何配對。
- 每個測試折只有 21–36 對（第 3 節）。
- π0.5 每 5 個環境步重新規劃一次，c′ = 50 的序列長度是 SmolVLA c = 25 的兩倍；這是不同 Policy 的重現，不是同一個設定的獨立樣本。

## 名詞

| 名詞 | 意思 |
|---|---|
| 場景 | （任務, 初始狀態編號 init）；LIBERO-10 有 10 個任務 × 50 個初始狀態 = 500 個場景 |
| 重複試驗 | 同一場景、不同 noise seed（0、1、2）的 episode |
| 集合 E | 第一階段的定義：同一場景在 reset 後的模擬器狀態完全相同的重複試驗（SmolVLA：2,750 筆） |
| c、c′ | SmolVLA 的 cutoff c 與對齊後的 π0.5 cutoff c′：使用第 0 到第 c′−1 次 Policy Call |
| 有效配對 | 同一場景中的（一次失敗, 一次成功），成功那次在 cutoff 時仍在執行（`n_calls ≥ c′`）。與 `comp.pairs.build_pairs` 相同的規則 |
| 精確重播 | 第一階段 `render_frames.py` 的規則：10 個 settle step 後的狀態與 float64 紀錄逐位元相同、全程不需錨定、重播 qpos 與紀錄差 ≤ 1e-6 |
| server A、B、C、D | 四台 server，依 `hosts.env` 中 `GPU_HOSTS` 的順序（第二階段的共同標記）。server B 是 parts 1-3 的 rollout 主機（SmolVLA 與 π0.5 都在它的 GPU 1 上跑，π0.5 的 `episodes.jsonl` 記錄 1,500 筆都在 GPU 1；它的 GPU 0 有故障，永遠不用）；server D 無法逐位元重現物理模擬。結果檔名中的 `serverA` 是本文件初版沿用 `01_rendering/pilot.md` 的舊標記，指的是 server B；檔名不改，以免查核筆記的引用失效 |

所有檔案在 `complementarity/results/08_second_policy/`，由 `complementarity/scripts/p5_inventory.py`、`p5_replay_pilot.py`、`p5_emb_check.py` 產生。資料只讀自 parts 1-3 run 目錄的 `data/pi05_nominal/campaign6_valid`（π0.5）與 `data/smolvla_nominal/campaign1_valid`、`campaign2_valid`（SmolVLA，用來比對場景）。

## 1. Episode、場景與重複試驗

| 量 | π0.5 | SmolVLA（參考） |
|---|---|---|
| Episode 數 | 1,500（10 個任務 × 50 個 init × 3 個 noise seed） | 3,000 |
| 場景數 | 500，每個場景 3 筆重複試驗 | 500 |
| 成功 / 失敗 | 1,359 / 141 | — |
| 每個場景的失敗數：0 / 1 / 2 / 3 | 408 / 56 / 23 / 13 個場景 | — |
| 兼有成功與失敗的場景 | **79** | — |
| 失敗 episode 的長度 | 全部 500 步（100 次呼叫，`end_reason = max_steps`） | — |
| 成功 episode 的長度 | 144–496 步，中位數 244 步 | — |

來源：`inventory.json`（`episodes`）、`pi05_cells.csv`（逐場景）、`pi05_episodes.csv`（逐 episode）。

**重複試驗是否完全相同的場景（集合 E 的意義）**：是，500 個場景全部是。

| 比較 | 相同的場景數 |
|---|---|
| π0.5 同場景 3 筆之間：reset 後狀態、`set_init_state` 後狀態、settle 後狀態（float64）、模型的 body 位置與姿態、fixture 位置 | 500 / 500 |
| π0.5 同場景 3 筆之間：模型 XML（原始文字） | 236 / 500 |
| 同上，去掉 `<mesh>` 的 `content_type` 屬性之後 | 500 / 500 |
| π0.5 與 SmolVLA seed 0 的同場景 episode：`set_init_state` 後狀態、settle 後狀態、body 位置與姿態 | 500 / 500 |
| 同上，模型 XML（去掉 `content_type` 之後） | 500 / 500 |

XML 唯一的差異是部分 `<mesh>` 元素多了 `content_type="model/vnd.mujoco.msh"` 屬性（重複使用同一個環境時 MuJoCo 寫出的文字差異，不影響物理）。SmolVLA 的集合 E 有同樣的現象：500 個場景中 480 個有原始 XML 的差異，去掉這個屬性後是 0 個（`inventory.json`，`scenes_vs_smolvla_seed0`）。π0.5 的 rollout 對每個 noise seed 都用 seed 0 的 reset 種子（meta：`reset_seed_from_seed = 0`），所以三筆都是同一個場景；SmolVLA 被排除在 E 之外的 250 筆全部是 seed 1（自己的 fixture 擺放），π0.5 沒有這種 episode。因此 **π0.5 的 1,500 筆全部符合集合 E 的定義**。

注意：π0.5 以 bf16 推論，Policy 本身不保證逐位元可重現（meta 的 `nondeterminism` 說明）；同場景三筆的差異來自 flow-matching 的 noise 與這種執行時的變異，與場景無關。

## 2. 每次 Policy Call 的步數與 cutoff 的對齊

| | SmolVLA | π0.5 |
|---|---|---|
| 重新規劃間隔 | 每 10 個環境步（`call_t = 0, 10, 20, …`） | 每 5 個環境步（`call_t = 0, 5, 10, …`；1,500 / 1,500 筆檢查通過） |
| 每次呼叫輸出的 Action Chunk | 50 × 7，執行前 10 步 | 50 × 7，執行前 5 步 |
| 呼叫數 | `ceil(T / 10)`，最多 50 | `ceil(T / 5)`，最多 100（1,500 / 1,500 筆相符） |
| settle step、相機 | 10、256 × 256 | 10、256 × 256 |

換算方式（主要）：**以相同的環境步數預算對齊，c′ = 10c / 5 = 2c**。SmolVLA 的 c = 13 涵蓋前 130 步，對應 π0.5 的 c′ = 26；c = 25（250 步）對應 c′ = 50。

敏感度換算（只列出，不用來判定）：以評分呼叫的時間點對齊。SmolVLA 第 c−1 次呼叫在第 10(c−1) 步，π0.5 在同一步的呼叫是第 2(c−1) 次，所以 c′ = 2c − 1（c = 13 → 25；c = 25 → 49）。兩種換算的配對數幾乎相同（下表）。

## 3. 有效的 Same-scene 配對

| 時點 | 環境步數 | π0.5 配對數 | 場景數 | 任務數 | SmolVLA（同步數）配對數 / 場景數 |
|---|---|---|---|---|---|
| **c′ = 26（對齊 c = 13，主時點）** | 130 | **158** | **79** | 10 | 1,190 / 188 |
| c′ = 50（對齊 c = 25） | 250 | 127 | 69 | 9 | 815 / 151 |
| c′ = 25（敏感度，對齊 c = 13） | 125 | 158 | 79 | 10 | — |
| c′ = 49（敏感度，對齊 c = 25） | 245 | 129 | 70 | 9 | — |

c′ = 50 的 127 對全部也是 c′ = 26 的配對（兩個時點都成立的配對：127 對、69 個場景）。來源：`inventory.json`（`pi05_pairs`、`pi05_pairs_common`、`smolvla_pairs_reference`；SmolVLA 的數字由 `comp.pairs.build_pairs` 產生，與追加約定 A5 的 1,190 / 188 與 815 / 151 相同）。

各任務（配對數 / 場景數）：

| 任務 | π0.5 c′ = 26 | π0.5 c′ = 50 | SmolVLA c = 13 | SmolVLA c = 25 |
|---|---|---|---|---|
| 0 LIVING_ROOM_SCENE2 alphabet soup + tomato sauce | 8 / 4 | 8 / 4 | 140 / 21 | 140 / 21 |
| 1 LIVING_ROOM_SCENE2 cream cheese + butter | 12 / 6 | 7 / 4 | 87 / 12 | 71 / 11 |
| 2 KITCHEN_SCENE3 stove + moka pot | 6 / 3 | 6 / 3 | 30 / 6 | 20 / 4 |
| 3 KITCHEN_SCENE4 black bowl in drawer | 4 / 2 | 3 / 2 | 20 / 5 | 17 / 5 |
| 4 LIVING_ROOM_SCENE5 two mugs on plates | 2 / 1 | 0 / 0 | 245 / 34 | 100 / 19 |
| 5 STUDY_SCENE1 book in caddy | 12 / 6 | 5 / 3 | 30 / 6 | 6 / 1 |
| 6 LIVING_ROOM_SCENE6 mug + pudding | 22 / 11 | 9 / 7 | 233 / 33 | 83 / 19 |
| 7 LIVING_ROOM_SCENE1 soup + cream cheese | 24 / 12 | 23 / 12 | 167 / 23 | 143 / 23 |
| 8 KITCHEN_SCENE8 two moka pots | 54 / 27 | 54 / 27 | 142 / 29 | 142 / 29 |
| 9 KITCHEN_SCENE6 mug in microwave | 14 / 7 | 12 / 7 | 96 / 19 | 93 / 19 |
| 合計 | 158 / 79 | 127 / 69 | 1,190 / 188 | 815 / 151 |

任務編號依 π0.5 的 `task_id`；SmolVLA 的列以任務名稱對應。來源：`pairs_by_task.csv`。

**Scene-grouped folds**：π0.5 沒有自己的折。建議沿用 SmolVLA 的分法：每個 π0.5 場景屬於 SmolVLA 同一場景的測試折（`comp.data.folds()`；已確認 SmolVLA 同一場景的 episode 都在同一折）。這樣每折 100 個場景、300 筆 episode，驗證場景再用 `rq3_data.make_split` 的同一規則從訓練場景中抽 20%。各折的配對數（來源：`pairs_by_fold.csv`）：

| 測試折 | c′ = 26 配對 / 場景 / 任務 | c′ = 50 配對 / 場景 / 任務 |
|---|---|---|
| 0 | 36 / 18 / 8 | 30 / 16 / 8 |
| 1 | 36 / 18 / 7 | 24 / 13 / 4 |
| 2 | 28 / 14 / 6 | 25 / 14 / 6 |
| 3 | 32 / 16 / 6 | 27 / 14 / 6 |
| 4 | 26 / 13 / 6 | 21 / 12 / 6 |

## 4. 欄位

π0.5 的 episode 檔（`campaign6_valid/episodes/libero_10/*.npz`）與 SmolVLA 的 episode 檔有完全相同的 34 個欄位名稱，差別只在列數與維度：

| 用途 | 欄位 | π0.5 | SmolVLA | 檢查 |
|---|---|---|---|---|
| A（M4、M6、M7） | `chunks_env` | (K, 2, 50, 7) float16；第 0 列 = 執行的 chunk（`row_layout`：requested instruction, EXECUTED） | (K, 6, 50, 7)，第 0 列執行 | 第 0 列與逐步 `action` 的最大差 4.9e-4（float16 捨入；第一階段的容許值 1e-3） |
| P（M4、M6、M7） | `call_state` | (K, 8) float32 | (K, 8) | 與第 `call_t − 1` 步的 `eef`、`grip` 差 0.0（與 SmolVLA 相同的對應） |
| 呼叫時點 | `call_t` | (K,)，每 5 步 | 每 10 步 | 1,500 / 1,500 |
| 逐步動作 | `action` | (T, 7) float32 | 同 | — |
| 模擬器狀態 | `sim_state`（T, 45–123 依任務）float32；`sim_state_after_reset`、`sim_state_after_init`、`sim_state_settled` float64 | 同 | 同 | 第 5 節的重播 |
| 模型與場景 | `model_xml_zlib`、`body_names`、`model_body_pos`、`model_body_quat`、`fixture_names/pos/quat` | 同 | 同 | 第 1 節 |
| 相機設定 | meta：`camera = 256`、`settle_steps = 10`、`bddl`；環境為 LIBERO `OffScreenRenderEnv`（與 SmolVLA 共用 `vlafd.rollout.run_episode`） | 同 | 同 | 第 5 節 |
| 標籤 | `episodes.jsonl` 的 `success`、`T`、`n_calls` | 同 | 同 | 與 npz 相符 |
| Policy 自己的影像嵌入（只用於第 5 節的檢查） | `emb` (K, 1, 4, 2048) float16 | — | (K, 2, 4, 960) | — |

A 的維度：兩個 Policy 都是 50 × 7 = 350（`rq3_data.A_DIM = 350`），P 都是 8 維；但 π0.5 的每個 chunk 只有前 5 步會被執行（SmolVLA 前 10 步）。影像（V₀、Vₜ）不在紀錄中，必須重播還原（第 5 節）。

要重現第一階段的流程，以下部分必須改（第一階段的檔案不能改，所以全部用新的 `p5_*` 包裝程式）：

| 第一階段的程式 | 寫死的部分 | 需要的處理 |
|---|---|---|
| `comp/render.py` | `l10_episodes()`、`pilot_episodes()` 只列 SmolVLA 的兩個 campaign 並斷言 3,000 筆；`N_CALLS_MAX = 25` | `EpisodeRenderer.render_episode` 本身不必改，傳入 `n_max = 50` 即可（`p5_replay_pilot.py` 已經這樣用） |
| `scripts/render_frames.py` | 輸出到 `$COMP_WORK/frames`（不可寫入）；episode 清單是 SmolVLA | 新的包裝程式，輸出到自己的目錄；主機自我檢查 `host_selftest()` 可直接沿用 |
| `scripts/extract_features.py` | 預設讀 `$COMP_WORK/frames`、寫 `$COMP_WORK/feats` | 已有 `--frames-dir`、`--feats-dir`，不必改 |
| `scripts/rq3_build_dataset.py` | `CAMPAIGNS` 是 SmolVLA；斷言 `chunks_env` 為 (n, 6, 50, 7)；`call_t` 每 10 步；episode、折與場景取自 `comp.data` / `comp.pairs`（SmolVLA） | 新的建資料程式：π0.5 的 campaign、(n, 2, 50, 7)、每 5 步、上述的折 |
| `comp/rq3_data.py` | `T_MAX = 25`（影像特徵檔為 (N, 25, 3072)） | c′ = 50 需要 `T_MAX = 50`；須在包裝程式中覆寫或另建資料模組，並確認 `rq3_train.py` 沒有別處寫死 25 |
| `comp/data.py`、`comp/pairs.py` | 配對、episode 表、折都綁定 SmolVLA 的 `episodes.csv` | π0.5 的 500 個場景與 SmolVLA 完全相同，可用 π0.5 的 key 建立 `PairSet`（`gi` 指向同一個 `cells()` 排序），直接沿用 `comp.pairs.pair_value_matrix`、`bootstrap`（同一組 2,000 次重抽權重），不重寫 bootstrap |
| key | π0.5 的 key 格式（`<task>|seed<s>|init<i>`）與 SmolVLA 完全相同，同一個字串在兩個 Policy 指不同的 episode | 分數檔與表格必須分開存放或加上 Policy 前綴 |

## 5. 影像還原試跑（20 筆）

**試跑集合**（在看任何重播結果之前固定，`p5_replay_pilot.pilot_set`）：每個任務取 init 最小、且三筆重複試驗兼有成功與失敗的場景，取其中 noise seed 最小的失敗與成功各一筆，共 20 筆（10 筆失敗、10 筆成功）。全部在 server B 上執行（第一階段確認能逐位元重現物理模擬的主機；也是 π0.5 rollout 的主機與 GPU）。沒有修改 `comp/render.py` 或 `render_frames.py`，只從自己的程式呼叫。

| 檢查 | 設定 | 結果 | 來源 |
|---|---|---|---|
| 主機自我檢查（`render_frames.host_selftest`，SmolVLA 試跑 episode） | server B，只用 CPU | 精確（settle 差 0.0、錨定 0、qpos 差 1.18e-7） | `replay_state_serverA.json` |
| 整段重播，只用 CPU（全部呼叫，1,598 次呼叫、7,890 步） | 精確重播的規則 | **20 / 20 精確**：settle 差 0.0、錨定 0 次、qpos 最大差 1.19e-7 | `replay_state_serverA.json`、`.csv` |
| Proprioception 對上 `call_state` | ≤ 1e-4 | 20 / 20；位置最大差 5.96e-8 m、夾爪 1.86e-9 | 同上 |
| 觀測取樣的子步 | — | 全部在第 24 個子步（與 SmolVLA 相同） | 同上 |
| 帶相機重播（第 0–49 次呼叫，共 989 次） | server B, GPU 1，EGL，8 個 worker | 20 / 20 精確；18.7 秒，52.9 calls/s；影像檔 145.5 MB | `replay_render_serverA_gpu1.json` |
| 同一張 GPU 再算一次 | 兩次的影像檔比較 | 最大差 1 個灰階，只在 2 次呼叫的 wrist 影像（2 與 6 個像素；全部像素的 2.1e-8） | `render_repeat_serverA_gpu1.json` |

**直接檢查「還原的影像就是 Policy 看到的影像」**（SmolVLA 的 rollout 沒有存任何影像衍生量，第一階段做不到這一步）：π0.5 的紀錄中有每次呼叫的 `emb`（PaliGemma prefix 中 agent-view 影像 token、wrist 影像 token、指令 token、全部語言 token 各自的平均）與執行的 chunk。這兩者由兩張影像、Proprioception 與指令決定（chunk 另外依賴 episode 的 noise generator）。`p5_emb_check.py` 把還原的影像、紀錄的 `call_state` 與指令送進同一個 scorer（`vlafd.policy.Pi05Scorer`，lean 設定，只 import、不修改），在同一張 GPU（server B, GPU 1，RTX 3090）上重算，與紀錄比較。每筆 episode 檢查第 0、5、…、45 次呼叫（generator 照 rollout 每次呼叫前進一次）。

| 比較 | 呼叫數 | `emb` 逐位元相同 | chunk 完全相同 | 最大差（agent / wrist emb；chunk） | 來源 |
|---|---|---|---|---|---|
| 第二次帶相機重播的影像 | 199 | 197 | 197 | 0.19 / 0.13；0.0034 | `emb_check_serverA_gpu1.json`、`.csv` |
| 上面 2 次不同的呼叫，改用第一次重播的影像 | 2 | 1 | 1 | 0.16 / 0.20；0.0029（剩下的 1 次） | `emb_check_serverA_gpu1_run1frames_2calls.json`、`.csv` |
| 負對照：第 5 次呼叫改餵第 6 次的影像 | 20 | 0 | 0 | 最小差 0.50 / 0.51；chunk 最小差 0.19 | `emb_check_serverA_gpu1.json` |

解讀：以單一一次渲染（第二次）的影像計，199 次呼叫中 197 次逐位元相同；不同的 2 次正好是兩次渲染之間相差 1 個灰階的那 2 次呼叫。這 2 次改用第一次渲染的影像重算，其中 1 次逐位元相同（2 次中 1 次）。這是從兩次渲染中各取對自己有利的一次，所以不寫成「198 / 199」；第一次渲染的影像只補算了這 2 次，沒有完整的 199 次。

剩下的 1 次（任務 3，init 25，seed 1，第 20 次呼叫）兩次渲染都不完全相同。比較同一個量（來源：兩個 `emb_check_*.csv` 的同一列與負對照的 20 列）：

| 量 | 第一次渲染 | 第二次渲染 | 負對照的最小值（20 次） |
|---|---:|---:|---:|
| agent-view 影像 token 的 `emb` 最大差 | 0.16 | 0.078 | 0.50 |
| wrist 影像 token 的 `emb` 最大差 | 0.20 | 0.096 | 0.51 |
| 全部語言 token 的 `emb` 最大差 | 0.36 | 0.18 | 0.36 |
| 執行的 chunk 最大差 | 0.0029 | 0.0029 | 0.19 |

兩個影像 token 的差與 chunk 的差都遠小於負對照的最小值；語言 token 的差在第一次渲染時（0.363）與負對照的最小值（0.362）同樣大小，第二次渲染時約為一半。（本文件初版把這次呼叫的語言 token 差 0.36 拿去和負對照的影像 token 差 0.50 比較，比的不是同一個量，已更正。）影像 token 的差與第一階段定義的渲染雜訊（最大差 ≤ 2 個灰階、只在極少數像素）一致，但也可能來自 bf16 推論的非決定性，這裡無法區分。

**對條件 (2) 的判定**：依第一階段的操作定義（精確重播，影像差在渲染雜訊以內），20 / 20 筆成立。若把「完全重現」解讀成「每一次呼叫的影像都逐位元等於 Policy 當時的輸入」，已檢查的 199 次中有 1 次無法證明，原因是渲染器本身每次執行有 1 個灰階的雜訊（第一階段 SmolVLA 的影像也有同樣的雜訊）。我依第一階段的定義判為成立，並把這一點列在這裡。只檢查了每 5 次呼叫中的 1 次（989 次中的 199 次）。

## 6. 完整重現的時間估計

依第一階段的實測（SmolVLA）換算：

| 步驟 | 第一階段實測 | π0.5 的工作量 | 估計 |
|---|---|---|---|
| 影像還原 | 2,900 筆、1,467 秒、47.2 calls/s（server B, GPU 1，8 個 worker；`01_rendering/full_render.md`，該文件稱為 server A） | 每筆到 c′ = 50 為止：70,765 次呼叫（SmolVLA 為 71,570） | 約 25 分鐘（試跑 52.9 calls/s） |
| DINOv3 編碼 | 與還原同時進行，還原結束後 7 秒完成（`full_render.md`） | 同樣的影像數 | 與還原重疊，約 0–5 分鐘額外 |
| 建資料集 | 數分鐘（CPU） | 1,500 個檔 | ≤ 10 分鐘 |
| 訓練 M4、M6、M7（LSTM 與 LR，兩個時點、5 折、3 seed、4 組超參數） | 三組的單一模型訓練時間總和 1,453 秒（`03_rq3_vision/train_time_main.csv`）；全部七組 360 個 LSTM 與 30 個 LR 的 run 共 8.6 分鐘（4 個 worker，`run_facts.json`） | episode 數減半、序列長度加倍（50 對 25 次呼叫） | 約 10–20 分鐘 |
| 評估與 bootstrap | 數分鐘 | 配對少很多 | ≤ 10 分鐘 |
| 計算合計 | | | **約 1–1.5 小時** |
| 改寫程式（第 4 節的包裝程式）、自我測試、配對數與重播的查核、獨立重算 | 無實測（人工估計） | | 約 2.5–3 小時 |
| 總計 | | | **約 3.5–4.5 小時，低於 6 小時** |

硬碟：第一階段的影像檔 10.48 GB（71,570 次呼叫）；π0.5 約 10.4 GB 影像檔與 0.46 GB 特徵檔（1,500 × 50 × 3,072 個 float16）。網路硬碟已使用 91%（剩約 2.0 TB），可以邊編碼邊刪除影像檔，或只保留特徵。人工估計的部分沒有量測依據；若改寫程式時發現 `rq3_train.py` 等處另有寫死的 25 次呼叫，時間會增加。

## 本次試跑的資源與檔案

- GPU：每次啟動前都執行 `gpu_status.sh`，四次 PICK 都是 server B, GPU 1，照用。帶相機的重播（兩次，各約 19 秒）跑完得太快，`nvidia-smi` 的 compute 程序列表看不到它（EGL 渲染不列在 compute 程序中）；兩次 `emb` 檢查（tmux `comp-p5emb`、`comp-p5emb2`）在 `nvidia-smi` 中確認只在 GPU 1（約 9.4 GB）。
- 只用 CPU 的步驟：盤點在 server A，整段重播在 server B，都設 `CUDA_VISIBLE_DEVICES=""`。
- 暫存目錄 `$COMP_WORK/pi05_probe`：278 MB（兩次重播的影像檔，預算 1 GB）。

| 檔案（`complementarity/results/08_second_policy/`） | 內容 |
|---|---|
| `inventory.json` | 第 1–4 節的全部彙總數字 |
| `pi05_episodes.csv` | 逐 episode：key、任務、init、seed、成敗、步數、呼叫數、各項檢查、場景雜湊 |
| `pi05_cells.csv` | 逐場景：重複試驗數、失敗數、各項「相同」旗標 |
| `pairs_by_task.csv`、`pairs_by_fold.csv` | 第 3 節的表 |
| `replay_state_serverA.*`、`replay_render_serverA_gpu1*.*`、`render_repeat_serverA_gpu1.json` | 第 5 節的重播 |
| `emb_check_serverA_gpu1*.*` | 第 5 節以 π0.5 重算嵌入的檢查 |

## 時間盒

開始 21:49，本文件寫完約 22:10，在 60 分鐘以內。沒有在時間盒內做的事：全部 989 次呼叫的 `emb` 檢查（只做了 199 次）；在 server A、C 上帶相機還原 π0.5（第一階段也只在 server B 上比較過影像）；改寫第 4 節列出的程式。其中帶相機還原與改寫程式之後由 X3-prep 完成，見 [`data.md`](data.md)（全部 1,500 筆在 server C 上還原，試跑的 20 筆與本節 server B 的影像逐像素比較過）；`emb` 檢查仍只有這裡的 199 次。

## 更正紀錄

2026-12-16（X3-prep，依查核筆記 [`p2_x3_inventory.md`](../05_audit/p2_x3_inventory.md) 第 4 節的三個 minor；判定與所有數字都沒有改變）：

1. 第 5 節剩下那一次呼叫：改成比較同一個量（影像 token 對影像 token、語言 token 對語言 token），加上表格。初版拿語言 token 的差 0.36 與負對照的影像 token 差 0.50 比較；同一個量比較時，影像 token 與 chunk 的差遠小於負對照，語言 token 的差（第一次渲染）與負對照的最小值相同。
2. 不再寫「198 / 199」：改寫成「單一一次渲染 197 / 199，不同的 2 次改用另一次渲染後 2 次中 1 次逐位元相同」（開頭的條件表與第 5 節）。
3. `emb_check_serverA_gpu1_run1frames_2calls.json` 中名稱容易誤導的欄位 `same_emb_bitexact_keys`（實際內容是檢查過的呼叫）改名為 `same_checked_keys`；`p5_emb_check.py` 同步改名，並另外輸出負對照語言 token 差的最小值。

另外，server 的標記改用第二階段的共同標記（`hosts.env` 中 `GPU_HOSTS` 的順序）：初版的 server A（rollout 主機）改稱 server B，初版的 server B 改稱 server A；結果檔名不改（見「名詞」）。

