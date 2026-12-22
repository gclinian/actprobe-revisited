# 獨立查核：四題版英文報告草稿的文字（`docs/report/main_rq4.tex`）

- 查核者：examrtext（獨立查核，沒有參與撰寫）
- 時間：2026-12-22 14:36（台北時間）
- 查核對象：commit `053d0d8` 的 `docs/report/main_rq4.tex`，以及 `3bf5177` 的對照表 `docs/experiments/15_four_questions/report_map.md`
- 範圍：文字（對整理稿的忠實度、判讀規則、結構、清楚程度、版面）。數字是否等於結果表由另一份查核負責；這裡只在文字與數字的對應關係上檢查。
- **結論：不通過（1 個 major）**

## 1. 查核方法

1. 讀 `PLAN_GF_LEARNING.md` 第 0、8–12 節、整理稿 `docs/研究報告整理.md` 全文、組內交接檔第 4–6 節（repo 外）、`report_map.md`、`ledger_A.md`、`ledger_B.md`。
2. 用 tectonic 在 scratch 編譯 `main_rq4.tex`（輸出不進 `docs/`）：成功，41 頁；log 中 0 個 overfull、0 個未定義的參照或引用，`pdftotext` 全文沒有 `??` 也沒有 `[missing figure`；BibTeX 只有既有的 `dinov3` 缺年份警告。正文第 1–7 頁與附錄第 8–9 頁轉成 PNG 逐頁看過：沒有重疊、截字或缺字（作者三個中文名字正常），正文在第 7 頁左欄上方結束，參考文獻從第 7 頁開始，符合 8 頁上限。
3. 整理稿逐段對照英文稿（第 2 節）。
4. 摘要、正文與附錄 A、B 逐句依規則 3 檢查（第 3 節）。
5. `grep` 檢查 stage / phase、禁用字、私密識別、觀測時間與偵測器的命名；把附錄中所有指向正文的 `\ref`（`sec:rq1main`–`sec:rq4main`、`sec:gfl`、`sec:stage1/2/3`、`fig:*`）逐一追到兩端閱讀。
6. 用自己的腳本把 `main.tex` 與 `main_rq4.tex` 的 `\appendix` 之後部分做 diff：改動與 `report_map.md` 第 5 節列出的 16 項一致，沒有看到其他對既有附錄數字、表格或限定語的改動。
7. 核對時間表最後一列（22 Dec, 13:46）與計畫 commit `6e9746a` 的時間（2026-12-22 13:46:28 +0800）相符。

## 2. 與整理稿的對照（a）

四個問題的順序與內容都在對應的章節，次序與整理稿相同：

| 整理稿 | 英文稿 | 判斷 |
|---|---|---|
| 摘要（四題、答案） | Abstract | 四題齊全；答案依清單改寫（見 report_map 第 2 節），可接受 |
| 一 研究動機（摩卡壺 50／9／12／29、模態） | Sec. 1 | 齊全 |
| 二 2.1 控制模型、偵測器、三種偵測器表、SAFE 論文 | Sec. 2 表 1、Sec. 1 Precedents | 齊全；表 1 加了查表法與 M4／M7，屬交接檔要求 |
| 二 2.2 AUROC 與 6 對的算例、75 不是成功率 | Sec. 2 “How a detector is scored” | 齊全 |
| 二 2.3 資料（3,000 → 2,750、902 失敗）、觀測時間表、區間 | Sec. 2 Data／Observation times／Intervals | 齊全；觀測時間表併入文字 |
| 三.1 重現 0.9、查表法、五種設定表、3.6、九種設定表、SAFE 表與附註 | Sec. 3、表 2 | 齊全，順序相同；另加 unseen tasks 一句（既有報告內容，有限定） |
| 三.2 場景歷史 74.0／84.6、配對表、10.3、46–59%、20.9 → 10.7、微移表、79／38／41、0.6、時間曲線 | Sec. 4、表 3、圖 2 | 齊全，順序相同；另加換噪聲種子的比較基準（清單 A §4-2）。**用語問題見 major 1** |
| 三.3 總路程、408 對 110 場景、表、14.9、停頓的例子 | Sec. 5、表 4 | 齊全；「40 公分」找不到出處，改成不帶數字的假想例（清單 B B16），正確 |
| 三.4 M4／M7、三列表、物體抬高、畫面替換、π₀.₅ | Sec. 6 | 齊全，順序為 M4/M7 → 抬高 → 替換 → GF → 6.1（A、B）→ π₀.₅，符合交接檔 |
| 四 結論與限制 | Sec. 7 | 三個問題的建議改成 Recommendations；M4 可能間接取得視覺資訊、M7 參數較多已移到 Sec. 6；**摩卡壺的下一步（標記每次抬起時壺是否離開桌面）沒有放入**，report_map 已記錄為刻意省略（minor 7） |
| 附錄 A 七種組合 | App. A、表 5 | 齊全 |
| 附錄 B LEVELS、合併、Light-WAM | App. B | 齊全，限定語依清單 A §4-7、§4-8 補上 |
| 研究方法補充、資料來源連結 | Sec. 2（五折、場景分組、2,000 次重抽）、Code 連結 | 連結清單沒有放入（英文稿以 repo 連結代替），可接受 |
| 「本專題由作者規劃與指導…」 | Statement on AI assistance | 保留並擴充；最後一句的措辭見 minor 6 |

