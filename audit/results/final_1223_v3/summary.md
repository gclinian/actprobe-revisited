# 第三階段（v3）整合摘要

**地位：v3 的所有新數字都是探索性（exploratory）。** 這些分析在看過第一、二階段的結果之後才提出，重用同一批 rollout 與已儲存的分數；規則寫在 [`docs/plan/PLAN_1223_V3.md`](../../../docs/plan/PLAN_1223_V3.md)，早於任何 v3 數字。第一階段兩個預先約定的主要結果，以及先前所有的結果檔，都沒有更動。

本文件的每個數字都由 [`complementarity/scripts/v3_summary.py`](../../../complementarity/scripts/v3_summary.py) 從具名的結果檔讀出，寫進唯一的正式結果表 [`main_table.csv`](main_table.csv)（482 列），只在寫出時進位一次。表中的 id（例如 `A-c13-K`）可以直接在 `main_table.csv` 找到原始值、區間、母體、來源檔與選取條件。數字格式：0–1 尺度的值 [95% CI]，括號外另列 points（× 100）。

## 摘要

v3 全部是探索性分析，結果如下。RQ1：在本專案的重現中，SAFE-LSTM 與 STAC-Single 的名次對配對方式敏感；Unseen 任務的 Pooled 差值是 +0.062，同任務差值是 −0.141，後者主要來自一個任務（task 5），把任務也當成樣本時無法區分（not pre-specified，描述）。RQ2：把一次執行的分數換成同一起點其他執行的分數，三個監控器都有損失 R（c = 13 時 M4 是 +0.034）；主要對比 K 在 c = 13 是 −0.015，為負且接近 0，在 c = 25 無法區分，K 不是視覺增益。RQ3：依事先寫定的規則，c = 25 的機制暫不判定，因為只看低錯配的一半時區間包含 0，而且 Reversed 的錯配較大；在此前提下，合併所有配對的 D = Matched − Reversed（用真實結局建立的人為對照）是 +0.226；實際使用時加影像是否更好，要看自然輸入的 M7 − M4，目前在兩個時點都沒有確立。A 與 B 的母體不同，不相加減。

**限制。** 三項分析都在看過先前結果之後才提出，重用同一批 rollout，所以只能描述，不能當作確認。S 的 rollout 重抽固定了任務，回答的是「同一組任務換一批 rollout」；把任務也當成樣本時（既有的任務層級區間，not pre-specified，描述），Unseen 同任務差值的區間包含 0。A 的同起點其他執行保留了場景與 noise seed 的共同因素，R 為正不能說成「看見了失誤」。B 的 Matched 與 Reversed 用真實結局建立人為對照，不能部署，也不表示監控器達到這些 AUROC；Reversed 的動作與本體狀態錯配也比較大。A 與 B 的母體不同，不能相加、相減或換算成百分比。所有分析只有 SmolVLA（RQ2、RQ3）或 π0-FAST（RQ1）一個 policy；B 無法在 π0.5 上做（見第 6 節）。

## 1. RQ1：評估方式如何影響方法排名？（項目 S）

Policy π0-FAST（SAFE 公開的 LIBERO-10 rollout，500 次）；Δ = SAFE-LSTM − STAC-Single 的 AUROC 差；評分 = 每個任務最短時間窗內的 running max（29 到 104 次 Policy Call）；SAFE 的三個 split（每個 7 個 Seen、3 個 Unseen 任務；Seen 用未訓練的 40%，Unseen 用全部 rollout），先每個 split 計算再平均；區間 = 95% percentile bootstrap，2,000 次，在任務 × 成敗內重抽 rollout，**任務固定**；沒有重複起點，所以沒有場景數。地位：v3 規格寫定的探索性分析，另有註明者除外。

