# Gated fusion 補充實驗：結果的獨立查核（gf_results）

- 性質：凍結後追加的探索性補充（`docs/plan/PLAN_GATED_FUSION.md`）第 5 節步驟 7 的獨立結果查核。
- 查核對象：正式訓練 `gf25_v1`（540 個 fit 檔）與 commit `29f67fa` 的 `complementarity/results/gated_fusion/` 全部 14 個檔案。
- 方法：用我自己的程式在 server D 的 CPU 上重算（`nice -n 10`，`CUDA_VISIBLE_DEVICES` 為空）。程式與中間輸出只放在 scratch，不進 repo。沒有 import `gf_eval`。`comp.pairs` 只用了 `build_pairs(25)` 與 `boot_weights()`。另外只用到資料載入（`rq3_data.load_dataset`、`make_split`）、`v4_train.fit_labels_v4`（產生標籤）、`v3.oof`（第一階段分數），以及 `rq3_models.MonitorLSTM`（重建初始權重）。選模、OOF、配對值、重抽、百分位、判定、前向計算與雜湊都是我自己寫的。
- 原始 run 目錄與輸出目錄只讀，沒有改動任何檔案。
- 完成時間：2026-12-21 23:04（台北時間）。

## 1. 結論

**通過**：0 項重大，0 項次要，2 項小意見。所有數字都與我從原始 fit 檔重算的值一致：OOF 分數、配對值與 metrics、contrasts 逐位元相同；per_task 差 1.1e-16。判定也一致。

## 2. 查核項目與結果

### (a) 完整性與 meta

- `fits/` 下有 540 個 `.npz`、540 個 `.pt`，沒有缺檔，也沒有其他檔案。檔名與（標籤、組別、fold、seed、設定）的 540 個組合一一對應，meta 的鍵值與檔名一致。
- 以下欄位在 540 個 fit 中都只有一個值：
  - `config_sha` 47b3c9a4…，等於 `run.json`，也等於我用 `run.json` 的 settings 重算的 sha1。
  - `code_sha` c2a87bb8…、`runner_sha` 7f2df827…。
  - GPU 型號 RTX 4090、裝置 cuda、torch 2.10.0+cu128、commit `fc11153`。
  - `n_params` 970,753；`status` ok；`n_train/n_val/n_test` 1920/480/600。
- `slot_group`：GF4 是 M4，GF6 是 M6，GF7 是 M7。
- `keys_sha` 等於資料檔 keys 的 sha1。
- 標籤：我用 `fit_labels_v4` 產生 45 組（標籤、fold、seed）的標籤，自己算雜湊（NaN 換成 −1，轉 int8，取 sha1）。每組 12 個 fit 的 `y_fit_sha` 都等於我的值。perm、bern 的雜湊都與 true 不同。
- `part` 陣列：540 個都等於 `make_split` 的切分。
- 逐呼叫分數：540 個都是 (3000, 25) float32。NaN 恰好出現在呼叫序號 ≥ min(L, 25) 的位置，其餘的值都在 (0, 1) 之內。
- `history`：540 個的 `best_epoch` 都等於 validation 歷史的 argmin，`val_loss` 等於該值，`epochs_run` 等於歷史長度。
- `.pt`：540 個的 meta 都等於 npz 的 meta，`state_dict` 的 sha1（我自己的雜湊）都等於 `state_sha1`，`group` 也一致。
- `finished_at` 介於 22:38:57 與 22:45:34 之間，都早於正式評估開始的時間（22:51:52，`eval_log.txt` 記錄的分鐘是 22:51）。

### (b) 選模

- 規則：validation loss 最低者，同值時取設定名稱字典序最小者。我選出的 135 個模型與 `selected.csv` 一致，也與 `fits.csv` 的 `selected` 欄一致。
- 沒有同值的情況。最小差距是 9.6e-5。
- 每種設定被選中的次數與評估端報告的表相同。例如 true 之下，GF4 是 11/0/4/0，GF6 是 5/1/8/1，GF7 是 7/1/5/2。
- `selected.csv` 的四格 validation loss、`best_epoch`、`epochs_run`、gate 欄位，以及 `gate_stats.csv` 的 135 列，都與 meta 一致。

### (c) OOF 分數與配對值

