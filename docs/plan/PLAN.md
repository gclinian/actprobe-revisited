# 執行計畫：Detector Complementarity

依據期末研究提案「Investigating Multimodal Complementarity in Robot Failure Detection」（2026-12-13）。本文件把提案轉成可以執行的工作項目。判讀規則另見 [`PREREGISTRATION.md`](PREREGISTRATION.md)，進度見 [`../progress/STATUS.md`](../progress/STATUS.md)。

## 1. 起點：資料盤點（2026-12-15）

提案寫「私有的逐筆分數與 RGB 尚待核對」。盤點結果如下。

| 提案需要的東西 | 現況 | 對計畫的影響 |
|---|---|---|
| STAC-Single、ActProbe、SAFE-LSTM 的逐筆分數 | 有。3,000 筆 LIBERO-10 episode 每次 Policy Call 的分數都有快取，學習式模型有三個 seed | RQ2 可以直接開始，不必從 checkpoint 重建測試分數 |
| 各折模型的 checkpoint | 有 | Score Fusion 的校準分數（驗證部分）要從 checkpoint 重算 |
| Action Chunks、Proprioception | 有，每次呼叫都記錄 | M1、M2、M4 不需要等影像 |
| RGB 影像 | 沒有。Episode 檔只存 simulator state（每個 env step）與場景的 model XML | 必須由 simulator state 還原影像，先做 50 個場景的檢查 |
| SmolVLA 內部特徵 | 有（影像與語言的 prefix 向量） | 只用於 RQ1 的 SAFE Probe；RQ3 的影像特徵另外用獨立的編碼器抽取 |

結論：提案的三條備案中，落在「只有 sim_state，使用原相機與模擬器設定還原影像」這一條。

## 2. 工作項目

```
W0 基礎：配對與 bootstrap 程式、重現 RQ1 ──┬─► W3 RQ2 錯誤重疊、Oracle、Score Fusion ──┐
W1 校準分數：從 checkpoint 重算驗證部分 ───┘                                           │
W0 ─────────────────────────────────────────► W5a RQ3 訓練流程與 M1、M2、M4 ──┐       ├─► W7 獨立稽核 ─► W8 報告與海報
W2a 影像還原試跑（50 個場景）─► W2b 全量還原 ─► W4 影像特徵 ─┬─► W5b M3、M5、M6、M7 ─┘       │
                                                          └─► W6 Positive Control ──────────┘
```

| 編號 | 工作 | 產出 | 需要 GPU | 通過條件 |
|---|---|---|---|---|
| W0 | 共用的配對、bootstrap、資料讀取程式；重算 RQ1 的 Same-scene 表 | `complementarity/src/comp/`、重現報告 | 否 | 配對數完全相同，AUROC 與區間差不超過 0.001 |
| W1 | 各折 ActProbe、SAFE-LSTM 模型在驗證部分的分數 | 校準分數表 | 否（CPU 即可） | 測試折分數與既有快取一致 |
| W2a | 影像還原程式與對齊檢查，50 個場景 | 對齊報告、抽查圖、每秒張數 | 是 | 末端位置與夾爪對上記錄值；重播畫面對上還原畫面 |
| W2b | L10 全部 3,000 筆 episode、每筆最多前 25 次呼叫、兩個相機 | 影像檔（不進 git） | 是 | 筆數齊全，無錯誤 |
| W4 | Frozen 影像編碼器抽特徵並快取 | 特徵檔（不進 git） | 是 | 筆數齊全 |
| W3 | RQ2：錯誤重疊表、跨 seed 雜訊基準、Oracle 與重排對照、Score Fusion 與 ΔFusion | 表格、圖、說明文件 | 否 | 依預先約定 |
| W5a | RQ3 訓練與評估流程；先跑不需影像的 M1、M2、M4 | 程式、初步結果 | 是 | 流程可重複執行 |
| W5b | M3、M5、M6、M7、Logistic Regression 版本、Negative Control、Visual Swap、延遲 | ΔVision 與各項對照 | 是 | 依預先約定 |
| W6 | Positive Control：影像特徵能否判斷物體被拿起 | 報告與抽查圖 | 否 | AUROC ≥ 0.80 |
| W7 | 由另一組 agent 用自己的程式重新推導每個要寫進報告的數字 | 稽核表 | 否 | 不一致處全部解決 |
| W8 | 代表案例、更新 `docs/report`、`docs/poster`、README | PDF 與原始檔 | 否 | 可編譯，數字與稽核表一致 |

