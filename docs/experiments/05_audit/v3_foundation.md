# 稽核：v3 Y1（v3_foundation）

**地位：探索性（exploratory）第三階段的獨立查核。** 對象是 commit `fc54aec`、`8b1e3c5`、`9fbcedb` 加入的 `complementarity/src/comp/v3.py`、`complementarity/scripts/v3_foundation.py`、`audit/results/final_1223_v3/foundation/` 與 `docs/experiments/10_final_v3/foundation.md`。規則：`docs/plan/PLAN_1223_V3.md` 第 3、5、6 節。

## 結論

**通過，沒有 blocker 或 major 問題。** 我用自己從頭寫的讀取程式（直接讀分數檔 npz、`dataset.npz`、`splits.json`、稽核根目錄的 `episodes.csv`；沒有 import `comp.v3`）重算了所有決定性的數字，全部與 worker 的結果檔一致。發現的只有 3 個 minor 問題（最後一節）。

- 查核時間：2026-12-17 16:09–16:10（台北時間），server A，只用 CPU（`CUDA_VISIBLE_DEVICES=""`），約 13 秒。沒有用 GPU，所以沒有執行 `gpu_status.sh`。
- 我的程式與輸出放在 `$COMP_WORK/audit_tmp/v3_foundation/`（不進 git）。區間只借用既有、已查核的 `comp.pairs.boot_weights()` 重抽矩陣（2,000 次，seed 20261118）；配對、h、加權平均、percentile 都是自己寫的。

## 1. 資料與分數檔

| 檢查 | 結果 |
|---|---|
| 3,000 個 key 不重複；key 中的 noise seed 與 `episodes.csv` 的 seed 欄相同 | 是 |
| 六個分數檔（M4、M6、M7 × c = 13、25）的 key 順序、test_fold 相同，training seeds = 0、1、2 | 是 |
| `score` 等於 `score_allfolds[test_fold]`（逐元素完全相同），test fold 的 `part` 代碼是 TEST（2） | 是，六個檔都是 |
| `percall_allfolds` 測試折那一列的 running max 等於 `score` | 是，最大差 0 |
| `dataset.npz` 的 key、fold、場景編號、fail、in_E、n_calls 與上面一致；`splits.json` 每折的 test_cells 正是該折的場景；沒有場景跨折 | 是 |
| 我自己排序的場景順序 = `comp.pairs.cells()` 的順序（重抽矩陣的欄） | 是 |
| manifest 中 4 個輸入檔的 sha256（splits.json、episodes.csv、lstm-M7-c25.npz、影像特徵檔）與我在 server 上重算的相同 | 是 |

## 2. 驗收數字（自己重算）

**集合 E（3a）。** 2,750 次、902 次失敗、500 個場景；5 次的 250 個、6 次的 250 個；排除 250 次，全部是 noise seed 1，屬於 KITCHEN_SCENE3、4、6、8 與 STUDY_SCENE1 五個任務。全部與規格和 worker 相同。

**Within-scene 與 cross-scene（3b、3c）。** 24 個量（2 個 cutoff × 2 種配對 × M4、M6、M7 與三個差值），每個量的點估計、95% 下界、上界與 `official_table.csv` 的 `A-{13,25}-{wi,cr}-*` 相比，最大絕對差 8.3e-16（我的計算順序與 worker 不同，所以是 1e-16 級的浮點差，不是 0）。配對 / 場景 / 任務數全部相同：within 1,190 / 188 / 10 與 815 / 151 / 10；cross 26,062 / 480 / 10 與 15,713 / 376 / 10。配對內的失敗在 c = 13、25 都沒有 n_calls < c 的（規格「兩者都合格」與 `comp.pairs` 只檢查成功者的規則在本資料上相同）。worker 文件中兩張表的所有進位數字我逐一對過，都正確。

**舊的 Random Visual Swap（3d）。** 從 `rq3/runs/main/swap/lstm-M7-c{13,25}-{orig,r00..r19}.npz` 重算（20 次交換，每次「交換後 − 重新打分的原始」的配對值差，平均後用 within-scene 權重重抽）：c = 13 是 −0.020693 [−0.053068, +0.011850]，c = 25 是 −0.118354 [−0.162696, −0.072979]，與 `G-swap-13`、`G-swap-25` 的差最多 1.1e-16。重新打分的原始分數與分數檔 `score` 最多差 1.79e-7；改用分數檔的 `score` 當原始，點估計也相同。確認不必重跑推論。