| id | 量 | 值 [95% CI] | points | 讀法 |
|---|---|---|---|---|
| `S-SEEN-POOL-MEAN` | Seen，Pooled 配對 | +0.090 [+0.049, +0.135] | +8.97 | 為正 |
| `S-SEEN-SAME-MEAN` | Seen，同任務配對 | +0.010 [−0.090, +0.109] | +1.05 | 無法區分 |
| `S-UNS-POOL-MEAN` | Unseen，Pooled 配對 | +0.062 [+0.027, +0.104] | +6.19 | 為正 |
| `S-UNS-SAME-MEAN` | Unseen，同任務配對 | −0.141 [−0.234, −0.030] | −14.09 | 為負 |
| `S-UNS-CROSS-MEAN` | Unseen，跨任務配對 | +0.105 [+0.074, +0.138] | +10.51 | 為正 |
| `S-UNS-W-MEAN` | Unseen 的同任務配對占比 w | 0.195（每次重抽相同） | 19.47% | 水準 |
| `S-UNS-SAME-MEAN-TASKBOOT` | Unseen 同任務，既有的**任務層級**區間（G4） | −0.141 [−0.248, +0.064] | −14.09 | 無法區分；不是 v3 數字（not pre-specified, descriptive） |
| `S-UNS-SAME-S1` | Unseen 同任務，只有 split 1 | −0.377 [−0.566, −0.163] | −37.74 | 為負 |
| `S-UNS-T5-SHARE-S1` | split 1 的 Unseen 同任務配對中 SAFE task 5 的占比 | 0.927 | 92.72% | 水準 |
| `S-UNS-SAME-LOTO-T5` | Unseen 同任務，每個 split 都拿掉 task 5（點估計） | +0.056 | +5.62 | 只有點估計 |
| `S-UNS-SAME-NOS1` | Unseen 同任務，只平均 split 0 與 2（not pre-specified） | −0.023 [−0.108, +0.067] | −2.26 | 無法區分 |
| `S-UNS-MACRO-MEAN` | Unseen，任務等權 Macro | −0.067 [−0.139, +0.012] | −6.72 | 無法區分 |
| `S-STAC-RAW-UNS` / `S-STAC-RMEAN-UNS` / `S-STAC-PAPER-UNS` | STAC-Single Unseen Pooled AUROC：原始逐次分數 / running mean / SAFE 論文 | 0.775 / 0.812 / 0.812 | 77.49 / 81.16 / 81.16 | 差距已找到原因（running mean） |

恆等式 Δpool = w × Δsame + (1 − w) × Δcross 在每個 split 成立，最大殘差 1.3e-16（`P-S-IDENTITY-MAXRESID`）。這是會計恆等式，不是 Task Prior 的因果占比。逐一排除其他 Unseen 任務時，同任務 Δ 在 −0.176 到 −0.140 之間（`S-UNS-SAME-LOTO-MIN`、`S-UNS-SAME-LOTO-MAX`）；只有拿掉 task 5 會變號。共同的前 29 次呼叫的時間窗下，Unseen Pooled 是 +0.198 [+0.136, +0.266]、同任務是 −0.128 [−0.227, −0.012]（`S-UNS-F29-POOL-MEAN`、`S-UNS-F29-SAME-MEAN`），方向不變。

**可以說與不可以說**（規格第 4 節）。可以寫的話只有：「在本專案的重現中，兩個方法的名次對配對方式敏感。」不寫「推翻 SAFE」、不寫「跨任務表現必然來自 Task ID」，也不延伸到 SAFE 的實機結果或警報時間結果。兩種區間要分開讀：rollout 重抽（任務固定）下 Unseen 同任務為負，任務層級重抽下無法區分；後者才回答「換一組任務是否仍然如此」。

## 2. RQ2：換掉當次的分數，排序還剩多少？（項目 A）

Policy SmolVLA × LIBERO-10；監控器 M4（A + P）、M6（+ V₀）、M7（+ V₀ + Vₜ），都是 LSTM；評分 = 第 0 到 c − 1 次呼叫的 running max（c = 13 是 130 個 environment step，主要時點；c = 25 是 250 步，敏感度）；只用測試折分數，3 個 training seed 平均；母體 A = 同任務、同測試折、不同起點的失敗 i × 成功 j，兩個起點各至少兩次合格執行；c = 13 是 26,062 對 / 480 個場景 / 10 個任務，c = 25 是 15,466 對 / 340 個場景 / 10 個任務（由 15,713 對退出 92、151、4 對）；區間 = 2,000 次在任務內以場景為單位的重抽，跨場景配對的權重是兩個場景抽中次數的乘積；地位：v3 規格寫定的探索性分析。

**符號。** Own = h(s_i, s_j)；Peer = 對 i、j 起點的其他合格執行 k、l 平均 h(s_k, s_l)；**R = Own − Peer** 是把一次執行的分數換成同一起點其他執行的分數時的損失；**K = R(M7) − R(M4)**。

