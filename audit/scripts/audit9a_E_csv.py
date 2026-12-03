"""[exp-Audit9a] fork E: assembles scratch/audit9a/part_E.csv (rounds/07/REPORT.md §10) from the table rows built by
audit9a_E_build.py and the statement rows below (values from boot_independent.json, my own runs in E_boot.json /
E_cmp.txt / E_pkl.txt).  env/bin/python -B scripts/audit9a_E_csv.py
"""
import csv
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
D = "rounds/07/REPORT.md"
P = "rounds/07/REPORT.md §10"
BJ = "results/method_own/boot_independent.json"
OWN = "scratch/audit9a/E_boot.json (scripts/audit9a_E_boot.py)"
rows = []


def add(loc, quoted, src, locator, red, st, note, lvl):
    rows.append([loc, quoted, src, locator, red, st, note, lvl])


add("L971", "Erratum after the close (2026-11-21 08:10)", "git log", "60a488a",
    "commit 60a488a 2026-11-21 08:10:16; boot_independent.md/.json committed 08:07:31 (52907a5) / 08:08:33 (ef070d4), run 07:59:07",
    "match", "the erratum follows its source", 1)
add("L973-974", "the own-rollout harness gives the four suites the same bootstrap draw (found by the second audit pass, §7)",
    "scripts/e3_eval.py L486; src/method_own/metrics.py L113-124; " + OWN, "coupled scheme",
    "MO.Boot(scene_task) with the default seed 20261118 in every (protocol, suite) cell, all cells 10 tasks x 50 scenes -> identical draws; "
    "my own re-implementation with exactly these draws reproduces all 502 four-suite quantities of RESULT.json I compared (points, scene and task intervals) with |diff| = 0",
    "match", "", 2)
add("L974-976", "recomputed from the saved scores with independent draws per suite ... registered intervals reproduced exactly first: maximal difference 0 over 26,578 numbers; no model scored",
    "scratch/boot/runs.pkl; results/method_own/eval/RESULT.json; " + BJ, "reproduction.coupled/panel",
    "own comparison (scripts/audit9a_E_pkl.py): runs.pkl 'coupled' panel vs RESULT.json panel view 'all': 26,578 numbers in each, same keys, max |diff| 0.0, no NaN mismatch",
    "match", "'no model scored' holds; the only fit is the 2-parameter Platt + task-prior calibration on saved val scores (stated in boot_independent.md), which my own re-implementation also needs and which reproduces the file exactly", 2)
add("L976", "Point estimates are unchanged", BJ + "; " + OWN, "reproduction.perm/panel.max_abs_diff_points",
    "0 (json); own perm and own independent schemes give the same points as the coupled one by construction (points do not depend on draws); own points = RESULT.json (|diff| 0)",
    "match", "", 2)
add("L976-977", "the frontier intervals were never affected", "scripts/e3_eval.py", "L745",
    "frontier bootstrap: MO.Boot(scene_task, seed=BOOT_SEED + 7 + si + (0 seen / 50 unseen)) -> a different seed per suite",
    "match", "code read, not recomputed", 1)
add("L977-978", "The tables of §5.11 keep the registered intervals", "rounds/07/REPORT.md L714-741; " + BJ, "quantities[*].scene/task.registered",
    "§5.11 difference table entries equal the registered intervals rounded (e.g. all_gbt − ActProbe (ens) seen [−0.98, +4.69] [−0.24, +4.39] -> [−1.0, +4.7] [−0.2, +4.4])",
    "match", "spot-checked against all ten non-frontier rows via the json 'registered' field", 1)
for r in json.load(open(RUN / "scratch/audit9a/E_tablerows.json")):
    loc, lab, quoted, src, locator, red, st, note, lvl = r
    add(loc, f"{lab}: {quoted}", src, locator, red, st, note, lvl)
