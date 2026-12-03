# Q52: released-data comparisons with ActProbe as its three-seed ensemble (evaluation of commit ec64ef7)

[exp-Q50], written 2026-11-21 05:59:14 CST. Scripts: scripts/q52_run.py, q52_report.py (+ q50_lib.py). Every number: results/method/q52_ensemble_reference.json. Saved scores only; no standardisation; nothing removed; post hoc on test folds evaluated once; promotes nothing.

## Choices fixed before any ensemble number (journal entry 05:56)

- ActProbe (ens) = m_eval.ens: per-call mean of seeds 0-2 of the saved scores (ref_scores 'full'), per setting, fold, role and episode; stack (ens) = the same over the three seeds' saved (composed, evidence) pairs. Before averaging, every fold and role is checked to have the same episode ids in all three seeds and the same number of calls per episode; any mismatch would stop the job (no repair). Result: no mismatch (no job raised).
- Same-task AUROC q .25 (evidence) and pooled paper metric (stack: composed score with prior; ActProbe: its score) by m_eval.aurocs, probes tie-snapped as in the evaluation; paired draws by m_eval.Boot with the evaluation's seed for view 'all'; intervals = task-cluster draws (the [tasks] interval of means.csv); means over cells combine the cells' draws per draw index. The seed-mean side of a contrast uses the seed mean of points and of per-seed draws (as the evaluation), the ensemble side the ensemble's point and draws.
- Frontier: m_frontier.py --mode test procedure (q50_lib.frontier), the same task draws for every row; a contrast's per-draw difference is formed between the two rows' curves on the same draws.
- Unseen pi0.5-L is in the frontier and same-task means of five (as m_frontier and means.csv 'unseen mean (5)'); the pooled metric uses the nine Table-1 cells (without it), as registered.

## Reproduction of the registered (seed-mean) numbers

- Frontier per-draw primary / at-5 % / at-10 % values of ActProbe, stack evidence and STAC rows against scratch/m0/frontier_test_results.pkl: max |difference| 0.0e+00 (Q50 reproduced the same curves against frontier_test_posthoc.csv to 1.1e-14).
- AUROC points (paper, paper_ev, run25, run50; seed mean) against results/method/eval/results.pkl: 0.0e+00; ensemble points against the 'ens' entries already in results.pkl: 0.0e+00; seed-mean bootstrap draws (episodes and tasks) against results.pkl: 0.0e+00; alarms (seed mean): 0.0e+00.
- Registered differences in means.csv (stack_shrunk - actprobe, view all, point and task interval), recomputed: max |difference| 0.0e+00: seen mean (5) paper +3.3 [+2.3, +5.1]; seen mean (5) run25 +6.3 [+3.2, +9.9]; unseen mean (5) paper +4.1 [+0.4, +8.5]; unseen mean (5) run25 +3.8 [+0.1, +8.6]; nine Table-1 cells paper +3.8 [+1.9, +6.5]; nine Table-1 cells run25 +5.3 [+2.5, +8.5]

## Main table: seed-mean reference against ensemble reference

| quantity | stack (seed mean) - ActProbe (seed mean) [registered] | stack (seed mean) - ActProbe (ens) | stack (ens) - ActProbe (ens) |
|---|---|---|---|
| frontier seen, 3-12 % mean | +1.5 [-0.8, +4.4] | +0.1 [-2.5, +3.2] | +0.3 [-2.2, +3.3] |
| frontier seen, at 5 % | +1.4 [-1.3, +5.0] | -0.2 [-3.2, +3.5] | -0.0 [-3.2, +3.8] |
| frontier seen, at 10 % | +1.5 [-1.6, +4.5] | +1.0 [-3.1, +3.9] | +1.4 [-2.8, +4.3] |
| frontier unseen, 3-12 % mean | +3.0 [-0.6, +7.5] | +1.0 [-3.2, +5.8] | +1.2 [-3.2, +6.0] |
| frontier unseen, at 5 % | +2.8 [-1.4, +7.7] | +1.3 [-3.9, +6.3] | +1.4 [-4.2, +6.8] |
| frontier unseen, at 10 % | +3.3 [-1.6, +8.4] | +1.1 [-4.7, +6.8] | +1.7 [-4.9, +7.1] |
| same-task AUROC q .25, seen mean of 5 | +6.3 [+3.2, +9.9] | +5.4 [+2.1, +8.9] | +5.3 [+2.1, +9.0] |
| same-task AUROC q .25, unseen mean of 5 | +3.8 [+0.1, +8.6] | +3.7 [-0.6, +9.4] | +4.0 [-0.1, +9.7] |
| pooled paper metric, nine cells | +3.8 [+1.9, +6.5] | +3.1 [+0.9, +6.3] | +3.1 [+1.0, +6.3] |

