# 查核紀錄：V4 診斷 B，置換標籤 replicate 的單次評估與寫作（v4dpermexam）

- 查核時間：2026-12-20 23:58（台北時間）開始寫本紀錄；重算在 23:51–23:57 之間完成。
- 對象：commit `271c945`（單次評估的輸出、`v4_diag_perm_checks46.py`）、`3f42f2f`（`v4_diag_perm_summary.py`、`v4_diag_perm_figure.py`、`v4d_report_numbers.py` 的修改）、`7ee0630`（`checks_46.json`、`summary_macros.csv`、圖、`v4d_perm_table.tex`、`v4d_numbers.tex`、`permutations.md` 第 5.2–5.15 節、計畫第 8 節 23:49 的一行）。計畫：`docs/plan/PLAN_1223_V4_DIAG.md` 第 4.1–4.7 節與第 8 節。
- 地位：被查核的內容是**事後（post hoc）的探索性分析**，在看過 V4 的結果之後才做，只作描述。本查核不改 V4 的判定：G(Hybrid)、I、Δ7 仍是「暫不判定」。
- 我不是產出者。數字都由我自己的程式重算（server A 的 CPU，`CUDA_VISIBLE_DEVICES=""`，暫存在 `$COMP_WORK/audit_tmp/v4dpermexam/`，不 commit）。我的程式只用 `comp.pairs.build_pairs(25)`、`comp.pairs.boot_weights()`、資料集的 key 與切分（`comp.rq3_data.load_dataset`、`make_split`、`fit_labels`）；選模、OOF、四種聚合、每對的計分、seed 平均、重抽的加權平均與百分位區間都是自己寫的，沒有匯入 `comp.v4_diag` 或評估程式。我沒有用 GPU，也沒有再跑評估程式（沒有第二次 `--final`）。

## 1. 每個 replicate 的估計（任務 (a)）

- 對 r = 0..50 的全部 12,240 個模型檔：每個 (arm, 組別, fold, seed) 以 meta 的 `val_loss` 最小者選設定（同值依名稱），用 `part == 2` 的列組成 OOF，四種聚合（max、p_24、25 次平均、p_20..p_24 平均），815 對、容差 1e-6，三個 seed 平均後取配對平均；重抽用 2,000 組 `init` 權重，每組算 Σw·S / Σw·N，取 2.5 / 97.5 百分位，標準誤用 ddof 1。
- 全部 51 個 replicate、四種聚合都算了區間（多於任務要求的「max 全部、其他至少 10 個」）。
- 與 `permutations/by_fold_seed.csv`（1,836 列）比較：值、三個 seed、五折全部**完全相同**（差 0）；區間端點與重抽標準誤最大差 2.2e−16。
- 與 `permutations.csv`（51 列、所有數值欄）比較：值與 seed 欄差 0；區間與標準誤最大差 2.2e−16。條件 (a)–(d) 的 7 個布林欄在 51 列都與我依 `PLAN_1223_V4.md` 第 3.5 節原文（(a) 兩個下界都不高於 0.5；(b)(c)(d) 區間含 0）算的相同。
- r = 0 重現 `audit/results/final_1223_v4/e1/table_e1.csv` 的九列 `V4-E1-PERM-*`：值完全相同，區間最大差 1e−17 級（例如 G(λ = 0) 下界 −0.039084689060549314 對 −0.03908468906054931）。
- 815 對兩端在全部 replicate、四個條件、三個 seed 的 25 次呼叫都是有限值；每對兩端在同一個 test fold。
- 選模：我的選擇與 `selected.csv` 的 3,060 列（設定、最佳 epoch、執行的 epoch、`val_bce`）全部相同。

## 2. 跨 replicate 的摘要與描述用詞（任務 (b)）

