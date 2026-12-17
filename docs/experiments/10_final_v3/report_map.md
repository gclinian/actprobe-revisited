# v3 報告對照表（report_map）

本檔對照 `docs/report/main.tex`（v3，Y6）與上一版報告（commit 7d653bc 的 `docs/report/main.tex`，下稱「舊版」）。行號都指舊版檔案。建置：tectonic，只編譯 main.tex；PDF 複製到 `docs/report.pdf`，共 19 頁。

## 1. 舊版各節、表、圖的去向

| 舊版 | 新版位置 | 說明 |
|---|---|---|
| 摘要（舊 55–66 行） | 重寫為新摘要 | 改以三個研究問題 RQ1–RQ3 為主軸；舊 (1)–(7) 的內容移到附錄，數字不變 |
| §1 Introduction（69–86） | 新 §1 開頭與 App. C 開頭 | ActProbe 與 SAFE 協定的介紹移到 App. C 開頭；舊貢獻列表 (i)–(vi) 改為新貢獻 (i)–(iii)，舊內容由附錄 C–H 承接 |
| 圖 fig:levels（fig15，87–92） | App. C 開頭 | 圖與圖說原文保留 |
| §2 Setup and Metrics（95–121） | Data、Baselines → 新 §2（Data、Monitors）；Three levels、Pair decomposition、Metrics、Statistics → App. C | eq:decomp 保留於 App. C；新 §2 另有 eq:identity |
| §3 Reproduction（123–149），表 tab:repro | App. C.1 | 原文保留 |
| §4 Audit（152–232），表 tab:audit、tab:safe，圖 fig:pooled | App. C.2–C.5；重點摘要於新 §3 開頭「ActProbe on its released data」 | SAFE 小節的一句改寫（見第 2 部分） |
| §5 Replicated Scenes（234–276），表 tab:scene，圖 fig:scene | App. D；重點摘要於新 §4「Earlier evidence」 | 表中「Inside one scene」一列改由巨集 `P2:G-stac-13/25` 輸出，值相同（60.7 [56.1, 65.0] / 75.5 [70.8, 80.0]） |
| §6 LEVELS（278–327），表 tab:levels | App. E | 原文保留；「Sec. 5」等交叉引用改為 App. D |
| §7 Complementarity（329–391），表 tab:comp，圖 fig:comp（fig_deltas） | App. F；ΔFusion 與 ΔVision 摘要於新 §4、§5.1 | tab:comp 中與 official_table 相同的數改由 `P2:` 巨集輸出，值相同 |
| §8 WAM（393–442），表 tab:wam，圖 fig:transfer | App. H | 原文保留 |
| §9 Limitations（444–456） | 新 §6 Limitations（共通部分）與各附錄的 Limitations 段落 | 見第 2 部分 |
| §10 Conclusion（458–470） | 新 §6 Conclusion 與 Recommendations | 重寫 |
| Code、AI 聲明（472–476） | 新 §6 | AI 聲明更新為三個階段 |
| App. A（481–575），圖 fig:p2pairing、fig:p2update、fig:p2policies，表 tab:p2pairing | App. G（G.1–G.6），標籤 app:update 保留 | 原文保留；「Sec. 7」改為 App. F |
| （新增） | App. A 判讀規則（表 tab:rulesA、tab:rulesB）、App. B 相關工作與時間軸（表 tab:timeline）、App. I v3 細節（表 tab:s-splits、tab:a-more、tab:a-sens、tab:b-sens、tab:b-task） | |
| （新增）新 §1–§5 的表 tab:rqs、tab:status、tab:b、tab:ab，圖 fig:safe、fig:replacement、fig:visual | 主文 | 圖為 `docs/report/fig/fig_v3_*.pdf`，未修改 |

## 2. 刪除或實質改寫的舊句子

1. 舊 205 行：「One caveat: our STAC-Single is 83.7 / 77.5 where SAFE publishes 85.46 / 81.16; we could not find the cause.」→ 改為說明 v3 找到原因（SAFE 程式的表格選用每次呼叫分數的 running mean，可重現 85.5 / 81.2），並標明「Found in v3」。理由：任務規定；依據 `rq1_safe.md` 第 11 行與巨集 `S-STAC-RMEAN-*`。數字 83.7 / 77.5 改由巨集 `S-STAC-RAW-SEEN/UNS` 輸出，值不變。
2. 舊摘要 (3)：「With 15{,}500 own rollouts in replicated scenes, we show that about half of the remaining same-task signal early in an episode is the difficulty of the scene, which is fixed before the robot moves.」→ 刪除。理由：新摘要改以 RQ 為主軸；內容由 App. D 的「46--59 % ... in the first quarter」承接（數字未改）。總數 15,500 原本只出現在舊摘要；最後一輪檢查後補回 App. D 的 Data 段（見第 8 節）。
3. 舊摘要 (4)、(5)（LEVELS、WAM）→ 刪除於摘要。理由：這兩項不屬於 v3 的三個研究問題，完整內容在 App. E、H。
4. 舊摘要 (7)：「(within a scene: SmolVLA $-6.4$ points, \pioh{} $-18.8$)」→ 摘要中刪除。理由：篇幅；同樣的量在新 §5.1、§5.4 以巨集輸出（`N-A-25-wi-M6mM4`、`N-F-50-M6mM4`）。
5. 舊引言「The paper reports state-of-the-art early-detection ROC-AUC on four policies.」→ 移到 App. C 開頭，句子不變（描述論文自己的說法）。
6. 舊引言「This report asks how much of the reported performance is of this kind, what remains when it is removed, and whether a detector built on that analysis does better. We also test ActProbe on world-action models, which the original paper does not cover.」→ 刪除。理由：新報告的問題改為 RQ1–RQ3（表 tab:rqs）。
7. 舊 Limitations：「The audit covers one preprint and one setting of SAFE.」→ 移到 App. C 末段。「Failure anomalies are labelled by rules from simulator state, without human validation.」與「The weak π0 checkpoint runs at 42 % success ...」→ 移到 App. D 末段。「The WAM study has one qualifying model ...」→ App. H 末段。「LEVELS is not established above the training-free baseline.」→ App. E 的 Reading 段已有同句。「The complementarity study (Sec. 7) has one policy ...」→ App. F 末段（「Sec. 7」改為本附錄的說法）。「Its follow-up (App. A) is exploratory ...」→ App. G 末段（改為「This follow-up」）。理由：任務規定附錄材料的限制移到對應附錄。
8. 舊結論全文（458–466 行）→ 改寫為新 §6 Conclusion（RQ1–RQ3 的結論）。舊結論中「A detector that keeps these levels apart is more even across tasks and slightly better, but not a new state of the art; and the same picture holds on a world-action model.」不再出現於主文，App. E 的 Reading 段保留同義原文。舊建議 (1)–(4) 合併為新建議 (1)–(3)：舊 (1)(2) 合併為新 (1)；舊 (4) 中「and a shuffled-label control, scored exactly like the monitor; when tasks differ in failure rate, add a control whose labels never see the outcomes」刪除，改為「report the natural-input gain next to any swap sensitivity, together with a mismatch check」。理由：v3 的結果支持的建議不同；shuffled-label 控制的細節保留在 App. G。
9. 舊 AI 聲明 → 改寫，加入 v3 規格與獨立重算；不改變任何數字。
10. 舊 App. A.1 中「G.2--G.4」原為「A.2--A.4」，「Sec. 7」改為 App. F：只是交叉引用。
11. 新版主文 §3 的 ActProbe 段把舊 58 行「a lookup table of per-task failure rates is within 3.6 points of ActProbe in four of five settings」與舊 181、191 行的句子合併；數字與限定詞未改。

