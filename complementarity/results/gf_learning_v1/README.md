# 訓練輪次與資料量的補充實驗：結果資料夾（run `gf_learning_v1`）

**地位：追加的探索性訓練診斷（exploratory training diagnostic added after all earlier results）。** 這是 RQ4（「影像在動作與手臂狀態之外是否有額外價值？」）的追加實驗，在所有先前結果（含 `gf25_v1`）都已看過之後才提出，沿用同一批 rollout 與同一批 test 場景，沒有獨立的新測試集。設定、比較、負對照與讀法寫在 [`docs/plan/PLAN_GF_LEARNING.md`](../../../docs/plan/PLAN_GF_LEARNING.md)（2026-12-22 13:46 寫定，早於任何程式與數字）與它第 13 節的執行紀錄。本資料夾不改變任何先前的數字或結論。

- 結果摘要：[`summary_zh.md`](summary_zh.md)
- 說明文件：[`docs/experiments/14_gf_learning/README.md`](../../../docs/experiments/14_gf_learning/README.md)
- 程式查核：[`gfl_code_train.md`](../../../docs/experiments/05_audit/gfl_code_train.md)（訓練端）、[`gfl_code_eval.md`](../../../docs/experiments/05_audit/gfl_code_eval.md)（評估端）。結果的獨立重算（計畫第 6 節第 7 步）：[`gfl_results.md`](../../../docs/experiments/05_audit/gfl_results.md)。第 1 輪（12/22 17:31，`8b63a72`）除了 `tables_zh.md` 之外與每一個結果檔都一致；`tables_zh.md` 有 4 格印成置換對照列的值；寫表函式修正後只重寫這一個檔，沒有第二次評估（見下一節）；第 2 輪（18:12，`30c5859`）通過（0 major、1 minor、4 nit）。

（本檔寫於 2026-12-22 17:25，台北時間。）

（2026-12-22 18:01 更新：`tables_zh.md` 的更正、大檔分段提交、置換第 1–4 組逐筆分數的位置、計畫文件雜湊的說明。）

（2026-12-22 18:16 更新：獨立重算兩輪的結果；開工前檢查的項數改為 12；訓練裝置「一張」補上出處；第 2 節補上第 12 步；第 3 節說明 `--tables-only` 的例外。）

## tables_zh.md 的更正

- **錯在哪裡。** 正式評估（17:12）寫出的 `tables_zh.md` 有 4 行印成置換第 0 組（對照）的值，而不是真實標籤的值：第 58 行（表 3 規則 A100，25% 的 GF7 − GF4，即 B-D25）、第 61 行（表 3 規則 A100，100% 的 GF7 − GF4，即 B-D100）、第 63 行（表 3 的 B-DD）、第 102 行（表 4，25% 子集 1 的 GF7 − GF4）。`contrasts.csv`、`metrics.csv`、`checks.json`、圖 B 與同一檔的表 2、表 7 都正確。
- **原因。** 寫表的函式 `tables_zh()` 為表 3、表 4 以比較代號（`id`）建索引；置換第 0 組的對照列與判讀列共用同一個代號，後讀到的對照列蓋掉了真實標籤列。
- **誰、何時發現。** 評估步驟在結果提交（`822ae03`）之後自己發現並回報；結果的獨立重算（`docs/experiments/05_audit/gfl_results.md`，`8b63a72`）逐格比對 `tables_zh.md` 時也找到同樣的 4 格。
- **如何更正（沒有第二次評估）。** 協調者決定（計畫第 13 節 17:48）只改寫表函式並重寫這一個檔案。`gf_learning_eval.py` 在 `40b0de2` 有三處改動：(1) 表 3、表 4 只在 `labels = true` 的列裡查代號；(2) 新的模式 `--tables-only --reason`：要求輸出目錄已有一次完成的正式評估（`eval_log.txt`），只讀評估寫出的 `metrics.csv`、`contrasts.csv`、`perm_replicates.csv`、`training_summary.csv`、`checks.json`、`manifest.json`，不開任何訓練結果檔或分數檔，不寫 `eval_log.txt`，不算是一次評估；(3) 自我測試加 3 項（共 59 項，在 `40b0de2` 的鏡像上全部通過）。之後在 server D 的 CPU 上執行一次（17:59）：

```bash
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 \
    --tables-only --reason "<一句原因，原文在 tables_fix.json>"
```

