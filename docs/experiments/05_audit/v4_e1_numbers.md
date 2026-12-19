# 查核：V4 實驗一（E1）的數字（獨立 examiner）

- 查核者：獨立 examiner（標籤 `e1num`）。範圍：E1 的選模、OOF 分數、815 對的配對值、`table_e1.csv` 的每一列、`by_pair.csv.gz` 的每一格、六個既有數字（C5）、訓練的完整性與配對（抽樣清單、標籤、配對池、重配被去掉的比例）、第 3.5 與 3.7 節的判讀、`exp1_ranking.md` 的每個數字與 id、人工核對的程式片段、repo 的完整性與私人識別字。訓練程式的逐行檢查不在本查核的範圍。
- 時間：2026-12-19 15:29–15:35（台北時間）。對象：commit `9da0522`（HEAD）；基準：`97d093f`（V4 開始前）。
- 地位：E1 是**探索性**的。本查核不改任何程式、結果檔或文件，只新增這份紀錄。
- 做法：自己寫的程式（沒有 import `comp.v4_train` 或 `v4_eval.py`），在 server B 上只用 CPU（`CUDA_VISIBLE_DEVICES=""`）執行，輸出只寫到工作區的 `audit_tmp/v4_e1_num/`。讀的是 server 上的 908 個模型檔（`v4/e1/models/*.npz`）與 server 上的結果檔；server 上 16 個結果檔的 sha256 與 repo 中的 16 個檔逐一相同。`comp.pairs` 與 `comp.v3` 只用來取得 815 對（`build_pairs(25)`）、既有的 OOF 分數（`v3.oof(g, 25)`）與重抽權重（`boot_weights()`，2,000 × 500）；`comp.rq3_data` 只用來讀 `dataset.npz`、切分（`make_split`）。選模、running max、配對值、seed 平均、AUROC、差值、percentile 區間、三種標籤、配對池、抽樣、重配、抽樣清單的 sha1、被去掉的比例與判讀，都是自己實作。沒有用 GPU。

**結論：通過。** 沒有 blocker、沒有 major；兩個 minor、三個 nit（第 7 節）。所有數字都由原始檔重算得到，與實作者的結果逐位元相同。

| 項目 | 判定 |
|---|---|
| 1. 選模與 OOF 分數 | 通過：227 組 (arm, 標籤, 組別, fold, seed) 的選擇 0 個不同；908 列 `fits.csv` 與模型 meta 0 個不同；`oof_scores.csv.gz` 的 162,000 格與重算的值最大差 0.0（逐位元相同） |
| 2. 結果表與逐對檔 | 通過：`table_e1.csv` 的 46 列估計量（點估計與區間上下界）最大差 0.0；points 與讀法 0 個不同；`by_pair.csv.gz` 的 44,010 格 0 個不同；六個既有數字最大差 3.7e-16（門檻 1e-9） |
| 3. 完整性與配對 | 通過：908 次訓練，件數與計畫相符；GPU 型號只有 RTX 3090；`y_fit_sha` 與抽樣清單的 sha1 都與自己重建的相同；所有抽樣都在該折 train；被去掉的比例與 `pair_pool.csv` 相同 |
| 4. 判讀與文件 | 通過：由未進位的上下界重新套用第 3.5、3.7 節，結果與 `readings.json`、`exp1_ranking.md` 與實作者的報告相同；文件中 62 組「值 [下界, 上界]（id）」0 個不同；人工核對的程式片段輸出與預期完全相同 |
| 5. 完整性 | 通過：相對 `97d093f` 只有新增的檔與允許的修改；私人識別字 0 筆 |

## 1. 選模與 OOF 分數

