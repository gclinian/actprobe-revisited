# 交接狀態：訓練診斷實驗、四題報告與 A0 海報

寫定時間：2026-12-22 18:45（台北時間）；19:01、19:08 依兩次獨立核對的結果修訂，19:18 補上第四輪的結果。對應組內 12/22 的交接檔（補訓練實驗、重整研究報告與 A0 直式海報）。規則與每一步的紀錄在 [`plan/PLAN_GF_LEARNING.md`](plan/PLAN_GF_LEARNING.md)，第 13 節是執行紀錄。

> **2026-12-22 晚間更新（以此為準，下文保留當時的紀錄）。** 英文報告與海報已同步 [`研究報告整理_新版.md`](研究報告整理_新版.md) 的論述。報告現為 50 頁，正文仍到第 8 頁。海報改為內容較多的 v6（正文約 550 字）；PowerPoint 版已用真正的 PowerPoint 開啟並匯出 [`poster_from_pptx.pdf`](poster_from_pptx.pdf)。移動量配平的新區間（`experiments/16_motion_matched/`）尚未由另一人獨立重算；新版報告與海報也還沒有經過獨立查核。

## 1. 一句話

兩個新實驗都做完並評估過一次。訓練更久（A-DD = +0.4 [−0.4, +1.3]；GF7 自己的變化 0.0、GF4 −0.4）或訓練資料量不同（B-DD = +0.0 [−4.8, +4.9]；GF7、GF4 各自 +7.2，僅描述），「有影像減無影像」這個差距的變化都無法與零區分；兩項都加註「對照不穩定」（五組打亂標籤中有 3 組不符合對照條件）。代號與完整數字見第 3 節。

報告已依四個研究問題改寫，海報重做成 A0 直式，LaTeX 與 PowerPoint 兩套來源都在。**沒做到的交付項目是 `docs/poster_from_pptx.pdf` 與 PowerPoint 版的預覽圖**：這台機器沒有能開啟 PowerPoint 檔的程式，PowerPoint 版只做過結構檢查，還沒有人實際開過。

## 2. 交付檔案

| 項目 | 路徑 | 狀態 |
|---|---|---|
| 英文報告 | [`report.pdf`](report.pdf)；原始檔是 `report/` 整個資料夾（[`main.tex`](report/main.tex)、`main.bib`、`*_numbers.tex`、`v4d_perm_table.tex`、`cvpr.sty`、`ieeenat_fullname.bst`、`fonts/`、`fig/`） | 49 頁；正文到第 8 頁，參考文獻從第 8 頁開始；0 個溢出、0 個未定義的引用 |
| 海報（LaTeX） | [`poster.pdf`](poster.pdf)；原始檔 [`poster/poster.tex`](poster/poster.tex) | 單頁 2383.94 × 3370.39 pt（A0 直式）；英文正文 215 字；最小字級 26 pt |
| LaTeX 版海報的預覽 | 整頁 [`poster_preview.png`](poster_preview.png)；局部放大（上半、下半）[`poster_preview_detail_top.png`](poster_preview_detail_top.png)、[`poster_preview_detail_bottom.png`](poster_preview_detail_bottom.png) | 兩張放大圖中間重疊約 120 px（19:08 重新產生）；我與第四輪的檢查者都看過現在的版本，沒有重疊、被截掉或被線穿過的字 |
| 海報（PowerPoint） | [`poster.pptx`](poster.pptx) | 單張 30,276,000 × 42,804,000 EMU（PowerPoint 的長度單位，914,400 EMU = 1 英吋，即 84.1 × 118.9 cm）；全部是原生文字框與圖形，沒有圖片；**尚未用 PowerPoint 開啟過** |
| PowerPoint 匯出的 PDF | `poster_from_pptx.pdf` | **沒有產生**，見第 5 節第 1 點 |
| PowerPoint 版的整頁預覽與局部放大圖 | （無） | **沒有產生**（要先有匯出的 PDF），見第 5 節第 1 點 |
| 海報的共用內容與產生器 | [`poster/poster_content.json`](poster/poster_content.json)、[`../complementarity/scripts/make_poster.py`](../complementarity/scripts/make_poster.py)、[`poster/README.md`](poster/README.md) | 兩版海報都由同一份內容檔產生；`--check` 把每個數字對回結果表與報告巨集 |
| 繁中整理稿 | 原稿 [`研究報告整理.md`](研究報告整理.md)（沒有改動）；更新版 [`研究報告整理_更新版.md`](研究報告整理_更新版.md) | 更新版文末有 33 列的「與原稿的差異」，每一列可以單獨還原 |
| 新實驗的結果 | [`../complementarity/results/gf_learning_v1/`](../complementarity/results/gf_learning_v1/README.md)（[摘要](../complementarity/results/gf_learning_v1/summary_zh.md)、[表](../complementarity/results/gf_learning_v1/tables_zh.md)、`contrasts.csv`、`metrics.csv`、圖 A、圖 B） | 交接檔列出的檔案都在；兩個大檔分段提交（見第 5 節第 6 點） |
| 新實驗的說明 | [`experiments/14_gf_learning/README.md`](experiments/14_gf_learning/README.md) | |
| 整理稿的數字清單（ledger） | [`experiments/15_four_questions/ledger_A.md`](experiments/15_four_questions/ledger_A.md)、[`ledger_B.md`](experiments/15_four_questions/ledger_B.md)、[`report_map.md`](experiments/15_four_questions/report_map.md) | 整理稿 205 個數字逐一對回結果表 |
| 查核紀錄 | `experiments/05_audit/` 下的 `gfl_*.md`（實驗）與 `rq4_*.md`（報告、海報） | 見第 4 節 |
| 舊版 | [`archive/report_gf_6242152.pdf`](archive/report_gf_6242152.pdf)、[`archive/poster_gf_6242152.pdf`](archive/poster_gf_6242152.pdf)；舊原始檔用 `git show 6242152:docs/report/main.tex` | 與 `6242152` 逐位元相同 |

