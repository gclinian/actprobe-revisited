# 數字清單 B：RQ3、RQ4、結論、附錄 A 與 GF 數字的出處核對

- 寫成時間：2026-12-22 14:08（台北時間）
- 範圍：`docs/研究報告整理.md` 的 三.3（RQ3）、三.4（RQ4）、四（結論與限制）、附錄 A，以及組內交接檔第 4 節引用的 Gated Fusion（GF）數字。其餘段落由清單 A 負責。
- 檔案：
  - `ledger_B.csv`：每個數字一列（一個值連同它的 95% 區間算一列）。
  - `data/poster_rq3_rq4.csv`：海報 RQ3、RQ4 需要的未四捨五入數值與出處。
  - `docs/report/qb_numbers.tex`（與 `docs/poster/qb_numbers.tex` 逐位元相同）：新巨集，id 以 `QB-` 開頭。
  - 產生程式：`complementarity/scripts/rqb_report_numbers.py`（巨集與海報資料檔）、`complementarity/scripts/rqb_ledger.py`（清單）。

## 1. 做法

1. 每個數字先找機器可讀的結果表（csv 或 json）與存放未四捨五入值的列與欄。起點是整理稿文末的連結、既有巨集檔每個定義後的註解（寫著來源列），以及 `docs/experiments/**` 的說明。
2. 未四捨五入的值由 `rqb_ledger.py` 直接從結果表讀出，寫進 `unrounded` 欄。`rounded` 欄是巨集檔實際印出的文字（只四捨五入一次，half to even，規則與 `v3_numbers.tex` 相同），不是手打的。整理稿的值與巨集文字逐一比較；差值的正負號以整理稿的意思為準（例如「下降 14.9」比對 −14.9）。
3. 已有巨集印出完全相同的量時，直接用既有的 id；沒有的才在 `qb_numbers.tex` 新增。新巨集的註解寫明來源檔、列、欄、未四捨五入值與地位。
4. 不需要伺服器重算：本清單的每個數字都在已提交的結果表裡找得到未四捨五入值，所以沒有寫 `data/` 下的重算表，也沒有連線伺服器。
5. 查核：`rqb_report_numbers.py --check` 用第二條程式路徑（以欄位位置讀 csv、以正規表示式讀 json、`'%.1f'` 格式、改用其他檔案：M1、M2 用無影像那一輪的 `auroc_main.csv`，π₀.₅ 的計數用逐筆 episode 與場景表，替換後的水準用 `auroc_original + delta_point`，中位數用排序取中）重新推導全部 94 個巨集與 7 列海報資料，全部相同；並確認沒有任何 id 與其他 `docs/report/*_numbers.tex`（2,183 個 id）重複。另用一份測試文件（只 input `v3_numbers.tex` 與 `qb_numbers.tex`）印出全部 44 個 id 的每個欄位，編譯成功，沒有未定義的巨集。

## 2. 統計

| 結果 | 列數 |
|---|---:|
| 相符（數字與巨集文字一致） | 70 |
| 相符（定義或設計常數，不需巨集：「一半」＝中位數門檻、最近「五」個間隔、第 130 步、第 250 步） | 4 |
| 不一致 | 0 |
| 找不到出處 | 1 |
| 合計 | 75 |

第 四 節（結論與限制）沒有任何結果數字，所以清單裡沒有它的列；它的說法在第 4 節檢查。

## 3. 不一致與找不到出處的數字

**數值不一致：沒有。** 範圍內每個有出處的數字，從未四捨五入值四捨五入一次後都與整理稿相同。

**找不到出處（1 個）：**

| 列 | 整理稿 | 結果表 | 處理 |
|---|---|---|---|
| B16 | 三.3「例如兩次都移動了 40 公分」 | 沒有任何結果表有這個值；這是自編的例子 | 不進報告與海報；若要保留，改寫成明確的假想例，且不寫具體數值 |

**交接檔 GF 數字的母體：** 「最佳 epoch 中位數 8 / 2 / 3（從 1 起算）、執行 epoch 數中位數 18 / 12 / 13」指的是 **45 個入選模型**（每組 15 個，`selected.csv`），不是全部 180 次真實標籤訓練。180 次的中位數則是最佳 epoch 11 / 2 / 2（從 1 起算）、執行 epoch 數 21 / 12 / 12。「真實標籤的訓練全部提早停止」對 180 次都成立：每次都滿足 `epochs_run = best_epoch + 1 + 10`（patience 10），最多跑了 51 個 epoch，上限是 100。報告引用時要寫明是入選模型（`QB-GF-SEL-…`），並用 `\V{QB-GF-TRUE-NSTOPPED}` of `\V{QB-GF-TRUE-NFITS}` 寫「全部停止」。

