# 舊版文件

這裡保留改寫之前的報告與海報，內容沒有更動。

| 檔案 | 說明 |
|---|---|
| [`report_v2_7d653bc.pdf`](report_v2_7d653bc.pdf) | 第二階段結束時的報告（12 頁），標題 *Revisiting ActProbe: What Do Early Failure Detectors for Robot Policies Actually Measure?* |
| [`poster_v2_7d653bc.pdf`](poster_v2_7d653bc.pdf) | 第二階段結束時的海報（8 個區塊） |
| [`report_v3_97d093f.pdf`](report_v3_97d093f.pdf) | 第三階段（v3）與其補充分析結束時的報告（22 頁），標題 *What Do Multimodal Robot Failure Detectors Actually Learn? Disentangling Task Priors, Scene Difficulty, and Visual Evidence* |
| [`poster_v3_9c1b141.pdf`](poster_v3_9c1b141.pdf) | 第三階段（v3）結束時的海報（A0 一頁），標題同上 |
| [`report_v4_174974c.pdf`](report_v4_174974c.pdf) | 第四階段（V4）定稿的報告（29 頁），標題 *What Does Vision Add Beyond Actions? Understanding Multimodal Failure Detection in Vision-Language-Action Models* |
| [`poster_v4_174974c.pdf`](poster_v4_174974c.pdf) | 第四階段（V4）定稿的海報（A0 一頁），標題同上 |
| [`report_v4d_5e523b9.pdf`](report_v4d_5e523b9.pdf) | V4 交件前診斷回合結束時的報告（35 頁，正文到第 7 頁），標題同上 |
| [`poster_v4d_5e523b9.pdf`](poster_v4d_5e523b9.pdf) | V4 交件前診斷回合結束時的海報（A0 一頁），標題同上 |

兩份 PDF 都是 commit `7d653bc` 的 `docs/report.pdf` 與 `docs/poster.pdf`。對應的 LaTeX 原始檔在同一個 commit 的 `docs/report/` 與 `docs/poster/`：

```
git show 7d653bc:docs/report/main.tex
git show 7d653bc:docs/poster/poster.tex
```

第三階段（v3）之後，`docs/report.pdf` 與 `docs/poster.pdf` 依三個研究問題改寫；舊版的內容（ActProbe 重現、LEVELS、World-Action Model、第二階段的附錄）移到新報告的附錄，數字沒有更動。

V3 的兩份 PDF 分別是最後一次更動它們的 commit 中的檔案：報告是 commit `97d093f` 的 `docs/report.pdf`，海報是 commit `9c1b141` 的 `docs/poster.pdf`（海報在 v3 的補充分析時沒有再改）。對應的 LaTeX 原始檔：

```
git show 97d093f:docs/report/main.tex
git show 9c1b141:docs/poster/poster.tex
```

第四階段（V4）之後，`docs/report.pdf` 與 `docs/poster.pdf` 改用三段講法（為什麼要從同一起點重做、加入影像有沒有幫助、哪些因素可能限制影像的價值），標題改為 *What Does Vision Add Beyond Actions?*，並加入兩項探索性實驗 E1（同起點 Ranking）與 E2（外部方法 ReAP，改寫）。V3 的數字與判讀沒有更動。

V4 定稿的兩份 PDF 是 commit `174974c` 的 `docs/report.pdf` 與 `docs/poster.pdf`（逐位元相同），在交件前的診斷與報告修訂（[`PLAN_1223_V4_DIAG.md`](../plan/PLAN_1223_V4_DIAG.md)）開始之前存下。對應的 LaTeX 原始檔：

```
git show 174974c:docs/report/main.tex
git show 174974c:docs/poster/poster.tex
```

診斷回合時的 `docs/report.pdf` 與 `docs/poster.pdf` 在 V4 定稿之後加入了交件前的事後診斷（探索性）：報告新增附錄 K 與 App. A.1 的未通過結果總表，正文只在摘要、控制狀態與 E1、E2 的段落改寫或加句；海報只改與報告一致所必需的文字。V4 的判定沒有改變。修改清單見 [`diagnostics/summary.md`](../../audit/results/final_1223_v4/diagnostics/summary.md) 第 5 節。

診斷回合結束時的兩份 PDF 是 commit `5e523b9` 的 `docs/report.pdf` 與 `docs/poster.pdf`（逐位元相同），在 Gated Fusion 補充實驗（[`PLAN_GATED_FUSION.md`](../plan/PLAN_GATED_FUSION.md)，凍結後追加的探索性補充）開始之前存下。對應的 LaTeX 原始檔：

```
git show 5e523b9:docs/report/main.tex
git show 5e523b9:docs/poster/poster.tex
```

Gated Fusion 補充實驗結束時的兩份 PDF 是 commit `6242152` 的 `docs/report.pdf` 與 `docs/poster.pdf`（逐位元相同），在報告依四個研究問題改寫、海報重做（[`PLAN_GF_LEARNING.md`](../plan/PLAN_GF_LEARNING.md)）之前封存為 `report_gf_6242152.pdf` 與 `poster_gf_6242152.pdf`。當時的 LaTeX 原始檔：

```
git show 6242152:docs/report/main.tex
git show 6242152:docs/poster/poster.tex
```

2026-12-22 18:30（台北時間）起，`docs/report.pdf` 與 `docs/poster.pdf` 是依四個研究問題改寫的版本（報告原始檔 `docs/report/main.tex`，海報原始檔 `docs/poster/poster.tex` 與 `docs/poster.pptx`）；它們的草稿 `main_rq4.tex`、`poster_v5.tex`、`poster_v5.pptx` 通過獨立查核後換到交付路徑，草稿檔已刪除，留在 git 歷史裡。
