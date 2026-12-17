# v3 補充分析（第 10 節）：進度相近配對、B 的進度檢查、A 的動作量分數、可排除的效果量

**地位：not pre-specified；在看過 v3 結果之後才提出；只作描述；不改變任何已寫定的判讀。** 規則寫在 [`PLAN_1223_V3.md`](../../plan/PLAN_1223_V3.md) 第 10 節（2026-12-18 00:41 寫定，早於本節任何數字）。第 4–7 節的判讀、B 的「機制暫不判定」、A 唯一的主要對比 K = R(M7) − R(M4) 都不變。加影像在實際使用時是否更好，唯一的回答仍是自然輸入的 M7 − M4；(a)–(d) 都不能取代它。

- 執行：2026-12-18 00:52–01:01（台北時間；單元測試、`--small` 試跑、完整計算），一台 server，只用 CPU（沒有可見的 GPU）；單元測試之後的完整計算約 2 秒。沒有訓練、沒有 rollout、沒有讀影像、沒有推論：只用已存的分數、本體狀態（Proprioception）與已存的 B 分數檔。
- 程式（都是新檔，既有程式沒有修改）：[`comp/v3_progress.py`](../../../complementarity/src/comp/v3_progress.py)（定義與純函式）、[`v3_progress.py`](../../../complementarity/scripts/v3_progress.py)（一個指令寫出全部結果檔）、[`v3_progress_tests.py`](../../../complementarity/scripts/v3_progress_tests.py)（單元測試）。結果最初由 commit `dde1f60` 的程式產生；現在的結果檔由 commit `b13d064` 的程式重跑產生（只改了表的兩種描述欄，數值不變，見文末）。
- 結果檔：[`audit/results/final_1223_v3/progress/`](../../../audit/results/final_1223_v3/progress/)，下文簡稱 `progress/`。正式結果表是 `progress/progress_table.csv`（欄位與 `main_table.csv` 相同，id 一律以 `PG-` 開頭）；本文的每個數字都是那張表的一列，id 寫在數字旁邊。檢查紀錄在 `progress/checks.md`，版本、輸入檔雜湊與偏離紀錄在 `progress/manifest.json`。
- 數字格式：points（0–1 的值 × 100）與 95% percentile CI。AUROC 對 0.5 判讀，差值對 0 判讀，用第 10.2 節的用詞：下界高於參考值寫「高於」，上界低於參考值寫「低於」，其餘寫「無法區分」（不寫成「相同」）。

**共用定義（第 10.2 節）。** 動作量 m_path = 第 0 到 c − 1 次呼叫之間末端位置（本體狀態前 3 維）逐次移動距離的和；m_last5 = 最後五個間隔的和。動作量分數 = −m（動得少，風險高；同分容差 0）。σ = 同任務、場景不在該場景測試折、屬於 E、在 c 合格的所有執行的 m 的樣本標準差。動作量差 g = |m(i) − m(j)| ÷ σ。NEAR = g_path 不大於全部同場景配對 g_path 的中位數；NEAR3 = 不大於 1/3 分位數；NEAR-L5 = 改用 m_last5 的中位數；FAR = 不屬於 NEAR。門檻只在原始樣本上算一次，所以區間只描述「這個固定的子集」，不含門檻本身的不確定性。區間：2,000 次在任務內以場景為單位的重抽（seed 20261118，與先前所有數字相同的抽樣），子集統計量 = 子集內配對值以場景抽中次數加權的平均。

## 1. (b) 進度相近配對

**問題。** 同場景內的辨識力，在動作量相近的配對上還剩多少？

**母體。** 第一階段的同場景配對（`comp.pairs.build_pairs(c)`）。c = 25 是重點，c = 13 用同樣的程序完整列出。分數：M4、M6、M7（3 個 training seed 的 OOF 分數，容差 1e-6）、STAC-Single（容差 0）、SAFE-LSTM、ActProbe（running max，seed 0–2，容差 1e-6）、動作量分數 −m_path 與 −m_last5（容差 0）。沒有任何分數缺配對，沒有刪列。所有子集在每一次重抽都有權重，剔除的重抽是 0 次。

**c = 25 的結果**（AUROC，points [95% CI]；NEAR − ALL 是同一組重抽上的差）：

| 分數 | ALL | NEAR | FAR | NEAR3 | NEAR-L5 | NEAR − ALL |
|---|---|---|---|---|---|---|
| M4 | 69.6 [64.9, 74.0] `PG-b-c25-M4-ALL` | 56.5 [51.0, 62.0] `PG-b-c25-M4-NEAR` | 82.7 [76.8, 87.7] `PG-b-c25-M4-FAR` | 56.2 [50.2, 62.4] `PG-b-c25-M4-NEAR3` | 56.5 [51.3, 61.6] `PG-b-c25-M4-NEARL5` | −13.1 [−17.6, −8.8] `PG-b-c25-M4-NEARmALL` |
| M6 | 63.1 [58.8, 67.6] `PG-b-c25-M6-ALL` | 52.0 [46.5, 57.6] `PG-b-c25-M6-NEAR` | 74.3 [68.2, 79.7] `PG-b-c25-M6-FAR` | 52.7 [46.0, 59.0] `PG-b-c25-M6-NEAR3` | 53.0 [47.5, 58.7] `PG-b-c25-M6-NEARL5` | −11.1 [−15.6, −6.9] `PG-b-c25-M6-NEARmALL` |
| M7 | 66.4 [61.6, 71.0] `PG-b-c25-M7-ALL` | 54.0 [48.1, 59.9] `PG-b-c25-M7-NEAR` | 78.9 [72.6, 84.4] `PG-b-c25-M7-FAR` | 52.7 [45.8, 59.2] `PG-b-c25-M7-NEAR3` | 56.9 [50.8, 62.7] `PG-b-c25-M7-NEARL5` | −12.4 [−17.0, −7.9] `PG-b-c25-M7-NEARmALL` |
| STAC-Single | 75.5 [70.8, 80.0] `PG-b-c25-STAC-ALL` | 60.5 [54.1, 67.3] `PG-b-c25-STAC-NEAR` | 90.4 [86.3, 94.2] `PG-b-c25-STAC-FAR` | 57.0 [49.2, 64.9] `PG-b-c25-STAC-NEAR3` | 61.0 [54.8, 67.5] `PG-b-c25-STAC-NEARL5` | −14.9 [−19.3, −10.7] `PG-b-c25-STAC-NEARmALL` |
| SAFE-LSTM | 69.4 [64.9, 73.5] `PG-b-c25-SAFE-ALL` | 58.5 [53.6, 63.7] `PG-b-c25-SAFE-NEAR` | 80.2 [75.0, 85.0] `PG-b-c25-SAFE-FAR` | 56.8 [52.0, 61.6] `PG-b-c25-SAFE-NEAR3` | 62.1 [57.0, 67.0] `PG-b-c25-SAFE-NEARL5` | −10.8 [−14.4, −7.3] `PG-b-c25-SAFE-NEARmALL` |
| ActProbe | 74.0 [70.1, 77.7] `PG-b-c25-ACTPROBE-ALL` | 59.1 [54.7, 63.6] `PG-b-c25-ACTPROBE-NEAR` | 88.9 [85.0, 92.5] `PG-b-c25-ACTPROBE-FAR` | 57.5 [52.4, 62.5] `PG-b-c25-ACTPROBE-NEAR3` | 60.3 [56.2, 64.6] `PG-b-c25-ACTPROBE-NEARL5` | −14.9 [−18.4, −11.5] `PG-b-c25-ACTPROBE-NEARmALL` |
| 動作量 −m_path | 71.3 [66.0, 76.5] `PG-b-c25-MOTION-ALL` | 53.7 [47.3, 60.5] `PG-b-c25-MOTION-NEAR` | 88.9 [83.6, 93.5] `PG-b-c25-MOTION-FAR` | 50.0 [42.9, 57.0] `PG-b-c25-MOTION-NEAR3` | 53.4 [46.7, 60.0] `PG-b-c25-MOTION-NEARL5` | −17.6 [−22.0, −13.3] `PG-b-c25-MOTION-NEARmALL` |
| 動作量 −m_last5 | 73.4 [68.3, 78.4] `PG-b-c25-MOTIONL5-ALL` | 64.7 [58.6, 71.1] `PG-b-c25-MOTIONL5-NEAR` | 82.1 [75.2, 88.1] `PG-b-c25-MOTIONL5-FAR` | 62.9 [55.9, 70.0] `PG-b-c25-MOTIONL5-NEAR3` | 60.3 [54.3, 66.5] `PG-b-c25-MOTIONL5-NEARL5` | −8.7 [−12.9, −4.4] `PG-b-c25-MOTIONL5-NEARmALL` |

