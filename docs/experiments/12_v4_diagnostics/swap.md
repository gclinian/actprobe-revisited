# V4 診斷 S：Visual Swap 的配對分解

## 0. 狀態

- **事後（post hoc）的探索性分析。** 這個分解在看過 V3 與 V4 的結果之後才提出，依據是組內 2026-12-20 的補充文件。計畫寫在 [`PLAN_1223_V4_DIAG.md`](../../plan/PLAN_1223_V4_DIAG.md) 第 2 節（commit `a829862`，早於本文件的任何數字）。
- V3 的正式結果不變：A 與 C 的正式區間與讀法仍以 [`main_table.csv`](../../../audit/results/final_1223_v3/main_table.csv) 的 `B-c25-D`、`B-c25-LOWMIS-D` 為準。V4 的判定也不變：G(Hybrid)、I、Δ7 仍暫不判定。
- 這張表還沒有經過組員的人工核對（見第 5 節）。
- 寫定時間：2026-12-20 15:50（台北時間）。

## 1. 資料與定義

- 資料：[`audit/results/final_1223_v3/B/swap_by_pair.csv`](../../../audit/results/final_1223_v3/B/swap_by_pair.csv)，c = 25（Mid），M7，510 對接收者配對、73 個場景、9 個任務。每一列的 `matched`、`reversed` 已先對該對的四次執行組合（four-run combination）平均，再對 3 個 training seed 平均。
- 每一對的 D = Matched − Reversed。每一對等權。
- 「保留的配對」= `n_combos_low_mismatch > 0` 的配對，也就是 V3 低錯配分析留下來的接收者配對。

| 列 | 接收者配對 | 替代影像組合 |
|---|---|---|
| A | 全部 510 對 | 全部合格組合 |
| B | 保留的配對 | 全部合格組合 |
| C | 保留的配對 | 只用低錯配組合 |
| 被排除 | 其餘的配對（510 − B） | 全部合格組合 |

重抽有兩種，三組（A、B、C 或被排除組）在同一次重抽共用同一組權重，每次各自重算分母：

1. 補充文件的重抽：seed 20261217，只在這 73 個場景內、各任務內以場景為單位重抽 2,000 次。B − A、C − B 的區間以這個為主，因為補充文件與計畫第 2 節用的是它。
2. 本專案正式的重抽（靈敏度，只列出）：`comp.pairs.boot_weights()`（seed 20261118），在各任務的全部場景內重抽 2,000 次；場景對應方式與 `comp.v3_swap.boot_weighted` 一致（權重矩陣的欄 = 場景編號 g）。

區間都是 95% percentile。

## 2. 結果

數字是 AUROC × 100（points），由未進位的值進位一次。

| id | 量 | 配對 / 場景 | 組合數 | points | 補充文件的重抽 | 正式重抽（靈敏度） |
|---|---|---|---|---|---|---|
| `VD-SWAP-A` | A：全部配對、全部組合 | 510 / 73 | 1,412 | +22.6 | [+12.5, +31.9] | [+12.3, +32.7] |
| `VD-SWAP-B` | B：保留的配對、全部組合 | 327 / 56 | 908 | +11.0 | [−0.7, +21.5] | [−1.9, +22.1] |
| `VD-SWAP-C` | C：保留的配對、低錯配組合 | 327 / 56 | 706 | +9.3 | [−2.3, +20.1] | [−3.5, +20.5] |
| `VD-SWAP-EXCL` | 被排除的配對、全部組合（描述） | 183 / 41 | 504 | +43.4 | [+30.7, +55.0] | [+29.9, +56.0] |
| `VD-SWAP-B-A` | B − A | 327 vs 510 | | −11.6 | [−18.6, −5.7] | [−19.6, −4.9] |
| `VD-SWAP-C-B` | C − B | 327 vs 327 | | −1.7 | [−4.3, +0.6] | [−4.5, +0.8] |
| `VD-SWAP-C-A` | C − A | 327 vs 510 | | −13.4 | [−20.6, −6.9] | [−21.7, −6.0] |

- 來源：[`audit/results/final_1223_v4/diagnostics/swap_decomposition.csv`](../../../audit/results/final_1223_v4/diagnostics/swap_decomposition.csv)（0–1 尺度、完整精度）。
- A 與 C 的正式讀法（V3）：A 高於 0；C 與 0 無法區分。正式重抽欄的 A、C 區間就是 V3 的正式區間（差 < 1e-15）。
- 兩種重抽下，B − A 的區間都不含 0（低於 0）；C − B 的區間都含 0（與 0 無法區分）。這兩個差值是本次事後提出的量，讀法只是描述。

### 2.1 逐一剔除任務（leave-one-task-out，只算點估計）

剔除任一個任務後：B − A 在 −13.6 到 −8.4 之間，C − B 在 −3.0 到 −0.6 之間，C − A 在 −16.7 到 −9.1 之間。逐列數字在 [`swap/loto.csv`](../../../audit/results/final_1223_v4/diagnostics/swap/loto.csv)。

### 2.2 各任務的保留與被排除配對（描述）