- **如何確認。** 執行前後各列一次輸出目錄所有檔案的 sha256：只有 `tables_zh.md` 改變，另外多了 `superseded_tables/tables_zh.md` 與 `tables_fix.json`；`eval_log.txt`（仍是兩行）、`manifest.json`、`checks.json` 與每個 csv 的位元組都沒變。`manifest.json` 列的 19 個檔案，除了 `tables_zh.md` 之外都與它記錄的 sha256 相同，舊檔在 `superseded_tables/` 的 sha256 就是 `manifest.json` 記錄的 `tables_zh.md`（`b13b1d0d…`）。新舊兩檔 `diff` 只有第 58、61、63、102 行。表 3、表 4 的 35 個差值格（每個 GF7 − GF4 與每個差中之差）都等於 `contrasts.csv` 真實標籤列四捨五入一次的值。另外，把舊的索引放回去的程式，從同樣的 csv 產生的檔案與原本寫錯的檔案逐位元相同，表示這次重寫只改了索引這一件事。
- **新的 4 格**（表的數字格式）：第 58、102 行 -2.9 [-7.5, 1.7]；第 61 行 -2.8 [-6.8, 1.0]；第 63 行 0.0 [-4.8, 4.9]。
- **檔案。** 原本寫錯的檔案原樣保留在 [`superseded_tables/tables_zh.md`](superseded_tables/tables_zh.md)；紀錄在 [`tables_fix.json`](tables_fix.json)（時間、原因、新舊兩檔的 sha256、寫出各檔的程式 sha256 與 commit、改動的行）。
- 這次更正沒有重新讀取任何 test 分數，沒有重算任何指標；所有數字都來自正式評估已寫出的 csv。

## 1. 環境

| 項目 | 內容 | 來源 |
|---|---|---|
| 訓練裝置 | server D 的一張 NVIDIA GeForce RTX 4090；2,460 次訓練全部是這個型號；5 個 worker 共用這張 GPU，依 (fold, seed) 分工 | 型號：`fits.csv` 的 `gpu_name`、`manifest.json` 的 `gpu_model`、`checks.json` → `uniformity`。一張：結果檔只記錄型號；「一張」的出處是 server 上 run 目錄的 driver log（`logs/driver_20261222_145851.log`）：整個 run 只有一次 `driver start`，四批都在同一個 `CUDA_VISIBLE_DEVICES` 值下由 driver 啟動 worker，沒有重啟 |
| torch | 2.10.0+cu128（每個 fit 的 meta；單元測試的兩個模式也是） | `checks.json` → `uniformity.values.torch_version`、`unit_tests.json` → `modes` |
| Python | 3.12.16。fit 的 meta 沒有記錄 Python 版本；這是正式評估之後在 server D 上執行 `$COMP_PY --version` 得到的值（同一個環境） | 事後讀取，不在結果檔中 |
| CPU 工作 | 單元測試的合成模式、開工前檢查、評估程式的自我測試、正式評估與出圖都在 CPU 上（`CUDA_VISIBLE_DEVICES=""`、`nice -n 10`）；正式評估在 server D | 各程式開頭的說明、`eval_log.txt` |

## 2. 實際執行的指令（依執行順序）

在 server 的鏡像目錄中先 `source complementarity/env.sh`（定義 `$COMP_PY`、`$COMP_WORK` 與 `PYTHONPATH`）。指令取自各程式開頭的說明、driver、server 上的 log 與查核紀錄。時間都是 2026-12-22 台北時間。

