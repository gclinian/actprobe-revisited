# 第二階段交件前的最終查核（P2-final）

**結論：不通過（4 個 major、沒有 blocker）。** 數字、重建、編譯與版面都沒有問題：報告、海報、三份 README 與摘要中的第二階段數字都與 `official_table.csv` 相符，從公開 repo 新 clone 重跑 `p2_summary.py` 的 16 個輸出檔逐位元組相同，兩份文件可以編譯，提交的 PDF 與預覽圖都對應原始檔。不通過的原因是措辭與圖說：有兩處的說法超出證據，一張海報圖的圖說少了一組配對數，還有一處未預先約定的內容沒有標示。這 4 處都只要改幾個字。

查核範圍是 commit `fea05a7` 的 `docs/report/main.tex` 與 `docs/report.pdf`（摘要第 (7) 項、第 7 節的 Follow-up 段、Reading、Limitations、Conclusion、AI 協助聲明、附錄 A 與其中的圖表）、`docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png`（第 8 區塊與底部兩個方框）、`README.md`、`complementarity/README.md`、`docs/experiments/README.md` 的第二階段部分、`09_phase2_summary/summary.md`、正式結果表與圖，以及它們與 `06_pairing`、`07_one_update`、`08_second_policy`、追加約定和更動紀錄 1–5 的一致性。查核用的程式都是自己寫的，沒有追蹤（本機的 scratch 目錄，以及 server 上的 `$COMP_WORK/audit_tmp/p2_final/`）。除了本檔，沒有改動任何追蹤的檔案，也沒有使用 GPU。

## 1. 查了什麼、結果如何

