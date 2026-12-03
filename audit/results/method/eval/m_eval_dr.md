# DR-M1 and Q39 (from m_eval outputs)

## DR-M1 conditions (i)–(iii), evaluated literally on the cross-validated protocol (view `all`)

DR-M1 asks for the mean of the nine Table-1 cells in (i); on this protocol the nine cross-validation cells with the same (setting, protocol) are used (π0.5 multi-stage has no unseen Table-1 cell). The paper's own partitions are evaluated later (Q39). (ii) uses the mean of all ten cells. (iii) uses the seen mean of the five settings, the item's rule against `gate+timer+ActProbe` chosen the same way, 10 % budget, task-level interval, matched loss.

### `stack_shrunk`

- (i) paper metric (composed score) − ActProbe, mean of the nine cells: +3.8 [ep +2.8, +4.8] [task +1.9, +6.5]; worst cell -0.0 → **met**
- (ii) same-task q .25 − ActProbe, mean of ten cells: +5.0 [ep +3.2, +6.8] [task +2.6, +8.0]; − STAC-Single on that mean +4.3 → **met**
- (iii) [plain] `gate+timer+stack_shrunk` − gate+timer+ActProbe, seen mean, 10 %: -2.0 [ep -3.4, -0.5] [task -6.9, +3.1]; Δ lost -1.3 → matched → **not met**
- (iii) [crc] `gate+timer+stack_shrunk` − gate+timer+ActProbe, seen mean, 10 %: -1.6 [ep -3.0, -0.2] [task -6.5, +3.4]; Δ lost -0.8 → matched → **not met**

### `d1_gbt_all_tstd`

- (i) paper metric (composed score) − ActProbe, mean of the nine cells: +2.4 [ep +1.2, +3.5] [task +0.1, +4.5]; worst cell -3.3 → **not met**
- (ii) same-task q .25 − ActProbe, mean of ten cells: +0.6 [ep -1.8, +2.8] [task -2.7, +4.4]; − STAC-Single on that mean -0.1 → **not met**
- (iii) [plain] `gate+timer+d1_gbt_all_tstd` − gate+timer+ActProbe, seen mean, 10 %: -1.4 [ep -2.4, -0.4] [task -4.6, +1.9]; Δ lost -1.8 → matched → **not met**
- (iii) [crc] `gate+timer+d1_gbt_all_tstd` − gate+timer+ActProbe, seen mean, 10 %: -1.2 [ep -2.3, -0.1] [task -4.0, +1.8]; Δ lost -1.1 → matched → **not met**

### `rule_rc+d1_gbt_all_tstd`

- (i) paper metric (composed score) − ActProbe, mean of the nine cells: +2.4 [ep +1.2, +3.5] [task +0.1, +4.5]; worst cell -3.3 → **not met**
- (ii) same-task q .25 − ActProbe, mean of ten cells: +0.6 [ep -1.8, +2.8] [task -2.7, +4.4]; − STAC-Single on that mean -0.1 → **not met**
- (iii) [plain] `rule_rc+d1_gbt_all_tstd` − gate+timer+ActProbe, seen mean, 10 %: -0.8 [ep -1.9, +0.3] [task -4.3, +2.6]; Δ lost -2.1 → matched → **not met**
- (iii) [crc] `rule_rc+d1_gbt_all_tstd` − gate+timer+ActProbe, seen mean, 10 %: +0.1 [ep -1.1, +1.2] [task -3.6, +3.9]; Δ lost -1.4 → matched → **not met**

## Q39 laid out as numbers (view `all` unless stated; the lead writes the verdict)

(a) stack_shrunk, same-task q .25:
  - seen mean − ActProbe: +6.3 [ep +3.4, +9.0] [task +3.2, +9.9]  (registered: +2 to +6, task interval excluding 0)
  - seen mean − STAC-Single: +5.6 [ep +3.4, +7.8] [task +1.9, +9.1]  (registered: +1 to +5)
  - π0 seen − STAC-Single: -2.6 [ep -5.6, +0.3] [task -5.7, +0.8]  (registered: below)
  - unseen mean − ActProbe: +3.8 [ep +1.6, +6.2] [task +0.1, +8.6]; − STAC-Single: +3.0 [ep +1.3, +4.6] [task -0.2, +5.9]  (registered: within ±2 of both)
(b) composed pooled score (shrunk prior + calibrated stack evidence), paper metric, seen mean − ActProbe: +3.3 [ep +2.3, +4.4] [task +2.3, +5.1]  (registered: +1 to +4)
(c) d1_gbt_all_tstd same-task: seen mean − ActProbe +2.2 [ep -1.3, +5.8] [task -2.9, +8.0] (registered: within ±2); π0 seen − STAC-Single -13.7 [ep -24.7, -2.9] [task -28.5, +7.3] (registered: at least 5 below)
(d) [plain] rule_rc+d1_gbt_all_tstd − gate+timer+ActProbe, 10 %, seen mean: -0.8 [ep -1.9, +0.3] [task -4.3, +2.6]; Δ lost -2.1 → matched (registered: between −1 and +5, task interval including 0, at matched loss)
(d) [crc] rule_rc+d1_gbt_all_tstd − gate+timer+ActProbe, 10 %, seen mean: +0.1 [ep -1.1, +1.2] [task -3.6, +3.9]; Δ lost -1.4 → matched (registered: between −1 and +5, task interval including 0, at matched loss)
(e) locked folds only (seen_4): stack_shrunk − ActProbe, same-task seen mean +9.0 [ep +2.8, +15.6] [task +0.9, +16.5]; other folds +5.7 [ep +2.7, +8.6] [task +2.8, +8.8] (registered: same sign as (a); (a) point +6.3)
(f) see the DR-M1 section above (registered: no item meets all three)