```bash
P="nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning.py"

# 1. 計畫檔（CPU；14:05:29）-> $COMP_WORK/gated_fusion/gf_learning_v1/plan.json 與輸出目錄的 plan.json
CUDA_VISIBLE_DEVICES="" $P --write-plan --run gf_learning_v1

# 2. 量時間（GPU；14:09，1d29931；worker 數 1、4、8 各一次，每次 20 輪的短訓練，不寫任何 fit 檔）
#    -> timing_runs.json；再由 --timing-report 寫出 timing.json（14:10:11，eadeeec；只是估計）
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<gpu_status.sh 選出的 index>
$P --timing --workers <W> --epochs 20
$P --timing-report

# 3. 單元測試（訓練端修正 37c4a42 之後重跑；合成 14:42:07 CPU，真實 14:42:35 RTX 4090；16 項全部通過）
#    -> $COMP_WORK/out/gf_learning/gf_learning_v1/unit_tests.json
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_tests.py --synthetic
nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_tests.py --real --device cuda

# 4. 試跑（GPU；14:43:02–14:43:18，37c4a42；目錄 $COMP_WORK/gated_fusion/gf_learning_smoke/）
#    三組各一次 3 輪短訓練、中斷後恢復與重啟的檢查，以及 2 次跑滿 100 輪（GF7 100%、GF4 25%）核對候選；不計算任何 test 指標
$P --smoke

# 5. 開工前的資料檢查（CPU）-> precheck.json、splits.csv
#    這裡的 precheck.json 是正式訓練 driver 第 1 步重寫的（14:58:53，fa02f4c；12 項全部通過；`checks.json` → `precheck.n_flags` = 13 是另把整體的 `passed` 也算一個旗標）
CUDA_VISIBLE_DEVICES="" $P --precheck --run gf_learning_v1

# 6. 正式訓練（tmux 內；server D 的 RTX 4090；14:58:51 開始，17:01:51 結束；第 3 個參數是 worker 數；批次預設 K1,K2,K3,K4）
bash complementarity/tools/gf_learning_driver.sh gf_learning_v1 <gpu_status.sh 選出的 index> 5
#    driver 依序執行：--precheck；每一批 --batch <B> --resume --workers 5，接著 --status；
#    該批全部完成、一致（一種 GPU 型號、一個 code_sha、一個 runner_sha、一個 torch 版本）
#    而且到目前為止整個 run 都一致時，才寫 DONE_<B>

# 7. 狀態（不計算任何指標）：STATUS complete=2460 expected=2460 uniform=yes；K1–K4 各自 complete 且 uniform
$P --run gf_learning_v1 --status

# 8. 評估程式的自我測試（CPU；15:04–15:08，6325b23；合成資料，56 項全部通過）
#    -> $COMP_WORK/out/gf_learning/gf_learning_selftest/eval_selftest.json
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --selftest

# 9. 正式評估（CPU；server D；只執行一次；17:12:08 開始，17:12:34 結束，程式自報 23.3 秒；鏡像在 a71fd74）
#    實際以 nohup 在背景執行，標準輸出與錯誤另存在 $COMP_WORK/audit_tmp/ 下；參數只有下面這些
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 --formal

# 10. 出圖（CPU；先在 a71fd74 畫一次；圖 B 左格的橫軸範圍修正（只改版面）之後在 9090d51 重畫；兩次 check_drawn 都通過）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_figs.py --dir $COMP_WORK/out/gf_learning/gf_learning_v1

# 11. 本機：把小檔取回本資料夾，再用 sync.sh 提交（822ae03）
bash complementarity/tools/fetch_gf_learning.sh

# 12. 只重寫 tables_zh.md（CPU；server D；17:59，40b0de2；不是評估，見最前面「tables_zh.md 的更正」）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 \
    --tables-only --reason "<一句原因>"
```

- 第 9 步之前有一次沒有啟動成功的嘗試（17:11:37）：包裝指令切到錯的工作目錄，Python 回報找不到程式檔並以代碼 2 結束。評估程式沒有執行，`eval_log.txt` 沒有任何紀錄、沒有讀任何分數。`eval_log.txt` 只有正式評估的兩行（閘門通過、完成）。沒有 `gate_report.json`，因為閘門通過。
- 第 2 步的量測是在訓練端修正（37c4a42）之前做的；那次修正只改了 runner 與測試，`gfl.py` 沒有改，量測只用來決定 worker 數。試跑建議 8 個 worker；正式訓練用 5 個，因為當時兩張 RTX 4090 都有別人的工作（計畫第 13 節 17:01 的偏離一）。

## 3. 中斷後如何續跑，與如何確認完整

訓練已經全部完成，這一節只供重做或中斷時使用。