12. 舊 §7 的「Follow-up: vision beyond actions (exploratory).」整段（舊 381–386 行）與 Reading 段末句「The follow-up does not change this reading: ...」（舊 390 行）：上一版 v3 草稿在 App. F 漏掉；**本次修正已恢復**於 App. F，文字不變，數字改由與舊值相同的巨集輸出（`P2:A-25-wi-M6mM4` −6.4、`P2:A-25-wi-M7mM6` +3.3、`P2:D-main` +0.3、`P2:F-50-M6mM4` −18.8、`P2:A-13-wi-M7mM4` −1.7、`P2:A-25-wi-M7mM4` −3.1）。同一內容也摘要於新 §5.1、§5.4 與 App. G。
13. 舊引言第一段「Vision-language-action (VLA) policies fail in ways that are hard to foresee. A runtime failure detector watches a rollout and raises an alarm before the failure, so that a supervisor can stop, retry or ask for help.」（舊 72 行）→ 刪除。理由：新引言以抓杯子的例子開頭；監測器的用途由新 §1 第二段與 App. C 承接。
14. 舊引言「A pooled ROC-AUC compares every failed rollout with every successful one. Most of these pairs come from different tasks, and tasks differ widely in failure rate (Fig.~\ref{fig:levels}). A score that only encodes ``this task is hard'' ranks most pairs correctly without looking at the rollout.」（舊 77 行前三句）→ 刪除。理由：同一論點由新 §2 Pairings（eq. identity）、新 §3 ActProbe 段（84–97 %）與 App. C 開頭的圖 fig15 承接。
15. 舊建議 (2)「a same-task metric on rollouts that are still running, with task-level intervals」：上一版 v3 草稿把限定詞「on rollouts that are still running, with task-level intervals」刪掉；**本次修正已恢復**於新建議 (1)。

舊版的其餘句子都在附錄中逐字保留，只改交叉引用、段首與時態（例如 App. D 的「We separate them」改為「We separated them」）。

## 3. 主文（摘要與第 1–6 節）中不經巨集輸出的數字

| 數字（新版位置） | 來源 |
|---|---|
| 50（摘要、§2：chance） | 定義（AUROC × 100） |
| +9.2、−0.0（摘要；§3） | 舊 59、191 行 |
| 84–97 %、3.6、four of five、+3.4、+7.2、seven of nine、three of nine、+14.6、−5.8（§3） | 舊 58、181、191 行 |
| 27 checkpoints、five settings、commit bcdd52d（§2） | 舊 99 行 |
| 7 seen / 3 unseen（§2） | `docs/experiments/10_final_v3/rq1_safe.md` 第 16 行；`audit/results/final_1223_v3/summary.md` 第 15 行 |
| 3,000 runs、500 scenes（§2） | 舊 335 行 |
| 2,750 runs、902 failures、500 scenes（§2） | `foundation/acceptance.csv` 第 2–3 列（E episodes 2750、E failures 902）；`foundation/structure_scene_mix.csv` 列 E（scenes 500） |
| 250 scenes 五次、250 scenes 六次（§2） | `foundation/structure_seeds_per_scene.csv`（"0,2,3,4,5" → 250；"0,1,2,3,4,5" → 250） |
| π0.5 1,500 runs、three per scene（§2） | 舊 564 行 |
| 68、244、188；105、129、151、115（§2 Eligibility） | `foundation/structure_scene_mix.csv` 列 E（only_failures 68、only_successes 244、mixed 188）與列「eligible c=25」（105、129、151、empty 115） |
| c = 13 / 130 steps、c = 25 / 250 steps（全文） | 規格定義（舊 App. A：一次 SmolVLA 呼叫 = 10 環境步） |
| 2,000 resamples、95 %（§2、圖說） | 規格定義；`summary.md` 圖說 |
| ±3（near zero）、δ = 3（§2、§4–5） | 規格；舊 335 行 |
| 29 calls（§3） | 巨集 `S-*-F29-*` 的說明（main_table.csv）；`rq1_safe.md` 第 19 行 |
| task 5、splits 0 與 1（§3） | `rq1_safe.md` 第 8、16 行 |
| 圖 2 圖說：initial states 39 與 7、test fold 0、training seed 0、16 條、12 條、12/16 | `audit/results/final_1223_v3/A/example_two_scenes.csv`（summary 列 monitor=M4 seed=0：peer_sum 12、peer_count 16）；`report_figs/values.json`；`summary.md` 第 112 行 |
| 70.9、84.3（§4） | 舊 243 行 |
| 38.6 %、29.4 %（§4） | 舊 367 行 |
| +1.6 [−0.2, +3.3]（§4） | 舊 349、367 行 |
| 25 calls、RTX 3090（§5.1、§6） | 舊 359、454 行 |
| Sec. 7（表 4 圖說：規格章節） | `docs/plan/PLAN_1223_V3.md` §7 |
| task 8（圖 1 圖說：「task 8 fails in all rollouts」） | `rq1_safe.md` 第 58、60、64 行 |
| 7 seen、3 unseen、29 to 104 calls（圖 1 圖說，修正時加入） | `rq1_safe.md` 第 16、19 行；main_table.csv `S-*` 列的 scoring 欄「per-task window T_task (29 to 104 calls)」 |
| 130 / 250 environment steps（圖 2、圖 3 圖說，修正時加入） | 規格定義（同上 c = 13 / 25 列） |
| 2,000 resamples（表 3 圖說，修正時加入） | 規格定義（同上） |
| below 3 points（摘要，ΔFusion 的判讀） | 預註冊的 δ = 3（舊 335 行） |
| 1, 2, 3（建議編號）、phase 1/2（各處） | 編號，不是結果 |

主文其他所有結果數字都由 `v3_numbers.tex` 的巨集輸出。

## 4. 各節使用的巨集 id

