**Investigating Multimodal Complementarity in Robot Failure Detection**

多模態人工智慧期末研究提案　　林冠辰、邱品諺、蔡承恩　　2026 年 12 月 13 日

## 研究動機：兩個分數相近的模型，會漏掉同樣的失敗嗎？

機器人合上夾爪，手臂平穩上升，杯子卻留在桌上。只看動作計畫，這次抓取很像成功的嘗試。若能讀取夾爪開度，或看到杯子沒有移動，監控器或許就能發現問題。當兩個監控器都能辨識約六成的成敗配對時，我們想知道，它們各自看懂了哪些例子？

本組已在 SmolVLA 與 LIBERO-10 上重複執行相同任務。限定相同起始場景後，STAC-Single 在早期的 AUROC 為 0.607，ActProbe \[5\] 為 0.592，SAFE-LSTM 為 0.578 \[1–3\]。這些平均分數無法告訴我們，三種方法的錯誤是否重疊。

## 研究問題與進度

| **研究問題** | **如何回答** | **進度** |
|----|----|----|
| RQ1　哪些因素讓預測變得容易？ | 依序控制任務、初始場景與可觀察時間，檢查既有方法的表現。 | 基礎實驗已完成 |
| RQ2　不同監控器能否補足彼此的盲點？ | 逐對比對預測結果，再用 Score Fusion 檢查能否把互補性轉成實際改善。 | 待核對逐筆分數 |
| RQ3　持續看影像還有幫助嗎？ | 固定動作、機器人自身狀態和第一張畫面，只改變後續影像是否更新。 | 待準備影像及訓練 |

## 研究新意與預期貢獻

Sentinel 已結合動作一致性與視覺語言監控 \[7\]。本研究進一步區分三件事：不同模型是否答對不同案例、這些差異能否改善新場景的預測，以及改善是否來自當次執行的影像。三者分別需要配對分析、獨立測試與受控輸入實驗。

主要成果將包括既有方法的共同盲點、融合後修正與新增的錯誤，以及持續處理影像的效益與成本。即使新增模型未超越既有方法，前兩項仍可獨立檢驗。

# 01　RQ1　現有監控器在辨識什麼？

本節整理林冠辰主導、本組已完成的 ActProbe Revisited 實驗 \[1–3\]。共 15,500 次自錄 rollout 涵蓋多種 Policy 和擾動條件。下列同場景分析只使用符合重複試驗條件的 SmolVLA 子集。

## 任務與初始場景都可能提供線索

在 ActProbe 的原始評估資料中，84–97% 的成敗配對跨越不同任務。以 SAFE 的 seen tasks 為例，只查各任務的歷史失敗率，Pooled AUROC 就有 0.846。SAFE-LSTM 相對 STAC-Single 的領先幅度，在只比較相同任務時從 0.090 減至 0.010 \[1\]。

即使任務相同，杯子的位置仍可能影響抓取難度。因此本組固定初始狀態，改變 Policy 的 noise seed。在步數上限的 25% 時點，STAC-Single 的 Same-task AUROC 為 0.709，限定同一初始場景後為 0.607。只有成功與失敗都出現的場景才能配對，這項落差也受樣本組成影響。

## 已完成的 Same-scene 比較

| **監控方法**  | **可使用的資訊**             | **AUROC** | **95% CI**       |
|---------------|------------------------------|-----------|------------------|
| STAC-Single   | 前後動作計畫的一致性         | 0.607     | \[0.561, 0.650\] |
| ActProbe Full | 動作幅度、一致性、任務與時間 | 0.592     | \[0.553, 0.630\] |
| SAFE-LSTM     | SmolVLA 的多模態內部特徵     | 0.578     | \[0.540, 0.619\] |
| SAFE-MLP      | 相同特徵，改用 MLP           | 0.573     | \[0.525, 0.609\] |
| Language-only | 任務指令                     | 0.500     | \[0.500, 0.500\] |