| 集合 | 配對 | 場景 | 任務 |
|---|---|---|---|
| ALL | 815 `PG-b-c25-ALL-NPAIRS` | 151 `PG-b-c25-ALL-NSCENES` | 10 `PG-b-c25-ALL-NTASKS` |
| NEAR | 408 `PG-b-c25-NEAR-NPAIRS` | 110 `PG-b-c25-NEAR-NSCENES` | 10 `PG-b-c25-NEAR-NTASKS` |
| FAR | 407 `PG-b-c25-FAR-NPAIRS` | 103 `PG-b-c25-FAR-NSCENES` | 9 `PG-b-c25-FAR-NTASKS` |
| NEAR3 | 272 `PG-b-c25-NEAR3-NPAIRS` | 93 `PG-b-c25-NEAR3-NSCENES` | 10 `PG-b-c25-NEAR3-NTASKS` |
| NEARL5 | 408 `PG-b-c25-NEARL5-NPAIRS` | 111 `PG-b-c25-NEARL5-NSCENES` | 10 `PG-b-c25-NEARL5-NTASKS` |

| 比較 | ALL | NEAR |
|---|---|---|
| M7 − M4 | −3.1 [−7.7, +1.3] `PG-b-c25-ALL-M7mM4` | −2.5 [−9.6, +4.2] `PG-b-c25-NEAR-M7mM4` |
| M7 − M6 | +3.3 [−1.1, +7.5] `PG-b-c25-ALL-M7mM6` | +2.0 [−5.0, +8.4] `PG-b-c25-NEAR-M7mM6` |
| M6 − M4 | −6.4 [−10.6, −2.1] `PG-b-c25-ALL-M6mM4` | −4.4 [−10.6, +2.0] `PG-b-c25-NEAR-M6mM4` |

**c = 13 的結果**（只並列，不參與判讀）：

| 分數 | ALL | NEAR | FAR | NEAR3 | NEAR-L5 | NEAR − ALL |
|---|---|---|---|---|---|---|
| M4 | 58.8 [54.9, 62.6] `PG-b-c13-M4-ALL` | 54.3 [49.8, 58.5] `PG-b-c13-M4-NEAR` | 63.3 [57.5, 68.8] `PG-b-c13-M4-FAR` | 57.3 [51.7, 62.5] `PG-b-c13-M4-NEAR3` | 52.8 [48.1, 57.4] `PG-b-c13-M4-NEARL5` | −4.5 [−7.9, −1.2] `PG-b-c13-M4-NEARmALL` |
| M6 | 58.9 [54.9, 62.7] `PG-b-c13-M6-ALL` | 56.4 [51.4, 61.3] `PG-b-c13-M6-NEAR` | 61.4 [55.8, 66.6] `PG-b-c13-M6-FAR` | 59.7 [54.0, 65.3] `PG-b-c13-M6-NEAR3` | 57.4 [52.1, 62.3] `PG-b-c13-M6-NEARL5` | −2.5 [−6.0, +1.1] `PG-b-c13-M6-NEARmALL` |
| M7 | 57.1 [53.2, 61.0] `PG-b-c13-M7-ALL` | 53.9 [49.3, 58.4] `PG-b-c13-M7-NEAR` | 60.2 [54.4, 65.7] `PG-b-c13-M7-FAR` | 54.9 [49.5, 60.2] `PG-b-c13-M7-NEAR3` | 53.0 [48.4, 57.5] `PG-b-c13-M7-NEARL5` | −3.1 [−6.6, +0.1] `PG-b-c13-M7-NEARmALL` |
| STAC-Single | 60.7 [56.1, 65.0] `PG-b-c13-STAC-ALL` | 53.4 [47.6, 59.1] `PG-b-c13-STAC-NEAR` | 67.9 [61.6, 74.2] `PG-b-c13-STAC-FAR` | 56.2 [49.9, 62.5] `PG-b-c13-STAC-NEAR3` | 52.6 [46.8, 58.0] `PG-b-c13-STAC-NEARL5` | −7.2 [−11.4, −3.1] `PG-b-c13-STAC-NEARmALL` |
| SAFE-LSTM | 57.8 [54.0, 61.5] `PG-b-c13-SAFE-ALL` | 51.7 [47.6, 55.6] `PG-b-c13-SAFE-NEAR` | 63.9 [58.4, 69.1] `PG-b-c13-SAFE-FAR` | 51.3 [46.1, 56.3] `PG-b-c13-SAFE-NEAR3` | 50.4 [46.4, 54.0] `PG-b-c13-SAFE-NEARL5` | −6.1 [−9.2, −3.0] `PG-b-c13-SAFE-NEARmALL` |
| ActProbe | 59.2 [55.3, 63.0] `PG-b-c13-ACTPROBE-ALL` | 50.5 [45.9, 55.0] `PG-b-c13-ACTPROBE-NEAR` | 67.9 [62.6, 73.1] `PG-b-c13-ACTPROBE-FAR` | 49.9 [44.5, 55.1] `PG-b-c13-ACTPROBE-NEAR3` | 49.9 [45.2, 54.2] `PG-b-c13-ACTPROBE-NEARL5` | −8.7 [−12.4, −5.3] `PG-b-c13-ACTPROBE-NEARmALL` |
| 動作量 −m_path | 55.9 [51.0, 60.6] `PG-b-c13-MOTION-ALL` | 46.7 [41.5, 52.0] `PG-b-c13-MOTION-NEAR` | 65.0 [58.1, 71.6] `PG-b-c13-MOTION-FAR` | 48.4 [42.7, 54.1] `PG-b-c13-MOTION-NEAR3` | 46.2 [40.8, 51.7] `PG-b-c13-MOTION-NEARL5` | −9.2 [−13.3, −4.9] `PG-b-c13-MOTION-NEARmALL` |
| 動作量 −m_last5 | 55.7 [50.8, 60.4] `PG-b-c13-MOTIONL5-ALL` | 46.1 [41.0, 51.3] `PG-b-c13-MOTIONL5-NEAR` | 65.4 [58.6, 71.6] `PG-b-c13-MOTIONL5-FAR` | 46.6 [40.7, 53.2] `PG-b-c13-MOTIONL5-NEAR3` | 45.7 [40.8, 50.8] `PG-b-c13-MOTIONL5-NEARL5` | −9.7 [−13.9, −5.5] `PG-b-c13-MOTIONL5-NEARmALL` |

