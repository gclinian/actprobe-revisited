# V4 診斷回合的檢查總表（PLAN_1223_V4_DIAG 第 7 節的 `checks.md`）

- **地位：事後（post hoc）、探索性。** 這一回合的所有診斷都是在看過 V4 的結果之後才提出的。這些檢查不改變 V4 的判定：G(Hybrid)、I、Δ7 仍暫不判定；分析 B 的機制仍暫不判定；E2 的讀法不變。
- 寫定時間：2026-12-21 00:18（台北時間）。
- 這份檔是索引：每一項檢查寫結果、證據檔與查核紀錄。數字都照抄自下列檔案，**沒有新的計算**。路徑以本資料夾（`audit/results/final_1223_v4/diagnostics/`）為起點；查核紀錄在 [`docs/experiments/05_audit/`](../../../../docs/experiments/05_audit/)。
- 各軌自己的檢查索引另有兩份：[`permutations/checks.md`](permutations/checks.md)（計畫第 4.6 節）與 [`reap/checks.md`](reap/checks.md)（計畫第 5.1 節）。
- 計畫：[`PLAN_1223_V4_DIAG.md`](../../../../docs/plan/PLAN_1223_V4_DIAG.md)；執行前設定：[`prereg.md`](prereg.md)；一頁摘要：[`summary.md`](summary.md)。

## 1. Visual Swap 的配對分解（計畫第 2 節）

| 檢查 | 結果 | 證據 |
|---|---|---|
| 補充文件附錄的程式原樣執行 | 通過。程式本體與補充文件逐字相同（查核者以 `cmp` 比對）；輸出存檔，查核者在 server A 重跑後 `diff` 相同 | `swap/handoff_output.txt`、`swap/manifest.json`；程式 `complementarity/scripts/v4_diag_swap_handoff.py` |
| 補充文件的數字重現 | 通過。A +22.61、B +11.00、C +9.26、被排除 +43.37、B − A = −11.61 [−18.56, −5.66]、C − B = −1.74 [−4.34, +0.64]、510 對 / 73 場景、327 對 / 56 場景全部重現 | `swap/checks.json`；[`swap.md`](../../../../docs/experiments/12_v4_diagnostics/swap.md) 第 3 節 |
| 獨立程式（不共用程式碼） | 通過。六個點估計到印出的精度（小數第三位）相同；十二個區間端點到小數第三位相同（要求是第二位） | `v4_diag_swap.py`；`swap/checks.json` 的 `handoff_vs_this` |
| 與 V3 正式列的對照 | 通過。A 重現 `B-c25-D`、C 重現 `B-c25-LOWMIS-D` 的點估計；配對數、場景數相同；正式重抽的 A、C 區間重現 V3 的區間（查核者以精確讀法比對：點估計差 0，區間最大差 2.1e−16） | `swap_decomposition.csv`；`swap.md` 第 3 節第 4 點 |
| 逐一剔除任務（只算點估計） | 完成。B − A 在 −13.6 到 −8.4，C − B 在 −3.0 到 −0.6，C − A 在 −16.7 到 −9.1；查核者 9 列 × 7 個量重現 | `swap/loto.csv`；`swap.md` 第 2.1 節 |
| 場景對應與分母 | 通過。510 對的場景編號全部對上 `comp.pairs.cells()`；兩種重抽都沒有分母為 0 的重抽 | `swap/checks.json` |

- 查核紀錄：[`v4d_swap.md`](../../../../docs/experiments/05_audit/v4d_swap.md)，一輪，**通過**（0 個 major、1 個 minor、1 個 nit）。
- 組員的人工核對：**未做**（見第 7 節）。

## 2. E1 的評分聚合（計畫第 3 節）

