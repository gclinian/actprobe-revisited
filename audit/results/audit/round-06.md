# Number audit of round 6 (campaign 7 sensor noise, campaign 8 displaced replicates), the S-D / S-E parts of effect.md, the G2 / G4 rows

[exp-Audit6], 2026-11-21 06:26 (CST). I produced none of the audited numbers. One row per audited statement is in `results/audit/round-06.csv`. The columns are those of `round-08.csv`, with `part` = the text audited.

Status vocabulary: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous`, `no-source`, `not-checked`.
- `level` 1 = looked up in the rebuilt result file.
- `level` 2 = recomputed with my own code from the valid episode records.

**Texts audited:**
- `rounds/06/REPORT.md`, the whole file;
- `predictions.tsv` rows Q26, Q27, G2, G4, and G3 (conditions only);
- `results.tsv` rows L50 (`smolvla_campaign8_displaced_replicates`), L51 (`gpu0_rerun_pi05_and_stages_SD_SE`), L26 (campaign 7) and L43 (campaign 1/2 re-run);
- `results/gpu0_rerun/effect.md`: §1 rows for campaign 4, the validation sets and π0.5, the yardstick paragraph, "Stages S-D and S-E", and §3;
- `STATUS.md`, the paragraph "GPU-0 re-run".

**Ground truth:**
- Level 1: the rebuilt `results/sensor`, `perturb`, `perturb_rep`, `replan`, `review_controls`, `rep`, `rep_pi05_s012` (all carry `REBUILT_FROM_VALID.txt`), and `results_before_gpu0_rerun/` for "before" values.
- The agents' `headline_S-*.md`, `g0e_*.md` and `g0d_G2_numbers.md` were used only for counts that exist nowhere else: the claim-level change lists and the scene-identity checks of re-run pairs.
- Level 2 reads the valid records only: `campaign{1,2,4}_valid`, `campaign5`, `campaign7`, `campaign8`, `pi05_nominal/campaign6_valid`, with the `gpu` field asserted '1' on every record used.
- The GPU-0 originals (`campaign1`, `campaign2`, `campaign4`, `pi05_nominal/campaign6`) are read only in `audit6_g2g4.py`, to compare an original with its re-run. They are labelled ORIGINAL there and enter no recomputed statistic.

**Scripts** (CPU, one thread, nice 15, `env/bin/python`, at most 4 worker processes):
- `scripts/audit6_data.py`: loader.
- `scripts/audit6_methodchecks.py`: → `scratch/audit6/methodchecks.{txt,json}`.
- `scripts/audit6_predhist.py`: → `scratch/audit6/predhist.txt`.
- `scripts/audit6_l2.py`: ICCs, flips, rates, replicate references, π0.5 correlations, 10 independent 2,000-draw bootstraps → `scratch/audit6/l2.{json,txt}`.
- `scripts/audit6_g2g4.py`: G2 / G4 (a), yardstick, chunk identity → `scratch/audit6/g2g4.{json,txt}`.
- `scripts/audit6_l2table.py`: → `scratch/audit6/l2_table.md`.
- `scripts/audit6_build.py`: the CSV.

I ran no pipeline, rebuild stage, rollout or evaluation entry point.

## 1. Totals

| part | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| rounds/06/REPORT.md | 75 | 52 | 14 | 1 | 4 | 3 | 1 |
| predictions.tsv (Q26, Q27, G2, G4; G3 conditions) | 26 | 19 | 1 | 1 | 1 | 0 | 4 |
| results.tsv (L50, L51, L26, L43) | 8 | 4 | 1 | 1 | 2 | 0 | 0 |
| results/gpu0_rerun/effect.md (requested parts) | 32 | 27 | 0 | 0 | 5 | 0 | 0 |
| STATUS.md (GPU-0 re-run paragraph) | 8 | 5 | 0 | 0 | 0 | 0 | 3 |
| method checks (i)-(v) | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| **all** | **154** | **112** | **16** | **3** | **12** | **3** | **8** |

102 rows are level 2.

**In one line:**
- Every number of §3.2, §3.3, §4, G2, G4 and the S-D / S-E rows of effect.md that I recomputed equals its rebuilt file. The point estimates agree to floating-point rounding (|diff| < 1e-14), and every interval agrees within the Monte-Carlo error (§3).
- The 16 wrong rows are all one thing: numbers written before the rebuild that the rebuild changed. They are the 14 rows of §3.1 (as the lead expected), the Q26 outcome cell, and the campaign-7 row of results.tsv.

## 2. Every non-match

### wrong: all are pre-rebuild values (rounds/06 §3.1 was written 2026-11-19 22:49 from the pre-re-run results)

Each value was checked against `results_before_gpu0_rerun/sensor` (or `/perturb`): the text equals the snapshot in every row. "Rebuilt" = `results/sensor` / `results/perturb` (stage S-D); "own" = level 2.

| id | file:line | as written | rebuilt (own) |
|---|---|---|---|
| A6-016 | rounds/06/REPORT.md:93 (own-check header) | "30.9 % against 31.1 %" | 30.9 against **30.9** (30.87 / 30.93) |
| A6-020 | :100 | clean, same cells and seeds 31.1 % | **30.9** (30.93) |
| A6-021 | :100 | difference −0.2 [−2.3, +1.9] | **−0.1 [−2.1, +2.0]** (−0.07 [−2.10, +1.98]) |
| A6-024 | :101 | +0.004 [−0.069, +0.082] | +0.004 [−0.069, **+0.081**] |
| A6-026 | :102 | 0.460 [0.400, 0.510] | **0.459 [0.399, 0.509]** (0.4592) |
| A6-027 | :102 | −0.020 [−0.054, +0.013] | −0.020 [**−0.055**, +0.013] |
| A6-028 | :103 | noisy 73.0 / 78.9 / 83.2 | 73.0 / **78.8** / 83.2 (72.97 / 78.83 / 83.18) |
| A6-032 | :104 | STAC-Single 69.8 (clean matched) / 71.1 (exact) | **69.7 / 70.9** (level 1) |
| A6-034 | :105 | matched pairs 57.9 / 69.9 (clean matched); 60.5 / 74.7 (exact) | **58.2 / 70.8; 60.7 / 75.5** (level 1) |
| A6-036 | :107-108 | 125 successes become failures, 128 failures successes | **126 / 127** (own 126 / 127; same total 253) |
| A6-037 | :108 | fresh noise seed on the same scenes 18.4 % | **18.5** (18.46) |
| A6-039 | :109 | 0.1 mm displacement 15.2 %, plain re-run 0.2 % | **15.8 %, 0.0 %** (15.80; 0 of 500) |
| A6-043 | :114 | "slightly above the 0.460" | **0.459** |
| A6-046 | :116-117 | verdict numbers 0.460; −0.2 points | **0.459; −0.1** (verdict words unchanged, A6-045) |
| A6-081 | predictions.tsv Q26 outcome | "(b) 0.452 and 0.460; (c) -0.2 points" | 0.452 and **0.459**; **−0.1**. Not updated after S-D |
| A6-107 | results.tsv L26 key_metric | "failure rate 30.9 % vs 31.1 %" | 30.9 vs **30.9**. No later results.tsv row restates campaign 7 with the rebuilt values |

The other §3.1 numbers are the same after the rebuild, at the printed precision:
- 30.9 [28.0, 33.7]; 31.9;
- 0.452 [0.378, 0.516]; 0.448; 0.479 (−0.028 [−0.092, +0.036]);
- 73.6 / 79.6 / 83.9; 74.0 / 80.2 / 84.6;
- 69.8 (noisy); 57.2 [50.0, 63.8] / 74.4 (290 / 203);
- 16.9 [14.7, 19.2]; −1.6 [−3.4, +0.2];
- 2.9 / 7.8 / 38.3 (49.1); call 8 (6–11); 0.006; 0.522 [0.453, 0.577].

### off-by-one-last-digit

| id | file:line | as written | derived |
|---|---|---|---|
| A6-051 | rounds/06/REPORT.md:127 | campaign 8 "finished on 2026-11-21 04:03" | last record t_end **04:02:20** (episodes.jsonl mtime 04:02:20); 04:03 is the journal time |
| A6-085 | predictions.tsv Q27 outcome | "finished 2026-11-21 04:03" | as A6-051 |
| A6-103 | results.tsv L50 description | "finished 2026-11-21 04:03" | as A6-051 |

### no-source

| id | file:line | as written | finding |
|---|---|---|---|
| A6-017 | rounds/06/REPORT.md:93 | own check "0.452 [0.379, 0.509]" | the point equals the pipeline. The lead's interval is recorded in no file (the journal at 22:49 says only "own check agrees"). `lead_check_replan.py` reads `data/smolvla_nominal/campaign1/2` by path, i.e. the GPU-0 originals, so I did not run it |
| A6-018 | :93 | own check "16.9 % [14.7, 19.1]" | as A6-017. The pipeline interval is [14.7, 19.2] |
| A6-074 | :33 | "researcher's decision, 2026-11-19 23:27" | DECISIONS.md gives the date only. The journal entry is at 23:28; "23:27" appears only in STATUS.md |

### ambiguous (what the numbers support)

| id | file:line | as written | what the numbers support |
|---|---|---|---|
| A6-059 | rounds/06/REPORT.md:140-141 | "(The own check excludes noise seed 1 ...: hence 6,000 against 6,750 pairs.)" | The pair counts are right. But the gap 0.246 / 0.258 is not a seed-1 effect: the pipeline estimator without seed 1 gives **0.247** (6,000 pairs), and the lead-check estimator gives 0.258. The difference comes from the estimator (separate task rates for each side, p(1−p) denominators). The latent correlation behaves the same way: pipeline without seed 1 0.510, lead check 0.532 |
| A6-060 | :126, :142-144 | "as deterministic as the original ... (0.490 against 0.479): does not make the policy's behaviour noisier" | The point estimates are equal. The difference is +0.011 [−0.079, +0.095] (scenes), so differences of about ±0.08 are not excluded. "No difference detected" is what is shown |
| A6-067 | :158-159 | "Numbers in §3.1 above are the pre-rebuild ones where they differ in the last digit" | 14 rows differ, several by more than one unit of the last digit: matched pairs 69.9 → 70.8 and 74.7 → 75.5, re-run floor 0.2 → 0.0 %, 0.1 mm 15.2 → 15.8 %, flip counts 125 / 128 → 126 / 127 |
| A6-069 | :166-167 | "stages S-B to S-E are rebuilt" | S-C3 (the SAFE-MLP sweep, inside that range) is still running (effect.md §4, STATUS L44-45) |
| A6-082 | predictions.tsv Q26 verdict | "holds on all three; verdict provisional until the GPU-0 re-run is compared" | Mechanically it holds on the rebuilt values (16.9 in 12–22; 0.452 and 0.459 ≥ 0.40; \|−0.1\| < 4). "Provisional until compared" is stale: S-D compared |
| A6-104 | results.tsv L50 commit | e1614f3 | the checkpoint before S-D. The rebuilt files are in b99f411 and the text in 2bd4af0 (the column convention varies by row, as A8-185) |
| A6-108 | results.tsv L26 description | "the comparison side (campaigns 1, 2) is PROVISIONAL" | stale since S-D |
| A6-114 | effect.md:23 | "1,070 of 1,070 (903 new + 167 from the GPU check of 2026-11-19)" | 167 = 166 GPU-check re-runs + 1 crash re-run (`campaign6_rerun_b1`, 2026-11-19 15:05). The effect file itself says "'linked' = re-runs from the GPU check ... and the crash re-run" |
| A6-130 | effect.md:91 | "55.7 [46.2, 64.7] / 62.2 [51.9, 72.1] (127 pairs)" | the values are right; 127 pairs holds for q = .50 only (q = .25: 158 pairs) |
| A6-134 | effect.md:96 | "33 intervals of differences move across zero over all files (none in the pooled headline rows)" | 33 csv rows (+19 repeats in summary.md = 52 of headline_S-D §4a). 11 of the 33 are perturb_rep, not re-run effects. One **pooled** row moves: perturb S2 at 0.1 mm, same-noise flips minus fresh-noise flips, −3.3 [−6.3, −0.5] → −2.9 [−6.0, +0.05] points. That row is not in headline §2, but it is pooled, and the "0.1 mm flips fewer outcomes than a fresh noise seed" difference is no longer resolved |
| A6-136 | effect.md:98-100 | "S-E — no sign reverses; ... (314 rows of per-task statistics)" | 0 sign reversals is right. Of the 314: 272 are π0.5 rows, which are 136 distinct statements each counted twice (rep_pi05 = rep_pi05_s012, md5-identical csvs), and 42 are SmolVLA rep_decomp rows. The 20 difference-interval flips of S-E (18 csv + 2 summary.md), all SmolVLA rep_decomp (b)−(c) contrasts, are not mentioned |
| A6-140 | effect.md:104-106 | G3 state | The values are right (0.479; 60.7; −10.3 [−15.6, −5.2]). But Q22 is not among G3's predictions (Q4–Q21, Q23, Q25, Q26), and Q14 / Q20 (rebuilt in S-C1, same side), Q5–Q12 and Q16 are not mentioned |

## 3. Level-2 table (own value vs result file vs text)

**Definitions.** All are re-implemented from my reading of `rep_analysis.py` A1, `perturb_analysis.py` S2 / S3 / S4, `sensor_analysis.py` N1–N4, `perturb_rep_analysis.py` D1–D3, `rep_pi05_analysis.py` section_cross and `lead_check_perturb_rep.py`.

*Pooled pairwise ICC:*
- c = y − p_t, where p_t is the failure rate of task t over the centring episodes of the pair set.
- ICC = Σ_tasks Σ_pairs c_j c_k / Σ_pairs (c_j² + c_k²)/2.
- Within a set: all pairs of the set's rollouts of a scene; centring = those rollouts.
- Cross, different seed: every (a, b) with seed(a) ≠ seed(b); centring = both sides of the scene.
- Cross, same seed: centring = a-side + paired b.
- Perturb S3: level episode × clean seeds 2–5; centring = level episode + seeds 2–5.

*Latent correlation:* ICC_cross / √(ICC_within,displaced × ICC_within,original), formed in every resample.

*Exact-replicate set E:* seeds 0, 2–5, plus seed 1 where the task has no movable fixture (n_fixtures = 0; my own rule). It gives the five LIVING_ROOM tasks, as in `twin_pairs.csv`, and 2,750 episodes with 902 failures.

*Rates and flips:* the mean over scenes of the per-scene fraction.

*Replicate reference:* the exact hypergeometric average over m-subsets; same-task AUROC, ties 0.5, pair-weighted over tasks.

*π0.5 × SmolVLA:*
- Spearman = Pearson of average ranks inside each task, Fisher-pooled with weights n − 3.
- Task-centred Pearson over all 500 cells.
- Bootstrap over cells within task.

*Bootstrap:* scenes within task / tasks resampled, 2,000 draws, 95 % percentile. I used 10 independent runs with my own seeds. The table gives the mean of the interval ends with their MC sd, and z = (file end − own mean) / sd.

| quantity | own point (|diff| to file) | own [init] (MC sd) | own [task] | file | z init lo / hi | z task lo / hi | text |
|---|---|---|---|---|---|---|---|
| Q27 (a) within displaced scene | 0.490 (0) | [0.411, 0.553] (0.0028, 0.0025) | [0.407, 0.590] | 0.490 [0.413, 0.558] [0.406, 0.593] | +0.7/+1.6 | −0.3/+1.4 | 0.490 [0.413, 0.558] [0.406, 0.593] |
| Q27 original, same seeds | 0.448 (6e-17) | [0.372, 0.510] | | 0.448 [0.369, 0.510] | −1.9/−0.3 | | 0.448 [0.369, 0.510] |
| Q27 original, all exact | 0.479 (6e-17) | [0.418, 0.528] | | 0.479 [0.414, 0.529] | −2.6/+0.6 | | 0.479 [0.414, 0.529] |
| Q27 displaced − original exact | +0.011 | [−0.074, +0.093] | [−0.024, +0.057] | +0.011 [−0.079, +0.095] [−0.026, +0.057] | −1.8/+0.7 | −2.9/+0.1 | same |
| Q27 (b) cross, different seed (6,750 pairs) | 0.246 | [0.175, 0.303] | [0.216, 0.279] | 0.246 [0.175, 0.305] [0.216, 0.279] | −0.0/+1.3 | +0.8/−0.3 | same |
| Q27 cross, same seed (1,500 pairs) | 0.257 | [0.177, 0.321] | | 0.257 [0.176, 0.322] | −0.4/+0.8 | | same |
| Q27 latent | 0.507 | [0.379, 0.617] | [0.460, 0.564] | 0.507 [0.380, 0.618] [0.461, 0.563] | +0.1/+0.2 | +0.5/−0.4 | same |
| Q27 (b) pipeline estimator **without seed 1** (6,000 pairs) | 0.247 [0.175, 0.307] | | | (no file) | | | – |
| lead-check estimator, own implementation | within 0.490 [0.410, 0.553]; same seeds 0.448; all 0.480; diff +0.010 [−0.077, +0.095]; cross 0.258 [0.193, 0.320]; same seed 0.269 [0.193, 0.339]; latent 0.532 [0.417, 0.650] | | | `g0e_lead_check_perturb_rep.txt`: 0.490 [0.411, 0.553], 0.448, 0.480, 0.010 [−0.077, 0.092], 0.258 [0.193, 0.322], 0.269 [0.196, 0.337], 0.532 [0.418, 0.652] | | | same as file |
| S3 other-noise corr. 0 / 0.1 / 1 / 3 / 10 mm | 0.459 / 0.439 / 0.355 / 0.213 / 0.175 (all \|diff\| < 1e-16) | intervals: max \|z\| 2.0 | | 0.459 / 0.439 / 0.355 / 0.213 / 0.175 | | | 0.46 / 0.44 / 0.35 / 0.21 / 0.17 |
| S2 same-noise flips 0.1 mm, % | 15.80 | [12.82, 18.78] | [9.78, 22.54] | 15.8 [12.8, 18.8] [9.8, 22.4] | −0.1/+0.2 | +0.2/−0.7 | 15.8 [12.8, 18.8] |
| S1 floor (level 0 vs campaign-1 seed 0) | 0 of 500 | | | 500 of 500 same outcome | | | rounds/06: 0.2 % (pre-rebuild) |
| N1 noisy / clean matched failure, % | 30.87 / 30.93 | | | 30.87 / 30.93 | ≤ 1.0 | | 30.9 / 31.1 (pre) |
| N1 noisy − clean matched, points | −0.067 | [−2.100, +1.980] | | −0.067 [−2.133, +2.000] | −0.6/+0.4 | −0.8/−1.2 | −0.2 [−2.3, +1.9] (pre) |
| N2 flips same seed, % | 16.87 | [14.75, 19.03] | | 16.87 [14.67, 19.20] | −1.6/+1.7 | | 16.9 [14.7, 19.2] |
| N2 flips S→F / F→S | 126 / 127 | | | 126 / 127 | | | 125 / 128 (pre) |
| N2 fresh noise same scenes, % | 18.46 | | | 18.46 | | | 18.4 (pre) |
| N3 within noisy | 0.452 | [0.376, 0.513] | | 0.452 [0.378, 0.516] | +0.8/+1.6 | | 0.452 [0.378, 0.516] |
| N3 noisy − clean matched | +0.004 | [−0.070, +0.076] | | +0.004 [−0.069, +0.081] | +0.4/+2.7 | | +0.004 [−0.069, +0.082] (pre) |
| N4 noisy × clean, same / other seeds | 0.522 / 0.459 | | | 0.522 [0.453, 0.577] / 0.459 [0.399, 0.509] | ≤ 2.0 | | 0.522 / 0.460 (pre) |
| N4 other − clean among | −0.020 | [−0.055, +0.014] | [−0.073, +0.026] | −0.020 [−0.055, +0.013] [−0.075, +0.023] | +0.5/−1.1 | −0.9/**−3.0** | −0.020 [−0.054, +0.013] (pre) |
| N4 same − other seeds (not in a file) | +0.063 [+0.013, +0.114] | | | – | | | "the noise seed still carries a little" |
| N4 replicate reference noisy m = 1 / 2 / 4 | 72.97 / 78.83 / 83.18 | | | 72.97 / 78.83 / 83.18 | | | 73.0 / 78.9 (pre) / 83.2 |
| A2 replicate reference clean exact m = 1 / 2 / 4 | 73.99 / 80.17 / 84.64 | | | 73.99 / – / 84.64 | | | 74.0 / 80.2 / 84.6 |
| G4 π0.5 ICC | 0.2445 | [0.132, 0.341] | [0.087, 0.375] | 0.245 [0.136, 0.339] [0.092, 0.368] | +1.3/−0.5 | +0.9/−1.1 | 0.245 [0.136, 0.339] |
| G4 Spearman (Fisher, within task) | 0.0432 | [−0.044, 0.162] (0.004) | | 0.043 [−0.045, 0.162] | | | same |
| G4 task-centred Pearson | 0.0327 | [−0.064, 0.129] (0.004, 0.002) | | 0.033 [−0.063, 0.127] | | | same |
| G4 failures; Q24 (c) | 141 / 1,500; 85 / 141 = 60.3 % (k = 1 / 2 / 3: 56 / 23 / 13) | | | 141; 85 / 141 | | | 9.4 %; 60.3 % |
| B8 re-plan 5 − 10 failure; ICC r5 | +1.73; 0.474 | | | +1.73; 0.474 | ≤ 2.4 | | +1.7; 0.47 |
| S4 3 mm / 10 mm m = 1 | 61.33 / 58.83 | | | 61.3 / 58.8 | | | 61 / 59 |

The full table, with every MC sd, is in `scratch/audit6/l2_table.md`. Over 30 rows × 4 interval ends, every end is within |z| ≤ 3 except one: the [task] upper end of N4 "other − clean among" is z = −3.04 (file +0.023, own +0.026, MC sd 0.0007). The task bootstrap has only 10 units, so its percentiles are coarse. I count the row as agreeing.

**Counts (G2, G4 (a), yardstick; `audit6_g2g4.py`):**

G2 (a):
- GPU-0 keys of the ORIGINAL campaigns: 1,900 / 1,030 / 1,252 = 4,182.
- Every valid record of those keys comes from the `_gpu1` re-run directory.
- Outcomes differ in 8 / 4 / 5 = **17** keys (S→F 4 / 2 / 2, F→S 4 / 2 / 3), 0.41 % [Wilson 0.25, 0.65].
- In campaign 4, the differing keys are 2 at 0 mm and 3 at 0.1 mm, in KITCHEN_SCENE4 and KITCHEN_SCENE8.

G2 (c):
- Failure rate 18.05 → 18.05, 32.20 → 32.20, 29.64 → 29.60.
- Campaign 4 per level: 29.2 / 28.8 / 29.2 / 28.6 / 32.4 → 29.2 / 28.6 / 29.2 / 28.6 / 32.4.

Yardstick:
- The pairs are `campaign1_valid` LIBERO-10 seed 0 × `campaign4_valid` 0 mm, matched by key: 500 pairs, 0 unmatched, both GPU 1 in 500.
- Sources: 250 `campaign1` (GPU-1 original) × `campaign4_gpu1` and 250 `campaign1_gpu1` × `campaign4_gpu1`.
- Outcome differs in **0 of 500** [0.00, 0.76].
- All `chunks` arrays identical in **472** (the same 500 pairs and 472 as the rebuilt perturb S1 "bit-identical" row).
- 0 / 500 against 17 / 4,182: Fisher exact p = 0.39.

Campaign-4 re-run vs ORIGINAL:
- All chunks identical in **1,189 of 1,252**.

G4 (a), π0.5:
- 1,070 GPU-0 keys. One (KITCHEN_SCENE8 seed 1 init 27) has only a crash record.
- Outcomes differ in **76 of 1,069** = 7.11 % [5.72, 8.81]: S→F 43 of 986, F→S 33 of 83.
- ORIGINAL finished 1,499, with 131 failures.
- None of the 166 GPU-check re-runs has chunks identical to its ORIGINAL.

All of these values equal the texts.

## 4. Method checks

| check | result | evidence |
|---|---|---|
| (i) gpu field of every record used | **holds** | 4,000 / 2,000 / 2,500 / 1,500 / 1,500 / 1,000 / 1,500 records (campaign1_valid, campaign2_valid, campaign4_valid, campaign5, campaign7, campaign8, π0.5 campaign6_valid). All records and all used records are gpu '1', and none is an error record. None of the valid sets' episode files resolves to a file of the guard's GPU-0 index. For every valid record with a `source_dir`, the record of the same file there is GPU 1 and error-free |
| (ii) campaign-8 displacement = campaign-4 3 mm of the same scene | **holds** | The realised (dx, dy) of every object (`perturb_objects`) is exactly equal in 1,000 of 1,000 records (max \|diff\| 0). `expected_dxdy` and `c4_key` agree in 1,000, and the `dxdy_equal_c4` flag is set in 1,000. The campaign-4 3 mm records are the original GPU-1 recordings (500, gpu '1'; that level never ran on GPU 0) |
| (iii) campaign 8 complete | **holds** | 1,000 records with 1,000 keys, equal to plan.jsonl, and 0 error records. Seeds 2 and 3 cover 500 scenes each. Launch 20261119-224824 gives 367 episodes (all ended before 23:57) and launch 20261121-013619 gives 633. First t_start 2026-11-19 22:48:46, last t_end 2026-11-21 04:02:20 |
| (iv) Q27 registered before any campaign-8 episode | **holds, by the journal; git cannot establish it** | The repository starts at b9509c6 (2026-11-20 00:31), after the first 367 campaign-8 episodes (22:48–23:56). rounds/06 §2 is in b9509c6 and unchanged in the only later commit (2bd4af0). The predictions.tsv row was first committed at 25810c0 (2026-11-20 01:28:51), and its hypothesis / prediction / planned_analysis are byte-identical since. The claim "registered 10:15, before any episode" rests on the journal entry "10:15 Round 6 planned", which is itself in b9509c6. The first round-6 episode of any kind (the `_validate_sensor` validation) started at 10:24:27. Supporting evidence that nothing of campaign 8 was looked at before the registration was committed: `logs/perturb_rep/` holds pipeline runs only from 2026-11-19 10:43–11:07, the snapshot `perturb_rep` (built 11:07) has 0 campaign-8 episodes, and the next perturb_rep build is S-D (2026-11-21 05:33). The planned_analysis column (written 01:28 on 11-20) mentions the pause at 367 of 1,000, but no result |
| (v) the three [exp-G0E] edits | **cannot let a GPU-0 file be read; cannot change an analysis number** | details below |

**(v) in detail** (`diff scratch/g0e/orig/<f> scripts/<f>`; commit e692f9b, 05:30:55, before the real S-D at 05:31):

1. **Guard index (`g0b_valid.build_index`).** A non-GPU-1 record is left out of the GPU-0 file list only if all of the following hold:
   - it has `error` set, and its file exists;
   - a later record of the same set has gpu '1', no error and the same `file`;
   - that record's `file_bytes` equals the on-disk size, and its `t_start` is ≤ the file's mtime.

   **My independent scan** covered all 66 `episodes.jsonl` under `data/`, looking for non-GPU-1 records that share a file path with any GPU-1 record. It finds **exactly one**: `_validate_sensor/a_sd0/.../LIVING_ROOM_SCENE2_..._seed2__init5.npz`. The guard list went from 6,658 lines (`scratch/g0e/gpu0_episode_files.before.txt`) to 6,657. Exactly that line was removed and nothing was added, and `index_info.json` (rebuilt 05:42:17) lists that one exemption.

   **The file on disk is the GPU-1 episode:**
   - Its size, 1,128,100 bytes, equals the GPU-1 record's `file_bytes`.
   - Its mtime is 15:03:29.920, 8 ms before the GPU-1 record's `t_end` (15:03:29.928, launch 20261119-145625).
   - The GPU-0 record (launch 20261119-102358) is a crash: a CUDA illegal memory access inside `run_episode`, `file_bytes` None, `t_end` 10:24:48.
   - `run_one` writes the npz only after the episode, via a `.tmp.npz` and `os.replace` (`src/aprollout/rollout_nominal.py` L398-400), so the crashed run never created the file.

   Two further protections remain:
   - Guard rule R2 still refuses any `episodes.jsonl` that contains a non-GPU-1 record.
   - `_validate_sensor/a_sd0` is read only through the `filter_gpu1` view, which drops the GPU-0 record.

   The file is read only by step D07 (`sensor_validate.py`), a validation. No analysis table reads it.

   **Residual risk.** The rule would wrongly exempt a file only if a GPU-0 run had written a file and a later error-free GPU-1 record with the same size existed while the disk still held the GPU-0 bytes. That is not possible with the atomic replace, and the case does not occur in the data.

2. **D01 += `t7_c2_pct.py`.** In the overlay it recomputes the amended (f) bounds (`pct`) from campaign 2, which the overlay maps to `campaign2_valid`, so the values differ from the snapshot, as expected. `pct` is read only by `t7_finite.episode_check` (validation item (f)); the analyses use `nonfinite_arrays` only. It can change a validation verdict, but no table number. The rebuilt sensor gate passes; the perturb_rep gate fails for another reason (observation 2).

3. **Views for `_validate_perturb_rep` (`filter_gpu1`) and `_validate_replan_r5` (new kind `set_gpu1`).** The two sets hold 2 + 20 and 20 records, all GPU 1 (my count). `set_gpu1` asserts that every record is GPU 1 and links everything except `checks.json`. The only effect is that `checks.json` is written fresh inside the overlay instead of through a link into `data/`. They admit no GPU-0 file and change no analysis number.

The strongest evidence that no GPU-0 input reached the S-D / S-E tables is §3 itself. My code read only the valid records, asserted gpu '1', and reproduced every point estimate of `results/sensor`, `perturb`, `perturb_rep`, `replan` (S1 / S2 pooled) and `rep_pi05_s012` (A1, P2) exactly. In addition, the stage logs contain no `G0B-VALIDITY-VIOLATION` line.

## 5. Not checked, and why

- **GPU plan of rounds/06 L61-62** (2.6 GB per worker): not looked up. The worker counts (≤ 6) agree with launches.txt.
- **G3**: it is open, so I gave no verdict. Evaluable now: 0.479 (inside 0.45–0.51), 60.7 (inside 58.5–62.5), −10.3 [−15.6, −5.2] (negative, excludes 0). For "no verdict of Q4–Q21, Q23, Q25, Q26 changes":
  - inputs on the same side so far: Q4, Q13, Q18, Q19, Q21 (S-C2), Q14, Q20 (S-C1), Q17, Q23, Q26 (S-D; Q26 also at level 2);
  - still open: Q15 (π0, stage S-F) and Q25 (S-C3, running);
  - Q16 is unaffected (CPU, SAFE's data);
  - Q5–Q12 were not established by me.
- **STATUS**: "150 own-rollout probes" is outside the sources of this audit. 135 episodes/h, 10.9 GB, 13 GB free and "two LeRobot evaluations" are live or unchecked quantities. 1,074 + 273 does match: 1,074 keys of `campaign3b_gpu1`; 51 + 100 + 100 + 20 + 2 = 273 π0 diagnosis and validation keys.
- **Level 1 only** (no per-call features or simulator states recomputed):
  - STAC-Single values (sensor N5, π0.5 matched pairs);
  - scene identity and metadata equality of re-run and yardstick pairs (from `smolvla_campaign4_effect.md`, `pi05_campaign6_effect.md`, `g0d_G2_numbers.md`);
  - replan S4, review_controls C2 (B11 +10.6 → +12.4);
  - the claim-level change lists of `headline_S-D.md` / `headline_S-E.md` (counted, not recomputed).
- **The lead's own-check intervals of §3.1** (A6-017, -018): no source exists. Recomputing them would need `lead_check_replan.py` pointed at the valid sets.

## 6. Observations

1. **Pipeline and lead check differ by estimator, not by data.** Table D2 next to "own check" suggests that seed 1 makes the difference: 0.246 vs 0.258, latent 0.507 vs 0.532. With the pipeline's estimator and seed 1 removed, the values are 0.247 and 0.510. The rest of the gap comes from centring each side on its own task rate and from the p(1−p) denominator. Both are legitimate. If the text keeps both numbers, it should say why they differ.
2. **The rebuilt perturb_rep validation now fails.** `results/perturb_rep/validation.md` says "FAIL: 4" and `validation_gate.json` has `pass_: false`. The failing check is (4), record format against campaign 4: `campaign4_valid` records carry the provenance fields `rerun_of_gpu0` / `source_dir`. This is an artefact of the valid-set builder, not of the campaign (journal 05:30; headline_S-D §5). But the rebuilt result directory now carries a failed gate, while every text says the validations passed (rounds/06 §3.0 refers to the gate of 2026-11-19). The lead may want to record the decision to accept it.
3. **One pooled claim weakened.** At 0.1 mm the same-noise flips are 15.8 % against 18.7 % for a fresh noise seed (perturb S2). The difference, −2.9 points, has the scene interval [−6.0, +0.05], where it used to be −3.3 [−6.3, −0.5]. Any text saying that a 0.1 mm displacement flips fewer outcomes than a fresh seed has lost its resolved interval. rounds/06 §3.1 only juxtaposes 15.2 and 18.4 / 18.5, so it states no such difference.
4. **The re-run floor is now 0 of 500.** The rebuilt S1 compares the GPU-1 re-run of level 0 with the campaign-1 seed-0 recording, which is GPU 1 in 250 cells and the GPU-1 re-run in the other 250. These are the same 500 pairs as the G2 yardstick (472 bit-identical). The 0.2 % of the plan and of §3.1 came from GPU-0-involved pairs.
5. **The flip counts changed although the rate did not.** Same-seed flips under image noise were 125 / 128 and are now 126 / 127. The total of 253 is unchanged, so 16.9 % is unchanged, but the individual flips differ, because some clean seed-0 / 2 / 3 outcomes changed in the re-run.
6. **results.tsv has no rebuilt row for campaigns 7 and 4.**
   - L26 (campaign 7) and L17 (campaign 4: "0.46 / 0.45 / 0.36 / 0.22 / 0.18; ... 15 % of outcomes flip") keep the pre-rebuild numbers.
   - The rebuilt values are 30.9 vs 30.9 and 0.459 for L26; 0.46 / 0.44 / 0.35 / 0.21 / 0.17 and 15.8 % for L17.
   - L51 lists only S-D counts. Other rows use the convention "older rows stay as the pre-re-run record", with a superseding gpu0_rerun row. Here the superseding row gives no values.
7. **The S-E claim list includes SmolVLA rows.** The 20 difference-interval flips and 42 of the 314 other flips in headline_S-E §5 are SmolVLA `rep_decomp` rows, for example the (b)−(c) contrasts of SAFE-MLP, feat_only, lang_only and pre_* models. They appear because S-E re-wrote `rep_decomp` and compares with the pre-re-run snapshot, so they are S-C2 effects. I did not verify that effect.md's S-C2 count of 31 claim-level changes contains them: a grep for "b-c" in headline_S-C2.md finds none.
8. **The π0.5 healthy-card reference is a balanced sample.** "2 of 96" is 1 / 48 successes that fail plus 1 / 48 failures that succeed (GPU-1 episodes re-run in the GPU check). Per class the comparison is S→F 2.1 % vs 4.4 % (43 / 986) and F→S 2.1 % vs 39.8 % (33 / 83). The F→S contrast carries the "far less reproducible" statement.
9. **The registration of Q26 / Q27 predates git.** The repository and predictions.tsv were created after campaign 8 had started. What can be shown is that no campaign-8 number was computed before S-D. The journal claims 10:15 on 11-19, and nothing contradicts it.

## 7. Re-check of the corrected lines

[exp-Audit6], 2026-11-21 06:35 (CST).

**Scope:**
- every changed or added statement of `git diff dfb370f c2cc6bd -- rounds/06/REPORT.md predictions.tsv results.tsv results/gpu0_rerun/effect.md`;
- rows A6-R01 to A6-R42 in `round-06.csv` (`part` = `recheck`; `source_locator` names the earlier row a line re-checks).

**Script:** `scripts/audit6_recheck.py`. Values come from the level-2 outputs of §3 (`scratch/audit6/l2.json`, `g2g4.json`), plus new lookups:
- `results/perturb_rep/validation.md` and `validation_gate.json`;
- `compare_S-E.md` against `headline_S-E.md`;
- `compare_S-C2_intervals_rep_decomp.csv` against `compare_S-E_intervals_rep_decomp.csv`;
- the prediction columns at both commits.

### Totals

| part | rows | match | wrong | off-by-one | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| recheck | 42 | 38 | 2 | 0 | 2 | 0 | 0 |

23 rows are level 2.

### Non-matches of the re-check

| id | file:line | as written | derived |
|---|---|---|---|
| A6-R20 (wrong) | rounds/06/REPORT.md:164-166 | "reports one failed check of four: the record-format comparison" | `validation.md` has **six** checks, (1) to (6). One fails: (4), record format. "Verdict: FAIL: 4" names the check, not a count. `validation_gate.json` lists checks 1–6 with only "4": false. Should read "one failed check of six" |
| A6-R41 (wrong) | results/gpu0_rerun/effect.md:99-101 | "the count of 314 in `compare_S-E.md` takes each twice and includes 42 SmolVLA rows" | 136 = (314 − 42) / 2, 42 and 20 are right. But **314 is not in compare_S-E.md**; it is the count of `headline_S-E.md` §5a'. compare_S-E.md reports 5,285 changed / 321 difference / 20 flipped interval statements for rep_decomp and 734 / 0 / 0 for each π0.5 directory. "Stage S-C2" for the 20 is confirmed: the rep_decomp values after S-E equal those after S-C2 in all 5,285 interval rows, and the same 20 flips are in `compare_S-C2_intervals_rep_decomp.csv` |
| A6-R26 (ambiguous) | rounds/06/REPORT.md:199-201 (§5) | "All 16 wrong statements were values of §3.1 ... corrected here, in the outcome of Q26 and in the ledger" | 14 of the 16 were in §3.1. The other two were the Q26 outcome cell and results.tsv L26, which repeat §3.1 values |
| A6-R36 (ambiguous) | results.tsv L50 description (the line changed for 04:02) | "A displaced scene is as deterministic as the original and a different scene" | unchanged wording, now inconsistent with the report's "not distinguishable in determinism (+0.011 [−0.079, +0.095])". The commit column e1614f3 (A6-104) is also unchanged |

### Notes on lines that match

- **L109, "the plain re-run on GPU 1 0.0 % (0 of 500)".** It belongs to `perturb/S1` (a): the GPU-1 re-run of campaign 4's 0 mm level against the campaign-1 seed-0 recording of the same key. That recording is GPU 1 in all 500 cells: 250 originals and 250 re-runs. Noise seed 0, all 500 scenes; these are the same pairs as the G2 yardstick. The sentence describes it correctly. Outcomes only: 28 of the 500 pairs diverge in their actions.
- **L114, "+0.063 [+0.013, +0.114]".** It equals my level-2 value (scene bootstrap, mean of 10 runs). Its only source is this audit (`scratch/audit6/l2.json`), not a pipeline result file.
- **L146, "a difference of ±0.08 is not excluded".** The interval is [−0.079, +0.095]. +0.08 is inside it; −0.08 is outside by 0.001, and inside at the printed two-decimal precision. "About ±0.08" would be exact.
- **L163-164, list of the largest moves.** It names the four largest (0.9, 0.8, 0.6, 0.3 points). Of the 0.2-point moves it names two (60.5 → 60.7, 0.2 → 0.0) and not two others (31.1 → 30.9, 71.1 → 70.9).
- **results.tsv L17.** The appended note follows "results/perturb" with no separator.
- **Prediction columns.** Q26 / Q27 hypothesis, prediction and planned_analysis are byte-identical at dfb370f and c2cc6bd.

### Earlier non-matches

| earlier row(s) | status now |
|---|---|
| wrong A6-016 (own check 31.1) | **resolved**: labelled as the pre-re-run check |
| wrong A6-020, -021, -024, -026, -027, -028, -032, -034, -036, -037, -039, -043, -046 (§3.1 table and bullets) | **resolved**: every cell equals the rebuilt value |
| wrong A6-081 (Q26 outcome) | **resolved** |
| wrong A6-107 (results.tsv L26) | **resolved** by the appended rebuilt values; the key_metric keeps the dated pre-rebuild record |
| off-by-one A6-051, -085, -103 (04:03) | **resolved** (04:02) |
| no-source A6-017, -018 (own-check intervals) | **resolved**: stated as recorded in no file and not repeated |
| no-source A6-074 (23:27) | **resolved** (23:28 by the journal) |
| ambiguous A6-059, -060 (in rounds/06), -067, -069, -082, -108, -114, -130, -134 | **resolved** |
| ambiguous A6-060 in results.tsv L50 | **remains** (A6-R36) |
| ambiguous A6-104 (commit column) | **remains** (unchanged) |
| ambiguous A6-136 | **resolved in substance**, but the new wording names the wrong file for the 314 (A6-R41) |
| ambiguous A6-140 | **partly resolved**: Q22 removed; Q14 / Q20 / Q5–Q12 / Q16 still not mentioned |

### Did the corrections introduce anything wrong?

Yes, two statements:
- the count of the perturb_rep validation checks (four instead of six, A6-R20);
- the file named for the 314 (A6-R41).

Everything else added is correct at the printed precision:
- every rebuilt §3.1 cell;
- 126 / 127, 18.5, 15.8, 0 of 500;
- 0.459, −0.1;
- 0.247; 04:02; 1,000 of 1,000;
- 166 + 1; 1 / 48 and 1 / 48; 158 / 127 pairs;
- −3.3 [−6.3, −0.5] → −2.9 [−6.0, +0.05];
- 136 / 42 / 20 and their S-C2 origin;
- the §4 stage list;
- the §5 counts and level-2 values;
- the Q26 outcome and verdict, the Q27 outcome, and the appended ledger values (L17: 0.46 / 0.44 / 0.35 / 0.21 / 0.17, 15.8 % [12.8, 18.8]; L26: 30.9 vs 30.9, 0.459).

This also settles observation 7 of §6: the 20 rep_decomp flips are in the S-C2 comparison (`compare_S-C2_intervals_rep_decomp.csv`). I did not check whether effect.md's S-C2 count of 31 includes them.
