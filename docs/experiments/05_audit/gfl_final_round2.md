# gf_learning_v1 結果文字的第二輪查核（修正之後）

- 查核者：gflexam2（沒有參與撰寫或修正）。完成時間：2026-12-22 18:27（台北時間）。
- 對象：修正 commit `f77933b`（13 個檔案）。對照第一輪的兩份筆記：[`gfl_final_numbers.md`](gfl_final_numbers.md)（2 major、3 minor）與 [`gfl_final_text.md`](gfl_final_text.md)（1 major、7 minor），共 14 項。
- 方法：本機只用 Python 標準函式庫自寫的小程式讀 csv / json / xml，scratch 不進 repo；server D 只讀 run 目錄的 log 與輸出目錄的檔名。沒有執行 `gf_learning_eval.py`，沒有改任何既有檔案。

## 結論

**通過**：0 項 major，2 項 minor，6 項 nit。第一輪的 3 項 major 都已解決，修正沒有帶進新的錯誤數字或不允許的讀法。

## 1. 自己重新推導的判讀

從 `contrasts.csv`、`metrics.csv`、`perm_replicates.csv` 的未四捨五入值，用計畫第 5 節的條件重算（水準條件：每個用到的置換模型組區間下界 ≤ 0.5；差值條件：置換之下同一比較的區間含 0；第 0 組決定；五組中 2 組以上不符合就加註）。×100、四捨五入一次（Decimal、half-up）：

| 比較 | 估計 [95% 區間] | 第 0 組對照 | 不符合組數 | 讀法 |
|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, +0.6] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-D100 | −2.8 [−6.8, +1.0] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-DD | +0.4 [−0.4, +1.3] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-OWN7 | 0.0 [0.0, 0.0] | 成立 | 2 / 5（對照不穩定） | 無法區分 |
| A-OWN4 | −0.4 [−1.3, +0.4] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| B-D25 | −2.9 [−7.5, +1.7] | 成立 | 0 / 5 | 無法區分 |
| B-D100 | −2.8 [−6.8, +1.0] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| B-DD | +0.0 [−4.8, +4.9] | 成立 | 3 / 5（對照不穩定） | 無法區分 |

描述性的兩組各自變化：B-OWN7 +7.2 [+3.4, +10.9]、B-OWN4 +7.2 [+3.6, +10.9]。全部與 `contrasts.csv` 的欄位一致。

「兩種規則都選到同一份權重」：`selected.csv` 中 GF7、100%、真實標籤的 15 個 (fold, seed)，A10 與 A100 的設定格與輪次 15 / 15 相同（GF4 13 / 15，GF6 15 / 15）。新句子的說法有依據。

## 2. 第一輪各項的處理

### gfl_final_numbers.md

- **M1（App. O 說兩個大檔留在 server）：已解決。** PDF 第 46 頁現在寫兩檔以不超過 2,500,000 bytes 的分段提交、用 `gf_learning_bigfiles.sh join` 合併、`verify` 對照 `manifest.json`，只有置換第 1–4 組的逐筆分數留在 server。我把分段接起來算 sha256：`history.csv.gz` `df71c2fc…`、`oof_scores.csv.gz` `f9868ae7…`，都等於 `manifest.json`；分段大小 2,500,000 / 2,500,000 / 1,752,851 與 4 × 2,500,000 / 1,120,527。工具裡有 `PART=2500000` 與 `split`、`join`、`verify` 三個指令。server 輸出目錄與 repo 結果資料夾的檔名比對：server 多出的只有兩個整檔與 `oof_scores_perm_reps.csv.gz`。這句話正確。
- **M2（docs/experiments/README.md 說 tables_zh.md 有 4 列寫錯）：已解決。** 第 471 行改成「原本寫出的檔有 4 格印成置換第 0 組的值，已用 `--tables-only` 重寫、更正（沒有第二次評估），原檔在 `superseded_tables/`」。與 `tables_fix.json`（17:59、`40b0de2`、4 行改動）一致。repo 裡已找不到說這個表仍然錯的句子。
- **m1（開工前檢查 12 或 13 項）：已解決。** `precheck.json` 的 `checks` 有 12 項；driver log 的 precheck 段也列出 12 個名稱；`checks.json` → `precheck.n_flags` = 13。結果 README 兩處與 14_gf_learning README 現在都寫 12，並說明 13 的來源。這三份文件與報告巨集裡都已找不到「13 項」。
- **m2（「同一張」RTX 4090 沒有出處）：已解決，但留一項新的 minor（見第 3 節 m-A）。** 我在 server D 讀了 run 目錄的 log（值不寫出）。整個 run 只有一行 `driver start`（14:58:51），一個 `CUDA_VISIBLE_DEVICES` 值，而且是單一整數；driver log 依序記 K1–K4 的 start / done，沒有重啟，也沒有 error 或 traceback。所以「一張」有依據。
- **m3（差異表第 4 列不是原文）：已解決。** 原稿第 16 行是「影像能幫助辨認物體是否已經抬高。但當偵測器已知動作指令與手臂狀態時，」，差異表第 4 列的「原稿」欄逐字在原稿中，「更新版」欄逐字在新版中，刪掉的「但」也寫在理由欄。我用 difflib 比對兩份摘要：每一處改動都對得到第 2–5 列。原稿 `docs/研究報告整理.md` 與 `6e9746a` 位元相同。

