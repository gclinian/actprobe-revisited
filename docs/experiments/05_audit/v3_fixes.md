# 稽核：v3 第一輪查核後的 minor 修正（v3_fixes）

**地位：探索性（exploratory）第三階段的獨立查核。** 查核對象是 commit `680ba83`（程式）與 `cafb9e4`（重跑結果與文件），比較基準是修正前的 commit `84d7f08`。查核時間 2026-12-17 17:10–17:20（台北時間）。

## 結論

**通過。沒有 blocker，也沒有 major。** 除了指定的那一列驗收項目，沒有任何結果數值改變；要求的 8 項修改都已完成，寫的內容與檔案、程式一致。我自己重算的數字（分數檔的 training seed、Seen Macro 任務集合隨重抽變動的比例、圖 1 的 16 個數值標籤與 3 個配對總數）全部與 worker 相同。只有 1 個 minor（第 4 節）。

## 1. 結果值沒有改變（checksum）

我用自己的 shell 迴圈比較 `git show 84d7f08:<檔案>` 與工作目錄的 sha256（gzip 檔比較解壓後的內容），範圍是 `audit/results/final_1223_v3/` 下所有追蹤中的檔案，共 68 個。工作目錄也與 `HEAD` 相同。

- **58 個完全相同**，包括 A、B、foundation、safe、`safe/stac_rmean/` 的所有 CSV、頂層的 `safe_by_task.csv`，以及兩個 gzip 檔（`A/peer_by_pair.csv.gz` 解壓後 `1909654ea56a`、`B/swap_scores.csv.gz` 解壓後 `ea0c624147f3`）。
- **10 個改變**，都在允許範圍內：
  - `foundation/acceptance.csv`（`7ab4a2a062a4` → `d0ca4d29c0eb`）：逐行 diff 只有一行，就是 seed 那一列（見第 2 節）。
  - `foundation/manifest.json`：逐鍵比較，只有 `git_head`、`commits_since_base`、`files_changed_since_base`、`created_taipei` 改變；`inputs` 與其他鍵相同。
  - `foundation/timing.json`：只有時間（全程 7.9 → 25.5 秒）。
  - `safe/run_info.json`、`safe/stac_rmean/run_info.json`：逐鍵比較，只有 `timing_s` 改變，另外新增 `task5_stac_note` 與 `macro_task_set_by_draw` 兩個鍵，沒有刪除任何鍵。
  - `safe/checks.md`、`safe/stac_check.md`、`safe/manifest.json`：手寫文字的修改（第 3 節）；`manifest.json` 中三個程式的 sha256 與目前檔案相同（`090ec6fc…`、`2003fe2e…`、`626da3a6…`）。
  - `figures/fig1_safe_pairing.pdf`、`.png`：重新排版（第 3 節）。

`84d7f08..HEAD` 之間改變的檔案只有 18 個，都在 worker 被指定的檔案範圍內；`docs/plan/`、`docs/progress/`、報告、海報與其他項目的檔案都沒有改動。

## 2. 逐項核對

| 要求 | 查核方式 | 結果 |
|---|---|---|
| 1a 驗收表 seed 列改為實測 | 讀 diff 與 `v3_foundation.py`：新列用 `np.load` 讀 `v3.score_path(grp, c)` 的 `seeds` 欄，對 M4、M6、M7 × c = 13、25 計數；不經過 `comp.v3._score_file`。我在 server 上用 glob 直接列出 `scores/main/` 的 14 個分數檔並讀 `seeds`：全部是 [0, 1, 2]，其中的 6 個檔就是這一列算的那 6 個 | 正確。`acceptance.csv` 共 112 列、`ok` 全部為 True；新列 expected 6、measured 6。`foundation.md` 寫「112 項，全部是實測」，與檔案一致 |
| 1b `pair_table` 快取的說明 | 讀 `comp/pairing.py`：`subset()` 以 mask 索引建立新的 `PairTable`（陣列是副本），`pairing("within" / "cross")` 呼叫 `subset()`，`pairing("same_task")` 回傳 `self`，`info` 直接傳給新物件 | docstring 與 `foundation.md` 第 7 節的說法都正確；只改了 docstring，沒有改程式邏輯 |
| 1c 流失拆法依套用順序 | 讀 `v3_foundation.py` 第 283–294 行：先判斷每側場景是否合格執行 < 2，只有兩側都不是的配對才算「只因非全員合格」 | 文件的描述與程式相同；數字 92 / 151 / 4 / 3,564、總數 3,811 與 `population_A.csv` 相同。第一輪查核另算的合併條件拆法（855 / 2,075 / 881）總數也是 3,811，所以「總數不變」成立 |
| 2a task 5 的 STAC-Single | 讀程式：`s0 = stac_series(i); s1 = stac_series(i)` 是同一個計算；T_task 由全部 500 次 rollout 算 | `checks.md` 第 10 項結果欄改為 "identical by construction (not a test)"，`rq1_safe.md`、程式註解、`manifest.json` deviations、`run_info.json` 都寫成「依構造必然相同」；`rq1_safe.md` 的檢查摘要也不再把它列為通過的檢驗 |
| 2b Seen Macro 的任務集合隨重抽變動 | 我自己寫程式（server，CPU）：讀 `meta.jsonl` 與三個 `scores_seed{s}.npz` 的評估集合，依規格重抽 2,000 次（`default_rng(20261118)`，格子依 (task, failure) 排序），對每個有同任務配對的 Seen 任務判斷該次重抽中評估失敗或成功的權重是否為 0 | 至少一個 split 有任務退出：0.7565（1,513 / 2,000）；三個 split 依序 0.4230 / 0.5335 / 0.1075；task 1 在 split 0、1 各只有 1 次評估失敗，退出比例 0.2940 / 0.2880；Unseen 0。全部與 `run_info.json` 相同。Seen w 的平均 0.0810 [0.0692, 0.0927] 與 `bootstrap.csv` 的 `w_same_task` 列相同。註記在 `rq1_safe.md` 表 3 下方與 `manifest.json` deviations |
| 2c 圖 1 的排版 | 看 PNG（下述）；在 server 用追蹤中的 `safe/` CSV 重跑 `v3_safe_fig.py` 到我的暫存目錄 | 重跑的 PDF 與 PNG 的 md5 與 repo 中的檔案完全相同（`4a815882…`、`0c3ce3d1…`），輸出是決定性的 |
| 2d STAC 分數方向 | 讀 `stac_variants.csv`：`neg_raw` 在每個 split 都是 0.5 | `stac_check.md`、`rq1_safe.md`、程式 docstring、`manifest.json` 都改為「退化、沒有檢驗方向」，方向改為依據 SAFE 的程式碼與 rmean 重現論文數字；`stac_variants.csv` 沒有改變 |
| 3 B 第 10 節 | 讀 B 修正 commit `8b80705` 對 `B/checks.md` 的 diff | 確實加了 4 行描述（逐對 D 的正 / 零 / 負數目、task-equal 略過任務的次數，c = 13、25 各一行），並改寫了示範場景規則那一行（加上 g = 37 之後才加的條件）。新寫法與 diff 一致 |

