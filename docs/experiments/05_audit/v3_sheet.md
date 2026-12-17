# 稽核：v3 Y5（v3_sheet，整合：正式結果表、圖 2、圖 3、摘要、manifest、checks）

**地位：探索性（exploratory）第三階段的獨立查核。** 查核時間：2026-12-17 17:40–17:50（台北時間）。查核對象：

- 程式：`complementarity/scripts/v3_summary.py`（commit `9d86c30`、`3da30ad`、`c456392`）。
- 輸出與文件：commit `b9deb22` 加入的 `audit/results/final_1223_v3/main_table.csv`、`summary_values.json`、`summary.md`、`manifest.json`、`checks.md`、`figures/fig2_score_replacement.{pdf,png}`、`figures/fig3_visual_evidence.{pdf,png}`，以及 `docs/experiments/10_final_v3/README.md`。

規則來源是 `docs/plan/PLAN_1223_V3.md` 第 2 到 7 節。

**最新結論（第二輪複核，2026-12-17 17:54–17:58 台北時間，對象 commit `28f02d4`、`5b77e8a`、`17ca869`、`e2be017`）：通過。** 第一輪的 major 已修正，6 個 minor 也都處理了；沒有新的 blocker 或 major，只剩 1 個新的 minor。細節見第 4 節。以下第 1 到 3 節是第一輪的紀錄，保留原文。

**第一輪結論：不通過，有 1 個 major。** 表中的數字、區間、樣本數、地位與讀法都正確，程式可以逐位元重現，斷言在擾動輸入時會中止，兩張圖的數值與表一致。問題在文字：`summary.md` 的可貼用摘要用了規格第 6 節第 1 列的結論句，而第 1 列並不成立（見 major 1）。這一句改寫後就沒有 major。另有 6 個 minor。

## 1. 查了什麼、量到什麼

**(1) 逐列重選 `main_table.csv`（482 列）。** 我用 Python 標準函式庫另寫了一個解析器，不呼叫 `v3_summary.py`。它依 `source_file` 與 `source_selector` 重新選取每一列，比對 value、lo95、hi95、n_pairs、n_scenes、n_tasks。選取條件中的聚合（min、max、count、正負號計數、`{...}`、`<each of ...>`、`regex`、兩列相減）也都自己重算。S 區塊在 selector 沒寫第二段時，區間從 `safe/bootstrap.csv` 依 window、metric、eval_set、aggregate 找出，同時確認 bootstrap 的 point 等於分解檔的值。

- 482 列全部重選成功，0 列不符。容許差是相對 1e-9；表中 S 區塊的值存成 10 位有效數字。
- points 都是由原始值只進位一次：S 區塊取兩位小數，其他區塊取一位。
- 每一列有區間的差值都重新套用規則 4：下界 > 0 為正、上界 < 0 為負，其餘無法區分；整個區間在 ±0.03 內才加「接近 0」。結果 0 列不符。AUROC 水準列另外對 0.5 檢查，也是 0 列不符。
- A 區塊的計數列（`A-c*-PAIRS-*`）把計數放在 value，n_pairs 留空。這是設計如此，不是錯誤。

**(2) 地位。** 只有兩列標 `pre-registered primary of phase 1`：`N-G-dfusion`、`N-G-dvision`。`N-G-swap-13`、`N-G-swap-25` 標 secondary。這些都與 `official_table.csv` 的 status 相同。35 列 N 的 status 與 reading 都逐列對過 `official_table.csv`。

v3 各列的地位與規格一致：

- A 的時點差（30 列）、場景等權與任務等權、donor noise seed 拆分（`PEERSEED`），標 not pre-specified。
- B 的逐對正負號、逐任務 D，也標 not pre-specified。
- S 的「去掉 split 1」、既有的任務層級區間、running-mean 版本，也標 not pre-specified。
- 規格明列的敏感度標「v3 規格寫定」：A 的逐一排除任務、noise seed 0、2、3、4、5、全部合格的場景、i 與 j 是否同 noise seed、每個 training seed；B 的場景等權、任務等權、逐一排除任務、每個 training seed；S 的前 29 次呼叫與 Macro。