| id | 量 | c = 13 | c = 25 |
|---|---|---|---|
| `A-c13-R-M4` / `A-c25-R-M4` | R(M4) | +0.034 [+0.021, +0.049]（+3.4 [+2.1, +4.9] points），為正 | +0.075 [+0.050, +0.102]（+7.5 [+5.0, +10.2] points），為正 |
| `A-c13-R-M6` / `A-c25-R-M6` | R(M6) | +0.015 [+0.008, +0.024]（+1.5 [+0.8, +2.4] points），為正，接近 0 | +0.044 [+0.026, +0.065]（+4.4 [+2.6, +6.5] points），為正 |
| `A-c13-R-M7` / `A-c25-R-M7` | R(M7) | +0.019 [+0.010, +0.030]（+1.9 [+1.0, +3.0] points），為正 | +0.060 [+0.040, +0.082]（+6.0 [+4.0, +8.2] points），為正 |
| `A-c13-K` / `A-c25-K` | K = R(M7) − R(M4) | −0.015 [−0.025, −0.006]（−1.5 [−2.5, −0.6] points），為負，接近 0 | −0.015 [−0.031, +0.000]（−1.5 [−3.1, +0.0] points），無法區分 |
| `A-c13-OWN7m4` / `A-c25-OWN7m4` | Own(M7) − Own(M4)，同一組配對 | −0.054 [−0.104, −0.003]（−5.4 [−10.4, −0.3] points），為負 | −0.055 [−0.101, −0.015]（−5.5 [−10.1, −1.5] points），為負 |
| `A-c13-PEER7m4` / `A-c25-PEER7m4` | Peer(M7) − Peer(M4) | −0.039 [−0.090, +0.010]（−3.9 [−9.0, +1.0] points），無法區分 | −0.040 [−0.084, +0.000]（−4.0 [−8.4, +0.0] points），無法區分 |
| `A-c13-PEER-M4` / `A-c25-PEER-M4` | Peer(M4) 的水準 | 0.643 [0.598, 0.686]（64.3 [59.8, 68.6] points） | 0.744 [0.696, 0.787]（74.4 [69.6, 78.7] points） |
| `N-A-13-wi-M7mM4` / `N-A-25-wi-M7mM4` | 自然輸入、within-scene 的 M7 − M4（第二階段） | −0.017 [−0.054, +0.021]（−1.7 [−5.4, +2.1] points），無法區分 | −0.031 [−0.077, +0.013]（−3.1 [−7.7, +1.3] points），無法區分 |

在 points：R(M4) 是 +3.4 / +7.5，K 是 −1.5 / −1.5。起始對照 c = 1（只用第 0 次呼叫）：K 是 +0.002 [−0.002, +0.007]（`A-c1-K`），三個 R 都接近 0。敏感度（只作描述）：c = 13 的 K 在 10 個逐一排除任務的版本中都為負，點估計在 −0.017 到 −0.010 之間（`A-c13-K-LOTO-NNEG`、`A-c13-K-LOTO-MIN`、`A-c13-K-LOTO-MAX`）；c = 25 是 3 個為負、7 個無法區分（`A-c25-K-LOTO-NNEG`、`A-c25-K-LOTO-NIND`）。同一組配對上的對照監控器也都有損失：c = 13 的 R(SAFE-LSTM) 是 +0.025 [+0.014, +0.039]，R(STAC-Single) 是 +0.038 [+0.019, +0.056]（`A-c13-R-SAFE`、`A-c13-R-STAC`）。時點差（兩個時點共同的 15,466 對，**not pre-specified**）：R(M4) 的 c25 − c13 是 +0.040 [+0.021, +0.060]（`A-CUT-R-M4-DIFF`），K 的時點差是 −0.003 [−0.021, +0.017]（`A-CUT-K-DIFF`）；這兩列不支持任何結論。

**可以說與不可以說**（規格第 5 節的解讀表，機械套用）。

