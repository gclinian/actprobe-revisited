# 實驗結果索引（第五部分：監控器互補性與持續影像；第一、二、三、四階段）

先讀這一頁。規則與判讀方式見 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)（含文末兩條更動紀錄），進度見 [`../progress/STATUS.md`](../progress/STATUS.md)。

本頁從開頭到〈與提案的偏離〉是**第一階段**（預先約定的 RQ2、RQ3 與各項檢查），下面的「一句話」與總結圖也只講第一階段。之後的〈第二階段（探索性）〉一節是看過第一階段結果之後才提出的追加分析，規則見 [`../plan/PREREGISTRATION_ADDENDUM.md`](../plan/PREREGISTRATION_ADDENDUM.md)；它不改變第一階段的任何數字或結論。最後的〈第三階段（v3，探索性）〉一節也是事後提出的探索性分析，規則見 [`../plan/PLAN_1223_V3.md`](../plan/PLAN_1223_V3.md)；它不改變第一、二階段的任何數字或結論。〈第四階段（V4，探索性）〉一節是交件前新增的兩項探索性實驗，規則見 [`../plan/PLAN_1223_V4.md`](../plan/PLAN_1223_V4.md)；它不改變先前任何數字或結論。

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

### v3 之後的補充分析（第 10 節）

**地位：not pre-specified；在看過 v3 結果之後才提出；只作描述；不改變任何已寫定的判讀。** 規則寫在 [`../plan/PLAN_1223_V3.md`](../plan/PLAN_1223_V3.md) 第 10 節（2026-12-18 00:41 寫定並 commit，早於任何數字）。四項：(b) 動作量相近的同場景配對上還剩多少辨識力；(a) B 的 D 依兩段 donor 的動作量差分三箱；(c) A 補一個不需訓練的動作量分數的 Own、Peer、R；(d) 「無法區分」的比較，區間能排除多大的增益。B 的「機制暫不判定」、A 唯一的主要對比 K、以及「加影像是否更好只由自然輸入的 M7 − M4 回答（沒有確立）」都不變。文件 [`10_final_v3/progress.md`](10_final_v3/progress.md)；結果 [`progress/`](../../audit/results/final_1223_v3/progress/)（正式結果表 `progress_table.csv`，id 以 `PG-` 開頭）；查核 `v3_progress_bc.md`、`v3_progress_ad.md`（見下表）。報告只在附錄 A、G.4、I.3 加入這四項（數字由 `docs/report/v3_progress_numbers.tex` 的巨集印出），正文與海報不變；位置見 [`10_final_v3/report_map.md`](10_final_v3/report_map.md) 第 9 節。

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

## 第三階段（v3，探索性）：評估方式、分數替換與外來畫面

**地位：探索性（exploratory）。** 第三階段的分析在看過第一、二階段的結果之後才提出，重用同一批 rollout 與已儲存的分數。工作項目與事先寫定的規則在 [`../plan/PLAN_1223_V3.md`](../plan/PLAN_1223_V3.md)（2026-12-17 15:54 寫定，早於任何 v3 數字；它整理自組內 12/17 的整合計畫 v3，那份計畫不在這個 repo 中）。規格沒有寫死、由執行者決定的部分都標明「執行者的決定」。第一階段兩個預先約定的主要結果、第二階段的結論與先前所有的結果檔都沒有更動。

**從這裡開始讀**：[`10_final_v3/README.md`](10_final_v3/README.md)（三個問題的結果與各項文件），以及 [`summary.md`](../../audit/results/final_1223_v3/summary.md)（繁中摘要、限制、圖說、可以說與不可以說）。本節的每個數字都由程式依 id 從唯一的正式結果表 [`main_table.csv`](../../audit/results/final_1223_v3/main_table.csv) 讀出（482 列，由 `complementarity/scripts/v3_summary.py` 從已查核的結果檔產生，每列有來源檔與選取條件），只在寫出時進位一次；id 寫在數字旁或表的最後一欄。

**三個問題**（規格第 1 節）：

- **RQ1，項目 S**：評估方式如何影響方法排名？在 SAFE 公開的 π0-FAST rollout 上，把 Δ = SAFE-LSTM − STAC-Single 的 AUROC 差依 SAFE split、任務與配對方式拆開。Pooled 配對 = 一個 split 中所有失敗 × 成功；同任務配對 = 只取同一任務的失敗 × 成功。
- **RQ2，項目 A（Cross-seed Score Replacement）**：把一次執行的分數換成同一起點其他執行的分數，跨場景的排序還剩多少？
- **RQ3，項目 B（Outcome-controlled Visual Swap）**：固定監控器 M7 與接受者自己的動作，只更換外來畫面的分配，外來畫面所屬執行的成敗方向會不會改變排序？

**結果**（數字見下表）：

- RQ1：在本專案的重現中，SAFE-LSTM 與 STAC-Single 的名次對配對方式敏感。Unseen 任務的 Pooled Δ 為正；同任務 Δ 在 rollout 重抽（任務固定）下為負，主要來自 SAFE task 5；把任務也當成樣本時無法區分。
- RQ2：把一次執行的分數換成同一起點其他執行的分數時，M4、M6、M7 在 c = 13 都有損失（R 為正）。主要對比 K 在 c = 13 為負且接近 0，在 c = 25 無法區分。K 不是視覺增益。
- RQ3：依事先寫定的規則，c = 25 的機制暫不判定：只看低錯配的一半時區間包含 0，而且 Reversed 的錯配比較大，「動作與本體狀態錯配程度不同」列為替代解釋。在此前提下描述：合併所有配對的 D 為正，這是用真實成敗做出的人為對照。
- 加影像是否更好，只由自然輸入的 M7 − M4 回答，在兩個時點都沒有確立。

### 結果表

**單位與讀法。** 0–1 尺度的 AUROC 差；points = × 100，由原始值進位一次（S 區塊到兩位小數，其他到一位）。讀法依規格第 5、6 節「執行者的決定：門檻」機械套用：「為正」= 95% CI 下界 > 0，「為負」= 上界 < 0，其餘「無法區分」；「接近 0」只在整個 95% CI 落在 ±0.03 之內時使用。所有區間都是 95% percentile bootstrap，2,000 次重抽。「c，呼叫數（環境步）」欄寫 Policy Call 的次數，括號內是對應的環境步（每次呼叫 10 步）；S 區塊用每個任務自己的時間窗，沒有對應的環境步。

**各區塊的設定。**

- **S**：Policy π0-FAST（SAFE 公開的 LIBERO-10 rollout）。SAFE-LSTM（設定 `lstm_encoded_mean`）讀 π0-FAST 的內部特徵；STAC-Single 讀連續的預測 action chunk，不需要訓練。評分 = 每個任務最短時間窗內逐次分數的 running max（SAFE 原本的評估方式）。SAFE 的三個 split，每個 split 有 7 個 Seen 任務（評估未用於訓練的 40%）與 3 個 Unseen 任務（評估全部 rollout），先每個 split 計算再平均。沒有重複起點，所以沒有場景數。區間：在任務 × 成敗內重抽 rollout，任務固定；`S-UNS-SAME-MEAN-TASKBOOT` 例外，是既有分析的任務層級重抽。來源 `safe/safe_decomposition.csv`、`safe/bootstrap.csv`。
- **A**：Policy SmolVLA × LIBERO-10。監控器都是 LSTM：M4 = A + P（A = 執行的 action chunk，P = Proprioception），M6 = A + P + V₀（第 0 次呼叫的影像特徵），M7 = A + P + V₀ + Vₜ（當前影像特徵）；影像特徵是 frozen DINOv3 ViT-B/16（agent 與 wrist 相機）。評分 = 第 0 到 c − 1 次 Policy Call 的 running max。只用測試折分數（每筆 episode 由測試折包含它的場景的模型給分），3 個 training seed 平均。母體 A = 同任務、同測試折、不同起點的失敗 i × 成功 j，兩者在 c 都合格，兩個起點各至少有兩次合格執行。區間：任務內以整個場景為單位重抽，跨場景配對的權重是兩個場景抽中次數的乘積，A 的所有量共用同一組重抽。來源 `A/contrasts.csv`。
- **B**：Policy SmolVLA。監控器 M7，用第一階段凍結的、接受者測試折的 checkpoint（eval mode），不訓練新模型。接受者的 A、P、V₀ 與第 0 次呼叫的 Vₜ 不動，只把第 1 到 c − 1 次呼叫的 Vₜ 換成同一起點另一次執行（donor）的畫面。評分 = running max，3 個 training seed 平均。母體 B = 在 c 至少有兩次合格失敗與兩次合格成功的起點。區間同 A 的場景重抽，所有條件共用。c = 25 是診斷重點（看過第一階段 Random Visual Swap 在 c = 25 的降幅之後選的），c = 13 用同樣的程序完整呈現。來源 `B/contrasts.csv`。
- **N**（自然輸入的對照）：第二階段正式表 `complementarity/results/09_phase2_summary/official_table.csv` 的 within-scene 列（同一場景的一次失敗 × 一次成功）。監控器、評分與測試折的用法同 A；區間是任務內以場景重抽。

