# 第四階段（V4）文件索引

**地位：探索性（exploratory）。** V4 的兩項實驗在看過 Mid（c = 25）的移動量分析與影像替換結果之後才提出，重用同一批 rollout，只做 c = 25。設定、檢查與判讀規則寫在 [`docs/plan/PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md)，早於任何 V4 的數字。先前各階段的結果、文件與判讀都不因 V4 而改變。這份索引不列任何結果數字；數字在下列文件與正式結果表中，每個都附 `V4-` 開頭的 id。

## 這個資料夾

| 文件 | 內容 | 狀態 |
|---|---|---|
| [`exp1_ranking.md`](exp1_ranking.md) | E1：在 BCE 之外加入同起點的 Pairwise Ranking Loss（Hybrid）。結果、檢查（C1–C5）、置換標籤的控制、內部對照（SS-c、ST-c）、判讀、偏離紀錄、重跑指令、給組員的人工核對；第 11、12、13 節是查核後的修正 | 完成並通過兩份獨立查核。主要量 I 與 G(Hybrid)、Δ7 依事先寫定的規則「暫不判定」（置換標籤的控制：G(Hybrid) 與 I 未通過差值條件 (b)、(c)；Δ7 未通過 M7 本身變化的條件 (d)） |
| [`external_method.md`](external_method.md) | E2：外部方法（Foresight、ReAP）的可行性紀錄、ReAP 的改寫原則與試跑 | E2 進行中（由 E2 的 agent 負責） |
| `exp2.md` | E2 的實驗文件 | 由 E2 的 agent 產生中，尚未存在 |

## 結果檔（`audit/results/final_1223_v4/`）

| 路徑 | 內容 |
|---|---|
| [`v4_table.csv`](../../../audit/results/final_1223_v4/v4_table.csv) | **正式結果表**，欄位與 `audit/results/final_1223_v3/main_table.csv` 相同，id 都以 `V4-` 開頭。E1 的列逐字照抄 `e1/table_e1.csv`，再依 `e1/readings.json` 機械地加上正式判定：「暫不判定」的量（G(Hybrid)、I、Δ7）在 `reading` 欄寫 `not judged (...)` 並列出未成立的條件；M6 的各列與 Δ6 標為 descriptive；內部對照與 Bernoulli 的各列標為 listed only。E2 有 `e2/table_e2.csv` 之後，它的列原樣附在後面 |
| [`e1/`](../../../audit/results/final_1223_v4/e1/) | E1 的全部結果檔（`table_e1.csv`、`readings.json`、`fits.csv`、`pair_pool.csv`、`by_pair.csv.gz`、`oof_scores.csv.gz`、`selected.csv`、`histories.json.gz`、`estimates.csv`、`checks.md`、`manifest.json`、`c1_cpu.json`、`c1_gpu.json`、`c3.json`、`unit_tests.json`）；說明見 `exp1_ranking.md` 第 10 節。`readings.json` 對暫不判定的量仍保留區間用詞，正式判定是它的 `interpretable` 欄與 `v4_table.csv` |
| [`figures/`](../../../audit/results/final_1223_v4/figures/) | `fig_v4_e1`（E1：BCE 與 Hybrid 下 M4、M6、M7 的水準、三個差值與 I；G(Hybrid) 與 I 標 † = 暫不判定）、`fig_v4_main`（報告的 Fig. 2，只有 BCE 的監控器）的 pdf 與 png，以及 `values.json`（圖上每個數字與它的 id、對照的巨集檔） |
| `e2/` | E2 的結果（由 E2 的 agent 產生） |

## 查核紀錄（`docs/experiments/05_audit/`）

- [`v4_e1_numbers.md`](../05_audit/v4_e1_numbers.md)：E1 數字的獨立重算（選模、OOF 分數、每一列、逐對檔、C5、抽樣、標籤、配對池、判讀）。通過。
- [`v4_e1_code.md`](../05_audit/v4_e1_code.md)：E1 程式與流程的逐行查核、自己的重算、突變測試、在 server B 的 index 1（正常的那張 RTX 3090，以 `nvidia-smi` 確認放置）上的重訓。通過。
- 兩份的 minor 與 nit 已依 `exp1_ranking.md` 第 11 節處理（文件修正、三項新增的單元測試）；結果數字沒有改變。

## 重建

本機（只需要 Python 標準函式庫）：

```bash
python3 -B complementarity/scripts/v4_summary.py                 # audit/results/final_1223_v4/v4_table.csv（印出每一列改了什麼、為什麼）
python3 -B complementarity/scripts/v4_summary.py --check         # 在記憶體中重建，與檔案比對
python3 -B complementarity/scripts/v4_report_numbers.py          # docs/report/v4_numbers.tex（\V、\Vci 等巨集，要在 v3_numbers.tex 之後 \input）
python3 -B complementarity/scripts/v4_report_numbers.py --check  # 第二條程式路徑重算每個巨集，並與 value_pts / lo_pts / hi_pts 比對
```

圖（server 上、mirror 目錄，只用 CPU；需要 pandas 與 matplotlib）：

```bash
source complementarity/env.sh
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_figure.py \
    $COMP_WORK/out/final_1223_v4/figures --figures main,e1
# 本機：bash complementarity/tools/fetch_v4.sh figures
#       再把 fig_v4_e1.pdf 與 fig_v4_main.pdf 複製到 docs/report/fig/
```

兩次執行產生逐位元相同的檔案。E1 的訓練、評估與單元測試的指令見 `exp1_ranking.md` 第 10 節；單元測試：

```bash
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_tests.py   # -> $COMP_WORK/out/final_1223_v4/e1/unit_tests.json
# 本機：bash complementarity/tools/fetch_v4.sh e1
```
