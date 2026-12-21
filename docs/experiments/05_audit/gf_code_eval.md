# Gated fusion 評估端程式的獨立查核（gf_code_eval）

- 查核者：gfexameval（獨立查核，沒有參與實作）
- 時間：2026-12-21 22:15（台北時間）
- 對象：commit `32a583b` 的 `complementarity/scripts/gf_eval.py`（sha256 `6e99f16a…c4ad`，與 server 鏡像的檔案相同）、`complementarity/tools/fetch_gf.sh`；server 上的 self-test 目錄 `$COMP_WORK/gated_fusion/selftest_eval/` 與 `eval_selftest.json`（32 項全部通過，commit `32a583b`，code_clean true）。
- 依據：[`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) 第 2、5（步驟 6）、7、8 節，[`PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md) 第 3.5 節判讀第 2 點，協調者寫定的共用檔案格式。
- 範圍限制：沒有對 `gf25_v1` 或 `smoke` 執行 `gf_eval.py`，沒有讀取這兩個 run 的任何 fit 檔。所有計算只用 self-test 的合成 run（人工分數）與第一階段既有的 M4、M6、M7 分數。CPU 工作在 server D（負載最低）以 `CUDA_VISIBLE_DEVICES=""` 執行；scratch 只在 `$COMP_WORK/audit_tmp/gfexameval/`。

## 結論

**未通過（not_pass）：1 項重大、3 項次要、4 項細節。** 正式模式（`--require-complete`）的計算全部與計畫一致，我用自己的程式重算到 1e-12 以內；重大問題只出現在備用的 `--allow-incomplete` 模式。

## 1. 逐行閱讀（對照計畫）

| 項目 | 結果 |
|---|---|
| 完整性閘門 | 在讀任何逐呼叫分數之前執行（`gate()` 只讀 meta、part、keys_sha 與 npz 標頭；`read_percall` 是唯一讀分數的地方，在閘門之後）。內容：run.json 的鍵、run 名、smoke = false、config_sha、settings 的每個值（含重算資料雜湊）；恰好 540 個預期 id、沒有多餘的 npz；每個 fit 的成員、dtype 與形狀、36 個 meta 鍵、id 欄位、lr/wd、status、config_sha、keys_sha、c、max_epochs、val_loss 等於 history 的最佳值與最小值、.pt 存在、n_train/n_val/n_test、part 等於 `make_split`；GF4 gate 欄位為 null 且 unused_unchanged 為 true；只有一個 code_sha 與一個 GPU 型號；每個（標籤、fold、seed）的 y_fit_sha 唯一、與 `fit_labels_v4` 重算相同、perm/bern 不等於 true；precheck.json、unit_tests.json 通過；eval_selftest.json 通過且由同一個檔案寫出。符合計畫。 |
| 選模 | `min(CFGS, key=(val_loss, cfg))`，與 `rq3_train.select_config` 的規則相同；只用 validation loss。 |
| OOF | 每個入選模型只取它的 part == test 的列，並斷言這些列的 `d.fold` 等於該 fold、每個 episode 每個 seed 恰好一個分數。 |
| 分數 | `rq3_train.running_max_at(x, 25)`：呼叫 0–24 的最大值，NaN 略過。 |
| 配對值 | `comp.pairs.pair_value_matrix`，tol 1e-6（差 > tol 記 1，|差| ≤ tol 記 0.5）；逐 seed 計算，再逐對平均三個 seed，最後對配對平均。 |
| 區間 | `bootstrap_distribution(…, "init")`，權重是 `boot_weights()`（2,000 次，種子 20261118），所有列共用；`percentile_ci` 95%。差值與 D4 都先逐對計算再重抽，不相減端點。 |
| 第一階段 | `comp.v3.oof(g, 25)`，episode 順序與資料集比對；正式表用 `A-25-wi-M4/M6/M7`（第 33–35 行：within-scene、cutoff 25、LSTM、三個 seed 的平均、815 對），以 `float_precision="round_trip"` 讀未四捨五入值；點估計與兩端都比到 1e-9；不一致時 D1–D5 與第一階段列標為缺資料。 |
| 負對照與讀法 | `level_ok = perm 兩組 ci_lo <= 0.5`；`diff_ok = ci_lo <= 0 <= ci_hi`；讀法 `lo > 0` 高於、`hi < 0` 低於、其餘無法區分；都用未四捨五入值。perm/bern 列是「對照」，D 列「僅描述」。符合第 7 節與第 10 節第 8 點。 |
| bern 診斷 | 只對未通過水準條件的模型：bern ci_lo > 0.5，或 bern 點估計 ≥ perm ci_lo（落在區間之內或之上）→「與真實成敗無關的偏高，未見外洩」，否則疑似外洩。符合 V4 計畫第 3.5 節判讀第 2 點。 |
| 四捨五入 | 只在 `tables_zh.md`，由未四捨五入的值 ×100 取一位一次。csv 用 `%.17g`。 |
| 隱私 | 輸出前把環境路徑、HOME、主機名與使用者名替換掉，輸出後再掃描一次；我另外掃描 self-test 的全部輸出（含 gz），沒有命中。 |
| 重跑保護與紀錄 | eval_log.txt 只附加；完成過正式評估後，沒有 `--rerun-reason` 就拒絕（exit 3）；有理由時舊輸出移到 `superseded_*` 保留。 |