**符號。** h(a, b) = 1（a > b）、0.5（|a − b| ≤ 1e-6）、0（a < b）。Own = h(s_i, s_j)；Peer = 把 s_i、s_j 換成 i、j 起點的其他合格執行 k、l 的分數後，對所有 (k, l) 平均的 h；**R = Own − Peer**，也就是把一次執行的分數換成同一起點其他執行的分數時的損失；**K = R(M7) − R(M4)**。s(i, j) = 接受者 i 使用 donor j 的當前影像時的分數；F、S 是要評分的失敗與成功，F′、S′ 是同一起點的另一次失敗與成功；Matched = h(s(F,F′), s(S,S′))，Reversed = h(s(F,S′), s(S,F′))，**D = Matched − Reversed**（欄名 `delta_donor_outcome`，不是第二階段的場景差值 D）。

| 問題 | 量 | c，呼叫數（環境步） | 配對 / 場景 / 任務 | 0–1 [95% CI] | points [95% CI] | 讀法 | 地位 | `id` |
|---|---|---|---|---|---|---|---|---|
| RQ1（S） | Unseen 任務，Pooled 配對的 Δ | 任務時間窗（29–104 次呼叫） | 5,525 / 5,621 / 5,184（split 0 / 1 / 2） / 沒有重複起點 / 每個 split 3 | +0.062 [+0.027, +0.104] | +6.19 [+2.67, +10.43] | 為正 | 探索性（v3 規格寫定） | `S-UNS-POOL-MEAN` |
| RQ1（S） | Unseen 任務，同任務配對的 Δ（rollout 重抽，任務固定） | 任務時間窗（29–104 次呼叫） | 1,549 / 673 / 954（split 0 / 1 / 2） / 沒有重複起點 / 每個 split 3 | −0.141 [−0.234, −0.030] | −14.09 [−23.45, −3.01] | 為負 | 探索性（v3 規格寫定） | `S-UNS-SAME-MEAN` |
| RQ1（S） | 同上一列的值，配上既有的任務層級區間（把任務也當成樣本；不是 v3 數字） | 任務時間窗（29–104 次呼叫） | 同 `S-UNS-SAME-MEAN` | −0.141 [−0.248, +0.064] | −14.09 [−24.81, +6.42] | 無法區分 | not pre-specified（描述） | `S-UNS-SAME-MEAN-TASKBOOT` |
| RQ1（S） | Seen 任務，同任務配對的 Δ | 任務時間窗（29–104 次呼叫） | 270 / 403 / 384（split 0 / 1 / 2） / 沒有重複起點 / 每個 split 7 | +0.010 [−0.090, +0.109] | +1.05 [−8.96, +10.91] | 無法區分 | 探索性（v3 規格寫定） | `S-SEEN-SAME-MEAN` |
| RQ1（S） | Unseen 任務，同任務配對的 Δ，每個 split 都拿掉 SAFE task 5 | 任務時間窗（29–104 次呼叫） | 每個 split 的 Unseen 任務去掉 task 5 | +0.056 | +5.62 | 只有點估計 | 探索性（v3 規格寫定） | `S-UNS-SAME-LOTO-T5` |
| RQ2（A） | R(M4) = Own − Peer | 13（130） | 26,062 / 480 / 10 | +0.034 [+0.021, +0.049] | +3.4 [+2.1, +4.9] | 為正 | 探索性（v3 規格寫定） | `A-c13-R-M4` |
| RQ2（A） | R(M6) | 13（130） | 26,062 / 480 / 10 | +0.015 [+0.008, +0.024] | +1.5 [+0.8, +2.4] | 為正，接近 0 | 探索性（v3 規格寫定） | `A-c13-R-M6` |
| RQ2（A） | R(M7) | 13（130） | 26,062 / 480 / 10 | +0.019 [+0.010, +0.030] | +1.9 [+1.0, +3.0] | 為正 | 探索性（v3 規格寫定） | `A-c13-R-M7` |
| RQ2（A） | K = R(M7) − R(M4)（主要對比） | 13（130） | 26,062 / 480 / 10 | −0.015 [−0.025, −0.006] | −1.5 [−2.5, −0.6] | 為負，接近 0 | 探索性（v3 規格寫定） | `A-c13-K` |
| RQ2（A） | K（敏感度時點） | 25（250） | 15,466 / 340 / 10 | −0.015 [−0.031, +0.000]（上界進位前略大於 0，見 `hi95` 欄） | −1.5 [−3.1, +0.0]（同左） | 無法區分 | 探索性（v3 規格寫定） | `A-c25-K` |
| RQ2（A） | K，起始對照 c = 1（只用第 0 次呼叫的分數；不是主要時點） | 1（10） | 26,062 / 480 / 10 | +0.002 [−0.002, +0.007] | +0.2 [−0.2, +0.7] | 無法區分，接近 0 | 探索性（v3 規格寫定） | `A-c1-K` |
| RQ2（A） | Own(M7) − Own(M4)，同一組配對（K 旁邊必須並列的絕對表現） | 13（130） | 26,062 / 480 / 10 | −0.054 [−0.104, −0.003] | −5.4 [−10.4, −0.3] | 為負 | 探索性（v3 規格寫定） | `A-c13-OWN7m4` |
| RQ3（B） | D = Matched − Reversed，合併所有配對（M7） | 25（250） | 510 / 73 / 9 | +0.226 [+0.123, +0.327] | +22.6 [+12.3, +32.7] | 依事先寫定的規則，機制暫不判定；合併值為正（人為對照） | 探索性（v3 規格寫定） | `B-c25-D` |
| RQ3（B） | 錯配檢查：動作距離，Reversed − Matched（標準化平方距離） | 25（250） | 510 / 73 / 9 | +0.145 [+0.080, +0.222] | —（距離，不是 AUROC） | 區間不含 0：「錯配程度不同」列為替代解釋 | 探索性（v3 規格寫定） | `B-c25-MIS-A-DIFF` |
| RQ3（B） | 低錯配的一半中的 D | 25（250） | 327 / 56 / 9 | +0.093 [−0.035, +0.205] | +9.3 [−3.5, +20.5] | 無法區分 | 探索性（v3 規格寫定） | `B-c25-LOWMIS-D` |
| RQ3（B） | D = Matched − Reversed（M7） | 13（130） | 816 / 106 / 9 | +0.046 [−0.023, +0.115] | +4.6 [−2.3, +11.5] | 無法區分 | 探索性（v3 規格寫定） | `B-c13-D` |
| RQ3（B） | 同一子集上自然輸入的 M7 − M4 | 25（250） | 510 / 73 / 9 | −0.045 [−0.106, +0.011] | −4.5 [−10.6, +1.1] | 無法區分 | 探索性（v3 規格寫定） | `B-c25-NAT-M7m4` |
| 加影像是否更好（N） | 自然輸入、within-scene 的 M7 − M4（第二階段） | 13（130） | 1,190 / 188 / 10 | −0.017 [−0.054, +0.021] | −1.7 [−5.4, +2.1] | 無法區分 | 探索性（第二階段追加約定寫定） | `N-A-13-wi-M7mM4` |
| 加影像是否更好（N） | 自然輸入、within-scene 的 M7 − M4（第二階段） | 25（250） | 815 / 151 / 10 | −0.031 [−0.077, +0.013] | −3.1 [−7.7, +1.3] | 無法區分 | 探索性（第二階段追加約定寫定） | `N-A-25-wi-M7mM4` |

