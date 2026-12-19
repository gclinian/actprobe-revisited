# E2：外部方法的可行性紀錄（PLAN_1223_V4 第 4.1 節）

- **查核時間**：2026-12-19 14:15–14:25（台北時間，`TZ=Asia/Taipei date`）。只查公開資料：桌面研究，沒有訓練或推論，也沒有執行任何方法的程式。ReAP 的官方 repository 只 clone 到本機暫存目錄閱讀原始碼，沒有安裝，也沒有執行。
- **對外查詢的內容**：只有論文標題、arXiv 編號、作者名與公開網址。查詢中沒有本專案、成員或機器的任何資訊。
- **依據**：`docs/plan/PLAN_1223_V4.md` 第 4.1–4.3 節（可行的定義：第 2–6 項都成立，而且第 1 項成立（官方實作），或第 7 項判定可以在期限內重作；另外必須在 **12/20 12:00** 前完成一折、一個 seed 的訓練與 validation；Foresight 的 World Model 不從頭訓練）。
- **結論**：**ReAP 與 Foresight 都不符合第 4.1 節「可行」的定義。建議改做第 4.3 節的備案 Gated Fusion**（自建的架構檢查，不是外部方法）。是否採用由主流程決定，寫進 PLAN 第 8 節。

- **讀這份紀錄時請注意**：這次查核是對照設定文件的草稿做的，文中的「第 4.1 節的定義」與「第 4.3 節的備案」指草稿的節號。定稿的 [`PLAN_1223_V4.md`](../../plan/PLAN_1223_V4.md) 把查核結果寫在第 4.1 節，選定規則在第 4.2 節，備案在第 4.4 節。主流程的決定見本文件第 7 節。

## 1. 來源（存取時間都是 2026-12-19，台北時間）

| # | 來源 | URL | 存取時間 |
|---|---|---|---|
| S1 | ReAP arXiv 摘要頁（v1，2026-10-12） | https://arxiv.org/abs/2610.16309 | 14:16 |
| S2 | ReAP 全文 HTML（v1） | https://arxiv.org/html/2610.16309v1 | 14:16 |
| S3 | ReAP 的 arXiv API 中繼資料（摘要原文；comment 欄位是空的） | http://export.arxiv.org/api/query?id_list=2610.16309 | 14:16 |
| S4 | ReAP 官方 repository（README 引用 arXiv:2610.16309，作者與論文相同；授權 MIT） | https://github.com/jerryliujy/ReAP | 14:17 |
| S5 | 同一個 repository 的 commit 列表（`git ls-remote` 與匿名 clone，只讀原始碼） | https://github.com/jerryliujy/ReAP.git | 14:18 |
| S6 | DINOv2-L 權重（ReAP 需要的唯一預訓練權重） | https://huggingface.co/facebook/dinov2-large （API：https://huggingface.co/api/models/facebook/dinov2-large） | 14:19 |
| S7 | Foresight arXiv 摘要頁（v1，2026-06-22） | https://arxiv.org/abs/2606.23085 | 14:16 |
| S8 | Foresight 全文 HTML（v1） | https://arxiv.org/html/2606.23085v1 | 14:16 |
| S9 | Foresight 作者頁 | https://haoranzhangumich.github.io/Forsight_web/ | 14:16 |
| S10 | 第一作者的公開 GitHub repository 列表（未登入的 GitHub API） | https://api.github.com/users/haoranzhangumich/repos | 14:20 |
| S11 | GitHub repository 搜尋（未登入的 API，查詢詞只有論文標題與編號） | https://api.github.com/search/repositories?q=ReAP+failure+monitoring 等 | 14:17–14:20 |
| S12 | V-JEPA 2 官方 repository（Foresight 的 World Model 來源） | https://github.com/facebookresearch/vjepa2 | 14:22 |
| S13 | 網頁搜尋：Foresight 標題加 "github code" | （搜尋結果只有論文、作者頁與第三方摘要，沒有程式） | 14:20 |

兩個 arXiv 編號都對得上論文，而且主題都是機器人 Policy 的失敗預測／監控：