新增內容（ΔVision 與其兩種讀法、GF 三個數字、6.1 的設計、E1／E2 的指引、π₀.₅ 在 130 步兩個監控器都無法與隨機區分）都符合計畫第 8 節、交接檔第 4 節與兩份清單。

## 3. 判讀規則與地位（b）

逐句檢查摘要、正文、附錄 A、B。GF 的 +4.8 在正文出現的唯一一段（Sec. 6 “Gated fusion”，第 291–292 行）同時有 −3.3 與置換的 +4.5，標題有 “exploratory supplement added after the freeze”；摘要只提到 GF 的存在、沒有數字。沒有「images do not help」的一般說法；Sec. 7 RQ4 的答案限定在「LSTM monitors trained on frozen pooled image features (SmolVLA, simulation)」。E1 的三個量只以「not judged because its label-permutation control failed」帶過，沒有效果動詞。分析 B 的機制寫成 not judged。實驗 A、B 在 `%%% GL-RESULTS-BEGIN/END` 區塊之外只有設計、動機與限制，沒有任何結果、預期值或方向。限制（探索性、事後、同一批 rollout、一個控制模型、模擬）在各題結果旁都有寫出（例外見 minor 4）。

### Major 1：Sec. 4 物體微移與 Sec. 7 RQ2 的用語（第 229、326 行）

原句：

> “A displacement of 0.1 mm changes the outcome in 15.8% of the scenes (…), **about as often as** a new noise seed without any displacement (18.7%; difference −2.9 [−6.0, +0.1], which cannot be distinguished from zero), while the failure rate changes by −0.6 [−4.0, +2.8] points, which cannot be distinguished from zero. A single outcome is sensitive; **the failure rate of a scene is not**.”

> Sec. 7：“a single outcome is sensitive to tiny displacements, **the failure rate of a scene is not**.”

問題：

1. 「about as often as」是把一個區間含 0 的差寫成近似相等，違反規則 3（只能寫 cannot be distinguished from zero）。
2. 「the failure rate of a scene is not [sensitive]」是「沒有效果」的寫法，而它唯一的依據是區間含 0 的 −0.6；10 mm 的變化 +3.2 [−1.4, +8.0] 也沒有排除數個百分點的改變。
3. 母體錯置：表 3 下半的「failure rate」是 500 個場景合起來的整體失敗率（整理稿也寫「整體失敗率」），每個場景每個位移只跑一次，沒有估計單一場景的失敗率。把整體失敗率的區間接到「一個場景的失敗率」上，是把數字接到錯的量。（既有附錄 F 的 “The failure probability of a scene is stable” 依據的是同場景結果的相關 0.44 對 0.48，正文沒有引用這個證據。）

可以寫的英文：

> “A displacement of 0.1 mm changes the outcome in 15.8% of the scenes (79 scenes: 38 from success to failure, 41 the other way). A new noise seed without any displacement changes 18.7%; the difference, −2.9 [−6.0, +0.1], cannot be distinguished from zero. The failure rate over the 500 scenes changes by −0.6 [−4.0, +2.8] points, which also cannot be distinguished from zero. Single outcomes are sensitive to tiny displacements; the change in the overall failure rate cannot be distinguished from zero at any of the four distances.”