- **Abstract**（10 個）：`S-UNS-POOL-MEAN`, `S-UNS-SAME-MEAN`, `N-G-dfusion`, `A-c13-R-M4`, `A-c25-R-M4`, `N-A-13-wi-M7mM4`, `N-A-25-wi-M7mM4`, `N-G-swap-25`, `B-c25-LOWMIS-D`, `B-c25-D`
- **Introduction**（2 個）：`N-A-25-wi-M7mM4`, `N-G-swap-25`
- **Study design**（0 個）：
- **RQ1: the evaluation changes the ranking**（35 個）：`S-SEEN-POOL-S0`, `S-SEEN-POOL-S1`, `S-SEEN-POOL-S2`, `S-SEEN-SAME-S0`, `S-SEEN-SAME-S1`, `S-SEEN-SAME-S2`, `S-UNS-POOL-S0`, `S-UNS-POOL-S1`, `S-UNS-POOL-S2`, `S-UNS-SAME-S0`, `S-UNS-SAME-S1`, `S-UNS-SAME-S2`, `S-SEEN-POOL-MEAN`, `S-SEEN-SAME-MEAN`, `S-SEEN-CROSS-MEAN`, `S-SEEN-W-MEAN`, `S-UNS-POOL-MEAN`, `S-UNS-SAME-MEAN`, `S-UNS-CROSS-MEAN`, `S-UNS-W-MEAN`, `P-S-IDENTITY-MAXRESID`, `S-UNS-T5-SHARE-S1`, `S-UNS-SAME-LOTO-T5`, `S-UNS-SAME-LOTO-MIN`, `S-UNS-SAME-LOTO-MAX`, `S-UNS-SAME-MEAN-TASKBOOT`, `S-UNS-MACRO-MEAN`, `S-UNS-F29-POOL-MEAN`, `S-UNS-F29-SAME-MEAN`, `S-STAC-RAW-SEEN`, `S-STAC-RAW-UNS`, `S-STAC-PAPER-SEEN`, `S-STAC-PAPER-UNS`, `S-STAC-RMEAN-SEEN`, `S-STAC-RMEAN-UNS`
- **RQ2: what carries over to another run**（26 個）：`A-c13-K`, `A-c25-K`, `P2:G-stac-13`, `P2:G-stac-25`, `N-G-dfusion`, `A-c13-OWN-M4`, `A-c13-PEER-M4`, `A-c25-OWN-M4`, `A-c25-PEER-M4`, `A-c13-R-M4`, `A-c13-R-M6`, `A-c13-R-M7`, `A-c25-R-M4`, `A-c25-R-M6`, `A-c25-R-M7`, `A-c13-OWN7m4`, `A-c13-PEER7m4`, `A-c1-K`, `A-c13-R-SAFE`, `A-c13-R-STAC`, `A-c13-K-LOTO-NNEG`, `A-c13-K-LOTO-MIN`, `A-c13-K-LOTO-MAX`, `A-c25-K-LOTO-NNEG`, `A-c25-K-LOTO-NIND`, `A-c13-PEER-M6`
- **RQ3: outcome cues in images and predictive value**（63 個）：`N-A-13-wi-M7mM4`, `N-A-25-wi-M7mM4`, `B-c13-D`, `B-c25-D`, `B-c13-LOWMIS-D`, `B-c25-LOWMIS-D`, `N-G-dvision`, `P2:G-negctl`, `N-A-13-wi-M6mM4`, `N-A-25-wi-M6mM4`, `N-A-13-wi-M7mM6`, `N-A-25-wi-M7mM6`, `N-A-25-cr-M7mM6`, `N-A-25-cr-M6mM4`, `N-A-13-cr-M7mM4`, `N-A-25-cr-M7mM4`, `P2:G-cost-M7`, `P2:G-cost-M6`, `P2:G-cost-M4`, `N-G-swap-13`, `N-G-swap-25`, `P-B-REPRO-MAXDIFF`, `B-c25-M6-D`, `B-c25-ORIG`, `B-c13-ORIG`, `B-c25-MATCH`, `B-c13-MATCH`, `B-c25-REV`, `B-c13-REV`, `B-c25-SHARED`, `B-c13-SHARED`, `B-c25-MIS-A-DIFF`, `B-c13-MIS-A-DIFF`, `B-c25-MIS-P-DIFF`, `B-c13-MIS-P-DIFF`, `B-c25-NAT-M7m4`, `B-c13-NAT-M7m4`, `B-c25-P1SWAP`, `B-c13-P1SWAP`, `B-c25-OmM`, `B-c25-OmR`, `B-c25-D-LOTO-MIN`, `B-c25-D-LOTO-MAX`, `B-c25-D-TS0`, `B-c25-D-TS1`, `B-c25-D-TS2`, `B-c25-D-TASKEQ`, `B-c25-D-NPAIRS-POS`, `B-c25-D-NPAIRS-ZERO`, `B-c25-D-NPAIRS-NEG`, `B-c25-LOWMIS-ORIG`, `B-c25-LOWMIS-MIS-A-DIFF`, `B-c25-NAT-M4`, `N-F-50-M6mM4`, `N-F-50-M7mM4`, `N-F-26-M7mM4`, `P-PI05-MAXREP`, `P-PI05-B-SCENES`, `N-D-main`, `A-c13-R-M4`, `A-c25-R-M4`, `A-c13-K`, `A-c25-K`
- **Limitations and conclusion**（0 個）：
- **Status of the analyses and reading rules**（5 個）：`B-c25-LOWMIS-D`, `B-c25-D`, `B-c25-D-LOTO-MIN`, `B-c25-D-TS2`, `B-c25-OmM`
- **Related work after mid-November 2026 and project timeline**（0 個）：
- **Evaluation audit: details**（4 個）：`S-STAC-RAW-SEEN`, `S-STAC-RAW-UNS`, `S-STAC-RMEAN-SEEN`, `S-STAC-RMEAN-UNS`
- **Replicated scenes: details**（2 個）：`P2:G-stac-13`, `P2:G-stac-25`
- **LEVELS: a factorised detector**（0 個）：
- **Complementarity within a scene (pre-registered): details**（22 個；修正後加入 `P2:A-25-wi-M6mM4`, `P2:D-main`, `P2:F-50-M6mM4`, `P2:A-13-wi-M7mM4`, `P2:A-25-wi-M7mM4`，用於恢復的兩段舊文）：`P2:G-dfusion`, `P2:G-swap-25`, `P2:G-stac-13`, `P2:G-stac-25`, `P2:A-13-wi-M4`, `P2:A-25-wi-M4`, `P2:A-13-wi-M6`, `P2:A-25-wi-M6`, `P2:A-13-wi-M7`, `P2:A-25-wi-M7`, `P2:G-dvision`, `P2:A-25-wi-M7mM6`, `P2:G-negctl`, `P2:G-swap-13`, `P2:G-cost-M4`, `P2:G-cost-M6`, `P2:G-cost-M7`
- **Vision beyond actions (exploratory follow-up)**（97 個）：`P2:A-13-wi-M4`, `P2:A-13-cr-M4`, `P2:A-13-st-M4`, `P2:A-25-wi-M4`, `P2:A-25-cr-M4`, `P2:A-25-st-M4`, `P2:A-13-wi-M6`, `P2:A-13-cr-M6`, `P2:A-25-wi-M6`, `P2:A-25-cr-M6`, `P2:A-13-wi-M7`, `P2:A-13-cr-M7`, `P2:A-25-wi-M7`, `P2:A-25-cr-M7`, `P2:A-13-wi-M6mM4`, `P2:A-13-cr-M6mM4`, `P2:A-25-wi-M6mM4`, `P2:A-25-cr-M6mM4`, `P2:A-13-wi-M7mM6`, `P2:A-13-cr-M7mM6`, `P2:A-25-wi-M7mM6`, `P2:A-25-cr-M7mM6`, `P2:A-13-wi-M7mM4`, `P2:A-13-cr-M7mM4`, `P2:A-25-wi-M7mM4`, `P2:A-25-cr-M7mM4`, `P2:A-13-D`, `P2:A-25-D`, `P2:A-13-Dr`, `P2:A-25-Dr`, `P2:B-log-3m2`, `P2:C-25-M4-valloss`, `P2:C-25-M6-valloss`, `P2:C-25-M7-valloss`, `P2:C-25-M4-bestepoch`, `P2:C-25-M6-bestepoch`, `P2:C-25-M7-bestepoch`, `P2:D-main`, `P2:D-13-main`, `P2:D-B7-ii`, `P2:D-B7-iii-diff`, `P2:D-B7-iii-uF`, `P2:D-B7-iii-uR`, `P2:D-25-uF`, `P2:D-25-uR`, `P2:D-diag-bern-uR-scene`, `P2:D-diag-bern-uF-scene`, `P2:D-diag-glob-uR-scene`, `P2:D-diag-glob-uF-scene`, `P2:D-diag-glob-uR-seed`, `P2:D-diag-glob-uF-seed`, `P2:D-25-M4cur`, `P2:D-25-uFmM4`, `P2:D-25-cr`, `P2:D-25-logloss`, `P2:D-cost-M4-cache`, `P2:D-cost-M4-live`, `P2:D-cost-M4-nenc`, `P2:D-cost-M6-cache`, `P2:D-cost-M6-live`, `P2:D-cost-M6-nenc`, `P2:D-cost-U-cache`, `P2:D-cost-U-live`, `P2:D-cost-U-nenc`, `P2:D-cost-M7-cache`, `P2:D-cost-M7-live`, `P2:D-cost-M7-nenc`, `P2:E-13-path`, `P2:E-25-path`, `P2:E-13-last5`, `P2:E-25-last5`, `P2:E-13-stac`, `P2:E-25-stac`, `P2:E-13-m4-rmax`, `P2:E-25-m4-rmax`, `P2:F-26-M4`, `P2:F-50-M4`, `P2:F-ctl-wt-M4`, `P2:F-ctl-wt-M6`, `P2:F-ctl-wt-M7`, `P2:F-ctl-wt-M7mM6`, `P2:F-ctl-wt-M6mM4`, `P2:F-26-M6mM4`, `P2:F-26-M7mM6`, `P2:F-26-M7mM4`, `P2:F-50-M6mM4`, `P2:F-50-M7mM4`, `P2:F-50-M7mM6`, `P2:F-share-26`, `P2:F-share-50`, `P2:F-loto-50-M6mM4-hi`, `P2:F-loto-50-M6mM4-range`, `P2:F-loto-50-M7mM4-hi`, `P2:F-loto-26-M6mM4-lo`, `P2:F-49-M7mM6`, `P2:F-LR-26-M7mM6`, `P2:F-49-M7mM4`
- **ActProbe on world-action models**（0 個）：
- **v3 analyses: populations, checks and sensitivities**（215 個）：`S-SEEN-POOL-S0`, `S-SEEN-SAME-S0`, `S-SEEN-CROSS-S0`, `S-SEEN-W-S0`, `S-SEEN-POOL-S1`, `S-SEEN-SAME-S1`, `S-SEEN-CROSS-S1`, `S-SEEN-W-S1`, `S-SEEN-POOL-S2`, `S-SEEN-SAME-S2`, `S-SEEN-CROSS-S2`, `S-SEEN-W-S2`, `S-SEEN-POOL-MEAN`, `S-SEEN-SAME-MEAN`, `S-SEEN-CROSS-MEAN`, `S-SEEN-W-MEAN`, `S-UNS-POOL-S0`, `S-UNS-SAME-S0`, `S-UNS-CROSS-S0`, `S-UNS-W-S0`, `S-UNS-POOL-S1`, `S-UNS-SAME-S1`, `S-UNS-CROSS-S1`, `S-UNS-W-S1`, `S-UNS-POOL-S2`, `S-UNS-SAME-S2`, `S-UNS-CROSS-S2`, `S-UNS-W-S2`, `S-UNS-POOL-MEAN`, `S-UNS-SAME-MEAN`, `S-UNS-CROSS-MEAN`, `S-UNS-W-MEAN`, `S-UNS-T5-S0`, `S-UNS-T5-SHARE-S0`, `S-UNS-T5-S1`, `S-UNS-T5-SHARE-S1`, `S-UNS-SAME-LOTO-T5`, `S-UNS-SAME-LOTO-MIN`, `S-UNS-SAME-LOTO-MAX`, `S-SEEN-SAME-LOTO-MIN`, `S-SEEN-SAME-LOTO-MAX`, `S-UNS-SAME-NOS1`, `S-SEEN-MACRO-MEAN`, `S-UNS-MACRO-MEAN`, `S-SEEN-F29-POOL-MEAN`, `S-SEEN-F29-SAME-MEAN`, `S-UNS-F29-POOL-MEAN`, `S-UNS-F29-SAME-MEAN`, `P-S-REPRO-MAXDIFF`, `S-RMEAN-SEEN-POOL-MEAN`, `S-RMEAN-SEEN-SAME-MEAN`, `S-RMEAN-UNS-POOL-MEAN`, `S-RMEAN-UNS-SAME-MEAN`, `S-RMEAN-UNS-CROSS-MEAN`, `A-c13-PAIRS-START`, `A-c25-PAIRS-START`, `A-c25-PAIRS-DROP-F`, `A-c25-PAIRS-DROP-S`, `A-c25-PAIRS-DROP-FS`, `A-c25-PAIRS-POP`, `A-c25-PAIRS-1DONOR-FAIL`, `A-c25-PAIRS-1DONOR-SUCCESS`, `P-A-ANCHOR-MAXDIFF`, `A-c13-PEER-M4`, `A-c13-R-M4`, `A-c25-PEER-M4`, `A-c25-R-M4`, `A-c13-PEER-M6`, `A-c13-R-M6`, `A-c25-PEER-M6`, `A-c25-R-M6`, `A-c13-PEER-M7`, `A-c13-R-M7`, `A-c25-PEER-M7`, `A-c25-R-M7`, `A-c13-PEER-SAFE`, `A-c13-R-SAFE`, `A-c25-PEER-SAFE`, `A-c25-R-SAFE`, `A-c13-PEER-STAC`, `A-c13-R-STAC`, `A-c25-PEER-STAC`, `A-c25-R-STAC`, `A-c13-R7mR6`, `A-c25-R7mR6`, `A-c13-R6mR4`, `A-c25-R6mR4`, `A-c13-OWN7m6`, `A-c25-OWN7m6`, `A-c1-R-M4`, `A-c1-R-M6`, `A-c1-R-M7`, `A-c13-K`, `A-c25-K`, `A-c13-K-ALLELIG`, `A-c25-K-ALLELIG`, `A-c13-K-NS02345`, `A-c25-K-NS02345`, `A-c13-K-SAMENS`, `A-c25-K-SAMENS`, `A-c13-K-DIFFNS`, `A-c25-K-DIFFNS`, `A-c13-K-TS0`, `A-c25-K-TS0`, `A-c13-K-TS1`, `A-c25-K-TS1`, `A-c13-K-TS2`, `A-c25-K-TS2`, `A-c13-K-SCENEEQ`, `A-c25-K-SCENEEQ`, `A-c13-K-TASKEQ`, `A-c25-K-TASKEQ`, `A-c13-K-LOTO-MIN`, `A-c13-K-LOTO-MAX`, `A-c25-K-LOTO-MIN`, `A-c25-K-LOTO-MAX`, `A-c13-PEERSEED-M4`, `A-c13-PEERSEED-M6`, `A-c13-PEERSEED-M7`, `A-c25-PEERSEED-M4`, `A-c25-PEERSEED-M6`, `A-c25-PEERSEED-M7`, `A-CUT-K-DIFF`, `A-CUT-R-M4-DIFF`, `A-CUT-R-M6-DIFF`, `A-CUT-R-M7-DIFF`, `B-c25-POP-SCENES`, `B-c25-POP-WI-SCENES`, `B-c25-POP-PAIRS`, `B-c25-POP-WI-PAIRS`, `B-c25-POP-TASKS`, `B-c25-POP-EXCLTASKS`, `B-c25-POP-QUADS`, `B-c25-POP-ORDERED`, `B-c25-POP-RUNS`, `B-c13-POP-SCENES`, `B-c13-POP-WI-SCENES`, `B-c13-POP-PAIRS`, `B-c13-POP-WI-PAIRS`, `B-c13-POP-TASKS`, `B-c13-POP-EXCLTASKS`, `B-c13-POP-QUADS`, `B-c13-POP-ORDERED`, `B-c13-POP-RUNS`, `P-B-REPRO-MAXDIFF`, `P-B-WIRING-MAXDIFF`, `B-c13-M6-D`, `B-c25-M6-D`, `B-c25-MIS-A-MATCH`, `B-c25-MIS-A-REV`, `B-c25-MIS-P-MATCH`, `B-c25-MIS-P-REV`, `B-c13-MIS-A-MATCH`, `B-c13-MIS-A-REV`, `B-c13-MIS-P-MATCH`, `B-c13-MIS-P-REV`, `B-c25-LOWMIS-QUADS`, `B-c25-LOWMIS-LOST-PAIRS`, `B-c25-LOWMIS-LOST-SCENES`, `B-c13-LOWMIS-QUADS`, `B-c13-LOWMIS-LOST-PAIRS`, `B-c13-LOWMIS-LOST-SCENES`, `B-c25-LOWMIS-ORIG`, `B-c25-LOWMIS-MATCH`, `B-c25-LOWMIS-REV`, `B-c25-LOWMIS-MIS-A-DIFF`, `B-c25-LOWMIS-MIS-P-DIFF`, `B-c25-D`, `B-c13-D`, `B-c25-D-SCENEEQ`, `B-c13-D-SCENEEQ`, `B-c25-D-TASKEQ`, `B-c13-D-TASKEQ`, `B-c25-D-TS0`, `B-c13-D-TS0`, `B-c25-D-TS1`, `B-c13-D-TS1`, `B-c25-D-TS2`, `B-c13-D-TS2`, `B-c25-D-LOTO-MIN`, `B-c25-D-LOTO-MAX`, `B-c13-D-LOTO-MIN`, `B-c13-D-LOTO-MAX`, `B-c25-D-NPAIRS-POS`, `B-c25-D-NPAIRS-ZERO`, `B-c25-D-NPAIRS-NEG`, `B-c13-D-NPAIRS-POS`, `B-c13-D-NPAIRS-ZERO`, `B-c13-D-NPAIRS-NEG`, `B-c25-OmM`, `B-c13-OmM`, `B-c25-OmR`, `B-c13-OmR`, `B-c25-NAT-M7m6`, `B-c13-NAT-M7m6`, `B-c25-NAT-M6m4`, `B-c13-NAT-M6m4`, `B-c25-D-TASK-KITCHENSCENE3turnonthestoveandputthemoka`, `B-c13-D-TASK-KITCHENSCENE3turnonthestoveandputthemoka`, `B-c25-D-TASK-KITCHENSCENE6puttheyellowandwhitemuginth`, `B-c13-D-TASK-KITCHENSCENE6puttheyellowandwhitemuginth`, `B-c25-D-TASK-KITCHENSCENE8putbothmokapotsonthestove`, `B-c13-D-TASK-KITCHENSCENE8putbothmokapotsonthestove`, `B-c25-D-TASK-LIVINGROOMSCENE1putboththealphabetsoupan`, `B-c13-D-TASK-LIVINGROOMSCENE1putboththealphabetsoupan`, `B-c25-D-TASK-LIVINGROOMSCENE2putboththealphabetsoupan`, `B-c13-D-TASK-LIVINGROOMSCENE2putboththealphabetsoupan`, `B-c25-D-TASK-LIVINGROOMSCENE2putboththecreamcheesebox`, `B-c13-D-TASK-LIVINGROOMSCENE2putboththecreamcheesebox`, `B-c25-D-TASK-LIVINGROOMSCENE5putthewhitemugontheleftp`, `B-c13-D-TASK-LIVINGROOMSCENE5putthewhitemugontheleftp`, `B-c25-D-TASK-LIVINGROOMSCENE6putthewhitemugontheplate`, `B-c13-D-TASK-LIVINGROOMSCENE6putthewhitemugontheplate`, `B-c25-D-TASK-STUDYSCENE1pickupthebookandplaceitintheb`, `B-c13-D-TASK-STUDYSCENE1pickupthebookandplaceitintheb`


