# W8a：RQ2 代表案例（missed grasp、dropped object、stalled motion）

## 這份文件在做什麼

Proposal 承諾要給「代表案例」。這裡把 RQ2 的配對拿出來看：同一個場景（task × 初始狀態）的一次失敗 replicate 與一次成功 replicate，在 STAC-Single 與 SAFE-LSTM 兩個監控器底下，各落在哪一格（都對、只有 STAC-Single 對、只有 SAFE-LSTM 對、都錯），並把兩次 rollout 的 agent-view 影像與兩條分數曲線並排放。

**案例只用來說明，不是證據。** 每格只挑一對，挑法是規則決定的（下一節）；RQ2 的結論仍以 [`results.md`](results.md) 的配對統計為準。

另外回答一個讀者一定會問的問題：c = 13 時的「預測」，到底有多少是在看一個已經發生、看得到的事件？依規則標籤的事件時間（沒有人工驗證），答案是大部分不是。1,190 對裡，有 77.5% 的失敗事件（在有事件步數的配對中）發生在 c = 13 的視窗之後（「事件時間」一節）。

## 產出

| 檔案 | 內容 |
|---|---|
| [`sheet_grasp_fail.png`](../../../complementarity/figures/02_rq2_cases/sheet_grasp_fail.png)、[`sheet_lost_object.png`](../../../complementarity/figures/02_rq2_cases/sheet_lost_object.png)、[`sheet_stall.png`](../../../complementarity/figures/02_rq2_cases/sheet_stall.png) | 每種失敗類型一張 contact sheet，每格一對：失敗與成功 replicate 在 call 0、4、8、12、16、20、24 的 agent-view 影像，下面是兩個監控器在 call 0–24 的分數曲線 |
| [`fig_cases.pdf`](../../../complementarity/figures/02_rq2_cases/fig_cases.pdf)、[`fig_cases.png`](../../../complementarity/figures/02_rq2_cases/fig_cases.png) | 精簡圖，17 × 6 cm，三種失敗類型各一條。報告因頁數、海報因版面都沒有放這張圖，報告改為引用本文件 |
| [`chosen_pairs.csv`](../../../complementarity/results/02_rq2_cases/chosen_pairs.csv) | 挑中的 12 對：分數、百分位、對錯、事件步數與相對於 cutoff 的位置 |
| [`curves_chosen.csv`](../../../complementarity/results/02_rq2_cases/curves_chosen.csv) | 圖中每條曲線的逐次數值（原始分數與百分位） |
| [`event_timing.csv`](../../../complementarity/results/02_rq2_cases/event_timing.csv) | 全部 1,190 對中，失敗事件落在 c = 13、c = 25 視窗之後的比例（依失敗類型） |
| [`run_info.json`](../../../complementarity/results/02_rq2_cases/run_info.json) | 檢查：曲線在 c = 13 與 `cases_c13.csv` 的差、每對的第一張影像是否相同、圖檔大小 |

程式：[`complementarity/scripts/rq2_case_sheets.py`](../../../complementarity/scripts/rq2_case_sheets.py)（只用 CPU，在 server A 上約 15 秒）。輸入是 RQ2 已驗證的 `cases_c13.csv` 與 `cases_c13_candidates.csv`、`$COMP_WORK/frames/` 的影像，以及經由 `comp.fusion` 的逐次分數與校準集（與 `rq2_cases.py` 同一條數值路徑）。新增檔案約 2.8 MB（server 上的 `out/02_rq2_cases`）；每張圖都小於 800 KB（最大是 `fig_cases.png`，640 KB）。

## 曲線怎麼畫

