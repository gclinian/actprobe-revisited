# X1 第一批：重現檢查與凍結的輸入（追加約定 A5）

**結論：A5 的三項檢查全部通過**（`complementarity/results/06_pairing/gate.json`，`passed: true`）。所以第一批的結果可以往下解讀（解讀見 [`results.md`](results.md)）。這一批屬於**探索性分析**（第一階段結果出來後才提出，見追加約定開頭的說明）。

單位：AUROC 用 0–1 尺度。區間是 2,000 次 percentile bootstrap，與第一階段使用同一組重抽樣本（`comp.pairs.boot_weights()`，亂數種子 20261118）。[init] 表示在各任務內以場景為單位重抽，[task] 表示以任務為單位重抽。

## 1. 檢查表

追加約定 A5 的原文：

> | Within-scene 配對數 | c = 13：1,190 對、188 個場景；c = 25：815 對、151 個場景，完全相同 |
> | 重現六個 AUROC | 上表六個數字與已提交的結果檔差距小於 0.0001，區間端點也相同 |
> | 加總 | Within-scene 與 Cross-scene 的配對數相加等於 Same-task；兩者的 AUROC 依配對數加權後還原 Same-task 的 AUROC |

| 檢查 | 標準 | 測得 | 通過 |
|---|---|---|---|
| Within-scene 配對數，c = 13 | 1,190 對、188 個場景 | 1,190 對、188 個場景 | 是 |
| Within-scene 配對數，c = 25 | 815 對、151 個場景 | 815 對、151 個場景 | 是 |
| Within-scene 配對與 `comp.pairs.build_pairs(c)` 相同 | 同一組配對 | 兩個時點都是同一組配對、同樣順序（`comp.pairing.eligible_pairs` 內的 assert） | 是 |
| 重現六個 LSTM AUROC（M4、M6、M7 × c = 13、25）與區間端點 | 差距小於 0.0001 | 最大差 2.2e-16（8 列 × 13 欄：點估計、[init] 與 [task] 的 95% 與 97.5% 端點、三個 seed、seed 間標準差） | 是 |
| 加總：配對數，c = 13 | n_within + n_cross = n_same-task | 1,190 + 26,062 = 27,252 | 是 |
| 加總：配對數，c = 25 | 同上 | 815 + 15,713 = 16,528 | 是 |
| 加總：AUROC 依配對數加權還原 Same-task AUROC | 還原 | 兩個時點、14 個監控器（M1–M7 × LSTM、LR）最大差 1.1e-16 | 是 |

「加總」中 AUROC 的還原檢查力道有限：within-scene 與 cross-scene 配對由同一份配對值分割而來，只要兩者正好把 same-task 配對分成兩半（不重複、不遺漏），依配對數加權還原 same-task 的 AUROC 就是代數恆等式。所以這項檢查只能抓到配對集合分割錯誤，抓不到分數本身的錯誤；分數的正確性由「重現六個 AUROC」那一項檢查。它是 A5 規定的檢查，照原文執行。

「8 列」：六個數字各比一次 `complementarity/results/03_rq3_vision/auroc_main.csv`，M4 另外再比一次 `complementarity/results/03_rq3_novision/auroc_main.csv`。來源：`gate_reproduction.csv`。差距在浮點精度內，因為兩邊讀的是同一批分數檔，配對與重抽樣本也相同。

被重現的六個數字（LSTM，三個 seed 平均，Within-scene = 原本的 Same-scene AUROC）：

| 監控器 | c = 13 | c = 25 |
|---|---:|---:|
| M4（A + P） | 0.588 | 0.696 |
| M6（A + P + V₀） | 0.589 | 0.631 |
| M7（A + P + V₀ + Vₜ） | 0.571 | 0.664 |

註：追加約定開頭的表把 c = 25 的 M6 寫成 0.632；結果檔的值是 0.63149，四捨五入到三位是 0.631（第一階段文件也寫 0.631）。這是追加約定表格的進位差異，不是資料不同；檢查比的是結果檔的原始值。

## 2. 加權 bootstrap 的單元測試

`complementarity/scripts/test_pairing.py`（7 個合成資料測試 + 真實資料測試，全部通過）：

