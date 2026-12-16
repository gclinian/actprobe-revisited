# 第二階段交件前的最終查核（P2-final）

**結論（第二次查核，commit `36a39d5`）：不通過，有 1 個 major，沒有 blocker。** 上一次查核的 4 個 major（M1–M4）都已改好，數字、重跑、編譯與報告版面也都沒有問題。剩下的 major 是這次修改帶進來的版面問題：海報右下角 Code and limits 方框的字比方框高，標題超出方框上緣，最後一行超出下緣（見 N1）。刪幾個字讓那段回到 7 行，再重建 `docs/poster.pdf` 與預覽圖就能解決。

查核範圍與上次相同：`docs/report/main.tex` 與 `docs/report.pdf`（摘要第 (7) 項、第 7 節的 Follow-up 段、Reading、Limitations、Conclusion、AI 協助聲明、附錄 A 與其中的圖表）、`docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png`（第 8 區塊與底部兩個方框）、`README.md`、`complementarity/README.md`、`docs/experiments/README.md` 的第二階段部分、`09_phase2_summary/summary.md`、正式結果表與圖，以及它們與 `06_pairing`、`07_one_update`、`08_second_policy`、追加約定和更動紀錄 1–5 的一致性。查核用的程式都是自己寫的，沒有加入版本控制（放在本機的 scratch 目錄與 server 的 `$COMP_WORK/audit_tmp/p2_final/`）。除了本檔，沒有改動任何追蹤中的檔案，也沒有使用 GPU。

## 1. 查了什麼、結果如何

