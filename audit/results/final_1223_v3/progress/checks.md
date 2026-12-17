# v3 補充分析（第 10 節）的檢查紀錄

地位：not pre-specified；在看過 v3 結果之後才提出；只作描述。本檔由 `complementarity/scripts/v3_progress.py` 產生（單元測試由 `v3_progress_tests.py` 產生 `unit_tests.json`）。

## 1. 單元測試

共 13 項，全部通過：True。

| 測試 | 結果 | 說明 |
|---|---|---|
| path_stats_identity | 通過 | c=13: path, last5, k identical on 3000 episodes; c=25: path, last5, k identical on 3000 episodes |
| subset_dist_vectorised_equals_bruteforce | 通過 | max abs diff 1.7e-16 (random and synthetic, including resamples with empty subsets) |
| subset_dist_ALL_equals_comp_pairs_bootstrap_real_pairs | 通過 | c=13: 1190 pairs, max abs 0.0e+00; c=25: 815 pairs, max abs 0.0e+00 |
| synthetic_minus_m_NEAR_closer_to_half | 通過 | ALL 0.887, NEAR 0.793, NEAR3 0.732, FAR 0.981 |
| synthetic_label_score_is_1_on_every_subset | 通過 | point and every resample = 1 on ALL, NEAR, FAR, NEAR3, NEARL5 |
| synthetic_random_score_about_half | 通過 | max |AUROC - 0.5| = 0.021 over the five sets (1762 pairs) |
| sigma_uses_only_other_folds | 通過 | sigma of fold-f scenes unchanged when fold-f motion is altered; folds_used never contains f |
| NEAR_has_at_least_half_of_the_pairs | 通過 | synthetic 224/448; real c=13: NEAR 595, NEARL5 595 of 1190; real c=25: NEAR 408, NEARL5 408 of 815 |
| quads_vectorised_equals_bruteforce | 通過 | 272 combinations identical (order and values), with near-ties at 5e-7 |
| synthetic_scorers_D_action_only_0_donor_label_1 | 通過 | action_only: D = 0 in T1, T2, T3; donor_label: D = 1 in T1, T2, T3 |
| tertile_bins_and_two_level_mean | 通過 | bins T1/T2/T3 with numpy.quantile edges; pair-then-pair mean |
| motion_peer_values_vectorised_equals_bruteforce_real_slice | 通過 | 45 pairs of one task and fold at c = 13, motion score, tolerance 0: identical |
| bounds_inclusion_rule_synthetic | 通過 | lo95 <= 0 <= hi95 included (boundary 0 included); hi95 < 0 and lo95 > 0 excluded; delta reached with the 97.5% bound for the primaries |

## 2. 動作量統計量與 σ

- `comp.v3_progress.path_stats` 是 `complementarity/scripts/ou_diag.py` 中 `path_stats` 的逐字複本；兩者在 3,000 筆、c = 13 與 25 的 path、last5、k 完全相同（見上表 `path_stats_identity`）。
- σ 只用測試折以外的場景：對每一個場景，重新列出用到的執行，確認它們與該場景同任務、在 c 合格、屬於 E，而且沒有任何一筆屬於該場景的測試折（因此也不含該場景本身），再重算樣本標準差（ddof = 1），與程式用的值完全相同。

  - c = 13：m_path 與 m_last5 各檢查 500 個場景，通過 = True。
  - c = 25：m_path 與 m_last5 各檢查 500 個場景，通過 = True。

## 3. 錨點（新統計量之前先檢查）

