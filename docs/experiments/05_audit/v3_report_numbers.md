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

## 2026-12-17 19:49（台北時間，`TZ=Asia/Taipei date`）：第二輪，受稽核的 commit `c83809a`

只看數字。結論：**通過**（沒有 blocker，沒有 major；4 個 minor）。

### 1. 建置與 PDF

- 用 tectonic（`build_docs.sh` 的 cache 與指令）只編 `main.tex` 到新的暫存目錄：成功，19 頁；log 沒有 overfull、沒有 undefined reference 或 citation。
- 我的建置與 `docs/report.pdf` 的 `pdftotext -layout` 輸出完全相同。PDF metadata 只有 Creator、Producer、CreationDate。
- 第 8 頁同時有「Statement on AI assistance」與「References」；第 1–7 頁都沒有。第 1、7、8 頁看過圖（60 dpi）：三位作者的中文名字在第 1 頁，表 3、表 4 在欄內。

### 2. 巨集（自己的格式化程式）

- `main.tex` 共有 641 個巨集呼叫、377 個不同的 id（主文 120 個）。我的程式直接讀 `main_table.csv` 的 value／lo95／hi95 與 `official_table.csv` 的 point／lo95／hi95、n_pairs／n_scenes／n_tasks，乘 100（AUROC、差值、比例）或不乘（計數、距離、ms），用 half-even 進位到巨集的位數再比較；科學記號的檢查值比較尾數與指數：**1,227 個欄位全部一致，不符 0**。AUROC 水準都沒有正負號；差值都有正負號，只有 6 個原始值恰為 0 的（`B-c*-M6-D`、`S-UNS-SAME-S2`、兩個逐任務 D）印成無號的 0.0，符合產生器的規則。
- 293 個 `\Vci` 都組成「值 [下界, 上界]」，在我建置的 PDF 的 `pdftotext` 中全部找到；其餘 `\V` 除了 6 個科學記號（PDF 中為「1.3 × 10−16」等形式，也找到）之外都找到。
- `report_map.md` 第 4 節列出的 id 與實際用到的 id 完全相同（377 個，兩邊都沒有多或少）。

### 3. 主文每個巨集所指的量

逐一對照 quantity、cutoff、population、n、status、reading 欄（摘要到 AI 聲明共 120 個 id）：
- 摘要：`S-UNS-POOL-MEAN` +6.2、`S-UNS-SAME-MEAN` −14.1、`N-G-dfusion` −0.6（c = 13，pre-registered primary）、`A-c13-R-M4` +3.4、`A-c25-R-M4` +7.5、`N-A-13/25-wi-M7mM4` −1.7／−3.1（兩者都無法區分）、`N-G-swap-25` −11.8、「not judged」寫在 `B-c25-LOWMIS-D` +9.3 [−3.5, +20.5] 與 `B-c25-D` +22.6 之前。都對。
- RQ1：S 的每個 split 與平均值、w、task 5 在 split 1 的比例 92.7 %、拿掉 task 5 的 +5.6、其他任務 −17.6 到 −14.0、任務層級區間 [−24.8, +6.4]（有標 not pre-specified）、task-equal −6.7 [−13.9, +1.2]（文字寫「interval contains zero」）、前 29 次呼叫的 +19.8／−12.8、STAC-Single 83.7／77.5、running mean 85.5／81.2（有標 not pre-specified）。都對。
- RQ2：母體 26,062／480／10 與 15,466／340／10；R 三個監控器兩個時點的下界都 > 0；K 在 c = 13 是 −1.5 [−2.5, −0.6]（negative、near zero），c = 25 是 −1.5 [−3.1, +0.0]（無法區分）。第 1 列只給 c = 13 的 M6：我用原始值確認 M7 在 c = 13 的 R 上界是 0.0304，超過 0.03，所以 M7 不符合第 1 列（印出來是 3.0）。逐一排除任務 10／10、3／7 與表相同。
- RQ3：within／cross 的方向、cutoff 與讀法用詞都對；π0.5 的 c′ = 26／50 對應 130／250 步（env_steps 欄）。表 3 的每一格都是對的 id 與 cutoff。B 的 c = 25 有 510／73／9，低錯配一半 327／56。
- 表 4（A 與 B 合讀）的數字與讀法都對。

### 4. 主文直接打的數字