怎麼讀這張表：

- **RQ1**：可以寫的只有「在本專案的重現中，SAFE-LSTM 與 STAC-Single 的名次對配對方式敏感」。兩種區間分開讀：rollout 重抽（任務固定）下 Unseen 同任務 Δ 為負；任務層級重抽下無法區分，後者才回答「換一組任務是否仍然如此」。SAFE task 5 占 split 1 的 Unseen 同任務配對的 92.72%（`S-UNS-T5-SHARE-S1`）。Δpool = w × Δsame + (1 − w) × Δcross（w 是同任務配對的占比）是會計恆等式，不是 Task Prior 的因果占比。不寫「推翻 SAFE」。STAC-Single 與 SAFE 論文的差距已找到原因：論文的表用的是逐次分數的 running mean（Unseen Pooled 本專案 0.775，running mean 0.812，論文 0.812；`S-STAC-RAW-UNS`、`S-STAC-RMEAN-UNS`、`S-STAC-PAPER-UNS`）。
- **RQ2**：c = 25 符合規格第 5 節解讀表第 2 列：「當次執行的分數有價值，但不能把它歸因於額外的影像」。c = 13 只有 M6 符合第 1 列：Peer 是 0.593 [0.541, 0.644]（`A-c13-PEER-M6`），R 的區間落在 ±0.03 內。c = 13 的 K 為負，表中沒有對應的列，只描述：在這組配對上，換掉當次分數時 M7 損失的比 M4 少，同時 M7 的 Own 比 M4 低（上表 `A-c13-OWN7m4`）。負的 K 不轉成機制。K 不是視覺增益。c = 1 只是起始對照，不用來改選時點。
- **RQ3**：依事先寫定的規則，c = 25 的機制**暫不判定**（套用規格第 6 節第 4 列）：第 1 列要求低錯配的一半下界仍 > 0，而它的區間包含 0。D 是合併所有配對的值。c = 25 逐對看（3 個 training seed 平均）是 296 對為正、90 對為 0、124 對為負（`B-c25-D-NPAIRS-POS`、`B-c25-D-NPAIRS-ZERO`、`B-c25-D-NPAIRS-NEG`；逐對的正負號不是事先指定的量）。動作與本體狀態的距離差區間都不含 0（本體狀態：+0.094 [+0.053, +0.142]，`B-c25-MIS-P-DIFF`），所以「動作與本體狀態錯配程度不同」列為替代解釋。Matched 與 Reversed 用真實結局建立人為對照，不是可以部署的分數，也不作因果說法。
- **加影像是否更好**：只由自然輸入的 M7 − M4 回答（M7 − M6 作補充），兩個時點都無法區分，沒有確立；不能用 K、D 或換圖後的降幅代替。
- **A 與 B 的母體不同**（A：同任務、不同起點，保留全成或全敗的場景；B：至少兩成兩敗的同一起點內）。兩者不相加、不相減，也不換算成幾種資訊各占多少百分比。

三張主圖在 [`audit/results/final_1223_v3/figures/`](../../audit/results/final_1223_v3/figures/)（PDF 與 PNG）：圖 1 [`fig1_safe_pairing`](../../audit/results/final_1223_v3/figures/fig1_safe_pairing.png)（RQ1：每個 split 的 Pooled 與同任務 Δ，以及 Unseen 同任務配對的任務組成）、圖 2 [`fig2_score_replacement`](../../audit/results/final_1223_v3/figures/fig2_score_replacement.png)（RQ2：一個真實配對的 Own 與 Peer，以及 M4、M6、M7 的 Own、Peer、R、K）、圖 3 [`fig3_visual_evidence`](../../audit/results/final_1223_v3/figures/fig3_visual_evidence.png)（自然輸入的三個差值、B 的四個條件、錯配檢查、低錯配一半的 D）。每張圖的 Policy、輸入、cutoff、樣本、區間與地位寫在 [`summary.md`](../../audit/results/final_1223_v3/summary.md) 第 5 節的圖說。

### 團隊計畫的交付項目在哪裡

組內整合計畫第 6 節列出的交付規格（那份計畫不在 repo 中；規格第 2 節的 Y0–Y6 是它的整理）：

