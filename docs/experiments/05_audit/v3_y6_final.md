# v3 Y6 最終查核

## 完整性

查核者：獨立查核（v3_y6_final_integrity）。查核時間：2026-12-17 19:45–20:01（台北時間，`TZ=Asia/Taipei date`）。查核對象：HEAD `5332378`，與 phase 2 結束時的 commit `7d653bc` 比較。本節只讀檔案、在暫存目錄建置；除本檔外沒有修改任何追蹤中的檔案。

**結論：通過（無 blocker、無 major；2 個 minor）。**

### 1. 自 7d653bc 以來變更的既有檔案

`git diff --name-status 7d653bc HEAD`：143 個檔案，其中 133 個新增（A）、10 個修改（M），沒有刪除或改名。

修改的 10 個檔案全部在允許清單內：`README.md`、`complementarity/README.md`、`docs/experiments/README.md`、`docs/progress/STATUS.md`、`docs/report/main.tex`、`docs/report/main.bib`、`docs/report.pdf`、`docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png`。

- `docs/report/main.bib`：+60 / −0，只有新增（末尾 7 個 entry 與一段註解），沒有刪除或改動既有行。
- `complementarity/README.md`：+69 / −0。`docs/progress/STATUS.md`：只刪去舊的「最後更新」一行。`README.md` 與 `docs/experiments/README.md` 的刪除行只是目錄說明、引用區塊標題與索引頁開頭的改寫，不涉及數字。
- `docs/experiments/09_phase2_summary/`：未變更。
- 受保護路徑：`git diff --name-status 7d653bc HEAD -- audit/results complementarity/results docs/plan`，排除 `audit/results/final_1223_v3/` 後只剩 `A docs/plan/PLAN_1223_V3.md`。`audit/results/` 其他目錄、`complementarity/results/`、`docs/plan/` 其餘檔案都與 7d653bc 相同。
- `docs/archive/report_v2_7d653bc.pdf`、`poster_v2_7d653bc.pdf` 與 `git show 7d653bc:docs/report.pdf`、`:docs/poster.pdf` 的 sha256 相同（逐位元組一致）。

### 2. 舊報告內容是否保留

寫了一支只用標準函式庫的程式（放在暫存目錄，不入庫）：

1. 從 `git show 7d653bc:docs/report/main.tex` 取 `\begin{document}` 之後的全文（章節、表格、圖說、舊附錄），去掉註解、`\label`/`\ref`/`\cite`/`\includegraphics`、尺寸參數與欄寬設定，把 `{,}` 換成千分位逗號。
2. 新的 `docs/report/main.tex` 先用 `docs/report/v3_numbers.tex` 的定義展開 `\V`、`\Vci`、`\Vlo`、`\Vhi`、`\Vnp`、`\Vns`、`\Vnt`，再做同樣的清理。
3. 抽出所有數字 token，比較兩邊的出現次數（multiset）；再把舊文切成句子，正規化後在新文中找原句，找不到的列出最相近的新句與 word diff，並逐句比對帶正負號的數字。

結果：

- 舊文 1,042 個數字 token（460 種），新文 2,254 個。新文出現次數少於舊文的只有兩個：`15,500`（舊摘要第 (3) 點）與 `6.3`（舊摘要第 (4) 點的 "+6.3 same-task"；App. E 的 "$+6.3$ same-task" 原句仍保留）。兩者都是 `report_map.md` 第 2 部分第 2、3 項宣告刪除的舊摘要句子。**沒有任何舊數字被改值**：逐句比對中，凡能在新文找到對應句者，數字（含正負號、區間端點）全部一致；巨集輸出的值（例如 `P2:G-stac-13/25` 的 60.7 [56.1, 65.0]、75.5 [70.8, 80.0]，以及 App. F 恢復段落的 −6.4、+3.3、+0.3、−18.8、−1.7、−3.1）與舊文字面值相同。
- 舊文 357 句中有 79 句找不到逐字原句。逐一核對：
  - 相似度 < 0.85 的句子都屬於舊摘要 (1)–(7)、舊引言、舊貢獻列表、舊結論、舊建議 (1)–(4)、舊 AI 聲明與舊 §2 Data/Baselines 段，分別對應 `report_map.md` 第 2 部分第 2–9、11、13、14 項及第 1 部分的節次對照（Data、Baselines 併入新 §2，內容與數字仍在：commit `bcdd52d`、27 checkpoints、五個設定、lookup table 與 STAC-Single 的定義）。
  - 相似度 ≥ 0.85 的句子只差交叉引用（Sec.→App.）、時態（separate→separated、roll→rolled、ask→asked、test→tested）、浮動體位置 `[t]`→`[h]`、段首（加 `\paragraph{Limitations.}`、"Its"→"This"）、"It"→"ActProbe"，以及節標題（例如 "Audit of the Evaluation"→"Evaluation audit: details"、"Replicated Scenes"→"Replicated scenes: details"、"Exploratory follow-up: what does vision add beyond actions?"→"Vision beyond actions (exploratory follow-up)"）。
- 未宣告的變動只找到一處（見 minor 1）；沒有未宣告的內容遺失。

### 3. 產生的檔案是否最新、未被手改