我用程式抽出摘要與第 1–6 節所有不經巨集的數字，逐一追到來源：
- +9.2、−0.0、84–97 %、3.6、four of five、+3.4、+7.2、seven of nine、three of nine、+14.6、−5.8：7d653bc 第 58、59、181、191 行，意思相同。
- 70.9、84.3：第 243、254 行；38.6 %、29.4 %：第 367 行；+1.6 [−0.2, +3.3]（mid-episode ΔFusion）：第 349、367 行。我搜尋了兩張表：沒有一列是這幾個量（`A-c25-OWN-STAC` 也是 84.3，但它是母體 A 的跨場景配對，不是「所有同任務配對」），所以直接打字是允許的。
- 3,000／500、π0.5 1,500 三次、27 checkpoints、bcdd52d、25 calls、RTX 3090、GPU 故障句：舊第 99、335、359、452、454、564 行。2,750／902／500、250／250、68／244／188、105／129／151／115：`foundation/` 的檔案，見對照表第 3 節。圖 2 的 39、7、fold 0、seed 0、16、12：`A/example_two_scenes.csv` 的 summary 列（M4、seed 0：peer_sum 12、peer_count 16）與 `summary.md` 第 112 行。
- 沒有發現推導出的數字或重新進位的數字。

### 5. 附錄與 7d653bc 的逐段數字比對

我寫程式把巨集展開成印出的值，比較各段的數字多重集合：

| 舊段落 → 新附錄 | 舊 | 新 | 結果 |
|---|---|---|---|
| Setup + Reproduction + Audit → C | 200 | 201 | 少 27（移到主文 §2）與 10（「LIBERO-10」改寫到主文 §2）；多 85.5、81.2（STAC 落差的新解釋）與圖 fig15 的 level 2 |
| Replicated Scenes → D | 69 | 71 | 沒有遺失；多 42、85（舊 Limitations 移入） |
| LEVELS → E | 69 | 69 | 完全相同 |
| Complementarity（舊 §7）→ F | 199 | 201 | 沒有遺失（上一輪少的 20 個數字已恢復）；多 25、1,920（舊 Limitations 移入） |
| WAM → H | 91 | 92 | 多 32（舊 Limitations 移入） |
| 舊附錄 A → G | 401 | 402 | 沒有遺失；多 141（舊 Limitations 移入） |

整份舊稿與整份新稿比較：只有 15,500（舊摘要 (3)）與一個 6.3（舊摘要中 LEVELS 的 +6.3；App. E 仍有）不再出現，兩者都列在對照表第 2 節第 2、3 項。
逐句比對（巨集展開、交叉引用正規化後）：除了時態、交叉引用、`=` 的排版、浮動位置與圖寬之外，實質改動只有：STAC 落差的句子（第 2 節第 1 項）、舊結論與建議（第 8、15 項）、AI 聲明（第 9 項）、Setup 的「For §§ we generate our own rollouts」（只是引導句）。對照表都有列。

### 6. 圖檔

三個 fig_v3_*.pdf 在 `docs/report/fig/`、`docs/poster/fig/` 與 `audit/results/final_1223_v3/report_figs/` 逐位元相同（`cmp`）。圖說的配對／場景／任務數都由巨集印出，其餘數字已在第 4 點追到來源。

### 7. Minor

1. `main.tex` 第 61 行（摘要）與第 89 行（表 1）：ΔFusion 的「gain is limited (below 3 points / δ)」沒有說只在 first quarter（mid-episode 是「not enough evidence」）。摘要後面的「The first-quarter fusion ... tests ... were pre-registered」部分限定了範圍。修正：「yet in the first quarter the fusion gain is limited (below 3 points; pre-registered, −0.6)」；表 1：「... is limited (below δ) in the first quarter」。
2. 第 60 行（摘要）：−14.1 只寫「mostly from one task」，沒有說只在 tasks fixed 時為負、任務層級區間包含 0。修正：「... −14.1 same-task (negative with the tasks fixed; the task-level interval contains zero), mostly from one task」。
3. `report_map.md` 第 3 節漏列幾個直接打的數字：§5.4 的「five of six」（舊 386 行）、§1 的「mid-November 2026」（`related_work.md` 時間表）、§2 的「five scene-disjoint folds」與「three training seeds」（舊 120、535 行）、§4 的「of 10 versions」（`A-c13-K-LOTO-NNEG` 的 quantity 欄）。都追得到來源，只是沒有列。
4. 第 184 行：主文濃縮時省略了舊 191 行的「$-3.6$ without the two OpenVLA cells, where the consistency error carries no signal」；App. C 保留原句，所以沒有遺失，只是主文少了這個限定。可以不改。
