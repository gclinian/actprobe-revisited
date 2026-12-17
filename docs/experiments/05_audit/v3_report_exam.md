# v3 報告（Y6）獨立稽核：措辭、結構與版面（report_exam）

## 2026-12-17 19:40（台北時間）

對象：HEAD 49845b0 的 `docs/report/main.tex`、`docs/report/main.bib`、`docs/report.pdf`、`docs/experiments/10_final_v3/report_map.md`。我是獨立的稽核者，沒有修改上述任何檔案。

### 做了什麼

1. **建置**：用 tectonic 只編譯 main.tex，輸出到暫存目錄。結果 19 頁，pdftotext 的全文和 `docs/report.pdf` 完全相同。最後一輪的 log 沒有 undefined reference 或 citation，也沒有 Overfull。第一輪在 BibTeX 之前有一個 7.2 pt 的 Overfull，出現在表 2 的圖說；BibTeX 跑完後就消失。BibTeX 只有既有的 `dinov3` 缺 year 這一個警告。
2. **硬性限制**：「Statement on AI assistance」在第 8 頁左欄結束，「References」也從第 8 頁左欄開始，符合要求。
3. **頁面**：19 頁都用 70 dpi 轉出來看過，第 1–8 頁另外用 120 dpi 看。三個 v3 圖在列印尺寸下可以讀；表都在欄內；沒有文字重疊。三位作者的中文姓名在第 1 頁，沒有羅馬拼音。
4. **規則 5 的措辭**：逐句讀了摘要、§1–§6、所有圖說、附錄 A、B、I。每一個讀法用字都對照 `v3_numbers.tex` 的區間檢查過，例如 K(c13) = −1.5 [−2.5, −0.6] 寫「為負、接近 0」是對的。對照的依據是規格第 5–7 節的解讀表和 `summary.md`。
5. **相關文獻**：引用的 key 只有既有的，加上 `related_work.md` 標為已驗證的 7 個；逐句對照「可寫」那句話。CalVLA 寫成訓練目標裡的配對，沒有寫成評估，正確。時間線 14 列與 related_work.md 第 4 節一致。
6. **結構與內容遺失**：寫了程式比對 7d653bc 舊版的每個句子和每個數字 token。舊版數字只少了圖寬（0.80、0.86、0.90）和舊摘要的 15,500。沒有在新版逐字找到的句子，絕大多數是因為數字改成了巨集。
7. **頁數**：從 PDF 的欄位位置量出各部分篇幅。
8. **洩漏**：用 `complementarity/local/leak_patterns.txt` 檢查 main.tex、main.bib、report_map.md、PDF 字串與 PDF 文字，命中數都是 0。PDF metadata 只有 Creator 與 Producer。

### 頁數（實測，單位：頁）

各部分的起點：§1 在 p1，§2 在 p2 左欄下方，§3 在 p3 右欄頂，§4 在 **p4 左欄中段**，§5 在 p5 左欄下方，§6 在 p7 右欄。AI 聲明在 p8 左欄結束，References 在 p8，附錄 A 從 p9 開始。

| 部分 | 實測 | 預算 |
|---|---|---|
| 摘要＋§1 | 約 1.35 | 1 |
| §2 | 約 1.15 | 1.5 |
| §3 | 約 0.9 | 1 |
| §4 | 約 1.1 | 1.25 |
| §5 | 約 2.2 | 2.5 |
| §6 | 約 0.6 | 0.75 |

附錄約 10.5 頁，目標是 9 頁以內。摘要從原始碼算約 280 字，目標約 230 字。

### 發現

**重大（major）**

