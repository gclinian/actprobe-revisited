# Stage S-E: headline numbers (π0.5 campaign 6 from campaign6_valid; π0 parts pending)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-21 05:50, `scripts/g0e_headline_SE.py`). Before = the three-seed build of 2026-11-19 15:24 (campaign 6 as recorded: 1,070 of 1,500 keys on GPU 0); after = campaign6_valid (1500 episodes, all GPU 1). [init] = bootstrap over scenes within task, [task] = over tasks. 'changed' = differs at the printed precision (section 1: the drafts' precision; sections 2-3: as shown). results/rep_pi05 is the same three-seed build as results/rep_pi05_s012 (step E02), so its rows repeat.

**Counts:** section 1 (draft components, π0 rows excluded): 3 compared, 2 changed under DR1 (2); section 2: 18 rows, 18 changed at the shown precision; P3 rows: 10, 10 changed; over all csv files of rep_pi05_s012, rep_pi05, rep_decomp: 18 interval flips across zero on difference rows (+ 2 in summary.md), 314 on other interval statements (correlations, rates), 0 sign reversals of a difference (section 5).

## 1. Headline components of the drafts (spec locators)

| id | component | draft | before | after | changed (DR1) | file |
|---|---|---|---|---|---|---|
| B7 | within-scene correlation, pi0.5 | 0.21 | 0.21 | 0.24 | **yes** | `rep_pi05/campaign_A1_icc.csv` |
| B7 | within-scene correlation, pi0 checkpoint | 0.12 | (GPU-0 derived) | pi0: NOT YET RE-RUN (stage S-F) | pending | `rep_pi0/campaign_A1_icc.csv` |
| B7 | SmolVLA x pi0.5 scene difficulty (Spearman of scene failure fractions within task) | 0.04 | 0.04 | 0.04 | no | `rep_pi05/campaign_P2_correlation.csv` |
| B9 | pi0.5 success rate, campaign 6 | 91.3 % | 91.3 | 90.6 | **yes** | `rep_pi05/episodes.csv` |
| B9 | pi0 checkpoint success rate, campaign 3b | 42 % | (GPU-0 derived) | pi0: NOT YET RE-RUN (stage S-F) | pending | `rep_pi0/episodes.csv` |

## 2. Rows with intervals

