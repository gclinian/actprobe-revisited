"""[exp-Audit8] Re-check of the lines changed between b106d41 and 4b448ce (plus rounds/09 §1b and Q52 at b027bde).
Appends rows with part = recheck to results/audit/round-08.csv (ids A8-R01...). Values derived by the audit8_*
scripts and the lookups listed in round-08.md §7 (scratch/audit8/obs.py: unseen-task pair share and split;
loo percentile / median; ensemble vs seed-mean shifts from RESULT.json; round-7 vs_actprobe_seedmean)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv

R = _AUDIT_ROOT
RJ = "results/method_own/eval_rim/RESULT.json"
R7 = "results/method_own/eval/RESULT.json"
Q49 = "scratch/q49/jobs (audit8_q49_l2.py)"
Q50 = "scratch/q50/jobs (audit8_q50_l2.py)"
rows = []


def add(doc, loc, quoted, src, derived, status, note="", level=1, prev=""):
    rows.append([doc, loc, quoted, src, prev, derived, status, note, level, "recheck"])


R8 = "rounds/08/REPORT.md@4b448ce"
TOP = "REPORT.md@4b448ce"
PM = "paper/M/draft.md@4b448ce"
ST = "STATUS.md@4b448ce"
PT = "predictions.tsv@4b448ce"
RT = "results.tsv@4b448ce"
R9 = "rounds/09/REPORT.md@b027bde"
# rounds/08
add(R8, "L113", "no learned detector is resolved above ... (ours +0.5 [-1.1, +2.6], ActProbe -1.4, SAFE-LSTM -8.0)", "round-07b A7b level-2",
    "+0.549 [-1.1, +2.6]; -1.404; -8.0", "match", "resolves A8-028", 1, "A8-028")
add(R8, "L117", "audit note: 52.4 / 54.5 / 57.2 / 58.9 / 60.7 after the rebuild, the last doubling +3.5", "results/pre_curve/summary.md Curve N M3+plan",
    "52.4 / 54.5 / 57.2 / 58.9 / 60.7; 60.7 - 57.2 = +3.5", "match", "resolves A8-030 in this file (main text keeps 52.3 next to the note; Q48 planned_analysis and paper/B L604 still 52.3)", 1, "A8-030")
add(R8, "L195", "our model and ActProbe lose 8 points ..., the training-free score 6, SAFE-LSTM 3 (against the control with the same episodes removed)", Q49,
    "8.1 / 8.2 / 6.3 / 3.2", "match", "resolves A8-048", 2, "A8-048")
add(R8, "L248-250", "ActProbe's alarm is worth 3.0 to 7.9 points less decision value than our monitor's, with or without repairing its threshold", Q49 + "; " + Q50,
    "registered +7.29 / +3.03, standardised +7.87 / +4.41", "match", "", 2, "A8-064")
add(R8, "L250", "the one decision-value advantage that points the same way everywhere", Q50 + "; q50_task_standardised.md",
    "same sign on both benchmark means; per setting registered GR00T -0.1, standardised pi0 -1.0 (the next sentence lists GR00T -0.1)", "ambiguous",
    "A8-064 partly remains: 'everywhere' holds for the two benchmark means, not for every setting", 2, "A8-064")
add(R8, "L250-253", "resolved on our rollouts only: +7.3 [+0.8, +13.2] there and +3.0 [-0.6, +7.5] on the released data (per setting pi0 +1.2, OpenVLA +0.8, GR00T -0.1, pi0.5-S +5.8, multi-stage +7.4), after standardisation the interval includes zero in 10 of 20 draws",
    Q50 + "; round-07b A7b-057", "same; registered per setting +1.2 / +0.8 / -0.1 / +5.8 / +7.4; 10 / 20", "match", "", 2)
add(R8, "L253-255", "on our rollouts ActProbe is its three-seed ensemble (against the mean of its seeds the gap is +11.1), on the released data both ActProbe and our stack are means of three seeds' curves", R7 + "; q50_task_standardised.md C4",
    "vs_actprobe_seedmean unseen +11.10 [+3.35, +15.21]; C4: ActProbe seed mean of curves, 'stack evidence likewise'", "match")
add(R8, "L255-256", "The training-free score alone is +5.6 above ActProbe on our rollouts and +1.2 on the released data", Q49 + "; " + Q50,
    "+5.6 [-0.2, +11.3] (ensemble) / +1.19 [-2.2, +7.0] (seed mean), registered", "match", "", 2)
add(R8, "L259-262", "After standardisation level (-0.1 to +0.7); registered about 3 points above in decision value on seen tasks, resolved (+3.0 [+1.7, +4.6]; +3.1 [+0.5, +6.1]), and +1.7 / +1.8 on unseen tasks, not resolved", Q49 + "; " + Q50,
    "-0.12 / +0.73 / +0.13 / +0.50; +3.03 [+1.72, +4.62]; +3.11 [+0.48, +6.12]; unseen +1.7 [-1.9, +4.4] / +1.84 [-0.68, +2.76]", "match", "resolves A8-065", 2, "A8-065")
add(R8, "L263-266", "leave-one-out [+0.9, +6.6]: +1.5 is at the 9th percentile of its own bootstrap, whose median is +3.1; with the same episodes removed and no standardisation ActProbe's false-alarm rate is 43.8 %",
    Q50 + "; " + Q49, "point +1.453 at the 8.7th percentile, median +3.053; control fpr 43.79", "match", "", 2)
add(R8, "L272-274", "at 3 mm one rehearsal shows no gain (-1.5 [-5.8, +5.6]), three are 2.5 points better than one and not resolved above ActProbe, and in no condition is a decision-value gain over the alarm of ActProbe's seed ensemble resolved, even when the rehearsals cost nothing (-17.3 to +3.9, intervals reaching +13.6)",
    RJ + "; scratch/audit8/r1_l2.tsv", "-1.49 [-5.78, +5.58]; m3 - m1 +2.48 (primary; STAC +2.17); m3 primary vs ActProbe +3.54 [-2.52, +14.06]; free frontier -17.30..+3.94, largest upper end +13.64",
    "match", "resolves A8-098; 'not resolved above ActProbe' is the primary row (the STAC-evidence m = 3 row is resolved, +6.4 [+1.6, +12.7], as the verdict paragraph says)", 2, "A8-098")
add(R8, "L285 table", "exact, m = 4 charged -1,045", RJ, "-1045.49", "match", "resolves A8-073", 1, "A8-073")
add(R8, "L291 table", "10 mm charged -271", RJ, "-271.49", "match", "resolves A8-085", 1, "A8-085")
add(R8, "L311-312", "exact m = 1 with STAC-Single evidence: +10.5 inside a scoring fold, +12.3 across folds; the primary row +9.2 / +10.5, not uniformly in the method's favour", RJ,
    "+10.53 / +12.25; +9.15 / +10.50; 1 mm STAC +7.77 vs +7.37, 3 mm all_gbt -1.49 vs -1.89", "match", "resolves A8-097", 2, "A8-097")
add(R8, "L312-315", "against the mean of its seeds the free frontier is 5 to 8 points higher (exact m = 1 +3.9, m = 4 +9.1, 1 mm +2.8, 3 mm with three rehearsals +4.8)", RJ,
    "seed mean - ensemble shift: 5.17 (990-episode set), 8.24 (810), 8.15 (630), 6.04 (450), 10.68 (352, 10 mm subset); listed values +3.94 / +9.11 / +2.83 / +4.81", "match",
    "true for the listed rows and the table's rows; the 10 mm GPU-1 subset row (78 scenes, not in the table) is 10.7 higher", 1)
add(R8, "L315-318", "two tasks never seen in development hold 50 scenes each against 10 for the other eight, about 40 % of all pairs, ... at 3 mm -4.4 against ActProbe on those two tasks and +0.4 on the eight (exact twin: +8.5 / +9.6)",
    "scores/ (scratch/audit8/obs.py)", "50 / 10 scenes; pair share 39.1 % (exact m1), 39.6 % (3 mm); 3 mm all_gbt -4.41 / +0.43; exact m1 all_gbt +8.54 / +9.55", "match", "primary (all_gbt) rows", 2)
add(R8, "L318-319", "90 locked episodes of noise seed 1 are not used", "scores/episodes.tsv", "90 seed-1 episodes with in_E = 0, in no evaluated set", "match", "", 2)
add(R8, "L323-327", "3 mm off is worth about as much as a geometry predictor; ... does not move the decision frontier by an amount these 180 scenes can resolve; ceiling +1.3 to +3.4 with STAC-Single evidence (-1.4 to +0.6 with the evidence development preferred) and no resolved gain in decision value",
    RJ + "; scratch/audit8/r1_l2.tsv", "+1.27 vs geometry +1.39; 3 mm d STAC: STAC rows +1.27 / +2.38 / +3.42, primary -1.38 / +0.19 / +0.57", "match", "resolves A8-099", 2, "A8-099")
add(R8, "L332-334", "On our own rollouts ... no direction that tried to read more from a run than the training-free score reads has succeeded (on the released data the learned member helps where the released chunk statistic is weak, e.g. OpenVLA)",
    "round-07.csv A7-306; round-07b A7b-058", "own rollouts: not resolved above; released: OpenVLA +22.0", "match", "resolves A8-100", 1, "A8-100")
add(R8, "L367-369", "the exact-replicate set of the valid data (2,750 of the 3,000 valid LIBERO-10 records; the 250 seed-1 twins with shifted fixtures are excluded by design) holds 188 scenes with both outcomes (204 with all records)",
    "campaign10/selection.json; audit8_c10count.py; paper/A/draft.md L630", "n_records 3,000, n_inE 2,750, n_seed1_twins 250; 188; own count 204", "match", "", 2)
add(R8, "L395", "no resolved decision-value gain even for free (§7)", RJ, "all intervals include 0", "match", "resolves A8-112", 1, "A8-112")
add(R8, "L396-398", "points the same way on both benchmarks (+3.0 to +7.9; resolved on our rollouts only, and against different ActProbe aggregations, §6.3)", Q49 + "; " + Q50,
    "3.03-7.87; resolved own only; ensemble vs seed mean", "match", "resolves A8-113", 2, "A8-113")
add(R8, "L398-400", "(3) After per-task standardisation and with rehearsal, learned evidence is not above the training-free score; in the registered seen-task decision comparisons it is 3 points above it", Q49 + "; " + Q50 + "; " + RJ,
    "-0.1..+0.7; R1 all_gbt below STAC evidence; +3.0 / +3.1", "match", "resolves A8-114", 2, "A8-114")
add(R8, "L402-403", "D9 had one variant in round 7, D15 is not attempted", "rounds/07/REPORT.md §6", "D9, D14, D15 row: one variant / not attempted", "match",
    "resolves A8-115 (D14 is still not mentioned)", 1, "A8-115")
add(R8, "L425-428", "not resolved below any baseline on any metric or protocol of three benchmarks (several point estimates are below: decision value on seen tasks -0.5 and -1.3, same-task on SAFE's own benchmark -2.3, inside a scene -0.7) and ahead by 1 to 8 points where it is ahead, most on unseen-task decisions",
    "round-07 / 07b audits (A7b-057, A7-304, A7-311, A7b-055)", "-0.5 [-2.1, +1.4]; -1.3 [-4.6, +3.6]; -2.3 unresolved; -0.67; margins where ahead +0.8 (published) to +8.5 (SAFE-LSTM), largest over ActProbe +7.3 unseen decision",
    "match", "resolves A8-117. No resolved negative found in the audited files; the fixed-budget -2.0 / -1.6 (CV, at lower loss) has no interval. '1 to 8' rounds +0.8 and +8.5", 1, "A8-117")
add(R8, "§12 L437-441", "Totals: 206 statements - 160 match, 7 wrong, 3 off by one, 27 ambiguous, 0 without a source, 9 not checked (live quantities and plan estimates)", "results/audit/round-08.csv",
    "206 / 160 / 7 / 3 / 27 / 0 / 9", "ambiguous",
    "counts exact; of the 9 not-checked, 6 are live / plan / outside-source quantities, 1 historical statement, 1 qualitative sentence, 1 GPU-0 figure without a located source - 'live quantities and plan estimates' covers most, not all")
add(R8, "§12 L441-444", "75 statements recomputed: all 26 rehearsal rows (624 quantities, max difference 0.0), ten task-level intervals (all within MC error, largest gap 0.22 points), Q49 / Q50 / Q50b equal", "results/audit/round-08.md §3",
    "same", "match")
add(R8, "§12 L444-449", "Method checks all passed: one run, not resumed, frozen config unchanged since ce103d5 (script changed and committed 27 s before the run ...); locked set as stated; every record GPU 1; Q49, Q50, Q50b, DR-A1 / Q48, DR-B1 / Q51 committed before their first data; prediction texts byte-identical; verdict words agree",
    "results/audit/round-08.md §4", "same", "match")
add(R8, "§12 L450-456", "corrected: 8.1 / 8.2 / 6.3 / 3.2; two stale STATUS statements; -1,046 and -272 are -1,045 and -271; 52.4 not 52.3; scratch/lead/apply_audit8_fixes.py", "round-08.md §2; file listing",
    "same; the script file exists", "match")
add(R8, "§12 L457-466", "re-worded list: ... (intervals reach +13.6; 5 to 8 points higher against the mean of its seeds); +3.0, +3.1 resolved; 9th percentile; control 43.8 %", "as rows above",
    "+13.64; shift 5.2-10.7 over all rows (5.2-8.2 over the table rows); 8.7th percentile; 43.79", "ambiguous",
    "'5 to 8 points higher' as a general statement: the 10 mm GPU-1 subset row - the one that gives the -17.3 end of the range - is 10.7 higher")
add(R8, "§12 L467-469", "the two tasks new to the method are about 40 % of the pairs (-4.4 there, +0.4 on the other eight); open: Q52", "obs.py; predictions.tsv@b027bde", "39.6 %; -4.41 / +0.43; Q52 registered", "match", "", 2)
# REPORT.md
add(TOP, "L39-40", "no advantage over the training-free score among same-task rollouts once the signals are well defined, and one large effect that needs a simulator copy of the scene exact to about a millimetre",
    "round-07b; " + RJ, "own +0.5 [-1.1, +2.6]; exact +9.2 [+6.2, +14.5], 1 mm +7.8 [+1.8, +15.5], 3 mm -1.5", "match", "resolves A8-119", 2, "A8-119")
add(TOP, "L67-68", "ten of them with a serious attempt by the register's definition in round 7 (eleven after round 8's rehearsal evaluation); 84 distinct variants", "rounds/07 §6; A7-242",
    "10 / 11 / 84", "match", "resolves A8-126", 1, "A8-126")
add(TOP, "L80-82", "no resolved decision-value gain over the alarm of ActProbe's seed ensemble in any condition ... (-17.3 to +3.9, every interval including zero and reaching up to +13.6; 5 to 8 points higher against the mean of ActProbe's seeds)", RJ,
    "-17.30..+3.94; upper ends <= +13.64; seed-mean shift 5.2-10.7 over the conditions (10.7 for the 10 mm subset row that gives -17.3)", "ambiguous",
    "A8-129's 'no gain' is resolved; the new '5 to 8 points' does not cover every condition the sentence spans", 1, "A8-129")
add(TOP, "L82-84", "Two of the ten tasks, new to the method and 40 % of the pairs, pull the 3 mm result down (-4.4 there, +0.4 on the other eight)", "obs.py", "39.6 %; -4.41 / +0.43", "match", "", 2)
add(TOP, "L86-92", "43.8 % with the same episodes removed -> 13.9 %; +7.9 / +4.4; registered +7.3 [+0.8, +13.2] and +3.0 [-0.6, +7.5] - the latter not resolved; seed ensemble vs mean of seeds; after standardisation level; registered seen-task 3 points above",
    Q49 + "; " + Q50, "43.79 -> 13.94; +7.87 / +4.41; +7.29 / +3.03; -0.1..+0.7; +3.0 / +3.1", "match", "", 2)
add(TOP, "L98-99 (unchanged)", "a copy of the scene has to be right to about a millimetre to help, and even then it does not move the decision frontier", RJ,
    "1 mm -5.4 [-15.2, +1.9]; exact m4 +3.9 [-2.8, +13.6]", "ambiguous", "A8-131 remains: the sentence was not changed ('does not move' not established)", 1, "A8-131")
add(TOP, "L100-105", "not resolved below any published detector on any metric or protocol (some point estimates are below), ... ActProbe on unseen-task decisions (+3.0 to +7.9, resolved on our rollouts only) and on the same-task metric of its own data, SAFE among same-task rollouts of our data (not on its own benchmark), training-free on pooled metrics and about 3 points of decision value on seen tasks; +0.8",
    "round-07 / 07b audits; " + Q49 + "; " + Q50, "as §11 row; +8.5 [+3.7, +13.2] vs SAFE-LSTM own; -2.3 / +6.3 on SAFE's benchmark; +3.0 / +3.1; +0.81", "match", "resolves A8-132", 1, "A8-132")
# paper M
add(PM, "L12", "The released-data numbers in this draft come from ActProbe's released data, from CPU fits ... and ActProbe trainings valid after the GPU-0 re-run", "round-07.csv A7-292", "336 / 336, 58 / 58 bit-identical", "match", "resolves the stale Status line (observation 8)")
add(PM, "L20", "Abstract (draft; released-data numbers as of 2026-11-20 09:24, own-rollout and round-8 sentences added 2026-11-21 05:53)", "git log", "4b448ce 05:54:24", "match", "resolves observation 8")
add(PM, "L40-42", "3.0 to 7.9 points more ... on both benchmarks, re-calibrated or not (resolved on our rollouts only; against the probe's seed ensemble there and the mean of its seeds on the released data)", Q49 + "; " + Q50,
    "3.03-7.87; resolved own only; aggregations as stated", "match", "resolves A8-136", 2, "A8-136")
add(PM, "L44", "gives no resolved decision-value gain; it failed its registered test", RJ, "all intervals include 0; DR-R1 not met", "match", "resolves A8-137", 1, "A8-137")
add(PM, "L129", "it costs our model and ActProbe 8 points of frontier level, the training-free score 6 and SAFE-LSTM 3", Q49, "8.1 / 8.2 / 6.3 / 3.2", "match", "resolves A8-140", 2, "A8-140")
# STATUS
add(ST, "L3, L5", "Updated 05:54; Current state (05:54)", "git log", "4b448ce 05:54:24", "match", "resolves A8-143", 1, "A8-143")
add(ST, "L12-14", "+1.9 [-1.0, +5.0], +3.8 [+1.9, +6.5]; same-task +2.5 / +6.3; decision value +1.5 [-0.8, +4.4] seen, +3.0 [-0.6, +7.5] unseen; SAFE tie / +5.3 [-2.7, +18.0]",
    "A7-257, A7-258, A7-304; " + Q50, "same", "match", "", 2)
add(ST, "L15-17", "73.0 / 72.5 / 71.1 (seed ensemble) / 64.5; +1.5 [+0.4, +2.6]; -0.5; +7.3 [+0.8, +13.2]; +3.0 [+1.7, +4.6]", "round-07b A7b-076", "same", "match")
add(ST, "L18-21", "+9.2 [+6.2, +14.5], 1 mm +7.8, 3 mm -1.5 (three +3.5 [-2.5, +14.1]); no resolved decision-value gain; charged -249 to -1,053", "scores/; " + RJ,
    "+9.15 / +7.77 / -1.49 / +3.54; all intervals incl. 0; -248.96..-1052.65", "match", "resolves A8-147", 2, "A8-147")
add(ST, "L22-24", "Q49 refuted; Q50 holds on unseen, Q50b fails on seen; twelve directions, eleven serious", "predictions.tsv; rounds/07 §6", "same", "match")
add(ST, "L26-27", "Campaign 10 (2,696 episodes) prepared; campaign 9 (7,000 episodes) prepared; neither starts before the re-runs", "campaign10/plan.jsonl; campaign9/plan.jsonl; STOP files",
    "2,696; 7,000; STOP present, launch needs RERUNS_DONE", "match", "resolves A8-150", 2, "A8-150")
add(ST, "L29", "6 open: Q26 holds, Q27 numbers in (inside both ranges)", "predictions.tsv@HEAD Q26, Q27", "Q26 'holds on all three'; Q27 '(a) holds; (b) holds'", "match")
add(ST, "L30-32", "7 closed 02:02 (tag round-07). 8: results written and audited (206 statements: 7 wrong, 3 off by one, 27 ambiguous - corrections applied, re-check pending)", "git tag; round-08.csv",
    "tag present; 206 / 7 / 3 / 27", "match", "resolves A8-153 (R1 no longer 'waits')", 1, "A8-153")
add(ST, "L35-37", "1,148 trainings; 23 validation units; 17 of 4,182; 0 of 500; pi0.5 valid set 1,500: 76 of 1,069 differ, failure rate 9.4 %; G4 inside all ranges; 150 probes",
    "effect.md; JOURNAL L1204; headline_S-E.md §4; predictions.tsv G4", "same; 76 / 1,069 = 7.1 %; 9.4 % [8.0, 11.0]; G4 'holds: every value inside its range'", "match",
    "the pi0.5 numbers left not-checked in A8-155 are now found in headline_S-E.md")
add(ST, "L38", "rebuild stages S-A, S-B, S-C1, S-C2, S-D and S-E (05:5x-06:2x, [exp-G0E]; no GPU-0 violation)", "git log", "S-D 05:31:09-05:41:49 (e1614f3, b99f411); S-E 05:42:20-05:51:30 (8f2b362, 460ecda)",
    "wrong", "the times are 05:31-05:51; '06:2x' lies after the block was written (05:54). 'no GPU-0 violation' not checked")
add(ST, "L40-42", "pi0 re-run started 04:07; about 135 episodes/h, 1,074 + 273 episodes and two LeRobot evaluations; 10.9 GB on GPU 1", "pi0_rerun_plan.md",
    "1,074 found; rate, 273, 10.9 GB not looked up", "not-checked", "live / plan quantities")
add(ST, "L45-50", "about 13 GB of GPU 1 free; Agents running: none; Disk 68.5 GB of 80 (projected about 77 GB)", "-", "live", "not-checked", "live quantities")
# predictions.tsv
add(PT, "prediction columns (all rows)", "unchanged by 4b448ce", "git diff b106d41 4b448ce (audit8 per-cell comparison)", "only Q46 outcome, Q49 outcome, Q49 verdict, Q50b outcome changed; Q46 verdict ends with a trailing-space edit only", "match", "", 1)
add(PT, "Q46 outcome", "free frontier against the alarm of ActProbe's seed ensemble at or below zero in every row except exact m = 4 with all_gbt (+3.9 [-2.8, +13.6]) and one auxiliary row (+0.1); against the mean of ActProbe's seeds 5 to 8 points higher (exact m = 1 +3.9, m = 4 +9.1, 1 mm +2.8, 3 mm m = 3 +4.8); the two tasks never seen in development about 40 % of the pairs (3 mm: -4.4 there, +0.4)",
    RJ + "; obs.py", "+3.94; +0.09; listed +3.94 / +9.11 / +2.83 / +4.81 (shift 5.2-8.2 on these rows); 39.6 %; -4.41 / +0.43", "match", "resolves A8-166; '5 to 8' holds for the listed rows (10 mm subset row 10.7)", 2, "A8-166")
add(PT, "Q49 outcome", "against the control all_gbt loses 8.1 points, ActProbe 8.2 (48.9 -> 40.7), STAC-Single 6.3 (55.0 -> 48.7), SAFE-LSTM 3.2", Q49, "8.08 / 8.20 / 6.26 / 3.23", "match", "resolves A8-171", 2, "A8-171")
add(PT, "Q49 verdict", "costs our model and ActProbe 8 points, the training-free score 6 and SAFE-LSTM 3 on unseen tasks", Q49, "same", "match", "resolves A8-172", 2, "A8-172")
add(PT, "Q50b outcome", "(g) +1.5 [+0.9, +6.6] (registered +1.5; the point is at the 9th percentile of its own bootstrap, median +3.1: an unstable interval, not a resolved effect)", Q50,
    "+1.453; 8.7th percentile; median +3.053", "match", "", 2)
add("predictions.tsv@b027bde", "Q52 (plan only)", "hypothesis, prediction (a)-(f), planned analysis; registered 05:54 before any ensemble number", "git log; scratch/q52/jobs; Q50 / A7 audits",
    "row first committed b027bde 05:54:51; first file of scratch/q52/jobs 05:57:14, scripts/q52_run.py created 05:56:52 and committed 05:57:15 (b7f2438); references +3.0 [-0.6, +7.5], +1.5 [-0.8, +4.4], +6.3 [+3.2, +9.9], +3.8 [+1.9, +6.5] equal the audited values; consistent with rounds/09 §1b",
    "match", "commit column 4b448ce = HEAD at writing (the project's convention)")
# results.tsv
add(RT, "q49 row", "our model and ActProbe lose 8 points, STAC-Single 6, SAFE-LSTM 3; n_episodes 4000; registered at cf79c36; results committed at 7235deb", Q49 + "; git log",
    "8.1 / 8.2 / 6.3 / 3.2; 4,000 test-fold episodes; cf79c36 / 7235deb", "match", "resolves A8-183, A8-184, A8-185", 2, "A8-183, A8-184, A8-185")
add(RT, "q50 row", "replicates in sign and at about half the size (+4.4 against +7.9), with an interval including zero in half of the draws; registered at c8eb8b1; results at 91cfd1d", Q50 + "; git log",
    "+4.41 vs +7.87; 10 / 20; c8eb8b1 / 91cfd1d", "match", "resolves A8-187", 2, "A8-187")
add(RT, "rim_locked_scenes_R1 description", "one rehearsal shows no gain and three are 2.5 points better than one (not resolved above ActProbe); no resolved decision-value gain over the alarm of ActProbe's seed ensemble (5 to 8 points higher against the mean of its seeds); results committed at f066b30",
    RJ, "+2.48; m3 primary +3.54 [-2.52, +14.06]; shift 5.2-10.7 over all rows; f066b30", "ambiguous",
    "A8-189's wording is resolved; '5 to 8 points higher' for all rows: the 10 mm subset row (whose -17.3 is quoted in the key_metric) is 10.7 higher", 1, "A8-189")
# rounds/09
add(R9, "§0 (unchanged)", "as audited", "round-08.csv A8 rounds/09 row", "unchanged since b106d41", "match")
add(R9, "§1b L31-37", "own-rollout comparisons use ActProbe's three-seed ensemble, released-data comparisons the mean of three seeds' results (ActProbe and our stack alike); on the locked scenes the ensemble is 5 to 8 points stronger in the decision frontier; expect margins to shrink by 1 to 4 points and the unseen-task advantage to lose its sign certainty",
    R7 + "; q50_task_standardised.md C4; " + RJ, "conventions as stated; shift 5.2-10.7 over all R1 rows (5.2-8.2 over the table rows); expectation consistent with Q52 (a)-(f) ranges", "ambiguous",
    "same '5 to 8' caveat (10 mm subset row 10.7); plan text otherwise consistent with Q52")

with open(f"{R}/results/audit/round-08.csv", "a", newline="") as fh:
    w = csv.writer(fh)
    for i, r in enumerate(rows, 1):
        w.writerow([f"A8-R{i:02d}"] + r[:4] + [("re-checks " + r[4]) if r[4] else "-"] + r[5:])
from collections import Counter
c = Counter(r[6] for r in rows)
print(len(rows), dict(c))
for i, r in enumerate(rows, 1):
    if r[6] != "match":
        print(f"A8-R{i:02d}", r[6], r[0], r[1])
