# 數字清單 A：整理稿的數字對回結果表（摘要、一、二、三.1、三.2、附錄 B、資料來源）

- 寫定時間：2026-12-22 14:12（台北時間）。
- 範圍：作者整理稿 [`docs/研究報告整理.md`](../../研究報告整理.md) 的摘要、一 研究動機、二 研究方法、三.1（RQ1）、三.2（RQ2）、附錄 B、研究方法補充與資料來源。三.3、三.4、附錄 A 由清單 B 處理。
- 依據：[`PLAN_GF_LEARNING.md`](../../plan/PLAN_GF_LEARNING.md) 第 8 節（整理稿的每個數字先對回結果表，建立數字清單，含出處與巨集 id）；判讀規則以 `docs/report/main.tex` 附錄「Status of the analyses and reading rules」為準。
- 產出：
  - [`ledger_A.csv`](ledger_A.csv)：一個數字一列（130 列），欄位 draft_section, draft_text, quantity, draft_value, source_file, source_key, unrounded, rounded, match, macro_id, macro_file, status, population, qualifier, note。
  - 巨集檔 `docs/report/qa_numbers.tex`（與 `docs/poster/qa_numbers.tex` 逐位元相同），由 [`complementarity/scripts/rqa_report_numbers.py`](../../../complementarity/scripts/rqa_report_numbers.py) 產生；133 個 id、285 個巨集，id 一律以 `QA-` 開頭。
  - 時間曲線的數據 [`data/stac_time_curve.csv`](data/stac_time_curve.csv)，由 [`complementarity/scripts/rqa_time_curve.py`](../../../complementarity/scripts/rqa_time_curve.py) 產生。
  - 兩份從伺服器上未進 repo 的結果表複製出來的小表：[`data/rqa_audit_cv_seen.csv`](data/rqa_audit_cv_seen.csv)、[`data/rqa_scene_decomp.csv`](data/rqa_scene_decomp.csv)，由 [`data/rqa_extract_server.py`](data/rqa_extract_server.py) 產生。

## 1. 做法