Sec. 7 RQ2 相應改成「a single outcome is sensitive to tiny displacements, while the change in the overall failure rate cannot be distinguished from zero」。（清單 A §4-2 提供的建議句本身就含這兩個寫法，也應一併更正。）

### Minor

1. **A、B 兩個名稱撞名**（第 289、296、409–415、338 行）：Sec. 6 同一節內，“analysis B”（v3 的結果對照替換，機制 not judged）緊接著 6.1 的實驗 “A”、“B”（訓練長度、資料量）；狀態表的說明寫「S, A and B: analyses of the v3 specification」，同一張表最後一列又寫「training length and data amount (A, B)」；AI 說明裡的「S, A, B」又是 v3 分析。結果填入後，讀者很可能把 B 的結果與「分析 B 不判定」混在一起。建議新實驗改用不會撞名的名稱（例如 TL／DA 或 “experiment A/B” 並在 6.1 與狀態表明說與 v3 的 analysis A/B 不同）。
2. **舊的「stage」與舊 RQ 編號仍留在附錄**：`grep -i stage` 在附錄有約 20 處（App. C.2 “The three-stage version of the main text” 整段、`app:sec4b` 的 “formed the swap part of Stage~2”、L.1 的 “This subsection was Stage~3”…）。這是 report_map 第 4 節刻意的決定，且都標為舊版，但任務要求「不留 stage 的說法」。另外附錄沿用舊的 RQ1–RQ3（舊 RQ3＝影像，等於新 RQ4），App. C.2 還有第二份摘要、引言、結論與建議。附錄總覽已提醒，但讀者從正文的 `App.~\ref{sec:rq1}`、`App.~\ref{app:sec4b}` 跳過去，會在標題看到不同意義的 RQ 編號。建議協調者決定：保留則把 C.2 標題改成「Previous version of the main text (superseded)」並在每個舊 RQ 第一次出現處加「earlier RQ3 (now RQ4)」；或只保留 C.2 中正文沒有的限定語。
3. **表 2 最後一欄與正文的「4 of 5 within 3.6」不一致**（第 163–177 行）：表中前兩欄是 seed 平均，最後一欄是 ensemble 差（π₀ +0.3、OpenVLA +7.2、GR00T +3.4、π₀.₅ 單 +2.5、π₀.₅ 多 +4.5）。讀者用最後一欄只會數到 3 of 5 在 3.6 以內；用前兩欄相減（例：OpenVLA 75.1 − 69.4）又得到與最後一欄不同的差。說明有寫「seed-ensemble」，但正文應明說 3.6 指 seed 平均之差，例如加「(seed means; the last column uses the seed ensemble)」。另外第四小的差未四捨五入是 3.62，「within 3.6」嚴格說超出 0.02（沿用既有報告的寫法；可寫 “at most 3.6 after rounding” 或在巨集註記說明）。
4. **RQ2 前半與時間曲線沒有地位標記**（第 193、234、239 行）：−10.3、46–59%、20.9 → 10.7 與六個時間點都屬「早期重複場景研究，探索性、未事先指定」（巨集註解如此），但 “Same task, same scene” 段、表 3 上半與圖 2 都沒寫；表 3 說明的 “(replicated-scene study, exploratory)” 位置看起來只屬於下半。建議在 Sec. 4 開頭寫一次「All results of this section come from the replicated-scene study of the earlier audit (exploratory, not pre-specified), except the Early and Mid values of the same-scene row (pre-registered secondary)」。
5. **摘要對 RQ4 的寫法**（第 82 行）：“Image features detect whether an object is lifted, and so does proprioception almost as well” 丟掉了「手臂狀態這一邊是加上任務與時間的非線性分類器」（線性的手臂狀態分類器只有 71.8）；正文有寫兩種分類器類型不同。建議改為 “… and a non-linear classifier on proprioception, task and time comes close”。另外摘要說「fusion 與 continued vision 是預先登記的比較」，卻沒有寫它們的讀法（舊摘要有）；可加半句 “both read ‘the gain is limited (below 3 points)’”（ΔVision 須加 stricter reading 的限定）。
6. **AI 協助說明最後一句**（第 338 行）：“every number of the authors' draft was traced to a result table” 不正確：「40 公分」找不到出處，沒有放進報告。建議改為 “every number of the authors' draft that enters this report was traced to a result table; one illustrative number without a source was left out”。
7. **整理稿結論的「下一步」沒有放入**（整理稿第 215 行）：標記每次抬起時壺是否離開桌面、比較偵測器多早發現抓取落空。report_map 記為刻意省略（未來工作，沒有結果）。不影響判讀，但屬整理稿第四章的內容；若 A、B 結果填入後仍有空間，建議以一句放回 Limitations 之後。
8. **6.1 開頭的 180 次**（第 296 行）：“All 180 true-label fits of the gated models stopped early (180 of 180, …)” 一句重複，而且實驗 A 本身也是 180 次訓練；讀者可能以為這是 A 的結果。建議寫成 “All 180 true-label fits of the gated-fusion experiment above (\V{QB-GF-TRUE-NSTOPPED} of \V{QB-GF-TRUE-NFITS}) stopped early …”。
9. **正文用到沒有定義的內部名稱**：“the freeze”（摘要、Sec. 6 標題、限制）、“phase 1 / phase 2”、“v3 results / v3 specification”、“analysis S”、圖 3 說明的 “phase-2 addendum”。只讀正文的讀者不知道這些是什麼。建議在 Sec. 2 Status 段用一句說明：「phase 1 = the pre-registered study (15–16 Dec); later rounds (phase 2, v3, V4) were each fixed in a dated plan; new experiments were frozen on 21 Dec at 18:00; App. D gives the timeline」。
10. **觀測時間與移動量的名稱不一致**：正文同時用 Early／first quarter／130 steps 與 Mid／mid-episode／250 steps（Sec. 4 與 Sec. 7 多用 first quarter、mid-episode，Sec. 6 用 Early／Mid）；最近移動量在摘要寫 “the last five policy calls”，Sec. 5 與表 4 寫 “last five call intervals／intervals”。建議正文統一用 Early／Mid（第一次出現時附 130／250 steps），移動量統一為 “the last five call intervals”。
11. **狀態段的「只有」**（第 147 行）：“Only the first-quarter fusion and continued-vision comparisons and the random swap were pre-registered” 與同一份正文的 “above the pre-registered gate of 80”（物體抬高）、圖 2 說明 “Early and Mid (pre-registered secondary values)” 不一致（沿用舊摘要的寫法）。建議改為 “The pre-registered comparisons were …; the positive control (object lift) and the STAC-Single levels at Early and Mid were pre-registered checks and secondary values.”

