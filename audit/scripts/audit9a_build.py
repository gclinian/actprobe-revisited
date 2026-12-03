"""[exp-Audit9a] Assemble results/audit/round-09a.csv: my own rows (below) + the parts written by the forked
auditors (scratch/audit9a/part_{S,F,E,W}.csv). Prints totals per part and status."""
import csv
from collections import Counter, OrderedDict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
H = ["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"]
R9, ST, PR, RT, R0, PM, MC = ("rounds/09/REPORT.md", "STATUS.md (current state)", "predictions.tsv", "results.tsv",
                              "REPORT.md §0 (diff b106d41)", "paper/M/draft.md (diff b106d41)", "registration and method checks")
Q52J = "scratch/q52/jobs/*.pkl (own aggregation, scripts/audit9a_q52_l2.py)"
Q52S = "saved test scores scratch/m0/eval_scores/test_ec64ef7 + ActProbe saved scores (own AUROC and own task resampling, scripts/audit9a_q52_l2.py)"
R9S = "scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py)"
R9M = "results/method_own/r9_screen.md / r9_screen.tsv"
R9B = "results/method_own/r9b_screen.md / r9_screen.tsv"
rows = []


def add(doc, loc, quoted, src, locator, der, m, note, lvl, part):
    rows.append(dict(document=doc, location=loc, quoted=quoted, source_file=src, source_locator=locator,
                     rederived=der, match=m, note=note, level=lvl, part=part))


# ======================================================================== rounds/09/REPORT.md
d = "rounds/09/REPORT.md"
add(d, "L3", "Plan written 2026-11-21 05:25, before any data of this round", "git log", "295dfa9",
    "295dfa9 2026-11-21 05:25:16; first round-9 data: scratch/q52/jobs 05:57:14", "match", "", 1, R9)
add(d, "L4", "DECISIONS.md (unchanged since 2026-11-20 22:03)", "DECISIONS.md; git log", "mtime; b02660e",
    "mtime 2026-11-20 22:03:24; last commit b02660e 22:04:47", "match", "", 1, R9)
add(d, "L6", "no reading digest has appeared yet in ~/agent-runs/_shared/actprobe-reading/", "-", "-", "-",
    "not-checked", "outside the run directory", 1, R9)
add(d, "L9-12", "§0: +1.9 (tasks [−1.0, +5.0]), +3.8 [+1.9, +6.5], +2.5 / +6.3, +1.5 [−0.8, +4.4], +3.0 [−0.6, +7.5]; own +2.0 [−0.2, +4.4], −0.5, +7.3 [+0.8, +13.2]; rehearsal failed its rule",
    "results/audit/round-08.csv", "A8-190, A8-R65", "as audited", "match",
    "accepted by reference. The own-rollout interval [−0.2, +4.4] is the registered one (coupled draws); the erratum of round 7 (08:10) gives [−0.2, +4.0], which REPORT.md §0 and paper M now use (consistency table)", 1, R9)
add(d, "L16-17", "2,616 continuations and 80 plain replays from 188 mixed-outcome LIBERO-10 scenes, q = .25 and .50, four continuations each",
    "data/smolvla_nominal/campaign10/plan.jsonl; results/method_own/c10_prepare.md L8-10, L87-93", "line count; text",
    "plan.jsonl 2,696 lines; 188 scenes (139 at q .50); 1,504 + 1,112 = 2,616 continuations + 80 controls", "match", "", 1, R9)
add(d, "L18", "π0 running; expected the afternoon of 2026-11-21", "-", "-", "-", "not-checked", "plan estimate", 1, R9)
add(d, "L22", "rebuild stages S-D and S-E (running)", "-", "-", "S-D commits 05:31-05:41 (A8-R53)", "not-checked",
    "state at 05:25 not recorded in a file", 1, R9)
add(d, "L33", "on the locked scenes the ensemble is 5 to 11 points stronger in the decision frontier (5 to 8 in the main rows)",
    "results/audit/round-08.csv", "A8-R34, A8-R66", "seed-mean minus ensemble shift 5.2 / 8.2 / 8.2 / 6.0 / 10.7 (A8-R34)", "match",
    "accepted by reference; the corrected wording follows A8-R66", 1, R9)
add(d, "L38", "§2.1 written 2026-11-21 06:01", "git log", "aa47df5", "aa47df5 06:01:20", "match", "", 1, R9)
add(d, "L41-42", "the registered seed-mean numbers are reproduced exactly", "results/method/q52_ensemble_reference.md", "Reproduction section",
    "max |difference| 0.0 for frontier, AUROC points, draws, alarms, means.csv", "match", "", 1, R9)
add(d, "L46", "frontier seen: +1.5 [−0.8, +4.4] | +0.1 [−2.5, +3.2] | +0.3 [−2.2, +3.3]", Q52J, "frontier m, mean of 5 per draw",
    "+1.46 [−0.79, +4.38] | +0.13 [−2.49, +3.20] | +0.34 [−2.16, +3.30]", "match", "", 2, R9)
add(d, "L47", "frontier unseen: +3.0 [−0.6, +7.5] | +1.0 [−3.2, +5.8] | +1.2 [−3.2, +6.0]", Q52J, "frontier m, mean of 5 per draw",
    "+3.03 [−0.64, +7.46] | +1.03 [−3.24, +5.76] | +1.16 [−3.23, +6.01]", "match", "", 2, R9)
add(d, "L48", "same-task AUROC q = .25, seen: +6.3 [+3.2, +9.9] | +5.4 [+2.1, +8.9] | +5.3 [+2.1, +9.0]", Q52S, "run25, seen folds, 5 settings",
    "points +6.288 / +5.366 / +5.276 (= file to 1e-12); own task draws with the harness's pair weight k² (20 runs × 2,000): [+3.14 (MC sd 0.11), +9.70 (0.10)] | [+2.25 (0.09), +8.88 (0.08)] | [+2.12 (0.08), +8.80 (0.11)]; the file's stored draws aggregated by me [+3.17, +9.94] | [+2.11, +8.95] | [+2.10, +8.95]; max |z| 2.4",
    "match", "with a pair weight k (a duplicated task counted as a separate cluster; the own-rollout convention) the intervals are narrower: [+4.05, +8.67] | [+3.13, +7.82] | [+3.00, +7.73] (observation 2)", 2, R9)
add(d, "L49", "same-task unseen: +3.8 [+0.1, +8.6] | +3.7 [−0.6, +9.4] | +4.0 [−0.1, +9.7]", "q52_ensemble_reference.md; " + Q52J, "main table; auroc run25",
    "points from the job files 68.136 − 64.359 = +3.78, 68.136 − 64.465 = +3.67, 68.456 − 64.465 = +3.99; intervals as the file", "match", "", 1, R9)
add(d, "L50", "pooled metric: +3.8 [+1.9, +6.5] | +3.1 [+0.9, +6.3] | +3.1 [+1.0, +6.3]", "results/method/q52_ensemble_reference.md", "main table",
    "as written", "match", "", 1, R9)
add(d, "L52-53", "frontier level 41.0 → 42.3 seen, 28.3 → 30.3 unseen; same-task 64.4 → 65.3 seen; stack +0.2 / +0.1", Q52J, "levels mean of 5",
    "40.99 → 42.32; 28.26 → 30.27; 64.41 → 65.34; stack +0.21 / +0.13", "match", "", 2, R9)
add(d, "L54-55", "unseen per setting vs ensemble: π0 −7.6 (34.6 → 43.4; [−24.8, +4.2]), OpenVLA +2.4, GR00T −2.0, π0.5-S +5.5, multi-stage +6.8", Q52J, "per setting",
    "−7.60 [−24.83, +4.22] (34.56 → 43.36), +2.41, −1.95, +5.53, +6.76", "match", "", 2, R9)
add(d, "L56", "Verdict Q52: all six parts hold", "predictions.tsv Q52 prediction; " + Q52J, "mechanical",
    "(a) +1.33 / +2.00 in [0.5, 4]; (b) +1.03 in [−1, 3], interval includes 0; (c) +0.13 in [−3, 1]; (d) +1.16 in [0, 4], +0.34 in [−1.5, 2.5]; (e) +5.37 ≥ 4, lower end +2.1 (own +2.25) > 0; (f) +3.1 in [1, 4]",
    "match", "", 2, R9)
