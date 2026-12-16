# 第二階段查核：P2-fixes（查核筆記中剩下的 minor 點）

**結論：通過，沒有 blocker 或 major。** 這次修改（commit 54b83fc）只動了 6 個檔案，六個要求都做到了；除了 `label_fingerprints.csv` 中被清空的 `gpu_uuid` 欄之外，沒有任何結果值改變。V₀ cosine 距離兩個數字不同的原因，工作者的說明正確：我從第一階段的特徵檔（唯讀）重算，兩種定義各自重現各自的檔案，到小數第 6 位相同。剩下 3 個 minor（第 6 節）。

這次查核屬於第二階段，是探索性的；第一階段的兩個預先約定主要結果（ΔFusion、ΔVision）不受影響，ΔUpdate 的正式結論仍是「暫不判定」。我的程式只用 CPU（`CUDA_VISIBLE_DEVICES=""`，`nice -n 10`，BLAS 4 個執行緒），放在 server 上的 `$COMP_WORK/audit_tmp/fixes/`，不納入版本控制。

## 1. 改了哪些檔案

`git show --stat 54b83fc`：`label_fingerprints.csv`（720 列）、`p5_labels.py`、`06_pairing/results.md`（+2 行）、`07_one_update/diagnosis.md`、`07_one_update/results.md`、`08_second_policy/results.md`。沒有其他檔案被改；`03_rq3/results.md` 沒有改（見第 5 節，不需要更正）；`p5_eval.py` 沒有改（它不寫任何硬體識別碼，我用 grep 確認）。我逐行讀了每個檔案的 diff。

## 2. 第 1 到 3 點：文字修改

| 要求 | 查核結果 |
|---|---|
| diagnosis.md：規則的判讀（「未確立」）放在結果清單第一點 | 做到。原來第 5 點整段移到第 1 點，唯一的改動是「上面那兩個場景區間」改為明寫「uᴿ [0.503, 0.548] 與 uᶠ [0.503, 0.549]」。這兩個區間與 `diag_label_schemes.csv` 的 `diag_global` 列相同（uᴿ init_lo 0.50313、init_hi 0.54753；uᶠ 0.50256、0.54916） |
| 表 3 標題寫出 Policy 與 M4 的輸入 | 做到：「Policy：SmolVLA，LIBERO-10，模擬；M4 的輸入是 A、P……沒有影像」 |
| 「輸入的任何一個函數」縮小到檢驗過的三種統計，並註明 c = 13 路徑長度的下界 0.510 | 做到。0.510 與 `diag_motion_scores.csv`（c = 13，kind i）的 init_lo 0.51027 相同。表 3 中三種統計在兩個 cutoff 的場景區間下界都高於 0.5（最低是 c = 13 的 (ii) 0.508），所以「都能分開到某個程度」沒有超出數字 |
| 07 results.md 3.4：換成一句與 diagnosis.md 一致的話 | 做到。新句子先寫規則的判讀「未確立」，再寫描述：不需要真實標籤、跨任務打亂後整體偏高約減半、以 seed 為單位的區間包含 0.5（diagnosis 表 1b：uᴿ [0.482, 0.569]，uᶠ [0.486, 0.565]），並指向 3.5 與 diagnosis.md；「B7 未通過，ΔUpdate 暫不判定」保留。3.5 中要求改寫的那句也相應改為「已依此改寫」 |
| 08 results.md：重疊 0.001 → 0.002 | 做到，表格與「檢定力」段兩處都改了。我從 `side_by_side.csv` 第 6 列（M6 − M4，250 步，aligned）算：π0.5 上界 −0.1047180 − SmolVLA 下界 −0.1062763 = 0.00156，四捨五入 0.002。repo 中其他地方（文件、report、poster）沒有再出現「重疊 0.001」 |
| 08 results.md 結論 1：只有任務內打亂有通過標準，另兩種照樣報告 | 做到。與更動紀錄 4 一致：「保留」的檢查只有任務內打亂（水準與差值條件），新增的兩種做法沒有通過標準（Bernoulli 只用於第 3 點的停止判定，而該規則因水準條件成立沒有被用到，更動紀錄 5 補充 1） |

## 3. 第 4 點：硬體識別碼

