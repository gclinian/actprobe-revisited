# 稽核：v3 Y2（v3_safe，RQ1：SAFE-LSTM 與 STAC-Single）

**地位：探索性（exploratory）第三階段的獨立查核。** 對象是 commit `543441c`、`a20c5af`、`0dc3d3e`、`69871f2`、`a2cbace` 加入的 `audit/scripts/v3_safe_*.py`、`audit/results/final_1223_v3/safe_by_task.csv`、`audit/results/final_1223_v3/safe/`、`audit/results/final_1223_v3/figures/fig1_safe_pairing.{pdf,png}` 與 `docs/experiments/10_final_v3/rq1_safe.md`。規則：`docs/plan/PLAN_1223_V3.md` 第 4 節。

## 結論

**通過，沒有 blocker 或 major 問題。** 我用自己寫的程式（沒有 import worker 的程式，也沒有 import SAFE 或 `safeown_safeimport.py`）重算了所有決定性的數字，全部與 worker 的結果檔一致。發現的是 4 個 minor 問題（最後一節）。

- 查核時間：2026-12-17 16:14–16:17（台北時間），server A，只用 CPU（`CUDA_VISIBLE_DEVICES=""`，4 個 BLAS thread，nice 10）。全部重算（含 2,000 次重抽）約 7 秒。沒有用 GPU，所以沒有執行 `gpu_status.sh`。
- 我的程式與輸出放在 `$COMP_WORK/audit_tmp/v3_safe/`（不進 git）。
- 獨立的做法：
  - STAC-Single 依 SAFE 的公式自己用 numpy 重寫：相鄰 chunk 重疊 5 步，算 L2 norm 後取平均，第 0 次呼叫記 0。
  - split 的成員直接讀 `scores_seed{s}.npz` 的 `val_seen_idx` / `val_unseen_idx`。
  - T_task 由 `meta.jsonl` 的 `n_calls` 取每個任務的最小值。
  - 配對、h、分解、Macro、逐一排除與重抽都是自己寫的。

## 1. safe_by_task.csv 與分解（自己重算）

- **逐列比對**：`safe_by_task.csv` 的 54 個 split × 集合 × 任務或彙總列，我比了 402 個數值，最大差 5e-11（只是 CSV 的位數）。比對的欄位是成敗數、配對數、兩種占比、兩個 AUROC、Δ 與 T_task。worker 的 62 列 = 這 54 列加上 8 個平均列。
- **全成或全敗的任務**：有 4 列，n_pairs = 0，AUROC 與 Δ 都是 NA，但這些 rollout 仍在 Pooled 與跨任務配對內：
  - split 0 Seen 的 task 8（20 敗 / 0 成）
  - split 1 Unseen 的 task 8（50 / 0）
  - split 2 Seen 的 task 1（0 / 20）
  - split 2 Unseen 的 task 8（50 / 0）

  Pooled 的配對數等於 失敗數 × 成功數，所以這些 rollout 確實都留在 Pooled 內。
- **分解**：六個 split × 集合都自己重算，不只兩個。配對數、w、Δpool、Δsame、Δcross 全部相同。恆等式殘差最大 1.3e-16（規定 < 1e-9）。

| 集合 | 平均 w | Δpool | Δsame | Δcross | 跨任務占比 |
|---|---:|---:|---:|---:|---:|
| Seen | 0.0810 | 0.089677 (+8.97) | 0.010452 (+1.05) | 0.097466 (+9.75) | 91.90% |
| Unseen | 0.1947 | 0.061858 (+6.19) | −0.140868 (−14.09) | 0.105119 (+10.51) | 80.53% |

- Unseen 的三個 split：Δsame = −0.0452、−0.3774、0.0000，Δpool = +0.1329、+0.0313、+0.0214。
- 不含 split 1 時，Δsame = −0.022595（−2.26），Δpool = +0.0771。
- split 1 Unseen：task 5 占 624 / 673 對，task 7 占 49 對。
- split 2 Unseen 的 Δsame 剛好是 0：task 6 是 −2/429，task 9 是 +2/525；兩個方法都排對 740 / 954 對。
- 與 `audit/results/review_tables/T4c_safe_own.csv` 一致（三個 split 平均，points）：