- **續跑的單位是一次訓練（一個 fit）**，不存訓練途中的斷點（計畫第 12 節第 1 點）。一次訓練約 3.0–30.5 秒（`fits.csv` 的 `train_time_s`，中位數 12.4 秒），而且從它的種子重跑會得到逐位元一致的結果（單元測試 6s、6r），所以沒寫完的訓練直接從頭重跑。
- 用同樣的參數再啟動 driver：`bash complementarity/tools/gf_learning_driver.sh gf_learning_v1 <index> 5 [K1,K2,K3,K4]`，或對單一批次 `$P --run gf_learning_v1 --batch <B> --resume --workers 5`。`--resume` 只略過「npz 完整讀得回來、`config_sha`、`code_sha`（`gfl.py`）、`runner_sha`（`gf_learning.py`）都等於目前的值，而且 .pt 讀得回來、各候選權重的 sha1 等於 meta 的 `cand_state_sha1`」的訓練；其餘重做。結果檔先寫暫存檔再原子改名，寫到一半的檔不會被當成完成。
- 要停下來時，在 run 目錄（`$COMP_WORK/gated_fusion/gf_learning_v1/`）放一個 `STOP` 檔；每個 worker 做完手上那一次就結束。
- **確認完整**：`$P --run gf_learning_v1 --status` 對每一批印出 `BATCH <B> complete=n expected=n uniform=yes|no`，最後一行 `STATUS complete=… expected=… uniform=…`；它不計算任何指標。driver 只在某一批 `complete = expected` 而且一致時寫 `DONE_<B>`。正式訓練用一種 GPU 型號（計畫第 6 節第 4 步），續跑時也要用同一個型號，否則 `uniform=no`，不會寫 `DONE`。
- 正式評估已經執行過一次。評估程式只要在 `eval_log.txt` 看到任何一次通過閘門的評估，之後每一次評估（不論模式）都要 `--rerun-reason "<原因>"`，原因寫進 `eval_log.txt`，先前的輸出移到 `superseded_*` 子資料夾保留。例外是 `--tables-only`：它不是評估，不讀分數、不寫 `eval_log.txt`，用 `--reason` 而不是 `--rerun-reason`；`superseded_tables/tables_zh.md` 或 `tables_fix.json` 已經存在時它會拒絕執行（以代碼 3 結束），所以實際上只能用一次。另外，`superseded_tables/` 與 `tables_fix.json` 不在評估程式的 `OUTPUT_FILES` 裡，日後若以 `--rerun-reason` 再評估，它們不會被移進 `superseded_<時間>/`（計畫不再評估）。

## 4. 版本

| 項目 | commit 或雜湊 |
|---|---|
| 計畫寫定 | `6e9746a`（2026-12-22 13:46）；基準 `6242152` |
| 訓練端程式（`comp/gfl.py`、`gf_learning.py`、`gf_learning_tests.py`、`gf_learning_driver.sh`） | `1d29931`；第一輪查核（未通過，3 項 major 都是測試缺口）；修正 `37c4a42`（`gfl.py` 沒有改）；第二輪查核 `fa02f4c`（通過） |
| 評估端程式（`gf_learning_eval.py`、`gf_learning_figs.py`、`fetch_gf_learning.sh`） | `26eebd8`、`67b00ef`、`aeba9b4`（圖的版面另有 `7e5b189`、`cc82a86`、`cc975d2`、`ecb0f9a`）；第一輪查核（未通過，1 項 major：單次評估的防護）；修正 `6325b23`；第二輪查核 `a046e45`（通過，2 項 minor 都是測試缺口） |
| 圖的版面修正（正式評估之後） | `9090d51`：圖 B 左格橫軸從 38 起，讓子集 3 的空心記號不被切掉；畫的內容沒有改 |
| 程式雜湊（所有 fit 都一樣） | code_sha `00f050b3…`（`gfl.py`）、runner_sha `60c8fdde…`（`gf_learning.py`）、tests_sha `b8e7c1a0…`；完整值在 `manifest.json` 與 `unit_tests.json` |
| 設定雜湊 | config_sha `f31c21d1cad08eb52c4b40a3d516925068e00ebd`（閘門重算一致；輸出目錄的 `plan.json` 與 run 目錄的一致） |
| fit 記錄的 commit | K1 `fa02f4c`；K2、K3 `71d6575`；K4 `a046e45`（`manifest.json` → `fit_code_commits`） |
| 正式評估 | 鏡像在 `a71fd74`（工作目錄乾淨，`evaluation_code_clean = true`）；`gf_learning_eval.py` 的 sha256 `7f4b901d16da9eb704ebe71529a065bc9cebca8c814e24055f220a5c24970fad`，與 `6325b23` 的自我測試是同一個檔案 |
| 結果檔提交 | `822ae03`（圖在 `9090d51` 畫） |

