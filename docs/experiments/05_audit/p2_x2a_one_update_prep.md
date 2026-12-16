# 獨立查核：X2a 第二批準備（時間順序、One-Update 監控器 U、自我測試、試跑）

## 結論

**通過，沒有 blocker 或 major 問題。** X2a 屬於探索性分析（追加約定第 B 節）。這一步只做準備，沒有任何 ΔUpdate 的數字。主要發現：

- **沒有偷看測試結果。** 我搜尋了 worker 的程式、`$COMP_WORK/logs/ou_*.log`、`$COMP_WORK/out/07_one_update/` 與 `$COMP_WORK/ou/`。U 在測試場景上的 AUROC、配對值、Log Loss、Brier Score 或差值都沒有被算出來。出現 "auroc" 字樣的只有 `selftest_eval.json` 與 `ou_evalsynth.log`，兩者都是合成分數的測試（隨機、完全正確或常數分數）。模型檔確實存了全部 3,000 筆 episode 的逐次分數（含測試 episode），這與第一階段的格式相同，只是儲存，沒有拿來評估。
- **我自己用 numpy 從 LSTM 權重寫了一份前向計算**（float64，閘門順序 i、f、g、o）。在 400 筆隨機 episode、4 個試跑模型、c = 13 與 25 上，它與 worker 的 `score_ou` 一致：舊畫面（stale）分數最大差 1.4e−7，新畫面（fresh）分數最大差 1.3e−7，NaN 的位置完全相同。它也與存在模型檔中、由 GPU 算出的分數一致（最大差 2.7e−7）。
- 兩種損失用我自己的逐 episode 迴圈重算，結果與 worker 相同。梯度測試、標準化統計量、切分與標籤處理、時間順序也都重新查過，都正確（第 2–5 節）。
- worker 的自我測試真的會失敗。我做了 10 種程式突變，每一種都讓自我測試失敗或中止（第 6 節）。
- 試跑的時間算術正確，B8 的判定（全部執行、不縮減）符合規則（第 7 節）。

我找到 6 個 minor 問題，見第 8 節。

查核程式不進版控，放在 `$COMP_WORK/audit_tmp/x2a_one_update_prep/`（60 KB）：

| 檔案 | 內容 |
|---|---|
| `aud_cpu.py` → `aud_cpu.json` | 時間順序抽查（自己的樣本、自己的 axis-angle 換算）、numpy 版前向計算、損失與梯度、標準化統計量、切分 |
| `aud_mut.py` → `mut_*.json` | 突變測試：替換 `comp.one_update` 的函式後執行 worker 的 `ou_selftest.py model` |

CPU 步驟在 server A 執行（`CUDA_VISIBLE_DEVICES=""`，`nice -n 10`，BLAS 4 執行緒）。突變測試在 server B 的 GPU 1 執行；兩次啟動前都先跑過 `gpu_status.sh`，PICK 都是 server B GPU 1，表格已附加到 `gpu_dispatch.log`。執行期間用 nvidia-smi 確認，程序只出現在 GPU 1 上（約 2,150 MiB）。server B 的 GPU 0（EXCLUDED）沒有使用。

## 1. 不偷看規則

| 檢查 | 結果 |
|---|---|
| `ou_run.py train`／`pilot` 輸出的量 | 只有驗證損失、驗證場景上兩支各自的 BCE、時間、epoch、記憶體。沒有讀測試標籤 |
| `ou_selftest.py model` | 梯度測試 (d) 用標籤當 BCE 目標，但只用第 0 折的**訓練** episode。其餘測試不使用標籤 |
| `ou_eval.py m4check` | 只比較 M4 逐次分數的 running max 與檔內的 `score`，不使用標籤 |
| `ou_eval.py report`、`negctl` | 有使用標籤的函式，但沒有執行過：logs 中沒有紀錄，out 目錄中也沒有對應的檔案 |
| 2026-12-16 21:45 之後在 `$COMP_WORK` 新增的檔案 | 屬於 X2a 的只有 5 個 `ou_*.log`、`out/07_one_update/` 的 6 個檔案、4 個試跑模型（各有 `.npz` 與 `.pt`）、`selftest_pre_pilot.json`，以及 numba 快取 |

