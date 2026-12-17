# 稽核：v3 海報（v3_poster，`docs/poster/poster.tex`）

## 2026-12-17 19:20–19:32（台北時間，`TZ=Asia/Taipei date`）

受稽核的 commit：`8bf07b9`（`docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png`、`docs/experiments/10_final_v3/poster_map.md`）。比對報告時用的是工作目錄中尚未 commit、仍在改寫的 `docs/report/main.tex`（19:30 版）。

結論：**不通過**（1 個 major 數字問題、1 個 major 一致性問題；沒有 blocker；另有 8 個 minor）。

### 1. 建置與輸出

- 我自己用 tectonic（`build_docs.sh` 的 cache 與指令）把海報編到新的暫存目錄：成功，一頁 A0（2383.94 × 3370.39 pt）。唯一的警告是 `\end{tcbposter}` 處 15 pt 的 overfull hbox，頁面上看不到。
- `pdftotext` 比對：我的建置與 `docs/poster.pdf` 的文字逐字相同。
- 用 `pdftoppm -r 36 -png -singlefile` 重新產生預覽：與 `docs/poster_preview.png` 逐位元相同（1192 × 1686）。
- PDF metadata 只有 Creator = tectonic、Producer = xdvipdfmx。PDF、tex 與對照表中都沒有主機名、絕對路徑、使用者名或 e-mail；只有 GitHub 帳號的 repo 連結，舊海報本來就有。

### 2. 數字

- 我自己寫了程式，從 `main_table.csv` 依 unit 欄重新格式化（點數 × 100、一位小數、half-even；差值帶正負號；比例用百分比；標準化距離三位小數；計數加千分位）。海報共用 51 個 id、62 種 macro 呼叫（`\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vt`），全部與 `v3_numbers.tex` 一致，也都出現在 `pdftotext` 的輸出中。不符 0。
- 每個 macro 所指的量（quantity 欄）與文字說的相同：例如 `\Vnp` 印的是 S 各 split 的 Pooled／同任務配對數（4,644／270 …… 5,184／954）、B 的 510／73 與 327／56、π0.5 的 158／127。沒有用 `\Vci` 印區間退化或範圍型的列。
- 讀法用詞與區間相符：R 三個監控器兩個時點都「positive」（下界都 > 0）；K 在 c = 13「negative and near zero」（−2.5 到 −0.6）；c = 25「cannot be distinguished from zero」（−3.1 到 +0.0）；同任務 Δ 在 rollout 重抽下「negative」（上界 −3.0），任務層級區間「contains zero」（−24.8 到 +6.4）。
- 直接寫出的數字：2,750、500、902、5 或 6 都對得上 `foundation/acceptance.csv` 第 2–6 列；+9.2 → −0.0、70.9、46–59 %、38.6 %、0.9、65–98 %、69–83、≤ 3.6、4 of 5、8 steps、70.2、69.9、5 of 6 都能在 7d653bc 海報找到，意思相同。
- **Major**：RQ2 第一點的「60.7」是直接打的數字，但它就是第二階段正式表的 `G-stac-13`（0.6067 → 60.7，pre-registered secondary）。規則 4(a) 要求表中的數字都用 macro 印；報告第 211 行也是寫成 `\V{P2:G-stac-13}`。修正：`STAC-Single drops 70.9 → \V{P2:G-stac-13} (first quarter)`。

### 3. 措辭（規則 5）與地位

- RQ1：只用允許的句子；恆等式寫成會計恆等式；task 5 一點附「The data cannot say why」；兩種區間都有；不涉及 SAFE 的實機與警報時間結果；STAC-Single 的落差有解釋。都符合。
- RQ2：Own、Peer、R、K 的定義正確；第 1 列讀法只給 c = 13 的 M6；c = 25 用第 2 列讀法；寫了「K is not a visual gain or loss」；正的 R 不等於「看見失誤」。都符合。
- RQ3：「mechanism not judged」框與理由放在表和任何 D 值之前；圖說 (d) 也先寫這句；† 標出用真實結局建立、不能部署、沒有監控器達到這些 AUROC；Original − Matched 寫成無法區分；逐對正負號標了 not pre-specified；也寫明 c = 25 是看過 swap 結果之後才選的。
- A 與 B 不相加減；Status 區塊正確區分預先約定與探索性，並寫明 v3「not an independent validation」。

