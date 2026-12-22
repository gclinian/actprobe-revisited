# 換稿後的獨立最終檢查（gfl_swap）

- 查核者：gflfinal（獨立查核；沒有參與報告、海報或換稿的製作）
- 查核對象：commit `f72014b`（把四題版報告與海報換到交付路徑），以及交付路徑上的 `docs/report.pdf`、`docs/poster.pdf`、`docs/poster.pptx`、`docs/poster_preview.png`、`docs/研究報告整理_更新版.md`
- 依據：`docs/plan/PLAN_GF_LEARNING.md`（含第 13 節到 17:48 的全部紀錄）第 5、9、10、11 節；`PLAN_GATED_FUSION.md` 第 7 節
- 完成時間：2026-12-22 18:37（台北時間）
- 方法：全部自己重做（本機 tectonic、poppler、python3 標準函式庫；暫存只在本機 scratch，沒有 commit）。沒有使用換稿者的參考檔。

## 結論

**未通過：1 項 major、3 項 minor、5 項 nit。** 換稿本身正確：`main.tex` 與換稿前最後查核過的草稿只差第 1 行註解，海報 TeX 只差兩行註解，PPTX 逐位元相同，兩份 PDF 由我自己編譯的文字與 commit 的檔案完全相同。唯一的 major 是報告摘要與第 7 節的 RQ4 答案句沿用了草稿既有的寫法：A-DD、B-DD 給了判讀用詞，卻沒有在旁邊加註「control unstable across permutation sets」（計畫第 5 節與規則 3 的寫定條件）。上一輪 `gfl_final_round2.md` 把它列為 minor；我依 major 的定義（判讀或對照規則沒有照寫定的條件套用）改列為 major，理由見下。

## (a) 報告

- 在 `docs/report` 執行 `tectonic --keep-logs --outdir <scratch> main.tex`：rc 0。log：0 個 Overfull、0 個 `undefined`、0 個 `Missing character`；BibTeX 只有既有的「empty year in dinov3」警告。數字巨集遇到未知 id 會 `\PackageError`（例如 `v3_numbers.tex` 第 12–14 行），所以 rc 0 代表 0 個未定義巨集。`cvpr.sty` 的 `silence` 只過濾字型宣告與 rebuttal 的 author 警告，不會蓋掉參照警告。
- 頁數：**49 頁**（letter）。References 從**第 8 頁**開始；第 8 頁在 References 之前是第 7 節的 RQ4 答案、Recommendations、Limitations 與 Code、AI assistance 段落，所以正文在第 8 頁結束，符合「不超過 8 頁」。
- `pdftotext` 與 `pdftotext -layout` 兩種輸出，我的編譯與 commit 的 `docs/report.pdf` 都逐位元相同。文字中沒有「??」、「missing figure」、TODO、TBD、to be inserted、placeholder、「added after their formal evaluation」。唯一的「undefined」是附錄裡既有的句子（「the consistency error is undefined」），不是參照錯誤。
- 摘要依序列出 RQ1 task difficulty、RQ2 starting scene、RQ3 a stuck arm、RQ4 images；作者三個中文名字（林冠辰、邱品諺、蔡承恩），沒有羅馬拼音。
- `git show f72014b^:docs/report/main_rq4.tex` 與 `docs/report/main.tex` 的 diff 只有第 1 行註解（`tectonic main_rq4.tex` → `tectonic main.tex`），與換稿報告相符。
- PDF metadata：Creator「LaTeX with hyperref」、Producer xdvipdfmx，沒有作者欄，也沒有 XMP。

## (b) 海報

