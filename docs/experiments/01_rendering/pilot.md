# W2a 影像還原試跑（50 個場景，100 筆 episode）

## 結果

**所有通過條件都達成，但只在能逐位元重現 rollout 物理模擬的主機上成立。** 還原程式重現的 Proprioception 與記錄值的差距最大 6.0e-8 m（只剩 float32 捨入），跟一個不做任何錨定、直接 open loop 重播的環境比較，183 次 Policy Call 的兩個相機畫面逐像素完全相同。100 筆試跑的影像檔留在 `$COMP_WORK/frames`，可以直接當作全量還原（W2b）的一部分。

**修正（獨立查核之後）**：查核（`docs/experiments/05_audit/w1_render_pilot.md`）發現，在 server D 上 open loop 重播會漂移，還原程式因此「錨定」，而錨定後的影像與 Policy 實際看到的影像差到 53 個灰階，Proprioception 卻仍在 1e-4 以內，原本的自我檢查抓不到。原因是 **主機的 CPU 浮點運算**，不是 GPU 型號。我在四台主機上重跑了 100 筆試跑（只用 CPU，見下方「主機檢查」）：

| 主機（本文標記） | CPU | settle 後狀態與 float64 記錄完全相同 | 需要錨定的 episode | 重播 qpos 最大差 |
|---|---|---|---|---|
| server A（rollout 所在主機，RTX 3090） | Intel i9-12900KF | 100 / 100 | 0 / 100 | 1.19e-7 |
| server B（RTX 5090） | Intel i9-13900K | 100 / 100 | 0 / 100 | 1.19e-7 |
| server C（RTX 4090） | AMD Ryzen 9 3900X | 100 / 100 | 0 / 100 | 1.19e-7 |
| server D（RTX 4090） | AMD Threadripper PRO 7965WX | **0 / 100**（差 3.9e-18 到 2.4e-15） | **26 / 100**（共 80 次錨定，9 個任務） | **1.54e-2** |

來源：`drift_serverA.json` 到 `drift_serverD.json`（逐筆在同名 `.csv`）。所以 `render_frames.py` 改為：(1) 開始前先做主機自我檢查（1 筆試跑 episode，只用 CPU），settle 狀態不是逐位元相同就整批停止（exit code 3）；(2) 每筆 episode 只要 settle 狀態不完全相同、需要任何一次錨定、或重播 qpos 差超過 1e-6，就記為錯誤 `replay_not_exact`、不寫影像檔。server A 上用新規則重算 100 筆，全部通過，影像與影像檔最大差 1 個灰階（`hostcheck_serverA_gpu1.json`）。server D 上 100 筆的 settle 狀態全都不同，所以自我檢查必然擋下；我在 server D 上直接呼叫自我檢查函式（`render_frames.host_selftest`）確認過，結果 `exact = False`。

| 檢查 | 通過條件 | 實測 | 判定 |
|---|---|---|---|
| (a) 末端位置對上 `call_state` | 每次呼叫 ≤ 1e-4 m | 最大 5.96e-8 m（2,388 次呼叫） | 通過 |
| (a) 夾爪開度對上 `call_state` | ≤ 1e-4 | 最大 1.86e-9 | 通過 |
| (a) 機器人移動時，相鄰的記錄狀態明顯較遠 | 每次移動中的呼叫都較遠 | 2,020 次移動中的呼叫，相鄰狀態的差距最少是還原差距的 1,555 倍（中位數 24,379 倍） | 通過 |
| (b) 重播畫面 = 還原畫面 | 差異在 rendering noise 以內 | 8 筆、4 個任務、183 次呼叫，agent 與 wrist 兩個相機逐像素相同（最大差 0） | 通過 |
| (b) 重播狀態 = 記錄狀態 | 在 float32 捨入以內 | 全程最大 1.19e-7（qpos），settle 後狀態差 0.0 | 通過 |
| (c) 場景用的是 episode 自己的物體與 fixture 位置 | 位置一致 | fixture 與所有 body 位置差 0.0；物體位置的差異全部可由單一物理子步內的移動解釋 | 通過 |
| (e) 全量所需硬碟 | ≤ 40 GB | 估計 10.5 GB | 通過 |
| 主機檢查：新規則接受的 episode，影像 = 影像檔 | 最大差 ≤ 2 灰階 | server A, GPU 1：100 / 100 筆接受，最大差 1 | 通過 |

