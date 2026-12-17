# RQ1（v3 項目 S）：SAFE-LSTM 與 STAC-Single，逐 split、逐任務的分解

**地位：探索性分析。** 這一項在看過第一、二階段的結果之後才提出，重用同一批 rollout 與已儲存的分數。規則寫在 [`docs/plan/PLAN_1223_V3.md`](../../plan/PLAN_1223_V3.md) 第 4 節，早於本文件的任何數字。沒有訓練任何模型，也沒有產生新的 rollout；第一、二階段的結果檔一律不動。

## 先講結果

1. 在本專案的重現中（SAFE 公開的 π0-FAST × LIBERO-10 rollout，三個 SAFE split 的平均），SAFE-LSTM 減 STAC-Single 的差值 Δ 在 Unseen 任務上，Pooled 配對是 +6.19 points，同任務配對是 −14.09 points，跨任務配對是 +10.51 points。三者的關係是恆等式 Δpool = w × Δsame + (1 − w) × Δcross，w 是同任務配對的占比；Unseen 的 w 平均是 19.47%。
2. Unseen 同任務的負值，大部分來自 SAFE task 5（"pick up the book and place it in the back compartment of the caddy"）。task 5 在 split 0 與 split 1 都是 Unseen；在 split 1 占了 673 對同任務配對中的 624 對（92.7%），該 split 的同任務 Δ 是 −37.74 points。把 task 5 從每個 split 拿掉後，Unseen 同任務 Δ 的三個 split 平均是 +5.62 points；不拿掉 task 5、只拿掉 split 1，則是 −2.26 points。
3. Seen 任務上，Pooled Δ 是 +8.97 points，同任務 Δ 是 +1.05 points，2,000 次重抽的 95% 區間是 [−8.96, +10.91]，包含 0。
4. 所以，在本專案的重現中，兩個方法的名次對配對方式敏感：Pooled 配對下 SAFE-LSTM 較高；同任務配對下，Seen 無法區分，Unseen 的方向主要由一個任務決定。
5. 本專案的 STAC-Single 與 SAFE 論文的差距（Unseen Pooled 77.49 對 81.16）已經找到原因：SAFE 論文表中的 STAC-Single 是每次呼叫分數的 running mean（`stac_single_rmean`）。用它重算，得到與論文相同的 85.46 / 81.16。本文件的主結果仍依規格使用原本的 STAC-Single（每次呼叫的原始分數）。

## 資料、分數與符號

- **Policy 與資料**：SAFE 作者公開的 π0-FAST 在 LIBERO-10 的 500 次 rollout（10 個任務各 50 次）。本專案先前已用 SAFE 自己的程式重現 SAFE-LSTM（[`audit/results/safe_own/`](../../../audit/results/safe_own/inventory.md)）。
- **Split**：SAFE 的 seed 0、1、2。每個 split 隨機選 7 個 Seen 任務與 3 個 Unseen 任務。Seen 任務的 rollout 有 60% 用於訓練、40% 用於評估（val_seen）；Unseen 任務的全部 rollout 都用於評估（val_unseen）。各 split 的 Unseen 任務：split 0 = {0, 3, 5}，split 1 = {5, 7, 8}，split 2 = {6, 8, 9}。
- **SAFE-LSTM**：設定 `lstm_encoded_mean`，每個 split 的模型由 SAFE 的程式訓練，每次 Policy Call 輸出一個分數（已儲存）。
- **STAC-Single**：SAFE 的 `compute_stac_metrics_single`。對每次 Policy Call，比較前一次與這一次預測的 action chunk 重疊的 5 步：7 維 action 差的 L2 norm，再對 5 步平均。第 0 次呼叫記 0。replan steps = 5。不需訓練，所以同一個 rollout 在每個 split 的分數相同。
- **評分方式**（SAFE 原本的方式）：每次 rollout 的分數 = 該任務最短時間窗內的 running max，也就是 max(s[0 : T_task])；T_task 是該任務所有 rollout 中最少的 Policy Call 次數（29 到 104 次；task 5 是 29 次，最短）。
- **配對與 AUROC**：一次失敗與一次成功配成一對。失敗那次分數較高記 1，相等記 0.5，較低記 0；AUROC 是配對的平均。**Pooled** = 一個 split、一個評估集合內的所有失敗 × 成功配對；**同任務（same-task）** = 兩次 rollout 屬於同一個任務的配對（pair-weighted，配對多的任務權重大）；**跨任務（cross-task）** = 其餘配對。**Macro** = 只用兩類都有的任務，每個任務的同任務 AUROC 等權平均。
- **Δ** = SAFE-LSTM 的 AUROC 減 STAC-Single 的 AUROC，在同一組配對上。**w** = 同任務配對數 ÷ Pooled 配對數。
- 先在每個 split 內計算，再對三個 split 平均。表中同時列 0–1 尺度的原始值與 points（× 100）。
- 全成或全敗的任務沒有同任務配對：同任務 AUROC 記 NA，但它的 rollout 仍在 Pooled 與跨任務配對內。

