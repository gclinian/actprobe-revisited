# 獨立查核：A0 海報 v5 的 PowerPoint 版（`poster_v5.pptx` 與 `--pptx` renderer）

查核者：exampptx（獨立查核，未參與製作）。時間：2026-12-22 15:11（台北時間）。
查核對象（commit `9e8f9f7`）：`docs/poster/poster_v5.pptx`（sha256 `fb9b1d1f…4bedbc`，15,748 bytes）、`complementarity/scripts/make_poster.py` 的 PowerPoint renderer 與結構查核、`docs/poster/README.md` 的「PowerPoint 版」一節。

## 結論

**判定：通過（pass）。主要問題 0 項、次要問題 2 項、細節 4 項。**

依 ECMA-376 寫的套件結構、子元素順序、屬性與屬性值，用我自己寫的 parser 與 schema 表（不 import `make_poster`）檢查全部 16 個部件，沒有任何錯誤。版面的 230 個基本圖形在投影片上各出現一次，位置、大小、文字、字級、粗體、顏色、對齊、行距、線寬、填色與群組都和 `--dump-layout` 完全一致（文字框誤差 0 EMU）。投影片上的 110 個數字與 LaTeX 版 PDF 抽出的數字是同一個多重集合。沒有圖片、物件或巨集，docProps 沒有私人識別資訊。`poster_v5.tex` 重新產生後逐位元組相同，版面清單與加入 renderer 之前的產生器輸出逐位元組相同。

**這次查核無法保證的事**：本機沒有 PowerPoint 或 LibreOffice，所以以下各項都只是依照檔案格式推論，沒有實際開檔驗證：PowerPoint 開檔時是否不會跳出修復提示；實際換行與文字是否超出框；第一行基線的位置；字型替代的結果；箭頭與虛線的實際外觀；匯出的 PDF。我的 schema 表是依照我對 pml.xsd／dml-main.xsd 的了解寫成，本機沒有 .xsd 檔可以拿來做正式驗證。不過檔案只用到 PowerPoint 自己存檔時也會寫出的元素與屬性（見下面的清單），已知會讓 PowerPoint 要求修復的錯誤類型（缺部件、缺 content type、缺 relationship、r:id 指不到、id 重複、子元素順序錯、必要屬性缺少）都逐項檢查過，結果都是零。

## 查核方法（暫存程式都在 scratch，不進 repo）

1. **套件**：用 `zipfile` 解開檔案，列出部件、content type 與 relationship；確認每個 relationship 的目標都存在、每個部件都至少被一個 relationship 連到；逐一閱讀 presentation、master、layout、theme 與 slide1。
2. **Schema 順序**：自己寫一張表（`schema_check.py`），內容包括 PresentationML／DrawingML／OPC 中所有出現元素的子元素序列與出現次數、每個元素允許的屬性與必要屬性，以及屬性值的規則（EMU 為整數且非負、`sz` 在 100–400000、`spcPts` 在 0–158400、六位大寫十六進位顏色、布林值、`prst`／`algn`／`anchor`／`wrap`／`cap`／箭頭種類與大小、`lang` 格式）。用這張表檢查每個部件的每個元素。
3. **與版面比對**（`compare_layout.py`）：以名稱把 `--dump-layout` 的每個基本圖形對到投影片上的物件。預期幾何是我依 `poster_v5.tex` 的 TikZ 語意自行推導的，沒有呼叫 renderer 的 `marker_box`：文字節點 `north west`／`west` 的錨點；空心方塊 r·0.9 再內縮 0.55 mm；三角形頂點在 y−1.15r、底邊在 y+0.575r；菱形 1.2r；叉號 ±r、線寬 1.6 mm。逐字元比對粗體、顏色、斜體與下標；並檢查群組成員與名稱、chOff／chExt、物件不超出投影片、z 順序。
4. **文字**：用 tectonic 編譯 `poster_v5.tex`，以 `pdftotext -raw` 抽出文字，和投影片的全部 `a:t` 比較數字與英文單字的多重集合；列出所有非 ASCII 字元。
5. **自己畫圖**（`draw_slide.py`）：只讀 XML，直接寫出 PDF 運算子（Helvetica base-14、粗略斷行，並用淡色框標出文字框），用 `pdftoppm` 轉成圖，和 LaTeX 版並排目視比對：整頁 24 dpi，RQ1、RQ4 圖表另裁 60 dpi 的局部圖。
6. **變異測試**（`mutants.py`）：建一個 scratch 鏡像，用 symlink 指回 repo，只有 `make_poster.py`（實體副本）和 `poster_v5.pptx`（變異版）是另外放的。在鏡像裡執行**沒有改過的** `--check`；另外單獨呼叫 `verify_pptx`（只做結構查核，不比對 repo 裡的檔案是否和產生器輸出相同），看結構查核本身能否抓到。
7. **其他**：`--check` 通過；`--tex` 輸出與 repo 中的檔案逐位元組相同；`--pptx` 重新產生的檔案和提交版逐位元組相同；用 `9e8f9f7^` 的產生器輸出版面清單，與現在的版面清單逐位元組相同；grep 檢查私人識別資訊；commit `9e8f9f7` 只改了 rule 1 允許的三個檔案。