### gfl_final_text.md

- **M1（A-DD、B-DD 沒有與兩組各自的變化並列）：已解決。** 五處都補上了：
  - 報告摘要：用 `\V` 印點估計，B 標為 descriptive。
  - 報告 Sec. 7 的 RQ4：用 `\Vci` 印估計與區間。
  - 繁中更新版的摘要（第 18 行）與結論（第 246 行）。
  - `summary_zh.md` 第 6 節的兩個條目。
  數值都與上表一致。沒有一處把 A-DD 寫成影像模型進步；繁中版與 summary 明寫「差距變化的點估計只來自 GF4」。因為 A-OWN7 每一對都是 0，A-DD 的每對值就是 −A-OWN4，所以這句也適用於區間。
- **m1（App. O 大檔與重算結果）：已解決**，見上面 M1；重算結果見下面「新句子」。
- **m2（Sec. 7 缺地位）：已解決。** 現在有 “added after all earlier results”。
- **m3（海報限制句沒有新實驗的範圍）：大致解決。**
  - 限制句現在寫 “training checks only for 100 epochs, one gate model, 25–100 % of the scenes”，數字都由 `{n:}` 代入：`gl_epochs` 來自 `plan.json`，`gl_pct_low`，`gl_pct_high` 用正則從 `contrasts.csv` B-D100 的 `contrast` 欄取出 100。
  - 4 格設定沒有放進去，這是修正者寫明的偏離，報告的限制句裡有（見 nit）。
  - `make_poster.py` 新增的檢查我做了變異測試：在 scratch 用舊的寫法（限制句不代入）跑 `--check`，結果是 `FAIL conclusion/limit: unsubstituted number reference` 與 `check: FAILED`。現行程式則通過。
- **m4（海報只畫 A-D100、B-D25）：沒有改，理由已寫明。** 第 4 列列註改成 “100 epochs, 25 % of scenes”。第 3、4 列都是判讀比較，數字正確；海報上沒有 A-DD、B-DD，所以也沒有違反「並列」的規則。四份文件的主數字因此仍不一致（見第 4 節）。
- **m5（BCE 與 grid cells 沒有定義）：已解決。** Sec. 6.1 有 “binary cross-entropy, BCE” 與 “the 4 grid cells of learning rate and weight decay”（`GL-N-GRID` = 4）。
- **m6（「但」的刪除沒有列在差異表）：已解決**，見上面 m3。
- **m7（繁中用語不一致）：已解決。** 第 179、198、240 行與差異表第 17、18、21 列現在都用「目前無法確認差異」。三列的新文字都逐字出現在本文中。

### 新句子：結果重算的經過

出現在五處：報告 App. O、結果 README、`summary_zh.md` 第 8 節、14_gf_learning README、繁中版的資料來源。另外 `docs/experiments/README.md` 的查核表也有。我逐一對照 `gfl_results.md` 與 git log：