| 檢查 | 結果 |
|---|---|
| 上次的 M1–M4 | **都已改好。** M1：`README.md` 現在寫「to the first-image monitor (M7 − M6)」，也列出 M7 − M4 的 −5.5 [−9.9, −1.4] 與 −3.1 [−7.7, +1.3]（`A-25-cr-M7mM4`、`A-25-wi-M7mM4`）。M2：報告 A.6 寫「under any pairing on SmolVLA and within a scene on π0.5」，摘要加了「(π0.5: within a scene)」。M3：海報圖說加了 same-task 的 27,252 / 480 與 16,528 / 376（`A-13-st-*`、`A-25-st-*`）。M4：海報寫「a post-hoc diagnosis (not pre-specified)」。上次的 minor m2–m9、m11 也改了。 |
| 數字對表 | 用兩種方法比對報告新增部分、海報第 8 區塊與底部方框、三份 README 的第二階段段落與 `summary.md`。(1) 抽出所有「點估計 [下界, 上界]」三元組（報告 120 個、海報 22 個、README 13 個、索引 36 個、摘要 499 個），每組都要在 `official_table.csv` 中有一列的 points 或 0–1 三位小數完全相同。第二階段的部分全部對得上；對不上的 54 組都是第一階段的數字（報告第 380 行以前、海報第 250 行以前、`README.md` 第 50 行、索引第 82 行以前）。(2) 沒有區間的單獨數字逐一查過：都在表中，或是上次已經查過來源的計數（240、3,000、1,500、141、54 / 158、54 / 127、1.6–2.4 倍、成本的 ms 值）。這次新增的數字（README 的 −5.5、−3.1，海報的 27,252 / 480、16,528 / 376）都與表相同。260 列的 points 都是未進位值乘 100 後只進位一次（偏差 ≤ 0.05）。 |
| 抽 25 列回溯來源 | 這次換了一個亂數種子（77017），和上次抽到的列不同。程式依 `source_file` 與 `source_selector` 找回來源列，比對點估計、區間端點、配對數、場景數與 points 的進位。21 列由 selector 唯一選到一列，數值到全精度都相同。`D-diag-bern-uFmuR-seed` 的配對數與場景數照 `note` 的說明取自 `diag_label_schemes.csv` 第 18 列，也相同。3 列是每次排除一個任務的彙總，自己重算後相同。2 列 JSON（`D-B7-i`、`D-diag-leak`）的值也相同。 |
| (a) 圖說 | 報告圖 6、7、8、三張總結圖與海報第 8 區塊的圖，在圖內文字或圖說中都寫了 Policy、監控器輸入、cutoff（呼叫數與環境步）、計分方式、配對數 / 場景數與區間種類。海報圖用面板標題寫 cutoff 與 within / cross 的配對數，用圖說寫 same-task 的配對數。 |
| (b) 探索性與預先約定分開 | 摘要、第 7 節、附錄、海報、README、索引都標示為探索性，沒有任何地方說第二階段是 pre-registered 或 confirmed。仍然有幾處沒有附但書，把第二階段的規則整體說成事先寫定（摘要的「rules fixed in advance」、海報第 8 區塊 Question 的「Rules fixed in a dated addendum before the numbers」、`summary.md` 第 3 行）。這些地方附近都把未預先約定的項目標了出來，所以列為 minor（n5）。 |
| (c) 重用 rollout | 每一處都寫「not an independent validation / 不是獨立驗證」。 |
| (d) ΔUpdate | 每次出現都先寫「not judged / 暫不判定」。B7 (iii) 的未通過（59.6、59.3）和限制都保留在紀錄中。第二種讀法只在報告 A.3 以「side remark recorded after the result」出現一次。沒有任何地方單獨寫「排除 3 點以上的增益」。 |
| (e) 措辭 | 在每份文件中搜尋 improve、replicat、useless、no benefit、confirm、validat、equal、locali[sz]、when the failure、under no、no pairing、none of、established。「improves under no pairing」與「under none of」都不再出現，也沒有任何地方說 vision is useless / works 或監控器定位了失誤時間。發現的問題是 n2、n3、n4。 |
| 說法與證據 | 報告的發現句與支持它們的表列：第 7 節第一句對應 `A-13/25-wi/cr/st-M6mM4`；Reading 對應 `A-13/25-wi-M7mM4` 與 `A-*-wi-M6mM4`；A.2 的「LR 的每個差值區間都包含 0」對應 18 列 `A-LR-*`，都包含 0；A.5 的「五個重現」對應 `F-sbs-26/50-*`，例外是 M7 − M4 在 130 步方向不同；A.6 的「沒有任何有影像的監控器確立高於 M4」對應 A 與 F 區塊所有 M6 − M4、M7 − M4 列，沒有任何一列的下界高於 0。海報的結論框則把「under any pairing」寫成一般性的說法，見 n1。 |
| 內部一致性 | 各處一致的有：B7 的編號 (i)–(iv)、三種標籤做法的名稱、假說 H 的「未確立 / not established」（`summary.md` 已經改了）、「重現」的定義。索引列出的執行時決定與更動紀錄 2–5、B3 都相符。不一致的是 `docs/progress/STATUS.md`：它仍然落後於 repository（X4 一列是「進行中」，最後一筆紀錄是 00:37），見 n7。 |
| 編譯 | 在新的輸出目錄中用 user-space tectonic 分別編譯。**報告**：12 頁，AI 協助聲明在第 8 頁結束，References 從第 9 頁開始，附錄接在後面。log 中沒有未定義的參照或引用，PDF 中沒有「??」。BibTeX 有 1 個警告（dinov3 沒有年份）。**海報**：1 頁 A0，有一個 15 pt 的 overfull hbox，就在 Code and limits 方框（N1）。 |
| 提交的檔案與原始檔是否一致 | 自己編譯的報告與海報，`pdftotext -layout` 的輸出與提交的 PDF 相同；12 頁報告與海報以同一解析度轉成的 PNG 逐位元組相同。用 36 dpi 產生的海報預覽與 `docs/poster_preview.png` 逐位元組相同。 |
| 目視 | 報告 12 頁都用 100 dpi 看過：沒有重疊或裁切；三位作者的中文名字在第 1 頁正確；附錄的圖 6、7、8 看得清楚；圖 7 的「not judged: a control failed」現在在 ΔUpdate 列的正上方。海報看了全頁、第 8 區塊（90 dpi）、圖（150 dpi）與底部兩個方框（90 與 200 dpi），並和 `fea05a7` 的海報比對。第 8 區塊沒有問題，三位作者的名字在標題列正確。Code and limits 方框有問題，見 N1。 |
| 重建 | 從公開 remote 新 clone 一份（HEAD `36a39d5`），不含 `.git` 複製到 server 的暫存目錄，只用 CPU 執行 `p2_summary.py --out`。16 個輸出檔與提交的版本**逐位元組相同**：表、`headline.md`、`tables.md`、`run_info.json`、4 個 `_values.csv`、8 個 PDF / PNG。`complementarity/figures/09_phase2_summary/` 的 8 個檔、`docs/report/fig/` 的 3 個 PDF 與 `docs/poster/fig/fig_p2_pairing_poster.pdf` 也和重跑的結果逐位元組相同。`summary.md` 原樣收錄了 `headline.md` 與 `tables.md` 的全部 303 個表格列。`complementarity/README.md` 重跑清單中的 25 個腳本都存在；抽查的 18 個子命令與選項都在各自的 argparse 中。`p2_summary.py` 的選項是 `--res`、`--out`、`--fig-out`，與文件相符。 |
| Repository 清潔 | `leak_check.sh` 的結束碼是 0，但它只檢查暫存區（m15，未變）。我另外搜尋了 `ea90641..HEAD` 改動過的 232 個檔案。PDF 先抽出文字、資訊欄與 strings，PNG 用 strings。搜尋的樣式有 14 條：私有的 `leak_patterns.txt`（9 條）、主機名稱、使用者名稱、`/home/`、`/mnt/`、e-mail、`GPU-` 加 hex。命中的都不是識別碼：使用者名稱只出現在公開的 GitHub 帳號網址中，作為子字串；兩個 PNG 的壓縮位元組偶然像 e-mail；稽核筆記中的 `/home/`、`/mnt/` 是在描述搜尋的關鍵字；HEAD 中的 `GPU-0000…`、`GPU-1111…` 是占位字串。提交的 PDF 的 metadata 只有 Creator、Producer 與 CreationDate。沒有任何追蹤中的檔案超過 3 MB。工作區乾淨，本機 HEAD、`origin/main` 與 server 的鏡像都在 `36a39d5`。 |