add(d, "L56 (and §1b L35-36)", "(the margins shrink by 0.7 to 2.0 points, as predicted)", Q52J + "; q52_ensemble_reference.md", "registered − stack(seed mean)−AP(ens)",
    "shrinks: frontier seen 1.33, unseen 2.00, same-task seen 0.92, same-task unseen 0.11, pooled 0.7 → 0.1 to 2.0",
    "ambiguous",
    "the range leaves out the same-task unseen margin (0.1); §1b predicted 'shrink by 1 to 4 points' — met by the two frontier margins only (same-task 0.9 / 0.1, pooled 0.7 are below 1); and the unseen decision advantage had no sign certainty to lose (registered [−0.6, +7.5]). 'As predicted' holds for the registered ranges of Q52 (a)-(f), not for the §1b sentence", 2, R9)
add(d, "L57-58", "the statement of round 8 ... 'points the same way on both benchmarks (+3.0 to +7.9)'", "rounds/08/REPORT.md", "L398",
    "quoted text present at L398", "match", "", 1, R9)
add(d, "L58-60", "+7.3 [+0.8, +13.2] on our own rollouts and +1.0 [−3.2, +5.8] on the released data: established on our rollouts only",
    "rounds/07 §5.11 (A8-124); " + Q52J, "-", "+7.29 [+0.8, +13.2] (one run, one policy; ActProbe's threshold fires on 37.5 % of unseen successes); +1.03 [−3.24, +5.76]",
    "ambiguous",
    "numbers match. 'Established' rests on one evaluation run on one policy with a task-level lower end of +0.8, and R6 / Q56 show it depends on ActProbe's threshold transfer; supported: 'resolved on our rollouts, not resolved on the released data'", 1, R9)
add(d, "L60-61", "same-task advantage on seen tasks (+5.4, resolved) and the pooled-metric advantage (+3.1, resolved, from the explicit prior)",
    Q52S, "-", "+5.37, lower end +2.1 (own +2.25); +3.1 [+0.9, +6.3]", "match", "", 2, R9)
add(d, "L61-62", "STATUS.md, REPORT.md section 0 and the method draft are corrected accordingly; rounds/08 keeps its text with a pointer",
    "STATUS.md L10-11; REPORT.md L96-100; paper/M/draft.md L42-45; rounds/08/REPORT.md L256", "text", "all four present", "match", "", 1, R9)
add(d, "L64", "§2.2 (2026-11-21 06:11; six episodes, not data; commit 090f26b; _smoke_c10/c10_check.json)",
    "git log; data/smolvla_nominal/_smoke_c10/c10_check.json, episodes.jsonl", "090f26b; d966d74; created",
    "090f26b 06:10:30, section commit d966d74 06:11:05; check created 06:09:11; 6 episode lines", "match", "", 1, R9)
add(d, "L66-71", "two bases (one failing, one succeeding), each one plain replay + two continuations at q = .25; prefixes identical (max difference 0); replays reproduce outcome, length, every action; departure at call 13; no other random stream",
    "data/smolvla_nominal/_smoke_c10/c10_check.json", "checks",
    "59 / 59 checks ok; base T 500 / 367; chunk_maxabs = action_maxabs = 0.0; controls == base; generator swapped exactly from call 13; RNG audit 0", "match", "", 1, R9)
add(d, "L71-73", "34 s per successful and 44–50 s per failing episode; about 2 GB of GPU memory per worker; 0.8–1.1 MB per record",
    "c10_check.json wall_s; JOURNAL.md [exp-C10P] 06:10", "wall_s; journal",
    "wall 34.3–34.7 / 44.0–49.8 s; worker 1.4–2.1 GiB (nvidia-smi samples, journal only); 0.81–1.13 MB / record (journal), mean 0.98 MB (json)", "match",
    "memory and record sizes are from the journal note; no file stores the nvidia-smi samples", 1, R9)
add(d, "L73-75", "From the existing yardstick (two GPU-1 runs of 76 base rollouts) 1 of 76 would lose its prefix at q = .25 and 2 at q = .50",
    "JOURNAL.md [exp-C10P] 06:10 pre-launch note", "first diff calls 8, 18, 25, 38, 49 of 5 of 76 bases",
    "before call 13: 1 (call 8); before call 25: 2 (8, 18)", "match", "source is the journal note; the pair files of g0d were not re-read", 1, R9)
add(d, "L75-76", "The campaign itself waits for the end of the π0 re-run", "data/smolvla_nominal/campaign10/", "ls",
    "STOP present (created 05:15:13); LOCK, meta, plan, selection, units only; no episode record", "match", "", 1, R9)
add(d, "L78", "§1c (2026-11-21 06:38), before any branching data", "git log", "cdf7a74", "cdf7a74 06:38:25; campaign 10 has no episode", "match", "", 1, R9)
add(d, "L79-80", "training-free score at 75.5 on matched pairs; I predicted a ceiling of 80–92 (Q51 c)", "REPORT.md L257 (part_S A9-S064: rep_decomp 75.5); predictions.tsv Q51",
    "Q51 (c)", "75.5; Q51 (c) 80-92", "match", "", 1, R9)
add(d, "L80-83", "DR-B2 summary: ceiling ≥ 8 above at q = .50 starts the branch-supervised monitor; both branch times < 4 ends the search",
    "predictions.tsv DR-B2", "prediction", "same thresholds; DR-B2 adds 'with an interval excluding zero' (start) and 'upper end below 8' (end)", "match",
    "the plan sentence omits the two interval conditions of the registration (registration check)", 1, R9)
add(d, "L84-88", "Q53 summary: regressions on deployable / privileged features, scored inside a scene; single-outcome training; expectations",
    "predictions.tsv Q53", "prediction", "consistent", "match", "", 1, R9)
add(d, "L90", "§1d (2026-11-21 07:24; commits 2a1576e, 7398b76)", "git log", "2a1576e, 7398b76, 2b71949",
    "07:23:34, 07:23:47; section commit 2b71949 07:24:44", "match", "", 1, R9)
add(d, "L93-99", "(a) 1 column; (b) 58 columns (… eight hidden-state components and four dynamics …); (c) 93 columns", "results/method_own/c10_prepare.md", "§11 Features",
    "1; 46 + 12 = 58; 2 × 29 + 3 + 15 + 4 + 3 + 10 = 93", "match", "", 1, R9)
add(d, "L102-104", "ridge or boosted trees by inner CV on weighted squared error; leaf sizes 10 / 30 instead of all_gbt's 200 (about 300 rows); outer folds grouped by scene, stratified by task",
    "results/method_own/c10_prepare.md", "§11 Regression; item 6", "as written (StratifiedGroupKFold; ~300 rows)", "match", "", 1, R9)
add(d, "L106-112", "planted signal recovered through (c) in six of six runs (+14.2 on average), partly through (b) (+5.2); noise: task-level intervals cover 50 in 15 to 19 of 20 runs, scene-level 18 to 20; 188 / 139 pairs, ±6 to ±10",
    "results/method_own/c10_prepare.md", "§11 Synthetic tests; item 6", "6/6, mean +14.2 (6.9–17.3); a+b +5.2; 15–19 / 18–20 of 20; ±6–10", "match",
    "'+14.2 over STAC-Single' is over model a (the STAC-Single feature fitted), not over the raw STAC row (47.5 / 50.8)", 1, R9)
add(d, "L113-115", "c10_plan_m12.py: campaign10b_q25 (3,008) or campaign10b_q50 (2,224); tested on scratch, not created; no launcher", "c10_prepare.md §11; ls data/smolvla_nominal",
    "m = 12 extension", "376 × 8 = 3,008, 278 × 8 = 2,224; no campaign10b_* directory", "match", "", 1, R9)
add(d, "L117", "§1e (2026-11-21 09:11, before any result)", "git log; scratch/r9/scores dates", "5fc0263",
    "5fc0263 09:12:04; first fit (stac_single) 09:24:17", "match", "", 1, R9)
add(d, "L119-122", "the first reading digest (~/agent-runs/_shared/...) ... four papers checked at source", "-", "-", "-", "not-checked",
    "digest outside the run directory; the four papers' numbers: part W rows", 1, R9)
add(d, "L139-141", "Screen on development scenes; DR-E1 / DR-E2 unchanged; independent draws per suite; at most ten variants", R9M, "§8, §9",
    "10 listed (9 fitted + d18_gbt_pairrank skipped)", "match", "", 1, R9)
add(d, "L142-144", "Prediction Q54: none of the three gives more than 2 points of same-task AUROC over STAC-Single with an interval excluding zero, and none adds 2 points of frontier to all_gbt",
    "predictions.tsv Q54", "prediction", "registered Q54 has five parts: also a lower bound of −2 for D19 (a), D18 within −3 to +2 (b), D9 (c), at most one promoted (e)",
    "ambiguous", "the plan sentence is a weaker statement than the registration: it covers (a)-upper and (d) only. §2.3's 'as predicted' follows this sentence, while three of five registered parts fail", 1, R9)