| 檢查 | 結果 |
|---|---|
| 數字對表 | 把報告新增部分、海報第 8 區塊與底部方框、三份 README 的第二階段段落、`summary.md` 第 (a)–(g) 節中的每個數字，與 `official_table.csv` 的 `point_pts`、`lo_pts`、`hi_pts`、0–1 三位小數、配對數、場景數、cutoff 比對。比不上的數字逐一看過，都是節號、圖寬、年份等，或可在其他來源檔找到：240 個模型（`b7_checks.json`）、3,000 筆 episode（`initial_risk.csv`）、54 / 158 與 54 / 127（`F-share-*`）、成本 5.6 / 16.7 / 26.0 / 241.6 ms（`D-cost-*`）、「1.6–2.4 倍」（由 `F-sbs-*` 的區間寬度算出：1.57 到 2.43）、每次排除一個任務的 4 / 10、9 / 9、8 / 9 與 −20.9 到 −14.7（`F-loto-*`）。**沒有任何數字與表不同。** 檢查也包括 260 列的每個 points 值：都是未進位值乘 100 後只進位一次（偏差 ≤ 0.05），沒有重複進位。 |
| 抽 25 列回溯來源 | 用固定的亂數種子從 260 列抽 25 列，依 `source_file` 與 `source_selector` 找回來源列。23 列由 selector 唯一選到一列，點估計、區間端點、配對數、場景數到全精度都相同。另外 2 列是每次排除一個任務的彙總，自己重算後也相同：`F-loto-26-M6mM4-hi` 是 0（`lo > 0` 有 4 個），`F-loto-26-M7mM6-range` 是 −5.4 到 +0.3。 |
| 團隊檢查清單 (a) 圖說 | 報告圖 6、7、8 與三張總結圖的圖內文字或圖說，都寫了 Policy、監控器輸入、cutoff（呼叫數與環境步）、計分方式、配對數 / 場景數與區間種類。**海報第 8 區塊的圖例外**：圖中有 same-task 的符號，但圖與圖說都沒有 same-task 的配對數 / 場景數，也沒有說明 same-task 是什麼（見 M3）。 |
| (b) 探索性與預先約定分開 | 摘要、第 7 節、附錄、海報、三份 README 與索引都把第二階段標成探索性，沒有任何地方稱它為 pre-registered 或 confirmed。但 AI 協助聲明等處把第二階段整體說成「數字之前寫定」，其中有未預先約定的部分（m1）。 |
| (c) 重用 rollout | 每一處都寫明「不是獨立驗證」，π0.5 都寫「跨 Policy 重現、檢定力低」。 |
| (d) ΔUpdate | 每次出現都先寫「not judged / 暫不判定（一項對照未通過）」。B7 (iii) 未通過的數字（59.6、59.3）與限制都留在紀錄中。事後的第二種讀法只在報告 A.3 以「side remark recorded after the result」出現一次，其他地方沒有單獨引用「排除 3 點以上的增益」。 |
| (e) 措辭 | 在每份文件中搜尋 improve、replicat、useless、no benefit、confirm、validat、equal、locali[sz]、when the failure、under no、no pairing、none of，中文則搜尋 確認、驗證、相等、一致、沒有用、有用、定位、等效、重現、成立、改善。「improves under no pairing」已不再出現。沒有任何地方寫「vision is useless / works」或「監控器定位失誤時間」。發現的問題見 M1、M2、M4、m3、m5。 |
| 說法與證據 | 第二階段每句陳述發現的句子都找到了支持它的表列。說法超出證據的列在下面第 2 節。 |
| 內部一致性 | B7 四項檢查的編號（(i) 時間順序、(ii) 等價、(iii) 打亂標籤、(iv) 場景不重疊）在報告 A.3、摘要、索引、`b7_checks.json` 與追加約定 B7 中都相同。三種標籤做法的名稱各處一致。「重現」的定義（方向相同且區間重疊）各處一致。索引列出的「執行時才決定的事」與更動紀錄 2–5 相符。假說 H 的判讀在 `summary.md` 寫「沒有成立」，其他地方都是「未確立 / not established」（m2）。`docs/progress/STATUS.md` 落後於 repository 的狀態（m10）。 |
| 編譯 | 在新的輸出目錄中用 user-space tectonic 編譯兩份文件。報告 12 頁：AI 協助聲明在第 8 頁結束，References 從第 9 頁開始，附錄接在參考文獻之後；沒有未定義的參照或引用，0 個 LaTeX 警告，0 個 overfull 或 underfull；BibTeX 有 1 個警告（m13）。海報 1 頁 A0，只有一個先前就有的 15 pt overfull（m14）。 |
| 提交的檔案與原始檔是否一致 | 自己編譯的 PDF 與提交的 `docs/report.pdf`、`docs/poster.pdf`，`pdftotext -layout` 的輸出完全相同。以同樣的 36 dpi 產生的海報預覽與 `docs/poster_preview.png` 逐位元組相同。 |
| 目視 | 報告 12 頁全部轉成 PNG 看過，其中第 1、7–12 頁用 110 dpi。海報看了全頁、第 8 區塊、底部兩個方框與標題列。沒有重疊，也沒有被裁切的文字。三位作者的中文名字（林冠辰、邱品諺、蔡承恩）在報告第 1 頁與海報標題列都正確顯示。附錄的圖在印刷尺寸下看得清楚。唯一的例外是第一階段的圖 5（m12）。 |
| 重建 | 從公開 remote 新 clone 一份（HEAD `fea05a7`），不含 `.git` 複製到 server 的暫存目錄，只用 CPU 執行 `p2_summary.py --out`。16 個輸出檔與提交版本**逐位元組相同**：表、`headline.md`、`tables.md`、`run_info.json`、4 個 `_values.csv`、8 個 PDF / PNG。`complementarity/figures/09_phase2_summary/`、`docs/report/fig/` 的 3 個 PDF 與 `docs/poster/fig/fig_p2_pairing_poster.pdf` 也和重跑的結果逐位元組相同。`summary.md` 原樣複製的 `headline.md` 與 `tables.md` 的 281 個表格列都在文件中。`complementarity/README.md` 的重跑清單：25 個腳本都存在，列出的子命令與選項都在各自的 argparse 中（`--label-mode` 的 `bernoulli_task`、`shuffle_global` 取自 `src/comp/one_update.py` 的 `LABEL_MODES`；`--run` 可以是任意名稱）。 |
| Repository 清潔 | `leak_check.sh` 的結束碼是 0，但它只檢查暫存區，工作區乾淨時等於沒有檢查（m15）。自己的搜尋涵蓋 `ea90641..HEAD` 改動過的 231 個檔案：PDF 先抽出文字、資訊欄與 strings，PNG 用 strings。搜尋的樣式包括私有的 `leak_patterns.txt`（9 條）、四個主機名稱、使用者名稱、絕對路徑、e-mail、`GPU-` 加 hex。命中的只有兩個 PNG 的壓縮位元組偶然像 e-mail，以及 `p2_index.md` 提到的占位字串 `GPU-0000…`，都不是識別碼。這段期間每個 commit 新增的行也用私有樣式搜過，0 個命中。提交的 PDF 的 metadata 只有 Creator、Producer 與 CreationDate（matplotlib 的圖連日期都沒有）。沒有任何追蹤的檔案超過 3 MB。工作區乾淨，本機 HEAD、`origin/main` 與 server 的鏡像都是 `fea05a7`。 |

