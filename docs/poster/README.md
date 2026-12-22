# A0 海報（v6，四個研究問題，加密版）

> **2026-12-23 的改變。** 上方區塊由方法說明改為「Why this study」：動機、相關研究（Sentinel、SAFE、ActProbe）與本研究的新穎處（灰框）、AUROC 示意圖（虛構例子，數字由圖中的排列算出），下方是資料規模。各題使用的配對寫在該題標題列右側；M4、M7、GF4、GF7 的說明移到第 4 題。第 4 題的差值圖只放同一設計有無視覺的比較；外部偵測器 ReAP 與 M4 不只差在視覺，結果見報告附錄。原本的同場景示意圖已移除，因此下文提到的 `method/run0`…`run4` 折線已不存在。LaTeX 版的文字加上固定行高，同列文字對齊。 結論區由黃底改為與其他區塊一致的粉紅標題列加三張淡灰卡片。
>
> **v6 的改變。** 依使用者要求放入更多內容，並同步 [`研究報告整理_新版.md`](../研究報告整理_新版.md) 的論述。版面改為兩欄各兩題，每題有一句重點、圖表與條列說明；正文約 550 字（原規格為 160–220 字），最小字級仍是 26 pt。第三題改成「移動量配平後，高於隨機的部分減少 62%」，第四題改成四步驟（有訊號、有用到、沒有確認的增益、可能是模態冗餘），並以多模態融合（串接與門控）的用語書寫。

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
| `fonts/` | 中文作者姓名用的 Noto Sans CJK TC 子集字型；2026-12-23 起海報改用英文姓名，目前沒有用到（說明見 `fonts/README.md`）。 |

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

`--check` 會：(1) 從結果表重新讀出每個有出處的數字，與內容檔逐位比對（含區間端點、配對數、場景數），有報告巨集的再比對 `docs/report/*_numbers.tex`（含 `qa_numbers.tex`、`qb_numbers.tex`、`gfl_numbers.tex`）印出的字串；出處是 JSON 檔（例如 `plan.json`）時依 `json_path` 讀值；derived 數字（差值、第 k 小、計數、加總）也比對巨集；(2) 文案中的手打數字：每個文案字串去掉 `{n:ID}` 和 `meta.literal_numbers` 列出的名稱／定義後，若還有阿拉伯數字或數字英文字（one、four、five…），就不通過；(3) 計算英文正文字數（目標見 `meta.body_words_target`，目前 480–680）；(4) 檢查每個文字框的字級不低於 26 pt，且在各角色的字級範圍內；(5) 以 Helvetica 字寬估計每個文字框的行數是否放得下、文字框之間是否重疊、結論帶的文字是否超出色帶；(6) 所有圖形都在頁面內；(7) 在記憶體裡產生 PowerPoint 套件並做結構查核（見下面「PowerPoint 版」），repo 裡的 `docs/poster.pptx` 必須與它逐部件相同。任一項不通過就以狀態碼 1 結束。`--dump-layout OUT.json` 輸出基本圖形清單（`--tex` 與 `--pptx` 用的就是這一串）；圖表上的數值標籤與直接標籤下面各有一個白色矩形（名稱 `…_bg`），畫在格線與參考線之後，線不會穿過文字。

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
- 群組：每個區塊一個群組（`header`、`method`、`rq1`…`rq4`、`conclusion`、`footer`），圖表與各列再分子群組（例如 `rq2/chart/row0`）；群組不縮放子物件。每個物件的名稱就是基本圖形的名稱（例如 `rq2/takeaway`），在「選取範圍」窗格裡可以照名稱找到。共 275 個具名物件：159 個 `p:sp`（108 個文字框、22 個矩形、24 個標記、5 條折線）、91 條直線接點（83 條線加 4 個叉號各兩條）、25 個群組（21 個區塊群組加 4 個叉號）。（2026-12-22 17:44 第 4 題加兩列之後；之前是 257 個。）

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

**已用真正的 PowerPoint 確認（v6）。** `docs/poster.pptx` 能正常開啟，並匯出成 [`docs/poster_from_pptx.pdf`](../poster_from_pptx.pdf)：單頁、A0 直式，與 LaTeX 版目視比對，換行與位置一致，沒有字超出框。作者姓名在沒有 Noto Sans CJK TC 的電腦上會改用微軟正黑體。改了內容後要重新匯出：檔案 > 匯出 > 建立 PDF/XPS。

## 如何修改內容

- 文案直接改 `poster_content.json`，再跑上面的指令。行內標記：`**粗體**`、`==酒紅粗體==`、`π_{0.5}`（下標）、`{n:ID}`（數字 ID 的顯示值）、`{n:ID:ci}`（區間）、`{n:ID:np}`、`{n:ID:ns}`（配對數、場景數）。文案裡不要直接打數字（包括設計常數，例如第 130／250 步）：先在 `numbers` 建一項並寫出處。
- 報告裡已有巨集的數字，直接寫 `{m:巨集ID}`（數值）、`{m:巨集ID|ci}`（區間）、`{m:巨集ID|np}`（配對數）；圖上的點寫 `"m:巨集ID"`。印出的就是報告的數字，兩邊不會不一致。
- 其他數字放在 `numbers` 區塊：`value` 存結果表中未四捨五入的原值，`scale` 是顯示時乘上的倍數，產生器只四捨五入一次（half to even，與 `v3_report_numbers.py` 相同）。差值、第 k 小、計數與加總用 `derived` 從未四捨五入的值計算，不從顯示值相減。對某張圖所有列的運算用 `of_rows: [panel, 欄位]`，集合由圖的列自動決定，不能手選。
- 每題的內容是 `panels[].blocks` 的清單（`hero`、`bullets`、`table`、`cards`、`note` 與各種圖）；加減一塊即可，欄內剩下的高度會自動分給圖，放不下時 `--check` 會報錯。
- 字放不下時先刪句子，不要把字級降到規則以下（`--check` 會擋）。

## 海報上的數字與出處

AUROC 一律 × 100；區間為 95%。

- `numbers` 區塊的每個數字都寫有結果表、篩選列與欄位，`--check` 會重新讀表比對。
- `{m:…}` 的數字來自 `docs/report/*_numbers.tex`，出處寫在各巨集那一行的註解裡；巨集檔由各自的 `*_report_numbers.py --check` 核對。v6 新增的 `qs_numbers.tex`（移動量配平、邏輯迴歸、加入影像後的物體抬高辨識）由 `complementarity/scripts/rqs_report_numbers.py` 產生。
- 移動量配平的新區間來自 `docs/experiments/16_motion_matched/`，尚未由另一人獨立重算。

## 研究狀態

01、02 來自先前的探索性分析；03 是看過結果後才提出，僅描述；04 的影像比較為探索性，門控融合與訓練診斷是在先前結果之後追加，其中訓練診斷的打亂標籤對照部分不穩定。這些界線寫在海報的限制句與第三題註記裡。