| 檢查 | 結果 | 證據 |
|---|---|---|
| 以 max 重現 `table_e1.csv` 的 27 列（主列、全部 `V4-E1-PERM-*`、全部 `V4-E1-BERN-*`；value、lo95、hi95） | 通過。最大絕對差 0（門檻 1e−12）；不通過時程式在寫出任何新數字之前停止 | `aggregation/checks.json`；[`aggregation.md`](../../../../docs/experiments/12_v4_diagnostics/aggregation.md) 第 2 節 |
| 由既有模型的逐次分數重算 `comp.v3.oof('M4'/'M7', 25)` 與 E1 的 OOF 分數 | 通過，逐位元相同 | 同上 |
| 選出的設定 | 與 E1 的 `selected.csv` 及 `comp.v3.config` 相同（0 筆不同） | `aggregation/selected.csv` |
| 815 對的兩端都有 25 次有效呼叫 | 通過。777 筆不同的 episode，12 組 OOF 逐次分數在 25 次呼叫都是有限值，三個 seed 的遮罩相同 | `aggregation/checks.json` |
| 8 個 checkpoint 的逐位元重新推論 | 通過。8 個都與存檔的 `percall` 逐位元相同（最大差 0，NaN 位置相同），server B 的 RTX 3090（index 1） | `aggregation/reinfer_check.json` |
| 條件 (a)–(d) 在 max 下 | 與 E1 的 `readings.json` 相同 | `aggregation/conditions.json` |

- 查核紀錄：[`v4d_aggregation.md`](../../../../docs/experiments/05_audit/v4d_aggregation.md)，一輪，**通過**（0 個 major、2 個 minor、2 個 nit）。查核者以自己的程式重算 108 列、逐折值、逐對值、選模（180 個選擇）、變化表與條件表，全部重現。

## 3. 置換標籤的重複（計畫第 4.1–4.6 節）

| 檢查 | 結果 | 證據 |
|---|---|---|
| r = 0 以新的執行程式重訓，與 E1 存檔的 240 個置換標籤模型逐位元比較 | 通過，240 / 240。`percall` 最大差 0.0；`val_loss`、`best_epoch`、`epochs_run`、`history`、`y_fit_sha`、`sched_sha1`、`init_sha1` 等全部相同 | `permutations/r0_check.json`；[`permutations.md`](../../../../docs/experiments/12_v4_diagnostics/permutations.md) 第 3 節 |
| 次數 N 的鎖定 | T = 447.7 秒；50 × T = 22,386 秒 ≤ 8 小時，依計畫第 4.2 節的表 N = 50。2026-12-20 16:07 寫進計畫第 8 節（commit `509775c`），當時 r = 1 為 0/240，沒有任何 r ≥ 1 的模型。k 的規則（只計入 240 個模型的 `written_at` 都早於期限的 replicate）同時寫定 | `permutations/r0_check.json`；計畫第 8 節 16:07 |
| 執行程式的查核（啟動 r ≥ 1 之前） | 通過。標籤、配對池、排程、種子、設定、選模輸入與 E1 一致；隨機抽 24 個 r = 0 模型逐位元相同 | [`v4d_perm_code.md`](../../../../docs/experiments/05_audit/v4d_perm_code.md)（0 個 major、2 個 minor、3 個 nit） |
| 標籤與配對池（評估之前） | 通過。各部分、各任務的失敗數不變；test 標籤全是 NaN；每個 replicate 的標籤都與真實標籤不同，也與同一 (fold, seed) 的其他 replicate 不同；配對池不含 test 場景 | `permutations/label_checks.json`、`permutations/pool_by_true_outcome.csv`；`permutations.md` 第 4 節 |
| 計畫第 4.6 節 (i)：同一 (r, fold, seed) 的 16 個模型 `y_fit_sha` 相同，且等於標籤函式重算的值 | 通過，765 / 765（12,240 個 meta） | `permutations/checks_46.json`（`i_y_fit_sha`） |
| 第 4.6 節 (ii)：不同 r 的標籤不同 | 通過。每個 (fold, seed) 的 51 組標籤都不同；replicate 之間最小 Hamming 距離 726 / 2,400，與真實標籤 752–892；失敗數不變，test 標籤 NaN | `checks_46.json`（`ii_summary`）；`permutations.md` 第 5.10 節 |
| 第 4.6 節 (iii)：配對池與 BCE 遮罩用到的真實 episode 性質 | 描述（不是通過與否的檢查）。`in_E == 1` 與 `n_calls ≥ 25` 在每個 replicate 排除同一批 episode（例如 fold 0 train：真實失敗 35、真實成功 722）；`n_calls < 25` 的全部是真實成功；BCE 只用前 L = min(n_calls, 25) 次呼叫。不據此對 I 下結論 | `checks_46.json`（`iii_real_episode_filters`）、`pool_by_true_outcome.csv`；`permutations.md` 第 4.2 節 |
| 第 4.6 節 (iv)：選模只看置換後的 validation 標籤 | 通過。抽 204 組選擇（816 個模型）重算 validation BCE，與 meta `val_loss` 最大差 5.7e−8；204 組的最小者都是選中的設定（用真實標籤重算時只有 121 組相符） | `checks_46.json`（`iv_selection`） |
| 評估前的檢查（每個 replicate 240 個模型、`keys_sha` 與 `part`、meta 欄位、815 對 / 151 場景、k 的規則） | 通過；k = 50，沒有期限後才完成或未完成的 replicate；估計後 815 對兩端在全部 replicate 都有 25 次有效呼叫 | `permutations/checks.json`；`permutations.md` 第 5.3 節 |
| 單次評估 | `--final` 只跑一次：2026-12-20 23:39:24–23:40:44，server A 的 CPU；評估紀錄只有一組 start / end（`earlier runs 0`）。23:39:07 有一次因工作目錄錯誤而沒有執行程式的啟動失敗，沒有寫入紀錄或輸出（查核者只能確認紀錄與輸出中沒有它的痕跡） | `permutations/eval_log.txt`、`permutations/manifest.json`；`permutations.md` 第 5.2 節 |
| 訓練程式在執行期間沒有改 | 通過（`git log 509775c..HEAD` 對執行程式、driver 與 `complementarity/src` 是空的） | `permutations.md` 第 5.2 節 |
| 獨立重算全部 51 個 replicate | 通過。查核者以自己的程式（選模、OOF、四種聚合、815 對、seed 平均、場景重抽）重算 r = 0..50：值完全相同，區間與標準誤最大差 2.2e−16；r = 0 重現九列 `V4-E1-PERM-*`；494 個摘要統計量、496 個 `VD-PERM` 巨集、51 列的表與圖的值都重現；描述用詞獨立判斷結果相同；12,240 個 meta 的 `init_sha1` 在每個 (組別, fold, seed) 只有一個值 | [`v4d_perm_results.md`](../../../../docs/experiments/05_audit/v4d_perm_results.md) 第 1–8 節 |

