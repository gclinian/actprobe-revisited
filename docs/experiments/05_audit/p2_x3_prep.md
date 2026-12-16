# 第二階段查核：X3-prep，π0.5 的影像、特徵、資料集、配對與訓練程式（追加約定 C、更動紀錄 2）

**結論：通過，沒有 blocker 或 major。** 這個工作項目的關鍵數字，我都用自己寫的程式重算過，結果與 `data.md` 和結果檔相同。重算的內容如下。我從 1,500 筆中隨機抽 10 筆，在 rollout 用的 GPU 上重新渲染：10 / 10 筆都是精確重播，影像與存下的影像只有 1 張影像的 1 個像素差 1 個灰階。另抽 10 筆重算特徵，差都在 float16 捨入以內。資料集與原始檔逐位元相同（抽 100 筆），標籤、場景、折與 SmolVLA 的切分全部相符（1,500 筆）。我從 `episodes.jsonl` 重建配對，四個 cutoff 的配對集合與結果檔逐對相同。時間順序另抽 30 筆檢查，結果相同。沒有找到任何 π0.5 監控器的測試場景 AUROC、配對值或差值，第一階段的檔案與目錄也沒有被改動。下面列出三個 minor。

這次查核屬於第二階段（探索性）。範圍是 `complementarity/src/comp/p5_data.py`、`complementarity/scripts/p5_render.py`、`p5_build_dataset.py`、`p5_selftest.py`、`p5_run.py`、`p5_emb_check.py` 的改動、`docs/experiments/08_second_policy/data.md`、`inventory.md` 的更正，以及 `complementarity/results/08_second_policy/` 中這個項目新增的結果檔。我沒有修改任何受版本控制的檔案，只寫了這份筆記。我的暫存程式與輸出放在 `$COMP_WORK/audit_tmp/x3_prep/`（不納入版本控制）：`gpu_check.py`、`cpu_check.py`，以及輸出 `gpu_check_all.json`、`cpu_check.json`、`own_pairs_c*.csv`，共 144 KB。重新渲染的影像比較完就刪除了。

server 的標記沿用第二階段的共同標記：server A、B、C、D 依 `hosts.env` 中 `GPU_HOSTS` 的順序。

## 1. 有沒有偷看（no-peeking）

| 查的地方 | 結果 |
|---|---|
| 這個項目的程式（`p5_*.py`、`p5_data.py`）中有沒有呼叫 `evaluate`、`difference`、`pair_values`、AUROC 或計分函式 | 沒有。`p5_selftest.py pairs` 只把**合成的**配對值（常數 0.5 與固定亂數）送進 `comp.pairs.bootstrap`，用來檢查重抽的機制 |
| smoke test（`p5_run.py smoke`） | 只呼叫 `rq3_train.fit_lstm`。這個函式斷言測試標籤是 NaN，而且不會對任何 episode 計分（我讀了 `rq3_train.py` 的程式）。輸出只有驗證損失、epoch 數、時間與記憶體 |
| server 上的 `$COMP_WORK/pi05/rq3/` | 只有 `dataset.npz` 與 `vis_dinov3_vitb16.npy`。沒有 `runs/`、`scores/`，也沒有 `splits.json`，所以 `rq3_run.py train` 從來沒有真正執行過，只跑了 `--plan` |
| `$COMP_WORK/pi05/logs/`、`$COMP_WORK/out/08_second_policy/` 中有沒有 AUROC | 沒有 |
| 22:20 之後 `$COMP_WORK` 中新增或修改的檔案（排除 `pi05/`、`cache/` 與其他項目的 `ou/`、`pairing/`、`ou_*` log） | 只有本項目在 `out/08_second_policy/` 的結果檔與我自己的 log；沒有任何 π0.5 的分數檔 |
| 切分有沒有用到 π0.5 的成敗 | 沒有。`fold` 取自 `comp.data.folds()`，也就是 SmolVLA 同一場景的折。驗證場景由第一階段的 `rq3_data.make_split` 抽出，它只讀 `fold`、`cell_id`、`task_id`，不讀標籤（我讀了程式） |

## 2. 影像還原

**render log 與 manifest**（自己的程式 `cpu_check.py`，直接讀 `manifest.jsonl` 與 1,500 個影像檔）：

