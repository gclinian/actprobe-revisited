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

## 第二輪

- 查核者：fin_a（獨立查核；沒有參與報告、海報、整理稿或修正的製作）
- 查核對象：HEAD `14cf2db`（修正 commit `f80b592`，以及 `82cd6b7`、`14cf2db`）
- 完成時間：2026-12-22 18:52（台北時間）
- 方法：全部自己重做（本機 tectonic、poppler、python3 標準函式庫；編譯與變異測試只在 scratch 與 `git archive` 的複本）。不採信任何文件或 commit 訊息的說法。

### 結論

**未通過：1 項 major（新發現，修正前就存在）、0 項 minor、3 項 nit。** 第一輪的 1 項 major、3 項 minor、5 項 nit 都已解決或依原判定保留（見下表）。報告與海報的建置、數字產生器、凍結檔案、隱私與連結都沒有問題。新的 major 在結果資料夾的 `summary_zh.md`：A-OWN7、A-OWN4 在兩處文字中給了讀法「無法區分」，卻沒有加註「對照不穩定」（計畫第 5 節）；同一份檔案的表格與其他五份來源都有這個註記。

### 第一輪項目的現況

| 第一輪項目 | 現況 | 證據 |
|---|---|---|
| Major 1：報告摘要與第 7 節 RQ4 答案句，A-DD、B-DD 沒有對照註記 | **已解決** | `main.tex` 第 86 行（摘要）與第 336 行（第 7 節）：同一句裡有 A-DD +0.4 [−0.4, +1.3]、B-DD +0.0 [−4.8, +4.9]、讀法 cannot be distinguished from zero、兩組各自的變化（GF7 0.0 / GF4 −0.4；GF7 +7.2 / GF4 +7.2，後兩者標明 descriptive），以及「for both the control is unstable across permutation sets」。我從 `perm_replicates.csv` 自己數：違反條件的置換組 A-DD 是第 1、2、4 組（第 4 組水準與差值都不成立），B-DD 是第 1、2、4 組，各 3 of 5，與 `contrasts.csv` 的 `n_reps_violating` = 3、`control_unstable` = True 相同；`diff_ok` 我用區間重算，`level_ok` 與 level 列的下界 ≤ 0.5 一致。新句子只多了這個註記，沒有多說別的。正文其他地方：第 6.1 節（第 319 行）用一句總括「applies to 7 of the 8 comparisons (all but Δ at 25 %)」，涵蓋 A-D10、A-D100、A-DD、A-OWN7、A-OWN4、B-D100、B-DD；Limitations（第 342 行）也有。海報第 4 題第 3 列（A-D100）有「control unstable」，第 4 列（B-D25，0 of 5）沒有，正確。 |
| Minor 1：整理稿更新版沒有 A-Δ100、B-Δ25 | **已解決** | `研究報告整理_更新版.md` 第 225 行新段「GF7 − GF4 本身」：A100、全部訓練場景 −2.8 [−6.8, +1.0]，目前無法確認差異（對照不穩定）；25% −2.9 [−7.5, +1.7]，目前無法確認差異（沒有註記）。與 `contrasts.csv` 的 A-D100（−0.02822 [−0.06846, +0.00996]，3 of 5）、B-D25（−0.02863 [−0.07457, +0.01699]，0 of 5）相同。用詞照規則（目前無法確認差異；沒有效果動詞，沒有「相同」）。差異表第 33 列的數值與區間相同，出處寫明 A-D100、B-D25、真實標籤；該列是變更紀錄，不重寫讀法，可以接受。 |
| Minor 2：結果 README 的「一張 GPU」出處 | **已解決** | `complementarity/results/gf_learning_v1/README.md` 第 36 行改成 `logs/driver_<時間>.log`；檔名格式與 `gf_learning_driver.sh` 第 32 行的 `driver_$(date …)` 一致，也與 `gfl_final_round2.md` 的 m-A 指出的檔案相同（server 上的檔案本身依規則沒有查看）。 |
| Minor 3：`docs/poster_from_pptx.pdf` 沒有產生 | **已記錄（照原判定保留）** | 檔案確實不存在。提到它的文件：`README.md` 第 130 行、`HANDOFF_STATUS.md` 第 7、16、78 行、`docs/poster/README.md` 第 126 行、`PLAN_GF_LEARNING.md` 第 207、233 行、`STATUS.md` 第 63、330 行，都明說沒有產生、原因是本機沒有能開啟 PowerPoint 檔的程式；`docs/poster/README.md` 第 76 行與 PLAN 第 161 行是步驟與原定計畫，不是說已產生。`make_bundle.py` 第 39 行只在檔案存在時才收。沒有任何文件把它當成已產生。 |
| Nit 1：原始檔註解的 DRAFT / draft v5 | **已解決** | `main.tex` 第 3 行、`poster.tex` 第 1 行、`make_poster.py` docstring 與 `poster_content.json` 的 `_about` 都已改。`git grep` 在 `docs/report`、`docs/poster`、兩支產生器裡只剩「authors' draft」（指作者的整理稿）與 AI assistance 段的「drafts of this text」，不是草稿標記。 |
| Nit 2：`gf_learning_report_numbers.py` 的死檔名 | **已解決** | `USERS` 只剩 `main.tex`、`poster.tex`；docstring 也改了；`git grep main_rq4\|poster_v5` 在 `complementarity/scripts`、`docs/report` 沒有命中。 |
| Nit 3：`report_map.md` 標題、STATUS 的草稿檔名 | **已解決** | `report_map.md` 第 1 行改為 `main.tex`（括號註明草稿檔名）；`STATUS.md` L4 寫正式檔名並註明草稿檔名；第 326–327 行是有日期的歷史紀錄，保留合理。 |
| Nit 4：`make_poster.py --check` 在 PPTX 缺檔時仍通過 | **已解決** | repo 中 `--check` rc 0（「check: passed」）。在 `git archive` 複本刪掉 `docs/poster.pptx` 後 `--check` rc 1，訊息「FAIL docs/poster.pptx is missing: run --pptx to write it」與「check: FAILED」。同一複本執行 `--pptx` 後，檔案與 commit 的 `docs/poster.pptx` 逐位元相同；`--tex` 輸出也與 `docs/poster/poster.tex` 逐位元相同。 |
| Nit 5：公開 repo 網址中的擁有者帳號 | **照原判定不改** | 交付必要的程式碼位置，`6e9746a` 之前就有。 |
| 第一輪「待辦」：查核表的列 | **已解決** | `docs/experiments/README.md` 第 494–499 行新增 `gfl_final_numbers`（2 major，與筆記第 86–87 行相符）、`gfl_final_text`（1 major，第 44 行）、`gfl_final_round2`（通過，0 major、2 minor，第 9 行）、`gfl_swap`、`rq4_report_text` / `rq4_report_numbers`（文字第一輪 1 major 後通過；數字兩輪通過）、`rq4_poster`（第一輪 3 major 後通過）/ `rq4_poster_pptx`（兩輪通過）。每一列的判定都與所連結筆記的結論句相符。 |
| 第一輪查核中提到的「every result file except tables_zh.md」措辭（`gfl_final_round2.md` nit 1） | **已解決** | 描述重算第 1 輪的地方：`main.tex` 第 2421 行、結果 README 第 7 行、`summary_zh.md` 第 266 行、`14_gf_learning/README.md` 第 415 行、整理稿更新版第 284 行、`HANDOFF_STATUS.md` 第 66 行，都寫成「除了 `tables_zh.md` 之外」；`docs/experiments/README.md` 第 493 行寫「其餘每一個結果檔」，意思相同。`git grep` 沒有留下舊的「與每一個結果檔都一致，只找到一個錯」。 |
| 14_gf_learning README 多出的括號 | **已解決** | 第 409 行全形左右括號各 4 個，成對。 |
| 結果 README 的 `--tables-only` 拒絕條件 | **正確** | 第 109 行寫「`superseded_tables/tables_zh.md` 或 `tables_fix.json` 已經存在時拒絕（代碼 3）」；`gf_learning_eval.py` 第 2073–2075 行正是這個條件，`EXIT_REFUSED` = 3（第 142 行），第 3449–3451 行以此代碼結束。 |