數字來源：`complementarity/results/01_rendering/` 下的 `align_summary.json`（a、c）、`live_summary.json`（b）、`estimate.json` 與 `throughput.csv`（e）、`drift_server*.json` 與 `hostcheck_serverA_gpu1.json`（主機檢查）。主機標記沿用查核文件：server A 是 parts 1-3 rollout 所在的主機（`episodes.jsonl` 記錄 3,000 筆都在它的 GPU 1 上跑），其他三台依 GPU 型號與 CPU 區分（與 `encoder.md` 依 `hosts.env` 順序的標記不同）。

## 名詞

| 名詞 | 意思 |
|---|---|
| step `t` | 第 `t` 個 policy env step（`action[t]`、`sim_state[t]` 的索引）。`sim_state[t]` 是 `env.step(action[t])` 之後的狀態 |
| `call_t[i]` | 第 `i` 次 Policy Call 發生時的 step 索引（0, 10, 20, …） |
| 子步（sub-step） | 一個 env step 內部的 25 個 MuJoCo 物理步（每步 0.002 s，控制頻率 20 Hz） |
| 直接還原 | 把某個記錄的 `sim_state` 寫進模擬器、`mj_forward`、再算位置或算圖 |
| 守護式重播（本方法） | 見下一節 |
| 錨定 | 把記錄的狀態寫回模擬器，蓋掉模擬器當下的狀態 |
| 精確重播的主機 | 10 個 settle step 後的狀態與 float64 記錄逐位元相同、全程不需要錨定的主機（試跑中：server A、B、C） |
| moving call | 產生這次觀測的那個 env step 中，末端移動超過 1 mm 的呼叫 |

## Index 對應：Policy 在第 i 次呼叫看到的是哪個狀態

結論：**沒有任何一個記錄的 step 狀態等於 Policy 看到的狀態。** 第 `i` 次呼叫用的是 `env.step(action[call_t[i] − 1])` 回傳的觀測（第 0 次呼叫用第 10 個、也就是最後一個 settle step 回傳的觀測）。robosuite 的 observable 不是在 env step 結束時取樣，而是由它自己的計時器決定在哪個子步取樣：在這批 rollout 中，2,388 次呼叫全部在第 24 個子步取樣（`align_summary.json`, `sample_substeps`）。此外 MuJoCo 在積分之後不會重算 kinematics，所以觀測中的末端位置與相機畫面，對應的是第 23 個子步結束時的姿態，介於 `sim_state[call_t−2]` 與 `sim_state[call_t−1]` 之間，比較接近後者。

直接還原相鄰的記錄狀態，末端位置與 `call_state` 的差距如下（`align_summary.json`）：

| 直接還原的狀態 | 最大差（m） | 中位數（m） | 差 ≤ 1e-4 的呼叫比例 |
|---|---|---|---|
| `sim_state[call_t − 2]` | 1.26e-2 | 4.83e-3 | 1.5% |
| `sim_state[call_t − 1]`（最接近） | 1.06e-3 | 3.95e-4 | 18.9% |
| `sim_state[call_t]` | 1.45e-2 | 5.26e-3 | 0.5% |
| 守護式重播（本方法） | 5.96e-8 | 1.69e-8 | 100% |

所以「直接還原 `call_t − 1`」在 81% 的呼叫中達不到 1e-4 的條件，畫面上機器人最多會偏 1 mm 左右。資料層面另外確認：`eef[call_t − 1]` 與 `call_state` 的位置、`grip[call_t − 1]` 與夾爪值完全相同（差 0.0），也就是 Policy 收到的 Proprioception 正是 step `call_t − 1` 回傳的觀測。

## 方法：守護式重播（guarded replay）

程式：`complementarity/src/comp/render.py`（`EpisodeRenderer.render_episode`）。

