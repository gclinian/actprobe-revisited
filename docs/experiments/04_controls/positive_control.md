# W6 Positive Control：影像特徵的線性 Probe 能否判斷物體被拿起

## 結論

**Gate 通過。** 預先約定第 6 節：「Positive Control｜用影像特徵的線性 Probe 判斷目標物體是否被拿起（高於初始高度 2 cm，由 simulator state 標註），依場景分組五折｜AUROC ≥ 0.80，並抽查影像」。實測的 pooled test AUROC 是 **0.995**，95% CI [0.993, 0.996]。五折各自是 0.993 到 0.996，全部 10 個任務都納入。影像也抽查過了，見最後的抽查圖一節。

這個 gate 的門檻很容易達到。一個只看「任務 × 呼叫序號」的 Probe，pooled AUROC 就有 0.944，所以光憑 pooled 數字，不足以說明影像特徵真的「看見」了東西。在相同（任務，呼叫序號）的分層內計算，可以完全排除時間捷徑：

| 證據 | 數值（AUROC，0–1） |
|---|---|
| 影像 Probe 減去「任務 × 呼叫序號」Probe（pooled） | +0.050 [0.043, 0.058] |
| 影像 Probe 的分層 AUROC | **0.964** [0.956, 0.970] |
| 線性 Proprioception（`call_state`，8 維）的分層 AUROC | 0.718 [0.699, 0.735] |
| 非線性 Proprioception（`call_state` ＋ 任務 ＋ 呼叫序號，HistGradientBoosting；探索性）的分層 AUROC | 0.957 [0.948, 0.965] |
| 分層內：影像減非線性 Proprioception（探索性） | **+0.007** [0.002, 0.012] |

**修正（查核之後）。** 前一版只拿影像與線性 Proprioception 比較（分層內 +0.246），據此寫「判別主要來自影像」、「手上有沒有東西主要在影像裡」。這個結論是錯的。獨立查核（`docs/experiments/05_audit/w3_positive_control.md`）指出，非線性的 Proprioception Probe 幾乎一樣好。我在同樣的五折上重做了這項對照（探索性，第 2 節），結果與查核相同：

- 影像特徵確實含有與時間無關、與 simulator state 對齊的「物體被抬高」資訊（分層 0.964）。
- 但這項資訊幾乎全部也能從 8 維 Proprioception 非線性地讀出。分層內，影像只比它多約 0.01。
- +0.246 反映的是線性 8 維 Probe 的容量限制，不是資訊在哪裡。

Gate 的結論不受影響。對 RQ3 的意義：就「物體是否被拿起」這個性質而言，影像與 Proprioception 大致是冗餘的。

時間對齊也通過了這項檢查。把標籤平移 −2 到 +2 次呼叫，影像 Probe 都在平移 0 時最好。改成以 env step 為單位平移（探索性），峰值同樣落在 0（±2 step 以內；一次呼叫是 10 step）。特徵與 simulator state 之間沒有一次呼叫等級的錯位。

特徵檔本身：在真實影像上跑 `extract_features.py --sanity`，結果通過。另外隨機抽 20 筆 episode（470 次呼叫），由影像檔重算特徵，在另一種 GPU（RTX 3090）上與存檔最大差 0.0019，約等於 float16 的捨入；在原本算特徵的那張 GPU 上重算，轉成 float16 後與存檔逐位元相同。

所有數字的來源是 `complementarity/results/04_controls/`，下文各表都會註明檔名。AUROC 一律用 0–1 尺度。區間是在各任務內以場景為單位重抽的 2,000 次 percentile bootstrap，重抽樣本與 RQ1/RQ2 相同（見「方法」一節）。

## 名詞

| 名詞 | 意思 |
|---|---|
| 呼叫（call） | 一次 Policy Call。每筆 episode 只有前 min(n_calls, 25) 次呼叫有影像與特徵 |
| 觀測時刻 | 第 i 次呼叫的影像，是在 env step `call_t[i] − 1` 內部取樣的（`docs/experiments/01_rendering/pilot.md`）。標籤用同一個 step 記錄的物體位置 `obj_pos_f32[call_t[i] − 1]`，兩者相差不到一個 physics sub-step。第 0 次呼叫用 step 0（晚 1 個 env step，見「偏離」） |
| 被追蹤的物體 | episode 檔 `objects` 列出的所有 body（每個任務 2 到 8 個，包含目標物、干擾物、籃子與盤子） |
| 目標物體 | goal 中 `in` / `on` 述詞的第一個參數，例如 `in alphabet_soup_1 basket_1_contain_region` 裡的 `alphabet_soup_1` |
| 靜止高度 z_rest | 該物體在這筆 episode 中，step 10–29 且在夾爪第一次碰到它之前的高度中位數 |
| lifted（主要標籤） | 觀測時刻至少有一個被追蹤物體的高度 ≥ z_rest + 2 cm，而且該物體已經落定（見下） |
| lifted_goal、lifted_inhand（變體，探索性） | 只算目標物體；或者同時要求夾爪在觀測 step 前後 1 step 內碰到該物體 |
| image | 四個特徵向量串接：agent CLS、agent patch mean、wrist CLS、wrist patch mean，共 3,072 維 |
| agent、wrist | 只用單一相機的 CLS + patch mean，各 1,536 維 |
| tc | 任務 one-hot（10）＋呼叫序號 one-hot（25）＋（任務 × 呼叫序號）one-hot（250），共 285 維。這是最有彈性的「只看時間」Probe，等於學到每個（任務，呼叫序號）格子的正例比例 |
| proprio | 該次呼叫時 Policy 讀到的 `call_state`（8 維：末端位置、姿態 axis-angle、夾爪兩指） |
| image_tc | image ＋ tc |
| proprio_hgb（探索性） | 同 proprio 的 8 維，改用 HistGradientBoosting（非線性） |
| proprio_tc_hgb（探索性） | proprio 8 維 ＋ 任務（categorical）＋ 呼叫序號，HistGradientBoosting |
| proprio_tc_img_hgb（探索性） | proprio_tc_hgb 的輸入 ＋ 影像 3,072 維經 PCA 降到 64 維（標準化與 PCA 只用訓練場景擬合），HistGradientBoosting |
| pooled AUROC | 五折的 out-of-fold 分數合在一起計算的 AUROC |
| 分層 AUROC | 只在同一個（任務，呼叫序號）格子內比較正例與負例，再以各格的（正例數 × 負例數）加權平均，等於「所有同格正負對」的一致比例 |

