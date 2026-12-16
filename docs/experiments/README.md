# 實驗結果索引（第五部分：監控器互補性與持續影像；第一、二階段）

先讀這一頁。規則與判讀方式見 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)（含文末兩條更動紀錄），進度見 [`../progress/STATUS.md`](../progress/STATUS.md)。

本頁從開頭到〈與提案的偏離〉是**第一階段**（預先約定的 RQ2、RQ3 與各項檢查），下面的「一句話」與總結圖也只講第一階段。之後的〈第二階段（探索性）〉一節是看過第一階段結果之後才提出的追加分析，規則見 [`../plan/PREREGISTRATION_ADDENDUM.md`](../plan/PREREGISTRATION_ADDENDUM.md)；它不改變第一階段的任何數字或結論。

**單位**：本頁所有 AUROC 與差值都用 **0–1 尺度**（0.03 = 3 個百分點）。區間是 95% percentile bootstrap（2,000 次），在各任務內以場景為單位重抽（[init]）；學習式模型是三個 training seed 的平均。資料：SmolVLA 在 LIBERO-10，500 個場景 × 6 個 noise seed = 3,000 筆 episode。指標是同場景配對（同一場景的一次失敗與一次成功）的 Same-scene AUROC，分數取前 c 次 Policy Call 的 running max：主時點 c = 13（前四分之一，1,190 對、188 個場景、10 個任務），次要時點 c = 25（到 episode 中段，815 對、151 個場景）。實務門檻 δ = 0.03，判讀規則是預先約定第 7 節。

**一句話**：監控器確實會在不同的 rollout 上犯錯，但在 episode 的前四分之一、同一場景內，無論把 hidden-state 監控器和免訓練的動作分數融合，或是讓監控器持續看影像，都沒有得到 3 個百分點以上的增益；到 episode 中段，這兩個問題都還沒有答案。

![summary](../../complementarity/figures/05_summary/fig_deltas.png)

圖：`complementarity/figures/05_summary/fig_deltas.{pdf,png}`，單位是 AUROC 點數（×100），灰帶是 ±δ = ±3 點；數字與來源在 `complementarity/results/05_summary/fig_deltas_values.csv`。

## RQ2：兩個監控器能否互補？

**問題**：分數相近的監控器，會不會漏掉同樣的失敗？把它們的分數融合，能不能變好？

**答案**：
- 會在不同的配對上犯錯。c = 13 時 STAC-Single（免訓練的 action-chunk 一致性，0.607）與 SAFE-LSTM（hidden states，0.578）在 0.386 的配對上恰好一個答對，SAFE-LSTM 兩個 training seed 之間是 0.294，差 0.091 [0.063, 0.123]。
- 但錯誤正相關（φ = 0.203 [0.145, 0.260]）：Oracle（至少一個答對）是 0.785，低於獨立假設下的 0.834。
- **主要比較 ΔFusion**（STAC-Single + SAFE-LSTM 的百分位等權平均 − STAC-Single，c = 13）= **−0.006 [−0.026, +0.012]**，97.5% [−0.029, +0.014]。結論：**增益有限（小於 δ）**。融合修正 31.7 對、弄錯 38.0 對（seed 平均）。
- 次要：c = 25 為 +0.016 [−0.002, +0.033]，證據不足；STAC-Single + ActProbe 在 c = 13 為 +0.004 [−0.009, +0.017]。取最大值與學習權重的融合（探索性）沒有更好。

細節：[`02_rq2/results.md`](02_rq2/results.md)。

## RQ3：持續看影像能多帶來多少資訊？

**問題**：動作、Proprioception 與第一張畫面固定時，之後的畫面能不能多告訴我們最後會不會成功？

