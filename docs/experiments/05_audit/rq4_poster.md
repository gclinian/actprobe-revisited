# 獨立查核：A0 海報草稿 v5（四個研究問題）

查核者：examposter（獨立查核，未參與製作）。時間：2026-12-22 14:19（台北時間）。
查核對象（commit 358925e）：`docs/poster/poster_content.json`、`complementarity/scripts/make_poster.py`、`docs/poster/poster_v5.tex`、`docs/poster/poster_v5_preview.png`、`docs/poster/README.md`。PowerPoint 版不在本輪範圍。

## 結論

**判定：不通過（not pass）。主要問題 3 項、次要問題 6 項、細節 5 項。**

所有顯示數字都等於結果表未四捨五入值只取整一次的結果，正負號、母體、區間都正確；重建後的 `poster_v5.tex` 和預覽圖與提交版逐位元組相同；單頁、2383.94 × 3370.39 pt。不通過的原因是：(1) 兩個圖表數值標籤被隨機線／零線穿過；(2) RQ1、RQ2 沒有標出研究狀態（早期稽核、探索性、未預先指定）；(3) 有幾個依資料而來的計數是手打的（「4 of 5」「four of five」），在內容檔中沒有出處。

## 查核方法

1. 數字：自己寫的讀檔程式（只用標準函式庫，暫存於 scratch）直接讀結果表：`T1_cells.csv`、`audit_CV/bootstrap.csv`、`rep_decomp/reviewer_compare.csv`、`15_four_questions/data/rqa_scene_decomp.csv`（`decomp_smolvla.csv` 的未四捨五入列）、`progress_table.csv`、`09_phase2_summary/official_table.csv`、`gated_fusion/contrasts.csv`、`foundation/acceptance.csv`、`rep/A1_icc.csv`、`rep/A1_k_distribution.csv`。以 half-to-even 取整一次後，和 layout 中的顯示字串、ledger_A／ledger_B 的列，以及報告巨集（`qa_numbers.tex`、`v3_progress_numbers.tex`、`v3_numbers.tex`、`gf_numbers.tex`）逐一比對。
2. 重建：先 `make_poster.py --tex` 寫到 scratch，再與 `cmp` 比對提交版；接著用 tectonic 編譯，執行 `pdfinfo`、`pdffonts`，檢查 log 中的 Overfull／Missing character／undefined；最後以 36 dpi 重新產生預覽，再用 `cmp` 比對。
3. 目視：整頁 30 dpi；header、方法帶、RQ1–RQ4、結論帶各裁一張 110 dpi 的局部圖；RQ3、RQ4 的數值標籤另裁 200 dpi 的圖。
4. Layout dump（`--dump-layout`）：檢查名稱與群組、角色字級、字數；從格線座標反推座標軸映射，重算所有 RQ2–RQ4 標記與區間端點、全部 10 個 RQ1 標記的 x 座標；再檢查文字框和直線是否交疊。
5. `--check` 變異測試（在 scratch 的副本上）：改值、改區間、改配對數、改計數、改手打的內文數字、改 derived 的集合。另把 RQ4 加到 4 列，試排並編譯。
6. 文字依 rule 3 審讀，與 main.tex、團隊稿、交接檔第 4–6 節比對；隱私（hosts.env 中的私密值、路徑、主機名、e-mail）用 grep 檢查；rule 1 查 commit 358925e 的檔案清單。

## 已核對的數字（全部相符）

| 位置 | 顯示 | 未四捨五入（來源） | 報告巨集 |
|---|---|---|---|
| RQ1 ActProbe π0／OpenVLA／GR00T／π0.5 單／多 | 83.3／75.1／83.4／76.6／76.8 | 83.2517／75.1339／83.3984／76.6205／76.8418（T1_cells full_mean） | QA-RQ1-*-ACTPROBE 相同 |
| RQ1 查表 | 83.4／69.4／80.2／75.0／73.2 | bootstrap.csv task_prior point × 100 | QA-RQ1-*-LOOKUP 相同 |
| RQ1 差 | −0.2／+5.8／+3.2／+1.6／+3.6 | −0.1667／5.7518／3.1734／1.6336／3.6195（由未四捨五入值相減） | QA-RQ1-*-GAP 相同 |
| RQ1 關鍵數字 | 3.6 | 3.6195 | QA-RQ1-LOOKUP-GAPMAX4 = 3.6 |
| RQ2 不同場景 | 71.0 [67.0, 74.6]，137,592 對 | 70.9642 [67.0169, 74.5829] | QA-RQ2-STAC-C-13 相同 |
| RQ2 相同場景 | 60.7 [56.1, 65.0]，1,190 對、188 場景 | 60.6723 [56.1329, 64.9957] | PG-b-c13-STAC-ALL、P2:G-stac-13 相同 |
| RQ2 關鍵數字 | −10.3 [−15.6, −5.2]（相同 − 不同） | b−c = −10.2919 [−15.6486, −5.1926] | QA-RQ2-STAC-BMC-13 相同，正負號正確 |
| RQ3 總路程／近期移動／ActProbe | 53.7 [47.3, 60.5]／64.7 [58.6, 71.1]／59.1 [54.7, 63.6]，408 對 | progress_table 對應列 | PG-b-c25-*-NEAR 相同 |
| RQ4 M7 − M4 | −3.1 [−7.7, +1.3]，815 對 | −3.1493 [−7.7494, +1.2897] | P2:A-25-wi-M7mM4 相同 |
| RQ4 GF7 − GF4 | −3.3 [−7.3, +0.6] | −3.2720 [−7.3383, +0.5739]；control_pass = True | GF-C2-TRUE 相同 |
| 方法帶 | 500／2,750／902；815／151；50 × 5：9／12／29 | acceptance.csv 與 A1_icc 一致；A1_k_distribution k = 0..5 為 9, 8, 4, 9, 8, 12 | QA-N-*、QA-MOKA-*、PG-b-c25-ALL-* 相同 |

