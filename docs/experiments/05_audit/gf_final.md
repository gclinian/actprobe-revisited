# Gated fusion 結果文字的獨立查核（gf_final）

- 查核者：gfexamdocs（沒有參與文件、報告或海報的撰寫）。
- 時間：2026-12-21 23:12（台北時間）。
- 對象：commit `29f67fa`（結果檔）之後寫的所有文字：`complementarity/results/gated_fusion/summary_zh.md`、`README.md`，`docs/experiments/13_gated_fusion/README.md`，`docs/experiments/README.md`、`docs/progress/STATUS.md`、根目錄 `README.md`、`complementarity/README.md` 新增的部分，[`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) 第 11 節，`docs/report/gf_numbers.tex`（報告與海報兩份），報告附錄 L 與新增的時間表列，海報新增的一句，`docs/archive/` 的兩份封存 PDF。查到 `993b5c3` 為止。
- 地位：Gated fusion 是凍結後追加的探索性補充。本查核不改變任何數字或判讀，也沒有改動任何製作者的檔案。

## 結論

**通過（pass）：0 項重大、5 項次要、6 項細節。** 每一個數字都能由結果表的未四捨五入值四捨五入一次得到，判讀與規則一致，報告與海報既有的文字、數字與巨集呼叫都沒有被刪改，封存 PDF 與 `5e523b9` 逐位元相同，新增文字沒有私人識別資訊。次要問題都是紀錄沒有更新或順序的說明，不改變任何數字或判讀。

我自己推得的數字（AUROC ×100，四捨五入一次，方括號是 95% percentile 區間）：

| 量 | 值 | 判讀 |
|---|---|---|
| GF4（true） | 71.9 [67.4, 76.0] | 水準，不判讀 |
| GF6（true） | 63.8 [59.5, 68.2] | 水準，不判讀 |
| GF7（true） | 68.6 [63.9, 73.0] | 水準，不判讀 |
| C1 GF7 − GF6 | 4.8 [0.4, 8.7] | 負對照成立；下界 0.00407 > 0，高於 |
| C2 GF7 − GF4 | -3.3 [-7.3, 0.6] | 負對照成立；區間含 0，無法區分 |
| C3 GF6 − GF4 | -8.0 [-12.0, -3.9] | 負對照成立；上界 -0.0390 < 0，低於 |

負對照（未四捨五入）：perm 之下 GF4、GF6、GF7 的下界是 0.4484、0.4222、0.4704，都不高於 0.5；perm 差值 C1 [-0.0033, 0.0934]、C2 [-0.0202, 0.0753]、C3 [-0.0589, 0.0251] 都含 0。

## 1. 數字（第 (a) 項）

做法：在本機用 Python 標準函式庫寫自己的程式，不用製作者的程式。

- **巨集**：從 `metrics.csv`、`contrasts.csv`、`fits.csv`、`selected.csv`、`gate_stats.csv`、`checks.json`、`unit_tests.json`、`precheck.json` 各自推出 213 個巨集的應有值（水準 ×100 一位小數；差值加正負號；計數從 `fits.csv`、`selected.csv` 重數；訓練時間從 `fits.csv` 加總 1092.74 秒 = 18.2 分鐘；gate 平均的最小與最大值從 `gate_stats.csv` 的 15 個 true 模型）。與 `docs/report/gf_numbers.tex` 逐一比對：213 個都相同，沒有多也沒有少（83 個 id）。兩份 `gf_numbers.tex` 逐位元相同。
- **四捨五入**：每個值同時用 `'%.1f'` 與 Decimal 的 ROUND_HALF_UP 算，沒有一個值兩種算法不同。
- **文件中的「值 [下界, 上界]」**：用正規式抓出所有三元組，對照由結果表四捨五入一次的集合，再看同一行的標示（組別、標籤、代號）是否對得上。`summary_zh.md` 42 組、`13_gated_fusion/README.md` 43 組、`tables_zh.md` 全部、計畫第 11 節 5 組、`STATUS.md` 新增行 10 組、`docs/experiments/README.md` 新增行 7 組：全部相符，標示也對（例如 perm C1 的 4.5 [-0.3, 9.3] 都標在 perm）。舊段落裡的三元組不屬於本實驗，只比對新增的行。
- **其他表**：各 seed 的 AUROC 與標準差（12 列）、各 seed 的差值（13 列，由未四捨五入的 seed 值相減後才四捨五入）、各任務的表（10 列，含 GF7 − GF6 與 GF7 − GF4；6 正 4 負）、選模次數表（9 列與合計 59 / 31 / 25 / 20）、最佳 epoch 與執行 epoch 的最小 / 中位數 / 最大與 epoch 0 的個數、gate 統計表、每次訓練 0.6 / 1.9 / 8.0 秒、true / perm / bern 的時間 332.1 / 382.7 / 377.9 秒：全部由我重算，相同。135 個入選模型沒有 validation loss 同值；每列入選的設定確實是四格中最小的。
- **參數量**：用形狀自己算：M4 = 22,464 + 576 + 4·256·(139+256) + 2·1,024 + 257 = 429,825；M6、M7 = 954,241；GF 三組 970,753（= `fits.csv` 540 列的 `n_params`）；GF4 實際影響輸出的參數 970,753 − 393,344 − 16,512 − 1,024·128 = 429,825。與文件相同。
- **RQ4 段落**：自己數非空白字元，147 個，在 100–150 之內（第 (c) 項）。
- **時間與 commit**：在 server D 上唯讀查看：`DONE` 寫 22:38:49 開始、22:45:43 結束、540 / 540、uniform=yes、commit `fc11153`；正式評估的主控台紀錄寫 start 22:51:52、end 22:51:55、2.0 s、exit 0；輸出檔的修改時間都在 22:51:54–22:51:55。`eval_log.txt` 只有兩行（閘門通過、完成），沒有第二次正式評估。`unit_tests.json` 的時間 22:26:56 與 22:27:47（`da0ad50`），`precheck.json` 22:38:51（`fc11153`），自我測試 43 項、22:21（`239fc49`）。`git diff fc11153 40ce400` 只有計畫的 4 行。commit 時間（台北）與文件所寫一致（`95870dd` 21:48:12、`29f67fa` 22:52:37）。Python 3.12.16 我在 server D 上用 `$COMP_PY --version` 讀到同樣的值。第一階段在 RTX 3090 訓練，見 `03_rq3/results.md` 第 352 行。
- **重算方法**：結果資料夾 README 第 8 節的標準函式庫程式在本機執行，C1 = 0.0476482617586913，與 `contrasts.csv` 相差 1e-16 以內。

## 2. 判讀與用字（第 (b) 項）

- C1、C2、C3 各自帶的判讀與我依第 7 節推得的相同（高於、無法區分、低於）；summary、說明文件、`docs/experiments/README.md`、`STATUS.md`、計畫第 11 節、報告表 42 與正文段落、海報一句，都一致。報告用 above zero / cannot be distinguished from zero / below zero。
- D1–D5 在所有地方都是「僅描述」或 descriptive only，沒有判讀字，也沒有效果動詞。perm、bern 的列都標「對照」，沒有判讀字。「下界高於 50」「下界只比 0 低 0.3」這類句子描述的是區間端點的位置，與規則本身的條件同一種寫法，我不算判讀。
- C1 只配上「在這個 gate 模型下，更新影像比重複初始影像更有幫助」；每處都寫明要勝過無影像的版本須看 C2，而 C2 無法區分。
- 禁止的句子：逐一搜尋，只出現在「不寫……」的清單裡。「相同」出現的地方都是重現或設定的比對（雜湊、初始值、參數量），沒有用在兩個估計值上。
- gate 每處都寫明不是影像重要性的因果證據。沒有與 E1、E2 合併；提到 V4 判定的地方都寫不變（G(Hybrid)、I、Δ7 暫不判定）。
- 地位：結果出現的每個地方（三份文件、兩個索引的新段、`STATUS.md` 的 G0–G3 列與紀錄、報告附錄標題、兩張表的標題、時間表第一列、海報一句）都帶「凍結後追加的探索性補充」或 exploratory, after the freeze。時間表另兩列與根目錄、`complementarity/README.md` 沒有結果數字。
- 第 7 節的限制（一個時點、一個 Policy、一個 benchmark；perm 只有一組；GF4 容量較小；與第一階段比較的混淆；815 對固定）在 summary 第 6 節、說明文件第 8 節、報告 Limits 都有。報告與說明文件指向診斷（App. K.3、`12_v4_diagnostics`）；summary 沒有附連結（次要 4）。

## 3. 報告（第 (d) 項）

- `git diff 5e523b9 -- docs/report/main.tex`：沒有任何刪除的行；新增 `\input{gf_numbers}`（含註解）、時間表 3 列、附錄 L。正文沒有加句。
- 巨集呼叫的多重集合：`5e523b9` 與現在相比，沒有減少，非 GF- 的呼叫沒有增加，新增的都是 GF-（67 個）。海報同樣只多 1 個 GF- 呼叫。
- 我在 scratch 用 `complementarity/local/tex/build_docs.sh` 重建：回傳碼 0；`main.log`、`poster.log` 的 Overfull 0、undefined 0；PDF 文字沒有「??」；38 頁；第 8 頁開頭是 References，正文到第 7 頁。只有一個 BibTeX 的警告（製作者說 `5e523b9` 已有，我沒有另外重建舊版確認）。
- 已提交的 `docs/report.pdf` 與我的重建 `pdftotext` 結果逐位元相同；`docs/poster.pdf` 也相同；`docs/poster_preview.png` 與重建的預覽逐位元相同。
- 與封存的 `report_v4d_5e523b9.pdf` 比：第 1–7 頁的文字完全相同。全文的詞的多重集合，舊版減新版只剩三個：一個參考文獻的反向頁碼 16 → 15，以及兩個字因換行斷字（analyses、contradiction）。沒有既有的句子或數字遺失。
- 看了第 12 頁（時間表）、第 37、38 頁（附錄 L、表 41、42）的 80 dpi 圖：表格在版面內，沒有重疊；表 42 的 Reading 欄把 cannot be distinguished from zero 斷成三行（細節）。
- `gf_report_numbers.py --check`、`v4d_report_numbers.py --check`、`v4_report_numbers.py --check` 都通過，回傳碼 0。

## 4. 海報（第 (e) 項）

- diff：`\input{gf_numbers}` 與一句（原本那一行只在結尾多了 `\vspace{1mm}`，內容沒變）。句子是「Exploratory, after the freeze: gated LSTM, current minus repeated first image: +4.8 [+0.4, +8.7], above zero.」，帶地位，判讀對。
- 封存海報與新海報都用 72 dpi 渲染，像素差只在 (94, 2759)–(638, 2807) 這一塊，在 Stage 3 第 (i) 欄的框內；其餘像素完全相同，所以框的大小與位置沒變。看了放大圖，沒有超出框。

## 5. 封存（第 (f) 項）

`git show 5e523b9:docs/report.pdf` 與 `docs/archive/report_v4d_5e523b9.pdf`、`git show 5e523b9:docs/poster.pdf` 與 `docs/archive/poster_v4d_5e523b9.pdf` 都逐位元相同（`cmp`）。

## 6. 文件（第 (g)、(h) 項）

- 13 個新增或修改的 Markdown 檔，389 個相對連結全部找得到目標。
- 結果資料夾 README 第 7 節列出資料夾內全部 16 個檔案。指令只用 `$COMP_PY`、`$COMP_WORK` 與 `<index>` 之類的佔位，沒有私人路徑。
- 文字是繁體中文；沒有 leverage、delve、quietly、load-bearing、honestly，沒有 emoji。
- 既有檔案：`audit/results/` 與 `complementarity/results/`（新資料夾以外）沒有任何變動；`5e523b9` 已存在的程式一個都沒改。改到的既有檔案只有索引與文件（根目錄與 `complementarity/` 的 README、`docs/archive/README.md`、`docs/experiments/README.md`、`STATUS.md`）、報告與海報的原始檔和輸出。索引檔唯一被刪的一行是 `STATUS.md` 的「最後更新」時間，其餘都是新增。

## 7. 隱私（第 (i) 項）

從 `hosts.env` 取出主機、使用者與鏡像路徑，加上本機使用者與主機名，共 7 個字串（不印出），搜尋 `5e523b9` 之後新增或修改的每個檔（.gz 解壓、PDF 取文字）與 commit 訊息。新增的內容沒有命中。有一個 5 個字元的字串在根目錄 `README.md`、`main.tex`、`poster.tex` 各出現一次，但 `5e523b9` 時就已經在同一處、次數相同，不是這一輪加的（細節 6）。另外搜尋絕對路徑、電子郵件、GPU UUID 與 MAC 位址：新增的文字沒有。commit 訊息裡只有署名行的 noreply 地址。

## 8. 問題清單

重大：無。

次要：

1. **報告與海報先於結果查核寫入數字。** 計畫第 9 節寫「實驗未完成或未通過查核時，報告與海報不提本實驗的任何數字」。`2040bdf`（報告附錄與海報，23:03:03）早於結果的獨立重算 `993b5c3`（23:06:03）提交並推送。重算後來通過，數字完全相同，所以現在的狀態符合第 9 節；但這個順序沒有記在計畫第 11 節，應補一筆。我把它列為次要，因為沒有數字或判讀需要改；協調者若認為這屬於違反計畫，可以改列。
2. **結果查核的結論沒有寫進文件。** `gf_results.md` 已經提交且通過，但 summary 第 7 節、說明文件第 7 節表格與第 11 節、`docs/experiments/README.md` 的查核紀錄表、`STATUS.md` 的 G3 列與 23:02 紀錄、計畫第 11 節、報告附錄 L 的 Independent recomputation 段，都只寫「記錄在 `gf_results.md`」，沒有寫通過；而且都還是程式碼字體，不是連結。
3. **報告與海報的更新沒有記錄。** summary 第 7 節與 `STATUS.md` 的 G3 列寫「報告與海報依計畫第 9 節另行處理」，但 `2040bdf` 已經更新。計畫第 11 節沒有報告與海報那一筆，也沒有記下正文沒有加句的原因（加了會把正文推到第 8 頁）。
4. **summary 的限制沒有指向診斷。** 第 6 節寫「V4 的診斷顯示同類的對照在不同的置換之間變動很大」，但沒有附 `12_v4_diagnostics` 的連結；說明文件第 4 節與報告（App. K.3）有。
5. **計畫第 11 節 23:02 第 (5) 點與事實不符。** 它說 `29f67fa` 與文件的 commit「用的是本 session 系統設定的署名行，不是 `commit_trailer.txt` 的內容」。實際上 `sync.sh` 一律附上 `commit_trailer.txt`；`29f67fa`、`a65473a`（以及 `993b5c3`）是兩組署名行都有。應更正為「另外多了一組署名行」。

細節：

1. 報告附錄 L 的 Status 寫「It runs the backup design of the V4 plan」。計畫開頭寫明這不是「備案啟動」而是獨立的補充；同一段後面也說是 separate supplement，但這句可改成「uses the design of」以免誤讀。
2. 表 42 的 Reading 欄把 cannot be distinguished from zero 斷成三行，可讀，可把欄寬加大。
3. 版面重排造成一個參考文獻的反向頁碼 16 → 15 與兩個斷字，內容沒變。
4. 正文第 277 行與 App. J 仍寫 gated fusion 是沒有執行的備案。在 V4 之內這仍然正確，正文也因頁數限制沒有指向附錄 L；讀者只能從目錄與時間表找到附錄 L。
5. `STATUS.md` 的「最後更新」被改成 23:02（索引的慣例）；其餘都是新增。
6. 隱私掃描在三個既有檔案各找到一個 5 個字元的字串，`5e523b9` 時就已存在，不是這一輪加的，本查核不處理；協調者可另外確認是否屬於公開的資訊。

## 9. 沒有做的事

- 沒有重算 OOF 分數、配對值或區間（那是 `gf_results.md` 的範圍）；我只用結果表與 `by_pair.csv.gz` 核對文字。
- 沒有重建 `5e523b9` 版的報告來確認 BibTeX 警告原本就有。
- 沒有改動任何製作者的檔案。scratch 在本機 `/tmp` 下我自己的資料夾；server 上只讀，沒有寫入。
