# 查核：v3 第 10 節補充分析放進報告附錄（數字、建置、完整性；獨立 examiner）

- 查核者：獨立 examiner（標籤 `pg_ver_num`）。範圍：`docs/report/v3_progress_numbers.tex` 的每一個巨集、`docs/report/main.tex` 相對 `9c1b141` 的每一個 hunk、新增段落與表的每一個巨集呼叫、報告建置與版面、海報、結果檔、私人識別字與同步狀態。新段落的措辭只在與數字有關處順帶檢查。
- 時間：2026-12-18 01:20–01:35（台北時間）。對象：commit `becf9ec`（HEAD = origin/main）；基準：`9c1b141`（v3 報告定稿）與 `e20b196`（第 10 節結果首次 commit）。
- 地位：四項補充都是 not pre-specified、看過 v3 結果之後才提出、只作描述。本查核不改任何報告、結果檔、程式或文件；只新增這份紀錄。只在本機用 Python 標準函式庫、tectonic、pdftotext；沒有在 server 上計算（只讀了 mirror 的 commit）。

**結論：通過。** 沒有 blocker、沒有 major；一個 minor、三個 nit（第 8 節）。

| 項目 | 判定 |
|---|---|
| 1. 巨集 | 通過：自己的格式函式由 `progress_table.csv` 重推 1,284 個巨集（293 個 id），與檔案逐一相同；兩份 `v3_numbers.tex` 的 sha256 與 `9c1b141` 相同；兩個 `--check` 都通過；`PG-` id 與既有 723 個 id 沒有重複 |
| 2. `main.tex` 的差異 | 通過：7 個 hunk 全部在允許範圍；G.4 原段落一字未改；正文沒有改動（沒有加 §5.3 指標句） |
| 3. 巨集呼叫 | 通過：新增 253 處呼叫（240 處 `PG-`、13 處既有 id），每一格的 id 與列名、欄名、cutoff、集合相符；手打的數字只有定義常數；表格逐格與 `progress.md` 相同 |
| 4. 建置 | 通過：22 頁，0 個未定義的參照或引用，`\hfuzz=0.1pt` 的副本 0 個 overfull；AI 聲明在第 8 頁結束、References 接在其後；`docs/report.pdf` 的文字與我的建置相同；253 個呼叫的值都在預期的頁上；第 1–7 頁文字與 `9c1b141` 相同 |
| 5. 海報 | 通過：三個檔與 `9c1b141` 逐位元相同 |
| 6. 結果檔 | 通過：相對 `e20b196` 只有 10 個描述欄位與 manifest 的中繼資料不同；沒有任何值、計數、區間或讀法改變 |
| 7. 私人識別字與同步 | 通過：26 個新增或改動的檔、`docs/report.pdf` 的文字與中繼資料、11 個 commit 訊息都是 0 筆；工作目錄乾淨；HEAD = origin/main = server mirror |

## 1. 巨集

- **自己的格式函式**（沒有 import 專案的 `v3_report_numbers.py` 或 `v3_progress_numbers.py`）：依 `unit` 欄決定格式。AUROC：points（× 100）一位小數、不帶號；AUROC 差值：points 一位小數、帶號、數學模式，值為 0 時不帶號、捨入為 0 時保留原值的符號；count：整數、千分位 `{,}`；standardised distance：三位小數；difference in standardised distance：三位小數帶號；absolute difference：科學記號（0 印 `$0$`）。進位：`decimal.Decimal` 的 ROUND_HALF_EVEN 只做一次。np、ns、nt 取自 `n_pairs`、`n_scenes`、`n_tasks` 欄為整數的列。
- **進位的兩種讀法都算過**：(i) 對 `float(raw) × 100` 的精確二進位值進位（`v3_numbers.tex` 檔頭寫的規則）；(ii) 對十進位字串 `Decimal(raw) × 100` 進位。1,284 個巨集在兩種讀法下的結果完全相同（沒有落在 .x5 邊界的值），也都與檔案相同：0 個缺漏、0 個多出、0 個不同。
- 表中的 `value_pts`、`lo_pts`、`hi_pts`（553 格）與巨集去掉 `$` 與正號後逐格相同。
- `docs/report/v3_numbers.tex` 與 `docs/poster/v3_numbers.tex` 在 HEAD 與 `git show 9c1b141:` 的 sha256 都是 `3673aa58574d9ae29386bd0591674d21568a261257cce8c56c5f49dfa89334c3`。
- `python3 -B complementarity/scripts/v3_progress_numbers.py --check`：1,284 個巨集、293 個 id 相同，檔案是最新的，沒有與 `v3_numbers.tex`（723 個 id）共用的 id，`main.tex` 的 240 處 `PG-` 呼叫（199 個 id）都有定義，兩份 `v3_numbers.tex` 相同；結束碼 0。`v3_report_numbers.py --check`：3,319 個巨集相同、兩份相同；結束碼 0。
- 自己另外比對：兩個巨集檔的 id 集合交集是空集合；`v3_numbers.tex` 中沒有以 `PG` 開頭的 id。檔頭記錄的 `progress_table.csv` sha256（`5456de58…`）與目前的檔相同。