| 檢查 | 我的重算 | 結果檔 / 文件 | 一致 |
|---|---|---|---|
| manifest 行數、不重複的 key、`status = done` | 1,500、1,500、1,500 | 1,500 | 是 |
| manifest 的 key 集合 = `episodes.jsonl` 的 1,500 個 key | 是 | — | — |
| 標記為 `recovered`（沒有經過精確檢查就補進 manifest）的筆數 | 0 | — | — |
| 違反精確規則的筆數（settle 差 ≠ 0、錨定 > 0、qpos 差 > 1e-6、位置或夾爪差 > 1e-4） | 0 | 0 | 是 |
| `errors.jsonl` | 檔案不存在，也就是沒有任何拒絕或錯誤 | 「0 筆」 | 是 |
| 每個影像檔的呼叫數 = min(n_calls, 50)、`call_t` = 5i、`key` 正確 | 1,500 / 1,500 | 1,500 / 1,500 | 是 |
| 呼叫數 / 影像數 / 位元組 | 70,765 / 141,530 / 10,400,622,874 | 70,765 / 141,530 / 10.40 GB | 是 |
| 三次執行的筆數（`runs.jsonl`） | 4 + 20 + 1,476 = 1,500，錯誤 0 | 同 | 是 |
| 三次執行前的主機自我檢查（`host.json`） | 3 次都精確（SmolVLA 與 π0.5 的試跑 episode，settle 差 0.0、錨定 0） | 同 | 是 |

沒有任何一筆被略過或錨定。`p5_render.py` 的精確規則寫法是 `not track_qpos_err_max <= 1e-6`，遇到 NaN 也會拒絕。PICK 是 server C GPU 0（`gpu_dispatch.log` 22:27:30、22:30:00、22:30:55 三筆都是 PICK server C 0）。server C 屬於能重現物理模擬的主機。即使 `--server-label` 只是自己填的標記，1,500 筆全部精確重播這件事本身就排除了 server D。

**我自己重新渲染 10 筆**（`gpu_check.py`，`default_rng(777001)` 從依 key 排序的 1,500 筆中抽 10 筆，和工作者的抽樣無關）。依規則 2 執行 `gpu_status.sh 6000`，PICK 是 server B GPU 1（RTX 3090，也就是 π0.5 rollout 用的 GPU）。設定 `CUDA_VISIBLE_DEVICES=1`、`MUJOCO_EGL_DEVICE_ID=1`，在 tmux `comp-audit-x3` 中以 `nice -n 10` 執行。渲染時 `nvidia-smi` 顯示 GPU 1 用了 247 MiB，GPU 0（EXCLUDED）是 1 MiB。EGL 渲染不會出現在 compute 程序列表中。重播用的是第一階段的 `comp.render.EpisodeRenderer`，比較的程式是我自己寫的。

| 檢查 | 結果 |
|---|---|
| server B 的主機自我檢查（`render_frames.host_selftest`） | 精確（settle 差 0.0、錨定 0、qpos 差 1.18e-7） |
| 精確重播 | 10 / 10：settle 差 0.0、錨定 0、qpos 最大差 1.19e-7、呼叫數 = min(n_calls, 50) |
| 重現的 Proprioception vs. `call_state` | 位置最大差 5.9e-8 m、夾爪 1.9e-9、姿態 1.2e-7；取樣子步一律第 24 步 |
| `call_t` 與存下的影像檔相同 | 10 / 10 |
| 影像（482 次呼叫、964 張影像）與存下的影像（server C，RTX 4090）逐像素比較 | 9 / 10 筆完全相同。剩下 1 筆（KITCHEN_SCENE3，seed 0，init 42）有 1 張 wrist 影像的 1 個像素差 1 個灰階 |

我看到的差異是 964 張影像中 1 張、1 個像素、1 個灰階。這和盤點時同一張 GPU 渲染兩次的差異（2 張影像、8 個像素、1 個灰階）同一量級，也和工作者自己的 20 筆比較（1,978 張中 8 張、15 個像素、1 個灰階）一致，在第一階段定義的渲染雜訊（≤ 2 個灰階）以內。