1. 用與 rollout 相同的環境：LIBERO `OffScreenRenderEnv`，相機 256 × 256，`env.reset()`。
2. 把 episode 記錄的 `model_body_pos`、`model_body_quat` 寫進模型（LIBERO 每次 reset 都會重新抽 fixture 位置，所以場景要用記錄值，見 (c)）。
3. `env.set_init_state(sim_state_after_init)`，再走 10 個 settle step（動作 `[0,0,0,0,0,0,−1]`）。
4. 依序用記錄的 `action[t]` 呼叫 `env.step`。每一步之前比較模擬器的 qpos 與記錄狀態，差距超過 1e-5 就錨定（寫回記錄狀態）。試跑的 100 筆在 server A 上從未觸發錨定（`n_anchored_total = 0`）。錨定只能保住 Proprioception，保不住影像（記錄狀態是 float32，從捨入過的狀態起步，接觸多的畫面會明顯改變），所以 `render_frames.py` 把任何一次錨定都當作錯誤，不寫影像檔；錨定機制只留給檢查程式用來量測漂移。
5. 只在「下一步的觀測會被某次呼叫使用」的 step 才算圖；影像與 rollout 一樣取 `obs["agentview_image"][::-1, ::-1]` 與 `obs["robot0_eye_in_hand_image"][::-1, ::-1]`（旋轉 180 度），就是 Policy 收到的方向。

用 `env.step` 而不是自己寫入狀態後算圖，是因為有幾個狀態不在 `sim_state` 裡：observable 的取樣計時器、夾爪的累積指令、控制器、以及物體狀態追蹤（例如爐子開啟後變紅）。走同樣的 `env.step`，這些都會和 rollout 一樣演變。

另一個選項 `anchor="always"`（每一步都錨定）也測過：因為記錄的狀態是 float32，每一步都會帶入捨入誤差，在接觸豐富的時刻單步誤差最大到 1.29e-2（qpos），重現的末端位置最大差 3.05e-5 m、夾爪 8.90e-5，畫面有少數邊緣像素不同（見 (b)）。所以預設採用守護式重播。

## (a) Index 對齊

100 筆 episode、2,388 次呼叫（每筆最多 25 次），全部檢查。

| 量 | 值 |
|---|---|
| 重現的末端位置 vs `call_state`，最大 / 99.9% 分位 | 5.96e-8 / 5.94e-8 m |
| 重現的夾爪開度 vs `call_state`，最大 | 1.86e-9 |
| 重現的姿態（axis-angle）vs `call_state`，最大 | 1.19e-7 |
| moving call 數（末端在該 step 移動 > 1 mm） | 2,020 |
| moving call 中，三個相鄰記錄狀態的最小差距 ÷ 重現差距，最小值 | 1,555 |
| 同上，中位數 | 24,379 |
| 重播與記錄狀態的最大差（qpos，全程） | 1.19e-7 |
| 第 10 個 settle step 後狀態與 `sim_state_settled`（float64）之差 | 0.0 |

來源：`align_summary.json`；逐次呼叫的數字在 `align_calls.csv`。剩下的 6e-8 m 是 `call_state` 以 float32 儲存的捨入。

## (b) Live equivalence

8 筆 episode（任務 0、2、5、8，seed 1 與 2 各一筆），共 183 次呼叫。另寫一段最直接的迴圈（不經過還原程式的錨定邏輯，但與還原程式共用 `make_env` 與 `load_scene`，所以在「建環境、寫入記錄的 body 位置」這部分**不是**獨立的）：照 rollout 建環境、`env.seed(seed)`、`reset`、寫入記錄的 body 位置、`set_init_state`、10 個 settle step，然後完全 open loop 地執行記錄的動作，不做任何錨定，在每次呼叫取出交給 Policy 的兩張影像，與 `$COMP_WORK/frames` 中的檔案比較。

