# v3 Y3（分析 A）：檢查紀錄

**地位：探索性（exploratory）。** 規則：`docs/plan/PLAN_1223_V3.md` 第 5、7 節。程式：`complementarity/src/comp/v3_peer.py`、`complementarity/scripts/v3_a_tests.py`、`complementarity/scripts/v3_a_run.py`。全部只用 CPU（`CUDA_VISIBLE_DEVICES=""`），沒有推論、沒有訓練。下列每一項都可以在本目錄的檔案中查到。

## 1. 單元測試（`unit_tests.json`，只用合成分數）

五項全部通過；每一項也在一個「必須失敗」的輸入上確實失敗（`fails_on_bad_input = true`），所以不是不可能失敗的測試。

| 測試 | 預期值 | 結果 | 必須失敗的輸入 |
|---|---|---|---|
| (1) 分數在每個場景內恆定 | 每一對、每個 seed 的 R = 0（完全相等） | 137 對，最大 \|R\| = 0 | 每次執行各加 N(0,1) 雜訊：最大 \|R\| = 1 |
| (2) 所有分數相同 | Own = Peer = PeerIncl = 0.5 | 0.5 / 0.5 / 0.5 | 一個失敗的分數加 1e-3（大於容許值 1e-6） |
| (3) 兩個場景各一成一敗，分數 = 失敗標籤 | Own = 1、Peer = 0、PeerIncl = 0.5（推導寫在程式註解） | 2 對：1 / 0 / 0.5 | 分數改成成功標籤：Own = 0、Peer = 1 |
| (4) 暴力列舉 = 向量化 | 配對集合相同；Own、Peer、PeerIncl、donor 數、依 donor noise seed 拆開的 Peer 完全相等；加權平均（6 組重抽權重 × 6 組配對權重）差 ≤ 1e-12 | 5 組隨機資料（c = 1、25；容許值 0 與 1e-6；66–172 對）全部完全相等；加權平均最大差 2.7e-15 | 把本人留在 donor 裡的錯誤 Peer：與暴力列舉不同 |
| (5) 重抽權重 = `comp.pairing` 的 cross-scene 權重 | 第 b 次重抽的配對權重 = w_g × w_g′；分布與 `comp.pairing.boot_distribution` 相同 | 真實的第 7 次重抽、真實的 26,062 對結構：權重完全相同；init 與 task 兩種重抽的分布差 0；暴力迴圈差 2.2e-16 | 權重改成 w_g + w_g′：不同 |

測試 (5) 讀的是真實的重抽倍數與真實的配對結構，配對值是合成的；沒有讀任何真實分數。

## 2. 錨點（`anchors.csv`）

在 `comp.pairing` 完整的 cross-scene 配對上（尚未要求兩個場景各有兩次合格執行），Own 就是先前的 cross-scene AUROC。72 個數（c = 13、25；M4、M6、M7 與三個差值；點估計、lo95、hi95、配對數、場景數、任務數）與 `official_table.csv` 的 `A-13-cr-*`、`A-25-cr-*` 相比全部相符，最大差 9.5e-16（門檻 1e-9）。Own 也與 `comp.v3.pair_values` 逐對完全相等。

## 3. 其他交叉核對

- 母體：c = 1、13、25 的主母體與兩種變體（去掉 noise seed 1、只留所有 E 成員都合格的場景）的配對數與場景數，和 Y1 的 `foundation/population_A.csv` 全部相同（`timing.json` 的 `foundation_population_match`）。
- 每一對的 donor 數與 `comp.v3.cross_pairs_A` 給的完全相同（程式內 assert）。
- 實例（`example_two_scenes.csv`）的手算 Own、Peer、PeerIncl 與向量化的值完全相同（程式內 assert）。
- 用 `peer_by_pair.csv.gz` 直接平均，得到與 `contrasts.csv` 主母體相同的點估計（例如 c = 13 的 Own(M4) 0.6772、Peer(M4) 0.6433）。
- SAFE-LSTM 與 STAC-Single（`comparators_check.json`）：SAFE-LSTM 的測試折與 M4、M6、M7 六個分數檔的測試折逐筆相同（有查，不是假設）；兩者的逐次分數長度都等於 n_calls；時間規則同為第 0 到 c − 1 次呼叫的 running max；所有分數都是有限值。STAC-Single 在 c = 1 時（只有第 0 次呼叫）E 的所有 episode 都是 0，所以 c = 1 的 STAC-Single 列全是同分（0.5），沒有資訊。

