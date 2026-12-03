"""Round-2 audit pass 2A, fork G3: REPORT.md section 3 (P1-P14 table, lesson bullets), P13/P14 cells of
predictions.tsv, the changed results.tsv row, and the seven embedded figures. Values were computed in this
session from the primary files (commands recorded in the method/source columns); figures were opened and read.
Writes scripts/audit_r02b_g3_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
R = [
    # ---- section 3 intro and table
    ("§3 intro", "Each prediction was committed to predictions.tsv before the experiment that tests it", "before the experiment",
     "git log -S per prediction; first episode times", "P1 13:04:33 < smoke 14:10; P3-P8 14:55:15 < arm A 15:12; P9 15:11:30 < arm S 18:39; P10 16:40:48 < smoke 18:37; P11-P13 17:48:33 < arm L 18:42; P14 00:28:55 (episodes recorded 2026-11-19, analysis outputs from 00:30:24)",
     "imprecise", "true for P1-P13; for P14 the episodes predate the prediction, only the analysis follows it. Proposed: '…before the experiment that tests it (for P14, whose episodes come from the earlier run, before any analysis of them)'"),
    ("§3 P1", "17–20 succeed | 20 of 20 | holds", "20/20", "data/c3_smoke_A_nas16/episodes.jsonl", "20 of 20 succeed", "match", ""),
    ("§3 P2", "changes success by at most 2 of 20 | 17 against 20 of 20 | fails", "17 vs 20", "data/c3_smoke_B_nas8/episodes.jsonl", "17/20; failures (3,0) (4,1) (9,0) = P2 result cell", "match",
     "the TCE part of P2 holds; the table shows only the success part, which the verdict judges (consistent with predictions.tsv)"),
    ("§3 P3", "arm A 94–99 %; arm B 84–95 % and at least 3 points below arm A on the same scenes", "short form", "predictions.tsv P3", "P3 also requires 'a paired interval that excludes 0'", "imprecise",
     "add '(paired interval excluding 0)' so the pending verdict is judged on the registered wording"),
    ("§3 P4", "In each Cosmos3-Edge arm the three hardest tasks hold at least 60 % of the failures", "short form", "predictions.tsv P4", "same", "match", ""),
    ("§3 P5", "pooled 40–62 unchanged; 55–80 pooled and 50–68 same-task after re-normalisation", "short form", "predictions.tsv P5", "same (evaluability rule omitted)", "match", ""),
    ("§3 P6", "consistency error of failures / successes at least 1.5 in arm B; magnitude ratio 0.85–1.05; cumulative … at least 60 at half the episode", "short form", "predictions.tsv P6",
     "P6 also requires 'and >= 1.3 in arm A'", "imprecise", "add 'and at least 1.3 in arm A'"),
    ("§3 P7", "not established above the lookup table, nor above STAC-Single among same-task rollouts", "short form", "predictions.tsv P7", "same (both arms; >= 30 failures)", "match", ""),
    ("§3 P8", "best label-free detector same-task at most 64 in the first quarter, at least 62 at half the episode in arm B", "short form", "predictions.tsv P8", "same ('in both arms' for the first part)", "match", ""),
    ("§3 P9", "69.6 %, 0.93 | holds", "69.6 %, 0.93", "data/smolvla_campS_nas10 + earlier seed-0 cohort (round-02.csv O-007..O-009)", "348/500 = 69.6 %, Spearman 0.927; 69.6 ∈ [64.8, 76.8], 0.93 ≥ 0.7", "match", "re-derived in pass 1"),
    ("§3 P10", "17 of 20 | holds", "17/20", "data/lw_smoke (round-02.csv O-011)", "17/20 ∈ [16, 20]", "match", ""),
    ("§3 P11", "90.0 %; 0.8 points; 68 % | holds", "90.0/0.8/68", "data/lw_campL_nas10 (O-014, O-015)", "450/500 = 90.0 %; 446/500 = 89.2 % → 0.8; top three 34/50 = 68 %", "match", ""),
    ("§3 P12", "73.2; 72.6 and 45.6; 39.5 and 34.8 | fails", "fails", "round-02.csv F3 rows (bundled detector, STAC all episodes)", "73.2 ∉ [40, 62]; 72.6 ∈ [55, 80], 45.6 ∉ [50, 68]; 39.5 ∉ [50, 70], 34.8 ∉ [50, 66]", "match", ""),
    ("§3 P13 result", "0.82 and 0.97", "0.82 / 0.97", "results/an/lwL_env7/signals.csv (ratio, direction rows)",
     "TCE whole-episode 0.824 (early 0.785); ACM early 0.967, whole-episode 0.934", "imprecise",
     "the cell mixes a whole-episode TCE ratio with an early-window ACM ratio. Proposed: '0.82 (whole episode; 0.79 early) and 0.97 (early; 0.93 whole episode)'; both ACM values are inside 0.75–1.0"),
    ("§3 P13 rest", "+12.2 [+5.2, +19.5] with the paper's window, +4.9 [−2.5, +12.3] with the label-free one; 68.1 | mixed", "mixed", "round-02.csv F2 rows", "values re-derived in pass 1; 'not above lookup' fails/holds by window; 68.1 > 68", "match", ""),
    ("§3 P14 prediction (short form)", "early consistency-error ratio at least 1.2, same-task 58–75; shipped π0 detector better than on SmolVLA (same-task 58–72); trained ActProbe same-task 60–72, not above STAC-Single, less than 6 points above the lookup table",
     "short form", "predictions.tsv P14", "omits (a) ACM ratio 0.90–1.02 with same-task < 45, (b) pooled 62–82 and re-normalisation change < 5", "match",
     "acceptable short form; the omitted parts are judged in predictions.tsv"),
    ("§3 P14 result", "1.11 and 60.2; 56.6 (SmolVLA 62.1); 57.0, −1.9 [−8.9, +6.1], −0.5", "see text",
     "results/an/pi05_lw/signals.csv; results/an/transfer/pi0_bundled__pi05_lw.csv (3 models, norm src, full); results/an/pi05_lw/metrics.csv (15 runs, pair-pooled) and bootstrap.csv",
     "TCE early ratio 1.108, same-task 60.23; shipped src full same-task mean 56.57 (runs 56.72/59.55/53.45); in-domain same-task 2255.5/3957 = 57.00; STAC 777/1319 = 58.91 → diff −1.91 [bootstrap −8.9, +6.1]; ActProbe 23962/31632 = 75.752 − lookup 8039.5/10544 = 76.247 → −0.495",
     "match", ""),
    ("§3 P14 verdict 'mixed'", "mixed", "mixed", "P14 prediction wording, numbers above",
     "(a) TCE ≥ 1.2 FAILS (1.11), TCE same-task 58–75 holds (60.2), ACM 0.90–1.02 holds (0.95), ACM same-task < 45 FAILS (45.5); (b) better than SmolVLA FAILS (56.6 < 62.1), same-task 58–72 FAILS, pooled 62–82 holds (73.3), re-norm change < 5 holds (+3.7); (c) same-task 60–72 FAILS (57.0), not above STAC holds, − lookup < +6 holds (−0.5)",
     "match", "6 of 11 parts hold, 5 fail; 'mixed, mostly weaker than predicted' is what the numbers say"),
    # ---- lesson bullets
    ("§3 bullets heading", "What the failed predictions taught: (P2, P12, P13, P14)", "failed", "§3 table verdicts", "P13 and P14 are 'mixed', not failed", "imprecise",
     "write 'What the failed or partly failed predictions taught'"),
    ("§3 bullet P2", "Cosmos3-Edge does not fully [tolerate a shorter horizon]", "17 vs 20", "smoke files", "3 of 20 lost; Fisher p ≈ 0.23 (predictions.tsv)", "match",
     "'does not fully' is supported only weakly (n = 20, not significant); arm B (pending) will settle it"),
    ("§3 bullet P12", "pooled number high for a reason unrelated to the action stream (task prior; the two policies find the same tasks hard); consistency signal reversed", "task prior",
     "round-02.csv F3 rows: zeroed 71.6 vs 73.2; Spearman 0.79; TCE ratio 0.79/0.82 < 1", "supported", "match", ""),
    ("§3 bullet P13", "'not above the lookup table' fails with the paper's metric and holds with a label-free window", "fails/holds", "round-02.csv F2 rows", "+12.2 [+5.2, +19.5] vs +4.9 [−2.5, +12.3]", "match", ""),
    ("§3 bullet P14 / P14 verdict last sentence", "In the first quarter of the episode it is the hardest of the three VLAs; the detector's pooled score there is again the task prior", "hardest",
     "pi05_lw / pi0_released / smolvla_lw / smS_env7 metrics and bootstrap; transfer files",
     "point estimates are lowest for π0.5 (in-domain same-task 57.0 vs π0 65.1, SmolVLA 69.4, arm S 72.9; TCE same-task 60.2 vs 65.1/69.9/72.6; shipped detector same-task 56.6 vs arm S 62.1, earlier SmolVLA 60.0), but π0.5's interval [48.1, 66.0] contains π0's 65.1, and the set is partial and unbalanced (task 8 = 137 of 597 episodes, 63 of 108 failures). Pooled task prior: 73.3 vs 72.2 with action inputs zeroed",
     "imprecise",
     "'hardest' is not established. Proposed: 'In the first quarter of the episode it has the lowest same-task values of the three VLAs (57.0 against 65.1 and 69.4; interval [48.1, 66.0], partial and unbalanced set); the detector's pooled score there is again mostly the task prior (73.3, of which 72.2 remains with the action inputs zeroed)'"),
    # ---- predictions.tsv P13 / P14 / results.tsv
    ("predictions.tsv P13 verdict (corrected 22:23)", "TCE ratio over whole episodes 0.82, inside 0.8-1.5 (0.79 early); in both the direction is reversed; ACM holds; lookup part fails/holds by window; same-task 68.1 misses 68 by 0.1",
     "MIXED", "results/an/lwL_env7/signals.csv; round-02.csv", "0.824 / 0.785; ACM 0.967; +12.2 / +4.9; 68.13", "match", "the correction from pass 1 is applied correctly"),
    ("predictions.tsv P13 result (corrected)", "0.82 over whole episodes … 0.79 early … 0.93 before median success; without gripper 0.65 / 0.59; same-task 34.7; ACM 0.97 (29.9 / 12.3)",
     "see text", "lwL_env7 / lwL_env6 signals.csv", "0.824, 0.785, 0.928, 0.651, 0.589, 34.72, 0.967, 29.87, 12.27", "match", ""),
    ("predictions.tsv P14 registration", "registered 00:28 before any signal or detector result on this subset", "00:28",
     "git log 6dbab50 (00:28:55); mtimes results/an/pi05_lw/* (earliest analysis output signals.csv 00:30:24), data/an/pred/pi05_lw 00:40:27, results/an/transfer/*pi05* 00:40:46-00:46:42; before 00:28 only features_check.json (counts, committed 14:28 / 15:45 on 2026-11-20) existed; JOURNAL 00:30 [exp-an] launch",
     "no pipeline signal/detector output for pi05_lw existed before 00:28:55", "match",
     "the counts the prediction uses (597, 108, task counts) were known from features_check.json, which is legitimate; analyses of this data in the earlier run (2026-11-17) were not inspected"),
    ("predictions.tsv P14 result", "597 / 108 (81.9 %), task 8 63 of 108; (a) 1.11 / 60.2, ACM 0.95 / 45.5, before median TCE 2.56 / 83.6, ACM 0.95 / 13.5, whole-episode 3.49; (b) 73.3 / 56.6, zeroed 72.2 / 50.0, re-norm 75.6 / 60.3 (+3.7), lookup 74.3, STAC 57.1 / 60.2; (c) 75.8, 76.2, −0.5 [−5.4, +5.0], label-free −3.5 [−8.6, +1.6]; 57.0 [48.1, 66.0], 58.9, −1.9 [−8.9, +6.1]; F1 44.5 ± 11.3",
     "see text",
     "features metrics_logs (597 lines, 108 failures, gpu '1' ×597); pi05_lw signals.csv; transfer/pi0_bundled__pi05_lw.csv; metrics.csv; bootstrap.csv",
     "597/108 = 81.9 %, task 8 = 63; 1.108/60.23, 0.947/45.46, 2.560/83.58, 0.952/13.53, whole 3.486; src full 73.29 ± 1.06 / 56.57 ± 2.49, zeroed 72.16 / 50.00, dst 75.61 / 60.27 (+3.70), lookup 74.29, STAC 57.12 / 60.23; 75.752 / 76.247 / −0.495 [bootstrap point]; 57.00 [48.11, 65.97]; 58.91; F1 44.49 ± 11.32",
     "match", "label-free −3.5 [−8.6, +1.6] and the −0.5 interval are checked by fork G1 (window rows / bootstrap)"),
    ("predictions.tsv P14 verdict", "MIXED, mostly weaker than predicted … ACM same-task AUROC 45.5 misses 'below 45' by 0.5 … re-normalisation changes same-task by +3.7 (< 5, holds)",
     "MIXED", "numbers above", "45.457 − 45 = 0.46 ≈ 0.5; 60.27 − 56.57 = 3.70", "match", "last sentence ('hardest of the three VLAs'): see the §3 bullet row (imprecise)"),
    ("results.tsv row 13 (changed)", "success 90.0 % (450 of 500; 446 within 520 steps)", "450 / 446", "data/lw_campL_nas10/episodes.jsonl", "450/500; 446 with first_success_step < 520", "match", "pass-1 correction applied correctly"),
    # ---- figures
    ("Figure 1 (F2_auroc_bars.png) caption", "Cross-validated early-detection AUROC per policy with 95 % intervals over (task, initial state) groups. The two right-hand groups compare rollouts of the same task only.",
     "caption", "figures/F2_auroc_bars.png (opened), F2_auroc_bars.csv",
     "figure: protocol B seen tasks, official window, pair-pooled, [init] 95 % bootstrap; 5 detector groups × 7 policies; Cosmos3-Edge A 'partial 200/500' and B 'partial 180/500' labelled in legend and shown as n/a (2 / 12 failures); π0.5 labelled 'partial 597 of 1,500'; bar heights equal the csv (e.g. π0.5 75.75 / 76.25 / 67.73 / 57.00 / 58.91; Light-WAM 82.77 / 70.54 / 57.83 / 68.13 / 36.44)",
     "match", "minor: y-axis starts at 25, so Light-WAM's STAC same-task lower bound (24.2) is clipped at the axis; caption could add 'protocol B, seen tasks'"),
    ("Figure 2 (F3_f1_tdet.png) caption", "The paper's F1–timeliness curve (threshold sweep; circle = α 0.15)", "caption", "figures/F3_f1_tdet.png (opened), F3_f1_tdet.csv; results/an/lwL_env7/alpha_sweep.csv",
     "figure has two panels (ActProbe, STAC-Single), 5 policies (no Cosmos3 series, not mentioned); circles at α 0.15 equal the report's F1 / first-alarm cells (π0 58.1 / 0.268, SmolVLA 60.3 / 0.295, π0.5 44.5 / 0.341, arm S 60.5 / 0.287, Light-WAM 41.0 / 0.226); figure title says 'mean over 15 runs' but STAC-Single has 5 runs (one per fold; alpha_sweep.csv)",
     "imprecise",
     "caption: 'F1 against normalised first-alarm time over the 20-α threshold sweep, protocol B seen tasks; left ActProbe (mean over 15 runs), right STAC-Single (mean over 5 folds); open circle = α 0.15; Cosmos3-Edge arms not shown (too few failures)'; the figure title's 'mean over 15 runs' should say '15 runs (ActProbe) / 5 folds (STAC-Single)'"),
    ("Figure 3 (F5_earliness.png) caption", "Failures alarmed before successful rollouts of the same task normally finish, against the share of successful episodes with any alarm. Left: the paper's threshold; right: threshold set for 15 % false alarms over the whole episode.",
     "caption", "figures/F5_earliness.png (opened), F5_earliness.csv",
     "points equal the report's §2.3(d) values (ActProbe right panel: π0 52.0/13.1, SmolVLA 77.9/15.7, π0.5 70.4/13.3, arm S 67.8/15.4, Light-WAM 65.3/14.7; left: 94.0/69.2, 84.9/23.2, 88.9/30.9, 81.4/27.2, 86.0/35.1); figure also shows STAC-Single (squares) and the timer (triangles); several left-panel timer markers sit hidden at 100/100 (title notes overlap); no Cosmos3 series",
     "imprecise", "caption should name the three detectors: '… for ActProbe (circles), STAC-Single (squares) and a pure timer (triangles), protocol B seen tasks; Cosmos3-Edge arms not shown (too few failures)'"),
    ("Figure 4 (F1_signals_time.png) caption", "Consistency error (left) and magnitude (middle) over time since episode start, median and inter-quartile range over the episodes still running; solid = failures, dashed = successes.",
     "caption", "figures/F1_signals_time.png (opened), F1_signals_time.csv",
     "7 rows (π0, SmolVLA, π0.5 partial 597 of 1,500, Cosmos3-Edge A partial 200/500, Cosmos3-Edge B partial 180/500, arm S, Light-WAM), partial labels present in panel titles; a third column 'episodes running' not described; 1-s bins with ≥ 5 episodes, so Cosmos3-Edge A has no failure curve (2 failures)",
     "imprecise", "add to the caption: 'right: number of episodes still running; 1-s bins with at least 5 episodes (no failure curve for Cosmos3-Edge arm A, 2 failures); Cosmos3-Edge rows are partial (arm A 200, arm B 180 of 500 episodes)'"),
    ("Figure 5 (F6_signal_direction.png) caption", "Same-task AUROC of each signal alone; right of the dashed line = higher in failures.",
     "caption", "figures/F6_signal_direction.png (opened), F6_signal_direction.csv",
     "points equal Table 5 (π0 65.1 / 37.7, SmolVLA 69.9 / 31.9, π0.5 60.2 / 45.5, arm S 72.6 / 33.7, Light-WAM 34.7 / 29.9) plus open markers for the 'before median success' window (74.7/27.0, 87.4/15.3, 83.6/13.5, 83.7/18.7, 48.3/12.3); Cosmos3 rows labelled partial and n/a",
     "imprecise", "add 'filled: early window; open: before the median success length of the task'"),
    ("Figure 6 (F8_transfer_matrix.png) caption", "The matrix of the table above.", "caption", "figures/F8_transfer_matrix.png (opened), F8_transfer_matrix.csv",
     "left panel = the table (integers; e.g. 38.5 → 39, 36.5 → 37, all 25 cells equal the csv 'src' rows); a RIGHT panel shows the same matrix with label-free target normalisation (csv 'dst' rows), which the table does not contain; title: 'no models yet: Cosmos3-Edge B'; arm A absent",
     "imprecise", "'Left: the table above (rounded); right: the same with each target's features re-normalised without labels. Cosmos3-Edge arm B has no models yet; arm A has too few failures.'"),
    ("Figure 7 (F7_window.png) caption", "The four detectors under the two windows.", "caption", "figures/F7_window.png (opened), F7_window.csv",
     "5 policy panels × 4 detectors × 2 windows, protocol B seen; values equal the csv (π0.5 75.75→76 / 72.71→73, lookup 76.25→76, clock 70.76 / 55.32, STAC 67.73 / 58.93); 'no in-domain results: Cosmos3-Edge A (partial 200/500), B (partial 180/500)' in the title",
     "match", ""),
    ("figures (all) vs JOURNAL 00:49", "'c3B test outputs left uncommitted' (JOURNAL [exp-an] 00:49)", "uncommitted", "git show --stat 0990835 -- figures; figures_meta.json",
     "the committed figures (0990835) contain partial arm-B data: figures_meta 'c3B_env7: partial, 180 of 500', F1 arm-B time series, F6 csv arm-B ratios (TCE early 1.13, before median 4.34), F2/F7 'n/a (12 failures)'", "imprecise",
     "the arm-B partial results are in committed figures although the journal says they were left uncommitted. Either say so in the journal / report ('figures include arm B at 180 of 500, partial'), or re-render the committed figures without c3B until arm B is complete"),
    ("figures mtimes / meta", "re-rendered at 00:4x with partial arm-B data", "00:4x", "ls figures; figures_meta.json",
     "F8 00:47:01, F1-F7 00:48:27-00:48:47; meta: pi05_lw partial 597/1500, c3A partial 200/500, c3B partial 180/500, others complete", "match", "every partial set carries 'partial' in each figure where it appears"),
]
rows = [dict(id=f"G3-{i + 1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g)
        for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02b_g3_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
