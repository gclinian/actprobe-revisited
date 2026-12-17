# v3 海報對照表（Y6，`docs/poster/poster.tex`）

**地位：探索性（exploratory）。** 本頁說明第三階段海報（`docs/poster.pdf`，A0 直式一頁；預覽 `docs/poster_preview.png`，36 dpi）由第二階段版本（commit `7d653bc` 的 `docs/poster/poster.tex`）改寫成什麼樣子：每個舊區塊的去向、刪掉的內容、海報上每個直接寫出的數字（literal）與來源，以及用到的 macro id。海報沒有新增任何分析。

建置：在暫存目錄以 tectonic 編譯（`complementarity/local/tex/build_docs.sh` 的同一個指令與 `TECTONIC_CACHE_DIR`），pdftoppm 50 dpi 全頁、110 dpi 各區塊裁切逐一檢查：沒有文字溢出方框、沒有文字壓到圖、三位作者的中文名字都在。完成時間 2026-12-17 19:28（台北，`TZ=Asia/Taipei date`）。

## 1. 版面與視覺

- 保留：A0 直式、tcolorbox poster library（6 欄 × 48 列、間距 9 mm）、顏色（ink、accent、accentsoft、warm、good、muted、rule）、字型（TeX Gyre Heros、Cursor、作者名用 Noto Sans CJK TC 子集 `\cjk`）、`\stat` 與 `\verdict`（橘色結論標籤）、`sec`／`newsec`／`sub`／`plain` 樣式。內文 23 pt、圖說與表格 22 pt，沒有小於舊版。
- 新增：`\status{…}`（灰色標籤，標「exploratory」）、`warnbox`（B 的「機制暫不判定」框）、`\figcap`（圖說，22 pt，muted 色）。
- 數字：`\input{v3_numbers}` 放在 `\ci` 定義之後。數學模式中的數字、正負號與小數點改用 Heros（`\setmathfont{texgyreheros-regular.otf}[range=…]`），與內文同字型。`\stat` 的大字需要粗體，所以另定義 `\Vt{id}`：先展開 `\V{id}`，去掉 macro 輸出中的 `$`，把開頭的 `-` 換成減號。數值本身仍完全由 `v3_numbers.tex` 給出，沒有重打。
- 格線（列號）：標題 1–4；「The question」5–8；RQ1（欄 1–3）與 RQ2（欄 4–6）9 起 16.5 列；RQ3 全寬 14 列（面積約為 RQ1 的兩倍）；「Reading A and B together」全寬 4.5 列；底部三格（Status and limits、Also in this project、Recommendations + code）各 2 欄、5 列。

## 2. 舊區塊的去向

| 舊版（7d653bc） | 新版 |
|---|---|
| 標題 "Revisiting ActProbe…" | 新標題與副標；作者三個中文名、課程行不變 |
| 五個 stat tiles（84–97 %、≤ 3.6 pts、+9.2 → −0.0、≈ half、+1.2 / +1.9） | +9.2 → −0.0 移到 RQ1 的 `\stat`；≤ 3.6、84–97 % 的意思併入「Also in this project」的 lookup table 一行（84–97 % 刪去）；≈ half（46–59 %）移到 RQ2 第一點；+1.2 / +1.9 刪去（改用 macro 給 ΔFusion、ΔVision 的完整區間） |
| 1 Problem（fig15 示意圖、三點） | 改成「The question」條：三個來源（task、initial scene、this run）、replicated scenes 一句與計數、要解釋的觀察（兩個 `\stat`）。fig15 試排後因空間不足未使用 |
| 2 Audit（fig2、lookup 69–83、first call 65–98 %、3 of 9） | 縮成「Also in this project」兩行（ActProbe 重現、lookup table）；fig2 與「3 of 9 cells」刪去 |
| 3 SAFE + alarms（表、9.0 / 1.0、警報） | SAFE 的部分由 RQ1（v3 S 的 macro）取代；舊表與警報、timer 的三點刪去 |
| 4 Replicated scenes（fig18、70.9 → 60.7、0.48、0.1 mm） | 70.9 → 60.7 移到 RQ2 第一點（60.7 改由 `\V{P2:G-stac-13}` 印出）；fig18、0.48、0.1 mm、15,500 rollouts 刪去 |
| 5 LEVELS（表、三點） | 「Also in this project」一行：more even and slightly better；not established above the training-free score |
| 6 WAM（表、F8 圖、四點） | 「Also in this project」一行：re-planned every 8 steps、70.2 vs 69.9、shipped detector does not transfer |
| 7 Complementarity（fig_deltas、ΔFusion、ΔVision、shuffled、swap、latency） | ΔFusion、38.6 % 移到 RQ2；ΔVision、random swap 移到 RQ3（macro）；38.6 % 連同 29.4 % 對照與「errors positively correlated」一起保留；shuffled-label −1.8、latency、φ 數值刪去；fig_deltas 由 fig_v3_visual (a) 取代 |
| 8 Exploratory follow-up（fig_p2_pairing_poster、first image、continued vision、ΔUpdate、π0.5、path length） | M7 − M4 自然輸入移到 RQ3（macro）；π0.5 一點（macro 的配對數、「5 of 6」）；ΔUpdate 只在 Status 中寫「not judged as a control failed」；first image 的各配對、path length、59.6 刪去 |
| Recommendations（四項） | 改為與新報告結論（`docs/report/main.tex` 的 Recommendations for evaluations）一致的三項：(1) task-prior baseline（per-task lookup table）與 same-task metric；(2) 能產生 rollout 時複製初始狀態並報告 within-scene 部分；(3) 加模態時與只在第一步看到它的同一模型比較，並把自然輸入的增益與任何 swap 敏感度並列，附 mismatch check。舊版的 shuffled-label control 一項不再列出 |
| Code and limits | 拆成「Status and limits」（v3 的地位規則）與 Recommendations 末行的 code 連結；「Run with AI research agents under the authors' direction」保留在 Status |

