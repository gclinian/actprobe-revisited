# v3 Y6 最後檢查

## 文件

查核時間：2026-12-17 19:40–20:00（台北時間）。查核對象：HEAD `5332378`。查的是第二輪查核之後的手動修改：`d289767`（報告 `c83809a` → `d289767`、海報 `12472cc` → `d289767`）與 `5332378`（README.md、`docs/experiments/README.md`、`docs/experiments/10_final_v3/README.md`、`docs/progress/STATUS.md`）。

**結論：通過。沒有 blocker，沒有 major；有 7 個 minor。**

### 1. 逐行檢查改動（報告 19 處、海報 4 處）

- **新的數字。** 新增的巨集只有 `\Vci{A-c25-OWN7m4}` 與 `\Vci{A-c25-PEER7m4}`，放在 §4 Results 的「at c = 25 they are …」。兩個 id 的 quantity 欄就是「Own(M7) − Own(M4)」與「Peer(M7) − Peer(M4)」，population A，c = 25，和句子說的一致。印出的值是 −5.5 [−10.1, −1.5] 與 −4.0 [−8.4, +0.0]，與表格相符。句子只列數值，沒有讀法。
- **新的手寫數字。** 只有 §3 的「−3.6 without the two OpenVLA cells, where the consistency error carries no signal」。這句話和舊報告（7d653bc）第 191 行逐字相同：「(mean −0.0; −3.6 without the two OpenVLA cells, where the consistency error carries no signal)」，意思沒有變。摘要的「over nine published cells」對應舊報告第 189、191 行的「nine cells」。表 1 的「below 3 points」就是 δ。
- **措辭。**
  - 摘要 RQ1：同任務差值後加上「negative with the tasks fixed; the task-level interval contains zero」，`S-UNS-SAME-MEAN` 的上界是 −3.0，`S-UNS-SAME-MEAN-TASKBOOT` 是 [−24.8, +6.4]，兩者相符。但少了「not pre-specified」，見 minor 1。
  - 摘要 RQ2、表 1：ΔFusion 的讀法限定在第一個四分之一，符合規則。
  - 摘要 RQ3：先寫「not judged (rule fixed in advance)」與低錯配一半的區間，再寫合併的 D，並加上「an artificial contrast built with the true outcomes and not a deployable score」。符合規則 5（B）。
  - 表 1 RQ3 列：「a frame swap at mid-episode lowers M7」，`N-G-swap-25` 是 −11.8 [−16.3, −7.3]，上界小於 0。
  - 表 3：表說在表的上方，先寫「mechanism is not judged」。縮寫（dist.、Rev. − Mat.、random swap = 第一階段的分析）都在表說中說明。列標籤和 id 對得上（Original (natural) = `B-c*-ORIG`，D, all pairs = `B-c*-D`，Natural M7 − M4 = `B-c*-NAT-M7m4`，Random swap = `B-c*-P1SWAP`）。
  - 附錄 A 兩張解讀表：「do not call an indistinguishable difference equivalent」符合「indistinguishable 不說成 equal」。
  - 附錄 F：補上漏掉的空格，現在是「stay open. The vision」。
  - 海報：問題條改成「M7 is not established above M4」。RQ2 的正式讀法改成「after the replacement only M6 at c = 13 retains most …; at c = 25 … cannot be attributed to the extra images」，和 A 解讀表第 1、2 列一致。RQ1 只改了間距。RQ2 第一點的「within a scene,」見 minor 2。
- 新改的地方沒有重複、互相矛盾或文法錯誤。

### 2. 建置