## 5. 頁數（實測，`/tmp` 中的建置，pdftotext 與逐頁 70/120 dpi 檢視）

| 部分 | 起始頁 | 實測篇幅（約） | 預算 |
|---|---|---|---|
| 摘要 + §1 引言（含前例） | 1 | 約 1.25 頁 | 1 |
| §2 研究設計 | 2 | 約 1.1 頁 | 1.5 |
| §3 RQ1（含圖 1） | 3 | 0.9 頁 | 1 |
| §4 RQ2（含圖 2） | 4（左欄） | 1.1 頁 | 1.25 |
| §5 RQ3（含圖 3、表 3、表 4） | 5 | 2.2 頁 | 2.5 |
| §6 限制與結論（含 Code、AI 聲明） | 7 | 0.7 頁 | 0.75 |
| References | 8 | 1 頁 | — |
| 附錄 A–I | 9–19 | 約 10.5 頁 | 目標 ≤ 9 |

（以下是第一次建置時的位置。目前版本的位置見第 8 節。）AI 聲明在第 8 頁左欄結束；References 從第 8 頁右欄開始；全文 19 頁。主文各節起始頁：§1 1、§2 2、§3 3（右欄）、§4 4（左欄）、§5 5（5.3 在 6、5.4 與 5.5 在 7）、§6 7。附錄起始頁：A 9、B 10、C 10、D 11、E 13、F 13、G 15、H 17、I 17。附錄約 10.5 頁，仍高於「目標 ≤ 9」；縮減需刪去舊報告的表格，與「舊內容不遺失」衝突，故保留。