## 1. 標籤

### 定義與理由

程式在 `complementarity/src/comp/poscontrol.py`（`episode_labels`），只讀 `campaign1_valid`、`campaign2_valid` 的 episode 檔。

1. **靜止高度要穩健。** 任務 0、1、7 有物體在第 0 次呼叫時仍在下落（`results/01_rendering/settling_objects.csv`），例如 ketchup 在 step 0 時比靜止高度高約 47 cm。如果拿第 0 次呼叫的高度當基準，這些物體之後會顯得「比靜止低」；如果拿全程最小值，它們在下落時又會被誤標為「被拿起」。所以 z_rest 取 step 10–29、且在夾爪第一次接觸之前的中位數。
2. **還在落定的物體不算。** 物體第一次進入 z_rest ± 5 mm 之前，不可能被標為 lifted。
3. 實測結果：所有 3,000 × 物體組合都在 step 5 以前落定（`label_summary.json`：`t_set_max_settled = 5`，`objects_never_settled = 0`）。在 step 13 以前就被夾爪碰到、使 z_rest 視窗不足 3 step 的物體有 0 個。第 0 次呼叫的正例在每個任務都是 0。

### 任務、正例與負例

納入規則是在任何 Probe 訓練之前寫進程式的：有至少 50 個正例呼叫、且分布在至少 10 個場景的任務才納入。結果 10 個任務全部納入，因為每個任務都有拿起物體的動作。

| task_id | 任務（簡稱） | 呼叫數 | 正例 | 負例 | 正例比例 | 有正例的場景 / 50 | 目標物以外的正例 | 夾爪接觸中的正例 | 第一次正例的呼叫序號（中位數） |
|---|---|---|---|---|---|---|---|---|---|
| 0 | SCENE2 湯罐與番茄醬進籃 | 7,500 | 1,492 | 6,008 | 0.199 | 40 | 58 | 1,394 | 8 |
| 1 | SCENE2 奶油乳酪與奶油進籃 | 7,387 | 3,439 | 3,948 | 0.466 | 49 | 11 | 2,856 | 7 |
| 2 | 開爐、放 moka pot | 7,303 | 1,084 | 6,219 | 0.148 | 50 | 0 | 1,084 | 20 |
| 3 | 碗放進抽屜並關上 | 6,866 | 3,970 | 2,896 | 0.578 | 50 | 0 | 2,343 | 10 |
| 4 | 兩個杯子放到左右盤子 | 7,241 | 1,979 | 5,262 | 0.273 | 50 | 0 | 1,881 | 6 |
| 5 | 書放進 caddy 後格 | 5,679 | 3,065 | 2,614 | 0.540 | 48 | 0 | 3,041 | 8 |
| 6 | 杯子放盤上、布丁放右側 | 7,194 | 1,908 | 5,286 | 0.265 | 50 | 29 | 1,860 | 7 |
| 7 | SCENE1 湯罐與奶油乳酪進籃 | 7,411 | 2,014 | 5,397 | 0.272 | 44 | 0 | 1,884 | 7 |
| 8 | 兩個 moka pot 放上爐子 | 7,500 | 2,847 | 4,653 | 0.380 | 47 | 0 | 1,633 | 13 |
| 9 | 黃白杯放進微波爐並關上 | 7,489 | 3,288 | 4,201 | 0.439 | 50 | 0 | 1,767 | 11 |
| 合計 | | **71,570** | **25,086** | **46,484** | **0.351** | | 98 | 19,743 | |

來源：`label_summary_per_task.csv`、`label_summary.json`。「目標物以外的正例」是指只有非目標物體被抬高的呼叫，例如任務 0 的 orange juice、任務 1 的籃子、任務 6 的紅杯子；各物體的次數見 `label_positive_objects.csv`。

需要先知道的一點：依預先約定的定義，標籤的意思是「物體比靜止高度高 2 cm 以上」，不一定是「物體在夾爪中」。正例中有 21%（25,086 − 19,743 = 5,343）在觀測時刻沒有被夾爪接觸，主要是被放到較高位置的物體：moka pot 在爐子上約高 3 cm，書在 caddy 裡，杯子在微波爐裡。抽查圖還發現另外兩類，見最後的抽查圖一節。

## 2. Probe

