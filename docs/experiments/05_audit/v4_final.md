# 查核：v4_final（第四階段換版之後的總檢查，examiner finver）

**第 2 輪結論（2026-12-20 00:58 台北時間，查核對象 commit `4613e5d`）：通過。第 1 輪的 major 已修正；沒有 blocker 或 major，只有 1 個 minor（索引中 `v4_final.md` 的狀態寫的是第 1 輪的「不通過」）。第 1 輪的 nit 2 是我的程式錯誤，撤回。詳見第 10 節。**

**第 1 輪結論（2026-12-20 00:52 台北時間，查核對象 commit `f65951f`）：不通過，有 1 個 major、2 個 minor、2 個 nit。報告、海報、數字、結果檔、摘要與完整性都通過；major 在頂層 `README.md` 的一句措辭。以下第 1–9 節是第 1 輪的紀錄，每項發現的處理結果寫在第 8 節。**

- 換版：`docs/report/main.tex`、`docs/poster/poster.tex` 與最後查核過的草稿（`e7a1dcb` 的 `main_v4.tex`、`poster_v4.tex`）相比，只差列出的小修與檔頭註解，沒有任何數字、id、讀法或狀態改變。
- PDF：從已 commit 的原始檔重建，頁數相同，`pdftotext` 的輸出逐位元相同，海報預覽圖也逐位元相同。
- 數字：每個巨集呼叫都有定義；`v4_numbers.tex` 與 `v4_table.csv` 一致（我自己的解析程式）；`summary.md` 的 96 個數字全部相同。
- 結果檔：先前各階段的結果檔、`complementarity/results/` 與 v3 的巨集檔自 `97d093f` 起沒有改變。
- 1 個 major：頂層 `README.md` 對暫不判定的 I 用了效果動詞（“changes the image gain ... by I = +1.0”）。報告摘要在 `e7a1dcb` 已經因為同一個原因改掉這句話。

我只寫了這份筆記，沒有修改任何受查的檔案，也沒有用 server 或 GPU。比對程式與建出的檔案都放在本機的暫存資料夾，不進版控：`macros.py`、`sumcheck.py`、`links.py`，以及重建的 PDF 與裁切圖。

## 1. 換版（草稿 → 正式檔）

做法：用 `git show e7a1dcb:docs/report/main_v4.tex` 與 `:docs/poster/poster_v4.tex` 取出草稿，與 HEAD 的 `main.tex`、`poster.tex` 做 `diff`，然後逐行讀過每一處改動。

| 檔案 | 改動 | 判定 |
|---|---|---|
| `main.tex` 第 3 行 | 檔頭註解 “V4 draft” 改為 “The study told in three stages (V4)” | 允許 |
| `main.tex` 第 86、98、136 行與圖 14 的圖說 | “fixed ... before their numbers” 改為 “fixed before any of their test numbers, in the V4 plan and its dated additions” | 允許，而且正確：改寫的定義在 14:43 寫成、`4d1f30b`（14:44:58）commit；外洩檢查的寫定是 `a022cb2`（16:43:29）；test 分數從 23:27 起才計算 |
| `main.tex` 第 260 行，Stage 3 (i) 的結尾句 | “a lead, not proof that the monitors read only motion” 改為 “a lead, not proof, that the actions already carry the cues that images would add” | 允許。前面關於路徑長度、NEAR 的組成與「動得少本身就是失敗」的三個保留都還在 |
| `main.tex` 第 277 行，Stage 3 (iii) | 外洩檢查加上 “on the \Vnp{V4-E2-PERM-F0S0} pairs of fold 0”（印出 170） | 允許；與 `v4_table.csv` 的 n_pairs 相同 |
| `main.tex` 第 1351 行，附錄 J 的 Status | 加上兩項日期紀錄：E2 的改寫（14:43，試跑之前）與外洩檢查（16:43） | 允許；時間與計畫第 8 節及 commit 時間相符 |
| `main.tex` 第 1517 行，E2: limits | “task” 改為 “task id” | 允許 |
| `poster.tex` 第 1 行 | 檔頭註解與建置指令 | 允許 |
| `poster.tex` 第 207 行 | 第二個選定條件改為 “its measured time let the full run finish before the deadline” | 允許；與計畫第 4.2 節及附錄 J 的選定規則相符 |
| `poster.tex` 第 217、221 行 | (iii) 的註記符號 § 改為 ¶（(ii) 仍用 §） | 允許；¶ 有正確顯示，log 沒有缺字 |
| `poster.tex` 第 219、246、250–251 行 | 只改間距 | 允許 |