- 在本 item 自己的 scratchpad 目錄，用 `build_docs.sh` 從 HEAD 重建。報告 19 頁（letter），海報 1 頁（A0）。
- **log。** 沒有 undefined reference 或 undefined citation。BibTeX 只有一個警告：dinov3 條目的 year 是空的，這個條目本來就沒有年份。海報只有一個 overfull：`poster.tex:226` 的 15.0 pt，位在 tcbposter 環境結尾，看不到。
- **報告的 overfull。** `cvpr.sty` 設了 `\hfuzz=30pt`，所以 log 不會列出小於 30 pt 的 overfull。我把副本改成 `\hfuzz=0.1pt` 再建一次，log 仍然沒有任何 overfull。式 (2) 現在在欄內。
- **硬性條件。** 第 8 頁左欄在 AI 聲明的「… and the v3 specification;」結束，聲明的其餘部分在第 8 頁右欄上方，到「(S, A, B) are exploratory.」結束。References 緊接著從第 8 頁右欄開始，第 9 頁沒有聲明的文字。條件成立。
- **與 repo 中的檔案比較。** `docs/report.pdf`、`docs/poster.pdf` 的 pdftotext（-layout）與我的建置逐位元相同。`docs/poster_preview.png` 與我用 36 dpi single-file 產生的圖都是 1192×1686，解壓後的像素資料完全相同。
- **metadata。** 兩份 PDF 都沒有 Author 欄位，也沒有路徑或使用者名稱。唯一的帳號字串出現在 GitHub repo 網址的連結中；把網址留在文件裡是作者已經列為待決的事項。

### 3. 目視檢查

我看了報告每一頁（75 dpi；第 1、4、6、7、8 頁用 110 dpi）、海報整頁（45 dpi），以及海報問題條、RQ1、RQ2 三塊 110 dpi 的裁切。

- 式 (2) 分成三行，在左欄內。
- 表 3 在第 7 頁左欄內，可以讀，表說在表的上方。
- 沒有文字互相重疊。海報各區塊的內容都沒有超出框線；RQ1 最後一行與 RQ2 最後一點都在框內。
- 三位作者的中文姓名在報告第 1 頁與海報標題列都有。

### 4. 數字重算

我寫了一個程式，從兩張正式表格的 value/point、lo95、hi95 欄計算：乘以 100，以 Decimal half-even 進位到一位小數，差值加上正負號，再到 pdftotext 的輸出中找值與區間。範圍是報告的摘要與 §3–§6（含式與表）以及海報。共比對 120 個（id，文件）組合，其中 116 個的值與區間都找到。另外 4 個沒有自動找到，逐一確認後都是比對程式的格式問題，文件印的值正確：

- `P2:G-negctl`：unit 欄沒有標成 difference，程式沒有加正負號；文件印的是 −1.8 [−5.3, +1.7]。
- `B-c25-M6-D`：原始值恰好是 0，印成無號的「0.0」。
- 海報的 `S-UNS-POOL-MEAN` 與 `P2:G-stac-13`：只印值、不印區間，值 +6.2 與 60.7 都找到。

新增的 `A-c25-OWN7m4`、`A-c25-PEER7m4` 都相符。

### 5. README 與進度表

- 頁數 19、正文 8 頁、References 從第 8 頁開始、附錄 A–I 的內容、新舊標題、各查核紀錄的 major 數與通過狀態（v3_related 3 個 minor、v3_assets 6 個 minor、v3_report_numbers 兩輪通過、v3_report_exam 第一輪 4 個 major、v3_poster 第一輪 2 個 major），都與檔案、PDF 及查核紀錄相符。
- 四份檔案以及兩份 map 中的相對連結共 204 個，全部指向存在的檔案或目錄。
- STATUS 最後一筆的三點結論：RQ2、RQ3 符合規則；RQ1 少了「not pre-specified」，見 minor 1。
- 「641 處、377 個 id」已經過時，見 minor 3。

### 6. 兩份 map 的最後一節

- `poster_map.md` 第 7 節列的 4 處改動，與 `git diff 12472cc d289767` 完全一致。
- `report_map.md` 第 7 節列了全部改動（表 3 表說新增的「random swap: the phase-1 analysis」包含在「縮寫寫進表說」中）。有兩處不準確，見 minor 4、5。

### 7. 發現（全部是 minor）