| 交付項目（最低內容） | 位置 |
|---|---|
| `manifest.json`、`checks.md`：版本、輸入 hash、訓練折與測試折隔離、亂數種子、精確命令、計算成本、實際偏離與錯誤 | 整合版 [`manifest.json`](../../audit/results/final_1223_v3/manifest.json)（欄位 `versions`、`inputs`、`fold_isolation`、`random_seeds`、`commands`、`compute_cost`、`deviations_from_specification`、`errors_found_and_fixed`、`two_run_identical`）與 [`checks.md`](../../audit/results/final_1223_v3/checks.md)；各項目自己的 `foundation/manifest.json`、`safe/manifest.json`、`safe/checks.md`、`A/manifest.json`、`A/checks.md`、`B/manifest.json`、`B/checks.md` |
| `safe_by_task.csv`：split、task、成敗數、有效配對、權重、兩模型分數與差值，取不到的欄位標 NA | [`safe_by_task.csv`](../../audit/results/final_1223_v3/safe_by_task.csv)（與 `safe/safe_by_task.csv` 相同；只有一種結局的 4 個任務列，AUROC 與差值三欄是空白，空白就是 NA）；分解、重抽、敏感度、task 5 與 STAC-Single 核對在 [`safe/`](../../audit/results/final_1223_v3/safe/)；文件 [`10_final_v3/rq1_safe.md`](10_final_v3/rq1_safe.md) |
| `A/peer_by_pair.csv`、`A/contrasts.csv`：配對 ID、兩邊 donor 數、Own、Peer、R、K、時間與有效樣本 | [`A/peer_by_pair.csv.gz`](../../audit/results/final_1223_v3/A/peer_by_pair.csv.gz)（壓縮，見下面〈執行時才決定的事〉；列號對照 `A/episode_index.csv`）、[`A/contrasts.csv`](../../audit/results/final_1223_v3/A/contrasts.csv)、`A/coverage.csv`（有效樣本與流失）、`A/timing.json`（時間）；文件 [`10_final_v3/rq2_score_replacement.md`](10_final_v3/rq2_score_replacement.md) |
| `B/coverage.csv`、`B/swap_by_pair.csv`、`B/contrasts.csv`：接受者與 donor 對應、四條件分數、D、A/P 距離與敏感度、剔除原因 | [`B/coverage.csv`](../../audit/results/final_1223_v3/B/coverage.csv) 與 `B/coverage_excluded.csv`（剔除原因）、[`B/swap_by_pair.csv`](../../audit/results/final_1223_v3/B/swap_by_pair.csv)（seed 平均；每個 seed 的 s(i, j) 在 `B/swap_scores.csv.gz`）、[`B/contrasts.csv`](../../audit/results/final_1223_v3/B/contrasts.csv)、`B/by_task.csv`；文件 [`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) |
| `main_table.csv`、`figures/`、`summary.md`：唯一正式結果表、圖與產圖命令、約 200 字繁中摘要及限制；註明 Policy、cutoff、fold、樣本、任務、配對、單位、CI 層級、來源與分析地位 | [`main_table.csv`](../../audit/results/final_1223_v3/main_table.csv)（每列都有這些欄位）、[`figures/`](../../audit/results/final_1223_v3/figures/)、[`summary.md`](../../audit/results/final_1223_v3/summary.md)（〈摘要〉與〈限制〉兩段、第 5 節圖說、第 8 節產表與產圖命令；圖 1 的命令在 [`10_final_v3/rq1_safe.md`](10_final_v3/rq1_safe.md)〈如何重跑〉） |
| 規格 Y1：鎖定資料與基準 | [`foundation/`](../../audit/results/final_1223_v3/foundation/)；文件 [`10_final_v3/foundation.md`](10_final_v3/foundation.md) |
| 規格 Y6：稽核與結果索引 | 稽核見下面〈查核紀錄〉；結果索引是本節與 [`10_final_v3/README.md`](10_final_v3/README.md)。報告與海報已依三個研究問題改寫（[`../report.pdf`](../report.pdf)、[`../poster.pdf`](../poster.pdf)；舊版在 [`../archive/`](../archive/README.md)），對照見 [`10_final_v3/report_map.md`](10_final_v3/report_map.md) 與 [`10_final_v3/poster_map.md`](10_final_v3/poster_map.md) |

### 檢查與證據

| 檢查 | 狀態 | 依據 |
|---|---|---|
| Y1 驗收：用規格第 3 節的來源重現第二階段正式表的數字與第 6 節的場景數 | **通過**。112 / 112 項重現，最大差 9.7e-17（門檻 1e-9）（`P-FOUND-ACCEPT-OK`、`P-FOUND-ACCEPT-N`、`P-FOUND-ACCEPT-MAXDIFF`） | `foundation/acceptance.csv`；[`checks.md`](../../audit/results/final_1223_v3/checks.md) 第 1–35 列（另含 frozen checkpoint 齊全、第 0 次呼叫分數的檢查） |
| S：重現既有的 SAFE 數字、恆等式殘差、同分、task 5、與論文 STAC-Single 的差距 | **通過**。重現最大差 1.3e-16（`P-S-REPRO-MAXDIFF`），恆等式最大殘差 1.3e-16（`P-S-IDENTITY-MAXRESID`）；task 5 的 STAC-Single 在兩個 split 相同是依構造必然的結果，不算一項檢驗；差距已找到原因（running mean） | `safe/checks.md`、`safe/repro_check.csv`、`safe/ties.csv`、`safe/task5_check.csv`、`safe/stac_check.md`；`checks.md` 第 36–41 列 |
| A：規格的五項單元測試（只用合成分數，每一項也在必須失敗的輸入上確實失敗）；完整 cross-scene 配對上的 Own 等於第二階段的 cross-scene AUROC；SAFE-LSTM 的測試折與監控器相同；母體數與 Y1 相同 | **通過**。錨點最大差 9.5e-16（`P-A-ANCHOR-MAXDIFF`） | `A/unit_tests.json`、`A/anchors.csv`、`A/comparators_check.json`、`A/checks.md`；`checks.md` 第 42–49 列 |
| B 的自我檢查（規格第 6 節）：(1) s(i, i) 重現儲存的分數；(2) M6 的 D 恰好是 0；(3) 對調 F′ 與 S′ 時 D 變號；(4) 合成的「只讀 action」打分器 D = 0、「只輸出 donor 成敗標籤」打分器 D = 1；接線驗收；母體數與規格相同 | **通過**。(1) 最大差 1.3e-07（門檻 1e-6，`P-B-REPRO-MAXDIFF`）；(2) `B-c25-M6-D`、`B-c13-M6-D`；重算第一階段 Random Swap 的最大差 1.3e-16（`P-B-WIRING-MAXDIFF`）。M6 的檢查只證明接線正確 | `B/repro.csv`、`B/wiring.csv`、`B/contrasts.csv`、`B/checks.md`；`checks.md` 第 50–65 列 |
| B 的錯配檢查（規格第 6 節） | 兩個時點的動作與本體狀態距離差，區間都不含 0：「錯配程度不同」列為替代解釋；低錯配的一半見上表 | `B/contrasts.csv` 的 `mismatch_*` 列、`B/swap_by_pair.csv`；[`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 5 節 |
| Y5 整合：正式表每一列用新的讀取器從來源重選並完全相等；每個選取條件恰好對到一列；跨區塊錨點與恆等式（c = 13 時 A 的 Own 等於第二階段 cross-scene AUROC；R = Own − Peer；K；D）；兩次執行逐位元相同；圖的大小與字級 | **通過** | `checks.md` 第 66–74 列；`manifest.json` 的 `two_run_identical` |
| π0.5 能否做 B | 不能：至少兩成兩敗的起點數是 0，每個起點最多 3 次重複（`P-PI05-B-SCENES`、`P-PI05-MAXREP`） | `complementarity/results/08_second_policy/pi05_cells.csv`；[`summary.md`](../../audit/results/final_1223_v3/summary.md) 第 6 節 |
| 獨立重算 | 每個項目都由另一個 agent 用自己的程式重算後才算完成 | 下面〈查核紀錄〉 |

### 執行時才決定、規格沒有寫死的事

| 決定 | 內容 | 記在哪裡 |
|---|---|---|
| 解讀門檻（規格第 5、6 節標明「執行者的決定：門檻」） | 「為正」= 95% CI 下界 > 0；「為負」= 上界 < 0；其餘寫「無法區分」；「接近 0」只在整個 95% CI 落在 ±0.03 之內時使用。B 的解讀表四列條件也寫在規格第 6 節，執行時機械套用 | 規格第 5、6 節；`main_table.csv` 的 `reading` 欄；`A/readings.csv`；[`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 7 節 |
| c = 1 的分數 | 用 `comp.v3.call0()`：c = 13 那一輪訓練的測試折模型在第 0 次呼叫的分數。c = 25 那一輪的模型另外訓練，它在第 0 次呼叫的分數不同，沒有使用。母體與 c = 13 相同。c = 1 只作起始對照，不得用來改選主要時點。STAC-Single 在第 0 次呼叫全部是 0，沒有資訊 | [`10_final_v3/foundation.md`](10_final_v3/foundation.md) 第 7 節與 `foundation/call0_check.csv`；[`10_final_v3/rq2_score_replacement.md`](10_final_v3/rq2_score_replacement.md) 第 3 節 |
| 錯配距離的尺度 | 接受者與 donor 在第 1 到 c − 1 次呼叫的 A（或 P）序列，除以評分模型訓練折的標準差（模型內存的 normalization buffer）；每次呼叫先對維度取平方差的平均，再對呼叫平均；A、P 分開報。用維度平均而不用加總，是為了讓 A 與 P 能在 g = (\|ΔA\| + \|ΔP\|) / 2 中相加（g 用來挑低錯配的一半） | [`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 5、10 節；`manifest.json` 的 `deviations_from_specification` |
| 示範用的實例 | A（圖 2 (a)、`A/example_two_scenes.csv`）：c = 13 主母體在配對表順序中的第一對，不依結果挑選。B（`B/example_scene.csv`）：c = 25 時恰好兩成兩敗、而且 seed 平均 D 不為 0 的場景中編號最小的一個；「D 不為 0」是在看到第一個候選場景（所有交換都不改變分數）之後才加上的，只影響用哪個場景示範，不影響任何結果 | [`10_final_v3/rq2_score_replacement.md`](10_final_v3/rq2_score_replacement.md) 第 1 節；[`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 1、10 節 |
| 逐對表的壓縮 | 公開 repo 的每個檔案不超過 3 MB。A 的逐對表存成 `A/peer_by_pair.csv.gz`（團隊計畫寫 `peer_by_pair.csv`），兩次執行以整數列號 `f_row`、`s_row` 表示，對照表是 `A/episode_index.csv`。B 的 `swap_by_pair.csv` 存 3 個 training seed 的平均（團隊計畫要求含 training seed），每個 seed 的 s(i, j) 在 `B/swap_scores.csv.gz`，列號對照 `B/episode_index.csv`。gzip 檔重跑後只有檔頭的時間不同，解壓後的內容相同 | [`10_final_v3/rq2_score_replacement.md`](10_final_v3/rq2_score_replacement.md) 第 9、10 節；[`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 10、11 節 |
| 驗收門檻 | 規格寫「差異超過進位誤差」時先查；執行時採用較嚴的 1e-9 | [`10_final_v3/foundation.md`](10_final_v3/foundation.md) 第 8 節 |
| S 的同分與重抽格子 | 同分只在完全相等時記 0.5（沿用 SAFE 的 sklearn 指標；實際上沒有同分）；重抽格子包含訓練用的 rollout，讓同一個 ID 在每個 split 的權重相同；逐一排除任務時對三個 split 都平均 | [`10_final_v3/rq1_safe.md`](10_final_v3/rq1_safe.md)〈規格與組內計畫的差異〉；`safe/manifest.json` |
| A 的解讀表第 2 列 | 規格沒有說是哪一個模型的 R，所以對 M4、M6、M7 各判一次 | `A/checks.md` 第 5 節 |
| B 的 donor 列舉 | 每個場景依循環位移分輪，每一個有序的（接受者, donor）組合恰好出現一次 | [`10_final_v3/rq3_visual_swap.md`](10_final_v3/rq3_visual_swap.md) 第 10 節 |
| 正式表的錨點 | A 的 Own 等於第二階段 cross-scene AUROC 這件事只在 c = 13 斷言：c = 25 時母體 A 有流失，是完整配對的子集 | `checks.md`；`manifest.json` |

### 不能當證據的比較

可以列出數字，但不支持任何主張：

1. `main_table.csv` 中地位是 `not pre-specified, descriptive` 的每一列（93 列），包括：時點差（`A-CUT-*`）、A 的場景等權與任務等權（`A-*-SCENEEQ`、`A-*-TASKEQ`）、依 donor noise seed 拆開的 Peer（`A-*-PEERSEED-*`）、B 逐對 D 的正負號數目與逐任務的 D（`B-*-D-NPAIRS-*`、`B-*-D-TASK-*`）、去掉 split 1 的 S（`S-UNS-*-NOS1`）、既有的任務層級區間（`S-UNS-SAME-MEAN-TASKBOOT`，只用來說明 rollout 重抽的區間不能推廣到其他任務）、running mean 版的 STAC-Single（`S-STAC-RMEAN-*`、`S-RMEAN-*`）與 π0.5 的起點計數（`P-PI05-*`）。
2. K 當作視覺增益或損失；把負的 K 轉成機制，或說成「M7 比 M4 更不依賴當次執行，因為看了影像」。
3. D，或 Matched、Reversed、Shared 的值，當作可以部署的 AUROC，或當作監控器「看見失敗」的證據。它們用真實結局建立人為對照。第一階段 Random Visual Swap 的降幅同樣不能證明模型認出了失敗。
4. 時點差（`A-CUT-*`，兩個時點共同的配對上）：不是事先指定的分析，不用來說「效果隨時間增加」。
5. running mean 版 STAC-Single 的旁表（`safe/stac_rmean/`）：只用來解釋與 SAFE 論文的差距，本文的主結果依規格使用原始分數。
6. 依 noise seed 的分組（A 的「i、j 的 noise seed 相同或不同」、「只用 noise seed 0、2、3、4、5」，以及依 donor noise seed 拆開的 Peer）：noise seed 與任務、收集批次（campaign）綁在一起，所以這些分組混有任務與批次的差異，不是 noise seed 本身的檢驗。
7. 用 c = 1 改選時點；把 c = 25 無法區分的 K 說成 M7 與 M4 相同；把任何不顯著的差說成等效。
8. 把 A 與 B 的數字相加、相減，或換算成幾種資訊各占多少百分比。
9. 把 S 的 rollout 重抽區間當成「換一組任務也成立」的證據；把恆等式當成 Task Prior 的因果占比。

### 查核紀錄

每個工作項目都由另一個 agent 用自己的程式重算（[`05_audit/`](05_audit/)）：

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`v3_foundation.md`](05_audit/v3_foundation.md) | Y1 鎖定資料與基準 | 通過；3 個 minor（在 `v3_fixes.md` 處理） |
| [`v3_safe.md`](05_audit/v3_safe.md) | Y2，項目 S | 通過；4 個 minor 已修正 |
| [`v3_a.md`](05_audit/v3_a.md) | Y3，項目 A | 第一輪 1 個 major（沒有直接估計時點差就說 c = 25 的 R 較大），修正後通過 |
| [`v3_b.md`](05_audit/v3_b.md) | Y4，項目 B | 第一輪 1 個 major（把合併的 D 寫成每一對都為正），修正後通過 |
| [`v3_fixes.md`](05_audit/v3_fixes.md) | Y1–Y4 第一輪查核後的 minor 修正 | 通過；1 個 minor |
| [`v3_sheet.md`](05_audit/v3_sheet.md) | Y5 整合：正式結果表、圖 2、圖 3、摘要、manifest、checks | 第一輪 1 個 major（摘要段用了 B 解讀表第 1 列的結論句），第二輪複核通過；1 個新的 minor |
| [`v3_index.md`](05_audit/v3_index.md) | 結果索引與三份 README 的第三階段部分 | 第一輪 2 個 major（`README.md` 標題項目的措辭），修正後通過 |
| [`v3_final.md`](05_audit/v3_final.md) | 第三階段交付的總檢查（三輪） | 數字、重現與完整性三輪都通過；第三輪留下的進度表措辭問題已於 18:44 修正（未再複核） |
| [`v3_related.md`](05_audit/v3_related.md) | Y6 相關文獻查證（11 篇重新抓取、逐字比對） | 通過；3 個 minor |
| [`v3_assets.md`](05_audit/v3_assets.md) | Y6 數字巨集（3,319 個全部重算）與報告版的三張圖 | 通過；6 個 minor |
| [`v3_report_numbers.md`](05_audit/v3_report_numbers.md) | Y6 報告的數字：巨集、正文手寫數字的來源、附錄與舊版逐段比對 | 兩輪都通過 |
| [`v3_report_exam.md`](05_audit/v3_report_exam.md) | Y6 報告的措辭、結構與版面 | 第一輪 4 個 major（措辭），修正後通過 |
| [`v3_poster.md`](05_audit/v3_poster.md) | Y6 海報的數字、措辭與版面 | 第一輪 2 個 major，修正後通過 |
| [`v3_y6_final.md`](05_audit/v3_y6_final.md) | Y6 查核通過後的手動修改，以及自第二階段結束以來的完整性 | 兩部分都通過；9 個 minor，處理方式見 [`10_final_v3/report_map.md`](10_final_v3/report_map.md) 與 [`10_final_v3/poster_map.md`](10_final_v3/poster_map.md) 的第 8 節 |
| [`v3_progress_bc.md`](05_audit/v3_progress_bc.md) | 第 10 節補充分析的 (b) 進度相近配對與 (c) A 的動作量分數（獨立重算） | 通過；2 個 minor，已在 `10_final_v3/progress.md` 第 9 節更正 |
| [`v3_progress_ad.md`](05_audit/v3_progress_ad.md) | 第 10 節補充分析的 (a) B 的 donor 動作量分箱、(d) 可排除的效果量、正式結果表 `progress_table.csv` 與文件 | 通過；3 個 minor、3 個 nit，已更正 |
| [`v3_progress_report_numbers.md`](05_audit/v3_progress_report_numbers.md) | 第 10 節補充分析放進報告附錄：數字（自寫程式重算 1,284 個巨集）、建置、完整性 | 通過；1 個 minor、3 個 nit，處理方式見 [`10_final_v3/report_map.md`](10_final_v3/report_map.md) 第 9.1 節 |
| [`v3_progress_report_exam.md`](05_audit/v3_progress_report_exam.md) | 第 10 節補充分析放進報告附錄：措辭、規則與版面 | 通過；6 個 minor，處理方式同上（那六處文字修改之後未再複核） |

重跑方式（每個步驟的指令）見 [`../../complementarity/README.md`](../../complementarity/README.md)〈Phase 3 (v3, exploratory)〉與每份 v3 文件最後的重跑一節。

## 第四階段（V4，探索性）：訓練目標與模型架構

**地位：探索性（exploratory）。** 第四階段的兩項實驗是在看過 Mid（c = 25）的移動量分析與影像替換結果之後才提出的追問，重用同一批 rollout，只做 c = 25。設定、檢查與判讀規則寫在 [`../plan/PLAN_1223_V4.md`](../plan/PLAN_1223_V4.md)（2026-12-19 14:28 寫定，早於任何 V4 的數字；它整理自組內 12/19 的「期末研究規劃 V4 精簡版」，那份文件不在這個 repo 中）與它第 8 節的日期紀錄（E2 的改寫與外洩檢查都早於任何 test 分數）。先前各階段的結果、文件與判讀都沒有更動。報告與海報已改成三段講法（為什麼要從同一起點重做、加入影像有沒有幫助、哪些因素可能限制影像的價值），標題是 *What Does Vision Add Beyond Actions?*（[`../report.pdf`](../report.pdf)、[`../poster.pdf`](../poster.pdf)；V3 版本在 [`../archive/`](../archive/README.md)）。

**從這裡開始讀**：[`summary.md`](../../audit/results/final_1223_v4/summary.md)（繁中摘要：主要數字、已完成、暫不判定、只作描述、未完成與不能說的話），以及 [`11_final_v4/README.md`](11_final_v4/README.md)（文件與結果檔的索引）。數字一律依 id 查正式結果表 [`v4_table.csv`](../../audit/results/final_1223_v4/v4_table.csv)（62 個 id，都以 `V4-` 開頭）。

**兩項實驗**（815 個同場景配對；AUROC × 100，方括號是 95% 區間）：

| 實驗 | 做法 | 結果與狀態 | 文件 |
|---|---|---|---|
| E1：訓練目標 | 固定 LSTM（M4、M6、M7），在 BCE 之外加入同起點的 Pairwise Ranking Loss（Hybrid = BCE + 0.5 × RankNet 項）；同任務、不同起點的內部對照（SS-c、ST-c）；任務內置換標籤的控制 | 主要量 I = G(Hybrid) − G(BCE) = +1.0 [−2.8, +5.2]（`V4-E1-I`，G = M7 − M4）、G(Hybrid) 與 M7 本身的變化都**暫不判定**：置換標籤的控制沒有通過差值條件。M4 本身的變化 +0.9 [−2.5, +4.0]（`V4-E1-D4`）無法區分。J 只並列。E1 既不支持也不排除訓練目標是限制 | [`11_final_v4/exp1_ranking.md`](11_final_v4/exp1_ranking.md) |
| E2：模型架構 | 依計畫第 4.2 節的機械規則選定一個外部方法 ReAP（官方程式的改寫，5 折 × 3 個 seed）；Foresight 排除；備案 Gated Fusion 沒有做 | ReAP 71.1 [66.8, 75.1]（`V4-E2-REAP`），高於 50；ReAP − M4 +1.6 [−2.6, +5.6]（`V4-E2-REAPmM4`），無法區分；ReAP − M7 +4.7 [+0.3, +9.2]（`V4-E2-REAPmM7`），高於 0。只能比較整套方法，不能歸因於影像或任何單一因素。外洩檢查（一折一 seed，只作描述）低於 50，原因沒有用重訓檢驗 | [`11_final_v4/exp2.md`](11_final_v4/exp2.md)、[`11_final_v4/external_method.md`](11_final_v4/external_method.md) |

**不能說的話**：不能寫「Vision 無用」，也不能把無法區分寫成相同；控制未通過不是任何方向的證據；E1 與 E2 不合併下結論；V4 不改寫先前任何判讀（詳見 [`summary.md`](../../audit/results/final_1223_v4/summary.md) 第 7 節）。

**尚未做**：組員（C）的三項人工核對（V3 的 NEAR 重建與 (d) 的上界、V4 從逐對檔重算一格與 I；指令與預期值見 `summary.md` 第 6 節）。

### 查核紀錄

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`v4_e1_numbers.md`](05_audit/v4_e1_numbers.md) | E1 數字的獨立重算（選模、OOF 分數、每一列、逐對檔、C5、抽樣、標籤、配對池、判讀） | 通過；minor 與 nit 已依 `exp1_ranking.md` 第 11 節處理 |
| [`v4_e1_code.md`](05_audit/v4_e1_code.md) | E1 程式與流程的逐行查核、自己的重算、突變測試、在正常的 GPU 上重訓 8 個既有模型 | 通過 |
| [`v4_e1_timing_gpu.md`](05_audit/v4_e1_timing_gpu.md) | E1 計時那 12 次訓練的 GPU 核對（重訓後與存檔逐位元相同） | 通過；主流程自己做，沒有另一個 agent 覆核 |
| [`v4_e2.md`](05_audit/v4_e2.md) | E2 的獨立重算、切分、獨立的推論路徑重新評分、程式查核 | 通過；3 個 minor、1 個 nit 已依 `exp2.md` 第 5–7 節處理 |
| [`v4_final.md`](05_audit/v4_final.md) | 報告與海報換成三段講法之後的總檢查 | 第 1 輪不通過：1 個 major（頂層 README 對暫不判定的 I 用了效果動詞）、2 個 minor、2 個 nit；修正後第 2 輪通過（commit `4613e5d`；筆記第 10 節），沒有 blocker 或 major。處理方式見 [`summary.md`](../../audit/results/final_1223_v4/summary.md)「查核後的修正」 |

重跑方式見 [`../../complementarity/README.md`](../../complementarity/README.md)〈Phase 4 (V4, exploratory)〉、`exp1_ranking.md` 第 10 節與 `exp2.md` 第 8 節。

## V4 交件前的診斷（事後，探索性）

**地位：事後（post hoc）的探索性分析。** 這些診斷是在看過 V4 的結果之後，依組內 2026-12-20 的補充文件提出的，只用現有資料（新訓練的只有置換標籤的模型，它們是診斷本身）。計畫與規則寫在 [`../plan/PLAN_1223_V4_DIAG.md`](../plan/PLAN_1223_V4_DIAG.md)（2026-12-20 15:43 寫定，早於任何新數字）與它第 8 節的日期紀錄。**V4 的判定不變**：G(Hybrid)、I、Δ7 仍暫不判定，分析 B 的機制仍暫不判定，E2 的讀法不變；不拿置換標籤的 I 去減真實標籤的 I，也不以其他聚合取代原指標（running max）。V4 定稿的報告與海報封存在 [`../archive/`](../archive/README.md)。

**從這裡開始讀**：一頁摘要 [`diagnostics/summary.md`](../../audit/results/final_1223_v4/diagnostics/summary.md)（新舊結果分列），檢查總表 [`diagnostics/checks.md`](../../audit/results/final_1223_v4/diagnostics/checks.md)，以及索引 [`12_v4_diagnostics/README.md`](12_v4_diagnostics/README.md)。數字依 id 查各軌的結果檔（`VD-` 開頭）；報告用的巨集在 `docs/report/v4d_numbers.tex`。

| 診斷 | 做法 | 結果（只作描述，不改變任何判定） | 文件 |
|---|---|---|---|
| Visual Swap 的配對分解 | 在 V3 的 510 對中加一列 B（保留的 327 對、全部組合），把 A 到 C 的差拆成兩步 | 補充文件的數字全部重現；B − A = −11.6 [−18.6, −5.7]（`VD-SWAP-B-A`），低於 0；C − B = −1.7 [−4.3, +0.6]（`VD-SWAP-C-B`），與 0 無法區分。不是因果分解；組員的人工核對尚未做 | [`12_v4_diagnostics/swap.md`](12_v4_diagnostics/swap.md) |
| E1 的評分聚合 | 既有 E1 模型的逐次風險改用 last、mean、last5（max 是原指標），沒有重訓 | 原本那一組置換的 I：max −7.0、last +1.3、mean −1.8、last5 +0.8（`VD-AGG-PERM-*-I`）。只有一組置換，所以這一步不下標籤 | [`12_v4_diagnostics/aggregation.md`](12_v4_diagnostics/aggregation.md) |
| E1 置換標籤的重複 | 依量到的成本鎖定 N = 50 個 replicate（每個 240 次訓練），r = 0 與 E1 逐位元相同；評估只跑一次 | max 下置換標籤的 I：50 個中負值 37 個，中位數 −2.1，範圍 −9.6 到 +3.9；原控制的四個條件全部成立 17 個。描述用詞：「控制不穩」成立，「偏移重現」與「原單次結果在尾端」不成立，聚合方式只列表 | [`12_v4_diagnostics/permutations.md`](12_v4_diagnostics/permutations.md) 第 5 節 |
| 未訓練模型的參考值 | 與 E1 相同的初始權重，不用標籤、不訓練 | max 下 M4、M7 是 45.7 與 45.7（`VD-INIT-MAX-*`）；沒有 Hybrid 與 λ = 0 之分，不能說明 I | [`12_v4_diagnostics/init_reference.md`](12_v4_diagnostics/init_reference.md) |
| ReAP 的必要驗證 | 程式檢查（附行號）；既有逐次分數的 max、last、mean；seed 0 其餘四折的置換標籤訓練 | 沒有發現與寫定定義不一致的實作；max / last / mean 71.1 / 75.5 / 73.2；置換標籤 fold 1–4 的點估計 43.8、39.9、39.3、36.2，都小於 50（fold 1–3 的區間包含 50），逐折與同折真實標籤模型並列，不合併。一條由程式推得的路徑是可能的，沒有以介入檢驗 | [`12_v4_diagnostics/reap.md`](12_v4_diagnostics/reap.md) |

**報告與海報**：報告附錄 K 放這些診斷（K.1–K.4），正文只在 E1 與 E2 的段落各加一兩句；海報只改與報告一致所必需的文字。報告第二輪與海報的修改經過兩份獨立查核，都通過（0 個 major）；minor 已在 2026-12-21 00:34 修訂。修改清單見 [`diagnostics/summary.md`](../../audit/results/final_1223_v4/diagnostics/summary.md) 第 5 節。

**留給組員**：配對分解表的人工核對；V4 定稿時的三項人工核對仍然有效（[`summary.md`](../../audit/results/final_1223_v4/summary.md) 第 6 節）。

### 查核紀錄

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`v4d_swap.md`](05_audit/v4d_swap.md) | 配對分解 | 通過；1 個 minor、1 個 nit |
| [`v4d_aggregation.md`](05_audit/v4d_aggregation.md) | 評分聚合 | 通過；2 個 minor、2 個 nit |
| [`v4d_perm_code.md`](05_audit/v4d_perm_code.md) | 置換 replicate 的執行程式（啟動 r ≥ 1 之前） | 通過；2 個 minor、3 個 nit |
| [`v4d_init_reference.md`](05_audit/v4d_init_reference.md) | 未訓練模型的參考值 | 第一輪不通過（2 個 major，文件文字）；修正後第二輪通過 |
| [`v4d_reap.md`](05_audit/v4d_reap.md) | ReAP 的程式檢查、聚合與其餘四折 | 第一輪不通過（1 個 major，一句程式事實的文字）；修正後第二輪通過 |
| [`v4d_perm_results.md`](05_audit/v4d_perm_results.md) | 置換 replicate 的單次評估與寫作 | 通過；1 個 minor、3 個 nit |
| [`v4d_report_numbers.md`](05_audit/v4d_report_numbers.md) | 報告第一輪與第二輪修訂、海報的數字 | 第一輪通過；5 個 minor、3 個 nit。第二輪修訂（W2）通過；1 個 minor、3 個 nit |
| [`v4d_report_text.md`](05_audit/v4d_report_text.md) | 報告第一輪與第二輪修訂、海報的用詞與規則 | 第一輪不通過（1 個 major）；修正後第二輪通過。第二輪修訂（W2）通過；7 個 minor、5 個 nit |
| [`v4d_final.md`](05_audit/v4d_final.md) | 整個診斷回合的最終查核（既有檔案未變動、封存檔、重建、交付項目、各文件數字一致、私人資訊） | 通過；2 個 minor（已處理）、4 個 nit |

