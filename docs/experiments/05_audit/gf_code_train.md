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

---

# 第二輪：修正後的複查（round 2）

- 查核者：gfexamtrain2（獨立查核，沒有參與實作，也沒有改動實作者的檔案）
- 時間：2026-12-21 22:36（台北時間）
- 對象：commit `da0ad50`（修正第一輪問題的唯一一個 commit）。server 鏡像在 `da0ad50`，沒有未提交的改動。`4a22df8..da0ad50` 之間只有這個 commit 動到四個檔案：`gf_tests.py`、`gf_run.py`、`gf_driver.sh` 有改；`comp/gf.py` 沒有改（`git diff 8b38e6c HEAD -- complementarity/src/comp/gf.py` 為空，sha256 仍是 `c2a87bb8…`）。
- 做法：逐行讀完三個檔案的完整 diff。CPU 工作都在 server D（四台中負載最低）以 `CUDA_VISIBLE_DEVICES=""` 執行，scratch 只在 `$COMP_WORK/audit_tmp/gfexamtrain2/`。我沒有啟動任何 GPU 工作。前向比較只用 fold 0 的 train 與 validation episode；沒有讀 test 列的分數，也沒有計算任何 test 指標。

## 結論

**通過（pass）：0 項重大、0 項次要、3 項細節。** 第一輪的重大問題與四項次要問題都已解決，我用自己的程式逐項確認。修正沒有帶進新的問題。我認為沒有理由阻擋正式訓練 `gf25_v1` 的啟動。

## 1. 第一輪各項問題的確認

| 第一輪問題 | 修正 | 我的確認 |
|---|---|---|
| 重大 1：2b 寫死 `"M6"` 欄位 | 2b 改用 `GF.slot_group_of("GF6")`，也經過 `GF.score_all(…, "GF6")` 評分；另外拿 `SLOT_GROUP` 與測試檔內寫死的對應 `{GF4: M4, GF6: M6, GF7: M7}`、各欄來源比對。必須失敗的對照：GF7 做同樣改動、GF6 改第 0 次畫面。新增 2e：用 `fit_gf` 實際訓練（2 個 epoch），GF6 的訓練資料改掉第 1 次以後的影像時，初始與最終 state sha1、history、gate 統計與 `score_all` 都相同；GF4 改掉所有影像時也相同。 | 突變 m2（GF6 讀當下畫面）現在 1b、2b、2e、6d 失敗。我另加的 m8（GF7 只讀 V0）也被 1b、2b、2e、6d 抓到。m1c（GF4 用 M7 欄位）現在連 2b、2e 也失敗。**已解決。** |
| 次要 1：gate 的輸入沒有測試 | 新增 1b：用 float64 numpy 從 state dict 獨立算一次前向（手寫 LSTM 迴圈）。比對兩種情況：eval 模式，以及用固定的 dropout mask 取代 `model.drop`，並檢查 dropout 的呼叫次數（GF4 2 次，GF6、GF7 4 次）。 | 我讀過 `ref_forward`：欄位來源、標準化、投影、mask 的順序（A、P、V0、Vt）、gate、串接、LSTM 的 i、f、g、o 分段都與計畫第 3 節相同，而且不經過 `comp.gf`。我的執行結果：最大 logit 差 4.0e-8 到 7.8e-8；「dropout 之前」的變體差 0.0039 到 0.0043，「`cat(zA, zVt)`」的變體差 0.013 到 0.018，都大於 1e-3。m3、m4 現在被 1b 抓到。我另加的 m9（兩個 gate 對調）、m10（gate 輸入改成 `cat(zP, zA)`）也被 1b 抓到。**已解決。** |
| 次要 2：`.pt` 只檢查是否存在 | 新函式 `check_fit_files`：要算完成，`.pt` 必須能用 `weights_only=True` 讀回，其 meta 等於 npz 的 meta，state dict 的 sha1 等於 meta 的 `state_sha1`。`fit_ok` 與 `--status` 都用它。 | 在 scratch 的試跑副本上逐一製造：`.pt` 截半、少最後 100 bytes、只剩前 1000 bytes、中間翻轉一個 byte（判為 state sha1 不符）、接近結尾翻轉一個 byte（讀不回）、把 GF6 的 `.pt` 放在 GF7 的檔名下（meta 不符）、沒有 `.pt`、npz 截半、另一個 config_sha、只剩 npz 或 `.pt` 的暫存檔：全部判為未完成。還原後判為完成。我也用自己寫的雜湊（鍵的位元組加張量的位元組）重算三個試跑 `.pt` 的 state sha1，都等於 meta。突變 r1（不檢查 sha1）、r2（不比 meta）、r4（回到只檢查存在）都被測試 7 抓到。**已解決。** |
| 次要 3：status 與 DONE 不檢查一致性 | meta 多一個鍵 `runner_sha`（`gf_run.py` 的 sha256）。`--status` 列出 GPU 型號、code_sha、runner_sha、torch 版本與 commit 的相異值；只有 GPU 型號、code_sha、runner_sha 各只有一個值時才印 `uniform=yes`。`gf_driver.sh` 只有在 540 / 540 而且 `uniform=yes` 時才寫 DONE。正式 run 的關卡也檢查 `unit_tests.json` 的 runner_sha。 | 在副本上執行 `gf_run.py --status`：原樣是 `complete=3 expected=3 uniform=yes`；把一筆 fit 的 GPU 型號改掉（npz 與 `.pt` 一起改，sha1 仍相符）是 `uniform=no`；runner_sha 改掉也是 `uniform=no`；`.pt` 截半是 `complete=2`。r3（一致性不看 GPU 型號）被測試 7 抓到。我在本機用 driver 的同一段 sed 判斷五種 STATUS 行：只有 `complete=540 expected=540 uniform=yes` 會寫 DONE；539、`uniform=no`、試跑的 3 / 3、少了 uniform 欄位都不寫。關卡：`unit_tests.json` 沒有 runner_sha 或 runner_sha 不同都拒絕；相符時接受；直接用官方的 `precheck.json` 與 `unit_tests.json` 也接受。commit 只列出、不要求一致，我認為合理：文件的 commit 會在跑的途中改變鏡像的 HEAD，而程式本身由 code_sha 與 runner_sha 管住。**已解決。** |
| 次要 4：單一 worker 時 `logs/` 是空的 | 主程序每次啟動都把 log 另外寫進 `logs/<時間>_<標籤>_main.log`。 | 試跑目錄的 `logs/` 有兩份：22:28:14 那份寫「3 jobs, 3 to do」並列出三筆 fit；22:28:18 那份寫「3 jobs, 0 to do」。fit 檔的 `finished_at` 是 22:28:15 到 22:28:16，早於第二次啟動，所以重啟時確實略過了它們。多 worker 時子程序的 `LOG_FILE` 維持 None，各自寫到原本的 worker log，不會重複寫入。**已解決。** |
| 細節 1–3 | 6a 在 GPU 上也確認逐位元相同（實作者回報，我沒有重跑 GPU）；5、6a、6b 的對照加強；driver 改用 bash 陣列。 | 5：只移動一對時，點估計差 0.000818，不是 0。6a：翻轉一個 train 標籤後，結果與 `fit_lstm` 不同。6b：多抽一個亂數後，每個共用權重都不同。shellcheck 沒有輸出，`bash -n` 通過。 |
| 細節 4（`checks.json` 與 `precheck.json`） | 沒有改程式。 | 仍待交付時說明（見下方細節 1）。 |