- 橫軸是 Policy Call k = 0..24。第 k 點是 cutoff k + 1 的分數，也就是第 0 到 k 次呼叫的 running max，換成融合時用的百分位：在該 episode 測試折的校準集（驗證部分、在 cutoff k + 1 時仍在執行的 episode）裡的 mid-rank 百分位（`comp.fusion`）。
- STAC-Single 是橘色，SAFE-LSTM 是藍色。SAFE-LSTM 用 seed ensemble（三個 training seed 逐次平均），與 `rq2_cases.py` 用來分格的分數相同。實線是失敗 replicate，虛線是成功 replicate。
- 點線是 c = 13 的邊界（第 12 次呼叫之後）。三角形是失敗事件的位置（環境步數 / 10），只在 call 24 以內時畫出。
- 曲線在 episode 的最後一次呼叫結束。成功 replicate 常在 25 次呼叫內完成，這時之後的影像格顯示「ended」。
- 檢查：第 12 點（= c = 13）的原始分數與百分位，和 `cases_c13.csv` 的最大差是 3.2e-6（CSV 存到 6 位有效數字造成的捨入）。

## 挑選規則（畫圖前就寫進程式，沒有看圖挑）

- 失敗類型：`grasp_fail`（missed grasp）、`lost_object`（dropped object）、`stall`（stalled motion）。
- 每個（失敗類型, 格）取 `cases_c13_candidates.csv` 中 `candidate_rank = 1` 的那一對。候選的定義見 [`results.md`](results.md) 的 D2：只取兩個監控器的判斷都不是同分、selection margin > 0 的配對，依 selection margin 由大到小排，同一場景只取一對。
- 「同分」這一格（305 對）沒有候選：它的 selection margin 沒有定義，所以不畫。
- 沒有跳過任何候選：12 格都有 rank 1，影像檔也都在（`run_info.json` 的 `notes` 是空的）。
- 精簡圖：每種失敗類型取「只有一個監控器對」的兩格中，selection margin 較大的那一格的 rank 1。三種類型用同一條規則。結果是 missed grasp 與 dropped object 取到「只有 STAC-Single 對」，stalled motion 取到「只有 SAFE-LSTM 對」。

## 挑中的 12 對

百分位寫成「失敗 vs 成功」。失敗的那次百分位較高就是「對」。事件步數是失敗 replicate 的標籤欄位 `t_event`（環境步數）。「事件 call」是事件發生時正在執行的那次呼叫（最後一個觀測步數 ≤ `t_event` 的呼叫）。c = 13 的視窗看到的最後一張影像在第 120 步，c = 25 在第 240 步。

| 失敗類型 | 格 | task | init | seed（失敗 / 成功） | 成功的呼叫數 | STAC-Single 百分位 | SAFE-LSTM 百分位 | selection margin | 事件步數（call） | 事件相對於 cutoff | 在精簡圖中 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| missed grasp | 都對 | 0 | 43 | 0 / 3 | 49 | 0.95 vs 0.33 | 0.94 vs 0.41 | 0.527 | 69（6） | 在 c = 13 視窗內 | |
| missed grasp | 只有 STAC-Single 對 | 6 | 34 | 2 / 4 | 21 | 0.46 vs 0.17 | 0.69 vs 0.82 | 0.127 | 188（18） | c = 13 之後、c = 25 之內 | 是 |
| missed grasp | 只有 SAFE-LSTM 對 | 6 | 31 | 3 / 2 | 26 | 0.63 vs 0.72 | 0.62 vs 0.58 | 0.042 | 199（19） | c = 13 之後、c = 25 之內 | |
| missed grasp | 都錯 | 6 | 26 | 3 / 1 | 26 | 0.50 vs 0.81 | 0.59 vs 0.85 | 0.256 | 199（19） | c = 13 之後、c = 25 之內 | |
| dropped object | 都對 | 7 | 16 | 1 / 5 | 24 | 1.00 vs 0.48 | 0.84 vs 0.37 | 0.465 | 137（13） | c = 13 之後、c = 25 之內 | |
| dropped object | 只有 STAC-Single 對 | 8 | 0 | 3 / 2 | 42 | 0.46 vs 0.19 | 0.83 vs 0.88 | 0.042 | 374（37） | c = 25 之後 | 是 |
| dropped object | 只有 SAFE-LSTM 對 | 9 | 4 | 4 / 5 | 27 | 0.69 vs 0.78 | 0.48 vs 0.46 | 0.021 | 157（15） | c = 13 之後、c = 25 之內 | |
| dropped object | 都錯 | 0 | 32 | 3 / 1 | 32 | 0.77 vs 0.87 | 0.67 vs 0.88 | 0.100 | 100（10） | 在 c = 13 視窗內 | |
| stalled motion | 都對 | 9 | 17 | 5 / 0 | 26 | 0.87 vs 0.79 | 0.53 vs 0.32 | 0.081 | 278（27） | c = 25 之後 | |
| stalled motion | 只有 STAC-Single 對 | 9 | 18 | 5 / 0 | 26 | 0.76 vs 0.70 | 0.75 vs 0.77 | 0.019 | 173（17） | c = 13 之後、c = 25 之內 | |
| stalled motion | 只有 SAFE-LSTM 對 | 4 | 38 | 5 / 2 | 26 | 0.59 vs 0.70 | 0.82 vs 0.74 | 0.079 | 316（31） | c = 25 之後 | 是 |
| stalled motion | 都錯 | 9 | 7 | 3 / 2 | 27 | 0.27 vs 0.63 | 0.29 vs 0.31 | 0.021 | 216（21） | c = 13 之後、c = 25 之內 | |