沒有探索性的列被標成預先約定，也沒有反過來的情形。

**(3) 在 server 的新 clone 上重跑。** 我在 `$COMP_WORK/audit_tmp/v3_sheet_verify/` 做了 `git clone`（HEAD `b9deb22`），用 `--repo` 預設的路徑（程式所在 repo）跑了兩次。

- `main_table.csv`、`summary_values.json`、`checks.md` 與四個圖檔：兩次之間逐位元相同，與 repo 中已提交的檔案也逐位元相同（`cmp`）。
- sha256 與 `manifest.json` 的 `outputs_of_this_script` 相同，例如 `main_table.csv` 是 `0020e153…`。
- `run_info.json` 只有開始時間與 peak RSS 不同（187.7 與 187.2 MiB）。
- 用 `--manifest` 重建 manifest，只有 `versions.head_at_this_manifest`、`compute_cost`、`run_times_asia_taipei` 三個與時間或 HEAD 有關的欄位不同。
- PDF 沒有 CreationDate 與 ModDate。

**(4) 擾動輸入，確認斷言會中止。** 都在 scratch clone 內修改，每次修改後還原。

| 擾動 | 結果 |
|---|---|
| `official_table.csv` 的 `A-13-wi-M7` 重複一列 | 中止：`selector {'id': 'A-13-wi-M7'} matches 2 rows` |
| 刪掉 `B/contrasts.csv` 的 c = 25 Original 列 | 中止：`matches 0 rows` |
| `B/contrasts.csv` 的 c = 25 D 配對數 510 改成 511 | 中止：`AssertionError: ('B-c25-D', 511, 73, 9)` |
| 翻轉 `B/swap_by_pair.csv` 中一個 c = 25 的 D 正負號 | 中止：`sign count differs from checks.md` |
| `safe/safe_decomposition.csv` 的 Unseen 平均 delta_same 加 0.01 | 中止：`bootstrap point != decomposition` |
| `A/contrasts.csv` 的 Own(M4) c = 13 加 1e-4 | 不中止。新值照實寫入（`A-c13-OWN-M4` 變成 0.677338），因為程式只要求等於來源。見 minor 6 |
| `safe_by_task.csv` 的 task 5 占比改最後一位 | 不中止，照實寫入，理由同上 |

**(5) 逐對 D 的正負號。** 我從 `B/swap_by_pair.csv` 自己重算（|x| ≤ 1e-12 算 0）：

| c | 配對 | 正 / 0 / 負 | 逐對平均 | 場景 / 任務 |
|---|---:|---|---:|---|
| 25 | 510 | 296 / 90 / 124 | +0.2261，等於 `B-c25-D` | 73 / 9 |
| 13 | 816 | 354 / 172 / 290 | +0.0465 | 106 / 9 |

兩組計數都與 `B/checks.md` 的 seed mean 行相同。

**(6) π0.5。** `pi05_cells.csv` 有 500 個起點，全部是 3 次重複，至少兩敗兩成的起點有 0 個。所以「B 不能在 π0.5 上做」有資料支持。

**(7) 摘要字數。** `summary.md` 的摘要段有 203 個 CJK 字（另有 29 個全形標點），在 180 到 240 之間。

**(8) 文件中的數字。** 我另寫了檢查程式：抽出 `summary.md`（247 個數字）與 `README.md`（58 個）中的每個小數與千分位整數，比對 `main_table.csv` 各列的值、區間、points 與樣本數的格式化結果，正負號必須相同。

- `README.md` 全部找得到。
- `summary.md` 找不到的只有三類，都已逐一確認：
  - 圖 2 示例的 0.333、0.250、0.083：與 `A/example_two_scenes.csv` 的 summary 列相同，Own 平均 0.3333、Peer 0.25、R 0.08333。
  - 1,412、2,508、1,760、2,890：是 `B-c*-POP-QUADS` 與 `B-c*-POP-ORDERED` 的值，我的程式沒有為 value 欄產生千分位格式。
  - 2,000：重抽次數。
