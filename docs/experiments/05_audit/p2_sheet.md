# 第二階段查核：P2-sheet（官方總表、三張圖、團隊摘要）

**結論：通過，沒有 blocker 或 major。** `official_table.csv` 的 260 列，我用自己的程式逐列重選來源列，點估計、區間、配對數、場景數、任務數與 points 的進位全部相符；標籤（Policy、監控器、cutoff、計分、配對、Probe）都描述它的來源列。沒有任何第二階段的列標成「預先約定」，ΔUpdate 在表、文件與圖上都是「暫不判定」。腳本只讀追蹤的檔案，從全新 clone 重跑得到逐位元相同的輸出，六種刻意的擾動都讓它停下並報錯。剩下 6 個 minor（第 7 節）。

這次查核屬於第二階段，是探索性的；第一階段的兩個預先約定主要結果（ΔFusion、ΔVision）不受影響。我的程式只用 CPU（`CUDA_VISIBLE_DEVICES=""`，`nice -n 10`，BLAS 4 個執行緒），放在 server 上的 `$COMP_WORK/audit_tmp/sheet/`，不納入版本控制。查核的版本是 commit e0fe559（腳本 e626efe），server 上的 mirror 也在 e0fe559。

## 1. 逐列重選（第 1 點）

我自己寫的程式（`sheet_audit.py`）不用工作者的 `pick`：它自己解析每列的 `source_selector`（`欄=值; 欄=值`），依欄位型態比對，要求恰好一列，並核對 `source_row`。

| 項目 | 結果 |
|---|---|
| 由 CSV selector 選出的列 | 232 / 260 列；每個 selector 恰好選到一列，`source_row` 全部正確 |
| 點估計與 95% 區間 | 與來源的 `point`/`init_lo`/`init_hi`（Visual Swap 是 `delta_*`，種子區間是 `seed_mean`/`seed_lo`/`seed_hi`，中段基準是 `val_loss_mean` 等）逐位相同（容許 1e−12），0 處不符 |
| `n_pairs`、`n_scenes`（或 `n_cells`）、`n_tasks` | 0 處不符 |
| points 欄 | 每個 `_pts` 都只有一位小數，與 100 × 原始值的差 ≤ 0.05：是從原始值一次進位，不是從 0–1 的三位小數再進位 |
| 其餘 28 列（JSON、計數、比例、範圍） | B7 (i)、(ii)、(iv) 的判定與 `b7_checks.json` 相同；P1、P2、P3、外洩、H 與 `diag_predictions_outcome.json` 相同（P1、P2 未成立，P3 成立，H = not established）；ΔFusion 的判讀與 `02_rq2/decision.json` 的 `conclusion` 相同；每次排除一個任務的計數我從 `p5_leave_one_task_out.csv` 重算（c′ = 26：M6 − M4 下界 > 0 有 4 次；c′ = 50：M6 − M4 上界 < 0 有 9 次、M7 − M4 有 8 次，其餘 0），範圍列的 min/max 也相同；最大任務的比例 54 / 158 = 0.342 與 54 / 127 = 0.425 相同 |

**標籤是否描述來源列**（與 selector 無關，用來源列自己的欄位比對）：

- 06 的列：`cutoff` 與 `cutoff_calls`、10 × c 與 `env_steps`、`pairing`、`probe`（lstm → LSTM、running max；lr → Logistic Regression、單一機率）、`quantity`（`AUROC(M6)` → 監控器以「M6 =」開頭；`M7 - M6` → 以「M7 - M6」開頭；`D restricted` ↔ 標籤中的「restricted cross」）全部一致；LSTM 列在來源都是 `status = main`。within / cross 沒有對調，13 / 25 沒有對調。
- 07 的列：`variant`（every / last / lr）與標籤中的「U-last」、Probe 一致；`pairing`（within / cross / same_task）一致；`rF - rR` 的列計分是 running max，其他是當下分數（第 c − 1 次呼叫）；只有 `D-main` 在來源是 `status = main`。打亂標籤的列：`negctl` = seed 0–2、`negctl_extra` = seed 3–12（`diag_label_schemes.csv` 的 `seeds` 欄），與標籤相同。Log Loss / Brier 是「舊 − 新」（0.547 − 0.529 = +0.018，正值 = 新畫面較好），donor 是「donor − 自己」，符號與標籤一致。
- 08 的列：`c`、`env_steps` = 5 × c′、Probe、`group`/`contrast` 一致；差值的判讀與 `p5_contrasts.csv` 的 `wording_A8` 相同。`side_by_side` 的 12 列：我自己重算「方向相同」「區間重疊」「重現 = 兩者皆是」（更動紀錄 2 的定義），與檔案的旗標相同；SmolVLA 的值與 `06_pairing/paired_contrasts.csv` 的 within-scene LSTM 列相同；c′ = 2c（aligned）或 2c − 1 的對應正確。對齊時點六個差值中五個重現，與更動紀錄 5 相同。
- 差值的符號：D = cross − within（c = 13：−0.070 − 0.001 = −0.071）；初始風險 (3) − (2) = 0.566 − 0.532 = +0.034（正 = 變差），都與標籤一致。

