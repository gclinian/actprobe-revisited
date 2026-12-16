# 進度看板

第一階段：計畫 [`../plan/PLAN.md`](../plan/PLAN.md)，判讀規則 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)。
第二階段（12/16 起，What Does Vision Add Beyond Actions?）：計畫 [`../plan/PLAN_1223.md`](../plan/PLAN_1223.md)，事前約定 [`../plan/PREREGISTRATION_ADDENDUM.md`](../plan/PREREGISTRATION_ADDENDUM.md)。

最後更新：2026-12-16 22:20

| 編號 | 工作 | 狀態 | 結果文件 |
|---|---|---|---|
| — | 資料盤點、計畫、預先約定 | 完成 | `docs/plan/` |
| W0 | 配對與 bootstrap 程式、重現 RQ1 | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W1 | 校準分數（驗證部分） | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W2a | 影像還原試跑與對齊檢查（50 個場景） | 完成，已獨立驗證（修正一次） | `docs/experiments/01_rendering/` |
| W2b | 全量影像還原 | 完成，已檢查 | `docs/experiments/01_rendering/` |
| W4 | 影像特徵 | 完成，已檢查 | `docs/experiments/01_rendering/` |
| W3 | RQ2 錯誤重疊、Oracle、Score Fusion | 完成，已獨立驗證 | `docs/experiments/02_rq2/` |
| W5a | RQ3 訓練流程與 M1、M2、M4 | 完成，已獨立驗證；Negative Control 標準已修訂 | `docs/experiments/03_rq3/` |
| W5b | RQ3 影像組別、Visual Swap、延遲 | 完成，已獨立驗證 | `docs/experiments/03_rq3/` |
| W6 | Positive Control | 完成，已獨立驗證（修正一次） | `docs/experiments/04_controls/` |
| W7 | 獨立稽核 | 完成：最終稽核通過（無重大問題） | `docs/experiments/05_audit/` |
| W8 | 報告、海報、README | 完成，已稽核 | `docs/report/`、`docs/poster/` |
| X0 | 第二階段：追加分析的規則寫定 | 完成（早於任何新數字） | `docs/plan/PREREGISTRATION_ADDENDUM.md` |
| X1 | 第一批：三種配對下的 M4、M6、M7，D，初始風險檢查 | 完成，已獨立驗證 | `docs/experiments/06_pairing/` |
| X2a | 第二批準備：時間順序查核、One-Update 程式、試跑 | 完成，已獨立驗證 | `docs/experiments/07_one_update/` |
| X2b | 第二批：完整訓練與主要新增比較 ΔUpdate | 進行中 | `docs/experiments/07_one_update/` |
| X3 | 選做一項：π0.5 重現（盤點後四個條件都成立） | 盤點完成，已獨立驗證；資料準備進行中 | `docs/experiments/08_second_policy/` |
| X4 | 稽核、結果索引、報告與海報更新 | 未開始 | |

## 紀錄

- 2026-12-15：盤點資料。逐筆分數、checkpoint、Action Chunks、Proprioception 都在；沒有 RGB，需由 simulator state 還原。計畫與預先約定定稿，開始執行 W0、W1、W2a。
- 2026-12-16 00:40：第一階段四項完成。
  - W0：新程式重算 RQ1 的 Same-scene 表，318 個數值與已發表的表最大差 9.7e-17，配對數 1,190／188／10 與 815／151／10 完全相同。另一個 agent 用獨立程式重算後確認。產出配對清單與逐對判斷表（`complementarity/results/00_foundation/`）。
  - W1：五折 × 三個 seed 的 ActProbe、SAFE-MLP、SAFE-LSTM 對 3,000 筆 episode 全部重新計分。測試折分數與既有快取的差不超過 1e-5，沒有任何一對的判斷改變。每折的校準集在主時點有 480 筆，次要時點最少 309 筆。
  - 影像編碼器：取得預先約定的 DINOv3 ViT-B/16。作者的 Hugging Face repo 需要審核，沒有繞過；改由 timm 官方 repo 下載相同權重（同樣適用 DINOv3 License，無審核關卡）。不需改用 DINOv2。單次 Policy Call（兩張影像）編碼延遲中位數 9.2 ms（RTX 3090）。
  - LaTeX：以 tectonic 在本機重建未修改的報告與海報，與現有 PDF 逐頁相同。
  - 注意事項：原始 `campaign2` 目錄含有故障 GPU 產生的 episode，一律只讀 `campaign1_valid` 與 `campaign2_valid`。
  - 接著平行進行 W3（RQ2）與 W5a（RQ3 訓練流程），W2a 影像還原試跑仍在進行。