## 3. 新實驗

三個模型的代號：GF4 是只看動作、手臂狀態、任務與時間的門控模型（沒有影像）；GF6 另外加上起點畫面（同一張用兩次）；GF7 加上起點畫面與當下畫面。Δ = GF7 − GF4，就是「有影像減無影像」。A-DD、B-DD 是 Δ 在兩種條件之間的差。

**完成數。** 預定 2,460 次訓練，完成 2,460 次，漏件 0，失敗 0，沒有重啟。

| 批次 | 內容 | 次數 |
|---|---|---:|
| K1 | 真實標籤：A（GF4、GF6、GF7，100% 資料）與 B（GF4、GF7，25 / 50 / 75%） | 540 |
| K2 | 打亂標籤第 0 組：GF4、GF7 在 25% 與 100% | 240 |
| K3 | 另外兩組資料子集 | 720 |
| K4 | 另外四組打亂標籤 | 960 |

K3、K4 是交接檔列為可選的部分，因為每次訓練只要十幾秒，全部做了。裝置是 server D（實驗室的一台 GPU 伺服器）的一張 RTX 4090，12/22 14:58 開始、17:01 結束。正式評估在 17:12 執行，只執行一次。

**結果**（同場景 AUROC × 100，815 對、151 個場景、第 250 步；Δ = GF7 − GF4）：

| 比較 | 數值 [95% 區間] | 讀法 | 對照 |
|---|---|---|---|
| **A-DD**：Δ（跑滿 100 輪後選模）− Δ（原本的提前停止） | +0.4 [−0.4, +1.3] | 無法區分 | 成立；對照不穩定 |
| 　GF7 自己的變化 | 0.0 [0.0, 0.0] | 無法區分 | 成立；對照不穩定 |
| 　GF4 自己的變化 | −0.4 [−1.3, +0.4] | 無法區分 | 成立；對照不穩定 |
| Δ，原本的提前停止 | −3.3 [−7.3, +0.6] | 無法區分 | 成立；對照不穩定 |
| Δ，跑滿 100 輪後選模 | −2.8 [−6.8, +1.0] | 無法區分 | 成立；對照不穩定 |
| **B-DD**：Δ（100% 資料）− Δ（25% 資料） | +0.0 [−4.8, +4.9] | 無法區分 | 成立；對照不穩定 |
| Δ，25% 資料 | −2.9 [−7.5, +1.7] | 無法區分 | 成立 |

表只有 7 列，但判讀的比較有 8 項：實驗 B 在 100% 資料的 Δ 與「Δ，跑滿 100 輪後選模」是同一個數，沒有另列。加註「對照不穩定」的 7 項是除了「Δ，25% 資料」以外的全部。

