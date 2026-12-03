# Number audit of round 7, second pass: own-rollout test evaluation (Part A) and Paper A after the GPU-0 rebuild (Part B)

[exp-Audit7b], 2026-11-21 01:47 (CST). The auditor produced none of the audited numbers. One row per audited statement in `results/audit/round-07b.csv` (columns of `round-07.csv` plus `level` (Part A: 1 = looked up in `RESULT.json`, 2 = recomputed with own code) and `part`). A row may bundle the numbers of one table row or one sentence when they come from one source cell; the `rederived` column lists every value at the printed precision. Status: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous` (defensible under one reading, wrong or misleading under another), `no-source`, `not-checked`.

Ground truth for Part A: `results/method_own/eval/RESULT.json` (md5 141736ea60c79b442c358b9d3b4c8cb6; the file and `scores/` are git-ignored and in no commit, see §6), `scores/*.npz`, the per-seed baseline files under `results/own/audit/runs/all40/`, the valid-set records, the fold and lock files. `e3c_report.md` / `eval.md` were not used as a source.

Scripts (CPU only, `env/bin/python`): `scripts/audit7b_l1_dump.py` (flat dump of RESULT.json), `audit7b_l1_check.py` (level 1, verdict and statement rows), `audit7b_l2.py` (level 2: own metric code from saved scores), `audit7b_l2_boot2.py` (extra bootstraps), `audit7b_l2_compare.py` (own vs RESULT.json table, `scratch/audit7b/l2_table.tsv`, 320 quantities), `audit7b_build.py` (CSV assembly), Part B: `audit7b_partB.py`, `audit7b_partB_sample.py`, `audit7b_partB_sample_check.py`, `audit7b_partB_assemble.py` (notes `scratch/audit7b/partB_notes.txt`).

## 1. Totals

| part | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| A, level 1 (459 numbers looked up + statements, verdicts, method checks) | 91 | 76 | 0 | 0 | 15 | 0 | 0 |
| A, level 2 (own recomputation) | 57 | 50 | 0 | 0 | 7 | 0 | 0 |
| **A** | 148 | 126 | 0 | 0 | 22 | 0 | 0 |
| B, patch list (200 rows) | 200 | 186 | 0 | 3 | 0 | 0 | 11 |
| B, sample of numbers not in the patch list | 29 | 29 | 0 | 0 | 0 | 0 | 0 |
| B, nine re-worded claims | 9 | 9 | 0 | 0 | 0 | 0 | 0 |
| B, pending markers | 8 | 5 | 1 | 0 | 2 | 0 | 0 |
| **B** | 246 | 229 | 1 | 3 | 2 | 0 | 11 |

Part A by document: `rounds/07/REPORT.md` 110 rows, `predictions.tsv` 18, `paper/M/draft.md` 8, `REPORT.md` 6, `results.tsv` 4, `rounds/08/REPORT.md` 2.

**Part A in one line:** every number in the six texts equals `RESULT.json` (or the development screen it cites) at the printed precision (459 of 459 numbers compared); my own recomputation from the saved scores reproduces every point estimate I recomputed (max |own − RESULT.json| = 1.6e-14 points; 3.0e-3 for the prior-adjusted pooled metric, whose scores are not saved and which I refitted). The 22 `ambiguous` rows are wordings and counts (§2), and the task-level intervals, which agree only if the bootstrap draws are coupled across suites the way `e3_eval.py` couples them (§5, §7).

## 2. Every non-match row

### Part A — `ambiguous` (no `wrong`, no `off-by-one`)

| id | file:line | text as it stands | what I derive, from where |
|---|---|---|---|
| A7b-004 | rounds/07/REPORT.md:698 | "4,000 valid episodes (every record GPU 1)" | 4,000 = campaign-1 test-fold population. The run read 6,000 store episodes (run.log; 4,000 + 2,000 campaign-2 LIBERO-10 replicates used by the matched-pair panel). All 6,000 are GPU 1 |
| A7b-006 | rounds/07/REPORT.md:698 | "the 2,160 locked episodes read for the first time" | `cache/e3/protocol/lock.json`: 2,160 distinct = 1,440 campaign-1 (test folds: 160 × 4 + 800 per protocol) + 720 campaign-2 replicates. So the test folds hold 1,440 locked episodes. "First time" not checked |
| A7b-009 | rounds/07/REPORT.md:708-709 | "No learned detector, ours included, is above the training-free score among same-task rollouts" | Point estimates of ours ARE above it: all_gbt +0.5, all_stack +0.2 (seen); +0.5 / +0.3 (unseen); task intervals include 0. Holds only as "not resolved above" |
| A7b-088 | rounds/07/REPORT.md:707-708 | "level with ActProbe among same-task rollouts" | vs seed ensemble +2.0 [−0.2, +4.4]; vs seed mean +2.7 [+0.4, +4.9] (excludes 0; robust under my independent resampling [+0.40, +4.73]) |
| A7b-087 | rounds/07/REPORT.md:765-772 | Q47 verdict paragraph, hypothesis sentence "stands for ActProbe among same-task rollouts" | Part words (a)–(f) agree with my mechanical reading. The sentence holds against the ensemble only (seed mean resolved, as above) |
| A7b-052 | rounds/07/REPORT.md:786-787 | "(Development screen, §5.9: +0.2 same-task, +3.0 [+1.7, +4.3] decision value.)" | Numbers = `screen.tsv` all_gbt mean_seen_d_run25 0.233, mean_seen_d_dec10 2.988 [1.739, 4.331]. But that is the fixed 10 % budget value, set next to test-fold DR-M5 frontier values. The development frontier is +3.2 [+1.4, +5.2] (mean_seen_fr_primary), which §5.11 bullet 4 itself quotes |
| A7b-058 | REPORT.md:62-64 | "No deployable variant — raw action chunks, hidden-state dynamics, proprioceptive events — is above the training-free score among same-task rollouts or inside a scene (development screen and test folds agree)" | Only all_gbt and all_stack were scored on the test folds: +0.5 / +0.2 same-task (points above, not resolved), −0.7 / −0.2 inside a scene. The named families are development-only, so "test folds agree" covers only the two promoted variants |
| A7b-059 | paper/M/draft.md:32 | "(4,000 episodes, one test run)" | As A7b-004: the matched-pair numbers use 2,000 further replicates |
| A7b-061 | paper/M/draft.md:36 | "no learned detector is above the training-free score there" | As A7b-009 |
| A7b-065 | paper/M/draft.md:120-121 | "Development screen before it (Q38, Q41): +3.0 [+1.7, +4.3] decision value" | As A7b-052 (fixed-budget value; development frontier +3.2 [+1.4, +5.2]) |
| A7b-066 | paper/M/draft.md:121-122 | "+9 to +15 points of same-task AUROC for rollouts of a twin scene" | `screen.tsv` replicate_twin_* mean_seen_d_run25: m1 +3.4, m2 +8.9, m4 +12.8, m1_stac +8.8, m2_stac +12.7, m4_stac +14.8. "+9 to +15" excludes the plain m1 row (+3.4) |
| A7b-075 | predictions.tsv Q47 outcome | "results 8ba88e8" (also rounds/07:690, results.tsv) | Commit 8ba88e8 contains only `e3c_report.md` + JOURNAL.md. `RESULT.json` and `scores/` are git-ignored and in no commit, so the ground truth is not versioned |
| A7b-086 | predictions.tsv Q47 verdict | "Hypothesis refuted for SAFE (4-8 points below our variants and the training-free score among same-task rollouts) …; stands for ActProbe among same-task rollouts …" | (1) The SAFE gaps are 4.2–8.5: SAFE-MLP vs STAC −4.2 [−8.3, +1.1] (not resolved), vs all_gbt −4.8 [−8.5, −0.5]; SAFE-LSTM −8.0 / −8.5 / −8.2. (2) "Stands for ActProbe" holds against the ensemble only (seed mean +2.7 [+0.4, +4.9]) |
| A7b-077 | results.tsv own_rollouts_test_evaluation_all_gbt, n_episodes | "4000" | As A7b-004 (6,000 read) |
| A7b-078 | results.tsv same row, description | "including the 2,160 locked episodes" | As A7b-006 (1,440 in the test folds + 720 replicates) |
| A7b-138 to -141, -143 to -145 (level 2) | rounds/07 §5.11 table 2; predictions.tsv Q47 | task-level intervals | Reproduced within MC error only with draws coupled across suites as `e3_eval.py` couples them. With independent per-suite task draws the ends move by 0.2–0.9 points (§5) |

### Part B (from the fork's rows; I re-derived B-003 and B-245 myself)

| id | file:line | text as it stands | derived, from where |
|---|---|---|---|
| B-003, B-008, B-097 | paper/A/draft.md:51, :121, :677 | "−1.6 same-task" / "1.6 below it" (ActProbe − STAC-Single, seen, seed means) | off-by-one-last-digit. `results/own/audit/metrics_summary.csv` all40 seen q025 atrisk/within: full mean 0.69876 − stac_single 0.71547 = −1.67, which prints −1.7. The draft prints the difference of rounded cells (69.9 − 71.5) |
| B-245 | paper/A/draft.md:971-972 | §8.3 item 0: "the second policy of the companion paper turned out to be a checkpoint at half its architecture's published success rate" | wrong (missing marker). It rests on the own π0 checkpoint's success rate (42 %), which the patch list declares pending (S-F, row 162 / L744). No `[pending re-run: π0 …]` marker. The status block calls 8.3 "confirmed unchanged" |
| B-240 | paper/A/draft.md:629-633 | "29.2 % for noise seed 0 alone … [pending re-run: campaign-4 re-run floor, the 73.7 …]" | ambiguous. 29.2 % is now the rebuilt campaign-1 seed-0 value (146/500; was 29.4), not a pending number. The marker's wording ("the re-run's 29.2 %") mixes it with the pending re-run floor |
| B-246 | paper/A/draft.md:704, :741 (Fig. A7 L1062, A11 L1066) | in-text references to own-rollout figures A7, A8, A11 | ambiguous. The figures are not rebuilt (the status block says so), but the references carry no marker. Not one of the four pending stages named |
| B-027, -028, -045, -124, -126, -162, -163, -164, -197, -199, -200 | L610, 611, 632, 715, 716, 753 (×2), 754, 1035, 1036, 1038 | the 11 pending patch-list rows | not-checked (stages S-D, S-C3, S-F, S-E not rebuilt). A marker is present for each |

Other Part B observations (not counted):
- Patch-list row 122 omits lang_only (−10.7 [−15.0, −6.1]) from its list of resolved deficits. The draft's claim still holds.
- The row text for L1027 still shows −10.7; the draft prints the rebuilt −10.3.
- "+19.5 on LIBERO-10" (L884) has a task interval including zero, [−3.5, +38.9]; the sentence does not say so (it did not before the rebuild either).
- SAFE-MLP q .25 (b) − (c) task interval [−13.8, +1.7] now includes zero. The paragraph quotes scene intervals only.
- Outside Paper A: `results/rep_decomp/summary.md` L64 still says 60.5 / 74.7, while its own L61 gives 60.7 / 75.5.

**Part B sample:** the scoped own-rollout parts hold only 25 result numbers not covered by a patch row. All 25 were checked, plus 4 from §3 L223–225, so the sample has 29 numbers, not 30 (seed 20261121). The list is in `partB_notes.txt` and rows B-201…B-229.

## 3. Level-2 table (own code from saved scores vs RESULT.json vs text)

Four-suite means unless stated. "own" = my recomputation (`scripts/audit7b_l2.py`). All differences below 1e-13 except the prior-adjusted pooled metric (≤ 3.0e-3). The per-suite values (4 per cell) agree to the same precision (`scratch/audit7b/l2_table.tsv`).

| quantity | own | RESULT.json | text |
|---|---|---|---|
| same-task q .25 seen: all_gbt / all_stack / STAC-Single | 73.024 / 72.689 / 72.475 | 73.024 / 72.689 / 72.475 | 73.0 / 72.7 / 72.5 |
| same-task q .25 seen: ActProbe ens / seed mean | 71.071 / 70.341 | 71.071 / 70.341 | 71.1 / 70.3 |
| same-task q .25 seen: SAFE-MLP ens / SAFE-LSTM ens | 68.268 / 64.501 | 68.268 / 64.501 | 68.3 / 64.5 |
| same-task q .25 unseen: all_gbt / all_stack / STAC / ActProbe ens / seed mean / SAFE-MLP / SAFE-LSTM | 73.054 / 72.854 / 72.583 / 70.486 / 71.126 / 66.316 / 61.140 | identical | 73.1 / 72.9 / 72.6 / 70.5 / 71.1 / 66.3 / 61.1 |
| SAFE-MLP seed mean, snapped / exact | 67.241 / 68.232 | 67.241 / 68.232 | 67.2 / 68.2 |
| pooled metric seen, no prior: all_gbt / STAC / ActProbe | 83.557 / 78.743 / 83.935 | identical | 83.6 / 78.7 / 83.9 |
| pooled metric seen, with prior (own Platt refit; prior scores not saved): all_gbt / STAC / ActProbe | 85.391 / 83.640 / 83.836 | 85.392 / 83.637 / 83.836 | 85.4 / 83.6 / 83.8 |
| pooled: all_gbt with prior − ActProbe; without prior | +1.456 ; −0.378 | +1.458 ; −0.378 | +1.5 ; −0.4 |
| same-task diffs seen: all_gbt − ActProbe ens / − seed mean / − STAC / − SAFE-LSTM; ActProbe − STAC | +1.952 / +2.682 / +0.549 / +8.522 / −1.404 | identical | +2.0 / +2.7 / +0.5 / +8.5 / −1.4 |
| matched pairs inside a scene: STAC-Single (pairs, scenes) | 60.672 (1,190; 500) | 60.672 (1,190; 500) | 60.7 (1,190; 500) |
| matched pairs − STAC: all_gbt / ActProbe ens / SAFE-LSTM ens (all_stack, SAFE-MLP) | −0.672 / −1.008 / −1.303 (−0.168, −4.328) | identical | −0.7 / −1.0 / −1.3 (−0.2, −4.3) |
| false-alarm rate on successes at the 15 % target, unseen: ActProbe ens / STAC / all_gbt | 37.537 / 16.100 / 20.251 | identical | 37.5 / 16.1 / 20.3 |
| per-task spread, unseen (same three) | 42.019 / 21.732 / 26.043 | identical | 42.0 / 21.7 / 26.0 |
| frontier level seen: all_gbt / ActProbe / STAC / gate+timer | 64.073 / 64.584 / 61.041 / 43.410 | identical | 64.1 / 64.6 / 61.0 / 43.4 |
| frontier seen: all_gbt − ActProbe alarm (at 5 %, 10 %); − STAC alarm | −0.512 (−0.439, −0.667); +3.032 | identical | −0.5 (−0.4, −0.7); +3.0 |
| frontier unseen: all_gbt − ActProbe alarm; − STAC alarm | +7.288; +1.705 | identical | +7.3; +1.7 |

Sufficient-data checks:
- The saved seed-ensemble scores equal my mean of the three per-seed score files (max |diff| 0 for ActProbe, SAFE-MLP and SAFE-LSTM).
- Suite limits, call counts and labels from the valid records equal the store meta for all 6,000 episodes.

**Frontier (DR-M5) level 2: done, with one limit.** From the saved scores I recomputed the point estimate (draw 0) for all_gbt against the ActProbe alarm and against the STAC-Single alarm, seen and unseen, plus the levels and the SAFE-LSTM difference.
- My own driver did the data handling: units = folds restricted to the suite, val for selection, test for evaluation, per-suite curves, mean of four.
- The rule grid, timer calibration, conformal alarm threshold and budget selection come from the project's library (`src/method_own/frontier.py`, `decision.py`, `scripts/opv_analysis2.py`). I did not re-implement them, so this checks the data flow and aggregation, not the rule library.
- Frontier bootstrap intervals were not recomputed.

## 4. Method checks

| check | result | evidence |
|---|---|---|
| (i) single, non-resumed run | **holds** | `RUN_STARTED.json`: started 2026-11-20 23:43:27, token 928f258 (commit time 23:43:16). The file is unchanged since another agent committed it at 23:46 (97bd954). `run.log` has exactly one "THE run" line and no "RESUMED". `RESULT.json` meta.resumed = false. Score-file mtimes are in fitting order (stac_single and lookup 23:43, all_gbt 00:15, all_stack 01:16, baselines 01:16–01:17); RESULT.json 01:22. `git diff 928f258 HEAD` over the evaluation code paths (the RESUME_PATHS of e3_eval.py) is empty |
| (ii) 800 test episodes per fold; 2,160 distinct locked | **holds** | Every one of the 10 fold files has 800 test ids, with no train/val/test overlap. Each protocol's five test parts cover the 4,000 campaign-1 episodes exactly once. `lock.json` has 2,160 uids, 2,160 distinct, all in the valid sets. Note: 1,440 are campaign 1 (360 per suite) and 720 are campaign-2 LIBERO-10 replicates, so the test folds hold 1,440 locked episodes (A7b-006) |
| (iii) every record is a GPU-1 record | **holds** | Field `gpu` in `data/smolvla_nominal/campaign{1,2}_valid/episodes.jsonl` is "1" for all 4,000 + 2,000 records. Campaign 1: 2,100 GPU-1 originals (source_dir campaign1) + 1,900 GPU-1 re-runs of GPU-0 keys (campaign1_gpu1). Campaign 2: 970 + 1,030. Each valid record was matched to its source-campaign record by launch + pid, and that record's own `gpu` is "1" (6,000 of 6,000). The store meta of all 6,000 says gpu "1". The episode files' own meta `gpu` is the device name ("NVIDIA GeForce RTX 3090", same for both GPUs), so the index rests on the launch records |

Other source statements re-derived:
- J7 has 90 runs: 30 seed directories with scores.npz and val_scores.npz for each of full / safe_mlp / safe_lstm, and J7_COMPLETE is present.
- ActProbe's official AUROC equals the stored one in 30 of 30 runs (`e3c_baseline_check.json`, absdiff 0.0). SAFE has 54 of 60 exact and the rest ≤ 1.1e-3; the text makes no claim for SAFE.
- The Q47 prediction, hypothesis and planned-analysis texts at the registering commit 9033e75 (2026-11-20 23:02, before the run) equal the current ones.

## 5. Task-level bootstrap intervals (own resampling)

I recomputed the paired task-level bootstrap of the mean of four suites with my own code, under two schemes:
- **coupled:** one draw of 10 task multiplicities shared by all four suites. This is what `e3_eval.py` effectively does, because `MO.Boot` calls `rep_common.boot_weights` with the same seed for every suite and every suite has 10 tasks × 50 scenes, so the multinomial stream is identical. I confirmed with its own weight function that the task draws are equal in all four suites.
- **independent:** tasks resampled independently within each suite. This is the usual stratified design.

Each scheme ran 20 × 2,000 draws, so each endpoint has a Monte-Carlo sd (0.04–0.17 points). I allow |z| ≤ 3, i.e. 0.1–0.5 points: the file's endpoint comes from one 2,000-draw run, so its difference from my 20-run mean has about that sd.

| difference (seen unless stated) | RESULT.json (text) | own, coupled | own, independent |
|---|---|---|---|
| same-task all_gbt − ActProbe ens | [−0.24, +4.39] ([−0.2, +4.4]) | [−0.36 ± 0.06, +4.28 ± 0.09], z +1.9 / +1.3 | [−0.23 ± 0.06, +3.99 ± 0.04], z −0.2 / **+8.9** |
| pooled all_gbt with prior − ActProbe | [+0.39, +2.61] ([+0.4, +2.6]) | [+0.36 ± 0.04, +2.72 ± 0.05], z +0.7 / −2.1 | [+0.17 ± 0.04, +2.93 ± 0.04], z **+5.4 / −8.2** |
| same-task all_gbt − STAC-Single | [−1.06, +2.63] ([−1.1, +2.6]) | [−1.15 ± 0.04, +2.56 ± 0.07], z +2.2 / +1.0 | [−1.25 ± 0.05, +2.40 ± 0.06], z **+4.1 / +4.2** |
| same-task all_gbt − SAFE-LSTM ens | [+3.67, +13.21] ([+3.7, +13.2]) | [+3.65 ± 0.15, +13.19 ± 0.13], z +0.1 / +0.2 | [+2.77 ± 0.17, +13.97 ± 0.14], z **+5.4 / −5.4** |
| same-task all_gbt − ActProbe seed mean | [+0.35, +4.91] ([+0.4, +4.9]) | [+0.33, +4.78] | [+0.40, +4.73] |
| same-task ActProbe ens − STAC | [−3.04, +0.07] ([−3.0, +0.1]) | [−3.13, +0.14] | [−3.20, +0.64] |
| same-task ActProbe seed mean − STAC | [−3.81, −0.64] ([−3.8, −0.6]) | [−3.80, −0.58] | [−3.93, **−0.01 ± 0.07**] |
| same-task all_gbt − ActProbe ens, unseen | [−0.64, +6.06] ([−0.6, +6.1]) | [−0.64, +6.31] | [−0.43, +5.79] |

The file's intervals are reproduced within Monte-Carlo error under the coupled scheme, which confirms that the file is computed as its code says. Under independent per-suite resampling the ends differ by up to 0.9 points (z up to 8.9).
- No interval cited in the texts changes its zero inclusion.
- One comes close: ActProbe seed mean − STAC-Single (quoted in Q47 (f) as [−3.8, −0.6]) has an upper end of −0.01 ± 0.07, i.e. at zero.

## 6. What I could not check, and why

- "the 2,160 locked episodes read for the first time": not checked, because I audited no access log of the development runs. The lock guard's code was read, not its history.
- The J7 baselines' training data were traced only through the guard (fold ids / md5, ids of the score files), not to the feature files they were trained on.
- Frontier (DR-M5) bootstrap intervals and the rule library internals: not re-implemented (§3). Point estimates only.
- Scene-level intervals: not recomputed, only looked up.
- Part B pending rows (11): their stages have not been rebuilt.
- Part B sample: 29 numbers, not 30, because the scoped parts contain only 25 numbers the patch list does not cover.
- RESULT.json is not under version control (git-ignored). I recorded its md5 above. Any later change would not be visible in git.

## 7. Observations on the evaluation's method (stated as observations, with evidence)

1. **Bootstrap draws coupled across suites** (all panel intervals: same-task, pooled, matched pairs).
   - Evidence: `MO.Boot` → `rep_common.boot_weights(gt, 2000, BOOT_SEED)` with one fixed seed for every suite cell; every suite has 10 tasks × 50 scenes, so task j of every suite gets the same multiplicity in every draw.
   - Effect: the mean-of-four interval resamples 10 "task-index groups", each pairing four unrelated tasks by alphabetical position, instead of 40 tasks stratified by suite.
   - It does not favour one side systematically: of the differences in §5 it widens some and narrows others.
   - But the endpoints depend on an arbitrary ordering, and with independent draws they move by up to 0.9 points; one verdict-relevant interval (ActProbe seed mean − STAC) then ends at 0.0.
   - The frontier bootstrap uses a different seed per suite and is not affected.
2. **Seed ensemble as the headline baseline.**
   - "ActProbe (ens)" is the mean of three retrained seeds' per-call scores. That is a stronger detector than the single model of the paper protocol; the seed mean is the closer analogue.
   - The choice decides verdict words: same-task all_gbt − ActProbe is +2.0 [−0.2, +4.4] ("level") against the ensemble, but +2.7 [+0.4, +4.9] (resolved) against the seed mean.
   - The prediction did not fix it. The texts headline the ensemble, which is the conservative choice for "ours".
   - On unseen folds the ActProbe frontier level varies strongly by seed: 39.9 / 54.3 / 44.1, ensemble 49.9.
3. **Tie snapping applies to learned probes only** (1e-6, `snap` on probe windows; our rows and STAC-Single are not snapped).
   - Merging near-equal float32 outputs into ties can only lower a probe's AUROC when the merged values were correctly ordered.
   - Effect here: ActProbe 0.000, SAFE-LSTM 0.000 (seed mean −0.007), SAFE-MLP −0.45 (ensemble 68.27 vs 68.71 exact) and −0.99 (seed mean).
   - This leans slightly against the baselines. It is small and was disclosed in §5.11 for SAFE-MLP.
4. **Pooled "with prior" comparison is asymmetric.**
   - `all_gbt` with the explicit prior (85.4) is compared with ActProbe without one (83.9).
   - With ActProbe's own Platt+prior (83.8) the gap would be +1.6 instead of +1.5, so the asymmetry does not inflate the reported gap.
   - The registered (c) is worded this way. The 83.9 should still be labelled "without prior" wherever it is set against 85.4 (REPORT.md §0, Paper M, results.tsv).
5. **Unseen decision value.**
   - The +7.3 over the ActProbe alarm comes with ActProbe's false-alarm rate on unseen test successes at 37.5 % against a 15 % target (seen: 16.0 %). The text says so and does not claim a better ordering; unseen same-task is +2.6 [−0.6, +6.1].
   - No re-calibrated ActProbe was run, so the decision-value gap on unseen tasks measures calibration transfer, as stated.
6. **Replicate-panel baseline scores come from a separate scoring run** (`results/rep_probes/cache`; SAFE-LSTM "tf32emu").
   - Their campaign-1 scores differ from the J7 scores by up to 1.5e-5 (`e3c_baseline_check.json` replicate_cache), which is above the 1e-6 tie tolerance.
   - I used the saved replicate scores as given. Effect not quantified.
7. **Mixed definitions in one sentence.** §6 and Paper M §5 set the development screen's fixed-10 %-budget value (+3.0 [+1.7, +4.3]) next to test-fold DR-M5 frontier values (+3.0 [+1.7, +4.6]). The comparable development number is the frontier +3.2 [+1.4, +5.2].

## 8. Re-check of the corrected lines (commit 856b3ab against c6f17d8)

[exp-Audit7b], 2026-11-21 02:00 (CST). Scope: every changed or added statement carrying a number or a claim in `git diff c6f17d8 856b3ab -- rounds/07/REPORT.md REPORT.md paper/M/draft.md paper/A/draft.md predictions.tsv results.tsv results/gpu0_rerun/effect.md scripts/rep_decomp.py results/rep_decomp/summary.md`. Script `scripts/audit7b_recheck.py`; rows C-001…C-047 in `round-07b.csv` (`part` = C). Values were re-derived from:
- `RESULT.json` and my bootstrap files `scratch/audit7b/l2_boot*.json`;
- the rebuilt result files `results/own/audit/metrics_summary.csv`, `results/opvalue_own/bootstrap.csv`, `results/rep_decomp/decomp_smolvla.csv`, `results/rep/episodes.csv`, and the snapshot `results_before_gpu0_rerun/` for old values;
- the audit CSVs, and git.

**Totals, part C: 47 rows — 43 match, 4 ambiguous, 0 wrong, 0 off-by-one, 0 no-source, 0 not-checked.**

Checked as asked:
- **(a) "How the intervals are drawn" (rounds/07 L767-779).** All eight independent-draw intervals and all eight file intervals in brackets equal my §5 table at two decimals.
  - Coupled draws are confirmed for both the task-level and the scene-level draws of the test evaluation.
  - The development screen draws the same way: task draws are identical in its four suites. Its suites have 8 tasks × 40 scenes each; the "10 × 50" in the sentence describes the test evaluation.
  - The frontier seeds differ per suite in both scripts.
  - Zero inclusion is unchanged for all eight intervals, and the seed-mean deficit ends at −0.01 ± 0.07.
- **(b) Second-pass paragraph (L887-925).** All counts match: 148 / 91 / 57 / 126 / 22; 246 / 229 / 2 / 1 / 3 / 11; 459 numbers; 1.6e-14; 3e-3; 1,190 pairs in 500 scenes. The totals of both passes match too: 412 + 394 = 806; 341 + 355 = 696; 35 + 1 = 36; 13 + 3 = 16; 18 + 24 = 42; 5; 11.
- **(c) Q47.**
  - Columns id … planned_analysis are byte-identical between c6f17d8 and 856b3ab. The prediction text equals the registration at 9033e75, and no other line of `predictions.tsv` changed.
  - The outcome additions match (independent intervals, md5, 4,000 + 2,000).
  - The verdict's part words are unchanged and correct. Its new SAFE sentence is ambiguous (C-042, below).
- **(d) results.tsv.**
  - `own_rollouts_test_evaluation_all_gbt` matches (6000; 1,440 + 720 locked; +2.7 [+0.4, +4.9]; 83.9 without prior; md5).
  - `gpu0_rerun_J7_probes_and_own_rollout_rebuild` matches. Old exact (snapshot): 69.815 − 71.452 = −1.636, printed −1.64 / −1.6. New: 69.876 − 71.547 = −1.671, printed −1.67 / −1.7. Pooled is +6.67 → +6.45. `effect.md` L47 matches as well.
- **(e) Paper A.**
  - The three "−1.7" (L52, L122, L678) match.
  - The marker at L974 is present, and the status block (L5-6, L15-17) now excepts the 8.3 remark and lists 8.3 among the π0 places.
  - The 29.2 % is the rebuilt campaign-1 seed-0 LIBERO-10 rate, 146 / 500 (snapshot 147 / 500 = 29.4). It is final.
  - The L634 marker now names only the 73.7.
  - LIBERO-10: +19.54 [+14.60, +24.38], task-cluster [−3.48, +38.91], from `opvalue_own/bootstrap.csv` libero_10, 10 %, (6)-(3).
  - SAFE-MLP (b)-(c), q .25, seed mean: −6.56, scenes [−12.10, −0.94], tasks [−13.83, +1.74].
  - The three figure-list notes match.
- **(f) Paper M.**
  - Twin rows: +3.4 / +8.9 / +12.8 (m = 1 / 2 / 4, failure fraction alone) and +8.8 / +12.7 / +14.8 (added to the STAC-Single offset). Source: `screen.tsv` mean_seen_d_run25 and the D12 definition in `variants.py`. All six are differences to STAC-Single on development data.
  - Development decision values: +3.0 [+1.7, +4.3] (fixed 10 %) and +3.2 [+1.4, +5.2] (frontier).
- **(g) rep_decomp.**
  - The edited f-string evaluates `v(S('stac_single', 'deterministic', q, 'b'))` = `f"{auroc:.1f}"`. Read from `decomp_smolvla.csv` (not executed) the inputs are q .25: 60.672 → "60.7" and q .50: 75.460 → "75.5".
  - `summary.md` L64 (scene-weighted 60.3 / 73.8, task-weighted 63.4 / 78.1, pair-weighted 60.7 / 75.5) now agrees with its own L61 and with the csv. L64 was edited by hand, not regenerated, but its text equals what the generator now prints.

**Non-match rows (all ambiguous):**

| id | file:line | as written | as derived |
|---|---|---|---|
| C-015 | rounds/07/REPORT.md:785-787 | "`RESULT.json` … and the saved scores are over the repository's file-size cap and exist on disk only" | `results/` is git-ignored. `git_select.py` force-adds only .md/.csv/.tsv/.json/.txt ≤ 1 MB. RESULT.json (13.1 MB) is excluded by that size cap; the scores are .npz (0.16–3.5 MB, four of ten under 1 MB) and are excluded by file type, not size |
| C-016 | rounds/07/REPORT.md:690 | heading "(run token 928f258, results 8ba88e8; …)", unchanged | 8ba88e8 holds the rendered report only. That is now said at L785-787, in Q47 and in results.tsv, but the heading still says "results" (the remaining part of A7b-075) |
| C-017 | rounds/07/REPORT.md:796-799 | "SAFE-MLP is 4.2 to 4.8 below, resolved against `all_gbt` only" | Over tasks this is true: all_gbt − SAFE-MLP +4.76 [+0.49, +8.49]; all_stack − SAFE-MLP +4.42 [−0.16, +8.21]; STAC − SAFE-MLP +4.21 [−1.09, +8.32]. Over scenes all_stack − SAFE-MLP also excludes zero, [+0.24, +8.85]. Add "over tasks". The SAFE-LSTM part (7.97 / 8.52 / 8.19, all resolved) matches |
| C-042 | predictions.tsv:66 (Q47 verdict) | same SAFE-MLP clause | as C-017 |

**First-pass ambiguous / non-match rows after the change:**
- **Resolved:**
  - A7b-004, -006, -059, -077, -078 (counts). The one exception is "read for the first time", still not checked.
  - A7b-009, -061, -088 ("above" / "level").
  - A7b-052, -065 (fixed budget vs frontier); A7b-058 (REPORT.md variants); A7b-066 (twin range).
  - A7b-086 and -087, except the task-level qualifier of C-017 / C-042.
  - B-003, -008, -097 (−1.7); B-245 (π0 marker); B-240 (29.2 marker); B-246 (figures, marked in the figure list).
  - The coupled-bootstrap level-2 rows A7b-138 to -145 are disclosed in §5.11 and Q47. The tables keep the registered intervals.
- **Still ambiguous:** A7b-075, now confined to the §5.11 heading (C-016).
- **New in 856b3ab:** C-015 (wrong reason given for the scores not being in git) and the missing "over tasks" in C-017 / C-042. Nothing introduced is wrong at the printed precision.
