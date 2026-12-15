# 最終獨立查核（W7）：報告、海報、README 與第五部分的結果文件

## 結論

**通過：沒有 blocker，也沒有 major 問題。** 有 9 個 minor 問題，列在第 6 節。其中第 1 到第 4 點各只要改一句話，建議交出前修正。

- 兩個主要比較與打亂標籤的對照，我在資料碟所在的 server 上用 `comp.pairs` 從存檔的分數重算過一次，結果與結果檔一致，差距小於 1e-6（第 2 節）。
- 這一階段新增或修改的數字，我逐一對照了 `complementarity/results/` 的原始值。檢查項目包括尺度（點數或 0–1）、正負號、區間端點、是否只四捨五入一次，以及配對數與場景數。沒有發現錯誤（第 3 節）。
- 判讀用語符合預先約定與更動紀錄 2 的讀法。ΔVision 的結論都限定在 LSTM、前四分之一（c = 13）。每次引用這個結論，都同時寫出打亂標籤後的偏移（−1.8 [−5.3, +1.7]）和較嚴格的讀法（「暫不判定」）。c = 25 的列都寫成「證據不足」。沒有任何地方說影像特徵「主要是視覺訊號」，也沒有引用 +0.246。
- 我自己用 `build_docs.sh` 重建了報告與海報。報告的文字和已提交的 PDF 完全相同，海報的文字也相同，預覽圖逐位元相同。報告共 9 頁，正文在第 8 頁結束。
- 這一階段沒有寫入 `ACTPROBE_AUDIT_ROOT`。不過我找到 18 個更早寫入的 numba 快取檔，見第 6 節第 5 點。

單位：報告、海報與 README 用 AUROC × 100（點數），`docs/experiments/` 用 0–1 尺度。下文照各文件原本的寫法。

## 1. 查核範圍與做法

- 對照的基準是 commit `aceb54e`。用 `git diff aceb54e` 找出新增與修改的文字，範圍包括：`docs/report/main.tex`、`docs/poster/poster.tex`、`README.md`、`docs/experiments/README.md`、`docs/experiments/02_rq2/cases.md`、`docs/experiments/03_rq3/results.md`，以及 `docs/experiments/04_controls/positive_control.md` 新增的一句。
- 數字查核：本機用 Python 標準函式庫寫了兩個小程式，讀結果檔後各四捨五入一次，再和文件逐一比對。程式放在本機的暫存目錄，不進版控。
- 重算：在資料碟所在的 server 上寫了 `$COMP_WORK/audit_tmp/final/recompute.py`（約 2 KB）。執行條件是 `CUDA_VISIBLE_DEVICES=""`、`nice -n 10`、BLAS 執行緒 4，不到一分鐘。沒有用到 GPU，所以沒有執行 `gpu_status.sh`。
- 版面：重建 PDF 後，用 `pdftotext` 比對文字，用 `pdftoppm` 把報告每一頁輸出成 80 dpi 的圖，把第 6 頁的表與圖、作者姓名輸出成 200 到 300 dpi，把海報的第 7 節與第 4 節輸出成 100 dpi，再逐張目視檢查。

## 2. 用 `comp.pairs` 重算的結果

分數來源：
- ΔFusion：`comp.fusion.percentiles`（val 校準）。融合分數 = STAC-Single 百分位與 SAFE-LSTM 各 seed 百分位的平均，再用 `CP.difference(…, tol_a = 1e-9, tol_b = 0)` 相減。
- ΔVision：`$COMP_WORK/rq3/scores/<run>/lstm-M{6,7}-c{13,25}.npz`，用 `CP.difference(M7, M6, c, 1e-6, 1e-6)` 相減。

| 項目 | 我重算的值 | 結果檔 | 一致 |
|---|---|---|---|
| ΔFusion，c = 13 | −0.006303，95% [−0.025877, +0.011745]，97.5% [−0.029348, +0.013804]，1,190 / 188 / 10 | `02_rq2/fusion_diff.csv` 第 1 列 | 是 |
| ΔFusion，c = 25 | +0.015542 [−0.002491, +0.033249]，815 / 151 / 10 | 第 15 列 | 是 |
| 融合 AUROC，c = 13 / 25 | 0.600420 [0.554307, 0.644181] / 0.770143 [0.724438, 0.815456] | `fusion_auroc.csv` 第 7、22 列 | 是 |
| ΔVision，c = 13（主要） | −0.018768，95% [−0.058153, +0.019327]，97.5% [−0.064376, +0.024804] | `03_rq3_vision/delta_vision_main.csv` 第 1 列 | 是 |
| ΔVision，c = 25 | +0.032720 [−0.011019, +0.074855] | 第 7 列 | 是 |
| 打亂標籤 M7 − M6，c = 13 | −0.018347 [−0.053405, +0.016579]；M7 0.4818、M6 0.5001 | `contrasts_negctl_M6M7.csv`、`negctl_summary.csv` | 是 |
| 打亂標籤，同初始化 seed 相減 | −0.0164 / −0.0189 / −0.0197 | `delta_vision_negctl_M6M7.csv` 的 `paired_seed*` | 是 |

