# 查核：V4 診斷回合的最終查核（v4dfinal）

- 時間：2026-12-21 00:39（台北時間）。
- 查核者：v4dfinal（獨立查核，不是產出者）。
- 對象：repository 目前的 HEAD `b0b2924`（依兩份 W2 查核 `41bc3ee`、`7e92854` 的修訂），以及自 `174974c`（V4 定稿）以來整個診斷回合的變動。
- 地位：被查核的內容全部是事後（post hoc）的探索性診斷，在看過 V4 的結果之後才做。本查核不改 V4 的判定：G(Hybrid)、I、Δ7 仍是「暫不判定」，分析 B 的機制仍暫不判定，E2 的讀法不變。我沒有改任何產出者的檔案；重算與建置都在 scratch，不 commit。
- **結論：通過（0 個 major，2 個 minor，4 個 nit）。**

## 1. 第一部分：兩份 W2 查核的 minor 與 nit 是否已處理

做法：在 scratch 用 tectonic 重新建置 `main.tex` 與 `poster.tex`，以 `pdftotext` 取出改過的段落逐句讀；涉及的數字用我自己的程式從 `permutations.csv`、`permutations/summary_table.csv`、`permutations/checks_46.json`、`init_reference.csv`、`reap/perm_folds.csv`、`reap/aggregation.csv`、`swap_decomposition.csv` 讀出，乘 100 後進位一次再比較。海報的 E1 方塊另以 80 dpi 裁切目視。

| 第一輪的發現 | 現在的文字（重建的 PDF） | 結果 |
|---|---|---|
| 描述用詞沒有用固定英文名稱（數字查核 minor；用詞查核 minor 1） | 正文 Stage 3 (ii)：“control unstable” holds, while “shift reproduced” (at least 80 % negative) and “original set in the tail” do not；K.3 limits 段同樣三個名稱；海報 E1 註腳 “control unstable” holds, “shift reproduced” and “original set in the tail” do not | 已處理。名稱與計畫第 4.5 節的固定英文名稱一致；80% 的門檻現在掛在 “shift reproduced”，不再像是 control unstable 的規則。成立與否與我從 `permutations.csv` 重算的一致（I < 0：37/50 = 74%；比 r = 0 未進位值 −0.070143 小：5/50 = 10%；跨 replicate SD 3.3 ≥ 重抽 SE 中位數 2.8） |
| 正文沒有寫跨 replicate 分布的條件（minor 2） | “SD 3.3; conditional on the fixed test pairs and the seeds’ shared initial weights” | 已處理 |
| 附錄 J 的指標句高估涵蓋的變異（minor 3） | “describe the variability of the permutation and of training with the initial weights held fixed (other initialisations are not covered)” | 已處理 |
| 第 4.7 節的時間沒有寫進報告（minor 4） | 時間表新增一列 “Untrained reference added to the plan, after the aggregation results were seen and before any replicate was evaluated”（20 Dec, 16:35）；K.3 Levels 同一句 | 已處理；與計畫第 8 節 16:35 一行一致 |
| 海報事後內容沒有寫 exploratory（minor 5） | 分析 B：post hoc and exploratory；E1 註腳：Post hoc, exploratory；E2 註腳：post hoc and exploratory；Status：Post hoc, exploratory diagnostics | 已處理，四處都有 |
| K.3 檢查段指錯檔案（minor 6） | 改指 `checks_46.json` 的 `iii_real_episode_filters` 與 `permutations.md` 第 4.2 節；`pool_by_true_outcome.csv` 改寫為配對池依真實成敗的組成 | 已處理。我讀 `checks_46.json`：五折 train、val 的 `n_calls_lt25_true_fail` 都是 0，所以「25 次呼叫的篩選排除的全是真成功」成立 |
| K.4 裝置一句推廣過度（minor 7） | “measured one model (fold 0, seed 0) and found differences of that kind small; for these folds the device effect was not measured” | 已處理；與 App. J.2 “The other eight fold-seed models … were not measured” 一致 |
| Table 37 表註沒有路徑（nit） | 表註寫 `docs/experiments/12_v4_diagnostics/permutations.md, section 5.7, in the repository`，拆成兩列 | 已處理；`v4d_report_numbers.py --check` 確認 `v4d_perm_table.tex` 是最新的，0 個 overfull |
| Table 8 的 I 列只有 (c) 的次數（nit） | “(b) and (c) fail; post hoc, (b) holds in 41 and (c) in 40 of 50” | 已處理；41、40 與我重算的一致（另 (a) 27、(d) 兩者 33、M7 的 (d) 42、四個全部 17） |
| 正文不再指向 K.2（nit） | “(App. K.3; aggregations in App. K.2)” | 已處理 |
| K.3 Levels 的未檢驗路徑沒有限定聚合（nit） | “whether this is why under last, mean and last5 most of their intervals lie above 50” | 已處理；`summary_table.csv` 中 last 下四個模型區間在 50 之上 44–50 個，mean、last5 下 30–50 個，max 下 hybrid M4 22 個、hybrid M7 3 個 |
| `summary.md` 沒有寫配對分解不是因果分解（nit） | 第 1 節：「這是依一個順序的分解，不是因果分解。」 | 已處理 |
| 「尚未經過獨立查核」過期（nit） | `summary.md` 第 1、5 節、`checks.md` 第 6 節、索引、STATUS D6 都改為查核結果；STATUS 00:22 一則保留原文並加指標，另加 00:34 一則 | 已處理（但 STATUS 頂端的「最後更新」沒有跟著改，見 nit 1） |
| `summary.md` 超過一頁；Table 38 在 Table 37 之前、第 32 頁間距（nit） | 未處理，產出者已說明 | 仍開放，不影響數字 |

