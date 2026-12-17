# 查核：v3 第 10 節補充分析放進報告附錄（措辭、規則與版面）

- 查核時間：2026-12-18 01:33 起（台北時間）。查核對象：commit `becf9ec`（報告改動在 `1fae13e`，文件在 `becf9ec`），對照起點 `9c1b141`。
- 角色：獨立查核者（pg_ver_exam）。只讀，除了本檔之外沒有改任何檔案。
- 依據：`docs/plan/PLAN_1223_V3.md` 第 10 節（含 10.2–10.6 的用詞與順序規則）、工作指示中的綁定措辭、`docs/experiments/10_final_v3/progress.md`、兩份查核紀錄 `v3_progress_bc.md`、`v3_progress_ad.md`、`report_map.md` 第 9 節、`progress_table.csv`、`complementarity/results/09_phase2_summary/official_table.csv`。

**結論：通過。** 沒有 blocker、沒有 major；6 個 minor（見第 7 節）。

## 1. 逐句對照（項目 1）

**(b) 進度相近配對。** 我由 `progress_table.csv` 的 `lo95`、`hi95`（0–1、不進位）自己重做 c = 25 的步驟 0–7：

| 分數 | NEAR 下界 / 上界 | 分類 | NEAR − ALL 上界 | NEAR3 | NEAR-L5 | 步驟 7 |
|---|---|---|---|---|---|---|
| −m_path（步驟 0） | 0.4734 / 0.6053 | 無法區分 → 步驟 0 不成立 | — | — | — | — |
| M4 | 0.5098 / 0.6202 | 高於 | −0.0883 < 0 | 高於（0.5023） | 高於 | 不成立 |
| M6 | 0.4649 / 0.5755 | 無法區分 | −0.0693 < 0 | 無法區分 | 無法區分 | 不成立 |
| M7 | 0.4811 / 0.5987 | 無法區分 | −0.0792 < 0 | 無法區分 | 高於（0.5082） | **成立** |
| STAC-Single | 0.5407 / 0.6732 | 高於 | −0.1072 < 0 | 無法區分（0.4922） | 高於 | **成立** |
| SAFE-LSTM | 0.5361 / 0.6369 | 高於 | −0.0729 < 0 | 高於 | 高於 | 不成立 |
| ActProbe | 0.5475 / 0.6356 | 高於 | −0.1149 < 0 | 高於 | 高於 | 不成立 |

步驟 2：沒有上界 < 0.5 的。步驟 5：只有 M6、M7 是步驟 3，不加總結句。步驟 6：NEAR 上的 M7 − M4 [−0.0957, +0.0416]、M7 − M6 [−0.0498, +0.0841]、M6 − M4 [−0.1060, +0.0196]，都無法區分。

報告附錄 G.4 的〈Reading〉與上表逐項一致：−m_path 在 NEAR 上「cannot be distinguished from 50 … a check of the construction, not a finding」；M4、STAC-Single、SAFE-LSTM、ActProbe「remain above chance on the progress-matched pairs」，各自並列 ALL 與 NEAR − ALL；M6、M7「cannot be distinguished from chance on the progress-matched pairs」並列區間；六個監控器都有「the value on NEAR is lower than on ALL」；M7 與 STAC-Single 各有「the reading differs under other cuts」並列 NEAR3、NEAR-L5 的值，前句沒有撤下；三個監控器差值只用「cannot be distinguished from zero」，並加上「does not mean that images are useless or that two monitors are the same」；沒有總結句；c = 13 只寫「listed only」（表 16 下半也標明 listed only, not part of the reading）。Caution 段落在，列出 −m_last5 在 NEAR 上的值（64.7 [58.6, 71.1]，`PG-b-c25-MOTIONL5-NEAR`，下界 0.5863 > 0.5，確為「above」）。10.3 的限制逐項都在：動得少常常就是失敗本身、比較會拿掉一部分真實訊號、只能說這些配對上還剩多少、不說監控器錯、不說進度是失敗的原因、末端位置是 M4 的輸入 P 的一部分、NEAR 是依一對已知成敗配對的動作量差事後選出且門檻在全樣本上固定（區間不含門檻的不確定性）、配對減半（408 / 815）、任務組成改變。沒有出現 explains、mostly、only detects that the robot is stuck、learned nothing else、beyond progress。