| quantity | before | after | changed | claim-level change | file |
|---|---|---|---|---|---|
| rep_pi05_s012: within-scene correlation (pooled pairwise ICC) | 0.210 [init 0.115, 0.294] [task 0.110, 0.274] | 0.245 [init 0.136, 0.339] [task 0.092, 0.368] | **yes** |  | `rep_pi05_s012/campaign_A1_icc.csv` |
| rep_pi05_s012: within-scene correlation (ANOVA ICC) | 0.218 [init 0.122, 0.301] [task 0.115, 0.278] | 0.252 [init 0.143, 0.347] [task 0.096, 0.372] | **yes** |  | `rep_pi05_s012/campaign_A1_icc.csv` |
| rep_pi05_s012: replicate reference m = 1, AUROC % | 60.5 [init 55.7, 64.7] [task 54.2, 64.7] (n_pairs 14999) | 62.2 [init 56.8, 67.0] [task 52.2, 73.1] (n_pairs 15685) | **yes** |  | `rep_pi05_s012/campaign_A2_reference_auroc.csv` |
| rep_pi05_s012: replicate reference m = 2, AUROC % | 66.7 [init 59.7, 72.0] [task 56.6, 72.9] (n_pairs 14999) | 66.8 [init 59.6, 72.5] [task 52.7, 80.2] (n_pairs 15685) | **yes** |  | `rep_pi05_s012/campaign_A2_reference_auroc.csv` |
| rep_pi05_s012: matched pairs STAC-Single q = 0.25, share % | 58.2 [init 49.3, 67.9] [task 50.0, 69.0] (n_pairs 158) | 55.7 [init 46.2, 64.7] [task 49.0, 63.4] (n_pairs 158) | **yes** |  | `rep_pi05_s012/campaign_A4_matched_pairs.csv` |
| rep_pi05_s012: matched pairs STAC-Single q = 0.50, share % | 75.6 [init 66.4, 85.2] [task 66.0, 90.1] (n_pairs 123) | 62.2 [init 51.9, 72.1] [task 50.7, 81.6] (n_pairs 127) | **yes** |  | `rep_pi05_s012/campaign_A4_matched_pairs.csv` |
| rep_pi05_s012: SmolVLA x pi0.5 scene failure fractions, task-centred Pearson | 0.054 [ci -0.039, 0.151] | 0.033 [ci -0.063, 0.127] | **yes** |  | `rep_pi05_s012/campaign_P2_correlation.csv` |
| rep_pi05_s012: SmolVLA x pi0.5 scene failure fractions, Spearman (Fisher, within task) | 0.039 [ci -0.042, 0.130] | 0.043 [ci -0.045, 0.162] | **yes** |  | `rep_pi05_s012/campaign_P2_correlation.csv` |
| rep_pi05_s012: SmolVLA x pi0.5, Mantel-Haenszel odds ratio of 'hard' cells | 1.30 | 1.23 | **yes** |  | `rep_pi05_s012/campaign_P2_correlation.csv` |
| rep_pi05: within-scene correlation (pooled pairwise ICC) | 0.210 [init 0.115, 0.294] [task 0.110, 0.274] | 0.245 [init 0.136, 0.339] [task 0.092, 0.368] | **yes** |  | `rep_pi05/campaign_A1_icc.csv` |
| rep_pi05: within-scene correlation (ANOVA ICC) | 0.218 [init 0.122, 0.301] [task 0.115, 0.278] | 0.252 [init 0.143, 0.347] [task 0.096, 0.372] | **yes** |  | `rep_pi05/campaign_A1_icc.csv` |
| rep_pi05: replicate reference m = 1, AUROC % | 60.5 [init 55.7, 64.7] [task 54.2, 64.7] (n_pairs 14999) | 62.2 [init 56.8, 67.0] [task 52.2, 73.1] (n_pairs 15685) | **yes** |  | `rep_pi05/campaign_A2_reference_auroc.csv` |
| rep_pi05: replicate reference m = 2, AUROC % | 66.7 [init 59.7, 72.0] [task 56.6, 72.9] (n_pairs 14999) | 66.8 [init 59.6, 72.5] [task 52.7, 80.2] (n_pairs 15685) | **yes** |  | `rep_pi05/campaign_A2_reference_auroc.csv` |
| rep_pi05: matched pairs STAC-Single q = 0.25, share % | 58.2 [init 49.3, 67.9] [task 50.0, 69.0] (n_pairs 158) | 55.7 [init 46.2, 64.7] [task 49.0, 63.4] (n_pairs 158) | **yes** |  | `rep_pi05/campaign_A4_matched_pairs.csv` |
| rep_pi05: matched pairs STAC-Single q = 0.50, share % | 75.6 [init 66.4, 85.2] [task 66.0, 90.1] (n_pairs 123) | 62.2 [init 51.9, 72.1] [task 50.7, 81.6] (n_pairs 127) | **yes** |  | `rep_pi05/campaign_A4_matched_pairs.csv` |
| rep_pi05: SmolVLA x pi0.5 scene failure fractions, task-centred Pearson | 0.054 [ci -0.039, 0.151] | 0.033 [ci -0.063, 0.127] | **yes** |  | `rep_pi05/campaign_P2_correlation.csv` |
| rep_pi05: SmolVLA x pi0.5 scene failure fractions, Spearman (Fisher, within task) | 0.039 [ci -0.042, 0.130] | 0.043 [ci -0.045, 0.162] | **yes** |  | `rep_pi05/campaign_P2_correlation.csv` |
| rep_pi05: SmolVLA x pi0.5, Mantel-Haenszel odds ratio of 'hard' cells | 1.30 | 1.23 | **yes** |  | `rep_pi05/campaign_P2_correlation.csv` |

## 3. π0.5 rows of the level table P3 (π0 row: NOT YET RE-RUN)