**不是數字、但與結果表不符的用詞：**

1. 三.4 說 M4 讀取「目前步數」。實際輸入是規劃（呼叫）序號 ÷ 50，不是環境步數（`docs/experiments/03_rq3/results.md`「共用輸入」）。附錄 A 的「目前的規劃次數」才正確。英文寫 "the call index"。
2. 三.3 稱移動量分析為「探索性分析」。它的地位是「事後提出、僅描述」（not pre-specified; proposed after the v3 results were seen; descriptive），比「探索性」更弱。

## 4. 整理稿說得比結果表或判讀規則更多的地方

| # | 整理稿原句 | 問題 | 建議英文寫法 | 建議中文寫法 |
|---|---|---|---|---|
| 1 | 三.3「為了檢查…我們在執行中段做了以下探索性分析。」 | 地位應為事後、僅描述 | "This analysis was not pre-specified; we proposed it after the v3 results were seen, and it is descriptive only." | 「這項分析並未事先指定，是看過 v3 結果後才提出的，只作描述。」 |
| 2 | 三.3 表中把 64.7 加粗，並寫「但只看最近五個規劃間隔的移動量，也能得到 64.7 分。」 | 加粗與「也能」暗示近期移動量不輸或勝過 ActProbe；兩者的差沒有算區間（main.tex："We computed no interval for these differences"） | "On the same 408 pairs, minus the motion over the last five call intervals reaches \Vci{PG-b-c25-MOTIONL5-NEAR} and ActProbe \Vci{PG-b-c25-ACTPROBE-NEAR}; we computed no interval for their difference." | 「在同樣的 408 對上，最近五個規劃間隔的移動量（動得越少風險越高）為 64.7，ActProbe 為 59.1；兩者的差沒有計算區間。」表中不加粗任何一列。 |
| 3 | 三.4「即使聚焦在手臂總路程相近、可能更需要影像協助的嘗試…」 | 「更需要影像協助」沒有證據；這一列是事後描述，與上兩列地位不同 | "On the 408 progress-matched pairs (post hoc, descriptive), M7 − M4 is \Vci{PG-b-c25-NEAR-M7mM4}, which cannot be distinguished from zero." | 「在總路程相近的 408 對上（事後、僅描述），M7 − M4 為 −2.5，95% 區間 [−9.6, +4.2]，與 0 無法區分。」 |
| 4 | 三.4「這個落差說明 M7 會受畫面影響。」 | 只在中段成立；前期（第 130 步）替換的變化與 0 無法區分 | "At mid-episode, swapping M7's later frames changes its AUROC by \Vci{N-G-swap-25}; in the first quarter the change, \Vci{N-G-swap-13}, cannot be distinguished from zero. Sensitivity to frames is not a predictive gain." | 「在執行中段，替換 M7 後續畫面使 AUROC 變化 −11.8 [−16.3, −7.3]；前期的變化 −2.1 [−5.3, +1.2] 與 0 無法區分。對畫面敏感不等於預測變好。」 |
| 5 | 三.4「到了中段，M7 明顯低於 M4。」 | 「明顯」超出判讀用詞；127 對、9 個任務 | "At 250 steps, M7 − M4 is \Vci{N-F-50-M7mM4}, below zero (exploratory; \Vnp{N-F-50-M7mM4} pairs from \Vnt{N-F-50-M7mM4} tasks)." | 「第 250 步時 M7 − M4 為 −11.0 [−19.2, −2.3]，低於 0（探索性；127 對，來自 9 個任務）。」 |
| 6 | 三.4「這項結果只能提供初步的跨模型支持。」 | 既有判讀只允許「沒有看到矛盾」 | "With intervals much wider than SmolVLA's, this means only that no contradiction was seen." | 「區間比 SmolVLA 寬得多，這只表示沒有看到互相矛盾的結果。」 |
| 7 | 三.4 π₀.₅ 第 130 步「分數差為正，但區間包含 0」 | 沒說出 π₀.₅ 的兩個監控器在第 130 步都接近隨機（M4 47.9 [41.2, 54.2]，M7 51.5 [46.2, 57.2]），差值是兩個接近隨機的模型相減 | "At 130 steps both π0.5 monitors are near chance (M4 \Vci{P2:F-26-M4}, M7 \Vci{P2:F-26-M7}); their difference \Vci{N-F-26-M7mM4} cannot be distinguished from zero." | 「第 130 步時 π₀.₅ 的 M4、M7 都接近隨機（47.9、51.5），兩者的差 +3.6 [−4.8, +12.0] 與 0 無法區分。」 |
| 8 | 四「影像能辨認物體是否抬高，替換畫面也會影響 M7 的判斷。」 | 辨認抬高的是影像特徵上的分類器，不是偵測器；非線性的手臂狀態分類器也接近；替換只在中段有影響 | "A classifier on the image features detects whether an object is lifted, but a non-linear classifier on proprioception comes close; swapping frames changes M7's ranking at mid-episode only." | 「影像特徵上的分類器能辨認物體是否抬高，但非線性的手臂狀態分類器也接近；替換畫面只在執行中段改變 M7 的排序。」 |
| 9 | 四「兩個控制模型的實驗都未顯示直接加入影像能穩定改善最終成敗預測。」 | 本身可接受；但若結論帶入 GF，必須同時寫三個數字，且 GF 只做了 SmolVLA、第 250 步 | 若提 GF："In an exploratory supplement added after the freeze, a gated monitor that updates the image is above one that repeats the first image (\Vci{GF-C1-TRUE}; permuted labels \Vci{GF-C1-PERM}) but cannot be distinguished from the same monitor without images (\Vci{GF-C2-TRUE})." | 「凍結後追加的探索性實驗中，更新畫面的門控模型高於重複起始畫面的版本（+4.8 [+0.4, +8.7]；打亂標籤時 +4.5 [−0.3, +9.3]），但與不看影像的版本無法區分（−3.3 [−7.3, +0.6]）。」 |
| 10 | 交接檔 §4「雖通過舊規則，證據仍有限。」 | 「舊規則」容易被讀成過時的規則；實際是事先寫定的對照規則，且只用一組置換 | "The permuted-label control holds by the rule fixed in advance, but with a single permutation set it carries limited weight." | 「依事先寫定的規則，打亂標籤的對照通過；但只有一組置換，分量有限。」 |