## 2. `git diff 9c1b141 HEAD -- docs/report/main.tex`

共 7 個 hunk，只有新增行，沒有刪除或改寫的行：

| # | 位置（HEAD 行號） | 內容 | 判定 |
|---|---|---|---|
| 1 | 34–35（導言區） | 註解與 `\input{v3_progress_numbers}` | 允許 |
| 2 | 419–444（附錄 A `app:rules`，Analysis S 段之後） | 段落「Additions after v3」（地位、讀法用詞、(b) 步驟、(a) 順序規則、(d) 規則）、表 `tab:exclude`、(d) 的措辭段 | 允許 |
| 3 | 479（附錄 B 時間線） | 一列「18 Dec, 00:41 …」；`ebae79a` 的 commit 時間（台北）確實是 2026-12-18 00:41，兩份查核 commit 在同日 01:13、01:14 | 允許 |
| 4 | 855（G.4 標題下） | `\label{app:motion}` | 允許（只是標籤，不印文字） |
| 5 | 858–941（G.4 原段落之後） | 段落「Progress-matched pairs」、表 `tab:progress`、Reading / Caution / Limits、段落「Motion score under score replacement」、表 `tab:motion-a`、Reading / Limits | 允許 |
| 6 | 1119（I.3 標題下） | `\label{app:v3b}` | 允許 |
| 7 | 1179–1204（I.3 的表 `tab:b-task` 之後、Limits of B 之前） | 段落「Donor motion difference」、表 `tab:donor` | 允許 |

G.4 原有的段落「Two statistics need no labels …」在 diff 中是上下文行，一字未改。摘要與第 1–6 節沒有任何改動；§5.3 沒有加指標句（`report_map.md` 第 9 節記錄了試加後表 4 被擠到第 8 頁而拿掉）。

## 3. 新增段落的巨集呼叫

- 新增行共 253 處呼叫：240 處 `PG-`，13 處既有 id（`A-c{13,25}-{OWN,PEER,R}-M{4,7}` 共 12 處、`\Vnp{B-c25-LOWMIS-D}` 1 處）。`main.tex` 全文 896 處、580 個 id，與 `report_map.md` 第 9 節相同。
- **表格逐格（程式比對）。** 依列名與欄名推出應有的 id，與實際的呼叫比對：
  - `tab:progress`：91 格（c = 25 八個分數 × 六個集合、三個監控器差值 × ALL / NEAR、五個集合的 配對 / 場景 / 任務；c = 13 八個分數 × ALL / NEAR / NEAR − ALL、三個差值、ALL / NEAR 計數），0 格不符。
  - `tab:motion-a`：32 格（兩個動作量分數 × Own / Peer / R × 兩個 cutoff、四個 R 差值 × 兩個 cutoff、M4 / M7 用既有的 A id），0 格不符。
  - `tab:donor`：48 格（兩個 cutoff × T1 / T2 / T3 / Pooled × D、平均 g、組合、配對、場景、任務），0 格不符。
  - `tab:exclude`：6 列逐列看過：ΔFusion → `G-dfusion`、ΔVision → `G-dvision`、c = 13 的 M6 − M4 / M7 − M4、c = 25 的 M7 − M6 / M7 − M4，值用 `-VALUE`、X₉₅ 用 `-X`、X₉₇.₅ 用 `-X975`（只有兩個主要結果）。「Reaches δ」的 yes / no 與 `bounds.csv` 的 `reaches_delta` 相同（只有 c = 13 的 M6 − M4 與 c = 25 的 M7 − M6 是 yes）。