1. 逐句讀整理稿範圍內的每個數字（含表格、圖說、計數與設計常數），找出能讀機器的結果檔（csv / json）與存放未四捨五入值的那一列、那一欄。起點是整理稿最後的連結、既有巨集檔每個定義後面的註解，以及 `docs/experiments/**`。
2. 兩張表只在伺服器上（早期稽核的 run 目錄）：`results/audit_CV/metrics_summary.csv`（五種設定的跨任務配對數、ActProbe 的 seed 平均）與 `results/rep_decomp/decomp_smolvla.csv`（同任務配對拆成同場景與跨場景）。repo 裡只有它們的 markdown 摘要。我用 `rqa_extract_server.py`（只用 csv 模組，在伺服器上以 CPU 執行，輸出寫在 `$COMP_WORK/audit_tmp/ledgerA/`）把需要的列原樣複製成兩張小表，表內附來源檔的 sha256（metrics_summary.csv `7a5ea97c…`、decomp_smolvla.csv `510dd290…`），再放進 `data/`。這樣產生巨集的程式在本機只用 python3 的 csv / json 就能重建。另外確認：伺服器上的 `audit_CV/bootstrap.csv` 與 repo 的同名檔只有列的順序不同，1,160 列的每個欄位都相同；`rep/A4_matched_pairs.csv`、`rep/A2_reference_auroc.csv`、`rep_decomp/decomp_smolvla_per_task.csv`、`perturb/S0_status.csv`、`perturb/S2_same_noise.csv`、`rep/A1_k_distribution.csv` 與伺服器上的原檔逐位元相同。
3. 每個數字比較三個值：未四捨五入的表值、只四捨五入一次的值（v3 的規則：讀成 double 後以 half-to-even 進位，`v3_report_numbers.py` 的函式，未修改）、整理稿的值。衍生量（跨任務配對占比、差距、超過 50 的部分、失去的比例、重現的最大差距）都從未四捨五入的值算出，再進位一次；沒有任何值是從已進位的數字算的。另寫一段檢查：清單中每個有巨集的數字，用未進位的值重新格式化都等於巨集印出的值（130 列，0 列不合）。
4. 已有巨集印出完全相同的量就沿用（`v3_numbers.tex` 的 `S-SEEN-POOL-MEAN`、`S-SEEN-SAME-MEAN`、`P2:G-stac-13`、`P2:G-stac-25`、`P2:G-dfusion`、`B-c13-POP-WI-PAIRS`、`B-c13-POP-WI-SCENES`、`B-c25-POP-WI-PAIRS`、`B-c25-POP-WI-SCENES`），其餘新增在 `qa_numbers.tex`。
5. `rqa_report_numbers.py --check` 做四件事：兩份輸出與現在產生的內容相同且彼此相同；每個巨集用第二條程式路徑（位置式 csv.reader、json、`'%.nf'` 格式、衍生量換另一個公式）重算並比對；`data/stac_time_curve.csv` 與 A4 的六列逐字相同；沒有任何 id 與其他 `docs/report/*numbers*.tex`（gf、qb、v3、v3_progress、v4、v4d，共 2,227 個 id）重複。本機執行結果：`285 macros for 133 ids re-derived on a second code path, all equal`。
6. 另編一份只在 scratch 的小 LaTeX 文件，先 `\input` `v3_numbers.tex` 再 `\input` `qa_numbers.tex`，把 133 個 id 的每個欄位（`\V`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt`、`\Vci`）都印出來；用 user-space tectonic 編譯成 3 頁，0 個錯誤、0 個未定義，並轉成 PNG 目視檢查。

## 2. 計數

| 結果 | 列數 |
|---|---:|
| 對得上（match） | 126 |
| 不需要出處（定義與示意例：2.2 的 AUROC 算例、50 / 100 的定義、95%、60% / 0.6 的查表示例） | 4 |
| 數值不同（differs） | 0 |
| 找不到出處（untraced） | 0 |
| 只有 markdown 摘要能證實（summary only） | 0 |
| 合計 | 130 |

126 列對得上之中，有 11 列只是寫法不同，數值本身相同（第 3 節）。

## 3. 數值不同與找不到出處的數字

**沒有**數值不同或找不到出處的數字。以下 11 列數值相同，但改寫時要注意寫法：

| 整理稿 | 表值與巨集 | 說明 |
|---|---|---|
| 三.1 SAFE 表「+8.97（+4.87 至 +13.51）」 | `S-SEEN-POOL-MEAN`：0.08967672999 [0.04872095125, 0.135052052] → 印出 $+9.0$ [$+4.9$, $+13.5$] | 整理稿取 main_table.csv 的 value_pts 欄（兩位小數）；報告慣例是 AUROC 點數一位小數。 |
| 三.1 SAFE 表「+1.05（−8.96 至 +10.91）」 | `S-SEEN-SAME-MEAN`：0.01045160907 [−0.08957023718, 0.1090841548] → $+1.0$ [$-9.0$, $+10.9$] | 同上。main.tex 附錄 audit 另有同一比較的舊估計 +1.0 [−8.1, +10.5]（早期稽核），改寫時用 v3 的巨集。 |
| 三.1 九種設定「約 0 分」 | `QA-RQ1-NINE-SAME-MEANDIFF`：−0.0334 點 → $-0.0$ | 寫 $-0.0$，並保留「no consistent advantage, not equal」。 |
| 三.2「前期下降 10.3 分（下降 5.2 至 15.6 分）」 | `QA-RQ2-STAC-BMC-13`：−10.29 [−15.65, −5.19] → $-10.3$ [$-15.6$, $-5.2$] | 表值是有號的差（同場景 − 跨場景）；不要用 71.0 − 60.7 重算。 |
| 三.2「整體失敗率只差 0.6 個百分點」 | `QA-PT-FAILDIFF-0P1`：−0.006 → $-0.6$ [$-4.0$, $+2.8$] | 有號；區間包含 0。 |

（表中 5 項共 11 列：SAFE 兩組各 3 列、九種設定 1 列、下降 3 列、失敗率差 1 列。）

## 4. 整理稿說得比結果表或判讀規則更多的地方

每項列出原句、問題、可以寫的英文（報告用）與中文（整理稿更新版用）。

1. **三.2 時間曲線**：「第 50 步的分數接近隨機」。第 50 步是 50.9 [47.0, 54.9]（`QA-TC-S50`）。區間包含 50，但不在 50 ± 3 以內，依規則不能寫「接近」（near 只在整個區間落在 ±3 以內時使用）。
   - EN：At 50 steps the within-scene AUROC (\V{QA-TC-S50}) cannot be distinguished from chance.
   - 中：第 50 步的分數與隨機排序無法區分。
2. **三.2 物體位置微調**：「這說明即使平均表現相近，單次執行的結果仍可能對起點很敏感。」這句沒有交代比較基準。噪聲固定時，0.1 mm 讓 15.8% 的場景改變結果；但起點完全不動、只換一個噪聲種子，原位重跑與其他重複之間也有 18.7% [16.4, 21.1] 的結果不同（`QA-PT-FRESH`），兩者之差 −2.9 [−6.0, +0.1] 無法與 0 區分（`QA-PT-FLIPMFRESH-0P1`）。失敗率的變化 −0.6 [−4.0, +2.8] 也無法與 0 區分。
   - EN：With the noise seed fixed, displacing every object by 0.1 mm changes the outcome of \V{QA-PT-FLIP-0P1} of the scenes. An undisplaced run with a new noise seed differs in outcome in \V{QA-PT-FRESH} of the cases; the difference, \Vci{QA-PT-FLIPMFRESH-0P1}, cannot be distinguished from zero. The failure rate over the 500 scenes changes by \Vci{QA-PT-FAILDIFF-0P1} points, which also cannot be distinguished from zero. Single outcomes are sensitive to tiny displacements; the change in the overall failure rate cannot be distinguished from zero at any of the four distances.
   - 中：固定噪聲時，所有物體移動 0.1 毫米會讓 15.8% 的場景改變結果；起點不動、只換一個噪聲種子時，結果不同的比例是 18.7%，兩者之差無法與 0 區分。500 個場景的整體失敗率變化 −0.6 [−4.0, +2.8] 也無法與 0 區分。單次的結果對微小的位移很敏感；四種距離下，整體失敗率的變化都無法與 0 區分。
   - 2026-12-22 修正（依 `docs/experiments/05_audit/rq4_report_text.md` 的 major）：原建議句把區間含 0 的差寫成「相近」（about as often），又把「無法與 0 區分」寫成「場景的失敗率不敏感」；而且表值是 500 個場景合計的失敗率（每個場景每個距離跑一次），不是單一場景的失敗率。上面兩句已改成可支持的寫法。
3. **摘要**：「混合不同任務評分時，光查各任務過去的失敗率，就能取得接近學習式偵測器的分數。」「接近」沒有交代範圍。結果表支持的是：五種已見設定中有四種相差不超過 3.6 分；ActProbe 在 GR00T（+3.4）與 OpenVLA（+7.2）上確立高於查表法（episode 與 task 兩種區間都不含 0）。
   - EN：On pooled pairs, a lookup table of per-task failure rates, which never observes a rollout, is within \V{QA-RQ1-LOOKUP-GAPMAX4} points of ActProbe in \V{QA-RQ1-LOOKUP-NWITHIN} of \V{QA-RQ1-N-SEEN} seen settings; ActProbe is established above it only on GR00T and OpenVLA.
   - 中：混合不同任務評分時，完全不看執行過程的查表法，在五種已見設定中有四種與 ActProbe 相差不超過 3.6 分；只有 GR00T 與 OpenVLA 上 ActProbe 確實較高。
4. **三.1**：「五種設定有四種，查表法與 ActProbe 的差距不超過 3.6 分。」數字對，但要保留同一個限定：GR00T 的差距 +3.2（seed 平均）在 3.6 以內，卻是確立的正差（ensemble +3.4 [+2.6, +4.2]）。「不超過 3.6 分」不能讀成「相同」。
   - EN：add “ActProbe is established above the lookup table only on GR00T (\V{QA-RQ1-GROOT-GAPENS}) and OpenVLA (\V{QA-RQ1-OPENVLA-GAPENS})”.
   - 中：補一句「只有 GR00T 與 OpenVLA 上，ActProbe 確實高於查表法」。
5. **三.1 九種設定**：「限同一任務 … 約 0 分」「ActProbe 的領先優勢就不再穩定」。用語可以，但要寫成 −0.0 並保留兩個限定：只有兩個同任務差值確立（OpenVLA seen +14.6、π₀.₅ 單階段 unseen −5.8）；OpenVLA 的「STAC-Single」其實是連續動作差的累計（原論文在 OpenVLA 上沒有定義 STAC-Single），去掉兩個 OpenVLA 設定後平均是 −3.6（`QA-RQ1-SEVEN-SAME-MEANDIFF`）。
   - EN：Among same-task rollouts that are still running, the mean lead is \V{QA-RQ1-NINE-SAME-MEANDIFF} (ahead in \V{QA-RQ1-NINE-SAME-NAHEAD} of \V{QA-RQ1-NINE-SAME-NCELLS} cells; \V{QA-RQ1-SEVEN-SAME-MEANDIFF} without the two OpenVLA cells): no consistent advantage, not “equal”.
   - 中：只比較同一任務、仍在執行的嘗試時，平均領先 −0.0 分，九種設定中只有三種較高；這是「沒有穩定的優勢」，不是「兩者相同」。
6. **研究方法補充**：「信賴區間由各任務內以場景為單位重複抽樣 2,000 次估計。」只適用於 SmolVLA 的結果。SAFE 的區間是固定任務、在任務 × 成敗內重抽 rollout；LEVELS 的區間是任務叢集；Light-WAM 的區間是 (task, init) 群組；五種設定表與九種設定表沒有區間。
   - EN：For the SmolVLA results, intervals are 95 % percentile bootstraps with \V{QA-N-BOOT} resamples of whole scenes within task; the intervals on SAFE's data resample rollouts within task and outcome with the tasks fixed, and those of LEVELS resample tasks.
   - 中：SmolVLA 的信賴區間由各任務內以場景為單位重抽 2,000 次；SAFE 資料的區間固定任務、重抽 rollout；LEVELS 的區間以任務為單位。
7. **附錄 B Light-WAM**：「這是一種世界動作模型，訓練時同時學習預測影像與動作。」main.tex App. WAM：Light-WAM “is trained with a joint video-action objective but acts without generating video; we report it separately”，不算入合格的 WAM（Cosmos3-Edge）。另有 50 次失敗 / 500 次的樣本量。
   - EN：Light-WAM, trained with a joint video-action objective but acting without generating video, …; STAC-Single scores \V{QA-WAM-LW-STAC-SAME} on its same-task pairs, ActProbe trained on its rollouts \V{QA-WAM-LW-ACTPROBE-SAME} (\V{QA-WAM-LW-N-FAIL} failures in \V{QA-WAM-LW-N-EPIS} episodes).
   - 中：Light-WAM 訓練時同時學習預測影像與動作，但執行時不產生影像。
8. **附錄 B LEVELS**：「平均比重新訓練的 ActProbe 高 6.3 分」。數字對；要保留 main.tex 的限定：每個 protocol 只評估一次，但之前在開發資料上篩選過 39 種變體；區間是任務層級 [+3.2, +9.9]；LEVELS 沒有確立高於 STAC-Single（整理稿已寫）。
   - EN：In cross-validation on the five seen settings, LEVELS leads the retrained ActProbe by \Vci{QA-LEVELS-SAME-SEEN} same-task points (task-level interval; one evaluation run after 39 variants were screened on development data).
   - 中：補「區間以任務為單位；正式評估前先在開發資料上篩選過 39 種變體」。
9. **摘要（RQ3 與 RQ4 的句子，數字由清單 B 處理，這裡只記用語）**：
   - 「固定任務和起點後，手臂最近移動了多遠，仍能幫助預測成敗。」這是 v3 之後才提出、事後的描述性分析（`PG-b-*` 巨集的狀態 “not pre-specified; proposed after the v3 results were seen; descriptive”）。EN：In a post hoc, descriptive analysis, the motion of the last five calls still ranks …；中：在事後的描述性分析中 …。
   - 「影像能幫助辨認物體是否抬高。」影像特徵確實能辨認（96.4），但只用手臂狀態的非線性分類器也有 95.7，兩者大多重疊。EN：Image features detect whether an object is lifted, and so does proprioception alone；中：影像特徵能辨認物體是否抬高，只看手臂狀態也幾乎一樣準。
   - 「我們在兩種機器人控制模型上都未觀察到影像能穩定改善成敗預測。」可用；若摘要提到 Gated fusion，GF7 − GF6 的 +4.8 必須與 GF7 − GF4 的 −3.3、置換標籤下 GF7 − GF6 的 +4.5 一起寫，並標「exploratory supplement added after the freeze」。

## 5. 改寫時不能丟掉的限定與狀態

- **狀態**：
  - RQ1 的 ActProbe 稽核（9 項重現、五種設定、九種設定）、RQ2 的重複場景研究（74.0 / 84.6、配對表、46–59 %、位移重跑、時間曲線的 30 / 50 / 80 / 180 步）、LEVELS 與 Light-WAM：早期研究，探索性、未事先指定，main.tex 的狀態表說明它們「keep the wording of the previous report」。
  - SAFE 的 +8.97 / +1.05：“exploratory, fixed in the v3 specification before its number”（analysis S），讀法分別是 positive 與 cannot be distinguished from zero。
  - 60.7 與 75.5（`P2:G-stac-13/25`）：pre-registered secondary (phase 1)；ΔFusion −0.6：pre-registered primary，讀法「the gain is limited (below δ)」，δ = 3 是事先設定的門檻。
  - 計數與設計常數：描述性。
- **母體**：前期 1,190 對 / 188 個場景、中段 815 對 / 151 個場景，10 項任務；時間曲線第 180 步是 1,178 對 / 187 個場景（不是 1,190）。74.0 與 84.6 是跨場景的同任務配對（138,782 對），不是同場景配對。五種設定表是 ActProbe 公開資料的已見任務、五折交叉驗證、三個 seed 的平均（不是原論文的數字）；九種設定的差值用三個 seed 的分數平均（ensemble）。
- **限定**：
  - 9 項重現是用**公開的 checkpoint** 評估；重新訓練時九項中有七項在約 2 分以內，GR00T unseen 重現不了（main.tex：“GR00T does not reproduce by retraining”）。
  - 「84%～97%」是已見任務 pooled 指標的跨任務配對占比；同任務配對上查表法是 50（全部同分）。
  - ActProbe 只在 GR00T 與 OpenVLA 上確立高於查表法。
  - 九種設定同任務的平均 −0.0：寫「no consistent advantage」，不寫「equal」；OpenVLA 的 STAC-Single 不是原論文的基準。
  - SAFE 的區間固定任務（只重抽 rollout）；本報告的 STAC-Single 用每次規劃的原始分數，SAFE 的表用累計平均（整理稿的附註已寫）。
  - 46–59% 是五個偵測器（STAC-Single、ActProbe、ActProbe 只看動作、SAFE-MLP、SAFE-LSTM）各自算的比例，沒有區間；四個學習式偵測器的 (a) 用同一折模型的配對（27,252 對）。中段是 19–26%。
  - 位移重跑：噪聲固定；比較基準是換噪聲種子時的 18.7%。
  - 時間曲線：前期到中段配對變少，上升可能部分來自留下的嘗試（整理稿已寫，要保留）。
  - ΔFusion 的讀法依賴事先設定的 δ = 3 與所有檢查通過；中段 +1.6 [−0.2, +3.3] 是「not enough evidence」。

## 6. 時間曲線的數據與區間

- `data/stac_time_curve.csv` 由 `rqa_time_curve.py` 從 `audit/results/rep/A4_matched_pairs.csv`（detector = stac_single、fail_type = ALL、pairs = E）取六列，欄位 step, calls, n_pairs, n_scenes, auroc, ci_lo, ci_hi（另附 n_tasks、task_lo、task_hi、window、來源），值不進位，AUROC 是 0–1。
- 六個值：48.4 [44.3, 52.6]、50.9 [47.0, 54.9]、54.6 [50.2, 58.9]、60.7 [56.1, 65.0]、66.1 [61.8, 70.3]、75.5 [70.8, 80.0]，與整理稿圖 1 完全相同。前四點 1,190 對 / 188 場景，第 180 步 1,178 對 / 187 場景，第 250 步 815 對 / 151 場景。
- **整理稿圖 1 的陰影**是 [init] 區間：在每項任務內以場景為單位重抽 2,000 次的 95% 百分位區間（A4 的 init_lo / init_hi）。我把 `docs/stac_time_curve.png` 放大對照格線：第 30 步陰影約 44.3–52.6，第 250 步上緣剛好在 80 的格線、下緣約 70.8，都與 [init] 相符；若用任務層級的區間（[task]，第 250 步 [68.0, 83.3]），陰影會超過 80。陰影在各點之間是直線連接，只是視覺內插，不是中間時間點的區間。
- 第 130 與 250 步的值與區間和 `P2:G-stac-13`、`P2:G-stac-25`（official_table.csv，pre-registered secondary）相同；這兩點用既有巨集，其餘四點用 `QA-TC-S30`、`QA-TC-S50`、`QA-TC-S80`、`QA-TC-S180`。

## 7. 資料來源清單

整理稿裡 19 個本地連結（資料來源清單 17 個，正文 2 個）（以 `docs/` 為基準解析）全部存在，含 `stac_time_curve.png`、`experiments/10_final_v3/rq1_safe.md`、`report.pdf`、`report/main.bib`；另有一個外部連結（SAFE 論文，未連線檢查）。其中「五種設定的比較」與「場景配對」兩個連結指向 markdown 摘要，背後的完整表在伺服器上；改寫時建議在資料來源加上 `docs/experiments/15_four_questions/data/` 的三個檔案。

## 8. 順帶發現（既有 main.tex，未修改）

- main.tex 附錄 audit 的「The lookup table scores within 0.1 points of the full probe on π0」與「5.7 points below it on OpenVLA」是用已進位的表值（83.3 − 83.4、75.1 − 69.4）算的。用未進位的 seed 平均，差距是 −0.17（印出 −0.2，`QA-RQ1-PI0-GAP`）與 +5.75（印出 +5.8，`QA-RQ1-OPENVLA-GAP`）。改寫時用巨集。
- main.tex 附錄 audit 的 SAFE 同任務差 +1.0 [−8.1, +10.5] 是早期稽核的估計；v3 的同一比較是 `S-SEEN-SAME-MEAN` +1.0 [−9.0, +10.9]。新報告只用 v3 的巨集。

## 9. 巨集一覽（`docs/report/qa_numbers.tex`）

- 資料與方法：`QA-N-RUNS-ALL`、`QA-N-RUNS-EXCL`、`QA-N-RUNS-E`、`QA-N-FAIL-E`、`QA-N-SCENES-E`、`QA-N-SCENES-5RUNS`、`QA-N-SCENES-6RUNS`、`QA-N-TASKS-E`、`QA-N-BOOT`、`QA-MOKA-N-SCENES`、`QA-MOKA-N-RUNS`、`QA-MOKA-ALWAYS-SUCC`、`QA-MOKA-ALWAYS-FAIL`、`QA-MOKA-MIXED`、`QA-CUT-EARLY-STEPS`、`QA-CUT-EARLY-CALLS`、`QA-CUT-MID-STEPS`、`QA-CUT-MID-CALLS`、`QA-REPLAN-STEPS`、`QA-STEP-LIMIT`。
- RQ1：`QA-RQ1-REPRO-N`、`QA-RQ1-REPRO-MAXDIFF`；每種設定 `QA-RQ1-<PI0|OPENVLA|GROOT|PI05S|PI05L>-<XTASK|ACTPROBE|LOOKUP|GAP|GAPENS|GAPENS-TASK>`；`QA-RQ1-XTASK-MIN`、`QA-RQ1-XTASK-MAX`、`QA-RQ1-LOOKUP-GAPMAX4`、`QA-RQ1-LOOKUP-NWITHIN`、`QA-RQ1-N-SEEN`、`QA-RQ1-N-FOLDS`、`QA-RQ1-N-SEEDS`；`QA-RQ1-<NINE-POOL|NINE-SAME|SEVEN-SAME>-<MEANDIFF|NAHEAD|NCELLS>`；`QA-RQ1-SAFE-N-ROLLOUTS`、`QA-RQ1-SAFE-N-SPLITS`。
- RQ2：`QA-RQ2-PEER-M1`、`QA-RQ2-PEER-M4`（含 -M）；`QA-RQ2-STAC-<A|C|BMC>-<13|25>`；`QA-RQ2-LOST-<13|25>-<STAC|ACTPROBE|ACTONLY|SAFEMLP|SAFELSTM|MIN|MAX>`；`QA-RQ2-STAC-ABOVE-A-13`、`QA-RQ2-STAC-ABOVE-B-13`、`QA-RQ2-N-DETECTORS`；位移：`QA-PT-N-RUNS`、`QA-PT-N-SCENES`、`QA-PT-N-LEVELS`、`QA-PT-FLIP-0`、`QA-PT-FAIL-0`、`QA-PT-<FLIP|FAIL|FAILDIFF|FLIPMFRESH>-<0P1|1MM|3MM|10MM>`、`QA-PT-FLIPN-0P1`、`QA-PT-FLIPSF-0P1`、`QA-PT-FLIPFS-0P1`、`QA-PT-FRESH`；時間曲線：`QA-TC-S30`、`QA-TC-S50`、`QA-TC-S80`、`QA-TC-S180`。
- 附錄 B：`QA-LEVELS-SAME-SEEN`、`QA-DELTA`、`QA-WAM-LW-STAC-SAME`、`QA-WAM-LW-ACTPROBE-SAME`、`QA-WAM-LW-SAME-DIFF`、`QA-WAM-LW-N-EPIS`、`QA-WAM-LW-N-FAIL`。
- 沿用的既有巨集（`v3_numbers.tex`）：`S-SEEN-POOL-MEAN`、`S-SEEN-SAME-MEAN`、`P2:G-stac-13`、`P2:G-stac-25`、`P2:G-dfusion`（`N-G-dfusion` 印出相同的值）、`B-c13-POP-WI-PAIRS`、`B-c13-POP-WI-SCENES`、`B-c25-POP-WI-PAIRS`、`B-c25-POP-WI-SCENES`。
- 使用方式：在 `v3_numbers.tex` 之後 `\input{qa_numbers}`；格式見產生程式的說明（level / lvlp 一位小數；diff / diffp 帶正負號；share 一位小數百分比；pct0 整數百分比；count 整數；pts0 整數點數）。

## 10. 重建

```bash
python3 -B complementarity/scripts/rqa_time_curve.py
python3 -B complementarity/scripts/rqa_report_numbers.py
python3 -B complementarity/scripts/rqa_report_numbers.py --check
# 只有在伺服器上的完整表改變時才需要（在伺服器上，source complementarity/env.sh 之後）：
#   python3 -B docs/experiments/15_four_questions/data/rqa_extract_server.py "$ACTPROBE_AUDIT_ROOT" <輸出目錄>
```
