# Number audit of round 9, first pass (Q52, campaign-10 smoke test, Q53 / DR-B2 choices, Q54, Q55; round-7 erratum; top-level REPORT.md; patched effect / figure texts; RELATED_WORK §6)

[exp-Audit9a], 2026-11-21 11:05 (CST, from `date`). I produced none of the audited numbers and wrote none of the texts. One row per audited statement in `results/audit/round-09a.csv`. The columns and the status vocabulary are those of `round-08.csv`: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous`, `no-source`, `not-checked`. `level` 1 = looked up in the result file; `level` 2 = recomputed with my own code. Rows accepted by reference cite the earlier audit row.

**What was audited, at which version.** Audit started at 10:43 on HEAD 4084999. Six commits landed meanwhile (Q56 registered and evaluated, round 9 §1g and §2.5, two STATUS edits). REPORT.md, paper/M, results/gpu0_rerun/*, paper/figures/README.md, RELATED_WORK.md and the audited predictions / results rows are unchanged between 4084999 and HEAD c8f02cf. STATUS.md was audited at c8f02cf (its 10:44 edit is inside the block). Out of scope and not audited: rounds/09 §1g and §2.5, Q56, the q56 ledger row.

**How the work was split.** Four parts were done by forked copies of this auditor, with the same rules and briefing, and are merged here:
- part S: REPORT.md header, §1, §2–5;
- part E: the round-7 erratum, with its own resampling;
- part F: effect.md, the two headline files, the figure README;
- part W: RELATED_WORK §6 against the arXiv pages, with a web tool.

I did rounds/09, REPORT.md §0, paper M, STATUS, predictions, results.tsv, registrations, the level-2 runs for Q52 and Q54 / Q55, and the consistency table. Row-id prefixes: A9-0xx (mine), A9-S, A9-E, A9-F, A9-W.

**Rules kept.**
- CPU only (`CUDA_VISIBLE_DEVICES=""`), one thread per process (environment and `os.environ`), nice 15, at most four processes at once.
- No evaluation entry point, pipeline, training or rollout was run. Saved scores were read through the projects' loaders (`m_eval.ref_scores / var_scores`, `e3_screen.load_dev` with the lock guard on). All metrics and resampling are my own code.
- Development-score recomputation touched no locked episode (§4). The erratum's test intervals include locked episodes by design; this is a test evaluation, not a screen.

**Scripts** (all `scripts/audit9a_*.py`):
- `q52_l2` → `scratch/audit9a/q52_l2.txt`, `q52_l2_sametask.json`;
- `r9_l2` → `r9_l2.txt`, `r9_l2.json`, which also runs the lock check;
- `predhist` → `predhist.txt`;
- `build` (CSV) and `md` (this file);
- the forks' `audit9a_S_*`, `audit9a_E_*`, `audit9a_F_*`.

## 1. Totals

Per text:

| text | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| rounds/09/REPORT.md | 88 | 68 | 3 | 0 | 13 | 0 | 4 |
| REPORT.md (top level) | 151 | 110 | 5 | 1 | 20 | 0 | 15 |
| paper/M/draft.md (diff b106d41) | 8 | 7 | 0 | 0 | 1 | 0 | 0 |
| STATUS.md (current state) | 17 | 9 | 2 | 0 | 4 | 0 | 2 |
| predictions.tsv | 11 | 9 | 1 | 0 | 1 | 0 | 0 |
| results.tsv | 12 | 7 | 0 | 0 | 3 | 1 | 1 |
| RELATED_WORK.md §6 | 36 | 27 | 0 | 0 | 3 | 0 | 6 |
| registration and method checks | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| rounds/07/REPORT.md §10 | 35 | 34 | 0 | 1 | 0 | 0 | 0 |
| results/gpu0_rerun (effect.md, headline_S-C3, headline_S-G) | 40 | 34 | 2 | 0 | 2 | 0 | 2 |
| paper/figures/README.md | 26 | 25 | 0 | 0 | 0 | 0 | 1 |
| **all** | **434** | **340** | **13** | **2** | **47** | **1** | **31** |

Per part as in the CSV:

| text | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| rounds/09/REPORT.md | 81 | 62 | 2 | 0 | 13 | 0 | 4 |
| REPORT.md §0 (diff b106d41) | 20 | 14 | 2 | 0 | 4 | 0 | 0 |
| paper/M/draft.md (diff b106d41) | 8 | 7 | 0 | 0 | 1 | 0 | 0 |
| STATUS.md (current state) | 17 | 9 | 2 | 0 | 4 | 0 | 2 |
| predictions.tsv | 11 | 9 | 1 | 0 | 1 | 0 | 0 |
| results.tsv | 12 | 7 | 0 | 0 | 3 | 1 | 1 |
| RELATED_WORK.md §6 | 36 | 27 | 0 | 0 | 3 | 0 | 6 |
| registration and method checks | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| REPORT.md header | 18 | 13 | 1 | 0 | 3 | 0 | 1 |
| REPORT.md §1 | 18 | 14 | 0 | 0 | 2 | 0 | 2 |
| REPORT.md §2 | 66 | 55 | 1 | 0 | 6 | 0 | 4 |
| REPORT.md §3 | 10 | 5 | 0 | 0 | 1 | 0 | 4 |
| REPORT.md §4 | 9 | 6 | 0 | 0 | 2 | 0 | 1 |
| REPORT.md §5 | 10 | 3 | 1 | 1 | 2 | 0 | 3 |
| rounds/07/REPORT.md §10 | 35 | 34 | 0 | 1 | 0 | 0 | 0 |
| effect.md | 17 | 14 | 2 | 0 | 1 | 0 | 0 |
| headline_S-C3.md | 11 | 10 | 0 | 0 | 1 | 0 | 0 |
| headline_S-G.md | 12 | 10 | 0 | 0 | 0 | 0 | 2 |
| paper/figures/README.md | 26 | 25 | 0 | 0 | 0 | 0 | 1 |
| rounds/09/REPORT.md §1e (web) | 7 | 6 | 1 | 0 | 0 | 0 | 0 |
| **all** | **434** | **340** | **13** | **2** | **47** | **1** | **31** |

135 rows are level 2.

**In one line.** Every number I or the forks recomputed equals its result file:
- the Q52 frontier contrasts exactly;
- the Q52 same-task intervals within Monte-Carlo error;
- all 25 own-rollout development rows of Q54 / Q55 exactly (seen q = .25 / .50), and their task-level intervals with |z| ≤ 2.65;
- the erratum's nine rows with |z| ≤ 2.41.

The non-matches are of four kinds:
- **Stale state statements (the largest group):** directions counts, S-C3 "running" / "07:22", figures "not yet rebuilt", round-9 paragraph.
- **Three wrong counts:** D9 "two variants", Q13 among the "six held", the FARM rank "last".
- **Wrong wording:** one claim "below all_gbt on every development number", which appears twice.
- **Wordings that claim more than the numbers:** "as predicted", "the length coupling is gone", "changes nothing", "established on our rollouts only", "serious attempt" for D18, "none beats".

## 2. Every non-match

### wrong

| id | file:line | as written | derived, from where |
|---|---|---|---|
| A9-066 | rounds/09/REPORT.md:L180-181 | both are below all_gbt, which is already evaluated on the test folds, on every development number | same-task q = .50: d18_stack 87.86, d9_gbt_hsmean32 87.70 against all_gbt 86.72; false-alarm sd 10.6 / 16.0 against 17.1; d9 unseen q.25 74.48 against 73.48 — supported: below all_gbt on seen same-task q = .25, decision value and frontier (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); results/method_own/r9_screen.md / r9_screen.tsv §3) |
| A9-080 | rounds/09/REPORT.md:L199 | D9 (two variants over two rounds) | one variant in round 7 (progress templates) + two in round 9 (d9_gbt_hsmean32, d9_logit_hsmean32) = three (rounds/07/REPORT.md L306, L841; rounds/08/REPORT.md L404; results/method_own/r9_screen.md / r9_screen.tsv) |
| A9-091 | REPORT.md:L71-73 | Twelve directions were tried, ten ... in round 7 (eleven after round 8's rehearsal evaluation); 84 distinct variants | fifteen tried (D1–D13, D18, D19), twelve counted as serious; 84 + 13 round-9 variant rows (9 + 4) — stale since Q54 / Q55 (09:48 / 10:03); the header says section 0 is current (STATUS.md L34; rounds/09/REPORT.md L198-201) |
| A9-100 | REPORT.md:L114-115 | Twelve directions have had an attempt, eleven of them a serious one | fifteen / twelve — stale (as L71-73) (STATUS.md L34; rounds/09/REPORT.md L198) |
| A9-122 | STATUS.md:L45-47 | Running: π0 re-run (started 04:07; about 135 episodes/h; 1,074 + 273 episodes; 10.9 GB); SAFE-MLP sweep rebuild S-C3 (tmux ap-g0c-SC3, CPU) | S-C3 finished 2026-11-21 07:14:57; ap-g0c-SC3 is no longer in the block's own tmux list (L59) — stale S-C3 clause; π0 rate / GB live (not checked); start 04:07 here and in effect.md, 04:05 in REPORT.md (results/rep_probes_sweep/REBUILT_FROM_VALID.txt; STATUS.md L59) |
| A9-124 | STATUS.md:L51-52 | Next: stage S-F after π0, S-G (figures); effect.md complete; verdicts G3 (after S-C3 and S-F), G5 | S-G ran at 08:07 (13 figures redrawn; Fig. 19 waits for π0) — stale: S-G is done except Fig. 19 (results/gpu0_rerun/headline_S-G.md; git 52907a5, 432b8c6) |
| A9-131 | predictions.tsv:Q54 verdict (sentences) | Hypothesis stands: none of the three directions beats the training-free score ... both qualifying variants are below the already evaluated all_gbt on every development number | as rounds/09 L149-150 and L180-181 — 'every development number' is contradicted by q = .50 same-task AUROC and the false-alarm spread (rounds/09 L180-181); 'beats' as ambiguous there (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); results/method_own/r9_screen.md / r9_screen.tsv) |
| A9-S008 | REPORT.md:L14-15 | Twelve directions tried, eleven seriously | twelve with a serious attempt (round 7's ten, D12 in round 8, D18 in round 9) and fifteen with an attempt (plus D9, D11, D19 without a serious attempt) — stale since 10:02 (Q55); undated statement of today's state; same count in §4 item 12 (L389-390) (rounds/09/REPORT.md) |
| A9-S098 | REPORT.md:L301-303 | Seventeen predictions ... (Q4, Q10–Q25); of these seventeen, eleven failed in at least one part (Q4, Q12, Q14–Q17, Q19–Q22, Q24) and six held throughout (Q10, Q11, Q13, Q18, Q23, Q25) | 17 registered ✓; Q13's verdict is 'first half holds on seed means; second holds for SAFE-MLP only' (outcome: SAFE-LSTM first call 55.8, outside 50 ± 5), i.e. one part fails: 12 failed in at least one part, 5 held throughout (Q10, Q11, Q18, Q23, Q25) — mechanical reading of the verdict column; Q16 ('holds for SAFE-LSTM, fails for SAFE-MLP') is counted as failed, Q13 is the same pattern (predictions.tsv) |
| A9-S125 | REPORT.md:L408-409 | The SAFE-MLP sweep rebuild (ap-g0c-SC3) finished at 07:22 | 'g0b_rebuild S-C3 done' at 07:14:57; 07:22 is the lead's journal heading (JOURNAL.md L1419) and effect.md's sub-heading (logs/gpu0_rerun/g0b_rebuild_S-C3.log) |
| A9-F001 | results/gpu0_rerun/effect.md:L104 | Stage S-C3 ... finished 2026-11-21 07:22 | stage finished 07:14:57; headline_S-C3 written 07:18; 07:22:24 = commit e8f3440 of this write-up — 07:22 is the write-up time, not the stage's end; predictions.tsv Q25 says 07:14; REPORT.md §5 also says 'finished at 07:22' \| status set to wrong by the merging auditor, as A9-S125 (same claim in REPORT.md §5) (results/rep_probes_sweep/REBUILT_FROM_VALID.txt; compare_S-C3.md L3; git) |
| A9-F015 | results/gpu0_rerun/effect.md:L123-124 | Not yet rebuilt: ... all figures (S-G) | S-G ran: 13 figures redrawn, 7 S-A figures byte-identical, only Fig. 19 (two files) pending π0 — stale since 08:07 (the section was written at 07:22 and not updated after S-G); file header still says 'updated 05:57' (results/gpu0_rerun/headline_S-G.md; git 52907a5 (2026-11-21 08:07)) |
| A9-W035 | rounds/09/REPORT.md:L125 | while being last on seen tasks (61.2 against 83.6) | STAC-Single 61.23 (FARM 83.62) is 9th of 16; seven methods are lower: PCA-KMeans 56.93, Translation Variance 58.20, Rotation Variance 53.38, Gripper Variance 48.23, Action Total Variance 48.09 (lowest), Cluster Entropy 50.10, STAC 50.06 — the numbers 61.2 / 83.6 match; 'last' holds only among the four rows quoted (FARM 83.6 / SAFE-MLP 78.2 / SAFE-LSTM 72.4 / STAC-Single 61.2). Supported: 'below every learned detector of the table on seen tasks (61.2 against 83.6)' or 'last of the four' (https://arxiv.org/html/2609.11445) |

### off-by-one-last-digit

| id | file:line | as written | derived, from where |
|---|---|---|---|
| A9-S130 | REPORT.md:L419-420 | another user's jobs ran on GPU 1 during the night of 18–19 November; ... twice I took my own worker off that GPU (JOURNAL.md 20:53, 21:55) | entries 20:53 and 21:56 (campaign-3b session ended 21:54) — 21:55 → 21:56 (JOURNAL.md) |
| A9-E030 | rounds/07/REPORT.md:L996 | is not resolved ([−0.1, +2.5] over tasks; registered [+0.1, +2.2]) | file 2,000 [−0.046274, +2.495734] -> [−0.0, +2.5] (boot_independent.md prints −0.05, rounded a second time to −0.1); registered [+0.137, +2.229] -> [+0.1, +2.2]; file 20-run mean −0.06 (0.03); own 30 runs mean [−0.06 (0.03), +2.42 (0.05)], \|z\| 0.31 / 1.45 — the lower end at one decimal is −0.0, not −0.1 (double rounding). 'not resolved' itself holds: the 2,000-draw end, the 20-run mean and my 30-run mean are all below zero, but only by about 2 MC sd (1 of my 30 runs excludes zero) — as 'at zero' as statement (3) (results/method_own/boot_independent.json; scratch/audit9a/E_boot.json (scripts/audit9a_E_boot.py)) |

### no-source

| id | file:line | as written | derived, from where |
|---|---|---|---|
| A9-142 | results.tsv:gpu0_rerun_stage_SC3_safe_mlp_sweep description | CPU, 27,748 s | not found (-) |

### ambiguous (what the numbers do support)

| id | file:line | as written | derived, from where |
|---|---|---|---|
| A9-019 | rounds/09/REPORT.md:L56 (and §1b L35-36) | (the margins shrink by 0.7 to 2.0 points, as predicted) | shrinks: frontier seen 1.33, unseen 2.00, same-task seen 0.92, same-task unseen 0.11, pooled 0.7 → 0.1 to 2.0 — the range leaves out the same-task unseen margin (0.1); §1b predicted 'shrink by 1 to 4 points' — met by the two frontier margins only (same-task 0.9 / 0.1, pooled 0.7 are below 1); and the unseen decision advantage had no sign certainty to lose (registered [−0.6, +7.5]). 'As predicted' holds for the registered ranges of Q52 (a)-(f), not for the §1b sentence (scratch/q52/jobs/*.pkl (own aggregation, scripts/audit9a_q52_l2.py); q52_ensemble_reference.md) |
| A9-021 | rounds/09/REPORT.md:L58-60 | +7.3 [+0.8, +13.2] on our own rollouts and +1.0 [−3.2, +5.8] on the released data: established on our rollouts only | +7.29 [+0.8, +13.2] (one run, one policy; ActProbe's threshold fires on 37.5 % of unseen successes); +1.03 [−3.24, +5.76] — numbers match. 'Established' rests on one evaluation run on one policy with a task-level lower end of +0.8, and R6 / Q56 show it depends on ActProbe's threshold transfer; supported: 'resolved on our rollouts, not resolved on the released data' (rounds/07 §5.11 (A8-124); scratch/q52/jobs/*.pkl (own aggregation, scripts/audit9a_q52_l2.py)) |
| A9-041 | rounds/09/REPORT.md:L142-144 | Prediction Q54: none of the three gives more than 2 points of same-task AUROC over STAC-Single with an interval excluding zero, and none adds 2 points of frontier to all_gbt | registered Q54 has five parts: also a lower bound of −2 for D19 (a), D18 within −3 to +2 (b), D9 (c), at most one promoted (e) — the plan sentence is a weaker statement than the registration: it covers (a)-upper and (d) only. §2.3's 'as predicted' follows this sentence, while three of five registered parts fail (predictions.tsv Q54) |
| A9-042 | rounds/09/REPORT.md:L144-145 | Twelve directions have failed on these rollouts | at 09:11: 13 directions with an attempt (D1–D13), 11 serious (round 7's ten + D12); most were tried on the released data, not on the own rollouts — supported: 'twelve directions have failed so far (most on the released data)' (rounds/07/REPORT.md §6; STATUS.md L34) |
| A9-044 | rounds/09/REPORT.md:L149-150 | None of the three beats the training-free score, and none adds decision value to our boosted model | none resolved above STAC-Single (best d19_pos_cum +1.22 [−0.86, +3.06], d9_gbt_hsmean32 +0.06); frontier vs all_gbt alarm −1.2 to −20.0 for all nine — second half matches. 'Beats': two variants are above STAC-Single on the point estimate; supported: 'none is resolved above the training-free score' (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); results/method_own/r9_screen.md / r9_screen.tsv) |
| A9-045 | rounds/09/REPORT.md:L150 | — as predicted, though two parts of the prediction fail by being worse than I expected | (a), (b), (e) fail: three of five; (a), (b) worse than expected; (e) fails because two variants met the promotion test (better, not worse) — the sentence reads as 'two parts fail'; three fail (the verdict line L178 says so). 'As predicted' holds for the plan sentence of §1e, not for the registration (predictions.tsv Q54; results/method_own/r9_screen.md / r9_screen.tsv §8) |
| A9-058 | rounds/09/REPORT.md:L168-169 | the range normalisation removes the scale that makes scores comparable across tasks (the same lesson as the per-task standardisation of round 8) | no analysis in the screen tests this mechanism — an explanation stated as a finding; untested here (results/method_own/r9_screen.md / r9_screen.tsv) |
| A9-062 | rounds/09/REPORT.md:L173-174 | The loss compares maxima over whole trajectories, failing episodes run to the step limit, and so the objective is coupled to episode length | the source calls this a 'probable mechanism (not proven)'; the intra term was ruled out (39.6 / 27.0 without it) — stated as established when written; Q55's control (51.3 / 49.8) later supports it (results/method_own/r9_screen.md / r9_screen.tsv §9) |
| A9-067 | rounds/09/REPORT.md:L181 | DR-E1 permits promotion, it does not require it | Q54 (e) invokes 'the unchanged rule DR-E2'; DR-E2 promotes 'the two deployable variants with the highest lower end'; r9_screen §8: 'DR-E2 would promote min(2, n) = 2' — DR-E1 alone permits; read with DR-E2 as Q54 (e) does, both qualifying variants would be promoted. Not promoting them is a decision of the lead that departs from the registered rule (stated openly, but the sentence presents it as within the rule) (predictions.tsv DR-E1 (4), DR-E2, Q54 (e); results/method_own/r9_screen.md / r9_screen.tsv §8) |
| A9-069 | rounds/09/REPORT.md:L185 | The length coupling is gone and the deficit is not. | seed-mean control 51.34 / 49.78 (seen), 50.61 / 50.82 (unseen); single seeds: 3 of 12 seed × protocol × q values have task intervals excluding 50 (seen seed 0 q.50 59.9 [52.1, 65.8]; unseen seed 2 56.0 [51.6, 61.1] and 61.7 [55.3, 71.8]) — supported: 'the seed-mean control is at chance; single seeds are not all at chance'. The deficit part matches (−7.0) (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); results/method_own/r9b_screen.md / r9_screen.tsv §6) |
| A9-072 | rounds/09/REPORT.md:L189-190 | pairing inside a scene instead of inside a task changes nothing on the same data (−0.7 [−2.7, +0.9]) | −0.715 [−2.75 (0.06), +0.85 (0.06)] (file [−2.67, +0.88]); same pair, seen: frontier −1.76 [−3.19, −0.35], dec10 −1.29 [−2.52, −0.25]; unseen same-task +1.65 [+0.02, +3.30] (scenes) — the number matches; 'changes nothing' holds for the seen same-task AUROC only — the seen decision value is resolved worse (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); results/method_own/r9b_screen.md / r9_screen.tsv §3 row-vs-row) |
| A9-076 | rounds/09/REPORT.md:L193-194 | Direction D18 has had its serious attempt (two screens, seven rows, controls): negative | seven D18 rows (3 + 4); register: ≥ 3 variants AND best one evaluated in full or failed promotion twice after a change — the best rows (d18_stack, d18b_stack) met the promotion test both times and were not promoted — the count is right; by the register's literal definition D18 is not 'seriously attempted' (no full evaluation, no failed promotion). The same applies to 'twelve with a serious attempt' (L198) and STATUS L34 (rounds/07/REPORT.md §4b register definition; results/method_own/r9_screen.md / r9_screen.tsv, results/method_own/r9b_screen.md / r9_screen.tsv) |
| A9-078 | rounds/09/REPORT.md:L198 | twelve with a serious attempt (round 7's ten, D12 in round 8, D18 here) | 10 + 1 + 1 = 12 — arithmetic right; D18's status as above (L193-194) (rounds/07 §6; rounds/08 L403) |
| A9-087 | REPORT.md:L62-64 | at mid-episode ... both hidden-state probes below it (SAFE-LSTM −6.1 [−10.6, −1.7]) | SAFE-LSTM −6.1 [−10.6, −1.7]; SAFE-MLP −4.7 [−9.5, −0.1] over scenes, [−9.6, +0.4] over tasks — SAFE-LSTM matches; for SAFE-MLP 'below' holds over scenes only (task interval includes zero) (REPORT.md L261-263 (part_S); results/rep_probes) |
| A9-096 | REPORT.md:L98 | the unseen-task decision advantage is established on our own rollouts only | - — as rounds/09/REPORT.md L58-60 (as rounds/09 L58-60) |
| A9-098 | REPORT.md:L108-109 | not resolved below any published detector on any metric or protocol of three benchmarks (some point estimates are below) | GR00T seen frontier: stack (seed mean) − ActProbe (ens) −3.76 [−7.32, −1.17]; both as ensembles −4.24 [−7.21, −0.97] — holds for the means of five settings; against the stricter reference this section adopts, one setting's decision frontier is resolved below ActProbe (scratch/q52/jobs/*.pkl (own aggregation, scripts/audit9a_q52_l2.py)) |
| A9-101 | REPORT.md:L102 | (rewritten 2026-11-21 04:43 after R1 and R6) | the paragraph was edited again at 06:01 and 08:10 — date of the last rewrite understated (git log -- REPORT.md) |
| A9-103 | paper/M/draft.md:L21 | Abstract (draft; released-data numbers as of 2026-11-20 09:24, own-rollout and round-8 sentences added 2026-11-21 05:53) | the abstract was changed again at 06:01 (Q52 sentence) and 08:10 (intervals) — date incomplete (git log -- paper/M/draft.md) |
| A9-110 | STATUS.md:L5 | ## Current state (2026-11-21 05:54) | block edited 10:44 (L3 'Updated 10:44') — heading date stale (git log -- STATUS.md) |
| A9-117 | STATUS.md:L25-29 | Round 9 so far: +0.1 / +1.0 (Q52 holds); three digest directions — none above the training-free score (Q54, Q55); Q56 being tested | best Δ STAC +1.22 (d19_pos_cum), +1.16 (d18b_stack), neither resolved; Q56 finished at 10:47 (7e550bb) — 'none above' holds as 'none resolved above'; the Q56 clause is a live statement, outdated 3 minutes after it was written (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py); predictions.tsv) |
| A9-118 | STATUS.md:L30 | Fifteen directions tried (D1–D13, D18, D19), twelve with a serious attempt (round 7: ten; D12; D18) | 13 + 2 = 15; 10 + 1 + 1 = 12 — counts right; D18 as 'serious' does not meet the register's literal definition (rounds/09 L193-194) (rounds/07 §6; rounds/09 L198-201) |
| A9-123 | STATUS.md:L48-50 | Paper B patched S-B to S-E (committed 06:42: 398 rows, 219 numbers updated, 44 re-worded, 48 pending); [exp-PB] now re-runs my two check scripts ... | b05a123 06:42: 398 / 219 / 44 / 48 (match); current list (885ffbe 07:21): 399 / 228 / 49 / 30; pb_lead_check files written 06:45–06:46; [exp-PB] not in the 'agents running' line (L56) — the dated counts are right but superseded; '[exp-PB] now re-runs' is stale (results/gpu0_rerun/drafts_patchlist_B.md at b05a123 / HEAD; pb_lead_check_*.txt) |
| A9-134 | predictions.tsv:Q55 verdict (wording) | (a) holds - the length coupling is gone | as rounds/09 L185 — 3 of 12 single-seed control values have intervals excluding 50 (results/method_own/r9b_screen.md / r9_screen.tsv §6) |
| A9-139 | results.tsv:q52_ensemble_reference_released_data description | Q52 all six hold; registered at b027bde; ... established on our rollouts only (+7.3 [+0.8, +13.2]) | b027bde 05:54:51 — 'established' as rounds/09 L58-60 (git; scratch/q52/jobs/*.pkl (own aggregation, scripts/audit9a_q52_l2.py)) |
| A9-145 | results.tsv:r9_screen_digest_directions description | Q54: (c), (d) hold, (a), (b), (e) fail, all in the direction of worse than predicted. Nothing promoted. ... couples the loss to episode length | (e) fails because two variants met the promotion test (more than predicted) — 'all ... worse' does not fit (e) (predictions.tsv Q54; results/method_own/r9_screen.md / r9_screen.tsv) |
| A9-147 | results.tsv:r9b_screen_margin_objective_prefix description | The prefix maximum removes the length coupling of the first screen but not the deficit. Flaw: call indices fitted LIBERO-10 only. Nothing promoted. | as rounds/09 L185 — single-seed controls as rounds/09 L185 (results/method_own/r9b_screen.md / r9_screen.tsv) |
| A9-150 | RELATED_WORK.md:L292-294 | Our re-implementation of the objective on own rollouts (round 9, Q54 / Q55) is 5 to 7 points below the training-free score among same-task rollouts | same-task pairs: −6.39 (Q54 seed mean), −5.07 (Q54 ensemble), −7.05 (Q55 seed mean), −4.54 (Q55 ensemble); same-scene pairs −8.63 / −9.48 — covers three of the four same-task rows; rounds/09 §2.3 says '5 to 9' (all D18 GRU rows of Q54). Supported: '4.5 to 7 points (same-task pairs), up to 9.5 with same-scene pairs' (scratch/r9/scores/*.pkl (own AUROC, own task resampling with independent draws per suite, scripts/audit9a_r9_l2.py)) |
| A9-S003 | REPORT.md:L5-6 | Paper B ... 30 markers left for the π0 checkpoint and the figures | at e90735b (07:23): 28 π0 + 1 figures marker + 1 definition = 30 occurrences (29 markers); now 31 π0 + 1 figures + 1 definition = 33 occurrences (32 markers) — three π0 markers added by the audit corrections 5aa1ef5 (07:45) — count includes the definition '[pending re-run: …]'; stale since 07:45 although the block's date is 07:23 (paper/B/draft.md; git show e90735b:paper/B/draft.md) |
| A9-S005 | REPORT.md:L7 | Section 0 is the state of the method work and is current. Section 1 is current. | Section 1's round-9 paragraph (L197-201) reports Q52 only and omits the campaign-10 smoke test (§2.2), the Q54 screen (§2.3) and Q55 (§2.4); the PRIORITY directions count is stale (row L14-15) — 'current' does not hold for §1 after 09:47 (rounds/09/REPORT.md §2.2-2.4) |
| A9-S014 | REPORT.md:L21 | Running: the π0 checkpoint (about 140 episodes per hour, then stage S-F and the figures) | 134 episodes 04:05-05:05, 149 episodes 06:23-07:23 (about 140: holds); RERUNS_DONE absent (still running); 'then ... the figures' stale: 13 figures redrawn at 08:08 (S-G except Fig. 19) — block dated 07:23; figures part stale since 08:08 (effect.md says 'about 135' and start 04:07, the log 04:05:25) (logs/rollout/pi0_campaign3b_gpu1_w0.log; git 432b8c6) |
| A9-S035 | REPORT.md:L197-199 | against its three-seed ensemble the released-data decision margins are +0.1 and +1.0; the same-task and pooled margins stay resolved | frontier +0.1 [−2.5, +3.2] seen, +1.0 [−3.2, +5.8] unseen; same-task seen +5.4 [+2.1, +8.9] resolved but unseen +3.7 [−0.6, +9.4] not; pooled +3.1 [+0.9, +6.3] resolved — 'the same-task margins stay resolved' holds on seen tasks only (rounds/09 §2.1 L60 says 'on seen tasks') (results/method/q52_ensemble_reference.md) |
| A9-S036 | REPORT.md:L199-201 | Next: the branching measurement ... it starts when the π0 re-run is done (round 9 open) | RERUNS_DONE absent: the branching measurement still waits; but the paragraph omits what round 9 has done since 06:01 (smoke test 2.2, Q54 2.3, Q55 2.4: D18 negative after its serious attempt, D19/D9 without gain) — incomplete while the header calls section 1 current (rounds/09/REPORT.md §2.2-2.4; results/gpu0_rerun/RERUNS_DONE) |
| A9-S037 | REPORT.md:L205-212 | Note (07:48): numbers replaced ...; Still pending: every number of the π0 checkpoint ... and all figures (not yet rebuilt) | 13 figures redrawn from the rebuilt results; only Fig. 19 (π0) pending — true at 07:48; stale since 08:08 (git 432b8c6; paper/figures/README.md note 08:05) |
| A9-S047 | REPORT.md:L232 | A hidden-state probe (SAFE-MLP, the one setting with released hidden states): +13.1 pooled, −0.1 same-task | +13.11 / −0.07 — numbers match; but audit_HS has two settings with released hidden states (π0.5 single- and multi-stage; multi-stage −1.2 pooled, −6.5 same-task) and §1 round 2 (L131-132) says 'the two settings' (results/audit_HS/bootstrap.csv) |
| A9-S061 | REPORT.md:L246-248 | A lookup table plus a task-blind evidence model reproduces the published pooled score; thresholding the evidence alone halves the per-task spread of false alarms | +1.4 over the published probe; spread seen 31.3 → 15.8 (×0.50), unseen 29.6 → 20.8 (×0.70) — 'halves' holds on seen tasks; on unseen tasks the spread falls by 30 %. Read from the headline file, not from runlevel/alarms_agg.csv (results/gpu0_rerun/headline_S-A_part2.md) |
| A9-S096 | REPORT.md:L300-301 | the replicate gate is level with a monitor once its history is charged | Paper B: charged, one or two earlier attempts are level with the monitor; but §2B (L291-292) of this report has the charged history rule over all five attempts +12.4 [+9.6, +15.1] above the monitor — the two sentences concern different rules and read as contradictory without the qualifier 'one or two earlier attempts' (paper/B/draft.md L458-464; results/review_controls/summary.md L164) |
| A9-S100 | REPORT.md:L304-305 | the method rounds' predictions (Q29–Q53) and those of the re-run (G1–G5) are in section 0 and predictions.tsv | predictions.tsv now also holds Q54 (registered 09:11), Q55 and Q56 (10:4x) — stale since the dated note (07:48) (predictions.tsv) |
| A9-S101 | REPORT.md:L305-306 | The verdict column still calls Q4–Q24 provisional until the re-run is compared | Q4-Q15 and Q17-Q24 say 'provisional'; Q16 does not — one exception (Q16) (predictions.tsv) |
| A9-S109 | REPORT.md:L332-335 | replications ... both support the main result; what the re-run took away is the second policy's agreement at mid-episode (π0.5's matched pairs 75.6 → 62.2), so the claim that run-level detectability is the same for two policies holds for the first quarter only | 75.6 → 62.2 ✓; first quarter: π0.5 55.7 [46.2, 64.7] (158 pairs, interval includes 50) vs SmolVLA 60.7 [56.1, 65.0] — the first-quarter 'same' is 'not resolved different on 158 pairs', not shown equal (results_before_gpu0_rerun/rep_pi05/campaign_A4_matched_pairs.csv; results/rep_pi05/campaign_A4_matched_pairs.csv; results/rep/A4_matched_pairs.csv) |
| A9-S119 | REPORT.md:L382-384 | the figures of the own-rollout sections are not yet rebuilt after the GPU-0 re-run (marked 'not yet rebuilt' in the drafts' figure lists) | 13 figures redrawn (S-G); only Fig. 19 / B10 (π0) still marked 'not yet rebuilt' (paper/B L786, L1024) — stale since 08:08 (section dated 07:48 by the §2 note) (git 432b8c6; paper/figures/README.md; paper/B/draft.md) |
| A9-S121 | REPORT.md:L389-391 | the method work stands as in section 0 (twelve directions tried, eleven with a serious attempt; ...) | twelve with a serious attempt, fifteen with an attempt — stale since 10:02 (section dated 07:48); same as header row L14-15 (rounds/09/REPORT.md) |
| A9-S123 | REPORT.md:L401-404 | results/audit/ (number audits of rounds 6–8) | also holds paperB.md / paperB.csv (Paper B audit, commit 7612fab before 07:48) — incomplete (ls results/audit) |
| A9-S126 | REPORT.md:L409-410 | Waiting for the end of the π0 re-run: rebuild stage S-F, the figures (S-G), and campaign 10 (2,696 branching episodes, smoke test passed) | figures redrawn at 08:08 except Fig. 19; 2,696 ✓; smoke test 06:11 passed ✓ — figures part stale since 08:08 (section dated 07:48) (git 432b8c6; rounds/09/REPORT.md §2.2; results/audit/round-08.csv A8-150) |
| A9-F006 | results/gpu0_rerun/effect.md:L110 | yes — at mid-episode the interval now excludes zero | scene-level [−9.5, −0.1] excludes 0; task-level [−9.6, +0.4] includes 0; at q=.25 the task-level interval now excludes 0 ([−5.9, −0.1], before [−4.4, +3.0]) — 'the interval' is the scene-level one only; the task-level interval at mid-episode includes zero (REPORT.md §2B says so); the q=.25 task-level crossing is not mentioned (results/rep_probes_sweep/test_results.csv (+ snapshot results_before_gpu0_rerun/rep_probes_sweep/)) |
| A9-F027 | results/gpu0_rerun/headline_S-C3.md:L73 | every per-fold choice of S1 changed in 4–5 of 5 folds | S1 changed in 4 of 5 folds (seen_1 unchanged); S2 4 of 5; S3 2 of 5 — 'every' and '4–5' do not fit one rule: S1 is 4 of 5; if meant for all rules, S3 is 2 of 5 (selection.csv) |
| A9-W016 | RELATED_WORK.md:L295-296 | their metric is pooled | not stated: bACC defined from TPR / TNR ('equally weights both classes'); results 'averaged over three random seeds, each with a different random partition of tasks into seen and unseen subsets'; no pooling rule given — supported: the page does not say whether bACC is pooled over tasks or per task; 'presumably pooled (not stated)' would match (https://arxiv.org/html/2605.30834) |
| A9-W021 | RELATED_WORK.md:L299 | exponential smoothing 0.9 | Eq. 6 s^t = alpha s^(t-1) + (1-alpha) s_hat^t; Sec. 3.2: strong smoothing with alpha = 0.9 'performs well across all tasks'; Appendix B: 'We use a fixed value of alpha = 0.1 across all experiments' — the paper itself is inconsistent (0.9 in Sec. 3.2 against 0.1 in App. B); the text quotes one of the two values without the conflict. Exponential smoothing instead of summing: match (https://arxiv.org/html/2606.21386) |

## 3. Level-2 table (own code vs result file vs text)

**Allowance for Monte-Carlo error.**
- I ran 20 independent runs × 2,000 draws with my own seeds. Part E ran 30 runs.
- z = (file endpoint − mean of my endpoints) / sd of my endpoints. The file's endpoint is one 2,000-draw run, so it has that sd.
- I accept |z| ≤ 3.
- Points must agree exactly at file precision.

### Q52 (released data, `scratch/q52/jobs/` and the saved test scores)

| quantity (mean of five settings) | own | file (q52_ensemble_reference) | text (rounds/09 §2.1) |
|---|---|---|---|
| frontier seen, stack (seed mean) − ActProbe (seed mean) | +1.46 [−0.79, +4.38] | +1.5 [−0.8, +4.4] | same |
| frontier seen, stack (seed mean) − ActProbe (ens) | +0.13 [−2.49, +3.20] | +0.1 [−2.5, +3.2] | same |
| frontier seen, stack (ens) − ActProbe (ens) | +0.34 [−2.16, +3.30] | +0.3 [−2.2, +3.3] | same |
| frontier unseen, seed mean − seed mean | +3.03 [−0.64, +7.46] | +3.0 [−0.6, +7.5] | same |
| frontier unseen, stack (seed mean) − ActProbe (ens) | +1.03 [−3.24, +5.76] | +1.0 [−3.2, +5.8] | same |
| frontier unseen, (ens) − (ens) | +1.16 [−3.23, +6.01] | +1.2 [−3.2, +6.0] | same |
| ActProbe (ens) − ActProbe (seed mean), frontier level | seen +1.33 [+0.03, +2.66]; unseen +2.00 [+0.04, +4.24] | +1.3 [+0.0, +2.7]; +2.0 [+0.0, +4.2] | 41.0 → 42.3; 28.3 → 30.3 |
| per setting, unseen, stack (seed mean) − ActProbe (ens) | π0 −7.60 [−24.83, +4.22], OpenVLA +2.41, GR00T −1.95, π0.5-S +5.53, π0.5-L +6.76 | same at one decimal | same |
| per setting, seen, stack (seed mean) − ActProbe (ens) | π0 +0.81, OpenVLA +3.42, **GR00T −3.76 [−7.32, −1.17]**, π0.5-S −1.97, π0.5-L +2.15 | same | not quoted |
| same-task q = .25 seen, stack (seed mean) − ActProbe (ens) | +5.366; own task draws [+2.25 (0.09), +8.88 (0.08)] | +5.4 [+2.1, +8.9] (2.111 / 8.945; z −1.6 / +0.8) | +5.4 [+2.1, +8.9] |
| same-task seen, seed mean − seed mean | +6.288; [+3.14 (0.11), +9.70 (0.10)] | +6.3 [+3.2, +9.9] (z +0.4 / +2.4) | same |
| same-task seen, (ens) − (ens) | +5.276; [+2.12 (0.08), +8.80 (0.11)] | +5.3 [+2.1, +9.0] (z −0.3 / +1.4) | same |

Further checks:
- The frontier per-draw arrays are mean-of-five per draw index. The STAC-Single row of the seed-mean and the ensemble runs is identical in all 2,001 entries, so both use the same task draws.
- Same-task points per setting equal the job files to 1e-12. They were recomputed from the saved scores with my own window, at-risk, tie-snapping (probes, 1e-6) and pair code.
- The intervals match only under the harness's pair weighting. `m_eval.Boot` weights each episode by its task's multiplicity k, so a same-task pair gets k². This is literal duplication of a task cluster, with cross-copy pairs counted. With weight k (the own-rollout harness's convention), my intervals are narrower: [+4.05, +8.67], [+3.13, +7.82], [+3.00, +7.73]. See observation 2.

### Q54 / Q55 (development scenes, `scratch/r9/scores/`, seen four-suite mean, q = .25, independent task draws per suite)

| row | own point | tsv point | Δ STAC own [lower (MC sd), upper (MC sd)] | tsv interval | max |z| |
|---|---|---|---|---|---|
| STAC-Single | 73.248 | 73.248 | – | – | – |
| all_gbt | 73.481 | 73.481 | +0.233 [−3.27 (0.14), +3.56 (0.10)] | [−3.330, +3.469] | 1.0 |
| d19_pos_cum | 74.467 | 74.467 | +1.219 [−0.86 (0.07), +3.06 (0.07)] | [−0.890, +3.103] | 0.6 |
| d19_rangenorm_cum | 72.557 | 72.557 | −0.691 [−3.16 (0.07), +1.64 (0.07)] | [−3.097, +1.640] | 1.0 |
| d18_gru_task (seed mean) | 66.861 | 66.861 | −6.387 [−8.76 (0.07), −3.89 (0.06)] | [−8.611, −3.841] | 2.2 |
| d18b_gru_task (seed mean) | 66.200 | 66.2 | −7.048 [−9.63 (0.07), −4.01 (0.09)] | [−9.536, −4.150] | 1.5 |
| d18b_gru_task ensemble | 68.710 | 68.71 | −4.538 [−6.98 (0.09), −2.03 (0.08)] | [−6.925, −2.093] | 0.9 |
| d18b_stack | 74.404 | 74.404 | +1.156 [−0.42 (0.05), +3.01 (0.05)] | [−0.456, +2.891] | 2.5 |
| d9_gbt_hsmean32 | 73.310 | 73.31 | +0.062 [−2.70 (0.07), +3.23 (0.08)] | [−2.667, +3.148] | 1.0 |
| d9_gbt_hsmean32 − all_gbt | – | – | −0.171 [−2.05 (0.06), +3.23 (0.12)] | [−2.10, +3.43] (md) | 1.6 |
| d18b_gru_scene − d18b_gru_task_rep | – | – | −0.715 [−2.75 (0.06), +0.85 (0.06)] | [−2.67, +0.88] (md) | 1.3 |
| shuffled control Q55 (seed mean), level | 51.344 / q.50 49.783 | same | [47.40 (0.12), 55.07 (0.11)] / [46.33 (0.13), 52.17 (0.05)] | [47.32, 54.95] / [46.16, 52.13] | 1.3 |
| shuffled control Q54 (whole trajectory), level | 40.462 / q.50 27.087 | same | [35.72 (0.16), 46.71 (0.18)] / [23.62 (0.10), 35.63 (0.39)] | [36.14, 46.68] / [23.57, 35.02] | 2.65 |

Points beyond the table:
- All 25 rows I scored (variants, ensembles, controls, single seeds) equal the tsv at its precision (three decimals) for seen q.25 and q.50. Unseen q.25 agrees with the md tables at one decimal. The per-suite seen values (`scratch/audit9a/r9_l2.txt`) equal r9b_screen.md §3 for the Q55 rows.
- Seed-mean rows are the mean of the per-seed values and draws. Ensemble rows are the per-call mean of the saved seed scores, as `r9_screen.panel_all` does it.

### Round-7 erratum (part E, `scripts/audit9a_E_boot.py`, 30 own runs; full table `scratch/audit9a/part_E_l2.tsv`)

| row (seen, tasks) | point | own [lower (sd), upper (sd)] | file | text | max |z| |
|---|---|---|---|---|---|
| all_gbt − ActProbe (ens) | +1.952 | [−0.26 (0.07), +3.98 (0.07)] | [−0.17, +4.00] | [−0.2, +4.0] | 1.25 |
| all_gbt − ActProbe (seed mean) | +2.682 | [+0.39 (0.06), +4.72 (0.08)] | [+0.40, +4.73] | [+0.4, +4.7] | 0.16 |
| all_gbt − SAFE-LSTM | +8.522 | [+2.74 (0.17), +13.95 (0.18)] | [+2.59, +13.88] | [+2.6, +13.9] | 0.86 |
| all_gbt − STAC-Single | +0.549 | [−1.24 (0.07), +2.40 (0.06)] | [−1.18, +2.43] | [−1.2, +2.4] | 0.87 |
| all_stack − STAC-Single | +0.214 | [−1.23 (0.05), +1.67 (0.05)] | [−1.22, +1.73] | [−1.2, +1.7] | 1.05 |
| ActProbe (ens) − STAC-Single | −1.404 | [−3.20 (0.06), +0.63 (0.06)] | [−3.17, +0.60] | [−3.2, +0.6] | 0.51 |
| SAFE-LSTM − STAC-Single | −7.974 | [−13.72 (0.18), −1.82 (0.22)] | [−13.69, −1.66] | [−13.7, −1.7] | 0.76 |
| pooled all_gbt with prior − ActProbe | +1.458 | [+0.17 (0.04), +2.93 (0.05)] | [+0.21, +2.92] | [+0.2, +2.9] | 1.08 |
| pooled all_gbt without prior − ActProbe | −0.378 | [−3.05 (0.07), +1.65 (0.06)] | [−3.23, +1.53] | [−3.2, +1.5] | 2.41 |

The three statements the erratum says change:
- **(1)** all_gbt − SAFE-MLP over tasks: [−0.24, +8.88] (own [−0.28, +9.04]); registered [+0.49, +8.49]. Over scenes it is resolved: lower end +0.43 (own +0.44). all_stack: tasks [−0.84, +8.82]; scenes +0.09 (own +0.15, and 3 of 30 own runs include zero). "4.2 to 4.8" = +4.21 / +4.42 / +4.76.
- **(2)** all_stack with prior − ActProbe: +0.969 [−0.046, +2.50]. The text's "[−0.1, …]" is a double rounding (A9-E030). Not resolved.
- **(3)** ActProbe seed mean − STAC: −2.134 [−3.98, −0.09]. The file's 20-run upper end is +0.027 ± 0.059; own −0.016 ± 0.066 (19 of 30 runs exclude 0). "Ends at zero" is supported.

Also checked:
- "maximal difference 0 over 26,578 numbers" holds;
- the 53 / 59 zero-inclusion changes over 1,744 intervals hold;
- none of the 40 intervals printed in §5.11's tables changes its zero inclusion;
- Q47 (a), (c), (f) keep their mechanical readings.

## 4. Registration and method checks

| item | what I checked | result |
|---|---|---|
| Q52 | first commit of the row vs first data | b027bde 05:54:51 < jobs 05:57:14 < results cf1f9d9 05:59:46; prediction columns byte-identical to b027bde |
| DR-B2, Q53 | before any campaign-10 episode; consistency with rounds/09 §1c / §1d | cdf7a74 06:38:25. `campaign10/` holds LOCK, meta, plan (2,696 lines), selection, STOP, units: no episode record, STOP present (created 05:15:13). Columns byte-identical. §1c leaves out DR-B2's two interval conditions (start needs an interval excluding zero; end needs an upper end below 8). §1d fixes Q53's open choices before data (2b71949 07:24:44) |
| Q54 | before any fit; consistency with §1e | 5fc0263 09:12:04 < code 9dc96f2 09:23:44 < first score file 09:24:17 (STAC-Single reference), variants from 09:33 < results eee4f0e 09:46. Byte-identical. §1e's summary is weaker than the registration (A9-041) |
| Q55 | before any prefix-maximum fit | fc82dc2 09:48:03 < code 35993ad 09:50:51 < first d18b score 09:52:32 < results 69635a2 10:01:51. Byte-identical |
| Q25, Q47 | prediction columns | hypothesis, prediction and planned_analysis byte-identical since registration. Q47's `commit` column was filled in 5 s after registration (08be9e9 → 9033e75, earlier audits) |
| Q52 / Q54 / Q55 verdicts | mechanical against the registered text | all part words agree with my own numbers (A9-018, A9-065, A9-075, A9-128 … A9-133). Q54 (e) reads DR-E2 as "would promote 2" — see A9-067 |
| `_smoke_c10` | used by any analysis output? | 6 episodes. Referenced only by c10_plan / c10_check_episodes / c10_smoke.sh / c10_tests and their test json / c10_prepare.md; not by c10_analyze, c10_features, c10_regress, r9_*, q52_* or any results file |
| locked episodes in development scores | every uid of every file in `scratch/r9/scores/` against `cache/e3/protocol/lock.json` (2,160 uids) | 31 files, 238,080 (protocol, uid) entries: 0 locked; `denied` = 0 in every file. panel.pkl / panel_b.pkl: 0 raw hits. chunkstats.pkl: its 3,840 keys are the development uids, 0 locked. The 66 raw substring hits are prefix collisions such as `…|init1` inside `…|init10`; 0 exact |
| valid data | gpu = '1' | the 3,840 development episodes, loaded through the store, all assert gpu = '1'. Erratum inputs: 4,000 test-fold episodes, all GPU 1. Released data: G1, bit-identical |

## 5. Consistency between documents

| quantity | where | values | verdict |
|---|---|---|---|
| directions tried / serious | REPORT.md L14-15, L71-73, L114-115, L389-391; STATUS L30; rounds/09 L198; paper M (none) | REPORT: "twelve tried, eleven serious". STATUS: "fifteen tried, twelve serious". rounds/09: "twelve with a serious attempt" | **disagree** (REPORT stale since 10:03) |
| own-rollout all_gbt − ActProbe (ens), same-task seen | rounds/09 §0 L11; REPORT L58-59; paper M L37-38; STATUS (not quoted); Q47 outcome | rounds/09 §0: [−0.2, +4.4] (registered). REPORT / paper M: [−0.2, +4.0] (independent). Q47 lists both | disagree (rounds/09 §0 predates the erratum) |
| S-C3 finish | REPORT §5 L408, effect.md L104 vs results.tsv, Q25, REBUILT_FROM_VALID | 07:22 vs 07:14 (file 07:14:57) | **disagree** |
| S-C3 state | STATUS L45-47 "running" vs STATUS L59 tmux list, REPORT §5 "finished" | running / finished | **disagree** (STATUS stale) |
| figures (S-G) | STATUS L51; REPORT L21, L205-212, L382-384, L409-410; effect.md §4 vs headline_S-G, 432b8c6 | "not yet rebuilt" / "waiting" vs 13 redrawn, Fig. 19 pending | **disagree** |
| π0 re-run start / rate | STATUS L45, effect.md vs REPORT L21, L405-406 | 04:07, about 135 / h vs 04:05, about 140 / h (log: 04:05:25 loop start, 04:07:23 model ready; 134–149 / h) | differ; both defensible |
| Q54 failing parts | rounds/09 L150 ("two parts … fail") vs L178 and predictions Q54 ((a), (b), (e)) vs results.tsv ("all … worse") | 2 / 3 / 3 | **disagree** |
| D18 deficit | rounds/09 L171 "5 to 9", §2.4 −7.0; RELATED_WORK L292 "5 to 7"; results.tsv −6.4 / −7.0 | – | RELATED_WORK's range disagrees with rounds/09 |
| Q52 margins (+0.1 / +1.0, +5.4, +3.1, +3.7) | rounds/09, REPORT §0 and §1, STATUS, paper M, predictions, results.tsv | identical everywhere | agree |
| Q55 control | rounds/09, predictions, results.tsv | 51.3 [47.3, 55.0] / 49.8 ([46.2, 52.1]) | agree |
| rehearsal charged range | REPORT §0, STATUS, paper M | −249 to −1,053 | agree (the earlier "−264", A8-147, is gone) |
| round-9 progress | STATUS L25-29 (Q52, Q54, Q55, Q56) vs REPORT §1 L197-201 (Q52 only) and REPORT L7 "Section 1 is current" | – | disagree (REPORT stale) |
| disk | STATUS L59 68.5 GB vs REPORT §5 69.8 GB (07:48) | live quantities | differ (STATUS older) |
| Paper B patch counts | STATUS L48 (398 / 219 / 44 / 48, the 06:42 list) vs drafts_patchlist_B.md now (399 / 228 / 49 / 30) | – | STATUS superseded |

## 6. Not checked, and why

| id | file:line | statement | reason |
|---|---|---|---|
| A9-003 | rounds/09/REPORT.md:L6 | no reading digest has appeared yet in ~/agent-runs/_shared/actprobe-reading/ | outside the run directory |
| A9-006 | rounds/09/REPORT.md:L18 | π0 running; expected the afternoon of 2026-11-21 | plan estimate |
| A9-007 | rounds/09/REPORT.md:L22 | rebuild stages S-D and S-E (running) | state at 05:25 not recorded in a file |
| A9-039 | rounds/09/REPORT.md:L119-122 | the first reading digest (~/agent-runs/_shared/...) ... four papers checked at source | digest outside the run directory; the four papers' numbers: part W rows |
| A9-125 | STATUS.md:L53-54 | about 13 GB of GPU 1 free while π0 runs alone | live quantity |
| A9-126 | STATUS.md:L56-61 | agents running; smoke 06:04–06:09; tmux list; disk 68.5 GB of 80, projected 77 GB | live quantities (smoke times match the journal); REPORT.md §5 gives 69.8 GB at 07:48 |
| A9-143 | results.tsv:gpu0_rerun_stage_SC3_safe_mlp_sweep n_episodes | 2750 | the episode set behind 2,750 not traced |
| A9-S004 | REPORT.md:L6-7 | Paper M ... working draft — its results do not carry a method paper | judgement |
| A9-S019 | REPORT.md:L153-157 | π0 checkpoint runs at 42 % ... 85 % ... 73 % ...; LeRobot's own evaluation script 36 and 45 successes in 100 episodes, my harness 40 % | π0 checkpoint: its GPU-0 episodes, diagnosis runs and LeRobot's own evaluation are being re-run (no valid source yet). Unlike §2-§4 these π0 numbers carry no [pending re-run] marker |
| A9-S024 | REPORT.md:L163-167 | were all accepted; four CPU analyses on existing files followed ...; the draft was rewritten from the abstract down | round-5 history, not re-traced |
| A9-S060 | REPORT.md:L245 | had been left out of the decision table before round 5 | history |
| A9-S080 | REPORT.md:L274-275 | Weak π0 checkpoint: correlation 0.12 [0.06, 0.18]; scene difficulty correlates with SmolVLA's at 0.21 (0.34 [0.17, 0.57] corrected) | pending re-run: π0 checkpoint |
| A9-S095 | REPORT.md:L298-300 | per-task thresholds are unusable ...; the pre-execution predictor is not 'the largest unexplored margin'; 'detection is prompt recognition' became 'anomaly reco | qualitative history |
| A9-S097 | REPORT.md:L301 | the π0 checkpoint is not π0 as published [pending re-run: π0 checkpoint] | pending re-run: π0 checkpoint |
| A9-S104 | REPORT.md:L315-321 | Paper A: pooled metric mostly measures task difficulty ...; pair decomposition from 2610.05572 | qualitative summary; external reference |
| A9-S105 | REPORT.md:L321-322 | My estimate: about 50 % at a main robotics venue ... | judgement |
| A9-S108 | REPORT.md:L331-332 | My estimate (2026-11-21 07:50): still not ready for a main track as a measurement paper by itself (20–30 %); a good workshop paper now | judgement |
| A9-S112 | REPORT.md:L342-344 | Novelty risks: 2610.05572, 2611.11688, two NeurIPS-2026 workshop papers ...; No arXiv versions exist as of 2026-11-19 | external source |
| A9-S116 | REPORT.md:L363-366 | contact sheets and labels are in results/own/ (labels_v3.jsonl, scripts/own*_contact_sheets.py); 200 sampled episodes | 200 not verified |
| A9-S122 | REPORT.md:L395-400 | Disk: 69.8 GB of the 80 GB allowance — envs 18.0 GB (env 8.3, env_rollout 9.7), data 20.1 GB, results 14.7 GB, snapshot 7.3 GB, caches 4.2 GB, scratch 4.0 GB, t | live quantity (not re-measured); agrees with the dated du record |
| A9-S124 | REPORT.md:L405-408 | Running (07:49): tmux ap-pi0-campaign3b_gpu1, ap-rr-pi0-wait, ap-t7-gpulog; started 2026-11-21 04:05; 540 of the 1,074 campaign-3b keys logged | live quantity; the count of 540 includes non-episode lines |
| A9-S127 | REPORT.md:L410 | GPU 0 is not used for anything | live quantity |
| A9-F039 | results/gpu0_rerun/headline_S-G.md:L44-58, other figures (9, 11, 12, 13, 16, 17, 20, 21) | values changed / largest change | outside my sample; note fig 12's 'up to 10.8' is an interpolated frontier shift, the positional largest change in compare_values.csv is 17.6 |
| A9-F040 | results/gpu0_rerun/headline_S-G.md:L60 | Pixel share that differs ... 0.07 % (15) to 3.7 % (21) | pixel comparison not redone |
| A9-F041 | paper/figures/README.md:L3 | Note 2026-11-21 08:05 ([exp-FIG], stage S-G ...) | note time not in any result file; consistent with the commit |
| A9-W012 | RELATED_WORK.md:L287 | NeurIPS 2026 per the digest | attributed to the digest, which lies outside the run directory; the arXiv page states no venue |
| A9-W017 | RELATED_WORK.md:L292-295 | Our re-implementation ... is 5 to 7 points below the training-free score among same-task rollouts ... (a shuffled-label model scored 40.5 / 27.1) | internal numbers, not from the web page: left to the round-9 rows of the main audit. Note for the parent: rounds/09 §2.3 says D18 is '5 to 9 points below' (rows -6.4 / -8.6, stack -4.3) and §2.4 -7.0 (ensemble -4.5); '5 to 7' matches neither range directly |
| A9-W019 | RELATED_WORK.md:L297 | CoRL 2026 per the digest | attributed to the digest (outside the run directory); the arXiv page does not mention CoRL |
| A9-W024 | RELATED_WORK.md:L301-303 | On own rollouts the range normalisation is −0.7 among same-task rollouts and −9 points of decision frontier; position dimensions only +1.2 (not resolved) | internal numbers: left to the round-9 rows of the main audit |
| A9-W031 | RELATED_WORK.md:L312-313 | Our re-implementation of its hidden-state feature adds nothing to the boosted model on own rollouts (round 9 Q54) | internal: left to the round-9 rows of the main audit |
| A9-W032 | RELATED_WORK.md:L313-315 | Also listed by the digest and not read: CureWM (2610.09134), Foresight (2606.23085), FACT (2608.10232) ... (2606.10229) | digest outside the run directory; pages not fetched (outside the four named) |

## 7. Observations on the evaluations' method

1. **D18's "serious attempt" does not meet the register's own definition** (rounds/07 §4b). The definition: at least three materially different variants, *and* the best one evaluated in full or failed promotion twice after a change. D18's best variants (d18_stack, d18b_stack) *met* the promotion test both times and were not promoted, by the lead's choice. Counted literally, D18 is not "seriously attempted", and the "twelve serious" of STATUS and rounds/09 would be eleven. Either the register is amended (e.g. "or met the promotion test and was declined with a written reason"), or the count is.

2. **The two harnesses resample tasks differently.** The released-data harness (`m_eval.Boot`) weights episodes by task multiplicity k, so a within-task pair weighs k². The own-rollout harness (`method_own.metrics.stat`) weighs a task's pair sums by k. The k² convention matches literal duplication of a cluster, cross-copy pairs counted. It gives about 1 point wider task-level intervals on the Q52 same-task contrast: [+2.1, +8.9] against [+3.1, +7.8] with k. Neither is wrong, but the "same reference on both benchmarks" comparison of Q52 still mixes two interval conventions. The released-data side is the more conservative one, so no resolved statement changes.

3. **DR-E2 and Q54 (e).** Q54 (e) invokes "the unchanged rule DR-E2". The harness reads it as "would promote 2". The lead declined both qualifying variants ("DR-E1 permits promotion, it does not require it"). The decision is defensible on the development numbers. Still, it is a departure from a registered rule, and the text frames it as inside the rule. The same happened again in Q55 (d18b_stack met the test, +0.74). A one-line amendment of DR-E2 ("promotion may be declined when the variant is below an already evaluated variant on the promotion criterion") would make this explicit.

4. **Single-seed controls.** The Q55 shuffled-label control is at chance as a mean of three seeds. Single seeds are not: 3 of 12 seed × protocol × q values have task intervals excluding 50, e.g. unseen seed 2 at 56.0 [51.6, 61.1] and 61.7 [55.3, 71.8]. With early stopping between 1 and 60 epochs on a small holdout, a seed-level control would need more seeds before "the coupling is gone" can be said of the method rather than of the seed mean.

5. **One borderline file endpoint** (part E): ActProbe (ens) − STAC-Single, seen, scene level, upper end +1.37 in the file's single 2,000-draw run, against a 20-run mean of +1.15 (z = 3.04, just outside my allowance). It is a correctly computed but unusual draw. With the mean, the text would print +1.2. Zero inclusion is the same.

6. **Per-setting resolved deficit.** Against ActProbe's ensemble, the GR00T seen decision frontier is resolved *below* ActProbe: −3.8 [−7.3, −1.2], and −4.2 [−7.2, −1.0] with both as ensembles. REPORT §0 L108 ("not resolved below any published detector on any metric or protocol") holds only for the means of settings.

7. **Commit hygiene.**
   - `boot_independent.md` was first committed inside the [exp-FIG] commit 52907a5 (08:07:31), swept up by `git add -A`, although its header says 08:08.
   - This audit's own in-progress files were committed by the lead's checkpoints (6b95266…c8f02cf) before this report.
   - rounds/09/REPORT.md puts "## 2. Results" before the plan additions "## 1b" … "### 1d" / "## 1e", so the section order no longer reads as plan → results.

8. **Part F / S side notes.**
   - `compare_S-C3.md` could not align `test_results.csv` (434 cells only before / only after), so headline_S-C3 is the only before/after comparison of that file.
   - The rebuilt `results/review_controls/summary.md` still carries "Reading" paragraphs from before the re-run.
   - `pb_lead_check_pi0.txt` labels the π0.5 within-scene value (0.245) as "pi0".
   - The round-5 π0 numbers in REPORT §1 carry no `[pending re-run]` marker, unlike §2–4.
