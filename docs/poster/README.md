# A0 海報（草稿 v5，四個研究問題）

建立時間：2026-12-22 14:09（台北時間）。這是新版海報的草稿；通過查核之前，交付用的 `poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png` 維持舊版不動。

## 檔案

| 檔案 | 內容 |
|---|---|
| `poster_content.json` | 唯一的內容來源：全部英文文案、每張圖的數值（未四捨五入）、95% 區間、配對數與場景數，以及每個數字的出處（結果表路徑、篩選列的鍵、欄位，有報告巨集時另記巨集 id）。`meta` 區塊放尺寸、顏色、字型與字級規則。 |
| `../../complementarity/scripts/make_poster.py` | 產生器（只用 Python 標準函式庫）。`layout()` 把內容檔轉成一串以毫米為單位的基本圖形（文字框、矩形、線、標記），各自帶區塊名稱；LaTeX 輸出只是把這串圖形翻譯成 TikZ。 |
| `poster_v5.tex` | 由產生器寫出的 LaTeX 版：一個 TikZ 圖、單位毫米，每個圖形一行並附註解名稱，可以手改後直接編譯。 |
| `poster_v5_preview.png` | 整頁預覽（36 dpi）。 |
| `fonts/` | 作者姓名用的 Noto Sans CJK TC 子集字型（說明見 `fonts/README.md`）。 |

## 重建

在 repo 根目錄：

```bash
python3 -B complementarity/scripts/make_poster.py --check                       # 查核（見下）
python3 -B complementarity/scripts/make_poster.py --tex docs/poster/poster_v5.tex
export TECTONIC_CACHE_DIR=complementarity/local/tex/cache
complementarity/local/tex/bin/tectonic -X compile --keep-logs --outdir <暫存目錄> docs/poster/poster_v5.tex
pdftoppm -r 36 -png -singlefile <暫存目錄>/poster_v5.pdf docs/poster/poster_v5_preview
```

編譯產物不要寫進 `docs/`。輸出應為單頁、2383.94 × 3370.39 pt（A0 直式）。

`--check` 會：(1) 從結果表重新讀出每個有出處的數字，與內容檔逐位比對（含區間端點、配對數、場景數），有報告巨集的再比對 `docs/report/*_numbers.tex`（含 `qa_numbers.tex`、`qb_numbers.tex`）印出的字串；derived 數字（差值、第 k 小、計數、加總）也比對巨集；(2) 文案中的手打數字：每個文案字串去掉 `{n:ID}` 和 `meta.literal_numbers` 列出的名稱／定義後，若還有阿拉伯數字或數字英文字（one、four、five…），就不通過；(3) 計算英文正文字數（目標 160–220）；(4) 檢查每個文字框的字級不低於 26 pt，且在各角色的字級範圍內；(5) 以 Helvetica 字寬估計每個文字框的行數是否放得下、文字框之間是否重疊、結論帶的文字是否超出色帶；(6) 所有圖形都在頁面內。任一項不通過就以狀態碼 1 結束。`--dump-layout OUT.json` 輸出基本圖形清單，供之後的 PowerPoint 產生器使用；圖表上的數值標籤與直接標籤下面各有一個白色矩形（名稱 `…_bg`），畫在格線與參考線之後，線不會穿過文字。

## 如何修改內容

- 文案直接改 `poster_content.json`，再跑上面的指令。行內標記：`**粗體**`、`==酒紅粗體==`、`π_{0.5}`（下標）、`{n:ID}`（數字 ID 的顯示值）、`{n:ID:ci}`（區間）、`{n:ID:np}`、`{n:ID:ns}`（配對數、場景數）。文案裡不要直接打數字（包括設計常數，例如第 130／250 步）：先在 `numbers` 建一項並寫出處。
- 數字一律放在 `numbers` 區塊：`value` 存結果表中未四捨五入的原值，`scale` 是顯示時乘上的倍數，產生器只四捨五入一次（half to even，與 `v3_report_numbers.py` 相同）。差值、第 k 小、計數與加總用 `derived` 從未四捨五入的值計算，不從顯示值相減。對某張圖所有列的運算用 `of_rows: [panel, 欄位]`，集合由圖的列自動決定，不能手選。
- RQ4 圖的列是資料：在 `panels[3].figure.rows` 加一列（並在 `numbers` 加上它的數字與出處）即可，最多 `max_rows`（4）列，不必改版面。已用 4 列試排並通過查核（兩行的列註會很靠近下一列的列名，加列時請目視確認）。
- 字放不下時先刪句子，不要把字級降到規則以下（`--check` 會擋）。

## 海報上的數字與出處

AUROC 一律 × 100；區間為 95%。所有列都由 `--check` 對結果表與報告巨集比對（2026-12-22 14:26 修訂，依獨立查核 `docs/experiments/05_audit/rq4_poster.md`）。

