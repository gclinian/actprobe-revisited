# A0 海報（v5，四個研究問題）

建立時間：2026-12-22 14:09（台北時間）。2026-12-22 18:30 起，通過查核的草稿 v5 已換到交付路徑：LaTeX 版 `poster.tex` → [`docs/poster.pdf`](../poster.pdf)（預覽 [`docs/poster_preview.png`](../poster_preview.png)），PowerPoint 版 [`docs/poster.pptx`](../poster.pptx)。內容沒有改動；原本的 `poster_v5.tex`、`poster_v5.pptx`、`poster_v5_preview.png` 已刪除（在 git 歷史裡）。舊版（Gated Fusion 補充實驗結束時）的海報 PDF 封存在 [`docs/archive/poster_gf_6242152.pdf`](../archive/poster_gf_6242152.pdf)，舊的 `poster.tex` 在 commit `6242152`。

## 檔案

| 檔案 | 內容 |
|---|---|
| `poster_content.json` | 唯一的內容來源：全部英文文案、每張圖的數值（未四捨五入）、95% 區間、配對數與場景數，以及每個數字的出處（結果表路徑、篩選列的鍵、欄位，有報告巨集時另記巨集 id）。`meta` 區塊放尺寸、顏色、字型與字級規則。 |
| `../../complementarity/scripts/make_poster.py` | 產生器（只用 Python 標準函式庫）。`layout()` 把內容檔轉成一串以毫米為單位的基本圖形（文字框、矩形、線、標記），各自帶區塊名稱；LaTeX 輸出只是把這串圖形翻譯成 TikZ。 |
| `poster.tex` | 由產生器寫出的 LaTeX 版（`make_poster.py --tex` 的預設輸出）：一個 TikZ 圖、單位毫米，每個圖形一行並附註解名稱，可以手改後直接編譯。 |
| `../poster.pdf`、`../poster_preview.png` | 交付用的 PDF（由 `poster.tex` 編譯）與整頁預覽（36 dpi）。 |
| `../poster_preview_detail_top.png`、`../poster_preview_detail_bottom.png` | 局部放大圖（100 dpi，上半與下半，中間重疊約 120 px，免得剛好切在一行字上），用來檢查重疊、截字與過小的字。PowerPoint 版的預覽要等匯出 PDF 之後才能做。 |
| `../poster.pptx` | 由產生器寫出的 PowerPoint 版（`make_poster.py --pptx` 的預設輸出）：單張 841 × 1189 mm 投影片，內容與版面和 `poster.tex` 來自同一串基本圖形（說明見下面「PowerPoint 版」）。 |
| `fonts/` | 作者姓名用的 Noto Sans CJK TC 子集字型（說明見 `fonts/README.md`）。 |

## 重建

在 repo 根目錄：

```bash
python3 -B complementarity/scripts/make_poster.py --check                       # 查核（見下）
python3 -B complementarity/scripts/make_poster.py --tex                         # 寫出 docs/poster/poster.tex
export TECTONIC_CACHE_DIR=complementarity/local/tex/cache
complementarity/local/tex/bin/tectonic -X compile --keep-logs --outdir <暫存目錄> docs/poster/poster.tex
cp <暫存目錄>/poster.pdf docs/poster.pdf
pdftoppm -r 36 -png -singlefile docs/poster.pdf docs/poster_preview
pdftoppm -r 100 -x 0 -y 0    -W 3311 -H 2400 -png -singlefile docs/poster.pdf docs/poster_preview_detail_top
pdftoppm -r 100 -x 0 -y 2281 -W 3311 -H 2400 -png -singlefile docs/poster.pdf docs/poster_preview_detail_bottom
```

編譯的中間產物（log 等）不要寫進 `docs/`，只複製 PDF。輸出應為單頁、2383.94 × 3370.39 pt（A0 直式）。

PowerPoint 版：

```bash
python3 -B complementarity/scripts/make_poster.py --pptx                        # 寫出 docs/poster.pptx
python3 -B complementarity/scripts/make_poster.py --verify-pptx 某個檔案.pptx   # 只做結構查核，可查任何路徑的檔案
```

