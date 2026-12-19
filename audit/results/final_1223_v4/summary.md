# 第四階段（V4）繁中摘要：已完成、未完成與暫不判定

寫於 2026-12-20 00:43（台北時間）。這份摘要不產生新數字：每個數字都從正式結果表 [`v4_table.csv`](v4_table.csv) 照抄，後面附它的 `id`。數字是同場景 AUROC 或其差值，單位 points（AUROC × 100），方括號是 95% 區間（任務內以場景為單位重抽 2,000 次）；由未進位的值進位一次。

## 1. V4 是什麼、目前的狀態

V4 是第四階段，也是期末交件前的最後一個階段。它做兩件事：(1) 把報告與海報改成三段講法（為什麼要從同一起點重做、加入影像有沒有幫助、哪些因素可能限制影像的價值），標題是 *What Does Vision Add Beyond Actions?*；(2) 在 Mid（c = 25）新增兩項**探索性**（exploratory）實驗：E1 檢查訓練目標（在 BCE 之外加入同起點的 Pairwise Ranking Loss，稱為 Hybrid），E2 檢查模型架構（換一個有文獻依據的外部方法，依規則選定 ReAP，官方程式的改寫）。兩項實驗是在看過 Mid 的移動量分析與影像替換結果之後才提出的，重用同一批 rollout，不是獨立驗證。設定、檢查與判讀規則在任何 V4 的 test 數字之前寫定：計畫 [`docs/plan/PLAN_1223_V4.md`](../../../docs/plan/PLAN_1223_V4.md)（2026-12-19 14:28 commit）與它第 8 節的日期紀錄（E2 的改寫 14:43、外洩檢查 16:43，都早於任何 test 分數）。設定與版本的完整紀錄在 [`exp1_ranking.md`](../../../docs/experiments/11_final_v4/exp1_ranking.md)、[`exp2.md`](../../../docs/experiments/11_final_v4/exp2.md)、[`external_method.md`](../../../docs/experiments/11_final_v4/external_method.md)、[`e1/manifest.json`](e1/manifest.json) 與 [`e2/manifest.json`](e2/manifest.json)。

狀態：兩項實驗都已完成並通過獨立查核；報告與海報已換成三段講法的版本（V3 的 PDF 存在 [`docs/archive/`](../../../docs/archive/README.md)）。E1 的主要量依事先寫定的規則暫不判定；E2 只能比較整套方法。先前各階段的數字與判讀都沒有改變。組員的人工核對（第 6 節）尚未做。

## 2. 主要數字

讀法用固定的字：區間下界高於參考值寫「高於」，上界低於參考值寫「低於」，其餘寫「無法區分」；規則判為不能解讀的量寫「暫不判定」，不加讀法。AUROC 的參考值是 50，差值的參考值是 0。所有列都在同一組 815 對（151 個場景、10 個任務）上，外洩檢查的兩列除外。

### 2.1 E1：同起點 Ranking（Hybrid = BCE + 0.5 × Ranking 項）

| 量 | id | 配對數 | 值 [95% 區間] | 讀法 |
|---|---|---|---|---|
| M4，BCE（既有的 OOF 分數） | `V4-E1-BCE-M4` | 815 | 69.6 [64.9, 74.0] | 高於 50 |
| M6，BCE | `V4-E1-BCE-M6` | 815 | 63.1 [58.8, 67.6] | 高於 50（M6 只作描述） |
| M7，BCE | `V4-E1-BCE-M7` | 815 | 66.4 [61.6, 71.0] | 高於 50 |
| M4，Hybrid | `V4-E1-HYB-M4` | 815 | 70.4 [65.8, 74.8] | 高於 50 |
| M6，Hybrid | `V4-E1-HYB-M6` | 815 | 64.0 [59.7, 68.2] | 高於 50（M6 只作描述） |
| M7，Hybrid | `V4-E1-HYB-M7` | 815 | 68.3 [63.9, 72.6] | 高於 50 |
| G(BCE) = M7 − M4 | `V4-E1-G-BCE` | 815 | −3.1 [−7.7, +1.3] | 無法區分 |
| G(Hybrid) | `V4-E1-G-HYB` | 815 | −2.1 [−6.5, +2.3] | 暫不判定 |
| **I = G(Hybrid) − G(BCE)（唯一的主要量）** | `V4-E1-I` | 815 | +1.0 [−2.8, +5.2] | 暫不判定 |
| Δ4 = M4 的 Hybrid − BCE | `V4-E1-D4` | 815 | +0.9 [−2.5, +4.0] | 無法區分 |
| Δ6 = M6 的 Hybrid − BCE | `V4-E1-D6` | 815 | +0.9 [−1.9, +3.6] | 無法區分（只作描述，沒有置換控制） |
| Δ7 = M7 的 Hybrid − BCE | `V4-E1-D7` | 815 | +1.9 [−0.8, +4.5] | 暫不判定 |
| J = G(SS-c) − G(ST-c)（同起點對同任務、不同起點的 Ranking） | `V4-E1-J` | 815 | −2.4 [−6.3, +1.7] | 只並列（判讀表沒有套用）；區間包含 0 |

