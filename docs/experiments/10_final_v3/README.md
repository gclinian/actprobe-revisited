# 第三階段（v3）結果索引

**地位：探索性（exploratory）。** v3 的分析在看過第一、二階段的結果之後才提出，重用同一批 rollout 與已儲存的分數；規則寫在 [`docs/plan/PLAN_1223_V3.md`](../../plan/PLAN_1223_V3.md)（2026-12-17 15:54 寫定，早於任何 v3 數字）。第一階段兩個預先約定的主要結果與先前所有的結果檔都沒有更動。唯一的正式結果表是 [`main_table.csv`](../../../audit/results/final_1223_v3/main_table.csv)；下文的數字都由 [`v3_summary.py`](../../../complementarity/scripts/v3_summary.py) 從該表的列寫出（反引號中是列的 id），格式是 0–1 尺度的值 [95% CI]。完整的繁中摘要、圖說與「可以說／不可以說」在 [`summary.md`](../../../audit/results/final_1223_v3/summary.md)。

## 三個問題與結果

**RQ1：評估方式如何影響方法排名？**（項目 S；π0-FAST，SAFE 公開的 LIBERO-10 rollout，三個 SAFE split 平均，Δ = SAFE-LSTM − STAC-Single）在本專案的重現中，兩個方法的名次對配對方式敏感。Unseen 任務的 Pooled Δ 是 +0.062 [+0.027, +0.104]（`S-UNS-POOL-MEAN`），同任務 Δ 是 −0.141 [−0.234, −0.030]（`S-UNS-SAME-MEAN`，rollout 重抽、任務固定）；把任務也當成樣本的既有區間是 [−0.248, +0.064]，無法區分（`S-UNS-SAME-MEAN-TASKBOOT`）。負值主要來自 SAFE task 5：它占 split 1 的 Unseen 同任務配對的 92.72%（`S-UNS-T5-SHARE-S1`），每個 split 拿掉它之後同任務 Δ 是 +0.056（`S-UNS-SAME-LOTO-T5`）。Seen 的同任務 Δ 是 +0.010 [−0.090, +0.109]，無法區分（`S-SEEN-SAME-MEAN`）。Pooled 與同任務之間是會計恆等式，不是 Task Prior 的因果占比。STAC-Single 與 SAFE 論文的差距（Unseen 0.775 對 0.812）已找到原因：論文用逐次分數的 running mean（`S-STAC-RAW-UNS`、`S-STAC-RMEAN-UNS`、`S-STAC-PAPER-UNS`）。

**RQ2：換掉當次的分數，排序還剩多少？**（項目 A；SmolVLA × LIBERO-10，LSTM 監控器 M4 = A + P、M6 = + V₀、M7 = + V₀ + Vₜ；同任務、同測試折、不同起點的失敗 × 成功；c = 13 是 26,062 對 / 480 個場景 / 10 個任務）R = Own − Peer 是把一次執行的分數換成同一起點其他執行的分數時的損失。c = 13 時三個監控器的 R 都為正：M4 +0.034 [+0.021, +0.049]、M6 +0.015 [+0.008, +0.024]、M7 +0.019 [+0.010, +0.030]（`A-c13-R-M4`、`A-c13-R-M6`、`A-c13-R-M7`）；c = 25（15,466 對）也都為正。主要對比 K = R(M7) − R(M4) 在 c = 13 是 −0.015 [−0.025, −0.006]，為負且接近 0（`A-c13-K`），c = 25 是 −0.015 [−0.031, +0.000]，無法區分（`A-c25-K`）。K 不是視覺增益；負的 K 只描述，不轉成機制。c = 25 符合規格解讀表第 2 列：「當次執行的分數有價值，但不能把它歸因於額外的影像」。時點差（R(M4) 的 c25 − c13 是 +0.040 [+0.021, +0.060]，`A-CUT-R-M4-DIFF`）不是事先指定的分析。

**RQ3：外來畫面的成敗方向會改變排序嗎？**（項目 B；SmolVLA 的 M7，只換第 1 到 c − 1 次呼叫的當前影像；至少兩成兩敗的起點，c = 25 是 510 對 / 73 個場景 / 9 個任務）依事先寫定的規則（規格第 6 節解讀表第 4 列），c = 25 的機制**暫不判定**：低錯配一半的 D 區間包含 0，「動作與本體狀態錯配程度不同」列為替代解釋。Matched 與 Reversed 用真實結局建立人為對照，不能部署，不作因果說法。在這個前提下描述：D = Matched − Reversed 是合併所有配對後的值，c = 25 是 +0.226 [+0.123, +0.327]（`B-c25-D`）；逐對則是 296 對為正、90 對為 0、124 對為負（`B-c25-D-NPAIRS-POS`、`B-c25-D-NPAIRS-ZERO`、`B-c25-D-NPAIRS-NEG`）。Reversed 的錯配也比較大（動作距離差 +0.145 [+0.080, +0.222]，`B-c25-MIS-A-DIFF`）；只保留低錯配的一半時，D 是 +0.093 [−0.035, +0.205]，區間包含 0（`B-c25-LOWMIS-D`）。c = 13 的 D 是 +0.046 [−0.023, +0.115]，無法區分（`B-c13-D`）。加影像是否更好只由自然輸入的 M7 − M4 回答：within-scene 在 c = 13 是 −0.017 [−0.054, +0.021]、c = 25 是 −0.031 [−0.077, +0.013]，都沒有確立（`N-A-13-wi-M7mM4`、`N-A-25-wi-M7mM4`）。

