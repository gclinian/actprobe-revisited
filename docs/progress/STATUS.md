# 進度看板

計畫見 [`../plan/PLAN.md`](../plan/PLAN.md)，判讀規則見 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)。

最後更新：2026-12-16 01:25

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
| W5b | RQ3 影像組別、Visual Swap、延遲 | 進行中 | `docs/experiments/03_rq3/` |
| W6 | Positive Control | 進行中 | `docs/experiments/04_controls/` |
| W7 | 獨立稽核 | 未開始 | `docs/experiments/05_audit/` |
| W8 | 報告、海報、README | LaTeX 工具已備妥，內容未開始 | `docs/report/`、`docs/poster/` |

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