- c = 25 符合第 2 列「R 為正，K 無法區分」：「當次執行的分數有價值，但不能把它歸因於額外的影像」。
- c = 13 只有 M6 符合第 1 列「Peer 的下界 > 0.5，R 的區間落在 ±0.03 內」：「換成同起點另一次執行的分數，這項跨場景排序保留了大部分；列出區間能排除多大的損失」。M6 的 Peer 是 0.593 [0.541, 0.644]（`A-c13-PEER-M6`），R 的區間排除大於 0.024 的損失。
- c = 13 的 K 為負，表中沒有對應的列，只描述：在這組配對上，換掉當次分數時 M7 損失的比 M4 少；同時 M7 的 Own 比 M4 低。負的 K 不轉成機制，也不支持「M7 比 M4 更依賴當次執行」。
- 第 3 列（K 為正）不符合。第 4 列（點估計的方向隨時點、任務改變）也不符合：K 的點估計在 c = 13、c = 25 與所有列出的敏感度中都為負。起始對照 c = 1 的 K 點估計為正（+0.002 [−0.002, +0.007]，`A-c1-K`），但 c = 1 只用第 0 次呼叫，是起始對照，不是主要時點，不得用來改選時點；它的區間整個落在 ±0.03 內。
- 不可以說：K 是視覺增益或損失；c = 25 的 K 無法區分代表兩者相同；R 為正代表模型「看見失誤」。時點差不是事先指定的分析。

## 3. RQ3：外來畫面的成敗方向會改變排序嗎？（項目 B）

Policy SmolVLA；監控器 M7（M6 只作接線檢查）；接受者的 A、P、V₀ 與第 0 次呼叫的 Vₜ 不動，只把第 1 到 c − 1 次呼叫的 Vₜ 換成同一起點另一次執行的畫面；接受者測試折的 frozen checkpoint、eval mode；評分 = running max；母體 B = 在 c 至少兩次合格失敗與兩次合格成功的起點：c = 25 是 510 對 / 73 個場景 / 9 個任務（1,412 個四軌跡組合、1,760 個有序的接受者 × donor 組合），c = 13 是 816 對 / 106 個場景 / 9 個任務（2,508 個四軌跡組合、2,890 個有序組合）；KITCHEN_SCENE4 沒有符合條件的場景而排除（`B-c25-POP-EXCLTASKS`）；區間 = 2,000 次在任務內以場景為單位的重抽，所有條件共用；c = 25 是診斷重點（看過舊的降幅之後選的），c = 13 完整呈現；地位：v3 規格寫定的探索性分析。

**符號。** s(i, j) = 第 i 筆使用第 j 筆動態畫面時的分數；F、S 是要評分的失敗與成功，F′、S′ 是同一起點的另一次失敗與成功。Matched = h(s(F,F′), s(S,S′))；Reversed = h(s(F,S′), s(S,F′))；**D = Matched − Reversed**（欄名 `delta_donor_outcome`，不是第二階段的場景差值 D）。**Matched 與 Reversed 用了真實結局來建立人為對照，不能部署。**

**讀法先說。** 依事先寫定的規則（規格第 6 節解讀表第 4 列），c = 25 的機制暫不判定：低錯配一半的 D 區間包含 0，「動作與本體狀態錯配程度不同」列為替代解釋。下表的 D 是合併所有配對的值，不作因果說法。錯配檢查的兩列是標準化距離的差，不是 AUROC，所以沒有 points。