以 r = 1..50 重算，`statistics` 的中位數、平均、樣本標準差（ddof 1）。`summary_macros.csv` 中 494 個有聚合的統計量，與我的值差都 ≤ 1e−9（實際上是 0 或浮點末位）；`summary_table.csv` 的 252 個重疊值也一致。`permutations.md` 第 5.5、5.6、5.7 節的表格我逐格以「未進位值進位一次」比對：5.5 節 51 列（含條件欄）、5.6 節 51 列、5.7 節 36 列，全部相同；第 5.7 節條件 (a)–(d) 的計數表、第 5.8 節分 seed / 分折的比例與中位數、第 5.12 節的選擇表也都與我的計算相同。

我自己的 I 摘要（points，進位一次）：

| 聚合 | 中位數 | 平均 | 標準差 | 最小 | 最大 | 負值 | 區間在 0 之上 / 之下 | 重抽標準誤中位數 | r = 0 | 比 r = 0 小 |
|---|---|---|---|---|---|---|---|---|---|---|
| max | −2.1 | −2.4 | 3.3（0.03323） | −9.6 | +3.9 | 37 | 0 / 10 | 2.8（0.02764） | −7.0（−0.070143） | 5 |
| last | −1.3 | −1.3 | 3.4 | −10.1 | +5.6 | 32 | 1 / 6 | 2.6 | +1.3 | 38 |
| mean | −2.0 | −2.3 | 3.6 | −10.9 | +4.6 | 35 | 0 / 13 | 2.4 | −1.8 | 26 |
| last5 | −1.3 | −1.6 | 3.6 | −10.3 | +5.5 | 34 | 2 / 11 | 2.5 | +0.8 | 36 |

- max 下比 r = 0 未進位值小的 5 個是 r = 1、15、16、20、41；以進位的 −0.070 比較也是 5 個。
- 條件全部成立的次數：max 17、last 0、mean 0、last5 0（(a) / (b) / (c) / (d) M4 / (d) M7 / (d) 兩者：max 27 / 41 / 40 / 41 / 42 / 33）。
- 分 seed 的 I < 0 比例：max 76 / 72 / 66 %，last 70 / 56 / 54 %，mean 74 / 66 / 64 %，last5 66 / 60 / 58 %。

描述用詞，我依計畫第 4.5 節原文、分母 k = 50 獨立判斷：

| 用詞 | 我的判斷 | 依據 |
|---|---|---|
| 偏移重現 | 不成立 | 37 / 50 = 74% < 80% |
| 原單次結果在尾端 | 不成立 | 5 / 50 = 10%，不少於 5%（「偏移重現」不成立這一半滿足，但比例條件不滿足） |
| 控制不穩 | 成立 | 0.03323 ≥ 0.02764 |
| 聚合方式 | 只列表 | max 74%、last 64%、mean 70%、last5 68%，四種都未達 80%，所以「結果對聚合方式敏感」與「各種聚合都有偏移」都不成立 |

與 `descriptors.json`、`permutations.md` 第 5.9 節、計畫第 8 節 23:49 的寫法一致。k = 50 > 10，所以「N = 10 時不估尾端機率」不適用。

浮點殘差：我列出全部 |v| < 1e−12 且不為 0 的值。會影響負值次數或區間方向的，正是產出者列出的那幾個（last I r = 39、last5 G(λ = 0) r = 19、last5 D4 r = 33、max D7 r = 25 的上界、mean I fold 1 r = 6、mean D7 的中位數）；其他殘差都是正值（last G(λ = 0) r = 7；I 的折值 max r = 33 fold 4、last r = 26 fold 0、last5 r = 3 fold 1），不影響任何次數。剛好是 0 的值（last5 seed 0 的 r = 7、13、23；mean fold 0 的 r = 23）也與文件所寫相同。沒有一個殘差改變描述用詞的結果。