add("L992", "None of the intervals printed in §5.11's two tables changes whether it includes zero", BJ + "; " + OWN,
    "quantities[...].zero_changes; scripts/audit9a_E_pkl.py (iii)",
    "the first table prints no intervals; second table: 40 non-frontier intervals (10 rows incl. the '+1.6 with its own' parenthetical x seen/unseen x scene/task): "
    "0 zero-inclusion changes under the file's 2,000-draw column, 0 under the file's 20-run mean, 0 under my own 30-run mean; frontier rows unaffected (L745)",
    "match", "over all 1,744 four-suite intervals of the panel 53 change (2,000 column) and 59 (20-run mean), as boot_independent.md says; none is printed in §5.11", 2)
add("L993-994", "(1) \"SAFE-MLP is 4.2 to 4.8 below, resolved over tasks against `all_gbt` only\" (quotation of §5.11 / verdict text)",
    "rounds/07/REPORT.md L797-799; " + BJ, "seen run25: d_safe_mlp of stac_single / all_stack / all_gbt",
    "quotation verbatim at L797-799; gaps +4.21 (STAC-Single), +4.42 (all_stack), +4.76 (all_gbt) to SAFE-MLP (ens): 4.2 to 4.8 (own points identical)",
    "match", "", 2)
add("L994-995", "task-level interval of all_gbt − SAFE-MLP is [−0.2, +8.9] with independent draws ([+0.5, +8.5] registered)",
    BJ + "; " + OWN, "seen,all_gbt,d_safe_mlp_run25.task",
    "file 2,000 [−0.241, +8.882] -> [−0.2, +8.9]; registered [+0.492, +8.485] -> [+0.5, +8.5]; own 30 runs mean [−0.28 (0.15), +9.04 (0.15)], |z| 0.27 / 1.04; own perm = file",
    "match", "the lower end is 1.9 MC sd below zero: 1 of my 30 runs excludes zero", 2)
add("L995", "not resolved over tasks against either of our variants (still resolved over scenes)", BJ + "; " + OWN,
    "seen d_safe_mlp_run25 of all_gbt / all_stack, task and scene",
    "task: all_gbt [−0.24, +8.88], all_stack [−0.84, +8.82] (own means −0.28 / −0.82); scene: all_gbt [+0.43, +8.89], all_stack [+0.09, +8.68] (own 30-run means +0.44 / +0.15; scene lower end <= 0 in 0 / 3 of my 30 runs)",
    "match", "resolved over scenes for all_stack only on the mean (+0.15, MC sd 0.13; 3 of my 30 runs include zero); firm for all_gbt", 2)
add("L995-996", "(2) The pooled advantage of `all_stack` with prior over ActProbe (+1.0)", BJ + "; " + OWN,
    "seen,all_stack,d_actprobe_paper_prior_vs_paper.point", "+0.969 -> +1.0 (own +0.969)", "match", "", 2)
add("L996", "is not resolved ([−0.1, +2.5] over tasks; registered [+0.1, +2.2])", BJ + "; " + OWN,
    "seen,all_stack,d_actprobe_paper_prior_vs_paper.task",
    "file 2,000 [−0.046274, +2.495734] -> [−0.0, +2.5] (boot_independent.md prints −0.05, rounded a second time to −0.1); registered [+0.137, +2.229] -> [+0.1, +2.2]; "
    "file 20-run mean −0.06 (0.03); own 30 runs mean [−0.06 (0.03), +2.42 (0.05)], |z| 0.31 / 1.45",
    "off-by-one-last-digit", "the lower end at one decimal is −0.0, not −0.1 (double rounding). 'not resolved' itself holds: the 2,000-draw end, the 20-run mean and my 30-run mean are all below zero, but only by about 2 MC sd (1 of my 30 runs excludes zero) — as 'at zero' as statement (3)", 2)