重跑方式見 [`12_v4_diagnostics/README.md`](12_v4_diagnostics/README.md)〈重跑〉與 [`../../complementarity/README.md`](../../complementarity/README.md)〈Phase 4 (V4, exploratory)〉。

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
| `10_final_v3/` | 第三階段（v3，探索性）：S、A、B 與基準的文件和索引（從 `10_final_v3/README.md` 開始讀；結果檔在 `audit/results/final_1223_v3/`） |
| `11_final_v4/` | 第四階段（V4，探索性）：E1、E2 的文件和索引（從 `audit/results/final_1223_v4/summary.md` 與 `11_final_v4/README.md` 開始讀；結果檔在 `audit/results/final_1223_v4/`） |
| `12_v4_diagnostics/` | V4 交件前的診斷（事後，探索性）：配對分解、評分聚合、置換標籤的重複、未訓練模型的參考值、ReAP 的驗證（從 `audit/results/final_1223_v4/diagnostics/summary.md` 與 `12_v4_diagnostics/README.md` 開始讀；結果檔在 `audit/results/final_1223_v4/diagnostics/`；查核紀錄是 `05_audit/v4d_*.md`） |
| `13_gated_fusion/` | Gated Fusion 補充實驗（凍結後追加，探索性）：GF4、GF6、GF7 三組 gate 模型（從 `complementarity/results/gated_fusion/summary_zh.md` 與 `13_gated_fusion/README.md` 開始讀；結果檔在 `complementarity/results/gated_fusion/`；查核紀錄是 `05_audit/gf_*.md`） |
| `14_gf_learning/` | 訓練輪次與資料量的補充實驗（RQ4，追加的探索性訓練診斷）：GF4、GF6、GF7 跑滿 100 輪的四種選模規則、GF4 與 GF7 的資料量曲線、五組置換標籤的對照（從 `complementarity/results/gf_learning_v1/summary_zh.md` 與 `14_gf_learning/README.md` 開始讀；結果檔在 `complementarity/results/gf_learning_v1/`；查核紀錄是 `05_audit/gfl_*.md`） |

