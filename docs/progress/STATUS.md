# 進度看板

第一階段：計畫 [`../plan/PLAN.md`](../plan/PLAN.md)，判讀規則 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)。
第二階段（12/16 起，What Does Vision Add Beyond Actions?）：計畫 [`../plan/PLAN_1223.md`](../plan/PLAN_1223.md)，事前約定 [`../plan/PREREGISTRATION_ADDENDUM.md`](../plan/PREREGISTRATION_ADDENDUM.md)。

第四階段（V4，12/19 起，訓練目標與模型架構的兩項追加實驗）：計畫 [`../plan/PLAN_1223_V4.md`](../plan/PLAN_1223_V4.md)。

Gated Fusion 補充實驗（12/21 起，凍結後追加的探索性補充）：計畫 [`../plan/PLAN_GATED_FUSION.md`](../plan/PLAN_GATED_FUSION.md)。

訓練輪次與資料量的補充實驗、四題報告與 A0 海報（12/22 起，追加的探索性訓練診斷）：計畫 [`../plan/PLAN_GF_LEARNING.md`](../plan/PLAN_GF_LEARNING.md)。

最後更新：2026-12-22 19:18

| 編號 | 工作 | 狀態 | 結果文件 |
|---|---|---|---|
| — | 資料盤點、計畫、預先約定 | 完成 | `docs/plan/` |
| W0 | 配對與 bootstrap 程式、重現 RQ1 | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W1 | 校準分數（驗證部分） | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W2a | 影像還原試跑與對齊檢查（50 個場景） | 完成，已獨立驗證（修正一次） | `docs/experiments/01_rendering/` |
| W2b | 全量影像還原 | 完成，已檢查 | `docs/experiments/01_rendering/` |
| W4 | 影像特徵 | 完成，已檢查 | `docs/experiments/01_rendering/` |
| W3 | RQ2 錯誤重疊、Oracle、Score Fusion | 完成，已獨立驗證 | `docs/experiments/02_rq2/` |
| W5a | RQ3 訓練流程與 M1、M2、M4 | 完成，已獨立驗證；Negative Control 標準已修訂 | `docs/experiments/03_rq3/` |
| W5b | RQ3 影像組別、Visual Swap、延遲 | 完成，已獨立驗證 | `docs/experiments/03_rq3/` |
| W6 | Positive Control | 完成，已獨立驗證（修正一次） | `docs/experiments/04_controls/` |
| W7 | 獨立稽核 | 完成：最終稽核通過（無重大問題） | `docs/experiments/05_audit/` |
| W8 | 報告、海報、README | 完成，已稽核 | `docs/report/`、`docs/poster/` |
| X0 | 第二階段：追加分析的規則寫定 | 完成（早於任何新數字） | `docs/plan/PREREGISTRATION_ADDENDUM.md` |
| X1 | 第一批：三種配對下的 M4、M6、M7，D，初始風險檢查 | 完成，已獨立驗證 | `docs/experiments/06_pairing/` |
| X2a | 第二批準備：時間順序查核、One-Update 程式、試跑 | 完成，已獨立驗證 | `docs/experiments/07_one_update/` |
| X2b | 第二批：完整訓練與主要新增比較 ΔUpdate | 完成，已獨立驗證；打亂標籤檢查未通過，ΔUpdate 依約定「暫不判定」；排查完成，不是成敗標籤外洩 | `docs/experiments/07_one_update/` |
| X3 | 選做一項：π0.5 重現（盤點後四個條件都成立） | 完成，已獨立驗證 | `docs/experiments/08_second_policy/` |
| X4 | 稽核、結果索引、報告與海報更新 | 完成，已獨立驗證（總稽核三輪） | `docs/experiments/09_phase2_summary/`、`docs/report.pdf`、`docs/poster.pdf` |
| Y0 | 第三階段（v3）：計畫與規則寫定 | 完成（早於任何新數字） | `docs/plan/PLAN_1223_V3.md` |
| Y1 | 鎖定資料與基準：重現既有數字，盤點分數、checkpoint、影像特徵 | 完成，已獨立驗證 | `audit/results/final_1223_v3/foundation/` |
| Y2 | S：SAFE 與 STAC-Single 的逐 split、逐任務分解（限時兩小時） | 完成，已獨立驗證 | `audit/results/final_1223_v3/safe_by_task.csv` |
| Y3 | A：Cross-seed Score Replacement | 完成，已獨立驗證 | `audit/results/final_1223_v3/A/` |
| Y4 | B：Outcome-controlled Visual Swap | 完成，已獨立驗證 | `audit/results/final_1223_v3/B/` |
| Y5 | 整合：正式結果表、三張主圖、繁中摘要、結果索引、總檢查 | 完成，已獨立驗證 | `audit/results/final_1223_v3/` |
| Y6 | 報告與海報依 v3 的三個研究問題改寫 | 完成，已獨立驗證 | `docs/experiments/10_final_v3/` |
| Y7 | v3 之後的補充分析（計畫第 10 節；not pre-specified，只作描述）：進度相近配對、B 的 donor 動作量分箱、A 的動作量分數、可排除的增益；放進報告附錄 | 完成，已獨立驗證（計算與報告各兩份查核）；組員的人工核對尚未做 | `docs/experiments/10_final_v3/progress.md`、`audit/results/final_1223_v3/progress/` |
| Z0 | 第四階段（V4）：計畫與規則寫定 | 完成（早於任何新數字；兩個 agent 審查後修正） | `docs/plan/PLAN_1223_V4.md` |
| Z1 | E1：BCE 加同起點 Ranking Loss（c = 25；M4、M6、M7；同任務對照；置換標籤） | 完成，兩份獨立查核通過。主要量 I = +1.0 [−2.8, +5.2]，依事先寫定的規則「暫不判定」（置換標籤的差值條件未成立） | [`exp1_ranking.md`](../experiments/11_final_v4/exp1_ranking.md)、`audit/results/final_1223_v4/e1/` |
| Z2 | E2：外部方法（ReAP 限時試跑；不可行則做備案 Gated Fusion） | 完成，獨立查核通過。依計畫第 4.2 節選定 ReAP（官方程式的改寫，5 折 × 3 個 seed）；ReAP − M4 = +1.6 [−2.6, +5.6]，無法區分；ReAP − M7 = +4.7 [+0.3, +9.2]，高於 0；只能比較整套方法，差額不能歸因於影像或任何單一因素。備案沒有做。外洩檢查（只作描述）低於 50，事後的 episode 長度描述沒有支持也沒有排除那個解釋，原因未知 | [`exp2.md`](../experiments/11_final_v4/exp2.md)、[`external_method.md`](../experiments/11_final_v4/external_method.md)、`audit/results/final_1223_v4/e2/` |
| Z3 | V4 整合：正式結果表、主圖、繁中摘要 | 完成。正式結果表 62 個 id；主圖 `fig_v4_e1` 與報告附錄 J 的 `fig_v4_added`；繁中摘要列出已完成、暫不判定、只作描述與未完成的項目（摘要中的 96 個數字以程式與正式結果表比對，全部相同） | [`summary.md`](../../audit/results/final_1223_v4/summary.md)、[`v4_table.csv`](../../audit/results/final_1223_v4/v4_table.csv)、`audit/results/final_1223_v4/figures/` |
| Z4 | 報告與海報依 V4 的三段講法更新 | 完成。報告 29 頁、正文到第 7 頁；海報 A0 一頁；草稿經兩輪查核（數字與規則、讀法與比例、版面）後取代 `main.tex` 與 `poster.tex`；V3 的 PDF 存在 `docs/archive/`。換版之後的總檢查 [`v4_final.md`](../experiments/05_audit/v4_final.md) 第 1 輪找到 1 個 major（頂層 README 的措辭）、2 個 minor、2 個 nit，修正後第 2 輪通過（見 `summary.md`「查核後的修正」與筆記第 10 節）；三段的比例只算正文時 Stage 3 比 Stage 2 長，由組員決定是否接受 | [`docs/report.pdf`](../report.pdf)、[`docs/poster.pdf`](../poster.pdf)、[`docs/archive/`](../archive/README.md) |
| D0 | V4 交件前的診斷（事後、探索性）：計畫與執行前設定 | 完成（早於任何新數字）。原 V4 的判定不因診斷而改變 | [`PLAN_1223_V4_DIAG.md`](../plan/PLAN_1223_V4_DIAG.md)、[`prereg.md`](../../audit/results/final_1223_v4/diagnostics/prereg.md) |
| D1 | Visual Swap 的配對分解（核對組內補充文件第 2 節） | 完成，獨立查核通過。A +22.6、B +11.0、C +9.3；B − A = −11.6 [−18.6, −5.7]；C − B = −1.7 [−4.3, +0.6]；改用正式的重抽結論相同。組員的人工核對仍未做 | [`swap.md`](../experiments/12_v4_diagnostics/swap.md)、[`swap_decomposition.csv`](../../audit/results/final_1223_v4/diagnostics/swap_decomposition.csv) |
| D2 | E1 的評分聚合（max、last、mean、last5；沿用既有模型） | 完成，獨立查核通過。只有原本那一組置換，只作描述（原本那一組置換的 I：max −7.0、last +1.3、mean −1.8、last5 +0.8）；聚合方式的標籤在 D3 依事先寫定的規則決定：只列表（「對聚合方式敏感」與「各種聚合都有偏移」都不成立） | [`aggregation.md`](../experiments/12_v4_diagnostics/aggregation.md)、[`aggregation.csv`](../../audit/results/final_1223_v4/diagnostics/aggregation.csv) |
| D3 | E1 的置換標籤重複（N = 50，固定設定） | 完成，獨立查核通過（[`v4d_perm_results.md`](../experiments/05_audit/v4d_perm_results.md)）。r = 0 與 E1 的 240 個模型逐位元相同；N 依量到的成本鎖定為 50，k = 50；評估只跑一次（12/20 23:39）。max 下置換標籤的 I：50 個中負值 37 個，中位數 −2.1，範圍 −9.6 到 +3.9；原控制的四個條件全部成立 17 個。描述用詞：控制不穩成立，偏移重現與原單次結果在尾端不成立，聚合方式只列表。只描述控制的行為，V4 的判定不變 | [`permutations.md`](../experiments/12_v4_diagnostics/permutations.md) |
| D4 | 未訓練模型的參考值（計畫第 4.7 節） | 完成，獨立查核通過。只作描述；不能說明 I 的偏移 | [`init_reference.md`](../experiments/12_v4_diagnostics/init_reference.md)、[`init_reference.csv`](../../audit/results/final_1223_v4/diagnostics/init_reference.csv) |
| D5 | ReAP 的必要驗證（程式檢查、max 與 last；seed 0 其餘四折的置換） | 完成，獨立查核第 2 輪通過（[`v4d_reap.md`](../experiments/05_audit/v4d_reap.md)；第 1 輪的 major 是一句程式事實的文字，已更正）。沒有發現與寫定定義不一致的實作；max / last / mean 71.1 / 75.5 / 73.2。置換標籤 fold 1–4（seed 0）的點估計 43.8、39.9、39.3、36.2，fold 1–3 的區間包含 50；逐折描述，不合併。由程式推得的路徑是可能的，沒有以介入檢驗 | [`reap.md`](../experiments/12_v4_diagnostics/reap.md)、`audit/results/final_1223_v4/diagnostics/reap/` |
| D6 | 報告修訂（摘要、控制狀態、未通過結果的附錄表、事後診斷的附錄 K） | 完成。第一輪（`d9caa70`）兩份查核後修正，第 2 輪通過。第二輪（`a77dcd7`）加入 D3、D5 的結果（附錄 K.3、K.4，正文 E1、E2 各一兩句）；現在 35 頁，正文到第 7 頁。海報（`cb01c43`）只改與報告一致所必需的文字。第二輪與海報經過兩份獨立查核，都通過（`41bc3ee`、`7e92854`，0 個 major）；minor 在 12/21 00:34 修訂（只改文字，判定不變）。V4 定稿的 PDF 存在 `docs/archive/`；摘要與檢查總表見 [`diagnostics/summary.md`](../../audit/results/final_1223_v4/diagnostics/summary.md)、[`checks.md`](../../audit/results/final_1223_v4/diagnostics/checks.md) | [`docs/report.pdf`](../report.pdf)、[`docs/poster.pdf`](../poster.pdf)、[`v4d_report_text.md`](../experiments/05_audit/v4d_report_text.md)、[`v4d_report_numbers.md`](../experiments/05_audit/v4d_report_numbers.md) |
| G0 | Gated Fusion 補充實驗（凍結後追加的探索性補充）：計畫與規則寫定 | 完成（12/21 21:48，早於任何程式與數字；V4 凍結之後才開始） | [`PLAN_GATED_FUSION.md`](../plan/PLAN_GATED_FUSION.md) |
| G1 | 訓練端與評估端程式、單元測試、開工前檢查、試跑、兩邊的獨立程式查核 | 完成。兩邊第一輪都未通過（訓練端：測試 2b 的缺口；評估端：備援模式的判讀），修正後第二輪通過 | [`gf_code_train.md`](../experiments/05_audit/gf_code_train.md)、[`gf_code_eval.md`](../experiments/05_audit/gf_code_eval.md) |
| G2 | 正式訓練 `gf25_v1`（GF4、GF6、GF7；5 折 × 3 seeds × 4 格 × true、perm、bern） | 完成：540 / 540 次，server D 的 RTX 4090，同一份程式（`fc11153`），沒有重啟、沒有錯誤 | `complementarity/results/gated_fusion/fits.csv` |
| G3 | 單次正式評估與結果文件 | 評估完成（12/21 22:51，只執行一次）。負對照（perm）在 C1、C2、C3 都成立；C1 GF7 − GF6 = 4.8 [0.4, 8.7]，高於；C2 GF7 − GF4 = -3.3 [-7.3, 0.6]，無法區分；C3 GF6 − GF4 = -8.0 [-12.0, -3.9]，低於；D1–D5 僅描述。凍結後追加的探索性補充，先前的數字與結論不變。結果的獨立重算通過（[`gf_results.md`](../experiments/05_audit/gf_results.md)，0 個 major、0 個 minor）；結果文字、報告附錄 L 與海報一句的查核通過（[`gf_final.md`](../experiments/05_audit/gf_final.md)，0 個 major、5 個 minor，已處理）。報告與海報已更新（`2040bdf`，早於結果查核三分鐘提交，見計畫第 11 節） | [`summary_zh.md`](../../complementarity/results/gated_fusion/summary_zh.md)、[`13_gated_fusion/README.md`](../experiments/13_gated_fusion/README.md) |
| L0 | 訓練輪次（A）與資料量（B）補充實驗、四題報告、A0 海報：計畫與規則寫定 | 完成（12/22 13:46，早於任何程式與數字；`6e9746a`） | [`PLAN_GF_LEARNING.md`](../plan/PLAN_GF_LEARNING.md) |
| L1 | A、B 的訓練端與評估端程式、測試、試跑、兩邊的獨立查核 | 完成。兩邊第一輪都未通過（訓練端：3 項測試沒涵蓋到的缺口，程式本身沒錯；評估端：未完成時的評估可重複執行），修正後第二輪都通過。評估端還有 2 項已知的測試缺口，不影響數字 | [`gfl_code_train.md`](../experiments/05_audit/gfl_code_train.md)、[`gfl_code_eval.md`](../experiments/05_audit/gfl_code_eval.md) |
| L2 | 正式訓練 `gf_learning_v1`（K1 540、K2 240、K3 720、K4 960；每次 100 輪） | 完成：2,460 / 2,460 次，四批都整批完成（12/22 14:58–17:01，server D 的 RTX 4090，5 個 worker，沒有重啟）；訓練期間沒有讀過 test 表現 | |
| L3 | 單次正式評估、獨立重算、結果文件與圖 | 完成。評估 12/22 17:12，只執行一次，四批都納入。8 項判讀比較都是「無法區分」，負對照都成立，7 項加註「對照不穩定」（只有 25% 資料的 GF7 − GF4 沒有註記）；A-DD = +0.4 [−0.4, +1.3]（GF7 自己的變化 0.0 [0.0, 0.0]、GF4 −0.4 [−1.3, +0.4]），B-DD = +0.0 [−4.8, +4.9]（GF7 +7.2、GF4 +7.2，僅描述），兩項都無法區分，都加註「對照不穩定」。獨立重算第一輪找到 `tables_zh.md` 4 格印成對照組的數值（其餘全部一致）；只重寫那一份表（沒有第二次評估），第二輪通過 | [`summary_zh.md`](../../complementarity/results/gf_learning_v1/summary_zh.md)、[`14_gf_learning/README.md`](../experiments/14_gf_learning/README.md)、[`gfl_results.md`](../experiments/05_audit/gfl_results.md) |
| L4 | 整理稿數字清單、英文報告依四個研究問題改寫 | 完成並已換成正式的 `docs/report/main.tex`、`docs/report.pdf`（49 頁，正文到第 8 頁）。草稿階段的檔名是 `main_rq4.tex` | [`ledger_A.md`](../experiments/15_four_questions/ledger_A.md)、[`ledger_B.md`](../experiments/15_four_questions/ledger_B.md)、[`report_map.md`](../experiments/15_four_questions/report_map.md)、[`rq4_report_text.md`](../experiments/05_audit/rq4_report_text.md)、[`rq4_report_numbers.md`](../experiments/05_audit/rq4_report_numbers.md) |
| L5 | 海報重做：內容檔、LaTeX 版；PowerPoint 版 | LaTeX 版完成（`docs/poster/poster.tex`、`docs/poster.pdf`，A0 直式）。PowerPoint 版 `docs/poster.pptx` 完成但只做過結構檢查：本機沒有能開啟的程式，**尚未實際開啟，`docs/poster_from_pptx.pdf` 與 PowerPoint 版的預覽圖沒有產生**（留給組員用 PowerPoint 匯出）。LaTeX 版另有整頁預覽與兩張局部放大圖 | [`poster/README.md`](../poster/README.md)、[`rq4_poster.md`](../experiments/05_audit/rq4_poster.md)、[`rq4_poster_pptx.md`](../experiments/05_audit/rq4_poster_pptx.md) |
| L6 | 繁中整理稿更新版、換稿、總查核、`HANDOFF_STATUS.md` | 完成：[`研究報告整理_更新版.md`](../研究報告整理_更新版.md)；草稿已換到交付路徑；總查核與換稿後三輪檢查找到的問題都已修正（第二輪的 1 項 major 在 `summary_zh.md`，第三輪的 1 項在 `14_gf_learning/README.md`，都是讀法旁邊缺「對照不穩定」）；**第四輪通過**（`68f4e42`）；狀態檔寫定並經過兩次逐句核對 | [`HANDOFF_STATUS.md`](../HANDOFF_STATUS.md)、[`gfl_final_round2.md`](../experiments/05_audit/gfl_final_round2.md)、[`gfl_swap.md`](../experiments/05_audit/gfl_swap.md) |