| quantity | before | after | changed |
|---|---|---|---|
| rep_pi05_s012: STAC-Single same-task q = 0.25, AUROC % | 61.8 [55.7, 67.2] (14999 pairs / 500 inits) | 59.9 [53.9, 65.1] (15685 pairs / 500 inits) | **yes** |
| rep_pi05_s012: replicate reference m = 1 (P3), AUROC % | 60.5 [55.7, 64.7] (14999 pairs / 500 inits) | 62.2 [56.8, 67.0] (15685 pairs / 500 inits) | **yes** |
| rep_pi05_s012: matched pairs STAC-Single q = 0.25 (P3), % | 58.2 [49.3, 67.9] (158 pairs / 79 inits) | 55.7 [46.2, 64.7] (158 pairs / 79 inits) | **yes** |
| rep_pi05_s012: matched pairs STAC-Single q = 0.50 (P3), % | 75.6 [66.4, 85.2] (123 pairs / 67 inits) | 62.2 [51.9, 72.1] (127 pairs / 69 inits) | **yes** |
| rep_pi05_s012: task prior, pooled AUROC % | 78.9 [73.9, 83.8] (179339 pairs / 500 inits) | 80.3 [75.6, 84.6] (191619 pairs / 500 inits) | **yes** |
| rep_pi05: STAC-Single same-task q = 0.25, AUROC % | 61.8 [55.7, 67.2] (14999 pairs / 500 inits) | 59.9 [53.9, 65.1] (15685 pairs / 500 inits) | **yes** |
| rep_pi05: replicate reference m = 1 (P3), AUROC % | 60.5 [55.7, 64.7] (14999 pairs / 500 inits) | 62.2 [56.8, 67.0] (15685 pairs / 500 inits) | **yes** |
| rep_pi05: matched pairs STAC-Single q = 0.25 (P3), % | 58.2 [49.3, 67.9] (158 pairs / 79 inits) | 55.7 [46.2, 64.7] (158 pairs / 79 inits) | **yes** |
| rep_pi05: matched pairs STAC-Single q = 0.50 (P3), % | 75.6 [66.4, 85.2] (123 pairs / 67 inits) | 62.2 [51.9, 72.1] (127 pairs / 69 inits) | **yes** |
| rep_pi05: task prior, pooled AUROC % | 78.9 [73.9, 83.8] (179339 pairs / 500 inits) | 80.3 [75.6, 84.6] (191619 pairs / 500 inits) | **yes** |

Episodes / failures: before 1500 / 131, after 1500 / 141.

## 4. Registered predictions Q24 and G4 (value, registered range, inside / outside)

| part | quantity | registered range / threshold | before | after | after inside? |
|---|---|---|---|---|---|
| Q24 (a) | failure rate % | 4-12 % | 8.7 (131 / 1500) | 9.4 (141 / 1500) [Wilson 8.0, 11.0] | inside (before: inside) |
| Q24 (b) | within-scene correlation (pooled pairwise ICC) [init] [task] | >= 0.25 | 0.210 [0.115, 0.294] [task 0.110, 0.274] | 0.245 [0.136, 0.339] [task 0.092, 0.368] | outside (before: outside) |
| Q24 (c) | share of failures in scenes where another of the three rollouts fails (k >= 2) | >= 33.3 % | 61.1 (80 / 131) | 60.3 (85 / 141) | inside (before: inside) |
| Q24 (d) | SmolVLA x pi0.5 scene difficulty, Spearman (Fisher, within task) | >= 0.15 | 0.039 [-0.042, 0.130] | 0.043 [-0.045, 0.162] | outside (before: outside) |
| Q24 (d), other form | task-centred Pearson | (>= 0.15) | 0.054 [-0.039, 0.151] | 0.033 [-0.063, 0.127] | outside |
| G4 | GPU-0 keys whose outcome differs from the original | 5-15 % | - | 7.1 (76 / 1069) [Wilson 5.7, 8.8] | inside |
| G4 | failure rate of the valid set % | 7.5-11.5 % (8.7 before) | 8.7 | 9.4 [Wilson 8.0, 11.0] | inside |
| G4 | within-scene correlation of the valid set | 0.14-0.30 (0.210 before) | 0.210 | 0.245 [0.136, 0.339] | inside |
| G4 | scene-difficulty correlation with SmolVLA (Spearman) | below 0.15 (0.04 before) | 0.039 | 0.043 [-0.045, 0.162] | inside |
| G4 | same, task-centred Pearson | below 0.15 | 0.054 | 0.033 [-0.063, 0.127] | inside |

## 5. Claim-level changes (DR1 (3), mechanical part)