k 的規則：12,000 個 r ≥ 1 的 meta 都有 `written_at`，全部早於 2026-12-21 08:00；最後一個是 23:30:35。檔案修改時間減 `written_at` 在 −0.0007 到 +0.29 秒之間（寫檔本身），沒有任何檔案在寫出後又被修改；沒有一個晚於期限。每個 replicate 的第一個模型都晚於前一個 replicate 的最後一個模型（依序執行）。r = 1..50 都計入，沒有被剔除或多出的 replicate；`checks.json` 的 `k_rule` 也是 k = 50、`not_used` 與 `finished_after_deadline` 都是空的。

## 3. 評估只跑一次（任務 (c)）

- 伺服器上的 `$COMP_WORK/v4/diag/perm_eval_log.txt` 只有兩行：23:39:24 `final-start`（commit `eb96006`、`rerun_reason: -`、`earlier runs 0`）與 23:40:44 `final-end`（`ok; k = 50; 79.3 s`），與 commit 的 `eval_log.txt` 逐位元相同。`manifest.json` 的 `earlier_final_runs` 是 0。23:39:07 那次啟動失敗（Python 找不到程式檔）沒有留下紀錄，我只能確認紀錄與輸出中沒有它的痕跡，無法另外證實。
- 版本：`git diff 35755a8 eb96006` 對評估程式與 `complementarity/src/comp/` 是空的；mirror 上評估程式與 `comp/v4_diag.py` 的 sha256（`5045d5fc…`、`57db5fb7…`）與 repo 中的檔案相同。`git diff 509775c HEAD` 對 `complementarity/src`、`v4_diag_perm_run.py`、`v4_run.py`、`v4_diag_perm_driver.sh` 是空的。
- 檔案時間：伺服器輸出 `permutations.csv` 與 `permutations/` 的評估輸出都在 23:40:43–23:40:44；`checks_46.json` 23:41:33（程式在 23:41:09 的 `271c945` commit，早於執行）；圖 23:45:09（程式在 23:44:51 的 `3f42f2f`）。
- 沒有手改：commit 的 14 個輸出檔（`permutations.csv`、`permutations/` 下 10 個、圖 3 個）與伺服器上的輸出 sha256 全部相同；`docs/report/fig/fig_v4d_perm.pdf` 與 `diagnostics/figures/` 的 PDF 相同。內容方面，第 1 節的獨立重算已逐值重現 `permutations.csv` 與 `by_fold_seed.csv`，所以我沒有在暫存區再跑評估程式。

## 4. 第 4.6 節的檢查（任務 (d)）

- 我自己重寫置換：`fit_labels` 的真實標籤，`default_rng([20261224, r, fold, seed])`（r = 0 用 `[20261220, fold, seed]`），train 再 validation，任務 0..9，`y[idx] = y_true[rng.permutation(idx)]`，再以同樣的定義算 sha1。765 個 (r, fold, seed) 中，每一個的 16 個模型只有一個 `y_fit_sha`，且等於我算的值（765 / 765）；12,000 個 r ≥ 1 的 `label_rng_seed` 都正確。
- 每個 (fold, seed) 的 51 組標籤都不同；任兩個 replicate 的最小 Hamming 距離 726 / 2,400，各 (fold, seed) 的中位數 798–826；與真實標籤的距離 752–892。各部分、各任務的失敗數都不變；test 標籤全是 NaN。這些與 `checks_46.json` 和第 5.10 節相同。
- 配對池與遮罩：我重數了被 `in_E == 1` 與 `n_calls ≥ 25` 排除的 episode（依真實成敗、五折、train / val），第 4.2 節表的 10 列全部相同；真實失敗的 L 最小是 25；真實成功的 L 平均 23.2–23.6，train 中 L < 25 的比例 48.7–53.6%。`pool_by_true_outcome.csv` 的 r = 0 與 r ≥ 1 平均重算後等於第 4.2 節的表。程式行號（`v4_train.py` 第 134、297–312、300、322、361、367–376 行；`rq3_train.py` 第 88 行；`v4_diag_perm_run.py` 第 59、82–86 行；`v4_diag.py` 第 110–111 行）都指向文件所說的內容。
- 選模只用置換後的 validation 標籤：讀過程式（`fit_v4` 以 `y_fit` 算 `eval_loss`，early stopping 與 `val_loss` 都來自它，test 列為 −1、不使用）。另外抽 4 個 (r, fold, seed)（r = 17、42、5、0）共 64 個模型，用存檔的逐次分數在 validation 的前 L 次呼叫重算 BCE：用我重建的置換標籤，與 meta `val_loss` 的最大差 4.7e−8；用真實標籤，差的中位數 0.010。