## Gated Fusion 補充實驗（凍結後追加，探索性）

**地位：凍結後追加的探索性補充。** 本實驗在 V4 的凍結時間（12/21 18:00）之後才開始，是 RQ4 的補充；設定、比較、負對照與讀法寫在 [`../plan/PLAN_GATED_FUSION.md`](../plan/PLAN_GATED_FUSION.md)（2026-12-21 21:48 寫定，早於任何程式與數字）與它第 11 節的執行紀錄。**它不改變先前任何數字或結論**：V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不變，也不與 E1、E2 合併下結論。

**從這裡開始讀**：一頁摘要 [`summary_zh.md`](../../complementarity/results/gated_fusion/summary_zh.md)、說明文件 [`13_gated_fusion/README.md`](13_gated_fusion/README.md)、結果表 [`tables_zh.md`](../../complementarity/results/gated_fusion/tables_zh.md)（結果檔都在 `complementarity/results/gated_fusion/`）。

**做法**：三組 LSTM 監控器在 c = 25 各自從頭訓練，兩個影像投影各乘上由動作與手臂狀態決定的 sigmoid gate；GF4 沒有影像，GF6 兩欄都放初始畫面，GF7 放初始畫面與當下畫面。5 折 × 3 seeds × 4 格設定 × 3 種標籤（true、perm、bern）= 540 次訓練，全部在同一個 GPU 型號（RTX 4090）上完成；正式評估只執行一次（2026-12-21 22:51）。