| 項目 | c | 錨點 | 欄 | 既有值 | 重算值 | 絕對差 | 容差 | 通過 |
|---|---|---|---|---|---|---|---|---|
| b | 13 | ALL M4 | point | 0.587955182073 | 0.587955182073 | 0 | 1e-09 | 是 |
| b | 13 | ALL M4 | lo95 | 0.549106478013 | 0.549106478013 | 1.11022302463e-16 | 1e-09 | 是 |
| b | 13 | ALL M4 | hi95 | 0.626338140756 | 0.626338140756 | 2.22044604925e-16 | 1e-09 | 是 |
| b | 13 | ALL M4 | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL M4 | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL M4 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL M6 | point | 0.589355742297 | 0.589355742297 | 0 | 1e-09 | 是 |
| b | 13 | ALL M6 | lo95 | 0.549495580831 | 0.549495580831 | 0 | 1e-09 | 是 |
| b | 13 | ALL M6 | hi95 | 0.627169716159 | 0.627169716159 | 1.11022302463e-16 | 1e-09 | 是 |
| b | 13 | ALL M6 | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL M6 | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL M6 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL M7 | point | 0.570588235294 | 0.570588235294 | 0 | 1e-09 | 是 |
| b | 13 | ALL M7 | lo95 | 0.531730846687 | 0.531730846687 | 0 | 1e-09 | 是 |
| b | 13 | ALL M7 | hi95 | 0.609613270741 | 0.609613270741 | 0 | 1e-09 | 是 |
| b | 13 | ALL M7 | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL M7 | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL M7 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL STAC | point | 0.606722689076 | 0.606722689076 | 0 | 1e-09 | 是 |
| b | 13 | ALL STAC | lo95 | 0.561329410285 | 0.561329410285 | 0 | 1e-09 | 是 |
| b | 13 | ALL STAC | hi95 | 0.649956784788 | 0.649956784788 | 0 | 1e-09 | 是 |
| b | 13 | ALL STAC | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL STAC | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL STAC | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL SAFE | point | 0.578011204482 | 0.578011204482 | 0 | 1e-09 | 是 |
| b | 13 | ALL SAFE | lo95 | 0.539574135118 | 0.539574135118 | 0 | 1e-09 | 是 |
| b | 13 | ALL SAFE | hi95 | 0.61543576438 | 0.61543576438 | 0 | 1e-09 | 是 |
| b | 13 | ALL SAFE | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL SAFE | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL SAFE | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL ACTPROBE | point | 0.5918767507 | 0.5918767507 | 0 | 1e-09 | 是 |
| b | 13 | ALL ACTPROBE | lo95 | 0.553143101052 | 0.553143101052 | 0 | 1e-09 | 是 |
| b | 13 | ALL ACTPROBE | hi95 | 0.629879683579 | 0.629879683579 | 0 | 1e-09 | 是 |
| b | 13 | ALL ACTPROBE | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL ACTPROBE | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL ACTPROBE | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL MOTION | point | 0.558823529412 | 0.558823529412 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTION | lo95 | 0.510268451609 | 0.510268451609 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTION | hi95 | 0.60570407511 | 0.60570407511 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTION | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL MOTION | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL MOTION | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL MOTIONL5 | point | 0.557142857143 | 0.557142857143 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTIONL5 | lo95 | 0.508296321121 | 0.508296321121 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTIONL5 | hi95 | 0.603534741827 | 0.603534741827 | 0 | 1e-09 | 是 |
| b | 13 | ALL MOTIONL5 | n_pairs | 1190 | 1190 | 0 | 0 | 是 |
| b | 13 | ALL MOTIONL5 | n_scenes | 188 | 188 | 0 | 0 | 是 |
| b | 13 | ALL MOTIONL5 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 13 | ALL M7 - M4 | point | -0.0173669467787 | -0.0173669467787 | 3.46944695195e-17 | 1e-09 | 是 |
| b | 13 | ALL M7 - M4 | lo95 | -0.0537306274926 | -0.0537306274926 | 7.6327832943e-17 | 1e-09 | 是 |
| b | 13 | ALL M7 - M4 | hi95 | 0.0212288286193 | 0.0212288286193 | 1.5959455979e-16 | 1e-09 | 是 |
| b | 13 | ALL M7 - M6 | point | -0.0187675070028 | -0.0187675070028 | 5.20417042793e-17 | 1e-09 | 是 |
| b | 13 | ALL M7 - M6 | lo95 | -0.0581534311975 | -0.0581534311975 | 1.94289029309e-16 | 1e-09 | 是 |
| b | 13 | ALL M7 - M6 | hi95 | 0.0193272438171 | 0.0193272438171 | 1.04083408559e-16 | 1e-09 | 是 |
| b | 13 | ALL M6 - M4 | point | 0.00140056022409 | 0.00140056022409 | 1.99493199737e-17 | 1e-09 | 是 |
| b | 13 | ALL M6 - M4 | lo95 | -0.0322309778088 | -0.0322309778088 | 1.17961196366e-16 | 1e-09 | 是 |
| b | 13 | ALL M6 - M4 | hi95 | 0.033171850504 | 0.033171850504 | 6.93889390391e-18 | 1e-09 | 是 |
| b | 13 | ALL M7: subset_dist == comp.pairs.bootstrap_distribution | max abs over resamples | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | ALL STAC: subset_dist == comp.pairs.bootstrap_distribution | max abs over resamples | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair order = pair_values_c13.csv pair_id | equal | 1 | 1 | 0 | 0 | 是 |
| b | 13 | pair values STAC | stac_single | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values SAFE | safe_lstm__seed0 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values SAFE | safe_lstm__seed1 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values SAFE | safe_lstm__seed2 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values SAFE | safe_lstm__mean | 0 | 5.55111512313e-17 | 5.55111512313e-17 | 1e-12 | 是 |
| b | 13 | pair values ACTPROBE | actprobe_full__seed0 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values ACTPROBE | actprobe_full__seed1 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values ACTPROBE | actprobe_full__seed2 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 13 | pair values ACTPROBE | actprobe_full__mean | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | ALL M4 | point | 0.695705521472 | 0.695705521472 | 0 | 1e-09 | 是 |
| b | 25 | ALL M4 | lo95 | 0.648792393402 | 0.648792393402 | 1.11022302463e-16 | 1e-09 | 是 |
| b | 25 | ALL M4 | hi95 | 0.739821383194 | 0.739821383194 | 0 | 1e-09 | 是 |
| b | 25 | ALL M4 | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL M4 | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL M4 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL M6 | point | 0.631492842536 | 0.631492842536 | 0 | 1e-09 | 是 |
| b | 25 | ALL M6 | lo95 | 0.587899638827 | 0.587899638827 | 1.11022302463e-16 | 1e-09 | 是 |
| b | 25 | ALL M6 | hi95 | 0.676038871406 | 0.676038871406 | 1.11022302463e-16 | 1e-09 | 是 |
| b | 25 | ALL M6 | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL M6 | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL M6 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL M7 | point | 0.664212678937 | 0.664212678937 | 0 | 1e-09 | 是 |
| b | 25 | ALL M7 | lo95 | 0.615886723431 | 0.615886723431 | 0 | 1e-09 | 是 |
| b | 25 | ALL M7 | hi95 | 0.710308685884 | 0.710308685884 | 0 | 1e-09 | 是 |
| b | 25 | ALL M7 | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL M7 | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL M7 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL STAC | point | 0.754601226994 | 0.754601226994 | 0 | 1e-09 | 是 |
| b | 25 | ALL STAC | lo95 | 0.707504332715 | 0.707504332715 | 0 | 1e-09 | 是 |
| b | 25 | ALL STAC | hi95 | 0.800492921829 | 0.800492921829 | 0 | 1e-09 | 是 |
| b | 25 | ALL STAC | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL STAC | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL STAC | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL SAFE | point | 0.693660531697 | 0.693660531697 | 0 | 1e-09 | 是 |
| b | 25 | ALL SAFE | lo95 | 0.648822006355 | 0.648822006355 | 0 | 1e-09 | 是 |
| b | 25 | ALL SAFE | hi95 | 0.735313900003 | 0.735313900003 | 0 | 1e-09 | 是 |
| b | 25 | ALL SAFE | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL SAFE | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL SAFE | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL ACTPROBE | point | 0.739877300613 | 0.739877300613 | 0 | 1e-09 | 是 |
| b | 25 | ALL ACTPROBE | lo95 | 0.700848105799 | 0.700848105799 | 0 | 1e-09 | 是 |
| b | 25 | ALL ACTPROBE | hi95 | 0.777339785017 | 0.777339785017 | 0 | 1e-09 | 是 |
| b | 25 | ALL ACTPROBE | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL ACTPROBE | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL ACTPROBE | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL MOTION | point | 0.712883435583 | 0.712883435583 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTION | lo95 | 0.659620162446 | 0.659620162446 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTION | hi95 | 0.765482642358 | 0.765482642358 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTION | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL MOTION | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL MOTION | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL MOTIONL5 | point | 0.733742331288 | 0.733742331288 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTIONL5 | lo95 | 0.682860459161 | 0.682860459161 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTIONL5 | hi95 | 0.783629682314 | 0.783629682314 | 0 | 1e-09 | 是 |
| b | 25 | ALL MOTIONL5 | n_pairs | 815 | 815 | 0 | 0 | 是 |
| b | 25 | ALL MOTIONL5 | n_scenes | 151 | 151 | 0 | 0 | 是 |
| b | 25 | ALL MOTIONL5 | n_tasks | 10 | 10 | 0 | 0 | 是 |
| b | 25 | ALL M7 - M4 | point | -0.0314928425358 | -0.0314928425358 | 3.46944695195e-17 | 1e-09 | 是 |
| b | 25 | ALL M7 - M4 | lo95 | -0.0774936982395 | -0.0774936982395 | 9.71445146547e-17 | 1e-09 | 是 |
| b | 25 | ALL M7 - M4 | hi95 | 0.0128973525149 | 0.0128973525149 | 1.49186218934e-16 | 1e-09 | 是 |
| b | 25 | ALL M7 - M6 | point | 0.0327198364008 | 0.0327198364008 | 6.93889390391e-17 | 1e-09 | 是 |
| b | 25 | ALL M7 - M6 | lo95 | -0.0110186229356 | -0.0110186229356 | 3.55618312575e-16 | 1e-09 | 是 |
| b | 25 | ALL M7 - M6 | hi95 | 0.074854992277 | 0.074854992277 | 1.2490009027e-16 | 1e-09 | 是 |
| b | 25 | ALL M6 - M4 | point | -0.0642126789366 | -0.0642126789366 | 0 | 1e-09 | 是 |
| b | 25 | ALL M6 - M4 | lo95 | -0.106276258514 | -0.106276258514 | 4.85722573274e-16 | 1e-09 | 是 |
| b | 25 | ALL M6 - M4 | hi95 | -0.020675742528 | -0.020675742528 | 4.51028103754e-17 | 1e-09 | 是 |
| b | 25 | ALL M7: subset_dist == comp.pairs.bootstrap_distribution | max abs over resamples | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | ALL STAC: subset_dist == comp.pairs.bootstrap_distribution | max abs over resamples | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair order = pair_values_c25.csv pair_id | equal | 1 | 1 | 0 | 0 | 是 |
| b | 25 | pair values STAC | stac_single | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values SAFE | safe_lstm__seed0 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values SAFE | safe_lstm__seed1 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values SAFE | safe_lstm__seed2 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values SAFE | safe_lstm__mean | 0 | 5.55111512313e-17 | 5.55111512313e-17 | 1e-12 | 是 |
| b | 25 | pair values ACTPROBE | actprobe_full__seed0 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values ACTPROBE | actprobe_full__seed1 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values ACTPROBE | actprobe_full__seed2 | 0 | 0 | 0 | 1e-12 | 是 |
| b | 25 | pair values ACTPROBE | actprobe_full__mean | 0 | 0 | 0 | 1e-12 | 是 |
| a | 13 | number of four-run combinations = B/coverage.csv quads_B (task ALL) | count | 2508 | 2508 | 0 | 0 | 是 |
| a | 13 | per-pair matched = B/swap_by_pair.csv | max abs (816 pairs) | 0 | 1.11022302463e-16 | 1.11022302463e-16 | 1e-09 | 是 |
| a | 13 | per-pair reversed = B/swap_by_pair.csv | max abs (816 pairs) | 0 | 1.11022302463e-16 | 1.11022302463e-16 | 1e-09 | 是 |
| a | 13 | pooled D (M7) = B/contrasts.csv | point | 0.046466503268 | 0.046466503268 | 4.85722573274e-17 | 1e-09 | 是 |
| a | 13 | M6 control: D in T1, T2, T3 and pooled | max abs D | 0 | 0 | 0 | 0 | 是 |
| a | 25 | number of four-run combinations = B/coverage.csv quads_B (task ALL) | count | 1412 | 1412 | 0 | 0 | 是 |
| a | 25 | per-pair matched = B/swap_by_pair.csv | max abs (510 pairs) | 0 | 1.11022302463e-16 | 1.11022302463e-16 | 1e-09 | 是 |
| a | 25 | per-pair reversed = B/swap_by_pair.csv | max abs (510 pairs) | 0 | 1.11022302463e-16 | 1.11022302463e-16 | 1e-09 | 是 |
| a | 25 | pooled D (M7) = B/contrasts.csv | point | 0.22614379085 | 0.22614379085 | 0 | 1e-09 | 是 |
| a | 25 | M6 control: D in T1, T2, T3 and pooled | max abs D | 0 | 0 | 0 | 0 | 是 |
| c | 13 | Own(M4) | point | 0.677237612872 | 0.677237612872 | 0 | 1e-09 | 是 |
| c | 13 | Own(M4) | lo95 | 0.634175233106 | 0.634175233106 | 0 | 1e-09 | 是 |
| c | 13 | Own(M4) | hi95 | 0.717420771208 | 0.717420771208 | 0 | 1e-09 | 是 |
| c | 13 | Own(M4) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Own(M4) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Own(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Peer(M4) | point | 0.643297713146 | 0.643297713146 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M4) | lo95 | 0.597739744999 | 0.597739744999 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M4) | hi95 | 0.685734379719 | 0.685734379719 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M4) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Peer(M4) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Peer(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M4) | point | 0.649007921282 | 0.649007921282 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M4) | lo95 | 0.604231909955 | 0.604231909955 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M4) | hi95 | 0.690536027374 | 0.690536027374 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M4) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M4) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | R(M4) | point | 0.0339398997263 | 0.0339398997263 | 3.46944695195e-17 | 1e-09 | 是 |
| c | 13 | R(M4) | lo95 | 0.0207165385919 | 0.0207165385919 | 8.67361737988e-17 | 1e-09 | 是 |
| c | 13 | R(M4) | hi95 | 0.0492413170093 | 0.0492413170093 | 3.46944695195e-17 | 1e-09 | 是 |
| c | 13 | R(M4) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | R(M4) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | R(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Own(M6) | point | 0.607627964086 | 0.607627964086 | 0 | 1e-09 | 是 |
| c | 13 | Own(M6) | lo95 | 0.555955063014 | 0.555955063014 | 0 | 1e-09 | 是 |
| c | 13 | Own(M6) | hi95 | 0.657904463933 | 0.657904463933 | 0 | 1e-09 | 是 |
| c | 13 | Own(M6) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Own(M6) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Own(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Peer(M6) | point | 0.592658212468 | 0.592658212468 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M6) | lo95 | 0.541135947638 | 0.541135947638 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M6) | hi95 | 0.643779081917 | 0.643779081917 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M6) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Peer(M6) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Peer(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M6) | point | 0.595154503364 | 0.595154503364 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M6) | lo95 | 0.543828061821 | 0.543828061821 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M6) | hi95 | 0.646053586744 | 0.646053586744 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M6) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M6) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | R(M6) | point | 0.0149697516179 | 0.0149697516179 | 7.8062556419e-17 | 1e-09 | 是 |
| c | 13 | R(M6) | lo95 | 0.00803100545623 | 0.00803100545623 | 2.42861286637e-17 | 1e-09 | 是 |
| c | 13 | R(M6) | hi95 | 0.0235425282334 | 0.0235425282334 | 7.2858385991e-17 | 1e-09 | 是 |
| c | 13 | R(M6) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | R(M6) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | R(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Own(M7) | point | 0.623493975904 | 0.623493975904 | 0 | 1e-09 | 是 |
| c | 13 | Own(M7) | lo95 | 0.573662628914 | 0.573662628914 | 0 | 1e-09 | 是 |
| c | 13 | Own(M7) | hi95 | 0.672301263787 | 0.672301263787 | 0 | 1e-09 | 是 |
| c | 13 | Own(M7) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Own(M7) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Own(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Peer(M7) | point | 0.604582981608 | 0.604582981608 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M7) | lo95 | 0.555176325581 | 0.555176325581 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M7) | hi95 | 0.654517502526 | 0.654517502526 | 0 | 1e-09 | 是 |
| c | 13 | Peer(M7) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Peer(M7) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Peer(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M7) | point | 0.607721331185 | 0.607721331185 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M7) | lo95 | 0.558202537264 | 0.558202537264 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M7) | hi95 | 0.657332437144 | 0.657332437144 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(M7) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M7) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | PeerIncl(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | R(M7) | point | 0.0189109942957 | 0.0189109942957 | 3.46944695195e-18 | 1e-09 | 是 |
| c | 13 | R(M7) | lo95 | 0.00954461368461 | 0.00954461368461 | 1.73472347598e-18 | 1e-09 | 是 |
| c | 13 | R(M7) | hi95 | 0.0304198913979 | 0.0304198913979 | 8.67361737988e-17 | 1e-09 | 是 |
| c | 13 | R(M7) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | R(M7) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | R(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Own(stac_single) | point | 0.70831095081 | 0.70831095081 | 0 | 1e-09 | 是 |
| c | 13 | Own(stac_single) | lo95 | 0.661769804264 | 0.661769804264 | 0 | 1e-09 | 是 |
| c | 13 | Own(stac_single) | hi95 | 0.753640990849 | 0.753640990849 | 0 | 1e-09 | 是 |
| c | 13 | Own(stac_single) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Own(stac_single) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Own(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Peer(stac_single) | point | 0.670656511396 | 0.670656511396 | 0 | 1e-09 | 是 |
| c | 13 | Peer(stac_single) | lo95 | 0.623857319086 | 0.623857319086 | 0 | 1e-09 | 是 |
| c | 13 | Peer(stac_single) | hi95 | 0.71576893834 | 0.71576893834 | 0 | 1e-09 | 是 |
| c | 13 | Peer(stac_single) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Peer(stac_single) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Peer(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | PeerIncl(stac_single) | point | 0.67706622669 | 0.67706622669 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(stac_single) | lo95 | 0.629741486382 | 0.629741486382 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(stac_single) | hi95 | 0.721455029828 | 0.721455029828 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(stac_single) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | PeerIncl(stac_single) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | PeerIncl(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | R(stac_single) | point | 0.0376544394137 | 0.0376544394137 | 3.46944695195e-17 | 1e-09 | 是 |
| c | 13 | R(stac_single) | lo95 | 0.0187412721833 | 0.0187412721833 | 1.73472347598e-17 | 1e-09 | 是 |
| c | 13 | R(stac_single) | hi95 | 0.0563549219315 | 0.0563549219315 | 0 | 1e-09 | 是 |
| c | 13 | R(stac_single) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | R(stac_single) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | R(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Own(safe_lstm) | point | 0.685097076203 | 0.685097076203 | 0 | 1e-09 | 是 |
| c | 13 | Own(safe_lstm) | lo95 | 0.639319721715 | 0.639319721715 | 0 | 1e-09 | 是 |
| c | 13 | Own(safe_lstm) | hi95 | 0.731664104888 | 0.731664104888 | 0 | 1e-09 | 是 |
| c | 13 | Own(safe_lstm) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Own(safe_lstm) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Own(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | Peer(safe_lstm) | point | 0.659958304556 | 0.659958304556 | 0 | 1e-09 | 是 |
| c | 13 | Peer(safe_lstm) | lo95 | 0.612525131992 | 0.612525131992 | 0 | 1e-09 | 是 |
| c | 13 | Peer(safe_lstm) | hi95 | 0.707254849886 | 0.707254849886 | 0 | 1e-09 | 是 |
| c | 13 | Peer(safe_lstm) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | Peer(safe_lstm) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | Peer(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | PeerIncl(safe_lstm) | point | 0.664226545247 | 0.664226545247 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(safe_lstm) | lo95 | 0.617515104601 | 0.617515104601 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(safe_lstm) | hi95 | 0.711392683159 | 0.711392683159 | 0 | 1e-09 | 是 |
| c | 13 | PeerIncl(safe_lstm) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | PeerIncl(safe_lstm) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | PeerIncl(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 13 | R(safe_lstm) | point | 0.0251387716471 | 0.0251387716471 | 9.02056207508e-17 | 1e-09 | 是 |
| c | 13 | R(safe_lstm) | lo95 | 0.0136559496832 | 0.0136559496832 | 6.93889390391e-18 | 1e-09 | 是 |
| c | 13 | R(safe_lstm) | hi95 | 0.0385347752872 | 0.0385347752872 | 0 | 1e-09 | 是 |
| c | 13 | R(safe_lstm) | pairs | 26062 | 26062 | 0 | 0 | 是 |
| c | 13 | R(safe_lstm) | scenes | 480 | 480 | 0 | 0 | 是 |
| c | 13 | R(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Own(M4) | point | 0.818612871244 | 0.818612871244 | 0 | 1e-09 | 是 |
| c | 25 | Own(M4) | lo95 | 0.77568415261 | 0.77568415261 | 0 | 1e-09 | 是 |
| c | 25 | Own(M4) | hi95 | 0.855853225143 | 0.855853225143 | 0 | 1e-09 | 是 |
| c | 25 | Own(M4) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Own(M4) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Own(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Peer(M4) | point | 0.743546417231 | 0.743546417231 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M4) | lo95 | 0.695704983388 | 0.695704983388 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M4) | hi95 | 0.787484819796 | 0.787484819796 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M4) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Peer(M4) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Peer(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M4) | point | 0.758066439645 | 0.758066439645 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M4) | lo95 | 0.712640016954 | 0.712640016954 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M4) | hi95 | 0.799776614547 | 0.799776614547 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M4) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M4) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | R(M4) | point | 0.0750664540138 | 0.0750664540138 | 0 | 1e-09 | 是 |
| c | 25 | R(M4) | lo95 | 0.0495649169689 | 0.0495649169689 | 6.93889390391e-18 | 1e-09 | 是 |
| c | 25 | R(M4) | hi95 | 0.101758630299 | 0.101758630299 | 5.55111512313e-17 | 1e-09 | 是 |
| c | 25 | R(M4) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | R(M4) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | R(M4) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Own(M6) | point | 0.710634079055 | 0.710634079055 | 0 | 1e-09 | 是 |
| c | 25 | Own(M6) | lo95 | 0.656624317157 | 0.656624317157 | 0 | 1e-09 | 是 |
| c | 25 | Own(M6) | hi95 | 0.76155776075 | 0.76155776075 | 0 | 1e-09 | 是 |
| c | 25 | Own(M6) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Own(M6) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Own(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Peer(M6) | point | 0.666734916735 | 0.666734916735 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M6) | lo95 | 0.61235366057 | 0.61235366057 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M6) | hi95 | 0.722143123218 | 0.722143123218 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M6) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Peer(M6) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Peer(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M6) | point | 0.674734902366 | 0.674734902366 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M6) | lo95 | 0.621370795885 | 0.621370795885 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M6) | hi95 | 0.729201044198 | 0.729201044198 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M6) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M6) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | R(M6) | point | 0.0438991623202 | 0.0438991623202 | 5.55111512313e-17 | 1e-09 | 是 |
| c | 25 | R(M6) | lo95 | 0.0259816952916 | 0.0259816952916 | 5.55111512313e-17 | 1e-09 | 是 |
| c | 25 | R(M6) | hi95 | 0.0648621701757 | 0.0648621701757 | 1.38777878078e-17 | 1e-09 | 是 |
| c | 25 | R(M6) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | R(M6) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | R(M6) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Own(M7) | point | 0.763319539635 | 0.763319539635 | 0 | 1e-09 | 是 |
| c | 25 | Own(M7) | lo95 | 0.718126129404 | 0.718126129404 | 0 | 1e-09 | 是 |
| c | 25 | Own(M7) | hi95 | 0.808687653281 | 0.808687653281 | 0 | 1e-09 | 是 |
| c | 25 | Own(M7) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Own(M7) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Own(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Peer(M7) | point | 0.70373381755 | 0.70373381755 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M7) | lo95 | 0.65446151483 | 0.65446151483 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M7) | hi95 | 0.753973800692 | 0.753973800692 | 0 | 1e-09 | 是 |
| c | 25 | Peer(M7) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Peer(M7) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Peer(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M7) | point | 0.71506961507 | 0.71506961507 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M7) | lo95 | 0.667732836615 | 0.667732836615 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M7) | hi95 | 0.76440472037 | 0.76440472037 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(M7) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M7) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | PeerIncl(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | R(M7) | point | 0.0595857220857 | 0.0595857220857 | 6.93889390391e-18 | 1e-09 | 是 |
| c | 25 | R(M7) | lo95 | 0.039732112952 | 0.039732112952 | 4.16333634234e-17 | 1e-09 | 是 |
| c | 25 | R(M7) | hi95 | 0.0823344735991 | 0.0823344735991 | 1.38777878078e-17 | 1e-09 | 是 |
| c | 25 | R(M7) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | R(M7) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | R(M7) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Own(stac_single) | point | 0.843139790508 | 0.843139790508 | 0 | 1e-09 | 是 |
| c | 25 | Own(stac_single) | lo95 | 0.803709044456 | 0.803709044456 | 0 | 1e-09 | 是 |
| c | 25 | Own(stac_single) | hi95 | 0.878845607183 | 0.878845607183 | 0 | 1e-09 | 是 |
| c | 25 | Own(stac_single) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Own(stac_single) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Own(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Peer(stac_single) | point | 0.761420750894 | 0.761420750894 | 0 | 1e-09 | 是 |
| c | 25 | Peer(stac_single) | lo95 | 0.716749697944 | 0.716749697944 | 0 | 1e-09 | 是 |
| c | 25 | Peer(stac_single) | hi95 | 0.805766767265 | 0.805766767265 | 0 | 1e-09 | 是 |
| c | 25 | Peer(stac_single) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Peer(stac_single) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Peer(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | PeerIncl(stac_single) | point | 0.776883701884 | 0.776883701884 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(stac_single) | lo95 | 0.735157521362 | 0.735157521362 | 1.11022302463e-16 | 1e-09 | 是 |
| c | 25 | PeerIncl(stac_single) | hi95 | 0.818654625083 | 0.818654625083 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(stac_single) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | PeerIncl(stac_single) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | PeerIncl(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | R(stac_single) | point | 0.0817190396138 | 0.0817190396138 | 6.93889390391e-17 | 1e-09 | 是 |
| c | 25 | R(stac_single) | lo95 | 0.0576992055156 | 0.0576992055156 | 9.02056207508e-17 | 1e-09 | 是 |
| c | 25 | R(stac_single) | hi95 | 0.107488568286 | 0.107488568286 | 6.93889390391e-17 | 1e-09 | 是 |
| c | 25 | R(stac_single) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | R(stac_single) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | R(stac_single) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Own(safe_lstm) | point | 0.764063106168 | 0.764063106168 | 0 | 1e-09 | 是 |
| c | 25 | Own(safe_lstm) | lo95 | 0.716024252869 | 0.716024252869 | 0 | 1e-09 | 是 |
| c | 25 | Own(safe_lstm) | hi95 | 0.809568067742 | 0.809568067742 | 0 | 1e-09 | 是 |
| c | 25 | Own(safe_lstm) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Own(safe_lstm) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Own(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | Peer(safe_lstm) | point | 0.702927748322 | 0.702927748322 | 0 | 1e-09 | 是 |
| c | 25 | Peer(safe_lstm) | lo95 | 0.652012140359 | 0.652012140359 | 0 | 1e-09 | 是 |
| c | 25 | Peer(safe_lstm) | hi95 | 0.750964796436 | 0.750964796436 | 0 | 1e-09 | 是 |
| c | 25 | Peer(safe_lstm) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | Peer(safe_lstm) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | Peer(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | PeerIncl(safe_lstm) | point | 0.714654726497 | 0.714654726497 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(safe_lstm) | lo95 | 0.664277349379 | 0.664277349379 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(safe_lstm) | hi95 | 0.76157340286 | 0.76157340286 | 0 | 1e-09 | 是 |
| c | 25 | PeerIncl(safe_lstm) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | PeerIncl(safe_lstm) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | PeerIncl(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |
| c | 25 | R(safe_lstm) | point | 0.0611353578459 | 0.0611353578459 | 6.93889390391e-18 | 1e-09 | 是 |
| c | 25 | R(safe_lstm) | lo95 | 0.0407892123657 | 0.0407892123657 | 6.24500451352e-17 | 1e-09 | 是 |
| c | 25 | R(safe_lstm) | hi95 | 0.0849446712911 | 0.0849446712911 | 5.55111512313e-17 | 1e-09 | 是 |
| c | 25 | R(safe_lstm) | pairs | 15466 | 15466 | 0 | 0 | 是 |
| c | 25 | R(safe_lstm) | scenes | 340 | 340 | 0 | 0 | 是 |
| c | 25 | R(safe_lstm) | tasks | 10 | 10 | 0 | 0 | 是 |

全部錨點通過：True。

## 4. 各集合的配對數（(b)）

| c | 集合 | 配對 | 場景 | 任務 | 門檻 |
|---|---|---|---|---|---|
| 13 | ALL | 1190 | 188 | 10 |  |
| 13 | NEAR | 595 | 149 | 10 | 0.180372 |
| 13 | FAR | 595 | 145 | 10 | 0.180372 |
| 13 | NEAR3 | 397 | 126 | 10 | 0.0886306 |
| 13 | NEARL5 | 595 | 149 | 10 | 0.254615 |
| 25 | ALL | 815 | 151 | 10 |  |
| 25 | NEAR | 408 | 110 | 10 | 0.399012 |
| 25 | FAR | 407 | 103 | 9 | 0.399012 |
| 25 | NEAR3 | 272 | 93 | 10 | 0.171757 |
| 25 | NEARL5 | 408 | 111 | 10 | 0.622994 |

每個任務在各集合的配對數（各任務的場景數見 `progress_matched.csv` 中 row_type = task_count 的列）：

c = 13（配對數）：

| 任務 | ALL | NEAR | FAR | NEAR3 | NEARL5 |
|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 30 | 16 | 14 | 6 | 16 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | 20 | 6 | 14 | 2 | 5 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | 96 | 37 | 59 | 22 | 44 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 142 | 79 | 63 | 47 | 81 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_basket | 167 | 70 | 97 | 62 | 70 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | 140 | 77 | 63 | 65 | 80 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | 87 | 31 | 56 | 23 | 37 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate | 245 | 95 | 150 | 56 | 97 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate | 233 | 166 | 67 | 108 | 147 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | 30 | 18 | 12 | 6 | 18 |

c = 25（配對數）：

| 任務 | ALL | NEAR | FAR | NEAR3 | NEARL5 |
|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 20 | 10 | 10 | 5 | 7 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | 17 | 7 | 10 | 6 | 7 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | 93 | 31 | 62 | 15 | 41 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 142 | 118 | 24 | 88 | 117 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_basket | 143 | 50 | 93 | 32 | 58 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | 140 | 61 | 79 | 45 | 55 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | 71 | 10 | 61 | 7 | 15 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate | 100 | 65 | 35 | 46 | 64 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate | 83 | 50 | 33 | 25 | 38 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | 6 | 6 | 0 | 3 | 6 |

## 5. 剔除的重抽

(b) 所有子集統計量中，子集在某次重抽沒有權重而剔除的次數：最多 0 次（共 108 列，0 列有剔除）。(c) 的 64 列中，剔除次數最多 0 次（`a_motion_row.csv` 的 `n_drop`）。

## 6. (a) 的 M6 對照與合併重現

- c = 13：M6 在 T1、T2、T3 與合併的 D = 0、0、0、0（必須恰好是 0）。
- c = 25：M6 在 T1、T2、T3 與合併的 D = 0、0、0、0（必須恰好是 0）。
- 合併三箱後，每一對的 Matched、Reversed 與 `B/swap_by_pair.csv` 一致，D 與 `B/contrasts.csv` 一致（見第 3 節）。