- 查核紀錄：`v4d_perm_code.md`（啟動前，**通過**）；`v4d_perm_results.md`（評估與寫作，一輪，**通過**：0 個 major、1 個 minor、3 個 nit）。
- GPU 位置：見第 7 節。

## 4. 未訓練模型的參考值（計畫第 4.7 節）

| 檢查 | 結果 | 證據 |
|---|---|---|
| 初始權重與 E1 的 `init_sha1` | 通過。重建的 30 個未訓練模型（M4、M7 × 5 折 × 3 個 seed）與 E1 的 848 個模型檔比對，848 / 848 相同；`seed_int` 也相同。查核者在 CPU 上重建，848 / 848 也相同 | `init_reference/checks.json`；[`init_reference.md`](../../../../docs/experiments/12_v4_diagnostics/init_reference.md) 第 2 節 |
| 初始權重是否與四格設定有關 | 無關：每個 (組別, fold, seed) 只有一個 `init_sha1` | 同上 |
| 計分前的停止條件 | 核對全部通過之前不計分（不通過就 `sys.exit`） | `v4_diag_init.py`；`v4d_init_reference.md` 第 1 節 |
| 12 列結果的獨立重算 | 通過。用產出者的 GPU 逐次風險，最大差 1.1e−16；用查核者自己的 CPU 逐次風險，差 0 | `init_reference.csv`、`init_reference/estimates_detail.csv` |

- 查核紀錄：[`v4d_init_reference.md`](../../../../docs/experiments/05_audit/v4d_init_reference.md)，兩輪。第一輪**不通過**（2 個 major，都是文件文字）；修正後第二輪**通過**（0 個 major）。

## 5. ReAP（計畫第 5 節）