## 2. 發現的問題

### Major（交件前要改）

**M1. `README.md` 第 62–64 行把「持續看影像」的改善寫成對 A + P 監控器的改善。** 原文是：「For a monitor that already reads the action chunks and the proprioception, adding the first image … Adding the later images to that monitor improves at mid-episode on cross-scene pairs … (+5.3 [+1.8, +9.4] cross-scene)」。照文法，「that monitor」指的是只讀 A + P 的監控器（M4），但 +5.3 是 M7 − M6，比較的對象是已經變低的 M6。對 M4 而言，同一組配對的 M7 − M4 是 −5.5 [−9.9, −1.4]，是變低（`A-25-cr-M7mM4`）。其他文件都附上了這個但書（索引第 116 行、`summary.md` 第 10 與 129 行、報告第 383、389 行），只有最外層的 README 沒有，讀起來像是「影像有幫助」。建議改成：「Adding the later images to the first-image monitor (M7 − M6) improves at mid-episode on cross-scene pairs (…); against the monitor without images (M7 − M4) it is lower across scenes (−5.5 [−9.9, −1.4]) and cannot be distinguished from zero within a scene (−3.1 [−7.7, +1.3]).」

**M2. 報告 A.6（`main.tex` 第 572 行）與摘要第 (7) 項（第 63 行）把「沒有在任何配對下改善」延伸到 π0.5。** A.6 寫的是「the first image did not improve a monitor … under any pairing and lowered it at mid-episode, on SmolVLA and π0.5」。π0.5 只做了同場景配對：F 區塊 74 列全部是 within-scene，追加約定的更動紀錄 2 也把 cross-scene 列為未做的補充。所以「under any pairing」只對 SmolVLA 成立。摘要把 π0.5 的 −18.8 放進同一句，也會讓人以為 π0.5 有比較過各種配對。建議把 A.6 改成「… under any pairing on SmolVLA and within a scene on π0.5, and lowered it at mid-episode on both」。摘要可以在括號中寫明「within a scene」。注意：正文已經寫滿到第 8 頁，摘要多一行就可能把正文推到第 9 頁，改完要重新確認頁數。

**M3. 海報第 8 區塊的圖說少了 same-task 的配對數與場景數（`poster.tex` 第 253 行）。** 圖中每個差值有三個符號，其中綠色三角形是 same-task。圖說與圖內的面板標題只寫了 within-scene 與 cross-scene 的配對數 / 場景數，沒有 same-task 的 27,252 / 480 與 16,528 / 376（`A-13-st-*`、`A-25-st-*`），也沒有說明 same-task 是兩者的聯集。這不符合團隊檢查清單 (a)。最簡單的改法是在圖說的配對數後面加「same-task (both) 27,252 / 480, 16,528 / 376」。第 8 區塊只剩約 3–4 mm，可能需要在別處省下一行。