**為什麼 fit 記錄了三個 commit。** 每個 fit 的 meta 記錄的是它開始時 server 鏡像的 commit。訓練期間其他工作線（報告、海報、查核紀錄、計畫紀錄）持續 commit，`sync.sh` 每次都把鏡像往前推，所以 K1 開始時是 `fa02f4c`，K2、K3 是 `71d6575`，K4 是 `a046e45`。這三個 commit 之間，訓練用到的檔案（`gfl.py`、`gf_learning.py` 與它們 import 的模組）沒有改動；2,460 個 fit 的 `code_sha` 與 `runner_sha` 都只有一個值（`checks.json` → `uniformity`）。`DONE_<B>` 檔裡的 `commit` 是寫 DONE 那一刻的鏡像版本，所以 `DONE_K1` 寫的是 `71d6575`，不是 K1 的 fit 記錄的 `fa02f4c`。

**計畫文件的雜湊。** `plan.json` 記錄的 `plan_doc_sha256` 是 12/22 14:00 前後的計畫文件（`3de2ffcc…`，`f838656` 的版本；`plan.json` 寫於 14:05:29）。之後計畫文件只在第 13 節追加有日期的紀錄，所以檔案雜湊跟著改變：正式評估時是 `0cefa8e8…`（`checks.json` → `completeness_gate.plan_json`），之後又追加了紀錄。閘門記錄這個差異但不檢查它。第 0–12 節（設計、選模、比較、判讀規則）在 `6e9746a` 之後沒有任何改動，可用 `git diff 6e9746a -- docs/plan/PLAN_GF_LEARNING.md` 核對：只有一段從第 191 行（第 13 節）開始的新增，沒有刪除的行。

## 5. 資料識別

| 項目 | 值 |
|---|---|
| `$COMP_WORK/rq3/dataset.npz` 的 sha256 | `e523d020a5c75580852c745255458bc7229832369b135b96f894088f26802204` |
| `$COMP_WORK/rq3/vis_dinov3_vitb16.npy` 的 sha256 | `e491d637918b1dbfe6c3a3fba6253dd01b48f0e09335d8c4026ab311368cebe5` |
| 兩者的對照 | 與 `audit/results/final_1223_v4/e1/manifest.json` 所記的輸入檔雜湊一致（`precheck.json`） |
| episode key 的順序 | keys_sha `1dc1d9e44ac64fd5bb1acafe4352db75971ec2ac`（每個 fit 檔與 `manifest.json` 都記錄） |
| 規模 | 3,000 筆 episode；影像特徵形狀 (3000, 25, 3072)；c = 25 的同場景配對 815 對、151 個場景、10 個任務 |
| 切分與種子 | 5 折，每折 train / validation / test = 1,920 / 480 / 600；split seed 20261215；置換 20261220（第 0 組沿用 `gf25_v1`，第 1–4 組 `default_rng([20261220, fold, seed, r])`）；子集種子 20261222、20261223、20261224；bootstrap 種子 20261118，2,000 次，`scheme = "init"` |
| 子集 | 每折每任務 32 個訓練場景，取前 8 / 16 / 24 / 32 個，即每折 80 / 160 / 240 / 320 個場景、480 / 960 / 1,440 / 1,920 筆；實際的場景編號與成敗分布在 `splits.csv` |

## 6. 時間與次數

- 正式訓練：2026-12-22 14:58:51 開始（driver），17:01:51 結束；server D，5 個 worker，沒有重啟、沒有錯誤。各批（`DONE_<B>` 與 driver log）：

| 批次 | 內容 | 開始 | 結束 | 完成 / 預定 | `train_time_s` 合計（秒） |
|---|---|---|---|---:|---:|
| K1 | A（180）＋ B（360），真實標籤 | 14:58:53 | 15:34:01 | 540 / 540 | 9,749.4 |
| K2 | 置換第 0 組：GF4、GF7 × 25%、100% | 15:34:01 | 15:45:29 | 240 / 240 | 3,062.4 |
| K3 | 另外兩組子集（真實標籤） | 15:45:29 | 16:15:20 | 720 / 720 | 7,535.3 |
| K4 | 置換第 1–4 組 | 16:15:20 | 17:01:51 | 960 / 960 | 12,627.7 |