## 2. 用我自己的程式重算合成 run

我的程式不匯入 gf_eval，也不用 `comp.pairs` 的統計函式；只用 `build_pairs(25)` 的配對清單與 `boot_weights()["init"]` 的權重。自己做選模、逐 episode 的 OOF 迴圈（fold 取自資料集，並確認與 part 相同）、配對比較、加權平均的重抽分佈與線性內插的百分位數。

| 比對 | 結果 |
|---|---|
| 選模（135 個） | 0 個不同；最低值同分的有 56 個 |
| oof_scores.csv.gz（9 組 GF + 3 組第一階段） | 最大差 0 |
| by_pair.csv.gz（逐對、逐 seed） | 最大差 0；f_row、s_row 相同 |
| metrics.csv（12 列：點、兩端、三個 seed） | 最大差 4.4e-16 |
| contrasts.csv（14 列：點、兩端） | 最大差 3.9e-16 |
| 讀法、水準條件、差值條件、負對照 | 全部相同（C1 高於、C2 無法區分、C3 低於；perm/bern 對照；D 僅描述） |
| bern 診斷 | perm 沒有任何組未通過水準條件，checks.json 寫「不需要」，與我的結果相同 |

## 3. Self-test 的判斷與變異測試

每個 mutant 是 gf_eval.py 的 scratch 副本，只把工作目錄指到我的 scratch，其餘一字不改後套用一處變更，再跑 `--selftest`。

| 變異 | self-test 是否失敗 | 失敗的項目 |
|---|---|---|
| 未變更（基準） | 否（32/32 通過） | — |
| M1 先平均三個 seed 的分數再比較 | 是 | seed_mean_before_pair_mean 等 |
| M2 用下一個 fold 的模型 | 是 | oof_assembly 等 8 項 |
| M3 拿掉平手容差（tol 0） | 是 | auroc_05_ties_within_tol 等 6 項 |
| M4 水準條件改成 `< 0.5` | 是 | control_and_reading_rule_branches 等 |
| M5 差值由兩組的區間端點相減 | 是 | metrics_contrasts_second_implementation |
| M6 閘門有問題也不停 | 是（self-test 中斷，不寫 eval_selftest.json） | — |
| M7 同分時取較大的設定名 | 是（self-test 中斷） | — |
| M8 bern 診斷改成 `>` | 是 | bern_diagnostic_branches |
| M9 running max 只取 24 次呼叫 | 是 | oof_assembly 等 |
| M10 差值條件改成嚴格不等式 | 是 | control_and_reading_rule_branches 等 |
| M11 只平均兩個 seed | 是 | seed_mean_before_pair_mean 等 |
| M12 讀法改成 `lo >= 0` | 是 | control_and_reading_rule_branches 等 |
| M13 拿掉 y_fit_sha 與 `fit_labels_v4` 重算的比對 | **否** | — |
| M14 第一階段容差放寬到 1e-6 | 是 | phase1_mismatch_marks_D_missing |
| M15 正式模式不檢查缺檔 | **否** | — |

M13、M15 沒被抓到的原因：self-test 的 `gate_y_fit_sha_mismatch` 只改一個檔，被「同一組 y_fit_sha 唯一」攔下；`gate_missing_fit` 只缺一個檔，被「每組 12 個」攔下。這兩條檢查本身是對的：我在合成 run 的 scratch 副本上用未修改的程式另外測試，把同一個（perm、fold 2、seed 1）的 12 個檔改成一致但錯誤的 y_fit_sha，閘門以「與 `fit_labels_v4` 重算不同」停下；把（bern、fold 3、seed 0）的 12 個檔全部拿掉，閘門以「12 個預期檔案缺少」停下；兩者都是 exit 2、讀分數 0 次、沒有 metrics.csv。另外也測了 smoke = true、多一個 tmp npz、val_loss 與 history 不符、part 來自別的 fold：都在讀分數之前停下。有效呼叫出現 NaN 時，在閘門之後的結構檢查停下，沒有產生指標。

## 4. 第一階段的參考值（自己的程式，未四捨五入）

| 正式表列 | 我的重算（點、下界、上界） | official_table.csv | 最大差 |
|---|---|---|---|
| A-25-wi-M4 | 0.6957055214723926、0.6487923934015174、0.7398213831944617 | 0.6957055214723926、0.6487923934015172、0.7398213831944621 | 4.4e-16 |
| A-25-wi-M6 | 0.6314928425357874、0.5878996388269994、0.6760388714058025 | 0.6314928425357874、0.5878996388269991、0.6760388714058025 | 2.2e-16 |
| A-25-wi-M7 | 0.6642126789366052、0.6158867234312669、0.7103086858844079 | 0.6642126789366052、0.6158867234312669、0.7103086858844079 | 0 |