| id | 量 | c = 25 | c = 13 |
|---|---|---|---|
| `B-c25-ORIG` / `B-c13-ORIG` | Original（自然輸入） | 0.652 [0.586, 0.712]（65.2 [58.6, 71.2] points） | 0.575 [0.524, 0.623]（57.5 [52.4, 62.3] points） |
| `B-c25-MATCH` / `B-c13-MATCH` | Matched | 0.670 [0.604, 0.732]（67.0 [60.4, 73.2] points） | 0.562 [0.512, 0.610]（56.2 [51.2, 61.0] points） |
| `B-c25-REV` / `B-c13-REV` | Reversed | 0.443 [0.386, 0.501]（44.3 [38.6, 50.1] points） | 0.516 [0.476, 0.555]（51.6 [47.6, 55.5] points） |
| `B-c25-D` / `B-c13-D` | D = Matched − Reversed（對所有配對合併） | +0.226 [+0.123, +0.327]（+22.6 [+12.3, +32.7] points），為正 | +0.046 [−0.023, +0.115]（+4.6 [−2.3, +11.5] points），無法區分 |
| `B-c25-MIS-A-DIFF` / `B-c13-MIS-A-DIFF` | 錯配檢查：動作距離，Reversed − Matched | +0.145 [+0.080, +0.222]，區間不含 0 | +0.066 [+0.027, +0.109]，區間不含 0 |
| `B-c25-MIS-P-DIFF` / `B-c13-MIS-P-DIFF` | 錯配檢查：本體狀態距離，Reversed − Matched | +0.094 [+0.053, +0.142]，區間不含 0 | +0.030 [+0.012, +0.051]，區間不含 0 |
| `B-c25-LOWMIS-D` / `B-c13-LOWMIS-D` | 低錯配的一半中的 D | +0.093 [−0.035, +0.205]（+9.3 [−3.5, +20.5] points），無法區分（327 對 / 56 個場景） | −0.019 [−0.091, +0.051]（−1.9 [−9.1, +5.1] points），無法區分（542 對 / 87 個場景） |
| `B-c25-NAT-M7m4` / `B-c13-NAT-M7m4` | 同一子集上自然輸入的 M7 − M4 | −0.045 [−0.106, +0.011]（−4.5 [−10.6, +1.1] points），無法區分 | −0.018 [−0.066, +0.031]（−1.8 [−6.6, +3.1] points），無法區分 |
| `B-c25-P1SWAP` / `B-c13-P1SWAP` | 第一階段的 Random Visual Swap，同一子集 | −0.091 [−0.148, −0.032]（−9.1 [−14.8, −3.2] points），為負 | −0.023 [−0.062, +0.018]（−2.3 [−6.2, +1.8] points），無法區分 |

在 points：c = 25 的 D 是 +22.6 [+12.3, +32.7]，低錯配一半是 +9.3 [−3.5, +20.5]。D 是合併所有配對後的值；c = 25 時逐對（3 個 training seed 平均）的 D 有 296 對為正、90 對為 0、124 對為負（`B-c25-D-NPAIRS-POS`、`B-c25-D-NPAIRS-ZERO`、`B-c25-D-NPAIRS-NEG`，逐對的正負號不是事先指定的量）。c = 25 的敏感度：逐一排除任務的 D 點估計在 +0.158 到 +0.280 之間（`B-c25-D-LOTO-MIN`、`B-c25-D-LOTO-MAX`），三個 training seed 都為正（`B-c25-D-TS0` 到 `B-c25-D-TS2`），任務等權是 +0.144 [+0.072, +0.277]（`B-c25-D-TASKEQ`）。低錯配的一半保留 706 個四軌跡組合，退出 183 對、17 個場景（`B-c25-LOWMIS-QUADS`、`B-c25-LOWMIS-LOST-PAIRS`、`B-c25-LOWMIS-LOST-SCENES`）。接線與重現：M6 的 D 恰好是 0（`B-c25-M6-D`），s(i, i) 與儲存分數的最大差是 1.3e-07（`P-B-REPRO-MAXDIFF`）。

**可以說與不可以說**（規格第 6 節的解讀表，機械套用）。

- 第 1 列需要「c = 25 的 D 下界 > 0，在低錯配的一半中下界仍 > 0，而且逐一排除任務與每個 training seed 的點估計都 > 0」。前後兩個條件成立，但低錯配一半的區間包含 0，所以第 1 列不成立，第 3 列（以第 1 列成立為前提）也不適用。第 2 列需要 D 的區間落在 ±0.03 內，也不成立。
- 依事先寫定的規則套用第 4 列：「報方向、不確定性與例外；機制暫不判定；不把不顯著說成等效」。c = 25 的機制**暫不判定**；c = 13 同樣落在第 4 列，只作完整呈現。
- 「Reversed 的動作與本體狀態錯配程度不同」列為替代解釋（兩個距離差的區間都不含 0）。
- 不可以說：所有配對的 D 都為正；模型認出了失敗；影像能預防失敗；監控器達到 Matched 的 AUROC；任何因果說法。加影像是否更好，只由自然輸入的 M7 − M4 回答，目前沒有確立。

## 4. A 與 B 合起來怎麼說（規格第 7 節）

