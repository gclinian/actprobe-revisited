# 第二階段總表與摘要：監控器已讀動作與 Proprioception 時，影像還能加多少？

**地位：探索性分析。** 第二階段的全部分析都在看過第一階段結果之後才提出；預定分析的規則在數字產生之前寫進 [`PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md)，之後才追加的項目（ΔUpdate 檢查失敗後的診斷、描述性統計）都標為「未預先指定」，不作為證據。第一階段兩個預先約定的主要結果（ΔFusion、ΔVision）不受影響，本文件只原樣引用。ΔUpdate 的正式結論是**暫不判定**，因為一項事先約定的檢查沒有通過（更動紀錄 3）。

本文件的每個數字都由 [`complementarity/scripts/p2_summary.py`](../../../complementarity/scripts/p2_summary.py) 從已查核的結果檔讀出，寫在 [`official_table.csv`](../../../complementarity/results/09_phase2_summary/official_table.csv)（260 列，每列有 `source_file` 與 `source_selector`）。文中括號裡的 `A-25-wi-M7mM6` 這類代號是該表的 `id`，可以直接查到來源檔與列。數字的寫法是「點估計 [95% CI 下界, 上界]」，0–1 尺度取三位小數；AUROC 的「點」(points) 是 0–1 數值乘 100、取一位小數。

## 先講結果

1. **初始影像（M6 − M4）沒有在任何配對下有改善。** SmolVLA 在同一場景內，前 13 次 Policy Call 與 0 無法區分（+0.001 [−0.032, +0.033]，`A-13-wi-M6mM4`），到第 25 次變低（−0.064 [−0.106, −0.021]，`A-25-wi-M6mM4`）；跨場景配對在兩個時點都變低。計畫預期的情況 (i)「初始影像在跨場景有幫助，D 明確為正」**沒有發生**：D 是 −0.071 [−0.133, −0.010]（c = 13，`A-13-D`）與 −0.044 [−0.111, +0.021]（c = 25，`A-25-D`）。
2. **持續看影像（M7 − M6）在 c = 25 的跨場景配對（以及包含它們的 same-task 配對）有改善**（跨場景 +0.053 [+0.018, +0.094]，`A-25-cr-M7mM6`；same-task +0.052 [+0.018, +0.091]，`A-25-st-M7mM6`）；同一場景內是 +0.033 [−0.011, +0.075]（`A-25-wi-M7mM6`），無法區分。改善的對象是本來就低於 M4 的 M6，所以視覺的總效果 M7 − M4 在同一場景內是 −0.031 [−0.077, +0.013]（`A-25-wi-M7mM4`），跨場景是 −0.055 [−0.099, −0.014]（`A-25-cr-M7mM4`）。
3. **只補看一次當前畫面（ΔUpdate）：暫不判定。** 數字是 +0.003 [−0.013, +0.020]（815 對、151 個場景，`D-main`），但事先約定的打亂標籤檢查 B7 (iii) 沒有通過：任務內打亂標籤後，uF 與 uR 的同場景 AUROC 是 0.596 [0.555, 0.640] 與 0.593 [0.554, 0.634]（`D-B7-iii-uF`、`D-B7-iii-uR`），區間下界都高於 0.5。這項比較撤下、不當證據，連同未通過的檢查一起留在紀錄中。
4. **第二個 Policy（π0.5）的方向大多與 SmolVLA 相同**：兩個對齊時點的六個差值中有五個符合更動紀錄 2 的「重現」定義（`F-sbs-*`）。在 250 個環境步，加入初始影像讓同場景 AUROC 變低（M6 − M4 = −0.188 [−0.268, −0.105]，`F-50-M6mM4`）。π0.5 只有 127 到 158 對配對，區間很寬，這個重現的檢定力低。
5. 沒有任何一列支持「影像沒有用」，也沒有任何一列支持「影像有用」；所有結果都只針對最終成敗的預測，不涉及失誤發生的時間。

## (a) 問題、資料與地位

第二階段問的是：**監控器已經讀得到動作與 Proprioception 時，第一張影像能增加什麼，之後的影像又增加什麼？** 監控器的輸入用四個符號表示：A 是每次 Policy Call 發出並被執行的 Action Chunk，P 是該次呼叫時的 Proprioception，V₀ 是第 0 次呼叫的影像特徵，Vₜ 是當次呼叫的影像特徵（Frozen DINOv3 ViT-B/16 的 pooled 特徵，agent-view 與 wrist 兩個視角）。M4 = A + P；M6 = A + P + V₀（第二個影像欄位也填 V₀）；M7 = A + P + V₀ + Vₜ。M6 與 M7 架構與參數量相同。One-Update 監控器 U 讀 A + P + V₀，影像欄位在計分的那一次呼叫（c − 1）換成當下的 Vₜ 時稱為 uF（fresh），一直用 V₀ 時稱為 uR（stale）；ΔUpdate = AUROC(uF) − AUROC(uR)。c 是 cutoff：只用第 0 到第 c − 1 次呼叫。

資料有三批。第一批（依配對方式比較，[`06_pairing`](../06_pairing/results.md)）與第二批（One-Update，[`07_one_update`](../07_one_update/results.md)）用的是第一階段同一批 SmolVLA 在 LIBERO-10 模擬環境的完成紀錄，只是重新切分與重新訓練；**所以它們不是第一階段的獨立驗證**。選做項目（[`08_second_policy`](../08_second_policy/results.md)）是第二個 Policy π0.5 在**相同場景**上的 1,500 筆完成紀錄（1,359 成功、141 失敗，`08_second_policy/inventory.json` 的 `n_success`、`n_fail`），在 π0.5 自己的場景分折上重訓 M4、M6、M7；這是跨 Policy 的重現，不是模型的零樣本轉移。π0.5 每 5 個環境步呼叫一次，SmolVLA 每 10 步，所以依相同環境步數對齊：c′ = 2c（26 ↔ 13，50 ↔ 25）；c′ = 2c − 1（25、49）是對齊方式的敏感度。

主要的指標是**同場景 AUROC**（within-scene）：同一場景（同任務、同初始狀態）中一次失敗與一次成功的配對，成功那次在 cutoff 時仍在執行；失敗那次分數較高記 1，相等記 0.5；三個 training seed 的配對值先平均再對配對平均。cross-scene 是同任務、同測試折、不同場景的配對；same-task 是兩者合起來（within + cross 的配對數等於 same-task 的配對數，腳本有檢查）。除非另外註明，區間都是 95% percentile bootstrap，在各任務內以場景為單位重抽 2,000 次（[init]）。δ = 0.03 是追加約定的實務門檻。

`status` 欄的四種地位（下表簡寫）：

| 簡寫 | 地位 |
|---|---|
| P-pri | 第一階段預先約定的主要比較（pre-registered primary (phase 1)） |
| P-sec | 第一階段預先約定的次要比較（pre-registered secondary (phase 1)） |
| E-fixed | 探索性，比較與判讀規則在數字產生前寫進追加約定（exploratory, fixed in the addendum before its number） |
| NPS | 未預先約定，只作描述（not pre-specified, descriptive） |

`reading` 欄是來源文件依規則得到的判讀，原樣複製；差值依追加約定 A8 的四種說法：改善（區間下界 > 0）、變低（上界 < 0）、無法區分且上界 < 0.03（排除 0.03 以上的增益）、無法區分且上界 ≥ 0.03（不能排除 0.03 的增益）。

## (b) 主表

### 摘要表（27 列）

來源：[`headline.md`](../../../complementarity/results/09_phase2_summary/headline.md)，由腳本產生，本節原樣複製。0–1 尺度與 points 是同一個數字的兩種寫法；損失（log loss）沒有 points。

| quantity | policy | c (env steps) | pairing | pairs / scenes | 0–1 scale [95% CI] | points [95% CI] | status | reading | id |
|---|---|---|---|---|---|---|---|---|---|
| initial image M6 − M4 | SmolVLA | 13 (130) | within-scene | 1,190 / 188 | +0.001 [−0.032, +0.033] | +0.1 [−3.2, +3.3] | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | `A-13-wi-M6mM4` |
| initial image M6 − M4 | SmolVLA | 25 (250) | within-scene | 815 / 151 | −0.064 [−0.106, −0.021] | −6.4 [−10.6, −2.1] | E-fixed | lower (95% upper bound < 0) | `A-25-wi-M6mM4` |
| initial image M6 − M4 | SmolVLA | 13 (130) | cross-scene | 26,062 / 480 | −0.070 [−0.123, −0.016] | −7.0 [−12.3, −1.6] | E-fixed | lower (95% upper bound < 0) | `A-13-cr-M6mM4` |
| initial image M6 − M4 | SmolVLA | 25 (250) | cross-scene | 15,713 / 376 | −0.108 [−0.163, −0.052] | −10.8 [−16.3, −5.2] | E-fixed | lower (95% upper bound < 0) | `A-25-cr-M6mM4` |
| continued vision M7 − M6 | SmolVLA | 25 (250) | within-scene | 815 / 151 | +0.033 [−0.011, +0.075] | +3.3 [−1.1, +7.5] | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | `A-25-wi-M7mM6` |
| continued vision M7 − M6 | SmolVLA | 25 (250) | cross-scene | 15,713 / 376 | +0.053 [+0.018, +0.094] | +5.3 [+1.8, +9.4] | E-fixed | improves (95% lower bound > 0) | `A-25-cr-M7mM6` |
| total vision M7 − M4 | SmolVLA | 25 (250) | within-scene | 815 / 151 | −0.031 [−0.077, +0.013] | −3.1 [−7.7, +1.3] | E-fixed | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more | `A-25-wi-M7mM4` |
| total vision M7 − M4 | SmolVLA | 25 (250) | cross-scene | 15,713 / 376 | −0.055 [−0.099, −0.014] | −5.5 [−9.9, −1.4] | E-fixed | lower (95% upper bound < 0) | `A-25-cr-M7mM4` |
| D = (M6 − M4)cross − (M6 − M4)within | SmolVLA | 13 (130) | cross-scene minus within-scene | 27,252 / 480 | −0.071 [−0.133, −0.010] | −7.1 [−13.3, −1.0] | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); lower (95% upper bound < 0) | `A-13-D` |
| D = (M6 − M4)cross − (M6 − M4)within | SmolVLA | 25 (250) | cross-scene minus within-scene | 16,528 / 376 | −0.044 [−0.111, +0.021] | −4.4 [−11.1, +2.1] | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more | `A-25-D` |
| initial risk: test log loss, (task + P₀ + V₀) − (task + P₀) | SmolVLA | call 0 only (0) | not applicable | — / 500 | +0.034 [+0.017, +0.051] |  | E-fixed | worse: loss higher with V0 (interval wholly above 0) | `B-log-3m2` |
| ΔUpdate = AUROC(uF) − AUROC(uR), main | SmolVLA | 25 (250) | within-scene | 815 / 151 | +0.003 [−0.013, +0.020] | +0.3 [−1.3, +2.0] | E-fixed | not judged (a B7 check failed) [B7: failed] | `D-main` |
| B7 (iii): AUROC(uF) after within-task shuffled labels | SmolVLA | 25 (250) | within-scene | 815 / 151 | 0.596 [0.555, 0.640] | 59.6 [55.5, 64.0] | E-fixed | B7 (iii) fail; rule part: lower end not above 0.5 -> not met | `D-B7-iii-uF` |
| B7 (iii): AUROC(uR) after within-task shuffled labels | SmolVLA | 25 (250) | within-scene | 815 / 151 | 0.593 [0.554, 0.634] | 59.3 [55.4, 63.4] | E-fixed | B7 (iii) fail; rule part: lower end not above 0.5 -> not met | `D-B7-iii-uR` |
| uF − M4 (same scoring) | SmolVLA | 25 (250) | within-scene | 815 / 151 | −0.018 [−0.051, +0.014] | −1.8 [−5.1, +1.4] | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) | `D-25-uFmM4` |
| uF − uR at c = 13 | SmolVLA | 13 (130) | within-scene | 1,190 / 188 | +0.010 [−0.013, +0.035] | +1.0 [−1.3, +3.5] | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) | `D-13-main` |
| U-last: uF − uR | SmolVLA | 25 (250) | within-scene | 815 / 151 | +0.015 [−0.008, +0.040] | +1.5 [−0.8, +4.0] | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) | `D-25-last` |
| uF − uR, U trained on truth-free Bernoulli labels | SmolVLA | 25 (250) | within-scene | 815 / 151 | +0.016 [−0.010, +0.043] | +1.6 [−1.0, +4.3] | NPS |  | `D-diag-bern-uFmuR-scene` |
| uF − uR, U trained on labels permuted across tasks | SmolVLA | 25 (250) | within-scene | 815 / 151 | +0.000 [−0.023, +0.024] | +0.0 [−2.3, +2.4] | NPS |  | `D-diag-glob-uFmuR-scene` |
| label-free score: −(end-effector path length) | SmolVLA | 25 (250) | within-scene | 815 / 151 | 0.713 [0.660, 0.765] | 71.3 [66.0, 76.5] | NPS |  | `E-25-path` |
| STAC-Single (reference) | SmolVLA | 25 (250) | within-scene | 815 / 151 | 0.755 [0.708, 0.800] | 75.5 [70.8, 80.0] | NPS |  | `E-25-stac` |
| π0.5 initial image M6 − M4 | π0.5 | 26 (130) | within-scene | 158 / 79 | +0.076 [−0.003, +0.155] | +7.6 [−0.3, +15.5] | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | `F-26-M6mM4` |
| π0.5 initial image M6 − M4 | π0.5 | 50 (250) | within-scene | 127 / 69 | −0.188 [−0.268, −0.105] | −18.8 [−26.8, −10.5] | E-fixed | lower (95% upper bound < 0) | `F-50-M6mM4` |
| π0.5 continued vision M7 − M6 | π0.5 | 50 (250) | within-scene | 127 / 69 | +0.077 [−0.014, +0.169] | +7.7 [−1.4, +16.9] | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | `F-50-M7mM6` |
| ΔFusion (phase 1, primary) | SmolVLA | 13 (130) | within-scene | 1,190 / 188 | −0.006 [−0.026, +0.012] | −0.6 [−2.6, +1.2] | P-pri | gain is limited (< delta): checks passed and upper end < delta | `G-dfusion` |
| ΔVision = M7 − M6 (phase 1, primary) | SmolVLA | 13 (130) | within-scene | 1,190 / 188 | −0.019 [−0.058, +0.019] | −1.9 [−5.8, +1.9] | P-pri | limited gain (< delta); applies only to LSTM, c = 13 (pre-registration change-log entry 2); the stricter reading (a) would be 'not judged'; cite together with the shuffled-label M7 - M6 | `G-dvision` |
| Visual Swap on M7 (phase 1) | SmolVLA | 25 (250) | within-scene | 815 / 151 | −0.118 [−0.163, −0.073] | −11.8 [−16.3, −7.3] | P-sec | auxiliary; interval wholly below 0 | `G-swap-25` |

### 完整表

260 列依區塊列在本文件最後的〈附錄：完整表〉，也在 [`tables.md`](../../../complementarity/results/09_phase2_summary/tables.md)。機器可讀的版本是 [`official_table.csv`](../../../complementarity/results/09_phase2_summary/official_table.csv)，有本文件沒有列出的欄位：`n_tasks`、未進位的 `point`/`lo95`/`hi95`、`interval_type`、`note`（含 97.5% 區間、以任務重抽的區間等補充）、`source_file`、`source_selector`、`source_row`。區塊：

| 區塊 | 內容 | 列數 |
|---|---|---|
| A | 依配對方式的 M4、M6、M7 與三個差值、D、限定後的 D、Logistic Regression 方向檢查（SmolVLA，c = 13、25） | 62 |
| B | 初始風險檢查：只用任務 / + P₀ / + V₀ 的測試 log loss 與 Brier score 及差值 | 12 |
| C | 中段基準（c = 25）：M4、M6、M7 的驗證損失、訓練損失、最佳 epoch、最佳 epoch ≤ 2 的模型數 | 12 |
| D | One-Update：ΔUpdate、B7 四項檢查、uF / uR / 同計分 M4、次要列、標籤做法診斷、P1–P3 與假說 H、成本 | 72 |
| E | 不需標籤的動作分數（描述） | 18 |
| F | π0.5：水準與差值（c′ = 26、50、25、49）、Logistic Regression、與 SmolVLA 並列、三種標籤對照、每次排除一個任務、最大任務的配對比例 | 74 |
| G | 第一階段的參考數字：ΔFusion、ΔVision、打亂標籤的 M7 − M6、Visual Swap、STAC-Single、成本 | 10 |

## (c) 可以說什麼，不可以說什麼

### 計畫預期的五種情況，哪些發生了

| 情況（計畫原文的意思） | 是否發生 | 依據 |
|---|---|---|
| (i) 初始影像在跨場景有幫助，而且 D 明確為正 | **沒有發生** | 跨場景 M6 − M4：c = 13 為 −0.070 [−0.123, −0.016]、c = 25 為 −0.108 [−0.163, −0.052]，都是「變低」（`A-13-cr-M6mM4`、`A-25-cr-M6mM4`）。D：−0.071 [−0.133, −0.010]、−0.044 [−0.111, +0.021]（`A-13-D`、`A-25-D`）；限定兩個場景都有同場景配對後是 −0.066 [−0.140, +0.010]、−0.021 [−0.104, +0.068]（`A-13-Dr`、`A-25-Dr`）。四個都不是「D 明確為正」 |
| (ii) Visual Swap 會降分，補看當前畫面卻沒有清楚改善：模型對影像與動作的錯配敏感；現有資料不足以證明補看畫面有實際效益 | **數字的型態相符，但沒有正式套用** | Visual Swap 在 c = 25 降分 −0.118 [−0.163, −0.073]（`G-swap-25`，輔助），在 c = 13 是 −0.021 [−0.053, +0.012]，區間包含 0（`G-swap-13`）。ΔUpdate 是 +0.003 [−0.013, +0.020]（`D-main`）。追加約定 B9 的第二張表（(ii)–(iv) 的說法）因為 B7 未通過而**沒有套用**（`07_one_update/decision.json` 的 `second_table` 為 null）。可以說的只到更動紀錄 3 的共同結論：兩種讀法都不支持補看一次畫面有改善 |
| (iii) 補看一次有改善，但沒有勝過同樣計分的 M4 | **沒有發生** | ΔUpdate 的區間包含 0（同上），而且暫不判定 |
| (iv) 補看一次有改善，也勝過同樣計分的 M4 | **沒有發生** | 同上；uF − M4（同樣用 c − 1 的當下分數）是 −0.018 [−0.051, +0.014]（`D-25-uFmM4`，只列數字，不解讀） |
| (v) 區間包含 0：上界高於 +0.03 時仍可能有實務意義的增益；上界低於 +0.03 時只排除這個幅度的增益，不宣稱等效 | **多個差值屬於這一類**，見下表 | |

屬於 (v) 的差值（同場景，LSTM，running max；判讀照 A8）：

| 差值 | 數字 | 上界與 δ | `id` |
|---|---|---|---|
| SmolVLA 初始影像 M6 − M4，c = 13 | +0.001 [−0.032, +0.033] | 上界 ≥ 0.03，不能排除 0.03 的增益 | `A-13-wi-M6mM4` |
| SmolVLA 持續看影像 M7 − M6，c = 13（即第一階段的 ΔVision） | −0.019 [−0.058, +0.019] | 上界 < 0.03，排除 0.03 以上的增益 | `A-13-wi-M7mM6`、`G-dvision` |
| SmolVLA 持續看影像 M7 − M6，c = 25 | +0.033 [−0.011, +0.075] | 上界 ≥ 0.03，不能排除 | `A-25-wi-M7mM6` |
| SmolVLA 視覺總效果 M7 − M4，c = 13 | −0.017 [−0.054, +0.021] | 上界 < 0.03，排除 | `A-13-wi-M7mM4` |
| SmolVLA 視覺總效果 M7 − M4，c = 25 | −0.031 [−0.077, +0.013] | 上界 < 0.03，排除 | `A-25-wi-M7mM4` |
| π0.5 初始影像 M6 − M4，c′ = 26 | +0.076 [−0.003, +0.155] | 上界 ≥ 0.03，不能排除 | `F-26-M6mM4` |
| π0.5 持續看影像 M7 − M6，c′ = 26 | −0.040 [−0.100, +0.020] | 上界 < 0.03，排除 | `F-26-M7mM6` |
| π0.5 視覺總效果 M7 − M4，c′ = 26 | +0.036 [−0.048, +0.120] | 上界 ≥ 0.03，不能排除 | `F-26-M7mM4` |
| π0.5 持續看影像 M7 − M6，c′ = 50 | +0.077 [−0.014, +0.169] | 上界 ≥ 0.03，不能排除 | `F-50-M7mM6` |

ΔUpdate 不列在這張表：它的正式結論是暫不判定（見下）。

### ΔUpdate 的兩種讀法

**正式結論：暫不判定。** ΔUpdate = +0.003 [−0.013, +0.020]（`D-main`，c = 25，815 對、151 個場景）。B7 的四項檢查中 (i) 時間順序、(ii) 等價、(iv) 場景不重疊都通過（`D-B7-i`、`D-B7-ii`、`D-B7-iv`），(iii) 打亂標籤沒有通過：差值的條件成立（打亂後 uF − uR = +0.003 [−0.029, +0.040]，`D-B7-iii-diff`），但水準的條件不成立（上面第 3 點的 0.596 與 0.593，區間下界高於 0.5）。依 B9，ΔUpdate 這項比較撤下、不當證據，連同未通過的檢查一起保留在紀錄中。

**結果出來之後補記的第二種讀法**（更動紀錄 3 原文）：

> 事後補記的第二種讀法，須標示為事後：打亂標籤的水準條件原本是用來偵測成敗標籤外洩。排查顯示偏高不需要真實標籤，而且兩支共有、差值的區間在三種標籤做法下都包含 0。若只以「差值的區間包含 0」作為這項檢查，B9 的表會讀成「增益有限（小於 δ）」。兩種讀法都**不支持**補看一次畫面有改善。報告引用時必須先寫正式結論「暫不判定」，第二種讀法只能附帶說明，不能單獨引用「已排除 0.03 以上的增益」。

排查（[`diagnosis.md`](../07_one_update/diagnosis.md)，未預先約定）的數字在 D 區塊：用不含真實成敗的 Bernoulli 標籤訓練時 uF − uR = +0.016 [−0.010, +0.043]，跨任務打亂時 +0.000 [−0.023, +0.024]，任務內打亂（seed 3–12）時 −0.001 [−0.030, +0.029]（`D-diag-bern-uFmuR-scene`、`D-diag-glob-uFmuR-scene`、`D-diag-wt-uFmuR-scene`）。事先寫下的三個預測中 P1、P2 沒有成立，P3 成立；外洩的型態沒有出現；假說 H（偏高來自任務間的失敗率差異）未確立（`D-diag-P1`、`D-diag-P2`、`D-diag-P3`、`D-diag-leak`、`D-diag-H`）。所以偏高的來源仍未查明，只知道它不需要真實標籤。

### 逐項：可以說與不可以說

| 發現 | 可以說 | 不可以說 |
|---|---|---|
| 初始影像，同場景 | SmolVLA c = 13 與 0 無法區分且不能排除 0.03 的增益（+0.001 [−0.032, +0.033]）；c = 25 變低（−0.064 [−0.106, −0.021]） | 「初始影像沒有用」「初始影像有害」的一般性說法；只適用於這個監控器、這些特徵與時點 |
| 初始影像，跨場景與 D | 跨場景變低（c = 13 −0.070、c = 25 −0.108）；D 不是明確為正（情況 (i) 沒有發生）。初始風險檢查中加入 V₀ 讓測試 log loss 變差 +0.034 [+0.017, +0.051]（`B-log-3m2`），方向與跨場景變低一致 | 跨場景變低的原因（例如過度擬合訓練場景）是未驗證的可能讀法，不是結論；c = 25 時限定後的 D 點估計約減半，部分差距可能來自樣本組成（`A-25-Dr` 的 note） |
| 持續看影像，同場景 | c = 13 −0.019 [−0.058, +0.019]（排除 0.03 以上的增益，與第一階段 ΔVision 同一列）；c = 25 +0.033 [−0.011, +0.075]（不能排除） | 「持續看影像在後段有幫助」：同場景的區間包含 0 |
| 持續看影像，跨場景 c = 25 | +0.053 [+0.018, +0.094]，改善（探索性） | 把它當成視覺有用的證據：M7 − M4 在同一列配對仍是 −0.055 [−0.099, −0.014]，比較基準 M6 本身低於 M4 |
| ΔUpdate | 正式結論「暫不判定」；附帶說明時引用更動紀錄 3 的第二種讀法，並標明是事後補記 | 單獨引用「已排除 0.03 以上的增益」；把 U-last、c = 13、uF − M4 等次要列當作結論（B7 未通過，只列數字） |
| π0.5 | 六個差值中五個依定義「重現」；250 步加入初始影像變低（−0.188 [−0.268, −0.105]）；任務內打亂標籤的檢查通過（`F-ctl-wt-*`） | 「兩個 Policy 的結果一致」：區間很寬，檢定力低；持續看影像的方向在 c′ = 49、50 與 Logistic Regression 之間不穩定（`F-49-M7mM6` −0.030、`F-50-M7mM6` +0.077、`F-LR-26-M7mM6` −0.076 [−0.145, −0.007]） |
| Visual Swap | c = 25 換成同場景另一次重複的畫面會降分（−0.118 [−0.163, −0.073]）：這顯示 M7 在 c = 25 用到當下影像；Swap 製造不自然的組合，只作輔助證據 | 「監控器看見了失誤」或「監控器能定位失誤發生的時間」：標籤是最終成敗，Swap 只顯示輸出依賴影像 |
| 不需標籤的動作分數 | c = 25 時 −(末端路徑長度) 是 0.713 [0.660, 0.765]，STAC-Single 是 0.755 [0.708, 0.800]（`E-25-path`、`E-25-stac`，描述） | 任何比較結論：這些分數是看過資料後才提出的（`note`） |

## (d) 第一階段的中段問題，現在的樣子

第一階段留下的問題：c = 25（250 個環境步）時，持續看影像的 M7 比只看第一張影像的 M6 高 3.3 點，卻比完全不看影像的 M4 低 3.1 點（下表 `A-25-wi-M7mM6`、`A-25-wi-M7mM4`）。第二階段的數字如下，只作描述，不作因果主張。

同場景（SmolVLA，LSTM，running max，815 對、151 個場景）：

| 量 | 0–1 [95% CI] | points | `id` |
|---|---|---|---|
| M4 = A + P | 0.696 [0.649, 0.740] | 69.6 | `A-25-wi-M4` |
| M6 = A + P + V₀ | 0.631 [0.588, 0.676] | 63.1 | `A-25-wi-M6` |
| M7 = A + P + V₀ + Vₜ | 0.664 [0.616, 0.710] | 66.4 | `A-25-wi-M7` |
| M7 − M6 | +0.033 [−0.011, +0.075] | +3.3 | `A-25-wi-M7mM6` |
| M7 − M4 | −0.031 [−0.077, +0.013] | −3.1 | `A-25-wi-M7mM4` |
| M6 − M4 | −0.064 [−0.106, −0.021] | −6.4 | `A-25-wi-M6mM4` |

跨場景（15,713 對、376 個場景）的型態相同而且更明顯：M7 − M6 = +0.053 [+0.018, +0.094]，M7 − M4 = −0.055 [−0.099, −0.014]，M6 − M4 = −0.108 [−0.163, −0.052]。也就是說，「M7 高於 M6」主要反映 M6 低於 M4，M7 補回其中一部分。

訓練行為（c = 25，每個監控器 15 個被選中的模型 = 5 折 × 3 seed；epoch 從 0 起算；`C-25-*`）：

| 監控器 | 選中模型的驗證損失（平均） | 最佳 epoch 的訓練損失（平均） | 最佳 epoch 中位數（範圍） | 最佳 epoch ≤ 2 的模型數 |
|---|---|---|---|---|
| M4 | 0.472 | 0.422 | 7（3–30） | 0 / 15 |
| M6 | 0.524 | 0.474 | 1（0–3） | 14 / 15 |
| M7 | 0.489 | 0.442 | 1（0–4） | 11 / 15 |

有影像的 M6、M7 最佳 epoch 的中位數都是 1（M4 是 7），驗證損失也都高於 M4；M6 最高。這與 AUROC 的排序（M4 > M7 > M6）一致，但這些數字不能說明為什麼加入 V₀ 會變差。π0.5 在 250 個環境步有相同的型態：M6 − M4 = −0.188 [−0.268, −0.105]，M7 − M6 = +0.077 [−0.014, +0.169]，M7 − M4 = −0.110 [−0.192, −0.023]（`F-50-*`）。

另外兩個描述。計分方式會改變數字：同一個 M4 在 c = 25 用 running max 是 0.696，用第 c − 1 次呼叫的當下分數是 0.744 [0.697, 0.792]（`E-25-m4-current`、`D-25-M4cur`）；ΔUpdate 用的是當下分數，所以 D 區塊的水準不能和 A 區塊直接比。不需訓練的 STAC-Single 在同一組配對是 0.755 [0.708, 0.800]（`G-stac-25`）。

## (e) 圖說

三張圖都在 [`complementarity/figures/09_phase2_summary/`](../../../complementarity/figures/09_phase2_summary/)（PDF 與 PNG），畫出的每個數字都在同目錄名稱相同的 `_values.csv`（在 `complementarity/results/09_phase2_summary/`），有 0–1 與 points 兩種尺度、來源檔與 selector。橫軸是 AUROC 差值的 points（0–1 差值 × 100），灰色帶是 ±δ = ±3 點。

**`fig_p2_pairing`（印刷寬度 7 吋）。** SmolVLA 在 LIBERO-10（模擬），LSTM 監控器 M4 = A + P、M6 = A + P + V₀、M7 = A + P + V₀ + Vₜ（A：被執行的 Action Chunk；P：Proprioception；V₀、Vₜ：第 0 次與當次呼叫的影像特徵），分數是第 0 到 c − 1 次呼叫的 running max，三個 training seed 平均。左：c = 13 次呼叫（130 個環境步），同場景 1,190 對 / 188 個場景、跨場景 26,062 / 480、同任務 27,252 / 480；右：c = 25 次呼叫（250 個環境步），815 / 151、15,713 / 376、16,528 / 376。每列是一個差值（初始影像 M6 − M4、持續看影像 M7 − M6、視覺總效果 M7 − M4），三種符號是三種配對。誤差線是 95% CI（各任務內以場景重抽，2,000 次）。探索性。

**`fig_p2_pairing_poster`（海報版，設計寬度 4.4 吋）。** 與 `fig_p2_pairing` 相同的數字、顏色、符號、灰色帶與兩個面板（腳本檢查兩張圖畫出的數值完全相同；數值檔 `fig_p2_pairing_poster_values.csv`），字級的點數與 7 吋版相同；圖內沒有總標題，Policy、監控器與計分方式由海報的圖說交代。面板標題的數字是同場景與跨場景的配對數 / 場景數。探索性。

**`fig_p2_policies`（印刷寬度 7 吋）。** 同場景的三個差值，SmolVLA（圓點）與 π0.5（菱形），兩者都在 LIBERO-10 的相同場景，各自用自己的完成紀錄與場景分折訓練 LSTM 的 M4、M6、M7；分數是 cutoff 之前各次呼叫的 running max，三個 training seed 平均。左：130 個環境步（SmolVLA c = 13，1,190 對 / 188 個場景；π0.5 c′ = 26，158 / 79）；右：250 個環境步（SmolVLA c = 25，815 / 151；π0.5 c′ = 50，127 / 69）。誤差線是 95% CI（各任務內以場景重抽，2,000 次）。探索性。

**`fig_p2_update`（印刷寬度 3.3 吋）。** SmolVLA，LSTM One-Update 監控器 U（輸入 A + P + V₀；影像欄位在計分的第 c − 1 次呼叫換成 Vₜ 為 uF，一直用 V₀ 為 uR），分數是第 c − 1 次呼叫的當下輸出，同場景配對。上方四列（seed 0–2）：ΔUpdate = uF − uR 在 c = 25 次呼叫（250 個環境步，815 對 / 151 個場景；標記「not judged: a control failed」，因為 B7 (iii) 未通過）、c = 13（130 個環境步，1,190 / 188）、U-last 在 c = 25、uF 減去同樣計分的 M4（c = 25）。下方三列：U 改用三種對照標籤重訓（seed 3–12；任務內打亂、不含真實成敗的 Bernoulli、跨任務打亂）時的 uF − uR，c = 25，屬於事後排查，未預先約定。誤差線是 95% CI（各任務內以場景重抽，2,000 次）。這張圖的任何一列都不是結論。

## (f) 限制，以及不能當證據的比較

限制：

- **影像特徵**：Frozen、pooled 的 DINOv3 特徵，只在 Policy Call 的時點取樣；沒有試過微調或空間特徵。
- **訓練量**：每折 1,920 筆訓練 episode（320 個訓練場景 × 6，[`03_rq3/results.md`](../03_rq3/results.md) 第 9 節），有影像的 LSTM 最佳 epoch 的中位數是 1（`C-25-*-bestepoch`、`C-25-*-le2`）。
- **標籤**：只有最終成敗，不知道失誤何時發生；所有結論限於 Failure Prediction，不能說監控器定位了失誤的時間。
- **資料**：一個 benchmark（LIBERO-10），模擬環境。第一、二批重用第一階段的完成紀錄，不是獨立驗證。
- **π0.5**：只有 141 筆失敗，配對 127 到 158 對，區間很寬；c′ = 50 時最大的任務占 54 / 127 的配對（`F-share-50`），每次排除一個任務重算時，M6 − M4 的 9 個版本（c′ = 50 共 9 個任務）區間上界都低於 0（`F-loto-50-M6mM4-hi`）。
- **π0.5 的兩個但書**：(1) 任務內打亂標籤後，c′ = 26 的 M6 − M4 是 +0.069 [−0.002, +0.142]（`F-ctl-wt-M6mM4`），與真實標籤的 +0.076 [−0.003, +0.155]（`F-26-M6mM4`）大小相近，兩個區間都包含 0（大小的比較不是事先約定的）。(2) 在對齊方式的敏感度時點 c′ = 49，M7 − M4 是 −0.177 [−0.259, −0.092]（`F-49-M7mM4`），與 SmolVLA 的 −0.031 [−0.077, +0.013]（`A-25-wi-M7mM4`）區間不重疊（`F-sbs-49-M7mM4`）；「六個區間都重疊」只對 c′ = 2c 的對齊時點成立。
- **One-Update**：一項事先約定的對照（B7 (iii)）沒有通過，偏高的來源未查明。
- **地位**：第二階段全部是探索性；比較很多，沒有多重比較校正，任何單一「改善」或「變低」都不能當成確認的結果。

不能當證據的比較（可以列出數字，但不能支持任何主張）：

1. ΔUpdate（`D-main`）：正式結論暫不判定。第二種讀法只能附帶說明。
2. D 區塊的所有次要列：c = 13、U-last（兩個時點）、cross-scene、same-task、running max、log loss / Brier、donor frame、Logistic Regression、uF − M4、uR − M4（`reading` 寫「not interpreted」的列）。
3. D 區塊的標籤做法診斷與 P1–P3、H：未預先約定，只用來排查 B7 (iii)。
4. E 區塊（不需標籤的動作分數）：看過資料後才提出，只作描述。
5. A、F 區塊的 Logistic Regression 列：只作方向檢查。
6. 限定後的 D（`A-13-Dr`、`A-25-Dr`）：樣本組成改變，差距的一部分可能來自組成。
7. F 區塊的敏感度時點（c′ = 25、49）、每次排除一個任務、Bernoulli 與跨任務打亂兩種對照：只作 robustness 描述，後兩種對照沒有訂通過標準。
8. 「π0.5 重現了 SmolVLA」不能寫成「兩個 Policy 一致」：重現只是「方向相同且區間重疊」的定義，檢定力低。
9. 第一階段 ΔVision（`G-dvision`）只適用於 LSTM、c = 13，引用時要同時列出打亂標籤的 M7 − M6 = −0.018 [−0.053, +0.017]（`G-negctl`），兩者大小相近。
10. Visual Swap（`G-swap-*`）是輔助比較，不能當成監控器「看見失誤」的證據。
11. 成本（`D-cost-*` 與 `G-cost-*`）：兩組量法不同（`G-cost-M7` 的 note），不能逐一對比。

## (g) 檔案位置與重建方式

| 內容 | 位置 |
|---|---|
| 本階段計畫與規則 | [`docs/plan/PLAN_1223.md`](../../plan/PLAN_1223.md)、[`docs/plan/PREREGISTRATION_ADDENDUM.md`](../../plan/PREREGISTRATION_ADDENDUM.md)（含更動紀錄 1–5） |
| 進度與經過 | [`docs/progress/STATUS.md`](../../progress/STATUS.md) |
| 第一批：依配對方式 | [`06_pairing/results.md`](../06_pairing/results.md)、`reproduction_checks.md`；表 `complementarity/results/06_pairing/`；圖 `complementarity/figures/06_pairing/` |
| 第二批：One-Update | [`07_one_update/results.md`](../07_one_update/results.md)、`alignment_and_controls.md`、[`diagnosis.md`](../07_one_update/diagnosis.md)；表 `complementarity/results/07_one_update/`；圖 `complementarity/figures/07_one_update/` |
| 選做：π0.5 | [`08_second_policy/results.md`](../08_second_policy/results.md)、`inventory.md`、`data.md`；表 `complementarity/results/08_second_policy/`；圖 `complementarity/figures/08_second_policy/` |
| 獨立查核 | [`05_audit/`](../05_audit/) 中的 `p2_*.md` |
| 第一階段 | [`docs/experiments/README.md`](../README.md)；`02_rq2/`、`03_rq3/` |
| 本文件的表 | `complementarity/results/09_phase2_summary/`：`official_table.csv`、`headline.md`、`tables.md`、三個 `fig_p2_*_values.csv`、`run_info.json`（腳本與每個來源檔的 sha256） |
| 本文件的圖 | `complementarity/figures/09_phase2_summary/`：`fig_p2_pairing`、`fig_p2_policies`、`fig_p2_update`（PDF、PNG） |
| 腳本 | `complementarity/scripts/p2_summary.py` |

重建：腳本只讀 `complementarity/results/` 中已追蹤的檔案，需要 pandas 與 matplotlib，不需要 GPU。在 repository 根目錄：

```bash
source complementarity/env.sh            # defines COMP_PY and COMP_WORK on the lab servers
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/p2_summary.py \
    --out $COMP_WORK/out/09_phase2_summary   # figures go to <out>/figures unless --fig-out is given
bash complementarity/tools/fetch_results.sh 09_phase2_summary   # on the local machine
```

腳本在下列情況會停止並報錯：任一 selector 不是恰好選到一列；within + cross 的配對數不等於 same-task；任一差值與來源檔自己的差值列不同（不從進位後的水準相減）；同一個數字在兩個來源檔不一致（例如 ΔVision 在 `03_rq3_vision` 與 `06_pairing`、ΔUpdate 在 `decision.json` 與 `one_update_paired_ci.csv`）；任一圖檔超過 500 KB。

## 附錄：完整表

由腳本產生的 [`tables.md`](../../../complementarity/results/09_phase2_summary/tables.md)，原樣複製。`value [95%]` 欄在 AUROC 列是 0–1 尺度，其他列是 `unit` 欄的單位；計數列括號中是範圍。`scoring` 欄的簡寫：running max = 第 0 到 c − 1 次呼叫的最大值；current (call c−1) = 第 c − 1 次呼叫的當下分數；LR, call 0 = 只用第 0 次呼叫的 L2 Logistic Regression；fixed function = 第 0 到 c − 1 次呼叫的 A 或 P 的固定函數；LR probability = Logistic Regression 對第 0 到 c − 1 次呼叫摘要的單一機率；running max (U) = U 在第 0 到 c − 2 次呼叫的 stale 分數與該支第 c − 1 次分數的最大值；— = 不適用。

#### A vision by pairing

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A-13-wi-M4` | SmolVLA | M4 = A + P | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | 0.588 [0.549, 0.626] | 58.8 [54.9, 62.6] |  | E-fixed |  |
| `A-13-wi-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | 0.589 [0.549, 0.627] | 58.9 [54.9, 62.7] |  | E-fixed |  |
| `A-13-wi-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | 0.571 [0.532, 0.610] | 57.1 [53.2, 61.0] |  | E-fixed |  |
| `A-13-wi-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | +0.001 [−0.032, +0.033] | +0.1 [−3.2, +3.3] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `A-13-wi-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | −0.019 [−0.058, +0.019] | −1.9 [−5.8, +1.9] |  | E-fixed | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `A-13-wi-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | −0.017 [−0.054, +0.021] | −1.7 [−5.4, +2.1] |  | E-fixed | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `A-13-cr-M4` | SmolVLA | M4 = A + P | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | 0.677 [0.634, 0.717] | 67.7 [63.4, 71.7] |  | E-fixed |  |
| `A-13-cr-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | 0.608 [0.556, 0.658] | 60.8 [55.6, 65.8] |  | E-fixed |  |
| `A-13-cr-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | 0.623 [0.574, 0.672] | 62.3 [57.4, 67.2] |  | E-fixed |  |
| `A-13-cr-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | −0.070 [−0.123, −0.016] | −7.0 [−12.3, −1.6] |  | E-fixed | lower (95% upper bound < 0) |
| `A-13-cr-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | +0.016 [−0.011, +0.043] | +1.6 [−1.1, +4.3] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `A-13-cr-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 13 (130) | running max | cross-scene | 26,062 / 480 | −0.054 [−0.104, −0.003] | −5.4 [−10.4, −0.3] |  | E-fixed | lower (95% upper bound < 0) |
| `A-13-st-M4` | SmolVLA | M4 = A + P | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | 0.673 [0.632, 0.712] | 67.3 [63.2, 71.2] |  | E-fixed |  |
| `A-13-st-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | 0.607 [0.558, 0.654] | 60.7 [55.8, 65.4] |  | E-fixed |  |
| `A-13-st-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | 0.621 [0.574, 0.668] | 62.1 [57.4, 66.8] |  | E-fixed |  |
| `A-13-st-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | −0.067 [−0.119, −0.015] | −6.7 [−11.9, −1.5] |  | E-fixed | lower (95% upper bound < 0) |
| `A-13-st-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | +0.014 [−0.011, +0.041] | +1.4 [−1.1, +4.1] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `A-13-st-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 13 (130) | running max | same-task | 27,252 / 480 | −0.052 [−0.101, −0.004] | −5.2 [−10.1, −0.4] |  | E-fixed | lower (95% upper bound < 0) |
| `A-13-D` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene | LSTM | 13 (130) | running max | cross-scene minus within-scene | 27,252 / 480 | −0.071 [−0.133, −0.010] | −7.1 [−13.3, −1.0] |  | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); lower (95% upper bound < 0) |
| `A-13-Dr` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene (restricted cross) | LSTM | 13 (130) | running max | cross-scene minus within-scene | 7,828 / 188 | −0.066 [−0.140, +0.010] | −6.6 [−14.0, +1.0] |  | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); interval contains 0 |
| `A-LR-13-wi-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 13 (130) | LR probability | within-scene | 1,190 / 188 | +0.013 [−0.005, +0.032] | +1.3 [−0.5, +3.2] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-wi-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 13 (130) | LR probability | within-scene | 1,190 / 188 | +0.008 [−0.019, +0.037] | +0.8 [−1.9, +3.7] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-wi-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 13 (130) | LR probability | within-scene | 1,190 / 188 | +0.022 [−0.007, +0.050] | +2.2 [−0.7, +5.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-cr-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 13 (130) | LR probability | cross-scene | 26,062 / 480 | −0.012 [−0.047, +0.023] | −1.2 [−4.7, +2.3] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-cr-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 13 (130) | LR probability | cross-scene | 26,062 / 480 | +0.007 [−0.016, +0.030] | +0.7 [−1.6, +3.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-cr-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 13 (130) | LR probability | cross-scene | 26,062 / 480 | −0.005 [−0.040, +0.030] | −0.5 [−4.0, +3.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-st-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 13 (130) | LR probability | same-task | 27,252 / 480 | −0.011 [−0.044, +0.023] | −1.1 [−4.4, +2.3] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-st-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 13 (130) | LR probability | same-task | 27,252 / 480 | +0.007 [−0.015, +0.030] | +0.7 [−1.5, +3.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-st-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 13 (130) | LR probability | same-task | 27,252 / 480 | −0.004 [−0.037, +0.030] | −0.4 [−3.7, +3.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-D` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene | logistic regression | 13 (130) | LR probability | cross-scene minus within-scene | 27,252 / 480 | −0.025 [−0.064, +0.014] | −2.5 [−6.4, +1.4] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-13-Dr` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene (restricted cross) | logistic regression | 13 (130) | LR probability | cross-scene minus within-scene | 7,828 / 188 | −0.032 [−0.089, +0.021] | −3.2 [−8.9, +2.1] |  | E-fixed | direction check only; interval contains 0 |
| `A-25-wi-M4` | SmolVLA | M4 = A + P | LSTM | 25 (250) | running max | within-scene | 815 / 151 | 0.696 [0.649, 0.740] | 69.6 [64.9, 74.0] |  | E-fixed |  |
| `A-25-wi-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | running max | within-scene | 815 / 151 | 0.631 [0.588, 0.676] | 63.1 [58.8, 67.6] |  | E-fixed |  |
| `A-25-wi-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | running max | within-scene | 815 / 151 | 0.664 [0.616, 0.710] | 66.4 [61.6, 71.0] |  | E-fixed |  |
| `A-25-wi-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 25 (250) | running max | within-scene | 815 / 151 | −0.064 [−0.106, −0.021] | −6.4 [−10.6, −2.1] |  | E-fixed | lower (95% upper bound < 0) |
| `A-25-wi-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 25 (250) | running max | within-scene | 815 / 151 | +0.033 [−0.011, +0.075] | +3.3 [−1.1, +7.5] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `A-25-wi-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 25 (250) | running max | within-scene | 815 / 151 | −0.031 [−0.077, +0.013] | −3.1 [−7.7, +1.3] |  | E-fixed | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `A-25-cr-M4` | SmolVLA | M4 = A + P | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | 0.819 [0.777, 0.856] | 81.9 [77.7, 85.6] |  | E-fixed |  |
| `A-25-cr-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | 0.712 [0.659, 0.762] | 71.2 [65.9, 76.2] |  | E-fixed |  |
| `A-25-cr-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | 0.765 [0.720, 0.810] | 76.5 [72.0, 81.0] |  | E-fixed |  |
| `A-25-cr-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | −0.108 [−0.163, −0.052] | −10.8 [−16.3, −5.2] |  | E-fixed | lower (95% upper bound < 0) |
| `A-25-cr-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | +0.053 [+0.018, +0.094] | +5.3 [+1.8, +9.4] |  | E-fixed | improves (95% lower bound > 0) |
| `A-25-cr-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 25 (250) | running max | cross-scene | 15,713 / 376 | −0.055 [−0.099, −0.014] | −5.5 [−9.9, −1.4] |  | E-fixed | lower (95% upper bound < 0) |
| `A-25-st-M4` | SmolVLA | M4 = A + P | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | 0.813 [0.773, 0.849] | 81.3 [77.3, 84.9] |  | E-fixed |  |
| `A-25-st-M6` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | 0.708 [0.657, 0.757] | 70.8 [65.7, 75.7] |  | E-fixed |  |
| `A-25-st-M7` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | 0.760 [0.716, 0.802] | 76.0 [71.6, 80.2] |  | E-fixed |  |
| `A-25-st-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | −0.106 [−0.158, −0.052] | −10.6 [−15.8, −5.2] |  | E-fixed | lower (95% upper bound < 0) |
| `A-25-st-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | +0.052 [+0.018, +0.091] | +5.2 [+1.8, +9.1] |  | E-fixed | improves (95% lower bound > 0) |
| `A-25-st-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 25 (250) | running max | same-task | 16,528 / 376 | −0.053 [−0.096, −0.015] | −5.3 [−9.6, −1.5] |  | E-fixed | lower (95% upper bound < 0) |
| `A-25-D` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene | LSTM | 25 (250) | running max | cross-scene minus within-scene | 16,528 / 376 | −0.044 [−0.111, +0.021] | −4.4 [−11.1, +2.1] |  | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `A-25-Dr` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene (restricted cross) | LSTM | 25 (250) | running max | cross-scene minus within-scene | 4,316 / 151 | −0.021 [−0.104, +0.068] | −2.1 [−10.4, +6.8] |  | E-fixed | D not clearly positive (A8: 95% lower bound not above 0); interval contains 0 |
| `A-LR-25-wi-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 25 (250) | LR probability | within-scene | 815 / 151 | +0.007 [−0.008, +0.023] | +0.7 [−0.8, +2.3] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-wi-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 25 (250) | LR probability | within-scene | 815 / 151 | −0.004 [−0.030, +0.024] | −0.4 [−3.0, +2.4] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-wi-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 25 (250) | LR probability | within-scene | 815 / 151 | +0.004 [−0.028, +0.037] | +0.4 [−2.8, +3.7] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-cr-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 25 (250) | LR probability | cross-scene | 15,713 / 376 | −0.009 [−0.027, +0.009] | −0.9 [−2.7, +0.9] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-cr-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 25 (250) | LR probability | cross-scene | 15,713 / 376 | +0.008 [−0.017, +0.030] | +0.8 [−1.7, +3.0] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-cr-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 25 (250) | LR probability | cross-scene | 15,713 / 376 | −0.001 [−0.029, +0.025] | −0.1 [−2.9, +2.5] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-st-M6mM4` | SmolVLA | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 25 (250) | LR probability | same-task | 16,528 / 376 | −0.008 [−0.026, +0.009] | −0.8 [−2.6, +0.9] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-st-M7mM6` | SmolVLA | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 25 (250) | LR probability | same-task | 16,528 / 376 | +0.007 [−0.016, +0.029] | +0.7 [−1.6, +2.9] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-st-M7mM4` | SmolVLA | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 25 (250) | LR probability | same-task | 16,528 / 376 | −0.001 [−0.027, +0.024] | −0.1 [−2.7, +2.4] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-D` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene | logistic regression | 25 (250) | LR probability | cross-scene minus within-scene | 16,528 / 376 | −0.016 [−0.039, +0.007] | −1.6 [−3.9, +0.7] |  | E-fixed | direction check only; interval contains 0 |
| `A-LR-25-Dr` | SmolVLA | D = (M6 - M4)cross-scene - (M6 - M4)within-scene (restricted cross) | logistic regression | 25 (250) | LR probability | cross-scene minus within-scene | 4,316 / 151 | −0.018 [−0.052, +0.015] | −1.8 [−5.2, +1.5] |  | E-fixed | direction check only; interval contains 0 |

#### B initial-risk check

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B-log-1` | SmolVLA | (1) task only | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.528 [0.500, 0.558] |  | log loss (nats) | E-fixed |  |
| `B-log-2` | SmolVLA | (2) task + P0 (proprioception of call 0) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.532 [0.501, 0.566] |  | log loss (nats) | E-fixed |  |
| `B-log-3` | SmolVLA | (3) task + P0 + V0 (image features of call 0) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.566 [0.537, 0.599] |  | log loss (nats) | E-fixed |  |
| `B-log-2m1` | SmolVLA | model (2) minus model (1) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.004 [−0.004, +0.013] |  | log loss (nats) | E-fixed | cannot be distinguished (interval contains 0) |
| `B-log-3m2` | SmolVLA | model (3) minus model (2) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.034 [+0.017, +0.051] |  | log loss (nats) | E-fixed | worse: loss higher with V0 (interval wholly above 0) |
| `B-log-3m1` | SmolVLA | model (3) minus model (1) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.038 [+0.023, +0.054] |  | log loss (nats) | E-fixed | worse: loss higher (interval wholly above 0) |
| `B-Brier-1` | SmolVLA | (1) task only | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.177 [0.167, 0.189] |  | Brier score | E-fixed |  |
| `B-Brier-2` | SmolVLA | (2) task + P0 (proprioception of call 0) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.178 [0.167, 0.191] |  | Brier score | E-fixed |  |
| `B-Brier-3` | SmolVLA | (3) task + P0 + V0 (image features of call 0) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | 0.193 [0.182, 0.205] |  | Brier score | E-fixed |  |
| `B-Brier-2m1` | SmolVLA | model (2) minus model (1) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.001 [−0.002, +0.004] |  | Brier score | E-fixed | cannot be distinguished (interval contains 0) |
| `B-Brier-3m2` | SmolVLA | model (3) minus model (2) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.015 [+0.008, +0.022] |  | Brier score | E-fixed | worse: loss higher with V0 (interval wholly above 0) |
| `B-Brier-3m1` | SmolVLA | model (3) minus model (1) | L2 logistic regression | call 0 only (0) | LR, call 0 | not applicable | — / 500 | +0.016 [+0.009, +0.022] |  | Brier score | E-fixed | worse: loss higher (interval wholly above 0) |

#### C mid-episode baseline

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `C-25-M4-valloss` | SmolVLA | M4 = A + P | LSTM | 25 (250) | — | not applicable |  | 0.472 |  | BCE (nats) | E-fixed |  |
| `C-25-M4-trainloss` | SmolVLA | M4 = A + P | LSTM | 25 (250) | — | not applicable |  | 0.422 |  | BCE (nats) | E-fixed |  |
| `C-25-M4-bestepoch` | SmolVLA | M4 = A + P | LSTM | 25 (250) | — | not applicable |  | 7 (3–30) |  | epoch | E-fixed |  |
| `C-25-M4-le2` | SmolVLA | M4 = A + P | LSTM | 25 (250) | — | not applicable |  | 0 |  | count of 15 | E-fixed |  |
| `C-25-M6-valloss` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | — | not applicable |  | 0.524 |  | BCE (nats) | E-fixed |  |
| `C-25-M6-trainloss` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | — | not applicable |  | 0.474 |  | BCE (nats) | E-fixed |  |
| `C-25-M6-bestepoch` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | — | not applicable |  | 1 (0–3) |  | epoch | E-fixed |  |
| `C-25-M6-le2` | SmolVLA | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 25 (250) | — | not applicable |  | 14 |  | count of 15 | E-fixed |  |
| `C-25-M7-valloss` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | — | not applicable |  | 0.489 |  | BCE (nats) | E-fixed |  |
| `C-25-M7-trainloss` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | — | not applicable |  | 0.442 |  | BCE (nats) | E-fixed |  |
| `C-25-M7-bestepoch` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | — | not applicable |  | 1 (0–4) |  | epoch | E-fixed |  |
| `C-25-M7-le2` | SmolVLA | M7 = A + P + V0 + Vt | LSTM | 25 (250) | — | not applicable |  | 11 |  | count of 15 | E-fixed |  |

#### D one update

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `D-main` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.003 [−0.013, +0.020] | +0.3 [−1.3, +2.0] |  | E-fixed | not judged (a B7 check failed) [B7: failed] |
| `D-B7-i` | SmolVLA | B7 (i) time order: all inputs known at the scoring time | LSTM | 25 (250) | current (call c−1) | not applicable |  |  |  |  | E-fixed | pass |
| `D-B7-ii` | SmolVLA | B7 (ii) equivalence: abs(fresh - stale) with V0 in both slots, dropout off | LSTM | 13, 25 (130, 250) | current (call c−1) | not applicable |  | 0 |  | probability | E-fixed | pass |
| `D-B7-iii-diff` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; trained on labels shuffled within task (seeds 0-2) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.003 [−0.029, +0.040] | +0.3 [−2.9, +4.0] |  | E-fixed | B7 (iii) fail; rule part: interval contains 0 -> met |
| `D-B7-iii-uF` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); trained on labels shuffled within task (seeds 0-2) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.596 [0.555, 0.640] | 59.6 [55.5, 64.0] |  | E-fixed | B7 (iii) fail; rule part: lower end not above 0.5 -> not met |
| `D-B7-iii-uR` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); trained on labels shuffled within task (seeds 0-2) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.593 [0.554, 0.634] | 59.3 [55.4, 63.4] |  | E-fixed | B7 (iii) fail; rule part: lower end not above 0.5 -> not met |
| `D-B7-iv` | SmolVLA | B7 (iv) scenes disjoint; test labels never reach the fitting code | LSTM | 13, 25 (130, 250) | — | not applicable |  |  |  |  | E-fixed | pass |
| `D-25-uF` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.726 [0.678, 0.772] | 72.6 [67.8, 77.2] |  | E-fixed |  |
| `D-25-uR` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.723 [0.673, 0.768] | 72.3 [67.3, 76.8] |  | E-fixed |  |
| `D-25-M4cur` | SmolVLA | M4 = A + P (stored phase-1 model), same scoring | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.744 [0.697, 0.792] | 74.4 [69.7, 79.2] |  | E-fixed |  |
| `D-25-uFmM4` | SmolVLA | uF minus same-scoring M4 (A + P) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | −0.018 [−0.051, +0.014] | −1.8 [−5.1, +1.4] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-uRmM4` | SmolVLA | uR minus same-scoring M4 (A + P) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | −0.022 [−0.055, +0.010] | −2.2 [−5.5, +1.0] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-main` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | +0.010 [−0.013, +0.035] | +1.0 [−1.3, +3.5] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-uFmM4` | SmolVLA | uF minus same-scoring M4 (A + P) | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | +0.009 [−0.023, +0.044] | +0.9 [−2.3, +4.4] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-uRmM4` | SmolVLA | uR minus same-scoring M4 (A + P) | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | −0.001 [−0.028, +0.026] | −0.1 [−2.8, +2.6] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-last` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; U-last (fresh branch trained only at call c-1) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.015 [−0.008, +0.040] | +1.5 [−0.8, +4.0] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-cr` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 25 (250) | current (call c−1) | cross-scene | 15,713 / 376 | +0.018 [+0.007, +0.031] | +1.8 [+0.7, +3.1] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-st` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 25 (250) | current (call c−1) | same-task | 16,528 / 376 | +0.017 [+0.007, +0.029] | +1.7 [+0.7, +2.9] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-rmax` | SmolVLA | rF - rR: running-max version of the two branches | LSTM | 25 (250) | running max (U) | within-scene | 815 / 151 | +0.008 [−0.001, +0.019] | +0.8 [−0.1, +1.9] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-LR-25` | SmolVLA | uF - uR, logistic-regression version (A, P summaries; V0; second image slot V0 or last image) | logistic regression | 25 (250) | LR probability | within-scene | 815 / 151 | +0.020 [−0.006, +0.047] | +2.0 [−0.6, +4.7] |  | E-fixed | direction check only; not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-last` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; U-last (fresh branch trained only at call c-1) | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | +0.009 [−0.019, +0.037] | +0.9 [−1.9, +3.7] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-cr` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 13 (130) | current (call c−1) | cross-scene | 26,062 / 480 | +0.009 [−0.003, +0.021] | +0.9 [−0.3, +2.1] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-st` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U | LSTM | 13 (130) | current (call c−1) | same-task | 27,252 / 480 | +0.009 [−0.002, +0.021] | +0.9 [−0.2, +2.1] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-rmax` | SmolVLA | rF - rR: running-max version of the two branches | LSTM | 13 (130) | running max (U) | within-scene | 1,190 / 188 | +0.003 [−0.007, +0.013] | +0.3 [−0.7, +1.3] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-LR-13` | SmolVLA | uF - uR, logistic-regression version (A, P summaries; V0; second image slot V0 or last image) | logistic regression | 13 (130) | LR probability | within-scene | 1,190 / 188 | +0.021 [−0.004, +0.048] | +2.1 [−0.4, +4.8] |  | E-fixed | direction check only; not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-logloss` | SmolVLA | log loss improvement: stale uR minus fresh uF (positive = fresh better) | LSTM | 25 (250) | current (call c−1) | not applicable | — / 398 | +0.018 [+0.013, +0.022] |  | log loss (nats) | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-brier` | SmolVLA | Brier improvement: stale uR minus fresh uF (positive = fresh better) | LSTM | 25 (250) | current (call c−1) | not applicable | — / 398 | +0.006 [+0.005, +0.008] |  | Brier score | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-logloss` | SmolVLA | log loss improvement: stale uR minus fresh uF (positive = fresh better) | LSTM | 13 (130) | current (call c−1) | not applicable | — / 500 | +0.006 [+0.003, +0.010] |  | log loss (nats) | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-13-brier` | SmolVLA | Brier improvement: stale uR minus fresh uF (positive = fresh better) | LSTM | 13 (130) | current (call c−1) | not applicable | — / 500 | +0.003 [+0.001, +0.004] |  | Brier score | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5) |
| `D-25-donor` | SmolVLA | AUROC(uF with a donor frame from another repeat of the same scene) minus AUROC(uF) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | −0.012 [−0.031, +0.006] | −1.2 [−3.1, +0.6] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5); auxiliary |
| `D-13-donor` | SmolVLA | AUROC(uF with a donor frame from another repeat of the same scene) minus AUROC(uF) | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | −0.017 [−0.042, +0.007] | −1.7 [−4.2, +0.7] |  | E-fixed | not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5); auxiliary |
| `D-diag-wt02-uR-scene` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.593 [0.554, 0.634] | 59.3 [55.4, 63.4] |  | E-fixed |  |
| `D-diag-wt02-uR-seed` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.593 [0.539, 0.646] | 59.3 [53.9, 64.6] |  | NPS | seed interval contains 0.5: no |
| `D-diag-wt02-uF-scene` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.596 [0.555, 0.640] | 59.6 [55.5, 64.0] |  | E-fixed |  |
| `D-diag-wt02-uF-seed` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.596 [0.556, 0.636] | 59.6 [55.6, 63.6] |  | NPS | seed interval contains 0.5: no |
| `D-diag-wt02-uFmuR-scene` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.003 [−0.029, +0.040] | +0.3 [−2.9, +4.0] |  | E-fixed |  |
| `D-diag-wt02-uFmuR-seed` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: within-task permutation, seeds 0-2 (the B7 run) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.003 [−0.051, +0.058] | +0.3 [−5.1, +5.8] |  | NPS | seed interval contains 0: yes |
| `D-diag-wt-uR-scene` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.555 [0.526, 0.584] | 55.5 [52.6, 58.4] |  | NPS |  |
| `D-diag-wt-uR-seed` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.555 [0.526, 0.583] | 55.5 [52.6, 58.3] |  | NPS | seed interval contains 0.5: no |
| `D-diag-wt-uF-scene` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.554 [0.523, 0.585] | 55.4 [52.3, 58.5] |  | NPS |  |
| `D-diag-wt-uF-seed` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.554 [0.523, 0.585] | 55.4 [52.3, 58.5] |  | NPS | seed interval contains 0.5: no |
| `D-diag-wt-uFmuR-scene` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | −0.001 [−0.030, +0.029] | −0.1 [−3.0, +2.9] |  | NPS |  |
| `D-diag-wt-uFmuR-seed` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: within-task permutation, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | −0.001 [−0.020, +0.018] | −0.1 [−2.0, +1.8] |  | NPS | seed interval contains 0: yes |
| `D-diag-bern-uR-scene` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.567 [0.534, 0.602] | 56.7 [53.4, 60.2] |  | NPS |  |
| `D-diag-bern-uR-seed` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.567 [0.540, 0.593] | 56.7 [54.0, 59.3] |  | NPS | seed interval contains 0.5: no |
| `D-diag-bern-uF-scene` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.582 [0.549, 0.616] | 58.2 [54.9, 61.6] |  | NPS |  |
| `D-diag-bern-uF-seed` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.582 [0.564, 0.600] | 58.2 [56.4, 60.0] |  | NPS | seed interval contains 0.5: no |
| `D-diag-bern-uFmuR-scene` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.016 [−0.010, +0.043] | +1.6 [−1.0, +4.3] |  | NPS |  |
| `D-diag-bern-uFmuR-seed` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: truth-free Bernoulli(p_task), seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.016 [−0.005, +0.036] | +1.6 [−0.5, +3.6] |  | NPS | seed interval contains 0: yes |
| `D-diag-glob-uR-scene` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.525 [0.503, 0.548] | 52.5 [50.3, 54.8] |  | NPS |  |
| `D-diag-glob-uR-seed` | SmolVLA | U stale branch uR (A + P + V0; image slot = V0 at every call); training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.525 [0.482, 0.569] | 52.5 [48.2, 56.9] |  | NPS | seed interval contains 0.5: yes |
| `D-diag-glob-uF-scene` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.525 [0.503, 0.549] | 52.5 [50.3, 54.9] |  | NPS |  |
| `D-diag-glob-uF-seed` | SmolVLA | U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only); training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.525 [0.486, 0.565] | 52.5 [48.6, 56.5] |  | NPS | seed interval contains 0.5: yes |
| `D-diag-glob-uFmuR-scene` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.000 [−0.023, +0.024] | +0.0 [−2.3, +2.4] |  | NPS |  |
| `D-diag-glob-uFmuR-seed` | SmolVLA | uF - uR (Delta-Update): fresh minus stale branch of U; training labels: permutation across all tasks, seeds 3-12 | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | +0.000 [−0.032, +0.032] | +0.0 [−3.2, +3.2] |  | NPS | seed interval contains 0: yes |
| `D-diag-P1` | SmolVLA | P1 (truth-free labels reproduce the excess, same top task) | LSTM | 25 (250) | current (call c−1) | within-scene |  |  |  |  | NPS | did not hold |
| `D-diag-P2` | SmolVLA | P2 (permutation across tasks removes the excess) | LSTM | 25 (250) | current (call c−1) | within-scene |  |  |  |  | NPS | did not hold |
| `D-diag-P3` | SmolVLA | P3 (uF - uR contains 0 under both controls) | LSTM | 25 (250) | current (call c−1) | within-scene |  |  |  |  | NPS | held |
| `D-diag-leak` | SmolVLA | leak pattern (full or partial) of the fixed rule | LSTM | 25 (250) | current (call c−1) | within-scene |  |  |  |  | NPS | leak not suspected |
| `D-diag-H` | SmolVLA | hypothesis H: the excess comes from between-task failure-rate differences kept in within-task shuffled labels | LSTM | 25 (250) | current (call c−1) | within-scene |  |  |  |  | NPS | not established (P1 neither held nor showed the leak pattern) |
| `D-cost-M4-cache` | SmolVLA | M4: monitor time per episode up to c = 25 (features from cache) | LSTM | 25 (250) | — | not applicable |  | 5.6 ms |  | ms | E-fixed |  |
| `D-cost-M4-live` | SmolVLA | M4: monitor time per episode up to c = 25 (encoding live) | LSTM | 25 (250) | — | not applicable |  | 5.6 ms |  | ms | E-fixed |  |
| `D-cost-M4-nenc` | SmolVLA | M4: image encodings per episode up to c = 25 | LSTM | 25 (250) | — | not applicable |  | 0 |  | count | E-fixed |  |
| `D-cost-M6-cache` | SmolVLA | M6: monitor time per episode up to c = 25 (features from cache) | LSTM | 25 (250) | — | not applicable |  | 7.8 ms |  | ms | E-fixed |  |
| `D-cost-M6-live` | SmolVLA | M6: monitor time per episode up to c = 25 (encoding live) | LSTM | 25 (250) | — | not applicable |  | 16.7 ms |  | ms | E-fixed |  |
| `D-cost-M6-nenc` | SmolVLA | M6: image encodings per episode up to c = 25 | LSTM | 25 (250) | — | not applicable |  | 1 |  | count | E-fixed |  |
| `D-cost-U-cache` | SmolVLA | U: monitor time per episode up to c = 25 (features from cache) | LSTM | 25 (250) | — | not applicable |  | 8.1 ms |  | ms | E-fixed |  |
| `D-cost-U-live` | SmolVLA | U: monitor time per episode up to c = 25 (encoding live) | LSTM | 25 (250) | — | not applicable |  | 26.0 ms |  | ms | E-fixed |  |
| `D-cost-U-nenc` | SmolVLA | U: image encodings per episode up to c = 25 | LSTM | 25 (250) | — | not applicable |  | 2 |  | count | E-fixed |  |
| `D-cost-M7-cache` | SmolVLA | M7: monitor time per episode up to c = 25 (features from cache) | LSTM | 25 (250) | — | not applicable |  | 7.8 ms |  | ms | E-fixed |  |
| `D-cost-M7-live` | SmolVLA | M7: monitor time per episode up to c = 25 (encoding live) | LSTM | 25 (250) | — | not applicable |  | 241.6 ms |  | ms | E-fixed |  |
| `D-cost-M7-nenc` | SmolVLA | M7: image encodings per episode up to c = 25 | LSTM | 25 (250) | — | not applicable |  | 25 |  | count | E-fixed |  |

#### E label-free motion scores

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `E-13-path` | SmolVLA | (i) minus end-effector path length, calls 0..c-1 | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | 0.559 [0.510, 0.606] | 55.9 [51.0, 60.6] |  | NPS |  |
| `E-13-last5` | SmolVLA | (ii) minus end-effector motion, last five call intervals before the cutoff | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | 0.557 [0.508, 0.604] | 55.7 [50.8, 60.4] |  | NPS |  |
| `E-13-chunkvar-raw` | SmolVLA | (iii) minus action-chunk variability over the first c calls (raw env space) | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | 0.595 [0.545, 0.642] | 59.5 [54.5, 64.2] |  | NPS |  |
| `E-13-chunkvar-std` | SmolVLA | (iii) minus action-chunk variability over the first c calls (standardised) | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | 0.618 [0.569, 0.664] | 61.8 [56.9, 66.4] |  | NPS |  |
| `E-13-stac` | SmolVLA | reference: STAC-Single (running max) | none (no training) | 13 (130) | running max | within-scene | 1,190 / 188 | 0.607 [0.561, 0.650] | 60.7 [56.1, 65.0] |  | NPS |  |
| `E-13-m4-rmax` | SmolVLA | reference: M4 LSTM, running max (phase 1, seeds 0-2) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | 0.588 [0.549, 0.626] | 58.8 [54.9, 62.6] |  | NPS |  |
| `E-13-m4-current` | SmolVLA | reference: M4 LSTM, current score at call c-1 (seeds 0-2) | LSTM | 13 (130) | current (call c−1) | within-scene | 1,190 / 188 | 0.593 [0.549, 0.632] | 59.3 [54.9, 63.2] |  | NPS |  |
| `E-13-path-minus-stac` | SmolVLA | (i - STAC) (minus path length) - STAC-Single | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | −0.048 [−0.100, +0.003] | −4.8 [−10.0, +0.3] |  | NPS |  |
| `E-13-last5-minus-stac` | SmolVLA | (ii - STAC) (minus last-five motion) - STAC-Single | none (no training) | 13 (130) | fixed function | within-scene | 1,190 / 188 | −0.050 [−0.103, +0.004] | −5.0 [−10.3, +0.4] |  | NPS |  |
| `E-25-path` | SmolVLA | (i) minus end-effector path length, calls 0..c-1 | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | 0.713 [0.660, 0.765] | 71.3 [66.0, 76.5] |  | NPS |  |
| `E-25-last5` | SmolVLA | (ii) minus end-effector motion, last five call intervals before the cutoff | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | 0.734 [0.683, 0.784] | 73.4 [68.3, 78.4] |  | NPS |  |
| `E-25-chunkvar-raw` | SmolVLA | (iii) minus action-chunk variability over the first c calls (raw env space) | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | 0.703 [0.648, 0.754] | 70.3 [64.8, 75.4] |  | NPS |  |
| `E-25-chunkvar-std` | SmolVLA | (iii) minus action-chunk variability over the first c calls (standardised) | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | 0.725 [0.672, 0.774] | 72.5 [67.2, 77.4] |  | NPS |  |
| `E-25-stac` | SmolVLA | reference: STAC-Single (running max) | none (no training) | 25 (250) | running max | within-scene | 815 / 151 | 0.755 [0.708, 0.800] | 75.5 [70.8, 80.0] |  | NPS |  |
| `E-25-m4-rmax` | SmolVLA | reference: M4 LSTM, running max (phase 1, seeds 0-2) | LSTM | 25 (250) | running max | within-scene | 815 / 151 | 0.696 [0.649, 0.740] | 69.6 [64.9, 74.0] |  | NPS |  |
| `E-25-m4-current` | SmolVLA | reference: M4 LSTM, current score at call c-1 (seeds 0-2) | LSTM | 25 (250) | current (call c−1) | within-scene | 815 / 151 | 0.744 [0.697, 0.792] | 74.4 [69.7, 79.2] |  | NPS |  |
| `E-25-path-minus-stac` | SmolVLA | (i - STAC) (minus path length) - STAC-Single | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | −0.042 [−0.086, +0.000] | −4.2 [−8.6, +0.0] |  | NPS |  |
| `E-25-last5-minus-stac` | SmolVLA | (ii - STAC) (minus last-five motion) - STAC-Single | none (no training) | 25 (250) | fixed function | within-scene | 815 / 151 | −0.021 [−0.072, +0.030] | −2.1 [−7.2, +3.0] |  | NPS |  |

#### F second policy pi0.5

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `F-26-M4` | π0.5 | M4 = A + P | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.479 [0.412, 0.542] | 47.9 [41.2, 54.2] |  | E-fixed |  |
| `F-26-M6` | π0.5 | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.555 [0.500, 0.611] | 55.5 [50.0, 61.1] |  | E-fixed |  |
| `F-26-M7` | π0.5 | M7 = A + P + V0 + Vt | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.515 [0.462, 0.572] | 51.5 [46.2, 57.2] |  | E-fixed |  |
| `F-50-M4` | π0.5 | M4 = A + P | LSTM | 50 (250) | running max | within-scene | 127 / 69 | 0.693 [0.623, 0.757] | 69.3 [62.3, 75.7] |  | E-fixed |  |
| `F-50-M6` | π0.5 | M6 = A + P + V0 (second image slot repeats V0) | LSTM | 50 (250) | running max | within-scene | 127 / 69 | 0.505 [0.442, 0.568] | 50.5 [44.2, 56.8] |  | E-fixed |  |
| `F-50-M7` | π0.5 | M7 = A + P + V0 + Vt | LSTM | 50 (250) | running max | within-scene | 127 / 69 | 0.583 [0.500, 0.664] | 58.3 [50.0, 66.4] |  | E-fixed |  |
| `F-26-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.076 [−0.003, +0.155] | +7.6 [−0.3, +15.5] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-26-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | −0.040 [−0.100, +0.020] | −4.0 [−10.0, +2.0] |  | E-fixed | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `F-26-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.036 [−0.048, +0.120] | +3.6 [−4.8, +12.0] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-50-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 50 (250) | running max | within-scene | 127 / 69 | −0.188 [−0.268, −0.105] | −18.8 [−26.8, −10.5] |  | E-fixed | lower (95% upper bound < 0) |
| `F-50-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 50 (250) | running max | within-scene | 127 / 69 | +0.077 [−0.014, +0.169] | +7.7 [−1.4, +16.9] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-50-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 50 (250) | running max | within-scene | 127 / 69 | −0.110 [−0.192, −0.023] | −11.0 [−19.2, −2.3] |  | E-fixed | lower (95% upper bound < 0) |
| `F-25-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 25 (125) | running max | within-scene | 158 / 79 | +0.049 [−0.043, +0.138] | +4.9 [−4.3, +13.8] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-25-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 25 (125) | running max | within-scene | 158 / 79 | −0.009 [−0.081, +0.059] | −0.9 [−8.1, +5.9] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-25-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 25 (125) | running max | within-scene | 158 / 79 | +0.039 [−0.052, +0.124] | +3.9 [−5.2, +12.4] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-49-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 49 (245) | running max | within-scene | 129 / 70 | −0.147 [−0.240, −0.053] | −14.7 [−24.0, −5.3] |  | E-fixed | lower (95% upper bound < 0) |
| `F-49-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 49 (245) | running max | within-scene | 129 / 70 | −0.030 [−0.108, +0.052] | −3.0 [−10.8, +5.2] |  | E-fixed | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-49-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 49 (245) | running max | within-scene | 129 / 70 | −0.177 [−0.259, −0.092] | −17.7 [−25.9, −9.2] |  | E-fixed | lower (95% upper bound < 0) |
| `F-LR-26-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 26 (130) | LR probability | within-scene | 158 / 79 | +0.038 [−0.006, +0.080] | +3.8 [−0.6, +8.0] |  | E-fixed | direction check only; cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-LR-26-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 26 (130) | LR probability | within-scene | 158 / 79 | −0.076 [−0.145, −0.007] | −7.6 [−14.5, −0.7] |  | E-fixed | direction check only; lower (95% upper bound < 0) |
| `F-LR-26-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 26 (130) | LR probability | within-scene | 158 / 79 | −0.038 [−0.117, +0.037] | −3.8 [−11.7, +3.7] |  | E-fixed | direction check only; cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-LR-50-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | logistic regression | 50 (250) | LR probability | within-scene | 127 / 69 | −0.016 [−0.048, +0.016] | −1.6 [−4.8, +1.6] |  | E-fixed | direction check only; cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more |
| `F-LR-50-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | logistic regression | 50 (250) | LR probability | within-scene | 127 / 69 | +0.039 [−0.032, +0.109] | +3.9 [−3.2, +10.9] |  | E-fixed | direction check only; cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-LR-50-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | logistic regression | 50 (250) | LR probability | within-scene | 127 / 69 | +0.024 [−0.051, +0.097] | +2.4 [−5.1, +9.7] |  | E-fixed | direction check only; cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded |
| `F-sbs-26-M6mM4` | SmolVLA and π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | SmolVLA 13 / pi0.5 26 (130) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-26-M7mM6` | SmolVLA and π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | SmolVLA 13 / pi0.5 26 (130) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-26-M7mM4` | SmolVLA and π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | SmolVLA 13 / pi0.5 26 (130) | running max | within-scene |  |  |  |  | E-fixed | same direction: no; intervals overlap: yes; replicates (change-log entry 2): no |
| `F-sbs-50-M6mM4` | SmolVLA and π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | SmolVLA 25 / pi0.5 50 (250) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-50-M7mM6` | SmolVLA and π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | SmolVLA 25 / pi0.5 50 (250) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-50-M7mM4` | SmolVLA and π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | SmolVLA 25 / pi0.5 50 (250) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-25-M6mM4` | SmolVLA and π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | SmolVLA 13 / pi0.5 25 (125) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-25-M7mM6` | SmolVLA and π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | SmolVLA 13 / pi0.5 25 (125) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-25-M7mM4` | SmolVLA and π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | SmolVLA 13 / pi0.5 25 (125) | running max | within-scene |  |  |  |  | E-fixed | same direction: no; intervals overlap: yes; replicates (change-log entry 2): no |
| `F-sbs-49-M6mM4` | SmolVLA and π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | SmolVLA 25 / pi0.5 49 (245) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: yes; replicates (change-log entry 2): yes |
| `F-sbs-49-M7mM6` | SmolVLA and π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | SmolVLA 25 / pi0.5 49 (245) | running max | within-scene |  |  |  |  | E-fixed | same direction: no; intervals overlap: yes; replicates (change-log entry 2): no |
| `F-sbs-49-M7mM4` | SmolVLA and π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | SmolVLA 25 / pi0.5 49 (245) | running max | within-scene |  |  |  |  | E-fixed | same direction: yes; intervals overlap: no; replicates (change-log entry 2): no |
| `F-ctl-wt-M4` | π0.5 | M4 = A + P; training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.458 [0.396, 0.519] | 45.8 [39.6, 51.9] |  | E-fixed | level condition (lower end not above 0.5): met |
| `F-ctl-wt-M6` | π0.5 | M6 = A + P + V0 (second image slot repeats V0); training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.526 [0.472, 0.580] | 52.6 [47.2, 58.0] |  | E-fixed | level condition (lower end not above 0.5): met |
| `F-ctl-wt-M7` | π0.5 | M7 = A + P + V0 + Vt; training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.533 [0.484, 0.581] | 53.3 [48.4, 58.1] |  | E-fixed | level condition (lower end not above 0.5): met |
| `F-ctl-wt-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0); training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.006 [−0.049, +0.062] | +0.6 [−4.9, +6.2] |  | E-fixed | interval contains 0: the real-label difference is readable (change-log entry 4, point 1): yes; change-log entry 2 difference condition: met |
| `F-ctl-wt-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P); training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.069 [−0.002, +0.142] | +6.9 [−0.2, +14.2] |  | E-fixed | interval contains 0: the real-label difference is readable (change-log entry 4, point 1): yes |
| `F-ctl-wt-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P); training labels: within-task permutation | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.075 [−0.001, +0.148] | +7.5 [−0.1, +14.8] |  | E-fixed | interval contains 0: the real-label difference is readable (change-log entry 4, point 1): yes |
| `F-ctl-bern-M4` | π0.5 | M4 = A + P; training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.513 [0.449, 0.571] | 51.3 [44.9, 57.1] |  | E-fixed |  |
| `F-ctl-bern-M6` | π0.5 | M6 = A + P + V0 (second image slot repeats V0); training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.461 [0.419, 0.507] | 46.1 [41.9, 50.7] |  | E-fixed |  |
| `F-ctl-bern-M7` | π0.5 | M7 = A + P + V0 + Vt; training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.519 [0.472, 0.567] | 51.9 [47.2, 56.7] |  | E-fixed |  |
| `F-ctl-bern-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0); training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.058 [−0.001, +0.119] | +5.8 [−0.1, +11.9] |  | E-fixed |  |
| `F-ctl-bern-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P); training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | −0.052 [−0.121, +0.016] | −5.2 [−12.1, +1.6] |  | E-fixed |  |
| `F-ctl-bern-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P); training labels: truth-free Bernoulli(p_task) | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.006 [−0.056, +0.074] | +0.6 [−5.6, +7.4] |  | E-fixed |  |
| `F-ctl-glob-M4` | π0.5 | M4 = A + P; training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.477 [0.419, 0.534] | 47.7 [41.9, 53.4] |  | E-fixed |  |
| `F-ctl-glob-M6` | π0.5 | M6 = A + P + V0 (second image slot repeats V0); training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.500 [0.452, 0.550] | 50.0 [45.2, 55.0] |  | E-fixed |  |
| `F-ctl-glob-M7` | π0.5 | M7 = A + P + V0 + Vt; training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | 0.477 [0.420, 0.533] | 47.7 [42.0, 53.3] |  | E-fixed |  |
| `F-ctl-glob-M7mM6` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0); training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | −0.023 [−0.075, +0.027] | −2.3 [−7.5, +2.7] |  | E-fixed |  |
| `F-ctl-glob-M6mM4` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P); training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.023 [−0.043, +0.088] | +2.3 [−4.3, +8.8] |  | E-fixed |  |
| `F-ctl-glob-M7mM4` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P); training labels: permutation across all tasks | LSTM | 26 (130) | running max | within-scene | 158 / 79 | +0.000 [−0.068, +0.065] | +0.0 [−6.8, +6.5] |  | E-fixed |  |
| `F-loto-26-M6mM4-lo` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 4 |  | count | E-fixed |  |
| `F-loto-26-M6mM4-hi` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-26-M6mM4-range` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 0.076 [0.030, 0.095] | 7.6 [3.0, 9.5] |  | E-fixed |  |
| `F-loto-26-M7mM6-lo` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 26 (130) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-26-M7mM6-hi` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 26 (130) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-26-M7mM6-range` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 26 (130) | running max | within-scene |  | −0.040 [−0.054, 0.003] | −4.0 [−5.4, 0.3] |  | E-fixed |  |
| `F-loto-26-M7mM4-lo` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-26-M7mM4-hi` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-26-M7mM4-range` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 26 (130) | running max | within-scene |  | 0.036 [−0.011, 0.098] | 3.6 [−1.1, 9.8] |  | E-fixed |  |
| `F-loto-50-M6mM4-lo` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-50-M6mM4-hi` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | 9 |  | count | E-fixed |  |
| `F-loto-50-M6mM4-range` | π0.5 | M6 - M4 (initial image): (A + P + V0) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | −0.188 [−0.209, −0.147] | −18.8 [−20.9, −14.7] |  | E-fixed |  |
| `F-loto-50-M7mM6-lo` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 50 (250) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-50-M7mM6-hi` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 50 (250) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-50-M7mM6-range` | π0.5 | M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 50 (250) | running max | within-scene |  | 0.077 [0.064, 0.090] | 7.7 [6.4, 9.0] |  | E-fixed |  |
| `F-loto-50-M7mM4-lo` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | 0 |  | count | E-fixed |  |
| `F-loto-50-M7mM4-hi` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | 8 |  | count | E-fixed |  |
| `F-loto-50-M7mM4-range` | π0.5 | M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P) | LSTM | 50 (250) | running max | within-scene |  | −0.110 [−0.126, −0.077] | −11.0 [−12.6, −7.7] |  | E-fixed |  |
| `F-share-26` | π0.5 | pairs of the largest task / all pairs | not applicable | 26 (130) | — | within-scene |  | 0.342 |  | fraction | NPS |  |
| `F-share-50` | π0.5 | pairs of the largest task / all pairs | not applicable | 50 (250) | — | within-scene |  | 0.425 |  | fraction | NPS |  |