### 八項判讀比較的一致性

數字是 AUROC × 100 的差；「不穩定」= 加註對照不穩定。(a) 由我從 `contrasts.csv` 未四捨五入值取整一次，並由 `perm_replicates.csv` 自己數違反組數；(b) 是 `gfl_numbers.tex` 巨集在我編譯的 PDF 文字中的樣子；(c) 海報 PDF 文字；(d) 整理稿更新版；(e) `summary_zh.md`；(f) `HANDOFF_STATUS.md` 第 3 節。

| 比較 | (a) contrasts.csv | (b) 報告 | (c) 海報 | (d) 整理稿更新版 | (e) summary_zh.md | (f) HANDOFF §3 |
|---|---|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, +0.6]；無法區分；3/5 不穩定 | 同值（p. 7）；cannot be distinguished；不穩定（總括句） | 沒有畫（−3.3 那列是 `gf25_v1`，同值） | 沒有單獨寫（−3.3 以 `gf25_v1` 出現，同值） | 表第 39 行與第 52 行：同值；無法區分；不穩定 | 同值；無法區分；不穩定 |
| A-D100 | −2.8 [−6.8, +1.0]；無法區分；3/5 不穩定 | 同值（p. 7）；同讀法；不穩定 | 同值；control unstable | 第 225 行：同值；目前無法確認差異；不穩定 | 第 40、52 行：同 | 同 |
| A-DD | +0.4 [−0.4, +1.3]；無法區分；3/5 不穩定 | 同值（p. 1、7、8）；同讀法；不穩定（摘要、第 6.1、7 節） | 沒有畫（已記錄的偏離） | 第 18、217、248 行：同值；目前無法確認差異；不穩定 | 第 41、50 行：同；**第 240 行讀法旁沒有註記**（註記在下一條第 242 行） | 同 |
| A-OWN7 | 0.0 [0.0, 0.0]；無法區分；2/5 不穩定 | 同值；讀法與註記在第 6.1 節的總括句；摘要與第 7 節只列值（見 nit 1） | 沒有畫 | 第 217 行：同值；目前無法確認差異；不穩定 | 第 42 行表格有註記；**第 50、240 行給讀法但沒有註記** | 同（GF7 自己的變化） |
| A-OWN4 | −0.4 [−1.3, +0.4]；無法區分；3/5 不穩定 | 同上 | 沒有畫 | 第 217 行：同 | 第 43 行表格有註記；**第 50、240 行沒有註記** | 同（GF4 自己的變化） |
| B-D25 | −2.9 [−7.5, +1.7]；無法區分；0/5，沒有註記 | 同值（p. 7）；同讀法；明寫除外 | 同值；沒有註記 | 第 225 行：同值；目前無法確認差異；沒有註記 | 第 44、89 行：同 | 同 |
| B-D100 | −2.8 [−6.8, +1.0]（= A-D100）；無法區分；3/5 不穩定 | 同值（p. 7）；同讀法；不穩定 | 與 A-D100 同一列 | 第 225 行（A100、全部訓練場景） | 第 45、89 行：同 | 與 A-D100 同一列 |
| B-DD | +0.0 [−4.8, +4.9]；無法區分；3/5 不穩定 | 同值（p. 1、7、8）；同讀法；不穩定 | 沒有畫 | 第 18、223、248 行：同 | 第 46、89 行：同；**第 241 行讀法旁沒有註記**（在第 242 行） | 同 |

數值、區間、正負號與讀法在六個來源之間沒有任何矛盾；唯一的不一致是 (e) 的文字段落少了註記（見 major 1）。`gfl_numbers.tex` 第 1596–1643 行的值與上表 (a) 相同。

### 建置數字