- A-DD 的 +0.4 全部來自 GF4：GF7 在兩種選模規則下，15 組（5 折 × 3 個訓練種子）都選到同一份權重。所以它不能寫成影像模型因為訓練較久而進步。
- B：GF7 與 GF4 從 25% 到 100% 資料各自的變化是 +7.2 [+3.4, +10.9] 與 +7.2 [+3.6, +10.9]（僅描述）；差距的變化 B-DD 無法區分（對照不穩定）。
- 「對照不穩定」的意思：判讀依事先寫定的規則只看第 0 組打亂標籤，這一組在 8 項比較都符合條件；但五組打亂標籤裡有 2 或 3 組不符合，所以 7 項加註「對照不穩定」。
- 原本提前停止的規則與先前的 Gated Fusion 實驗逐位元一致（180 / 180 次訓練、45 / 45 個入選模型）。
- 這些都是原研究完成後追加的探索性訓練診斷，只用 SmolVLA；結論限於測過的設定（100 輪、4 組超參數、這個門控模型、每折 25–100% 的訓練場景、模擬）。

**續跑指令**（訓練已完成，只供重做時使用；都要在伺服器上的 repo 目錄先執行 `source complementarity/env.sh`，因為需要伺服器上的執行資料夾）：`bash complementarity/tools/gf_learning_driver.sh gf_learning_v1 <GPU index> 5 K1,K2,K3,K4`；確認完整用 `$COMP_PY -B complementarity/scripts/gf_learning.py --run gf_learning_v1 --status`。細節在結果資料夾 README 的第 2、3 節。

## 4. 已經驗證的項目

每一項都由沒有參與製作的另一個 agent 檢查，自己寫程式重算，不採信製作者的說法。下表的「major」指會誤導讀者的問題（數字錯、該有的讀法或註記缺漏、交付檔壞掉）。

| 項目 | 結果 | 紀錄 |
|---|---|---|
| 訓練端程式 | 第一輪未通過（3 項測試沒涵蓋到的缺口，程式本身沒錯），補測試後通過 | [`gfl_code_train.md`](experiments/05_audit/gfl_code_train.md) |
| 評估端程式 | 第一輪未通過（未完成時的評估可以重複執行，繞過「只評估一次」），修正後通過 | [`gfl_code_eval.md`](experiments/05_audit/gfl_code_eval.md) |
| 結果的獨立重算 | 從 2,460 個原始結果檔重算；除了 `tables_zh.md` 之外與每一個結果檔一致。`tables_zh.md` 有 4 格印成對照組的數值，修正後第二輪通過 | [`gfl_results.md`](experiments/05_audit/gfl_results.md) |
| 整理稿的數字 | 205 個：200 個與結果表相符（其中 4 個是設計常數），4 個是定義或示意、不需要來源，1 個沒有來源（「40 公分」的舉例） | 兩份 ledger 是製作者的清單；獨立查核在 [`rq4_report_numbers.md`](experiments/05_audit/rq4_report_numbers.md) 第 7 節（逐列比對巨集，每份隨機抽 25 列對照來源檔） |
| 報告草稿（四題改寫） | 文字第一輪未通過（1 項），修正後通過；數字與編譯兩輪都通過 | [`rq4_report_text.md`](experiments/05_audit/rq4_report_text.md)、[`rq4_report_numbers.md`](experiments/05_audit/rq4_report_numbers.md) |
| 海報 LaTeX 版 | 第一輪未通過（3 項），修正後通過 | [`rq4_poster.md`](experiments/05_audit/rq4_poster.md) |
| 海報 PowerPoint 版（只有結構） | 兩輪都通過：查核當時的 230 個版面元件，位置、文字、字級、顏色都對上。之後第 4 題加了兩列新結果（現在 246 個元件）；換稿後的檢查確認數字與文字和 LaTeX 版的 PDF 相同，元件位置則只由產生器自己的結構檢查把關 | [`rq4_poster_pptx.md`](experiments/05_audit/rq4_poster_pptx.md) |
| 新結果寫進報告、海報、整理稿之後 | 數字與編譯：第一輪 2 項 major；判讀與一致性：第一輪 1 項 major；修正後第二輪通過 | [`gfl_final_numbers.md`](experiments/05_audit/gfl_final_numbers.md)、[`gfl_final_text.md`](experiments/05_audit/gfl_final_text.md)、[`gfl_final_round2.md`](experiments/05_audit/gfl_final_round2.md) |
| 換到交付路徑之後 | 換稿本身正確（PDF 文字與查核過的草稿逐字相同）。第一輪 1 項 major：報告摘要與第 7 節的 A-DD、B-DD 旁邊沒有「對照不穩定」的註記；已補上並重建（`f80b592`）。第二輪（`23ba339`）確認第一輪的問題都已解決，但另外找到 1 項 major：結果摘要 `summary_zh.md` 有三處讀法旁邊沒有「對照不穩定」；已補上（`210862d`）。第三輪（`346c93f`）確認這三處已補好，並把所有報告新結果的文件逐處看過一遍：數字、區間、正負號都與結果表一致，但另外找到同一類的 1 項 major（實驗說明 `14_gf_learning/README.md` 有一句 A-OWN4 的讀法旁邊缺註記）；已補上（`e7b7614`）。**第四輪（`68f4e42`）通過**：0 項 major；檢查者另外用程式掃過所有文件中 123 處寫到讀法的地方，沒有任何一處缺註記 | [`gfl_swap.md`](experiments/05_audit/gfl_swap.md) |
| 本檔與交件壓縮檔 | 本檔經過兩次逐句核對（對照結果表、查核紀錄與交接檔的要求）。第一次找到 4 項 major，第二次確認大多已改掉，另找到 1 項 major（文中引用了當時還不存在的第三輪紀錄，也是第一次那 4 項裡沒改完的部分）與幾項小問題；這些在 19:08 的修訂中改掉，之後的修改由 `gfl_swap.md` 第四輪看過改動的行（通過），沒有再做第三次全文核對。壓縮檔的內容、隱私與獨立編譯三次都通過 | 計畫第 13 節 18:47 起的紀錄；[`gfl_swap.md`](experiments/05_audit/gfl_swap.md) 第四輪 |