**(a) B 的 donor 分箱。** I.3 段落第一句就是「By the rule fixed in advance the mechanism of B is not judged at c = 25, and this split does not change it」，在任何分箱數值之前；表 24 的圖說也以這句開頭。依 10.4 的順序規則由表的值自己判：第 1 列（任何一箱 < 20 個場景）：50、53、36，不成立；第 2 列（最大 − 最小 ≤ 0.05）：0.5679 − (−0.0243) = 0.592，不成立；第 3 列：−0.0243 < 0.1254 < 0.5679，D(T3) > 0，D(T1) ≤ 0.2840，成立。報告寫「row 3 applies」，只用那一句讀法（逐字符合綁定措辭），並寫「The small D in T1 is not attributed to either account」。只有點估計與數量，段落與圖說都寫 no intervals、no test。限制在：沒有區間、每箱配對數（271、286、227）少於低錯配的一半（327 對，`B-c25-LOWMIS-D` 的 np）、動作量差只是代理、動得相近的 donor 成敗相關內容也相近、D／Matched／Reversed 用真實結局建立、人為對照、不能部署。

**(c) A 的動作量分數。** 讀法只有：「A training-free motion score also loses when its own value is replaced」並列兩個時點的 R（+2.4 [+0.8, +3.9]、+6.3 [+4.2, +8.7]，下界都 > 0）；R(M4) − R(−m_path) 與 R(M7) − R(−m_path) 在兩個時點都「cannot be distinguished from zero」（我核對四個區間都含 0）；−m_last5 的列寫成「a listed sensitivity」，沒有解讀（其中 R(M7) − R(−m_last5) 在 c = 25 是 below，報告只列出不解讀，符合規則）；「K = R(M7) − R(M4) stays the only main contrast of A and is never a visual gain; no reading of A changes」；限制有「A positive R may also come from the random actions of the first calls, and it does not mean that the monitor sees the failure」。表 17 的 M4、M7 列用 `main_table` 的 A 巨集，值與 `PG-c-*-M4/M7` 相同（67.7、+3.4、+6.0 等逐一相符）。

**(d) 可排除的效果量。** 由 `official_table.csv` 自己套列入規則：G-dfusion [−0.0259, +0.0117]、G-dvision [−0.0582, +0.0193]、A-13-wi-M6mM4 [−0.0322, +0.0332]、A-13-wi-M7mM4 [−0.0537, +0.0212]、A-25-wi-M7mM6 [−0.0110, +0.0749]、A-25-wi-M7mM4 [−0.0775, +0.0129] 含 0，列入；A-25-wi-M6mM4 的 hi95 = −0.0207 < 0，不列入。與表 7 的六列相同。兩個主要結果用 97.5% 上界（`PG-d-G-*-X975`：+1.4、+2.5，與 `official_table.csv` note 欄的 +0.014、+0.025 一致）。δ 旗標：措辭用的上界 1.4、2.5、3.3、2.1、7.5、1.3 points，≥ 3 的只有 M6 − M4（c = 13）與 M7 − M6（c = 25），表的 yes／no 正確。段落有全部限定詞（this population、these trained models、these ten tasks、scene-level 95%（97.5% for the two pre-registered primaries）、X 是區間上界不是另外檢定的門檻）、兩列的「a gain of practical size (δ = 3 points) cannot be excluded」、「Task-level intervals … would be wider and are not covered」、「These bounds do not show an absence of effect, and they do not make two monitors interchangeable」。沒有 no effect、images do not help 或把差值說成相同。

## 2. 地位與既有判讀（項目 2）

