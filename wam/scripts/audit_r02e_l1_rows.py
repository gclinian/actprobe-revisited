"""L1 rows (pass 2B3): arm A complete set, P3/P4, process split, arm-A cells. Values from audit_r02e_l1_set.json,
audit_r02e_l1_sig.json (own code) and a few direct reads noted in 'source'."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, json

W = _WM_REPO
S = json.load(open(W + "/scripts/audit_r02e_l1_set.json"))
G = json.load(open(W + "/scripts/audit_r02e_l1_sig.json"))["minlen0"]
A, P = S["A"], S["pair"]
R = []


def add(loc, qt, cv, src, rv, st, note=""):
    R.append(dict(id=f"L1-{len(R) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src, rederived_value=rv, status=st, note=note))


src_rec = "data/c3_campA_nas16_mon8/{episodes,plan}.jsonl (scripts/audit_r02e_l1_set.py)"
add("set", "500 keys = plan, one record each, no error record", "500", src_rec,
    f"{A['n']} records, {A['distinct']} distinct, equal to plan ({A['plan_n']}): {A['eq_plan']}; seeds {A['seeds']}; error fields {A['error_fields']}; success == end_reason: {A['success_vs_end'] == 0}", "match")
add("set", "14 failures; per task 3: 4, 9: 3, 0: 2, 4: 2, 6/7/8: 1", "14", src_rec, f"{A['fails']}; {A['fail_by_task']}; end_reason {A['end_reason']}", "match")
add("set", "two processes: 200 keys on 2026-11-20, 300 on 2026-11-21; complete at 10:46", "200 + 300", src_rec,
    "; ".join(f"pid {p}: {v['n']} eps, inits {v['inits']}, {v['first']} – {v['last']}, {v['fails']} failures" for p, v in A["processes"].items()), "match")
for t in ("env7", "env6", "raw10"):
    add("set", f"features c3A_{t} keys / labels = records", "equal", f"data/an/features/c3A_{t}", str(A[f"feat_{t}"]), "match")
add("§0 item 1 / §2.3(a) / limitation 2", "14 failures in 500 episodes (97.2 % success); 2.8 % of episodes", "97.2 % / 2.8 %", src_rec, f"{500 - A['fails']}/500 = {100 * (500 - A['fails']) / 500:.1f} %", "match")
add("§0 item 1 / §2.3(c) / limitation 2", "one short of the 15 failures required", "14 < 15", "rule (predictions P5/P6/P8)", "14", "match")
add("§0 item 1 / §2.3 bullet (i)", "monitoring doubles inference / one extra policy query per chunk", "×2", src_rec, "median n_calls 30, of which n_shadow_calls 15", "match")
add("limitation 2", "about 1.5 s per query here", "1.5 s", src_rec, "median of per-episode median_infer_ms 1,494 ms (mean 1,527)", "match",
    "differs from the 2.75 s of the round-1 bf16 check (data/c3_check); the campaign records give 1.5 s")
add("§1.3 table arm A", "500 (noise seed 0; a second seed is running, round 3)", "500", src_rec, "500 seed-0 episodes; the round-3 run was not inspected (instruction)", "match", "'a second seed is running' not checked: round-3 data out of scope")
add("§2.3(a) arm A row", "95.2 % (476 of 500; MuJoCo 2.3.7) | 97.2 % | 14 / 500", "97.2 % / 14", src_rec, "97.2 %, 14 / 500 (published value audited in pass 1)", "match")
add("§2.3(b) arm A row", "n/a (14 failures) … 26 % (78 % after re-normalisation)", "26 % / 78 %", "results/an/c3A/success_alarms.csv (pi0_bundled src / dst, any time)",
    "26.2 % / 77.7 % of 486 successes", "match", "read from the pipeline file; own re-application of the bundled checkpoints is in the P17 rows")
add("§2.3(c) arm A row", "14 | not trainable (rule: at least 30 failures), no metric printed (rule: at least 15)", "no metric", "REPORT.md (grep), figures/F2_auroc_bars.csv, F6_signal_direction.csv",
    "no AUROC / F1 / same-task value printed for arm A anywhere in REPORT.md; the figure csvs carry 'n/a (14 failures)' in every arm-A AUROC cell (only ratios and counts)", "match")
add("§2.3 official-setting bullet (ii)", "in successful episodes its consistency error is 1.03 times arm B's … (1.09 early) and its magnitude 1.00 times", "1.03 / 1.09 / 1.00",
    "P17 scope", "not re-derived here (P17 fork)", "not-checkable", "covered by the P17 rows of this pass")
add("§2.3 official-setting bullet (iii)", "15 detectors trained on arm B … flag 13 of the 14 failures (median first alarm at step 112, 5.6 s)", "13 of 14; step 112",
    "results/an/c3A/failure_cases.csv (actprobe from c3B_env7, src)",
    "per failure the median over the 15 models' first alarms is finite for 13 failures (models alarming: 14–15 for 13 failures, 1 for one); median of those 13 first alarms = step 112 = 5.6 s at 20 Hz",
    "imprecise", "'flag' means 'a majority of the 15 models alarm' (the 14th failure is flagged by 1 of 15). Write '… flag 13 of the 14 failures by a majority of the 15 models (median first alarm at step 112, 5.6 s)'; own re-application of arm B's models: P17 rows")
add("§2.3 official-setting bullet (iii)", "successful rollouts take a median of 12.0 s", "12.0 s", src_rec,
    "median n_env_steps of the 486 successes 239 -> 11.95 s at 20 Hz", "match",
    "11.9 s by first_success_step (238); the arm-B bullet used the same quantity (12.3 s, pass 2B2)")
add("§2.3 official-setting bullet (iii)", "STAC-Single with arm B's threshold all 14; alarms at some point in 40 % (ActProbe) and 73 % (STAC-Single) of successes, 20 % and 16 % inside the early window",
    "14; 40/73; 20/16", "results/an/c3A/{success_alarms,failure_cases}.csv", "STAC 14 of 14; ActProbe c3B src any 40.3 %, window 19.6 %; STAC any 72.8 %, window 15.6 %", "match",
    "read from the pipeline files; own re-application in the P17 rows")
add("§2.3 official-setting bullet (iv)", "shipped detector … 26 % of successes, flags 9 of the 14 failures; re-normalised all 14, and 78 % of the successes", "26 % / 9 / 14 / 78 %",
    "results/an/c3A/{success_alarms,failure_cases}.csv (pi0_bundled)", "src: 26.2 %, 9 failures with a majority (≥2 of 3) of models alarming; dst: 14 of 14, 77.7 %", "match", "same majority definition as (iii)")
add("§2.4(a) bullet", "Cosmos3-Edge official setting (14 failures, descriptive only): ratio 1.28 in the first quarter and 2.46 before the median success length; magnitude 0.99",
    "1.28 / 2.46 / 0.99", "data/an/features/c3A_env7 (scripts/audit_r02e_l1_sig.py)",
    f"early {G['tce_early_ratio']}; before median success {G['tce_before_med_ratio']} (pipeline 2.459); ACM early {G['acm_early_ratio']}", "match",
    "the before-median value depends on how the task's median success length is rounded to calls (own 2.465, pipeline 2.459); both 2.46 to two decimals within that choice")
add("§2.4(b) item 2", "0.14 in the official setting's monitoring stream", "0.14", "own code, features c3A_env7", f"{G['disagreement_succ']} (median over 486 successes)", "match")
add("§2.4(b) item 3", "Cosmos3-Edge's (arm A −0.15 in 486 successes; …)", "−0.15, 486", "own code, features c3A_env7", f"{G['motion_rho_succ']} over {G['n_motion_succ']} successes (failures {G['motion_rho_fail']}, 14)", "match")
add("§2.4(f)", "Cosmos3-Edge arm A 79–80 %", "79–80 %", "own code, features c3A_env7", f"successes {100 * G['grip_share_succ']:.1f} %, failures {100 * G['grip_share_fail']:.1f} %", "match")
add("§2.5 new bullet", "2 of 200 (initial states 0–19, before the pause) against 12 of 300 (20–49, after it); Fisher exact p = 0.054", "2/200, 12/300, 0.054", src_rec,
    f"{S['split_A']['early']} vs {S['split_A']['late']}, two-sided Fisher p = {S['split_A']['p']:.4f}", "match")
add("§2.5 new bullet", "Arm B, run by one process, has 12 of 200 and 20 of 300 on the same split (p = 0.85)", "12/200, 20/300, 0.85", "data/c3_campB_nas8/episodes.jsonl",
    f"{S['split_B']['early']} vs {S['split_B']['late']} (inits 0–19 vs 20–49), p = {S['split_B']['p']:.3f}; one pid (731362) for all 500", "match")
add("§2.5 new bullet", "Harder initial states and a different process cannot be separated with these data", "-", "same", "arm B (one process) shows no split effect (p 0.85); arm A's split coincides with the process change", "match")
add("P3 final / §3 P3 row", "paired on 500 scenes: 456 / 30 / 12 / 2, +3.6", "456/30/12/2, +3.6", "both episodes.jsonl", f"{P['ss']}/{P['sf']}/{P['fs']}/{P['ff']}, {P['diff']:+.1f}", "match")
add("P3 final", "[+1.2, +6.2] over initial states (keys resampled within task)", "[+1.2, +6.2]", "own paired bootstrap (scripts/audit_r02e_l1_boot.py, 3 seeds × 10,000 draws)",
    "[+1.2, +6.0] in all three seeds (2,000-draw run: [+1.0, +6.0])", "match", "the upper bound is one 0.2-point step from the pipeline's 2,000-draw value; Monte-Carlo, conclusion unchanged")
add("P3 final", "exact McNemar p = 0.0079", "0.0079", "own binomial test on the 30 / 12 discordant pairs", f"exact {P['mcnemar_exact']:.4f} (χ² with continuity {P['mcnemar_cc']:.4f}, without {P['mcnemar_nocc']:.4f})", "match")
add("P3 verdict", "HOLDS (97.2 in 94–99; 93.6 in 84–95; difference 3.6 with an interval over initial states excluding 0; the interval over tasks touches 0)", "holds",
    "registered P3 wording", "97.2 ∈ [94, 99] (14 ∈ 5–30); 93.6 ∈ [84, 95]; +3.6 ≥ 3 on the point estimate; interval [+1.2, +6.2] excludes 0", "match",
    "'at least 3 points' is met by the point estimate only (lower bound 1.2); the registered wording ties the interval only to 'excludes 0', so 'holds' follows the wording. Task-level interval not re-derived")
add("P4 final / §3 P4 row", "arm B 65.6 % (21 of 32); arm A 64.3 % (9 of 14)", "65.6 / 64.3", "both episodes.jsonl",
    f"A top three {S['top3_A']['top']} = {S['top3_A']['share']:.1f} % (task 4 ties task 0 at 2); B {S['top3_B']['top']} = {S['top3_B']['share']:.1f} %", "match", "the tie does not change the share")
add("P4 verdict", "HOLDS in both arms", "holds", "registered: 'three tasks with the most failures hold at least 60 %'", "64.3 ≥ 60, 65.6 ≥ 60", "match")
add("P5 addendum / §2.3(c) deviation text", "After its first 200 episodes arm A had 2 failures; at that rate about 1,300 further episodes would have been needed … one further seed is enough",
    "1,300; one seed", src_rec, "13 more failures at 1 % = 1,300 episodes; at the final 2.8 %, 500 more episodes give ≈14 more (28 in total ≥ 15)", "match")
add("§5 item 3", "at 2.8 % failures a seed of 500 episodes adds about 14", "14", "arithmetic", "500 × 0.028 = 14", "match")
with open(W + "/scripts/audit_r02e_l1_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
from collections import Counter
print(len(R), Counter(r["status"] for r in R))