## 2. 發現的問題

### Major（交件前要改）

**N1. 海報 Code and limits 方框的字超出方框（`poster.tex` 第 285–291 行，`docs/poster.pdf` 右下角）。** 這是 `36a39d5` 帶進來的問題。那次把「(rules fixed before its numbers)」改成「(planned analyses fixed before its numbers; later additions are marked)」，段落從 7 行變成 8 行（多出來的一行只有「reported.」）。方框設了 `valign=center`，高度固定，所以多出來的高度平均分到上下兩邊：標題「Code and limits」的上緣超出淡色方框的上緣，「reported.」的 p 的下伸部分超出方框的下緣。`fea05a7` 的版本裡，這些字都在方框內。log 中的 15 pt overfull hbox 也出在這一段。內容沒有被裁掉，但在 A0 印刷尺寸下看得出字壓在方框邊上。建議把這句縮短到 7 行，例如「Section 8 is exploratory (planned analyses fixed before its numbers; later additions marked); one control failed and is reported.」，或刪掉「Code:」那一行之前的 `\vspace{1mm}`。改完後重建 `docs/poster.pdf` 與 `docs/poster_preview.png`（36 dpi），並用 150 dpi 以上的解析度看方框的上下緣。

### Minor

- **n1.** 海報第 8 區塊的結論框寫「The first image did not improve a monitor that reads actions and proprioception under any pairing」，沒有寫 Policy。同一個區塊裡也有 π0.5 的條目，而 π0.5 只做了同場景配對。報告的同一句已經改成「on SmolVLA and within a scene on π0.5」（上次的 M2）。海報區塊的圖說寫的是 SmolVLA，所以照上下文可以讀對，因此列為 minor。建議在結論框加上「(SmolVLA)」。
- **n2.** 海報寫「One fresh frame at call 25」。呼叫從 0 起算，評分的那次是第 c − 1 = 24 次呼叫，報告寫的是「at c = 25」。建議改成「at $c = 25$」。
- **n3.** 報告 A.3 的 Diagnosis 段寫「Truth-free labels … reproduce the elevated level」，但表中的 `D-diag-P1`（truth-free labels reproduce the excess, same top task）是「did not hold」。這句與更動紀錄 3 第 1 點相符；不相符的是 P1 的子條件（最高的任務相同）。讀者對照表時可能以為兩者矛盾。可以加一句「(not with the same top task, so prediction P1 did not hold)」。
- **n4.** 報告 A.3 的「Same scoring, secondary rows, cost」段：「fresh minus M4 is −1.8 [−5.1, +1.4]」放在「Listed, not interpreted:」之前，所以沒有被標成不解讀（表的 `D-25-uFmM4` 寫「not interpreted」）。同一段的「log-loss improvement of the fresh branch +0.018」是 B7 未通過後只列數字的次要列，「improvement」容易讀成有改善。建議把「Listed, not interpreted」移到這段開頭，並寫成「log-loss difference, stale minus fresh」。
- **n5.**（上次的 m1，還剩一部分）摘要第 (7) 項的「rules fixed in advance」、海報第 8 區塊 Question 的「Rules fixed in a dated addendum before the numbers」、`summary.md` 第 3 行，都把第二階段整體說成事先寫定。AI 協助聲明、README、Code 方框已經加了「planned … later additions are marked」。報告正文已經寫滿到第 8 頁，摘要很難再加字。
- **n6.** 報告第 8 頁 Code 段與參考文獻 [3]、[8] 中的網址，用 `\url` 排版後字元之間有空格（「https : / / github . com / …」）。這是第一階段就有的問題，不屬於第二階段，只影響外觀。
- **n7.**（上次的 m10，未變）`docs/progress/STATUS.md` 落後：X4 一列仍是「進行中」，最後一筆紀錄是 2026-12-17 00:37，沒有記錄 P2-index、P2-report、P2-poster、P2-figs、P2-final 與這次的修正。依規定我沒有修改它。
- **n8.**（上次的 m12、m13、m15，未變）報告圖 5（第一階段的 F8 heat map）格內的數字在印刷尺寸下太小；BibTeX 的 dinov3 沒有年份；`leak_check.sh` 只檢查暫存區，在乾淨的工作區通過不代表檢查過任何東西。

