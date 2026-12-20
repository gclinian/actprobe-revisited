# V4 交件前的診斷與報告修訂：執行計畫（PLAN_1223_V4_DIAG）

- 寫定時間：2026-12-20 15:43（台北時間），早於本計畫任何新數字。
- 基準版本：commit `174974c`（V4 定稿；[`PLAN_1223_V4.md`](PLAN_1223_V4.md) 與 `audit/results/final_1223_v4/` 的內容）。
- 來源：組內 2026-12-20 的補充文件「V4 交件前的診斷與報告修訂」。原檔不進 repo，本文件是依它寫成的執行計畫。
- 期限：2026-12-21 18:00 凍結新增實驗，12/23 交件。

## 0. 原則

1. **原 V4 的判定不變。** G(Hybrid)、I、Δ7 維持「暫不判定」；診斷不以「通過控制」為停止條件，也不改寫 [`PLAN_1223_V4.md`](PLAN_1223_V4.md) 第 3.5、3.7 節的任何規則。不論診斷結果如何，都不能拿真實標籤的 I（+1.0）減去置換標籤的 I（−7.0）當作校正後的影像增益，也不能挑最接近 0 的設定取代原指標。
2. **全部診斷都是事後（post hoc）的探索性分析**，在看過 V4 的結果之後才提出。新數字與舊數字分開列，不合併。
3. **只用現有資料。** 不新增 rollout、不新增模型種類、不重訓真實標籤的模型。置換標籤的重訓是診斷本身（第 4 節），模型檔不保留權重，只保留逐次分數。
4. **既有檔案不更動。** `audit/results/` 之下除了新的 `final_1223_v4/diagnostics/` 之外都不改；既有程式不改，只新增檔案。V4 定稿的 `docs/report.pdf` 與 `docs/poster.pdf` 先原樣存到 `docs/archive/`，再修訂。
5. 補充文件中「不推送」的要求，依使用者的常設規則不適用：照常 commit 並 push 到 `main`。
6. GPU 規定同前：每次派工前列出四台 server 的使用情況（`complementarity/tools/gpu_status.sh`）；server B 的 index 0 永遠不用；長時間的工作放在 tmux。
7. 判讀用詞同 [`PLAN_1223_V4.md`](PLAN_1223_V4.md) 第 2 節：高於、低於、無法區分、暫不判定；不寫「相同」，不寫「Vision 無用」。暫不判定的量不加讀法或效果動詞。

## 1. 工作項目與優先順序

| 代號 | 內容 | 優先 | 需要 GPU |
|---|---|---|---|
| S | Visual Swap 的配對分解：核對補充文件第 2 節 | P0，最優先 | 否 |
| A | E1 的評分聚合：沿用既有模型，只改推論時的聚合 | P0 | 否（抽查重新推論時用 server B 的 index 1） |
| B | E1 的置換標籤重複：固定設定，換置換編號 | P0 | server B 的 RTX 3090（index 1） |
| R | ReAP 的必要驗證 | P1，有餘裕才做第 5.3 節 | server A、C、D |
| W | 報告、海報與摘要的修訂 | S 完成後即可開始 | 否 |

若只來得及完成一件事，先完成 S 與 W 中不依賴 A、B、R 的部分。

## 2. S：Visual Swap 的配對分解

資料：`audit/results/final_1223_v3/B/swap_by_pair.csv`，c = 25 的 510 對（73 個場景）。D = Matched − Reversed（每一對等權）。

| 列 | 接收者配對 | 替代影像組合 |
|---|---|---|
| A | 全部 510 對 | 全部合格組合 |
| B | `n_combos_low_mismatch > 0` 的配對 | 全部合格組合 |
| C | 同 B | 低錯配組合 |
| 補充 | 被排除的配對（510 − B） | 全部合格組合 |

要核對的量：四列的 D、配對數與場景數，以及 B − A、C − B 的點估計與區間。補充文件給的值：A +22.61、B +11.00、C +9.26、補充 +43.37；B − A = −11.61 [−18.56, −5.66]；C − B = −1.74 [−4.34, +0.64]；510 對 / 73 場景，327 對 / 56 場景。

做法：