標記位置：RQ1 的 10 個標記、RQ2–RQ4 的 7 個點與 14 個區間端點都由我自己的映射重算，誤差都在 0.02 mm 以內。唯一例外是 RQ2「不同場景」的區間端點：程式畫在表中已取整的 67.0／74.6，未四捨五入值是 67.017／74.583，差約 0.13 mm（見次要 1）。四張圖的隨機線（50）或零線（0）都在正確位置，並以虛線畫出。

## 主要問題

1. **數值標籤被參考線和格線穿過（文字與線重疊）。** `rq3/chart/row0/value`「53.7 [47.3, 60.5]」被 50 的隨機虛線穿過「7」（200 dpi 放大圖已確認）。`rq4/chart/row0/value`、`row1/value` 的右括號貼著零線，格線 −5 也穿過標籤。其餘的格線同樣穿過標籤，包括 `rq2/chart/row0/value`（70）、`row1/value`（60）、`rq3/chart/row1/value`（60、70）、`row2/value`（60），以及 RQ1 的直接標籤「Task lookup」（60）和「ActProbe」（80、90）。原因在 `make_poster.py` 的 `fig_ci_rows`：標籤以點為中心放置，沒有白底，參考線卻畫在文字之下並穿過文字。修法：數值標籤加白色底框（例如 TikZ `fill=white`；dump 中改成 rect + text），或把標籤放到區間右端之外。
2. **RQ1、RQ2 沒有研究狀態標示，限制句也弱化了。** 報告把 RQ1 列為 "earlier audit of the released data …; exploratory, not pre-specified"（main.tex 第 160 行也寫 "The earlier audit …"），把 RQ2 列為 "replicated-scene study of the earlier audit; exploratory, not pre-specified"。舊海報也標了「(earlier audit)」和「exploratory」。新海報 RQ3、RQ4 都有狀態，RQ1、RQ2 卻沒有任何狀態字樣，方法帶只寫「01 uses the released ActProbe data」。舊海報的 "All re-use the same rollouts after earlier results were seen: not an independent validation"，在新海報只剩「re-use the same runs」。修法：RQ1、RQ2 圖下各加一行灰字狀態（例如 "Earlier audit; exploratory, not pre-specified."），限制句補上 "not an independent validation"。
3. **手打、依資料而來的計數沒有出處。** `panels[0].key.caption`「points or less in 4 of 5 settings」和 `panels[0].answer`「in four of five settings」中的 4 與 5，是直接打在文案裡的。`numbers` 區塊沒有對應項目，README 的出處表也沒有；ledger 有 QA-RQ1-LOOKUP-NWITHIN = 4、QA-RQ1-N-SEEN = 5。值本身正確，但不符合 rule 2。`rq1_maxgap4` 的集合也是手選（點名排除 OpenVLA）：我把集合改成含 OpenVLA 後，`--check` 仍通過並印出 5.8，與「4 of 5」的說法矛盾。修法：在 `numbers` 加入這兩個計數，用程式算出 |gap| ≤ maxgap4 的設定數，並對 QA- 巨集比對。設計常數（step 130、step 250、last 5 policy calls、× 5 runs）見次要 2。

## 次要問題

