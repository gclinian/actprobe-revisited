# 查核：v3_final（第三階段交付的總檢查）

**結論（2026-12-17 18:23 台北時間，查核對象 commit `59ad69c`）：不通過，有 3 個 major、9 個 minor。數字、重現與完整性都通過；問題都在措辭。**

- 數字：從全新 clone 重跑 `v3_summary.py`，`main_table.csv`、`summary_values.json`、`checks.md` 與圖 2、圖 3 的 PDF / PNG 逐位元相同。圖 1 也用它的產圖程式從已追蹤的檔案重畫，逐位元相同。用 seed 抽出的 30 列都能從來源檔重選出完全相同的值；其中 6 列我用自己的程式從原始分數重算，點估計與區間都相同（最大差 2.0e-15）。
- 完整性：`7d653bc..HEAD` 沒有改到先前的結果檔、報告、海報或先前的文件，只改了允許的三份 README 與進度表。新增的檔案沒有洩漏私人資訊，也沒有檔案超過 3 MB。工作目錄乾淨，與 `origin/main` 相同，mirror 也已同步。
- 3 個 major：
  1. `rq3_visual_swap.md` 從一個無法區分的差說「Matched 與 Original 幾乎相同」，再由此推出結論。
  2. `STATUS.md` 把解讀表第 1 列的結論套到全部監控器，而這一列只有 M6 在 c = 13 時成立；同一句還把負的 K 寫成不限時點的一般結論。
  3. `rq3_visual_swap.md` 的結果第 1 點先把 D 寫成 M7 的行為，第 2 點才說「機制暫不判定」。

我只寫了這份筆記，沒有修改任何受查的檔案。server 上的工作都在 `$COMP_WORK/audit_tmp/v3_final/`，那裡有一份全新 clone，mirror 沒有動到。我的比對程式在本次 session 的暫存目錄裡，不在 repo 中：本機的程式只用 Python 標準函式庫，server 上的程式用 numpy，而且沒有 import `comp`。

## 1. 交付是否齊全（團隊計畫第 6 節、規格第 2 節）

| 交付 | 位置 | 判定 |
|---|---|---|
| `manifest.json` | `audit/results/final_1223_v3/manifest.json` 包含 `versions`、`inputs`（sha256）、`fold_isolation`、`random_seeds`、`commands`、`compute_cost`、`deviations_from_specification`、`errors_found_and_fixed`、`outputs_of_this_script`（sha256）與 `two_run_identical` = true。我用 sha256 重算 7 個輸出檔，都與 manifest 相同 | 齊全 |
| `checks.md` | 共 74 列，涵蓋 Y1 到 Y5，每列都有要求、量到的值與檔案 | 齊全 |
| `safe_by_task.csv` | 有頂層一份與 `safe/` 一份，兩份逐位元相同。欄位有 split、task、成敗數、配對數、權重、兩個模型的 AUROC 與 Δ | 齊全；只有 NA 的寫法有問題（minor 7） |
| `A/peer_by_pair` | 存成 `A/peer_by_pair.csv.gz`，壓縮的事在 `docs/experiments/README.md`〈執行時才決定的事〉與 `rq2_score_replacement.md` 第 9、10 節都有說明。欄位有配對、兩側的 donor 數、Own、Peer 與 PeerIncl（M4、M6、M7、SAFE-LSTM、STAC-Single） | 齊全，壓縮有說明 |
| `A/contrasts.csv` | 包含 R、K 與各項敏感度，每列有 pairs、scenes、tasks、方向、status。時間記錄在 `A/timing.json` | 齊全 |
| `B/coverage.csv`、`B/swap_by_pair.csv`、`B/contrasts.csv` | 覆蓋率、剔除原因（`coverage_excluded.csv`）、四個條件、D、A / P 的距離與低錯配一半的值都在。每個 training seed 的 s(i, j) 在 `swap_scores.csv.gz` | 齊全 |
| `main_table.csv` | 共 482 列，含 policy、inputs、cutoff（呼叫數與環境步）、母體、評分、fold、配對 / 場景 / 任務數、0–1 值、points、區間、status、讀法與來源 | 齊全；有 20 列 S 缺配對數（minor 6） |
| `figures/` 與產圖命令 | 圖 1 的命令在 `rq1_safe.md`〈如何重跑〉與 manifest 的 `commands.Y2_S`，圖 2、圖 3 的命令在 `summary.md` 第 8 節 | 齊全 |
| `summary.md` | 〈摘要〉段有 211 個中文字（`--check-docs` 量到），符合約 200 字的要求；另有〈限制〉段，第 5 節是圖說 | 齊全 |
| 規格 Y0 | `docs/plan/PLAN_1223_V3.md` 在 15:54:03 提交（`fa20f39`），早於第一個結果 commit，之後沒有再改過 | 符合 |