## 2. 地位（第 2 點）

- A–F 區塊沒有任何一列是「pre-registered」；G 區塊 10 列都是。E 區塊 18 列、標籤做法診斷（seed 3–12 的三種做法）、P1–P3、H、種子區間列都是「not pre-specified, descriptive」。B7 的打亂標籤 run（seed 0–2）的場景區間列是「exploratory, fixed in the addendum」，與 B7 是事先約定的檢查一致。
- G 區塊：ΔFusion、ΔVision 是 primary；打亂標籤的 M7 − M6、Visual Swap、STAC-Single、成本是 secondary。Visual Swap 在預先約定中標為「輔助」（PREREGISTRATION 第 112 行），表中的判讀欄寫「auxiliary」，可以接受。

## 3. 判讀（第 3 點）

- `D-main` 的 reading 是 `decision.json` 的 `b9_reading`（「not judged (a B7 check failed) [B7: failed]」）。D 區塊其他次要與輔助列都寫「not interpreted」，沒有任何一列寫 improves、limited gain 或 excludes a gain。
- A 區塊 cross-scene / same-task 的判讀，我逐格與 `06_pairing/results.md` 第 1.2 節「依 A8 的措辭逐格套用」的表比對，12 格相同；within-scene 的判讀來自 `side_by_side.csv` 的 `smolvla_wording`。D：c = 13 整個低於 0、c = 25 包含 0 且上界 < δ，與第 2 節相同；兩個 D 都不是「明確為正」。
- 初始風險：(2) − (1) 無法區分，(3) − (2)、(3) − (1) 變差，與 06 第 3 節相同。
- π0.5 的標籤對照：水準條件「成立」、差值「可以解讀」，與 `checks.json` 及 08 第 1 節相同；Bernoulli 與跨任務打亂沒有判讀（更動紀錄 4 第 2、3 點不適用），正確。
- summary.md 中的更動紀錄 3 引文：去掉粗體標記後與追加約定第 201 行逐字相同。文件先寫正式結論「暫不判定」，再寫事後的第二種讀法，並寫明不能單獨引用「已排除 0.03 以上的增益」。

## 4. 完整性（第 4 點）

A 62 列（3 種配對 × 2 個 cutoff × 6 個量，D 與限定 D，LR 的 9 個差值與 2 個 D × 2）、B 12、C 12、D 72、E 18（`diag_motion_scores.csv` 在 c = 13、25 的全部列）、F 74、G 10，任務列出的 A–G 每一項都有。D 的 B7 (i)、(iv) 只有判定、沒有數值（它們本來就沒有數值）。F 的 Logistic Regression 只列 c′ = 26、50（敏感度時點的 LR 只在 08 文件中），可以接受。

## 5. 圖（第 5 點）

- 三個 values 檔共 37 個點，每個的 point / lo / hi 與表中同一 `table_id` 的原始值相同，points 欄是 100 × 原始值（未進位），來源檔與 selector 與表相同。
- 我看了三張 PNG：橫軸是 points，灰帶 ±3 點，Okabe-Ito 配色且配對 / Policy 另用不同符號區分；標題寫出 Policy、監控器輸入、cutoff（呼叫數與環境步）、計分、配對數與場景數。`fig_p2_update` 的主列標「not judged: a control failed」，下方三列標「seed 3–12；diagnosis, not pre-specified」。沒有文字被截斷或重疊。
- 檔案大小：PNG 122–166 KB，PDF 24–38 KB，都在 500 KB 以下。`complementarity/figures/09_phase2_summary/` 與 `results/09_phase2_summary/figures/` 的 6 個檔案逐位元相同。

## 6. summary.md、腳本與私人資訊（第 6、7 點）