## 該用哪個比較（規格第 7 節）

| 問題 | 正確的比較 | 解讀界線 |
|---|---|---|
| 換掉當次的分數有損失嗎？ | A：R = Own − Peer | 排序對當次執行的依賴，可能來自多種輸入 |
| 有影像的監控器更依賴當次執行嗎？ | A：K = R(M7) − R(M4) | 也可能是 M7 的 Peer 較低，要看絕對值 |
| 外來畫面的成敗方向會改變排序嗎？ | B：D = Matched − Reversed | 診斷模型行為，要與錯配檢查一起看 |
| 實際使用時加影像更好嗎？ | 自然輸入的 M7 − M4；M7 − M6 作補充 | 最重要的實用對照，不能用 K、D 或換圖後的降幅代替 |

A 與 B 的母體不同（A：同任務、不同起點，保留全成或全敗的場景；B：至少兩成兩敗的同一起點內），兩者不相減、不相加，也不解讀成幾種資訊的百分比。

## 文件

| 項目 | 文件 | 獨立查核 |
|---|---|---|
| Y1 鎖定資料與基準 | [`foundation.md`](foundation.md) | [`v3_foundation.md`](../05_audit/v3_foundation.md)：通過 |
| Y2 S：SAFE 與 STAC-Single | [`rq1_safe.md`](rq1_safe.md) | [`v3_safe.md`](../05_audit/v3_safe.md)：通過（4 個 minor 已修正） |
| Y3 A：Cross-seed Score Replacement | [`rq2_score_replacement.md`](rq2_score_replacement.md) | [`v3_a.md`](../05_audit/v3_a.md)：第一輪 1 個 major（時點差的說法），修正後通過 |
| Y4 B：Outcome-controlled Visual Swap | [`rq3_visual_swap.md`](rq3_visual_swap.md) | [`v3_b.md`](../05_audit/v3_b.md)：第一輪 1 個 major（「510 對的 D 都為正」的說法），修正後通過 |
| Y1–Y4 的 minor 修正 | — | [`v3_fixes.md`](../05_audit/v3_fixes.md)：通過 |
| Y5 整合 | [`summary.md`](../../../audit/results/final_1223_v3/summary.md) | [`v3_sheet.md`](../05_audit/v3_sheet.md)：第一輪 1 個 major（摘要段落用了 B 解讀表第 1 列的結論），已修正；第二輪複核通過，1 個新的 minor |
| 結果索引與三份 README | [`docs/experiments/README.md`](../README.md) 第三階段一節、本頁、`README.md`、`complementarity/README.md` | [`v3_index.md`](../05_audit/v3_index.md)：第一輪 2 個 major（`README.md` 第三階段標題項目的措辭），修正後第二輪通過 |
| 第三階段交付的總檢查 | 以上全部 | [`v3_final.md`](../05_audit/v3_final.md)：第一輪 3 個 major（B 文件把無法區分的 Original − Matched 說成「幾乎相同」；進度表把 A 解讀表第 1 列套到全部監控器；B 文件在「機制暫不判定」之前先寫 D），數字、重現與完整性三輪都通過；措辭問題在第二、三輪之後全部修正（最後幾項在進度表與規則文件的變更紀錄，2026-12-17 18:44 修正） |
| Y6 相關文獻查證 | [`related_work.md`](related_work.md)：11 篇逐篇核對，附報告可以寫的一句話與專案時間線 | [`v3_related.md`](../05_audit/v3_related.md)：通過 |
| Y6 數字巨集與報告版的圖 | [`report_assets.md`](report_assets.md)；圖在 [`report_figs/`](../../../audit/results/final_1223_v3/report_figs/) | [`v3_assets.md`](../05_audit/v3_assets.md)：通過 |
| Y6 報告（依 RQ1–RQ3 改寫） | [`docs/report.pdf`](../../report.pdf)；舊內容的去向與數字來源見 [`report_map.md`](report_map.md) | [`v3_report_numbers.md`](../05_audit/v3_report_numbers.md)：兩輪都通過；[`v3_report_exam.md`](../05_audit/v3_report_exam.md)：第一輪 4 個 major（措辭），修正後通過 |
| Y6 海報 | [`docs/poster.pdf`](../../poster.pdf)；[`poster_map.md`](poster_map.md) | [`v3_poster.md`](../05_audit/v3_poster.md)：第一輪 2 個 major，修正後通過 |
| Y6 最後一輪檢查 | 查核通過後的手動修改、三份 README、進度表；自第二階段結束以來的完整性 | [`v3_y6_final.md`](../05_audit/v3_y6_final.md)：兩部分都通過；9 個 minor 的處理見 [`report_map.md`](report_map.md) 與 [`poster_map.md`](poster_map.md) 的第 8 節 |
| 第 10 節補充分析（**not pre-specified；看過 v3 結果之後才提出；只作描述**）：(b) 進度相近配對、(a) B 的 donor 動作量分箱、(c) A 的動作量分數、(d) 可排除的效果量 | [`progress.md`](progress.md)；規則在 [`PLAN_1223_V3.md`](../../plan/PLAN_1223_V3.md) 第 10 節（2026-12-18 00:41 寫定，早於任何數字） | [`v3_progress_bc.md`](../05_audit/v3_progress_bc.md)（(b)、(c) 獨立重算）：通過，2 個 minor；[`v3_progress_ad.md`](../05_audit/v3_progress_ad.md)（(a)、(d)、正式結果表與文件）：通過，3 個 minor、3 個 nit；都已在 `progress.md` 第 9 節更正 |
| 第 10 節補充分析放進報告附錄（A、B、G.4、I.3） | [`docs/report.pdf`](../../report.pdf)；巨集 `docs/report/v3_progress_numbers.tex`；位置與巨集 id 見 [`report_map.md`](report_map.md) 第 9 節 | [`v3_progress_report_numbers.md`](../05_audit/v3_progress_report_numbers.md)（數字、建置、完整性）與 [`v3_progress_report_exam.md`](../05_audit/v3_progress_report_exam.md)（措辭、規則、版面）：都通過，沒有 blocker 或 major；小問題的處理見 [`report_map.md`](report_map.md) 第 9.1 節（那六處文字修改之後未再複核） |