- 在 `docs/poster` 執行 tectonic 編譯 `poster.tex`：rc 0；**1 頁，2383.94 × 3370.39 pt（A0）**；0 Overfull、0 Missing character、0 個 LaTeX Warning；`pdffonts` 列出 4 個字型（TeXGyreHeros Bold/Regular、NotoSansCJKjp、LatinModernMath），全部 embedded 且是子集。commit 的 `docs/poster.pdf` 字型與尺寸相同。
- `pdftotext`（一般與 layout）與 commit 的 `docs/poster.pdf` 逐位元相同。
- `docs/poster_preview.png`：1192 × 1686；我用 `pdftoppm -r 36` 從 `docs/poster.pdf` 重畫，逐位元相同。我看過整頁預覽，另外看了 100 dpi 的局部：方法帶、01、02、03、04 四個分題與結論帶。沒有重疊、截字或缺字；數值標籤沒有被參考線或零線穿過（04 的「−2.8 [−6.8, +1.0]」與「−2.9 [−7.5, +1.7]」的右括號離零線很近，但沒有碰到）。
- `docs/poster.pptx`：我自己解壓並讀 XML。只有一張投影片；`sldSz` 是 30,276,000 × 42,804,000 EMU。`slide1.xml` 有 159 個 `p:sp`、91 個 `p:cxnSp`、25 個 `p:grpSp`、108 個文字框；0 個 `p:pic`、0 個 `graphicFrame`、0 個 OLE 物件，套件裡沒有任何圖片或媒體檔，slide 的 rels 只連到版面配置。276 個 `cNvPr` 中 275 個有名稱，唯一沒有名稱的是 id 1 的 spTree 根節點。
  - 文字與 LaTeX 版比對：投影片 127 個數字的多重集合，與我編譯的 PDF 文字的 127 個數字完全相同；英文字詞的多重集合也完全相同；作者行「林冠辰 · 邱品諺 · 蔡承恩 · Course Final Project, 2026」兩邊都有。
  - 文件屬性：`core.xml` 只有 `dc:title`，`app.xml` 只有投影片數，沒有 creator 或任何私人識別資料。
- `python3 -B complementarity/scripts/make_poster.py --check`：rc 0（「check: passed」；215 個正文字詞、最小字級 26 pt、246 個元件；`docs/poster.pptx` 的每個 part 等於產生器的輸出）。用 `--tex <scratch>`、`--pptx <scratch>` 重新產生，兩個檔都與 commit 的檔案逐位元相同。`git show f72014b^:docs/poster/poster_v5.tex` 與 `poster.tex` 只差第 1、4 行註解；`poster_v5.pptx` 與 `docs/poster.pptx` 逐位元相同。`make_poster.py` 在換稿 commit 的改動只有路徑、預設值與註解字串。

## (c) 四份交付文件的一致性

數字都是 AUROC × 100 或點數差。報告欄以 `pdftotext` 的文字為準；PPTX 與海報 PDF 的數字多重集合完全相同，所以合成一欄。

| 題 | 數字（樣本數） | report.pdf | poster.pdf / .pptx | 整理稿更新版 |
|---|---|---|---|---|
| RQ1 | 查表法與 ActProbe（seed 平均）差距 ≤ 3.6，5 種設定中 4 種；各設定 −0.2、+5.8、+3.2、+1.6、+3.6 | 有（摘要「3.6 points or less in 4 of 5」；表 2 的兩欄 seed 平均是 83.3/83.4、75.1/69.4、83.4/80.2、76.6/75.0、76.8/73.2） | 有 | 有（同一組 ActProbe / 查表值，「4 種不超過 3.6 分」） |
| RQ2 | 不同場景 71.0 [67.0, 74.6]（137,592 對）；同場景 60.7 [56.1, 65.0]（1,190 對、188 場景）；差 −10.3 [−15.6, −5.2] | 有（137,592 這個對數不在報告中） | 有 | 71.0、60.7 沒有區間；「下降 10.3（下降 5.2 至 15.6）」；1,190、188 |
| RQ3 | 408 對：總路程 53.7 [47.3, 60.5]；近 5 間隔移動量 64.7 [58.6, 71.1]；ActProbe 59.1 [54.7, 63.6] | 有 | 有 | 有（以「至」寫區間） |
| RQ4 | M7 − M4（中段，815 對、151 場景）−3.1 [−7.7, +1.3] | 有 | 有 | 有 |
| RQ4 | GF7 − GF4（gf25_v1）−3.3 [−7.3, +0.6]；GF7 − GF6 +4.8 [+0.4, +8.7] 與置換 +4.5 [−0.3, +9.3] | 有，+4.8 的每次出現都伴隨 −3.3 與 +4.5 | 只有 −3.3（海報沒有 +4.8，所以不需要並列） | 有，三者並列 |
| RQ4 | A-Δ100 = B-Δ100 −2.8 [−6.8, +1.0]（對照不穩定）；B-Δ25 −2.9 [−7.5, +1.7] | 有 | 有（列 3 加註 control unstable；列 4 沒有加註，符合 B-Δ25 0 of 5） | **沒有寫出**（只給 A-DD、B-DD 與各組自身變化） |
| RQ4 | A-DD +0.4 [−0.4, +1.3]；A-OWN7 0.0 [0.0, 0.0]；A-OWN4 −0.4 [−1.3, +0.4]；B-DD +0.0 [−4.8, +4.9]；B-OWN7 +7.2 [+3.4, +10.9]；B-OWN4 +7.2 [+3.6, +10.9] | 有（摘要與第 7 節**沒有**「對照不穩定」，見 major） | 沒有畫（已記錄的偏離） | 有，每處都加註「對照不穩定」 |