## 表 1：恆等式 Δpool = w × Δsame + (1 − w) × Δcross

Policy π0-FAST；監控器 SAFE-LSTM（讀 π0-FAST 的 hidden state）與 STAC-Single（讀 action chunk）；評分 = 任務最短時間窗內的 running max；沒有 fold（SAFE 的 split）；點估計，沒有區間。來源：[`safe_decomposition.csv`](../../../audit/results/final_1223_v3/safe/safe_decomposition.csv)。地位：探索性。

| 集合 | split | 配對數 Pooled / 同任務 / 跨任務 | w | Δpool | Δsame | Δcross | 恆等式殘差 |
|---|---|---|---:|---:|---:|---:|---:|
| Seen | 0 | 4,644 / 270 / 4,374 | 0.058 | 0.0146 (+1.46) | −0.0185 (−1.85) | 0.0167 (+1.67) | 8e-17 |
| Seen | 1 | 4,539 / 403 / 4,136 | 0.089 | 0.0899 (+8.99) | 0.0447 (+4.47) | 0.0943 (+9.43) | −1e-17 |
| Seen | 2 | 4,000 / 384 / 3,616 | 0.096 | 0.1645 (+16.45) | 0.0052 (+0.52) | 0.1814 (+18.14) | 3e-17 |
| Seen | 平均 | – | 0.081 | **0.0897 (+8.97)** | **0.0105 (+1.05)** | 0.0975 (+9.75) | – |
| Unseen | 0 | 5,525 / 1,549 / 3,976 | 0.280 | 0.1329 (+13.29) | −0.0452 (−4.52) | 0.2022 (+20.22) | 6e-17 |
| Unseen | 1 | 5,621 / 673 / 4,948 | 0.120 | 0.0313 (+3.13) | −0.3774 (−37.74) | 0.0869 (+8.69) | 1e-17 |
| Unseen | 2 | 5,184 / 954 / 4,230 | 0.184 | 0.0214 (+2.14) | 0.0000 (0.00) | 0.0262 (+2.62) | −1e-16 |
| Unseen | 平均 | – | 0.195 | **0.0619 (+6.19)** | **−0.1409 (−14.09)** | **0.1051 (+10.51)** | – |
| Unseen | 平均（不含 split 1） | – | 0.232 | 0.0771 (+7.71) | −0.0226 (−2.26) | 0.1142 (+11.42) | – |

- 每一列的殘差都小於 1e-9（最大的絕對值是 1.3e-16），恆等式成立。
- Unseen 的跨任務配對占比平均是 80.53%（三個 split 依序 71.96%、88.03%、81.60%）。
- 先前的數字都重現了：Seen 的 Pooled +8.97、同任務 +1.05；Unseen 的 Pooled +6.19、同任務 −14.09（三個 split 是 −4.52、−37.74、0）；組內預期的 Unseen 跨任務 Δ 約 +10.51、跨任務占比約 80.5%，確認為 +10.51 與 80.53%。66 個與既有表格（`audit/results/safe_own/g4_lstm/g4_per_seed.csv`）的比對，最大差異是 1.3e-16（[`repro_check.csv`](../../../audit/results/final_1223_v3/safe/repro_check.csv)）。
- split 2 的 Unseen 同任務 Δ 剛好等於 0 是巧合，不是兩個方法給出相同的分數：task 6 的 Δ 是 −2/429（−0.47 points），task 9 是 +2/525（+0.38 points），兩個方法都在 954 對中排對 740 對。
- **這個分解是會計恆等式，不是因果分解。** Δcross 是跨任務配對上的差值，不能解讀成「Task Prior 的因果占比」，也不表示跨任務的表現必然來自任務身分。

## 表 2：Unseen 任務，逐 split、逐任務