- 2610.16309 = "ReAP: From Visual Failure Recognition to Action-Conditioned Risk Prediction for Runtime Failure Monitoring"，作者 Jingyuan Liu, Yunpeng Qing, Changxu Wei, Zhi Hou（S1）。
- 2606.23085 = "Foresight: Failure Detection for Long-Horizon Robotic Manipulation with Action-Conditioned World Model Latents"，作者 Haoran Zhang, Yifu Lu, Boyang Wang, Xuhui Kang, Yen-Ling Kuo, Zezhou Cheng, Mengdi Wang, Odest Chadwicke Jenkins（S7）。

## 2. 本專案已有的輸入（清單）

| 項目 | 內容 | 出處 |
|---|---|---|
| 動作 A | 每次 Policy 呼叫被執行的 action chunk：`chunks_env[:, 0]`，50 × 7，env 空間，float16。每次呼叫只執行前 10 步（呼叫間隔 10 個 env step），與記錄的逐步動作比對，最大差 4.9e-4 | `complementarity/src/comp/rq3_data.py` 開頭說明；`docs/experiments/03_rq3/pipeline_and_no_vision.md` 第 6、183、209 行 |
| 本體狀態 P | `call_state`，(n_calls, 8)：末端位置 3、axis-angle 3、夾爪 qpos 2 | `rq3_data.py` |
| 影像（原始像素） | 重現的 RGB：`agent` 與 `wrist` 兩個相機，各為 (n, 256, 256, 3) uint8，**只有每次 Policy 呼叫時的那一格**（不是每個 env step），每筆 episode 只存前 min(n_calls, 25) 次呼叫。共 71,570 次呼叫、143,140 張影像、10.48 GB，放在 server 的 `$COMP_WORK/frames/` | `docs/experiments/01_rendering/full_render.md`、`pilot.md` 第 217–220 行 |
| 影像特徵 | Frozen DINOv3 ViT-B/16：每次呼叫、每個相機的 CLS 與 patch-mean（各 768 維 float16）。**沒有存逐個 patch 的 token** | `docs/experiments/01_rendering/encoder.md`（特徵定義） |
| 模型輸入的快取 | `dataset.npz`：A (N, 25, 350)、P (N, 25, 8)、L、n_calls、fail、task_id、cell_id、fold、in_E 等（N = 3,000）；`vis_<tag>.npy` (N, 25, 3072) | `rq3_data.py` |
| 標籤 | 每筆 episode 的最終成敗（`fail`）與總呼叫數 `n_calls`。**沒有**逐步的失敗時間或失敗類型標註 | `rq3_data.py`；PLAN 第 4.1 節第 3 項 |
| 其他 | 任務編號；場景（cell）與 fold；Policy 內部特徵以外沒有額外感測 | 同上 |
| 切分 | 5 折，以場景為單位；test = 該折場景，validation = 其餘場景在每個任務內抽 20%，其餘是 train。**沒有**另外留只含成功 episode 的 calibration 部分 | `rq3_data.py`；PLAN 第 2 節 |

## 3. ReAP（arXiv 2610.16309）

方法摘要（S2 第 4 節）：Stage 1 用 frozen DINOv2 抽 patch token，經 Perceiver 式 cross-attention（32 個 latent query）、mean pool 與線性投影得到 z_t，再由 detector head 輸出目前的風險；Stage 2 凍結 detector，以 z_t、latent token 與「目前 Policy 呼叫提出的前 H 個動作」預測 H 步之後的 representation，再用同一個 detector head 得到未來風險。兩個分支各自以 held-out 成功 rollout 校準時間變化的門檻，以 OR 合併。