- 模型檔：908 個 `.npz`、908 個 `.pt`；每個 `.npz` 的 `keys_sha` 都等於 `dataset.npz` 的 episode 順序；每個 `part` 陣列都等於 `rq3_data.make_split(d, fold).part(N)`；五折的 test 場景與 `splits.json` 相同。
- **選模**：每一組 (arm, 標籤做法, 組別, fold, seed) 都有完整的四格設定（0 組不完整）。自己依 validation BCE（meta 的 `val_loss`）最低、同值依設定名稱排序重選：227 組，與 `selected.csv` 的 227 列 0 組不匹配、設定 0 個不同、模型 id 0 個不同、validation BCE 最大差 0.0。最佳與次佳的 validation BCE 最小相差 7.8e-6，沒有完全同值，所以同值規則沒有被用到。
- **`fits.csv`**：908 列；`val_bce`、`best_epoch`、`epochs_run`、`gpu`、`y_fit_sha`、`sched_sha1`、`n_dropped_run`、`n_draws_run`、`init_sha1`、`lam` 與 `selected` 欄，和模型 meta 或自己的選模比對，0 個不同。
- **OOF 分數**：每一組完整的組合（15 個選中的模型；C1 (ii) 的 `bce0.true.M4`、`bce0.true.M7` 各只有 1 個，沒有 OOF 分數，與實作者相同），以 test 折模型的逐次 sigmoid 在 call 0..24 取 running max（跳過不存在的呼叫）。`oof_scores.csv.gz`（以 round-trip 精度讀入）有 54 個分數欄（15 個 arm × 標籤 × 組別 + 3 個既有的 `stored.true.*`，各 3 個 seed）、3,000 列；`row` 與 `test_fold` 欄正確；162,000 格與重算的值最大絕對差 **0.0**，0 格不是逐位元相同。`stored.true.*` 欄等於 `comp.v3.oof(g, 25)`。

## 2. 結果表、逐對檔與六個既有數字

- **測試配對**：`comp.pairs.build_pairs(25)` 是 **815 對、151 個場景、10 個任務**；每對兩端在 `dataset.npz` 的 `cell_id` 都等於配對的場景索引。
- **配對值**：失敗端分數 − 成功端分數 > 1e-6 計 1，|差| ≤ 1e-6 計 0.5，其餘計 0；每個 seed 分別計算，先對 3 個 seed 平均，再對 815 對平均。
- **區間**：自己由重抽權重 W（2,000 × 500，`comp.pairs.boot_weights()["init"]`，seed 20261118，各任務內以場景為單位）計算每次重抽的加權平均 = (W · 各場景配對值的和) ÷ (W · 各場景的配對數)，取 2.5 與 97.5 百分位（`numpy.percentile` 的線性內插）。差值與差值的差值都先在每一對上相減，再用同一組重抽。
- **`by_pair.csv.gz`**：815 列 × 60 欄；`pair_index`、`pair_id`、`scene`、`task`、`f_row`、`s_row` 與 `build_pairs(25)` 的順序完全相同；54 個配對值欄的 44,010 格與自己的配對值 **0 格不同**。
- **`table_e1.csv`**：52 列。46 列估計量自己逐一重算（真實標籤下 BCE、Hybrid 的 M4、M6、M7；Δ4、Δ6、Δ7；G(BCE)、G(Hybrid)、I；Hybrid 與 BCE 下的 M7 − M6、M6 − M4 與它們的變化；SS-c、ST-c 的 M4、M7、G(SS-c)、G(ST-c)、J、G(ST-c) − G(BCE)、各模型的 SS-c − ST-c；置換標籤與 Bernoulli 標籤下 Hybrid 與 λ = 0 的 M4、M7、各模型的 Hybrid − λ = 0、G(Hybrid)、G(λ = 0) 與 I）。**最大差是 0.0**（點估計與上下界都逐位元相同；差最大的五列都是 0）。`value_pts`、`lo_pts`、`hi_pts` 由未進位的值進位一次（`Decimal`、四捨五入）0 個不同；`reading` 欄（AUROC 對 0.5、差值對 0）0 個不同；每列的 `n_pairs`、`n_scenes`、`n_tasks` 都是 815、151、10。另外 6 列描述性的比例（`V4-E1-DROP-SHARE-*`）見第 3 節。
- **六個既有數字（C5）**：由既有 OOF 分數重算 `A-25-wi-M4`、`-M6`、`-M7`、`-M7mM4`、`-M7mM6`、`-M6mM4`，與 `complementarity/results/09_phase2_summary/official_table.csv` 的點估計與區間上下界相比，最大差分別是 1.1e-16、1.1e-16、0、9.2e-17、3.7e-16、2.4e-16（門檻 1e-9），**通過**。
- **BCE 欄的來源**：`table_e1.csv` 的 `V4-E1-BCE-*` 列與 Δ、G(BCE)、I 都用既有的 OOF 分數（`source_selector` 是 `stored.true.*`；`manifest.json` 的 `bce_source` 是 `stored`），符合計畫第 2 節（C1 (ii) 逐位元重現時用既有分數）與第 8 節 2026-12-19 14:49 的紀錄。C1 (ii) 本身我也另外重算了選中的設定：fold 0、seed 0 的 `bce0.true` M4、M7 四格設定，依 validation BCE 選出的都是 lr 1e-3、wd 1e-4，與既有分數檔的設定相同；600 筆 test 分數與 `v3.oof(g, 25)` 的最大差 0.0；3,000 筆的逐次分數與既有檔的 `percall_allfolds`（fold 0、seed 0）最大差 0.0，NaN 的位置相同。
- **時間順序**（server 上的檔案時間）：`c1_gpu.json` 14:49:27；commit `25d2bf1`（BCE 欄的決定）14:49:44；第一個 Hybrid 模型檔 14:50:17。Hybrid（真實標籤）14:50–14:58，SS-c 14:58–15:03，ST-c 15:02–15:08，置換與 Bernoulli 標籤 15:08–15:23，評估結果檔 15:25:18–15:25:20；server 上只有一份評估紀錄。順序與計畫第 8 節事先寫定的相同。
- **接近同分的配對**（只作描述）：真實標籤下各模型每個 seed 落在 |差| ≤ 1e-6 的配對 0–1 對；置換與 Bernoulli 標籤下 λ = 0 的 M7 有較多同分（最多 122 對，`bce0.bern.M7.s1`）。這些都依同分規則計 0.5，計算與實作者相同。

