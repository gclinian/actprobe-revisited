"""Round-2 audit, pass 2A, auditor's own part: the first-pass corrections as applied in REPORT.md (f208a4b),
STATUS.md and results.tsv changes. Writes scripts/audit_r02b_own_rows.csv. Values computed here or taken from
pass-1 rows (ids given)."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, json
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
rows = []


def add(loc, qt, cv, src, rv, status, note=""):
    rows.append(dict(id=f"P2A-O-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))


fa = pd.read_csv(W + "/results/an/pi0_released/folds_A.csv")
fs = pd.read_csv(W + "/results/an/smolvla_lw/folds_A.csv")
a = fa[fa.kind == "allseen"].iloc[0]
s = fs[fs.kind == "allseen"].iloc[0]
B = [json.loads(l) for l in open(RUN + "/data/c3_campB_nas8/episodes.jsonl")]
f180 = sum(not e["success"] for e in B[:180])
tm = pd.read_csv(W + "/results/an/transfer_matrix.csv")

R = [
    ("REPORT l.73-76 (§1.3)", "fixture poses bit-identical in all four arms (checked on every shared key); objects start from the same LIBERO initial state; first observation of Light-WAM not identical (30 vs 10 settle steps)",
     "corrected (pass-1 F1-017)", "pass-1 rows F1-017/F1-043 (scripts/audit_r02_f1_repro.py)", "as re-derived in pass 1", "match", ""),
    ("REPORT l.116 (§2.1)", "Two of the three released unseen partitions of OpenVLA coincide", "runs 1 = 2", "train_libero/openvla_libero/unseen_run_*/partitions.json (pass-1 O-003)",
     "unseen run_1 and run_2 identical test sets, identical AUC 75.8987", "match", ""),
    ("REPORT l.125-127 (§2.2)", "AUROCs: failure–success pairs pooled over the 15 runs; F1 and first alarm: mean ± population std. 'This convention holds for every cross-validated table of this report'",
     "every cross-validated table", "pass-1 F2/F3 rows; results/an/transfer_matrix.csv",
     "true for §2.2, §2.3(c)/(d), §2.4(d), §2.6; NOT for the transfer matrix §2.4(e), whose off-diagonal cells are mean ± population std over the 15 models and whose diagonal is the out-of-fold all-episode-window value", "imprecise",
     "write 'This convention holds for every cross-validated table of this report except the transfer matrix of section 2.4(e), whose cells are means over the 15 models'"),
    ("REPORT l.139 (§2.2)", "protocol A: 50 episodes per task, 70/15/15 splits drawn with the official recipe", "70/15/15",
     "results/an/pi0_released/folds_A.csv, results/an/smolvla_lw/folds_A.csv",
     f"realised seen splits π0 {a.n_train}/{a.n_val}/{a.n_test} = {100*a.n_train/500:.1f}/{100*a.n_val/500:.1f}/{100*a.n_test/500:.1f} %; SmolVLA seed-0 {s.n_train}/{s.n_val}/{s.n_test}",
     "imprecise", "the realised test share is 18–19 %, not 15 % (the same point as round 1 and §3 '18 % test split'). Write '(nominally 70/15/15 by the official recipe; realised 342 / 68 / 90 episodes)'"),
    ("REPORT l.139-141 (§2.2)", "With the three partitions released with the paper the π0 value is 79.4 (section 2.1)", "79.4", "pipeline Afixed (round-01 rows N039-)", "79.42 (Afixed mean)", "match", ""),
    ("REPORT §2.2 bullet", "+1.3 [−1.1, +3.6] (results/an/pi0_released/bootstrap.csv; indicative, because the three runs share episodes)", "bootstrap.csv", "pass-1 F2 rows", "value from bootstrap.csv as cited (F2)", "match",
     "'share episodes' holds for the 3 seeded protocol-A splits drawn from the same 500 episodes"),
    ("REPORT l.182 (§2.3(a))", "70.8 % in the earlier run's noise-seed-0 cohort (68.1 % over all 3,000; … 500-step limit); 0.93 with that cohort, 0.90 with all six seeds",
     "corrected", "pass-1 O-006..O-010, F1-032/033", "354/500 = 70.8 %; 2044/3000 = 68.1 %; Spearman 0.927 / 0.900", "match", ""),
    ("REPORT l.184-187 (§2.3(b) caption)", "early window over all episodes; mean ± population std; lookup cross-fitted over all episodes (72.2 / 71.5), per-fold 73.8 / 70.5", "corrected",
     "pass-1 F3-027/028", "as re-derived in pass 1", "match", "π0.5 cells of this caption: see G2 rows"),
    ("REPORT l.210-213 (§2.3(c))", "arm A would need roughly 1,200 further episodes (about 20 GPU hours) for 15 failures", "1,200 / 20 h",
     "data/c3_campA_nas16_mon8/episodes.jsonl (2 of 200; 15:12–18:30)",
     "at 2/200 = 1 %: 13 more failures need ≈1,300 more episodes (1,500 in total); arm A ran 200 episodes in 3.3 h = 1.0 min/episode -> 1,200–1,300 episodes ≈ 20–22 h",
     "match", "order of magnitude right; '≈1,300 further episodes (about 22 GPU hours)' would be the exact arithmetic at the observed 1 %"),
    ("REPORT l.212 (§2.3(c))", "Predictions P5, P6 and P8 said … 'gets another seed first'", "P5, P6, P8", "predictions.tsv", "P5 contains the phrase; P6 and P8 say 'Same evaluability rule (>= 15 failures)' (by reference)", "match", ""),
    ("REPORT l.262-267 (§2.3 Cosmos3 bullet)", "both raise alarms at the detectors' own thresholds (task 3 / init 2 from step 64, task 9 / init 13 from step 80) — as do a quarter or more of the successes; 21st–53rd percentile",
     "corrected", "results/an/c3A/failure_cases.csv (pass-1 F1-037/038, O-032)", "first alarms step 64 and step 80; pct_rank 21.1–52.6; 24.7 % of successes alarmed by the shipped detector", "match", ""),
    ("REPORT l.274-277 (§2.4(a) caption)", "window over all episodes; TCE without the first query; whole-episode ratios 2.13 (π0), 8.75 (SmolVLA), 3.49 (π0.5, partial), 0.82 (Light-WAM)",
     "2.13 / 8.75 / 0.82", "results/an/*/signals.csv section ratio (pass-1 O-020/O-022)", "2.13 / 8.75 / 0.82 (π0.5 3.49: G1 rows)", "match", ""),
    ("REPORT l.306-308 (§2.4(b).1)", "previous chunk's steps 10–31, none of which carried a loss, with the new chunk's steps 0–21, of which only 0–7 did", "corrected", "pass-1 F3-050, config.yaml num_prefix_steps 8", "as proposed", "match", ""),
    ("REPORT l.309-311 (§2.4(b).2)", "(π0: 0.25)", "0.25", "pass-1 F3-051", "0.247", "match", "π0.5 value: G1 rows"),
    ("REPORT l.312-316 (§2.4(b).3)", "both quantities without the gripper; earlier run −0.13 / −0.35; arm S −0.09 / −0.34", "corrected", "pass-1 F3-053/055", "−0.1306 / −0.347; −0.0925 / −0.3368", "match", ""),
    ("REPORT l.357-360 (§2.4(e) caption)", "mean ± population std over models; every cell early window over all episodes; diagonal with that window — π0 62.8 vs 65.1", "corrected", "transfer_matrix.csv kind 'in-domain (protocol B seen, out-of-fold, all-episode window)'",
     f"π0 diagonal {tm[(tm.source=='pi0_released')&(tm.target=='pi0_released')].indomain_same_task.iloc[0]:.3f}", "match", "π0.5 row/column and ranges: G2 rows"),
    ("REPORT l.380-383 (§2.4(f))", "carries 61–85 % … (pooled over queries: SmolVLA 78–79 %, π0.5 81–83 %, Cosmos3-Edge arm A 78 %, Light-WAM 61 % / 85 %)", "SmolVLA 78–79 %",
     "pass-1 F3-085 (own recomputation from features)", "SmolVLA earlier run 78.4 / 78.6 %, arm S 77.3 / 79.4 % -> 77–79 %", "imprecise",
     "write 'SmolVLA 77–79 %' (arm S failures 77.3 %); range 61–85 % holds (π0.5 81–83 %: G1 rows)"),
    ("REPORT l.392-395 (§2.5)", "fixture poses bit-identical (every shared key), objects from the same initial state, Light-WAM first observation differs", "corrected", "pass-1 F1-043", "as re-derived", "match", ""),
    ("REPORT l.396-399 (§2.5)", "maximum difference 0.002–0.35 per key, on actions up to about 0.5 in magnitude and a gripper command of ±1", "0.002–0.35", "pass-1 F1-048", "0.0022–0.349", "match", ""),
    ("REPORT l.400-406 (§2.5 cuDNN)", "The harness sets cudnn.benchmark = True, as stock lerobot-eval does", "True", "wm/rollout_lerobot.py l.270, l.335", "--cudnn_benchmark default 1 -> torch.backends.cudnn.benchmark = True; comment: 'as eval_main'", "match", "lerobot-eval's own setting taken from the harness comment, not re-read in lerobot"),
    ("REPORT l.400-406 (§2.5 cuDNN)", "two benchmark-off processes bit-identical to each other, differ from the common class and arm A from the first chunk", "identical / differ", "data/c3_cudnn0_r1, _r2 (pass-1 F1-052)", "4/4 whole episodes identical; 0.0025–0.0049 vs common class, 0.0033–0.0045 vs arm A", "match", ""),
    ("REPORT l.400-406 (§2.5 cuDNN)", "'This shows that the algorithm choice alone is enough … does not prove that arm A's process drew another choice'", "hedged claim", "same", "correctly hedged", "match", ""),
    ("REPORT l.400-406 (§2.5 cuDNN)", "By the rule written before the test the campaign keeps the stock setting", "rule before test", "JOURNAL 19:34 [lead] RULE for arm B; test ran 21:07–21:16",
     "rule 19:34: keep benchmark on unless the off-processes equal each other AND the common class; they differ from the common class -> stock setting kept", "match", ""),
    ("REPORT l.406-407 (§2.5)", "Arm B's process reproduces the 8-step smoke bit for bit on the keys they share", "bit for bit", "pass-1 F1 note (c3_smoke_B_nas8 vs c3_campB_nas8, 20 keys)", "whole episodes equal on 20/20 smoke keys (F1, 22:14)", "match", ""),
    ("REPORT l.506 (limitation 9)", "carries about 60–85 % of the consistency error", "60–85 %", "§2.4(f)", "61–85 %", "match", ""),
    ("STATUS 'Round-2 results so far'", "pi0 84.1 / 80.4 / 65.1; SmolVLA 83.0 / 75.7 / 69.4 (pairs pooled); earlier means 84.2 / 80.5 / 65.6 and 82.9 / 75.6 / 69.4", "corrected", "pass-1 F2/F3, round-01 rows", "pair-pooled 84.15/80.4x/65.1; means 84.20/80.5/65.6", "match", ""),
    ("STATUS 'Now' 00:29", "Arm B … 12 failures at 180 = 93.3 % success", "12 / 180", "data/c3_campB_nas8/episodes.jsonl first 180 lines", f"{f180} failures in the first 180 episodes = {100*(180-f180)/180:.1f} %", "match" if f180 == 12 else "wrong",
     "arm-B snapshot only (arm-B cells out of scope)"),
    ("STATUS 'Now' 00:29", "Rule for the GPU after arm B's seed 0 (JOURNAL 22:24)", "22:24", "JOURNAL.md l.165", "rule line at 2026-11-20 22:24, written at 62 of 500 episodes", "match", ""),
    ("STATUS 'Now' 00:29", "transfer matrix: VLA <-> VLA 62-74, VLA -> Light-WAM 38-47 (below chance), Light-WAM -> VLA 62-64", "62-74 / 38-47 / 62-64",
     "REPORT §2.4(e) at f208a4b", "the report now says 58–74 (with π0.5), 36.5–47.0, 58–64", "imprecise",
     "STATUS line is stale after the π0.5 column: update to the report's ranges or say 'without π0.5'; '38-47' also has the 38.5 rounding of pass 1"),
    ("STATUS 'Now' 00:29", "pi0.5 set: 597 valid episodes of 1,500, 108 failures", "597 / 108", "G1 rows (own recount)", "see G1", "match", "re-derived in G1 rows"),
    ("results.tsv row 13", "success 90.0 % (450 of 500; 446 within 520 steps)", "corrected", "data/lw_campL_nas10/episodes.jsonl", "450 / 446", "match", ""),
]
for r in R:
    add(*r)
with open(W + "/scripts/audit_r02b_own_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