在報告裡，上表的數字一律用巨集（`\Vci{…}`）印出，中文欄的數字只是為了閱讀方便。

## 5. 改寫時不能丟掉的限定語與地位標記

- **RQ3 全部數字（`PG-b-c25-…`）**：事後提出、僅描述。NEAR 只保留 815 對中的 408 對，任務比例改變，全體數字不能直接套用。「動得少」常常就是失敗本身，依移動量配對也拿掉了一部分真正的失敗訊號；這些數字是線索，不是證明。中位數門檻只在原始樣本上算一次，區間只描述這個固定子集。近期移動量與偵測器之間的差沒有區間。
- **M4 / M7 的水準與 M7 − M4（`N-A-…`）**：探索性，在第二階段的附錄（addendum）中、看到這些數字之前寫定；用同一批 rollout，不是獨立驗證。差值的用詞是「與 0 無法區分」，不能寫「相同」或「沒有效果」。三.4 表的第三列（NEAR）是事後描述，地位與前兩列不同，表註要寫出來。
- **七種輸入組合（附錄 A）**：只有第 130 步的 M7 − M6（ΔVision）是預先登記的主要比較，結論「增益有限（小於 δ）」只適用於預先登記的 LSTM 與前期。其他水準是次要描述，個別名次不代表差異成立；有影像的 LSTM 在 1–2 個 epoch 後就不再改善。
- **物體抬高**：預先登記的 gate 是 pooled AUROC ≥ 80（實測 `\Vci{QB-LIFT-IMG-POOLED}`）；分層的 96.4 與 gate 一起報告。95.7 是看過獨立查核後才加的探索性分析，分類器類型不同（HistGradientBoosting 對線性）。影像在分層內只多 `\Vci{QB-LIFT-IMGmPROPTC-STRAT}`。標籤是「任一被追蹤物體高於靜止高度 2 cm」，倒下或放到高處的物體也算；這是對物體狀態的辨識，不是成敗預測。
- **畫面替換（`N-G-swap-25`、`QB-SWAP-…`）**：預先登記的次要分析。只在中段顯示 M7 用到當下畫面，前期與 0 無法區分。20 次替換共用同一批模型與配對，「20 次全部下降」不是獨立證據。替換會造成動作與畫面不一致，不能當成影像的增益，也還不能區分成敗線索與跨模態不一致。
- **π₀.₅（`N-F-…`、`QB-PI05-…`）**：監控器用 π₀.₅ 自己的 rollout 重新訓練，以環境步數對齊；沒有測試把偵測器直接套到新模型。打亂標籤的對照只在第 130 步做。第 250 步的 127 對只來自 9 個任務。「重現」只表示沒有看到矛盾。
- **GF（`GF-…`、`QB-GF-…`）**：「凍結後追加的探索性補充實驗」。+4.8（C1）一定與 −3.3（C2）及打亂標籤的 +4.5 一起出現；不從真實標籤值扣掉置換值；只有一組置換；只有 SmolVLA、第 250 步。不可寫「門控勝過其他架構」或關於影像一般價值的說法。epoch 數是訓練過程的描述，不用於任何判讀；中位數指 45 個入選模型。
- **禁用說法**：「影像沒有用」「影像不會幫助」（一般化）、「模型理解任務」「gating 比…好」「架構不是原因」；信賴區間包含 0 時不能寫「相等」「一樣」「沒有效果」。