我也直接從 `contrasts.csv` 的未四捨五入值取整一次核對 RQ4 這幾列（例如 A-DD 0.004499 [−0.004147, 0.013165] → +0.4 [−0.4, +1.3]；B-DD 0.000409 [−0.047845, 0.049247] → +0.0 [−4.8, +4.9]），並從 `training_summary.csv` 核對整理稿的過度擬合比例（GF4 0.933 → 93%、GF6 1、GF7 1）與報告的 91.7%–100.0%（真實標籤）、90.0%–100.0%（置換）。各處沒有互相矛盾的數字、正負號或樣本數。RQ1 報告表 2 的最後一欄是 seed ensemble 的差（+0.3、+7.2 等），表註已說明它與兩欄 seed 平均之差不同；海報的右欄寫明是「seed mean minus lookup」，兩者沒有矛盾。

## (d) 數字產生器

八個 `--check` 全部 rc 0：`gf_learning_report_numbers.py`（2,467 個巨集、1,128 個 id）、`gf_report_numbers.py`（213）、`rqa_report_numbers.py`（285）、`rqb_report_numbers.py`（94）、`v3_progress_numbers.py`（1,284）、`v3_report_numbers.py`（3,319）、`v4d_report_numbers.py`（1,806）、`v4_report_numbers.py`（342）；執行後 `git status --short` 是空的。`docs/report/` 的 8 個 `*_numbers.tex` 與 `docs/poster/` 的同名檔都逐位元相同（`v4d_perm_table.tex` 只在報告端，不是巨集檔）。

## (e) 連結

我自己寫的檢查器（Markdown 連結、圖片、`<img src>`、參考式連結；略過 http、mailto 與錨點；去掉 code fence；要求目標存在而且被 git 追蹤）掃了根目錄 `README.md`、`docs/poster/README.md`、`docs/研究報告整理.md`、`docs/研究報告整理_更新版.md`、`docs/experiments/README.md`、`docs/experiments/14_gf_learning/README.md`、`docs/experiments/15_four_questions/*.md`、結果資料夾的 `README.md` 與 `summary_zh.md`：**403 個相對連結，0 個失效**。`docs/poster/README.md` 與根目錄 README 裡的指令都指向現存的檔案。`git grep main_rq4|poster_v5`（排除查核筆記）的命中都是歷史紀錄，只有兩處是程式或標題，列為 nit。

## (f) 封存

`docs/archive/report_gf_6242152.pdf`、`poster_gf_6242152.pdf` 的 sha256 與 `git show 6242152:docs/report.pdf`、`docs/poster.pdf` 相同；`docs/研究報告整理.md`、`docs/stac_time_curve.png` 與 `6e9746a` 的版本相同。

## (g) 既有檔案沒有改動

- `git diff 6e9746a -- audit/results`：空的。
- `git diff 6e9746a --name-only -- complementarity/results`：35 個檔，全部在 `complementarity/results/gf_learning_v1/`。
- `complementarity/src`、`scripts`、`tools` 自 `6e9746a` 以來只有新增（`A`），沒有修改或刪除。`make_poster.py` 是 `6e9746a` 之後才新增的檔案，所以換稿 commit 對它的路徑修改不違反規則 1。`6e9746a` 已存在的檔案沒有被刪除（`main_rq4.tex` 與 `poster_v5.*` 都是之後新增的）。
- `docs/report/*_numbers.tex`、`docs/poster/*_numbers.tex` 中 `6e9746a` 已存在的檔案沒有變動；只新增 `gfl_`、`qa_`、`qb_` 三組。

## (h) 隱私

對 `6e9746a` 以來新增或修改的 98 個檔案掃描：`hosts.env` 裡的主機名、儲存主機與鏡像路徑（以及各段），本機使用者名稱、`/home/`、`/mnt/`、scratch 路徑、e-mail、GPU UUID 與 MAC 形式。PDF 另外掃描 `pdfinfo -meta` 與 `pdftotext`；PPTX 掃描所有 part 與 part 名稱；`.gz` 解壓後再掃描；PNG 檢查了文字區塊（`poster_preview.png` 沒有文字區塊）。結果：