### Nit

1. 第 239 行 “\Vnp{QA-TC-S30} pairs at 130 steps” 用的是 30 步的巨集（值相同，1,190）；應改用 `\Vnp{P2:G-stac-13}`，圖 2 說明同。
2. 附錄中仍有 “Sec.~\ref{…}” 指向已在附錄的小節：第 821 行 `sec:rq1`、第 1150 行 `sec:rq2`、表 `tab:rqs` 三處，印出來是 “Sec. K.2” 等；改為 “App.”。
3. 縮寫第一次出現沒有展開：AUROC（只寫 “the AUROC”，整理稿有中文全名）、LSTM（整理稿有說明）、DINOv3（整理稿說明是影像模型）。
4. Sec. 4 “Over 5 detectors” 沒有列出是哪五個（STAC-Single、ActProbe、ActProbe action-only、SAFE-MLP、SAFE-LSTM），後兩種沒在表 1 出現。
5. Sec. 6 π₀.₅ 的 “this means only that no contradiction was seen” 沒有交代依據（舊正文的 “five of its six natural-input differences have SmolVLA's direction with overlapping intervals” 只留在 App. C.2）；可補半句。
6. App. A 的 ΔVision 只寫 “the gain is limited (below δ) for the pre-registered LSTM”，沒有 stricter reading 下 not judged 的限定（Sec. 6 有寫，且有指向 Sec. 6）；建議補半句。
7. 狀態表 Where 欄格式不一（“App. M” 與其他列的純字母）。
8. 第 311 行可見的 “Results of these two experiments are added after their formal evaluation.” 是草稿占位句；換稿前必須換成結果，摘要與 Sec. 7 RQ4 也要同步補 A、B 的一句（report_map 第 6 節已列）。
9. Code 連結含 GitHub 帳號名稱，以及附錄的 GPU 型號與 “server A–D”：都沿用 `main.tex`，是公開 repo 的位址與型號，不是主機名或硬體序號；記錄備查。