**M4. 海報的 ΔUpdate 條目（`poster.tex` 第 263 行）沒有標示未預先約定的內容。** 「the excess needs no true labels」是 B7 未通過之後的排查得到的（`D-diag-*`，未預先約定）。報告 A.3 標了「Not pre-specified」，索引也寫了「事後的排查（未預先約定）」，海報沒有。依規則，未預先約定的內容要標示，而且不能當證據。建議改成「a post-hoc diagnosis (not pre-specified) found that the excess needs no true labels」，或刪掉這半句。

### Minor

- **m1.** 有幾處把第二階段整體說成「數字之前寫定」：AI 協助聲明（`main.tex` 第 469 行，「The follow-up analyses of App. A were fixed in a dated addendum before their numbers」）、摘要的「rules fixed in advance」、`README.md` 第 220–221 行、`complementarity/README.md` 第 20–21 行、海報 Code and limits（第 290 行）。但附錄中的排查（A.3 Diagnosis，B7 未通過後才做）與不需標籤的動作分數（A.4，看過資料後才定義）都不是預先寫定的，附錄本身也這樣標示。建議寫成「the planned follow-up analyses … ; a diagnosis and descriptive statistics added afterwards are marked so」。
- **m2.** 假說 H 的判讀用語不一致：`summary.md` 第 120 行寫「假說 H … 沒有成立」，表的 `D-diag-H` 寫「not established」，索引第 165 行、`07_one_update/results.md` 第 74 與 84 行寫「未確立」，報告寫「not established」，更動紀錄 3 寫「未成立（…只能說它解釋了一部分）」。「沒有成立」容易讀成假說被否定，建議統一改為「未確立」。
- **m3.** `README.md` 第 60 行寫「improved the AUROC under none of the three pairings」，與規則禁止的「improves under no pairing」句型接近。建議依規則改成「did not improve the AUROC under any of the three pairings」。
- **m4.** 報告第 7 節（第 384 行）寫「neither reading supports an improvement」，但第 7 節沒有說明是哪兩種讀法（說明在 A.3）。建議加「(App. A.3)」。
- **m5.** 報告 A.6 寫「The mid-episode gain of continued vision」，但同場景的 +3.3 [−1.1, +7.5] 無法與 0 區分。依措辭規則，寫「the mid-episode difference M7 − M6」比較安全。
- **m6.** 報告 A.4（第 558 行）與海報（第 265 行）寫「the repeat that ends in failure has moved less by mid-episode」，像是每一對都如此。AUROC 71.3 只表示大約七成的配對如此。建議寫「tends to have moved less」。
- **m7.** 報告 A.1 寫「A.2–A.4 re-slice the SmolVLA rollouts」，但 A.3 是訓練新的監控器 U，不只是重新切分。建議改成「re-use」（`summary.md` 寫的是「重新切分與重新訓練」）。
- **m8.** 海報結論框的「later images did not lift it above that monitor」中，「it」指的是什麼不清楚。建議寫成「a monitor that also sees later images was not established above it」。
- **m9.** 報告圖 7 與 `fig_p2_update` 中，「not judged: a control failed」放在 ΔUpdate 列與 c = 13 列之間，可能被讀成是 c = 13 列的標註。圖說寫清楚了，所以不影響判讀。
- **m10.** `docs/progress/STATUS.md` 落後：X4 一列仍是「進行中」，最後一筆紀錄停在 00:37，沒有記錄 P2-index、P2-report、P2-poster、P2-figs 與這次查核。依規定我沒有修改它。
- **m11.** 索引（`docs/experiments/README.md`）的〈查核紀錄〉表沒有列出本檔 `p2_final.md`。
- **m12.** 報告第 8 頁的圖 5（第一階段的 F8 heat map，寬度 0.80）的格內數字在印刷尺寸下大約只有 4–5 pt，很難讀。這是先前就有的問題，不屬於第二階段。
- **m13.** BibTeX 警告「empty year in dinov3」：參考文獻 [3] 沒有年份。
- **m14.** 海報 Code and limits 方框有一個 15 pt 的 overfull hbox，先前就有。目視沒有文字被裁切。
- **m15.** `complementarity/tools/leak_check.sh` 只檢查暫存的變更。單獨在乾淨的工作區執行時，即使通過也不代表檢查過任何東西。追蹤檔案的全面搜尋要另外做（本次已經做了，見第 1 節）。