| 數字 | Seen | Unseen |
|---|---:|---:|
| STAC-Single Pooled | 83.71 | 77.49 |
| SAFE-LSTM Pooled | 92.68 | 83.68 |
| 同任務 SAFE-LSTM | 82.64 | 60.37 |
| 同任務 STAC-Single | 81.59 | 74.45 |

- 既有區間 [−24.81, +6.42] 的來源列確認為 `audit/results/safe_own/g4_lstm/g4_bootstrap_diff.csv` 第 17 列 `lstm_encoded_mean,val_unseen,task,within`（−0.248085, 0.064183）。

## 2. Task 5

- **身分**：Task 5 是 "pick up the book and place it in the back compartment of the caddy"，T_task = 29。它在 split 0 與 split 1 都是 Unseen（各 50 次）；在 split 2 是 Seen（20 次評估，30 次訓練）。
- **STAC-Single**：兩個 split 的 task 5 同任務 STAC-Single AUROC 都是 0.751603。我的 STAC 不依賴 split，所以必然相同（見 minor 1）。
- **SAFE-LSTM**：split 0 減 split 1 平均 +0.0980，範圍 −0.1831 到 +0.3769，與 `task5_check.csv` 相同。

## 3. 敏感度與重抽（step 4）

逐次呼叫的分數兩種方法都有，所以 step 4 的條件成立。我自己重算的數字與 worker 一致（三個 split 平均，points）：

- **前 29 次呼叫**：
  - Pooled：Seen +26.99、Unseen +19.83。
  - Unseen 同任務：−12.76。
  - STAC-Single 的 Pooled AUROC：0.621 / 0.580。
- **Macro**：Seen +4.72、Unseen −6.72。
- **逐一排除任務（Unseen 同任務）**：

| 排除 | 0 | 3 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Δsame | −16.76 | −17.58 | +5.62 | −13.96 | −15.07 | −14.09 | −14.24 |

  Seen 逐一排除時介於 −3.20（排除 task 3）與 +7.18（排除 task 2）之間。
- **重抽**：2,000 次，`default_rng(20261118)`，以 (task, outcome) 格子排序，對全部 500 個 ID 重抽。我依規格自己寫，結果與 worker 的抽樣逐次相同，下列區間全部一致：

| 數字 | 95% 區間 |
|---|---|
| Seen Pooled | [+4.87, +13.51] |
| Seen 同任務 | [−8.96, +10.91] |
| Unseen Pooled | [+2.67, +10.43] |
| Unseen 同任務 | [−23.45, −3.01] |
| Unseen 跨任務 | [+7.39, +13.83] |
| Unseen 同任務，不含 split 1 | [−10.80, +6.66] |
| Unseen Macro | [−13.90, +1.17] |
| 前 29 次呼叫，Unseen 同任務 | [−22.67, −1.23] |

- 所有敏感度列都標為 sensitivity（`sensitivity.csv`、`bootstrap.csv` 的 `status` 欄；文件表 3 的標題）。時間窗 29 是全部 rollout 的最少呼叫次數，不是從 Unseen 結果選出來的。我沒有發現任何用 Unseen 結果做的選擇。

## 4. STAC 核對（step 5）

`stac_check.md` 是真正的逐行比較：函數、exec_horizon、overlap、首步、running max、時間窗、split 都對到 SAFE 的原始碼行號。我在 server 上讀了 SAFE 的原始碼，確認以下三點：

- `failure_prob/data/pizero_fast.py` 為每個指標另外存了 `<metric>_rmean` = cumsum / t。
- `scripts/get_wandb_metrics.py` 第 322–329 行用 `if metric in row["method_full"]` 做子字串比對。
- 第 343 行以 `val_seen` 取 `idxmax`。