決定狀態的置換標籤列（任務內置換，train 與 validation 各自打亂；用真實標籤的 815 對評估）。這些列的用詞只描述控制本身：

| 量（置換標籤） | id | 配對數 | 值 [95% 區間] | 區間用詞 | 對應的條件 |
|---|---|---|---|---|---|
| Hybrid M4 | `V4-E1-PERM-HYB-M4` | 815 | 52.7 [49.3, 56.2] | 無法區分 50 | (a) 成立（下界不高於 50） |
| Hybrid M7 | `V4-E1-PERM-HYB-M7` | 815 | 46.5 [42.9, 50.0] | 低於 50（上界 0.49980，進位後印成 50.0） | (a) 成立 |
| G(Hybrid) | `V4-E1-PERM-G-HYB` | 815 | −6.2 [−11.2, −1.1] | 低於 0 | (b) 未成立（區間不含 0） |
| I | `V4-E1-PERM-I` | 815 | −7.0 [−12.7, −1.2] | 低於 0 | (c) 未成立 |
| M4：Hybrid − 權重 0 | `V4-E1-PERM-D4` | 815 | +2.7 [−1.0, +6.3] | 無法區分 0 | M4 的 (d) 成立 |
| M7：Hybrid − 權重 0 | `V4-E1-PERM-D7` | 815 | −4.3 [−8.5, −0.0] | 低於 0（上界 −0.00019，進位後印成 −0.0） | M7 的 (d) 未成立 |

### 2.2 E2：外部方法 ReAP（官方程式的改寫）

| 量 | id | 配對數 | 值 [95% 區間] | 讀法 |
|---|---|---|---|---|
| ReAP | `V4-E2-REAP` | 815 | 71.1 [66.8, 75.1] | 高於 50 |
| ReAP − M4 | `V4-E2-REAPmM4` | 815 | +1.6 [−2.6, +5.6] | 無法區分（整套方法的比較） |
| ReAP − M7 | `V4-E2-REAPmM7` | 815 | +4.7 [+0.3, +9.2] | 高於 0（整套方法的比較，不能歸因於影像或任何單一因素） |
| 外洩檢查：置換標籤重訓的 ReAP（fold 0、seed 0） | `V4-E2-PERM-F0S0` | 170 | 30.0 [16.5, 43.4] | 低於 50（只作描述） |
| 同一組 170 對上真實標籤的 ReAP（fold 0、seed 0，並列） | `V4-E2-TRUE-F0S0` | 170 | 70.6 [55.6, 83.3] | 高於 50（只作描述） |

## 3. 已完成