## 紀錄

- 2026-12-15：盤點資料。逐筆分數、checkpoint、Action Chunks、Proprioception 都在；沒有 RGB，需由 simulator state 還原。計畫與預先約定定稿，開始執行 W0、W1、W2a。
- 2026-12-16 00:40：第一階段四項完成。
  - W0：新程式重算 RQ1 的 Same-scene 表，318 個數值與已發表的表最大差 9.7e-17，配對數 1,190／188／10 與 815／151／10 完全相同。另一個 agent 用獨立程式重算後確認。產出配對清單與逐對判斷表（`complementarity/results/00_foundation/`）。
  - W1：五折 × 三個 seed 的 ActProbe、SAFE-MLP、SAFE-LSTM 對 3,000 筆 episode 全部重新計分。測試折分數與既有快取的差不超過 1e-5，沒有任何一對的判斷改變。每折的校準集在主時點有 480 筆，次要時點最少 309 筆。
  - 影像編碼器：取得預先約定的 DINOv3 ViT-B/16。作者的 Hugging Face repo 需要審核，沒有繞過；改由 timm 官方 repo 下載相同權重（同樣適用 DINOv3 License，無審核關卡）。不需改用 DINOv2。單次 Policy Call（兩張影像）編碼延遲中位數 9.2 ms（RTX 3090）。
  - LaTeX：以 tectonic 在本機重建未修改的報告與海報，與現有 PDF 逐頁相同。
  - 注意事項：原始 `campaign2` 目錄含有故障 GPU 產生的 episode，一律只讀 `campaign1_valid` 與 `campaign2_valid`。
  - 接著平行進行 W3（RQ2）與 W5a（RQ3 訓練流程），W2a 影像還原試跑仍在進行。
- 2026-12-16 01:15：第二階段完成，影像還原試跑通過。
  - **W3（RQ2）主要結果**：ΔFusion（STAC-Single + SAFE-LSTM 對 STAC-Single，主時點）= −0.006，95% CI [−0.026, 0.012]，97.5% CI [−0.029, 0.014]。依預先約定，結論是「增益有限（小於 δ = 0.03）」。
    - 兩個監控器的分歧率 0.386，高於 SAFE-LSTM 換 seed 的分歧率 0.294，差 0.091 [0.063, 0.123]，所以它們確實答對不同的案例。
    - 但錯誤是正相關的（phi 0.20 [0.15, 0.26]），Oracle 0.785 低於獨立假設下的 0.834。融合修正 31.7 對、弄錯 38.0 對，互相抵消。
    - 次要時點 ΔFusion = +0.016 [−0.002, 0.033]，證據不足。
    - 文件：`docs/experiments/02_rq2/results.md`。
  - **W5a（RQ3 不含影像的組別）**：主時點 M1 0.585、M2 0.568、M4 0.588，都不高於 STAC-Single 的 0.607。完整 Action Chunk 沒有勝過簡化的動作統計。這些是次要比較。文件：`docs/experiments/03_rq3/pipeline_and_no_vision.md`。
  - **Negative Control 修訂**：M4 打亂標籤後得到 0.471 [0.442, 0.498]，略低於 0.5。原因與修訂內容寫在預先約定的更動紀錄 1，修訂時間早於任何含影像組別的訓練。
  - **W2a 影像還原**：Policy 看到的畫面不是任何一個記錄的 state，而是 env step 內部第 24 個 physics sub-step 的畫面，所以直接還原記錄的 state 會差到 1 mm。改用「重播動作」的方式還原，末端位置誤差不超過 6e-8 m，畫面與獨立重播逐像素相同。
  - **驗證抓到的問題**：四台 server 中有一台的 CPU 物理模擬結果不同（差異從 1e-16 被接觸放大），在那台重播會悄悄產生錯的畫面（最多差 53 個灰階）。已修正：還原程式啟動前先自我檢查，任何不是完全重現的 episode 都拒絕輸出。全量還原只在通過檢查的主機上跑。
