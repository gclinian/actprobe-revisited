# Stage S-D: headline numbers (campaigns 4, 5, 7, 8; SmolVLA only, nothing of π0 is read)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-21 05:50, `scripts/g0e_headline_SD.py`). [init] = bootstrap over scenes within task, [task] = over tasks (2,000 draws, as in the original pipelines). 'changed (DR1)' = differs at the printed precision (section 1: the drafts' precision from `scripts/g0b_headline_spec.json`; section 2: the precision shown in the row). Section 4 lists the claim-level changes of DR1 (3) that are mechanical (sign of a difference, interval of a difference across zero); registered predictions are given as value / range / inside-outside only (section 3).

**Caution on perturb_rep (campaign 8):** the snapshot's results/perturb_rep was built 2026-11-19 11:07 with 0 campaign-8 episodes (campaign-4 3 mm episodes only; D1 and D3 empty files); the rebuilt directory uses all 1,000 campaign-8 episodes (GPU 1). Its before -> after changes are therefore NOT an effect of the GPU-0 re-run.

**Counts:** section 1 (headline components of the drafts): 18 compared, 12 changed under DR1 (2); section 2 (rows with intervals): 44 compared, 26 changed at the shown precision; claim-level changes in section 2 rows: 0; over all csv files of the five directories: 33 interval flips across zero on difference rows (+ 19 in summary.md tables), 9 on other interval statements, 7 sign reversals of a difference (section 4).

## 1. Headline components of the drafts (spec locators)