## 2. 可重現性

- **全新 clone。** 我在一台 server 上把公開 repo clone 到 `$COMP_WORK/audit_tmp/v3_final/clone`，HEAD 是 `59ad69c`。私人的 `local/paths.env` 從 mirror 複製過來；`work/rq3` 用 symlink 唯讀指向 mirror 的 `work/rq3`，供單元測試讀取。我依 `summary.md` 第 8 節的兩行指令執行，第一次約 19 秒（含程式內部的第二次執行）。
- **逐位元比較。** `main_table.csv`、`summary_values.json`、`checks.md`、`fig2_score_replacement.{pdf,png}`、`fig3_visual_evidence.{pdf,png}` 都與 repo 中的檔案逐位元相同。`manifest.json` 有 4 處不同，都屬於執行紀錄：`head_at_this_manifest`（我這次是 `59ad69c`，repo 中是 `17ca869`）、commit 清單多了之後的 7 個 commit、時間（3.8 秒對 3.3 秒）與執行時刻。沒有任何數值或 sha256 不同。
- **圖 1。** 用 `audit/scripts/v3_safe_fig.py` 從 clone 中已追蹤的 `safe/` 重畫，PDF 與 PNG 都與 repo 中的檔案逐位元相同。
- **A 的單元測試。** 執行 `v3_a_tests.py`，結束碼 0，5 項都 `passed=True` 而且 `fails_on_bad_input=True`。去掉時間欄位之後，輸出的 `unit_tests.json` 與 repo 中的檔案相同。
- 我沒有重跑任何推論，也沒有使用 GPU。

## 3. 30 列的追溯（seed 20261223）

抽樣方法：用 `random.Random(20261223)`，依 S、A、B 的順序，從每個區塊各抽 10 列，共 30 列。我用自己的讀取器解析每一列的 `source_selector`，從 `source_file` 重新選出對應的列，再比較值與區間（容許 1e-12 的相對差）。

- S：`S-STAC-PAPER-UNS`、`S-STAC-RMEAN-GAP-SEEN`、`S-SEEN-CROSS-MEAN`、`S-RMEAN-SEEN-POOL-MEAN`、`S-SEEN-W-S0`、`S-SEEN-W-MEAN`、`S-SEEN-W-S2`、`S-UNS-POOL-S1`、`S-UNS-RESID-S0`、`S-STAC-PAPER-SEEN`。
- A：`A-c13-R-M6`、`A-c25-R-M4-LOTO-NIND`、`A-c13-R-M4-SAMENS`、`A-c13-R-M7`、`A-c25-K-SCENEEQ`、`A-c1-PEERINCL-STAC`、`A-c13-R-M7-LOTO-MAX`、`A-c13-PEERINCL-M7`、`A-c13-PEER-SAFE`、`A-CUT-OWN-M7-DIFF`。
- B：`B-c13-D`、`B-c13-NAT-M4`、`B-c13-POP-ORDERED`、`B-c13-M6-D`、`B-c13-NAT-M7`、`B-c25-D`、`B-c13-LOWMIS-MATCH`、`B-c25-D-NPAIRS-POS`、`B-c25-D-TASK-LIVINGROOMSCENE1putboththealphabetsoupan`、`B-c13-D-NPAIRS-ZERO`。

