# 英文報告對照表：整理稿 → `docs/report/main.tex`（草稿階段的檔名是 `main_rq4.tex`）

- 寫成時間：2026-12-22 14:27（台北時間）。
- 草稿：`docs/report/main_rq4.tex`（commit `053d0d8`；換稿後的檔案是 [`docs/report/main.tex`](../../report/main.tex)，見第 9 節）。`docs/report/main.tex` 沒有改動；換稿由協調者在查核後進行。
- 依據：作者整理稿 [`docs/研究報告整理.md`](../../研究報告整理.md)、[`PLAN_GF_LEARNING.md`](../../plan/PLAN_GF_LEARNING.md) 第 8 節、組內交接檔第 4 節（改稿地圖）、數字清單 [`ledger_A.md`](ledger_A.md) 與 [`ledger_B.md`](ledger_B.md)。
- 新增檔案：時間曲線圖 `docs/report/fig/fig_rq2_time.pdf`，由 [`complementarity/scripts/rq_report_figs.py`](../../../complementarity/scripts/rq_report_figs.py) 在伺服器的 CPU 上，從已提交的 [`data/stac_time_curve.csv`](data/stac_time_curve.csv) 畫出。程式會先核對六個點的值、區間、配對數與場景數都等於報告巨集（`QA-TC-S30/S50/S80/S180`、`P2:G-stac-13`、`P2:G-stac-25`），不相等就停止。

## 1. 結構與頁數

| 英文稿 | 內容 | 對應整理稿 |
|---|---|---|
| 標題 | What Do Robot Failure Detectors Learn? / From Task Difficulty and Scene Differences to Multimodal Information | 標題與副標 |
| 摘要 | 先列四題，再寫四個答案（各一個關鍵數字），最後兩句寫地位 | 摘要 |
| 1 Motivation | 摩卡壺例子、模態、四個問題、先行研究（縮短版，完整版在附錄 D） | 一 |
| 2 Method | 控制模型、偵測器、風險分數；表 1 偵測器（查表基準、無須訓練的規則、學習式模型）；AUROC 與 6 對的算例；同場景配對（圖 1，沿用既有圖）；資料；觀測時間；區間與判讀用語；地位 | 二 |
| 3 RQ1 | 重現、查表法、表 2（五種設定）、九種設定、SAFE 資料 | 三.1 |
| 4 RQ2 | 場景歷史、表 3 上（配對方式）、表 3 下（物體微移）、圖 2（新的英文時間曲線） | 三.2 |
| 5 RQ3 | 路程相近的配對、表 4 | 三.3 |
| 6 RQ4 | 圖 3（沿用 `fig_v4_main.pdf`）、M4 / M7、加入影像、物體抬高、畫面替換、Gated fusion、6.1 小節「Is the image effect limited by training length or data amount?」（設計＋結果區塊）、π₀.₅、其他實驗的指引 | 三.4 |
| 7 Conclusion and limitations | 每題一句答案、評估建議、限制、程式碼、AI 協助說明 | 四 |
| 附錄 A | 七種輸入組合（表 5） | 附錄 A |
| 附錄 B | LEVELS、分數融合、Light-WAM | 附錄 B |
| 附錄 C–N | 既有附錄（順序不變：判讀規則與地位＋未判定表、相關研究與時間表、稽核、重複場景、LEVELS、互補性、影像追蹤、世界動作模型、v3、V4、事後診斷、Gated fusion） | — |

- 編譯（tectonic，輸出在 scratch）：41 頁（第 7 節的修改後為 42 頁，正文仍在第 7 頁結束）；正文在第 7 頁左欄約三分之一處結束，參考文獻從第 7 頁開始；0 個 overfull、0 個未定義的參照或引用；BibTeX 只有既有的 `dinov3` 缺年份警告（`main.tex` 也有）。
- A、B 結果區塊的空間：正文結束處到第 8 頁中間約有 2.5 欄，足夠放兩張單欄小圖與約 12 行文字。

## 2. 整理稿各段落在英文稿的位置、用語改動與理由