`--check` 會：(1) 從結果表重新讀出每個有出處的數字，與內容檔逐位比對（含區間端點、配對數、場景數），有報告巨集的再比對 `docs/report/*_numbers.tex`（含 `qa_numbers.tex`、`qb_numbers.tex`、`gfl_numbers.tex`）印出的字串；出處是 JSON 檔（例如 `plan.json`）時依 `json_path` 讀值；derived 數字（差值、第 k 小、計數、加總）也比對巨集；(2) 文案中的手打數字：每個文案字串去掉 `{n:ID}` 和 `meta.literal_numbers` 列出的名稱／定義後，若還有阿拉伯數字或數字英文字（one、four、five…），就不通過；(3) 計算英文正文字數（目標 160–220）；(4) 檢查每個文字框的字級不低於 26 pt，且在各角色的字級範圍內；(5) 以 Helvetica 字寬估計每個文字框的行數是否放得下、文字框之間是否重疊、結論帶的文字是否超出色帶；(6) 所有圖形都在頁面內；(7) 在記憶體裡產生 PowerPoint 套件並做結構查核（見下面「PowerPoint 版」），repo 裡的 `docs/poster.pptx` 必須與它逐部件相同。任一項不通過就以狀態碼 1 結束。`--dump-layout OUT.json` 輸出基本圖形清單（`--tex` 與 `--pptx` 用的就是這一串）；圖表上的數值標籤與直接標籤下面各有一個白色矩形（名稱 `…_bg`），畫在格線與參考線之後，線不會穿過文字。

## PowerPoint 版（`docs/poster.pptx`）

2026-12-22 15:02（台北時間）加入；2026-12-22 15:16 依獨立查核（`docs/experiments/05_audit/rq4_poster_pptx.md`）修正：連續空格與撇號改成和 TeX 排出的一樣、結構查核加上必要 relationship 與屬性值的檢查、新增 `--verify-pptx`。

**怎麼寫出來的。** 本機沒有 PowerPoint、LibreOffice 或 python-pptx，也不下載安裝，所以 `make_poster.py --pptx` 只用 Python 標準函式庫（`zipfile` 與字串）直接寫出 Office Open XML 套件，沒有用任何 office 程式庫或範本。投影片內容來自和 `--tex` 相同的基本圖形清單，renderer 裡沒有手打的文字或數字。重新產生的檔案每次都一樣（zip 內的時間固定）；`--check` 會比對 repo 裡的 `docs/poster.pptx` 與產生器的輸出，兩者不同就不通過，所以改了內容檔之後要重跑 `--pptx`。

**套件內容。** `[Content_Types].xml`、`_rels/.rels`、`docProps/core.xml`（只有標題，沒有作者欄、路徑或時間）、`docProps/app.xml`、`ppt/presentation.xml`（投影片 30,276,000 × 42,804,000 EMU）、`ppt/_rels/presentation.xml.rels`、`ppt/presProps.xml`、`ppt/viewProps.xml`、`ppt/tableStyles.xml`、`ppt/theme/theme1.xml`（色彩配置用海報的顏色，字型配置為 Arial）、一個空白母片與一個空白版面配置（各帶 rels）、`ppt/slides/slide1.xml` 與它的 rels。沒有圖片、內嵌物件或巨集。

