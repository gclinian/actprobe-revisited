# v3 相關文獻查核（Y6 用）

查核時間：2026-12-17 18:51–18:55（台北時間，`TZ=Asia/Taipei date`）。

範圍：組內 12/17 整合計畫 v3 的附錄 A、B 點名的所有文獻。該計畫不在 repository 內，這裡不複製它的內容，只逐篇核對它歸給各文獻的說法。

做法：每篇都打開計畫指定版本的 arXiv 摘要頁（`https://arxiv.org/abs/<id>v1` 或 v2）和 arXiv API 的 metadata，記下標題、作者、v1 日期與實際讀的版本；再讀 arXiv HTML 版全文，找出支持計畫說法的段落，引用一句（少於 25 個字）並標出所在章節。GitHub 技術報告讀的是指定 commit 的檔案，commit 日期取自 GitHub API。請求只用通用的 user agent，沒有帶任何個人或專案資訊。日期是 arXiv 標示的 UTC 時間。

結論：11 項全部打得開、id 對得上、計畫歸給它們的說法都找得到原文。沒有任何一項是「未驗證」。

## 1. 總表

| key（`docs/report/main.bib`） | 標題 | 作者（照原頁） | v1 日期（UTC） | 讀的版本 | 連結 | 狀態 | 讀取時間（台北） |
|---|---|---|---|---|---|---|---|
| `safe`（既有） | SAFE: Multitask Failure Detection for Vision-Language-Action Models | Qiao Gu, Yuanliang Ju, Shengxiang Sun, Igor Gilitschenski, Haruki Nishimura, Masha Itkina, Florian Shkurti | 2025-06-11 | v2（2025-10-30，註記 "NeurIPS 2025 camera ready"） | https://arxiv.org/abs/2506.09937v2 | 已驗證 | 2026-12-17 18:52 |
| `actprobe`（既有） | ActProbe: Action-Space Probe for Early Failure Detection of Generative Robot Policies | Bingjia Huang, Xiangyu Li, Xiang Wang, Liang Mi, Zixu Hao, Weijun Wang, Hao Wu, Kun Li, Yunxin Liu, Ting Cao | 2026-06-07 | v1（目前只有 v1） | https://arxiv.org/abs/2606.08508v1 | 已驗證 | 2026-12-17 18:52 |
| `stac`（既有，即 Sentinel） | Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress | Christopher Agia, Rohan Sinha, Jingyun Yang, Zi-ang Cao, Rika Antonova, Marco Pavone, Jeannette Bohg | 2024-10-06 | v1（另有 v2，2024-10-10）＋專案頁 | https://arxiv.org/abs/2410.04640v1 ；https://sites.google.com/stanford.edu/sentinel | 已驗證 | 2026-12-17 18:52 |
| `extendsafe`（新增） | When Pooled AUC Is Not Early Warning（extend-SAFE 的技術報告） | GitHub 帳號 WaterPancake（檔內沒有列個人姓名） | commit `b2b0f69`：2026-09-22 13:57；檔內日期 2026-09-20 | commit `b2b0f69` 的 `docs/safe_openvla_audit.md` | https://github.com/WaterPancake/extend-SAFE/blob/b2b0f69/docs/safe_openvla_audit.md | 已驗證 | 2026-12-17 18:52 |
| `calvla`（新增） | CalVLA: Shaping Native Confidence in Vision-Language-Action Policies with Outcome Supervision | Boniface Chukwuemeka Godwin | 2026-10-30 | v1（目前只有 v1） | https://arxiv.org/abs/2611.00394v1 | 已驗證 | 2026-12-17 18:52 |
| `streaming`（新增） | Streaming Failure Forecasting: VLA Failure Monitors That Keep Learning After Deployment | Amit Jadhav, Shaurya Beriwala, David Q. Liu, Yanfei Liu | 2026-11-08 23:17（台北為 11-09） | v1（另有 v2，2026-11-29；這裡只用 v1） | https://arxiv.org/abs/2611.11688v1 | 已驗證 | 2026-12-17 18:52 |
| `frozenvla`（新增） | What Frozen VLAs Already Know About Success: A Probing Study of Value-Like Structure in Foundation Robot Policies | Jiachen Zhang, Junnan Nie, Junyi Lao, Wei Cheng, Chenghao Liu, Jiaxin Jiang, Songfang Huang | 2026-05-27 | v1（目前只有 v1） | https://arxiv.org/abs/2605.28527v1 | 已驗證 | 2026-12-17 18:52 |
| `disentangle`（既有） | Disentangling Task Difficulty from Run-Level Failure in Agent Failure Prediction | Mohsen EsfandyariDoulabi, Lawrence Arkoh, Biruk Tadesse, Vaishvi Patel, Mehul Sharma, Marcelo d'Amorim, Wesley Assunção | 2026-10-04 | v1（目前只有 v1） | https://arxiv.org/abs/2610.05572v1 | 已驗證 | 2026-12-17 18:52 |
| `egooddball`（新增） | EgoOddball: Watching or Waiting? Auditing Early Warning in Robot Failure Detection | Zoe Li, Tengwen Fan, Anze Wang, Xu Chen | 2026-11-28 | v1（目前只有 v1） | https://arxiv.org/abs/2611.38981v1 | 已驗證 | 2026-12-17 18:52 |
| `introspective`（新增，即 WAIT） | Introspective Features for Failure Prediction in Vision-Language-Action Models | Ziyao Shangguan, Ann Song, Tesca Fitzgerald | 2026-12-03 | v1（目前只有 v1） | https://arxiv.org/abs/2612.06308v1 | 已驗證 | 2026-12-17 18:52 |
| `smokefire`（新增） | Smoke Before Fire: Sequential VLA Failure Detection for Timely Robot-Use Agent Intervention | Guiyi Wu, Zhuzi Cheng, Siyuan Xu | 2026-12-15 | v1（目前只有 v1） | https://arxiv.org/abs/2612.24820v1 | 已驗證 | 2026-12-17 18:52 |

