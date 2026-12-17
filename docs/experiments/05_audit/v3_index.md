# 查核：v3_index（第三階段的結果索引與三份 README）

**結論（第二輪，2026-12-17 18:14 台北時間，查核對象 commit `de48f3b`）：通過。第一輪的 2 個 major 都已修正，沒有新的 major；第一輪 minor 1–4 已修正，minor 5 不屬於這一項，另有 1 個新的 minor。** 第二輪的內容見第 8 節。下面第 1–7 節是第一輪的紀錄，保留原文。

**第一輪結論（2026-12-17 18:10–18:25 台北時間，查核對象 commit `5c70eca`）：不通過，有 2 個 major，都在 `README.md` 的第三階段標題項目（headline），不在數字。** 三份檔案中新增的每個數字、區間、配對數 / 場景數 / 任務數、讀法與地位，都與 `audit/results/final_1223_v3/main_table.csv` 同一 `id` 的列相同。62 個新增的相對連結都指向存在的檔案或目錄。重跑步驟 14–18 的每個指令都與腳本的 argparse 相符。先前的文字只改了過時的指標。`docs/experiments/README.md` 的第三階段一節與 `complementarity/README.md` 沒有 major 問題。

我沒有修改查核對象的任何檔案，只寫了這份筆記。所有比較都用我自己的程式（Python 標準函式庫，放在本次 session 的暫存目錄，不在 repo 中）。

## 1. 數字（依 id 從 `main_table.csv` 重選）

- **結果表（`docs/experiments/README.md` 第三階段一節，19 列）。** 我的程式逐列讀出最後一欄的 id，用原始值重新格式化（0–1 取三位小數；points 在 S 區塊取兩位小數，其他取一位；四捨五入），再與表中的字串比較。19 列的 0–1 值與區間、points 值與區間全部相同。「—（距離，不是 AUROC）」那一格是 `B-c25-MIS-A-DIFF`，points 刻意不列。配對 / 場景 / 任務數、c 的呼叫數與環境步數、讀法（`reading` 欄）與地位（`status` 欄）也逐列核對，全部一致。例子：`A-c13-K` −0.015 [−0.025, −0.006]，讀法為負、接近 0；`B-c25-D` +0.226 [+0.123, +0.327]（510 / 73 / 9）；`B-c25-LOWMIS-D` +0.093 [−0.035, +0.205]（327 / 56 / 9）。
- **表外的文字數字。** `S-UNS-T5-SHARE-S1` 0.927192 → 92.72%；`A-c13-PEER-M6` 0.593 [0.541, 0.644]；`B-c25-MIS-P-DIFF` +0.094 [+0.053, +0.142]；`B-c25-D-NPAIRS-*` 296 / 90 / 124；`S-STAC-RAW-UNS`、`S-STAC-RMEAN-UNS`、`S-STAC-PAPER-UNS` 0.775、0.812、0.812；`P-FOUND-ACCEPT-OK` / `-N` 112 / 112；`P-FOUND-ACCEPT-MAXDIFF` 9.7e-17；`P-S-REPRO-MAXDIFF` 與 `P-S-IDENTITY-MAXRESID` 1.3e-16；`P-A-ANCHOR-MAXDIFF` 9.5e-16；`P-B-REPRO-MAXDIFF` 1.3e-07；`P-B-WIRING-MAXDIFF` 1.3e-16；`P-PI05-B-SCENES` 0、`P-PI05-MAXREP` 3。全部與原始值相符。
- **`README.md` 的 points。** +6.19 [+2.67, +10.43]、−14.09 [−23.45, −3.01]、[−24.81, +6.42]、+3.4 [+2.1, +4.9]、−1.5 [−2.5, −0.6]、−1.5 [−3.1, +0.0]、+22.6 [+12.3, +32.7]、+9.3 [−3.5, +20.5]、−1.7 [−5.4, +2.1]、−3.1 [−7.7, +1.3]。每個都與 HTML 註解中 id 的 `*_pts` 值相同。
- **計數。** `main_table.csv` 有 482 列。其中 `not pre-specified, descriptive` 有 93 列，與文中的「93 列」相同。〈不能當證據的比較〉第 1 點列出 11 個 id 樣式。我的程式確認：93 列中每一列都至少符合一個樣式；反過來，符合這些樣式的列也全部是 not pre-specified，沒有誤列。
- **`checks.md` 的列號範圍。** 1–35 是 Y1，36–41 是 S，42–49 是 A，50–65 是 B，66–74 是 Y5。與檔案相同。
- **在 server 的 mirror（`5c70eca`）上執行 `v3_summary.py --check-docs`，對象是三份檔案。** 結果是 53 個 problem，與 worker 的回報相同。我逐一比對每個 problem 的行號與 commit 的新增範圍：`README.md` 第 6、7、32、41、47、48、50、59、186、293 行，以及另外兩份檔案的第 5–154 行，都是第一、二階段原有的文字。沒有一個落在新增的行中。這個工具只檢查數字是否出現在表中某處，不檢查數字是否屬於旁邊的 id；逐 id 的對應由上面的比較負責。

