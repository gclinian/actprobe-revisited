# v3 Y1：鎖定資料與基準（foundation）

**地位：探索性（exploratory）。** 第三階段（v3）的所有分析都在看過第一、二階段的結果之後才提出，而且重用同一批 rollout（規則：[`PLAN_1223_V3.md`](../../plan/PLAN_1223_V3.md) 第 3、5、6 節）。這一項不產生新的結果數字，只確認 A、B 兩項分析要用的資料、分數、配對、重抽與 checkpoint 和先前已查核的數字完全一致。第一階段的主要結果與既有的結果檔、文件、報告、海報都沒有更動。

- 執行：第一次在 2026-12-17 16:03（台北時間）。為了修正驗收表的一列（見第 2 節末），2026-12-17 17:07 重跑一次：一台 server，只用 CPU（`CUDA_VISIBLE_DEVICES=""`），全程 25.5 秒（`timing.json`）。重跑後，除了 `acceptance.csv` 的那一列，所有結果 CSV 與重跑前逐位元相同；`manifest.json`、`timing.json` 只更新了 git HEAD、commit 清單與時間。沒有做任何推論，也沒有訓練任何模型。
- 程式：[`complementarity/src/comp/v3.py`](../../../complementarity/src/comp/v3.py)（共用的讀取函式庫）、[`complementarity/scripts/v3_foundation.py`](../../../complementarity/scripts/v3_foundation.py)。
- 結果檔：[`audit/results/final_1223_v3/foundation/`](../../../audit/results/final_1223_v3/foundation/)，下文簡稱 `foundation/`。

## 結果

**驗收通過。** `foundation/acceptance.csv` 的 112 項都與預期相符，沒有任何一項未重現；112 項的測得值都是從檔案實際算出的（一列在查核後修正，見第 2 節末）。重點如下：

- 精確重複集合 E 的 7 個數字全部相同。
- Within-scene 與 cross-scene 的 AUROC 和差值（M4、M6、M7，c = 13、25，點估計與 95% 區間的上下界，共 72 個數）與 `official_table.csv` 相比，最大差異是 9.7e-17，遠低於 1e-9 的門檻。配對數、場景數、任務數完全相同。
- 第一階段的 Random Visual Swap（`G-swap-13`、`G-swap-25`）可以直接從儲存的、交換後的逐筆 episode 分數重算出來，不必重跑推論，6 個數都相同。
- 分析 B 的母體（106 / 816 / 9 / 2,508 與 73 / 510 / 9 / 1,412）和團隊估計的 (receiver, donor) 組合數（2,890 與 1,760）都由一條自然的規則重現，規則寫在第 3 節。
- Cross-scene 的配對數與場景數（26,062 / 480；15,713 / 376）相同。

需要 A、B 特別注意的三個資料結構：

1. **一個場景有幾次 rollout，由任務決定。** Noise seed 1 被排除的 250 次，剛好是 5 個任務（KITCHEN_SCENE3、4、6、8 與 STUDY_SCENE1）在 50 個起點上的全部 seed 1。所以這 5 個任務的每個場景在 E 中都是 5 次，另外 5 個 LIVING_ROOM 任務都是 6 次。
2. **Noise seed 與收集批次（campaign）完全綁定。** Seed 0、1 全部屬於 campaign 1，seed 2 到 5 全部屬於 campaign 2。
3. **所有失敗都跑滿 50 次呼叫。** E 中 902 次失敗的 n_calls 都是 50（上限），所以兩個 cutoff 下 n_calls < c 的失敗都是 0。c = 13 時 E 的每一次執行都合格；c = 25 時有 928 次成功已經結束，不合格。

## 1. 輸入與版本

`foundation/manifest.json` 記錄以下資訊：git HEAD、從 `7d653bc` 到 HEAD 的 commit 與改動的檔案、Python 3.12.16、numpy 2.2.6、pandas 2.3.3、torch 2.10.0，以及每個輸入檔的 sha256 與大小。路徑一律寫成相對於 `COMP_WORK` 或稽核根目錄（`<audit root>`）。輸入檔包括：

