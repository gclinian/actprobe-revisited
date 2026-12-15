# 獨立查核：W6 Positive Control（影像特徵的線性 Probe 判斷物體是否被拿起）

## 第二輪查核（修正之後，commit ee310d3）

**結論：通過（pass = true）。** 第一輪的 major 問題已經在原因上修正，4 個 minor 問題也都處理了。修正沒有帶進新的實質問題，只剩 1 個 minor（見本節最後）。Gate 不變：pooled AUROC 0.995 [0.993, 0.996] ≥ 0.80，影像也抽查過，**通過**。

AUROC 一律用 0–1 尺度。第二輪的查核程式是 server B 上的 `$COMP_WORK/audit_tmp/positive_control/r2.py`，不進版控。輸出是同目錄的 `r2_results.json`，log 在 `$COMP_WORK/logs/audit_w6_r2.log`。全程只用 CPU（4 個執行緒，nice 10，tmux `comp-audit-w6r2`，已結束），沒有用 GPU。查核目錄共 888 KB。

### 我重算了什麼

標籤用我第一輪自己算的 `my_labels.csv.gz`。它與 worker 的 out-of-fold 檔（`oof_scores.csv.gz`）在 71,570 次呼叫上不一致 0 次；`fold` 欄與 `comp.data.folds()` 也不一致 0 次。

**1. 分層 AUROC，以及支持新解讀的區間。** 計算方式如下：

- 點估計：在每個（任務，呼叫序號）格子內用 sklearn 計算，再以正負對數加權。
- 區間：我另寫了一個處理同分的加權 Mann–Whitney（同分算 0.5），重抽次數直接取 `comp.pairs.boot_weights()["init"]`。
- 用單位權重時，這個實作與 sklearn 的結果相同。

| Probe | pooled | 我的分層 | 我的分層 95% CI | `probe_auroc.csv` |
|---|---|---|---|---|
| image | 0.9946 | 0.9639 | [0.9562, 0.9705] | 相同 |
| proprio（線性） | 0.8719 | 0.7179 | [0.6989, 0.7353] | 相同 |
| proprio_hgb（探索性） | 0.9917 | 0.9502 | [0.9390, 0.9595] | 相同 |
| proprio_tc_hgb（探索性） | 0.9956 | 0.9573 | [0.9479, 0.9652] | 相同 |
| proprio_tc_img_hgb（探索性） | 0.9957 | 0.9673 | [0.9595, 0.9742] | 相同 |

同一組重抽樣本下的差：

| 差 | pooled | 分層 | `probe_differences.csv` |
|---|---|---|---|
| image − proprio_hgb | +0.0029 [0.0013, 0.0047] | +0.0137 [0.0075, 0.0216] | 相同 |
| image − proprio_tc_hgb | −0.0010 [−0.0019, −0.0003] | +0.0066 [0.0018, 0.0117] | 相同 |
| proprio_tc_img_hgb − proprio_tc_hgb | +0.0001 [−0.0008, 0.0008] | +0.0100 [0.0054, 0.0151] | 相同 |
| proprio_hgb − proprio | +0.120 | +0.232 [0.213, 0.251] | 相同 |

上表所有數字到小數點後第 16 位都與 worker 相同。worker 說它的 HGB 區間有處理同分，這一點屬實：HGB 分數裡不重複值的比例只有 0.92–0.97，但我處理同分的版本與它完全一致。

**2. 自己重新擬合 proprio_tc_hgb。** 我用自己組的輸入（`call_state` 8 維、任務作為 categorical、呼叫序號），搭配同樣的 HGB 設定與 worker 選出的 max_leaf_nodes = 63：

| 測試折 | 我的 AUROC | worker 的 AUROC | 分數相關 |
|---|---|---|---|
| 0 | 0.99592 | 0.99592 | 1.0000 |
| 3 | 0.99536 | 0.99536 | 1.0000 |

我也在折 0 自己做了內層選擇：對 4 個訓練折做 leave-one-fold-out。三個值的驗證平均是 15 → 0.99452、63 → 0.99518、255 → 0.99471。選到 63，與 worker 存檔中 `inner` 的值逐位相同。

**3. 測試折隔離（新程式碼）。**

- `fit_predict` 中，HGB 只在訓練列上擬合。
- `proprio_tc_img_hgb` 的 StandardScaler 與 PCA 64 只在 `Xtr` 上擬合，之後才 transform `Xte`。
- max_leaf_nodes 的選擇與 C 一樣，只在 4 個訓練折內做。
- 15 個 HGB npz 的檢查結果：`idx` 正好是該折的列；`score` 與 out-of-fold 檔相同；`inner` 中每個網格值都正好有 4 個驗證 AUROC。