資料來源 \[2, 3\]。25% 時點，10 個任務、188 個有效場景、1,190 對成敗試驗。學習式模型使用三個 training seeds 的平均值。差異是否顯著須檢查配對差值的 CI。

## 為什麼需要 RQ2？

AUROC 反映監控器多常把較高風險分數給最後失敗的那一次。即使 SAFE-LSTM 平均表現較低，它仍可能看出 STAC-Single 漏掉的抓取失誤。我們將逐對檢查這個可能性，並比較不同監控器的分歧，是否超過同一模型換個 training seed 所產生的差異。

# 02　RQ2　不同監控器能否互補？

## 第一步：找出共同漏掉與各自答對的案例

優先沿用 STAC-Single、ActProbe 和 SAFE-LSTM 的逐筆測試分數。用 task、initial-state ID、noise seed、Policy Call 和 fold 核對資料。若只剩彙總表，先從已保存的 checkpoint 重建預測。單靠 AUROC 無法還原兩個模型的錯誤重疊。

先比較 STAC-Single 和 SAFE-LSTM \[6\]。每對試驗從同一場景出發，最後一成一敗。若監控器給失敗試驗較高的分數，便算答對。下表是分類規則，尚未填入新實驗數字。

| **配對判斷**     | **SAFE-LSTM 答對**     | **SAFE-LSTM 答錯**     |
|------------------|------------------------|------------------------|
| STAC-Single 答對 | 兩者都能辨識           | 只有動作一致性方法答對 |
| STAC-Single 答錯 | SAFE-LSTM 可補足的案例 | 兩者共同漏掉的案例     |

同分案例另列。計算 AUROC 時同分計 0.5。另比較 ActProbe 與 SAFE-LSTM，以及不同 training seeds 的同架構模型。

## 第二步：排除偶然猜對造成的表面互補

Oracle 假定每對試驗都能挑出答對的監控器。即使兩個模型都獨立隨機猜測，至少一個猜對的機率也有 75%。因此我們會列出兩者各自的正確率、共同錯誤率，並以相同任務內隨機重排配對判斷作描述性對照，保留各模型的正確率。Oracle 只描述潛在空間，不能當成部署成績。

## 第三步：測試不看答案也能使用的 Score Fusion

主要比較為 STAC-Single + SAFE-LSTM 對 STAC-Single。先以各訓練折的校準資料把分數轉成百分位，再等權平均。另以 STAC-Single + ActProbe 檢查兩種動作訊號融合的效果。所有模型在同一批未參與調整的場景上評估。

報告融合後修正了多少原先答錯的配對，又讓多少原先正確的配對變錯。若兩者經常答對不同案例，但融合未改善，只能說目前的融合規則未能利用這些差異。SAFE 特徵混合視覺和語言，影像本身的作用留給 RQ3 檢驗。

# 03　RQ3　持續觀察影像能增加多少資訊？

## 要訓練什麼？

固定 SmolVLA 與 Visual Encoder 的權重。以每次 rollout 截至指定時間的序列為輸入，以最終成功或失敗為標籤，使用 Binary Cross-Entropy 訓練 SAFE-style LSTM 的輸入投影、LSTM 與分類層。這些是沿用 SAFE 架構的實驗版本，與 RQ1 的原始 SAFE-LSTM 分開報告。

A 代表已輸出的 Action Chunks，包含各維度動作與夾爪命令。P 代表 Proprioception，例如關節位置與夾爪開度，以實際可讀欄位為準。V₀ 是初始畫面，V₁:ₜ 是截至當下的後續影像。所有組別共用相同的任務與時間資訊。

| **組別** | **監控器可讀取的資訊** | **比較目的**                       |
|----------|------------------------|------------------------------------|
| M1       | A                      | 檢查完整動作是否優於簡化的動作統計 |
| M2       | P                      | 觀察機器人自身狀態能提供多少線索   |
| M3       | V₀ + V₁:ₜ              | 觀察影像本身能否辨識失敗           |
| M4       | A + P                  | 檢查夾爪與關節狀態的幫助           |
| M5       | A + V₀ + V₁:ₜ          | 檢查沒有 P 時影像能否補足動作      |
| M6       | A + P + V₀             | 每次重複輸入第一張畫面的特徵       |
| M7       | A + P + V₀ + V₁:ₜ      | 每次輸入當時可見的畫面特徵         |