| 輸入 | 用途 |
|---|---|
| `rq3/scores/main/lstm-{M4,M6,M7}-c{13,25}.npz` | 測試折分數，只讀欄位 `score`（3 個 training seed × 3,000 筆）；`percall_allfolds` 只取測試折的那一列，供 `call0()` 使用 |
| `rq3/dataset.npz`、`rq3/splits.json` | episode 順序、測試折、場景編號、各折的測試場景 |
| `rq3/vis_dinov3_vitb16.npy` | 影像特徵，只讀形狀與 dtype，並檢查超過 L 的部分是否為零（sha256 已記錄） |
| `rq3/runs/main/swap/lstm-M7-c{13,25}-{orig,r00..r19}.npz` | 第一階段 Visual Swap 儲存的逐筆 episode 分數 |
| `<audit root>/results/rep/episodes.csv` | episode 表（經由 `comp.data.episodes()` 讀取） |

`comp.v3.episodes()` 第一次被呼叫時會檢查下列各點，任何一項不成立就停止：

- 3,000 個 key 都不重複。
- 從 key 解析出的 task、noise seed、init 與 `episodes.csv` 的欄位相同。
- 六個分數檔的 key 順序與 test_fold 都相同，也與 `comp.data.folds()`、`dataset.npz` 一致。
- `splits.json` 每一折的測試場景，正好是該折 episode 所在的場景；沒有任何場景跨兩個折。
- 每個分數檔的 training seed 都是 0、1、2，而且每筆 episode 只有一個折的 `part` 是 TEST，就是 test_fold 所指的那一折。

## 2. 驗收表

符號：M4 讀 Action + Proprioception（A + P）；M6 再讀初始影像 V₀；M7 再持續讀當前影像 Vₜ。三者都是 LSTM。AUROC 是失敗與成功配對的 h 值平均：h(a, b) = 1（a > b + 1e-6）、0.5（|a − b| ≤ 1e-6）、0（其他）。先在每個 training seed 內算每一對，再對 3 個 seed 平均。區間是 95% percentile bootstrap，使用 `comp.pairs.boot_weights()` 的 2,000 次重抽（seed 20261118）：在任務內以場景為單位重抽；cross-scene 配對的權重是兩個場景被抽中次數的乘積。所有差值都在同一組重抽上計算。分數是第 0 到 c − 1 次 Policy Call 的 running max。

以下兩張表的共同設定：Policy 是 SmolVLA（LIBERO-10）；只用測試折分數（每筆 episode 由測試折包含其場景的那個模型給分）；探索性。

**Within-scene**（同場景的失敗 × 成功；成功的那一次在 c 時仍在執行）：c = 13 有 1,190 對、188 個場景、10 個任務；c = 25 有 815 對、151 個場景、10 個任務。來源：`foundation/baselines.csv`，對照 `official_table.csv` 的 `A-{13,25}-wi-*`。

| 量 | c = 13：0–1 [95% CI] | points | c = 25：0–1 [95% CI] | points | 與官方表的最大差 |
|---|---|---|---|---|---|
| M4 | 0.588 [0.549, 0.626] | 58.8 | 0.696 [0.649, 0.740] | 69.6 | < 1e-15 |
| M6 | 0.589 [0.549, 0.627] | 58.9 | 0.631 [0.588, 0.676] | 63.1 | < 1e-15 |
| M7 | 0.571 [0.532, 0.610] | 57.1 | 0.664 [0.616, 0.710] | 66.4 | < 1e-15 |
| M6 − M4 | +0.001 [−0.032, +0.033] | +0.1 | −0.064 [−0.106, −0.021] | −6.4 | < 1e-15 |
| M7 − M6 | −0.019 [−0.058, +0.019] | −1.9 | +0.033 [−0.011, +0.075] | +3.3 | < 1e-15 |
| M7 − M4 | −0.017 [−0.054, +0.021] | −1.7 | −0.031 [−0.077, +0.013] | −3.1 | < 1e-15 |
| 舊的 Random Visual Swap（交換後 − 原始 M7，20 次交換的平均） | −0.021 [−0.053, +0.012] | −2.1 | −0.118 [−0.163, −0.073] | −11.8 | < 1e-15 |