1. RQ2 的兩個區間（`rq2_diff_scene` 的 67.0, 74.6；`rq2_drop` 的 5.2, 15.6）取自 `reviewer_compare.csv` 中已取整的字串，再照抄。repo 內已有未四捨五入的值，就是 `docs/experiments/15_four_questions/data/rqa_scene_decomp.csv` 的 init_lo／init_hi（也是 QA-RQ2-STAC-C-13、QA-RQ2-STAC-BMC-13 的來源）。顯示值相同，但圖上的端點偏約 0.13 mm。建議改用該資料檔，並對 QA 巨集比對。
2. 設計常數 step 130、step 250、"last 5 policy calls"、"× 5 runs" 也是手打的。ledger 有 QA-CUT-EARLY-STEPS、QA-CUT-MID-STEPS、QA-MOKA-N-RUNS，建議改以 `{n:…}` 引用。
3. `--check` 的 `MACRO_FILES` 沒有包含 `qa_numbers.tex`、`qb_numbers.tex`，所以 RQ1、RQ2 與方法帶的數字都沒有和報告巨集比對。README 出處表的「無（報告表格是手打的）」已經過時。變異測試也顯示，把答案句中的 `{n:rq2_diff_scene}` 換成手打的「72.0」，`--check` 仍然通過；它不會偵測文案中的手打數字。
4. RQ1 π0 列：查表 83.4 與 ActProbe 83.3 相距 0.78 mm，方形標記（8.5 mm）幾乎完全被圓點蓋住，讀者看不到查表在這一列較高。建議 ActProbe 改用空心圓，或把查表標記畫在上層。
5. 限制句寫 "02–04 use one policy (SmolVLA)"。報告和團隊稿的 RQ4 另有第二個控制模型 π0.5（第 250 步 M7 − M4 = −11.0 [−19.2, −2.3]）。海報只呈現 SmolVLA 沒有問題，但這句話容易被讀成「整個研究只用一個模型」。建議改為 "02–04 show one policy (SmolVLA); the report adds a second (π0.5, few pairs)" 或類似寫法。
6. RQ1 差值欄（−0.2 … +3.6）沒有區間。報告只把 GR00T、OpenVLA 的差距視為成立（QA-RQ1-*-GAPENS 的兩種區間都不含 0）。海報沒有用效果動詞，算是描述，但最好在欄頭或註記加上 "seed mean, no interval"。

## 細節

1. 每題字數（問句 + 答案）：RQ1 33、RQ2 37、RQ3 36、RQ4 39；略高於「約 25–35」，總數 216 在 160–220 之內。
2. Layout dump 中，刻度標籤框和軸標題框重疊 0.3 mm，關鍵數字框和說明框重疊約 1 mm（方法帶 50 與說明文字也是）。PDF 上看不出來，但之後的 PowerPoint 版會直接使用這些框。
3. RQ4 加到 4 列試排時，`--check` 通過、可以編譯，但兩行的列註（"after the freeze"）緊貼下一列的列名，需要多留間距。
4. RQ4 的 `ref_label`（"0 = no difference"）在內容檔中有定義，但因為改畫左右提示而沒有輸出；可以刪除，或改成畫出來。
5. Commit 358925e 的訊息中，trailer 重複了兩次。

## 已確認無問題的項目

- 建置：tectonic 編譯成功。單頁，2383.94 × 3370.39 pt（A0）。log 沒有 Overfull、Missing character 或 undefined，只有 fontspec 對 Math script 的無害警告。字型全部嵌入（TeX Gyre Heros、Noto Sans CJK 子集、Latin Modern Math）。三位作者的中文姓名（林冠辰、邱品諺、蔡承恩）正確顯示。重新產生的 tex 與預覽都和提交版逐位元組相同。
- 字級（取自 dump 與 tex）：標題 96、作者 40、題條 48、問句 34、正文 33、方法 32–33、結論 36、關鍵數字 62、軸標題與註記 26、刻度 28、數值標籤 28。最小 26 pt。圖表區占每個題目區塊約 58–65%。
- 格線：欄寬 385 mm、欄距 21 mm、邊界 25 mm；各帶的 y 座標（175、320、695、1070、1164）與規格一致。
- Dump：219 個基本圖形（text 100、line 82、marker 26、rect 11），每個都有唯一名稱和群組；文字以文字儲存，圖表由 line、rect、marker 組成。
- 圖表：每張 AUROC 圖都有 50 隨機虛線，差值圖有零線和 95% 區間，所有點與區間位置正確，並有直接標籤。
- Rule 3：每題一個問句、一張圖、一句答案。RQ4 寫 "Neither difference can be distinguished from zero"，並以 "On these data … once actions and arm state are known" 限定範圍，沒有一般化的「影像無用」說法。沒有出現 GF7 − GF6，所以不需要同時列出 GF7 − GF4 與置換值；GF7 − GF4 標為 "exploratory, added after the freeze"，其置換對照已通過。M7 − M4 標為 exploratory。RQ3 只有 ActProbe 一列帶判讀（above 0.5，與表一致），總路程一列沒有判讀詞；RQ3 狀態行寫 "Added after the main results were seen; descriptive"，與表中狀態一致。海報沒有出現 A、B 兩個新實驗的任何結果；`_rows_pending` 不會輸出。
- 團隊稿四題的順序和各題重點都在正確的題目中（RQ1 查表 vs ActProbe；RQ2 71.0 → 60.7；RQ3 三點與 50；RQ4 M7 − M4、GF7 − GF4），符合交接檔第 4 節「海報只留一個重點」。
- 參考圖：只採用白底、酒紅、粉紅題條、淡黃結論帶等視覺語言，沒有沿用任何內容、標誌或 QR code。作者照 rule 4 用中文，"Course Final Project, 2026"、程式碼連結和 AI 協助說明都和現行海報相同。
- Rule 1：commit 358925e 只新增 5 個新檔，沒有修改受保護的檔案。隱私：5 個檔案中沒有主機名、私密路徑、使用者名稱、e-mail 或硬體識別碼（連結中的 GitHub 帳號與現行海報相同）。
- `--check` 的變異測試：改 rq3_recent 值、rq2 區間端點、rq2 配對數、data_fail 計數，都會以狀態碼 1 失敗。