新區塊：RQ1（fig_v3_safe）、RQ2 的 Analysis A（fig_v3_replacement）、RQ3（fig_v3_visual 與 B 的表）、Reading A and B together（四列表與「不同母體」一句）。

## 3. 直接寫出的數字（不是 macro）與來源

| 數字 | 位置 | 來源 |
|---|---|---|
| 2,750 runs、500 initial states、902 failures | The question | `audit/results/final_1223_v3/foundation/acceptance.csv` 第 2–4 列（E episodes、E failures、E initial states） |
| 5 or 6 each | The question | 同檔第 5–6 列（scenes with 5 / 6 E episodes，各 250） |
| × 100；50 = chance | The question | 單位說明 |
| +9.2 → −0.0 | RQ1 `\stat` | 7d653bc 海報 stat tile（ActProbe's lead over a training-free score: pooled → same task） |
| 3 splits | RQ1 | SAFE 的 split 數（`rq1_safe.md`） |
| 70.9、46–59 %、38.6 %、29.4 % | RQ2 | 7d653bc 海報第 4、7 節與 stat tile，原意不變（38.6 % 的單位是 pairs，附兩個 SAFE-LSTM seed 的 29.4 % 與「errors positively correlated」，同 7d653bc 海報第 7 節）；60.7 不再手打，改用 `\V{P2:G-stac-13}` |
| δ = 3 points | RQ2、RQ3、Status | 第一階段預先約定的門檻 |
| c = 13、25；calls 1 to c − 1 | RQ2、RQ3 | 定義（PLAN_1223_V3 第 3、6 節） |
| ≥ 2 failures and ≥ 2 successes | RQ3、A+B 表 | B 的母體定義（PLAN_1223_V3 第 6 節） |
| 5 of 6 differences（all intervals overlap） | RQ3 π0.5 | 7d653bc 海報第 8 節 |
| KITCHEN\_SCENE3、seed 0 | RQ2 圖說 | 示例的說明（`A/example_two_scenes.csv`，與圖中印的相同） |
| 0.9 points、65–98 %、69–83、≤ 3.6、4 of 5、8 steps、70.2、69.9 | Also in this project | 7d653bc 海報第 1、2 節、stat tile 與第 6 節 |
| 3 recommendations 的編號 | Recommendations | 新報告結論（main.tex 的 Recommendations for evaluations） |

圖中印出的數字屬於已查核的圖（`report_figs/values.json`），不在此列。

## 4. 用到的 macro id

`\stat`（經 `\Vt`）：N-A-25-wi-M7mM4、N-G-swap-25、S-UNS-POOL-MEAN、S-UNS-SAME-MEAN。

The question 的區間：`\Vlo`／`\Vhi` 的 N-A-25-wi-M7mM4、N-G-swap-25。

RQ1：S-SEEN-POOL-S0/S1/S2、S-SEEN-SAME-S0/S1/S2、S-UNS-POOL-S0/S1/S2、S-UNS-SAME-S0/S1/S2（`\Vnp`，配對數）；S-UNS-T5-SHARE-S1、S-UNS-SAME-LOTO-T5（`\V`）；S-UNS-SAME-MEAN、S-UNS-SAME-MEAN-TASKBOOT（`\Vci`）；S-STAC-RAW-UNS、S-STAC-PAPER-UNS、S-STAC-RMEAN-UNS（`\V`）。

RQ2：P2:G-stac-13（`\V`）；N-G-dfusion（`\Vci`）；A-c13-R-M4、A-c13-R-M6、A-c13-R-M7、A-c25-R-M4、A-c25-R-M6、A-c25-R-M7（`\V`）；A-c13-K、A-c25-K（`\Vci`）。

RQ3：N-A-13-wi-M7mM4、N-A-25-wi-M7mM4、N-G-dvision、N-G-swap-25、N-G-swap-13、B-c25-ORIG、B-c25-MATCH、B-c25-REV、B-c25-SHARED、B-c25-D、B-c25-LOWMIS-D、B-c25-MIS-A-DIFF、B-c25-MIS-P-DIFF、B-c13-D、B-c13-LOWMIS-D、B-c25-OmM（`\Vci`）；B-c25-D、B-c25-LOWMIS-D（`\Vnp`、`\Vns`）；B-c25-D-NPAIRS-POS/ZERO/NEG、P-PI05-MAXREP（`\V`）；N-F-26-M7mM4、N-F-50-M7mM4（`\Vnp`）。