**Cross-scene**（同任務、同測試折、不同場景）：c = 13 有 26,062 對、480 個場景、10 個任務；c = 25 有 15,713 對、376 個場景、10 個任務。對照 `A-{13,25}-cr-*`。

| 量 | c = 13：0–1 [95% CI] | points | c = 25：0–1 [95% CI] | points |
|---|---|---|---|---|
| M4 | 0.677 [0.634, 0.717] | 67.7 | 0.819 [0.777, 0.856] | 81.9 |
| M6 | 0.608 [0.556, 0.658] | 60.8 | 0.712 [0.659, 0.762] | 71.2 |
| M7 | 0.623 [0.574, 0.672] | 62.3 | 0.765 [0.720, 0.810] | 76.5 |
| M6 − M4 | −0.070 [−0.123, −0.016] | −7.0 | −0.108 [−0.163, −0.052] | −10.8 |
| M7 − M6 | +0.016 [−0.011, +0.043] | +1.6 | +0.053 [+0.018, +0.094] | +5.3 |
| M7 − M4 | −0.054 [−0.104, −0.003] | −5.4 | −0.055 [−0.099, −0.014] | −5.5 |

**其他驗收項目**（全部相同，`foundation/acceptance.csv`）：

| 項目 | 預期 | 測得 |
|---|---:|---:|
| E 的 episode 數 / 失敗數 / 起點數 | 2,750 / 902 / 500 | 2,750 / 902 / 500 |
| 有 5 次 / 6 次的起點 | 250 / 250 | 250 / 250 |
| 排除的 episode 數 / 其中 noise seed 為 1 的 | 250 / 250 | 250 / 250 |
| B 的場景 / 配對 / 任務 / 四軌跡組合，c = 13 | 106 / 816 / 9 / 2,508 | 106 / 816 / 9 / 2,508 |
| B 的場景 / 配對 / 任務 / 四軌跡組合，c = 25 | 73 / 510 / 9 / 1,412 | 73 / 510 / 9 / 1,412 |
| B 的有序 (receiver, donor) 組合，c = 13 / 25（團隊估計） | 2,890 / 1,760 | 2,890 / 1,760 |
| Cross-scene 配對 / 場景，c = 13 | 26,062 / 480 | 26,062 / 480 |
| Cross-scene 配對 / 場景，c = 25 | 15,713 / 376 | 15,713 / 376 |
| training seed 為 0、1、2 的分數檔（直接讀六個檔的 `seeds` 欄） | 6 / 6 | 6 / 6 |

**驗收表的修正（2026-12-17）。** 第一版的「training seeds in every score file = 0,1,2」列，測得值是程式中寫死的 1，所以不可能失敗；真正的保護是 `comp.v3._score_file` 的 assertion。獨立查核（`docs/experiments/05_audit/v3_foundation.md`）指出這一點。現在這一列改為直接用 numpy 讀六個分數檔的 `seeds` 欄（不經過 `comp.v3` 的讀取函式），計算其中有幾個檔是 0、1、2：預期 6，測得 6。項目總數仍是 112，全部是實測。

**兩條獨立的重算路徑。**

- Within-scene 的三個 AUROC，另外用 `comp.pairs.evaluate`（以 {key: score} dict 輸入）重算一次，與 `comp.pairing.estimate` 的點估計和下界差異都小於 1e-12。
- Visual Swap 用了兩種重抽：`rq3_eval.py swap` 的 `comp.pairs.bootstrap`，以及 `comp.pairing` 的 within-scene 權重。兩者相同。

