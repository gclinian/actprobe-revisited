# Batch 4 (exp-M0): decision-value frontiers (DR-M5), ablations of the stack, Table-1 protocol

Commits of the `git_checkpoint.sh` calls: Part A **f41c506** (m_frontier.py; post-hoc test re-analysis and development
frontiers), Part B **ba76c62** (ablation batch), Part C **588480b** (Table-1 run, one run). Registered predictions:
Q40, Q42 and the rule DR-M5 (predictions.tsv, commit 77e7529, lead's). Values x100 / %.

## Summary (written after reading the results)

**Part A — DR-M5 on development data (protocol v3).** No decision rule meets DR-M5: none is above gate + timer +
STAC-Single alarm on the 3-12 % frontier mean with a task interval excluding zero, and every rule is below gate + timer
+ ActProbe alarm on the ActProbe subset (seen). Seen means against gate + timer + STAC (all development episodes):
composed-score alarm +1.7 [-2.0, +4.9], rule_rc on it +1.7 [-1.4, +5.2], stack evidence alarm +0.3 [-1.9, +2.4];
against gate + timer + ActProbe (ActProbe subset, seen): composed -1.9 [-4.5, +2.0], stack evidence -2.7 [-6.7, +0.1],
STAC -2.8 [-8.0, +0.2]. On the unseen subset ActProbe's validation scores are on tasks it was TRAINED on (the
validation splits of unseen folds hold out episodes, not tasks), while our scores are task-disjoint: every rule is 14-16
points behind there (the reference favours ActProbe by construction, DR-M5 (3)).
Q42 as numbers: (a) composed alarm vs gate + timer + ActProbe, seen, 3-12 % mean: -1.9 [-4.5, +2.0] (registered +0.5
to +5; refuted if negative); (b) evidence alarm vs ActProbe: -2.7 [-6.7, +0.1] (registered: below); (c) post-hoc test
frontier, gate + timer + stack evidence alarm vs gate + timer + ActProbe, seen: +1.5 [-0.8, +4.4] (registered -3 to +1);
(d) per-task false-alarm sd of the composed alarm at alpha 0.15: 35.7 seen (all development episodes; 23.7 on the
ActProbe subset), 14.5 unseen (registered > 20).
**Post-hoc test re-analysis (promotes nothing):** with the frontier definition the evaluation of commit ec64ef7 reads:
gate + timer + stack evidence +1.5 [-0.8, +4.4], rule_rc + d1_gbt_all_tstd +3.3 [+0.2, +5.2], gate + timer + STAC -1.6
[-4.5, +1.4] against gate + timer + ActProbe on the seen mean (unseen: +3.0 / +2.4 / +1.2, intervals include 0). The
"no gain" of the old matched-loss definition (-2.0, -0.8) was partly the unequal loss.
**Part B — ablations.** Indistinguishable from the full stack on every metric (intervals include 0): shrinkage off
(lambda = 0), pooled loss for the weights, two features for the boosted member; removing the self-referenced member
even helps a little on the seen same-task metric (+0.5 [+0.1, +0.9]). What matters: STAC-Single (removing it: -4.4
seen, -5.0 unseen) and the boosted member (removing it: -3.7 seen); each member alone is worse than the stack
(STAC alone -3.4, boosted alone -5.6, self-referenced alone -9.7 seen). The prior matters only for the composed paper
metric: no prior -9.5 seen; per-task rate without shrinkage -0.2 (indistinguishable); kernel prior on seen tasks -1.4.
**Part C — Table-1 protocol (one run, commit 588480b).** Composed paper metric, mean of the nine cells: stack 76.6,
retrained ActProbe 74.7, published 75.8: +1.9 [episodes +0.7, +3.1] [tasks -1.0, +5.0] over the retrained probe, +0.8
over the published numbers (ahead in 5 of 9; GR00T unseen -4.5 against the published 76.3). Same-task q .25: +2.5
[tasks -0.9, +6.7], ahead in 7 of 9; q .50: +5.1 [+1.2, +8.5], ahead in 8 of 9. Per-task false-alarm sd, seen cells:
12.9 vs 30.3 (ratio 0.42). ActProbe here = the J1 valid tree (one training seed per partition; all 27 runs valid;
paper metric equal to its result.json values to 1e-4); the stack: three seeds.

## Incidents
- 06:24-06:27: to confirm that m_eval_table1.py refuses while J1 is incomplete I ran it without --selftest-dev; J1 had
  completed minutes earlier, so the real fitting started, with 6 workers next to the 5 ablation workers (11 processes
  for about 2 minutes, above the limit of 6). Killed; 58 fitted score files deleted unopened; no metric computed. The one
  Table-1 run started later, deliberately (commit 588480b).
