# V4 E1：檢查紀錄（自動產生）

**地位：探索性（exploratory）。** 規則：`docs/plan/PLAN_1223_V4.md` 第 3.4 節。本檔由 `v4_eval.py` 產生。

| 代號 | 結果 | 內容 |
|---|---|---|
| C1 (i) | 通過 | CPU、λ = 0 與 `fit_lstm`：見 `c1_cpu.json` |
| C1 (ii) | 通過（逐位元） | test 分數最大絕對差 0；選出的設定 M4 lr0.001_wd0.0001 / 既有 lr0.001_wd0.0001，M7 lr0.001_wd0.0001 / 既有 lr0.001_wd0.0001；BCE 欄 = stored |
| C2 | 通過 | 單元測試 `unit_tests.json`；fits 中同一 (arm, labels, fold, seed) 的抽樣 sha1 唯一 = True；同一 (labels, fold, seed) 的 y_fit_sha 唯一 = True；各 arm 的初始權重相同 = True |
| C3 | 通過 | `c3.json`、`pair_pool.csv` |
| C4 | 見下 | (a) True，(b) False，(c) False，(d) M4 True、M7 False；診斷：not needed ((a) holds) |
| C5 | 通過 | 815 對、151 個場景、10 個任務；六個既有數字最大差 3.68e-16（門檻 1e-9） |

## C5 明細

| id | 重算 | 正式結果表 | 最大差 |
|---|---|---|---|
| A-25-wi-M4 | 0.695706 [0.648792, 0.739821] | 0.695706 [0.648792, 0.739821] | 1.1e-16 |
| A-25-wi-M6 | 0.631493 [0.587900, 0.676039] | 0.631493 [0.587900, 0.676039] | 1.1e-16 |
| A-25-wi-M7 | 0.664213 [0.615887, 0.710309] | 0.664213 [0.615887, 0.710309] | 0 |
| A-25-wi-M7mM4 | -0.031493 [-0.077494, 0.012897] | -0.031493 [-0.077494, 0.012897] | 9.2e-17 |
| A-25-wi-M7mM6 | 0.032720 [-0.011019, 0.074855] | 0.032720 [-0.011019, 0.074855] | 3.7e-16 |
| A-25-wi-M6mM4 | -0.064213 [-0.106276, -0.020676] | -0.064213 [-0.106276, -0.020676] | 2.4e-16 |

## 訓練

- 訓練次數：908；GPU 型號：{'NVIDIA GeForce RTX 3090': 908}
- 合計訓練時間（每次訓練的 train_time_s 加總）：114.8 分鐘
- SS-c 與 ST-c 實際跑過的 epoch 中，被標為無法重配的抽樣比例：0.0134
- 空的訓練配對池（Ranking 項為 0）的訓練次數：0

## 判讀（機械套用，詳見 readings.json）

```
{
 "conditions": {
  "a_M4_lo_not_above_0.5": true,
  "a_M7_lo_not_above_0.5": true,
  "a": true,
  "b_G_hybrid_perm_contains_0": false,
  "c_I_perm_contains_0": false,
  "d_M4_hyb_minus_bce0_perm_contains_0": true,
  "d_M7_hyb_minus_bce0_perm_contains_0": false
 },
 "interpretable": {
  "G_HYB": false,
  "I": false,
  "D4": true,
  "D7": false
 },
 "bernoulli_diagnosis": {},
 "diagnosis": "not needed ((a) holds)",
 "C4": {
  "a": true,
  "b": false,
  "c": false,
  "d4": true,
  "d7": false,
  "diagnosis": "not needed ((a) holds)"
 },
 "G_HYB_word": "cannot be distinguished",
 "step": "none: G(Hybrid) not judged, so I is not judged either; table not applied",
 "M6": {
  "HYB-M7mM6": "cannot be distinguished",
  "HYB-M6mM4": "lower"
 },
 "Delta_words": {
  "D4": "cannot be distinguished",
  "D6": "cannot be distinguished",
  "D7": "cannot be distinguished"
 },
 "I_word": "cannot be distinguished",
 "J_word": "cannot be distinguished",
 "bce_source": "stored"
}
```

## 單元測試（C2）

| 測試 | 通過 | 必須失敗的輸入確實失敗 |
|---|---|---|
| 1_ranknet_equal_log2 | True | True |
| 2_ranknet_direction | True | True |
| 3_padding_never_max | True | True |
| 4_pairs_valid | True | True |
| 5_chisq_scenes | True | True |
| 6_schedule_depends_only_on_fold_seed_epoch | True | - |
| 7a_repair_synthetic | True | - |
| 7b_repair_real | True | True |
| 8_ssc_nodrop_equals_hybrid | True | True |
| 9_labels | True | True |