- `python3 -B complementarity/scripts/v3_report_numbers.py --check`：「3319 macros re-derived on a second code path, all equal; both copies identical and current」，exit 0。
- `docs/report/v3_numbers.tex` 與 `docs/poster/v3_numbers.tex` 完全相同（`cmp`）。
- `fig_v3_safe.pdf`、`fig_v3_replacement.pdf`、`fig_v3_visual.pdf` 在 `docs/report/fig/` 與 `docs/poster/fig/` 的兩份都與 `audit/results/final_1223_v3/report_figs/` 逐位元組相同。
- `audit/results/final_1223_v3/main_table.csv` 與 `git show cf1bea2:` 的版本相同；`complementarity/results/09_phase2_summary/official_table.csv` 與 `git show 7d653bc:` 的版本相同。
- 另外在暫存目錄以 `build_docs.sh` 的同一命令列重建報告與海報：`pdftotext -layout` 的輸出與 repository 中的 `docs/report.pdf`（19 頁）、`docs/poster.pdf`（1 頁 A0）完全相同，表示已提交的 PDF 對應目前的原始碼。

### 4. 私人識別資訊

用私人樣式檔（`grep -f`，樣式不在此引用）掃描：

| 對象 | 命中 |
|---|---|
| 自 7d653bc 起新增或修改的 143 個檔案（文字檔直接掃；兩個 `.csv.gz` 解壓後掃） | 0 |
| `docs/report.pdf`、`docs/poster.pdf`、兩份 archive PDF：pdftotext、pdfinfo、pdfinfo -meta（XMP）、strings | 0 |
| 同四份 PDF 解壓所有 FlateDecode stream 後再掃 | 0 |
| 報告與海報 `fig/` 下所有 figure PDF（含三張 v3 圖）：同上四種方式；三張 v3 圖另解壓 stream 後掃 | 0 |
| `docs/poster_preview.png`（strings） | 0 |

以下只列位置，不作判斷（前幾輪稽核已接受，由作者決定）：

- 公開 repository 網址：`docs/report/main.tex` 第 348 行（Code 段，`\url`，PDF 中出現 2 次文字片段，因斷行）；`docs/poster/poster.tex` 第 222 行（Code 欄）。`main.bib` 中另有 `extendsafe` 的第三方 GitHub 網址（第 136 行），不是本專案的網址。
- GPU 型號：`docs/report/main.tex` 第 246 行（§5.1 成本句）、第 719 行（表 tab:comp 下方成本列）、第 739 行（App. F 成本句）；三處都沿用舊報告已有的寫法（舊版共 3 處）。海報沒有出現 GPU 型號。

### 5. Repository 狀態

- 工作目錄乾淨（`git status --porcelain` 為空，包括未追蹤檔）。
- `git fetch` 後 HEAD 與 `origin/main` 都是 `5332378`。
- 伺服器共享磁碟上的 mirror checkout：經由 hosts 設定中的主機 ssh 查詢，`git log --oneline -1` 為 `5332378`，`git status --porcelain` 為空。
- 自 7d653bc 起沒有新增或修改超過 3 MB 的檔案；最大的三個約 0.79 MB、0.73 MB、0.65 MB。

### 6. 參考文獻

- `main.tex` 的 24 個 `\cite` key 全部在 `main.bib` 中，`main.bib` 也沒有未被引用的 entry。
- v3 新增的 7 個 key（`extendsafe`、`calvla`、`streaming`、`frozenvla`、`egooddball`、`introspective`、`smokefire`）在 `docs/experiments/10_final_v3/related_work.md` 中都標為「已驗證」。
- 引用句與 related_work.md「可寫」句的比較：
  - 第 103 行 `extendsafe`：省去 "MLP and LSTM"，其餘相同，不更強。
  - 第 103 行 `streaming`：與可寫句相同（英式拼字）。
  - 第 103 行 `frozenvla`：省去 "to rule out task-identity and elapsed-time shortcuts"，較弱。
  - 第 103 行 `calvla`：加 "in its training objective"，與 related_work.md 的描述（訓練配對）一致，不更強。
  - 第 419 行 `egooddball`：與可寫句逐字相同；後接本專案做法的描述，沒有評比。
  - 第 420 行 `introspective`、第 421 行 `smokefire`：與可寫句逐字相同；後接本專案做法的描述。
  - 第 417 行 "appeared after mid-November 2026 (arXiv v1 dates)" 與三篇 v1 日期（11-28、12-03、12-15）相符，沒有用日期論證誰先做，也沒有 "first"、"novel"。

### Minor

1. **`docs/report/main.tex` 第 792 行（表 tab:p2pairing 圖說）**：舊圖說 "D $=$ (M6 $-$ M4)$_\mathrm{cross}$ $-$ (M6 $-$ M4)$_\mathrm{within}$; last row: ..." 新版加了 "(not the $D$ of analysis B)"。這是澄清，不改意義，但 `report_map.md` 第 2 部分說「其餘句子都在附錄中逐字保留，只改交叉引用、段首與時態」，沒有列出這一處；浮動體 `[t]`→`[h]` 與節標題改寫也未逐一列出。建議：在 `report_map.md` 第 2 部分末句後補一句「另：表 tab:p2pairing 圖說加 "(not the $D$ of analysis B)" 以免與分析 B 的 D 混淆；附錄的節標題改為新格式（見第 1 部分）；浮動體位置 [t] 改為 [h]。」
2. **`docs/experiments/10_final_v3/report_map.md` 第 2 部分第 2 項**：說舊摘要 (3) 的內容由 App. D 承接，「數字未改」；但 "15,500 own rollouts" 這個數字在新報告中完全不再出現（App. D 只承接 46–59 % 的結論）。刪除本身已宣告，不是內容遺失；建議把該項改為「……內容由 App. D 承接；15,500 這個 rollout 總數不再出現」，讓對照表精確。