| 設定 | 內容 |
|---|---|
| 資料 | 71,570 次呼叫（10 個任務，每筆 episode 前 min(n_calls, 25) 次） |
| 折 | `comp.data.folds()` 的五折，依場景分組；每折 100 個場景、600 筆 episode，同一場景的 6 個 seed 在同一折 |
| 模型 | sklearn 1.9.1 `LogisticRegression`（lbfgs，L2，max_iter 3000） |
| 前處理 | 以訓練場景的平均與標準差做標準化；沒有用 PCA（3,072 維直接擬合，速度足夠） |
| 正則化 | C ∈ {1e-4, 1e-3, 1e-2, 1e-1, 1}，只在訓練場景內選：對 4 個訓練折做 leave-one-fold-out，取驗證 AUROC 平均最高的 C，再用全部訓練場景重新擬合，最後在測試場景評估。測試折不參與任何選擇 |
| 選到的 C | image：五折都是 0.01；agent 都是 0.1；wrist 四折 0.1、一折 0.01；image_tc 都是 0.01；tc 四折 1、一折 0.1；proprio 都是 1（`probe_auroc.csv` 的 `C_per_fold`） |

### 主要表格

| Probe | 輸入 | pooled AUROC | 分層 AUROC（任務 × 呼叫序號） | 分層 AUROC（任務 × 呼叫序號 × 測試折） |
|---|---|---|---|---|
| **image（gate）** | 3,072 維影像特徵 | **0.995** [0.993, 0.996] | **0.964** [0.956, 0.970] | 0.964 [0.953, 0.970] |
| (a) tc | 只有任務與呼叫序號 | 0.944 [0.937, 0.952] | 0.381 [0.353, 0.410]（見註） | 0.500 [0.499, 0.500] |
| (b) proprio | 只有 `call_state` | 0.872 [0.864, 0.879] | 0.718 [0.699, 0.735] | 0.718 [0.696, 0.738] |
| (c) image_tc | 影像＋任務與呼叫序號 | 0.995 [0.994, 0.996] | 0.963 [0.955, 0.970] | 0.964 [0.953, 0.970] |
| agent | 只有 agent view | 0.988 [0.986, 0.990] | 0.942 [0.932, 0.950] | 0.941 [0.927, 0.950] |
| wrist | 只有 wrist | 0.991 [0.989, 0.993] | 0.952 [0.943, 0.959] | 0.952 [0.940, 0.960] |

來源：`probe_auroc.csv`。五折各自的 image AUROC 是 0.9946、0.9949、0.9959、0.9932、0.9944（同一檔的 `fold_auroc`）。

差值（同一組重抽樣本，`probe_differences.csv`）：

| 比較 | 差（AUROC） | 95% CI |
|---|---|---|
| image − tc（pooled） | +0.050 | [0.043, 0.058] |
| image − proprio（pooled） | +0.123 | [0.116, 0.130] |
| image_tc − tc（pooled） | +0.051 | [0.044, 0.058] |
| image_tc − image（pooled） | +0.0006 | [0.0004, 0.0009] |
| image − proprio（分層） | +0.246 | [0.228, 0.264] |

**分層的範圍**（`strata_info.json`）：250 個（任務，呼叫序號）格子中，155 格同時有正例與負例，涵蓋 43,704 次呼叫、22,720 個正例（佔全部正例 90.6%）、1,845,399 個同格正負對。其餘格子只有單一類別（例如每個任務最初幾次呼叫全是負例），在分層 AUROC 中不起作用。

**註：tc 的分層 AUROC 為什麼是 0.381 而不是 0.5。** tc 在同一格內的輸入完全相同，所以同一折模型給的分數也相同；同格內會有差異，只是因為不同測試折來自不同的模型。某一折的訓練資料在某格的正例比例偏高時，該折測試場景在同一格的正例比例就會偏低（總數固定，留出的部分彼此負相關），所以跨折比較系統性地低於 0.5。把分層再細分到「測試折」後，tc 是 0.500，image 仍是 0.964，表示這個效應對影像 Probe 的分層數字幾乎沒有影響。

### 探索性：非線性 Proprioception 對照（查核之後才加）

這一小節是看到結果、並收到獨立查核之後才加的，屬於探索性分析，不改動上面任何數字。程式是 `positive_control.py probe --names proprio_hgb,proprio_tc_hgb,proprio_tc_img_hgb`，折、out-of-fold 分數、bootstrap 都與主要表格相同。

模型是 sklearn `HistGradientBoostingClassifier`（max_iter 300，learning_rate 0.1，不用 early stopping，random_state 0）。max_leaf_nodes 從 {15, 63, 255} 中選，選法與 C 相同：對 4 個訓練折做 leave-one-fold-out。各折選到的值記在 `probe_auroc.csv` 的 `C_per_fold` 欄（這三列的欄位內容是 max_leaf_nodes）。

| Probe | pooled AUROC | 分層 AUROC（任務 × 呼叫序號） | 分層 AUROC（任務 × 呼叫序號 × 測試折） |
|---|---|---|---|
| image（線性，同上表） | 0.995 [0.993, 0.996] | 0.964 [0.956, 0.970] | 0.964 [0.953, 0.970] |
| proprio（線性，同上表） | 0.872 [0.864, 0.879] | 0.718 [0.699, 0.735] | 0.718 [0.696, 0.738] |
| proprio_hgb | 0.992 [0.989, 0.994] | 0.950 [0.939, 0.960] | 0.958 [0.947, 0.966] |
| proprio_tc_hgb | 0.996 [0.995, 0.996] | 0.957 [0.948, 0.965] | 0.960 [0.948, 0.968] |
| proprio_tc_img_hgb | 0.996 [0.994, 0.997] | 0.967 [0.960, 0.974] | 0.970 [0.960, 0.977] |