## 3. 逐一對照的數字（來源都在 `complementarity/results/`）

報告第 7 節與表 6、海報第 7 節、README、`docs/experiments/README.md`：

- STAC-Single 60.7 [56.1, 65.0] / 75.5 [70.8, 80.0]；SAFE-LSTM 57.8 [54.0, 61.5] / 69.4 [64.9, 73.5]；ActProbe 59.2；融合 60.0 [55.4, 64.4] / 77.0 [72.4, 81.5]。來源 `02_rq2/fusion_auroc.csv` 第 1、2、3、7、16、17、22 列。
- ΔFusion −0.6 [−2.6, +1.2]，97.5% [−2.9, +1.4]；c = 25 +1.6 [−0.2, +3.3]；+ ActProbe +0.4 [−0.9, +1.7]。來源 `fusion_diff.csv` 第 1、15、3 列。
- 三個 seed 都是負的（−0.0017 / −0.0139 / −0.0034）；任務 6 負、3 正、1 零。來源 `fusion_per_seed.csv` 第 1 到 4 列。
- 分歧 38.6% 對 29.4%，差 9.1 [6.3, 12.3]；φ 0.203 [0.145, 0.260]，海報寫 0.20 [0.14, 0.26]，各從原始值四捨五入一次。來源 `disagreement.csv` 第 1 列。
- Oracle 78.5 [75.4, 81.4] / 87.9 [85.0, 90.8]；獨立假設下 83.4。來源 `oracle.csv` 第 1、4 列。
- 修正 31.7 對、弄錯 38.0 對。來源 `fixed_broken.csv` 第 4 列。
- M4 58.8 [54.9, 62.6] / 69.6 [64.9, 74.0]；M6 58.9 [54.9, 62.7] / 63.1 [58.8, 67.6]；M7 57.1 [53.2, 61.0] / 66.4 [61.6, 71.0]。來源 `03_rq3_vision/auroc_main.csv` 第 4、6、7、21、23、24 列。
- ΔVision −1.9 [−5.8, +1.9]，97.5% [−6.4, +2.5]；c = 25 +3.3 [−1.1, +7.5]；LR +0.8 / −0.4；任務 4 正 6 負。來源 `delta_vision_main.csv` 第 1、7、4、10 列，`delta_vision_directions_main.csv` 第 11 列。
- 打亂標籤：M7 − M6 −1.8 [−5.3, +1.7]；M7 48.2 [45.3, 51.2]；M6 50.0 [46.9, 53.0]。來源 `contrasts_negctl_M6M7.csv`、`negctl_summary.csv`。
- Visual Swap：−2.1 [−5.3, +1.2] / −11.8 [−16.3, −7.3]；20 個 repeat 全部下降。來源 `swap_main_lstm_M7.csv`。
- 成本：4.0 / 14.1 / 233.7 ms；每次呼叫 9.35 ms，即 (233.75 − 14.05) / 24 + 0.196；參數量 954,241。來源 `cost.csv`。
- Positive Control：99.5 [99.3, 99.6]；分層 96.4 [95.6, 97.0]；非線性 Proprioception（proprio_tc_hgb，分層）95.7；影像多 +0.7 [+0.2, +1.2]，標為 exploratory。來源 `04_controls/probe_auroc.csv` 第 1、2、23 列，`probe_differences.csv` 第 13 列。
- 71,570 次呼叫，來源 `01_rendering_full/verify_summary.json`。每折 1,920 筆訓練 episode：RQ3 自己的 `$COMP_WORK/rq3/splits.json` 每折都是 `n_train_eps = 1920`，與 `00_foundation_calib/counts.csv` 相同。
- 「前四分之一沒有任何 M1–M7 達到 60.7」：c = 13 的最大值是 LR M7 60.3，成立（`auroc_main.csv`）。
- 海報第五個統計格的 +1.2 / +1.9，是兩個主要比較的 95% 上界。
- `docs/experiments/README.md`：Reproduction 的最大差 9.7e-17（`00_foundation/gate.json`）；末端位置誤差 5.96e-8 m（`verify_summary.json`）；配對數 1,190 / 188 / 10 與 815 / 151 / 10。

`03_rq3/results.md` 的新數字：