add(d, "L144-145", "Twelve directions have failed on these rollouts", "rounds/07/REPORT.md §6; STATUS.md L34", "register",
    "at 09:11: 13 directions with an attempt (D1–D13), 11 serious (round 7's ten + D12); most were tried on the released data, not on the own rollouts",
    "ambiguous", "supported: 'twelve directions have failed so far (most on the released data)'", 1, R9)
add(d, "L147", "§2.3 written 2026-11-21 09:47", "git log", "fc82dc2", "fc82dc2 09:48:03; r9_screen.md written 09:45", "match", "", 1, R9)
add(d, "L149-150", "None of the three beats the training-free score, and none adds decision value to our boosted model", R9S + "; " + R9M, "Δ STAC seen q.25; frontier vs all_gbt alarm",
    "none resolved above STAC-Single (best d19_pos_cum +1.22 [−0.86, +3.06], d9_gbt_hsmean32 +0.06); frontier vs all_gbt alarm −1.2 to −20.0 for all nine",
    "ambiguous", "second half matches. 'Beats': two variants are above STAC-Single on the point estimate; supported: 'none is resolved above the training-free score'", 2, R9)
add(d, "L150", "— as predicted, though two parts of the prediction fail by being worse than I expected", "predictions.tsv Q54; " + R9M + " §8", "mechanical",
    "(a), (b), (e) fail: three of five; (a), (b) worse than expected; (e) fails because two variants met the promotion test (better, not worse)",
    "ambiguous", "the sentence reads as 'two parts fail'; three fail (the verdict line L178 says so). 'As predicted' holds for the plan sentence of §1e, not for the registration", 1, R9)
add(d, "L150-152", "Nine variants fitted (a tenth needed a library ...); the two reference rows are reproduced exactly; no locked episode was requested",
    R9M + " §2, §9; scratch/r9/scores (lock check, scripts/audit9a_r9_l2.py)", "-",
    "9 'ok' variant score files; reproduction max |diff| 0; denied = 0 in all 31 score files; 0 locked uids among 238,080 (protocol, uid) entries", "match", "", 2, R9)
T = [("L156", "all_gbt 73.5; +0.2 [−3.3, +3.5]; frontier vs STAC alarm +3.2 [+1.4, +5.2]",
      "73.481; +0.233 [−3.27 (MC sd 0.14), +3.56 (0.10)] (tsv −3.330 / +3.469, |z| ≤ 1.0); frontier as tsv", 2),
     ("L157", "D19 range-normalised cumulative 72.6; −0.7 [−3.1, +1.6]; −8.9 [−11.8, −5.8]; −12.1",
      "72.557; −0.691 [−3.16 (0.07), +1.64 (0.07)] (tsv −3.097 / +1.640); frontier as tsv", 2),
     ("L158", "D19 smoothed 72.7; −0.6 [−2.9, +1.6]; −8.7; −11.9", "72.651; −0.597 (interval as tsv); frontier as tsv", 2),
     ("L159", "D19 position dimensions 74.5; +1.2 [−0.9, +3.1]; −2.2 [−5.0, −0.5]; −5.4",
      "74.467; +1.219 [−0.86 (0.07), +3.06 (0.07)] (tsv −0.890 / +3.103); frontier as tsv", 2),
     ("L160", "D19 rank-OR 66.7; −6.6 [−10.3, −2.9]; −16.8; −20.0", "66.672; −6.576 (interval as tsv); frontier as tsv", 2),
     ("L161", "D18 GRU same-task margin (seed mean; ensemble 68.2) 66.9; −6.4 [−8.6, −3.8]; −1.5 [−3.5, +1.1]; −4.7 [−7.2, −2.0]",
      "66.861 (ensemble 68.178); −6.387 [−8.76 (0.07), −3.89 (0.06)] (tsv −8.611 / −3.841, |z| 2.2); frontier as tsv", 2),
     ("L162", "D18 same-scene pairs 64.6; −8.6 [−11.2, −5.7]; −0.9; −4.1", "64.622; −8.626 (interval as tsv); frontier as tsv", 2),
     ("L163", "D18 stack 69.0; −4.3 [−7.1, −1.2]; +0.9 [−0.4, +2.1]; −2.3 [−4.2, −0.6]", "68.961; −4.287 (interval as tsv); frontier as tsv", 2),
     ("L164", "D9 all_gbt + running mean 73.3; +0.1 [−2.7, +3.1]; +2.0 [+0.4, +3.2]; −1.2 [−3.1, +0.0]",
      "73.310; +0.062 [−2.70 (0.07), +3.23 (0.08)] (tsv −2.667 / +3.148); frontier as tsv", 2),
     ("L165", "D9 logistic 67.7; −5.6 [−8.9, −1.7]; +1.8; −1.4 [−4.5, +0.4]", "67.656; −5.592 (interval as tsv); frontier as tsv", 2)]
for loc, q, der, lv in T:
    add(d, loc, q, R9S + "; " + R9M + " §3", "seen four-suite mean", der, "match", "same-task points and Δ recomputed; frontier columns level 1", lv, R9)
add(d, "L167-168", "Dividing by the chunk's range changes little among same-task rollouts and costs 9 points of decision value", R9S + "; " + R9M, "-",
    "−0.69 / −0.60 same-task; frontier vs STAC alarm −8.9 / −8.7", "match", "", 2, R9)
add(d, "L168-169", "the range normalisation removes the scale that makes scores comparable across tasks (the same lesson as the per-task standardisation of round 8)",
    R9M, "-", "no analysis in the screen tests this mechanism", "ambiguous", "an explanation stated as a finding; untested here", 1, R9)
add(d, "L169-170", "position dimensions only: the one variant with a positive point estimate (+1.2, not resolved), at a cost in decision value", R9S, "-",
    "+1.22 [−0.86, +3.06]; frontier −2.2 [−5.0, −0.5]", "match", "'the one variant' holds among the four D19 variants; across all nine, d9_gbt_hsmean32 is also positive (+0.06)", 2, R9)
add(d, "L171", "A recurrent model trained with the margin objective is 5 to 9 points below the training-free score", R9S, "-",
    "−6.39 (seed mean), −5.07 (ensemble), −8.63 (same-scene), −6.97 (same-scene ensemble)", "match", "", 2, R9)
add(d, "L172-173", "a model fitted on shuffled labels scores below chance (40.5 at q = .25, 27.1 at q = .50)", R9S, "sanity_d18_gru_task_shuffled",
    "40.462 [35.72 (0.16), 46.71 (0.18)] (file [36.14, 46.68], |z| 2.6); 27.087", "match", "", 2, R9)
add(d, "L173-174", "The loss compares maxima over whole trajectories, failing episodes run to the step limit, and so the objective is coupled to episode length",
    R9M + " §9", "sanity", "the source calls this a 'probable mechanism (not proven)'; the intra term was ruled out (39.6 / 27.0 without it)",
    "ambiguous", "stated as established when written; Q55's control (51.3 / 49.8) later supports it", 1, R9)
add(d, "L177", "D9: running-mean components add nothing (−0.2 same-task, −1.2 frontier)", R9S + "; " + R9M, "Δ all_gbt",
    "−0.171 [−2.05 (0.06), +3.23 (0.12)] (file [−2.10, +3.43]); frontier −1.17 [−3.13, +0.01]", "match", "", 2, R9)
add(d, "L178", "Verdict Q54: (c), (d) hold; (a) fails for the rank-OR (6.6 below); (b) fails (far below the range); (e) fails", "predictions.tsv Q54; " + R9S, "mechanical",
    "(a) −0.69, −0.60, +1.22 inside, −6.58 outside; (b) −6.39 / −8.63 outside [−3, +2]; (c) −0.17 (< 1.5), −1.17 (< 2); (d) all nine ≤ −1.2; (e) 2 meet the test", "match", "", 2, R9)
add(d, "L179-180", "two variants meet the promotion test of DR-E1 on the fixed-budget decision value (+0.9 and +1.3 over the training-free alarm)", R9M + " §8", "DR-E1 (4) table",
    "d18_stack +0.86 [+0.21, +1.87], d9_gbt_hsmean32 +1.25 [+0.23, +1.95]", "match", "d18_stack also meets it on unseen (+0.40 [+0.16, +0.81])", 1, R9)