1. **ΔFusion 的正式讀法被改寫成「有增益」。** 摘要第 61 行寫 "yet fusing them gave a limited gain (pre-registered; −0.6)"，表 1 第 89 行寫 "fusing them gave a limited gain"。但 ΔFusion = −0.6 [−2.6, +1.2]，正式讀法是 "the gain is limited (below δ)"。改為："the gain from fusing them is limited (below δ = 3 points; pre-registered ΔFusion −0.6)"。
2. **B 的 D 值前面沒有先說「機制暫不判定」。**
   - 附錄 A 第 391 行先列出 D 的下界 +12.3 與低錯配一半的下界 −3.5，到段落最後才說第 4 列適用。
   - 附錄 I.B（第 991–1047 行）列出許多 D 值：mismatch 段、表 tab:b-sens、表 tab:b-task。整個小節和這兩張表的圖說都沒有「c = 25 的機制依事先規則暫不判定」這句話。
   - 修改：附錄 I.B 開頭、兩張表的圖說開頭、附錄 A 那段的開頭，都先寫 "By the rule fixed in advance the mechanism is not judged at c = 25 (row 4 applies at both cutoffs)"。
3. **結論 RQ2 把第 2 列的讀法套到兩個時點。** 第 341 行寫 "...so the score of the run itself has value. The monitor with images does not lose more, and this value cannot be attributed to the images."，沒有限定時點。依規則，第 2 列只適用 c = 25；c = 13 的 K 為負，沒有對應的列，第 1 列只適用 M6。改為：
   > "R is positive for M4, M6 and M7 at both cutoffs. At mid-episode the formal reading is that the score of the run itself has value but cannot be attributed to the extra images; in the first quarter only M6 keeps most of its cross-scene ordering, and the negative K there is only described."
4. **AI 聲明說得比事實多。** 第 349 行寫 "Every result was recomputed by an independent agent, and the numbers in this report are printed from the verified result tables."。實際上：
   - 舊版聲明只說第 7 節與附錄 A 的結果經獨立重算；稽核、LEVELS、WAM 的數字只是 "audited against the result files"。
   - 附錄 C、D、E、H 有許多字面數字，不是從結果表印出來的。
   - 改為："Every result of the complementarity study, its follow-up and the v3 analyses was recomputed by an independent agent and is printed from the verified result tables; the numbers of the earlier audit, LEVELS and the world-action-model study are copied from the previous report, where they were checked against the result files."

**次要（minor）**

5. **摘要的地位句把預先約定的分析歸為探索性。** 第 63 行 "the rest is exploratory"。但摘要引用的 Random Visual Swap（−11.8）是預先約定的次要分析（pre-registered secondary），不是探索性分析。
6. **摘要有未定義的符號，而且太長。** D、K、"low-mismatch half" 在摘要中沒有定義；字數約 280。建議寫成 "D (frames from a run with the same minus the opposite outcome)"，並把 K 的括號縮短。
7. **引言第 74 行兩處用字。**
   - "is not above the monitor M4"：區間是 [−7.7, +1.3]，應寫 "is not established above"。
   - "lowers it by −11.8"：雙重負號，改為 "changes its AUROC by −11.8"。
8. **§3 第 191 行的 "Two sensitivities keep the direction"。** 其中任務等權的值是 −6.7 [−13.9, +1.2]，區間包含 0。應補上 "(point estimate; its interval contains zero)"。
9. **§5.1 第 246 行的 "tell the same story at both cutoffs" 太含糊。** 改為 "establish no gain from images within a scene at either cutoff"。
10. **結論 RQ1 第 340 行過度概括。** "Pooled comparisons of failure detectors are mostly cross-task" 應改為 "In the settings examined here, pooled comparisons are mostly cross-task"。
11. **表 3 的位置。** 表 3（tab:b）在 PDF 中排在「Formal reading first」段之前，讀者會先看到 D 值，表說又在表的下方；"M6 ... gives D exactly 0.0" 也出現在那段之前。建議把表說移到表的上方，或在表頭加一列 "mechanism not judged at c = 25"。
12. **圖說與表說不完整。**
    - 圖 2、圖 3 沒有寫 environment steps（130、250），也沒有列 M4、M6、M7 的輸入。
    - 圖 1 沒有寫兩個方法讀什麼輸入、29–104 次呼叫的時間窗、每個 split 有 7 個 Seen 和 3 個 Unseen 任務。
    - 表 3 沒有寫 policy，也沒有寫重抽方式。
