# E2：外部的 Multimodal Failure Detector（ReAP，官方程式的改寫）

## 0. 狀態

- **探索性（exploratory）。** E2 是第四階段（V4）的追加實驗，在看過 Mid（c = 25）的結果之後才提出，重用同一批 rollout，只做 c = 25。設定寫在 [`PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md) 第 2、4.2、4.3 節；ReAP 改寫的操作定義寫在 [`external_method.md`](external_method.md) 第 8 節，在試跑之前（14:43，commit `4d1f30b`）、也在任何 test 分數之前寫定。先前各階段的結果、文件與判讀都不因 E2 而改變。
- **這是官方程式的改寫（adaptation of the official code），不是原樣重跑，也不是重作。** 模型、兩階段的訓練目標、訓練迴圈、checkpoint 選擇與 calibration 都是官方程式本身（https://github.com/jerryliujy/ReAP ，commit `8cabd01d2babab61787b251cc9f80768d4e1879e`，MIT；沒有複製進這個 repo，也沒有修改其中任何檔案）。與原方法的差異全部列在第 6 節。
- **只能比較整套方法。** ReAP 內部沒有不含影像的對照，所以它與 M4 的差額不能歸因於影像（Vision）；它與 M7 的差額也不能歸因於任何單一因素。依 PLAN 第 4.3 節，E2 沒有主要量，不與 E1 合併下結論。
- 寫定時間：2026-12-19 23:44（台北時間）。全部 15 個 fold × seed 的訓練在 23:17 完成，外洩檢查的訓練在 23:24 完成，都早於 12/21 06:00 的期限；test 分數在 23:27 之後才計算。

## 1. 結果

ReAP 的同場景 AUROC 是 71.1 [66.8, 75.1]，高於 0.5。ReAP − M4 是 +1.6 [−2.6, +5.6]，無法區分；ReAP − M7 是 +4.7 [+0.3, +9.2]，高於 0。數字是 AUROC × 100（points），方括號是 95% 區間；c = 25，同一組 815 對（151 個場景、10 個任務），3 個 training seed 的平均。

| id | 量 | points [95% 區間] | 讀法（PLAN 第 2 節） |
|---|---|---|---|
| `V4-E2-REAP` | ReAP 的同場景 AUROC（seed 0、1、2 平均） | 71.1 [66.8, 75.1] | 高於 0.5 |
| `V4-E2-REAPmM4` | ReAP − M4（整套方法的比較） | +1.6 [−2.6, +5.6] | 無法區分 |
| `V4-E2-REAPmM7` | ReAP − M7（整套方法的比較） | +4.7 [+0.3, +9.2] | 高於 0 |
| `V4-E2-REF-M4` | M4（既有的 OOF 分數，對照 `A-25-wi-M4`） | 69.6 [64.9, 74.0] | 高於 0.5 |
| `V4-E2-REF-M7` | M7（既有的 OOF 分數，對照 `A-25-wi-M7`） | 66.4 [61.6, 71.0] | 高於 0.5 |
| `V4-E2-REAP-S0` | ReAP，只用 seed 0（描述） | 70.9 [65.4, 75.9] | 高於 0.5 |
| `V4-E2-REAP-S1` | ReAP，只用 seed 1（描述） | 72.0 [67.2, 76.7] | 高於 0.5 |
| `V4-E2-REAP-S2` | ReAP，只用 seed 2（描述） | 70.4 [65.0, 75.4] | 高於 0.5 |
| `V4-E2-PERM-F0S0` | 外洩檢查：任務內置換標籤重訓的 ReAP（fold 0、seed 0；fold 0 的 170 對） | 30.0 [16.5, 43.4] | 低於 0.5（只作描述，第 4 節） |
| `V4-E2-TRUE-F0S0` | 同一個 170 對上，真實標籤的 ReAP（fold 0、seed 0） | 70.6 [55.6, 83.3] | 高於 0.5（只作描述） |

- 來源：[`audit/results/final_1223_v4/e2/table_e2.csv`](../../../audit/results/final_1223_v4/e2/table_e2.csv)（欄位與 `audit/results/final_1223_v3/main_table.csv` 相同，id 都以 `V4-E2-` 開頭）；逐對的值在 `by_pair.csv.gz`（欄 `ReAP.s0..s2`、`M4.s0..s2`、`M7.s0..s2`）與 `perm/by_pair_f0.csv.gz`。points 由未進位的值進位一次。
- 區間：`comp.pairs.boot_weights()`，在各任務內以場景為單位重抽 2,000 次（seed 20261118，[init]），95% percentile。差值在同一組配對、同一組重抽上逐次計算。
- 每對的值：失敗端的 episode 分數 > 成功端 + 1e-6 計 1，|差| ≤ 1e-6 計 0.5，其餘計 0；每個 seed 分別計算，先對 seed 平均，再對配對平均。M4、M7 用既有的 OOF 分數 `comp.v3.oof('M4' | 'M7', 25)`，也是 3 個 seed 的平均。
- 補充（不是事先指定的區間，只列出）：以任務為單位重抽（[task]）時，ReAP − M7 的區間是 [+0.8, +9.7]，ReAP − M4 是 [−3.4, +7.9]（`estimates.csv` 的 `task_lo95`、`task_hi95`）。

## 2. 讀法

只用 PLAN 第 2 節的用詞：

- ReAP 的同場景 AUROC **高於** 0.5。
- ReAP 與 M4 **無法區分**。
- ReAP **高於** M7：區間下界 +0.3 points 高於 0。

可以說與不能說的話：

- 在同任務、同初始場景、同一個觀察時間（c = 25）下，這個改寫的 ReAP 整套方法的排序表現高於 M7；與只讀動作與本體狀態的 M4 無法區分。
- 這是整套方法之間的比較。ReAP 與 M7 的差別不只是怎麼整合影像：影像編碼器（DINOv2-L 的逐 patch token 對 DINOv3 ViT-B/16 的 CLS 與 patch-mean）、讀取的欄位（ReAP 讀兩個鏡頭的畫面與當次 chunk 的前 10 步，不讀本體狀態、任務編號，也沒有跨呼叫的記憶；M7 是讀整段序列的 LSTM）、訓練目標（ReAP 用含 episode 長度的 progress 目標與 class-balanced BCE，M7 用 BCE）、選模（官方的 validation bTWA 對 validation BCE）都不同。所以 ReAP − M7 高於 0 **不能**歸因於「更好地整合影像」，也不能歸因於其中任何一項。
- ReAP 沒有不含影像的內部對照，ReAP − M4 的差額（無法區分）不能用來說明影像有沒有額外效益。
- 不能寫「Vision 無用」；ReAP 與 M4 無法區分，也不能寫成「相同」。
- 這三個量都沒有做多重比較的校正；ReAP − M7 的下界只比 0 高 0.3 points。
- V3 的答案（自然輸入的 M7 − M4 沒有確立）是 LSTM 在 BCE 之下的結論，E2 不更動它。E2 的結果與 E1 並列，不合併。

## 3. 跑了什麼、在哪裡、多久

- **定義**：完全依 `external_method.md` 第 8 節（沒有任何更動）。每次 Policy 呼叫一個樣本，只用前 25 次呼叫；兩個 stage 各 10,000 步，有效 batch 64，官方的超參數；每 2,000 步依官方的 validation bTWA 選 checkpoint；E2 的 episode 分數是 stage-2 predictor 的 sigmoid 在 call 0..24 的 running max。
- **訓練**：5 折 × 3 個 training seed（0、1、2），共 15 次，每次都完成兩個 stage（`fits.csv` 的 `finished`）。fold 0、seed 0 就是試跑（`external_method.md` 第 9 節）；其餘 14 次在 16:39 開始，以 tmux 依序取工作（先做 seed 0 的四折，再做 seed 1、2）。
- **機器**（`fits.csv` 的 `server`、`gpu` 欄，GPU 型號由訓練程式自己記錄）：

| server | GPU | 次數 | 每次（兩個 stage 合計） | (fold, seed) |
|---|---|---|---|---|
| A | RTX 5090 | 6 | 3,314–3,579 s | (2,0)、(4,0)、(2,1)、(4,1)、(1,2)、(3,2) |
| C | RTX 4090（與他人的工作共用） | 4 | 5,906–6,069 s | (3,0)、(1,1)、(0,2)、(4,2) |
| D | RTX 4090 | 5 | 4,799–4,887 s | (0,0)（試跑）、(1,0)、(0,1)、(3,1)、(2,2) |

- 合計 68,890 s（約 19.1 GPU 小時）。每次都用一張 GPU、`CUDA_VISIBLE_DEVICES=0`、`nice -n 10`；沒有用 RTX 3090（保留給 E1）與被排除的那張 GPU。server A、C、D 各只有一張 GPU；第一批工作與外洩檢查、評分啟動後都以 nvidia-smi 確認行程在那張 GPU 上。
- **選出的 checkpoint**（`fits.csv` 的 `selected_step`；與 validation 紀錄中 bTWA 最高的一步一致）：detector 是 2,000 步 5 次、4,000 步 2 次、6,000 步 3 次、8,000 步 4 次、10,000 步 1 次；predictor 是 2,000 步 4 次、4,000 步 1 次、6,000 步 2 次、8,000 步 2 次、10,000 步 6 次。每一次的 5 個 validation 值都在 `fits.csv`。
- **Test 評分**：全部訓練（包括外洩檢查）完成之後，23:27 開始。folds 0–2 在 server A（RTX 5090）上，每個 fold × seed 58–59 s；folds 3–4 與外洩檢查在 server D（RTX 4090）上，每個 82–83 s（`scores/timing.jsonl`、`perm/timing.jsonl`）。之後在 CPU 上執行 `v4_reap_eval.py`。
- **磁碟**：E2 的寫入區最多約 38 GB（上限 60 GB）。全部完成後刪除了 21.5 GB 的畫面快取與其他快取（`$COMP_WORK/v4/e2/cache`）；模型、官方程式與 DINOv2-L 留在 server 上（約 16 GB）。

## 4. 檢查（[`checks.md`](../../../audit/results/final_1223_v4/e2/checks.md)、`checks.json`）

| 檢查 | 結果 |
|---|---|
| Test 場景不參與訓練、checkpoint 選擇與 calibration | 通過。五折的 train、calibration、validation 切分檔都沒有該折 test fold 的 episode 或場景；train、test 與 `rq3_data.make_split` 相同；calibration 只含成功的 episode。訓練時轉接程式與官方程式另有斷言（`external_method.md` 第 9.3 節），15 次訓練的兩個 stage 都完成（`final.pt` 存在；佇列執行的 14 次 return code 都是 0）。 |
| 推論只用當次呼叫的畫面與當次計畫的動作 | 由程式碼確認（`external_method.md` 第 9.3 節）；評分程式斷言樣本中沒有未來畫面。 |
| 815 對都有分數 | 通過：815 對、151 個場景、10 個任務都有 3 個 seed 的分數，沒有缺少的配對，所以不需要在子集上重算 M4、M7。 |
| M4、M7 的既有數字重現 | 通過：`A-25-wi-M4`、`A-25-wi-M7`、`A-25-wi-M7mM4` 的點估計與區間上下界最大差 1.11e-16（門檻 1e-9）。 |
| 外洩檢查（PLAN 第 4.3 節；fold 0、seed 0，任務內置換標籤，只作描述） | 已做，見下。 |

**外洩檢查。** 依 16:43 寫進 PLAN 第 8 節的做法（早於任何 test 分數）：fold 0、seed 0 的標籤在 train 與 validation 各自於任務內打亂（`comp.v4_train.fit_labels_v4(d, sp, 'perm', 0)`，與 E1 第 3.5 節相同），其餘與第 8 節完全相同，重新訓練兩個 stage（server D 的 RTX 4090，22:05–23:24，4,778 s），再用真實標籤在 fold 0 的 test 場景上評估。只能用 815 對中場景屬於 fold 0 的 170 對（30 個場景、7 個任務）。

- 置換標籤的 ReAP 是 30.0 [16.5, 43.4]，**低於** 0.5；同一組 170 對上，真實標籤的 ReAP（fold 0、seed 0）是 70.6 [55.6, 83.3]，高於 0.5（`V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0`）。
- 沒有出現「置換標籤之後仍高於 0.5」的情形，所以這項檢查**沒有看到 test 成敗經由流程外洩、使分數偏高的跡象**。
- 但置換標籤的模型**也不在隨機水準**，而是低於 0.5。一個可能的原因（**沒有檢驗**）：官方的訓練目標用真正的 episode 長度，而長度沒有被置換。fold 0 的 train 中，588 筆失敗的 episode 都跑到 50 次呼叫，1,332 筆成功的 episode 的呼叫數中位數是 25（15–50；`checks.json` 的 `train_f0_n_calls_by_true_outcome`）。置換後被標為失敗的真成功 episode，第 k 次呼叫的目標是 k / (n_calls − 1)，比真失敗 episode 的 k / 49 大，所以「看起來像成功」的畫面會學到較高的風險，方向與這個結果一致。（2026-12-20 補充：事後、沒有重訓的描述見第 10 節。訓練目標確實如此，但已存的分數沒有呈現這個原因所預測的樣子，所以這個猜測沒有得到支持，原因仍然不知道。）
- 這也表示：真實標籤的 ReAP 的訓練目標除了成敗，還帶有 episode 長度的資訊；這是官方訓練目標的一部分（PLAN 第 4.2 節允許「最終成敗與 episode 的長度」），所以包含在整套方法的比較之中。
- 這項檢查只有一折、一個 seed、一次置換；區間只反映場景的重抽，不含置換本身與訓練的變異。

## 5. 限制

- 整套方法的比較（第 2 節）：ReAP 與 M4、M7 在編碼器、欄位、架構、訓練目標與選模上都不同，差額不能歸因於影像或任何單一因素。
- 改寫：取樣密度只有原方法的十分之一（每次 Policy 呼叫一個樣本），只用前 25 次呼叫，畫面是未壓縮的重現畫面而不是 mp4；這些對 ReAP 表現的影響無法事先知道，也沒有另外量測。
- Stage 1 的 detector 有過度擬合的跡象：15 次訓練中，detector 的 validation 損失在 10,000 步都高於 2,000 步，其中 14 次在 2,000 步最低（例如試跑從 0.643 升到 1.482；`fits.csv` 的 `val_loss_*`）。官方的 bTWA 選模在不同 run 選了不同的步數（第 3 節）。這只是描述；依規則不因此更改任何設定。
- 訓練用了兩種 GPU（RTX 4090 與 RTX 5090），test 評分也有 9 個 fold × seed 在與訓練不同型號的 GPU 上執行：folds 0–2 在 RTX 5090 上評分，其中 (0,0)、(0,1)、(0,2)、(1,0)、(1,1)、(2,2) 在 RTX 4090 上訓練；folds 3–4 在 RTX 4090 上評分，其中 (3,2)、(4,0)、(4,1) 在 RTX 5090 上訓練。PLAN 第 2 節「同一型號的 GPU」的規定是針對 LSTM 的訓練；E2 的數值可能因裝置而有小差異。
  - 裝置效應的量測（2026-12-20 補充，來源：查核紀錄 [`v4_e2.md`](../05_audit/v4_e2.md) 第 3 節）：查核者用自己的推論路徑與存檔的 `best.pt` 重新評分。在與當初評分**相同型號**的 GPU 上，fold 0、seed 0（RTX 5090）與 fold 3、seed 0（RTX 4090）的逐次分數都與存檔**逐位元相同**。把 fold 0、seed 0 改在**另一個型號**（RTX 4090）上評分時，逐次分數最大差 0.026，600 筆 episode 分數中 598 筆差 > 1e-6；fold 0 的 170 對中，seed 0 有 1 對的配對值改變。若以這組分數取代存檔，ReAP、ReAP − M4、ReAP − M7 的點估計與區間只差約 0.1 points 以內（查核紀錄第 3 節列出未進位的值），**三個讀法都不變**。這只是一個 fold × seed 的敏感度描述；其餘 8 個在不同型號上評分的 (fold, seed) 沒有量測。正式的數字仍是存檔的分數。
- 軟體版本與官方指定的不同（Python 3.12、torch 2.10.0、transformers 5.22.2 對 3.11、2.7.0、4.57.3）。
- M4、M7 用的是既有的 OOF 分數（RTX 3090 上訓練）；ReAP 的 3 個 seed 與 M4、M7 的 3 個 seed 沒有對應關係，各自平均。
- 外洩檢查的限制見第 4 節；它不是 E1 那種有正式條件的置換控制，只作描述。

## 6. 與原方法的差異（全部屬於「官方程式的改寫」；`external_method.md` 第 8.10 節）

1. 每次 Policy 呼叫一個樣本（每 10 個 env step），不是每個 env step；只有前 25 次呼叫。動作是當次 chunk 實際執行的前 10 步（H = 10），未來的觀察是下一次呼叫的畫面。
2. 畫面來自我們重現的未壓縮畫面（先用官方的 `_resize_pad` 存成 224 × 224 的快取；官方前處理之後與原畫面逐位元相同），資料由我們的 `AdapterDataModule` 送進官方程式，取代官方的 LeRobot loader。
3. 第 24 次呼叫而 episode 更長時沒有未來畫面，不進入 predictor 的訓練。
4. 動作正規化的 q01／q99 由該折 train 的動作計算。
5. Calibration（只含成功的 episode）與選模用的 validation，由該折的 validation 場景各取一半；train 與 M4、M7 相同。
6. Stage 2 的 observation latent 每次 run 先算一次再用（數學上等同）。
7. micro-batch 64 × 1 取代 4 × 16（每步同樣的 64 個樣本、同樣的平均損失）。
8. 軟體版本與官方指定的不同。
9. 分數是 predictor 的原始風險分數在 call 0..24 的 running max，不是官方以門檻與 OR 規則得到的警報。
10. Episode 長度以 Policy 呼叫數（`n_calls`）計算，原方法以 env step 計算；progress 目標 k / (T − 1) 的 T 因此是呼叫數（`external_method.md` 第 8.4 節）。呼叫間隔固定為 10 個 env step，所以比例相同，只差最後一段不足 10 步的部分。
11. Validation 損失的計算中，第 24 次呼叫而 episode 比 25 次呼叫長時（下一次呼叫的畫面沒有存），以它自己的畫面代替未來畫面（`external_method.md` 第 8.2 節）。這個損失只記錄，不用來選模；選模用官方的 bTWA。

第 10、11 項是查核（[`v4_e2.md`](../05_audit/v4_e2.md) minor 3）指出、原本只寫在 `external_method.md` 第 8.2、8.4 節正文的差異，2026-12-20 補進這份清單；所以這份清單比 `external_method.md` 第 8.10 節多兩項。第 8 節是寫定的定義，沒有更動；`external_method.md` 另在文末附加了一段註記。

## 7. 偏離紀錄

1. **GPU 狀態表與連續的工作**：每個 tmux 工作佇列啟動前（16:38）、外洩檢查的訓練之前（22:04）與 test 評分之前（23:27）都執行了 `gpu_status.sh`；佇列在同一張 GPU 上接著啟動下一個 fold × seed 時，沒有每次重新執行狀態表。每一次 run 的 GPU 型號都由訓練程式記錄在 `fits.csv`。
2. **外洩檢查的程式**：`v4_reap_perm.py` 是在全量訓練開始之後（16:43）新增的檔案，寫定與 commit（`a022cb2`）都早於任何 test 分數；它在執行時替換資料夾、run 資料夾與成敗陣列，沒有修改既有的轉接程式。它與全量訓練同時進行，所有 test 分數都等它也完成之後才計算。
3. **評估程式**：`v4_reap_eval.py` 先在合成的分數檔上測試（已刪除），commit 在任何 test 分數之前（`a1583c1`）。第一次正式執行之後修了兩處（`fd21b41`：`fits.csv` 的 server 欄沒有解析到、外洩檢查的 run 列進 `fits.csv`、保留已刪除快取索引的 sha256；`36f54ed`：在 `checks.json` 記錄 fold 0 train 依真實成敗的 episode 長度）。重跑後 `table_e2.csv` 與 `by_pair.csv.gz` 與第一次逐位元相同。
4. **取回結果檔**：`complementarity/tools/fetch_v4.sh`（E1 建立，原樣使用）不取回 `.jsonl`；三個時間紀錄（`pilot/stage_timing_f0_s0.jsonl`、`scores/timing.jsonl`、`perm/timing.jsonl`）另外用 scp 複製。
5. **觀察進度時看到 validation 數值**：監看訓練進度時，log 的最後一行有時是 validation 的 bTWA；這些數值沒有用在任何決定上，選模由官方程式自動完成。
6. 試跑階段的偏離（socket 路徑的修正 `99fa758`、smoke test、benchmark、手寫的評分時間列、未量測的 GPU 速度、軟體版本）見 `external_method.md` 第 9 節與 commit `7ca2e3f`。
7. **評分的閘門與 GPU 放置的紀錄**（查核 [`v4_e2.md`](../05_audit/v4_e2.md) 的 nit，2026-12-20 補記）：`v4_reap_score.py` 在計算 test 分數之前只檢查 15 次真實標籤的訓練都已完成，不檢查外洩檢查的 run；「外洩檢查也完成之後才評分」只靠操作的順序。實際的順序沒有問題：外洩檢查的 `final.pt` 在 23:24:39 寫出，第一個 test 分數檔在 23:28:50 寫出（`v4_reap_perm.py score` 自己有完整的檢查）。另外，以 `nvidia-smi` 確認行程在哪張 GPU 上的結果（第 3 節）只在執行時看過，沒有存成檔案。數字不受影響。

**manifest 的偏離清單（2026-12-20 補齊）**：查核（minor 1）指出 `manifest.json` 的 `deviations` 原本只有 4 項（改寫、socket 修正、兩種 GPU、沒有內部對照），沒有第 5 節與本節的其他項目。查核之後，在 `deviations` 後面附加了 9 項：一項說明、本節第 1–7 點，以及第 5 節的「9 個 (fold, seed) 在與訓練不同型號的 GPU 上評分」（含查核量到的裝置效應）。`manifest.json` 的其他鍵沒有更動（JSON 逐鍵比對：只有 `deviations` 不同，原本的 4 項不變）；`v4_reap_eval.py` 沒有重跑，數值都沒有改變。

## 8. 重跑

Server 上（mirror 目錄；`source complementarity/env.sh`；官方程式在 `$COMP_WORK/v4/e2/reap/src`，DINOv2-L 在 `$COMP_WORK/v4/e2/reap/dinov2-large`）：

```bash
# 一次性（畫面快取已刪除，重跑前先重建）
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py frames
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py splits
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py selftest
# 每個 fold F、seed S（先執行本機的 bash complementarity/tools/gpu_status.sh 8000 選 GPU）
export CUDA_VISIBLE_DEVICES=<i>
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_train.py --fold F --seed S --stage all
# 外洩檢查
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_perm.py train --fold 0 --seed 0
# 全部訓練完成之後才評分
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_score.py --fold F --seed S --split test --allow-test
nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_perm.py score --fold 0 --seed 0
# 評估（只用 CPU）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_eval.py
```

本機：`bash complementarity/tools/fetch_v4.sh e2`，再另外複製三個 `.jsonl`。從已存的 `by_pair.csv.gz` 重算 AUROC 與差值只需要 `comp.pairs.boot_weights()`（第 1 節）。

## 9. 檔案（`audit/results/final_1223_v4/e2/`）

| 檔案 | 內容 |
|---|---|
| `table_e2.csv` | 結果表（第 1 節） |
| `estimates.csv` | 同上的值，另含 [task] 重抽的區間 |
| `oof_scores.csv.gz` | 每筆 episode（列號 `row`）、每個 seed 的 OOF episode 分數 |
| `by_pair.csv.gz` | 815 對：pair_id、場景、任務、test fold、兩端的列號、ReAP 與 M4、M7 每個 seed 的配對值 |
| `fits.csv` | 每個 fold × seed × stage（與外洩檢查）：步數、選出的步數、5 次 validation 的 bTWA、損失與門檻做法、時間、GPU 型號、server |
| `checks.md`、`checks.json` | 檢查（第 4 節） |
| `manifest.json` | 官方程式的網址與 commit、編碼器版本、環境版本、輸入檔雜湊、設定、偏離 |
| `scores/` | 每個 fold × seed 的 test 分數（`score_c25` 是 E2 的分數；`detector_c25` 是 stage-1 detector 的分數，不是 E2 的分數）與時間 |
| `perm/` | 外洩檢查：置換後的標籤摘要、test 分數、170 對的配對值與時間；`length_check.json` 是第 10 節的事後描述（2026-12-20） |
| `pilot/`、`data/` | 試跑的時間與 validation 紀錄、切分摘要與 selftest |

## 10. 外洩檢查低於 50 的描述：episode 長度（事後、沒有重訓、只作描述）

**地位。** 這一節是看過外洩檢查的結果（`V4-E2-PERM-F0S0` 低於 50）之後才提出的，**不是事先寫定的分析**，只作描述：它不重訓任何模型，不能檢驗原因，也不改變 E2 的任何讀法（第 2 節）或第 4 節的外洩檢查結論。預測、統計量與區間的做法在任何計算之前寫在這裡並 commit（2026-12-20 00:09 寫定，台北時間）；寫定之前只看過已存分數檔的欄名與最前面兩列（確認格式），沒有計算任何統計量。若某項預測不成立，照實寫，不另找其他統計量。

### 10.1 官方的訓練目標（由 server 上的官方 clone 與轉接程式讀出）

- 官方 `reap/data/preprocessing.py` 的 `progress_label(result, frame, length)`：`result == 1`（標為成功）時是 0；否則是 `clip(frame / max(length − 1, 1), 0, 1)`。轉接程式 `v4_reap_common.progress_label` 與它相同，`length` = 真正的 episode 長度 `n_calls`（Policy 呼叫數）。
- Stage 1（detector）：第 k 次呼叫的目標 = `progress_label(result, k, n_calls)`，k = 0..L − 1，L = min(n_calls, 25)。
- Stage 2（predictor，E2 的分數來自它）：第 k 次呼叫的目標 = `progress_label(result, min(k + 1, n_calls − 1), n_calls)`；第 24 次呼叫而 n_calls > 25 時不是訓練樣本。
- 兩個 stage 的損失都是官方的 `balanced_bce`：BCE（連續目標）乘上依 `result` 的 class 權重（train 呼叫數 / 該類呼叫數）後平均。
- 外洩檢查中 `result` 是置換後的標籤，`n_calls` 沒有置換（PLAN 第 8 節 16:43 的寫定）。所以標為「失敗」的 episode 的目標隨 k / (n_calls − 1) 上升；真失敗都跑到 50 次呼叫（目標 k / 49），真成功較短，同一個 k 的目標較大。標為「成功」的 episode 目標都是 0。

### 10.2 預測（若第 4 節的猜測是主要原因，已存的分數應該呈現的樣子）

- **P1**：fold 0 的 170 對中，成功端（真成功）的 episode，置換標籤模型的 episode 分數（call 0..24 的 running max）隨真正的 n_calls 增加而下降：Spearman 相關係數低於 0。
- **P2**：置換標籤模型的配對值（失敗端分數較高計 1），在成功端較短的配對上低於成功端較長的配對（P2a）；成功端接近 50 次呼叫的配對，配對值的平均接近 50（P2b）。
- **P3**（只對 train 部分做算術，不用模型）：fold 0 的 train 部分在置換標籤下標為失敗的 episode 中，真成功的平均目標大於真失敗的平均目標。

### 10.3 資料與統計量（寫定）

- 資料：`d = comp.rq3_data.load_dataset()`；長度 = `d.n_calls`；配對 = `comp.pairs.build_pairs(25)` 中失敗端屬於 test fold 0 的配對（應是 170 對、30 個場景、7 個任務），列號由 `d.key_index()` 取得；分數 = 已存的 episode 分數 `score_c25`：置換標籤模型 `perm/perm_test_f0_s0.csv.gz`，真實標籤模型（fold 0、seed 0）`scores/test_f0_s0.csv.gz`（sha256 先與 `manifest.json` 比對）。由這些分數重算的配對值（容差 1e-6）必須與 `perm/by_pair_f0.csv.gz` 的兩欄完全相同。
- 區間：`comp.pairs.boot_weights(2000, 20261223)['init']`，也就是 500 個場景在各任務內重抽 2,000 次（與正式區間同一種做法，只有 seed 不同：**20261223**），95% percentile（`comp.pairs.percentile_ci`，不是有限值的重抽捨去並記錄次數）。每筆 episode 或每一對的權重 = 它的場景在該次重抽的權重。
- **P1 的統計量**：S = 170 對的成功端去重後的 episode。ρ = S 上 (n_calls, episode 分數) 的 Spearman 相關係數（平均名次的 Pearson 相關）。每次重抽把每筆 episode 重複「場景權重」次，重新給名次。**成立**：ρ 的區間上界 < 0；否則不成立（下界 > 0 時寫成方向相反）。
- **P2 的統計量**：m = S 的 n_calls 中位數。短 = 成功端 n_calls ≤ m 的配對，長 = 成功端 n_calls > m 的配對。AUROC_短、AUROC_長 = 各組的配對值平均（與 `comp.pairs` 相同的比值估計），D = AUROC_長 − AUROC_短，在同一次重抽上計算（某一組在該次重抽中沒有配對時為非有限值）。報告兩組的配對數與場景數。**P2a 成立**：D 的區間下界 > 0。接近 50：成功端 n_calls ≥ 45 的配對；**P2b 成立**：這一組 AUROC 的區間包含 50（與隨機無法區分）。這一組少於 10 對時，P2b 記為「無法評估」。長組沒有配對時（m 等於最大值），P2a 記為「無法評估」。
- **P3 的統計量**：`sp = comp.rq3_data.make_split(d, 0)`，train 部分 `sp.train`；置換標籤 `y = comp.v4_train.fit_labels_v4(d, sp, 'perm', 0)`（1 = 失敗；外洩檢查用的就是它，先與 `perm/labels_f0_s0.json` 的各任務計數比對）。在 y = 1 的 train episode 中，依真實成敗分兩組。主要量：stage-1 目標在已存的呼叫 k = 0..L − 1 上的平均，先在每筆 episode 內平均，再對 episode 平均；另列 stage-2 目標（predictor 的訓練樣本）的同樣平均。報告兩組的 episode 數、呼叫數與 n_calls 的範圍。**成立**：主要量的真成功平均 > 真失敗平均。這是固定 train 部分的算術，沒有區間。
- 同樣的 P1、P2 統計量也對**真實標籤**的 ReAP（fold 0、seed 0）計算，並列。P3 不適用於真實標籤（標為失敗的都是真失敗）。
- 程式：`complementarity/scripts/v4_reap_lengthcheck.py`（新檔），在 server 上只用 CPU 執行；輸出 `audit/results/final_1223_v4/e2/perm/length_check.json`。

### 10.4 限制（事先寫明）

- 只有一折、一個 seed、一次置換；區間只反映場景的重抽，不含置換與訓練的變異。
- 與猜測一致的描述**不是**對猜測的檢驗：沒有重訓（例如把長度也一起置換，或用不含長度的目標），所以不能確定低於 50 的原因。
- 事後提出，看過結果；不進入任何讀法，也不改變第 4 節「沒有看到外洩使分數偏高的跡象」的結論。

### 10.5 結果（2026-12-20 00:10 計算，台北時間；只作描述）

在 server B 以 CPU 執行 `v4_reap_lengthcheck.py`（`CUDA_VISIBLE_DEVICES=""`、`nice -n 10`，0.9 秒），結果檔 [`perm/length_check.json`](../../../audit/results/final_1223_v4/e2/perm/length_check.json)。檢查全部通過：兩個分數檔的 sha256 與 `manifest.json` 相同；170 對、30 個場景、7 個任務；重算的配對值與 `perm/by_pair_f0.csv.gz` 兩欄完全相同（AUROC 0.300 與 0.706，即 `V4-E2-PERM-F0S0`、`V4-E2-TRUE-F0S0`）；置換標籤與 `perm/labels_f0_s0.json` 各任務的計數相同。2,000 次重抽都是有限值（P2b 那一組 1,968 次）。

170 對的成功端去重後是 77 筆 episode（30 個場景），n_calls 25–50，中位數 m = 32。下表的 AUROC 與 ρ 都在 0–1 尺度，方括號是 95% 區間（場景在任務內重抽，seed 20261223）。

| 量 | 置換標籤的 ReAP（fold 0、seed 0） | 真實標籤的 ReAP（fold 0、seed 0，並列） |
|---|---|---|
| P1：ρ（成功端的 n_calls 對 episode 分數，77 筆） | +0.07 [−0.32, +0.43] | +0.56 [+0.29, +0.73] |
| P2：AUROC_短（成功端 n_calls ≤ 32；98 對、21 個場景） | 0.265 [0.094, 0.436] | 0.847 [0.709, 0.957] |
| P2：AUROC_長（成功端 n_calls > 32；72 對、19 個場景） | 0.347 [0.171, 0.500] | 0.514 [0.356, 0.717] |
| P2a：D = AUROC_長 − AUROC_短 | +0.082 [−0.147, +0.296] | −0.333 [−0.514, −0.112] |
| P2b：成功端 n_calls ≥ 45（8 對、4 個場景） | 0.375 [0.000, 1.000] | 0.250 [0.000, 1.000] |

P3（fold 0 的 train 部分 1,920 筆，置換標籤下標為失敗的 588 筆）：

| 標為失敗的 episode | episode 數 | n_calls（最小–中位數–最大） | stage-1 平均目標（主要量；8,005 與 6,350 次呼叫） | stage-2 平均目標（7,830 與 6,096 個樣本） |
|---|---|---|---|---|
| 真成功 | 334 | 17–26–50 | 0.443 | 0.472 |
| 真失敗 | 254 | 50–50–50 | 0.245 | 0.255 |

**依寫定的條件：**

- **P1 不成立。** 置換標籤模型的 ρ 區間包含 0（+0.07 [−0.32, +0.43]）：已存的分數沒有呈現「成功端越長、分數越低」。
- **P2a 不成立。** D 的點估計方向與預測相同（+0.082），但區間包含 0。
- **P2b 無法評估。** 成功端 n_calls ≥ 45 的配對只有 8 對（少於寫定的 10 對），區間是 [0, 1]。
- **P3 成立。** 標為失敗的 episode 中，真成功的平均目標（0.443）大於真失敗的（0.245）；stage 2 的目標也一樣（0.472 對 0.255）。

**白話的結論。** 訓練目標本身確實如第 4 節所說：置換之後，被標為失敗的真成功 episode 拿到比真失敗大的目標（P3，只是算術）。但已存的分數**沒有**呈現這個原因所預測的樣子：置換標籤模型的分數與成功端的長度看不出關係（P1 不成立），短與長的成功端之間的差也與 0 無法區分（P2a 不成立）。所以這份描述不支持「長度是低於 50 的主要原因」；它也不能排除這個原因，因為統計量的區間很寬。外洩檢查低於 50 的原因仍然不知道。依寫定的做法，不再另找其他統計量。

並列的真實標籤模型：成功端越長，分數越高（ρ 高於 0），而且在成功端較長的配對上 AUROC 較低（D 低於 0）。這只是描述；它與外洩檢查的問題無關，不用來解釋任何讀法。

**限制。** 只有一折、一個 seed、一次置換；區間只反映場景的重抽，不含置換與訓練的變異；成功端只有 77 筆、30 個場景，區間很寬。這是看過結果之後的描述，與一個原因相符或不相符都不是對它的檢驗：沒有重訓（例如連長度一起置換，或用不含長度的目標）。E2 的讀法（第 2 節）與第 4 節外洩檢查的結論都不變。報告不印這一節的任何數字。