## 結果檔與圖

- [`main_table.csv`](../../../audit/results/final_1223_v3/main_table.csv)：唯一的正式結果表，S、A、B、N（第一、二階段的自然輸入對照）、P（驗收）五個區塊。
- [`summary_values.json`](../../../audit/results/final_1223_v3/summary_values.json)、[`checks.md`](../../../audit/results/final_1223_v3/checks.md)、[`manifest.json`](../../../audit/results/final_1223_v3/manifest.json)。
- 各項目的結果：[`foundation/`](../../../audit/results/final_1223_v3/foundation/)、[`safe/`](../../../audit/results/final_1223_v3/safe/)、[`safe_by_task.csv`](../../../audit/results/final_1223_v3/safe_by_task.csv)、[`A/`](../../../audit/results/final_1223_v3/A/)、[`B/`](../../../audit/results/final_1223_v3/B/)。
- 第 10 節補充分析（not pre-specified，只作描述）：[`progress/`](../../../audit/results/final_1223_v3/progress/)，正式結果表 `progress_table.csv`（id 以 `PG-` 開頭），另有 `progress_matched.csv`、`b_donor_progress.csv`、`a_motion_row.csv`、`bounds.csv`、`checks.md`、`manifest.json`。
- 圖 1 [`fig1_safe_pairing.pdf`](../../../audit/results/final_1223_v3/figures/fig1_safe_pairing.pdf)（RQ1 的配對分解）、圖 2 [`fig2_score_replacement.pdf`](../../../audit/results/final_1223_v3/figures/fig2_score_replacement.pdf)（RQ2 的分數替換）、圖 3 [`fig3_visual_evidence.pdf`](../../../audit/results/final_1223_v3/figures/fig3_visual_evidence.pdf)（RQ3 的自然輸入與 B）；PNG 版在同一個資料夾，圖說在 `summary.md` 第 5 節。

## 還沒有回答的事

- 加影像是否讓監控器更好：自然輸入的 M7 − M4 在 SmolVLA 的兩個時點都無法區分，π0.5 在 c = 50 為負（−0.110 [−0.192, −0.023]，`N-F-50-M7mM4`）。v3 沒有新的證據改變這一點。
- B 的機制：c = 25 的 D 能否在錯配相當的情況下仍為正，目前的低錯配一半樣本（327 對 / 56 個場景）不足以判定；B 也無法在 π0.5 上做，因為每個起點只有 3 次重複（`P-PI05-B-SCENES` = 0）。
- RQ1 是否推廣到其他任務組合：任務層級的區間包含 0，結果依賴 SAFE task 5。
- 第二階段的 One-Update 仍是「暫不判定」（`N-D-main`）。
