# V4 交件前的診斷：文件索引

**地位：事後（post hoc）的探索性分析。** 這些診斷是在看過 V4 的結果之後，依組內 2026-12-20 的補充文件提出的。計畫與規則寫在 [`docs/plan/PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md)（2026-12-20 15:43 寫定，早於任何新數字；之後只在第 8 節附加有日期的紀錄），執行前的設定在 [`prereg.md`](../../../audit/results/final_1223_v4/diagnostics/prereg.md)。V4 的判定不因這些診斷而改變：G(Hybrid)、I、Δ7 仍暫不判定。這份索引不列結果數字。

**從這裡開始讀**：一頁摘要 [`summary.md`](../../../audit/results/final_1223_v4/diagnostics/summary.md)（做了什麼、新舊結果分列、描述用詞、沒有做的事、報告與海報的修改、留給組員的事），再看檢查總表 [`checks.md`](../../../audit/results/final_1223_v4/diagnostics/checks.md)。

## 這個資料夾

| 文件 | 計畫 | 內容 | 結果檔（`audit/results/final_1223_v4/diagnostics/`） | 程式 |
|---|---|---|---|---|
| [`swap.md`](swap.md) | 第 2 節 | Visual Swap 的配對分解：A、B、C、被排除組，B − A、C − B、C − A；補充文件的重抽與正式重抽；逐一剔除任務；各任務的描述；可以寫與不能寫的 | [`swap_decomposition.csv`](../../../audit/results/final_1223_v4/diagnostics/swap_decomposition.csv)、[`swap/`](../../../audit/results/final_1223_v4/diagnostics/swap/) | `complementarity/scripts/v4_diag_swap_handoff.py`（補充文件的程式，原樣）、`v4_diag_swap.py` |
| [`aggregation.md`](aggregation.md) | 第 3 節 | E1 的評分聚合（max、last、mean、last5），沿用既有模型；真實、置換、Bernoulli 標籤；逐次分數的變化；8 個 checkpoint 的重新推論 | [`aggregation.csv`](../../../audit/results/final_1223_v4/diagnostics/aggregation.csv)、[`aggregation/`](../../../audit/results/final_1223_v4/diagnostics/aggregation/) | `complementarity/src/comp/v4_diag.py`、`scripts/v4_diag_aggregation.py` |
| [`permutations.md`](permutations.md) | 第 4.1–4.6 節 | E1 置換標籤的重複：replicate 的定義、r = 0 的逐位元重現與成本 T、N 的鎖定、標籤與配對池的檢查、評估程序；第 5.2–5.16 節是單次評估的結果、跨 replicate 的摘要、描述用詞、第 4.6 節的檢查與查核後的更正 | [`permutations.csv`](../../../audit/results/final_1223_v4/diagnostics/permutations.csv)、[`permutations/`](../../../audit/results/final_1223_v4/diagnostics/permutations/)（其中 [`checks.md`](../../../audit/results/final_1223_v4/diagnostics/permutations/checks.md) 是第 4.6 節的索引）、[`figures/`](../../../audit/results/final_1223_v4/diagnostics/figures/) | `scripts/v4_diag_perm_run.py`、`tools/v4_diag_perm_driver.sh`、`scripts/v4_diag_perm_eval.py`、`v4_diag_perm_checks46.py`、`v4_diag_perm_summary.py`、`v4_diag_perm_figure.py` |
| [`init_reference.md`](init_reference.md) | 第 4.7 節 | 未訓練模型的參考值（初始權重與 E1 的 `init_sha1` 相同，不用標籤、不訓練）；訓練後的置換標籤模型離初始權重多遠 | [`init_reference.csv`](../../../audit/results/final_1223_v4/diagnostics/init_reference.csv)、[`init_reference/`](../../../audit/results/final_1223_v4/diagnostics/init_reference/) | `scripts/v4_diag_init.py` |
| [`reap.md`](reap.md) | 第 5 節 | ReAP 的程式檢查（第 5.1 節）、max / last / mean（第 5.2 節）、seed 0 其餘四折的置換（第 5.3 節，第 6、7 節）、查核後的更正（第 8 節） | [`reap/`](../../../audit/results/final_1223_v4/diagnostics/reap/)（其中 [`checks.md`](../../../audit/results/final_1223_v4/diagnostics/reap/checks.md) 是第 5.1 節的程式檢查，附檔案與行號） | `scripts/v4_diag_reap.py`、`v4_diag_reap_perm.py` |

## 報告用的數字、表與圖

- 巨集 [`docs/report/v4d_numbers.tex`](../../report/v4d_numbers.tex)（海報的副本 `docs/poster/v4d_numbers.tex` 逐位元相同），由 `complementarity/scripts/v4d_report_numbers.py` 從上面的結果檔產生；id 以 `VD-SWAP-`、`VD-AGG-`、`VD-REAP-`、`VD-REAP-53-`、`VD-PERM-`、`VD-INIT-` 開頭（`VD-PERM-` 的命名規則寫在 `v4_diag_perm_summary.py` 的說明中）。`--check` 以第二條程式路徑重算每個巨集。
- 每個 replicate 一列的表 [`docs/report/v4d_perm_table.tex`](../../report/v4d_perm_table.tex)（同一支程式產生）；圖 [`docs/report/fig/fig_v4d_perm.pdf`](../../report/fig/fig_v4d_perm.pdf)（與 `diagnostics/figures/` 中的 PDF 相同）。
- 報告的附錄 K 放這些診斷（K.1 配對分解、K.2 聚合、K.3 重複置換與未訓練模型的參考值、K.4 ReAP）。V4 定稿的 PDF 在 [`docs/archive/`](../../archive/README.md)。

## 查核紀錄（`docs/experiments/05_audit/`）

| 檔案 | 對象 | 結果 |
|---|---|---|
| [`v4d_swap.md`](../05_audit/v4d_swap.md) | 配對分解（第 2 節） | 通過；1 個 minor、1 個 nit |
| [`v4d_aggregation.md`](../05_audit/v4d_aggregation.md) | 評分聚合（第 3 節） | 通過；2 個 minor、2 個 nit |
| [`v4d_perm_code.md`](../05_audit/v4d_perm_code.md) | 置換 replicate 的執行程式，啟動 r ≥ 1 之前 | 通過；2 個 minor、3 個 nit |
| [`v4d_init_reference.md`](../05_audit/v4d_init_reference.md) | 未訓練模型的參考值（第 4.7 節） | 第一輪不通過（2 個 major，文件文字）；修正後第二輪通過 |
| [`v4d_reap.md`](../05_audit/v4d_reap.md) | ReAP（第 5.1–5.3 節） | 第一輪不通過（1 個 major，一句程式事實的文字）；修正後第二輪通過 |
| [`v4d_perm_results.md`](../05_audit/v4d_perm_results.md) | 置換 replicate 的單次評估與寫作 | 通過；1 個 minor、3 個 nit |
| [`v4d_report_numbers.md`](../05_audit/v4d_report_numbers.md) | 報告第一輪與第二輪修訂、海報的數字 | 第一輪通過；5 個 minor、3 個 nit。第二輪修訂（W2）通過；1 個 minor、3 個 nit |
| [`v4d_report_text.md`](../05_audit/v4d_report_text.md) | 報告第一輪與第二輪修訂、海報的用詞與規則 | 第一輪不通過（1 個 major）；修正後第二輪通過。第二輪修訂（W2）通過；7 個 minor、5 個 nit |
| [`v4d_final.md`](../05_audit/v4d_final.md) | 整個診斷回合的最終查核（既有檔案未變動、封存檔、重建、交付項目、各文件數字一致、私人資訊） | 通過；2 個 minor（已處理）、4 個 nit |

報告第二輪（commit `a77dcd7`）與海報的修改（`cb01c43`）經過兩份獨立查核，都通過（`41bc3ee`、`7e92854`）；兩份的 minor 在 2026-12-21 00:34 的修訂中處理。每一份查核的 major 與處理方式、沒有處理的 minor、仍未解決的事，整理在 [`checks.md`](../../../audit/results/final_1223_v4/diagnostics/checks.md) 第 7、8 節。

## 閱讀順序

1. [`summary.md`](../../../audit/results/final_1223_v4/diagnostics/summary.md)：一頁摘要。
2. [`checks.md`](../../../audit/results/final_1223_v4/diagnostics/checks.md)：每一項檢查、證據檔與查核結果。
3. 各軌的文件：`swap.md`、`aggregation.md`、`permutations.md`（第 5 節起是結果）、`init_reference.md`、`reap.md`。
4. 計畫的第 8 節（執行紀錄，依時間附加）。

## 重跑

各文件的最後幾節寫了指令（`swap.md` 第 6 節、`aggregation.md` 開頭、`permutations.md` 第 2、5.1 節、`init_reference.md` 開頭、`reap.md` 第 6 節，以及各程式檔頭的說明）。server 上在 mirror 目錄先 `source complementarity/env.sh`；結果寫到 `$COMP_WORK/out/final_1223_v4/diagnostics/`。巨集與表在本機只需要 Python 標準函式庫：

```bash
python3 -B complementarity/scripts/v4_diag_perm_summary.py           # permutations/summary_macros.csv
python3 -B complementarity/scripts/v4d_report_numbers.py             # docs/report/v4d_numbers.tex、海報副本、v4d_perm_table.tex
python3 -B complementarity/scripts/v4d_report_numbers.py --check     # 第二條程式路徑
```

置換 replicate 的評估 `v4_diag_perm_eval.py --final` 已只執行一次；第二次執行需要 `--rerun-reason`，並會寫進評估紀錄。