- 報告（`docs/report` 執行 tectonic，輸出在 scratch）：rc 0；**49 頁**（letter）；0 個 Overfull；log 中 0 個 `undefined`；文字中 0 個「??」；References 從**第 8 頁**開始（正文在第 8 頁結束）。`pdftotext` 與 `pdftotext -layout` 都與 commit 的 `docs/report.pdf` 逐位元相同。
- 與 `18f03eb` 的 `docs/report.pdf` 比較（字詞多重集合，扣掉斷字與欄位重排）：只有三處文字改變，都來自 `f80b592`：摘要句尾「zero.」→「zero, and for both the control is unstable across permutation sets.」；第 7 節 RQ4 句尾「settings.」→「settings; for both, the control is unstable across permutation sets.」；附錄 O 重算一句「matched every result file but found one fault, four cells」→「matched every result file except tables_zh.md, in which it found one fault: four cells」。其他差異（例如 run-/ning、fea-/tures、表 1 與欄位文字的抽取順序）都是換行與浮動物件位置改變造成的。
- 海報（`docs/poster` 執行 tectonic，輸出在 scratch）：rc 0；**1 頁，2383.94 × 3370.39 pt（A0）**；0 個 Overfull；`pdftotext` 與 `docs/poster.pdf` 逐位元相同。`make_poster.py --check` 與缺檔測試見上表 nit 4。
- 數字產生器：8 支 `--check` 全部 rc 0（`gf_learning_report_numbers` 2,467 個巨集，並重算 8 項比較的違反組數；`gf_report_numbers` 213；`rqa` 285；`rqb` 94；`v3_report` 3,319；`v3_progress` 1,284；`v4d` 1,806；`v4` 342）。`audit/scripts` 下名稱含 numbers 的 `e3_report_numbers.py`、`g0f_G5_numbers.py` 沒有 `--check` 選項，所以沒有可跑的檢查。執行後 `git status --short` 是空的。

### 凍結檔案、隱私、連結

- `git diff --stat 6e9746a HEAD -- audit/results`：空的。`git diff --name-status 6e9746a HEAD -- complementarity/results`：全部在 `gf_learning_v1/` 之下。`git diff --name-status 18f03eb HEAD -- complementarity/results/gf_learning_v1`：只有 `README.md`、`summary_zh.md`（M）。`gf_learning_eval.py` 與 `40b0de2` 的版本逐位元相同。`6e9746a` 以來 `complementarity/scripts`、`src`、`tools`、`audit/scripts`、`audit/src` 的 17 個變動全部是新增（A），沒有修改或刪除；`make_poster.py`、`gf_learning_report_numbers.py` 都不在 `6e9746a`。
- 隱私：用 `leak_patterns.txt` 掃 `18f03eb..HEAD` 改動的 17 個檔案內容（含兩份 PDF 的原始位元組）、檔名、`18f03eb` 到 HEAD 的 commit 訊息、`docs/report.pdf` 的 metadata、`docs/poster.pptx` 的所有 part，以及我編譯的兩份 PDF 的文字：0 個命中。
- 連結：`18f03eb..HEAD` 改動的 Markdown 檔共 457 個相對連結（去掉 code fence 與行內程式碼，略過 http、mailto 與錨點，要求目標被 git 追蹤），0 個失效。

### Major

1. **`complementarity/results/gf_learning_v1/summary_zh.md` 的文字段落，A-OWN7、A-OWN4 有讀法卻沒有「對照不穩定」；A-DD、B-DD 的註記不在讀法旁。** 第 50 行：「GF7 的 A100 − A10（A-OWN7）= 0.0 [0.0, 0.0]，GF4 的 A100 − A10（A-OWN4）= -0.4 [-1.3, 0.4]，兩項的讀法都是無法區分。」第 240 行（第 6 節「可以說」）：「……GF4 的（A-OWN4）是 -0.4 [-1.3, 0.4]；兩者都無法區分。」依 `perm_replicates.csv`，A-OWN7 有 2 of 5、A-OWN4 有 3 of 5 組違反條件，計畫第 5 節要求在比較旁加註。同一檔的表格（第 42–43 行）與第 181 行、報告第 6.1 節、整理稿更新版第 217 行、14_gf_learning README 第 338–339 行、HANDOFF 第 3 節都有註記，只有這兩句沒有。第 6 節是「可以說的話」，最容易被照抄。另外第 240、241 行的 A-DD、B-DD 讀法旁沒有註記，只在下一條（第 242 行）總括。這是修正前就存在的問題，先前幾輪沒有指出。
   - 修正：第 50 行改成「……兩項的讀法都是無法區分（都加註「對照不穩定」：A-OWN7 2 / 5、A-OWN4 3 / 5）」；第 240 行改成「A-DD = 0.4 [-0.4, 1.3]，無法區分（對照不穩定）；……兩者都無法區分（都加註「對照不穩定」）」；第 241 行改成「B-DD = 0.0 [-4.8, 4.9]，無法區分（對照不穩定）」。`summary_zh.md` 是文件，可以修改；不需要重新評估。

### Nit

1. 報告摘要（`main.tex` 第 86 行）與第 7 節（第 336 行）把 A-OWN7、A-OWN4 當作並列的各組變化寫出（第 7 節含區間），沒有讀法，句尾「for both」只涵蓋 A-DD、B-DD。這兩項是判讀比較且對照不穩定；因為這裡沒有給讀法，不算違反規則，第 6.1 節的總括句也涵蓋它們。整理稿更新版第 18、248 行的寫法相同。如果版面允許，可以把「for both」改成「for these four comparisons」；不改也可以。
2. `main.tex` 第 2421 行同一句兩次寫 `tables_zh.md`（「except tables_zh.md, in which it found one fault: four cells of the Chinese summary table tables_zh.md printed …」）。可改成「except tables_zh.md, in which four cells were printed from the permuted-label control rows」。只在附錄，不影響頁數判定。
3. 本次提交用的 `complementarity/tools/sync.sh` 最後會嘗試更新 server 上的鏡像（`ssh`）。這是既有的工具行為，與本輪「不連 server」的規則並存時，應由協調者決定是否在查核筆記的提交時略過鏡像步驟。

### 待辦（給狀態檔）

- 修正 major 1（`summary_zh.md` 第 50、240、241 行），然後只需重查 `summary_zh.md` 的這三句與第 5 節表 (e) 欄。
- `docs/poster_from_pptx.pdf` 仍由組員用 PowerPoint 匯出。

## 第三輪