## 5. 訓練的一致性（任務 (e)）

對全部 12,240 個 meta：

- `init_sha1` 在每個 (組別, fold, seed) 只有一個值（30 組），跨 51 個 replicate、兩個 arm、四格設定都相同；`seed_int` 在每個 (fold, seed) 只有一個值。
- 設定格：每個 arm 的 (lr, wd) 四格各 1,530 個，Hybrid 的 λ = 0.5、λ = 0 arm 是 0.0。`sched_sha1_epochs` 是 100（Hybrid）或 0（λ = 0，沒有排程）。每個 (r, arm, fold, seed) 只有一個 `sched_sha1`；Hybrid 的 15 個 (fold, seed) 在 51 個 replicate 間各有 51 個不同的值（配對池依置換標籤重建，符合設計）。
- early stopping：12,240 個都是 `epochs_run − 1 − best_epoch = 10`（patience 10），沒有跑到 100 個 epoch 的。n_train / n_val / n_test 都是 1,920 / 480 / 600。
- 12,000 個 r ≥ 1 的 meta 都是 RTX 3090、`cuda_visible_devices = "1"`。GPU index 的證據限制（型號分不出 index 0 與 1）文件已如實寫出。
- driver 紀錄：50 行 `complete (rc 0)`、50 行 `return codes [0, 0, 0, 0]`、沒有其他回傳碼、沒有 error / traceback / exception。每個 replicate 的經過時間最小 433、中位數 538、最大 624、平均 527 秒；r = 1..15 中位數 455、r = 16..50 中位數 559；r = 1 開始到 r = 50 完成 26,536 秒；每個 replicate 的訓練時間加總 1,493–2,113 秒（中位數 1,887）。都與第 5.2 節相同。DONE 的內容與第 5.2 節所寫相同。

## 6. 文字（任務 (f)）

- 描述用詞照寫定的條件判斷（第 2 節）；第 5.9 節明寫它們是對控制的描述、不是讀法。
- 我在第 5.2–5.15 節與計畫的 23:49 一行找不到對 G(Hybrid)、I、Δ7 的讀法用詞或效果動詞；「高於 / 低於」只出現在條件 (a) 的原文「不高於 50」。區間方向寫成「區間在 0 之上 / 之下」的次數，是計數，不是讀法。
- 沒有相減校正：第 5.11、5.13 節明寫不計算真實標籤的 I 減去任何置換值，也不寫「校正後的影像增益」；第 5.11 節把真實標籤的 I 只並列。
- 場景重抽區間與跨 replicate 的分布分開寫（第 5.4、5.14 節），並寫明 815 對乘上 replicate 數不是新資料、分布是在固定的測試集上。
- 事後的地位、V4 判定不變，在第 0、5.2、5.9、5.13 節與計畫的一行都寫了。
- 先前內容：第 1–4、5.1 節都還在；第 5 節原本的「尚未執行」以引文保留。第 0 節的一行狀態（「本文件目前只有設定……尚未評估」）被新的狀態取代，這是隨時間更新的狀態句，不是數字或限制。
- 隱私：三個 commit 的全部檔案與 commit 訊息中，沒有主機名稱、NAS 路徑、使用者名稱、e-mail 或 GPU UUID（我用 `hosts.env` 的值逐一搜尋，不印出）。檔案中只有 GPU 型號（RTX 3090）與工具名稱 `nvidia-smi`。

## 7. 既有檔案（任務 (g)）

