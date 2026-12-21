# Gated fusion 補充實驗：結果資料夾（run `gf25_v1`）

**地位：凍結後追加的探索性補充（exploratory supplement added after the freeze）。** 本實驗在 V4 的凍結時間（2026-12-21 18:00）之後才開始。規則寫在 [`docs/plan/PLAN_GATED_FUSION.md`](../../../docs/plan/PLAN_GATED_FUSION.md)，寫定時間早於任何程式與數字；執行紀錄在該計畫第 11 節。這個資料夾的內容不改變先前任何數字或結論：V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不變，本實驗也不與 E1、E2 合併下結論。

- 結果摘要：[`summary_zh.md`](summary_zh.md)
- 說明文件：[`docs/experiments/13_gated_fusion/README.md`](../../../docs/experiments/13_gated_fusion/README.md)
- 程式查核：[`gf_code_train.md`](../../../docs/experiments/05_audit/gf_code_train.md)、[`gf_code_eval.md`](../../../docs/experiments/05_audit/gf_code_eval.md)；結果的獨立重算（計畫第 5 節步驟 7）**通過**：[`gf_results.md`](../../../docs/experiments/05_audit/gf_results.md)（0 項重大、0 項次要）；結果文字、報告與海報的獨立查核**通過**：[`gf_final.md`](../../../docs/experiments/05_audit/gf_final.md)（0 項重大、5 項次要，已處理）。

（本檔寫於 2026-12-21 22:58，台北時間。）

## 1. 環境

| 項目 | 內容 | 來源 |
|---|---|---|
| 訓練裝置 | server D 的一張 NVIDIA GeForce RTX 4090；540 次訓練全部是這個型號；3 個 worker 共用這張 GPU，依（fold、seed）分工；每個 worker `setup_torch(1)` | `fits.csv` 的 `gpu_name`、`checks.json` 的 `gpu_model`、server 上的 `DONE` |
| torch | 2.10.0+cu128（540 個 fit 的 meta 都是這個版本；單元測試的兩個模式也是） | `checks.json` → `completeness_gate.torch_version`、`unit_tests.json` → `modes` |
| Python | 3.12.16。fit 的 meta 沒有記錄 Python 版本；這是訓練之後在 server D 上執行 `$COMP_PY --version` 得到的值（同一個環境） | 事後讀取，不在結果檔中 |
| CPU 工作 | 單元測試、開工前檢查、評估程式的自我測試與正式評估都在 server D 的 CPU 上（`CUDA_VISIBLE_DEVICES=""`、`nice -n 10`） | 計畫第 11 節 |

## 2. 實際執行的指令（依執行順序）

在 server 的鏡像目錄中先 `source complementarity/env.sh`（定義 `$COMP_PY`、`$COMP_WORK` 與 `PYTHONPATH`）。指令取自各程式開頭的說明與計畫第 11 節的紀錄；最後一步在本機執行。