## 2. 連結與路徑

- 我的程式從 commit 的 diff 取出新增行中的每個相對連結（不含 http），以檔案所在目錄解析，再對照 `git ls-files` 的檔案與目錄。`README.md` 有 6 個，`complementarity/README.md` 有 4 個，`docs/experiments/README.md` 有 52 個，共 62 個。全部都存在。
- 文中以反引號寫出的路徑共 90 個，逐一檢查。找不到的只有以下幾類，都不是錯誤：
  - 團隊計畫的原始檔名（`A/peer_by_pair.csv`，實際存的是 `.csv.gz`，文中有說明）；
  - 相對於別的目錄的寫法（例如 `v3_a.md`、`rq1_safe.md`，連結本身正確）；
  - 樣板路徑（`results/<item>/figures/`）；
  - 暫存目錄（`audit/results/final_1223_v3/summary/`，步驟 18 指示從這裡搬出）。
- `manifest.json` 中被引用的鍵（`versions`、`inputs`、`fold_isolation`、`random_seeds`、`commands`、`compute_cost`、`deviations_from_specification`、`errors_found_and_fixed`、`two_run_identical`）都存在。
- 新增的行中沒有主機名、絕對路徑、使用者名稱、e-mail 或硬體字串（以 grep 檢查）。

## 3. 重跑指令與 argparse

我讀了每個腳本的 parser，並在 server 的 mirror 上以 `CUDA_VISIBLE_DEVICES=` 執行 `--help`：

- `v3_foundation.py [--no-hash-vis]`
- `v3_a_run.py [--small]`；`v3_a_tests.py` 沒有參數，失敗時 `sys.exit(1)`
- `v3_b_infer.py [--small] [--threads THREADS]`，預設 4
- `v3_b_analyze.py [--no-hash-vis]`
- `v3_summary.py [--out] [--fig-out] [--manifest] [--no-repeat] [--check-docs ...] [--values] [--repo]`
- `v3_safe_by_task.py --data-dir --cfg-dir --g4-csv --out-dir [--nboot] [--rng-seed] [--window] [--stac-variant {raw,rmean}]`
- `v3_safe_stac_check.py` 與 `v3_safe_fig.py` 讀 `sys.argv[1]`、`sys.argv[2]`

步驟 14–18 的指令只用這些參數，與 `manifest.json` 的 `commands` 及 `rq1_safe.md`〈如何重跑〉相同。其他說明也與程式相符：`--small` 寫到 `$COMP_WORK/v3/v3_a/` 與 `$COMP_WORK/v3/B/small/`；B 的快取在 `$COMP_WORK/v3/B/`；`fetch_v3.sh` 用 rsync 只複製文字表、`.csv.gz`、PNG 與 PDF，`--max-size=3m`，不刪除任何檔案。「除了 B 的推論都在 CPU 上幾秒到約一分鐘」也與 `compute_cost` 相符（3.0 s 到 27 s）。`COMP_PY_ANALYSIS`、`ACTPROBE_AUDIT_ROOT` 與 `COMP_REPO` 都由 `env.sh` 定義。

## 4. 先前的文字是否被更動

`git diff 13462c7 5c70eca --numstat` 顯示三份檔案共刪除 6 行：

- `docs/experiments/README.md` 2 行：標題加上「三」；開頭說明加一句指向第三階段。
- `README.md` 4 行：版面配置中 `scripts/`、`results/`、`plan/`、`experiments/` 四行延長，加上 phase 3 的位置。

這 6 行都是過時的指標，其餘只有新增。標題行與第一、二階段的數字沒有改變。

## 5. 交付項目、檢查、執行者的決定、不能當證據的比較、查核紀錄

- **交付項目。** 團隊計畫第 6 節〈交付規格〉的 5 列，都逐字對應到表中的列，另外列出規格的 Y1、Y6。表中提到的檔案都存在。
- **檢查表。** 與 `checks.md` 及各項目的 checks 相符。
- **執行者的決定。** 以下各項都與來源文件相符：
  - 門檻；
  - c = 1 的分數：`call0()` 用 c = 13 那次訓練的模型（`foundation.md` 第 7 節）；
  - 錯配距離的尺度：除以模型內存的 `sd_A`、`sd_P`，先對維度平均（`rq3_visual_swap.md` 第 5 節）；
  - 示範實例的規則，包括「D 不為 0」是事後才加的條件；
  - 逐對表的壓縮；
  - A 的錨點只在 c = 13 斷言。