## 套件內容

| 部件 | content type | 由誰連到 |
|---|---|---|
| `[Content_Types].xml` | — | — |
| `_rels/.rels` | rels（Default） | — |
| `docProps/core.xml` | core-properties | `_rels/.rels` rId2 |
| `docProps/app.xml` | extended-properties | `_rels/.rels` rId3 |
| `ppt/presentation.xml` | presentation.main | `_rels/.rels` rId1 |
| `ppt/_rels/presentation.xml.rels` | rels | — |
| `ppt/presProps.xml`、`viewProps.xml`、`tableStyles.xml` | 各自的類型 | presentation rId3、rId4、rId6 |
| `ppt/theme/theme1.xml` | theme | presentation rId5、master rId2 |
| `ppt/slideMasters/slideMaster1.xml`（＋rels） | slideMaster | presentation rId1、layout rId1 |
| `ppt/slideLayouts/slideLayout1.xml`（＋rels） | slideLayout | master rId1、slide rId1 |
| `ppt/slides/slide1.xml`（＋rels） | slide | presentation rId2 |

共 16 個 zip 項目：11 個 XML 部件、5 個 rels；共 13 條 relationship。每個 XML 部件都有自己的 Override，沒有落到 `application/xml` 預設值的部件。全部 r:id（presentation 的 2 個、master 的 1 個）都對得到。`[Content_Types].xml` 是第一個項目；zip 時間固定為 1980-01-01；沒有 data descriptor。
- presentation：`sldSz` 30,276,000 × 42,804,000 EMU（不到上限 51,206,400）；`notesSz` 6,858,000 × 9,144,000；`sldMasterId` 2147483648、`sldLayoutId` 2147483649（都 ≥ 2^31，而且不重複）；`sldId` 256。
- theme 齊全：12 個顏色（dk1、lt1、dk2、lt2、accent1–6、hlink、folHlink，皆 srgbClr）；majorFont 與 minorFont 各有 latin（Arial）、ea、cs；fill、line、effect、background fill 四種樣式清單各 3 項。
- master：白色背景、`clrMap` 12 個屬性齊全、一個 layout、txStyles（title／body／other）；layout 為 `type="blank"`，背景與配色沿用 master。
- docProps：`core.xml` 只有 `dc:title`（海報標題），`app.xml` 只有 Slides／Notes／HiddenSlides。沒有作者、公司、路徑或時間。

## Schema 順序檢查（我自己的表）

