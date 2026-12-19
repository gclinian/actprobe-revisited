# V4 E2（ReAP，官方程式的改寫）的檢查（探索性）

- 由 `complementarity/scripts/v4_reap_eval.py` 產生；完成的 training seed：[0, 1, 2]。

| 檢查 | 結果 | 內容 |
|---|---|---|
| Test 場景不參與訓練、選模與 calibration | 通過 | 五折的 train、calibration、validation 切分檔都不含該折 test fold 的 episode 或場景；train、test 與 `rq3_data.make_split` 相同；calibration 只含成功的 episode，calibration 與 validation 都只來自 validation 場景、互不重疊。訓練時轉接程式與官方程式另有斷言（external_method.md 第 9.3 節），所有訓練都正常結束。 |
| 815 對都有分數 | 通過 | 815 對、151 個場景、10 個任務；有分數的配對 815；缺少 0 對 |
| M4、M7 的既有數字重現 | 通過 | 點估計與區間上下界最大差 1.11e-16（門檻 1e-9） |
| 選出的 checkpoint 與 validation 紀錄一致 | 是 | 每個 stage 的 best.pt 的 step 等於 validation bTWA 最高的那一步 |
| 外洩檢查（fold 0、seed 0，任務內置換標籤） | 已做 | 只作描述，見 table_e2.csv |

## 既有數字（M4、M7）

| id | 重算 | 正式結果表 | 最大差 |
|---|---|---|---|
| A-25-wi-M4 | 0.695706 [0.648792, 0.739821] | 0.695706 [0.648792, 0.739821] | 1.11e-16 |
| A-25-wi-M7 | 0.664213 [0.615887, 0.710309] | 0.664213 [0.615887, 0.710309] | 0 |
| A-25-wi-M7mM4 | -0.031493 [-0.077494, 0.012897] | -0.031493 [-0.077494, 0.012897] | 9.19e-17 |

## 每折的切分（episode 數；test 的 episode 與場景數都應為 0）

| fold | train | calibration | validation | test | 含 test 的列 |
|---|---|---|---|---|---|
| 0 | 1920 | 143 | 240 | 600 | 0 |
| 1 | 1920 | 165 | 240 | 600 | 0 |
| 2 | 1920 | 166 | 240 | 600 | 0 |
| 3 | 1920 | 149 | 240 | 600 | 0 |
| 4 | 1920 | 162 | 240 | 600 | 0 |