| 項目 | 檔案 |
|---|---|
| 計畫與事先寫定的規則（早於任何 V4 數字）與之後的日期紀錄 | [`docs/plan/PLAN_1223_V4.md`](../../../docs/plan/PLAN_1223_V4.md) |
| 設定與版本（commit、輸入檔雜湊、設定、偏離紀錄） | [`e1/manifest.json`](e1/manifest.json)、[`e2/manifest.json`](e2/manifest.json) |
| 逐次訓練紀錄：E1 的 908 次訓練（Hybrid 180、SS-c 與 ST-c 240、置換與 Bernoulli 標籤 480、C1 的權重 0 重訓 8）；E2 的 32 列（15 個 fold × seed 各兩個 stage，外洩檢查兩個 stage） | [`e1/fits.csv`](e1/fits.csv)、[`e1/histories.json.gz`](e1/histories.json.gz)、[`e2/fits.csv`](e2/fits.csv) |
| OOF 分數與逐對結果（815 對的每個 seed 的配對值） | [`e1/oof_scores.csv.gz`](e1/oof_scores.csv.gz)、[`e1/by_pair.csv.gz`](e1/by_pair.csv.gz)、[`e2/oof_scores.csv.gz`](e2/oof_scores.csv.gz)、[`e2/by_pair.csv.gz`](e2/by_pair.csv.gz)、[`e2/perm/by_pair_f0.csv.gz`](e2/perm/by_pair_f0.csv.gz) |
| G 與 I 的區間（以及所有其他量；同一組重抽上逐次計算差值） | [`v4_table.csv`](v4_table.csv)、[`e1/table_e1.csv`](e1/table_e1.csv)、[`e1/estimates.csv`](e1/estimates.csv)、[`e2/table_e2.csv`](e2/table_e2.csv)、[`e2/estimates.csv`](e2/estimates.csv) |
| 控制與檢查：E1 的 C1（權重 0 逐位元重現，CPU 與 GPU）、C2（單元測試）、C3（場景不跨分區）、C4（置換標籤）、C5（815 對與既有數字重現）、配對池；E2 的外洩檢查與程式檢查 | [`e1/checks.md`](e1/checks.md)、[`e1/unit_tests.json`](e1/unit_tests.json)、[`e1/c1_cpu.json`](e1/c1_cpu.json)、[`e1/c1_gpu.json`](e1/c1_gpu.json)、[`e1/c3.json`](e1/c3.json)、[`e1/pair_pool.csv`](e1/pair_pool.csv)、[`e2/checks.md`](e2/checks.md)、[`e2/checks.json`](e2/checks.json) |
| 外部方法的來源與限制（可行性七項、Foresight 排除、ReAP 的選定規則與試跑、改寫的 11 項差異、限制） | [`external_method.md`](../../../docs/experiments/11_final_v4/external_method.md)、[`exp2.md`](../../../docs/experiments/11_final_v4/exp2.md) 第 5–7 節、[`e2/manifest.json`](e2/manifest.json) |
| 主圖：M4、M6、M7 在 BCE 與 Hybrid 下的水準、差值、G 與 I（計畫第 5 節的主圖）；報告附錄 J 的圖（兩項實驗的水準，含 ReAP）；報告 Fig. 2（BCE 的監控器） | [`figures/fig_v4_e1.pdf`](figures/fig_v4_e1.pdf)、[`figures/fig_v4_added.pdf`](figures/fig_v4_added.pdf)、[`figures/fig_v4_main.pdf`](figures/fig_v4_main.pdf)、[`figures/values.json`](figures/values.json) |
| 報告與海報改成三段講法（保留原 RQ 編號、預先約定與結果；數字由巨集印出）：報告 29 頁、正文到第 7 頁；海報 A0 一頁 | [`docs/report.pdf`](../../../docs/report.pdf)、[`docs/poster.pdf`](../../../docs/poster.pdf)、原始檔 `docs/report/main.tex`、`docs/poster/poster.tex`、巨集 `docs/report/v4_numbers.tex` |
| 獨立查核（另一個 agent 用自己的程式重算） | [`v4_e1_numbers.md`](../../../docs/experiments/05_audit/v4_e1_numbers.md)、[`v4_e1_code.md`](../../../docs/experiments/05_audit/v4_e1_code.md)、[`v4_e1_timing_gpu.md`](../../../docs/experiments/05_audit/v4_e1_timing_gpu.md)（主流程自己做，沒有另一個 agent 覆核）、[`v4_e2.md`](../../../docs/experiments/05_audit/v4_e2.md)；報告與海報換版之後的總檢查 [`v4_final.md`](../../../docs/experiments/05_audit/v4_final.md)（1 個 major、2 個 minor、2 個 nit，處理方式見本文最後一節「查核後的修正」） |

## 4. 暫不判定

| 量 | 原因（一句） |
|---|---|
| I = G(Hybrid) − G(BCE)（`V4-E1-I`） | 置換標籤下 G(Hybrid) 與 I 的區間都不含 0，差值條件 (b)、(c) 未成立。 |
| G(Hybrid)（`V4-E1-G-HYB`） | 置換標籤下 G(Hybrid) 的區間不含 0，差值條件 (b) 未成立。 |
| M7 本身的變化 Δ7（`V4-E1-D7`） | 置換標籤下 M7 的 Hybrid − 權重 0 的區間不含 0，M7 的條件 (d) 未成立。 |
| 第二階段的 One-Update 比較（Mid 多看一張新畫面） | 打亂標籤後兩個分支都高於隨機，標籤置換的控制未通過；V4 沒有更動這個判定。 |
| 第三階段 analysis B 的機制（換入的畫面來自相同或相反結局，結果是否不同） | 依事先寫定的規則，低錯配的一半中 D 的區間包含 0，而相反結局的 donor 錯配較大，所以機制暫不判定；V4 沒有更動。 |