設定同表 1。來源：[`safe_by_task.csv`](../../../audit/results/final_1223_v3/safe_by_task.csv)（`row_type = task`；Seen 任務的對應各列也在同一個檔案）。在這個 CSV 中，只有一種結局的任務（4 列：split 0 Seen task 8、split 1 Unseen task 8、split 2 Seen task 1、split 2 Unseen task 8）沒有同任務配對，`auroc_safe_lstm`、`auroc_stac_single`、`delta` 三欄是空白，**空白就是 NA**；本表寫成 NA。地位：探索性。

| split | task | T_task | 失敗 / 成功 | 同任務配對 | 占同任務配對 | 占 Pooled 配對 | SAFE-LSTM | STAC-Single | Δ |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 49 | 8 / 42 | 336 | 21.7% | 6.1% | 0.8631 (86.31) | 0.6190 (61.90) | +0.2440 (+24.40) |
| 0 | 3 | 41 | 31 / 19 | 589 | 38.0% | 10.7% | 0.7861 (78.61) | 0.6604 (66.04) | +0.1256 (+12.56) |
| 0 | 5 | 29 | 26 / 24 | 624 | 40.3% | 11.3% | 0.3894 (38.94) | 0.7516 (75.16) | −0.3622 (−36.22) |
| 1 | 5 | 29 | 26 / 24 | 624 | **92.7%** | 11.1% | 0.3446 (34.46) | 0.7516 (75.16) | −0.4071 (−40.71) |
| 1 | 7 | 45 | 1 / 49 | 49 | 7.3% | 0.9% | 1.0000 (100.00) | 1.0000 (100.00) | 0.0000 (0.00) |
| 1 | 8 | 104 | 50 / 0 | 0 | 0% | 0% | NA | NA | NA |
| 2 | 6 | 39 | 11 / 39 | 429 | 45.0% | 8.3% | 0.7110 (71.10) | 0.7156 (71.56) | −0.0047 (−0.47) |
| 2 | 8 | 104 | 50 / 0 | 0 | 0% | 0% | NA | NA | NA |
| 2 | 9 | 48 | 35 / 15 | 525 | 55.0% | 10.1% | 0.8286 (82.86) | 0.8248 (82.48) | +0.0038 (+0.38) |

- task 5 的 50 次 rollout 在 split 0 與 split 1 都在 val_unseen。兩個 split 的 STAC-Single 分數**依構造必然相同**：STAC-Single 不需訓練，時間窗 T_task 又是用全部 500 次 rollout 算的，所以 split 完全不進入計算；[`task5_check.csv`](../../../audit/results/final_1223_v3/safe/task5_check.csv) 中兩個 split 的 STAC-Single 欄是同一個計算做兩次（差 0），不是一項獨立的檢驗。SAFE-LSTM 的分數不同，因為兩個 split 的模型不同：split 0 減 split 1 平均 +0.098，範圍 −0.183 到 +0.377。兩個 split 的 task 5 同任務 AUROC 都遠低於 STAC-Single（0.389 與 0.345，STAC-Single 是 0.752）。task 5 在 split 2 是 Seen 任務，那裡 SAFE-LSTM 是 0.635、STAC-Single 是 0.896（同一個檔案）。
- task 8 在整批資料中 50 次全部失敗，所以沒有同任務配對；它的 rollout 只出現在 Pooled 與跨任務配對中。

## 表 3：敏感度（全部標為 sensitivity，只作描述）

設定同表 1，以下另註。區間：2,000 次重抽（`numpy.random.default_rng(20261118)`），在每個 task × outcome 內，對全部 500 次 rollout 的 ID 重抽。同一個 ID 在它出現的每個 split 中權重相同；配對的權重是兩次 rollout 的權重相乘；先算每個 split，再對三個 split 平均，區間直接對差值計算（95% percentile）。這個重抽把任務視為固定，只反映 rollout 的抽樣變異，不反映「換一組任務」的變異。來源：[`bootstrap.csv`](../../../audit/results/final_1223_v3/safe/bootstrap.csv)、[`sensitivity.csv`](../../../audit/results/final_1223_v3/safe/sensitivity.csv)。地位：探索性，sensitivity。