1. 原樣執行補充文件附錄的程式（seed 20261217；在原 73 個場景內依任務重抽 2,000 次；三組共用抽樣權重，每次重算各自的分母），記錄輸出。
2. 另寫一支獨立的程式（不共用上面的程式碼）重算同樣的量；兩者的點估計需完全一致，區間需一致到小數第二位。
3. 靈敏度（只列出）：改用本專案正式的重抽（`comp.pairs.boot_weights()` 的做法，seed 20261118）重算 B − A 與 C − B 的區間。
4. 核對 A 與 C 的點估計等於 V3 正式結果表的對應列（`B-c25-D`、`B-c25-LOWMIS-D`）。A、C 的正式區間與判讀仍以 V3 為準。
5. 另列被排除配對在各任務的分布（描述）。

可以寫的句子（核對通過才寫）：按這個分解順序，差值主要在篩選接收者配對時縮小；把整段降幅歸因於動作與影像更一致，會忽略樣本組成的改變。不能寫的：這不是因果分解；被排除的配對沒有低錯配版本；「模型是否辨認具體失敗」仍暫不判定。

輸出：`diagnostics/swap_decomposition.csv`、`diagnostics/swap/`（原樣程式的輸出、檢查）。

## 3. A：評分聚合

E1 的每個模型檔都存有 3,000 筆 episode 的逐次風險（`percall`，sigmoid，call 0..24），所以不需要重新推論；另外抽查 8 個 checkpoint 重新推論，與存檔逐位元比較。

固定不變的：Mid 的 815 對、151 個場景；選模（validation BCE）；每對的計分（容差 1e-6）；重抽（`comp.pairs.boot_weights()`）。815 對的兩端都有 25 次呼叫，先確認這一點（有效呼叫遮罩相同）。

聚合方式（對 call 0..24 的逐次風險 p_t）：

| 名稱 | 定義 |
|---|---|
| max | max_t p_t（原指標） |
| last | p_24 |
| mean | 25 次的平均 |
| last5 | p_20..p_24 的平均 |

步驟：

1. 先用 max 重現 `table_e1.csv` 的對應列（M4、M7、G、I、Δ4、Δ7；真實與置換標籤），差需 ≤ 1e-12。
2. 對四種聚合各報：M4、M7（BCE 欄與 Hybrid）、G、I、Δ4、Δ7，真實標籤與任務內置換標籤各一組，都附 95% 區間；置換標籤另列三個 seed 各自的 I。真實標籤的 BCE 欄用既有模型（`rq3/runs/main/models` 中被選中的設定）的逐次分數，置換標籤用 λ = 0。Bernoulli 標籤只並列。
3. 描述（依真實成敗分開，815 對的兩端）：逐次分數在 25 次呼叫內的標準差、峰值時間（第一次達到最大值的呼叫）、峰值在 call 0 與在 call 20 之後的比例、有效呼叫數與整段 episode 的呼叫數；另以同場景配對比較兩端的標準差（失敗端較大的比例，附區間）。
4. 判讀：這一步只有一組置換，只描述各聚合方式下的數字，不下標籤；標籤由第 4.5 節的重複置換決定。訓練本身用了最大 logit，不能只憑這一步斷言偏差來自評估端。

輸出：`diagnostics/aggregation.csv`、`diagnostics/aggregation/`。

## 4. B：置換標籤的重複

### 4.1 定義

- 一個 replicate = 五折 × 三個 training seed × M4、M7 × Hybrid、λ = 0 × 四格設定 = 240 次訓練，全部用任務內置換的標籤（train、validation 各自在任務內置換，保留各部分各任務的失敗數）。
- replicate r（r ≥ 1）在 (fold f, seed s) 的標籤：做法與 `comp.v4_train.fit_labels_v4(scheme="perm")` 完全相同，只把亂數改成 `np.random.default_rng([20261224, r, f, s])`。r = 0 指原本那一組（`[20261220, f, s]`）。
- 其餘全部與 E1 相同：同一 (r, f, s) 的四個條件共用同一組置換標籤；配對池依置換後的標籤重建；配對抽樣的種子、模型初始化的種子、四格設定、early stopping、以 validation BCE 選模、c = 25 都不變；測試配對與成敗真值不變。
- 裝置：server B 的 RTX 3090（index 1），4 個 worker，`setup_torch(1)`，與 E1 相同。
- 只存逐次分數與 meta（npz），不存權重。