### 4. 與報告的一致性

- 標題相同。海報用到的 51 個 id 都出現在報告中。主要說法一致，包括 M7 不高於 M4、K 不是視覺增益、B 的機制暫不判定。
- **Major**：Recommendations 不一致。報告（第 344–345 行）只有三項，第 (3) 項是「compare with the same model that sees it only at the first step, and report the natural-input gain next to any swap sensitivity, together with a mismatch check」。海報仍是舊的四項，第 4 項是「shuffled-label control」。v3 的主要教訓（把自然輸入的增益放在 swap 敏感度旁邊，並做錯配檢查）沒有寫進去。建議改成三項：(1) 每個 pooled 數字旁邊附上 task-prior baseline 與 same-task metric；(2) 能產生 rollout 時，重複初始狀態並報告 within-scene 部分；(3) 加入一種模態時，和只在第一步看到它的同一個模型比較，並把自然輸入的增益與 swap 敏感度、錯配檢查一起報告。如果報告的定稿又改了，就照定稿修改。

### 5. 版面

- 我看了 50 dpi 全頁，以及標題與問題條、RQ1、RQ2、RQ3 左右兩欄、A+B 表和底部三格的 110 dpi 裁切。沒有溢出方框，沒有文字壓到圖，也沒有被截斷的文字；兩欄平衡；三位作者的中文名字都在。
- 小地方：「Different populations」一行很貼近方框下緣；Recommendations 框下方約有 15 % 是空白；RQ1、RQ2 圖中的文字在 A0 上大約 14–16 pt，近看可以讀。

### 6. Minor

1. poster.tex 第 119 行的「Monitors err on different runs」：單位其實是配對，而且舊版有「errors positively correlated」這個限定，這裡刪掉了。建議改成「STAC-Single and SAFE-LSTM disagree on 38.6 % of pairs (two SAFE-LSTM seeds: 29.4 %), yet …」。
2. 第 176 行 π0.5：少了「with overlapping intervals」和「only that no contradiction was seen」（報告第 306 行有）。
3. 第 108 行：running-mean 的 81.2（`S-STAC-RMEAN-UNS`）是 not pre-specified, descriptive，卻放在「exploratory」標籤之下，沒有標示。建議加上「(running mean, not pre-specified, descriptive)」。
4. 第 90 行：「−11.8」的說明「M7 given the frames of another run」沒有說這是 AUROC 的變化。建議改成「change in M7 when its frames come from another run of the same start」，並標上「pre-registered secondary」。
5. 第 89 行：問題條中 M7 − M4 的地位沒有寫。建議加上「(exploratory, phase-2 addendum)」。
6. 第 104 行：「92.7%」沒有細空格，其他地方都是「95 %」。這是 macro 輸出的格式，可以只在海報中加一個 `\,`；不能改 macro。
7. RQ2 圖說沒有寫出 i／j、Own 箭頭與 Peer = 12/16。這些圖中都有印，而 Own 框也有定義 i、j，所以可以接受。
8. Status 區塊沒有提到「not pre-specified, descriptive」這一類；出現的地方都在行內標了，只是缺一句總說明。

## 2026-12-17 19:37（台北時間，`TZ=Asia/Taipei date`）：複查修正後的版本

受稽核的 commit：`12472cc`（海報、PDF、預覽、對照表）；報告比對 HEAD 的 `docs/report/main.tex`（`49845b0`）。

結論：**通過**（沒有 blocker、沒有 major；3 個 minor）。

### 1. 建置與輸出