add("L997", "`all_gbt`'s (+1.5 [+0.2, +2.9]) is [resolved]", BJ + "; " + OWN, "seen,all_gbt,d_actprobe_paper_prior_vs_paper.task",
    "+1.458; file 2,000 [+0.214, +2.916] -> [+0.2, +2.9]; own 30 runs [+0.17 (0.04), +2.93 (0.05)]; 0 of 30 runs include zero (lowest lower end +0.08)",
    "match", "", 2)
add("L997-998", "(3) ActProbe's seed-mean deficit to the training-free score among same-task rollouts (−2.1) ends at zero ([−4.0, −0.1] in one run, upper end +0.03 ± 0.06 over twenty)",
    BJ + "; " + OWN, "seen,actprobe_seedmean,d_stac_single_run25.task",
    "point −2.134; file 2,000 [−3.978, −0.091] -> [−4.0, −0.1]; file 20-run upper mean +0.027, MC sd 0.059 -> +0.03 ± 0.06; own 30 runs upper mean −0.016 (sd 0.066), 19 of 30 runs exclude zero; z of the two 20/30-run means 2.4",
    "match", "'± 0.06' is the MC sd of one 2,000-draw run, not the standard error of the 20-run mean; 'ends at zero' is supported by both sets of runs", 2)
add("L998-1000", "Q47's parts keep their mechanical readings: (a) ActProbe ensemble [−0.2, +4.0], seed mean [+0.4, +4.7], SAFE-LSTM [+2.6, +13.9]; (c) +1.5 [+0.2, +2.9]; (f) −1.4 [−3.2, +0.6]",
    BJ + "; predictions.tsv Q47 (registered text, commit 9033e75)", "seen task intervals of d_actprobe_run25, d_actprobe_seedmean_run25, d_safe_lstm_run25 (all_gbt); d_actprobe_paper_prior_vs_paper; actprobe d_stac_single_run25",
    "file 2,000 / own: [−0.17, +4.00] / [−0.26, +3.98]; [+0.40, +4.73] / [+0.39, +4.72]; [+2.59, +13.88] / [+2.74, +13.95]; +1.458 [+0.21, +2.92] / [+0.17, +2.93]; −1.404 [−3.17, +0.60] / [−3.20, +0.63]. "
    "Mechanical readings against the registered text: (a) −1..+5 with task CI incl. 0: ensemble inside, seed mean outside (CI excludes 0), SAFE-LSTM outside (+8.5 > +5, CI excludes 0) — same as registered; (c) within ±2: inside; (f) below 0: inside",
    "match", "(b), (e) are frontier quantities (unaffected), (d) is the one-suite matched-pair panel (unaffected); not named by the erratum, consistent", 2)
add("L1000-1002", "The same coupling is in the task- and scene-level intervals of the development screen of §5.9 (four suites of 8 tasks × 40 scenes; not recomputed: development numbers)",
    "scripts/e3_screen.py L151, L241-244; " + BJ, "other_call_sites",
    "e3_screen.py L151 MO.Boot(scene_task) with the default seed per suite, mean over suites at L241-244; dev cells 8 tasks x 40 scenes per suite (json listing; rounds/07 L769)",
    "match", "code lines read by me; cell shapes taken from [exp-Boot]'s listing, not recounted", 1)
add("L1002-1003", "the rehearsal evaluation of round 8 and every single-suite analysis are not affected", "scripts/e3_eval_rim.py L457, L468; " + BJ, "other_call_sites",
    "e3_eval_rim.py calls MO.Boot(scene_task) at L457/L468 on one LIBERO-10 episode set per call (no mean over strata), so the same-index coupling cannot arise",
    "match", "logically true for any single-stratum analysis; I did not search all scripts myself beyond the listed call sites", 1)

with open(RUN / "scratch/audit9a/part_E.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"])
    for j, (loc, q, src, locator, red, st, note, lvl) in enumerate(rows, 1):
        w.writerow([f"A9-E{j:03d}", D, loc, q, src, locator, red, st, note, lvl, P])
from collections import Counter
print(len(rows), Counter(r[5] for r in rows), Counter(r[7] for r in rows))