| 測試 | 內容 |
|---|---|
| `pairs_hand_case` | 手算的小例子：同測試折限制、成功者仍在執行的規則、within / cross 標記、兩種排除數 |
| `bootstrap_matches_brute_force_init` | 把每一次重抽的資料集實際展開（被抽到兩次的場景變成兩份獨立的副本；同一場景的兩份副本之間不形成配對），逐一計算配對平均，與向量化的結果比較，3 組亂數世界 × 40 次重抽，全部、只取 within、只取 cross 三種子集都相同（差 ≤ 1e-12） |
| `bootstrap_matches_brute_force_task` | 同上，任務層級：任務被抽到 m 次就有 m 份副本，配對只在同一份副本內形成 |
| `wrong_weights_are_detected` | 故意用錯的權重（同場景配對用 wᵢ²、跨場景配對只用 wᵢ），結果必須與展開法不同，證明上面兩個測試抓得到權重錯誤 |
| `all_weights_one_is_plain_mean` | 權重全為 1 時等於配對數加權的普通平均 |
| `multi_value_and_differences` | 多個數值向量一起算與分開算相同；差值的分布等於分布的差 |
| `within_equals_comp_pairs_formula_synthetic` | 只有 within 配對時，與 `comp.pairs.bootstrap_distribution` 的公式相同 |
| `data_tests`（`--data`） | 真實資料：within 配對的重抽分布與 `comp.pairs.bootstrap_distribution` 逐值比較，兩個時點、兩種重抽方式最大差 0；cross 配對全部同任務、同測試折、不同場景；成功者在 c 時仍在執行 |

## 3. 凍結的輸入

`complementarity/results/06_pairing/run_info.json`（在任何表格產生前寫入；`gate`、`tables`、`midpoint` 每次執行前都重算分數檔與 `dataset.npz` 的 sha256，`b1_initial_risk.py` 在讀取前重算影像特徵檔的 sha256，與這個檔案不符就停止）：

執行的 commit：`run_info.json` 是在 commit `281e951` 寫入的（下表的 git commit）。`gate`、`tables` 與 `midpoint` 是在之後的 commit 上執行的；這些後來的 commit 只改了兩件事：gate 預期的比對列數（`9feee11`，一行：9 改成正確的 8，即六個數字各一列，加上 c = 13、25 的 M4 與 `03_rq3_novision/auroc_main.csv` 再比一次的兩列），以及圖（`6b1163f` 加入 `b1_figures.py`，之後的 commit 只改圖的版面）。計算本身沒有改變。因為這個列數錯誤，第一次執行 gate 時回報 FAILED；兩次執行中所有數值差距都在浮點精度內，失敗只來自列數條件。改正列數後重跑，gate 通過。另外，`b1_initial_risk.py` 在第一批之後（commit `1c9d818`）加上了影像特徵檔的 sha256 核對；在 server A 上以 CPU 重跑後，`initial_risk.csv`、`initial_risk_models.csv`、`initial_risk_identity.csv` 與重跑前逐位元組相同，影像特徵檔的 sha256 與 `run_info.json` 的紀錄相符。

| 項目 | 值 |
|---|---|
| git commit（server 上 mirror 的 HEAD） | `281e951` |
| 分數檔 | RQ3 主要 run 的 `scores/main/<probe>-<group>-c<c>.npz`，probe ∈ {lstm, lr}，group ∈ M1–M7，c ∈ {13, 25}，共 28 個，各自的 sha256 列在 `run_info.json` |
| 使用的陣列 | `score`（每筆 episode 只用它所屬測試折的模型）；`score_allfolds` 從未讀取 |
| 資料集 | `dataset.npz` 的 sha256 與 episode 順序指紋（`dataset_keys_sha1`）；每個分數檔的 `keys` 與 `test_fold` 都 assert 與資料集相同，`test_fold` 也與 `comp.data.folds()` 相同 |
| 影像特徵（初始風險檢查） | `vis_dinov3_vitb16.npy` 的 sha256 |
| 比對用的第一階段結果檔 | `03_rq3_vision/auroc_main.csv`、`03_rq3_novision/auroc_main.csv` 的 sha256 |
| cutoff | 13、25 |
| training seed | LSTM 0、1、2；LR 只有一次（記為 seed 0） |
| 同分容許值 | 學習式 1e-6；STAC-Single 0（完全相等，與第一階段相同） |
| bootstrap | 2,000 次，種子 20261118，[init] 與 [task]，95% 與 97.5%；兩組權重矩陣的 sha256 也記錄在檔中 |

## 4. 如何重跑

見 [`results.md`](results.md) 最後一節。檢查本身：

```bash
source <mirror>/complementarity/env.sh; export CUDA_VISIBLE_DEVICES=""
nice -n 10 $COMP_PY -B complementarity/scripts/test_pairing.py --data
nice -n 10 $COMP_PY -B complementarity/scripts/b1_pairing.py freeze
nice -n 10 $COMP_PY -B complementarity/scripts/b1_pairing.py gate     # 未通過時 exit 1，tables / midpoint 會拒絕執行
```