Caution: every entry under rep_decomp below is a change of the SmolVLA decomposition rebuilt in stage S-C2 (files dated 2026-11-20 23:26; summary.md last edited 2026-11-21 01:54 in commit 856b3ab, the lead's second number audit). S-E wrote no file into results/rep_decomp (the master re-compares the whole directory). No entry concerns a π0.5 table.

### 5a. Interval of a difference moving between excluding and including zero (20)

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) #2 | task | [-11.469259184621599, -0.7614110391245257] | [-13.02156184578197, 1.4504456209564467] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=b-c | label=(b)-(c) | task | [1.6207722746357982, 6.428764830018382] | [-2.2871593780878974, 1.3486695363340702] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) | task | [1.0910089606124904, 5.453252220927086] | [-1.2860838238996706, 1.972451690881387] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M2 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | init | [-11.00902326141548, -0.3400970046851933] | [-10.753401257695652, 0.2259492788732291] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M5-plan | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-4.717177150291863, -0.4359912175999488] | [-3.9820701815799655, 0.3644692943075058] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | init | [-7.926025524704084, -0.5667209975550284] | [-7.249025850086236, 0.2107429050189639] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-7.860168105549409, -0.6357028797291807] | [-7.165385504228183, 0.2435787819683127] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | task | [-11.709380580488471, -0.7158882397765096] | [-11.685290397566028, 0.2239890477519479] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-12.183375992885107, -0.49169969969405863] | [-11.87013945595989, 0.3358821717524004] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M5-plan | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | task | [-2.5922213233729714, 0.7042801414402167] | [-2.891896869679615, -0.6569738530168139] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | task | [-13.471841665427126, 0.7981256739158366] | [-12.5428480217049, -0.26330462437946917] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | task | [-13.471841665427126, 0.7981256739158366] | [-12.643975955672836, -0.34260286997908745] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | init | [-10.882441530735045, 1.0764855887419453] | [-12.109462961876808, -0.3792060968084626] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=(b)-(c) | task | [-12.612900183200438, -1.8108256808579273] | [-16.762620915686878, 1.0502305238264231] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble_allfolds | contrast=b-c | label=(b)-(c) | init | [-10.679463785378097, 1.6998460609112116] | [-13.798248984419251, -2.321332012609268] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=b-c | label=(b)-(c) | task | [-10.736586605487876, -2.2792240477552372] | [-13.827338883677065, 1.7370122410453603] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) | init | [-7.890632133190359, 2.303588933365183] | [-10.253854796097968, -0.5468117385291692] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_energy | stat=deterministic | contrast=b-c | label=(b)-(c) #2 | task | [-11.220926066214613, -1.3033705167505427] | [-11.003059886791965, 0.16285474895365973] |
| rep_decomp | summary.md | Probes: same-fold-model pairs vs all pairs (seed mean; [init]) / table 1 / SAFE-MLP | (b)-(c) all folds | -2.7 [-7.9, +2.3] | -5.5 [-10.3, -0.5] |
| rep_decomp | summary.md | Reproduction check / table 1 / (d) - within #2 | this script [init] (pairs) | 6.2 [1.4, 11.1] | 5.0 [-0.0, 9.9] |

### 5a'. Interval statements of other quantities (correlations, rates; csv rows) moving between excluding and including zero (314)

