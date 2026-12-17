# 稽核：v3 報告的數字（v3_report，`docs/report/main.tex`）

## 2026-12-17 19:25–19:38（台北時間，`TZ=Asia/Taipei date`）

受稽核的 commit：`49845b0`（`docs/report/main.tex`、`docs/report/main.bib`、`docs/report.pdf`、`docs/experiments/10_final_v3/report_map.md`）。
只看數字（巨集、直接打的數字、附錄與 7d653bc 的對照、圖檔、PDF）。

結論：**通過**（沒有 blocker，沒有 major；10 個 minor）。

### 1. 建置

- 我自己用 tectonic（`build_docs.sh` 的 cache 與指令）只編 `main.tex` 到新的暫存目錄：成功，19 頁。
- 編譯訊息有一個 overfull hbox：`main.tex:168: Overfull \hbox (7.23213pt too wide) in paragraph at lines 157--168`（表 2「Status of each analysis」）。工作者的回報說沒有 overfull；這個大於 5 pt 的上限，但在 110 dpi 的第 3 頁上看不出超出欄寬。
- `pdftotext -layout`：我的建置與 `docs/report.pdf` 的文字逐字相同。
- 第 8 頁：左欄先是 "Statement on AI assistance"，之後才是 "References"；主文在第 8 頁結束。
- PDF metadata 只有 Creator、Producer、CreationDate；tex 與 PDF 字串中沒有主機名、絕對路徑或 e-mail。Code 段的 GitHub 網址含帳號名，從 7d653bc 原樣保留（不是新加的）。

### 2. 巨集與自己的格式化程式

- `main.tex` 共有 640 個巨集呼叫（`\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt`），377 個不同的 id；主文（摘要到 AI 聲明）用了 120 個 id。
- 我自己寫了程式，直接讀 `main_table.csv` 的 value／lo95／hi95 與 `official_table.csv` 的 point／lo95／hi95，依 unit 欄重新計算（AUROC 與差值乘 100、half-even 進位到巨集的位數、比較正負號；比例用百分比；距離取三位小數；極小的殘差比較科學記號的尾數；計數與 n_pairs／n_scenes／n_tasks 比較整數）。**377 個 id、640 個呼叫全部一致，不符 0。**
- 286 個 `\Vci` 呼叫都組成「值 [下界, 上界]」的字串，在我建置的 PDF 的 `pdftotext` 輸出中全部找到，缺 0。
- `report_map.md` 第 4 節列出的 id 與實際使用的 id 完全相同（主文 120 個、全文 377 個，兩邊都沒有多或少）。

### 3. 每個主文巨集所指的量（逐一對照 quantity、cutoff、population、status、reading 欄）