**結果：16 個部件、全部元素，錯誤 0，沒有無法辨認的元素或屬性。**
出現過的元素與次數：`p:sp` 149、`p:cxnSp` 85、`p:grpSp` 23、`p:nvSpPr`／`p:cNvSpPr` 149、`p:nvCxnSpPr`／`p:cNvCxnSpPr` 85、`p:nvGrpSpPr`／`p:grpSpPr`／`p:cNvGrpSpPr` 26、`p:cNvPr`／`p:nvPr` 260、`p:spPr` 234、`a:xfrm`／`a:off`／`a:ext` 260、`a:chOff`／`a:chExt` 26、`a:prstGeom` 229、`a:avLst` 234、`a:gd` 5、`a:custGeom`／`a:pathLst`／`a:path` 5、`a:moveTo` 5、`a:lnTo` 10、`a:pt` 15、`a:solidFill`／`a:srgbClr` 291、`a:schemeClr` 12、`a:noFill` 230、`a:ln` 237、`a:custDash`／`a:ds` 4、`a:miter` 5、`a:tailEnd` 5、`p:txBody`／`a:bodyPr`／`a:noAutofit`／`a:lstStyle`／`a:p`／`a:pPr`／`a:lnSpc`／`a:spcPts` 102、`a:buNone` 105、`a:r`／`a:rPr`／`a:t` 125、`a:latin` 130、`a:ea` 8、`a:cs` 5、`a:defPPr` 1、`a:lvl1pPr`／`a:defRPr` 3、`p:titleStyle`／`p:bodyStyle`／`p:otherStyle`／`p:txStyles` 各 1、`p:clrMap` 1、`p:clrMapOvr`／`a:masterClrMapping` 2、`p:bg`／`p:bgPr` 1、`p:cSld`／`p:spTree` 3，以及 theme、presentation、OPC 的各元素（各 1 個，`ct:Override` 10、`rel:Relationship` 13）。
出現過的屬性都在 schema 內：`a:rPr` 的 lang／altLang／sz／b／i／kern／baseline；`a:pPr@algn`；`a:bodyPr` 的 wrap／lIns／tIns／rIns／bIns／anchor／rtlCol；`a:ln` 的 w／cap；`a:xfrm` 的 flipH（1 次）／flipV（4 次）；`p:cNvSpPr@txBox`（102 次）；其他略。值的檢查：EMU 都是非負整數；`sz` 介於 2590–9564；`spcPts` 介於 3108–11477；顏色都是 6 位大寫十六進位；`prst` 只有 rect、roundRect（圓角 adj ≤ 50000）、ellipse、triangle、diamond、line；`algn` 只有 l／ctr／r；沒有 prstDash，虛線用 custDash，d／sp 換算回來是 3 mm 實線、2 mm 空白；箭頭 `stealth lg/lg`。

## 與版面比對

**結果：230／230 個基本圖形都一致，錯誤 0。**
- 數量：文字 102、矩形 20、線 82（77 條兩點線用 `p:cxnSp`，5 條三點折線用 custGeom 的 `p:sp`）、標記 26（圓 13、空心方塊 5、實心方塊 2、三角形 1、菱形 1、叉號 4；叉號是群組，內含兩條 `p:cxnSp`）。投影片上共 257 個具名物件：`p:sp` 149、`p:cxnSp` 85、`p:grpSp` 23（19 個區塊群組加 4 個叉號群組），和 README 相同。
- 文字框都是原生文字框（`txBox="1"`、無填色、無框線、內距 0、`noAutofit`），位置與大小和版面完全相同（最大誤差 0 EMU）。逐字元比對粗體、顏色（含行內酒紅粗體）、斜體 π、下標 run（`baseline=-25000`，共 4 處），全部一致。
- 字級用 72/72.27 換算，例如標題 96 TeX pt 寫成 `sz=9564`，最小的 26 pt 寫成 2590。這樣實體大小和 LaTeX 版相同。
- 每條線的兩端（含 flipH／flipV）、折線的每個點、線寬、顏色、虛線與箭頭都相符；矩形的填色、框線與圓角半徑（誤差 < 0.005 mm）相符；標記的外框、圖形種類、填色與 0.6 mm 白邊（空心方塊為 1.1 mm 外框、不填色）相符。
- 群組：每個物件的上層群組都等於它在版面中的群組路徑；26 個 grpSpPr 的 chOff／chExt 都等於 off／ext；沒有寬或高為 0 的群組；沒有物件超出投影片；z 順序和版面順序相同；shape id 不重複，也不和 spTree 的 id 1 相撞。