## 2. 修正 commit 的逐行閱讀

- `gf_run.py`：`make_meta` 與原本內嵌的 meta 欄位相同，只多 `runner_sha`，並把 `gpu_name`、`device`、`torch_version` 轉成 str。`save_fit` 的寫入順序不變（先 `.pt` 後 npz，各自先寫暫存檔再改名）。`check_fit_files` 原有的 npz 檢查順序與內容都不變，只在最後加上 `.pt` 的檢查。`uniformity` 用 `str(m.get(k))`，缺鍵會變成 `"None"` 而判為不一致。`cmd_status` 只拿完整的 fit 算一致性。訓練路徑（標籤、`fit_gf`、`score_all`、分工、續跑的判斷位置）都沒有改。
- `gf_tests.py`：新的測試只用合成資料，或用 `--real` 原本就有的資料。測試 7 的暫存資料夾放在輸出檔旁邊，結束時刪掉。測試 5 新增的對照用的是人工分數，沒有用到訓練好的模型。舊結果只有在 gf.py、gf_tests.py、gf_run.py 三者的 sha 都相同時才保留。
- `gf_driver.sh`：只改成陣列與 uniform 條件，步驟順序與失敗即停都不變。
- 沒有發現新的問題。

## 3. 測試、前向與試跑（我自己重跑）

- `gf_tests.py --synthetic --real --out <我的 scratch>`（鏡像 `da0ad50`、CPU）：15 / 15 通過，每項的 `fails_on_bad_input` 都是 true。code_sha `c2a87bb8…`、runner_sha `7f2df827…`、tests_sha `1d6a5fad…`，與官方的 `unit_tests.json` 相同（官方檔 complete、all_passed，同樣 15 項）。6a 兩邊的 state sha1 都是 `73b66299…`。測試 5 是 815 對。
- 突變（scratch 副本，17 個）：m1、m1b（GF4 讀影像）執行時失敗，不會產生 `unit_tests.json`；m1c 讓 2b、2e、4、6c 失敗；m1d 讓 2a 失敗；m2 讓 1b、2b、2e、6d 失敗；m3、m4、m9、m10 讓 1b 失敗；m5 讓 1、1b 失敗；m6 讓 6b 失敗；m7 讓 4、6a 失敗；m8 讓 1b、2b、2e、6d 失敗；r1–r4 讓 7 失敗。**全部抓到**；未改動的副本 15 項全部通過。
- 自己的前向（與第一輪同一支 numpy 程式，不 import `comp.gf` 做參考計算），對重跑後的三個試跑模型（fold 0 的 2,400 筆 train 加 validation episode，sigmoid 後的最大絕對差）：

