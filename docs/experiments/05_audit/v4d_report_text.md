# 查核紀錄：報告修訂第一輪的用詞與規則（V4 診斷，W）

- 查核者：v4dtext（獨立查核，未參與產出）
- 對象：commit `d9caa70` 的 `docs/report/main.tex` 與 `docs/report.pdf`，對照 `174974c` 的 `main.tex`；計畫 [`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 0、2、3、5、6 節與第 8 節的日期行；組內補充文件的第 1 節與第 5 節；[`PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md) 第 2 節（用詞）與第 3.5、3.7 節。
- 性質：被查核的報告新增內容全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出。本查核不改變任何判定：G(Hybrid)、I、Δ7 仍暫不判定。本查核沒有看任何 r ≥ 1 的置換 replicate，也沒有看新的 ReAP 折。
- 寫定時間：2026-12-20 16:54（台北時間）
- **結論：不通過（1 個 major，6 個 minor，3 個 nit）。** 這個 major 是附錄 A.1 的一句定義性敘述，修一句即可，不影響任何數字或判定。

## 1. 查了什麼、怎麼查

1. **完整 diff。** 讀了 `git diff 174974c d9caa70 -- docs/report/main.tex` 的每一行（12 行刪除、170 行新增）。`d9caa70` 只改了 `main.tex` 與 `docs/report.pdf`；`d9caa70` 之後這兩個檔沒有再變。
2. **巨集與結構。** 用自己的 script（scratch，不 commit）比對兩版所有 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt` 的呼叫：174974c 的 810 個（巨集, id）組合全部仍在（新版 915 個），沒有遺失的 id，也沒有遺失的 `\label`。RQ1–RQ3、`Stage~1..3`、`Limitation` 的出現次數不變；「pre-regist」29 → 33、「not judged」50 → 59、「exploratory」37 → 44（只增不減）。
3. **數字與讀法。** 從 `docs/report/*numbers*.tex` 解析出每個被呼叫的 id 的值（89 個 VD id 與 Table 8、摘要用到的 V3/V4 id），逐一核對文字中的讀法字；對 Table 8 與 K.2 的條件敘述，另讀 `audit/results/final_1223_v4/diagnostics/aggregation.csv` 的未進位值、`aggregation/variation.csv`、`swap/loto.csv` 與 `12_v4_diagnostics/reap.md`。
4. **PDF。** 用 `complementarity/local/tex/build_docs.sh` 在 scratch 重新編譯：32 頁；`main.log` 中 0 個 undefined、0 個 Overfull（只有 14 個 `h` float 改成 `ht` 的警告）；重編的 PDF 文字與 commit 的 `docs/report.pdf` 以 `pdftotext` 比對完全相同。把第 1、4、5、6、7、10、11、30、31、32 頁轉成 PNG 逐頁看過。
5. **用詞與隱私。** 對新增的 171 行搜尋禁用字（leverage、delve、quietly、load-bearing、honestly）、equal / no difference / no effect / useless、emoji，以及 `hosts.env` 的各個值、使用者名稱、絕對路徑、`@`、`$COMP_WORK`、tmux session 名稱（值沒有印出）。PDF 的 metadata 也看過。

## 2. 逐項結果

### (1) 摘要（決定 A 與補充文件第 5 節）

- 開頭的問題保留，加了「same task, same initial scene, same observation time」。Stage 1 的句子與兩個 SAFE 數字（+6.2、−14.1）保留。
- Stage 2：Mid 的 M7 − M4 = \Vci{N-A-25-wi-M7mM4}（−3.1 [−7.7, +1.3]），讀作「cannot be distinguished from zero」，與區間相符；Early 值放在括號內。Fusion（−0.6，limited, below 3 points）與 continued vision（−1.9；只限預先約定的 LSTM；stricter reading 下 not judged 並寫了原因；shuffled labels −1.8）都保留。換影像的句子用了決定 A 的寫法（sensitivity has not turned into a clear predictive advantage）。
- Stage 3：motion 73.4（descriptive）；ReAP 高於 M7（+4.7 [+0.3, +9.2]，下界 > 0，「above」正確）、與 M4 無法區分（+1.6 [−2.6, +5.6]），寫明是 whole methods 的比較；「A label-permutation control did not pass, so the effect of a same-scene ranking term is not judged」，摘要中沒有 I 的數字。預先約定／探索性的句子與「Sensitivity to images is not the same as predictive gain from images」保留。swap D 已移出摘要，仍在正文。
- 沒有超出判讀的宣稱。缺點見 minor 1、2。

### (2) 暫不判定的量沒有讀法字或效果動詞

- 全文搜尋 I、G(Hybrid)、Δ7、ΔUpdate、analysis B mechanism：正文、Table 3、Table 8、Table 33（標 †）、K 節都只寫值與「not judged」，沒有 above / below / cannot be distinguished，也沒有 improve、reduce 之類的動詞。摘要中「the effect of a same-scene ranking term is not judged」的 effect 是被判定的對象，不是效果動詞。
- Table 33 中 last5 的真實標籤 I（+4.7 [+0.8, +8.3]）區間在 0 之上，文字沒有給讀法，表註寫明「these rows get no reading word in any column」，符合規則。
- 沒有把「cannot be distinguished」寫成 equal、no difference、no effect；沒有「Vision is useless」。「the same」只用於設計條件（same task、same pairs、same resamples）與程式重現，不用於兩個估計值。

### (3) 第一次提到時寫明控制狀態

- ΔVision（stricter reading）：第 4 頁的句子寫明原因（Mid、logistic regression、各任務方向不一致），與附錄 F 的原文（+3.3、+0.8 / −0.4、4 正 6 負）一致，並指向 Table 8。
- ΔUpdate：寫明「its shuffled-label control failed」，與附錄 G.4 的 check (iii) 一致（paired part +0.3 [−2.9, +4.0] 通過；level part 下界 55.5、55.4 高於 50，未通過）。
- analysis B 的機制：寫明「No control failed here」，是事先寫定的判讀表讓問題保持開放；和控制失敗分開。正文的「only if」敘述是判讀表第 1、2 列的必要條件，正確。
- E1：三個暫不判定的量在 E1 段落只說明一次（「all three for this one reason」），條件 (b)、(c)、(d) 的 M7 未通過與數字相符（−6.2 [−11.2, −1.1]、−7.0 [−12.7, −1.2]、−4.3 [−8.5, −0.0]）；(a) 的下界 49.3、42.9 不高於 50；M4 的 (d) +2.7 [−1.0, +6.3] 含 0。結論段只引用這個失敗，沒有再展開。Table 3 的表註也寫了原因。
- Table 8 的每一列（ΔVision、ΔUpdate、B 的兩個 cutoff、A 的 K、E1 控制 (a)–(d)、G(Hybrid)、I、Δ7、E2 外洩檢查）都有控制或規則、完整判準、觀察值（巨集）、狀態與出處。判準與 `PLAN_1223_V4.md` 第 3.5 節（G(Hybrid) 要 (a)(b)；I 要 (a)(b)(c)；Δ7 要 (a) 與 M7 的 (d)）一致；E2 外洩檢查標「described only, no pass rule」，引用的 19 December 16:43 在 V4 計畫第 8 節找得到。
- 例外：A.1 的引言對 analysis B 的定義性說明有誤（major 1）。

### (4) ReAP − M4 的不精確

- E2 段落新增的一句寫明區間含 0 是因為估計不夠精確，上界 \Vhi{V4-E2-REAPmM4}（+5.6）超過 3 points，所以不排除實務上有意義的增益，並寫明這和控制失敗不同。讀法仍是 cannot be distinguished from zero，緊接著的 whole-method 限制（沒有無影像版本、encoder、輸入、目標、選模都不同，不能歸因於影像）原樣保留。結論段的對應句也一致。A.1 引言也把它與控制失敗分開，沒有列進 Table 8。

### (5) 配對分解的句子

- 第 4–5 頁的句子標了「A post hoc split (App. K.1)」，數字是 \V{VD-SWAP-B}（+11.0）、\Vci{VD-SWAP-C-B}（−1.7 [−4.3, +0.6]）、\Vci{VD-SWAP-B-A}（−11.6 [−18.6, −5.7]），與補充文件（+11.00、−1.74 [−4.34, +0.64]、−11.61 [−18.56, −5.66]）一致；寫明「this is not a causal decomposition」與樣本組成的改變；沒有判斷模型是否辨認具體失敗。K.1 的限制段另寫明被排除的配對沒有低錯配版本、接收者配對的篩選依賴資料，以及「whether the monitor recognises specific failures stays not judged」。
- K.1 中 B − A「below zero」、C − B「cannot be distinguished from zero」、正式重抽下「the same readings」都與兩種區間相符（正式重抽：B − A [−19.6, −4.9]、C − B [−4.5, +0.8]、C − A [−21.7, −6.0]）。逐一剔除任務的敘述（每個點估計都低於 0）與 `swap/loto.csv` 相符（B − A −0.136 至 −0.084，C − B −0.030 至 −0.006，C − A −0.167 至 −0.091）。A、C 用 V3 正式區間，新列用補充文件的重抽，符合決定 E。

### (6) 新附錄 K

- 開頭先寫地位：post hoc、exploratory、在 V4 結果之後；計畫在 2026-12-20 15:43 寫定並 commit，早於它的數字；V4 判讀不變；不把置換的 I 從真實的 I 減掉；不以任何聚合取代原指標（running max）。和計畫第 0 節一致。
- K.2 明寫只有一組置換、只作描述、不下「the result is sensitive to the aggregation」之類的標籤；訓練本身用了最大 logit，所以不能說偏移來自評估端；原指標不取代。沒有給任何一組置換加上「偏移來自評估端」的標籤。
- K.2 的描述與資料相符：max 下三個 seed 的 I 都是負的（−5.5、−7.2、−8.3），其他三種有正有負；last、mean、last5 下 (a) 不成立（last：M4 下界 52.6、M7 53.7；mean：M4 下界 51.2；last5：50.6、53.1），(b)–(d) 都含 0（`aggregation.csv` 的未進位值）；真實標籤下除 Hybrid M4 的 mean（0.7035 對 max 0.7043）外，其他三種聚合的點估計都大於 max；variation 的比例（真實標籤 0.56–0.65，置換與 Bernoulli 0.44–0.52）支持「most pairs」與「about half or fewer」。
- K.3 的程式檢查寫明「inferred from code, not tested」，與 `reap.md` 第 1 節一致（318 個目標為 1 的樣本全部是 25 次內結束的真成功的最後一次呼叫；真實標籤下沒有；置換模型的成功端從 call 13 起較高）。K 的開頭也寫明 ReAP 的檢查沒有經過獨立重算（`05_audit/` 中確實沒有 ReAP 的查核紀錄；swap 與 aggregation 的查核都是通過）。
- 沒有提到正在執行的 replicate 或 ReAP 四折，沒有 placeholder（搜尋 replicate、running、TODO、TBD、placeholder 等，只出現「running maximum」）。

### (7) 沒有遺失

- 所有舊巨集呼叫都在（見第 1 節第 2 點）。Limitations 段只增加一句（App. K 是 post hoc），舊句子全部保留。預先約定的敘述、RQ 編號、三段結構、判讀規則都在。附錄的總覽與時間表各加一行。
- 摘要中刪掉的內容都是決定 A 指定移出的（swap D、I 的數字），但有兩處限定語在摘要中不見了（minor 1、2），正文仍保留。

### (8) PDF

- 32 頁（174974c 是 29 頁）。正文在第 7 頁結束：AI statement 在第 7 頁右欄，References 從同一欄開始。0 undefined、0 overfull。
- 第 1、4–7 頁：摘要、Fig. 2、Table 2、Table 3、方程式都完整，沒有被切掉。第 10–11 頁：A.1 與 Table 8（table*）完整。第 30–32 頁：K 節、Table 32–35 完整；第 32 頁下半有空白，Table 35 因 `\resizebox` 字很小（nit 3）。

### (9) 文體

- 新增文字是平實的英文短句。沒有禁用字，沒有 emoji。

### (10) 隱私

- 新增的 171 行沒有 host 名稱、`hosts.env` 的任何值、使用者名稱、絕對路徑、e-mail 或 tmux session 名稱（`@` 只出現在 LaTeX 的 `@{}`）。「RTX 3090」是 GPU 型號，174974c 已經在附錄中出現，不是硬體識別碼。PDF metadata 只有 LaTeX / xdvipdfmx 與建立時間。commit `d9caa70` 的訊息也沒有私人識別資訊。

## 3. 發現

### Major

1. **附錄 A.1 對 analysis B 的定義錯了。** 引言寫：「A *rule that leaves the question open* (the mechanism of analysis B; $K$ at $c=13$) means that every check ran as planned, but no row of the reading table fixed in advance applies.」對 K 這句正確（Table 5 的表註：「a case without a row」）。對 B 不正確：前一頁的 Table 6 與附錄 A 的原文（「the fourth row applies at both cutoffs」）都寫判讀表的第 4 列「mechanism not judged」**有適用**。Table 8 自己的判準欄也寫「Otherwise row 4: mechanism not judged」。所以這句和同一份報告的 Table 6 互相矛盾。狀態（not judged、不是控制失敗）本身沒錯，數字也沒錯。建議改成例如「every check ran as planned, but no row of the reading table that allows a reading applies (for B the fall-back row 4, 'not judged', applies; for $K$ at $c=13$ no row applies)」。

### Minor

1. **摘要中換影像的數字少了 cutoff，且把 AUROC 的差寫成「score」。** 「Replacing the frames changes the monitor's score (\V{N-G-swap-25})」跟在「In the first quarter …」兩句後面，讀者會以為 −11.8 是 Early 的值；它其實是 Mid 的 within-scene AUROC 差（Early 的 swap 是 −2.1，無法區分）。174974c 的摘要有「at mid-episode」與「within-scene AUROC」。決定 A 給的就是這個寫法，但加上「At mid-episode」與「its within-scene AUROC」不增加長度多少。
2. **摘要少了 ReAP 的歸因限制，也少了 motion score 的 cutoff。** 舊摘要寫「these compare whole methods and cannot be attributed to images or to any single factor」；新摘要只剩「a comparison of whole methods」，緊接在「above the original multimodal LSTM」之後，讀者可能把差額歸因於影像。限制在正文與結論都還在，所以不算遺失，但補補充文件第 1 節的「兩者都無法單獨歸因於影像」較安全。motion score 的句子也拿掉了「at mid-episode」與「label-free」。
3. **K.2 的條件敘述用了報告中沒有印出的數字。** 「condition (a) … fails under last, mean and last5, where a permuted hybrid monitor has its lower bound above 50, while (b)–(d) hold」：mean 下 (a) 不成立的是 Hybrid M4（下界 51.2），Table 34 沒有列 M4；而表中 mean 的 Hybrid M7 下界印成「50.0」（未進位 0.4996，不高於 50），讀者會以為是它。(d) 用到的置換 Δ4、Δ7 也沒有列出。敘述本身與 `aggregation.csv` 相符，但讀者無法從報告核對。建議在 Table 34 加 Hybrid M4（及 Δ4、Δ7）兩三列，或寫明出處。
4. **K.3 對 App. J.2 長度描述的轉述不完整。** K.3 寫「the earlier post hoc description in App. J.2 did not support the length path」；App. J.2 的原文與 V4 計畫第 8 節（12/20 00:47）是「not supported but not ruled out」。只寫一半，讀起來像排除了這條路徑。
5. **ReAP 的表註與正文不一致。** Table 35 的表註寫「described only, no reading」，K.3 正文卻寫「The permuted-label model has intervals below 50 under all three aggregations」，用了讀法字「below」。`reap.md` 也寫「只作描述，不加讀法」。這不是暫不判定的量（E2 正文本來就說外洩檢查 below chance），所以不算違規，但兩處應一致：改成「upper ends at 43.4, 45.5 and 40.4」之類的描述，或把表註改掉。
6. **正文 ΔVision 的原因句容易讀反。** 「under a stricter reading it is not judged, because its directions are inconsistent … and the pre-registered rule leaves a question with a failed check not judged」：前半句才說預先約定的讀法是 limited，後半句又說預先約定的規則讓它不判定。A.1 與 Table 8 的說法（只有 stricter reading 把不一致的方向算成未通過的檢查）是清楚的；正文可改成「because the stricter reading counts its inconsistent directions … as a failed check, and a failed check leaves a question not judged」。

### Nit

1. Table 33 的「$I=G(\text{Hybrid})-G(\text{BCE})^\dagger$」，† 排在 G(BCE) 上，看起來像是 G(BCE) 暫不判定。把 † 放在整列名稱之後。
2. `docs/report/v4d_numbers.tex` 依產出者自己的說法已經過期（`--check` 因 `init_reference.csv` 不通過）；報告用到的 id 不受影響。這不是 writer 的檔，交給巨集的負責人。
3. Table 35 因 `\resizebox{\linewidth}` 字比其他表小很多；第 32 頁下半是空白。可以拿掉 `\resizebox` 或改成 `table*`。

## 4. 判定

**不通過（not pass）**：1 個 major（附錄 A.1 對 analysis B「no row applies」的敘述與 Table 6 矛盾）。改一句即可；不需要改任何數字、巨集或判定。其餘項目：決定 A–F 都有做到；暫不判定的量沒有讀法字或效果動詞；控制失敗與「規則讓問題保持開放」、與「估計不精確」分開寫；配對分解標了 post hoc、不是因果、沒有判斷模型是否辨認失敗；新附錄標了事後、探索性、只作描述，沒有取代原指標，沒有提到正在執行的工作，沒有 placeholder；舊巨集、限制、預先約定、RQ 編號、三段結構都在；32 頁、正文在第 7 頁結束、0 undefined、0 overfull；文體與隱私沒有問題。

本查核在 scratch 中重建 PDF 並轉成 PNG，這些輸出都沒有 commit。

## 第二輪：修訂 `ad4295b` 的查核（數字與用詞一起看）

- 查核者：v4dround2（獨立查核，未參與產出）
- 對象：commit `ad4295b`（`docs/report/main.tex`、`docs/report.pdf`、`docs/report/v4d_numbers.tex`、`docs/poster/v4d_numbers.tex`），對照 `d9caa70` 與 `174974c`；兩份第一輪查核（本文件上半與 [`v4d_report_numbers.md`](v4d_report_numbers.md)）的全部發現。
- 性質：被查核的內容全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出。本查核不改變任何判定：G(Hybrid)、I、Δ7 仍暫不判定。本查核沒有看任何 r ≥ 1 的置換 replicate，也沒有看新的 ReAP 折。
- 寫定時間：2026-12-20 17:01（台北時間）
- **結論：通過（0 個 major，0 個 minor，2 個 nit）。**

### R2.1 查了什麼、怎麼查

1. **完整 diff。** 讀了 `git show ad4295b` 的每一行。`ad4295b` 只改這 4 個檔；`main.tex` 改了 18 行，`v4d_numbers.tex` 兩份各只加了 108 行 `VD-INIT` 巨集與 `init_reference.csv` 的來源標頭，刪掉的只有「Not there yet (skipped): init_reference.csv」一行。沒有任何既有巨集的值改變。兩份 `v4d_numbers.tex` 逐位元相同。`ad4295b` 之後這些檔沒有再變（HEAD 即 `ad4295b`）。
2. **巨集呼叫。** 用自己的 script（scratch，不 commit）比對 `174974c`、`d9caa70`、`ad4295b` 三版的 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt` 呼叫（跳過註解）：`174974c` 與 `d9caa70` 的每一個（巨集, id）組合在 `ad4295b` 都還在，沒有任何呼叫次數減少，`\label` 也沒有遺失。新增的只有 Table 34 的 12 個 `\Vci`（`VD-AGG-PERM-{MAX,LAST,MEAN,LAST5}-{HYB-M4,D4,D7}`）與 K.3 的 3 個 `\Vhi`（`VD-REAP-{MAX,LAST,MEAN}-PERM-F0S0`）。
3. **新數字。** 以 Python 的 `csv` 與 `Decimal`（half-even，進位一次）自己讀 `audit/results/final_1223_v4/diagnostics/aggregation.csv` 與 `reap/aggregation.csv` 的未進位值，和 `v4d_numbers.tex` 的巨集逐格比對：置換標籤下四種聚合的 Hybrid M4、Hybrid M7、weight-0 M7、G(Hybrid)、I、Δ4、Δ7 共 28 列 × 3 個值全部一致；ReAP 置換模型的上界 43.4（0.43376）、45.5（0.45456）、40.4（0.40368）一致。
4. **`--check`。** 在本機重跑：`v4d_report_numbers.py --check` 通過（1250 個巨集、516 個 id；兩份檔案都是最新且相同；414 個印出值等於 `*_pts`；與 v3/v4 的數字檔沒有共用 id；`main.tex` 有 126 個 `VD-` 呼叫、101 個 id，全部有定義）。`v4_report_numbers.py --check` 與 `v3_report_numbers.py --check` 也都通過。
5. **PDF。** 用 `build_docs.sh` 在 scratch 重新編譯：32 頁，`main.log` 中 0 個 Overfull、0 個 undefined；重編的 PDF 與 commit 的 `docs/report.pdf` 以 `pdftotext -layout` 比對文字完全相同；文字中沒有 `??`，也沒有漏出的巨集名稱。**正文在第 7 頁結束**：第 7 頁右欄是 AI statement，References 從同一欄開始，第 8 頁是 References 的續頁，附錄 A 從其後開始。把第 1、7、10、11、30、31、32 頁轉成 PNG 看過。
6. **隱私與用詞。** 對 `ad4295b` 的內容 diff 與 commit 訊息搜尋 `hosts.env` 的各個值、使用者名稱、絕對路徑、e-mail（值沒有印出）：0 筆。新增行沒有禁用字、equal / no effect / no difference / useless，沒有 emoji。

### R2.2 第一輪各發現的處理

| 第一輪發現 | 現在的 `main.tex` / PDF | 結果 |
|---|---|---|
| Major（A.1 對 analysis B 說沒有任何一列適用） | 改為「no row … that allows a reading applies: for the mechanism of B the fall-back row~4 (mechanism not judged) applies at both cutoffs, and for $K$ at $c=13$ no row applies」。與附錄 A（「the fourth row applies at both cutoffs」）、Table 6、Table 8 判準欄（「Otherwise row 4」）、Table 5 表註（「a case without a row」）一致。 | 已修正 |
| 摘要換影像的句子（兩位查核者） | 「At mid-episode, replacing the frames changes the monitor's within-scene AUROC (\V{N-G-swap-25})」；PDF 印 −11.8，是 Mid 的值。 | 已修正 |
| 摘要 motion score 的 cutoff 與 label-free | 「A simple label-free recent-motion score already reaches 73.4 within a scene at mid-episode (descriptive)」；`PG-b-c25-…` 是 c = 25。174974c 的摘要也寫 label-free。 | 已修正 |
| 摘要 ReAP 的歸因限制 | 「these compare whole methods and cannot be attributed to images」；正文與結論仍保留「or to any single factor」。 | 已修正 |
| 正文 ΔVision 的原因句 | 「under a stricter reading, which counts its inconsistent directions (Mid, logistic regression, tasks) as a failed check, it is not judged, because a failed check leaves a question not judged」；預先約定的讀法（limited）留在同一句前半，不再互相矛盾。 | 已修正 |
| analysis B 段的區間來源 | 在 \Vci{VD-SWAP-B-A} 後加「(intervals of these two differences from the review's resampling, App.~K.1)」；Table 32 表註與 K.1 都用「the review's resampling」這個說法，讀者找得到。 | 已修正 |
| K.2 的條件敘述無法從表核對（兩位查核者） | Table 34 加了置換的 Hybrid M4、Δ4、Δ7（四種聚合）；表註說明各列對應 (a)–(d)，mean 的 Hybrid M7 下界印成 50.0 但進位前低於 50（0.49959），−0.0 是進位前低於 0（max 的 Δ7 上界 −0.000185）；正文加「(under mean only the hybrid M4)」。我自己核對：last 下 (a) 的 M4、M7 下界 52.6、53.7；mean 只有 M4 的 51.2 高於 50；last5 是 50.6、53.1；三種聚合下 G(Hybrid)、I、Δ4、Δ7 的區間都含 0。敘述正確，且現在可從 Table 34 直接核對。 | 已修正 |
| K.3 只轉述 App. J.2 的一半 | 改為「found the length path not supported but not ruled out」，與 App. J.2 原文（「it is not supported but not ruled out」）及 V4 計畫第 8 節 12/20 00:47 的紀錄一致。 | 已修正 |
| Table 35 表註與正文不一致 | 正文改成只列上界 \Vhi{VD-REAP-…-PERM-F0S0}（43.4、45.5、40.4），不再用讀法字；與表註「described only, no reading」一致。 | 已修正 |
| `v4d_numbers.tex` 過期 | 用既有、未修改的 script 重新產生；只加了 `VD-INIT` 與來源標頭；`--check` 通過（見 R2.1 第 4 點）。 | 已修正 |
| Nit：Table 8 外洩檢查的出處 | 「V4 plan, Sec.~4.3 (details fixed 19 December, 16:43)」；`PLAN_1223_V4.md` 第 4.3 節是外洩檢查的規則，第 8 節有 2026-12-19 16:43 那一行。 | 已修正 |
| Nit：Table 8 的 −0.0 | 表註加「An interval end printed as −0.0 lies below zero before rounding (as in Table 28)」；Table 28 的表註確有同樣說明。 | 已修正 |
| Nit：Table 33 的 † 位置 | † 移到整個 I 列名稱之後。 | 已修正 |
| Nit：Table 35 的 `\resizebox` | 改成 `table*`，沒有 `\resizebox`，字的大小與 Table 33、34 相同。 | 已修正 |
| Nit：摘要拿掉「or to any single factor」 | 依決定 A；現在至少保留「cannot be attributed to images」，完整限制在第 5 節與結論。 | 可接受 |

### R2.3 修訂後新增或改變的句子

- 每一個新數字都是巨集，id、母體（815 對、151 場景；ReAP fold 0 的 170 對）與標籤方式都正確。
- 沒有暫不判定的量得到讀法字或效果動詞：Table 34 中置換標籤的列只作描述；K.2 寫明「this is a computation, not a new reading」；Table 33 的 G(Hybrid)、I、Δ7 仍標 †。
- 沒有遺失任何限制、預先約定的敘述、RQ 編號、三段結構或狀態說明；結論段仍有「cannot be attributed to images or to any single factor」。
- `docs/poster/v4d_numbers.tex` 也一起 commit 了。它是同一支 script 產生的逐位元相同副本，屬於本輪診斷新增的檔案（`452cfb0`），`poster.tex` 沒有 `\input` 它，也沒有被改，所以海報的輸出不受影響。產出者在 deviations 中寫明了這一點；不算違反規則。

### R2.4 發現

Major：無。Minor：無。

Nit：

1. 產出者的修訂報告寫「all 111 VD- calls (89 ids) in main.tex are defined」，這是修訂前的數字。修訂後 `--check` 印的是 126 個呼叫、101 個 id（多了 Table 34 的 12 個 id 與 K.3 的 3 個 `\Vhi`），全部有定義。這只影響給協調者的報告，不在任何追蹤的檔案中。
2. 第 32 頁三個 `table*`（Table 33–35）之間空白很大。這只是版面問題，沒有內容被切掉，產出者已在 deviations 中說明。

### R2.5 判定

**通過（pass）**：0 個 major，0 個 minor，2 個 nit。

- 第一輪的 1 個 major、兩位查核者的 minor 與 nit 都已處理，處理方式正確，沒有改變任何數字或 V4 判定。
- 三支 `--check` 都通過。
- 32 頁，正文在第 7 頁結束，0 個 undefined、0 個 overfull，重編的 PDF 文字與 commit 版相同。
- 沒有私人識別資訊。

scratch 中的重編 PDF、PNG 與比對 script 都沒有 commit。

## 第二輪修訂（W2）的文字查核

- 查核者：v4dexamword2（獨立查核，未參與產出）
- 對象：報告第二輪 `a77dcd7`（`git diff ad4295b -- docs/report/main.tex` 全文，`docs/report.pdf` 附錄 K 全文，第 7、8 頁）；海報 `cb01c43`（`git diff 174974c -- docs/poster/poster.tex`）；收尾文件 `a064833`（`diagnostics/summary.md`、`diagnostics/checks.md`、`12_v4_diagnostics/README.md`、`STATUS.md` 的新列與新條目、`docs/experiments/README.md`、`README.md`、`complementarity/README.md`、`docs/archive/README.md`、計畫第 8 節的收尾行）。
- 性質：被查核的內容全部是事後（post hoc）的探索性分析，在看過 V4 的結果之後才提出。本查核不改變任何判定：G(Hybrid)、I、Δ7 仍暫不判定。
- 寫定時間：2026-12-21 00:27（台北時間）
- **結論：通過（0 個 major，7 個 minor，5 個 nit）。**

### W2.1 查了什麼、怎麼查

1. **報告 diff 與 PDF。** 逐行讀 `ad4295b..HEAD` 的 `main.tex` diff（143 行新增、19 行刪除），再用 `pdftotext` 讀 `docs/report.pdf` 的附錄 K 全文（第 30–35 頁）與第 7、8 頁。35 頁；第 7 頁結尾是 AI statement，第 8 頁起是 References，**正文在第 7 頁結束**。
2. **數字。** 文字中每個由範圍或計數組成的敘述，我用 `docs/report/v4d_numbers.tex` 的巨集值自己核對：last 下四個模型的中位數 57.1、57.2、57.9、58.9（文字寫「57.1 to 58.9」）；mean、last5 下八個計數 46、38、30、36、49、47、40、50（文字寫「between 30 and 50」）；逐折中位數 +0.3、+1.9、−0.9、−4.0、−4.2，負值比例 50、42、54、74、78%（文字寫 −4.2 到 +1.9、42.0% 到 78.0%）；COND-B 41、COND-C 40、COND-D7 42、COND-ALL 17；ReAP 五折的區間（fold 0、4 整個低於 50，fold 1–3 含 50），fold 1–4 最小 36.2（F4）、最大 43.8（F1）；未訓練模型 last / mean / last5 是 M4 52.7、53.1、53.5，M7 51.7、49.8、48.7（summary.md 寫 52.7–53.5、48.7–51.7）。全部相符。
3. **巨集呼叫沒有遺失。** 用 scratch script 比對 `ad4295b` 與 HEAD 的每一個 `\V…{id}` 呼叫次數（跳過註解）：沒有任何呼叫消失或次數減少。
4. **既有檔案。** `git diff --diff-filter=M 174974c` 對 `complementarity/` 只有 `README.md`（任務指定可加列）；`audit/results/` 在 `final_1223_v4/diagnostics/` 之外沒有變更；`complementarity/results/` 沒有變更。
5. **對照來源。** 計畫第 4.5 節（描述用詞的條件）、第 8 節各行（16:07、16:35、17:03、19:21、23:49、00:03、00:22）；`reap.md` 第 7、8 節（GPU 型號、逐次平均表）；`permutations/checks.md`、`checks_46.json`、`pool_by_true_outcome.csv` 的欄位；補充文件第 2–5 節。
6. **用詞。** 在所有本回合改過的文字檔中搜尋禁用字、emoji、equal / identical / useless；新增的英文句子逐句看讀法字與效果動詞。
7. **隱私。** 讀入 `complementarity/local/hosts.env`（值沒有印出），對 `git diff --name-only 174974c` 的所有文字檔搜尋各個值切出的片段、`/home/`、`/mnt/`、`/ibm`、e-mail 樣式、GPU UUID 樣式。三份檔的命中全部是 174974c 就有的公開 repository 網址（`main.tex` 的 Code 段、`poster.tex` 的 Code 行、`README.md` 的引用），不是新加的；其他 0 筆。報告與海報的作者名仍只有中文字。三個 commit 訊息沒有主機名稱或路徑。
8. **連結。** 對本回合新增或改過的 26 個 markdown 檔（含 `diagnostics/` 之下）解析 436 個相對連結：0 個斷掉。

### W2.2 逐項結果

**(a) V4 的判定。** 正文 (ii)、A.1 表（E1 共用列、G(Hybrid)、I、Δ7 三列、E2 外洩列）、App. J 的兩句、App. K（狀態段、K.2、K.3、K.4）、海報 † 註腳、summary.md、STATUS 都維持 G(Hybrid)、I、Δ7 暫不判定，沒有讀法字或效果動詞。A.1 三列加的是「(b)／(c)／(d) 在 50 個中成立幾個」這種計數，狀態欄仍是「Not judged (control failed)」。重複置換的結果都寫成計數與描述。K.3 的描述用詞表用了五個固定英文名稱，條件與計畫第 4.5 節（及 17:03 定下的未進位比較值）一致，結果是：shift reproduced 不成立、original set in the tail 不成立、control unstable 成立、聚合方式只列表。表註與內文都寫明這些用詞描述控制的行為，不是讀法，也不讓控制通過。沒有任何地方寫或暗示控制現在通過、原本的失敗是偶然，或 ranking term 有效或無效。沒有真實減置換的運算，也沒有「corrected」的增益（「corrected」只出現在 K.4 對程式事實文字的更正）。原指標沒有被取代，每張表與圖都標明 max 是原指標。正文的名稱是改寫過的，見 minor 1。

**(b) 區間與跨 replicate 分布分開。** K.3 結果段、Table 35 表註、Table 37 表註（「not the spread over replicates」）、圖註、limits 段都把兩者分開，並寫明分布以固定測試配對、三個共用初始權重的 seed 為條件。summary.md 第 3 節也寫了。正文 (ii) 把 SD 與 SE 分開寫，但沒有寫條件，見 minor 2。

**(c) 路徑與原因。** 任務內置換保留各任務失敗率那條路徑寫成「One possible route, not tested」。ReAP 程式那條路徑寫成「possible, not tested … not an explanation of the leak check」，用的是更正後的寫法（stage 1 最後一次；stage 2 最後一次與倒數第二次），「finished-looking frame」已拿掉，沒有區間的平均值用 larger。五折只描述，不合併，不做校正，不歸因於影像，並保留「remains unknown」。25 次呼叫篩選寫成「described; not named as a cause」。K.4 的「the five folds agree with the route … in the direction of their point values」緊接著「agreement over folds is not a test」，與 `reap.md` 第 7 節一致，可以接受。

**(d) 地位與時間。** K.3、K.4 每個新段都寫了 post hoc／exploratory。四張新表與圖的說明都有「post hoc, exploratory」。時間表的三列（16:07、19:00／19:19、23:33／23:39）與計畫第 8 節一致。N 在任何 replicate 模型存在之前鎖定、評估各一次，這兩點都有寫。summary.md 的地位行有寫。海報的新增句只寫「Post hoc」（minor 5）。第 4.7 節在看過聚合結果之後、評估任何 replicate 之前加入，這個順序報告沒有寫（minor 4）。

**(e) 沒有遺失。** 摘要與結論沒有改；Limitations 段沒有改。被刪掉的句子都有替代：正文指向 App. K.2 的那句換成指向 K.3 的兩句；「ReAP checks were not independently recomputed」現在已不正確，換成獨立查核的說明；K.4 的程式事實換成更正版；「is not an explanation」、「not supported but not ruled out」、「No implementation was found …」都保留。補充文件第 5 節的要求仍然成立：摘要段、第一次提到時的控制狀態、A.1 的一張總表（列已更新，表註「change no status」保留）、控制失敗集中說明一次、One-Update 在附錄、ReAP − M4 的不精確句與控制失敗分開。

**(f) Swap 不能寫的部分。** 報告 K.1 寫「not a causal decomposition」與「whether the monitor recognises specific failures stays not judged」。海報只加一個點估計（+11.0），沒有讀法字，也沒有因果句；方塊中「mechanism not judged」與「changes which pairs are compared」保留。summary.md 沒有寫因果，但也沒有明寫「不是因果分解」（nit 3）。

**(g) summary.md 與 checks.md。** 新舊結果分兩欄；沒有做的事附原因，沒有預期數字；推送到 main 的差異寫明是依 repository 擁有者的常設指示；組員對配對分解表的人工核對列在第 6、7 節。checks.md 第 7 節列出本回合全部 4 個 major（init 2、ReAP 1、報告用詞 1）與處理方式，和各查核紀錄的結論一致。summary.md 共 62 行，但每行很長（nit 4）。

**(h) 文體。** 報告、海報、`README.md`、`complementarity/README.md` 是英文，其他是繁中。沒有禁用字，沒有 emoji。兩個估計之間沒有用 equal 或 the same（「identical」只用在標籤），沒有「Vision is useless」。讀法字只用在有區間的量上，或用來描述「區間在 0／50 之上或之下」的計數。

**(i) 隱私。** 見 W2.1 第 7 點，沒有新的私人識別資訊。

**(j) 連結。** 見 W2.1 第 8 點，沒有斷掉的連結。

### W2.3 發現

Major：無。

Minor：

1. **正文 (ii) 的描述用詞沒有用固定名稱，80 % 門檻掛錯規則。** 原句是「so by a rule fixed in advance the control is called unstable across permutations; the shift of the original set is neither reproduced by that rule's 80 % threshold nor an isolated tail value」。80 % 是「shift reproduced」的門檻，不是前半句「control unstable」那條規則的。「isolated tail value」也不是固定名稱「original set in the tail」。三個結果本身都正確。建議改成例如「by the descriptors fixed in advance, 'control unstable' holds, while 'shift reproduced' (80 % threshold) and 'original set in the tail' do not」。
2. **正文 (ii) 沒有寫跨 replicate 分布的條件。** 正文給了中位數與 SD，但沒有寫這個分布以固定的 815 對與三個共用初始權重的 seed 為條件。K.3 有寫。建議在正文同句補半句，或至少加「(conditional on the fixed test pairs and shared initial weights; App. K.3)」。
3. **App. J 的指標句說得太滿。** 「Post hoc replicates of this control with further permutations describe that variability」，前一句的「that variability」是「the variability of the permutation or of training」。各 replicate 共用三個 seed 的初始權重，所以初始化帶來的訓練變異沒有涵蓋（K.3 limits 自己也寫了「other initialisations are not covered」）。建議改成「describe the variability of the permutation and of training with the initial weights held fixed」。
4. **第 4.7 節（未訓練模型的參考值）的加入時間與順序沒有寫進報告。** 計畫第 8 節 16:35 寫明它是在看過 A 的結果之後、評估任何 replicate 之前加的。報告只有附錄 K 狀態段一句籠統的「later additions to it are dated」，時間表與 K.3 都沒有這一點。summary.md 第 6 節有寫。建議在時間表加「20 Dec, 16:35 — untrained reference added after the aggregation results, before any replicate was evaluated」，或在 K.3 Levels 段加半句。
5. **海報的新增句只寫「Post hoc」，沒有寫「exploratory」。** 涉及 Status 行、E1 † 註腳、E2 ¶ 註腳與分析 B 方塊。規則要求每處都寫事後與探索性。Status 行可改成「Post hoc, exploratory diagnostics of 20 Dec 2026 …」，大約多一個字。
6. **K.3 Checks 段的出處指錯檔。** 原句是「the runs that the 25-call filter removes are all true successes (counts per fold and part in `diagnostics/permutations/pool_by_true_outcome.csv`)」。這個 CSV 記的是置換標籤下配對池依真實成敗的組成，沒有被篩掉的數目。被 `n_calls ≥ 25` 篩掉的 episode 依真實成敗的計數在 `checks_46.json` 的 `iii_real_episode_filters`（`n_calls_lt25_true_fail` 全是 0），也在 `permutations.md` 第 4.2 節的表。事實本身正確，只是出處錯了。
7. **K.4 的裝置句把一次量測推廣到沒有量過的模型。** 原句是「In folds 0–2 the two label kinds were scored on different GPU models …; the device check of App. J.2 found differences of that kind small」。App. J.2 的裝置檢查只重新計分 fold 0、seed 0 一個模型，並明寫「The other eight fold-seed models scored on a different GPU model were not measured」；fold 1、2 的置換標籤模型也沒有量過。建議改成「the device check of App. J.2 (one model) found such differences small; for these folds it was not measured」。

另外，原本就有的流程差異（不是本輪新增的）：補充文件第 5 節要求配對分解「先由組員核對，再放入附錄」，但附錄 K.1 沒有寫出核對尚未完成。summary.md 第 6 節與 checks.md 第 8 節已記錄。是否在 K.1 的 Checks 段加一句，交給協調者決定。

Nit：

1. 正文不再指向 App. K.2（聚合）。舊句「Post hoc diagnostics of this control on the stored models are described in App. K.2」被重複置換的兩句取代。K 節仍可從 K.3 讀到，沒有遺失任何數字或限制。
2. K.3 Levels 段寫「whether this is why these monitors are not at chance」。「not at chance」是對多數 replicate 而言（last 下 44–50 個區間在 50 之上），在 max 下並不成立（例如 hybrid M7 只有 3 個）。可以寫成「why under last, mean and last5 most of their intervals lie above 50」。
3. summary.md 第 1、2 節談配對分解時沒有寫「不是因果分解」。它沒有寫任何因果句，所以不違規；`docs/experiments/README.md` 的列有這句。
4. summary.md 有 62 行，但每行很長，印出來超過一頁。
5. 版面：描述用詞表（Table 38）出現在 Table 37 之前；第 32 頁左欄行距被拉開。這是產出者已說明的版面問題，內容沒有被切掉。

### W2.4 判定

**通過（pass）**：0 個 major，7 個 minor，5 個 nit。

- 每一句新增或改過的句子，都沒有讓 G(Hybrid)、I、Δ7 得到讀法字或效果動詞。
- 描述用詞依寫定的條件套用，結果正確，並標明是對控制行為的描述。
- 沒有相減，沒有取代原指標。
- ReAP 的程式事實已更正；路徑都寫成可能、未檢驗。
- 沒有遺失舊的巨集呼叫、限制或狀態說明。
- 35 頁，正文在第 7 頁結束。
- 沒有新的私人識別資訊，連結全部可解析。
- minor 1–7 只需改文字，不涉及任何數字或判定。

scratch 中的 PDF 文字檔與比對 script 都沒有 commit。