控制未通過不是支持或反對訓練目標有效果的證據；這些量的數字照樣報告，只是不寫讀法。

## 5. 只作描述

- J 與內部對照的其他列（SS-c、ST-c；`V4-E1-J`、`V4-E1-G-SSC`、`V4-E1-G-STC` 等）：判讀表沒有套用，只並列。被標為「無法重配」而捨去的抽樣比例也只並列（`V4-E1-DROP-SHARE-RUN`、`-F0` 到 `-F4`）。
- Bernoulli 標籤的各列（`V4-E1-BERN-*`）：只在水準條件 (a) 未成立時才用來診斷；(a) 成立，所以只並列，不寫第二種讀法。
- M6 的各列與 Δ6：M6 沒有置換控制。
- E2 的外洩檢查（`V4-E2-PERM-F0S0`，一折、一個 seed）：低於 50，沒有看到 test 成敗外洩使分數偏高的跡象，但它也不在隨機水準。事後依 episode 長度做的描述（[`exp2.md`](../../../docs/experiments/11_final_v4/exp2.md) 第 10 節，[`e2/perm/length_check.json`](e2/perm/length_check.json)，沒有重訓）沒有支持「訓練目標用了未置換的 episode 長度」這個解釋，也沒有排除它；原因未知。
- E2 的裝置效應：查核者在另一個型號的 GPU 上重新評分 fold 0、seed 0，逐次分數略有不同、該折一對的配對值改變，三個讀法不變；其餘 8 個在不同型號上評分的 fold × seed 沒有量測（[`exp2.md`](../../../docs/experiments/11_final_v4/exp2.md) 第 5 節）。
- 每個 seed 的 ReAP（`V4-E2-REAP-S0`、`-S1`、`-S2`）與 E2 的參考列（`V4-E2-REF-M4`、`V4-E2-REF-M7`，即既有的 M4、M7）。

## 6. 未完成或沒有做

| 項目 | 狀態與原因 |
|---|---|
| E2 的備案 Gated Fusion | 沒有做。依計畫第 4.2 節的規則，ReAP 的試跑通過，備案不需要。 |
| Foresight | 排除。程式仍標示 TBD，而且要從頭訓練 World Model（[`external_method.md`](../../../docs/experiments/11_final_v4/external_method.md)）。 |
| E2 外洩檢查低於 50 的原因 | 沒有用重訓檢驗；只有第 5 節的事後描述。 |
| E1 置換控制的第二次置換 | 每個 fold × seed 只有一組置換；控制的區間只重抽場景，不含置換與訓練的變異。計畫沒有要求第二次置換，沒有做。 |
| 組員（C）的人工核對 1：從 Mid 的 815 對重建 NEAR，確認 408 對、110 個場景、M7 為 54.0 | 未做（計畫規定由組員做，不由 agent 代做）。指令與預期輸出在 [`progress.md`](../../../docs/experiments/10_final_v3/progress.md) 第 8 節（預期 815、408、True，0.54003…、110）。 |
| 組員的人工核對 2：逐列核對補充分析 (d) 的區間上界 | 未做。指令與預期值在同一份文件第 8 節的「(d) 每一列」。 |
| 組員的人工核對 3：從逐對檔重算一格與 I | 未做。只用標準函式庫的片段在 [`exp1_ranking.md`](../../../docs/experiments/11_final_v4/exp1_ranking.md) 的「給組員的人工核對」一節；預期輸出 `815 151 0.6830265848670756 0.010224948875255623`（Hybrid M7 的 68.3 與 I = +1.0）。 |
| 12/22 排練、12/23 交件 | 組員的工作，不在 agent 的範圍內。 |

逐項對照組內 V4 規劃的交付與統計規格（附錄「最低執行規格」第 1–5 點與正文第 1–4 節）：