## 3. 完整性與配對

- **訓練次數**（arm.標籤.組別）：`hybrid.true` 的 M4、M6、M7 各 60；`ssc.true`、`stc.true` 的 M4、M7 各 60；`hybrid` 與 `bce0` 在 `perm`、`bern` 下的 M4、M7 各 60；`bce0.true` 的 M4、M7 各 4（C1 (ii)）。合計 908，與計畫（180 + 240 + 480）加 C1 (ii) 的 8 次相符。
- **GPU**：`fits.csv` 的 `gpu` 欄 908 列全部是 RTX 3090，`device` 全部是 cuda。
- **標籤**：自己依第 3.5 節實作三種標籤（真實、任務內置換、Bernoulli），以 `rq3_run.py` 的定義計算 `y_fit_sha`。每一個 (標籤, fold, seed) 在 `fits.csv` 中只有一個 `y_fit_sha`（跨組別、arm 與設定），而且 45 組都與自己的標籤相同（0 個不同）。所有標籤的 test 都是 NaN；置換後 train、validation 各部分各任務的失敗數不變。
- **抽樣清單**：自己依第 3.1、3.2 節建立配對池與抽樣（`default_rng([20261222, fold, seed, epoch])`，每個 epoch 480 筆），依第 3.6 節重配（依 (`cell_id`, 位置) 排序、b_t、循環位移、標記「無法重配」），再依實作者的定義（偏離紀錄第 3 點：epoch 0–99 的 f、s 列號與是否保留）計算 sha1。每一個 (arm, 標籤, fold, seed) 在 `fits.csv` 中只有一個 `sched_sha1`（跨組別與設定），而且都與自己重建的相同（0 個不同）；`bce0` 的 `sched_sha1` 都是空的。SS-c 的清單在每個 (fold, seed) 都與 Hybrid 不同（因為有被去掉的抽樣）。
- **每一筆抽樣**（三種標籤、5 折、3 個 seed、100 個 epoch，共 2,160,000 對）：0 筆不在該折 train、0 筆在 test 場景、0 筆不在 E、0 筆呼叫數少於 25、0 筆標籤不是一敗一成、Hybrid 0 對跨場景；ST-c 保留的配對 0 對同場景、0 對跨任務，而且每個 epoch 成功端的出現次數與重配前相同。
- **配對池**：真實標籤的訓練池 98、106、102、91、86 個場景，524、562、561、495、461 對；validation 池 23、27、21、23、27 個場景，121、157、111、124、144 對；置換與 Bernoulli 標籤下訓練池 162–187 個場景、907–1,055 對；沒有空的池。`pair_pool.csv` 的 770 列（每個標籤、seed、fold、部分與任務）的場景數與配對數 0 列不同；908 個模型 meta 的池計數 0 個不同。
- **被去掉的比例**：由自己重建的抽樣（真實標籤、seed 0–2、epoch 0–99），五折分別是 1,601、1,398、1,612、1,784、3,411 筆（各 144,000 筆中），即 0.011118、0.009708、0.011194、0.012389、0.023688，與 `pair_pool.csv` 的每折、每任務的筆數完全相同（比例最大差 0.0）。每一次 SS-c、ST-c 訓練實際跑過的 epoch 中被去掉的筆數（240 次）與 `fits.csv` 的 `n_dropped_run`、`n_draws_run` 0 個不同；合計比例 0.0134167，與 `V4-E1-DROP-SHARE-RUN` 相同。被去掉的抽樣都來自池中只剩一個場景的任務（fold 0–2：任務 9；fold 3：任務 0，任務 9 在池中沒有場景；fold 4：任務 1、9），與 `exp1_ranking.md` 第 6 節的描述相同。