- 查核者：r3_a（獨立查核；沒有參與報告、海報、整理稿或修正的製作）
- 查核對象：HEAD `210862d`（第二輪之後的修正 commit；`git show --stat 210862d` 列出 11 個檔）
- 完成時間：2026-12-22 19:06（台北時間）
- 方法：全部自己重做（本機 tectonic、poppler、python3 標準函式庫；編譯與圖檔只寫到 scratch）。不採信任何文件或 commit 訊息的說法。

### 結論

**未通過：1 項 major、1 項 minor、3 項 nit。** 第二輪的 major（`summary_zh.md` 三處）已解決，第二輪的 nit 2 也已解決。但同一類問題在另一份結果文件還有一處：`docs/experiments/14_gf_learning/README.md` 第 344 行給了 A-OWN4 的讀法「無法區分」，旁邊沒有「對照不穩定」。報告建置、海報、預覽圖、數字產生器、凍結檔案、隱私與連結都沒有問題。

### 第二輪項目的現況

| 第二輪項目 | 現況 | 證據 |
|---|---|---|
| Major 1：`summary_zh.md` 第 50、240、241 行讀法旁沒有註記 | **已解決** | 第 50 行：「兩項的讀法都是無法區分（都加註「對照不穩定」：五組置換中不符合條件的，A-OWN7 有 2 組、A-OWN4 有 3 組）」。第 240 行：A-DD「無法區分（對照不穩定）」，A-OWN7、A-OWN4「兩者都無法區分（都加註「對照不穩定」）」。第 241 行：B-DD「無法區分（對照不穩定）」。我從 `perm_replicates.csv`（kind = contrast，`level_ok` 或 `diff_ok` 為 False 算違反）自己數：A-D10、A-D100、A-DD、A-OWN4、B-D100、B-DD 都是第 1、2、4 組（3 of 5），A-OWN7 是第 1、4 組（2 of 5），B-D25 是 0 of 5；與 `contrasts.csv` 的 `n_reps_violating`、`control_unstable` 相同，也與第 39–46、52、89、181 行的組數相同。這次 diff 只動了這三句。 |
| Nit 1：報告摘要與第 7 節的 A-OWN7、A-OWN4 只列值、沒有讀法 | **照原判定保留** | 沒有改；這兩處沒有讀法用詞，不違反規則。 |
| Nit 2：`main.tex` 附錄 O 一句兩次寫 `tables_zh.md` | **已解決** | `main.tex` 第 2421 行改成「except the Chinese summary table tables_zh.md, in which four cells were printed from the permuted-label control rows」。這是 `210862d` 在 `main.tex` 的唯一改動（`git show 210862d -- docs/report/main.tex`）。 |
| Nit 3：`sync.sh` 會用 `ssh` 更新鏡像 | **照原判定保留** | 工具行為沒有改；本輪的提交照任務要求使用它。 |

### 讀法出現處的逐一檢查（第 2 項）

「處」= 一句、一條或一列給了 8 項判讀比較中任一項的讀法（或讀法的總括）。只提到代號或只列數值、沒有讀法的地方不算。數值、區間與正負號都與 `contrasts.csv` 真實標籤列取整一次的結果比對；報告以我編譯的 PDF 的 `pdftotext` 為準。

| 文件 | 處數 | 問題 |
|---|---|---|
| `docs/report.pdf`（`main.tex`）：摘要、6.1 結果段、表 6 一列、第 7 節 RQ4 答案、Limitations、附錄 O 的 Comparisons 段、表 49 八列、表 53 表註 | 14 | 0（nit 1） |
| `docs/poster.pdf`／`poster.tex`／`poster_content.json`：第 4 題第 3、4 列、答案句；內容檔的 `_rows_note`、兩個 `status` | 3／1／3 | 0 |
| `docs/研究報告整理_更新版.md`：第 18、217、223、225、231、248 行，差異表第 5 列 | 7 | 0 |
| `complementarity/results/gf_learning_v1/README.md` | 0（第 28、230 行只有數值；第 236 行是 `gf25_v1` 的讀法） | 0 |
| `complementarity/results/gf_learning_v1/summary_zh.md`：第 1 行、表第 39–46 行、第 50、52、89、181、240、241、242、246 行 | 18 | 0（nit 2） |
| `complementarity/results/gf_learning_v1/tables_zh.md`：表 2 第 30–37 行 | 8 | 0 |
| `docs/experiments/14_gf_learning/README.md`：第 100–107、318–325、335–342 行三個表，第 344、346、422 行 | 27 | **1（major 1，第 344 行）** |
| `docs/experiments/README.md`：第 479–482 行、第 485 行 | 5 | 0 |
| `docs/experiments/15_four_questions/report_map.md`：第 166、167 行 | 2 | 1（minor 1，第 167 行） |
| `docs/poster/README.md`：第 107、108、123 行 | 3 | 0 |
| `README.md`、`complementarity/README.md`、`docs/archive/README.md` | 0（只有指向結果的連結與設計說明） | 0 |
| `docs/HANDOFF_STATUS.md`：第 7 行、第 48–54 行表、第 56、59、60 行 | 11 | 0 |
| `docs/progress/STATUS.md`：L3（第 61 行）、17:48 紀錄（第 329 行） | 2 | 0 |
| `docs/plan/PLAN_GF_LEARNING.md` 第 13 節 17:12 起：第 217 行（第 218–219 行只有數值） | 1 | 0（nit 3，第 221 行，與讀法無關） |

所有出現的數值、區間、正負號都與 `contrasts.csv` 一致；B-D25 在每一處都沒有註記；A-DD、B-DD 每一處都與兩組各自的變化並列（報告、整理稿、HANDOFF、STATUS、14_gf_learning、summary_zh）；沒有找到「相同」「equal」「the same」用在包含 0 的區間，也沒有效果動詞。GF7 − GF6 的 +4.8 每次都與 −3.3 及置換的 +4.5 一起出現（summary_zh 第 233 行、結果 README 第 236 行、14_gf_learning 第 402 行、整理稿第 18、204、248 行、報告表 50 表註）。

### 建置與檢查