來源：`chosen_pairs.csv`（原始分數也在同一個檔案）。Task 名稱：0 = LIVING_ROOM_SCENE2 put both the alphabet soup and the tomato sauce in the basket；4 = LIVING_ROOM_SCENE5 put the white mug on the left plate and put the yellow and white mug on the right plate；6 = LIVING_ROOM_SCENE6 put the white mug on the plate and put the chocolate pudding to the right of the plate；7 = LIVING_ROOM_SCENE1 put both the alphabet soup and the cream cheese box in the basket；8 = KITCHEN_SCENE8 put both moka pots on the stove；9 = KITCHEN_SCENE6 put the yellow and white mug in the microwave and close it。所有失敗 replicate 都跑滿 50 次呼叫。12 對中，SAFE-LSTM 三個 seed 的多數決都與 ensemble 的判斷相同（`safe_majority_right` 欄）。

12 對中只有 2 對的失敗事件落在 c = 13 的視窗內。挑中的配對有 7 對來自 task 6 與 task 9，因為候選是依 margin 排序挑的，不代表這兩個 task 比較典型。

## 失敗事件與 cutoff 的時間關係（全部 1,190 對）

定義：失敗 replicate 的 `t_event` 大於該 episode 第 c − 1 次呼叫的觀測步數（c = 13 是第 120 步，c = 25 是第 240 步），就算「在 c 的視窗之後」。這時監控器在 cutoff c 看過的影像與 action chunk，都還不包含這個事件。兩個比例都以 c = 13 的 1,190 對為分母（c = 25 的分析只用其中的 815 對，那裡的比例沒有另外算）。有些失敗類型的標籤沒有事件步數（例如 `carry_no_place`），這些配對另列。

| 失敗類型 | 配對數 | 場景數 | 有事件步數 | 沒有事件步數 | 事件在 c = 13 之後 | 事件在 c = 25 之後 | 在 c = 13 之後（有事件步數者中） | 在 c = 25 之後（有事件步數者中） | 事件步數中位數 |
|---|---|---|---|---|---|---|---|---|---|
| missed grasp | 617 | 127 | 554 | 63 | 429（69.5%） | 132（21.4%） | 77.4% | 23.8% | 199 |
| dropped object | 124 | 36 | 124 | 0 | 74（59.7%） | 38（30.6%） | 59.7% | 30.6% | 161.5 |
| stalled motion | 62 | 20 | 62 | 0 | 62（100.0%） | 36（58.1%） | 100.0% | 58.1% | 311 |
| 其他類型 | 387 | 89 | 233 | 154 | 189（48.8%） | 73（18.9%） | 81.1% | 31.3% | 188 |
| 全部 | 1,190 | 188 | 973 | 217 | 754（63.4%） | 279（23.4%） | 77.5% | 28.7% | 198 |