逐任務的配對數、場景數與 D 在 [`swap/by_task.csv`](../../../audit/results/final_1223_v4/diagnostics/swap/by_task.csv)。被排除的 183 對分布在 8 個任務（41 個場景）；`STUDY_SCENE1` 的 6 對全部保留。在有被排除配對的 8 個任務中，被排除配對的 D 有 5 個任務大於同任務保留配對的 D、2 個任務較小（`KITCHEN_SCENE6`、`LIVING_ROOM_SCENE6`）、1 個任務兩者都是 0（`KITCHEN_SCENE3`）。較大的例子如 `KITCHEN_SCENE8`（保留 71 對 −12.7；被排除 7 對 +47.6）與 `LIVING_ROOM_SCENE2` 的 alphabet soup / tomato sauce（保留 52 對 −10.5；被排除 33 對 +63.4）。`KITCHEN_SCENE3` 的 16 對 D 全是 0。所以被排除組的 +43.4 不是每個任務都一樣的模式。這些是逐任務的描述，配對數少的任務沒有區間。

## 3. 核對

全部記錄在 [`swap/checks.json`](../../../audit/results/final_1223_v4/diagnostics/swap/checks.json)。

1. **補充文件附錄的程式原樣執行。** 程式存為 [`v4_diag_swap_handoff.py`](../../../complementarity/scripts/v4_diag_swap_handoff.py)（只加了說明來源的檔頭註解；程式本體與補充文件逐字一致），在 server A 以 `audit/results/final_1223_v3/B/swap_by_pair.csv` 為參數執行，輸出原樣存於 [`swap/handoff_output.txt`](../../../audit/results/final_1223_v4/diagnostics/swap/handoff_output.txt)。
2. **獨立程式。** [`v4_diag_swap.py`](../../../complementarity/scripts/v4_diag_swap.py) 用 pandas、以逐對權重計算，不共用上面的程式碼；為了重現同一組重抽，它依同樣的順序呼叫同一個亂數產生器（任務依字串排序；任務內的場景依場景編號的「字串」排序，因為補充文件的程式把 g 當文字讀入並排序）。
   - 點估計：補充文件的程式只印到小數第三位（points），六個量在這個精度下全部一致。所以「完全一致」只能核對到印出的精度。另外以「先對場景加總」的算法重算 A、B、C，與逐對算法的差 < 1e-16。
   - 區間：十二個端點到小數第三位都一致（要求是第二位）。
3. **補充文件的數字。** A +22.61、B +11.00、C +9.26、被排除 +43.37、B − A = −11.61 [−18.56, −5.66]、C − B = −1.74 [−4.34, +0.64]、510 對 / 73 場景、327 對 / 56 場景：全部重現，沒有差異。
4. **V3 正式結果。** A 重現 `B-c25-D` 的點估計（差 2.8e-17，浮點誤差），C 重現 `B-c25-LOWMIS-D`（差 1.4e-17）；配對數與場景數也一致。V3 的做法是每個 training seed 各算一次等權配對平均，再對 3 個 seed 平均（`comp.v3.estimate`）；逐對檔的值已是 seed 平均，兩者是同一個線性統計量，所以權重沒有差別。用正式重抽算出的 A、C 區間與 V3 的正式區間相差 < 2e-16。
5. 場景編號 g 對應 `comp.pairs.cells()` 的 (task, init)，510 對全部對上。兩種重抽都沒有分母為 0 的重抽。

## 4. 可以寫與不能寫的

核對通過，而且兩種重抽下 B − A 的區間都不含 0、C − B 的區間都含 0，所以計畫第 2 節的句子有數字支持，可以寫：

> 按這個分解順序，差值主要在篩選接收者配對時縮小；把整段降幅歸因於動作與影像更一致，會忽略樣本組成的改變。

寫的時候要同時標明：這是事後的探索性分析；A、C 的區間與讀法仍以 V3 為準。

不能寫的：

- **這不是因果分解。** 先換配對、再換組合只是一種順序；換個順序（先限制組合）在被排除的配對上無法計算，所以沒有對稱的分解。
- **被排除的配對沒有低錯配版本。** 無法推算這 183 對如果有匹配良好的替代影像，D 會是多少。被排除組的 +43.4 只是描述。
- **接收者配對的篩選本身與資料有關。** 是否保留由錯配距離的中位數決定，錯配距離來自同一批執行；保留與被排除的配對在任務與場景上的組成也不同（第 2.2 節）。
- 「模型是否辨認具體失敗」仍暫不判定。Visual Swap 能顯示模型會受影像影響，尚無法分辨結局線索與跨模態錯配。
- 不能把 B − A 或 C − B 當作影像的貢獻，也不改動 V4 的任何判定。

## 5. 限制與待辦

- 全部是事後的探索性分析，數字與 V3、V4 的正式數字分開列。
- 補充文件的重抽只在 73 個 swap 場景內抽；正式重抽在各任務的全部場景內抽。兩者的區間略有不同，結論的方向一致；正式的 A、C 區間仍以 V3 為準。
- 逐一剔除任務只算點估計，沒有區間。
- **組員的人工核對尚未完成。** 補充文件要求另一位組員獨立核對這張表；本文件的程式核對（第 3 節）不取代那一步。

## 6. 重跑

在 server 上，repository 根目錄（mirror）：

```bash
source complementarity/env.sh
O=$COMP_WORK/out/final_1223_v4/diagnostics; mkdir -p $O/swap
nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_swap_handoff.py \
  audit/results/final_1223_v3/B/swap_by_pair.csv > $O/swap/handoff_output.txt
nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_swap.py   # 讀 handoff_output.txt 做核對
```

本機：`bash complementarity/tools/fetch_v4.sh diagnostics`。結果由 commit `553f2bc` 的程式產生（[`swap/manifest.json`](../../../audit/results/final_1223_v4/diagnostics/swap/manifest.json) 記錄 commit 與輸入檔的 sha256）。不需要 GPU；兩支程式在 server A 上各幾秒。