**第一階段的 Visual Swap 怎麼產生的。** 程式是 `rq3_run.py swap`（`cmd_swap`）。它對每個 (fold, training seed) 載入選中的 M7 checkpoint，把每筆測試 episode 的 Vₜ 欄位在第 1 到 c − 1 次呼叫換成 donor 的對應呼叫（`DevData.inputs`；第 0 次呼叫與 V₀ 保留接受者自己的）。Donor 由 `rq3_data.swap_donors` 抽出：在同一場景的其他 E 成員中均勻抽一個，條件是 min(n_calls, c) 不小於接受者的，不看成敗；種子是 `default_rng([20261216, repeat])`，共 20 次。結果存成 `swap/lstm-M7-c{c}-orig.npz`（重新打分的原始輸入）與 `-r00` 到 `-r19`。

`rq3_eval.py swap` 先在 `comp.pairs.build_pairs(c)` 的每一對上算「交換後 − 原始」的配對值差，對 20 次取平均，再做 bootstrap。本項只讀這些儲存的檔案就重現了 `G-swap-13` 與 `G-swap-25`。原始輸入重新打分的分數與分數檔的 `score` 最多相差 1.8e-7，但沒有任何一個配對值因此改變（`foundation/swap_repro.csv`）。

## 3. 分析 B 的母體（第 6 節）

**規則（全部重現）。** 一次 rollout 在 cutoff c 合格 = 屬於 E 而且 n_calls ≥ c。設一個場景在 c 有 n_F 次合格的失敗、n_S 次合格的成功，n = n_F + n_S。

- B 的場景：n_F ≥ 2 而且 n_S ≥ 2。
- 配對數 = Σ n_F n_S。
- 四軌跡組合 = Σ n_F n_S (n_F − 1)(n_S − 1)：有序的 (F, S, F′, S′)，F′ ≠ F、S′ ≠ S（規則 Q1）。
- 有序的 (receiver, donor) 組合 = Σ n (n − 1)：同一場景內兩次不同的合格執行（規則 O1）。這也正好是 Matched、Reversed 需要的四種接線 F←F′、F←S′、S←S′、S←F′ 的總數（規則 O6）。

用 `pairs_c{13,25}.csv` 的 fail_key、success_key 去重複計算，得到的場景數與配對數相同。因為所有失敗都跑滿 50 次呼叫，「失敗也要求 n_calls ≥ c」這個條件不改變任何數字。

其他規則得到的值都列在 `foundation/population_B_rules.csv`。例如無序的 {F, F′} × {S, S′} 在 c = 13 是 627；若 donor 包括 E 中所有成員（不論是否合格），c = 25 是 1,930。

| c | 全部 within-scene 場景 / 配對 | B 的場景 / 配對 | 任務 | 四軌跡組合 | 有序 (receiver, donor) | 排除的場景 / 配對 | 排除的任務 |
|---|---:|---:|---:|---:|---:|---:|---|
| 13 | 188 / 1,190 | 106 / 816 | 9 | 2,508 | 2,890 | 82 / 374 | KITCHEN_SCENE4（black bowl） |
| 25 | 151 / 815 | 73 / 510 | 9 | 1,412 | 1,760 | 78 / 305 | KITCHEN_SCENE4（black bowl） |

B 的場景分布在全部 5 個測試折。逐任務的覆蓋在 `foundation/population_B_by_task.csv`。逐場景的清單在 `foundation/population_B_scenes.csv`（`in_B` = True 是 B 的場景；False 是有 within-scene 配對、但被排除的場景，附 n_F、n_S）。

## 4. 分析 A 的母體（第 5 節）

**規則。** 以 `comp.pairing` 的 cross-scene 配對為起點（同任務、同測試折、不同場景；失敗 i 屬於 E，成功 j 屬於 E 且 n_calls ≥ c）。只保留兩個場景各自至少有兩次合格執行的配對。某一側的 donor 數 = 該場景的合格執行數 − 1。全成或全敗的場景保留。

c = 1 這一列的母體與 c = 13 相同，因為 c = 13 時 E 的每一次執行都合格。

