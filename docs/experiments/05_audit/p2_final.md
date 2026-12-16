# 第二階段交件前的最終查核（P2-final）

**結論（第三次查核，commit `738a63e`）：通過，沒有 blocker，也沒有 major。** 上次的 major N1 已經修好：海報 Code and limits 方框的文字回到 7 行，標題和最後一行都在方框內。上次的 minor n1–n4 與 n6 也改了。數字、25 列回溯、重跑、編譯、版面和清潔度都沒有問題。剩下的只有 minor（見第 2 節），作者可以自己決定要不要改。

查核範圍與前兩次相同：
- `docs/report/main.tex` 與 `docs/report.pdf`：摘要第 (7) 項、第 7 節的 Follow-up 段、Reading、Limitations、Conclusion、AI 協助聲明、附錄 A 與其中的圖表。
- `docs/poster/poster.tex`、`docs/poster.pdf`、`docs/poster_preview.png`：第 8 區塊與底部兩個方框。
- `README.md`、`complementarity/README.md`、`docs/experiments/README.md` 的第二階段部分。
- `09_phase2_summary/summary.md`、正式結果表與圖。
- 以上各處與 `06_pairing`、`07_one_update`、`08_second_policy`、追加約定和更動紀錄 1–5 是否一致。

查核用的程式都是自己寫的，沒有加入版本控制，放在本機的 scratch 目錄與 server 的 `$COMP_WORK/audit_tmp/p2_final/`。除了本檔，我沒有改動任何追蹤中的檔案，也沒有使用 GPU。

## 1. 查了什麼、結果如何