- summary.md 的摘要表與附錄完整表，分別與 `headline.md`、`tables.md` 逐字相同。我抽出正文（不含這兩個表）的所有數字，除了 1,359、1,500、1,920 之外都出現在 `tables.md` 或 `official_table.csv`；1,500 與 1,920 有寫出處（08、03 文件），1,359 見第 7 節第 1 點。
- 情況 (i)–(v) 的判定：(i) 沒有發生，D 為 −0.071 [−0.133, −0.010] 與 −0.044 [−0.111, +0.021]，限定 D 也不是明確為正，正確；(ii) 寫成「數字的型態相符，但沒有正式套用」，與 `decision.json` 的 `second_table.row = null` 及 07 第 4 節一致；(iii)、(iv) 沒有發生（ΔUpdate 下界 −0.013，uF − M4 = −0.018 [−0.051, +0.014]），正確；(v) 只列真實標籤下的同場景差值，明確把 ΔUpdate 排除在外，符合更動紀錄 3。
- (d) 中段問題：+3.3 與 −3.1 點、驗證損失 0.472 / 0.524 / 0.489、最佳 epoch 7（3–30）/ 1（0–3）/ 1（0–4）、≤ 2 的 0 / 14 / 11 個模型，全部與表相同；只作描述，沒有因果主張（「M7 高於 M6 主要反映 M6 低於 M4」是 M7 − M6 = (M7 − M4) − (M6 − M4) 的算術拆解，06 文件第 1.2 節也這樣寫）。
- 腳本只讀 `complementarity/results/` 下的 30 個追蹤檔案（`run_info.json` 列出，`git ls-files` 確認都已追蹤）。我在 server 上把 mirror `git clone` 到 `audit_tmp`，從 clone 重跑：`official_table.csv`、`headline.md`、`tables.md`、三個 values 檔逐位元相同，`run_info.json` 內容相同。
- **刻意擾動**（在結果目錄的暫存複本上，每次一項）：(1) ΔUpdate 差值列 +1e−4；(2) c = 25 cross-scene 的配對數 +1；(3) `p5_contrasts.csv` 複製一列；(4) c = 13 的 D −0.002；(5) `03_rq3_vision` 的 c = 25 Swap +1e−6；(6) c = 13 within M6 − M4 的上界改成 0.029。六次都以 AssertionError 停下（依序是：差值與水準不符、within + cross ≠ same-task、selector 選到 2 列、D ≠ cross − within、Swap 與 `decision.json` 不符、`side_by_side` 與 06 不符）。
- 私人資訊：工作者的 21 個追蹤檔案，以 `hosts.env` 的主機名稱與路徑、使用者名稱、`/home/`、e-mail、`GPU-` 加 hex 搜尋，文字檔 0 命中；圖檔只有壓縮位元組偶然含「@」。PDF metadata 只有 Matplotlib 的 Creator / Producer。沒有超過 3 MB 的檔案（最大 144 KB）。

## 7. minor

1. **一個出處寫錯**：summary.md (a)「1,359 成功、141 失敗，`08_second_policy/frames_check.json`」。數字正確，但 `frames_check.json` 沒有這兩個數字（它只有 1,500 筆、70,765 次呼叫等）；它們在 `08_second_policy/inventory.json`（`n_success`、`n_fail`）與 `dataset_build.json`。建議改出處。
2. **D 與限定 D 的配對數沒有說明**：`A-13-D` 的 27,252 / 480 與 `A-25-D` 的 16,528 / 376 是 within + cross 的合計；`A-13-Dr` 的 7,828 / 188 與 `A-25-Dr` 的 4,316 / 151 是 within + 限定 cross（06 文件寫的限定 cross 是 6,638 / 180 與 3,501 / 147）。數字與來源列相同，但讀者可能把 7,828 當成限定 cross 的配對數。建議在這四列的 `note` 寫明「n_pairs = within 加上（限定）cross 的配對數」。
3. **`n_tasks` 寫死**：D 區塊 24 列標籤做法診斷的 `n_tasks` 由程式直接填 10（`diag_label_schemes.csv` 沒有這一欄）。值正確（同一組 815 對，`D-main` 的來源列是 10），但違反「數字不手打」；可改成從 `one_update_paired_ci.csv` 的主要列讀出並 assert。
4. **「只在跨場景有改善」**：summary.md「先講結果」第 2 點寫 M7 − M6「只在 c = 25 的跨場景配對有改善」；same-task 也是改善（+0.052 [+0.018, +0.091]，`A-25-st-M7mM6`）。same-task 有 95% 是 cross-scene 配對，06 文件的摘要也是這樣寫，但「只」字不精確，建議寫「跨場景（及包含它的 same-task）」。
5. **Visual Swap 的「可以說」**：(c) 表中寫「模型的輸出對影像與動作的錯配敏感」，這是 B9 第二張表 (ii) 那一列的措辭，而同一文件說這張表沒有套用。用來描述第一階段的 Swap 結果不算錯，但較安全的寫法是第一階段文件的說法：「c = 25 的 Swap 顯示 M7 用到當下影像；Swap 製造不自然的組合，只作輔助解釋」。
6. **措辭含糊**：(f) 第 7 點「後兩種對照沒有通過標準」沿用 08 文件的寫法，意思是「沒有訂通過標準」，但也可以讀成「沒有通過」。另外 (d)「有影像的 M6、M7 都在一、兩個 epoch 後就停止改善」是中位數的說法，M7 有 4 / 15 個模型的最佳 epoch 大於 2。都不影響數字。

## 8. 我沒有做的事

沒有重新計算任何 bootstrap 或 AUROC（這些已由 X1、X2、X3 的查核重算）；這次查核的對象是總表是否忠實搬運已查核的結果檔與文件。