- `git diff 174974c HEAD -- audit/results ':!audit/results/final_1223_v4/diagnostics' complementarity/results` 是空的。
- 174974c 時已存在的 `complementarity/scripts`、`complementarity/src`、`complementarity/tools`、`audit/scripts` 下的每個檔案，逐一 `git diff 174974c HEAD` 都沒有變化。
- 這三個 commit 修改的既有檔案只有本診斷回合加入的檔案（`v4d_report_numbers.py` 與 `v4d_numbers.tex` 都是 `452cfb0` 加入；`permutations.md`、計畫檔）。`main.tex` 與海報沒有被這三個 commit 改動。工作區中 `diagnostics/reap/checks.md` 的修改屬於別的軌，本軌沒有 commit 它，我也沒有碰。

## 8. 巨集、表與圖（任務 (h)）

- `docs/report/v4d_numbers.tex` 的 496 個 `VD-PERM` 巨集，我依單位自己格式化（差值帶正負號、AUROC 水準與標準差不帶、次數為整數、比例為百分比一位小數），496 / 496 與檔案相同；報告與海報的兩份逐位元相同。
- `docs/report/v4d_perm_table.tex` 的 51 列：每列 10 個數字與 4 個條件欄，都等於我的值進位一次。
- `v4d_report_numbers.py --check`（本機）通過：1,806 個巨集、1,022 個 id、表格在第二條程式路徑上相同。
- 圖：`fig_v4d_perm_values.json` 的四格各 50 個值、中位數與 r = 0 的值，與我的值差都是 0。PNG 中各格最左、最右的點、中位數線與 r = 0 線的位置，以及最高的堆疊（max 7、last 9、mean 7、last5 7）都與這些值相符。

## 9. 發現

### Major

無。

### Minor

1. **計畫第 4.6 節要求把檢查「寫進 `checks.md`」，但 `audit/results/final_1223_v4/diagnostics/checks.md` 不存在。** 檢查本身做了，結果在 `permutations/checks_46.json`、`checks.json` 與 `permutations.md` 第 4、5.10 節；先前的程式查核（`v4d_perm_code.md` 第 5 節第 2 點）也提過要寫進 `checks.md`。第 5.15 節「與計畫的差異」沒有記這一點。建議補一個 `diagnostics/checks.md`（可以只指向上述檔案），或在第 5.15 節記為差異。不影響任何數字或說法。

### Nit

1. `v4d_perm_table.tex` 把很小的值印成 `$-0.0$` / `$+0.0$`（例如 r = 5 的 Δ4 是 −0.04、r = 13 的 I 是 +0.02），r = 39 的 last I 是浮點殘差（實際是 0）也印成 `$-0.0$`；`VD-PERM-MEAN-D7-MED` 同樣是殘差印成 `$-0.0$`。`permutations.md` 用 `0.0*` 與兩位小數區分這些情形，表的註解沒有說明。報告使用這張表或巨集時，建議在表註說明，或與 `permutations.md` 的寫法一致。
2. 第 0 節寫「第 5.2 節起寫於 2026-12-20 23:46」，第 5.2 節開頭是「寫定時間：2026-12-20 23:47」。
3. 評估紀錄寫在 `$COMP_WORK/v4/diag/perm_eval_log.txt`，不在規定的暫存或輸出資料夾。這是 `35755a8` 時就寫定的路徑，文件已註明，產出者也已列為未解事項。

## 10. 判定

**通過**：0 個 major、1 個 minor、3 個 nit。全部數字（51 個 replicate × 四種聚合 × 九個量的值、區間、標準誤、seed、折；摘要；條件計數；巨集；表；圖）都由我自己的程式重現；評估只跑了一次；k = 50 符合規則；第 4.6 節的檢查獨立重做通過；既有檔案沒有被改動。描述用詞的結果：「偏移重現」不成立、「原單次結果在尾端」不成立、「控制不穩」成立、聚合方式為「只列表」。V4 的判定不變：G(Hybrid)、I、Δ7 仍暫不判定。