add(d, "L180-181", "both are below all_gbt, which is already evaluated on the test folds, on every development number", R9S + "; " + R9M + " §3",
    "q.50, far sd, unseen", "same-task q = .50: d18_stack 87.86, d9_gbt_hsmean32 87.70 against all_gbt 86.72; false-alarm sd 10.6 / 16.0 against 17.1; d9 unseen q.25 74.48 against 73.48",
    "wrong", "supported: below all_gbt on seen same-task q = .25, decision value and frontier", 2, R9)
add(d, "L181", "DR-E1 permits promotion, it does not require it", "predictions.tsv DR-E1 (4), DR-E2, Q54 (e); " + R9M + " §8", "-",
    "Q54 (e) invokes 'the unchanged rule DR-E2'; DR-E2 promotes 'the two deployable variants with the highest lower end'; r9_screen §8: 'DR-E2 would promote min(2, n) = 2'",
    "ambiguous", "DR-E1 alone permits; read with DR-E2 as Q54 (e) does, both qualifying variants would be promoted. Not promoting them is a decision of the lead that departs from the registered rule (stated openly, but the sentence presents it as within the rule)", 1, R9)
add(d, "L183", "§2.4 written 2026-11-21 10:02", "git log", "87e332b", "87e332b 10:03:17; r9b_screen.md 10:01", "match", "", 1, R9)
add(d, "L185", "The length coupling is gone and the deficit is not.", R9S + "; " + R9B + " §6", "control rows",
    "seed-mean control 51.34 / 49.78 (seen), 50.61 / 50.82 (unseen); single seeds: 3 of 12 seed × protocol × q values have task intervals excluding 50 (seen seed 0 q.50 59.9 [52.1, 65.8]; unseen seed 2 56.0 [51.6, 61.1] and 61.7 [55.3, 71.8])",
    "ambiguous", "supported: 'the seed-mean control is at chance; single seeds are not all at chance'. The deficit part matches (−7.0)", 2, R9)
add(d, "L186-187", "control at chance (51.3 [47.3, 55.0] at q = .25 and 49.8 at q = .50, means of three seeds; single seeds between 43 and 60)", R9S, "control_d18b_gru_task_shuffled",
    "51.344 [47.40 (0.12), 55.07 (0.11)]; 49.783 [46.33 (0.13), 52.17 (0.05)]; seeds 53.2 / 59.9, 53.2 / 46.2, 47.6 / 43.3", "match", "", 2, R9)
add(d, "L187-189", "7.0 points below ([−9.5, −4.2]; seeds 69.9 / 66.2 / 62.6; ensemble −4.5 [−6.9, −2.1])", R9S, "d18b_gru_task",
    "−7.048 [−9.63 (0.07), −4.01 (0.09)] (tsv −9.536 / −4.150, |z| ≤ 1.5); 69.851 / 66.189 / 62.562; ensemble −4.538 [−6.98 (0.09), −2.03 (0.08)] (tsv −6.925 / −2.093)",
    "match", "", 2, R9)
add(d, "L189-190", "pairing inside a scene instead of inside a task changes nothing on the same data (−0.7 [−2.7, +0.9])", R9S + "; " + R9B + " §3 row-vs-row",
    "d18b_gru_scene − d18b_gru_task_rep", "−0.715 [−2.75 (0.06), +0.85 (0.06)] (file [−2.67, +0.88]); same pair, seen: frontier −1.76 [−3.19, −0.35], dec10 −1.29 [−2.52, −0.25]; unseen same-task +1.65 [+0.02, +3.30] (scenes)",
    "ambiguous", "the number matches; 'changes nothing' holds for the seen same-task AUROC only — the seen decision value is resolved worse", 2, R9)
add(d, "L190-191", "stacked with the training-free score +1.2 [−0.5, +2.9] same-task and 2.4 points of frontier below our boosted model's alarm", R9S + "; " + R9B, "d18b_stack",
    "+1.156 [−0.42 (0.05), +3.01 (0.05)] (tsv −0.456 / +2.891, |z| 2.5); frontier −2.39 [−4.43, −0.81]", "match", "", 2, R9)
add(d, "L191", "Verdict Q55: (a), (c), (d), (e) hold; (b) fails downwards", "predictions.tsv Q55; " + R9S, "mechanical",
    "(a) 51.3 / 49.8 in [45, 55]; (b) −7.05 < −4; (c) −0.71 in [−2, 2]; (d) +1.16 in [−1.5, 1.5], −2.39 < 2; (e) d18b_stack meets DR-E1 (4) with +0.74 < +3.0", "match", "", 2, R9)
add(d, "L192-193", "call indices 13 / 25 / 38 are LIBERO-10 quarter points only, so the other three suites trained almost only on the first; early stopping chose between 1 and 60 epochs",
    R9B + " §1, §4", "pair counts; epochs", "goal 159 / 6 / 0, object 134 / 0 / 0, spatial 118 / 0 / 0 surviving pairs (seen_0, seed 0); epochs 1–60", "match", "", 1, R9)
add(d, "L193-194", "Direction D18 has had its serious attempt (two screens, seven rows, controls): negative", "rounds/07/REPORT.md §4b register definition; " + R9M + ", " + R9B,
    "-", "seven D18 rows (3 + 4); register: ≥ 3 variants AND best one evaluated in full or failed promotion twice after a change — the best rows (d18_stack, d18b_stack) met the promotion test both times and were not promoted",
    "ambiguous", "the count is right; by the register's literal definition D18 is not 'seriously attempted' (no full evaluation, no failed promotion). The same applies to 'twelve with a serious attempt' (L198) and STATUS L34", 1, R9)
add(d, "L195-196", "'calls elapsed' scores exactly 50.0 among same-task still-running rollouts in all 32 cells", R9B + " §8", "length diagnostic",
    "all 32 = 50.0 (min = max = 50.000000)", "match", "", 1, R9)
add(d, "L198", "twelve with a serious attempt (round 7's ten, D12 in round 8, D18 here)", "rounds/07 §6; rounds/08 L403", "-", "10 + 1 + 1 = 12",
    "ambiguous", "arithmetic right; D18's status as above (L193-194)", 1, R9)
add(d, "L199", "D19 (training-free variants of the chunk error: four screened)", R9M, "rows", "4 D19 rows", "match", "", 1, R9)
add(d, "L199", "D9 (two variants over two rounds)", "rounds/07/REPORT.md L306, L841; rounds/08/REPORT.md L404; " + R9M, "-",
    "one variant in round 7 (progress templates) + two in round 9 (d9_gbt_hsmean32, d9_logit_hsmean32) = three", "wrong", "", 1, R9)
add(d, "L200-201", "D11 with two variants in round 7; D15 not attempted; D16 prepared, on hold; D17 waits for the GPU", "rounds/07/REPORT.md §6", "table",
    "as written", "match", "D14 (scene retrieval, not attempted) is missing from the list", 1, R9)

# ======================================================================== REPORT.md §0 (changed lines)
d = "REPORT.md"
add(d, "L39-41", "no advantage over the training-free score among same-task rollouts once the signals are well defined; ... exact to about a millimetre",
    "results/audit/round-08.csv; scratch/audit9a/part_E_l2.tsv", "A8-128; erratum rows", "own rollouts +0.55 [−1.24, +2.40]; 1 mm +7.8 [+1.8, +15.5], 3 mm −1.5 [−5.8, +5.6]", "match", "", 1, R0)
add(d, "L55-58", "valid data: 4,000 test-fold episodes and 2,000 replicates; 73.0, 72.5, 71.1, 68.3, 64.5", "results/audit/round-08.csv", "A8-124", "as audited", "match", "accepted by reference", 1, R0)
add(d, "L58-60", "+0.5 [−1.2, +2.4]; +2.0 [−0.2, +4.0]; (+2.7 [+0.4, +4.7]); +8.5 [+2.6, +13.9] (independent draws per suite)",
    "results/method_own/boot_independent.md; scratch/audit9a/part_E_l2.tsv (fork E, own resampling)", "seen task-level",
    "+0.549 [−1.24, +2.40]; +1.952 [−0.26, +3.98]; +2.682 [+0.39, +4.72]; +8.522 [+2.74, +13.95] (30 runs; file ends within |z| ≤ 1.3)", "match", "", 2, R0)
add(d, "L61", "the registered run drew the four suites together: [−1.1, +2.6], [−0.2, +4.4], [+0.4, +4.9], [+3.7, +13.2]", "results/audit/round-08.csv; predictions.tsv Q47 outcome",
    "A8-124", "as registered", "match", "accepted by reference", 1, R0)