| 問題 | 正確的比較 | 這次的結果 | 解讀界線 |
|---|---|---|---|
| 換掉當次的分數有損失嗎？ | A：R = Own − Peer | 三個監控器在兩個時點都為正（`A-c13-R-M4` 等） | 排序對當次執行的依賴，可能來自多種輸入 |
| 有影像的監控器更依賴當次執行嗎？ | A：K = R(M7) − R(M4) | c = 13 為負，c = 25 無法區分（`A-c13-K`、`A-c25-K`） | 也可能是 M7 的 Peer 較低，要看絕對值 |
| 外來畫面的成敗方向會改變排序嗎？ | B：D = Matched − Reversed | c = 25 機制暫不判定（低錯配一半無法區分）；合併值為正（人為對照）（`B-c25-D`、`B-c25-LOWMIS-D`） | 診斷模型行為，要與錯配檢查一起看 |
| 實際使用時加影像更好嗎？ | 自然輸入的 M7 − M4；M7 − M6 作補充 | 兩個時點都無法區分（`N-A-13-wi-M7mM4`、`N-A-25-wi-M7mM4`、`N-A-13-wi-M7mM6`、`N-A-25-wi-M7mM6`） | 最重要的實用對照，不能用 K、D 或換圖後的降幅代替 |

A 與 B 的母體不同：A 在同任務、不同起點之間，保留全成或全敗的場景；B 只在至少兩成兩敗的同一起點內。兩者不相減、不相加，也不解讀成幾種資訊的百分比。

## 5. 圖說

**圖 1**（[`figures/fig1_safe_pairing.pdf`](figures/fig1_safe_pairing.pdf)，項目 S 產生）。(a) Seen、(b) Unseen：每個 SAFE split 與三個 split 平均的 Δ = SAFE-LSTM − STAC-Single（points），Pooled 配對與同任務配對並列；(c) Unseen 每個 split 的同任務配對由哪些任務組成。Policy π0-FAST，LIBERO-10，500 次 rollout；SAFE-LSTM 讀 π0-FAST 的內部特徵，STAC-Single 讀連續的 action chunk；評分 = 任務最短時間窗內的 running max（29 到 104 次呼叫）；三個 SAFE split，每個 7 個 Seen、3 個 Unseen 任務；Pooled 配對數 4,000 到 5,621、同任務配對數 270 到 1,549；沒有重複起點；點估計，沒有區間（區間見 `S-*` 列）。地位：探索性（v3 規格寫定）。

*Figure 1.* (a) Seen and (b) Unseen tasks: Δ = SAFE-LSTM − STAC-Single (points) for each SAFE split and the mean of the three splits, pooled pairs next to same-task pairs; (c) which tasks make up the Unseen same-task pairs of each split. Policy π0-FAST, LIBERO-10, 500 rollouts; SAFE-LSTM reads π0-FAST internal features, STAC-Single reads consecutive action chunks; score = running max within the per-task window (29 to 104 calls); three SAFE splits of 7 Seen and 3 Unseen tasks; 4,000 to 5,621 pooled pairs and 270 to 1,549 same-task pairs per split; no repeated initial states; point estimates without intervals (intervals in the `S-*` rows). Status: exploratory, fixed in the v3 specification before its number.

**圖 2**（[`figures/fig2_score_replacement.pdf`](figures/fig2_score_replacement.pdf)）。(a) 分析 A 的一個真實配對（KITCHEN_SCENE3，測試折 0，c = 13）：i（失敗）與 j（成功）以及它們起點的其他執行 k、l，數字是 M4（training seed 0）的分數，每次執行以 noise seed 標示（ns）；Own = 1，Peer = 12/16 = 0.75；3 個 training seed 平均是 Own 0.333、Peer 0.250、R 0.083。(b) c = 13、(c) c = 25：M4、M6、M7 的 Own 與 Peer（點與 95% CI），每列下方是 R = Own − Peer [95% CI]，底部是 K = R(M7) − R(M4)。Policy SmolVLA，LIBERO-10；輸入 M4 = A + P、M6 = A + P + V₀、M7 = A + P + V₀ + Vₜ；評分 = 第 0 到 c − 1 次呼叫的 running max（130、250 個 environment step）；測試折分數，3 個 training seed 平均；c = 13 是 26,062 對 / 480 個場景 / 10 個任務，c = 25 是 15,466 對 / 340 個場景 / 10 個任務；95% CI 是 2,000 次在任務內以場景為單位的重抽。K 不是視覺增益。地位：探索性（v3 規格寫定）。