- 2,460 次訓練的 `train_time_s` 合計 32,974.7 秒（約 9.2 小時，5 個 worker 並行）；每次 3.0 / 12.4 / 30.5 秒（最小 / 中位數 / 最大）。
- 正式評估：17:12:08 到 17:12:34，程式自報 23.3 秒（`eval_log.txt`、`manifest.json` → `evaluated_at`）。
- 次數：完成 2,460 / 預定 2,460（K1 540、K2 240、K3 720、K4 960），`status = ok` 的 2,460 次；缺 0 次、失敗 0 次；四批都整批完成，早於計畫第 6 節的截止時間（19:30），所以全部納入正式評估。
- 選出的模型：每種規則（A10、A100、A-rank、U700）各 615 個（41 個「標籤 × 組別 × 比例 × 子集」條件 × 5 折 × 3 seed），共 2,460 列（`selected.csv`）；評估的模型組（arm）164 個。

## 7. 檔案

| 檔案 | 內容 |
|---|---|
| `README.md` | 本檔 |
| `summary_zh.md` | 繁中摘要：首行狀態、實驗 A 與 B 的表、判讀、對照、可以說與不能說的話、沒有做的事 |
| `tables_zh.md` | 評估程式產生的 7 張表（×100、一位小數）；表 3、表 4 的 4 行在 17:59 以 `--tables-only` 更正，見本檔開頭「tables_zh.md 的更正」 |
| `superseded_tables/tables_zh.md` | 正式評估原本寫出的 `tables_zh.md`（有 4 行寫錯），原樣保留供對照 |
| `tables_fix.json` | `--tables-only` 的紀錄：時間、原因、新舊兩檔與兩個程式的 sha256、commit、改動的行、35 個差值格的核對 |
| `metrics.csv` | 每個模型組（標籤、組別、比例、子集、規則）的同場景 AUROC、95% 區間、各 seed 的值與標準差；另含 6 列參考值（`gf25_v1` 的 GF4、GF6、GF7，第一階段的 M4、M6、M7）；0–1 尺度 |
| `contrasts.csv` | 8 項判讀比較（真實標籤）、同樣 8 項在置換第 0 組之下的對照列，與 45 項描述性比較：差值、區間、水準條件、差值條件、負對照、五組置換中不符合的組數、判讀；0–1 尺度 |
| `perm_replicates.csv` | 五組置換（第 0–4 組）各自的 8 項比較與 16 個模型組的水準、水準條件與差值條件 |
| `per_seed.csv` | 每個模型組三個訓練 seed 各自的 AUROC 與標準差 |
| `fits.csv` | 2,460 次訓練，每次一列：唯一鍵、批次、GPU 型號、四種候選各自的輪次與 validation 值、A10 是否觸發停止與停止輪次、過度擬合跡象、validation 配對數、耗時、狀態、`y_fit_sha`、是否入選 |
| `selected.csv` | 2,460 列入選結果（每個條件 × fold × seed × 規則一列）：入選的設定、候選輪次、更新次數，以及四格設定各自的 validation BCE、AUROC 與輪次 |
| `training_summary.csv` | 每個條件 60 次訓練的摘要：A10 觸發停止的比例、各候選輪次的四分位數、過度擬合跡象的比例 |
| `ucheck.csv.gz` | 每次訓練在累積更新 50、100、…、700 的 validation BCE（U700 用） |
| `by_pair.csv.gz` | 815 對的逐對得分：每個模型組一欄，值是三個 seed 的配對值（1、0.5、0）的平均；另有 `pair_id`、`scene`（500 個（任務、init）cell 依排序的索引，0–499）、`task`、`f_row`、`s_row` |
| `checks.json` | 完整性閘門、開工前檢查與單元測試的摘要、分數結構與 validation AUROC 的重算、配對、切分與標籤、候選與選模、OOF 覆蓋、與 `gf25_v1` 的同機回歸、參考列、負對照與五組置換 |
| `manifest.json` | 版本、程式與輸入檔雜湊、設定、次數、各輸出檔的 sha256（含分段提交的兩個大檔與留在 server 的 `oof_scores_perm_reps.csv.gz`）；`tables_zh.md` 那一項是正式評估原本寫出的檔案（現在在 `superseded_tables/`） |
| `eval_log.txt` | 評估程式的執行紀錄（只增不改）：兩行 |
| `plan.json` | 寫定的設定、種子、工作清單與批次、預定比較、評估規則（14:05:29） |
| `precheck.json` | 開工前的資料檢查（`checks` 裡 12 項，全部通過） |
| `unit_tests.json` | 單元測試（16 項，合成 8 項、真實資料 8 項，全部通過） |
| `splits.csv` | 每折、每個子集、每個任務的訓練場景編號、筆數與成敗數 |
| `timing.json`、`timing_runs.json` | 試跑的時間量測與據此的估計（估計，不是量測結果；只用來決定 worker 數） |
| `fig_A.pdf`、`fig_A.png` | 圖 A：100% 資料、真實標籤；三組各一欄；train BCE、validation BCE、validation 同場景 AUROC 隨輪次的變化（四格設定各一條線，15 個 fold × seed 的中位數與四分位帶），最下列是 A10 停止輪次與四種規則選中權重的輪次 |
| `fig_B.pdf`、`fig_B.png` | 圖 B：左格是 A100 規則下 GF4、GF7 的 test 同場景 AUROC 對每折訓練場景數（80、160、240、320），右格是 GF7 − GF4 與 95% 區間；空心記號是子集 2、3 |
| `history.csv.gz.part-aa`–`-ac`、`oof_scores.csv.gz.part-aa`–`-ae` | `history.csv.gz`（6,752,851 bytes）與 `oof_scores.csv.gz`（11,120,527 bytes）超過 `leak_check.sh` 的 3 MB 上限，所以切成每份最多 2,500,000 bytes 的分段提交（3 份與 5 份）。合併：`bash complementarity/tools/gf_learning_bigfiles.sh join`；比對：`bash complementarity/tools/gf_learning_bigfiles.sh verify`（合併到暫存目錄，sha256 與 `manifest.json` 不同時以代碼 1 結束）。合併後的 sha256 與 `manifest.json`、server 上的檔案相同（`df71c2fc…`、`f9868ae7…`）。前者是每次訓練每一輪的紀錄（圖 A 用），後者是每個模型組、每個 seed、每筆 episode 的 OOF 風險分數（真實標籤與置換第 0 組）。合併出的整檔不提交；`fetch_gf_learning.sh` 取回後會自動切段、比對並刪掉整檔 |
| `oof_scores_perm_reps.csv.gz` | 依設計留在 server 的 `$COMP_WORK/out/gf_learning/gf_learning_v1/`（置換第 1–4 組的 OOF 分數）；sha256 在 `manifest.json`。`by_pair.csv.gz` 只有真實標籤與置換第 0 組的欄，所以 `perm_replicates.csv` 與「對照不穩定」背後的組數只能在 server 上從這個檔（或原始 fit 檔）重算，不能只靠 repo 裡的檔案 |

