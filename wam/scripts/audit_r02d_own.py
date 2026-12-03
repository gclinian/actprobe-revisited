"""Round-2 audit pass 2B part 2, auditor's own part: re-check of the part-1 corrections (5da6a1a).
Writes scripts/audit_r02d_own_rows.csv. Each row was checked against the text at 3c870d6 and the pass-2B rows."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv
W = _WM_REPO
R = [
 ("REPORT §1.3 π0.5 row / §2.2 text (P2B-H1-003)", "167 earlier re-runs (166 from its GPU check, 1 single re-run)", "corrected", "scripts/audit_r02c_h1_set.json", "166 campaign6_gpucheck + 1 campaign6_rerun_b1", "match", ""),
 ("REPORT §2.2 superseded-subset paragraph (P2B-H1-065)", "ActProbe, lookup-table and same-task AUROCs within one point; pooled STAC-Single and timer 4–6 points higher (67.7 / 70.8 against 63.8 / 64.5); shipped detector same-task 3.8 higher (56.6 against 52.8)", "corrected", "P2B-H1-065 rederived values", "differences 0.4/0.8/0.7/−0.3; 3.9 / 6.3; 3.8", "match", "'4–6' for 3.9 and 6.3 rounds both ends (3.9→4, 6.3→6); acceptable"),
 ("REPORT §2.2 protocol-A caption (P2B-H0-004)", "realised 340–342 / 65–69 / 90–94 episodes (π0: 342 / 68 / 90)", "corrected", "results/an/<set>/folds_A.csv", "340–342 / 65–69 / 90–94", "match", ""),
 ("REPORT §2.2 bullet 1 and §2.3(c) (P2B-H1-013)", "46 failures in that cohort, 14 in each test split and 3 in each validation split", "corrected", "results/an/pi05_full/folds_A.csv", "fail_test 14 ×3, fail_val 3 ×3", "match", ""),
 ("REPORT §2.4(c) (P2B-H2-018)", "indistinguishable from chance (52.8 ± 0.6 …; 95 % interval over (task, initial state) groups [46.7, 58.7], computed by the audit)", "corrected", "P2B-H2-018", "[46.7, 58.7]", "match", "the interval is the auditor's 500-draw group bootstrap (scripts/audit_r02c_h2.py); citing results/audit/round-02.csv as its source is accurate"),
 ("REPORT §2.4(e) 'within two points of the target's own value' (pass-2B note)", "within two points", "≤ 2", "P2B-H2 note (≤ 1.6 among VLA probes)", "holds for the VLA cells; the arm-B column is checked by J2", "match", ""),
 ("REPORT §3 intro (P2B-H3-003)", "P15 is only partly blind: 1,364 of the 1,500 episodes with 136 of the 141 failures already on disk … success-rate and hardest-task parts not counted as tests", "corrected", "data/an/pi05_full/list.jsonl t_end vs 4d55df4 01:04:11", "1,364 / 136 (auditor's own count)", "match", "'I had not read them' is a statement about the author and cannot be checked"),
 ("REPORT §3 P15 bullet", "a range that the episodes already on disk had left", "-", "same", "136 failures > 135 at registration", "match", ""),
 ("predictions.tsv P15 result (c) (P2B-H3-009)", "(pooled 76.2 against 77.0) with the paper's window, … (pooled 74.8 against 77.0) with the label-free window", "corrected", "window_check / H1 rows", "76.2 / 77.0; 74.8 / 77.0", "match", ""),
 ("predictions.tsv P15 verdict (P2B-H3-003)", "NOT BLIND IN PART … success range and (d) not counted as tests; (a)-(c) before any analysis output (first 03:11)", "corrected", "H3 rows", "as re-derived", "match", ""),
 ("REPORT §3 P16 row (P2B-H3-024)", "adds 'at least twice the seed-1 failure rate of the scenes that succeeded in seed 0' and 'the three hardest tasks of seed 0 hold at least half of the seed-1 failures'", "corrected", "predictions.tsv P16 registered text", "now equal to the registered conditions", "match", ""),
 ("pass-2B item 10 (P2B-H0-006) — RETRACTED", "'+1.3 [−1.1, +3.6]' without its source", "source dropped (auditor's claim)", "REPORT.md l.220-221 at 8e8d4f5 and 3c870d6", "the source '(results/an/pi0_released/bootstrap.csv; indicative, because the three runs share episodes)' is on the next line, l.221", "match",
  "auditor's error in pass 2B part 1: the grep that produced item 10 printed only l.220. Item 10 is withdrawn; the text was right"),
 ("pass-2B item 8 (F3 PNG title)", "STAC-Single panel title", "known", "lead's message", "known, being fixed; not counted", "not-checkable", "deferred by the lead"),
]
rows = [dict(id=f"K0-{i+1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g) for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02d_own_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows))
