# DEVELOPMENT DATA (protocol v3; not on test) — batch 5 of the method round: levels_v2, prediction Q44

Commit 099224e (screen launched at 099224e). `scripts/m1_screen_v3.py` (copy of m_screen_v3.py: lock = test episodes of seen / unseen fold 4, inner 2-fold cross-fitting over the unlocked training episodes of outer folds 0-3) and `scripts/m1_batch5_report.py`. Values x100 / %. Δ = row − reference, [task 95 %] = paired task-level bootstrap (2,000 panel draws, the same for every row); `·` = interval includes 0. v1 = `stack_shrunk` (its stored development scores of commit e4c84ea, same units). Variants: `m1_lv2_noclock` = levels_v2 without the clock, `m1_lv2_clock` = with the clock (the frozen levels_v2 if (c) excludes the hidden-state member), `m1_hs_pca_gbt` = hidden-state member alone, `m1_lv2_hs_noclock` = levels_v2 (no clock) + hidden-state member (pi0.5 settings only). Development fits use the unit's fit part (the 'train + validation' rule of levels_v2 is an evaluation-time rule: on development data there is no separate validation split).

## Absolute values (means of the five settings)

| variant | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen same-task of composed | seen dec10 | unseen dec10 |
|---|---|---|---|---|---|---|---|
| ref_stac | 66.0 | 66.1 | 67.3 | 66.3 | 66.0 | 48.9 | 31.8 |
| stack_shrunk | 69.3 | 67.0 | 82.7 | 68.3 | 69.3 | 49.9 | 32.1 |
| m1_lv2_noclock | 68.2 | 66.9 | 82.9 | 70.2 | 68.2 | 50.9 | 29.9 |
| m1_lv2_clock | 68.2 | 66.9 | 83.4 | 69.8 | 69.1 | 50.9 | 29.9 |

## (a) levels_v2 without the clock against v1 (`stack_shrunk`) and against STAC-Single

| comparison | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen dec10 | unseen dec10 |
|---|---|---|---|---|---|---|
| m1_lv2_noclock − stack_shrunk | -1.1 [-2.8, +0.6] · | -0.0 [-1.8, +1.4] · | +0.3 [-0.7, +1.6] · | +1.9 [+0.1, +3.4] | +1.0 [-0.0, +2.2] · | -2.2 [-3.1, -1.3] |
| m1_lv2_noclock − ref_stac | +2.2 [-0.7, +5.0] · | +0.8 [-1.6, +3.0] · | +15.7 [+9.1, +20.0] | +3.9 [+0.2, +6.9] | +2.1 [+0.7, +3.6] | -1.9 [-3.0, -0.5] |
| stack_shrunk − ref_stac | +3.4 [+0.9, +5.8] | +0.8 [-1.5, +3.1] · | +15.4 [+9.0, +20.0] | +2.0 [-1.5, +5.1] · | +1.1 [-0.3, +2.3] · | +0.3 [-0.5, +1.3] · |

Per setting (same-task q .25 of the evidence, Δ [task 95 %]):

| comparison | pi0 seen | OpenVLA seen | GR00T seen | pi0.5-S seen | pi0.5-L seen | pi0 unseen | OpenVLA unseen | GR00T unseen | pi0.5-S unseen | pi0.5-L unseen |
|---|---|---|---|---|---|---|---|---|---|---|
| m1_lv2_noclock − stack_shrunk | -1.7 [-7.0, +0.2] · | -0.2 [-1.6, +1.5] · | -3.1 [-5.4, -0.8] | -3.6 [-6.8, -0.5] | +2.9 [-2.7, +10.8] · | -1.7 [-8.2, +1.5] · | +4.3 [-0.6, +9.5] · | -1.1 [-2.6, +0.5] · | -3.2 [-6.5, +0.1] · | +1.5 [-0.4, +3.3] · |
| m1_lv2_noclock − ref_stac | -5.9 [-15.1, -2.4] | +17.5 [+7.2, +29.6] | +1.8 [-0.0, +3.6] · | -3.9 [-7.3, -0.1] | +1.5 [-3.2, +7.7] · | -1.9 [-8.6, +1.8] · | +11.0 [+1.6, +20.6] | -0.5 [-2.2, +0.8] · | -4.5 [-8.2, -0.6] | -0.1 [-0.5, +0.3] · |