- 自己用 tectonic（`build_docs.sh` 的 cache 與指令）編到新的暫存目錄：成功，一頁 A0（2383.94 × 3370.39 pt），沒有缺字；唯一警告仍是 `\end{tcbposter}` 的 15 pt overfull hbox，頁面上看不到。
- 我的建置與 `docs/poster.pdf` 的 `pdftotext` 逐字相同；用 `pdftoppm -r 36 -png -singlefile` 從兩者重產生的預覽都與 `docs/poster_preview.png` 逐位元相同。
- PDF metadata：Creator = tectonic、Producer = xdvipdfmx；`strings` 找不到本機路徑、主機名、使用者名或 e-mail。tex 與對照表中只有 GitHub repo 連結（7d653bc 的海報與報告已有）。

### 2. 數字

- 自己寫的格式化程式（依 unit 欄：點數 × 100 一位小數、差值帶號、比例百分比、距離三位小數、計數千分位）重算海報上 53 個 id、64 次 macro 呼叫的每個欄位（`\V`、`\Vt`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`），全部在 `pdftotext` 中找到；`\Vci` 也以「值 [下, 上]」的樣式比對。不符 0。
- 新增的 `P2:G-stac-13` = 60.7（STAC-Single、within-scene、c = 13、pre-registered secondary）就是舊海報「70.9 → 60.7」的 60.7；報告第 211、600 行同樣寫法。
- 讀法用詞與區間相符（R 全正、K c = 13 negative / near zero、c = 25 無法區分、S 同任務 Δ rollout 區間 negative、任務層級區間含 0、B c = 13 兩個區間含 0、Original − Matched 無法區分）。
- 直接寫出的數字：2,750 / 500 / 902 / 5 or 6 對 `foundation/acceptance.csv` 第 2–6 列；+9.2 → −0.0、70.9、46–59 %、38.6 %、29.4 %、0.9、65–98 %、69–83、≤ 3.6、4 of 5、8 steps、70.2 vs 69.9、5 of 6 都在 7d653bc 海報找到（第 69–71、86、98–99、143、172–176、208、227、264 行），意思不變；「errors positively correlated」「all intervals overlap」也是原句。沒有推導出的數字。

### 3. 措辭與地位

- 上次的 2 個 major 與 8 個 minor 都已修正（Recommendations 與報告第 345 行三項一致；running-mean 標 not pre-specified；問題條兩個數字都標地位；π0.5 加 overlap 與 no contradiction；Status 加 not pre-specified 一句）。
- 規則 5：RQ1 只用允許的句子與會計恆等式說法；A 的定義、R 全正、第 1 列讀法只給 M6 c = 13、K 不是視覺增益；B 的「mechanism not judged」框在表與任何 D 值之前，圖說 (d) 也先寫；† 標真實結局、不能部署、無監控器達到、無因果；A 與 B 不相加減。沒有誇大用詞（grep novel / significant / clearly / recogni / equal 等均無）。
- 與報告一致：A+B 四列表、M7 − M4 not established、K 的限制（M7 較低的 Peer）、資料計數都與報告相同。

### 4. 版面

- 50 dpi 全頁與 RQ1 底部、RQ2 底部、RQ3 右欄底部、A+B、底部三格、問題條的 110 dpi 裁切：沒有溢出，沒有文字壓圖，三個中文名字都在，兩欄平衡。

### 5. Minor

1. RQ1 最後一句「In this project's reproduction, …」的字母下緣離方框下緣只有約 1 mm（110 dpi 裁切可見，仍在框內）。可把 RQ1 的 `\vspace{2mm}`（第 109 行）改為 1 mm。
2. 第 118 行「in one scene STAC-Single drops 70.9 → 60.7」可能被讀成某一個特定場景；舊海報是「Inside one scene」，報告是「inside one scene」（指同一場景內的配對）。建議改為「within a scene STAC-Single drops …」。
3. 第 129 行「only M6 at c = 13 retains most of this cross-scene ordering」少了規格中「when the run's score is replaced」；建議補上。另外 RQ1、RQ2 圖中文字在 A0 上約 14–16 pt（上次已記）。