其他：`main_v4.tex` 與 `poster_v4.tex` 已不存在。`build_docs.sh`、`v4_figure.py` 與兩份原始檔都不再引用它們。還提到它們的地方只有 `v4_report_numbers.py` 的歷史說明、`STATUS.md` 的舊紀錄、計畫第 8 節最後一行與 `v4_e1_numbers.md`，都是歷史紀錄，沒有程式使用。`v4_report_numbers.py` 只改了 `MAIN_TEX` 與說明文字。

## 2. PDF

做法：用 `build_docs.sh` 把兩份 PDF 重建到暫存資料夾，再與 repo 中的 PDF 比對頁數、metadata 與 `pdftotext -layout` 的輸出，並檢查 log 與文字。

| 項目 | 報告 | 海報 |
|---|---|---|
| 頁數與尺寸 | 29 頁，letter；與 `docs/report.pdf` 相同 | 1 頁，A0（2383.94 × 3370.39 pt）；與 `docs/poster.pdf` 相同 |
| `pdftotext` 與 repo 的 PDF | 逐位元相同 | 逐位元相同 |
| Overfull box／undefined／Missing character | 0／0／0 | 0／0／0 |
| 文字中的 “??”、“pending”、“missing figure” | 0 | 0 |
| Metadata | 沒有 Title 或 Author；Creator “LaTeX with hyperref”，Producer “xdvipdfmx (0.1)” | 沒有 Title 或 Author；Creator “tectonic” |
| 正文結束 | 第 7 頁（Conclusion、Code、AI 聲明，References 從第 7 頁開始，附錄 A 在第 8 頁） | — |

- `docs/poster_preview.png` 與重建的預覽圖逐位元相同（1192 × 1686），所以它顯示的是新海報。
- 看過的頁面：報告第 1–8 頁（-r 80），我讀了第 1、2、5、6、7 頁的圖；第 3–5 頁與第 26–29 頁（附錄 J）讀了文字。海報整張看過（-r 40）。下列方框用 -r 110 裁切後逐一看過，沒有文字被切掉，也沒有內容超出框線：
  - 標題列；
  - 問題列；
  - Stage 1；
  - Stage 2 的上半（圖）與下半（文字與表）；
  - Stage 3 的 (i)、(ii)、(iii)；
  - 底部的 Status and limits、Also in this project、Recommendations。
- Stage 3 (iii) 的最後一行 “value of images.” 離框線很近，但在框內。

## 3. 數字