- 附錄 A 段落標題、G.4 的兩段、I.3 的一段、表 7、16、17、24 的圖說都有「not pre-specified; added after the v3 results were seen; descriptive」。附錄 A 段落另寫明：B 的機制仍暫不判定、K 仍是 A 唯一的主要對比、加影像是否有用只由自然輸入的 M7 − M4 回答且沒有確立。時間線新增的一列寫「descriptive additions … committed before their numbers」。
- 正文沒有改：`git diff 9c1b141 HEAD -- docs/report/main.tex` 在 `\appendix` 之前只多了 `\input{v3_progress_numbers}` 與註解；我把新舊 PDF 第 1–8 頁的 pdftotext 比對，只有參考文獻的反向頁碼不同。Sec. 5.3 的指標句沒有保留。
- 沒有與既有判讀衝突之處：表 7 圖說寫「The readings of the source rows are unchanged」，ΔFusion、ΔVision 的「gain is limited (below δ)」沒有被改寫或弱化；ΔUpdate 沒有出現在 (d)；(a) 沒有被說成支持任何機制。

## 3. 一致性與定義（項目 3）

- 報告、`progress.md` 與計畫第 10 節的集合（ALL、NEAR、NEAR3、NEAR-L5、FAR）、定義（m_path、m_last5、σ 用折外場景、g、門檻只在原始樣本上算一次）、計數（815 / 151 / 10、408 / 110 / 10、272 / 93 / 10、408 / 111 / 10、407 / 103 / 9；1,412 個組合 / 510 對；26,062 / 480、15,466 / 340）都一致。
- G.4 的定義足以不看計畫就理解 m_path、m_last5、σ、g、NEAR 系列；I.3 有分箱的定義與兩層平均。兩處不夠精確見 minor 1、2。

## 4. 版面（項目 4）

- 在自己的暫存資料夾用 `build_docs.sh` 的方式（同一個 `TECTONIC_CACHE_DIR` 與指令）建置：22 頁；pdftotext 與已 commit 的 `docs/report.pdf` 逐字相同（二進位只差建置時間）。log 沒有未定義參照，沒有 overfull；只有三個 `h` 改成 `ht` 的浮動體提示。
- 以 100 dpi 看過第 5–11、17–19、21–22 頁，150 dpi 看過表 7 與表 16 的裁切：表都在欄內或跨兩欄（表 16、17 是 table*），字可讀，圖說完整（母體、時點、單位、區間、地位），沒有重疊。第 22 頁下半空白是最後一頁，不算缺陷。
- 「Statement on AI assistance」在第 8 頁右欄上方結束，References 接在其後（第 8–9 頁）。表 4 仍在第 7 頁。第 1 頁的三個作者名仍是中文（林冠辰、邱品諺、蔡承恩）。
- `docs/report/v3_numbers.tex` 與 `docs/poster/v3_numbers.tex` 的 sha256 都是 `3673aa58…34c3`；`9c1b141..HEAD` 沒有改到海報、`docs/poster.pdf`、`docs/poster_preview.png`、`complementarity/results/`，`audit/results/` 只動到 `final_1223_v3/progress/`。`v3_progress_numbers.py --check` 在本機通過。

## 5. 文件（項目 5）

- `report_map.md` 第 9 節：位置、頁碼（A 9、B 10、G.4 17、表 16 在 18、表 17 在 19、I.3 段落 21、表 24 在 22）、id、22 頁、正文在第 8 頁結束、指標句沒有保留的原因、巨集數量（舊 643 處 / 379 個 id，新 896 處 / 580 個 id，其中 `PG-` 240 處 / 199 個 id）都與我的建置和計數相符。
- `10_final_v3/README.md`、`docs/experiments/README.md` 的新列與段落：地位寫在前面；兩份查核的結論（bc：通過、2 minor；ad：通過、3 minor、3 nit）與查核紀錄一致；所有相對連結都存在（逐一檢查）。
- `complementarity/README.md` 第 19 步的指令與 `progress.md` 第 7 節一致，`--out` 的說明在；`v3_progress_numbers.py --check` 可執行。
- 兩份查核紀錄要求的更正都已在 `progress.md`（第 3 節限制的隨機 action 句、第 8 節「約 1e-12 以下」、第 4 節表的 Policy 與分析地位、第 7 節的 `--out`、第 5 節偏離 10、11、第 9 節更正紀錄）與 `progress_table.csv`（8 列 R 差值的 scoring 同時描述兩邊、`PG-a-c{13,25}-M6-MAXABSD` 的 selector 寫明四列最大值）。

## 6. 語言（項目 6）

