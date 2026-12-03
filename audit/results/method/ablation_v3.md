# Ablations of stack_shrunk — development data (protocol v3; batch 4 Part B; not on test)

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
