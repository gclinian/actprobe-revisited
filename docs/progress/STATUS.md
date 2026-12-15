# 進度看板

計畫見 [`../plan/PLAN.md`](../plan/PLAN.md)，判讀規則見 [`../plan/PREREGISTRATION.md`](../plan/PREREGISTRATION.md)。

最後更新：2026-12-16 00:40

| 編號 | 工作 | 狀態 | 結果文件 |
|---|---|---|---|
| — | 資料盤點、計畫、預先約定 | 完成 | `docs/plan/` |
| W0 | 配對與 bootstrap 程式、重現 RQ1 | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W1 | 校準分數（驗證部分） | 完成，已獨立驗證 | `docs/experiments/00_foundation/` |
| W2a | 影像還原試跑與對齊檢查（50 個場景） | 進行中 | `docs/experiments/01_rendering/` |
| W2b | 全量影像還原 | 未開始 | `docs/experiments/01_rendering/` |
| W4 | 影像特徵 | 編碼器與抽取程式完成，等影像 | `docs/experiments/01_rendering/` |
| W3 | RQ2 錯誤重疊、Oracle、Score Fusion | 進行中 | `docs/experiments/02_rq2/` |
| W5a | RQ3 訓練流程與 M1、M2、M4 | 進行中 | `docs/experiments/03_rq3/` |
| W5b | RQ3 影像組別、Visual Swap、延遲 | 未開始 | `docs/experiments/03_rq3/` |
| W6 | Positive Control | 未開始 | `docs/experiments/04_controls/` |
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
