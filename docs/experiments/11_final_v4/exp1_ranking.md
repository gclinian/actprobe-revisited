# V4 實驗一（E1）：在 BCE 之外加入同起點的 Pairwise Ranking Loss

**地位：探索性（exploratory）。** E1 是在看過 Mid（c = 25）的移動量分析與影像替換結果之後才提出的追問，重用同一批 rollout，只做 c = 25。設定、檢查與判讀規則寫在 [`docs/plan/PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md)（第 2、3、5–8 節），在任何 V4 模型訓練之前 commit。**先前的結果、文件、規則與判讀都不因 E1 而改變**；V3 的答案（BCE 訓練下自然輸入的 M7 − M4 沒有確立）仍是 BCE 之下的結論，E1 的數字與它並列，不取代它。

所有數字都是同場景 AUROC 或其差值，以 points（AUROC × 100）表示，方括號是 95% 區間；每個數字後面的代號是 [`audit/results/final_1223_v4/e1/table_e1.csv`](../../../audit/results/final_1223_v4/e1/table_e1.csv) 的 `id`。points 由未進位的值進位一次。

## 1. 結果

- **主要量 I 依事先寫定的規則「暫不判定」。** I = G(Hybrid) − G(BCE) = +1.0 [−2.8, +5.2]（`V4-E1-I`），G = M7 − M4。原因是任務內置換標籤的控制沒有通過差值條件：用打亂的標籤訓練時，Hybrid 之下的 M7 − M4 是 −6.2 [−11.2, −1.1]（`V4-E1-PERM-G-HYB`），置換標籤下的 I 是 −7.0 [−12.7, −1.2]（`V4-E1-PERM-I`），兩者的區間都不包含 0。依第 3.5 節，G(Hybrid) 與 I 都記為「暫不判定」，第 3.7 節的判讀表不套用。數字照樣報告。
- **G(Hybrid) 也「暫不判定」。** 數值是 −2.1 [−6.5, +2.3]（`V4-E1-G-HYB`）；BCE 之下是 −3.1 [−7.7, +1.3]（`V4-E1-G-BCE`）。
- **三個模型在 Hybrid 下的同場景 AUROC**：M4 70.4 [65.8, 74.8]（`V4-E1-HYB-M4`）、M6 64.0 [59.7, 68.2]（`V4-E1-HYB-M6`）、M7 68.3 [63.9, 72.6]（`V4-E1-HYB-M7`），都高於 50（隨機）。BCE 之下是 69.6、63.1、66.4（`V4-E1-BCE-M4`、`-M6`、`-M7`，即既有的 OOF 分數）。
- **各模型本身的變化（Hybrid − BCE）**：Δ4 = +0.9 [−2.5, +4.0]（`V4-E1-D4`），可以解讀，與 0 無法區分；Δ7 = +1.9 [−0.8, +4.5]（`V4-E1-D7`），因置換控制的條件 (d) 未成立而「暫不判定」；Δ6 = +0.9 [−1.9, +3.6]（`V4-E1-D6`）沒有對應的置換控制，只作描述，與 0 無法區分。
- **內部對照**：J = G(SS-c) − G(ST-c) = −2.4 [−6.3, +1.7]（`V4-E1-J`），無法區分；因為沒有走到判讀表的第 1–3 步，J 只並列，不用來歸因。
- 不能從 E1 得出「換成同起點的 Ranking 目標會改變影像增益」或「不會改變」；也不能寫「Vision 無用」。

## 2. 做了什麼、在哪裡、何時、多久

- **模型與資料**：`MonitorLSTM`，組別 M4（A + P）、M6（A + P + V0，第二個影像欄重複放 V0）、M7（A + P + V0 + Vt）；`dataset.npz` 的 3,000 筆 episode；5 折（`rq3_data.make_split`）× 3 個 training seed × 四格設定（lr ∈ {1e-3, 3e-4} × weight decay ∈ {1e-4, 1e-2}）；c = 25。
- **Hybrid**：每個 optimizer step 用原本的 64 筆 BCE batch，另外抽 16 對同場景、一敗一成的訓練配對（第 3.2 節的抽法，種子 20261222）；loss = BCE + 0.5 × R，R = 各對 softplus(s_success − s_failure) 的平均，s = 該 episode 在 call 0..24 的最大 logit（RankNet 的成對損失）。Early stopping 與選模只看 validation BCE。測試分數仍是 sigmoid 的 running max。
- **符號**：BCE = 原本只用逐次 masked BCE 的訓練（這裡用既有的 OOF 分數，見第 3 節 C1）；λ = 0 = 新程式關掉 Ranking 項，與原程式逐位元相同；SS-c、ST-c 見第 6 節；perm = 任務內置換標籤（train、validation 各自打亂，種子 20261220）；bern = Bernoulli 標籤（每個部分、每個任務的真實失敗率，種子 20261221）。
- **訓練次數**：Hybrid M4、M6、M7 180 次；SS-c 與 ST-c（M4、M7）240 次；perm 與 bern 標籤下的 Hybrid 與 λ = 0（M4、M7）480 次；C1 (ii) 的 λ = 0（M4、M7，fold 0、seed 0）8 次。合計 908 次（`fits.csv`、`manifest.json`）。BCE 欄沿用既有分數，所以第 2 節的同裝置 λ = 0 重訓（180 次）沒有執行。
- **裝置**：全部 908 次都在 server B 的 RTX 3090（與既有 run 同一台 server、同一型號的 GPU；各組訓練用哪一張的證據不同，精確的說法見第 12 節 (d)），`setup_torch(1)`（關閉 TF32、1 個執行緒），4 個 worker 共用一張 GPU（888 次在 index 1；`fits.csv` 的 `gpu` 欄全部是 RTX 3090）。單元測試、C1 (i)、配對池與評估只用 CPU。server B 有兩張 RTX 3090，index 0 是已知故障、永遠不用的那張；計時以外的全部訓練（Hybrid、SS-c、ST-c、置換與 Bernoulli 標籤，888 次）由工作區的啟動腳本以 `CUDA_VISIBLE_DEVICES=1` 執行（沒有設定 `CUDA_DEVICE_ORDER`）。C1 (ii) 與計時（20 次）的 log 沒有記錄 index；計時的 12 次已在 index 1 上重訓並逐位元核對（第 14 節）。E1 執行期間的 log（`$COMP_WORK/logs/v4_e1_*.log`）**沒有** `nvidia-smi` 的放置紀錄。C1 (ii) 與查核者重訓的模型用的是正常的那張 GPU，證據是：C1 (ii) 的 8 個 λ = 0 模型與既有儲存的分數逐位元相同；查核者在 `CUDA_VISIBLE_DEVICES=1` 上（以 `nvidia-smi` 確認程序在 index 1）重訓兩組既有的模型（Hybrid M7、ST-c M4，fold 2、seed 1，四格設定），8 個模型與存檔逐位元相同（[`v4_e1_code.md`](../05_audit/v4_e1_code.md) 第 4 節）。計時的 12 次（Hybrid M4、M6、M7，fold 0、seed 0）沒有記錄 GPU index，沒有直接證據；之後在 index 1 上重訓，12 個模型與存檔逐位元相同（第 14 節）。所以現在 908 次都有證據不是出自故障的那張：888 次在 index 1 上啟動；其餘 20 次（C1 (ii) 8 次、計時 12 次）沒有記錄 index，但都與正常那張 GPU 的結果逐位元相同。（2026-12-19 查核後補充，見第 11、12、13、14 節。）
- **時間（台北時間 2026-12-19）**：
  - 14:42 配對池與 C3（CPU，數秒）；14:42–14:46 C2 單元測試（53 秒）與 C1 (i)（178 秒）。
  - 14:47:42–14:48:09 C1 (ii) 的 8 次訓練；14:49 依 C1 (ii) 決定 BCE 欄的來源，寫進計畫第 8 節並 commit（`25d2bf1`），早於任何 Hybrid 模型。
  - 14:50:03–14:50:38 計時（Hybrid 的 M4、M6、M7，fold 0、seed 0，12 次，35 秒）。
  - 14:51:49–15:23:51 全部訓練（32 分鐘）：Hybrid 到 14:58:28，SS-c 與 ST-c 到 15:08:32，置換與 Bernoulli 標籤到 15:23:51。順序在 14:49 的計畫紀錄中事先寫定。
  - 15:25:05 評估（`v4_eval.py`，只跑一次，10 秒）。
  - 908 次訓練各自的訓練時間加總 114.8 分鐘（`checks.md`）；每次的中位數 4.1–10.2 秒，依 arm、標籤做法與組別而定（4.1 秒是 C1 (ii) 的 `bce0.true.M7`，只有 4 次訓練）。計畫的估計（純訓練 1.5–2 個 GPU 小時）與加總相近；4 個 worker 並行，實際只花約 32 分鐘（14:51:49–15:23:51）。

## 3. 檢查

| 代號 | 結果 | 量到的值 |
|---|---|---|
| C1 (i) | 通過 | CPU、`setup_torch(1)`、lr 1e-3、wd 1e-4、3 個 epoch、fold 0、seed 0：M4 與 M7 的新程式 λ = 0 與 `rq3_train.fit_lstm` 每個 epoch 的 train 與 validation loss、3,000 筆的每次呼叫分數都逐位元相同（最大差 0）；Hybrid 的初始權重與 λ = 0 逐位元相同（sha1 相同）。`c1_cpu.json` |
| C1 (ii) | 通過（逐位元） | RTX 3090、四格設定、M4 與 M7：8 個模型的 test 分數與既有儲存的分數最大絕對差 0.0；3,000 筆的逐次分數也完全相同；每個 epoch 的 loss 相同；選出的設定相同（M4、M7 都是 lr 1e-3、wd 1e-4）。`c1_gpu.json` |
| C2 | 通過 | 10 項單元測試全部通過（查核後增為 13 項，全部通過，見第 11 節 (f)），可以失敗的 8 項也在必須失敗的輸入上確實失敗（`unit_tests.json`）：兩端分數相同時 R = log 2；提高失敗端分數 R 下降、降低則上升；padding 的 logit 不會成為最大值；864,000 筆抽出的配對 0 筆不合格（同場景、同折 train、都在 E、都有 25 次呼叫、一敗一成；三種標籤）；fold 0、seed 0 的 100 個 epoch 共 48,000 次抽樣，98 個場景各被抽中 432–541 次，卡方檢定 p = 0.068（≥ 0.001）；抽樣只取決於 (fold, seed, epoch) 與標籤；重配後 0 對跨任務、0 對同場景，每個 epoch 成功端的出現次數不變；把「無法重配」的標記強制設為空時，SS-c 與 Hybrid 逐位元相同（M4、CPU、3 個 epoch）；置換標籤後各部分各任務的失敗數不變、test 標籤是 NaN、與組別無關。另外由 `fits.csv` 確認：同一 (arm, 標籤, fold, seed) 的抽樣 sha1 只有一個；同一 (標籤, fold, seed) 的 `y_fit_sha` 只有一個；同一 (標籤, 組別, fold, seed, 設定) 在各 arm 的初始權重相同。 |
| C3 | 通過 | 五折、三種標籤：訓練與 validation 配對池的場景都不在 test 場景；seed 0–2、epoch 0–99 的抽樣全部是該折 train 的 episode；三種標籤的 test 標籤都是 NaN（`c3.json`）。真實標籤的訓練池（`pair_pool.csv`）：98、106、102、91、86 個場景，524、562、561、495、461 對，與計畫寫定前的盤點相同；validation 池 23、27、21、23、27 個場景，121、157、111、124、144 對。置換與 Bernoulli 標籤下的池較大（162–187 個場景，907–1,055 對），沒有空的池。 |
| C4 | 未通過差值條件 | 見第 5 節：(a) 成立；(b)、(c) 未成立；(d) M4 成立、M7 未成立。 |
| C5 | 通過 | `comp.pairs.build_pairs(25)` 是 815 對、151 個場景、10 個任務；由既有 OOF 分數重算的 `A-25-wi-M4`、`-M6`、`-M7`、`-M7mM4`、`-M7mM6`、`-M6mM4`（點估計與區間上下界）與正式結果表最大差 3.7e-16（門檻 1e-9）。`checks.md` |

**BCE 欄的來源**：C1 (ii) 逐位元重現，所以依第 2 節，BCE 欄、Δ 與 I 都用既有的 OOF 分數（`comp.v3.oof(group, 25)`）。這個決定在 14:49 寫進計畫第 8 節並 commit，當時還沒有訓練任何 Hybrid 模型。

## 4. 主表（真實標籤，815 對）

| 模型 | BCE（既有 OOF） | Hybrid | Δ = Hybrid − BCE |
|---|---|---|---|
| M4 | 69.6 [64.9, 74.0]（`V4-E1-BCE-M4`） | 70.4 [65.8, 74.8]（`V4-E1-HYB-M4`） | +0.9 [−2.5, +4.0]（`V4-E1-D4`） |
| M6 | 63.1 [58.8, 67.6]（`V4-E1-BCE-M6`） | 64.0 [59.7, 68.2]（`V4-E1-HYB-M6`） | +0.9 [−1.9, +3.6]（`V4-E1-D6`） |
| M7 | 66.4 [61.6, 71.0]（`V4-E1-BCE-M7`） | 68.3 [63.9, 72.6]（`V4-E1-HYB-M7`） | +1.9 [−0.8, +4.5]（`V4-E1-D7`） |

| 差值 | BCE | Hybrid | Hybrid − BCE |
|---|---|---|---|
| G = M7 − M4 | −3.1 [−7.7, +1.3]（`V4-E1-G-BCE`） | −2.1 [−6.5, +2.3]（`V4-E1-G-HYB`） | **I = +1.0 [−2.8, +5.2]（`V4-E1-I`）** |
| M7 − M6 | +3.3 [−1.1, +7.5]（`V4-E1-BCE-M7mM6`） | +4.3 [−0.1, +8.5]（`V4-E1-HYB-M7mM6`） | +1.0 [−2.7, +4.7]（`V4-E1-CHG-M7mM6`） |
| M6 − M4 | −6.4 [−10.6, −2.1]（`V4-E1-BCE-M6mM4`） | −6.4 [−10.3, −2.6]（`V4-E1-HYB-M6mM4`） | 0.0 [−4.3, +4.2]（`V4-E1-CHG-M6mM4`） |

BCE 欄的六個數就是正式結果表的 `A-25-wi-*`（C5）。Δ4 與 Δ6 的點估計相同（+0.9，都是 7/815 的配對值變化），是巧合。M6 − M4 的變化點估計在數值上是 0（−6e−18，浮點誤差）；報告的巨集保留原始值的正負號，印成 −0.0（`V4-E1-CHG-M6mM4`）。

## 5. 置換標籤的控制（第 3.5 節，C4）

每一列都是用打亂的標籤訓練、以真實標籤的 815 對評估。

| 量 | 任務內置換（perm） | Bernoulli（bern，只作診斷） |
|---|---|---|
| Hybrid M4 | 52.7 [49.3, 56.2]（`V4-E1-PERM-HYB-M4`） | 50.7 [47.0, 54.3]（`V4-E1-BERN-HYB-M4`） |
| Hybrid M7 | 46.5 [42.9, 49.98]（`V4-E1-PERM-HYB-M7`） | 48.1 [44.6, 51.4]（`V4-E1-BERN-HYB-M7`） |
| λ = 0 M4 | 50.1 [47.0, 53.4]（`V4-E1-PERM-BCE0-M4`） | 53.3 [49.6, 57.0]（`V4-E1-BERN-BCE0-M4`） |
| λ = 0 M7 | 50.9 [47.2, 54.4]（`V4-E1-PERM-BCE0-M7`） | 48.7 [45.2, 52.1]（`V4-E1-BERN-BCE0-M7`） |
| G(Hybrid) = M7 − M4 | −6.2 [−11.2, −1.1]（`V4-E1-PERM-G-HYB`） | −2.6 [−7.9, +2.3]（`V4-E1-BERN-G-HYB`） |
| G(λ = 0) | +0.8 [−3.9, +5.2]（`V4-E1-PERM-G-BCE0`） | −4.6 [−9.6, +0.5]（`V4-E1-BERN-G-BCE0`） |
| I = G(Hybrid) − G(λ = 0) | −7.0 [−12.7, −1.2]（`V4-E1-PERM-I`） | +2.0 [−3.5, +7.1]（`V4-E1-BERN-I`） |
| M4：Hybrid − λ = 0 | +2.7 [−1.0, +6.3]（`V4-E1-PERM-D4`） | −2.5 [−6.1, +1.1]（`V4-E1-BERN-D4`） |
| M7：Hybrid − λ = 0 | −4.3 [−8.5, −0.02]（`V4-E1-PERM-D7`） | −0.5 [−4.6, +3.4]（`V4-E1-BERN-D7`） |

Hybrid M7（perm）的區間上界是 0.49980，M7 的 Hybrid − λ = 0（perm）的上界是 −0.00019（0–1 尺度），進位到一位小數會印成 50.0 與 −0.0，所以這兩格多寫一位。

**條件**（都用任務內置換的結果）：

- (a) 水準條件：Hybrid M4 的區間下界 49.3、M7 的下界 42.9，都不高於 50。**成立。**（M7 的區間上界低於 50，置換標籤下的 Hybrid M7 低於隨機；這不違反 (a)，但列在這裡。）
- (b) 差值條件：G(Hybrid) 的區間 [−11.2, −1.1] 不包含 0。**未成立。**
- (c) 主要量的差值條件：I 的區間 [−12.7, −1.2] 不包含 0。**未成立。**
- (d) 模型本身的變化：M4 的 Hybrid − λ = 0 區間 [−1.0, +6.3] 包含 0，**成立**；M7 的區間 [−8.5, −0.02] 不包含 0，**未成立**。

**Bernoulli 的診斷**：第 3.5 節第 2 點只在 (a) 未成立時使用。(a) 成立，所以不做診斷，Bernoulli 的數字只並列，也不寫「若只看差值條件」的第二種讀法。

## 6. 內部對照：同任務、不同起點的 Ranking（第 3.6 節）

SS-c 與 ST-c 用與 Hybrid 相同的抽樣清單，去掉被標為「無法重配」的抽樣之後，SS-c 保留原來的同場景配對，ST-c 把成功端在同任務內循環位移、配到不同場景的失敗端。兩支的 BCE 部分、step 數、每個 step 的配對數與每筆 episode 在兩端的出現次數都相同。

| 量 | 值 |
|---|---|
| SS-c M4 / M7 | 69.8 [65.2, 74.3]（`V4-E1-SSC-M4`） / 67.6 [62.8, 72.2]（`V4-E1-SSC-M7`） |
| ST-c M4 / M7 | 69.5 [64.7, 74.0]（`V4-E1-STC-M4`） / 69.7 [65.3, 74.1]（`V4-E1-STC-M7`） |
| G(SS-c) | −2.2 [−6.8, +2.4]（`V4-E1-G-SSC`） |
| G(ST-c) | +0.2 [−4.2, +4.5]（`V4-E1-G-STC`） |
| **J = G(SS-c) − G(ST-c)** | **−2.4 [−6.3, +1.7]（`V4-E1-J`）**，無法區分 |
| G(ST-c) − G(BCE) | +3.4 [−0.6, +7.7]（`V4-E1-G-STCmBCE`），無法區分 |
| SS-c − ST-c：M4 / M7 | +0.3 [−2.9, +3.4]（`V4-E1-SSCmSTC-M4`） / −2.1 [−4.4, +0.1]（`V4-E1-SSCmSTC-M7`），都無法區分 |

**被去掉的比例**：每一折的訓練池都有任務只剩 1 個場景（fold 0–3 各 1 個任務，fold 4 有 2 個；fold 3 另有一個任務在池中沒有場景；`pair_pool.csv`），它們的抽樣全部被標為無法重配；有三或四個場景的任務在某個 epoch 中若有一個場景占該任務超過一半的抽樣，也會捨去一小部分（0.4%–3.5%，見第 13 節 (d)）。以 seed 0–2、epoch 0–99 的完整抽樣清單計算，五折被去掉的比例是 1.1%、1.0%、1.1%、1.2%、2.4%（`V4-E1-DROP-SHARE-F0` 到 `-F4`）；SS-c 與 ST-c 實際跑過的 epoch 中是 1.3%（`V4-E1-DROP-SHARE-RUN`）。每任務的比例在 `pair_pool.csv` 的 `repair_dropped_share` 欄。

## 7. 判讀（先第 3.5 節，再第 3.7 節，逐步套用）

**第 3.5 節判讀第 1 點**（原文）：「G(Hybrid) 可以解讀的條件是 (a) 與 (b) 都成立；I 可以解讀的條件是 (a)、(b)、(c) 都成立；Δ4、Δ7 可以解讀的條件是對應模型的 (a) 與 (d) 成立。任何一項未成立，該量記為「暫不判定」，數字照樣報告。」

- G(Hybrid)：(a) 成立、(b) 未成立 → **暫不判定**。
- I：(b)、(c) 未成立 → **暫不判定**。
- Δ4：(a) 與 M4 的 (d) 成立 → 可以解讀。
- Δ7：M7 的 (d) 未成立 → **暫不判定**。

**第 3.5 節判讀第 2 點**：(a) 成立，不需要 Bernoulli 的診斷。

**第 3.7 節**（原文）：「G(Hybrid)「暫不判定」時，I 也「暫不判定」，不套用下表。」→ **判讀表的七個步驟都不套用**。可以寫的只有：

- Δ4 = +0.9 [−2.5, +4.0]（`V4-E1-D4`）：加入同起點 Ranking 項之後，M4 本身的同場景 AUROC 與 BCE 之下**無法區分**。
- G(Hybrid)、I、Δ7 暫不判定；它們的數值（第 4 節）照樣報告，但不寫高於、低於或無法區分的讀法。
- M6（步驟之外，只描述）：Hybrid 之下 M7 − M6 = +4.3 [−0.1, +8.5]（`V4-E1-HYB-M7mM6`），無法區分；M6 − M4 = −6.4 [−10.3, −2.6]（`V4-E1-HYB-M6mM4`），低於 0。兩者相對 BCE 的變化都無法區分（`V4-E1-CHG-M7mM6`、`V4-E1-CHG-M6mM4`）。Δ6 = +0.9 [−1.9, +3.6]（`V4-E1-D6`）沒有置換控制，只作描述，無法區分。
- J（原文：「J 只在步驟 1、2、3（lo(I) > 0）時用來歸因……其他步驟下 J 只並列」）：沒有走到判讀表，J = −2.4 [−6.3, +1.7] 只並列。
- 「V3 的答案（自然輸入的 M7 − M4 沒有確立）是 BCE 訓練下的結論。G(Hybrid) 是另一個訓練目標下的探索性結果；兩者並列，不互相取代。」

**置換控制失敗的樣子**（描述，不是新的判讀；2026-12-19 16:22 改寫，見第 12 節）：在這一組置換（每個 fold 與 seed 各一次）下，Hybrid 的 M7 與 λ = 0 的 M7 之差低於 0（−4.3），M4 的差無法區分（+2.7），所以置換標籤下的 G(Hybrid) 與 I 的區間都不包含 0（都低於 0）。這組置換不含 run 層級的成敗資訊（各部分各任務的失敗數保留）。控制失敗只讓 G(Hybrid)、I、Δ7 暫不判定，不是支持或反對訓練目標有效果的證據；控制的區間只重抽場景，不含置換與訓練的變異。Bernoulli 標籤下同樣的量（`V4-E1-BERN-G-HYB`、`V4-E1-BERN-I`、`V4-E1-BERN-D7`）都無法與 0 區分，但依規則 Bernoulli 只作診斷，不改變上面的判定。

## 8. 不能說的話

- 不能說加入同起點 Ranking 項「提升」「降低」或「沒有改變」影像增益（I 暫不判定）。
- 不能說 Hybrid 之下 M7 高於、低於或等於 M4（G(Hybrid) 暫不判定）；也不能說 M7 本身因 Hybrid 而進步（Δ7 暫不判定）。
- 不能把任何變化歸因於「同起點」（判讀表沒有套用；J 無法區分）。
- 不能寫「Vision 無用」，也不能把「無法區分」寫成「相同」。Δ4 無法區分只表示在 815 對上看不出 M4 的變化，區間 [−2.5, +4.0] 仍包含幾個 points 的提升或下降。
- 不能用 E1 改寫 V3 或更早的任何判讀。E1 只有 c = 25、一種 λ（0.5）、一種配對數（16）、一種 grid；沒有調整這些設定，不能假設結果在其他設定下也成立。

## 9. 偏離與執行者的決定

計畫沒有寫死、由執行者在任何 E1 的 test 數字之前決定的。第 1–5 點也記在 `manifest.json` 的 `deviations`；第 6–8 點只記在本文件（`manifest.json` 由那一次評估寫出，沒有為了補記而重跑）：

1. `pair_pool.csv` 的「無法重配」比例，以 seed 0–2、epoch 0–99 的完整抽樣清單計算（抽樣清單與組別、設定、early stopping 無關）；`fits.csv` 另記每次 SS-c、ST-c 訓練實際跑過的 epoch 中被去掉的筆數（`n_dropped_run`、`n_draws_run`）。
2. `fits.csv` 的 `val_rank_loss` 是被選中的 epoch（validation BCE 最低）的 validation Ranking Loss；逐 epoch 的值在 `histories.json.gz`。
3. `fits.csv` 的 `sched_sha1` 是該 arm 在 epoch 0–99 的 (失敗端, 成功端, 是否保留) 的 sha1，所以同一 (arm, 標籤, fold, seed) 的各組別、各設定應該相同（C2 確認相同）。
4. C1 (ii) 依計畫比較 fold 0 的 600 筆 test 分數（running max）；`c1_gpu.json` 另列 3,000 筆逐次分數的最大差（也是 0）。
5. 某個 step 沒有保留的配對（SS-c、ST-c）時，不做配對的 forward（R = 0），所以不消耗那個 step 的 dropout 亂數。實際上沒有空的配對池。
6. 程式的三處修正，都在相關數字出現之前、與結果方向無關，也都不涉及定義、門檻或規則：(i) `c1gpu` 讀既有 M4 模型的 meta 時缺少 `y_fit_sha` 欄位而停止（改為容許缺欄，commit `4d45a55`，14:49:05）；(ii) `v4_eval.py` 讀回分數表時改用 round-trip 浮點解析（commit `72951f2`，14:53:09，訓練進行中）；(iii) `v4_eval.py` 遇到只有 fold 0、seed 0 的 C1 (ii) λ = 0 模型時會停止，改為略過不完整的組合（commit `5e700ec`，15:24:50）。正式評估之前，`v4_eval.py` 曾在真實的模型目錄上被叫起一次（訓練結束的 15:23:51 之後、`5e700ec` 之前）：它在選模之後、計算任何 test 分數的配對值之前就停止，停止前只會寫出 `fits.csv`、`histories.json.gz`、`selected.csv`（只有 validation 的量）；修正後評估只跑一次（15:25:05），所有 test 數字都來自這一次。另外，訓練期間曾在另一個 scratch 目錄以隨機分數的合成模型檔試跑評估程式，輸出已刪除。
7. C1 (ii) 的 8 個 λ = 0 模型留在 `fits.csv`（arm = `bce0`、labels = `true`），不進入任何估計量。
8. 計畫寫「置換標籤的訓練：Hybrid 的 M4、M7 以及 λ = 0 的 M4、M7」；組內原始規劃只要求 Hybrid 的 M4、M7 做任務內置換。這裡照計畫執行（多了 λ = 0 的對應版本與 Bernoulli 標籤）。

除此之外沒有偏離：λ、配對數、grid、seed、子集、門檻與判讀規則都沒有在看到結果之後更動。

## 10. 檔案與重跑

結果檔（`audit/results/final_1223_v4/e1/`）：`table_e1.csv`（本文件所有數字，欄位同 `audit/results/final_1223_v3/main_table.csv`，id 以 `V4-E1-` 開頭）、`estimates.csv`（同樣的估計，另有任務層級重抽的區間，只供參考）、`by_pair.csv.gz`（815 對的配對值，每個 arm × 標籤 × 組別 × seed 一欄，欄名如 `hybrid.true.M7.s0`；`stored.true.*` 是既有 OOF 分數）、`oof_scores.csv.gz`（每筆 episode 的 OOF 分數，列號 = `dataset.npz` 的順序）、`selected.csv`、`fits.csv`、`histories.json.gz`、`pair_pool.csv`、`readings.json`、`checks.md`、`unit_tests.json`、`c1_cpu.json`、`c1_gpu.json`、`c3.json`、`manifest.json`。`readings.json` 對「暫不判定」的量仍保留區間的用詞（例如 `Delta_words` 的 D7、`G_HYB_word`、`I_word`），那只描述區間；正式的判定是它的 `interpretable` 欄。加上正式判定的結果表是 [`audit/results/final_1223_v4/v4_table.csv`](../../../audit/results/final_1223_v4/v4_table.csv)（第 11 節）。

程式：`complementarity/src/comp/v4_train.py`（訓練函式 `fit_v4`、配對池、抽樣、重配、標籤）、`complementarity/scripts/v4_run.py`（`pools`、`train`、`c1gpu`）、`v4_tests.py`（C2 與 C1 (i)）、`v4_eval.py`（評估與結果檔）、`complementarity/tools/fetch_v4.sh`。

在 server 上，於 mirror 目錄 `source complementarity/env.sh`；每次 GPU 工作前先在本機跑 `bash complementarity/tools/gpu_status.sh 6000`，用 RTX 3090 那一列。

```bash
P="nice -n 10 $COMP_PY -B"
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_run.py pools            # pair_pool.csv, c3.json
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_tests.py                 # C2 -> unit_tests.json
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_tests.py --c1            # C1 (i) -> c1_cpu.json
export CUDA_VISIBLE_DEVICES=<RTX 3090 index>
$P complementarity/scripts/v4_run.py train --arms bce0 --labels true --groups M4,M7 --folds 0 --seeds 0 --workers 4
$P complementarity/scripts/v4_run.py c1gpu                                      # C1 (ii) -> c1_gpu.json
$P complementarity/scripts/v4_run.py train --arms hybrid --labels true --groups M4,M6,M7 --workers 4
$P complementarity/scripts/v4_run.py train --arms ssc,stc --labels true --groups M4,M7 --workers 4
$P complementarity/scripts/v4_run.py train --arms hybrid,bce0 --labels perm,bern --groups M4,M7 --workers 4
CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_eval.py --bce-source stored
# 本機：bash complementarity/tools/fetch_v4.sh e1
```

模型檔在 `$COMP_WORK/v4/e1/models/<arm>-<labels>-<group>-c25-f<fold>-s<seed>-<cfg>.{npz,pt}`（npz 內有 meta、逐次分數、part、`keys_sha`）。在同一張 RTX 3090 上重訓應逐位元相同（C1 (ii) 對 λ = 0 確認過）。

## 給組員的人工核對

計畫第 6 節要求由組員（不是 agent）從逐對檔重算一格與 I。只需要 Python 標準函式庫與 `audit/results/final_1223_v4/e1/by_pair.csv.gz`：

```python
import csv, gzip
rows = list(csv.DictReader(gzip.open("audit/results/final_1223_v4/e1/by_pair.csv.gz", "rt")))

def m(r, key):  # one pair: mean of the 3 training seeds' pair values (1, 0.5 or 0)
    return sum(float(r[f"{key}.s{s}"]) for s in range(3)) / 3

n = len(rows)
auc_h7 = sum(m(r, "hybrid.true.M7") for r in rows) / n
I = sum((m(r, "hybrid.true.M7") - m(r, "hybrid.true.M4"))
        - (m(r, "stored.true.M7") - m(r, "stored.true.M4")) for r in rows) / n
print(n, len({r["scene"] for r in rows}), auc_h7, I)
```

預期輸出：`815 151 0.6830265848670756 0.010224948875255623`，即 Hybrid M7 的同場景 AUROC 68.3（`V4-E1-HYB-M7`）與 I = +1.0（`V4-E1-I`）。區間需要 2,000 次重抽的權重（`comp.pairs.boot_weights()`），不在這個核對的範圍內。

## 11. 查核後的修正（2026-12-19 15:58，台北時間）

兩份獨立查核（[`v4_e1_numbers.md`](../05_audit/v4_e1_numbers.md)：數字；[`v4_e1_code.md`](../05_audit/v4_e1_code.md)：程式與流程）都判定**通過**。依它們的 minor 與 nit，本文件做了下列修正。**沒有任何數字、讀法或判定改變**；E1 的結果檔除了 `unit_tests.json`（由測試程式重新產生）之外都沒有更動。

- (a) 偏離紀錄：第 9 節原本寫八點「也記在 `manifest.json` 的 `deviations`」，實際上 `manifest.json` 只有第 1–5 點。已改成「第 1–5 點也記在 `manifest.json`；第 6–8 點只記在本文件」。`manifest.json` 沒有為此重跑。
- (b) 第 9 節第 6 點：改成三處程式修正，補上 `72951f2`（14:53:09，評估讀回分數表時的 round-trip 浮點解析）；並記錄正式評估之前那一次在真實模型目錄上被叫起、在任何 test 配對值出現之前就停止的評估（15:23:51 之後、15:24:50 的 `5e700ec` 之前），以及訓練期間在 scratch 目錄用隨機分數的合成模型檔做的試跑（輸出已刪除）。test 數字只來自 15:25:05 的那一次評估。
- (c) 第 2 節「裝置」：計時以外的訓練以 `CUDA_VISIBLE_DEVICES=1` 執行（server B 的 index 1；index 0 是已知故障的那張，不用）；E1 執行期間的 log 沒有 `nvidia-smi` 的放置紀錄，C1 (ii) 與計時的 log 也沒有記錄 index。用的是正常的那張 GPU，證據是 C1 (ii) 的逐位元重現，以及查核者在 index 1（以 `nvidia-smi` 確認放置）重訓 8 個既有模型的逐位元重現。
- (d) 第 2 節：每次訓練時間的中位數 4.1–10.2 秒，是依 arm、標籤做法與組別分組的範圍（原文寫「依 arm 與組別」）。
- (e) `readings.json` 對暫不判定的量（G(Hybrid)、I、Δ7）仍保留區間的用詞（`G_HYB_word`、`I_word`、`Delta_words` 的 D7）；那些字只描述區間，正式判定是 `interpretable` 欄。`readings.json` 不改（它是那一次評估的輸出）。正式結果表 [`audit/results/final_1223_v4/v4_table.csv`](../../../audit/results/final_1223_v4/v4_table.csv) 由 `complementarity/scripts/v4_summary.py` 從 `table_e1.csv` 與 `readings.json` 機械地產生：數字欄逐字照抄；G(Hybrid)、I、Δ7 的 `reading` 改成 `not judged (label-permutation control, section 3.5: condition not met)`，並寫出未成立的條件（G(Hybrid)：(b)；I：(b)、(c)；Δ7：M7 的 (d)）；Δ6 與 M6 的各列在 `note` 標為 descriptive（沒有置換控制）；內部對照的各列（含 J）標為 listed only（判讀表沒有套用）；置換標籤的各列保留區間用詞（描述控制本身）；Bernoulli 的各列標為 listed only。
- (f) 單元測試：`complementarity/scripts/v4_tests.py` 新增三項，各自與一段照計畫文字獨立寫成的程式比對（不呼叫 `comp.v4_train`），訓練程式沒有改：
  - 測試 10：配對抽樣（第 3.2 節）逐對比對 6 組 (fold, seed, epoch)，其中 5 組 fold ≠ seed，所以能抓到「抽樣種子中 fold 與 seed 對調」；
  - 測試 11：Bernoulli 標籤（第 3.5 節）五折 × seed 0–2 逐筆比對，能抓到「失敗率合併 train 與 validation 計算」；
  - 測試 12：真實抽樣上的同任務重配（第 3.6 節；五折 × seed 0–2 × epoch 0–19，300 個 epoch），「無法重配」的集合與重配後的成功端逐筆比對，能抓到「丟棄最前而不是最後的 2b − m 筆」。
  - 在 server B 以 CPU 重跑（`CUDA_VISIBLE_DEVICES=""`）：13 項全部通過（50.7 秒）；先前的 10 項在 `unit_tests.json` 中的內容與 E1 執行時完全相同。另外在工作區的 scratch 目錄（`audit_tmp/v4_int_tools/`，不進版控）只在程序內替換函式，做了三種突變：每一項新測試都在它對應的突變上失敗，在未突變的程式上通過。
- (g) 查核紀錄：[`../05_audit/v4_e1_numbers.md`](../05_audit/v4_e1_numbers.md)、[`../05_audit/v4_e1_code.md`](../05_audit/v4_e1_code.md)。正式結果表：[`audit/results/final_1223_v4/v4_table.csv`](../../../audit/results/final_1223_v4/v4_table.csv)（`python3 -B complementarity/scripts/v4_summary.py`，`--check` 自我檢查）；報告用的數字巨集 `docs/report/v4_numbers.tex`（`complementarity/scripts/v4_report_numbers.py`）；E1 的圖 `docs/report/fig/fig_v4_e1.pdf`（`complementarity/scripts/v4_figure.py --figures main,e1`，數值在 `audit/results/final_1223_v4/figures/values.json`）。重建的步驟見本資料夾的 [`README.md`](README.md)。

## 12. 整合查核後的修正（2026-12-19 16:22，台北時間）

報告草稿整合 E1 之後，兩位查核者又各自檢查了一次。依它們的意見，本文件做了下列修正。**沒有任何數字、讀法或判定改變**；E1 的結果檔都沒有更動。

- (a) 第 7 節「置換控制失敗的樣子」改寫為純描述。原文把一組置換的結果讀成 Ranking 項「讓」差距移動，並據此說「真實標籤下的 I 落在這個幅度之內，所以不能把它讀成訓練目標的效果」；這違反「控制失敗只讓該量暫不判定，不是支持或反對效果的證據」的規則，已刪去。原文「完全沒有真實成敗資訊」也不精確：任務內置換保留各部分各任務的失敗數，只是不含 run 層級的成敗，已改寫。
- (b) 第 3 節 C2 列補上「查核後增為 13 項」（測試在第 11 節 (f)）。
- (c) 第 4 節補註：`V4-E1-CHG-M6mM4` 的巨集印成 −0.0（保留原始值 −6e−18 的正負號），本表寫 0.0。
- (d) 第 2 節「裝置」寫「全部 908 次都在 server B 的 RTX 3090（與既有 run 同一張 GPU）」。精確地說：計時以外、C1 (ii) 以外的 888 次是在只看得到正常那張 GPU 的情況下啟動的；C1 (ii) 的 8 次與查核者重訓的 8 個模型逐位元重現；計時的 12 次（Hybrid M4、M6、M7，fold 0、seed 0，屬於 Hybrid 欄）沒有記錄 GPU index，沒有直接證據。報告草稿已照這個說法改寫。
- (e) 更正：commit `1a66a72`（V4 的圖）的訊息寫「server A mirror run」，實際是在 mirror 所在的 server B 上跑的（與 E1 相同的 server）。commit 不能改寫，在此記錄。

## 13. 第二輪整合查核後的修正（2026-12-19 16:36，台北時間）

報告草稿第二輪整合查核之後的修正。**沒有任何數字、讀法或判定改變**；E1 的結果檔都沒有更動。

- (a) 第 2 節「裝置」原句「與既有 run 同一張 GPU」改為「同一台 server、同一型號的 GPU」，並就地寫明：C1 (ii) 與查核者重訓的模型以逐位元重現為證據，計時的 12 次沒有記錄 GPU index、沒有直接證據（第 12 節 (d)）。
- (b) 第 1 節與第 5 節 (a)：AUROC 以點數表示，「0.5」改為「50」（隨機）。
- (c) 第 8 節：「結果不能推廣到其他設定」改為「不能假設結果在其他設定下也成立」，與報告一致。
- (d) 第 6 節所說的「無法重配而捨去的抽樣」：一個抽樣在某個 epoch 中，若同任務有一個場景占了該任務超過一半的抽樣，就會有部分抽樣被捨去。單一場景的任務一定全部捨去（fold 0–3 各一個任務，fold 4 兩個任務）；有三或四個場景的任務偶爾也會捨去一小部分（`pair_pool.csv` 的 `repair_dropped_share`，真實標籤、訓練部分：0.4%–3.5%）。報告草稿已照這個說法改寫。

## 14. 計時那 12 次訓練的 GPU 核對（2026-12-19 16:52，台北時間）

第 12 節 (d) 留下一個缺口：計時的 12 次訓練（Hybrid 的 M4、M6、M7，fold 0、seed 0，四格設定；它們屬於 Hybrid 欄）沒有記錄 GPU index。這個缺口已補上，沒有任何數字更動。

- 做法：2026-12-19 16:49:24–16:50:47，在 server B 以 `CUDA_VISIBLE_DEVICES=1` 把這 12 次訓練重跑到暫存資料夾（`v4_run.py train --arms hybrid --labels true --groups M4,M6,M7 --folds 0 --seeds 0 --workers 1`，另外指定 `--root` 與 `--out`，不覆寫原本的模型檔）。執行中以 `nvidia-smi` 確認程序在 index 1（984 MiB），index 0 是 0 MiB。派工前照規定列出四台 server 的 GPU 使用情況，選到的就是 server B 的 index 1。
- 結果：12 個模型的逐次分數（各 3,000 × 25）與原本存檔**逐位元相同**（最大絕對差 0.0）；validation loss、最佳 epoch、epoch 數、`y_fit_sha`、`sched_sha1` 也都相同。紀錄檔：[`timing_gpu_check.json`](../../../audit/results/final_1223_v4/e1/timing_gpu_check.json)；說明：[`v4_e1_timing_gpu.md`](../05_audit/v4_e1_timing_gpu.md)。
- 所以 E1 的 908 次訓練現在都有證據：888 次是在只看得到正常那張 GPU 的情況下啟動的；C1 (ii) 的 8 次與既有儲存的分數逐位元相同；計時的 12 次與在 index 1 上重訓的結果逐位元相同。查核者另外在 index 1 重訓的 8 個模型也逐位元相同。
- 這項核對由主流程執行，沒有另一個 agent 覆核；它只做逐位元比較，不產生任何新的結果數字。報告草稿附錄 J 的對應句子已更新。