模型輸入沒有 simulator state，這點與第一輪相同。

**4. 平移曲線（自己的標籤，五折合併，62,817 次呼叫）。**

| 平移 k（呼叫） | −2 | −1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| image | 0.920 | 0.971 | 0.993 | 0.956 | 0.876 |
| proprio_tc_hgb | 0.930 | 0.972 | 0.995 | 0.952 | 0.874 |

兩條曲線都與 `shift_calls.csv` 相同，峰值都在 0。

### 第一輪的問題是否解決

| 第一輪問題 | 狀態 | 依據 |
|---|---|---|
| major：解讀成「判別主要來自影像」 | **已解決** | 結論段、第 2 節「判讀」與第 9 節都已改寫，並明確撤回舊說法。新解讀是：0.964 排除了時間捷徑，但資訊大多也能從非線性 Proprioception 讀出，影像只多約 0.01。我重算後，這個說法與數字相符，沒有過度。三個 HGB 對照都標成查核之後加的探索性分析，gate 與主要表格沒有被改動。網格從 {15, 63} 擴大成 {15, 63, 255} 的經過也寫在偏離第 8 點 |
| minor：隨機正例的圖寫有任務 8 的 moka pot | 已解決 | 我重看了 `sheet_random_positives.png`。唯一的 moka pot 是第 6 格（任務 2），文件現在只寫任務 2 |
| minor：平移曲線不能由程式重現 | 已解決 | `positive_control.py plot`，`evaluate` 結束時也會呼叫。重看圖：左邊是以呼叫為單位、含 CI 的曲線（新加的 proprio_tc_hgb 用虛線），右邊是以 env step 為單位的曲線 |
| minor：前兩次 GPU 啟動沒有用 nvidia-smi 確認 | 已揭露 | 第 6 節「GPU 確認的缺口」 |
| minor：`note` 欄內容錯誤 | 已解決 | 現在依 GPU 型號產生。server D 的 JSON 寫「the same GPU model」，並有 `same_gpu_model: true` |

其他檢查：

- 文件中所有 HGB 相關數字都與結果檔相符，包括各任務的 proprio_tc_hgb 欄（任務 8：線性 0.728 對 0.999，是線性與 HGB 差最大的任務）、`label_variants_exploratory.csv` 新加的列，以及平移曲線。
- 在 worker 的追蹤檔案中，沒有找到主機名、絕對路徑或使用者名。
- 這一輪沒有 GPU 工作。

### 剩下的問題

| 嚴重度 | 問題 | 證據 | 建議 |
|---|---|---|---|
| minor | 擴大後的網格又有一部分選到上界 255：proprio_hgb 有 2/5 折，proprio_tc_img_hgb 有 2/5 折。文件說擴大網格是為了「不受網格邊界限制」，這個目的只部分達到 | npz 的 `C`：proprio_hgb 是 63 63 63 255 255，proprio_tc_img_hgb 是 255 63 63 255 63；proprio_tc_hgb 五折都是 63 | 影響很小：折 0 內層 AUROC 在三個值之間只差 0.0007。這三個對照都是探索性的，不影響 gate。proprio_hgb 若容量不足，只會讓「影像大致冗餘」的結論偏保守；proprio_tc_hgb 沒有選到邊界。在文件中補一句即可 |

---

# 第一輪查核（保留原文）

## 結論

**Gate 的結論成立，但文件對分層結果的解讀有一個 major 問題，所以這次查核判定為未通過（pass = false）。**

預先約定第 6 節的 gate 是「AUROC ≥ 0.80，並抽查影像」。我獨立重現了下列數字：

- 標籤：全部 100,744 次呼叫與 worker 逐一相同。
- Probe：重新擬合 2 折，測試 AUROC 一致。
- 分層 AUROC 與 scene bootstrap 區間：相同。

pooled AUROC 0.995 [0.993, 0.996] ≥ 0.80，影像也抽查過，**gate 通過**。

**major 問題。** 文件把分層 AUROC 的 0.964 對照線性 Proprioception 的 0.718，據此寫出「判別主要來自影像」，以及「手上有沒有東西、物體在哪裡主要在影像裡」。這個推論不成立。

我另外加了一個非線性的 Proprioception Probe（HistGradientBoosting，只用 8 維 `call_state`，同樣的五折）。它的結果是：

- pooled AUROC 0.994；
- 在（任務，呼叫序號）分層內 0.954。

再加上任務與呼叫序號，分層內是 0.956 [0.946, 0.964]。影像 Probe 只比它高 **+0.008 [0.003, 0.013]**。

