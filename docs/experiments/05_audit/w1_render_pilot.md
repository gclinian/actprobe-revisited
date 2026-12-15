# 獨立查核：W2a 影像還原試跑（render_pilot）

## 第二輪查核（修正之後）：通過

**結論：第一輪的 major 問題已在原因上修好，三個 minor 問題也都改了。沒有剩下 blocker 或 major。** 剩下兩個 minor，不影響 W2b 啟動。

主機標記沿用 pilot.md：server A 是 rollout 所在主機（GPU 1 = RTX 3090），server B 是 RTX 5090 那台，server C 是 RTX 4090／Ryzen 那台，server D 是 RTX 4090／Threadripper 那台（第一輪的 server D 是同一台）。

### 我重算了什麼

我寫了一支只用 CPU 的程式 `indep_cpu.py`（放在 server 上的 `$COMP_WORK/audit_tmp/render_pilot/`，不納入版控），在四台主機上各跑一次。不用 GPU，所以 rule 2 不適用；執行時 `CUDA_VISIBLE_DEVICES` 設為空、`MUJOCO_EGL_DEVICE_ID` 未設定。

- **樣本**：20 筆**不在試跑內**的 episode。10 個任務各 2 筆，init 6–49，campaign 1 與 campaign 2 各 10 筆，用亂數種子 20261216 選。
- **自己的重播**：不寫入記錄的 body 位置，而是照 rollout 做 seeded reset。步驟是 `env.seed`、reset index 次 reset、`np.random.seed(reset_seed)`、reset，再用 init 檔做 `set_init_state`，走 10 個 settle step，最後 open loop 執行記錄的動作。
- **同時記錄**：`comp.render` 的守護式重播結果、`render_frames.py` 的接受規則判定，以及 `render_frames.host_selftest()` 的結果。

結果在 `cpu_server{A,B,C,D}.json`：

| 量（20 筆不在試跑內的 episode） | server A | server B | server C | server D |
|---|---|---|---|---|
| seeded reset 後 body 位置 vs 記錄，最大差 | 0.0 | 0.0 | 0.0 | 0.0 |
| 自己的重播：settle 後狀態與 float64 記錄逐位元相同 | 20 / 20 | 20 / 20 | 20 / 20 | **0 / 20**（最大差 2.8e-15） |
| 自己的 open loop 重播 qpos 偏離 > 1e-6 的 episode | 0 | 0 | 0 | **5**（最大 4.5e-3） |
| 自己的重播：末端位置 vs `call_state`，最大差 | 5.93e-8 m | 5.93e-8 m | 5.93e-8 m | 4.03e-5 m |
| `comp.render` 需要錨定的 episode | 0 | 0 | 0 | 5 |
| `render_frames.py` 規則接受的 episode | 20 / 20 | 20 / 20 | 20 / 20 | **0 / 20** |
| `host_selftest()` 的 `exact` | true | true | true | **false**（settle 差 7.6e-17，錨定 7 次） |

這表示：

1. worker 說 server A、B、C 的物理模擬能精確重現、server D 不能，在試跑以外的 episode 上也成立。
2. 新的接受規則在 server D 上確實會擋下（20 筆全擋，主機自我檢查回傳 false，`main()` 因此會以 exit code 3 停止）。這條規則不是「不可能失敗」的檢查。
3. Index 對齊（gate a）在這 20 筆上用我自己的程式再次通過：server A、B、C 上的最大差是 5.93e-8 m，遠低於 1e-4。這是在第一輪 18 筆之外的新樣本。`comp/render.py` 自第一輪以來只改了 docstring，重播邏輯沒有變（`git diff 0e3b929 HEAD`）。

### worker 的結果檔（我自己重算）

我直接讀 `drift_server{A,B,C,D}.csv` 與 `hostcheck_serverA_gpu1.csv`，自己重算以下數字：

| 量 | 我重算 | worker 報告 |
|---|---|---|
| server A/B/C：settle 精確、錨定 episode、qpos 最大 | 100/100、0、1.19e-7 | 相同 |
| server D：settle 精確、錨定 episode、錨定次數、qpos 最大 | 0/100、26、80、1.54e-2 | 相同 |
| server D：錨定 episode 依任務分布 | 0:5、1:5、2:3、3:2、4:2、6:1、7:4、8:1、9:3 | 相同 |
| server D：以目前的規則重算接受筆數 | 0 | 0（報告） |
| hostcheck（server A, GPU 1）：接受筆數、最大差、超過 2 灰階的呼叫數 | 100、1、0 | 100、1、— |