| 比較（同一組重抽樣本） | pooled 差 | 分層差 |
|---|---|---|
| proprio_hgb − proprio（同樣 8 維，非線性減線性） | | +0.232 [0.213, 0.251] |
| image − proprio_hgb | +0.003 [0.001, 0.005] | +0.014 [0.007, 0.022] |
| image − proprio_tc_hgb | −0.001 [−0.002, −0.0003] | +0.007 [0.002, 0.012] |
| proprio_tc_img_hgb − proprio_tc_hgb（在非線性 Proprioception 上加影像） | +0.0001 [−0.0008, 0.0008] | +0.010 [0.005, 0.015] |

來源：`probe_auroc.csv`、`probe_differences.csv`（`exploratory = 1` 的列）。結果與查核用自己程式算出的數字一致（查核：proprio_tc_hgb 分層 0.956，image 減它 +0.008 [0.003, 0.013]）。

同樣 8 維的 `call_state`，換成非線性模型，分層 AUROC 從 0.718 升到 0.950。可能的原因是夾爪兩指的開度：夾住物體時，兩指停在物體寬度，與空手閉合時不同；這需要非線性的組合才讀得出來。各任務中差最多的是任務 8（兩個 moka pot）：線性 proprio 0.728，proprio_tc_hgb 0.999（`probe_auroc_per_task.csv`）。

### 判讀

- **Gate（預先約定）**：pooled 0.995 ≥ 0.80，通過。
- **時間捷徑確實很強**：只知道任務與呼叫序號，pooled 就有 0.944。0.80 這個門檻本身擋不住「沒看影像」的 Probe，所以單看 pooled 數字，證明力有限。
- **影像特徵含有真實的物體狀態資訊**：在同一任務、同一呼叫序號內，影像 Probe 區分「已拿起」與「未拿起」的 AUROC 仍有 0.964 [0.956, 0.970]。這排除了時間捷徑：特徵確實讀得出物體狀態，而且與 simulator state 對齊。把任務與呼叫序號加進影像 Probe（image_tc），pooled 只再多 0.0006，分層則沒有變化。
- **但這項資訊大多不是影像獨有的**（探索性，上一小節）：非線性 Proprioception 在分層內就有 0.950–0.957。影像比它多 +0.007 到 +0.014，在非線性 Proprioception 上再加影像，分層內多 +0.010。這些差的區間都大於 0，所以影像確實帶來一點額外資訊，但量很小。前一版拿線性 Proprioception（0.718）對照，寫「判別主要來自影像」，這是把線性模型的容量限制誤當成資訊來源的差異，已撤回。
- 對 RQ3 的意義：若影像組別（M3、M5、M7）沒有增益，不能歸因於「影像特徵什麼都沒抓到」或「特徵與狀態錯位」。但這個檢查也顯示，至少對「物體是否被拿起」而言，影像在 Proprioception 之外幾乎是冗餘的，所以「影像沒有增益」本身並不意外。這個檢查不證明特徵含有預測最終成敗所需的資訊。

### 各任務（描述性，`probe_auroc_per_task.csv`）

| task_id | 正例 | image | agent | wrist | tc | proprio | proprio_tc_hgb（探索性） |
|---|---|---|---|---|---|---|---|
| 0 | 1,492 | 0.988 | 0.979 | 0.982 | 0.819 | 0.862 | 0.994 |
| 1 | 3,439 | 0.972 | 0.942 | 0.966 | 0.873 | 0.910 | 0.973 |
| 2 | 1,084 | 0.999 | 0.997 | 0.998 | 0.979 | 0.941 | 0.999 |
| 3 | 3,970 | 1.000 | 0.997 | 0.999 | 0.997 | 0.951 | 1.000 |
| 4 | 1,979 | 0.981 | 0.972 | 0.965 | 0.920 | 0.867 | 0.977 |
| 5 | 3,065 | 0.999 | 0.996 | 0.999 | 0.949 | 0.906 | 0.999 |
| 6 | 1,908 | 0.988 | 0.971 | 0.982 | 0.912 | 0.812 | 0.986 |
| 7 | 2,014 | 0.998 | 0.991 | 0.995 | 0.800 | 0.932 | 0.999 |
| 8 | 2,847 | 0.999 | 0.998 | 0.997 | 0.940 | 0.728 | 0.999 |
| 9 | 3,288 | 0.997 | 0.994 | 0.994 | 0.899 | 0.861 | 0.995 |

（任務 3 的 image 是 0.9996、proprio_tc_hgb 是 0.9997，四捨五入為 1.000。同檔另有 image_tc、proprio_hgb、proprio_tc_img_hgb 三欄。）各任務內的 AUROC 仍含有呼叫序號的時間資訊，只供描述。image 最低的是任務 1（0.972）、4（0.981）、6（0.988）、0（0.988）。抽查圖中，任務 4、6 分數最低的正例都是倒下或斜靠的杯子，任務 0 的則是停在高處的湯罐（第 5 節）。任務 1 的錯誤沒有出現在抽查圖中。

## 3. 時間對齊（平移標籤）

訓練好的 image Probe（out-of-fold 分數）固定不動，把第 i 次呼叫的分數拿去對第 i + k 次呼叫的標籤。為了讓各平移量可以比較，只用五種平移都存在的呼叫（i ≥ 2 且 i + 2 ≤ n_calls − 1），共 62,817 次。