- 2026-12-16 01:25：全量影像還原與特徵抽取完成。
  - 3,000 筆 episode、71,570 次 Policy Call、143,140 張影像，0 錯誤，每一筆都是完全重現（不需修正重播）。還原耗時 24.5 分鐘，影像佔 10.5 GB，特徵佔 0.45 GB（都不進 git）。
  - 特徵檔與影像檔一一對應，沒有 NaN 或 float16 溢位。文件：`docs/experiments/01_rendering/full_render.md`。
  - 開始 W5b（M3、M5、M6、M7，主要比較 ΔVision）與 W6（Positive Control），兩者由不同 agent 平行進行，各自有獨立驗證。
- 2026-12-16 03:10：第三階段完成，兩個主要比較都有結果。
  - **W5b（RQ3）主要結果**：ΔVision（M7 − M6，LSTM，主時點）= −0.019，95% CI [−0.058, +0.019]，97.5% CI [−0.064, +0.025]。上界低於 δ = 0.03，依預先約定是「增益有限（小於 δ）」，只適用於 LSTM 與主時點。
    - 方向不一致：次要時點 LSTM +0.033 [−0.011, +0.075]（證據不足）；Logistic Regression +0.008 與 −0.004；10 個任務中 4 正 6 負。判讀方式記在預先約定的更動紀錄 2。
    - Negative Control 通過：打亂標籤後 M7 0.482 [0.453, 0.512]、M6 0.500 [0.469, 0.530]，M7 − M6 = −0.018 [−0.053, +0.017]。這個差與 ΔVision 幾乎相同，引用結論時要一起寫。
    - Visual Swap：把 M7 的當下影像換成同場景另一次試驗的影像，次要時點 AUROC 掉 0.118 [−0.163, −0.073]，主時點 −0.021 [−0.053, +0.012]。M7 在次要時點確實用到當下影像，但沒有因此勝過 M6。
    - 成本：每 25 次呼叫，M4 4.0 ms、M6 14.1 ms、M7 233.7 ms（RTX 3090），幾乎都是影像編碼。
    - 沒有任何 M 組別在同場景內高於不需訓練的 STAC-Single（0.607）。
    - 文件：`docs/experiments/03_rq3/results.md`。
  - **W6（Positive Control）通過**：影像特徵的線性 Probe 判斷「物體被抬高 2 cm」，AUROC 0.995 [0.993, 0.996]（門檻 0.80）。在同任務、同呼叫序的分層內是 0.964 [0.956, 0.970]，所以不是靠時間捷徑；標籤前後平移時，不平移的吻合度最高，影像與狀態在時間上對齊。
    - 驗證抓到的問題：原本寫「辨識力主要來自影像」不成立。非線性的 Proprioception Probe 在分層內就有 0.957，影像只多 +0.007 [0.002, 0.012]（探索性）。就「物體是否被拿起」而言，影像與 Proprioception 的資訊大幅重疊。文件已更正。
    - 文件：`docs/experiments/04_controls/positive_control.md`。
  - **RQ2 文件修正**：13 個重複四捨五入的數字、兩處標示、一句措辭；新增各任務與各 seed 的 ΔFusion 表（三個 seed 都是負的；任務 6 負 3 正 1 零）。主要數字不變。
  - 接著：代表案例圖、報告與海報更新、最終稽核。
- 2026-12-16 04:00：全部工作完成。
  - **結果總覽**：`docs/experiments/README.md`（每個 RQ 的結論、各項檢查的狀態、提案各項交付內容的位置、與提案的差異）。
  - **報告**（`docs/report.pdf`，9 頁，正文到第 8 頁）：新增第 7 節「Do Other Signals Complement the Action Stream?」，含一張表與一張摘要圖；摘要、貢獻、限制、結論與建議事項同步更新。數字換算成報告慣用的 AUROC × 100。
  - **海報**（`docs/poster.pdf`）：新增第 7 區塊、第五個數字方塊、第四條建議。為了放得下，內文由 27 pt 縮為 23 pt，原有圖表縮小，原有數字都保留。
  - **代表案例**（`docs/experiments/02_rq2/cases.md`）：missed grasp、dropped object、stalled motion 各取四種重疊情形，共 12 對。依規則標籤，有事件步數的配對中 77.5% 的失敗事件發生在前 13 次呼叫之後；到第 25 次呼叫之後仍未發生的是 28.7%。這些比例是結果已知後加的描述，事件時間沒有人工驗證。因頁數與版面，案例圖沒有放進報告與海報，報告改為引用該文件。
  - **最終稽核**（`docs/experiments/05_audit/w4_final.md`）：兩個主要差值與打亂標籤的對照由 server 上的原始分數重算，與結果檔差距小於 1e-6；報告、海報、README 與各文件中所有新增或更動的數字都對過結果檔；原有內容的數字沒有變動或消失。列出的小問題已修正（AI 協助聲明補上「Robustness 的一種讀法是結果之後才記錄」、兩處「沒有 M 組別高於 STAC-Single」限定在主時點、案例文件補上「依規則標籤」）。
  - **作者**：報告與海報以中文原名列出三位組員（字型子集放在各自的 `fonts/`，不依賴系統字型）。英文拼法確定後改一個 macro 即可。
  - **待決定**：(1) 作者英文拼法；(2) 課程的頁數限制（目前照 CVPR 慣例：正文 8 頁，參考文獻另計）；(3) 原始 run 目錄內有 18 個 numba 快取檔，是先前影像還原時匯入 robosuite 產生的，可重新產生、未刪除；`env.sh` 已改為把這類快取寫到 `work/`。
- 2026-12-16 21:55：第二階段開始。
  - 依組內 12/16 修訂的交件計畫，新增兩批分析與一項選做。計畫寫在 `docs/plan/PLAN_1223.md`，樣本、比較與判讀規則寫在 `docs/plan/PREREGISTRATION_ADDENDUM.md`，兩者都在任何新數字產生之前提交。
  - 這些分析是看過 M4、M6、M7 的同場景結果之後才提出的，全部標示為探索性；原本的兩個主要比較與結論不變。
  - 第二批的一個補充決定：兩支（重複初始畫面、提供當前畫面）的損失用在每一次呼叫，而不是只用在最後一次，理由寫在追加約定 B3；照字面的版本一併訓練並報告。
  - 作者：報告與海報維持中文姓名（已確認）。
- 2026-12-16 22:20：第二階段第一步完成，三項都經另一個 agent 用自己的程式重算，沒有重大問題。
  - **X1（第一批，探索性）**：只重新切分既有的測試分數，沒有訓練新模型。重現檢查通過（1,190／188 與 815／151 完全相同，六個 AUROC 與結果檔的差在 1e-15 以內）。以下是 LSTM、三個 seed 平均、95% CI。
    - 初始影像（M6 − M4）：同場景 c = 13 為 +0.001 [−0.032, +0.033]，c = 25 為 −0.064 [−0.106, −0.021]。跨場景更低：c = 13 為 −0.070 [−0.123, −0.016]，c = 25 為 −0.108 [−0.163, −0.052]。沒有任何一格支持「第一張影像有幫助」。
    - 持續更新（M7 − M6）：只有 c = 25 的跨場景（+0.053 [+0.018, +0.094]）與同任務（+0.052 [+0.018, +0.091]）下界大於 0。同場景仍無法區分（c = 25：+0.033 [−0.011, +0.075]）。
    - 視覺總增益（M7 − M4）：沒有任何一格高於 0；跨場景在兩個時點都低於 0。
    - D（跨場景減同場景的 M6 − M4）：c = 13 為 −0.071 [−0.133, −0.010]，c = 25 為 −0.044 [−0.111, +0.021]。沒有「明確為正」，方向與原本的猜想相反。
    - 初始風險檢查：只用出發前的資訊預測最終成敗時，加入 V₀ 讓測試 Log Loss 變差（+0.034 [+0.017, +0.051]）。
    - 中段基準：c = 25 時 M6 的模型多在第 1 到 3 個 epoch 就停止改善，M4 的中位數是第 8 個；M6 在三個 seed、五折中的四折都低於 M4。Logistic Regression 沒有這個落差，所有對應的差值區間都包含 0。這是描述，不是因果主張。
    - 文件：`docs/experiments/06_pairing/results.md`、`reproduction_checks.md`；圖 `complementarity/figures/06_pairing/fig_pairing.png`。
  - **X2a（第二批準備）**：時間順序查核通過，第 t 次呼叫的影像、Proprioception 與 Action Chunk 都是當下已知的資訊。One-Update 監控器 U 的程式與自我測試完成；兩支都給初始畫面時分數完全相同（差 0）。驗證的 agent 另外用自己寫的 LSTM 前向計算對過（差 1.4e-7 以內），並用 11 種刻意改錯的程式確認自我測試會失敗。這一步沒有計算任何測試場景的結果。試跑每個模型約 3 秒，全部 300 個模型推估 0.25 個 GPU 小時，依約定全部執行。文件：`docs/experiments/07_one_update/alignment_and_controls.md`。
  - **X3（π0.5 盤點）**：1,500 筆、500 個場景各 3 次重複，失敗 141 筆。對齊後主時點有 158 對、79 個場景，20 筆試跑的影像完全重現，欄位齊全，推估 3.5 到 4.5 小時。四個條件都成立，依約定做 π0.5 重現。執行細節在訓練任何 π0.5 監控器之前寫進追加約定的更動紀錄 2。文件：`docs/experiments/08_second_policy/inventory.md`。
  - 接著：X2b（完整訓練、ΔUpdate 與對照）與 π0.5 的影像還原、特徵、資料集平行進行；X2b 通過查核後才訓練 π0.5 的 M4、M6、M7。
- 2026-12-16 23:20：第二階段第二步完成，各項都經另一個 agent 用自己的程式重算。
  - **X2b（第二批，探索性）**：300 個模型全部訓練完成，沒有失敗。四項快速驗收中三項通過（時間順序、等價、場景不重疊）。**打亂標籤這一項沒有通過**：打亂後兩支的差是 +0.003 [−0.029, +0.040]（包含 0），但兩支各自的 AUROC 是 0.596 [0.555, 0.640] 與 0.593 [0.554, 0.634]，下界高於 0.5。
    - 依事前約定，**ΔUpdate 的結論是「暫不判定」**。數字本身是 +0.003，95% CI [−0.013, +0.020]（c = 25，815 對、151 個場景）。
    - 同樣計分的 M4：新畫面 − M4 = −0.018 [−0.051, +0.014]，舊畫面 − M4 = −0.022 [−0.055, +0.010]。
    - 其他數字只列出、不解讀：c = 13 為 +0.010 [−0.013, +0.035]；照字面的版本（U-last）c = 25 為 +0.015 [−0.008, +0.040]；跨場景 +0.018 [+0.007, +0.031]；Log Loss 改善 +0.018 [+0.013, +0.022]。
    - 成本（每筆 episode 到 c = 25，現場編碼，RTX 3090）：M4 5.6 ms、M6 16.7 ms、U 26.0 ms、M7 241.6 ms。
    - 排查到目前為止：多加 10 組打亂的 seed 仍是 0.554 [0.523, 0.585]；同一批模型改用 running max 是 0.490，只看第 0 次呼叫是 0.496。偏高幾乎全部來自一個任務（失敗率 0.62 的 LIVING_ROOM_SCENE2 任務，10 組 seed 平均 0.754），同一個場景、失敗率 0.14 的另一個任務是 0.42，其餘任務在 0.49 到 0.58 之間。
    - 目前的假設（待驗證）：標籤只在任務內打亂，任務之間的失敗率差異（0.04 到 0.62）還留在標籤裡，模型可以從輸入學到「看起來像困難任務」的特徵，而這類特徵在同一場景的成功與失敗試驗之間也不同。這不是 episode 標籤外洩。下一步用兩組對照驗證：標籤完全由任務失敗率隨機產生（不經過真實成敗），以及跨任務打亂。
    - 文件：`docs/experiments/07_one_update/results.md`、`alignment_and_controls.md`。
  - **X3 資料準備**：π0.5 的 1,500 筆 episode 全部完全重現（70,765 次呼叫、141,530 張影像，沒有任何一筆被拒絕），特徵與資料集建好並對過原始檔，配對數與盤點相同。第一階段的訓練程式不需修改就能用在這份資料上。尚未訓練或評估任何 π0.5 的監控器。文件：`docs/experiments/08_second_policy/data.md`。
  - **X1 文件修正**：六處措辭與說明，數字沒有變動。
  - 順序：先完成打亂標籤的排查，再訓練 π0.5 的監控器（約定是第二批通過查核後才做選做項目；排查若顯示是外洩就停下來修）。