## 3. 給作者的資訊（不是缺陷）

- **git 歷史中的硬體識別碼**：最早公開的 commit `bf4f462` 有完整的 GPU UUID（`GPU-` 加 36 個字元，屬於兩張卡）。`59cc3b6` 把它們換成占位字串。之後 `60b329a`、`528cc39`、`19217fc` 的稽核筆記中還有一張卡的 8 碼前綴，`b067abd` 把它刪掉了。目前 HEAD 只有占位字串 `GPU-0000…`、`GPU-1111…`，但完整的 UUID 仍然可以從公開的歷史中取得。要徹底移除需要改寫歷史並 force push，這只有作者能決定。
- **一個值得知道的數字**：π0.5 在 c′ = 26 用任務內打亂的標籤重訓後，M6 − M4 是 +6.9 [−0.2, +14.2]（`F-ctl-wt-M6mM4`），和真實標籤的 +7.6 [−0.3, +15.5] 差不多。每次排除一個任務時，真實標籤的 M6 − M4 有 4 / 10 個版本的區間下界高於 0。這和第一階段 ΔVision 與打亂標籤的版本大小相近的情形類似。目前的文件沒有提到，因為依規則它是「無法區分」。要不要加一句由作者決定。
- **對齊方式的敏感度**：在 c′ = 49，π0.5 的 M7 − M4 區間與 SmolVLA 的區間不重疊（`F-sbs-49-M7mM4`）。報告只提到同一時點 M7 − M6 的方向改變。這屬於敏感度分析，不影響五個「重現」的判定。
- **版面餘裕**：報告正文剛好寫滿第 8 頁，海報第 8 區塊只剩約 3–4 mm。M2、M3、M4 的修改可能要在別處刪字。
- **摘要第 (7) 項**用了「ΔUpdate」這個名稱，但摘要中沒有定義它（前一位 agent 已經提過）。
- **server 上的磁碟用量**（`$COMP_WORK` 下，`du -sh`，唯讀查詢）：`pi05` 15G（其中 `frames` 9.7G、`rq3` 4.8G、`feats` 422M）、`frames` 9.8G、`rq3` 5.1G、`ou` 4.0G、`poscontrol` 444M、`feats` 429M、`cache` 333M、`pi05_probe` 278M、`audit_tmp` 195M、`calib` 21M、`out` 18M、`pydeps` 16M、`pairing` 3.3M、`logs` 1.6M、`scratch` 818K，合計約 36G。屬於第二階段的是 `ou/`、`pi05/`（含影像）、`pi05_probe/`、`pairing/`、`out/` 中的 `06_pairing`、`07_one_update`、`08_second_policy`、`09_phase2_summary`，以及 `audit_tmp/` 中的 `x2b_one_update`、`x2c_diagnosis`、`x3_prep`、`sheet`（120M）、`p2_final`。第一階段的是 `rq3`、`frames`、`feats`、`poscontrol` 等。本次查核在 `audit_tmp/p2_final/` 只留下重跑的輸出（884K），複製過去的 clone 已經刪掉。要清理哪些，由作者決定。

## 歷史

- 2026-12-17：第一次最終查核（commit `fea05a7`）。不通過：M1–M4 是措辭與圖說的問題。數字、重建、編譯、版面與清潔度都沒有問題。
