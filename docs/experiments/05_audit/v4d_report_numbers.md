# 查核：報告修訂第一輪的數字（v4dnum）

- 時間：2026-12-20 16:55（台北時間）。
- 查核者：v4dnum（獨立查核，不是產出者）。
- 對象：commit `d9caa70` 的 `docs/report/main.tex` 與 `docs/report.pdf`，以及它引用的 `docs/report/v4d_numbers.tex`（commit `452cfb0`，產生程式 `complementarity/scripts/v4d_report_numbers.py`）。比較基準是 `git show 174974c:docs/report/main.tex`。
- 地位：被查核的新內容都是事後（post hoc）的探索性診斷，在看過 V4 的結果之後才做。本查核不改 V4 的判定：G(Hybrid)、I、Δ7 仍是「暫不判定」。我沒有開啟、評估或讀取任何 r ≥ 1 的置換 replicate，也沒有讀取 ReAP 其餘四折的任何分數。
- **結論：通過（0 個 major，5 個 minor，3 個 nit）。**

## 1. 做了什麼、怎麼做

所有重算都是我自己寫的程式，放在 scratch，不 commit。本機沒有 numpy 的部分在 server A 上以 CPU 執行（`$COMP_WORK/audit_tmp/v4dnum/`，只讀 E2 的分數檔）。