- `label_fingerprints.csv`：我從 git 取出修改前後兩版，逐列比較。兩版都是 721 行（含表頭）、表頭相同、每列 14 欄；除了 `gpu_uuid` 之外，**720 列中沒有任何一列有任何欄位不同**（字串層級比較）。`gpu_uuid` 修改前有 360 列有值（`neg_bern` 180 列、`neg_global` 180 列，全部是同一個值），修改後 0 列有值。
- server 上 `$COMP_WORK/out/08_second_policy/label_fingerprints.csv` 已被工作者覆寫為清空版，md5 與追蹤的檔案相同，所以之後 `fetch_results.sh` 不會把 UUID 帶回來。server 上 06、07、08 三個 out 目錄都沒有完整 UUID。
- `p5_labels.py`：不再讀取 uuid，log、模型 meta 與 fingerprints 都不寫；`gpu_uuid` 欄保留但填空。可以編譯。`complementarity/scripts`、`src`、`tools` 中已沒有其他寫 uuid 的地方。
- **我自己的洩漏搜尋**：範圍是 `git diff --name-only ea90641..HEAD` 與工作要求列舉的目錄（06_pairing、07_one_update、08_second_policy、05_audit/p2_*、ou_*、p5_*、b1_*、one_update.py、p5_data.py、pairing.py、三個 results 目錄、figures）的聯集，共 210 個檔案。(a) 私有的 `leak_patterns.txt`（9 條）：0 個檔案命中。(b) 我自己的通用模式（絕對路徑 `/home/`、`/mnt/` 等、e-mail、`GPU-` 加 8 個以上 hex、完整 UUID、PCI bus id、使用者名稱）：只有 `05_audit/p2_x2c_diagnosis.md` 第 118 行的 GPU uuid 的 8 碼前綴（8 碼前綴，不是完整 UUID；不是工作者的檔案，工作者已列為待處理）。(c) 42 個 PNG/PDF（PDF 先解壓 stream）：只有 3 個第一階段 PNG 的壓縮位元組偶然像 `@x.yy`，不是文字。

## 4. 第 5 點：數字

diff 中新增的數字都對得上來源：0.503、0.548、0.549（`diag_label_schemes.csv`）、0.510（`diag_motion_scores.csv`）、0.002、−0.10472、−0.10628、0.00156（`side_by_side.csv`）、0.006–0.048（`vis_v0_spread_by_task.csv` 的 `v0_within_cell_cosdist_max`：0.00611 到 0.04798）、0.008–0.051（`initial_risk_identity.csv`，`episodes = all`：0.00769 到 0.05105）。diff 中刪掉的行沒有其他數字被改動，只有 0.001 → 0.002。

## 5. 第 6 點：V₀ cosine 距離 0.006–0.048 與 0.008–0.051

讀兩支程式：第一階段 `rq3_build_dataset.py feats-check` 把 `V[:, 0]`（float32）reshape 成 4 × 768（順序是 `FEAT_PARTS` = agent_cls、agent_pm、wrist_cls、wrist_pm），每段各算 cosine 相似度，取四段平均後 1 減它；第二階段 `b1_initial_risk.py identity_check` 把整個 3,072 維向量（float64）算一次 cosine 距離。兩者都取同一場景所有重複試驗配對的最大值，再對場景取最大值。

我自己寫程式（不呼叫這兩支程式的函數，只用 `comp.rq3_data.load_dataset` 讀 `vis_dinov3_vitb16.npy`，唯讀），float64，全部 3,000 筆、每個任務 750 個配對：

| 任務 | 四段平均（我的） | `vis_v0_spread_by_task.csv` | 整個向量（我的） | `initial_risk_identity.csv`（all） |
|---|---|---|---|---|
| KITCHEN_SCENE3 | 0.006115 | 0.006115 | 0.007686 | 0.007686 |
| KITCHEN_SCENE4 | 0.028131 | 0.028131 | 0.032394 | 0.032394 |
| KITCHEN_SCENE6 | 0.047980 | 0.047980 | 0.051048 | 0.051048 |
| KITCHEN_SCENE8 | 0.020462 | 0.020462 | 0.025121 | 0.025121 |
| STUDY_SCENE1 | 0.013559 | 0.013559 | 0.016225 | 0.016225 |

其他 5 個任務兩種定義都是 0（到小數第 6 位）。只看集合 E 內的配對，兩種定義都在 1e−9 量級以下，與 06 results.md 的表一致。所以差異完全來自統計量的定義，與 episode 集合、視角或精度無關；第一階段的數字不需要更正。06 results.md 新增的註記內容正確，放在使用這個數字的表格之後。

## 6. 剩下的問題（都是 minor）

1. **08 results.md 第 245 行的證據指向已清空的欄位。** 「包裝程式在 log 與每個模型的 meta 中記下 GPU UUID，360 個模型都是 GPU 1 的 UUID（`label_fingerprints.csv` 的 `gpu_uuid`）」：這一欄現在是空的，讀者無法再從追蹤的檔案查證這句話（修改前的檔案確實是 360 列、同一個值）。建議在句末加註：此欄已於 2026-12-17 清空（不公開硬體識別碼），原值在 server 的模型 meta 與 git 歷史中。這是工作者自己的檔案，第 5 點要求的「與結果檔相符」檢查漏了這一句。
2. **`07_one_update/alignment_and_controls.md` 第 264 行**仍有「與標籤無關的偏移」的推測，與 diagnosis.md 和改寫後的 results.md 3.4 不一致。不是工作者的檔案，工作者已列出；需要該檔的負責人修改。
3. **`05_audit/p2_x2c_diagnosis.md` 第 118 行**有 8 碼的 GPU UUID 前綴。不是完整 UUID，但符合搜尋模式；不是工作者的檔案，工作者已列出。完整 UUID 仍在 git 歷史中（commit dc2bf03），移除需要改寫歷史，不在這一步的權限內。

另外記錄（不算問題）：diagnosis.md 寫「c = 13 時路徑長度分數的區間下界只有 0.510」，這是工作要求指定的寫法；同一 cutoff 的 (ii) 下界 0.508 更低，但兩者都高於 0.5，不影響敘述。