## 4. 結構、交叉引用、狀態表與時間表（c、d）

- 正文沒有任何 “stage”；`sec:stage1`、`sec:stage2` 只剩標籤，沒有被引用；附錄的情況見 minor 2。
- 附錄指向正文的引用逐一追過：App. A → Sec. 6 的 ΔVision（對）；狀態表 Where 欄的 3、5、6 與 B、I、K、L、M、N（對）；`tab:rqs` 上方段落說明舊 RQ1→Sec. 3、舊 RQ2 的重複場景部分→Sec. 4、舊 RQ3→Secs. 5、6 與 App. L.1（對）；App. C.2 的 “Stage 1 (now Secs. 3 and 4)”、“Stage 2 (now Sec. 6)”、“Stage 3 (now Sec. 5 and App. L.1)”（對）；第 1899 行 “stored monitors of Sec. 6 and App. L.1”、第 2113 行 “815 within-scene Mid pairs of Sec. 6”、第 2133 行 “Phase-1 monitors (stored scores, Sec. 6)”、第 2162 行 “why Sec. 6 found no established gain”（兩端都相符；Sec. 6 的 GF7 − GF6 在上方段落另有說明，“no established gain” 指影像相對無影像，與 GF7 − GF4 一致）。
- 狀態表：新增「Exploratory supplements added after the freeze … Gated fusion; training length and data amount (A, B)」一列；其他列的地位與舊表相同，Where 欄改指新章節，內容正確（撞名見 minor 1）。
- 時間表：新增 22 Dec 13:46 一列，與計畫 commit 相符；GF 的三列保留。
- AI 協助說明與限制都保留（限制加了 GF 與訓練診斷是凍結後追加；GPU 故障的說明保留）。

## 5. 用詞與版面（e、f）

- 禁用字（leverage、delve、quietly、load-bearing、honestly、crucial）與 emoji：0 處。
- 偵測器名稱一致（detector 與 monitor 在 Sec. 2 定義為同義）；AUROC 一律以 points 表示，失敗率的變化用 percentage points，一致。
- 正文在第 7 頁左欄上方結束，在 8 頁以內；放 A、B 的兩張小圖與一段文字仍有空間。編譯 0 overfull、0 未定義參照；渲染頁沒有截字、重疊或缺字。
- 受保護檔案：兩個 commit 只新增 `main_rq4.tex`、`fig/fig_rq2_time.pdf`、`rq_report_figs.py` 與 `report_map.md`，沒有改動規則 1 保護的檔案。私密識別：`main_rq4.tex` 沒有主機名、絕對路徑、e-mail 或硬體序號（見 nit 9）。

## 6. 判定

1 個 major（Sec. 4 與 Sec. 7 的物體微移用語：近似相等、無效果與母體錯置），11 個 minor，9 個 nit。**不通過。** 修正 major 1 後，其餘項目不會誤導讀者對結果的判讀；minor 1（A、B 撞名）建議在填入 A、B 結果之前處理。

---

## 第 2 輪（2026-12-22 14:48，台北時間）

- 查核對象：commit `1fe847d` 的 `docs/report/main_rq4.tex`，以及同一 commit 的 `report_map.md` 第 7 節、`ledger_A.md` §4-2、`ledger_A.csv`、`rqa_report_numbers.py`、`qa_numbers.tex`
- **結論：通過（0 個 major）**

### 1. 做了什麼

1. `git diff 579a706 1fe847d -- docs/report/main_rq4.tex` 逐段讀完所有改動；正文（摘要到 AI 協助說明）重新整段讀一次。
2. 在 scratch 用 tectonic 重新編譯：42 頁，log 0 個 overfull，0 個未定義的參照或引用（只有 `h` 改成 `ht` 的浮動警告）；`pdftotext` 全文沒有 `??`、沒有 `[missing figure`。第 1、3、4、6、7 頁轉 PNG 看過：沒有重疊、截字或缺字，三個中文作者名正常；正文與 AI 協助說明在第 7 頁左欄結束，參考文獻從第 7 頁右欄開始。
3. 用 `qa_numbers.tex` 的註解對回來源欄位，核對被改寫的句子與數字接到的量。
4. `PREREGISTRATION.md` 第 5.4、6 節核對 Sec. 2 的預先登記清單；`main.tex` 核對 freeze（App. V4 Status：21 Dec 18:00）與 ΔFusion 的讀法（limited (below δ)）。
5. `audit/scripts/cv_lib.py` 核對表 2 最後一欄的 seed ensemble 定義（`seed 'ens' = mean of seeds 0-2 per step`）。
6. `PLAN_GF_LEARNING.md` 第 2–3 節核對 Sec. 6.1 的設計描述（100 輪不 early stop、A10/A100/A-rank、A-DD、B-DD、25/50/75/100%、置換對照在 25% 與 100%）。
7. grep：stage、禁用字、私密識別（主機名、NAS 路徑、/home、e-mail）、`Sec.~\ref` 指向附錄的標籤、Early/Mid 與 last five 的用法；規則 1 受保護的檔案在 `579a706..1fe847d` 沒有任何改動（`rqa_report_numbers.py` 是 `6e9746a` 之後的 `6109c33` 才新增的檔案）。