- **不能當證據的比較。** 任務要求的各類都在：每個 not pre-specified 列、K 當作視覺增益、D 當作可部署的 AUROC 或「看見失敗」的證據、時點差、running mean 的 STAC 旁表、與任務和收集批次綁在一起的 noise seed 分組。
- **查核紀錄。** 6 份筆記的結果與筆記本身一致：
  - `v3_foundation`：3 個 minor；
  - `v3_safe`：4 個 minor；
  - `v3_a`、`v3_b`：第一輪各 1 個 major，修正後通過；
  - `v3_fixes`：1 個 minor；
  - `v3_sheet`：第二輪通過，有 1 個新的 minor。
- **讀法。** `docs/experiments/README.md` 寫「c = 25 符合第 5 節解讀表第 2 列」「c = 13 只有 M6 符合第 1 列」，與 `A/readings.csv` 的 `applies` 欄相同。B 套用第 4 列（機制暫不判定），也與規則相符。

## 6. 問題

### Major 1：`README.md` 第三階段標題項目的 RQ3 句子，把 D 寫成外來畫面成敗方向造成的改變

- 位置：`README.md`，第三階段標題項目的 RQ3 部分（目前檔案的第 87–90 行，commit `5c70eca` 新增）。原文：
  > Giving each run frames from a run with the same outcome rather than the opposite one (D = Matched − Reversed, pooled over all pairs; …) changes the same-scene AUROC by +22.6 [+12.3, +32.7]
- 問題：這句話把差值說成「給同結果而不是相反結果的畫面，**改變了** same-scene AUROC」。這就是規格第 6 節第 1 列的結論（M7 的排序隨外來影像所屬執行的成敗方向改變），但第 1 列不成立：`B-c25-LOWMIS-D` = +0.093 [−0.035, +0.205]，依規則套用第 4 列。Matched 與 Reversed 除了 donor 的成敗不同，錯配程度也不同（`B-c25-MIS-A-DIFF` +0.145 [+0.080, +0.222]，`B-c25-MIS-P-DIFF` +0.094 [+0.053, +0.142]）。所以把差值歸給「same outcome rather than the opposite」，比數字允許的多說了一步，也違反規則 5 的 no causal claim。另外，Matched 與 Reversed 是人為對照，不是監控器的 same-scene AUROC。
- 同樣的句型已經被判為 major 兩次（`v3_b.md` 第一輪 minor 1 與 `v3_sheet.md` major 1），對應文件都已改寫。索引頁本身（`docs/experiments/README.md` 第 219 行「合併所有配對的 D 為正」）沒有這個問題。
- 建議：只描述量，例如「D = Matched − Reversed（合併所有配對；用真實結局建立的人為對照，不是可部署的分數）在 c = 25 是 +22.6 [+12.3, +32.7]」，後面保留錯配與「mechanism not judged」兩句。

### Major 2：`README.md` 引用了兩個 not pre-specified 的量，標示只寫在看不見的 HTML 註解中

- 位置：同一個標題項目。
  - `S-UNS-SAME-MEAN-TASKBOOT` 的區間 [−24.81, +6.42]，並據此寫「and includes zero」；
  - `B-c25-D-NPAIRS-*` 的 296 / 90 / 124。
- 問題：這兩個量的 `status` 是 `not pre-specified, descriptive`，但「not pre-specified」只寫在 `<!-- … -->` 中。GitHub 顯示時看不到，讀者無從知道它們不支持結論。規則 4 要求這類分析要標成 not pre-specified。索引頁的表與文字都有標示，只有 README 沒有。
- 建議：在可見文字中加上「(not pre-specified, descriptive)」。

### Minor

1. 結果表的欄名「c（環境步）」，格內卻寫「13（130）」，也就是呼叫數（環境步）。建議改成「c，呼叫數（環境步）」。S 的列只寫呼叫數的時間窗，沒有環境步。這與 `main_table.csv` 相同（`cutoff_env_steps` = n/a），但表的註腳可以說明。
2. `A-c25-K` 的上界寫成 +0.000 / +0.0（原始值 +0.00036）。讀法「無法區分」正確，但讀者可能以為上界恰好是 0。可以考慮多寫一位，或加註「上界略大於 0」。
3. `README.md` 的 HTML 註解寫「`B-c25-D-NPAIRS-POS, -ZERO, -NEG`」，後兩個是簡寫，不是完整的 id。
4. `complementarity/README.md` 步驟 15 沒有寫 `rq1_safe.md` 與 `manifest.json` 中的 `OMP_NUM_THREADS=4` 等執行緒設定。不影響結果，但不是完全相同的指令。
5. 不屬於這一項、但仍未解決：`docs/experiments/10_final_v3/README.md` 的 Y5 查核列仍寫「待複核」。worker 已在 open issues 中指出。

## 7. 檢查方式摘要