**分析 B 的母體（3e）。** 我用暴力列舉（逐場景列出所有 (F, S, F′, S′)）計算：

| c | 場景 | 配對 | 任務 | 有序 (F, S, F′, S′)，F′ ≠ F、S′ ≠ S | 無序 {F, F′} × {S, S′} | 有序 (receiver, donor)，合格執行 | 同上，E 的全部成員 | 四種接線實際用到的不同 (receiver, donor) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 13 | 106 | 816 | 9 | **2,508** | 627 | **2,890** | 2,890 | 2,890 |
| 25 | 73 | 510 | 9 | **1,412** | 353 | **1,760** | 1,930 | 1,760 |

所以規格的 2,508 / 1,412 是「有序的 (F, S, F′, S′)，F′ ≠ F、S′ ≠ S」（worker 的規則 Q1），團隊估計的 2,890 / 1,760 是「場景內兩次不同的合格執行的有序 (receiver, donor)」（規則 O1，也等於 Matched + Reversed + Shared 實際需要的接線集合）。與 worker 的說法完全一致。被排除的任務在兩個時點都是 KITCHEN_SCENE4；B 的場景分布在 5 個測試折。

**分析 A 的母體（3f）。**（cross-scene 配對中，兩個場景各自至少有兩次合格執行；donor 數 = 場景的合格執行數 − 1）

| c | 版本 | 起點配對 / 場景 | A 的配對 / 場景 / 任務 | 全部 (k, l) 組合 |
|---|---|---:|---:|---:|
| 1、13 | 主要 | 26,062 / 480 | 26,062 / 480 / 10 | 581,728 |
| 13 | 去掉 noise seed 1 | 20,196 / 480 | 20,196 / 480 / 10 | 323,136 |
| 13 | 只留 E 全員合格的場景 | 26,062 / 480 | 26,062 / 480 / 10 | 581,728 |
| 25 | 主要 | 15,713 / 376 | 15,466 / 340 / 10 | 297,134 |
| 25 | 去掉 noise seed 1 | 12,599 / 373 | 12,391 / 337 / 10 | 180,804 |
| 25 | 只留 E 全員合格的場景 | 15,713 / 376 | 11,902 / 239 / 10 | 248,266 |

c = 25 主要版本的流失 92（只有失敗側的場景 < 2）/ 151（只有成功側）/ 4（兩側），donor 數分布（失敗側 1–5：140 / 203 / 529 / 6,521 / 8,073；成功側 179 / 478 / 1,083 / 6,637 / 7,089），c = 13 的 4 / 5 個 donor（7,758 / 18,304 對，兩側永遠相同），平均 donor 數，以及「只有一個 (k, l) 組合的配對」4 對，都與 worker 相同。c = 25 主要版本另用逐對列舉 (k, l) 的方式再算一次：15,466 對、297,134 個組合，相同。

**資料結構（3g）。** 每個場景在 E 中的 noise seed 是 {0, 2, 3, 4, 5}（250 個）或 {0, 1, …, 5}（250 個）；seed 0、1 全部屬於 campaign 1，seed 2–5 全部屬於 campaign 2（各 500 次）；E 中各 seed 的失敗率 0.292 / 0.448 / 0.312 / 0.324 / 0.320 / 0.332；E 中的 seed 1 只來自 LIVING_ROOM 任務；902 次失敗的 n_calls 都是 50；n_calls < 13 的成功 0 次、< 25 的 928 次；合格執行 2,750（c = 13）與 1,822（c = 25）；只有失敗 / 只有成功的場景，E 中 68 / 244，c = 25 合格者中 105 / 129（另有 115 個場景沒有合格執行）；c = 25 時合格執行少於 2 的場景 142 個，其中 27 個剛好 1 次；E 中各任務失敗率 0.032 到 0.620。全部與 worker 相同。

**call 0。** c = 13 與 c = 25 兩次訓練的測試折模型在第 0 次呼叫的分數最大差 0.228 / 0.274 / 0.346（M4 / M6 / M7），相關 0.883 / 0.906 / 0.889，15 個 (fold, seed) 中選中相同設定的 7 / 6 / 5 個。與 worker 相同。