| 規劃的項目 | 狀態 | 在哪裡 |
|---|---|---|
| 資料：BCE 沿用 3,000 筆的分折；Ranking 與評估只用 E（2,750 筆、902 敗）；五折按場景、三個 seed；訓練對只在該折 train、兩端都有完整 25 次觀察；測試 815 對、151 個場景 | 完成 | `exp1_ranking.md` 第 2–3 節；`e1/pair_pool.csv`、`e1/c3.json`；C5 |
| Loss：逐次 masked BCE；s = 前 25 次有效呼叫的最大 logit（先遮掉 padding）；Hybrid = BCE + 0.5 × mean(softplus(s_success − s_failure))；每步 64 筆 BCE 加 16 對；λ 固定；選模用 validation BCE；測試取最大 sigmoid | 完成 | 計畫第 3.2 節；`e1/unit_tests.json`；查核 `v4_e1_code.md` |
| 檢查：λ = 0 重現 M4、M7 的一折一 seed；同分時 Ranking Loss 為 log 2；提高失敗端分數降低損失；場景不跨分區；Hybrid M4、M7 的任務內置換（train、validation 各自打亂，重建訓練對，test 不動）；未通過者暫不判定 | 完成；置換控制未通過，相關的量暫不判定 | `e1/c1_cpu.json`、`e1/c1_gpu.json`、`e1/unit_tests.json`、`e1/c3.json`、`e1/checks.md`；第 2.1 節 |
| 不確定性：只讀 OOF 分數；配對值 1 / 0.5 / 0（容許值 1e−6）；先平均三個 seed 再平均配對；I 在同一組配對上計算；任務內按場景重抽 2,000 次（seed 20261118）；不把兩個區間的端點相減 | 完成 | `v4_eval.py`、`v4_reap_eval.py`；`e1/estimates.csv`、`e2/estimates.csv` |
| 交付：設定與版本、逐次訓練紀錄、逐對結果、G 與 I 的區間、控制檢查、外部方法來源與限制、主圖、繁中摘要 | 完成。計畫第 5 節列了頂層的 `manifest.json`；實際是 `e1/manifest.json` 與 `e2/manifest.json` 各一份，沒有另寫頂層的檔 | 第 3 節 |
| 內部對照：M4、M7 的同任務 Ranking，出現次數與預算可比；不能完整重配時在可重配的共同子集上比較 | 完成（每折都有任務只剩一個場景，所以用共同子集；SS-c 與 ST-c 都訓練） | `exp1_ranking.md` 第 6 節 |
| E2：最多一個方法；限時可行性檢查；一折一 seed 的試跑；保留原訓練目標；相同切分、Mid、相同配對；只看當下的影像與動作；標明改寫；原法排除資料時在同一子集重算 M4、M7 | 完成；ReAP 沒有排除任何配對（815 對都有分數），M4、M7 的既有數字重現 | `external_method.md`、`exp2.md` 第 4 節 |
| 報告：三段講法（約 20 / 45 / 35%）；正文一張配對示意圖、一張 M4 / M6 / M7 主圖、一張精簡的追加實驗表；保留 Visual Swap 的錯配限制與移動量分析；正文簡述兩項 Early 預先約定比較；其餘放附錄；One-Update 維持暫不判定 | 完成，但比例取決於怎麼算。LaTeX 原始檔中兩個 `\section` 之間以空白分隔的字數（含註解）是 502 / 1,181 / 1,060，約 18 / 43 / 39%；去掉註解與巨集、含圖說時約 19 / 42 / 39%；**只算正文（去掉圖與表）時 Stage 3 比 Stage 2 長**（查核者算 405 / 805 / 875，約 19 / 39 / 42%），不符合規劃的約 20 / 45 / 35%。是否接受由組員決定；數字與讀法不受影響 | `docs/report/main.tex`（Fig. 1、Fig. 2、Table 3；App. J） |
| 不重跑 Cross-seed 或 Visual Swap，不加新的 Policy、Dataset、Cross-Attention 或超參數掃描；NEAR / FAR 沿用 | 遵守 | 計畫第 7 節 |
| 12/21 18:00 凍結新增實驗 | 遵守：E1 與 E2 的訓練都在 12/19 完成 | 計畫第 8 節的日期紀錄 |

## 7. 不能說的話

