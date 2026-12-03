# Audit of the final-report draft REPORT.md (round 2, first pass)

Auditor: [exp-audit], 2026-11-20 22:12–22:21 CST, CPU only. The audited text is `REPORT.md` at commit 9322ee6; the
working copy is identical to it. Scope: §1.2–1.4 and §2.1–2.6, the result and verdict cells of P9–P13 in
`predictions.tsv`, today's rows of `results.tsv`, and consistency with `STATUS.md` and `JOURNAL.md`. Cells marked
[pending] were skipped. The partial Cosmos3-Edge arm A (200 of 500 episodes) was audited as the data stand now.

**Method.** Everything was recomputed from the lowest-level files with our own code:
- episode records `data/<arm>/episodes.jsonl` and the earlier run's records (read-only);
- per-call window scores and predictions under `data/an/pred/<tag>/`;
- features `data/an/features/<tag>/metrics_logs/*.jsonl`;
- per-run `metrics.csv`, `bootstrap.csv` and `timeliness.csv`;
- the bundled π0 checkpoints, re-run on CPU with our own driver (only the network class is reused);
- `config.yaml` of the Light-WAM checkpoint, the HF snapshot, and the authors' `eval_logs`.

`summary*.md` was not used as a source. Scripts: `scripts/audit_r02_f1_*.py` (data, success, reproducibility),
`scripts/audit_r02_f2.py` (trained-detector metrics), `scripts/audit_r02_f3_*.py` (transfer, signals),
`scripts/audit_r02_own.py` (§2.1, rules, predictions, results.tsv, STATUS) and `scripts/audit_r02_merge.py`.
Rows: `results/audit/round-02.csv` (prefixes F1-, F2-, F3-, O-).

## Counts

| status | n |
|---|---|
| match | 321 |
| imprecise | 27 |
| wrong | 2 |
| unsupported | 2 |
| rounding | 1 |
| not-checkable | 2 |
| **total** | **355** |

**What holds.** Every headline number re-derives from the per-run predictions to the report's rounding:
- **Light-WAM, protocol B, seen tasks:** 82.8 / 70.5 / 68.1 / 36.4 (own: 82.77 / 70.54 / 68.13 / 36.44).
- **Light-WAM, label-free window:** 75.4, and the difference +4.9 [−2.5, +12.3] (own bootstrap [−2.6, +12.4]).
- **SmolVLA arm S:** 81.9 / 73.8 / 72.9 / 72.0.
- **Bundled π0 detector, re-run independently:** 73.2 / 48.4 / 71.6 on Light-WAM and 63.3 / 62.1 on arm S.
- **Table 5:** the ratios 0.79 / 2.40 / 1.31 / 2.04 and their same-task AUROCs.
- **tce_motion correlations:** +0.24 / +0.39, −0.13 / −0.35 and −0.13 (198 successes).
- **Counts and rates:** all success counts (198/200, 450/500, 446 within 520, 348/500), the top-three share of 68 %, and Spearman 0.93.
- **Checkpoints and models:** revisions `c835157a`, `7cc8593f` (step 80,000) and `a24f1f38`; parameter counts 4.56 B and 1.99 B; the action loss on chunk steps 0–7 only (`num_prefix_steps 8`, `tail_weight 0.0`); determinism.
- **Reproducibility:** five processes bit-identical, arm A different on 20 of 20 keys, and task 3 / init 2 flipping.
- **Rules:** all were written before the data. The primary-arm rule is from 14:13, before the 8-step smoke; the feature-space rule is from 15:10, before the first arm-A episode at 15:12.

One convention is never stated. Protocol-B pooled AUROCs are pairs pooled over the 15 runs (ΣU / Σpairs), not means
over runs. That is why the same cells appear as 84.2 / 80.5 / 65.6 in STATUS.md and in round 1 (means), but as
84.1 / 80.4 / 65.1 here.

## Everything that is not "match", with proposed wording

### Wrong
1. **§2.4(f), "carries 51–78 % of the env-space consistency error for all policies here" (F3-085).** Pooled over
   queries the share is 61–85 %: SmolVLA 78 / 79 %, arm S 77 / 79 %, Light-WAM 61 % in successes and 85 % in
   failures, Cosmos3 arm A 78 %. No current file gives 51 %; 54 % comes from an old format-check smoke.
   → "carries 61–85 % of the env-space consistency error (pooled over queries; Light-WAM 61 % in successes, 85 % in
   failures)". §4 item 9 ("half to three quarters") should become "about 60–85 %".
2. **§2.3 Cosmos3 bullet, "one is alarmed after 136–144 steps by the SmolVLA-trained probe and by STAC-Single, one
   looks like a success in the early window to every detector" (F1-038, with F1-037).** Both failures raise alarms
   at the detectors' own thresholds: task 3 / init 2 already at step 64 (π0 detectors, target normalisation), and
   task 9 / init 13 at steps 80–344.
   → "both failures raise alarms at the detectors' own thresholds (task 3 / init 2 from step 64, task 9 / init 13
   from step 80), as do a quarter or more of the successes; in the early window the second failure's score lies at
   the 21st–53rd percentile of the same-task successes, i.e. it looks like a success".

### Unsupported
3. **P13 verdict, "TCE ratio 0.79 is just below the predicted 0.8–1.5" (O-020).** The prediction's own reference
   values ("π0's 2.1 and SmolVLA's 8.7") are whole-episode ratios (2.13, 8.75). On that definition Light-WAM's ratio
   is 0.82, inside the range; 0.79 is the early-window value.
   → "TCE ratio 0.82 over whole episodes (the definition of the prediction's reference values 2.1 / 8.7) is inside
   0.8–1.5; in the early window it is 0.79; in both the direction is reversed against the VLAs".
