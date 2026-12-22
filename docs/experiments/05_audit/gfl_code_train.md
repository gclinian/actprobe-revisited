# 訓練輪次與資料量補充實驗：訓練端程式的獨立查核（gfl_code_train）

- 查核者：gflexamtrain（獨立查核，沒有參與實作）
- 時間：2026-12-22 14:31（台北時間）
- 對象：commit `1d29931` 的 `complementarity/src/comp/gfl.py`、`complementarity/scripts/gf_learning_tests.py`、`complementarity/scripts/gf_learning.py`、`complementarity/tools/gf_learning_driver.sh`（之後沒有再改；server 鏡像在 `26eebd8`，這四個檔案的 sha256 與 `unit_tests.json` 記錄的 `code_sha`、`runner_sha`、`tests_sha` 相同）。server 輸出：`$COMP_WORK/out/gf_learning/gf_learning_v1/`（`unit_tests.json`、`precheck.json`、`plan.json`、`splits.csv`、`timing.json`）與試跑目錄 `$COMP_WORK/gated_fusion/gf_learning_smoke/`。
- 依據：[`PLAN_GF_LEARNING.md`](../../plan/PLAN_GF_LEARNING.md) 第 2–4、6 節；[`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) 第 3、4、7 節；協調者寫定的共用檔案格式；`comp.gf.fit_gf`。
- 做法：CPU 工作在 server B（當時負載最低），`CUDA_VISIBLE_DEVICES=""`。GPU 工作（同機回歸、變異測試）在 server D 的 RTX 4090（index 0）；每次派工前都先跑 `gpu_status.sh`（14:18 與 14:23，兩次都選 server D 的 RTX 4090，它是最空的 RTX 4090；被排除的那一張沒用）。scratch 只在 `$COMP_WORK/audit_tmp/gflexamtrain/` 與本機 scratch。所有重算只用 train 與 validation episode；同機回歸只比較權重 sha1、歷史紀錄，以及逐次分數整個陣列位元組的 sha1，沒有讀任何 test 分數，也沒有計算任何 test 指標。

## 結論

**未通過（not_pass）：3 項重大、3 項次要、2 項細節。**

程式本身沒有找到錯誤。訓練流程、子集、標籤、validation 配對、四種候選、續跑與檔案格式都與計畫一致，我自己的重算全部對上（見第 2 節），同機回歸逐位元相同（第 5 節）。

重大問題都在測試：有 5 個變異（3 類）讓 12 項測試全部仍然通過。這些變異會改變結果，計畫第 4 節的測試應該要能抓到。

1. `fit_long` 裡 GF6 走錯欄位（改用 GF7 的欄位）沒有測試抓到。測試 1 只比較了 GF7 與 GF4。
2. 置換標籤的訓練中，validation 配對改用真實標籤，沒有測試抓到。測試 3 只直接測 `val_pairs` 函式，沒有測 `fit_long` 傳進去的標籤。
3. runner 的子集與標籤接線（`gf_learning.Ctx`）沒有測試抓到：子集隨訓練 seed 改變、或 25 % 的訓練實際用了全部 train（未用的列給了真實標籤），測試仍然通過。測試 2、5 直接呼叫 `subset_split` 與 `fit_labels_l`，沒有走正式訓練用的 `Ctx.for_job`。

我另外用自己的程式確認，**現有程式在這三條路徑上都是對的**：GF6 的同機回歸與 `gf25_v1` 逐位元相同；兩個置換標籤的短訓練，配對數與 validation AUROC 都等於我自己依置換標籤建的配對；2,460 個正式工作經 `Ctx.for_job` 得到的子集列、標籤與 part 陣列，全部等於我自己的計算。所以修正只需要補測試並重跑 `unit_tests.json`，`gfl.py` 與 `gf_learning.py` 的訓練路徑不必改。補完之後，正式訓練開跑前要再查一次。

## 1. 逐行閱讀

### 1.1 `fit_long` 對照 `comp.gf.fit_gf`（逐句）

| 步驟 | `fit_gf` | `fit_long` | 判定 |
|---|---|---|---|
| 防護 | `assert_fit_indices(train)`、`(val)`；train / val 標籤有限；test 標籤 NaN | 相同；另外要求「用到的 train 與 val 以外」全部 NaN（含 test 與未用的 train） | 一致，更嚴 |
| 額外的前置 | — | `val_pairs(d, sp, y_fit, c)`：只用 numpy，不抽亂數，在設定 torch 種子之前 | 不影響亂數 |
| 種子 | `seed_int(seed, fold, c)` → `torch.manual_seed` | 相同 | 一致 |
| 建模型 | `make_model(group, n_tasks, model_cls).to(device)` | 相同 | 一致 |
| 標準化 | `set_stats(slot_stats(dd, slots, sp.train, c))` | 相同，`sp` 是子集 split，`sp.train` 只有用到的 train 列 | 一致 |
| 初始狀態 | 複製一份、算 sha1 | 只算 sha1 | 都不抽亂數 |
| 優化器、批次 | Adam(lr, wd)；`Generator().manual_seed(si)`；`nan_to_num(-1)`；`tr[randperm(len(tr))]` | 相同；`tr = sp.train`（子集） | 一致 |
| 損失 | masked BCE，`loss = s_/n_`，`zero_grad → backward → step` | 相同 | 一致 |
| 更新檢查 | — | `step` 之後 `cum += 1`；`cum` 是 50 的倍數且 ≤ 700 時 `eval_loss(val)`（eval、`no_grad`），之後 `model.train()` | 不抽亂數；模式還原 |
| 每輪 validation | `eval_loss(val)`，非有限即停 | 相同；再用 `score_lstm`（eval、`no_grad`）算 validation AUROC | 不抽亂數 |
| 早停 | `wait ≥ patience` 時 `break` | 不 break；`CandTracker` 在同一輪把 A10 封存（之後不再更新） | A10 = `fit_gf` 的結果 |
| 候選權重 | `copy.deepcopy(model.state_dict())` | `snapshot = copy.deepcopy(model.state_dict())`，同一輪的多個候選共用一份複本；最後 `dedup_states` 再複製到 CPU | 是深複本，不會跟著訓練改變 |

候選規則（`CandTracker`）：A10 用 `vl < best` 與 `wait ≥ 10`，與 `fit_gf` 相同；A100 用嚴格的 `<`，所以同值取最早；ARANK 在 AUROC 較高、或 AUROC 相同而 BCE 嚴格較低時才換，所以完全同分取最早；沒有任何有效配對時 ARANK 的 epoch 為 null、存 A100 的權重；U700 用嚴格的 `<`，取最早。`overfit_sign` 與計畫第 5 節的定義相同。

### 1.2 子集、標籤、validation 配對

- `subset_cells`：每個任務取該折 train 場景依編號排序，`default_rng([subset_seed, fold, task_id]).permutation(32)` 取前 8 / 16 / 24 / 32 個；只取決於 (子集種子, fold, task)；`subset_split` 斷言逐層包含、場景數、不含 val 與 test 場景。
- `fit_labels_l`：true = `rq3_data.fit_labels`；perm0 = `v4_train.fit_labels_v4(d, 子集 split, "perm", seed)`；perm r ≥ 1 用同一程序與 `default_rng([PERM_SEED, fold, seed, r])`；之後未用的 train 列設 NaN；沒有組別參數。
- `val_pairs`：只用該折 val 列；`in_E == 1`；同場景；一端標籤 1、另一端標籤 0 且 `n_calls ≥ 25`；用傳入的（訓練用的）標籤。
- 分數：`score_lstm` 的前 25 次有效呼叫取最大值；配對值 1 / 0.5（差距 ≤ 1e-6）/ 0。

### 1.3 runner 與 driver

- 工作清單：`BATCH_CELLS` 展開為 labels → 比例 → 子集 → 組別 → fold → seed → 設定；每批的筆數在寫 plan 時斷言。
- worker 依 (fold, seed) 分工，互斥。
- 續跑：`check_fit_files` 要求 npz 與 .pt 都完整可讀、meta 鍵齊全、status ok、id、`config_sha`、`code_sha`、`runner_sha`、`keys_sha` 相同、陣列形狀與型別、NaN 位置等於 L、part 等於預期、hist 為第 1–100 輪、ucheck 14 列，以及 .pt 的 meta 與各候選權重 sha1。不符就重訓，不會略過。
- 開跑門檻：正式 run 要有通過的 `precheck.json`（資料雜湊相同），以及 `unit_tests.json` 的兩種模式全部通過、且 `code_sha`、`runner_sha` 等於目前的檔案；程式有未提交的改動時拒絕開跑。
- DONE：driver 只在 `--status` 回報該批 `complete = expected` 且 `uniform = yes`（一種 GPU 型號、一個 `code_sha`、一個 `runner_sha`、一個 torch 版本）時才寫 `DONE_<批次>`。
- test 量：`gfl.py`、`gf_learning.py`、driver 都沒有 AUROC、配對值或任何用到 test 標籤的計算。`score_cands` 只把全部 episode 的逐次分數存起來。試跑的 log 只有候選輪次、更新次數與秒數（我搜尋過 log，沒有 test、auroc 等字）。

## 2. 我自己的重算（不用被查的函式產生參考值）

| 項目 | 方法 | 結果 |
|---|---|---|
| 子集 | 自己依規則重寫（5 折 × 子集 1–3 × 25/50/75 %，加上 100 %，共 50 組）；和 `subset_split`、`splits.csv`（500 列：場景編號、筆數、失敗數）比對；檢查逐層包含、不含 val 與 test 場景 | 50 / 50 相同；500 列全部相同 |
| 標籤 | 自己重寫 true 與 perm0–4（含未用列 NaN）；`plan.json` 所有工作用到的 300 組 (labels, 比例, 子集, fold, seed) 都比 | 300 / 300 相同；test 與未用列都是 NaN；100 % 的 perm0 與 `gf25_v1` 的 `y_fit_sha`（15 個 fold × seed）相同；每組五個置換彼此不同 |
| 工作清單 | 自己依批次定義列出 id，與 `plan.json` 比 | K1 540、K2 240、K3 720、K4 960，集合相同，沒有重複、沒有跨批重疊；`config_sha` 重算相同；`partition` 在 1–8 個 worker 下互斥且完整 |
| runner 接線 | 2,460 個正式工作逐一呼叫 `Ctx.for_job`，和自己的子集列、標籤、part 陣列比 | 2,460 / 2,460 相同 |
| validation 配對（真實標籤） | `comp.pairs.build_pairs(25)` 限於該折 val，以及自己的雙重迴圈 | 五折都三方相同：121、157、111、124、144 對 |
| validation 配對（置換） | 自己的迴圈，perm0（25 %、seed 0）、perm3（100 %、seed 2）、perm1（25 %、seed 1），五折 | 全部與 `val_pairs` 相同，且與真實標籤的配對不同 |
| 試跑候選 | 兩個 100 輪試跑（GF7 100 %；GF4 25 % 子集 1，fold 0、seed 0、`lr0.001_wd0.0001`），由存檔的 hist 與 ucheck 自己重選 | 全部相同。GF7：A10 第 2 輪（第 12 輪停）、A100 第 2 輪、ARANK 第 3 輪、U700 第 50 次更新（第 2 輪）。GF4 25 %：A10 第 5 輪（第 15 輪停）、A100 第 5 輪、ARANK 第 25 輪、U700 第 50 次更新（第 7 輪） |
| 試跑檔案 | part 陣列、`subset_sha`、`y_fit_sha`、`n_val_pairs`、hist 的更新次數、ucheck 的檢查點與所在輪次、`overfit_sign` | 全部相同（每輪 30 / 8 次更新；檢查點 50…700，輪次 = ⌈u / 每輪次數⌉） |
| 存檔的候選權重 | 從 .pt 載入四個候選，CPU 上自己只對 validation 配對的 episode 評分、自己算配對值；validation BCE 用 `eval_loss` | 權重 sha1 都等於 meta。validation AUROC 與 hist 該輪逐位元相同（GF7：0.66942、0.66942、0.81818；GF4：0.58678、0.58678、0.76033）。validation BCE：GF7 差 0，GF4 差 4.2e-8（CPU 與 GPU 的差異）。U700 的 BCE 與 ucheck 相同（同樣的差距） |
| 置換標籤的 `fit_long` | 兩個 GF4 短訓練（perm0 25 % fold 1 seed 2；perm2 100 % fold 3 seed 0；4 輪，CPU），A100 權重自己評分 | `n_val_pairs` 224、256 = 自己依置換標籤建的配對數（真實標籤是 157、124）；validation AUROC 與 hist 逐位元相同 |

## 3. 洩漏檢查

- test 列：每個呼叫點的標籤都是 NaN（`fit_labels_l` 斷言、`fit_long` 斷言；300 組標籤我都檢查過）。
- 未用的 train 列：標籤是 NaN；批次只從 `sp.train`（子集）抽；標準化只用子集列（測試 2 用獨立的 numpy 統計量確認；變異 M06 被抓到）。
- validation 配對與選模：只用 val 列（`val_pairs` 斷言兩端都在 val 並呼叫 `assert_fit_indices`）。
- runner、driver、log：沒有任何 test 量。

## 4. 變異測試

做法：在 scratch 裡複製 `gfl.py`、`gf_learning.py` 與測試檔，一次只改一處，再用「我自己的呼叫程式」逐項執行 producer 的 12 項測試（RTX 4090，`--real` 的資料與裝置）。某項測試不通過（`passed` 或 `fails_on_bad_input` 為 false，或拋出例外）就算抓到。沒有改動的基準版本 12 項全部通過。

| 變異 | 抓到的測試 | 結果 |
|---|---|---|
| M01 保留早停（A10 停止後 break） | 1s、4u、1、1u | 抓到 |
| M02a A10 用最後一輪的權重 | 1s、1 | 抓到 |
| M02b A10 用停止那一輪的權重 | 1s、4、1 | 抓到 |
| M03 A100 同值取最晚（`<=`） | 4 | 抓到 |
| M04 ARANK 取 AUROC 最低 | 4 | 抓到 |
| M05 更新檢查在 51、101、… | 4、4u、1u | 抓到 |
| M06 25 % 時統計量用全部 train | 2 | 抓到 |
| M07 子集從 train 加 val 場景中抽 | 2、5、1u（`subset_split` 的斷言） | 抓到 |
| **M08 子集隨訓練 seed 改變（runner `Ctx`）** | 無 | **存活** |
| M09 train 與 val 一起置換（perm1–4） | 5 | 抓到 |
| **M10 置換訓練的 validation 配對用真實標籤（`fit_long`）** | 無 | **存活** |
| M11 候選權重存參照（沒有 deepcopy） | 1s、1 | 抓到 |
| **M12a 25 % 的訓練用全部 train，未用列給真實標籤（runner `Ctx`）** | 無 | **存活** |
| M12b `fit_labels_l` 不把未用列設 NaN | 1u、2、5（`fit_long` 的斷言） | 抓到 |
| **M13 `fit_long` 裡 GF6 對應到 GF7 的欄位** | 無 | **存活** |
| M14 紀錄途中抽一次亂數 | 1（record 開關比較） | 抓到 |
| M15 一致性檢查不看 GPU 型號 | 無 | 存活 |
| M16 續跑不檢查 `code_sha` | 6s、6r | 抓到 |
| M17 更新檢查早一次更新 | 4u | 抓到 |

## 5. 同機回歸（RTX 4090，server D index 0）

用 commit 後的 `fit_long` 跑滿 100 輪（100 % 資料、真實標籤），和 `gf25_v1` 同一格比較。我選的格子與 producer 不同（producer 是 GF7 fold 0 seed 0 `lr0.001_wd0.0001`）：

| 格子 | `gf25_v1` | 本次 A10 | 權重 sha1 | 歷史前段（train / val BCE） | val loss | 初始 sha1、`y_fit_sha` | 逐次分數陣列位元組 sha1 |
|---|---|---|---|---|---|---|---|
| GF6 fold 2 seed 1 `lr0.0003_wd0.01` | 最佳第 2 輪，共 12 輪 | 第 2 輪，第 12 輪停 | `0c94bc50…` 相同 | 12 輪逐位元相同（最大差 0） | 相同 | 相同 | 相同 |
| GF4 fold 4 seed 2 `lr0.001_wd0.01` | 最佳第 9 輪，共 19 輪 | 第 9 輪，第 19 輪停 | `8d30c55b…` 相同 | 19 輪逐位元相同 | 相同 | 相同 | 相同 |

兩邊的 GPU 都是 RTX 4090。GF6 這一格同時證明現有的 `fit_long` 對 GF6 用的是 M6 的欄位（變異 M13 的路徑）。

## 6. 隱私與規則

- 四個檔案：私有 pattern 檔 0 筆；沒有主機名、絕對路徑、使用者名稱、e-mail、GPU UUID。`gf_learning.py` 的 timing 暫存目錄是 `$COMP_WORK` 之下的相對路徑。
- server 上的輸出檔（之後要複製進 `complementarity/results/gf_learning_v1/`）：pattern 0 筆，沒有絕對路徑。
- 沒有更動既有檔案：`6e9746a` 之後被修改的既有檔案只有 `PLAN_GF_LEARNING.md` 與 `STATUS.md`（協調者的檔案），本工作的四個檔案都是新增的。
- `plan.json` 的 `plan_doc_sha256` 等於 `1d29931` 時的計畫文件。

## 7. 問題清單

### 重大

1. **測試 1 沒有涵蓋 GF6**（`gf_learning_tests.py` 第 80、412 行只跑 `("GF7", "GF4")`）。變異 M13 在 `gfl.py` 第 412 行把 GF6 換成 GF7 的欄位，12 項全部通過；這樣 GF6 會用當下畫面訓練、卻用起點畫面評分。現有程式正確（第 5 節的 GF6 回歸逐位元相同）。修正：測試 1（至少 real 模式）加入 GF6，`fit_long` 的 A10 = `fit_gf`。
2. **置換訓練裡 validation 配對的來源沒有測試**（`gfl.py` 第 421 行；測試 3 在第 551–588 行只測 `val_pairs` 函式）。變異 M10 改用真實標籤建配對，12 項全部通過；這會改變置換模型的 ARANK 選模，違反計畫第 3 節。現有程式正確（第 2 節兩個置換短訓練）。修正：用置換標籤跑一次短的 `fit_long`，檢查 `n_val_pairs` 與 hist 的配對數等於 `val_pairs(置換標籤)`、且不等於真實標籤的配對數。
3. **runner 的子集與標籤接線沒有測試**（`gf_learning.py` 第 413–435 行 `Ctx`；測試 2 在第 484 行、測試 5 在第 591 行都直接呼叫 `GL.subset_split`、`GL.fit_labels_l`，測試 5 只用 `Ctx` 比較 GF4 與 GF7 的標籤是否相同）。變異 M08（子集隨訓練 seed 改變）與 M12a（25 % 的訓練用全部 train）都通過全部測試，precheck 也走不到 `Ctx`。現有程式正確（2,460 / 2,460）。修正：測試對每個正式工作（或每個 (labels, 比例, 子集, fold, seed)）檢查 `Ctx.for_job` 的 train 列、part 與標籤 sha 等於直接呼叫 `subset_split` 與 `fit_labels_l` 的結果，並且同一 (fold, 比例, 子集) 在三個訓練 seed 之下相同。

### 次要

1. **一致性檢查沒有測試**（`gf_learning.py` 第 63、387–394 行）。變異 M15（不看 GPU 型號）存活。程式本身正確，計畫第 4 節的清單也沒有要求這一項，所以列為次要；建議補一個用假 meta 的小測試。
2. **DONE 只看單一批次的一致性**（`gf_learning_driver.sh` 第 60 行用 `--status --batch B`）。K1 與 K2 若在不同型號的 GPU 上跑，兩個 DONE 都會寫出。`--status` 不加 `--batch` 時的 `STATUS ... uniform=` 是跨批次的，但 driver 沒有用它。建議 driver 在每批之後也檢查跨批次的一致性，或由評估端核對全部 meta 的 `gpu_name`。
3. **開跑門檻可被繞過**（`gf_learning.py` 第 546–547 行）。直接用 `--worker-id` 啟動時不檢查 `precheck.json` 與 `unit_tests.json`。正常流程（driver → 主程序 → worker）不受影響。另外門檻沒有核對 `tests_sha`，也沒有要求 real 模式是在 GPU 上跑的。

### 細節

1. 沒有工作的 worker 會寫出 `worker_summary__w1.json`（批次名稱是空字串；`gf_learning.py` 第 647 行）。試跑目錄裡有一份。
2. 試跑目錄的 log 顯示 14:11 有人用 commit `26eebd8` 以 2 個 worker 重跑過一次試跑（5 個都已完成、0 個要做）。這不影響任何檔案，記在這裡備查。

## 8. 判定

未通過：3 項重大（都是測試缺口，現有程式經我重算確認正確）。補上第 7 節的三個測試、重跑 `--synthetic` 與 `--real` 產生新的 `unit_tests.json` 之後，再做一次查核，通過了才開始正式訓練。本次查核沒有計算任何 test 指標，也沒有更動 producer 的檔案。

## 第 2 輪（2026-12-22 14:57，台北時間）

- 查核者：gflexamtrain（同一位獨立查核者；沒有改 producer 的檔案）
- 對象：commit `37c4a42`（改了 `gf_learning.py`、`gf_learning_tests.py`、`gf_learning_driver.sh`；`gfl.py` 沒有改，`code_sha` 仍是 `00f050b3…`）。server 鏡像在 `1fe847d`，四個檔案的 sha256 與 repo 相同，也與 `unit_tests.json` 記錄的 `code_sha`、`runner_sha` `60c8fdde…`、`tests_sha` `b8e7c1a0…` 相同。
- 做法：14:47 跑 `gpu_status.sh`，它推薦 server B 的 index 1（RTX 3090）；依規則 6 改用最空的 RTX 4090，也就是 server D index 0（被排除的那張卡沒用）。所有工作在 server D 的 tmux 裡跑，scratch 只在 `$COMP_WORK/audit_tmp/gflexamtrain/r2/`。本輪沒有讀 test 分數，也沒有計算任何 test 指標。

### 結論

**通過（pass）：0 項重大、0 項次要、3 項細節。**

第 1 輪的 3 項重大、3 項次要都已修正，修正我逐一核對過。之前存活的變異現在全部被抓到。我另外加了 7 個針對這次修正的新變異，也全部被抓到。我重算的結果與第 1 輪相同，同機回歸換兩個新格子，也逐位元相同。修正沒有帶進新的錯誤。可以開始正式訓練。

### R2.1 逐項核對第 1 輪的問題

| 第 1 輪問題 | 修正內容（我讀過的程式） | 我的核對 | 判定 |
|---|---|---|---|
| 重大 1：測試 1 沒有 GF6 | `t1s`、`t1_real` 改跑 `("GF7", "GF4", "GF6")`；real 模式記錄 `slot_group` | `unit_tests.json`：GF6 的 `slot_group` 是 `M6`；25 輪時 `fit_gf` 第 12 輪停、A10 第 2 輪、sha1 `bb89277b…` 相同，而且等於 `gf25_v1` 的檔案；5 輪也相同。變異 M13 被 1s 與 1 抓到 | 已修正 |
| 重大 2：置換訓練裡的 validation 配對 | 新測試 3f：fold 0 的兩個短 GF4 置換訓練（perm0 25 % 子集 1 seed 0；perm2 100 % seed 1），檢查 `n_val_pairs`、hist 第 4 欄等於 `val_pairs(置換標籤)`，且不等於真實標籤的配對數；最後一輪的 validation AUROC 等於回傳權重在置換配對上的值 | 結果：288、266 對（真實標籤 121 對），AUROC 逐位元相同。只用 validation episode。變異 M10 被 3f 抓到 | 已修正 |
| 重大 3：runner 的 `Ctx.for_job` | 新測試 2r：2,460 個正式工作都經過同一個 `GR.Ctx`，和直接呼叫的 split、子集列與場景、列數、`y_fit_sha`、有限列、四種 part 代碼、`subset_seed`、`perm_rep` 比較；同一 (fold, 比例, 子集) 在所有訓練 seed 與組別下只有一個子集 | 結果：錯 0 / 2,460，300 組標籤，50 個子集。part 是測試裡自己算的，不是呼叫 `part_array`。變異 M08、M12a 被 2r 抓到；新變異 M21–M23 也被 2r 抓到 | 已修正 |
| 次要 1：一致性檢查沒有測試 | 新測試 6u：用手做的 meta，四個鍵各自不同或缺少時判為不一致，空清單不一致，commit 不同時仍一致；另外檢查 `UNIFORM_KEYS` 剛好是這四個 | 變異 M15 被 6u 抓到 | 已修正 |
| 次要 2：DONE 只看單一批次 | driver 改用整個 run 的 `--status`，要求 `BATCH <B>` 完整且一致，**而且** `STATUS ... uniform=yes`；DONE 檔多記一行 `uniform_all_batches` | `cmd_status` 的 `STATUS` 行，是用全部批次中已完成 fit 的 meta 算一致性（第 717–718 行）。我把 driver 的判斷原樣抄出來，用三份假的 status 文字測過：全部一致時寫 DONE；K2 自己一致但跨批次 `uniform=no` 時拒絕；239/240 時拒絕。shell 腳本沒有自動測試（見細節 2） | 已修正 |
| 次要 3：worker 可繞過開跑門檻 | 正式 run 的每次開跑都呼叫 `check_formal_gates`，包含 `--worker-id`；另外要求 `tests_sha` 等於目前檔案、兩種模式都用同一個 `tests_sha` 並且全部通過、real 模式的裝置是 cuda | 新測試 6g 用 stub 走 `cmd_train --worker-id`：正常的檔案會走到 worker；10 種損壞的檔案，直接呼叫門檻與走 worker 兩條路都被擋下。新變異 M18（worker 不檢查）、M19（不比 `tests_sha`）、M20（不查 cuda）、M24（不查各模式）全部被 6g 抓到 | 已修正 |
| 細節 1：沒有工作的 worker summary 檔名是空的 | 改用要求的批次或試跑階段命名 | 新試跑目錄只有 `worker_summary_short_w0.json`、`worker_summary_full_w0.json` | 已修正 |

### R2.2 變異測試（第 2 輪，全部重跑）

做法和第 1 輪相同：用 scratch 複製的 `gfl.py`、`gf_learning.py` 與 `37c4a42` 的測試檔，一次只改一處。由我自己的呼叫程式逐項執行 producer 的 16 項測試（8 項 synthetic、8 項 real；RTX 4090，cuda）。沒有改動的基準版本 16 項全部通過。

| 變異 | 抓到的測試 | 結果 |
|---|---|---|
| M01 保留早停 | 1s、4u、1、1u | 抓到 |
| M02a A10 用最後一輪 | 1s、1 | 抓到 |
| M02b A10 用停止那一輪 | 1s、4、1 | 抓到 |
| M03 A100 同值取最晚 | 4 | 抓到 |
| M04 ARANK 取 AUROC 最低 | 4 | 抓到 |
| M05 更新檢查在 51、101、… | 4、4u、1u | 抓到 |
| M06 25 % 時統計量用全部 train | 2 | 抓到 |
| M07 子集從 train 加 val 場景中抽 | 1u、2、2r、3f、5 | 抓到 |
| **M08 子集隨訓練 seed 改變（`Ctx`）** | 2r | **抓到（第 1 輪存活）** |
| M09 train 與 val 一起置換 | 5 | 抓到 |
| **M10 置換訓練的配對用真實標籤** | 3f | **抓到（第 1 輪存活）** |
| M11 候選權重存參照 | 1s、1 | 抓到 |
| **M12a 25 % 用全部 train（`Ctx`）** | 2r | **抓到（第 1 輪存活）** |
| M12b 未用列不設 NaN | 1u、2、2r、3f、5 | 抓到 |
| **M13 GF6 用 GF7 的欄位** | 1s、1 | **抓到（第 1 輪存活）** |
| M14 紀錄途中抽亂數 | 1 | 抓到 |
| **M15 一致性不看 GPU 型號** | 6u | **抓到（第 1 輪存活）** |
| M16 續跑不檢查 `code_sha` | 6s、6r | 抓到 |
| M17 更新檢查早一次 | 4u | 抓到 |
| M18（新）worker 跳過開跑門檻 | 6g | 抓到 |
| M19（新）門檻不比 `tests_sha` | 6g | 抓到 |
| M20（新）門檻不查 real 模式是 cuda | 6g | 抓到 |
| M21（新）`Ctx.labels` 快取鍵沒有 seed | 2r | 抓到 |
| M22（新）`Ctx.part` 不看子集 | 2r | 抓到 |
| M23（新）`Ctx.labels` 用完整 split | 2r | 抓到 |
| M24（新）門檻不查各模式的通過與 `tests_sha` | 6g | 抓到 |

結果：24 個變異（另有 M02、M12 各兩種寫法，共 26 個）全部被抓到，沒有存活。

### R2.3 重算（`gfl.py` 沒有改，重新跑一次確認）

- 試跑目錄已經從空目錄重跑過。我用第 1 輪自己的程式重算新的試跑檔案：兩個 100 輪 fit（GF7 100 %；GF4 25 % 子集 1）的四種候選、part、`subset_sha`、`y_fit_sha`、`n_val_pairs`（121）、ucheck、hist 的更新次數、`overfit_sign`，以及存檔候選權重的 sha1 與 validation AUROC，全部和第 1 輪相同。只有一處不同：我在 CPU 上自己算的 validation BCE，與 hist 差 4.2e-8（這次在 server D 的 CPU 上算，第 1 輪在 server B，CPU 不同造成）。AUROC 仍然逐位元相同。
- 子集 50 / 50、`splits.csv` 500 列、標籤 300 / 300、工作清單（540 / 240 / 720 / 960，沒有重複，批次之間不重疊）、真實標籤的 validation 配對（121、157、111、124、144）：全部和第 1 輪相同。`splits.csv`、`plan.json`、`timing.json` 與第 1 輪的檔案逐位元相同；`precheck.json` 只有時間、commit 與秒數不同。
- 2,460 個正式工作經過 `Ctx.for_job`：0 個不符。兩個置換短訓練（perm0 25 % fold 1 seed 2；perm2 100 % fold 3 seed 0）：`n_val_pairs` 224、256，等於我依置換標籤自己建的配對數（真實標籤 157、124）；validation AUROC 與 hist 逐位元相同。

### R2.4 同機回歸（RTX 4090，server D index 0；換兩個新格子）

| 格子 | `gf25_v1` | 本次 A10 | 權重 sha1 | 歷史前段 | val loss、初始 sha1、`y_fit_sha` | 逐次分數陣列位元組 sha1 |
|---|---|---|---|---|---|---|
| GF7 fold 3 seed 2 `lr0.0003_wd0.0001` | 最佳第 1 輪，共 11 輪 | 第 1 輪，第 11 輪停 | `3ce161b3…` 相同 | 11 輪逐位元相同 | 相同 | 相同 |
| GF6 fold 1 seed 0 `lr0.0003_wd0.01` | 最佳第 2 輪，共 12 輪 | 第 2 輪，第 12 輪停 | `3232c9fc…` 相同 | 12 輪逐位元相同 | 相同 | 相同 |

### R2.5 洩漏、規則與隱私

- 新測試 3f 只用 validation 配對的 episode；2r、6u、6g 不訓練模型。runner、driver 與新的試跑 log 都沒有任何 test 量（log 裡搜尋 test、auroc，0 個檔案）。
- `6e9746a` 之後被修改的既有檔案仍然只有 `PLAN_GF_LEARNING.md` 與 `STATUS.md`（協調者的檔案）。`37c4a42` 只改了本工作新增的三個檔案。
- 四個檔案：私有 pattern 檔 0 筆；沒有主機名、絕對路徑、使用者名稱、e-mail 或 GPU UUID（6u 裡的 GPU 型號名稱可以出現）。
- 正式 run 目錄只有 `plan.json`，正式訓練還沒有開始。

### R2.6 細節（不影響結果）

1. `code_dirty()`（`gf_learning.py` 第 131–133 行）只檢查 `gfl.py` 與 `gf_learning.py`，不檢查 `gf_learning_tests.py`。如果在鏡像裡用沒有提交的測試檔跑出 `unit_tests.json`，門檻仍會通過，因為它只比較 `tests_sha` 與目前的檔案。這不會改變 fit 的結果。目前的 `tests_sha` 等於已提交的檔案。
2. driver 的 DONE 判斷（shell）沒有自動測試。我用假的 status 文字測過，三種情況都正確（R2.1）。
3. commit `37c4a42` 的訊息裡，結尾的署名區塊出現了兩次。只影響外觀。

### R2.7 判定

**通過**：重大問題 0 項，第 1 輪的問題都已關閉。可以依計畫第 6 節開始正式訓練（driver 會先跑 precheck；開跑門檻要求目前的 `unit_tests.json`）。本輪沒有計算任何 test 指標，也沒有更動 producer 的檔案。
