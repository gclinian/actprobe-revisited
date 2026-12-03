# Campaign 10: pipeline test on partial data (no outcome statistics in this note)

[exp-C10P], 2026-11-21 15:01–15:10 (times from `date`). CPU only (`CUDA_VISIBLE_DEVICES=""`, one process at a time,
nice 15). Campaign 10 was running (tmux `ap-roll-campaign10`, 7 workers); its directory, workers and session were
not touched: a snapshot of `plan.jsonl`, `units.jsonl` and `episodes.jsonl` (15:01:45; 267 records, all parseable, no
crashed record, every npz present) plus a symlink to `episodes/` was taken in
`scratch/c10_partial/20261121-150145/out/camp/` and every step ran on it, all outputs under
`scratch/c10_partial/20261121-150145/out/` (a directory named `out` is never selected by `scripts/git_select.py`, so
none of it is committed; nothing under `results/` except this note). Module paths of `c10_features.py` /
`c10_regress.py` / the analysis tests were redirected by small wrappers in that directory (`run_features.py`,
`run_regress.py`, `run_tests_analyze.py`; their paths were written before the outputs were moved into `out/`); no
script logic was changed for the test.
Per the coordinator's instruction this note contains no ceiling, AUROC, regression score, Q51 / Q53 status or other
outcome-related statistic.

## Steps run (PARTIAL: 267 of 2,696 episodes)

| step | ran | result |
|---|---|---|
| `c10_check_episodes.py` (snapshot) | yes, 8 s | exit 1, as expected on partial data: 2,781 of 2,792 checks pass; the failures are (1) "records present for every planned episode" (2,429 not yet run), (2) 9 episodes whose replayed prefix differs from the base record, (3) 1 control that differs from its base record over the whole episode. No failure of scene identity (267/267), schema, stored-vs-recomputed comparisons, generator streams or the RNG audit |
| `c10_analyze.py` without `--partial` | yes | refused cleanly (exit 2, "campaign incomplete (267 of 2696 ...)") |
| `c10_analyze.py --partial` | yes | exit 0; every heading and labelled line carries "PARTIAL: 267 of 2696"; JSON, md and the per-base CSV (654 rows = all base × q, empty shares for bases without episodes) written |
| `c10_features.py` q .25 / .50 | yes, 14 / 13 s | identical to the features built in the morning (features use base records only); reconstruction ≤ 1.04e-7 |
| `c10_regress.py --partial` | yes, 17 s | exit 0; all headings "PARTIAL: 267 of 2696"; q .25 fitted (8 model / target combinations, ridge and boosted trees chosen in the folds); q .50 no model fitted (note "fewer than 20 rows / 10 scenes") |
| `c10_tests.py analyze` (after the fix below; outputs redirected) | yes | 14/14 |

## Counts

| | q = .25 | q = .50 |
|---|---|---|
| units (base × q) planned / started / complete | 376 / 69 / 63 | 278 / 0 / 0 |
| continuations finished / planned | 263 / 1,504 | 0 / 1,112 |
| controls finished / planned | 4 / 40 | 0 / 40 |
| replayed prefix identical (continuations) | 254 / 263 | – |
| replayed prefix identical (controls) | 4 / 4 (whole episode identical: 3 / 4) | – |
| scene-check failures | 0 / 267 | – |
| matched pairs usable (both bases with ≥ 1 prefix-identical continuation) | 32 of 188, 10 tasks (34 using all continuations) | 0 of 139 |
| pairs with 4 counted continuations on both bases (split half) | 28 | – |
| regression rows (bases with ≥ 1 prefix-identical continuation) | 67 | 0 |