- 2026-12-17 00:02：打亂標籤檢查的排查完成，已由另一個 agent 重算，沒有發現外洩。
  - 預測在訓練診斷模型之前寫定並提交（23:26:28；第一個診斷模型 23:27:04）。
  - **不經過真實成敗的標籤**（由各任務失敗率隨機產生）照樣得到偏高的 AUROC：0.567 [0.534, 0.602] 與 0.582 [0.549, 0.616]。產生的標籤與真實標籤的一致率是 0.651，獨立時的期望值是 0.652。所以偏高不需要真實標籤，不是成敗標籤外洩。
  - **跨任務打亂**後降到 0.525 [0.503, 0.548]，原本最高的任務由 0.754 降到 0.487。整體偏高大約減半，剩下的沒有解釋（各打亂 seed 的範圍是 0.395 到 0.591）。
  - 依事先寫定的判準，「任務之間的失敗率差異是原因」這個假設未成立，只能說解釋了一部分。三種標籤做法下，新舊畫面兩支的差值區間都包含 0。
  - **ΔUpdate 的正式結論維持「暫不判定」**。事後補記的第二種讀法與引用方式寫在追加約定的更動紀錄 3。兩種讀法都不支持補看一次畫面有改善。
  - 文件：`docs/experiments/07_one_update/diagnosis.md`。
  - 接著進行 π0.5 重現。訓練之前，先把它的打亂標籤檢查補上同樣兩種對照（追加約定更動紀錄 4）。
- 2026-12-17 00:37：第二階段第四步完成，兩項都由另一個 agent 用自己的程式重算，沒有嚴重問題。
  - **X3 π0.5 重現（探索性）**：1,320 個模型全部訓練完成，沒有失敗（主要訓練 780 個、三種標籤對照 540 個）。檢查在讀任何比較之前寫出並提交，全部通過。
    - 130 個環境步（π0.5 c′ = 26，158 對、79 個場景）：M6 − M4 = +0.076 [−0.003, +0.155]，M7 − M6 = −0.040 [−0.100, +0.020]，M7 − M4 = +0.036 [−0.048, +0.120]，三個都無法區分。
    - 250 個環境步（c′ = 50，127 對、69 個場景）：M6 − M4 = −0.188 [−0.268, −0.105]，M7 − M4 = −0.110 [−0.192, −0.023]，兩個都較低；M7 − M6 = +0.077 [−0.014, +0.169]，無法區分。沒有任何一個差值有改善。
    - 與 SmolVLA 並列：六個差值有五個方向相同，六個區間都重疊。π0.5 的區間寬 1.6 到 2.4 倍，所以這只表示沒有看到矛盾，不表示兩個 Policy 的結果相等。
    - M7 − M6 的方向在 π0.5 上不穩定（c′ = 50 為 +0.077，c′ = 49 為 −0.030）。一個任務占了 34% 到 43% 的配對。
    - 文件：`docs/experiments/08_second_policy/results.md`。
  - **X2c 診斷文件修正**：四處措辭改為不超出數字的寫法。新增兩項描述性的數字（非預先約定）：
    - 跨任務打亂的 0.525，以打亂 seed 為單位的區間是 [0.482, 0.569]，包含 0.5；以場景為單位的區間 [0.503, 0.548] 不包含。所以跨任務打亂之後是否還有偏高，這批資料無法判定。
    - 不需要標籤、也不需要訓練的動作量分數：同一場景內，以「到中段為止移動較少」當作失敗分數，c = 25 的同場景 AUROC 是 0.713 [0.660, 0.765]（路徑長度）與 0.734 [0.683, 0.784]（最後五次呼叫的移動量）。同一批配對上 STAC-Single 是 0.755，M4 是 0.696。c = 13 時是 0.559 與 0.557。
  - 追加約定更動紀錄 5 記錄了 π0.5 的結果與三項執行時的補充。
  - 下一步 X4：總稽核、正式結果表、結果索引、README、報告與海報。
- 2026-12-17 02:13：第二階段第五步（X4）完成，第二階段全部工作項目結束。
  - **正式結果表**：`complementarity/results/09_phase2_summary/official_table.csv`，260 列，由 `complementarity/scripts/p2_summary.py` 從已驗證的結果檔讀出，每列附來源檔與列。另一個 agent 逐列重新選取，全部相符；從全新的 clone 重跑，16 個輸出檔逐位元相同。
  - **給組員的摘要**：`docs/experiments/09_phase2_summary/summary.md`（哪些話可以說、哪些不能說、圖說、限制、不能當證據的比較）。寫報告與簡報請從這份開始，數字一律查正式結果表。
  - **報告** `docs/report.pdf`（12 頁）：正文仍在第 8 頁結束，新增摘要第 (7) 點、第 7 節一段、限制與結論各一句；細節在參考文獻之後的附錄 A（三張圖、一張表）。原有的數字都沒有更動。
  - **海報** `docs/poster.pdf`：新增第 8 區塊，與第 7 區塊並排；第 7 區塊刪了幾條次要細節，兩個主要結果與對照都保留。
  - **結果索引與 README**：`docs/experiments/README.md`、`complementarity/README.md`、`README.md` 都加上第二階段。
  - **總稽核**（`docs/experiments/05_audit/p2_final.md`）：三輪。第一輪 4 個措辭與圖說問題，第二輪 1 個海報版面問題，都已修正；第三輪沒有嚴重問題。每一輪都重新核對數字、重新編譯報告與海報、逐頁看過版面。
  - **第二階段的結論（探索性）**：
    - 加入初始影像（M6 − M4）沒有改善：SmolVLA 在三種配對下、π0.5 在同一場景內都是如此；中段在同一場景內變低，SmolVLA −0.064 [−0.106, −0.021]，π0.5 −0.188 [−0.268, −0.105]。
    - 持續看影像（M7 − M6）在 SmolVLA 中段的跨場景配對（以及包含它們的 same-task 配對）有改善（跨場景 +0.053 [+0.018, +0.094]），同一場景內無法區分；這是相對於已經變低的 M6。M7 沒有任何一處確立高於不看影像的 M4。
    - 只補看一次當前畫面（ΔUpdate）：+0.003 [−0.013, +0.020]，暫不判定，因為一項事先約定的對照沒有通過；這項比較不當作證據。
    - π0.5：對齊時點（c′ = 2c）的六個差值有五個方向相同，區間都重疊，但檢定力低；敏感度時點 c′ = 49 的 M7 − M4 區間與 SmolVLA 不重疊。
  - **留給作者決定的事**：
    - 報告標題與敘事是否改成計畫的「What Does Vision Add Beyond Actions?」。目前保留原標題，第二階段放在第 7 節一段與附錄 A。
    - 課程的頁數上限。目前假設正文 8 頁，正文已經排滿，再加任何一行都會超過。
    - git 歷史中有 GPU 硬體識別碼（較早的一個 commit 與幾份稽核紀錄的舊版本）；目前的檔案裡已經沒有。要清除需要改寫歷史並強制推送。
    - server 上 `complementarity/work/` 約 36 GB（第二階段：`pi05/` 15 GB，其中影像 9.7 GB；`ou/` 4.0 GB）。是否清理由作者決定。
    - 較早的 `wam/` 目錄有五個檔案含有相對於家目錄的路徑片段（第二階段之前就存在）。
    - 原始的計畫檔沒有放進這個公開 repo，只放了由它整理出的 `docs/plan/PLAN_1223.md`。
- 2026-12-17 15:54：第三階段（v3）開始。依組內 12/17 的整合計畫 v3，新增三項探索性分析：S（SAFE 與 STAC-Single 的逐任務分解）、A（Cross-seed Score Replacement）、B（Outcome-controlled Visual Swap）。
  - 規則已寫定在 `docs/plan/PLAN_1223_V3.md`，早於任何新數字。計畫沒有寫死的操作定義（解讀門檻、合格條件、敏感度的做法）在文件中標為「執行者的決定」。
  - 盤點：起點是 commit `7d653bc`，工作目錄乾淨。M4、M6、M7 的測試折分數與 frozen checkpoint 都在 server 上，B 不需要重訓。
  - 不重訓 Policy、不產生新的 rollout、不刪資料、不覆寫既有結果；新輸出只寫到 `audit/results/final_1223_v3/` 與 `docs/experiments/10_final_v3/`。
- 2026-12-17 16:54：第三階段的 Y1–Y4 完成，每一項都由另一個 agent 獨立重算後通過。以下全部是探索性結果；AUROC 為 0–1 尺度，括號內是 95% CI。文件在 `docs/experiments/10_final_v3/`，稽核紀錄是 `docs/experiments/05_audit/v3_*.md`。
  - **Y1 基準**：112 項驗收全部重現（與正式結果表的最大差 1e-16）。90 個 frozen checkpoint 都在。B 的母體是 106 個場景 / 816 對（c = 13）與 73 / 510（c = 25），與計畫的估計相同。
  - **Y2（S，RQ1）**：SAFE-LSTM − STAC-Single 在 Pooled 為正（Seen +0.090、Unseen +0.062），在 Same-task 是 Seen +0.010、Unseen −0.141。恆等式 Δpool = w·Δsame + (1−w)·Δcross 在每個 split 成立；Unseen 的 Δcross 是 +0.105，同任務配對占 19.47%（`S-UNS-W-MEAN`）。Unseen Same-task 的負值大部分來自 Task 5：每個 split 都排除它之後是 +0.056（只有點估計）；把任務也當成樣本的區間包含 0（未預先約定，只作描述）。STAC-Single 與原論文的落差已找到原因：原論文的表列的是 running mean 版本，用那個版本可以重現原論文的 85.46 / 81.16。
  - **Y3（A，RQ2）**：把一次執行的分數換成同起點其他執行的分數時，三個監控器都有損失（R 為正）；只有 c = 13 的 M6 符合解讀表第 1 列（排序保留了大部分，區間排除大於 0.024 的損失）。c = 13 時 M4 的 Own 0.677、Peer 0.643；損失 R 是 M4 +0.034 [+0.021, +0.049]、M6 +0.015 [+0.008, +0.024]、M7 +0.019 [+0.010, +0.030]。主要對比 K = R(M7) − R(M4) = −0.015 [−0.025, −0.006]（c = 13）；c = 25 是 −0.015 [−0.031, +0.000]，無法區分，不能說成相同。在 c = 13，M7 換掉當次分數時損失的比 M4 少（K 為負，接近 0）；這只是描述，不轉成機制。K 不是視覺增益。
  - **Y4（B，RQ3）**：依事先寫定的規則，c = 25 的機制暫不判定：低錯配的一半中 D = +0.093 [−0.035, +0.205]，區間包含 0，而且 Reversed 的 Action 與 Proprioception 錯配也比較大，「錯配程度不同」列為替代解釋。在此前提下，c = 25（510 對 / 73 個場景 / 9 個任務）合併所有配對的值是 Original 0.652、Matched 0.670、Reversed 0.443，D = Matched − Reversed = +0.226 [+0.123, +0.327]；這是用真實結局建立的人為對照，不能部署。Original − Matched = −0.017 [−0.043, +0.006]，無法區分。c = 13 的 D 是 +0.046 [−0.023, +0.115]。同一子集上自然輸入的 M7 − M4 是 −0.045 [−0.106, +0.011]：加影像是否更好仍然沒有確立。
  - 驗證找到並已修正的問題：A 的文件開頭寫了「c = 25 時 R 較大」但沒有直接估計時點差（已補上共同配對上的估計，標為未預先約定）；B 的文件寫「全部 510 對的 D 為正」，實際是合併值為正，逐對是 296 正 / 90 零 / 124 負。兩者都只是措辭，數字沒有變。
  - GPU：B 的推論在 server B 的 GPU 1 上跑了 9.5 秒；派工前三次列出四台 server 的使用情況。壞掉的那顆 GPU 沒有使用。