- 報告（在 `docs/report` 執行 tectonic，輸出在 scratch）：rc 0；**49 頁**；0 個 Overfull；log 中 0 個 `undefined`、0 個 Missing character；BibTeX 只有既有的「empty year in dinov3」；文字中 0 個「??」；References 從**第 8 頁**開始。`pdftotext` 與 `pdftotext -layout` 都與 commit 的 `docs/report.pdf` 逐位元相同。與 `23ba339` 的 `docs/report.pdf` 比較字詞序列：唯一的改變是附錄 O 重算那一句（見上表 nit 2）；另一處差異「set / tings」→「settings」只是換行位置不同。
- `make_poster.py --check`：rc 0（「check: passed」，最小字級 26 pt，PPTX 每個 part 等於產生器的輸出）。8 支數字產生器 `--check` 全部 rc 0（gf_learning 2,467、gf 213、rqa 285、rqb 94、v3_report 3,319、v3_progress 1,284、v4d 1,806、v4 342 個巨集）。執行後 `git status --short` 是空的。
- 預覽圖：照 `docs/poster/README.md` 的兩行 `pdftoppm -r 100 …` 從 `docs/poster.pdf` 重畫，`poster_preview_detail_top.png`、`poster_preview_detail_bottom.png` 都與 commit 的檔案逐位元相同（3311 × 2341；兩張合起來涵蓋整頁 4681 px 高，重疊 1 px）；`-r 36` 重畫的 `poster_preview.png` 也逐位元相同。三張圖我都看過，另外以 300 dpi 放大第 4 題右側：沒有重疊、截字；零線在數值標籤處斷開，「+1.0]」「+1.7]」離零線約 1–2 mm，沒有被穿過。`poster.tex` 最小的 `\fontsize` 是 26 pt（37 處）。PNG 只有 IHDR、pHYs、IDAT、IEND 區塊。
- 凍結檔案：`git diff 6e9746a HEAD -- audit/results` 空的；`complementarity/results` 在 `gf_learning_v1/` 以外沒有差異；`18f03eb` 以來 `gf_learning_v1/` 只有 `README.md`、`summary_zh.md`（M）；`gf_learning_eval.py` 與 `40b0de2` 相同；`6e9746a` 以來 `complementarity/scripts`、`src`、`tools`、`audit/scripts`、`audit/src` 的 17 個變動全部是 A。
- 隱私：用 `leak_patterns.txt` 掃 `23ba339..HEAD` 改動的 11 個檔案內容（含 PDF 原始位元組與兩張 PNG）、檔名、`23ba339` 與 `210862d` 的 commit 訊息、我編譯的報告 PDF 文字與 `docs/report.pdf` 的 metadata：0 個命中。
- 連結：`23ba339..HEAD` 改動的 6 個 Markdown 檔共 371 個相對連結（去掉 code fence 與行內程式碼，略過 http、mailto 與錨點，要求目標被 git 追蹤），0 個失效。

### Major

1. **`docs/experiments/14_gf_learning/README.md` 第 344 行，A-OWN4 的讀法旁沒有「對照不穩定」。** 句子是「……也沒有判讀支持 GF4 因此變差（A-OWN4 也是無法區分）。」A-OWN4 有 3 of 5 組違反條件（`contrasts.csv` 的 `control_unstable` = True），規則要求在讀法旁加註。同一節第 339 行的表格有註記，這句沒有；和第二輪 `summary_zh.md` 第 50 行的情形相同。這句自 `c3a696b` 就在，先前幾輪沒有找到。
   - 修正：把「（A-OWN4 也是無法區分）」改成「（A-OWN4 也是無法區分，對照不穩定）」。只改文字，不需要重新評估。

### Minor

1. **`docs/experiments/15_four_questions/report_map.md` 第 167 行**寫摘要、第 7 節答案與 Limitations 的子句是「A-DD、B-DD 無法與 0 區分，限於測過的設定」，沒有提到 `f80b592` 加上的「control unstable across permutation sets」，第 9 節也沒有記這次修改。這是改稿紀錄，報告本身有註記，所以不會誤導結果；但對照表與現在的 `main.tex` 不符，句中的讀法也沒有註記。修正：在第 167 行括號內加「；兩項都加註 control unstable（`f80b592` 補上）」，或在第 9 節加一條紀錄說明 `f80b592` 改了這兩句。

### Nit

1. 報告附錄 O 的 Comparisons 段（PDF 第 45 頁，「The control of set 0 holds for all of them, and all 8 cannot be distinguished from zero.」）是 8 項的總括讀法，註記在表 49 的每一列與兩段之後的「Seeds, subsets and permutation sets」段，不在同一句。可在該句後加「7 of them carry the note control unstable across permutation sets (all but B-D25)」。版面允許時才改。
2. `summary_zh.md` 第 246 行（「不能說」）用 B-DD 的區間舉例說明「無法區分」的意思，沒有附註記；B-DD 的讀法與註記在第 241 行。可在「（B-DD 是 0.0 [-4.8, 4.9]）」加「，對照不穩定」。
3. `PLAN_GF_LEARNING.md` 第 221 行（17:48 紀錄）說 4 格印錯的值「正負號因此相反」，但 B-DD 那一格原本是 1.0 [-5.4, 7.2]、正確值是 0.0 [-4.8, 4.9]，兩者都是正的；只有 B-Δ25、B-Δ100 兩種格子的正負號相反。這是有日期的紀錄，可在第 13 節追加一條更正，不必改原句。

### 待辦（給狀態檔）

- 修正 major 1（`14_gf_learning/README.md` 第 344 行），然後只需重查這一句。
- minor 1 與 nit 1–3 可以一起處理。
- `docs/poster_from_pptx.pdf` 仍由組員用 PowerPoint 匯出。

## 第四輪

- 查核者：r4（獨立查核；沒有參與報告、海報、整理稿、狀態檔或修正的製作）
- 查核對象：HEAD `e7b7614`（第三輪 `346c93f` 之後的修正 commit；`git show --stat e7b7614` 列出 13 個檔），並一起重查第二次狀態檔與壓縮檔核對（以下稱「狀態／壓縮檔核對」：1 major、4 minor、5 nit）
- 完成時間：2026-12-22 19:16（台北時間）
- 方法：全部自己重做（本機 tectonic、poppler、python3 標準函式庫；編譯、圖檔與變異測試只在 scratch 與 `git clone --no-hardlinks` 的複本）。不採信任何文件或 commit 訊息的說法。