### 第一輪問題的處理

| 第一輪問題 | 狀態 | 依據 |
|---|---|---|
| major：換主機後重播不精確，影像錯但不報錯；原因被誤指為 GPU 型號 | **已解決** | `render_frames.py` 對每筆 episode 檢查：settle 狀態不完全相同、錨定次數 > 0、或 qpos 偏離 > 1e-6，三者任一成立就記為錯誤 `replay_not_exact`，且不寫影像檔（第 112 行）。另外加上主機自我檢查（exit 3）。我在 server D 上確認會擋（見上表）。pilot.md 與 render.py 的 docstring 已改成「CPU 物理計算」。W2b 程序：server D 不用；server B、C 先跑 hostcheck |
| minor：(b) 被稱為獨立 | 已解決 | pilot.md (b) 寫明它與還原程式共用 `make_env`、`load_scene`，並指向本查核的 seeded reset 結果 |
| minor：`rerender_same_gpu.json` 沒有指令產生 | 已解決 | 門檻改由 `hostcheck_serverA_gpu1.json` 支撐，這個檔由 `hostcheck` 指令產生；舊檔的來歷也寫明了 |
| minor：sheet 6 描述含糊 | 已解決 | 我重看 sheet 6：爐子從呼叫 0 起就是紅的；兩個壺在呼叫 0–24 都留在桌上；手臂在呼叫 6、12、24 停在右邊那個壺旁；呼叫 18 移到爐子上方，但手上沒有壺。新描述正確 |

### 剩下的問題（都是 minor）

| 等級 | 問題 | 依據 | 建議 |
|---|---|---|---|
| minor | `drift_server*.json` 是用舊的接受規則產生的，那時還不檢查 settle。所以 `drift_serverD.json` 寫 `n_accepted = 74`、`track_qpos_err_max_accepted = 5.2e-7`，CSV 的 `accepted` 欄也是 74 筆 True。這和目前的程式（0 筆）以及 worker 報告中的「new guard 下接受 0 筆」不一致 | 這些檔案在 commit 2529481 才加入，但沒有 `n_not_anchored` 欄位，這是 fe015dc 才新增的欄位；fe015dc 也在 `_accept` 加上了 `settle_err == 0` | 在 server D 用目前的程式重跑 `drift --tag serverD`，或在 pilot.md 註明這些檔案的 `accepted` 是舊規則。pilot.md 本身沒有引用 74 這個數字，結論不受影響 |
| minor | `hostcheck` 的 `guard_ok` 只看「被接受的 episode 中有沒有超過 2 灰階」，不看 `n_errors` 和 `n_refused`。如果 server B、C 上有幾筆因 EGL 或其他例外失敗，它們會被直接略過，`guard_ok` 仍然是 true | `render_pilot_checks.py` 第 659–677 行。全部被拒時 `accepted_maxdiff` 是 null，W2b 的「≤ 2」條件會失敗，所以只有「部分失敗」這種情況漏得掉 | W2b 啟動前另外確認 `n_errors == 0` 且 `n_accepted == 100` |

### 沒有驗證到的部分

- **server B、C 的 GPU 算出來的影像，還沒有人直接和影像檔比較過。** 這次 `gpu_status.sh` 也選 server A, GPU 1（表格見下），所以照 rule 2 我不能去 B、C 跑 GPU。
- 第一輪的資料顯示，server D 的 RTX 4090 在沒有錨定的 episode 上，與 3090 的影像檔最大差 0–1 灰階。所以 GPU 型號造成差異的可能性低。
- W2b 的程序要求在 B、C 上先跑 hostcheck，已涵蓋這個風險。

```
=== GPU status 2026-12-16 00:37:03 (need 4000 MiB) ===
PICK: server A, GPU 1 (server A GPU 0 EXCLUDED). No GPU job launched in round 2.
```

### 其他確認