| 檢查 | 結果 |
|---|---|
| 上次的 N1 與 minor | **N1 已改好**：Code 方框那段回到 7 行，用 80 dpi 的裁切圖看過，標題和「reported.」都在淡色方框內。**n1**：海報結論框改成「SmolVLA: …」。**n2**：改成「at $c = 25$」。**n3**：A.3 加了「so prediction P1 did not hold」，與 `D-diag-P1` 的「did not hold」一致。**n4**：「Listed, not interpreted (a check failed)」移到段首，並寫成「log-loss difference, stale minus fresh, +0.018」。表 `D-25-logloss` 的定義是「stale uR minus fresh uF (positive = fresh better)」，正負號正確。**n6**：網址的字距已修（`\Urlmuskip=0mu`），第 8 頁與參考文獻 [3]、[8] 的網址都排得緊密。**n5** 只改了一部分，見第 2 節。 |
| 這次的修改 | `36a39d5..738a63e` 只動了 `main.tex`（7 行）、`poster.tex`（3 行）、`summary.md`（1 行）和三個重建的檔案。沒有任何數字變動。`docs/plan/`、`docs/progress/`、`06`–`08` 的文件都沒有改。 |
| 數字對表 | 抽出所有「點估計 [下界, 上界]」三元組，每組都必須在 `official_table.csv` 中找到一列，其 points 或 0–1 三位小數完全相同。各檔的三元組數：報告摘要 1、第 7 節 5、第 10 節到附錄 52、海報第 8 區塊附近 11、`README.md` 10、索引 18、`summary.md` 499。**全部對得上。** 沒有區間的單獨數字，以及每個數字所屬的量（Policy、cutoff、配對方式、計分方式、配對數 / 場景數），都對照表逐一核過，全部相符。有幾項特別核對了：<br>• A.5 的「9 個版本都低於 0」「8 / 9」「10 個中 4 個」「−20.9 到 −14.7」：`F-loto-*`<br>• c′ = 49 的 −3.0：`F-49-M7mM6`<br>• LR 的 −7.6 是 M7 − M6：`F-LR-26-M7mM6`<br>• 標籤對照的 45.8 / 52.6 / 53.3 與 39.6 / 47.2 / 48.4：`F-ctl-wt-*`<br>• 成本的 ms 值：`D-cost-*`<br>• 中段基準：`C-25-*`<br>• 動作量統計：`E-*`<br>260 列的 points 都是未進位值乘 100 後只進位一次（偏差 ≤ 0.05，而且都只有一位小數）。 |
| 抽 25 列回溯來源 | 換了新的亂數種子 20261217，與前兩次抽到的列不同。程式依 `source_file` 與 `source_selector` 找回來源列，比對點估計、區間、配對數與場景數。<br>• 21 列由 selector 唯一選到一列，到全精度都相同。<br>• `D-diag-wt-uF-seed`、`D-diag-wt-uFmuR-seed` 的配對數與場景數，照 `note` 的說明取自 `diag_label_schemes.csv` 第 7、12 列（815 / 151），也相同。<br>• `F-loto-26-M6mM4-hi` 與 `F-loto-26-M7mM6-range` 是彙總列，自己重算後相同：0 個、4 個、7.6 [3.0, 9.5]，以及 −4.0 [−5.4, 0.3]。 |
| (a) 圖說 | 報告圖 6、7、8，三張總結圖，以及海報第 8 區塊的圖，都在圖內文字或圖說中寫了 Policy、監控器輸入、cutoff（呼叫數與環境步）、計分方式、配對數 / 場景數與區間的種類。海報圖用面板標題寫 cutoff 與 within / cross 的配對數，用圖說寫 same-task 的配對數。 |
| (b) 探索性與預先約定分開 | 摘要、第 7 節、附錄、海報、README、索引都標示為探索性。沒有任何地方說第二階段是 pre-registered 或 confirmed。 |
| (c) 重用 rollout | 每一處都寫「not an independent validation / 不是獨立驗證」。 |
| (d) ΔUpdate | 每次出現都先寫「not judged / 暫不判定」。B7 (iii) 的未通過（59.6、59.3）和這項限制都留在紀錄中。第二種讀法只在報告 A.3 以「side remark recorded after the result」出現一次。沒有任何地方單獨寫「排除 3 點以上的增益」。 |
| (e) 措辭 | 在每份文件中搜尋以下字串：improve、replicat、useless、no benefit、confirm、validat、equal、locali[sz]、when the failure、under no、no pairing、none of，以及中文的 改善、重現、無用、驗證、相等、定位。<br>• 「under no pairing」「under none of」都沒有出現。<br>• 「replicates」都附有定義和「low power」。<br>• 「equal」只出現在「not that the two policies give equal results」和「equal weights」。<br>• 沒有任何地方說 vision is useless / works，或說監控器定位了失誤的時間。 |
| 說法與證據 | 第 7 節：`A-13/25-wi/cr-M6mM4`、`F-50-M6mM4`、`F-sbs-26/50-*`。Reading：`A-13/25-wi-M7mM4`。A.2：<br>• 「total vision … upper bounds that exclude a gain of δ」：上界 +2.1 與 +1.3<br>• 「LR every difference contains zero」：18 列 `A-LR-*`<br>• 「No D … clearly positive」：`A-*-D`、`A-*-Dr`<br>A.6 的「lowered it at mid-episode on both」：`A-25-wi-M6mM4`、`F-50-M6mM4`。海報結論框的「no image monitor was established above it」：A 與 F 區塊所有 M6 − M4、M7 − M4 列，沒有任何一列的下界高於 0。**沒有說得比數字多的句子。** 兩處小小的不精確見 n9、n10。 |
| 內部一致性 | B7 的編號 (i)–(iv)、三種標籤做法的名稱、假說 H 的「not established / 未確立」、「重現」的定義、索引列出的執行時決定與更動紀錄 2–5，在各處都一致。`summary.md` 原樣收錄了 `headline.md` 的 29 個表格列與 `tables.md` 的 274 個表格列。`docs/progress/STATUS.md` 仍然落後，見 n7。 |
| 編譯 | 用 `build_docs.sh` 在新的輸出目錄中編譯。**報告**：12 頁。第 8 頁以 AI 協助聲明結束，References 從第 9 頁開始，附錄接在後面（第 9–12 頁）。log 中沒有未定義的參照或引用，PDF 中也沒有「??」。`silence` 套件只過濾字型與 rebuttal 的警告。BibTeX 有 1 個警告（dinov3 沒有年份）。**海報**：1 頁 A0。log 中只有一個在海報環境結尾的 15 pt overfull hbox，內容是空盒，看不出影響。 |
| 提交的檔案與原始檔是否一致 | 自己編譯的 `main.pdf`（444,330 bytes）與 `poster.pdf`（292,774 bytes），`pdftotext -layout` 的輸出與提交的 PDF 相同。用 36 dpi 產生的海報預覽與 `docs/poster_preview.png` 逐位元組相同。 |
| 目視 | 報告第 1、8–12 頁用 100 dpi 看過：沒有重疊或裁切；三位作者的中文名字在第 1 頁正確；附錄的圖 6、7、8 看得清楚。海報看了全頁（40 dpi），第 8 區塊與底部兩個方框看了 80 dpi 的裁切圖：沒有重疊或裁切；三位作者的名字在標題列正確；第 8 區塊的結論框在區塊內。 |
| 重建 | 從公開 remote 新 clone 一份（HEAD `738a63e`）。把 `complementarity/scripts` 與 `complementarity/results` 複製到 server 的暫存目錄，只用 CPU 執行 `p2_summary.py --res … --out …`（rc = 0）。**16 個輸出檔都與提交的版本逐位元組相同**（sha256）：表、`headline.md`、`tables.md`、`run_info.json`、4 個 `_values.csv`、8 個 PDF / PNG。`complementarity/figures/09_phase2_summary/` 的 8 個檔、`docs/report/fig/` 的 3 個 PDF 與 `docs/poster/fig/fig_p2_pairing_poster.pdf`，也和重跑的結果逐位元組相同。`complementarity/README.md` 重跑清單中的子命令與選項，都對照各腳本的 argparse 查過：`ou_run.py` 的 `--label-mode`、`--mode donor/v0`、`--shuffle-labels`；`ou_eval.py` 的 9 個子命令與 `--b7`；`ou_diag.py` 的 `motion --override-p1-gate`；`rq3_run.py` 的 `--root/--dataset/--vis`；`p5_*`；`b1_pairing.py`；`p2_summary.py` 的 `--res/--out/--fig-out`。全部都存在。 |
| Repository 清潔 | `leak_check.sh` 的結束碼是 0，但它只檢查暫存區（m15，未變）。我另外搜尋了 `ea90641..HEAD` 改動過的 232 個檔案（PDF 先抽出文字、資訊欄與 strings，PNG 用 strings），用了 18 條樣式：私有的 `leak_patterns.txt`、`hosts.env` 的主機名稱、使用者名稱、`/home/`、`/mnt/`、e-mail、`GPU-` 加 hex。命中的都不是識別碼：<br>• 使用者名稱只出現在公開 GitHub 帳號網址的子字串中。<br>• 稽核筆記中的 `/home/`、`/mnt/` 是在描述搜尋的關鍵字。<br>• `GPU-0000…`、`GPU-1111…` 是占位字串。<br>• 一個 PNG 的壓縮位元組偶然像 e-mail。<br>另外對整個 HEAD 跑了私有樣式，發現第一階段的舊檔中有一個私有路徑片段，見 n11。提交的 PDF 的 metadata 只有 Creator、Producer 與 CreationDate。沒有任何追蹤中的檔案超過 3 MB。工作區乾淨，本機 HEAD、`origin/main` 與 server 的鏡像都在 `738a63e`。 |