### 結論

**通過：0 項 major、1 項 minor、4 項 nit。** 第三輪的 1 項 major、1 項 minor、3 項 nit 都已解決；狀態／壓縮檔核對的 1 項 major、4 項 minor 都已解決，5 項 nit 中 4 項已解決，1 項（伺服器上有沒有 office 程式）我無法查證，不計。我自己的全面掃描沒有找到缺少「對照不穩定」的讀法。新的 minor 是狀態檔一句話把第三輪檢查者說成看過現在的兩張局部放大圖（第三輪看的是重新產生之前的版本）；圖本身我看過，沒有問題。

### 第三輪項目的現況

| 第三輪項目 | 現況 | 證據 |
|---|---|---|
| Major 1：`14_gf_learning/README.md` 第 344 行 A-OWN4 的讀法旁缺註記 | **已解決** | 第 344 行現在是「（A-OWN4 也是無法區分，對照不穩定）」；`git show e7b7614` 在這個檔只改了這一句。A-OWN4 我自己數是 3 of 5（見下面「違反組數」）。 |
| Minor 1：`report_map.md` 第 167 行沒有記 `f80b592` 的註記 | **已解決** | 第 167 行括號內加「`f80b592` 在摘要與 Sec. 7 這兩處補上 control unstable across permutation sets 的註記」。我核對 `main.tex` 第 86 行（摘要）與第 336 行（Sec. 7）確實有這個子句；Limitations（第 342 行）原本就有「permutation controls that were unstable across permutation sets」。 |
| Nit 1：附錄 O 的 Comparisons 段 | **已解決** | `main.tex` 第 2274 行同一句加上「\V{GL-N-UNSTABLE} of them, all but B-D25, carry the note control unstable across permutation sets」。巨集 `GL-N-UNSTABLE` 在 `docs/report/gfl_numbers.tex` 第 2137 行是 7；`contrasts.csv` 真實標籤的 8 項判讀比較中 `control_unstable` = True 的有 7 項（B-D25 以外）。編譯後的 PDF 印出「7 of them, all but B-D25, carry the note …」。 |
| Nit 2：`summary_zh.md` 第 246 行例句 | **已解決** | 「（B-DD 是 0.0 [-4.8, 4.9]，對照不穩定）」。 |
| Nit 3：計畫第 221 行「正負號因此相反」 | **已解決（另有 nit 3）** | 第 242 行追加一條更正，第 221 行原句未改（`git diff 346c93f HEAD -- docs/plan/PLAN_GF_LEARNING.md` 只有新增行，以及第 237 行狀態／壓縮檔核對要求的改寫；第 0–12 節與 `6e9746a` 相同）。更正的數值我核對過：`superseded_tables/tables_zh.md` 與 `tables_zh.md` 只有 4 格不同（第 58、102 行 B-Δ25 1.2 [-3.2, 5.8] → -2.9 [-7.5, 1.7]；第 61 行 B-Δ100 2.2 [-2.8, 7.0] → -2.8 [-6.8, 1.0]；第 63 行 B-DD 1.0 [-5.4, 7.2] → 0.0 [-4.8, 4.9]）。舊值就是 `perm_replicates.csv` 置換第 0 組的 B-D25 +1.21 [-3.19, +5.77]、B-D100 +2.17 [-2.82, +6.98]、B-DD +0.96 [-5.37, +7.20]；新值是 `contrasts.csv` 真實標籤的 -2.86 [-7.46, +1.70]、-2.82 [-6.85, +1.00]、+0.04 [-4.78, +4.92]。所以正負號相反的只有 B-Δ25、B-Δ100，B-DD 兩個值都是正的，更正正確。這條沒有時間戳記（見 nit 3）。 |

### 狀態／壓縮檔核對項目的現況

| 項目 | 現況 | 證據 |
|---|---|---|
| Major：四處指向當時不存在的第三輪 | **已解決** | `HANDOFF_STATUS.md` 第 80 行改成寫第三輪（`346c93f`）的實際內容；第 81 行不再指向第三輪；`STATUS.md` L6（第 64 行）與 `docs/experiments/README.md` 第 497 行改成寫已經發生的事。`346c93f` 確實是 `gfl_swap.md` 第三輪的 commit，內容（確認三處已補好、逐處看過、另找到 `14_gf_learning/README.md` 一項 major）與第三輪一節相符。我檢查了這幾行引用的節與檢查：計畫第 13 節 18:47 起的紀錄、第 5 節第 1 點、第 7 節最後三行、第 9 節都存在。第 81 行「這一次修訂之後沒有再核對」在寫入時是正確的。 |
| Minor 1：「三種 `--check`」 | **已解決** | 第 122 行改為「四個 `--check`（`make_poster.py --check` 與三支數字程式）」；第 7 節程式區塊確實有 4 個 `--check`。我在解壓後的壓縮檔裡跑：`make_poster.py --tex`、`--pptx` rc 0，輸出與 commit 的 `poster.tex`、`poster.pptx` 逐位元相同；`--check` rc 1，與文字相符。 |
| Minor 2：計畫寫成「5 項 minor」 | **已解決** | 計畫第 237 行改為「6 項 minor、3 項 nit」，括號列出的六項與狀態／壓縮檔核對建議的文字相同。 |
| Minor 3：沒有說匯出檔要先 commit | **已解決** | `HANDOFF_STATUS.md` 第 5 節第 1 點（第 87 行）與第 10 節第 1 點都寫了先 commit 再重建；程式會印提醒（下面測試 D）。 |
| Minor 4：清單有缺時仍寫出壓縮檔 | **已解決** | 測試 A：在 scratch 複本 `git rm` 並 commit `complementarity/tools/fetch_gf_learning.sh` 後執行，rc 1，印出「entry of the fixed list matched nothing」與「no zip written」，沒有寫出壓縮檔；先放一個壓縮檔再執行，該檔的 sha256 不變。加 `--force`：寫出壓縮檔（rc 仍為 1，與 docstring 相符），`BUNDLE_CONTENTS.txt` 第 13–14 行寫「Built with --force although the fixed list or a link is incomplete: entry matched nothing: …」。 |
| Nit 1：伺服器上有沒有 office 程式 | **無法查證，不計** | 第 87 行現在寫「四台 GPU 伺服器也都沒有可用的（12/22 19:15 查過）」。我不能連 server，無法查證。附帶一提：寫這句的 commit `e7b7614` 的 author / committer 時間都是 19:10:15，早於句中的 19:15；計畫 19:08 那條沒有寫時間。請協調者確認實際查的時間。 |
| Nit 2：PowerPoint 檢查清單 | **已解決** | 第 87 行加了 (e) 直式與圖表位置、(f) 可直接編輯。 |
| Nit 3：兩張局部放大圖只重疊 1 px | **已解決** | 指令改為 `-H 2400`，下半從 `-y 2281` 開始，兩張重疊 119 列（2281–2399）。我照 `docs/poster/README.md` 的指令重新產生，兩張都與 commit 的檔案逐位元相同（3311 × 2400）；`-r 36` 的整頁預覽也相同。我以 100 dpi 把整頁畫成 3312 × 4682，逐列看接縫：上半的下緣（第 2399 列）前後 2390–2400 列全白；下半的上緣（第 2281 列）切到的一段在 2222–2324 列，整段都在上半裡面（是「column: ActProbe seed mean minus lookup」那一行與右側軸標題）。兩張圖我都看過：沒有重疊、沒有只被截一半而在另一張也不完整的字。整頁最後一欄與最後一列是白的，沒有遺漏內容。 |
| Nit 4：壓縮檔裡有 3 個連結不能解析 | **已解決** | 第 165 行加了例外說明；`BUNDLE_CONTENTS.txt` 第 13–16 行確實列出 `docs/experiments/README.md` 的 3 個連結。 |
| Nit 5：`--allow-dirty` 加刪除的檔會 traceback | **已解決（另有 nit 4）** | 測試 C：刪掉 `docs/poster_preview.png` 後 `--allow-dirty`：沒有 traceback，印出「tracked but deleted in the working tree, left out」；因為三份文件連到它，rc 1 且不寫出壓縮檔；加 `--force` 後寫出，清單有「Tracked but deleted in the working tree, left out: docs/poster_preview.png」。 |

