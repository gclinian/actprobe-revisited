# W4 準備：Frozen 影像編碼器與特徵抽取程式

## 結論

- 取得的是預先登記的模型 **DINOv3 ViT-B/16（LVD-1689M）**，來源是 timm 官方在 Hugging Face 上的 repository
  `timm/vit_base_patch16_dinov3.lvd1689m`（commit `c6a5fb7d12bbd3cf3b0079253141c3332aaed7da`）。不需要改用 DINOv2 備案。
- 作者的 repository `facebook/dinov3-vitb16-pretrain-lvd1689m` 是 gated（需登入並人工核准），伺服器沒有 token，下載被拒（HTTP 401）。
  沒有嘗試任何繞過方式。
- 三項檢查（同一張圖兩次結果完全相同、不同圖的特徵不同、沒有 NaN）在合成影像與符合格式的測試檔上都通過；float16 沒有溢位。
- 在 RTX 3090（float32，關閉 TF32）上：大批次每秒 291.2 張；一次 Policy Call（兩張圖，batch 2）的延遲中位數 9.15 ms。
- 全量抽取**尚未啟動**（依任務要求）。指令見最後一節。

## 模型來源與授權

| 項目 | 內容 |
|---|---|
| 模型 | DINOv3 ViT-B/16，distilled，LVD-1689M；85.6 M 參數；原生輸入 256×256；patch 16 → 16×16 個 patch；1 個 CLS + 4 個 register token |
| 嘗試 1 | `facebook/dinov3-vitb16-pretrain-lvd1689m`（transformers）：gated = manual，未登入下載 `config.json` 回傳 401 GatedRepoError |
| 嘗試 2 | `timm/vit_base_patch16_dinov3.lvd1689m`（timm 自己的 repository）：gated = False，可直接下載 |
| 授權 | DINOv3 License（該 repository 的 `LICENSE.md`，2025-08-19 版）。條款寫明「使用即表示同意」；允許使用、複製與研究。本研究只在內部抽特徵，不散佈權重 |
| 載入方式 | timm 1.0.32（安裝在 `$COMP_WORK/pydeps`，未動 parts 1-3 的環境），`timm.create_model("vit_base_patch16_dinov3")` 從固定 commit 的 `model.safetensors` 嚴格載入 |
| 權重檢查 | 模型中 `blocks.11.mlp.fc2.weight` 與檔案內容逐位元相同（`weights_match_file: true`） |

需要讓 orchestrator 或審稿者知道的判斷：任務說明允許使用 timm 官方 repository。作者 repository 的 gate 是登入與核准程序；timm
repository 沒有這道程序，但授權條款相同。若團隊認為這也算繞過 gate，改用備案只需換 tag（`--tag dinov2_vitb14_reg`），程式已支援，
但尚未下載、未測試。

### 與原始實作的差異（timm 模型卡說明）

| 差異 | 處理 |
|---|---|
| 原始權重的 QKV bias 全為 0，timm 直接不設 bias | 數學上等價，不處理 |
| 原始模型把 RoPE periods 存成 bfloat16，timm 以 float32 產生 | 依模型卡做法截成 bfloat16 再轉回 float32，使輸出與原始版本一致 |

這兩點不改變模型本身，不算偏離預先登記。無法與作者的 transformers 版本逐數比對（該 repository 拿不到）。

## 特徵定義

| 名稱 | 定義 |
|---|---|
| `cls` | 最後一層 norm 之後的 CLS token（768 維） |
| `pm`（patch mean） | 最後一層 norm 之後 256 個 patch token 的平均（不含 CLS 與 4 個 register token），768 維 |
| 前處理 | uint8 → [0,1] → ImageNet mean/std 正規化；影像已是 256×256，不需縮放（其他尺寸才以 bicubic + antialias 縮放） |
| 數值 | float32 計算，TF32 關閉，cuDNN deterministic；存檔時轉 float16 |

## 檢查結果

檔案：`complementarity/results/01_encoder/sanity_synthetic.json`（8 張合成圖：6 張雜訊、1 張漸層、1 張全黑）與
`complementarity/results/01_encoder/sanity_contract_files.json`（16 張，取自依渲染格式產生的測試檔；當時還沒有真實的試跑畫面）。

| 檢查 | 合成影像 | 格式測試檔 |
|---|---|---|
| 同一輸入跑兩次，最大絕對差（CLS / patch mean） | 0.0 / 0.0 | 0.0 / 0.0 |
| 不同影像之間 CLS 最小 L2 距離 | 1.436 | 1.311 |
| 不同影像之間 patch mean 最小 L2 距離 | 0.804 | 0.796 |
| NaN 或 Inf | 無 | 無 |
| 特徵最大絕對值（float16 上限 65504） | 5.39 | 5.41 |
| 逐張（batch 1）與整批計算的 CLS 最大絕對差 | 6.6e-6 | 3.5e-6 |
| 通過 | 是 | 是 |