| 位置 | 顯示 | 出處（檔案；列；欄） | 報告巨集 |
|---|---|---|---|
| 01 ActProbe（π0 / OpenVLA / GR00T / π0.5 單階段 / 多階段） | 83.3 / 75.1 / 83.4 / 76.6 / 76.8 | `audit/results/review_tables/T1_cells.csv`；benchmark=各設定, protocol=seen, metric=PAPER, window=cohort；`full_mean`（三個種子平均） | QA-RQ1-*-ACTPROBE |
| 01 查表法 | 83.4 / 69.4 / 80.2 / 75.0 / 73.2 | `audit/results/audit_CV/bootstrap.csv`；protocol=seen, metric=PAPER, seedset=ens, kind=single, detector=task_prior；`point` | QA-RQ1-*-LOOKUP |
| 01 ActProbe − 查表 | −0.2 / +5.8 / +3.2 / +1.6 / +3.6 | 由上兩列未四捨五入的值相減（種子平均，沒有區間；海報註記已寫明） | QA-RQ1-*-GAP |
| 01 關鍵數字 | 3.6 | 五個設定 \|差\| 中第 4 小者（`kth_smallest_abs`，k = 4，集合 = 圖的全部列） | QA-RQ1-LOOKUP-GAPMAX4 |
| 01 「4 of 5」 | 4 / 5 | \|差\| ≤ 上列未四捨五入值的設定數（`count_abs_le`）／圖的列數（`count`） | QA-RQ1-LOOKUP-NWITHIN / QA-RQ1-N-SEEN |
| 02 不同場景 | 71.0 [67.0, 74.6]，137,592 對 | `docs/experiments/15_four_questions/data/rqa_scene_decomp.csv`（`results/rep_decomp/decomp_smolvla.csv` 的追蹤副本，每列附 sha256）；smolvla, stac_single, deterministic, q=0.25, contrast=c；`auroc`、`init_lo`、`init_hi`、`n_pairs`（並與 `reviewer_compare.csv` 的 between scenes 交叉比對） | QA-RQ2-STAC-C-13 |
| 02 相同場景 | 60.7 [56.1, 65.0]，1,190 對、188 場景 | `audit/results/final_1223_v3/progress/progress_table.csv`；id=PG-b-c13-STAC-ALL；`value`、`lo95`、`hi95`（並與 reviewer_compare.csv 的 inside one scene 交叉比對） | PG-b-c13-STAC-ALL |
| 02 關鍵數字 | −10.3 [−15.6, −5.2]（相同 − 不同） | `rqa_scene_decomp.csv`；同上, contrast=b-c；`auroc`、`init_lo`、`init_hi`（與 `reviewer_compare.csv` 的 between - within 取負號交叉比對） | QA-RQ2-STAC-BMC-13 |
| 03 總路程 / 近期移動 / ActProbe | 53.7 [47.3, 60.5] / 64.7 [58.6, 71.1] / 59.1 [54.7, 63.6]，408 對、110 場景 | `progress_table.csv`；id=PG-b-c25-MOTION-NEAR / PG-b-c25-MOTIONL5-NEAR / PG-b-c25-ACTPROBE-NEAR | 同 id |
| 03 近期移動的定義 | last 5 call intervals | `progress_table.csv`；id=PG-b-c25-MOTIONL5-NEAR；`inputs` 欄的 `m_last5`（正則取出 5；定義見 main.tex「the last five call intervals」） | 無（定義） |
| 04 M7 − M4（第 250 步） | −3.1 [−7.7, +1.3]，815 對 | `complementarity/results/09_phase2_summary/official_table.csv`；id=A-25-wi-M7mM4；`point`、`lo95`、`hi95` | P2:A-25-wi-M7mM4 |
| 04 GF7 − GF4（第 250 步） | −3.3 [−7.3, +0.6]，815 對 | `complementarity/results/gated_fusion/contrasts.csv`；id=C2, labels=true；`estimate`、`ci_lo`、`ci_hi` | GF-C2-TRUE |
| 切點（第 130 步、第 250 步） | 130 / 250 | `audit/results/rep/A4_matched_pairs.csv`；detector=stac_single, window=q=0.25／q=0.50, fail_type=ALL, pairs=E；`cut_steps` | QA-CUT-EARLY-STEPS / QA-CUT-MID-STEPS |
| 方法帶資料範圍 | 500 場景、2,750 次、902 次失敗 | `audit/results/rep/A1_icc.csv`；task=pooled；`n_inits`、`n_episodes`、`n_fail` | QA-N-SCENES-E / QA-N-RUNS-E / QA-N-FAIL-E |
| 方法帶中段配對 | 815 對、151 場景 | `progress_table.csv`；id=PG-b-c25-ALL-NPAIRS / PG-b-c25-ALL-NSCENES | 同 id |
| 方法帶摩卡壺例子 | 50 場景 × 5 次：9 全成功、12 全失敗、29 有成有敗 | `audit/results/rep/A1_k_distribution.csv`；scope=…KITCHEN_SCENE8_put_both_moka_pots_on_the_stove；`n_inits`、`n_replicates`；k=0、k=5 的 `observed`；29 為 k=1–4 加總 | QA-MOKA-N-SCENES / -N-RUNS / -ALWAYS-SUCC / -ALWAYS-FAIL / -MIXED |

## 研究狀態（海報上的灰字）

- 01：Earlier audit of the released ActProbe data; exploratory, not pre-specified.
- 02：Replicated-scene study of the earlier audit; exploratory, not pre-specified.
- 03：Added after the main results were seen; descriptive.
- 04：各列列註（M7 − M4 exploratory；GF7 − GF4 exploratory, added after the freeze）。
- 限制句：02–04 只呈現一個策略（SmolVLA），報告另有 π0.5（04，配對較少）；全部重用同一批 runs、在看過先前結果之後提出，不是獨立驗證。

## 待辦

- **PowerPoint 版尚未製作**（需要的工具目前沒有安裝，由協調者另行處理）。它應讀取 `--dump-layout` 的基本圖形清單，不另寫版面。
- 訓練輪次（A）與資料量（B）兩個新實驗還沒有結果，海報上沒有它們的任何數字；結果出來後依上面的方法在 RQ4 圖加列。
