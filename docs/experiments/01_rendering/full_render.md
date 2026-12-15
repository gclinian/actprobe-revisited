# W2b + W4：全量影像還原與 DINOv3 特徵抽取

## 結果

**3,000 筆 LIBERO-10 episode 的影像全部還原完成，特徵也全部抽完，所有檢查通過。** 共 71,570 次 Policy Call、143,140 張影像（agent 與 wrist 各一張），沒有任何 episode 被拒絕（沒有 `errors.jsonl`），沒有任何一次錨定，settle 後狀態在 3,000 筆中全部與 float64 記錄逐位元相同。特徵檔與影像檔一對一，全部 3,000 個特徵檔沒有 NaN／Inf，也沒有 float16 overflow（最大絕對值 5.73）。

| 項目 | 通過條件 | 實測 | 判定 |
|---|---|---|---|
| 影像檔數 | 3,000，與 `episodes.csv` 的列一一對應 | 3,000；集合外的檔案 0 | 通過 |
| 每檔的影像數 | 每筆都等於 min(n_calls, 25) | 3,000 / 3,000 筆相符（合計 71,570 = 預期 71,570） | 通過 |
| 每檔內容格式 | agent、wrist 都是 (n, 256, 256, 3) uint8；`call_idx` = 0..n-1；`call_t` 遞增；`key` 正確 | 3,000 / 3,000 | 通過 |
| 被拒絕的 episode | 0 | 0（沒有 `errors.jsonl`） | 通過 |
| 精確重播（manifest） | settle 差 0、錨定 0、qpos 差 ≤ 1e-6 | settle 差最大 0.0；錨定合計 0；qpos 差最大 1.19e-7 | 通過 |
| Proprioception 對上 `call_state` | ≤ 1e-4 m | 最大 5.96e-8 m | 通過 |
| 特徵檔與影像檔一對一 | 沒有多也沒有少 | 3,000 個；只有特徵沒有影像 0、只有影像沒有特徵 0 | 通過 |
| 特徵檔內容 | 四個陣列都是 (n, 768) float16，`call_idx`、`call_t`、`key` 與影像檔相同 | 3,000 / 3,000 | 通過 |
| 隨機 300 個特徵檔：NaN／Inf | 0 | 0（最大絕對值 5.72） | 通過 |
| 隨機 300 個特徵檔：float16 overflow | 無（\|x\| ≤ 65504） | 無；也沒有 `overflow.jsonl` | 通過 |
| 全部 3,000 個特徵檔（額外檢查） | NaN／Inf 0、無 overflow | 0；最大絕對值 5.73 | 通過 |
| 影像硬碟用量 | ≤ 40 GB | 10.48 GB | 通過 |

來源：`complementarity/results/01_rendering_full/verify_summary.json`（逐筆在 `per_episode_check.csv`），執行資訊在 `run_info.json`。檢查程式是同一目錄的 `verify_full.py`（只用 CPU，在 server A 上跑，57 秒；隨機抽樣的種子 20261216）。

## 名詞

| 名詞 | 意思 |
|---|---|
| 影像檔 | `$COMP_WORK/frames/<episode stem>.npz`，格式見 `render_frames.py` 開頭的 output contract |
| 特徵檔 | `$COMP_WORK/feats/dinov3_vitb16/<episode stem>.npz`：`agent_cls`、`agent_pm`、`wrist_cls`、`wrist_pm`（CLS 與 patch token 平均，各 768 維 float16），格式見 `encoder.md` |
| n_calls | 該 episode 的 Policy Call 總數（`episodes.csv`）；只還原前 min(n_calls, 25) 次 |
| 短 episode | n_calls < 25 的 episode（在 25 次呼叫以內就結束，多半是成功） |
| 精確重播、錨定、settle | 同 `pilot.md` 的定義 |
| server A、server D | 同 `pilot.md`：server A 是 parts 1-3 rollout 所在的主機（RTX 3090），server D 是 Threadripper PRO 7965WX + RTX 4090 的主機 |

## 各任務的數量

| task_id | episode 數 | 成功數 | 影像組數（呼叫數） | 短 episode 數 |
|---|---|---|---|---|
| 0 | 300 | 114 | 7,500 | 0 |
| 1 | 300 | 257 | 7,387 | 90 |
| 2 | 300 | 277 | 7,303 | 139 |
| 3 | 300 | 289 | 6,866 | 227 |
| 4 | 300 | 167 | 7,241 | 126 |
| 5 | 300 | 270 | 5,679 | 250 |
| 6 | 300 | 137 | 7,194 | 103 |
| 7 | 300 | 195 | 7,411 | 78 |
| 8 | 300 | 135 | 7,500 | 0 |
| 9 | 300 | 203 | 7,489 | 11 |
| 合計 | 3,000 | 2,044 | 71,570 | 1,024 |