add(d, "L61-62", "inside a scene every detector within 1.3 points of the training-free score except SAFE-MLP (−4.3, interval including zero) — in the first quarter",
    "results/audit/round-08.csv", "A8-124", "as audited", "match", "accepted by reference", 1, R0)
add(d, "L62-64", "at mid-episode ... both hidden-state probes below it (SAFE-LSTM −6.1 [−10.6, −1.7])", "REPORT.md L261-263 (part_S); results/rep_probes",
    "matched pairs q .50", "SAFE-LSTM −6.1 [−10.6, −1.7]; SAFE-MLP −4.7 [−9.5, −0.1] over scenes, [−9.6, +0.4] over tasks",
    "ambiguous", "SAFE-LSTM matches; for SAFE-MLP 'below' holds over scenes only (task interval includes zero)", 1, R0)
add(d, "L64-65", "85.4 against 83.9 ... 83.8 (+1.5 [+0.2, +2.9])", "scratch/audit9a/part_E_l2.tsv; round-08.csv A8-124", "pooled with prior",
    "+1.458 [+0.17, +2.93]", "match", "", 2, R0)
add(d, "L65-67", "−0.5 [−2.1, +1.4]; 3.0 [+1.7, +4.6]; +7.3 [+0.8, +13.2]; 37.5 % false alarms at a 15 % target", "results/audit/round-08.csv", "A8-124", "as audited (frontier intervals unaffected by the coupling)", "match", "accepted by reference", 1, R0)
add(d, "L68-70", "two promoted variants +0.5 / +0.2 same-task and −0.7 / −0.2 inside a scene", "predictions.tsv Q47 outcome; round-07b audit", "(a), (d)", "+0.5 / +0.2; −0.7 / −0.2", "match", "accepted by reference", 1, R0)
add(d, "L71-73", "Twelve directions were tried, ten ... in round 7 (eleven after round 8's rehearsal evaluation); 84 distinct variants",
    "STATUS.md L34; rounds/09/REPORT.md L198-201", "-", "fifteen tried (D1–D13, D18, D19), twelve counted as serious; 84 + 13 round-9 variant rows (9 + 4)",
    "wrong", "stale since Q54 / Q55 (09:48 / 10:03); the header says section 0 is current", 1, R0)
add(d, "L80-86", "exact twin +9.2 [+6.2, +14.5] (+14.2), 1 mm +7.8 [+1.8, +15.5], 3 mm −1.5 [−5.8, +5.6] / +3.5 [−2.5, +14.1], 10 mm −1.1; geometry +1.4; −17.3 to +3.9, every interval including zero and reaching up to +13.6; 5 to 11 (5 to 8 main rows); charged −249 to −1,053",
    "results/audit/round-08.csv", "A8-128, A8-129, A8-R34", "+9.15 …; −17.30 to +3.94; −248.96 to −1052.65; shift 5.2–10.7", "match", "accepted by reference", 1, R0)
add(d, "L86-88", "Two of the ten tasks, new to the method and 40 % of the pairs, pull the 3 mm result down (−4.4 there, +0.4 on the other eight)",
    "results/audit/round-08.md §7", "re-check list", "39.1–39.6 % of the pairs, −4.4 / +0.4", "match", "accepted by reference", 1, R0)
add(d, "L89-96", "43.8 % → 13.9 %; +7.9 / +4.4; +7.3 [+0.8, +13.2] and +3.0 [−0.6, +7.5]; +7.4 / +1.4; level after standardisation; 3 points above in the registered comparisons",
    "results/audit/round-08.csv", "A8-038, A8-040, A8-044, A8-051, A8-057, A8-058", "as audited", "match", "accepted by reference", 1, R0)
add(d, "L96-100", "Q52: +0.1 seen and +1.0 [−3.2, +5.8] unseen; +5.4 [+2.1, +8.9]; +3.1 [+0.9, +6.3]", Q52J + "; " + Q52S, "-", "+0.13; +1.03 [−3.24, +5.76]; +5.37 [+2.25, +8.88]; +3.1", "match", "", 2, R0)
add(d, "L98", "the unseen-task decision advantage is established on our own rollouts only", "as rounds/09 L58-60", "-", "-", "ambiguous", "as rounds/09/REPORT.md L58-60", 1, R0)
add(d, "L107", "even then no movement of the decision frontier is resolved on 180 scenes", "results/audit/round-08.md §7", "A8-R37", "resolved wording", "match", "", 1, R0)
add(d, "L108-109", "not resolved below any published detector on any metric or protocol of three benchmarks (some point estimates are below)", Q52J, "per setting",
    "GR00T seen frontier: stack (seed mean) − ActProbe (ens) −3.76 [−7.32, −1.17]; both as ensembles −4.24 [−7.21, −0.97]",
    "ambiguous", "holds for the means of five settings; against the stricter reference this section adopts, one setting's decision frontier is resolved below ActProbe", 2, R0)
add(d, "L110-113", "ActProbe ... (+7.3 [+0.8, +13.2]; +1.0 on the released data, not resolved) and (+5.4 [+2.1, +8.9]); SAFE among same-task rollouts of our data; training-free score on pooled metrics and about 3 points of decision value; +0.8 over the published mean",
    Q52J + "; round-08.csv A8-111, A8-124", "-", "as written", "match", "", 1, R0)
add(d, "L114-115", "Twelve directions have had an attempt, eleven of them a serious one", "STATUS.md L34; rounds/09/REPORT.md L198", "-", "fifteen / twelve", "wrong", "stale (as L71-73)", 1, R0)
add(d, "L102", "(rewritten 2026-11-21 04:43 after R1 and R6)", "git log -- REPORT.md", "aa47df5, 60a488a", "the paragraph was edited again at 06:01 and 08:10", "ambiguous", "date of the last rewrite understated", 1, R0)

# ======================================================================== paper/M/draft.md (changed lines)
d = "paper/M/draft.md"
add(d, "L12", "The released-data numbers in this draft come from ActProbe's released data, from CPU fits", "-", "-", "descriptive", "match", "no number", 1, PM)
add(d, "L21", "Abstract (draft; released-data numbers as of 2026-11-20 09:24, own-rollout and round-8 sentences added 2026-11-21 05:53)", "git log -- paper/M/draft.md", "aa47df5, 60a488a",
    "the abstract was changed again at 06:01 (Q52 sentence) and 08:10 (intervals)", "ambiguous", "date incomplete", 1, PM)
add(d, "L37", "(task-level interval [+0.2, +2.9])", "scratch/audit9a/part_E_l2.tsv", "pooled with prior", "[+0.17, +2.93]", "match", "", 2, PM)
add(d, "L37-39", "+2.0 [−0.2, +4.0]; +2.7 [+0.4, +4.7] against the mean of its seeds; independent draws per suite", "scratch/audit9a/part_E_l2.tsv", "seen task-level",
    "[−0.26, +3.98]; [+0.39, +4.72]", "match", "", 2, PM)
add(d, "L41-42", "7.3 points more decision value ([+0.8, +13.2]; re-calibrating the probe per task does not close the gap)", "results/audit/round-08.csv", "A8-040, A8-047",
    "+7.29 [+0.8, +13.2]; +7.9 after re-calibration", "match", "accepted by reference", 1, PM)
add(d, "L42-45", "released data, same three-seed ensemble: +0.1 (seen) and +1.0 (unseen, [−3.2, +5.8]); same-task +5.4 [+2.1, +8.9]; pooled +3.1 [+0.9, +6.3] stay resolved",
    Q52J + "; " + Q52S, "-", "+0.13; +1.03 [−3.24, +5.76]; +5.37 [+2.25, +8.88]; +3.1 [+0.9, +6.3]", "match", "", 2, PM)
add(d, "L46", "gives no resolved decision-value gain", "results/audit/round-08.md §7", "A8-R37", "−17.3 to +3.9, all intervals include 0", "match", "", 1, PM)
add(d, "L132", "costs our model and ActProbe 8 points of frontier level, the training-free score 6 and SAFE-LSTM 3", "results/audit/round-08.csv", "A8-R03", "8.1 / 8.2 / 6.3 / 3.2", "match", "accepted by reference", 1, PM)