| 比較 | 集合 | 三個 split 的平均 Δ [95% CI] | points |
|---|---|---|---|
| 主設定（T_task 時間窗），Pooled | Seen | 0.0897 [0.0487, 0.1351] | +8.97 [+4.87, +13.51] |
| 主設定，同任務 | Seen | 0.0105 [−0.0896, 0.1091] | +1.05 [−8.96, +10.91] |
| 主設定，跨任務 | Seen | 0.0975 [0.0554, 0.1422] | +9.75 [+5.54, +14.22] |
| 主設定，Pooled | Unseen | 0.0619 [0.0267, 0.1043] | +6.19 [+2.67, +10.43] |
| 主設定，同任務 | Unseen | −0.1409 [−0.2345, −0.0301] | −14.09 [−23.45, −3.01] |
| 主設定，跨任務 | Unseen | 0.1051 [0.0739, 0.1383] | +10.51 [+7.39, +13.83] |
| 主設定，同任務，不含 split 1 | Unseen | −0.0226 [−0.1080, 0.0666] | −2.26 [−10.80, +6.66] |
| (b) 任務等權 Macro | Seen | 0.0472 [−0.0659, 0.1211] | +4.72 [−6.59, +12.11] |
| (b) 任務等權 Macro | Unseen | −0.0672 [−0.1390, 0.0117] | −6.72 [−13.90, +1.17] |
| (a) 共同時間窗：前 29 次呼叫，Pooled | Seen | 0.2699 [0.2002, 0.3446] | +26.99 [+20.02, +34.46] |
| (a) 前 29 次呼叫，同任務 | Seen | 0.0503 [−0.0599, 0.1606] | +5.03 [−5.99, +16.06] |
| (a) 前 29 次呼叫，Pooled | Unseen | 0.1983 [0.1364, 0.2655] | +19.83 [+13.64, +26.55] |
| (a) 前 29 次呼叫，同任務 | Unseen | −0.1276 [−0.2267, −0.0123] | −12.76 [−22.67, −1.23] |

- (b) Macro 的區間要注意：每次重抽只對「該次重抽中兩類都還在」的任務平均。重抽的格子包含訓練用的 rollout，所以一個 Seen 任務少數幾次的評估失敗（或成功）可能一次都沒被抽中，這個任務就在該次重抽中退出 Macro。在 2,000 次重抽中，有 75.6% 至少有一個 Seen 任務在至少一個 split 中退出（三個 split 依序 42.3%、53.3%、10.8%；例如 task 1 在 split 0 與 split 1 都只有 1 次評估失敗，分別在 29.4% 與 28.8% 的重抽中退出）。所以 Seen Macro 的區間 [−6.59, +12.11] 是在一個每次重抽都可能不同的任務集合上算的。Unseen 任務的 rollout 全部用於評估，類別數固定，沒有任何任務退出（0%）。同樣的原因，Seen 的同任務占比 w 也隨重抽變動（三個 split 平均 0.081，95% 區間 [0.069, 0.093]），Unseen 的 w 則固定。來源：[`run_info.json`](../../../audit/results/final_1223_v3/safe/run_info.json) 的 `macro_task_set_by_draw`、`bootstrap.csv` 的 `w_same_task` 列。
- (a) 29 是全部 rollout 最少的呼叫次數，也是最短的任務時間窗（task 5）；每次 rollout 都至少有 29 次呼叫。在前 29 次呼叫，STAC-Single 的 Pooled AUROC 只有 0.621（Seen）與 0.580（Unseen），所以 Pooled Δ 變大。
- 既有的、以任務為單位重抽的區間：Unseen 同任務 Δ 是 [−0.2481, +0.0642]，即 [−24.81, +6.42] points（來源 `audit/results/safe_own/g4_lstm/g4_bootstrap_diff.csv`，列 `lstm_encoded_mean,val_unseen,task,within`）。它包含 0；上表以 rollout 重抽的區間 [−23.45, −3.01] 不包含 0。兩者回答不同的問題：前者把任務當成抽樣單位，後者把這幾個任務固定。
- (c) 逐一排除任務（在每個含有該任務的 split 都拿掉，再對三個 split 平均）的 Unseen 同任務 Δ：

| 排除的任務 | 0 | 3 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Δsame（0–1） | −0.1676 | −0.1758 | **+0.0562** | −0.1396 | −0.1507 | −0.1409 | −0.1424 |
| points | −16.76 | −17.58 | **+5.62** | −13.96 | −15.07 | −14.09 | −14.24 |

  只有排除 task 5 會讓方向改變。排除 task 5 後，split 1 只剩 task 7（1 次失敗、49 對），兩個方法都是 1.0。Seen 同任務 Δ 在逐一排除任務時介於 −0.0320（排除 task 3）與 +0.0718（排除 task 2）之間。

- 沒有用任何 Unseen 的結果選擇參數：時間窗 29、重抽方式與逐一排除都由規格決定。