| 平移 k（呼叫） | −2 | −1 | **0** | +1 | +2 |
|---|---|---|---|---|---|
| image AUROC | 0.920 [0.915, 0.924] | 0.971 [0.968, 0.973] | **0.993** [0.992, 0.995] | 0.956 [0.953, 0.959] | 0.876 [0.870, 0.882] |
| 減去 k = 0 | −0.074 [−0.078, −0.070] | −0.023 [−0.024, −0.021] | 0 | −0.038 [−0.040, −0.035] | −0.117 [−0.123, −0.111] |
| wrist | 0.912 | 0.965 | **0.990** | 0.953 | 0.876 |
| agent | 0.917 | 0.966 | **0.986** | 0.936 | 0.867 |

來源：`shift_calls.csv`（也含 tc、proprio，以及探索性的 proprio_tc_hgb：0.930 / 0.972 / **0.995** / 0.952 / 0.874，同樣在 0 最好）。圖：`complementarity/figures/04_controls/shift_curve.png`，由 `positive_control.py plot`（`evaluate` 結束時也會呼叫）從這兩個 CSV 畫出。

![shift curve](../../../complementarity/figures/04_controls/shift_curve.png)

image、wrist、agent 都在 k = 0 最好，而且 ±1 的下降都明顯超出區間。需要說明：tc 也在 0 最好（0.935，±1 時下降 0.017 與 0.034），因為任何與「當下」標籤相關的分數，都會因為標籤隨時間變化而在 0 達到峰值。所以以呼叫為單位的曲線只能排除「整整差一次呼叫」的錯位，無法偵測更小的偏差。

**探索性：以 env step 平移**（`shift_steps_exploratory.csv`，59,967 次呼叫，標籤取 step `call_t − 1 + s`）。image 的峰值在 s = 0（0.9930），s = −2 與 +2 分別是 0.9921 與 0.9906。wrist 也在 0（0.9889）。agent 在 −2 與 0 幾乎相同（0.9847、0.9848）。一次呼叫是 10 step，所以若特徵與狀態錯了一次呼叫，峰值會落在 ±10，實際上沒有。

## 4. 各相機

| Probe | pooled | 分層 |
|---|---|---|
| image（兩個相機） | 0.995 [0.993, 0.996] | 0.964 [0.956, 0.970] |
| wrist | 0.991 [0.989, 0.993] | 0.952 [0.943, 0.959] |
| agent | 0.988 [0.986, 0.990] | 0.942 [0.932, 0.950] |
| wrist − agent | +0.003 [0.002, 0.005] | +0.010 [0.003, 0.017] |
| image − wrist | +0.003 [0.002, 0.005] | |
| image − agent | +0.007 [0.005, 0.008] | |

來源：`probe_auroc.csv`、`probe_differences.csv`。兩個相機各自都遠高於門檻，wrist 略好，合起來又略好一些。

## 5. 抽查圖

每張圖有 12 格，每格左邊是 agent view、右邊是 wrist（縮成 128 × 128）。標題依序是任務 t、初始狀態 i、seed s、呼叫序號 c；`y` 是標籤，`dz` 是觀測時刻最高的物體比它的靜止高度高多少，`sc` 是 image Probe 的 out-of-fold logit。隨機抽樣用亂數種子 20261216。每一格的 episode、物體與分數列在 `sheet_listing.csv`。以下描述是我逐張看圖寫下的，必要時也查了 simulator state（物體高度、傾角、接觸）。

### (i) 隨機正例、隨機負例

[隨機正例](../../../complementarity/figures/04_controls/sheet_random_positives.png)、[隨機負例](../../../complementarity/figures/04_controls/sheet_random_negatives.png)

- 12 個隨機正例中，大多數在 wrist 影像裡都能直接看到夾爪中的物體：碗（任務 3）、書（任務 5，在 caddy 上方）、moka pot（任務 2）、奶油乳酪盒（任務 1）、杯子（任務 9）。agent view 裡手臂抬起、物體離開桌面。
- 分數最低的兩個隨機正例在邊界上：任務 6 的杯子 dz = 2.9 cm，正放到盤子上（sc 1.9）；任務 2 的 moka pot 在爐子旁 dz = 8.8 cm（sc 0.6）。
- 12 個隨機負例大多是手臂正在接近、還沒有抓到東西的畫面，物體都在桌面原位，分數都是負的（−11.4 到 −0.4）。最接近的一格是任務 1 的 dz = 1.7 cm（sc −0.4），以及任務 4 的杯子 dz = 1.5 cm、正靠在盤子邊緣（sc −1.3）。

### (ii) 最有把握的錯誤

[分數最低的正例](../../../complementarity/figures/04_controls/sheet_errors_lowest_scored_positives.png)、[分數最高的負例](../../../complementarity/figures/04_controls/sheet_errors_highest_scored_negatives.png)

**分數最低的正例（y = 1，Probe 認為沒有）**：12 格的 simulator state 我都查過（高度、傾角、接觸），其中 10 格的物體沒有被拿著，是因為預先約定的定義（高於靜止高度 2 cm）把另外兩種狀態也算成了正例：