1. **巨集呼叫有沒有消失**：以 regex 取出 174974c 與 d9caa70 的 `main.tex`（去掉註解）中所有 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt` 呼叫。
2. **VD 巨集與表格值**：自己讀 `swap_decomposition.csv`、`aggregation.csv`、`reap/aggregation.csv`，以 `Decimal` 從 CSV 文字做一次 half-even 進位（×100，一位小數；差值帶正負號；計數加千分位），與 `v4d_numbers.tex` 的每個欄位比較；另外找出剛好落在進位邊界附近的值。
3. **表格值本身**：
   - Swap：由 V3 的 `audit/results/final_1223_v3/B/swap_by_pair.csv`（c = 25）自己重算 A、B、C、被排除配對的 D、配對數、場景數、任務數、組合數，以及 B − A、C − B、C − A。
   - 聚合：由 `aggregation/by_pair.csv.gz` 自己重算 108 列的點估計與三個 seed 的值（真實、任務內置換、Bernoulli；BCE 與 λ = 0；G、I、Δ4、Δ7），並與 V4 的 `V4-E1-*` 巨集逐一對照 max 欄。
   - ReAP：在 server A 上直接讀 `$COMP_WORK/v4/e2/scores/` 的 16 個逐次分數檔（唯讀），自己寫取 max、last（p_24）、mean（call 0..24）、配對值（容差 1e-6）與平均的程式，重算 `VD-REAP-{MAX,LAST,MEAN}-{REAP,TRUE-F0S0,PERM-F0S0}` 的點估計；max 的逐 seed 配對值同時與 `e2/by_pair.csv.gz` 逐對比較。區間沒有重算（見第 4 節）。
4. **新句子**：逐行讀 `git diff 174974c d9caa70 -- docs/report/main.tex` 的每一個新增或改寫的句子，核對每個數字是巨集、id 與句子說的量相符、母體（配對、場景）與標籤方式相符；另以程式掃描新增行中巨集以外的數字。
5. **新表**：Table 8、32、33、34、35 逐格對照 CSV 與巨集。
6. **未判定結果表（Table 8）**：每一列的值、判準與觀察，對照 `PLAN_1223_V4.md` 第 3.5 節、`exp1_ranking.md` 第 5、7 節、`PREREGISTRATION_ADDENDUM.md`（One-Update 的打亂標籤檢查，第 129、195 行）、報告附錄中 B 的判讀表（Table 6）、A 的判讀表（Table 5）與 ΔVision 的附錄文字。
7. **PDF**：用 `build_docs.sh` 在 scratch 重新建置；`pdftotext` 比對重建的 PDF 與 commit 的 `docs/report.pdf`；找 `??` 與殘留的巨集名稱；看第 10、11、30、32 頁的影像；確認正文結束的頁碼。
8. **兩支 `--check`**：`v4_report_numbers.py --check`、`v4d_report_numbers.py --check`（另跑 `v3_report_numbers.py --check`）。

## 2. 結果

### 2.1 巨集呼叫（項目 1）

- 174974c 有 810 個不同的（巨集, id）組合，共 1,076 次呼叫；d9caa70 有 915 個組合，1,215 次呼叫。**174974c 的 810 個組合全部仍在，沒有 id 消失。**
- 次數減少的只有兩個：`\V{N-A-25-wi-M7mM4}`（2 → 1，摘要改用 `\Vci{N-A-25-wi-M7mM4}`）與 `\V{B-c25-D}`（2 → 1，依決定 A 從摘要移除，`\Vci{B-c25-D}`、`\Vnp/\Vns/\Vnt{B-c25-D}` 仍在正文）。摘要原本的 `\Vci{V4-E1-I}` 依決定 A 移除，`V4-E1-I` 仍在正文第 5 節、結論與 Table 8。

### 2.2 VD 巨集（項目 2）

- 自己的進位與 `v4d_numbers.tex` 比較：1,142 個欄位全部相同，沒有缺少或多出的欄位。唯一接近進位邊界的是 `VD-AGG-TRUE-LAST-G-HYB` 的下界 −0.0025003…（×100 = −0.25003），印成 −0.3，正確。
- 兩種區間沒有搞混：id 本身是補充文件的重抽（seed 20261217），`-OFF` 是本專案正式的重抽（seed 20261118）。`VD-SWAP-A-OFF` 的區間 [+12.3, +32.7] 等於 `B-c25-D`，`VD-SWAP-C-OFF` 的 [−3.5, +20.5] 等於 `B-c25-LOWMIS-D`。Table 32 的 A、C 列用 V3 的正式 id（標 *），B、被排除、三個差值列用補充文件的區間；K.1 內文的敏感度一句用 `-OFF`，且說明「the same readings」。兩種區間下 B − A 都低於 0、C − B 都包含 0、C − A 都低於 0，這句成立。

### 2.3 表格值本身（項目 3）

- **Swap**：自己由 `swap_by_pair.csv` 算出 A = 0.2261437908…（510 對、73 場景、9 任務、1,412 組合）、B = 0.1100067957…（327 / 56 / 9 / 908）、C = 0.0925925925…（706 個低錯配組合）、被排除 = 0.4336672738…（183 / 41 / 8 / 504），B − A = −0.116137…、C − B = −0.017414…、C − A = −0.133551…，與 `swap_decomposition.csv` 一致到 1e-16。`swap/loto.csv` 的九列中，B − A、C − B、C − A 的點估計全部小於 0，K.1「every point estimate stays below zero」成立。
- **聚合**：815 對、151 個場景、10 個任務；108 列的點估計與逐 seed 值和 `aggregation.csv` 的最大差 1.5e-16。max 欄的 I、G(Hybrid)、G(BCE)、Δ4、Δ7、四個模型，以及置換標籤的 I、G(Hybrid)、Hybrid M7、λ = 0 M7，印出的值與區間都等於對應的 `V4-E1-*` 巨集。
- **ReAP**：自己的程式得到 max / last / mean = 0.71124744 / 0.75460123 / 0.73210634（815 對），fold 0、seed 0 的 170 對：真實標籤 0.70588235 / 0.74117647 / 0.78235294，置換標籤 0.3 / 0.34117647 / 0.26470588，與 `reap/aggregation.csv` 的 value 欄逐位相同；max 的逐 seed 配對值與 `e2/by_pair.csv.gz` 全部相同。

### 2.4 新句子（項目 4）

- 新增行中，巨集以外的數字只有設計常數與日期（2,000 resamples、calls 0..24、p_20..p_24、3,000 runs、15 true-label models、eight checkpoints、δ = 3、±3、19 December 16:43、20 December 15:43、RTX 3090），沒有手打的結果數字。
- 母體與 id：
  - 摘要 (2) 的 `\Vci{N-A-25-wi-M7mM4}` = −3.1 [−7.7, +1.3]，是 c = 25、within-scene、M7 − M4（A + P + V0 + Vt 減 A + P），讀法「cannot be distinguished from zero」正確；`\V{N-A-13-wi-M7mM4}` 是 c = 13。
  - 摘要 (3) 的 `V4-E2-REAPmM7` = +4.7 [+0.3, +9.2]（above）、`V4-E2-REAPmM4` = +1.6 [−2.6, +5.6]（cannot be distinguished），讀法正確；摘要沒有 I 的數字。
  - 正文 B 段：`\Vnp{VD-SWAP-B}` = 327 對，`\V{VD-SWAP-B}` = +11.0，`\Vci{VD-SWAP-C-B}`、`\Vci{VD-SWAP-B-A}` 是對的列。
  - E2 段：`\Vhi{V4-E2-REAPmM4}` = +5.6，大於 3 points，「a gain of practical size is not excluded」成立。
  - K.2 的描述句逐一核對：max 下置換標籤 I 的三個 seed 都為負（−5.46、−7.24、−8.34）；last、mean、last5 下三個 seed 的 I 有正有負；last 與 last5 下兩個置換 Hybrid 模型的下界都高於 50，mean 下 M4 的下界 51.2 高於 50，(b)–(d) 在這三種聚合都成立；真實標籤下四個模型在 last、mean、last5 的點估計都大於 max，唯一例外是 Hybrid M4 的 mean（70.35 < 70.43）。`variation.csv`：真實標籤的逐次標準差平均 0.10–0.18，置換與 Bernoulli 0.03–0.06；失敗端標準差較大的配對比例在真實標籤是 0.56–0.65，置換與 Bernoulli 是 0.44–0.52，「about half of the pairs or fewer」可以接受。
  - K.3：`facts.json` 的 318 個目標為 1 的樣本全部來自真成功（159 筆在 25 次呼叫內結束）、真失敗在 call 0..24 的目標最高約 0.49、真實標籤下沒有目標為 1 的樣本，與內文相符。`percall_profile.csv` 中置換模型的成功端平均分數在 call 13–24 都高於失敗端（call 11 也是，call 12 不是），「from about the middle of the window on」可以接受。置換模型三種聚合的區間上界 43.4、45.5、40.4 都低於 50。
- 不判定的量沒有讀法：Table 33 的 G(Hybrid)、I、Δ7 列標 †，內文沒有對它們寫高於、低於或無法區分（last5 下這兩列的區間高於 0，內文沒有提）。沒有拿置換的 I 去減真實的 I，也沒有用其他聚合取代 max。
- 沒有提到正在跑的 replicate 或 ReAP 其餘四折，也沒有 placeholder。

### 2.5 新表（項目 5）

Table 32（swap）、33（聚合，真實標籤）、34（聚合，置換標籤，含三個 seed 的 I）、35（ReAP）逐格與 CSV 及上面的重算一致；表中的配對數、場景數、組合數正確。

### 2.6 Table 8（項目 6）

- ΔVision：值 −1.9 [−5.8, +1.9]；觀察 c = 25 的 `P2:A-25-wi-M7mM6` = +3.3 [−1.1, +7.5]（方向相反）、logistic regression 與任務方向不一、打亂標籤 −1.8 [−5.3, +1.7]，與附錄 F 的文字（+0.8、−0.4；4 個任務為正、6 個為負）相符；狀態「嚴格讀法下暫不判定；預先登記的讀法為 limited」正確。
- ΔUpdate：判準與 ADDENDUM 第 129 行相同（打亂後 uF − uR 的區間包含 0，且兩支的區間下界都不高於 0.5）；觀察（配對部分 +0.3 [−2.9, +4.0] 通過；uF 59.6 [55.5, 64.0]、uR 59.3 [55.4, 63.4] 不通過）與 ADDENDUM 第 195 行相同。
- 分析 B（c = 25、c = 13）：判準與 Table 6 的四列相同；c = 25 低錯配 D +9.3 [−3.5, +20.5]、Original − Matched 下界 −4.3；c = 13 的 D 包含 0、低錯配 D −1.9 [−9.1, +5.1]、Original − Matched 下界 −0.6，都對。「規則讓問題保持開放，沒有控制失敗」的區分正確。
- A 的 K（c = 13）：−1.5 [−2.5, −0.6]，Table 5 沒有對應的列，只描述，正確。
- E1 控制：條件 (a)–(d) 的文字與 `PLAN_1223_V4.md` 第 3.5 節逐條相同；(a) 下界 49.3、42.9 成立，(b) [−11.2, −1.1] 不成立，(c) [−12.7, −1.2] 不成立，(d) M4 [−1.0, +6.3] 成立、M7 [−8.5, −0.0] 不成立，與 `exp1_ranking.md` 第 5 節相同；G(Hybrid)、I、Δ7 的可解讀條件與第 3.5 節判讀第 1 點相同；Δ4 可以解讀（caption）。
- E2 外洩檢查：30.0 [16.5, 43.4]，同一批 170 對的真實標籤 70.6 [55.6, 83.3]，沒有通過規則、只描述，正確。

### 2.7 PDF（項目 6）

- 我在 scratch 重建：32 頁，`main.log` 中 0 個 overfull box、0 個未定義的參照；以 `pdftotext` 比對重建的 PDF 與 commit 的 `docs/report.pdf`，文字完全相同。
- 全文沒有 `??`，也沒有印出的巨集名稱（唯一的「VD-」是參考文獻中的「LVD-1689M」）。未定義的 id 會讓建置停止（`\PackageError`），建置成功。
- 正文結束在第 7 頁：第 7 頁依序有 Statement on AI assistance、Conclusion、References 的開頭。174974c 的 PDF（29 頁）也在第 7 頁結束；它與 `docs/archive/report_v4_174974c.pdf` 位元相同。
- 摘要印出的數字：+6.2、−14.1；−3.1 [−7.7, +1.3]、−1.7；−0.6；−1.9；−1.8；−11.8；73.4；+4.7；+1.6，全部等於對應巨集。

### 2.8 `--check`（項目 8）

- `v4_report_numbers.py --check`：通過（342 個巨集、62 個 id，main.tex 的 134 次 V4- 呼叫都有定義）。`v3_report_numbers.py --check`：通過（3,319 個巨集）。
- `v4d_report_numbers.py --check`：**失敗**，訊息是「docs/report/v4d_numbers.tex is stale; regenerate」。原因：`init_reference.csv`（commit `89a85e2`）在 `452cfb0` 之後才出現，產生程式現在會多寫 108 行 `VD-INIT-*` 並把標頭中「Not there yet (skipped): …init_reference.csv」改為 Source 行。我在記憶體中把 `init_reference.csv` 從來源中拿掉後再產生一次，與 tracked 檔的差別只剩這一行標頭；三個來源表的 sha256 相同。對 tracked 檔另外跑 `--check` 的第 2–5 步：第二條程式路徑 0 個缺少、0 個多出、0 個不同；378 個印出值等於 `*_pts` 欄；與舊巨集檔沒有 id 衝突；main.tex 的 111 次 VD- 呼叫（89 個 id）全部有定義。報告用到的 id 都不受影響。

## 3. 發現

### Major

無。

### Minor

1. **摘要中 swap 一句的描述。** 「Replacing the frames changes the monitor's score (−11.8)」中的 −11.8 是 within-scene AUROC 的變化（`N-G-swap-25`，swapped − original），不是分數本身的變化；而且這句前面是第一季（first quarter）的兩句，c = 25 只在 (2) 的開頭出現，讀者不容易知道它是 mid-episode。引言（第 1 頁左欄）寫的是「changes its within-scene AUROC by −11.8 [−16.3, −7.3]」。這是協調者決定 A 的字面寫法，數字與 id 正確，所以列為 minor。建議改成「changes its within-scene AUROC at mid-episode (…)」。
2. **摘要中動作分數失去時間點。** 174974c 寫「within a scene at mid-episode (descriptive)」，現在是「within a scene (descriptive)」。`PG-b-c25-MOTIONL5-ALL` 是 c = 25；摘要開頭強調「same observation time」，卻沒有說是哪一個時間點。建議補回「at mid-episode」。
3. **正文 B 段在同一段中用兩種區間，沒有標明。** 同一段裡 `B-c25-D`、`B-c25-LOWMIS-D` 是正式重抽的區間，新加的 `\Vci{VD-SWAP-C-B}`、`\Vci{VD-SWAP-B-A}` 是補充文件的重抽（seed 20261217）。附錄 K.1 與 Table 32 的 caption 有說明，正文沒有。兩種重抽的讀法相同，所以不影響結論。建議在正文加「(review's resampling; App. K.1)」，或改用 `-OFF`。
4. **K.2 中有關條件 (a)–(d) 的計算，引用了表中沒有的數字。** 「condition (a) … fails under last, mean and last5 … while (b)–(d) hold」用到置換標籤的 Hybrid M4 與 Δ4、Δ7。這些量有巨集（`VD-AGG-PERM-*-HYB-M4`、`-D4`、`-D7`），但 Table 34 沒有列，讀者無法從報告核對。例如 mean 下只有 M4 的下界（51.2）高於 50。句子本身正確，建議在 Table 34 加這幾列，或在句中寫出用到的值。
5. **`docs/report/v4d_numbers.tex` 過期，`--check` 不通過**（見 2.8）。報告用到的值都不受影響。巨集工具的負責人應重新產生並重跑 `--check`。這不是 writer 的檔案。

### Nit

1. Table 8 的 E2 外洩檢查列寫「V4 plan addition (19 December, 16:43)」。外洩檢查本身在 `PLAN_1223_V4.md` 第 4.3 節（第 193 行），16:43 只寫定了它的細節。建議寫「V4 plan, Sec. 4.3 (details fixed 19 December, 16:43)」。
2. Table 8 的 E1 控制列印出 M7 的 (d) 為 [−8.5, −0.0] 並標「fails」。這是既有巨集的進位（上界 −0.00019），Table 28 也一樣，所以不是新問題。`exp1_ranking.md` 在這兩格多寫一位（−0.02、49.98）；報告若要避免讀者誤會，可在 caption 加一句。
3. 摘要 (3) 從「these compare whole methods and cannot be attributed to images or to any single factor」縮成「a comparison of whole methods」。完整的限制仍在第 5 節與結論，符合決定 A。

## 4. 沒有做的事與限制

- ReAP 的 last、mean 區間沒有重算（只重算點估計）。要重算需要使用 `comp.pairs` 的重抽，那會與產出者共用程式碼。max 欄的區間等於 E2 已查核的 `V4-E2-*` 巨集。報告 K 節的狀態段已寫明「the ReAP checks were not independently recomputed」，與事實相符。
- Swap 與聚合的區間沒有重抽；它們由 `v4d_swap.md` 與 `v4d_aggregation.md` 的獨立查核以獨立程式重算過，兩份結論都是通過。我只核對了表格值到巨集，以及點估計。
- K.3 的程式碼閱讀（progress 目標、episode 長度）沒有逐行重讀官方程式；我只核對了報告的敘述與 `reap/checks.md`、`facts.json`、`percall_profile.csv` 的數字一致。
- 程序上的說明：我的 ReAP 重算腳本用 scp 傳到 server A 時，先放在 server 的 `/tmp`，隨即移到 `$COMP_WORK/audit_tmp/v4dnum/` 後執行。這不符合「scratch 只放在 audit_tmp」的規定，特此記錄；沒有寫任何其他檔案。

## 5. 判定

**通過（0 個 major）。** 174974c 的每個巨集 id 都仍有呼叫；每個 VD 巨集都等於自己重讀表格、進位一次的結果；swap、聚合與 ReAP 的點估計由自己的程式重現；新表逐格正確；Table 8 的判準與觀察與來源文件相符；PDF 沒有未定義或殘留的巨集，正文仍在第 7 頁結束。5 個 minor 都不改變任何數字或判讀。V4 的判定不變。