**圖形對應。**
- 文字框：每個 `text` 一個文字框（無填色、無框線、內距 0、不自動調整大小），位置與大小等於版面的框。行距設為固定值，等於 LaTeX 的 baselineskip，換行與 LaTeX 版應該接近。`**粗體**`、`==酒紅粗體==` 拆成獨立的 run；`π_{0.5}` 的下標是基線下移的 run（`baseline=-25000`），π 本身用斜體（和 TeX 的數學斜體一致）。
- 空格與引號：TeX 會把連續空格合成一個、去掉行首行尾的空格，並把 `'` 排成 ’（fontspec 的 Ligatures=TeX，`--` 也會變成 –）。PowerPoint 不會，所以 renderer 在寫入前做同樣的處理（`pptx_typeset()`）：題條「01 Task difficulty」與 footer 中間點兩側都只有一個空格，`task's`、`detector's`、`authors'` 的撇號是 ’。內容檔與 LaTeX 檔不變。
- 字級：LaTeX 用 TeX point（1/72.27 吋），PowerPoint 用 1/72 吋，所以產生器乘上 72/72.27，保持實體大小相同。因此 PowerPoint 裡看到的數字比內容檔小約 0.4%：96 pt 的標題顯示 95.64 pt，26 pt 的圖註顯示 25.9 pt。這不是字級低於 26 pt 的下限。
- 矩形：`rect` → 矩形；有圓角的用圓角矩形（`roundRect`，調整值換算成同樣的圓角半徑）。
- 線：兩點的線 → 直線接點（connector），右到左或下到上的線用 flipH / flipV；虛線用自訂虛線（3 mm 實、2 mm 空，同 TikZ）。方法帶裡的五條三點折線（`method/run0`…`run4`）各是一個開放的手繪多邊形（freeform），箭頭在終點。
- 標記：圓、方塊、三角形、菱形用 PowerPoint 的內建圖形，尺寸與 TikZ 版相同，實心標記有 0.6 mm 白邊；叉號是兩條短線組成的群組。RQ1 的「Task lookup」空心方塊**沒有填白**，只有外框，和 LaTeX 版一樣：π0 那一列的兩個標記幾乎重疊，填白會把底下的 ActProbe 圓點蓋掉。
- 群組：每個區塊一個群組（`header`、`method`、`rq1`…`rq4`、`conclusion`、`footer`），圖表與各列再分子群組（例如 `rq2/chart/row0`）；群組不縮放子物件。每個物件的名稱就是基本圖形的名稱（例如 `rq2/key_number`），在「選取範圍」窗格裡可以照名稱找到。共 275 個具名物件：159 個 `p:sp`（108 個文字框、22 個矩形、24 個標記、5 條折線）、91 條直線接點（83 條線加 4 個叉號各兩條）、25 個群組（21 個區塊群組加 4 個叉號）。（2026-12-22 17:44 第 4 題加兩列之後；之前是 257 個。）

**字型。** 拉丁字母用 Arial（與 LaTeX 版的 TeX Gyre Heros 字寬相同）；作者姓名的中文 run 標成 zh-TW，東亞字型設為 Noto Sans CJK TC。海報上的非 ASCII 字元：中間點 ·、乘號 ×、en dash –、減號 −、左右箭頭 ← →、½、π、右單引號 ’，都在 Arial 的 WGL4 字集內，直接用 Arial 顯示，沒有用特殊符號字型；中文只有九個姓名字。
- 電腦上沒有 Arial（一般 Windows 與 macOS 都有）：PowerPoint 會換成系統的無襯線字型，LibreOffice 通常換成字寬相同的 Liberation Sans。
- 電腦上沒有 Noto Sans CJK TC：PowerPoint 會用系統的繁體中文字型代替，實際用哪一個看系統（Windows 多為微軟正黑體或新細明體，macOS 多為蘋方）。字形會和 LaTeX 版不同，作者那一行的寬度也可能改變，**開檔後請看一下作者那一行**（有沒有缺字、是否仍置中在一行內）。想和 LaTeX 版一致，可以先安裝 Noto Sans CJK TC（SIL OFL）。

