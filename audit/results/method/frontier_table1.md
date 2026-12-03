# Decision-value frontiers on the saved scores of the Table-1 run (commit 588480b; no new fit; Q43)

Commit ab477ff. `scripts/m_frontier.py --mode table1` (definitions in its docstring; DR-M5). Values: failing-attempt time saved (%) on the frontier against realised loss of successes (%); Δ = rule − reference; primary = mean over realised loss 3–12 %; [task 95 %] = task-level bootstrap of the whole procedure (2,000 draws).

## Analysis `table1`

Saved scores of the Table-1 run (commit 588480b; no new fit): the nine cells, three released partitions each; for every budget the rule's parameters are chosen on the partition's VALIDATION split (leave-one-out for calibration successes), evaluated on its TEST split; the three partitions' counts summed. stack_shrunk: mean of the three seeds' frontiers; ActProbe: the J1 valid tree (one seed per partition); STAC-Single training-free. Bootstrap: tasks of the test partitions resampled (2,000 draws), the choice repeated per draw. Coverage (largest realised loss of the frontier, %) per rule: pi0 seen: gate+timer 15.1, gate+timer+ActProbe 12.9, gate+timer+STAC 13.4, gate+timer+stack evidence 13.6; pi0 unseen: gate+timer 7.2, gate+timer+ActProbe 10.7, gate+timer+STAC 8.3, gate+timer+stack evidence 8.7; OpenVLA seen: gate+timer 14.7, gate+timer+ActProbe 16.0, gate+timer+STAC 14.7, gate+timer+stack evidence 15.4; OpenVLA unseen: gate+timer 6.0, gate+timer+ActProbe 6.0, gate+timer+STAC 10.6, gate+timer+stack evidence 12.1; GR00T seen: gate+timer 15.2, gate+timer+ActProbe 16.4, gate+timer+STAC 15.7, gate+timer+stack evidence 15.5; GR00T unseen: gate+timer 11.3, gate+timer+ActProbe 22.3, gate+timer+STAC 12.8, gate+timer+stack evidence 14.0; pi0.5-S seen: gate+timer 15.1, gate+timer+ActProbe 21.0, gate+timer+STAC 17.6, gate+timer+stack evidence 17.5; pi0.5-S unseen: gate+timer 22.0, gate+timer+ActProbe 24.2, gate+timer+STAC 23.8, gate+timer+stack evidence 23.9; pi0.5-L seen: gate+timer 25.8, gate+timer+ActProbe 19.7, gate+timer+STAC 21.2, gate+timer+stack evidence 20.7. Below a frontier's lowest point (other than 0) the curve is interpolated linearly from (0, 0); beyond its largest realised loss it is held flat.

### seen: Δ against `gate+timer+STAC` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -1.7 [-6.4, +0.1] | -1.7 [-5.9, +0.7] | -1.7 [-7.7, +0.6] | pi0 -2.2 [-10.2, +6.2]; OpenVLA -0.9 [-6.9, +4.6]; GR00T -1.2 [-5.4, +1.4]; pi0.5-S -4.3 [-12.4, +0.6]; pi0.5-L -0.1 [-18.2, +0.6] |
| gate+timer+ActProbe | +2.9 [-1.4, +6.7] | +2.8 [-1.9, +6.8] | +3.1 [-2.1, +7.8] | pi0 +1.4 [-7.4, +8.6]; OpenVLA +6.2 [-2.7, +16.0]; GR00T +6.2 [+2.2, +10.2]; pi0.5-S +0.7 [-6.9, +6.2]; pi0.5-L -0.0 [-14.8, +17.7] |
| gate+timer+stack evidence | +1.6 [+0.2, +4.4] | +0.9 [-0.2, +4.0] | +2.0 [+0.1, +5.3] | pi0 +0.1 [-0.6, +0.4]; OpenVLA +5.4 [-0.2, +18.4]; GR00T +2.4 [+0.7, +5.0]; pi0.5-S +0.0 [-0.2, +0.3]; pi0.5-L +0.1 [-5.8, +4.2] |