| 組別 | 我的前向 vs `GatedMonitorLSTM`（eval，CPU） | 我的前向 vs 存檔的 `percall`（GPU） | NaN 位置 |
|---|---|---|---|
| GF4 | 1.21e-7 | 1.39e-7 | 一致 |
| GF6 | 1.36e-7 | 1.41e-7 | 一致 |
| GF7 | 1.13e-7 | 1.40e-7 | 一致 |

- 擾動（走 `DevData.inputs` 加上 `SLOT_GROUP`）：GF4 換掉所有影像，以及完全不載入影像，輸出都逐位元相同；GF6 換掉第 1 次以後的影像，輸出逐位元相同，只改第 0 次則輸出改變；GF7 在 t = 0、3、11、20、23 之後改動輸入，呼叫 ≤ t 的輸出逐位元相同。初始值：15 個（fold、seed）下，三組的共用參數都等於 `MonitorLSTM`，三組之間完全相同。參數量 970,753 − 954,241 = 16,512。
- 正式 run 的工作清單：540 筆（true、perm、bern 各 180），id 不重複，入選模型 135 個。1、2、3 個 worker 時，true、perm+bern、全部三種組合都沒有重疊、沒有遺漏，（fold、seed）也不跨 worker（3 個 worker 時 true 每個 60 筆）。
- 試跑已用修正後的程式從空目錄重跑：三筆 meta 的 code_sha 等於已提交的 `gf.py` 的 sha256，runner_sha 等於已提交的 `gf_run.py`，commit 是 `da0ad50`，torch_version 是 str，GPU 是 RTX 4090（device cuda）。npz 只有 `meta`、`percall`（3000, 25）float32、`part`（3000,）int8（等於 `make_split(0).part`）、`keys_sha`。必要的 meta 鍵都在；多出的鍵是 batch、model_cls、patience、runner_sha、score_time_s、slot_group，slot_group 分別是 M4、M6、M7。`percall` 的 NaN 恰好在呼叫序號 ≥ L 的位置。y_fit_sha 與 seed_int 我重算過，正確。val_loss 等於 history 的最小值，loss 都有限（GF4 0.4455、GF6 0.5135、GF7 0.4768，第 1 個 epoch 最佳，共跑 2 個 epoch，與第一輪相同）。每筆訓練 1.20 / 0.15 / 0.16 秒。GF4 的 `unused_unchanged` 為 true；GF6、GF7 的兩個 gate 都改變。validation 上 gate 的最小與最大值：GF6 g0 0.024 / 0.977、gt 0.030 / 0.972；GF7 g0 0.016 / 0.985、gt 0.010 / 0.980，都在 (0, 1) 內。
- 沒有 test 指標：`gf_run.py` 沒有 AUROC、配對值或準確率的計算。`sp.test` 只用在筆數與 precheck 的場景互斥檢查。`gf_tests.py` 新增的配對值計算只在測試 5，用的是人工分數。試跑的兩份 log 只有 best epoch、validation loss、epoch 數與秒數。`complementarity/results/gated_fusion/` 還不存在。

## 4. 既有檔案與隱私

`git diff 5e523b9 HEAD -- audit/results complementarity/results` 為空。`5e523b9` 之後，`complementarity/src`、`scripts`、`tools` 下的變動全部是新增檔案。四個檔案與本筆記沒有主機名、伺服器路徑、使用者名、e-mail 或硬體序號（`@` 只出現在矩陣乘法與 bash 陣列）。

## 5. 問題清單（第二輪）

重大：無。次要：無。

細節：

1. 第一輪細節 4 仍未處理：計畫第 2 節稱 `checks.json`，程式寫的是 `precheck.json`。交付時在 README 說明即可。
2. 評估端（另一條線）的閘門會檢查 code_sha 與 GPU 型號，但不檢查 runner_sha。訓練端的 `--status` 與 DONE 已經檢查，所以不影響結果。
3. `check_fit_files` 會讀回每個 `.pt` 並重算雜湊，所以正式 run 的 `--status` 與每次啟動都要讀約 540 × 3.9 MB。只是比較慢，不影響結果。

## 6. 能否啟動正式訓練

可以。第一輪的問題都已解決，修正沒有帶進新的問題。官方的 `unit_tests.json` 與 `precheck.json` 能通過正式 run 的關卡，試跑也已用目前的程式重跑。啟動前仍須照規則執行 `gpu_status.sh` 選 GPU（不可用 server B 的 index 0），而且 540 次訓練都用同一個 GPU 型號。