**已經用程式確認的事（`--check`，沒有用 office 程式）。**
- zip 能打開，每個 XML 部件都是 well-formed、UTF-8、宣告 `standalone="yes"`；每個部件都有自己的 content type；每個 relationship 的目標都存在、每個部件都由 relationship 連到；XML 裡的 `r:id` 都有對應的 relationship，`sldMasterId`／`sldId`／`sldLayoutId` 的 `r:id` 指到正確類型的 relationship。
- 必要的 relationship（`REQUIRED_RELS`，依部件的 content type）：套件恰有一個 officeDocument；presentation 至少一個 slideMaster、恰一個 theme、至少一個 slide；slideMaster 恰一個 theme、至少一個 slideLayout；slideLayout 恰一個 slideMaster；slide 恰一個 slideLayout。這項不依賴「與產生器輸出相同」的比對，所以 renderer 日後漏寫其中一條也會被抓到。
- 屬性值（`OOXML_VALUES`，所有部件，含母片、版面配置與 theme）：顏色是 6 位大寫十六進位、`sz` 在 100–400000、`spcPts` 在 0–158400、`prst`／`algn`／`anchor`／`cap`／箭頭種類與大小／`schemeClr`／`clrMap` 只能是列舉值、座標與寬高是整數（寬高非負）、`sldSz` 在 914400–51206400、母片與版面配置 id ≥ 2^31。
- 投影片文字不含連續空格、行首行尾空格、直引號 `'`／`` ` `` 或 `--`（直接查投影片上的字，不經過 `pptx_typeset()`）。
- 投影片大小是 30,276,000 × 42,804,000 EMU。
- 每個元素的子元素順序符合程式裡的順序表 `OOXML_ORDER`（依 ECMA-376 的 schema 序列寫成），沒有出現表外的元素或屬性，所以沒有圖片（`p:pic`）或物件（`p:graphicFrame`）。
- 版面的 246 個基本圖形（加列之前 230 個）在投影片上各出現一次、順序（前後疊放）相同；位置與大小誤差在 1 EMU 以內；文字框的字級、行距、粗體、顏色、對齊、下標、字型與文字都和基本圖形一致；物件 id 不重複；群組範圍等於子物件範圍、不縮放；沒有物件超出投影片。
- 用 27 種故意改壞的檔案（例如調換子元素順序、改字級、刪物件、拿掉 content type、改投影片大小）測過，`--check` 全部抓到。查核後另用 `--verify-pptx`（只做結構查核，不和產生器輸出比對）測了 18 種：刪 slide→slideLayout、slideLayout→slideMaster、slideMaster→theme、presentation→theme、套件→officeDocument 的 relationship，slide 多一條 slideLayout，`sldId` 指到 theme，題條改回兩個空格，撇號改回 `'`，`sz=99`，`prst="elipse"`，顏色 `980D2G`，母片的 `schemeClr` 與 `defRPr sz`、theme 的小寫顏色、`sldMasterId` 太小、箭頭 `len="xl"`、`clrMap` 錯值，全部抓到；直接改 renderer 讓它漏寫 slide 的 rels，結構查核也抓到。
- 另用暫存的小程式把 `slide1.xml` 畫成 PDF（不經過版面程式，直接讀 XML），和 LaTeX 版的整頁與局部放大圖並排比對：各區塊、位置、圖表與文字都對得上，沒有缺物件，沒有物件超出頁面。這張圖是 TeX 排的字，不代表 PowerPoint 的實際換行。

**還要在 PowerPoint 裡確認的事（本機無法驗證）。**
1. 開檔時沒有出現「PowerPoint 發現內容有問題，要修復嗎」之類的提示。若出現，請記下訊息，不要按修復後直接存檔蓋掉。
2. 每個文字框的換行與 LaTeX 版相同、沒有字超出框（PowerPoint 與 TeX 的字距與斷行規則不完全一樣；固定行距下第一行基線的位置也可能差 1–2 mm）。特別看標題、題條、RQ1 與 RQ4 的列名、結論帶。
3. 下標（π0、π0.5）、箭頭與減號顯示正常；作者那一行（見上面字型）。方法帶五條折線的箭頭大小（PowerPoint 的 `stealth lg` 約為線寬的 5 倍，TikZ 是 3.5 × 3 mm）與轉角接合，可能和 LaTeX 版略有不同。
4. 匯出 PDF：檔案 > 匯出 > 建立 PDF/XPS（Mac：檔案 > 匯出，格式選 PDF），存成 `docs/poster_from_pptx.pdf`。確認只有一頁、A0 直式（約 2384 × 3370 pt），再和 `docs/poster.pdf`（由 `poster.tex` 編出）比對。
5. 若需要舊式 `.ppt`，另存後要重新檢查，不能只改副檔名。