| 項目 | 結果 |
|---|---|
| frames 目錄 | 100 個 npz 加上 `manifest.jsonl`（100 行）；沒有 `errors.jsonl`、`COMPLETE`；共 334 MB |
| 寫入 run 目錄 | 新增的 `drift`／`hostcheck`／`host_selftest` 只寫 `$COMP_WORK/out/01_rendering` 或不寫檔 |
| 公開 repo | worker 的追蹤檔案中沒有主機名、絕對路徑、使用者名稱或 e-mail（grep）；PNG 都小於 300 KB |
| 我的用量 | `$COMP_WORK/audit_tmp/render_pilot` 共 1.2 MB；我在四台主機開的 tmux session（`comp-audit-cpu-A` 到 `-D`）都已結束 |

---

以下是第一輪查核的原文（保留供追溯）。

## 第一輪結論

**有條件通過：試跑本身的結果成立，但有一個 major 問題，W2b 啟動前必須處理。**

**成立的部分。** 在 server A 上，我用自己的程式重做了 rollout 的 seeded reset，沒有寫入記錄的 body 位置，再做 open loop 重播。Index 對齊、場景一致性、影像相等都重現了：

- 18 筆不在試跑內的 episode：重現的末端位置與 `call_state` 最大差 5.83e-8 m。
- 4 筆試跑 episode：與 `$COMP_WORK/frames` 的影像檔逐像素相同（最大差 0）。

frames 檔案格式符合約定，6 張抽查圖也正常。

**Major 問題：只有在 rollout 所在的主機上，重播才完全一樣。** 在另一台主機（server D，GPU 0，RTX 4090）上，物理模擬有 1e-16 等級的 CPU 浮點差異。這個差異會在接觸時被放大：

- 18 筆中有 8 筆，open loop 重播偏離記錄（qpos 最大 0.078）。
- 守護式重播因此在這 8 筆中錨定了 27 次。
- 錨定之後的影像與真正的影像差到 53 個灰階，最多影響一筆 25 次呼叫中的 19 次。

Proprioception 仍在 4.1e-6 m 以內，所以 `render_frames.py` 的自我檢查（1e-4）抓不到這些影像差異。

Worker 把這個風險歸因於「GPU 型號不同」，這是錯的。實際原因是主機（CPU 的物理計算）不同；在 server D 上沒有錨定的 episode，影像與影像檔完全相同。

修正建議（擇一即可）：

1. W2b 只在 server A, GPU 1 上執行，也就是 rollout 的主機。
2. 讓 `render_frames.py` 把 `n_anchored > 0` 的 episode 記為錯誤，而不是寫檔。

另外要修改 pilot.md 中「不同型號的 GPU」的說法。

查核程式（不納入版控）放在 server 上的 `$COMP_WORK/audit_tmp/render_pilot/`，共 1.1 MB：

| 程式 | 用途 | 輸出 |
|---|---|---|
| `indep.py` | 自己的重播與比較 | `result_<host>.json`，server A 與 server D 各一個 |
| `cross.py` | 跨主機比較 | `cross_<host>.json` |
| `xmldiff.py` | 模型 XML 比較 | — |

本文的數字都來自這些檔案。

## 名詞

| 名詞 | 意思 |
|---|---|
| 自己的重播 | 我的程式（`indep.py`），不呼叫 `comp.render` 的場景載入或重播。步驟照 rollout 的順序：建 `OffScreenRenderEnv(256×256)`、`env.seed(seed)`、`env.reset()`，再做 `reset_index − 1` 次 dummy reset（campaign 1 為 `init % 10`）。接著 `np.random.seed(reset_seed)`、`env.reset()`，從 init 檔讀初始狀態做 `set_init_state`，走 10 個 settle step，然後 open loop 執行記錄的動作。影像照 `vlafd.rollout.run_episode` 取 `obs[...][::-1, ::-1]` |
| 守護式重播 | worker 的 `comp.render.EpisodeRenderer.render_episode`（寫入記錄的 body 位置；qpos 偏離超過 1e-5 就錨定） |
| 錨定 | 把記錄的 float32 狀態寫回模擬器 |
| server A / server D | rollout 所在的主機（GPU 1 = RTX 3090）／另一台主機（RTX 4090） |

## 1. 讀程式的結果