server 上的 run 目錄 `$COMP_WORK/gated_fusion/gf_learning_v1/`（約 31 GB）有 `plan.json`、`DONE_K1`–`DONE_K4`、`logs/`，以及每次訓練的 `fits/<id>.npz`（meta、四種候選對 3,000 筆 episode 的逐次分數、part、hist、ucheck、keys_sha）與 `fits/<id>.pt`（候選權重，同一份權重只存一次）。id 的格式是 `gl-<labels>-<group>-p<PCT>-u<U>-f<fold>-s<seed>-<cfg>`。

## 8. 不連 server 重算一個比較

定義（計畫第 2、5 節；`PLAN_GATED_FUSION.md` 第 7 節）：

1. 選模：每個（標籤、組別、比例、子集、fold、seed）與每種規則，在四格設定中依 validation 的值選一格：A10、A100、U700 取該候選 validation BCE 最低者，同值取設定名稱字典序最小者；A-rank 取 validation 同場景 AUROC 最高者，同分依序取 BCE 較低、輪次較早、設定名稱較小者（`selected.csv`）。
2. 風險分數：每筆 episode 用「test 部分含有它的那一折」的入選模型，取該候選呼叫 0–24 的 sigmoid 分數最大值。
3. 配對值：失敗端分數比成功端高出 1e-6 以上記 1，相差不超過 1e-6 記 0.5，否則記 0；三個 seed 逐對平均後就是 `by_pair.csv.gz` 的一欄。
4. AUROC 是該欄對 815 對的平均；差值與差中之差都先逐對相減，再對配對平均。
5. 區間：500 個 cell 依（任務字串、init）排序；`numpy.random.default_rng(20261118)` 依任務順序在每個任務內以 multinomial 重抽 cell 2,000 次；每次的統計量 = Σ w·（cell 內配對值的和）/ Σ w·（cell 內的配對數）；取 2.5 與 97.5 百分位。所有比較共用同一組權重。