| id | component | draft | before | after | changed (DR1) | file |
|---|---|---|---|---|---|---|
| B4 | correlation with original-scene other-noise rollouts, displacement 0 um | 0.46 | 0.46 | 0.46 | no | `perturb/S3_different_noise.csv` |
| B4 | correlation with original-scene other-noise rollouts, displacement 100 um | 0.45 | 0.45 | 0.44 | **yes** | `perturb/S3_different_noise.csv` |
| B4 | correlation with original-scene other-noise rollouts, displacement 1000 um | 0.36 | 0.36 | 0.35 | **yes** | `perturb/S3_different_noise.csv` |
| B4 | correlation with original-scene other-noise rollouts, displacement 3000 um | 0.22 | 0.22 | 0.21 | **yes** | `perturb/S3_different_noise.csv` |
| B4 | correlation with original-scene other-noise rollouts, displacement 10000 um | 0.18 | 0.18 | 0.17 | **yes** | `perturb/S3_different_noise.csv` |
| B4 | one rollout from a scene 10 mm away (lower end) | 59 (of 59–62) | 59 | 59 | no | `perturb/S4_replicate_reference.csv` |
| B4 | one rollout from a scene 3 mm away (upper end) | 62 (of 59–62) | 62 | 61 | **yes** | `perturb/S4_replicate_reference.csv` |
| B5 | same-noise outcome flips at 0.1 mm | 15 % | 15 | 16 | **yes** | `perturb/S2_same_noise.csv` |
| B5 | same-noise outcome flips with image noise | 17 % | 17 | 17 | no | `sensor/N2_same_noise.csv` |
| B5 | new noise seed flips (sensor experiment's scenes/seeds) | 18.4 (of 18.4–18.5 %) | 18.4 | 18.5 | **yes** | `sensor/N2_same_noise.csv` |
| B5 | new noise seed flips (perturbation experiment) | 18.5 (of 18.4–18.5 %) | 18.5 | 18.7 | **yes** | `perturb/S2_same_noise.csv` |
| B6 | image noise: failure-rate difference (noisy - clean, matched cells/seeds), points | -0.2 | -0.2 | -0.1 | **yes** | `sensor/N1_failure_rate.csv` |
| B6 | image noise: within-scene correlation among noisy rollouts | 0.45 | 0.45 | 0.45 | no | `sensor/N3_icc.csv` |
| B8 | re-plan every 5 steps: failure-rate difference vs 10-step (matched), points | +1.6 | 1.6 | 1.7 | **yes** | `replan/S1_failure_rate.csv` |
| B8 | re-plan every 5 steps: within-scene correlation | 0.47 | 0.47 | 0.47 | no | `replan/S2_icc.csv` |
| B11 | history (2 earlier attempts) + monitor vs monitor, over all five attempts, 10 % budget: extra failing time saved, points | +11 points | 11 | 12 | **yes** | `review_controls/C2_all_five_attempts.csv` |
| B11 | history gate under 3 mm displacement is no better than the monitor (gate avoids less failing time AND refuses more successes) | no better | True | True | no | `review_controls/C1_gate.csv` |
| B12 | displaced-scene replicates (Q27): campaign-8 episodes used | pending (campaign 8 running) | 0 | 1000 | **yes** | `perturb_rep/D0_status.csv` |

## 2. Rows with intervals (pooled over the 10 LIBERO-10 tasks)

| quantity | before | after | changed | claim-level change | file |
|---|---|---|---|---|---|
| perturb S3 other-noise correlation with original replicates, 0 (re-run) | 0.461 [init 0.382, 0.521] (scenes 500) | 0.459 [init 0.380, 0.520] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S3 same, minus exact-replicate correlation, 0 (re-run) | -0.032 [init -0.094, +0.023] [task -0.073, +0.015] (scenes 500) | -0.035 [init -0.096, +0.021] [task -0.075, +0.010] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S2 same-noise outcome flips vs level 0, 0.1 mm, % | 15.2 [init 12.4, 18.2] [task 9.0, 21.8] (scenes 500) | 15.8 [init 12.8, 18.8] [task 9.8, 22.4] (scenes 500) | **yes** |  | `perturb/S2_same_noise.csv` |
| perturb S3 other-noise correlation with original replicates, 0.1 mm | 0.450 [init 0.369, 0.516] (scenes 500) | 0.439 [init 0.359, 0.506] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S3 same, minus exact-replicate correlation, 0.1 mm | -0.043 [init -0.111, +0.019] [task -0.177, +0.063] (scenes 500) | -0.054 [init -0.122, +0.009] [task -0.183, +0.050] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S2 same-noise outcome flips vs level 0, 1 mm, % | 20.4 [init 17.0, 23.8] [task 14.6, 26.2] (scenes 500) | 20.4 [init 17.0, 23.8] [task 15.0, 25.6] (scenes 500) | no |  | `perturb/S2_same_noise.csv` |
| perturb S3 other-noise correlation with original replicates, 1 mm | 0.361 [init 0.280, 0.429] (scenes 500) | 0.355 [init 0.275, 0.423] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S3 same, minus exact-replicate correlation, 1 mm | -0.133 [init -0.206, -0.066] [task -0.239, -0.056] (scenes 500) | -0.139 [init -0.212, -0.071] [task -0.244, -0.063] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S2 same-noise outcome flips vs level 0, 3 mm, % | 25.0 [init 21.4, 28.6] [task 16.0, 33.2] (scenes 500) | 25.0 [init 21.4, 28.6] [task 16.2, 33.0] (scenes 500) | no |  | `perturb/S2_same_noise.csv` |
| perturb S3 other-noise correlation with original replicates, 3 mm | 0.216 [init 0.132, 0.291] (scenes 500) | 0.213 [init 0.130, 0.289] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S3 same, minus exact-replicate correlation, 3 mm | -0.278 [init -0.365, -0.193] [task -0.364, -0.201] (scenes 500) | -0.281 [init -0.368, -0.196] [task -0.364, -0.208] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S2 same-noise outcome flips vs level 0, 10 mm, % | 27.2 [init 23.6, 30.8] [task 18.6, 35.6] (scenes 500) | 27.2 [init 23.6, 30.8] [task 18.6, 35.6] (scenes 500) | no |  | `perturb/S2_same_noise.csv` |
| perturb S3 other-noise correlation with original replicates, 10 mm | 0.178 [init 0.090, 0.251] (scenes 500) | 0.175 [init 0.089, 0.248] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S3 same, minus exact-replicate correlation, 10 mm | -0.316 [init -0.405, -0.233] [task -0.462, -0.201] (scenes 500) | -0.319 [init -0.406, -0.238] [task -0.464, -0.204] (scenes 500) | **yes** |  | `perturb/S3_different_noise.csv` |
| perturb S2 fresh-noise flips (level 0 vs seeds 2-5), % | 18.5 [init 16.2, 20.9] [task 11.7, 25.3] (scenes 500) | 18.7 [init 16.4, 21.1] [task 12.0, 25.3] (scenes 500) | **yes** |  | `perturb/S2_same_noise.csv` |
| perturb S4 one rollout from the level-0 (re-run) scene as predictor (m = 1), AUROC % | 73.7 [init 70.0, 77.1] [task 68.8, 79.0] (scenes 500, n_pairs 4214) | 73.5 [init 69.8, 76.9] [task 68.7, 78.6] (scenes 500, n_pairs 4254) | **yes** |  | `perturb/S4_replicate_reference.csv` |
| perturb S4 one rollout from the level-0.1 mm scene as predictor (m = 1), AUROC % | 74.4 [init 70.7, 78.1] [task 68.6, 82.0] (scenes 500, n_pairs 3804) | 73.6 [init 69.8, 77.3] [task 68.2, 81.1] (scenes 500, n_pairs 3867) | **yes** |  | `perturb/S4_replicate_reference.csv` |
| perturb S4 one rollout from the level-1 mm scene as predictor (m = 1), AUROC % | 68.7 [init 65.0, 72.4] [task 62.8, 73.1] (scenes 500, n_pairs 4256) | 68.4 [init 64.6, 72.2] [task 62.7, 72.9] (scenes 500, n_pairs 4256) | **yes** |  | `perturb/S4_replicate_reference.csv` |
| perturb S4 one rollout from the level-3 mm scene as predictor (m = 1), AUROC % | 61.5 [init 57.5, 65.7] [task 57.7, 66.9] (scenes 500, n_pairs 4099) | 61.3 [init 57.4, 65.5] [task 57.6, 66.5] (scenes 500, n_pairs 4099) | **yes** |  | `perturb/S4_replicate_reference.csv` |
| perturb S4 one rollout from the level-10 mm scene as predictor (m = 1), AUROC % | 59.0 [init 54.8, 63.0] [task 51.8, 63.3] (scenes 500, n_pairs 4390) | 58.8 [init 54.7, 62.8] [task 51.6, 63.2] (scenes 500, n_pairs 4390) | **yes** |  | `perturb/S4_replicate_reference.csv` |
| sensor N1 failure rate noisy - clean (matched), points | -0.2 [init -2.3, +1.9] [task -2.0, +1.5] (scenes 500) | -0.1 [init -2.1, +2.0] [task -1.9, +1.7] (scenes 500) | **yes** |  | `sensor/N1_failure_rate.csv` |
| sensor N1 failure rate noisy, % | 30.9 [init 28.0, 33.7] [task 19.3, 42.6] (scenes 500) | 30.9 [init 28.0, 33.7] [task 19.3, 42.6] (scenes 500) | no |  | `sensor/N1_failure_rate.csv` |
| sensor N2 same-noise outcome flips with image noise, % | 16.9 [init 14.7, 19.2] [task 11.0, 22.7] (scenes 500, pairs 1500) | 16.9 [init 14.7, 19.2] [task 11.0, 22.7] (scenes 500, pairs 1500) | no |  | `sensor/N2_same_noise.csv` |
| sensor N2 new-noise-seed flips (same scenes), % | 18.4 [init 16.4, 20.5] [task 12.3, 24.6] (scenes 500, pairs 1500) | 18.5 [init 16.4, 20.5] [task 12.3, 24.6] (scenes 500, pairs 1500) | **yes** |  | `sensor/N2_same_noise.csv` |
| sensor N2 same-noise flips minus new-noise flips, points | -1.6 [init -3.4, +0.2] [task -2.7, -0.4] (scenes 500, pairs 1500) | -1.6 [init -3.4, +0.2] [task -2.7, -0.5] (scenes 500, pairs 1500) | no |  | `sensor/N2_same_noise.csv` |
| sensor N3 within-scene correlation among noisy rollouts | 0.452 [init 0.378, 0.516] [task 0.373, 0.552] (scenes 500, noisy_pairs 1500) | 0.452 [init 0.378, 0.516] [task 0.373, 0.552] (scenes 500, noisy_pairs 1500) | no |  | `sensor/N3_icc.csv` |
| sensor N3 noisy minus clean (matched) correlation | +0.004 [init -0.069, +0.082] [task -0.049, +0.051] (scenes 500, noisy_pairs 1500) | +0.004 [init -0.069, +0.081] [task -0.049, +0.051] (scenes 500, noisy_pairs 1500) | no |  | `sensor/N3_icc.csv` |
| sensor N4 noisy x clean, same noise seed | 0.522 [init 0.453, 0.577] (scenes 500, diff_pairs 6750) | 0.522 [init 0.453, 0.577] (scenes 500, diff_pairs 6750) | no |  | `sensor/N4_cross.csv` |
| sensor N4 noisy x clean, other noise seeds | 0.460 [init 0.400, 0.510] (scenes 500, diff_pairs 6750) | 0.459 [init 0.399, 0.509] (scenes 500, diff_pairs 6750) | **yes** |  | `sensor/N4_cross.csv` |
| sensor N4 other-noise minus clean-among | -0.020 [init -0.054, +0.013] [task -0.075, +0.024] (scenes 500, diff_pairs 6750) | -0.020 [init -0.055, +0.013] [task -0.075, +0.023] (scenes 500, diff_pairs 6750) | no |  | `sensor/N4_cross.csv` |
| replan S1 failure rate r5 - r10 (matched), points | +1.6 [init -0.9, +3.9] [task -2.3, +5.7] (scenes 500) | +1.7 [init -0.8, +4.1] [task -2.3, +6.0] (scenes 500) | **yes** |  | `replan/S1_failure_rate.csv` |
| replan S1 failure rate r5, % | 32.7 [init 29.7, 35.7] [task 19.5, 46.3] (scenes 500) | 32.7 [init 29.7, 35.7] [task 19.5, 46.3] (scenes 500) | no |  | `replan/S1_failure_rate.csv` |
| replan S2 within-scene correlation, r5 | 0.474 [init 0.393, 0.535] [task 0.420, 0.539] (scenes 500, r5_pairs 1500) | 0.474 [init 0.393, 0.535] [task 0.420, 0.539] (scenes 500, r5_pairs 1500) | no |  | `replan/S2_icc.csv` |
| replan S2 r5 minus r10 (matched) correlation | +0.026 [init -0.063, +0.113] [task -0.064, +0.107] (scenes 500, r5_pairs 1500) | +0.026 [init -0.063, +0.113] [task -0.064, +0.107] (scenes 500, r5_pairs 1500) | no |  | `replan/S2_icc.csv` |
| replan S4 r5 x r10, same noise seed | 0.409 [init 0.342, 0.464] (scenes 500, diff_pairs 6750) | 0.405 [init 0.338, 0.461] (scenes 500, diff_pairs 6750) | **yes** |  | `replan/S4_cross_setting.csv` |
| replan S4 r5 x r10, different noise seed | 0.393 [init 0.331, 0.444] (scenes 500, diff_pairs 6750) | 0.393 [init 0.332, 0.444] (scenes 500, diff_pairs 6750) | no |  | `replan/S4_cross_setting.csv` |
| replan S4 same-noise minus r10-among | -0.071 [init -0.129, -0.012] [task -0.134, -0.005] (scenes 500, diff_pairs 6750) | -0.074 [init -0.134, -0.016] [task -0.135, -0.008] (scenes 500, diff_pairs 6750) | **yes** |  | `replan/S4_cross_setting.csv` |
| replan S4 different-noise minus r10-among | -0.086 [init -0.135, -0.039] [task -0.128, -0.052] (scenes 500, diff_pairs 6750) | -0.086 [init -0.136, -0.039] [task -0.127, -0.052] (scenes 500, diff_pairs 6750) | no |  | `replan/S4_cross_setting.csv` |
| perturb_rep D1 within displaced scene (3 rollouts, Q27 a) | empty file in the snapshot (0 campaign-8 episodes) | 0.490 [init 0.413, 0.558] [task 0.406, 0.593] | new |  | `perturb_rep/D1_within.csv` |
| perturb_rep D1 within displaced minus within original (same seeds) | empty file in the snapshot (0 campaign-8 episodes) | +0.042 [init -0.049, +0.132] [task +0.011, +0.093] | new |  | `perturb_rep/D1_within.csv` |
| perturb_rep D2 displaced x original, different noise seed (Q27 b) | 0.212 [init 0.128, 0.287] [task 0.161, 0.275] (scenes 500, diff_pairs 2250) | 0.246 [init 0.175, 0.305] [task 0.216, 0.279] (scenes 500, diff_pairs 6750) | **yes** |  | `perturb_rep/D2_cross.csv` |
| perturb_rep D2 displaced x original, same noise seed | 0.253 [init 0.139, 0.349] (scenes 500, diff_pairs 2250) | 0.257 [init 0.176, 0.322] (scenes 500, diff_pairs 6750) | **yes** |  | `perturb_rep/D2_cross.csv` |
| perturb_rep D2 different-seed cross minus original-among | -0.267 [init -0.348, -0.183] [task -0.350, -0.189] (scenes 500, diff_pairs 2250) | -0.233 [init -0.302, -0.169] [task -0.291, -0.184] (scenes 500, diff_pairs 6750) | **yes** |  | `perturb_rep/D2_cross.csv` |
| perturb_rep D3 latent correlation (original all exact) | empty file in the snapshot (0 campaign-8 episodes) | 0.507 [init 0.380, 0.618] [task 0.461, 0.563] | new |  | `perturb_rep/D3_latent.csv` |

## 3. Registered predictions resting on the S-D campaigns (value, registered range, inside / outside)

| prediction part | registered range / threshold | before | after | after inside? |
|---|---|---|---|---|
| Q17 (a) other-noise minus exact correlation, 0.1 mm | abs(x) <= 0.08 | -0.043 | -0.054 | inside (before: inside) |
| Q17 (a) other-noise minus exact correlation, 1 mm | abs(x) <= 0.08 | -0.133 | -0.139 | outside (before: outside) |
| Q17 (a) other-noise correlation, 10 mm | 0.25-0.40 | 0.178 | 0.175 | outside (before: outside) |
| Q17 (b) same noise, 0.1 mm: outcome changes, % of scenes | 4-12 % | 15.2 | 15.8 | outside (before: outside) |
| Q23 failure rate r5 - r10 (matched), points | abs(x) < 8 | 1.6 | 1.7 | inside (before: inside) |
| Q23 within-scene correlation r5 | 0.35-0.50 | 0.474 | 0.474 | inside (before: inside) |
| Q23 correlation across intervals, same noise seed | >= 0.35 | 0.409 | 0.405 | inside (before: inside) |
| Q23 correlation across intervals, different noise seed | >= 0.35 | 0.393 | 0.393 | inside (before: inside) |
| Q26 (a) same noise seed: image noise changes the outcome, % of scenes | 12-22 % | 16.9 | 16.9 | inside (before: inside) |
| Q26 (b) within-task correlation among noisy rollouts | >= 0.40 | 0.452 | 0.452 | inside (before: inside) |
| Q26 (b) noisy x clean rollouts of other seeds | >= 0.40 | 0.460 | 0.459 | inside (before: inside) |
| Q26 (c) failure rate noisy - clean (matched), points | abs(x) < 4 | -0.2 | -0.1 | inside (before: inside) |
| Q27 (a) within-task correlation among the 3 rollouts of a 3 mm displaced scene (pipeline D1) | 0.40-0.55 | empty file in the snapshot | 0.490 | inside |
| Q27 (b) displaced x original, different noise seeds (pipeline D2) | 0.17-0.27 | 0.212 | 0.246 | inside (before: inside) |
| Q27 (a) lead check: within displaced scene (scripts/lead_check_perturb_rep.py on the S-D overlay; no before value: no campaign-8 episode in the snapshot) | 0.40-0.55 | - | 0.490 [0.411, 0.553] | inside |
| Q27 (b) lead check: displaced x original, different noise seed (scripts/lead_check_perturb_rep.py on the S-D overlay; no before value: no campaign-8 episode in the snapshot) | 0.17-0.27 | - | 0.258 [0.193, 0.322] | inside |

### Other registered predictions named in the brief (Q13-Q22, Q25): old value, new value, threshold

| prediction | quantity | registered threshold | before | after | after inside? | rebuilt by |
|---|---|---|---|---|---|---|
| Q14 (first half) | best pre-execution predictor, same-task AUROC (post hoc best; M6 = inner-CV selected) | >= 62 | 60.7 (M3+plan); M6 55.3 | 60.7 (M3+plan); M6 54.7 | outside | S-C1 (results/pre) |
| Q14 (second half) | replicate reference (m = 1 ... 4) minus best predictor, points | > 10 | 13.3 to 24.0 | 13.3 to 24.0 | inside | S-B / S-C1 (results/rep, results/pre) |
| Q20 (first half) | best model (M3+plan) gain from 20 to 40 scenes, points | < 3 | +3.3 | +3.5 | outside | S-C1 (results/pre_curve) |
| Q20 (second half) | equal budget 8 x 5 - 40 x 1 (M3+plan), points | < 0 | -3.8 [-5.8, -1.5] | -3.8 [-5.7, -1.4] | inside | S-C1 (results/pre_curve) |
| Q13 | (a) twin pairs (discordant, at risk, q025): no learned probe more than 5 above STAC-Single (seed means) | max <= +5 | STAC 61.7; best seed mean safe_mlp +2.4; best ensemble safe_mlp +6.1 | STAC 61.1; best seed mean safe_mlp +0.7; best ensemble full +1.6 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q13 | (b) SAFE's first call 50 ± 5: safe_mlp (seed mean, first_call) | abs(x - 50) <= 5 | 53.5 | 53.2 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q13 | (b) SAFE's first call 50 ± 5: safe_lstm (seed mean, first_call) | abs(x - 50) <= 5 | 55.8 | 55.4 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q18 | matched pairs: no learned probe more than 4 above STAC-Single at q = .25 | max <= +4 | best full -0.2 | best full -1.5 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q18 | (±5 at q = .50) | abs(max) <= 5 | best full -0.0 | best feat_only -0.7 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q19 | (a) replicate gate + monitor at least 10 points above the monitor (R3 − R1b, 10 %, per-fold, uncharged) | >= +10 | +17.2 [+12.0, +22.2] | +20.1 [+15.5, +24.7] | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q19 | (a') same, charged (round 5: like-for-like) | >= +10 (reported, round 5) | +10.6 [+7.5, +13.6] | +12.4 [+9.6, +15.1] | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q19 | (b) monitor (R1, 10 %) at least 10 points weaker in clean-history scenes | >= 10 | overall 51.5 − clean-history (k = 0) 45.4 = 6.1 | overall 47.9 − clean-history (k = 0) 41.9 = 6.0 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q21 | tube (tube_all_hold) at least 5 above STAC-Single at q = .25 | >= +5 | +0.4 | +0.5 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q21 | tube (tube_all_hold) at least 8 above STAC-Single at q = .50 | >= +8 | -1.3 | -2.0 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q21 | decision gain at least 5 (T3 − R3, 10 %) | >= +5 | +4.3 | +3.7 | (see S-C2) | S-C2 (quoted from results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |
| Q15 | - | - | - | - | - | π0 (campaign 3b, results/rep_pi0): NOT YET RE-RUN; no value |
| Q22 | - | - | - | - | - | π0 diagnosis (results/pi0_diag): NOT YET RE-RUN; no value |
| Q16 | - | - | - | - | - | results/safe_own: CPU only on SAFE's released rollouts, no GPU-0 input (not affected) |
| Q25 | - | - | - | - | - | results/rep_probes_sweep: stage S-C3 still running (tmux ap-g0c-SC3); not rebuilt yet |

## 4. Claim-level changes (DR1 (3), mechanical part), all csv files of the five directories

### 4a. Interval of a difference moving between excluding and including zero (52)

From `results/gpu0_rerun/compare_S-D_intervals_<dir>.csv` (csv rows; the same statements repeated in summary.md are in compare_S-D.md).

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| perturb | S2_same_noise.csv | row 1 | dis_minus_fresh_init | [-0.0625125, -0.004987500000000068] | [-0.059512499999999996, 0.0005] |
| perturb | S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | d_task | [-0.0033333333333333288, 0.03266666666666667] | [0.008333333333333335, 0.03266666666666667] |
| perturb | S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_task | [-0.01666666666666666, 0.0688888888888889] | [0.003333333333333335, 0.07666666666666665] |
| perturb | S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task | [-0.28773877375645124, 0.04627853630726658] | [-0.28853240172337713, -0.019033292725904982] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_minus_among_init | [-0.03300000000000001, 0.013999999999999999] | [-0.03566666666666667, -0.004333333333333335] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_init | [-0.662864067027794, 0.03774805867126835] | [0.002764499801458653, 0.18000725487230634] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | disagree_diff_seed_minus_among_init | [-0.003024999999999999, 0.198] | [0.02130833333333334, 0.2080166666666666] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_seed_minus_among_init | [-0.05502500000000002, 0.11802499999999985] | [0.00464166666666666, 0.15767499999999995] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_seed_minus_among_init | [-0.2580407677904957, 0.10009323960532387] | [-0.330232898919981, -0.010990540067913572] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_cross_diff_seed_init | [-0.10556436798230488, 0.3352940568949463] | [0.08270301941635225, 0.4199344102250074] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | disagree_diff_seed_minus_among_init | [-0.013333333333333303, 0.17733333333333334] | [0.00666666666666667, 0.14269999999999985] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_cross_diff_seed_init | [-0.0017025805414155753, 0.3642302477631077] | [0.05997149137930674, 0.3441111440685499] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_diff_seed_minus_among_init | [-0.34876778312681117, 0.022120130565845858] | [-0.2833938137700965, -0.009365508693854675] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | icc_cross_diff_seed_init | [-0.06573594332244422, 0.3274383423696446] | [0.042374009433196066, 0.30953572212006125] |
| perturb_rep | D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | disagree_diff_seed_minus_among_init | [-0.0009999999999999987, 0.11802499999999987] | [0.006999999999999998, 0.13767499999999996] |
| replan | S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_same_minus_among_task | [-0.0024000000000000093, 0.028799999999999992] | [0.004666666666666661, 0.029113888888888866] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_init | [-0.001184167718663565, 0.021637743422335827] | [0.0011874557697293322, 0.021893815184223706] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_task | [-0.004010829413912336, 0.027614031696946262] | [0.0005565044579861192, 0.02268190734121255] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_init | [0.008458688972865325, 0.03665135164013249] | [-0.0011827496072139643, 0.01870407865074726] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_task | [0.005715478653057072, 0.04338061920747281] | [-0.0033185837185481597, 0.022020065633433873] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_init | [-0.01592004612623143, 0.014269356567945398] | [0.01091248693164585, 0.036821032895739805] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_task | [-0.022742946364928872, 0.020487541260156433] | [0.010325400679941725, 0.03949849777435984] |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_init | [0.016616603424279827, 0.044586181806862794] | [-1.3766519823787696e-05, 0.019814870559903667 |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_task | [0.017354236782530556, 0.0472954511346248] | [-0.00154669299772392, 0.021563438387254115] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_init | [-0.001184167718663565, 0.021637743422335827] | [0.0011874557697293322, 0.021893815184223706] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_task | [-0.004010829413912336, 0.027614031696946262] | [0.0005565044579861192, 0.02268190734121255] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_init | [-0.03512854149161931, -0.004624210670433408] | [-0.005319622170061339, 0.020040123996680963] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_task | [-0.041851337839425455, -0.0032684398536061672 | [-0.015534933708448636, 0.02439063552485235] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_init | [0.008458688972865325, 0.03665135164013249] | [-0.0011827496072139643, 0.01870407865074726] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_task | [0.005715478653057072, 0.04338061920747281] | [-0.0033185837185481597, 0.022020065633433873] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_init | [-0.023646461442400263, 0.009447068083431704] | [0.004087431418853107, 0.03653743624279864] |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_init | [0.016616603424279827, 0.044586181806862794] | [-1.3766519823787696e-05, 0.019814870559903667 |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_task | [0.017354236782530556, 0.0472954511346248] | [-0.00154669299772392, 0.021563438387254115] |

### 4a'. Interval statements of other quantities (correlations, rates; csv rows) moving between excluding and including zero (9)

DR1 (3) names 'an interval statement' without restricting it to differences; listed separately here (g0b_compare.py flags them; the master's comparison lists only difference rows).

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_same_seed_init | [0.0, 0.1] | [0.006666666666666666, 0.07333333333333333] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_same_seed_init | [-0.05263157894736843, -0.0101010101010101] | [-0.01694915254237289, 0.48630136986301364] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | icc_cross_same_seed_init | [0.025341130604288494, 0.6326314616755779] | [-0.0069366748713358736, 0.4630369310095956] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_cross_same_seed_init | [-0.03951984548999477, 0.5164835164835165] | [0.13896014377209076, 0.4925714285714285] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | icc_cross_same_seed_init | [-0.1363636363636364, 0.4057724957555179] | [0.10064896240106704, 0.47718843558693413] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | icc_cross_same_seed_init | [-0.11111111111111106, 0.6677740863787375] | [0.004865103936311346, 0.6090614994609823] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_cross_same_seed_init | [-0.1284722222222222, 0.4486549742847952] | [0.04990953859232609, 0.4318253959093217] |
| perturb_rep | D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | disagree_same_seed_init | [0.0, 0.14] | [0.06666666666666667, 0.21333333333333332] |
| review_controls | C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls >= 10 | task | [0.0, 0.391304347826087] | [0.25, 0.34782608695652173] |

### 4b. Sign of a difference reverses (7)

Point estimate of every csv column with interval columns whose label is a difference (heuristic of `scripts/g0b_compare.py`).

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed | -0.005961 | +0.5076 |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among | -0.3603 | +0.1532 |
| replan | S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among | -0.01067 | +0.002667 |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | budget=0.1 | d_lost | -0.02048 | +0.007018 |
| review_controls | C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | budget=0.1 | d_lost | -0.007607 | +0.02047 |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | budget=0.1 | d_lost | -0.01404 | +0.01053 |
| review_controls | C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | budget=0.1 | d_lost | -0.00117 | +0.02398 |

## 5. How S-D was run and what is not in the tables

- `bash scripts/g0b_rebuild.sh S-D` (real), 2026-11-21 05:31-05:35, checkpoint e1614f3 (my checkpoint before it: e692f9b); 7 of 7 steps rc 0 (D01 11 s, D02 22 s, D03 64 s, D04 28 s, D05 38 s, D06 50 s, D07 10 s); no GPU-0 assertion. Log `logs/gpu0_rerun/g0b_rebuild_S-D.log`, step logs `logs/gpu0_rerun/g0b_step_S-D_D0*.log`.
- Three fixes to the rebuild machinery before the real run (JOURNAL.md, [exp-G0E] 05:2x; originals in `scratch/g0e/orig/`): (1) the GPU-0 file index listed `data/smolvla_nominal/_validate_sensor/a_sd0/.../seed2__init5.npz` because a GPU-0 CRASH record of that key exists (no file written by GPU 0); the file on disk is the GPU-1 episode of the same key (size = its file_bytes, mtime = its end): not indexed any more (only such case in data/); (2) step D01 now also runs `scripts/t7_c2_pct.py` (the amended range rule 'pct' that `t7_finite` reads; without it D07 stopped with KeyError); (3) `_validate_perturb_rep` and `_validate_replan_r5` are overlay views, so D07 writes their checks.json inside the overlay (before: the hook stopped the write into data/). No episode was re-run (none was needed).
- D07 validation: sensor (campaign 7) ALL CHECKS PASS (a, b, c, d, f), as in the snapshot. Displaced replicates (campaign 8): **FAIL: 4** — check (4) 'recording format vs campaign 4' lists record fields only in campaign 4: `rerun_of_gpu0`, `source_dir`, the provenance fields that the valid-set builder adds to campaign4_valid; npz arrays identical; checks (1)-(3), (5), (6) as in the snapshot. Criterion not changed. Displacement hook (`_validate_perturb`, now the GPU-1 re-runs): every boolean of checks.json equal to the original (ALL_PASS check1 False, check2 / check3 / no_errors True, as originally). Re-plan validation: 384 booleans, 4 differ, all raw-XML-text equality against campaign-1 seed 0 / 1 episodes (bcd 1, 10, 15, 17; the XML without content_type attributes compares equal where it did before).
- New checks.json files (inside the overlay, not in data/): `scratch/g0b/out/real_S-D/root/data/smolvla_nominal/{_validate_perturb,_validate_sensor,_validate_perturb_rep,_validate_replan_r5}/checks.json`.
- Not rebuilt (no script writes them): `results/perturb/validation.md` and `results/replan/validation.md` (hand-written; originals in the snapshot and in `results/gpu0_rerun/g0b_superseded/S-D/`). The *_v1_* validation files are historical copies, also only in the snapshot.
- π0: no S-D step reads π0 data; replan / sensor assert their reference rows against the SmolVLA rows of the pending `results/rep_pi0` P3 table (S-C2). No π0 row exists in the S-D outputs.