- The development composed-score alarm is affected by the leave-out effect of out-of-fold priors (an inner model's task
  rate depends on the other inner fold's outcomes of the task); per-part normalisation does not remove it; its
  development numbers are therefore conservative.

## Part A — development frontiers (copy of frontier_dev.md)


Commit f41c506. `scripts/m_frontier.py --mode dev` (definitions in its docstring; DR-M5). Values: failing-attempt time saved (%) on the frontier against realised loss of successes (%); Δ = rule − reference; primary = mean over realised loss 3–12 %; [task 95 %] = task-level bootstrap of the whole procedure (2,000 draws).

## Analysis `all`

Episodes: all protocol-v3 development episodes of outer folds 0-3 (pi0 seen 960, pi0 unseen 960, OpenVLA seen 960, OpenVLA unseen 960, GR00T seen 9114, GR00T unseen 9594, pi0.5-S seen 2397, pi0.5-S unseen 2556, pi0.5-L seen 480, pi0.5-L unseen 480 episode-folds).

### seen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -4.3 [-13.2, -2.6] | -4.0 [-12.3, -1.1] | -4.8 [-14.8, -2.7] | pi0 -3.2 [-12.7, +2.6]; OpenVLA -1.1 [-12.0, +4.3]; GR00T -4.0 [-7.4, -0.3]; pi0.5-S -4.3 [-12.6, -0.9]; pi0.5-L -9.1 [-44.8, -4.1] |
| rule_rc STAC | -0.5 [-1.3, +1.4] | +0.1 [-2.5, +2.6] | -0.9 [-1.9, +2.2] | pi0 -0.3 [-1.2, +2.9]; OpenVLA -0.7 [-3.2, +2.8]; GR00T +0.1 [-0.6, +2.0]; pi0.5-S +1.5 [-1.1, +4.0]; pi0.5-L -3.3 [-6.6, +1.6] |
| gate+timer+stack evidence | +0.3 [-1.9, +2.4] | +0.4 [-2.3, +2.8] | +0.8 [-2.4, +3.3] | pi0 -1.1 [-3.9, +0.8]; OpenVLA +3.5 [+0.2, +12.6]; GR00T +1.1 [-0.2, +3.6]; pi0.5-S -0.0 [-1.2, +0.7]; pi0.5-L -2.0 [-14.0, +2.5] |
| rule_rc stack evidence | -0.0 [-1.5, +2.7] | +1.2 [-2.7, +3.8] | -0.2 [-2.1, +3.4] | pi0 -0.6 [-4.1, +2.5]; OpenVLA +2.4 [-1.7, +11.1]; GR00T +0.9 [-0.3, +3.9]; pi0.5-S +1.7 [-1.3, +4.2]; pi0.5-L -4.5 [-11.2, +1.0] |
| gate+timer+composed | +1.7 [-2.0, +4.9] | +3.1 [-3.0, +6.0] | +0.1 [-2.3, +5.3] | pi0 +1.3 [-2.9, +8.5]; OpenVLA +3.5 [-1.3, +16.2]; GR00T +2.3 [+0.9, +5.7]; pi0.5-S +3.4 [-0.4, +6.1]; pi0.5-L -2.1 [-23.1, +3.9] |
| rule_rc composed | +1.7 [-1.4, +5.2] | +2.6 [-2.1, +6.3] | +1.3 [-1.9, +5.5] | pi0 +1.4 [-2.6, +8.4]; OpenVLA +1.5 [-3.9, +14.4]; GR00T +2.7 [+1.2, +6.1]; pi0.5-S +3.3 [+0.1, +6.9]; pi0.5-L -0.2 [-14.3, +7.0] |
| timer+composed (no gate) | -0.2 [-4.8, +3.8] | +1.5 [-5.8, +5.9] | -0.8 [-5.7, +3.9] | pi0 -0.7 [-11.2, +6.1]; OpenVLA -1.5 [-9.5, +15.3]; GR00T -1.7 [-5.0, +3.9]; pi0.5-S +2.1 [-3.2, +5.3]; pi0.5-L +0.9 [-23.1, +4.5] |
| rule_rc timer+composed no gate | +0.0 [-5.0, +3.7] | +3.2 [-6.4, +5.9] | -0.4 [-5.8, +3.7] | pi0 -0.8 [-15.4, +6.6]; OpenVLA -1.5 [-10.9, +14.3]; GR00T -2.2 [-5.8, +3.8]; pi0.5-S +2.4 [-2.5, +5.8]; pi0.5-L +2.2 [-14.3, +7.6] |

### seen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer | 0.6→25.2 0.8→51.5 6.6→64.7 12.4→69.4 | 0.0→0.0 2.0→8.9 6.6→25.8 14.3→41.9 | 0.4→2.8 5.0→29.2 9.5→47.4 14.4→59.0 | 0.0→0.0 2.6→13.4 8.4→38.8 15.0→50.4 | 0.0→0.0 3.6→13.8 8.3→37.1 11.5→41.6 |
| gate+timer+STAC | 0.6→25.2 1.5→57.3 9.5→68.9 13.1→75.3 | 0.0→0.0 3.6→12.8 9.5→33.0 14.3→41.9 | 0.9→11.6 4.7→34.6 9.2→50.2 14.8→61.7 | 1.0→8.8 5.2→28.3 9.9→46.0 15.2→55.5 | 0.0→0.0 4.8→23.5 7.1→41.1 11.9→55.3 |
| rule_rc STAC | 0.6→25.2 1.5→57.3 9.5→68.9 12.8→75.8 | 0.0→0.0 3.6→12.8 10.4→34.5 15.3→42.8 | 0.9→11.6 4.9→35.4 10.1→52.3 15.1→62.6 | 1.0→9.2 5.2→31.2 9.9→46.8 15.3→57.5 | 0.0→0.0 6.0→25.1 7.5→41.6 13.1→56.3 |
| gate+timer+stack evidence | 0.6→25.2 1.7→57.5 9.9→67.7 13.2→74.4 | 0.0→0.0 4.6→17.3 10.4→39.8 14.6→48.3 | 1.0→12.4 4.8→38.0 10.3→53.3 14.6→62.4 | 1.0→8.8 5.3→28.6 9.8→45.8 15.2→55.8 | 0.0→0.0 4.4→23.1 7.1→39.5 11.9→55.3 |
| rule_rc stack evidence | 0.6→25.2 1.7→57.5 9.3→69.2 13.1→74.9 | 0.0→0.0 4.4→17.3 10.7→39.5 14.8→48.1 | 1.0→12.6 4.9→38.2 10.1→53.7 14.8→63.5 | 1.1→9.4 5.0→33.0 9.8→46.6 15.2→57.6 | 0.0→0.0 5.2→24.1 9.5→41.5 13.1→56.4 |
| gate+timer+composed | 0.6→25.2 4.2→65.0 8.1→70.0 14.8→75.5 | 0.0→0.0 4.4→17.1 9.9→41.1 15.0→50.6 | 0.9→13.0 4.8→40.3 8.4→51.3 15.1→63.4 | 0.8→10.3 5.0→34.4 9.7→45.9 14.6→56.8 | 0.0→0.0 4.4→24.4 7.1→45.1 13.5→58.1 |
| rule_rc composed | 0.6→25.2 4.3→65.7 8.4→71.0 14.8→75.5 | 0.0→0.0 4.4→17.1 11.7→39.1 15.5→50.8 | 0.9→13.0 4.8→40.3 9.9→53.9 14.5→64.5 | 0.9→11.4 5.3→36.2 10.1→48.2 14.8→58.6 | 0.0→0.0 4.8→24.5 7.5→44.8 13.9→57.2 |
| timer+composed (no gate) | 0.0→0.0 4.0→64.1 8.9→69.4 14.2→72.4 | 0.0→0.0 4.6→17.6 9.5→32.2 13.8→41.0 | 0.9→13.0 4.9→38.3 9.8→50.0 14.9→59.0 | 0.8→10.3 5.0→34.4 10.1→43.4 15.3→49.3 | 0.0→0.0 2.0→20.1 7.1→45.1 11.9→54.5 |
| rule_rc timer+composed no gate | 0.0→0.0 4.0→64.1 9.5→69.8 13.5→72.2 | 0.0→0.0 4.6→17.6 9.5→32.2 13.8→41.0 | 0.9→13.0 4.9→38.3 9.8→50.0 14.9→59.0 | 0.9→11.4 5.3→36.2 10.3→45.4 15.4→50.1 | 0.0→0.0 3.2→23.7 7.5→44.8 11.9→54.5 |

### seen: per-task false-alarm sd / worst task of each alarm at alpha = 0.15 (development halves)

| alarm | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| gate+timer+STAC | 16.5 / 42.5 | 14.4 / 44.4 | 20.9 / 63.4 | 18.7 / 76.8 | 8.4 / 25.4 | 15.8 / 50.5 |
| gate+timer+stack evidence | 11.3 / 35.0 | 4.6 / 22.2 | 15.3 / 48.7 | 18.3 / 74.7 | 7.9 / 23.8 | 11.5 / 40.9 |
| gate+timer+composed | 43.5 / 100.0 | 28.5 / 81.8 | 37.9 / 100.0 | 30.5 / 96.5 | 38.4 / 81.0 | 35.7 / 91.9 |
| timer+composed (no gate) | 43.5 / 100.0 | 28.5 / 81.8 | 37.9 / 100.0 | 30.5 / 96.5 | 38.4 / 81.0 | 35.7 / 91.9 |

### unseen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -6.8 [-11.5, -3.6] | -8.3 [-12.1, -3.6] | -5.7 [-11.5, -3.0] | pi0 -2.8 [-8.6, -0.2]; OpenVLA -2.9 [-12.9, +1.5]; GR00T -7.9 [-23.2, -0.3]; pi0.5-S -17.3 [-27.3, -5.3]; pi0.5-L -2.9 [-8.7, -0.2] |
| rule_rc STAC | -0.1 [-1.1, +1.1] | -0.1 [-1.9, +1.7] | +0.7 [-1.3, +1.6] | pi0 +0.4 [-1.0, +1.0]; OpenVLA -0.0 [-1.4, +1.8]; GR00T -0.0 [-1.6, +2.2]; pi0.5-S -1.0 [-1.7, +1.5]; pi0.5-L +0.3 [-4.5, +3.4] |
| gate+timer+stack evidence | +0.1 [-1.5, +0.9] | +0.2 [-2.4, +1.1] | +0.3 [-2.0, +1.8] | pi0 -0.3 [-3.1, +1.3]; OpenVLA +0.9 [-2.2, +3.8]; GR00T -0.2 [-1.4, +1.1]; pi0.5-S -1.1 [-3.4, +0.1]; pi0.5-L +1.3 [-3.4, +3.3] |
| rule_rc stack evidence | +0.1 [-2.0, +1.1] | -0.2 [-3.1, +1.3] | +1.0 [-2.2, +2.2] | pi0 -0.0 [-2.5, +1.8]; OpenVLA +0.1 [-2.9, +3.3]; GR00T -0.4 [-2.5, +2.1]; pi0.5-S -2.1 [-3.9, +0.8]; pi0.5-L +2.7 [-7.4, +4.0] |
| gate+timer+composed | -1.3 [-3.0, -0.2] | -1.3 [-3.6, +0.0] | -1.1 [-3.2, +0.5] | pi0 +0.4 [-3.4, +2.6]; OpenVLA -0.4 [-4.8, +3.5]; GR00T +0.1 [-2.3, +1.5]; pi0.5-S -3.1 [-5.7, -0.6]; pi0.5-L -3.5 [-6.3, -0.0] |
| rule_rc composed | -1.0 [-2.7, +0.2] | -1.1 [-3.5, +0.7] | -0.3 [-3.2, +0.9] | pi0 +0.4 [-3.4, +2.5]; OpenVLA -0.8 [-4.9, +2.7]; GR00T -0.5 [-2.5, +2.4]; pi0.5-S -3.3 [-5.5, +0.1]; pi0.5-L -0.5 [-6.6, +0.8] |
| timer+composed (no gate) | -1.3 [-3.0, -0.2] | -1.3 [-3.6, +0.0] | -1.1 [-3.2, +0.5] | pi0 +0.4 [-3.4, +2.6]; OpenVLA -0.4 [-4.8, +3.5]; GR00T +0.1 [-2.3, +1.5]; pi0.5-S -3.1 [-5.7, -0.6]; pi0.5-L -3.5 [-6.3, -0.0] |
| rule_rc timer+composed no gate | -1.0 [-2.7, +0.2] | -1.1 [-3.5, +0.7] | -0.3 [-3.2, +0.9] | pi0 +0.4 [-3.4, +2.5]; OpenVLA -0.8 [-4.9, +2.7]; GR00T -0.5 [-2.5, +2.4]; pi0.5-S -3.3 [-5.5, +0.1]; pi0.5-L -0.5 [-6.6, +0.8] |

### unseen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer | 0.0→0.0 2.1→12.1 8.1→32.5 14.4→39.4 | 0.2→0.6 3.4→5.8 6.8→12.5 8.5→16.1 | 0.7→2.2 4.8→14.0 9.6→34.4 14.6→41.4 | 0.2→0.6 3.1→5.3 9.7→17.0 14.2→24.7 | 0.0→0.0 4.4→15.2 6.7→21.7 11.9→28.9 |
| gate+timer+STAC | 0.0→0.0 2.9→25.5 10.6→38.3 13.7→41.6 | 0.2→0.6 3.2→10.7 9.5→16.8 14.5→26.1 | 0.8→11.2 4.9→28.8 9.8→38.8 15.0→45.6 | 0.9→7.8 4.7→26.6 8.9→35.5 14.7→41.6 | 0.0→0.0 4.8→20.9 8.3→26.6 15.9→38.1 |
| rule_rc STAC | 0.0→0.0 2.9→25.5 9.8→39.2 13.7→41.6 | 0.2→0.6 3.2→10.7 11.6→19.0 14.3→25.5 | 1.0→13.5 5.0→29.7 9.9→39.0 15.0→45.6 | 0.9→7.8 4.7→26.6 9.9→35.8 14.9→41.6 | 0.0→0.0 6.7→24.4 8.7→30.0 14.3→38.8 |
| gate+timer+stack evidence | 0.0→0.0 3.6→25.4 10.9→38.6 13.0→41.1 | 0.2→0.6 3.6→10.2 9.7→19.4 15.0→29.0 | 0.8→9.9 4.8→28.5 10.0→39.2 14.8→45.2 | 0.9→8.2 4.5→25.2 9.0→33.9 15.0→40.1 | 0.0→0.0 4.8→22.7 8.7→28.6 17.5→39.2 |
| rule_rc stack evidence | 0.0→0.0 3.6→25.4 9.8→39.4 13.0→41.1 | 0.2→0.6 3.6→10.5 10.0→19.3 15.0→29.0 | 1.1→12.4 5.1→29.4 10.0→39.2 14.8→45.2 | 0.9→8.1 4.5→25.2 10.0→34.1 15.0→40.1 | 0.0→0.0 6.0→24.9 8.7→31.9 17.1→39.9 |
| gate+timer+composed | 0.0→0.0 3.6→25.8 10.9→38.7 13.9→41.8 | 0.2→0.6 4.4→10.7 9.0→16.7 13.9→22.4 | 0.9→9.5 5.1→29.5 10.0→39.9 14.9→45.8 | 0.7→8.9 4.5→24.9 9.7→31.4 14.7→35.7 | 0.0→0.0 4.4→15.2 8.3→23.7 17.1→34.8 |
| rule_rc composed | 0.0→0.0 3.6→25.8 9.5→39.4 13.9→41.8 | 0.2→0.6 4.4→10.7 9.0→16.7 13.9→22.4 | 1.0→11.0 5.2→29.9 10.0→39.9 14.9→45.8 | 0.9→9.1 4.5→24.9 9.7→31.4 15.0→36.1 | 0.0→0.0 5.2→18.6 6.7→28.0 15.5→35.9 |
| timer+composed (no gate) | 0.0→0.0 3.6→25.8 10.9→38.7 13.9→41.8 | 0.2→0.6 4.4→10.7 9.0→16.7 13.9→22.4 | 0.9→9.5 5.1→29.5 10.0→39.9 14.9→45.8 | 0.7→8.9 4.5→24.9 9.7→31.4 14.7→35.7 | 0.0→0.0 4.4→15.2 8.3→23.7 17.1→34.8 |
| rule_rc timer+composed no gate | 0.0→0.0 3.6→25.8 9.5→39.4 13.9→41.8 | 0.2→0.6 4.4→10.7 9.0→16.7 13.9→22.4 | 1.0→11.0 5.2→29.9 10.0→39.9 14.9→45.8 | 0.9→9.1 4.5→24.9 9.7→31.4 15.0→36.1 | 0.0→0.0 5.2→18.6 6.7→28.0 15.5→35.9 |

### unseen: per-task false-alarm sd / worst task of each alarm at alpha = 0.15 (development halves)

| alarm | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| gate+timer+STAC | 17.8 / 51.7 | 13.9 / 40.3 | 19.0 / 60.7 | 19.1 / 76.8 | 6.8 / 16.7 | 15.3 / 49.2 |
| gate+timer+stack evidence | 15.1 / 42.5 | 10.2 / 27.8 | 18.6 / 65.9 | 20.1 / 79.8 | 6.3 / 14.3 | 14.1 / 46.1 |
| gate+timer+composed | 10.3 / 28.7 | 9.8 / 23.5 | 24.4 / 69.0 | 20.9 / 72.7 | 7.1 / 16.7 | 14.5 / 42.1 |
| timer+composed (no gate) | 10.3 / 28.7 | 9.8 / 23.5 | 24.4 / 69.0 | 20.9 / 72.7 | 7.1 / 16.7 | 14.5 / 42.1 |

## Analysis `apsubset`

Episodes: the unlocked episodes of the VALIDATION splits of folds 0-3 (ActProbe's saved validation scores; its checkpoints were selected on them); every rule is restricted to these episodes and cut into the same halves. Per setting: pi0 seen 140 episode-folds / 8 tasks, pi0 unseen 293 episode-folds / 8 tasks, OpenVLA seen 141 episode-folds / 8 tasks, OpenVLA unseen 315 episode-folds / 8 tasks, GR00T seen 1383 episode-folds / 19 tasks, GR00T unseen 2937 episode-folds / 19 tasks, pi0.5-S seen 368 episode-folds / 20 tasks, pi0.5-S unseen 831 episode-folds / 20 tasks, pi0.5-L seen 71 episode-folds / 4 tasks, pi0.5-L unseen 156 episode-folds / 4 tasks

### seen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -3.2 [-8.2, +0.5] | -3.0 [-7.1, +0.9] | -3.5 [-10.4, +1.4] | pi0 -2.8 [-7.0, +3.6]; OpenVLA +0.0 [-19.1, +9.0]; GR00T -0.9 [-7.7, +2.7]; pi0.5-S -12.3 [-26.6, -2.0]; pi0.5-L +0.0 [-18.9, +8.0] |
| rule_rc STAC | -0.7 [-2.3, +2.0] | -0.1 [-3.2, +2.5] | -0.9 [-3.1, +2.9] | pi0 -3.5 [-7.5, +7.8]; OpenVLA +0.0 [-8.8, +5.1]; GR00T +0.6 [-2.6, +2.6]; pi0.5-S -0.7 [-2.7, +5.3]; pi0.5-L +0.0 [+0.0, +3.0] |
| gate+timer+stack evidence | +0.1 [-2.2, +3.1] | -0.6 [-3.2, +2.5] | +0.5 [-2.8, +4.8] | pi0 -0.4 [-4.6, +3.3]; OpenVLA +0.0 [-10.5, +8.5]; GR00T +1.2 [-0.9, +6.7]; pi0.5-S -0.1 [-1.4, +1.2]; pi0.5-L +0.0 [-8.0, +9.0] |
| rule_rc stack evidence | -0.8 [-2.5, +3.4] | -0.7 [-3.0, +3.3] | -0.7 [-3.6, +4.8] | pi0 -4.2 [-7.5, +7.5]; OpenVLA +0.0 [-12.8, +8.6]; GR00T +1.0 [-2.3, +6.1]; pi0.5-S -1.0 [-3.1, +5.5]; pi0.5-L +0.0 [+0.0, +3.2] |
| gate+timer+composed | +0.9 [-1.2, +6.5] | +0.9 [-2.0, +6.4] | +0.9 [-1.7, +8.0] | pi0 -2.1 [-8.0, +12.3]; OpenVLA +0.0 [-9.1, +15.0]; GR00T +2.8 [-0.8, +10.7]; pi0.5-S +3.8 [-2.2, +11.4]; pi0.5-L +0.0 [-5.1, +19.5] |
| rule_rc composed | +0.4 [-1.2, +6.4] | +1.5 [-1.8, +6.4] | -0.1 [-2.2, +7.8] | pi0 -5.0 [-11.2, +11.2]; OpenVLA +0.0 [-9.3, +14.8]; GR00T +2.5 [-1.3, +9.6]; pi0.5-S +4.7 [-0.7, +11.9]; pi0.5-L +0.0 [-4.4, +19.5] |
| timer+composed (no gate) | -4.8 [-12.2, +6.3] | -4.2 [-12.2, +6.7] | -5.3 [-12.8, +7.7] | pi0 -7.7 [-49.3, +17.0]; OpenVLA -0.1 [-22.0, +17.4]; GR00T +1.4 [-5.1, +9.7]; pi0.5-S +4.6 [-0.8, +15.3]; pi0.5-L -22.3 [-22.3, +19.5] |
| rule_rc timer+composed no gate | -4.7 [-12.3, +6.1] | -3.6 [-12.6, +6.2] | -5.5 [-13.1, +7.9] | pi0 -7.3 [-48.1, +13.0]; OpenVLA -0.1 [-20.9, +16.0]; GR00T +1.4 [-7.2, +8.2]; pi0.5-S +5.0 [-0.5, +15.2]; pi0.5-L -22.3 [-22.3, +24.0] |
| gate+timer+ActProbe | +2.8 [-0.2, +8.0] | +2.3 [-1.1, +8.0] | +3.0 [-0.6, +10.0] | pi0 +2.4 [-1.3, +13.6]; OpenVLA +0.0 [-9.3, +16.4]; GR00T +6.6 [+0.6, +14.7]; pi0.5-S +5.1 [-5.8, +15.8]; pi0.5-L +0.0 [-8.8, +9.1] |
| rule_rc ActProbe | +2.7 [-0.3, +7.8] | +2.2 [-1.5, +7.6] | +2.9 [-0.4, +9.8] | pi0 +1.8 [-3.2, +13.2]; OpenVLA +0.0 [-9.9, +15.6]; GR00T +6.3 [-0.2, +14.0]; pi0.5-S +5.4 [-5.5, +15.6]; pi0.5-L +0.0 [-4.4, +9.9] |

### seen: Δ against `gate+timer+ActProbe` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -6.0 [-11.6, -3.1] | -5.3 [-10.4, -2.3] | -6.4 [-14.5, -2.8] | pi0 -5.2 [-15.0, +1.8]; OpenVLA -0.0 [-20.4, +2.2]; GR00T -7.5 [-19.2, -1.3]; pi0.5-S -17.4 [-29.9, -7.5]; pi0.5-L -0.0 [-12.2, +0.0] |
| gate+timer+STAC | -2.8 [-8.0, +0.2] | -2.3 [-8.0, +1.1] | -3.0 [-10.0, +0.6] | pi0 -2.4 [-13.6, +1.3]; OpenVLA -0.0 [-16.4, +9.3]; GR00T -6.6 [-14.7, -0.6]; pi0.5-S -5.1 [-15.8, +5.8]; pi0.5-L -0.0 [-9.1, +8.8] |
| rule_rc STAC | -3.5 [-7.9, +0.1] | -2.4 [-8.0, +1.0] | -3.9 [-9.9, +0.5] | pi0 -5.9 [-13.3, +2.7]; OpenVLA -0.0 [-18.0, +6.2]; GR00T -5.9 [-13.9, -1.1]; pi0.5-S -5.9 [-15.6, +6.4]; pi0.5-L -0.0 [-9.1, +9.7] |
| gate+timer+stack evidence | -2.7 [-6.7, +0.1] | -2.9 [-7.1, +0.7] | -2.4 [-8.1, +0.3] | pi0 -2.8 [-14.3, +1.5]; OpenVLA -0.0 [-15.5, +4.1]; GR00T -5.3 [-10.7, +0.3]; pi0.5-S -5.3 [-16.1, +5.8]; pi0.5-L -0.0 [-9.1, +1.2] |
| rule_rc stack evidence | -3.7 [-7.1, +0.4] | -3.0 [-7.3, +1.1] | -3.7 [-8.4, +1.0] | pi0 -6.7 [-12.8, +3.0]; OpenVLA -0.0 [-15.6, +4.2]; GR00T -5.5 [-11.5, -0.3]; pi0.5-S -6.1 [-16.3, +6.5]; pi0.5-L -0.0 [-9.1, +10.9] |
| gate+timer+composed | -1.9 [-4.5, +2.0] | -1.4 [-5.0, +2.4] | -2.0 [-5.7, +2.5] | pi0 -4.5 [-10.9, +1.5]; OpenVLA -0.0 [-10.1, +6.6]; GR00T -3.7 [-6.7, +0.3]; pi0.5-S -1.3 [-10.8, +8.9]; pi0.5-L -0.0 [-0.8, +10.4] |
| rule_rc composed | -2.4 [-4.7, +1.9] | -0.7 [-5.1, +2.9] | -3.1 [-6.0, +2.7] | pi0 -7.5 [-16.2, +0.8]; OpenVLA -0.0 [-9.0, +7.7]; GR00T -4.0 [-7.8, -0.1]; pi0.5-S -0.4 [-9.5, +10.3]; pi0.5-L -0.0 [-0.8, +10.4] |
| timer+composed (no gate) | -7.6 [-14.6, +1.9] | -6.5 [-14.6, +2.5] | -8.2 [-15.9, +3.4] | pi0 -10.1 [-49.5, +11.5]; OpenVLA -0.1 [-21.4, +14.6]; GR00T -5.2 [-9.8, -0.6]; pi0.5-S -0.5 [-8.2, +11.7]; pi0.5-L -22.3 [-22.3, +10.4] |
| rule_rc timer+composed no gate | -7.5 [-15.0, +1.9] | -5.9 [-14.9, +2.6] | -8.5 [-16.3, +3.5] | pi0 -9.8 [-48.4, +6.6]; OpenVLA -0.1 [-20.6, +12.7]; GR00T -5.1 [-11.7, -2.2]; pi0.5-S -0.1 [-9.0, +11.7]; pi0.5-L -22.3 [-22.3, +21.4] |
| rule_rc ActProbe | -0.1 [-1.6, +1.2] | -0.1 [-2.4, +1.7] | -0.0 [-2.0, +1.7] | pi0 -0.6 [-4.9, +1.1]; OpenVLA +0.0 [-5.1, +2.4]; GR00T -0.2 [-2.6, +0.1]; pi0.5-S +0.3 [-2.7, +5.7]; pi0.5-L +0.0 [-0.0, +4.6] |

### seen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer | 0.0→52.3 4.7→59.4 4.7→59.4 12.1→68.2 | 4.5→17.0 4.5→17.0 12.5→34.0 12.5→34.0 | 1.1→8.9 4.4→28.9 9.5→43.9 14.5→54.9 | 1.0→4.7 2.0→6.9 2.0→6.9 14.3→39.3 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| gate+timer+STAC | 0.0→52.3 4.7→59.4 8.4→68.5 17.8→77.7 | 4.5→17.0 4.5→17.0 17.0→40.1 17.0→40.3 | 1.4→10.7 5.1→33.4 10.9→47.3 15.4→58.7 | 1.0→4.7 6.3→31.5 9.7→39.4 17.0→53.7 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| rule_rc STAC | 0.0→52.3 4.7→59.4 12.1→66.8 19.6→76.4 | 4.5→17.0 4.5→17.0 17.0→40.1 17.0→40.7 | 1.8→11.3 4.9→33.3 11.0→49.0 16.2→60.0 | 1.0→4.7 6.3→31.5 9.7→39.4 16.7→52.0 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| gate+timer+stack evidence | 0.0→52.3 4.7→59.4 8.4→68.1 15.0→76.9 | 4.5→17.0 4.5→17.0 20.5→48.9 25.0→55.5 | 1.5→10.7 5.4→33.5 10.0→48.6 15.2→60.0 | 1.0→4.7 5.0→26.7 10.0→39.9 17.0→53.7 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| rule_rc stack evidence | 0.0→52.3 4.7→59.4 13.1→66.8 19.6→76.5 | 4.5→17.0 4.5→17.0 19.3→48.5 25.0→55.5 | 1.9→12.3 5.5→33.8 10.0→49.0 16.1→61.2 | 1.0→4.7 5.0→26.7 10.0→39.9 17.0→52.3 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| gate+timer+composed | 0.0→52.3 4.7→59.4 7.5→65.0 13.1→75.5 | 4.5→17.0 4.5→17.0 17.0→49.0 19.3→52.5 | 1.6→13.1 5.3→35.7 9.9→48.7 14.9→61.3 | 1.0→4.7 4.0→26.2 9.3→44.3 15.7→51.2 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| rule_rc composed | 0.0→52.3 4.7→59.4 11.2→65.2 20.6→78.8 | 4.5→17.0 4.5→17.0 17.0→49.0 20.5→55.4 | 1.6→13.1 5.3→35.7 10.0→49.4 14.9→61.3 | 1.0→4.7 4.7→34.2 9.7→44.1 16.3→52.8 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| timer+composed (no gate) | 0.0→0.0 0.0→0.0 6.5→61.3 9.3→66.3 | 0.0→0.0 0.0→0.0 15.9→45.1 18.2→48.9 | 1.1→8.1 4.0→32.2 9.6→45.5 14.5→55.6 | 0.0→0.0 2.3→22.3 8.0→41.2 11.0→45.7 | 0.0→0.0 0.0→0.0 0.0→0.0 0.0→0.0 |
| rule_rc timer+composed no gate | 0.0→0.0 0.0→0.0 6.5→61.3 12.1→68.6 | 0.0→0.0 0.0→0.0 15.9→45.1 19.3→51.5 | 1.1→8.1 4.0→32.2 9.6→45.5 14.5→55.6 | 0.0→0.0 3.7→31.3 9.0→41.5 11.7→45.6 | 0.0→0.0 0.0→0.0 0.0→0.0 0.0→0.0 |
| gate+timer+ActProbe | 0.0→52.3 4.7→59.4 7.8→70.6 14.6→79.5 | 4.5→17.0 4.5→17.0 17.4→48.6 20.1→62.4 | 1.4→13.9 5.2→38.6 11.0→54.3 15.4→65.8 | 1.0→4.7 5.4→32.1 9.2→45.4 17.2→54.9 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |
| rule_rc ActProbe | 0.0→52.3 4.7→59.4 8.1→70.1 14.6→79.3 | 4.5→17.0 4.5→17.0 17.4→48.6 20.1→62.4 | 1.4→13.9 5.4→38.0 11.0→54.3 15.4→65.8 | 1.0→4.7 5.8→36.1 9.2→46.1 17.2→55.7 | 8.6→26.7 8.6→26.7 8.6→26.7 14.3→35.5 |

### seen: per-task false-alarm sd / worst task of each alarm at alpha = 0.15 (development halves)

| alarm | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| gate+timer+STAC | 14.7 / 33.3 | 9.4 / 25.0 | 21.4 / 63.4 | 17.5 / 66.7 | 15.3 / 30.0 | 15.6 / 43.7 |
| gate+timer+stack evidence | 11.6 / 33.3 | 7.1 / 20.0 | 17.2 / 53.8 | 17.5 / 66.7 | 15.6 / 30.0 | 13.8 / 40.8 |
| gate+timer+composed | 23.8 / 63.6 | 14.9 / 42.9 | 38.6 / 100.0 | 23.0 / 75.0 | 18.0 / 40.0 | 23.7 / 64.3 |
| timer+composed (no gate) | 23.8 / 63.6 | 14.9 / 42.9 | 38.6 / 100.0 | 23.0 / 75.0 | 18.0 / 40.0 | 23.7 / 64.3 |
| gate+timer+ActProbe | 26.8 / 72.7 | 17.2 / 47.6 | 37.7 / 100.0 | 26.1 / 79.6 | 14.2 / 26.7 | 24.4 / 65.3 |

### unseen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -4.5 [-10.7, -1.7] | -5.4 [-10.6, -1.0] | -4.6 [-12.4, -1.6] | pi0 -1.2 [-6.4, +3.7]; OpenVLA +1.6 [-10.2, +4.0]; GR00T -8.1 [-23.3, -0.8]; pi0.5-S -14.2 [-24.7, -2.6]; pi0.5-L -0.6 [-21.4, +3.3] |
| rule_rc STAC | +0.5 [-0.7, +2.6] | +0.6 [-1.5, +3.0] | +0.8 [-1.2, +3.6] | pi0 -0.6 [-2.8, +3.8]; OpenVLA -0.6 [-2.3, +2.2]; GR00T -0.3 [-1.6, +2.2]; pi0.5-S -0.3 [-1.4, +2.7]; pi0.5-L +4.5 [-2.2, +10.8] |
| gate+timer+stack evidence | +0.7 [-2.2, +2.4] | +0.4 [-2.8, +2.3] | +1.0 [-2.5, +3.0] | pi0 -1.0 [-4.2, +3.2]; OpenVLA +0.2 [-3.1, +5.0]; GR00T -0.0 [-1.3, +1.4]; pi0.5-S -1.2 [-3.6, +0.7]; pi0.5-L +5.8 [-5.8, +11.6] |
| rule_rc stack evidence | +0.3 [-2.2, +1.6] | +0.5 [-2.7, +2.1] | +0.5 [-2.8, +2.2] | pi0 -1.1 [-3.9, +3.2]; OpenVLA +0.5 [-4.8, +5.1]; GR00T -0.9 [-2.2, +1.8]; pi0.5-S -1.2 [-3.8, +2.0]; pi0.5-L +4.2 [-8.1, +5.0] |
| gate+timer+composed | -0.8 [-4.2, +0.1] | -0.7 [-3.9, +1.0] | -1.3 [-5.3, +1.0] | pi0 -0.8 [-6.8, +2.2]; OpenVLA -0.1 [-5.7, +3.0]; GR00T +0.6 [-1.1, +1.9]; pi0.5-S -3.0 [-6.4, -0.7]; pi0.5-L -0.6 [-11.5, +2.6] |
| rule_rc composed | -1.6 [-3.7, +0.9] | -1.1 [-3.7, +1.5] | -2.1 [-4.4, +1.3] | pi0 -1.1 [-6.5, +2.8]; OpenVLA -0.7 [-6.3, +2.2]; GR00T -0.4 [-2.1, +2.3]; pi0.5-S -3.9 [-7.1, +0.8]; pi0.5-L -2.1 [-10.7, +8.1] |
| timer+composed (no gate) | -0.8 [-4.2, +0.1] | -0.7 [-3.9, +1.0] | -1.3 [-5.3, +1.0] | pi0 -0.8 [-6.8, +2.2]; OpenVLA -0.1 [-5.7, +3.0]; GR00T +0.6 [-1.1, +1.9]; pi0.5-S -3.0 [-6.4, -0.7]; pi0.5-L -0.6 [-11.5, +2.6] |
| rule_rc timer+composed no gate | -1.6 [-3.7, +0.9] | -1.1 [-3.7, +1.5] | -2.1 [-4.4, +1.3] | pi0 -1.1 [-6.5, +2.8]; OpenVLA -0.7 [-6.3, +2.2]; GR00T -0.4 [-2.1, +2.3]; pi0.5-S -3.9 [-7.1, +0.8]; pi0.5-L -2.1 [-10.7, +8.1] |
| gate+timer+ActProbe | +14.7 [+4.2, +17.9] | +12.2 [+3.0, +16.8] | +17.2 [+5.0, +19.9] | pi0 +17.0 [-0.3, +38.6]; OpenVLA +20.3 [+1.7, +24.3]; GR00T +11.9 [+5.2, +17.0]; pi0.5-S +8.6 [+0.4, +15.5]; pi0.5-L +15.5 [-15.2, +23.3] |
| rule_rc ActProbe | +13.7 [+4.7, +17.7] | +10.6 [+2.8, +16.4] | +16.9 [+5.8, +20.0] | pi0 +13.6 [-1.2, +38.5]; OpenVLA +20.0 [+2.9, +23.7]; GR00T +11.9 [+4.9, +16.8]; pi0.5-S +7.8 [-0.6, +16.0]; pi0.5-L +15.1 [-14.7, +23.3] |

### unseen: Δ against `gate+timer+ActProbe` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -19.2 [-23.9, -11.1] | -17.6 [-22.6, -9.0] | -21.9 [-26.4, -12.3] | pi0 -18.1 [-38.7, -2.2]; OpenVLA -18.7 [-25.4, -6.0]; GR00T -19.9 [-32.0, -11.6]; pi0.5-S -22.8 [-35.5, -6.2]; pi0.5-L -16.2 [-21.7, +0.0] |
| gate+timer+STAC | -14.7 [-17.9, -4.2] | -12.2 [-16.8, -3.0] | -17.2 [-19.9, -5.0] | pi0 -17.0 [-38.6, +0.3]; OpenVLA -20.3 [-24.3, -1.7]; GR00T -11.9 [-17.0, -5.2]; pi0.5-S -8.6 [-15.5, -0.4]; pi0.5-L -15.5 [-23.3, +15.2] |
| rule_rc STAC | -14.1 [-17.4, -3.9] | -11.6 [-16.3, -2.5] | -16.4 [-19.2, -4.8] | pi0 -17.6 [-39.9, +0.9]; OpenVLA -20.9 [-24.6, -2.8]; GR00T -12.1 [-16.2, -5.5]; pi0.5-S -8.9 [-15.8, +0.9]; pi0.5-L -11.1 [-21.1, +15.7] |
| gate+timer+stack evidence | -13.9 [-17.8, -5.1] | -11.8 [-16.9, -3.8] | -16.2 [-19.7, -5.7] | pi0 -18.0 [-39.2, -1.8]; OpenVLA -20.1 [-23.1, -3.2]; GR00T -11.9 [-17.1, -5.0]; pi0.5-S -9.8 [-17.9, -0.9]; pi0.5-L -9.7 [-21.1, +12.9] |
| rule_rc stack evidence | -14.4 [-17.8, -5.3] | -11.7 [-16.9, -3.7] | -16.7 [-19.9, -6.1] | pi0 -18.1 [-39.6, -1.7]; OpenVLA -19.8 [-23.2, -4.2]; GR00T -12.8 [-17.3, -5.6]; pi0.5-S -9.8 [-18.0, -0.2]; pi0.5-L -11.4 [-21.1, +12.9] |
| gate+timer+composed | -15.5 [-19.3, -6.9] | -12.9 [-18.3, -4.9] | -18.5 [-21.5, -8.4] | pi0 -17.8 [-40.3, -1.7]; OpenVLA -20.4 [-24.9, -3.7]; GR00T -11.3 [-16.2, -4.9]; pi0.5-S -11.6 [-19.8, -3.1]; pi0.5-L -16.2 [-27.1, +4.7] |
| rule_rc composed | -16.3 [-19.0, -6.5] | -13.3 [-17.8, -4.9] | -19.3 [-21.4, -7.4] | pi0 -18.1 [-39.9, -2.2]; OpenVLA -21.0 [-25.6, -4.4]; GR00T -12.2 [-16.0, -5.6]; pi0.5-S -12.5 [-20.6, -1.6]; pi0.5-L -17.6 [-22.7, +8.9] |
| timer+composed (no gate) | -15.5 [-19.3, -6.9] | -12.9 [-18.3, -4.9] | -18.5 [-21.5, -8.4] | pi0 -17.8 [-40.3, -1.7]; OpenVLA -20.4 [-24.9, -3.7]; GR00T -11.3 [-16.2, -4.9]; pi0.5-S -11.6 [-19.8, -3.1]; pi0.5-L -16.2 [-27.1, +4.7] |
| rule_rc timer+composed no gate | -16.3 [-19.0, -6.5] | -13.3 [-17.8, -4.9] | -19.3 [-21.4, -7.4] | pi0 -18.1 [-39.9, -2.2]; OpenVLA -21.0 [-25.6, -4.4]; GR00T -12.2 [-16.0, -5.6]; pi0.5-S -12.5 [-20.6, -1.6]; pi0.5-L -17.6 [-22.7, +8.9] |
| rule_rc ActProbe | -1.0 [-1.7, +2.5] | -1.6 [-2.5, +2.5] | -0.3 [-2.1, +3.4] | pi0 -3.4 [-4.3, +0.9]; OpenVLA -0.3 [-2.5, +1.9]; GR00T +0.0 [-1.4, +0.2]; pi0.5-S -0.8 [-2.3, +1.9]; pi0.5-L -0.4 [-4.7, +14.5] |

### unseen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer | 0.0→0.0 2.8→17.5 6.1→32.4 8.5→35.8 | 0.0→0.0 4.3→7.2 5.3→10.9 10.2→18.0 | 0.4→1.6 3.4→9.5 7.0→23.1 12.2→37.0 | 0.9→1.2 2.2→5.8 6.7→13.3 13.8→23.9 | 0.0→0.0 0.0→0.0 0.0→0.0 16.9→28.5 |
| gate+timer+STAC | 0.0→0.0 3.3→18.1 9.4→36.9 10.8→38.9 | 0.0→0.0 5.9→8.2 11.2→19.0 14.4→20.3 | 0.9→10.0 4.5→27.4 10.0→39.3 15.1→45.8 | 0.9→1.2 4.6→24.1 9.1→33.0 13.7→37.4 | 0.0→0.0 0.0→0.0 0.0→0.0 20.8→32.6 |
| rule_rc STAC | 0.0→0.0 4.2→21.6 9.4→36.9 11.3→39.2 | 0.0→0.0 5.9→8.2 12.3→19.4 13.4→23.6 | 0.9→10.5 4.9→29.3 10.3→39.6 14.9→45.8 | 0.9→1.2 4.6→24.1 9.1→31.9 14.1→37.6 | 0.0→0.0 0.0→0.0 0.0→0.0 15.6→35.7 |
| gate+timer+stack evidence | 0.0→0.0 3.3→17.7 10.8→36.3 12.7→38.2 | 0.0→0.0 5.9→8.2 9.6→16.7 12.8→19.5 | 0.9→8.1 4.6→28.1 9.4→38.4 14.8→45.4 | 0.9→1.2 4.6→22.9 9.2→31.5 14.0→35.6 | 0.0→0.0 0.0→0.0 0.0→0.0 13.0→32.1 |
| rule_rc stack evidence | 0.0→0.0 3.8→22.1 10.8→36.3 12.7→38.2 | 0.0→0.0 5.9→8.2 10.7→17.7 11.8→23.6 | 0.9→9.2 4.8→28.7 9.6→38.6 14.8→45.4 | 0.9→1.2 4.6→22.9 9.2→31.5 15.0→36.0 | 0.0→0.0 0.0→0.0 0.0→0.0 15.6→35.1 |
| gate+timer+composed | 0.0→0.0 2.8→17.5 9.9→35.2 10.8→37.7 | 0.0→0.0 6.4→8.1 9.1→15.8 12.8→18.2 | 0.8→8.6 4.8→29.2 9.7→39.5 15.8→46.3 | 0.9→1.2 3.7→20.7 10.1→28.4 14.6→33.8 | 0.0→0.0 0.0→0.0 0.0→0.0 19.5→28.8 |
| rule_rc composed | 0.0→0.0 3.3→21.0 9.9→35.2 10.8→37.7 | 0.0→0.0 6.4→8.1 9.1→15.8 13.4→19.9 | 0.7→8.6 5.1→29.9 9.9→39.2 15.8→46.3 | 0.9→1.2 4.0→20.5 9.8→28.1 15.0→33.6 | 0.0→0.0 0.0→0.0 0.0→0.0 20.8→30.3 |
| timer+composed (no gate) | 0.0→0.0 2.8→17.5 9.9→35.2 10.8→37.7 | 0.0→0.0 6.4→8.1 9.1→15.8 12.8→18.2 | 0.8→8.6 4.8→29.2 9.7→39.5 15.8→46.3 | 0.9→1.2 3.7→20.7 10.1→28.4 14.6→33.8 | 0.0→0.0 0.0→0.0 0.0→0.0 19.5→28.8 |
| rule_rc timer+composed no gate | 0.0→0.0 3.3→21.0 9.9→35.2 10.8→37.7 | 0.0→0.0 6.4→8.1 9.1→15.8 13.4→19.9 | 0.7→8.6 5.1→29.9 9.9→39.2 15.8→46.3 | 0.9→1.2 4.0→20.5 9.8→28.1 15.0→33.6 | 0.0→0.0 0.0→0.0 0.0→0.0 20.8→30.3 |
| gate+timer+ActProbe | 0.0→0.0 3.4→28.8 6.7→54.1 13.1→63.8 | 0.0→0.0 3.0→18.9 6.6→30.8 10.0→44.1 | 0.7→14.1 4.6→39.1 9.5→51.9 14.7→61.2 | 0.9→1.2 4.4→31.2 9.2→41.4 14.3→49.2 | 0.0→0.0 0.0→0.0 0.0→0.0 10.4→36.9 |
| rule_rc ActProbe | 0.0→0.0 3.4→28.8 6.7→54.1 13.1→63.8 | 0.0→0.0 3.2→18.4 6.6→30.8 10.0→44.1 | 0.7→14.1 4.6→39.1 9.5→51.9 14.7→61.2 | 0.9→1.2 4.4→31.0 9.3→42.4 14.2→49.3 | 0.0→0.0 0.0→0.0 0.0→0.0 13.4→37.6 |

### unseen: per-task false-alarm sd / worst task of each alarm at alpha = 0.15 (development halves)

| alarm | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| gate+timer+STAC | 16.6 / 45.9 | 10.9 / 32.0 | 18.6 / 56.9 | 18.9 / 80.6 | 7.4 / 16.7 | 14.5 / 46.4 |
| gate+timer+stack evidence | 14.1 / 40.5 | 11.0 / 28.0 | 19.2 / 61.5 | 19.6 / 83.9 | 8.2 / 16.7 | 14.4 / 46.1 |
| gate+timer+composed | 8.9 / 28.0 | 12.7 / 28.0 | 24.2 / 63.3 | 20.3 / 67.7 | 10.2 / 22.2 | 15.3 / 41.9 |
| timer+composed (no gate) | 8.9 / 28.0 | 12.7 / 28.0 | 24.2 / 63.3 | 20.3 / 67.7 | 10.2 / 22.2 | 15.3 / 41.9 |
| gate+timer+ActProbe | 24.3 / 63.5 | 33.6 / 93.3 | 36.7 / 100.0 | 25.4 / 78.1 | 19.0 / 38.9 | 27.8 / 74.8 |


## Part A.3 — POST-HOC test re-analysis (copy of frontier_test_posthoc.md; promotes nothing)


Commit f41c506. `scripts/m_frontier.py --mode test` (definitions in its docstring; DR-M5). Values: failing-attempt time saved (%) on the frontier against realised loss of successes (%); Δ = rule − reference; primary = mean over realised loss 3–12 %; [task 95 %] = task-level bootstrap of the whole procedure (2,000 draws).

## Analysis `test_posthoc`

POST-HOC re-analysis of the saved test scores of the evaluation of commit ec64ef7 (promotes nothing); roles of m_eval.py (choice on the validation splits, evaluation on the test folds).

### seen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer+ActProbe | +1.6 [-1.4, +4.5] | +1.8 [-2.3, +4.3] | +1.4 [-1.6, +5.7] | pi0 -1.6 [-5.3, +3.0]; OpenVLA +6.6 [-1.9, +15.1]; GR00T +4.8 [+2.4, +9.9]; pi0.5-S -0.1 [-4.8, +4.6]; pi0.5-L -1.4 [-11.5, +6.7] |
| gate+timer+stack evidence | +3.1 [+0.5, +6.1] | +3.2 [-0.4, +6.4] | +2.9 [+0.3, +6.3] | pi0 +0.0 [-1.2, +1.5]; OpenVLA +15.2 [+1.8, +23.0]; GR00T +2.2 [+0.5, +5.8]; pi0.5-S -0.0 [-0.2, +0.3]; pi0.5-L -1.8 [-6.7, +11.5] |
| rule_rc+d1_gbt_all_tstd | +5.0 [+0.8, +8.2] | +5.0 [-0.2, +9.3] | +4.3 [+0.4, +8.2] | pi0 -2.5 [-8.1, +1.2]; OpenVLA +21.6 [+5.8, +29.4]; GR00T +6.7 [+3.8, +9.9]; pi0.5-S +0.9 [-2.2, +6.0]; pi0.5-L -1.8 [-12.7, +12.0] |

### seen: Δ against `gate+timer+ActProbe` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer+STAC | -1.6 [-4.5, +1.4] | -1.8 [-4.3, +2.3] | -1.4 [-5.7, +1.6] | pi0 +1.6 [-3.0, +5.3]; OpenVLA -6.6 [-15.1, +1.9]; GR00T -4.8 [-9.9, -2.4]; pi0.5-S +0.1 [-4.6, +4.8]; pi0.5-L +1.4 [-6.7, +11.5] |
| gate+timer+stack evidence | +1.5 [-0.8, +4.4] | +1.4 [-1.3, +5.0] | +1.5 [-1.6, +4.5] | pi0 +1.7 [-2.6, +4.7]; OpenVLA +8.6 [+0.2, +12.3]; GR00T -2.6 [-6.0, +0.2]; pi0.5-S +0.0 [-4.7, +4.8]; pi0.5-L -0.3 [-4.0, +14.1] |
| rule_rc+d1_gbt_all_tstd | +3.3 [+0.2, +5.2] | +3.2 [+0.1, +6.7] | +2.9 [-0.9, +5.2] | pi0 -0.8 [-7.3, +1.4]; OpenVLA +15.0 [+5.3, +18.0]; GR00T +1.9 [-1.5, +3.4]; pi0.5-S +0.9 [-2.5, +7.6]; pi0.5-L -0.3 [-9.2, +10.5] |

### seen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer+ActProbe | 0.8→39.3 6.8→56.6 10.7→61.2 15.7→69.2 | 0.0→0.0 6.7→25.5 12.8→45.0 15.7→51.7 | 1.0→15.0 4.6→40.5 10.3→57.6 15.6→69.4 | 0.5→8.5 3.9→34.2 9.7→45.9 14.4→58.1 | 0.0→0.0 0.0→0.0 15.0→47.0 19.4→58.1 |
| gate+timer+STAC | 0.8→39.3 4.9→57.0 11.5→63.3 15.8→70.2 | 0.0→0.0 5.6→15.1 10.1→32.7 14.9→40.3 | 0.8→10.7 4.3→34.9 9.5→50.9 14.8→60.9 | 0.8→9.2 4.8→32.2 10.7→48.3 14.3→59.8 | 0.0→0.0 0.0→0.0 10.7→38.9 21.3→61.3 |
| gate+timer+stack evidence | 0.8→39.3 4.6→56.6 11.4→63.2 15.8→70.2 | 0.0→0.0 3.8→25.3 7.9→40.3 12.0→46.5 | 0.8→12.8 4.3→35.9 9.2→53.5 14.8→65.6 | 0.8→9.2 4.8→32.1 10.7→48.3 14.3→59.8 | 0.0→0.0 0.0→0.0 12.8→41.3 23.8→63.6 |
| rule_rc+d1_gbt_all_tstd | 0.8→39.3 5.5→55.5 10.7→61.2 15.8→69.0 | 0.0→0.0 4.2→34.0 8.3→47.6 12.6→54.5 | 1.1→20.7 4.3→41.5 9.4→57.2 15.2→69.0 | 0.4→10.3 3.5→35.0 9.2→48.0 14.8→58.3 | 0.0→0.0 0.0→0.0 10.7→38.9 26.2→63.1 |

### unseen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer+ActProbe | -1.2 [-7.0, +2.2] | -1.0 [-7.7, +2.8] | -1.3 [-7.9, +3.2] | pi0 -0.2 [-6.3, +16.4]; OpenVLA +4.9 [-3.2, +11.1]; GR00T +1.7 [-5.4, +7.3]; pi0.5-S -6.1 [-13.4, +0.3]; pi0.5-L -6.2 [-32.0, +0.2] |
| gate+timer+stack evidence | +1.8 [-0.7, +2.8] | +1.8 [-1.1, +3.2] | +2.0 [-1.5, +3.5] | pi0 +0.9 [-0.5, +3.0]; OpenVLA +5.7 [+1.0, +10.0]; GR00T +1.6 [-0.8, +3.0]; pi0.5-S -0.4 [-2.4, +0.4]; pi0.5-L +1.3 [-9.6, +3.6] |
| rule_rc+d1_gbt_all_tstd | +1.2 [-2.3, +5.0] | -0.3 [-3.9, +7.5] | +3.6 [-4.1, +6.2] | pi0 -1.7 [-7.8, +3.2]; OpenVLA +10.1 [+0.3, +17.6]; GR00T +1.1 [-5.6, +6.1]; pi0.5-S -1.6 [-10.8, +5.1]; pi0.5-L -1.9 [-10.6, +12.4] |

### unseen: Δ against `gate+timer+ActProbe` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer+STAC | +1.2 [-2.2, +7.0] | +1.0 [-2.8, +7.7] | +1.3 [-3.2, +7.9] | pi0 +0.2 [-16.4, +6.3]; OpenVLA -4.9 [-11.1, +3.2]; GR00T -1.7 [-7.3, +5.4]; pi0.5-S +6.1 [-0.3, +13.4]; pi0.5-L +6.2 [-0.2, +32.0] |
| gate+timer+stack evidence | +3.0 [-0.6, +7.5] | +2.8 [-1.4, +7.7] | +3.3 [-1.6, +8.4] | pi0 +1.2 [-14.4, +6.9]; OpenVLA +0.8 [-6.0, +9.4]; GR00T -0.1 [-5.8, +6.2]; pi0.5-S +5.8 [-0.9, +12.6]; pi0.5-L +7.4 [+1.1, +23.1] |
| rule_rc+d1_gbt_all_tstd | +2.4 [-1.6, +8.5] | +0.7 [-2.2, +9.8] | +5.0 [-3.0, +9.9] | pi0 -1.5 [-18.7, +4.1]; OpenVLA +5.2 [-2.9, +13.4]; GR00T -0.6 [-5.7, +7.5]; pi0.5-S +4.5 [-3.4, +12.7]; pi0.5-L +4.2 [-3.6, +30.1] |

### unseen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer+ActProbe | 1.1→7.0 6.5→31.8 11.7→47.0 14.7→55.2 | 1.0→2.8 5.2→17.1 13.4→35.5 18.9→42.9 | 1.6→16.9 9.7→40.7 18.7→53.8 28.0→61.3 | 0.6→9.5 7.3→31.5 14.9→40.7 21.0→45.6 | 0.0→0.0 3.8→17.9 6.8→23.8 13.9→29.9 |
| gate+timer+STAC | 1.1→7.0 4.1→27.0 8.7→39.6 11.7→42.8 | 1.0→2.8 4.5→10.1 9.0→18.2 14.6→30.9 | 1.1→12.8 4.6→29.0 10.0→39.3 14.6→45.9 | 0.7→12.7 4.4→35.5 9.0→43.0 13.3→46.4 | 0.0→0.0 4.1→20.3 7.4→35.6 13.9→43.9 |
| gate+timer+stack evidence | 1.1→7.0 3.9→27.4 8.0→39.5 11.6→43.2 | 1.0→2.8 3.4→13.8 10.1→28.6 14.2→38.2 | 1.1→13.6 6.4→35.3 13.0→46.6 20.3→54.4 | 0.7→12.7 4.6→35.5 9.6→43.0 13.8→46.4 | 0.0→0.0 4.1→19.9 6.6→35.9 13.9→43.8 |
| rule_rc+d1_gbt_all_tstd | 1.1→7.0 5.7→25.5 8.7→40.1 14.2→43.2 | 1.0→2.8 9.3→32.5 19.2→48.4 26.3→53.9 | 1.3→17.1 10.2→42.3 17.1→53.1 24.3→59.4 | 0.7→11.9 5.9→37.9 14.3→47.7 20.1→52.1 | 0.0→0.0 13.9→22.9 9.8→37.6 18.0→56.9 |


## Part B — ablations (copy of ablation_v3.md)


Commit ba76c62. `scripts/m_ablation_report.py`. Differences to the full stack (`abl_full`, bit-identical to stack_shrunk); [task 95 %] = paired task-level bootstrap (2,000 draws). Means over the five settings. `·` = interval includes 0 (the data cannot distinguish the row from the full stack).

| ablation | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen dec10 | unseen dec10 |
|---|---|---|---|---|---|---|
| full stack (absolute) | 69.3 | 67.0 | 82.7 | 68.3 | 49.9 | 32.1 |
| members: without STAC-Single (`abl_no_stac`) | -4.4 [-7.2, -1.9] | -5.0 [-8.2, -2.5] | -1.4 [-4.0, +0.0] · | -4.2 [-8.8, -1.4] | -0.1 [-5.1, +5.4] · | -5.7 [-8.1, -3.5] |
| members: without the boosted member (`abl_no_gbt`) | -3.7 [-6.0, -1.4] | -1.3 [-3.5, +1.0] · | -2.2 [-4.1, -1.0] | -0.8 [-3.1, +1.3] · | -1.5 [-3.0, +0.1] · | -0.6 [-1.7, +0.2] · |
| members: without the self-referenced member (`abl_no_d7`) | +0.5 [+0.1, +0.9] | -0.0 [-0.8, +0.7] · | +0.1 [-0.1, +0.4] · | +0.2 [-0.7, +1.1] · | +1.0 [-0.2, +2.3] · | +0.9 [+0.5, +1.5] |
| member alone: STAC-Single (`ref_stac`) | -3.4 [-5.8, -0.9] | -0.8 [-3.1, +1.5] · | -15.4 [-20.0, -9.0] | -2.0 [-5.1, +1.5] · | -1.1 [-2.3, +0.3] · | -0.3 [-1.3, +0.5] · |
| member alone: boosted (all features) (`d1_gbt_all_tstd`) | -5.6 [-8.8, -3.0] | -6.4 [-9.9, -2.8] | -2.0 [-5.1, -0.7] | -3.1 [-7.6, -0.1] | +2.3 [-0.3, +5.0] · | -3.3 [-5.7, -1.4] |
| member alone: self-referenced (`d7_self_tce`) | -9.7 [-13.8, -5.6] | -7.2 [-11.3, -3.2] | -4.7 [-8.0, -2.9] | -9.0 [-14.5, -2.8] | -4.3 [-9.1, +0.7] · | -7.0 [-10.1, -4.3] |
| shrinkage off (lambda = 0) (`abl_lam0`) | -0.1 [-1.5, +1.5] · | -0.4 [-1.3, +0.5] · | +0.0 [-0.9, +0.8] · | -0.1 [-1.3, +0.7] · | +1.4 [-1.4, +4.3] · | -0.6 [-1.3, +0.3] · |
| STAC-only weights (lambda -> inf) (`abl_laminf`) | -3.4 [-5.8, -0.9] | -0.8 [-3.1, +1.5] · | -2.0 [-4.0, -0.8] | -0.3 [-2.5, +2.0] · | -1.1 [-2.3, +0.3] · | -0.3 [-1.3, +0.5] · |
| weights by pooled loss instead of same-task ranking (`abl_pooledw`) | +0.4 [-0.2, +1.0] · | -0.2 [-1.3, +0.9] · | +0.1 [-0.2, +0.5] · | +0.4 [-0.9, +1.7] · | +0.6 [-0.6, +1.8] · | -0.0 [-0.8, +0.4] · |
| boosted member on two features (`abl_gbt2`) | +0.1 [-1.2, +1.6] · | -0.0 [-1.6, +1.6] · | -0.4 [-1.1, +0.6] · | +1.2 [-0.7, +2.6] · | -0.1 [-1.1, +1.0] · | -0.5 [-1.3, +0.1] · |
| prior: none (`abl_prior_none`) | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | -9.5 [-12.3, -5.4] | -1.1 [-3.8, +1.7] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · |
| prior: per-task rate without shrinkage (`abl_prior_raw`) | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | -0.2 [-0.4, +0.2] · | -1.1 [-3.8, +1.7] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · |
| prior: kernel prior also on seen tasks (`abl_prior_kernel`) | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | -1.4 [-2.6, -0.7] | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · |

Per-setting differences (same-task q .25, seen): see ablation_v3.csv.

## Part C — Table-1 protocol (copy of eval_table1/m_eval_table1.md)


Commit **588480b**. `scripts/m_eval_table1.py` (protocol in its docstring). Values x100. Paper metric = the release's official score() (pooled AUROC, window q .25 of the test partition's longest episode per task), mean over the three runs; same-task AUROC pooled over the runs by pairs. Δ: [episodes] [tasks] 95 % bootstrap; published: difference of means only.

## Per cell

| cell | metric | stack_shrunk (seeds) | ActProbe retrained (J1) | published | STAC-Single | lookup | Δ retrained [ep] [task] | Δ published |
|---|---|---|---|---|---|---|---|---|
| pi0 seen | paper (composed) | 80.8 (81.0, 80.8, 80.8) | 79.7 | 80.1 | 64.6 | 78.1 | +1.1 [-1.2, +3.8] [-2.3, +5.2] | +0.7 |
| pi0 seen | paper (evidence) | 66.0 (67.1, 65.4, 65.6) | 79.7 |  | 64.6 | 78.1 | -13.7 [-20.6, -6.7] [-26.2, -0.1] |  |
| pi0 seen | same-task q .25 | 58.9 (59.4, 58.6, 58.6) | 62.9 |  | 58.6 | 50.0 | -4.0 [-16.7, +8.2] [-14.3, +9.5] |  |
| pi0 seen | same-task q .50 | 80.1 (80.1, 80.1, 80.1) | 70.5 |  | 80.1 | 50.0 | +9.6 [-2.5, +24.0] [+0.2, +25.4] |  |
| pi0 unseen | paper (composed) | 70.6 (71.9, 70.3, 69.5) | 71.0 | 71.4 | 65.0 | 50.0 | -0.4 [-4.9, +4.4] [-9.0, +12.5] | -0.8 |
| pi0 unseen | paper (evidence) | 53.3 (55.7, 53.4, 50.9) | 71.0 |  | 65.0 | 50.0 | -17.7 [-26.0, -9.0] [-33.8, +13.6] |  |
| pi0 unseen | same-task q .25 | 57.8 (61.3, 58.1, 54.0) | 57.6 |  | 69.0 | 50.0 | +0.2 [-9.0, +9.5] [-8.7, +23.0] |  |
| pi0 unseen | same-task q .50 | 67.8 (68.0, 67.3, 68.2) | 62.7 |  | 73.8 | 50.0 | +5.1 [-3.4, +15.2] [-0.6, +14.2] |  |
| OpenVLA seen | paper (composed) | 78.8 (78.2, 79.0, 79.4) | 75.3 | 76.3 | 49.4 | 65.3 | +3.6 [-0.3, +7.8] [-2.2, +9.8] | +2.5 |
| OpenVLA seen | paper (evidence) | 74.1 (73.6, 73.9, 75.0) | 75.3 |  | 49.4 | 65.3 | -1.1 [-8.3, +6.6] [-11.4, +9.8] |  |
| OpenVLA seen | same-task q .25 | 74.4 (72.9, 73.5, 76.7) | 70.5 |  | 55.4 | 50.0 | +3.9 [-5.0, +13.5] [-11.7, +21.3] |  |
| OpenVLA seen | same-task q .50 | 80.2 (79.7, 78.5, 82.5) | 75.7 |  | 39.7 | 50.0 | +4.5 [-5.8, +14.3] [-0.4, +10.6] |  |
| OpenVLA unseen | paper (composed) | 79.0 (77.0, 79.9, 80.1) | 74.9 | 73.8 | 61.9 | 50.0 | +4.1 [-1.0, +9.3] [-8.6, +17.5] | +5.2 |
| OpenVLA unseen | paper (evidence) | 76.5 (74.2, 77.4, 78.0) | 74.9 |  | 61.9 | 50.0 | +1.7 [-4.1, +7.3] [-8.6, +17.1] |  |
| OpenVLA unseen | same-task q .25 | 75.5 (73.6, 76.6, 76.5) | 67.5 |  | 62.6 | 50.0 | +8.1 [+1.3, +14.5] [-9.5, +23.5] |  |
| OpenVLA unseen | same-task q .50 | 76.4 (74.2, 78.3, 76.6) | 74.8 |  | 58.5 | 50.0 | +1.6 [-5.5, +8.5] [-17.2, +13.1] |  |
| GR00T seen | paper (composed) | 83.6 (83.6, 83.7, 83.6) | 81.9 | 77.4 | 73.6 | 78.9 | +1.7 [+0.9, +2.5] [+0.5, +3.4] | +6.2 |
| GR00T seen | paper (evidence) | 77.1 (77.0, 77.3, 77.0) | 81.9 |  | 73.6 | 78.9 | -4.8 [-7.0, -2.7] [-8.1, -0.5] |  |
| GR00T seen | same-task q .25 | 70.7 (70.1, 70.8, 71.2) | 63.7 |  | 64.9 | 50.0 | +6.9 [+4.1, +9.9] [+1.1, +11.6] |  |
| GR00T seen | same-task q .50 | 72.5 (72.8, 73.1, 71.7) | 67.0 |  | 64.3 | 50.0 | +5.5 [+0.8, +9.8] [-6.3, +12.4] |  |
| GR00T unseen | paper (composed) | 71.8 (71.4, 71.9, 72.1) | 63.4 | 76.3 | 73.8 | 50.0 | +8.4 [+6.9, +9.9] [-4.8, +26.7] | -4.5 |
| GR00T unseen | paper (evidence) | 75.0 (74.3, 75.1, 75.6) | 63.4 |  | 73.8 | 50.0 | +11.6 [+9.8, +13.3] [-2.4, +29.1] |  |
| GR00T unseen | same-task q .25 | 66.6 (65.9, 66.1, 67.9) | 62.7 |  | 62.6 | 50.0 | +3.9 [+1.9, +5.9] [+0.1, +6.8] |  |
| GR00T unseen | same-task q .50 | 66.4 (66.5, 65.2, 67.5) | 63.6 |  | 62.3 | 50.0 | +2.8 [+0.1, +5.3] [-3.5, +9.5] |  |
| pi0.5-S seen | paper (composed) | 70.4 (70.4, 70.3, 70.4) | 69.0 | 70.0 | 62.9 | 68.2 | +1.4 [-1.5, +4.6] [-1.9, +4.5] | +0.4 |
| pi0.5-S seen | paper (evidence) | 62.7 (62.8, 62.4, 62.9) | 69.0 |  | 62.9 | 68.2 | -6.2 [-11.0, -1.5] [-13.1, -0.1] |  |
| pi0.5-S seen | same-task q .25 | 65.1 (65.3, 64.3, 65.5) | 61.9 |  | 65.0 | 50.0 | +3.2 [-3.5, +10.2] [-5.5, +12.8] |  |
| pi0.5-S seen | same-task q .50 | 73.1 (73.1, 74.0, 72.1) | 60.6 |  | 72.1 | 50.0 | +12.5 [-2.0, +26.5] [+3.8, +20.9] |  |
| pi0.5-S unseen | paper (composed) | 72.1 (72.1, 72.2, 72.1) | 74.2 | 73.8 | 69.1 | 50.0 | -2.1 [-6.6, +2.7] [-15.4, +6.8] | -1.7 |
| pi0.5-S unseen | paper (evidence) | 69.0 (69.0, 69.1, 69.0) | 74.2 |  | 69.1 | 50.0 | -5.2 [-10.7, +0.4] [-21.6, +6.8] |  |
| pi0.5-S unseen | same-task q .25 | 74.1 (73.8, 74.4, 74.0) | 69.1 |  | 74.3 | 50.0 | +5.0 [+1.0, +9.2] [-1.9, +11.8] |  |
| pi0.5-S unseen | same-task q .50 | 80.3 (80.1, 80.4, 80.4) | 76.2 |  | 80.4 | 50.0 | +4.0 [-6.9, +14.6] [-10.5, +17.0] |  |
| pi0.5-L seen | paper (composed) | 81.9 (81.4, 82.1, 82.1) | 82.9 | 82.7 | 81.0 | 69.4 | -1.0 [-4.3, +2.0] [-7.7, +2.5] | -0.8 |
| pi0.5-L seen | paper (evidence) | 80.1 (80.4, 79.2, 80.6) | 82.9 |  | 81.0 | 69.4 | -2.8 [-9.4, +3.6] [-12.4, +5.8] |  |
| pi0.5-L seen | same-task q .25 | 77.4 (77.1, 77.4, 77.8) | 81.7 |  | 78.5 | 50.0 | -4.3 [-12.6, +2.6] [-11.0, +6.2] |  |
| pi0.5-L seen | same-task q .50 | 85.7 (85.7, 85.7, 85.7) | 85.7 |  | 85.7 | 50.0 | +0.0 [-25.0, +20.4] [-20.0, +11.1] |  |

## Means over the cells

| metric | stack_shrunk | ActProbe retrained | published (paper metric) | Δ retrained [ep] [task] | Δ published | cells ahead of retrained | cells ahead of published |
|---|---|---|---|---|---|---|---|
| paper (composed) | 76.6 | 74.7 | 75.8 | +1.9 [+0.7, +3.1] [-1.0, +5.0] | +0.8 | 6 of 9 | 5 of 9 |
| paper (evidence) | 70.4 | 74.7 |  | -4.3 [-6.1, -2.2] [-7.7, +1.5] |  | 2 of 9 |  |
| same-task q .25 | 68.9 | 66.4 |  | +2.5 [-0.0, +5.0] [-0.9, +6.7] |  | 7 of 9 |  |
| same-task q .50 | 75.8 | 70.8 |  | +5.1 [+1.2, +9.0] [+1.2, +8.5] |  | 8 of 9 |  |

## Alarms at alpha = 0.15: per-task false-alarm sd / worst task (global threshold from the validation successes)

| cell | stack_shrunk | ActProbe | STAC-Single |
|---|---|---|---|
| pi0 seen | 12.1 / 31.1 | 32.8 / 100.0 | 11.4 / 26.7 |
| pi0 unseen | 15.5 / 36.7 | 34.6 / 69.4 | 23.6 / 50.0 |
| OpenVLA seen | 7.9 / 23.3 | 30.9 / 100.0 | 12.8 / 33.3 |
| OpenVLA unseen | 9.5 / 25.8 | 6.3 / 16.7 | 12.9 / 36.7 |
| GR00T seen | 13.7 / 49.4 | 37.3 / 100.0 | 22.3 / 72.2 |
| GR00T unseen | 22.3 / 83.8 | 39.5 / 100.0 | 19.8 / 63.6 |
| pi0.5-S seen | 18.7 / 71.4 | 28.6 / 100.0 | 18.7 / 71.4 |
| pi0.5-S unseen | 23.6 / 75.6 | 30.6 / 100.0 | 23.4 / 75.6 |
| pi0.5-L seen | 11.9 / 31.5 | 22.1 / 50.0 | 10.9 / 22.2 |
| seen mean | 12.9 | 30.3 | 15.2 |

## Q40 laid out as numbers (the lead writes the verdict)

(a) composed paper metric, mean of the nine cells − retrained ActProbe: +1.9 [task -1.0, +5.0] (registered +2 to +5, task interval excluding 0)
(b) against the published numbers: +0.8 on the nine-cell mean; ahead in 5 of 9 cells; GR00T unseen -4.5 (registered 0 to +4, >= 6 of 9 ahead, behind on GR00T unseen)
(c) same-task q .25, mean of nine − retrained ActProbe: +2.5 [task -0.9, +6.7]; ahead in 7 of 9 cells (registered +3 to +8, >= 8 of 9)
(d) per-task false-alarm sd at alpha 0.15, seen cells: stack_shrunk 12.9 vs ActProbe 30.3 (ratio 0.42; registered <= 0.5)