結果是 30 / 30 相等。其中 `S-RMEAN-SEEN-POOL-MEAN` 的 `source_selector` 只寫了分解檔，區間是我另外從 `safe/stac_rmean/bootstrap.csv` 第 68 列找到的，數值相同（minor 6）。我也對全表 482 列檢查 points 是否由原始值進位一次：只有 3 處與我的格式不同，都是寫出時去掉了結尾的 0（例如 8.70 寫成 8.7、0.00 寫成 0.0），不是數值錯誤。

**6 列追到原始分數。** 我在 server 上用自己的程式讀取 `rq3/scores/main/lstm-{M4,M6,M7}-c{13,25}.npz` 的 `score`、審計根目錄下的 `results/rep/episodes.csv`（in_E、n_calls、fail），以及 `B/swap_scores.csv.gz`，自己建立母體、h 函數與加權方式。重抽也是自己實作的：先把 500 個 (task, init) 排序，以 `default_rng(20261118)` 在每個任務內做 multinomial 抽樣；跨場景配對的權重是兩個場景抽中次數的乘積。

| id | 我的值 [95% CI] | 表中的值 | 最大差 | 配對 / 場景 |
|---|---|---|---|---|
| `A-c13-R-M6` | 0.014970 [0.008031, 0.023543] | 相同 | 5.9e-17 | 26,062 / 480 |
| `A-c13-R-M7` | 0.018911 [0.009545, 0.030420] | 相同 | 9.7e-17 | 26,062 / 480 |
| `A-c13-PEERINCL-M7` | 0.607721 [0.558203, 0.657332] | 相同 | 2.0e-15 | 26,062 / 480 |
| `B-c13-NAT-M4` | 0.593137 [0.544331, 0.640713] | 相同 | 0 | 816 / 106（9 個任務） |
| `B-c13-NAT-M7` | 0.574755 [0.524470, 0.623154] | 相同 | 1.1e-16 | 816 / 106 |
| `B-c25-D` | 0.226144 [0.123315, 0.327298] | 相同 | 1.7e-16 | 510 / 73 |

同一段程式算出的 c = 25 逐對 D 是 296 對為正、90 對為 0、124 對為負，與 `B-c25-D-NPAIRS-*` 相同。

## 4. 文件中的數字與圖

- **`--check-docs`**（在 clone 中執行）：`summary.md`、`10_final_v3/README.md` 與 `complementarity/README.md` 的 v3 部分沒有問題。`docs/experiments/README.md` 第 203 行以後的第三階段一節，以及 `README.md` 的 v3 段落（第 73–94、261–267 行），也沒有問題；其他被列出的數字都在第一、二階段的段落。`STATUS.md` 最後一個 v3 項目（第 153–159 行）只有 80.5 不在表中（minor 8）。四份項目文件中，不在表中的數字都來自各自的結果檔（例如 `foundation/baselines.csv`、`B/checks.md`、`A/cutoff_difference.csv`），而且已由各項目的查核核對過；我抽查了 `foundation.md` 第 221 行的 −0.0545 [−0.0995, −0.0143]，與 `baselines.csv` 第 25 列相同。
- **id 與數字是否對應。** 我另外寫了一個程式：在 `summary.md`、`10_final_v3/README.md`、`docs/experiments/README.md` 與 `README.md` 中，每一行凡是寫了 id 的，就檢查同一行是否出現該 id 的格式化值。沒有一處數字配錯 id；沒有對上的都是只引用 id 而不寫數字的地方，或是用百分比、科學記號寫出的情形。
- **讀法。** `main_table.csv` 中所有 AUROC 差值列的 `reading`，都符合「為正 / 為負 / 無法區分」與「接近 0 = 整個區間在 ±0.03 內」的規則；例外只有第一、二階段事先約定的 4 列（`N-G-dfusion`、`N-G-dvision`、`N-D-main`），沿用各自原本的讀法。`not pre-specified, descriptive` 共 93 列，與索引所寫的數目相同。
- **K 的敏感度。** `summary.md` 第 61 行說 K 的點估計在 c = 13、c = 25 與所有列出的敏感度中都為負。我列出 `A-*-K*` 的每一列（不含 c = 1）檢查，結論成立。
- **圖 1。** Seen、Unseen 各 split 的 Pooled 與同任務 Δ（例如 Unseen split 1 的 −37.7、平均 −14.1 與 +6.2），以及 split 1 中 T5 的 624 / 673，都與 `S-*` 列相同。圖上有「Exploratory」與「point estimates, no intervals」的標示，沒有文字被裁切或重疊。
- **圖 2。** 三個監控器在兩個時點的 R 與 K（−0.015 [−0.025, −0.006]、−0.015 [−0.031, +0.000]），以及樣本數 26,062 / 480 與 15,466 / 340，都與表相同；cutoff 的呼叫數與環境步都有標，也寫了「K is not a visual gain」。沒有文字被裁切或重疊。
- **圖 3。** (a) 的三個自然輸入差值、(b) 的四個條件、(c) 的距離與 (d) 的 D（+22.6、+9.3、+4.6、−1.9），都與表相同；樣本數齊全，也有人為對照的警語。缺環境步與「機制暫不判定」的標示（minor 5）。沒有文字被裁切或重疊。