#### G phase-1 references

| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | points | unit | status | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `G-dfusion` | SmolVLA | Delta-Fusion: percentile fusion (STAC-Single + SAFE-LSTM) minus STAC-Single | fusion of two detectors | 13 (130) | running max | within-scene | 1,190 / 188 | −0.006 [−0.026, +0.012] | −0.6 [−2.6, +1.2] |  | P-pri | gain is limited (< delta): checks passed and upper end < delta |
| `G-dvision` | SmolVLA | Delta-Vision: M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | −0.019 [−0.058, +0.019] | −1.9 [−5.8, +1.9] |  | P-pri | limited gain (< delta); applies only to LSTM, c = 13 (pre-registration change-log entry 2); the stricter reading (a) would be 'not judged'; cite together with the shuffled-label M7 - M6 |
| `G-negctl` | SmolVLA | M7 - M6 after training on shuffled labels (negative control) | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | −0.018 [−0.053, +0.017] | −1.8 [−5.3, +1.7] |  | P-sec | negative-control difference condition met (interval contains 0) |
| `G-swap-13` | SmolVLA | Visual Swap on M7: Vt of calls 1..c-1 replaced by another repeat of the same scene; swapped minus original | LSTM | 13 (130) | running max | within-scene | 1,190 / 188 | −0.021 [−0.053, +0.012] | −2.1 [−5.3, +1.2] |  | P-sec | auxiliary; interval contains 0 |
| `G-swap-25` | SmolVLA | Visual Swap on M7: Vt of calls 1..c-1 replaced by another repeat of the same scene; swapped minus original | LSTM | 25 (250) | running max | within-scene | 815 / 151 | −0.118 [−0.163, −0.073] | −11.8 [−16.3, −7.3] |  | P-sec | auxiliary; interval wholly below 0 |
| `G-stac-13` | SmolVLA | STAC-Single (training-free action-chunk consistency) | none | 13 (130) | running max | within-scene | 1,190 / 188 | 0.607 [0.561, 0.650] | 60.7 [56.1, 65.0] |  | P-sec |  |
| `G-stac-25` | SmolVLA | STAC-Single (training-free action-chunk consistency) | none | 25 (250) | running max | within-scene | 815 / 151 | 0.755 [0.708, 0.800] | 75.5 [70.8, 80.0] |  | P-sec |  |
| `G-cost-M4` | SmolVLA | M4: encoder + monitor time per 25 calls (sum of parts) | LSTM | 25 (250) | — | not applicable |  | 4.0 ms |  | ms | P-sec |  |
| `G-cost-M6` | SmolVLA | M6: encoder + monitor time per 25 calls (sum of parts) | LSTM | 25 (250) | — | not applicable |  | 14.1 ms |  | ms | P-sec |  |
| `G-cost-M7` | SmolVLA | M7: encoder + monitor time per 25 calls (sum of parts) | LSTM | 25 (250) | — | not applicable |  | 233.7 ms |  | ms | P-sec |  |