# ======================================================================== STATUS.md current state (HEAD c8f02cf)
d = "STATUS.md"
add(d, "L5", "## Current state (2026-11-21 05:54)", "git log -- STATUS.md", "b009f7d, 36ae3c3", "block edited 10:44 (L3 'Updated 10:44')", "ambiguous", "heading date stale", 1, ST)
add(d, "L8-9", "+1.9 (tasks [−1.0, +5.0]); +3.8 [+1.9, +6.5]; +2.5 / +6.3; +1.5 [−0.8, +4.4], +3.0 [−0.6, +7.5]", "results/audit/round-08.csv", "A8-111", "as audited", "match", "accepted by reference", 1, ST)
add(d, "L10-11", "against ActProbe's ensemble: +0.1 seen, +1.0 [−3.2, +5.8] unseen; same-task +5.4 [+2.1, +8.9]; pooled +3.1 [+0.9, +6.3]", Q52J + "; " + Q52S, "-",
    "+0.13; +1.03 [−3.24, +5.76]; +5.37; +3.1", "match", "", 2, ST)
add(d, "L12", "SAFE's benchmark: tie on seen, +5.3 [−2.7, +18.0] on unseen", "results/audit/round-08.csv", "A8-111", "as audited", "match", "accepted by reference", 1, ST)
add(d, "L13-16", "73.0 / 72.5 / 71.1 / 64.5; pooled +1.5 [+0.2, +2.9] (independent draws); −0.5; +7.3 [+0.8, +13.2]; +3.0 [+1.7, +4.6]", "scratch/audit9a/part_E_l2.tsv; round-08.csv A8-124", "-",
    "+1.458 [+0.17, +2.93]; others as audited", "match", "", 2, ST)
add(d, "L17-20", "R1: +9.2 [+6.2, +14.5], 1 mm +7.8, 3 mm −1.5 (three +3.5 [−2.5, +14.1]); no resolved gain; charged −249 to −1,053", "results/audit/round-08.csv", "A8-128, A8-129",
    "−248.96 to −1052.65 over all rows", "match", "the earlier row-set mix (A8-147, '−264') is gone", 1, ST)
add(d, "L21-24", "Q49 refuted; Q50 / Q50b holds on unseen, fails on seen; Q52 all parts hold; established on our rollouts only", "round-08.csv A8-159; predictions.tsv", "-",
    "as written", "match", "wording 'established' as rounds/09 L58-60 (ambiguous there)", 1, ST)
add(d, "L25-29", "Round 9 so far: +0.1 / +1.0 (Q52 holds); three digest directions — none above the training-free score (Q54, Q55); Q56 being tested",
    R9S + "; predictions.tsv", "-", "best Δ STAC +1.22 (d19_pos_cum), +1.16 (d18b_stack), neither resolved; Q56 finished at 10:47 (7e550bb)",
    "ambiguous", "'none above' holds as 'none resolved above'; the Q56 clause is a live statement, outdated 3 minutes after it was written", 2, ST)
add(d, "L30", "Fifteen directions tried (D1–D13, D18, D19), twelve with a serious attempt (round 7: ten; D12; D18)", "rounds/07 §6; rounds/09 L198-201", "-",
    "13 + 2 = 15; 10 + 1 + 1 = 12", "ambiguous", "counts right; D18 as 'serious' does not meet the register's literal definition (rounds/09 L193-194)", 1, ST)
add(d, "L32-33", "Campaign 10 (2,696 episodes) is prepared; campaign 9 (direction D16, 7,000 episodes) prepared; neither starts before the re-runs are done",
    "data/smolvla_nominal/campaign10/plan.jsonl, campaign9/plan.jsonl; STOP", "line counts", "2,696; 7,000; campaign10/STOP present", "match", "", 1, ST)
add(d, "L35-37", "6 closed 06:36 (audit 154 + 42; tag round-06); 7 closed 02:02 (tag round-07); 8 closed 06:02 (audit 206 + 66; tag round-08); 9 open, first result §2.1 (Q52)",
    "git tags; results/audit/round-06.csv, round-08.csv", "tags; row counts", "round-06 tag 2fa2d2f 06:37:17 (re-check b5ffe4a 06:36:06); 196 = 154 + 42 rows; round-07 fd85edc 02:02:29; round-08 2744089 06:02:57; 272 = 206 + 66 rows",
    "match", "'first result §2.1' is true but round 9 has §2.1–2.5 by now", 1, ST)
add(d, "L40-44", "1,148 trainings bit-identical (G1); campaigns 1, 2, 4 and 23 validation units (17 of 4,182; 0 of 500); π0.5 1,500: 76 of 1,069, 9.4 %; 150 probes; S-A … S-E (05:31–05:51)",
    "results/gpu0_rerun/g0d_G2_numbers.md; results/audit/round-08.md §7 (A8-R52, A8-R53); part_S header rows", "-",
    "0 of 500; validate 4 + _validate_perturb 19 = 23; S-D 05:31–05:41, S-E 05:42–05:51", "match", "17 of 4,182 and 76 of 1,069 as part_S / A8-R52", 1, ST)
add(d, "L45-47", "Running: π0 re-run (started 04:07; about 135 episodes/h; 1,074 + 273 episodes; 10.9 GB); SAFE-MLP sweep rebuild S-C3 (tmux ap-g0c-SC3, CPU)",
    "results/rep_probes_sweep/REBUILT_FROM_VALID.txt; STATUS.md L59", "finished", "S-C3 finished 2026-11-21 07:14:57; ap-g0c-SC3 is no longer in the block's own tmux list (L59)",
    "wrong", "stale S-C3 clause; π0 rate / GB live (not checked); start 04:07 here and in effect.md, 04:05 in REPORT.md", 1, ST)
add(d, "L48-50", "Paper B patched S-B to S-E (committed 06:42: 398 rows, 219 numbers updated, 44 re-worded, 48 pending); [exp-PB] now re-runs my two check scripts ...",
    "results/gpu0_rerun/drafts_patchlist_B.md at b05a123 / HEAD; pb_lead_check_*.txt", "Rows line",
    "b05a123 06:42: 398 / 219 / 44 / 48 (match); current list (885ffbe 07:21): 399 / 228 / 49 / 30; pb_lead_check files written 06:45–06:46; [exp-PB] not in the 'agents running' line (L56)",
    "ambiguous", "the dated counts are right but superseded; '[exp-PB] now re-runs' is stale", 1, ST)
add(d, "L51-52", "Next: stage S-F after π0, S-G (figures); effect.md complete; verdicts G3 (after S-C3 and S-F), G5", "results/gpu0_rerun/headline_S-G.md; git 52907a5, 432b8c6", "-",
    "S-G ran at 08:07 (13 figures redrawn; Fig. 19 waits for π0)", "wrong", "stale: S-G is done except Fig. 19", 1, ST)
add(d, "L53-54", "about 13 GB of GPU 1 free while π0 runs alone", "-", "-", "-", "not-checked", "live quantity", 1, ST)
add(d, "L56-61", "agents running; smoke 06:04–06:09; tmux list; disk 68.5 GB of 80, projected 77 GB", "JOURNAL.md [exp-C10P] 06:10", "smoke times",
    "smoke 06:04:43–06:09:10", "not-checked", "live quantities (smoke times match the journal); REPORT.md §5 gives 69.8 GB at 07:48", 1, ST)

# ======================================================================== predictions.tsv
d = "predictions.tsv"
add(d, "Q52 outcome", "(a) +1.3 / +2.0 (42.3 vs 41.0; 30.3 vs 28.3); (b) +1.0 [−3.2, +5.8] (π0 −7.6, OpenVLA +2.4, GR00T −2.0, π0.5-S +5.5, multi +6.8); (c) +0.1 [−2.5, +3.2]; (d) +1.2 [−3.2, +6.0] / +0.3 [−2.2, +3.3]; (e) +5.4 [+2.1, +8.9] (70.7 vs 65.3; unseen +3.7 [−0.6, +9.4]); (f) +3.1 [+0.9, +6.3] (77.2 vs 74.2); commit cf1f9d9; reproduction exact",
    Q52J + "; " + Q52S + "; q52_ensemble_reference.md", "-", "all values as derived in the rounds/09 rows; cf1f9d9 05:59:46 holds the md / json", "match", "", 2, PR)
add(d, "Q52 verdict", "(a)–(f) hold; decision value +0.1 / +1.0 neither resolved; same-task +5.4 resolved, +3.7 no longer resolved; pooled +3.1 resolved", "predictions.tsv Q52 prediction; " + Q52J, "mechanical",
    "as rounds/09 L56 row; registered unseen same-task [+0.1, +8.6] → ensemble [−0.6, +9.4]", "match", "", 2, PR)