| 集合 | 配對 | 場景 | 任務 |
|---|---|---|---|
| ALL | 1,190 `PG-b-c13-ALL-NPAIRS` | 188 `PG-b-c13-ALL-NSCENES` | 10 `PG-b-c13-ALL-NTASKS` |
| NEAR | 595 `PG-b-c13-NEAR-NPAIRS` | 149 `PG-b-c13-NEAR-NSCENES` | 10 `PG-b-c13-NEAR-NTASKS` |
| FAR | 595 `PG-b-c13-FAR-NPAIRS` | 145 `PG-b-c13-FAR-NSCENES` | 10 `PG-b-c13-FAR-NTASKS` |
| NEAR3 | 397 `PG-b-c13-NEAR3-NPAIRS` | 126 `PG-b-c13-NEAR3-NSCENES` | 10 `PG-b-c13-NEAR3-NTASKS` |
| NEARL5 | 595 `PG-b-c13-NEARL5-NPAIRS` | 149 `PG-b-c13-NEARL5-NSCENES` | 10 `PG-b-c13-NEARL5-NTASKS` |

| 比較 | ALL | NEAR |
|---|---|---|
| M7 − M4 | −1.7 [−5.4, +2.1] `PG-b-c13-ALL-M7mM4` | −0.4 [−5.0, +4.7] `PG-b-c13-NEAR-M7mM4` |
| M7 − M6 | −1.9 [−5.8, +1.9] `PG-b-c13-ALL-M7mM6` | −2.5 [−7.3, +2.7] `PG-b-c13-NEAR-M7mM6` |
| M6 − M4 | +0.1 [−3.2, +3.3] `PG-b-c13-ALL-M6mM4` | +2.2 [−2.2, +6.7] `PG-b-c13-NEAR-M6mM4` |

每個任務在各集合的配對數與場景數見 `progress/progress_matched.csv`（row_type = task_count）與 `progress/checks.md` 第 4 節；NEAR 的任務組成與 ALL 不同（例如 c = 25 的 FAR 只有 9 個任務 `PG-b-c25-FAR-NTASKS`）。

**讀法（第 10.3 節的步驟 0–7，以 c = 25 為準，依序機械套用；全部只作描述）。**

- **步驟 0**（−m_path 在 NEAR 上的下界 > 0.5？）：不成立。−m_path 在 NEAR 上是 53.7 [47.3, 60.5] `PG-b-c25-MOTION-NEAR`，下界不大於 50。所以 NEAR 的句子不需要加註。動作量分數在 NEAR 上無法與隨機區分，這只是檢查，不是發現。（敏感度分數 −m_last5 在 NEAR 上是 64.7 [58.6, 71.1] `PG-b-c25-MOTIONL5-NEAR`；步驟 0 只看 −m_path，這裡只列出。）
- **M4**：步驟 1。M4 在進度相近配對上仍高於隨機：NEAR 56.5 [51.0, 62.0] `PG-b-c25-M4-NEAR`；並列 ALL 69.6 [64.9, 74.0] `PG-b-c25-M4-ALL` 與 NEAR − ALL −13.1 [−17.6, −8.8] `PG-b-c25-M4-NEARmALL`。步驟 4 成立：M4 在 NEAR 上的值低於 ALL。步驟 7 不成立（NEAR、NEAR3、NEAR-L5 的分類相同）。
- **M6**：步驟 3。M6 在進度相近配對上無法與隨機區分：NEAR 52.0 [46.5, 57.6] `PG-b-c25-M6-NEAR`。步驟 4 成立：M6 在 NEAR 上的值低於 ALL（NEAR − ALL −11.1 [−15.6, −6.9] `PG-b-c25-M6-NEARmALL`）。步驟 7 不成立。
- **M7**：步驟 3。M7 在進度相近配對上無法與隨機區分：NEAR 54.0 [48.1, 59.9] `PG-b-c25-M7-NEAR`。步驟 4 成立：M7 在 NEAR 上的值低於 ALL（NEAR − ALL −12.4 [−17.0, −7.9] `PG-b-c25-M7-NEARmALL`）。步驟 7 成立：在其他切法下讀法不同——NEAR3 無法與隨機區分（52.7 [45.8, 59.2] `PG-b-c25-M7-NEAR3`），NEAR-L5 高於隨機（56.9 [50.8, 62.7] `PG-b-c25-M7-NEARL5`）。
- **STAC-Single**：步驟 1。STAC-Single 在進度相近配對上仍高於隨機：NEAR 60.5 [54.1, 67.3] `PG-b-c25-STAC-NEAR`；並列 ALL 75.5 [70.8, 80.0] `PG-b-c25-STAC-ALL` 與 NEAR − ALL −14.9 [−19.3, −10.7] `PG-b-c25-STAC-NEARmALL`。步驟 4 成立：它在 NEAR 上的值低於 ALL。步驟 7 成立：在其他切法下讀法不同——NEAR3 無法與隨機區分（57.0 [49.2, 64.9] `PG-b-c25-STAC-NEAR3`），NEAR-L5 高於隨機（61.0 [54.8, 67.5] `PG-b-c25-STAC-NEARL5`）。
- **SAFE-LSTM**：步驟 1。SAFE-LSTM 在進度相近配對上仍高於隨機：NEAR 58.5 [53.6, 63.7] `PG-b-c25-SAFE-NEAR`；並列 ALL 69.4 [64.9, 73.5] `PG-b-c25-SAFE-ALL` 與 NEAR − ALL −10.8 [−14.4, −7.3] `PG-b-c25-SAFE-NEARmALL`。步驟 4 成立：它在 NEAR 上的值低於 ALL。步驟 7 不成立。
- **ActProbe**：步驟 1。ActProbe 在進度相近配對上仍高於隨機：NEAR 59.1 [54.7, 63.6] `PG-b-c25-ACTPROBE-NEAR`；並列 ALL 74.0 [70.1, 77.7] `PG-b-c25-ACTPROBE-ALL` 與 NEAR − ALL −14.9 [−18.4, −11.5] `PG-b-c25-ACTPROBE-NEARmALL`。步驟 4 成立：它在 NEAR 上的值低於 ALL。步驟 7 不成立。
- **步驟 2**（上界 < 0.5）：沒有監控器符合。
- **步驟 5**（六個監控器都是步驟 3）：不成立（只有 M6、M7 是步驟 3），不加總結句。
- **步驟 6**（NEAR 上的監控器差值）：M7 − M4 −2.5 [−9.6, +4.2] `PG-b-c25-NEAR-M7mM4`、M7 − M6 +2.0 [−5.0, +8.4] `PG-b-c25-NEAR-M7mM6`、M6 − M4 −4.4 [−10.6, +2.0] `PG-b-c25-NEAR-M6mM4`，三者都無法區分。這是事後選出的子集；無法區分不表示影像無用，也不表示兩個監控器相同。

