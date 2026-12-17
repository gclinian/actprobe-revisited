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