Frontier levels (3-12 % mean), mean of five settings (per setting):

| row | seen | unseen |
|---|---|---|
| gate + timer | 37.5 (pi0 56.9, OpenVLA 24.6, GR00T 41.2, pi0.5-S 37.3, pi0.5-L 27.7) | 19.1 (pi0 30.6, OpenVLA 14.0, GR00T 26.0, pi0.5-S 10.2, pi0.5-L 14.8) |
| ActProbe (seed mean) | 41.0 (pi0 57.3, OpenVLA 29.4, GR00T 48.6, pi0.5-S 42.2, pi0.5-L 27.6) | 28.3 (pi0 34.6, OpenVLA 21.2, GR00T 35.5, pi0.5-S 28.4, pi0.5-L 21.7) |
| ActProbe (ens) | 42.3 (pi0 58.1, OpenVLA 34.5, GR00T 49.7, pi0.5-S 44.2, pi0.5-L 25.1) | 30.3 (pi0 43.4, OpenVLA 19.6, GR00T 37.4, pi0.5-S 28.6, pi0.5-L 22.4) |
| stack (seed mean) | 42.5 (pi0 58.9, OpenVLA 37.9, GR00T 45.9, pi0.5-S 42.2, pi0.5-L 27.3) | 31.3 (pi0 35.8, OpenVLA 22.0, GR00T 35.4, pi0.5-S 34.2, pi0.5-L 29.1) |
| stack (ens) | 42.7 (pi0 59.1, OpenVLA 39.3, GR00T 45.4, pi0.5-S 42.2, pi0.5-L 27.3) | 31.4 (pi0 36.9, OpenVLA 22.6, GR00T 35.4, pi0.5-S 34.4, pi0.5-L 27.8) |
| STAC-Single | 39.3 (pi0 58.9, OpenVLA 22.8, GR00T 43.7, pi0.5-S 42.2, pi0.5-L 29.0) | 29.5 (pi0 34.8, OpenVLA 16.3, GR00T 33.8, pi0.5-S 34.5, pi0.5-L 27.9) |

ActProbe (ens) - ActProbe (seed mean), frontier 3-12 %: seen +1.3 [+0.0, +2.7]; unseen +2.0 [+0.0, +4.2]. stack (ens) - stack (seed mean): seen +0.2 [-0.6, +1.1]; unseen +0.1 [-1.3, +1.0].

Per setting (3-12 % frontier; same-task q .25; for each contrast):