最後一列說明：同一張圖放在不同大小的 batch 裡，GPU 會選不同 kernel，最後幾位會不同（約 1e-6）。因此「完全相同」只在 batch 大小相同時成立；
抽取程式固定使用 batch 128。這個差距遠小於 float16 存檔造成的捨入（下一段）。

抽取流程的端到端測試（在 `$COMP_WORK/tmp_encoder_test`，測完已刪除）：

- 4 個測試 episode 全部寫出，第二次執行全部跳過；一個損壞的檔案被當成「尚未可讀」而不寫出，也阻止了 `COMPLETE`，直到它被移除。
- `--watch` 在執行中途撿到新加入的檔案，並在 `frames/COMPLETE` 出現且全部完成後寫出 `feats/<tag>/COMPLETE`。
- 輸出檔中 float16 特徵與重新以 float32 計算的結果，最大絕對差：wrist CLS 0.00096、wrist patch mean 0.0016（特徵值域約 ±5.4）。
- 輸出目錄有 `STOP` 檔時，程式不處理任何檔案就結束。

## 速度量測

檔案：`complementarity/results/01_encoder/latency_dinov3_vitb16_rtx3090.json`。伺服器 B、GPU 1（RTX 3090；伺服器以 `complementarity/local/hosts.env` 中 GPU_HOSTS 的順序稱為 A–D），float32，TF32 關閉。

| 量測 | 數值 |
|---|---|
| 吞吐量（batch 256，含 host → GPU 傳輸與前處理） | 291.2 張/秒 |
| 一次 Policy Call 的延遲（agent + wrist 兩張圖，batch 2），200 次中位數，先暖機 30 次 | 9.154 ms |
| 同上，第 10 / 90 百分位 | 9.112 / 9.289 ms |

延遲的計時範圍：host 上的 uint8 (2,256,256,3) 陣列 → 前處理 → forward → CLS 與 patch mean 回到 host。

全量估計（計算部分）：W2b 為 3,000 個 episode × 最多 25 次呼叫 × 2 個相機 ≤ 150,000 張，以上述吞吐量約 8.6 分鐘；實際時間可能由網路磁碟讀取決定。
輸出約 150,000 × 2 種特徵 × 768 × 2 bytes ≈ 0.46 GB（這是由檔案格式算出的上限，不是量測值）。

## 輸入與輸出格式

輸入（渲染程式寫出）：`$COMP_WORK/frames/<stem>.npz`，含 `agent`、`wrist`（n,256,256,3 uint8）、`call_idx`、`call_t`、`key`；
`frames/manifest.jsonl`；全部完成時 `frames/COMPLETE`。

輸出：`$COMP_WORK/feats/<tag>/<stem>.npz`

| 欄位 | 形狀 / 型別 |
|---|---|
| `agent_cls`、`agent_pm`、`wrist_cls`、`wrist_pm` | (n, 768) float16 |
| `call_idx`、`call_t`、`key` | 由輸入檔原樣複製 |
| `encoder` | tag 字串 |

另有 `feats/<tag>/overflow.jsonl`（每個出現 float16 溢位的 episode 一行；正常應不存在）與 `feats/<tag>/COMPLETE`。
寫檔是先寫暫存檔再 rename；已存在的輸出會被跳過；讀不進來的輸入檔（例如還在寫）留到下一輪。

程式庫用法：

```python
from comp.vision import load_encoder
enc = load_encoder("dinov3_vitb16")
cls, pm = enc.encode(images_uint8)   # (N,H,W,3) uint8 -> (N,768), (N,768) float32
```

## 執行指令（watch 模式）

先在本機選 GPU（需要約 6000 MiB；實測佔用約 4.9 GB）：

```bash
bash complementarity/tools/gpu_status.sh 6000
```

在 PICK 指定的伺服器上（`<i>` 為 PICK 的 GPU 編號）：

```bash
source <mirror checkout>/complementarity/env.sh
export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>
tmux new -d -s comp-feats "nice -n 10 $COMP_PY -B $COMP_ROOT/scripts/extract_features.py --tag dinov3_vitb16 --watch \
  > $COMP_WORK/logs/extract_features_dinov3_vitb16.log 2>&1"
```

進度：`$COMP_PY -B $COMP_ROOT/scripts/extract_features.py --tag dinov3_vitb16 --status`。
停止：`touch $COMP_WORK/feats/dinov3_vitb16/STOP`（處理完目前的檔案後結束；重新啟動前刪除 STOP，已完成的檔案會跳過）。
啟動後以 `nvidia-smi` 確認程序只在指定的 GPU 上。

## 偏離預先登記

無。使用的是預先登記的 DINOv3 ViT-B/16；唯一需要說明的是權重來源為 timm 官方 repository 而非作者的 gated repository（見上）。

## 磁碟用量

| 位置 | 大小 |
|---|---|
| `$COMP_WORK/cache/hf`（DINOv3 權重） | 328 MB |
| `$COMP_WORK/pydeps`（timm） | 17 MB |
| `$COMP_WORK/out/01_encoder` | 12 KB |