DR1 (3) names 'an interval statement' without restricting it to differences; listed separately here.

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_anova_init | [-0.020833333333333495, 0.48601398601398577] | [0.3130841121495324, 1.0] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_pair_init | [-0.027397260273972622, 0.4791666666666667] | [0.3055555555555554, 0.9999999999999999] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | category=sh | icc_anova_init | [0.478723404255319, 0.5000000000000001] | [-0.027972027972027934, 8.673617379884034e-17] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_anova_init | [-0.042553191489361854, 0.38664812239221136] | [-0.07299270072992697, -0.006849315068493116] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_pair_init | [-0.04895104895104898, 0.3793103448275863] | [-0.07913669064748195, -0.013513513513513573] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_r | icc_anova_init | [-0.05000000000000012, -4.336808689942018e-17] | [-0.020833333333333363, 4.336808689942017e-17] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #2 | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #3 | init | [0.0, 1.0] | [0.2727272727272727, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #10 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #11 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #7 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #8 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #9 | init | [0.14285714285714285, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #6 | init | [0.5, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #10 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #2 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #3 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E | init | [0.0, 0.5] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | init | [0.5, 0.9] | [0.0, 0.8333333333333334] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #11 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #3 | init | [0.0, 0.5] | [0.16666666666666666, 0.8888888888888888] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #5 | init | [0.0, 1.0] | [0.1111111111111111, 0.8339285714285682] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #8 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #9 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=misplace | pairs=E #9 | init | [0.0, 0.75] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #2 | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #4 | init | [1.0, 1.0] | [0.0, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #6 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.6671874999999972] | [0.27702020202020206, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | init | [0.0, 0.8] | [0.181737012987013, 0.625] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | task | [0.0, 0.8333333333333334] | [0.1851010101010101, 0.6363636363636364] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.6, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | init | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.8, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | init | [0.0, 0.4166666666666667] | [0.08333333333333333, 0.5789473684210527] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | task | [0.0, 0.36363636363636365] | [0.10526315789473684, 0.5333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 0.6666666666666666] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | init | [0.0, 0.8571428571428571] | [0.125, 0.6] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=stall | pairs=E | task | [0.0, 0.8333333333333334] | [0.25, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.5384615384615384, 1.0] | [0.0, 0.5454545454545454] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=articulation_fail | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.8333333333333334, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.2, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=undone | pairs=E | task | [0.39285714285714285, 0.875] | [0.0, 0.47619047619047616] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.16666666666666666, 0.6666666666666666] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4, 0.875] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=carry_no_place | pairs=E | init | [0.12465277777777779, 0.8825163398692801] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.75, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.45454545454545453, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.17622549019607844, 0.7272727272727273] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4443333333333333, 0.875] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.5, 0.6] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7334210526315784] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.5184865900383141, 0.9285714285714286] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=articulation_fail | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.07692307692307693, 0.637121212121208] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.35714285714285715, 0.9333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.1774176110513782, -0.055694961220763575] | [-0.12201892204699094, 0.22782790212405193] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.22350015508242124, -0.06654108591169239] | [-0.12281732283541322, 0.5414204115062898] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.29682015094361575, 0.14039777094029382] | [-0.41991846779411285, -0.10144794009563025] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.29064203985625603, 0.16889229574284323] | [-0.42519487474741846, -0.04847858335582083] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | spearman | [0.010262318117069931, 0.5476010242200632] | [-0.08623609237526926, 0.5117375574862758] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.24424612766456263, 0.3139437647263627] | [-0.3598304541831236, -0.15698291813518547] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.25613347172471695, 0.3220665177330785] | [-0.36478371403614823, -0.16791252361607342] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson | [-0.21123208888878361, -0.013386837322296284] | [-0.13645201074164792, 0.31866017617140535] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_anova_init | [-0.020833333333333495, 0.48601398601398577] | [0.3130841121495324, 1.0] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_pair_init | [-0.027397260273972622, 0.4791666666666667] | [0.3055555555555554, 0.9999999999999999] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | category=sh | icc_anova_init | [0.478723404255319, 0.5000000000000001] | [-0.027972027972027934, 8.673617379884034e-17] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_anova_init | [-0.042553191489361854, 0.38664812239221136] | [-0.07299270072992697, -0.006849315068493116] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_pair_init | [-0.04895104895104898, 0.3793103448275863] | [-0.07913669064748195, -0.013513513513513573] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_r | icc_anova_init | [-0.05000000000000012, -4.336808689942018e-17] | [-0.020833333333333363, 4.336808689942017e-17] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #2 | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #3 | init | [0.0, 1.0] | [0.2727272727272727, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #10 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #11 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #7 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #8 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #9 | init | [0.14285714285714285, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #6 | init | [0.5, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #10 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #2 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #3 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E | init | [0.0, 0.5] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | init | [0.5, 0.9] | [0.0, 0.8333333333333334] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #11 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #3 | init | [0.0, 0.5] | [0.16666666666666666, 0.8888888888888888] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #5 | init | [0.0, 1.0] | [0.1111111111111111, 0.8339285714285682] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #8 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #9 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=misplace | pairs=E #9 | init | [0.0, 0.75] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #2 | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #4 | init | [1.0, 1.0] | [0.0, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #6 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.6671874999999972] | [0.27702020202020206, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | init | [0.0, 0.8] | [0.181737012987013, 0.625] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | task | [0.0, 0.8333333333333334] | [0.1851010101010101, 0.6363636363636364] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.6, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | init | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.8, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | init | [0.0, 0.4166666666666667] | [0.08333333333333333, 0.5789473684210527] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | task | [0.0, 0.36363636363636365] | [0.10526315789473684, 0.5333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 0.6666666666666666] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | init | [0.0, 0.8571428571428571] | [0.125, 0.6] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=stall | pairs=E | task | [0.0, 0.8333333333333334] | [0.25, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.5384615384615384, 1.0] | [0.0, 0.5454545454545454] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=articulation_fail | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.8333333333333334, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.2, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=undone | pairs=E | task | [0.39285714285714285, 0.875] | [0.0, 0.47619047619047616] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.16666666666666666, 0.6666666666666666] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4, 0.875] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=carry_no_place | pairs=E | init | [0.12465277777777779, 0.8825163398692801] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.75, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.45454545454545453, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.17622549019607844, 0.7272727272727273] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4443333333333333, 0.875] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.5, 0.6] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7334210526315784] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.5184865900383141, 0.9285714285714286] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=articulation_fail | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.07692307692307693, 0.637121212121208] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.35714285714285715, 0.9333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.1774176110513782, -0.055694961220763575] | [-0.12201892204699094, 0.22782790212405193] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.22350015508242124, -0.06654108591169239] | [-0.12281732283541322, 0.5414204115062898] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.29682015094361575, 0.14039777094029382] | [-0.41991846779411285, -0.10144794009563025] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.29064203985625603, 0.16889229574284323] | [-0.42519487474741846, -0.04847858335582083] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | spearman | [0.010262318117069931, 0.5476010242200632] | [-0.08623609237526926, 0.5117375574862758] |
| rep_pi05 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.24424612766456263, 0.3139437647263627] | [-0.3598304541831236, -0.15698291813518547] |
| rep_pi05 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.25613347172471695, 0.3220665177330785] | [-0.36478371403614823, -0.16791252361607342] |
| rep_pi05 | campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson | [-0.21123208888878361, -0.013386837322296284] | [-0.13645201074164792, 0.31866017617140535] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=e-d | label=(e)-(d) #2 | task | [-0.8992897649826137, 16.021744342811672] | [4.20465708258918, 17.485005014750392] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [1.0724622595549496, 22.776525680797725] | [-1.2317798870080006, 22.80815258546317] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | init | [-10.783113178475773, 0.06623476406925052] | [-11.549043004487451, -0.4461483508890409] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-9.283284300764013, 0.17646369196018075] | [-9.348114449308813, -0.9571408941107664] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=e-d | label=(e)-(d) #2 | task | [-0.048683070257405564, 16.30380436773353] | [3.122564779744307, 16.74818176556286] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-9.190761067842418, -0.7018857849279561] | [-7.878615770127029, 1.407467293396871] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [0.4417019552494861, 22.484195105217356] | [-0.7599816958663418, 22.614633819051964] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=e-d | label=(e)-(d) | task | [-0.6879233067104383, 23.48431769715648] | [0.613071384029707, 26.51517576538488] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=f-b | label=(f)-(b) #2 | task | [-11.106475289092907, -0.9448154065240713] | [-11.556270700810108, 3.450434059396332] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-0.5818778119013469, 25.29390980903378] | [0.11356033415873723, 26.118259403156564] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-9.664978060608314, -1.8928257685383136] | [-10.53853694071959, 0.13141186615917394] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=e-d | label=(e)-(d) | task | [-1.0462325364746692, 22.753481838907707] | [2.52181430792175, 25.986861309515934] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-11.615227432681026, -0.204940357856321] | [-9.474309398601998, 2.2170507639640107] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) #2 | task | [-0.6753198793108179, 18.57218833452774] | [0.2756911051128251, 18.4632823119022] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.4066479505644602, 24.185787996526784] | [0.3153560524749424, 24.335564109710997] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-13.245475136571388, -5.0247310500899065] | [-7.483012661640644, 6.138220807038418] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-8.936468218978295, 2.8899990494562138] | [-8.694113377374123, -0.230006191523896] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) | task | [0.46098983675558897, 4.646363471797373] | [-2.7116715488530714, 6.408343819831341] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-8.722623954921492, -2.1141767111423313] | [-7.1344113641336095, 1.4747587734803993] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) | task | [0.02453308067265017, 2.378291541524058] | [-0.9731498360357727, 6.0867842285921165] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [0.45311498290507324, 5.82732878088581] | [-1.0160640503724414, 5.253423917775633] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_SH_M4w | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-3.8799961637665916, -0.7804027363047544] | [-4.2156852539834535, 0.18759345708722736] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1+plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | init | [0.08948817742271055, 8.46387036921455] | [-0.15071326893152426, 8.284030248982365] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M2 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | init | [0.4353380564045015, 8.935406553255019] | [-0.6738523943297342, 8.150752538655096] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M2 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [0.4659096116183337, 6.30696855310236] | [-1.1010407721574487, 5.556476023706165] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | init | [-0.17319597589709912, 8.13312660972171] | [0.1017315780489095, 9.121965250225543] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-0.8879042559602525, 8.377298727953814] | [0.2568527822366418, 7.960703528114464] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-0.6959083435091419, 6.037039297265614] | [0.04094633950205068, 5.479442474927842] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M4w | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-2.399198893814553, 0.3094512740540488] | [-2.1886003040535322, -0.13146181474807767] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-4.28423575149795, -0.6556986577665279] | [-3.697906255249777, 0.05517555204693073] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-2.738505736387756, 21.902853274065524] | [4.996354137287962, 24.29463803721525] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.297908634173166, 20.82424965083326] | [4.025969229961065, 23.219360449385725] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-11.800550153993411, -2.039877479197827] | [-9.951121809573477, 0.04050613966202265] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-2.7434123664539976, 21.89813995215272] | [4.99515033244191, 24.29463803721525] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.3021247958588964, 20.823300010890637] | [4.031997823057368, 23.22525769370283] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-11.803890799656626, -2.0856822734904155] | [-9.951121809573477, 0.061506099997837155] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=f-b | label=(f)-(b) | task | [-7.478708974476921, -0.5873839979370107] | [-8.685025619687707, 3.4751015766669697] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) | task | [-9.170498412243344, -1.5170781652502356] | [-7.920012739935572, 2.919087659746875] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_energy | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | task | [-0.0381775558645944, 12.99344297033221] | [0.19788024565087106, 13.726890383685994] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=e-d | label=(e)-(d) #2 | init | [0.1559626984580571, 14.338061493772337] | [-0.10890681854595961, 14.803309328434603] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | init | [-0.1430644000466113, 12.181309120514303] | [0.24949938577348865, 12.42081621246146] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=e-d | label=(e)-(d) | task | [0.17129088186137675, 21.27236028493357] | [-1.036151367464947, 22.36755754583202] |