- 依 id 逐列重選數字：stdlib `csv`，以 `Decimal` 四捨五入。
- 連結：用 `git ls-files` 解析。
- 反引號中的路徑與 manifest 的鍵：逐一檢查。
- 在 server 的 mirror 上執行 `--check-docs` 與各腳本的 `--help`，只用 CPU，沒有寫入 `$COMP_WORK`。
- 用 `git diff --numstat` 檢查先前的文字，並逐行看刪除的行。
- 對照規格第 4–7 節、團隊計畫第 6 節，以及 `v3_b.md`、`v3_sheet.md` 先前的判定。

## 8. 第二輪複核（commit `059fc17`、`de48f3b`）

修正只動了三份檔案中第三階段的行：`README.md` 15 行、`docs/experiments/README.md` 3 行、`complementarity/README.md` 1 行（`git diff 49216ed de48f3b`）。從 `13462c7` 到 `de48f3b`，三份檔案被刪除的行仍是第一輪列出的 6 行過時指標，沒有其他先前的文字被改動。

- **Major 1（D 的句子）：已修正。** 新的句子是「D = Matched − Reversed (pooled over all pairs; an artificial contrast built with the true outcomes, not a deployable score) is +22.6 [+12.3, +32.7] at mid-episode」。它只描述量，不再說外來畫面的成敗方向「改變了」AUROC。後面仍保留這幾件事：錯配是替代解釋；低錯配的一半區間包含 0（`B-c25-LOWMIS-D` +9.3 [−3.5, +20.5]）；機制暫不判定；不做因果主張；圖像是否有幫助只看自然輸入的 M7 − M4，而它沒有成立。這與規則 5 和規格第 6 節第 4 列相符。
- **Major 2（看不見的標示）：已修正。** 「not pre-specified, descriptive」現在是可見文字，放在兩個地方：
  - [−24.81, +6.42] 之後，並說明它是既有的任務層級區間，不是第三階段的數字。這與 `main_table.csv` 中 `S-UNS-SAME-MEAN-TASKBOOT` 的 `note` 相同（「interval copied from the earlier SAFE reproduction audit (G4), not a v3 number」）。
  - 296 / 90 / 124 之前。
- **Minor 1–4：已修正。**
  1. 欄名改為「c，呼叫數（環境步）」，〈單位與讀法〉也加了說明。
  2. `A-c25-K` 加註「上界進位前略大於 0」。原始的 `hi95` = 0.00035948971784106984 > 0，所以加註正確。顯示的值仍是 −0.015 [−0.031, +0.000] / −1.5 [−3.1, +0.0]，讀法仍是「無法區分」。
  3. HTML 註解寫出完整的 id：`B-c25-D-NPAIRS-POS`、`B-c25-D-NPAIRS-ZERO`、`B-c25-D-NPAIRS-NEG`。
  4. 步驟 15 加了 `export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4`，與 `manifest.json` 的 `commands` 及 `rq1_safe.md` 第 154 行逐字相同。後面幾行仍有 `CUDA_VISIBLE_DEVICES=""`，與 export 重複，但無害。
- **數字重新核對（用我自己的 stdlib 程式，以 `Decimal` 四捨五入）。**
  - `README.md`：12 個 HTML 註解 id 的 points 值與區間全部符合 `main_table.csv`。
  - `docs/experiments/README.md` 第三階段結果表：19 列中有 17 列有區間，它們的 0–1 值與 points 值、配對 / 場景 / 任務數、讀法、地位全部相符。另外 2 列是 `S-UNS-SAME-LOTO-T5`（只有點估計：+0.056 / +5.62）和 `B-c25-MIS-A-DIFF`（+0.145 [+0.080, +0.222]，是距離，不是 AUROC），也都相符。
  - 「costs every monitor some cross-scene AUROC」這句：`A-c13-R-M4`、`-M6`、`-M7`、`-SAFE`、`-STAC` 的下界都大於 0，所以成立。
- **`--check-docs`（在 server 的 mirror 上，mirror 在 `de48f3b`）。** 結果是 53 個 problem，與 worker 的回報相同。全部在第一、二階段原有的行。`README.md` 第 187、294 行就是第一輪的第 186、293 行，因為新增了一行而往下移。
- **連結。** `13462c7..de48f3b` 新增的行中有 62 個相對連結，全部指向存在的檔案或目錄。修正本身沒有新增連結。

### 新的 minor

1. `docs/experiments/README.md` 的〈查核紀錄〉一表（第 334 行附近）沒有列出這份筆記 `v3_index.md`。這份筆記是在 worker 第一次提交之後才建立的，但修正這一輪可以補上。
2. 第一輪的 minor 5 仍未解決：`docs/experiments/10_final_v3/README.md` 第 33 行的 Y5 列仍寫「待複核」，但 `v3_sheet.md` 第二輪已經通過。這不是這一項的檔案。