**限制（第 10.3 節）。** 「動得少」常常就是失敗的表現；在動作量相近的配對上比較，會連帶拿掉一部分真實的失敗訊號。結果只能說「在這些配對上還剩多少」，不能說監控器是錯的，也不能把進度說成失敗的原因。末端位置本來就是 M4 讀的本體狀態的一部分，不是新的資訊來源。NEAR 是依已知成敗的配對的 |Δm| 事後選出的子集，配對數約減半（c = 25：815 → 408 對，`PG-b-c25-ALL-NPAIRS`、`PG-b-c25-NEAR-NPAIRS`），任務組成也改變；全體的數字不能直接套用。區間不含 NEAR 門檻本身的不確定性。

## 2. (a) B 的進度檢查

**問題。** B 的 D = Matched − Reversed 是否隨兩段外來畫面之間的動作量差變化？

**母體。** B 的四軌跡組合 (F, S, F′, S′)：c = 25 是 1,412 個 `PG-a-c25-ALL-NQUADS`，c = 13 是 2,508 個 `PG-a-c13-ALL-NQUADS`，與 `B/coverage.csv` 的 `quads_B` 相同。分數讀 `B/swap_scores.csv.gz`（monitor = M7），不做推論。每個組合 d_q = 3 個 seed 平均的 Matched_q − Reversed_q；g_q = |m_path(F′) − m_path(S′)| ÷ σ；依該時點全部組合的 g_q 的 1/3 與 2/3 分位數分成 T1、T2、T3（分位數的值見 `progress/b_donor_progress.csv` 的 q1、q2 欄）。每一箱先在每一對 (F, S) 內平均落在這一箱的組合，再對有組合落在這一箱的配對平均。只有點估計，沒有區間。

**檢查（先於分箱）。** 合併三箱後，每一對的 Matched、Reversed 重現 `B/swap_by_pair.csv`（1,326 對，最大差 0），合併的 D 重現 `B/contrasts.csv` 的 `delta_donor_outcome`（c = 25 是 +22.6 `PG-a-c25-ALL-D`，c = 13 是 +4.6 `PG-a-c13-ALL-D`）。同樣的分箱用在 M6 時，每一箱與合併的 D 都恰好是 0（`PG-a-c25-M6-MAXABSD`、`PG-a-c13-M6-MAXABSD` 的值是 0）。

**c = 25 的結果**（D 以 points 表示；g 是標準化的動作量差）：

| 箱 | D（M7） | 平均 g | 平均 (m(S′) − m(F′)) ÷ σ | 組合 | 配對 | 場景 | 任務 |
|---|---|---|---|---|---|---|---|
| T1 | −2.4 `PG-a-c25-T1-D` | 0.08 `PG-a-c25-T1-MEANG` | 0.00 `PG-a-c25-T1-MEANSIGNED` | 473 `PG-a-c25-T1-NQUADS` | 271 `PG-a-c25-T1-NPAIRS` | 50 `PG-a-c25-T1-NSCENES` | 9 `PG-a-c25-T1-NTASKS` |
| T2 | +12.5 `PG-a-c25-T2-D` | 0.43 `PG-a-c25-T2-MEANG` | 0.15 `PG-a-c25-T2-MEANSIGNED` | 470 `PG-a-c25-T2-NQUADS` | 286 `PG-a-c25-T2-NPAIRS` | 53 `PG-a-c25-T2-NSCENES` | 9 `PG-a-c25-T2-NTASKS` |
| T3 | +56.8 `PG-a-c25-T3-D` | 1.61 `PG-a-c25-T3-MEANG` | 1.43 `PG-a-c25-T3-MEANSIGNED` | 469 `PG-a-c25-T3-NQUADS` | 227 `PG-a-c25-T3-NPAIRS` | 36 `PG-a-c25-T3-NSCENES` | 8 `PG-a-c25-T3-NTASKS` |
| 合併 | +22.6 `PG-a-c25-ALL-D` | 0.69 `PG-a-c25-ALL-MEANG` | 0.52 `PG-a-c25-ALL-MEANSIGNED` | 1,412 `PG-a-c25-ALL-NQUADS` | 510 `PG-a-c25-ALL-NPAIRS` | 73 `PG-a-c25-ALL-NSCENES` | 9 `PG-a-c25-ALL-NTASKS` |

**c = 13 的結果**（只並列）：

| 箱 | D（M7） | 平均 g | 平均 (m(S′) − m(F′)) ÷ σ | 組合 | 配對 | 場景 | 任務 |
|---|---|---|---|---|---|---|---|
| T1 | +1.9 `PG-a-c13-T1-D` | 0.04 `PG-a-c13-T1-MEANG` | 0.00 `PG-a-c13-T1-MEANSIGNED` | 836 `PG-a-c13-T1-NQUADS` | 437 `PG-a-c13-T1-NPAIRS` | 73 `PG-a-c13-T1-NSCENES` | 8 `PG-a-c13-T1-NTASKS` |
| T2 | −1.8 `PG-a-c13-T2-D` | 0.20 `PG-a-c13-T2-MEANG` | 0.00 `PG-a-c13-T2-MEANSIGNED` | 838 `PG-a-c13-T2-NQUADS` | 507 `PG-a-c13-T2-NPAIRS` | 87 `PG-a-c13-T2-NSCENES` | 9 `PG-a-c13-T2-NTASKS` |
| T3 | +11.0 `PG-a-c13-T3-D` | 1.32 `PG-a-c13-T3-MEANG` | 0.76 `PG-a-c13-T3-MEANSIGNED` | 834 `PG-a-c13-T3-NQUADS` | 392 `PG-a-c13-T3-NPAIRS` | 63 `PG-a-c13-T3-NSCENES` | 9 `PG-a-c13-T3-NTASKS` |
| 合併 | +4.6 `PG-a-c13-ALL-D` | 0.55 `PG-a-c13-ALL-MEANG` | 0.29 `PG-a-c13-ALL-MEANSIGNED` | 2,508 `PG-a-c13-ALL-NQUADS` | 816 `PG-a-c13-ALL-NPAIRS` | 106 `PG-a-c13-ALL-NSCENES` | 9 `PG-a-c13-ALL-NTASKS` |

**讀法（第 10.4 節的順序規則，以 c = 25 為準，第一個符合的為準）。**

- 第 1 列（任何一箱少於 20 個場景）：不符合（三箱各有 50、53、36 個場景：`PG-a-c25-T1-NSCENES`、`PG-a-c25-T2-NSCENES`、`PG-a-c25-T3-NSCENES`）。
- 第 2 列（三箱 D 的最大與最小相差不超過 5 points）：不符合（T1 −2.4 `PG-a-c25-T1-D`，T3 +56.8 `PG-a-c25-T3-D`）。
- **第 3 列適用**：D(T1) < D(T2) < D(T3)（−2.4、+12.5 `PG-a-c25-T2-D`、+56.8），D(T3) > 0，而且 D(T1) 不大於 D(T3) 的一半。依規則可以寫的話是：**D 在兩段外來畫面動作量差較大的組合較大。這同時符合「畫面中的進度差」與「畫面中的成敗線索」兩種解釋，這項分箱不能區分兩者。**

這一項**不改變 B 的「機制暫不判定」**，也不能用來支持或推翻第 6 節的判讀表。D 在 T1 較小，不能歸給其中任何一種解釋。

**限制（第 10.4 節）。** 這是看過 B 的結果之後才加的分析。三分箱沒有區間，每一箱的配對數也比低錯配的一半更少，檢定力更低。動作量差只是畫面中進度差的代理，不是畫面內容本身；動作量差小的兩段 donor，畫面中與成敗相關的內容通常也比較相近。Matched 與 Reversed 用真實結局建立人為對照，不能部署。

## 3. (c) A 補動作量分數

