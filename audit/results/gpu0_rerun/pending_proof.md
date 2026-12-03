# Proof: π0-pending mode leaves SmolVLA / π0.5 numbers bit-identical

A = original code path (G0B_PI0_PENDING unset), B = pending mode (results/rep_pi0 EMPTY before g0b_rep_pi0_pending.py; no π0 input exists in B). Inputs: snapshot results_before_gpu0_rerun/ (switch off). 'identical' = every value equal bit for bit (NaN = NaN) on the columns both files have; the pending-mode extra column `status` is not compared.

| table | result | detail |
|---|---|---|
| rep_pi0 P3 SmolVLA rows: A vs snapshot | **identical** | 5 rows x 10 columns identical |
| rep_pi0 P3 SmolVLA rows: B (pending) vs A | **identical** | 5 rows x 10 columns identical |
| rep_pi0 P3 π0 rows in B | pending | 5 rows, value NaN, status 'pi0: NOT YET RE-RUN on GPU 1 (GPU-0 episodes excluded); filled in stage S-F' |
| rep_decomp/decomp_smolvla.csv: A vs snapshot | **identical** | byte-identical files |
| rep_decomp/decomp_smolvla.csv: B vs A | **identical** | byte-identical files |
| rep_decomp/decomp_smolvla_per_task.csv: A vs snapshot | **identical** | byte-identical files |
| rep_decomp/decomp_smolvla_per_task.csv: B vs A | **identical** | byte-identical files |
| rep_decomp/reviewer_compare.csv: A vs snapshot | **identical** | byte-identical files |
| rep_decomp/reviewer_compare.csv: B vs A | **identical** | byte-identical files |
| rep_decomp/audit_first_call.csv: A vs snapshot | **identical** | byte-identical files |
| rep_decomp/audit_first_call.csv: B vs A | **identical** | byte-identical files |
| rep_decomp/decomp_pi0.csv in B | pending | 1 row(s) |
| rep_pi05_s012/campaign_A1_betabinom_fits.csv: B vs A | **identical** | 10 rows x 6 columns identical |
| rep_pi05_s012/campaign_A1_icc.csv: B vs A | **identical** | 11 rows x 15 columns identical |
| rep_pi05_s012/campaign_A1_k_distribution.csv: B vs A | **identical** | 44 rows x 8 columns identical |
| rep_pi05_s012/campaign_A2_oracle_ceiling.csv: B vs A | **identical** | 3 rows x 13 columns identical |
| rep_pi05_s012/campaign_A2_reference_auroc.csv: B vs A | **identical** | 2 rows x 11 columns identical |
| rep_pi05_s012/campaign_A4_event_aligned.csv: B vs A | **identical** | 154 rows x 10 columns identical |
| rep_pi05_s012/campaign_A4_matched_pairs.csv: B vs A | **identical** | 198 rows x 14 columns identical |
| rep_pi05_s012/campaign_A5_types.csv: B vs A | **identical** | 7 rows x 19 columns identical |
| rep_pi05_s012/campaign_F_failures_per_task.csv: B vs A | **identical** | 10 rows x 7 columns identical |
| rep_pi05_s012/campaign_F_k_vs_binomial.csv: B vs A | **identical** | 4 rows x 5 columns identical |
| rep_pi05_s012/campaign_P2_cells.csv: B vs A | **identical** | 500 rows x 10 columns identical |
| rep_pi05_s012/campaign_P2_correlation.csv: B vs A | **identical** | 11 rows x 22 columns identical |
| rep_pi05_s012/campaign_P2_cross_reference.csv: B vs A | **identical** | 2 rows x 8 columns identical |
| rep_pi05_s012/campaign_P2_type_agreement.csv: B vs A | **identical** | 1 rows x 7 columns identical |
| rep_pi05_s012/campaign_P3_level_table.csv (SmolVLA, π0.5 rows): B vs A | **identical** | 10 rows x 10 columns identical |
| rep_pi05_s012/campaign_P3_level_table.csv: A vs snapshot | **identical** | 15 rows x 10 columns identical |
| rep_pi05_s012/campaign_P4_cells.csv | π0 x π0.5 table | absent in B (pending: not written) |
| rep_pi05_s012/campaign_P4_correlation.csv | π0 x π0.5 table | absent in B (pending: not written) |
| rep_pi05_s012/campaign_P4_cross_reference.csv | π0 x π0.5 table | absent in B (pending: not written) |
| rep_pi05_s012/campaign_P4_three_policies.csv (SmolVLA, π0.5 rows): B vs A | **identical** | 2 rows x 11 columns identical |
| rep_pi05_s012/campaign_P4_type_agreement.csv | π0 x π0.5 table | absent in B (pending: not written) |
| rep_pi05_s012/episodes.csv: B vs A | **identical** | 1522 rows x 21 columns identical |
| replan/S0_status.csv: B vs A | **identical** | 1500 rows x 16 columns identical |
| replan/S0_status.csv: A vs snapshot | **identical** | 1500 rows x 16 columns identical |
| replan/S1_failure_rate.csv: B vs A | **identical** | 13 rows x 28 columns identical |
| replan/S1_failure_rate.csv: A vs snapshot | **identical** | 13 rows x 28 columns identical |
| replan/S2_icc.csv: B vs A | **identical** | 14 rows x 26 columns identical |
| replan/S2_icc.csv: A vs snapshot | **identical** | 14 rows x 26 columns identical |
| replan/S3_reference_auroc.csv: B vs A | **identical** | 17 rows x 11 columns identical |
| replan/S3_reference_auroc.csv: A vs snapshot | **identical** | 17 rows x 11 columns identical |
| replan/S4_cross_setting.csv: B vs A | **identical** | 13 rows x 48 columns identical |
| replan/S4_cross_setting.csv: A vs snapshot | **identical** | 13 rows x 48 columns identical |
| replan/S5_stac_single.csv: B vs A | **identical** | 13 rows x 11 columns identical |
| replan/S5_stac_single.csv: A vs snapshot | **identical** | 13 rows x 11 columns identical |
| sensor/N0_status.csv: B vs A | **identical** | 1500 rows x 21 columns identical |
| sensor/N0_status.csv: A vs snapshot | **identical** | 1500 rows x 21 columns identical |
| sensor/N1_failure_rate.csv: B vs A | **identical** | 13 rows x 28 columns identical |
| sensor/N1_failure_rate.csv: A vs snapshot | **identical** | 13 rows x 28 columns identical |
| sensor/N2_divergence.csv: B vs A | **identical** | 6 rows x 13 columns identical |
| sensor/N2_divergence.csv: A vs snapshot | **identical** | 6 rows x 13 columns identical |
| sensor/N2_per_episode.csv: B vs A | **identical** | 1500 rows x 10 columns identical |
| sensor/N2_per_episode.csv: A vs snapshot | **identical** | 1500 rows x 10 columns identical |
| sensor/N2_same_noise.csv: B vs A | **identical** | 16 rows x 27 columns identical |
| sensor/N2_same_noise.csv: A vs snapshot | **identical** | 16 rows x 27 columns identical |
| sensor/N3_icc.csv: B vs A | **identical** | 14 rows x 25 columns identical |
| sensor/N3_icc.csv: A vs snapshot | **identical** | 14 rows x 25 columns identical |
| sensor/N4_cross.csv: B vs A | **identical** | 13 rows x 43 columns identical |
| sensor/N4_cross.csv: A vs snapshot | **identical** | 13 rows x 43 columns identical |
| sensor/N4_replicate_reference.csv: B vs A | **identical** | 10 rows x 11 columns identical |
| sensor/N4_replicate_reference.csv: A vs snapshot | **identical** | 10 rows x 11 columns identical |
| sensor/N5_stac_single.csv: B vs A | **identical** | 12 rows x 10 columns identical |
| sensor/N5_stac_single.csv: A vs snapshot | **identical** | 12 rows x 10 columns identical |

**ALL IDENTICAL**