## STAC-Single 的實作核對（step 5）

逐行的比較在 [`stac_check.md`](../../../audit/results/final_1223_v3/safe/stac_check.md)，變體的數字在 [`stac_variants.csv`](../../../audit/results/final_1223_v3/safe/stac_variants.csv)。

- 函數、replan steps = 5、第 0 次呼叫記 0、相鄰 chunk 的 5 步重疊、L2 norm 後對重疊步平均、running max、每個任務的最短時間窗，本專案的版本都與 SAFE 的程式（commit b8e31df）相同。
- 差異在時間上的彙整。SAFE 的資料載入程式同時存了每個指標的 running mean（`stac_single_rmean`）。整理論文表格的程式用子字串比對指標名稱，所以 `stac_single_rmean` 也算成 "stac_single"；接著保留三個 seed 平均 val_seen 最高的那一個。running mean 版本在 Seen / Unseen 得到 0.8546 / 0.8116（85.46 / 81.16），與論文相同；本專案的原始版本是 0.8371 / 0.7749（83.71 / 77.49）。
- 已排除的原因：split 的組成、時間窗、第 0 次呼叫的 0、replan steps 不是 5、用整段 rollout 的最大值、只取單一時點。分數方向沒有用檢驗排除：反向變體 `neg_raw` 是退化的（−raw 的最大值永遠是第 0 次呼叫補上的 0，分數是常數，AUROC 0.5），所以它不能檢驗方向；方向（越高越可能失敗）依據的是 SAFE 的程式碼，以及用這個方向的 running mean 重現了論文的兩個數字。論文正文只提到「當下分數」與「累加（cumsum）」兩種版本，沒有提到 running mean；論文的描述與程式不一致。
- 核對時間：16:04 到約 16:12（台北時間），在兩小時的限制內。
- **未預先指定**：用 running mean 版本重做整個分解（[`stac_rmean/`](../../../audit/results/final_1223_v3/safe/stac_rmean/safe_decomposition.csv)），三個 split 的平均 Δ：Seen Pooled +7.21、同任務 −1.55；Unseen Pooled +2.52、同任務 −17.77、跨任務 +6.93 points。這組數字只供參照，不用於任何結論。

## 圖 1

![fig1](../../../audit/results/final_1223_v3/figures/fig1_safe_pairing.png)

[`fig1_safe_pairing.pdf`](../../../audit/results/final_1223_v3/figures/fig1_safe_pairing.pdf)。(a) Seen、(b) Unseen：每個 SAFE split 與三個 split 的平均，Pooled 配對（藍）與同任務配對（橘色斜線）的 Δ = SAFE-LSTM − STAC-Single（points）。(c) Unseen：每個 split 的同任務配對由哪些任務組成（T5 = SAFE task id 5，黑色；格內數字是配對數，太窄的 T7 標在長條右側；每列左側是該 split 的同任務配對總數；"one class" = T8 全部失敗，沒有同任務配對）。Policy π0-FAST，LIBERO-10，500 次 rollout；評分 = 任務最短時間窗內的 running max；點估計，沒有區間；Pooled 配對數 4,000 到 5,621、同任務配對數 270 到 1,549（每個 split 的數字見表 1）；每個 split 7 個 Seen、3 個 Unseen 任務。來源 `safe_decomposition.csv`、`safe_by_task.csv`；產圖程式 `audit/scripts/v3_safe_fig.py`。地位：探索性。

## 可以說與不可以說

可以說（只有這一句）：**在本專案的重現中，SAFE-LSTM 與 STAC-Single 的名次對配對方式敏感。**

數字上的支持：Pooled 配對下兩個集合的 Δ 都為正（+8.97、+6.19）；同任務配對下 Seen 的區間包含 0（+1.05 [−8.96, +10.91]），Unseen 為負（−14.09），但 Unseen 的負值主要來自 task 5，排除 task 5 後是 +5.62，以任務為單位重抽的區間 [−24.81, +6.42] 包含 0。

不可以說：

- 不說「推翻 SAFE」或「SAFE 不如 STAC-Single」。
- 不說「跨任務的表現必然來自 Task ID 或 Task Prior」。恆等式只是把 Pooled 的差值依配對種類拆開，不是因果分解。
- 不延伸到 SAFE 的實機結果或警報時間（conformal、detection time）的結果；本項只有模擬中的 AUROC。
- 不把以 rollout 重抽的區間當成「對其他任務也成立」的證據。

## 限制