4. **§1.4 / §2.3 / §5 against the registered rule of P5 / P6 / P8 (O-024).** The rule says "Evaluable only for an
   arm with at least 15 failures; otherwise that arm gets another seed first". The report never mentions the second
   half.
   → add to §2.3(c) or §4: "P5 required another noise seed for an arm below 15 failures; at about 1 % failures this
   needs about 1,200 more episodes per 15 failures, so arm A is reported as not evaluable instead (deviation from
   the registered rule)". Alternatively, run the extra seed.

### Rounding
5. **§2.4(e), "below chance (38–47)" (F3-083).** The low end is 38.515.
   → "(38.5–47.0)".

### Imprecise
6. **§2.2 and §2.3(c) captions: aggregation not stated (F2-026, F3 note).**
   → "AUROCs: failure–success pairs pooled over the 15 cross-validation runs; F1 and first alarm: mean ± population
   std over runs".
7. **§2.2, protocol-A table, "official splits" (F2-039).** The π0 row is the pipeline's own seeded splits (79.34),
   not the released partitions (79.42, the value used in §2.1 and round 1).
   → "50 episodes per task, splits drawn with the official recipe", or use the released-partition row. Also say
   which file the "+1.3 [−1.1, +3.6]" comes from: `bootstrap.csv`; `window_check.md` has [−0.9, +3.5].
8. **§2.6, cited `results/an/window_check.{csv,md}` (F2-185).** The file still holds superseded arm-S rows (86.4 /
   76.1). Regenerate it before linking.
9. **§2.3(b) caption, "mean ± std" (F3-027).** The values reproduce only with the population std.
   → "mean ± population std over the three checkpoints".
10. **§2.3(b) and §2.4(c) "target's own lookup table" 72.2 / 71.5, against 73.8 / 70.5 in §2.3(c) and §2.6
    (F3-028).** These are two different estimates, and the report doesn't say so.
    → add "(cross-fitted over all target episodes and scored as one set; the per-fold values of (c) are 73.8 /
    70.5)".
11. **§2.4(a) definition (F3-046).** The window is taken over all episodes of the set, and TCE leaves out the first
    query.
    → add "early window over all episodes of the set; TCE without the first query (0 by definition)". Also add,
    because P13 used it (O-022): "over whole episodes the TCE ratios are 2.13 / 8.75 / 0.82 (π0 / SmolVLA /
    Light-WAM)".
12. **§2.4(b).1, "compares outputs that never carried a loss with trained ones" (F3-050).**
    → "compares the previous chunk's untrained steps 10–31 with the new chunk's steps 0–21, of which only 0–7
    carried a loss".
13. **§2.4(b).2, "far more than a VLA's … 0.09–0.10 for SmolVLA" (F3-051).** This is shown against SmolVLA only;
    π0 is 0.25.
    → add "(π0: 0.25)".
14. **§2.4(b).3, "SmolVLA's … (−0.13 / −0.35)" (F3-053).** These are the earlier run's values.
    → "SmolVLA's (earlier run −0.13 / −0.35; arm S −0.09 / −0.34)".
15. **§2.4(b).3, what is correlated (F3-055).**
    → add "(consistency error and motion both without the gripper dimension)".
16. **§2.4(e) diagonal, π0 62.8 against 65.1 elsewhere (F3-081).**
    → caption "diagonal = own cross-validated value with the window over all episodes, as in the other cells (π0:
    62.8; 65.1 with the per-fold window of the other tables)".
17. **§2.4(e), "close to each target's own value" (F3-082).**
    → "(62–74; within 1 point of the target's own value, except the π0 probe, 3–7 points below on SmolVLA)".
18. **§1.3 l.73 and §2.5 l.321, "object and fixture poses … bit-identical in all four arms (checked on 20 keys)"
    (F1-017, F1-043).** The fixture poses are bit-identical on every shared key, but no stored record shows
    Light-WAM's object state identical: it is recorded at another point, before 30 settle steps.
    → "the fixture poses of a key are bit-identical in all four arms (checked on every shared key), and the objects
    start from the same LIBERO initial state; Light-WAM's first observation differs because it settles for 30
    instead of 10 steps".
19. **§2.3(a), "70.8 % in the earlier run" (F1-032, O-010).** This is the seed-0 cohort only; §2.2 gives 68.1 % for
    the same "earlier run".
    → "70.8 % in the earlier run's noise-seed-0 cohort (68.1 % over all 3,000; same checkpoint, other harness, GPU
    and a 500-step limit)".
20. **§2.3(a), "per-task rank correlation 0.93" (F1-033).**
    → "0.93 with the earlier run's seed-0 cohort (0.90 with all six seeds)".
21. **§2.3 l.229, "rank 21–53 among same-task successes" (O-032).** This is a percentile; the task has only 19
    successes in these 200 episodes.
    → "(21st–53rd percentile among same-task successes)".
22. **§2.5 l.330, "(0.004–0.4 on values of order 0.5)" (F1-048).**
    → "(maximum difference 0.002–0.35 per key, on actions up to about 0.5 in magnitude, gripper ±1)".
23. **§2.5 l.333, "[cause: … cuDNN … — pending]" (F1-052, O-025).** The test is done (`data/c3_cudnn0_r1`, `_r2`,
    JOURNAL 21:16, results.tsv row 11).
    → "With cuDNN's per-process algorithm selection switched off, two processes are bit-identical to each other but
    differ from both the benchmark-on class and arm A from the first chunk: the per-process algorithm choice
    separates the classes; rollouts are reproducible in distribution only".
24. **§2.1 and results.tsv row 7, "OpenVLA … 73.9 ± 2.9" (O-003).** Unseen runs 1 and 2 are the same partition
    (identical test set and AUC), so the ± is over two distinct partitions.
    → add "(two of the three released unseen partitions coincide)".