| 整理稿段落 | 英文稿位置 | 用語改動與理由 |
|---|---|---|
| 摘要（四題） | Abstract 前半 | 照原意。 |
| 摘要「接近學習式偵測器的分數」 | Abstract (1) | 改為「五種設定中有四種，兩者的 seed 平均相差 3.6 分以內（四捨五入後）」（清單 A §4-3：「接近」沒有範圍；第 7 節）。 |
| 摘要「手臂最近移動了多遠，仍能幫助預測成敗」 | Abstract (3) | 標為事後、描述性，並寫成「偵測器在路程相近的配對上高於隨機，仍可能依靠近期停頓」（清單 A §4-9、清單 B #1）。 |
| 摘要「影像能幫助辨認物體是否抬高」 | Abstract (4) | 加上「以手臂狀態、任務與時間訓練的非線性分類器也幾乎一樣準」（清單 A §4-9；第 7 節）。 |
| 摘要最後一句（兩種控制模型都未觀察到穩定改善） | Abstract (4) | 寫成 M7 − M4 的值與「無法與 0 區分」，第二個模型「沒有看到矛盾」。另加地位句：預先登記的只有前期的融合與持續影像比較及隨機替換；其餘是探索性、動作分析是事後的、GF 與兩個訓練診斷是凍結後追加的。摘要不寫 GF 的數字（若寫就必須三個數字一起出現）。 |
| 一 研究動機 | Sec. 1 | 照原意；加一句「例子只是示意，標籤只有最後成敗」（沿用 `main.tex` 的限定）。 |
| 二 2.1 誰控制、誰預測 | Sec. 2 第一段＋表 1 | 表 1 加上「查表法」與「M4 / M7」兩列，並明列每個方法的類型（查表基準、無須訓練的規則、學習式）。 |
| 二 2.1 SAFE 論文段 | Sec. 1 Precedents 與 Sec. 2 Data | 不放外部連結，改用既有的 `\cite{safe}`。 |
| 二 2.2 AUROC | Sec. 2 “How a detector is scored” | 照原意；算例標明是構造的例子。 |
| 二 2.3 資料 | Sec. 2 Data | 「250 次的固定設施位置有偏移」寫成「固定設施沒有回到同一位置」；另寫每場景 5 或 6 次各 250 個場景。 |
| 二 2.3 觀測時間表 | Sec. 2 Observation times（併入文字，不另立表） | 配對數與場景數由巨集印出。 |
| 二 2.3 信賴區間 | Sec. 2 Intervals and reading words | 加上 SAFE 與 LEVELS 的重抽方式不同（清單 A §4-6），並寫出判讀用語（含「near」只在整個區間落在 ±3 之內）。 |
| 三.1 重現 | Sec. 3 第一段 | 照原意（公開 checkpoint）。 |
| 三.1 五種設定表 | 表 2 | 加一欄 ActProbe − 查表的 ensemble 差與 episode 區間，並標出確立的兩格（GR00T、OpenVLA）。 |
| 三.1「差距不超過 3.6 分」 | Sec. 3 “Pooled pairs mostly compare tasks” | 補「只有 GR00T 與 OpenVLA 上 ActProbe 確立高於查表法」（清單 A §4-4）。 |
| 三.1 九種設定表 | Sec. 3 “Against a rule that watches the actions”（文字） | 「約 0 分」寫成 −0.0，並寫「no consistent advantage, not equal」，加上去掉兩個 OpenVLA 格後的 −3.6（清單 A §4-5）。 |
| 三.1 SAFE 表 | Sec. 3 “SAFE's data” | 用一位小數的 v3 巨集（+9.0、+1.0），不用兩位小數；另加 unseen tasks 一句與它的限定（大多來自一個任務、任務層級區間含 0），以及「不推翻 SAFE」。 |
| 三.1 附註（每次規劃的原始分數 vs. 累計平均） | Sec. 3 “SAFE's data” | 一句帶過。 |
| 三.2 場景歷史（74.0 / 84.6） | Sec. 4 “Scene history” | 加「跨場景的同任務配對」與配對數（清單 A §5）。 |
| 三.2 配對表 | 表 3 上 | 加中段的差值列；差值用表值（−10.3、−8.9），不用 71.0 − 60.7 重算。 |
| 三.2「下降 10.3 分」 | Sec. 4 “Same task, same scene” | 寫成有號差值 −10.3 [−15.6, −5.2]。 |
| 三.2 46%–59% | 同上 | 照原意，並加中段 19%–26%。 |
| 三.2 物體微移表 | 表 3 下 | 加「失敗率變化」欄（有號、含區間）。 |
| 三.2「單次執行的結果仍可能對起點很敏感」 | Sec. 4 “Moving the objects slightly” | 改寫成：只換雜訊種子時結果不同的比例是 18.7%，與 0.1 mm 的差 −2.9 [−6.0, +0.1] 無法與 0 區分；500 個場景的整體失敗率變化 −0.6 [−4.0, +2.8] 也無法與 0 區分；「單次結果對微小位移敏感；四種距離下整體失敗率的變化都無法與 0 區分」（清單 A §4-2，第 7 節修正後的寫法）。 |
| 三.2 時間曲線（圖 1） | 圖 2（新繪英文版） | 用誤差棒畫 [init] 區間，不畫陰影（陰影在點與點之間只是視覺內插）；「第 50 步接近隨機」改為「無法與隨機區分」（清單 A §4-1）；保留「配對變少可能影響上升」。 |
| 三.3 全段 | Sec. 5 | 「探索性分析」改為「事後提出、僅描述」（清單 B #1）；表 4 不加粗任何列，並註明列與列之間的差沒有算區間（清單 B #2）；「也能得到 64.7 分」改為中性的陳述；加上「動得少常常就是失敗本身」與「NEAR 改變任務比例」兩個限定。 |
| 三.3「例如兩次都移動了 40 公分」 | Sec. 5 | 數字找不到出處（清單 B 的 B16），改成不帶數字的假想例。 |
| 三.4 M4 / M7 定義 | Sec. 6 “M4 and M7” | 「目前步數」改為「the call index」（清單 B §3）；另說明 M6 是對照、SmolVLA 本身會看影像。 |
| 三.4 M4 / M7 表 | 圖 3（沿用既有 `fig_v4_main.pdf`）＋文字 | 前期、中段的值在圖中；408 對那一列寫在文字裡並標為事後、描述性；刪去「可能更需要影像協助」（清單 B #3）。另加預先登記的 ΔVision（M7 − M6，前期）與它的讀法「the gain is limited (below δ)」、較嚴格讀法下不判定、打亂標籤時 −1.8。 |
| 三.4 物體抬高 | Sec. 6 “Can image features tell that an object is lifted?” | 補上 pooled 99.5 與預先登記的門檻 80、影像減手臂狀態 +0.7；保留「兩種分類器類型不同」。 |
| 三.4 畫面替換 | Sec. 6 “Does M7 depend on its frames?” | 「這個落差說明 M7 會受畫面影響」限定在中段，前期 −2.1 無法與 0 區分（清單 B #4）；加「對畫面敏感不等於預測變好」；分析 B 一句帶過（機制不判定）。 |
| （交接檔）GF | Sec. 6 “Gated fusion” | 三個數字一起寫：+4.8、−3.3、打亂標籤的 +4.5；地位「exploratory supplement added after the freeze」；「依事先寫定的規則對照通過，但只有一組置換，分量有限」（清單 B #10）。不寫門控勝過其他架構。 |
| （計畫）A、B 訓練診斷 | Sec. 6.1 | 寫問題與設計（三種選模規則、四個資料比例、兩端的置換對照、探索性、同一批測試場景）；起因用 180 次全部提早停止與 45 個入選模型的最佳 epoch 中位數 8 / 2 / 3（清單 B：中位數指入選模型）。結果留在 `%%% GL-RESULTS-BEGIN` / `%%% GL-RESULTS-END` 之間，區塊內只有註解與一句可見的句子；全文沒有任何預期值或方向。 |
| 三.4 π₀.₅ | Sec. 6 “A second policy” | 「明顯低於」改為「below zero（探索性；127 對、9 個任務）」（清單 B #5）；「初步的跨模型支持」改為「只表示沒有看到矛盾」（清單 B #6）；第 130 步兩個監控器「無法與隨機區分」（清單 B #7 建議寫 near chance，但區間不在 50 ± 3 之內，依判讀規則不能寫 near）。 |
| 四 結論 | Sec. 7 Answers | 改為每題一句答案；「影像能辨認物體是否抬高，替換畫面也會影響 M7」改為「影像特徵帶有物體狀態，手臂狀態也大多帶有；M7 只在中段受畫面影響」（清單 B #8）。 |
| 四 三個問題的建議 | Sec. 7 Recommendations | 沿用 `main.tex` 的三條，加一條「與簡單的動作規則在同一觀測時間比較」。 |
| 四 限制 | Sec. 7 Limitations | 沿用 `main.tex` 的限制（含 GPU 故障的說明），加上 GF 與訓練診斷是凍結後追加。 |
| 四 摩卡壺的下一步 | Sec. 7 Limitations 最後一句 | 第 7 節加入一句（不帶數字）：每次抬起時標記物體是否離開桌面，比較偵測器多早發現抓取落空。 |
| 附錄 A | 附錄 A（表 5） | 加區間與「名次不代表差異已確立」；只有前期 M7 − M6 是預先登記的比較。 |
| 附錄 B LEVELS | 附錄 B | 加「任務層級區間；正式評估前在開發資料上篩選過多種變體」（清單 A §4-8）；「39」這個數字沒有巨集，正文改寫成不帶數字，原數字仍在附錄 G。 |
| 附錄 B 合併兩個偵測器 | 附錄 B | 寫明是預先登記的主要比較，讀法「the gain is limited (below δ)」，中段證據不足。 |
| 附錄 B Light-WAM | 附錄 B | 「世界動作模型」改為「以影片與動作聯合訓練，但執行時不產生影片」（清單 A §4-7）；加 50 次失敗 / 500 次。 |
| 研究方法補充與資料來源 | Sec. 2（五折、場景分組、區間） | 連結清單不放進英文稿（英文稿有 Code 連結）；資料來源由巨集檔的註解記錄。 |
| 「本專題由作者規劃與指導…」 | Statement on AI assistance | 保留既有說明，加一句「四題版的每個數字都已對回結果表，正文由產生的巨集檔印出」。 |