### 4.2 先量成本，再鎖定次數

1. 先把 r = 0 完整重訓一次（240 次），與 E1 存檔的 240 個置換標籤模型逐位元比較（逐次分數、validation loss、最佳 epoch、`y_fit_sha`、`sched_sha1`）。這同時是新執行程式的正確性檢查與成本量測；它不產生任何新的結果數字。逐位元比較不通過就不啟動 r ≥ 1。
2. 設 T 為 r = 0 這 240 次的實際經過時間。次數 N 依下表鎖定，在任何 r ≥ 1 的模型被評估之前寫進第 8 節：

| 條件 | N |
|---|---|
| 50 × T ≤ 8 小時 | 50 |
| 否則 20 × T ≤ 8 小時 | 20 |
| 否則 10 × T ≤ 8 小時 | 10 |
| 否則 | 只做 fold 0、seed 0 的小規模診斷（N = 10），明列為子集，不與完整 815 對的 I 混合 |

### 4.3 停止規則

- replicate 依編號 1, 2, …, N 逐一完成（一個做完才做下一個）。
- 期限 2026-12-21 08:00。屆時若未全部完成（例如 GPU 被他人占用），用已完整完成的 r = 1..k，記錄 k 與原因。
- 執行期間不評估任何 replicate 的 test 數字；評估在訓練結束（或期限）之後只跑一次。不依正負方向追加或停止。

### 4.4 每個 replicate 報告的量

以 815 對、max 聚合為主；last、mean、last5 並列。

- Hybrid 與 λ = 0 的 M4、M7 同場景 AUROC；G(Hybrid)、G(λ = 0)、I = G(Hybrid) − G(λ = 0)；M4、M7 的 Hybrid − λ = 0。
- 三個 seed 各自的值、五折各自的值（該折的配對）。
- 每個 replicate 自己的場景重抽區間（與原控制相同的算法），以及條件 (a)–(d) 在該 replicate 是否成立。
- 被選中的設定與最佳 epoch 的分布。

### 4.5 跨 replicate 的摘要與事先寫定的描述用詞

對 r = 1..N（r = 0 另列）：中位數、平均、標準差、最小、最大、負值次數、區間不含 0 的次數、原本 −7.0 在這 N 個值中的位置（有幾個比它小）。N = 10 時只作診斷，不估尾端機率。場景重抽的區間與跨置換的分布分開報告；不把 815 對乘上置換次數當成新資料。這個分布是在固定的測試集上、對置換與訓練的變異而言。

描述用詞（各自獨立判斷，可以同時成立）：

| 用詞 | 條件（max 聚合的 I） |
|---|---|
| 偏移重現 | N 個 replicate 中至少 80% 的 I < 0 |
| 原單次結果在尾端 | 比 −7.0 小的 replicate 少於 5%，且「偏移重現」不成立 |
| 控制不穩 | I 的跨 replicate 標準差 ≥ 各 replicate 場景重抽標準誤的中位數 |

聚合方式：對每一種聚合算「I < 0 的比例」。max 達 80% 而其他三種都未達 80%，寫「結果對聚合方式敏感」；四種都達 80%，寫「各種聚合都有偏移」，接著檢查配對池、選模與長度遮罩（第 4.6 節）；其他情形只列表。

三種情況都保留原 V4 的判定。

### 4.6 程式與篩選邏輯的檢查

不論結果都做，寫進 `checks.md`：

- 置換後的標籤：各部分各任務的失敗數不變；test 標籤是 NaN；同一 (r, f, s) 的四個條件 `y_fit_sha` 相同；不同 r 的標籤不同。
- 配對池與 BCE 的遮罩有沒有用到真實結局、結束時間或 test 資訊。已知的一點要量化：配對池要求兩端都有 25 次呼叫（`n_calls ≥ 25`）且在 E 之內，這是真實 episode 的性質；列出被這個條件排除的 episode 依真實成敗的數量，以及置換標籤下配對池依真實成敗的組成。
- 選模只看置換後的 validation 標籤。

輸出：`diagnostics/permutations.csv`（每個 replicate 一列）、`diagnostics/permutations/`（逐折、逐 seed、設定、紀錄）。

### 4.7 追加的檢查：未訓練模型的參考值（2026-12-20 16:35 寫定）