`pilot_models.csv` 列出驗證場景上兩支各自的 BCE。四組超參數都是新畫面支較低，例如 0.504 對 0.523。這是驗證場景上的量，任務也允許報告；文件寫明「這裡不解讀」，B8 的判定也沒有用到它。所以這不算違規。

## 2. 時間順序（B1）

我讀了 `audit/src/vlafd/rollout.py` 的 `run_episode`。佇列空了才呼叫 Policy，Policy 讀的是目前的 `obs`，也就是前一個 `env.step` 回傳的觀測。輸出 chunk 的前 `replan` 步放進佇列，之後每步先 `env.step(a)`，再記錄 `action[t]`、`eef[t]`、`grip[t]`。我也讀了 `audit/src/aprollout/rollout_nominal.py`：`REPLAN = 10`、`SETTLE = 10`，`ScorerRecorder` 在呼叫當下記錄 `state` 與 env 空間的 chunk。所以在第 t 次呼叫（環境步數 10t），Pₜ 應該等於 `eef[10t−1]` 等觀測，Aₜ 的前 k 步應該等於 `action[10t : 10t+k]`。

我用自己的樣本重查（`default_rng(424242)`，兩個 campaign 各 15 筆，共 30 筆、1,012 次呼叫，與 worker 的 40 筆是不同的抽樣），axis-angle 用自己寫的換算：

| 檢查 | 我的實測 | worker（`timeorder.json`） |
|---|---|---|
| `call_t = 10i` | 30 / 30 | 40 / 40 |
| Aₜ 前 k = min(10, T − 10t) 步 vs `action` | 最大差 4.9e−4 | 4.9e−4 |
| 第 10 步以後的計畫 vs 實際執行的動作 | 0 次相同；各呼叫最大差的最小值 0.018 | 0 次；0.024 |
| Pₜ（t ≥ 1）位置、夾爪 vs `eef[10t−1]`、`grip[10t−1]` | 0.0、0.0 | 0.0、0.0 |
| Pₜ 姿態 vs `eef_quat[10t−1]` 的 axis-angle | 2.2e−7 | 2.4e−7 |
| 快取 A、P、L vs 原始檔 | 逐位元相同 | 相同 |
| 快取影像特徵 `vis_dinov3_vitb16.npy` 第 t 列 = 特徵檔第 t 次呼叫（四段依序串接） | 30 / 30 逐位元相同；特徵檔的 `call_t` = episode 的 `call_t`；超過 L 的部分全為 0 | （worker 只比 `call_t`） |

第 0 次呼叫的 P₀ 與畫面無法用逐步陣列直接檢查，worker 的文件也寫明了這一點，改由還原程式的 manifest 涵蓋（全部 3,000 筆，位置最大差 6.0e−8 m，沒有需要錨定的 episode）。結論：**所有輸入在評分當下已知，B7 第一列通過。**

## 3. 模型 U 的前向計算（B2）與計分（B4）

我讀了 `forward_ou`：

- 舊畫面支逐步前進，Vₜ 欄位填 V₀。
- 新畫面的第 t 步從 `h_all[t−1]`、`c_all[t−1]` 出發（t = 0 時是零狀態），只走一步，Vₜ 欄位填 V_t。

這與 B2 相同。我用自己的 numpy 實作比較：

| 比較（400 筆 episode，4 個試跑模型） | 最大差 |
|---|---|
| 我的 stale vs `score_ou`，c = 13 / 25 | 1.4e−7 / 1.4e−7 |
| 我的 fresh vs `score_ou`，c = 13 / 25 | 1.3e−7 / 1.3e−7 |
| 我的 stale、fresh vs 模型檔中 GPU 算的分數（c = 25） | 2.6e−7、2.7e−7 |
| 我的實作，新畫面那一步填 V₀ 時 fresh vs stale | 0 |

模型檔的 `part` 等於第 0 折的切分，`keys_sha` 相符。`y_fit_sha` 等於未打亂、測試為 NaN 的標籤。`current_scores` 的 uR = stale[c−1]、uF = fresh[c−1]、rR、rF 與 B4 的定義相同。`ou_eval.collect` 只取測試折模型的分數，numpy 進階索引的維度順序我也確認過，是 (S, N, c)。