| # | 項目 | 結果 | 證據（引文與 URL） |
|---|---|---|---|
| 1 | 官方程式與授權 | **成立**。官方 repository `jerryliujy/ReAP`，`main` = commit `8cabd01d2babab61787b251cc9f80768d4e1879e`（2026-12-08，"Release ReAP training, evaluation, and inference code"），之前只有一個加入 LICENSE 的 commit `8b8e9f55`。沒有 GitHub release 或 tag。授權 MIT，允許研究使用 | README："If you use ReAP in your research, please cite our [paper](https://arxiv.org/abs/2610.16309)"；"[MIT License](LICENSE). Third-party components retain their original licenses."（S4、S5）。論文的 arXiv 頁沒有程式連結（S1），repository 是用標題搜尋 GitHub 找到的（S11）；README 的作者與單位和論文相同 |
| 2 | 預訓練權重 | **成立（只需要通用編碼器）**。只需要 DINOv2-L：`facebook/dinov2-large`，revision `47b73eefe95e8d44ec3623f8890bd894b6ea2d6c`，Apache-2.0，不是 gated。沒有釋出 ReAP 的 detector 或 predictor 權重，但論文本來就在每個 policy–benchmark 設定上從頭訓練這兩個小模型，所以不需要。和我們的資料相容：它吃一般 RGB，會把影像 resize/pad 成 224×224。**但它和我們已抽好的 DINOv3 特徵不相容**：需要逐 patch 的 DINOv2-L token，只能從原始影像重新編碼 | 論文："For each camera view, dense patch tokens are extracted using a frozen DINOv2 … backbone."；Table 8 "Visual backbone: DINOv2-Large"（S2）。程式 `models/detector.py`：`Dinov2Model.from_pretrained(str(backbone_dir), local_files_only=True)`，每個 batch 都在線上跑 DINOv2（S5）。權重：S6 |
| 3 | 需要的輸入欄位 | **只有改寫之後才成立**。需要：兩個相機的原始 RGB、每個 env step 執行的動作、每一格的結果（success/failure）、episode 長度。不需要本體狀態或任務編號。我們有兩個相機的原始 RGB 與執行的動作，但：(a) **影像只有每次呼叫一格（每 10 個 env step 一格）**，原方法在每個 env step 都取一個訓練樣本，而且以「t 到 t+H」的未來影像為目標（H = 10 個 env step）。在呼叫層級上，H = 10 剛好對到下一次呼叫的畫面，執行的 10 個動作就是 chunk 第 0 列的前 10 步，所以可以改成「每次呼叫一個樣本」，但取樣密度只有原本的 1/10；(b) 只存前 25 次呼叫，第 24 次呼叫沒有未來畫面（程式會截到最後一格）；(c) 官方 loader 只讀 **LeRobot v3** 格式（parquet 加上每個相機的 mp4，用 PyAV 依時間戳 seek），我們的影像是 npz，需要轉檔（mp4 有損）或改寫 loader；(d) 訓練與選模**需要一個只含成功 episode 的 calibration split**（checkpoint 依 validation bTWA 選，門檻在 calibration 上擬合），我們的切分沒有這一份，必須從 train 場景再切出來，這樣 train 會和 M4、M7 不同（違反第 4.2 節「相同切分」），否則就得改選模規則 | 論文："Each training sample pairs the current observation O_t with the H actions executed before the future observation O_{t+H}."；"Prediction horizon H: 1 (OpenVLA), 10 (others)"（S2 附錄 C.3）。程式 `data/rollouts.py`：`self.samples = [(ep, t) for ep, row in self.episodes.items() for t in range(int(row["length"]))]`；讀 `meta/episodes/*.parquet`、`observation.state`、`action`、`result` 與 `videos/observation.images.<camera>`（S5）。README："calibration | Fit thresholds with successful episodes only."、"The four splits must be disjoint"（S4）。`training/validation.py`："Checkpoint selection using independently calibrated validation bTWA."（S5） |
| 4 | 標籤是否只需要最終成敗 | **成立，附註**。不需要失敗時間標註，但訓練目標不是二元標籤：失敗 episode 在第 t 格的目標是 t/(T−1)，用到 episode 的最終長度 T（我們可以由 `n_calls` 得到）。若只餵前 25 次呼叫，T 會被截成 25，目標的意義就和原方法不同；要用真正的長度，必須改 loader | 論文："Both models are trained on successful and failed rollouts collected from the policy, using only episode-level outcomes. For rollout i of length T_i, the risk target is y_{i,t}=0 if the rollout succeeds and y_{i,t}=t/(T_i−1) if it fails"（S2 第 3 節）。程式 `data/preprocessing.py`：`progress_label(result, frame, length)`（S5） |
| 5 | 推論是否只用當下的影像與計畫的動作 | **成立**。Detector 只看 O_t；predictor 看 O_t 與目前這次呼叫提出的前 H 個動作；未來影像只在訓練時當作目標。評估程式明確關掉未來影像 | 論文："At inference, the predictor evaluates the first H actions proposed by the current policy query."（S2 附錄 C.3）。程式 `evaluation/scoring.py`：`Rollouts(run.data, source_split, run.stage, include_future_image=False)`（S5） |
| 6 | 運算量 | **不成立（依官方設定估計；論文沒有報訓練時間）**。官方設定每個 stage 10,000 個 optimizer step × 有效 batch 64（4 × accumulation 16）= 640k 個樣本。DINOv2-L 不快取，每個樣本都要重跑：detector 每個樣本 2 張影像，約 1.28M 次 forward；predictor 每個樣本有目前與未來兩格、各 2 個相機，約 2.56M 次 forward。DINOv2-L/14 在 224 輸入約 257 個 token、約 3 億參數，一次 forward 約 1.6e11 FLOP，合計約 6e17 FLOP。以消費級單卡實際 40–80 TFLOPS（bf16）估計，**一折、一個 seed 光是 encoder 的 forward 就約 2–4 小時**，還沒算 PyAV 的逐格 seek 解碼（預設只有 2 個 worker）、每 2,000 step 一次的 validation 與 calibration 評分，以及 Perceiver 與 predictor 的訓練。全量 5 折 × 3 個 seed 約 30–60 GPU 小時。把 DINOv2-L patch token 快取起來可以大幅縮短：71,570 次呼叫 × 2 個相機 × 256 × 1024 × 2 bytes ≈ 75 GB，編碼一次約數分鐘。但這樣就關掉了官方的訓練時影像增強，也必須改寫 data path，屬於「改寫」，而且時間仍未經量測 | 論文："Each detector and predictor is trained on a single NVIDIA A800 80GB GPU."；Table 8 "Batch size 64 / Training steps 10k"（S2 附錄 C.3）。設定 `configs/detector/pi0_libero.yaml`：`steps: 10000`、`batch_size: 4`、`accumulation_steps: 16`、`workers: 2`、`save_every: 2000`（S5）。論文全文查不到訓練所需時間（S2） |
| 7 | 沒有官方程式時能否重作 | 不適用（有官方程式）。補充：論文與程式寫得夠清楚，改寫的範圍可以界定：轉 LeRobot v3 或改 loader、呼叫層級的取樣、真正的 episode 長度、calibration split 或選模規則、快取 patch token。估計 0.5–1 個工作天的開發與單元測試，之後才是訓練時間 | S2、S5 |