- RQ1（§3、圖 1）：S-SEEN／S-UNS 的 POOL、SAME、CROSS、W 都是文字所說的集合與配對；圖說每個 split 的配對數（4,644／4,539／4,000；270／403／384；5,525／5,621／5,184；1,549／673／954）就是各列的 n_pairs。讀法：Seen 同任務「cannot be distinguished」（+1.0 [−9.0, +10.9]），Unseen 同任務在固定任務下為負（−14.1 [−23.4, −3.0]），任務層級區間 [−24.8, +6.4]（not pre-specified，有標）包含 0。task 5 在 split 1 占 92.7 %，該 split 同任務 Δ −37.7 [−56.6, −16.3]；拿掉 task 5 是 +5.6（只有點估計）；拿掉其他任務 −17.6 到 −14.0。STAC-Single 83.7／77.5、論文 85.5／81.2、running mean 85.5／81.2，id 正確。
- RQ2（§4、圖 2）：Own、Peer、R、K 都是母體 A（c = 13：26,062／480／10；c = 25：15,466／340／10）。R 三個監控器兩個時點下界都 > 0；K 在 c = 13 是 −1.5 [−2.5, −0.6]（negative、near zero，文字用詞正確），c = 25 是 −1.5 [−3.1, +0.0]（cannot be distinguished，文字正確，沒有寫成 equal）。第 1 列讀法只給 c = 13 的 M6（Peer 59.3 [54.1, 64.4]、R +1.5 [+0.8, +2.4]，整個區間在 ±3 內），與表中 reading 欄相符。c = 1 的 K +0.2 [−0.2, +0.7]；比較用的 SAFE-LSTM 與 STAC-Single 的 R 都為正。逐一排除任務：c = 13 有 10／10 為負（點估計 −1.7 到 −1.0），c = 25 是 3 負、7 無法區分。舊數字 70.9、84.3、38.6 %、29.4 %、+1.6 [−0.2, +3.3] 都在 7d653bc 第 243、367 行，意思相同；ΔFusion −0.6 [−2.6, +1.2] 是 N-G-dfusion（c = 13，pre-registered primary）。
- RQ3（§5、圖 3、表 3、表 4）：N-A-*-wi-* 都是 within-scene、正確的 cutoff 與差值方向；跨場景的 M7 − M6（c = 25）+5.3 [+1.8, +9.4] 為正、M6 − M4 −10.8 為負、M7 − M4 兩個時點都為負，文字都對。隨機 swap −2.1（c = 13，無法區分）與 −11.8 [−16.3, −7.3]（c = 25，為負）是 pre-registered secondary。B 的表 3 每一格都是對的 id 與 cutoff（c = 25：510／73／9；c = 13：816／106／9；低錯配一半 327／56 與 542／87）。「機制暫不判定」在摘要、圖 3 圖說、表 3 圖說、§5.3 的 Formal reading 段，都寫在 M7 的 D 值之前。逐對正負號（296／90／124）標了 not pre-specified。π0.5：N-F-50-M6mM4、N-F-50-M7mM4 為負，N-F-26 三個差值都無法區分，與文字相符；P-PI05-MAXREP = 3、P-PI05-B-SCENES = 0。ΔUpdate +0.3 [−1.3, +2.0] 寫成 not judged。
- 表 4（A 與 B 合讀）：四列的數字與讀法都對。

### 4. 主文直接打的數字（不經巨集）

我用程式抽出摘要與 §1–6 中所有不經巨集的數字，逐一追到來源：

- +9.2、−0.0、84–97 %、3.6、four of five、+3.4、+7.2、seven of nine、three of nine、+14.6、−5.8：7d653bc 第 58、181、191 行，意思與限定詞相同。
- 70.9、84.3：第 243 行；38.6 %、29.4 %：第 367 行；+1.6 [−0.2, +3.3] 與「not enough evidence」：第 349、367 行。這三個量都不在兩張表中（我搜尋了兩張表所有的 value／point 欄），所以直接打字是允許的。
- 2,750／902／500：`foundation/acceptance.csv` 第 2–4 列；250／250：`structure_seeds_per_scene.csv`；68／244／188 與 105／129／151／115：`structure_scene_mix.csv` 的 E 列與 eligible c=25 列。全部相符。
- 3,000 runs／500 scenes、π0.5 1,500 runs 每個場景三次、5 folds、25 calls、RTX 3090、27 checkpoints、five settings：都在 7d653bc 原文中。
- 圖 2 的初始狀態 39 與 7、fold 0、seed 0、16 條線、12／16：`audit/results/final_1223_v3/A/example_two_scenes.csv` 與 `summary.md` 第 112 行。
- 29 calls 與「task 5 的時間窗最短」：`rq1_safe.md` 第 19、87、132 行。
- 沒有發現推導出的數字（比例、差、和）或重新進位的數字。圖 1 圖說的「task 8」沒有列在對照表第 3 節（minor）。

### 5. 附錄與 7d653bc 的逐段數字比對

我寫程式把附錄中的巨集展開成它們印出的值，再和 7d653bc 對應段落的數字多重集合比較：

| 舊段落 → 新附錄 | 舊數字數 | 新數字數 | 結果 |
|---|---|---|---|
| Reproduction → C.1 | 35 | 35 | 完全相同 |
| Audit（含舊引言圖、Limitations）→ C | 143 | 194 | 沒有遺失；多出的只是舊 Setup 段移入的數字與 STAC 落差的新解釋（85.5／81.2，`S-STAC-RMEAN-*`） |
| Replicated Scenes → D | 69 | 71 | 沒有遺失；多 42、85（舊 Limitations 移入，對照表第 2 節第 7 項有列） |
| LEVELS → E | 67 | 67 | 完全相同 |
| Complementarity（舊 §7）→ F | 194 | 174 | 遺失 20 個數字，見下 |
| WAM → H | 91 | 92 | 多 32（舊 Limitations 移入） |
| 舊附錄 A → G | 378 | 379 | 沒有遺失；多一個 141（由巨集印出，同一個量） |