新段落是平實的英文；沒有 leverage、delve、quietly、load-bearing、honestly；沒有比規則更強的說法。「the same」只出現在定義（the same sum、the same task、the same resamples）、ΔVision 與 M7 − M6 是同一個數字（事實上的同一估計，不是無法區分的差）、以及規則要求的否定句。作者名沒有被羅馬化。新增文字沒有主機名稱、絕對路徑、使用者名稱或硬體識別字。

## 7. 發現

| 等級 | 檔案與行 | 原文 | 依據 | 建議改法 |
|---|---|---|---|---|
| minor 1 | `docs/report/main.tex` 859（G.4〈Progress-matched pairs〉定義段） | 「M4, M6 and M7 are averaged over their three training seeds, STAC-Single, SAFE-LSTM and ActProbe are running maxima (SAFE-LSTM and ActProbe over seeds 0--2).」 | 10.2：所有分數都是 running max；學習式分數先在每個 seed 內算配對值再對 3 個 seed 平均（SAFE-LSTM、ActProbe 也是）。原句讀起來像 M4–M7 不是 running max、SAFE-LSTM 與 ActProbe 沒有平均 | 「All scores are running maxima; pair values of the learned monitors are averaged over three training seeds (M4, M6, M7: their seeds; SAFE-LSTM and ActProbe: seeds 0--2); STAC-Single and the motion scores have no seed.」 |
| minor 2 | `docs/report/main.tex` 859 | 「The ALL column reproduces the earlier within-scene values (Tables~\ref{tab:comp} and~\ref{tab:p2pairing}).」 | 表 14、15 沒有 ActProbe 的同場景值，動作量的值在 G.4 的前一段；錨點是 `official_table.csv` 與 `auroc_main.csv`（`checks.md` 第 3 節） | 「The ALL column reproduces the earlier within-scene values (Tables~\ref{tab:comp} and~\ref{tab:p2pairing}, the motion values above; ActProbe from the phase-1 result files).」 |
| minor 3 | `docs/report/main.tex` 表 17 `tab:motion-a`（915–938 行） | 只並列 M4、M7 與兩個動作量分數 | 10.5「只並列：R(M4)、R(M6)、R(M7)、R(STAC-Single)、R(SAFE-LSTM) 與 R(動作量)」；R(M6)、R(STAC-Single)、R(SAFE-LSTM) 在表 20 有，但這裡沒有指出 | 在圖說「M4 and M7 repeat Table~\ref{tab:a-more} …」後加「R of M6, STAC-Single and SAFE-LSTM is in Table~\ref{tab:a-more}.」（不需新巨集，不影響正文頁數） |
| minor 4 | `docs/report/main.tex` 444（附錄 A，表 7 之後的段落） | 「The rule leaves out M6 $-$ M4 at $c=25$, which is lower (…)」 | 10.2 與綁定措辭的讀法用詞是 above／below／cannot be distinguished；同一段開頭也這樣定義 | 「… M6 $-$ M4 at $c=25$, whose difference is below zero (…).」 |
| minor 5 | `docs/progress/STATUS.md` 204–207、第 6 行 | 最後一筆是 00:41「開始 v3 完成後的補充分析」，「最後更新：2026-12-18 00:41」 | 之後的計算、兩份查核、Tidy、報告附錄與本查核都沒有記在進度表 | 加一筆（台北時間）：四項完成並獨立重算（bc、ad 通過）、Tidy 更正、報告附錄 A、B、G.4、I.3 更新（22 頁，正文仍在第 8 頁結束）、本查核通過；更新「最後更新」 |
| minor 6 | `docs/experiments/10_final_v3/README.md` 42；`complementarity/README.md` 116 | 「尚未另請 agent 複核」；`fetch_v3.sh` 的 subdir 清單「`foundation`, `safe`, `A`, `B`, `figures`, `summary`」 | 本查核之後前者過時；第 19 步用 `progress` 作 subdir，清單沒有列出（腳本接受任何 subdir） | 前者改成「[`v3_progress_report_exam.md`](../05_audit/v3_progress_report_exam.md)：通過，6 個 minor」；後者清單加 `progress` |

沒有一項影響數字、讀法或版面限制；修正 minor 1–4 時要重新建置並確認 AI 聲明仍在第 8 頁結束（改動都在附錄）。