「目前只有 v1」是指 2026-12-17 18:54 前後 arXiv 摘要頁的 Submission history 只列 v1。

既有 entry 的核對：`safe`、`actprobe`、`stac` 的標題、作者與順序和 arXiv 頁面完全一致；`safe` 的 NeurIPS 2025 與 `stac` 的 CoRL 2024 都寫在 arXiv 的 Comments 欄。`disentangle` 的標題正確，作者姓氏與順序正確，但名字只寫縮寫；這不是缺欄位，依規則沒有改動。既有 entry 沒有任何欄位被修改。

**Sentinel 與 `stac` 是同一篇。** 計畫附錄 A 的 Sentinel 連結（專案頁）列出的標題是 "Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress"，作者是上表那七位、順序相同，並註明 "Conference on Robot Learning (CoRL) 2024"；arXiv 2410.04640 的標題、作者與順序完全相同，Comments 欄寫著同一個專案頁網址和 "Accepted to the Conference on Robot Learning (CoRL) 2024"。STAC 是 Sentinel 中處理 erratic failure 的偵測器。報告引用 Sentinel 時用既有的 `\cite{stac}`，不要新增 entry。

## 2. 逐篇說明

每篇：和本專案重疊的地方、支持計畫說法的原文（章節）、報告**可以**寫的一句話。可以寫的句子只描述讀到的內容，不評價品質，也不談誰先做。

### SAFE（`safe`）

SAFE 以 VLA 的內部特徵訓練失敗偵測器，在 seen tasks 上訓練、在 unseen tasks 上測試；本專案 RQ1 用的就是 SAFE 釋出的 π0-FAST LIBERO 資料和它的 split。原文（Section 3 Problem Formulation）："all rollouts from unseen tasks are reserved for testing the cross-task generalization ability of failure detectors." 另外 Section 6.1 寫到 STAC："even achieve the best performance on unseen tasks in π0-FAST LIBERO (STAC)"。

可寫：*SAFE [safe] trains a failure detector on VLA internal features from seen tasks and evaluates it on rollouts of held-out unseen tasks; its paper reports that STAC performs best on unseen tasks in π0-FAST LIBERO.*

### ActProbe（`actprobe`）