其他確認過的事：先前的結果檔沒有任何改動（`git diff 6e9746a -- audit/results` 為空；`complementarity/results/` 只多了新資料夾）；本回合之前就存在的程式沒有改動；新增與修改的檔案掃過，沒有主機名稱、伺服器路徑或電子郵件；repo 裡所有 Markdown 檔的相對連結都能解析（0 個失效）。

## 5. 沒有完成或需要你們確認的事

1. **PowerPoint 版還沒有人開過，`poster_from_pptx.pdf` 沒有產生。** 這台機器沒有 PowerPoint 或 LibreOffice，四台 GPU 伺服器也都沒有可用的（12/22 19:10 前後查過），安裝需要使用者同意，目前沒有裝。檔案是依規格直接寫出來的，結構檢查通過不等於 PowerPoint 一定能開。請在 PowerPoint 開啟 `docs/poster.pptx`，確認：(a) 沒有出現修復提示；(b) 每個文字框的換行沒有跑掉；(c) 作者那一行的中文字型；(d) π₀.₅ 的下標；(e) 頁面是直式，圖表位置與 LaTeX 版一致；(f) 文字框與圖形可以直接點選編輯。然後「檔案 → 匯出 → PDF」存成 `docs/poster_from_pptx.pdf`，頁面應該約 2384 × 3370 pt。交接檔要求的第二套預覽（PowerPoint 版的整頁預覽與局部放大圖）也還沒有做，匯出之後用第 7 節最後三行指令產生，再檢查有沒有重疊、截字或過小的字。匯出的 PDF 與三張預覽圖要先 `git add` 並 commit，再執行 `python3 complementarity/tools/make_bundle.py` 重建交件壓縮檔：壓縮檔只收已經 commit 的檔案，沒有 commit 的匯出檔不會被放進去（程式會印出一行提醒）。步驟也寫在 [`poster/README.md`](poster/README.md)。如果打不開，LaTeX 版的 `poster.pdf` 可以直接交。
2. **PowerPoint 裡的字級都不是整數，最小的顯示為 25.9 pt。** LaTeX 的 1 pt 比 PowerPoint 的 1 pt 小一點（1/72.27 英吋對 1/72 英吋）。為了讓兩版的實體大小一致，PowerPoint 版的每個字級都乘上約 0.9963，例如 96 → 95.64、26 → 25.9。所以 PowerPoint 顯示的最小字級是 25.9 pt，數字上略低於交接檔寫的 26 pt，實體大小與 LaTeX 版的 26 pt 相同。要不要把 PowerPoint 版改成整數字級由你們決定（改了之後換行可能略有不同）。
3. **頁數規定是假設。** 沿用先前的假設：正文不超過 8 頁，參考文獻與附錄另計。現在正文剛好用到第 8 頁，沒有再加內容的空間。請對照課程實際的規定。
4. **海報沒有畫 A-DD 與 B-DD。** 這兩個是「差值的差值」，放不進第 4 題那張差值圖的座標軸。海報畫的是 GF7 − GF4 在跑滿 100 輪（−2.8）與 25% 資料（−2.9）下的值；A-DD、B-DD 在報告與整理稿更新版裡。海報的限制句也沒有放「4 組超參數」，放不下。
5. **舊版三階段的正文還在附錄 C.2。** 改寫時沒有刪掉任何舊內容，舊正文整段移到附錄並標明已被取代，所以附錄裡仍有 Stage 的字樣與舊的 RQ 編號（開頭有一句對照新舊編號）。要不要刪掉由你們決定。
6. **兩個大檔分段提交。** `history.csv.gz`（6.8 MB）與 `oof_scores.csv.gz`（11.1 MB）超過 commit 檢查的單檔 3 MB 上限，切成每份 2.5 MB 的分段。合併與核對：`bash complementarity/tools/gf_learning_bigfiles.sh join`、`verify`（要在 git clone 下來的 repo 裡執行，壓縮檔裡無法執行）。「commit 檢查」是每次 commit 前自動做的隱私與大小檢查。另外四組打亂標籤的逐筆分數檔依原設計留在伺服器，所以「對照不穩定」的計數只能在伺服器上重算。
7. **沒有存訓練途中的斷點。** 交接檔要求每次訓練能從中途接續。我改成以「一次訓練」為續跑單位：一次只要 3–30 秒，從種子重跑逐位元一致，多一條斷點路徑反而要另外驗證。
8. **評估程式有兩項測試缺口沒有補。** 查核者讀過程式，確認現行寫法正確；為了不在評估前再改已查核的程式，沒有補。評估後這支程式只改過一次（`40b0de2`）：寫表函式的查表方式、新增只重寫表格的 `--tables-only` 模式、3 項自我測試；沒有改任何計算（見第 8 節）。
9. **既有附錄的一句舊文字與新正文的數字寫法不同。** 附錄「Evaluation audit: details」寫查表法在 π₀ 上與 ActProbe 相差「0.1 分以內」、在 OpenVLA 上低「5.7 分」，那是用已取整的數字相減。用未取整的值是 0.2 與 5.8，海報用的是後者（π₀ −0.2、OpenVLA +5.8）。新正文的表 1 只列兩邊各自的分數與三個種子合併後的差（+0.3、+7.2），沒有直接寫這兩個差值。依「既有附錄的數字不改」的規則，附錄這一句沒有動；要不要統一由你們決定。
10. **沒有做的延伸**（計畫一開始就排除）：更多訓練種子、更小的學習率、GF6 的資料量曲線、GF6 新的打亂標籤對照、在 π₀.₅ 上重做。
11. **伺服器上的檔案沒有刪。** 新實驗的執行資料夾約 31 GB（每次訓練的結果檔與模型權重），沒有刪除任何檔案。

