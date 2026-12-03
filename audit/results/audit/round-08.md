# Number audit of round 8 (R1 rehearsal on locked scenes, R6 / Q49, Q50 / Q50b, campaign-10 preparation)

[exp-Audit8], 2026-11-21 05:48 (CST). I produced none of the audited numbers. One row per audited statement in `results/audit/round-08.csv`. The columns are those of `round-07b.csv`, with `part` = the text file audited. The status vocabulary is the same: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous`, `no-source`, `not-checked`.
- `level` 1 = looked up in the result file.
- `level` 2 = recomputed with my own code.

A row may bundle the numbers of one table row or one sentence. Accepted-by-reference rows cite the round-07 / round-07b row id. I ran no evaluation entry point and did not re-run `q49_run.py` / `q50_run.py`.

**Ground truth.**
- R1: `results/method_own/eval_rim/RESULT.json`. Its md5 76b816f2c33c56eecf07ad6e6fdaab8a is verified and equals the committed copy (f066b30). The source data are `scores/*.npz` and `episodes.tsv`; the md5 of all 30 uncommitted files equals the manifest in `r1_report.md`.
- Q49: `scratch/q49/jobs/*.json`, 120 files.
- Q50 / Q50b: `scratch/q50/jobs/*.pkl`, 630 files.
- `r1_report.md`, `eval_rim.md` and the agents' `.md` reports were not used as sources. The one exception is the Q50 cell counts, quoted from `q50_task_standardised.md` at level 1.

**Scripts** (CPU only, one thread, nice 15, `env/bin/python`), all in `scripts/`:
- `audit8_flatdump.py`: flat dumps of the result JSONs.
- `audit8_r1_table.py`: level-1 R1 table → `scratch/audit8/r1_l1_table.tsv`.
- `audit8_r1_l2.py`: own same-task AUROC and task bootstrap from the saved scores → `scratch/audit8/r1_l2.tsv`, `r1_l2_boot.tsv`.
- `audit8_q49_l2.py`: → `scratch/audit8/q49_l2.tsv`.
- `audit8_q50_l2.py`: → `scratch/audit8/q50_l2.tsv`.
- `audit8_methodchecks.py`: → `scratch/audit8/methodchecks.txt`.
- `audit8_predhist.py`: prediction-column history → `scratch/audit8/predhist.txt`.
- `audit8_c10count.py`: campaign-10 plan and mixed scenes → `scratch/audit8/c10count.txt`.
- `audit8_build.py`: CSV assembly.
- `scratch/audit8/obs.py`: numbers for the observations in §6.

## 1. Totals

| part | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| rounds/08/REPORT.md | 127 | 108 | 1 | 3 | 12 | 0 | 3 |
| REPORT.md §0 | 16 | 10 | 0 | 0 | 5 | 0 | 1 |
| paper/M/draft.md (update, abstract end, 4b, §5 first bullet) | 9 | 6 | 1 | 0 | 2 | 0 | 0 |
| STATUS.md (current state block) | 20 | 10 | 2 | 0 | 3 | 0 | 5 |
| predictions.tsv (Q46, Q49, Q50, Q50b; DR-A1/Q48, DR-B1/Q51) | 18 | 15 | 2 | 0 | 1 | 0 | 0 |
| results.tsv (4 rows) | 9 | 4 | 1 | 0 | 4 | 0 | 0 |
| rounds/09/REPORT.md §0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| method checks (i)-(vi) | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| **all** | **206** | **160** | **7** | **3** | **27** | **0** | **9** |

75 rows are level 2.

**In one line:** every number of R1, Q49 and Q50 / Q50b that I recomputed equals its result file.
- **R1:** 624 same-task AUROC quantities (26 rows × q 0 / .25 × RIM, four references, seed means and differences), max |own − file| = 0.0.
- **Q49:** means, min and max over 20 draws, max |diff| 2.1e-14.
- **Q50 / Q50b:** every quoted mean, range, count and per-setting value.
- **Task-level intervals** agree within the Monte-Carlo error (§3).

The non-matches are of four kinds:
- one wrong summary clause, repeated in five places: "every detector loses 7 to 9 points";
- two stale STATUS lines;
- three last-digit roundings;
- 27 wordings that claim more than the intervals support, or that mix row sets.

## 2. Every non-match

### wrong

| id | file:line | as written | derived, from where |
|---|---|---|---|
| A8-048 | rounds/08/REPORT.md:195-196 | "every detector loses 7 to 9 points of frontier level on unseen tasks" | k = 10, unseen, standardised − control (− registered): all_gbt −8.1 (−8.6), ActProbe −8.2 (−9.2), **STAC-Single −6.3 (−6.8), SAFE-LSTM −3.2 (−3.8)** (`scratch/q49/jobs`, own aggregation = q49_recalibration.json). Holds for ours and ActProbe only |
| A8-140 | paper/M/draft.md:128-129 | "it costs every detector 7 to 9 points of frontier level" | as A8-048 |
| A8-171 | predictions.tsv Q49 outcome | "every detector loses 7 to 9 points (ActProbe 48.9 -> 40.7, STAC-Single 55.0 -> 48.7), SAFE-LSTM 3" | its own example is a loss of 6.3 (55.0 → 48.7) |
| A8-172 | predictions.tsv Q49 verdict | "costs every detector 7-9 points on unseen tasks" | as A8-048. The verdict words (a) holds, (b)–(e) fail are correct |
| A8-183 | results.tsv q49 key_metric | "every detector loses 7-9 points of frontier level on unseen tasks" | as A8-048 |
| A8-150 | STATUS.md:27 | "Campaign 10 (3,200 episodes) in CPU preparation" | prepared plan (d0cd9df, 05:21): 2,696 episodes (2,616 continuations + 80 replays; my own count of `campaign10/plan.jsonl`). The block was edited after 05:23 (L54), so this is stale. rounds/08 §8.1, rounds/09 and paper M say 2,696 |
| A8-153 | STATUS.md:32-34 | "evaluation R1 (rehearsal on locked scenes, Q46) waits for campaign 8" | R1 ran 04:33:40–04:34:43 (RESULT.json meta; campaign 8 complete at 04:02:20). The same block (L19) reports R1's result |

### off-by-one-last-digit

| id | file:line | as written | derived |
|---|---|---|---|
| A8-073 | rounds/08/REPORT.md:274 (exact, m = 4, charged) | −1,046 | `rows.rim_exact_m4_all_gbt.fr_charged_vs_actprobe.primary` = −1045.49 → −1,045. The text rounded r1_report's rendered −1045.5 a second time |
| A8-085 | rounds/08/REPORT.md:280 (10 mm, charged) | −272 | `rim_disp_10mm_valid_all_gbt` −271.49 → −271 (same double rounding of −271.5) |
| A8-030 | rounds/08/REPORT.md:117 (also Q48 planned_analysis; paper/B/draft.md:604) | "52.3 → 60.7 from 5 to 40 scenes per task" | `results/pre_curve/summary.md`, rebuilt from valid data 2026-11-20 11:22, Curve N, M3+plan: 52.4 / 54.5 / 57.2 / 58.9 / 60.7. 52.3 is the pre-re-run value (`results_before_gpu0_rerun/pre_curve`). The last doubling is +3.5, which is beyond "two to three per doubling" |

### ambiguous (what the numbers support)

| id | file:line | as written | what the numbers support |
|---|---|---|---|
| A8-098 | rounds/08/REPORT.md:260-262 (§7 conclusion) | "at 3 mm one rehearsal adds nothing, three add about three points, and in no condition is there a decision-value gain over ActProbe's alarm, even when the rehearsals cost nothing" | 3 mm m = 1 vs ActProbe: −1.5 [−5.8, +5.6] (primary) and +1.2 [−3.4, +5.4], so no gain is shown, but neither is "nothing". Three rehearsals: +2.5 / +2.2 over m = 1 on the same episodes; only +0.6 over the training-free score for the primary row. Free frontier vs ActProbe: −17.3 to +3.9, every interval includes 0, upper ends up to +13.6. Against the seed mean of ActProbe it is +2 to +9 for the exact rows (§6). The Limits bullet itself says "no gain" is not established |
| A8-112, A8-129, A8-137, A8-131 | rounds/08:372-374; REPORT.md:80-81, :94-95; paper/M:42 | "no decision-value gain (even for free)", "does not move the decision frontier" | same as A8-098 |
| A8-189 | results.tsv rim_locked_scenes_R1 description | "one rehearsal adds nothing and three add 3 points; no decision-value gain" | same as A8-098 |
| A8-097 | rounds/08:299-300 | "exact m = 1: +10.5 inside a scoring fold, +12.3 across folds" | these are the STAC-evidence row (+10.53 / +12.25). The table's "exact, m = 1 (primary)" row is all_gbt: +9.15 / +10.50 |
| A8-099 | rounds/08:302-307 | "that ceiling is +1 to +3 points of same-task AUROC and nothing in decision value" | STAC-evidence 3 mm rows +1.3 / +2.4 / +3.4 (m = 1/2/3); primary rows −1.4 / +0.2 / +0.6 |
| A8-100 | rounds/08:312-313 | "Twelve directions tried to read more from a run than the training-free score reads, and none did" | Not all twelve are run-time readers (D4 rules, D6 cross-setting, D12 rehearsal, D13 prior). On ActProbe's released data the stack is ahead of the training-free score in three of five settings (OpenVLA +22.0; A7-306; paper/M §1 item 2). The sentence holds for own rollouts |
| A8-028 | rounds/08:112-114 | "no learned detector is above the training-free score ... (ours +0.5, ...)" | its own first number is above (unresolved, [−1.1, +2.6]). This is A7b-009 again; other texts now say "resolved above" |
| A8-064 | rounds/08:248-252 | "a learned probe's alarm is worth 3 to 8 points less decision value than a monitor built on the training-free score ... the one decision-value advantage that shows up everywhere" | 3.0–7.9 holds for our stack (registered +7.3 / +3.0, standardised +7.9 / +4.4). The training-free score alone is +1.2 on the released data (registered; control +0.6). Released per setting (registered): π0 +1.2, OpenVLA +0.8, GR00T −0.1, π0.5-S +5.8, π0.5-L +7.4. The released-data interval includes 0 |
| A8-113, A8-136 | rounds/08:374-376; paper/M:40-41 (abstract) | "3 to 8 points ... on both benchmarks" | points hold; resolved on own rollouts only (released [−0.6, +7.5]; standardised, interval includes 0 in 10 of 20 draws). The two benchmarks also use different ActProbe aggregations (§6, observation 1) |
| A8-065, A8-114 | rounds/08:254-256; :376 | "In none of these comparisons / In no comparison of this round is our learned evidence above the training-free score" | true for the standardised and the rehearsal comparisons. But the registered seen-task decision comparisons re-quoted in §6.1 / §6.3 are resolved above: all_gbt − STAC +3.0 [+1.7, +4.6]; stack − STAC +3.1 [+0.5, +6.1] |
| A8-115 | rounds/08:377-378 | "D9 and D15 not attempted" | round-7 §6 table: "D9, D14, D15 – one variant / not attempted"; paper/M §4 lists progress templates (D9) as tried. The 12 / 11 counts hold |
| A8-117, A8-132 | rounds/08:400-401; REPORT.md:95-100 | "best or level everywhere / on every metric and protocol of three benchmarks, margins of 1 to 8 points"; "SAFE [loses] among same-task rollouts" | "level" covers point estimates below a baseline: SAFE same-task seen −2.3 on SAFE's own benchmark; (P) decision seen −1.3 [−4.6, +3.6]; own decision seen −0.5; own pooled without prior −0.4; inside a scene −0.7. SAFE loses same-task only on our rollouts (+8.5 [+3.7, +13.2]), not on its own benchmark (−2.3 / +6.3, unresolved; A7-311) |
| A8-119 | REPORT.md:38-40 | "no advantage among same-task rollouts once the signals are well defined" | +6.3 [+3.2, +9.9] over ActProbe (CV, released data; next bullet). The claim holds against the training-free score |
| A8-126 | REPORT.md:67-70 | "Twelve directions ..., ten of them with a serious attempt" | round-7 state. After R1 it is eleven, as L101 of the same section says |
| A8-147 | STATUS.md:21 | "charged −264 to −1,053" | mixes row sets. All rows: −249 to −1,053 (what REPORT.md, paper M and results.tsv say). §7 table rows: −264 to −1,045. −1,053 is the exact m = 4 STAC-evidence row, which is not in the table |
| A8-143 | STATUS.md:3, :5 | "Updated 04:42", "Current state (01:31)" | the block reports an event of 05:23 |
| A8-160 | STATUS.md:49-52 | "[exp-R1]: the one evaluation ..." listed as ongoing | finished 04:34 |
| A8-166 | predictions.tsv Q46 outcome | "free frontier against the ActProbe alarm at or below zero in every row except exact m = 4 with all_gbt" | the auxiliary row rim_disp_3mm_m1_on_m3set_all_gbt is +0.09. True for the table rows |
| A8-187 | results.tsv q50 description | "on unseen tasks the advantage replicates in sign and size" | sign yes. Size: released +4.4 vs own +7.9 (registered +3.0 vs +7.3), about half |
| A8-184 | results.tsv q49 n_episodes | 6000 | Q49 uses the 4,000 test-fold episodes (frontier / panel). The 2,000 replicates enter only the matched-pair panel, which Q49 does not use (as A7b-077) |
| A8-185 | results.tsv q49 commit | cf79c36 | this is the registration commit; results are in 7235deb. The column mixes registration (q49, q50), run token (R1) and result commits (rim_dev) |

## 3. Level-2 table (own code vs result file vs text)

### R1: same-task still-running AUROC

Source: `eval_rim/scores/`, own code `audit8_r1_l2.py`. My definitions follow `meta.conventions` and `src/method_own/metrics.py`:
- pairs = failure × at-risk success of the same task inside one scoring unit (the seen fold whose probe scored the scene);
- window = running max over calls 0..min(L, ceil(q·limit))−1, with q → 0 = first call and RIM's prior-only score;
- probes' windows tie-snapped at 1e-6 inside the unit;
- ties count 0.5.

Every number of the 26 rows equals RESULT.json exactly (|diff| 0.0, 624 quantities). The table shows the rows the brief named.

| row (evidence) | q = 0 own / file / text | q = .25 own / file / text | − STAC-Single own (text) | − ActProbe ens own (text) |
|---|---|---|---|---|
| exact m = 1 (all_gbt, primary) | 74.665 / 74.665 / 74.7 | 80.643 / 80.643 / 80.6 | +8.354 (+8.4) | +9.151 (+9.2) |
| exact m = 1 (STAC) | 74.665 / = / – | 82.024 / = / – | +9.736 | +10.532 (Q46: +10.5) |
| 1 mm m = 1 (STAC, primary) | 65.080 / = / 65.1 | 79.018 / = / 79.0 | +7.875 (+7.9) | +7.768 (+7.8) |
| 3 mm m = 1 (all_gbt, primary) | 57.491 / = / 57.5 | 69.759 / = / 69.8 | −1.384 (−1.4) | −1.491 (−1.5) |
| 3 mm m = 1 (STAC) | 57.491 / = / 57.5 | 72.411 / = / 72.4 | +1.268 (+1.3) | +1.161 (+1.2) |
| 3 mm m = 3 (all_gbt, primary) | 64.469 / = / 64.5 | 77.511 / = / 77.5 | +0.571 (+0.6) | +3.539 (+3.5) |
| 3 mm m = 3 (STAC) | 64.469 / = / 64.5 | 80.365 / = / 80.4 | +3.425 (+3.4) | +6.393 (+6.4) |
| scene geometry (STAC) | 54.518 / = / 54.5 | 73.676 / = / 73.7 | +1.387 (+1.4) | +2.184 (+2.2) |

References on the same episodes, own = file:
- STAC-Single: 50.000 at q = 0; at q = .25 72.289 (990-episode set), 71.143 (810-episode set), 76.941 (450-episode set).
- ActProbe seed ensemble: 47.877 / 48.259 / 48.716 at q = 0; 71.492 / 71.250 / 73.973 at q = .25.
- Seed means and SAFE-MLP / SAFE-LSTM also equal the file.
- Q46 (c) m = 3 − m = 1 on the same episodes: +2.48 / +2.17, file values.

### R1: task-level bootstrap intervals with my own resampling

- Tasks are resampled with replacement and each task's pair sums are weighted by its multiplicity. The AUROC is a ratio of sums, and differences are paired inside every draw.
- I ran 20 independent runs × 2,000 draws, with my own seeds.
- I allow |z| ≤ 3, where z = (file endpoint − mean of my 20 endpoints) / sd of my endpoints. The file's endpoint comes from a single 2,000-draw run, so it has that sd.

| row − reference | own lower (MC sd) | own upper (MC sd) | file | text | max |z| |
|---|---|---|---|---|---|
| exact m = 1 all_gbt − ActProbe | +6.13 (0.07) | +14.59 (0.28) | [+6.21, +14.51] | [+6.2, +14.5] | 1.17 |
| exact m = 1 all_gbt − STAC | +3.89 (0.10) | +14.21 (0.21) | [+4.10, +14.36] | [+4.1, +14.4] | 2.17 |
| 3 mm m = 1 all_gbt − ActProbe | −6.00 (0.08) | +5.56 (0.25) | [−5.78, +5.58] | [−5.8, +5.6] | 2.88 |
| 3 mm m = 1 all_gbt − STAC | −6.05 (0.09) | +5.84 (0.29) | [−5.91, +5.67] | [−5.9, +5.7] | 1.60 |
| exact m = 1 STAC − ActProbe | +8.40 (0.08) | +13.74 (0.17) | [+8.38, +13.72] | [+8.4, +13.7] | 0.37 |
| 3 mm m = 1 STAC − ActProbe | −3.33 (0.16) | +5.70 (0.14) | [−3.43, +5.36] | [−3.4, +5.4] | 2.50 |
| 3 mm m = 3 all_gbt − ActProbe | −2.78 (0.13) | +14.51 (0.46) | [−2.52, +14.06] | [−2.5, +14.1] | 2.00 |
| 3 mm m = 3 STAC − ActProbe | +1.72 (0.14) | +13.19 (0.31) | [+1.59, +12.73] | [+1.6, +12.7] | 1.49 |
| 1 mm STAC − ActProbe | +1.64 (0.14) | +15.57 (0.19) | [+1.78, +15.50] | [+1.8, +15.5] | 1.04 |
| geometry STAC − STAC | −0.29 (0.07) | +2.88 (0.05) | [−0.37, +2.84] | [−0.4, +2.8] | 1.12 |

All ten intervals agree. The largest deviation is 0.22 points (3 mm all_gbt − ActProbe, lower end, z = 2.88). Because R1 has a single suite (LIBERO-10), the cross-suite coupling issue of round 7 (A7b §5) does not arise. Frontier intervals were not recomputed; they are level 1.

### Q49 and Q50 / Q50b: own aggregation of the per-draw job files

**Q49** (`scratch/q49/jobs/`, own aggregation): every mean, min and max over the 20 draws of the frontier differences, the five levels and ActProbe's fpr, for k = 5 / 10 / 20, seen / unseen, std / control, equals q49_recalibration.json to 2.1e-14. The counts of draws whose interval includes 0 also agree.

At k = 10 (own values; text = file at the printed precision):

| unseen (std / control) | own |
|---|---|
| all_gbt − ActProbe | +7.867 (+2.58 to +12.09), interval incl. 0 in 6/20 / +7.746 |
| STAC − ActProbe | +7.983 (+3.33 to +12.67) / +6.039 |
| all_gbt − STAC | −0.116 (−2.39 to +2.14) / +1.707 |
| ActProbe fpr | 13.94 (10.46–20.88) / 43.79 |
| seen all_gbt − ActProbe | +7.381 (+4.06 to +9.42), incl. 0 in 1/20 / −0.943 |
| seen STAC − ActProbe; all_gbt − STAC | +6.654 (+4.44 to +9.00); +0.727 (−1.00 to +2.57) |
| removed test episodes | unseen 390, seen 1,801 (every draw) |

**Q50 / Q50b** (`scratch/q50/jobs/`, own aggregation, mean of five settings draw-wise):

| quantity | own |
|---|---|
| Q50 unseen k = 10 std | +4.407 (+1.33 to +8.19); positive 20/20; ≥ +2 in 17; interval incl. 0 in 10, excl. 0 in 10; draw 0 [+0.04, +11.61] |
| Q50 unseen control; STAC − ActProbe; stack − STAC | +2.486; +4.279 (control +0.565); +0.128 |
| Q50 per setting (std) | π0 −0.96, OpenVLA +5.45, GR00T +2.68, π0.5-S +7.66, π0.5-L +7.20 |
| Q50 levels control → std | stack 30.62 → 25.67, ActProbe 28.13 → 21.26, STAC 28.70 → 25.54 |
| Q50 k = 5 / 20 | +3.30 / +4.42 |
| Q50b seen k = 5 std | +1.358 (+0.28 to +2.62); positive 20/20; interval excl. 0 in 8/20; draw 0 [−0.65, +4.27] |
| Q50b control; STAC − ActProbe; stack − STAC; (d) | +0.433; +0.857 (−0.04 to +2.04); +0.501 (−0.24 to +1.57); +0.925 (−1.59 to +2.81) |
| Q50b per setting | +0.12, +4.08, +0.72, +1.37, +0.49 (5 of 5 positive) |
| Q50b k = 3 / 10 | +1.69 / +1.77 |
| leave-one-out seen / unseen | +1.453 [+0.89, +6.58] / +8.069 [+4.13, +13.50] |
| GR00T seen as written | −0.37 (control −5.37) |

All of these values equal q50_task_standardised.json / .md and the texts at the printed precision.

## 4. Method checks

| check | result | evidence |
|---|---|---|
| (i) R1 was a single, non-resumed run with the frozen configuration | **holds** | `RUN_STARTED.json`: 04:33:40, token 929ac21 = HEAD. Its guard list says "RUN_STARTED.json absent". `run.log` has one "THE run" line and no resume. `meta.resumed` = false. `git diff ce103d5 929ac21` and `ce103d5 HEAD` are empty for `configs/rim.json` and `src/method_own/rim.py`. rim.json md5 edb12781… = meta. The evaluation code paths (RESUME_PATHS) are unchanged since 929ac21. RESULT.json md5 verified; the 30 uncommitted score files and run.log match the md5 manifest. Note: `e3_eval_rim.py` was rewritten at 04:21 and committed 27 s before the run. That was after the freeze but before any locked number; the self-test used development scenes only and passed 18/18 rows at tolerance 1e-6 |
| (ii) locked episodes, scenes, tasks | **holds** | `episodes.tsv` lists 1,080 episodes, which is exactly every locked LIBERO-10 uid in `cache/e3/protocol/lock.json`; none is in `dev.json`. The evaluated sets have 990 (exact, geometry), 810 (1 / 3 / 10 mm), 630 (3 mm m = 2), 450 (m = 3) and 352 (10 mm subset, 78 scenes) episodes. 180 scenes = 8 development tasks × 10 + 2 unseen tasks × 50. The two unseen-locked tasks (LIVING_ROOM_SCENE2 cream cheese + butter; STUDY_SCENE1 book in the caddy) have no development uid. 90 locked seed-1 episodes (in_E = 0) are in no evaluated set, which the text does not mention |
| (iii) every record R1 used is a GPU-1 record | **holds** | `gpu` = "1" for all 1,080 evaluated records and for every valid replicate of the locked scenes (the exact-twin pool). Campaign 4: the 1 mm and 3 mm records (500 + 500) are GPU 1. At 10 mm, 248 GPU-1 records are used; the 252 GPU-0 records are skipped by `twin_records`. All of these equal `campaign4_valid`, which has 2,500 records, all GPU 1. Campaign 8: 1,000 of 1,000 planned keys GPU 1. The check rests on the jsonl `gpu` field, which is consistent with `launches.txt` (campaign 4 started on GPU 0 and resumed on GPU 1) |
| (iv) Q50b registered before any standardised number | **holds** | Q50b was first committed in c8eb8b1 at 02:48:16. The first file in `scratch/q50/jobs` is from 02:51:28 (run log starts 02:51:16). The only earlier files are the unstandardised reproduction (`repro_jobs`, 02:43) and the feasibility counts. The row's commit column says 0cbe16f, the HEAD at writing; all audited rows use that convention |
| (v) Q49, Q50 committed before their first job files | **holds** | Q49: cf79c36 02:03:50, before the first job at 02:12:53 (`jobs_multithread`) / 02:15:08. Q50: 66126c2 02:37:59, before 02:51:28 |
| (vi) DR-A1 / Q48 and DR-B1 / Q51 committed before any campaign-9 / campaign-10 episode | **holds** | DR-A1 / Q48: 1953e9f 01:34:31. DR-B1 / Q51: e7e9de0 04:41:33. `campaign9` and `campaign10` have no `episodes.jsonl` and no episode file; campaign 9 holds only 40 scene-sampler files. Both have a STOP file (01:52:40 and 05:15:13). The launch and smoke scripts refuse to run without `RERUNS_DONE` |
| prediction columns | **byte-identical** | Q46, DR-R1, DR-A1, Q48, Q49, Q50, Q50b, DR-B1, Q51 have hypothesis, prediction and planned_analysis equal to their first committed version. Only the commit column of Q46 / DR-R1 changed (PENDING → 4d5b252 five seconds later, 2c8d380). The verdict words of Q46, Q49, Q50 and Q50b agree with my mechanical reading of the registered text |

## 5. Not checked, and why

- **STATUS GPU-0 re-run state** (A8-155–157, -161, -162): π0.5 903 / 76 of 1,069 / 9.4 %; π0 "273", 16–20 h, 10.9 GB; 13 GB of GPU 1 free; disk 68.3 / 77 GB; origin follows every commit. These are outside the round-8 sources or are live quantities. A GPU query, a du over NFS or a remote query was not appropriate here. I did verify 1,148 / 17 of 4,182 / 0 of 500 / 23 / 150 / 1,074 and campaign 8 complete at 04:02.
- **Plan estimates** (A8-013, -032): R3's 1,000 episodes, campaign 9's 12 h / 5 GB, campaign 10's 6 h / 2 GB.
- **Historical "no learned baseline has yet been run"** (A8-008), and **"a simplified second version was not better"** (A8-122, no number).
- **R1 frontier and charge values and their intervals:** level 1 only. The rule grid and conformal machinery were not re-implemented.
- **Q49 / Q50 per-draw jobs:** taken as given. I aggregated them myself, but did not recompute a standardisation, by rule.
- **"self-test reproduced all 18 rows exactly":** taken from the self-test log (tolerance 1e-6), not re-run.

## 6. Observations on the evaluations' method

1. **The ActProbe aggregation differs between the benchmarks and decides several signs.**
   - Own-rollout evaluations (round 7, Q49, R1) compare with ActProbe's seed ensemble. The released-data frontier (Q50 C4, m_frontier) compares with the seed mean of three curves.
   - The seed-mean reference is the weaker one by 5–8 points of frontier. In R1 the free frontier vs ensemble / vs seed mean is: exact m = 1 −1.2 / +3.9; exact m = 4 +3.9 / +9.1; 1 mm −5.4 / +2.8; 3 mm m = 3 −1.2 / +4.8.
   - In round 7, on own rollouts unseen: +7.3 (ensemble) vs +11.1 (seed mean).
   - So "no decision-value gain over ActProbe" in R1 rests on the stronger reference (conservative for the method). "3 to 8 points on both benchmarks" pairs an ensemble number (own +7.3) with a seed-mean number (released +3.0), and the latter favours our method. No ensemble frontier exists on the released data.
2. **R1's same-task AUROC is about 40 % made of the two unseen-locked tasks.** They have 50 scenes each against 10 for each development task: 39–40 % of all pairs (exact m = 1: 3,241 of 8,289). They get only the pooled task rate.
   - At 3 mm (all_gbt), RIM − ActProbe is −4.4 on these two tasks and +0.4 on the eight development tasks.
   - At exact m = 1 it is +8.5 / +9.6.
   - Part of the 3 mm "nothing" is therefore "no task prior on two new tasks". The text mentions the two tasks but not their weight.
3. **R1 locked scenes fail less than the development scenes** (23.1 % vs 38.2 %). The charge per attempt is therefore larger (250–1,050 vs 166–738 points), as the text says. The charged convention (every attempt pays m full rehearsals at real time, reference uncharged) is the registered DR-R1 one.
4. **Q50b leave-one-out interval is not centred on its point.** The seen-task loo difference +1.45 sits at the 8.7th percentile of its own bootstrap (median of the draws +3.05), hence [+0.9, +6.6]. Quoting "+1.5 [+0.9, +6.6]" suggests a resolved effect, but the task bootstrap of this statistic is strongly skewed or biased. STAC − ActProbe loo +0.84 [+0.58, +8.07] behaves the same way.
5. **Q49 / Q50 remove k successes of every test task and use labels.** This is disclosed. The control rows carry the same removal, so the comparison std vs control is the clean one. The text's "registered → standardised" contrasts (e.g. 37.5 % → 13.9 %) mix the removal effect with the standardisation: the control fpr is 43.8 %.
6. **Tie snapping and pairing.** Snapping the probes' windows at 1e-6 changes nothing on the locked scenes (ActProbe 71.492 snapped = unsnapped). The pairing convention moves the exact-twin rows most:
   - The 1-unit convention gives +1.3 / +1.7 more vs ActProbe for exact m = 1 (all_gbt / STAC), so scoring-fold pairing is the more conservative choice there.
   - At 1 mm and 3 mm the 1-unit convention gives 0.4 points less (1 mm STAC +7.4 vs +7.8; 3 mm all_gbt −1.9 vs −1.5).
   - The convention is therefore not uniformly in RIM's favour.
7. **Campaign-10 selection uses only the exact-replicate set E** (2,750 of 3,000 valid LIBERO-10 records). That gives 188 mixed scenes; with all records it would be 204. This is by design (250 seed-1 twins excluded), but "the valid replicate data hold 188" does not say so.
8. **Stale headers in paper M, outside the audited lines.** The abstract header says "numbers as of 2026-11-20 09:24", and the Status paragraph says "All numbers in this draft come from ActProbe's released data". Both are contradicted by the own-rollout and R1 numbers now in the abstract.
9. **results.tsv `commit` column.** It means a different thing per row (registration, run token, results). One convention would make the ledger checkable.

## 7. Re-check of the corrected lines

[exp-Audit8], 2026-11-21 06:01 (CST). Scope:
- every changed statement of `git diff b106d41 4b448ce` in `rounds/08/REPORT.md`, `REPORT.md`, `paper/M/draft.md`, `STATUS.md`, `predictions.tsv` and `results.tsv`;
- the whole rewritten STATUS state block;
- `rounds/09/REPORT.md` and the new row Q52 at b027bde (plan text).

The rows are A8-R01 to A8-R66 in `round-08.csv` (`part` = `recheck`; `source_locator` names the earlier row a line re-checks). Script: `scripts/audit8_recheck.py`. The values come from the level-1 / level-2 outputs of §3 and `scratch/audit8/obs.py`, plus two new lookups:
- the ensemble vs seed-mean frontier shift for every R1 row, from RESULT.json;
- round 7's `frontier.unseen.all.all_gbt.mean4.vs_actprobe_seedmean` = +11.10 [+3.35, +15.21].

### Totals

| part | rows | match | wrong | off-by-one | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| recheck | 66 | 56 | 1 | 0 | 7 | 0 | 2 |

### Earlier non-matches

| earlier row(s) | status now |
|---|---|
| wrong A8-048, -140, -171, -172, -183 ("7 to 9 points") | **resolved** (8.1 / 8.2 / 6.3 / 3.2, rounded 8 / 8 / 6 / 3) |
| wrong A8-150 (campaign 10 3,200), A8-153 (R1 waits) | **resolved** (block rewritten) |
| off-by-one A8-073 (−1,046), A8-085 (−272) | **resolved** (−1,045, −271) |
| off-by-one A8-030 (52.3) | **resolved in rounds/08** by an audit note. The main text keeps 52.3 next to the note. Q48 planned_analysis (registration text, rightly untouched) and paper/B L604 still say 52.3 |
| ambiguous A8-028, -065, -097, -098, -099, -100, -112, -113, -114, -115, -117, -119, -126, -132, -136, -137, -143, -147, -160, -166, -184, -185, -187 | **resolved** |
| ambiguous A8-129, A8-189 | old wording resolved; the new parenthesis "5 to 8 points higher against the mean of its seeds" is too narrow (below) |
| ambiguous A8-064 | **partly remains**: "points the same way everywhere" (L250), while the next sentence lists GR00T −0.1 (and π0 −1.0 after standardisation) |
| ambiguous A8-131 | **remains**: REPORT.md L98-99 "even then it does not move the decision frontier" was not changed |

### Non-matches of the re-check

| id | file:line | as written | derived |
|---|---|---|---|
| A8-R53 (wrong) | STATUS.md:38 | "S-D and S-E (05:5x–06:2x, [exp-G0E] …)" | S-D 05:31:09–05:41:49 (e1614f3 → b99f411), S-E 05:42:20–05:51:30 (8f2b362 → 460ecda). The block was written at 05:54, so "06:2x" lies in its future. "no GPU-0 violation" not checked |
| A8-R34 (ambiguous) | REPORT.md:80-82 | "(… reaching up to +13.6; 5 to 8 points higher against the mean of ActProbe's seeds)" | The seed-mean minus ensemble shift is 5.2 (990-episode set), 8.2 (810), 8.2 (630), 6.0 (450) and **10.7 (10 mm GPU-1 subset, 352 episodes)**. The 10.7 row is the one that gives the −17.3 end of the quoted range. "5 to 8" is right for the table rows and for the four listed examples of rounds/08 §7 and Q46 |
| A8-R64 (ambiguous) | results.tsv rim_locked_scenes_R1 description | "(5 to 8 points higher against the mean of its seeds)" | as A8-R34 |
| A8-R66 (ambiguous) | rounds/09/REPORT.md:34 (b027bde) | "on the locked scenes the ensemble is 5 to 8 points stronger in the decision frontier" | as A8-R34 (5.2–10.7 over all rows). The rest of §1b is consistent with Q52 |
| A8-R30 (ambiguous) | rounds/08/REPORT.md §12 (re-worded list) | "(… 5 to 8 points higher against the mean of its seeds)" | as A8-R34 |
| A8-R05 (ambiguous) | rounds/08/REPORT.md:250 | "the one decision-value advantage that points the same way everywhere" | same sign for the two benchmark means. Per setting: registered GR00T −0.1, standardised π0 −1.0 |
| A8-R26 (ambiguous) | rounds/08/REPORT.md §12 | "9 not checked (live quantities and plan estimates)" | The counts are exact. Of the 9, 6 are live, plan or outside-source quantities; 1 is a historical statement, 1 a qualitative sentence and 1 a GPU-0 figure without a located source. Since then, the π0.5 figures (76 / 1,069, 9.4 %) have been found in `results/gpu0_rerun/headline_S-E.md` (A8-R52) |
| A8-R37 (ambiguous, unchanged line) | REPORT.md:98-99 | "and even then it does not move the decision frontier" | 1 mm −5.4 [−15.2, +1.9]; exact m = 4 +3.9 [−2.8, +13.6]: not established |

Not checked: STATUS L40-42 (π0 rate 135 episodes/h, 273, 10.9 GB) and L45-50 (13 GB free, "agents running: none", disk 68.5 / 77 GB) are live quantities.

### Did the corrections introduce anything wrong?

One wrong statement (A8-R53, the S-D / S-E times in STATUS) and the "5 to 8 points" range used as a general statement in four places (A8-R30, -R34, -R64, -R66). Everything else that was added is correct at the printed precision:
- the per-setting values and +11.1 against the seed mean;
- +5.6 / +1.2 for the training-free score alone;
- +1.7 / +1.8 unseen;
- the 9th percentile (8.7) and median +3.1 (3.05);
- 43.8 %;
- the conclusion sentence of §7 (+2.5 = primary m = 3 − m = 1);
- +3.9 / +9.1 / +2.8 / +4.8;
- 50 vs 10 scenes, 39.1–39.6 % of the pairs, −4.4 / +0.4, +8.5 / +9.6;
- the 90 seed-1 episodes;
- +9.2 / +10.5;
- +1.3 to +3.4 (−1.4 to +0.6);
- 2,750 / 3,000 / 250 / 188 / 204;
- −0.5 / −1.3 / −2.3 / −0.7;
- the §12 counts;
- the rewritten STATUS numbers (now including the π0.5 / G4 figures, found in `headline_S-E.md`);
- the Q46 / Q49 / Q50b outcome and verdict edits;
- the results.tsv rows.

No prediction column changed: only the Q46 outcome, Q49 outcome and verdict and Q50b outcome cells differ between b106d41 and 4b448ce, plus a whitespace-only edit at the end of the Q46 verdict.

Q52 was registered at b027bde (05:54:51) before its first job file (`scratch/q52/jobs`, 05:57:14) and before `scripts/q52_run.py` existed (created 05:56:52, committed 05:57:15).

Outside the requested scope: after b027bde, the Q27 and G4 rows of predictions.tsv and two results.tsv rows were changed by 2bd4af0 (round 6 / GPU-0); these were not audited here.
