# Number audit of round 7 (and round 8 §0 / §4.1, REPORT.md §0, Paper M, ledger rows of 2026-11-20, predictions Q29-Q45 / G1, GPU-0 effect file)

[exp-Audit7], 2026-11-20. Auditor did not produce any of the numbers. Every row is in `results/audit/round-07.csv` (one row per audited statement; a row may bundle the numbers of one table row when they come from one source row). Own recomputation from saved scores: `scratch/audit7/recompute_cv.py`, `recompute_cv_mc.py`, `recompute_t1.py` (outputs `recompute_*.csv`, notes `recompute_notes.txt`). Monte-Carlo tolerance for bootstrap endpoints: 0.3 point in the `all` view, 0.6 in the `locked` view (30 replicate bootstraps of 2,000 draws: endpoint sd 0.03-0.16 / 0.04-0.22; file vs own mean at most 0.25 / 0.54).

## 1. Totals per document

| document | rows checked | yes | rounding | no | ambiguous | not_found |
|---|---|---|---|---|---|---|
| `rounds/07/REPORT.md` | 254 | 215 | 9 | 18 | 11 | 1 |
| `rounds/08/REPORT.md` | 21 | 17 | 0 | 3 | 1 | 0 |
| `REPORT.md` | 16 | 14 | 0 | 1 | 1 | 0 |
| `paper/M/draft.md` | 21 | 16 | 1 | 3 | 0 | 1 |
| `results.tsv` | 32 | 28 | 0 | 2 | 2 | 0 |
| `predictions.tsv` | 39 | 28 | 3 | 5 | 3 | 0 |
| `results/gpu0_rerun/effect.md` | 29 | 23 | 0 | 3 | 0 | 3 |
| **all** | 412 | 341 | 13 | 35 | 18 | 5 |

`no` = wrong at the printed precision or a wrong count/range; `rounding` = off by one unit in the last digit (mostly differences computed from rounded cell values); `ambiguous` = defensible under one reading, wrong or misleading under another; `not_found` = no result file holds the number.

**Recomputation from saved scores (own code):** all ten cross-validated cells, views `all` and `locked`, stack_shrunk (paper metric on the composed score, same-task q .25 on the evidence), ActProbe (tie-snapped as in the audit) and STAC-Single: max |own - cells.csv| = 2.8e-14. ActProbe scores read from 156 runs: 97 GPU-1 re-runs through `results/gpu0_rerun/valid/J2`, 59 originals recorded GPU1; no GPU-0 original. Seen / unseen / ten-cell mean differences equal `means.csv` to 1e-3; own task-cluster bootstrap endpoints within MC tolerance (largest: seen run25 stack - ActProbe upper end 9.94 in the file vs 9.70 +- 0.09 own, z = 2.6, inside 0.3). Table-1 protocol: per-cell values, nine-cell means (76.567 / 74.692 / 75.756; 68.942 / 66.398; 75.838 / 70.764) and cell counts (6 / 7 / 8 of 9 ahead of retrained, 5 of 9 ahead of published) reproduced exactly; Table-1 bootstrap intervals not recomputed.

## 2. Mismatches (`no`)