沒有用 `\Vci` 印區間退化或範圍型的列（S-UNS-W-*、B-c*-M6-D、P2:C-25-*-bestepoch 都沒有使用）。

## 5. 措辭的檢查

- RQ1 只用允許的句子：「In this project's reproduction, the ranking of SAFE-LSTM and STAC-Single is sensitive to the pairing」；恆等式寫成會計恆等式、不是 task prior 的因果占比；task 5 一句附「The data cannot say why」；兩種區間分開寫（任務層級區間標 not pre-specified, descriptive）；註明不涉及 SAFE 的實機與警報時間結果；STAC-Single 的落差寫明 running-mean 版。
- RQ2：Own、Peer、R、K 的定義依規格；R 三個監控器在兩個時點都為正；第 1 列讀法只給 c = 13 的 M6；c = 25 用第 2 列讀法；「K is not a visual gain or loss」；c = 13 的 K 只描述，明寫不代表「M7 depends less on the run」；c = 25 的 K 寫「cannot be distinguished from zero」；positive R 不等於「the monitor sees the failure」。
- RQ3：「mechanism not judged」框與理由放在表與任何 D 值之前；圖說的 (d) 也先寫 mechanism not judged（圖本身在 c = 25 低錯配列旁印有同一句）；Matched／Reversed／Shared 標 †，寫明用真實結局、不能部署、沒有監控器達到這些 AUROC、不作因果說法；Original − Matched 寫「indistinguishable from zero」；逐對正負號標 not pre-specified；寫明 c = 25 是看過舊的 swap 結果後才選的；自然輸入的 M7 − M4 在兩個時點都「not established」；ΔVision 附 stricter reading「not judged」；π0.5 低檢定力、B 無法做。
- A 與 B 不相加減，寫在「Reading A and B together」。Status 寫明哪些預先約定、哪些探索性、v3 不是獨立驗證、只有模擬、RQ2 與 RQ3 只有一個 policy、標籤是最終結果。
- PDF metadata 只有 Creator = tectonic，沒有路徑、主機名或使用者名；`strings` 檢查 PDF 沒有本機路徑。

## 6. 查核後的修正（2026-12-17 19:35）

依 `docs/experiments/05_audit/v3_poster.md` 的意見修正：
- RQ2 的 60.7 改為 `\V{P2:G-stac-13}`（規則 4a）。
- Recommendations 改為新報告的三項（見第 2 節）。
- 38.6 % 一句：單位改為 pairs，加入兩個 SAFE-LSTM seed 的 29.4 % 與「errors positively correlated」（7d653bc 海報原句）。
- π0.5 一點加「all intervals overlap: no contradiction seen (low power)」。
- running-mean 值 S-STAC-RMEAN-UNS 標「not pre-specified, descriptive」。
- The question 的第二個 stat 寫成「change in M7 when its frames come from another run ... (pre-registered secondary)」；第一個 stat 標「(exploratory, phase-2 addendum)」。
- Status 加「Rows marked not pre-specified are descriptive and support no conclusion」。
- 版面：A+B 框 bottom 6 mm；RQ2 最後一點縮成一行（「R > 0 is not "the monitor sees the failure"」）以免溢出；Status 框 top 4 mm。92.7% 的百分號間距由 macro 產生，保持不變。

## 7. 第二輪查核後的潤飾（2026-12-17 19:54，主流程）

第二輪查核通過，留下 3 個小問題，都已處理；數字沒有改變。

- The question：「M7 is not above M4」改為「M7 is not established above M4」。
- RQ2 第一點：「in one scene」改為「within a scene,」（指的是同場景內的配對，不是某一個場景）。
- RQ2 的正式讀法：改為「after the replacement only M6 at c = 13 retains most of this cross-scene ordering」，補上「換掉分數之後」的條件，並維持三行以免區塊溢出。
- RQ1 區塊底部：verdict 前的間距由 2 mm 改為 1 mm。

沒有處理：RQ1、RQ2 的圖內文字在 A0 上約 14–16 pt，近看可讀但偏小。

## 8. 最後一輪檢查後的修正（2026-12-17 20:04，主流程）

依 `docs/experiments/05_audit/v3_y6_final.md` 的兩個小問題修正；數字沒有改變。這些修正之後沒有再請另一個 agent 複核；我自己重建並看過 RQ1、RQ2 兩個區塊。

- RQ2 第一點：改為「STAC-Single drops from 70.9 over all same-task pairs to 60.7 within a scene (first quarter)」。70.9 是全部同任務配對的值，不是同場景內的值；第 7 節的寫法把兩個數字都說成同場景內。
- RQ1 左邊的大數字說明：改為「ActProbe's mean lead over a training-free score, nine cells: pooled → same task, still running (earlier audit)」，與報告摘要的限定語一致。
- RQ1 第一點縮短（「of split 1's same-task pairs; without task 5, Δ is ...」），讓多出的一行說明不會使區塊溢出。