| 比較（每格是 183 次呼叫中的最大值） | agent 最大像素差 | wrist 最大像素差 | agent 平均差 | wrist 平均差 | 有差異的像素比例（wrist） |
|---|---|---|---|---|---|
| 影像檔（守護式重播） vs 重播 | 0 | 0 | 0 | 0 | 0 |
| `anchor="always"` vs 重播 | 57 | 57 | 0.0036 | 0.0184 | 3.6% |
| 直接還原 `sim_state[call_t−1]` vs 重播 | 161 | 243 | 0.83 | 10.5 | — |

像素差以 0–255 的灰階計。直接還原的平均差中位數：agent 0.25、wrist 0.60。open loop 重播的狀態與記錄狀態全程最大差 1.19e-7，任何一筆都沒有超過 1e-6（`live_episodes.csv`）。來源：`live_summary.json`、`live_calls.csv`、`live_episodes.csv`。

「建環境」這部分的獨立驗證來自查核：查核者用自己的程式重做 rollout 的 seeded reset（不寫入記錄的 body 位置），在 server A 上與影像檔逐像素相同（查核文件 `docs/experiments/05_audit/w1_render_pilot.md`）。

**Rendering noise 的門檻**：在 server A, GPU 1 上用還原程式把 100 筆試跑全部重算一次，與影像檔比較：最大差 1 個灰階，平均差最多 1.2e-6，有差異的像素比例最多 2.0e-6（`hostcheck_serverA_gpu1.json`，由 `render_pilot_checks.py hostcheck --tag serverA_gpu1` 產生）。所以我把「最大差 ≤ 2 個灰階、只在極少數像素」視為 rendering noise。(b) 的實測是 0，比這個門檻更嚴。舊檔 `rerender_same_gpu.json`（4 筆、最大差 1）是前一版用 `crossgpu` 指令產生後改名的，沒有指令直接產生這個檔名；它已由 `hostcheck_serverA_gpu1.json` 取代，只為了可追溯而保留。

限制：原始 rollout 沒有存影像，所以無法和 Policy 實際看到的像素直接比較。能確認的是：重播的狀態在全程都與記錄一致（到 float32 捨入），settle 後狀態與 float64 記錄完全相同，Proprioception 與記錄到 6e-8 m 一致。影像檔與試跑都在 server A, GPU 1（RTX 3090）上算的，這也是 parts 1-3 正式 rollout 所用的主機與 GPU。

**這個等價只在精確重播的主機上成立。** 在 server D 上，查核者直接比較了還原程式的輸出與 server A 的影像檔（12 筆）：有錨定的 4 筆，agent／wrist 最大差 40/39、1/8、4/2、53/26 灰階，其中一筆 25 次呼叫有 19 次超過 2 灰階；沒有錨定的 8 筆最大差 0–1。我之前把跨機器的風險歸因於 GPU 型號，這是錯的：原因是 CPU 物理模擬的浮點差異（server D 上 settle 狀態就已經差 1e-18 到 1e-15，接觸再把它放大）。server B、C 的物理模擬是精確的，但它們的 GPU（RTX 5090、4090）上算出的影像還沒有直接和影像檔比較過（GPU 挑選一直選到 server A, GPU 1），見「全量還原的指令」。

## (c) 場景一致性

| 量 | 值 |
|---|---|
| fixture 的模型位置 vs `fixture_pos`，最大差 | 0.0（50 筆有 fixture 的 episode） |
| fixture 的世界座標 vs `fixture_pos`，最大差 | 0.0 |
| 全部 body 的 `body_pos` / `body_quat` vs 記錄，最大差 | 0.0 / 0.0 |
| 不寫入記錄位置、只做 reset 時，body 位置與記錄的差：中位數 / 最大 | 6.4e-4 / 1.88e-2 m |
| 物體位置檢查（呼叫的 step × 被追蹤的物體） | 9,676 組 |
| 其中差距 ≤ 1e-5 m | 8,625 組 |
| 其中差距 ≤ 2 ×（該物體速度 × 0.002 s）+ 1e-5 | 9,676 組（全部） |
| 物體位置最大差（step > 0 / step 0） | 2.81e-3 / 6.28e-3 m |