這一節是在看過 A 的結果（只有原本那一組置換）之後、在任何 r ≥ 1 的模型被評估之前加上的。A 的表顯示：用任務內置換或 Bernoulli 標籤訓練的四個模型，在 last、mean、last5 之下的同場景 AUROC 多在 54–58，區間下界多高於 50；這兩種標籤的抽樣彼此無關，但同一個 (組別, fold, seed) 的模型共用初始權重。所以要先知道「完全沒有訓練、沒有用到任何標籤」的模型在同一批配對上的數字，才能分辨這個水準來自標籤還是來自初始權重與輸入。

- 做法：對 M4、M7 的每個 (fold, seed)（seed 0–2），照 `fit_v4` 的步驟建立模型到第一個 optimizer step 之前為止（同樣的初始化種子與輸入統計量），不訓練；以 E1 模型 meta 的 `init_sha1` 核對初始權重相同。對 test fold 的 episode 計分，其餘（815 對、每對的計分、seed 平均、重抽、四種聚合）與第 3 節相同。初始權重若與四格設定無關，每個 (組別, fold, seed) 只算一次。
- 報告：四種聚合下 M4、M7 的同場景 AUROC 與 G = M7 − M4，附區間；三個 seed 各自的值。只作描述。
- 這個參考值不含 Hybrid 與 λ = 0 的差別（兩者初始權重相同），所以它不能說明 I 的偏移，只能說明各模型在置換標籤下的水準。
- 另外，第 4.4 節的逐 seed 值在跨 replicate 的摘要中也要分 seed 列出（每個 seed 的 I < 0 的比例），用來看偏移是否只出現在某一個 seed 的初始權重。
- 輸出：`diagnostics/init_reference.csv`、`diagnostics/init_reference/`。

## 5. R：ReAP 的必要驗證

### 5.1 程式檢查（不需要 GPU）

確認：失敗是正類；置換後的標籤傳到 stage 1 與 stage 2 的哪些量，哪些量仍來自真實 episode（例如 progress 目標中的 episode 長度、類別權重）；時間遮罩（前 25 次呼叫）；episode 分數的匯總（stage-2 sigmoid 的 running max）。

### 5.2 Max 與 Last

用既有的 15 個真實標籤模型與 fold 0、seed 0 的置換標籤模型的逐次分數，比較 max、last、mean（定義同第 3 節）。若逐次分數沒有存下來，重建畫面快取後重新計分（不重訓），並以 max 與存檔的 episode 分數比較。全部只作描述。

### 5.3 seed 0 其餘四折的置換（有餘裕才做）

啟動條件，三項都要成立：

1. S 與 A 已通過查核；
2. B 已在執行，預計在 12/21 06:00 前完成；
3. 四折的訓練預計在 12/21 08:00 前完成。

做法與 fold 0 完全相同（`v4_reap_perm.py` 的置換方式與種子慣例），只換折；用 server A、C、D（與 E2 相同的 GPU 型號），不用 server B。結果與同折、seed 0 的真實標籤模型並列，只作描述。條件不成立就不做，並寫明原因。ReAP 沒有同架構的無影像對照，不論結果如何都不拆算 Vision 的貢獻。

輸出：`diagnostics/reap/`。

## 6. W：報告修訂

1. 摘要中「研究發現」的段落改用補充文件第 5 節的寫法（英文，數字用正式的巨集）；保留 Early Score Fusion 與 M7 − M6 的數字及限制。
2. 正文第一次提到每個受控制失敗影響的結果時，就寫明控制狀態。Ranking 的多項「暫不判定」共用同一組控制失敗，正文集中說明一次；完整的判準與所有未通過的結果放在同一張附錄表。
3. ReAP − M4 的區間跨 0 屬於估計不夠精確，與控制失敗分開寫。
4. Visual Swap：能顯示模型會受影像影響，尚無法分辨結局線索與跨模態錯配。
5. One-Update 保留原紀錄，不重訓。
6. S 的配對分解核對通過後，以 post hoc analysis 放進附錄；A、B、R 的結果放進新的附錄小節，正文只在 E1 的段落加一兩句，不改判定。
7. 海報只改與上述一致所必需的文字。
8. 一頁繁中摘要 `diagnostics/summary.md`：已完成、未完成（附原因）、新舊結果分列、報告建議。