1. **物體停在較高的地方**（任務 0, init 24, seed 3，呼叫 18–21，佔 4 格）：alphabet soup 在呼叫 7–10 被抓起，呼叫 11 起鬆開，之後一直停在比靜止高度高 13.9 cm 的位置，夾爪沒有再碰它，傾角維持 90°（這個 body 原本就是橫放的）。畫面中手臂是空的、停在桌子中間，湯罐在畫面左上方的籃子邊緣附近。照定義是正例，但視覺上屬於「沒有拿著東西」。
2. **杯子倒下或斜靠後靜止**（6 格）：任務 6, init 8, seed 2 的紅杯子（干擾物）在呼叫 5–8 被碰倒，傾角從 0° 變成約 85°，body 原點因此升高 2.6–4.8 cm（呼叫 11 時沒有被接觸）。任務 6, init 1, seed 5 的紅杯子在呼叫 10 到 21 都以 85° 倒著，dz 固定 3.4 cm，沒有被接觸（3 格）。任務 4, init 45, seed 3 的白杯子在呼叫 8 被放下後，以 21° 斜靠，停在 +2.2 cm。任務 4, init 39, seed 2 的白杯子以 71° 倒著，停在 +2.7 cm。wrist 影像中看得到側倒的杯子。
3. **夾著、但杯子歪斜、剛好過門檻**（任務 4, init 39, seed 4 與 seed 5，2 格）：夾爪接觸中，杯子傾角 27° 與 49°，dz 2.1 與 3.6 cm。這兩格是真的拿起，Probe 判斷錯了。

**分數最高的負例（y = 0，Probe 認為有）**：

1. **夾著物體但抬高不到 2 cm**（任務 9, init 39, seed 0 的黃白杯，dz 1.6–1.8 cm，3 格；任務 1 的奶油乳酪盒，dz 1.7–1.8 cm，2 格；任務 7 的湯罐，dz 1.7 cm）：wrist 影像中物體就在夾爪之間，畫面與正例幾乎一樣，只是高度剛好在門檻下。
2. **物體從夾爪滑落**（任務 8, init 22, seed 3，呼叫 24，sc 11.3，是分數最高的負例）：moka pot 在呼叫 13–22 被夾住，最高到 +5.6 cm，呼叫 24 時已鬆開，傾角 79°，正在倒下，dz 0.8 cm。畫面上 pot 緊貼夾爪，位在爐子上方。
3. **物體剛被放下**（任務 6, init 13, seed 1，呼叫 23）：布丁在前幾次呼叫被抬到 +4.0 cm，觀測時刻已放回 +0.3 cm，夾爪仍然接觸著它，畫面中布丁與盤子貼著夾爪。
4. **手上是空的**（4 格）：任務 9, init 35, seed 0 與 init 46, seed 5，手臂停在微波爐口，黃白杯在桌上原高度、觀測時沒有被接觸（init 35 的杯子在呼叫 7–18 曾被推動、傾斜，但從未高過 2.2 cm）；任務 0, init 23, seed 0，夾爪正對著籃子，湯罐剛從 +22 cm 掉到桌面（dz −0.6 cm）；任務 7, init 39, seed 0，夾爪正對著罐子頂部。這幾格是 Probe 本身的錯誤，不是標籤問題。

**標籤問題的總結**：最有把握的錯誤，多數來自「物體被抬高 2 cm」這個定義和「物體被拿起」這個直覺之間的落差：傾倒或停在高處的物體被算成正例，夾在手中但貼近桌面的物體被算成負例。這些情況會讓 AUROC 偏低，不會偏高，所以不影響 gate 的結論。探索性地拿同一組分數對照「lifted 且夾爪接觸中」（lifted_inhand，19,743 個正例），image 的 pooled AUROC 是 0.950、分層 0.921；只算目標物體（lifted_goal，24,988 個正例）則是 0.995 與 0.965（`label_variants_exploratory.csv`）。Probe 並沒有針對這兩個變體訓練，這兩個數字只說明主要結果不依賴非目標物體。

## 6. 特徵檔的檢查

### `extract_features.py --sanity`（真實影像）

server D, GPU 0（RTX 4090），也就是當初抽取全量特徵的那張 GPU。輸入是 1 筆 episode（任務 2, init 0, seed 0）前 8 次呼叫的 agent 與 wrist 影像，共 16 張。來源：`sanity_real_frames.json`。

| 檢查 | 結果 |
|---|---|
| 權重與檔案逐位元相同（`blocks.11.mlp.fc2.weight`） | 是 |
| 同一輸入跑兩次的最大差（CLS / patch mean） | 0.0 / 0.0 |
| 逐張（batch 1）與整批的 CLS 最大差 | 4.8e-6 |
| 不同影像之間最小 L2 距離（CLS / patch mean） | 2.750 / 0.630 |
| NaN / Inf | 無 |
| 特徵最大絕對值 | 5.68（無 float16 溢位） |
| `pass` | true |

之前（`encoder.md`）只在合成影像上做過這項檢查，這是第一次用真實影像。結果與合成影像相同。

### 由影像檔重算 20 筆 episode

用亂數種子 20261216 抽出 20 筆 episode，共 470 次呼叫、940 張影像。用影像檔在 GPU 上以 float32 重算四個特徵，再與存檔（float16）比較。同一組 episode 在兩張 GPU 上各做一次。

| 重算的 GPU | 最大絕對差（float32 對存檔） | 重算值轉成 float16 後的最大差 | 轉 float16 後完全相同的比例（最低的特徵） | 最小 cosine |
|---|---|---|---|---|
| server A, GPU 1（RTX 3090，與存檔不同型號） | 0.0019 | 0.00098（patch mean 0.00049） | 98.0%（wrist CLS） | 0.9999996 |
| server D, GPU 0（RTX 4090，就是算存檔的那張） | 0.0019 | 0.0 | 100% | 0.9999996 |