例：A-DD = (A-D100) − (A-D10) = [GF7(A100) − GF4(A100)] − [GF7(A10) − GF4(A10)]（100% 資料、真實標籤）。點估計只需要 Python 標準函式庫：

```python
import csv, gzip, statistics as st
bp = list(csv.DictReader(gzip.open("complementarity/results/gf_learning_v1/by_pair.csv.gz", "rt")))
col = lambda a: [float(p[a]) for p in bp]
x = lambda a, b: [u - v for u, v in zip(col(a), col(b))]
d100 = x("true-GF7-p100-u0-A100", "true-GF4-p100-u0-A100")   # A-D100
d10 = x("true-GF7-p100-u0-A10", "true-GF4-p100-u0-A10")      # A-D10
d25 = x("true-GF7-p025-u1-A100", "true-GF4-p025-u1-A100")    # B-D25
print(st.mean(u - v for u, v in zip(d100, d10)))   # A-DD；contrasts.csv 的 0.0044989775051124765
print(st.mean(u - v for u, v in zip(d100, d25)))   # B-DD；contrasts.csv 的 0.00040899795501021585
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
print(ci(np.array(d100) - np.array(d10)))   # A-DD 的區間
```

撰寫本檔時（17:25 前後），第一段在本機以 Python 3 標準函式庫、第二段在 server D 的 CPU 上，都用已提交的 `by_pair.csv.gz` 執行過：A-DD 的點估計 0.004498977505112476、區間 [−0.004146745381726464, 0.013165229834194433]，B-DD 的點估計 0.0004089979550102238、區間 [−0.04784511965051337, 0.04924715909090907]，GF7（A100、100%）的 AUROC 與區間，都與 `contrasts.csv`、`metrics.csv` 的值一致到浮點數的最後一兩位（相加順序不同）。換算成 ×100、一位小數：A-DD 0.4 [-0.4, 1.3]，B-DD 0.0 [-4.8, 4.9]。這只是確認重算方法可行，不是計畫第 6 節第 7 步的獨立重算。

## 9. 哪些數字是本回合新增的，哪些是先前的結果

- **本回合新增的探索性結果（追加的探索性訓練診斷）**：`metrics.csv` 中 `labels` 為 `true`、`perm0`–`perm4` 的所有列；`contrasts.csv` 與 `perm_replicates.csv` 的所有列（REG-* 與 REF-M 是新舊之間的描述性對照）；`training_summary.csv`、`fits.csv`、`selected.csv`、圖 A 與圖 B。
- **先前的結果，只作參考**：`metrics.csv` 中 `ref-gf25_v1-GF4`、`ref-gf25_v1-GF6`、`ref-gf25_v1-GF7`（Gated Fusion 補充實驗 `gf25_v1`，[`../gated_fusion/`](../gated_fusion/README.md)）與 `ref-phase1-M4`、`ref-phase1-M6`、`ref-phase1-M7`（第一階段）。評估程式從原本的檔案重算這 6 列，與 `complementarity/results/gated_fusion/metrics.csv` 的差為 0（`checks.json` → `reference_gf25_v1`、`reference_phase1`）。
- **重現而不是新結果**：100% 資料、真實標籤、A10 規則的 180 個 fit，與 `gf25_v1` 逐位元一致（180 / 180 個格子、45 / 45 次選模；`checks.json` → `regression_vs_gf25_v1`），所以本回合的 A-D10 與 A-E10 就是 `gf25_v1` 的 C2 與 C1 的值。它們在本回合是 A-D10（判讀比較）與 A-E10（描述）；`gf25_v1` 原本的判讀不變（C1 GF7 − GF6 4.8 [0.4, 8.7] 高於；C2 GF7 − GF4 -3.3 [-7.3, 0.6] 無法區分；C1 在置換標籤下 4.5 [-0.3, 9.3]）。