## 3. 被表值取代或沒有放進報告的整理稿數字

- 取代（同值、寫法不同）：SAFE 的 +8.97 / +1.05（兩位小數）→ +9.0 [+4.9, +13.5] / +1.0 [−9.0, +10.9]；「約 0 分」→ −0.0；「下降 10.3（5.2 至 15.6）」→ −10.3 [−15.6, −5.2]；「失敗率只差 0.6」→ −0.6 [−4.0, +2.8]；「ActProbe 降低 14.9（11.5 至 18.4）」→ NEAR − ALL −14.9 [−18.4, −11.5]；「下降 11.8（7.3 至 16.3）」→ −11.8 [−16.3, −7.3]。
- 沒有放進報告：「40 公分」（找不到出處，改寫成不帶數字的假想例）。
- 沒有逐字放進正文、但值仍在報告中：「39 種變體」（附錄 G 的既有文字）。
- 為了算例與示意而直接寫的數字（不是結果）：AUROC 算例（2、3、6、4、1、75）、50 / 100 的定義、查表示例的 60% 與 0.6，以及設計常數（130 / 250 步、最近五個間隔、100 輪、patience 10、25 / 50 / 75 / 100%、δ 的寫法沿用巨集 `QA-DELTA`）。

## 4. 從舊正文移到附錄的內容（沒有刪除）