說明：`obj_pos_f32` 是在 `env.step` 之後直接讀 `body_xpos`，也就是最後一個子步積分「之前」的 kinematics；直接還原後的 `mj_forward` 算的是積分之後。靜止的物體完全一致；有差距的都是正在移動的物體，差距都在一個子步的移動量以內。只做 reset 而不寫入記錄位置，fixture 最多會偏 1.9 cm，所以寫入記錄位置是必要的。來源：`align_summary.json`（`scene`）、`scene_identity.csv`。

另一個發現（`settling_objects.csv`）：在任務 0、1、7（LIVING_ROOM_SCENE1、SCENE2 的三個「放進籃子」任務），seed 0 的 50 筆 episode 全部有物體在 step 0 到 9 之間移動超過 1 cm：這些物體（ketchup、milk、orange juice 等）在 10 個 settle step 之後仍在往下掉，第 0 次呼叫的畫面裡它們還在畫面上方或空中。這是 Policy 實際看到的狀態（settle 後狀態與記錄完全相同），不是還原錯誤，但對 RQ3 的 V₀ 有影響：這三個任務的第一張畫面缺少部分物體。

## (d) 抽查圖

每張圖：上排 agent view、下排 wrist，呼叫 0、6、12、18、24（下方標示 step）。抽法：pilot 中 `n_calls ≥ 25` 的 episode，3 筆成功、3 筆失敗，6 個不同任務，亂數種子 20261215。

| 圖 | 任務 | 結果 |
|---|---|---|
| [sheet 1](../../../complementarity/results/01_rendering/sheet_1_task2_init0_seed2.png) | KITCHEN_SCENE3 turn on the stove and put the moka pot on it（init 0, seed 2） | 成功 |
| [sheet 2](../../../complementarity/results/01_rendering/sheet_2_task6_init0_seed1.png) | LIVING_ROOM_SCENE6 put the white mug on the plate and the chocolate pudding to the right（init 0, seed 1） | 失敗 |
| [sheet 3](../../../complementarity/results/01_rendering/sheet_3_task3_init2_seed2.png) | KITCHEN_SCENE4 put the black bowl in the bottom drawer and close it（init 2, seed 2） | 成功 |
| [sheet 4](../../../complementarity/results/01_rendering/sheet_4_task0_init2_seed1.png) | LIVING_ROOM_SCENE2 alphabet soup and tomato sauce in the basket（init 2, seed 1） | 失敗 |
| [sheet 5](../../../complementarity/results/01_rendering/sheet_5_task9_init3_seed1.png) | KITCHEN_SCENE6 yellow and white mug in the microwave and close it（init 3, seed 1） | 成功 |
| [sheet 6](../../../complementarity/results/01_rendering/sheet_6_task8_init1_seed2.png) | KITCHEN_SCENE8 put both moka pots on the stove（init 1, seed 2） | 失敗 |

我逐張看過，觀察如下：

- **方向正確**：agent view 是正的：桌面在下、機器人從畫面上方伸入、櫃子與牆在上方。這是 LIBERO 原始影像旋轉 180 度後的方向，也就是 Policy 收到的方向。
- **兩個相機不同**：wrist 影像是從夾爪往下看，畫面下緣固定有兩根手指；內容隨手臂位置大幅改變（例如 sheet 1 依序看到爐子、moka pot 頂部）。agent view 是固定的第三人稱視角。
- **場景隨時間改變**：sheet 1 中爐子在呼叫 12 之後變紅（已開啟），moka pot 在呼叫 24 被拿到爐子上方；sheet 3 中碗被放進抽屜；sheet 5 中杯子被移進微波爐；sheet 2 中白杯子被放到盤子上，但布丁沒有被移動（失敗）；sheet 6 中爐子從呼叫 0 起就是紅的，兩個 moka pot 在呼叫 0–24 都還在桌上的原位，沒有一個被放上爐子：手臂在呼叫 6、12、24 停在右邊那個 pot 旁，呼叫 18 移到爐子上方但手上沒有 pot（失敗）。
- sheet 4 的呼叫 0 看不到 ketchup、milk、orange juice，呼叫 6 起才出現在桌上，就是 (c) 提到的「物體仍在掉落」。