修訂有沒有帶進新問題：`git show b0b2924` 的 `main.tex`、`poster.tex`、`v4d_perm_table.tex`、`v4d_report_numbers.py` 逐行讀過，只有上述文字與表註的改動，沒有改任何巨集 id 或數字。新句子沒有對 G(Hybrid)、I、Δ7 加讀法或效果動詞，沒有相減，沒有寫成找到原因。海報 E1 註腳重新排成 9 行，80 dpi 下沒有切字或碰到方塊邊線。

## 2. 第二部分：repository 層級的檢查

**(a) 既有檔案。** `git diff --stat 174974c -- audit/results ':!audit/results/final_1223_v4/diagnostics' complementarity/results` 是空的。`git diff --name-status 174974c -- complementarity | grep -v '^A'` 只有 `complementarity/README.md`（索引，只加了第 23 步與診斷程式的列）。`174974c` 已有的程式、模組、工具都沒有變；新增的程式只有 `v4_diag_*.py`、`v4d_report_numbers.py`、`comp/v4_diag.py`、`tools/v4_diag_perm_driver.sh`。診斷以外被改的既有檔，逐一對照計畫：

| 檔案 | 計畫是否允許 |
|---|---|
| `docs/report/main.tex`、`docs/report.pdf` | 允許（第 6 節 W） |
| `docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png` | 允許（第 6 節第 7 點，只改與報告一致所必需的文字） |
| `README.md`、`complementarity/README.md`、`docs/experiments/README.md`、`docs/archive/README.md` | 允許（索引）；刪除的 5 行都是被擴寫的同一列 |
| `docs/progress/STATUS.md` | 允許（狀態表與有日期的紀錄） |

**(b) 封存。** `cmp docs/archive/report_v4_174974c.pdf <(git show 174974c:docs/report.pdf)` 與海報的同樣比較都相同（逐位元）。