## 5. 措辭

已確認的部分：
- 每份 v3 文件都標明「探索性」。
- 不能當證據的比較都標為 not pre-specified，`docs/experiments/README.md`〈不能當證據的比較〉也列出了它們。
- K 都寫明「不是視覺增益」。
- A 與 B 不相加減，也不換算成百分比。
- 沒有說模型「看見失誤」或「認出失敗」，也沒有從 Matched / Reversed 推出可部署的 AUROC。
- RQ1 只用規定的那一句話；恆等式寫明是會計恆等式。
- 時點差只在共同配對上直接估計，而且標為 not pre-specified。

問題見下節。

## 6. 發現

### Major

**M1. `docs/experiments/10_final_v3/rq3_visual_swap.md` 第 13 行與第 259 行：從無法區分的差說兩者「幾乎相同」，再推出結論。**
- 原文：第 13 行「Matched 與 Original 幾乎相同（Original − Matched = −0.017 [−0.043, +0.006]）」；第 259 行「Matched 與 Original 幾乎相同，所以在這裡『只要換成別次的畫面就掉分』並不成立；降低出現在畫面來自相反結果的時候。」
- 表中的值：`B-c25-OmM` = −0.017 [−0.043, +0.006]，讀法是 `cannot be distinguished`。下界 −0.043 超出 ±0.03，所以依規則不能寫「接近 0」，更不能寫兩者相同（規則 4，以及規格第 6 節的「不把不顯著說成等效」）。第 259 行又從這個等效說法推出結論。
- 建議改成：第 13 行「Original − Matched = −0.017 [−0.043, +0.006]，無法區分；區間不在 ±0.03 內，不能說兩者相同。Reversed 是 0.443 [0.386, 0.501]。」第 259 行「Original − Matched 無法區分（−0.017 [−0.043, +0.006]），Original − Reversed 為正（+0.209 [+0.108, +0.310]，`B-c25-OmR`）。這只描述 Reversed 較低，不表示 Matched 與 Original 相同，也不是因果。」

**M2. `docs/progress/STATUS.md` 第 156 行（最後一個 v3 項目）：把解讀表第 1 列的結論套到全部監控器，而且負的 K 沒有限定時點。**
- 原文：「把一次執行的分數換成同起點其他執行的分數，跨場景的排序大部分保留。」以及「有影像的監控器沒有更依賴當次執行。」
- 表中的值：第 1 列要求「Peer 下界 > 0.5，而且 R 的區間在 ±0.03 內」，只有 c = 13 的 M6 成立（`A-c13-R-M6` +0.015 [+0.008, +0.024]）。`A-c13-R-M4` 是 +0.034 [+0.021, +0.049]，`A-c13-R-M7` 的上界是 0.0304，c = 25 的三個 R 在 +0.044 到 +0.075 之間，都不符合。K 只在 c = 13 為負（`A-c13-K`）；c = 25 無法區分（`A-c25-K` −0.015 [−0.031, +0.000]）。而且 K 比的是 M7 與 M4，不包括 M6。`rq2_score_replacement.md` 已因為同樣的問題修正過一次（v3_a 的 minor），進度表又寫回來了。
- 建議改成：「把一次執行的分數換成同起點其他執行的分數時，三個監控器都有損失（R 為正）；只有 c = 13 的 M6 符合解讀表第 1 列（排序保留了大部分，區間排除大於 0.024 的損失）。……在 c = 13，M7 換掉當次分數時損失的比 M4 少（K 為負）；c = 25 的 K 無法區分，不下結論。」
- `docs/progress/` 不歸 worker 修改，需要由負責進度表的人更正。