## 2. 發現的問題

### Blocker / Major

無。

### Minor（可以不改就交件）

- **n5（上次的 n5，還剩一部分）** 以下兩處仍把第二階段整體寫成「規則事先寫定」，沒有附「planned」：
  - 海報第 8 區塊 Question 的「Rules fixed in a dated addendum before the numbers」；
  - `README.md` 第 58 行的「rules fixed in a dated addendum before the numbers」。

  同一份文件中都另有限定：海報有 Code 方框，README 有 Status and limitations 一節。報告摘要、AI 協助聲明與 `summary.md` 已經改了。
- **n7（未變）** `docs/progress/STATUS.md` 落後：X4 一列仍是「進行中」，最後一次修改是 2026-12-17 00:37（`95deee8`），沒有記錄 P2-index 之後的各步。依規定我沒有修改它。
- **n8（未變）** 以下三項都沒有改：
  - 報告圖 5（第一階段的 F8 heat map）格內的數字在印刷尺寸下太小；
  - BibTeX 的 dinov3 沒有年份；
  - `leak_check.sh` 只檢查暫存區，所以在乾淨的工作區通過，不代表檢查過任何東西。
- **n9（新）** 報告 A.3 Diagnosis 寫「(not with the same top task, so prediction P1 did not hold)」。依 `diag_predictions_outcome.json`，uR 的最高任務相同（`same_task: true`），只有 uF 不同。所以這句的意思是「至少一個分支的最高任務不同」。更精確的寫法是「not with the same top task for $u_F$」。這句不影響任何結論。
- **n10（新）** 報告 Conclusion 的「the first image did not improve a monitor that already reads actions and proprioception under any pairing」沒有寫 Policy，也沒有寫「for these monitors, features and cutoffs」。摘要與 A.6 都寫了「(π0.5: within a scene)」。π0.5 只做了同場景配對，而同場景配對確實沒有改善，所以這句沒有說錯，只是比 A.6 籠統。第 8 頁已經寫滿，加字會把正文推到第 9 頁。
- **n11（新，屬第一階段）** 有 4 個追蹤中的舊檔含有家目錄下的代理工作目錄路徑（`leak_patterns.txt` 第 9 條樣式）：`wam/results/audit/round-01.csv`、`wam/scripts/audit_r01_survey_rows.csv`、`wam/scripts/audit_r01_survey_rows.py`、`wam/scripts/wm_an_build_pi05_full.py`。另外 `wam/scripts/wm_c3_build_env.sh` 也命中同一個樣式。這個片段在作者自己的 `leak_patterns.txt` 中，但路徑裡沒有使用者名稱或主機名稱。這些檔案自 `ea90641` 以來沒有改過（最早見於 `bf4f462`），不屬於第二階段，因為 `leak_check.sh` 只看暫存區才一直沒有被攔下。要不要改成相對路徑，由作者決定。