ActProbe 只用 action chunk 的兩個訊號（TCE、ACM），再以 task-conditioned LSTM-MLP 輸出每步的失敗機率；本專案前期（見提案）把 ActProbe 列為比較的監控器之一。原文（Abstract）："ActProbe maps these signals to per-step failure probabilities with a task-conditioned LSTM-MLP architecture."

可寫：*ActProbe [actprobe] predicts failure from two action-chunk signals, the temporal consistency error between consecutive chunks and the chunk magnitude, using a task-conditioned LSTM-MLP.*

### Sentinel（`stac`）

Sentinel 把失敗分成 erratic 與 task progression 兩類，分別用時間上的動作一致性（STAC）和 VLM 偵測；本專案 RQ1 的 STAC-Single 屬於 STAC 這一類動作一致性分數（本專案的定義見 `rq1_safe.md`）。原文（arXiv Abstract）："We propose Sentinel, a runtime monitoring framework that splits the detection of failures into two complementary categories"。

可寫：*Sentinel [stac] combines a temporal action-consistency detector (STAC) for erratic failures with a vision-language-model monitor for task-progression failures.*

### extend-SAFE §3.2（`extendsafe`）

這份公開技術報告在 OpenVLA × LIBERO-10 上，以 SAFE 的設定訓練 SAFE-style 的 MLP 與 LSTM，並在每個原始 split 內把 pooled AUC 拆成 within-task micro、macro within-task、between-task 與跨任務配對比例。這和本專案 RQ1（S）的配對分解是同一類算式。原文（§3.2 "Pooled AUC is dominated by cross-task comparisons"）："For each model and split, the decomposition is exact: pooled AUC is the pair-count-weighted average of within-task and between-task pair accuracy." 它是 GitHub 上的技術報告，不是經審查的論文；commit `b2b0f69` 的時間是 2026-09-22（UTC），commit 訊息為 "Publish reviewed audit and deploy GitHub Pages"。

可寫：*A public technical report on OpenVLA [extendsafe] decomposes pooled AUC of SAFE-style MLP and LSTM probes, split by split, into within-task and between-task pair rankings weighted by their pair counts.*

### CalVLA（`calvla`）

CalVLA 以成敗 rollouts 調整 OpenVLA 的 action-token 信心；訓練配對限定同任務、相近的相對時間，並明說這不等於相同的物理狀態。本專案則固定同一個模擬初始狀態。原文（Section 2 Method, "Learning from outcomes"）："Same-task, relative-time pairing reduces task-identity and timing shortcuts, but does not match physical states or identify the failed action"。v1 的 Comments 欄註明被 CoRL 2026 的 SPAIS Workshop 接受；bib 仍以 arXiv preprint 引用。

可寫：*CalVLA [calvla] pairs successful and failed observations of the same task at similar normalized elapsed times and states that this pairing does not match physical states.*

### Streaming Failure Forecasting v1（`streaming`）

SFF 的排序指標是 within-task AUROC，只比較同一任務中的失敗與成功，用來避免分數靠辨認難任務得分。原文（Section 3 "Problem: monitoring a deployed policy as a stream"）："Comparing within a task stops a score from gaining by recognizing harder tasks." 只引用 v1（2026-11-08 UTC）；2026-11-29 的 v2 不作為日期依據。

可寫：*Streaming Failure Forecasting [streaming] ranks failures with a within-task AUROC so that a score cannot gain by recognizing harder tasks.*

### What Frozen VLAs Already Know About Success（`frozenvla`）

這篇以線性 probe 讀取凍結 VLA 特徵中的成功相關資訊，並用同任務、同時間步的配對控制任務與時間捷徑。原文（Section 3.3 "Deconfounding with Matched Controls"）："This control tests whether the probe contains within-task, within-timestep ordering information, rather than merely encoding task ID or elapsed time."

可寫：*A probing study of frozen VLA features [frozenvla] evaluates its probes on pairs that share the same task and timestep, to rule out task-identity and elapsed-time shortcuts.*

### Disentangling Task Difficulty（`disentangle`）

這篇在 LLM agent 的領域，使用同一 agent 對同一任務的重複執行，把 pooled AUROC 的成敗配對分成同一 model–task unit 內與跨 unit 的配對。原文（Section 4.3 Evaluation Metrics, "Pooled AUROC decomposition"）："The positive–negative pairs underlying pooled AUROC can be partitioned into same-unit and cross-unit pairs."