| c | 版本 | 起點配對 / 場景 | A 的配對 / 場景 / 任務 | 流失（失敗側 < 2；成功側 < 2；兩側；只因「非全員合格」） | 平均 donor 數（失敗 / 成功側） | 全部 (k, l) 組合 |
|---|---|---:|---:|---|---:|---:|
| 1 | 主要 | 26,062 / 480 | 26,062 / 480 / 10 | 0 | 4.70 / 4.70 | 581,728 |
| 13 | 主要 | 26,062 / 480 | 26,062 / 480 / 10 | 0 | 4.70 / 4.70 | 581,728 |
| 13 | 去掉 noise seed 1 | 20,196 / 480 | 20,196 / 480 / 10 | 0 | 4.00 / 4.00 | 323,136 |
| 13 | 只留 E 全員合格的場景 | 26,062 / 480 | 26,062 / 480 / 10 | 0 | 4.70 / 4.70 | 581,728 |
| 25 | 主要 | 15,713 / 376 | 15,466 / 340 / 10 | 247（92；151；4；0） | 4.43 / 4.29 | 297,134 |
| 25 | 去掉 noise seed 1 | 12,599 / 373 | 12,391 / 337 / 10 | 208（99；105；4；0） | 3.87 / 3.76 | 180,804 |
| 25 | 只留 E 全員合格的場景 | 15,713 / 376 | 11,902 / 239 / 10 | 3,811（92；151；4；3,564） | 4.54 / 4.54 | 248,266 |

來源：`foundation/population_A.csv`。

「只留 E 全員合格的場景」那一列的流失拆法，依兩個條件的套用順序而定：程式先判斷每一側的場景是否「合格執行少於 2 次」，只有兩側都不是的配對才歸入「只因非全員合格」。若改變套用順序（例如先套用「全員合格」，或把兩個條件合併後逐側判斷），各類的數目會不同，但流失總數 3,811 不變。

**流失的原因。** c = 25 時有 142 個場景的合格執行少於兩次，其中 27 個剛好一次，其他是零次。只有一次合格執行的場景，自己這一側沒有 donor，所以退出；c = 13 時沒有這種場景。

**Donor 數的分布**（`foundation/population_A_donors.csv`）：

- c = 13：每一側的 donor 數都是 4（7,758 對）或 5（18,304 對），而且同一對的兩側永遠相同。原因是一個場景有幾次 rollout 由任務決定（第 5 節），而配對只在同一任務內。
- c = 25：失敗側 1 / 2 / 3 / 4 / 5 個 donor 的配對數分別是 140 / 203 / 529 / 6,521 / 8,073；成功側是 179 / 478 / 1,083 / 6,637 / 7,089。只有 4 對的 (k, l) 組合只有一個。

「去掉 noise seed 1」用 `comp.v3.pair_table_from(mask, c)` 實作：把 seed 1 的 episode 當作不在 E，配對、合格與 donor 數都重新計算。由於每個場景都有 seed 0、2、3、4、5，這個版本就是規格中「只用每個場景都有的 noise seed」的版本。

## 5. A、B 必須知道的資料結構（3g）

| 項目 | 結果 | 來源 |
|---|---|---|
| 每個場景在 E 中的 noise seed | 250 個場景是 {0, 1, 2, 3, 4, 5}，250 個是 {0, 2, 3, 4, 5}；5 次的正是 KITCHEN_SCENE3、4、6、8 與 STUDY_SCENE1 這 5 個任務的全部 50 個起點，6 次的是 5 個 LIVING_ROOM 任務的全部起點；每個測試折各 50 + 50 | `structure_seeds_per_scene.csv` |
| Noise seed 與 campaign | seed 0、1 → campaign 1（各 500 次）；seed 2–5 → campaign 2（各 500 次）。完全綁定 | `structure_campaign_by_seed.csv` |
| 各 noise seed 的失敗率（E） | seed 0：0.292；seed 1：0.448（只含 LIVING_ROOM 的 250 次）；seed 2：0.312；seed 3：0.324；seed 4：0.320；seed 5：0.332 | `structure_failrate_by_seed.csv` |
| 失敗的 n_calls | E 的 902 次失敗都是 50（上限）；n_calls < c 的失敗在 c = 13、25 都是 0 | `structure_ncalls.csv` |
| 成功的 n_calls | n_calls < 13 的成功：0；n_calls < 25 的成功：928。合格的執行在 c = 13 是 2,750 次，在 c = 25 是 1,822 次（902 次失敗、920 次成功） | `structure_ncalls.csv` |
| 只有失敗 / 只有成功的場景（E） | 68 / 244；成敗都有的 188 個；至少兩成兩敗的 106 個 | `structure_scene_mix.csv` |
| 同上，只算 c = 25 合格的執行 | 105 / 129；成敗都有的 151 個；沒有合格執行的 115 個；至少兩成兩敗的 73 個 | `structure_scene_mix.csv` |