所以 0.718 只說明「線性的 8 維 Proprioception」是很弱的對照。「物體被抬高」這個狀態，幾乎全部都能從 Proprioception 讀出來，例如夾爪閉合在物體上時，兩指的開度與空夾時不同。影像特徵確實含有這個資訊，但在 Proprioception 之外只多了一點點。

這個比較是我在看到 worker 結果之後才加的，屬於查核用的探索性分析。它不改變 gate，但足以推翻文件中的那句解讀。另外有 4 個 minor 問題，見最後一節。

AUROC 一律用 0–1 尺度。查核程式不進版控，放在 server B 的 `$COMP_WORK/audit_tmp/positive_control/`：

- `a1_labels.py`：標籤
- `a2_refit.py`：重新擬合、分層、平移
- `a3_hgb.py`：非線性 Proprioception 與自己的 bootstrap

輸出是同目錄的 `a2_results.json`、`a3_results.json`、`my_labels.csv.gz`，共 876 KB；暫存的特徵矩陣已刪除。全程只用 CPU，沒有用 GPU，所以沒有 `gpu_status.sh` 表格。

## 1. 標籤（自己的程式，全部 3,000 筆 episode）

我照文件的定義自己重寫了標籤，只讀 `campaign1_valid` 與 `campaign2_valid` 的 episode 檔：

- 靜止高度：step 10–29、在手指第一次接觸之前的 z 中位數；
- 落定：第一次進入靜止高度 ± 5 mm 的 step；
- 觀測 step：`max(call_t − 1, 0)`；
- 門檻：2 cm。

| 檢查 | 結果 |
|---|---|
| 隨機 40 筆 episode（亂數種子 7），1,311 次呼叫 | 與 worker 的 `lifted` 不一致 0 次；`dz_max` 最大差 1e-16 m |
| 全部 100,744 次呼叫 | 不一致 0 次；`obs_step` 全部相同 |
| 有影像的 71,570 次呼叫中的正例 | 25,086（與 `label_summary.json` 相同） |
| 第 0 次呼叫的正例 | 0 |
| `fold` 欄與 `comp.data.folds()` | 全部相同；500 個場景沒有一個跨兩折 |

敏感度：

- 改用最天真的靜止高度（step 29 的 z，不管接觸與落定），正例變成 25,986。多出來的 900 個，正好是任務 0、1、7 各 300 個，也就是 300 筆 episode 第 0 次呼叫時還在下落的物體。worker 的落定規則正確地排除了它們。
- 觀測時刻改用 `call_t − 2`（真正觀測時刻的另一側），正例 24,908，與主要標籤的一致率 99.2%。

標籤沒有發現問題。偏離預先約定的兩點都已在文件中寫明：用「任何被追蹤物體」而不只用目標物體；用穩健的靜止高度取代「初始高度」。只算目標物體時，image AUROC 仍是 0.995（`label_variants_exploratory.csv`）。

## 2. Probe 重新擬合與測試折隔離

我自己從 `feats/dinov3_vitb16/*.npz` 組出特徵矩陣（沒有用 worker 的 `X.npy`），標籤用自己的。每折的做法：

1. 只用訓練場景做 `StandardScaler`；
2. 擬合 `LogisticRegression(C = 0.01)`；
3. 在測試場景評估。

| 測試折 | 我的測試 AUROC | worker 同折的 AUROC | 兩者分數的相關 | 我的分層 AUROC（同折） | worker 的分層 AUROC（同折） |
|---|---|---|---|---|---|
| 0 | 0.99463 | 0.99463 | 0.999997 | 0.9695 | 0.9695 |
| 3 | 0.99318 | 0.99321 | 0.999995 | 0.9583 | 0.9584 |

各折測試場景都是 100 個。

**測試折沒有進入任何擬合或選擇。** 程式碼（`positive_control.py` 的 `probe_job`、`fit_predict`）與存檔兩方面都確認過：

- 標準化在 `fit_predict` 內只用訓練列擬合；沒有用 PCA。
- C 的選擇是對 4 個訓練折做 leave-one-fold-out。`probe/image_fold*.npz` 的 `inner` 欄，每個 C 都正好有 4 個驗證 AUROC。五折都選到 0.01，驗證平均 0.9936–0.9943，0.1 次之。
- 各 npz 的 `idx` 與該折的列完全相同。

模型輸入只有 DINOv3 特徵、one-hot 或 `call_state`；simulator state 只用在標籤上。

## 3. 分層 AUROC（自己的程式）