| 檢查 | 結果 | 證據 |
|---|---|---|
| 5.1 程式事實：正類、置換標籤傳到哪些量、仍來自真實 episode 的量、時間遮罩、匯總 | 與 `external_method.md` 第 8 節一致；附檔案與行號。失敗在每個階段都是正類；置換標籤取代 stage 1、stage 2 的目標、類別權重、calibration 的成員與選模的 bTWA；episode 長度 `n_calls`、已存呼叫數 L 等仍來自真實 episode | [`reap/checks.md`](reap/checks.md)、`reap/facts.json`；[`reap.md`](../../../../docs/experiments/12_v4_diagnostics/reap.md) 第 1 節 |
| 5.1 目標 = 1 的訓練樣本（更正後的寫法） | fold 0、seed 0 置換下：stage 2 有 318 個目標 = 1 的樣本，全部屬於 159 筆在 25 次呼叫內結束、被標為失敗的真成功 episode，每筆的最後一次與倒數第二次呼叫各一個；stage 1 另有 159 個，都是這些 episode 的最後一次呼叫。真失敗都是 50 次呼叫，call 0..24 的目標最高 24 / 49 ≈ 0.49；真實標籤下沒有目標 = 1 的樣本。由此推得的路徑是可能的，沒有經過介入檢驗 | `reap/facts.json`；`reap/checks.md` 第 3 節；`reap.md` 第 1、8 節 |
| 5.2 以 max 重現 | 通過。由逐次分數取最大值，與已存的 9,600 個 episode 分數逐位元相同；配對值與 E2 的 `by_pair.csv.gz`、`perm/by_pair_f0.csv.gz` 相同；`V4-E2-REAP`、`-S0`、`-S1`、`-S2`、`-PERM-F0S0`、`-TRUE-F0S0` 的值與區間和 `table_e2.csv` 最大差 0。逐次分數已存，所以不需要重建畫面快取或重新計分 | `reap/aggregation_checks.json`；`reap.md` 第 3 節 |
| 5.3 的三個啟動條件 | 三項都成立，2026-12-20 16:31 決定啟動 | 計畫第 8 節 16:31；`reap.md` 第 6 節 |
| 5.3 包裝程式與 fold 0 的重做 | 通過。`v4_diag_reap_perm.py` 只把寫入移出 E2 的工作區；以它重做 fold 0 的準備，切分檔、標籤摘要與設定檔都與 E2 的外洩檢查相同（設定檔只差資料夾字串）；`selftest` 通過 | [`reap/launch_plan.md`](reap/launch_plan.md)；`reap.md` 第 4、6 節 |
| 5.3 fold 0 的重現 | 通過。`perm_eval` 算出的 fold 0 兩列與 `V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0` 最大差 0 | `reap/perm_folds_checks.json` |
| 5.3 訓練與評分紀錄 | 四折兩個 stage 都到第 10,000 步，紀錄沒有錯誤；每折評分一次，都以 exit 0 結束；評估 `perm_eval` 只跑一次（19:19） | `reap/perm53/train_timing.jsonl`、`reap/perm53/timing.jsonl`；`reap.md` 第 6 節 |
| 獨立重算 | 通過。查核者以自己的程式重算第 5.2 節 18 列、第 5.3 節 10 列、`perm_folds_profile.csv` 500 列與 60 個 `VD-REAP-53-...` 巨集，全部重現；五折的標籤、切分檔、設定檔與類別權重也自己重算 | [`v4d_reap.md`](../../../../docs/experiments/05_audit/v4d_reap.md) 第 1、2 節與第二輪 |

- 查核紀錄：[`v4d_reap.md`](../../../../docs/experiments/05_audit/v4d_reap.md)，兩輪。第一輪**不通過**（1 個 major、2 個 minor、3 個 nit；數字全部重現，不通過的原因是一句程式事實的文字）；修正後第二輪**通過**（0 個 major、0 個 minor、1 個 nit，這個 nit 在本軌之外，交給報告修訂）。

## 6. 報告與海報