- OOF 分數：每筆 episode 取「test 部分含有它」的那一折所選模型，在呼叫 0–24 的有效呼叫中取最大值。結果與 `oof_scores.csv.gz` 的 108,000 列相比，最大絕對差是 **0**（逐位元相同）。M4、M6、M7 的列取自 `v3.oof`，同樣是 0。
- 配對：815 對、151 個場景、10 個任務。檢查過的條件：失敗端確實失敗、成功端確實成功、兩端在同一場景、兩端都在 E、成功端至少執行到第 25 次呼叫。
- 配對值：1、在 1e-6 之內記 0.5、0。每個 seed 的配對值（30 欄）與 `by_pair.csv.gz` 相比，最大絕對差是 **0**。`pair_id`、`scene`、`f_row`、`s_row` 也一致。
- 平手（0.5）很少：每個（標籤、組別）的三個 seed 合計 0–3 個。

### (d) metrics.csv、contrasts.csv、判定與 tables_zh.md

- 計算方式：重抽權重用 `boot_weights()["init"]`（2,000 × 500）。每次重抽的統計量是 Σw·(場景內配對值總和) ÷ Σw·(場景內配對數)。百分位區間用我自己寫的線性內插（2.5%、97.5%）。沒有任何一次重抽出現 NaN。
- `metrics.csv` 12 列：點估計、上下界、三個 seed 的值與 sd（ddof 1）的最大絕對差都是 **0**。每列都是 815/151/10，role 也正確。
- `contrasts.csv` 14 列：差值先逐對相減（D4 也是逐對計算），最大絕對差是 **0**。每列都是 815/151/10。perm、bern 的列判讀欄寫「對照」，D1–D5 寫「僅描述」，這些列的條件欄都是空的。
- `per_task.csv` 10 列：最大絕對差 1.1e-16。
- 負對照，用未四捨五入的值，依第 7 節的寫法重算：

| 比較 | perm 兩組下界 | 水準條件 | perm 差值 [區間] | 差值條件 | 負對照 | true 差值 [區間] | 判讀 |
|---|---|---|---|---|---|---|---|
| C1 GF7 − GF6 | 0.47043、0.42221 | 成立 | 0.04540 [−0.00329, 0.09344] | 成立 | 成立 | 0.04765 [0.00407, 0.08725] | 高於 |
| C2 GF7 − GF4 | 0.47043、0.44835 | 成立 | 0.02638 [−0.02024, 0.07535] | 成立 | 成立 | −0.03272 [−0.07338, 0.00574] | 無法區分 |
| C3 GF6 − GF4 | 0.42221、0.44835 | 成立 | −0.01902 [−0.05895, 0.02505] | 成立 | 成立 | −0.08037 [−0.12027, −0.03902] | 低於 |

  （上表只是為了閱讀，把數字截到五位；判定用的是未四捨五入的值。）這些判定與 `contrasts.csv` 的 `level_ok`、`diff_ok`、`control_pass`、`reading_zh`、`reading_en` 一致，也與 `checks.json` 的 `controls`（差距 ≤ 1e-12）一致。
- bern 診斷：沒有任何一組的 perm 水準條件不成立，所以依規則不需要做，這與 `checks.json` 相同。僅供參考：三組的 bern 都會被記為「與真實成敗無關的偏高」。
- `tables_zh.md`：我把自己的值 ×100，四捨五入一次到一位小數，與表 1 的 18 格、表 2 的 14 列逐格比對，全部相同。沒有任何值落在四捨五入的邊界附近（距 .x5 不到 1e-6）。檔內有「凍結後追加的探索性補充」的狀態句。

### (e) 存下的分數確實來自存下的權重

- 我寫了自己的前向計算（numpy float64），直接對 `.pt` 的 state dict 逐步運算：
  1. 標準化。
  2. 線性投影。
  3. 兩個 gate：sigmoid(W·cat(zA, zP) + b)。
  4. 逐元素相乘，再串接 task one-hot 與 t/50，得到 267 維。
  5. LSTM（i、f、g、o 的順序）。
  6. 輸出層，再取 sigmoid。
- 各組的輸入：GF4 不讀任何影像，兩欄都是零向量。GF6 的兩個影像欄都餵第 0 次呼叫的影像。GF7 的第二欄餵當次呼叫的影像。
- 我重算了**全部 135 個入選模型**（true 45 個、perm 45 個、bern 45 個），每個都算全部 3,000 筆 episode 的逐呼叫分數。
- 與存下的 `percall` 相比，最大絕對差是 **3.9e-7**，只看 test 列是 2.7e-7。NaN 的位置在 135 個模型中都等於 L 的型樣。

### (f) 標準化統計的外洩檢查