**答案**：
- 七個 SAFE-style LSTM 監控器 M1–M7，輸入在 Policy Call 時取樣（A = 執行的 action chunk、P = Proprioception、V₀ = 第 0 次呼叫的影像特徵、Vt = 當次影像特徵；frozen DINOv3 ViT-B/16，agent 與 wrist 相機）。M6 = A + P + V₀（每次重複第一張畫面），M7 = A + P + V₀ + Vt，架構與參數量相同（954,241）。
- **主要比較 ΔVision**（M7 − M6，LSTM，c = 13）= **−0.019 [−0.058, +0.019]**，97.5% [−0.064, +0.025]。結論：**增益有限（小於 δ）**。依更動紀錄 2，這個結論**只適用於預先約定的 LSTM、c = 13**；若把方向不一致算成檢查未通過（較嚴格的讀法），結論會是「暫不判定」。兩種讀法都不支持「持續影像有改善」。
- **必須同時引用**：打亂訓練標籤後 M7 − M6 = −0.018 [−0.053, +0.017]，與 ΔVision 一樣大，所以點估計可能只是 running max 分數一個與標籤無關的偏移（看到結果後的觀察，不改變判讀）。
- 方向不一致，分開呈現：LSTM 在 c = 25 為 +0.033 [−0.011, +0.075]（單獨看是證據不足）；Logistic Regression 為 +0.008（c = 13）與 −0.004（c = 25）；c = 13 的十個任務 4 正 6 負。
- Visual Swap（把 M7 第 1 到 c−1 次呼叫的影像換成同場景另一次試驗的影像）：c = 25 為 −0.118 [−0.163, −0.073]，c = 13 為 −0.021 [−0.053, +0.012]。M7 只在 c = 25 明顯用到當下影像；c = 13 與 0 無法區分。
- 成本（每 25 次呼叫，RTX 3090）：M4（不用影像）4.0 ms、M6 14.1 ms、M7 233.7 ms（每次呼叫 9.35 ms，幾乎都是影像編碼）。
- 在 c = 13，沒有任何 M1–M7 設定高於免訓練的 STAC-Single（0.607）。c = 25 時，Logistic Regression 的 M4–M7 點估計略高於 STAC-Single（0.755），差值的區間都包含 0。

限制：影像特徵是凍結、池化後的特徵，只在 Policy Call 時取樣，最多 25 次呼叫；每折只有 1,920 筆訓練 episode，有影像的 LSTM 在 1–2 個 epoch 後就停止改善；只有一個 Policy、模擬環境；預測的是最終成敗，不是失敗時間。

細節：[`03_rq3/results.md`](03_rq3/results.md)（M1、M2、M4 與訓練流程見 [`03_rq3/pipeline_and_no_vision.md`](03_rq3/pipeline_and_no_vision.md)）。

## 預先約定第 6 節的檢查

| 檢查 | 狀態 | 依據 |
|---|---|---|
| Reproduction | **通過**。重算 RQ1 的 Same-scene 表，配對數 1,190 / 188 / 10 與 815 / 151 / 10 完全相同，數值最大差 9.7e-17（門檻 0.001） | [`00_foundation/reproduction.md`](00_foundation/reproduction.md)、`complementarity/results/00_foundation/gate.json` |
| 影像對齊 | **通過**。以重播動作還原畫面，末端位置誤差最大 5.96e-8 m（門檻 1e-4 m）；3,000 筆、71,570 次呼叫全部完全重現 | [`01_rendering/pilot.md`](01_rendering/pilot.md)、[`01_rendering/full_render.md`](01_rendering/full_render.md) |
| Positive Control | **通過**。影像特徵的線性 Probe 判斷「被追蹤物體被抬高 2 cm」：0.995 [0.993, 0.996]（門檻 0.80），同任務、同呼叫序的分層內 0.964 [0.956, 0.970]，標籤平移曲線在 0 最高，影像已抽查。解讀：非線性 Proprioception 在分層內也有 0.957，影像只多 +0.007 [0.002, 0.012]（探索性），就這個性質而言影像與 Proprioception 大致冗餘 | [`04_controls/positive_control.md`](04_controls/positive_control.md) |
| Negative Control（更動紀錄 1 修訂後） | **通過**。打亂標籤後 M7 0.482 [0.453, 0.512]、M6 0.500 [0.469, 0.530]（下界不高於 0.5），M7 − M6 −0.018 [−0.053, +0.017]（包含 0） | [`03_rq3/results.md`](03_rq3/results.md) 第 3 節 |
| Robustness | **方向不一致，分開呈現並限制推論**（更動紀錄 2）。RQ2：ΔFusion 三個 seed 都是負的，任務 6 負 3 正 1 零，另一種融合（+ ActProbe）方向相反但同樣低於 δ。RQ3：seed、Probe、任務、時點的正負號都不一致，結論只限 LSTM、c = 13 | [`02_rq2/results.md`](02_rq2/results.md) C8、[`03_rq3/results.md`](03_rq3/results.md) 第 4 節 |

## 提案交付項目在哪裡