```bash
# 1. 單元測試（CPU；程式版本 da0ad50；22:26:56 與 22:27:47 完成）-> $COMP_WORK/out/gated_fusion/gf25_v1/unit_tests.json
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_tests.py --synthetic
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_tests.py --real

# 2. 開工前的資料檢查（CPU）-> $COMP_WORK/out/gated_fusion/gf25_v1/precheck.json
#    第一次在 22:04–22:08（8b38e6c）；這裡的 precheck.json 是正式訓練 driver 的第 1 步重寫的（22:38:51，fc11153）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_run.py --precheck --run gf25_v1

# 3. 試跑（GPU；三組各 1 次：fold 0、seed 0、第一格設定、2 個 epoch；目錄 $COMP_WORK/gated_fusion/smoke/；
#    da0ad50 之後從空目錄重做）。GPU 由本機的 bash complementarity/tools/gpu_status.sh <MiB> 選定
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<gpu_status.sh 選出的 index>
nice -n 10 $COMP_PY -B complementarity/scripts/gf_run.py --smoke --resume

# 4. 評估程式的自我測試（CPU；239fc49；43 項全部通過，22:21）-> $COMP_WORK/out/gated_fusion/selftest_eval/eval_selftest.json
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --selftest

# 5. 正式訓練（tmux 內；22:38:49 開始，22:45:43 結束；第 3 個參數是 worker 數）
bash complementarity/tools/gf_driver.sh gf25_v1 <gpu_status.sh 選出的 index> 3
#    driver 依序執行：gf_run.py --precheck、--labels true --resume --workers 3、
#    --labels perm,bern --resume --workers 3、--status；540 次全部完成且 uniform=yes 才寫 DONE

# 6. 狀態（不計算任何指標）：STATUS complete=540 expected=540 uniform=yes
nice -n 10 $COMP_PY -B complementarity/scripts/gf_run.py --run gf25_v1 --status

# 7. 正式評估（CPU；只執行一次；22:51:52 開始，22:51:55 結束，程式自報 2.0 秒）
#    實際以 nohup 在背景執行，標準輸出與錯誤另存在 $COMP_WORK/audit_tmp/ 下；指令與參數如下，沒有其他參數
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --run gf25_v1 --require-complete

# 8. 本機：把小檔取回 complementarity/results/gated_fusion/，再用 sync.sh 提交（29f67fa）
bash complementarity/tools/fetch_gf.sh
```

`eval_log.txt` 只有這一次正式評估的兩行（閘門通過、完成）。沒有 `gate_report.json`，因為閘門通過。

## 3. 版本

| 項目 | commit 或雜湊 |
|---|---|
| 計畫寫定 | `95870dd`（2026-12-21 21:48） |
| 報告與海報封存 | `2b60914` |
| 評估端程式（`gf_eval.py`、`fetch_gf.sh`） | `32a583b`；第一輪查核 `4aae9e4`（未通過）；修正 `239fc49`；第二輪查核 `0ca269d`（通過） |
| 訓練端程式（`comp/gf.py`、`gf_tests.py`、`gf_run.py`、`gf_driver.sh`） | `8b38e6c`；第一輪查核 `4a22df8`（未通過）；修正 `da0ad50`（`comp/gf.py` 沒有改）；第二輪查核 `fc11153`（通過） |
| 正式訓練 | 540 次都在 `fc11153`（`fits.csv` 沒有這一欄；見 `checks.json` → `completeness_gate.commits`、`manifest.json` → `fit_code_commit`） |
| 程式雜湊 | `gf.py` 的 code_sha `c2a87bb8…`、`gf_run.py` 的 runner_sha `7f2df827…`、`gf_tests.py` 的 tests_sha `1d6a5fad…`（完整值在 `manifest.json` 與 `unit_tests.json`） |
| 設定雜湊 | config_sha `47b3c9a4c330a547034f3e6b3ee5b7fabfd820fb`（閘門重算相同） |
| 正式評估 | `40ce400`（工作目錄乾淨）；`gf_eval.py` 的 sha256 `c534585c5a3ddfb9b75711e0ed5b54396cdf5dbd63b7b8ac681f225f4b0943d1`，與 `239fc49` 的自我測試是同一個檔案。`fc11153` 到 `40ce400` 之間只改了計畫的文字 |
| 結果檔提交 | `29f67fa` |

## 4. 資料識別

| 項目 | 值 |
|---|---|
| `$COMP_WORK/rq3/dataset.npz` 的 sha256 | `e523d020a5c75580852c745255458bc7229832369b135b96f894088f26802204` |
| `$COMP_WORK/rq3/vis_dinov3_vitb16.npy` 的 sha256 | `e491d637918b1dbfe6c3a3fba6253dd01b48f0e09335d8c4026ab311368cebe5` |
| 兩者的對照 | 與 `audit/results/final_1223_v4/e1/manifest.json` 所記的輸入檔雜湊相同（`precheck.json`） |
| episode key 的順序 | keys_sha `1dc1d9e44ac64fd5bb1acafe4352db75971ec2ac`（每個 fit 檔與 `manifest.json` 都記錄） |
| 規模 | 3,000 筆 episode；影像特徵形狀 (3000, 25, 3072)；c = 25 的同場景配對 815 對、151 個場景、10 個任務 |
| 切分與種子 | 5 折，每折 train / validation / test = 1,920 / 480 / 600；split seed 20261215；perm 20261220；bern 20261221；bootstrap 種子 20261118，2,000 次，`scheme="init"` |