25. **STATUS.md "Round-2 results so far" (O-026).** It still quotes the means over runs (84.2 / 80.5 / 65.6, 82.9 /
    75.6 / 69.4). Update it to the report's pair-pooled values or name the aggregate.
26. **results.tsv row 13, "success 90.0 % (446 of 500 within 520 steps)" (O-030).**
    → "success 90.0 % (450 of 500; 446 within 520 steps)".
27. **JOURNAL 16:17, "every episode is a deterministic function of its key … verified bit-identical across
    processes" (F1-053).** Arm A contradicts this. It is a journal line, not report text; §2.5 already gives the
    correct picture.
All 27 imprecise rows are covered by the list: some rows were merged into one item because they are the same
finding. F1-037 is part of item 2, F1-017 and F1-043 are item 18, O-010 is item 19, O-022 is item 11, and O-025 is
item 23.

### Not checkable
- **§1.3, the earlier SmolVLA run's "fp32 backbone … RTX 3090" (F1-014).** The records have no dtype or GPU-name
  field.
- **results.tsv row 7, "500 of 1998" (O-005).** The OpenVLA release total was not re-counted.

### Noted outside the audited text (no correction needed)
- Arm B (running, 56 episodes at 22:16) reproduces smoke B bit for bit on its 20 smoke keys.
- Arm A's 200 episodes are inits 0–19 of every task, not a random sample of the 500 keys.
- Light-WAM's same-task 48.4 for the bundled detector is a mean over three checkpoints at 56.2 / 38.5 / 50.6.

## Second pass, part A (lines changed 9322ee6..f208a4b; written 2026-11-21 01:01 CST)

**Scope.** Every added or changed line of REPORT.md, predictions.tsv, results.tsv and STATUS.md between 9322ee6
and f208a4b. Cosmos3-Edge arm-B cells were left out (pending).

**Rows.** `pass` = 2A in `round-02.csv`, ids P2A-*. Sources:
- G1: π0.5 in-domain numbers, cohort and folds (`scripts/audit_r02b_g1.py`);
- G2: the shipped π0 detector on π0.5 and the transfer matrix (`scripts/audit_r02b_g2_*.py`);
- G3: section 3, P13 / P14 and the figures (`scripts/audit_r02b_g3_rows.py`);
- O: the pass-1 corrections, STATUS and results.tsv (`scripts/audit_r02b_own.py`);
- merged by `scripts/audit_r02b_merge.py`.

| status | n |
|---|---|
| match | 139 |
| imprecise | 20 |
| wrong | 2 |
| unsupported | 2 |
| not-checkable | 0 |
| **total** | **163** |

**What re-derives.** Every π0.5 number listed by the lead re-derives with our own code from the feature files and
saved predictions:
- **Cohort:** 597 / 108 episodes, all `gpu == "1"`; keys and labels are equal to the original records.
- **Protocol B, seen tasks:** 75.8 / 76.2 / 67.7; −0.5 [−5.4, +5.0]; label-free −3.5 [−8.6, +1.6]; same-task
  57.0 [48.1, 66.0] against 58.9, difference −1.9 [−8.9, +6.1]. Our own bootstrap agrees within 0.6.
- **F1 and first alarm:** 44.5 ± 11.3 and 0.341 ± 0.079.
- **Shipped π0 detector on π0.5:** 73.3 ± 1.1 / 56.6 ± 2.5, zeroed 72.2 ± 0.6, re-normalised 75.6 ± 0.8 /
  60.3 ± 0.9, lookup table 74.3, STAC-Single 57.1 / 60.2, Spearman 0.50.
- **Signals:** 1.11 / 60.2 / 0.95 / 45.5, 83.6 before the median success length, whole-episode ratio 3.49.
- **Ablation row and earliness row:** all cells.
- **Disagreement, motion, gripper:** relative disagreement 0.09, motion correlation −0.16 / −0.31, gripper share
  81–83 %.
- **Transfer matrix:** every π0.5 cell; four cells recomputed ourselves to within 0.03; the 16 old cells are
  unchanged.
- **Ranges under the matrix:** 58–74, 58–60, 62–74, 36.5–47.0, 58–64 and "within about three points".

**Folds.** No (task, init) scene is split across train, validation and test. Every scene is tested once, and no
split of any fold lacks a class.

**P14.** It was registered at 00:28:55, before the first π0.5 analysis output (00:30:24). "Mixed" is what the
numbers say: 6 of 11 parts hold.

**Pass-1 corrections.** 29 of the 31 are applied correctly. Two new slips:
- the 70/15/15 split wording (item 3 below);
- "SmolVLA 78–79 %" (item 5 below).

### Wrong

1. **REPORT §1.3 table (π0.5 row) and limitation 8, "that run is paused, so the set stays partial (597 of 1,500
   planned)" (P2A-G1-057).**
   - *What is wrong:* the earlier run is still writing good-GPU π0.5 episodes.
     `2026-11-17-actprobe/data/pi05_nominal/campaign6_gpu1/episodes.jsonl` was modified at 00:59 today and held
     764 lines at 01:00. All of them are gpu "1" re-runs of keys that had run on GPU 0, and none is in the analysed
     set. Together with the analysed file they cover 1,360 of the 1,500 keys.
   - *Should say:* "the set analysed is the earlier run's validated file `campaign6_valid` (597 episodes, frozen
     2026-11-19 23:40); a further ~760 good-GPU re-runs exist in `campaign6_gpu1` (still being written) and are
     not included".
   - *Sources:* file mtimes, line counts, and the gpu / key fields of both files.
