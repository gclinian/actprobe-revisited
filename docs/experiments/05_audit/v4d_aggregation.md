# 查核紀錄：V4 診斷 A（E1 的評分聚合）

- 查核者：aggexam（獨立查核，未參與產出）
- 對象：計畫 [`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 3 節；commit `e1df1b9`（程式）、`d5cb020`（結果與說明文件）
- 性質：被查核的內容全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出。本查核不改變 V4 的任何判定；G(Hybrid)、I、Δ7 仍暫不判定。
- 寫定時間：2026-12-20 15:59（台北時間）
- **結論：通過（0 個 major，2 個 minor，2 個 nit）。**

## 1. 查了什麼、怎麼查

1. **獨立重算。** 自己寫了一支程式（scratch，不 commit），不 import `comp.v4_diag`，也不用產出者的程式碼；只用 `comp.pairs.boot_weights()` 取正式的重抽權重。在 server A 以 CPU 執行（不需要 GPU）。內容：
   - 配對：讀 E1 正式評估的 `audit/results/final_1223_v4/e1/by_pair.csv.gz`（815 對），逐對確認 `pair_id` 的兩個 key 等於 `dataset.npz` 中 `f_row`、`s_row` 的 key；151 個場景、10 個任務。
   - 選模：直接列出模型目錄中每個 (arm, 標籤, 組別, fold, seed) 的 4 個設定檔，讀 meta 的 `val_loss`，取最低者（同值依名稱）。180 個選擇中沒有任何同值。真實標籤的 BCE 欄讀 `rq3/runs/main/models` 的 `lstm-<組別>-c25-*` 檔；置換與 Bernoulli 標籤的 BCE 欄讀 `v4/e1/models` 的 `bce0-*` 檔。
   - OOF：每筆 episode 只取 `part == 2`（test）的那個 fold 的逐次風險，確認每個 seed 下每筆 episode 恰好被填一次。
   - 聚合：max = call 0..24 的最大值；last = 第 24 次（index 24）；mean = call 0..24 的平均；last5 = call 20..24（index 20–24）的平均。815 對的 777 筆 episode 在 12 組 OOF 矩陣中前 25 次都是有限值，`L` 與 `n_calls` 都 ≥ 25，所以這裡不需要處理 NaN。
   - 配對值：失敗端 − 成功端 > 1e-6 計 1，|差| ≤ 1e-6 計 0.5，其餘 0；每個 seed 各算，三個 seed 平均後再對配對平均；差值量（G、I、Δ4、Δ7）在 seed 平均後的配對值上逐對相減。區間：`W @ bincount(場景, 配對值) / W @ bincount(場景)`，取 2.5、97.5 百分位；重抽標準誤 ddof 1。
   - 各折的值：以 `dataset.npz` 的 `fold`（失敗端與成功端的 fold 相同，已確認）分組。
   - 逐次分數的變化：每個 seed 內，對失敗端 408 筆、成功端 369 筆不同的 episode 算 25 次的標準差（ddof 0）、max − mean、第一次達到最大值的呼叫（argmax）、其平均與中位數、峰值在 call 0 與在 call ≥ 20 的比例，再對 3 個 seed 平均；總呼叫數取 `n_calls`。配對比較：標準差逐對比較（完全相同計 0.5），seed 平均後對 815 對平均，區間同上。
2. **逐數比對。** 用本機 Python（標準函式庫）把上面的值與 `aggregation.csv`（108 列：value、lo95、hi95、三個 points 欄、seed0–seed2、reading 欄）、`aggregation/estimates_detail.csv`（boot_se、fold0–fold4）、`aggregation/by_pair.csv.gz`（144 個逐對逐 seed 欄）、`aggregation/selected.csv`、`aggregation/variation.csv`（36 列全部欄位）、`aggregation/conditions.json` 與 `table_e1.csv` 的 27 列逐一比對；再與 `aggregation.md` 的每一張表、每一句描述比對。
3. **程式逐行閱讀。** `comp/v4_diag.py` 與 `scripts/v4_diag_aggregation.py` 全文（見第 3 節）。
4. **既有檔案。** `git diff --name-status a829862 HEAD` 中沒有任何修改（M）或刪除（D），全部是新增；`e1df1b9` 只新增 2 個程式檔，`d5cb020` 只新增 10 個結果與說明檔。`d5cb020` 之後本軌的檔案沒有再被改動。
5. **隱私。** 以 `hosts.env` 的主機名稱、共用磁碟路徑、使用者名稱、`/home/`、`/mnt/`、`@`、GPU 編號字樣搜尋本軌的 12 個 tracked 檔案（含 `by_pair.csv.gz` 解壓後的內容）與 2 則 commit 訊息：沒有私人識別資訊（命中的只有 `median` 這個字，以及 commit 訊息結尾的固定署名行）。`reinfer_check.json` 只記錄 GPU 型號，沒有主機或卡的識別碼。

## 2. 數字比對的結果

| 項目 | 結果 |
|---|---|
| `table_e1.csv` 的 27 列（9 個主列、9 個 PERM、9 個 BERN；max） | value、lo95、hi95 最大差 2.8e−17（0–1 尺度；來自我自己的計算順序），門檻 1e−12 以內 |
| `aggregation.csv` 的 108 列 | value、lo95、hi95 最大差 2.8e−17；seed0–seed2 最大差 0；`value_pts`、`lo_pts`、`hi_pts` 進位後全部相同；`reading` 欄全部是空的 |
| `estimates_detail.csv` | boot_se 最大差 6.9e−18；108 列 × 5 折的值最大差 0（每折的配對數 170、96、143、196、210） |
| `by_pair.csv.gz` | 144 欄全部逐位元相同；`pair_id` 順序與 `test_fold` 一致 |
| 選出的設定 | 180 個 (arm, 標籤, 組別, fold, seed) 與 `aggregation/selected.csv` 完全相同；非 stored 的部分與 E1 的 `selected.csv` 完全相同 |
| `variation.csv` | 24 列描述 + 12 列配對比較，全部欄位最大差 0 |
| 條件 (a)–(d)（置換標籤，四種聚合） | 由我的區間重新判斷，與 `conditions.json` 及文件第 3.2 節的表一致 |

主要的數字（points，95% 區間；我的值，與結果檔一致）：

- 置換標籤的 I：max −7.0 [−12.7, −1.2]，三個 seed −5.5、−7.2、−8.3；last +1.3 [−3.9, +6.7]，+5.6、−6.3、+4.7；mean −1.8 [−7.0, +3.3]，+4.5、−9.0、−0.8；last5 +0.8 [−4.5, +6.0]，+10.4、−8.9、+1.0。
- 置換標籤的 G(Hybrid)：max −6.2 [−11.2, −1.1]；last +1.1 [−4.5, +6.9]；mean −1.8 [−6.7, +3.8]；last5 +2.3 [−3.1, +8.0]。
- 置換標籤的 Hybrid M7：max 46.5 [42.9, 50.0]；last 58.0 [53.7, 62.3]；mean 53.6 [50.0, 57.3]；last5 57.3 [53.1, 61.4]。λ = 0 的 M7：50.9 [47.2, 54.4]、56.1 [52.0, 60.3]、53.9 [49.8, 58.2]、57.7 [53.8, 61.6]。
- 真實標籤的 I（V4 暫不判定）：max +1.0 [−2.8, +5.2]；last +2.7 [−0.6, +6.0]；mean +2.6 [−0.4, +6.1]；last5 +4.7 [+0.8, +8.3]。
- 真實標籤的 Δ7（V4 暫不判定）：max +1.9 [−0.8, +4.5]；last +0.2 [−1.8, +2.2]；mean −1.0 [−3.0, +1.2]；last5 +0.04 [−2.1, +2.2]。
- 變化表的抽查（六格以上，實際是全部）：hybrid true M4 失敗端標準差 0.184、成功端 0.143；bce0 perm M7 失敗端 0.028；stored true M7 成功端峰值在 call 0 的比例 0.192；hybrid perm M7 配對比例 0.444 [0.407, 0.480]（seed 0.458、0.432、0.442）；stored true M7 配對比例 0.564 [0.516, 0.611]；成功端總呼叫數平均 32.97、中位數 31，失敗端全部 50。

文件中第 5 節的範圍描述（例如真實標籤下 last、mean、last5 的 AUROC 70.3–76.4、max 下 66.4–70.4；置換標籤的 53.6–58.0 與 46.5–52.7；標準差 0.027–0.061；配對比例 0.441–0.516）都由我的值核對過，正確。

## 3. 程式閱讀

- `agg_last`：取窗內最後一個有效呼叫，對 25 次都有的 episode 就是 index 24。`take_along_axis` 假設有效呼叫是連續的前綴；存檔的 `percall` 超過長度才是 NaN，所以成立。`agg_last5` 是 index 20–24，少於 21 次時為 NaN（docstring 已寫明）。`agg_mean` 用 `nanmean`。這些 NaN 規則在 815 對上都不起作用（已確認全部有限）。
- `agg_max` 用既有的 `RT.running_max_at`，與原 E1 指標相同。
- 容差：`CP.compare_scores(..., 1e-6)`，與 E1 相同；變化的配對比較用 0（完全相同計 0.5），與文件所寫一致。
- BCE 欄：`bce="stored"` 時真實標籤用 `rq3/runs/main/models` 的既有模型，置換與 Bernoulli 用同目錄的 `bce0`，符合計畫第 3 節步驟 2。
- 各折：以 `d.fold` 分組，並 assert 兩端 fold 相同；`load_oof_percall` 以 `part == PART_TEST` 填入並檢查每筆只填一次。
- 條件 (a)–(d)：(a) 兩個 Hybrid 的下界 ≤ 0.5；(b) G(Hybrid) 含 0；(c) I 含 0；(d) Δ4、Δ7 各自含 0，與 `PLAN_1223_V4.md` 第 3.5 節一致。
- 重現檢查在寫出任何新數字之前執行，不通過就停止（`sys.exit`），符合計畫第 3 節步驟 1。
- 計算順序：先對 seed 平均再相減，與 E1 相同；逐 seed 的值是逐 seed 相減後平均，兩者在線性上等價。

## 4. 文件的檢查

- 開頭與第 5 節都寫明事後、探索性、只作描述，原 V4 判定不變；max 標明為原指標；沒有以任何聚合取代原指標，也沒有拿置換標籤的 I 校正真實標籤的 I。
- G(Hybrid)、I、Δ7 在真實標籤的表中標「V4 暫不判定」，全文對這三個量沒有讀法用詞（高於、低於、無法區分）或效果動詞；沒有「相同」或「Vision 無用」。條件表中的「不高於」是計畫條件 (a) 的原文。
- 沒有下「結果對聚合方式敏感」等標籤，並寫明要等第 4.5 節的重複置換，符合計畫第 3 節步驟 4；也寫明訓練用了最大 logit（已在 `comp/v4_train.py` 第 249 行確認 Ranking 項取遮罩後的最大 logit）。
- 第 6 節列出的與計畫的差異（峰值在 call ≥ 20、episode 以不同筆計、三種標籤都列 seed）都與程式一致。

## 5. 發現

### Major

無。

### Minor

1. **`aggregation.csv` 的 points 欄寫成 17 位有效數字。** `to_csv(float_format="%.17g")` 讓 `value_pts`、`lo_pts`、`hi_pts` 出現 `70.400000000000006`、`69.599999999999994` 這類字串，而 `table_e1.csv` 是 `69.6`。值本身正確（進位後與我的值全部相同），但讀檔的人會看到不像進位後的數字。軌 R 在 `4adb2b9` 為同樣的問題改用預設的 round-trip 格式；本軌可以照做（只改寫出格式，值不變）。
2. **重新推論的 GPU 位置沒有直接看到。** 常設規則要求以 `nvidia-smi` 確認程序在指定的 index 上。產出者在程序結束後才查，只看到 index 0 沒有程序；位置的證據是 `CUDA_VISIBLE_DEVICES=1`、`reinfer_check.json` 的 GPU 型號與 8 個 checkpoint 逐位元一致。產出者在文件與回報中照實寫明這一點，這不影響任何數字（`aggregate` 是 CPU 執行，重新推論只是抽查），但程序面的確認沒有完成。之後的 GPU 工作應在程序執行期間確認。

### Nit

1. 文件第 5 節第一點「每個模型在這三種聚合下的點估計都比 max 下大」只比較點估計，沒有附區間；這是描述，不涉及暫不判定的量，但可以改成直接列出數字，避免被讀成判讀。
2. `docs/experiments/12_v4_diagnostics/` 還沒有索引指向 `aggregation.md`（產出者已列為未完成）。

## 6. 結論

**通過（0 個 major）。** 108 列結果、逐折值、逐對值、選模、變化表與條件表都由獨立程式重算並一致；`table_e1.csv` 的 27 列以 max 重現；既有檔案沒有改動；沒有私人識別資訊；文件只作描述，沒有對暫不判定的量加讀法。V4 的判定不變。

我的 scratch 程式與輸出在 server 的 `audit_tmp/aggexam/` 與本機 scratch 的 `v4d/aggexam/`，不是結果檔。