## 4. 損失（B3）與梯度

我用自己的逐 episode 迴圈重算兩種損失。模型用試跑模型，eval 模式，第 0 折訓練 episode：c = 25 時 64 筆（L ≥ c 的 40 筆、L < c 的 24 筆）；c = 13 時 40 筆（訓練 episode 都至少有 13 次呼叫）。

- `every`：所有有效呼叫的 0.5 × [BCE(stale) + BCE(fresh)] 的平均。
- `last`：每筆 episode 取「全部 stale」與「最後一次換成 fresh」兩條序列的逐呼叫損失總和，兩者平均，再除以有效呼叫總數；L < c 的 episode 兩條序列相同。

| c | `every`：我 / worker | `last`：我 / worker |
|---|---|---|
| 13 | 0.2052053 / 0.2052053 | 0.2047074 / 0.2047074 |
| 25 | 0.3475339 / 0.3475339 | 0.3517816 / 0.3517816 |

梯度測試在 CPU 上做，所以不需要關掉 cuDNN：

- `last`：損失對新畫面輸入的梯度，在第 0 到 c−2 次全為 0；第 c−1 次只有 L ≥ c 的 episode 不為 0（L < c 的為 0）。
- `every`：沒有任何一次呼叫的梯度為 0。

這與 worker 的 (d) 一致。

## 5. 標準化、切分、標籤

- 我用 numpy 以第 0 折訓練 episode、有效呼叫重算統計量，並與試跑模型存的 buffer 比較：A、P、V₀ 的平均最大差 ≤ 2.3e−7，Vₜ 欄位最大差 1.8e−7。Vₜ 的合併列數是 91,662，正好是 2 × 45,831（V₀ 與 Vₜ 各一份）。對照組：若把測試 episode 也算進去，Vₜ 平均的差會到 8.4e−3。這表示比較有分辨力，模型只用了訓練 episode。
- `ou_stats` 的 `last` 版本也與我的計算相符：c = 25 時 47,092 列，c = 13 時 26,880 列，最大差 ≤ 2.4e−7。
- `make_split` 五折的訓練、驗證、測試場景與 `rq3/splits.json` 完全相同（320 / 80 / 100 個場景，1,920 / 480 / 600 筆），測試場景與其他兩者不重疊；`fit_labels` 在測試 episode 上全為 NaN（每折 600 筆）。
- M4 的 `percall_allfolds` 取測試折後，running max 與 `score` 的最大差是 0（c = 13、25）。有第 c−1 次呼叫的 episode：c = 13 為 3,000 筆，c = 25 為 1,976 筆。`test_fold` 等於資料集的 fold。
- 另一個佐證：worker 的 (e) 把第 0 折所有測試輸入設成 NaN 後訓練 2 個 epoch，驗證損失是 0.51374；在正常資料上用同一設定訓練的試跑模型 `lr0.001_wd0.0001`（最佳 epoch 1）也是 0.51374。可見測試資料不影響訓練。

## 6. 自我測試重跑與突變測試

原樣重跑 `ou_selftest.py model`（我的突變程式在「不突變」時執行，用 1 個試跑模型，determinism 跑 2 個 epoch），全部通過。等價與逐步 = 一次的差都是 0，擾動與梯度的數值和 `selftest.json` 相同。

突變測試：替換 `comp.one_update` 的一個函式，再執行同一個自我測試。

| 突變 | 結果（未通過的測試） |
|---|---|
| 新畫面從**當前** stale 狀態出發（多走一步） | equiv 失敗 |
| 新畫面從零狀態出發 | equiv 失敗 |
| 新畫面的 cell state 為零（hidden 正確） | equiv 失敗 |
| stale 的 hidden state 不往下傳 | equiv、stepped 失敗 |
| stale 支讀到當下畫面 | perturb、grad_last 失敗 |
| 新畫面用下一次呼叫的畫面（未來資訊） | perturb 失敗 |
| `last` 的新畫面權重放到每一次呼叫 | grad_last 失敗 |
| `last` 的新畫面權重錯位到第 c−2 次 | grad_last 失敗 |
| 標準化統計量含測試 episode | 中止（NaN 測試輸入使驗證損失為 NaN） |
| 不固定亂數種子 | determinism 失敗 |