來源：`recompute_summary_serverA_gpu1.json`、`recompute_summary_serverD_gpu0.json`，逐筆數字在同名的 `recompute_episodes_*.csv`。

float32 對存檔的 0.0019，等於 float16 在 [4, 8) 之間的捨入誤差上限（半個間距，0.00195），特徵值域是 ±5.7。在同一張 GPU 上重算，轉成 float16 後逐位元相同，說明存檔沒有損壞或錯位。換到不同型號的 GPU，float32 結果有極小差異，轉成 float16 後約 2% 的數值落在相鄰的 float16 值上，最大差 0.00098。注意：任務說明假設「存檔是在不同 GPU 型號上算的」。全量特徵確實是在 server D（RTX 4090）上算的，但第一次依 `gpu_status.sh` 挑到的正好就是 server D，所以第二次依挑選結果改在 server A（RTX 3090）上重做，補上跨型號的比較。

前一版的兩個 summary JSON，`note` 欄都是程式中的固定字串「computed on another GPU model」，對 server D 那一次並不正確。現在 `note` 依重算時的 GPU 型號產生，並另有 `stored_feature_gpu`、`same_gpu_model` 兩欄。兩個 JSON 已用 `positive_control.py resummarize` 從各自的逐筆 CSV 重新產生（不需要 GPU，數值相同；經過 CSV 往返，最後一兩位有效數字有約 1e-16 的差）。

**GPU 確認的缺口**：sanity 與 server D 的重算，都在只有一張 GPU 的主機上不到 25 秒就結束，沒有來得及用 nvidia-smi 確認行程所在的 GPU（規則 2 要求確認）。主機與 GPU 都照 `gpu_status.sh` 的 PICK，`CUDA_VISIBLE_DEVICES=0` 已設定，log 顯示的 GPU 是 RTX 4090，所以風險很低。server A 的重算有用 nvidia-smi 確認行程只在 GPU 1 上。

## 7. 方法細節

- **程式**：`complementarity/src/comp/poscontrol.py`（標籤、加權 AUROC、bootstrap）、`complementarity/scripts/positive_control.py`（子指令 `labels`、`features`、`probe`、`evaluate`、`sheets`、`recompute`、`resummarize`、`plot`）。
- **Bootstrap**：配對式的 `comp.pairs.bootstrap` 不適用（這裡沒有成敗配對），所以自行實作，但直接沿用 `comp.pairs.boot_weights()["init"]`：2,000 組在各任務內以場景為單位的重抽次數，亂數種子 20261118，與 RQ1/RQ2 相同。每次呼叫的權重等於其場景被抽到的次數，AUROC 以加權 Mann–Whitney 計算（同分算 0.5），等價於把重抽到的場景複製後重算。分層版本在每次重抽內，對每一格分別計算一致對數與總對數再加總。差值用同一組重抽樣本計算。實作已與 sklearn `roc_auc_score`（含重複列）比對，差 ≤ 6e-17。
- **out-of-fold 分數**：每個測試場景的分數來自沒有看過它的那一折模型。
- **執行**：CPU 工作在 server B 上跑（4 個 worker 行程，每個的 BLAS 執行緒上限 2，nice 10，tmux `comp-poscontrol`）。每個 image 類 Probe 每折約 2.5–5 分鐘，全部 30 個（Probe，折）約 20 分鐘。GPU 工作在 server D, GPU 0（sanity、第一次重算）與 server A, GPU 1（第二次重算），每次啟動前都跑過 `gpu_status.sh`。查核之後的修正（三個 HGB Probe、重跑 `evaluate`、`resummarize`）只用 CPU，在 server B 上跑（3 個 worker，每個 2 個執行緒，nice 10，tmux `comp-poscontrol-fix`）；HGB 每折 12–87 秒。重跑 `evaluate` 後，主要表格的所有數字與前一版逐位相同。
- **硬碟**：`$COMP_WORK/poscontrol` 444 MB（特徵矩陣 `X.npy` 約 440 MB float16、標籤、out-of-fold 分數；查核後的 HGB 結果多 5 MB），`$COMP_WORK/out/04_controls` 2.5 MB。預算 2 GB。

## 8. 偏離與補充決定