提案分工中的 A、B、C 三個角色，在這次執行中由 agent 擔任；每個工作項目的結果文件都寫在 `docs/experiments/` 下，方便組員檢查。

## 3. 執行方式

- **平行度**：W0、W1、W2a 同時開始，另同時確認影像編碼器與 LaTeX 工具可用。之後 W3、W5a 與 W2b→W4 平行。
- **決策點**：每一階段結束後檢查通過條件，再決定下一階段。未通過就停在該處排查，不往下解讀。
- **GPU 派工**：每次啟動 GPU 工作前，先列出所有 server 每張 GPU 的記憶體、使用率與 CPU 負載，派到最空的一張；已知故障的那張 GPU 永遠排除。工具：`complementarity/tools/gpu_status.sh`。
- **長時間工作**：一律在 server 上的 tmux session 執行，輸出寫入 log，可中斷後續跑。
- **共用機器的禮節**：使用 `nice`，CPU worker 數不超過閒置核心的一半，不佔用別人正在用的 GPU。
- **原始資料唯讀**：RQ1 的 run 目錄只讀不寫，所有新的快取、log、輸出都放在 `complementarity/work/`（不進 git）。
- **同步**：程式與文件在本機 commit、push 到 GitHub，server 上的 checkout 只做 `git pull`。結果小表格由 server 複製回本機再 commit。工具：`complementarity/tools/sync.sh`、`fetch_results.sh`。
- **公開 repo 的界線**：不提交主機名稱、絕對路徑、帳號、資料檔與模型檔。提交前自動檢查。

## 4. 目錄

```
docs/plan/            本計畫與預先約定
docs/progress/        進度看板
docs/experiments/     各工作項目的結果說明（00_foundation、01_rendering、02_rq2、03_rq3、04_controls、05_audit）
docs/report/, docs/poster/   報告與海報
complementarity/      程式（src/comp、scripts、tools）、小型結果表（results/）、圖（figures/）
complementarity/work/ 影像、特徵、checkpoint、log（只在 server 上，不進 git）
```

## 5. 時程

| 日期 | 目標 |
|---|---|
| 12/15–16 | W0、W1、W2a 完成並通過檢查；W2b 全量還原啟動；W3 完成 |
| 12/16–17 | W4、W6、W5a 完成；W5b 啟動 |
| 12/17–18 | W5b 完成；W7 稽核 |
| 12/19 | 凍結實驗 |
| 12/20–22 | W8 報告與海報、交叉審閱 |
| 12/23 | 繳交 |

實際執行會盡量提前，進度以 `docs/progress/STATUS.md` 為準。

## 6. 備案（沿用提案）

- 時間不足：先保留 RQ2 的配對分析與融合比較，以及 RQ3 的 M6、M7 和必要檢查。
- 影像無法可靠還原（W2a 未通過）：RQ3 明列為未完成，不下結論。
- 校準分數無法重建：RQ2 的融合改用預先約定中的替代作法，並標示為偏離。
- 影像編碼器無法取得指定權重：改用預先約定中的替代模型，並標示為偏離。

## 7. 最終交付

可重現的配對清單與分組程式、監控器錯誤重疊表、融合前後差值、視覺增益與推論延遲，以及抓取落空、物體掉落、動作停滯等代表案例；更新後的報告與海報。