## 6. 驗證後修正紀錄（2026-12-17）

依兩份驗證（`docs/experiments/05_audit/v3_report_numbers.md`、`v3_report_exam.md`）修正。每一項列出舊文與新文（巨集以 id 表示）。

| # | 位置 | 舊文 | 新文 |
|---|---|---|---|
| 1 | 摘要 RQ2 | yet fusing them gave a limited gain (pre-registered; `N-G-dfusion`) | yet the fusion gain is limited (below 3 points; pre-registered, `N-G-dfusion`) |
| 2 | 表 1 第 2 列 | but fusing them gave a limited gain | but the gain from fusing them is limited (below δ) |
| 3 | 摘要 RQ2 | ... costs `A-c13-R-M4` (first quarter) and `A-c25-R-M4` (mid-episode) for a monitor without images, and the monitor with images does not lose more (K = `A-c13-K`; K is not a visual gain) | ... costs a monitor without images `A-c13-R-M4` and `A-c25-R-M4` (first quarter, mid-episode); one with images is not shown to lose more（刪去未定義的 K） |
| 4 | 摘要 RQ3 | For an outcome-controlled swap the mechanism is not judged by a rule fixed in advance: in the low-mismatch half the difference D is ... | Whether the donor run's outcome matters is not judged (rule fixed in advance): D, same- minus opposite-outcome donor frames, is `B-c25-LOWMIS-D` [..] in the low-mismatch half ...（定義 D） |
| 5 | 摘要狀態句 | The fusion and vision tests in the first quarter were pre-registered; the rest is exploratory ... | The first-quarter fusion and vision tests and the random swap were pre-registered; the rest is exploratory, on the same rollouts. |
| 6 | 摘要 RQ1 | RQ1: pooled comparisons are mostly cross-task. ... In this reproduction the ranking is sensitive to the pairing. | RQ1: ActProbe leads ... on pooled pairs, mostly cross-task, but by −0.0 on same-task pairs; ... In this reproduction the ranking of SAFE-LSTM and STAC-Single is sensitive to the pairing.（摘要原始碼字數 286 → 約 249） |
| 7 | §1 第 3 段 | is not above the monitor M4 ... lowers it by `N-G-swap-25` [..] | is not established above the monitor M4 ... (..., which cannot be distinguished from zero), yet ... changes its within-scene AUROC by `N-G-swap-25` [..] |
| 8 | §3 | Two sensitivities keep the direction: task-equal weighting gives `S-UNS-MACRO-MEAN` ... | Two sensitivities keep the sign of the point estimate: task-equal weighting gives `S-UNS-MACRO-MEAN` ..., whose interval contains zero, ... |
| 9 | §3 與 App. C.4 | reproduces the published values (`S-STAC-RMEAN-SEEN` / `S-STAC-RMEAN-UNS`) | 同句加「; not pre-specified, descriptive」 |
| 10 | §4 | disagree on 38.6 % of the pairs against 29.4 % | disagree on 38.6 % of the pairs in the first quarter, against 29.4 %（恢復舊 367 行限定詞） |
| 11 | §4 式 (2) | K_i, L_j | 𝒦_i, ℒ_j（避免與 K = R(M7) − R(M4) 同名） |
| 12 | §5.1 | tell the same story at both cutoffs | establish no gain from images within a scene at either cutoff |
| 13 | §5.3 | （M6 對照句在 Formal reading 之前）... and M6 ... gives D exactly `B-c25-M6-D` | 移到 Formal reading 段之後：「As a control, M6 ... gives D exactly `B-c25-M6-D` ... With the reading above, at c = 25 for M7 Matched is ...」 |
| 14 | 表 3 | 圖說在表下：Analysis B (exploratory; mechanism not judged at c = 25 ...) | 圖說移到表上，開頭為「By the rule fixed in advance the mechanism is not judged at c = 25 (nor at c = 13)」，並加 SmolVLA、2,000 次場景重抽 |
| 15 | §5.3 | At c = 13, D is `B-c13-D`. | ..., which cannot be distinguished from zero. |
| 16 | §5.4 | ... so `P-PI05-B-SCENES` scenes have two failures and two successes. | 加「(counts not pre-specified, descriptive)」 |
| 17 | §6 結論 RQ1 | Pooled comparisons of failure detectors are mostly cross-task | In the settings examined here, pooled comparisons ... |
| 18 | §6 結論 RQ2 | Replacing a run's score ... costs every monitor something, so the score of the run itself has value. The monitor with images does not lose more, and this value cannot be attributed to the images. | R is positive for M4, M6 and M7 at both cutoffs. At mid-episode the formal reading is that the score of the run itself has value but cannot be attributed to the extra images; in the first quarter only M6 keeps most of its cross-scene ordering, and the negative K there is only described.（第 2 列只用於 c = 25） |
| 19 | §6 建議 (1) | report a task-prior baseline and a same-task metric. | ... a same-task metric on rollouts that are still running, with task-level intervals. |
| 20 | AI 聲明 | Every result was recomputed by an independent agent, and the numbers in this report are printed from the verified result tables. | Every result of the complementarity study, its follow-up and the v3 analyses was recomputed by an independent agent and is printed from the verified result tables; the numbers of the earlier audit, LEVELS and the world-action-model study are copied from the previous report, where they were audited against the result files. |
| 21 | App. A 分析 B 段 | （先列 D 的下界，段末才寫）The fourth row applies at both cutoffs. | 段首：By the rule fixed in advance the mechanism is not judged at c = 25; the fourth row applies at both cutoffs. |
| 22 | App. I.3 開頭 | （無） | By the rule fixed in advance the mechanism is not judged at c = 25 (App. A); D and the Matched, Reversed and Shared AUROCs are built with the true outcomes and are not deployable. |
| 23 | 表 tab:b-sens 圖說 | Analysis B: sensitivities of D ... (descriptive; ...) | Mechanism not judged at c = 25 (rule fixed in advance). ... (exploratory, fixed in the v3 specification, unless marked; ...) |
| 24 | 表 tab:b-task 圖說 | (point estimates; descriptive, unstable ...) | Mechanism not judged at c = 25 (rule fixed in advance). ... (point estimates; not pre-specified, descriptive; unstable ...) |
| 25 | 表 tab:a-sens 圖說 | Sensitivity of K (descriptive). | Sensitivity of K (exploratory, fixed in the v3 specification, unless marked; K is not a visual gain). |
| 26 | 圖 1、2、3 圖說 | 缺輸入、時間窗、環境步數 | 圖 1 加 7 seen / 3 unseen、兩方法的輸入、29 to 104 calls；圖 2、3 加 M4/M6/M7 的輸入與 130 / 250 environment steps |
| 27 | 表 2 | 欄寬 0.37 / 0.40（overfull 7.2 pt） | 欄寬 0.36 / 0.38；最終 log 無 overfull |
| 28 | §1 Precedents、貢獻 (i) | ActProbe 與 Sentinel 的訊號細節；貢獻 (i) 的「with both a rollout-level and a task-level interval」 | 縮短（細節仍在 §2 Monitors、§3 與 App. C）；為壓縮引言篇幅 |
| 29 | App. F | 漏掉舊 §7 的兩段 | 恢復（見第 2 部分第 12 項） |