## 5. 時間與次數

- 正式訓練：2026-12-21 22:38:49 開始，22:45:43 結束（server 上的 `DONE`），沒有重啟、沒有錯誤。
- 540 次訓練的 `train_time_s` 合計 1092.7 秒（約 18.2 分鐘；true 332.1 秒、perm 382.7 秒、bern 377.9 秒）；每次 0.6 / 1.9 / 8.0 秒（最小 / 中位數 / 最大）。
- 正式評估：2026-12-21 22:51:52 到 22:51:55，程式自報 2.0 秒（`eval_log.txt`、`manifest.json` → `evaluated_at`）。
- 次數：540 次訓練（true、perm、bern 各 180 次；3 組 × 5 折 × 3 seeds × 4 格設定），全部 `status = ok`；選出 135 個模型（每種標籤 45 個）；缺 0 次。

## 6. 中斷後如何續跑

訓練已經全部完成，這一節只供重做或中斷時使用。

- 用同樣的參數再啟動 driver（`bash complementarity/tools/gf_driver.sh gf25_v1 <index> 3`），或直接 `gf_run.py --run gf25_v1 --labels <true|perm,bern> --resume --workers 3`。`--resume` 只略過「npz 讀得回來、config_sha 相同，而且 .pt 讀得回來、meta 相同、state dict 的 sha1 等於 meta 的 `state_sha1`」的訓練；其餘重做。
- 要停下來時，在 run 目錄放一個 `STOP` 檔；每個 worker 做完手上那一次就結束。
- 計畫第 4 節要求全部用同一個 GPU 型號：續跑時要用同一個型號，`--status` 印出 `uniform=yes` 才算一致；driver 只在 540 次都完成而且一致時寫 `DONE`。
- 正式評估已經執行過一次。若因程式錯誤必須重跑，`gf_eval.py` 要求 `--rerun-reason "<原因>"`，原因寫進 `eval_log.txt`，先前的輸出移到 `superseded_*` 子資料夾保留。

## 7. 檔案

| 檔案 | 內容 |
|---|---|
| `README.md` | 本檔 |
| `summary_zh.md` | 繁中摘要：首行狀態、兩張表、主結果、可以說與不能說的話、限制、可貼進 RQ4 的段落 |
| `tables_zh.md` | 評估程式產生的兩張表（三組 AUROC、比較與判讀），×100、一位小數 |
| `metrics.csv` | 每個（標籤、組別）的同場景 AUROC、95% 區間、各 seed 的值與標準差；含第一階段的 M4、M6、M7（`role = descriptive`）；0–1 尺度 |
| `contrasts.csv` | C1–C3（true、perm、bern）與 D1–D5 的差值、區間、水準條件、差值條件、負對照與判讀；0–1 尺度 |
| `per_task.csv` | 每個任務的配對數、場景數與三組的平均配對值（只作描述） |
| `fits.csv` | 540 次訓練，每次一列：唯一鍵、GPU 型號、最佳 epoch、執行的 epoch 數、validation loss、是否入選、耗時、狀態、`y_fit_sha`、參數量、完成時間 |
| `selected.csv` | 135 個入選模型：四格設定各自的 validation loss、最佳 epoch、gate 統計 |
| `gate_stats.csv` | 135 個入選模型在 validation 有效呼叫上的 gate 平均、最小與最大值（GF4 沒有 gate，欄位空白） |
| `oof_scores.csv.gz` | 每個（標籤、組別、seed）、每筆 episode 的 OOF 風險分數（呼叫 0–24 的最大值）；`row` 是 dataset 的列號 |
| `by_pair.csv.gz` | 815 對的逐對得分（1、0.5、0），每個（標籤、組別、seed）一欄，含第一階段的 M4、M6、M7；`scene` 欄是 500 個（任務、init）cell 依排序的索引（0–499），不是 init 編號 |
| `checks.json` | 完整性閘門、開工前檢查與單元測試的摘要、配對、切分與標籤、選模、OOF 覆蓋、第一階段重現、負對照的判定與 bern 診斷 |
| `precheck.json` | 開工前的資料檢查（計畫第 2 節；12 項） |
| `unit_tests.json` | 單元測試（計畫第 6 節；15 項，合成與真實資料兩個模式） |
| `manifest.json` | 版本、程式與輸入檔雜湊、設定、次數、各輸出檔的 sha256 |
| `eval_log.txt` | 評估程式的執行紀錄（只增不改） |