| 檢查 | 做法 | 結果 |
|---|---|---|
| 巨集都有定義 | 自己的程式收集三個巨集檔的 `\VthreeDef{id}{field}`，再掃描 `main.tex` 與 `poster.tex` 中所有 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt`、`\Vt` 的呼叫（不算註解行），確認每個需要的欄位都有定義 | 報告 1,044 個呼叫，其中 V4 有 111 個（56 個 id）；海報 63 個，其中 V4 有 24 個（21 個 id），另有 7 個 `\Vt` 呼叫。全部有定義，只有 `\Vt` 定義裡的 `#1` 不算呼叫 |
| `v4_numbers.tex` 對 `v4_table.csv` | 自己的程式比對 62 個 id 的 v／lo／hi 與 `value_pts`／`lo_pts`／`hi_pts`，np／ns／nt 與 n_pairs／n_scenes／n_tasks，也由未進位的值重新進位一次 | id 集合相同（62 個）；342 個定義都相同。6 個捨去比例的列用 `\%` 印出，我與 `value` × 100 逐一比對，也都相同 |
| 海報的巨集副本 | `cmp` | `v4_numbers.tex`、`v3_numbers.tex`、`v3_progress_numbers.tex` 三對都逐位元相同 |
| 專案的檢查程式 | `v4_report_numbers.py --check`、`v4_summary.py --check` | 都通過（table sha256 `f965121f…`） |
| v3 的巨集檔 | `git diff --stat 97d093f HEAD` | `docs/report/` 的兩份沒有改動。`docs/poster/v3_progress_numbers.tex` 是之後新增的副本，與報告那份逐位元相同 |
| 先前各階段的結果 | `git diff --stat 97d093f HEAD -- audit/results ':!audit/results/final_1223_v4' complementarity/results` | 空的 |
| E1 的結果檔，E1 查核（`0c23fe5`）之後 | `git diff --stat` | 只改了兩個檔：`e1/unit_tests.json`（`4fd66d5`，查核要求加入 3 個測試後重新產生；原本的 10 個測試內容相同，只有 `seconds` 這一欄改變）與 `e1/timing_gpu_check.json`（新增，計時重訓的核對）。`by_pair`、`oof_scores`、`table_e1`、`estimates`、`fits` 都沒有改變 |
| E2 的結果檔，E2 查核（`f6f4d84`）之後 | `git diff --stat` | 改動如下：`e2/manifest.json` 只在偏離清單加了幾項（查核的 minor 1）；`e2/perm/length_check.json` 是新增的事後描述；`figures/values.json` 與 `fig_v4_added` 是新增的圖；`v4_table.csv` 附加了 E2 的 10 列。我把這 10 列與查核過的 `e2/table_e2.csv` 逐欄比對，只有 `note` 欄不同，值、區間、points 與讀法都相同 |

## 4. 措辭

我依規則 4 與 STATE 的固定讀法，讀過建出的報告的摘要、引言、Stage 1–3、Limitations and conclusion 與附錄 J，以及海報的每一個方框。

- 兩項預先約定的 Early 比較都保留原本的讀法：ΔVision = −1.9 [−5.8, +1.9] 讀作 “the gain is limited (below δ)”，限這個 LSTM，嚴格讀法下暫不判定；ΔFusion = −0.6 [−2.6, +1.2] 讀作 “the gain is limited (below δ)”。報告第 4 節與海報 Stage 2 都是這樣寫。
- One-Update 比較在報告（第 4 節、附錄 G.4、附錄 J 的 Status）與海報都寫 not judged。analysis B 的機制在報告第 4 節、表 2 與海報都寫 not judged。
- E1：報告與海報都沒有給 I、G(Hybrid) 或 Δ7 讀法；Δ4 讀作 cannot be distinguished；J 只並列；寫了 “E1 neither supports nor rules out”，也寫了「控制未通過不是任何方向的證據」。
- E2：ReAP 寫 above 50；ReAP − M4 寫 cannot be distinguished；ReAP − M7 寫 above zero，並說明只比較整套方法，不能歸因於影像或任何單一因素；外洩檢查只作描述。
- 找不到 “vision is useless”、“equal” 或 “the same” 用在無法區分的量上。附錄 J 的 device effect 寫 “the three readings ... were unchanged”，指的是讀法，不是數值相同。
- 在報告與海報中，我沒有找到比內文或規則更強的句子。

## 5. `summary.md`