**讀法（描述，不是結論）。** Seed 1 在 E 中的失敗率較高，可能只是因為它只剩失敗率較高的 LIVING_ROOM 任務（E 中各任務的失敗率在 `structure_task.csv`，0.032 到 0.620）。由於 noise seed、campaign 和「這個場景有幾次執行」都和任務綁在一起，A 依 noise seed 是否相同分組時，組別會和任務、批次混在一起。

## 6. Checkpoint 與影像特徵

**Checkpoint 盤點**（`foundation/checkpoints.csv`；M4、M6、M7 × c = 13、25 × 5 折 × 3 個 training seed，共 90 個）：

- 90 個權重檔都存在，路徑是 `rq3/runs/main/models/lstm-<group>-c<c>-f<fold>-s<seed>-<config>.pt`，大小 1.73 到 3.88 MB。
- 用 `rq3_train.select_config` 重新選出的 grid 設定與分數檔的 `config` 欄 90 / 90 相同。
- 每個模型結果檔（同名 `.npz`）的逐次分數 `percall` 與分數檔 `percall_allfolds` 的對應列完全相同（最大差 0，NaN 的位置相同）。
- 參數量：M4 是 429,825，M6 與 M7 都是 954,241。
- 原本的訓練與打分都在 cuda 上執行（GPU 型號 RTX 3090）；M6、M7 的 meta 記錄影像特徵檔是 `vis_dinov3_vitb16.npy`。

**影像特徵**（`foundation/image_features.json`）：`rq3/vis_dinov3_vitb16.npy` 的形狀是 (3000, 25, 3072)，dtype 是 float16。每列依序是 agent_cls、agent_pm、wrist_cls、wrist_pm（各 768 維）。有 1,024 筆 episode 的 L < 25，它們超過 L 的部分全部是 0。`run.json` 記錄這個 run 只用了這一個特徵檔。

**怎麼用既有程式重建並打分一個 frozen monitor**（本項沒有執行推論；B 自己做重現檢查）：

1. 資料：`d = rq3_data.load_dataset(vis=rq3_data.vis_path("dinov3_vitb16"), mmap_vis=False)`，再 `dd = rq3_train.DevData(d, device, vision=True)`。
2. 設定：`rq3_train.setup_torch(threads)` 會關閉 TF32（matmul 與 cuDNN），計算用 float32；影像特徵以 float16 存放，每個 batch 轉成 float32。
3. 模型：`cfg = comp.v3.config(group, c)[fold, seed]`，`mid = rq3_train.model_id("lstm", group, c, fold, seed, cfg)`。接著用 `rq3_run.load_lstm(models_dir / f"{mid}.pt", device)` 載入。它的內容是：`torch.load` 讀出 `dims`、`n_tasks`、`state_dict`，建 `rq3_models.MonitorLSTM(dims, n_tasks)`，`load_state_dict`，再 `eval()` 關掉 dropout。
4. Normalization：訓練折的平均與標準差存在 state dict 的 buffer 裡，每個欄位一組 `mu_<slot>`、`sd_<slot>`（M4 是 A、P；M6、M7 是 A、P、V0、Vt）。是由 `rq3_train.slot_stats` 在訓練場景上算出的，載入權重時一起還原，不需要另外計算。
5. 打分：`pc = rq3_train.score_lstm(model, dd, group, idx, c, donor)` 回傳 (len(idx), c) 的逐次 sigmoid 分數，超過 L 的呼叫是 NaN（chunk 512）。再用 `rq3_train.running_max_at(pc, c)` 取第 0 到 c − 1 次呼叫的 running max。
6. 原始的測試分數是訓練結束後立即用 `score_lstm(model, dd, group, all episodes, c)` 在 cuda 上算出的。換一張 GPU 重新打分，差異最多 3.6e-7（第一階段的紀錄）；本次確認的 Swap 原始輸入重新打分是 1.8e-7，都在同分容許值 1e-6 以下。