### 2. 第 1 輪 major 的驗證

**已修正。** 第 231 行（Sec. 4）現在是：新噪聲種子不移動的重跑有 18.7% 結果不同；差 −2.9 [−6.0, +0.1] cannot be distinguished from zero；500 個場景的失敗率變化 −0.6 [−4.0, +2.8] 也無法與 0 區分；最後一句「the change in the overall failure rate cannot be distinguished from zero at any of the four distances」。我自己核對 `qa_numbers.tex` 中四個 `QA-PT-FAILDIFF-*` 的來源區間（`perturb/S0_status.csv`）：0.1 mm [−4.0, +2.8]、1 mm [−3.8, +3.8]、3 mm [−5.0, +3.6]、10 mm [−1.4, +8.0]，四個都含 0，句子成立。第 328 行（Sec. 7 RQ2）同樣改寫，母體寫成「the overall failure rate of the 500 scenes」。「about as often」與「the failure rate of a scene is not」在全檔 0 處。表 3 說明加了「failure rate over the 500 scenes, one run per scene and distance」，0 mm 列說明為「the rerun against the original recording」（`QA-PT-FLIP-0` 的來源是 `S1_rerun_floor.csv` 重跑對原始紀錄，0/500，相符）。`ledger_A.md` §4-2 的建議句已改，並有日期註記。

### 3. 第 1 輪 minor 與 nit 的驗證

| 第 1 輪 | 狀態 | 驗證 |
|---|---|---|
| m1 A、B 撞名 | 已修 | 正文與 `tab:status` 改稱 training-length / data-amount experiments；Sec. 6.1 只剩選模規則名 A10、A100、A-rank（計畫的名稱），不會與 analysis A 混淆到結果判讀（見 nit 3） |
| m2 附錄的 stage | 部分修正 | C.2 標題加 superseded，開頭有舊新編號對照（舊 RQ3＝現 RQ4）。仍有 stage 的地方：C.2 內文（標明是舊版）、`app:sec4b` 第 1501 行「formed the swap part of Stage~2」（沒有對照句）、附錄總覽「three-stage main text」。留給協調者決定，仍列 minor |
| m3 表 2 與 3.6 | 已修 | 說明寫明最後一欄是 seed ensemble 的差、可能不同於兩欄相減；摘要、Sec. 3、Sec. 7 都寫「seed means … differ by 3.6 points or less (rounded)」。`cv_lib.py` 確認 ensemble 定義 |
| m4 RQ2 地位 | 已修 | Sec. 4 開頭一句；表 3、圖 2 說明都標地位；同場景 STAC 值是 phase 1 預先登記次要值（`P2:G-stac-13` 註解相符） |
| m5 摘要 (4) | 已修 | 線性 probe 與「proprioception, task and time 的非線性分類器」；兩個 Early 預先登記比較的讀法（limited (below 3 points)，ΔVision 限預先登記監控器、較嚴格讀法不判定），與 `main.tex` 第 72、192、348 行一致 |
| m6 AI 說明 | 已修 | 「every number of the authors' draft that enters this report …; numbers without a source were left out」 |
| m7 未來工作 | 已修 | 限制段最後一句 |
| m8 180 次 | 已修 | 「In the gated-fusion experiment above, 180 of the 180 true-label fits stopped early」 |
| m9 內部名稱 | 已修 | Sec. 2 Status 定義 phase 1、phase 2、v3 specification（S、A、B）、V4 plan、freeze（21 Dec 2026 18:00，與 `main.tex` App. V4 Status 相符） |
| m10 Early/Mid、last five | 已修 | 正文只在摘要與 Sec. 2 定義處、以及 Sec. 4 段落標題用 first quarter / mid-episode；移動量統一為 last five (call) intervals |
| m11 預先登記清單 | 正文已修，摘要仍不一致 | 見下方新 minor 1 |
| nit 1–7 | 已修 | `\Vnp{P2:G-stac-13}`（1,190，與 `QA-TC-S30/S50/S80` 相同；180 步 1,178、250 步 815 相符）；附錄 5 處改為 App.；AUROC、LSTM、DINOv3 有解釋；五個偵測器列名；π₀.₅ 補方向句；App. A 補不判定；Where 欄統一 |
| nit 8 占位句 | 未改（依任務） | 交付前必須換掉，並同步更新摘要與 Sec. 7 RQ4 |
| nit 9 Code 連結、GPU 型號 | 未改 | 沿用 `main.tex`，不是私密識別 |