- 2026-12-16 01:15：第二階段完成，影像還原試跑通過。
  - **W3（RQ2）主要結果**：ΔFusion（STAC-Single + SAFE-LSTM 對 STAC-Single，主時點）= −0.006，95% CI [−0.026, 0.012]，97.5% CI [−0.029, 0.014]。依預先約定，結論是「增益有限（小於 δ = 0.03）」。
    - 兩個監控器的分歧率 0.386，高於 SAFE-LSTM 換 seed 的分歧率 0.294，差 0.091 [0.063, 0.123]，所以它們確實答對不同的案例。
    - 但錯誤是正相關的（phi 0.20 [0.15, 0.26]），Oracle 0.785 低於獨立假設下的 0.834。融合修正 31.7 對、弄錯 38.0 對，互相抵消。
    - 次要時點 ΔFusion = +0.016 [−0.002, 0.033]，證據不足。
    - 文件：`docs/experiments/02_rq2/results.md`。
  - **W5a（RQ3 不含影像的組別）**：主時點 M1 0.585、M2 0.568、M4 0.588，都不高於 STAC-Single 的 0.607。完整 Action Chunk 沒有勝過簡化的動作統計。這些是次要比較。文件：`docs/experiments/03_rq3/pipeline_and_no_vision.md`。
  - **Negative Control 修訂**：M4 打亂標籤後得到 0.471 [0.442, 0.498]，略低於 0.5。原因與修訂內容寫在預先約定的更動紀錄 1，修訂時間早於任何含影像組別的訓練。
  - **W2a 影像還原**：Policy 看到的畫面不是任何一個記錄的 state，而是 env step 內部第 24 個 physics sub-step 的畫面，所以直接還原記錄的 state 會差到 1 mm。改用「重播動作」的方式還原，末端位置誤差不超過 6e-8 m，畫面與獨立重播逐像素相同。
  - **驗證抓到的問題**：四台 server 中有一台的 CPU 物理模擬結果不同（差異從 1e-16 被接觸放大），在那台重播會悄悄產生錯的畫面（最多差 53 個灰階）。已修正：還原程式啟動前先自我檢查，任何不是完全重現的 episode 都拒絕輸出。全量還原只在通過檢查的主機上跑。
- 2026-12-16 01:25：全量影像還原與特徵抽取完成。
  - 3,000 筆 episode、71,570 次 Policy Call、143,140 張影像，0 錯誤，每一筆都是完全重現（不需修正重播）。還原耗時 24.5 分鐘，影像佔 10.5 GB，特徵佔 0.45 GB（都不進 git）。
  - 特徵檔與影像檔一一對應，沒有 NaN 或 float16 溢位。文件：`docs/experiments/01_rendering/full_render.md`。
  - 開始 W5b（M3、M5、M6、M7，主要比較 ΔVision）與 W6（Positive Control），兩者由不同 agent 平行進行，各自有獨立驗證。