## (e) 速度與全量估計

在 server A, GPU 1 測量；每個 worker 是一個行程，各自有一個 EGL context。

| worker 數 | episode 數 | 呼叫數 | 總時間（s） | 呼叫 / s（全部） | 呼叫 / s / worker | 影像 / s / worker |
|---|---|---|---|---|---|---|
| 1 | 8 | 196 | 28.1 | 6.97 | 6.97 | 13.9 |
| 4 | 32 | 774 | 38.6 | 20.0 | 5.01 | 10.0 |
| 8 | 64 | 1,529 | 63.9 | 23.9 | 2.99 | 5.99 |

一次「呼叫」= 兩張影像（agent 與 wrist）。時間包含讀檔、物理重播（每筆最多 240 個 env step）、算圖與壓縮寫檔，也包含行程啟動與建環境，所以小樣本的數字偏保守。來源：`throughput.csv`。

全量（`estimate.json`）：

| 項目 | 值 |
|---|---|
| Episode 數 | 3,000 |
| 呼叫數（每筆 min(n_calls, 25)） | 71,570 |
| 影像數 | 143,140 |
| 每次呼叫的壓縮後大小（試跑 100 筆實測） | 146 KB |
| 估計硬碟用量 | 10.5 GB（預算 40 GB） |
| 估計時間：1 / 4 / 8 個 worker | 2.85 / 0.99 / 0.83 小時 |

8 個 worker 比 4 個只快約 20%，CPU 與網路磁碟可能是瓶頸。建議用 8 個（主機閒置核心足夠時），否則 4 個。

## 全量還原的指令（W2b）

先在本機挑 GPU，依 PICK 行的主機與編號執行：

```bash
bash complementarity/tools/gpu_status.sh 4000
```

依 PICK 的主機分三種情況（`<i>` 是 PICK 的 GPU 編號，`<mirror>` 是網路磁碟上的 mirror checkout）：

| PICK 的主機 | 做法 |
|---|---|
| server A（rollout 所在主機，GPU 1） | 直接啟動全量（下方指令）。主機與 GPU 都和影像檔相同，已驗證 100 / 100 筆最大差 1 灰階 |
| server B 或 C（物理模擬精確，GPU 型號不同） | 先跑 `hostcheck`（下方指令，約 2 分鐘）。只有 `guard_ok` 為 true、而且 `accepted_maxdiff` ≤ 2 時才啟動全量；否則停下，等 server A 被選到，並把結果寫進 W2b 的文件 |
| server D | 不能用：物理模擬不精確，`render_frames.py` 的主機自我檢查會在開始時以 exit code 3 停止。等五分鐘再挑一次 |

server B、C 的 hostcheck：

```bash
source <mirror>/complementarity/env.sh && cd $COMP_REPO
export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>
nice -n 10 $COMP_PY -B complementarity/scripts/render_pilot_checks.py hostcheck --tag server<B 或 C>_gpu<i> --workers 4
```

結果在 `$COMP_WORK/out/01_rendering/hostcheck_<tag>.json`。全量：

```bash
tmux new-session -d -s comp-render-frames "bash -lc 'source <mirror>/complementarity/env.sh && \
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i> && cd \$COMP_REPO && \
  nice -n 10 \$COMP_PY -B complementarity/scripts/render_frames.py --set l10 --workers 8 >> \$COMP_WORK/logs/render_frames.log 2>&1'"
```

- 開始前會先做主機自我檢查（只用 CPU，1 筆試跑 episode，數秒），結果印在 log 第一行；不精確就整批停止。
- 每筆 episode 都會自我檢查，沒通過就記在 `errors.jsonl`、不寫影像檔：`replay_not_exact`（settle 狀態不是逐位元相同、有任何一次錨定、或重播 qpos 差超過 1e-6）；`proprio_mismatch`（重現的 Proprioception 與 `call_state` 差超過 1e-4）；`exception`。`--status` 會列出缺少的 episode 依最後一次錯誤原因的筆數。試跑的 100 筆在 server A 上沒有任何一筆被擋。
- 如果全量跑完後還有 `replay_not_exact` 的 episode（主機自我檢查只看 1 筆，理論上可能有個別 episode 在 B、C 上漂移），在 server A 被挑中時用同一個指令再跑一次即可，已完成的會跳過。
- 已完成的 100 筆試跑會自動跳過。中斷後重跑同一個指令即可接續。
- 進度：`$COMP_PY -B complementarity/scripts/render_frames.py --status`。暫停：`touch $COMP_WORK/frames/STOP`（各 worker 做完手上的 episode 後結束）。
- `manifest.jsonl` 每行記錄該筆的最大位置差、settle 差、錨定次數（必為 0）、重播 qpos 最大差、取樣子步。