- 程式自帶的 `--check-docs` 在 server 上也回報 0 個問題。
- 抽查的文字敘述都與表一致：
  - 15,713 − 92 − 151 − 4 = 15,466。
  - 510 − 183 = 327 對，73 − 17 = 56 個場景。
  - c = 13 的 K 在逐一排除任務時 10 個都為負，點估計在 −0.0168 到 −0.0104 之間。c = 25 是 3 個為負、7 個無法區分。
  - B 在 c = 25 逐一排除任務的 D 介於 +0.158 與 +0.280 之間；三個 training seed 是 +0.231、+0.256、+0.192。
  - S 逐一排除其他 Unseen 任務時，同任務 Δ 介於 −0.176 與 −0.140 之間。

**(9) 圖。** 我讀了兩張 PNG（2100 × 1110 與 2100 × 1560 px，300 dpi，寬 7 吋），把畫出的值與表比對。共比對 44 個點或區間，都相符（以 points 讀圖，誤差 < 0.5）：

- 圖 2 (b)(c)：M4、M6、M7 在兩個時點的 Own 與 Peer，共 12 個點。例如 c = 13 的 Own(M4) 67.7、Peer(M4) 64.3；c = 25 的 Own(M4) 81.9、Peer(M7) 70.4。另有 6 個 R 標籤與 2 個 K 標籤。
- 圖 2 (a)：12/16 是我自己數的。i 的分數 0.1910 高於 j 的 0.1801，所以 Own = 1。四個 k 的分數（0.1860、0.1858、0.1876、0.1847）都高於 l 中的 0.1806、0.1822、0.1823，都低於 0.1890，所以 Peer = 12/16。
- 圖 3 (a)：within-scene 的三個差值、兩個時點，共 6 個。例如 c = 25 的 M6 − M4 是 −6.4 [−10.6, −2.1]。
- 圖 3 (b)：四個條件、兩個時點，共 8 個。例如 c = 25 Reversed 44.4 [38.6, 50.1]。
- 圖 3 (c)：A、P 的 Matched 與 Reversed 距離，共 8 個。例如 c = 25 的動作距離 0.432 與 0.577。
- 圖 3 (d)：D 的 4 個點，例如低錯配一半 c = 25 是 +9.3 [−3.5, +20.5]。

其他檢查結果：

- 兩張圖各自標了配對、場景、任務數，單位標明是 points 或距離。圖 2 的標題、圖 3 的抬頭都寫了 exploratory；圖 3 也寫明 Matched、Reversed、Shared 用真實結局建立。
- 我看不到重疊或被截掉的文字。程式的 `check_text` 確實檢查每段文字 ≥ 6 pt，而且不超出圖框。
- 配色是 Okabe-Ito，各組另用不同的標記形狀區分。
- 檔案大小 43、408、44、334 kB，都在 500 kB 以下。
- `fig1` 不在 `b9deb22` 的變更中。

**(10) manifest 與 checks。**

- `tracked_inputs_of_this_script` 的 33 個 sha256 全部等於我在本機重算的值。
- `inputs` 的 70 個 sha256 都能在四個項目的 manifest 中找到，是抄錄而不是手算。
- `commits_since_base` 的 40 個 commit 與 `git log 7d653bc..c456392` 完全相同。
- `errors_found_and_fixed` 記錄了 A、B 兩個措辭錯誤（major）與其修正。
- `checks.md` 的 73 列中，我逐一核對了 Y1 驗收的分組計數與最大差（31 組合計 112 項，例如 `A-13-wi-M7mM6` 是 9.7e-17）。也核對了 `B/wiring.csv`（1.3e-16、5.6e-17）、`B/repro.csv`（最大 1.34e-07）、`A/anchors.csv`（72 of 72，最大 9.5e-16）、`safe/repro_check.csv`（66 項，最大 1.3e-16）與 `safe/ties.csv`（0）。全部相符。