| 項目 | 結果 |
|---|---|
| 影像方向 | `vlafd.rollout.run_episode` 預設 `FLIP` 開啟，`obs["agentview_image"][::-1, ::-1]`、`obs["robot0_eye_in_hand_image"][::-1, ::-1]`。run 目錄的 scripts 中沒有任何地方設定 `VLAFD_NOFLIP`。`comp.render.policy_images` 與此一致，相機名稱也相同 |
| 觀測時點 | `run_episode` 在第 i 次呼叫用的是前一個 `env.step` 回傳的 `obs`（第 0 次呼叫用第 10 個 settle step 的 `obs`）。`call_t` 記的是呼叫當下的 `t`。`comp.render` 的 `need[call_t] ← step call_t−1 的回傳` 正確 |
| 記錄時點 | `EnvRecorder.step` 在 `env.step` 之後記 `get_sim_state()`；`sim_state_settled` 是第 10 個 settle step 之後的狀態，`sim_state_after_init` 是 `set_init_state` 之後的狀態。worker 的描述正確 |
| 寫入 run 目錄 | `comp.render` 與兩個 script 只寫 `$COMP_WORK`；LIBERO config 寫在 `$LIBERO_CONFIG_PATH`（有 assert 確認在 `COMP_WORK` 內）。沒有發現寫入 run 目錄的程式碼 |
| 測試資料 | 本步驟不涉及模型訓練，不適用 |
| 公開 repo | 追蹤檔案中沒有主機名、絕對路徑、使用者名稱或 e-mail（grep 檢查）。PNG 皆小於 300 KB |
| (b) 的獨立性 | worker 的 live check 用的是 `R.make_env` 與 `R.load_scene`，和還原程式的場景載入是同一段程式碼，只差在不錨定。文件稱它為「獨立」，言過其實（minor）。我用自己的 seeded reset 重做了這件事，見第 3 節 |

## 2. Index 對齊（18 筆不在試跑內的 episode，server A）

選法：init 5–49。其中 4 組同場景配對（同一個 task 與 init，seed 0 與一個 campaign 2 的 seed，成功與失敗各一），另加 6 筆單獨 episode（seed 0–5 都有），共 10 個任務、兩個 campaign，434 次呼叫，其中 343 次是 moving call（末端在該 step 移動 > 1 mm）。比較用我自己的程式：重播得到的 `robot0_eef_pos` 對 `call_state`；直接還原記錄狀態用一個獨立的 `MjData` 加 `mj_forward` 算 `gripper0_grip_site`。

| 量 | 我的結果（18 筆） | worker（試跑 100 筆） |
|---|---|---|
| 自己的重播：末端位置 vs `call_state`，最大 | 5.83e-8 m | 5.96e-8 m |
| 夾爪開度，最大 | 1.86e-9 | 1.86e-9 |
| moving call 中，三個相鄰記錄狀態的最小差 ÷ 重播差，最小值 | 1,396 | 1,555 |
| 直接還原 `sim_state[call_t−1]`，最大差／≤ 1e-4 的比例 | 1.00e-3 m／24.9% | 1.06e-3 m／18.9% |
| 直接還原 `sim_state[call_t−2]`、`[call_t]`，最大差 | 1.18e-2、1.38e-2 m | 1.26e-2、1.45e-2 m |
| `comp.render` 的 `pos_err_max`、錨定次數 | 5.83e-8 m、0 | 5.96e-8 m、0 |

結論相同：Policy 看到的觀測不是任何一個記錄的狀態，而是 step `call_t − 1` 內部取樣的觀測；用重播可以把它重現到 float32 捨入。Gate (a) 在新樣本上也通過。

## 3. 場景與 live equivalence（server A）

| 量 | 結果（18 + 4 筆） |
|---|---|
| 自己的 seeded reset（不寫入記錄位置）後的 `body_pos`／`body_quat` vs 記錄 | 差 0.0／0.0（22 筆全部） |
| reset 後狀態、`set_init_state` 後狀態 vs 記錄 | 差 0.0 |
| settle 後狀態 vs `sim_state_settled`（float64） | 差 0.0 |
| open loop 重播的 qpos vs 記錄（全程） | 最大 1.19e-7，沒有一筆超過 1e-6 |
| 模型 XML vs 記錄的 `model_xml_zlib` | 抽查一筆：458 行中只有 3 個 mesh 的 `content_type` 屬性不同，路徑與數值相同；另一筆完全相同 |
| `comp.render` 影像 vs 自己的重播（18 筆，434 次呼叫） | agent 最大差 0；wrist 最大差 1，只出現在 6.4e-7 比例的像素 |
| `$COMP_WORK/frames` 影像檔 vs 自己的重播（4 筆試跑 episode，不在 worker 的 live 名單內：task/init/seed = 1/2/2、4/4/1、7/1/1、9/0/2） | 兩個相機最大差 0 |