## 6. 巨集對照

報告與海報在 `\input{v3_numbers}` 之後加 `\input{qb_numbers}`（其他既有巨集檔照舊）。`ledger_B.csv` 的 `macro_id`、`macro_file` 欄列出每個數字該用的巨集；摘要如下。

| 用途 | 巨集 |
|---|---|
| RQ3 表（815 對／408 對） | 既有 `v3_progress_numbers.tex`：`PG-b-c25-{MOTION,MOTIONL5,ACTPROBE,SAFE}-{ALL,NEAR}`、`PG-b-c25-ACTPROBE-NEARmALL`、`PG-b-c25-{ALL,NEAR}-NPAIRS`、`PG-b-c25-NEAR-NSCENES` |
| RQ4 M4 / M7 表 | 既有 `v3_numbers.tex`：`N-A-{13,25}-wi-{M4,M7,M7mM4}`；NEAR 列用 `PG-b-c25-{M4,M7}-NEAR`、`PG-b-c25-NEAR-M7mM4` |
| 物體抬高 | 新：`QB-LIFT-IMG-POOLED`、`QB-LIFT-IMG-STRAT`、`QB-LIFT-PROPLIN-STRAT`、`QB-LIFT-PROPTC-STRAT`、`QB-LIFT-IMGmPROPTC-STRAT`、`QB-LIFT-CM`、`QB-LIFT-NSTRATA`、`QB-LIFT-NSTRATA-USED`、`QB-LIFT-NCALLS-USED`、`QB-LIFT-NPOS-USED` |
| 畫面替換 | 既有 `N-G-swap-25`、`N-G-swap-13`、`N-A-25-wi-M7`；新 `QB-SWAP-C25-SWAPPED`、`QB-SWAP-NREPEATS`、`QB-SWAP-C25-NDOWN` |
| π₀.₅ | 既有 `N-F-{26,50}-M7mM4`（配對數用 `\Vnp`）、`P2:F-26-{M4,M7}`；新 `QB-PI05-NEPISODES`、`QB-PI05-NSCENES`、`QB-PI05-NREP`、`QB-PI05-NTASKS`、`QB-PI05-REPLAN` |
| 附錄 A | M1、M2、M3、M5 新：`QB-SEVEN-{M1,M2,M3,M5}-C{13,25}`；M4、M6、M7 既有：`N-A-{13,25}-wi-{M4,M6,M7}`；新 `QB-SEVEN-NGROUPS`、`QB-SEVEN-NSEEDS` |
| GF | 既有 `gf_numbers.tex`：`GF-TRUE-{GF4,GF6,GF7}`、`GF-C1-TRUE`、`GF-C2-TRUE`、`GF-C1-PERM`；新 `QB-GF-SEL-{GF4,GF6,GF7}-{BESTEP1,EPRUN}-MED`、`QB-GF-TRUE-{GF4,GF6,GF7}-{BESTEP1,EPRUN}-MED`、`QB-GF-TRUE-NFITS`、`QB-GF-TRUE-NSTOPPED`、`QB-GF-TRUE-EPRUN-MAX`、`QB-GF-SEL-N` |

第 130、250 步與「最近五個間隔」是設計常數，照 `main.tex` 的寫法直接寫在文字裡。

## 7. 海報資料檔

`data/poster_rq3_rq4.csv` 共 7 列，全部是未四捨五入值（AUROC 0–1 尺度），附配對數、場景數、任務數、地位、判讀、對應巨集與來源列：

- RQ3（408 對、110 個場景、10 個任務）：總路程、最近五個間隔的移動量、ActProbe 三個水準與 95% 區間。判讀欄寫明「隨機 = 0.5；三者之間的差沒有區間」。
- RQ4（815 對、151 個場景、10 個任務）：中段 M7 − M4、GF7 − GF4、GF7 − GF6，以及 GF7 − GF6 的打亂標籤對照列（海報若畫 GF7 − GF6，這一列與 GF7 − GF4 必須一起出現）。

`--check` 會確認每一列與報告巨集印出的文字一致。

## 8. 重建指令

```bash
python3 -B complementarity/scripts/rqb_report_numbers.py           # qb_numbers.tex（兩份）與海報資料檔
python3 -B complementarity/scripts/rqb_report_numbers.py --check
python3 -B complementarity/scripts/rqb_ledger.py                   # ledger_B.csv（需先有 qb_numbers.tex）
python3 -B complementarity/scripts/rqb_ledger.py --check
```

只用本機的 python3 標準函式庫，不需要伺服器。