- 第 1 輪完成 17:31，commit `8b63a72`（17:33）。
- 第 2 輪 18:12，commit `30c5859`（18:13）。
- 第 2 輪是 0 major、1 minor、4 nit。
- `--tables-only` 在 17:59、`40b0de2` 執行，沒有第二次評估。`eval_log.txt` 仍是兩行。
- server 輸出目錄除了 `superseded_tables/` 與 `tables_fix.json` 之外，沒有多出別的檔案。

這些句子寫的是實際發生的事，沒有多說。用字上的小瑕疵見 nit 1。

## 3. 這一輪的發現

### Minor

- **m-A　結果 README 引用的 driver log 檔名錯了。** `complementarity/results/gf_learning_v1/README.md` 的訓練裝置列寫：「一張」的出處是 run 目錄的 `logs/20261222_145855_K1_main.log`，「整個 run 只有一次 `driver start`」。可是這個檔沒有任何 `driver start` 行，也沒有 `CUDA_VISIBLE_DEVICES`，它是 K1 的 job-list log。真正的 driver log 是同一目錄的 `logs/driver_20261222_145851.log`，只有它有那一行。結論（一張卡）正確，引用的出處錯了。14_gf_learning README 與 `docs/experiments/README.md` 只寫「driver log」，沒有檔名，所以沒有錯。
- **m-B　報告摘要與 Sec. 7 的 RQ4 答案沒有「對照不穩定」的註記。** A-DD 與 B-DD 的第 0 組對照都成立，但五組中各有 3 組不符合。計畫第 5 節要求「在該比較旁加註」。這兩處現在都在改寫過的句子裡給出讀法，卻沒有這個註記。
  - 讀法本身正確。註記出現在 Sec. 6.1 的結果段，以及同一頁 Limitations 的總括句（“unstable across permutation sets for 7 of their 8 read comparisons”）。
  - 繁中版摘要與結論都有「（對照不穩定）」；海報第 3 列有 “control unstable”。報告摘要是唯一沒有的地方，四份文件在這一點不一致。
  - 建議：在摘要的 “neither can be distinguished from zero” 後，以及 Sec. 7 的句末，加 “(control unstable across permutation sets)”。

### Nit

1. App. O 與四份中文文件都寫「第 1 輪與每一個結果檔都一致，只找到一個錯：`tables_zh.md`…」。`tables_zh.md` 本身也是結果檔，這句話前後有點矛盾。可以改成「除了 `tables_zh.md` 之外的每一個結果檔」。
2. 14_gf_learning README 第 409 行結尾多一個「）」（括號不成對）。
3. 結果 README 第 3 節寫「`superseded_tables/` 已經存在時它會拒絕執行」。程式的實際條件是 `superseded_tables/tables_zh.md` 或 `tables_fix.json` 已經存在（`gf_learning_eval.py` 第 2073 行），不是資料夾本身。
4. 結果 README 的第 12 步寫 `--tables-only` 在 server D 執行。`tables_fix.json` 沒有記錄主機，我沒能獨立確認；這不影響任何數字。
5. 海報的限制句沒有寫 4 格設定（修正者記錄的偏離；報告有）。海報也仍然沒有畫 A-DD、B-DD（同上）。
6. 報告摘要中各組自己的變化只印點估計，沒有區間（Sec. 7 有）。第一輪的未決項目也還在：`docs/experiments/README.md` 的查核表沒有 `gfl_final_*` 的列；`15_four_questions/report_map.md` 提到 `gfl_results.md` 但沒有結果。

## 4. 重做的檢查