這表示 worker 用「寫入記錄的 body 位置」取代 seeded reset，結果與真正的 seeded reset 完全相同。在 server A 上，影像檔就是 rollout 環境 open loop 重跑時交給 Policy 的影像。另外確認：parts 1-3 的 rollout 全部記錄在 GPU "1"（3,000 筆的 `episodes.jsonl`），抽 60 筆的 meta 都是 server A，GPU 型號 RTX 3090。

## 4. Major 問題：換主機後重播不再一樣

同一支 `indep.py` 在 server D, GPU 0 跑同樣 18 筆：

| 量 | server A | server D |
|---|---|---|
| settle 後狀態 vs float64 記錄 | 0.0 | 最大 7.7e-16 |
| open loop 重播偏離 > 1e-6 的 episode | 0 / 18 | 8 / 18（qpos 最大 0.078） |
| 自己的重播：末端位置 vs `call_state` 最大 | 5.83e-8 m | 5.96e-4 m |
| `comp.render` 錨定次數（episode 數） | 0（0） | 27（8） |
| `comp.render` 的 `pos_err_max` | 5.83e-8 m | 6.09e-7 m |

server D 的影像與 server A 影像檔的直接比較（`cross.py`，12 筆試跑 episode，包括 worker handoff 中 `crossgpu` 會用的前 4 筆）：

| episode（task/init/seed） | server D 錨定次數 | agent／wrist 最大差 | 差 > 2 灰階的呼叫數 |
|---|---|---|---|
| 0/0/1 | 7 | 40／39 | 19 / 25 |
| 1/2/2 | 2 | 1／8 | 5 / 23 |
| 7/1/1 | 1 | 4／2 | 1 / 24 |
| 9/0/2 | 2 | 53／26 | 6 / 24 |
| 其餘 8 筆 | 0 | 0 或 1 | 0 |

同樣 12 筆在 server A 重算：錨定 0，最大差 0 或 1。

解讀如下：

- 沒有錨定的 episode 在 RTX 4090 上與 3090 的影像檔一樣（最大差 0–1），所以 GPU 型號不是問題。
- 差異來自 CPU 上的物理計算。不同主機在 1e-16 等級就不同，在接觸豐富的時刻被放大。守護式重播發現偏離後錨定，錨定把 float32 的捨入帶進模擬，於是之後的畫面出現 worker 在 `anchor="always"` 看到的那種邊緣像素差異。
- 這些差異遠超過 worker 自己定的 rendering noise 門檻（1–2 灰階、極少數像素）。Proprioception 仍在 1e-4 以內，所以 `render_frames.py` 會照常寫檔，不會報錯，只會在 manifest 記下 `n_anchored`。

為什麼評為 major：

- pilot.md 與 handoff 都說換機器的風險是「GPU 型號」，這是錯的。
- 「守護式重播 = rollout 的精確重跑」只在 server A 成立。
- 照目前寫的 W2b 指令，在 `gpu_status.sh` 選到的其他主機上跑，約三分之一的 episode 會得到與 Policy 所見不同的影像，而且不會失敗。handoff 中的 `crossgpu` 檢查在 server D 上會抓到（0/0/1 那筆有錨定），但在其他主機上，只用 4 筆不一定抓得到。

修正（擇一）：

1. W2b 限定在 server A, GPU 1。若 `gpu_status.sh` 沒選到它，就等待，或由 orchestrator 明確決定例外。
2. 在 `render_frames.py` 中把 `n_anchored > 0` 視為錯誤，不寫影像檔，之後在 server A 補跑。

另外要更正 pilot.md 第 (b) 節的限制說明，以及「全量還原的指令」一節。