### 我自己的全面掃描（第 2 項）

方法：程式列出所有 git 追蹤的 `*.md`、`*.tex`（排除 `docs/experiments/05_audit/`、`docs/archive/`；非 ASCII 檔名也列入），找出含讀法用詞（無法區分、無法確認差異、無法與零區分、無法與 0 區分、cannot be distinguished）的行；表格以一列為單位，其餘以句（。；或英文句點、分號）為單位；再要求同一單位裡有 8 項比較代號之一（含 A-Δ10 等寫法）、8 項的真實標籤區間之一（ASCII 或全形減號、可有 +），或兩個實驗的字詞（訓練輪次、資料量、新實驗、training length、data amount、patience、gf_learning 等）。共 123 處，逐一判斷。另外對 `main.tex` 所有含 distinguish 的句子人工讀過（因為區間是巨集），也看了海報的答案句。

| 文件 | 處數 | 需要註記而缺少 |
|---|---|---|
| `complementarity/results/gf_learning_v1/summary_zh.md` | 18 | 0 |
| `complementarity/results/gf_learning_v1/tables_zh.md` | 8 | 0 |
| `complementarity/results/gf_learning_v1/superseded_tables/tables_zh.md` | 8 | 0（保留的舊檔） |
| `complementarity/results/gf_learning_v1/README.md` | 1 | 0（第 236 行是 `gf25_v1` 的 C2） |
| `docs/experiments/14_gf_learning/README.md` | 20 | 0 |
| `docs/研究報告整理_更新版.md` | 10 | 0 |
| `docs/report/main.tex` | 9 | 0 |
| `docs/report/gfl_numbers.tex`、`docs/poster/gfl_numbers.tex` | 8、8 | 0（巨集註解；B-D25 寫 no note，其餘 7 項有 note） |
| `docs/HANDOFF_STATUS.md` | 8 | 0 |
| `docs/progress/STATUS.md` | 6 | 0 |
| `docs/experiments/README.md` | 6 | 0 |
| `docs/poster/README.md` | 3 | 0 |
| `docs/experiments/15_four_questions/report_map.md` | 2 | 0 |
| 其他（`gated_fusion` 結果、`13_gated_fusion`、`PLAN_GATED_FUSION`、`ledger_B`） | 7 | 0（都是 `gf25_v1` 的 C2 -3.3 [-7.3, 0.6]，與 A-D10 同值但不是本 run 的比較） |

沒有註記的 37 處全部屬於三類：B-D25（0 of 5，不需要）；`gf25_v1` 的 C2（不是 `gf_learning_v1`）；或註記就在同一句分號之後（`summary_zh.md` 第 50、89 行，整理稿第 217、223 行，`report_map.md` 第 166、167 行）。A-DD、B-DD 每一處都與兩組各自的變化並列。沒有「相同」「equal」「the same」用在包含 0 的區間，沒有效果動詞。

違反組數：我只用 `perm_replicates.csv` 的 level 列（區間下界 ≤ 0.5）與 contrast 列的區間（是否含 0）自己重算水準與差值條件（每項比較用到的置換模型組依計畫第 5 節）：與檔內 `level_ok`、`diff_ok` 0 處不一致；置換第 0 組 8 項都成立；違反組數 A-D10、A-D100、A-DD、A-OWN4、B-D100、B-DD 都是第 1、2、4 組（3 of 5），A-OWN7 是第 1、4 組（2 of 5），B-D25 是 0；與 `contrasts.csv` 的 `n_reps_violating`、`control_unstable` 相同。

### 建置與檢查