13. **符號衝突。** 式 (2) 用 K_i 表示一組執行，又用 K = R(M7) − R(M4) 表示主要對比。建議把集合改成 𝒦_i、ℒ_j。
14. **頁數偏離預算。** 摘要＋§1 約 1.35 頁，超出預算約 0.35；§2 約 1.15 頁，少約 0.35；兩者都在容許的 1/3 頁邊緣。附錄約 10.5 頁，超過 9 頁的目標。map 寫 §4 從 p3 開始，實際在 p4 左欄。
15. **map 有遺漏。** map 說「其餘句子都逐字保留」，但有幾處刪改沒有列出：
    - 舊第 7 節的整段 "Follow-up: vision beyond actions (exploratory)"（5 句），以及 Reading 段最後一句 "The follow-up does not change this reading: ..."，都從附錄 F 刪除了。內容在附錄 G 和 §5 仍然存在，但 map 沒有列。
    - 舊建議 (2) 的限定詞 "on rollouts that are still running, with task-level intervals" 被刪除，map 沒有說明。
    - 舊引言的幾句，例如 "VLA policies fail in ways that are hard to foresee..." 和 "A pooled ROC-AUC compares every failed rollout ..."，map 沒有列。

### 沒有問題的部分

- S 的允許句和「不寫推翻」都有；恆等式寫成會計恆等式；兩種區間都列，任務層級區間標成 not pre-specified；STAC-Single 的差距用 running mean 解釋，running mean 版的分解寫成不支持任何結論。
- A 的讀法：c = 13 只有 M6 適用第 1 列，c = 25 適用第 2 列，負的 K 只描述；正文沒有寫「看見失誤」，K 不是視覺增益，時點差標成 not pre-specified。
- B 在摘要、§5.3、圖 3、表 4 都先寫暫不判定再給 D；有人為對照的警告；沒有因果或感知動詞；Original − Matched 寫成無法區分而不是相同；選 c = 25 是在看過舊結果之後；A 與 B 不相加減；沒有寫失誤發生的時間，也沒有從兩個時點推論變化。
- π0.5 的「replicates」限定在低檢定力下的意思；ΔUpdate 寫暫不判定；ΔVision 只對預先約定的 LSTM，並提到較嚴格讀法下暫不判定。
- 狀態表（表 2）正確，單位句存在。
- 相關文獻沒有比「可寫」那句更強的說法，沒有 first、novel 或爭先的說法。GitHub 網址與 RTX 3090 都沿用舊版，不在洩漏樣式內。

### 判定

不通過：有 4 個重大問題，沒有 blocker。重大問題 1 與 3 是改寫了正式讀法，2 是 D 值前缺少「暫不判定」這句話，4 是 AI 聲明說得比事實多。

## 2026-12-17 19:50（台北時間）：複查 c83809a

對象：c83809a 的 `docs/report/main.tex`、`main.bib`、`docs/report.pdf`、`docs/experiments/10_final_v3/report_map.md`。之後的 HEAD 1b7aae2 只加了數字稽核的筆記，這四個檔案沒有改。我是獨立的稽核者，沒有修改上述檔案。

### 做了什麼

1. **建置**：用 tectonic 只編譯 main.tex，輸出到暫存目錄。結果 19 頁；pdftotext 的全文和 `docs/report.pdf` 逐字相同，只有 CreationDate 不同。log 沒有 undefined reference 或 citation，也沒有 Overfull。BibTeX 只有既有的 `dinov3` 缺 year 這一個警告。
2. **硬性限制**：用 pdftotext -bbox 量位置。「Statement on AI assistance」在 p8 左欄結束（y = 713 pt）；「References」在 p8 右欄頂端（y = 72）開始。符合要求。
3. **上一輪的 4 個重大與 11 個次要問題**：逐項核對，都已修正。
   - 摘要與表 1 的 ΔFusion 改成「the gain is limited (below δ)」。
   - 附錄 A、附錄 I.3 與表 19、表 20 的圖說，都先寫「mechanism not judged」，再出現 D。
   - 結論 RQ2 已按時點分開寫。
   - AI 聲明已限定範圍：只有互補研究、後續研究與 v3 寫成經獨立重算；稽核、LEVELS、WAM 寫成沿用舊版。