**(11) 隱私與限制。**

- 7 個追蹤檔案中搜尋不到主機名、絕對路徑、使用者名稱、`@`，也沒有 GPU 型號（RTX、A100、H100、NVIDIA）。
- 沒有檔案超過 3 MB；最大的是 `main_table.csv`，435 kB。
- `git diff 7d653bc HEAD` 中，既有檔案只有 `docs/progress/STATUS.md` 被修改（那是協調者的檔案），沒有任何既有結果檔被改。

## 2. 問題

### Major 1：摘要段的 RQ3 句子用了規格第 6 節第 1 列的結論，而第 1 列不成立

- 位置：`audit/results/final_1223_v3/summary.md` 第 9 行（「可以貼用」的摘要段）。原文：「RQ3：c = 25 時外來畫面的成敗方向改變 M7 的排序，D 是 +0.226，但低錯配的一半區間包含 0，機制暫不判定……」。
- 問題：
  - 「外來畫面的成敗方向改變 M7 的排序」就是第 1 列的結論句：「M7 的排序會隨外來影像所屬執行的成敗方向改變」。
  - 第 1 列不成立：`B-c25-LOWMIS-D` 是 +0.093 [−0.035, +0.205]。依事先寫定的規則，套用的是第 4 列「機制暫不判定」。
  - Matched 與 Reversed 不只差在 donor 的成敗，也差在錯配程度：`B-c25-MIS-A-DIFF` 是 +0.145 [+0.080, +0.222]，`B-c25-MIS-P-DIFF` 是 +0.094 [+0.053, +0.142]。所以把 D 歸因於「成敗方向」，比數字允許的多說了一步，也違反規則 5 的「no causal claim」。
  - 同樣的句子在 Y4 的第一輪稽核（`v3_b.md`，結果第 1 句）已被指出，`rq3_visual_swap.md` 也已改寫。摘要段是給組員直接貼進報告與海報的文字，又把它帶回來了。
- 建議：改成只描述量，例如「RQ3：c = 25 時 Matched − Reversed 的差 D（合併所有配對）是 +0.226 [+0.123, +0.327]，但 Reversed 的錯配也較大，只看低錯配的一半時區間包含 0，所以機制暫不判定，錯配程度不同是替代解釋；……」。改寫後要重數字數（仍須在 180 到 240 之間），並重跑 `--check-docs`。

### Minor

1. **`summary.md` 第 7 節的地位表把 B 的等權分析也歸為 not pre-specified。** 該列寫「時點差、場景等權與任務等權、…：not pre-specified」。這只適用於 A。B 的場景等權、任務等權在規格第 6 節有列出，表中 `B-c25-D-SCENEEQ`、`B-c25-D-TASKEQ` 等也正確標成「v3 規格寫定」。建議改成「A 的場景等權與任務等權」。
2. **c = 13 的 K 在摘要表與 README 只寫「為負」。** `A-c13-K` 的區間 [−0.025, −0.006] 整個在 ±0.03 內，表中讀法是「negative; near zero」。同一張表的 M6 R 有寫「接近 0」，K 卻沒有。建議補上「接近 0」，避免讀者把負的 K 看得比數字大。
3. **「第 4 列都不符合」沒有提到 c = 1。** `summary.md` 第 61 行說 K 的點估計方向沒有隨時點改變。這在 c = 13 與 c = 25 成立，各種敏感度的點估計也都為負。但起始對照 c = 1 的 K 是 +0.002 [−0.002, +0.007]（`A-c1-K`，接近 0）。建議加一句：c = 1 是起始對照、不算主要時點，而且它的區間在 ±0.03 內。
4. **摘要段的「後者主要由一個任務造成」。** S 文件的說法是「大部分來自 SAFE task 5」，並且說明「本項的資料不能分辨 task 5 的結果是來自任務本身、短時間窗或其他原因」。「造成」帶有歸因意味，建議改成「主要來自一個任務（task 5）」。
5. **圖 2 (a) 的「seed 0 … seed 5」是 rollout 的 noise seed，下方文字卻同時用「training seed」。** 兩種 seed 容易混淆。建議把框內標籤改成「noise seed」，或在說明中寫明。另外，worker 已自己指出的「+0」顯示也可一併修正。
6. **斷言只檢查「等於來源」，不交叉檢查。** 例如 `A-c13-OWN-M4` 應等於 `official_table.csv` 的 `A-13-cr-M4`（`A/anchors.csv` 已有這項比對），但改動一邊時程式不會中止。這不是錯誤，任務也沒有要求；如果加上 A 的 Own 與 N 的 cross-scene AUROC 等少數錨點的交叉斷言，可以更早攔住上游的不一致。另外，`manifest.json` 的 `two_run_identical` 是由命令列旗標傳入、不是程式測得的值。本次查核已獨立確認它屬實（見 1(3)）。