## 7. 第二輪查核後的潤飾（2026-12-17 19:54，主流程）

兩位查核者在第二輪都判定通過，只留下小問題。以下是對 `docs/report/main.tex` 的處理；沒有任何數字改變；新出現的表格數字都由巨集印出，§3 補回的 −3.6 照抄舊報告第 191 行。

| 位置 | 改動 | 原因 |
|---|---|---|
| 摘要 RQ1 | 「ActProbe leads ... by +9.2 ... but by −0.0 on same-task pairs」改為「over nine published cells, ActProbe's mean lead ... is +9.2 on pooled pairs ... and −0.0 among same-task rollouts still running」；同任務差值後加「(negative with the tasks fixed; the task-level interval contains zero)」 | 補回舊報告的限定語（九格平均、仍在執行的 rollout）；兩種區間都要交代 |
| 摘要 RQ2 | 加「in the first quarter」 | ΔFusion 的正式讀法只適用第一個四分之一 |
| 摘要 RQ3 | 合併值 D 後加「an artificial contrast built with the true outcomes and not a deployable score」 | 規則 5（B） |
| 表 1 | 「(below δ)」改為「in the first quarter ... (below 3 points)」；「a frame swap lowers M7」加「at mid-episode」 | δ 在第 2 節才定義；c = 13 的換圖無法與 0 區分 |
| §3 ActProbe 段 | 補回「−3.6 without the two OpenVLA cells, where the consistency error carries no signal」 | 舊報告原句的限定語 |
| §4 式 (2) | Peer 獨立成一行 | 原式超出欄寬約 6 pt |
| §4 Results | 加上 c = 25 的 Own(M7) − Own(M4) 與 Peer(M7) − Peer(M4)（`A-c25-OWN7m4`、`A-c25-PEER7m4`） | 規格要求每個 K 旁邊都列出水準 |
| 附錄 A 兩張解讀表 | 「do not call non-significant equivalent」改為「do not call an indistinguishable difference equivalent」 | 沒有做顯著性檢定 |
| 附錄 F Reading 段 | 補上兩句之間漏掉的空格 | 排版 |
| 表 3 | 列標籤縮短（Original (natural)、D, all pairs、Action dist., Rev. − Mat. 等），縮寫寫進表說 | 表格在印刷尺寸下字太小 |

沒有處理的項目：

- 附錄 G 的「No D, restricted or not, is clearly positive」是舊報告的原句，依「舊內容原文保留」維持不變。
- 摘要約 270 字、附錄約 10.5 頁，都超過原先的目標；兩者不是硬性限制，為了保留舊報告的內容與摘要的限定語而不再刪減。
- 附錄的表 16、17 字仍偏小。
- 第 3 部分漏列的幾個正文數字，來源如下：「five of six」（舊報告第 386 行）、「mid-November 2026」（`related_work.md` 的時間線）、「five scene-disjoint folds」與「three training seeds」（舊報告第 120、535 行）、「of 10 versions」（`A-c13-K-LOTO-NNEG` 的 quantity 欄）。
- 第 5 部分的頁數以查核者的實測為準（`docs/experiments/05_audit/v3_report_exam.md`）：標題＋摘要＋§1 1.32、§2 1.18、§3 0.80、§5 2.46、§6 0.59 頁。