## 4. 判讀（自己由未進位的上下界重新套用）

置換標籤（perm）的量，0–1 尺度，未進位：

| 量 | 點估計 | 下界 | 上界 |
|---|---|---|---|
| Hybrid M4 | 0.527403 | 0.492667 | 0.562108 |
| Hybrid M7 | 0.465440 | 0.429148 | 0.499805 |
| G(Hybrid) | −0.061963 | −0.112364 | −0.011422 |
| I | −0.070143 | −0.126652 | −0.012099 |
| M4：Hybrid − λ = 0 | +0.026789 | −0.009677 | +0.063190 |
| M7：Hybrid − λ = 0 | −0.043354 | −0.084924 | −0.000186 |

- 第 3.5 節的條件：(a) 兩個下界 0.4927、0.4291 都不高於 0.5，**成立**；(b) G(Hybrid) 的區間不包含 0，**未成立**；(c) I 的區間不包含 0，**未成立**；(d) M4 包含 0，**成立**；M7 的上界 −0.000186 < 0，**未成立**。
- 第 3.5 節判讀第 1 點：G(Hybrid) 需要 (a)、(b) → **暫不判定**；I 需要 (a)、(b)、(c) → **暫不判定**；Δ4 需要 (a) 與 M4 的 (d) → **可以解讀**；Δ7 需要 (a) 與 M7 的 (d) → **暫不判定**。第 2 點：(a) 成立，不做 Bernoulli 的診斷。
- 第 3.7 節第一條：「G(Hybrid)「暫不判定」時，I 也「暫不判定」，不套用下表。」→ 七個步驟都不套用；J 只並列。
- 可以寫的讀法：Δ4 = 0.008589 [−0.025309, +0.040139]，**無法區分**。M6（步驟之外）：Hybrid 下 M7 − M6 = 0.042945 [−0.000775, +0.085393]，無法區分；M6 − M4 = −0.064213 [−0.102706, −0.025631]，**低於** 0。
- 以上與 `readings.json`、`exp1_ranking.md` 第 5、7 節與實作者的報告完全相同。I = +0.010225 [−0.027946, +0.052401]、G(Hybrid) = −0.021268 [−0.065459, +0.022963]、J = −0.024335 [−0.062502, +0.017367] 的數值也相同。

## 5. `exp1_ranking.md` 的數字與 id

- 自動比對：文件中所有「值 [下界, 上界]（`V4-E1-…`）」的組合共 62 組，每個數依文件印出的小數位數（一位；兩格多印一位）由 `table_e1.csv` 的未進位值進位一次，**0 個不同**。文件引用的 id 都在表中；表中沒有出現在文件中的只有 `V4-E1-DROP-SHARE-F1` 到 `-F3`（文件寫成「`-F0` 到 `-F4`」）。
- 手動比對其餘的數：BCE 之下 69.6、63.1、66.4；(a) 的下界 49.3、42.9；Hybrid M7（perm）的上界 0.49980 與 M7 的 Hybrid − λ = 0（perm）的上界 −0.00019；Δ4 與 Δ6 的點估計都是 7/815（配對值和 7.0）；M6 − M4 變化的點估計 −6e−18（−5.99e−18）；被去掉的比例 1.1%、1.0%、1.1%、1.2%、2.4% 與 1.3%；池的大小與範圍；訓練時間加總 114.8 分鐘；單元測試的 864,000、48,000、98 個場景、432–541、p = 0.068 與 `unit_tests.json` 相同。全部正確。每次訓練時間的中位數「4.1–10.2 秒」是依 (arm, 標籤, 組別) 分組的範圍（4.12–10.16）；文件寫「依 arm 與組別而定」，只依 arm 與組別分組的範圍是 4.77–10.16（nit 3）。
- 人工核對的程式片段（第 10 節之後，只用 Python 標準函式庫）在本機執行，輸出 `815 151 0.6830265848670756 0.010224948875255623`，與文件的預期值逐字相同。

## 6. 完整性