- 數字：我的程式（`sumcheck.py`）取出表格中每一列有 `V4-` id 的配對數與值 [區間]，與 `v4_table.csv` 比對。24 列共 96 個數字，0 個不同。每一列的讀法也與表的 `reading` 欄一致（「暫不判定」對應 not judged；J 寫「只並列；區間包含 0」，沒有讀法）。
- 兩個進位的註記也與表相同：`V4-E1-PERM-HYB-M7` 的 hi95 = 0.49980，`V4-E1-PERM-D7` 的 hi95 = −0.00019。
- 四份清單：我與組內 V4 規劃（附錄的最低執行規格 1–5、第 1–4 節）、`PLAN_1223_V4.md`、`exp1_ranking.md` 與 `exp2.md` 對照。
  - 已完成：交付的各項（設定與版本、逐次訓練紀錄、逐對結果、G 與 I 的區間、控制檢查、外部方法的來源與限制、主圖、繁中摘要）都列出，也都有檔案。
  - 偏離：頂層 `manifest.json` 改成 `e1/` 與 `e2/` 各一份，已註明。
  - 暫不判定：I、G(Hybrid)、Δ7、One-Update 與 B 的機制。
  - 只作描述：J、Bernoulli、M6／Δ6、外洩檢查與事後的長度描述、device effect、每個 seed 的值。
  - 未完成：備案、Foresight、外洩檢查的原因、第二次置換，以及組員（C）的三項人工核對，都寫明「未做，不由 agent 代做」，並附上指令位置與預期輸出。
  - 沒有把未做的事寫成已完成。
- `v4_final.md` 在摘要中標為尚待寫入；這份筆記寫入之後，那一列就過時了（見第 8 節）。

## 6. 索引與進度

- 連結：`02c34ad..HEAD` 改過的 11 份 Markdown 中有 339 個相對連結，338 個存在。壞掉的一個見 minor 2。
- 頂層 `README.md`：E2 的句子有固定讀法、樣本數依據與「只比較整套方法」，limitations 的條目也正確。E1 的句子有一處用詞問題，見 major 1。
- `STATUS.md`：Z2、Z3、Z4 三列與 00:46 那一條紀錄，我逐項對照實際狀態：查核通過、62 個 id、96 個數字、29 頁、正文到第 7 頁、沒有 overfull box、封存的檔名，以及留給組員的事。都是真的。
- `PLAN_1223_V4.md`：`git diff 02c34ad HEAD` 只有 2 行新增、0 行刪除。兩行都標了 2026-12-20 00:47，與 commit `f65951f` 的時間（00:47:17）相符。第一行如實寫出長度描述是在 E2 結果之後才提出的（`f354f82` 00:09:16、`9ab2820` 00:10:58）。
- `docs/archive/README.md`：寫 V3 報告 22 頁，我用 `pdfinfo` 確認是 22 頁；海報標題也與 PDF 相符。

## 7. 完整性

| 檢查 | 結果 |
|---|---|
| `grep -c -f complementarity/local/leak_patterns.txt`，對象是 `97d093f..HEAD` 新增或改動的 110 個檔案（.gz 先解壓；PDF 用 strings、`pdftotext` 與 `pdfinfo`；PNG 用 strings） | 0 個檔案命中 |
| 同一組 pattern，對象是 `97d093f..HEAD` 共 52 個 commit 的訊息（`git log --format=%B`） | 0 |
| 組內規劃與其他上傳檔 | 不在 repo 中（`git ls-files` 與內容搜尋都沒有） |
| `97d093f` 之後新增、大於 3 MB 的檔案；模型檔（.pt、.ckpt、.npz 等） | 沒有 |
| 封存檔 | `git show 97d093f:docs/report.pdf` 與 `docs/archive/report_v3_97d093f.pdf` 逐位元相同；`git show 9c1b141:docs/poster.pdf` 與 `poster_v3_9c1b141.pdf` 也逐位元相同。這兩個 commit 確實是換版前最後一次改動這兩份 PDF 的 commit |

## 8. 發現

### Major

1. **頂層 `README.md` 第 107–108 行對暫不判定的 I 用了效果動詞。**
   - 原句：“(E1) Adding a same-scene ranking term to the BCE loss changes the image gain M7 − M4 by I = +1.0 [−2.8, +5.2]; I is not judged ...”。
   - 規則 4 規定暫不判定的量不給讀法，“changes ... by” 卻說加入 Ranking 項改變了影像增益。
   - 同一句話在 `de4ddfe` 的報告摘要中出現過，`e7a1dcb` 的查核修正已經把它改掉（“report abstract states I without an effect verb”）。換版時這句被寫進公開的 README。
   - 修正：照報告摘要的寫法改為 “With a same-scene ranking term added to the BCE loss (E1), the change of the image gain M7 − M4 is I = +1.0 [−2.8, +5.2]<!-- V4-E1-I -->; it is not judged because a label-permutation control failed, so E1 neither supports nor rules out ...”。
   - **處理結果（第 2 輪確認）：已修正**（`4613e5d`）。

