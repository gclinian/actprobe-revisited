# ReAP 其餘四折的置換：執行準備（PLAN_1223_V4_DIAG 第 5.3 節）

- **地位：事後（post hoc）、探索性、只作描述。** 這份文件只是準備：**沒有啟動任何訓練**，也沒有建畫面快取。是否啟動由主流程依第 5.3 節的三個條件決定。
- 寫定時間：2026-12-20 15:56（台北時間）。程式：commit `c37155e`（`complementarity/scripts/v4_diag_reap_perm.py`、`v4_diag_reap.py perm_eval`），`4adb2b9` 只改了 `v4_diag_reap.py` 的 CSV 數字格式。
- 不論結果如何，V4 的判定不變；ReAP 沒有同架構的無影像對照，不拆算影像的貢獻。

## 1. 啟動條件（第 5.3 節，三項都要成立；這份準備不判斷前兩項）

1. S 與 A 已通過查核；
2. B 已在執行，預計在 12/21 06:00 前完成；
3. 四折的訓練預計在 12/21 08:00 前完成。依第 4 節的估計，從啟動到四折訓練完成約 2 小時 55 分（含畫面快取），所以**最晚在 12/21 04:45 前啟動**才合第 3 項（留約 20 分鐘餘裕）。

## 2. 做法：與 fold 0 完全相同，只換折

- 標籤：`comp.v4_train.fit_labels_v4(d, sp, 'perm', 0)`，即 `default_rng([20261220, fold, 0])`，train 與 validation 各自在任務內置換（`v4_reap_perm.permuted_result`，原樣呼叫）。種子慣例與 fold 0 相同：fold 進入亂數，training seed 固定為 0。
- 訓練與評分：原樣呼叫 `v4_reap_perm.prepare`、`stage`、`score_test`（官方程式、設定、10,000 步 × 2 個 stage、seed 0、bTWA 選模、stage-2 sigmoid 在 call 0..24 的最大值）。
- 唯一的不同是**寫入的位置**：`v4_reap_perm.py` 會寫進 E2 的工作區（`$COMP_WORK/v4/e2`），而這次規定它只能讀。`v4_diag_reap_perm.py` 在 import 時把轉接程式的 `e2_root()` 換到 `$COMP_WORK/v4/diag/reap/v4/e2`（shadow），裡面以符號連結唯讀地指向 E2 的 `reap`（官方 clone 與 DINOv2-L）、`data`（真實標籤的切分檔與動作統計）、`runs`（真實標籤的 run，只用來確認已完成）；快取、置換的切分檔、run、逐次分數都寫在 shadow。小型輸出寫在 `$COMP_WORK/out/final_1223_v4/diagnostics/reap/perm53/`。
- **已做的檢查（2026-12-20，在 15:53 與 15:54 兩次讀取的時間之間；CPU；commit `c37155e` 的 mirror）**：`v4_diag_reap_perm.py check` 在 shadow 中重做 fold 0 的準備，結果與 E2 外洩檢查**逐位元相同**：六個切分與設定檔（train、calibration、validation、test、normalization、adapter）、`labels_f0_s0.json`，以及兩個 stage 的設定檔（只差資料夾字串）。檢查後 E2 工作區的內容沒有變（沒有新增 `cache` 資料夾）。
- 評估：四折都評分之後，`v4_diag_reap.py perm_eval` 對每一折（含已有的 fold 0）列出置換標籤與同折、seed 0 的真實標籤模型在該折 170 對左右的同場景 AUROC 與區間（`perm_folds.csv`，id `VD-REAP-53-{PERM|TRUE}-F{f}S0`），只作描述。程式已 commit；任何一折的分數檔缺少時它拒絕執行。

## 3. 輸入與資源

| 項目 | 內容 |
|---|---|
| 畫面快取 | E2 之後已刪除，需重建：`$COMP_WORK/v4/diag/reap/v4/e2/cache/frames224.u8`（21.5 GB，71,570 次呼叫 × 2 個鏡頭 × 224 × 224 × 3）與 `frames224_index.npz`；由 `$COMP_WORK/frames`（唯讀）建成。E2 實測 448 s（CPU 8 個 worker）。之後用 `selftest` 確認快取畫面經官方前處理後與原畫面逐位元相同 |
| 唯讀輸入 | `$COMP_WORK/rq3/dataset.npz`、`$COMP_WORK/frames`、`$COMP_WORK/v4/e2/{reap,data,runs}` |
| GPU 記憶體 | 試跑實測尖峰約 4.6 GB（`external_method.md` 第 9.2 節）；`gpu_status.sh` 用 8,000 MiB 當門檻（與 E2 相同） |
| 磁碟（共用磁碟） | 快取 21.5 GB + 每折約 0.93 GB（只留 `best.pt`、`final.pt`；fold 0 的置換 run 是 929 MB）≈ 25 GB。15:56 時共用磁碟約 1.6 TB 可用 |
| 不用 | server B（兩張 RTX 3090 保留給 B 項；index 0 永遠不用）、server C（與他人的工作共用；E2 在它上面每次 5,906–6,069 s，比 server D 慢約 22–24%） |