Per setting (paper metric of the composed score):

| comparison | pi0 seen | OpenVLA seen | GR00T seen | pi0.5-S seen | pi0.5-L seen | pi0 unseen | OpenVLA unseen | GR00T unseen | pi0.5-S unseen | pi0.5-L unseen |
|---|---|---|---|---|---|---|---|---|---|---|
| m1_lv2_noclock − stack_shrunk | +0.5 [-1.3, +1.6] · | -0.2 [-1.2, +1.0] · | -0.9 [-1.9, -0.4] | +0.9 [-1.0, +2.8] · | +1.0 [-1.7, +7.1] · | -0.0 [-4.3, +3.5] · | +4.9 [+0.2, +10.3] | +2.3 [-0.5, +5.9] · | +1.1 [-2.1, +3.6] · | +1.2 [-0.1, +3.5] · |
| m1_lv2_noclock − ref_stac | +24.0 [+0.0, +43.7] | +27.5 [+15.7, +37.4] | +11.4 [+5.5, +17.3] | +12.2 [+5.0, +19.8] | +3.0 [-0.7, +7.4] · | +0.0 [-9.3, +10.9] · | +14.5 [+3.5, +23.3] | +1.9 [-3.3, +7.3] · | +2.9 [-3.6, +9.3] · | +0.2 [-0.5, +0.5] · |

## (b) the clock term: `m1_lv2_clock` − `m1_lv2_noclock` (same evidence, same seeds)

Evidence arrays identical? max |Δ evidence| per setting: pi0 0, OpenVLA 0, GR00T 0, pi0.5-S 0, pi0.5-L 0 (so the same-task metric of the evidence, the alarms and the decision rule are unchanged by construction; the clock enters the pooled score only).

| metric | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| seen: paper metric (composed) | +0.1 [-0.3, +1.1] · | +1.1 [+0.6, +1.7] | +0.1 [-0.0, +0.4] · | +0.7 [-0.2, +1.8] · | -0.0 [-1.9, +1.4] · | +0.4 [+0.1, +0.9] |
| seen: same-task q .25 of the composed score | +1.1 [-0.6, +3.8] · | +1.2 [+0.0, +2.4] · | +0.3 [-0.1, +0.7] · | +1.6 [-0.1, +3.0] · | +0.6 [-1.9, +2.2] · | +1.0 [+0.2, +1.8] |
| seen: same-task q .25 of the evidence | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · |
| unseen: paper metric (composed) | -0.0 [-5.4, +6.4] · | +1.0 [+0.2, +2.2] | -0.3 [-1.1, +0.6] · | -2.0 [-5.0, +0.1] · | -0.9 [-6.8, +0.7] · | -0.5 [-2.1, +1.0] · |
| unseen: same-task q .25 of the composed score | +0.0 [-1.7, +1.1] · | +1.4 [+0.6, +2.4] | +0.2 [-0.2, +0.7] · | -0.8 [-1.5, -0.1] | -2.0 [-5.7, +0.4] · | -0.2 [-1.0, +0.4] · |
| unseen: same-task q .25 of the evidence | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · | +0.0 [+0.0, +0.0] · |

Fitted clock coefficient gamma (per unit of t / m_g, logit scale), median [min, max] over the development units: GR00T seen 0.49 [0.38, 0.60]; GR00T unseen 0.45 [-0.30, 1.03]; OpenVLA seen 0.67 [0.55, 0.87]; OpenVLA unseen 0.76 [0.30, 1.30]; pi0.5-S seen 1.19 [0.93, 1.54]; pi0.5-S unseen -0.08 [-1.30, 1.10]; pi0.5-L seen 0.52 [0.33, 1.21]; pi0.5-L unseen 0.36 [-1.64, 0.68]; pi0 seen 0.87 [0.30, 1.09]; pi0 unseen 1.33 [-1.02, 2.36]


