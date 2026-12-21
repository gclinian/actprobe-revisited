# Gated fusion 訓練端程式的獨立查核（gf_code_train）

- 查核者：gfexamtrain（獨立查核，沒有參與實作）
- 時間：2026-12-21 22:17（台北時間）
- 對象：commit `8b38e6c` 的 `complementarity/src/comp/gf.py`、`complementarity/scripts/gf_tests.py`、`complementarity/scripts/gf_run.py`、`complementarity/tools/gf_driver.sh`（server 鏡像也在 `8b38e6c`，沒有未提交的改動）。server 上的輸出：`$COMP_WORK/out/gated_fusion/gf25_v1/unit_tests.json`、`precheck.json`，以及試跑目錄 `$COMP_WORK/gated_fusion/smoke/`。
- 依據：[`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) 第 2–6 節、協調者寫定的共用檔案格式、`comp.rq3_train.fit_lstm`。
- 做法：CPU 工作都在 server D（四台中負載最低）以 `CUDA_VISIBLE_DEVICES=""` 執行；我沒有啟動任何 GPU 工作。scratch 只在 `$COMP_WORK/audit_tmp/gfexamtrain/`。所有前向比較只用 fold 0 的 train 與 validation episode，不讀 test 列的分數，也沒有任何比較用到標籤；沒有計算任何 test 指標。

## 結論

**未通過（not_pass）：1 項重大、4 項次要、4 項細節。** 程式本身（模型、訓練流程、標籤、統計量、續跑、檔案格式）與計畫一致，我自己的前向計算與 `GatedMonitorLSTM` 相差最多 1.4e-7。重大問題在測試：計畫第 6 節第 2 項「只改動第 1 次以後的影像不影響 GF6」的測試沒有走實際訓練與評分用的組別對應，把 GF6 改成讀當下畫面時，12 項測試全部仍然通過。修正只需要改測試並重跑 `unit_tests.json`，`gf.py` 不必改。

## 1. 逐行閱讀（對照計畫第 3、4 節與 `fit_lstm`）

| 項目 | 結果 |
|---|---|
| 類別 | `GatedMonitorLSTM(MonitorLSTM)` 只覆寫 `embed`；`forward`、LSTM、輸出層沿用。建構時強制 M7 的四個欄位（A 350、P 8、V0 3072、Vt 3072），否則 ValueError。 |
| gate 的建立順序 | `super().__init__` 之後才建立 `gate0`、`gatet`（`nn.Linear(128, 64)`，預設初始化）。 |
| embed | `z_s = drop(proj_s((x_s − μ_s)/σ_s))`，順序 A、P、V0、Vt；`u = cat(zA, zP)` 用的是 dropout 之後的值；`g = sigmoid(gate(u))`；輸出 `cat(zA, zP, g0·zV0, gt·zVt, shared)`，與 `MonitorLSTM` 的順序相同，寬度 267。 |
| GF4 | `vision=False`：只讀 A、P；`v0 = vt = zeros_like(zA)`；不讀影像、不算 gate。組別對應 `SLOT_GROUP["GF4"] = "M4"`，所以 `slot_stats` 只算 A、P，影像的緩衝值維持 0 / 1。 |
| GF6 | `SLOT_GROUP["GF6"] = "M6"`：兩個影像欄位都取第 0 次呼叫，各自投影；兩欄的統計量都來自起點畫面。 |
| GF7 | `SLOT_GROUP["GF7"] = "M7"`：V0 取第 0 次呼叫，Vt 取當次呼叫。 |
| 時序 | `nn.LSTM` 單層、單向；沒有任何量用到當次呼叫之後的資料。 |
| `fit_gf` 對 `fit_lstm` | 逐句比對：防護（`assert_fit_indices`、train/val 標籤有限、test 標籤 NaN）、`seed_int`、`torch.manual_seed`、建模型、`set_stats(slot_stats(train))`、Adam（weight decay）、`torch.Generator().manual_seed(si)`、`nan_to_num(-1)`、`randperm` 批次、masked BCE、`eval_loss(val)`、非有限即停、早停（patience）、載回最佳權重、`eval()`，順序相同。多出的只有：用 `make_model` 建模型、輸入用 `SLOT_GROUP` 的欄位、記錄初始狀態與其 sha1（不抽亂數），以及訓練後的 gate 檢查（只用 validation episode）。`setup_torch(1)` 由 `gf_run.py` 的每個 worker 呼叫一次。 |
| 標籤 | 只來自 `v4_train.fit_labels_v4(d, sp, scheme, seed)`，沒有組別參數；test 為 NaN。 |
| 統計量 | `RT.slot_stats(dd, slots, sp.train, c)`，只用 train 的有效呼叫。 |
| test 量 | `gf.py`、`gf_run.py` 沒有 AUROC、配對值或任何用到 test 標籤的計算；`score_all` 只把全部 episode 的逐呼叫分數存起來。試跑的 log 只有 best epoch、validation loss、epoch 數與秒數。 |

## 2. 我自己的前向計算與擾動

用 numpy（float64）自己寫一次前向：直接讀 `dataset.npz` 與影像快取、用 .pt 的 state dict 做標準化、投影、gate、相乘、串接、自己寫的 LSTM 迴圈（i、f、g、o）與輸出層；不呼叫 `comp.gf`。對三個試跑模型（fold 0 的 2,400 筆 train + validation episode）：

| 組別 | 我的前向 vs `GatedMonitorLSTM`（eval，CPU） | 我的前向 vs 存檔的 `percall`（GPU 算的） | NaN 位置 |
|---|---|---|---|
| GF4 | 1.21e-7 | 1.39e-7 | 一致 |
| GF6 | 1.36e-7 | 1.41e-7 | 一致 |
| GF7 | 1.13e-7 | 1.40e-7 | 一致 |

（數值是 sigmoid 之後的最大絕對差。）

擾動（走實際的路徑：`DevData.inputs` 加上 `SLOT_GROUP`，真實輸入、試跑的權重）：

- GF4：把所有影像換成亂數，輸出逐位元相同；不載入影像（`DevData(vision=False)`）也逐位元相同。
- GF6：第 1 次以後的影像換成亂數，輸出逐位元相同；只改第 0 次的影像，輸出會變。
- GF7：在 t = 0、3、11、20、23 之後改動 A、P 與影像，呼叫 ≤ t 的輸出逐位元相同，之後的輸出會變。

## 3. 初始值與參數量

我自己檢查 15 個（fold、seed）的 torch seed：同一個 seed 下，GF4、GF6、GF7 的原有參數與緩衝值等於 `MonitorLSTM`（M6、M7 欄位）；三組之間（含 gate）完全相同；多出的鍵只有 `gate0.*`、`gatet.*`。參數量：GF4 = GF6 = GF7 = 970,753，M6 = M7 = 954,241，差 16,512。

## 4. 測試與突變檢查

用鏡像的程式自己跑 `gf_tests.py --synthetic --real --out <我的 scratch>`：12 項全部通過（與官方的 `unit_tests.json` 相同；官方檔案 complete、all_passed，code_sha 等於鏡像的 `gf.py`，45 個 y_fit_sha 都等於 V4 E1 的 `fits.csv`；6a 的兩邊 state sha1 都是 `73b66299…`）。

突變檢查：把 `comp` 套件複製到 scratch，只改 `gf.py`，用 `PYTHONPATH` 讓鏡像的 `gf_tests.py` 載入它。

| 突變 | 結果 |
|---|---|
| m1：GF4 也走影像與 gate 路徑（`if not self.vision` → `if False`） | 抓到（2a 執行失敗，KeyError） |
| m1b：GF4 開啟 vision 並用 M7 欄位 | 抓到（2a 執行失敗） |
| m1c：GF4 用 M7 欄位（影像統計量被算進緩衝值） | 抓到（4、6c 失敗） |
| m1d：GF4 有影像輸入時就讀影像經過 gate | 抓到（2a 失敗） |
| m2：GF6 讀當下畫面（`SLOT_GROUP["GF6"] = "M7"`） | **沒有抓到**，12 項全部通過 |
| m3：gate 的輸入用 dropout 之前的值 | 沒有抓到 |
| m4：gate 的輸入用 `cat(zA, zVt)` | 沒有抓到 |
| m5：串接順序 v0、vt 對調 | 抓到（1 失敗） |
| m6：建構前多抽一個亂數（初始值偏移） | 抓到（6b 失敗） |
| m7：統計量用 train + validation | 抓到（4、6a 失敗） |

各測試的評語：1、2a、2c、2d、3、4、5、6a、6b、6c、6d 都是真的在測所述的性質（m1、m5、m6、m7 證實會失敗）。2b 寫死了 `"M6"` 欄位，只測到 `rq3_data` 的 M6 欄位語意，沒有測到 GF6 實際訓練與評分用的 `SLOT_GROUP`。gate 的輸入（m3、m4）不在計畫第 6 節的清單中，第 1 項又用全 1 繞過 gate，所以沒有任何測試涵蓋；我在第 1 節逐行確認、在第 2 節用自己的前向（用 `cat(zA, zP)`）得到 1e-7 級的一致，所以目前的程式是對的。

## 5. `gf_run.py`

- 工作清單：正式 540 筆（true、perm、bern 各 180），id 不重複，入選模型 135 個；四格設定等於 `grid_configs()`。順序：標籤做法 → 組別 → fold → seed → 設定。
- 分工：1、2、3 個 worker 下，各標籤組合（true；perm+bern；全部）都沒有重疊、沒有遺漏，同一個（fold、seed）只屬於一個 worker；3 個 worker 時每個 60 筆（true）。
- 續跑（在 scratch 的試跑副本上逐一製造）：截半的 npz、少最後 100 bytes 的 npz、meta 的 config_sha 不同、少一個 meta 鍵、meta 的 id 不同、NaN 位置不對、percall 為 float64、少 `part`、keys_sha 不同、沒有 .pt、只剩暫存檔：全部判為未完成，會重跑。只有「.pt 截斷而 npz 完好」被當成完成（見次要 2）。
- `run.json`：設定相同加 `--resume` 接受；改一個設定（max_epochs）拒絕；沒有 `--resume` 拒絕。
- 正式 run 的關卡：缺 precheck、缺 unit_tests、unit_tests 的 code_sha 不同、unit_tests 未通過、precheck 的資料雜湊不同，都拒絕；全部正確才接受。
- 試跑限制：`--smoke` 固定 run 名、fold 0、seed 0、第一格、2 個 epoch、標籤 true、三組；正式 run 名只能是 `gf25_v1`。
- 存檔格式（逐欄比對試跑的 npz 與 pt）：npz 只有 `meta`（0 維字串）、`percall`（3000, 25）float32、`part`（3000,）int8 且等於 `make_split(0).part`、`keys_sha`（0 維，等於資料）；36 個必要 meta 鍵都在（另多 batch、patience、score_time_s、model_cls、slot_group）；`percall` 的 NaN 恰好在呼叫序號 ≥ L 的位置；config_sha、code_sha、seed_int、y_fit_sha（用 `fit_labels_v4` 重算）都正確；val_loss 等於 history 的最小值；.pt 有 `state_dict`、`dims`、`group`、`meta`，meta 與 npz 相同，載回後的 state sha1 等於 meta。

## 6. precheck.json

我自己算 sha256：`dataset.npz` 為 `e523d020…2204`、`vis_dinov3_vitb16.npy` 為 `e491d637…ebe5`，與 `audit/results/final_1223_v4/e1/manifest.json` 相同（雜湊各只需 0.06 與 0.23 秒，所以 precheck 記的 0.4 秒合理）。配對數用我自己的計算（E 集合、同場景的失敗數 × 執行到第 25 次呼叫的成功數）：815 對、151 個場景、10 個任務。五折的 train / validation / test 都是 1,920 / 480 / 600，場景互斥，test 的 fold 正確，每筆 episode 恰好當一次 test。

## 7. 試跑

三筆 fit 都在：loss 有限；GF4 val 0.4455、GF6 0.5135、GF7 0.4768（第 1 個 epoch 最佳，跑 2 個 epoch）；每筆訓練 2.09 / 0.157 / 0.137 秒（GF4 含 CUDA 暖機）；GF4 `unused_unchanged` 為 true、gate 欄位為 null；GF6、GF7 的兩個 gate 都改變；validation 上的 gate 最小 0.010、最大 0.985，都在 (0, 1) 內；GPU 為 RTX 4090。第二次啟動的 log 寫「3 jobs, 3 complete … 0 to do」，檔案時間沒有變。這兩份 log 在實作者的 scratch，不在 run 的 `logs/`（見細節 1）。我沒有從試跑檔計算任何 test 指標。

## 8. `gf_driver.sh`

順序：precheck（CPU）→ true → perm,bern → status；任一步失敗就寫「FAILED step」並以 1 結束；只有 complete = expected = 540 才寫 DONE（先寫暫存檔再改名）；拒絕 `smoke`；匯出 `CUDA_DEVICE_ORDER=PCI_BUS_ID` 與 `CUDA_VISIBLE_DEVICES`；沒有私人識別資訊。被排除的 GPU 由啟動者依 `gpu_status.sh` 挑選，driver 本身無法檢查。

## 9. 既有檔案與隱私

`git diff 5e523b9 -- audit/results complementarity/results` 為空；`5e523b9` 之後 `complementarity/src`、`scripts`、`tools` 下只有新增，沒有修改或刪除。四個檔案沒有主機名、伺服器路徑、使用者名、e-mail 或硬體序號（`@` 只出現在 decorator 與 `"$@"`）。

## 10. 問題清單

重大：

1. 測試 2b（`gf_tests.py` 第 160–173 行）寫死 `"M6"` 欄位，不經過 `gf.SLOT_GROUP`；GF6 實際訓練與評分讀當下畫面時（m2），12 項測試全部通過。計畫第 6 節第 2 項的這一半因此沒有被測到。目前的程式是對的（第 1、2 節），修法：2b（最好連 2a、2c）的欄位改用 `GF.SLOT_GROUP[g]`，或加一項斷言 `SLOT_GROUP == {"GF4": "M4", "GF6": "M6", "GF7": "M7"}`；然後重跑 `--synthetic`（`gf.py` 不變時 `--real` 的結果會保留）。

次要：

1. gate 的輸入（dropout 之後的 `cat(zA, zP)`）沒有任何測試（m3、m4 都沒抓到）。計畫的清單沒有要求，程式由我逐行與自己的前向確認是對的。建議加一項以參考前向比對的測試。
2. `fit_ok` 只檢查 .pt 存在，不檢查能否讀回；.pt 截斷而 npz 完好時會被當成完成。寫入是先 .pt 後 npz、都用暫存檔改名，評估只讀 npz，所以實際風險低。
3. `--status` 與 DONE 不檢查 540 筆的 GPU 型號、commit 與 code_sha 是否一致（計畫第 4 節要求同一型號）。評估端的閘門有檢查一個 code_sha 與一個 GPU 型號；訓練端最好也在 status 列出。
4. 單一 worker（試跑）時 log 只寫到標準輸出，run 的 `logs/` 是空的；第二次啟動略過的證據只在實作者的 scratch。正式 run 用多 worker 加 driver 時沒有這個問題。

細節：

1. 測試 6a 只在 CPU 上確認逐位元相同，GPU 上沒有確認。
2. 6a、6b、5 的「必須失敗」對照偏弱（分別與不同模型、另一個 seed、兩組獨立亂數比）。
3. `gf_driver.sh` 的 `$P` 未加引號，依賴 `$COMP_PY` 路徑沒有空白。
4. 計畫第 2 節把檢查結果稱為 `checks.json`，程式依共用格式寫成 `precheck.json`；不影響結果，交付時說明即可。

## 11. 能否啟動正式訓練

訓練與存檔的程式本身我沒有發現會影響結果的錯誤。依規則，重大問題 1 未解決前判定為未通過；它只牽涉測試。修好 2b、重跑 `gf_tests.py --synthetic` 使 `unit_tests.json` 仍為 complete、all_passed 之後，我認為沒有其他理由阻擋正式啟動。