add(d, "Q54 outcome", "D19 −0.7 [−3.1, +1.6], −0.6 [−2.9, +1.6], +1.2 [−0.9, +3.1], −6.6 [−10.3, −2.9]; D18 −6.4 [−8.6, −3.8] (ensemble −5.1), −8.6 [−11.2, −5.7], stack −4.3 [−7.1, −1.2]; D9 −0.2 [−2.1, +3.4], −1.2 [−3.1, +0.0], logistic −5.6; (d) −1.2 to −20.0; +2.0 [+0.4, +3.2], +0.9 [−0.4, +2.1], all_gbt +3.2 [+1.4, +5.2]; (e) +0.86 [+0.21, +1.87], +1.25 [+0.23, +1.95]; sanity 50.0, 40.5 / 27.1; 0 locked requests",
    R9S + "; " + R9M, "-", "every value as derived (rounds/09 table rows; ensemble −5.07; d9 − all_gbt −0.171 [−2.05, +3.23], file [−2.10, +3.43]); lookup 50.0 in every cell (r9_screen §9); locked uids 0",
    "match", "", 2, PR)
add(d, "Q54 verdict (parts)", "(a) fails for one of four; (b) fails (−6.4, −8.6); (c) holds; (d) holds; (e) fails - two variants meet the promotion test", "predictions.tsv Q54 prediction; " + R9S, "mechanical",
    "as rounds/09 L178", "match", "", 2, PR)
add(d, "Q54 verdict (sentences)", "Hypothesis stands: none of the three directions beats the training-free score ... both qualifying variants are below the already evaluated all_gbt on every development number",
    R9S + "; " + R9M, "-", "as rounds/09 L149-150 and L180-181", "wrong", "'every development number' is contradicted by q = .50 same-task AUROC and the false-alarm spread (rounds/09 L180-181); 'beats' as ambiguous there", 2, PR)
add(d, "Q55 outcome", "(a) 51.3 [47.3, 55.0] / 49.8 [46.2, 52.1] (single seeds 43.3 to 59.9; whole-trajectory 40.5 / 27.1); (b) −7.0 [−9.5, −4.2] (seeds 69.9 / 66.2 / 62.6; ensemble −4.5 [−6.9, −2.1]); (c) −0.7 [−2.7, +0.9]; (d) +1.2 [−0.5, +2.9], −2.4 [−4.4, −0.8]; (e) only d18b_stack, +0.7 [+0.3, +1.4]; calls elapsed 50.0 in 32 cells; 0 locked requests",
    R9S + "; " + R9B, "-", "every value as derived (control 51.344 / 49.783 with own intervals [47.40, 55.07] / [46.33, 52.17]; d18b_stack dec10 +0.74 [+0.30, +1.37])", "match", "", 2, PR)
add(d, "Q55 verdict (parts)", "(a) holds; (b) fails (7 points below); (c), (d), (e) hold; D18 has had its serious attempt", "predictions.tsv Q55 prediction; " + R9S, "mechanical",
    "as rounds/09 L191", "match", "'serious attempt' as rounds/09 L193-194 (ambiguous there)", 2, PR)
add(d, "Q55 verdict (wording)", "(a) holds - the length coupling is gone", R9B + " §6", "control seeds", "as rounds/09 L185", "ambiguous", "3 of 12 single-seed control values have intervals excluding 50", 2, PR)
add(d, "Q25 outcome", "−2.0 [−6.9, +2.9] [−5.2, +0.5] at 25 % (58.7 vs 60.7); −0.0 [−4.9, +4.7] [−6.4, +6.6] at 50 % (75.5 vs 75.5); −3.1 / −0.5; −1.0 / −1.6; −2.2 / −0.5; at most +0.7 / +1.0; S-C3 07:14; lr1e-5_reg1e-1",
    "results/rep_probes_sweep/test_results.csv, transparency_test_all_configs.csv, REBUILT_FROM_VALID.txt", "rows S1 / S3 global, per_fold",
    "−2.02 [−6.87, +2.86] [−5.16, +0.47] (58.66 vs 60.67); −0.00 [−4.91, +4.74] [−6.42, +6.63] (75.46 vs 75.46); S3 −3.11 / −0.49; S1 per fold −1.01 / −1.60; S3 per fold −2.23 / −0.49; max +0.71 / +0.98; finished 07:14:57",
    "match", "", 1, PR)
add(d, "Q25 verdict", "holds; confirmed after the rebuild (mid-episode +2.0 → −0.0)", "predictions.tsv Q25 prediction", "≤ +3 points", "−2.0 / −0.0 ≤ +3", "match", "", 1, PR)
add(d, "Q47 verdict (60a488a)", "SAFE-MLP 4.2-4.8 below, resolved over scenes; over tasks not resolved once the draws are independent per suite: [−0.2, +8.9] against all_gbt",
    "scratch/audit9a/part_E_l2.tsv (fork E); boot_independent.md", "all_gbt / all_stack − SAFE-MLP",
    "+4.21 / +4.42 / +4.76; scenes lower end all_gbt +0.43 (own +0.44), all_stack +0.09 (own +0.15, 3 of 30 own runs include 0); tasks [−0.24, +8.88] (own [−0.28, +9.04])",
    "match", "'resolved over scenes' is marginal for all_stack", 2, PR)

# ======================================================================== results.tsv
d = "results.tsv"
add(d, "q52_ensemble_reference_released_data key_metric", "+0.1 [−2.5, +3.2] seen, +1.0 [−3.2, +5.8] unseen (+1.5 / +3.0); same-task +5.4 [+2.1, +8.9], +3.7 [−0.6, +9.4] (+6.3 / +3.8); pooled +3.1 [+0.9, +6.3] (+3.8)",
    Q52J + "; " + Q52S, "-", "as derived", "match", "", 2, RT)
add(d, "q52_ensemble_reference_released_data description", "Q52 all six hold; registered at b027bde; ... established on our rollouts only (+7.3 [+0.8, +13.2])", "git; " + Q52J, "-",
    "b027bde 05:54:51", "ambiguous", "'established' as rounds/09 L58-60", 1, RT)
add(d, "gpu0_rerun_stage_SC3_safe_mlp_sweep key_metric", "60 sweep trainings + test seeds; −1.0 / +2.0 → −2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7]; SAFE's criterion −1.6 / +0.8 → −3.1 / −0.5; released −0.6 / −1.3 → −3.4 / −4.7",
    "results/rep_probes_sweep/test_results.csv (+ snapshot via headline_S-C3.md, part_F)", "S1 / S3 global; reference rows", "−2.02 / −0.00; −3.11 / −0.49; −3.42 / −4.72; 12 configs × 5 folds = 60", "match", "before-values as headline_S-C3 (part_F)", 1, RT)
add(d, "gpu0_rerun_stage_SC3_safe_mlp_sweep description", "started at commit ce085f4, finished 07:14, no failed step; Q25 confirmed; drafts updated by [exp-PB] (885ffbe)",
    "REBUILT_FROM_VALID.txt; git", "-", "ce085f4, 07:14:57, failed steps 0; 885ffbe 07:21:16 [exp-PB]", "match", "", 1, RT)
add(d, "gpu0_rerun_stage_SC3_safe_mlp_sweep description", "CPU, 27,748 s", "-", "grep of results/, logs/, JOURNAL.md", "not found", "no-source", "", 1, RT)
add(d, "gpu0_rerun_stage_SC3_safe_mlp_sweep n_episodes", "2750", "-", "-", "-", "not-checked", "the episode set behind 2,750 not traced", 1, RT)
add(d, "r9_screen_digest_directions key_metric", "73.2; −0.7 / −0.6, +1.2 [−0.9, +3.1], −6.6; −6.4 [−8.6, −3.8], −8.6; +0.1 (against all_gbt −0.2); frontier vs all_gbt alarm negative for all nine; 3840",
    R9S + "; " + R9M, "-", "as derived; 3,840 development rows", "match", "", 2, RT)
add(d, "r9_screen_digest_directions description", "Q54: (c), (d) hold, (a), (b), (e) fail, all in the direction of worse than predicted. Nothing promoted. ... couples the loss to episode length",
    "predictions.tsv Q54; " + R9M, "-", "(e) fails because two variants met the promotion test (more than predicted)", "ambiguous", "'all ... worse' does not fit (e)", 1, RT)
add(d, "r9b_screen_margin_objective_prefix key_metric", "−7.0 [−9.5, −4.2] (ensemble −4.5); −0.7; +1.2 [−0.5, +2.9] and −2.4; control 51.3 / 49.8", R9S + "; " + R9B, "-", "as derived", "match", "", 2, RT)
add(d, "r9b_screen_margin_objective_prefix description", "The prefix maximum removes the length coupling of the first screen but not the deficit. Flaw: call indices fitted LIBERO-10 only. Nothing promoted.",
    R9B, "-", "as rounds/09 L185", "ambiguous", "single-seed controls as rounds/09 L185", 2, RT)