- 範圍：fold 0 與 fold 3 的 true 入選模型，三組 × 三個 seed，共 18 個。
- `.pt` 中的緩衝值（GF4 是 A、P；GF6、GF7 是 A、P、V0、Vt）與我只用該折 **train** episode 的有效呼叫算出的平均與標準差（float64 計算後轉 float32，下限 1e-6）**逐位元相同**。GF6 的 Vt 欄用的是起點畫面的統計，GF7 的 Vt 欄用的是當下畫面的統計。
- 改用 train + validation，或全部 episode 計算時，結果與緩衝值不同：最大差距至少 0.0047（fold 0）與 0.0048（fold 3）。
- GF4 的影像緩衝值保持預設值（0 與 1）。

### (g) 訓練的完整性

- `epochs_run` 在 11–51 之間，沒有任何一次跑滿 100 個 epoch。540 個都符合 `best_epoch + 10 = 最後一個 epoch 的序號`（patience 10）。
- `seed_int` 都等於 1,000,003 ×（seed + 1）+ 1009 × fold + 25。
- `init_sha1` 涵蓋的範圍：它是 `set_stats` 之後整個 state dict 的雜湊，參數與標準化緩衝值都算在內。因為緩衝值不同，同一個（fold、seed）在 GF4、GF6、GF7 之間的 `init_sha1` 不同，這是預期的。在同一個（組別、fold、seed）之內，12 個 fit（3 種標籤 × 4 格設定）的 `init_sha1` 只有一個值。
- 初始權重重建：
  - 我用 `torch.manual_seed(seed_int)` 建了 `MonitorLSTM`（M7 欄位），再在後面接兩個 `nn.Linear(128, 64)`。把緩衝值換成訓練統計之後，所得雜湊在 15 個（fold、seed）× 3 組 × 3 種標籤的入選模型中都等於 meta 的 `init_sha1`。
  - 不計緩衝值時，三組的參數雜湊相同。
  - 原有參數與同一個 seed 的 `MonitorLSTM` 逐位元相同。
- GF4：540 個 meta 中，GF4 的 `unused_unchanged` 都是 true，`gate_changed` 與 `gate_stats` 都是 null。另外，45 個入選 GF4 模型的影像投影與 gate 權重都等於我重建的初始值。
- GF6、GF7：360 個 fit 的 `gate_changed` 兩支都是 true，`gate_stats` 的最小、平均、最大都落在 (0, 1) 之內。入選模型的 gate 權重都與我重建的初始值不同。
- `gate_stats.csv`（135 列，即入選模型）與 meta 一致。
- gate 統計重算：我用自己的前向計算，在 validation episode 的有效呼叫上重算了 4 個入選模型（true GF6 f0 s0、true GF7 f2 s1、perm GF7 f4 s2、bern GF6 f3 s1）的平均、最小、最大。與 meta 的最大差是 6.6e-8。gate 只用來檢查訓練，不是影像重要性的因果證據。

### (h) 第一階段的列

- 我用 `v3.oof` 自己算出 M4、M6、M7 在 c = 25 的同場景 AUROC，與 `official_table.csv` 的 A-25-wi-M4/M6/M7 相比，最大差距分別是 1.1e-16、1.1e-16、0。與 `metrics.csv` 的 phase1 列相比是 0。

### (i) 評估只執行一次

- `eval_log.txt` 只有兩行，同一次執行（commit `40ce400`，mode formal，參數 `--run gf25_v1 --require-complete`）：一行是「gate passed」，一行是「completed (2.0 s)」。沒有失敗或重跑的紀錄。
- server 上的 stdout 紀錄寫的是 22:51:52 開始、22:51:55 結束，exit 0。
- `gf_eval.py` 的 sha256：在 `40ce400`、`239fc49` 與 HEAD 都是 c534585c…43d1，等於 `manifest.json` 所記的值。
- `manifest.json` 所列 12 個檔案的 sha256 都等於 commit 中的檔案。server 輸出目錄的 14 個檔案與 commit 中的檔案逐位元相同。
- `fits.csv`：540 列，每一欄都與 meta 一致；`selected` 欄與我的選模一致。總訓練時間 1092.7429 秒，等於 meta 的總和。

### (j) 事件順序