2. **REPORT §2.2, "The π0.5 cohort is what the earlier run had re-recorded on its good GPU when it was paused"
   (P2A-G1-058).**
   - *What is wrong:* the 597 episodes are not that.
     - 430 are the campaign's original GPU-1 episodes (382 successes, 48 failures).
     - 166 come from `campaign6_gpucheck` (`"preset": "subset"`), a case-control re-check of all 131 campaign
       failures plus 131 successes, 126 of its 262 keys from task 8. Of these, 106 succeed and 60 fail.
     - 1 is another re-run.
     - The cohort is therefore failure-enriched and task-8-heavy by construction.
   - *Should say:* "The π0.5 cohort combines the 430 episodes of the earlier campaign that ran on the good GPU with
     166 good-GPU re-runs from a case-control check (keys that had failed, plus as many that had succeeded); it is
     enriched in failures and in task 8 by construction, which enters every pooled number and the lookup table".
   - *Sources:* the earlier run's `campaign6`, `campaign6_gpucheck` (`meta.json`, `episodes.jsonl`) and
     `campaign6_valid`.
   - *Self-correction:* my round-1 audit (S103) called the 597 "the valid re-run set"; that wording has the same
     flaw.

### Unsupported

3. **REPORT §2.2 bullet 3 and the §3 P14 lesson / P14 verdict, "the hardest of the three VLAs" (P2A-G1-060,
   P2A-G3-023).**
   - *What is wrong:* the point estimates are the lowest of the three VLAs. But the cohort re-selected every failure
     of the campaign, and the same-task interval [48.1, 66.0] contains π0's 65.1.
   - *Should say:* "on this partial, failure-enriched π0.5 cohort it has the lowest same-task values of the three
     VLAs (57.0 against 65.1 and 69.4; interval [48.1, 66.0])".
4. **REPORT §2.4(c) prose, "the picture is closer to Light-WAM's than to SmolVLA's" (P2A-G2-015).**
   - *What is wrong:* this holds for the pooled score only. Among rollouts of the same task, π0.5 is above chance
     (56.6 ± 2.5, every checkpoint 53.4–59.5; 60.3 re-normalised) and nearer SmolVLA (62.1 / 71.7) than Light-WAM
     (48.4 / 45.6).
   - *Should say:* "On π0.5 the pooled score is almost all task prior, as on Light-WAM (72.2 of the pooled 73.3
     without any action input), but among rollouts of the same task the detector is above chance (56.6 ± 2.5; 60.3
     after re-normalisation), below its 62.1 / 71.7 on SmolVLA".
   - *Source:* `results/an/transfer/pi0_bundled__{pi05_lw,smS_env7,lwL_env7}.csv`, recomputed.

### Imprecise (short)

**Pass-1 corrections**
1. **§2.2, "This convention holds for every cross-validated table".** The transfer matrix §2.4(e) is a mean over the
   15 models. Add "except the transfer matrix (means over models)".
2. **§2.2 protocol A, "70/15/15 splits".** The realised splits are 342 / 68 / 90 episodes (18 % test). Write
   "nominally 70/15/15; realised 342 / 68 / 90".
3. **§2.4(f), "SmolVLA 78–79 %".** Arm S is 77.3 % in failures. Write "77–79 %".

**π0.5 wording**
4. **§2.2, "81.9 % in this cohort".** The number is right, but it is a selection effect: the unselected good-GPU
   episodes succeed in 88.8 % (382/430) and 96.6 % (737/763). Add that.
5. **§2.2, "barely visible (… 60.2)".** 60.2 is 10 points above chance. Write "weakly visible (60.2, against 65–73
   for the other VLAs)".
6. **§2.3(b) caption.** Extend the lookup pairs to "72.2 / 74.3 / 71.5" and "73.8 / 76.2 / 70.5".
7. **§2.4(e), "what a target allows is set by the target".** This holds among the VLAs only, and not for Light-WAM
   as target. Restrict it to the VLAs and name the π0-probe exception.

**Section 3**
8. **Intro.** "Before the experiment" needs "(for P14, before any analysis of its episodes; the episodes are from
   2026-11-19)".
9. **P3 short form.** Add "(paired interval excluding 0)".
10. **P6 short form.** Add "and at least 1.3 in arm A".
11. **P13 result cell, "0.82 and 0.97".** It mixes windows. Write "0.82 (whole episode; 0.79 early) and 0.97 (early;
    0.93 whole episode)".
12. **Bullets heading.** Write "failed or partly failed predictions" (P13 and P14 are mixed).

**Figures**
13. **Figure 2 caption.** Name the two panels (ActProbe; STAC-Single over 5 folds) and the protocol. The figure
    title's "mean over 15 runs" is wrong for STAC-Single.
14. **Figure 3 caption.** Name the three detectors (circles, squares, triangles).
15. **Figure 4 caption.** Mention the episode-count column and the 1-s bins with at least 5 episodes; say that
    arm A therefore shows no failure curve.
16. **Figure 5 caption.** Explain filled (early window) and open (before the median success length) markers.
17. **Figure 6 caption.** Mention the right panel (label-free target normalisation).
18. **Committed figures (0990835).** They contain partial arm-B data (180 of 500, labelled partial), although
    JOURNAL 00:49 says the arm-B outputs were left uncommitted. Say so, or re-render without arm B.

**STATUS**
19. **STATUS "Now" transfer ranges (62-74 / 38-47 / 62-64).** These are stale; the report now gives 58–74 /
    36.5–47.0 / 58–64.

**Not checkable.** None. One part was not inspected: analyses of the π0.5 data inside the earlier run (2026-11-17),
which bear on P14's "no result seen" claim. That run's analysis outputs are outside this run directory.

## Second pass, part B (part 1: lines changed f208a4b..8e8d4f5; written 2026-11-21 04:08 CST)