## 如何修改內容

- 文案直接改 `poster_content.json`，再跑上面的指令。行內標記：`**粗體**`、`==酒紅粗體==`、`π_{0.5}`（下標）、`{n:ID}`（數字 ID 的顯示值）、`{n:ID:ci}`（區間）、`{n:ID:np}`、`{n:ID:ns}`（配對數、場景數）。文案裡不要直接打數字（包括設計常數，例如第 130／250 步）：先在 `numbers` 建一項並寫出處。
- 數字一律放在 `numbers` 區塊：`value` 存結果表中未四捨五入的原值，`scale` 是顯示時乘上的倍數，產生器只四捨五入一次（half to even，與 `v3_report_numbers.py` 相同）。差值、第 k 小、計數與加總用 `derived` 從未四捨五入的值計算，不從顯示值相減。對某張圖所有列的運算用 `of_rows: [panel, 欄位]`，集合由圖的列自動決定，不能手選。
- RQ4 圖的列是資料：在 `panels[3].figure.rows` 加一列（並在 `numbers` 加上它的數字與出處）即可，最多 `max_rows`（4）列，不必改版面。已用 4 列試排並通過查核（兩行的列註會很靠近下一列的列名，加列時請目視確認）。2026-12-22 17:44 起已是 4 列（見下表）；為了讓列與列之間留出空隙，第 4 題的問句刪去 camera 一字、排成一行。
- 字放不下時先刪句子，不要把字級降到規則以下（`--check` 會擋）。

## 海報上的數字與出處

AUROC 一律 × 100；區間為 95%。所有列都由 `--check` 對結果表與報告巨集比對（2026-12-22 14:26 修訂，依獨立查核 `docs/experiments/05_audit/rq4_poster.md`）。