每一種突變都被抓到，所以這些自我測試不是「不可能失敗」的檢查。

## 7. 試跑時間與 B8

我用 `pilot_models.csv` 重算：

- 每個模型的時間（訓練 + 計分）是 3.816、3.027、3.030、3.026 秒，中位數 3.029 秒。300 × 3.029 / 3600 = 0.252 GPU 小時。
- 最慢的每 epoch 時間是 3.770 / 12 = 0.314 秒。最壞情況：0.314 × 100 + 0.046 = 31.46 秒／模型，300 個共 2.62 GPU 小時。
- 模型數：主要設計與 U-last 共 2 × 2 × 5 × 3 × 4 = 240 個，加上打亂標籤的 5 × 3 × 4 = 60 個，共 300 個。
- 每個模型跑 12 個 epoch，最佳 epoch 是 1（0 起算），也就是 patience 10 下會停在 1 + 10 + 1 = 12。

這些都與 `pilot_estimate.json` 和文件第 7 節相同。B8：「推估全部工作（主要設計、U-last、打亂標籤）在 8 個 GPU 小時內可完成就全部執行」，「擴大與否只看時間與程式是否正確」。兩種推估都 ≤ 8，自我測試也通過，所以判定「全部執行、不縮減」符合規則。判定程式 `cmd_pilot` 只讀時間，不讀驗證損失。

其他規則：

- worker 的 GPU 工作都有對應的 `gpu_status.sh` 表格（21:59–22:05），PICK 都是 server B GPU 1，沒有用到 EXCLUDED 的 GPU。
- 追蹤的檔案中沒有主機名、絕對路徑或使用者名稱。
- X2a 的 commit 只動了自己的檔案。
- `rq3/`、`feats/`、`frames/` 在 21:45 之後沒有任何新檔。

## 8. Minor 問題

1. **文件的節號引用錯誤。** `alignment_and_controls.md` 第 4 節寫「試跑中所有模型的最佳 epoch 都是第 2 個（第 5 節）」，但試跑在第 7 節。同一句還用試跑結果來佐證 B3 的設計理由（「與這個理由所預期的學習速度一致」）。這不影響任何判定，但建議改成純描述。
2. **評估程式的合成測試沒有涵蓋所有函式。** `per_task_rows`、`donor_rows`、`cmd_negctl`、`m4_published_check` 與 `cmd_report` 的端到端流程，都還沒有在合成分數上執行過。X2b 第一次執行時才會知道它們能不能用；若出錯會直接中止，不會靜默給錯數字。
3. **`verdict_b9` 在 B7 未定時前後不一致。** `--b7 pending` 時，「增益有限」會加上條件語，但「下界 > 0 → 支持」不會。B7 表頭寫「未通過就不解讀 ΔUpdate」，所以建議兩者都加上條件，或規定 X2b 只用 `pass` 或 `fail` 執行 `report`。
4. **只在試跑時用 nvidia-smi 確認 GPU 位置。** worker 回報只有試跑期間用 nvidia-smi 確認過 GPU 位置，自我測試的三次 GPU 啟動沒有提到。這些工作都設了 `CUDA_VISIBLE_DEVICES=1`，結果檔也記錄了 RTX 3090，所以風險低。
5. **第 0 次呼叫的 P₀ 與畫面只由 manifest 間接涵蓋。** 文件已經寫明，我也無法用逐步陣列直接檢查。我額外確認了快取影像特徵與特徵檔逐位元相同、呼叫順序一致。
6. **`ACTPROBE_AUDIT_ROOT` 有一個檔案在第二階段期間被修改。** 那是 `logs/sensor/gpu_log.csv`，修改時間在 21:45 之後。worker 的程式裡沒有寫入那裡的程式碼，看起來是長期執行的 GPU 記錄程序，與 X2a 無關。這裡只記錄下來，不算 X2a 的問題。

以上都不影響 X2a 的結論或 X2b 能否開始。
