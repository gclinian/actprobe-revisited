# Stage S-A part 2: headline number A11 (run-level evidence models E, step A07, valid tree J6)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-20 23:57, `scripts/g0c_headline_SA2.py`). Points x100; [episode] = bootstrap over episodes within task, [task] = over tasks (2,000 draws). 'changed (DR1)': differs at the printed precision; for differences also a sign reversal or an interval moving across zero.

**DR1 flags: 0.**

| id | component | draft | before | after | changed (DR1) | file |
|---|---|---|---|---|---|---|
| A11 | composed detector (prior + two-feature evidence) minus published probe, pooled, mean over 5 seen settings x {task-balanced, residual} | +1.4 | 1.4 | 1.4 | no | `runlevel/metrics_summary.csv` |
| A11 | false-alarm spread (sd over tasks), ActProbe, seen | 31.3 | 31.3 | 31.3 | no | `runlevel/alarms_agg.csv` |
| A11 | same, evidence model alone, seen | 15.8 | 15.8 | 15.8 | no | `runlevel/alarms_agg.csv` |
| A11 | same, ActProbe, unseen | 29.6 | 29.6 | 29.6 | no | `runlevel/alarms_agg.csv` |
| A11 | same, evidence model alone, unseen | 20.8 | 20.8 | 20.8 | no | `runlevel/alarms_agg.csv` |

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| comp_ev_bal2 - full, seen, PAPER, π0 (ens) [episode] [task] | +1.3 [-0.8, +3.5] [task +0.2, +4.1] | +1.3 [-0.8, +3.5] [task +0.2, +4.1] | no |
| comp_ev_bal2 - full, seen, PAPER, OpenVLA (ens) [episode] [task] | -0.4 [-2.6, +1.9] [task -2.5, +1.7] | -0.4 [-2.6, +1.9] [task -2.5, +1.7] | no |
| comp_ev_bal2 - full, seen, PAPER, GR00T (ens) [episode] [task] | -0.2 [-0.6, +0.3] [task -1.0, +0.8] | -0.2 [-0.6, +0.3] [task -1.0, +0.8] | no |
| comp_ev_bal2 - full, seen, PAPER, π0.5-S (ens) [episode] [task] | +1.5 [-0.6, +3.7] [task -0.9, +3.9] | +1.5 [-0.6, +3.7] [task -0.9, +3.9] | no |
| comp_ev_bal2 - full, seen, PAPER, π0.5-L (ens) [episode] [task] | +3.7 [+0.5, +6.6] [task -1.4, +10.3] | +3.7 [+0.5, +6.6] [task -1.4, +10.3] | no |
| comp_ev_bal2 - full, unseen, PAPER, π0 (ens) [episode] [task] | -8.5 [-14.9, -2.0] [task -22.2, +8.4] | -8.5 [-14.9, -2.0] [task -22.2, +8.4] | no |
| comp_ev_bal2 - full, unseen, PAPER, OpenVLA (ens) [episode] [task] | +1.1 [-3.5, +6.0] [task -5.0, +10.1] | +1.1 [-3.5, +6.0] [task -5.0, +10.1] | no |
| comp_ev_bal2 - full, unseen, PAPER, GR00T (ens) [episode] [task] | +7.3 [+5.7, +9.0] [task -3.4, +18.8] | +7.3 [+5.7, +9.0] [task -3.4, +18.8] | no |
| comp_ev_bal2 - full, unseen, PAPER, π0.5-S (ens) [episode] [task] | +1.4 [-3.0, +5.7] [task -11.1, +10.6] | +1.4 [-3.0, +5.7] [task -11.1, +10.6] | no |
| comp_ev_bal2 - full, unseen, PAPER, π0.5-L (ens) [episode] [task] | +1.9 [-1.1, +5.2] [task +0.5, +4.2] | +1.9 [-1.1, +5.2] [task +0.5, +4.2] | no |
| comp_ev_res2 - full, seen, PAPER, π0 (ens) [episode] [task] | +2.0 [+0.1, +3.9] [task +0.7, +5.1] | +2.0 [+0.1, +3.9] [task +0.7, +5.1] | no |
| comp_ev_res2 - full, seen, PAPER, OpenVLA (ens) [episode] [task] | +0.6 [-1.4, +2.7] [task -3.1, +3.2] | +0.6 [-1.4, +2.7] [task -3.1, +3.2] | no |
| comp_ev_res2 - full, seen, PAPER, GR00T (ens) [episode] [task] | -0.3 [-0.7, +0.1] [task -1.0, +0.4] | -0.3 [-0.7, +0.1] [task -1.0, +0.4] | no |
| comp_ev_res2 - full, seen, PAPER, π0.5-S (ens) [episode] [task] | +1.2 [-0.8, +3.3] [task -0.7, +3.5] | +1.2 [-0.8, +3.3] [task -0.7, +3.5] | no |
| comp_ev_res2 - full, seen, PAPER, π0.5-L (ens) [episode] [task] | +1.0 [-2.1, +3.8] [task -3.2, +5.5] | +1.0 [-2.1, +3.8] [task -3.2, +5.5] | no |
| comp_ev_res2 - full, unseen, PAPER, π0 (ens) [episode] [task] | +0.8 [-4.1, +5.6] [task -6.5, +15.4] | +0.8 [-4.1, +5.6] [task -6.5, +15.4] | no |
| comp_ev_res2 - full, unseen, PAPER, OpenVLA (ens) [episode] [task] | +2.0 [-2.6, +6.9] [task -5.1, +12.6] | +2.0 [-2.6, +6.9] [task -5.1, +12.6] | no |
| comp_ev_res2 - full, unseen, PAPER, GR00T (ens) [episode] [task] | +6.2 [+4.6, +7.7] [task -3.5, +17.2] | +6.2 [+4.6, +7.7] [task -3.5, +17.2] | no |
| comp_ev_res2 - full, unseen, PAPER, π0.5-S (ens) [episode] [task] | +1.8 [-2.8, +6.4] [task -13.0, +14.6] | +1.8 [-2.8, +6.4] [task -13.0, +14.6] | no |
| comp_ev_res2 - full, unseen, PAPER, π0.5-L (ens) [episode] [task] | +2.0 [-1.8, +5.9] [task -0.2, +4.7] | +2.0 [-1.8, +5.9] [task -0.2, +4.7] | no |
| ev_bal10 - full, seen, PAPER, π0 (ens) [episode] [task] | -16.1 [-21.4, -11.1] [task -25.2, -3.2] | -16.1 [-21.4, -11.1] [task -25.2, -3.2] | no |
| ev_bal10 - full, seen, PAPER, OpenVLA (ens) [episode] [task] | -6.3 [-10.8, -1.5] [task -12.2, +2.7] | -6.3 [-10.8, -1.5] [task -12.2, +2.7] | no |
| ev_bal10 - full, seen, PAPER, GR00T (ens) [episode] [task] | -6.7 [-8.2, -5.3] [task -11.3, -2.1] | -6.7 [-8.2, -5.3] [task -11.3, -2.1] | no |
| ev_bal10 - full, seen, PAPER, π0.5-S (ens) [episode] [task] | -4.4 [-8.2, -0.7] [task -10.0, +1.7] | -4.4 [-8.2, -0.7] [task -10.0, +1.7] | no |
| ev_bal10 - full, seen, PAPER, π0.5-L (ens) [episode] [task] | -5.5 [-11.4, +0.2] [task -8.5, +1.2] | -5.5 [-11.4, +0.2] [task -8.5, +1.2] | no |
| ev_bal10 - full, unseen, PAPER, π0 (ens) [episode] [task] | -2.3 [-7.1, +2.8] [task -13.0, +11.2] | -2.3 [-7.1, +2.8] [task -13.0, +11.2] | no |
| ev_bal10 - full, unseen, PAPER, OpenVLA (ens) [episode] [task] | +3.2 [-2.0, +8.6] [task -3.2, +13.8] | +3.2 [-2.0, +8.6] [task -3.2, +13.8] | no |
| ev_bal10 - full, unseen, PAPER, GR00T (ens) [episode] [task] | +5.8 [+4.0, +7.6] [task -1.9, +14.0] | +5.8 [+4.0, +7.6] [task -1.9, +14.0] | no |
| ev_bal10 - full, unseen, PAPER, π0.5-S (ens) [episode] [task] | +6.6 [+2.2, +10.9] [task -2.0, +16.4] | +6.6 [+2.2, +10.9] [task -2.0, +16.4] | no |
| ev_bal10 - full, unseen, PAPER, π0.5-L (ens) [episode] [task] | +2.8 [-3.5, +9.2] [task -1.5, +11.0] | +2.8 [-3.5, +9.2] [task -1.5, +11.0] | no |
| comp_ev_bal2 - stac_cumsum, seen, PAPER, π0 (ens) [episode] [task] | +19.1 [+13.5, +25.0] [task -0.5, +36.1] | +19.1 [+13.5, +25.0] [task -0.5, +36.1] | no |
| comp_ev_bal2 - stac_cumsum, seen, PAPER, OpenVLA (ens) [episode] [task] | +26.0 [+18.7, +33.3] [task +13.5, +35.8] | +26.0 [+18.7, +33.3] [task +13.5, +35.8] | no |
| comp_ev_bal2 - stac_cumsum, seen, PAPER, GR00T (ens) [episode] [task] | +10.4 [+9.0, +11.8] [task +5.0, +15.4] | +10.4 [+9.0, +11.8] [task +5.0, +15.4] | no |
| comp_ev_bal2 - stac_cumsum, seen, PAPER, π0.5-S (ens) [episode] [task] | +10.4 [+7.4, +13.6] [task +4.1, +17.3] | +10.4 [+7.4, +13.6] [task +4.1, +17.3] | no |
| comp_ev_bal2 - stac_cumsum, seen, PAPER, π0.5-L (ens) [episode] [task] | +4.2 [+0.0, +8.3] [task +1.6, +6.6] | +4.2 [+0.0, +8.3] [task +1.6, +6.6] | no |
| comp_ev_bal2 - stac_cumsum, unseen, PAPER, π0 (ens) [episode] [task] | +5.5 [-0.8, +11.5] [task -26.4, +43.2] | +5.5 [-0.8, +11.5] [task -26.4, +43.2] | no |
| comp_ev_bal2 - stac_cumsum, unseen, PAPER, OpenVLA (ens) [episode] [task] | +15.7 [+8.0, +23.7] [task -8.4, +31.8] | +15.7 [+8.0, +23.7] [task -8.4, +31.8] | no |
| comp_ev_bal2 - stac_cumsum, unseen, PAPER, GR00T (ens) [episode] [task] | +2.5 [+1.0, +3.9] [task -3.4, +7.2] | +2.5 [+1.0, +3.9] [task -3.4, +7.2] | no |
| comp_ev_bal2 - stac_cumsum, unseen, PAPER, π0.5-S (ens) [episode] [task] | -3.5 [-6.5, -0.4] [task -11.9, +3.5] | -3.5 [-6.5, -0.4] [task -11.9, +3.5] | no |
| comp_ev_bal2 - stac_cumsum, unseen, PAPER, π0.5-L (ens) [episode] [task] | -0.2 [-4.2, +3.6] [task -2.7, +2.1] | -0.2 [-4.2, +3.6] [task -2.7, +2.1] | no |
| false-alarm spread (sd over tasks, mean over seeds), full, seen, π0 | 24.1 | 24.1 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, seen, OpenVLA | 28.9 | 28.9 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, seen, GR00T | 36.0 | 36.0 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, seen, π0.5-S | 25.2 | 25.2 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, seen, π0.5-L | 42.2 | 42.2 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, seen, π0 | 25.2 | 25.2 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, seen, OpenVLA | 10.6 | 10.6 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, seen, GR00T | 14.1 | 14.1 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, seen, π0.5-S | 16.5 | 16.5 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, seen, π0.5-L | 12.7 | 12.7 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, unseen, π0 | 44.3 | 44.3 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, unseen, OpenVLA | 25.1 | 25.1 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, unseen, GR00T | 38.4 | 38.4 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, unseen, π0.5-S | 31.0 | 31.0 | no |
| false-alarm spread (sd over tasks, mean over seeds), full, unseen, π0.5-L | 9.1 | 9.1 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, unseen, π0 | 32.4 | 32.4 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, unseen, OpenVLA | 17.9 | 17.9 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, unseen, GR00T | 22.1 | 22.1 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, unseen, π0.5-S | 23.5 | 23.5 | no |
| false-alarm spread (sd over tasks, mean over seeds), ev_bal10, unseen, π0.5-L | 8.3 | 8.3 | no |

## DR1 flags