- 報告（在 `docs/report` 執行 tectonic，輸出在 scratch）：rc 0；**49 頁**；0 個 Overfull；log 中 0 個 `undefined`、0 個 Missing character；文字中 0 個「??」；References 從**第 8 頁**開始。`pdftotext` 與 `pdftotext -layout` 都與 commit 的 `docs/report.pdf` 逐位元相同。與 `346c93f` 的 `docs/report.pdf` 比較字詞多重集合：只多了附錄 O 的子句「zero; 7 of them, all but B-D25, carry the note control unstable across permutation sets.」（取代「zero.」），另一處「reposi- tory」→「repository」與幾段在浮動物件前後換位，只是排版。
- `make_poster.py --check`：rc 0（215 字、最小 26 pt、246 個元件、PPTX 每個 part 等於產生器輸出）。8 支數字產生器 `--check` 全部 rc 0（gf_learning 2,467、gf 213、rqa 285、rqb 94、v3_report 3,319、v3_progress 1,284、v4d 1,806、v4 342 個巨集）。執行後 `git status --short` 是空的。
- 第 7 節程式區塊整段當成一個 script，在 scratch 複本以 `bash -x` 執行（PATH 裡的 `tectonic` 指向本機執行檔）：rc 1，只有最後三行因為沒有 `docs/poster_from_pptx.pdf` 失敗（與註解相符）；其餘每一行都成功；`poster.tex`、`poster.pptx`、三張預覽圖與 commit 逐位元相同；`report.pdf`、`poster.pdf` 的位元組因建置時間不同而改變，但文字與 commit 的相同；留下未追蹤的 `docs/report/main.pdf`、`docs/poster/poster.pdf`（文中已提醒）。
- 壓縮檔：從 repo 以 `--out` 建兩次，兩份與 `complementarity/local/bundle/actprobe_submission.zip` 逐位元相同（13,688,371 bytes，293 個項目＝292 個檔＋`BUNDLE_CONTENTS.txt`）。解壓後 292 個檔都與 `git cat-file` 的 HEAD blob 相同，兩張局部放大圖都在。在解壓的目錄單獨編譯：報告 rc 0、49 頁、0 Overfull，文字與壓縮檔內的 `docs/report.pdf` 相同；海報 rc 0、1 頁 2383.94 × 3370.39 pt，文字與壓縮檔內的 `docs/poster.pdf` 相同。測試 B（未 commit 的修改）rc 2、不寫檔；`--allow-dirty` rc 0，清單第 2 行註明。測試 D（沒有匯出檔）rc 0，只印一行「optional entry matched nothing (not committed yet?): docs/poster_from_pptx*」。測試 E（在複本 commit 一個 `docs/poster_from_pptx.pdf`）：rc 0，檔案在壓縮檔裡，沒有提醒。
- 凍結檔案：`git diff 6e9746a HEAD -- audit/results` 空的；`complementarity/results` 在 `gf_learning_v1/` 以外 0 個差異；`18f03eb` 以來 `gf_learning_v1/` 只有 `README.md`、`summary_zh.md`（M）；`gf_learning_eval.py` 與 `40b0de2` 相同；`6e9746a` 以來 `complementarity/scripts`、`src`、`tools`、`audit/scripts`、`audit/src` 的 17 個變動全部是 A。
- 隱私：用 `leak_patterns.txt` 掃 `346c93f..HEAD` 改動的 13 個檔案內容（含 PDF 與 PNG 原始位元組）、檔名、`e7b7614` 的 commit 訊息、`docs/report.pdf` 的文字與 metadata；壓縮檔內所有檔案的內容與名稱、45 個 PDF 的文字與 metadata、`.gz` 解壓內容、PPTX 各 part：0 個命中。
- 連結：`346c93f..HEAD` 改動的 Markdown 檔共 415 個相對連結（去掉 code fence 與行內程式碼，略過 http、mailto 與錨點，要求目標被 git 追蹤），0 個失效。

### Minor

1. **`docs/HANDOFF_STATUS.md` 第 17 行**（預覽那一列）寫「兩張放大圖中間重疊一小段；我與第三輪的檢查者都看過，沒有重疊、被截掉或被線穿過的字」。第三輪（`346c93f`）看的是 `210862d` 的舊版（3311 × 2341，重疊 1 px）；現在的兩張是 `e7b7614` 重新產生的，第三輪沒有看過。圖本身沒有問題（我看過，見上），所以不影響結果，但這句對「誰檢查過什麼」的說法不正確。修正：改成「兩張放大圖中間重疊約 120 px（19:08 重新產生）；我與第四輪的檢查者都看過現在的版本，沒有重疊、被截掉或被線穿過的字」。

### Nit

1. 第二次狀態檔核對把第一次的 major 3（把換稿後的檢查寫成已全部通過）記為「部分解決」，剩下的部分就是它新找到的那項 major；第一次的 nit 6（伺服器）當時記為未解決。但 `HANDOFF_STATUS.md` 第 81 行寫「第二次確認都已改掉」，計畫第 241 行寫「第一次的 4 項 major、11 項 minor 都已解決」，`STATUS.md` 第 332 行寫「確認先前的問題都已改掉」。因為新 major 就在同一句交代，不會誤導結果。可把計畫第 241 行改成「第一次的 4 項 major 中 3 項已解決，第 4 項（把換稿後的檢查寫成已通過）只解決一部分，剩下的就是下面這項新的 major；11 項 minor 都已解決」，第 81 行改成「第二次確認大多已改掉」。
2. 報告第 6.1 節（`main.tex` 第 319 行）第一句是 8 項的總括讀法「all of them cannot be distinguished from zero」，註記在同一段後面的「The note … applies to 7 of the 8 comparisons」。先前三輪都接受這是總括句；附錄 O 現在已把註記放進同一句，兩處寫法不一致。正文頁數已滿，不改也可以。
3. 計畫第 242 行的更正沒有時間戳記（第 13 節其他每一條都以日期時間開頭）。修正：「- 2026-12-22 19:08：更正 17:48 那一條的一句話：……」。
4. `make_bundle.py` 第 172、234 行對連結目標印「missing in the repository」；當目標是被追蹤、只是在工作目錄被刪掉的檔（`--allow-dirty`），這個說法不精確。可改成 `missing (not tracked, or deleted in the working tree)`。

### 待辦（給狀態檔）

- 修正 minor 1（`HANDOFF_STATUS.md` 第 17 行），nit 1–4 可一起處理；都只是文字，不需要重新評估或重建報告。
- `docs/poster_from_pptx.pdf` 仍由組員用 PowerPoint 匯出；匯出後依第 5 節第 1 點 commit 再重建壓縮檔。