- 2026-12-16 03:10：第三階段完成，兩個主要比較都有結果。
  - **W5b（RQ3）主要結果**：ΔVision（M7 − M6，LSTM，主時點）= −0.019，95% CI [−0.058, +0.019]，97.5% CI [−0.064, +0.025]。上界低於 δ = 0.03，依預先約定是「增益有限（小於 δ）」，只適用於 LSTM 與主時點。
    - 方向不一致：次要時點 LSTM +0.033 [−0.011, +0.075]（證據不足）；Logistic Regression +0.008 與 −0.004；10 個任務中 4 正 6 負。判讀方式記在預先約定的更動紀錄 2。
    - Negative Control 通過：打亂標籤後 M7 0.482 [0.453, 0.512]、M6 0.500 [0.469, 0.530]，M7 − M6 = −0.018 [−0.053, +0.017]。這個差與 ΔVision 幾乎相同，引用結論時要一起寫。
    - Visual Swap：把 M7 的當下影像換成同場景另一次試驗的影像，次要時點 AUROC 掉 0.118 [−0.163, −0.073]，主時點 −0.021 [−0.053, +0.012]。M7 在次要時點確實用到當下影像，但沒有因此勝過 M6。
    - 成本：每 25 次呼叫，M4 4.0 ms、M6 14.1 ms、M7 233.7 ms（RTX 3090），幾乎都是影像編碼。
    - 沒有任何 M 組別在同場景內高於不需訓練的 STAC-Single（0.607）。
    - 文件：`docs/experiments/03_rq3/results.md`。
  - **W6（Positive Control）通過**：影像特徵的線性 Probe 判斷「物體被抬高 2 cm」，AUROC 0.995 [0.993, 0.996]（門檻 0.80）。在同任務、同呼叫序的分層內是 0.964 [0.956, 0.970]，所以不是靠時間捷徑；標籤前後平移時，不平移的吻合度最高，影像與狀態在時間上對齊。
    - 驗證抓到的問題：原本寫「辨識力主要來自影像」不成立。非線性的 Proprioception Probe 在分層內就有 0.957，影像只多 +0.007 [0.002, 0.012]（探索性）。就「物體是否被拿起」而言，影像與 Proprioception 的資訊大幅重疊。文件已更正。
    - 文件：`docs/experiments/04_controls/positive_control.md`。
  - **RQ2 文件修正**：13 個重複四捨五入的數字、兩處標示、一句措辭；新增各任務與各 seed 的 ΔFusion 表（三個 seed 都是負的；任務 6 負 3 正 1 零）。主要數字不變。
  - 接著：代表案例圖、報告與海報更新、最終稽核。
- 2026-12-16 04:00：全部工作完成。
  - **結果總覽**：`docs/experiments/README.md`（每個 RQ 的結論、各項檢查的狀態、提案各項交付內容的位置、與提案的差異）。
  - **報告**（`docs/report.pdf`，9 頁，正文到第 8 頁）：新增第 7 節「Do Other Signals Complement the Action Stream?」，含一張表與一張摘要圖；摘要、貢獻、限制、結論與建議事項同步更新。數字換算成報告慣用的 AUROC × 100。
  - **海報**（`docs/poster.pdf`）：新增第 7 區塊、第五個數字方塊、第四條建議。為了放得下，內文由 27 pt 縮為 23 pt，原有圖表縮小，原有數字都保留。
  - **代表案例**（`docs/experiments/02_rq2/cases.md`）：missed grasp、dropped object、stalled motion 各取四種重疊情形，共 12 對。依規則標籤，有事件步數的配對中 77.5% 的失敗事件發生在前 13 次呼叫之後；到第 25 次呼叫之後仍未發生的是 28.7%。這些比例是結果已知後加的描述，事件時間沒有人工驗證。因頁數與版面，案例圖沒有放進報告與海報，報告改為引用該文件。
  - **最終稽核**（`docs/experiments/05_audit/w4_final.md`）：兩個主要差值與打亂標籤的對照由 server 上的原始分數重算，與結果檔差距小於 1e-6；報告、海報、README 與各文件中所有新增或更動的數字都對過結果檔；原有內容的數字沒有變動或消失。列出的小問題已修正（AI 協助聲明補上「Robustness 的一種讀法是結果之後才記錄」、兩處「沒有 M 組別高於 STAC-Single」限定在主時點、案例文件補上「依規則標籤」）。
  - **作者**：報告與海報以中文原名列出三位組員（字型子集放在各自的 `fonts/`，不依賴系統字型）。英文拼法確定後改一個 macro 即可。
  - **待決定**：(1) 作者英文拼法；(2) 課程的頁數限制（目前照 CVPR 慣例：正文 8 頁，參考文獻另計）；(3) 原始 run 目錄內有 18 個 numba 快取檔，是先前影像還原時匯入 robosuite 產生的，可重新產生、未刪除；`env.sh` 已改為把這類快取寫到 `work/`。