### Minor

1. **三段的比例要看怎麼量。** 計畫要「約 20 / 45 / 35%」。
   - 執行者的量法（`\section` 之間的原始檔，以空白分隔，含註解）得到 18 / 43 / 39%。
   - 我的量法把巨集與指令去掉，不算註解。含圖表的圖說時是 519 / 1,133 / 1,059 字（19.1 / 41.8 / 39.1%）；去掉 figure 與 table 環境、只算內文時是 405 / 805 / 875 字（19.4 / 38.6 / 42.0%）。
   - 只算內文時，Stage 3 比 Stage 2 長。`summary.md` 第 6 節把這一項寫成「完成」，`STATUS.md` 寫「約 18 / 43 / 39%」，兩處都沒有說明這個比例取決於量法。
   - 修正：由組員決定是否接受；至少在 `summary.md` 該列註明量法，以及只算內文時 Stage 3 大於 Stage 2。不需要改報告的數字或讀法。
   - **處理結果：已註明**（`summary.md` 第 6 節與文末「查核後的修正」、`STATUS.md` 00:56 的紀錄與 Z4 列）。報告本身沒有改，是否接受由組員決定。
2. **`docs/experiments/11_final_v4/external_method.md` 第 52 行有一個壞掉的相對連結。**
   - 引用官方 README 的文字時保留了 MIT License 的 Markdown 連結，目標是相對路徑 `LICENSE`，這個 repo 沒有這個檔。這行從 `7519c99` 起就存在。
   - 修正：改成程式碼格式，或改指向官方 repository 的 LICENSE。
   - **處理結果：已修正**，改指向官方 repository 在固定 commit `8cabd01…` 的 LICENSE。

### Nit

1. 海報 “Status and limits” 寫 V4 的實驗 “fixed before their numbers (plan of 19 Dec 2026)”，報告寫的是 “before any of their test numbers, in the V4 plan and its dated additions”。日期紀錄也都在 12/19，所以海報的寫法不算錯；如果要與報告一致，可以改成 “before any of their test numbers (plan of 19 Dec 2026 and its dated additions)”。**處理結果：已修正**，海報重建，只有這個方框改變（第 10 節）。
2. `v4_report_numbers.py --check` 報告 “120 V4- macro calls on 62 ids”，但不算註解行時，`main.tex` 實際印出的是 111 個呼叫、56 個 id。這個檢查把註解中的呼叫也算進去；所有呼叫都有定義，不影響結果。如果想避免誤解，可以讓程式略過註解行，或在說明中寫明。**處理結果：撤回，這一項是我錯了。** 我的 `macros.py` 在每行第一個 `%` 截斷，連跳脫的 `\%`（圖說中的 “95\,\%”）也截掉，所以少算了兩個圖說（第 1463、1507 行）裡的 9 個呼叫、6 個 id。改成只在沒有跳脫的 `%` 截斷之後，結果是 120 個呼叫、62 個 id，與 `--check` 相同。第 3 節表中的 “111 個（56 個 id）” 也因此是錯的，正確是 120 個（62 個 id），報告的呼叫總數是 1,076 個而不是 1,044 個；全部有定義的結論不變。

### 其他觀察（不是發現）

- `summary.md`、`docs/experiments/README.md`、`11_final_v4/README.md` 與 `STATUS.md` 都把 `v4_final.md` 寫成「尚待寫入」，而且（依這份筆記）報告與海報的總檢查不是「通過」。修正 major 1 之後，這幾處應改成指向這份筆記並寫明結果。
- 報告、海報與 README 的程式碼連結含有 GitHub 帳號名稱。這是 repository 本身的網址，V3 也一樣，leak pattern 沒有命中；我沒有把它列為發現。

## 9. 沒有查的事