- 2026-12-17 18:44：第三階段的 Y5（整合）完成。以下全部是探索性結果。
  - **正式結果表**：`audit/results/final_1223_v3/main_table.csv`，482 列，S、A、B、N（第一、二階段的自然輸入對照）、P（驗收）五個區塊；由 `complementarity/scripts/v3_summary.py` 從已驗證的結果檔讀出，每列附來源檔與選取條件。另一個 agent 用自己的讀取器逐列重選，全部相符；從全新的 clone 重跑，輸出逐位元相同。
  - **三張主圖**：`audit/results/final_1223_v3/figures/`（圖 1 RQ1 的配對分解、圖 2 RQ2 的分數替換、圖 3 RQ3 的自然輸入與 B）。
  - **繁中摘要與限制**：`audit/results/final_1223_v3/summary.md`（可以說與不可以說、圖說、哪些是預先約定）。寫報告與簡報請從這份開始，數字一律用 id 查正式結果表。
  - **結果索引**：`docs/experiments/10_final_v3/README.md`、`docs/experiments/README.md`、`complementarity/README.md`、`README.md` 都加上第三階段。
  - **總檢查**（`docs/experiments/05_audit/v3_final.md`）：三輪。數字、重現與完整性每一輪都通過。措辭問題：第一輪 3 個 major（B 文件把無法區分的 Original − Matched 說成「幾乎相同」；本頁把 A 解讀表第 1 列套到全部監控器；B 文件在「機制暫不判定」之前先寫 D），都已修正；第三輪剩下的幾項都在本頁與 v3 規則文件的變更紀錄，已在這次更新一併修正（上面 16:54 那一則的 Y2、Y3、Y4 三行已改寫，數字沒有變）。
  - 前一輪留下的小問題（基準驗收的一列、圖 1 的版面、幾處措辭）已修正；除了那一列驗收之外，所有結果檔逐位元不變。
  - π0.5 不能做分析 B：每個起點只有 3 次重複，符合條件的起點數是 0。
  - 下一步 Y6：報告與海報依 v3 的三個研究問題改寫；舊版 PDF 另存。
- 2026-12-17 19:17：Y6（報告與海報改寫）的準備完成，改寫與查核進行中。
  - **舊版保留**：第二階段結束時的報告與海報 PDF 另存在 `docs/archive/`，內容沒有更動；LaTeX 原始檔在 commit `7d653bc`。
  - **相關文獻查證**（`docs/experiments/10_final_v3/related_work.md`，查核紀錄 `docs/experiments/05_audit/v3_related.md`）：組內計畫附錄點名的 11 篇都實際打開頁面核對標題、作者、第一版日期，以及計畫歸給各篇的說法（每篇引一句原文並標出章節）。全部對得上；另一個 agent 重新抓取後逐字相符。`docs/report/main.bib` 新增 7 個 entry；Sentinel 與既有的 `stac` 是同一篇。文件裡也列了每一篇在報告中可以寫的一句話，以及只取 repository 能支持的專案時間線。
  - **數字巨集**（`complementarity/scripts/v3_report_numbers.py` 產生 `docs/report/v3_numbers.tex` 與 `docs/poster/v3_numbers.tex`）：由 v3 的正式結果表與第一、二階段的正式結果表自動產生，報告與海報用 id 取值（例如 `\Vci{A-c13-K}`），不手打；id 打錯時編譯會停下。3,319 個巨集由另一個 agent 用自己的程式全部重算相符。
  - **報告版的三張圖**（`docs/report/fig/fig_v3_*.pdf`，來源 `audit/results/final_1223_v3/report_figs/`）：內容與已驗證的圖相同，改成雙欄版面的全寬、單位統一為 points、圖內長說明移到圖說。畫出的每個數都與正式結果表相符；在全新的 clone 重畫，逐位元相同。
  - 報告依三個研究問題改寫：正文 8 頁（引言與前例、研究設計、RQ1、RQ2、RQ3、限制與結論）；舊版的 ActProbe 重現、評估稽核細節、重複場景、LEVELS、World-Action Model 與第二階段的附錄移到新報告的附錄，數字不動。
- 2026-12-17 19:55：Y6 完成，第三階段（v3）全部工作項目結束。
  - **報告** `docs/report.pdf`（19 頁）：標題改為 *What Do Multimodal Robot Failure Detectors Actually Learn? Disentangling Task Priors, Scene Difficulty, and Visual Evidence*。正文 8 頁，依組內計畫的配置：引言與前例、研究設計、RQ1（評估方式如何影響排名）、RQ2（分數有多少能轉用到同起點的另一次執行）、RQ3（影像裡的成敗線索能否變成額外的預測價值）、限制與結論；三張主圖各在一個 RQ。正文在第 8 頁結束，References 從第 8 頁開始。
  - **舊內容都保留在附錄**：A 分析地位與解讀規則、B 11 月中旬之後的相關工作與專案時間線、C 評估稽核細節（ActProbe 重現、Pooled 與 Same-task、SAFE 資料、警報）、D 重複場景、E LEVELS、F 第一階段預先約定的互補性研究、G 第二階段的探索性延伸、H World-Action Model、I v3 的母體、檢查與敏感度。附錄的數字與舊報告逐段比對，沒有更動；舊報告中「找不到 STAC-Single 落差的原因」一句，改為 v3 找到的解釋（原論文的表列的是 running mean 版本）。
  - **海報** `docs/poster.pdf`：改成三個研究問題的版面，RQ3 佔最大區塊；另有「A 與 B 合起來怎麼讀」「地位與限制」「本專案的其他部分」「建議」。
  - **數字**：報告與海報中來自兩張正式結果表的數字全部由巨集印出（報告在查核時是 641 處、377 個 id；之後的潤飾加了 2 處，現為 643 處、379 個 id）；沿用舊報告的數字逐一對回舊報告的原句。
  - **查核**：報告由兩個 agent 分別查數字（`docs/experiments/05_audit/v3_report_numbers.md`，兩輪都通過）與措辭、結構、版面（`v3_report_exam.md`，第一輪 4 個措辭上的 major：把 ΔFusion 的正式讀法寫成「融合帶來有限的增益」、附錄兩處在「機制暫不判定」之前先列 D、RQ2 結論把 c = 25 的讀法套到兩個時點、AI 協助聲明說得比紀錄多；修正後通過）。海報由一個 agent 查（`v3_poster.md`，第一輪 2 個 major：一個數字手打、建議與報告不一致；修正後通過）。第二輪留下的小問題（摘要的限定語、公式超出欄寬、表格字太小等）大部分已處理（沒有處理的也列在裡面），記錄在 `docs/experiments/10_final_v3/report_map.md` 與 `poster_map.md` 的最後一節。
  - **舊版**：第二階段結束時的報告與海報在 `docs/archive/`。
  - **結果索引與 README**：`docs/experiments/README.md`、`docs/experiments/10_final_v3/README.md`、`README.md` 都指向新的報告與海報，並列出 Y6 的查核紀錄。
  - **第三階段的結論（全部是探索性）**：
    - RQ1：在本專案的重現中，SAFE-LSTM 與 STAC-Single 的名次對配對方式敏感。Unseen 任務上 Pooled 差值為正、同任務差值在任務固定時為負，後者大部分來自一個任務；把任務也當成樣本的區間（非事先指定）包含 0。
    - RQ2：把一次執行的分數換成同起點其他執行的分數，三個監控器在兩個時點都有損失（R 為正）。c = 25 的正式讀法是「當次執行的分數有價值，但不能歸因於額外的影像」；c = 13 只有 M6 符合「排序保留了大部分」。K 不是視覺增益。
    - RQ3：自然輸入下，有影像的 M7 沒有確立高於不看影像的 M4；但 M7 在中段對畫面敏感。外來畫面的成敗方向是否改變排序，依事先寫定的規則暫不判定（低錯配的一半區間包含 0，結果相反的 donor 錯配也比較大）。對影像敏感不等於影像帶來預測增益。
  - **留給作者決定的事**：
    - 課程的頁數上限：目前正文 8 頁、附錄約 10.5 頁（共 19 頁）。附錄若也有上限，需要刪減舊內容。
    - 摘要約 270 字，比一般 CVPR 摘要長；為了保留每個數字的限定語而沒有再刪。
    - 報告的 Code 一段與 README 都列出 GitHub repo 的網址（含帳號名稱），報告沿用舊版的 GPU 型號（不是硬體識別碼）。
    - git 歷史中仍有 GPU 硬體識別碼（較早的 commit）；要清除需要改寫歷史並強制推送。
    - server 上 `complementarity/work/` 約 36 GB，是否清理由作者決定。
    - 原始的計畫檔（第二階段與 v3）沒有放進這個公開 repo，只放了由它們整理出的 `docs/plan/PLAN_1223.md` 與 `PLAN_1223_V3.md`。
    - 海報 RQ1、RQ2 的圖內文字在 A0 上約 14–16 pt，近看可讀但偏小。
- 2026-12-17 20:05：最後一輪檢查與收尾。
  - **檢查**（`docs/experiments/05_audit/v3_y6_final.md`，兩個 agent）：
    - 文件：查核通過之後由主流程手改的部分（報告與海報的潤飾、三份 README、本進度表）逐行檢查，通過，7 個小問題。新增的兩個數字與表一致；兩份 PDF 重建後文字與已提交的檔案相同；報告把容許的溢出門檻調到 0.1 pt 後仍沒有 overfull；AI 聲明在第 8 頁結束。
    - 完整性：自第二階段結束（`7d653bc`）以來，被修改的 10 個既有檔案都在允許範圍內；舊的結果表、計畫與封存的 PDF 沒有任何變動；舊報告的數字都還在（當時只少了舊摘要的兩個，其中 15,500 已補回附錄 D）；巨集、圖與兩張結果表都是最新的；識別資訊掃描 0 筆；本機、GitHub 與 server 上的副本在同一個 commit。通過，2 個小問題。
  - **收尾的修改**（這些修改之後沒有再請另一個 agent 複核；主流程自己重建並看過改動的頁面）：
    - 報告：摘要標明任務層級的區間不是事先指定的；附錄 D 補回 15,500 這個總數；第 5 節標題前加一個換欄，消除第 5 頁左欄中間的空白（其餘各頁文字不變）。
    - 海報：RQ2 第一點改正為「70.9 是全部同任務配對、60.7 是同場景內」；RQ1 的 ActProbe 數字補上「九格平均、仍在執行的 rollout」。
    - 對照檔 `report_map.md`、`poster_map.md` 各加一節記錄以上修改，並更新頁面位置與巨集數量。
  - 第三階段交付的總檢查（`v3_final.md`）第三輪指出的三處進度表措辭已在 18:44 修正，那次修正沒有再單獨複核。