重建後共 19 頁；「Statement on AI assistance」在第 8 頁結束，References 從第 8 頁開始；log 沒有 overfull 與未定義的引用。

## 8. 最後一輪檢查後的修正（2026-12-17 20:04，主流程）

`docs/experiments/05_audit/v3_y6_final.md` 檢查了第 7 節的修改與完整性，兩部分都通過，共 9 個小問題。處理如下。這些修正之後沒有再請另一個 agent 複核；我自己重建、比對了各頁文字並看過改動的頁面。

| 位置 | 改動 | 原因 |
|---|---|---|
| 摘要 RQ1 | 「the task-level interval contains zero」改為「the task-level interval, not pre-specified, contains zero」 | 任務層級的區間不是事先指定的，摘要也要標明 |
| 第 5 節標題前 | 加一個強制換欄（`\newpage`，附註解） | 第 4 節結尾下方放不下第 5 節的標題，LaTeX 把空白撐在第 5 頁左欄中間。換欄後空白在欄底；其餘 18 頁的文字不變 |
| 附錄 D 的 Data 段 | 句尾加「15,500 own rollouts in total」 | 舊摘要的這個總數在改寫後消失；12,500 + 1,500 + 1,500 = 15,500 |

第 2 部分的補充（舊附錄文字中沒有逐條列出的改動）：

- 表 `tab:p2pairing` 的表說加了「(not the $D$ of analysis B)」，避免與分析 B 的 D 混淆。
- 附錄各節的標題依新結構改寫（見第 1 部分）；部分浮動體的位置參數由 `[t]` 改為 `[h]`。

第 4 部分的補充：第 7 節在 §4 新增兩個 id，`A-c25-OWN7m4` 與 `A-c25-PEER7m4`（已由 `v3_y6_final.md` 重算）。目前 `main.tex` 共 643 處巨集呼叫、379 個 id。

目前版本的頁面位置：全文 19 頁；§1 在第 1 頁、§2 第 2 頁、§3 第 3 頁、§4 第 4 頁、§5 第 5 頁（5.3 在第 6 頁，5.4 與 5.5 在第 7 頁）、§6 第 8 頁。AI 聲明從第 8 頁左欄開始，在右欄上方結束；References 接在其後，從第 8 頁右欄開始。附錄起始頁：A 9、B 9、C 10、D 12、E 13、F 13、G 15、H 17、I 17。log 沒有 overfull 與未定義的引用。

## 9. 第 10 節補充分析放進附錄（2026-12-18 01:28，報告步驟 pg_report）

**地位：四項都是 not pre-specified、看過 v3 結果之後才提出、只作描述；不改變任何已寫定的判讀。** 規則見 `docs/plan/PLAN_1223_V3.md` 第 10 節，結果與讀法見 [`progress.md`](progress.md)。只改附錄；摘要與第 1–6 節的原始碼一字未改（`git diff` 中 `\appendix` 之前只多了導言區的一行 `\input{v3_progress_numbers}` 與其註解）。海報、`docs/poster/`、`docs/report/v3_numbers.tex` 都沒有改。

**巨集。** 新程式 `complementarity/scripts/v3_progress_numbers.py`（只用標準函式庫，import `v3_report_numbers.py` 的格式、進位與 `macros()`，不修改它）只讀 `audit/results/final_1223_v3/progress/progress_table.csv`，寫出 `docs/report/v3_progress_numbers.tex`：293 個 `PG-` id、1,284 個 `\VthreeDef`，欄位與格式和 `v3_numbers.tex` 給 `main_table.csv` 的列相同；檔頭記錄來源表的 sha256。`--check` 在記憶體中重新產生並比對、用第二條程式路徑（`csv.reader`、`'%.nf'`）重推每一個巨集、確認沒有 id 與 `v3_numbers.tex`（723 個 id）重複、確認 `main.tex` 用到的每個 `PG-` 欄位都有定義，並確認兩份 `v3_numbers.tex` 相同。`main.tex` 在 `\input{v3_numbers}` 之後加 `\input{v3_progress_numbers}`；用到未定義的 id 仍由 `\VthreeGet` 的 `\PackageError` 讓編譯失敗（已用一個假 id 測過）。`docs/report/v3_numbers.tex` 與 `docs/poster/v3_numbers.tex` 的 sha256 在改動前後都是 `3673aa58574d9ae29386bd0591674d21568a261257cce8c56c5f49dfa89334c3`。

**新增的段落與表（頁碼是新的 PDF）。** 每一段與每一張表都標明「not pre-specified; added after the v3 results were seen; descriptive」。

| 位置 | 內容 | 用到的 `PG-` id |
|---|---|---|
| 附錄 A，段落「Additions after v3」（第 9–10 頁） | 地位、規格（第 10 節，數字之前 commit）、讀法用詞；(b) 的步驟 0–7 與 (a) 的順序規則（門檻 50、20 個場景、5 points、一半）；(d) 的列入規則 | 無（只有定義） |
| 附錄 A，表 7 `tab:exclude`「What the intervals exclude」（第 10 頁）與其後一段 | 六個列入的比較：c、值與 95% 區間、X₉₅、兩個預先約定主要結果的 X₉₇.₅、是否達到 δ；圖說列配對 / 場景數；段落是第 10.6 節的措辭（含全部限定詞、δ = 3 points 不能排除的兩列、任務層級區間不涵蓋），以及規則不列入的 c = 25 M6 − M4（lower） | `PG-d-{G-dfusion,G-dvision,A-13-wi-M6mM4,A-13-wi-M7mM4,A-25-wi-M7mM6,A-25-wi-M7mM4}-{VALUE,X}`、`PG-d-G-{dfusion,dvision}-X975`、`PG-d-G-dfusion-{NPAIRS,NSCENES}`、`PG-d-A-25-wi-M7mM4-{NPAIRS,NSCENES}`、`PG-d-A-25-wi-M6mM4-VALUE` |
| 附錄 B，表 8（時間線，第 11 頁） | 加一列：18 Dec, 00:41，四項描述性補充的規格在數字之前 commit；同一天計算並獨立重算 | 無 |
| 附錄 G.4，段落「Progress-matched pairs」（第 17 頁）與表 16 `tab:progress`（table*，第 18 頁） | 第 10.2 節的定義（m_path、m_last5、σ 用折外場景、g、NEAR / NEAR3 / NEAR-L5 / FAR、門檻只在全樣本算一次）；表 16 上半是 c = 25 的八個分數 × ALL、NEAR、NEAR − ALL、NEAR3、NEAR-L5、FAR，加上 ALL 與 NEAR 上的三個監控器差值與各集合的配對 / 場景 / 任務數；下半是 c = 13 的 ALL、NEAR、NEAR − ALL（只並列）；之後是讀法（依步驟 0–7，逐字照綁定措辭）、Caution（−m_last5 在 NEAR 上仍高於 50）與 Limits | `PG-b-c25-*`（八個分數 × 六個集合、`NEAR-M7mM4` 等、各集合計數）、`PG-b-c13-*`（ALL、NEAR、NEAR − ALL、監控器差值、ALL / NEAR 計數） |
| 附錄 G.4，段落「Motion score under score replacement」（第 17 頁）與表 17 `tab:motion-a`（table*，第 19 頁） | 兩個動作量分數在兩個時點的 Own、Peer、R，並列 M4、M7（用 `main_table` 的 A 巨集）；R(M4) − R(動作量)、R(M7) − R(動作量)（兩個動作量分數）；讀法與限制 | `PG-c-c{13,25}-{OWN,PEER,R}-{MOTION,MOTIONL5}`、`PG-c-c{13,25}-RM{4,7}mRMOTION{,L5}`、`PG-c-c{13,25}-{NPAIRS,NSCENES}`、`PG-c-c25-NTASKS`；M4、M7 用 `A-c{13,25}-{OWN,PEER,R}-M{4,7}` |
| 附錄 I.3（B），段落「Donor motion difference」（第 21 頁）與表 24 `tab:donor`（第 22 頁） | 開頭是「依事先寫定的規則 c = 25 的機制暫不判定，這項分箱不改變它」；分箱定義；檢查（合併列重現表 3 的 D 與逐對 Matched、Reversed；M6 每一箱 D 恰好為 0）；唯一的讀法句；T1 的小 D 不歸給任何一種解釋；限制（沒有區間、每箱配對數少於低錯配的一半、動作量差只是代理、動得相近的 donor 成敗相關內容也相近、人為對照不能部署）；表 24 是兩個時點的 T1、T2、T3 與合併列：D、平均 g、組合、配對、場景、任務 | `PG-a-c{13,25}-{T1,T2,T3,ALL}-{D,MEANG,NQUADS,NPAIRS,NSCENES,NTASKS}`、`PG-a-c{13,25}-M6-MAXABSD`；另用 `B-c25-LOWMIS-D` 的配對數 |