**Scope.** `git diff f208a4b 8e8d4f5 -- REPORT.md predictions.tsv`. Out of scope: the Cosmos3-Edge cells,
sections 0, 4 and 5, `rounds/02/REPORT.md`, and the known partial arm-B series in the figures.

**Rows.** `pass` = 2B in `round-02.csv`, ids P2B-*. Sources:
- H1: the complete π0.5 set, checked independently of its builder, and all in-domain and signal numbers
  (`scripts/audit_r02c_h1_*`);
- H2: the shipped π0 detector on the complete set and the transfer matrix (`scripts/audit_r02c_h2*`);
- H3: section 3, P15, P16 and the figures (`scripts/audit_r02c_h3_*`);
- H0: the remaining pass-2A corrections (`scripts/audit_r02c_own.py`);
- merged by `scripts/audit_r02c_merge.py`.

Every process ran one thread at a time.

| status | n |
|---|---|
| match | 142 |
| imprecise | 7 |
| wrong | 2 |
| unsupported | 1 |
| not-checkable | 2 |
| **total** | **154** |

**The complete π0.5 set holds up**, checked against the earlier run's original files without using the builder:
- **Keys:** 1,500 distinct keys equal the campaign-6 plan, one record per key, 150 per task and 500 per seed.
- **GPU and errors:** every record is gpu "1" with no error, and no record from GPU 0 enters.
- **Labels:** equal to the source records; 141 failures.
- **Composition:** 430 original episodes + 167 earlier re-runs + 903 later re-runs.
- **No outcome-dependent choice:** every GPU-0 key has exactly one good-GPU re-run.
- **Independent copy:** the earlier run's rebuilt `campaign6_valid` holds the identical record for all 1,500 keys.

**Recomputed with our own code; all match:**
- every protocol-B, label-free, unseen and protocol-A π0.5 cell;
- the shipped-detector cells and the transfer-matrix π0.5 row and column;
- the 16 old matrix cells, which are unchanged;
- signals, ablation, earliness, disagreement, motion correlation and gripper share.

**P15 judged on its registered wording:** parts (a)–(d) hold and the success range fails, so "mixed" is correct.
But see item 3 below.

**P16 registration:** at 363 episodes there were 20 failures, with the stated per-task counts. No seed-1 rollout
existed when it was registered.

### Wrong

1. **REPORT §2.2 bullet 1 and the §2.3(c) protocol-A paragraph, "46 failures in that cohort, about 7 per test
   split" (P2B-H1-013).**
   - *What is wrong:* each of the three protocol-A test splits has 91 episodes with 14 failures. Each validation
     split has 3 failures, and those 3 set the threshold.
   - *Should say:* "46 failures in that cohort, 14 in each test split and 3 in each validation split, so the
     estimate is noisy".
   - *Source:* `results/an/pi05_full/folds_A.csv`.
2. **REPORT §2.2, the superseded-subset paragraph: "its AUROCs were within one point of the complete set's"
   (P2B-H1-065).**
   - *What is wrong:* this is true only for the four AUROCs quoted. Pooled STAC-Single moved 67.7 → 63.8, the pure
     timer 70.8 → 64.5, the shipped detector's same-task value 56.6 → 52.8, and ActProbe earliness 70.4 → 82.3 %.
   - *Should say:* "its ActProbe, lookup-table and same-task AUROCs were within one point of the complete set's
     (…); its pooled STAC-Single and timer AUROCs were 4–6 points higher (67.7 / 70.8 against 63.8 / 64.5) and the
     shipped detector's same-task value 3.8 higher (56.6 against 52.8)".

### Unsupported

3. **predictions.tsv P15 success range and part (d), and REPORT §3 ("Predicted before the data"; "for P14 and P15
   before any analysis") (P2B-H3-003).**
   - *What is wrong:* P15 was committed at 01:04:11 (4d55df4). By the records' `t_end` (re-counted by the
     auditor), 1,364 of the 1,500 episodes had already finished at that time, holding 136 of the 141 failures. So
     the registered "75–135 failures" was already exceeded, and the hardest-task share (72 % of the recorded
     failures) was knowable.
   - *Should say:* in the §3 intro, "for P15 the outcomes of 1,364 of the 1,500 episodes (136 of the 141 failures)
     were already on disk, so its success-rate and hardest-task parts are not blind and are not counted as tests";
     and in the P15 verdict, "success range and (d): not blind". Parts (a)–(c) are blind with respect to any
     analysis: the first complete-set output was written at 03:11.

### Imprecise

4. **§1.3 and §2.2, "167 re-runs from its GPU check".** 166 come from `campaign6_gpucheck` and 1 from
   `campaign6_rerun_b1`. Write "167 earlier re-runs (166 from its GPU check, 1 single re-run)".
5. **§2.4(c), "barely above chance (52.8 ± 0.6 …)".** The ± is the spread over the three checkpoints. A group
   bootstrap gives [46.7, 58.7] for the mean, so "above chance" is not established. Write "indistinguishable from
   chance (52.8 ± 0.6 over the three checkpoints; 95 % group-bootstrap interval [46.7, 58.7]; 55.5 after
   re-normalisation)".
6. **predictions.tsv P15 result (c), "(76.2 / 77.0 pooled)" next to the label-free window.** With the label-free
   window ActProbe is 74.8 against 77.0. Write "(pooled 74.8 against 77.0; 76.2 against 77.0 with the paper's
   window)".
7. **§3 P16 row.** The short form drops two registered conditions: "at least twice the seed-1 failure rate of the
   scenes that succeeded in seed 0", and "the three hardest tasks of seed 0 hold at least 50 % of the seed-1
   failures". Add both.
8. **`figures/F3_f1_tdet.png`.** The caption is right, but the PNG's own title still says "mean over 15 runs" for
   the STAC-Single panel, which is over 5 folds.