| id | document | location | quoted | correct / source value | source | what to change |
|---|---|---|---|---|---|---|
| A7-049 | `rounds/07/REPORT.md` | §5.1 why 1 (L250) | training-free score wins on pi0 (67.3; every learned model 60-66) | learned D1/D6/D13 variants on pi0: 50.0-65.9 (d1_lr2_tstd 50.0, d1_rank_all_tstd 55.3, d1_res2_tstd 57.2, d1_lr2_raw 57.7, d1_rank2/d1_bal_all 59.1); the 60-66 range holds only for the best ones | `results/method/screen.tsv` pi0_seen_run25 of all learned variants (D1, D6, D13) | change 'every learned model 60-66' to 'the learned models 50-66 (the best ones 60-66)'; m_batch1.md says 'best learned 60-66' |
| A7-057 | `rounds/07/REPORT.md` | §5.1 why 5 (L266) | Sequential statistics (D2) ... (+-2) | +1.58, +0.02, +0.07, +0.35, +1.05, -3.47 (d2_eproc_task) | `results/method/screen.tsv` D2 minus ref_stac, seen mean | one of six D2 variants (e-process) is 3.5 below: write '-3.5 to +1.6' or 'five of six within +-2'; same in register D2 row ('within +-2') |
| A7-061 | `rounds/07/REPORT.md` | §5.1 why 7 (L271) | development parts of 208-483 pairs in four settings | 190-483 (the four small settings are pi0 208, OpenVLA 371, pi0.5-S 483, pi0.5-L 190) | `results/method/m_batch1.md` caveat 2: pi0 208, OpenVLA 371, GR00T 9,545, pi0.5-S 483, pi0.5-L 190 | change '208-483' to '190-483' |
| A7-067 | `rounds/07/REPORT.md` | §5.1 directions (L283) | D1 - twelve variants | 10 (d1_lr2_raw, d1_lr2_tstd, d1_bal2_tstd, d1_res2_tstd, d1_rank2_tstd, d1_bal_all_tstd, d1_rank_all_tstd, d1_gbt_all_tstd, d1_gbt2_tstd, d1_gru2_tstd) | `results/method/screen.tsv; m_batch1.md` direction D1 rows | change 'twelve' to 'ten'; same in the §4b register row D1 ('batch 1: 12 variants') |
| A7-070 | `rounds/07/REPORT.md` | §4b register D1 (L174) | batch 1: 12 variants, best +3.0 over STAC-Single | 10 variants; +2.98 | `results/method/screen.tsv` direction D1 | 12 -> 10 |
| A7-071 | `rounds/07/REPORT.md` | §4b register D2 (L175) | 6 variants, within +-2 of STAC-Single; false-alarm spread 8-12 | 6 variants; -3.47..+1.58; far_sd 8.2-16.8 (per-task ones 8.2-12.4) | `results/method/screen.tsv` D2 rows | e-process -3.5 is outside +-2; spread 8-12 only for per-task variants |
| A7-094 | `rounds/07/REPORT.md` | §5.2 why 1 (L318) | Locking ... removed 64 % of the episodes | 59-64 % (GR00T 59 %, pi0 / OpenVLA / pi0.5-L 64 %) | `results/method/m_batch2.md` data table / why 1: 'removes 59-64 %' | change '64 %' to '59-64 %' |
| A7-097 | `rounds/07/REPORT.md` | §5.2 why 1 (L322) | win only on GR00T (+5 to +7, intervals above zero) | +6.6, +6.6, +5.3, +4.9, +4.8, +3.2 (d13_stack_lin [+0.0, +6.2]) | `results/method/m_batch2.md` 'Where learned models do win' list | write '+3 to +7' or '+5 to +7 for the best five' |
| A7-104 | `rounds/07/REPORT.md` | §5.2 directions (L338) | D1 - 13 variants over two batches | 12 (10 in batch 1 + gbt_offset_stac (over budget) + gbt_offset_stac_b); 11 with results | `screen.tsv + screen_v2.tsv` distinct D1 variant names | 13 follows from the wrong 12 of batch 1 |
| A7-125 | `rounds/07/REPORT.md` | §5.3 (L380) | Screened so far on the released data: 30 + 17 + 8 variants and re-screens | 30 + 20 + 8 = 58 (batch 2: 12 re-screens + 8 new distinct names in screen_v2.tsv, one over budget; m_batch2.md header says 20, its summary 22; 3 more time-term rows) | `screen.tsv / screen_v2.tsv / screen_v3.tsv; m_batch2.md` non-reference rows per batch | 17 for batch 2 matches no count in the source; 20 (screen_v2.tsv, m_batch2.md header). The same '17' is in results.tsv row method_screen_batch2 and feeds 'about 55 variants' |
| A7-178 | `rounds/07/REPORT.md` | §5.5 not yet (1) (L492) | GR00T unseen: published 76.3, retrained 63.7 | published 76.3; retrained 63.4 (J1, used in the Table-1 run; audit_P full 63.4 +- 5.8); CPU repo-exact seed 0: 64.9 | `results/method/eval_table1/m_eval_table1.md; results/audit_P/summary.md; results/table1_repro_table.md` GR00T unseen paper: ActProbe retrained (J1) / published | 63.7 matches no GR00T-unseen paper-metric value (63.7 is audit_P GR00T *seen* within-pair at-risk); change to 63.4 |
| A7-179 | `rounds/07/REPORT.md` | §5.5 not yet (2) (L493) | about 55 variants were screened | rows incl. re-screens: 30 + 20 + 8 = 58 (+3 time-term rows); distinct variants: 30 + 8 + 1 = 39 | `screen.tsv / screen_v2.tsv / screen_v3.tsv` variant rows of batches 1-3 | 'about 55' = 30 + 17 + 8 with a wrong batch-2 count; say 'about 40 distinct variants (58 screening rows with re-screens)' |
| A7-187 | `rounds/07/REPORT.md` | §5.6 bullet 1 (L519) | 6.9 above our retraining of that cell | +8.4 [+6.9, +9.9] (episode interval); 6.9 is the difference to the CPU repo-exact retraining 64.9 of table1_repro_table.md, not to the retraining used in this table | `results/method/eval_table1/m_eval_table1.md` GR00T unseen paper (composed): stack 71.8, ActProbe retrained (J1) 63.4 | change to 'and 8.4 above our retraining of that cell' (or name the 64.9 reference) |
| A7-204 | `rounds/07/REPORT.md` | §5.7 why (2) (L572) | adding the validation split is a 30 % increase | +18 % on seen folds, +44-47 % on unseen folds | `results/audit_CV/folds/*/*.json` len(val)/len(train) | write '18 % (seen folds) to 47 % (unseen folds)' |
| A7-227 | `rounds/07/REPORT.md` | §5.9 table gate + timer | -20.7 \| -18.5 | -20.70 \| -18.56 (-18.5 is the lookup row: -18.54) | `screen.tsv` gate_timer mean_seen_d_dec10 / mean_seen_fr_primary | frontier of gate + timer is -18.6 |
| A7-238 | `rounds/07/REPORT.md` | §5.10 bullet 3 (L682) | added to the alarm score +4 to +7 points of decision value | +5.3 (exact), +0.9 (1 mm), +3.9 (3 mm), +7.2 (3 mm m2), +7.6, +3.2 | `twin_displaced.md` soft-use table, d 3-12 % | range is +0.9 to +7.6; '+4 to +7' omits the 1 mm row (+0.9) |
| A7-243 | `rounds/07/REPORT.md` | §6 table D1 | 14 variants, 3 protocols | 13 (10 batch 1 + gbt_offset_stac, gbt_offset_stac_b + gbt_offset_exact), 12 with results | `screen.tsv / screen_v2.tsv / screen_v3.tsv` distinct D1 names on released data | 14 follows from the wrong '12' of batch 1 |
| A7-252 | `rounds/07/REPORT.md` | §6 table D11 | 3 variants; +1.6 decision value | 2 (disp_dyn, disp_cum; the dry run had the same two); +1.6 | `method_own/screen.tsv; dry/screen_dry.tsv` D11 rows | 3 -> 2 |
| A7-269 | `rounds/08/REPORT.md` | §4.1 bullet 1 (L90) | a prediction before the robot moves (61-83 where every monitor is at 50) | 58.7 (10 mm) to 83.2; 61.1-83.2 without the 10 mm row | `results/method_own/rim_dev.md` run0 of the rehearsal rows | the table directly above lists 58.7 for 10 mm: write '59-83' |
| A7-273 | `rounds/08/REPORT.md` | §4.1 bullet 3 (L99) | weight of the rehearsal 0.13 against 0.51 | STAC evidence (the table's rows): 0.193 / 0.508; all_gbt evidence: 0.128 / 0.447 | `results/method_own/rim_dev.md` Fitted shrinkage and weights, a part 0 / 1, 3 mm | mixes two rows; for the table's STAC rows write '0.19 against 0.51' |
| A7-275 | `rounds/08/REPORT.md` | §4.1 bullet 3 (L101) | composed score's false-alarm spread is 20-22 against 12 for STAC-Single | rehearsal rows 14.2-28.2 (exact m1 14.2, 1 mm 16.8, 3 mm 18.5, 3 mm m2 25.9, 10 mm 28.2); STAC 12.0 | `results/method_own/rim_dev.md; results/method_own/screen.md` far sd column; stac_single far sd | '20-22' matches none of the listed rows' range; write '14-28' |
| A7-289 | `REPORT.md` | §0 bullet 5 (L64) | a prediction before the robot moves (61-83 where a monitor is at 50) | 58.7-83.2 | `results/method_own/rim_dev.md` run0 | write '59-83' (10 mm row 58.7) |
| A7-301 | `paper/M/draft.md` | §3 (L66) | about 55 variants were screened | 39 distinct / 58 rows with re-screens | `screen tables`  | see rounds/07 §5.5 |
| A7-307 | `paper/M/draft.md` | §3 per cell (L86) | GR00T unseen is 4.5 below the published 76.3 and 6.9 above our retraining | -4.5; +8.4 against the J1 retraining in the table (63.4) | `results/method/eval_table1/m_eval_table1.md` GR00T unseen paper | 6.9 is against 64.9 (CPU repo-exact retrain), not the table's reference |
| A7-308 | `paper/M/draft.md` | §3 ablations (L88) | -4.4 [-7.2, -1.9]; -3.7 [-6.0, -1.4]; -9.5; third member, shrinkage, ranking loss, ten instead of two features: not distinguishable | same, but abl_no_d7 = +0.5 [+0.1, +0.9] (interval excludes zero) | `results/method/ablation_v3.md`  | the third member IS distinguishable (removing it helps by +0.5); drop it from the 'not distinguishable' list |
| A7-315 | `results.tsv` | row method_screen_batch2 key_metric | -0.2 [-2.5, +1.4] seen, -0.4 [-1.1, +0.3] unseen; learned variants win only on GR00T (+5 to +7); time term +2.8 to +3.7 | same; GR00T wins +3.2 to +6.6 | `results/method/screen_v2.tsv; m_batch2.md`  | '+5 to +7' -> '+3 to +7' (d13_stack_lin +3.2, d1_gbt_all_tstd +4.8, gbt_offset_stac_b +4.9) |
| A7-343 | `results.tsv` | row rim_development key_metric | +10.6 / +13.2 / +15.5; +7.8; +2.4 [-0.5, +5.3]; +5.4 [+1.8, +9.5]; +3.0; before the first action 61-83; frontier +5 to +11 free; -166 to -738 charged; 19-32x; geometry +0.6 | same except run0 range 58.7-83.2 | `results/method_own/rim_dev.md`  | '61-83' -> '59-83' |
| A7-351 | `predictions.tsv` | Q36 outcome | STAC 68.5 / 69.2; (a) -2.2 [-4.1, -0.9], -4.1 OpenVLA, -6.8 pi0.5 multi-stage; (b) -8.1, -1.7, -3.7 (66.7); (c) 63.5 / 49.3 / 40.9 vs 65.5; (d) +2.8 / +3.3 / +3.7, 8.2-9.8 % -> 9.4-12.3 %; (e) templates -1.2; (f) +0.8, +4.8, -20.6; best -0.2 [-2.5, +1.4], -0.4 [-1.1, +0.3]; 16-18 % | (a) pi0.5-L -6.72; (e) tmpl_grip - d1_gbt_all_tstd = 60.93 - 62.04 = -1.11 (m_batch2.md: -1.1); rest equal | `screen_v2.tsv; m_batch2.md`  | (e) '-1.2' -> '-1.1'; (a) '-6.8' -> '-6.7' (rounding); (c) omits hier_pool 62.8 |
| A7-362 | `results/gpu0_rerun/effect.md` | header (L1) | updated 2026-11-20 07:35 | file contains J3 / J4 rows finished after 07:35 | `results.tsv row gpu0_rerun_J1_J3_J4_J5; jobs_effect.md` J4 finished 08:31, J3 10:11 | update the header date |
| A7-368 | `results/gpu0_rerun/effect.md` | §1 J6 | running (498); expected end about 18:00 on 2026-11-20 | 498 jobs; at 22:04: 248 of 498, end about 10:00 on 2026-11-21 | `jobs_effect.md (10:17: not started); JOURNAL.md 22:04 / 22:06`  | stale estimate |
| A7-385 | `results/gpu0_rerun/effect.md` | §2 claims (L47) | no interval statement cited in the drafts moves across zero (one per-task row ... KITCHEN_SCENE8 [-0.004, 0.184] -> [0.008, 0.200]; not cited) | KITCHEN_SCENE8 row confirmed; but the Table E row of the same file says the cited lost-object interval '+11 [-1, +22]' now excludes zero | `compare_S-B_intervals_rep.csv; this file's Table E row`  | internal contradiction: the claims paragraph must name the lost-object interval |

## 3. Rounding differences (`rounding`)

| id | document | location | quoted | correct / source value | source | what to change |
|---|---|---|---|---|---|---|
| A7-084 | `rounds/07/REPORT.md` | §5.2 table shrunk stack per setting | -6.0 \| -0.4 \| +6.5 \| -0.6 \| -0.5 | -6.08 \| -0.41 \| +6.57 \| -0.54 \| -0.42 | `results/method/screen_v2.tsv` stack_shrunk minus ref_stac, <setting>_seen_run25 (exact) | differences of rounded levels; exact: pi0 -6.1, GR00T +6.6, pi0.5-S -0.5, pi0.5-L -0.4 (m_batch2.md itself prints GR00T +6.6) |
| A7-085 | `rounds/07/REPORT.md` | §5.2 table Page-Hinkley row | -0.8 [-4.3, +1.1] \| -7.2 \| -6.7 \| +0.8 \| +1.2 \| +0.5 \| 0.0 | -0.83 [-4.27, +1.13] \| -7.25 \| -6.76 \| +0.81 \| +1.27 \| +0.54 \| 0.00 | `results/method/screen_v2.tsv` d2_ph_task | pi0 exact -6.8, GR00T exact +1.3 |
| A7-087 | `rounds/07/REPORT.md` | §5.2 table per-setting selection | -2.2 [-4.1, -0.9] \| -2.2 [-3.6, -0.8] \| +0.7 \| -4.1 \| +1.9 \| -2.6 \| -6.8 | -2.15 [-4.09, -0.86] \| -2.17 [-3.59, -0.79] \| +0.68 \| -4.07 \| +1.93 \| -2.58 \| -6.72 | `results/method/screen_v2.tsv` sel_nested | pi0.5-L exact -6.7 (printed -6.8) |
| A7-088 | `rounds/07/REPORT.md` | §5.2 table boosted trees all integrated | -6.4 [-13.3, -1.2] \| -8.9 \| -20.6 \| +0.8 \| +4.8 \| -8.0 \| -9.3 | -6.44 [-13.30, -1.17] \| -8.95 \| -20.61 \| +0.81 \| +4.82 \| -8.01 \| -9.24 | `results/method/screen_v2.tsv` d1_gbt_all_tstd | pi0.5-L exact -9.2 |
| A7-089 | `rounds/07/REPORT.md` | §5.2 table progress templates (D9) | -7.6 \| -7.7 \| -24.6 \| +2.0 \| +5.3 \| -8.7 \| -11.8 | -7.56 \| -7.69 \| -24.66 \| +2.03 \| +5.30 \| -8.68 \| -11.76 | `results/method/screen_v2.tsv` tmpl_grip | pi0 exact -24.7 |
| A7-090 | `rounds/07/REPORT.md` | §5.2 table cross-setting boosted (best new D6) | -5.9 \| -6.4 \| -16.2 \| +1.2 \| -3.6 \| -7.1 \| -3.8 | -5.87 \| -6.42 \| -16.22 \| +1.22 \| -3.52 \| -7.06 \| -3.78 | `results/method/screen_v2.tsv` d6_cross_gbt2 | GR00T exact -3.5; label 'best new D6' is ambiguous: hier_pool (new D6) has the better seen mean (-4.6 vs -5.9); d6_cross_gbt2 is best only on the unseen mean |
| A7-160 | `rounds/07/REPORT.md` | §5.5 bullet 1 (L460) | nine of ten on the paper metric (pi0 unseen -0.1) | -0.048 (prints -0.0; -0.1 is the difference of the rounded cell values 72.1 - 72.2) | `results/method/eval/means.csv` pi0 unseen paper stack - actprobe | write '-0.05' or '-0.0'; the DR-M1 paragraph of the same section says 'worst cell -0.0 after rounding' |
| A7-165 | `rounds/07/REPORT.md` | §5.5 bullet 2 (L464) | instruction-space prior adds about 3 points (GR00T +9.6 and pi0.5-S +6.8 against ActProbe) | prior adds 4.05 - 0.71 = 3.34; GR00T +9.69; pi0.5-S +6.77 | `results/method/eval/means.csv` unseen paper minus paper_ev; GR00T / pi0.5-S unseen paper diff | GR00T unseen is +9.7 (9.689); +9.6 is the difference of rounded cells 74.1 - 64.5 |
| A7-196 | `rounds/07/REPORT.md` | §5.7 (L556) | hidden-state member: -0.3 [-2.1, +1.4] | -0.3 [-2.0, +1.3] (exact -0.27 [-2.05, +1.35]) | `results/method/m1_batch5.md` (c) FOUR-cell mean | file prints [-2.0, +1.3] |
| A7-297 | `paper/M/draft.md` | §1 item 1 (L35) | lookup table within 3.6 points of ActProbe on the pooled metric in four of five settings | +0.1, -5.7, -3.2, -1.6, -3.6 (73.20 vs 76.84 = -3.64) | `results/method/eval/cells.csv` lookup vs actprobe paper, seen cells | pi0.5-L is 3.64 below (prints 3.6); OpenVLA 5.7 |
| A7-346 | `predictions.tsv` | Q30 outcome | +3.3 seen (per cell +2.9, +7.2, +1.4, +2.5, +2.7); unseen +4.1 (tasks [+0.4, +8.5]; 71.1 against 67.1; evidence alone +0.7); GR00T (+9.6), pi0.5-S (+6.8) | +3.33 (+2.95, +7.17, +1.38, +2.46, +2.69); +4.05 [+0.36, +8.49]; 71.11 vs 67.06; +0.71; GR00T +9.69; pi0.5-S +6.77 | `results/method/eval/means.csv`  | GR00T unseen +9.7 |
| A7-354 | `predictions.tsv` | Q39 outcome | (a) 70.7 vs 64.4 (+6.3 [+3.4, +9.0] [+3.2, +9.9]); +5.6 [+1.9, +9.1]; seen cells +4.5, +9.3, +6.1, +5.7, +5.8; unseen +2.6, +2.8, +5.3, +5.2, +3.0 (mean +3.8 [+0.1, +8.6]); pi0 2.6 below; (b) 82.4 vs 79.0 (+3.3 [+2.3, +5.1]); (c) +2.2 [-2.9, +8.0], 13.7; (d) -0.8 [-4.3, +2.6], +0.1 [-3.6, +3.9], 2.1 / 1.4; (e) +9.0 [+0.9, +16.5] | seen cells +4.50, +9.34, +6.05, +5.78, +5.77; unseen +2.58, +2.76, +5.36, +5.22, +2.97; rest equal | `results/method/eval/means.csv; own recomputation`  | pi0.5-S seen +5.8 (printed +5.7), GR00T unseen +5.4 (printed +5.3): differences of rounded cells |
| A7-359 | `predictions.tsv` | Q44 outcome | (a) +0.4 [+0.1, +0.9] (unseen -0.5 [-2.1, +1.0]); +1.0 [+0.2, +1.8]; (b) -0.3 [-2.1, +1.4]; (c) -1.1 [-2.8, +0.6], -0.0; (d) +2.0 [-0.6, +5.1], +0.9, 6 of 9; (e) +1.5 [-1.4, +6.1]; (f) +4.1 [+2.0, +6.9], +3.9 [+0.3, +7.9]; 66.5 vs 70.9; +1.1 [-1.1, +4.6], -0.3 [-4.4, +3.0] | (b) file -0.3 [-2.0, +1.3] (exact -0.27 [-2.05, +1.35]); rest equal | `m1_batch5.md; eval_v2; eval_table1_v2`  |  |

## 4. Ambiguous statements (`ambiguous`)

| id | document | location | quoted | correct / source value | source | what to change |
|---|---|---|---|---|---|---|
| A7-015 | `rounds/07/REPORT.md` | §0 bullet 4 (L32) | a detector adds 0-10 points at equal loss | (7)-(3): 0.0, +18.8 (at 12.8 vs 6.9 % loss), +8.0, +1.0, +8.1; (5)-(3): +2.1..+13.1; (4)-(3): 0..+14.8 (at 22.1 % loss) | `results/opvalue/summary.md` H4 rows (4),(5),(7) minus (3), 10 % | 'at equal loss' is not defined in the source table (rules are at unequal realised loss); 0-10 is a reading, not a computed range |
| A7-058 | `rounds/07/REPORT.md` | §5.1 why 5 (L267) | false-alarm spread 8-12 against 29 for ActProbe | per-task D2 (cusum/ewma/ph/e-process): 11.1/10.1/12.4/8.2; pooled-reference D2: 16.8, 16.5; ActProbe 29.0 | `results/method/screen.tsv` mean_seen_far_sd of D2 variants | 8-12 holds for the four per-task variants only (m_batch1.md says so); two D2 variants are 16.5-16.8 |
| A7-096 | `rounds/07/REPORT.md` | §5.2 why 1 (L321) | lose most where data are fewest (pi0 -6 to -25) | learned variants on pi0: -25 (tmpl/ft) to +0.7 (sel_nested); -2.0 (d6_cross_rank), -2.7 (hier_pool) | `results/method/screen_v2.tsv` pi0 diffs of learned variants | range '-6 to -25' omits learned variants that are closer (d6_cross_rank -2.0, hier_pool -2.7, sel_nested +0.7) |
| A7-126 | `rounds/07/REPORT.md` | §5.4 source (L384) | every file starts with 'PARTIAL DATA - 4032 of 6000 keys' | all .md / .tsv files yes; the two .json files start with '{' | `results/method_own/dry/` first line of each file | not a number error; JSON files carry no PARTIAL header line |
| A7-171 | `rounds/07/REPORT.md` | §5.5 bullet 4 (L473) | +2.2 [+1.0, +3.3] for the shrunk stack, +3.7 for the rule (vs STAC rule) | stack: crc +2.16 [task +1.02, +3.34] (plain +2.48 [-3.89, +7.19]); rule: plain +3.73 (crc +3.83) | `results/method/eval/means.csv` vs gate+timer+STAC dec10 | the stack value is the crc selection, the rule value the plain selection; on one convention: stack +2.5 / rule +3.7 (plain) or +2.2 / +3.8 (crc) |
| A7-212 | `rounds/07/REPORT.md` | §5.8 bullet 2 (L600) | 23 to 1,549 pairs per cell | q .25 cells: 270-1,549; q .50 cells: 23-528 | `e2_report.md` same-task pairs per seed | the sentence is about q .25 (270-1,549); 23 is a q .50 count |
| A7-242 | `rounds/07/REPORT.md` | §6 summary (L701) | twelve have [had a serious attempt], over about 90 variants | 12 directions listed with an attempt (D1-D8, D10-D13); by the register's own definition (>= 3 materially different variants and full evaluation or two failed promotions) D11 (2 variants) and D12 (development only) do not qualify; variant count: 84 distinct non-reference rows in round 7 (released data 54 + 3 time-term rows, own rollouts 18, twin rehearsal 9, SAFE 3), about 105 with re-screens | `screen tables; §4b register definition` rows of the §6 table; variant rows | 'about 90' is within the range of possible counts; 'twelve ... serious attempt' overstates by the register's definition |
| A7-247 | `rounds/07/REPORT.md` | §6 table priors | +3 to +5 points of pooled metric on unseen cells | CV +3.3 (4.05 - 0.71); SAFE: +4.0 (with hidden states), +1.3 (without) | `results/method/eval/means.csv; e2_report.md` unseen paper - paper_ev (CV); composed - evidence (SAFE) | +5 is the SAFE-LSTM difference, not the prior's contribution; the prior's own contribution is +1.3 to +4.0 |
| A7-249 | `rounds/07/REPORT.md` | §6 table D4 | 5 rules | time term (3 rows), rule_rc (3 scores), composed-score alarm, timer+composed without gate, rule_rc composed ... (>= 5, count depends on what is a rule) | `screen_v2.tsv, rule_rc_v3.md, frontier_dev.md` decision-rule variants |  |
| A7-250 | `rounds/07/REPORT.md` | §6 table D8 | no same-task gain (-0.3, ~0, -1.4); +2.3 decision value on own rollouts | -0.3; SAFE same-task with - without hidden states +2.2 / +2.2 (pooled +0.7 / 0.0); -1.4; +2.3 | `m1_batch5.md; e2_report.md; method_own/screen.tsv` hs member pi0.5 four-cell; SAFE stack with vs without hs; hs_dyn_gbt | on SAFE's data the hidden-state member adds +2.2 same-task over the stack without it (still -2.3 vs SAFE-LSTM); '~0' fits only the pooled metric |
| A7-253 | `rounds/07/REPORT.md` | §6 table D1 on raw signals | 2 variants; +0.2; +3.0 | 1 D1 row (all_gbt) in the complete screen (+ the same variant in the dry run); +0.2; +3.0 | `method_own/screen.tsv` D1 rows on own rollouts | only all_gbt is D1 on own rollouts (all_stack is D13) |
| A7-255 | `rounds/08/REPORT.md` | intro (L8) | Round 7 tried twelve directions (about 90 variants) | see rounds/07 §6 | `see rounds/07 §6 row`  | same count issue as rounds/07 §6 |
| A7-287 | `REPORT.md` | §0 bullet 4 (L58) | Twelve directions, about 90 variants | see rounds/07 §6 | `see rounds/07 §6`  |  |
| A7-339 | `results.tsv` | row method_screen_own_rollouts key_metric | 73.2; 66.0 at 9.4 %; +0.2 [-3.5, +3.3], +3.0 [+1.7, +4.3]; -1.5 [-2.8, -0.3]; events +0.0; twin +8.8, +14.8 | same; 'events': STAC + proprioceptive events -0.7 [-2.9, +1.3], simulator-state events -0.0 | `results/method_own/screen.md`  | 'events +0.0' matches the privileged simulator-state row only; the deployable events row is -0.7 |
| A7-340 | `results.tsv` | row method_screen_own_rollouts n_episodes | 6000 | 6,000 in the valid sets, of which 2,160 locked and never read: 3,840 development episodes used | `results/method_own/e3_split_facts.md` episodes / locked / dev | the screen used 3,840 episodes |
| A7-349 | `predictions.tsv` | Q33 outcome | 93.2 / 89.0 vs 92.7 / 83.7, 90.1 / 80.2, 93.6 / 83.9, 84.6; +0.5 [-1.3, +2.4] [-1.6, +3.9]; +5.3 [+1.9, +8.5] [-2.7, +18.0]; seeds +1.0, +12.9, +2.0; 92.5 / 89.0; -2.3 [-12.0, +6.7]; +6.3 [-3.9, +16.9]; 23 to 1,549 pairs | same; q .25 pairs 270-1,549 | `e2_report.md; e2_diffs.csv`  | '23 to 1,549 pairs per cell' mixes q .50 (23) and q .25 counts |

## 5. Statements whose source I could not find (`not_found`)

| id | document | location | quoted | correct / source value | source | what to change |
|---|---|---|---|---|---|---|
| A7-018 | `rounds/07/REPORT.md` | §1 item 1 (L44) | stops 40-61 % of the successes of the hardest tasks |  | `paper/A (audit) / results/audit_CV alarms` not re-derived (Paper A number, outside the audited result files) | source file not named; not re-derived in this audit |
| A7-300 | `paper/M/draft.md` | §1 item 3 (L43) | stops 40-61 % of the successes of the hardest tasks |  | `Paper A (not in the audited result files)`  |  |
| A7-372 | `results/gpu0_rerun/effect.md` | §1 note (L23) | 1 of 11 repeat pairs diverged | the result files hold 2 repeat pairs, 1 diverged | `smolvla_validation.md; smolvla__rr_validate__c{1,2}_rep` Repeat test | no source with 11 repeat pairs found |
| A7-373 | `results/gpu0_rerun/effect.md` | §1 note (L24) | yardstick of 500 such pairs |  | ``  | plan, not a result |
| A7-386 | `results/gpu0_rerun/effect.md` | §2 own check (L49) | within-task correlation 0.480 on the five-seed set, replicate reference 84.6 | 0.480; 84.6 (journal only) | `JOURNAL.md 07:35`  | lead's script output, not in a result file |

## 6. Verdicts I read differently

| id | document | location | quoted | correct / source value | source | what to change |
|---|---|---|---|---|---|---|
| A7-391 | `predictions.tsv` | Q29 verdict | holds except the pi0 threshold (63.0, 1.0 below 64) | refuted (one registered threshold missed) | `predictions.tsv Q29 prediction ('Refuted if any threshold is missed')` pi0 seen run25 62.99 < 64 | VERDICT: by the registered refutation clause Q29 is refuted; 'holds except' reads as a pass |
| A7-398 | `predictions.tsv` | Q37 verdict (c) | direction holds - above the predicted range for the boosted score (+4.8), not established with STAC-Single as score | +4.8 outside the registered 1-4; with STAC +1.8 interval includes 0 | `predictions.tsv` rule_rc_v3.md | VERDICT: 'each part refuted by the opposite' - the registered range 1-4 with an interval excluding 0 is met by no score: read as fails (or 'not as predicted') |
| A7-400 | `predictions.tsv` | Q38 verdict (b) | holds | fixed budget +2.988 (< +3 registered 'at least +3'); frontier at 10 % +3.62 | `predictions.tsv` results/method_own/screen.tsv mean_seen_d_dec10 | VERDICT: holds only on the frontier reading or after rounding; the fixed-budget value is 0.01 below the threshold |
| A7-402 | `predictions.tsv` | Q39 verdict (a) | direction holds, magnitudes above my ranges (seen +6.3 and +5.6; unseen +3.8 and +3.0, not within +-2) | +6.3 > 6, +5.6 > 5, unseen not within +-2 | `predictions.tsv`  | VERDICT: three of the four registered ranges are missed; under 'each part refuted by the opposite' (a) fails |
| A7-405 | `predictions.tsv` | Q41 verdict (d) | holds | registered: 'decision value at the 10 % budget by the frontier of DR-M5: at least +2'; frontier at 10 % = +1.9 [+0.2, +4.0]; mean 3-12 % = +2.1 | `predictions.tsv` e3_screen_numbers.md Q41 (d) | VERDICT: the prediction names the 10 % budget: +1.9 < +2 -> fails by 0.1 (holds only on the 3-12 % mean) |
| A7-408 | `predictions.tsv` | Q43 verdict (a) | 0.3 outside my range on the low side, interval includes zero: a tie by the registered reading | -1.3 < -1 | `predictions.tsv`  | VERDICT: as a prediction (a) fails (outside its range); the DR-M1 reading 'tie' is a separate statement - say both |

The same verdict wordings are repeated in `rounds/07/REPORT.md` (§5.3 Q37 (c), §5.5 Q29 and Q39 (a), §5.6 Q43, §5.9 Q41 (d) and Q38 (b)); fix them there too.

## 7. Misleading or inconsistent statements that are not (only) a wrong number

**Variant and direction counts.** I counted against the screen tables.
- The batch counts are wrong. Batch 1 screened **10** D1 variants, not 12 (`screen.tsv`, `m_batch1.md`). The wrong 12 is the base of later totals: "D1 — 13 variants" (§5.2) and "D1 14 variants" (§6). The correct totals on released data are 12 and 13.
- Batch 2 screened **20** variants by `screen_v2.tsv`: 12 re-screens and 8 new, one of them over budget. The text says 17 (§5.3 "30 + 17 + 8", results.tsv row `method_screen_batch2`). `m_batch2.md` disagrees with itself: 20 in its header, 22 in its summary.
- **"About 55 variants"** (§5.5, Paper M §3, results.tsv row `method_eval_cv_stack_shrunk`) is the sum 30 + 17 + 8, so it uses the wrong batch-2 count and counts re-screens a second time. By the files it is 39 distinct variants, or 58 screening rows with re-screens (61 with the three time-term rows). The sentence should say which one.
- **"About 90 variants"** (§6, round 8, REPORT.md §0) is not defined. My count is 84 distinct non-reference rows in round 7:
  - released data: 54, plus 3 time-term rows;
  - own rollouts: 18;
  - twin rehearsal: 9;
  - SAFE: 3.
  
  With re-screens it is about 105. "About 90" is acceptable only if the counting rule is stated.
- **"Twelve directions"** had an attempt: 12 table rows, D1–D8 and D10–D13. But "serious attempt" is defined by the register in §4b: at least three materially different variants, and the best one either evaluated in full or failing promotion twice. By that definition two of the twelve do not qualify:
  - D11 has 2 variants (§6 says 3).
  - D12 has development data only.
  
  So "twelve have had a serious attempt" overstates by the round's own rule.
- **D2 "within ±2" and "false-alarm spread 8–12"** (§4b register, §5.1) hold for 5 of 6 variants and 4 of 6 variants respectively. The e-process variant is −3.5. The two pooled-reference variants have spreads of 16.5–16.8.

**Comparisons called "matched" that are not at equal loss.**
- In §5.5 the stack and rule_rc rules are said to be "matched" with gate + timer + ActProbe. They lose 0.8–2.1 points *fewer* successes than the reference, and the registered rule only bounds the loss from above.
- The headline "Decision value: no gain" in §5.5, and results.tsv row `method_eval_cv_stack_shrunk` ("no gain ... −2.0 / −1.6"), carry no lower-loss caveat. §5.6 then finds +1.5 [−0.8, +4.4] for the evidence rule and +3.3 [+0.2, +5.2] for the risk-controlled rule at equal loss (post hoc).
- Paper M labels this correctly ("at lower loss"). results.tsv and the §5.5 conclusion do not.

**Mixed conventions in one sentence.**
- §5.5 gives "+2.2 [+1.0, +3.3] for the shrunk stack" using CRC selection, and "+3.7 for the rule" using plain selection.
- §5.9 describes "−12.0 [−18.5, −5.6]" as the gap between all same-task pairs and pairs inside a scene. That number is within-scene minus *between-scene*. Matched pairs minus all same-task pairs is 58.4 − 70.2 = −11.8.
- The round-3 range "−12.0 … +18.1" in §0 is taken from seed *ensembles*, while the surrounding numbers are seed means.

**Wrong reference for the GR00T-unseen ActProbe retraining.**
- §5.5 gives "retrained 63.7". This matches no GR00T-unseen paper-metric value.
- §5.6 and Paper M give "6.9 above our retraining". 6.9 is relative to the CPU repo-exact seed-0 retraining (64.9, `table1_repro_table.md`). The Table-1 run's own reference is the J1 retraining at 63.4, which gives +8.4.

**Ablation reading.** §5.6 and Paper M §3 say the third member, the shrinkage and the ranking loss "are not doing anything measurable" or are "not distinguishable". For the third member that is wrong: removing it gives +0.5 [+0.1, +0.9], an interval that excludes zero. The stack is measurably *better* without it.

**Development / partial labels.**
- REPORT.md §0 quotes the rehearsal numbers (+10.6 … +5.4; 61–83) without saying they are development scenes. Round 8 §4.1 labels them correctly.
- Paper M §5 still quotes the PARTIAL dry run: "about +6 points of decision value". The complete-data development screen (§5.9, 11:49) gave +3.0 and found the stack below STAC-Single on own rollouts (−1.5). The dry-run figure is labelled partial but superseded.
- Paper M's abstract still lists "[open: SAFE's benchmark ...]", while §3b says that work is done.
- Paper M's status date (09:24) predates the §5.7 material that the draft already cites.
- §5.4 says every dry-run file starts with "PARTIAL DATA". The two JSON files do not.