### 其他觀察（不計入評分）

- `docs/experiments/README.md` 的總索引還沒有連到 `10_final_v3/`。這屬於 Y6，不是 Y5 的檔案。
- worker 提到 `B/manifest.json` 含 GPU 型號；我另外看到 `docs/experiments/10_final_v3/rq3_visual_swap.md` 的執行時間段也寫了 GPU 型號。兩者都是 Y4 的檔案，Y5 的檔案沒有。是否適用「不得含硬體識別」的規則，請協調者決定。
- `summary.md` 第 1 節沒有提到：用 running-mean 版的 STAC-Single（論文用的版本）時，Unseen Pooled Δ 是 +0.025 [−0.016, +0.071]，無法區分（`S-RMEAN-UNS-POOL-MEAN`，not pre-specified）。這列已在表中，也不支持任何結論；若報告引用論文數字，值得一併說明。

## 3. 查核用的程式與暫存

- 本機（只用標準函式庫）：逐列重選程式與文件數字檢查程式，放在 session 的 scratch，不進 repo。
- server：`$COMP_WORK/audit_tmp/v3_sheet_verify/`，內有 clone、兩次重跑的輸出、擾動測試與重建的 manifest。這些是我建立的，不影響其他目錄。

## 4. 第二輪複核（修正之後）

查核時間：2026-12-17 17:54–17:58（台北時間）。對象：程式 commit `28f02d4`、`5b77e8a`、`17ca869`，輸出與文件 commit `e2be017`。

**結論：通過。沒有 blocker，沒有 major，有 1 個新的 minor。**

### 4.1 數值沒有改變

- `main_table.csv` 的 sha256 仍是 `0020e153…`，與 `b9deb22` 版逐位元相同。`summary_values.json` 也沒有改變（`d378e2be…`）。
- 我用第一輪自己寫的逐列重選程式（只用標準函式庫）重跑一次：482 列全部重選成功，0 列不符。這次也逐列重新套用了規則 4 的讀法，包括「接近 0」與 AUROC 水準對 0.5 的讀法，0 列不符。
- 文件數字檢查：`README.md` 的 58 個數字全部能在表中找到。`summary.md` 有 251 個數字，找不到的只有第一輪已確認的三類：圖 2 示例的 0.333、0.250、0.083，四軌跡組合與有序組合的千分位計數，以及重抽次數 2,000。
- 程式內建的 `--check-docs` 在本機跑出 0 個問題。

### 4.2 在 server 上用新的 clone 重跑

我在 `$COMP_WORK/audit_tmp/v3_sheet_verify2/` 從 mirror 做了新的 `git clone`（HEAD `e2be017`），然後執行一次 `v3_summary.py`。

- 程式印出「482 rows, every row re-selected from its source and equal」。
- 程式自己做的第二次執行顯示 7 個輸出都相同。
- 這 7 個輸出與 repo 中已提交的檔案用 `cmp` 比對，全部逐位元相同。