- frontier seen, stack (seed mean) - ActProbe (seed mean) [registered]: pi0 +1.7 [-2.6, +4.7]; OpenVLA +8.6 [+0.2, +12.3]; GR00T -2.6 [-6.0, +0.2]; pi0.5-S +0.0 [-4.7, +4.8]; pi0.5-L -0.3 [-4.0, +14.1]
- frontier seen, stack (seed mean) - ActProbe (ens): pi0 +0.8 [-4.2, +4.8]; OpenVLA +3.4 [-5.7, +7.8]; GR00T -3.8 [-7.3, -1.2]; pi0.5-S -2.0 [-6.1, +3.3]; pi0.5-L +2.1 [-4.6, +16.0]
- frontier seen, stack (ens) - ActProbe (ens): pi0 +1.0 [-4.2, +4.4]; OpenVLA +4.7 [-4.7, +9.9]; GR00T -4.2 [-7.2, -1.0]; pi0.5-S -1.9 [-6.1, +3.3]; pi0.5-L +2.2 [-4.0, +14.8]
- same-task seen, stack (seed mean) - ActProbe (seed mean) [registered]: pi0 +4.5 [-0.6, +9.8]; OpenVLA +9.3 [+0.0, +17.9]; GR00T +6.1 [+3.5, +8.9]; pi0.5-S +5.8 [+0.2, +11.9]; pi0.5-L +5.8 [-4.8, +19.8]
- same-task seen, stack (seed mean) - ActProbe (ens): pi0 +6.0 [-2.4, +14.6]; OpenVLA +7.5 [-0.7, +14.6]; GR00T +5.6 [+3.1, +8.5]; pi0.5-S +5.1 [-1.2, +12.5]; pi0.5-L +2.6 [-5.1, +14.3]
- same-task seen, stack (ens) - ActProbe (ens): pi0 +4.9 [-3.8, +13.2]; OpenVLA +7.3 [-1.5, +14.9]; GR00T +6.1 [+3.6, +9.0]; pi0.5-S +5.0 [-1.5, +12.3]; pi0.5-L +3.1 [-4.0, +13.9]
- frontier unseen, stack (seed mean) - ActProbe (seed mean) [registered]: pi0 +1.2 [-14.4, +6.9]; OpenVLA +0.8 [-6.0, +9.4]; GR00T -0.1 [-5.8, +6.2]; pi0.5-S +5.8 [-0.9, +12.6]; pi0.5-L +7.4 [+1.1, +23.1]
- frontier unseen, stack (seed mean) - ActProbe (ens): pi0 -7.6 [-24.8, +4.2]; OpenVLA +2.4 [-6.9, +9.7]; GR00T -2.0 [-8.0, +5.0]; pi0.5-S +5.5 [-1.7, +13.2]; pi0.5-L +6.8 [-0.1, +23.2]
- frontier unseen, stack (ens) - ActProbe (ens): pi0 -6.4 [-22.5, +4.6]; OpenVLA +3.0 [-7.3, +10.5]; GR00T -1.9 [-7.9, +5.1]; pi0.5-S +5.8 [-2.4, +13.1]; pi0.5-L +5.4 [-2.9, +27.9]
- same-task unseen, stack (seed mean) - ActProbe (seed mean) [registered]: pi0 +2.6 [-5.6, +20.1]; OpenVLA +2.8 [-10.6, +18.8]; GR00T +5.4 [+2.3, +9.0]; pi0.5-S +5.2 [-0.3, +14.2]; pi0.5-L +3.0 [-1.0, +8.3]
- same-task unseen, stack (seed mean) - ActProbe (ens): pi0 +3.6 [-8.9, +28.0]; OpenVLA +1.3 [-12.9, +18.1]; GR00T +4.3 [+1.2, +8.0]; pi0.5-S +6.0 [-0.2, +15.1]; pi0.5-L +3.1 [+1.2, +7.1]
- same-task unseen, stack (ens) - ActProbe (ens): pi0 +3.6 [-10.0, +27.9]; OpenVLA +2.0 [-10.5, +17.5]; GR00T +4.8 [+1.5, +8.6]; pi0.5-S +6.1 [-0.1, +15.2]; pi0.5-L +3.5 [+1.3, +7.9]
- pooled metric, stack (seed mean) - ActProbe (seed mean) [registered]: pi0 seen +2.9 [+0.9, +6.4]; pi0 unseen -0.0 [-4.6, +11.8]; OpenVLA seen +7.2 [+3.8, +11.4]; OpenVLA unseen +1.2 [-8.0, +14.2]; GR00T seen +1.4 [+0.7, +2.6]; GR00T unseen +9.7 [-0.2, +22.4]; pi0.5-S seen +2.5 [+0.3, +4.8]; pi0.5-S unseen +6.8 [-0.9, +15.7]; pi0.5-L seen +2.7 [-0.8, +8.9]
- pooled metric, stack (seed mean) - ActProbe (ens): pi0 seen +2.5 [+0.5, +6.5]; pi0 unseen -1.0 [-8.0, +17.2]; OpenVLA seen +5.8 [+2.2, +10.1]; OpenVLA unseen -0.8 [-11.2, +13.6]; GR00T seen +1.2 [+0.5, +2.3]; GR00T unseen +9.3 [-1.1, +22.3]; pi0.5-S seen +1.6 [-0.7, +4.2]; pi0.5-S unseen +7.3 [-1.2, +17.6]; pi0.5-L seen +1.8 [-1.1, +6.1]
- pooled metric, stack (ens) - ActProbe (ens): pi0 seen +2.6 [+0.6, +7.0]; pi0 unseen -0.9 [-8.1, +17.3]; OpenVLA seen +5.8 [+2.1, +9.9]; OpenVLA unseen -0.6 [-10.2, +12.9]; GR00T seen +1.2 [+0.6, +2.5]; GR00T unseen +9.6 [-0.9, +22.7]; pi0.5-S seen +1.6 [-0.7, +4.2]; pi0.5-S unseen +7.3 [-1.4, +17.6]; pi0.5-L seen +1.7 [-1.3, +5.7]