- 組員（C）的三項人工核對：V3 的 NEAR 重建、(d) 每一列的上界，以及 V4 從逐對檔重算一格與 I。依計畫由組員做，我沒有代做。
- 我沒有重算 E1、E2 的任何估計值或區間，只依賴已通過查核的結果檔與表。也沒有登入 server，沒有看模型檔。
- 報告第 9–25 頁（附錄 A–I）只確認建置、頁數與文字和 repo 中的 PDF 相同，沒有逐句重讀；它們從 V3 沿用，數字由巨集印出。
- 我沒有檢查 PDF 壓縮串流內的二進位內容，只檢查了 strings、`pdftotext` 與 `pdfinfo` 的輸出。
- 排練與交件不在範圍內。

## 10. 第 2 輪（2026-12-20 00:58 台北時間，查核對象 commit `4613e5d`）

結論：通過。沒有 blocker 或 major。我只改了這份筆記，沒有修改任何受查的檔案，也沒有用 server 或 GPU。重建的檔案與裁切圖放在本機暫存資料夾的 `r2/`，比對程式在 `tools/`（新增 `macros2.py`，只在沒有跳脫的 `%` 截斷註解）。

### 10.1 第 1 輪發現的處理

| 第 1 輪發現 | 確認方式 | 結果 |
|---|---|---|
| major 1：頂層 `README.md` 對 I 用了效果動詞 | 讀 `git diff 835aea6 4613e5d -- README.md` 與第 104–112 行；用程式把 README 中帶 `<!-- V4-… -->` 的 4 個數字與 `v4_table.csv` 比對 | 已修正。現在寫 “the change of the image gain M7 − M4 is I = +1.0 [−2.8, +5.2]; it is not judged ...”，與報告摘要相同。4 個數字都與表相同；ReAP − M4 寫 cannot be distinguished，ReAP − M7 寫 above zero，並寫只比較整套方法 |
| minor 1：三段比例取決於量法 | 讀 `summary.md` 與 `STATUS.md` 的差異 | 已註明三種量法，以及只算正文時 Stage 3 比 Stage 2 長；寫明由組員決定。報告沒有改 |
| minor 2：`external_method.md` 的壞連結 | 讀差異；重跑 `links.py` | 已修正（改指向官方 repository 固定 commit 的 LICENSE）。`external_method.md` 不再有壞連結 |
| nit 1：海報 Status and limits 的寫法 | 讀差異；重建海報並與第 1 輪的 PDF 逐像素比對 | 已修正。40 dpi 下只有 Status and limits 方框內的像素改變（x 50–426、y 1715–1825，共 1325 × 1873）；`pdftotext` 也只有這個方框不同。方框多一行，仍在框內 |
| nit 2：`--check` 把註解中的呼叫算進去 | 用修正後的 `macros2.py` 重算 | 撤回，是我的程式錯誤（見第 8 節 nit 2）。`main.tex` 有 120 個 V4 呼叫、62 個 id，與 `--check` 相同 |

### 10.2 重做的檢查

