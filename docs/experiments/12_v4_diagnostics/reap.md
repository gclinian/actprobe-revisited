# V4 診斷 R：ReAP 的必要驗證（PLAN_1223_V4_DIAG 第 5 節）

## 0. 狀態

- **事後（post hoc）、探索性、只作描述。** 這些檢查是在看過 V4 的結果（包括 E2 外洩檢查 `V4-E2-PERM-F0S0` = 30.0 [16.5, 43.4]）之後才做的。它們不改變 E2 的任何數字或讀法，也不改變 V4 的判定：G(Hybrid)、I、Δ7 維持暫不判定。
- 計畫：[`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 5.1、5.2 節，以及第 5.3 節的準備；第 5.3 節的訓練在 2026-12-20 16:20 啟動（見第 4 節與第 6 節），尚無任何數字。（2026-12-20 19:20 更新：四折的訓練都已完成，最後一折在 19:00:33 完成；19:09–19:19 在 server D 逐折評分；19:19 評估（`perm_eval`）只跑一次。結果見第 7 節。）
- **ReAP 沒有同架構的無影像對照**，所以這裡的任何結果都不能拆出影像（Vision）的貢獻。
- 寫定時間：2026-12-20 15:57（台北時間）。
- 程式（新檔，既有程式都沒有改）：`complementarity/scripts/v4_diag_reap.py`（commit `c37155e`；`4adb2b9` 只改了 CSV 的數字格式）與 `v4_diag_reap_perm.py`（`c37155e`）。結果檔由 `4adb2b9` 的 mirror 在 server 上只用 CPU 產生。
- 結果檔：[`audit/results/final_1223_v4/diagnostics/reap/`](../../../audit/results/final_1223_v4/diagnostics/reap/)。

## 1. 檢查了什麼（第 5.1 節，[`checks.md`](../../../audit/results/final_1223_v4/diagnostics/reap/checks.md)）

逐項讀轉接程式與 server 上的官方程式（ReAP commit `8cabd01`），附檔案與行號，並在 fold 0、seed 0 的切分檔上做算術（`facts.json`，不訓練、不推論）：

1. **正類**：每個階段都以失敗為正類（訓練目標、BCE 權重、分數、選模的 bTWA、配對值）。與 `external_method.md` 第 8 節一致。方向錯誤不會只影響置換的模型；同一組 170 對上真實標籤的模型是 70.6。
2. **置換標籤傳到哪些量**：stage 1 與 stage 2 的目標、類別權重（stage 2 沿用 stage 1 的權重）、calibration 的成員、選模的 bTWA 與 validation 損失。重算的類別權重與 server 上兩個 run 存的 `class_lambdas.json` 完全相同（真實 1.4722／3.1178，置換 1.4561／3.1927）。置換後的 calibration 有 153 筆，其中 48 筆是真失敗；selection half 的 240 筆中有 80 筆標籤改變。
3. **仍來自真實 episode 的量**：episode 長度 `n_calls`（progress 目標的分母）、已存的呼叫數 L（每筆 episode 的樣本數）、stage 2 的樣本取捨、結束點的目標、選模 bTWA 的時間軸與 calibration 的長度。其中一點值得記下：置換之後，**stage 2 目標等於 1 的訓練樣本有 318 個，全部屬於在 25 次呼叫內結束、被標為失敗的 159 筆真成功 episode：每筆的最後一次呼叫（k = n_calls − 1）與倒數第二次呼叫（k = n_calls − 2，目標取自結束點 kf = n_calls − 1，輸入畫面不是最後一個畫面）各一個；stage 1 另有 159 個目標等於 1 的樣本，都是這些 episode 的最後一次呼叫**；真失敗都跑到 50 次呼叫，在 call 0..24 的目標最高 24 / 49 ≈ 0.49。真實標籤下沒有目標等於 1 的樣本。（2026-12-20 19:30 更正：原文寫「318 個全部是最後一次呼叫」，與程式不符；見第 8 節。）
4. **時間遮罩**：資料準備、訓練、評分都只用 call 0..L − 1（L = min(n_calls, 25)），每次呼叫一個樣本；815 對的兩端都正好有 25 次已存的呼叫。
5. **匯總**：episode 分數 = stage-2 sigmoid 在 call 0..24 的最大值，只在評估端使用；ReAP 的訓練是逐次呼叫的 BCE，沒有用到 max。

## 2. 發現

- **沒有發現與 `external_method.md` 第 8 節不一致的實作。** 正類方向、標籤的傳遞、時間遮罩與匯總都與寫定的定義相同。
- 第 3 項指出一條**可能**讓置換標籤的模型系統性偏離 50 的路徑：置換後目標最高（= 1）的樣本全部是在 25 次呼叫內結束的真成功 episode 的結尾樣本（stage 1 是最後一次呼叫；stage 2 是最後一次與倒數第二次呼叫）。若模型學到「像是 episode 結尾的樣本 → 高風險」，成功端的分數會較大。這是由程式推得的機制，**沒有檢驗**，也不是對 30.0 的解釋；E2 第 10 節依寫定的統計量描述「長度」這條路徑時，P1、P2a 都不成立。下面的逐次分數描述與這條路徑的方向一致，但描述不是檢驗。
- 逐次分數的描述（`percall_profile.csv`，fold 0 的 170 對）：置換標籤的模型在成功端的平均逐次分數從 call 13 起每一次都比失敗端的大（call 24：0.352 對 0.294）；真實標籤的模型在 call 24 是 0.167 對 0.322。這些是沒有區間的平均值的數值比較，不是判讀。

## 3. Max、Last 與 Mean（第 5.2 節，[`aggregation.csv`](../../../audit/results/final_1223_v4/diagnostics/reap/aggregation.csv)）

逐次分數有存下來：E2 的評分程式把每個 fold × seed 的逐次分數存在 server 的 `$COMP_WORK/v4/e2/scores/*.npz`（15 個真實標籤模型、1 個置換標籤模型）。所以**不需要重建畫面快取或重新計分，也沒有用 GPU**；第 5.2 節「量測重新計分的成本」不適用。

先用 max 重現（`aggregation_checks.json`）：

- 由逐次分數取最大值，與已存的 9,600 個 episode 分數（`score_c25`）**逐位元相同**（最大差 0）。這是同一份存檔的重算，不是在 GPU 上重新計分。
- 配對值與 `by_pair.csv.gz`、`perm/by_pair_f0.csv.gz` 完全相同；六列的值與區間上下界和 `table_e2.csv` 的最大差是 0。

再以同一組配對、同一個配對規則（容差 1e-6）、同一組重抽（`comp.pairs`，seed 20261118，各任務內以場景重抽 2,000 次）算 last（call 24）與 mean（call 0..24 的平均）。points = AUROC × 100，方括號是 95% percentile 區間。**只作描述，不加讀法。**

| 量（對應的 V4 列） | 配對 | max（原指標） | last | mean |
|---|---|---|---|---|
| ReAP，seed 0、1、2 平均（`V4-E2-REAP`） | 815 | 71.1 [66.8, 75.1] | 75.5 [71.4, 79.1] | 73.2 [68.8, 77.2] |
| ReAP，seed 0（`V4-E2-REAP-S0`） | 815 | 70.9 [65.4, 75.9] | 76.3 [71.5, 80.8] | 71.2 [65.9, 75.9] |
| ReAP，seed 1（`V4-E2-REAP-S1`） | 815 | 72.0 [67.2, 76.7] | 73.7 [68.4, 78.6] | 75.2 [70.3, 79.5] |
| ReAP，seed 2（`V4-E2-REAP-S2`） | 815 | 70.4 [65.0, 75.4] | 76.3 [71.7, 80.8] | 73.3 [68.0, 78.1] |
| 置換標籤，fold 0、seed 0（`V4-E2-PERM-F0S0`） | 170 | 30.0 [16.5, 43.4] | 34.1 [22.9, 45.5] | 26.5 [13.9, 40.4] |
| 真實標籤，fold 0、seed 0，同 170 對（`V4-E2-TRUE-F0S0`） | 170 | 70.6 [55.6, 83.3] | 74.1 [60.4, 85.3] | 78.2 [65.5, 89.3] |

- 815 對是 151 個場景、10 個任務；170 對是 30 個場景、7 個任務。
- 三種聚合方式下，置換標籤模型的區間都不含 50。這只是描述：只有一折、一個 seed、一次置換，區間只反映場景的重抽，不含置換與訓練的變異。
- 這張表不取代 E2 的任何數字。E2 的分數仍是 max；不從三種聚合中挑選任何一種。

## 4. 第 5.3 節的準備（2026-12-20 16:20 已啟動訓練，[`launch_plan.md`](../../../audit/results/final_1223_v4/diagnostics/reap/launch_plan.md)）

- 做法與 fold 0 完全相同（`v4_reap_perm.py` 的置換方式、`default_rng([20261220, fold, 0])`、官方程式與設定、seed 0、評分），只換折；`v4_diag_reap_perm.py` 只把所有寫入移出 E2 的工作區（E2 的工作區這次只能讀）。
- 已在 CPU 上確認：用這支包裝程式重做 fold 0 的準備，切分檔、標籤摘要與設定檔都與 E2 的外洩檢查逐位元相同（設定檔只差資料夾字串）。
- 需要重建 21.5 GB 的畫面快取（E2 實測 448 s，CPU）。預計 server A（RTX 5090）做 fold 2、4，server D（RTX 4090）做 fold 1、3，從啟動到四折訓練完成約 2 小時 55 分；GPU 記憶體尖峰約 4.6 GB。要在 12/21 08:00 前完成，最晚 12/21 04:45 啟動。
- 是否啟動由主流程依第 5.3 節的三個條件決定。
- 決定與啟動的經過記在第 6 節（2026-12-20 16:31 那一行）與計畫第 8 節。
- 2026-12-20 19:20 更新：訓練、評分與評估都已完成，結果在第 7 節。

## 5. 限制

- 全部是事後、探索性的描述，看過結果之後才做；不進入任何讀法。
- 第 5.1 節只有 fold 0、seed 0 的算術；第 3 項的機制沒有經過重訓檢驗。
- 第 5.2 節的置換標籤只有一個模型（170 對）。
- 不能拿置換標籤的數字去校正真實標籤的數字。ReAP 沒有無影像的對照，不能拆出影像的貢獻。

## 6. 執行紀錄（台北時間）

- 程式測試：`v4_diag_reap.py` 的 `facts` 與 `aggregate` 先以**未 commit** 的版本在 server 的暫存資料夾試跑（輸出留在暫存資料夾，沒有使用）。試跑發現兩處程式錯誤並修正後才 commit：last 與 mean 對不足 25 次呼叫的 episode（不在 815 對中）原本會中止程式；calibration 檔的重算原本只用「有真成功的場景」，漏了只有真失敗的 calibration 場景。試跑印出的 points 與正式結果一致（只比對了印出的 points）。
- 15:53 由 commit `c37155e` 的 mirror 執行 `facts`、`aggregate`（CPU），接著 `v4_diag_reap_perm.py setup`、`check`（CPU，全部相同）。
- 15:55 由 commit `4adb2b9`（只改 CSV 格式）重跑 `facts`、`aggregate`，取回結果。
- 16:31　第 5.3 節的決定：**啟動**（事後、探索性、只作描述）。條件 (1)：S 與 A 已通過查核（主流程提供）。條件 (2)：16:11 在 server B 上看到 tmux session `v4d_perm` 在執行，r = 1 約 163 秒寫出 75/240 個模型，推算 50 個 replicate 約在 12/20 23:30 前後完成，早於 12/21 06:00。條件 (3)：`launch_plan.md` 估計約 2 小時 55 分，16:11 的 `gpu_status.sh 8000` 顯示 server A index 0 與 server D index 0 閒置，遠早於 12/21 08:00。準備：16:11–16:19 在 server A 以 CPU 執行 `setup`、`check`（fold 0 的切分檔、標籤摘要、設定檔全部與 E2 外洩檢查相同）、`frames`（畫面快取重建，436 秒）、`selftest`（通過）。16:20 再跑 `gpu_status.sh 8000` 後啟動訓練（mirror 的 commit `0507fe7`；包裝程式與 `v4_reap_*.py` 自 `c37155e` 起沒有變）：server A index 0（tmux `v4d_reap_A`）依序做 fold 2、4；server D index 0（tmux `v4d_reap_D`）依序做 fold 1、3。nvidia-smi 確認行程在 index 0。每折完成時寫 `$COMP_WORK/v4/diag/reap/DONE_<fold>`；紀錄在 `$COMP_WORK/v4/diag/reap/logs/train_server{A,D}.log`。實測速度比 E2 慢（16:26–16:31：server A 約 3.2 step/s，server D 約 2.7 step/s），推算每折約 6,300 秒（A）與 7,500 秒（D），預計 fold 2 約 18:05、fold 1 約 18:25、fold 4 約 19:50、fold 3 約 20:30 完成訓練。這些時間是推算，不是量測。評分在四折都完成後一次做；目前沒有任何 test 數字。
- 19:06　確認四折的訓練都已完成（只讀檔案，沒有看任何 test 數字）：四個完成標記 `DONE_1`..`DONE_4` 都在；兩份訓練紀錄（server A、server D）沒有 error 或 traceback，每折的 detector 與 predictor 都跑到 `step=10000/10000` 並有最後的 validation；每折都有 `detector/{best,final}.pt` 與 `predictor/{best,final}.pt`；`train_timing.jsonl` 有四列，沒有 `*_failed`。實測訓練時間（兩個 stage 合計，`train_timing.jsonl`）：fold 1 4,833 s（server D，16:20:12–17:40:46）、fold 2 3,458 s（server A，16:20:12–17:17:50）、fold 3 4,786 s（server D，17:40:47–19:00:33）、fold 4 3,686 s（server A，17:17:51–18:19:18）。fold 0 的置換 run（E2，server D）是 4,778 s；stage 2 都比 stage 1 短很多（415–684 s 對 3,002–4,337 s），fold 0 也是如此（495 s 對 4,283 s）。16:31 那一行的完成時間是推算；實際比推算早（例如 fold 3 推算約 20:30，實際 19:00）。
- 19:07　`perm_eval` 先改程式再執行：加上每折的逐次分數描述（`perm_folds_profile.csv`，定義同 `percall_profile.csv`）與 fold 0 的重現檢查。改好的程式先在暫存資料夾只對 fold 0 試跑（fold 0 的數字早已公開；沒有讀 fold 1–4 的任何分數），再 commit（`3209419`），之後才評分與評估。
- 19:07–19:19　評分，每折一次，每次之前在本機跑 `gpu_status.sh 8000`。19:07、19:09、19:13、19:15、19:17 五次都顯示 server A index 0 的記憶體不足（已用約 27–28 GB／32.6 GB，使用率 100%，是別人的工作），server D index 0 閒置。所以**四折都在 server D index 0（RTX 4090）評分**：fold 3（19:09:53 啟動，92.9 s）、fold 4（19:13:14，82.7 s）、fold 1（19:15:38，81.9 s）、fold 2（19:17:51，82.2 s）。tmux `v4d_reapscore_f<fold>`，`CUDA_DEVICE_ORDER=PCI_BUS_ID`、`CUDA_VISIBLE_DEVICES=0`；每次 nvidia-smi 都確認行程在 index 0（約 4.4 GB）；四次都以 exit 0 結束。**與 `launch_plan.md` 第 4 節不同之處**：fold 1、2 原定在 server A（RTX 5090）評分，與該折 seed 0 的真實標籤模型在 E2 的評分 GPU 型號相同；這次改在 RTX 4090 上評分，所以 fold 1、2 的置換標籤分數與同折真實標籤分數不是在同一種 GPU 上算的。fold 3、4 照原定（server D）。
- 19:19　評估只跑一次：server D，CPU，mirror 的 commit `3209419`（mirror 上 `v4_diag_reap.py` 與 `v4_diag_reap_perm.py` 的 sha256 與 commit 中的檔案相同），19:19:50–19:19:53。fold 0 的兩列與 `table_e2.csv` 的 `V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0` 完全相同（值與區間上下界的最大差 0），也與 `aggregation.csv` 的 `VD-REAP-MAX-PERM-F0S0`、`VD-REAP-MAX-TRUE-F0S0` 相同；fold 0 的逐次平均與 `percall_profile.csv` 的最大差 5.0e-7（舊檔只存 6 位有效數字）。之後以 `fetch_v4.sh diagnostics` 取回，兩個 `.jsonl` 另外複製；取回的檔案都檢查過，沒有主機名稱、路徑或使用者名稱。
- 19:21　以 `v4d_report_numbers.py` 重新產生 `docs/report/v4d_numbers.tex` 與 `docs/poster/v4d_numbers.tex`（新增 `VD-REAP-53-...` 的 60 個巨集；`--check` 通過）。`perm_folds.csv` 沒有 `quantity` 欄，這支程式原本讀不了；最小的修改是在 `SOURCES` 中給這張表一段說明文字，沒有該欄時改用它（只影響巨集後面的註解，不影響數字）。`main.tex` 與海報沒有改。
- 置換標籤的模型檔與畫面快取都還在，沒有刪除（交件後由主流程決定）。

## 7. 第 5.3 節的結果：seed 0 五折的置換標籤（[`perm_folds.csv`](../../../audit/results/final_1223_v4/diagnostics/reap/perm_folds.csv)）

**事後（post hoc）、探索性、只作描述。** 這些數字是在看過 V4 的結果之後才算的，沒有通過規則，不進入任何讀法，不改變 E2 的任何數字，也不改變 V4 的判定。每一折的置換標籤模型只與同折、seed 0 的真實標籤模型並列；不跨折合併成新的估計量，不拿置換標籤的值去減真實標籤的值，也不用來校正任何 V4 的數字。ReAP 沒有同架構的無影像對照，這裡的任何數字都不能拆出影像的貢獻。

同場景 AUROC（max 聚合，即 E2 的分數；points = AUROC × 100，由未進位的值進位一次），方括號是 95% percentile 區間（`comp.pairs`，seed 20261118，各任務內以場景重抽 2,000 次）。每一折用 815 對中場景在該 test fold 的配對。fold 0 是 E2 既有的外洩檢查；fold 1–4 是這次的訓練。

| fold | 配對 | 場景 | 任務 | 置換標籤，seed 0 | 真實標籤，seed 0（同一組配對） |
|---|---|---|---|---|---|
| 0 | 170 | 30 | 7 | 30.0 [16.5, 43.4] | 70.6 [55.6, 83.3] |
| 1 | 96 | 18 | 6 | 43.8 [29.6, 57.1] | 78.1 [63.1, 91.0] |
| 2 | 143 | 28 | 9 | 39.9 [28.1, 51.9] | 67.1 [55.0, 78.5] |
| 3 | 196 | 37 | 10 | 39.3 [27.9, 50.5] | 74.5 [64.8, 83.3] |
| 4 | 210 | 38 | 8 | 36.2 [26.4, 46.1] | 67.1 [56.1, 78.5] |

id：`VD-REAP-53-PERM-F{f}S0`、`VD-REAP-53-TRUE-F{f}S0`（f = 0..4）。五折的配對合計 815。

描述（只描述區間與點估計，不加讀法）：

- 置換標籤的區間：fold 0（上界 43.4）與 fold 4（上界 46.1）的區間整個在 50 以下；fold 1（上界 57.1）、fold 2（上界 51.9）、fold 3（上界 50.5）的區間包含 50。
- 五折的置換標籤點估計都小於 50（點估計的數值比較，不是判讀；fold 1、2、3 的區間包含 50）；點估計的範圍是 30.0 到 43.8。這個計數與範圍只是逐折數字的摘要，不是跨折合併的估計量，也不是區間。
- 每一折的區間只反映該折場景的重抽；每一折只有一個 seed、一次置換，不含置換與訓練的變異。評分的 GPU 型號：fold 0、1、2 的置換標籤分數是在 RTX 4090 上算的，同折、seed 0 的真實標籤分數是在 RTX 5090 上算的（fold 0 是 E2 本來的情形，見 `audit/results/final_1223_v4/e2/perm/timing.jsonl` 與 `e2/scores/timing.jsonl`；fold 1、2 是這次的偏離，見第 6 節）；fold 3、4 兩者都是 RTX 4090。

逐次分數的描述（[`perm_folds_profile.csv`](../../../audit/results/final_1223_v4/diagnostics/reap/perm_folds_profile.csv)，每折配對兩端的 episode，stage-2 sigmoid 在每一次呼叫的平均；定義同第 2 節的 `percall_profile.csv`）。置換標籤的模型在 call 24（前 25 次呼叫的最後一次）：

| fold | 成功端／失敗端 episode | 成功端平均 | 失敗端平均 | 成功端平均較大的呼叫 |
|---|---|---|---|---|
| 0 | 77 / 87 | 0.352 | 0.294 | call 11、13–24 |
| 1 | 50 / 43 | 0.360 | 0.298 | call 0、13、15、16、18–20、22–24 |
| 2 | 61 / 78 | 0.331 | 0.361 | call 21–23 |
| 3 | 89 / 96 | 0.333 | 0.236 | call 3–12、18–24 |
| 4 | 92 / 104 | 0.262 | 0.236 | call 5、15–18、23、24 |

- 這些平均值沒有區間；下面的「較大／較小」只是數值比較，不是判讀。
- 在 call 24，fold 0、1、3、4 的成功端平均較大，fold 2 的成功端平均較小。fold 0 那種「從 call 13 起每一次都較大」的樣子，在其他四折沒有以同樣的形式出現：最後一段連續較大的起點是 fold 1 的 call 22、fold 3 的 call 18、fold 4 的 call 23；fold 2 在 call 24 較小。
- 同折、seed 0 的真實標籤模型在 call 24 五折都是成功端平均較小（0.167／0.322、0.188／0.281、0.170／0.321、0.126／0.267、0.116／0.291）。

與第 2 節那條路徑的關係：那條路徑（progress 目標用真實的 episode 長度，所以置換後 stage 2 所有等於 1.0 的目標都屬於在 25 次呼叫內結束的真成功 episode）是**由程式推得、沒有經過介入檢驗**的機制。五折的置換標籤點估計都小於 50，在方向上與這條路徑一致；逐次平均在 fold 0、1、3、4 的 call 24 與它一致，在 fold 2 的 call 24 不一致。跨折一致並不檢驗這條路徑：這五個模型沒有改變 progress 目標或 episode 長度，任何其他使成功端分數較大的原因也會得到同樣的描述。這不是對 30.0 或其他折數字的解釋。

## 8. 依查核意見的更正（2026-12-20 19:30，台北時間）

查核紀錄：[`v4d_reap.md`](../05_audit/v4d_reap.md)（commit `daed307`）。這一輪仍是事後（post hoc）、探索性的工作；所有更正都只改文字，沒有重跑任何計算，沒有任何數字、表格或巨集改變，V4 的判定不變。

- **M1（已更正）。** 第 1 節第 3 項、第 2 節與 `checks.md` 第 3 節原寫「目標等於 1 的 318 個樣本全部是最後一次呼叫／任務完成時的畫面」。我依程式自己核對：`v4_reap_common.CallDataset` 在 predictor 訓練時對每筆 episode 取 k = 0..L − 1，只跳過 `k + 1 ≥ L` 且 `k ≠ n_calls − 1` 的呼叫，未來時點 `kf = min(k + 1, n_calls − 1)`。對在 25 次呼叫內結束的 episode（L = n_calls，`facts.json` 的 `dataset_L_eq_min_n_calls_25` 為 true），k = n_calls − 1 與 k = n_calls − 2 的 kf 都是 n_calls − 1，目標都是 1.0；k ≤ n_calls − 3 的目標小於 1。所以每筆這種 episode 正好給 stage 2 兩個目標 = 1 的樣本。`facts.json` 中標為失敗、25 次內結束的真成功是 159 筆，stage 2 目標 = 1 的樣本是 318 = 2 × 159，與查核者自己的重數（159 個最後一次呼叫、159 個倒數第二次呼叫）相同；stage 1 的目標 progress(k) 只在 k = n_calls − 1 等於 1，共 159 個。原文的錯在文字，不在 `facts.json` 的數字，所以沒有重跑 `facts`。第 1、2 節與 `checks.md` 已改成「stage 1 是最後一次呼叫，stage 2 是最後一次與倒數第二次呼叫」，並把「任務完成時的畫面」改成「episode 結尾的樣本」。這條路徑仍是由程式推得、沒有檢驗的機制。
- **m1（已更正）。** 依 `audit/results/final_1223_v4/e2/perm/timing.jsonl`（fold 0 置換標籤，RTX 4090）與 `e2/scores/timing.jsonl`（fold 0、seed 0 真實標籤的 test 評分，RTX 5090），fold 0 也是兩個模型在不同 GPU 型號上評分。第 7 節已補上 fold 0；fold 3、4 兩者都是 RTX 4090。
- **m2（已更正）。** 第 2、7 節與 `checks.md` 對沒有區間的平均值與點估計原用「高於／低於」；已改成「較大／較小」「小於 50」，並寫明是數值比較、不是判讀。
- **n1（照辦）。** 第 7 節的「5 折」與「30.0 到 43.8」已寫明只是逐折數字的摘要，不是合併的估計量，也不是區間。
- **n2、n3：** 沒有改檔。n2 是對官方 clone 的讀取方式的提醒（之後用 `git --no-optional-locks`）；n3 查核者已讀過該修改並確認 `--check` 通過。
- 這次沒有改到的地方：`docs/report/main.tex` 的 ReAP 附錄段落（"every training sample with target 1 under permuted labels is the last call of a true success ..."）有同樣的錯，屬報告修訂（W），不在本軌可以改的檔案內，已回報給主流程。