add(d, "smolvla_campaign7_image_noise note (today)", "failure rate 30.9 % vs 30.9 %, correlation with clean rollouts of other seeds 0.459, flips 16.9 % unchanged; Q26 confirmed",
    "results/sensor/summary.md (REBUILT_FROM_VALID)", "N1 pooled; N4 pooled (ii); N2 pooled", "30.9 / 30.9; 0.459; 16.9 [14.7, 19.2]", "match", "", 1, RT)
add(d, "smolvla_campaign4_displacement note (today)", "0.46 / 0.44 / 0.35 / 0.21 / 0.17; flips at 0.1 mm 15.8 % [12.8, 18.8]",
    "results/perturb/S3_different_noise.csv; summary.md S2", "icc_cross pooled; 0.1 mm disagree", "0.4588 / 0.4394 / 0.3549 / 0.2132 / 0.1749; 15.8 [12.8, 18.8]", "match", "", 1, RT)

# ======================================================================== RELATED_WORK.md §6, internal numbers (fork W left them)
d = "RELATED_WORK.md"
RW = "RELATED_WORK.md §6"
add(d, "L292-294", "Our re-implementation of the objective on own rollouts (round 9, Q54 / Q55) is 5 to 7 points below the training-free score among same-task rollouts",
    R9S, "D18 rows", "same-task pairs: −6.39 (Q54 seed mean), −5.07 (Q54 ensemble), −7.05 (Q55 seed mean), −4.54 (Q55 ensemble); same-scene pairs −8.63 / −9.48",
    "ambiguous", "covers three of the four same-task rows; rounds/09 §2.3 says '5 to 9' (all D18 GRU rows of Q54). Supported: '4.5 to 7 points (same-task pairs), up to 9.5 with same-scene pairs'", 2, RW)
add(d, "L294", "(a shuffled-label model scored 40.5 / 27.1)", R9S, "sanity_d18_gru_task_shuffled", "40.462 / 27.087", "match", "", 2, RW)
add(d, "L301-303", "range normalisation −0.7 among same-task rollouts and −9 points of decision frontier; position dimensions only +1.2 (not resolved)", R9S + "; " + R9M,
    "-", "−0.691; −8.9 (vs STAC alarm); +1.219 [−0.86, +3.06]", "match", "", 2, RW)
add(d, "L312-313", "Our re-implementation of its hidden-state feature adds nothing to the boosted model on own rollouts (round 9 Q54)", R9S + "; " + R9M, "Δ all_gbt",
    "−0.171 same-task, −1.17 frontier", "match", "", 2, RW)

# ======================================================================== registration and method checks
d = "-"
add("predictions.tsv", "Q52 registration", "registered before any number", "git log -S; scratch/q52/jobs mtimes", "b027bde",
    "row first at b027bde 05:54:51; jobs 05:57:14–05:57:46; results cf1f9d9 05:59:46; id/date/commit/hypothesis/prediction/planned_analysis byte-identical to the first commit", "match", "", 1, MC)
add("predictions.tsv", "DR-B2, Q53 registration", "registered before any campaign-10 episode; consistent with rounds/09 §1c", "git; data/smolvla_nominal/campaign10", "cdf7a74",
    "rows first at cdf7a74 06:38:25; campaign10 holds LOCK, meta, plan (2,696), selection, STOP, units — no episode record; STOP present; columns byte-identical", "match",
    "§1c omits DR-B2's interval conditions", 1, MC)
add("predictions.tsv", "Q54 registration", "registered before any fit; consistent with rounds/09 §1e", "git; scratch/r9/scores dates", "5fc0263",
    "row first at 5fc0263 09:12:04; code 9dc96f2 09:23:44; first score file 09:24:17 (stac_single), variants from 09:33; results eee4f0e 09:46; columns byte-identical", "match",
    "§1e paraphrase weaker than the registration (rounds/09 L142-144)", 1, MC)
add("predictions.tsv", "Q55 registration", "registered before any prefix-maximum fit", "git; scratch/r9/scores dates", "fc82dc2",
    "row first at fc82dc2 09:48:03; code 35993ad 09:50:51; first d18b score 09:52:32; results 69635a2 10:01:51; columns byte-identical", "match", "", 1, MC)
add("predictions.tsv", "Q25, Q47 prediction columns", "unchanged since registration", "git (scripts/audit9a_predhist.py)", "-",
    "hypothesis / prediction / planned_analysis byte-identical; Q47's commit column was filled in 5 s after registration (08be9e9, 9033e75)", "match", "", 1, MC)
add("data/smolvla_nominal/_smoke_c10", "-", "6 smoke episodes; no analysis output uses them", "grep -rl _smoke_c10 scripts src results", "-",
    "6 lines in episodes.jsonl; referenced only by c10_plan.py, c10_check_episodes.py, c10_smoke.sh, c10_tests.py, c10_tests_launch.json, c10_prepare.md; not by c10_analyze / c10_features / c10_regress / r9 / q52",
    "match", "", 1, MC)
add("scratch/r9/scores", "-", "no locked episode in any saved development score file", "cache/e3/protocol/lock.json; scripts/audit9a_r9_l2.py", "-",
    "2,160 locked uids; 31 files, 238,080 entries: 0 locked; panel.pkl / panel_b.pkl raw search 0; chunkstats.pkl: 3,840 dev keys, 0 locked (66 raw substring hits are prefixes such as …|init1 inside …|init10; 0 exact)",
    "match", "", 2, MC)
add("scratch/r9/scores", "-", "valid data only", "e3_screen.load_dev (guarded loader)", "-", "3,840 development episodes, gpu == '1' for all (store asserts it)", "match", "", 2, MC)
add("scratch/q52/jobs", "-", "valid data only", "results/gpu0_rerun (G1)", "-", "released-data trainings re-run bit-identical (G1); saved scores read through m_eval loaders (prefer_valid)", "match", "", 1, MC)
add("rounds/07 erratum inputs", "-", "valid data only; locked episodes", "fork E", "-", "4,000 test-fold episodes, all GPU 1; the view-'all' test intervals include locked episodes by design (test evaluation, not a development screen)",
    "match", "locked episodes read by the test-evaluation recomputation, as by [exp-Boot]; the lock rule binds development screens", 1, MC)

# ======================================================================== assemble
for i, r in enumerate(rows, 1):
    r["id"] = f"A9-{i:03d}"
parts = []
for p in ("part_S.csv", "part_E.csv", "part_F.csv", "part_W.csv"):
    with open(RUN / "scratch/audit9a" / p) as fh:
        parts += list(csv.DictReader(fh))
for r in parts:  # harmonise: the same claim 'S-C3 finished 07:22' is wrong in part S (A9-S125)
    if r["id"] == "A9-F001":
        r["match"] = "wrong"
        r["note"] = (r["note"] + " | " if r["note"] else "") + "status set to wrong by the merging auditor, as A9-S125 (same claim in REPORT.md §5)"
allrows = rows + parts
VOC = {"match", "wrong", "off-by-one-last-digit", "ambiguous", "no-source", "not-checked"}
bad = [r["id"] for r in allrows if r["match"] not in VOC]
assert not bad, bad
ids = [r["id"] for r in allrows]
assert len(ids) == len(set(ids)), "duplicate ids"
out = RUN / "results/audit/round-09a.csv"
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=H)
    w.writeheader()
    for r in allrows:
        w.writerow({k: r.get(k, "") for k in H})
tot = OrderedDict()
for r in allrows:
    tot.setdefault(r["part"], Counter())[r["match"]] += 1
cols = ["match", "wrong", "off-by-one-last-digit", "ambiguous", "no-source", "not-checked"]
print("| part | rows | " + " | ".join(cols) + " |")
allc = Counter()
for p, c in tot.items():
    allc.update(c)
    print(f"| {p} | {sum(c.values())} | " + " | ".join(str(c[k]) for k in cols) + " |")
print(f"| **all** | **{sum(allc.values())}** | " + " | ".join(f"**{allc[k]}**" for k in cols) + " |")
print("level 2 rows:", sum(1 for r in allrows if str(r["level"]) == "2"))
for r in allrows:
    if r["match"] not in ("match", "not-checked"):
        print(r["match"], "|", r["id"], "|", r["document"], r["location"], "|", r["quoted"][:110], "|", r["rederived"][:140])