## 3. 給作者的資訊（不是缺陷）

- **git 歷史中的硬體識別碼（與上次相同）**：公開歷史中的 `bf4f462` 有兩張 GPU 的完整 UUID，後來的幾個稽核筆記 commit 中還有 8 碼的前綴。HEAD 只剩占位字串。要徹底移除需要改寫歷史並 force push，只有作者能決定。
- **一個值得知道的數字（與上次相同）**：π0.5 在 c′ = 26 用任務內打亂的標籤重訓後，M6 − M4 是 +6.9 [−0.2, +14.2]（`F-ctl-wt-M6mM4`），和真實標籤的 +7.6 [−0.3, +15.5] 差不多；文件沒有提到。在 c′ = 49，π0.5 的 M7 − M4 區間與 SmolVLA 的區間不重疊（`F-sbs-49-M7mM4`）。要不要加一句，由作者決定。
- **版面餘裕**：報告正文剛好寫滿第 8 頁，摘要多一行就會把正文推到第 9 頁。海報第 8 區塊只剩幾 mm。修 N1 時只能縮短 Code 方框的文字，不要動別的區塊。
- **server 上的磁碟用量**（`$COMP_WORK` 下，用 `du -sh` 唯讀查詢）：
  - 合計約 36G：`pi05` 15G（其中 `frames` 9.7G、`rq3` 4.8G、`feats` 422M）、`frames` 9.8G、`rq3` 5.1G、`ou` 4.0G、`poscontrol` 444M、`feats` 436M、`cache` 333M、`pi05_probe` 278M、`audit_tmp` 147M（其中 `sheet` 120M）、`calib` 21M、`out` 19M、`pydeps` 17M、`pairing` 3.3M、`logs` 1.8M、`scratch` 844K。
  - 屬於第二階段的：`ou/`、`pi05/`（含影像）、`pi05_probe/`、`pairing/`、`out/` 中的 `06_pairing`、`07_one_update`、`08_second_policy`、`09_phase2_summary`，以及 `audit_tmp/` 中的 `x1_pairing`、`x2a_*`、`x2b_*`、`x2c_*`、`x3_*`、`sheet`、`fixes`、`final`、`p2_final`。
  - 第一階段的：`rq3`、`frames`、`feats`、`poscontrol`、`calib` 等。
  - 本次查核在 `audit_tmp/p2_final/` 只留下重跑的輸出（不到 2 MB），複製過去的 clone 已經刪掉。要清理哪些，由作者決定。

## 歷史

- 2026-12-17：第一次最終查核（commit `fea05a7`）。不通過：M1–M4 是措辭與圖說的問題（README 把 M7 − M6 寫成對 M4 的改善、「under any pairing」延伸到 π0.5、海報圖說少了 same-task 的配對數、海報沒有標示事後排查）。數字、重建、編譯、版面與清潔度都沒有問題。
- 2026-12-17：第二次最終查核（commit `36a39d5`）。M1–M4 都已改好。不通過：1 個 major（N1，海報 Code and limits 方框的字超出方框，是 `36a39d5` 的修改帶進來的）。數字、25 列回溯（換了亂數種子）、從新 clone 重跑的 16 個輸出檔逐位元組相同、編譯與報告版面都沒有問題。