**問題。** 換掉當次分數的損失 R，純動作量分數也有嗎？

**母體。** 第 5 節的 A（同任務、同測試折、不同起點的失敗 × 成功，兩個起點各至少兩次合格執行；`comp.v3.cross_pairs_A`）。區間是 A 的重抽（跨場景配對的權重是兩個場景抽中次數的乘積）。動作量分數沒有 training seed，同分容差 0。不做 c = 1。

| 分數 | c | Own | Peer | PeerIncl | R = Own − Peer |
|---|---|---|---|---|---|
| M4 | 13 | 67.7 [63.4, 71.7] `PG-c-c13-OWN-M4` | 64.3 [59.8, 68.6] `PG-c-c13-PEER-M4` | 64.9 [60.4, 69.1] `PG-c-c13-PEERINCL-M4` | +3.4 [+2.1, +4.9] `PG-c-c13-R-M4` |
| M4 | 25 | 81.9 [77.6, 85.6] `PG-c-c25-OWN-M4` | 74.4 [69.6, 78.7] `PG-c-c25-PEER-M4` | 75.8 [71.3, 80.0] `PG-c-c25-PEERINCL-M4` | +7.5 [+5.0, +10.2] `PG-c-c25-R-M4` |
| M6 | 13 | 60.8 [55.6, 65.8] `PG-c-c13-OWN-M6` | 59.3 [54.1, 64.4] `PG-c-c13-PEER-M6` | 59.5 [54.4, 64.6] `PG-c-c13-PEERINCL-M6` | +1.5 [+0.8, +2.4] `PG-c-c13-R-M6` |
| M6 | 25 | 71.1 [65.7, 76.2] `PG-c-c25-OWN-M6` | 66.7 [61.2, 72.2] `PG-c-c25-PEER-M6` | 67.5 [62.1, 72.9] `PG-c-c25-PEERINCL-M6` | +4.4 [+2.6, +6.5] `PG-c-c25-R-M6` |
| M7 | 13 | 62.3 [57.4, 67.2] `PG-c-c13-OWN-M7` | 60.5 [55.5, 65.5] `PG-c-c13-PEER-M7` | 60.8 [55.8, 65.7] `PG-c-c13-PEERINCL-M7` | +1.9 [+1.0, +3.0] `PG-c-c13-R-M7` |
| M7 | 25 | 76.3 [71.8, 80.9] `PG-c-c25-OWN-M7` | 70.4 [65.4, 75.4] `PG-c-c25-PEER-M7` | 71.5 [66.8, 76.4] `PG-c-c25-PEERINCL-M7` | +6.0 [+4.0, +8.2] `PG-c-c25-R-M7` |
| STAC-Single | 13 | 70.8 [66.2, 75.4] `PG-c-c13-OWN-STAC` | 67.1 [62.4, 71.6] `PG-c-c13-PEER-STAC` | 67.7 [63.0, 72.1] `PG-c-c13-PEERINCL-STAC` | +3.8 [+1.9, +5.6] `PG-c-c13-R-STAC` |
| STAC-Single | 25 | 84.3 [80.4, 87.9] `PG-c-c25-OWN-STAC` | 76.1 [71.7, 80.6] `PG-c-c25-PEER-STAC` | 77.7 [73.5, 81.9] `PG-c-c25-PEERINCL-STAC` | +8.2 [+5.8, +10.7] `PG-c-c25-R-STAC` |
| SAFE-LSTM | 13 | 68.5 [63.9, 73.2] `PG-c-c13-OWN-SAFE` | 66.0 [61.3, 70.7] `PG-c-c13-PEER-SAFE` | 66.4 [61.8, 71.1] `PG-c-c13-PEERINCL-SAFE` | +2.5 [+1.4, +3.9] `PG-c-c13-R-SAFE` |
| SAFE-LSTM | 25 | 76.4 [71.6, 81.0] `PG-c-c25-OWN-SAFE` | 70.3 [65.2, 75.1] `PG-c-c25-PEER-SAFE` | 71.5 [66.4, 76.2] `PG-c-c25-PEERINCL-SAFE` | +6.1 [+4.1, +8.5] `PG-c-c25-R-SAFE` |
| 動作量 −m_path | 13 | 69.2 [64.5, 73.8] `PG-c-c13-OWN-MOTION` | 66.9 [62.2, 71.5] `PG-c-c13-PEER-MOTION` | 67.3 [62.6, 71.9] `PG-c-c13-PEERINCL-MOTION` | +2.4 [+0.8, +3.9] `PG-c-c13-R-MOTION` |
| 動作量 −m_path | 25 | 82.0 [77.8, 86.2] `PG-c-c25-OWN-MOTION` | 75.7 [70.9, 80.4] `PG-c-c25-PEER-MOTION` | 76.9 [72.3, 81.5] `PG-c-c25-PEERINCL-MOTION` | +6.3 [+4.2, +8.7] `PG-c-c25-R-MOTION` |
| 動作量 −m_last5 | 13 | 68.2 [63.1, 73.0] `PG-c-c13-OWN-MOTIONL5` | 65.3 [60.5, 70.2] `PG-c-c13-PEER-MOTIONL5` | 65.8 [61.1, 70.6] `PG-c-c13-PEERINCL-MOTIONL5` | +2.9 [+1.1, +4.7] `PG-c-c13-R-MOTIONL5` |
| 動作量 −m_last5 | 25 | 80.1 [75.5, 84.6] `PG-c-c25-OWN-MOTIONL5` | 71.2 [66.1, 76.2] `PG-c-c25-PEER-MOTIONL5` | 72.9 [68.1, 77.8] `PG-c-c25-PEERINCL-MOTIONL5` | +8.9 [+6.4, +11.5] `PG-c-c25-R-MOTIONL5` |

| 差值 | c = 13 | c = 25 |
|---|---|---|
| R(M4) − R(動作量 −m_path) | +1.0 [−0.4, +2.6] `PG-c-c13-RM4mRMOTION` | +1.2 [−0.5, +3.0] `PG-c-c25-RM4mRMOTION` |
| R(M7) − R(動作量 −m_path) | −0.5 [−1.9, +1.0] `PG-c-c13-RM7mRMOTION` | −0.3 [−2.2, +1.6] `PG-c-c25-RM7mRMOTION` |
| R(M4) − R(動作量 −m_last5) | +0.5 [−1.1, +2.1] `PG-c-c13-RM4mRMOTIONL5` | −1.4 [−3.6, +0.9] `PG-c-c25-RM4mRMOTIONL5` |
| R(M7) − R(動作量 −m_last5) | −1.0 [−2.7, +0.6] `PG-c-c13-RM7mRMOTIONL5` | −2.9 [−5.3, −0.5] `PG-c-c25-RM7mRMOTIONL5` |

| c | 配對 | 場景 | 任務 |
|---|---|---|---|
| 13 | 26,062 `PG-c-c13-NPAIRS` | 480 `PG-c-c13-NSCENES` | 10 `PG-c-c13-NTASKS` |
| 25 | 15,466 `PG-c-c25-NPAIRS` | 340 `PG-c-c25-NSCENES` | 10 `PG-c-c25-NTASKS` |

M4、M6、M7、STAC-Single、SAFE-LSTM 的列由同一段程式（`comp.v3_peer.peer_values`、`estimate_many`）重算，點估計與區間上下界都與 `A/contrasts.csv`（population = main）相同（最大差 ≤ 1e-9，見 `progress/checks.md`）。