來源：`event_timing.csv`。括號內的百分比以該類型的全部配對為分母。同一個失敗 episode 可能出現在好幾對裡（與同一場景的不同成功 replicate 配對），這裡是以配對計數，與 AUROC 的計數方式相同。

另一種算法：第二部分的慣例是把事件歸到 call ⌊t_event / 10⌋，事件 call ≥ c 才算在視窗之後。這樣算，全部配對中有事件步數者的比例是 74.8%（c = 13）與 26.5%（c = 25），missed grasp 是 75.6% 與 23.5%，其他兩類不變（`event_timing.csv` 的 `*_part2_convention` 欄）。差別只在第 121 到 129 步之間的事件：它們發生在第 12 次呼叫的 chunk 執行期間，任何一張影像都看不到。

這張表的意思：

- 依規則標籤，在有事件步數的配對中，約四分之三的失敗事件發生在 c = 13 的視窗之後。對這些配對，c = 13 的監控器看不到事件本身，只能從事件之前的動作與狀態推測結果。stalled motion 的事件（最後一段停滯的開始）全部在 c = 13 之後，超過一半在 c = 25 之後。
- 到 c = 25，有事件步數的配對中約 71% 的事件已經發生。這與監控器在 c = 25 的 AUROC 高於 c = 13（[`results.md`](results.md)）方向一致，但這裡沒有檢驗兩者的關係。
- 標籤的事件步數是規則從模擬器狀態推出來的（見「限制」），所以這些比例只描述標籤，不保證與人眼看到的時間一致。

## 影像看起來怎樣（我看過全部 12 對之後的描述）

我看了三張 contact sheet，另外為每一對做了較大的暫存影像（call 0、4、8、10、12、14、16、18、20、22、24，沒有放進 repo）。以下的「看得出、看不出」是我的目視判斷，沒有量化。

**共同點。** 12 對的第一張影像（call 0）兩列完全相同（逐位元相同，`run_info.json` 的 `identical_first_agent_image`）：同一個場景只差 policy 的雜訊 seed。之後兩次 rollout 慢慢分開，但在大多數配對裡，到 call 12 為止兩列仍然很像。

**missed grasp。**
- 都對（task 0，init 43）：這是少數在視窗內就看得出差別的配對。成功那次在 call 8 已經把罐頭夾起，call 10–12 往籃子移；失敗那次的夾爪在 call 4 到 24 一直停在罐頭上方，影像上看不到有東西被夾起。標籤的事件在第 69 步（call 6）。STAC-Single 的失敗曲線在 call 7 跳到高百分位，SAFE-LSTM 在 call 7–12 逐漸升高。
- 只有 STAC-Single 對、只有 SAFE-LSTM 對、都錯（三對都是 task 6）：三對的兩列在 call 12 以前都已經把白色馬克杯放到盤子上，影像幾乎一樣；差別出現在之後的第二個物體（chocolate pudding）。標籤的抓取失敗在第 188–199 步，都在視窗之後。在都錯的那一對，失敗那次放杯子反而比成功那次快（call 12 vs 約 call 16）。在這三對裡，誰對誰錯取決於視窗內分數的小差異，影像上看不到失敗的徵兆。