| 檢查 | 做法 | 結果 |
|---|---|---|
| 1. 換版 | `main.tex`、`poster.tex` 與 `e7a1dcb` 的草稿做 `diff`；`git diff --stat 835aea6 HEAD -- docs/report docs/poster` | `main.tex` 自第 1 輪以來沒有改動，與草稿的差異和第 1 輪相同（18 行）。`poster.tex` 只多了第 230 行（nit 1），沒有數字、id、讀法或狀態改變。兩份草稿已不存在；還提到它們的只有歷史紀錄，沒有程式使用 |
| 2. PDF | `build_docs.sh` 重建到暫存資料夾，與 repo 的 PDF 比較 | 報告 29 頁、letter；海報 1 頁、A0（2383.94 × 3370.39 pt）。`pdftotext -layout` 的輸出兩份都與 repo 的 PDF 逐位元相同；`docs/poster_preview.png` 與重建的預覽圖逐位元相同。log 中 overfull、undefined、Missing character 都是 0；文字中 “??”、“pending”、“missing figure” 都是 0。正文到第 7 頁（第 7 頁有 Code、AI 聲明與 References 的開頭）。Metadata 沒有 Title 或 Author |
| 2. 看過的圖 | 報告第 7 頁（-r 80）；海報整張（-r 40）；-r 110 裁切 | 看過的裁切：Stage 1、Stage 3 的 (i)、(ii)、(iii)，以及底部的 Status and limits、Also in this project、Recommendations。沒有文字被切掉。其餘方框（標題列、問題列、Stage 2）的像素與第 1 輪看過的版本相同 |
| 3. 數字 | `macros2.py`；`v4_report_numbers.py --check`；`v4_summary.py --check`；`cmp`；`git diff --stat` | 報告 1,076 個呼叫（V4 有 120 個、62 個 id），海報 63 個（V4 有 24 個、21 個 id），全部有定義。`v4_numbers.tex` 的 342 個定義與 `v4_table.csv` 相同（6 個捨去比例用 `\%` 印出，第 1 輪已逐一比對）。三對巨集副本逐位元相同。v3 的兩個巨集檔、先前各階段的結果檔與 `complementarity/results/` 自 `97d093f` 起沒有改變。自第 1 輪以來，`audit/results/` 中只有 `summary.md` 改變；`summary.md` 的 96 個數字仍與表相同 |
| 4. 措辭 | 報告的文字與第 1 輪逐位元相同；讀了海報改動的方框與 README 改動的段落 | 沒有比內文或規則更強的句子。兩項 Early 預先約定比較、One-Update 與 B 的機制的寫法與第 1 輪相同 |
| 7. 完整性 | `grep -c -f complementarity/local/leak_patterns.txt` | `97d093f..HEAD` 新增或改動的 111 個檔案（.gz 先解壓；PDF 用 strings、`pdftotext`、`pdfinfo`；PNG 用 strings）：0 個檔案命中。54 個 commit 的訊息：0。組內規劃與上傳檔不在 repo 中。沒有新增大於 3 MB 的檔或模型檔。兩份封存 PDF 仍與 `97d093f`、`9c1b141` 的 PDF 逐位元相同 |
| 6. 連結（順便） | `links.py`，`02c34ad..HEAD` 改過的 Markdown | 受查的檔案沒有壞連結。命中的 2 個都在這份筆記第 1 輪的 minor 2：我把有問題的連結原文放在程式碼格式中，`links.py` 不跳過程式碼格式。這次已改寫成不含連結的文字。`PLAN_1223_V4.md` 自 `02c34ad` 起沒有刪除或改動的行 |

### 10.3 發現

Minor

1. **索引中 `v4_final.md` 的狀態是第 1 輪的結果。**
   - `docs/experiments/README.md` 的查核表與 `docs/experiments/11_final_v4/README.md` 都寫「不通過（1 個 major、2 個 minor、2 個 nit）」；`summary.md` 第 3 節與 `STATUS.md` 的 Z4 列也只寫第 1 輪的發現。
   - 第 2 輪通過之後，這幾處就過時了。讀者會以為總檢查還沒有通過。
   - 修正：在這四處加上「第 2 輪通過（`4613e5d`）」，並在 `STATUS.md` 加一條有日期的紀錄。不需要改任何數字或讀法。

其他觀察（不是發現）

- 三段的比例只算正文時 Stage 3 比 Stage 2 長，仍待組員決定，已寫在 `summary.md` 與 `STATUS.md`。
- `4613e5d` 的 commit 訊息結尾有工具規定的署名行，含一個 noreply 位址。這不是組員的私人資訊，leak pattern 也沒有命中，所以我沒有列為發現。

### 10.4 沒有查的事

- 與第 9 節相同：組員（C）的三項人工核對由組員做，我沒有代做；沒有重算 E1、E2 的估計值；附錄 A–I 沒有逐句重讀。
- 報告的文字與第 1 輪逐位元相同，所以這一輪我只看了報告第 7 頁的圖，沒有重看其他頁。
- 我沒有連到 GitHub 確認 `external_method.md` 新的外部連結可以打開。