## 3. 影像特徵

自己的程式（`gpu_check.py`），在同一次啟動中、同一張 GPU（server B GPU 1，RTX 3090）上執行，用第一階段的 `comp.vision.load_encoder("dinov3_vitb16")`，以抽取時相同的 batch size 128 編碼存下的影像。另外用 `default_rng(777001)` 抽 10 筆。

| 比較 | 結果 |
|---|---|
| 10 筆（479 次呼叫）重算，轉成 float16 後與存下的特徵比較 | 最大差 0.000977（= 2⁻¹⁰）；0 / 10 筆逐位元相同（每筆有 1,262–1,981 個值不同）；四個欄位的形狀都是 (n, 768) |
| 我在 server B 重新渲染的 10 筆影像的特徵（float32）vs. 存下的特徵（float16） | 最大差 0.00195 |

抽取是在 server D 的 RTX 4090 上做的，我和工作者都是在 RTX 3090 上重算。所以兩者都沒有驗證「同型 GPU 逐位元重現」，`data.md` 第 2 節也照實寫了。差異都在一次 float16 捨入的量級（工作者 20 筆最大 0.00195，我的 10 筆最大 0.000977）。這次編碼在 `nvidia-smi` 取樣之前就結束了，所以 GPU 1 只由 `CUDA_VISIBLE_DEVICES=1` 保證，沒有 `nvidia-smi` 的確認。

## 4. 資料集、折與切分

自己的程式（`cpu_check.py`，server A，只用 CPU，`CUDA_VISIBLE_DEVICES=""`，`nice -n 10`，BLAS 4 執行緒）。這段程式不經 `comp.p5_data`：場景索引與折由 `comp.data.episodes()`、`comp.data.folds()` 直接重建，標籤取自 `episodes.jsonl`。

| 檢查 | 我的重算 | 文件 | 一致 |
|---|---|---|---|
| 原始檔抽 100 筆（`default_rng(31337)`）：A = `chunks_env[:m, 0]` 攤平，逐位元相同且 dtype 相同 | 100 / 100（原始檔就是 float16，所以「逐位元」成立） | 1,500 / 1,500 | 是 |
| 同上：P = `call_state[:m]` | 100 / 100 | 1,500 / 1,500 | 是 |
| 超過 L 的部分全為 0 | 100 / 100 | 是 | 是 |
| `meta.json` 的 `row_layout` 第 0 列 | "requested instruction, noise eps0 (EXECUTED)" | 同 | 是 |
| 失敗數；`fail` 與 jsonl 相同 | 141；1,500 / 1,500 | 141；1,500 / 1,500 | 是 |
| `cell_id`、`task_id`、`tasks` 與 SmolVLA 的場景順序相同 | 1,500 / 1,500、1,500 / 1,500、是 | 同 | 是 |
| SmolVLA 每個場景只屬於一個折 | 是 | — | — |
| `fold` = SmolVLA 同場景的折 | 1,500 / 1,500 | 1,500 / 1,500 | 是 |
| 各折場景 / episode | 100 / 300（五折都是） | 同 | 是 |
| `L`、`n_calls` 與 jsonl 相符；`in_E` 全為 1 | 1,500 / 1,500；1,500 | 同 | 是 |
| 訓練、驗證、測試場景 vs. SmolVLA 的 `splits.json`（測試場景由我從 `fold` 自行重建） | 五折都相同；960 / 240 / 300 筆 | 同 | 是 |
| 各測試折的失敗數 | 35, 26, 23, 28, 29 | 「23 到 35 筆」 | 是 |
| V 的形狀與 dtype；抽 50 筆與特徵檔逐值相同、超過 L 為 0 | (1500, 50, 3072) float16；50 / 50 | 同；不符 0 | 是 |
| V 有無 NaN（全部） | 無 | 無 | 是 |
| V₀ 在同場景三筆之間：逐位元相同的場景、最大差 | 490 / 500、0.000488 | 490 / 500、4.9e-4 | 是 |

## 5. 時間順序

自己的程式，另抽 30 筆（`default_rng(424242)`，1,527 次呼叫），直接讀原始 episode 檔：