我用 worker 的 out-of-fold 分數，以 sklearn 在每個（任務，呼叫序號）格子內計算 AUROC，再以正負對數加權。區間是自己寫的加權 Mann–Whitney，重抽次數直接取 `comp.pairs.boot_weights()["init"]`。

| Probe | pooled | 分層（pairs 加權） | 分層（列數加權） | 分層（加上測試折） | 我的 95% CI（分層） | 文件 |
|---|---|---|---|---|---|---|
| image | 0.9946 | 0.9639 | 0.9640 | 0.9636 | [0.9562, 0.9705] | 0.964 [0.956, 0.970]，相同 |
| proprio（線性，worker） | 0.8719 | 0.7179 | 0.7133 | 0.7184 | [0.6989, 0.7353] | 0.718 [0.699, 0.735]，相同 |
| tc | 0.9443 | 0.3810 | 0.3461 | 0.4998 | | 0.381／0.500，相同 |
| wrist／agent | 0.9912／0.9879 | 0.9522／0.9418 | | | | 相同 |

image pooled 的區間，我算出 [0.9933, 0.9957]，與文件相同。

改用列數加權，image 的分層結果幾乎不變，所以結果不依賴加權方式。

tc 在跨折分層時是 0.381，細分到測試折後是 0.500。worker 對此的解釋（不同折是不同的模型，留出的部分彼此負相關）合理。image 在兩種分層下相同，所以 image 的分層數字不受這個效應影響。

**查核用的探索性加測：非線性 Proprioception**。用 HistGradientBoosting（max_iter 300，random_state 0），同樣的五折，只用訓練折擬合：

| Probe | pooled | 分層（任務 × 呼叫序號） | 分層 + 測試折 |
|---|---|---|---|
| HGB，只用 `call_state`（8 維） | 0.9941 | **0.9536** | 0.9554 |
| HGB，`call_state` + 任務 + 呼叫序號 | 0.9950 [0.9939, 0.9960] | 0.9557 [0.9464, 0.9636] | 0.9578 |
| HGB，上一列 + 影像 PCA 64 維（PCA 只在訓練折擬合） | 0.9965 | 0.9664 [0.9583, 0.9732] | 0.9677 |
| image（worker，線性） | 0.9946 | 0.9639 | 0.9636 |

| 差（分層，同一組重抽） | 點估計 | 95% CI |
|---|---|---|
| image − HGB（proprio + 任務 + 呼叫序號） | +0.008 | [0.003, 0.013] |
| HGB（+ 影像 PCA）− HGB（proprio + 任務 + 呼叫序號） | +0.011 | [0.007, 0.015] |
| image − 線性 proprio（文件的 +0.246） | +0.246 | [0.228, 0.264]，相同 |

HGB 的分數有少數同分，我的 bootstrap 沒有對同分給 0.5，所以 HGB 的區間是近似值；點估計用的是 sklearn，是精確值。

判讀：

- 分層確實排除了時間捷徑。影像特徵本身能讀出「物體被抬高」（0.964），這一點成立。
- 但線性的 8 維 Proprioception 是很弱的對照。同樣 8 維的非線性 Probe，分層內就有 0.954。影像在 Proprioception 之外的額外資訊，分層後只有約 +0.01，區間大於 0。
- 文件中的「影像減 Proprioception +0.246」、「手上有沒有東西、物體在哪裡主要在影像裡」，以及 worker 報告中的「most of the discrimination is visual」，都把線性 Probe 的容量限制當成了資訊來源的差異。

對 RQ3 來說，這其實是值得寫進文件的訊息：影像特徵與狀態對齊、含有物體狀態資訊，但對「拿起」這個性質，影像在 Proprioception 之外幾乎是冗餘的。

## 4. 時間平移（自己的程式，測試折 0）

我用自己重新擬合的折 0 分數，以及自己的全呼叫標籤，比較第 i 次呼叫的分數與第 i + k 次呼叫的標籤。只用 i ≥ 2 且 i + 2 ≤ n_calls − 1 的呼叫。

| k | −2 | −1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| 我的（折 0） | 0.920 | 0.971 | **0.993** | 0.952 | 0.872 |
| 文件（五折合併，`shift_calls.csv`） | 0.920 | 0.971 | **0.993** | 0.956 | 0.876 |

峰值在 0，形狀一致。文件自己也指出：tc 同樣在 0 最好，所以以呼叫為單位的曲線只能排除「差一整次呼叫」的錯位。這個說法正確。

文件中 shift 與 env step 平移（探索性）的數字，我都與 `shift_calls.csv`、`shift_steps_exploratory.csv` 逐一核對過，全部相同。

## 5. 抽查圖（我自己看過四張圖）

**最低分的正例。** 圖中可以看到：