- 2026-12-18 00:41：開始 v3 完成後的補充分析（組內 12/17 的「v3 之後的補強建議」）。
  - 四個項目：(b) 進度相近配對、(a) B 的進度檢查、(c) A 補動作量分數、(d) 資料能排除多大的效果。全部是 v3 結果出來之後才提出、not pre-specified、只作描述；不改變任何已寫定的判讀。只用已存的分數與本體狀態，只用 CPU。
  - 定義、母體、報告量、檢查與判讀規則寫在 `docs/plan/PLAN_1223_V3.md` 第 10 節。寫定之前由兩個 agent 對照來源文件、既有程式與已存檔案審查過（只讀，不計算）：1 個 blocker（(d) 列了一個正式結果表中沒有的比較，已刪去）與十多處定義或判讀規則不夠明確的地方，都已修正。**這一節先 commit，之後才計算任何數字。**
  - 期限：12/19 18:00 前沒有通過單元測試與獨立重算的項目，不放進報告。結果只放報告的附錄，海報不更動。
- 2026-12-18 01:45：v3 之後的補充分析完成，四項都通過單元測試與獨立重算，已放進報告附錄。**全部是 not pre-specified、看過 v3 結果之後才提出、只作描述；沒有改變任何已寫定的判讀。**
  - **流程**：規格（計畫第 10 節）在 00:41 commit，之後才計算。計算只用 CPU、只用已存的分數與本體狀態，沒有訓練、rollout 或影像。實作一個 agent，另外兩個 agent 各自寫程式重算（`v3_progress_bc.md`、`v3_progress_ad.md`），都通過，沒有 blocker 或 major。單元測試 13 項通過；388 個既有數字的對照全部一致。
  - **流程上的一個瑕疵（偏離第 9 項）**：完整檢查之前的小規模試跑把 (b) 的 100 次重抽讀法印到了 server 的 log。之後沒有改動任何定義、門檻、集合或規則；印出的程式碼已刪除。
  - **結果**（AUROC points，方括號是 95% 區間；c = 25，SmolVLA；文件 `docs/experiments/10_final_v3/progress.md`，每個數字旁有 `PG-` id）：
    - (b) 進度相近配對（同場景、路徑長度差不超過中位數；408 對 / 110 個場景，全部配對是 815 對 / 151 個場景）。M4 56.5 [51.0, 62.0]、STAC-Single 60.5 [54.1, 67.3]、SAFE-LSTM 58.5 [53.6, 63.7]、ActProbe 59.1 [54.7, 63.6] 仍高於隨機；M6 52.0 [46.5, 57.6]、M7 54.0 [48.1, 59.9] 無法與隨機區分。六個監控器在這些配對上的值都低於全部配對（差 −10.8 到 −14.9）。這些配對上的 M7 − M4 是 −2.5 [−9.6, +4.2]，無法區分。M7 與 STAC-Single 的讀法在其他切法下不同，報告並列。
    - (b) 的注意事項（看過數字後加的，只會限縮可以說的話）：這些配對只配了路徑長度，另一個動作量統計（最後五個間隔）在同一批配對上仍有 64.7 [58.6, 71.1]。所以「仍高於隨機」不能讀成「超出任何動作量訊號」。
    - (a) B 的 D 依兩段 donor 的動作量差分三箱（只有點估計，沒有區間）：−2.4、+12.5、+56.8（各 50、53、36 個場景），合併 +22.6 重現 B。依規則只能寫：D 在動作量差較大的組合較大，這同時符合「畫面中的進度差」與「畫面中的成敗線索」兩種解釋，分箱不能區分兩者。B 的「機制暫不判定」不變。
    - (c) A 補動作量分數：不需訓練的路徑長度分數換掉當次的值之後也有損失，R 是 +2.4 [+0.8, +3.9]（c = 13）與 +6.3 [+4.2, +8.7]（c = 25）；R(M4) − R(動作量)、R(M7) − R(動作量) 在兩個時點都無法區分。K = R(M7) − R(M4) 仍是 A 唯一的主要對比。
    - (d) 區間能排除的增益（由既有的正式結果表整理，不產生新估計值；場景層級的區間、這些模型、這 10 個任務）：M7 − M4 與大於 2.1 points（c = 13）、1.3 points（c = 25）的增益不相容；第一階段的 ΔFusion 1.4、ΔVision 2.5（用當時約定的 97.5% 區間）。c = 13 的 M6 − M4（上界 3.3）與 c = 25 的 M7 − M6（上界 7.5）達到 δ = 3 points，不能排除有實務意義的增益。c = 25 的 M6 − M4 本來就低於 0，不列入。
  - **報告**（`docs/report.pdf`，由 19 頁變成 22 頁）：只改附錄。附錄 A 加一段與一張表（(d) 與讀法規則），附錄 B 的時間線加一列，附錄 G.4 加 (b)、(c) 與兩張表，附錄 I.3 加 (a) 與一張表。摘要與第 1–6 節一字未改；正文仍在第 8 頁結束，AI 聲明之後接 References。計畫允許在 RQ3 的限制之後加一句指向附錄的話，試過之後會把表 4 擠到第 8 頁，所以沒有加。新數字由另一個巨集檔 `docs/report/v3_progress_numbers.tex` 印出（293 個 id，由 `progress_table.csv` 產生）；原本的 `v3_numbers.tex` 與海報沒有變動。
  - **報告的查核**：兩個 agent 各自獨立查核（`v3_progress_report_numbers.md`、`v3_progress_report_exam.md`），都通過，沒有 blocker 或 major。依其中的小問題，主流程改了附錄六處文字（數字與巨集不變；見 `report_map.md` 第 9.1 節）。**這六處修改之後沒有再請另一個 agent 複核**，主流程自己重建並看過改動的頁面。
  - **還沒做、需要組員做的事**：計畫要求的人工核對：(b) 一格（`PG-b-c25-M7-NEAR`）與 (d) 的每一列。需要的檔案與指令在 `progress.md` 第 8 節。
  - **需要全組決定**：(1) 這次是依「繼續做」的指示直接把四項放進附錄；若全組決定不重開報告，把 `docs/report/main.tex` 與 `docs/report.pdf` 還原到 `9c1b141` 即可，結果檔與文件可以留著。(2) 課程的頁數上限：現在正文 8 頁、附錄約 13.5 頁（共 22 頁）。(3) 12/19 18:00 凍結；12/20–22 只改正確性。
- 2026-12-19 14:28：開始第四階段（組內 12/19 的「期末研究規劃 V4 精簡版」）。**此時還沒有訓練任何新模型，也沒有任何新數字。**
  - 兩項探索性的追加實驗，都只做 c = 25：E1 在 BCE 之外加入同起點的 Pairwise Ranking Loss（M4、M6、M7），唯一的主要量是 I = G(Hybrid) − G(BCE)，G = M7 − M4；E2 換一個外部的 Multimodal Failure Detector，最多一個方法。V4 的結果無論方向都不更動先前已寫定的判讀。
  - 設定文件 `docs/plan/PLAN_1223_V4.md` 先由兩個 agent 審查（只讀、只計數）：對照程式與資料的一份找到 2 個 blocker（配對抽樣的順序沒有寫死；訓練用的 GPU 型號與數值設定沒有寫定，會把硬體差異混進 Hybrid 與 BCE 的比較）與 6 個 major；對照組內文件的一份找到 2 個 blocker（置換標籤的判準比組內文件寬；Foresight 不該接受重作）與 4 個 major。全部修正後才 commit。
  - 外部方法的可行性（只查公開資料）：Foresight 沒有公開的程式，而且要從頭訓練 World Model 的 predictor，排除。ReAP 有官方程式，但要改寫才能用在我們每次 Policy 呼叫存下的畫面上，運算時間沒有量測；依計畫第 4.2 節用限時試跑決定（12/20 12:00 前一折一個 seed 跑完，且全量可以在 12/21 06:00 前完成），否則改做備案 Gated Fusion。
  - 組內文件所附「不推送、不合併」一句不採用（照本專案一貫的做法推送到 `main`）；「不另行錄製、不覆寫原結果」照做。
  - 12/21 18:00 凍結新增實驗。
- 2026-12-19 14:40：E1（實作、單元測試、λ = 0 重現、全量訓練、兩份獨立查核）與 E2（ReAP 限時試跑，依計畫第 4.2 節的規則決定；不可行則做備案）已各由一組 agent 開始執行，兩組同時進行，E1 優先使用 RTX 3090。報告依三段講法的改寫另由一組 agent 先寫成草稿 `docs/report/main_v4.tex`（題目改為組內 V4 規劃的 “What Does Vision Add Beyond Actions?”；只調整講述順序，RQ 編號、預先約定與所有結果不變；E1、E2 的位置先標為 pending，不寫任何新數字）。此時仍沒有任何 V4 的結果數字。
- 2026-12-19 15:48：**E1 完成並通過兩份獨立查核**（[`exp1_ranking.md`](../experiments/11_final_v4/exp1_ranking.md)；查核紀錄 [`v4_e1_numbers.md`](../experiments/05_audit/v4_e1_numbers.md)、[`v4_e1_code.md`](../experiments/05_audit/v4_e1_code.md)）。探索性；c = 25；同一組 815 對。
  - 檢查：λ = 0 在同一張 RTX 3090 上逐位元重現既有模型（C1），所以 BCE 欄沿用既有的 OOF 分數；單元測試、場景不跨分區、815 對與六個既有數字重現都通過。908 次訓練都在 RTX 3090 上完成。
  - 數字（AUROC × 100，方括號是 95% 區間）：Hybrid 之下 M4 70.4、M6 64.0、M7 68.3（BCE 之下 69.6、63.1、66.4）。G(Hybrid) = M7 − M4 = −2.1 [−6.5, +2.3]；G(BCE) = −3.1 [−7.7, +1.3]；**I = G(Hybrid) − G(BCE) = +1.0 [−2.8, +5.2]**。
  - **判讀：I 與 G(Hybrid)「暫不判定」。** 任務內置換標籤的控制通過水準條件，但沒有通過差值條件：用打亂的標籤訓練時，Hybrid 之下的 M7 − M4 是 −6.2 [−11.2, −1.1]，I 是 −7.0 [−12.7, −1.2]，區間都不含 0。M7 本身的變化 Δ7 = +1.9 [−0.8, +4.5] 也因此暫不判定；Δ4 = +0.9 [−2.5, +4.0]，與 0 無法區分。
  - 內部對照：J = G(同起點) − G(同任務、不同起點) = −2.4 [−6.3, +1.7]，只並列，不用來歸因。
  - 不能說的話：E1 既不支持、也不排除「訓練目標限制了影像的價值」；不能寫「Vision 無用」。置換控制每折、每個 seed 只用一次置換，它的區間只反映場景的重抽，不含置換本身的變異。先前各階段的判讀不變。
  - 獨立查核：一個 agent 用自己的程式從 908 個模型檔重算所有數字（全部相同）；另一個逐行檢查訓練程式，自行重建配對抽樣與標籤，並在同一張 GPU 上重訓兩組模型（逐位元相同）。兩份都沒有 blocker 或 major。
  - 進行中：E1 的結果正寫進報告草稿（`docs/report/main_v4.tex`）；E2 的 ReAP 試跑仍在進行。