- 同初始化 seed 相減：(b) −0.016 / −0.019 / −0.020；seed 3–12 中 7 個負，範圍 −0.066 到 +0.028；(a) 定義下 6 個負。來源 `delta_vision_negctl_M6M7*.csv`。
- M4 − M1：c = 25 時 LSTM −0.032、LR +0.021；c = 13 時 LSTM +0.003、LR +0.013。M5 − M1 在兩個時點都是 LSTM 負、LR 正。來源 `delta_vision_main.csv`。
- 每折 320 個訓練場景 × 6 = 1,920。

`04_controls/positive_control.md`：15 個（Probe，折）中有 4 個選到 255（proprio_hgb 兩折、proprio_tc_img_hgb 兩折）；+0.010 來自 `probe_differences.csv` 第 15 列。都正確。

`02_rq2/cases.md`：

- 事件時間表的所有比例：69.5、21.4、77.4、23.8、59.7、30.6、100.0、58.1、48.8、18.9、81.1、31.3、63.4、23.4、77.5、28.7。中位數 199、161.5、311、188、198。第二部分的算法：74.8、26.5、75.6、23.5。「約 71%」= 1 − 0.287。來源 `02_rq2_cases/event_timing.csv`。
- 各格配對數 407 / 148 / 147 / 183 / 305，來源 `02_rq2/cases_c13.csv`。
- 12 對的百分位、margin、事件步數與事件 call，對照 `chosen_pairs.csv`。
- 挑選規則：12 對都是 `cases_c13_candidates.csv` 中該格 `candidate_rank = 1`，而且 margin 是該格最大的。精簡圖三條各取「只有一個監控器對」兩格中 margin 較大的一格：0.127 > 0.042、0.042 > 0.021、0.079 > 0.019。三條都符合規則。
- 我打開了 `fig_cases.png`。在 c = 13，曲線的高低與表中的百分位一致；第一張影像兩列相同；三角形在 call 18；成功那次在 21 次呼叫時結束。

`fig_deltas`：`summary_figures.py` 從來源 CSV 讀值，不是寫死在程式裡。`fig_deltas_values.csv` 的 9 列與來源檔的列號、值都相符。圖中的點與區間在目視精度內和數值一致。

## 4. 舊內容是否改動

- 報告：把第 7 節從新版移除後比較數字，舊版的每一個數字在新版都還在。diff 只動了這些地方：檔頭註解、作者、摘要第 (6) 點與建議句（原句保留並延長）、貢獻第 (vi) 點、限制兩句、結論三句與第 4 項建議、AI 聲明延長。
- 海報：比較第 1 到第 6 節與建議框的數字。只出現在舊版的數字，都是版面參數（row、rowspan、arraystretch、字級）。內容的數字沒有消失。文字只改了兩處：「Lookup table + STAC-Single」縮成「Lookup + STAC-Single」，第 3 節的說明句移到表下。
- README：只有新增，加上「four parts」改成「five parts」、引用格式的作者 TODO 換成姓名。

## 5. 建置、版面與 repository

- 建置：`build_docs.sh` 回傳 0。報告 9 頁，letter 大小，log 中沒有 overfull 或 underfull。海報 1 頁 A0，只有一個 15 pt 的 overfull hbox，在 `\end{tcbposter}`，舊版就有。重建結果與已提交的 `docs/report.pdf`、`docs/poster.pdf` 文字相同，`docs/poster_preview.png` 逐位元相同（1192 × 1686）。
- 頁數：第 7 節在第 6 到第 7 頁，結論、Code 與 AI 聲明在第 8 頁，參考文獻從第 8 頁右欄到第 9 頁。正文在第 8 頁結束，符合頁數限制。
- 目視檢查：表 6 在 200 dpi 下每格都讀得清楚。圖 4 的標籤清楚，±δ 帶與星號都在。報告與海報的中文姓名都正確顯示，沒有缺字。海報第 7 節沒有超出框線，也沒有重疊。
- leak check：用 `leak_patterns.txt` 對整個 tracked tree 做 `git grep`，另外對這一階段的 PDF、PNG、OTF 跑 `pdftotext` 與 `strings`。這一階段的檔案沒有命中。第 4 部分有 5 個舊檔命中，見第 6 節第 6 點。
- 電子郵件：這一階段新增的行與兩份 PDF 都沒有。整個 tree 只有第三方 `ieeenat_fullname.bst` 檔頭裡原作者的地址，`aceb54e` 之前就有。
- 檔案大小：沒有超過 3 MB 的檔案。最大的圖是 `fig_cases.png`，640 KB，其餘都小於 800 KB。沒有 npz 之類的資料檔或模型檔。
- server 端：
  - `find "$ACTPROBE_AUDIT_ROOT" -newer "$COMP_WORK/.started_marker" -not -name '*.log'` 找到兩類檔案。一是共用的 GPU 感測紀錄 `logs/sensor/gpu_log.csv`，由既有的紀錄器寫入，先前的查核已說明過。二是 18 個 numba 快取檔，見第 6 節第 5 點。這一階段沒有寫入任何檔案。
  - 沒有名為 `comp-*` 的 tmux session。
  - `$COMP_WORK` 各目錄的大小：frames 9.8 GB、rq3 5.1 GB、poscontrol 444 MB、feats 436 MB、cache 331 MB、calib 21 MB、pydeps 17 MB、out 15 MB（其中 02_rq2_cases 2.8 MB、05_summary 132 KB 是這一階段新增的）、audit_tmp 2.2 MB、logs 1 MB。我自己只新增一個約 2 KB 的程式。資料碟使用率 90%。