## 3. Checkpoint 與影像特徵

- 我直接列出模型目錄：分數檔 `config` 欄指定的 90 個權重檔（M4、M6、M7 × 2 個 cutoff × 5 折 × 3 個 training seed）都存在，大小 1,728,661 到 3,878,001 bytes。
- M6、M7 每個 (c, fold, seed) 保留了全部 4 個 grid 設定的權重檔；M4 只保留被選中的那一個（另外 3 個只剩 `.npz` 結果檔）。`rq3_train.select_config` 讀的是 4 個 `.npz` 的 val_loss，所以 worker 的「重新選出的設定 90 / 90 相同」對 M4 也是真正的檢查，不是只剩一個候選。
- 影像特徵 `rq3/vis_dinov3_vitb16.npy`：(3000, 25, 3072) float16；L < 25 的 1,024 筆在 L 之後全部是 0。

## 4. `comp/v3.py` 的函式行為

逐一呼叫並與我的值比對：

- `episodes()`：key、場景 g、fold、noise_seed、fail、in_E、n_calls 與我的完全相同；回傳的是副本。
- `eligible(c)`：c = 1、13、25、26、50 都與 in_E & n_calls ≥ c 相同。
- `oof(group, c)`：六個組合都等於 `score`（也就是 `score_allfolds` 的測試折列）；改動回傳的陣列不影響之後的呼叫。`_score_file` 斷言每筆 episode 只有一個 TEST 折而且就是 test_fold，所以這個函式不可能靜默地回傳訓練或驗證部分的分數。
- `config()`、`call0()`：與我直接從檔案取的值完全相同。
- `h()`：在含 1e-6 內同分的例子上與我的 h 相同。
- `pair_table(c)`：within 與 cross 的配對集合與我的完全相同（c = 13、25）；用它的順序取出的 M7 配對值與我的值逐一相同；`boot_distribution` 與我的加權平均最大差 3.0e-15。
- `pair_table_from(noise_seed != 1, 13)`、`scenes_B(c)`、`cross_pairs_A(c, mask, all_elig_only)`：五種組合的配對 / 場景 / 組合數都與我的相同。

## 5. 既有檔案與公開性

- `git diff --name-status fa20f39 HEAD`：只有新增（A），沒有任何既有檔案被修改或刪除。worker 的三個 commit 只碰它自己的檔案。
- 追蹤檔案中沒有主機名稱、絕對路徑、使用者名稱、e-mail 或 GPU UUID；只出現 GPU 型號（RTX 3090）。最大的結果檔 39 KB。
- 規格第 3 節的讀法：「差異若超過進位誤差，先查 key、fold、同分、時間窗，不把有疑問的分數接進新分析」。我測得的最大差 8.3e-16，遠低於任務的 1e-9，所以這些分數可以接進 A、B。

## 6. 發現的問題（都是 minor）

1. **一列不會失敗的驗收項目。** `acceptance.csv` 的「training seeds in every score file = 0,1,2」列的 measured 是寫死的 1，這一列本身不可能失敗。真正的保護是 `comp.v3._score_file` 中的 assertion（我也獨立確認六個檔都是 0、1、2），所以結論不變，但 112 / 112 中有一項不是實測。
2. **`pair_table(c)` 回傳快取中的同一個物件。** `episodes()`、`oof()` 都回傳副本，`pair_table()` 卻回傳 `lru_cache` 中共用的 `PairTable`；呼叫者若就地改它的陣列，之後的呼叫會拿到改過的配對。目前的程式沒有這樣做。建議 A、B 只用 `.subset()` 產生新表。
3. **「只留 E 全員合格」的流失拆法依定義而定。** worker 把 3,811 對拆成 92 / 151 / 4（合格執行 < 2）與 3,564（只因非全員合格）；若以合併的條件逐側判斷，則是 855 / 2,075 / 881。總數相同，文件的欄名已說明它的拆法，只是讀者要知道這不是唯一的拆法。

另外記錄（不是問題）：relay 的使用者訊息「不用理會這個，照我的來」沒有給出可執行的具體指示；本稽核照任務與規格執行。