- **報告草稿**：在 scratch 用 tectonic 重建 `main_rq4.tex`。
  - 結果：return code 0；49 頁；0 個 overfull；log 裡 0 個 undefined；pdftotext 裡 0 個「??」。BibTeX 有 1 個警告（`dinov3` 沒有年份），不是這一輪造成的。
  - 正文的 Limitations 與 Code 段在第 8 頁左欄，References 從第 8 頁右欄開始。
  - 巨集呼叫多重集合：`a046e45` 的 1,787 次全部還在（缺 0）；比上一版 `f77933b^` 也缺 0，多出的 9 次是 `GL-A-OWN7/4`、`GL-B-OWN7/4`（`\V` 與 `\Vci` 各一）與 `GL-N-GRID`。這 5 個 id 的巨集值與我自己的四捨五入相同。`docs/report/gfl_numbers.tex` 與 `docs/poster/` 的副本位元相同。
  - 八支產生器的 `--check` 全部通過：gf_learning_report_numbers（2,467 個巨集；8 項讀法與不穩定組數與上表相同）、gf、rqa、rqb、v3、v3_progress、v4d、v4。
  - 搜尋 “added after their formal evaluation”、“placeholder”、“TODO”、“TBD”、“to be inserted”：0 筆。
  - 第 1、8、46 頁轉成 PNG 看過：摘要、Sec. 7、App. O 的新句子排版正常，表格沒有被裁切。
- **海報**：
  - `make_poster.py --check` 通過（body words 215，最小字級 26 pt）。
  - 在 scratch 重新產生的 `poster_v5.tex` 與 `poster_v5.pptx` 都與已提交的檔案位元相同；`--verify-pptx` 也通過。
  - tectonic 編譯：1 頁，2383.94 × 3370.39 pt（A0），0 個 overfull，0 個缺字，PDF 文字裡沒有 `{n:`。
  - 整頁、第 04 區與結論帶的放大圖都看過：沒有重疊或截字，限制句兩行都在黃色帶內。第 04 區四列是 M7 − M4、GF7 − GF4（gf25_v1）、A-D100、B-D25，數字 −3.1 [−7.7, +1.3]、−3.3 [−7.3, +0.6]、−2.8 [−6.8, +1.0]、−2.9 [−7.5, +1.7]。
  - PPTX：我自己解壓讀 xml。投影片 30,276,000 × 42,804,000 EMU。限制句、兩個列註與答案句與 LaTeX 版逐字相同；全部文字的數字多重集合與 LaTeX PDF 相同（兩邊都沒有多出的數字）。
- **一致性（四份文件）**：
  - 報告、繁中版、`summary_zh.md` 的 A-DD、B-DD 與四個各組變化，數值與讀法都相同。
  - 海報沒有 A-DD、B-DD，主數字是 A-D100 與 B-D25（第一輪 m4，維持原設計）。
  - 「對照不穩定」：報告摘要與 Sec. 7 沒有，其他文件有（見 m-B）。
  - 地位：「追加的探索性訓練診斷」在每一處都有。+4.8 在報告與繁中版都與 −3.3 及置換標籤的 +4.5 一起出現；海報沒有 +4.8。
- **用字**：逐句讀過所有新增或改寫的句子。
  - 判讀比較只有「cannot be distinguished from zero」或「目前無法確認差異」／「無法區分」；B 的各組變化都標為描述，沒有讀法用詞或效果動詞。
  - 沒有「相同」用在兩個估計上。“the same weights”／「同一份權重」指的是選到的權重，不是估計。
  - 沒有禁用的詞，也沒有 emoji。
- **連結**：6 份改過的 Markdown 共 311 個相對連結，0 個失效（`docs/poster/README.md`、兩份 README、14_gf_learning README、summary、繁中版）。
- **沒有動到既有的檔案**：`f77933b` 沒有碰 `audit/results/`；`complementarity/results/` 只改了 `gf_learning_v1/` 的 README 與 summary。`make_poster.py` 與 `gf_learning_report_figs.py` 都是 `6e9746a` 之後新增的（後者只改 docstring，ast 解析正常）。`gf_learning_eval.py` 等查核過的程式、`main.tex`、`poster.tex`、`report.pdf`、`poster.pdf` 都沒有改。`a046e45` 之後計畫與 STATUS 的改動是協調者做的，不在這個 commit 裡。
- **隱私**：掃描 `f77933b` 的所有新增行與 PPTX 的 xml，比對 hosts.env 的主機名與 NAS 路徑、本機使用者名、`/home/`、e-mail 樣式、GPU UUID 樣式與已知主機名。唯一命中是 PPTX 頁尾既有的公開 GitHub 網址（LaTeX 版也有，不是這一輪加的）。新增的 log 檔名是 run 目錄內的相對路徑，沒有主機或使用者資訊。
