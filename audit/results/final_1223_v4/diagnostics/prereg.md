# V4 診斷：執行前的設定與版本

- 寫定時間：2026-12-20 15:43（台北時間），早於本資料夾任何結果檔。
- 基準版本：commit `174974c`（V4 定稿）。V4 定稿的報告與海報存於 `docs/archive/report_v4_174974c.pdf`、`docs/archive/poster_v4_174974c.pdf`（與該 commit 的 `docs/report.pdf`、`docs/poster.pdf` 逐位元相同）。
- 計畫：[`docs/plan/PLAN_1223_V4_DIAG.md`](../../../../docs/plan/PLAN_1223_V4_DIAG.md)。定義、次數的鎖定規則、停止規則與描述用詞都寫在該文件，之後只在它的第 8 節附加有時間的紀錄。
- 原 V4 的判定（G(Hybrid)、I、Δ7 暫不判定）不因本資料夾的任何結果而改變。

## 事先固定的設定

| 項目 | 值 |
|---|---|
| 配對（E1 的診斷） | `comp.pairs.build_pairs(25)`：815 對、151 個場景、10 個任務 |
| 重抽 | `comp.pairs.boot_weights()`（seed 20261118，各任務內以場景為單位，2,000 次），95% percentile |
| 每對的計分 | 失敗端分數 > 成功端 + 1e-6 計 1，差 ≤ 1e-6 計 0.5，其餘 0；先對 seed 平均 |
| 聚合方式 | max（原指標）、last（call 24）、mean（call 0..24）、last5（call 20..24） |
| 置換 replicate 的亂數 | r ≥ 1：`np.random.default_rng([20261224, r, fold, seed])`；r = 0：原本的 `[20261220, fold, seed]` |
| 置換 replicate 的其他設定 | 與 E1 相同（λ = 0.5、每步 16 對、配對抽樣種子 20261222、四格設定、validation BCE 選模、c = 25） |
| 置換 replicate 的裝置 | server B 的 RTX 3090（index 1），4 個 worker |
| 次數 N | 量到 r = 0 的實際時間 T 之後依計畫第 4.2 節的表鎖定（50、20、10 或子集） |
| 置換 replicate 的期限 | 2026-12-21 08:00；屆時用已完整完成的 r = 1..k |
| Visual Swap 分解的重抽 | 補充文件附錄的程式：seed 20261217，原 73 個場景內依任務重抽 2,000 次；另以本專案正式的重抽作靈敏度 |
| ReAP 其餘四折的置換 | 只在計畫第 5.3 節的三個條件都成立時才做 |

## 此時已知的數字

只有 V4 定稿的結果，以及補充文件給的：Visual Swap 分解的表（A +22.61、B +11.00、C +9.26、被排除 +43.37、B − A = −11.61 [−18.56, −5.66]、C − B = −1.74 [−4.34, +0.64]）與原置換控制三個 seed 各自的 I（−5.46、−7.24、−8.34）。