**接線上的注意事項。**

- `donor` 是長度 N 的陣列，以 episode 列號索引：第 1 到 c − 1 次呼叫的 Vt 取自 `donor[idx]`，第 0 次呼叫與 V₀ 保留接受者的。
- 每次呼叫 `score_lstm` 時，每個接受者只能配一個 donor。要對同一個接受者打多個 donor 的分數，必須分成多次呼叫，用不同的 donor 陣列；把 idx 重複一次是沒有用的，因為重複的列會取到同一個 donor。
- M6 的 Vt 欄位來源本來就是 V0，donor 不會被讀到。所以用相同接線打 M6，分數恆等於原始分數。

## 7. `comp/v3.py` 的介面

所有函式都在第一次呼叫時執行第 1 節的檢查。N = 3,000，列順序 = `episodes.csv` = 分數檔的順序。在 server 上先 `source <mirror>/complementarity/env.sh`。

| 函式 | 回傳 | 例子 |
|---|---|---|
| `episodes()` | DataFrame（副本）：row、key、task、task_id、init、g（場景編號，`comp.pairs.cells()` 的順序）、noise_seed（由 key 解析）、campaign、fold（測試折 0–4）、n_calls、fail、in_E | `ep = v3.episodes(); ep.groupby("noise_seed").fail.mean()` |
| `eligible(c)` | (N,) bool：in_E 而且 n_calls ≥ c | `v3.eligible(25).sum()  # 1822` |
| `oof(group, c)` | (3, N) float64：欄位 `score`（測試折模型；第 i 列 = training seed i） | `s = v3.oof("M7", 25)` |
| `config(group, c)` | (5, 3)：每個 (fold, training seed) 選中的 grid 設定 | `v3.config("M7", 25)[0, 1]` |
| `call0(group)` | (3, N)：c = 13 那次訓練的測試折模型在第 0 次呼叫的分數（即 c = 1 的分數） | `s1 = v3.call0("M4")` |
| `call0_check(group)` | dict：call0 與 c = 13 分數、c = 25 那次訓練的 call 0 的比較 | `v3.call0_check("M7")` |
| `h(a, b, tol=1e-6)` | 逐元素 1 / 0.5 / 0（`comp.pairs.compare_scores`） | `v3.h([0.3, 0.2], [0.2, 0.2])  # [1, 0.5]` |
| `pair_table(c)` | `comp.pairing.PairTable`：within-scene 在前（已確認等於 `comp.pairs.build_pairs(c)`），cross-scene 在後；`.pairing("within" \| "cross")`、`.subset(mask)`、`f_idx`、`s_idx`、`gf`、`gs`。**回傳的是快取中共用的同一個物件，不是副本**：不要就地修改它或它的陣列（之後的呼叫會拿到改過的配對），要用 `.pairing("within" \| "cross")` 或 `.subset(mask)` 產生新表（這兩者會複製陣列；`.pairing("same_task")` 回傳物件本身，`.info` 由所有衍生的表共用） | `Tx = v3.pair_table(13).pairing("cross")` |
| `pair_table_from(mask, c)` | 同上，但 mask 為 False 的 episode 視為不在 E | `v3.pair_table_from(ep.noise_seed.to_numpy() != 1, 13)` |
| `boot_weights()` | `{"init": (2000, 500), "task": (2000, 500)}` 抽中次數，欄 = 場景編號 g | `W = v3.boot_weights()["init"]` |
| `pair_values(score, T, tol=1e-6)` | (S, n_pairs) 的 h(score[f], score[s]) | `v = v3.pair_values(v3.oof("M4", 13), Tx)` |
| `boot_distribution(values, T, scheme="init")` | (B,) 或 (K, B)：每次重抽的加權配對平均（within：w_i；cross：w_i × w_j） | `bt = v3.boot_distribution(v.mean(0), Tx)` |
| `estimate(values_seeds, T)` | `comp.pairing.Est`（點估計、各重抽分布、各 seed）；`a - b` 就是同一組重抽上的差值 | `e = v3.estimate(v7, Tx) - v3.estimate(v4, Tx); e.ci()` |
| `scene_counts(c, mask=None)` | 每個場景的 task、fold、n_E、n_elig、n_F、n_S、all_elig | `v3.scene_counts(25).query("n_elig < 2")` |
| `scenes_B(c)` | B 的場景，另有 n_pairs、n_quad、n_ordered 三欄 | `v3.scenes_B(25).n_quad.sum()  # 1412` |
| `cross_pairs_A(c, mask=None, all_elig_only=False)` | (PairTable, donors_f, donors_s)：A 的配對與兩側 donor 數 | `TA, df, ds = v3.cross_pairs_A(25)` |
| `input_files()`、`score_path(group, c)`、`rq3_root()` | 路徑 | |