- 2026-12-20 00:07：**E2 完成並通過獨立查核**（[`exp2.md`](../experiments/11_final_v4/exp2.md)；查核紀錄 [`v4_e2.md`](../experiments/05_audit/v4_e2.md)）。E1 的十二次計時訓練也已在正常的那張 RTX 3090 上重訓並逐位元重現（[`v4_e1_timing_gpu.md`](../experiments/05_audit/v4_e1_timing_gpu.md)）。
  - 選定：ReAP 的試跑（fold 0、seed 0）在 12/19 16:34 完成、程式檢查通過，全量估計可在期限內完成，依計畫第 4.2 節選為唯一的外部方法；備案 Gated Fusion 沒有做，Foresight 因沒有公開程式而排除。Validation 數值不影響選定。
  - 做了什麼：官方程式的改寫（不是原樣重跑，也不是重作）。每次 Policy 呼叫一個樣本、只用前 25 次呼叫、我們的 5 折 × 3 個 seed；test 場景不參與訓練、選模與 calibration。15 次訓練在 12/19 23:17 完成，test 分數在全部訓練完成之後才計算。全部在 server A、C、D 的 GPU 上執行，沒有用到被排除的那張 GPU。
  - 結果（c = 25，同一組 815 對，AUROC × 100）：ReAP 71.1 [66.8, 75.1]，高於 0.5；ReAP − M4 = +1.6 [−2.6, +5.6]，無法區分；ReAP − M7 = +4.7 [+0.3, +9.2]，高於 0（下界只比 0 高 0.3，三個量沒有多重比較校正）。
  - 判讀：只能比較整套方法。ReAP 沒有不含影像的內部對照，與 M7 在影像編碼器、讀取的欄位、訓練目標與選模上都不同，所以差額不能歸因於影像或任何單一因素；E2 不能說明架構是否限制了影像的價值，也不更動先前的判讀。不與 E1 合併下結論。
  - 外洩檢查（一折、一個 seed、任務內置換標籤，只作描述）：30.0 [16.5, 43.4]，低於 0.5。沒有看到 test 成敗外洩使分數偏高的跡象，但也不在隨機水準；可能的原因（訓練目標用了沒有置換的 episode 長度）沒有以重訓檢驗，正在用既有的分數補一項不需重訓的描述。
  - 獨立查核：另一個 agent 用自己的程式從逐次分數重算全部十列（完全相同）、重建五折的切分、以已存的畫面重新評分兩個模型（同型號 GPU 上逐位元相同）。沒有 blocker 或 major。
  - 海報草稿（`docs/poster/poster_v4.tex`）已依三段講法完成並通過兩輪查核，E2 的位置待填。
  - 進行中：E2 併入正式結果表、報告草稿與海報草稿；之後才替換 `docs/report/main.tex`、`docs/report.pdf` 與海報。
- 2026-12-20 00:46：**V4 定稿：報告與海報換成三段講法的版本，V3 的 PDF 封存，繁中摘要寫完。** 沒有任何數字、讀法或狀態改變。
  - 最後的小修（草稿通過兩輪查核後留下的項目）：報告附錄 J 的 E2 限制寫「task id」；表 1、引言、附錄 J 的狀態段與 `fig_v4_added` 的圖說改寫為「在 V4 計畫與它的日期紀錄中，早於任何 test 數字」寫定；Stage 3 (iii) 的外洩檢查加上配對數（fold 0 的 170 對）；Stage 3 (i) 的結尾句改為「這些數字是線索，不是證明動作已經帶有影像會補上的線索」。表 3 的欄距多加 1 pt 會超出欄寬，所以不變。海報 Stage 3 (iii) 的第二個選定條件改為全量能在期限前完成；(iii) 的註記符號改用 ¶（與 (ii) 的 § 區分）；Recommendations 區塊的間距加大，與相鄰區塊平衡。
  - 換版：`docs/report/main.tex` 與 `docs/poster/poster.tex` 換成草稿的內容，草稿 `main_v4.tex`、`poster_v4.tex` 刪除；`v4_report_numbers.py --check` 改讀 `main.tex`（通過）。`docs/report.pdf`（29 頁，正文到第 7 頁，沒有 overfull box、沒有未定義的參照）、`docs/poster.pdf`（A0 一頁）與 `docs/poster_preview.png` 重建；PDF 的 metadata 與內容沒有私人識別資訊。V3 的 PDF 封存為 `docs/archive/report_v3_97d093f.pdf`、`poster_v3_9c1b141.pdf`。Stage 1 / 2 / 3 的字數比例（LaTeX 原始檔中 `\section` 之間以空白分隔的字數）是 502 / 1,181 / 1,060，約 18 / 43 / 39%。
  - 繁中摘要 [`summary.md`](../../audit/results/final_1223_v4/summary.md)；各索引（`docs/experiments/README.md`、`11_final_v4/README.md`、`complementarity/README.md`、頂層 `README.md`）已加入 V4。
  - **留給組員**：(1) 三項人工核對：V3 的 NEAR 重建（408 對、110 個場景、M7 54.0）與 (d) 每一列的上界（[`progress.md`](../experiments/10_final_v3/progress.md) 第 8 節），以及 V4 從逐對檔重算一格與 I（[`exp1_ranking.md`](../experiments/11_final_v4/exp1_ranking.md)「給組員的人工核對」）；(2) 12/22 排練與 12/23 交件。換版之後的總檢查 `v4_final.md` 尚待進行。
- 2026-12-20 00:56：**換版之後的總檢查（[`v4_final.md`](../experiments/05_audit/v4_final.md)）與修正。** 沒有任何數字、讀法或狀態改變。
  - major：頂層 `README.md` 對暫不判定的 I 寫了「changes the image gain ... by I」。改成和報告摘要相同的寫法：加入 ranking 項之後，M7 − M4 的變化是 I = +1.0 [−2.8, +5.2]，暫不判定。
  - minor：三段的比例取決於怎麼算。00:46 那一條寫的 18 / 43 / 39% 是含註解的原始檔字數；只算正文（去掉圖與表）時 Stage 3 比 Stage 2 長（約 19 / 39 / 42%），不符合規劃的約 20 / 45 / 35%。已在 `summary.md` 第 6 節註明；是否接受或調整由組員決定。
  - minor：`external_method.md` 引用 ReAP README 時保留了指向 `LICENSE` 的相對連結，本 repo 沒有這個檔案；改指向官方 repository 在固定 commit 的 LICENSE。
  - nit：海報 Status and limits 的寫法改成「plan of 19 Dec 2026 and its dated additions, before any of their test numbers」，與報告一致；海報重建，只有這個區塊改變。
  - nit（`v4_report_numbers.py --check` 把註解中的呼叫算進去）：不成立。`main.tex` 的註解行裡沒有 V4 巨集呼叫；查核者的程式在每行第一個 `%` 截斷，連跳脫的 `\%`（「95\,\%」）也截掉，所以少算了 9 個呼叫、6 個 id。120 個呼叫、62 個 id 是對的，程式不改。
- 2026-12-20 01:00：**換版之後的總檢查第 2 輪通過**（[`v4_final.md`](../experiments/05_audit/v4_final.md) 第 10 節，查核對象 commit `4613e5d`）：沒有 blocker 或 major。`docs/experiments/README.md` 與 `11_final_v4/README.md` 中這份筆記的結果已更新為「第 2 輪通過」。第四階段由 agent 負責的工作到此完成；留給組員的事項見上一則紀錄與 [`summary.md`](../../audit/results/final_1223_v4/summary.md) 第 6 節（三項人工核對、三段比例是否接受、排練與交件）。
- 2026-12-20 17:04：**V4 交件前的診斷（事後、探索性）進行中。** 依組內 2026-12-20 的補充文件，計畫寫在 [`PLAN_1223_V4_DIAG.md`](../plan/PLAN_1223_V4_DIAG.md)（早於任何新數字）。原 V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不因診斷而改變。
  - 已完成並通過獨立查核：Visual Swap 的配對分解、E1 的評分聚合、未訓練模型的參考值；報告第一輪修訂（摘要、控制狀態、附錄的未通過結果總表、附錄 K）。
  - 執行中：E1 的置換標籤重複 50 次（server B 的 RTX 3090 index 1，預計今晚完成，期限 12/21 08:00）；ReAP seed 0 其餘四折的置換標籤訓練（server A、D）。兩者在訓練結束前都不評估任何 test 數字。
  - 尚未做：上述兩項的評估與查核、報告第二輪、海報、一頁摘要 `diagnostics/summary.md`、各索引。
  - 留給組員：配對分解表的人工核對（補充文件要求另一位組員獨立核對一次）；先前的三項人工核對仍然有效。
- 2026-12-21 00:22：**V4 交件前的診斷（事後、探索性）完成。** 原 V4 的判定不變：G(Hybrid)、I、Δ7 暫不判定，分析 B 的機制暫不判定，E2 的讀法不變；沒有拿置換標籤的 I 去減真實標籤的 I。
  - 完成並通過獨立查核：E1 的置換標籤重複（N = 50，k = 50，評估只跑一次；控制不穩成立，偏移重現與原單次結果在尾端不成立，聚合方式只列表）；ReAP seed 0 其餘四折的置換（逐折描述，不合併）。
  - 報告第二輪（`a77dcd7`，35 頁，正文到第 7 頁）與海報（`cb01c43`）已更新，**尚未經過獨立查核**（00:34 更新：兩份查核都已通過，見下一則）。
  - 一頁摘要 [`diagnostics/summary.md`](../../audit/results/final_1223_v4/diagnostics/summary.md)（新舊結果分列）、檢查總表 [`diagnostics/checks.md`](../../audit/results/final_1223_v4/diagnostics/checks.md)、索引 [`12_v4_diagnostics/README.md`](../experiments/12_v4_diagnostics/README.md) 已寫；`docs/experiments/README.md`、頂層與 `complementarity/` 的 README、`docs/archive/README.md` 已加上對應的列。
  - 沒有處理的 minor（不影響數字）：`swap.md` 與 V3 正式列的差寫成浮點讀法的值；`aggregation.csv` 的 points 欄以 17 位有效數字寫出。見 `checks.md` 第 7 節。
  - 留給組員：配對分解表的人工核對（報告附錄 K.1 在核對前就放入，附錄沒有寫出這點）；先前的三項人工核對；是否另請查核報告第二輪與海報；交件後是否刪除 server 上的置換模型檔與畫面快取。
- 2026-12-21 00:34：**報告第二輪與海報的獨立查核通過，依查核意見修訂（事後、探索性）。** 兩份查核：數字（[`v4d_report_numbers.md`](../experiments/05_audit/v4d_report_numbers.md)，`41bc3ee`）通過，0 個 major、1 個 minor、3 個 nit；用詞與規則（[`v4d_report_text.md`](../experiments/05_audit/v4d_report_text.md)，`7e92854`）通過，0 個 major、7 個 minor、5 個 nit。
  - 修訂（只改文字，沒有任何數字、描述用詞的結果或 V4 的判定改變）：正文 E1 段與海報 E1 註腳改用描述用詞的固定英文名稱，正文加上跨 replicate 分布的條件與指向 K.2 的參照；附錄 J 的指標句註明不含其他初始化；時間表與 K.3 加上第 4.7 節加入的時間（12/20 16:35）；K.3 的檢查段改指正確的檔案；K.4 的裝置一句改為只量過一個模型；海報四處事後內容加上 exploratory；Table 8 的 I 列加上 (b) 的次數；Table 37 的表註寫出完整路徑（由 `v4d_report_numbers.py` 產生，`--check` 通過，巨集不變）。
  - 報告 35 頁，正文到第 7 頁，0 個 overfull、0 個未定義的參照；先前呼叫的巨集 id 都還在；海報一頁、版面不變（E1 註腳為了放得下而縮短，仍是 9 行）。
  - 沒有處理的 nit：`summary.md` 印出超過一頁；Table 38 排在 Table 37 之前與第 32 頁左欄的間距。細節見 [`checks.md`](../../audit/results/final_1223_v4/diagnostics/checks.md) 第 6 節。