## 3. 給作者的資訊（不是缺陷）

- **git 歷史中的硬體識別碼（與前兩次相同）**：公開歷史中的 `bf4f462` 有兩張 GPU 的完整 UUID，後來的幾個稽核筆記 commit 中還有 8 碼的前綴。HEAD 中只剩占位字串。要徹底移除，需要改寫歷史並 force push，只有作者能決定。
- **兩個值得知道的數字（與前兩次相同）**：
  - π0.5 在 c′ = 26 用任務內打亂的標籤重訓後，M6 − M4 是 +6.9 [−0.2, +14.2]（`F-ctl-wt-M6mM4`），和真實標籤的 +7.6 [−0.3, +15.5] 差不多；文件沒有提到這一點。
  - 在 c′ = 49，π0.5 的 M7 − M4 區間與 SmolVLA 的區間不重疊（`F-sbs-49-M7mM4`）。

  要不要加一句說明，由作者決定。
- **版面餘裕**：報告正文剛好寫滿第 8 頁，海報第 8 區塊只剩幾 mm。之後任何加字都要重新確認版面。
- **server 上的磁碟用量**（`$COMP_WORK` 下，用 `du -sh` 唯讀查詢，合計約 36G）：
  - 各目錄：`pi05` 15G（其中 `frames` 9.7G、`rq3` 4.8G、`feats` 422M、`logs` 296K）、`frames` 9.8G、`rq3` 5.1G、`ou` 4.0G、`poscontrol` 444M、`feats` 436M、`cache` 333M、`pi05_probe` 278M、`audit_tmp` 127M（其中 `sheet` 120M）、`calib` 21M、`out` 19M、`pydeps` 17M、`pairing` 3.3M、`logs` 1.8M、`scratch` 844K。
  - 屬於第二階段的：`ou/`、`pi05/`（含影像）、`pi05_probe/`、`pairing/`；`out/` 中的 `06_pairing`（588K）、`07_one_update`（1.3M）、`08_second_policy`（1.8M）、`09_phase2_summary`（884K）；`audit_tmp/` 中的 `x2b_*`、`x2c_*`、`x3_*`、`sheet`、`p2_final` 等。
  - 屬於第一階段的：`rq3`、`frames`、`feats`、`poscontrol`、`calib` 等。
  - 這次查核在 `audit_tmp/p2_final/` 只留下重跑的輸出（目錄合計 2.6M）。複製過去的原始碼已經刪掉。要清理哪些目錄，由作者決定。

## 歷史

- 2026-12-17：第一次最終查核（commit `fea05a7`）。不通過，M1–M4 是措辭與圖說的問題：
  - README 把 M7 − M6 寫成對 M4 的改善；
  - 「under any pairing」延伸到了 π0.5；
  - 海報圖說少了 same-task 的配對數；
  - 海報沒有標示事後的排查。

  數字、重建、編譯、版面與清潔度都沒有問題。
- 2026-12-17：第二次最終查核（commit `36a39d5`）。M1–M4 都已改好。不通過，有 1 個 major（N1）：海報 Code and limits 方框的字超出方框，是 `36a39d5` 的修改帶進來的。數字、25 列回溯（換了亂數種子）、從新 clone 重跑的 16 個輸出檔（逐位元組相同）、編譯與報告版面都沒有問題。
- 2026-12-17：第三次最終查核（commit `738a63e`）。N1 與 n1–n4、n6 都已改好。**通過**，只剩 minor：n5 的一部分、n7、n8，以及新的 n9–n11。數字、25 列回溯（種子 20261217）、從新 clone 重跑的 16 個輸出檔（逐位元組相同）、編譯、目視與清潔度都沒有問題。