- 沒有任何主機名、server 路徑或 e-mail。`/home/` 與 `/mnt/` 只出現在查核筆記與程式裡的掃描比對字串中。壓縮檔原始位元組中有兩處像 e-mail 的字串，解壓後沒有，是二進位內容的巧合。
- 唯一與使用者名稱有關的命中，是公開 repo 的網址 `github.com/<repo 擁有者>/actprobe-revisited`。它出現在 README、`main.tex`、`poster.tex`、`poster_content.json`，以及兩份 PDF 與 PPTX。`6e9746a` 的 `main.tex`、`poster.tex` 與 README 已經有這個網址。這是交付文件必須附的程式碼位置，我不把它算成洩漏（nit 5）。
- `git status --short`：空的（檢查開始時與所有指令執行後都是）。

## Major

1. **報告摘要與第 7 節的 RQ4 答案句，A-DD、B-DD 有判讀用詞卻沒有「control unstable」的註記。** 摘要最後一句是「the difference of the gated image comparison GF7 − GF4 is +0.4 [−0.4, +1.3] points between 100 epochs and early stopping (…) and +0.0 [−4.8, +4.9] between all and a quarter of the training scenes (…); neither can be distinguished from zero.」第 7 節（`main.tex` 第 336–340 行的 RQ4 段）同樣以「cannot be distinguished from zero, within the tested settings」作結。依 `contrasts.csv`，A-DD 與 B-DD 的 `control_unstable = True`（各 3 of 5）。計畫第 5 節寫定：「若五組中有兩組以上不符合某項比較的條件，在該比較旁加註『對照不穩定』」。第 6.1 節（第 319 行）與附錄 O 都有這個註記；第 7 節的 Limitations 段只說「unstable across permutation sets for 7 of their 8 read comparisons」，不在答案句旁。摘要完全沒有。整理稿更新版的摘要與結論每次都加了「對照不穩定」，所以報告摘要也與另一份交付文件不一致。上一輪（`gfl_final_round2.md`）把這列為 minor；但這是判讀規則沒有照寫定的條件套用，依本回合 major 的定義應列為 major。修正只需要加幾個字，例如在摘要的「neither can be distinguished from zero」與第 7 節答案句後加「(controls unstable across permutation sets)」，然後重建 `docs/report.pdf`，並確認 References 仍從第 8 頁開始。

## Minor

1. 整理稿更新版沒有寫出海報第 4 題的兩個新列，A-Δ100（−2.8 [−6.8, +1.0]）與 B-Δ25（−2.9 [−7.5, +1.7]）。數字沒有矛盾，但計畫第 11 節第 2 點要求報告與海報的數字一致；交接時讀者會在海報上看到整理稿沒有的數字。可以在實驗 A、B 的結果段各補一句。
2. 上一輪的 open minor 仍在：結果資料夾 `README.md` 引用 K1 的工作 log，而不是 driver log，作為「只用一張 GPU」的出處。
3. `docs/poster_from_pptx.pdf` 沒有產生；PowerPoint 能否不經修復就開啟、每個文字框的換行與字型替代都沒有驗證（計畫第 9、11 節要求的項目，本機沒有能開啟 PPTX 的程式）。這已列為待組員確認，必須寫進 `HANDOFF_STATUS.md`。

## Nit

1. `docs/report/main.tex` 第 3 行的註解仍寫「DRAFT of the four-question version」；產生的 `poster.tex` 第 1 行註解仍寫「draft v5」。只在原始檔，PDF 上看不到。
2. `gf_learning_report_numbers.py` 的 `USERS` 清單與 docstring 仍列 `main_rq4.tex`、`poster_v5.tex`。檔案不存在時會跳過，所以 `--check` 仍檢查 `main.tex`；但這是指向已移除檔案的程式設定。
3. `report_map.md` 第 1 行的標題仍是「→ `docs/report/main_rq4.tex`」（第 4 行已說明換稿）。`docs/progress/STATUS.md` 第 62–63、326–327 行仍寫草稿檔名，由協調者更新。
4. `make_poster.py --check` 只在 `docs/poster.pptx`「存在時」比對 PPTX；檔案被刪掉時 `--check` 仍會通過。
5. 公開 repo 網址裡的擁有者帳號見 (h)。`6e9746a` 之前就有，而且是交付必要的資訊，不改。

## 待辦（給狀態檔）

- 修正 major 1，重建 `docs/report.pdf`，再做一次換稿後的檢查（至少 (a) 與 (c)）。
- `docs/poster_from_pptx.pdf`：由組員用 PowerPoint 開啟 `docs/poster.pptx`，檢查後匯出（步驟在 `docs/poster/README.md`）。
- `docs/HANDOFF_STATUS.md`（計畫第 10 節）尚未寫；可交件的壓縮檔尚未做。
- 上方 minor 2 與 nit 1–3；`docs/experiments/README.md` 的查核表還沒有 `gfl_final_*` 與本筆記的列。