**圖 1 的數字。** 我用自己的程式讀 `safe/safe_decomposition.csv`，把 `delta_pooled`、`delta_same` 乘以 100 取一位小數，與 PNG 上的 16 個標籤逐一比對，全部相同：Seen Pooled +1.5 / +9.0 / +16.4 / +9.0，Seen 同任務 −1.9 / +4.5 / +0.5 / +1.0；Unseen Pooled +13.3 / +3.1 / +2.1 / +6.2，Unseen 同任務 −4.5 / −37.7 / +0.0 / −14.1（split 0 / 1 / 2 / mean）。(c) 的配對數與 `safe_by_task.csv` 相同：split 0 是 T0 336、T3 589、T5 624（總數 1,549）；split 1 是 T5 624、T7 49（總數 673）；split 2 是 T6 429、T9 525（總數 954）；T8 在 split 1、2 沒有同任務配對。Unseen split 2 的同任務 Δ 原始值正好是 0（兩個方法都贏 740 / 954 對），所以標成 "+0.0"。

**圖 1 的可讀性。** 我看了 PNG（7.0 × 3.0 in，300 dpi）。(a)(b) 的數值標籤是直寫的，彼此不重疊，"+13.3" 沒有碰到 y 軸；(c) 的 T7 標在長條右側，可以讀；配對總數與 "T8: one class" 在列標籤中；底部說明兩行，字比以前大，可讀。圖不會誤導：寫了「Point estimates, no intervals」與 Exploratory。

**其他。** 改動的文字檔沒有主機名稱、絕對路徑、使用者名稱或 e-mail（grep）；最大的檔案是 PNG，209,036 bytes。

## 3. 文件內容

- `foundation.md`：重跑時間、112 項全部實測、修正說明、流失拆法的句子都在；「第 2 節末」的指向正確（修正段落在第 2 節的表格之後）。
- `rq1_safe.md`：task 5、表 3 的 Macro 註記、STAC 方向、圖說（新的 (c) 排版）、驗證後的修正段落都與檔案相同。沒有出現「SAFE 被推翻」之類的說法；沒有加強任何結論。
- `rq3_visual_swap.md`：只改了第 10 節那一句。

## 4. 發現的問題

1. **minor：剛好在 .5 的比例的進位不一致。** `run_info.json` 中的幾個比例剛好是兩位小數的一半（0.7565、0.5335、0.1075 都是 2,000 次中的整數次），文件用浮點數直接進位，所以 75.65 → 75.6、53.35 → 53.3，但 10.75 → 10.8（圖中 Seen split 2 的 16.45 → 16.4 也是同樣情形）。每個值都在進位誤差之內，符合「從原始值進位一次」的規則；第一輪查核寫的 75.7 與這裡的 75.6 是同一個原始值 0.7565。只是讀者若自己算可能得到另一個方向的進位。不影響任何結論。

worker 回報的另一件事（共享磁碟主機的 ssh 有時被拒，fetch 改經另一台 server 的 rsync）我無法重現當時的情況，但第 1 節的 checksum 與我在 server 上從追蹤中的 CSV 重產的圖都與 repo 中的檔案一致，所以內容沒有問題。

## 5. 我的程式

`$COMP_WORK/audit_tmp/v3_fixes_verify/verify_fixes.py`（不進 git）：讀分數檔的 `seeds`，以及獨立重算 Macro 任務集合的退出比例。checksum 比較與圖的標籤比對用本機 python3 標準函式庫與 shell。沒有用 GPU，沒有推論或訓練。