1. **RQ1 的任務層級區間沒有標「not pre-specified」。**
   - 位置：`docs/report/main.tex` 第 60 行（摘要）與 `docs/progress/STATUS.md` 第 184 行。
   - 原文：「(negative with the tasks fixed; the task-level interval contains zero)」；STATUS：「把任務也當成樣本的區間包含 0」。
   - 規則：「the task-level interval (not pre-specified) contains zero」。§3（第 190 行）有寫 not pre-specified。
   - 建議：摘要改成「the task-level interval, not pre-specified, contains zero」；STATUS 改成「把任務也當成樣本的區間（非事先指定）包含 0」。
2. **海報 RQ2 第一點把兩個數字都說成同場景內。**
   - 位置：`docs/poster/poster.tex` 第 118 行。
   - 原文：「within a scene, STAC-Single drops 70.9 → 60.7 (first quarter)」。
   - 來源：70.9 是全部同任務配對，60.7 才是同場景配對（舊報告第 243 行；本報告 §4 寫「from 70.9 over all same-task pairs to 60.7 inside one scene」）。
   - 建議：「STAC-Single drops from 70.9 (all same-task pairs) to 60.7 within a scene (first quarter)」。
3. **巨集數量過時。**
   - 位置：`docs/progress/STATUS.md` 第 179 行。
   - 原文：「報告 641 處、377 個 id」。
   - 實際：`d289767` 新增 2 次呼叫、2 個新的 id，所以 HEAD 的 main.tex 是 643 處、379 個 id（用同一種計數方法，`c83809a` 是 641 / 377）。
   - 建議：改成「報告 643 處、379 個 id（查核時是 641 / 377；之後新增的 `A-c25-OWN7m4`、`A-c25-PEER7m4` 在 v3_y6_final.md 重算相符）」，並把這兩個 id 補進 `report_map.md` 第 4 節的 id 清單。
4. **report_map 說新數字都由巨集印出，但有一個手寫數字。**
   - 位置：`docs/experiments/10_final_v3/report_map.md` 第 155 行。
   - 原文：「新出現的數字都由巨集印出」。
   - 實際：§3 新加的 −3.6 是從舊報告第 191 行照抄的手寫數字，同一節的表格也這樣記。
   - 建議：「新出現的表格數字都由巨集印出；−3.6 照抄舊報告第 191 行」。
5. **report_map 第 5 節的頁面位置已經過時。**
   - 位置：`docs/experiments/10_final_v3/report_map.md` 第 114 行。
   - 原文：「AI 聲明在第 8 頁左欄結束；References 從第 8 頁右欄開始 … §6 7 … B 10 … D 11」。
   - 實際（HEAD）：聲明在第 8 頁右欄結束；§6 從第 8 頁開始；附錄 B 從第 9 頁開始；附錄 D 從第 12 頁開始。
   - 建議：照實際頁面更新，或註明這一節記錄的是 `c83809a` 之前的建置。
6. **兩處狀態說得比查核結果多。**
   - `docs/experiments/README.md` 第 336 行寫「措辭問題全部修正」。但 v3_final 第三輪的結論是不通過（1 個 major 在 STATUS），18:44 的修正之後沒有再複核。建議改成「第三輪留下的 STATUS 措辭問題已於 18:44 修正（未再複核）」。
   - STATUS 第 34 行與第 180 行寫 Y6「完成，已獨立驗證」、「第二輪留下的小問題…已處理」。但 `d289767` 的手動修改在寫這兩行時還沒有人查過，而且 report_map 列出了沒處理的項目（表 16、17 的字仍偏小，附錄 G 的舊句）。建議改成「已處理大部分（未處理的見 report_map 第 7 節）」，並在第 34 行加上本檢查。
7. **海報的 ActProbe 數字少了限定語（不是這次改動造成的）。**
   - 位置：`docs/poster/poster.tex` 第 99 行。
   - 原文：「+9.2 → −0.0」「ActProbe's lead over a training-free score: pooled → same task (earlier audit)」。
   - 問題：摘要已經補上「mean over nine published cells」與「still running」，海報還沒有。
   - 建議：「ActProbe's mean lead over a training-free score in nine published cells: pooled → same task, still running (earlier audit)」。