這些是已發表的舊數字。三列都在 1e-9 以內。

## 5. fetch_gf.sh

來源是鏡像的 `complementarity/work/out/gated_fusion/gf25_v1/`（等於 server 上的 `$COMP_WORK/out/gated_fusion/gf25_v1/`），目標是 `complementarity/results/gated_fusion/`。只複製 md、csv、csv.gz、json、json.gz、tsv、txt、png、pdf，3 MB 以下，含 `superseded_*`；沒有 `--delete`，兩邊都不刪檔。主機名與路徑只從 hosts.env 讀，不印出。規則與既有的 fetch_v4.sh 相同。

## 6. 既有檔案與隱私

`git diff 5e523b9 HEAD` 只有新增的檔案，以及協調者改的 `docs/archive/README.md`（索引，不屬於本 track）。沒有改到 `audit/results/`、`complementarity/results/` 或任何既有程式。gf_eval.py、fetch_gf.sh 與 commit `32a583b` 的訊息中沒有主機名、絕對路徑、使用者名、e-mail 或硬體序號（程式中的 `"/home/"` 是掃描用的字串）。

## 7. 發現

### 重大

1. **`--allow-incomplete` 在 perm 已完成時仍把 C1–C3 記為暫不判定。** `_evaluate_after_gate` 寫 `perm_complete = "perm" in complete_labels and mode == "formal"`，所以這個模式一律走「control not complete」，`tables_zh.md` 首行也寫「對照未完成，所有 C 比較暫不判定」。計畫第 7 節只在「任一條件未成立，或 perm 的訓練未完成」時記為暫不判定；bern 只供診斷，缺 bern 時第 7 節仍可判定（水準條件不成立時才需要 bern，而程式已會回報「bern not complete: diagnostic not possible」）。實測：合成 run 拿掉（bern、fold 3、seed 0）的 12 個檔、perm 完整，三個 C 都是「not judged / control not complete」，而依計畫應是高於、無法區分、低於。只影響備用模式（第 5 節說算力中斷時優先完成 true，這個情況可能發生），正式模式不受影響。建議：改成 `perm_complete = "perm" in complete_labels`，首行文字依實際缺的標籤做法寫，並在 self-test 加「只缺 bern」的一例。

### 次要

1. 兩項 self-test 通過的理由不是它名稱所說的檢查（M13、M15 未被抓到，見第 3 節）。檢查本身我已另外確認有效；建議 self-test 補上「整組 12 個檔一致但錯誤的 y_fit_sha」與「缺整組 12 個檔」兩例。
2. 重跑保護只看 eval_log 中的「completed」。正式評估若在寫出 metrics.csv 之後才失敗（例如隱私掃描），下一次正式評估不需要 `--rerun-reason` 就能執行（實測：第二次 exit 0，第一次的輸出保留在 `superseded_*`，失敗也記在 log）。計畫第 5 節步驟 6 要求因程式錯誤重跑時記錄原因；目前不會遺失結果，但原因不會被強制記下。
3. 閘門之後的分數結構檢查失敗時，不寫 gate_report.json，而且先前的輸出已經被移到 `superseded_*`；原因只在 eval_log.txt 與 stderr。

### 細節

1. fetch_gf.sh 的 `--max-size=3m` 會不出聲地略過較大的檔。合成 run 的 oof_scores.csv.gz 約 0.9 MB，正式結果應該也在範圍內；拉回後宜確認 oof_scores.csv.gz 與 by_pair.csv.gz 都在。
2. 閘門沒有檢查 meta 的 `seed_int` 等於 `rq3_train.seed_int(seed, fold, 25)`，也沒有要求 GF6 與 GF7 的 `n_params` 相同（只記在 checks.json）；`device`、`torch_version` 也沒有檢查。這些主要由訓練端保證。
3. M6、M7 讓 self-test 中途丟出例外，而不是記成 FAIL；因為 eval_selftest.json 不會寫出，正式模式仍會拒絕，結果是安全的。
4. 合成 run 的對照列都是退化區間（perm 的區間恰為 [0.5, 0.5]、差值 [0, 0]），端到端只測到邊界；各分支另由 11 個人工案例覆蓋，兩者合起來足夠。

## 8. 沒有做的事

- 沒有修改 gf_eval.py 或 fetch_gf.sh（由實作者修正）。
- 沒有讀 `gf25_v1`、`smoke` 的 fit 檔，沒有對它們執行 gf_eval.py。
- 沒有驗證訓練端實際寫出的檔案是否通過閘門（需要正式或試跑的檔案，不在本次範圍）。
