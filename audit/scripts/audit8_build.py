"""[exp-Audit8] Assemble results/audit/round-08.csv from the rows below (values derived by audit8_r1_table.py,
audit8_r1_l2.py, audit8_q49_l2.py, audit8_q50_l2.py, audit8_methodchecks.py, audit8_predhist.py, audit8_c10count.py
and level-1 lookups noted per row). Columns as results/audit/round-07b.csv; part = text file audited."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
import os
from collections import Counter

R = _AUDIT_ROOT
RJ = "results/method_own/eval_rim/RESULT.json"
RS = "results/method_own/eval_rim/scores/ (own code, scripts/audit8_r1_l2.py)"
Q49J = "scratch/q49/jobs/*.json (own aggregation, scripts/audit8_q49_l2.py); q49_recalibration.json"
Q50J = "scratch/q50/jobs/*.pkl (own aggregation, scripts/audit8_q50_l2.py); q50_task_standardised.json/.md"
RD = "results/method_own/rim_dev.md"
R8, TOP, PM, ST, PT, RT, R9 = ("rounds/08/REPORT.md", "REPORT.md", "paper/M/draft.md", "STATUS.md", "predictions.tsv",
                              "results.tsv", "rounds/09/REPORT.md")
rows = []


def add(doc, loc, quoted, src, locator, derived, status, note="", level=1):
    rows.append([doc, loc, quoted, src, locator, derived, status, note, level, doc])


# ------------------------------------------------------------------------------------------- rounds/08/REPORT.md
add(R8, "L3", "Plan written 2026-11-20 12:02, before any result of this round", "git log", "4d5b252",
    "4d5b252 2026-11-20 12:02:49; rim_dev results ce103d5 12:18", "match")
add(R8, "L8-9", "Round 7 tried twelve directions (84 distinct variants; ten directions with a serious attempt by its own definition)",
    "rounds/07/REPORT.md §6; results/audit/round-07.csv A7-242", "A7-242 rederived",
    "12 directions with an attempt (D1-D8, D10-D13), 10 serious by the register, 84 distinct variants (A7-242)", "match",
    "accepted by reference (A7-242 rederived the counts; its 'ambiguous' concerned the old wording 'about 90' / 'twelve serious', both corrected)")
add(R8, "L9-11", "about 3 points of decision value from raw-signal features", "results/audit/round-07.csv", "A7-286",
    "+2.99 [+1.74, +4.33]", "match", "by reference A7-286")
add(R8, "L11-12", "a rollout of a twin of the scene adds 4 to 10 points of same-task AUROC", "results/audit/round-07.csv",
    "A7-256", "+4.0 to +9.8", "match", "by reference A7-256")
add(R8, "§0 L17-19", "+1.9 (tasks [-1.0, +5.0]) paper's partitions; +3.8 [+1.9, +6.5] cross-validated; same-task +2.5 / +6.3; decision value a tie",
    "results/audit/round-07.csv", "A7-257, A7-304", "same", "match", "by reference")
add(R8, "§0 L19", "on SAFE's data a tie on seen tasks and +5.3 [-2.7, +18.0] on unseen", "results/audit/round-07.csv",
    "A7-258, A7-310", "+5.31 [-2.68, +17.99]", "match", "by reference")
add(R8, "§0 L20-21", "+9.8 / +6.9 / +4.0 points ... exact / 1 mm / 3 mm twin and one rehearsal",
    "results/audit/round-07.csv", "A7-259", "same", "match", "by reference")
add(R8, "§0 L21-22", "No learned baseline has yet been run on the valid own rollouts (in training)", "-", "-",
    "state at 12:02 not re-derived", "not-checked", "historical statement; superseded by the update line")
add(R8, "§0 update L23-26", "ActProbe 71.1, SAFE-LSTM 64.5, training-free 72.5, ours 73.0 (+2.0 [-0.2, +4.4]); decision value level with ActProbe on seen tasks",
    "results/audit/round-07b.csv", "A7b-067, A7b-068", "same", "match", "by reference")
add(R8, "§1 L43", "scene-geometry predictors of Paper B (a scene prior without a simulator: 55-61)",
    "results/audit/round-07.csv", "A7-260", "55-61", "match", "by reference")
add(R8, "§2 L48-49", "campaign 8, to be finished: 633 episodes", "results/audit/round-07.csv", "A7-261",
    "1,000 - 367 = 633", "match", "by reference")
add(R8, "§2 L53-54", "500 LIBERO-10 scenes, m = 4 ... (2 x 2,000 episodes)", "arithmetic", "-", "500 x 4 = 2,000 per scale",
    "match", "plan quantity")
add(R8, "§2 L56-57", "R3: exact replicates exist (three seeds per scene ...); displaced rehearsals are new (1,000 episodes)",
    "-", "-", "plan quantity", "not-checked", "plan estimate, no result file")
add(R8, "§3 L62-74", "DR-R1 and Q46 as written in §3", "predictions.tsv", "DR-R1, Q46 prediction column",
    "same thresholds and parts (a)-(f); prediction column byte-identical to the first committed version (4d5b252)", "match")
add(R8, "§4.1 L78", "configuration frozen at ce103d5; written 2026-11-20 12:19", "git log", "ce103d5",
    "ce103d5 2026-11-20 12:18:07", "match")
add(R8, "§4.1 table, exact m = 1", "74.3 | 80.8 | +10.6 [+6.9, +14.7] [+5.5, +15.9] | +6.6 [-2.9, +16.0] | -181", RD,
    "rim_exact_m1_stac", "74.3 | 80.8 | +10.6 [+6.9, +14.7] [+5.5, +15.9] | +6.6 [-2.9, +16.0] | -180.6", "match", "also A7-262")
add(R8, "§4.1 table, exact m = 2 / 4", "79.2 / 83.2 | 83.4 / 85.7 | +13.2 / +15.5 | +7.7 / +11.1 [+1.0, +23.4] | -367 / -738", RD,
    "rim_exact_m2_stac, rim_exact_m4_stac", "same (-366.6 / -737.6)", "match", "also A7-263")
add(R8, "§4.1 table, 1 mm", "69.1 | 78.3 | +7.8 [+4.4, +11.5] [+2.0, +13.9] | +9.2 | -166", RD, "rim_disp_1mm_stac",
    "same (-166.3)", "match")
add(R8, "§4.1 table, 3 mm m = 1", "61.1 | 72.8 | +2.4 [-0.5, +5.3] [+0.7, +4.3] | +6.0 | -170", RD, "rim_disp_3mm_stac",
    "same (-170.4)", "match")
add(R8, "§4.1 table, 3 mm m = 2", "(227 scenes) 65.5 | 74.2 | +5.4 [+1.8, +9.5] [+1.5, +8.6] | +5.0 | -346", RD,
    "rim_disp_3mm_m2_stac", "796 (316) / 227; same (-345.9)", "match")
add(R8, "§4.1 table, 10 mm", "58.7 | 70.4 | +3.0 | +5.9 | -185", RD, "rim_disp_10mm_subset_stac", "same (-185.4)", "match")
add(R8, "§4.1 table, geometry", "53.6 | 70.8 | +0.6 [-0.6, +2.1] | +2.6 | no charge", RD, "rim_geometry_pre_stac", "same",
    "match")
add(R8, "§4.1 L94-96", "a prediction before the robot moves (59-83 where every monitor is at 50) and 2 to 16 points", RD,
    "run0, d run25 of rehearsal rows", "58.7-83.2; +2.1 to +15.5", "match",
    "'every monitor is at 50': STAC-Single exactly; the learned probes' first-call AUROC is 47.9-48.8 on the locked scenes (RESULT.json actprobe_run0)")
add(R8, "§4.1 L97-99", "the balance is -166 to -738 points; 19-32 times ... for m = 1 (46-70 times for two rehearsals at 3 mm)", RD,
    "charged d, break-even", "-166.3 to -737.6; 19.0-32.3; 45.9 / 69.8", "match")
add(R8, "§4.1 L103-105", "weight of the rehearsal 0.19 against 0.51 with STAC-Single; 0.13 with the boosted model; +2.4 below the +4.0 of round 7; false-alarm spread 14-28 against 12",
    RD + "; round-07.csv A7-274, A7-275", "fitted a, far sd", "0.193 / 0.508; 0.128 (/ 0.447); +2.4 vs +4.0; 14.2-28.2 vs STAC 12.0 (A7-275)",
    "match", "the corrections asked for in A7-273 / A7-275 are applied")
add(R8, "§4.1 L106-108", "the evaluation script refuses to run until campaign 8 is complete, the baselines are retrained and the replicate scores rebuilt",
    RJ, "meta.checks", "checks 'campaign 8 complete on GPU 1', 'J7_COMPLETE', 'rep_probes rebuilt' all true; guards in scripts/e3_eval_rim.py", "match")
add(R8, "§5 L110", "written 2026-11-21 01:34, before any result of R1 and before any rollout of this direction", "git log; data/smolvla_nominal/campaign9",
    "1953e9f", "first commit with DR-A1/Q48 1953e9f 01:34:31; R1 ran 04:33; campaign 9 has no episode record", "match")
add(R8, "§5 L112-114", "no learned detector is above the training-free score among same-task rollouts (ours +0.5, ActProbe -1.4, SAFE-LSTM -8.0)",
    "results/audit/round-07b.csv", "A7b level-2 table; A7b-009", "+0.549 / -1.404 / -8.0", "ambiguous",
    "numbers match; the sentence's own first number (+0.5) is above it (not resolved, task interval [-1.1, +2.6]) - same issue as A7b-009; elsewhere the text now says 'resolved above'")
add(R8, "§5 L114-115", "Rehearsal in a twin of the scene adds 2 to 16 points (§4.1)", RD, "d run25", "+2.1 to +15.5", "match")
add(R8, "§5 L115-117", "Paper B: ... gains two to three points per doubling ... (52.3 -> 60.7 from 5 to 40 scenes per task)",
    "results/pre_curve/summary.md (rebuilt from valid data 2026-11-20 11:22)", "Curve N, M3+plan",
    "52.4 / 54.5 / 57.2 / 58.9 / 60.7 (n = 5/10/20/30/40); per doubling +2.1, +2.7, +3.5", "off-by-one-last-digit",
    "52.3 is the pre-re-run value (results_before_gpu0_rerun/pre_curve/summary.md); the rebuilt curve existed when §5 was written. Same in Q48 planned_analysis and paper/B/draft.md L604. The 20 -> 40 doubling is +3.5")
add(R8, "§5 L130-133", "500 new scenes per task ... one rollout each (5,000 episodes). Test scenes: 100 further new scenes per task, two noise seeds each (2,000 episodes)",
    "data/smolvla_nominal/campaign9/plan.jsonl", "scene_split x seed", "train/seed0 5,000; test 1,000 scenes x seeds 0/1 = 2,000; total 7,000",
    "match")
add(R8, "§5 L134-135", "About 12 h of GPU 1 with seven workers; 5 GB of disk", "-", "-", "estimate", "not-checked", "plan estimate")
add(R8, "§5 L147-162", "DR-A1 and Q48 as written in §5", "predictions.tsv", "DR-A1, Q48",
    "same conditions and ranges (a)-(g); TSV adds 'noisy poses (3 mm)', 'three seeds'; byte-identical to first commit 1953e9f", "match")
add(R8, "§5 L155", "the benchmark scenes' rate on LIBERO-10 (31.2 %)", "data/smolvla_nominal/campaign1_valid/episodes.jsonl (own count)",
    "LIBERO-10, seeds 0 + 1", "(146 + 166) / 1,000 = 31.2 %; headline_S-C1.md A13 312 / 1000", "match", "", 2)
add(R8, "§6 L166-172", "+7.3 [+0.8, +13.2] ...; 37.5 % at a 15 % target; I expect the gap to shrink to between -2 and +4",
    "results/audit/round-07b.csv; predictions.tsv Q49", "A7b-057; Q49 (b)", "+7.288 [+0.8, +13.2]; 37.537; (b) range -2 to +4", "match")
add(R8, "§6.1 L174", "written 2026-11-21 02:37; results/method_own/q49_recalibration.md", "git log", "7235deb",
    "q49 results committed 02:35:06; report dated 02:34:48", "match")
add(R8, "§6.1 L177", "reproduction of the unstandardised numbers exact (1.4e-14)", "results/method_own/q49_recalibration.json",
    "checks.repro_max_absdiff_to_RESULT_json", "1.42e-14", "match")
add(R8, "§6.1 table, unseen fpr", "37.5 % | 43.8 % | 13.9 % (10.5 to 20.9)", Q49J, "unseen k10 panel actprobe fpr",
    "37.5 | 43.79 | 13.94 (10.46-20.88)", "match", "", 2)
add(R8, "§6.1 table, unseen levels", "57.2 / 49.9 / 55.5 / 40.1 | 56.7 / 48.9 / 55.0 / 39.5 | 48.6 / 40.7 / 48.7 / 36.3", Q49J,
    "registered.unseen.level; unseen k10 control / std level", "57.2/49.9/55.5/40.1 | 56.66/48.91/54.95/39.51 | 48.58/40.71/48.69/36.28", "match", "", 2)
add(R8, "§6.1 table, unseen ours - ActProbe", "+7.3 [+0.8, +13.2] | +7.7 | +7.9 (+2.6 to +12.1); interval including zero in 6 of 20 draws",
    Q49J, "diff all_gbt-actprobe", "+7.29 [+0.8, +13.2] | +7.75 | +7.87 (+2.58 to +12.09); 6/20 include 0", "match", "", 2)
add(R8, "§6.1 table, unseen training-free - ActProbe", "+5.6 [-0.2, +11.3] | +6.0 | +8.0 (+3.3 to +12.7)", Q49J,
    "diff stac_single-actprobe", "+5.6 [-0.2, +11.3] | +6.04 | +7.98 (+3.33 to +12.67)", "match", "", 2)
add(R8, "§6.1 table, unseen ours - training-free", "+1.7 [-1.9, +4.4] | +1.7 | -0.1 (-2.4 to +2.1)", Q49J,
    "diff all_gbt-stac_single", "+1.7 | +1.71 | -0.12 (-2.39 to +2.14)", "match", "", 2)
add(R8, "§6.1 table, seen levels", "64.1 / 64.6 / 61.0 / 58.4 | 61.0 / 62.0 / 58.0 / 57.8 | 54.5 / 47.1 / 53.7 / 44.0", Q49J,
    "seen k10 levels", "64.07/64.58/61.04/58.45 | 61.04/61.98/58.03/57.80 | 54.47/47.09/53.75/43.96", "match", "", 2)
add(R8, "§6.1 table, seen ours - ActProbe", "-0.5 [-2.1, +1.4] | -0.9 | +7.4 (+4.1 to +9.4); interval excluding zero in 19 of 20 draws",
    Q49J, "seen diff all_gbt-actprobe", "-0.51 [-2.14, +1.37] | -0.94 | +7.38 (+4.06 to +9.42); 1/20 include 0", "match", "", 2)
add(R8, "§6.1 table, seen training-free - ActProbe", "-3.5 [-5.6, -1.7] | -3.9 | +6.7 (+4.4 to +9.0)", Q49J,
    "seen diff stac_single-actprobe", "-3.54 [-5.60, -1.70] | -3.95 | +6.65 (+4.44 to +9.00)", "match", "", 2)
add(R8, "§6.1 table, seen ours - training-free", "+3.0 [+1.7, +4.6] | +3.0 | +0.7 (-1.0 to +2.6)", Q49J,
    "seen diff all_gbt-stac_single", "+3.03 [+1.72, +4.62] | +3.00 | +0.73 (-1.00 to +2.57)", "match", "", 2)
add(R8, "§6.1 L193-194", "Q49 (b) fails, as do (c), (d), (e); (a) holds", "predictions.tsv Q49 prediction; " + Q49J,
    "mechanical", "(a) 13.9 in [10, 22]; (b) +7.9 outside [-2, +4]; (c) +8.0 outside [-4, +2]; (d) -8.6 (|.| > 3); (e) +7.9 change (> 2)", "match", "", 2)
add(R8, "§6.1 L195-196", "every detector loses 7 to 9 points of frontier level on unseen tasks", Q49J, "unseen k10 levels std - control (and - registered)",
    "all_gbt -8.1 (-8.6), ActProbe -8.2 (-9.2), STAC-Single -6.3 (-6.8), SAFE-LSTM -3.2 (-3.8)", "wrong",
    "true for ours and ActProbe only; the training-free score loses 6.3 (6.8 vs registered) and SAFE-LSTM 3.2. Same wording in predictions.tsv Q49 outcome/verdict, results.tsv q49 row, paper/M §4b", 2)
add(R8, "§6.1 L197-198", "A re-calibrated ActProbe ... is worse than the raw one (40.7 against 48.9)", Q49J, "unseen k10 actprobe level",
    "40.71 vs 48.91 (control)", "match", "", 2)
add(R8, "§6.1 L198", "On seen tasks ActProbe loses most (62.0 -> 47.1)", Q49J, "seen k10 levels", "ActProbe -14.9; ours -6.6; STAC -4.3; SAFE-LSTM -13.8",
    "match", "", 2)
add(R8, "§6.1 L200-203", "ours and the training-free score are level (-0.1 / +0.7) and both 6 to 8 points above ActProbe ... 10 to 12 above SAFE-LSTM; k = 5 and 20: unseen +8.0 / +7.9; seen +7.9 / +5.8",
    Q49J, "std diffs k5/k10/k20", "-0.12 / +0.73; ours-AP +7.87 / +7.38, STAC-AP +7.98 / +6.65; ours-SAFE-LSTM +12.30 / +10.51 (STAC-SAFE-LSTM derived +12.4 / +9.8); k5/k20 unseen +8.0 / +7.9, seen +7.9 / +5.8",
    "match", "training-free - SAFE-LSTM on seen is 9.8 (derived as difference of two diffs)", 2)
add(R8, "§6.1 L204-207", "on seen folds 1,801 of the 4,000 test episodes are used up at k = 10 and about a third of the task cells have fewer than k + 5 successes; one task has no spare successes",
    Q49J, "n_removed.test; short cells", "1,801 (every draw); 146 short cells of 400 seen (fold, role, task) cells (36.5 %); C3 task nom_spatial black bowl on the ramekin",
    "match", "the agent's own md caveat says 'about half of the seen cells' for k = 10 (146 / 400 = 37 %)", 2)
add(R8, "§6.1 L208-211", "the same analysis on ActProbe's released data (prediction Q50, registered before any number)", "git log; scratch/q50",
    "66126c2", "Q50 row first committed 02:37:59; first standardised job file 02:51:28 (repro jobs 02:43 are unstandardised)", "match")
add(R8, "§6.2 L213-219", "5-7 validation and 9-10 test episodes per fold ...; in two settings (OpenVLA, pi0.5 multi-stage) nothing could be calibrated; ours - ActProbe +1.5 [-0.8, +4.4] seen, +3.0 [-0.6, +7.5] unseen; -1.3 / +4.9 are the Table-1 partitions' numbers",
    "results/method/q50_task_standardised.md feasibility; q50_repro; round-07.csv A7-193", "feasibility table; registered",
    "seen val 5-7 / test 9-10 per task in pi0, OpenVLA, pi0.5-S, pi0.5-L (GR00T 23-24 / 38-41); OpenVLA, pi0.5-L val cells all UNDEFINED; +1.46 [-0.80, +4.38], +3.03 [-0.64, +7.46] (own, loo control rows = registered); A7-193 -1.3 / +4.9",
    "match", "'a task has 5-7 ...' excludes GR00T, which the paragraph names later as the exception")
add(R8, "§6.2 L213", "plan as amended (2026-11-21 02:48, before any standardised number; Q50, Q50b)", "git log; scratch/q50/jobs",
    "c8eb8b1", "c8eb8b1 02:48:16 < first job 02:51:28", "match")
add(R8, "§6.3 L225", "written 2026-11-21 04:01; results/method/q50_task_standardised.md", "git log", "91cfd1d", "results committed 03:59:50", "match")
add(R8, "§6.3 table, unseen k = 10", "+3.0 [-0.6, +7.5] | +2.5 | +4.4 (+1.3 to +8.2 over draws; positive in 20 of 20; interval including zero in 10 of 20) | +7.9",
    Q50J, "q50 unseen k10", "+3.03 [-0.64, +7.46] | +2.49 | +4.41 (+1.33 to +8.19); 20/20 positive; 10/20 include 0 | own +7.87", "match", "", 2)
add(R8, "§6.3 table, seen pooled k = 5", "+1.5 [-0.8, +4.4] | +0.4 | +1.4 (+0.3 to +2.6; positive in 20 of 20; interval excluding zero in 8 of 20) | +7.4",
    Q50J, "q50b seen k5", "+1.46 | +0.43 | +1.36 (+0.28 to +2.62); 20/20 positive; 8/20 exclude 0 | +7.38", "match", "", 2)
add(R8, "§6.3 table, loo rows", "seen +1.5 | +1.5 [+0.9, +6.6]; unseen +3.0 | +8.1 [+4.1, +13.5]", Q50J, "loo jobs",
    "seen +1.45 [+0.89, +6.58]; unseen +8.07 [+4.13, +13.50]", "match",
    "the seen loo point (+1.45) lies near the 3rd percentile of its own bootstrap (see observations)", 2)
add(R8, "§6.3 L239-242", "ActProbe's level 28.1 -> 21.3, ours 30.6 -> 25.7, training-free 28.7 -> 25.5; training-free from +0.6 to 4.3 above; per setting pi0 -1.0, OpenVLA +5.5, GR00T +2.7, pi0.5-S +7.7, multi-stage +7.2; Q50 (b) holds",
    Q50J, "q50 unseen k10 levels, diffs, per setting", "28.13->21.26, 30.62->25.67, 28.70->25.54; +0.56 -> +4.28; -0.96 / +5.45 / +2.68 / +7.66 / +7.20; (b): mean +4.4 >= 2 and 20/20 >= 15", "match", "", 2)
add(R8, "§6.3 L243-245", "+1.4 against +1.5 registered; +1.7 / +1.8 with k = 3 / 10; ActProbe's level falls only 0.9 points more; Q50b (a), (d), (g) fail; (c), (e), (f) hold (training-free above ActProbe by 0.9; ours positive in five of five settings, by 0.1 to 4.1)",
    Q50J + "; predictions.tsv Q50b prediction", "q50b seen k3/k5/k10; drop difference; per setting", "+1.69 / +1.77; +0.93; (a) +1.4 < 3 and 8/20 < 12 fail; (c) +0.86 > 0; (d) 0.93 < 3 fail; (e) +0.50 in [-1, 5]; (f) 5/5 (+0.12, +4.08, +0.72, +1.37, +0.49); (g) +1.45 < 3 fail",
    "match", "", 2)
add(R8, "§6.3 L246-247", "Ours against the training-free score after standardisation: +0.1 unseen, +0.5 seen", Q50J, "stack-STAC std",
    "+0.13 / +0.50", "match", "", 2)
add(R8, "§6.3 L227", "The seen-task part does not replicate; the unseen-task part does.", Q50J, "-",
    "unseen +4.4 (registered criterion met; interval of a draw includes 0 in 10/20; own rollouts +7.9); seen +1.4 vs +7.4", "match",
    "'does' = the registered Q50 (b) criterion; the size is about half of the own-rollout value (see results.tsv 'in sign and size')")
add(R8, "§6.3 L248-252", "on unseen tasks, on both benchmarks, a learned probe's alarm is worth 3 to 8 points less decision value than a monitor built on the training-free score, with or without repairing its threshold - the one decision-value advantage that shows up everywhere",
    Q49J + "; " + Q50J, "ours - ActProbe unseen", "registered +7.3 / +3.0; standardised +7.9 / +4.4 (3.0-7.9). The training-free score itself: own +5.6 / +8.0, released +1.2 / +4.3. Released per setting (registered): pi0 +1.2, OpenVLA +0.8, GR00T -0.1, pi0.5-S +5.8, pi0.5-L +7.4; standardised pi0 -1.0",
    "ambiguous", "3-8 holds for our stack, not for 'a monitor built on the training-free score' in general (training-free alone +1.2 on the released data, unstandardised); 'shows up everywhere' holds for the benchmark means, not per setting, and the released-data interval includes zero (the sentence says so)")
add(R8, "§6.3 L254-256", "In none of these comparisons is our learned evidence better than the training-free score; what our method adds to it is ... on seen tasks, about 3 points of decision value (own rollouts +3.0 [+1.7, +4.6]; released data +3.1 [+0.5, +6.1])",
    Q49J + "; " + Q50J, "all_gbt / stack - STAC", "+3.03 [+1.72, +4.62]; +3.11 [+0.48, +6.12]; standardised -0.1 / +0.7 / +0.1 / +0.5", "ambiguous",
    "numbers match; but the two quoted registered comparisons ARE learned evidence resolved above the training-free score (decision value, seen); the first clause holds for the standardised comparisons only")
add(R8, "§7 L258", "written 2026-11-21 04:39; one run, token 929ac21", RJ + "; git log", "meta.token; ceafed9",
    "token 929ac21 = HEAD at run; run 04:33:40-04:34:43; committed f066b30 04:36", "match")
add(R8, "§7 L263-265", "frozen configuration of 2026-11-20 12:15 evaluated once on the 180 locked LIBERO-10 scenes (10 tasks, two never seen in development; 990 episodes in the exact-replicate set, 229 failing: 23 %, against 38 % on the development scenes)",
    RJ + "; cache/e3/protocol/{lock,dev}.json; " + RD, "rows.*.n_*; meta.unseen_locked_tasks",
    "990 / 229 (23.1 %); 180 scenes (8 x 10 + 2 x 50); the two unseen-locked tasks have no development uid; development 673 / 1,760 = 38.2 %", "match", "", 2)
add(R8, "§7 L266-267", "the agent brought the script's conventions in line with the round-7 evaluation ... and its self-test reproduced all 18 development rows exactly",
    "logs/method_own/r1_selftest.log; scratch/r1/selftest.json", "(A)", "'(A) rows reproduced exactly (max diff <= 1e-6): 18 of 18'; SELFTEST OK", "match",
    "the self-test's tolerance is 1e-6; the journal says max diff 0")
add(R8, "§7 L267-268", "The locked episodes had been read once by the round-7 evaluation of other variants; no rehearsal number existed on them", RJ,
    "meta.earlier_reads", "same statement in meta", "match", "self-declared by the run; not independently provable")
# R1 table: AUROC part (level 2) and frontier / charge part (level 1)
T = [("exact, m = 1 (primary)", "rim_exact_m1_all_gbt", "74.7 | 80.6 | +8.4 [+4.1, +14.4] | +9.2 [+6.2, +14.5] | +11.6 [+4.0, +17.1]",
      "74.67 | 80.64 | +8.35 [+4.10, +14.36] | +9.15 [+6.21, +14.51] | +11.61 [+4.00, +17.13]", "-1.2 [-6.7, +8.3] | -264", "-1.23 [-6.66, +8.25] | -263.6", "match", ""),
     ("exact, m = 4", "rim_exact_m4_all_gbt", "83.0 | 85.7 | +13.4 | +14.2 [+9.9, +20.6] | +16.7",
      "83.04 | 85.72 | +13.43 | +14.22 [+9.91, +20.55] | +16.68", "+3.9 [-2.8, +13.6] | -1,046", "+3.94 [-2.80, +13.64] | -1045.49 (r1_report prints -1045.5)",
      "off-by-one-last-digit", "charged -1045.49 rounds to -1,045; the text rounded the rendered -1045.5 again"),
     ("1 mm, m = 1 (primary: STAC-Single)", "rim_disp_1mm_stac", "65.1 | 79.0 | +7.9 [+1.4, +17.3] | +7.8 [+1.8, +15.5] | +9.2 [+1.6, +17.5]",
      "65.08 | 79.02 | +7.88 [+1.39, +17.31] | +7.77 [+1.78, +15.50] | +9.17 [+1.63, +17.52]", "-5.4 [-15.2, +1.9] | -270", "-5.41 [-15.17, +1.92] | -270.1", "match", ""),
     ("3 mm, m = 1 (primary)", "rim_disp_3mm_all_gbt", "57.5 | 69.8 | -1.4 [-5.9, +5.7] | -1.5 [-5.8, +5.6] | -0.1 [-8.0, +6.9]",
      "57.49 | 69.76 | -1.38 [-5.91, +5.67] | -1.49 [-5.78, +5.58] | -0.09 [-8.03, +6.93]", "-8.4 [-15.6, +4.4] | -266", "-8.37 [-15.64, +4.41] | -265.7", "match", ""),
     ("3 mm, m = 1, STAC-Single evidence", "rim_disp_3mm_stac", "57.5 | 72.4 | +1.3 [-2.0, +3.8] | +1.2 [-3.4, +5.4] | +2.6 [-6.5, +8.8]",
      "57.49 | 72.41 | +1.27 [-1.99, +3.78] | +1.16 [-3.43, +5.36] | +2.56 [-6.53, +8.78]", "-6.5 [-12.0, +3.0] | -264", "-6.47 [-12.00, +2.95] | -263.8", "match", ""),
     ("3 mm, m = 3 (primary, parameters of m = 2)", "rim_disp_3mm_m3_all_gbt", "64.5 | 77.5 | +0.6 [-5.3, +9.4] | +3.5 [-2.5, +14.1] | +7.3 [-1.3, +17.3]",
      "64.47 | 77.51 | +0.57 [-5.33, +9.43] | +3.54 [-2.52, +14.06] | +7.33 [-1.34, +17.28]", "-1.2 [-15.6, +10.4] | -765", "-1.23 [-15.61, +10.42] | -764.7", "match", ""),
     ("3 mm, m = 3, STAC-Single evidence", "rim_disp_3mm_m3_stac", "64.5 | 80.4 | +3.4 [-0.3, +6.3] | +6.4 [+1.6, +12.7] | +10.2 [+1.0, +18.8]",
      "64.47 | 80.37 | +3.42 [-0.30, +6.34] | +6.39 [+1.59, +12.73] | +10.19 [+0.98, +18.81]", "-0.6 [-13.6, +8.9] | -764", "-0.65 [-13.61, +8.93] | -764.1", "match", ""),
     ("10 mm, m = 1 (primary)", "rim_disp_10mm_valid_all_gbt", "59.7 | 70.2 | -1.0 [-5.4, +5.8] | -1.1 [-4.9, +6.1] | +0.3",
      "59.73 | 70.17 | -0.97 [-5.38, +5.76] | -1.08 [-4.92, +6.15] | +0.32", "-8.0 [-15.4, +3.9] | -272", "-7.98 [-15.36, +3.92] | -271.49 (r1_report prints -271.5)",
      "off-by-one-last-digit", "charged -271.49 rounds to -271; double rounding of the rendered -271.5"),
     ("scene geometry, no simulator (STAC-Single evidence)", "rim_geometry_pre_stac", "54.5 | 73.7 | +1.4 [-0.4, +2.8] | +2.2 [-2.1, +6.6] | +4.6",
      "54.52 | 73.68 | +1.39 [-0.37, +2.84] | +2.18 [-2.14, +6.63] | +4.64", "-6.9 [-12.2, +2.5] | no charge", "-6.88 [-12.17, +2.53] | 0", "match", "")]
for lab, row, qa, da, qf, df, st, note in T:
    add(R8, f"§7 table, {lab}: AUROC columns", qa, RS + "; " + RJ, f"rows.{row}: run0, run25, d_stac_single/actprobe/safe_lstm_run25(_task)",
        da + " (own = file, |diff| 0.0)", "match", "intervals: file values; own task bootstrap in the level-2 table where computed", 2)
    add(R8, f"§7 table, {lab}: frontier free / charged", qf, RJ, f"rows.{row}.fr_free_vs_actprobe.primary(_task_ci), fr_charged_vs_actprobe.primary",
        df, st, note, 1)
add(R8, "§7 L283-285", "the exact twin (+8 to +14 over the training-free score; development +10.6 to +15.5; before the first action 74.7 / 79.1 / 83.0 against 74.3 / 79.2 / 83.2) and the 1 mm twin (+7.9; development +7.8)",
    RS + "; " + RD, "exact rows d_stac_single_run25, run0", "+8.35 to +14.04; dev +10.6 to +15.5 (all exact rows); 74.67 / 79.15 / 83.04 vs 74.3 / 79.2 / 83.2; +7.88 vs +7.8",
    "match", "", 2)
add(R8, "§7 L286-287", "the 3 mm gains (+1.3 and +2.4 for one and two rehearsals with STAC-Single evidence, development +2.4 and +5.4; with the evidence development had preferred, -1.4 and +0.2)",
    RS + "; " + RD, "rim_disp_3mm(_m2)_{stac,all_gbt} d_stac_single_run25", "+1.27 / +2.38; dev +2.4 / +5.4; -1.38 / +0.19", "match", "", 2)
add(R8, "§7 L287-288", "the boosted evidence ... is 1 to 4 points below STAC-Single evidence in almost every row", RS, "run25 stac - all_gbt per row",
    "below in all 13 pairs; by 0.6 (exact m4), 1.2-3.7 (10 pairs), 5.4 (both geometry rows)", "match",
    "3 of 13 pairs outside 1-4 (one smaller, two larger)", 2)
add(R8, "§7 L288-290", "with rehearsal free the frontier against the training-free alarm is +0.4 to +8.6 for exact twins (intervals including zero), -0.1 / -3.2 at 1 mm and -1.1 to -7.3 at 3 mm, where development had +5 to +13",
    RJ + "; " + RD, "fr_free_vs_stac_single", "+0.39 to +8.62, all six intervals include 0; -0.08 / -3.22; -1.14 to -7.33 (incl. auxiliary m1-on-m3-set rows); dev rehearsal rows +5.0 to +12.7",
    "match")
add(R8, "§7 L291-292", "The charge is 250 to 1,050 points ...: the charged condition of DR-R1 fails by two orders of magnitude", RJ, "charge_points",
    "249.1 to 1,049.4 points; free frontier differences are -17 to +4", "match", "'two orders of magnitude' is loose (charge 250-1,050 vs gains of a few points)")
add(R8, "§7 L293", "A scene prior from geometry alone adds +1.4 [-0.4, +2.8] - as much as one 3 mm rehearsal", RS + "; " + RJ,
    "rim_geometry_pre_stac vs rim_disp_3mm_stac d_stac_single_run25", "+1.39 [-0.37, +2.84] vs +1.27; on the 3 mm episode set +1.55", "match", "", 2)
add(R8, "§7 L294", "Verdicts. Q46: (a), (c), (d) hold; (b), (e), (f) fail.", "predictions.tsv Q46 prediction; " + RJ, "mechanical",
    "(a) +9.15 / +10.53 >= 8; (b) -1.49 / +1.16 outside +2..+7 and intervals include 0; (c) m3 - m1 same episodes +2.48 / +2.17 >= 2; (d) 64.47 in 60-68; (e) free -1.23 / -0.65 outside +2..+8, charged -765 / -764 outside -2..+5; (f) geometry +1.39 not < half of +1.27",
    "match", "(f) with all_gbt evidence is undefined (rehearsal gain negative), as the verdict says", 2)
add(R8, "§7 L294-297", "DR-R1: not met ... Only three rehearsals with STAC-Single evidence are above both baselines among same-task rollouts (+6.4 [+1.6, +12.7], +10.2 [+1.0, +18.8]) - on a row that development had not selected",
    RJ, "registered.dr_r1; 3 mm rows", "no 3 mm row meets the charged frontier condition (-249 to -770); same-task condition met only by rim_disp_3mm_m3_stac (m1-on-m3-set STAC: +4.22 [+0.27, +10.08] vs ActProbe but SAFE-LSTM interval includes 0)",
    "match")
add(R8, "§7 L298-299", "180 scenes: frontier intervals are ±10 points wide, so 'no gain' at exact twins is not established either (+3.9 [-2.8, +13.6] at m = 4)",
    RJ, "fr_free_vs_actprobe primary_task_ci", "half-widths 3.8-14.6 (median about 9); +3.94 [-2.80, +13.64]", "match")
add(R8, "§7 L299-300", "the pairing convention moves the baseline comparisons by several points (exact m = 1: +10.5 inside a scoring fold, +12.3 across folds)",
    RJ, "rim_exact_m1_stac d_actprobe_run25 / _1unit", "STAC-evidence row: +10.53 / +12.25; the table's primary exact m = 1 row (all_gbt): +9.15 / +10.50",
    "ambiguous", "the quoted pair is the STAC-evidence row, while the table's 'exact, m = 1' row is all_gbt (+9.2 -> +10.5); say which row")
add(R8, "§7 L260-262", "at 3 mm ... one rehearsal adds nothing, three add about three points, and in no condition is there a decision-value gain over ActProbe's alarm, even when the rehearsals cost nothing",
    RJ, "3 mm rows; fr_free_vs_actprobe", "3 mm m=1 vs ActProbe -1.5 [-5.8, +5.6] / +1.2 [-3.4, +5.4]; m=3 vs m=1 +2.5 / +2.2, vs ActProbe +3.5 / +6.4, vs STAC +0.6 / +3.4; free frontier vs ActProbe -17.3 to +3.9, every interval includes 0 (upper ends up to +13.6); vs ActProbe seed mean +9.1 at exact m = 4",
    "ambiguous", "'adds nothing' / 'no decision-value gain' are not established by intervals of +-5 to +-13 points (the Limits bullet says so for exact twins); 'three add about three points' has no stated reference (+0.6 over the training-free score for the primary row)")
add(R8, "§7 L302-307", "a copy that is 3 mm off is worth as little as a geometry predictor ...; on these scenes that ceiling is +1 to +3 points of same-task AUROC and nothing in decision value",
    RJ, "3 mm rows d_stac_single_run25", "STAC-evidence 3 mm rows +1.3 / +2.4 / +3.4 (m = 1 / 2 / 3); primary rows -1.4 / +0.2 / +0.6", "ambiguous",
    "+1 to +3 is the STAC-evidence range; with the primary evidence -1.4 to +0.6; 'nothing in decision value' see above")
add(R8, "§8 L312-313", "Twelve directions tried to read more from a run than the training-free score reads, and none did", "rounds/07/REPORT.md §6; paper/M §3",
    "direction table", "not all twelve are run-time readers (D4 rules, D6 cross-setting, D12 rehearsal, D13 prior); on ActProbe's released data the stack is ahead of the training-free score in three of five settings (OpenVLA +22.0, A7-306)",
    "ambiguous", "holds for our own rollouts; on the released data a learned model does read more where the statistic is ill-defined or data are plentiful (paper/M §1 item 2)")
add(R8, "§8 L327-328", "200 scenes x 2 rollouts x 4 continuations x 2 branch times = 3,200 episodes, about 6 h ..., 2 GB", "arithmetic", "-",
    "3,200; time / disk estimates", "match", "arithmetic only; time and disk not checked")
add(R8, "§8 L329-340", "DR-B1 and Q51 as written in §8", "predictions.tsv", "DR-B1, Q51",
    "same thresholds (>= 8 excl. 0; < 4 and upper end < 8; m = 12) and parts (a)-(e); byte-identical to first commit e7e9de0 (04:41:33)", "match")
add(R8, "§8 L310", "planned 2026-11-21 04:41, before any data", "git log; data/smolvla_nominal/campaign10", "e7e9de0",
    "row committed 04:41:33; campaign 10 has no episode record (plan created 05:15, STOP present)", "match")
add(R8, "§8.1 L344", "2026-11-21 05:21; commit d0cd9df; nothing started", "git log; data/smolvla_nominal/campaign10", "d0cd9df",
    "d0cd9df 05:21:10; no episodes.jsonl / episode file; STOP present", "match")
add(R8, "§8.1 L346-347", "the valid replicate data hold 188 LIBERO-10 scenes with both outcomes, not 200 or more", "data/smolvla_nominal/campaign10/selection.json; own count (audit8_c10count.py)",
    "per_q.0.25.mixed_scenes", "188 within the exact-replicate set E (2,750 records); 204 scenes with both outcomes over all 3,000 valid LIBERO-10 records", "match",
    "188 is the count inside set E (250 seed-1 twin records excluded by design); the sentence does not say so", 2)
add(R8, "§8.1 L347-349", "376 base rollouts, 1,504 continuations; 139 at q = .50 (278 base rollouts; 1,112 continuations); 2,616 continuations plus 80 plain replays = 2,696 episodes",
    "data/smolvla_nominal/campaign10/plan.jsonl (own count)", "keys", "188 / 376 / 1,504; 139 / 278 / 1,112; 80 controls on 40 bases; 2,696", "match", "", 2)
add(R8, "§8.1 L349-351", "at q = .25 between 5 and 34 scenes per task; at q = .50 one task has a single scene and one has four ... rest mostly on eight tasks",
    "plan.jsonl (own count)", "scenes per task", "q .25: 5, 6, 6, 12, 19, 21, 23, 29, 33, 34; q .50: 1, 4, 5, 8, 16, 16, 18, 21, 21, 29", "match",
    "'eight tasks' is a judgement (7 tasks have >= 12 scenes at q .25, 8 have >= 8 at q .50)", 2)
add(R8, "§8.1 L351-354", "Branch point = the first policy call at or after q x 500 steps (calls 13 and 25) ...; nothing else ... is random after the reset (measured on all ten tasks)",
    "data/smolvla_nominal/campaign10/meta.json; results/method_own/c10_prepare.md L28", "c10.branch_point; probe", "ceil(.25 x 50) = 13, ceil(.5 x 50) = 25; renderer-free probe on all 10 LIBERO-10 tasks", "match")
add(R8, "§8.1 L355-358", "four continuations underestimate the ceiling by 3 to 8.5 points; split-half extrapolation removes most of the bias, not all; reproduces 60.7 / 60.0 at q = .25; 75.5 / 75.0 at q = .50",
    "results/method_own/c10_prepare.md L199-201", "synthetic tests", "3.1 / 6.1 / 8.5; A_inf 0.1 / 1.4 / 3.2; 60.67 / 60.00, 75.46 / 74.97", "match")
add(R8, "§8.1 L359", "Launch needs results/gpu0_rerun/RERUNS_DONE", "scripts/c10_launch.sh L9; scripts/c10_smoke.sh L23", "guards", "both refuse without it", "match")
add(R8, "§9 L366-371", "margins: +1.9 (tasks [-1.0, +5.0]), +0.8 over published; +3.8 [+1.9, +6.5]; same-task +2.5 [-0.9, +6.7] / +6.3 [+3.2, +9.9]; decision value CV +1.5 [-0.8, +4.4] seen, +3.0 [-0.6, +7.5] unseen; own rollouts +2.0 [-0.2, +4.4], +1.5 [+0.4, +2.6], -0.5 [-2.1, +1.4], +7.3 [+0.8, +13.2]; SAFE tie / +5.3 [-2.7, +18.0]",
    "round-07.csv A7-282..A7-285, A7-291, A7-304; round-07b.csv A7b-054..057; " + Q50J, "-", "same; +1.46 [-0.80, +4.38] / +3.03 [-0.64, +7.46] own", "match", "by reference plus own Q50 control rows")
add(R8, "§9 L372-374", "D12 ... fails its rule: useful only with a twin exact to about 1 mm, no decision-value gain even for free (§7)", RJ, "-",
    "see §7 L260-262", "ambiguous", "'no decision-value gain' not established (intervals up to +13.6)")
add(R8, "§9 L374-376", "The unseen-task decision advantage over ActProbe is the one decision-value advantage that shows on both benchmarks (3 to 8 points) and is not a threshold artefact; the seen-task effect found on our rollouts does not replicate",
    Q49J + "; " + Q50J, "-", "3.0-7.9 (registered and standardised); released-data registered interval [-0.6, +7.5] includes 0", "ambiguous",
    "points hold; resolved only on own rollouts (the §6.3 sentence states this, §9 does not)")
add(R8, "§9 L376", "In no comparison of this round is learned evidence above the training-free score.", RJ + "; " + Q49J + "; " + Q50J, "-",
    "R1: all_gbt evidence below STAC evidence; standardised: -0.1 / +0.7 / +0.1 / +0.5; but registered columns quoted in §6.1 / §6.3: all_gbt - STAC seen +3.0 [+1.7, +4.6], stack - STAC seen +3.1 [+0.5, +6.1]",
    "ambiguous", "true for the new (standardised / rehearsal) comparisons; the registered seen-task decision comparisons re-quoted in this round are resolved above")
add(R8, "§9 L377-378", "twelve tried, eleven with a serious attempt (round 7's ten, plus D12); ... D9 and D15 not attempted", "rounds/07/REPORT.md §6 table",
    "D9, D14, D15 row", "12 with an attempt in round 7 (D1-D8, D10-D13), 10 serious + D12 = 11; round-7 table: 'D9, D14, D15 - one variant / not attempted'; paper/M §4 lists progress templates (D9) as tried",
    "ambiguous", "counts hold; 'D9 ... not attempted' conflicts with the round-7 row (one variant) and D14 is not mentioned")
add(R8, "§10 item 4", "frontier intervals on 180 scenes are ±10 points wide", RJ, "fr_free_vs_actprobe task intervals", "half-widths 3.8-14.6", "match")
add(R8, "§11 L400-401", "the factorised monitor that is best or level everywhere with margins of 1 to 8 points, the largest on unseen-task decisions",
    "round-07 / 07b audits; " + Q50J, "-", "point estimates below a baseline exist where called 'level': SAFE same-task seen -2.3 (SAFE's benchmark), (P) decision seen -1.3 [-4.6, +3.6], own decision seen -0.5, own pooled without prior -0.4, inside a scene -0.7; margins over ActProbe 0.8-7.3 (+8.5 over SAFE-LSTM)",
    "ambiguous", "'level' = not resolved below; 'best' is resolved in a minority of cells (CV pooled, CV same-task, own unseen decision, own pooled with prior)")
# ------------------------------------------------------------------------------------------- REPORT.md §0
add(TOP, "L32", "rehearsal and calibration results of 2026-11-21 04:42", "git log", "ceafed9 04:40", "R1 written 04:39-04:42", "match")
add(TOP, "L38-40", "There is a small, consistent advantage over ActProbe on its own data, no advantage among same-task rollouts once the signals are well defined, and one large effect that needs a simulator copy of the scene",
    "round-07.csv A7-284; " + RJ, "-", "CV same-task +6.3 [+3.2, +9.9] over ActProbe (next bullet); own rollouts +2.0 [-0.2, +4.4]; exact twin +9.2 [+6.2, +14.5]",
    "ambiguous", "'no advantage among same-task rollouts' holds against the training-free score, not against ActProbe on its released data (+6.3, resolved)")
add(TOP, "L42-47 bullet 1", "76.6 against 74.7 (+1.9, [+0.7, +3.1], [-1.0, +5.0]); 75.8 (+0.8; 5 of 9); +2.5 [-0.9, +6.7]; +5.1 [+1.2, +8.5]; 12.9 against 30.3",
    "results/audit/round-07.csv", "A7-282, A7-283", "same", "match", "by reference")
add(TOP, "L48-50 bullet 1", "CV pooled +3.8 [+1.9, +6.5]; same-task +6.3 [+3.2, +9.9] seen, +3.8 [+0.1, +8.6] unseen, ten of ten cells; decision value a tie", "results/audit/round-07.csv",
    "A7-284, A7-304", "same", "match", "by reference")
add(TOP, "L50", "A simplified second version was not better.", "-", "-", "no number", "not-checked", "qualitative; round 7 §5.7")
add(TOP, "L51-53 bullet 2", "93.2 / 89.0 against SAFE-LSTM 92.7 / 83.7; +5.3 [-2.7, +18.0]", "results/audit/round-07.csv", "A7-285", "same", "match", "by reference")
add(TOP, "L54-63 bullet 3", "4,000 test-fold episodes and 2,000 replicates; 73.0, 72.5, 71.1, 68.3, 64.5; +0.5 [-1.1, +2.6], +2.0 [-0.2, +4.4] (+2.7 [+0.4, +4.9]), +8.5 [+3.7, +13.2]; within 1.3 except SAFE-MLP (-4.3); 85.4 vs 83.9 / 83.8 (+1.5 [+0.4, +2.6]); -0.5 [-2.1, +1.4], 3.0 [+1.7, +4.6]; +7.3 [+0.8, +13.2]; 37.5 %",
    "results/audit/round-07b.csv", "A7b-004, A7b-053..A7b-057, A7b-088, level-2 table", "same", "match", "by reference (the A7b ambiguities on 4,000 / seed mean are now worded out)")
add(TOP, "L63-66 bullet 3", "No deployable variant is resolved above ...: on the test folds the two promoted variants are +0.5 / +0.2 same-task and -0.7 / -0.2 inside a scene; the other families ... development data only",
    "results/audit/round-07b.csv", "A7b-058", "+0.5 / +0.2; -0.7 / -0.2", "match", "A7b-058's correction applied")
add(TOP, "L67-70 bullet 4", "Twelve directions were tried, ten of them with a serious attempt by the register's definition; 84 distinct variants", "round-07.csv A7-242",
    "-", "round-7 state: 12 / 10 / 84; after round 8 eleven serious (the assessment paragraph L101 says eleven)", "ambiguous",
    "stale inside the same section: bullet says ten serious, L101 says eleven; the bullet does not say 'in round 7'")
add(TOP, "L71-75 bullet 5", "+10.6 / +13.2 / +15.5; +7.8 with 1 mm; +2.4 [-0.5, +5.3] (one) and +5.4 [+1.8, +9.5] (two); 59-83; break-even 19-32 times; development scenes",
    RD, "stac rows", "same; 58.7-83.2; 19.0-32.3", "match", "A7-288 / A7-289 corrections applied")
add(TOP, "L76-82 bullet 5", "180 scenes ...: exact twin +9.2 [+6.2, +14.5] (four rehearsals +14.2), 1 mm +7.8 [+1.8, +15.5], 3 mm -1.5 [-5.8, +5.6] one / +3.5 [-2.5, +14.1] three, 10 mm -1.1; geometry +1.4 over the training-free score",
    RS + "; " + RJ, "d_actprobe_run25 (primary rows); geometry d_stac", "+9.15 [+6.21, +14.51] (+14.22), +7.77 [+1.78, +15.50], -1.49 [-5.78, +5.58], +3.54 [-2.52, +14.06], -1.08; +1.39", "match", "", 2)
add(TOP, "L80-81 bullet 5", "No decision-value gain over ActProbe's alarm in any condition even when rehearsals cost nothing (-17.3 to +3.9, every interval including zero); charged, -249 to -1,053",
    RJ, "fr_free_vs_actprobe / fr_charged_vs_actprobe, all 24 frontier rows", "-17.30 to +3.94, all intervals include 0; -248.96 to -1052.65", "ambiguous",
    "numbers match (ranges over all rows incl. auxiliary ones); 'no gain' is not established (upper ends up to +13.6) - the interval clause is the accurate part")
add(TOP, "L83-88 bullet 6", "37.5 % -> 13.9 %; ours +7.9 / +4.4, registered +7.3 [+0.8, +13.2] and +3.0 [-0.6, +7.5]; +7.4 does not replicate (+1.4); in none of these is our learned evidence above the training-free score",
    Q49J + "; " + Q50J, "-", "37.5 -> 13.94; +7.87 / +4.41; +7.29 / +3.03; +7.38 vs +1.36; std all_gbt/stack - STAC -0.12 / +0.73 / +0.13 / +0.50", "match", "", 2)
add(TOP, "L94-95", "a copy of the scene has to be right to about a millimetre to help, and even then it does not move the decision frontier", RJ,
    "1 mm / exact frontier rows", "1 mm free vs ActProbe -5.4 [-15.2, +1.9]; exact m4 +3.9 [-2.8, +13.6]", "ambiguous", "'does not move' not established (wide intervals)")
add(TOP, "L95-100", "a factorised monitor ... that is best or level on every metric and protocol of three benchmarks, while each published detector loses somewhere: ActProbe on unseen-task decisions (3 to 8 points, both benchmarks) and on the same-task metric of its own data, SAFE among same-task rollouts, the training-free score on pooled metrics and by about 3 points of decision value on seen tasks. +0.8 over the published mean.",
    "round-07 / 07b audits; " + Q49J + "; " + Q50J, "-", "see §11 row; ActProbe unseen 3.0-7.9 (released interval includes 0); SAFE same-task on SAFE's own benchmark: ours -2.3 seen / +6.3 unseen, unresolved (A7-311) - SAFE loses same-task only on own rollouts (+8.5 [+3.7, +13.2]); +3.0 / +3.1; +0.81 (A7-291)",
    "ambiguous", "'best or level' as in §11; 'SAFE among same-task rollouts' does not hold on SAFE's own benchmark")
add(TOP, "L101-102", "Twelve directions have had an attempt, eleven of them a serious one", "rounds/07/REPORT.md §6; rounds/08 §7", "-", "12 / 10 + D12 = 11",
    "match", "see the D9 note in rounds/08 §9")
# ------------------------------------------------------------------------------------------- paper/M/draft.md
add(PM, "L3-4 Update", "Update 2026-11-21 05:24. Own-rollout test evaluation (Section 5 list), rehearsal on locked scenes and the calibration analyses (Section 4b) added; the assessment below is unchanged: no method paper yet.",
    "paper/M/draft.md", "§4b, §5", "sections present; abstract header still says 'numbers as of 2026-11-20 09:24' and the Status line says all numbers come from ActProbe's released data", "match",
    "content statement holds; two stale headers noted under observations")
add(PM, "L35-40 abstract", "(4,000 test-fold episodes and 2,000 replicates, one test run) ... 1.5 points ahead ... ([+0.4, +2.6]), not resolved above its seed ensemble (+2.0 [-0.2, +4.4]; +2.7 [+0.4, +4.9] against the mean of its seeds), level ... (-0.5 [-2.1, +1.4]), 8.5 points ahead of SAFE-LSTM; no learned detector is resolved above the training-free score there",
    "results/audit/round-07b.csv", "A7b-004, A7b-054, A7b-056, A7b-057, A7b-060, A7b-061, A7b-088", "same", "match", "by reference; the A7b-059 / -061 ambiguities are worded out")
add(PM, "L40-41 abstract", "On unseen tasks its alarm is worth 3 to 8 points more decision value than the probe's on both benchmarks, re-calibrated or not.",
    Q49J + "; " + Q50J, "-", "+7.3 / +7.9 own (registered interval [+0.8, +13.2]); +3.0 [-0.6, +7.5] / +4.4 (interval incl. 0 in 10/20 draws) released", "ambiguous",
    "points hold; on the released data the difference is not resolved, which an abstract sentence should say")
add(PM, "L41-43 abstract", "Rehearsing the task in a simulator copy ... helps only when the copy is exact to about a millimetre and gives no decision-value gain; it failed its registered test",
    RJ, "-", "exact +9.2 [+6.2, +14.5], 1 mm +7.8 [+1.8, +15.5], 3 mm -1.5 [-5.8, +5.6]; free frontier -17.3 to +3.9, intervals incl. 0; DR-R1 not met", "ambiguous",
    "'gives no decision-value gain' not established (wide intervals); 'failed its registered test' holds")
add(PM, "L119 4b heading", "Two registered tests that failed, and one that half-held", "predictions.tsv", "Q46, Q49, Q50 / Q50b verdicts",
    "Q46 3 of 6 hold, DR-R1 not met; Q49 refuted; Q50 (b) holds, Q50b fails", "match")
add(PM, "L120-125 4b bullet 1", "one run on 180 locked scenes; +9.2 [+6.2, +14.5] (+14.2), 1 mm +7.8 [+1.8, +15.5], 3 mm -1.5 [-5.8, +5.6] / +3.5 [-2.5, +14.1], 10 mm -1.1; geometry +2.2 [-2.1, +6.6]; frontier -17.3 to +3.9, every interval including zero; charged -249 to -1,053; DR-R1 not met; Q46 three of six",
    RS + "; " + RJ, "d_actprobe_run25; fr_*", "same (+2.18 [-2.14, +6.63]); -17.30..+3.94; -248.96..-1052.65", "match", "'every interval including zero' is accurate here (no 'no gain' claim)", 2)
add(PM, "L126-129 4b bullet 2", "37.5 % to 13.9 %; the gap (+7.9 against +7.3 registered); it costs every detector 7 to 9 points of frontier level", Q49J,
    "-", "13.94; +7.87 vs +7.29; level losses vs control: ours 8.1, ActProbe 8.2, training-free 6.3, SAFE-LSTM 3.2", "wrong",
    "as rounds/08 §6.1: 'every detector ... 7 to 9' fails for STAC-Single and SAFE-LSTM", 2)
add(PM, "L130-133 4b bullet 3", "Unseen +4.4 (positive in 20 of 20; registered +3.0 [-0.6, +7.5]) - holds. Seen +1.4 (registered +1.5 [-0.8, +4.4]), own rollouts +7.4 - does not replicate. our learned evidence level with the training-free score (-0.1 to +0.7)",
    Q50J + "; " + Q49J, "-", "+4.41, 20/20; +1.36; +7.38; std ours - STAC -0.12 / +0.73 / +0.13 / +0.50", "match", "", 2)
add(PM, "L136-138 §5 bullet 1", "branching rollouts, 2,696 episodes; rule DR-B1, prediction Q51", "data/smolvla_nominal/campaign10/plan.jsonl", "lines", "2,696", "match", "", 2)
# ------------------------------------------------------------------------------------------- STATUS.md
add(ST, "L3 / L5", "Updated: 2026-11-21 04:42 CST; Current state (2026-11-21 01:31)", "STATUS.md L54", "-", "the block reports an event of 05:23", "ambiguous",
    "both timestamps are older than the block's content")
add(ST, "L12-14", "pooled +1.9 (tasks [-1.0, +5.0]), +3.8 [+1.9, +6.5]; same-task +2.5 / +6.3; decision value a tie; SAFE tie / +5.3 [-2.7, +18.0]", "results/audit/round-07.csv",
    "A7-257, A7-258", "same", "match", "by reference")
add(ST, "L15-18", "73.0 against 72.5, 71.1, 64.5; +1.5 [+0.4, +2.6]; -0.5; +7.3 [+0.8, +13.2]; +3.0 [+1.7, +4.6]", "results/audit/round-07b.csv", "A7b-076", "same", "match", "by reference")
add(ST, "L19-21", "Exact twin +9.2 [+6.2, +14.5] ..., 1 mm +7.8, 3 mm one rehearsal -1.5 (three: +3.5 [-2.5, +14.1])", RS, "primary rows d_actprobe_run25",
    "+9.15 [+6.21, +14.51]; +7.77; -1.49; +3.54 [-2.52, +14.06]", "match", "", 2)
add(ST, "L21", "no decision-value gain over ActProbe's alarm even with rehearsal free; charged -264 to -1,053", RJ, "fr_charged_vs_actprobe",
    "charged over all rows -248.96 to -1052.65; table rows (§7) -263.6 to -1045.5; -264 = exact m = 1 primary, -1,053 = exact m = 4 STAC-evidence (not a table row)", "ambiguous",
    "the range mixes two row sets (REPORT.md / results.tsv / paper M say -249 to -1,053); 'no gain' wording as above")
add(ST, "L22-23", "the unseen-task decision gap to ActProbe (+7.3 own rollouts, +3.0 released data) is not closed ... (Q49 refuted; Q50 holds on unseen tasks, Q50b fails on seen)",
    Q49J + "; " + Q50J + "; predictions.tsv", "-", "+7.29 / +3.03; verdicts as stated", "match", "", 2)
add(ST, "L24", "Twelve directions tried (ten seriously in round 7; D12 seriously in round 8 ...)", "rounds/07 §6", "-", "12 / 10 / + D12", "match")
add(ST, "L27", "Campaign 10 (3,200 episodes) in CPU preparation ([exp-C10P])", "data/smolvla_nominal/campaign10/plan.jsonl; c10_prepare.md", "plan",
    "prepared plan (d0cd9df, 05:21): 2,696 episodes (2,616 continuations + 80 replays)", "wrong",
    "stale: the block was edited after 05:23 (L54) but still gives the plan figure of §8 (3,200); round 8 §8.1, round 9 and paper M say 2,696")
add(ST, "L28", "Neither starts before the re-runs are done.", "data/smolvla_nominal/campaign{9,10}/STOP; scripts/c10_launch.sh", "-", "both STOP files present; launch requires RERUNS_DONE",
    "match")
add(ST, "L31", "7 ... CLOSED 2026-11-21 02:02 (two audit passes, 806 statements ...; tag round-07)", "results/audit/round-07.csv, round-07b.md; git tag", "-",
    "412 (round-07) + 394 (round-07b parts A + B) = 806; tag round-07 exists", "match")
add(ST, "L32-34", "8 (method round 2): open - ... evaluation R1 (rehearsal on locked scenes, Q46) waits for campaign 8; campaign 9 (7,000 episodes) is prepared",
    RJ + "; campaign9/plan.jsonl", "-", "R1 ran 2026-11-21 04:33-04:34 (campaign 8 complete 04:02); campaign 9 plan 7,000", "wrong",
    "stale: R1 is done (the same block, L19, reports its result); 7,000 matches")
add(ST, "L37-38", "all 1,148 released-data trainings (bit-identical); campaigns 1, 2, 4 (17 of 4,182 outcomes differ, 0 of 500 between two GPU-1 runs; G2 holds) and the 23 validation units; 150 own-rollout probes retrained",
    "results/gpu0_rerun/effect.md L30, L65, L79-80; JOURNAL.md L1204", "-", "1,148 of 1,148; 17 of 4,182; 0 of 500; 150; 23", "match")
add(ST, "L39-40", "pi0.5 campaign 6 (903 new re-runs; valid set of 1,500 complete at 03:14: 76 of 1,069 outcomes differ, failure rate 9.4 %)", "-", "-",
    "not looked up", "not-checked", "GPU-0 re-run state outside the round-8 sources; no result file located for 903 / 76 of 1,069 / 9.4 %")
add(ST, "L41-44", "pi0 re-run ... 1,074 + 273 episodes and two LeRobot evaluations, 16-20 h, 10.9 GB on GPU 1", "results/gpu0_rerun/pi0_rerun_plan.md L8", "-",
    "1,074 found; 273, 16-20 h, 10.9 GB not looked up", "not-checked", "only 1,074 verified; live / plan quantities")
add(ST, "L47", "about 13 GB of GPU 1 are free while pi0 runs alone", "-", "-", "live quantity", "not-checked", "no GPU query by rule")
add(ST, "L49", "Campaign 8 complete (04:03)", "data/smolvla_nominal/campaign8/episodes.jsonl", "max t_end", "1,000 of 1,000 planned keys on GPU 1; last t_end 04:02:20", "match")
add(ST, "L50-52", "R6 done: per-task standardisation does not close the unseen-task gap (Q49 refuted); replication holds on unseen tasks (+4.4) and fails on seen tasks (+1.4) (Q50, Q50b)",
    Q50J, "-", "+4.41 / +1.36", "match", "", 2)
add(ST, "L49-52", "[exp-R1]: the one evaluation ... ; [exp-C9P]: campaign-9 preparation (CPU)", RJ, "-", "R1 finished 04:34; listed among ongoing work", "ambiguous",
    "reads as ongoing although finished (L19)")
add(ST, "L55", "Disk 68.3 GB of 80 (decimal; projected about 77 GB after the pi0 re-run and campaign 9)", "-", "-", "live quantity", "not-checked",
    "a du over the NFS run directory was not run")
add(ST, "L56", "Origin main follows every commit (scripts/git_checkpoint.sh)", "-", "-", "not checked", "not-checked", "no remote query by rule")
# ------------------------------------------------------------------------------------------- predictions.tsv
add(PT, "Q46 prediction column", "registered text", "git log -p predictions.tsv (audit8_predhist.py)", "first commit 4d5b252",
    "byte-identical to the first committed version (commit column PENDING -> 4d5b252 five seconds later, 2c8d380)", "match")
add(PT, "Q46 outcome (a)-(f)", "+9.2 [+6.2, +14.5] / +10.5 [+8.4, +13.7]; -1.5 [-5.8, +5.6] / +1.2 [-3.4, +5.4] (-1.4 / +1.3; dev +2.6 / +2.4); +2.5 [+1.6, +3.7] / +2.2 [+0.3, +4.1]; 64.5 [57.4, 70.2]; -1.2 [-15.6, +10.4] / -0.6 [-13.6, +8.9]; -765 / -764 [-1123, -495]; +1.4 [-0.4, +2.8] vs +1.3; -4.0 vs -1.4",
    RS + "; " + RJ + "; " + RD, "rows; d_disp_3mm_m1_on_m3set_run25(_task)", "all equal at the printed precision (own AUROC = file; intervals file)", "match", "", 2)
add(PT, "Q46 outcome, 'Also' list", "exact m = 2 / 4: +11.5 / +14.2; 1 mm +7.8 [+1.8, +15.5]; 3 mm m = 2: +1.5 / +3.7; 3 mm m = 3: +3.5 [-2.5, +14.1] / +6.4 [+1.6, +12.7]; 10 mm: -1.1 / +0.6",
    RS, "d_actprobe_run25", "+11.52 / +14.22; +7.77; +1.49 / +3.68; +3.54 / +6.39; -1.08 / +0.59", "match", "", 2)
add(PT, "Q46 outcome, 'Also' list", "free frontier against the ActProbe alarm at or below zero in every row except exact m = 4 with all_gbt (+3.9 [-2.8, +13.6])", RJ,
    "fr_free_vs_actprobe.primary, all rows", "positive: exact m4 all_gbt +3.94 and rim_disp_3mm_m1_on_m3set_all_gbt +0.09", "ambiguous",
    "one auxiliary row (3 mm m = 1 on the m = 3 set, all_gbt) is +0.09 (prints +0.1); true for the table rows")
add(PT, "Q46 outcome, 'Also' list", "against the STAC-Single alarm +0.4 to +8.6 for exact twins ..., -0.1 / -3.2 at 1 mm, -1.1 to -7.3 at 3 mm (development: +5 to +13)",
    RJ + "; " + RD, "fr_free_vs_stac_single", "same as rounds/08 §7 L288-290", "match")
add(PT, "Q46 verdict", "(a) holds; (b) fails (no gain from one 3 mm rehearsal); (c) holds; (d) holds; (e) fails ...; (f) fails ...; DR-R1 ... charged frontier -266 to -765 ...; only STAC-Single evidence with three rehearsals above both (+6.4 [+1.6, +12.7], +10.2 [+1.0, +18.8])",
    "predictions.tsv Q46 prediction; " + RJ, "mechanical", "every part word agrees with my mechanical reading; 3 mm primary charged -265.7 / -518.1 / -764.7", "match",
    "'no gain from one 3 mm rehearsal' is the loose wording noted for §7 (interval [-5.8, +5.6]); the verdict word itself is right", 2)
add(PT, "Q49 prediction column", "registered text", "git log -p", "first commit cf79c36 02:03:50",
    "byte-identical; first job file 02:12:53 (jobs_multithread) / 02:15:08", "match")
add(PT, "Q49 outcome", "13.9 % (10.5 to 20.9; 37.5, control 43.8); +7.9 (+2.6 to +12.1; control +7.7; draw 0 [-1.4, +10.9], 6 of 20); +8.0 (+3.3 to +12.7; control +6.0); 48.6 vs 57.2 / 56.7: -8.6 (-8.1); seen +7.4 (+4.1 to +9.4; control -0.9; [+1.5, +8.7], excl. 0 in 19 of 20), change +7.9; 62.0 -> 47.1, 61.0 -> 54.5, 58.0 -> 53.7; -0.1 / +0.7; k = 5 / 20; 1,801 of 4,000; 1.4e-14",
    Q49J, "-", "all equal at the printed precision", "match", "", 2)
add(PT, "Q49 outcome", "every detector loses 7 to 9 points (ActProbe 48.9 -> 40.7, STAC-Single 55.0 -> 48.7), SAFE-LSTM 3", Q49J, "levels",
    "ActProbe -8.2; STAC-Single 55.0 -> 48.7 = -6.3; all_gbt -8.1; SAFE-LSTM -3.2", "wrong", "its own example (STAC 55.0 -> 48.7) is a loss of 6.3", 2)
add(PT, "Q49 verdict", "(a) holds; (b) fails (+7.9 ...; the gap does not shrink); (c) fails; (d) fails (-8.6); (e) fails (+7.9). ... costs every detector 7-9 points on unseen tasks ... both are 6-8 points above ActProbe",
    "predictions.tsv Q49 prediction; " + Q49J, "mechanical", "part words agree; '7-9 points' fails for STAC-Single (6.3) and SAFE-LSTM (3.2); 6-8: 6.7-8.0", "wrong",
    "verdict words (a)-(e) correct; the explanatory clause 'every detector 7-9' is wrong", 2)
add(PT, "Q50 prediction column", "registered text", "git log -p", "first commit 66126c2 02:37:59", "byte-identical; first standardised job 02:51:28", "match")
add(PT, "Q50 outcome", "02:47 BEFORE any standardised number ...; +1.5 [-0.8, +4.4] seen, +3.0 [-0.6, +7.5] unseen; -1.3 / +4.9 are Table-1; RESULT +4.4 (+1.3 to +8.2; control +2.5; registered +3.0 [-0.6, +7.5]); positive 20 of 20, at least +2 in 17; draw 0 [+0.0, +11.6], incl. 0 in 10 of 20; per setting -1.0, +5.5, +2.7, +7.7, +7.2; STAC +4.3 (control +0.6); stack - STAC +0.1; k = 5 / 20 +3.3 / +4.4; GR00T seen -0.4 (control -5.4)",
    Q50J, "-", "all equal (>= +2 in 17 of 20 by own count; draw 0 [+0.04, +11.61]; GR00T seen -0.37 / -5.37)", "match", "", 2)
add(PT, "Q50 verdict", "(b) holds (+4.4; positive in 20 of 20 draws). (a), (c), (d), (e), (f): not evaluable as written", "predictions.tsv Q50 prediction; " + Q50J,
    "mechanical", "(b): +4.41 >= 2 and 20 >= 15; seen cells: no non-GR00T cell has 15 successes, OpenVLA / pi0.5-L validation cells all undefined", "match", "", 2)
add(PT, "Q50b prediction column", "registered text", "git log -p", "first commit c8eb8b1 02:48:16", "byte-identical; first standardised job 02:51:28 (commit column says 0cbe16f = HEAD at writing)", "match")
add(PT, "Q50b outcome", "+1.4 (+0.3 to +2.6; control +0.4; registered +1.5 [-0.8, +4.4]); 20 of 20; excl. 0 in 8 of 20 (draw 0 [-0.7, +4.3]); +0.9 (-0.0 to +2.0); 0.9 (-1.6 to +2.8); +0.5 (-0.2 to +1.6); 5 of 5 (+0.1, +4.1, +0.7, +1.4, +0.5); loo +1.5 [+0.9, +6.6]; k = 3 / 10 +1.7 / +1.8; cells 290 / 46 / 19; 994 removed",
    Q50J, "-", "all equal (cells and removals from the md, level 1)", "match", "", 2)
add(PT, "Q50b verdict", "(a) fails; (c) holds; (d) fails (+0.9 against at least 3); (e) holds; (f) holds; (g) fails (+1.5)", "predictions.tsv Q50b prediction; " + Q50J,
    "mechanical", "same", "match", "", 2)
add(PT, "DR-A1 / Q48 (no outcome)", "rule and prediction text", "rounds/08/REPORT.md §5; git log -p", "1953e9f 01:34:31",
    "consistent with §5 (TSV adds 3 mm, three seeds); byte-identical since first commit; no campaign-9 episode exists; verdict column empty / 'open'", "match",
    "Q48 planned_analysis quotes 52.3 -> 60.7 (rebuilt 52.4, see rounds/08 §5 L115-117)")
add(PT, "DR-B1 / Q51 (no outcome)", "rule and prediction text", "rounds/08/REPORT.md §8; git log -p", "e7e9de0 04:41:33",
    "consistent with §8; byte-identical since first commit; no campaign-10 episode; Q51 planned analysis keeps 200 x ... = 3,200 (the prepared plan is 2,696, documented in §8.1)", "match")
# ------------------------------------------------------------------------------------------- results.tsv
add(RT, "rim_development key_metric", "+10.6 / +13.2 / +15.5, 1 mm +7.8, 3 mm +2.4 [-0.5, +5.3] / +5.4 [+1.8, +9.5], 10 mm +3.0; 59-83; frontier +5 to +11 free, -166 to -738 charged (19-32x); geometry +0.6; n 1760",
    RD, "stac rows", "same; frontier free (stac rows) +5.0 to +11.1; charged -166.3 to -737.6; break-even 19.0-32.3; n 1,760", "match")
add(RT, "q49 key_metric / description", "37.5 % -> 13.9 %; +7.3 -> +7.9 (control +7.7), seen -0.5 -> +7.4 (control -0.9; excl. 0 in 19 of 20); -0.1 / +0.7; (a) holds, (b)-(e) fail",
    Q49J, "-", "same", "match", "", 2)
add(RT, "q49 key_metric", "every detector loses 7-9 points of frontier level on unseen tasks", Q49J, "levels", "8.1 / 8.2 / 6.3 / 3.2", "wrong", "as rounds/08 §6.1", 2)
add(RT, "q49 n_episodes", "6000", "results/method_own/eval/RESULT.json; q49 jobs", "-", "the frontier / panel analysis uses the 4,000 test-fold episodes (val roles from the same campaign-1 set); the 2,000 replicates enter only the matched-pair panel, which Q49 does not use",
    "ambiguous", "as A7b-077")
add(RT, "q49 commit", "cf79c36", "git log", "-", "cf79c36 = registration commit; results in 7235deb", "ambiguous", "the commit column mixes registration (q49, q50), run token (R1) and result commits (rim_dev)")
add(RT, "q50 key_metric", "+4.4 (control +2.5, registered +3.0 [-0.6, +7.5]; positive 20 of 20, incl. 0 in 10); seen +1.4 (control +0.4, registered +1.5); loo seen +1.5 [+0.9, +6.6], unseen +8.1 [+4.1, +13.5]; stack - STAC +0.1 / +0.5",
    Q50J, "-", "same", "match", "", 2)
add(RT, "q50 description", "Q50 (b) holds; Q50b (a), (d), (g) fail, (c), (e), (f) hold. ... on unseen tasks the advantage replicates in sign and size", Q50J + "; " + Q49J, "-",
    "verdicts as derived; size: released +4.4 vs own +7.9 (registered +3.0 vs +7.3)", "ambiguous", "'in sign' holds; 'and size' does not (about half)")
add(RT, "rim_locked_scenes_R1 key_metric", "+9.2 [+6.2, +14.5] (m = 4 +14.2), 1 mm +7.8 [+1.8, +15.5], 3 mm m = 1 -1.5 [-5.8, +5.6] (STAC +1.2), m = 3 +3.5 [-2.5, +14.1] (STAC +6.4 [+1.6, +12.7]), 10 mm -1.1; frontier -17.3 to +3.9 (-17.3 to -1.2 for development-selected rows), every interval incl. 0; charged -249 to -1,053; n 990",
    RS + "; " + RJ, "-", "same; primary_decision rows -17.30 to -1.23", "match", "", 2)
add(RT, "rim_locked_scenes_R1 description", "180 scenes; Q46 (a), (c), (d) hold, (b), (e), (f) fail; DR-R1 not met; at 3 mm one rehearsal adds nothing and three add 3 points; no decision-value gain even with rehearsal free; geometry +1.4 [-0.4, +2.8]; development had promised +2.4 to +5.4 at 3 mm and +5 to +13",
    RJ + "; " + RD, "-", "verdicts as derived; geometry +1.39 [-0.37, +2.84]; dev 3 mm STAC rows +2.4 / +5.4, frontier +5.0 to +12.7", "ambiguous",
    "numbers match; 'adds nothing', 'three add 3 points' (no reference; +0.6 over STAC for the primary row) and 'no decision-value gain' as in rounds/08 §7")
# ------------------------------------------------------------------------------------------- rounds/09 §0
add(R9, "§0 L9-12", "pooled +1.9 (tasks [-1.0, +5.0]), +3.8 [+1.9, +6.5], same-task +2.5 / +6.3, decision value +1.5 [-0.8, +4.4] seen and +3.0 [-0.6, +7.5] unseen; own rollouts +2.0 [-0.2, +4.4], -0.5 seen, +7.3 [+0.8, +13.2] unseen; rehearsal failed its rule",
    "round-07 / 07b audits; " + Q50J + "; " + RJ, "-", "same", "match", "")

# ------------------------------------------------------------------------------------------- level-2 table rows (R1)
L2 = [("rim_exact_m1_all_gbt", "actprobe", "+9.15 [own task boot 6.13 (sd .07), 14.59 (sd .28)]", "[+6.21, +14.51]"),
      ("rim_exact_m1_all_gbt", "stac_single", "+8.35 [3.89 (.10), 14.21 (.21)]", "[+4.10, +14.36]"),
      ("rim_disp_3mm_all_gbt", "actprobe", "-1.49 [-6.00 (.08), 5.56 (.25)]", "[-5.78, +5.58]"),
      ("rim_disp_3mm_all_gbt", "stac_single", "-1.38 [-6.05 (.09), 5.84 (.29)]", "[-5.91, +5.67]"),
      ("rim_exact_m1_stac", "actprobe", "+10.53 [8.40 (.08), 13.74 (.17)]", "[+8.38, +13.72]"),
      ("rim_disp_3mm_stac", "actprobe", "+1.16 [-3.33 (.16), 5.70 (.14)]", "[-3.43, +5.36]"),
      ("rim_disp_3mm_m3_all_gbt", "actprobe", "+3.54 [-2.78 (.13), 14.51 (.46)]", "[-2.52, +14.06]"),
      ("rim_disp_3mm_m3_stac", "actprobe", "+6.39 [1.72 (.14), 13.19 (.31)]", "[+1.59, +12.73]"),
      ("rim_disp_1mm_stac", "actprobe", "+7.77 [1.64 (.14), 15.57 (.19)]", "[+1.78, +15.50]"),
      ("rim_geometry_pre_stac", "stac_single", "+1.39 [-0.29 (.07), 2.88 (.05)]", "[-0.37, +2.84]")]
for row, ref, own, file in L2:
    add(R8, f"§7 table (level 2, task interval) {row} - {ref}", f"interval {file} as printed", RS + "; scratch/audit8/r1_l2_boot.tsv",
        "own resampling, 20 x 2,000 task draws", f"own {own} vs file {file}", "match", "agreement within |z| <= 3 of my 20-run Monte-Carlo sd (max |z| 2.88: 3 mm all_gbt lower end)", 2)

# ------------------------------------------------------------------------------------------- method checks
MC = [("(i) R1 single, non-resumed run; frozen rim.json and rim.py unchanged since ce103d5",
       "RUN_STARTED.json (started 04:33:40, token 929ac21 = HEAD, guard 'RUN_STARTED.json absent'); run.log one 'THE run' line, no resume; meta.resumed false; git diff ce103d5..929ac21 and ..HEAD empty for rim.json / rim.py; rim.json md5 edb12781... = meta; RESULT.json md5 76b816f2... verified, = committed copy (f066b30); 30 uncommitted score files / run.log equal the md5 manifest in r1_report.md; evaluation code paths unchanged since 929ac21",
       "match", "the script itself was rewritten 04:21 and committed 27 s before the run (929ac21), after the freeze but before any locked number (self-test on development scenes only)"),
      ("(ii) locked episodes, scenes, tasks; the two unseen-locked tasks",
       "episodes.tsv 1,080 = every locked LIBERO-10 uid of lock.json (none in dev.json); evaluated sets: 990 (exact, geometry), 810 (1 / 3 / 10 mm valid), 630, 450, 352 (10 mm subset, 78 scenes); 180 scenes = 8 development tasks x 10 + 2 unseen tasks x 50; the two unseen-locked tasks (LIVING_ROOM_SCENE2 cream cheese + butter; STUDY_SCENE1 book) have no development uid and are in lock.unseen_lock_tasks",
       "match", "90 locked seed-1 episodes (in_E = 0) are not in any evaluated set; not mentioned in the text"),
      ("(iii) every record R1 used is a GPU-1 record",
       "evaluated 1,080 and every valid replicate of the locked scenes (exact-twin pool): gpu '1'; campaign 4: 1 / 3 mm 500 + 500 GPU-1 records, 10 mm 248 GPU-1 used (252 GPU-0 records skipped by twin_records), all equal to campaign4_valid; campaign4_valid 2,500 GPU-1; campaign 8 1,000 of 1,000 planned keys GPU 1",
       "match", "rests on the jsonl 'gpu' field and launches.txt (campaign 4 started on GPU 0 and resumed on GPU 1)"),
      ("(iv) Q50b registered before any standardised number on the released data",
       "Q50b first committed c8eb8b1 02:48:16; first file of scratch/q50/jobs 02:51:28 (run log starts 02:51:16); earlier files are the unstandardised reproduction (repro_jobs 02:43) and feasibility counts", "match", ""),
      ("(v) Q49 and Q50 rows committed before their first job files",
       "Q49 cf79c36 02:03:50 < first job 02:12:53 (jobs_multithread) / 02:15:08; Q50 66126c2 02:37:59 < 02:51:28", "match", ""),
      ("(vi) DR-A1 / Q48 and DR-B1 / Q51 before any campaign-9 / campaign-10 episode",
       "1953e9f 01:34:31 and e7e9de0 04:41:33; campaign9 and campaign10 contain no episodes.jsonl and no episode file (campaign9 has 40 scene-sampler files in scenes/ and scene_diag/), both have STOP (campaign9 01:52:40, campaign10 05:15:13)", "match", "")]
for chk, ev, st, note in MC:
    add("method check", chk, chk, "see evidence", "-", ev, st, note, 2 if "(ii)" in chk or "(iii)" in chk else 1)
    rows[-1][9] = "method checks"

with open(f"{R}/results/audit/round-08.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"])
    for i, r in enumerate(rows, 1):
        w.writerow([f"A8-{i:03d}"] + r)
tot = Counter((r[9], r[6]) for r in rows)
parts = sorted({r[9] for r in rows})
stats = ["match", "wrong", "off-by-one-last-digit", "ambiguous", "no-source", "not-checked"]
print("part\trows\t" + "\t".join(stats))
for p in parts:
    print(p + "\t" + str(sum(tot[(p, s)] for s in stats)) + "\t" + "\t".join(str(tot[(p, s)]) for s in stats))
print("all\t" + str(len(rows)) + "\t" + "\t".join(str(sum(tot[(p, s)] for p in parts)) for s in stats))
print("level 2 rows:", sum(1 for r in rows if r[8] == 2))
for i, r in enumerate(rows, 1):
    if r[6] != "match":
        print(f"A8-{i:03d}\t{r[6]}\t{r[0]}\t{r[1]}")
