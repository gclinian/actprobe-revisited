# 查核紀錄：V4 診斷 R（ReAP 的必要驗證，第 5.1、5.2、5.3 節）

- 查核者：v4dreapexam（獨立查核，未參與產出）
- 對象：計畫 [`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 5.1、5.2、5.3 節與第 8 節中關於第 5.3 節的紀錄；[`reap.md`](../12_v4_diagnostics/reap.md)；`audit/results/final_1223_v4/diagnostics/reap/`（`checks.md`、`facts.json`、`aggregation.csv`、`aggregation_checks.json`、`percall_profile.csv`、`launch_plan.md`、`perm_folds.csv`、`perm_folds_checks.json`、`perm_folds_profile.csv`、`perm53/`）；程式 `complementarity/scripts/v4_diag_reap.py`、`v4_diag_reap_perm.py`；`docs/report/v4d_numbers.tex` 與 `docs/poster/v4d_numbers.tex` 的 `VD-REAP-53-...` 巨集。對應 commit：`c37155e`、`4adb2b9`（第 5.1、5.2 節）、`3209419`、`29c27b0`（第 5.3 節）。
- 性質：被查核的內容全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出；第 5.3 節的置換標籤結果只作描述。本查核不改變 V4 的任何判定；G(Hybrid)、I、Δ7 仍暫不判定。ReAP 沒有同架構的無影像對照，本查核也不拆算影像的貢獻。
- 寫定時間：2026-12-20 19:27（台北時間）
- **結論：不通過（1 個 major，2 個 minor，3 個 nit）。** 所有數字（第 5.2 節 18 列、第 5.3 節 10 列、60 個巨集）都由我自己的程式重算並完全相同；不通過的原因是第 5.1 節的一句程式事實描述有誤（見第 3 節 M1），只需改文字，不影響任何數字或判定。

## 1. 查了什麼、怎麼查

全部數值計算在 server D 以 CPU 執行（`nice -n 10 $COMP_PY -B`，暫存資料夾 `$COMP_WORK/audit_tmp/v4dreapexam/`），沒有使用 GPU，沒有使用 server B，沒有讀取任何 r ≥ 1 的置換 replicate。自己寫的程式（不 commit）沒有 import `v4_diag_reap.py`、`v4_reap_*.py` 或 `comp.v4_diag`；只用 `comp.rq3_data` 讀資料與切分、`comp.pairs.build_pairs(25)` 取配對、`comp.pairs.boot_weights()` 取正式的重抽權重。置換、切分檔、訓練目標、逐次分數的聚合、配對值、加權重抽與百分位都是自己寫的。

1. **第 5.1 節的程式事實。** 逐行讀轉接程式（`v4_reap_common.py`、`v4_reap_perm.py`、`v4_reap_score.py`）與 server 上官方 clone（`8cabd01`）中 `checks.md` 引用的位置：`preprocessing.py` 第 21–22 行、`objective.py` 第 9–10 行、`scoring.py` 第 37 行、`stages.py` 第 42、51、65、76 行、`thresholds.py` 第 46–48、89–95、116、121–123、151–159、245、247 行、`validation.py` 第 17、28、38 行、`trainer.py` 第 95、224–233 行。行號與內容都對得上。
   - 失敗是正類：官方 `result = 1` 為成功，轉接程式 `result = 1 − fail`；`progress_label` 對成功回 0；`balanced_bce` 以 `results == 1` 給成功權重；bTWA 的正類 `result == 0`；配對值以失敗端較高計 1。各階段一致。
   - 置換標籤進入的量：`PermCtx` 換掉整個 `ctx.result`，因此 stage 1 的 `label`、stage 2 的 `future_label`、`result`（BCE 權重的分類）、類別權重（`training_lambdas` 逐呼叫讀 `ctx.result`；stage 2 取 stage-1 checkpoint 的 `lambdas`）、calibration 的成員（`reap_split` 的 `ctx.result == 1`）、selection half 的 bTWA（`score_table` 讀樣本的 `result`）與 validation 損失都用置換標籤。
   - 仍來自真實 episode 的量：progress 目標的分母 `n_calls`、每筆 episode 的樣本數 L、stage 2 的樣本取捨（`k + 1 ≥ L` 且 `k ≠ n_calls − 1` 時跳過）、結束點 `kf = min(k + 1, n_calls − 1)`、bTWA 的時間軸 `len(scores)`（= L）、calibration 的 score horizon（calibration 成功 episode 的 L 的 10% 分位數）。
   - 時間遮罩：樣本只有 call 0..L − 1；評分時斷言呼叫正好是 0..L − 1，再取 `k < 25`。
   - Episode 分數：`score_c25 = max(predictor_score[k < 25])`，即 stage-2 sigmoid 在 call 0..24 的 running max 於 call 24 的值；只在評估端使用。
   - **自己重數**（fold 0、seed 0；切分檔讀 E2 的 `data_perm/fold0/train.json`，置換標籤由自己重寫的任務內置換產生，`default_rng([20261220, 0, 0])`）：見第 2 節。
   - `reap.md` 第 2、7 節都寫明這條路徑是「由程式推得、沒有經過介入檢驗」的機制，不是對 30.0 的解釋。
2. **第 5.2 節。** 由 `$COMP_WORK/v4/e2/scores/` 的 16 個逐次分數檔（15 個真實標籤、1 個置換標籤），自己算 max、last（call 24）、mean（call 0..24），815 對與 fold 0 的 170 對，三個 seed 先逐對平均再對配對平均；與 `aggregation.csv` 的 18 列比到 1e−9，max 另與 `table_e2.csv` 比。
3. **第 5.3 節。**
   - 包裝程式 `v4_diag_reap_perm.py` 全文閱讀：只改 `C.e2_root`、`D._frames_dir`、`P.out_dir`，以及 import 時暫時改 `COMP_WORK`；訓練、評分仍是 `v4_reap_perm.prepare`、`stage`、`score_test` 原樣。
   - 標籤：五折都以自己的置換與 `comp.v4_train.fit_labels_v4(d, sp, "perm", 0)` 比對；各任務 train 與 validation 的失敗數；test 的標籤不變；`perm53/labels_f<f>_s0.json` 的每個欄位（逐任務的 episodes、失敗數、改變數，以及 `reap_train`／`reap_calibration`／`reap_validation` 的 episodes、calls、失敗數）與自己的計算比對；repo 中的檔與 server 上的檔比對。
   - 切分檔：五折的 train、calibration、validation、test 由自己重算（calibration 場景用 `default_rng([20261219, fold])`），與 shadow root 的 `data_perm/fold<f>/` 比對；`normalization.json`、`adapter.json`、`train.json`、`test.json` 與同折真實標籤的 `data/fold<f>/` 逐位元比對；shadow 中重做的 fold 0 與 E2 的 `data_perm/fold0` 逐位元比對；test 列與 test fold 的列是否出現在 train／calibration／validation。
   - 設定檔：四折的 `config/detector.yaml`、`config/predictor_seed0.yaml` 與兩個 stage 的 `training_config.yaml`，把根目錄與折號換成同一字串後，和 E2 fold 0 置換 run 的對應檔做 diff；另與同折 E2 真實標籤 run 的設定檔 diff。
   - 訓練：兩份訓練紀錄、每折 `timing.json`、`validation_history.json`（被選中的步數）、`best.pt`／`final.pt`、完成標記的時間；以自己的置換標籤重算四折的類別權重，和存下的 `class_lambdas.json` 比對（確認訓練確實用了置換標籤）。
   - 評分：四份評分紀錄、`timing.jsonl`、npz 的修改時間；E2 真實標籤 seed 0 在各折的評分 GPU 型號（E2 的 `timing.jsonl`）。
   - 評估：`perm_eval` 與 E2 的外洩檢查（`v4_reap_eval.py` 第 280–313 行）的區間定義是否相同；自己重算 `perm_folds.csv` 的 10 列與 `perm_folds_profile.csv` 的 500 列，再與 `reap.md` 第 7 節兩張表和每一句描述比對。
4. **既有檔案。** `git diff 174974c HEAD -- audit/results ':!audit/results/final_1223_v4/diagnostics' complementarity/results` 沒有任何輸出；`174974c..HEAD` 中修改過、且在 `174974c` 已存在的檔案只有 `docs/report/main.tex`（報告修訂，屬第 6 節 W，不是本軌）。`3209419` 只改本輪新增的 `v4_diag_reap.py`；`29c27b0` 只改本輪新增的 `v4d_report_numbers.py`、`reap.md`、計畫與兩份 `v4d_numbers.tex`，其餘全是新增。`29c27b0` 對 `reap.md` 與計畫只刪了一行，並以同一行加上「19:20 更新」的括號取代，先前的敘述都還在。E2 工作區：`$COMP_WORK/v4/e2`（不含官方 clone）在 2026-12-20 00:00 之後沒有任何新增或修改的檔案；`out/final_1223_v4/e2` 只有 `perm/length_check.json`（12-20 00:10，屬 E2，早於本計畫的 15:43）。shadow root 的 `reap`、`data`、`runs` 都是指向 E2 工作區的 symlink，其餘資料夾是 shadow 自己的。
5. **巨集。** 自己從 `perm_folds.csv` 讀未進位值，乘 100 進位一次，與 `docs/report/v4d_numbers.tex` 的 60 個 `VD-REAP-53-...` 巨集（v、lo、hi、np、ns、nt）比對；執行 `python3 -B complementarity/scripts/v4d_report_numbers.py --check`；比對報告與海報兩份檔案。
6. **隱私。** 以 `hosts.env` 的主機名稱、共用磁碟路徑、使用者名稱、`/home/`、`/mnt/`、e-mail 樣式、GPU UUID 樣式搜尋本軌 26 個 tracked 檔（含 `.csv.gz` 解壓後的內容）與兩則 commit 訊息。

## 2. 結果

| 項目 | 結果 |
|---|---|
| 正類、標籤的傳遞、仍來自真實 episode 的量、時間遮罩、匯總（第 5.1 節） | 與程式一致 |
| fold 0 置換下 stage 2 目標 = 1.0 的樣本 | **318 個**，全部屬於在 25 次呼叫內結束（`n_calls` ≤ 25）的真成功 episode；其中 **159 個是最後一次呼叫**（k = n_calls − 1），**159 個是倒數第二次呼叫**（k = n_calls − 2，未來時點 kf = n_calls − 1）；沒有其他位置。159 = 標為失敗、在 25 次內結束的真成功 episode 數 |
| fold 0 置換下 stage 1 目標 = 1.0 的樣本 | 159 個，全部是上述 episode 的最後一次呼叫 |
| 真失敗的最高目標 | 真失敗都是 50 次呼叫；stage 1 與 stage 2 的最高目標都是 24 / 49 = 0.4898 |
| 真實標籤下目標 = 1.0 的樣本 | 0 |
| 第 5.2 節 `aggregation.csv` 18 列（max、last、mean × 6） | value、lo95、hi95 的最大差 0；points、配對／場景／任務數全部相同 |
| max 與 `table_e2.csv`（6 列） | 最大差 0 |
| 五折的置換標籤（第 5.3 節） | 自己的置換與 `fit_labels_v4` 完全相同；各任務 train、validation 的失敗數不變；test 標籤不變；`labels_f<f>_s0.json` 的所有欄位與自己的計算相同，repo 與 server 的檔相同；說明文字寫的是 `default_rng([20261220, fold, seed])` |
| 切分檔 | 五折的四個檔都與自己的重算相同（calibration 153／161／173／152／151 筆，validation 都是 240 筆）；`normalization.json`、`adapter.json`、`train.json`、`test.json` 與同折真實標籤的檔逐位元相同；shadow 中的 fold 0 與 E2 逐位元相同（`check.json` 九項都為 true，`labels_f0_s0.json` 相同）；train／calibration／validation 中沒有任何 test 列或 test fold 的列 |
| 設定檔 | 四折、兩個 stage、兩種設定檔：除了資料夾字串中的折號，與 E2 fold 0 置換 run 完全相同；與同折真實標籤 run 只差 `data`／`data_perm` 與 `runs`／`runs_perm` |
| 類別權重 | 四折存下的 `class_lambdas.json` 與自己以置換標籤的重算完全相同（train 的呼叫數都少於 50,000，全部使用）；predictor 的檔與 detector 相同 |
| 訓練 | 兩份紀錄沒有 error、traceback；每折兩個 stage 都到 `step=10000/10000`，各有 5 次 validation（最後一次在第 10,000 步）；`best.pt`、`final.pt` 都在；被選中的步數 detector／predictor：fold 1 4,000／2,000、fold 2 4,000／4,000、fold 3 4,000／6,000、fold 4 8,000／10,000；訓練時間 4,833／3,458／4,786／3,686 秒（fold 1–4，兩個 stage 合計）與文中相同；完成標記 17:40:46、17:17:50、19:00:33、18:19:18 與文中相同；fold 0 的 4,778 s（4,283 + 495）也相同 |
| 評分 | 四份紀錄各一次、都 `EXIT 0`；`timing.jsonl` 四列，GPU 都是 RTX 4090；npz 寫出時間 19:11:42（fold 3）、19:14:52（4）、19:17:14（1）、19:19:30（2），與文中啟動時間與秒數相符；四個 npz 都晚於 `3209419`（19:07:07），所以 commit 前沒有任何 fold 1–4 的分數存在。各 npz 的 max 與 `perm53/perm_test_f<f>_s0.csv.gz` 的 `score_c25` 逐位元相同，csv 的 `fail` 是真實結果 |
| 區間的定義 | `perm_eval` 與 E2 外洩檢查相同：815 對中該折場景的子集（`P.subset`），500 個場景的正式權重（不在子集的場景權重乘 0 對），`init`，2.5／97.5 百分位 |
| `perm_folds.csv` 10 列 | value、lo95、hi95 最大差 0；points 與配對／場景／任務數全部相同（170／30／7、96／18／6、143／28／9、196／37／10、210／38／8；合計 815）；fold 0 兩列等於 `V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0`；TRUE 列用的是同折 seed 0 的真實標籤分數（`test_f<f>_s0.npz`） |
| `perm_folds_profile.csv` 500 列 | 平均值與自己的重算相對差最大 4.9e−6（檔案只存 6 位有效數字）；`reap.md` 第 7 節表中的 episode 數、call 24 的兩個平均、「成功端平均高於失敗端平均的呼叫」清單、真實標籤五折的 call 24 值，全部與自己的重算相同 |
| 巨集 | 60 個 `VD-REAP-53-...` 巨集與自己的進位全部相同；`--check` 通過（1,310 個巨集、526 個 id）；報告與海報兩份檔逐位元相同 |
| 既有檔案 | 沒有修改（見第 1 節第 4 點） |
| 隱私 | 26 個檔與兩則 commit 訊息中沒有主機名稱、路徑、使用者名稱或 GPU 識別碼；commit 訊息中的 `@` 只出現在固定署名行；`timing.jsonl` 只有 GPU 型號名稱 |

## 3. 發現

### Major

- **M1：第 5.1 節對「目標 = 1 的樣本」位置的描述與程式不符。** `reap.md` 第 1 節第 3 項寫「目標等於 1 的訓練樣本有 318 個，全部是在 25 次呼叫內結束的真成功 episode 的**最後一次呼叫**」；`checks.md` 第 3 節的討論也寫「訓練資料中目標最高（= 1）的樣本全部是真成功 episode 的最後一次呼叫，也就是任務已經完成時的畫面」；`reap.md` 第 2 節寫「置換後目標最高的樣本全部是任務完成時的畫面」。依 `v4_reap_common.CallDataset`（第 224、252、257 行）與 `facts.json` 的計數方式，stage 2 的 318 個樣本中只有 159 個是最後一次呼叫；另外 159 個是倒數第二次呼叫，它們的輸入畫面是倒數第二次呼叫的畫面，目標取自結束點（kf = n_calls − 1），未來畫面才是最後一個畫面。stage 1 另有 159 個目標 = 1 的樣本（最後一次呼叫）。所以「318 個、全部是最後一次呼叫」不成立。318 這個數字本身正確，「全部屬於在 25 次呼叫內結束的真成功 episode」與「真失敗最高約 0.49」也正確；`reap.md` 第 7 節的寫法（「stage 2 所有等於 1.0 的目標都屬於在 25 次呼叫內結束的真成功 episode」）正確。修正只需改文字（例如「stage 2 有 318 個目標 = 1 的樣本：這 159 筆 episode 的最後一次與倒數第二次呼叫各 159 個；stage 1 另有 159 個（最後一次呼叫）」），並把「任務完成時的畫面」改成「episode 結尾的樣本」之類不限定輸入畫面的說法。不影響任何數字或判定，也不影響「由程式推得、沒有檢驗」的定位。

### Minor

- **m1：GPU 型號的差異只寫了 fold 1、2。** `reap.md` 第 7 節（第 101 行）寫「fold 1、2 的置換標籤分數是在 RTX 4090 上算的，同折真實標籤的分數是在 RTX 5090 上算的」。依 E2 的 `timing.jsonl`，fold 0 也是如此：既有的置換標籤 run 在 RTX 4090 上評分，同折 seed 0 的真實標籤在 RTX 5090 上評分。這是 E2 本來的情形，不是這次的偏離，但第 7 節的表並列五折，只寫 fold 1、2 會讓讀者以為 fold 0 的兩個模型在同一種 GPU 上評分。建議補一句 fold 0 的情形（fold 3、4 兩者都是 RTX 4090）。
- **m2：對點估計與平均值用了判讀用詞。** 第 7 節寫「五折中有 5 折的置換標籤點估計低於 50」「成功端平均高於失敗端平均」（第 2 節既有的寫法也是「高於」）。依 PLAN_1223_V4 第 2 節，「高於／低於」是依區間下的判讀用詞；fold 1、2、3 的區間包含 50，對它們的點估計寫「低於 50」容易被讀成判讀（前一點已寫明區間包含 50，所以不算錯誤的主張）。建議改成數值比較的說法，例如「點估計小於 50」「成功端平均較大」，或在句中寫明「（點估計，非判讀）」。

### Nit

- **n1：** 第 7 節「點估計的範圍是 30.0 到 43.8」與「5 折中有 5 折」是跨折的摘要。它們不是新的估計量，文中也沒有據此下讀法，與第 5.3 節「不跨折合併成新的估計量」不衝突；只提醒之後的報告不要把這個範圍寫成一個區間或合併的估計。
- **n2：** 官方 clone 的 `.git` 資料夾修改時間是 2026-12-20 15:47:51（本輪第 5.1 節讀程式的期間），表示當時在 `.git` 中有檔案被建立又刪除（例如 git 指令的 lock 檔）。`.git/index` 的時間仍是 12-19 23:50，`HEAD` 仍是 `8cabd01`，工作目錄沒有未 commit 的變更，所以沒有內容被改。之後讀 clone 時可用 `git --no-optional-locks`。
- **n3：** `v4d_report_numbers.py` 在它的查核（`v4d_report_numbers.md`）之後又改了（`29c27b0`：`perm_folds.csv` 沒有 `quantity` 欄時改用 `SOURCES` 中的文字）。我讀過這段修改，它只影響巨集後面的註解；`--check` 通過，60 個新巨集的數字我也自己核對過。若主流程要求每個程式修改都另有查核，這一處可在下一輪一併確認。

### 其他確認（沒有問題）

- `reap.md` 與計畫第 8 節的文字：寫明事後、探索性、只作描述；沒有通過規則；每一折只與同折、seed 0 的真實標籤模型並列；沒有合併的估計、沒有拿置換值去減真實值、沒有用來校正任何 V4 數字；沒有拆算或歸因於影像；機制寫成「由程式推得、沒有經過介入檢驗」，並寫明跨折一致不檢驗這條路徑，也不是對數字的解釋。沒有使用禁用字。
- fold 2 在 call 24 成功端平均較小、fold 0 的「從 call 13 起都較大」在其他四折沒有以同樣形式出現：文中照實寫出。
- 第 5.3 節偏離 `launch_plan.md` 的地方（fold 1、2 改在 server D 評分）在 `reap.md` 第 6 節與計畫第 8 節都有記錄；訓練的 GPU 型號與 `launch_plan.md` 的分配相同。
- 時間：commit `3209419` 在 19:07:07、`29c27b0` 在 19:21:33；完成標記、npz、`perm_folds*` 檔（19:19:53）的修改時間與文中的時間一致。`perm_eval` 在 fold 1–4 的分數檔缺少時會拒絕執行，所以產出者在暫存資料夾「只對 fold 0 試跑」時必須繞過這個檢查；我無法從檔案驗證試跑的內容，但四個 npz 都在 commit 之後才寫出，試跑時不可能讀到 fold 1–4 的分數。

## 4. 結論

不通過：1 個 major（M1，第 5.1 節一句程式事實的描述，只需改 `reap.md` 第 1、2 節與 `checks.md` 第 3 節的文字），2 個 minor，3 個 nit。第 5.2、5.3 節的所有數字、巨集與 `table_e2.csv` 的重現，以及標籤、切分檔、設定檔、訓練與評分的紀錄，都由獨立重算確認。V4 的判定不變。

## 第二輪（round 2）：更正後的複查

- 查核者：v4dreapexam2（獨立查核，未參與產出，也不是第一輪的查核者）
- 對象：commit `46fb7c3`（依第一輪 `daed307` 的意見更正 `reap.md`、`diagnostics/reap/checks.md` 與計畫第 8 節）。
- 性質：被查核的內容仍是事後（post hoc）的探索性分析，在看過 V4 的結果之後才做；第 5.3 節的置換標籤結果只作描述。本查核不改變 V4 的任何判定；G(Hybrid)、I、Δ7 仍暫不判定。ReAP 沒有同架構的無影像對照，本查核不拆算影像的貢獻。
- 寫定時間：2026-12-20 19:33（台北時間）
- **結論：通過（0 個 major，0 個 minor，1 個 nit）。** 第一輪的 M1、m1、m2 都已更正，更正沒有帶進新的錯誤；第 5.2、5.3 節的數字與巨集由我自己的程式重算，全部相同。

### R2.1 查了什麼、怎麼查

數值計算在 server D 以 CPU 執行（`nice -n 10 $COMP_PY -B`，暫存資料夾 `$COMP_WORK/audit_tmp/v4dreapexam2/`），沒有用 GPU，沒有用 server B，沒有讀取任何 r ≥ 1 的置換 replicate。自己寫的程式（不 commit）只 import `comp.rq3_data`（資料與切分）、`comp.pairs`（`build_pairs(25)`、`boot_weights()`），以及 `comp.v4_train.fit_labels_v4`（只用來和自己的置換比對）；置換、訓練目標的計數、逐次分數的聚合、配對值、加權重抽與百分位都是自己寫的，沒有 import `v4_diag_reap.py` 或 `v4_reap_*.py`。

1. `git show 46fb7c3`：只改三個檔（`checks.md`、`reap.md`、計畫），都是本輪新增的檔；沒有任何 CSV、JSON、巨集或程式改變（`git diff 29c27b0 HEAD` 在 `diagnostics/` 之下只有 `checks.md`）。逐行讀三個檔的修改與修改後的全文。
2. M1：自己重數 fold 0、seed 0 的訓練目標。切分檔讀 E2 的 `data_perm/fold0/train.json`（與 `make_split(d, 0).train` 相同）；置換用自己寫的任務內置換 `default_rng([20261220, 0, 0])`（train 與 validation 各自置換），與 `fit_labels_v4(d, sp, "perm", 0)` 完全相同。目標依 `v4_reap_common.CallDataset` 的規則自己實作：stage 1 對 k = 0..L − 1；stage 2 跳過 `k + 1 ≥ L` 且 `k ≠ n_calls − 1`，`kf = min(k + 1, n_calls − 1)`；失敗為正類，目標 = kf / (n_calls − 1)。
3. m1：讀 `e2/perm/timing.jsonl`、`e2/scores/timing.jsonl`、`diagnostics/reap/perm53/timing.jsonl` 的 GPU 型號。
4. m2 與用詞：在 `reap.md`、`checks.md`、計畫第 8 節搜尋「高於／低於／相同」等用詞，逐一看是不是用在沒有區間的點估計或平均值上。
5. 檢查 (b)：由 `$COMP_WORK/v4/e2/scores/` 的 15 個真實標籤與 1 個置換標籤的逐次分數檔重算 max、last（call 24）、mean（call 0..24），815 對與 fold 0 的 170 對，三個 seed 先逐對平均；區間用 500 個場景的正式 `init` 權重（任務內重抽 2,000 次），自己算加權平均與 2.5／97.5 百分位。與 `aggregation.csv` 的 18 列比較，max 另與 `table_e2.csv` 比較。
6. 檢查 (c)：由 shadow root 的 `perm_test_f{1..4}_s0.npz`、E2 的 `perm_test_f0_s0.npz` 與 `test_f{f}_s0.npz` 重算 `perm_folds.csv` 的 10 列（每折取 815 對中失敗端在該 test fold 的配對；區間的權重與 E2 外洩檢查相同，用全部 500 個場景的權重、不在該折的場景沒有配對）；另重算每折配對兩端的逐次平均（`reap.md` 第 7 節第二張表與其後的句子）。
7. 檢查 (d)：見第 4 點；另以 `hosts.env` 的主機名稱與共用磁碟路徑、使用者名稱、`/home/`、`/mnt/`、e-mail 樣式、GPU UUID 樣式搜尋本軌的 tracked 檔（含 `.csv.gz` 解壓後的內容）與 `46fb7c3` 的 commit 訊息；時間戳與 commit 時間比對。
8. 檢查 (f)：自己由 `perm_folds.csv` 讀未進位值，乘 100 進位一次，與 `docs/report/v4d_numbers.tex` 的 60 個 `VD-REAP-53-...` 巨集比較；執行 `python3 -B complementarity/scripts/v4d_report_numbers.py --check`；比較報告與海報兩份檔。
9. 另外（第一輪的 (e)）：`git diff 174974c HEAD -- audit/results ':!audit/results/final_1223_v4/diagnostics' complementarity/results` 沒有輸出；`$COMP_WORK/v4/e2`（不含官方 clone）在 2026-12-20 00:00 之後沒有新增或修改的檔；`out/final_1223_v4/e2` 只有第一輪已記錄的 `perm/length_check.json`；shadow root 的 `data`、`reap`、`runs` 仍是指向 E2 工作區的 symlink。

### R2.2 結果

| 項目 | 結果 |
|---|---|
| M1：fold 0 置換下 stage 2 目標 = 1.0 的樣本 | 318 個 = 最後一次呼叫 159 個 + 倒數第二次呼叫 159 個，其他位置 0 個；來自 159 筆 episode，全部是真成功、`n_calls` ≤ 25、L = n_calls；159 = 標為失敗且在 25 次內結束的真成功數 |
| M1：stage 1 目標 = 1.0 的樣本 | 159 個，全部是最後一次呼叫 |
| M1：真失敗 | 標為失敗的真失敗都是 50 次呼叫；兩個 stage 的最高目標 24 / 49 = 0.4898 |
| M1：真實標籤 | 目標 = 1.0 的樣本 0 個 |
| M1：樣本總數 | stage 1 45,831、stage 2 44,755，與 `facts.json` 四組的 `detector_samples`、`predictor_samples` 之和相同；`facts.json` 的 159 與 318 也相同 |
| M1 的新文字 | `reap.md` 第 1 節第 3 項、第 2 節、第 8 節，`checks.md` 摘要表第 3 列、第 3 節「結束點」列與討論、檔頭的更正說明，計畫 19:30 那一行：與上面的重數一致。新加的句子「k ≤ n_calls − 3 的樣本 kf ≤ n_calls − 2，目標小於 1」「倒數第二次呼叫的輸入畫面是倒數第二次呼叫的畫面」與程式一致（`_obs(row, k)`）。仍寫明是由程式推得、沒有檢驗的機制，不是對 30.0 的解釋。原來的錯誤寫法在更正說明中保留原文 |
| m1：評分的 GPU 型號 | 置換標籤：fold 0–4 都是 RTX 4090；同折 seed 0 真實標籤：fold 0、1、2 是 RTX 5090，fold 3、4 是 RTX 4090。與 `reap.md` 第 7 節的新句子相同 |
| m2：用詞 | `reap.md` 第 2、7 節與 `checks.md` 第 3 節對沒有區間的平均值與點估計都改為「較大／較小／小於 50」，並寫明是數值比較、不是判讀。剩下的「低於 50」只出現在 `checks.md` 檔頭（`V4-E2-PERM-F0S0` 的區間 [16.5, 43.4] 整個在 50 以下，可以用）與兩處假設語氣（「方向錯誤會讓真實標籤模型也低於 50」），都是既有文字，不是對點估計的判讀 |
| (b) `aggregation.csv` 18 列 | value、lo95、hi95 最大差 5.6e−17；points、配對／場景／任務數全部相同 |
| (b) max 與 `table_e2.csv` 6 列 | 最大差 0 |
| (c) `perm_folds.csv` 10 列 | value、lo95、hi95 最大差 5.6e−17；points 與配對／場景／任務數全部相同（170／30／7、96／18／6、143／28／9、196／37／10、210／38／8）；fold 0 兩列與 `V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0` 最大差 0；TRUE 列用同折 seed 0 的真實標籤分數 |
| (c) 第 7 節逐次平均的表與句子 | 五折的 episode 數、call 24 的兩個平均（3 位小數）、「成功端平均較大的呼叫」清單、真實標籤五折 call 24 的值，全部與自己的重算相同 |
| (d) 文字規則 | 只作描述、沒有通過規則、沒有跨折合併的估計（第 7 節新加一句寫明 5 折的計數與 30.0–43.8 只是逐折摘要）、沒有拿置換值去減真實值或校正 V4 數字、沒有歸因於影像、機制寫成沒有檢驗；沒有禁用字；先前的敘述都還在 |
| (d) 隱私 | 三個被改的檔、本軌其餘 tracked 檔（含 `.csv.gz`）與 `46fb7c3` 的 commit 訊息：沒有主機名稱、路徑、使用者名稱或 GPU 識別碼；唯一的命中是第一輪本檔第 1 節第 6 點把 `/home/`、`/mnt/` 當成搜尋樣式列出，不是路徑；commit 訊息的 `@` 只在固定署名行 |
| (d) 時間 | `daed307` 19:28:36、`46fb7c3` 19:30:52；更正寫的 19:30 不晚於 commit 時間 |
| (f) 巨集 | 60 個 `VD-REAP-53-...` 巨集與自己的進位全部相同（唯一的 .x5 情形是 PERM-F1S0 的 43.75，兩種進位都是 43.8）；`--check` 通過（1,310 個巨集、526 個 id）；報告與海報兩份檔逐位元相同 |
| 既有檔案 | 沒有修改 |

### R2.3 發現

- Major：無。
- Minor：無。
- **n1（不屬於本軌，給主流程）：** `docs/report/main.tex` 第 1663 行（ReAP 附錄 "Code review (inferred from code, not tested)" 段）仍寫 "every training sample with target 1 under permuted labels is the last call of a true success ..." 與 "a finished-looking frame"，和 M1 是同一個錯；同段 "higher on the successes" 是沒有區間的平均值，和 m2 是同一類用詞。這段是 W（報告修訂，`ad4295b`）加的，在 `174974c` 時不存在，不是本軌可以改的檔。產出者已在 `reap.md` 第 8 節與回報中交給報告修訂；請 W 改成「stage 1 是最後一次呼叫，stage 2 是最後一次與倒數第二次呼叫」，並改用中性的數值比較。

### R2.4 結論

通過：0 個 major、0 個 minor、1 個 nit（在本軌之外）。第一輪的 M1、m1、m2 都已更正，且由獨立重算確認；第 5.2、5.3 節的數字、巨集與 `table_e2.csv` 的重現在更正之後仍然成立。V4 的判定不變。