4. **規則 5 的措辭**：逐句讀了摘要、§1–§6、所有圖說與表說，以及附錄 A、B、I。從 main_table.csv 讀出主文 61 個 id 的區間，與讀法用字一一對照，沒有發現不符。
   - S：只用允許的那句話；恆等式寫成會計恆等式；兩種區間都列。
   - A：c = 13 只有 M6 適用第 1 列；c = 25 適用第 2 列；c = 13 的負 K 只作描述。
   - B：D 的值出現在摘要、表 3、表 4、§5.3、附錄 A 與附錄 I.3。每一處都先寫「暫不判定」再給值。
   - 沒有感知動詞或因果動詞，沒有把無法區分寫成相等，沒有寫失誤發生的時間，也沒有把 A 與 B 相加減。
   - 表 18 的圖說寫「每個母體中三個 R 的下界都 > 0」。我用程式核對了 main_table.csv 的 18 列（A-c13/25-R-M4/6/7 × 7 個母體），全部成立。
5. **地位**：表 2 與 main_table.csv 的 status 欄一致。
   - N-G-swap-13 與 N-G-swap-25 是 pre-registered secondary。
   - P-PI05-* 與 B-c25-D-NPAIRS-* 是 not pre-specified，文中也這樣標示。
6. **相關文獻**：引用的 key 只有既有的與 related_work.md 中標為已驗證的 7 個。每句都沒有比「可寫」那句更強。CalVLA 寫成訓練目標中的配對。時間線 14 列與 related_work.md 第 4 節一致。
7. **結構**：
   - 舊版的 16 個表與圖標籤都還在，舊版的 includegraphics 一個也沒有少。
   - 用程式逐句比對 7d653bc 舊版，有 73 句沒有在新版逐字出現。這些句子分成兩類：一類是表格與數字改成巨集後造成的比對誤差；另一類是摘要、引言、結論與建議的改寫，map 第 2 部分都已列出。
   - 恢復到附錄 F 的兩段已核對。
8. **頁面**：19 頁都用 70 dpi 轉出來看過；第 1–8 頁另外用 120 dpi 看，第 4、7、18 頁也放大看過。三位作者的中文姓名在第 1 頁。三張 v3 圖在列印尺寸下可以讀，圖與表都靠近正文。
9. **洩漏**：用 leak_patterns.txt 掃 main.tex、main.bib、report_map.md、PDF 文字與 PDF 字串，命中數都是 0。PDF metadata 只有 Creator、Producer 與 CreationDate。

### 頁數（從 bbox 量，單位：頁）

各節起點：§1 在 p1；§2 在 p2 左欄（y 486）；§3 在 p3 右欄頂；§4 在 p4 左欄（y 456）；§5 在 p5 左欄（y 637）；§6 在 p7 右欄（y 595）。

| 部分 | 實測 | 預算 |
|---|---|---|
| 標題＋摘要＋§1 | 1.32 | 1 |
| §2 | 1.18 | 1.5 |
| §3 | 0.80 | 1 |
| §4 | 1.14 | 1.25 |
| §5 | 2.46 | 2.5 |
| §6（到 AI 聲明結束） | 0.59 | 0.75 |

- 每一部分都在預算的 ±1/3 頁之內，但摘要＋§1 與 §2 都在邊緣。
- 附錄從 p9 右欄到 p19，約 10.5 頁，目標是 9 頁以內。
- 摘要在 PDF 中約 254 字，目標約 230 字。

### 發現

沒有 blocker，也沒有重大問題。以下都是次要問題。