- 不能寫「Vision 無用」，也不能把「無法區分」寫成「相同」或「沒有差別」。
- E1 既不支持也不排除「訓練目標限制了影像的價值」：I、G(Hybrid)、Δ7 暫不判定，控制未通過不是任何方向的證據。不能說加入同起點 Ranking 項提升、降低或沒有改變影像增益，也不能把任何變化歸因於「同起點」。
- E2 只比較整套方法：ReAP 沒有不含影像的版本，而且與 M7 在影像編碼器、輸入、訓練目標與 checkpoint 選擇上都不同，所以 ReAP − M7 高於 0 不能歸因於更好地使用影像，也不能歸因於任何單一因素；ReAP − M4 也不能說明影像有沒有額外效益。E2 沒有說明架構是否限制了影像的價值。
- E1 與 E2 不合併下結論。
- 先前各階段的數字與判讀都不改變：兩項第一階段的預先約定結果、第二階段的判讀（One-Update 暫不判定）與 V3 的判讀（自然輸入的 M7 − M4 沒有確立；B 的機制暫不判定）維持原樣。

## 8. 這個資料夾的檔案與重建方式

| 路徑 | 內容 |
|---|---|
| [`v4_table.csv`](v4_table.csv) | 正式結果表（62 個 id，都以 `V4-` 開頭；欄位與 `audit/results/final_1223_v3/main_table.csv` 相同） |
| [`summary.md`](summary.md) | 這份摘要 |
| [`e1/`](e1/) | E1 的全部結果檔；說明見 `exp1_ranking.md` 第 10 節 |
| [`e2/`](e2/) | E2 的全部結果檔（含 `scores/`、`perm/`、`pilot/`、`data/`）；說明見 `exp2.md` 第 9 節 |
| [`figures/`](figures/) | `fig_v4_main`、`fig_v4_e1`、`fig_v4_added` 的 pdf 與 png，以及 `values.json`（圖上每個數字與它的 id） |

重建（本機，只需要 Python 標準函式庫）：

```bash
python3 -B complementarity/scripts/v4_summary.py                 # v4_table.csv（由 e1/table_e1.csv、e1/readings.json、e2/table_e2.csv 產生）
python3 -B complementarity/scripts/v4_summary.py --check
python3 -B complementarity/scripts/v4_report_numbers.py          # docs/report/v4_numbers.tex（再複製一份到 docs/poster/）
python3 -B complementarity/scripts/v4_report_numbers.py --check  # 第二條程式路徑重算每個巨集，並檢查 docs/report/main.tex 用到的 id
```

圖（server 上的 mirror 目錄，只用 CPU，需要 pandas 與 matplotlib；兩次執行逐位元相同）：

```bash
source complementarity/env.sh
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_figure.py \
    $COMP_WORK/out/final_1223_v4/figures --figures main,e1,added
# 本機：bash complementarity/tools/fetch_v4.sh figures，再把 pdf 複製到 docs/report/fig/（海報用 docs/poster/fig/）
```

PDF（XeLaTeX，用 tectonic）：

```bash
tectonic -X compile --outdir <輸出目錄> docs/report/main.tex     # -> main.pdf，複製為 docs/report.pdf
tectonic -X compile --outdir <輸出目錄> docs/poster/poster.tex   # -> poster.pdf，複製為 docs/poster.pdf
pdftoppm -r 36 -png -singlefile <輸出目錄>/poster.pdf <輸出目錄>/poster_preview   # -> docs/poster_preview.png
```

E1 與 E2 的訓練、評估與單元測試的指令在 `exp1_ranking.md` 第 10 節與 `exp2.md` 第 8 節。

## 查核後的修正（2026-12-20 00:56）

換版之後的總檢查 [`v4_final.md`](../../../docs/experiments/05_audit/v4_final.md) 有兩項和本檔有關：

- 第 3 節「獨立查核」一列與第 6 節原本寫 `v4_final.md`「尚待寫入」。現在第 3 節指向這份筆記，第 6 節的那一列刪除。
- 第 6 節「報告：三段講法」一列原本只寫 18 / 43 / 39%（含註解的原始檔字數），沒有說比例取決於算法。現在註明：只算正文（去掉圖與表）時 Stage 3 比 Stage 2 長（約 19 / 39 / 42%）。是否接受由組員決定。

其他修正不在本檔：頂層 `README.md` 對 I 的措辭（major）、`external_method.md` 的一個壞連結、海報 Status and limits 的一句寫法。沒有任何數字、讀法或狀態改變。