## 主要比較：同一個模型架構，只改變影像是否更新

**ΔVision = Same-scene AUROC(M7) − Same-scene AUROC(M6)**

M6 與 M7 保持相同參數量、時間步數與訓練預算，初始影像特徵在兩組都保留。另以 Logistic Regression 比較相同輸入的固定長度摘要，檢查結果是否過度依賴某種架構。

## 補充測試：Same-scene Visual Swap

固定已訓練的 M7，在同一場景與時點隨機交換不同試驗的後續影像序列，交換時不看成敗。若表現下降，模型可能依賴當次執行的畫面。交換也可能製造不自然的動作與影像組合，因此只作輔助解釋。

# 04　如何區分模型失效與視覺增益有限？

## 先檢查資料與模型，再解讀負面結果

| **檢查** | **做法** | **未通過時的處理** |
|----|----|----|
| Reproduction | 先核對既有分數、配對清單、時間點與各折結果 \[2, 3\]。 | 檢查資料版本、分數彙整和切分，暫緩比較。 |
| Positive Control | 以獨立視覺特徵判斷物體是否被拿起。在適用任務中用模擬器狀態建立標籤，抽查影像。 | 若無法優於隨機，先檢查視角、畫面對齊和特徵品質。 |
| Negative Control | 在訓練折內隨機打亂成敗標籤，重複訓練並檢查測試表現。 | 若穩定高於隨機，排查資料洩漏與重複場景。 |
| Robustness | 比較三個 training seeds、兩種 Probe 及各任務結果。 | 若方向不一致，分開呈現並限制推論。 |

## 固定時間與資料切分

沿用成員 A 的評估方式。主時點為任務步數上限 25%，即前 13 次 Policy Call，次要時點為 50%，即前 25 次。取截至該次的最高風險分數，只納入在該時點仍有觀測的試驗。50% 時點原有 151 個有效場景、815 對成敗試驗。跨時點比較另列兩個時點都有資料的配對。

沿用依場景分組的五折切分。同一初始狀態的所有 seeds 同折，所有轉換與模型選擇都只用訓練及驗證資料。以配對數加權，並在各任務內以場景為單位做 2,000 次 paired bootstrap。1,190 對試驗共享 188 個起始場景，不能當成 1,190 個獨立樣本。

## 預先約定哪些結論可以成立

分別報告 ΔFusion 和 ΔVision 的 95% CI。若下界大於 0，支持該設定有改善。若包含 0 且仍容許明顯改善，結論為證據不足。只有控制測試正常，且上界低於全組事前約定的實務門檻，才能說增益有限。若模型檢查未通過，RQ3 暫不判定。

兩項比較分別回答不同問題，完整呈現兩者與不確定性。若要據任一正面結果提出整體顯著性主張，須先訂定多重比較校正方式。

# 05　資料準備、時程與交付成果

## 先確認資料，再投入新的訓練

公開結果已確認成敗配對數，私有的逐筆分數與 RGB 尚待核對。先在 50 個場景檢查資料。若只有 sim_state，使用原相機與模擬器設定還原影像，核對動作執行前後的時間差 \[4\]。物體位置與成功標記只供標註及驗證，不輸入監控器。

若能讀取 RGB，使用 Frozen DINOv3 預先抽取並快取影像特徵。若只有融合後的 VLA hidden states，仍可研究 RQ2，但無法單獨歸因於 Vision。若只能取得少數時間點的影像，須將試驗明列為稀疏取樣，避免宣稱已驗證全程視覺監控。

## 建議分工與里程碑

