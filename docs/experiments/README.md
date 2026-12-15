# 實驗結果索引（第五部分：監控器互補性與持續影像）

先讀這一頁。規則與判讀方式見 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)（含文末兩條更動紀錄），進度見 [`../progress/STATUS.md`](../progress/STATUS.md)。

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

## 目錄

| 目錄 | 內容 |
|---|---|
| `00_foundation/` | 配對與 bootstrap 程式（W0）、RQ1 重現、校準分數（W1）、LaTeX 工具鏈 |
| `01_rendering/` | 影像還原試跑與對齊檢查、全量還原、影像編碼器 |
| `02_rq2/` | RQ2 結果、代表案例 |
| `03_rq3/` | RQ3 訓練流程與不含影像的組別、影像組別與 ΔVision |
| `04_controls/` | Positive Control |
| `05_audit/` | 各工作項目的獨立查核 |