## (c) hidden-state member on the two pi0.5 settings: `m1_lv2_hs_noclock` − `m1_lv2_noclock` (same-task q .25 of the evidence)

Decision rule (journal, fixed before any (c) result): include the member on the two pi0.5 settings iff the lower end of the task-level interval of the gain, mean over the FOUR pi0.5 cells, is > 0.

| cells | Δ same-task q .25 [task 95 %] | Δ paper (composed) | Δ dec10 |
|---|---|---|---|
| pi0.5-S seen | -0.7 [-5.1, +3.6] · | -0.7 [-3.5, +1.6] · | +2.3 [-1.6, +5.9] · |
| pi0.5-L seen | -1.3 [-6.2, +3.1] · | -0.6 [-4.6, +2.6] · | +2.5 [+0.6, +4.5] |
| pi0.5-S unseen | +0.2 [-1.7, +2.2] · | +0.7 [-0.8, +2.2] · | +0.6 [-1.5, +3.3] · |
| pi0.5-L unseen | +0.7 [-0.6, +2.9] · | +0.8 [-0.5, +3.5] · | +0.7 [+0.4, +0.8] |
| seen mean (2) | -1.0 [-4.1, +2.2] · | -0.7 [-2.8, +1.3] · | +2.4 [+0.2, +4.4] |
| unseen mean (2) | +0.5 [-0.8, +1.9] · | +0.7 [-0.4, +2.2] · | +0.6 [-0.4, +2.0] · |
| FOUR-cell mean (decides) | -0.3 [-2.0, +1.3] · | +0.0 [-1.3, +1.1] · | +1.5 [+0.3, +2.8] |

Hidden-state member alone (`m1_hs_pca_gbt`) against STAC-Single, same-task q .25: pi0.5-S seen -11.0 [-17.1, -3.9]; pi0.5-L seen -15.0 [-30.4, -3.2]; pi0.5-S unseen -12.1 [-16.4, -6.7]; pi0.5-L unseen -19.4 [-33.4, -8.5]; seen mean (2) -13.0 [-21.6, -5.8]; unseen mean (2) -15.7 [-23.3, -9.6]; FOUR-cell mean (decides) -14.4 [-22.2, -7.9]

**Decision (c): do NOT include the hidden-state member** — four-cell gain -0.27 [-2.05, +1.35] (lower end <= 0).

## Q44 development parts laid out as numbers (the lead writes the verdict)

(a) clock term, composed paper metric, seen mean: +0.4 [+0.1, +0.9] (registered +0.5 to +3); same-task metric: evidence +0.0 [+0.0, +0.0] · (identical by construction), composed score +1.0 [+0.2, +1.8] (registered |change| < 0.3)
(b) hidden-state member, same-task q .25 on the pi0.5 cells: four-cell -0.3 [-2.0, +1.3] ·; per cell pi0.5-S seen -0.7 [-5.1, +3.6] ·; pi0.5-L seen -1.3 [-6.2, +3.1] ·; pi0.5-S unseen +0.2 [-1.7, +2.2] ·; pi0.5-L unseen +0.7 [-0.6, +2.9] · (registered between -1 and +2 with a task-level interval including 0)
(c) levels_v2 without the clock − stack_shrunk, development same-task mean: seen -1.1 [-2.8, +0.6] ·, unseen -0.0 [-1.8, +1.4] · (registered within +-1)


## Frozen configuration

By the rule of (c): no hidden-state member. `levels_v2` = the configuration of `m1_lv2_clock` (registry
`src/method/variants/m1_levels.py`, file `results/method/configs/levels_v2.json`: members ref_stac + d1_gbt2_tstd,
K = 3, clock on, min_succ_task 5, hs_settings empty); in the test evaluations fitted on train + validation. Frozen and
committed before any test number (freeze commit in JOURNAL.md, [exp-M1]). Code check (development data): the weight
fit of levels_v2 equals the ablation class's pooled-loss fit at lambda 0 (weights 6.23434 / 0.83867 against
6.23436 / 0.83867, evidence correlation 1 - 1e-12; scratch/m1/check_equiv.py, pi0 seen unit 100).