*Figure 2.* (a) One real pair of analysis A (KITCHEN_SCENE3, test fold 0, c = 13): failure i, success j and the other runs k, l of their initial states, labelled with M4 scores (training seed 0) and the noise seed of each run (ns); Own = 1, Peer = 12/16 = 0.75; over the 3 training seeds Own 0.333, Peer 0.250, R 0.083. (b) c = 13 and (c) c = 25: Own and Peer of M4, M6, M7 (point and 95% CI), with R = Own − Peer [95% CI] under each row and K = R(M7) − R(M4) below. Policy SmolVLA, LIBERO-10; inputs M4 = A + P, M6 = A + P + V₀, M7 = A + P + V₀ + Vₜ; score = running max over calls 0..c − 1 (130 and 250 environment steps); test-fold scores, mean of 3 training seeds; c = 13: 26,062 pairs / 480 scenes / 10 tasks, c = 25: 15,466 pairs / 340 scenes / 10 tasks; 95% CI from 2,000 resamples of whole scenes within task. K is not a visual gain. Status: exploratory, fixed in the v3 specification before its number.

**圖 3**（[`figures/fig3_visual_evidence.pdf`](figures/fig3_visual_evidence.pdf)）。(a) 自然輸入、within-scene 的 M6 − M4、M7 − M6、M7 − M4（第二階段的正式數字；c = 13 是 1,190 對 / 188 個場景 / 10 個任務，c = 25 是 815 對 / 151 個場景 / 10 個任務），灰帶是 ±3 points。(b) 分析 B 的 M7：Original、Matched、Reversed、Shared，c = 25 與 c = 13（c = 25 是 510 對 / 73 個場景，c = 13 是 816 對 / 106 個場景，都是 9 個任務），D = Matched − Reversed 寫在橫軸下方。(c) 錯配檢查：接受者與 donor 的動作、本體狀態距離，Matched 與 Reversed（同 b 的配對）。(d) 所有 B 配對與低錯配一半的 D（低錯配一半：c = 25 是 327 對 / 56 個場景，c = 13 是 542 對 / 87 個場景）；依事先寫定的規則，機制暫不判定（低錯配一半的區間包含 0）。Policy SmolVLA，LIBERO-10；c = Policy Call 數（c = 13 是 130 個 environment step，c = 25 是 250 步）；評分 = 第 0 到 c − 1 次呼叫的 running max；B 用接受者測試折的 frozen checkpoint，3 個 training seed 平均；95% CI 是 2,000 次在任務內以場景為單位的重抽。Matched、Reversed、Shared 用真實結局建立，是人為對照，不能部署，不作因果說法；加影像是否更好只看 (a)。地位：(a) 是第二階段附錄事先寫定的探索性數字，(b)–(d) 是 v3 規格寫定的探索性分析。

*Figure 3.* (a) Natural input, within scene: M6 − M4, M7 − M6 and M7 − M4 (phase-2 official numbers; c = 13: 1,190 pairs / 188 scenes / 10 tasks, c = 25: 815 pairs / 151 scenes / 10 tasks), grey band ±3 points. (b) Analysis B, M7: Original, Matched, Reversed and Shared at c = 25 and c = 13 (c = 25: 510 pairs / 73 scenes, c = 13: 816 pairs / 106 scenes, 9 tasks each), D = Matched − Reversed under the axis. (c) Mismatch check: receiver-donor distance of actions and proprioception, Matched vs Reversed (the pairs of b). (d) D for all B pairs and for the low-mismatch half (low half: c = 25 327 pairs / 56 scenes, c = 13 542 pairs / 87 scenes); by the rule fixed in advance the mechanism is not judged (the low-mismatch interval includes 0). Policy SmolVLA, LIBERO-10; c = policy calls (130 / 250 environment steps for c = 13 / 25); score = running max over calls 0..c − 1; B uses the frozen checkpoint of the receiver's test fold, mean of 3 training seeds; 95% CI from 2,000 resamples of whole scenes within task. Matched, Reversed and Shared are built with true outcomes: an artificial contrast, not deployable, no causal claim; whether images help is read only from (a). Status: (a) exploratory, fixed in the phase-2 addendum before its number; (b)–(d) exploratory, fixed in the v3 specification before its number.

## 6. π0.5 不能做分析 B