## 6. 整理稿與英文報告的差異

數值上沒有衝突：整理稿的 205 個數字裡沒有任何一個與結果表不同。差異在說法。下面的「ledger」就是第 2 節的兩份數字清單。

- **19 處說法比結果表能支持的更強**，報告採用結果表能支持的寫法，整理稿更新版也照改，逐條列在兩份 ledger 的第 4 節與更新版文末的差異表。影響較大的幾條：

| 整理稿 | 報告的寫法 | 原因 |
|---|---|---|
| 查表法能取得「接近」學習式偵測器的分數 | 五種設定中有四種相差不超過 3.6 分；ActProbe 只在 GR00T 與 OpenVLA 上確實較高 | 「接近」沒有範圍 |
| 第 50 步的分數「接近隨機」 | 與隨機排序無法區分 | 區間 [47.0, 54.9] 不在 50 ± 3 以內 |
| 移動 0.1 毫米，單次結果「很敏感」 | 補上比較基準：起點不動、只換噪聲種子也有 18.7% 結果不同，兩者之差無法與 0 區分 | 原句沒有基準 |
| 近期移動量的分析是「探索性」 | 事後提出、僅描述 | 它是看過結果後才加的 |
| 換畫面「說明 M7 會受畫面影響」 | 只在中段成立；前期是 −2.1 [−5.3, +1.2]，無法區分 | 原句沒有限定時間 |
| π₀.₅ 的 M7「明顯低於」M4、「初步的跨模型支持」 | 低於零（探索性，9 個任務 127 對）；只表示沒有看到矛盾 | 配對少、區間寬 |
| 影像「能辨認」物體是否抬高 | 影像特徵能辨認，但只看手臂狀態的非線性分類器也接近（95.7 對 96.4） | 少了對照 |

