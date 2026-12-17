# 稽核：v3 相關文獻查核（v3_related）

稽核時間：2026-12-17 18:58–19:00（台北時間，`TZ=Asia/Taipei date`）。受稽核的 commit：`7b68a5a`（`docs/experiments/10_final_v3/related_work.md`、`docs/report/main.bib` 末尾 7 個新 entry）。

結論：**通過**。沒有 blocker，沒有 major；有 3 個 minor（見第 4 節）。

## 1. 做法

所有網頁都由我自己重新抓取，用通用的 user agent，請求內沒有任何個人或專案資訊：

- arXiv export API 一次查 10 個 id（取最新版的標題、作者、published／updated、Comments）；
- 每篇的 arXiv 摘要頁（計畫指定的版本，SFF 另抓不帶版本的頁面看 Submission history）與 arXiv HTML 全文（計畫指定版本）；
- extend-SAFE：commit `b2b0f69` 的 `docs/safe_openvla_audit.md` 原始檔，以及 GitHub API 的 commit metadata；
- Sentinel 專案頁（Google Sites）。

比對用我自己寫的程式（HTML 去標籤、空白正規化後做精確字串搜尋；bib 欄位與 API metadata 逐字比對）。

## 2. 逐項結果

| key | 標題／作者與 API 逐字比對 | v1 日期 | 引文在原頁 | 章節 | 「可寫」句是否超出原文 |
|---|---|---|---|---|---|
| `safe` | 相同／相同（7 位） | 2025-06-11；v2 2025-10-30 "NeurIPS 2025 camera ready" | 2 句都找到（v2 HTML） | §3、§6（Results） | 否 |
| `actprobe` | 相同／相同（10 位） | 2026-06-07，只有 v1 | 找到（摘要頁用 "LSTM-MLP"，HTML 用 en dash；與 md 的 hyphen 一致於摘要頁） | Abstract | 否 |
| `stac`（Sentinel） | 相同／相同（7 位） | 2024-10-06；v2 2024-10-10 | 找到（摘要頁） | Abstract | 否 |
| `extendsafe` | 檔案標題 "When Pooled AUC Is Not Early Warning"、檔內日期 2026-09-20；commit 2026-09-22 13:57:09 UTC，訊息 "Publish reviewed audit and deploy GitHub Pages" | — | 找到 | §3.2 "Pooled AUC is dominated by cross-task comparisons" | 否（表內有 MLP、LSTM；OpenVLA-7B LIBERO-10） |
| `calvla` | 相同／相同（1 位） | 2026-10-30，只有 v1；Comments 寫 SPAIS Workshop, CoRL 2026 | 找到 | §2 Method, "Learning from outcomes" | 否 |
| `streaming` | v1 摘要頁標題、作者與 bib 相同（4 位） | v1 2026-11-08 23:17:09 UTC；v2 2026-11-29 21:54:50 UTC | 找到（v1 HTML） | §3（後面緊接 §4） | 否 |
| `frozenvla` | 相同／相同（7 位） | 2026-05-27，只有 v1 | 找到 | §3.3 Deconfounding with Matched Controls | 否（摘要也寫 "same-task, same-timestep matched comparisons"） |
| `disentangle` | 標題相同；既有 entry 作者為縮寫（姓氏與順序正確） | 2026-10-04，只有 v1 | 找到 | §4.3 Evaluation Metrics | 否 |
| `egooddball` | 相同／相同（4 位） | 2026-11-28，只有 v1 | 2 句都找到 | §6 Discussion and Limitations、§4 Audit Protocol | 否（摘要有 "bounds what episode length alone can earn"、"quantify the visual pipeline increment"） |
| `introspective`（WAIT） | 相同／相同（3 位） | 2026-12-03，只有 v1 | 找到 | §5.2 Experiment Setup | 否 |
| `smokefire` | 相同／相同（3 位） | 2026-12-15，只有 v1 | 找到 | Appendix F.3 | 否 |

- 13 句引文（含 SAFE、EgoOddball 各兩句）全部在原頁找到；每句 9–22 個英文字，都少於 25 字。
- 「只有 v1」：我以 API 回傳的最新版號確認（API 回傳 `v1` 即沒有後續版本）。注意：arXiv 的 `abs/<id>v1` 頁面本身不一定列出後續版本（SFF 的 v1 頁只列 v1，不帶版本的頁才列 v2），所以這個判斷不能只看 v1 頁；但 API 的結果與 related_work.md 的說法一致。
- **Sentinel 即 `stac`**：專案頁列出的標題、七位作者與順序、"Conference on Robot Learning (CoRL) 2024" 與 arXiv 2410.04640 完全相同；arXiv Comments 寫著同一個專案頁網址。確認。
- 11 項全部可讀，沒有「未驗證」的項目，所以沒有不該進 bib 的 entry。

## 3. bib、時間線、隱私

- `git diff 69f406e 7b68a5a -- docs/report/main.bib`：只有新增行（60 行），既有 entry 沒有任何字元被改動或刪除。既有 `safe`、`actprobe`、`stac` 的標題與作者和 API 逐字一致。
- 建置：在暫存目錄用 tectonic 建置目前的 `docs/report/main.tex`：rc 0，12 頁；BibTeX 唯一警告是既有的 `empty year in dinov3`。另以 `\nocite{*}` 的測試文件讀入整個 main.bib：rc 0，同樣只有那一個警告，7 個新 entry 都排出。
- 時間線：13 列逐一以 `git log --diff-filter=A`（台北時間）與 `docs/progress/STATUS.md` 核對：bf4f462 12-03 21:06、fcc09f0 12-15 23:28、75a0c71 12-15 23:53、ea90641 12-16 21:45、e0fe559 12-17 00:54、fa20f39 12-17 15:54、b9deb22 12-17 17:38 全部相符；STATUS 的 12-16 04:00、21:55、12-17 02:13、15:54、16:54、18:44 條目都存在且內容相符。檔內日期（RELATED_WORK.md 第 3 行 "2026-11-17/18"、rep/summary.md 第 3 行 "Built 2026-11-20 23:24"、提案標題下 "2026 年 12 月 13 日"）都正確標成「檔內日期」。
- 隱私：commit 的兩個檔案沒有主機名、絕對路徑、使用者名稱、e-mail 或硬體識別。extendsafe 的作者欄是第三方公開的 GitHub 帳號名，不是本專案的識別資訊。兩個檔案都遠小於 3 MB。

## 4. 發現的問題

1. （minor）`egooddball` 的標題經 `ieeenat_fullname` 排版後變成 "Watching or waiting? auditing early warning..."：問號後的 "Auditing" 被轉成小寫。建議在 bib 標題寫成 `{Auditing}`（以及若要保留 "Watching or Waiting" 的大小寫，也加括號）。只影響排版，不影響內容。
2. （minor）related_work.md 第 3 節把 `calvla` 列入「within-task／same-task 的評估……都已出現」的文獻；CalVLA 的同任務、相對時間配對是用在訓練目標（ranking loss），不是評估。這是給組員的筆記，報告的「可寫」句本身沒問題；報告撰寫時不要把 CalVLA 說成使用 within-task 評估。
3. （minor，既有）`disentangle` 的作者只有名字縮寫、`dinov3` 沒有 year；都是本次之前就有，不屬本次變更。

## 5. 原始資料

抓下來的頁面與比對程式留在本機暫存目錄（不進 repository）。