## 8. 不連 server 重算兩張表

定義（計畫第 7 節）：

1. 選模：每個（標籤、組別、fold、seed）在四格設定中取 validation loss 最低的一格，同值取設定名稱字典序最小者（`selected.csv`）。
2. 風險分數：每筆 episode 用「test 部分含有它的那一折」的入選模型，取呼叫 0–24 的 sigmoid 分數最大值（`oof_scores.csv.gz`）。
3. 配對值：失敗端分數比成功端高出 1e-6 以上記 1，相差不超過 1e-6 記 0.5，否則記 0；每個 seed 一欄（`by_pair.csv.gz`）。
4. AUROC：先逐對平均三個 seed 的配對值，再對 815 對平均；差值是逐對相減後再平均（D4 也逐對計算）。
5. 區間：500 個 cell 依（任務字串、init）排序；`numpy.random.default_rng(20261118)` 依任務順序在每個任務內以 multinomial 重抽 cell 2,000 次；每次的統計量 = Σ w·（cell 內配對值的和）/ Σ w·（cell 內的配對數）；取 2.5 與 97.5 百分位（`numpy.percentile` 的預設內插）。所有比較共用同一組權重。

點估計只需要 Python 標準函式庫：

```python
import csv, gzip, statistics as st
bp = list(csv.DictReader(gzip.open("complementarity/results/gated_fusion/by_pair.csv.gz", "rt")))
v = lambda lab, g: [st.mean(float(p[f"{lab}.{g}.s{s}"]) for s in range(3)) for p in bp]
auc = lambda lab, g: st.mean(v(lab, g))
print(auc("true", "GF7") - auc("true", "GF6"))   # C1；與 contrasts.csv 的 0.04764826... 相同
```

區間需要 numpy（不需要 server 上的資料）：

```python
import numpy as np
tasks = sorted({p["task"] for p in bp}); cl = sorted((t, i) for t in tasks for i in range(50))
gt = np.array([tasks.index(t) for t, _ in cl]); rng = np.random.default_rng(20261118)
W = np.zeros((2000, 500))
for t in np.unique(gt):
    idx = np.flatnonzero(gt == t); W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=2000)
gi = np.array([int(p["scene"]) for p in bp])
def ci(x):  # x: 逐對的值（815,）
    bt = (W @ np.bincount(gi, weights=x, minlength=500)) / (W @ np.bincount(gi, minlength=500))
    return np.percentile(bt, [2.5, 97.5])
print(ci(np.array(v("true", "GF7")) - np.array(v("true", "GF6"))))
```

這兩段程式在撰寫本檔時，於 server D 的 CPU 上用已提交的 `by_pair.csv.gz` 執行過：C1、C2、C3、GF7 與 perm 之下的 C1，點估計與區間都與 `contrasts.csv`、`metrics.csv` 的值相同；重建的 500 個 cell 與 `comp.pairs.cells()` 相同。這只是確認重算方法可行，不是計畫第 5 節步驟 7 的獨立重算。

## 9. 開工前的檢查

開工前的資料檢查（計畫第 2 節）寫在 `precheck.json`；計畫原本寫「寫進 `checks.json`」，實際由訓練端寫成 `precheck.json`，評估端再把每一項的通過與否彙整進 `checks.json` 的 `precheck`（計畫第 11 節的補充說明）。單元測試同樣在 `unit_tests.json`，摘要在 `checks.json` 的 `unit_tests`。