**ReAP 判定：不符合第 4.1 節「可行」的定義。**

- 第 1、2、5 項成立。第 4 項成立（附註）。
- 第 3 項只有在改寫之後才成立：要改成呼叫層級的樣本、轉換資料格式，還要加一份只含成功 episode 的 calibration split，或改掉選模規則。後者會讓訓練資料或選模和 M4、M7 不同。
- 第 6 項依官方設定估計不成立：一折、一個 seed 在一張卡上約 2–4 小時以上。改寫後（快取 patch token、不做影像增強）也許能在兩小時內完成，但沒有量測，桌面研究無法確認。
- 時程：現在（12/19 下午）到 12/20 12:00 之間，要完成環境（Python 3.11、torch 2.7.0、transformers 4.57.3、PyAV）、下載 DINOv2-L、改寫資料管線與測試，再跑完一折、一個 seed。這會與 E1 的實作和查核搶時間，而 PLAN 第 4.3 節與第 7 節都要求先保住 E1。
- 第 4.2 節的限制照樣適用：ReAP 內部沒有不含影像的對照（論文只有把動作歸零的消融，是「有影像、無動作」），所以即使執行，也只能比較整套方法。

要讓 ReAP 成為「可行」，需要的具體條件（供主流程參考，不是建議）：

- 程式：repository `jerryliujy/ReAP` @ `8cabd01d2babab61787b251cc9f80768d4e1879e`，權重 `facebook/dinov2-large` @ `47b73eef…`。
- 資料欄位：`agent`、`wrist`（呼叫層級，前 25 次）對應 `main`、`wrist`；`chunks_env[:, 0, :10, :]` 當成兩次呼叫之間執行的 10 個動作；`fail` 反轉成 `result`；`n_calls` 當成長度。
- 標明「改寫」：呼叫層級的取樣、patch token 快取、不做影像增強、calibration 的處理。
- 12/20 12:00 前要實際量到一折、一個 seed 的時間 ≤ 2 小時，而且不影響 E1。