## 5. 抽查圖與同場景第一張畫面

我逐張看過 6 張 PNG：

- **方向**：agent view 是正的，桌面在下，機器人從上方伸入。
- **wrist 相機**：與 agent view 不同，畫面下緣有夾爪手指。
- **場景隨呼叫改變**：
  - sheet 1：爐子在呼叫 12 起變紅，moka pot 在呼叫 24 被拿到爐子上方。
  - sheet 3：碗進了抽屜。
  - sheet 4：呼叫 0 時盒裝物體還沒落到桌上，呼叫 6 起才出現，與 `settling_objects.csv` 一致。
  - sheet 5：黃杯被移向微波爐。
- **標示**：任務名稱與成功／失敗都有標。

worker 對 sheet 6 的描述（「只有一個 moka pot 靠近爐子」）稍嫌含糊：呼叫 24 時兩個壺都不在爐子上。這是 cosmetic 問題。

同場景、不同結果的第一張畫面（自己的重播，呼叫 0）：

| 場景（task/init） | seed（結果） | agent／wrist 最大差 |
|---|---|---|
| 2/34 | 0（成功）vs 4（失敗） | 0／0 |
| 4/7 | 0（失敗）vs 4（成功） | 0／0 |
| 6/7 | 0（成功）vs 5（失敗） | 0／0 |
| 9/44 | 0（失敗）vs 4（成功） | 0／0 |

我也打開 6/7 的並排圖確認過，兩張畫面相同。

注意：試跑的「每個場景兩筆」是 seed 1 與 seed 2。seed 1 有自己的 fixture 抽樣，seed 2 沿用 seed 0 的抽樣，所以在有 fixture 的任務中，這兩筆的場景並不相同。worker 在偏離第 2 點已經說明，不另計問題。

## 6. 檔案格式與 GPU

| 項目 | 結果 |
|---|---|
| `$COMP_WORK/frames/*.npz` | 100 個。每個都只有 `agent`、`wrist`（(n,256,256,3) uint8）、`call_idx`（int64，= 0..n−1）、`call_t`（int64）、`key`（字串），全部是 deflate 壓縮。4 筆抽查的 `call_t` 等於 episode 的 `call_t[:n]`，`key` 也相符 |
| `manifest.jsonl` | 100 行 |
| `COMPLETE` | 不存在（正確，試跑不寫） |
| `errors.jsonl` | 不存在 |
| 用量 | 影像檔 334 MB，`out/01_rendering` 2.1 MB（與 worker 所報相同） |
| 我的 GPU 使用 | 每次啟動前都跑了 `gpu_status.sh`，依 PICK 執行：server D GPU 0、server A GPU 1、server D GPU 0。啟動後用 `nvidia-smi` 確認行程只在選到的 GPU 上（server A 只出現在 GPU 1）。server A 上同類的 EGL 行程會開啟 `/dev/nvidia0` 的 file handle（EGL 列舉裝置），但 `nvidia-smi` 只把它們列在 GPU 1 |
| worker 的 GPU 使用 | worker 列出的 8 張表都是 PICK server A, GPU 1，沒有用到 EXCLUDED 的 GPU。worker 的行程已結束，我無法事後檢查它們的 `nvidia-smi` 位置，只能採信它的紀錄。rollout 本身也是在同一張 GPU 上跑的 |

## 7. 問題清單

| 等級 | 問題 | 修正 |
|---|---|---|
| major | 換主機後重播不再精確：守護式重播會錨定，影像偏離 Policy 所見（最多 53 灰階），而且不會報錯；pilot.md 與 handoff 把原因說成「GPU 型號」 | W2b 限定 server A, GPU 1，或把 `n_anchored > 0` 視為錯誤；更正文件 |
| minor | (b) 的 live check 與還原程式共用 `make_env`／`load_scene`，文件稱為「獨立」 | 改寫說明；本查核已用自己的 seeded reset 補上真正獨立的比較，結果相同 |
| minor | `rerender_same_gpu.json` 不是 `render_pilot_checks.py` 的任何指令直接產生的檔名（`crossgpu` 只寫 `crossgpu_<tag>.json`） | 在文件中寫明產生方式，或改用原檔名 |
| minor | sheet 6 的文字描述含糊 | 改寫 |