## 6. 發現的問題（都是 minor）

1. **「分析計畫在結果之前就已固定」的說法少了一個但書。**
   - 位置：報告 AI 聲明的「the analysis plan of Sec. 7 was fixed before its results」，以及海報「Code and limits」的同義句。
   - 問題：更動紀錄 2 是結果已知之後才寫的。它記錄了 Robustness 方向不一致時的讀法，而 ΔVision 的結論只限 LSTM、c = 13，正是來自這個讀法。報告與海報都寫出了較嚴格的讀法，所以並沒有挑對自己有利的讀法；但這句話本身沒有交代這個時間順序。
   - 建議：加一個子句，例如「one reading of its robustness check was recorded after the results; both readings are reported」。
2. **「沒有任何 M1–M7 設定高於 STAC-Single」沒有限定時點。**
   - 位置：`03_rq3/results.md` 結論第 5 點，以及 `docs/experiments/README.md` 的 RQ3 段。
   - 問題：c = 25 時，LR 的 M4、M5、M6、M7 點估計是 0.757、0.758、0.764、0.761，都高於 STAC-Single 的 0.755（`auroc_main.csv`；results.md 第 5.3 節的表也列出 +0.006、+0.010）。括號裡「c = 13 為 0.607」的寫法語意不清。報告與海報都已限定在前四分之一。
   - 建議：改成「在 c = 13，沒有任何……」。
3. **`03_rq3/results.md` 第 9 節的「影像組別沒有增益」說得太滿。** c = 13 的結論是「增益有限（小於 δ）」，c = 25 是「證據不足」。建議改成「影像組別在 c = 13 沒有超過 δ 的增益」。
4. **`02_rq2/cases.md` 的時間敘述，有兩處應補上「依規則標籤」。**
   - 開頭的「答案是大部分不是」與「c = 13 的排序大多是在失敗事件發生之前做的」，沒有在同一句註明事件時間是沒有人工驗證的規則標籤。這一點在「限制」一節有寫。預先約定第 7 節也說明沒有獨立的事件時間標註。文件沒有聲稱有提前預警的能力，但建議在這兩句補上「依規則標籤」。
   - 「產出」表說 `fig_cases` 是「給論文與海報的精簡圖」，但報告和海報都沒有收這張圖，報告只引用 `cases.md`。
5. **`ACTPROBE_AUDIT_ROOT` 中有 18 個 numba 快取檔，是先前階段留下的，可能由本計畫的程式寫入。**
   - 位置：`env_rollout/lib/python3.12/site-packages/robosuite/utils/__pycache__/*.nbi|*.nbc`。
   - 時間：2026-12-16 00:08 到 00:56，晚於 `.started_marker`，落在影像還原與還原查核執行的時段。
   - 可能的原因：在那個 venv 中 import robosuite 時，numba 的 `cache=True` 自動寫入快取。先前的查核只檢查了 01:10 之後的檔案，所以沒有發現。
   - 影響：這些檔案不影響任何結果，也可以重新產生；但它們違反了「只讀」的規則。我沒有刪除它們，因為規則同樣禁止刪除。
   - 建議：由負責人決定如何處理。之後在 `env.sh` 設定 `NUMBA_CACHE_DIR=$COMP_WORK/cache/numba`。
6. **leak pattern 在第 4 部分的 5 個舊檔中命中。** 這些檔案在 `wam/` 之下，內容是 home 目錄開頭的相對路徑（`~/agent-runs/…`），從 `bf4f462` 起就在 repo 中，不屬於這一階段。建議負責人決定是否清除。
7. **海報第 4 節與第 6 節的圖縮小後，圖中原有的標籤在 A0 上偏小。** 第 4 節的圖寬由 0.86 縮到 0.575，第 6 節的 transfer heatmap 由 0.35 縮到 0.28，heatmap 格內的數字很難讀。這兩張是舊圖，重點數字在文字中都有，所以不影響內容。
8. **`delta_vision_main.csv` 的 `rule7_reading` 欄位內容過時。** 這個欄位仍寫著「IF all checks pass (pending)」。最終的判讀以文件為準，數字沒有問題。
9. 海報那個 15 pt 的 overfull hbox，舊版就有，看不出對版面有影響。

查核者：W7（最終獨立查核），2026-12-16。