我自己用 running mean 重算的 STAC-Single Pooled 是 0.854640 / 0.811594，與論文的 85.46 / 81.16 一致。「已找到原因」有根據。running mean 的整套分析標為「未預先指定」，不用於結論。我重算的值也相同：

| 集合 | Pooled | 同任務 | 跨任務 |
|---|---:|---:|---:|
| Seen | +7.21 | −1.55 | – |
| Unseen | +2.52 | −17.77 | +6.93 |

## 5. 文件、圖與檔案

- `rq1_safe.md` 的數字我逐一對過結果檔與自己的重算，沒有發現超過進位誤差的差異。T_task 範圍 29–104、Pooled 配對數 4,000–5,621、同任務配對數 270–1,549 都對。
- 結論句只有規格允許的「名次對配對方式敏感」，並列出不可以說的話。其餘句子（例如「Unseen 的方向主要由一個任務決定」）是對數字的描述，有逐一排除任務的數字支持。文件明說分解是會計恆等式、不是因果分解。
- 圖 1：數值與表 1、表 2 相同，配色為 Okabe-Ito 加斜線。PDF 23 KB、PNG 171 KB，PDF 沒有日期或 Producer。版面小問題見 minor 3。
- 這幾個 commit 只新增檔案，沒有改動任何既有的檔案。
- 所有追蹤檔案都 grep 過，沒有主機名稱、絕對路徑或使用者名稱。

## Minor 問題

1. **Task 5 的 STAC 檢查不可能失敗。** `v3_safe_by_task.py` 的 task 5 區塊寫的是 `s0 = stac_series(i); s1 = stac_series(i)`：同一個函數讀同一個檔案兩次，與 split 無關。「在兩個 split 分別重算」的說法因此不準確。`stac_single_used_split{0,1}` 也來自同一個不分 split 的字典。性質本身是真的（STAC 不需訓練、T_task 用全部 500 次 rollout 計算，兩個 split 的同任務 AUROC 都是 0.751603），但 `checks.md` 第 10 項與文件應寫成「依構造必然相同」，而不是一項通過的檢驗。
2. **Seen 的 Macro 區間沒有揭露任務集合會變動。** 重抽的格子包含訓練用的 rollout，所以一個 Seen 任務的少數評估失敗常常一次都沒被抽中。例如 split 0 與 split 1 的 task 1 都只有 1 次失敗，約 29% 的重抽中整個 task 1 失去一類。在 75.7% 的重抽中，至少有一個 Seen 任務失去一類。Macro 對該次重抽仍存在的任務平均，因此「2,000 valid draws」在 Seen 是對變動的任務集合而言。Seen 的同任務 w 也隨重抽變動（manifest 只說 Unseen 的 w 固定）。這只影響標為 sensitivity 的 Seen Macro 區間 [−6.59, +12.11]，不影響結論，但應在文件中註明。
3. **圖 1 的版面小問題。** 在 (b) 中，split 2 的 "+2.1" 與 "+0.0" 兩個數字重疊；"+13.3" 壓到 y 軸。在 (c) 中，"T7 / 49" 擠在很窄的長條上，緊貼右側的 "673 pairs"。底部說明字很小、灰色，印刷時可能難讀。數值本身正確。
4. **「分數方向」的排除比較弱。** `stac_variants.csv` 的 `neg_raw` 因為首步的 0 變成最大值而成為常數（AUROC 0.5），所以並沒有真正測試反向的排序。running mean 已經精確重現論文數字，所以不影響「已找到原因」的結論。

## 重跑我的查核

在 server 上（CPU，數秒）：

```bash
source <mirror>/complementarity/env.sh
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4
nice -n 10 $COMP_PY -I -B $COMP_WORK/audit_tmp/v3_safe/audit_safe.py $COMP_WORK/audit_tmp/v3_safe/out 2000
```

這支程式不進 git。
