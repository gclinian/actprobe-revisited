# 本機 LaTeX 工具鏈（W8-prep）

**結論：** 在本機 user space 安裝了 tectonic 0.17.0（單一 binary，免 sudo），用它從**未修改**的原始檔重建的 report 與 poster，跟 repo 中現有的 `docs/report.pdf`、`docs/poster.pdf` 在 72 dpi 下逐頁 render 出來的 PNG **完全相同（byte-identical）**；用同樣方式產生的 poster preview 也跟現有 `docs/poster_preview.png` byte-identical。不需要改任何原始檔。現有 PDF 原本就是用 tectonic（xdvipdfmx）建出來的，所以這條工具鏈與當初的建置方式一致。

## 1. 安裝了什麼、裝在哪

| 項目 | 內容 |
|---|---|
| 工具 | tectonic 0.17.0，`x86_64-unknown-linux-musl` 靜態 binary（GitHub release `tectonic@0.17.0`） |
| 下載檔 sha256 | `8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7`（`tectonic-0.17.0-x86_64-unknown-linux-musl.tar.gz`） |
| binary 位置 | `complementarity/local/tex/bin/tectonic`（gitignored） |
| TeX 套件 cache | `complementarity/local/tex/cache`，以環境變數 `TECTONIC_CACHE_DIR` 指定；第一次建置時由 tectonic 自動從網路下載 TeX Live bundle 中用到的檔案（format 版本 `latex-33`） |
| 便利 script | `complementarity/local/tex/build_docs.sh`（gitignored，內容即下面第 2 節的指令） |
| 磁碟用量 | 共 84 MB（`du -sh complementarity/local/tex`）：bin 26 MB、cache 49 MB、下載的 tarball 9.7 MB |

沒有用 sudo，沒有改 shell 啟動檔（`.bashrc` 等），沒有安裝到 `$HOME` 的其他位置（cache 透過 `TECTONIC_CACHE_DIR` 導到上述目錄）。

重新安裝（例如在另一台機器）：

```bash
mkdir -p complementarity/local/tex/bin
curl -sL -o /tmp/tectonic.tar.gz \
  "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.17.0/tectonic-0.17.0-x86_64-unknown-linux-musl.tar.gz"
tar -xzf /tmp/tectonic.tar.gz -C complementarity/local/tex/bin
complementarity/local/tex/bin/tectonic --version   # Tectonic 0.17.0
```

## 2. 建置指令

在 repo 根目錄執行。原始檔原地讀取，輸出寫到 `--outdir` 指定的目錄，**不會**在 `docs/report/` 或 `docs/poster/` 產生任何檔案（已用 `git status` 確認）。tectonic 會自動跑 bibtex 並重跑 TeX 直到 aux 穩定，不需要 latexmk。

```bash
export TECTONIC_CACHE_DIR=complementarity/local/tex/cache
TT=complementarity/local/tex/bin/tectonic
OUT=<輸出目錄>

# report（CVPR template，含 bibtex）
$TT -X compile --keep-logs --outdir $OUT docs/report/main.tex        # -> $OUT/main.pdf
# poster（A0）
$TT -X compile --keep-logs --outdir $OUT docs/poster/poster.tex      # -> $OUT/poster.pdf
# poster preview：A0 = 2383.94 x 3370.39 pt，36 dpi -> 1192 x 1686 px，與現有 preview 相同
pdftoppm -r 36 -png -singlefile $OUT/poster.pdf $OUT/poster_preview  # -> $OUT/poster_preview.png
```

或一行：`bash complementarity/local/tex/build_docs.sh <輸出目錄>`。

最後更新 docs 時，再把 `$OUT/main.pdf` 複製到 `docs/report.pdf`、`$OUT/poster.pdf` 到 `docs/poster.pdf`、`$OUT/poster_preview.png` 到 `docs/poster_preview.png`。

建置時間：第一次（冷 cache，需下載套件）report 約 2 分 46 秒、poster 約 47 秒；之後（cache 已建好）各約 2 秒。