## 4. Foresight（arXiv 2606.23085）

方法摘要（S8 第 4 節與附錄 7）：以 V-JEPA 2-AC（ViT-g 編碼器，frozen）加上一個在各 benchmark 的 rollout 上**從頭訓練**的 action-conditioned predictor（24 層、寬 1024）。在每次重新規劃時，取 8 格影像的觀測窗得到 z_h，再以 Policy 預測的 action chunk 得到 z_p。z_p 加上位置編碼後送進 causal Transformer（或 LSTM、MLP）failure detector，最後用 functional conformal prediction 校準門檻。

| # | 項目 | 結果 | 證據（引文與 URL） |
|---|---|---|---|
| 1 | 官方程式與授權 | **不成立**。作者頁的程式按鈕標示 "Code (TBD)"，而且不是連結；arXiv 頁沒有程式連結；第一作者的 19 個公開 repository 中只有網頁 `Forsight_web`（2026-06-23），沒有方法程式；GitHub 與網頁搜尋都找不到 | 作者頁 HTML：`<span class="link-btn-tbd"> <i class="fab fa-github"></i> Code (TBD) </span>`（S9）；S7、S10、S11、S13 |
| 2 | 預訓練權重 | **不成立**。公開的只有 V-JEPA 2-AC 的 checkpoint（`vjepa2-ac-vitg.pt`，S12：README 列有 https://dl.fbaipublicfiles.com/vjepa2/vjepa2-ac-vitg.pt ，repository 大部分是 MIT）。Foresight 不用其中的 AC predictor，而是在每個 benchmark 上**從頭訓練** predictor；沒有釋出任何訓練好的 predictor 或 detector。PLAN 規定 World Model 不從頭訓練，所以這一項不成立 | 論文："We freeze the visual encoder of the pretrained world model [3] and then attach and train an action-conditioned predictor from scratch."；"The visual encoder remains frozen, and the predictor is trained from scratch for all experiments."（S8 第 1 節、附錄 7） |
| 3 | 需要的輸入欄位 | **不成立**。每次重新規劃需要「8 格、不重疊的滑動窗」影像（tubelet size 2）；我們每次呼叫只有一格影像（每 10 個 env step 一格）。256×256 的影像尺寸與 7 維 action chunk 我們有 | 論文："At each replanning step, the model receives a sliding window of 8 frames (non-overlapping) as the observation context, together with the policy-predicted action chunk"（S8 附錄 7） |
| 4 | 標籤是否只需要最終成敗 | **成立（標籤本身）**，但加權方式沒有寫清楚：論文提到 "early-detection weighting"，沒有給公式 | 論文："Foresight is trained using only final task-level success or failure labels."（S7 摘要）；"each timestep inherits the rollout-level label, with early-detection weighting applied to encourage high scores before or during failure events."（S8 第 4.3 節） |
| 5 | 推論是否只用當下的影像與計畫的動作 | **成立** | 論文："using only the current observation context and the policy's next predicted action chunk"；"A causal attention mask ensures that the score at timestep t depends only on features up to and including t."（S8 第 3 節、附錄 7） |
| 6 | 運算量 | **不成立**。Predictor 要從頭訓練 200 個 epoch（LIBERO：單張 H200、batch 256），detector 訓練 300 個 epoch；編碼器是 ViT-g（約 10 億參數）。論文沒有報訓練時間，但規模遠超過「一張卡、兩小時、一折一 seed」 | 論文："cosine annealing to 0 for 200 epochs total … For LIBERO we train on a single H200 GPU with batch size 256"；"300 training epochs with batch size 512 on a single H200 GPU"（S8 附錄 7） |
| 7 | 沒有官方程式時能否重作 | **不能在期限內重作**。架構與超參數寫到大致可以重建（V-JEPA 2 的 AC 訓練程式是公開的，S12），但：(a) 必須從頭訓練 AC predictor，違反 PLAN 的規則；(b) 需要每次呼叫 8 格的影像窗，我們沒有，要重新算圖；(c) "early-detection weighting" 沒有定義；(d) 運算量見第 6 項。估計至少數個工作天加上大量 GPU 時間 | S8、S12 |