## 輸出格式（與 W4 的約定）

`$COMP_WORK/frames/<episode 檔名 stem>.npz`（壓縮，先寫暫存名再 rename）：

| 欄位 | 形狀 | 內容 |
|---|---|---|
| `agent` | (n, 256, 256, 3) uint8 | agent view，Policy 看到的方向 |
| `wrist` | (n, 256, 256, 3) uint8 | wrist 相機，Policy 看到的方向 |
| `call_idx` | (n,) int64 | 0..n−1 |
| `call_t` | (n,) int64 | 該次呼叫的 step 索引 |
| `key` | 字串 | episode key（`task|seedS|initI`） |

`n = min(n_calls, 25)`。`$COMP_WORK/frames/manifest.jsonl` 每完成一筆加一行；`COMPLETE` 只在 `--set l10` 的 3,000 筆全部完成時寫入（試跑不會寫，避免下游誤以為全量已完成）。

## 偏離與補充決定

1. **(a) 的 index 條件**：任務原本要求確認 Policy 看到的是 `call_t`、前一個或後一個 step 的狀態。實測結果是三者都不是（觀測在 env step `call_t − 1` 的第 24 個子步取樣），所以 1e-4 的條件用在「還原程式重現出的觀測」上，並同時列出直接還原三個相鄰記錄狀態的差距。
2. **試跑樣本**：每個場景取 seed 1（campaign 1，自己的 fixture 抽樣）與 seed 2（campaign 2，沿用 seed 0 的 fixture 抽樣）各一筆，涵蓋兩個 campaign 與兩種 reset 方式。
3. **Fixture 位置**：還原與 (b) 的重播都直接寫入記錄的 body 位置，而不是重做 rollout 的 seeded reset 抽樣；(c) 確認寫入後位置與記錄完全相同。
4. **(b) 的範圍**：用 8 筆（4 個任務），超過要求的 6 筆、3 個任務。
5. **`COMPLETE`** 只在完整的 L10 集合完成時寫入（見上）。
6. **查核後新增的規則**：`render_frames.py` 拒絕任何不是精確重播的 episode（見「全量還原的指令」），並在開始前做主機自我檢查。這比原本只檢查 Proprioception（1e-4）嚴格，不影響試跑的 100 筆（server A 上全部通過）。
7. **主機限制**：server D 不能用來還原影像。若 GPU 挑選選到 server D，W2b 必須等下一次挑選，這是對「用 PICK 那台」規則的必要例外，理由見上方主機檢查表。

## 檔案

| 檔案 | 內容 |
|---|---|
| `complementarity/src/comp/render.py` | 還原程式（`EpisodeRenderer`、`l10_episodes`、`pilot_episodes`） |
| `complementarity/scripts/render_frames.py` | 多 worker 批次還原、`--status` |
| `complementarity/scripts/render_pilot_checks.py` | 本文件的所有檢查：`align`、`live`、`sheets`、`throughput`、`crossgpu`、`summary`，以及查核後新增的 `drift`（CPU，本主機能否精確重播）與 `hostcheck`（GPU，本主機重算的影像 vs 影像檔） |
| `complementarity/results/01_rendering/` | 本文件引用的表格、JSON 與抽查圖 |

試跑使用的硬碟空間：影像檔 334 MB（`$COMP_WORK/frames`），結果 2.1 MB（`$COMP_WORK/out/01_rendering`，查核後的主機檢查另加約 0.1 MB）。
