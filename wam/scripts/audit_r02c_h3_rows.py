"""Pass 2B fork H3 rows: P15 / P16 (predictions.tsv), REPORT §3 changed lines, figures F1-F8 (79db974).
Values from scripts/audit_r02c_h3_calc.py (own recomputation), scripts/audit_r02_f3_signals.py run on pi05_full,
and direct inspection of the PNGs. Writes scripts/audit_r02c_h3_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
R = [
    ("predictions.tsv P15 date / commit", "P15 registered 2026-11-21 01:04 (commit 4d55df4), before the complete-set analysis", "01:04",
     "git log predictions.tsv; mtimes data/an/pi05_full/list.jsonl, data/an/features/pi05_full, results/an/pi05_full/*",
     "4d55df4 at 01:04:11; first pi05_full output: list.jsonl 03:11:36, features 03:11:39, signals.csv 03:11:51, metrics.csv 03:45:09", "match", ""),
    ("predictions.tsv P15 experiment", "campaign6_gpu1 still being written: 766 of 903 at 01:02", "766 of 903",
     "data/an/pi05_full/list.jsonl (t_end of the 903 re-runs)", "765 re-runs finished by 01:02:00 (t_end), 903 in total now", "match", "one episode off at most, consistent with an in-progress record"),
    ("predictions.tsv P15 (rollout-level parts) and REPORT §3 header 'Predicted before the data' / intro 'for P14 and P15 before any analysis'",
     "Success 91-95 % (75-135 failures); (d) three hardest tasks hold at least 60 % of the failures", "predicted before the data",
     "data/an/pi05_full/list.jsonl t_end and success fields; pass-2A audit message (~01:00) gave the re-run success 737/763",
     "at registration (01:04:11) 1,364 of the 1,500 episodes had finished, with 136 of the 141 failures (135 at 01:00); top-3 share among them 72.1 % (task 8: 66, 6: 19, 7: 13)",
     "unsupported",
     "says: the predictions were written before the data (§3 header) and P15 'before any analysis'. get: the success range and (d) were written when 91 % of the outcomes were on disk and reported; the upper bound of 135 failures was already exceeded (136) when it was written, so 'fails narrowly' is not a test result. "
     "wording: §3 intro: '… for P14 and P15 before any analysis of the episodes concerned, which another run recorded; for P15 the outcomes of 1,364 of the 1,500 episodes (136 of the 141 failures) were already on disk, so its success-rate and hardest-task parts are not blind and are not counted as tests'; P15 verdict: 'success range: not a blind prediction (136 failures were already recorded at registration)'. source: list.jsonl t_end vs 4d55df4 commit time"),
    ("predictions.tsv P15 result", "Success 90.6 % (141 failures) - 6 failures outside the predicted 75-135", "90.6 %, 141", "data/an/pi05_full/list.jsonl; features metrics_logs",
     "1,500 records, 1,500 distinct keys, 141 failures = 90.60 % success; features 1,500 / 141", "match", ""),
    ("predictions.tsv P15 result (a)", "early TCE ratio 1.11, same-task AUROC 59.9; ACM same-task 44.0; TCE same-task before the median success length 84.5", "1.11 / 59.9 / 44.0 / 84.5",
     "own code from data/an/features/pi05_full (audit_r02_f3_signals.py, audit_r02c_h3_calc.py)", "1.110 / 59.92 / 44.02 / 84.51 (before-median window floor or ceil of the median success length: identical)", "match", ""),
    ("predictions.tsv P15 result (b)", "shipped pi0 detector unchanged: same-task 52.8 +- 0.6; pooled 73.1 +- 1.3 against 72.6 +- 1.0 with the action inputs zeroed (0.5 apart)",
     "52.8 ± 0.6; 73.1 ± 1.3; 72.6 ± 1.0", "results/an/transfer/pi0_bundled__pi05_full.csv per-checkpoint rows (3 checkpoints, population std)",
     "same-task 52.846 ± 0.592; pooled 73.082 ± 1.252; 'no action features' 72.584 ± 1.005; difference 0.50", "match", "read from the per-checkpoint transfer file, not re-run (the bundled re-run is in the H2 scope)"),
    ("predictions.tsv P15 result (c)", "same-task ActProbe 57.7 [50.8, 64.8] against STAC-Single 58.6, difference -0.9 [-6.0, +4.3]", "57.7 / 58.6 / −0.9",
     "own pair-pooled Mann–Whitney on data/an/pred/pi05_full/window_scores_B.csv.gz (15 ActProbe runs, 5 STAC folds); intervals results/an/pi05_full/bootstrap.csv [init]",
     "57.71 / 58.65 / −0.93; intervals [50.76, 64.82] and [−5.99, +4.30]", "match", ""),
    ("predictions.tsv P15 result (c)", "ActProbe - lookup -0.8 [-4.9, +3.7] with the paper's window, -2.2 [-6.4, +2.3] with the label-free window", "−0.8 / −2.2",
     "own pooled 76.206 − 77.017; window_check.csv (train window)", "−0.81 [−4.92, +3.67]; label-free −2.18 [−6.37, +2.32] (ActProbe 74.84 / lookup 77.02)", "match", "label-free point and interval read from window_check.csv, not rebuilt here"),
    ("predictions.tsv P15 result (c)", "… -2.2 [-6.4, +2.3] with the label-free window (76.2 / 77.0 pooled)", "76.2 / 77.0",
     "window_check.csv", "76.2 / 77.0 are the paper-window values; with the label-free window ActProbe is 74.8 (lookup 77.0)", "imprecise",
     "says: '(76.2 / 77.0 pooled)' directly after the label-free difference. get: those are the paper's-window values. wording: '… -2.2 [-6.4, +2.3] with the label-free window (pooled 74.8 against 77.0; 76.2 against 77.0 with the paper's window)'. source: results/an/pi05_full/window_check.csv"),
    ("predictions.tsv P15 result (d)", "three hardest tasks hold 100 of 141 failures = 70.9 % (task 8: 68, task 6: 19, task 7: 13)", "70.9 %", "data/an/pi05_full/list.jsonl",
     "failures by task {0:6,1:6,2:11,3:2,4:1,5:8,6:19,7:13,8:68,9:7}; top three 100/141 = 70.92 %", "match", ""),
    ("predictions.tsv P15 result (protocol A)", "noise seed 0, 500 episodes, 46 failures: ActProbe 56.7 +- 3.8, lookup 69.2, same-task 42.7 +- 5.2 against STAC-Single 51.3", "500 / 46; 56.7 / 69.2 / 42.7 / 51.3",
     "list.jsonl seed 0; results/an/pi05_full/metrics.csv per-run rows (A allseen, q 0.25, all)", "500 / 46; 56.68 ± 3.77, 69.20 ± 0.00, 42.67 ± 5.19, STAC same-task 51.33 ± 0.94 (3 runs)", "match", ""),
    ("predictions.tsv P15 result", "Against the reasoning: ActProbe 57.0 -> 57.7, early TCE 60.2 -> 59.9, shipped detector 56.6 -> 52.8", "57.0→57.7, 60.2→59.9, 56.6→52.8",
     "pass-2A rows (subset) and this pass", "subset 57.01 / 60.2 / 56.57; complete 57.71 / 59.92 / 52.85", "match", ""),
    ("predictions.tsv P15 verdict", "MIXED, mostly holds: (a), (b), (c) and (d) all hold; the success-rate range FAILS narrowly (90.6 % against 91-95 %)", "MIXED",
     "P15 registered wording vs own numbers",
     "(a) 1.11 ∈ [0.95, 1.40], 59.9 ∈ [54, 68], ACM 44.0 ∈ [38, 50], before-median 84.5 ≥ 75: holds; (b) 52.8 ∈ [52, 63] (0.8 above the floor), |73.1 − 72.6| = 0.5 ≤ 4: holds; (c) 57.7 ∈ [54, 68], STAC-difference interval [−6.0, +4.3] includes 0, label-free lookup-difference interval [−6.4, +2.3] includes 0: holds; (d) 70.9 % ≥ 60 %: holds; success 90.6 % ∉ [91, 95] and 141 ∉ [75, 135]: fails",
     "match", "the classification is right by the registered wording; see the 'unsupported' row on whether the success part was a test at all"),
    ("predictions.tsv P16 experiment", "Registered while seed 0 was at 363 of 500 episodes with 20 failures (tasks 8: 8, 9: 3, 0 and 6: 2 each)", "363 / 20; 8:8, 9:3, 0:2, 6:2",
     "data/c3_campB_nas8/episodes.jsonl, first 363 records", "20 failures; by task {0:2, 1:1, 2:1, 3:1, 4:1, 5:1, 6:2, 8:8, 9:3}; all 363 seed 0", "match",
     "record 363 finished 03:32:28; record 364 (a success) at 03:33:26, before the commit at 03:34:26"),
    ("predictions.tsv P16 experiment", "… and before any seed-1 rollout existed", "no seed-1 episode", "data/c3_campB_nas8_s1/", "directory does not exist at audit time (04:0x)", "match", ""),
    ("predictions.tsv P16 reasoning", "Seed 0 runs at 5.5 % failures with a per-block spread of 0-5 per 50 episodes. Task 8 held 8 of 20 failures", "5.5 %; 0-5; 8 of 20",
     "first 363 records", "20/363 = 5.51 %; failures per block of 50: 3, 2, 5, 2, 3, 2, 3 (+0 in the last 13); task 8: 8", "match", ""),
    ("REPORT §3 P3 row (pass-2A G3-004)", "… (paired interval excluding 0)", "added", "predictions.tsv P3", "registered wording now in the short form", "match", ""),
    ("REPORT §3 P6 row (pass-2A G3-007)", "… and at least 1.3 in arm A", "added", "predictions.tsv P6", "registered wording now in the short form", "match", ""),
    ("REPORT §3 P13 row (pass-2A G3-014)", "0.82 (whole episode; 0.79 early) and 0.97 (early; 0.93 whole episode)", "0.82/0.79/0.97/0.93", "results/an/lwL_env7/signals.csv (pass-1/2A rows)", "0.824 / 0.785 / 0.967 / 0.934", "match", ""),
    ("REPORT §3 bullets heading (pass-2A G3-019)", "What the failed or partly failed predictions taught", "reworded", "-", "as proposed", "match", ""),
    ("REPORT §3 P14 row", "1.11 and 60.2; 56.6 (SmolVLA 62.1); 57.0, −1.9 [−8.9, +6.1], −0.5", "subset values", "pass-2A rows P2A-G1-*, P2A-G2-*", "as re-derived in pass 2A", "match", "labelled as the superseded subset"),
    ("REPORT §3 P15 row", "short form and result: 90.6 %; 1.11, 59.9, 44.0, 84.5; 52.8 and 0.5 points; 57.7, −0.9 [−6.0, +4.3], −2.2 [−6.4, +2.3]; 70.9 %", "as listed", "rows above", "all re-derived", "match", ""),
    ("REPORT §3 P15 verdict cell", "mixed: every detection part holds, the success range fails narrowly", "mixed", "rows above", "consistent with the parts", "match", "(d) is a rollout part and also holds; not stated, harmless"),
    ("REPORT §3 P16 row", "92.0–96.5 % success; 15–45 % of the scenes that failed in seed 0 fail again; the same task fails most; at least 45 failures over both seeds", "short form",
     "predictions.tsv P16", "registered (b) also requires 'at least twice the seed-1 failure rate of the scenes that succeeded in seed 0'; (c) also 'the three hardest tasks of seed 0 hold at least 50 % of the seed-1 failures'", "imprecise",
     "says: the short form above. get: two registered conditions are missing (same kind of omission as pass-2A G3-004/007). wording: '… 15–45 % of the scenes that failed in seed 0 fail again, at least twice the rate of the scenes that succeeded; the same task fails most and the three hardest tasks of seed 0 hold at least half of the seed-1 failures; at least 45 failures over both seeds'. source: predictions.tsv P16"),
    ("REPORT §3 bullet 'P14 and P15'", "It has the lowest same-task values of the three VLAs in the first quarter of the episode, on the subset and again on the complete set", "lowest",
     "complete set: own numbers; π0 / SmolVLA from pass-1 rows", "complete set: in-domain 57.7 vs π0 65.1, SmolVLA 69.4 (arm S 72.9); early TCE 59.9 vs 65.1 / 69.9 / 72.6; shipped detector 52.8 vs SmolVLA 62.1", "match",
     "on the complete set the ActProbe interval [50.8, 64.8] excludes π0's 65.1 (barely); on the subset it did not"),
    ("REPORT §3 bullet 'P14 and P15'", "the detector's pooled score there is again the task prior", "task prior", "pi0_bundled__pi05_full.csv", "pooled 73.1 vs 72.6 with no action features", "match", ""),
    ("REPORT §3 bullet 'P14 and P15'", "There every detection part held; … they stayed at 57–60, and the shipped detector's fell from 56.6 to 52.8", "57–60; 56.6→52.8",
     "own numbers", "ActProbe 57.7, early TCE 59.9, STAC same-task 58.6; shipped 56.57 → 52.85", "match", ""),
    ("REPORT Figure 1 (F2_auroc_bars.png)", "π0.5 series", "complete set", "figures/F2_auroc_bars.png, .csv; own numbers",
     "legend 'π0.5 (earlier run, 1,500 episodes)'; bars 76.2 / 77.0 / 63.8 / 57.7 / 58.6 = csv = own = §2.2 table", "match", ""),
    ("REPORT Figure 2 (F3_f1_tdet.png) caption (pass-2A G3-031)", "Left: ActProbe (mean over the 15 runs); right: STAC-Single (mean over the 5 folds)", "caption fixed",
     "figures/F3_f1_tdet.png", "caption right; the PNG's own title still reads 'protocol B seen, mean over 15 runs' for both panels; π0.5 circle at (0.201, 38.6) = §2.2 table", "imprecise",
     "says (figure title): 'mean over 15 runs'. get: STAC-Single panel is over 5 folds. wording (title): 'protocol B seen; ActProbe mean over 15 runs, STAC-Single over 5 folds; open circle = alpha 0.15'. source: figures/F3_f1_tdet.png"),
    ("REPORT Figure 3 (F5_earliness.png) and §2.3(d) text", "π0.5: 89.4 % / 35.0 % at the paper's threshold; 82.3 / 48.2 / 15.3 % at 15 %", "89.4 / 35.0; 82.3 / 48.2 / 15.3",
     "figures/F5_earliness.csv and PNG", "0.8936 / 0.3498; 0.8227 / timer 0.4823 / fa 0.1528", "match", "caption (pass-2A G3-032) now names the three detectors"),
    ("REPORT Figure 4 (F1_signals_time.png)", "π0.5 series and caption (pass-2A G3-033)", "complete set", "figures/F1_signals_time.png",
     "row 'π0.5 (earlier run, 1,500 episodes) — s = 5 steps/call'; right column ~1,359 successes and 141 failures at start; caption now explains the right column and the 5-episode bins", "match", ""),
    ("REPORT Figure 5 (F6_signal_direction.png)", "π0.5 points; filled / open markers (pass-2A G3-034)", "59.9 / 44.0; 84.5 / 18.2", "figures/F6_signal_direction.csv and PNG",
     "TCE early 59.92, ACM early 44.02, TCE before median 84.51, ACM before median 18.23; label '1,500 episodes'; caption explains markers", "match", ""),
    ("REPORT Figure 6 (F8_transfer_matrix.png) (pass-2A G3-035)", "Left: the matrix of the table above; right: re-normalised on the target", "matches table",
     "figures/F8_transfer_matrix.png vs REPORT §2.4(e) table", "π0.5 row 61 / 69 / 58 / 73 / 37 and column 58 / 56 / 58 / 58 = rounded table cells; right panel present and described", "match", "row label 'π0.5 (earlier run)' without the episode count; harmless"),
    ("REPORT Figure 7 (F7_window.png)", "π0.5 panel", "76/77/65/64; 75/77/52/59", "figures/F7_window.png; window_check.csv; §2.6 table",
     "official 76.2 / 77.0 / clock 64.5 / STAC 63.8; label-free 74.8 / 77.0 / 51.9 / 58.6; panel title '1,500 episodes'", "match", ""),
    ("figures/F4_channels.png (not embedded) vs §2.4(f) 'π0.5 82 %'", "π0.5 gripper share", "82 %", "figures/F4_channels.csv; own code", "csv failures 82.3 %; own pooled 82.1 % (succ) / 82.3 % (fail)", "match", ""),
]
rows = [dict(id=f"H3-{i + 1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g)
        for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02c_h3_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