| 位置 | 顯示 | 出處（檔案；列；欄） | 報告巨集 |
|---|---|---|---|
| 01 ActProbe（π0 / OpenVLA / GR00T / π0.5 單階段 / 多階段） | 83.3 / 75.1 / 83.4 / 76.6 / 76.8 | `audit/results/review_tables/T1_cells.csv`；benchmark=各設定, protocol=seen, metric=PAPER, window=cohort；`full_mean`（三個種子平均） | QA-RQ1-*-ACTPROBE |
| 01 查表法 | 83.4 / 69.4 / 80.2 / 75.0 / 73.2 | `audit/results/audit_CV/bootstrap.csv`；protocol=seen, metric=PAPER, seedset=ens, kind=single, detector=task_prior；`point` | QA-RQ1-*-LOOKUP |
| 01 ActProbe − 查表 | −0.2 / +5.8 / +3.2 / +1.6 / +3.6 | 由上兩列未四捨五入的值相減（種子平均，沒有區間；海報註記已寫明） | QA-RQ1-*-GAP |
| 01 關鍵數字 | 3.6 | 五個設定 \|差\| 中第 4 小者（`kth_smallest_abs`，k = 4，集合 = 圖的全部列） | QA-RQ1-LOOKUP-GAPMAX4 |
| 01 「4 of 5」 | 4 / 5 | \|差\| ≤ 上列未四捨五入值的設定數（`count_abs_le`）／圖的列數（`count`） | QA-RQ1-LOOKUP-NWITHIN / QA-RQ1-N-SEEN |
| 02 不同場景 | 71.0 [67.0, 74.6]，137,592 對 | `docs/experiments/15_four_questions/data/rqa_scene_decomp.csv`（`results/rep_decomp/decomp_smolvla.csv` 的追蹤副本，每列附 sha256）；smolvla, stac_single, deterministic, q=0.25, contrast=c；`auroc`、`init_lo`、`init_hi`、`n_pairs`（並與 `reviewer_compare.csv` 的 between scenes 交叉比對） | QA-RQ2-STAC-C-13 |
| 02 相同場景 | 60.7 [56.1, 65.0]，1,190 對、188 場景 | `audit/results/final_1223_v3/progress/progress_table.csv`；id=PG-b-c13-STAC-ALL；`value`、`lo95`、`hi95`（並與 reviewer_compare.csv 的 inside one scene 交叉比對） | PG-b-c13-STAC-ALL |
| 02 關鍵數字 | −10.3 [−15.6, −5.2]（相同 − 不同） | `rqa_scene_decomp.csv`；同上, contrast=b-c；`auroc`、`init_lo`、`init_hi`（與 `reviewer_compare.csv` 的 between - within 取負號交叉比對） | QA-RQ2-STAC-BMC-13 |
| 03 總路程 / 近期移動 / ActProbe | 53.7 [47.3, 60.5] / 64.7 [58.6, 71.1] / 59.1 [54.7, 63.6]，408 對、110 場景 | `progress_table.csv`；id=PG-b-c25-MOTION-NEAR / PG-b-c25-MOTIONL5-NEAR / PG-b-c25-ACTPROBE-NEAR | 同 id |
| 03 近期移動的定義 | last 5 call intervals | `progress_table.csv`；id=PG-b-c25-MOTIONL5-NEAR；`inputs` 欄的 `m_last5`（正則取出 5；定義見 main.tex「the last five call intervals」） | 無（定義） |
| 04 M7 − M4（第 250 步） | −3.1 [−7.7, +1.3]，815 對 | `complementarity/results/09_phase2_summary/official_table.csv`；id=A-25-wi-M7mM4；`point`、`lo95`、`hi95` | P2:A-25-wi-M7mM4 |
| 04 GF7 − GF4（第 250 步） | −3.3 [−7.3, +0.6]，815 對 | `complementarity/results/gated_fusion/contrasts.csv`；id=C2, labels=true；`estimate`、`ci_lo`、`ci_hi` | GF-C2-TRUE |
| 04 GF7 − GF4, long training（第 250 步） | −2.8 [−6.8, +1.0]，815 對 | `complementarity/results/gf_learning_v1/contrasts.csv`；id=A-D100, labels=true（規則 A100：100 輪內 validation BCE 最低的權重，100% 訓練場景）；`estimate`、`ci_lo`、`ci_hi`、`n_pairs`、`n_cells`。判讀比較；置換第 0 組對照成立；讀法「無法區分」；對照不穩定（5 組中 3 組不符） | GL-A-D100 |
| 04 GF7 − GF4, fewer scenes（第 250 步） | −2.9 [−7.5, +1.7]，815 對 | 同上檔；id=B-D25, labels=true（規則 A100，25% 訓練場景、子集 1）；同上欄。判讀比較；置換第 0 組對照成立；讀法「無法區分」；沒有對照不穩定的註記（0 / 5） | GL-B-D25 |
| 04 列註「100 epochs」 | 100 | `complementarity/results/gf_learning_v1/plan.json`；`settings.max_epochs`（設計常數） | GL-N-EPOCHS |
| 04 列註「25 %」 | 25 | `contrasts.csv`；id=B-D25, labels=true；`contrast` 欄的「25 %」（正則 `(\d+) %`；設計常數） | 無 |
| 限制句「100 epochs」「25–100 %」 | 100、25、100 | `gl_epochs`（`plan.json` 的 `settings.max_epochs`）；`gl_pct_low`（同上列）；`gl_pct_high`：`contrasts.csv`；id=B-D100, labels=true；`contrast` 欄的「100 %」（正則；設計常數） | GL-N-EPOCHS／無／無 |
| 切點（第 130 步、第 250 步） | 130 / 250 | `audit/results/rep/A4_matched_pairs.csv`；detector=stac_single, window=q=0.25／q=0.50, fail_type=ALL, pairs=E；`cut_steps` | QA-CUT-EARLY-STEPS / QA-CUT-MID-STEPS |
| 方法帶資料範圍 | 500 場景、2,750 次、902 次失敗 | `audit/results/rep/A1_icc.csv`；task=pooled；`n_inits`、`n_episodes`、`n_fail` | QA-N-SCENES-E / QA-N-RUNS-E / QA-N-FAIL-E |
| 方法帶中段配對 | 815 對、151 場景 | `progress_table.csv`；id=PG-b-c25-ALL-NPAIRS / PG-b-c25-ALL-NSCENES | 同 id |
| 方法帶摩卡壺例子 | 50 場景 × 5 次：9 全成功、12 全失敗、29 有成有敗 | `audit/results/rep/A1_k_distribution.csv`；scope=…KITCHEN_SCENE8_put_both_moka_pots_on_the_stove；`n_inits`、`n_replicates`；k=0、k=5 的 `observed`；29 為 k=1–4 加總 | QA-MOKA-N-SCENES / -N-RUNS / -ALWAYS-SUCC / -ALWAYS-FAIL / -MIXED |