Values: same-task AUROC q .25, mean of 5 (seen / unseen): stack mean 70.7 / 68.1; stack ens 70.6 / 68.5; actprobe mean 64.4 / 64.4; actprobe ens 65.3 / 64.5. Pooled metric, nine cells: stack mean 77.2; stack ens 77.3; actprobe mean 73.4; actprobe ens 74.2.

Realised false-alarm rate on successes at the 15 % target (global threshold, alpha .15), mean of 5 (seen / unseen), fpr / per-task sd: stack mean 14.2 / 11.8 ; 16.9 / 17.3; stack ens 14.9 / 11.8 ; 17.3 / 17.5; actprobe mean 14.9 / 31.3 ; 19.9 / 29.6; actprobe ens 15.1 / 32.4 ; 18.5 / 27.1.

ActProbe (ens) fpr per setting, unseen: pi0 29.5, OpenVLA 9.4, GR00T 32.9, pi0.5-S 18.4, pi0.5-L 2.5; seen: pi0 15.8, OpenVLA 13.5, GR00T 15.8, pi0.5-S 16.2, pi0.5-L 13.9.

## Q52 as numbers (inside / outside mechanically)

| part | quantity | value | registered range | inside / outside |
|---|---|---|---|---|
| (a) | ActProbe (ens) - ActProbe (seed mean), frontier level, mean of 5 | seen +1.3; unseen +2.0 | +0.5 to +4 on seen and on unseen | seen inside; unseen inside |
| (b) | frontier unseen, stack (seed mean) - ActProbe (ens), 3-12 % | +1.0 [-3.2, +5.8] | -1 to +3, interval including 0 | value inside; interval includes 0: True |
| (c) | frontier seen, stack (seed mean) - ActProbe (ens), 3-12 % | +0.1 [-2.5, +3.2] | -3 to +1 | inside |
| (d) | frontier, stack (ens) - ActProbe (ens), 3-12 % | unseen +1.2 [-3.2, +6.0]; seen +0.3 [-2.2, +3.3] | unseen 0 to +4; seen -1.5 to +2.5 | unseen inside; seen inside |
| (e) | same-task AUROC q .25, seen mean, stack (seed mean) - ActProbe (ens) | +5.4 [+2.1, +8.9] | >= +4, interval excluding 0 | value inside; interval excludes 0: True |
| (f) | pooled metric, nine cells, stack with prior (seed mean) - ActProbe (ens) | +3.1 [+0.9, +6.3] | +1 to +4 | inside |

## Caveats

- Post hoc on test folds evaluated once; Q52 registered 05:54 before any ensemble number on the released data was computed by this analysis. However, the evaluation's report (results/method/eval/m_eval_report.md, cells.csv) already printed ENSEMBLE AUROC points per cell in parentheses (paper metric, same-task AUROC) for ActProbe and the stack since the evaluation of ec64ef7; the ensemble frontier and the ensemble contrasts with intervals are new.
- The stack's ensemble is the mean of three seeds' per-call evidence (and composed) scores; nothing was refitted.
- Seed-mean sides keep the registered convention (mean of per-seed results and per-seed draws), so the ensemble and seed-mean sides of a contrast differ in aggregation by design.
- Frontier intervals are percentile intervals of the whole procedure re-run per task draw; they need not be centred on the point.
- Run: 10 jobs, 3 workers at nice 15, one thread each by environment and os.environ; the whole run took 42 s, too short to observe the workers with ps (only the finished shell was seen).