**讀法（第 10.5 節，只並列）。**

- 一個不需要訓練的動作量分數，換掉當次的值之後**也有損失**：R(−m_path) 在 c = 13 是 +2.4 [+0.8, +3.9] `PG-c-c13-R-MOTION`，在 c = 25 是 +6.3 [+4.2, +8.7] `PG-c-c25-R-MOTION`，兩者的下界都高於 0。
- R(M4) − R(−m_path)：c = 13 是 +1.0 [−0.4, +2.6] `PG-c-c13-RM4mRMOTION`，c = 25 是 +1.2 [−0.5, +3.0] `PG-c-c25-RM4mRMOTION`，都無法區分。
- R(M7) − R(−m_path)：c = 13 是 −0.5 [−1.9, +1.0] `PG-c-c13-RM7mRMOTION`，c = 25 是 −0.3 [−2.2, +1.6] `PG-c-c25-RM7mRMOTION`，都無法區分。
- 敏感度（−m_last5，只列出）：R(M7) − R(−m_last5) 在 c = 25 低於 0（−2.9 [−5.3, −0.5] `PG-c-c25-RM7mRMOTIONL5`），其餘三個差值無法區分。
- **A 唯一的主要對比仍是 K = R(M7) − R(M4)**；這一列不改變第 5 節解讀表的任何判讀。無法區分的差值不表示兩個分數的 R 相同。

**限制（沿用第 5 節）。** 同起點的其他執行保留了共同的場景因素，也可能共享 noise seed 的規律、資料批次與觀察時間的選擇；Peer 高於 0.5 只表示有可以跨執行轉用的排序資訊。R 為正也可能來自第一段的隨機 action（對動作量分數的 R 也一樣），不能說成「看見失誤」。R(M4) − R(動作量) 與 R(M7) − R(動作量) 是執行者為了不用「兩個區間是否重疊」來比較而加的差值，不是 A 的對比。

## 4. (d) 資料能排除多大的效果

**做法。** 只讀 `complementarity/results/09_phase2_summary/official_table.csv`（兩個第一階段主要結果的 97.5% 上界另讀第一階段結果檔），不產生新的估計值。列入規則：來源列的 lo95 ≤ 0 ≤ hi95 列入；hi95 < 0 的列不列入。X = 來源列的 95% 上界；G-dfusion 與 G-dvision 是第一階段預先約定的主要結果，措辭用較寬的 97.5% 上界。是否達到 δ：措辭所用的上界 ≥ 3 points。`bounds.csv` 由 `comp.v3_progress.bounds_rows()`（只用標準函式庫的 `csv`）產生；兩個 97.5% 上界與 `official_table.csv` note 欄印出的值一致。

全部同場景配對、running max、場景層級的區間；來源的讀法原文照抄，這張表不改變它。Policy 與分析地位（來源列的 status，照抄）列在表的前兩欄。

| Policy | 分析地位（來源列） | 來源 id | 比較 | c | 配對 / 場景 | 值 [95% CI] | 來源的讀法（原文） | X（95% 上界） | 97.5% 上界 | 措辭用的上界是否達到 δ = 3 points |
|---|---|---|---|---|---|---|---|---|---|---|
| SmolVLA | pre-registered primary (phase 1) | G-dfusion | Delta-Fusion | 13 | 1,190 `PG-d-G-dfusion-NPAIRS` / 188 `PG-d-G-dfusion-NSCENES` | −0.6 [−2.6, +1.2] `PG-d-G-dfusion-VALUE` | gain is limited (< delta): checks passed and upper end < delta | +1.2 `PG-d-G-dfusion-X` | +1.4 `PG-d-G-dfusion-X975` | 否 |
| SmolVLA | pre-registered primary (phase 1) | G-dvision | Delta-Vision | 13 | 1,190 `PG-d-G-dvision-NPAIRS` / 188 `PG-d-G-dvision-NSCENES` | −1.9 [−5.8, +1.9] `PG-d-G-dvision-VALUE` | limited gain (< delta); applies only to LSTM, c = 13 (pre-registration change-log entry 2); the stricter reading (a) would be 'not judged'; cite together with the shuffled-label M7 - M6 | +1.9 `PG-d-G-dvision-X` | +2.5 `PG-d-G-dvision-X975` | 否 |
| SmolVLA | exploratory, fixed in the addendum before its number | A-13-wi-M6mM4 | M6 - M4 (initial image) | 13 | 1,190 `PG-d-A-13-wi-M6mM4-NPAIRS` / 188 `PG-d-A-13-wi-M6mM4-NSCENES` | +0.1 [−3.2, +3.3] `PG-d-A-13-wi-M6mM4-VALUE` | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | +3.3 `PG-d-A-13-wi-M6mM4-X` |  | 是 |
| SmolVLA | exploratory, fixed in the addendum before its number | A-13-wi-M7mM4 | M7 - M4 (total vision) | 13 | 1,190 `PG-d-A-13-wi-M7mM4-NPAIRS` / 188 `PG-d-A-13-wi-M7mM4-NSCENES` | −1.7 [−5.4, +2.1] `PG-d-A-13-wi-M7mM4-VALUE` | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more | +2.1 `PG-d-A-13-wi-M7mM4-X` |  | 否 |
| SmolVLA | exploratory, fixed in the addendum before its number | A-25-wi-M6mM4 | M6 - M4 (initial image) | 25 | 815 / 151（見 `PG-d-A-25-wi-M6mM4-VALUE` 的 n_pairs、n_scenes 欄） | −6.4 [−10.6, −2.1] `PG-d-A-25-wi-M6mM4-VALUE` | lower (95% upper bound < 0) | （不列入） |  |  |
| SmolVLA | exploratory, fixed in the addendum before its number | A-25-wi-M7mM6 | M7 - M6 (continued vision) | 25 | 815 `PG-d-A-25-wi-M7mM6-NPAIRS` / 151 `PG-d-A-25-wi-M7mM6-NSCENES` | +3.3 [−1.1, +7.5] `PG-d-A-25-wi-M7mM6-VALUE` | cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded | +7.5 `PG-d-A-25-wi-M7mM6-X` |  | 是 |
| SmolVLA | exploratory, fixed in the addendum before its number | A-25-wi-M7mM4 | M7 - M4 (total vision) | 25 | 815 `PG-d-A-25-wi-M7mM4-NPAIRS` / 151 `PG-d-A-25-wi-M7mM4-NSCENES` | −3.1 [−7.7, +1.3] `PG-d-A-25-wi-M7mM4-VALUE` | cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more | +1.3 `PG-d-A-25-wi-M7mM4-X` |  | 否 |

**不列入的候選。** A-25-wi-M6mM4（c = 25 的 M6 − M4）：來源列的 95% 上界低於 0（來源讀法「lower」），不是「無法區分」，依規則不列入（值見 `PG-d-A-25-wi-M6mM4-VALUE`）。A-13-wi-M7mM6 與 G-dvision 是同一個數字，只列一次（列在 G-dvision）。

**措辭（第 10.6 節；X 是區間的上界，不是另外檢定的門檻）。** 以下每一句都限於：這個母體、這些已訓練的模型與這 10 個任務（`PG-b-c13-ALL-NTASKS`、`PG-b-c25-ALL-NTASKS`），以場景為單位重抽的區間。