常數：`GROUPS = ("M4", "M6", "M7")`、`CUTOFFS = (13, 25)`、`SEEDS = (0, 1, 2)`、`TOL = 1e-6`。

**範例：同一組重抽上的 cross-scene 差值**（這正是 `A-25-cr-M7mM4` 的算法）：

```python
from comp import v3
Tx = v3.pair_table(25).pairing("cross")
e = v3.estimate(v3.pair_values(v3.oof("M7", 25), Tx), Tx) - v3.estimate(v3.pair_values(v3.oof("M4", 25), Tx), Tx)
e.point, e.ci("init", 0.95)        # -0.0545, (-0.0995, -0.0143)
```

**c = 1 的分數。** `call0()` 取的是 c = 13 那次訓練的模型。c = 25 那次的模型是另外訓練的，它們在第 0 次呼叫的分數並不相同：與 c = 13 的最大差在 M4、M6、M7 分別是 0.23、0.27、0.35，相關係數是 0.88、0.91、0.89，沒有任何一筆完全相同；15 個 (fold, seed) 中選中相同 grid 設定的有 7、6、5 個（`foundation/call0_check.csv`）。另外確認了兩點：c = 13 的逐次分數取 running max 後與 `score` 完全相同（差 0），而且 call 0 的分數都不大於 c = 13 的分數。

## 8. 偏離與說明

- **與團隊原始計畫的差異。**
  - 原始計畫的 within-scene 表把 c = 25 的 M6 寫成 63.2 points。官方表的值是 0.63149，進位應為 63.1；規格（PLAN_1223_V3）寫的是 0.631，與本項一致。
  - 原始計畫要求「若 noise seed 與 campaign 綁定，另限每場景共有的 0、2、3、4、5」，規格則無條件要求這個敏感度。本項確認兩者確實綁定，所以兩種寫法的結果相同。
  - 原始計畫的 2,890 + 1,760 不在規格中。本項以規則 O1 重現，並在驗收表標明來源是團隊估計。
- **驗收門檻。** 規格寫「超過進位誤差」，任務指示要求與官方表相差在 1e-9 以內。本項採用較嚴的 1e-9。
- **comp.pairing 的失敗不檢查 n_calls。** `comp.pairing` 與 `comp.pairs` 都只要求成功的那一次在 c 時仍在執行，沒有檢查失敗的 n_calls。規格的「合格」則兩者都要求。由於所有失敗都跑滿 50 次呼叫，兩種定義在本資料上完全相同。`cross_pairs_A` 另外用 assertion 確認每對的兩個成員都合格。
- **沒有做的事。** 沒有推論、沒有訓練、沒有寫入任何既有目錄。輸出只寫到 `$COMP_WORK/out/final_1223_v3/foundation/` 與 `$COMP_WORK/logs/v3_foundation*.log`。

## 9. 如何重跑

```bash
source <mirror>/complementarity/env.sh
CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_foundation.py     # 約 10 秒，CPU
# 本機：
bash complementarity/tools/fetch_v3.sh foundation
```
