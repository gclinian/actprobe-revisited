# 置換標籤 replicate 的程式與篩選檢查（PLAN_1223_V4_DIAG 第 4.6 節）

- **地位：事後（post hoc）、探索性、只作描述。** 這些檢查在看過 V4 的結果之後才做。它們不改變任何數字，也不改變 V4 的判定：G(Hybrid)、I、Δ7 維持暫不判定。
- 寫定時間：2026-12-21 00:02（台北時間）。
- 為什麼有這份檔：計畫第 4.6 節要求把檢查「寫進 `checks.md`」。檢查本身已在先前做完，結果分散在下列檔案與 [`permutations.md`](../../../../../docs/experiments/12_v4_diagnostics/permutations.md) 第 4、5.3、5.10 節；本軌原本沒有寫 `checks.md`，也沒有在第 5.15 節記為差異（獨立查核 [`v4d_perm_results.md`](../../../../../docs/experiments/05_audit/v4d_perm_results.md) 第 9 節 minor 1）。這份檔只是索引，摘錄的數字都照抄自下列檔案，沒有新的計算。
- 位置：與 ReAP 軌的 `diagnostics/reap/checks.md` 相同，放在本軌的子資料夾 `diagnostics/permutations/`，不寫 `diagnostics/checks.md`（那個位置在計畫第 7 節是整個診斷回合的交付檔，不屬於本軌）。

## 結果檔

| 檔案 | 程式（commit） | 內容 |
|---|---|---|
| [`label_checks.json`](label_checks.json) | 評估之前（第 4 節） | r = 0..50 的標籤：各部分、各任務的失敗數，test 標籤是 NaN，標籤彼此不同，`y_fit_sha`，BCE 遮罩的 L |
| [`pool_by_true_outcome.csv`](pool_by_true_outcome.csv) | `ed335a1`，評估之前 | 置換標籤下配對池依真實成敗的組成，r = 0..50 |
| [`checks.json`](checks.json) | `v4_diag_perm_eval.py --final`（`35755a8`，執行於 mirror `eb96006`） | 評估前的檢查：每個 replicate 240 個模型、`y_fit_sha`、`keys_sha` 與 `part`、meta 欄位、815 對 / 151 場景、k 的規則；估計後 `valid_calls_all_25` |
| [`checks_46.json`](checks_46.json) | `v4_diag_perm_checks46.py`（`271c945`），評估之後執行 | 第 4.6 節的四項，對 r = 0..50 全部 |

## 第 4.6 節各項（全部通過）

1. **置換後的標籤**：765 個 (r, fold, seed) 的 12,240 個 meta 中，每個 (r, fold, seed) 的 16 個模型只有一個 `y_fit_sha`，且等於以標籤函式重新算出的值（765 / 765，`checks_46.json` 的 `i_y_fit_sha`）。各部分、各任務的失敗數不變；test 標籤全是 NaN；每個 (fold, seed) 的 51 組標籤都不同，replicate 之間最小 Hamming 距離 726 / 2,400，與真實標籤最小 752（`ii_summary`）。
2. **配對池與 BCE 遮罩用到的真實 episode 性質**：`in_E == 1` 與 `n_calls ≥ 25` 排除的 episode 依真實成敗列在 `permutations.md` 第 4.2 節的表（`checks_46.json` 的 `iii_real_episode_filters` 重數一致）；`n_calls < 25` 的全部是真實成功。配對池依真實成敗的組成在 `pool_by_true_outcome.csv`。BCE 只用前 L = min(n_calls, 25) 次呼叫，L 是真實 episode 的長度。這些只是描述，不據此對 I 下結論。
3. **test 資訊**：`fit_v4` 檢查 test 標籤是 NaN，train、validation、配對池與 validation 配對都不在 test 場景（`permutations.md` 第 4.3、5.10 節的程式行號）。
4. **選模只看置換後的 validation 標籤**：抽 204 組選擇（816 個模型），以存檔的逐次分數和置換標籤重算 validation BCE，與 meta `val_loss` 最大差 5.7e−8，204 組的最小者都是選中的設定；用真實標籤重算時只有 121 組相符（`iv_selection`）。

各項的細節與程式行號見 `permutations.md` 第 4 節與第 5.10 節；獨立查核的重做見 `v4d_perm_results.md` 第 4 節。