**Ledger / effect file.**
- results.tsv row `method_screen_own_rollouts`:
  - n_episodes = 6000 includes the 2,160 locked episodes that were never read; the screen used 3,840.
  - Its description says "17 deployable rows, 8 privileged". `screen.tsv` has 15 deployable rows (11 variants and 4 references) and 7 privileged rows.
  - "events +0.0" is the privileged row. The deployable STAC + proprioceptive events row is −0.7.
- `results/gpu0_rerun/effect.md`:
  - It contradicts itself. The claims paragraph says no interval cited in the drafts moves across zero. Its own Table E row says the cited lost-object interval "+11 [−1, +22]" now excludes zero and "a claim changes".
  - The header says "updated 07:35", but the file contains J4 and J3 rows that finished at 08:31 and 10:11.
  - The J6 estimate ("about 18:00 on 2026-11-20") is stale: the journal at 22:04 gives about 10:00 on 2026-11-21.
  - "1 of 11 repeat pairs" has no source. The result files hold 2 repeat pairs, of which 1 diverged.

**Other small items.**
- §5.7 says adding the validation split is "a 30 % increase". It is 18 % on seen folds and 44–47 % on unseen folds.
- §5.2 "best new D6" depends on the metric. hier_pool has the better seen mean (−4.6 against −5.9).
- §5.2 "(π0 −6 to −25)" leaves out learned variants that are closer to zero on π0: d6_cross_rank −2.0, hier_pool −2.7, sel_nested +0.7.