舊版三階段正文全部保留在附錄，只改標題與指向已不存在章節的參照：

| 舊正文 | 新位置 |
|---|---|
| 摘要、Introduction 四段、Three stages、Precedents、Contributions、Study design（Data、Monitors、Pairings、Scoring、Statistics）、Stage 1 全文、Stage 2 前半（三段＋最後一段）、Limitations、Conclusion、Recommendations | 附錄 C.2「The three-stage version of the main text」（`app:threestage`） |
| Status 段落與表（`tab:status`） | 附錄 C 開頭；Where 欄改指新章節，另加一列「凍結後追加的補充實驗（GF；A、B）」 |
| Stage 2 的隨機替換與分析 B 兩段、表 `tab:b` | 附錄 K 新小節（`app:sec4b`） |
| Stage 3 全文、表 `tab:added`、式 `eq:hybrid` | 附錄 L 新小節 L.1（`sec:stage3`） |
| 圖 `fig:pairing`、圖 `fig:main` | 仍在正文（Sec. 2、Sec. 6） |

- 標籤：`sec:stage1` 現在在 RQ1 一節，`sec:stage2` 在 RQ4 一節，`sec:stage3` 在附錄 L.1；`sec:intro`、`sec:design`、`sec:conclusion` 仍在對應的新章節。所有被參照的標籤都還在。
- 巨集保留檢查（腳本比對 `main.tex` 與 `main_rq4.tex` 的每個 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt` 呼叫）：`main.tex` 有 1,177 種、1,557 次呼叫；`main_rq4.tex` 有 1,335 種、1,782 次；沒有任何一種呼叫消失或次數變少，所有 id 都有定義。正文用到 154 個 id。
- V4 的 E1、E2 與所有「not judged」的量：數字與限定語不變，留在附錄 C.1（未判定表）、L、M；正文只在 Sec. 6 最後一段用中性的一句指向它們（E1 因置換對照失敗不判定、E2 比較的是整個方法）。

## 5. 既有附錄內的修改（全部）

1. 附錄總覽段落：改寫成新結構，並說明附錄中的 RQ1–RQ3 沿用早期編號。
2. 附錄 C 開頭：插入從正文移來的 Status 段落與 `tab:status`（段內「Stage~3」改為指向附錄 L.1；表的 Where 欄六處改指新章節；新增一列；標題說明 Where 欄的數字是正文章節、字母是附錄）。
3. 附錄 C「Research questions」段：標題改為 “Research questions of the earlier phases”，並改寫最後一句（舊句指向三個 Stage；新句說明早期 RQ1–RQ3 在新正文的位置）。
4. 表 `tab:rqs` 的說明：加 “of the earlier phases (numbering used in the appendices)”。
5. 附錄 C 結尾：新增 C.2（舊正文，見第 4 節）。移入的文字只改了：Three stages 段的第一、二句（時態與指向）、Contributions 段標題與最後一句（`Sec.~\ref{sec:design}` → `Table~\ref{tab:status}`）、各段標題、Stage 2 開頭的「monitors as in Sec.~\ref{sec:design}」→「as in the study design above」、Stage 2 結尾的「Stage~3 looks for」→「Stage~3 (App. L.1) looked for」。
6. 表 `tab:notjudged` 三列（G(Hybrid)、I、Δ₇）的 Details 欄：`Sec.~\ref{sec:stage3}` → `App.~\ref{sec:stage3}`。
7. 附錄 D「Contributions (previous main text)」最後一句：`Sec.~\ref{sec:design}` → `Table~\ref{tab:status}`。
8. 表 `tab:timeline`：新增一列「22 Dec, 13:46：本回合計畫在任何程式與數字之前提交」（commit `6e9746a` 的台北時間）。
9. 附錄 E 開頭：「summarised in Sec.~\ref{sec:stage1}」→「summarised in Sec.~\ref{sec:rq1main}」。
10. 附錄 K：在「B: outcome-controlled swap」之前新增小節 `app:sec4b`（舊 Stage 2 的替換與 B 兩段與表 `tab:b`；表的浮動位置改為 `h`，說明中「see the formal reading in Sec.~\ref{sec:stage2}」改為指向本小節與 `sec:rq3`）。
11. 附錄 L：在 E1 小節之前新增 L.1 `sec:stage3`（舊 Stage 3；「do not change the readings of Stages~1 and~2」→「of Secs. 3–6」；兩處「the Stage~2 answer」→「the answer of Sec. 6」；表 `tab:added` 的浮動位置改為 `h`）。
12. 附錄 L「E2: limits」：`(Sec.~\ref{sec:stage3})` → `(App.~\ref{sec:stage3})`。
13. 附錄 M「E1: score aggregation」定義段：「the stored monitors of Stages~2 and~3」→「of Sec. 6 and App. L.1」。
14. 附錄 N 評估段：「within-scene pairs of Stage~3」→「within-scene Mid pairs of Sec. 6」。
15. 表 `tab:gflevels` 說明：「(stored scores, Stage~2)」→「(stored scores, Sec. 6)」。
16. 附錄 N「What can and cannot be said」：「why Stage~2 found no established gain」→「why Sec. 6 found no established gain」。

除此之外，既有附錄的文字、數字、表、圖、地位標記與限定語都沒有改動。逐條的舊文與新文由組裝程式記錄（scratch，不進 repo）。

## 6. 給協調者的待辦

- `%%% GL-RESULTS-BEGIN` 與 `%%% GL-RESULTS-END` 之間的區塊要在 A、B 正式評估後換成結果（兩張小圖、各一個核心數字與區間與讀法、限制）；同時 Sec. 7 Answers 的 RQ4 句子與摘要可能要補一句，現在都沒有提 A、B 的結果。
- 附錄還沒有 A、B 的完整訓練矩陣、置換、各 seed 與查核（計畫第 8 節），需由另一個工作流程補。
- 第一頁作者列沿用 `main.tex`（三個中文名字，沒有單位或標誌）。

## 7. 獨立查核後的修改（2026-12-22 14:45，台北時間）

依據：[`rq4_report_numbers.md`](../05_audit/rq4_report_numbers.md)（通過，7 minor、7 nit）與 [`rq4_report_text.md`](../05_audit/rq4_report_text.md)（未通過，1 major、11 minor、9 nit）。只改 `main_rq4.tex`、`rqa_report_numbers.py`（本回合新增的程式）與它產生的 `qa_numbers.tex`（報告與海報兩份）、`ledger_A.md`、`ledger_A.csv` 與本檔。`%%% GL-RESULTS` 區塊沒有改動。

正文：
1. Sec. 4「Moving the objects slightly」與 Sec. 7 RQ2：刪去「about as often」與「the failure rate of a scene is not」；改寫成 18.7% 與差值 −2.9 [−6.0, +0.1] 無法與 0 區分、500 個場景的整體失敗率變化無法與 0 區分、四種距離下都如此（text major）。`ledger_A.md` §4-2 的建議句一併改正。
2. `QA-N-BOOT` 的出處改為 `final_1223_v3/main_table.csv` 的 interval 欄（以場景為單位、任務內重抽的各列，全部是 2,000），並註明 `rep/`、`perturb/`、`rep_decomp/` 的 summary.md 也寫 2,000；值不變。`ledger_A.csv` 對應列一併更新。
3. 表 3 說明：0 mm 列是重跑與原始紀錄的比較；失敗率是 500 個場景的合計（每個場景每個距離一次）；上下兩部分都加地位（早期稽核的重複場景研究，探索性、未事先指定；同場景列是 phase 1 的預先登記次要值）。圖 2 說明同樣加地位；Sec. 4 開頭加一句地位。
4. Sec. 4「Scene history」：「same-task pairs across scenes」→「all same-task pairs」。
5. Sec. 6：ΔVision 的打亂標籤值後補回「as large as ΔVision, so its point estimate may be a label-free offset」。
6. Sec. 5：SAFE-LSTM 在 NEAR 上的值與 NEAR − ALL（`PG-b-c25-SAFE-NEARmALL`）。
7. 新實驗改稱 training-length / data-amount experiment（正文 Sec. 6.1 與 `tab:status`），不再用 A、B 當實驗名稱；選模規則 A10、A100、A-rank 照計畫的名稱保留（結果區塊與另一個工作流程使用這些名稱）。Sec. 6.1 第一句寫明是上面的 gated-fusion 實驗，並去掉重複的「180 of 180」。
8. 表 2 說明：最後一欄是 seed ensemble（三個 seed 每一步分數的平均）的差，可能不同於兩個 seed 平均欄的相減。摘要 (1)、Sec. 3、Sec. 7 RQ1：改寫成「seed 平均相差 3.6 分以內（四捨五入後）」（第四大的差未四捨五入是 3.62）。
9. 摘要 (3)：「last five policy calls」→「last five call intervals」。摘要 (4)：寫明是線性 probe 與以手臂狀態、任務與時間訓練的非線性分類器；補上兩個預先登記比較的讀法（limited (below δ)，ΔVision 只限預先登記的監控器，較嚴格讀法下不判定）。
10. Sec. 2 Status：加一段定義 phase 1、phase 2、v3 specification（S、A、B）、V4 plan 與 freeze（2026-12-21 18:00）；預先登記的項目改寫成：主要是 Early 的融合與持續影像比較，次要是 Mid 時點、隨機替換、打亂標籤對照與物體抬高 probe 的門檻（`PREREGISTRATION.md` 的次要時點與 Positive Control 列）。
11. 觀測時間統一：Sec. 2 定義 Early（the first quarter）與 Mid（mid-episode），Secs. 4、7 改用 Early / Mid；摘要保留「first quarter of an episode (Early)」與「mid-episode (Mid)」。
12. 第一次出現時說明 AUROC（area under the receiver operating characteristic curve）、LSTM（表 1）、DINOv3（自監督影像編碼器）；Sec. 4 寫出五個偵測器的名稱；π₀.₅ 段補「多數自然輸入差值與 SmolVLA 同方向、區間重疊」（不寫個數，個數只在附錄 L.2 的既有文字）。
13. Sec. 4 正文與圖 2 的 130 步配對數改用 `\Vnp{P2:G-stac-13}`（值相同，1,190）；圖 2 寫成「130 步以前的每個時點都是 1,190 對」（`stac_time_curve.csv` 前四列）。
14. 限制段補「SAFE 未見任務的同任務結果大多來自一個任務」，並加未來工作一句。AI 協助說明改為「進入本報告的整理稿數字都已對回結果表；沒有出處的數字沒有放入」。

附錄：
15. 附錄 A：ΔVision 的讀法後補「較嚴格讀法下不判定」。
16. `tab:status` 的 Where 欄統一為不加「App.」的字母；`tab:rqs` 三處、附錄 E（Found in v3，指向 `sec:rq1`）與附錄 I（Motion score under score replacement，指向 `sec:rq2`）的 `Sec.~\ref` 指向附錄小節者改為 `App.~\ref`。
17. 附錄 C.2 標題加「superseded」，開頭加一句：此文為舊版、用早期編號；早期 RQ3（影像）即現在的 RQ4，動作分析現在在 RQ3；Stage 1–3 不是本報告的章節。其餘舊文不刪（是否刪減由協調者決定）。

沒有改的查核意見與理由見協調者回報；簡記：`QA-RQ1-NINE-SAME-MEANDIFF` 印成 $-0.0$ 是巨集規則（保留原值的正負號），與 `main.tex` 相同；結果區塊的占位句依任務保留；`main.bib` 的 dinov3 缺年份是 `main.tex` 共用的既有檔，不在本工作範圍；Code 連結與 GPU 型號沿用 `main.tex`，是公開 repo 位址與型號，不是主機名稱或硬體識別碼。

## 8. 訓練輪次與資料量實驗的結果段、附錄與數字巨集（2026-12-22 17:39，台北時間）

依據：`docs/plan/PLAN_GF_LEARNING.md` 第 5、8 節；`complementarity/results/gf_learning_v1/` 的單次正式評估結果（`822ae03`）。本步驟只改 `main_rq4.tex`，`main.tex` 沒有動（換稿由協調者做）。地位：追加的探索性訓練診斷，不進入任何先前的結論。

新檔：
1. `complementarity/scripts/gf_learning_report_numbers.py`（只用標準函式庫）產生 `docs/report/gfl_numbers.tex` 與位元相同的 `docs/poster/gfl_numbers.tex`：1,128 個 `GL-` id、2,467 個巨集（各組各規則的水準與三個 seed、置換 0–4 組的水準與超過 50 的記號、8 項判讀比較的真實標籤與置換 0–4 組的值與違反記號、45 項描述列、批次與總數、訓練曲線的選中輪次中位數與範圍、過度擬合跡象的比例、A10 = A100 的次數、與 `gf25_v1` 的回歸）。`--check` 用第二條路徑重算每個巨集，依計畫第 5 節由未四捨五入的值重算 8 項的對照、讀法與違反組數（全部與 `contrasts.csv` 相同），並檢查 `GL-` 沒有與其他 `docs/report/*_numbers.tex` 重複。
2. `complementarity/scripts/gf_learning_report_figs.py`：正文兩張單欄小圖（`docs/report/fig/fig_gfl_A_main.pdf`、`fig_gfl_B_main.pdf`），在 server D 以 CPU 執行，只讀 `history.csv.gz`、`selected.csv`、`fits.csv`、`metrics.csv`、`contrasts.csv`（讀前比對 `manifest.json` 的 sha256），畫完後與表格逐值比對（1,952 個值，差異 0）。圖 A：三組各取 A100 選中的 15 個訓練，整段 100 輪的中位數與四分位帶（train BCE、validation BCE、validation 同場景 AUROC）；圖 B：GF4、GF7 的水準與差值，子集 1 實心、子集 2、3 淡色空心。字級 6.5–7 pt（實際列印大小）。
3. `docs/report/fig/fig_gfl_A_full.pdf`、`fig_gfl_B_full.pdf`：結果資料夾 `fig_A.pdf`、`fig_B.pdf` 的原樣複本（sha256 相同），放在附錄、全寬。

`main_rq4.tex` 的修改：
1. 在 `\input{qb_numbers}` 之後加 `\input{gfl_numbers}`。
2. Sec. 6.1 設計段：選模規則由三種改為四種（加上 U700），寫出 A-DD、B-DD、置換第 0 組決定對照、只有 8 項比較有讀法；其餘設計事實不變。
3. `%%% GL-RESULTS-BEGIN/END` 之間：換成圖 4（訓練輪次）、圖 5（資料量）與結果段（8 項的對照都成立、讀法都是 cannot be distinguished from zero；A-DD 與 A-D10、A-D100、A-OWN7、A-OWN4 並列，說明 A-DD 的點估計只來自 GF4 自己的變化、不是影像模型進步；B-DD 與 B-D25、B-D100、兩組在 25% 與 100% 的水準及各自的變化並列；7 項的「control unstable」註記；過度擬合跡象的比例；限制；指向附錄 O）。占位句已刪。
4. 摘要最後一句、Sec. 7 的 RQ4 答案（新增一句）與 Limitations（一個子句）：各用一個子句寫兩個實驗的結果（A-DD、B-DD 無法與 0 區分，限於測過的設定；`f80b592` 在摘要與 Sec. 7 這兩處補上 control unstable across permutation sets 的註記）。AI 協助說明原本沒有提到這兩個實驗，沒有改。
5. `tab:status`：原本合在一列的 gated fusion 與兩個訓練實驗拆成兩列；新列寫明地位與結果。`tab:notjudged` 沒有新增列（8 項都已判讀）。
6. `tab:timeline`：新增 22 Dec 14:58 / 17:01（2,460 次訓練開始 / 結束）與 17:12（評估執行一次）兩列；13:46 計畫列原本就有。
7. 附錄總覽段：加一個子句指向附錄 O。
8. 新附錄 O「Training length and data amount: exploratory training diagnostics」（`app:gfl`）：地位、設計、完整訓練矩陣（表 48）、8 項判讀比較與置換第 0 組對照（表 49）、描述性比較（表 50，四種規則下的資料量曲線、GF6、A-rank − A100、各組自己的變化、與 `gf25_v1` 及第一階段的比較）、各 seed（表 51）、三組子集（表 52）、五組置換全表（表 53）、訓練曲線的數字（表 54）與完整圖 A、B（圖 19、20）、查核（單元測試、兩邊獨立查核第一輪的發現、評估端兩個已知的測試缺口、與 `gf25_v1` 的逐位元回歸、單次評估、獨立重算只寫指向 `gfl_results.md`，結果由協調者補）、限制與沒有做的項目。

編譯（tectonic，scratch）：49 頁，0 overfull，0 個未定義的參照、引用或巨集，pdftotext 沒有「??」；正文到第 8 頁，References 從第 8 頁開始。改稿前的每一種巨集呼叫都還在、次數沒有減少（改前 1,787 次、1,336 種；改後 2,514 次、1,936 種）；沒有刪除任何 label。所有既有的 `--check`（v3、v3 progress、v4、v4d、gf、rqa、rqb、make_poster）與新的 `gf_learning_report_numbers.py --check` 都通過。

## 9. 換稿到交付路徑（2026-12-22 18:31，台北時間）

- 草稿 `docs/report/main_rq4.tex` 在本節所屬的 commit 成為 [`docs/report/main.tex`](../../report/main.tex)：內容逐字相同，只有第 1 行註解裡的檔名（`tectonic main_rq4.tex` → `tectonic main.tex`）。`main_rq4.tex` 已刪除，留在 git 歷史裡。換稿前的 `main.tex`（三段講法）在 commit `6242152`，PDF 封存為 [`docs/archive/report_gf_6242152.pdf`](../../archive/report_gf_6242152.pdf)。
- 重建 [`docs/report.pdf`](../../report.pdf)（tectonic，在 `docs/report` 編譯）：49 頁，0 overfull，0 個未定義的參照、引用或巨集，沒有「??」；正文到第 8 頁，References 從第 8 頁開始；pdftotext 的全文與換稿前由 `main_rq4.tex` 編出的 PDF 逐字相同。
- 換稿前通過的查核：本文件第 1–8 節列的各輪，以及 `gfl_final_numbers.md`、`gfl_final_text.md`、`gfl_final_round2.md`（第二輪通過）；結果的獨立重算 `gfl_results.md` 第一輪未通過（`tables_zh.md` 的 4 格），表格重寫後第二輪通過。