## 文字與字元

- 數字：投影片上有 110 個數字（64 種），LaTeX 版 PDF 也是 110 個，多重集合完全相同（比較前把 U+2212 和 en dash 都正規化成 `-`）。英文單字的多重集合也完全相同。
- 非 ASCII 字元：· U+00B7 ×4、½ U+00BD ×1、× U+00D7 ×6、π U+03C0 ×4、– U+2013 ×3、← U+2190 ×1、→ U+2192 ×2、− U+2212 ×13，以及九個中文姓名字（林冠辰、邱品諺、蔡承恩）。前八個都在 Arial 的 WGL4 字集內，Arial 有這些字。中文字只出現在作者那一行，各自是 `lang="zh-TW"`、`altLang="en-US"` 的 run，東亞字型設為 Noto Sans CJK TC，中間點那幾個 run 是 en-US／Arial。
- PDF 中多出的 U+2019（3 次）是 TeX 把直撇號 `'` 排成彎引號，投影片上仍是直撇號（見細節 1）。U+FB00 是 ff 連字，U+1D70B 是數學斜體 π，兩者都只是排版上的差異。

## 目視比對（我自己的圖 vs LaTeX 版）

整頁：header、方法帶（場景框、五條折線與結果標記、評分示意、「50」說明框）、RQ1–RQ4 的題條、問句、圖表、註記、關鍵數字與答案句、結論帶與 footer，位置都和 LaTeX 版對得上，沒有缺少的物件。RQ1 局部：五列的查表空心方塊與 ActProbe 圓點、連線、50 = random 虛線、右欄差值都和 LaTeX 版對齊；π0 那一列兩個標記重疊的情形和 LaTeX 版相同。RQ4 局部：兩列的點、菱形、區間與端點短線、零線，以及數值標籤下方白底遮住零線的效果，都和 LaTeX 版相同。我的圖用的是 Helvetica 和粗估的字寬，換行不代表 PowerPoint 的實際換行。

## 變異測試

「--check」欄是在鏡像中執行完整 `--check` 的結果，「verify_pptx」欄是只跑結構查核的結果。

| 變異 | --check | verify_pptx 單獨 |
|---|---|---|
| 物件移動 1 mm（rq2/key_number x + 36000） | 抓到 | 抓到（box） |
| 改一段文字（71.0 → 71.1） | 抓到 | 抓到（text） |
| 改字級（標題 9564 → 9500） | 抓到 | 抓到（size） |
| 刪 relationship：presentation → tableStyles | 抓到 | 抓到（部件沒有被連到） |
| 刪 relationship：slide → slideLayout | 抓到 | **沒抓到** |
| 刪 relationship：slideMaster → theme | 抓到 | **沒抓到** |
| 刪 relationship：slideLayout → slideMaster | 抓到 | **沒抓到** |
| shape id 重複（subtitle 4 → 3） | 抓到 | 抓到 |
| 調換 a:rPr 的兩個子元素（solidFill ↔ latin） | 抓到 | 抓到（順序） |
| 投影片大小改 1 EMU | 抓到 | 抓到 |
| 加一個 p:pic | 抓到 | 抓到 |
| 群組 chOff 與 off 不同 | 抓到 | 抓到 |
| 刪 theme 的 content type | 抓到 | 抓到 |
| 刪作者 run 的東亞字型 | 抓到 | 抓到 |
| docProps 加 dc:creator | 抓到 | 抓到 |
| 改顏色（rq4 row0 數值 酒紅 → 深藍） | 抓到 | 抓到 |
| 改粗細（subtitle b=1） | 抓到 | 抓到 |
| r:id 指不到（rId2 → rId9） | 抓到 | 抓到 |
| 刪一個基本圖形 | 抓到 | 抓到 |
| 刪必要子元素 p:notesSz | 抓到 | 抓到 |
| prst 名稱無效（elipse） | 抓到 | 抓到 |
| sz 超出範圍（99） | 抓到 | 抓到 |
| 顏色值無效（980D2G） | 抓到 | 抓到 |