- G-dfusion（第一階段的 ΔFusion，c = 13）：以場景為單位重抽的 97.5% 區間，與大於 1.4 points 的增益不相容（`PG-d-G-dfusion-X975`；95% 上界是 1.2 points，`PG-d-G-dfusion-X`）。
- G-dvision（第一階段的 ΔVision = M7 − M6，c = 13）：以場景為單位重抽的 97.5% 區間，與大於 2.5 points 的增益不相容（`PG-d-G-dvision-X975`；95% 上界是 1.9 points，`PG-d-G-dvision-X`）。
- A-13-wi-M6mM4（M6 − M4，c = 13）：95% 區間與大於 3.3 points 的增益不相容（`PG-d-A-13-wi-M6mM4-X`）；上界達到 3 points，所以**不能排除有實務意義的增益（δ = 3 points）**。
- A-13-wi-M7mM4（M7 − M4，c = 13）：95% 區間與大於 2.1 points 的增益不相容（`PG-d-A-13-wi-M7mM4-X`）。
- A-25-wi-M7mM6（M7 − M6，c = 25）：95% 區間與大於 7.5 points 的增益不相容（`PG-d-A-25-wi-M7mM6-X`）；上界達到 3 points，所以**不能排除有實務意義的增益（δ = 3 points）**。
- A-25-wi-M7mM4（M7 − M4，c = 25）：95% 區間與大於 1.3 points 的增益不相容（`PG-d-A-25-wi-M7mM4-X`）。

來源表只有場景層級的區間；把任務也當成樣本時區間較寬，這張表不涵蓋。這些句子不表示影像沒有效果，也不表示兩個監控器相同。

## 5. 偏離規格之處

以下也記錄在 `progress/manifest.json` 的 `deviations_from_specification`。沒有任何一項在看過結果之後改動定義、門檻、集合或判讀規則。

1. (b) 監控器差值 M7 − M4、M7 − M6、M6 − M4 也列出 ALL 上的值（它們重現 `official_table.csv` 的同場景差值，作為錨點）；判讀規則只套用在 NEAR，如第 10.3 節所寫。
2. (b) 讀法欄的英文用詞：AUROC 寫 "above 0.5" / "below 0.5" / "cannot be distinguished from 0.5"，差值寫 "above 0" / "below 0" / "cannot be distinguished from 0"（第 10.2 節用詞的英文）。
3. (b) NEAR3 與 NEAR-L5 對每個分數都有 AUROC 列，但沒有 NEAR3 − ALL、NEAR-L5 − ALL（第 10.3 節只要求 NEAR − ALL）；FAR 只並列。
4. `progress_table.csv` 中沒有區間的列（包括計數）的 reading 寫 "point estimate only"（工作指示的要求；`main_table.csv` 的計數列留空）。
5. (a) 每一箱除了 D，另列同樣兩層平均的 Matched、Reversed，以及該箱 g 的最小與最大值；bin = ALL 的列重現 B；M6 的列是接線對照。
6. (c) R(M4) − R(動作量) 與 R(M7) − R(動作量) 對兩個動作量分數都列出（−m_path 為主、−m_last5 為敏感度）；第 10.5 節只寫「動作量」而沒有指明哪一個。
7. (c) 錨點檢查了 M4、M6、M7、STAC-Single、SAFE-LSTM 的 Own、Peer、PeerIncl、R（第 10.5 節只要求 M4、STAC-Single 與 R(M7)）；M6、M7、SAFE-LSTM 的列是與 `A/contrasts.csv` 相同的重算值。
8. (d) X 用其他區間的進位（points，一位小數）印出；兩個主要結果的 97.5% 上界與 `official_table.csv` note 欄印出的三位小數比對。
9. 流程：完整計算之前的 `--small` 試跑（100 次重抽、錨點只計算不強制、輸出在 server 的暫存資料夾）把它的 (b) 讀法摘要印到了 server 的 log，也就是在完整的錨點檢查之前看到了一部分新統計量（100 次重抽的版本）。那次試跑中所有錨點的點估計都已一致（只有區間上下界因為只有 100 次重抽而不同）。之後沒有改動任何定義、門檻、集合或規則；印出的程式碼已刪除（commit `a45d4ec`），完整計算在算任何新統計量之前先檢查了全部錨點。
10. 第 10.7 節的報告巨集檔（`docs/report/v3_progress_numbers.tex`）不由本步驟產生：它在接下來的報告步驟中由 `progress_table.csv` 產生（本步驟不改 `docs/report/`）。
11. (d) `comp.v3_progress.bounds_rows()` 對來源列 lo95 > 0 的情況另有一個分支（判為不列入：區間不含 0），第 10.6 節沒有規定這種情況；七個候選都沒有觸發它。

## 6. 檢查（摘要）

- 單元測試 13 項全部通過（`progress/unit_tests.json`）：動作量統計量與 `ou_diag.py` 的 `path_stats` 在 3,000 筆、c = 13 與 25 完全相同；子集統計量的向量化版本與暴力列舉相同，在全部配對上與 `comp.pairs.bootstrap_distribution` 完全相同；合成資料上分數 = −m 時 NEAR 比 ALL 靠近 0.5、分數 = 失敗標籤時各子集都是 1、隨機分數各子集約 0.5；σ 只用折外的場景；NEAR 至少包含一半的配對；四軌跡組合的向量化列舉與暴力列舉相同；合成的「只讀 action」打分器每一箱 D = 0、「只輸出 donor 成敗標籤」打分器每一箱 D = 1；(d) 的列入規則。
- 錨點（`progress/checks.md` 第 3 節，每一列都有既有值、重算值與絕對差）全部通過，而且都在算新統計量之前檢查：(b) ALL 的每一列（動作量 E-13/25-path、E-13/25-last5，STAC-Single，M4、M6、M7，SAFE-LSTM、ActProbe，以及三個監控器差值），點估計與區間上下界差 ≤ 1e-9；STAC-Single、SAFE-LSTM、ActProbe 的逐對值與 `00_foundation/pair_values_c{13,25}.csv` 相同；(a) 的組合數、逐對 Matched/Reversed、合併的 D 與 M6 對照；(c) 的 A 列。
- σ 逐一場景檢查：用到的執行與該場景同任務、在 c 合格、屬於 E，而且都不在該場景的測試折；重算的標準差與程式用的值完全相同。

## 7. 如何重跑

在 server 的 mirror checkout 中（只用 CPU，每一步幾秒）：

```bash
source complementarity/env.sh
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py    # 單元測試，寫 unit_tests.json（覆寫輸出資料夾中的檔）
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py --small  # 試跑：100 次重抽，輸出在 $COMP_WORK/v3/progress_pg_impl/small/
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py          # 完整計算，輸出在 $COMP_WORK/out/final_1223_v3/progress/
```

注意：第一行照原樣執行會覆寫 server 輸出資料夾 `$COMP_WORK/out/final_1223_v3/progress/` 中的 `unit_tests.json`（時間與 commit 會變），之後抓回本機時也會蓋掉已 commit 的版本。只想核對而不改輸出時，加 `--out` 指到暫存資料夾，例如 `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py --out $COMP_WORK/v3/progress_check/tests`。

在本機：`bash complementarity/tools/fetch_v3.sh progress`。重跑時，除了 `manifest.json`、`unit_tests.json` 中的時間與 commit、以及 `.csv.gz` 檔頭的時間戳，其餘檔案應逐位元相同（兩次完整計算的 CSV 結果檔已逐位元比對相同，壓縮檔解壓後也相同）。

## 8. 給組員的人工核對