可寫：*For LLM agents, [disentangle] uses repeated runs of the same task and separates the failure–success pairs behind pooled AUROC into pairs within the same model–task unit and pairs across units.*

### EgoOddball（`egooddball`）

EgoOddball 檢查失敗偵測的分數有多少來自執行時間（sensor-free clock），並報告 task-prior 參考值、固定 landmark 的 risk set，以及影像管線的增量；它對 SAFE 釋出資料的分析沒有重跑 learned SAFE detector。本專案 RQ1 分析的是在 π0-FAST 上已訓練的 SAFE-LSTM 與 STAC-Single。原文（Section 6 Discussion and Limitations, "Scope of the evidence"）："SAFE learned detectors were not rerun; real-robot evidence is released offline data." 另見 Section 4 Audit Protocol（"Continuous scores, ranks and task mixture"）："We also report a task-prior reference and a ridge logistic task-plus-elapsed-step reference"。

可寫：*EgoOddball [egooddball] audits how much of a failure detector's score elapsed time alone can explain, reports a task-prior reference, and measures the increment of a visual pipeline; for SAFE it analyzes the released scores without rerunning the learned detectors.*

### Introspective Features / WAIT（`introspective`）

這篇用 VLA 內部訊號（attention、value vectors、hidden states）之間的關係作為特徵，並以 task-disjoint 切分測試對 unseen tasks 的泛化。本專案保留原訓練切分，只改變測試時比較的配對。原文（Section 5.2 Experiment Setup, "Data splits and training protocols"）："Under the task-disjoint protocol, task identities are partitioned so that test tasks are absent from predictor training"。

可寫：*WAIT [introspective] builds failure-prediction features from relations among VLA internal signals and evaluates them under a task-disjoint protocol in which test tasks are absent from predictor training.*

### Smoke Before Fire（`smokefire`）

這篇提出 sequential change-point 式的監控器 ReSET，並在附錄比較每個 unseen task 內，執行開始時與後期的 within-task AUROC，用來區分執行中出現的異常和靜態的初始難度。本專案則固定初始狀態，比較同一場景不同執行的分數與影像。原文（Appendix F.3 "Execution-Time Anomaly Emergence Within Tasks"）："To verify that ReSET detects anomalies emerging during execution rather than memorizing static initial difficulty or task identity, we compare within-task AUROC"。

可寫：*Smoke Before Fire [smokefire] compares within-task AUROC at the start of execution with that at a later shared horizon, to separate anomalies that emerge during execution from static initial difficulty.*

## 3. 本專案可以主張什麼

- **不主張新指標，也不主張首創。** Within-task／same-task 的評估和 pooled AUROC 的配對分解，在上面的文獻都已出現（`extendsafe`、`disentangle`、`streaming`、`egooddball`、`smokefire`、`frozenvla`、`calvla`）。報告不寫 "first"、"novel metric" 或「我們提出 within-task 評估」。
- **本專案的貢獻是對照的設計**：在 SmolVLA × LIBERO-10 上，同一個模擬初始狀態有多次執行（replicated initial states），因此可以把比較限定在同一場景；每一個比較各自能排除哪些解釋、不能排除哪些，寫在 `audit/results/final_1223_v3/summary.md`。具體說法以該檔與 `docs/plan/PLAN_1223_V3.md` 的措辭為準（例如 S 只能說「在本專案的重現中，SAFE-LSTM 與 STAC-Single 的排序對配對方式敏感」；A 與 B 的母體不同，不可相加或換算）。
- **和上述文獻的差異只描述做法，不比較優劣**：例如 `calvla` 以相對時間配對、明說未對齊物理狀態，本專案的同場景配對固定的是模擬初始狀態（之後的物理狀態仍會分歧，這點也要寫）；`egooddball` 沒有重跑 learned SAFE，本專案 RQ1 用的是 π0-FAST 上已訓練的 SAFE-LSTM，但只限本專案的重現。
- v3 全部是探索性分析（看過前兩階段結果後才提出、用同一批 rollouts），不能寫成事前設定或獨立驗證。
- 上述文獻中 `egooddball`（11-28）、`introspective`（12-03）、`smokefire`（12-15）的 v1 晚於本專案 replicated-scene 檔案的檔內日期，但 `egooddball` 和 `introspective` 早於多模態提案的檔內日期（12-13）；`smokefire` 早於 v3 開始（12-17）。不要把它們統稱為「晚於本專案」，也不要用日期論證誰先做。

