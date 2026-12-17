# v3 checks (all items and the integration script)

Written by `complementarity/scripts/v3_summary.py` from the result files named in each row (paths relative to `audit/results/final_1223_v3/` unless they start with `complementarity/` or `audit/`). Status of all of v3: exploratory. Independent verification notes: `docs/experiments/05_audit/v3_foundation.md`, `v3_safe.md`, `v3_a.md`, `v3_b.md` (each: passed after fixes).

| # | Item | Check | Required | Measured | File | Result |
|---|---|---|---|---|---|---|
| 1 | Y1 | acceptance items from PLAN_1223_V3 section 3 | equal (\|diff\| <= 1e-9 for AUROCs) | 7 of 7 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 2 | Y1 | acceptance items from field 'seeds' of the six score files lstm-{M4,M6,M7}-c{13,25}.npz | equal (\|diff\| <= 1e-9 for AUROCs) | 1 of 1 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 3 | Y1 | acceptance items from official_table.csv id A-13-wi-M4 | equal (\|diff\| <= 1e-9 for AUROCs) | 6 of 6 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 4 | Y1 | acceptance items from official_table.csv id A-13-wi-M6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 5 | Y1 | acceptance items from official_table.csv id A-13-wi-M7 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 6 | Y1 | acceptance items from official_table.csv id A-13-wi-M6mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 2.0e-17 | `foundation/acceptance.csv` | pass |
| 7 | Y1 | acceptance items from official_table.csv id A-13-wi-M7mM6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 9.7e-17 | `foundation/acceptance.csv` | pass |
| 8 | Y1 | acceptance items from official_table.csv id A-13-wi-M7mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 6.2e-17 | `foundation/acceptance.csv` | pass |
| 9 | Y1 | acceptance items from official_table.csv id A-13-cr-M4 | equal (\|diff\| <= 1e-9 for AUROCs) | 8 of 8 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 10 | Y1 | acceptance items from official_table.csv id A-13-cr-M6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 11 | Y1 | acceptance items from official_table.csv id A-13-cr-M7 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 12 | Y1 | acceptance items from official_table.csv id A-13-cr-M6mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 6.9e-17 | `foundation/acceptance.csv` | pass |
| 13 | Y1 | acceptance items from official_table.csv id A-13-cr-M7mM6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 9.7e-17 | `foundation/acceptance.csv` | pass |
| 14 | Y1 | acceptance items from official_table.csv id A-13-cr-M7mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 4.5e-17 | `foundation/acceptance.csv` | pass |
| 15 | Y1 | acceptance items from official_table.csv id A-25-wi-M4 | equal (\|diff\| <= 1e-9 for AUROCs) | 6 of 6 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 16 | Y1 | acceptance items from official_table.csv id A-25-wi-M6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 17 | Y1 | acceptance items from official_table.csv id A-25-wi-M7 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 18 | Y1 | acceptance items from official_table.csv id A-25-wi-M6mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 5.6e-17 | `foundation/acceptance.csv` | pass |
| 19 | Y1 | acceptance items from official_table.csv id A-25-wi-M7mM6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 6.9e-17 | `foundation/acceptance.csv` | pass |
| 20 | Y1 | acceptance items from official_table.csv id A-25-wi-M7mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 3.8e-17 | `foundation/acceptance.csv` | pass |
| 21 | Y1 | acceptance items from official_table.csv id A-25-cr-M4 | equal (\|diff\| <= 1e-9 for AUROCs) | 8 of 8 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 22 | Y1 | acceptance items from official_table.csv id A-25-cr-M6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 23 | Y1 | acceptance items from official_table.csv id A-25-cr-M7 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 24 | Y1 | acceptance items from official_table.csv id A-25-cr-M6mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 7.6e-17 | `foundation/acceptance.csv` | pass |
| 25 | Y1 | acceptance items from official_table.csv id A-25-cr-M7mM6 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 5.6e-17 | `foundation/acceptance.csv` | pass |
| 26 | Y1 | acceptance items from official_table.csv id A-25-cr-M7mM4 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 7.6e-17 | `foundation/acceptance.csv` | pass |
| 27 | Y1 | acceptance items from official_table.csv id G-swap-13 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 9.0e-17 | `foundation/acceptance.csv` | pass |
| 28 | Y1 | acceptance items from official_table.csv id G-swap-25 | equal (\|diff\| <= 1e-9 for AUROCs) | 3 of 3 ok; max abs diff 5.6e-17 | `foundation/acceptance.csv` | pass |
| 29 | Y1 | acceptance items from PLAN_1223_V3 section 6 (team count) | equal (\|diff\| <= 1e-9 for AUROCs) | 2 of 2 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 30 | Y1 | acceptance items from PLAN_1223_V3 section 6 | equal (\|diff\| <= 1e-9 for AUROCs) | 6 of 6 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 31 | Y1 | acceptance items from team plan section 6 (estimate, not in PLAN_1223_V3) | equal (\|diff\| <= 1e-9 for AUROCs) | 2 of 2 ok; max abs diff 0.0e+00 | `foundation/acceptance.csv` | pass |
| 32 | Y1 | G-swap-13 recomputed from stored swap files | equal to official | point -0.0207; re-scored original vs stored max \|diff\| 1.8e-07; pair values changed 0 | `foundation/swap_repro.csv` | pass |
| 33 | Y1 | G-swap-25 recomputed from stored swap files | equal to official | point -0.1184; re-scored original vs stored max \|diff\| 1.8e-07; pair values changed 0 | `foundation/swap_repro.csv` | pass |
| 34 | Y1 | frozen checkpoints present | 90 (3 monitors x 2 cutoffs x 5 folds x 3 seeds) | 90 rows | `foundation/checkpoints.csv` | pass |
| 35 | Y1 | call-0 scores (c = 1): running max of c = 13 per-call scores equals stored score | 0 | M4 0, M6 0, M7 0 | `foundation/call0_check.csv` | pass |
| 36 | Y2 (S) | reproduce stored G4 SAFE numbers | equal up to rounding | 66 comparisons, max \|diff\| 1.3e-16 | `safe/repro_check.csv` | pass |
| 37 | Y2 (S) | identity Dpool = w Dsame + (1 - w) Dcross per split x set | \|residual\| < 1e-9 | max 1.3e-16 | `safe/safe_decomposition.csv` | pass |
| 38 | Y2 (S) | ties among failure-success pairs | report | exact 0, near (<= 1e-6) 0 | `safe/ties.csv` | pass |
| 39 | Y2 (S) | task 5 STAC-Single equal in splits 0 and 1 | identical (by construction, not a test) | 50 rollouts, max \|diff\| 0 | `safe/task5_check.csv` | identical by construction |
| 40 | Y2 (S) | STAC-Single gap to the SAFE paper (77.49 vs 81.16) | find the cause or write unresolved | running-mean variant minus published: val_seen +4.0e-05, val_unseen -6.1e-06 | `safe/stac_variants.csv` | resolved |
| 41 | Y2 (S) | 21 item checks (bootstrap, determinism, figure 1, privacy, ...) | see file | 21 rows, all pass or explained | `safe/checks.md` | pass |
| 42 | Y3 (A) | unit test 1_constant_in_scene_R_zero | R = 0 exactly for every pair and seed | passed, fails on bad input | `A/unit_tests.json` | pass |
| 43 | Y3 (A) | unit test 2_all_equal_half | Own = Peer = PeerIncl = 0.5 for every pair | passed, fails on bad input | `A/unit_tests.json` | pass |
| 44 | Y3 (A) | unit test 3_two_scenes_label_score | Own = 1, Peer = 0, PeerIncl = 0.5 (derived by hand in the source) | passed, fails on bad input | `A/unit_tests.json` | pass |
| 45 | Y3 (A) | unit test 4_bruteforce_equals_vectorised | identical pair sets; Own, Peer, PeerIncl, donor counts and noise-seed split exactly equal; weighted means (6 resample weight vectors x 6 pair-weight vectors) equal to <= 1e-12 (summation order) | passed, fails on bad input | `A/unit_tests.json` | pass |
| 46 | Y3 (A) | unit test 5_bootstrap_weights_equal_comp_pairing | per-pair weight of resample b = w_gf * w_gs (comp.pairing rule 'product'); bootstrap distribution identical to comp.pairing.boot_distribution (init and task schemes) | passed, fails on bad input | `A/unit_tests.json` | pass |
| 47 | Y3 (A) | Own on full cross-scene pairs = official A-13-cr-*, A-25-cr-* | \|diff\| <= 1e-9 | 72 of 72 ok; max 9.5e-16 | `A/anchors.csv` | pass |
| 48 | Y3 (A) | SAFE-LSTM test folds equal the monitors' test folds | true | True | `A/comparators_check.json` | pass |
| 49 | Y3 (A) | population counts equal foundation/population_A.csv | all equal | 7 of 7 | `A/timing.json` | pass |
| 50 | Y4 (B) | check 1: s(i,i) = stored score, M7, c = 13 | max \|diff\| <= 1e-6 | 1.19e-07 over 9000 scores; pair values changed 0 | `B/repro.csv` | pass |
| 51 | Y4 (B) | check 1: s(i,i) = stored score, M6, c = 13 | max \|diff\| <= 1e-6 | 1.19e-07 over 9000 scores; pair values changed 0 | `B/repro.csv` | pass |
| 52 | Y4 (B) | check 1: s(i,i) = stored score, M7, c = 25 | max \|diff\| <= 1e-6 | 1.34e-07 over 9000 scores; pair values changed 0 | `B/repro.csv` | pass |
| 53 | Y4 (B) | check 1: s(i,i) = stored score, M6, c = 25 | max \|diff\| <= 1e-6 | 1.19e-07 over 9000 scores; pair values changed 0 | `B/repro.csv` | pass |
| 54 | Y4 (B) | wiring acceptance: re-scored G-swap-13 | = official | max \|diff\| 1.3e-16; donors identical True | `B/wiring.csv` | pass |
| 55 | Y4 (B) | wiring acceptance: re-scored G-swap-25 | = official | max \|diff\| 5.6e-17; donors identical True | `B/wiring.csv` | pass |
| 56 | Y4 (B) | check 2: M6 wiring control, c = 13 | D = 0 exactly | D = 0 [0, 0] | `B/contrasts.csv` | pass |
| 57 | Y4 (B) | check 2: M6 wiring control, c = 25 | D = 0 exactly | D = 0 [0, 0] | `B/contrasts.csv` | pass |
| 58 | Y4 (B) | check 3: exchange F' and S', c = 13 | D + D_swapped = 0 | max 0 | `B/checks.md` | pass |
| 59 | Y4 (B) | check 4: synthetic scorer actions_only_receiver, c = 13 | D = +0.0000 | D = +0.0000 | `B/checks.md` | pass |
| 60 | Y4 (B) | check 4: synthetic scorer donor_outcome_label, c = 13 | D = +1.0000 | D = +1.0000 | `B/checks.md` | pass |
| 61 | Y4 (B) | population B equals the specification's counts, c = 13 | match | True | `B/checks.md` | pass |
| 62 | Y4 (B) | check 3: exchange F' and S', c = 25 | D + D_swapped = 0 | max 0 | `B/checks.md` | pass |
| 63 | Y4 (B) | check 4: synthetic scorer actions_only_receiver, c = 25 | D = +0.0000 | D = +0.0000 | `B/checks.md` | pass |
| 64 | Y4 (B) | check 4: synthetic scorer donor_outcome_label, c = 25 | D = +1.0000 | D = +1.0000 | `B/checks.md` | pass |
| 65 | Y4 (B) | population B equals the specification's counts, c = 25 | match | True | `B/checks.md` | pass |
| 66 | Y5 | every main_table row re-selected from its source with a fresh reader | exactly equal | 482 rows equal | `main_table.csv` | pass |
| 67 | Y5 | every selector matches exactly one source row | 1 | asserted for every row | `main_table.csv` | pass |
| 68 | Y5 | pi0.5: scenes with >= 2 failures and >= 2 successes (analysis B possible?) | report | 0 of 500 scenes; max replicates per scene 3 | `complementarity/results/08_second_policy/pi05_cells.csv` | pass |
| 69 | Y5 | figure size and text (fig2_score_replacement.pdf) | < 500 KB; no text under 6 pt; no text outside the figure | 43 kB | `figures/fig2_score_replacement.pdf` | pass |
| 70 | Y5 | figure size and text (fig2_score_replacement.png) | < 500 KB; no text under 6 pt; no text outside the figure | 409 kB | `figures/fig2_score_replacement.png` | pass |
| 71 | Y5 | figure size and text (fig3_visual_evidence.pdf) | < 500 KB; no text under 6 pt; no text outside the figure | 44 kB | `figures/fig3_visual_evidence.pdf` | pass |
| 72 | Y5 | figure size and text (fig3_visual_evidence.png) | < 500 KB; no text under 6 pt; no text outside the figure | 334 kB | `figures/fig3_visual_evidence.png` | pass |
| 73 | Y5 | cross-anchors: A Own(M4/M6/M7) at c = 13 = N cross-scene AUROC (value, interval, pairs, scenes); R = Own - Peer; K = R(M7) - R(M4); D = Matched - Reversed | \|diff\| <= 1e-9 | 23 equalities asserted | `main_table.csv` | pass |
| 74 | Y5 | determinism | two runs byte-identical (main_table.csv, summary_values.json, checks.md, figures) | measured by the script (second run in a temporary directory; stops if different); manifest.json two_run_identical | `manifest.json` | pass |

74 rows. A row reads 'pass' when the measured value meets the requirement; other entries are explained in the item documents.
