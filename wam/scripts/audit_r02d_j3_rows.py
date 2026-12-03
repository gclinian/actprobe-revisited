"""Pass 2B part 2, fork J3: rows for section 0, section 3 (P3-P8, P16, bullet), predictions.tsv P3-P8/P16,
sections 4-5 changed lines. Values from scripts/audit_r02d_j3_calc.py (own code) and earlier audit rows (ids cited)."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
R = []
def a(loc, qt, cv, src, rv, st, note=""):
    R.append(dict(id=f"J3-{len(R) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src, rederived_value=rv, status=st, note=note))

C = "scripts/audit_r02d_j3_calc.py (own)"
M = "results/an/c3B_env7/metrics.csv per-run U / n_pairs (pair-pooled, own sum)"
BS = "results/an/c3B_env7/bootstrap.csv"
WC = "results/an/c3B_env7/window_check.csv"
TM = "results/an/transfer_matrix.csv"
TB = "results/an/transfer/pi0_bundled__c3B_env7.csv (3 checkpoints, inputs=full)"

# ---------------- section 0 header / answer
a("§0 Question", "against three VLAs (π0, SmolVLA, π0.5) and Light-WAM; 500 scenes per arm", "500 scenes", "episode records", "π0 500, SmolVLA arm S 500, π0.5 1,500 episodes = 500 scenes × 3 seeds, Light-WAM 500, arm B 500", "match")
a("§0 Answer line", "Answer: yes where it can be applied at all — and the limits that showed up are not about world models.", "yes",
  "§0 items 2 and 5; c3B_env7 window_check.csv / bootstrap.csv",
  "on the world-action model (arm B) ActProbe − lookup is +13.3 [+2.9, +23.8] only with the label-using paper's window; +8.6 [−1.5, +18.6] label-free; same-task vs STAC-Single +0.3 [−6.6, +6.9]; an instruction-and-clock-only probe reaches 78.6 against the full probe's 79.0 (+0.5 [−6.7, +8.1])",
  "unsupported",
  "says 'yes' without qualification; item 5 of the same section says ActProbe is not established above the lookup table (label-free) or above STAC-Single on it. Wording: 'Answer: about as well as on a VLA where it can be applied at all — which here means a pooled AUROC like a VLA's but no established gain over a per-task lookup table (label-free window) or over the training-free STAC-Single among same-task rollouts; the limits that showed up are not about world models.'")
# item 1
a("§0 item 1", "only if the policy is queried a second time per chunk purely for monitoring (doubling inference)", "doubling", "pass-1 F1 row (monitoring queries ×1.97)", "×1.97 queries", "match", "arm-A count [pending] not in scope")
# item 2
a("§0 item 2", "Re-planned every 8 steps … 93.6 % success, 32 failures", "93.6 %; 32", "data/c3_campB_nas8/episodes.jsonl", "500 keys, 468 successes = 93.6 %, 32 failures", "match")
a("§0 item 2", "consistency error 1.56 times higher in failures in the first quarter of the episode", "1.56", "data/an/features/c3B_env7 (own: window over all episodes, TCE without first query, medians)", "1.558", "match")
a("§0 item 2", "STAC-Single and the trained method both separate failures from successes of the same task at 70", "70 / 70", M, "STAC 69.92, ActProbe 70.18 (per-fold, protocol B seen)", "match")
a("§0 item 2", "(VLAs: 58–73) [same-task]", "58–73", "pass-1 F2 rows, P2B-H1-020", "trained ActProbe same-task: π0 65.1, SmolVLA earlier 69.4, arm S 72.9, π0.5 57.7; STAC-Single: 66.1, 68.8, 72.0, 58.6 -> 57.7–72.9", "match")
a("§0 item 2", "the trained detector's early-detection AUROC is 79.0 (VLAs: 76–84)", "79.0; 76–84", M + "; F2-010/F2-067, P2B-H1-014", "79.04; VLAs 84.1 / 83.0 / 81.9 / 76.2", "imprecise",
  "numbers right, but on arm B an instruction-and-clock-only probe reaches 78.6 (lang_time, pair-pooled; ActProbe − lang_time +0.5 [−6.7, +8.1], bootstrap.csv), so the 79.0 says almost nothing about the action stream. Add '(an instruction-and-clock-only probe: 78.6)'")
a("§0 item 2", "Probes trained on a VLA carry over to it (60–64)", "60–64", TM, "π0 59.6 ± 4.2, SmolVLA earlier 64.3 ± 1.4, π0.5 63.5 ± 1.1, arm S 64.2 ± 0.7 -> 59.6–64.3", "match", "59.58 rounds to 60")
a("§0 item 2", "a probe trained on it carries over to the VLAs (58–70)", "58–70", TM, "arm-B probes → π0 62.0, SmolVLA earlier 68.8, π0.5 57.8, arm S 69.5 -> 57.8–69.5", "match")
a("§0 item 2", "With 32 failures the intervals are wide (same-task [56.0, 82.7])", "[56.0, 82.7]", BS, "init-group interval 55.998–82.711", "match")
# item 3
a("§0 item 3", "at chance on Cosmos3-Edge (50.9), π0.5 (52.8) and Light-WAM (48.4), and weak on SmolVLA (62.1)", "50.9 / 52.8 / 48.4 / 62.1", TB + "; P2B-H2-004, F3-020, F3-013",
  "50.94 ± 5.47 (3 checkpoints: own mean of transfer rows), 52.85, 48.43, 62.07", "match", "'at chance' as point description; π0.5 group-bootstrap interval [46.7, 58.7] (P2B-H2-018); arm B checkpoints spread ±5.5")
a("§0 item 3", "Its pooled AUROCs of 68–73 on the first three are not detection", "68–73", TB + "; P2B-H2-012; F3-060", "arm B 68.06, π0.5 73.08, Light-WAM 73.22", "match")
a("§0 item 3", "with its action inputs zeroed it still scores 66–73", "66–73", TB + " (norm '-')", "arm B 66.25, π0.5 72.58, Light-WAM 71.63", "match")
a("§0 item 3", "Re-normalising … repairs it on Cosmos3-Edge (64.9) and SmolVLA (71.7), not on π0.5 (55.5) or Light-WAM (45.6)", "64.9 / 71.7 / 55.5 / 45.6", TB + " (norm dst); P2B-H2-008; F3-016/F3-023",
  "64.88 ± 1.14, 71.68, 55.50, 45.65; on arm B STAC-Single same-task 67.3 (all episodes) / 69.9 (per fold), own-policy ActProbe 70.2", "imprecise",
  "numbers right; on SmolVLA 71.7 equals STAC-Single (72.6) and the in-domain probe (72.9) — 'repaired'; on arm B 64.9 stays below STAC-Single on the same episodes (67.3). Wording: 'raises it to 64.9 on Cosmos3-Edge (STAC-Single: 67.3) and repairs it on SmolVLA (71.7)'")
# item 4
a("§0 item 4", "STAC-Single and every VLA-trained probe rank its failures below its successes (35–47)", "35–47", "F3/H2 rows; transfer_matrix.csv",
  "STAC-Single same-task 34.8 (all episodes) / 36.4 (per fold); VLA probes → Light-WAM 36.6–47.0", "match", "34.8 rounds to 35")
a("§0 item 4", "Trained on Light-WAM's own rollouts the method works (68.1 same-task)", "68.1", "F2-147 family", "68.13", "match")
a("§0 item 4", "action loss on 8 chunk steps, 10 executed, 22 compared", "8 / 10 / 22", "weights/lightwam config.yaml (pass-1 F1: num_prefix_steps 8, tail_weight 0.0); H=32, s=10", "8 / 10 / 32−10 = 22", "match")
a("§0 item 4", "Cosmos3-Edge, which generates video at every query, does not show it", "no reversal", C, "arm B early TCE ratio 1.56 (with gripper); 1.03 without the gripper (predictions.tsv P6 result)", "match", "'likely cause' is hedged; no reversal in either feature space")
# item 5
a("§0 item 5", "A lookup table of per-task failure rates reaches 66–80", "66–80", M + "; pass-1/2B rows", "arm B 65.7, Light-WAM 70.5, arm S 73.8, SmolVLA earlier 75.7, π0.5 77.0, π0 80.4", "match")
a("§0 item 5", "with a label-free window ActProbe is established above that table only on SmolVLA (+7.3 and +7.4)", "only SmolVLA", "window_check.csv of each set; " + WC,
  "label-free ActProbe − lookup: π0 +3.0 [−0.5, +6.5]; SmolVLA earlier +7.3 [+4.5, +10.1]; arm S +7.4 [+3.2, +11.5]; π0.5 −2.2 [−6.5, +2.1]; Light-WAM +4.9 [−2.5, +12.3]; arm B +8.6 [−1.5, +18.6]", "match")
a("§0 item 5", "among same-task rollouts nowhere established above STAC-Single except on Light-WAM", "only Light-WAM", "bootstrap.csv of each set",
  "π0 −1.0 [−9.6, +8.0]; SmolVLA earlier +0.6 [−2.6, +3.5]; arm S +0.9 [−6.1, +7.5]; π0.5 −0.9 [−6.0, +4.3]; Light-WAM +31.7 [+14.0, +49.5]; arm B +0.3 [−6.6, +6.9]", "match")
# item 6
a("§0 item 6", "a pure timer then scores 76–78 pooled AUROC on two policies (57 with a window fixed from the training split)", "76–78 (57)", WC + "; lwL window_check (pass 1)",
  "Light-WAM 77.8 → 56.9; arm B 76.4 → 56.5; other sets ≤ 68.6", "match")
# summary table
a("§0 table caption", "cross-validated, tasks seen in training; AUROC × 100 in the paper's early window", "CV, paper's window", "table rows",
  "the two shipped-detector rows are all episodes of the target with the early window over all episodes (not cross-validated, not the per-fold window); the success row is not a CV quantity", "imprecise",
  "add: 'shipped-detector rows: all episodes of the target, window over all episodes (section 2.3b)'")
for col, vals in [("π0", "73.2 %; 134/500 | 1.31 | — | — | 66.1 | 84.1 | 80.4 | 65.1 | 58.1 | 0.268 | 52.0 % (35.1 %)"),
                  ("SmolVLA (same harness) = arm S", "69.6 %; 152/500 | 2.40 | 62.1 | 71.7 | 72.0 | 81.9 | 73.8 | 72.9 | 60.5 | 0.287 | 67.8 % (13.8 %)"),
                  ("π0.5", "90.6 %; 141/1,500 | 1.11 | 52.8 | 55.5 | 58.6 | 76.2 | 77.0 | 57.7 | 38.6 | 0.201 | 82.3 % (48.2 %)"),
                  ("Light-WAM", "90.0 %; 50/500 | 0.79 | 48.4 | 45.6 | 36.4 | 82.8 | 70.5 | 68.1 | 41.0 | 0.226 | 65.3 % (32.0 %)")]:
    a("§0 table", f"column {col}", vals, "earlier audit rows (pass 1 F1/F2/F3; pass 2B H1/H2/H3)", "every cell equals a value re-derived in an earlier pass", "match")
a("§0 table", "column Cosmos3-Edge re-planned: 93.6 %; 32/500 | 1.56 | 50.9 | 64.9 | 69.9 | 79.0 | 65.7 | 70.2 | 29.6 | 0.310 | 68.8 % (34.4 %)", "arm B column",
  C + "; " + M + "; " + TB + "; timeliness.csv pooled by counts",
  "93.6 %; 32/500 | 1.558 | 50.94 | 64.88 | 69.92 | 79.04 | 65.70 | 70.18 | 29.58 ± 14.15 | 0.3102 | 68.75 % (34.37 %)", "match")
a("§0 below table", "F1 follows the failure share (27–30 % for π0 and SmolVLA, 6–10 % for the other three)", "27–30 % / 6–10 %", "episode counts", "π0 26.8 %, arm S 30.4 %; π0.5 9.4 %, arm B 6.4 %, Light-WAM 10.0 %", "match", "26.8 rounds to 27")
a("§0 'does not show'", "32 failures; Cosmos Policy on RoboCasa could not be run", "32", "episodes.jsonl", "32", "match")

# ---------------- section 3 and predictions.tsv
a("§3 P3 / predictions P3 result", "arm B 93.6 %; arm A 99.0 % on its first 200 scenes; arm A − arm B = +5.0 [+1.5, +8.5]; McNemar p = 0.013 (12 / 2)", "+5.0 [+1.5, +8.5]",
  "data/an/features/c3A_env7 (200 keys) + data/c3_campB_nas8/episodes.jsonl (own pairing; bootstrap over initial states, 4,000 draws)",
  "200 common keys: both succeed 186, only A 12, only B 2, both fail 0; +5.0 [+1.5, +8.5]; exact McNemar p = 0.0129", "match")
a("predictions P3 verdict", "PROVISIONAL: holds on the 200 common keys", "provisional holds", "P3 registered wording", "arm A 99.0 % ∈ 94–99 (upper edge, 200 of 500); arm B 93.6 ∈ 84–95; difference +5.0 ≥ 3 with interval excluding 0", "match", "only provisional: arm A's 500-key count decides the first part")
a("§3 P4 / predictions P4", "arm B tasks 8, 9, 4 hold 11 + 6 + 4 = 21 of 32 = 65.6 %; holds in arm B", "65.6 %", "episodes.jsonl", "failures by task 8: 11, 9: 6, 4: 4, 0: 3, 1: 3, 6: 2, 2/3/5: 1, 7: 0 -> 21/32 = 65.6 %", "match", "arm A part pending")
a("§3 P5 / predictions P5 result", "unchanged pooled 68.1 ± 2.1, same-task 50.9 ± 5.5, zeroed 66.2 ± 0.7; re-normalised 77.5 ± 1.2 / 64.9 ± 1.1; Spearman 0.52, Pearson 0.79", "values", TB,
  "68.06 ± 2.09, 50.94 ± 5.47, 66.25 ± 0.69 (66.2482), 77.45 ± 1.20, 64.88 ± 1.14; rate Spearman 0.517, Pearson 0.789", "match")
a("predictions P5 verdict", "MIXED: unchanged pooled range FAILS; both re-normalised ranges HOLD; arm A not evaluable", "mixed", "P5 registered wording",
  "68.1 ∉ 40–62 (fails); 77.5 ∈ 55–80, 64.9 ∈ 50–68 (hold); 'in both arms' — arm A untested; the registered 'otherwise that arm gets another seed first' was not applied (stated in the result and in REPORT 2.3)", "match")
a("§3 P6 / predictions P6 result", "5.15 over the whole episode (1.56 early; 3.42 before median success length); ACM 0.94 (0.96 early); cumulative TCE same-task 81.4 at q = 0.5 (67.3 at q = 0.25)", "5.15 / 0.94 / 81.4", C + " (whole-episode medians; STAC over all episodes, window per task over all episodes)",
  "whole-episode TCE 5.146, ACM 0.944; early TCE 1.558, ACM 0.962; STAC same-task q0.5 81.38, q0.25 67.26 (per-fold: 81.64 / 69.92)", "match", "3.42 (before median success) not recomputed")
a("predictions P6 verdict", "HOLDS for arm B", "holds (arm B)", "P6 registered wording", "≥ 1.5: 5.15 (whole episode, the registered 'episode-mean'); ACM 0.94 ∈ 0.85–1.05; 81.4 ≥ 60; arm A part (≥ 1.3) untested", "match",
  "the registered measure is the whole-episode ratio (as established for P13 in pass 2A); verdict uses it")
a("§3 P7 / predictions P7", "+13.3 [+2.9, +23.8] paper's window; +8.6 [−1.5, +18.6] label-free (74.3 vs 65.7; timer 76.4 / 56.5); same-task +0.3 [−6.6, +6.9]; protocol A 67.7 ± 8.7 vs 64.9 (+2.8 [−12.8, +17.3])", "values", BS + "; " + WC + "; " + M,
  "13.34 [2.89, 23.80]; 8.59 [−1.51, 18.65] (74.29 vs 65.70; clock 76.40 / 56.50); 0.26 [−6.61, 6.91]; protocol A 67.67 ± 8.70 vs 64.90, +2.78 [−12.78, +17.26]", "match")
a("predictions P7 verdict", "MIXED: lookup part FAILS with the registered (paper's) window; STAC-Single part HOLDS", "mixed", "P7 registered wording ('interval includes 0')", "lookup interval excludes 0 with the paper's window -> fails; STAC interval includes 0 -> holds; arm A not trainable (≥ 30 rule)", "match")
a("§3 P8 / predictions P8 result", "first quarter: STAC-Single 67.3; shipped re-normalised 64.9 ± 1.1; π0 probes re-normalised 65.0 ± 1.3; SmolVLA probes 64.3 ± 1.4 / 64.1 ± 1.6; q = 0.5 STAC 81.4", "67.3 best", C + "; " + TM,
  "STAC all-episode same-task q0.25 67.26; shipped dst 64.88 ± 1.14; π0 dst 65.02 ± 1.31; SmolVLA src 64.32 ± 1.39, dst 64.09 ± 1.59; q0.5 81.38", "match")
a("predictions P8 verdict", "MIXED, main claim FAILS: not weaker than on the VLAs (67.3 > 64); q = 0.5 part holds", "mixed", "P8 registered wording", "best label-free first-quarter same-task 67.3 > 64 -> fails; 81.4 ≥ 62 -> holds; arm A untested", "match")
a("§3 P16 / predictions P16", "not run: seed 0 ended with 32 failures; a second seed runs only below 30; NOT TESTED", "not tested", "JOURNAL 22:24 rule, JOURNAL 05:57 (branch ii); data/c3_campB_nas8_s1",
  "32 ≥ 30 -> branch (ii); data/c3_campB_nas8_s1 holds plan.jsonl and an empty episodes/ dir (03:35)", "match")
a("predictions P16 registration facts", "seed-0 state 363 episodes / 20 failures; task 8 held 8 of 20; 5.5 % failures", "363 / 20 / 8", "data/c3_campB_nas8/episodes.jsonl first 363 records",
  "20 failures (0: 2, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 8: 8, 9: 3); 20/363 = 5.5 %; 365 records had times ≤ 03:34:59, commit 03:34:26 (record 363 at 03:32:28)", "match")
a("predictions P16 reasoning", "a per-block spread of 0–5 per 50 episodes", "0–5", "first 363 records in blocks of 5 initial states (50 episodes)",
  "complete blocks: 3, 2, 5, 2, 3, 2, 3 failures (2–5); the 0 comes only from the incomplete 8th block (13 episodes)", "imprecise",
  "write '2–5 per complete block of 50 episodes'")
a("§3 bullet P5, P7, P8", "its consistency error separates failures from successes as early and as well as a VLA's (P8 fails in the direction of 'easier')", "as well as a VLA", C + "; Table 5 rows",
  "early TCE same-task 67.3 (arm B) vs π0 65.1, SmolVLA earlier 69.9, arm S 72.6, π0.5 59.9", "match", "holds in env7; without the gripper the arm-B early ratio is 1.03 (P6 result), i.e. the separation is carried by the gripper channel")
a("§3 bullet P5, P7, P8", "the trained probe beats the lookup table with the paper's window, partly because this policy's failures are spread over the tasks so that the table knows little, partly through the window effect", "spread over tasks",
  "episodes.jsonl; P4 result", "lookup 65.7 is the lowest of all sets, but the failures are concentrated (three tasks hold 65.6 %, task 8 alone 34 %); per-task failure rates are all low (at most 22 %, task 8)", "imprecise",
  "'spread over the tasks' contradicts P4 (65.6 % in three tasks, as concentrated as Light-WAM's 68 %). Wording: 'partly because this policy's per-task failure rates are all low (at most 22 %), so the table knows little, partly through the window effect (timer 76.4 → 56.5)'")
a("§3 bullet P5, P7, P8", "P5 repeated the lesson of P12: the unchanged detector's pooled score was again above my range for a reason unrelated to the actions", "task prior", TB, "pooled 68.1 vs zeroed 66.2", "match")

# ---------------- sections 4, 5
a("§4 limitation 6", "the 32 failures of arm B: 2 to 12 test failures per cross-validation fold, 13 per test split under the paper's protocol", "2–12; 13",
  "results/an/c3B_env7/folds_B.csv, folds_A.csv", "protocol B test failures per fold: seen 9, 4, 12, 2, 5 (unseen 11, 4, 5, 4, 8); protocol A seen test splits 13, 13, 13 failures (validation 1 each)", "match",
  "worth adding: each protocol-A validation split holds a single failure")
a("§4 limitation 6", "Intervals are wide (same-task AUROC [56.0, 82.7]); they resample (task, initial state) groups and do not include the variation between tasks", "[56.0, 82.7]", BS, "init-group interval [56.0, 82.7]; task-group interval [60.6, 82.6] reported separately", "match")
a("§4 limitation 6", "By the rule written at 62 of 500 episodes, a second noise seed of arm B would have run only below 30 failures; it was not run", "62 of 500; <30", "JOURNAL l.165 (22:24), l.201 (05:57)", "rule written at 62 of 500; branch (ii) taken at 32 failures", "match")
a("§4 limitation 10", "the ablation in section 2.4(c) separates the two", "2.4(c)", "REPORT §2.4(c)", "zeroed-input row present for all targets incl. arm B (66.2)", "match")
a("§5 item 2", "A second noise seed of arm B (about 9 GPU hours; scripts/wm_c3_campaign_seed.sh B 1; tags c3Bs1 and c3B2 prepared and tested)", "9 h; tested", "JOURNAL 05:57 (8.6 h wall), JOURNAL 04:22 [exp-an]; scripts/", "seed 0 took 8.6 h; script exists; tags tested on synthetic two-seed copies (JOURNAL 04:22)", "match")
a("§5 item 2", "About 64 failures instead of 32 would narrow the same-task interval from roughly ±13 to ±9 points", "±13 → ±9", BS,
  "current half-width (82.7 − 56.0)/2 = 13.4; 13.4/√2 = 9.4", "imprecise",
  "arithmetic right under independence, but the group bootstrap resamples scenes and a second seed of the SAME scenes is correlated with the first (the reason for running it), so ±9 is a best case. Wording: 'would narrow … from roughly ±13 to at best about ±9 points (less if failures repeat by scene)'")
a("§5 item 3", "about 1,200 further episodes would be needed for 15 failures", "1,200", "c3A_env7 features (2 of 200)", "at 1 %: (15 − 2)/0.01 = 1,300", "match", "order of magnitude; arm-A final count pending (not in scope)")
a("§5 item 1", "estimate 9–12 GPU hours for 24 tasks × 50 trials; published 67 % success", "9–12 h; 67 %", "rounds/01/cosmos_policy_feasibility.md (estimate)", "67 % = published 67.1 % (round-01 rows); 9–12 GPU hours is the experimenter's estimate (0.887 s per query), not re-derivable without a run", "not-checkable", "estimate, labelled as such")

with open(W + "/scripts/audit_r02d_j3_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"])
    w.writeheader(); w.writerows(R)
from collections import Counter
print(len(R), Counter(r["status"] for r in R))