9. **§2.2 protocol-A caption, "realised 342 / 68 / 90 episodes".** This is π0 only; the five rows range over
   340–342 / 65–69 / 90–94. Write "realised 340–342 / 65–69 / 90–94 episodes (π0: 342 / 68 / 90)".
10. **§2.2, "+1.3 [−1.1, +3.6]".** The source added in pass 1 (`results/an/pi0_released/bootstrap.csv`;
    indicative, the three runs share episodes) was dropped in the rewrite. Restore it.

**Boundary notes (counted as match).**
- §2.3(b), re-normalised pooled 72.5 ± 0.9: the pipeline's exact value is 72.5497; our own normalisation gives
  72.5507.
- §2.4(e), π0 → π0.5 58.4 ± 4.2 depends on the 1e-6 tie rule (58.5 with grid rounding).
- "Within about three points" in §2.4(e) is now loose: every non-π0 probe is within 1.6 points.

### Not checkable

- STATUS.md's transfer ranges (pass-2A O-029): STATUS is outside this diff scope.
- The figures' partial arm-B series: deferred by the lead.

## Second pass, part B2 (lines changed 8e8d4f5..3c870d6; written 2026-11-21 06:30 CST)

**Scope.** `git diff 8e8d4f5 3c870d6 -- REPORT.md predictions.tsv`. Out of scope: arm A's remaining cells
([pending]) and `rounds/02/REPORT.md`.

**Rows.** `pass` = 2B2, ids P2B2-*. Sources:
- J1: the arm-B set, the paired comparison and the in-domain metrics (`scripts/audit_r02d_j1.py`);
- J2: the shipped detector and the transfer matrix on arm B, and the figures (`scripts/audit_r02d_j2*`);
- J3: section 0, section 3 with P3–P8 and P16, and sections 4 and 5 (`scripts/audit_r02d_j3_*`);
- K0: the part-1 corrections (`scripts/audit_r02d_own.py`);
- merged by `scripts/audit_r02d_merge.py`.

Everything ran one thread at a time, and only arm A's 200 analysed keys were used.

| status | n |
|---|---|
| match | 171 |
| imprecise | 11 |
| wrong | 0 |
| unsupported | 1 |
| not-checkable | 2 |
| **total** | **185** |

**What holds.**
- **Arm-B set:** 500 keys equal to the plan, one record each, seed 0, no error record; labels equal the records;
  32 failures with the stated per-task counts. The three feature sets match the records.
- **Paired comparison:** 186 / 12 / 2 / 0 on the 200 common keys; +5.0 [+1.5, +8.5] reproduced with our own paired
  bootstrap.
- **Folds:** protocol B keeps scenes together; test failures per seen fold are 9 / 4 / 12 / 2 / 5. Protocol A has
  13 test failures and only 1 validation failure per split.
- **Metrics recomputed with our own code:** every protocol-B, label-free, protocol-A, earliness, signal, ablation,
  disagreement, motion and gripper value for arm B.
- **Shipped detector:** all cells, with the three bundled checkpoints run by us.
- **Transfer matrix:** all arm-B cells (five recomputed); the old 25 cells are unchanged; every range in the
  paragraph holds.
- **Figures:** the arm-B series equal `figures/*.csv` and our numbers; no "partial" label remains for arm B, and
  arm A is still labelled partial.
- **Section 0:** every range and table cell matches its members.
- **Section 3:** P3–P8 and P16 are judged correctly on their registered wording.
- **Part-1 corrections:** all applied correctly. Item 10 of part 1 is withdrawn: the source for "+1.3 [−1.1,
  +3.6]" is on the next line, REPORT.md l.221. Our grep had shown only l.220.

### Unsupported

1. **§0, "Answer: yes where it can be applied at all" (P2B2-J3-002).**
   - *What is wrong:* on arm B the only established gain is over the lookup table, and only with the paper's
     label-using window: +13.3 [+2.9, +23.8].
   - Label-free it is +8.6 [−1.5, +18.6]. Same-task against STAC-Single it is +0.3 [−6.6, +6.9]. An
     instruction-and-clock-only probe reaches 78.6 against 79.0.
   - *Should say:* "Answer: about as well as on a VLA where it can be applied at all — a pooled AUROC like a VLA's,
     but no established gain over a per-task lookup table (label-free window) or over the training-free
     STAC-Single among same-task rollouts; the limits that showed up are not about world models".

### Imprecise

2. **§0 item 2, "79.0 (VLAs: 76–84)".** Add "(an instruction-and-clock-only probe: 78.6)".
3. **§0 item 3, "repairs it on Cosmos3-Edge (64.9)".** 64.9 stays below STAC-Single on the same episodes (67.3).
   Write "raises it to 64.9 on Cosmos3-Edge (STAC-Single: 67.3) and repairs it on SmolVLA (71.7)".
4. **§0 table caption, "cross-validated".** The shipped-detector rows are not cross-validated. Add
   "shipped-detector rows: all episodes of the target, window over all episodes (section 2.3b)".
5. **§2.3 re-planned bullet, "median of 12.5 s".** Over all 468 successes the median is 12.3 s; 12.5 s is the mean
   of the per-fold medians. Write "12.3 s".
6. **§2.4(a), "sampling video and actions jointly changes neither the direction nor the strength".** This is a
   causal claim, but there is no run without video sampling. Write "a policy that samples video and actions jointly
   shows a consistency signal of the same direction and of a strength within the VLAs' range (ratio 1.56, same-task
   67.3; VLAs 1.11–2.40, 59.9–72.6)".
7. **§2.4(c), "does carry the signal once re-normalised (same-task 64.9 ± 1.1)".** The ± is the spread over the
   three checkpoints. Add "95 % interval over (task, initial state) groups [52.8, 76.1], computed by the audit", as
   in the π0.5 sentence.