| **日期** | **工作與交付項目** |
|----|----|
| 12/13–14 | A 核對場景及既有預測，B 重現基準，C 檢查 RGB、Proprioception 與時間對齊。固定樣本、主要比較和判讀規則。 |
| 12/15–16 | A 完成 Error Overlap 與 Oracle 對照，B 測試 Score Fusion，C 快取視覺特徵並執行 Positive Control。 |
| 12/17–18 | B、C 優先完成 M6、M7 與控制實驗。A 計算區間，全組核查修正和新增的錯誤案例。其餘組別視進度補做。 |
| 12/19–23 | 12/19 凍結實驗，12/20–22 撰寫報告與簡報、交叉審閱，12/23 繳交。 |

## 資源與備案

若預測與影像可直接讀取，初估 24–48 人時、4–16 GPU-hours。若需還原畫面，另估 3–15 GPU-hours。以單張 RTX 3090 或 4090、32 GB RAM 起步。這些數字尚未實測，將依試跑吞吐量、實際影像數與儲存需求更新。

若時間不足，先保留 RQ2 的配對分析與融合比較，以及 RQ3 的 M6、M7 和必要檢查。若影像無法可靠還原，明列 RQ3 未完成。若只剩彙總表且無法重建逐筆分數，RQ2 也不能宣稱已驗證。

## 最終交付

提交可重現的配對清單與分組程式、監控器錯誤重疊表、融合前後差值、視覺增益與推論延遲，以及抓取落空、物體掉落、動作停滯等代表案例。

# 附錄　既有研究基礎與參考資料

## 本組沿用的其他實驗成果

本研究納入林冠辰主導的 ActProbe Revisited 成果。下列分析提供研究背景，與本次新增的 Score Fusion 及視覺對照實驗分開呈現。

| **實驗** | **已取得的結果及其意義 \[1\]** |
|----|----|
| Language Ablation | π0.5 在 LIBERO 與 LIBERO-CF 已比較完整輸入、移除語言、只用動作、只用語言等設定。可沿用切分與控制方法。 |
| Scene Perturbation | SmolVLA 的同場景結果相關係數為 0.48。固定 noise seed，物體位移 0.1 mm 就有 16% 的單次結果改變，因此必須核對初始狀態。 |
| LEVELS | 在自錄 SmolVLA 上，相對免訓練方法的差值僅 +0.005 \[−0.012, +0.024\]。本研究因此保留 STAC-Single 為主要對照。 |
| Cross-policy Transfer | Light-WAM 停滯時動作可能高度一致，STAC-Single 的 Same-task AUROC 為 0.364。此觀察用於選擇案例，不能直接外推到 SmolVLA。 |

## 研究範圍與限制

本研究在模擬環境中預測最終成敗。若沒有獨立事件時間標註，就不能將預測表現解讀為提前預警能力。既有 LiLa-WAM、Inject 與 TTT 研究另行保留，不更動其已登錄的判定標準。

## 研究紀錄、程式與文獻

[\[1\] 林冠辰。Revisiting ActProbe: What Do Early Failure Detectors for Robot Policies Actually Measure?](https://github.com/gclinian/actprobe-revisited)

[\[2\] Group 9. Exact-replicate matched pairs — evaluation protocol and checks.](https://github.com/gclinian/actprobe-revisited/blob/main/audit/results/rep_probes/summary.md)

[\[3\] Group 9. SmolVLA matched-pair results by detector and time window.](https://github.com/gclinian/actprobe-revisited/blob/main/audit/results/rep_probes/matched_pairs.csv)

[\[4\] Group 9. SmolVLA rollout collection and simulator state logging.](https://github.com/gclinian/actprobe-revisited/blob/main/audit/src/aprollout/rollout_nominal.py)

[\[5\] ActProbe: Action-Space Probe for Early Failure Detection of Generative Robot Policies.](https://arxiv.org/abs/2606.08508)

[\[6\] SAFE: Multitask Failure Detection for Vision-Language-Action Models. NeurIPS 2025.](https://vla-safe.github.io/)

[\[7\] Sentinel: Unpacking Failure Modes of Generative Policies. CoRL 2024.](https://sites.google.com/stanford.edu/sentinel)