- **1 個沒有來源的數字**：三.3 的「兩次都移動了 40 公分」是舉例，報告改成不帶數字的例子。
- **清單 A 有 11 列只是寫法不同**：小數位數（+8.97 → +9.0）、把差值寫成降幅（下降 10.3 → −10.3）、「約 0」→ −0.0。
- **報告比整理稿多的**：Gated Fusion 的三個數字一定一起出現（+4.8、−3.3、打亂標籤的 +4.5）；本回合的 A、B；各項的地位標示（事先登記、探索性、事後）。
- **整理稿有、報告正文沒有的**：資料來源的連結清單（報告只留程式碼連結）。整理稿結論裡「下一步」的那一句放在報告的限制段最後。

## 7. 重建指令

每一行都從 repo 根目錄執行（有 `cd` 的行用括號包住，執行完會回到根目錄，所以整段可以直接貼上）。本機用的 tectonic 在不進 repo 的 `complementarity/local/tex/bin/`；你們自己的 tectonic 也可以。編譯與 `--tex`、`--pptx` 在交件壓縮檔裡也能執行；四個 `--check`（`make_poster.py --check` 與三支數字程式）要在完整的 repo 裡執行，因為它們會讀先前幾輪的結果表與程式。

```bash
# 報告
(cd docs/report && tectonic -X compile main.tex && cp main.pdf ../report.pdf)     # 中間檔（main.pdf 等）不要 commit

# 海報：內容檔 -> LaTeX 與 PowerPoint；再編譯 LaTeX 版
python3 complementarity/scripts/make_poster.py --tex      # 寫出 docs/poster/poster.tex
python3 complementarity/scripts/make_poster.py --pptx     # 寫出 docs/poster.pptx
python3 complementarity/scripts/make_poster.py --check    # 數字對回結果表與巨集；結構檢查
(cd docs/poster && tectonic -X compile poster.tex && cp poster.pdf ../poster.pdf)   # 中間檔不要 commit
pdftoppm -r 36 -png -singlefile docs/poster.pdf docs/poster_preview
pdftoppm -r 100 -x 0 -y 0    -W 3311 -H 2400 -png -singlefile docs/poster.pdf docs/poster_preview_detail_top
pdftoppm -r 100 -x 0 -y 2281 -W 3311 -H 2400 -png -singlefile docs/poster.pdf docs/poster_preview_detail_bottom

# 數字巨集（每一支都有 --check）
python3 complementarity/scripts/gf_learning_report_numbers.py --check
python3 complementarity/scripts/rqa_report_numbers.py --check
python3 complementarity/scripts/rqb_report_numbers.py --check

# PowerPoint 版匯出 docs/poster_from_pptx.pdf 之後，做它的整頁預覽與局部放大圖
pdftoppm -r 36 -png -singlefile docs/poster_from_pptx.pdf docs/poster_from_pptx_preview
pdftoppm -r 100 -x 0 -y 0    -W 3311 -H 2400 -png -singlefile docs/poster_from_pptx.pdf docs/poster_from_pptx_preview_detail_top
pdftoppm -r 100 -x 0 -y 2281 -W 3311 -H 2400 -png -singlefile docs/poster_from_pptx.pdf docs/poster_from_pptx_preview_detail_bottom
```

要改海報的文字或數字，改 `docs/poster/poster_content.json` 再重跑上面「海報」那一段的七行，兩個版本與預覽會一起更新。直接在 PowerPoint 裡改也可以，但下次重跑產生器會蓋掉。新實驗從測試到評估的實際指令在結果資料夾 README 的第 2 節。