- **內文的呼叫逐一看過**：(d) 段的六個 X 都對到句中所指的比較與信賴水準；「For the last two」指的是 M6 − M4（c = 13）與 M7 − M6（c = 25），正是上界達到 3 points 的兩列；不列入的 c = 25 M6 − M4 用 `PG-d-A-25-wi-M6mM4-VALUE`。(b) 的 Reading 用到的 NEAR / ALL / NEAR − ALL / NEAR3 / NEAR-L5 / 三個差值 / `MOTIONL5-NEAR` 的 id 都與句中的監控器與集合相符；我依步驟 0–7 由巨集的區間重新判讀，結果與報告相同（−m_path 在 NEAR 上下界 47.3 不大於 50；M4、STAC-Single、SAFE-LSTM、ActProbe 下界 > 50；M6、M7 跨過 50；六個 NEAR − ALL 的上界都 < 0；M7 與 STAC-Single 在 NEAR3 跨過 50、在 NEAR-L5 高於 50；其餘四個三種切法分類相同；三個 NEAR 差值都跨過 0）。(c) 的 R(−m_path) 兩個下界 > 0、四個主要差值都跨過 0。I.3 的 `PG-a-c{25,13}-M6-MAXABSD` 印 `$0$`，`B-c25-LOWMIS-D` 的配對數 327 大於 c = 25 三箱的 271、286、227。
- **引用的舊 id**：表 `tab:motion-a` 的 M4、M7 列用 `A-c{13,25}-{OWN,PEER,R}-M{4,7}`（population A、running max），18 個欄位與對應的 `PG-c-…-M4/M7` 巨集逐一相同；「pooled rows reproduce D of Table 3」：`PG-a-c25-ALL-D` = `B-c25-D` = +22.6、`PG-a-c13-ALL-D` = `B-c13-D` = +4.6，配對、場景數也相同。
- **手打的數字**（全部是定義常數或日期）：50（AUROC 的參考值）、0、20 個場景、5 points、one half、one-third、3 points（δ）、95 % / 97.5 %、2,000 次重抽、seeds 0–2、three training seeds、ten tasks、c = 13 / 25 與 130 / 250 steps、18 December、00:41、Sec. 10 / 10.2 / 10.3。沒有手打的結果數字。
- **與 `progress.md` 的表逐格比對**：`progress.md` 中 211 個「值 [下, 上] `id`」與 117 個「值 `id`」全部與我的格式函式一致；所以報告表格的每一格（id 已逐格對過）與 `progress.md` 的對應格相同。唯一的格式差別：平均 g 在 `progress.md` 印兩位小數（如 0.08），報告依 `standardised distance` 的格式印三位（0.081），進位一致（nit 3）。

## 4. 建置

- 依 `complementarity/local/tex/build_docs.sh` 的 `TECTONIC_CACHE_DIR` 與指令，從 HEAD 的原始碼建到自己的暫存資料夾：22 頁；log 中 0 個 undefined；BibTeX 只有既有的「empty year in dinov3」警告（`9c1b141` 也有）。
- 另把 HEAD 的 `docs/report/` 匯出到暫存資料夾，在 `\begin{document}` 前加 `\hfuzz=0.1pt` 建置：0 個 overfull box（因為 `cvpr.sty` 把 `\hfuzz` 設為 30pt，我先在同一份副本中插入一個明知過寬的 `\hbox` 確認 0.1pt 的設定確實生效：它被報為 110.5pt overfull）。所以大於 5pt 的 overfull 是 0 個。
- 第 8 頁：AI 聲明的最後一句「… (S, A, B) are exploratory.」與「References」標題都在第 8 頁；第 9 頁從參考文獻 [11] 接續。條件成立。
- `pdftotext`（`-layout` 與預設兩種）：`docs/report.pdf` 與我的建置逐位元組相同。
- 印出的值：253 處呼叫全部依巨集算出應印的文字（`\Vci` 為「值 [下, 上]」，負號為 U+2212），在所屬段落的頁範圍內都找到（附錄 A 第 9–10 頁、B 第 11 頁、G.4 第 17–19 頁、I.3 第 21–22 頁）；另外 46 個含兩個以上呼叫的表列，每一列的值都依序出現在 PDF 的同一行。（要求是至少 60 處，這裡檢查了全部。）
- 頁面位置：附錄 A 第 9 頁、B 第 10 頁、C 第 11 頁、D 第 12 頁、E 第 13 頁、G 第 15 頁、H 第 19 頁、I 第 20 頁；表 `tab:progress` 在第 18 頁、`tab:motion-a` 在第 19 頁、`tab:donor` 在第 22 頁。
- 與 `9c1b141` 比較：自己由 `9c1b141` 的原始碼建置的 PDF 與 `git show 9c1b141:docs/report.pdf` 的文字相同（19 頁）。逐頁 `pdftotext -layout`：第 1–7 頁與 `9c1b141` 完全相同；第 8 頁有 12 行不同，全部是參考文獻的反向頁碼（例如「2, 10」→「2, 11」、「2, 13」→「2, 15」、「17」→「19」），因為附錄變長；正文文字與版面沒有變。

## 5. 海報

`docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png` 在 HEAD 的 blob 與 `9c1b141` 相同；`git diff 9c1b141 HEAD -- docs/poster docs/poster.pdf docs/poster_preview.png` 是空的。

## 6. 結果檔