## 研究狀態（海報上的灰字）

- 01：Earlier audit of the released ActProbe data; exploratory, not pre-specified.
- 02：Replicated-scene study of the earlier audit; exploratory, not pre-specified.
- 03：Added after the main results were seen; descriptive.
- 04：各列列註（M7 − M4 exploratory；GF7 − GF4 exploratory, added after the freeze；兩個訓練診斷列 exploratory, added later，long training 那一列另註 control unstable）。答案句也寫「exploratory, added later」。
- 第 4 題新增的兩列（2026-12-22 17:44）是 `gf_learning_v1` 的判讀比較 A-D100 與 B-D25（追加的探索性訓練診斷，在所有先前結果之後才做）。兩者置換第 0 組的對照都成立，讀法都是「無法區分」（A-D100 另加註「對照不穩定」，海報該列的說明有寫 control unstable；B-D25 沒有註記），所以都畫出來；答案句只說這些列都無法與零區分，不寫效果動詞。主要讀法 A-DD（+0.4 [−0.4, +1.3]）與 B-DD（+0.0 [−4.8, +4.9]）是差中之差（兩者都加註「對照不穩定」），放不進這個座標軸，海報不畫也不寫；報告把它們與兩組各自的變化並列。結論帶沒有改。
- 限制句：02–04 只呈現一個策略（SmolVLA），報告另有 π0.5 的 M7 − M4（配對較少；兩個訓練診斷列只有 SmolVLA）；訓練診斷只測了 100 輪、一個 gate 模型、25–100% 的訓練場景；全部重用同一批 runs、在看過先前結果之後提出，不是獨立驗證。
- 2026-12-22 18:20 修訂（依 `docs/experiments/05_audit/gfl_final_text.md` 的 minor 3、4 與 nit 4）：限制句補上訓練診斷的範圍（數字由 `{n:…}` 印出；`make_poster.py` 的限制句現在也代入數字，`--check` 另外拒絕任何沒有代入的 `{n:…}`），π0.5 只指 M7 − M4；第 4 列列註加「100 epochs」，讓第 3、4 列（都是 A100，全部與 25% 的訓練場景）一起呈現問題 B。4 格設定（lr × weight decay）放不進限制句，寫在報告。

## 待辦

- **`docs/poster_from_pptx.pdf` 沒有產生。** 這台機器上沒有任何能開啟 PowerPoint 檔的程式（沒有 PowerPoint、LibreOffice），安裝需要使用者同意，目前沒有得到同意；也沒有用其他方式做替代品。請組員在有 PowerPoint 的電腦上做：
  1. 用 PowerPoint 開啟 [`docs/poster.pptx`](../poster.pptx)。
  2. 檢查：開檔時沒有修復提示；每個文字框的換行（沒有字超出框）；作者那一行（缺字、是否仍置中在一行內）；下標（π0、π0.5）。細節見上面「還要在 PowerPoint 裡確認的事」。
  3. 檔案 > 匯出 > 建立 PDF/XPS（Mac：檔案 > 匯出，格式選 PDF），存成 `docs/poster_from_pptx.pdf`。
  4. 確認只有一頁，約 2384 × 3370 pt（A0 直式），再和 [`docs/poster.pdf`](../poster.pdf) 並排比對。
- 訓練輪次（A）與資料量（B）的兩列已加入（見上）；PowerPoint 版同樣是由同一份內容檔產生，還沒有人用 PowerPoint 開過。