1. **用「任何被追蹤物體」而不是只用「目標物體」**：預先約定寫的是「目標物體」，任務說明寫的是「a tracked object」。主要標籤採用後者，只看目標物體的變體列為探索性結果，兩者只差 98 個正例，image AUROC 都是 0.995（`label_variants_exploratory.csv`）。
2. **「初始高度」改成穩健的靜止高度**（step 10–29、接觸前的中位數），理由見第 1 節。
3. **第 0 次呼叫用 step 0 的物體位置**：真正的觀測時刻在最後一個 settle step，不在逐步陣列中。實際上沒有任何第 0 次呼叫是正例。
4. **任務納入規則**（≥ 50 個正例、≥ 10 個場景）是在訓練 Probe 之前寫進程式的，結果全部納入。
5. **沒有用 PCA**，正則化以 4 個訓練折的 leave-one-fold-out 選擇。
6. **分層 AUROC 另外報了「任務 × 呼叫序號 × 測試折」版本**：這是看到 tc 的 0.381 之後才加的，用來說明那個數字的成因。主要的分層數字（任務 × 呼叫序號）沒有改動。
7. **探索性**（看到結果之後才加，或不屬於 gate）：以 env step 平移的曲線、標籤變體、各任務 AUROC。
8. **探索性，查核之後才加**：三個 HistGradientBoosting 對照（proprio_hgb、proprio_tc_hgb、proprio_tc_img_hgb，第 2 節）。它們不改動 gate 或主要表格，但推翻了前一版「判別主要來自影像」的解讀，該解讀已撤回。超參數網格的經過也要說明：第一次跑時 max_leaf_nodes 的網格是 {15, 63}，10 個（Probe，折）全部選到邊界值 63，所以在看到任何彙總結果之前（只看過各折選到的值與測試 AUROC），把網格擴大成 {15, 63, 255} 後全部重跑；目的是讓對照不受網格邊界限制。第一次的結果沒有保留。PCA 64 維是照查核的設定事先固定的，沒有調。擴大後的網格在 15 個（Probe，折）中仍有 4 個選到最大值 255（proprio_hgb 兩折、proprio_tc_img_hgb 兩折；proprio_tc_hgb 五折都是 63；見 `probe_auroc.csv` 的 `C_per_fold`），若 Proprioception 對照因此容量不足，它的 AUROC 只會被低估，所以「影像與 Proprioception 大致冗餘」的說法是保守的（反過來，proprio_tc_img_hgb 若容量不足，「在非線性 Proprioception 上加影像」的 +0.010 也可能被低估）。

## 9. 限制

- **標籤是「被抬高」，不是「被拿著」**：傾倒的杯子與停在高處的物體會被算成正例，夾著但貼近桌面的物體會被算成負例（第 5 節）。這只會讓 AUROC 偏低。
- **時間捷徑很強**：pooled 的 0.80 門檻連「只看時間」的 Probe 都能通過（0.944）。真正證明影像有資訊的是分層的 0.964；它只用到 250 格中的 155 格，但涵蓋 90.6% 的正例。
- **影像資訊與 Proprioception 大多重疊**（探索性）：非線性 Proprioception 在分層內有 0.957，影像只多約 0.01。這個 control 證明的是「影像特徵讀得出物體狀態」，不是「這項資訊只有影像才有」。
- **只有前 25 次呼叫、每 10 個 env step 取樣一次**，與 RQ3 的稀疏取樣相同。
- **這個檢查的範圍**：它說明凍結的 DINOv3 特徵含有可以線性讀出的、物體狀態相關的視覺資訊，而且與 simulator state 在同一時刻對齊。它不能說明這些特徵含有預測最終成敗所需的資訊。RQ3 的影像組別若沒有增益，結論應該是「在這種表示與取樣方式下，影像沒有帶來額外的成敗預測力」，而不是「影像特徵無效」。
- **抽查圖只看了 48 格**（4 張 × 12 格），錯誤類型的比例沒有全面統計。

## 檔案

| 檔案 | 內容 |
|---|---|
| `complementarity/src/comp/poscontrol.py` | 標籤定義、加權 AUROC 與場景 bootstrap |
| `complementarity/scripts/positive_control.py` | 全部子指令 |
| `complementarity/results/04_controls/label_summary.json`、`label_summary_per_task.csv`、`label_positive_objects.csv` | 標籤統計 |
| `complementarity/results/04_controls/probe_auroc.csv`、`probe_differences.csv`、`probe_auroc_per_task.csv`、`strata_info.json` | Probe 結果（`exploratory` 欄為 1 的列是查核後加的 HGB 對照） |
| `complementarity/results/04_controls/shift_calls.csv`、`shift_steps_exploratory.csv` | 平移曲線 |
| `complementarity/results/04_controls/label_variants_exploratory.csv` | 標籤變體（探索性） |
| `complementarity/results/04_controls/sheet_listing.csv` | 抽查圖每一格的內容 |
| `complementarity/results/04_controls/sanity_real_frames.json`、`recompute_*` | 特徵檔檢查 |
| `complementarity/figures/04_controls/*.png` | 四張抽查圖與平移曲線 |

重跑（server 上，`source complementarity/env.sh` 之後）：

```bash
$COMP_PY -B complementarity/scripts/positive_control.py labels --workers 8 --threads 1
$COMP_PY -B complementarity/scripts/positive_control.py features
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 $COMP_PY -B complementarity/scripts/positive_control.py probe \
    --names tc,proprio,image,wrist,agent,image_tc --workers 4 --threads 2
# 探索性（查核之後）：非線性 Proprioception 對照
$COMP_PY -B complementarity/scripts/positive_control.py probe \
    --names proprio_hgb,proprio_tc_hgb,proprio_tc_img_hgb --workers 3 --threads 2
$COMP_PY -B complementarity/scripts/positive_control.py evaluate --threads 4
$COMP_PY -B complementarity/scripts/positive_control.py sheets
# GPU（先跑 tools/gpu_status.sh 6000，export PICK 給的 CUDA_VISIBLE_DEVICES）
$COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 --sanity --out-json $COMP_WORK/out/04_controls/sanity_real_frames.json
$COMP_PY -B complementarity/scripts/positive_control.py recompute --n 20 --label <server>_gpu<i>
$COMP_PY -B complementarity/scripts/positive_control.py resummarize --label <server>_gpu<i>   # 只重寫 summary JSON
```

`evaluate` 結束時會呼叫 `plot`，在 `$COMP_WORK/out/04_controls/figures/` 畫出 `shift_curve.png`，再複製到 `complementarity/figures/04_controls/`。