| 檢查 | 結果 | 證據 |
|---|---|---|
| 報告第一輪（commit `d9caa70`）的數字 | **通過**（0 個 major、5 個 minor、3 個 nit）。174974c 的 810 個巨集組合全部仍在；1,142 個 VD 巨集欄位重現 | [`v4d_report_numbers.md`](../../../../docs/experiments/05_audit/v4d_report_numbers.md) |
| 報告第一輪的用詞與規則 | 第一輪**不通過**（1 個 major、6 個 minor、3 個 nit）；修正（`ad4295b`）後第二輪**通過**（0 個 major、0 個 minor、2 個 nit） | [`v4d_report_text.md`](../../../../docs/experiments/05_audit/v4d_report_text.md) |
| 巨集檔 `v4d_numbers.tex` | `v4d_report_numbers.py --check` 通過（2026-12-21 00:18 本機重跑：1,806 個巨集、1,022 個 id；`main.tex` 380 次 VD- 呼叫、277 個 id，海報 6 次、6 個 id，都有定義；`v4d_perm_table.tex` 在第二條程式路徑上相同） | `complementarity/scripts/v4d_report_numbers.py` |
| 報告第二輪（`a77dcd7`）與海報（`cb01c43`）的數字 | **通過**（0 個 major、1 個 minor、3 個 nit；commit `41bc3ee`）。先前所有巨集呼叫都在；190 個 VD-PERM／VD-INIT／VD-REAP-53 值與查核者自己重讀、進位一次的結果相同；重建的 PDF 文字相同，35 頁，正文到第 7 頁 | [`v4d_report_numbers.md`](../../../../docs/experiments/05_audit/v4d_report_numbers.md) 的「第二輪修訂（W2）」節 |
| 報告第二輪與海報的用詞與規則 | **通過**（0 個 major、7 個 minor、5 個 nit；commit `7e92854`） | [`v4d_report_text.md`](../../../../docs/experiments/05_audit/v4d_report_text.md) 的「第二輪修訂（W2）」節 |
| 兩份 W2 查核的修訂（2026-12-21 00:34） | minor 全部處理（兩份查核的「描述用詞沒有用固定英文名稱」是同一件事）；一行可修的 nit 處理了 6 個（Table 37 表註寫出 repository 中的路徑、Table 8 的 I 列加上 (b) 的次數、正文 E1 句末加回指向 K.2 的參照、K.3 Levels 一句限定在 last/mean/last5、`summary.md` 寫明配對分解不是因果分解、本檔、`summary.md`、`STATUS.md` 與索引中「尚未經過獨立查核」改為查核結果）。沒有處理的 nit：`summary.md` 印出超過一頁；Table 38 排在 Table 37 之前與第 32 頁左欄的間距（產出者已說明，沒有切掉內容）。只改文字與表註；`v4d_report_numbers.py` 只改表註文字，`--check` 通過，`v4d_numbers.tex` 沒有改變；報告 35 頁、正文到第 7 頁、0 個 overfull、0 個未定義的參照；海報一頁、0 個 overfull，E1 註腳仍是 9 行 | 計畫第 8 節 2026-12-21 00:35 的紀錄 |

## 7. 發現了問題的檢查

每一份查核的 major，以及怎麼處理：

| 查核 | major | 處理 |
|---|---|---|
| `v4d_init_reference.md` 第一輪 | (1) 同分的數目寫錯：寫「M4 各有 1 對（0.12%）」，實際是 2,445 個 (配對, seed) 值中的 3 個，各分屬 3 對。(2) 裝置理由不成立：說輸入統計量要在同型號 GPU 上算才能逐位元比對，但 CPU 重建也是 848 / 848 | 只改文字（commit `44c82fa`）；第二輪通過。數字不受影響 |
| `v4d_reap.md` 第一輪 | M1：寫「318 個目標 = 1 的樣本全部是最後一次呼叫」，與程式不符（stage 2 是最後一次與倒數第二次呼叫各 159 個，stage 1 另有 159 個最後一次呼叫） | `reap.md`、`reap/checks.md` 與計畫第 8 節的文字更正（commit `46fb7c3`）；第二輪通過。報告的 ReAP 附錄有同樣的寫法，在報告第二輪（`a77dcd7`，App. K.4）更正 |
| `v4d_report_text.md` 第一輪 | 附錄 A.1 對分析 B 寫「沒有任何一列適用」，與 Table 6 矛盾（判讀表第 4 列「機制暫不判定」適用） | 改一句（`ad4295b`）；第二輪通過 |

其他查核（`v4d_swap.md`、`v4d_aggregation.md`、`v4d_perm_code.md`、`v4d_perm_results.md`、`v4d_report_numbers.md`）沒有 major。其中引起修改的 minor：

- `v4d_perm_code.md` minor 1（期限前開始、期限後完成的 replicate 算不算）：評估前在計畫第 8 節 16:07 寫定 k 的規則。minor 2（GPU 編號沒有程式保護）：啟動時設 `CUDA_DEVICE_ORDER=PCI_BUS_ID`，並以 nvidia-smi 確認 4 個 worker 在 index 1。
- `v4d_perm_results.md` minor 1（第 4.6 節要求的 `checks.md` 沒有寫）：補上 [`permutations/checks.md`](permutations/checks.md)（`33e93a7`）。
- `v4d_report_numbers.md` minor 5（`v4d_numbers.tex` 過期）：以既有程式重新產生（`ad4295b`）。
- `v4d_reap.md` m1（fold 0 的兩個模型也在不同 GPU 型號上評分）、m2（對點估計與平均值用了「高於／低於」）：文字更正（`46fb7c3`）。