來源文件請組員人工核對 (b) 的一格與 (d) 的每一列。以下指令只用 Python 標準函式庫，在 repo 的根目錄執行即可（第 1 項的第二個指令需要 server 環境）。

**(b) 一格：`PG-b-c25-M7-NEAR`（M7 在 c = 25 的 NEAR 上 54.0 points，408 對、110 個場景）。**

- 檔案與列：`audit/results/final_1223_v3/progress/progress_by_pair.csv.gz` 中 c = 25 的 815 列；欄 `m_path_F`、`m_path_S`、`sigma_path`（σ）、`g_path`、`in_NEAR`、`v_M7`（3 個 seed 平均的配對值）。
- 核對 NEAR 的成員、NEAR 上的平均與場景數：

```bash
python3 - <<'EOF'
import csv, gzip, statistics
rows = [r for r in csv.DictReader(gzip.open('audit/results/final_1223_v3/progress/progress_by_pair.csv.gz', 'rt')) if r['c'] == '25']
g = [abs(float(r['m_path_F']) - float(r['m_path_S'])) / float(r['sigma_path']) for r in rows]
med = statistics.median(g)
near = [r for r, x in zip(rows, g) if x <= med]
print(len(rows), len(near), all((x <= med) == (r['in_NEAR'] == '1') for r, x in zip(rows, g)))
print(sum(float(r['v_M7']) for r in near) / len(near), len({r['scene'] for r in near}))
EOF
grep '^PG-b-c25-M7-NEAR,' audit/results/final_1223_v3/progress/progress_table.csv
```

應印出 815、408、True，以及 0.54003…、110，與 `progress_table.csv` 該列的 value、n_pairs、n_scenes 一致。

- 由已存的 M7 分數重算 `v_M7`（server 上，mirror 中）：

```bash
source complementarity/env.sh
CUDA_VISIBLE_DEVICES="" $COMP_PY -B -c "
import numpy as np, pandas as pd
from comp import v3, pairing as PG
T = v3.pair_table(25).pairing('within')
v = PG.pair_values_seeds(v3.oof('M7', 25), T, 1e-6).mean(0)
d = pd.read_csv('audit/results/final_1223_v3/progress/progress_by_pair.csv.gz'); d = d[d.c == 25]
print(len(v), float(np.abs(d.v_M7.to_numpy() - v).max()), v[d.in_NEAR.to_numpy() == 1].mean())"
```

應印出 815、約 1e-12 以下的差（實際約 3e-13，來自 `progress_by_pair.csv.gz` 只存 12 位有效數字），以及 0.5400326797385621。

**(d) 每一列。**

- 檔案與列：`complementarity/results/09_phase2_summary/official_table.csv` 中 id = G-dfusion、G-dvision、A-13-wi-M6mM4、A-13-wi-M7mM4、A-25-wi-M6mM4、A-25-wi-M7mM6、A-25-wi-M7mM4 的列（每個 id 取第一次出現的列），欄 `n_pairs`、`n_scenes`、`point`、`lo95`、`hi95`、`reading`、`note`；兩個 97.5% 上界：`complementarity/results/02_rq2/fusion_diff.csv`（c = 13、calib = val、fusion = STAC-Single + SAFE-LSTM、minus = STAC-Single）與 `complementarity/results/03_rq3_vision/delta_vision_main.csv`（run = main、contrast = M7 − M6、probe = lstm、c = 13）的 `init_hi_975` 欄。
- 指令：

```bash
python3 - <<'EOF'
import csv
off = {}
for r in csv.DictReader(open('complementarity/results/09_phase2_summary/official_table.csv')):
    off.setdefault(r['id'], r)
for i in ['G-dfusion', 'G-dvision', 'A-13-wi-M6mM4', 'A-13-wi-M7mM4', 'A-25-wi-M6mM4', 'A-25-wi-M7mM6', 'A-25-wi-M7mM4']:
    r = off[i]; lo, hi = float(r['lo95']), float(r['hi95'])
    print(i, r['n_pairs'], r['n_scenes'], 'included' if lo <= 0 <= hi else 'excluded', 'X_pts=%.1f' % (100 * hi),
          'reaches_delta_95=%s' % (hi >= 0.03), '|', r['reading'], '|', r['note'])
f = [r for r in csv.DictReader(open('complementarity/results/02_rq2/fusion_diff.csv'))
     if (r['c'], r['calib'], r['fusion'], r['minus']) == ('13', 'val', 'STAC-Single + SAFE-LSTM', 'STAC-Single')]
v = [r for r in csv.DictReader(open('complementarity/results/03_rq3_vision/delta_vision_main.csv'))
     if (r['run'], r['contrast'], r['probe'], r['c']) == ('main', 'M7 - M6', 'lstm', '13')]
for n, x in (('G-dfusion', f), ('G-dvision', v)):
    assert len(x) == 1
    print(n, 'init_hi_975_pts=%.1f' % (100 * float(x[0]['init_hi_975'])), 'reaches_delta=%s' % (float(x[0]['init_hi_975']) >= 0.03))
EOF
```

- 比對：每一列的 included、X_pts 與 `progress/bounds.csv` 的 `included`、`X_pts` 以及 `progress_table.csv` 中 id 為 PG-d-（來源 id）-X 的列相同；兩個主要結果的 97.5% 上界（1.4、2.5 points）與 `PG-d-G-dfusion-X975`、`PG-d-G-dvision-X975` 相同，也與 `official_table.csv` note 欄的「97.5% [..., +0.014]」「97.5% [..., +0.025]」一致；措辭所用的上界（主要結果用 97.5%，其餘用 95%）≥ 3 points 的只有 A-13-wi-M6mM4 與 A-25-wi-M7mM6。

## 9. 更正紀錄

- 2026-12-18 01:30（台北時間）：依兩份查核紀錄（`docs/experiments/05_audit/v3_progress_bc.md`、`v3_progress_ad.md`）的 minor 與 nit 更正。(1) `progress_table.csv`：`PG-c-c{13,25}-RM{4,7}mRMOTION` 與 `…RMOTIONL5` 共 8 列的 scoring 欄改為同時描述兩邊（監控器用 running max，動作量分數用 −m、容差 0）；`PG-a-c{13,25}-M6-MAXABSD` 的 source_selector 寫明對到 T1、T2、T3、ALL 四列、值是四列 |D| 的最大值。這兩處由程式（`complementarity/scripts/v3_progress.py`，commit `b13d064`）修正後在 server 上只用 CPU 重跑完整計算；與先前 commit 的檔逐格比對，只有這 10 格不同，其餘 CSV 與 `checks.md` 逐位元相同，兩個 `.csv.gz` 只有 gzip 檔頭的時間戳不同（解壓後相同），`manifest.json` 只有 commit、程式雜湊、時間、輸出雜湊與兩項新增的偏離紀錄不同；`unit_tests.json` 沒有重寫（單元測試另在暫存資料夾重跑，13 項通過）。(2) 第 3 節的限制補上「R 為正也可能來自第一段的隨機 action」。(3) 第 8 節的差改寫為「約 1e-12 以下」。(4) 第 4 節的 (d) 表加上 Policy 與各列的分析地位。(5) 第 7 節註明單元測試指令會覆寫輸出資料夾中的 `unit_tests.json`，並給出加 `--out` 的寫法。(6) 第 5 節與 `manifest.json` 的偏離紀錄加上第 10、11 項。現在的結果檔來自 commit `b13d064` 的程式。