- 計畫 `95870dd`（21:48）早於任何 gated-fusion 程式（`32a583b` 22:04、`8b38e6c` 22:05）。
- 訓練用的 commit 是 `fc11153`（22:37:40），訓練在 22:38:49 開始：
  - `gf.py` 在 `8b38e6c`、`da0ad50`、`fc11153` 的 sha256 都是 c2a87bb8…，等於 meta 的 `code_sha`，表示從 `8b38e6c` 之後沒有改過。
  - `gf_run.py` 在 `da0ad50` 與 `fc11153` 都是 7f2df827…，等於 meta 的 `runner_sha`。
- 訓練在 22:45:43 結束，早於評估（22:51:52）。
- 我找過 test 指標是否提前計算：
  - run 的 9 個 log 檔中沒有 AUROC、ROC 或配對值一類的字。log 只有 validation loss 與 epoch。
  - 22:38 到 22:52 之間，`audit_tmp` 下被寫入的只有正式評估的 stdout 檔，`out/gated_fusion/gf25_v1` 下只有 22:38 的 `precheck.json`（開工前檢查）與 22:51 的評估輸出。
  - 先前的查核 scratch（gftrain、gfexamtrain、gfexameval 等）都在訓練開始之前。
  - 沒有發現任何在評估之前計算的 test 指標。

### (k) 既有檔案沒有改動與隱私

- `git diff 5e523b9 -- audit/results` 是空的。
- `git diff 5e523b9 --stat -- complementarity/results` 只有新資料夾 `gated_fusion/` 的 14 個檔案。
- `5e523b9` 已存在的檔案中，被修改的只有 `docs/archive/README.md`（`2b60914`，加了兩列封存 PDF 的索引與說明）。`complementarity/src`、`scripts`、`tools` 下既有的檔案都沒有改，gated-fusion 的程式都是新增的檔案。
- 隱私掃描的範圍：`results/gated_fusion/` 的 14 個檔案（.gz 解壓後）、六個 gated-fusion 程式、計畫與兩份查核紀錄。掃描的字：hosts.env 的主機名、NAS 路徑、使用者名稱、本機名稱、`/home/`、`/mnt/`、`/nas`、e-mail、GPU UUID 與 MAC 型樣。唯一的命中是 `gf_eval.py` 掃描程式本身的字串 `"/home/"`，以及 `gf_code_eval.md` 引用這個字串的地方，都不是私人資訊。

## 3. 小意見（不影響數字或判讀）

1. 評估端回報的 deviation 寫 `29f67fa` 沒有用 `commit_trailer.txt` 的內容，這與實際情況不符。`sync.sh` 會自動附上該檔的內容，所以 `29f67fa` 的訊息裡兩組 trailer 都有：一組是評估者手寫的，另一組是檔案的內容。commit 內容不受影響。
2. 解讀時值得寫明（不是錯誤）：
   - C1 在 perm 之下的差值區間下界是 −0.0033，只比 0 低一點點。負對照照規則成立，但 perm 只有一組標籤，第 7 節已經把這一點列為限制。
   - bern GF4 的下界是 0.5049，高於 0.5。bern 只供診斷，而且沒有任何 perm 水準條件不成立，所以不觸發排查。

## 4. 我重算的主要數字（AUROC ×100，四捨五入一次，[95% 區間]）

- true：GF4 71.9 [67.4, 76.0]；GF6 63.8 [59.5, 68.2]；GF7 68.6 [63.9, 73.0]。
- perm：GF4 48.1 [44.8, 51.5]；GF6 46.2 [42.2, 50.1]；GF7 50.7 [47.0, 54.7]。
- bern：GF4 53.9 [50.5, 57.4]；GF6 52.9 [49.2, 56.4]；GF7 52.5 [48.9, 56.2]。
- C1 = 4.8 [0.4, 8.7]，高於；C2 = −3.3 [−7.3, 0.6]，無法區分；C3 = −8.0 [−12.0, −3.9]，低於。三項的負對照都成立。
- perm 之下：C1 4.5 [−0.3, 9.3]、C2 2.6 [−2.0, 7.5]、C3 −1.9 [−5.9, 2.5]。
- D1 −1.0 [−5.3, 3.0]、D2 2.2 [0.2, 4.1]、D3 0.7 [−1.9, 3.3]、D4 1.5 [−1.6, 4.6]、D5 2.3 [0.5, 4.1]。D1–D5 僅描述，不配判讀字。

以上全部是凍結後追加的探索性補充，不與 E1、E2 合併下結論，V4 的判定不變。C1 為「高於」只支持「在這個 gate 模型下，更新影像比重複初始影像更有幫助」；要主張勝過無影像的版本須看 C2，而 C2 無法區分。