沒有處理的 minor（不影響任何數字）：

- `v4d_swap.md` minor 1：`swap.md` 第 3 節第 4 點與 `swap/checks.json` 寫 A、C 與 V3 正式列「差 2.8e−17、1.4e−17」，這些差來自 pandas 的預設浮點讀法；以精確讀法比對，點估計差 0，區間最大差 2.1e−16（文件寫「< 2e−16」）。兩份檔仍是原來的寫法。nit（文件檔頭的路徑寫法）也沒有處理。
- `v4d_aggregation.md` minor 1：`aggregation.csv` 的 `value_pts`、`lo_pts`、`hi_pts` 欄以 17 位有效數字寫出（例如 `70.400000000000006`）。檔案仍是原來的格式；進位後的值正確。

產出者自己在 commit 之前發現的程式錯誤：`v4_diag_reap.py` 的 `facts` 與 `aggregate` 先以未 commit 的版本在暫存資料夾試跑，發現兩處錯誤（last 與 mean 對不足 25 次呼叫的 episode 會中止程式；calibration 檔的重算漏了只有真失敗的場景），修正後才 commit 與正式執行；試跑的輸出沒有使用（`reap.md` 第 6 節）。

## 8. 沒有檢查或仍未解決的事

- **Visual Swap 分解表的組員人工核對。** 補充文件要求另一位組員獨立核對這張表；程式的核對與獨立查核不取代這一步。尚未做。
- **置換 replicate 的 GPU index。** 12,000 個 r ≥ 1 的 meta 都記錄 RTX 3090 與 `cuda_visible_devices = "1"`，但 server B 的兩張卡都是 RTX 3090，型號分不出 index 0 與 1；meta 沒有記錄 `CUDA_DEVICE_ORDER`。index 1 的依據是啟動紀錄（`CUDA_DEVICE_ORDER=PCI_BUS_ID`，啟動後以 nvidia-smi 看到 4 個 worker 在 index 1）。driver 紀錄沒有 nvidia-smi 的紀錄（`permutations.md` 第 5.2 節）。
- 聚合的 8 個 checkpoint 重新推論與未訓練模型的計分都很短，執行中沒有用 nvidia-smi 看到程序。前者的證據是 `CUDA_VISIBLE_DEVICES=1` 與逐位元相同的結果；後者的證據是程式內的 PCI 匯流排比對（`--require-index 1`）。兩者都記在各自的文件與查核紀錄中。
- ReAP fold 1、2 的置換標籤分數在 server D（RTX 4090）上算，同折 seed 0 的真實標籤分數在 RTX 5090 上算；原定在 server A 評分，因 server A 記憶體不足而改（`reap.md` 第 6、7 節）。fold 0 在 E2 時就是這樣。
- ReAP 的那條路徑（目標 = 1 的樣本全部在 25 次呼叫內結束的真成功 episode 的結尾）沒有以介入檢驗（例如把長度一起置換或拿掉結束點的目標再重訓）。
- ReAP 第 5.3 節 `perm_eval` 在 commit 前「只對 fold 0 試跑」的內容無法從檔案驗證；四個新折的分數檔都在 commit 之後才寫出（`v4d_reap.md` 第 3 節）。
- V4 定稿時留給組員的三項人工核對仍未做（[`../summary.md`](../summary.md) 第 6 節）。

## 9. 最終查核（2026-12-21 00:42 補記）

整個診斷回合在 HEAD `b0b2924` 的最終查核 [`v4d_final.md`](../../../../docs/experiments/05_audit/v4d_final.md)：通過，0 個 major、2 個 minor、4 個 nit。兩個 minor 都已處理，只改文字：`prereg.md` 補上「事後、探索性」的地位說明；報告附錄 K.1 寫明另一位組員的人工核對尚未完成。nit 中處理了 K.4 的裝置一句（寫明沒有量的是置換標籤的模型與 fold 1、2 的真實標籤模型）、STATUS 的更新時間、`summary.md` 的篇幅（縮短兩則）；Table 38 排在 Table 37 之前與第 32 頁左欄的間距沒有處理（不影響內容）。查核內容包括：既有結果檔與既有程式自 `174974c` 以來沒有變動、封存的 V4 PDF 與 `174974c` 逐位元相同、報告與海報可由原始檔重建且文字相同、交付項目齊全、各文件的主要數字一致、沒有私人識別資訊。