## 3. 與現有 PDF 的比較

本次驗證是把 `docs/report/`、`docs/poster/` 整個複製到 repo 外的 scratch 目錄後建置，也另外用上面的 `--outdir` 方式原地建置一次，兩種結果相同。

| 檢查項目 | report：現有 | report：重建 | poster：現有 | poster：重建 |
|---|---|---|---|---|
| 頁數（`pdfinfo`） | 8 | 8 | 1 | 1 |
| 頁面大小（`pdfinfo`） | 612 x 792 pt（letter） | 612 x 792 pt（letter） | 2383.94 x 3370.39 pt（A0） | 2383.94 x 3370.39 pt（A0） |
| Producer | xdvipdfmx (0.1) | xdvipdfmx (0.1) | xdvipdfmx (0.1) | xdvipdfmx (0.1) |
| 字型（`pdffonts`） | 24 個，全部 embedded | 與現有完全相同的清單 | — | — |
| 文字（`pdftotext -layout` 後 `diff`） | — | 無差異 | — | 無差異 |
| 所有頁面 72 dpi PNG（`pdftoppm -r 72` 後 `cmp`） | — | 8/8 頁 byte-identical | — | byte-identical |
| 文字中出現 `??` 的行數 | 0 | 0 | 0 | 0 |
| log 中 undefined reference / citation | — | 0 | — | 0 |

說明：

- **字型**：report 用 TeX Gyre Termes / Cursor（XeTeX 分支，由 `main.tex` 內 `\ifxetex` 選擇）、CM 數學字型、NimbusRomNo9L-Medi（cvpr.sty 的 Times 粗體），以及圖檔中內嵌的 DejaVuSans；全部 embedded，與現有 PDF 一致。
- **參考文獻與引用**：bibtex 有跑（`main.blg`：style `ieeenat_fullname.bst`、database `main.bib`）；PDF 最後有 References 段，列出 7 筆 `[1]`–`[7]`；內文沒有 `??`，log 中沒有 undefined citation 或 reference。
- **圖**：`fig/` 下 3 個 PDF 和 1 個 PNG 都正確嵌入（第 1 頁及所有頁面的 render 與現有 PDF 逐 byte 相同）。
- **目視檢查**：report 第 1 頁（40 dpi）與 poster（10 dpi）的 PNG 已逐一目視，標題、作者區塊、abstract、雙欄排版、poster 的各個區塊與圖表都正常顯示；且與現有 PDF 的 render 完全一致。
- **poster preview**：現有 `docs/poster_preview.png` 為 1192 x 1686 px、8-bit RGB；用 `pdftoppm -r 36 -singlefile` 產生的 preview 尺寸相同，而且跟現有檔案 byte-identical（PIL 像素差最大值為 0）。

**差異**：只有 PDF metadata 不同：內嵌的建立時間（CreationDate）不同，report 檔案大小因此差 1–3 bytes（現有 294448 bytes；scratch 複本建置 294449 bytes；`--outdir` 原地建置 294451 bytes）。poster 檔案大小相同（230861 bytes）。render 結果沒有差異。

**警告（非錯誤）**：poster 建置時 tectonic 回報 `poster.tex:219: Overfull \hbox (15.0pt too wide)`。這來自原始檔的排版而不是工具鏈；重建的 poster 與現有 poster render 完全相同，表示現有 PDF 也是同樣的排版結果。本任務未修改原始檔。

## 4. 原始檔修改

不需要。所有套件（cvpr.sty 依賴、fontspec、unicode-math、tcolorbox poster library、TeX Gyre 與 Latin Modern Math 字型等）都由 tectonic bundle 自動取得。

## 5. 注意事項

- tectonic 第一次建置需要網路（下載 bundle 檔案）；cache 建好之後可離線重建同一份文件。若新版文件用到新的套件，會再自動下載。
- 本機沒有 GPU、不需要 server；此工具鏈只在本機使用。
- `complementarity/local/` 為 gitignored，binary 與 cache 不會進 git。