**主要數字**（本節 AUROC 與差值都 ×100；815 對、151 個場景、10 個任務；方括號是 95% 區間）：GF4 71.9 [67.4, 76.0]、GF6 63.8 [59.5, 68.2]、GF7 68.6 [63.9, 73.0]。

| 代號 | 比較 | 差值 | 負對照（perm） | 判讀 |
|---|---|---|---|---|
| C1（主比較） | GF7 − GF6 | 4.8 [0.4, 8.7] | 成立 | 高於 |
| C2（探索性） | GF7 − GF4 | -3.3 [-7.3, 0.6] | 成立 | 無法區分 |
| C3（探索性） | GF6 − GF4 | -8.0 [-12.0, -3.9] | 成立 | 低於 |
| D1–D5 | 與第一階段的 M4、M6、M7 | 見 [`tables_zh.md`](../../complementarity/results/gated_fusion/tables_zh.md) 表 2 | — | 僅描述 |

C1 為「高於」只支持：在這個 gate 模型下，更新影像比重複初始影像更有幫助；C2 無法區分，所以不能說有影像的版本勝過無影像的 GF4。perm 只有一組標籤，C1 的 perm 差值是 4.5 [-0.3, 9.3]，負對照成立的份量有限。

### 查核紀錄

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`gf_code_train.md`](05_audit/gf_code_train.md) | 訓練端程式（`comp/gf.py`、`gf_tests.py`、`gf_run.py`、`gf_driver.sh`） | 第一輪不通過（1 個 major：測試 2b 沒有走訓練實際使用的欄位對應；程式本身正確）；修正後第二輪通過 |
| [`gf_code_eval.md`](05_audit/gf_code_eval.md) | 評估端程式（`gf_eval.py`、`fetch_gf.sh`） | 第一輪不通過（1 個 major：備援模式 `--allow-incomplete` 的判讀；正式模式正確）；修正後第二輪通過 |
| [`gf_results.md`](05_audit/gf_results.md) | 結果的獨立重算（計畫第 5 節步驟 7） | 通過（0 個 major、0 個 minor、2 個 nit）：OOF 分數、配對值與兩張結果表逐位元相同，判讀相同 |
| [`gf_final.md`](05_audit/gf_final.md) | 結果文字、報告附錄 L 與海報的一句 | 通過（0 個 major、5 個 minor、6 個 nit）：數字與判讀都相符；minor 是紀錄的缺漏，已補上 |