- 2026-12-21 00:42：**診斷回合的最終查核通過**（[`v4d_final.md`](../experiments/05_audit/v4d_final.md)，0 個 major、2 個 minor、4 個 nit）。沒有任何數字、讀法或狀態改變。
  - 依查核補上的文字：`prereg.md` 的「事後、探索性」說明；報告附錄 K.1 寫明另一位組員對配對分解表的人工核對尚未完成（核對後請改掉那一句）；K.4 的裝置一句寫得更精確；`summary.md` 縮短。報告重建後仍是 35 頁，正文到第 7 頁。
  - server 上這一回合的工作都已結束，tmux session 已關閉；置換 replicate 的模型檔、ReAP 四折的置換標籤模型與畫面快取保留，交件後是否刪除由組員決定。
  - **留給組員**：配對分解表的人工核對；V4 的三項人工核對；12/22 排練、12/23 交件。
- 2026-12-21 23:02：**Gated Fusion 補充實驗（凍結後追加的探索性補充）：正式訓練與單次評估完成，結果文件寫完。** 計畫 [`PLAN_GATED_FUSION.md`](../plan/PLAN_GATED_FUSION.md) 在 21:48 寫定（V4 凍結之後、任何程式與數字之前）。
  - 三組 LSTM 監控器在 c = 25 各自從頭訓練，兩個影像投影各乘上由動作與手臂狀態決定的 sigmoid gate：GF4 沒有影像，GF6 兩欄都放初始畫面，GF7 放初始畫面與當下畫面。540 次訓練（22:38:49–22:45:43）全部在 server D 的 RTX 4090 上完成；正式評估在 22:51 只執行一次（commit `40ce400`）。
  - 結果（AUROC × 100，815 對，方括號是 95% 區間）：GF4 71.9 [67.4, 76.0]、GF6 63.8 [59.5, 68.2]、GF7 68.6 [63.9, 73.0]。負對照（perm）在三項 C 都成立。C1（主比較）GF7 − GF6 = 4.8 [0.4, 8.7]，高於：只支持在這個 gate 模型下更新影像比重複初始影像更有幫助。C2 GF7 − GF4 = -3.3 [-7.3, 0.6]，無法區分。C3 GF6 − GF4 = -8.0 [-12.0, -3.9]，低於。D1–D5 僅描述。
  - 限制：perm 只有一組標籤，C1 的 perm 差值是 4.5 [-0.3, 9.3]；GF4 的有效容量較小；只有一個時點、一個 Policy。
  - 不改變先前任何數字或結論；V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不變；不與 E1、E2 合併下結論。
  - 文件：[`summary_zh.md`](../../complementarity/results/gated_fusion/summary_zh.md)（含可貼進 RQ4 的段落）、[`13_gated_fusion/README.md`](../experiments/13_gated_fusion/README.md)、結果資料夾的 [`README.md`](../../complementarity/results/gated_fusion/README.md)。結果的獨立重算記錄在 [`gf_results.md`](../experiments/05_audit/gf_results.md)（結果見下一則）。
- 2026-12-21 23:14：**Gated Fusion 補充實驗（凍結後追加的探索性補充）：兩份獨立查核通過，依意見補上紀錄。** 沒有任何數字或判讀改變。
  - 結果的獨立重算（計畫第 5 節步驟 7）：[`gf_results.md`](../experiments/05_audit/gf_results.md)（`993b5c3`）通過，0 個 major、0 個 minor、2 個 nit；OOF 分數、配對值與兩張結果表逐位元相同，判讀相同。
  - 結果文字、報告與海報的查核：[`gf_final.md`](../experiments/05_audit/gf_final.md)（`3afc568`）通過，0 個 major、5 個 minor、6 個 nit。
  - 報告與海報（`2040bdf`，23:03）：報告加上附錄 L 與時間表三列，數字都由巨集印出；正文沒有加句（加了正文就到第 8 頁）；海報在 Stage 3 加一句。這個 commit 早於結果查核（`993b5c3`，23:06）三分鐘，不符計畫第 9 節的順序；查核後數字沒有改變。記在計畫第 11 節。
  - 依查核補上：各文件寫明兩份查核的結果並改成連結；摘要的限制加上 `12_v4_diagnostics` 的連結；報告附錄 L 寫明重算通過、Status 一句改為「沿用 V4 備案的設計」以免誤讀成備案啟動，表 42 的判讀欄加寬；計畫第 11 節更正署名行的說明（`sync.sh` 一律附上 `commit_trailer.txt`，所以那幾個 commit 兩組署名行都有）。
- 2026-12-21 23:21：**Gated Fusion 補充實驗：收尾的文字與版面修改（凍結後追加的探索性補充）。** 沒有任何數字或判讀改變。
  - 海報的那一句改成同時列出 C1（+4.8 [+0.4, +8.7]，above zero）與 C2（−3.3 [−7.3, +0.6]，cannot be distinguished from zero），仍在 Stage 3 的框內。
  - 報告：正文 E2 那一句後面加上括號指向附錄 L（正文仍到第 7 頁）；附錄的導覽段與附錄 J 各加一句指向附錄 L。38 頁，0 個 overfull、0 個未定義的參照，三支數字檢查都通過。
  - 摘要在可貼進 RQ4 的段落後面附上一句可選的說明。
  - 留給組員：是否採用可貼進 RQ4 的段落；人工核對（[`13_gated_fusion/README.md`](../experiments/13_gated_fusion/README.md) 第 10 節）；交件後是否刪除 server 上本實驗的模型檔與測試用的合成檔（共約 2.4 GB）。
- 2026-12-22 13:59：**新一回合開始：訓練輪次與資料量的補充實驗、報告依四個研究問題改寫、A0 海報重做**（組內 12/22 的交接檔）。計畫 [`PLAN_GF_LEARNING.md`](../plan/PLAN_GF_LEARNING.md) 在 13:46 寫定並 commit（`6e9746a`），早於本回合任何程式與數字；作者的整理稿 [`../研究報告整理.md`](../研究報告整理.md) 原樣放入；`6242152` 的報告與海報 PDF 封存在 `docs/archive/`。
  - 實驗與文件兩條線同時進行；目前都沒有任何新數字。
  - PowerPoint 版海報暫緩：需要的工具（LibreOffice、python-pptx）本機沒有，安裝被自動檢查擋下，等使用者決定。
- 2026-12-22 14:53：文件線第一部分完成。整理稿 205 個數字逐一對回結果表：200 個相符，4 個是定義或示意，1 個沒有來源（「40 公分」的舉例，報告不採用），沒有數值不同的。英文報告草稿 `main_rq4.tex`（42 頁，正文到第 7 頁）與海報 LaTeX 版草稿 `poster_v5.tex`（A0）都通過獨立查核，各經過一輪修正。整理稿裡 19 處說法比結果表能支持的更強，報告改用結果表能支持的寫法，清單在兩份 ledger 的第 4 節。兩個新實驗還沒有任何結果。
- 2026-12-22 15:22：PowerPoint 版海報草稿 `docs/poster/poster_v5.pptx` 完成（原生文字框與圖形，沒有圖片），結構查核通過；尚未在 PowerPoint 開啟，也還沒有匯出的 PDF。正式訓練已啟動，K1 完成 420 / 540。
- 2026-12-22 17:10：正式訓練 `gf_learning_v1` 在 17:01 完成，2,460 / 2,460 次，四批（含原本列為有餘裕才做的另外兩組資料子集與另外四組置換）都完成，早於 19:30 的截止時間。評估端第二輪查核通過。單次正式評估與後續文件已啟動；到此為止還沒有任何新結果的數字。
- 2026-12-22 17:48：**新實驗的結果出來了**（單次正式評估，17:12）。訓練更久（A）或訓練資料量不同（B）之下，GF7 − GF4 的變化都無法與零區分：A-DD = +0.4 [−0.4, +1.3]（GF7 自己的變化 0.0 [0.0, 0.0]、GF4 −0.4 [−1.3, +0.4]），B-DD = +0.0 [−4.8, +4.9]（GF7 +7.2、GF4 +7.2，僅描述），兩項都加註「對照不穩定」；GF7 − GF4 本身在 100 輪訓練下是 −2.8 [−6.8, +1.0]（對照不穩定），在四分之一資料下是 −2.9 [−7.5, +1.7]（沒有註記），也都無法區分。8 項裡有 7 項的對照在五組置換之間不穩定，已加註。獨立重算找到一個寫表的錯誤（`tables_zh.md` 4 格），結果檔本身與重算一致；修正與總查核進行中。
- 2026-12-22 18:43：**本回合的交付完成，剩一項留給組員。** 報告（四個研究問題，49 頁）、A0 海報（LaTeX 與 PowerPoint 兩套來源）、繁中整理稿更新版、新實驗的結果與文件都在交付路徑，清單、已驗證與未完成的項目寫在 [`../HANDOFF_STATUS.md`](../HANDOFF_STATUS.md)。沒有完成的是 `docs/poster_from_pptx.pdf` 與 PowerPoint 版的預覽圖：PowerPoint 版尚未實際開啟過，要由組員用 PowerPoint 開啟並匯出。
- 2026-12-22 19:01：**收尾複查找到的問題已修正。** 三份獨立複查（報告的修正、狀態檔的逐句核對、交件壓縮檔）的結果：報告的修正都成立；結果摘要 `summary_zh.md` 有三處讀法旁邊缺「對照不穩定」（已補）；狀態檔有 4 項 major（開頭的結論句沒有並列兩組各自的變化與註記、本檔 L3 與 17:48 那一條同樣的問題、把換稿後的檢查寫成已全部通過、沒有交代 PowerPoint 版的預覽圖），都已改掉；壓縮檔通過。另外補了 LaTeX 版海報的兩張局部放大圖。
- 2026-12-22 19:08：**第三輪複查的問題已修正。** 第三輪把所有報告新結果的文件逐處看過：數字、區間與正負號都與結果表一致，A-DD、B-DD 都與兩組各自的變化並列；還剩一句（`14_gf_learning/README.md`，A-OWN4）讀法旁邊缺「對照不穩定」，已補上。狀態檔的第二次核對確認先前的問題大多已改掉（第一次的第 3 項 major 只改了一部分，就是下面新找到的第一項），新找到的幾項（引用了當時還不存在的第三輪紀錄、`--check` 的個數、匯出檔要先 commit 才會進壓縮檔等）也已改掉。四台 GPU 伺服器都沒有可用的 LibreOffice（查過）。
- 2026-12-22 19:18：**換稿後的檢查第四輪通過**（`gfl_swap.md`，`68f4e42`；0 major、1 minor、4 nit，小問題已改）。檢查者用程式掃過所有文件中 123 處寫到讀法的地方，沒有任何一處缺「對照不穩定」；報告重建 49 頁、參考文獻從第 8 頁開始、與交付的 PDF 逐字相同；交件壓縮檔兩次建置逐位元相同，解壓後可單獨編譯。本回合剩下的只有留給組員的事：用 PowerPoint 開啟 `docs/poster.pptx`、匯出 `docs/poster_from_pptx.pdf` 與它的預覽圖（見 [`../HANDOFF_STATUS.md`](../HANDOFF_STATUS.md) 第 5、10 節）。