### seen: Δ against `gate+timer+ActProbe` (mean of 5 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -4.6 [-9.6, -2.3] | -4.5 [-9.1, -0.7] | -4.8 [-10.9, -2.2] | pi0 -3.6 [-11.3, +7.1]; OpenVLA -7.0 [-16.3, -0.8]; GR00T -7.4 [-12.8, -3.5]; pi0.5-S -4.9 [-9.9, +0.6]; pi0.5-L -0.1 [-23.3, +0.0] |
| gate+timer+STAC | -2.9 [-6.7, +1.4] | -2.8 [-6.8, +1.9] | -3.1 [-7.8, +2.1] | pi0 -1.4 [-8.6, +7.4]; OpenVLA -6.2 [-16.0, +2.7]; GR00T -6.2 [-10.2, -2.2]; pi0.5-S -0.7 [-6.2, +6.9]; pi0.5-L +0.0 [-17.7, +14.8] |
| gate+timer+stack evidence | -1.3 [-4.6, +3.6] | -1.9 [-5.2, +3.9] | -1.0 [-5.3, +4.6] | pi0 -1.3 [-8.4, +7.5]; OpenVLA -0.8 [-9.0, +11.7]; GR00T -3.8 [-6.9, +0.1]; pi0.5-S -0.6 [-6.1, +7.0]; pi0.5-L +0.1 [-15.0, +15.4] |

### seen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|
| gate+timer | 1.6→31.7 2.7→38.3 10.2→55.1 15.1→59.3 | 0.0→0.0 5.8→17.1 10.9→28.5 14.7→39.8 | 0.9→10.6 4.4→32.0 9.0→47.2 15.2→60.5 | 2.4→14.6 6.3→28.6 12.0→39.6 15.1→46.9 | 10.6→15.6 10.6→15.6 18.2→45.8 25.8→57.1 |
| gate+timer+ActProbe | 1.6→31.7 3.2→45.6 10.2→58.3 12.9→62.7 | 0.0→0.0 5.1→19.9 12.2→38.2 16.0→50.6 | 0.8→13.9 5.2→43.3 10.6→57.4 16.4→67.8 | 3.3→26.4 8.8→39.5 12.9→47.3 21.0→53.5 | 10.6→15.6 10.6→15.6 18.2→49.9 19.7→63.2 |
| gate+timer+STAC | 1.6→31.7 3.8→44.9 10.8→57.1 13.4→60.2 | 0.0→0.0 5.8→17.1 9.0→27.8 14.7→39.8 | 1.1→12.8 4.7→34.0 10.0→50.1 15.7→60.8 | 4.1→26.4 8.4→41.0 13.3→48.6 17.6→54.4 | 10.6→15.6 10.6→15.6 19.7→56.7 21.2→64.3 |
| gate+timer+stack evidence | 1.6→31.7 3.6→44.9 10.8→57.1 13.6→60.3 | 0.0→0.0 5.6→19.5 10.5→37.1 15.4→48.3 | 1.0→14.2 5.1→37.5 9.4→52.7 15.5→63.3 | 4.1→26.4 8.4→41.1 13.3→48.7 17.5→54.5 | 10.6→15.6 10.6→15.6 18.7→57.2 20.7→64.6 |

### unseen: Δ against `gate+timer+STAC` (mean of 4 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -11.4 [-15.3, -4.5] | -13.1 [-16.5, -3.1] | -12.3 [-17.9, -4.8] | pi0 -5.7 [-18.9, -0.2]; OpenVLA -6.6 [-13.5, +1.7]; GR00T -9.6 [-21.4, +0.2]; pi0.5-S -23.9 [-33.5, -5.1] |
| gate+timer+ActProbe | -1.2 [-7.1, +5.2] | -2.2 [-10.0, +5.7] | -1.9 [-7.3, +7.4] | pi0 -5.1 [-21.5, -0.7]; OpenVLA +5.9 [-5.3, +16.1]; GR00T -5.9 [-15.7, +9.6]; pi0.5-S +0.2 [-13.0, +15.0] |
| gate+timer+stack evidence | +3.6 [-1.6, +6.6] | +4.6 [-2.1, +7.2] | +2.4 [-2.0, +7.2] | pi0 -2.9 [-9.0, +0.2]; OpenVLA +13.8 [-5.4, +25.5]; GR00T +3.7 [-1.9, +8.0]; pi0.5-S +0.0 [-1.4, +1.1] |

### unseen: Δ against `gate+timer+ActProbe` (mean of 4 settings)

| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |
|---|---|---|---|---|
| gate+timer | -10.2 [-14.8, -2.6] | -10.9 [-14.4, -0.3] | -10.4 [-17.8, -3.2] | pi0 -0.7 [-3.3, +7.9]; OpenVLA -12.5 [-23.1, -3.0]; GR00T -3.7 [-18.7, +12.9]; pi0.5-S -24.1 [-32.8, -5.2] |
| gate+timer+STAC | +1.2 [-5.2, +7.1] | +2.2 [-5.7, +10.0] | +1.9 [-7.4, +7.3] | pi0 +5.1 [+0.7, +21.5]; OpenVLA -5.9 [-16.1, +5.3]; GR00T +5.9 [-9.6, +15.7]; pi0.5-S -0.2 [-15.0, +13.0] |
| gate+timer+stack evidence | +4.9 [-2.1, +9.8] | +6.8 [-2.7, +12.4] | +4.3 [-4.1, +10.1] | pi0 +2.1 [-2.9, +12.8]; OpenVLA +7.9 [-7.7, +17.7]; GR00T +9.6 [-7.3, +18.8]; pi0.5-S -0.2 [-15.5, +12.8] |

### unseen: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)

| rule | pi0 | OpenVLA | GR00T | pi0.5-S |
|---|---|---|---|---|
| gate+timer | 0.0→2.9 4.0→20.4 6.4→31.7 7.2→32.2 | 0.0→0.0 2.5→2.7 3.9→7.6 6.0→13.8 | 2.9→2.8 7.5→15.6 8.2→22.3 11.3→35.2 | 13.1→7.4 14.6→16.0 15.5→23.5 22.0→30.5 |
| gate+timer+ActProbe | 0.0→2.9 5.3→26.5 8.8→32.4 10.7→35.7 | 0.0→0.0 4.6→15.0 6.0→28.7 5.7→35.1 | 2.6→10.4 9.6→31.1 18.0→44.7 22.3→53.7 | 7.3→10.6 7.2→37.8 15.7→46.9 24.2→52.0 |
| gate+timer+STAC | 0.0→2.9 4.3→27.9 7.0→34.8 8.3→38.6 | 0.0→0.0 5.3→11.1 7.1→17.9 10.6→24.9 | 0.5→6.9 5.9→28.1 9.2→36.4 11.3→42.7 | 7.0→11.9 4.3→35.2 14.4→47.5 23.8→54.1 |
| gate+timer+stack evidence | 0.0→2.9 3.3→19.4 6.3→35.0 8.6→33.2 | 0.0→0.0 2.4→22.3 4.8→31.1 12.1→38.6 | 0.5→7.3 3.9→28.4 9.0→40.4 13.9→48.4 | 7.0→11.9 4.3→35.3 14.9→47.7 23.9→54.2 |


## Q43 laid out as numbers (the lead writes the verdict)

(a) gate + timer + stack_shrunk evidence alarm − gate + timer + ActProbe alarm, seen-cell mean, 3–12 %: **−1.3 [task −4.6, +3.6]** (at 5 %: −1.9 [−5.2, +3.9]; at 10 %: −1.0 [−5.3, +4.6]); registered: between −1 and +4 with an interval including 0. Per cell: π0 −1.3, OpenVLA −0.8, GR00T −3.8 [−6.9, +0.1], π0.5-S −0.6, π0.5-L +0.1.
(b) unseen-cell mean (4 cells): **+4.9 [task −2.1, +9.8]** (at 5 %: +6.8; at 10 %: +4.3); registered: between −2 and +5 with an interval including 0.
(c) against gate + timer + STAC-Single alarm, seen mean: **+1.6 [task +0.2, +4.4]** (at 5 %: +0.9; at 10 %: +2.0); registered: at least +1.
DR-M1 (iii) on this protocol by the registered reading: interval of (a) includes 0 → tie.

Coverage (where 3–12 % is not covered; nothing was refitted or extended): the frontier's largest realised loss is below 12 % for π0 unseen (all four rules: 7.2–10.7 %), OpenVLA unseen (gate + timer and ActProbe 6.0 %, STAC 10.6 %) and GR00T unseen gate + timer (11.3 %) — there the curve is held flat beyond its last point; the lowest non-zero realised loss lies above 3 % for OpenVLA seen (5.1–5.8 %), π0.5-S seen (3.3–4.1 %) and π0.5-L seen (10.6 %, every rule: already the parameters chosen at the 1 % budget lose 10.6 % of the test successes on these small partitions) — there the curve is interpolated linearly from (0, 0). All rules in a cell share the same validation / test splits, so these approximations apply to both sides of each comparison.