## 8. 執行過程中的決定與偏離

- **K3、K4 也做了**（交接檔列為可選），並在訓練前寫進計畫。
- **正式評估之後改過一次評估程式。** 獨立重算發現 `tables_zh.md` 的 4 格印錯（寫表函式用比較代號當索引，對照列與判讀列共用代號）。我決定只修寫表函式，加一個只讀既有 CSV、不讀任何分數的模式來重寫那一份表，不重跑評估。寫錯的原檔保留在 `superseded_tables/`，紀錄在 `tables_fix.json`。另一個 agent 逐段檢查過這次改動，沒有碰到任何計算。
- **訓練用 5 個 worker**，不是試跑建議的 8 個，因為那張 GPU 上有別人的工作。
- **結果檔記錄了三個 commit**，因為訓練期間其他工作線持續 commit；三者之間訓練用到的檔案沒有差異，程式雜湊相同。
- **PowerPoint 版不用任何外部套件**，只用 Python 標準函式庫直接寫檔。原本打算安裝 python-pptx 與 LibreOffice，被執行環境擋下，所以沒有裝。
- **交接檔本身與風格參考圖沒有進 repo**；作者的整理稿與它引用的圖有進。
- **新稿沒有開分支。** 交接檔寫「新稿在獨立分支或目錄完成」；我用獨立的草稿檔（`main_rq4.tex`、`poster_v5.tex`）在 main 上完成，通過查核後才換到交付路徑，舊版先存進 `docs/archive/`。
- **結果檔記錄的計畫檔雜湊是較早的版本。** `plan.json` 記的是 14:00 前後的計畫檔；之後只在第 13 節追加執行紀錄，第 0–12 節的規則沒有改（`git diff 6e9746a -- docs/plan/PLAN_GF_LEARNING.md` 可以核對）。因此計畫第 12 節第 10 點仍寫著要安裝 LibreOffice 與 python-pptx，實際上沒有安裝。
- **17:11:37 有一次評估沒有啟動成功。** 包裝指令切到錯的工作目錄，評估程式沒有執行、沒有讀任何分數；`eval_log.txt` 只有正式評估的兩行。
- **報告的寫法以結果表為準**，不照整理稿較強的說法（第 6 節）。

## 9. 交件壓縮檔

壓縮檔不進 repo，放在本機的 `complementarity/local/bundle/actprobe_submission.zip`，另外直接傳給使用者。重建：`python3 complementarity/tools/make_bundle.py`（只收 git 追蹤的檔案；有未 commit 的修改時會拒絕執行）。裡面保留 repo 的相對路徑，所以主要文件的連結在壓縮檔裡也能解析（例外是 `docs/experiments/README.md` 指向先前結果資料夾的 3 個連結，列在 `BUNDLE_CONTENTS.txt`）；清單與每個檔案的 sha256 在壓縮檔最上層的 `BUNDLE_CONTENTS.txt`。

內容：報告的原始檔與 PDF、文獻檔、巨集、字型與圖；兩版海報的原始檔、PDF、PPTX、內容檔與產生器；LaTeX 版海報的整頁預覽與兩張局部放大圖；兩份繁中整理稿與圖；新實驗的小型結果（不含兩個大檔的分段）；計畫、本檔、數字清單與查核紀錄；`docs/archive/` 的全部舊版 PDF（交件時請認明最外層的 `docs/report.pdf` 與 `docs/poster.pdf`）；以及主要文件連結到的檔案。

沒有的：`poster_from_pptx.pdf` 與 PowerPoint 版的預覽（第 5 節第 1 點）。壓縮檔裡可以編譯報告與海報、執行 `make_poster.py --tex` 與 `--pptx`；各個 `--check` 與實驗程式需要完整的 repo。

## 10. 留給組員

1. 用 PowerPoint 開啟並匯出海報，做它的預覽圖，commit 後重建交件壓縮檔（第 5 節第 1 點、第 9 節）。
2. 讀整理稿更新版文末的差異表，不同意的列可以還原；還原之後英文報告對應的句子也要一起看。
3. 對照課程的頁數規定（第 5 節第 3 點）。
4. 決定附錄 C.2 的舊正文與附錄 E 那一句要不要處理（第 5 節第 5、9 點）。