### 4. 修正後新發現或留下的問題

沒有 major。修正沒有引入新的判讀錯誤：新句子都沒有把區間含 0 的差寫成相等或無效果；GF 三個數字（+4.8、−3.3、置換 +4.5）與「exploratory supplement added after the freeze」仍在同一段；實驗 training length / data amount 在 `GL-RESULTS` 區塊外只有設計與限制，沒有結果、預期值或方向；新段落對附錄的改動只有交叉引用、C.2 開頭的對照句與 App. A 的限定語（新增附錄），既有附錄的數字與限定語沒有改。

Minor：

1. **摘要最後一句的預先登記清單與 Sec. 2 不一致**（第 83 行）：「Pre-registered were these two Early comparisons and, as secondary items, the Mid cutoff and a random frame swap; everything else is exploratory on the same rollouts」。Sec. 2 第 147 行另列打亂標籤對照與物體抬高的 positive control（含門檻 80），Sec. 4 與圖 2 把 STAC-Single 在 Early、Mid 的同場景值標為 phase 1 預先登記次要值，而摘要 (2) 正印出其中的 60.7。另外「on the same rollouts」不適用於 RQ1 的公開資料。方向是更保守（沒有把探索性的寫成預先登記），不誤導結果，但與正文矛盾。建議：「Pre-registered were these two Early comparisons and, as secondary items or checks, the Mid cutoff, a random frame swap, a shuffled-label control, the lift probe and STAC-Single's same-scene values; the other analyses are exploratory, and those on SmolVLA re-use the same rollouts.」
2. **附錄仍有舊 stage 說法**（承第 1 輪 m2）：`app:sec4b` 第 1501 行「formed the swap part of Stage~2」沒有新舊對照；C.2 全段保留舊摘要與結論。由協調者決定刪減或在第 1501 行加「(earlier three-stage version, App.~\ref{app:threestage})」。

Nit：

1. Sec. 2 第 147 行把打亂標籤對照與 positive control 稱為「secondary」；`PREREGISTRATION.md` 第 6 節把它們列為「檢查」，隨機替換是「輔助」。可寫「as secondary items and checks」。
2. 摘要 (4)「a recurrent (LSTM) monitor with images minus the same monitor without images」：M4 與 M7 參數量不同（Sec. 6 有寫），「the same monitor」可改為「the matching monitor」。
3. Sec. 6.1 的選模規則名 A10、A100、A-rank 仍以字母 A 開頭，結果填入後讀者可能聯想到 analysis A；可在第一次出現時寫「selection rules (named as in the plan)」。
4. 摘要約 330 字，延伸到第 1 頁右欄上方；版面正常，若之後要放 training length / data amount 的一句，可同時精簡。
5. `GL-RESULTS` 區塊的占位句（第 313 行）仍在，交付前必須換掉（計畫第 0 節第 5 點）。

### 5. 判定

第 1 輪的 major 已修正並經我自己核對來源區間；第 1 輪 11 個 minor 中 10 個已修，1 個（附錄的 stage）交協調者決定；新發現 2 個 minor、5 個 nit，都不會誤導讀者對結果的判讀。編譯 42 頁、0 overfull、0 未定義參照，正文第 7 頁結束，渲染頁正常，受保護檔案與私密識別檢查乾淨。**通過（0 個 major）。**