8. **§2.4(e), "sits with the VLAs in this matrix, in both directions".** This holds in sign and for arm B as a
   source. As a target, the VLA probes reach 60–64, which is 6–11 points below its own 70.2 (32 failures). Write
   "… in both directions in sign (no reversal as on Light-WAM): probes trained on any VLA reach 60–64 on it, 6–11
   points below its own 70.2 (32 failures), and a probe trained on its 500 rollouts reaches 58–70 on the four VLA
   sets, within four points of each target's own value".
9. **`F8_transfer_matrix.png` title, "no models yet: Cosmos3-Edge B, two seeds".** This sits above a populated
   arm-B row. Drop the clause, or write "second noise seed of Cosmos3-Edge B not run".
10. **§3 bullet "P5, P7, P8", "failures are spread over the tasks so that the table knows little".** This
    contradicts P4: three tasks hold 65.6 % of the failures. The table is weak because every per-task failure rate
    is low (at most 22 %). Write "partly because this policy's per-task failure rates are all low (at most 22 %), so
    the table knows little, partly through the window effect (timer 76.4 → 56.5)".
11. **predictions.tsv P16 reasoning, "per-block spread of 0–5".** The complete blocks of 50 hold 2–5 failures; the
    0 is the incomplete last block. Write "2–5 per complete block of 50 episodes".
12. **§5 item 2, "from roughly ±13 to ±9".** That assumes independent seeds; a second seed on the same scenes is
    correlated with the first. Write "from roughly ±13 to at best about ±9 points (less if failures repeat by
    scene)".

**Boundary notes (counted as match).**
- π0 → arm B std is 4.2436 in the pipeline and 4.251 by our tie rule.
- §5 item 3, "about 1,200 further episodes": our arithmetic gives about 1,300.
- Without the gripper dimension, arm B's early TCE ratio is 1.03, but its same-task AUROC stays at 71.9. "Looks like
  a VLA" therefore holds on the AUROC, not on the ratio.

### Not checkable

- §5 item 1, "9–12 GPU hours for 24 tasks × 50 trials": the experimenter's estimate; it needs a run.
- The F3 STAC-Single panel title: known and fixed in 2ece2f4; not counted.

## Second pass, part B3 (lines changed 3c870d6..112b1b8, and rounds/02/REPORT.md as a whole; written 2026-11-21 11:10 CST)

**Rows.** `pass` = 2B3, ids P2B3-*. Sources:
- L1: arm A's complete set, P3, P4 and the process split (`scripts/audit_r02e_l1_*`);
- L2: P17 (arm B's 15 models, STAC-Single and the three bundled checkpoints applied to arm A by us), P19 and the
  addenda (`scripts/audit_r02e_l2*`);
- L3: P18, with r re-implemented on the env6 features, and the related-work sentences (`scripts/audit_r02e_l3_*`);
- M0: the part-2 corrections and rounds/02/REPORT.md (`scripts/audit_r02e_own.py`);
- merged by `scripts/audit_r02e_merge.py`.

Round 3's data (`data/c3_campA_nas16_mon8_s1`) was not read.

| status | n |
|---|---|
| match | 113 |
| imprecise | 13 |
| wrong | 1 |
| unsupported | 0 |
| not-checkable | 8 |
| **total** | **135** |

**What holds.**
- **Arm-A set:** 500 keys equal to the plan, seed 0, no error record; labels equal the records; 14 failures with the
  stated per-task counts. Two processes: 200 keys (inits 0–19) on 11-20 and 300 keys (inits 20–49) on 11-21.
- **No detection metric for arm A:** no AUROC or F1 is printed for it anywhere in REPORT.md, and the figure CSVs
  say "n/a (14 failures)".
- **P3:** 456 / 30 / 12 / 2, +3.6, exact McNemar p = 0.0079; our interval is [+1.2, +6.0] against the report's
  [+1.2, +6.2] (Monte-Carlo noise).
- **P4:** 64.3 % (arm A) and 65.6 % (arm B).
- **§2.5 process split:** Fisher p = 0.054 for arm A (2/200 against 12/300) and 0.85 for arm B (12/200 against
  20/300).
- **P17:** every number (1.03 / 1.09 / 1.00, 19.6 ± 7.4 %, 40.3 ± 12.5 %, STAC 15.6 / 72.8 %, 13 of 14, step 112,
  26 % / 9 of 14, 78 % / 14 of 14) re-derives from our own application of the models.
- **P18:** the table, the ratios 0.96 / 0.77, "two thirds of the way back to chance" (0.685) and "costs 10.6
  points" all re-derive.
- **Verdicts:** P3, P4, P17 and P18 follow their registered wording.
- **Part-2 corrections:** all applied correctly. The F8 title is fixed; P16 was corrected by a dated note, not by
  rewriting the registered text.
- **rounds/02/REPORT.md:**
  - the arms table and its launch commits;
  - findings 2–8;
  - the classification of P1–P19, which equals predictions.tsv;
  - the audit table, which equals this file;
  - the rule and decision timestamps;
  - GPU wall time from the episode records: 8.12 / 8.59 / 1.62 / 2.38 h;
  - disk 49G at 11:06, the git state, and the running session.

### Wrong

1. **rounds/02/REPORT.md §4.7, "the subset's AUROCs had been within one point of the complete set's".**
   - *What is wrong:* this repeats the sentence corrected in REPORT.md after pass 2B part 1. Only the ActProbe,
     lookup-table and same-task AUROCs were within one point; pooled STAC-Single and the timer were 4–6 points
     higher, and the shipped detector's same-task value 3.8 higher.
   - *Should say:* "its ActProbe, lookup-table and same-task AUROCs had been within one point of the complete set's
     (pooled STAC-Single and timer 4–6 points higher)".

### Imprecise

2. **REPORT §0 item 1, §2.3 l.374 and rounds/02 finding 1, "arm B's detectors flag 13 of the 14 failures".**
   "Flag" means a majority of the 15 models: 13 failures are alarmed by 14–15 models, the fourteenth by 1. Write
   "flag 13 of the 14 failures (each by at least 14 of the 15 models; the fourteenth by one model)".
3. **REPORT §2.3 l.378, the shipped detector "flags 9 of the 14 failures".** Write "(by at least two of its three
   checkpoints; 8–10 per checkpoint)".