另外只加了兩個不印出文字的標籤：G.4 的 `\label{app:motion}` 與 I.3 的 `\label{app:v3b}`。

**正文的一句指標：沒有保留。** 在 §5.3「... such as task progress or object positions.」之後試加「A descriptive split of D by the motion difference of the two donors, added after these results, is in App. I.」。加上後第 1–6 頁的文字不變，但第 7 頁多出一行，表 4（Reading A and B together）被擠到第 8 頁，第 8 頁的結論與 AI 聲明也跟著往後移，違反「表 4 留在原來的頁面、浮動體位置不能變差」的條件，所以拿掉。拿掉後第 1–7 頁的文字（pdftotext）與改動前的建置逐字相同；第 8 頁只有參考文獻的反向頁碼（backref，例如「2, 10」變成「2, 11」）因為附錄變長而不同。

**頁數與版面。** 全文 22 頁（原 19 頁）。正文仍在第 8 頁結束：「Statement on AI assistance」從第 8 頁左欄開始，在右欄上方結束，References 接在其後；表 4 仍在第 7 頁。附錄起始頁：A 9、B 10、C 11、D 12、E 13、F 14、G 15（G.4 在 17）、H 19、I 20。新表都在欄內或跨兩欄（兩張 table*），沒有縮放；數字區間沿用 `\ci` 的 `\scriptsize`（7 pt），與其他附錄表相同。log 沒有未定義的引用或參照，沒有 overfull；另把 `\hfuzz` 設為 0.1 pt 建一份副本，也沒有 overfull。第 9–11、16–22 頁以 100 dpi 逐頁看過。附錄的表號因新增四張表而往後移；正文的表 1–4 不變。

**巨集數量。** `main.tex` 的巨集呼叫：舊 643 處、379 個 id；新 896 處、580 個 id。新增的 253 處中，240 處是 `PG-` 巨集（199 個 id），13 處是 `main_table` 的 A 巨集（表 17 的 M4、M7 列；其中 `A-c13-OWN-M7`、`A-c25-OWN-M7` 之前沒有用過）。

### 9.1 兩份獨立查核與其後的修正（2026-12-18 01:39，主流程）

這一節的新段落由兩個 agent 各自獨立查核（查核的 commit 是 `becf9ec`），兩份都通過，沒有 blocker 或 major：

- [`../05_audit/v3_progress_report_numbers.md`](../05_audit/v3_progress_report_numbers.md)：數字、建置與完整性。自寫的格式化程式重算 `v3_progress_numbers.tex` 的 1,284 個巨集，全部一致；`main.tex` 的 7 個改動區塊都在允許範圍內；新增段落的 253 處巨集呼叫逐一核對；重建的 PDF 與 `docs/report.pdf` 文字相同；第 1–7 頁文字與 `9c1b141` 相同，第 8 頁只有參考文獻後面的頁碼不同；海報與既有結果的數值沒有變動。1 個 minor、3 個 nit。
- [`../05_audit/v3_progress_report_exam.md`](../05_audit/v3_progress_report_exam.md)：措辭、規則與版面。依 `progress_table.csv` 的區間重新套用 (b) 的步驟 0–7、(a) 的順序規則與 (d) 的列入規則，結果都與報告相同；地位標示、限制與版面都符合。6 個 minor。

依這些小問題，主流程改了附錄的六處文字（沒有新增或更動任何巨集呼叫，數字不變）：

| 位置 | 修改 | 來源 |
|---|---|---|
| G.4「Progress-matched pairs」第一句之後 | 加一句：No reading fixed earlier changes; whether images help in use is answered only by the natural-input M7 − M4, which is not established. | numbers 的 minor |
| G.4 同一段，分數的說明 | 原句讀起來像 M4、M6、M7 不是 running max、SAFE-LSTM 與 ActProbe 沒有對 seed 平均。改為：監控器分數都是 calls 0..c−1 的 running max；學習式監控器的配對值對三個 training seed 平均（M4、M6、M7 用各自的三個 seed，SAFE-LSTM 與 ActProbe 用 seed 0–2）；STAC-Single 與動作量分數沒有 seed。 | exam 的 minor |
| G.4 同一段，ALL 欄的出處 | 原句只指向表 `tab:comp` 與 `tab:p2pairing`，但 ActProbe 與動作量的值不在那兩張表。改為：那兩張表與上一段的動作量數值；ActProbe 的值在第一階段的結果檔。 | exam 的 minor |
| 表 16 `tab:progress` 的圖說 | 加：c = 13 的其他子集在結果檔中。 | numbers 的 nit |
| 表 17 `tab:motion-a` 的圖說 | 加：M6、SAFE-LSTM、STAC-Single 的 R 在表 `tab:a-more`。 | exam 的 minor |
| 附錄 A，(d) 的段落 | 「which is lower」改為「whose difference is below zero」（補充分析的用詞只有 above、below、cannot be distinguished）。 | exam 的 minor |

沒有採用的一項：`tab:donor` 沒有列帶正負號的平均動作量差（`PG-a-*-MEANSIGNED`），平均 g 印三位小數而 `progress.md` 印兩位。兩者進位一致，查核者也註明不需要改。

修改後重建：22 頁；log 沒有未定義的引用；把 `\hfuzz` 調到 0.1 pt 的副本沒有 overfull。第 1–8 頁的文字與修改前相同，「Statement on AI assistance」仍在第 8 頁結束，References 接在其後。附錄各節的起始頁不變（A 9、B 10、C 11、D 12、E 13、F 14、G 15、G.4 在 17、H 19、I 20）；G.4 的文字變長，「Motion score under score replacement」這一段由第 17 頁移到第 18 頁，表 16、17、24 仍在第 18、19、22 頁。巨集數量不變（896 處、580 個 id）；`v3_progress_numbers.py --check` 與 `v3_report_numbers.py --check` 都通過，兩份 `v3_numbers.tex` 的 sha256 仍是 `3673aa58…`。

**這六處修改之後沒有再請另一個 agent 複核**；主流程自己重建，並逐頁看過第 10、17–19、22 頁。