## 4. 本專案時間線（只取 repository 能支持的）

時間為台北時間。git 紀錄從 2026-12-03 的公開版本開始，之前的日期只能取自檔案內文，下面標為「檔內日期」，git 無法證實。

| 日期 | 事件 | 依據 |
|---|---|---|
| 2026-11-17/18（檔內日期） | ActProbe 相關文獻筆記的搜尋日期 | `audit/RELATED_WORK.md` 第 3 行 "Search date: 2026-11-17/18" |
| 2026-11-20 23:24（檔內日期） | LIBERO-10 replicated-scene（同一場景多次執行）分析產生 | `audit/results/rep/summary.md` 第 3 行 "Built 2026-11-20 23:24" |
| 2026-12-03 21:06 | 稽核與 replicated-scene 工作公開（上兩個檔案的第一個 commit） | commit `bf4f462` "Initial public release" |
| 2026-12-13（檔內日期） | 多模態互補提案 | `docs/proposal/Detector_Complementarity_Proposal.md` 標題下的日期 |
| 2026-12-15 23:28 | 第一階段計畫與預先約定（pre-registration）提交 | commit `fcc09f0`（`docs/plan/PLAN.md`、`docs/plan/PREREGISTRATION.md`）；STATUS 2026-12-15 條 |
| 2026-12-15 23:53 | 提案檔第一次進入 repository | commit `75a0c71` |
| 2026-12-16 04:00 | 第一階段全部完成（報告、海報、最終稽核） | `docs/progress/STATUS.md` 2026-12-16 04:00 條 |
| 2026-12-16 21:45 / 21:55 | 第二階段計畫與事前約定提交、第二階段開始 | commit `ea90641`（`docs/plan/PLAN_1223.md`、`PREREGISTRATION_ADDENDUM.md`）；STATUS 21:55 條 |
| 2026-12-17 00:54 | 第二階段正式數字表提交 | commit `e0fe559`（`complementarity/results/09_phase2_summary/official_table.csv`） |
| 2026-12-17 02:13 | 第二階段全部完成 | STATUS 2026-12-17 02:13 條 |
| 2026-12-17 15:54 | v3 規則寫定並開始（早於任何 v3 數字） | commit `fa20f39`（`docs/plan/PLAN_1223_V3.md`）；STATUS 15:54 條 |
| 2026-12-17 16:54 | v3 的 S、A、B（Y1–Y4）完成並獨立重算 | STATUS 16:54 條 |
| 2026-12-17 17:38 | v3 正式結果表與摘要提交 | commit `b9deb22`（`audit/results/final_1223_v3/main_table.csv`、`summary.md`） |
| 2026-12-17 18:44 | v3 整合（Y5）完成 | STATUS 18:44 條 |

注意：提案的檔內日期（12-13）早於它第一次進入 repository 的時間（12-15）；報告若寫提案日期，只能寫「dated 13 December」，不能寫成提交時間。replicated-scene 與文獻筆記的 11 月日期同理，只能說「the files are dated」。12 月的分析（第一、二階段與 v3）一律不寫成 11 月的工作。

## 5. bib 的變更

`docs/report/main.bib` 末尾新增 7 個 entry：`extendsafe`（@misc，howpublished 為 commit `b2b0f69` 的檔案網址，note 記 commit 日期 2026-09-22）、`calvla`、`streaming`、`frozenvla`、`egooddball`、`introspective`、`smokefire`（皆為 `journal = {arXiv preprint arXiv:<id>}`，note 記 v1 日期）。既有 entry 未改。

檢查：在暫存目錄以 tectonic 建置目前的 `docs/report/main.tex`（12 頁，成功），BibTeX 唯一的警告是既有 `dinov3` 沒有 year（本次之前就有）；另以 `\nocite{*}` 的測試文件讀入整個 main.bib，7 個新 entry 都正確排出，沒有 BibTeX 錯誤。