| 提案交付項目 | 位置 |
|---|---|
| 配對清單與分組程式 | `complementarity/results/00_foundation/`（`pairs_c13.csv`、`pairs_c25.csv`、`pairs_c13_and_c25.csv`、逐對判斷 `pair_values_c*.csv`）；程式 `complementarity/src/comp/pairs.py`，介面 [`00_foundation/api.md`](00_foundation/api.md) |
| 監控器錯誤重疊表 | [`02_rq2/results.md`](02_rq2/results.md) A 部分；`complementarity/results/02_rq2/overlap_cells.csv`、`disagreement.csv`、`overlap_per_task.csv`、`overlap_by_type.csv` |
| Oracle 與偶然對照 | [`02_rq2/results.md`](02_rq2/results.md) B 部分；`complementarity/results/02_rq2/oracle.csv` |
| ΔFusion（融合前後差值、修正與新增錯誤） | [`02_rq2/results.md`](02_rq2/results.md) C、D1；`complementarity/results/02_rq2/fusion_diff.csv`、`fixed_broken.csv`、`decision.json` |
| ΔVision（視覺增益） | [`03_rq3/results.md`](03_rq3/results.md) 第 1、4、5 節；`complementarity/results/03_rq3_vision/delta_vision_main.csv`、`auroc_main.csv` |
| 推論延遲與成本 | [`03_rq3/results.md`](03_rq3/results.md) 第 7 節；`complementarity/results/03_rq3_vision/cost.csv`、`complementarity/results/01_encoder/latency_dinov3_vitb16_rtx3090.json` |
| Positive Control | [`04_controls/positive_control.md`](04_controls/positive_control.md)；`complementarity/results/04_controls/` |
| Negative Control | [`03_rq3/results.md`](03_rq3/results.md) 第 3 節（M4 的機制測試在 [`03_rq3/pipeline_and_no_vision.md`](03_rq3/pipeline_and_no_vision.md)）；`complementarity/results/03_rq3_vision/negctl_summary.csv` |
| Visual Swap | [`03_rq3/results.md`](03_rq3/results.md) 第 6 節；`complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv` |
| 代表案例（抓取落空、物體掉落、動作停滯） | [`02_rq2/cases.md`](02_rq2/cases.md)；候選清單 `complementarity/results/02_rq2/cases_c13_candidates.csv` |
| 總結圖 | `complementarity/figures/05_summary/fig_deltas.{pdf,png}` |
| 獨立查核紀錄 | [`05_audit/`](05_audit/)：`w1_foundation.md`、`w1_calibration.md`、`w1_render_pilot.md`、`w2_rq2.md`、`w2_rq3_pipeline.md`、`w3_rq3_vision.md`、`w3_positive_control.md` |
| 如何重跑 | [`../../complementarity/README.md`](../../complementarity/README.md)（順序與設定），以及每份結果文件最後的「如何重跑」一節 |

## 與提案的偏離

| 項目 | 提案 / 預先約定 | 實際 | 理由與影響 |
|---|---|---|---|
| DINOv3 權重來源 | Frozen DINOv3 ViT-B/16 | 同一組權重，從 timm 的官方 repo 下載 | 作者的 Hugging Face repo 需要審核，沒有繞過；timm repo 同樣適用 DINOv3 License。不需改用 DINOv2（[`01_rendering/encoder.md`](01_rendering/encoder.md)） |
| 影像來源 | 讀取 RGB | 以重播記錄的 episode 還原畫面 | 原始資料沒有存 RGB。試跑中重播的畫面與獨立重播逐像素相同；全量 3,000 筆、71,570 次呼叫，每一筆都完全重現（不需修正重播）（[`01_rendering/full_render.md`](01_rendering/full_render.md)） |
| 更動紀錄 1：Negative Control 的通過標準 | 區間包含 0.5 | 區間下界不高於 0.5，並新增「打亂後 M7 − M6 的區間包含 0」 | 在任何影像組別訓練前修訂。M4 打亂標籤後略低於 0.5，原因是 running max 與成功試驗動作變化較大，不是洩漏 |
| 更動紀錄 2：Robustness 方向不一致時的讀法 | 「不一致時分開呈現並限制推論」 | 主要比較仍依第 7 節判讀，結論只適用於主要比較的設定；較嚴格的讀法（暫不判定）一併寫出 | 結果已知之後記錄，不是新規則；兩種讀法都不支持改善 |
| 實務門檻 δ | 提案寫「全組事前約定的實務門檻」 | δ = 0.03，在執行計畫時決定 | 理由：RQ1 同場景表中監控器之間最大差距約 2.9 個百分點。決定早於任何 RQ2、RQ3 數字 |

## 第二階段（探索性）：監控器已讀動作與 Proprioception 時，影像還能加多少？