### 5b. Sign of a difference reverses (0)

| dir | file | row | column | before | after |
|---|---|---|---|---|---|

## 6. How S-E was run and what is not in the tables

- `bash scripts/g0b_rebuild.sh S-E` (real), 2026-11-21 05:42-05:46, checkpoint 8f2b362; E01 rc 0 (119 s), E02 rc 0 (115 s); no GPU-0 assertion. Labels for 1,522 π0.5 episodes (1,500 campaign + 22 validation) recomputed (MuJoCo replay, CPU). Log `logs/gpu0_rerun/g0b_rebuild_S-E.log`.
- `results/gpu0_rerun/rep_pi05_valid/` (written by the π0.5 chain 03:14-03:17) is neither read nor written by S-E (no S-E script references it; it is a read-only 'special' entry for analyses). The chain's pipeline there did NOT finish: dataset + labels were written, `rep_pi05_analysis.py` stopped (rc 1) with FileNotFoundError `results/rep_pi0/episodes.csv` (run outside the overlay, without the π0-pending switch); no tables, no summary.md. The 'after' column of `pi05_campaign6_effect.md` therefore still says 'pending'; the values are here (section 2 / 4).
- π0: P3 π0 row and P4 (π0 x π0.5) are 'pi0: NOT YET RE-RUN on GPU 1' (π0-pending mode); `campaign_P4_status.csv` replaces the P4 tables (P4_cells / P4_correlation / P4_cross_reference / P4_type_agreement only in the snapshot).
- Only in the snapshot, not produced by the mapped S-E commands: `rep_pi05*/validation*` (the separate validation group, `--groups validation`; its 22 episodes are GPU 1 but the files were not rebuilt) and `rep_decomp/decomp_pi05*.csv` (left over from the aborted six-seed default build of 2026-11-19 23:27, JOURNAL.md [exp-P5] 23:28; written only by a default build into results/rep_pi05; not cited by paper/ or rounds/ according to grep). Both remain GPU-0-derived in the snapshot and absent in results/.