- `9c1b141` 之後，`audit/results/` 與 `complementarity/results/` 之下只有 `audit/results/final_1223_v3/progress/` 的 10 個新檔，沒有其他檔改變。
- `progress/` 的 HEAD 對 `e20b196` 逐格比對（`.csv.gz` 解壓後）：
  - `progress_table.csv`：294 列（含表頭），10 格不同，只在兩欄：`PG-c-c{13,25}-RM{4,7}mRMOTION{,L5}` 共 8 列的 `scoring`（由「running max over calls 0..c-1」改為同時描述監控器與動作量分數），`PG-a-c{13,25}-M6-MAXABSD` 2 列的 `source_selector`（寫明 T1、T2、T3、ALL 四列與 |D| 的最大值）。沒有值、計數、區間或讀法改變。
  - `progress_matched.csv`、`b_donor_progress.csv`、`a_motion_row.csv`、`bounds.csv`、`progress_by_pair.csv.gz`、`b_donor_progress_by_quad.csv.gz`：0 格不同（兩個 `.csv.gz` 只有 gzip 檔頭的時間不同）。`checks.md`、`unit_tests.json` 沒有改變。
  - `manifest.json`（JSON 逐鍵比對）：只有 `git_commit_of_code`、`complementarity/scripts/v3_progress.py` 的雜湊、`timing` 的 6 個欄位、4 個輸出檔的 sha256 / bytes，以及 `deviations_from_specification` 多了 2 項（第 10、11 項）。現在 9 個輸出檔的 sha256 都與 manifest 記錄的相同。

## 7. 私人識別字與同步

- 以 `grep -f complementarity/local/leak_patterns.txt`（9 個樣式，不印出）掃描 `9c1b141` 之後新增或改動的 26 個檔（`.gz` 解壓後掃；`docs/report.pdf` 掃 `pdftotext` 的文字、`pdfinfo` 與 `pdfinfo -meta` 的中繼資料、`strings` 的位元組），以及 `9c1b141..HEAD` 的 11 個 commit 訊息：每一項都是 0 筆。
- `git status --short` 是空的；HEAD = origin/main = `becf9ec`；server mirror 的 HEAD 也是 `becf9ec`，工作目錄乾淨。

## 8. 發現

| 等級 | 檔案與行 | 內容 | 建議 |
|---|---|---|---|
| minor | `docs/report/main.tex` 859（G.4「Progress-matched pairs」段）與 905（`tab:progress` 圖說） | (b) 的段落與表標了 not pre-specified / added after / descriptive，但沒有在出現處寫「no reading fixed earlier changes」，也沒有寫「whether images help in use is answered only by the natural-input M7 − M4 (not established)」。這兩句只在附錄 A 的總段（419 行）出現一次；(a) 有「this split does not change it」、(c) 有「no reading of A changes」、(d) 的圖說有「The readings of the source rows are unchanged」。綁定措辭要求地位在每一處都寫；(b) 又列了 NEAR 上的 M7 − M4，最需要這句。數字不受影響 | 在 859 行的第一句之後加：「No reading fixed earlier changes; whether images help in use is answered only by the natural-input M7 $-$ M4, which is not established.」重建並確認 AI 聲明仍在第 8 頁結束（只動附錄，不影響正文） |
| nit 1 | `main.tex` 887–902（`tab:progress` 的 c = 13 部分） | c = 13 只列 ALL、NEAR、NEAR − ALL 與 ALL / NEAR 的計數；`progress.md` 另有 NEAR3、NEAR-L5、FAR。規格說 c = 13「完整列出」是指結果檔，報告只並列，可以接受 | 可在圖說加「the other subsets at $c=13$ are in the result files」 |
| nit 2 | `main.tex` 1183–1204（`tab:donor`） | 沒有列 `progress.md` 表中的「平均 (m(S′) − m(F′)) ÷ σ」欄（`PG-a-…-MEANSIGNED`）；不影響唯一的讀法句 | 不需要改；若要與 `progress.md` 完全對應可加一欄 |
| nit 3 | `docs/experiments/10_final_v3/progress.md` 101–113 | 平均 g 在 `progress.md` 印兩位小數，報告依 `standardised distance` 的格式印三位；進位一致，只是位數不同 | 可在 `progress.md` 改印三位，與報告一致 |

## 9. 重現

在 repo 根目錄，只用標準函式庫與 tectonic：自己的格式函式與比對腳本、逐格比對與 PDF 檢查都放在本次 session 的暫存資料夾（不進 repo）；建置指令與 `build_docs.sh` 相同（`TECTONIC_CACHE_DIR=complementarity/local/tex/cache complementarity/local/tex/bin/tectonic -X compile --keep-logs --outdir <暫存> docs/report/main.tex`）；`9c1b141` 的版本用 `git archive 9c1b141 docs/report` 匯出後同樣建置。