**地位**：**探索性分析。** 第一階段的結果出來之後才提出；樣本、比較與判讀規則在任何新數字產生之前寫進 [`../plan/PREREGISTRATION_ADDENDUM.md`](../plan/PREREGISTRATION_ADDENDUM.md)（2026-12-16 21:50），執行中的補充寫在它的更動紀錄 1–5（每條註明是在結果之前或之後）。計畫見 [`../plan/PLAN_1223.md`](../plan/PLAN_1223.md)。第一階段兩個預先約定的主要結果（ΔFusion、ΔVision）與本頁上半的所有數字不變。

**從這裡開始讀**：[`09_phase2_summary/summary.md`](09_phase2_summary/summary.md)（先講結果、可以說與不可以說、圖說、限制、完整表）。本節每個數字都取自 [`official_table.csv`](../../complementarity/results/09_phase2_summary/official_table.csv)（260 列，每列有來源檔與 selector；由 `complementarity/scripts/p2_summary.py` 從已查核的結果檔產生），表中最後一欄是它的 `id`。

**問題**：監控器已經讀得到執行的 Action Chunk（A）與 Proprioception（P）時，第一張影像（V₀）增加什麼，之後的影像（Vₜ）又增加什麼？監控器沿用第一階段：M4 = A + P；M6 = A + P + V₀（第二個影像欄位也填 V₀）；M7 = A + P + V₀ + Vₜ；影像特徵是 Frozen DINOv3 ViT-B/16（agent 與 wrist 相機）。三個部分：

1. **依配對方式比較**（[`06_pairing/`](06_pairing/results.md)）：M4、M6、M7 在同一場景（within-scene）、同任務不同場景（cross-scene）與兩者合併（same-task）的配對上的差值，以及 D = (M6 − M4)<sub>cross</sub> − (M6 − M4)<sub>within</sub>。用的是第一階段同一批 SmolVLA rollout，只是重新切分，**不是第一階段的獨立驗證**。
2. **只更新一次畫面**（[`07_one_update/`](07_one_update/results.md)）：同一個共用權重的監控器 U，在評分的第 c − 1 次呼叫時看第一張畫面（uᴿ，stale）或當下畫面（uᶠ，fresh），歷史與權重相同。主要比較 ΔUpdate = AUROC(uᶠ) − AUROC(uᴿ)。
3. **第二個 Policy**（[`08_second_policy/`](08_second_policy/results.md)）：π0.5 在相同場景上的 rollout，M4、M6、M7 在 π0.5 自己的資料上重新訓練。這是低檢定力的跨 Policy 重現，不是零樣本轉移。

**單位**：0–1 尺度（LSTM，三個 training seed 平均）。多數列是同場景 AUROC 的差值；有些列是跨場景配對的差值、D（跨場景差值減同場景差值）、AUROC 水準（B7 (iii) 的 uᶠ、uᴿ）或測試 log loss 的差值（`B-log-3m2`），每列在「配對」與「比較」欄寫明；SmolVLA 的分數是前 c 次呼叫的 running max（One-Update 用第 c − 1 次呼叫的當下分數）；π0.5 每 5 個環境步呼叫一次，依相同環境步數對齊 c′ = 2c。區間是 95% percentile bootstrap（各任務內以場景重抽，2,000 次）。判讀依追加約定 A8：下界大於 0 才寫「改善」，上界小於 0 寫「變低」，其餘寫「無法區分」並註明上界是否低於 δ = 0.03。