**M3. `docs/experiments/10_final_v3/rq3_visual_swap.md` 第 11 行（結果第 1 點）：在說明「機制暫不判定」與「人為對照」之前，先把 D 寫成 M7 的行為。**
- 原文：「1. 在 c = 25，把外來畫面從同結果的另一次執行改成相反結果的另一次執行時，M7 的配對值平均下降：D = Matched − Reversed = **+0.226 [+0.123, +0.327]**……」。「機制暫不判定」要到第 2 點才出現，「Matched 與 Reversed 用真實結局建立人為對照，不能部署」則要到第 9 節。
- 要求：本次檢查要求 B 的「機制暫不判定」寫在任何描述之前（規則 5，B）。這份是 B 的項目文件，結果第 1 點又是讀者最先看到的句子。
- 建議：在第 1 點之前加一句：「依事先寫定的規則（規格第 6 節第 4 列），c = 25 的機制暫不判定：低錯配一半的 D 區間包含 0，『動作與本體狀態錯配程度不同』列為替代解釋。Matched 與 Reversed 用真實結局建立人為對照，不能部署，不作因果說法。」第 1 點則改寫成「合併所有配對的 D = Matched − Reversed = +0.226 [+0.123, +0.327]……」。

### Minor

1. **其他文件也在「暫不判定」之前先寫 D（與 M3 同類，但這些地方的 D 前面已經有「人為對照」，或同一句就寫了暫不判定）。**
   - `summary.md`：第 9 行「c = 25 時 Matched − Reversed 的差 D（……）是 +0.226，但……所以機制暫不判定」；第 3 節的表（第 70–80 行）在讀法（第 86–87 行）之前。
   - `10_final_v3/README.md` 第 11 行，以及 `README.md` 第 88–94 行。
   - `STATUS.md` 第 157 行。
   - `rq3_visual_swap.md` 第 257 行（〈可以說〉第一點，「M7 的同場景排序從 0.670 降到 0.443」）。
   - 建議：每一處都先寫「依事先寫定的規則，機制暫不判定」，再寫 D。summary 第 3 節在表前加一句。
2. **`docs/experiments/10_final_v3/README.md` 第 33 行與第 48 行的狀態過時。**
   - 原文：第 33 行「第一輪 1 個 major……，已修正，待複核」，第 48 行把「Y5 修正後的複核」列在〈還沒有回答的事〉。
   - 實際：`v3_sheet.md` 的第二輪複核已通過（`13462c7`）；`v3_index.md` 也沒有列在查核表中。
   - 建議改成：「第一輪 1 個 major……，第二輪複核通過；1 個新的 minor」，第 48 行只留「報告與海報的更新（Y6）」，另外在查核表加上 `v3_index.md`。
3. **`summary.md` 第 9 行與第 11 行引用了任務層級區間，但沒有標 not pre-specified。**
   - 原文：「把任務也當成樣本時無法區分」「把任務也當成樣本時（既有的任務層級區間），Unseen 同任務差值的區間包含 0」。
   - 實際：`S-UNS-SAME-MEAN-TASKBOOT` 的 status 是 `not pre-specified, descriptive`；`README.md` 已在第二輪查核後加上明顯的標示。
   - 建議：在這兩處加上「（not pre-specified，描述）」。
4. **`summary.md` 第 2、3 節的表只有 0–1 值，沒有 points 欄**（第 43–52 行、第 70–80 行；規則 4 要求表同時列出 0–1 值與 points）。目前只在表後的句子中給了少數幾個 points。建議：每格加上「（points）」，或另加 points 欄，像第 1 節的表那樣。
5. **圖 3 與它的圖說沒有寫出 cutoff 的環境步，也沒有標出 B 的讀法。**
   - 圖上與 `summary.md` 第 112、114 行只寫「c = 13 / c = 25」，沒有「Policy Call（130、250 個 environment step）」；圖 2 有寫。
   - (d) 沒有寫「依事先寫定的規則，機制暫不判定」。
   - 建議：在圖 3 的底註與圖說加上「c = Policy calls (130 / 250 environment steps)」，並在 (d) 的標題加上「mechanism not judged (low-mismatch interval includes 0)」。