## 4. 每折的預計時間（由 E2 的實測推算，`fits.csv`、`scores/timing.jsonl`、`perm/timing.jsonl`）

| 項目 | server A（RTX 5090） | server D（RTX 4090） |
|---|---|---|
| 一個 fold × seed 的訓練（兩個 stage 合計） | 3,314–3,579 s（6 次） | 4,799–4,887 s（5 次）；fold 0 的置換 run 4,778 s |
| Test 評分（一折約 14,300 次呼叫） | 58–59 s | 82–83 s |

建議分配（訓練的 GPU 型號與該折 seed 0 的真實標籤模型相同；評分的 GPU 型號與該折 seed 0 的 E2 test 評分相同）：

| fold | 真實標籤 seed 0：訓練／評分 | 置換：訓練 | 置換：評分 |
|---|---|---|---|
| 1 | D（4090）／A（5090） | D | A |
| 2 | A（5090）／A（5090） | A | A |
| 3 | C（4090）／D（4090） | D | D |
| 4 | A（5090）／D（4090） | A | D |

- server A 依序做 fold 2、4：約 2 × 3,580 = 7,160 s；server D 依序做 fold 1、3：約 2 × 4,890 = 9,780 s。兩台同時進行。
- 合計（牆上時間）：畫面快取 + selftest 約 10 分鐘，訓練約 2 小時 43 分（由 server D 決定），評分約 3 分鐘，評估不到 1 分鐘：**約 2 小時 55 分**。若 server A 或 D 不能用，只用一張 RTX 4090 時四折約 5.4 小時，只用 server A 時約 4.0 小時。
- 時間是估計，沒有對這次的工作量測；共用磁碟的讀取速度可能使實際時間較長。

## 5. 指令（server 上；`<repo>` 是共用磁碟上的 mirror）

每次派工前先在本機執行 `bash complementarity/tools/gpu_status.sh 8000`，把時間與選擇（例如「server A, index 0」）寫進紀錄；啟動後用 `nvidia-smi` 確認行程在指定的 index。

```bash
# 0. 一次性（server A，CPU）
cd <repo> && source complementarity/env.sh
W=complementarity/scripts/v4_diag_reap_perm.py
mkdir -p $COMP_WORK/v4/diag/reap/logs
nice -n 10 $COMP_PY -B $W setup
nice -n 10 $COMP_PY -B $W check                     # 必須全部為 true
nice -n 10 $COMP_PY -B $W frames --workers 8        # 約 450 s
nice -n 10 $COMP_PY -B $W selftest

# 1. 訓練（server A：fold 2、4；server D：fold 1、3），各在 tmux 中依序執行
#    server A：
tmux new -d -s v4d-reap-perm 'cd <repo> && source complementarity/env.sh && export CUDA_VISIBLE_DEVICES=0 && for F in 2 4; do nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap_perm.py train --fold $F; done > $COMP_WORK/v4/diag/reap/logs/train_serverA.log 2>&1'
#    server D：
tmux new -d -s v4d-reap-perm 'cd <repo> && source complementarity/env.sh && export CUDA_VISIBLE_DEVICES=0 && for F in 1 3; do nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap_perm.py train --fold $F; done > $COMP_WORK/v4/diag/reap/logs/train_serverD.log 2>&1'

# 2. 四折都完成後才評分（score 在任何一折未完成時拒絕）
#    server A：fold 1、2；server D：fold 3、4
export CUDA_VISIBLE_DEVICES=0
nice -n 10 $COMP_PY -B $W score --fold F

# 3. 評估（CPU）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap.py perm_eval

# 本機：取回
bash complementarity/tools/fetch_v4.sh diagnostics
```

`.jsonl` 不會被 `fetch_v4.sh` 取回（`perm53/timing.jsonl`、`perm53/train_timing.jsonl`），需要時另外複製。

## 6. 執行期間的規則

- 訓練期間不看任何 test 分數；評分在四折都完成之後一次做完（與 E2 相同）。
- 若到 12/21 08:00 仍有未完成的折，只評估已完成且已評分的折，並寫明缺少哪一折與原因；不依結果的方向追加或停止。
- 置換標籤的模型檔在評估後可以刪除（PLAN 第 0 節第 3 項：只保留逐次分數），畫面快取保留到 12/23 交件之後再刪。
- 結果只與同折、seed 0 的真實標籤模型並列描述，不合併成新的估計量，也不用來校正任何 V4 的數字。