**dropped object。**
- 都對（task 7，init 16）：失敗那次在 call 8 夾起罐頭，罐頭在 call 10–14 於夾爪中傾斜，call 16 已經躺在桌上（標籤事件在第 137 步，剛好在視窗之後）；成功那次在 call 12 前已把罐頭送到籃子。傾斜在視窗內就看得到。
- 只有 STAC-Single 對（task 8，init 0）：兩列到 call 24 幾乎一模一樣，都把第一個摩卡壺放上爐子；標籤的掉落在第 374 步（call 37），遠在兩個視窗之後。影像上沒有可以區分兩者的地方。
- 只有 SAFE-LSTM 對（task 9，init 4）：視窗內兩列都在夾黃白色杯子，看起來很像；之後成功那次在 call 16 把杯子放進微波爐並開始關門，失敗那次的杯子在 call 16 左右回到桌上、停在微波爐前（標籤事件第 157 步，call 15）。
- 都錯（task 0，init 32）：失敗那次在 call 8 夾起罐頭，call 10 罐頭已掉在籃子旁的桌上（標籤事件第 100 步，在視窗內，看得到）。成功那次較晚才夾起罐頭（約 call 14）。即使掉落在視窗內就看得到，兩個監控器都給成功那次較高的分數。

**stalled motion。**
- 都對、只有 STAC-Single 對、都錯（三對都是 task 9，微波爐）：成功那次大約在 call 14–16 把杯子放進微波爐，之後關門。失敗那次在 call 12 前後就開始和成功那次不同：杯子被推到微波爐門口傾斜（只有 STAC-Single 對、都錯），或夾爪一直停在杯子原本的位置附近（都對），之後到 call 24 都沒有把杯子送進去。標籤的「最後一段停滯的開始」在第 173、216、278 步，都在 c = 13 之後；從影像看，動作變慢比標籤的事件時間早。
- 只有 SAFE-LSTM 對（task 4，init 38）：兩列到 call 24 幾乎一樣（兩個杯子、兩個盤子的任務，正在處理第一個杯子）。標籤的停滯在第 316 步（call 31），在兩個視窗之後。

**整體印象。** 12 對中，我判斷在 c = 13 的視窗內兩列就明顯不同的只有 3 對（missed grasp 都對、dropped object 都對、dropped object 都錯），另外 stalled motion 都對在 call 12 開始出現差別。其他配對在視窗內，人眼幾乎分不出哪一次會失敗。這與上一節的時間表一致：c = 13 的排序大多是在失敗事件發生之前做的。這些配對中，監控器答對時分數的差距也常常很小（例如 dropped object「只有 SAFE-LSTM 對」，SAFE-LSTM 0.48 vs 0.46）。精簡圖的三條都屬於這一種：兩列影像在視窗內幾乎相同，事件在視窗之後，只有一個監控器把失敗那次排在前面。

## 限制

- **失敗類型是規則標籤，沒有人工驗證。** `grasp_fail`、`lost_object`、`stall` 以及 `t_event` 都是第二部分的程式從模擬器狀態（物體位置、夾爪、接觸）推出的（labels v3），沒有人逐一看過。例如 stalled motion 的 `t_event` 是「最後一段停滯的開始」，影像上看到的變慢可能更早；missed grasp 的事件是「第一次失敗的抓取」，不一定是對任務最關鍵的那個物體。
- **幾個案例只是說明，不是證據。** 每格只挑一對，挑的是 margin 最大的候選，不是隨機樣本，也不代表各 task 的比例。RQ2 的判讀以 [`results.md`](results.md) 為準。
- **影像只有前 25 次呼叫。** 事件在 call 24 之後的配對（12 對中有 3 對），圖上看不到事件本身。
- **百分位曲線的每一點用的是該 cutoff 的校準集**（仍在執行的驗證 episode），所以不同 call 的百分位不是同一個參考族群；曲線只用來看排序隨時間的變化。成功 replicate 結束後就沒有分數。
- **只看 agent-view。** Wrist 影像沒有放進圖中。
- 只有一個 policy（SmolVLA）、模擬環境，結果是最終成敗，不是失敗時間。

## 與預先約定的關係

代表案例是 proposal 的交付項目，預先約定沒有規定挑選方式；挑選規則（rank 1、精簡圖用「只有一個監控器對」中 margin 較大者）是本工作在畫圖前寫進程式的補充決定。事件時間的比例是**事後加入的描述**（在 RQ2 結果已知後才算），不影響任何判讀。