| 檢查 | 我的結果 | 工作者（40 筆、2,130 次呼叫） |
|---|---|---|
| `call_t` = 5i | 30 / 30 | 40 / 40 |
| Aₜ 前 k = min(5, T − 5t) 步 = 記錄的動作 | 最大差 4.87e-4（float16 捨入） | 4.9e-4 |
| 不是最後一次而 k ≠ 5 的呼叫 | 0 | 0 |
| Aₜ 第 k 步之後的計畫 vs. 那些步數實際執行的動作，差 ≤ 1e-3 的呼叫 | 1,497 次中 0 次 | 2,090 次中 0 次 |
| Pₜ（t ≥ 1）vs. 第 5t − 1 步之後記錄的 `eef`、`grip` | 0.0、0.0 | 0.0、0.0 |
| Pₜ 與 `eef[5t]`（第一個動作執行之後）的位置差，中位數 | 6.4e-3 m | 6.2e-3 m |

影像取自同一個觀測：我重新渲染的 10 筆，渲染時一併重現的 Proprioception 與 `call_state` 相差 ≤ 6e-8 m（第 2 節），而且影像與存下的影像相同。所以存下的第 t 張影像就是 Pₜ 那個觀測的影像。

## 6. 配對

自己的程式直接從 `episodes.jsonl` 建配對：在同一個（task, init）中，每一筆失敗配每一筆成功，條件是成功那次的 `n_calls ≥ c′`。規則與 `comp.pairs.build_pairs` 相同。

| c′ | 我的配對 / 場景 / 任務 | 各折（0–4） | 與 `pairs_c{c′}.csv` 的 (失敗 key, 成功 key) 集合 |
|---|---|---|---|
| 26 | 158 / 79 / 10 | 36, 36, 28, 32, 26 | 完全相同 |
| 50 | 127 / 69 / 9 | 30, 24, 25, 27, 21 | 完全相同 |
| 25 | 158 / 79 / 10 | 36, 36, 28, 32, 26 | 完全相同 |
| 49 | 129 / 70 / 9 | 30, 25, 25, 27, 22 | 完全相同 |

c′ = 26 與 50 都成立的配對是 127 對、69 個場景，與文件相同，也與盤點和更動紀錄 2 的檢查值（158 / 79、127 / 69）相同。`comp.p5_data.build_pairs` 的 `gi` 是 `comp.pairs.cells()` 的索引（`cell_id` 已在第 4 節核對），所以第一階段的 bootstrap 權重直接適用。

## 7. 訓練程式

- 讀過 `rq3_run.py`、`rq3_train.py`、`rq3_data.py`：訓練與計分的路徑上沒有用到 `rq3_data.T_MAX` 或 `rq3_data.CUTOFFS`。用 grep 確認過，只有 `rq3_build_dataset.py`、`rq3_selftest.py`、`ou_*.py` 與 p5 檔案用到它們。`rq3_run.py train` 啟動 worker 時會把整個 `sys.argv` 傳下去，所以 `--root`、`--dataset`、`--vis` 也會傳到每個 worker。`write_splits` 寫在 `--root` 之下（`$COMP_WORK/pi05/rq3/`），不會碰到第一階段的 `rq3/`。
- `rq3_run_plan.txt` 的工作數正確：720 個 LSTM（3 組 × 4 個時點 × 5 折 × 3 seed × 4 組超參數）加 60 個 LR，共 780 個；打亂標籤的 run 是 120 個。
- 時間推估的輸入與第一階段 `03_rq3_vision/train_time_main.csv` 的中位數相同：M4 2.51 / 3.44 秒、20 epoch；M6 1.21 / 1.75 秒、12 epoch；M7 1.78 / 2.91 秒、12 epoch。LR 的中位數在 2 到 33 秒之間。推估是以假設為基礎的換算，文件已寫明。
- smoke test 的數字（驗證損失 0.272、13 個 epoch、1.28 秒、979 MiB）我沒有重跑。它只用來證明訓練程式能跑完，不是結論的依據。

## 8. 檔案、目錄與硬碟