1. **App. F 的 Reading 段少了空格**（main.tex 第 749 行）。原文是 "at mid-episode both questions stay open.The vision test has a narrow scope"。舊版第 389 行這裡有空格，map 卻說這段逐字保留。改為 "stay open. The vision test"。
2. **式 (2) 超出右欄約 6.3 pt**（第 216–220 行）：Peer 那一行的右端在 561.5 pt，欄的右界是 555.2 pt。log 沒有報 Overfull，因為 aligned 內的溢出不會警告。式號 (2) 也因此被擠到下一行。改為讓 Peer 單獨佔一行，例如：
   ```
   \mathrm{Own} &= h(s_i,s_j),\\
   \mathrm{Peer} &= ...,\\
   R &= ..., \quad K = ...
   ```
3. **摘要的 ΔFusion 沒有寫時點**（第 61 行）。原文是 "yet the fusion gain is limited (below 3 points; pre-registered, −0.6)"，正式讀法只適用於前四分之一。改為 "yet in the first quarter the fusion gain is limited (below 3 points; pre-registered, −0.6)"。
4. **摘要的 pooled D 沒有附人為對照的警告**（第 62 行）。原文是 "pooled, D is +22.6"。改為 "pooled, D is +22.6 (an artificial contrast built with the true outcomes, not a deployable score)"；或在 D 的定義處寫 "D, built with the true outcomes, ..."。
5. **摘要的 ActProbe 數字少了限定詞**（第 60 行）。原文是 "ActProbe leads a training-free score by +9.2 on pooled pairs, mostly cross-task, but by −0.0 on same-task pairs"。舊版寫的是九格的平均（mean），並限定在仍在執行的 rollout。改為 "ActProbe leads a training-free score by +9.2 on average over nine pooled cells, mostly cross-task pairs, but by −0.0 on average among same-task rollouts still running"。
6. **表 1 第 3 列**（第 93 行）。
   - "a frame swap lowers M7" 沒有寫時點；c = 13 時無法區分。改為 "a frame swap lowers M7 at mid-episode"。
   - 同一張表的第 2 列在第 1 頁就用了 δ，但 δ 要到 §2 才定義。改為 "(below δ = 3 points)"。
7. **表 5、表 6 的第 4 列寫 "do not call non-significant equivalent"**（第 385、405 行）。這裡沒有做顯著性檢定，"non-significant" 屬於規則 6 不建議的用字。改為 "do not call an indistinguishable difference equivalent"。
8. **App. G 的 "No D, restricted or not, is clearly positive"**（第 796 行，沿用舊版）。"clearly" 是規則 6 列出的詞。若允許改動附錄文字，改為 "No D, restricted or not, is positive (lower bound above 0)"；否則維持原文並在 map 註明。
9. **表的字很小**。
   - 表 3 經 resizebox 縮小，正文約 6.4 pt，區間約 5 pt。
   - 附錄表 16、17 正文約 5.8 pt，區間更小。
   - 可以去掉 resizebox，改用 `\setlength{\tabcolsep}{1.5pt}`；或把區間另起一行。
10. **§4 只在 c = 13 把 K 和 Own、Peer 並排列出**（第 226 行）。規格要求每次報 K 都並排列出 Own(M7) − Own(M4)、within-scene M7 − M4 與各自的 Peer。c = 25 的 `A-c25-OWN7m4` 與 `A-c25-PEER7m4` 在主文沒有出現。改為在同一句加上 "and \Vci{A-c25-OWN7m4} / \Vci{A-c25-PEER7m4} at c = 25"。
11. **map 第 5 部分的頁數與實測不符**：§5 寫 2.2（實測 2.46），§3 寫 0.9（0.80），§6 寫 0.7（0.59），摘要＋§1 寫 1.25（1.32）。請更新。
12. **摘要約 254 字**，目標約 230 字。附錄約 10.5 頁，目標 9 頁以內。都是目標，不是硬性限制。
13. **沿用舊版、已在舊版稽核中接受的兩項**：Code 網址含 GitHub 帳號名稱，正文寫了 RTX 3090 型號。leak_patterns 沒有命中這兩項，但請團隊確認符合公開 repo 的規則。

### 判定

通過：沒有 blocker，也沒有重大問題，有 13 個次要問題。
