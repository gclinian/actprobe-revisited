# 第二批結果（X2b）：只更新一次畫面的監控器 U

**地位：探索性分析。** 第二批是在看過第一階段結果之後才提出的（[`PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md) 開頭「這些分析的地位」）。第一階段的兩個預先約定主要結果（ΔFusion、ΔVision）不受本文件影響。

## 摘要（可直接引用）

1. 問題：同一個監控器 U，在相同的起點、時間、動作歷史與權重下，只把評分那一次呼叫的影像欄位從第一張畫面換成當下的畫面，失敗預測的 Same-scene AUROC 會不會變好？
2. 唯一的主要新增比較 ΔUpdate（主要設計、c = 25、815 對、151 個場景、3 個 training seed 平均）= **+0.003，95% CI [−0.013, +0.020]**（97.5% [−0.016, +0.023]；以任務為單位 [−0.012, +0.023]）。
3. **B7 的四項檢查中，打亂標籤一項未通過**：標籤打亂後重新訓練，兩支的 AUROC 區間下界都高於 0.5（新畫面 0.596 [0.555, 0.640]，舊畫面 0.593 [0.554, 0.634]）。依追加約定 B9（「B7 未通過 → 暫不判定」），**ΔUpdate 的判讀是「暫不判定」**，本文件不從它得出任何結論。
4. 與同樣計分（取第 c−1 次呼叫的當下分數）的第一階段 M4 相比：uᶠ − M4 = −0.018 [−0.051, +0.014]，uᴿ − M4 = −0.022 [−0.055, +0.010]，兩者區間都包含 0。
5. B9 的第二張表：因為 B7 未通過，不套用其中任何一列。

![fig_one_update](../../../complementarity/figures/07_one_update/fig_one_update.png)

**圖 fig_one_update**（`complementarity/figures/07_one_update/fig_one_update.{pdf,png}`，資料 `complementarity/results/07_one_update/figures/fig_one_update_data.csv`）。Policy：SmolVLA（LIBERO-10，模擬）。監控器輸入：A、P、V₀ 與影像欄位 Vₜ（舊畫面支填 V₀，新畫面支在評分呼叫填當下畫面）；M4 只有 A、P。cutoff 標在每一列（c = 25 或 13）。計分：當下分數（第 c−1 次呼叫的輸出），running max 那一列除外。每一列是兩個 AUROC 的差（0–1 尺度），3 個 training seed 平均（Logistic Regression 是一個確定性的模型）；配對數 / 場景數印在右側（Within-scene：c = 25 為 815 / 151，c = 13 為 1,190 / 188；Cross-scene 15,713 / 376；Same-task 16,528 / 376）。橫線是以場景為單位、在任務內重抽 2,000 次的 95% 區間；灰帶是 ±δ = ±0.03。黑色菱形是主要比較；顏色是各列的地位（主要、次要、輔助、B7 檢查、方向檢查）。圖頂標明 B7 未通過，主要比較的判讀是「暫不判定」。

## 1. 符號與設定

- A：該次 Policy Call 發出的 Action Chunk；P：該次呼叫時 Policy 讀到的 Proprioception；V₀：第 0 次呼叫的影像特徵；Vₜ：第 t 次呼叫的影像特徵（agent-view 與 wrist 兩個視角，Frozen DINOv3 ViT-B/16，3,072 維）。呼叫從 0 起算；cutoff c 表示使用第 0 到第 c−1 次呼叫。
- U：與 M6、M7 同一個網路（954,241 個參數）。**舊畫面支（stale，R）**：每一次呼叫的影像欄位都填 V₀；**新畫面支（fresh，F）**：從舊畫面支前一步的狀態出發，只走一步，這一步的影像欄位填當下畫面。模型定義與查核見 [`alignment_and_controls.md`](alignment_and_controls.md)。
- **主要設計（`every`）**：每一次有效呼叫都計算兩支的損失。**U-last**：只有第 c−1 次呼叫有新畫面支（照字面的版本，次要、敏感度分析）。
- 分數：uᴿ、uᶠ = 第 c−1 次呼叫的舊畫面、新畫面分數（**當下分數**）；rᴿ、rᶠ = running max 版本（rᶠ = 前 c−1 次舊畫面分數與第 c−1 次新畫面分數的最大值）。每筆 episode 只用它所屬測試折的模型。
- **同樣計分的 M4**：第一階段已存的 M4（不重新訓練）在第 c−1 次呼叫的輸出。
- 指標：Same-scene AUROC = 同一場景中（一次失敗，一次成功）配對裡失敗那次分數較高的比例（差距不超過 1e−6 記 0.5），0–1 尺度。Cross-scene、Same-task 配對沿用追加約定 A2（`comp.pairing`）。三個 seed 先各自計算配對值再平均。
- 區間：沒有特別說明時是 95%、以場景為單位在任務內重抽 2,000 次（種子 20261118，與第一階段相同，所有比較共用同一組重抽）；「任務」= 以任務為單位重抽。
- 地位標記（`status` 欄）：main（主要）、secondary（次要，B6）、auxiliary（輔助，B6）、direction-check（只看方向，B6 的 Logistic Regression）、B7 check、not pre-specified（不是追加約定列出的項目，不用於任何結論）。

## 2. B7 快速驗收（在計算 ΔUpdate 之前判定）

細節見 [`alignment_and_controls.md`](alignment_and_controls.md) 第 12 節。`b7_checks.json` 寫在 22:36，第一次計算 ΔUpdate 的 `report` 在 22:50（server 上的檔案時間）。

| 檢查 | 通過標準 | 實測 | 判定 |
|---|---|---|---|
| (i) 時間順序 | 所有輸入在評分當下已知 | X2a 查核並經獨立重算 | 通過 |
| (ii) 等價 | 關閉 dropout、兩支都給 V₀，分數差 ≤ 1e−6 | 240 個模型（全部格點），最大差 0 | 通過 |
| (iii) 打亂標籤 | c = 25、主要設計：打亂後 uᶠ − uᴿ 的 95% CI 包含 0，且兩支 AUROC 的區間下界都不高於 0.5 | 差 +0.003 [−0.029, +0.040]（包含 0）；AUROC(uᶠ) 0.596 [0.555, 0.640]、AUROC(uᴿ) 0.593 [0.554, 0.634]（下界都高於 0.5） | **未通過** |
| (iv) 場景不重疊 | 各折訓練、驗證、測試場景互不重疊；測試標籤不進入訓練程式 | 自我測試重跑全部通過；300 個模型檔的切分與標籤指紋全部正確 | 通過 |

來源：`b7_checks.json`、`one_update_negctl_negctl.csv`、`v0_equivalence_main.csv`、`selftest_b7.json`（都在 `complementarity/results/07_one_update/`，下同）。雙側讀法（不是通過標準）：兩支的 AUROC 區間都不包含 0.5。

## 3. 打亂標籤未通過的排查（不是預先指定的分析，不用於任何結論）

做法與第一階段相同：每一折的訓練與驗證場景，episode 標籤在同一任務內重排（`default_rng([20261217, fold, seed])`，與第一階段同一 (fold, seed) 的排列逐位相同），測試場景用真實標籤評估；其餘設定與正式訓練相同，依驗證損失選格點。

**3.1 加訓 10 個打亂 seed 與其他計分方式**（c = 25，Within-scene 815 對 / 151 個場景；來源 `one_update_negdiag.csv`、`one_update_negctl_negctl_extra.csv`）

| 打亂標籤的 U，計分方式 | seed 0–2 | 另 10 個 seed（3–12） |
|---|---|---|
| uᶠ（新畫面，當下分數） | 0.596 [0.555, 0.640] | 0.554 [0.523, 0.585] |
| uᴿ（舊畫面，當下分數） | 0.593 [0.554, 0.634] | 0.555 [0.526, 0.584] |
| uᶠ − uᴿ | +0.003 [−0.029, +0.040] | −0.001 [−0.030, +0.029] |
| 舊畫面 running max（rᴿ） | 0.490 [0.456, 0.526] | 0.480 [0.454, 0.505] |
| 舊畫面逐次平均 | 0.596 [0.556, 0.635] | 0.553 [0.520, 0.584] |
| 舊畫面第 0 次呼叫 | 0.496 [0.460, 0.532] | 0.481 [0.448, 0.517] |
| 舊畫面第 12 次呼叫 | 0.571 [0.532, 0.610] | 0.542 [0.513, 0.571] |

- 各 (fold, seed) 的 AUROC（`one_update_negdiag_folds.csv`）：uᴿ 在 seed 0–2 的 15 格中 15 格高於 0.5，在另 10 個 seed 的 50 格中 38 格高於 0.5、11 格低於 0.5。偏高不是少數模型造成的。
- 偏高只出現在晚的呼叫（第 12、24 次）與逐次平均；第 0 次呼叫與 running max 沒有偏高。

**3.2 第一階段已存的打亂標籤模型改用當下分數**（c = 13，第 12 次呼叫，Within-scene 1,190 對 / 188 個場景；來源 `one_update_negdiag.csv`）

| 模型 | seed 0–2 | 另 10 個 seed |
|---|---|---|
| M4 | 0.493 [0.462, 0.526] | 0.518 [0.496, 0.543] |
| M6 | 0.535 [0.503, 0.567] | 0.525 [0.503, 0.547] |
| M7 | 0.511 [0.481, 0.542] | 0.506 [0.483, 0.530] |

第一階段的打亂標籤檢查用 running max 計分（M6 0.500 [0.469, 0.530]），所以通過。改用同樣的當下分數時，M6 的下界也高於 0.5。這表示「晚的呼叫的分數在打亂標籤下仍偏向失敗那一次」不是 U 或新畫面支特有的。

**3.3 一個沒有得到支持的假設**（`one_update_negdiag_atyp.csv`）：「輸入偏離訓練分布時，打亂標籤模型的分數會被推向 0.5，而失敗的 episode 在第 24 次呼叫較離群」。實測：打亂標籤模型的 uᴿ 與第 24 次呼叫輸入的離群程度（以該折訓練資料標準化後的平均平方 z 值）是**負**相關（P：Spearman −0.25 與 −0.26；A：−0.17 與 −0.15），與假設的方向相反。

**3.4 打亂標籤下的其他量**（`one_update_paired_ci_negctl*.csv`、`one_update_calibration_negctl*.csv`）：Cross-scene 的 uᶠ − uᴿ 為 −0.020 [−0.053, +0.008]（另 10 個 seed −0.020 [−0.045, +0.002]）；Log Loss 改善量 +0.003 [−0.004, +0.010]（另 10 個 seed +0.002 [−0.005, +0.009]）。這些區間都包含 0。

**結論**：依事先寫定的規則，假設「偏高來自標籤中任務之間的失敗率差異」是「未確立」；描述上（不是規則的判讀），這個偏高不需要 episode 的真實標籤，跨所有任務打亂時整體高於 0.5 的部分大約減半，以標籤 seed 為單位的區間包含 0.5（3.5 節與 [`diagnosis.md`](diagnosis.md)）。規則不因此改變：B7 未通過，ΔUpdate 暫不判定。

**3.5 後續診斷（X2c，不是預先指定的分析）**：細節、事先寫定的預測與所有數字見 [`diagnosis.md`](diagnosis.md)。摘要（c = 25、Within-scene 815 對、seed 3–12，95% 場景區間）：

| 訓練標籤的產生方式 | AUROC(uᴿ) | AUROC(uᶠ) | uᶠ − uᴿ |
|---|---|---|---|
| 任務內打亂（negctl_extra） | 0.555 [0.526, 0.584] | 0.554 [0.523, 0.585] | −0.001 [−0.030, +0.029] |
| 不經過真實成敗：依任務失敗率抽 Bernoulli | 0.567 [0.534, 0.602] | 0.582 [0.549, 0.616] | +0.016 [−0.010, +0.043] |
| 跨所有任務打亂 | 0.525 [0.503, 0.548] | 0.525 [0.503, 0.549] | +0.000 [−0.023, +0.024] |

依事先寫定規則的判讀：不懷疑外洩；假設「偏高來自標籤中任務之間的失敗率差異」是「未確立」（兩個預測 P1、P2 各差一個子條件）。另外分開寫的描述（不是規則的判讀）：不經過真實成敗的標籤重現了這個偏高，所以它不需要 episode 的真實標籤。跨任務打亂後，整體高於 0.5 的部分大約減半（uᴿ 0.055 → 0.025，uᶠ 0.054 → 0.025），與任務內打亂的配對差 −0.029 [−0.064, +0.005]（uᴿ）與 −0.028 [−0.066, +0.007]（uᶠ）都包含 0；偏高最集中的任務（uᴿ 的 LR2 湯）由 0.754 降到 0.487。跨任務打亂剩下的偏高，場景區間下界是 0.503，以標籤 seed 為單位的粗略區間（10 個 seed，平均 ± t × sd / √10）包含 0.5。三種標籤下 uᶠ − uᴿ 的區間都包含 0。3.4 節的結論已依此改寫（原先「與標籤無關」的推測已刪除）。B7 仍未通過，ΔUpdate 仍是「暫不判定」。來源：`diag_label_schemes.csv`、`diag_label_schemes_seed_interval.csv`。

## 4. 主要比較 ΔUpdate（B5）

| 量 | 值 |
|---|---|
| AUROC(uᶠ)，新畫面 | 0.726 [0.678, 0.772] |
| AUROC(uᴿ)，舊畫面 | 0.723 [0.673, 0.768] |
| **ΔUpdate = uᶠ − uᴿ** | **+0.003 [−0.013, +0.020]** |
| 97.5% 區間 | [−0.016, +0.023] |
| 以任務為單位的 95% 區間 | [−0.012, +0.023] |
| 各 seed（seed s 的 uᶠ 減 seed s 的 uᴿ） | +0.002 / +0.013 / −0.006 |
| 配對 / 場景 / 任務 | 815 / 151 / 10 |

設定：主要設計 `every`、c = 25、`comp.pairs.build_pairs(25)` 的 Within-scene 配對、同分容許 1e−6、3 個 seed 平均。來源：`one_update_paired_ci.csv`（variant every、c 25、pairing within、item Delta-Update，status main）、`one_update_scores.csv`、`decision.json`。

**B9 的規則**（照錄追加約定）：「95% CI 下界大於 0 → 支持『補看一次當前畫面讓這個監控器的預測變好』；區間包含 0，且上界不低於 δ → 證據不足，仍容許有實務意義的改善；B7 全部通過，且區間上界低於 δ → 增益有限（小於 δ），只能排除這個幅度的正增益，不能宣稱兩者等效；B7 未通過 → 暫不判定。」δ = 0.03，結論一律標示為探索性。

**機械套用**：B7 未通過（第三項），所以判讀是 **「暫不判定」**（`decision.json` 的 `b9_reading`）。區間本身的位置（包含 0、上界 0.020 低於 δ）在 B7 未通過時不作解讀。

**B9 的第二張表**：B7 未通過，所以不套用任何一列（`decision.json` 的 `second_table.row = null`）。供查核用的數字：uᶠ − M4 = −0.018 [−0.051, +0.014]；第一階段 Visual Swap 在 c = 25 讓 M7 變化 −0.118 [−0.163, −0.073]（`complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv`）。

## 5. 次要與輔助結果（B6；B7 未通過，以下全部只報數字，不解讀為補看畫面的效益）

### 5.1 各分數的 AUROC（Within-scene）

| 版本、c | uᴿ（舊，當下） | uᶠ（新，當下） | rᴿ（舊，running max） | rᶠ（新，running max） | M4 當下分數 | M4 running max（已發表） |
|---|---|---|---|---|---|---|
| every，c = 25 | 0.723 [0.673, 0.768] | 0.726 [0.678, 0.772] | 0.625 [0.584, 0.667] | 0.633 [0.591, 0.676] | 0.744 [0.697, 0.792] | 0.696 [0.649, 0.740] |
| last，c = 25 | 0.721 [0.674, 0.769] | 0.736 [0.690, 0.782] | 0.637 [0.593, 0.681] | 0.641 [0.596, 0.686] | 同上 | 同上 |
| every，c = 13 | 0.591 [0.546, 0.633] | 0.602 [0.560, 0.642] | 0.565 [0.524, 0.606] | 0.568 [0.528, 0.608] | 0.593 [0.549, 0.632] | 0.588 [0.549, 0.626] |
| last，c = 13 | 0.592 [0.548, 0.633] | 0.601 [0.558, 0.639] | 0.572 [0.532, 0.611] | 0.570 [0.531, 0.609] | 同上 | 同上 |

來源：`one_update_scores.csv`。M4 running max 重現已發表的值：c = 13 為 0.587955、c = 25 為 0.695706，與 `complementarity/results/03_rq3_novision/auroc_main.csv` 的差都是 0，區間端點也相同（`one_update_m4_reproduction.csv`；這一步在比較之前執行，因為同樣計分的 M4 用同一個讀檔程式）。

**參考列（不是預先指定，不計算差值）**：第一階段已存的 M6、M7 在第 c−1 次呼叫的當下分數。追加約定 B4 規定新模型的分數不與舊的 M6、M7 直接相減，所以這裡只列 AUROC。c = 25：M6 0.721 [0.674, 0.768]，M7 0.755 [0.707, 0.799]；c = 13：M6 0.603 [0.556, 0.644]，M7 0.593 [0.549, 0.636]（`one_update_scores.csv`，status `not pre-specified, no difference computed`）。

### 5.2 差值

| 比較 | 地位 | every，c = 25 | last，c = 25 | every，c = 13 | last，c = 13 |
|---|---|---|---|---|---|
| uᶠ − uᴿ，Within-scene | 主要（every，c = 25）／次要 | +0.003 [−0.013, +0.020] | +0.015 [−0.008, +0.040] | +0.010 [−0.013, +0.035] | +0.009 [−0.019, +0.037] |
| uᶠ − uᴿ，Cross-scene | 次要 | +0.018 [+0.007, +0.031] | +0.022 [+0.004, +0.044] | +0.009 [−0.003, +0.021] | +0.013 [−0.002, +0.028] |
| uᶠ − uᴿ，Same-task | 次要 | +0.017 [+0.007, +0.029] | +0.021 [+0.005, +0.042] | +0.009 [−0.002, +0.021] | +0.013 [−0.001, +0.027] |
| rᶠ − rᴿ（running max），Within-scene | 輔助 | +0.008 [−0.001, +0.019] | +0.004 [−0.011, +0.019] | +0.003 [−0.007, +0.013] | −0.002 [−0.019, +0.016] |
| uᶠ − M4（同樣計分），Within-scene | 次要 | −0.018 [−0.051, +0.014] | −0.008 [−0.042, +0.025] | +0.009 [−0.023, +0.044] | +0.008 [−0.023, +0.042] |
| uᴿ − M4（同樣計分），Within-scene | 次要 | −0.022 [−0.055, +0.010] | −0.024 [−0.055, +0.008] | −0.001 [−0.028, +0.026] | −0.001 [−0.028, +0.026] |
| uᶠ − M4，Cross-scene | 次要 | −0.034 [−0.066, −0.002] | −0.038 [−0.069, −0.006] | −0.056 [−0.102, −0.011] | −0.058 [−0.101, −0.015] |
| uᴿ − M4，Cross-scene | 次要 | −0.052 [−0.087, −0.018] | −0.059 [−0.097, −0.024] | −0.065 [−0.111, −0.017] | −0.070 [−0.118, −0.023] |

配對 / 場景：Within-scene c = 25 為 815 / 151、c = 13 為 1,190 / 188；Cross-scene c = 25 為 15,713 / 376、c = 13 為 26,062 / 480；Same-task c = 25 為 16,528 / 376、c = 13 為 27,252 / 480。97.5% 區間、任務區間與各 seed 的值在 `one_update_paired_ci.csv`；各 seed 在 `one_update_per_seed.csv`；各任務在 `one_update_per_task.csv`。

描述（依 A8 的措辭規則，但因為 B7 未通過，這些都不解讀為補看畫面的效益）：c = 25 的 Cross-scene 與 Same-task 兩種配對，uᶠ − uᴿ 的 95% 下界大於 0；打亂標籤時同一個量是 −0.020 [−0.053, +0.008]（第 3.4 節）。Within-scene 的四格都無法區分。同樣計分下，U 的兩支在 Within-scene 與 M4 都無法區分；在 Cross-scene 都低於 M4。

### 5.3 Log Loss 與 Brier Score（測試折中在 cutoff 仍在執行的全部 episode）

| 版本、c | episode / 場景 | Log Loss：舊 → 新 | 改善量（舊 − 新） | Brier 改善量（舊 − 新） |
|---|---|---|---|---|
| every，c = 25 | 1,976 / 398 | 0.547 → 0.529 | +0.018 [+0.013, +0.022] | +0.006 [+0.005, +0.008] |
| last，c = 25 | 1,976 / 398 | 0.556 → 0.535 | +0.021 [+0.014, +0.028] | +0.006 [+0.005, +0.008] |
| every，c = 13 | 3,000 / 500 | 0.495 → 0.489 | +0.006 [+0.003, +0.010] | +0.003 [+0.001, +0.004] |
| last，c = 13 | 3,000 / 500 | 0.497 → 0.491 | +0.007 [+0.002, +0.012] | +0.002 [+0.001, +0.004] |
| Logistic Regression，c = 25 | 1,976 / 398 | 0.439 → 0.419 | +0.020 [+0.005, +0.036] | +0.006 [+0.001, +0.011] |
| Logistic Regression，c = 13 | 3,000 / 500 | 0.457 → 0.451 | +0.005 [−0.001, +0.012] | +0.003 [+0.000, +0.005] |

每筆 episode 先對三個 seed 的損失平均，再以場景為單位重抽（場景 = 有 episode 在 cutoff 仍在執行的場景）。來源：`one_update_calibration.csv`。打亂標籤時 every、c = 25 的 Log Loss 改善量是 +0.003 [−0.004, +0.010]（第 3.4 節）。Log Loss 與 Brier Score 看的是機率的準確度，不只是排序；它們與 AUROC 不是同一個問題，這裡不據此判讀 ΔUpdate。

### 5.4 影像內容檢查與 |uᶠ − uᴿ|（輔助）

新畫面支改用同場景另一次重複試驗在同一次呼叫的畫面（挑選規則與第一階段 Visual Swap 相同，20 次），AUROC 的變化（donor − 自己的畫面；20 次的逐對平均，再重抽）：

| 版本、c | AUROC(uᶠ) | 變化 [95% CI] | 20 次中低於 0 的次數 | 20 次的標準差 |
|---|---|---|---|---|
| every，c = 25 | 0.726 | −0.012 [−0.031, +0.006] | 20 | 0.008 |
| last，c = 25 | 0.736 | −0.023 [−0.047, −0.002] | 20 | 0.006 |
| every，c = 13 | 0.602 | −0.017 [−0.042, +0.007] | 18 | 0.010 |
| last，c = 13 | 0.601 | −0.018 [−0.045, +0.009] | 20 | 0.009 |

c = 25 時全部 3,000 筆中有 72 筆沒有合格的 donor、保留自己的畫面（與第一階段 Visual Swap 相同的規則與亂數；c = 13 為 0 筆）。20 次用同一批模型與配對，不是獨立證據。來源：`one_update_donor.csv`。

|uᶠ − uᴿ| 的分布（在 cutoff 仍在執行的測試 episode，三個 seed 合併；`one_update_absdiff.csv`）：

| 版本、c | 值的個數 | 中位數 | 90 百分位 | 最大 | > 0.01 的比例 | > 0.05 的比例 |
|---|---|---|---|---|---|---|
| every，c = 25 | 5,928 | 0.012 | 0.047 | 0.200 | 0.57 | 0.09 |
| last，c = 25 | 5,928 | 0.014 | 0.054 | 0.180 | 0.60 | 0.12 |
| every，c = 13 | 9,000 | 0.011 | 0.040 | 0.189 | 0.51 | 0.06 |
| last，c = 13 | 9,000 | 0.015 | 0.053 | 0.153 | 0.63 | 0.12 |

新畫面確實會改變分數，但多數 episode 的改變小於 0.05（機率尺度）。

### 5.5 Logistic Regression 版本（方向檢查）

做法（`complementarity/scripts/ou_lr.py`）：A、P 用第 0 到 min(L, c)−1 次呼叫的摘要 [mean, last, range]；V₀ 一個欄位；另一個影像欄位在舊畫面支填 V₀、在新畫面支填最後一次有效呼叫的影像特徵。兩支的列合併訓練同一個 L2 Logistic Regression（每個欄位標準化與 whitened PCA 至多 32 個成分，都只用訓練場景；第二個影像欄位的統計量用兩支合併；C 依兩支合併的驗證 Log Loss 從 `LR_C_GRID` 選）。確定性，只有一個模型（記為 seed 0）。

| c | AUROC(uᴿ) | AUROC(uᶠ) | uᶠ − uᴿ，Within | Cross | Same-task |
|---|---|---|---|---|---|
| 25 | 0.748 [0.700, 0.794] | 0.768 [0.721, 0.812] | +0.020 [−0.006, +0.047] | +0.014 [−0.001, +0.030] | +0.014 [−0.000, +0.030] |
| 13 | 0.589 [0.539, 0.636] | 0.610 [0.560, 0.656] | +0.021 [−0.004, +0.048] | −0.003 [−0.026, +0.020] | −0.002 [−0.024, +0.020] |

來源：`one_update_scores.csv`、`one_update_paired_ci.csv`（variant `lr`，status direction-check）。依追加約定只看方向。

## 6. 方向一致性（B6、B9）

| 設定 | ΔUpdate（Within-scene） | 方向 |
|---|---|---|
| 主要：every，c = 25，seed 平均 | +0.003 | + |
| seed 0 / 1 / 2 | +0.002 / +0.013 / −0.006 | + / + / − |
| U-last，c = 25 | +0.015 | + |
| every，c = 13 | +0.010 | + |
| U-last，c = 13 | +0.009 | + |
| Logistic Regression，c = 25 / c = 13 | +0.020 / +0.021 | + / + |
| 十個任務（every，c = 25） | 4 個正、5 個負、1 個為 0 | 不一致 |

各任務（配對數、ΔUpdate）：KITCHEN_SCENE3 moka pot on stove（20，+0.167）、KITCHEN_SCENE4 bowl in drawer（17，0.000）、KITCHEN_SCENE6 mug in microwave（93，−0.004）、KITCHEN_SCENE8 two moka pots（142，−0.002）、LIVING_ROOM_SCENE1 soup and cream cheese（143，+0.021）、LIVING_ROOM_SCENE2 soup and tomato sauce（140，−0.005）、LIVING_ROOM_SCENE2 cream cheese and butter（71，−0.009）、LIVING_ROOM_SCENE5 two mugs on plates（100，−0.043）、LIVING_ROOM_SCENE6 mug and pudding（83，+0.016）、STUDY_SCENE1 book in caddy（6，+0.222）。兩個最大的正值來自配對最少的兩個任務。來源：`one_update_direction.csv`、`one_update_per_task.csv`。

依 B9：「Robustness（seed、任務、U-last、c = 13、Logistic Regression）方向不一致時，分開呈現，結論只適用於主要比較的設定。」seed 與任務的方向不一致，所以上表分開呈現；U-last、c = 13 與 Logistic Regression 的點估計都是正的。主要比較本身是「暫不判定」，所以這裡沒有可以限制的結論。

## 7. 成本（B6）

量測：`complementarity/scripts/ou_cost.py`，同一台機器、同一個 session（server B 的一張 RTX 3090 GPU，PyTorch 2.10，float32、TF32 關閉），隨機權重與隨機影像（延遲與數值無關）。影像編碼 = 一次 Policy Call 的兩張影像（agent-view 與 wrist，256 × 256 uint8），含前處理、傳回主機、再放回 GPU 的 3,072 維特徵；200 次的中位數（30 次暖機）。監控器 = batch 1、狀態沿用；每筆 episode 的迴圈整段計時（「讀快取特徵」200 次、「現場編碼」50 次的中位數）。來源：`one_update_cost.json`、`one_update_cost.csv`。

| 項目 | 中位數（ms） |
|---|---|
| 一次影像編碼（兩張影像） | 9.23 |
| M4 一次呼叫 | 0.25 |
| M6 / M7 一次呼叫（= U 舊畫面支一步） | 0.32 |
| U 在評分呼叫多走的新畫面一步 | 0.33 |

每筆 episode 到 cutoff 為止（ms）：

| 監控器 | 影像編碼次數 | c = 13：讀快取 | c = 13：現場編碼 | c = 25：讀快取 | c = 25：現場編碼 |
|---|---|---|---|---|---|
| M4 | 0 | 2.9 | 2.9 | 5.6 | 5.6 |
| M6 | 1 | 4.1 | 12.9 | 7.8 | 16.7 |
| U | 2（第 0 次與評分呼叫） | 4.4 | 22.4 | 8.1 | 26.0 |
| M7 | c | 4.1 | 125.2 | 7.8 | 241.6 |

「現場編碼」的整段實測與「讀快取 + 編碼次數 × 9.23 ms」的相加差距在 3% 以內（`sum_of_parts_ms` 欄；最大的是 c = 13 的 M6，12.9 對 13.3 ms）。U 比 M6 多一次影像編碼與一個 LSTM 步，c = 25 時每筆 episode 多約 9.2 ms；M7 多 24 次編碼。第一階段的量測（4.0 / 14.1 / 233.7 ms，M4 / M6 / M7 每 25 次呼叫，`docs/experiments/03_rq3/results.md` 第 7 節）是把各部分的延遲相加，量法不同，只作對照，不套用到 U。這張表沒有計入渲染、相機擷取或 Policy 本身的推論時間。

## 8. 訓練紀錄（B8）

| run | 內容 | 模型數 | 失敗 | 牆鐘時間 | 各模型訓練時間合計 | 每個模型的中位數 |
|---|---|---|---|---|---|---|
| main | every、last × c = 13、25 × 5 折 × 3 seed × 4 組格點 | 240（236 個新訓練 + 4 個試跑） | 0 | 434 秒 | 1,649 秒 | c = 13：5.1 秒；c = 25：8.7 秒 |
| negctl | every、c = 25、打亂標籤、seed 0–2 | 60 | 0 | 193 秒 | 726 秒 | 12.4 秒 |
| negctl_extra（不是預先指定，排查用） | 同上，seed 3–12 | 200 | 0 | 617 秒 | 2,332 秒 | 11.0 秒 |

- 全部在 server B 的 GPU 1（RTX 3090）上，4 個 worker 共用一張 GPU（所以每個模型比試跑的 3.0 秒慢）。B8 的規則給的是「全部執行、不縮減」，實際也全部完成，沒有因程式、資料或時間中止。
- 格點選擇（依驗證損失）與最佳 epoch：`one_update_grid_choice.csv`；彙總在 `one_update_train_time.csv`。主要 run 選到的最佳 epoch（0 起算）中位數都是 1（最大值：every c = 13 為 4，every c = 25 為 4，last c = 13 為 5，last c = 25 為 8）；every、c = 25 的 15 個 (fold, seed) 選到 lr 3e−4 / wd 1e−4 7 次、lr 1e−3 / wd 1e−4 6 次、lr 3e−4 / wd 1e−2 2 次。打亂標籤的模型最佳 epoch 中位數是 5。
- Logistic Regression：10 次擬合（2 個 cutoff × 5 折），每次約 10 秒，server A 的 CPU。
- GPU 記憶體峰值（reserved）：c = 13 為 974 MiB，c = 25 為 1,848 MiB。
- 磁碟：`$COMP_WORK/ou/` 2.3 GB（預算 3 GB），`$COMP_WORK/out/07_one_update/` 0.8 MB。逐 episode 的分數留在 server（`$COMP_WORK/ou/scores/`）。

## 9. 限制

- **B7 未通過**：打亂標籤後，晚的呼叫的當下分數在 Within-scene 配對中仍偏向失敗那一次（AUROC 約 0.55 到 0.60）。排查見 [`diagnosis.md`](diagnosis.md)。第一階段已存的打亂標籤模型改用同樣的當下分數時（c = 13，第 12 次呼叫，第 3.2 節），只有 M6 的區間下界高於 0.5（0.535 [0.503, 0.567]）；M4（0.493 [0.462, 0.526]）與 M7（0.511 [0.481, 0.542]）的區間都包含 0.5。這是排查用的描述（不是預先指定），不重新解讀第一階段用 running max 的打亂標籤檢查。
- 只測固定時點（c = 13、25），不聲稱找到最佳的取像時機，也不涉及主動取樣。
- 標籤是最終成敗，主張限於 Failure Prediction，不涉及失誤發生的時間。
- 影像特徵是 Frozen 的池化特徵，只在 Policy Call 時取樣。
- 有影像輸入的 LSTM 在 1 到 2 個 epoch 後就停止改善；每折只有 1,920 筆訓練 episode。
- 只有一個 Policy（SmolVLA），只有模擬環境。
- 探索性分析，使用的是已經看過其他結果的資料；舊資料重新分析不是獨立驗證。

## 10. 重跑

在 server 上 `source <mirror>/complementarity/env.sh`；GPU 工作前在本機執行 `bash complementarity/tools/gpu_status.sh <MiB>`，export 它 PICK 的變數，並用 nvidia-smi 確認；超過五分鐘的工作放進 tmux（`comp-` 開頭）。

```bash
P="nice -n 10 $COMP_PY -B"; O=$COMP_WORK/out/07_one_update
# GPU（8,000 MiB）：完整訓練、打亂標籤、排查用的另 10 個打亂 seed
$P complementarity/scripts/ou_run.py train --run main --variants every,last --cutoffs 13,25 --workers 4
$P complementarity/scripts/ou_run.py train --run negctl --variants every --cutoffs 25 --shuffle-labels --workers 4
$P complementarity/scripts/ou_run.py train --run negctl_extra --variants every --cutoffs 25 --seeds 3,4,5,6,7,8,9,10,11,12 --shuffle-labels --workers 4
# GPU（4,000 MiB）：B7 等價（全部模型）、自我測試重跑、影像內容檢查（20 次 donor）
$P complementarity/scripts/ou_run.py rescore --run main --mode v0 --out $O --threads 4
M=$COMP_WORK/ou/runs/main/models
$P complementarity/scripts/ou_selftest.py model --threads 4 --trained $M/ou-every-c25-f1-s1-lr0.001_wd0.0001.pt,$M/ou-last-c25-f4-s2-lr0.0003_wd0.01.pt,$M/ou-every-c13-f2-s0-lr0.001_wd0.01.pt,$M/ou-last-c13-f3-s1-lr0.0003_wd0.0001.pt --out-json $O/selftest_b7.json
$P complementarity/scripts/ou_run.py rescore --run main --variants every,last --cutoffs 13,25 --mode donor --threads 4
# CPU（CUDA_VISIBLE_DEVICES=""）：評估程式的合成測試、Logistic Regression 版本
$P complementarity/scripts/ou_selftest.py evalsynth --out-json $O/selftest_eval.json
$P complementarity/scripts/ou_lr.py --cutoffs 13,25
# CPU：逐 episode 分數檔、B7、M4 重現，之後才是結果
$P complementarity/scripts/ou_eval.py scores --run main --variants every,last --cutoffs 13,25
$P complementarity/scripts/ou_eval.py scores --run negctl --variants every --cutoffs 25
$P complementarity/scripts/ou_eval.py negctl --run negctl --variants every --cutoffs 25 --out $O
$P complementarity/scripts/ou_eval.py m4repro --cutoffs 13,25 --out $O
$P complementarity/scripts/ou_eval.py b7 --variants every,last --cutoffs 13,25 --out $O
# 排查（不是預先指定）
$P complementarity/scripts/ou_eval.py scores --run negctl_extra --variants every --cutoffs 25 --seeds 3,4,5,6,7,8,9,10,11,12
$P complementarity/scripts/ou_eval.py negctl --run negctl_extra --variants every --cutoffs 25 --out $O
$P complementarity/scripts/ou_eval.py negdiag --out $O
$P complementarity/scripts/ou_eval.py atyp --out $O
# 結果（--b7 必須與 b7_checks.json 一致）、摘要表、圖
$P complementarity/scripts/ou_eval.py report --run main --variants every,last,lr --cutoffs 13,25 --pairings within,cross,same_task --b7 fail --out $O
$P complementarity/scripts/ou_eval.py summary --variants every,last --cutoffs 13,25 --out $O
for r in negctl negctl_extra; do $P complementarity/scripts/ou_eval.py report --run $r --variants every --cutoffs 25 --pairings within,cross,same_task --b7 fail --out $O; done
$P complementarity/scripts/ou_figures.py --out $O
# GPU（4,000 MiB）：成本
$P complementarity/scripts/ou_cost.py --out-json $O/one_update_cost.json --out-csv $O/one_update_cost.csv
# 本機
bash complementarity/tools/fetch_results.sh 07_one_update
```

## 11. 檔案（`complementarity/results/07_one_update/`）

| 檔案 | 內容 |
|---|---|
| `decision.json` | ΔUpdate、區間、B9 規則與判讀、第二張表 |
| `b7_checks.json` | B7 四項的實測與判定 |
| `one_update_scores.csv` | 每一個 AUROC：版本、cutoff、分支、配對、計分方式、點估計、區間、各 seed、配對數、場景數、地位 |
| `one_update_paired_ci.csv` | 每一個差值與區間、各 seed、地位；主要列附 B9 判讀 |
| `one_update_per_task.csv`、`one_update_per_seed.csv`、`one_update_direction.csv` | 各任務、各 seed、方向 |
| `one_update_calibration.csv`、`one_update_absdiff.csv`、`one_update_donor.csv` | Log Loss 與 Brier Score、|uᶠ − uᴿ| 的分布、影像內容檢查 |
| `one_update_m4_reproduction.csv`、`m4_labelfree_check.csv` | 已發表 M4 的重現 |
| `one_update_negctl_negctl.csv`、`one_update_negctl_negctl_extra.csv`、`one_update_negdiag*.csv`、`*_negctl*.csv` | 打亂標籤的檢查與排查（排查不是預先指定） |
| `one_update_grid_choice.csv`、`one_update_train_time.csv` | 格點選擇、最佳 epoch、訓練時間與記憶體 |
| `one_update_cost.json`、`one_update_cost.csv` | 成本 |
| `v0_equivalence_main.csv`、`selftest_b7.json`、`selftest_eval.json` | B7 等價、自我測試、評估程式的合成測試 |
| `figures/fig_one_update_data.csv` | 圖的數字 |
| `predictions.json`、`diag_*.csv`、`diag_*.json`、`selftest_labels.json`、`one_update_negctl_diag_*.csv`、`figures/fig_label_schemes_data.csv` | 打亂標籤未通過的診斷（X2c，不是預先指定），見 [`diagnosis.md`](diagnosis.md) |

程式：`complementarity/src/comp/one_update.py`、`complementarity/scripts/ou_run.py`、`ou_eval.py`、`ou_selftest.py`、`ou_lr.py`、`ou_cost.py`、`ou_figures.py`、`ou_diag.py`（診斷）。