**(c) 建置。** scratch 重建的報告與 commit 的 `docs/report.pdf` 以 `pdftotext -layout` 比較沒有差異；海報同樣沒有差異，36 dpi 的 preview 與 `docs/poster_preview.png` 逐位元相同。報告 35 頁；正文在第 7 頁右欄結束（“the diagnostics of App. K are post hoc.”），References 從第 8 頁開始。log：0 個 overfull、0 個 undefined reference，文字中沒有 `??`。五支檢查都通過：`v3_report_numbers.py --check`（3,319 個巨集）、`v3_progress_numbers.py --check`（1,284 個）、`v4_report_numbers.py --check`（342 個）、`v4_summary.py --check`、`v4d_report_numbers.py --check`（1,806 個巨集、1,022 個 id；`main.tex` 381 次 VD- 呼叫、277 個 id；海報 6 次）。巨集呼叫：`174974c`、`a77dcd7`、`cb01c43`、`41bc3ee` 的 `main.tex` 與 `poster.tex` 中的每個 id（以及每個（巨集, id）組合）在 HEAD 都還在。

**(d) 交付檔案（計畫第 7 節、補充文件第 5 節）。** `prereg.md`、`swap_decomposition.csv`（7 列）、`aggregation.csv`（108 列）、`permutations.csv`（51 列，r = 0..50）、`checks.md`、`summary.md` 都在且非空；子資料夾 `swap/`、`aggregation/`、`permutations/`、`init_reference/`、`reap/`、`figures/` 都在。`summary.md` 的數字抽查（我自己從表讀、進位一次，再找報告 PDF 文字）：中間列 B +11.0 [−0.7, +21.5]、ReAP last 75.5 [71.4, 79.1]、ReAP mean 73.2 [68.8, 77.2]、fold 1 置換 43.8 [29.6, 57.1]、原本那一組置換在 mean 下的 I −1.8 [−7.0, +3.3]、last 下 +1.3 [−3.9, +6.7]：表、`summary.md` 與報告三者一致。未訓練參考值 45.7 / 45.7（max）、M4 52.7–53.5、M7 48.7–51.7 與 `init_reference.csv` 一致。

**(e) 跨文件的一致性。** 我自己算的值：k = 50（`in_summary` 全部為 True），N = 50；max 下置換標籤的 I：中位數 −2.1、平均 −2.4、SD 3.3、最小 −9.6、最大 +3.9、負值 37、區間在 0 之下 10、之上 0、比 r = 0 小 5、四個條件全部成立 17（(a) 27、(b) 41、(c) 40、(d) 33）；I < 0 的比例 max / last / mean / last5 = 74 / 64 / 70 / 68%；三個 seed 76 / 72 / 66%。ReAP 置換五折 30.0、43.8、39.9、39.3、36.2，fold 0 與 4 的上界 43.4、46.1 低於 50，fold 1–3 的上界 57.1、51.9、50.5；同折 seed 0 真實標籤 70.6、78.1、67.1、74.5、67.1。配對分解 A +22.6、B +11.0、C +9.3、B − A −11.6 [−18.6, −5.7]、C − B −1.7 [−4.3, +0.6]。這些在 `permutations.md`、`reap.md`、`swap.md`、`summary.md`、`STATUS.md`（D1–D6 與兩則紀錄）、`docs/experiments/README.md`、報告與海報中出現的地方都一致；描述用詞的結果在各處都是「控制不穩成立；偏移重現、原單次結果在尾端不成立；聚合方式只列表」。

**(f) 規則。** 對 `174974c` 以來的新增行，以英文（above、below、cannot be distinguished、increase、gain、correction、minus 等）與中文（高於、低於、無法區分、提升、增益、校正、減去）搜尋與 I、G(Hybrid)、Δ7 同句的地方，逐條判斷：出現的都是置換標籤的控制量（控制條件本身的區間方向）、條件 (a) 的原文「不高於 50」、或「不相減、不校正」的否定句；真實標籤的 I、G(Hybrid)、Δ7 沒有讀法字或效果動詞，沒有任何真實減置換的計算或「校正後的影像增益」。禁用字（leverage、delve、quietly、load-bearing、honestly、Vision 無用）沒有出現。新增的說明文件都寫明事後（post hoc）；例外見 minor 1。