## 7. 交付檔案（`audit/results/final_1223_v4/diagnostics/`）

`prereg.md`（本計畫的 commit 與執行前設定）、`swap_decomposition.csv`、`aggregation.csv`、`permutations.csv`、`checks.md`、`summary.md`，以及各項的子資料夾。未執行的項目寫原因，不填預期數字。若發現實作錯誤，保留原值、修正版本與影響範圍，受影響的結果重新驗證。

說明文件放在 `docs/experiments/12_v4_diagnostics/`，查核紀錄放在 `docs/experiments/05_audit/`（檔名以 `v4d_` 開頭）。

## 8. 執行紀錄

（依時間附加；每一行寫台北時間。）

- 2026-12-20 15:43　計畫寫定並 commit。此時已知的只有補充文件給的數字（第 2 節的表、三個 seed 的置換 I：−5.46、−7.24、−8.34）與 V4 定稿的結果。
- 2026-12-20 16:07　鎖定第 4.2 節的 N（事後的探索性分析）。T = 447.7 秒（r = 0 的 240 次訓練的實際經過時間，`diagnostics/permutations/r0_check.json`；r = 0 與 E1 的 240 個模型逐位元一致）。50 × T = 22,386 秒（約 6.2 小時）≤ 8 小時，適用第 4.2 節表的第一列，N = 50。此時任何 r ≥ 1 的模型都還不存在（r = 1 為 0/240），也沒有任何 r ≥ 1 的數字。第 4.3 節的 k 事先定義如下：只計入 240 個模型都在期限（2026-12-21 08:00）之前寫完（meta 的 `written_at`）的 replicate；在期限前開始、期限後才完成的 replicate 不計入 k，另列。啟動時另設 `CUDA_DEVICE_ORDER=PCI_BUS_ID`，使 CUDA 的編號與 nvidia-smi 一致。
- 2026-12-20 16:10　啟動 r = 1..50（事後的探索性分析）：16:08:23 在 server B（index 1）的 tmux session `v4d_perm` 啟動 driver，期限 2026-12-21 08:00，程式版本 `509775c`。已確認 4 個 worker 都在 index 1、r = 1 的模型開始寫出。預計完成 = 啟動時間 + 50 × T ≈ 2026-12-20 22:21。執行期間不評估任何 test 數字。
- 2026-12-20 16:31　第 5.3 節的決定：**啟動**（事後的探索性分析，只作描述）。三項條件：(1) S 與 A 已通過查核（主流程提供：兩項查核都通過，A 的查核見 commit `e254b85`）；(2) B 已在執行：16:11 在 server B 上看到 tmux session `v4d_perm`，driver 紀錄中 r = 1 正在寫出模型（16:11:09 為 75/240，約 163 秒），沒有 STOP 或 DONE；以這個速度每個 replicate 約 520 秒，50 個約在 12/20 23:30 前後完成，早於 12/21 06:00；(3) 依 `diagnostics/reap/launch_plan.md` 約需 2 小時 55 分；16:11 的 `gpu_status.sh 8000` 顯示 server A index 0 與 server D index 0 閒置，所以預計遠早於 12/21 08:00。三項都成立。做法：16:11–16:19 在 server A（CPU）執行 `v4_diag_reap_perm.py` 的 `setup`、`check`（fold 0 全部與 E2 外洩檢查相同）、`frames`（436 秒，畫面快取重建）、`selftest`（通過）；16:20 再跑一次 `gpu_status.sh 8000`（server A index 0、server D index 0 閒置；server B 不用，server C 與他人共用不用），16:20:10 啟動訓練：server A index 0（tmux `v4d_reap_A`）依序做 fold 2、4；server D index 0（tmux `v4d_reap_D`）依序做 fold 1、3。程式是 mirror 上的 commit `0507fe7`（`v4_diag_reap_perm.py` 與 `v4_reap_*.py` 自 `c37155e` 起沒有變）。nvidia-smi 確認兩邊的行程都在 index 0（約 4.7 GB）。每折完成時寫 `$COMP_WORK/v4/diag/reap/DONE_<fold>`。實測速度比 E2 慢（16:26–16:31：server A 約 3.2 step/s，server D 約 2.7 step/s），以此推算每折約 6,300 秒（A）與 7,500 秒（D）；預計 fold 2 約 18:05、fold 1 約 18:25、fold 4 約 19:50、fold 3 約 20:30 完成訓練。評分在四折都完成後一次做；目前沒有任何 test 數字。
- 2026-12-20 16:35　加入第 4.7 節（未訓練模型的參考值，以及跨 replicate 摘要分 seed 列出）。此時已知 S、A 與 R（第 5.1、5.2 節）的結果；r ≥ 1 的置換 replicate 正在訓練（已寫出 r = 1 到 r = 4 的模型檔），沒有任何一個被評估過，ReAP 其餘四折也還沒有任何 test 分數。
- 2026-12-20 16:41　第 4.7 節的執行（事後的探索性分析，只作描述）：程式 `v4_diag_init.py` 在執行前 commit（`5186daf`）。16:41 執行 `gpu_status.sh 3000` 後，在 server B 的 index 1（tmux `v4d_init`，`CUDA_DEVICE_ORDER=PCI_BUS_ID`，`--require-index 1`）執行 `score`，約 11 秒結束；同一分鐘在 server B 以 CPU 執行 `analyze`。重建的 30 個未訓練模型與 E1 的 `init_sha1` 比對 848 個檔，848 個一致。結果 commit `89a85e2`，說明文件 `11e588f`。沒有讀取或評估任何 r ≥ 1 或 ReAP 新折的模型與分數。（這一行在 16:50 依查核意見補記；查核 commit `bbb4caf`，修訂只改 `init_reference.md` 的文字，見該文件第 8 節。）
- 2026-12-20 17:03　兩項紀錄。(1) 第 4.7 節已執行：2026-12-20 16:41 在 server B（index 1）對 30 個未訓練的模型計分（程式版本 `5186daf`；初始權重與 E1 的 848 個模型檔記錄的 `init_sha1` 全部相同），結果在 `diagnostics/init_reference.csv`，已通過獨立查核。(2) 在評估任何 r ≥ 1 之前先定下第 4.5 節「原單次結果在尾端」的比較值：以 r = 0 未進位的 I（−0.070143，即表中的 −7.0）為準，計算有幾個 replicate 的 I 比它小；與進位後的 −0.070 比較的次數另列，不作為判斷依據。各描述用詞的分母是實際使用的 replicate 數 k。評估程式 `v4_diag_perm_eval.py`（`35755a8`）已寫好並只在 r = 0 與合成資料上測試，尚未對任何 r ≥ 1 執行。
- 2026-12-20 19:21　第 5.3 節完成（事後的探索性分析，只作描述）。訓練完成時間（完成標記）：fold 2 17:17:50（server A）、fold 1 17:40:46（server D）、fold 4 18:19:18（server A）、fold 3 19:00:33（server D）；兩個 stage 都跑到第 10,000 步，四折的 checkpoint 都在，紀錄中沒有錯誤；訓練時間 4,833／3,458／4,786／3,686 秒（fold 1／2／3／4）。評分前先 commit `perm_eval` 的擴充（每折的逐次分數描述與 fold 0 的重現檢查，`3209419`；只在 fold 0 試跑過）。評分每折一次，每次前跑 `gpu_status.sh 8000`（19:07、19:09、19:13、19:15、19:17）：server A index 0 每次都記憶體不足（別人的工作），所以四折都在 server D index 0（RTX 4090）評分：fold 3 19:09、fold 4 19:13、fold 1 19:15、fold 2 19:17（各 82–93 秒）；fold 1、2 原定在 server A，這是偏離 `launch_plan.md` 的地方。server B 沒有使用。評估 `v4_diag_reap.py perm_eval` 只跑一次（19:19，server D，CPU，程式 `3209419`）；fold 0 的兩列與 `table_e2.csv` 完全相同。結果在 `diagnostics/reap/perm_folds.csv`，說明在 `docs/experiments/12_v4_diagnostics/reap.md` 第 7 節。V4 的判定不變；置換標籤的模型檔與畫面快取保留。
- 2026-12-20 19:30　第 5.1、5.3 節的文字更正（事後的探索性分析；依 ReAP 軌的獨立查核 `docs/experiments/05_audit/v4d_reap.md`，commit `daed307`）。M1：`reap.md` 第 1、2 節與 `diagnostics/reap/checks.md` 第 3 節原寫置換後 318 個目標 = 1 的樣本「全部是最後一次呼叫」；依 `v4_reap_common.CallDataset` 的取樣規則，stage 2 的 318 個是 159 筆在 25 次呼叫內結束的真成功 episode 的最後一次與倒數第二次呼叫各 159 個，stage 1 另有 159 個（最後一次呼叫）。m1：`reap.md` 第 7 節補上 fold 0 的置換與真實標籤模型也在不同 GPU 型號上評分（E2 本來的情形）。m2：沒有區間的平均值與點估計改用「較大／較小／小於」。只改文字；沒有重跑任何計算，`facts.json`、`perm_folds.csv` 與巨集都沒有改變，V4 的判定不變。說明在 `reap.md` 第 8 節。`docs/report/main.tex` 的 ReAP 附錄有同樣的「last call」寫法，不在本軌範圍，交給報告修訂。
- 2026-12-20 23:49　第 4.3–4.7 節的單次評估（事後的探索性分析，只作描述）。完成：driver 於 23:33:47 寫出 DONE（r = 1..50 全部完成，每個 replicate「complete (rc 0)」、worker 回傳碼都是 0、紀錄沒有錯誤；最後一個模型寫於 23:30:35，早於期限），依 16:07 的規則 k = 50。訓練程式在執行期間沒有改（`git log 509775c..HEAD` 對執行程式、driver 與 `complementarity/src` 是空的）。評估 `v4_diag_perm_eval.py --final` 只跑一次：23:39:24–23:40:44，server A 的 CPU，mirror 版本 `eb96006`（評估程式自 `35755a8` 起未改；23:39:07 有一次因工作目錄錯誤而沒有執行程式的啟動失敗，紀錄與輸出都沒有寫入），檢查全部通過，結果 commit `271c945`。描述用詞（分母 k = 50）：偏移重現不成立（max 的 I < 0 為 37/50 = 74%）；原單次結果在尾端不成立（比 r = 0 未進位的 I 小的有 5/50 = 10%）；控制不穩成立（跨 replicate 標準差 3.3 points ≥ 重抽標準誤中位數 2.8 points）；聚合方式的規則是「只列表」（I < 0 的比例 max 74%、last 64%、mean 70%、last5 68%，都未達 80%）。第 4.6 節的檢查對 r = 0..50 全部通過（`permutations/checks_46.json`）。V4 的判定不變：G(Hybrid)、I、Δ7 仍暫不判定；沒有計算真實標籤的 I 減去任何置換標籤的值。說明在 `docs/experiments/12_v4_diagnostics/permutations.md` 第 5.2–5.15 節。
- 2026-12-21 00:03　第 4.6 節與第 4.3–4.7 節寫作的更正（事後的探索性分析；依置換 replicate 軌的獨立查核 `docs/experiments/05_audit/v4d_perm_results.md`，判定通過，0 個 major、1 個 minor、3 個 nit）。minor 1：第 4.6 節要求的 `checks.md` 原本沒有寫，也沒有記為差異；補上 `diagnostics/permutations/checks.md`（索引，指向 `checks_46.json`、`checks.json`、`label_checks.json`、`pool_by_true_outcome.csv`，沒有新數字），與 ReAP 軌的 `reap/checks.md` 同樣放在子資料夾；第 7 節的 `diagnostics/checks.md` 不由本軌寫。nit：`docs/report/v4d_perm_table.tex` 改由 `v4d_report_numbers.py` 以 `permutations.md` 第 5.4 節的寫法印出進位後為 0.0 的值（多一位小數）與浮點殘差（`0.0*`），並加表註；`v4d_numbers.tex` 只加說明註解，巨集的值不變，`--check` 通過；`permutations.md` 第 0 節的時間（23:46／23:47）並列；評估紀錄的位置記為與規定的差異。沒有重跑評估，沒有任何估計值或描述用詞改變；V4 的判定不變，G(Hybrid)、I、Δ7 仍暫不判定。說明在 `permutations.md` 第 5.15、5.16 節。
- 2026-12-21 00:22　收尾（事後的探索性分析）。報告第二輪 `a77dcd7`（附錄 K.3 重複置換、K.4 ReAP 的更正與四折、正文 E1 與 E2 各加一兩句；35 頁，正文到第 7 頁）與海報 `cb01c43`（第 6.7 節：兩個註腳、分析 B 方塊、Status 一行）已完成，兩者尚未經過獨立查核。第 7 節逐項：`prereg.md`、`swap_decomposition.csv`、`aggregation.csv`、`permutations.csv`、各項子資料夾（`swap/`、`aggregation/`、`permutations/`、`init_reference/`、`reap/`、`figures/`）都在；`checks.md`（全回合的檢查總表，含發現問題的檢查與未檢查的事）與 `summary.md`（第 6.8 節的一頁摘要，新舊結果分列）本次寫出；說明文件在 `docs/experiments/12_v4_diagnostics/`（含本次寫的 `README.md`），查核紀錄是 `docs/experiments/05_audit/v4d_*.md` 八份。沒有交付或沒有執行的：組員對配對分解表的人工核對（不由 agent 做）；ReAP 那條路徑的介入檢驗（計畫沒有安排）；`v4d_swap.md` minor 1 與 `v4d_aggregation.md` minor 1 沒有處理（只涉及寫法與格式，數字不變）。實作錯誤：ReAP 試跑時發現並在 commit 前修正的兩處程式錯誤，記在 `reap.md` 第 6 節；三份查核第一輪找到的 4 個 major 都是文件文字，已更正並重新查核。沒有改任何數字、描述用詞或 V4 的判定。
- 2026-12-21 00:35　報告第二輪（`a77dcd7`）與海報（`cb01c43`）的兩份獨立查核都通過（數字 `41bc3ee`：0 個 major、1 個 minor、3 個 nit；用詞與規則 `7e92854`：0 個 major、7 個 minor、5 個 nit），依查核意見修訂（事後的探索性分析，只改文字）。minor 逐項：正文 Stage 3 (ii) 與海報 E1 註腳改用描述用詞的固定英文名稱（“control unstable” 成立，“shift reproduced”（80% 的門檻屬於它）與 “original set in the tail” 不成立）；正文寫出跨 replicate 的分布以固定的測試配對與共用的初始權重為條件；附錄 J 的指標句註明只描述置換與訓練的變異、不含其他初始化；時間表與 K.3 寫出第 4.7 節在 16:35 加入（看過聚合結果之後、任何 replicate 被評估之前）；海報四處事後內容（分析 B、E1、E2 註腳、Status）都加上 exploratory；K.3 的檢查段改指 `checks_46.json`（`iii_real_episode_filters`）與 `permutations.md` 第 4.2 節；K.4 的裝置一句改為只量過一個模型（fold 0、seed 0）、這幾折沒有量。nit：Table 37 的表註寫出 repository 中的路徑（改 `v4d_report_numbers.py` 的表註文字並重新產生，`--check` 通過，`v4d_numbers.tex` 不變）；Table 8 的 I 列加上 (b) 的次數；正文加回指向 K.2 的參照；K.3 Levels 一句限定在 last、mean、last5；`summary.md` 寫明配對分解不是因果分解；`summary.md`、`checks.md`、`STATUS.md` 與索引中「尚未經過獨立查核」改為查核結果。沒有處理：`summary.md` 超過一頁、Table 38 與 37 的順序與第 32 頁的間距。報告 35 頁，正文到第 7 頁，0 個 overfull、0 個未定義的參照，先前呼叫的巨集 id 都在；海報一頁，E1 註腳為了不超出方塊而縮短（仍 9 行），其餘版面不變。沒有改任何數字、描述用詞的結果或 V4 的判定。
- 2026-12-21 00:42　最終查核 `docs/experiments/05_audit/v4d_final.md`（HEAD `b0b2924`）通過：0 個 major、2 個 minor、4 個 nit。處理：`prereg.md` 補一行地位說明（有日期）；報告附錄 K.1 加一句「另一位組員的人工核對尚未完成」，K.4 的裝置一句寫明沒有量的是哪些模型；`summary.md` 縮短兩則並更新；`checks.md` 加第 9 節；索引加上最終查核；STATUS 更新。只改文字，沒有數字或判定改變。這一回合在 server 上啟動的 tmux session 已關閉。本計畫到此結束。