**Foresight 判定：不可行。** 第 1、2、3、6 項不成立，第 7 項也無法在期限內完成；另外它需要從頭訓練 World Model 的 predictor，PLAN 明確排除這一點。

## 5. 建議

**改做第 4.3 節的備案 Gated Fusion（GF6、GF7）**，明列為自建的架構檢查，不是外部方法。理由：

1. 兩個外部方法都不符合第 4.1 節的定義（第 3、4 節）。
2. ReAP 是唯一有官方程式的候選，但要讓它在我們的資料上執行，需要改寫資料管線、切分或選模規則，運算時間也沒有確認。在 12/20 12:00 之前完成，風險會直接排擠 E1 的實作與查核。
3. 備案重用既有的 DINOv3 特徵、切分與訓練流程。若備案也會排擠 E1 的查核，依第 4.3 節只保留這份紀錄，把備案標為「未完成」。

**主流程若仍想試 ReAP**，必須在第 8 節寫明以下各點，而且早於任何 test 數字：

- 這是「改寫」（呼叫層級的取樣、patch token 快取、不做影像增強、calibration split 的來源）。
- 實測一折、一個 seed 的時間是否 ≤ 2 小時。
- 因為沒有不含影像的內部對照，只能比較整套方法。

## 6. 無法確認的事

- **ReAP 的實際訓練時間**：論文與 README 都沒有寫；第 3 節第 6 項是以 FLOP 粗估，沒有量測。快取 patch token 之後的時間也沒有量測。
- **`jerryliujy/ReAP` 的身分**：論文本身沒有連結到這個 repository。官方身分是由 README 的標題、作者、單位與引用的 arXiv 編號判斷的；帳號名稱和第一作者的對應沒有其他獨立證據。這個 repository 只有 2 個 commit，沒有 release，也沒有附 LIBERO 的設定以外的範例資料，我們沒有執行它，所以不知道它能不能照 README 跑完。
- **我們的 server 環境能否安裝 ReAP 需要的套件**：沒有在 server 上查（Python 3.11、torch 2.7.0 + CUDA 12.8 build 與驅動相容、PyAV 15.1）。
- **呼叫層級取樣與 mp4 轉檔對 ReAP 表現的影響**：無法事先知道。
- **Foresight 之後是否會釋出程式**：只能確認截至查核時間是 "Code (TBD)"。
- **Foresight 的 "early-detection weighting" 的確切形式**：只讀了 HTML 版的全文，PDF 的附錄沒有逐頁比對。
- **V-JEPA 2-AC 的授權與訓練資料**：只看了 README（大部分 MIT；設定檔名稱暗示是 DROID）。沒有逐檔確認，因為 Foresight 在其他項目就已不可行。
- **每折的配對數或樣本數**：沒有在 server 上計數。文中訓練格數的估計是由文件中的總數粗估的，不是逐折計數。

## 7. 主流程的決定（2026-12-19 14:28，早於任何新數字）

- **Foresight：排除。** 沒有公開的程式，predictor 要從頭訓練，輸入需要 8 張畫面的視窗。組內文件要求「只有程式和相容權重就緒才採用」，所以不接受重作。
- **ReAP：不憑桌面查核的粗估就排除，改用限時試跑決定。** 理由：組內文件把 ReAP 列為第一順位；官方程式已經公開（MIT 授權）；第 3 節第 6 項的時間是以運算量粗估的，沒有量測；方法在每次查詢時用「當下的畫面與計畫動作的前 H = 10 步」評分，這與我們每次 Policy 呼叫存下的資料對得上，改寫的範圍是明確的。
- **選定規則**（機械的，寫在 `PLAN_1223_V4.md` 第 4.2 節）：12/20 12:00 前 fold 0、seed 0 的訓練與 validation 完整跑完且程式檢查通過，而且依實測時間全量可以在 12/21 06:00 前完成，ReAP 才被選定；否則記為「期限內不可行」，改做第 4.4 節的備案 Gated Fusion。試跑不計算任何 test 分數；validation 數值的高低不影響選擇。
- 試跑的 agent 會把改寫的操作定義（取樣、編碼、標籤、切分、checkpoint 選擇、分數）補在本文件第 8 節，並在任何 test 分數之前 commit。