6. **`main_table.csv` 有 20 列 S 有區間卻沒有配對數**（`n_pairs` 空白）。
   - 例如 `S-UNS-MACRO-MEAN`、`S-UNS-F29-POOL-MEAN`、`S-UNS-F29-SAME-MEAN`、`S-UNS-SAME-MEAN-TASKBOOT`，`summary.md` 第 30、33 行都引用了它們。
   - 另外 `S-RMEAN-*` 的 `source_selector` 只寫了分解檔，沒有寫出區間來自 `safe/stac_rmean/bootstrap.csv` 的哪一列。
   - 建議：填上每個 split 的配對數（或寫明「同 `S-UNS-SAME-MEAN`」），並在 selector 加上 bootstrap 那一段。
7. **`safe_by_task.csv` 中全成或全敗的任務留空，沒有寫 NA。**
   - 共 4 列：split 0 seen task 8、split 1 unseen task 8、split 2 seen task 1、split 2 unseen task 8。這 4 列的 `auroc_safe_lstm`、`auroc_stac_single`、`delta` 都是空白。
   - 團隊計畫第 6 節寫「無法取到的欄位標 NA」，`rq1_safe.md` 的表也寫 NA。
   - 建議：寫出字面上的 `NA`，或在文件中說明空白就是 NA。
8. **`STATUS.md` 第 155 行的「跨任務配對占 80.5%」不是 `main_table.csv` 的值。** 它是 1 − w 推出來的。建議改成「同任務配對占 19.47%（`S-UNS-W-MEAN`）」。
9. **規格第 9 節的變更紀錄是空的。** 但執行時確實有偏離，例如 S 的同分規則、加上去的 not-pre-specified 分析、A 解讀表第 2 列逐一判定每個監控器。這些偏離記在 manifest 的 `deviations_from_specification` 與各項目文件，內容完整，只是沒有寫進規格指定的位置。`docs/plan/` 不歸 worker 修改；建議由負責人在第 9 節加一行，指向 manifest 的這個欄位。

## 7. 完整性

- `git diff --stat 7d653bc..HEAD`：107 個檔案，其中 103 個是新增，都在 `audit/results/final_1223_v3/`、`audit/scripts/v3_safe_*.py`、`complementarity/{scripts,src/comp,tools}/` 的 v3 檔案、`docs/experiments/{05_audit,10_final_v3}/` 與 `docs/plan/PLAN_1223_V3.md`。只修改了 4 個檔案：`README.md`、`complementarity/README.md`、`docs/experiments/README.md` 與 `docs/progress/STATUS.md`。刪除的 7 行都是這幾份檔案中被改寫的標題或說明，沒有改到先前的結果檔、報告、海報或其他文件。
- 洩漏檢查：用私人的樣式檔（9 個樣式，這裡不列出）掃描 107 個檔案；gzip 檔先解壓，PDF / PNG 用 strings 取出文字。沒有任何符合的項目。另外以通用樣式檢查絕對路徑、e-mail 與 GPU UUID，也沒有符合的項目。沒有檔案超過 3 MB。
- 本機 HEAD 與 `origin/main` 都是 `59ad69c`，工作目錄乾淨。mirror 的 HEAD 也是 `59ad69c`，而且乾淨。

## 8. 依據

- 我寫的程式（都在 session 暫存目錄）：
  - `trace.py`：30 列的追溯。
  - `idcheck.py`：檢查每個 id 與同一行的數字。
  - `raw6.py`：從原始分數重算 6 列，在 server 上執行。
- server 上的輸出在 `$COMP_WORK/audit_tmp/v3_final/`：`clone/`、`run1.log`、`run2.log`、`tests.log`、`raw6.log`。
- 時間（台北時間）：2026-12-17 18:05–18:23。