- `git diff --name-status 97d093f HEAD`：33 個檔，31 個新增（`audit/results/final_1223_v4/e1/` 15 個、`complementarity/` 10 個 `v4_*` 程式與工具、`docs/experiments/11_final_v4/` 2 個、`docs/plan/PLAN_1223_V4.md`、`docs/report/main_v4.tex` 與兩張 `fig_v4_*.pdf`），2 個修改：`docs/progress/STATUS.md`（V4 的列與紀錄，刪去的一行是舊的「最後更新」時間）與 `docs/report/main.bib`（只新增 24 行，是報告草稿那一組的 commit，不屬於 E1）。沒有任何既有的結果檔、函式庫或程式被修改。
- 沒有超過 3 MB 的檔；repo 中沒有模型檔、`.npz`、`.npy` 或 `.pt`。
- 私人識別字：以 `grep -c -f complementarity/local/leak_patterns.txt` 檢查 33 個新增或修改的檔（`.gz` 先解壓、PDF 用 `strings`），每個檔都是 **0** 筆。
- server 上的 16 個結果檔與 repo 中的相同（sha256 逐一相同）。

## 7. 發現

| 等級 | 檔案 | 內容與證據 | 修正 |
|---|---|---|---|
| minor | `docs/experiments/11_final_v4/exp1_ranking.md` 第 9 節；`audit/results/final_1223_v4/e1/manifest.json` | 第 9 節開頭寫「（也記在 `manifest.json` 的 `deviations`）」，實作者的報告也寫八點都列在 `manifest.json`。但 `manifest.json` 的 `deviations` 只有 5 項（第 1–5 點）；第 6 點（兩處程式修正）、第 7 點（C1 (ii) 的 8 個模型留在 `fits.csv`）與第 8 點（計畫與組內規劃的差別）不在其中。 | 把那句改成「第 1–5 點也記在 `manifest.json` 的 `deviations`」；或下次重跑評估時把第 6–8 點加進 `DEVIATIONS`（數字不會改變）。 |
| minor | 執行紀錄（`exp1_ranking.md` 第 2 節「裝置」） | 同一台 server 上有兩張 RTX 3090，其中 GPU 0 已知故障。訓練腳本設定 `CUDA_VISIBLE_DEVICES=1`，但環境沒有設定 `CUDA_DEVICE_ORDER=PCI_BUS_ID`，結果檔與文件也沒有記錄用 nvidia-smi 確認過實際使用的是哪一張。C1 (ii) 對既有分數逐位元重現（我另外重算：最大差 0.0），所以實際的 GPU 給出的 λ = 0 結果正確，這是很強的間接證據；但紀錄中沒有直接的確認。 | 在 `exp1_ranking.md` 第 2 節補一句：用的是哪個 index（不寫硬體識別字串）、是否以 nvidia-smi 確認，以及 C1 (ii) 的逐位元重現作為這張 GPU 正常的證據。 |
| nit | `audit/results/final_1223_v4/e1/table_e1.csv` | `V4-E1-DROP-SHARE-F0`–`F3` 的 `value` 比 `pair_pool.csv` 少了最後一兩位（例如 0.0111180555555555 vs 0.011118055555555556；差 < 1e-16），因為 `v4_eval.py` 讀 `pair_pool.csv` 時沒有用 round-trip 精度。沒有影響任何印出的數。 | 下次重跑時讀 `pair_pool.csv` 用 `float_precision="round_trip"`。 |
| nit | `audit/results/final_1223_v4/e1/readings.json` | `Delta_words` 中 D7 寫「cannot be distinguished」，但 D7 依第 3.5 節是「暫不判定」。文件沒有引用這個字（`exp1_ranking.md` 正確地寫 Δ7 暫不判定），但只讀 `readings.json` 的人可能誤用。 | 在 `Delta_words` 中對不能解讀的量標明「not judged」，或加一個註記欄。 |
| nit | `docs/experiments/11_final_v4/exp1_ranking.md` 第 2 節 | 「每次的中位數 4.1–10.2 秒，依 arm 與組別而定」：4.1 是 C1 (ii) 的 `bce0.true.M7`（4 次訓練）；範圍是依 (arm, 標籤, 組別) 分組得到的。只依 arm 與組別分組是 4.8–10.2。 | 改成「依 arm、標籤做法與組別而定」。 |

## 8. 重跑

在 server 上，於 mirror 目錄 `source complementarity/env.sh`，把本查核的兩個程式放在工作區的 `audit_tmp/v4_e1_num/`（不在 repo 中），以 `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B <程式>` 執行：`num_audit.py`（第 1–5 項的全部重算，約 1 分鐘，輸出 `report.json` 與 `my_table.csv`）與 `c1check.py`（C1 (ii) 的選中設定）。本機：`python3 -I` 執行 `exp1_ranking.md` 最後一節的程式片段。