### 4.3 擾動輸入

這次的擾動都在 clone 內做，每次做完都用 `git checkout` 還原；最後確認 clone 的工作區是乾淨的。

| 擾動 | 第一輪 | 這一輪 |
|---|---|---|
| `A/contrasts.csv` 的 c = 13 Own(M4) 加 1e-4 | 不中止 | 中止：`AssertionError: ('A-c13-OWN-M4', 'N-A-13-cr-M4', 'value', 0.67733…, 0.67723…)` |
| `official_table.csv` 的 `A-13-cr-M4` 值加 1e-4 | 未測 | 中止，同一個交叉錨點（方向相反） |
| `B/contrasts.csv` 的 c = 25 Matched 加 0.01 | 未測 | 中止：`AssertionError: (25, 'D')`，即 D = Matched − Reversed 的恆等式 |
| `A/contrasts.csv` 的 c = 25 Peer(M7) 加 1e-3 | 未測 | 中止：`AssertionError: (25, 'M7', 'R = Own - Peer')` |

結果：第一輪 minor 6 指出的缺口已經補上。`checks.md` 第 73 列記錄這 23 個等式。我核對了這個數字：3 個 Own 錨點，加上 5 個監控器（M4、M6、M7、SAFE-LSTM、STAC-Single）在 3 個時點的 R 共 15 個，加上 3 個 K、2 個 D，合計 23。

worker 說 A 與 N 的錨點只在 c = 13 檢查，因為 c = 25 有流失。這一點屬實：`A-c25-OWN-M4` 是 15,466 對，第二階段 cross-scene 的 c = 25 是 15,713 對，兩者是不同的母體。

### 4.4 major 1 的修正

摘要段（`summary.md` 第 9 行）的 RQ3 句子已改成：「c = 25 時 Matched − Reversed 的差 D（用真實結局建立的人為對照，合併所有配對）是 +0.226，但 Reversed 的錯配也較大，只看低錯配的一半時區間包含 0，所以機制暫不判定」。

- 這句不再使用第 1 列的結論句，也沒有因果說法。
- 它說明了 D 是合併所有配對的值，並說明 Matched 與 Reversed 是用真實結局建立的人為對照。
- 它把錯配列為不能判定的原因：`B-c25-MIS-A-DIFF` 是 +0.145 [+0.080, +0.222]，`B-c25-MIS-P-DIFF` 是 +0.094 [+0.053, +0.142]。
- 它依第 4 列寫「機制暫不判定」：`B-c25-LOWMIS-D` 是 +0.093 [−0.035, +0.205]。
- 句子沒有直接寫出「替代解釋」這個詞。不過「Reversed 的錯配也較大」已經表達同一件事，第 3 節也明寫了替代解釋，所以我不計為問題。

字數：我自己數的結果是 211 個 CJK 字（另有 33 個全形標點），在 180 到 240 之間。

我也逐句對照規則 5，檢查了修改過的句子：

- 摘要段。
- 第 2 節的 K 列與第 4 列說明。
- 第 7 節的地位表。
- 圖 2 的中英文圖說。
- `README.md` 的 RQ2 段與 Y5 稽核列。

沒有發現違反規則的地方。

### 4.5 第一輪的 minor

