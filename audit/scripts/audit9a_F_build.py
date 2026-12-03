"""[exp-Audit9a] fork F: assemble scratch/audit9a/part_F.csv and part_F_l2.tsv (rows written from my checks with
audit9a_F_sc3.py, audit9a_F_sc3_claims.py, audit9a_F_sg.py, audit9a_F_readme.py)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv

R = _AUDIT_ROOT
E, H3, HG, RM = "results/gpu0_rerun/effect.md", "results/gpu0_rerun/headline_S-C3.md", "results/gpu0_rerun/headline_S-G.md", "paper/figures/README.md"
TR = "results/rep_probes_sweep/test_results.csv (+ snapshot results_before_gpu0_rerun/rep_probes_sweep/)"
rows = []


def add(doc, loc, quoted, src, loc2, red, st, note, lvl, part):
    rows.append([doc, loc, quoted, src, loc2, red, st, note, lvl, part])


# ---------------- effect.md: Stage S-C3 sub-section and section 4
P = "effect.md"
add(E, "L104", "Stage S-C3 ... finished 2026-11-21 07:22", "results/rep_probes_sweep/REBUILT_FROM_VALID.txt; compare_S-C3.md L3; git",
    "finished / Built", "stage finished 07:14:57; headline_S-C3 written 07:18; 07:22:24 = commit e8f3440 of this write-up", "ambiguous",
    "07:22 is the write-up time, not the stage's end; predictions.tsv Q25 says 07:14; REPORT.md §5 also says 'finished at 07:22'", 1, P)
add(E, "L108", "Q25 tuned SAFE-MLP − STAC-Single matched pairs q=.25/.50: −1.0 [−5.8, +4.0] / +2.0 [−2.9, +6.8] → −2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7]",
    TR, "S1 global diff, diff_init_lo/hi", "−1.0 [−5.8, +4.0] / +2.0 [−2.9, +6.8] → −2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7] (after q=.50 diff = −7.6e-18)", "match", "", 1, P)
add(E, "L108", "yes — the mid-episode lead of 2 points is gone; Q25 holds as before", "predictions.tsv Q25 (threshold ≤ +3 points); test_results.csv",
    "Q25 prediction", "before +2.0 ≤ 3, after −0.0 ≤ 3 at q=.50; −1.0 / −2.0 at q=.25: holds before and after", "match",
    "the 'lead' of +2.0 was never resolved ([−2.9, +6.8])", 1, P)
add(E, "L109", "SAFE's own selection criterion −1.6 / +0.8 → −3.1 / −0.5; yes, sign at mid-episode", TR, "S3 global diff",
    "−1.6 / +0.8 → −3.1 / −0.5; sign + → − at q=.50", "match", "", 1, P)
add(E, "L110", "released configuration −0.6 / −1.3 → −3.4 / −4.7 [−9.5, −0.1]", TR, "reference rows diff, diff_init",
    "−0.6 / −1.3 → −3.4 / −4.7 [−9.5, −0.1] (scene level)", "match", "", 1, P)
add(E, "L110", "yes — at mid-episode the interval now excludes zero", TR, "reference q=.50 diff_init / diff_task; q=.25 diff_task",
    "scene-level [−9.5, −0.1] excludes 0; task-level [−9.6, +0.4] includes 0; at q=.25 the task-level interval now excludes 0 ([−5.9, −0.1], before [−4.4, +3.0])",
    "ambiguous", "'the interval' is the scene-level one only; the task-level interval at mid-episode includes zero (REPORT.md §2B says so); the q=.25 task-level crossing is not mentioned", 2, P)
add(E, "L111", "all twelve configurations (seed 0): above STAC-Single at q=.25/.50: 0 / 4 (by at most 2.0) → 2 / 2 (by at most 0.7 / 1.0)",
    "results/rep_probes_sweep/transparency_test_all_configs.csv (+ snapshot)", "diff > 0 per window", "0 / 4 (max +1.96) → 2 / 2 (max +0.71 / +0.98)", "match", "counts recomputed from the 12 per-config diffs", 2, P)
add(E, "L108-111", "Changed (DR1): yes in all four rows", TR, "one-decimal comparison", "every row differs at one decimal", "match", "", 2, P)
add(E, "L113", "The selected configuration is unchanged for two of the three rules", "results/rep_probes_sweep/selection.csv (+ snapshot)", "level global",
    "S1 lr1e-5_reg1e-1 = ; S2 lr1e-5_reg1e-3 → lr1e-5_reg1e-1; S3 lr1e-5_reg1e-3 =", "match", "", 1, P)
add(E, "L113", "per-fold choices changed in most folds", "selection.csv (+ snapshot)", "level per_fold",
    "10 of 15 fold choices changed (S1 4/5, S2 4/5, S3 2/5)", "match", "", 1, P)
add(E, "L114", "The 60 sweep trainings ran on CPU", "results/rep_probes_sweep/jobs_sweep.json; JOURNAL.md 2026-11-20 23:32 (6 CPU workers)", "len(jobs)",
    "60 jobs (12 configs × 5 folds, seed 0)", "match", "the test trainings of jobs_test.json are not counted in the 60", 1, P)
add(E, "L114", "they were repeated because their training rollouts changed with the re-run", "results/rep_probes_sweep/REBUILT_FROM_VALID.txt",
    "inputs", "inputs = campaign1_valid / campaign2_valid (17 of 4,182 SmolVLA outcomes changed, G2)", "match", "", 1, P)
add(E, "L123", "π0 (re-run started 2026-11-21 04:07", "logs/rollout/pi0_campaign3b_gpu1_w0.log", "first lines",
    "worker loop start 04:05:25, model ready 04:07:23, first episode 04:08:04", "match",
    "REPORT.md (header and §4/§5) says 04:05 for the same start: both readings defensible, the documents differ", 1, P)
add(E, "L123", "about 135 episodes per hour", "logs/rollout/pi0_campaign3b_gpu1_w0.log", "episode lines ('-> ... succ=')",
    "272 by 06:03 (141/h from 04:07:23), 466 by 07:22 (144/h)", "match",
    "'about'; slightly low against the log (139–144/h); JOURNAL 06:03 says 137/h, REPORT.md header says about 140", 1, P)
add(E, "L123-124", "Not yet rebuilt: ... all figures (S-G)", HG + "; git 52907a5 (2026-11-21 08:07)", "table",
    "S-G ran: 13 figures redrawn, 7 S-A figures byte-identical, only Fig. 19 (two files) pending π0", "wrong",
    "stale since 08:07 (the section was written at 07:22 and not updated after S-G); file header still says 'updated 05:57'", 1, P)
add(E, "L124-125", "hand-written validation notes results/perturb/validation.md and results/replan/validation.md (no script produces them) not yet rebuilt",
    "results/perturb/, results/replan/, results_before_gpu0_rerun/", "file existence", "absent from both rebuilt dirs; present in the snapshot", "match",
    "'no script produces them' not checked", 1, P)
add(E, "L125-126", "Both drafts are patched up to stage S-C3 (...); their remaining pending markers are the π0 checkpoint and the figures",
    "paper/A/draft.md, paper/B/draft.md (grep '[pending'); results/gpu0_rerun/drafts_patchlist_*.md exist", "markers",
    "A: π0 markers only (+1 '[pending re-run: …]'); B: 33 π0 markers and 1 '[pending re-run: figures, stage S-G]'", "match",
    "still literally true today; after S-G only one figure marker is left (in B)", 1, P)

# ---------------- headline_S-C3.md
P = "headline_S-C3.md"
add(H3, "L3", "before = results_before_gpu0_rerun/rep_probes_sweep/, after = results/rep_probes_sweep/ (REBUILT_FROM_VALID.txt)", "results/rep_probes_sweep/REBUILT_FROM_VALID.txt",
    "stage S-C3, failed steps 0, inputs = valid sets", "file present; inputs campaign1/2/4_valid, campaign6_valid, valid/J1–J6; pi0 not built (not used by the sweep)", "match", "", 1, P)
add(H3, "§1 L9-26", "selected configurations, 18 rows (rule × level × fold), before / after / changed", "results/rep_probes_sweep/selection.csv (+ snapshot)", "config",
    "all 18 rows identical to my rendering (10 changed: S1 seen_0,2,3,4; S2 global, seen_0,2,3,4; S3 seen_2,4)", "match", "", 1, P)
add(H3, "§2 L32-45", "14 rows: share ± sd seeds, STAC-Single, matched-pair diff [scene] [task], AUROC diff [scene] [task], before → after", TR,
    "share, sd_seeds, stac, diff*, auc_diff*", "all 14 rows × 22 numbers identical to my rendering at one decimal", "match", "", 1, P)
add(H3, "§2 L32-45", "changed (DR1): yes in all 14 rows", TR, "one decimal", "every row has at least one number changed at one decimal", "match", "", 2, P)
add(H3, "§2 claim-level column; §4 L58-69", "12 claim-level changes (sign / interval crossing zero) for the selected configurations and the reference", TR,
    "exact interval ends vs 0; sign at one decimal", "my mechanical check gives exactly the listed changes and no other",
    "match", "the '[task]' sign entries duplicate the point-estimate sign change (same estimate); 'positive → zero' = −7.6e-18", 2, P)
add(H3, "§3 L51-52", "transparency: min / median / max 55.6 / 58.6 / 59.7 → 55.2 / 58.7 / 61.4; 69.3 / 72.8 / 76.7 → 71.0 / 73.7 / 76.4; above STAC 0 (−0.8) → 2 (+0.7); 4 (+2.0) → 2 (+1.0)",
    "transparency_test_all_configs.csv (+ snapshot)", "share, diff (12 configs per window)", "identical (median = mean of 6th/7th)", "match", "", 2, P)
add(H3, "L54", "Collapse: 0 of 60 fold runs before → 0 of 60 after", "results/rep_probes_sweep/summary.md L51 (+ snapshot L51); transparency n_folds_collapsed", "",
    "0 of 60 in both; n_folds_collapsed sum 0 in both", "match", "", 1, P)
add(H3, "§4 L70-71", "transparency q=.25: 0 → 2 (the draft's 'never above' no longer holds); q=.50: 4 → 2; largest excess +2.0 → +1.0", "transparency_test_all_configs.csv", "",
    "0 → 2; 4 → 2; +1.96 → +0.98", "match", "", 2, P)
add(H3, "L73", "S1 global unchanged; S3 global unchanged; S2 global changed lr1e-5_reg1e-3 → lr1e-5_reg1e-1 (before S2 = S3, after S2 = S1)", "selection.csv", "",
    "as written", "match", "", 1, P)
add(H3, "L73", "every per-fold choice of S1 changed in 4–5 of 5 folds", "selection.csv", "per_fold",
    "S1 changed in 4 of 5 folds (seen_1 unchanged); S2 4 of 5; S3 2 of 5", "ambiguous",
    "'every' and '4–5' do not fit one rule: S1 is 4 of 5; if meant for all rules, S3 is 2 of 5", 1, P)
add(H3, "§5 L79-88", "Q25 inputs: 10 rows before / after minus STAC [scene], threshold ≤ +3.0", TR + "; predictions.tsv Q25", "diff, diff_init",
    "all 10 rows identical; threshold = Q25's 'not more than 3 points above'", "match", "", 1, P)

# ---------------- headline_S-G.md (five figures recomputed + checks)
P = "headline_S-G.md"
add(HG, "L44 (fig 8)", "values changed 28 / 40 (+6 counts); largest 2.2: misplacement 'no alarm before timer' 70.5 -> 72.6 %",
    "scratch/figg/figures_before/data vs paper/figures/data fig8_alarm_timing_by_type_values.csv", "own compare (audit9a_F_sg.py)",
    "28 / 40 value cells, 6 of 10 count cells; largest 2.16 pct_c_not_before_clock misplace 70.48 -> 72.64", "match", "", 2, P)
add(HG, "L46 (fig 10)", "206 / 264 (+99 counts); 6.3: first-call hidden state T1 at q = 0.25, 54.9 -> 48.6",
    "fig10_twins_values.csv before / after", "own compare", "206 / 264, 99 of 132 count cells; largest 6.27 hs0_logreg (first-call hidden state) T1_atrisk q025 54.88 -> 48.61",
    "match", "", 2, P)
add(HG, "L50 (fig 14)", "117 / 160 (+68 counts); 0.8: STAC-Single q = 0.50 (74.7 -> 75.5, lo 70.0 -> 70.8)",
    "fig14_matched_pairs_values.csv before / after", "own compare", "117 / 160, 68 of 240 count cells; largest 0.76 lo STAC-Single E q=0.5 69.99 -> 70.75 (value 74.72 -> 75.46)",
    "match", "", 2, P)
add(HG, "L51 (fig 15)", "5 / 12 (+3); drawn 48.5 -> 48.1, 60.5 -> 60.7, 74.7 -> 75.5", "fig15_levels_schematic_values.csv before / after", "own compare",
    "5 / 12 value cells, 3 of 6 count ('expected') cells; largest 0.736 L2_matched_pairs_q050 74.72 -> 75.46", "match", "", 2, P)
add(HG, "L54 (fig 18)", "78 / 195 (+4 counts); 1.3: m = 4 AUROC lo at 0.1 mm; ICC cross 0.45 -> 0.44 (0.1 mm), 0.36 -> 0.35, 0.22 -> 0.21, 0.18 -> 0.17",
    "fig18_scene_sensitivity_values.csv before / after", "own compare", "78 / 195, 4 of 39 count cells; largest 1.315 lo panel b m=4 0.1 mm 79.47 -> 78.15; ICC cross 0.4504->0.4394, 0.3606->0.3549, 0.2161->0.2132, 0.1777->0.1749",
    "match", "", 2, P)
add(HG, "L37-43 (figs 1-7)", "unchanged (csv + png byte-identical) | 0 | 0", "paper/figures vs scratch/figg/figures_before", "md5",
    "all seven csv and png byte-identical", "match", "", 2, P)
add(HG, "L3-4", "scratch/figg/figures_before/ = paper_before_gpu0_rerun/figures/", "diff -r -q", "", "identical (no difference)", "match", "", 1, P)
add(HG, "L55-56 (fig 19)", "π0 pending, not drawn (three_policies stops at build_time of the pending rep_pi0 summary; two_policies FileNotFound rep_pi0/campaign_A1_icc.csv)",
    "logs/figg/fig_three_policies.log, fig_two_policies.log", "tail", "StopIteration at the 'Built ' line; FileNotFoundError .../rep_pi0/campaign_A1_icc.csv", "match", "", 1, P)
add(HG, "L70", "Fig. 10 panel b: ... 48.6; was 54.9; at-risk counts 256 -> 252", "fig10_twins_values.csv", "n_disc_atrisk", "27 rows 256 before, 27 rows 252 after", "match", "", 2, P)
add(HG, "L92-93", "43 caption passages updated (figs 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21; none needed in fig 9)", "scratch/figg/readme_changes.tsv", "rows",
    "43 rows; figures 8,10–18,20,21 (none 9)", "match", "", 1, P)
add(HG, "L44-58, other figures (9, 11, 12, 13, 16, 17, 20, 21)", "values changed / largest change", "–", "–", "not recomputed (five figures chosen: 8, 10, 14, 15, 18)", "not-checked",
    "outside my sample; note fig 12's 'up to 10.8' is an interpolated frontier shift, the positional largest change in compare_values.csv is 17.6", 0, P)
add(HG, "L60", "Pixel share that differs ... 0.07 % (15) to 3.7 % (21)", "scratch/figg/pixdiff", "–", "not recomputed", "not-checked", "pixel comparison not redone", 0, P)

# ---------------- paper/figures/README.md: dated note
P = "paper/figures/README.md"
add(RM, "L3", "Note 2026-11-21 08:05 ([exp-FIG], stage S-G ...)", "git 52907a5", "commit time", "commit 08:07:31", "not-checked", "note time not in any result file; consistent with the commit", 0, P)
add(RM, "L6-8", "Redrawn (13): Figs. 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21 (A1 = 15, A7 = 11, A8 = 20, A11 = 12; B1 = 13, B2 = 20, B3 = 14, B4 = 10, B5 = 21, B6 = 8, B7 = 9, B8 = 17, B9 = 18, B11 = 16, B12 = 15)",
    "headline_S-G.md table; figure lists of paper/A/draft.md and paper/B/draft.md", "", "13 redrawn; every paper number maps as written", "match", "", 1, P)
add(RM, "L8-9", "Caption numbers that changed are updated below (43 passages; list in scratch/figg/readme_changes.tsv)", "scratch/figg/readme_changes.tsv; README", "",
    "43 rows; each 'new' text found verbatim in README", "match", "", 1, P)
add(RM, "L9-11", "Fig. 15's script asserted 48.5 / 60.5 / 74.7; its check values were updated to 48.1 / 60.7 / 75.5", "scripts/fig_levels_schematic.py vs scratch/figg/orig/", "EXPECTED",
    "orig 48.5 (hs0), comment states 60.5 / 74.7 before; current 48.1 / 60.7 / 75.5", "match", "", 1, P)
add(RM, "L11-12", "Figs. 1-7: regenerated from the rebuilt results, plotted-values csv and png byte-identical; files not replaced", "md5 paper/figures vs figures_before; logs/figg/fig_*.log",
    "", "byte-identical (csv and png); a log exists for each of the 7 scripts", "match", "", 2, P)
add(RM, "L13-16", "Fig. 19: neither script can omit π0; the fig19 files here are the build from BEFORE the GPU-0 re-run",
    "md5 of fig19_three_policies.*/fig19_two_policies.* vs figures_before; logs/figg", "", "png, pdf and csv of both byte-identical to the pre-re-run build; both scripts failed on rep_pi0", "match", "", 2, P)

# ---------------- README: 20 sampled passages (random.Random(20261121).sample(range(43), 20))
F = "paper/figures/data/"
S = [
    ("L111", "#1 fig 8", "'All failures' also contains 32 failures of type 'other'", "results/own/failure_types_t6_band_clock_reference.csv; " + F + "fig8", "stac_single other n_fail; ALL − four types", "32; 510 − 478 = 32", "match", ""),
    ("L154", "#5 fig 11", "472,406 pooled pairs, 8,600 same-task pairs (seen)", "results/own/audit/metrics_summary.csv; " + F + "fig11", "all40 seen q025: subset all pooled n_pairs; atrisk within", "472,406; 8,600", "match", ""),
    ("L155", "#6 fig 11", "451,170 pooled pairs, 43,428 same-task pairs (unseen)", "results/own/audit/metrics_summary.csv; " + F + "fig11", "all40 unseen q025", "451,170; 43,428", "match", ""),
    ("L197", "#11 fig 13", "STAC-Single same-task AUROC at q = 0.25 (69.9) and the first-call hidden-state probe, same-task (48.1)", "results/own/audit/summary.md 'libero_10 / seen'; metrics_summary.csv", "RUN; first call same-task", "69.885 → 69.9; 48.123 → 48.1", "match", ""),
    ("L202", "#12 fig 13", "d = +6.0 [+2.9, +9.5] points (18.7 % vs 12.7 %)", "results/rep/A3_fixture_shift.csv shifted/all; " + F + "fig13 panel c", "D1, DE, d, d_init", "+6.0 [+2.88, +9.52]; 18.72 vs 12.72", "match", ""),
    ("L211-212", "#13 fig 14", "48.4 [44.3, 52.6] at q = 0.05, 60.7 [56.1, 65.0] at 0.25, 75.5 [70.8, 80.0] at 0.50", "results/rep/A4_matched_pairs.csv stac_single E ALL; " + F + "fig14", "share, init_lo/hi", "48.40 [44.26, 52.64]; 60.67 [56.13, 65.00]; 75.46 [70.750, 80.049]", "match", ""),
    ("L221", "#18 fig 14", "From 50 to 10 steps before the event both series lie between 51 and 62 %", "results/rep/A4_event_aligned.csv ALL E; " + F + "fig14 panel b", "offsets −50..−10", "51.22 (TCE, −50) to 61.86 (STAC-Single, −20)", "match", "rest of the sentence (66 / 69 at the event; 76–80 / 70–78 after; 861 / 790 / 592 pairs) also matches"),
    ("L238", "#20 fig 15", "60.7 % at 25 % and 75.5 % at 50 % of the step limit", "results/rep/A4_matched_pairs.csv; " + F + "fig15", "L2_matched_pairs_q025 / q050", "60.672; 75.460", "match", ""),
    ("L257-258", "#22 fig 16", "At 10 %: monitor 47.9 (7.9 lost), earlier attempts + monitor 68.3 (9.7), threshold per k 71.8 (12.0), reference 75.9 (12.0)", "results/rep_decision/main.csv perfold; " + F + "fig16 panel a", "R1, R3, R4, R5 at 0.1", "47.91 (7.905); 68.27 (9.684); 71.81 (11.957); 75.87 (11.957)", "match", ""),
    ("L258-259", "#23 fig 16", "Realised test losses exceed the validation budget for several points (e.g. threshold per k at 7.5 %: 8.9 and at 10 %: 12.0; earlier attempts + monitor at 5 %: 6.3)", "results/rep_decision/main.csv perfold", "eval_lost", "R4 7.5 %: 8.893; R4 10 %: 11.957; R3 5 %: 6.324 (more points exceed: R0 at 2.5/5/7.5/15, R3 7.5, R4 5/15, R5 at every budget)", "match", "reworded passage; the monitor at 10 % (7.9) is within its budget, as the rewording implies"),
    ("L263", "#24 fig 16", "Its saving is similar after 0 or 1 failed earlier attempts (41.9, 39.8 %) and higher after 2 (54.6 %), while the share of successes it stops rises from 5.0 to 16.6 and 31.9 %", "results/rep_decision/by_k.csv R1 0.1 perfold k", "fail_saved, succ_lost", "41.87, 39.82, 54.62; 5.00, 16.55, 31.91", "match", ""),
    ("L268", "#25 fig 16", "(C2; 2,500 attempts, 1,710 successes, 790 failures;", "results/review_controls/summary.md C2 table L140-144; C2_all_five_attempts.csv", "n_succ", "1710 / 790 (n_succ 1710; 500 scenes × 5 attempts)", "match", ""),
    ("L282", "#27 fig 16", "57.3 / 8.4 at 0.1 mm", "results/review_controls/C1_gate.csv H2 (seeds 2, 3), >= 2 of 2 failed, 0.1 mm", "fail_avoided_count, succ_refused", "57.34 / 8.40", "match", ""),
    ("L297-298", "#30 fig 17", "M3+plan 52.4 / 54.5 / 57.2 / 58.9 / 60.7, M2 53.0 / 54.4 / 56.9 / 57.8 / 58.3", "results/pre_curve/points.csv curve N", "auroc", "52.39 / 54.51 / 57.19 / 58.91 / 60.68; 52.99 / 54.43 / 56.86 / 57.76 / 58.30", "match", ""),
    ("L300-301", "#31 fig 17", "M3+plan 57.5 / 58.5 / 59.1 / 60.1 / 60.7 (seed 0: 57.4), M2 56.6 / 57.1 / 57.6 / 58.7 / 58.3 (seed 0: 55.9)", "results/pre_curve/points.csv curve R", "auroc", "57.45 / 58.52 / 59.09 / 60.14 / 60.68 (57.37); 56.60 / 57.14 / 57.56 / 58.69 / 58.30 (55.89)", "match", ""),
    ("L311", "#34 fig 17", "light grey = displaced by 10 mm (58.8 / 62.9)", "results/perturb/S4_replicate_reference.csv via " + F + "fig17 ref rows", "10 mm m=1 / m=4", "58.83 / 62.89", "match", ""),
    ("L409-410", "#38 fig 20", "on the probes' pair set it gives nearly the same values, e.g. 70.4 / 60.7 / 64.8 / 79.2 / 58.4 at q = 0.25", "results/rep_decomp/summary.md 'STAC-Single (cumulative tce) on the probes' pair set'", "(a), (b), (d), (e), (g) q=0.25", "70.4 / 60.7 / 64.8 / 79.2 / 58.4 (all-pairs values 70.9 / 60.7 / ...)", "match", ""),
    ("L413-414", "#39 fig 20", "(b) − (a): −10.2 (STAC-Single), −11.0, −11.8, −6.3, −10.2 at q = 0.25 and −8.8, −7.8, −7.7, −4.9, −6.7 at q = 0.50", F + "fig20_decomp_values.csv (= results/rep_decomp/decomp_smolvla.csv)", "auroc_x100 b − a, detector order STAC, ActProbe, action-only, SAFE-MLP, SAFE-LSTM", "−10.20, −11.03, −11.79, −6.27, −10.24; −8.80, −7.77, −7.73, −4.87, −6.69", "match", "the (e) − (d) clause of the same sentence (row 40, not sampled) also matches: +15.12, +14.95, +12.91, +11.04, +16.22; +8.42, +11.86, +11.59, +13.32, +19.58"),
    ("L430-431", "#42 fig 21", "the sensitivity definition drops such re-closures (3,192 pairs, 442 failures, 194 successes)", "results/own/event_conditioned_B_auroc.csv population first_failed_grasp_excl_post_grasp, pairing task", "pairs, n_fail, n_succ (stac, k ≤ 0)", "3192, 442, 194", "match", ""),
    ("L434-435", "#43 fig 21", "At k = +1 to +3, R2 is 89.6-92.2 (STAC-Single), 90.1-91.5 (ActProbe) and 85.8-89.8 (SAFE-LSTM), but 71.0-75.6 (SAFE-MLP)", "results/own/event_conditioned_B_reference.csv R2, first_failed_grasp, k = 1-3", "auroc_x100 min-max", "89.63-92.16; 90.07-91.49; 85.80-89.83; 71.01-75.62", "match", "reworded passage ('SAFE-LSTM no longer far below') supported"),
]
for loc, tag, q, src, sl, red, st, note in S:
    add(RM, loc, q, src, sl, red, st, f"sample {tag} (readme_changes.tsv row; seed 20261121); " + note, 2 if tag in ("#39 fig 20", "#18 fig 14") else 1, P)

with open(f"{R}/scratch/audit9a/part_F.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"])
    for i, r in enumerate(rows, 1):
        w.writerow([f"A9-F{i:03d}"] + r)
from collections import Counter
c = Counter((r[9], r[6]) for r in rows)
for k in sorted(c):
    print(k, c[k])
print(len(rows))