4. **P17 part (a) is not blind.**
   - At registration (07:03) the committed `results/an/c3A_env7/signals.csv` held arm A's success statistics on
     198 successes. They show ratios 0.96–1.00, all inside the registered ranges, and the registration says those
     tables had been seen.
   - Parts (b) and (c) are blind: the transfer was first written at 10:47.
   - Add to the P17 verdict and the §3 row: "(a) is not blind: arm A's success statistics on 198 of its 486
     successes (ratios 0.96–1.00) were on disk and had been seen; only (b) and (c) are blind tests".
   - rounds/02 §3 lists P17 under "hold" without this caveat.
5. **predictions.tsv P5 result.** It still says "'another seed first' was not applied" next to the addendum "another
   seed (launched 11:00)". Date the first statement: "at 06:18: not applied; final: 14 failures in 500, another
   seed launched 11:00 (P19)".
6. **REPORT §2.4(g), "and no further: r is still lower in its failures (ratio 0.96 in the early window …)".** Same-task
   43.2 [34.3, 52.4] does not exclude chance. Write "in the early window r no longer separates Light-WAM's failures
   in either direction (43.2 [34.3, 52.4]; ratio 0.96); over the whole episode it is still lower in failures (ratio
   0.77)".
7. **REPORT §3 P18 row and the P18 verdict "stays below chance"; also rounds/02 finding 9 and §6 "still below
   chance".** Write "below the predicted 45–65 (43.2 [34.3, 52.4]; chance not excluded)".
8. **REPORT §2.4(g), "no single training-free consistency score … above chance … on all five policies; the trained
   probe is"; and rounds/02 finding 9.** This holds in the early window only: at the half-episode window cumulative
   r separates on all five sets, as does a pure clock. The five sets are four policies. Write "In the early window
   there is no single training-free consistency score that is above chance among same-task rollouts on all five
   sets (four policies); the trained probe is (68.1 [56.6, 79.1] on Light-WAM)".
9. **rounds/02 §1 table, "69.6 % (70.8 % in the earlier run)".** 70.8 % is the earlier run's noise-seed-0 cohort; all
   3,000 episodes give 68.1 %. Add "seed-0 cohort".
10. **rounds/02 finding 5, "Nowhere is ActProbe established above STAC-Single among same-task rollouts".** On
    Light-WAM it is (+31.7 [+14.0, +49.5]). Write "On no VLA, nor on Cosmos3-Edge, …; on Light-WAM it is, because
    STAC-Single is reversed there".
11. **rounds/02 §4.7, "430 originals + 166 re-runs".** There is also 1 single re-run (597 = 430 + 166 + 1).
12. **rounds/02 §5, "All … items … are corrected".** One item of pass 2B part 1 (item 10) was withdrawn by the
    auditor. Say so.

**Boundary note (counted as match).** rounds/02 §7, "about 22 h": arms L and S ran concurrently on the GPU, so it was
occupied about 20.7 h. "About 22 GPU-hours of rollouts, partly concurrent" would be exact.

### Not checkable

- **The five related-work sentences** (arXiv:2606.10229, 2606.21386, 2609.11445, 2606.23085, 2610.09134): no web
  access here. None contradicts the repository, and none attributes more than abstract-level statements. In §5
  item 4, "neither needs overlapping chunks" is the author's inference; mark it "(our reading)".
- **P18's floor rule, "fixed before any AUROC".** It is applied as written, but it is not in the registration. Its
  journal line (09:11) was committed only at 09:21, after the results were written at 09:13. The conclusions do not
  depend on the floor.
- **"1.03 / 1.09 / 1.00" in L1's scope:** covered by L2 (match).
- **P19's registration against its first episode, and the 11:00 launch:** these would need round-3 data, which was
  not read.

## State of the round-2 audit (written 2026-11-21 11:10 CST)

| Pass | Scope | Items | Match | Rounding | Imprecise | Wrong | Unsupported | Not checkable |
|---|---|---|---|---|---|---|---|---|
| 1 | draft 9322ee6 | 355 | 321 | 1 | 27 | 2 | 2 | 2 |
| 2A | 9322ee6..f208a4b | 163 | 139 | 0 | 20 | 2 | 2 | 0 |
| 2B part 1 | f208a4b..8e8d4f5 | 154 | 142 | 0 | 7 | 2 | 1 | 2 |
| 2B part 2 | 8e8d4f5..3c870d6 | 185 | 171 | 0 | 11 | 0 | 1 | 2 |
| 2B part 3 | 3c870d6..112b1b8 + rounds/02/REPORT.md | 135 | 113 | 0 | 13 | 1 | 0 | 8 |
| **total** | | **992** | **886** | **1** | **78** | **7** | **6** | **14** |

Auditor errors: one. Pass 2B part 1, item 10 (a dropped source) was withdrawn in part 2; the source was on the next
line. Every other wrong, unsupported and imprecise item of passes 1 to 2B part 2 was checked again in the following
pass and found applied, except the §4.7 sentence of rounds/02/REPORT.md (item 1 above), which re-states a
corrected claim.