| 比較 | Policy，c（環境步） | 配對 | 配對 / 場景 | 0–1 [95% CI] | 判讀 | `id` |
|---|---|---|---|---|---|---|
| 初始影像 M6 − M4 | SmolVLA，13（130） | within-scene | 1,190 / 188 | +0.001 [−0.032, +0.033] | 無法區分；上界 ≥ 0.03，不能排除 0.03 的增益 | `A-13-wi-M6mM4` |
| 初始影像 M6 − M4 | SmolVLA，25（250） | within-scene | 815 / 151 | −0.064 [−0.106, −0.021] | 變低 | `A-25-wi-M6mM4` |
| 初始影像 M6 − M4 | SmolVLA，25（250） | cross-scene | 15,713 / 376 | −0.108 [−0.163, −0.052] | 變低 | `A-25-cr-M6mM4` |
| D | SmolVLA，13（130） | cross − within | 27,252 / 480（within + cross） | −0.071 [−0.133, −0.010] | 不是「D 明確為正」；變低 | `A-13-D` |
| D | SmolVLA，25（250） | cross − within | 16,528 / 376（within + cross） | −0.044 [−0.111, +0.021] | 不是「D 明確為正」；無法區分，上界 < 0.03 | `A-25-D` |
| 持續看影像 M7 − M6 | SmolVLA，25（250） | within-scene | 815 / 151 | +0.033 [−0.011, +0.075] | 無法區分；上界 ≥ 0.03，不能排除 0.03 的增益 | `A-25-wi-M7mM6` |
| 持續看影像 M7 − M6 | SmolVLA，25（250） | cross-scene | 15,713 / 376 | +0.053 [+0.018, +0.094] | 改善（same-task 也是改善：+0.052 [+0.018, +0.091]，`A-25-st-M7mM6`） | `A-25-cr-M7mM6` |
| 視覺總效果 M7 − M4 | SmolVLA，25（250） | within-scene | 815 / 151 | −0.031 [−0.077, +0.013] | 無法區分；上界 < 0.03，排除 0.03 以上的增益 | `A-25-wi-M7mM4` |
| 初始風險：測試 log loss，(任務 + P₀ + V₀) − (任務 + P₀) | SmolVLA，只用第 0 次呼叫 | 不適用 | — / 500 | +0.034 [+0.017, +0.051] | 變差（加入 V₀ 後損失較高） | `B-log-3m2` |
| **ΔUpdate** = uᶠ − uᴿ | SmolVLA，25（250） | within-scene | 815 / 151 | +0.003 [−0.013, +0.020] | **暫不判定（一項對照未通過）** | `D-main` |
| B7 (iii)：任務內打亂標籤後的 uᶠ、uᴿ | SmolVLA，25（250） | within-scene | 815 / 151 | 0.596 [0.555, 0.640]；0.593 [0.554, 0.634] | 未通過：下界高於 0.5 | `D-B7-iii-uF`、`D-B7-iii-uR` |
| π0.5 初始影像 M6 − M4 | π0.5，26（130） | within-scene | 158 / 79 | +0.076 [−0.003, +0.155] | 無法區分；上界 ≥ 0.03，不能排除 0.03 的增益 | `F-26-M6mM4` |
| π0.5 初始影像 M6 − M4 | π0.5，50（250） | within-scene | 127 / 69 | −0.188 [−0.268, −0.105] | 變低 | `F-50-M6mM4` |
| π0.5 持續看影像 M7 − M6 | π0.5，50（250） | within-scene | 127 / 69 | +0.077 [−0.014, +0.169] | 無法區分；上界 ≥ 0.03，不能排除 0.03 的增益 | `F-50-M7mM6` |

怎麼讀這張表：

- **初始影像**沒有在任何配對下改善；計畫預期的情況「初始影像在跨場景有幫助，而且 D 明確為正」沒有發生（限定兩個場景都有同場景配對後的 D 也不是明確為正，`A-13-Dr`、`A-25-Dr`）。
- **持續看影像**在 c = 25 的跨場景配對（以及包含它們的 same-task 配對）改善，同場景無法區分；被改善的比較基準 M6 本身低於 M4，所以視覺總效果 M7 − M4 在跨場景是變低（−0.055 [−0.099, −0.014]，`A-25-cr-M7mM4`）。
- **ΔUpdate 的結論是暫不判定**：一項事先約定的打亂標籤檢查（B7 (iii)）沒有通過，所以這項比較不當作證據，連同未通過的檢查留在紀錄中。事後的排查（未預先約定，[`07_one_update/diagnosis.md`](07_one_update/diagnosis.md)）顯示偏高不需要真實的成敗標籤。附帶一提，結果出來之後補記的第二種讀法（只看檢查中已通過的差值部分，會讀成「增益有限，小於 δ」）見追加約定更動紀錄 3；兩種讀法都不支持補看一次畫面有改善。
- **π0.5**：兩個對齊時點的六個差值中，五個依更動紀錄 2 的定義「重現」SmolVLA（方向相同且區間重疊，`F-sbs-*`）；π0.5 的區間寬 1.6 到 2.4 倍，檢定力低，不能說兩個 Policy 的結果相同。
- 沒有任何一列支持「影像沒有用」或「影像有用」的一般性說法。標籤是最終成敗，所有結果都只針對 Failure Prediction，不涉及失誤發生的時間。

![fig_p2_pairing](../../complementarity/figures/09_phase2_summary/fig_p2_pairing.png)