完整 `--check` 抓到全部 23 個變異，但每一個都只是因為「repo 中的檔案和產生器輸出不同」而被抓到。單獨的結構查核抓到 20 個，有 3 個沒抓到（見次要問題 1）。

## 次要問題

1. **結構查核沒有要求必要的 relationship。** `verify_pptx` 只檢查每個 relationship 的目標存在、每個部件有被連到、每個 r:id 對得到，沒有檢查「slide 必須有 slideLayout、slideLayout 必須有 slideMaster、slideMaster 必須有 theme（presentation 也必須有 slideMaster 與 theme）」。少了這些，PowerPoint 會要求修復。目前提交的檔案三條都有，所以檔案本身沒有問題；但如果日後 renderer 改壞而漏掉其中一條，`--pptx` 寫出的檔案仍會通過 `--check`，因為「與產生器輸出相同」的比對是拿產生器去比產生器自己。修法：依部件類型列出必要的 relationship 類型，逐一檢查。
2. **連續空格的顯示和 LaTeX 版不同。** 四個題條文字（`01  Task difficulty` 等）中間有兩個空格，footer 在 `·` 兩側各有三個空格。TeX 會把連續空格合成一個，PowerPoint 則會保留，所以這幾處 PowerPoint 版的間距比 LaTeX 版寬。footer 仍然放得進一行，也不會誤導讀者，但兩版看起來不同。修法：二擇一，(a) renderer 把連續空格合成一個，和 TeX 一致；(b) 若題條要的是較寬的間距，就在兩版都明確做出來。

## 細節

1. 有三處直撇號（`task's`、`detector's`、`authors'`），LaTeX 版排成 ’，PowerPoint 版仍是 `'`。可以在 renderer 中把它換成 U+2019（Arial 有這個字）。
2. 結構查核本身不檢查屬性值的範圍或列舉值，例如 `sz`、`prst`、顏色。投影片上的這些錯誤都是透過「和版面比對」間接抓到的；master、layout、theme 中的值則沒有檢查（目前都是常數，而且我已逐一確認正確）。
3. `--check` 只能查 repo 中固定路徑的 `poster_v5.pptx`，不能指定別的檔案，所以要做變異測試就得另建鏡像目錄。可以考慮加一個 `--verify-pptx FILE` 參數。
4. footer 的網址 `github.com/gclinian/actprobe-revisited` 含有 GitHub 帳號名稱。這段文字來自內容檔，LaTeX 版也一樣，而且是公開 repo 的地址，不是 PowerPoint 版新增的，所以不算私人資訊外洩。這裡只是提醒協調者，這是刻意放上海報的。此外，折線轉角在 PowerPoint 中的預設接合方式、`stealth lg` 箭頭的大小（約為線寬的 5 倍，TikZ 是 3.5 × 3 mm），和 TikZ 可能有些微差異，需要在 PowerPoint 中目視確認。

## 隱私與 rule 1

- 用 grep 檢查整個套件，沒有主機名稱、`/home/`、`/tmp/`、e-mail、GPU 型號或 UUID。docProps 只有標題。
- commit `9e8f9f7` 只改了 `make_poster.py`、`poster_v5.pptx`、`README.md`。`9e8f9f7` 之後沒有任何 commit 再改過 `docs/poster/` 或 `make_poster.py`。`poster_v5.tex` 與 `poster_content.json` 從 `9e8f9f7^` 到 HEAD 沒有差異。
- 本次查核只新增這份筆記，沒有改動製作者的檔案。

## 交給組員在 PowerPoint 中確認

和 README「還要在 PowerPoint 裡確認的事」相同：開檔時不應出現修復提示；每個文字框的換行與溢出（題條、RQ1／RQ4 的列名、結論帶）；第一行的位置；π 的下標、箭頭與減號；作者那一行的中文字型；虛線與箭頭的外觀；匯出單頁 A0 PDF。另外請看一下題條與 footer 的空格寬度（次要問題 2）。