- 任務 0（init 24，seed 3）的 4 格，手臂是空的；
- 任務 6 的 4 格裡有倒下的紅杯子，wrist 影像中看得到；
- 任務 4 有斜放或倒下的杯子。

我直接讀 episode 檔，核對了其中幾格：

| 格子 | 物體 | 觀測時的 dz | 夾爪接觸 | 結果 |
|---|---|---|---|---|
| 任務 0, init 24, seed 3，呼叫 11、18、21 | alphabet soup | +0.139–0.140 m | 無 | 與文件「停在高處、未被拿著」相符 |
| 任務 4, init 39, seed 4，呼叫 15 | 杯子 | +0.021 m | 有 | 與文件「真的拿起、Probe 判錯」相符 |
| 任務 4, init 39, seed 5，呼叫 23 | 杯子 | +0.036 m | 有 | 同上 |
| 任務 8, init 22, seed 3，呼叫 22 | moka pot | +0.035 m | 有 | 與文件「最高分的負例：呼叫 24 已鬆開，正在倒下」相符 |
| 任務 8, init 22, seed 3，呼叫 24 | moka pot | +0.008 m | 無，相對 step 10 傾斜 79° | 同上 |

我量的傾角是相對 step 10 的姿態，與文件量法不同，所以杯子的度數不完全相同（34°、50°，文件是 27°、49°），但結論一致。

**最高分的負例。** 任務 9 黃杯在夾爪中、任務 1 奶油乳酪盒在夾爪中，wrist 影像清楚可見，它們的 dz 是 1.6–1.8 cm。文件的描述與圖相符：「夾著但未達 2 cm」、「剛放下」、「滑落」、「手上是空的」。

**隨機正例與負例。** 文件的描述大致正確：分數範圍正確，負例分數都是負的。只有一處小錯，見 minor 問題 1。

文件把錯誤歸因於「抬高 ≠ 拿著」，我同意。這會讓 AUROC 偏低，不會讓 gate 變得過於樂觀。

## 6. 其他檢查

- **私有識別字。** 在 worker 的追蹤檔案（`poscontrol.py`、`positive_control.py`、`docs/experiments/04_controls/`、`complementarity/results/04_controls/`）中搜尋主機名、絕對路徑、使用者名與 `@`，沒有找到。文件一律寫 server A、B、D。
- **寫入 `ACTPROBE_AUDIT_ROOT`。** 程式只讀 episode 檔，輸出都在 `$COMP_WORK/poscontrol` 與 `$COMP_WORK/out/04_controls`。
- **GPU。** 三次啟動都附有 `gpu_status.sh` 表，主機與 GPU 都照 PICK，沒有用到 EXCLUDED 的 GPU（server A, GPU 0）。前兩次在只有一張 GPU 的主機上不到 25 秒就結束，沒有用 nvidia-smi 確認（minor 問題 4）。
- **圖檔大小。** 四張抽查圖 0.54–0.61 MB，平移曲線 0.11 MB，都小於 1 MB。
- **硬碟。** `$COMP_WORK/poscontrol` 439 MB，在 2 GB 預算內。

## 問題清單

| 嚴重度 | 問題 | 證據 | 建議 |
|---|---|---|---|
| major | 文件與報告把「分層 0.964 對線性 proprio 0.718」解讀為判別主要來自影像，以及「手上有沒有東西主要在影像裡」（結論段的表格、第 2 節「判讀」第 3 點、第 9 節） | 非線性 proprio（只用 8 維）分層 0.954；加上任務與呼叫序號 0.956；image − 它 = +0.008 [0.003, 0.013]（`a3_results.json`） | 改寫解讀：0.964 證明特徵中有與時間無關的物體狀態資訊；但這項資訊大多也存在於 Proprioception 中，影像在其外的增益約 0.01。+0.246 只反映線性 8 維 Probe 的容量限制。這項對照應標成查核所加的探索性分析 |
| minor | 隨機正例的描述寫有「moka pot（任務 2、8）」，但隨機正例的圖中沒有任務 8 | `sheet_random_positives.png` 的第 8 格是任務 3（init 25） | 改成只寫任務 2 |
| minor | `shift_curve.png` 是用不在版控中的一段 matplotlib 畫的 | 文件第 283 行 | 把畫圖程式放進 `positive_control.py` |
| minor | 前兩次 GPU 啟動沒有用 nvidia-smi 確認行程所在的 GPU | worker 報告 | 已說明是單 GPU 主機、執行時間很短，風險低 |
| minor | `recompute_summary_serverD_gpu0.json` 的 `note` 欄內容錯誤 | 文件已自行說明 | 可修正固定字串 |