三張總結圖都在 `complementarity/figures/09_phase2_summary/`（PDF 與 PNG），畫出的每個數字在 `complementarity/results/09_phase2_summary/fig_p2_*_values.csv`；橫軸是 AUROC 差值的點數（×100），灰帶是 ±δ = ±3 點。圖說見 [`09_phase2_summary/summary.md`](09_phase2_summary/summary.md) 第 (e) 節。

- `fig_p2_pairing`（上圖）：SmolVLA，三個差值 × 三種配對，c = 13 與 c = 25。
- [`fig_p2_policies`](../../complementarity/figures/09_phase2_summary/fig_p2_policies.png)：SmolVLA 與 π0.5 的三個同場景差值，130 與 250 個環境步。
- [`fig_p2_update`](../../complementarity/figures/09_phase2_summary/fig_p2_update.png)：ΔUpdate（標「not judged: a control failed」）與相關各列；下方三列是三種對照標籤的排查（未預先約定）。圖中任何一列都不是結論。

### 計畫交付項目在哪裡

| 計畫交付項目（[`PLAN_1223.md`](../plan/PLAN_1223.md) 第 2 節） | 位置 |
|---|---|
| `vision_by_pairing.csv`、`paired_contrasts.csv`、`coverage_by_task.csv`（X1） | `complementarity/results/06_pairing/`；說明在 [`06_pairing/results.md`](06_pairing/results.md) 第 1、2、6、9 節 |
| `reproduction_checks.md`（X1，A5） | [`06_pairing/reproduction_checks.md`](06_pairing/reproduction_checks.md)；`complementarity/results/06_pairing/gate.json`、`gate_reproduction.csv` |
| 主圖（X1） | `complementarity/figures/06_pairing/fig_pairing.{pdf,png}`（D 另見 `fig_pairing_D`）；第二階段的總結圖在 `complementarity/figures/09_phase2_summary/` |
| 初始風險檢查、中段基準（X1，A6、A7） | [`06_pairing/results.md`](06_pairing/results.md) 第 3、4 節；`initial_risk*.csv`、`midpoint_*.csv` |
| `alignment_and_controls.md` 與程式（X2a） | [`07_one_update/alignment_and_controls.md`](07_one_update/alignment_and_controls.md)；`complementarity/src/comp/one_update.py`、`complementarity/scripts/ou_*.py` |
| `one_update_scores.csv`、`one_update_paired_ci.csv`、結果文件（X2b） | `complementarity/results/07_one_update/`；[`07_one_update/results.md`](07_one_update/results.md)；圖 `complementarity/figures/07_one_update/fig_one_update.{pdf,png}` |
| 成本表（X2b，B6） | [`07_one_update/results.md`](07_one_update/results.md) 第 7 節；`complementarity/results/07_one_update/one_update_cost.csv`、`one_update_cost.json` |
| 打亂標籤未通過的排查（X2c，未預先約定） | [`07_one_update/diagnosis.md`](07_one_update/diagnosis.md)；`predictions.json`、`diag_*.csv`、`diag_*.json`；圖 `complementarity/figures/07_one_update/fig_label_schemes.{pdf,png}` |
| π0.5 盤點（X3） | [`08_second_policy/inventory.md`](08_second_policy/inventory.md)；`complementarity/results/08_second_policy/inventory.json` 與 `pi05_*.csv`、`pairs_by_*.csv` |
| π0.5 影像、特徵、資料集與訓練程式（X3） | [`08_second_policy/data.md`](08_second_policy/data.md) |
| π0.5 結果（X3） | [`08_second_policy/results.md`](08_second_policy/results.md)；`checks.json`、`label_controls.csv`、`p5_auroc.csv`、`p5_contrasts.csv`、`side_by_side.csv`、`p5_per_task.csv`、`p5_leave_one_task_out.csv`；圖 `complementarity/figures/08_second_policy/fig_second_policy.{pdf,png}` |
| 正式結果表、總結圖、團隊摘要（X4） | [`09_phase2_summary/summary.md`](09_phase2_summary/summary.md)；`complementarity/results/09_phase2_summary/`（`official_table.csv`、`headline.md`、`tables.md`、`run_info.json`）；圖 `complementarity/figures/09_phase2_summary/` |
| 獨立查核（每個工作項目） | 見下面〈查核紀錄〉 |

### 追加約定的檢查