重跑方式見 [`../../complementarity/results/gated_fusion/README.md`](../../complementarity/results/gated_fusion/README.md) 與 [`../../complementarity/README.md`](../../complementarity/README.md)〈Gated fusion supplement〉。

## 訓練輪次與資料量的補充實驗（RQ4，追加的探索性訓練診斷）

**地位：追加的探索性訓練診斷。** 本實驗在所有先前結果（含 Gated Fusion 補充實驗 `gf25_v1`）都已看過之後才提出，是 RQ4 的追加；設定、比較、負對照與讀法寫在 [`../plan/PLAN_GF_LEARNING.md`](../plan/PLAN_GF_LEARNING.md)（2026-12-22 13:46 寫定，早於任何程式與數字）與它第 13 節的執行紀錄。沿用同一批 rollout 與 test 場景，沒有獨立的新測試集。**它不改變先前任何數字或結論**：V4 的判定與 `gf25_v1` 的判定都不變。

**從這裡開始讀**：一頁摘要 [`summary_zh.md`](../../complementarity/results/gf_learning_v1/summary_zh.md)、說明文件 [`14_gf_learning/README.md`](14_gf_learning/README.md)、結果資料夾的說明 [`README.md`](../../complementarity/results/gf_learning_v1/README.md)（結果檔都在 `complementarity/results/gf_learning_v1/`；正式評估原本寫出的 `tables_zh.md` 在表 3、表 4 有 4 格印成置換第 0 組的值，已用 `--tables-only` 從同樣的 csv 重寫、更正（沒有第二次評估），原本的檔案保留在 `superseded_tables/`，見結果資料夾 README「tables_zh.md 的更正」）。

**做法**：GF4、GF6、GF7 三組 gate 模型在 c = 25 關掉提前停止、固定訓練 100 輪，同一次訓練依四種規則各取一份權重（A10 重現原本的 patience 10；A100；A-rank；U700）。A 問訓練輪次（100% 資料），B 問資料量（GF4、GF7 用每折 25%、50%、75%、100% 的訓練場景）；GF4、GF7 在 25% 與 100% 另有置換標籤的對照（第 0 組判定，第 1–4 組重複）。共 2,460 次訓練（K1 540、K2 240、K3 720、K4 960），全部在 server D 的同一張 RTX 4090 上完成（結果檔記錄型號；「同一張」的出處是 server 上 run 目錄的 driver log：整個 run 只有一次 `driver start`、一個 `CUDA_VISIBLE_DEVICES` 值）；正式評估 2026-12-22 17:12 只執行一次，四批全部納入。

**主要數字**（×100；815 對、151 個場景、10 個任務；方括號是 95% 區間）：

| 代號 | 比較 | 差值 | 負對照（置換第 0 組） | 判讀 |
|---|---|---|---|---|
| **A-DD（A 的主要讀法）** | (GF7 − GF4)，A100 減 A10，100% | 0.4 [-0.4, 1.3] | 成立；對照不穩定（五組中 3 組不符合） | 無法區分 |
| A-OWN7 | GF7 的 A100 − A10 | 0.0 [0.0, 0.0] | 成立；對照不穩定（2 組） | 無法區分 |
| A-OWN4 | GF4 的 A100 − A10 | -0.4 [-1.3, 0.4] | 成立；對照不穩定（3 組） | 無法區分 |
| **B-DD（B 的主要讀法）** | (GF7 − GF4)，100% 減 25% | 0.0 [-4.8, 4.9] | 成立；對照不穩定（3 組） | 無法區分 |
| B-OWN7、B-OWN4 | GF7、GF4 各自的 100% − 25% | 7.2 [3.4, 10.9]、7.2 [3.6, 10.9] | — | 僅描述 |

A-D10 -3.3 [-7.3, 0.6]、A-D100 -2.8 [-6.8, 1.0]、B-D25 -2.9 [-7.5, 1.7] 的讀法也都是無法區分（A-D10、A-D100 加註「對照不穩定」，各有 3 組置換不符合條件；B-D25 沒有註記）。GF7 的 A10 與 A100 在每個 (fold, seed) 都選到同一份權重，所以 A-DD 的點估計全部來自 GF4 的變化，不是影像模型的進步。結論限於測過的設定（100 輪、這 4 格設定、這個 gate 模型、每折 25%–100% 的訓練場景、SmolVLA、第 250 步），不外推到更多資料。

### 查核紀錄

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`gfl_code_train.md`](05_audit/gfl_code_train.md) | 訓練端程式（`comp/gfl.py`、`gf_learning.py`、`gf_learning_tests.py`、`gf_learning_driver.sh`） | 第一輪不通過（3 個 major，都是測試缺口；程式本身正確）；修正後第二輪通過 |
| [`gfl_code_eval.md`](05_audit/gfl_code_eval.md) | 評估端程式（`gf_learning_eval.py`、`gf_learning_figs.py`、`fetch_gf_learning.sh`） | 第一輪不通過（1 個 major：單次評估的防護）；修正後第二輪通過，留下 2 個已知的測試缺口（不是程式錯誤） |
| [`gfl_results.md`](05_audit/gfl_results.md) | 結果的獨立重算（計畫第 6 節第 7 步） | 第一輪未通過（1 個 major：`tables_zh.md` 有 4 格印成置換對照列的值；其餘每一個結果檔都與重算一致）；寫表函式修正、只重寫這一個檔（沒有第二次評估）後，第二輪通過（0 個 major、1 個 minor、4 個 nit） |
| [`gfl_final_numbers.md`](05_audit/gfl_final_numbers.md) | 新結果寫進報告、海報、結果文件與繁中整理稿更新版之後：數字與編譯 | 第一輪未通過（2 個 major：附錄一句關於大檔的敘述已不成立；本檔一句仍說 `tables_zh.md` 寫錯）；已修正 |
| [`gfl_final_text.md`](05_audit/gfl_final_text.md) | 同上：判讀、用語與四份文件之間的一致性 | 第一輪未通過（1 個 major：A-DD、B-DD 有幾處沒有與兩組各自的變化並列）；已修正 |
| [`gfl_final_round2.md`](05_audit/gfl_final_round2.md) | 上面兩份查核的第二輪 | 通過（0 major，2 minor） |
| [`gfl_swap.md`](05_audit/gfl_swap.md) | 草稿換到交付路徑之後的獨立檢查 | 換稿本身正確；第一輪另找到 1 個 major（報告摘要與第 7 節的 A-DD、B-DD 旁沒有「對照不穩定」的註記），已補上並重建。第二輪確認第一輪的問題都已解決，另找到 1 個 major（`summary_zh.md` 三處讀法旁沒有「對照不穩定」），已補上（`210862d`）。第三輪（`346c93f`）確認已補好，另找到同一類的 1 個 major（`14_gf_learning/README.md` 一句 A-OWN4 的讀法旁缺註記），已補上。第四輪通過（0 major、1 minor、4 nit） |
| [`rq4_report_text.md`](05_audit/rq4_report_text.md)、[`rq4_report_numbers.md`](05_audit/rq4_report_numbers.md) | 四題改寫的英文報告草稿（新實驗結果寫入之前） | 文字第一輪未通過（1 個 major），修正後通過；數字與編譯兩輪都通過 |
| [`rq4_poster.md`](05_audit/rq4_poster.md)、[`rq4_poster_pptx.md`](05_audit/rq4_poster_pptx.md) | A0 海報的 LaTeX 版與 PowerPoint 版（PowerPoint 版只有結構檢查，沒有實際開啟） | LaTeX 版第一輪未通過（3 個 major），修正後通過；PowerPoint 版兩輪都通過 |

重跑方式見 [`../../complementarity/results/gf_learning_v1/README.md`](../../complementarity/results/gf_learning_v1/README.md) 與 [`../../complementarity/README.md`](../../complementarity/README.md)〈Training-length and data-amount supplement〉。