- 2026-12-16 21:55：第二階段開始。
  - 依組內 12/16 修訂的交件計畫，新增兩批分析與一項選做。計畫寫在 `docs/plan/PLAN_1223.md`，樣本、比較與判讀規則寫在 `docs/plan/PREREGISTRATION_ADDENDUM.md`，兩者都在任何新數字產生之前提交。
  - 這些分析是看過 M4、M6、M7 的同場景結果之後才提出的，全部標示為探索性；原本的兩個主要比較與結論不變。
  - 第二批的一個補充決定：兩支（重複初始畫面、提供當前畫面）的損失用在每一次呼叫，而不是只用在最後一次，理由寫在追加約定 B3；照字面的版本一併訓練並報告。
  - 作者：報告與海報維持中文姓名（已確認）。
- 2026-12-16 22:20：第二階段第一步完成，三項都經另一個 agent 用自己的程式重算，沒有重大問題。
  - **X1（第一批，探索性）**：只重新切分既有的測試分數，沒有訓練新模型。重現檢查通過（1,190／188 與 815／151 完全相同，六個 AUROC 與結果檔的差在 1e-15 以內）。以下是 LSTM、三個 seed 平均、95% CI。
    - 初始影像（M6 − M4）：同場景 c = 13 為 +0.001 [−0.032, +0.033]，c = 25 為 −0.064 [−0.106, −0.021]。跨場景更低：c = 13 為 −0.070 [−0.123, −0.016]，c = 25 為 −0.108 [−0.163, −0.052]。沒有任何一格支持「第一張影像有幫助」。
    - 持續更新（M7 − M6）：只有 c = 25 的跨場景（+0.053 [+0.018, +0.094]）與同任務（+0.052 [+0.018, +0.091]）下界大於 0。同場景仍無法區分（c = 25：+0.033 [−0.011, +0.075]）。
    - 視覺總增益（M7 − M4）：沒有任何一格高於 0；跨場景在兩個時點都低於 0。
    - D（跨場景減同場景的 M6 − M4）：c = 13 為 −0.071 [−0.133, −0.010]，c = 25 為 −0.044 [−0.111, +0.021]。沒有「明確為正」，方向與原本的猜想相反。
    - 初始風險檢查：只用出發前的資訊預測最終成敗時，加入 V₀ 讓測試 Log Loss 變差（+0.034 [+0.017, +0.051]）。
    - 中段基準：c = 25 時 M6 的模型多在第 1 到 3 個 epoch 就停止改善，M4 的中位數是第 8 個；M6 在三個 seed、五折中的四折都低於 M4。Logistic Regression 沒有這個落差，所有對應的差值區間都包含 0。這是描述，不是因果主張。
    - 文件：`docs/experiments/06_pairing/results.md`、`reproduction_checks.md`；圖 `complementarity/figures/06_pairing/fig_pairing.png`。
  - **X2a（第二批準備）**：時間順序查核通過，第 t 次呼叫的影像、Proprioception 與 Action Chunk 都是當下已知的資訊。One-Update 監控器 U 的程式與自我測試完成；兩支都給初始畫面時分數完全相同（差 0）。驗證的 agent 另外用自己寫的 LSTM 前向計算對過（差 1.4e-7 以內），並用 11 種刻意改錯的程式確認自我測試會失敗。這一步沒有計算任何測試場景的結果。試跑每個模型約 3 秒，全部 300 個模型推估 0.25 個 GPU 小時，依約定全部執行。文件：`docs/experiments/07_one_update/alignment_and_controls.md`。
  - **X3（π0.5 盤點）**：1,500 筆、500 個場景各 3 次重複，失敗 141 筆。對齊後主時點有 158 對、79 個場景，20 筆試跑的影像完全重現，欄位齊全，推估 3.5 到 4.5 小時。四個條件都成立，依約定做 π0.5 重現。執行細節在訓練任何 π0.5 監控器之前寫進追加約定的更動紀錄 2。文件：`docs/experiments/08_second_policy/inventory.md`。
  - 接著：X2b（完整訓練、ΔUpdate 與對照）與 π0.5 的影像還原、特徵、資料集平行進行；X2b 通過查核後才訓練 π0.5 的 M4、M6、M7。