| 檢查 | 狀態 | 依據 |
|---|---|---|
| A5（第一批）：同場景配對數 1,190 / 188 與 815 / 151、重現六個 AUROC、配對數與 AUROC 的加總 | **通過** | [`06_pairing/reproduction_checks.md`](06_pairing/reproduction_checks.md)、`gate.json` |
| B7 (i) 時間順序：所有輸入在評分當下已知 | **通過** | [`07_one_update/alignment_and_controls.md`](07_one_update/alignment_and_controls.md) 第 2、12 節；`b7_checks.json`；`D-B7-i` |
| B7 (ii) 等價：兩支都給第一張畫面時分數相同 | **通過** | `v0_equivalence_main.csv`、`b7_checks.json`；`D-B7-ii` |
| B7 (iii) 打亂標籤 | **未通過**。差值的條件成立（打亂後 uᶠ − uᴿ = +0.003 [−0.029, +0.040]，`D-B7-iii-diff`），水準的條件不成立（上表 0.596 與 0.593，區間下界高於 0.5）。依 B9，ΔUpdate 暫不判定 | [`07_one_update/results.md`](07_one_update/results.md) 第 2、3 節；更動紀錄 3 |
| B7 (iv) 場景不重疊、測試標籤不進入訓練程式 | **通過** | `b7_checks.json`；`D-B7-iv` |
| 更動紀錄 2（π0.5）：配對數與盤點相同（158 / 79、127 / 69）、每筆 episode 影像完全重現、任務內打亂標籤後 M6、M7 的下界不高於 0.5 且打亂後 M7 − M6 包含 0 | **通過** | [`08_second_policy/results.md`](08_second_policy/results.md) 第 1 節；`checks.json`；`F-ctl-wt-*` |
| 更動紀錄 4（π0.5）：任務內打亂後三個差值的區間都包含 0，真實標籤的差值才可解讀；另加 Bernoulli 與跨任務打亂兩種對照 | 任務內打亂：**通過**，三個差值可以解讀。另兩種對照：**沒有訂通過標準**，只照樣報告（`F-ctl-bern-*`、`F-ctl-glob-*`） | [`08_second_policy/results.md`](08_second_policy/results.md) 第 1 節 (iii)；`label_controls.csv` |

### 執行時才決定、計畫沒有寫定的事

| 決定 | 內容 | 何時、記在哪裡 |
|---|---|---|
| One-Update 的損失 | 計畫只寫「兩支的 BCE 等權平均」。主要設計把兩支的 BCE 用在每一次有效呼叫（每個前綴各當一次評分）；照字面、只在第 c − 1 次呼叫有新畫面支的版本（U-last）列為次要並排報告，不依結果挑選（U-last 的數字只列出、不解讀，`D-25-last`） | 數字產生之前：追加約定 B3 |
| π0.5 的 cutoff 對齊 | 依相同環境步數 c′ = 2c（26 ↔ 13、50 ↔ 25）；c′ = 2c − 1（25、49）作為對齊方式的敏感度 | 盤點之後、任何 π0.5 監控器訓練之前：更動紀錄 2 |
| B7 未通過之後的排查與事先寫定的預測 | 訓練任何診斷模型之前提交預測（`complementarity/results/07_one_update/predictions.json`），再訓練不含真實成敗的 Bernoulli 標籤與跨任務打亂兩組對照。結果：P1、P2 沒有成立、P3 成立，沒有外洩的型態，假說 H（偏高來自任務之間的失敗率差異）依寫定的規則「未確立」（`D-diag-*`）。只知道偏高不需要真實標籤，來源仍未查明。未預先約定 | 結果已知之後：更動紀錄 3、[`07_one_update/diagnosis.md`](07_one_update/diagnosis.md) |
| B7 未通過後仍做 π0.5 | 追加約定 C 的前提是 A、B 都通過查核；排查沒有發現外洩或程式錯誤，所以接著做 π0.5 重現 | 更動紀錄 3 |
| π0.5 的三種標籤對照與「同樣偏高」的操作定義 | 任務內打亂之外另加兩種對照；「同樣偏高」的判定方式在任何對照分數之前寫進 `p5_eval.py` 開頭，最後沒有用到（任務內打亂的水準條件成立） | 更動紀錄 4、更動紀錄 5 補充 1 |
| 不需要標籤的動作分數 | 診斷程式原本設定 P1 成立才計算；P1 有一個子條件沒有達到，但兩個 agent 都判定沒有外洩，所以覆寫這個條件照樣計算（`ou_diag.py motion --override-p1-gate`）。標示為未預先約定、看過資料後才提出、描述性（`E-*`） | 更動紀錄 5 補充 3 |
| 三種標籤對照的範圍 | 只做 LSTM、主時點 c′ = 26；把「可以解讀」套用到其他時點與 Logistic Regression 是延伸，不是另外的檢查 | 更動紀錄 5 補充 2 |