舊 §7 中刪掉的是兩段：「Follow-up: vision beyond actions (exploratory)」（−6.4 [−10.6, −2.1]、+3.3、ΔUpdate +0.3 [−1.3, +2.0]、π0.5 −18.8 [−26.8, −10.5]）和「The follow-up does not change this reading ...」（M7 − M4 −1.7 [−5.4, +2.1]、−3.1 [−7.7, +1.3]）。這些數字與意思都還在新 §5.1、§5.4 與 App. G 中（以巨集印出），所以內容沒有遺失；但 `report_map.md` 第 2 節沒有列出這兩段的刪除（minor）。其他舊句子除了交叉引用、時態與 `=` 的排版之外沒有改動。

### 6. 圖檔

`docs/report/fig/` 的 fig_v3_safe.pdf、fig_v3_replacement.pdf、fig_v3_visual.pdf 與 `audit/results/final_1223_v3/report_figs/` 中的檔案逐位元相同（`cmp`）。三個圖說中的數字都由巨集印出（配對／場景／任務數），或是第 4 點已追到來源的例子數字。

### 7. Minor（都不影響「通過」）

1. `main.tex` 第 157–168 行（表 2）：overfull 7.2 pt，超過 5 pt 的上限。修正：把欄寬改成 `L{0.36\linewidth}L{0.38\linewidth}l`，或把 "Where" 欄的 `\ref{sec:rq1}--\ref{sec:rq3}, App.~\ref{app:v3}` 拆成兩行。
2. 摘要依 pdftotext 是 286 個字，任務要求大約 230 個字以內。
3. 第 194 行：running-mean 的 AUROC（`S-STAC-RMEAN-SEEN/UNS`，表中地位 not pre-specified, descriptive）本身沒有標地位；第 559 行（App. C）也一樣。修正：「that variant reproduces the published values (85.5 / 81.2; not pre-specified, descriptive)」。
4. 第 191 行：「Two sensitivities keep the direction: task-equal weighting gives −6.7 [−13.9, +1.2]」——區間包含 0。修正：「... gives −6.7 [−13.9, +1.2] (same sign, but it cannot be distinguished from zero)」。
5. 第 211 行：舊句寫的是「disagree on 38.6 % of the pairs in the first quarter」，新句少了「in the first quarter」。修正：補回這個限定詞。
6. 第 74 行：「lowers it by −11.8 [−16.3, −7.3]」是雙重否定。修正：「changes its within-scene AUROC by −11.8 [...]」。
7. 第 61 行（摘要）：「fusing them gave a limited gain (pre-registered; −0.6)」聽起來像是有一個小的正增益。修正：「fusing them did not add 3 points or more in the first quarter (pre-registered; −0.6: the gain is limited, below δ)」。
8. 第 297 行：「At c = 13, D is +4.6 [−2.3, +11.5]」沒有讀法用詞。修正：補上「, which cannot be distinguished from zero」。
9. 第 1034–1045 行（表 B 逐任務）：`B-c*-D-TASK-*` 的地位是 not pre-specified，圖說只寫 "descriptive"。修正：「(point estimates; not pre-specified, descriptive; ...)」。第 306 行的 `P-PI05-*` 兩個計數也是 not pre-specified，可以加上同樣的標示。
10. `report_map.md`：第 2 節漏列舊 §7 被刪的兩段（見第 5 點）；第 3 節漏列圖 1 圖說的「task 8」（來源：`rq1_safe.md` 第 64 行）。另外第 262 行 M6 控制的「D exactly 0.0」寫在 Formal reading 段之前；它不是 M7 的 D，所以我不算違規，但若要完全照字面，可以把這句移到 Formal reading 段之後。