| 檢查 | 結果 |
|---|---|
| X3-prep 的 commit 動到的檔案（排除結果檔） | 只有 `p5_data.py`、`p5_build_dataset.py`、`p5_emb_check.py`、`p5_render.py`、`p5_run.py`、`p5_selftest.py`、`data.md`、`inventory.md`，全部屬於這個項目；沒有任何第一階段的檔案 |
| `$COMP_WORK/rq3`、`feats`、`frames`、`calib`、`poscontrol` 中 21:00 之後修改的檔案 | 沒有 |
| `ACTPROBE_AUDIT_ROOT` 中 21:00 之後修改的檔案（排除原專案的 `gpu_log`） | 沒有 |
| 受版本控制的檔案中有沒有主機名、絕對路徑、使用者名稱、e-mail；有沒有大於 3 MB 的檔案 | 都沒有 |
| 硬碟：`$COMP_WORK/pi05` | 影像 10,400,622,874 位元組，加上特徵與資料集，合計與文件的 11.36 GB 相符（`du -sh` 顯示 11G，單位是 GiB）。在 13 GB 的預算以內。`pi05_probe` 是 278 MB |

## 9. 發現的問題

| 等級 | 問題 | 依據 | 建議 |
|---|---|---|---|
| minor | `data.md` 第 1 節寫「其中 199 次呼叫已用 π0.5 本身確認過與 Policy 當時讀到的影像一致」，說得比數字多 | `inventory.md` 已經改寫過這一點：只用一次渲染時是 199 次中 197 次逐位元相同；不同的 2 次改用另一次渲染後是 2 次中 1 次；剩下 1 次無法證明 | 改成「199 次呼叫用 π0.5 本身檢查過，單一一次渲染 197 / 199 逐位元相同（見 inventory.md 第 5 節）」 |
| minor | 訓練檢查（server B GPU 1）的那次 GPU 啟動沒有 `nvidia-smi` 的確認，不符合規則 2 的「每次啟動都確認」 | 工作者自己在 open issues 和 `data.md` 中寫了。設定了 `CUDA_VISIBLE_DEVICES=1`，而且我在 22:56 前後的 dispatch 表確認 PICK 是 server B 1。這一點不影響任何數字。我自己的特徵重算也同樣太快結束，沒有被 `nvidia-smi` 取樣到 | 很短的工作可以在程式內記下 `torch.cuda.get_device_name` 與 GPU UUID（`torch.cuda.get_device_properties(0).uuid`），作為替代的證據 |
| minor | V₀ 的檢查用「float16 在 6 附近的間距 0.0039」當容許值，這個門檻很寬 | 實際的差 4.9e-4 是數值在 0.5 到 1 之間時 float16 的 1 個 ulp。文件把原因寫成「批次組成不同」，這是合理的推論（同一張影像、不同 batch 形狀），但沒有實驗驗證 | 不影響使用。可以把容許值改寫成「1 個 float16 ulp」，原因則寫成推論 |

沒有 major。下一個工作項目該注意的事（pi0.5 與 SmolVLA 的 key 字串相同，所以一定要傳 PairSet；`rq3_eval.py` 只有 `scores` 能用在 π0.5 上；完整重現的模型檔大約 3 GB，會超過這個項目的硬碟預算）在 `data.md` 第 10 節都寫了，我讀程式確認過這些說法正確。`rq3_eval.py scores` 在 π0.5 上能不能跑，要等到有模型才能實際驗證。

## 10. GPU 使用紀錄

啟動前在本機執行 `gpu_status.sh 6000`（表格已附加到 `complementarity/local/gpu_dispatch.log`）：

```
=== GPU status 2026-12-16 23:07:16 (need 6000 MiB) ===
server A 0 RTX 5090    275/32607   0%   3.74/32  ok
server B 0 RTX 3090      0/24576   0%   1.31/24  EXCLUDED
server B 1 RTX 3090      0/24576   0%   1.31/24  ok
server C 0 RTX 4090      9/24564   0%   1.00/24  ok
server D 0 RTX 4090    175/24564   0%  42.18/48  ok
PICK server B 1   (CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1)
```

一次啟動（tmux `comp-audit-x3`，大約 1.5 分鐘），內容是 10 筆重新渲染加上 20 筆 episode 的特徵編碼（10 筆存下的影像、10 筆我重新渲染的影像）。只用 CPU 的檢查在 server A 上執行。