1. 第 7 節的地位表已改成「A 的場景等權與任務等權」。我核對了表中的地位：`A-c13-K-SCENEEQ` 與 `A-c13-K-TASKEQ` 是 not pre-specified；B 的等權版本是「v3 規格寫定」。已修正。
2. 摘要段、第 2 節的表、`README.md` 都已寫成「為負，接近 0」。`A-c13-K` 是 −0.015 [−0.025, −0.006]，整個區間在 ±0.03 內。已修正。第 4 節的表（A 與 B 合起來）還沒改，見新 minor 1。
3. 第 4 列的說明已補上 c = 1：`A-c1-K` 是 +0.002 [−0.002, +0.007]，標為起始對照。文中說「K 的點估計在 c = 13、c = 25 與所有列出的敏感度中都為負」。我逐列確認了 c = 13 與 c = 25 的 27 列 K 值都為負（計數列與 c = 1 不算在內）。這 27 列包括：主要時點、全部合格的場景、noise seed 0/2/3/4/5、同或不同 noise seed、每個 training seed、兩種等權、逐一排除任務的最小與最大值，以及時點差那三列。逐一排除任務的正值計數 `A-c13-K-LOTO-NPOS` 與 `A-c25-K-LOTO-NPOS` 都是 0。這句話成立。已修正。
4. 摘要段已改成「主要來自一個任務（task 5）」。已修正。
5. 圖 2 (a) 的執行標籤改成「ns 0 … ns 5」，圖中也加了「ns = noise seed of the run」，逐 seed 的 R 寫成「+0.25, 0, 0」。我從 `A/example_two_scenes.csv` 核對了圖中的值：
   - i 是 noise seed 3，j 是 noise seed 0，兩個起點的 ns 1 都不在 E。
   - 三個 training seed 的 Own 是 1、0、0，Peer 是 12/16、0/16、0/16，平均是 Own 0.333、Peer 0.250、R 0.083。

   已修正。
6. 交叉錨點已加上，見 4.3。`manifest.json` 的 `two_run_identical` 現在是布林值 `true`，由程式自己的第二次執行測得。已修正。

### 4.6 圖

我讀了新的圖 2 PNG，把 20 個值與表比對，全部相符（以 points 讀圖，誤差 < 0.5）：

- Own 與 Peer：3 個監控器 × 2 個時點，共 12 個。例如 c = 13 的 M7 是 62.3 / 60.5；c = 25 的 M6 是 71.1 / 66.7。
- R 標籤 6 個。
- K 標籤 2 個。c = 13 的 K 標籤加了「near zero (95% CI within ±0.03)」。

我也檢查了版面與標示：

- 沒有重疊或被截掉的文字。
- 「exploratory」、配對 / 場景 / 任務數與單位都還在圖上。
- 檔案大小是 43 kB（PDF）與 409 kB（PNG），都在 500 kB 以下。

圖 3 與第一輪的檔案逐位元相同（PNG 的 sha256 是 `1f1371ca…`），我重新看過一次，沒有變化。

### 4.7 manifest 與 checks

- `outputs_of_this_script` 的 7 個 sha256，全部等於 repo 中檔案的值。
- `tracked_inputs_of_this_script` 的 33 個 sha256，全部等於本機重算的值。
- `commits_since_base` 有 45 個 commit，與 `git log 7d653bc..17ca869` 完全相同。
- `errors_found_and_fixed` 新增了 Y5 的紀錄。
- 7 個 Y5 檔案中，搜尋不到主機名、絕對路徑、使用者名稱、`@` 或 GPU 型號。

### 4.8 新的 minor 與觀察

**新 minor 1：** `summary.md` 第 4 節的表（第 96 行）寫「c = 13 為負，c = 25 無法區分」，沒有加「接近 0」。這與第 2 節及摘要段不一致。數字本身沒有錯，但建議補上，避免讀者覺得負的 K 比實際的大。

**觀察（不計分）：**

- `checks.md` 開頭列出的稽核紀錄只有四個項目，沒有 `v3_sheet.md`。
- `README.md` 的 Y5 列寫著「待複核」，這次複核通過後需要更新。這兩個檔案都不是我的，交給協調者或 worker 處理。
- 第一輪提到的 `B/manifest.json` 與 `rq3_visual_swap.md` 中的 GPU 型號屬於 Y4 的檔案，仍待協調者決定。

### 4.9 第二輪的暫存

- server：`$COMP_WORK/audit_tmp/v3_sheet_verify2/`，內有 clone 與重跑的輸出。擾動測試已全部還原。
- 本機：scratch 中的 `reselect.py`、`docnums.py`，以及擾動腳本，都不進 repo。