B 需要一個起點至少有兩次失敗與兩次成功，也就是至少 4 次重複。π0.5 的資料每個起點只有 3 次（`P-PI05-MAXREP`，500 個起點，`P-PI05-SCENES`），符合條件的起點數是 0（`P-PI05-B-SCENES`；來源 `complementarity/results/08_second_policy/pi05_cells.csv`）。所以 B 只在 SmolVLA 上做。π0.5 的自然輸入差值仍列在 N 區塊（`N-F-26-*`、`N-F-50-*`），例如 c = 50 時 M7 − M4 是 −0.110 [−0.192, −0.023]（`N-F-50-M7mM4`）。

## 7. 哪些是預先約定、哪些是探索性

| 結果 | 地位（`main_table.csv` 的 status） | id |
|---|---|---|
| 第一階段 Delta-Fusion、Delta-Vision | pre-registered primary of phase 1；正式讀法是「增益有限」 | `N-G-dfusion`、`N-G-dvision` |
| 第一階段 Random Visual Swap | pre-registered secondary of phase 1 | `N-G-swap-13`、`N-G-swap-25` |
| 第二階段的 within-scene / cross-scene 數字、π0.5 差值、One-Update | exploratory, fixed in the phase-2 addendum before its number；One-Update 的正式讀法是「暫不判定」 | `N-A-*`、`N-F-*`、`N-D-main` |
| v3 的 S、A、B 主要量與規格列出的敏感度 | exploratory, fixed in the v3 specification before its number | `S-*`、`A-*`、`B-*`、`P-*` 多數 |
| 時點差、A 的場景等權與任務等權、donor noise seed 的拆分、逐對正負號、逐任務 D、去掉 split 1、既有任務層級區間、running-mean 版的 STAC-Single | not pre-specified, descriptive；不支持任何結論 | 例如 `A-CUT-*`、`B-c25-D-NPAIRS-*`、`S-UNS-SAME-NOS1` |
| SAFE 論文的 STAC-Single 數字 | external reference (published value) | `S-STAC-PAPER-*` |

## 8. 檔案與重跑

| 檔案 | 內容 |
|---|---|
| [`main_table.csv`](main_table.csv) | 唯一的正式結果表：每個量一列（S、A、B、N、P 五個區塊），含 policy、輸入、cutoff、母體、評分、fold、配對 / 場景 / 任務數、值與區間、points、地位、讀法、來源檔與選取條件 |
| [`summary_values.json`](summary_values.json) | 由程式寫出的格式化數值，供文件引用；也列出圖 2、圖 3 畫出的每個數 |
| [`figures/`](figures/) | 圖 1（項目 S）、圖 2、圖 3（PDF 與 PNG） |
| [`checks.md`](checks.md) | 四個項目與整合程式的所有檢查：要求、量到的值、檔案 |
| [`manifest.json`](manifest.json) | 版本、輸入檔 sha256（取自各項目的 manifest）、訓練折與測試折的隔離、亂數種子、指令、計算成本、偏離與已修正的錯誤、輸出檔 sha256 |
| `foundation/`、`safe/`、`safe_by_task.csv`、`A/`、`B/` | 四個項目的結果檔；說明見 [`docs/experiments/10_final_v3/`](../../../docs/experiments/10_final_v3/README.md) |

重跑（在 server 的 mirror，只用 CPU，約 3 秒）：

```
source complementarity/env.sh
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_summary.py --out $COMP_WORK/out/final_1223_v3/summary --fig-out $COMP_WORK/out/final_1223_v3/figures
$COMP_PY -B complementarity/scripts/v3_summary.py --manifest $COMP_WORK/out/final_1223_v3/summary/run_info.json --out $COMP_WORK/out/final_1223_v3/summary
```

本機：`bash complementarity/tools/fetch_v3.sh summary` 與 `bash complementarity/tools/fetch_v3.sh figures`，再把 `summary/` 的四個檔移到 `audit/results/final_1223_v3/`。程式只讀 repo 中已追蹤的檔案，寫完表之後用新的讀取器逐列重選來源並比對；程式另外斷言幾個跨區塊的錨點與恆等式：c = 13 時 A 的 Own(M4/M6/M7) 等於第二階段的 cross-scene AUROC，以及 R = Own − Peer、K = R(M7) − R(M4)、D = Matched − Reversed。程式會自己在暫存資料夾再跑一次，逐位元比對 7 個輸出，不同就停止；結果寫在 `manifest.json` 的 `two_run_identical`。文件中的數字可以用 `--check-docs` 檢查：每個小數都必須等於 `main_table.csv` 的某個格式化值。