### 不能當證據的比較

可以列出數字，但不支持任何主張（完整清單與理由見 [`09_phase2_summary/summary.md`](09_phase2_summary/summary.md) 第 (f) 節）：

1. ΔUpdate（`D-main`）：暫不判定；事後補記的第二種讀法只能附帶說明。
2. D 區塊的次要列（c = 13、U-last、cross-scene、same-task、running max、log loss / Brier、donor frame、Logistic Regression、uᶠ − M4、uᴿ − M4）：B7 未通過，只列數字。
3. 標籤做法的排查、P1–P3 與 H（`D-diag-*`）：未預先約定，只用來排查 B7 (iii)。
4. 不需要標籤的動作分數（E 區塊）與中段基準的訓練行為描述（C 區塊）：只作描述。
5. Logistic Regression 列：只檢查方向。
6. 限定後的 D（`A-13-Dr`、`A-25-Dr`）：樣本組成改變，差距的一部分可能來自組成。
7. π0.5 的敏感度時點（c′ = 25、49）、每次排除一個任務、Bernoulli 與跨任務打亂兩種對照：只作 robustness 描述，後兩種對照沒有訂通過標準。
8. Visual Swap（第一階段，`G-swap-*`）：c = 25 的 Swap 顯示 M7 用到當下影像，但 Swap 製造不自然的組合，只作輔助證據。
9. 兩組成本（`D-cost-*` 與 `G-cost-*`）量法不同，不能逐一對比。

### 查核紀錄

每個工作項目都由另一個 agent 用自己的程式重算（[`05_audit/`](05_audit/)）：

| 檔案 | 對象 |
|---|---|
| [`p2_x1_pairing.md`](05_audit/p2_x1_pairing.md) | X1 第一批：依配對方式比較、D、初始風險、中段基準 |
| [`p2_x2a_one_update_prep.md`](05_audit/p2_x2a_one_update_prep.md) | X2a 第二批準備：時間順序、監控器 U、自我測試、試跑 |
| [`p2_x2b_one_update.md`](05_audit/p2_x2b_one_update.md) | X2b 第二批：完整訓練、B7、ΔUpdate 與次要列 |
| [`p2_x2c_diagnosis.md`](05_audit/p2_x2c_diagnosis.md)、[`p2_x2c_fix.md`](05_audit/p2_x2c_fix.md) | X2c 打亂標籤未通過的診斷、措辭修正與動作分數 |
| [`p2_x3_inventory.md`](05_audit/p2_x3_inventory.md)、[`p2_x3_prep.md`](05_audit/p2_x3_prep.md)、[`p2_x3_run.md`](05_audit/p2_x3_run.md) | X3 π0.5：盤點、準備、重現 |
| [`p2_sheet.md`](05_audit/p2_sheet.md) | 正式結果表、三張總結圖與團隊摘要 |
| [`p2_fixes.md`](05_audit/p2_fixes.md) | 查核筆記中剩下的 minor 點 |
| [`p2_index.md`](05_audit/p2_index.md) | 結果索引、三份 README 與最後的 minor 修正 |
| [`p2_final.md`](05_audit/p2_final.md) | 第二階段交件前的最後查核（數字、重跑、建置、措辭） |

重跑方式見 [`../../complementarity/README.md`](../../complementarity/README.md) 與每份文件最後的「重跑」一節。

## 目錄

| 目錄 | 內容 |
|---|---|
| `00_foundation/` | 配對與 bootstrap 程式（W0）、RQ1 重現、校準分數（W1）、LaTeX 工具鏈 |
| `01_rendering/` | 影像還原試跑與對齊檢查、全量還原、影像編碼器 |
| `02_rq2/` | RQ2 結果、代表案例 |
| `03_rq3/` | RQ3 訓練流程與不含影像的組別、影像組別與 ΔVision |
| `04_controls/` | Positive Control |
| `05_audit/` | 各工作項目的獨立查核 |
| `06_pairing/` | 第二階段第一批：依配對方式比較 M4、M6、M7，D，初始風險，中段基準，A5 檢查 |
| `07_one_update/` | 第二批：時間順序與對照、One-Update 結果、打亂標籤未通過的診斷 |
| `08_second_policy/` | 選做的一項：π0.5 盤點、資料準備、重現結果 |
| `09_phase2_summary/` | 第二階段的正式結果表摘要、總結圖說、限制（從這裡開始讀） |