**The 9 diverged prefixes fall on 3 base rollouts.** Their first differing call is 8 or 6, before the branch call 13.
In every case the proprio observation at that call equals the base's, and only the policy's output differs (max
|chunk difference| 0.02–0.05 normalised; executed actions ≤ 0.0044 in env units): GPU numerical nondeterminism.
Rendering differences cannot be excluded, because images are not stored.
* KITCHEN_SCENE3 seed0 init36: 4 / 4 diverge at call 8, and the 4 replays are identical to each other. The 500-pair
  yardstick (`results/gpu0_rerun/g0d_G2_yardstick_pairs.csv`) has this key's second GPU-1 run diverging at call 8 too:
  the recorded base is the odd one out, reproducibly.
* KITCHEN_SCENE4 seed0 init2: 4 / 4 diverge at call 6; the replays fall into two different groups. In the yardstick
  this key's two runs were identical.
* KITCHEN_SCENE3 seed4 init43 (campaign 2, not in the yardstick): 1 / 4 diverges at call 8.

**What the analysis should do with such rollouts (as already implemented):** primary shares count prefix-identical
continuations only; a base with none drops its pair; the "all continuations" variant is reported beside it. To
add (reporting only, no change to computed quantities): list the dropped pairs per task (KITCHEN_SCENE3 has only
6 / 4 pairs, so a dropped pair shifts its task weight). For a base like init36, whose replays agree with each other but
not with the record, the continuations are valid branches of a state that differs slightly from the recorded one. They
are excluded from the primary analysis by design.

## Behaviour when a branch time has no data (q .50 now)

* `c10_analyze.py --partial`: q .50 tables show 0 finished / 0 pairs; registered parts depending on q .50 are "n/a"; no
  exception.
* `c10_regress.py --partial`: q .50 "no model fitted", its Q53 entry "no pairs", "(a) at both branch times" "n/a".
* Empty snapshot (0 records): `c10_analyze.py --partial` runs, labelled "PARTIAL: 0 of 2696"; `c10_regress.py
  --partial` likewise (tested this morning).
* Without `--partial`, both scripts refuse with exit 2.

## Bug found and fixed

`c10_analyze.py`, DR-B1 block: with no usable pair at q .25 the difference d and its interval are NaN; all comparisons
are then False, so "case 3 (neither case 1 nor case 2)" was reported as met. Fix: when d or its interval is not finite,
all three cases are reported as `None` (not decidable). On complete data d and its interval are finite, so nothing
computed changes; `c10_tests.py analyze` 14/14 after the fix. Checked on an empty snapshot: cases None / None / None.
```
@@ -390,6 +390,9 @@ def analyze(camp: Path, partial: bool, synthetic_monitors: bool = False):
                         case3=dict(rule="neither case 1 nor case 2", met=bool(not (dv >= 8 and ci[0] > 0) and
                                                                              not (dv < 4 and ci[1] < 8))))
+    if not (np.isfinite(dv) and np.all(np.isfinite(ci))):  # no pairs at q = .25: no case can be decided
+        for c_ in ("case1", "case2", "case3"):
+            reg["DR-B1"][c_]["met"] = None
     R["registered"] = reg
```

## Not bugs, but to decide or know

1. **DR-B2 is not implemented as a block in `c10_analyze.py`** (it was registered after the script was written). Its
   quantities (ceiling − STAC-Single at q .50 on the prefix-identical pairs, task-level interval) are computed and
   tabulated per branch time. The mechanical three-case evaluation for q .50, and DR-B2's "both branch times"
   condition, are missing. Adding them is new output, not a fix, so I did not add them.
2. `c10_check_episodes.py` exits 1 whenever any prefix diverged, which on the full campaign is an expected and marked
   event (and on partial data whenever records are missing). Its exit code therefore cannot serve as a pass/fail
   signal for the campaign; the per-check counts in `c10_check.json` are the information.
3. The check script writes `c10_check.json` into the campaign directory it is given. For this test it was given the
   snapshot. Run on the real directory it would add that file there (the analysis does not read it).
4. My own terminal: while summarising the partial analysis JSON, a status field of the registered parts was printed
   to my session once. It is not reproduced here or anywhere else.