## 4. 先小後大與時間（台北時間 2026-12-17）

| 步驟 | 開始 | 用時 |
|---|---|---|
| 單元測試 | 16:11 | 0.69 秒 |
| 小規模（KITCHEN_SCENE3 任務、測試折 0、training seed 0、100 次重抽，c = 13，45 對） | 16:14:37 | 逐對值 0.30 秒、估計 < 0.01 秒 |
| 全部（三個時點、所有母體、2,000 次重抽） | 16:14:45 | 11.3 秒 |
| 全部（加上「AUROC 水準相對 0.5」的方向欄位後重跑，數值不變） | 16:15:47 | 11.3 秒 |

因為全部只要十幾秒，沒有用 tmux。

## 5. 偏離與執行者的補充

- **區間**：主要區間是第 3 節的場景重抽（任務內重抽場景，cross-scene 配對權重 w_i × w_j）。`contrasts.csv` 另列 `task_lo95`、`task_hi95`（重抽任務），只供參考，不用於解讀。
- **方向欄位**：差值、R、K 以 0 為參考；Own、Peer、PeerIncl 等 AUROC 水準以 0.5 為參考（欄位 `ref`）。「接近 0」= 整個 95% CI 在 [−0.03, +0.03] 內（含端點），只對差值定義。
- **解讀表**：第 2 列沒有說是哪一個模型的 R，所以對 M4、M6、M7 各判一次；第 4 列用 c = 13 與 c = 25 的主母體、逐一排除任務、只留所有 E 成員都合格的場景，比較點估計的正負號。
- **c = 1**：分數是 `comp.v3.call0()`，也就是 c = 13 那一輪訓練的測試折模型在第 0 次呼叫的分數（Y1 的未決事項：c = 25 那一輪的模型給的第 0 次分數不同）。c = 1 的母體與 c = 13 相同。
- **不是事先寫定的敏感度**（任務要求、規格第 5 節沒有列）：依 donor 的 noise seed 拆開 Peer、場景等權與任務等權。在 `contrasts.csv` 的 `status` 標成 NOT pre-specified，不用於任何結論。
- **實例的選法**：c = 13 主母體在 PairTable 順序中的第一對，不依結果挑選。
- **既有分析是否已有同一估計量**：團隊計畫要求先查 `audit/results/pre/` 與 `audit/scripts/rep_decomp.py`。兩者估計的是執行前的預測器與場景分解，不是 Own / Peer，所以沒有可直接重用的數字。
- 這份 `checks.md` 是從本目錄的檔案手寫整理的，不由程式產生。

## 6. 驗證後的修正（台北時間 2026-12-17 16:43–16:50）

獨立驗證（`docs/experiments/05_audit/v3_a.md`）沒有發現計算錯誤，指出文件的三處文字問題（1 主要、2 次要）。修正：

- `v3_a_run.py` 新增 `cutoff_difference()`，輸出 `cutoff_difference.csv`：在兩個時點都屬於母體 A 的 15,466 對上，直接估計 Own、Peer、R、K 的時點差 c25 − c13（同一組 2,000 次重抽）。這一項是 NOT pre-specified（規格第 7 節要求有這個估計才能說效果隨時間改變），只作描述。R(M4) +0.0397 [+0.0206, +0.0599]、R(M6) +0.0260 [+0.0148, +0.0395]、R(M7) +0.0365 [+0.0219, +0.0537]、K −0.0032 [−0.0214, +0.0166]，與驗證者的獨立估計相同。
- 程式內 assert：共同配對在 c = 13 表中的 f_idx、s_idx、gf、gs、task、fold 與 c = 25 表逐對相同。
- 重跑（16:43:41–16:43:53，11.5 秒）後，`contrasts.csv`、`readings.csv`、`coverage.csv`、`example_two_scenes.csv`、`anchors.csv` 與修正前逐位元相同（`cmp`）；`peer_by_pair.csv.gz` 解壓後的 md5 相同，只有 gzip 檔頭時間不同；`timing.json`、`manifest.json` 是新一次執行的紀錄。
- 文件 `rq2_score_replacement.md`：結果第 2 點刪去「c = 25 時 R 較大」；結果第 3 點與第 6 節的「M7 沒有比 M4 更依賴當次執行」只限 c = 13；「接近 0」的句子限定在 c = 13 與 c = 25 的 R。新、舊文字列在該文件第 10 節。