來源：`counts_per_task.csv`。每個呼叫有兩張影像（agent、wrist），所以影像總數是 143,140。總呼叫數與試跑時的估計（`01_rendering/estimate.json`：71,570）完全相同。

## 執行方式與時間

| 工作 | 主機與 GPU | 設定 | 開始 | 寫出 COMPLETE | 時間 |
|---|---|---|---|---|---|
| 影像還原 `render_frames.py --set l10` | server A, GPU 1（RTX 3090） | 8 workers，tmux `comp-render`，nice 10 | 00:41:53 | 01:06:25 | 本次 2,900 筆 1,467 s（約 24.5 分鐘），47.2 calls/s |
| 特徵抽取 `extract_features.py --tag dinov3_vitb16 --watch` | server D, GPU 0（RTX 4090） | tmux `comp-feats`，nice 10，batch 128 | 00:43:18 | 01:06:32 | 與還原同時進行，還原結束後 7 秒寫出 COMPLETE |

日期都是 2026-12-16。來源：`run_info.json`（取自兩個 log 與兩個 COMPLETE 檔）。

- 還原：開始前的主機自我檢查通過（settle 差 0.0、錨定 0、qpos 差 1.18e-7）。試跑留下的 100 筆直接沿用（`pilot.md` 在 server A 上重新驗證過），本次還原其餘 2,900 筆，0 錯誤，沒有重啟。
- 特徵抽取：每次呼叫 GPU 前都跑了 `gpu_status.sh`。還原啟動時挑到 server A, GPU 1；特徵抽取啟動時 server A, GPU 1 已被還原佔用，挑選結果是 server D, GPU 0，依規則使用。server D 不能用來還原影像的原因是 CPU 物理模擬不精確（`pilot.md`）；特徵抽取只把已存在的影像檔送進 encoder，不做物理模擬，所以不受影響。3,000 個特徵檔全部在同一張 GPU 上算出，彼此一致。注意 `encoder.md` 的延遲量測是在 RTX 3090 上做的，與這裡的 GPU 不同。
- 兩個工作都在 tmux 中執行，log 在 `$COMP_WORK/logs/render_frames.log` 與 `$COMP_WORK/logs/extract_features_dinov3_vitb16_full.log`；兩個 session 都已自行結束。

## 硬碟用量

| 目錄 | 大小 |
|---|---|
| `$COMP_WORK/frames`（3,000 個影像檔 + manifest） | 10.48 GB（預算 40 GB；試跑估計 10.5 GB） |
| `$COMP_WORK/feats/dinov3_vitb16` | 0.45 GB（`encoder.md` 估計上限約 0.46 GB） |
| `$COMP_WORK/out/01_rendering_full` | 0.6 MB |

來源：`du -sb`，記在 `run_info.json`。

## 與預先登記的差異

沒有新的差異。`pilot.md` 列出的差異（尤其是第 6、7 條：拒絕非精確重播、server D 不用於還原）照舊適用；本次沒有任何 episode 被拒絕，也沒有用到 server D 還原。

## 尚未做的事

- 在真實影像上跑 `extract_features.py --sanity`（`encoder.md` 的待辦）不在本工作範圍內，沒有做。這裡只檢查了特徵檔的形狀、對應、NaN 與 overflow。
- `pilot.md` 提到的任務 0、1、7 第 0 次呼叫時物體仍在掉落的現象，在全量資料中同樣存在（這是 Policy 實際看到的畫面）。

## 檔案

| 檔案 | 內容 |
|---|---|
| `complementarity/results/01_rendering_full/verify_summary.json` | 全部檢查的彙總 |
| `complementarity/results/01_rendering_full/per_episode_check.csv` | 每筆 episode 的檢查結果（影像數、manifest 的重播誤差、特徵最大絕對值與 NaN 數） |
| `complementarity/results/01_rendering_full/counts_per_task.csv` | 各任務的數量 |
| `complementarity/results/01_rendering_full/run_info.json` | 主機標記、時間、硬碟用量 |
| `complementarity/results/01_rendering_full/verify_full.py` | 產生上面三個檔的檢查程式（在伺服器上以 `$COMP_PY -B` 執行，輸出到 `$COMP_WORK/out/01_rendering_full`） |