**(g) 隱私。** 讀入 `complementarity/local/hosts.env` 的五個變數（值沒有印出），連同使用者名稱、家目錄與掛載點的絕對路徑樣式、e-mail 樣式、GPU UUID 樣式，搜尋 `git diff 174974c HEAD` 全文、新增與修改的 `.gz` 解壓後內容、PDF 與 PNG 的字串、以及 `git log 174974c..HEAD --format=%B`。命中只有三類：查核紀錄中把這些搜尋字樣當作文字寫出（不是識別資訊）；`174974c` 就已存在的公開 repository 網址（報告 Code 段、海報 Code 行，不是本回合新增）；commit 訊息結尾工具署名的固定 noreply 位址（不是個人位址）。沒有主機名稱、server 路徑、e-mail 或 GPU 識別碼。

**(h) 同步。** `git status --short` 是空的；本機 HEAD 與 `origin/main` 都是 `b0b2924f5979634ed3c18e2361eb41d6c8b17f01`；server 上 mirror 的 `rev-parse HEAD` 也是同一個 commit。

**(i) server 上的工作。** 四台 server 上名稱以 `v4d` 開頭的 tmux session：只有一台還有 `v4d_perm`（置換 replicate 的 driver session）。它只剩 shell，最後的輸出是 2026-12-20 23:33:47 的 DONE，`pgrep -fa v4_diag` 沒有任何行程。沒有工作在執行；我沒有關掉這個 session。

## 3. 發現

### Major

無。

### Minor

1. **`prereg.md` 沒有寫事後（post hoc）、探索性。** 它是本回合新增的文件，只寫「寫定時間早於本資料夾任何結果檔」與基準版本，沒有寫這些診斷是在看過 V4 的結果之後提出的探索性分析（規則 8）。這件事在它連到的計畫第 0 節第 2 點有寫，數字不受影響。建議加一句「全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出」。
2. **報告附錄 K.1 沒有寫出組員對配對分解表的人工核對尚未完成。** 補充文件要求先由組員核對再放進附錄；`summary.md` 第 6 節與 STATUS 00:22 一則都自己寫明了這個差異，但報告本身沒有。這不是本次修訂帶進的，也不改任何數字；交件前應由組員完成核對，或在 K.1 加一句說明。

### Nit

1. `docs/progress/STATUS.md` 頂端「最後更新：2026-12-21 00:22」沒有改成最後一則紀錄的 00:34。
2. `summary.md` 印出超過一頁；Table 38 排在 Table 37 之前、第 32 頁左欄的間距（產出者已說明，延續未處理）。
3. K.4 的 “for these folds the device effect was not measured” 中的 “these folds” 包含 fold 0，而 fold 0 的真實標籤模型正是 App. J.2 量過的那一個；意思（置換標籤模型與 fold 1–2 沒有量）可以讀懂，但可寫得更精確。
4. server 上的 `v4d_perm` tmux session 已閒置（只剩 shell），可由組員關掉；沒有影響。

## 4. Repository 的狀態

HEAD `b0b2924`（本機、`origin/main`、server mirror 一致），工作目錄乾淨。報告 35 頁，正文到第 7 頁，0 個 overfull、0 個未定義的參照；海報一頁 A0。V4 定稿的 PDF 封存在 `docs/archive/` 並與 `174974c` 逐位元相同。既有的結果檔與程式沒有改動。留給組員：配對分解表的人工核對（見 minor 2）；V4 定稿時的三項人工核對；交件後是否刪除 server 上的置換模型檔與 ReAP 畫面快取；上面兩個 minor 與 nit 1 的文字修正（都不改數字）；12/22 排練、12/23 交件。