- 只有三個 split；每個 split 只有 3 個 Unseen 任務，其中 task 8 全部失敗，所以 split 1 與 split 2 實際上只有兩個任務有同任務配對。
- 一個任務（task 5）主導 split 1 的同任務配對（92.7%），也是 split 0 最大的一個任務（40.3%）。task 5 的時間窗最短（29 次呼叫）；本項的資料不能分辨 task 5 的結果是來自任務本身、短時間窗或其他原因。
- Seen 任務的評估集合每個任務只有 20 次 rollout，同任務配對很少（每個 split 270 到 403 對）。
- 本專案的 STAC-Single 是每次呼叫的原始分數，SAFE 論文表中的是 running mean；兩者的差距已找到原因，但本文的主結果依規格使用原始分數。用 running mean（未預先指定）時，Seen 同任務 Δ 變成負值（−1.55），Unseen 同任務 Δ 更負（−17.77）。
- SAFE-LSTM 只用一個設定（`lstm_encoded_mean`），是本專案重現的版本，不是 SAFE 論文經過搜尋後挑出的設定。
- 重抽區間把任務視為固定。

## 規格與組內計畫的差異

本項目依 `docs/plan/PLAN_1223_V3.md` 第 4 節執行。組內 12/17 的計畫（第 2 節）與規格在本項目的內容一致；規格沒有寫出、而計畫寫出的兩個預期數字（Unseen 跨任務 Δ 約 +10.51、跨任務占比約 80.5%）都已確認。執行時的補充（規格沒有寫死的操作）：同分只在完全相等時記 0.5，沿用既有重現與 SAFE 的 `sklearn` 指標（實際上沒有任何同分，`ties.csv`）；重抽的格子包含訓練用的 rollout，使同一個 ID 在每個 split 的權重相同；逐一排除任務時，對三個 split 都平均（沒有該任務的 split 數值不變）。這些記在 [`manifest.json`](../../../audit/results/final_1223_v3/safe/manifest.json) 的 `deviations`。

## 檢查

21 項檢查與量測值在 [`checks.md`](../../../audit/results/final_1223_v3/safe/checks.md)：重現既有數字（最大差 1.3e-16）、恆等式殘差（< 1e-9）、沒有同分、重跑結果逐位元相同、圖的大小與配色。task 5 的 STAC-Single 在兩個 split 相同，是依構造必然的結果，不算一項通過的檢驗（第 10 項）。

**驗證後的修正（2026-12-17 17:07–17:09 台北時間）。** 獨立查核（[`docs/experiments/05_audit/v3_safe.md`](../05_audit/v3_safe.md)）提出 4 個 minor 問題，已處理：(1) task 5 的 STAC-Single 比較改寫為「依構造必然相同」（本文表 2 下方、`checks.md` 第 10 項、程式註解）；(2) Seen Macro 的任務集合隨重抽變動，補上比例（表 3 下方、`manifest.json` 的 `deviations`）；(3) 圖 1 重新排版：(a)(b) 的數字改為直寫，避免重疊與壓到 y 軸，(c) 的窄格標在長條外、配對總數移到列標籤，底部說明字放大並分兩行；(4) `stac_check.md` 中反向分數的說法改為「退化、沒有檢驗方向」。所有分析重跑一次，所有結果 CSV 與重跑前逐位元相同（sha256），只有 `run_info.json` 多了上述兩項說明，圖的數值不變。

## 如何重跑

在 server 上（CPU，約 1 分鐘）：

```bash
source <mirror>/complementarity/env.sh
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
R=$ACTPROBE_AUDIT_ROOT; O=$COMP_WORK/out/final_1223_v3
A="--data-dir $R/data/safe/pi0fast_libero10 --cfg-dir $R/results/safe_own/train/lstm_encoded_mean --g4-csv $R/results/safe_own/g4_lstm/g4_per_seed.csv"
nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_by_task.py $A --nboot 2000 --out-dir $O/safe
nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_by_task.py $A --nboot 2000 --stac-variant rmean --out-dir $O/safe/stac_rmean
nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_stac_check.py $R/data/safe/pi0fast_libero10 $O/safe/stac_variants.csv
nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_fig.py $O/safe $O/figures/fig1_safe_pairing
```

在本機：`bash complementarity/tools/fetch_v3.sh safe`、`bash complementarity/tools/fetch_v3.sh figures`，再把 `safe/safe_by_task.csv` 複製到 `audit/results/final_1223_v3/safe_by_task.csv`。
