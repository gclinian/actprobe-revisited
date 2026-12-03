**Read first.** Stage S-C1 (real, 11:22, commit 487cc19): `results/own`, `results/pre`, `results/pre_curve` rebuilt from campaign1_valid 4,000 of 4,000 keys (no PARTIAL label left). `results/own/audit/metrics_*`, bootstrap, alarms, summaries and everything that reads the probes (runs/) are stage-S-C2 outputs and are absent here (they appear under 'only before'). Zero crossings flagged for difference rows only; full listings compare_S-C1_intervals_<dir>.csv; headline table headline_S-C1.md.

# Comparison after stage S-C1 (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-20 11:22:21 by scripts/g0b_rebuild.sh; commit 487cc19; failed steps 0; steps: C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C20 C22 C23

## `<AUDIT_ROOT>/results/own` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/own`

Directory summary: 45 files on both sides, 190339 numeric cells compared, 54154 different in 35 files, largest absolute difference 2.34212e+06; only after: 0, only before: 35.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| twins_bootstrap.csv | 33516 | 14281 | 1 | 0 / 40425 |
| failure_types_t5_event_aligned.csv | 17199 | 6629 | 30 | 0 / 0 |
| twins.csv | 10080 | 5465 | 56 | 0 / 24864 |
| failure_types_t4_auroc.csv | 11250 | 5129 | 121 | 0 / 0 |
| audit/dataset/audit_eps.json | 36000 | 4622 | 202 | 0 / 0 |
| failure_types.md | 10681 | 3764 | 121 | 19 / 14 |
| twins.md | 6699 | 3593 | 22.5 | 0 / 8480 |
| failure_types_t6_lead_time.csv | 6120 | 2968 | 50 | 90 / 0 |
| descriptives_v1.json | 2745 | 2701 | 2.34212e+06 | 640 / 0 |
| failure_types_t6_band_lead_time.csv | 2400 | 820 | 5.5 | 0 / 0 |
| failure_types_twins.md | 1418 | 594 | 4 | 0 / 0 |
| labels_v1.md | 975 | 501 | 123968 | 300 / 115 |
| failure_types_t6_band_clock_reference.csv | 1200 | 469 | 3.9216 | 0 / 0 |
| failure_types_twins_b3_twin_auroc.csv | 720 | 431 | 4 | 0 / 0 |
| failure_types_t6c_pre_event_vs_chance.csv | 504 | 342 | 3.49 | 0 / 0 |
| failure_types_twins_b4_event_aligned.csv | 990 | 312 | 3 | 0 / 0 |
| failure_types_t6b_calibrated.csv | 432 | 273 | 5.5555 | 108 / 108 |
| descriptives_v1.md | 268 | 198 | 654 | 704 / 315 |
| repeatability.md | 505 | 196 | 86 | 0 / 0 |
| repeatability.csv | 1332 | 193 | 86 | 0 / 0 |
| task_stats_v1.json | 263 | 133 | 135 | 49 / 0 |
| labels_v2.md | 1289 | 119 | 600 | 1 / 1 |
| labels_v3.md | 1321 | 115 | 600 | 1 / 1 |
| failure_types_t6_band_false_alarms.csv | 150 | 96 | 2 | 0 / 0 |
| audit/dataset/episodes.csv | 23952 | 53 | 102 | 48 / 48 |
| failure_types_labelchecks.md | 249 | 47 | 6 | 0 / 0 |
| audit/counts.md | 421 | 26 | 2 | 0 / 0 |
| failure_types_counts.csv | 55 | 21 | 2 | 0 / 0 |
| task_stats_v2.json | 400 | 14 | 103 | 0 / 0 |
| task_stats_v3.json | 400 | 14 | 103 | 0 / 0 |
| twin_pairs.csv | 15936 | 14 | 10 | 64 / 64 |
| audit/dataset/manifest.json | 36 | 12 | 575 | 0 / 0 |
| failure_types_twins_b1_confusion_merged.csv | 64 | 4 | 1 | 0 / 0 |
| failure_types_twins_b1_confusion_raw.csv | 144 | 4 | 1 | 0 / 0 |
| audit/dataset/audit_info.json | 25 | 1 | 6.4 | 0 / 0 |
| audit/dataset/extra/failed.json | 0 | 0 | 0 | 0 / 0 |
| audit/dataset/failed_loads.json | 0 | 0 | 0 | 0 / 0 |
| audit/taskid_all40.json | 226 | 0 | 0 | 0 / 0 |
| audit/taskid_libero_10.json | 76 | 0 | 0 | 0 / 0 |
| audit/taskid_libero_goal.json | 76 | 0 | 0 | 0 / 0 |
| audit/taskid_libero_object.json | 76 | 0 | 0 | 0 / 0 |
| audit/taskid_libero_spatial.json | 76 | 0 | 0 | 0 / 0 |
| failure_types_t2_events.csv | 48 | 0 | 0 | 60 / 60 |
| failure_types_twins_b2_types.csv | 0 | 0 | 0 | 10 / 10 |
| twin_identity.json | 22 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| audit/counts.md | Per suite / table 1 / libero_goal | failures | 124 | 126 | 2 |
| audit/counts.md | Per suite / table 1 / libero_goal | successes | 876 | 874 | -2 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | seed 0 fail/n #1 | 8 | 10 | 2 |
| audit/counts.md | Per suite / table 1 / libero_10 | failures | 313 | 312 | -1 |
| audit/counts.md | Per suite / table 1 / libero_10 | successes | 687 | 688 | 1 |
| audit/counts.md | Per suite / table 1 / libero_spatial | failures | 215 | 214 | -1 |
| audit/counts.md | Per suite / table 1 / libero_spatial | successes | 785 | 786 | 1 |
| audit/counts.md | Per task / table 1 / libero_10 #9 | failures | 52 | 51 | -1 |
| audit/counts.md | Per task / table 1 / libero_10 #9 | seed 0 fail/n #1 | 22 | 21 | -1 |
| audit/counts.md | Per task / table 1 / libero_10 #9 | successes | 48 | 49 | 1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_cream_cheese_in_the_bowl | failures | 34 | 35 | 1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_cream_cheese_in_the_bowl | seed 0 fail/n #1 | 21 | 22 | 1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_cream_cheese_in_the_bowl | successes | 66 | 65 | -1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | failures | 22 | 23 | 1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | seed 1 fail/n #1 | 14 | 13 | -1 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | successes | 78 | 77 | -1 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_ | failures | 18 | 17 | -1 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_ | seed 0 fail/n #1 | 9 | 8 | -1 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_ | successes | 82 | 83 | 1 |
| audit/counts.md | Per task / table 1 / libero_10 #9 | failure rate | 0.52 | 0.51 | -0.01 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | failure rate | 0.22 | 0.23 | 0.01 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_ | failure rate | 0.18 | 0.17 | -0.01 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_cream_cheese_in_the_bowl | failure rate | 0.34 | 0.35 | 0.01 |
| audit/counts.md | Per suite / table 1 / libero_goal | failure rate | 0.124 | 0.126 | 0.002 |
| audit/counts.md | Per suite / table 1 / libero_10 | failure rate | 0.313 | 0.312 | -0.001 |
| audit/counts.md | Per suite / table 1 / libero_spatial | failure rate | 0.215 | 0.214 | -0.001 |
| audit/dataset/audit_eps.json | [642] | T_steps | 98 | 300 | 202 |
| audit/dataset/audit_eps.json | [739] | T_steps | 123 | 300 | 177 |
| audit/dataset/audit_eps.json | [761] | T_steps | 124 | 300 | 176 |
| audit/dataset/audit_eps.json | [735] | T_steps | 127 | 300 | 173 |
| audit/dataset/audit_eps.json | [751] | T_steps | 300 | 146 | -154 |
| audit/dataset/audit_eps.json | [784] | T_steps | 300 | 184 | -116 |
| audit/dataset/audit_eps.json | [740] | T_steps | 192 | 294 | 102 |
| audit/dataset/audit_eps.json | [150] | hs_hi | 8803 | 8872 | 69 |
| audit/dataset/audit_eps.json | [150] | hs_lo | 8786 | 8855 | 69 |
| audit/dataset/audit_eps.json | [151] | hs_hi | 8821 | 8890 | 69 |
| audit/dataset/audit_eps.json | [151] | hs_lo | 8803 | 8872 | 69 |
| audit/dataset/audit_eps.json | [152] | hs_hi | 9001 | 9070 | 69 |
| audit/dataset/audit_eps.json | [152] | hs_lo | 8983 | 9052 | 69 |
| audit/dataset/audit_eps.json | [153] | hs_hi | 9020 | 9089 | 69 |
| audit/dataset/audit_eps.json | [153] | hs_lo | 9001 | 9070 | 69 |
| audit/dataset/audit_eps.json | [154] | hs_hi | 9039 | 9108 | 69 |
| audit/dataset/audit_eps.json | [154] | hs_lo | 9020 | 9089 | 69 |
| audit/dataset/audit_eps.json | [155] | hs_hi | 9062 | 9131 | 69 |
| audit/dataset/audit_eps.json | [155] | hs_lo | 9039 | 9108 | 69 |
| audit/dataset/audit_eps.json | [156] | hs_hi | 9081 | 9150 | 69 |
| audit/dataset/audit_eps.json | [156] | hs_lo | 9062 | 9131 | 69 |
| audit/dataset/audit_eps.json | [157] | hs_hi | 9111 | 9180 | 69 |
| audit/dataset/audit_eps.json | [157] | hs_lo | 9081 | 9150 | 69 |
| audit/dataset/audit_eps.json | [158] | hs_hi | 9141 | 9210 | 69 |
| audit/dataset/audit_eps.json | [158] | hs_lo | 9111 | 9180 | 69 |
| audit/dataset/audit_eps.json | [159] | hs_hi | 9171 | 9240 | 69 |
| audit/dataset/audit_eps.json | [159] | hs_lo | 9141 | 9210 | 69 |
| audit/dataset/audit_eps.json | [160] | hs_hi | 9189 | 9258 | 69 |
| audit/dataset/audit_eps.json | [160] | hs_lo | 9171 | 9240 | 69 |
| audit/dataset/audit_eps.json | [161] | hs_hi | 9213 | 9282 | 69 |
| audit/dataset/audit_eps.json | [161] | hs_lo | 9189 | 9258 | 69 |
| audit/dataset/audit_eps.json | [162] | hs_hi | 8839 | 8908 | 69 |
| audit/dataset/audit_eps.json | [162] | hs_lo | 8821 | 8890 | 69 |
| audit/dataset/audit_eps.json | [163] | hs_hi | 9243 | 9312 | 69 |
| audit/dataset/audit_eps.json | [163] | hs_lo | 9213 | 9282 | 69 |
| audit/dataset/audit_eps.json | [164] | hs_hi | 9266 | 9335 | 69 |
| audit/dataset/audit_eps.json | [164] | hs_lo | 9243 | 9312 | 69 |
| audit/dataset/audit_eps.json | [165] | hs_hi | 9284 | 9353 | 69 |
| audit/dataset/audit_eps.json | [165] | hs_lo | 9266 | 9335 | 69 |
| audit/dataset/audit_eps.json | [166] | hs_hi | 9303 | 9372 | 69 |
| audit/dataset/audit_eps.json | ... 4582 more | | | | |
| audit/dataset/audit_info.json | (top) | seconds | 16.1 | 9.7 | -6.4 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init45 | bench=libero_goal | task=nom_g | T | 192 | 294 | 102 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 343 | 283 | -60 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed0|init43 | bench=libero_goal  | T | 183 | 223 | 40 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | bench=libero_10 | T | 450 | 482 | 32 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 363 | 339 | -24 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init42 | bench=libero_goal | task=nom_g | T | 130 | 150 | 20 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init31 | bench=libero_goal | task=nom_g | T | 148 | 130 | -18 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init17 | bench=libero_goal | task=nom_g | T | 141 | 124 | -17 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init8 | bench=libero_goal | task=nom_go | T | 147 | 131 | -16 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 368 | 353 | -15 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init45 | bench=libero_goal | task=nom_g | n_calls | 20 | 30 | 10 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init12 | bench=libero_goal | task=nom_g | T | 138 | 130 | -8 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 35 | 29 | -6 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed0|init43 | bench=libero_goal  | n_calls | 19 | 23 | 4 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init23 | bench=libero_goal | task=nom_g | T | 133 | 137 | 4 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | bench=libero_10 | n_calls | 45 | 49 | 4 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init26 | bench=libero_goal | task=nom_g | T | 141 | 144 | 3 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 | ben | T | 227 | 230 | 3 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 37 | 34 | -3 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_middle_drawer_of_the_cabinet|seed0|init14 | bench=libero_goal | task | T | 127 | 129 | 2 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed1|init12 | bench=libero_goal  | T | 186 | 188 | 2 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init17 | bench=libero_goal | task=nom_g | n_calls | 15 | 13 | -2 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init31 | bench=libero_goal | task=nom_g | n_calls | 15 | 13 | -2 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init42 | bench=libero_goal | task=nom_g | n_calls | 13 | 15 | 2 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init49 | bench=libero_goal | task=nom_g | T | 137 | 139 | 2 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 | ben | T | 235 | 237 | 2 |
| audit/dataset/episodes.csv | key=nom_spatial/pick_up_the_black_bowl_from_table_center_and_place_it_on_the_plate|seed1|i | T | 102 | 100 | -2 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed0|init29 | bench=libero_goal  | T | 170 | 171 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed0|init29 | bench=libero_goal  | n_calls | 17 | 18 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_bowl_on_the_stove|seed0|init48 | bench=libero_goal | task=nom_goal/pu | T | 93 | 92 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init20 | bench=libero_goal | task=nom_g | T | 134 | 135 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init24 | bench=libero_goal | task=nom_g | T | 143 | 144 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init41 | bench=libero_goal | task=nom_g | T | 128 | 129 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init47 | bench=libero_goal | task=nom_g | T | 122 | 121 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init0 | bench=libero_goal | task=nom_go | T | 137 | 138 | 1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init12 | bench=libero_goal | task=nom_g | n_calls | 14 | 13 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init2 | bench=libero_goal | task=nom_go | T | 150 | 149 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init32 | bench=libero_goal | task=nom_g | T | 122 | 121 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init35 | bench=libero_goal | task=nom_g | T | 124 | 123 | -1 |
| audit/dataset/episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init37 | bench=libero_goal | task=nom_g | T | 120 | 121 | 1 |
| audit/dataset/episodes.csv | ... 13 more | | | | |
| audit/dataset/manifest.json | suites.libero_goal | steps | 133675 | 134250 | 575 |
| audit/dataset/manifest.json | suites.libero_10 | steps | 331555 | 331433 | -122 |
| audit/dataset/manifest.json | suites.libero_goal | calls | 13764 | 13821 | 57 |
| audit/dataset/manifest.json | suites.libero_spatial | steps | 129891 | 129865 | -26 |
| audit/dataset/manifest.json | suites.libero_10 | calls | 33467 | 33456 | -11 |
| audit/dataset/manifest.json | (top) | build_seconds | 28.4 | 25.4 | -3 |
| audit/dataset/manifest.json | suites.libero_spatial | calls | 13337 | 13334 | -3 |
| audit/dataset/manifest.json | suites.libero_goal | successes | 876 | 874 | -2 |
| audit/dataset/manifest.json | suites.libero_10 | successes | 687 | 688 | 1 |
| audit/dataset/manifest.json | suites.libero_spatial | successes | 785 | 786 | 1 |
| audit/dataset/manifest.json | suites.libero_goal | emb_MB | 79.3 | 79.6 | 0.3 |
| audit/dataset/manifest.json | suites.libero_10 | emb_MB | 192.8 | 192.7 | -0.1 |
| descriptives_v1.json | auroc.acm_exec_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.acm_exec_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.acm_exec_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.cumtce_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.tce_e|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.tce_e|K3 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.tce_e|K5 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | auroc.tce_n|K1 | p_pooled | 24600 | 2.36672e+06 | 2.34212e+06 |
| descriptives_v1.json | ... 2661 more | | | | |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / **al | n | 346 | 1000 | 654 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / **al | succ | 246 | 688 | 442 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 30 | 100 | 70 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 30 | 100 | 70 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 30 | 100 | 70 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 30 | 100 | 70 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 33 | 100 | 67 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 33 | 100 | 67 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 29 | 90 | 61 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 40 | 100 | 60 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 40 | 100 | 60 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 40 | 100 | 60 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | n | 40 | 100 | 60 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 36 | 93 | 57 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 39 | 95 | 56 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 24 | 74 | 50 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 34 | 84 | 50 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 21 | 61 | 40 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 19 | 55 | 36 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 16 | 49 | 33 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 15 | 45 | 30 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | succ | 13 | 42 | 29 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 27 | 24 | -3 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 27 | 29 | 2 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 26 | 24 | -2 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #1 | 24 | 25 | 1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #1 | 24 | 23 | -1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #2 | 22 | 23 | 1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 18 | 19 | 1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 31 | 30 | -1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #1 | 40 | 39 | -1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #2 | 39 | 38 | -1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 42 | 41 | -1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #2 | 26 | 27 | 1 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | calls success: median [q25, q75] #3 | 31 | 32 | 1 |
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=20 #1 | 0.376 | 0.615 | 0.239 |
| descriptives_v1.md | AUROC of the running max over the first K calls (real action units, `_e`), failu / table 1 | K=20 #1 | 0.301 | 0.537 | 0.236 |
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=20 #1 | 0.55 | 0.742 | 0.192 |
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=20 #1 | 0.475 | 0.659 | 0.184 |
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=10 #1 | 0.302 | 0.475 | 0.173 |
| descriptives_v1.md | ... 158 more | | | | |
| failure_types.md | T4: same-task AUROC, libero_10, K = 10 calls and K = 25 % of the step limit / table 1 / lo | pairs / tasks / fail / succ at risk #1 | 1884 | 1763 | -121 |
| failure_types.md | T4: same-task AUROC, libero_10, K = 10 calls and K = 25 % of the step limit / table 1 / lo | pairs / tasks / fail / succ at risk #1 | 1884 | 1763 | -121 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 940 | 1061 | 121 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 1157 | 1269 | 112 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace #2 | pairs / tasks / fail / succ at risk #1 | 6249 | 6359 | 110 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / misplace | pairs / tasks / fail / succ at risk #1 | 6249 | 6359 | 110 |
| failure_types.md | T4 (all suites), all K / table 1 / lost_object #3 | pairs / tasks / fail / succ at risk #1 | 1829 | 1721 | -108 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 3688 | 3583 | -105 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 1994 | 1889 | -105 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 9780 | 9866 | 86 |
| failure_types.md | T4 (all suites), all K / table 1 / other #2 | pairs / tasks / fail / succ at risk #1 | 2807 | 2887 | 80 |
| failure_types.md | T4 (all suites), all K / table 1 / other #4 | pairs / tasks / fail / succ at risk #1 | 3067 | 3147 | 80 |
| failure_types.md | T4 (all suites), all K / table 1 / other | all | pairs / tasks / fail / succ at risk #1 | 3067 | 3147 | 80 |
| failure_types.md | T4 (all suites), all K / table 1 / other | pairs / tasks / fail / succ at risk #1 | 3067 | 3147 | 80 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / other #2 | pairs / tasks / fail / succ at risk #1 | 3067 | 3147 | 80 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / other | pairs / tasks / fail / succ at risk #1 | 2807 | 2887 | 80 |
| failure_types.md | T4 (all suites), all K / table 1 / other #2 | pairs / tasks / fail / succ at risk #4 | 746 | 825 | 79 |
| failure_types.md | T4 (all suites), all K / table 1 / other #4 | pairs / tasks / fail / succ at risk #4 | 798 | 877 | 79 |
| failure_types.md | T4 (all suites), all K / table 1 / other | all | pairs / tasks / fail / succ at risk #4 | 798 | 877 | 79 |
| failure_types.md | T4 (all suites), all K / table 1 / other | pairs / tasks / fail / succ at risk #4 | 798 | 877 | 79 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / other #2 | pairs / tasks / fail / succ at risk #4 | 798 | 877 | 79 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / other | pairs / tasks / fail / succ at risk #4 | 746 | 825 | 79 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 156 | 78 | -78 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #4 | 156 | 78 | -78 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 156 | 78 | -78 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #4 | 156 | 78 | -78 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 3573 | 3495 | -78 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 2977 | 2899 | -78 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace #3 | pairs / tasks / fail / succ at risk #1 | 2215 | 2292 | 77 |
| failure_types.md | T4 (all suites), all K / table 1 / slow #2 | pairs / tasks / fail / succ at risk #4 | 471 | 394 | -77 |
| failure_types.md | T4 (all suites), all K / table 1 / slow #4 | pairs / tasks / fail / succ at risk #4 | 577 | 500 | -77 |
| failure_types.md | T4 (all suites), all K / table 1 / slow | all | pairs / tasks / fail / succ at risk #4 | 577 | 500 | -77 |
| failure_types.md | T4 (all suites), all K / table 1 / slow | pairs / tasks / fail / succ at risk #4 | 577 | 500 | -77 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / slow #2 | pairs / tasks / fail / succ at risk #4 | 577 | 500 | -77 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / slow | pairs / tasks / fail / succ at risk #4 | 471 | 394 | -77 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 753 | 830 | 77 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #4 | 255 | 332 | 77 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 493 | 570 | 77 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #4 | 203 | 280 | 77 |
| failure_types.md | T4: same-task AUROC, libero_10, K = 10 calls and K = 25 % of the step limit / table 1 / mi | pairs / tasks / fail / succ at risk #1 | 2115 | 2191 | 76 |
| failure_types.md | ... 3724 more | | | | |
| failure_types_counts.csv | suite=ALL | grasp_fail | 386 | 384 | -2 |
| failure_types_counts.csv | suite=libero_10 | lost_object | 28 | 26 | -2 |
| failure_types_counts.csv | suite=libero_goal | failures | 124 | 126 | 2 |
| failure_types_counts.csv | suite=libero_goal | lost_object | 13 | 15 | 2 |
| failure_types_counts.csv | suite=libero_goal | successes | 876 | 874 | -2 |
| failure_types_counts.csv | suite=ALL | misplace | 121 | 122 | 1 |
| failure_types_counts.csv | suite=ALL | other | 48 | 49 | 1 |
| failure_types_counts.csv | suite=ALL | slow | 18 | 17 | -1 |
| failure_types_counts.csv | suite=ALL | wrong_object | 45 | 46 | 1 |
| failure_types_counts.csv | suite=libero_10 | failures | 313 | 312 | -1 |
| failure_types_counts.csv | suite=libero_10 | misplace | 41 | 42 | 1 |
| failure_types_counts.csv | suite=libero_10 | successes | 687 | 688 | 1 |
| failure_types_counts.csv | suite=libero_goal | grasp_fail | 48 | 47 | -1 |
| failure_types_counts.csv | suite=libero_goal | misplace | 25 | 26 | 1 |
| failure_types_counts.csv | suite=libero_goal | other | 9 | 10 | 1 |
| failure_types_counts.csv | suite=libero_goal | slow | 2 | 1 | -1 |
| failure_types_counts.csv | suite=libero_spatial | failures | 215 | 214 | -1 |
| failure_types_counts.csv | suite=libero_spatial | grasp_fail | 99 | 98 | -1 |
| failure_types_counts.csv | suite=libero_spatial | misplace | 55 | 54 | -1 |
| failure_types_counts.csv | suite=libero_spatial | successes | 785 | 786 | 1 |
| failure_types_counts.csv | suite=libero_spatial | wrong_object | 29 | 30 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | mismatch steps | 365 | 359 | -6 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | mismatch steps | 0 | 3 | 3 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | eps with mismatch | 321 | 318 | -3 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | eps: all mismatches within the 5 steps u | 319 | 316 | -3 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / ALL | t_fail deadline-based | 435 | 432 | -3 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 126 | 2 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | eps with mismatch | 0 | 2 | 2 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | eps: mismatch elsewhere | 0 | 2 | 2 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 874 | -2 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 124 | 126 | 2 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | t_fail deadline-based | 79 | 77 | -2 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / grasp_f | grasp_fail | 347 | 345 | -2 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / grasp_f | total | 347 | 345 | -2 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / misplac | misplace | 114 | 116 | 2 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / misplac | total | 125 | 127 | 2 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | % | 30.6 | 29.4 | -1.2 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | failure types (sub) #4 | 10 | 9 | -1 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | failure types (sub) #5 | 1 | 2 | 1 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | failure types (sub) #5 | 2 | 1 | -1 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | succ | 48 | 49 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | episodes | 313 | 312 | -1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 215 | 214 | -1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 785 | 786 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | episodes | 687 | 688 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | eps with mismatch | 32 | 33 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | eps: all mismatches within the 5 steps u | 32 | 33 | 1 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | mismatch steps | 32 | 33 | 1 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / ALL | no_event | 121 | 120 | -1 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 313 | 312 | -1 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | no_event | 38 | 37 | -1 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 215 | 214 | -1 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | t_fail deadline-based | 101 | 100 | -1 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | flagged | 98 | 97 | -1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / lost_ob | misplace | 7 | 6 | -1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / lost_ob | total | 92 | 91 | -1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / slow |  | slow | 18 | 17 | -1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / slow |  | total | 18 | 17 | -1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / stall | | stall | 9 | 10 | 1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / stall | | total | 9 | 10 | 1 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / wrong_o | total | 59 | 60 | 1 |
| failure_types_labelchecks.md | ... 7 more | | | | |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=instr_gap | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=instr_gap | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=instr_gap | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=instr_gap | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=instr_gap | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_acm_exec | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_acm_exec | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_acm_exec | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_acm_exec | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_acm_exec | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_instr_gap | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_instr_gap | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_instr_gap | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_instr_gap | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=neg_instr_gap | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var_cum | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var_cum | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var_cum | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var_cum | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=samp_var_cum | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_energy | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_energy | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_energy | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_energy | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_energy | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_multi | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_multi | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_multi | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_multi | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_multi | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_single | K=10 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_single | K=20 | n_pairs | 1736 | 1615 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_single | K=25% | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_single | K=5 | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | suite=libero_10 | type=lost_object | detector=stac_single | K=all | n_pairs | 1884 | 1763 | -121 |
| failure_types_t4_auroc.csv | ... 5089 more | | | | |
| failure_types_t5_event_aligned.csv | detector=stac_multi | type=wrong_object #20 | median_prank | 70 | 100 | 30 |
| failure_types_t5_event_aligned.csv | detector=stac_single | type=wrong_object #20 | median_prank | 70 | 100 | 30 |
| failure_types_t5_event_aligned.csv | detector=stac_multi | type=wrong_object #19 | median_prank | 69.0741 | 98.1481 | 29.074 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=wrong_object #18 | median_prank | 40 | 68.8095 | 28.8095 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=wrong_object #19 | median_prank | 68.8095 | 97.619 | 28.8095 |
| failure_types_t5_event_aligned.csv | detector=stac_single | type=wrong_object #19 | median_prank | 68.8095 | 97.619 | 28.8095 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=other #3 | q25 | 41.3889 | 15.5556 | -25.8333 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=lost_object #14 | q25 | 66.1401 | 43.4615 | -22.6786 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=wrong_object #20 | median_prank | 80 | 100 | 20 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=other #2 | q25 | 43.6111 | 24.4444 | -19.1667 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=lost_object #17 | q25 | 62.5 | 45.625 | -16.875 |
| failure_types_t5_event_aligned.csv | detector=tce_inst | type=lost_object #14 | q25 | 62.5132 | 45.8604 | -16.6528 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=lost_object #14 | q25 | 58.1961 | 42.8472 | -15.3489 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=other #5 | q25 | 29.086 | 14.2857 | -14.8003 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=other #6 | q25 | 29.086 | 14.2857 | -14.8003 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=lost_object #13 | q25 | 54.7991 | 40.1562 | -14.6429 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=lost_object #17 | q25 | 42.8571 | 29.4643 | -13.3928 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=lost_object #16 | q25 | 34.145 | 20.7792 | -13.3658 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=other #6 | median_prank | 28.8889 | 42.2222 | 13.3333 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=lost_object #21 | median_prank | 73.3333 | 60 | -13.3333 |
| failure_types_t5_event_aligned.csv | detector=stac_single | type=other #3 | median_prank | 73.3333 | 60 | -13.3333 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=other #4 | q25 | 27.4194 | 14.2857 | -13.1337 |
| failure_types_t5_event_aligned.csv | detector=tce | type=wrong_object #18 | q25 | 37.5 | 24.375 | -13.125 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=lost_object #13 | q25 | 55.6034 | 42.5 | -13.1034 |
| failure_types_t5_event_aligned.csv | detector=tce | type=lost_object #13 | q25 | 56.3988 | 43.5417 | -12.8571 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=other #3 | median_prank | 70.5556 | 57.7778 | -12.7778 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=lost_object #19 | q25 | 29.1667 | 16.6667 | -12.5 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=wrong_object #10 | q25 | 40 | 27.5926 | -12.4074 |
| failure_types_t5_event_aligned.csv | detector=tce_inst | type=lost_object #15 | q25 | 41.0714 | 29.0348 | -12.0366 |
| failure_types_t5_event_aligned.csv | detector=tce_inst | type=lost_object #9 | q25 | 50 | 38.125 | -11.875 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=other #2 | q75 | 59.7926 | 71.4286 | 11.636 |
| failure_types_t5_event_aligned.csv | detector=stac_single | type=lost_object #16 | q25 | 48.3766 | 37.013 | -11.3636 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=lost_object #14 | q25 | 34.8485 | 23.6472 | -11.2013 |
| failure_types_t5_event_aligned.csv | detector=stac_multi | type=lost_object #14 | q25 | 52.8409 | 41.9318 | -10.9091 |
| failure_types_t5_event_aligned.csv | detector=stac_multi | type=lost_object #13 | q25 | 54.0865 | 43.4615 | -10.625 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=other #9 | median_prank | 36.2903 | 46.7742 | 10.4839 |
| failure_types_t5_event_aligned.csv | detector=stac_multi | type=lost_object #16 | q25 | 34.7403 | 24.3506 | -10.3897 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=other #8 | q75 | 71.9668 | 82.2222 | 10.2554 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=other #12 | median_prank | 31.5789 | 41.5959 | 10.017 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=other #5 | median_prank | 36.6667 | 46.6667 | 10 |
| failure_types_t5_event_aligned.csv | ... 6589 more | | | | |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=lost_object | pct_a_before_event | 7.8431 | 11.7647 | 3.9216 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=lost_object@first_anomaly | pct_a_before_event | 7.8431 | 11.7647 | 3.9216 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=lost_object | pct_c_not_before_clock | 78.4314 | 74.5098 | -3.9216 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=lost_object@first_anomaly | pct_c_not_before_clock | 78.4314 | 74.5098 | -3.9216 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other | pct_a_before_event | 3.2258 | 6.25 | 3.0242 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other | pct_c_not_before_clock | 93.5484 | 90.625 | -2.9234 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other@first_anomaly | pct_a_before_event | 3.0303 | 5.8824 | 2.8521 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other@first_anomaly | pct_c_not_before_clock | 93.9394 | 91.1765 | -2.7629 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=other | pct_c_not_before_clock | 25.8065 | 28.125 | 2.3185 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=other@first_anomaly | pct_c_not_before_clock | 24.2424 | 26.4706 | 2.2282 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=other | pct_c_not_before_clock | 29.0323 | 31.25 | 2.2177 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=misplace | pct_c_not_before_clock | 70.4762 | 72.6415 | 2.1653 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=other@first_anomaly | pct_c_not_before_clock | 27.2727 | 29.4118 | 2.1391 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=misplace | pct_c_not_before_clock | 73.3333 | 75.4717 | 2.1384 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=other | pct_c_not_before_clock | 32.2581 | 34.375 | 2.1169 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=misplace@first_anomaly | pct_c_not_before_clock | 70.3704 | 72.4771 | 2.1067 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=misplace@first_anomaly | pct_c_not_before_clock | 73.1481 | 75.2294 | 2.0813 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=misplace | pct_c_not_before_clock | 80.9524 | 83.0189 | 2.0665 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=other@first_anomaly | pct_c_not_before_clock | 30.303 | 32.3529 | 2.0499 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=misplace@first_anomaly | pct_c_not_before_clock | 79.6296 | 81.6514 | 2.0218 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=misplace | pct_b_event_to_clock | 12.381 | 10.3774 | -2.0036 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other | median_clock_minus_alarm_s | 6 | 8 | 2 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=other@first_anomaly | median_clock_minus_alarm_s | 6 | 8 | 2 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=lost_object | pct_c_not_before_clock | 74.5098 | 76.4706 | 1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=lost_object@first_anomaly | pct_c_not_before_clock | 74.5098 | 76.4706 | 1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=lost_object | pct_c_not_before_clock | 58.8235 | 56.8627 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=lost_object@first_anomaly | pct_c_not_before_clock | 58.8235 | 56.8627 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=lost_object | pct_c_not_before_clock | 58.8235 | 56.8627 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=lost_object@first_anomaly | pct_c_not_before_clock | 58.8235 | 56.8627 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=instr_gap | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var_cum | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=lost_object | pct_a_before_event | 11.7647 | 13.7255 | 1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=lost_object@first_anomaly | pct_a_before_event | 11.7647 | 13.7255 | 1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | detector=step_index | type=lost_object@first_anomaly | pct_clock_not_after_event | 13.7255 | 11.7647 | -1.9608 |
| failure_types_t6_band_clock_reference.csv | ... 429 more | | | | |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_goal | n_successes | 876 | 874 | -2 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_10 | n_successes | 687 | 688 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_spatial | n_successes | 780 | 781 | 1 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_goal | pct_alarmed_in_first25 | 9.3607 | 8.9245 | -0.4362 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_10 | pct_alarmed | 10.917 | 11.1919 | 0.2749 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_10 | pct_alarmed | 11.0626 | 11.3372 | 0.2746 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_goal | pct_alarmed | 10.8447 | 10.6407 | -0.204 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_10 | pct_alarmed | 11.3537 | 11.1919 | -0.1618 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_goal | pct_alarmed | 11.0731 | 11.2128 | 0.1397 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_spatial | pct_alarmed_in_first25 | 8.8462 | 8.7068 | -0.1394 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_spatial | pct_alarmed_in_first25 | 7.6923 | 7.5544 | -0.1379 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_spatial | pct_alarmed_in_first25 | 7.6923 | 7.5544 | -0.1379 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_10 | pct_alarmed_in_first25 | 7.1325 | 7.2674 | 0.1349 |
| failure_types_t6_band_false_alarms.csv | ... 56 more | | | | |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other | median_s | -0.5 | -6 | -5.5 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other@first_anomaly | median_s | -0.5 | -6 | -5.5 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=first25 | type=lost_object | q75_s | -6.5 | -2 | 4.5 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=first25 | type=lost_object@first_anomaly | q75_s | -6.5 | -2 | 4.5 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object | pct_before | 7.8431 | 11.7647 | 3.9216 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object@first_anomaly | pct_before | 7.8431 | 11.7647 | 3.9216 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object | pct_never | 64.7059 | 60.7843 | -3.9216 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object@first_anomaly | pct_never | 64.7059 | 60.7843 | -3.9216 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=other | pct_before | 3.2258 | 6.25 | 3.0242 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other | pct_before | 3.2258 | 6.25 | 3.0242 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=other | pct_never | 96.7742 | 93.75 | -3.0242 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other | q25_s | -3.25 | -6.25 | -3 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other@first_anomaly | q25_s | -3.25 | -6.25 | -3 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other | pct_never | 93.5484 | 90.625 | -2.9234 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=other@first_anomaly | pct_never | 96.9697 | 94.1176 | -2.8521 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=other@first_anomaly | pct_before | 3.0303 | 5.8824 | 2.8521 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other@first_anomaly | pct_before | 3.0303 | 5.8824 | 2.8521 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other@first_anomaly | pct_never | 93.9394 | 91.1765 | -2.7629 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object | q25_s | 0.75 | -2 | -2.75 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=lost_object@first_anomaly | q25_s | 0.75 | -2 | -2.75 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other | q75_s | 2.25 | -0.5 | -2.75 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=other@first_anomaly | q75_s | 2.25 | -0.5 | -2.75 |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=whole | type=lost_object | q25_s | -5.625 | -3 | 2.625 |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=whole | type=lost_object@first_anomaly | q25_s | -5.625 | -3 | 2.625 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=other | pct_never | 25.8065 | 28.125 | 2.3185 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=other@first_anomaly | pct_never | 24.2424 | 26.4706 | 2.2282 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=other | pct_never | 29.0323 | 31.25 | 2.2177 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=whole | type=grasp_fail | pct_never | 40.7285 | 38.5382 | -2.1903 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=whole | type=grasp_fail@first_anomaly | pct_never | 40.7895 | 38.6139 | -2.1756 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=misplace | pct_never | 70.4762 | 72.6415 | 2.1653 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=other@first_anomaly | pct_never | 27.2727 | 29.4118 | 2.1391 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=misplace | pct_never | 73.3333 | 75.4717 | 2.1384 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=whole | type=other | pct_never | 32.2581 | 34.375 | 2.1169 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=misplace@first_anomaly | pct_never | 70.3704 | 72.4771 | 2.1067 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=misplace@first_anomaly | pct_never | 73.1481 | 75.2294 | 2.0813 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=whole | type=other@first_anomaly | pct_never | 30.303 | 32.3529 | 2.0499 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=first25 | type=misplace | pct_never | 84.7619 | 86.7925 | 2.0306 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=first25 | type=misplace | pct_before | 15.2381 | 13.2075 | -2.0306 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=whole | type=grasp_fail | pct_later | 7.2848 | 9.3023 | 2.0175 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=first25 | type=misplace@first_anomaly | pct_never | 84.2593 | 86.2385 | 1.9792 |
| failure_types_t6_band_lead_time.csv | ... 780 more | | | | |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_acm_exec | type=slow | pct_before | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_acm_exec | type=slow | pct_never | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_instr_gap | type=slow | pct_before | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_instr_gap | type=slow | pct_never | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var | type=slow | pct_before | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var | type=slow | pct_never | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var_cum | type=slow | pct_before | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var_cum | type=slow | pct_never | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_multi | type=slow | pct_before | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_multi | type=slow | pct_never | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_single | type=slow | pct_before | 50 | 100 | 50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_single | type=slow | pct_never | 50 | 0 | -50 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var_cum | type=wrong_object | pct_0_5_after | 33.3333 | 66.6667 | 33.3334 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=samp_var_cum | type=wrong_object | pct_0_5_after | 33.3333 | 66.6667 | 33.3334 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var_cum | type=wrong_object | pct_later | 33.3333 | 0 | -33.3333 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=samp_var_cum | type=wrong_object | pct_later | 33.3333 | 0 | -33.3333 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_instr_gap | type=lost_object | pct_0_5_after | 15.3846 | 26.6667 | 11.2821 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=neg_instr_gap | type=lost_object | pct_0_5_after | 15.3846 | 26.6667 | 11.2821 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=samp_var | type=misplace | pct_before | 54.5455 | 43.4783 | -11.0672 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var | type=misplace | pct_before | 52 | 42.3077 | -9.6923 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_acm_exec | type=lost_object | pct_before | 30.7692 | 40 | 9.2308 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=neg_acm_exec | type=lost_object | pct_before | 30.7692 | 40 | 9.2308 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_acm_exec | type=other | pct_0_5_after | 11.1111 | 20 | 8.8889 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=samp_var | type=other | pct_later | 11.1111 | 20 | 8.8889 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_instr_gap | type=lost_object | pct_before | 61.5385 | 53.3333 | -8.2052 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=neg_instr_gap | type=lost_object | pct_before | 61.5385 | 53.3333 | -8.2052 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=neg_acm_exec | type=grasp_fail | pct_never | 25 | 17.0213 | -7.9787 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=neg_acm_exec | type=grasp_fail | pct_never | 25 | 17.0213 | -7.9787 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_energy | type=other | pct_0_5_after | 22.2222 | 30 | 7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_energy | type=other | pct_before | 77.7778 | 70 | -7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_multi | type=other | pct_0_5_after | 22.2222 | 30 | 7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_multi | type=other | pct_before | 77.7778 | 70 | -7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_single | type=other | pct_0_5_after | 22.2222 | 30 | 7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=stac_single | type=other | pct_before | 77.7778 | 70 | -7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=step_index | type=other | pct_0_5_after | 22.2222 | 30 | 7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=step_index | type=other | pct_later | 77.7778 | 70 | -7.7778 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=tce | type=other | pct_0_5_after | 22.2222 | 30 | 7.7778 |
| failure_types_t6_lead_time.csv | subset=event_only | suite=libero_goal | detector=samp_var | type=misplace | pct_never | 22.7273 | 30.4348 | 7.7075 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=tce | type=slow | median_alarm_minus_event_calls | -29.5 | -37 | -7.5 |
| failure_types_t6_lead_time.csv | subset=all | suite=libero_goal | detector=instr_gap | type=lost_object | pct_never | 53.8462 | 46.6667 | -7.1795 |
| failure_types_t6_lead_time.csv | ... 2928 more | | | | |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=lost_object | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98: | pct_never | 57.4074 | 51.8519 | -5.5555 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=lost_object | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98: | pct_before | 24.0741 | 20.3704 | -3.7037 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=lost_object | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98: | pct_before | 11.1111 | 14.8148 | 3.7037 |
| failure_types_t6b_calibrated.csv | detector=samp_var | type=lost_object | success_alarm_rate_per_q=0.9:32% 0.95:21% 0.98:12%  | pct_never | 59.2593 | 62.963 | 3.7037 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=lost_object | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98: | pct_never | 22.2222 | 25.9259 | 3.7037 |
| failure_types_t6b_calibrated.csv | detector=neg_instr_gap | type=other | success_alarm_rate_per_q=0.9:44% 0.95:30% 0.98:19% 1 | pct_0_5_after | 0 | 3.125 | 3.125 |
| failure_types_t6b_calibrated.csv | detector=tce | type=misplace | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8% | pct_never | 62.7119 | 59.6639 | -3.048 |
| failure_types_t6b_calibrated.csv | detector=step_index | type=other | success_alarm_rate_per_q=0.9:5% 0.95:5% 0.98:5% 1.0:5% | pct_0_5_after | 3.2258 | 6.25 | 3.0242 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=other | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98:12% 1. | pct_0_5_after | 6.4516 | 9.375 | 2.9234 |
| failure_types_t6b_calibrated.csv | detector=step_index | type=other | success_alarm_rate_per_q=0.9:5% 0.95:5% 0.98:5% 1.0:5% | pct_later | 87.0968 | 84.375 | -2.7218 |
| failure_types_t6b_calibrated.csv | detector=samp_var | type=other | success_alarm_rate_per_q=0.9:32% 0.95:21% 0.98:12% 1.0:6% | pct_later | 12.9032 | 15.625 | 2.7218 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=other | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98:15% 1. | pct_0_5_after | 22.5806 | 25 | 2.4194 |
| failure_types_t6b_calibrated.csv | detector=instr_gap | type=grasp_fail | success_alarm_rate_per_q=0.9:36% 0.95:23% 0.98:14%  | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=grasp_fail | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98:1 | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=neg_instr_gap | type=grasp_fail | success_alarm_rate_per_q=0.9:44% 0.95:30% 0.98: | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=samp_var | type=grasp_fail | success_alarm_rate_per_q=0.9:32% 0.95:21% 0.98:12% 1 | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=grasp_fail | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98:1 | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=stac_multi | type=grasp_fail | success_alarm_rate_per_q=0.9:38% 0.95:25% 0.98:15% | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=step_index | type=grasp_fail | success_alarm_rate_per_q=0.9:5% 0.95:5% 0.98:5% 1. | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=tce | type=grasp_fail | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8% | n_fail | 353 | 351 | -2 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=misplace | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98:12% | pct_never | 30.5085 | 28.5714 | -1.9371 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=other | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98:12% 1. | pct_never | 61.2903 | 59.375 | -1.9153 |
| failure_types_t6b_calibrated.csv | detector=instr_gap | type=lost_object | success_alarm_rate_per_q=0.9:36% 0.95:23% 0.98:14% | pct_before | 24.0741 | 22.2222 | -1.8519 |
| failure_types_t6b_calibrated.csv | detector=instr_gap | type=lost_object | success_alarm_rate_per_q=0.9:36% 0.95:23% 0.98:14% | pct_later | 22.2222 | 24.0741 | 1.8519 |
| failure_types_t6b_calibrated.csv | detector=stac_multi | type=lost_object | success_alarm_rate_per_q=0.9:38% 0.95:25% 0.98:15 | pct_never | 33.3333 | 35.1852 | 1.8519 |
| failure_types_t6b_calibrated.csv | detector=tce | type=lost_object | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8 | pct_never | 57.4074 | 59.2593 | 1.8519 |
| failure_types_t6b_calibrated.csv | detector=neg_acm_exec | type=lost_object | success_alarm_rate_per_q=0.9:31% 0.95:20% 0.98: | pct_later | 14.8148 | 16.6667 | 1.8519 |
| failure_types_t6b_calibrated.csv | detector=stac_multi | type=lost_object | success_alarm_rate_per_q=0.9:38% 0.95:25% 0.98:15 | pct_before | 16.6667 | 14.8148 | -1.8519 |
| failure_types_t6b_calibrated.csv | detector=step_index | type=lost_object | success_alarm_rate_per_q=0.9:5% 0.95:5% 0.98:5% 1 | pct_before | 12.963 | 11.1111 | -1.8519 |
| failure_types_t6b_calibrated.csv | detector=tce | type=lost_object | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8 | pct_before | 12.963 | 11.1111 | -1.8519 |
| failure_types_t6b_calibrated.csv | detector=samp_var | type=lost_object | success_alarm_rate_per_q=0.9:32% 0.95:21% 0.98:12%  | pct_0_5_after | 11.1111 | 9.2593 | -1.8518 |
| failure_types_t6b_calibrated.csv | detector=samp_var | type=lost_object | success_alarm_rate_per_q=0.9:32% 0.95:21% 0.98:12%  | pct_before | 11.1111 | 9.2593 | -1.8518 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=lost_object | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98: | pct_0_5_after | 12.963 | 14.8148 | 1.8518 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=lost_object | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98: | pct_later | 40.7407 | 38.8889 | -1.8518 |
| failure_types_t6b_calibrated.csv | detector=step_index | type=lost_object | success_alarm_rate_per_q=0.9:5% 0.95:5% 0.98:5% 1 | pct_later | 70.3704 | 72.2222 | 1.8518 |
| failure_types_t6b_calibrated.csv | detector=instr_gap | type=other | success_alarm_rate_per_q=0.9:36% 0.95:23% 0.98:14% 1.0:8 | pct_never | 45.1613 | 46.875 | 1.7137 |
| failure_types_t6b_calibrated.csv | detector=neg_instr_gap | type=other | success_alarm_rate_per_q=0.9:44% 0.95:30% 0.98:19% 1 | pct_never | 54.8387 | 53.125 | -1.7137 |
| failure_types_t6b_calibrated.csv | detector=tce | type=other | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8% | pct_0_5_after | 45.1613 | 46.875 | 1.7137 |
| failure_types_t6b_calibrated.csv | detector=tce | type=misplace | success_alarm_rate_per_q=0.9:39% 0.95:25% 0.98:15% 1.0:8% | pct_0_5_after | 7.6271 | 9.2437 | 1.6166 |
| failure_types_t6b_calibrated.csv | detector=samp_var_cum | type=other | success_alarm_rate_per_q=0.9:37% 0.95:24% 0.98:15% 1. | pct_later | 51.6129 | 50 | -1.6129 |
| failure_types_t6b_calibrated.csv | ... 233 more | | | | |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #2 | diff_ci_hi | 11.1876 | 14.6776 | 3.49 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | diff_ci_hi | 11.3479 | 8.5412 | -2.8067 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=other #2 | diff_ci_hi | 25.7613 | 23.0467 | -2.7146 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #3 | diff_ci_hi | 13.056 | 15.411 | 2.355 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #3 | diff_pct | 3.533 | 5.5477 | 2.0147 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object | diff_ci_hi | 10.6934 | 12.7007 | 2.0073 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=other #3 | diff_ci_hi | 24.0674 | 22.0896 | -1.9778 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #3 | observed_pct | 9.8039 | 7.8431 | -1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #2 | observed_pct | 11.7647 | 13.7255 | 1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #3 | observed_pct | 11.7647 | 13.7255 | 1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object | observed_pct | 11.7647 | 13.7255 | 1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | observed_pct | 11.7647 | 9.8039 | -1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | observed_pct | 11.7647 | 9.8039 | -1.9608 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #3 | diff_ci_hi | 9.3809 | 7.4774 | -1.9035 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #2 | diff_pct | 1.704 | 3.5745 | 1.8705 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object | diff_pct | 1.1921 | 3.0459 | 1.8538 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace #2 | diff_ci_hi | 20.1227 | 18.2944 | -1.8283 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=other #3 | diff_ci_hi | 23.3753 | 21.5524 | -1.8229 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | diff_ci_hi | 11.52 | 9.7481 | -1.7719 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace | diff_ci_lo | 4.9752 | 3.253 | -1.7222 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | diff_pct | 1.9346 | 0.294 | -1.6406 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | diff_pct | 1.7377 | 0.0972 | -1.6405 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #3 | diff_pct | 1.1276 | -0.4462 | -1.5738 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=other | diff_ci_hi | 25.7835 | 24.3262 | -1.4573 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #2 | diff_ci_lo | -6.0925 | -4.6472 | 1.4453 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | diff_ci_lo | -5.9778 | -7.418 | -1.4402 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=other #3 | diff_ci_hi | 24.1155 | 22.7694 | -1.3461 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace | diff_ci_hi | 21.037 | 19.8144 | -1.2226 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=lost_object | diff_ci_lo | -0.7733 | 0.4418 | 1.2151 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=misplace #2 | diff_ci_hi | 12.0498 | 10.8696 | -1.1802 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace | observed_pct | 23.8095 | 22.6415 | -1.168 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace #2 | observed_pct | 22.8571 | 21.6981 | -1.159 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace #3 | observed_pct | 22.8571 | 21.6981 | -1.159 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace | observed_pct | 22.8571 | 21.6981 | -1.159 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace #2 | observed_pct | 22.8571 | 21.6981 | -1.159 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace #3 | observed_pct | 22.8571 | 21.6981 | -1.159 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #3 | diff_ci_lo | -4.3572 | -3.204 | 1.1532 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | diff_ci_lo | -6.1341 | -7.2828 | -1.1487 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace | diff_pct | 12.6043 | 11.4619 | -1.1424 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace #2 | diff_ci_hi | 20.5909 | 19.4571 | -1.1338 |
| failure_types_t6c_pre_event_vs_chance.csv | ... 302 more | | | | |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / ALL | n chance | 256 | 252 | -4 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / ALL | n systematic | 466 | 470 | 4 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / libero_goal | n systematic | 64 | 68 | 4 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / chance | ALL | failures | 256 | 252 | -4 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | failures | 466 | 470 | 4 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | with t_event | 395 | 399 | 4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=10 #4 | 228 | 224 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=25% #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=5 #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | discordant pairs | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=10 #4 | 228 | 224 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=25% #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=5 #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | discordant pairs | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=10 #4 | 228 | 224 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=25% #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=5 #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | discordant pairs | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=10 #4 | 228 | 224 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=25% #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=5 #4 | 256 | 252 | -4 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | discordant pairs | 256 | 252 | -4 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 206 | 203 | -3 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 206 | 203 | -3 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / libero_goal | misplace #1 | 12 | 15 | 3 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / chance | ALL | with t_event | 206 | 203 | -3 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+3 #3 | 134 | 132 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+4 #3 | 121 | 119 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+5 #3 | 107 | 105 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-2 #3 | 189 | 191 | 2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 29 | 27 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+3 #3 | 134 | 132 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+4 #3 | 121 | 119 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=+5 #3 | 107 | 105 | -2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-2 #3 | 189 | 191 | 2 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 29 | 27 | -2 |
| failure_types_twins.md | B1: do both-fail twins fail in the same way? / table 1 / total | total | 233 | 235 | 2 |
| failure_types_twins.md | B1: do both-fail twins fail in the same way? / table 2 / total | total | 233 | 235 | 2 |
| failure_types_twins.md | B1: do both-fail twins fail in the same way? / table 3 / libero_goal | both-fail pairs | 32 | 34 | 2 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / libero_10 | lost_object #2 | 14 | 12 | -2 |
| failure_types_twins.md | ... 554 more | | | | |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | grasp_fail | 105 | 104 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | wrong_object | 8 | 9 | 1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | lost_object | 3 | 4 | 1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=misplace | misplace | 17 | 18 | 1 |
| failure_types_twins_b1_confusion_raw.csv | seed0\seed1=grasp_fail | grasp_fail | 105 | 104 | -1 |
| failure_types_twins_b1_confusion_raw.csv | seed0\seed1=grasp_fail | wrong_object | 8 | 9 | 1 |
| failure_types_twins_b1_confusion_raw.csv | seed0\seed1=lost_object | lost_object | 3 | 4 | 1 |
| failure_types_twins_b1_confusion_raw.csv | seed0\seed1=misplace | misplace | 17 | 18 | 1 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=10 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 224 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=20 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=25% | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=5 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=10 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 224 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=20 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=25% | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=5 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=10 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 224 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=20 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=25% | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=5 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=10 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 224 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=20 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=25% | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=5 | n_disc_pairs | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 252 | -4 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=10 | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=10 | n_pairs_at_risk | 25 | 23 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=20 | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=20 | n_pairs_at_risk | 12 | 10 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=25% | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=25% | n_pairs_at_risk | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=5 | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=lost_object | K=5 | n_pairs_at_risk | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=lost_object | K=10 | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=lost_object | K=10 | n_pairs_at_risk | 25 | 23 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=lost_object | K=20 | n_disc_pairs | 29 | 27 | -2 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=lost_object | K=20 | n_pairs_at_risk | 12 | 10 | -2 |
| failure_types_twins_b3_twin_auroc.csv | ... 391 more | | | | |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #10 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #11 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #2 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #3 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #4 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #5 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #6 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #7 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #8 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #9 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #10 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #11 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #2 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #3 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #4 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #5 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #6 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #7 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #8 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #9 | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL | n_pairs_with_event | 206 | 203 | -3 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #10 | n_defined | 121 | 119 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #11 | n_defined | 107 | 105 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #4 | n_defined | 189 | 191 | 2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #9 | n_defined | 134 | 132 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #10 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #11 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #2 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #3 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #4 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #5 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #6 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #7 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #8 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object #9 | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | n_pairs_with_event | 29 | 27 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #10 | n_defined | 121 | 119 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #11 | n_defined | 107 | 105 | -2 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #4 | n_defined | 189 | 191 | 2 |
| failure_types_twins_b4_event_aligned.csv | ... 272 more | | | | |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 3177 | 127145 | 123968 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 89493 | 175433 | 85940 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 73500 | 156000 | 82500 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 48169 | 96450 | 48281 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 41544 | 82785 | 41241 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 23100 | 47080 | 23980 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 560 | 19600 | 19040 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 19200 | 37800 | 18600 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | eps | 1525 | 4000 | 2475 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | succ | 1207 | 3278 | 2071 |
| labels_v1.md | Sub-types and flags / table 2 / success |  | n | 1207 | 3278 | 2071 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 24 | 930 | 906 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 435 | 874 | 439 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | fail | 318 | 722 | 404 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | n | 318 | 722 | 404 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 395 | 786 | 391 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | episodes | 353 | 688 | 335 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 184 | 434 | 250 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 147 | 347 | 200 |
| labels_v1.md | Sub-types and flags / table 1 / grasp_fail | - | n | 147 | 347 | 200 |
| labels_v1.md | Sub-types and flags / table 2 / grasp_fail | n | 147 | 347 | 200 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 147 | 347 | 200 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis | 147 | 347 | 200 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps where AND(predicates) != cond | 183 | 359 | 176 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | episodes | 147 | 312 | 165 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes with any mismatch | 158 | 318 | 160 |
| labels_v1.md | Goal predicates per task / table 1 / LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plat | slowest-success first-hold step per pred | 344 | 479 | 135 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / put_the_bow | D_lift per subject #2 | 58 | 190 | 132 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / LIVING_ROOM | D_lift per subject #4 | 310 | 440 | 130 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / KITCHEN_SCE | D_lift per subject #2 | 242 | 370 | 128 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / LIVING_ROOM | D_lift per subject #4 | 244 | 367 | 123 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / KITCHEN_SCE | D_lift per subject #2 | 189 | 300 | 111 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 105 | 214 | 109 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #4 | 51 | 159 | 108 |
| labels_v1.md | Goal predicates per task / table 1 / put_the_wine_bottle_on_the_rack | slowest-success first-hold step per pred | 190 | 293 | 103 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #9 | 16 | 118 | 102 |
| labels_v1.md | Goal predicates per task / table 1 / KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot | slowest-success first-hold step per pred | 297 | 397 | 100 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / pick_up_the | D_lift per subject #2 | 64 | 158 | 94 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_salad_ | eps | 8 | 100 | 92 |
| labels_v1.md | Goal predicates per task / table 1 / pick_up_the_alphabet_soup_and_place_it_in_the_basket | eps | 8 | 100 | 92 |
| labels_v1.md | ... 461 more | | | | |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 37200 | 37800 | 600 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 156500 | 156000 | -500 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 175055 | 175433 | 378 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 47300 | 47080 | -220 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 82591 | 82785 | 194 |
| labels_v2.md | Goal predicates per task / table 1 / put_the_wine_bottle_on_the_rack | slowest-success first-hold step per pred | 190 | 293 | 103 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 96475 | 96450 | -25 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_stove_and_place_it_on_t | slowest-success first-hold step per pred | 184 | 197 | 13 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps where AND(predicates) != cond | 365 | 359 | -6 |
| labels_v2.md | Goal predicates per task / table 1 / KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | slowest-success first-hold step per pred | 247 | 243 | -4 |
| labels_v2.md | Sub-types and flags / table 1 / misplace | far | n | 42 | 46 | 4 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #9 | 121 | 117 | -4 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps where AND(predicates) != cond | 0 | 3 | 3 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes with any mismatch | 321 | 318 | -3 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #5 | 70 | 73 | 3 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 432 | 429 | -3 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / lost_object | histogram, 10 bins of 0.1 #9 | 6 | 3 | -3 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 347 | 345 | -2 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | misplace | 125 | 127 | 2 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / put_the_wine_bottl | misplace | 9 | 11 | 2 |
| labels_v2.md | Goal predicates per task / table 1 / KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | slowest-success first-hold step per pred | 479 | 481 | 2 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes with any mismatch | 0 | 2 | 2 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 126 | 2 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 874 | -2 |
| labels_v2.md | Sub-types and flags / table 1 / grasp_fail | failed_attempt | n | 314 | 312 | -2 |
| labels_v2.md | Sub-types and flags / table 1 / misplace | near_miss | n | 80 | 78 | -2 |
| labels_v2.md | Sub-types and flags / table 2 / grasp_fail | ends in stall (>=100 steps) | 44 | 42 | -2 |
| labels_v2.md | Sub-types and flags / table 2 / grasp_fail | n | 347 | 345 | -2 |
| labels_v2.md | Sub-types and flags / table 2 / misplace | n | 125 | 127 | 2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #2 | 122 | 124 | 2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 347 | 345 | -2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis | 347 | 345 | -2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / misplace | histogram, 10 bins of 0.1 #5 | 23 | 25 | 2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / misplace | n | 125 | 127 | 2 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / misplace | t_fail basis #1 | 122 | 124 | 2 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  #2 | fail | 52 | 51 | -1 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  #2 | lost_object | 3 | 2 | -1 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  #2 | succ | 48 | 49 | 1 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  | lost_object | 12 | 11 | -1 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  | misplace | 5 | 6 | 1 |
| labels_v2.md | ... 79 more | | | | |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 37200 | 37800 | 600 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 156500 | 156000 | -500 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 175055 | 175433 | 378 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 47300 | 47080 | -220 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 82591 | 82785 | 194 |
| labels_v3.md | Goal predicates per task / table 1 / put_the_wine_bottle_on_the_rack | slowest-success first-hold step per pred | 190 | 293 | 103 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 96475 | 96450 | -25 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_stove_and_place_it_on_t | slowest-success first-hold step per pred | 184 | 197 | 13 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps where AND(predicates) != cond | 365 | 359 | -6 |
| labels_v3.md | Goal predicates per task / table 1 / KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | slowest-success first-hold step per pred | 247 | 243 | -4 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps where AND(predicates) != cond | 0 | 3 | 3 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes with any mismatch | 321 | 318 | -3 |
| labels_v3.md | Sub-types and flags / table 1 / misplace | far | n | 36 | 39 | 3 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #5 | 70 | 73 | 3 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #9 | 119 | 116 | -3 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 435 | 432 | -3 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 386 | 384 | -2 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / put_the_cream_chee | lost_object | 9 | 11 | 2 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / put_the_wine_bottl | misplace | 8 | 10 | 2 |
| labels_v3.md | Goal predicates per task / table 1 / KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | slowest-success first-hold step per pred | 479 | 481 | 2 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes with any mismatch | 0 | 2 | 2 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 126 | 2 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 874 | -2 |
| labels_v3.md | Sub-types and flags / table 1 / grasp_fail | failed_attempt | n | 314 | 312 | -2 |
| labels_v3.md | Sub-types and flags / table 1 / misplace | near_miss | n | 82 | 80 | -2 |
| labels_v3.md | Sub-types and flags / table 2 / grasp_fail | ends in stall (>=100 steps) | 45 | 43 | -2 |
| labels_v3.md | Sub-types and flags / table 2 / grasp_fail | n | 386 | 384 | -2 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #7 | 59 | 57 | -2 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 386 | 384 | -2 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis #1 | 347 | 345 | -2 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / lost_object | histogram, 10 bins of 0.1 #9 | 3 | 1 | -2 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / misplace | histogram, 10 bins of 0.1 #5 | 20 | 22 | 2 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  |  #2 | fail | 52 | 51 | -1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  |  #2 | lost_object | 2 | 1 | -1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  |  #2 | succ | 48 | 49 | 1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  |  | lost_object | 10 | 9 | -1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 /  |  |  |  |  |  | misplace | 1 | 2 | 1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | misplace | 121 | 122 | 1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | slow | 18 | 17 | -1 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | stall | 9 | 10 | 1 |
| labels_v3.md | ... 75 more | | | | |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | twin_auroc_pairs | 9780 | 9866 | 86 |
| repeatability.csv | level=suite | scope=libero_goal | twin_auroc_pairs | 9780 | 9866 | 86 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | twin_auroc_pairs | 9833 | 9768 | -65 |
| repeatability.csv | level=suite | scope=libero_spatial | twin_auroc_pairs | 9833 | 9768 | -65 |
| repeatability.csv | level=task | scope=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_pla | twin_auroc_pairs | 1476 | 1411 | -65 |
| repeatability.csv | level=task | scope=nom_goal/put_the_wine_bottle_on_the_rack | twin_auroc_pairs | 1716 | 1771 | 55 |
| repeatability.csv | level=task | scope=nom_goal/put_the_cream_cheese_in_the_bowl | twin_auroc_pairs | 2244 | 2275 | 31 |
| repeatability.csv | level=all | scope=all | twin_auroc_pairs | 43452 | 43476 | 24 |
| repeatability.csv | level=stratum | scope=all|shifted | twin_auroc_pairs | 26059 | 26083 | 24 |
| repeatability.csv | level=all | scope=all | SF | 136 | 133 | -3 |
| repeatability.csv | level=stratum | scope=all|shifted | SF | 92 | 89 | -3 |
| repeatability.csv | level=stratum | scope=libero_10|shifted | twin_auroc_pairs | 6446 | 6449 | 3 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | SF | 27 | 24 | -3 |
| repeatability.csv | level=suite | scope=libero_10 | twin_auroc_pairs | 17555 | 17558 | 3 |
| repeatability.csv | level=suite | scope=libero_goal | SF | 27 | 24 | -3 |
| repeatability.csv | level=task | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | twin_auroc_pairs | 2496 | 2499 | 3 |
| repeatability.csv | level=all | scope=all | FF | 233 | 235 | 2 |
| repeatability.csv | level=all | scope=all | SS | 1511 | 1513 | 2 |
| repeatability.csv | level=dose | scope=S3_bin1 | discordant | 72 | 70 | -2 |
| repeatability.csv | level=stratum | scope=all|shifted | FF | 131 | 133 | 2 |
| repeatability.csv | level=stratum | scope=all|shifted | SS | 942 | 944 | 2 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | FF | 32 | 34 | 2 |
| repeatability.csv | level=suite | scope=libero_goal | FF | 32 | 34 | 2 |
| repeatability.csv | level=all | scope=all | FS | 120 | 119 | -1 |
| repeatability.csv | level=dose | scope=S3_bin2 | discordant | 51 | 50 | -1 |
| repeatability.csv | level=dose | scope=S3_bin3 | discordant | 54 | 53 | -1 |
| repeatability.csv | level=stratum | scope=all|shifted | FS | 85 | 84 | -1 |
| repeatability.csv | level=stratum | scope=libero_10|shifted | FS | 19 | 18 | -1 |
| repeatability.csv | level=stratum | scope=libero_10|shifted | SS | 177 | 178 | 1 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | FS | 33 | 34 | 1 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | FS | 33 | 32 | -1 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | SS | 357 | 358 | 1 |
| repeatability.csv | level=suite | scope=libero_10 | FS | 41 | 40 | -1 |
| repeatability.csv | level=suite | scope=libero_10 | SS | 293 | 294 | 1 |
| repeatability.csv | level=suite | scope=libero_goal | FS | 33 | 34 | 1 |
| repeatability.csv | level=suite | scope=libero_spatial | FS | 33 | 32 | -1 |
| repeatability.csv | level=suite | scope=libero_spatial | SS | 357 | 358 | 1 |
| repeatability.csv | level=task | scope=nom_goal/put_the_wine_bottle_on_the_rack | icc_ci_init_lo | 0.0806439 | 0.155296 | 0.0746517 |
| repeatability.csv | level=task | scope=nom_goal/put_the_wine_bottle_on_the_rack | icc | 0.417249 | 0.491813 | 0.0745631 |
| repeatability.csv | level=task | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_ci_init_hi | 0.442299 | 0.507389 | 0.0650897 |
| repeatability.csv | ... 153 more | | | | |
| repeatability.md | Per suite and overall / table 1 / libero_goal | twin-score same-task AUROC (pairs) #6 | 9780 | 9866 | 86 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | twin-score same-task AUROC (pairs) #6 | 9833 | 9768 | -65 |
| repeatability.md | Per suite and overall / table 1 / all | twin-score same-task AUROC (pairs) #6 | 43452 | 43476 | 24 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | discordant | 177 | 173 | -4 |
| repeatability.md | Per suite and overall / table 1 / all | S / F | 136 | 133 | -3 |
| repeatability.md | Per suite and overall / table 1 / libero_10 | twin-score same-task AUROC (pairs) #6 | 17555 | 17558 | 3 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | S / F | 27 | 24 | -3 |
| repeatability.md | Per suite and overall / table 1 / all | F / F | 233 | 235 | 2 |
| repeatability.md | Per suite and overall / table 1 / all | seed0 S / seed1 S | 1511 | 1513 | 2 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | F / F | 32 | 34 | 2 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | FF | 131 | 133 | 2 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | SS | 942 | 944 | 2 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | FF | 32 | 34 | 2 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | discordant | 60 | 58 | -2 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | discordant | 72 | 70 | -2 |
| repeatability.md | Per suite and overall / table 1 / all | F / S | 120 | 119 | -1 |
| repeatability.md | Per suite and overall / table 1 / libero_10 | F / S | 41 | 40 | -1 |
| repeatability.md | Per suite and overall / table 1 / libero_10 | seed0 S / seed1 S | 293 | 294 | 1 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | F / S | 33 | 34 | 1 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | F / S | 33 | 32 | -1 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | seed0 S / seed1 S | 357 | 358 | 1 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | failures / episodes #1 | 52 | 51 | -1 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | failures / episodes #1 | 34 | 35 | 1 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | failures / episodes #1 | 22 | 23 | 1 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | failures / episodes #1 | 18 | 17 | -1 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | SS | 357 | 358 | 1 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | discordant | 71 | 70 | -1 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / shifted | SS | 177 | 178 | 1 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / shifted | discordant | 46 | 45 | -1 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | discordant | 51 | 50 | -1 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | discordant | 54 | 53 | -1 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #1 | 0.417 | 0.492 | 0.075 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #2 | 0.081 | 0.155 | 0.074 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #3 | 0.442 | 0.507 | 0.065 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #2 | 0.185 | 0.239 | 0.054 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #3 | 0.699 | 0.75 | 0.051 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #1 | 0.465 | 0.516 | 0.051 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #3 | 0.504 | 0.554 | 0.05 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #2 | -0.084 | -0.042 | 0.042 |
| repeatability.md | Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes / table 1 | ICC [over initial states] #1 | 0.199 | 0.24 | 0.041 |
| repeatability.md | ... 156 more | | | | |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_whi | D_pred[1] | 344 | 479 | 135 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_the_plate.D_lift | akita_black_bowl_1 | 58 | 190 | 132 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket. | tomato_sauce_1 | 310 | 440 | 130 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it.D_lift | moka_pot_1 | 242 | 370 | 128 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_whi | white_yellow_mug_1 | 244 | 367 | 123 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it.D_lift | white_yellow_mug_1 | 189 | 300 | 111 |
| task_stats_v1.json | nom_goal/put_the_wine_bottle_on_the_rack | D_pred[0] | 190 | 293 | 103 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | D_pred[1] | 297 | 397 | 100 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket.D_lift | alphabet_soup_1 | 64 | 158 | 94 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | n | 8 | 100 | 92 |
| task_stats_v1.json | nom_object/pick_up_the_salad_dressing_and_place_it_in_the_basket | n | 8 | 100 | 92 |
| task_stats_v1.json | nom_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_p | D_pred[0] | 83 | 175 | 92 |
| task_stats_v1.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n | 10 | 100 | 90 |
| task_stats_v1.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n_success | 10 | 100 | 90 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | D_pred[1] | 395 | 482 | 87 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | n_success | 7 | 92 | 85 |
| task_stats_v1.json | nom_spatial/pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 74 | 158 | 84 |
| task_stats_v1.json | nom_object/pick_up_the_salad_dressing_and_place_it_in_the_basket | n_success | 7 | 87 | 80 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_top_of_the_cabinet.D_lift | akita_black_bowl_1 | 84 | 156 | 72 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | D_pred[1] | 384 | 455 | 71 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | D_part[1] | 366 | 432 | 66 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket.D_l | cream_cheese_1 | 112 | 177 | 65 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_bas | D_pred[0] | 217 | 280 | 63 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | D_pred[0] | 210 | 271 | 61 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | D_pred[0] | 188 | 247 | 59 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket. | alphabet_soup_1 | 122 | 180 | 58 |
| task_stats_v1.json | nom_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_p | akita_black_bowl_1 | 56 | 114 | 58 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | D_pred[1] | 362 | 418 | 56 |
| task_stats_v1.json | nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 125 | 181 | 56 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | D_pred[1] | 146 | 200 | 54 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | D_pred[0] | 197 | 251 | 54 |
| task_stats_v1.json | nom_goal/put_the_wine_bottle_on_the_rack | n | 49 | 100 | 51 |
| task_stats_v1.json | nom_goal/open_the_middle_drawer_of_the_cabinet | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/push_the_plate_to_the_front_of_the_stove | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_the_plate | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_the_stove | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_top_of_the_cabinet | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/put_the_cream_cheese_in_the_bowl | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_goal/put_the_wine_bottle_on_top_of_the_cabinet | n | 50 | 100 | 50 |
| task_stats_v1.json | ... 93 more | | | | |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_the_rack | D_pred[0] | 190 | 293 | 103 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | D_pred[0] | 184 | 197 | 13 |
| task_stats_v2.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | D_pred[1] | 247 | 243 | -4 |
| task_stats_v2.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | D_pred[0] | 479 | 481 | 2 |
| task_stats_v2.json | nom_goal/put_the_cream_cheese_in_the_bowl | n_success | 66 | 65 | -1 |
| task_stats_v2.json | nom_goal/put_the_cream_cheese_in_the_bowl.R_near_n | cream_cheese_1 | 67 | 66 | -1 |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_the_rack | n_success | 78 | 77 | -1 |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_the_rack.R_near_n | wine_bottle_1 | 78 | 77 | -1 |
| task_stats_v2.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_success | 48 | 49 | 1 |
| task_stats_v2.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.R_near_n | moka_pot_1 | 48 | 49 | 1 |
| task_stats_v2.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.R_near_n | moka_pot_2 | 49 | 50 | 1 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | n_success | 82 | 83 | 1 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate.R_near_n | akita_black_bowl_1 | 82 | 83 | 1 |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_the_rack.R_near | wine_bottle_1 | 0.144245 | 0.144476 | 0.000231367 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_the_rack | D_pred[0] | 190 | 293 | 103 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | D_pred[0] | 184 | 197 | 13 |
| task_stats_v3.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | D_pred[1] | 247 | 243 | -4 |
| task_stats_v3.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | D_pred[0] | 479 | 481 | 2 |
| task_stats_v3.json | nom_goal/put_the_cream_cheese_in_the_bowl | n_success | 66 | 65 | -1 |
| task_stats_v3.json | nom_goal/put_the_cream_cheese_in_the_bowl.R_near_n | cream_cheese_1 | 67 | 66 | -1 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_the_rack | n_success | 78 | 77 | -1 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_the_rack.R_near_n | wine_bottle_1 | 78 | 77 | -1 |
| task_stats_v3.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_success | 48 | 49 | 1 |
| task_stats_v3.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.R_near_n | moka_pot_1 | 48 | 49 | 1 |
| task_stats_v3.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove.R_near_n | moka_pot_2 | 49 | 50 | 1 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | n_success | 82 | 83 | 1 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate.R_near_n | akita_black_bowl_1 | 82 | 83 | 1 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_the_rack.R_near | wine_bottle_1 | 0.144245 | 0.144476 | 0.000231367 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed0 | 20 | 30 | 10 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed0 | 35 | 29 | -6 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | id_seed0= | len_calls_seed0 | 45 | 49 | 4 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/open_the_top_drawer_and_put_the_bowl_inside | id_seed0=n | len_calls_seed0 | 19 | 23 | 4 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed1 | 37 | 34 | -3 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 15 | 13 | -2 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 15 | 13 | -2 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 13 | 15 | 2 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed0 | 37 | 36 | -1 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/open_the_top_drawer_and_put_the_bowl_inside | id_seed0=n | len_calls_seed0 | 17 | 18 | 1 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 14 | 13 | -1 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 12 | 13 | 1 |
| twin_pairs.csv | suite=libero_goal | task=nom_goal/put_the_wine_bottle_on_the_rack | id_seed0=nom_goal/put_ | len_calls_seed1 | 15 | 14 | -1 |
| twin_pairs.csv | suite=libero_spatial | task=nom_spatial/pick_up_the_black_bowl_from_table_center_and_place | len_calls_seed1 | 11 | 10 | -1 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=first_call | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q005 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q010 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q015 | n_T4_FF | 4884 | 4940 | 56 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q025 | n_T4_FF | 4872 | 4928 | 56 |
| twins.csv | ... 5425 more | | | | |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T2 - T1 #3 | 0 | 22.5 | 22.5 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T2 (fw) #4 | 33.3 | 54.5 | 21.2 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T2 - T1 #5 | 0 | 20 | 20 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #5 | 79.7 | 66.7 | -13 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #5 | 79.7 | 66.7 | -13 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #5 | 79.7 | 66.7 | -13 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #5 | 79.7 | 66.7 | -13 |
| twins.md | T5 first call on discordant twins: T1 (all pairs at c = 1 are at risk) / share o / table 1 | T1 first call #5 | 79.7 | 66.7 | -13 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 all #5 | 79.7 | 66.7 | -13 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 at-risk #5 | 79.7 | 66.7 | -13 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 on T2 subset #5 | 79.7 | 66.7 | -13 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T2 - T1 #1 | -10.8 | 1.6 | 12.4 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / acm #3 | q035 | 43.3 | 55.2 | 11.9 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T2 - T1 #4 | -20 | -8.1 | 11.9 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #2 | 50 | 39.7 | -10.3 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #2 | 50 | 39.7 | -10.3 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #2 | 50 | 39.7 | -10.3 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #2 | 50 | 39.7 | -10.3 |
| twins.md | T5 first call on discordant twins: T1 (all pairs at c = 1 are at risk) / share o / table 1 | T1 first call #2 | 50 | 39.7 | -10.3 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 all #2 | 50 | 39.7 | -10.3 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 at-risk #2 | 50 | 39.7 | -10.3 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 on T2 subset #2 | 50 | 39.7 | -10.3 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #1 | 63.3 | 53.4 | -9.9 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #1 | 63.3 | 53.4 | -9.9 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #1 | 63.3 | 53.4 | -9.9 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #1 | 63.3 | 53.4 | -9.9 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / hs0_log | first_call | 63.3 | 53.4 | -9.9 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / hs0_log | q005 | 63.3 | 53.4 | -9.9 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / hs0_log | q010 | 63.3 | 53.4 | -9.9 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / hs0_log | q015 | 63.3 | 53.4 | -9.9 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / hs0_log | q025 | 63.3 | 53.4 | -9.9 |
| twins.md | T5 first call on discordant twins: T1 (all pairs at c = 1 are at risk) / share o / table 1 | T1 first call #1 | 63.3 | 53.4 | -9.9 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 all #1 | 63.3 | 53.4 | -9.9 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 at-risk #1 | 63.3 | 53.4 | -9.9 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T1 on T2 subset #1 | 63.3 | 53.4 | -9.9 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #5 | 65.9 | 56.3 | -9.6 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #5 | 65.9 | 56.3 | -9.6 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #3 | 75 | 65.5 | -9.5 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled #3 | 75 | 65.5 | -9.5 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted #3 | 75 | 65.5 | -9.5 |
| twins.md | ... 3553 more | | | | |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q035 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q035 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q035 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q035 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q035 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q035 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q035 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q035 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q035 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q035 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q035 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q035 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q035 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q035 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q035 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q035 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q035 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q035 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q035 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q035 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T2_fw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T2_fw-T1_sub | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T2_pw | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T3 | task_n | 1999 | 1998 | -1 |
| twins_bootstrap.csv | ... 14241 more | | | | |

Interval statements that changed: 7444; 435 of them are differences (the zero test applies to these only, --zero-diff-only); **16 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | misplace | observed - chance (pp) [95 % C | +6.7 [+0.2, +13.5] | +5.7 [-0.7, +12.8] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_single | lost_object | observed - chance (pp) [95 % C | +10.7 [-0.8, +22.5] | +10.5 [+0.4, +22.3] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_acm_exec | lost_object | alarm - event, s: median [q25, | +2.0 [+0.8, +4.2] | +2.0 [-2.0, +3.8] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_acm_exec | lost_object@first_anom | alarm - event, s: median [q25, | +2.0 [+0.8, +4.2] | +2.0 [-2.0, +3.8] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | grasp_fail | alarm - event, s: median [q25, | -2.5 [-5.5, -0.5] | -2.0 [-4.5, +0.5] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | other | alarm - event, s: median [q25, | -0.5 [-3.2, +2.2] | -6.0 [-6.2, -0.5] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | other@first_anomaly | alarm - event, s: median [q25, | -0.5 [-3.2, +2.2] | -6.0 [-6.2, -0.5] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / tce | misplace@first_anomaly | alarm - event, s: median [q25, | -3.5 [-6.0, -0.4] | -3.5 [-5.6, +0.0] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=misplace | diff_ci | [0.2042, 13.4927] | [-0.7030, 12.8095] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=lost_object | diff_ci | [-0.7733, 22.4695] | [0.4418, 22.2566] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T2 - T1 | -14.3 [-28.0, -0.7] [-30.2, -0.9] | -7.6 [-20.2, +6.6] [-24.6, +8.4] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / init_knn #5 | T4 FF - disc | +6.9 [+0.4, +13.8] [+1.9, +12.1] | +6.3 [-1.0, +13.0] [+1.2, +11.9] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / instr_gap #3 | T4 FF - disc | +13.1 [-2.0, +27.9] [+1.9, +23.4] | +19.5 [+4.9, +34.4] [+4.2, +29.6] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / samp_var_cum | T4 FF - disc | +10.4 [-0.1, +21.1] [-1.3, +23.9] | +11.5 [+1.1, +21.7] [+0.3, +24.4] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / stac_multi #5 | T4 FF - disc | +7.1 [-0.3, +14.1] [-1.8, +15.3] | +7.9 [+0.8, +14.8] [-0.7, +15.8] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / tce #5 | T4 FF - disc | +7.3 [-0.1, +14.1] [-0.8, +15.0] | +7.4 [+0.7, +14.4] [-0.7, +15.4] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | ALL_FAILURES #2 | observed - chance (pp) [95 % C | +3.5 [+0.8, +6.3] | +3.0 [+0.5, +5.6] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | ALL_FAILURES #3 | observed - chance (pp) [95 % C | +1.7 [-0.5, +4.1] | +1.2 [-1.0, +3.6] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | ALL_FAILURES | observed - chance (pp) [95 % C | +5.2 [+2.3, +8.0] | +4.7 [+1.8, +7.6] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | grasp_fail #2 | observed - chance (pp) [95 % C | +3.1 [-0.0, +6.8] | +2.9 [-0.2, +6.4] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | grasp_fail #3 | observed - chance (pp) [95 % C | +0.8 [-2.1, +3.7] | +0.6 [-2.2, +3.5] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | grasp_fail | observed - chance (pp) [95 % C | +5.4 [+1.9, +9.2] | +5.2 [+1.6, +9.0] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object #2 | observed - chance (pp) [95 % C | +1.9 [-6.0, +11.5] | +0.3 [-7.4, +9.7] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object #3 | observed - chance (pp) [95 % C | +1.1 [-6.4, +9.4] | -0.4 [-6.5, +7.5] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object | observed - chance (pp) [95 % C | +1.7 [-6.1, +11.3] | +0.1 [-7.3, +8.5] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | misplace #2 | observed - chance (pp) [95 % C | +5.1 [-1.0, +12.0] | +4.1 [-1.9, +10.9] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | misplace #3 | observed - chance (pp) [95 % C | +3.1 [-2.7, +9.4] | +2.1 [-3.3, +8.4] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | other #2 | observed - chance (pp) [95 % C | -2.3 [-6.4, +4.5] | -2.5 [-6.5, +4.3] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | other #3 | observed - chance (pp) [95 % C | -2.0 [-6.1, +4.8] | -2.2 [-6.2, +4.3] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | other | observed - chance (pp) [95 % C | -2.3 [-6.4, +4.5] | -2.5 [-6.5, +4.1] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | ALL_FAILURES #2 | observed - chance (pp) [95 % C | +10.8 [+7.5, +14.1] | +10.8 [+7.5, +14.0] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | ALL_FAILURES #3 | observed - chance (pp) [95 % C | +9.0 [+6.0, +12.2] | +8.9 [+5.8, +12.0] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | ALL_FAILURES | observed - chance (pp) [95 % C | +12.3 [+8.9, +15.7] | +12.0 [+8.7, +15.5] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | grasp_fail #2 | observed - chance (pp) [95 % C | +10.9 [+7.1, +15.3] | +10.9 [+6.9, +15.3] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | grasp_fail #3 | observed - chance (pp) [95 % C | +7.3 [+3.7, +11.0] | +7.3 [+3.6, +10.9] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | grasp_fail | observed - chance (pp) [95 % C | +13.2 [+8.6, +17.9] | +12.9 [+8.5, +17.6] | excludes 0 | excludes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | lost_object #2 | observed - chance (pp) [95 % C | +1.7 [-6.1, +11.2] | +3.6 [-4.6, +14.7] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | lost_object #3 | observed - chance (pp) [95 % C | +3.5 [-4.4, +13.1] | +5.5 [-3.2, +15.4] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | lost_object | observed - chance (pp) [95 % C | +1.2 [-6.7, +10.7] | +3.0 [-6.4, +12.7] | includes 0 | includes 0 |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | misplace #2 | observed - chance (pp) [95 % C | +12.8 [+5.0, +20.6] | +11.7 [+4.1, +19.5] | excludes 0 | excludes 0 |

Files only before: `audit/alarms_agg.csv`, `audit/alarms_fold.csv`, `audit/alarms_sweep.csv`, `audit/alarms_task.csv`, `audit/alarms_thirds.csv`, `audit/bootstrap.csv`, `audit/metrics_long.csv`, `audit/metrics_summary.csv`, `audit/sanity.json`, `audit/sanity.md`, `audit/summary.md`, `audit/summary_interim.md`, `audit/train_settings.json`, `event_conditioned.md`, `event_conditioned_A_base_rates.csv`, `event_conditioned_A_first_attempt_time.csv`, `event_conditioned_A_n_attempts.csv`, `event_conditioned_B_auroc.csv`, `event_conditioned_B_reference.csv`, `event_conditioned_C_trivial.csv`, `event_conditioned_D_exclusions.csv`, `event_conditioned_D_successes.csv`, `event_conditioned_D_timing.csv`, `event_conditioned_population.csv`, `failure_types_probes.md`, `failure_types_probes_t4.csv`, `failure_types_probes_t5_event_aligned.csv`, `failure_types_probes_t6_lead_time.csv`, `failure_types_probes_t6c_pre_event_vs_chance.csv`, `failure_types_probes_t7_twins.csv`, `failure_types_probes_t7_twins_event_aligned.csv`, `v1_snapshot_libero10_346/descriptives_v1.json`, `v1_snapshot_libero10_346/descriptives_v1.md`, `v1_snapshot_libero10_346/labels_v1.md`, `v1_snapshot_libero10_346/task_stats_v1.json`

## `<AUDIT_ROOT>/results/pre` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/pre`

Directory summary: 24 files on both sides, 102339 numeric cells compared, 36774 different in 23 files, largest absolute difference 202; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| c1/per_task.csv | 12960 | 4991 | 12.2 | 0 / 0 |
| c1/gate.csv | 6048 | 4316 | 23.6 | 0 / 0 |
| c1/metrics.csv | 4788 | 2975 | 14 | 0 / 0 |
| c1/preds_seed3.json | 2772 | 2057 | 200 | 20 / 8 |
| c1/preds_seed2.json | 2772 | 2046 | 200 | 20 / 8 |
| c1/preds_seed1.json | 2764 | 2040 | 200 | 28 / 4 |
| c1/preds_seed0.json | 2754 | 1990 | 200 | 2 / 14 |
| c1/preds_seed4.json | 2778 | 1988 | 200 | 2 / 14 |
| main/preds_seed1.json | 2804 | 1828 | 200 | 0 / 0 |
| main/preds_seed2.json | 2746 | 1784 | 200 | 4 / 28 |
| main/preds_seed3.json | 2766 | 1771 | 200 | 2 / 14 |
| main/preds_seed0.json | 2762 | 1750 | 200 | 0 / 0 |
| main/preds_seed4.json | 2760 | 1750 | 200 | 2 / 14 |
| summary.md | 2516 | 1692 | 200 | 6 / 6 |
| main/per_task.csv | 3240 | 1347 | 2.2 | 0 / 0 |
| main/gate.csv | 864 | 746 | 22 | 0 / 0 |
| c1/diffs.csv | 672 | 651 | 0.0325759 | 0 / 0 |
| main/metrics.csv | 864 | 541 | 2.2 | 0 / 0 |
| main/eval_meta.json | 327 | 174 | 4 | 14 / 21 |
| c1/eval_meta.json | 265 | 164 | 4 | 19 / 26 |
| main/diffs.csv | 96 | 93 | 0.0135038 | 0 / 0 |
| episodes.csv | 42000 | 79 | 202 | 0 / 0 |
| feature_checks.json | 21 | 1 | 1 | 0 / 4 |
| feature_names.json | 0 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5-plan | signal=b-a | hi | 0.102332 | 0.069756 | -0.0325759 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5 | signal=b-a | lo | -0.0494441 | -0.0808048 | -0.0313607 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5 | signal=b-a | diff | -0.00331729 | -0.0326989 | -0.0293816 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=SH_M5-plan | signal=b-a | hi | 0.0360033 | 0.00805635 | -0.0279469 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=SH_M5-plan | signal=b-a | diff | -0.0261379 | -0.051749 | -0.0256111 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=SH_M5-plan | signal=b-a | lo | -0.086449 | -0.11189 | -0.025441 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M4w | signal=b-a | lo | -0.0342246 | -0.0595106 | -0.025286 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5 | signal=b-a | hi | 0.0378216 | 0.0133086 | -0.024513 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5-plan | signal=b-a | diff | 0.0446932 | 0.0203012 | -0.024392 |
| c1/diffs.csv | subset=libero_object | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | hi | 0.11932 | 0.0954509 | -0.0238691 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M4p | signal=b-a | hi | 0.10334 | 0.127 | 0.0236603 |
| c1/diffs.csv | subset=libero_object | comparison=M5 - M5-plan | model=M5 | signal=b | lo | -0.0786321 | -0.101991 | -0.0233585 |
| c1/diffs.csv | subset=libero_object | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | diff | 0.0416047 | 0.0197071 | -0.0218975 |
| c1/diffs.csv | subset=libero_goal | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | hi | 0.100545 | 0.119821 | 0.0192754 |
| c1/diffs.csv | subset=libero_goal | comparison=M5 - M5-plan | model=M5 | signal=a | hi | 0.0753806 | 0.0942565 | 0.0188759 |
| c1/diffs.csv | subset=libero_object | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | lo | -0.0288834 | -0.0475276 | -0.0186442 |
| c1/diffs.csv | subset=libero_spatial | comparison=b - a | model=M4p | signal=b-a | hi | 0.0555515 | 0.0723513 | 0.0167998 |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M5 - M5-plan | model=M5 | signal=a | lo | -0.0145437 | -0.0313102 | -0.0167664 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M4w | signal=b-a | diff | 0.00232619 | -0.0142676 | -0.0165938 |
| c1/diffs.csv | subset=libero_goal | comparison=M2+plan - M2 | model=M2+plan | signal=b | lo | -0.0305436 | -0.0470126 | -0.016469 |
| c1/diffs.csv | subset=libero_object | comparison=b - a | model=M5-plan | signal=b-a | lo | -0.0166139 | -0.0330408 | -0.0164269 |
| c1/diffs.csv | subset=libero_10 | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | lo | -0.0434685 | -0.0272544 | 0.0162141 |
| c1/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | hi | 0.0547249 | 0.0705841 | 0.0158592 |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M5 - M5-plan | model=M5 | signal=a | diff | 0.0235258 | 0.00766795 | -0.0158579 |
| c1/diffs.csv | subset=libero_object | comparison=M5 - M5-plan | model=M5 | signal=b | diff | -0.0091312 | -0.0249127 | -0.0157815 |
| c1/diffs.csv | subset=libero_10 | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | diff | 0.00399834 | 0.019766 | 0.0157676 |
| c1/diffs.csv | subset=libero_goal | comparison=b - a | model=M4w+plan | signal=b-a | hi | 0.0502162 | 0.0659755 | 0.0157593 |
| c1/diffs.csv | subset=shifted_tasks | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | hi | 0.0771817 | 0.092872 | 0.0156902 |
| c1/diffs.csv | subset=libero_10 | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | hi | 0.0510597 | 0.0664782 | 0.0154186 |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | hi | 0.0481876 | 0.0633849 | 0.0151973 |
| c1/diffs.csv | subset=libero_goal | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | hi | 0.0837351 | 0.0985607 | 0.0148256 |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | diff | 0.00168405 | 0.0165092 | 0.0148252 |
| c1/diffs.csv | subset=libero_spatial | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | lo | 0.000837599 | -0.0139429 | -0.0147805 |
| c1/diffs.csv | subset=libero_goal | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | diff | 0.0354301 | 0.0501854 | 0.0147553 |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M5 - M5-plan | model=M5 | signal=a | hi | 0.0626641 | 0.0481908 | -0.0144732 |
| c1/diffs.csv | subset=libero_goal | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | lo | -0.0312394 | -0.0172105 | 0.014029 |
| c1/diffs.csv | subset=libero_spatial | comparison=b - a | model=M4p | signal=b-a | diff | 0.008913 | 0.0229252 | 0.0140122 |
| c1/diffs.csv | subset=libero_goal | comparison=M5 - M5-plan | model=M5 | signal=a | diff | 0.0296483 | 0.043621 | 0.0139727 |
| c1/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | lo | -0.00470193 | 0.00916028 | 0.0138622 |
| c1/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | diff | 0.0278244 | 0.0415386 | 0.0137142 |
| c1/diffs.csv | ... 611 more | | | | |
| c1/eval_meta.json | cfg_counts.a|SH_M2.{"C": 10 | 0} | 4 | 8 | 4 |
| c1/eval_meta.json | cfg_counts.b|M5 | {"d": 5, "depth": 3, "iters": 100} | 5 | 9 | 4 |
| c1/eval_meta.json | cfg_counts.a|M2.{"C": 0 | 1} | 9 | 12 | 3 |
| c1/eval_meta.json | cfg_counts.a|M3.{"alpha": 0.1, "g": 0 | 3} | 12 | 9 | -3 |
| c1/eval_meta.json | cfg_counts.a|M4p+plan.{"C": 0 | 01, "d": 20} | 4 | 1 | -3 |
| c1/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 10, "depth": 2, "iters": 300} | 1 | 4 | 3 |
| c1/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 10, "depth": 3, "iters": 300} | 6 | 3 | -3 |
| c1/eval_meta.json | cfg_counts.b|M2.{"C": 0 | 1} | 14 | 11 | -3 |
| c1/eval_meta.json | cfg_counts.b|M2.{"C": 1 | 0} | 3 | 6 | 3 |
| c1/eval_meta.json | cfg_counts.b|M3+plan.{"alpha": 1.0, "g": 0 | 3} | 12 | 9 | -3 |
| c1/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 1 | 0, "d": 10} | 2 | 5 | 3 |
| c1/eval_meta.json | cfg_counts.b|M4w+plan.{"C": 1 | 0, "d": 2} | 3 | 6 | 3 |
| c1/eval_meta.json | cfg_counts.b|SH_M5-plan | {"d": 5, "depth": 3, "iters": 100} | 3 | 6 | 3 |
| c1/eval_meta.json | cfg_counts.a|M1 | {"k": 10} | 14 | 16 | 2 |
| c1/eval_meta.json | cfg_counts.a|M1 | {"k": 20} | 5 | 3 | -2 |
| c1/eval_meta.json | cfg_counts.a|M1+plan | {"k": 10} | 14 | 16 | 2 |
| c1/eval_meta.json | cfg_counts.a|M1+plan | {"k": 5} | 5 | 3 | -2 |
| c1/eval_meta.json | cfg_counts.a|M2.{"C": 1 | 0} | 6 | 4 | -2 |
| c1/eval_meta.json | cfg_counts.a|M3+plan.{"alpha": 0.1, "g": 0 | 3} | 12 | 10 | -2 |
| c1/eval_meta.json | cfg_counts.a|M3.{"alpha": 1.0, "g": 0 | 3} | 3 | 5 | 2 |
| c1/eval_meta.json | cfg_counts.a|M4p+plan.{"C": 0 | 01, "d": 50} | 6 | 4 | -2 |
| c1/eval_meta.json | cfg_counts.a|M4p+plan.{"C": 0 | 01, "d": 5} | 1 | 3 | 2 |
| c1/eval_meta.json | cfg_counts.a|M4p+plan.{"C": 1 | 0, "d": 50} | 1 | 3 | 2 |
| c1/eval_meta.json | cfg_counts.a|M4w.{"C": 0 | 01, "d": 20} | 9 | 7 | -2 |
| c1/eval_meta.json | cfg_counts.a|M4w.{"C": 0 | 1, "d": 20} | 5 | 7 | 2 |
| c1/eval_meta.json | cfg_counts.a|M5 | {"d": 10, "depth": 3, "iters": 100} | 4 | 2 | -2 |
| c1/eval_meta.json | cfg_counts.a|M5 | {"d": 5, "depth": 3, "iters": 100} | 7 | 9 | 2 |
| c1/eval_meta.json | cfg_counts.a|M5-plan | {"d": 10, "depth": 2, "iters": 300} | 3 | 1 | -2 |
| c1/eval_meta.json | cfg_counts.a|M6.{"alpha": 0.1, "g": 0 | 3} | 10 | 8 | -2 |
| c1/eval_meta.json | cfg_counts.a|M6t.{"alpha": 1.0, "g": 0 | 3} | 8 | 6 | -2 |
| c1/eval_meta.json | cfg_counts.a|SH_M2.{"C": 0 | 01} | 11 | 9 | -2 |
| c1/eval_meta.json | cfg_counts.a|SH_M2.{"C": 0 | 1} | 6 | 4 | -2 |
| c1/eval_meta.json | cfg_counts.a|SH_M4w.{"C": 1 | 0, "d": 2} | 2 | 4 | 2 |
| c1/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 5, "depth": 2, "iters": 300} | 3 | 1 | -2 |
| c1/eval_meta.json | cfg_counts.b|M1 | {"k": 5} | 3 | 5 | 2 |
| c1/eval_meta.json | cfg_counts.b|M2+plan.{"C": 0 | 01} | 11 | 13 | 2 |
| c1/eval_meta.json | cfg_counts.b|M2+plan.{"C": 0 | 1} | 8 | 6 | -2 |
| c1/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 0 | 01, "d": 20} | 5 | 3 | -2 |
| c1/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 0 | 1, "d": 50} | 3 | 1 | -2 |
| c1/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 0 | 1, "d": 5} | 3 | 1 | -2 |
| c1/eval_meta.json | ... 124 more | | | | |
| c1/gate.csv | subset=all | signal=a | model=SH_M2 | refused_fail_mean | 304.4 | 280.8 | -23.6 |
| c1/gate.csv | subset=libero_10 | signal=a | model=SH_M2 | refused_fail_mean | 164.2 | 143.6 | -20.6 |
| c1/gate.csv | subset=all | signal=a | model=M4p | refused_fail_mean | 259 | 239.8 | -19.2 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p | refused_fail_mean | 138.8 | 120.4 | -18.4 |
| c1/gate.csv | subset=all | signal=a | model=M4p+plan #2 | refused_fail_mean | 150.2 | 166.8 | 16.6 |
| c1/gate.csv | subset=all | signal=a | model=M4p+plan | refused_fail_mean | 234.6 | 251 | 16.4 |
| c1/gate.csv | subset=all | signal=a | model=SH_M2 #2 | refused_fail_mean | 205.2 | 188.8 | -16.4 |
| c1/gate.csv | subset=libero_10 | signal=a | model=SH_M2 | refused_succ_mean | 186.6 | 170.4 | -16.2 |
| c1/gate.csv | subset=all | signal=a | model=M4p #2 | refused_fail_mean | 173.4 | 157.4 | -16 |
| c1/gate.csv | subset=shifted_tasks | signal=a | model=M4p+plan | refused_succ_mean | 211.2 | 195.8 | -15.4 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p #2 | refused_fail_mean | 84.4 | 69.6 | -14.8 |
| c1/gate.csv | subset=all | signal=a | model=M1 #2 | refused_succ_mean | 96.6 | 111.2 | 14.6 |
| c1/gate.csv | subset=all | signal=a | model=M0 #2 | refused_succ_mean | 86.4 | 100.8 | 14.4 |
| c1/gate.csv | subset=shifted_tasks | signal=b | model=M0 | refused_succ_mean | 97.4 | 110.8 | 13.4 |
| c1/gate.csv | subset=all | signal=b | model=M5 #2 | refused_succ_mean | 162.2 | 175 | 12.8 |
| c1/gate.csv | subset=libero_10 | signal=a | model=SH_M2 #2 | refused_fail_mean | 94.2 | 81.8 | -12.4 |
| c1/gate.csv | subset=shifted_tasks | signal=a | model=SH_M2 | refused_fail_mean | 176 | 163.6 | -12.4 |
| c1/gate.csv | subset=libero_goal | signal=b | model=M0 | refused_succ_mean | 3.4 | 15.8 | 12.4 |
| c1/gate.csv | subset=libero_goal | signal=a | model=M0 #2 | refused_succ_mean | 3.2 | 15.6 | 12.4 |
| c1/gate.csv | subset=all | signal=a | model=M1 #2 | refused_fail_mean | 201.6 | 213.8 | 12.2 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p | refused_succ_mean | 152.8 | 140.8 | -12 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p #2 | refused_succ_mean | 88.4 | 76.6 | -11.8 |
| c1/gate.csv | subset=libero_goal | signal=a | model=M5-plan | refused_succ_mean | 51.8 | 63.6 | 11.8 |
| c1/gate.csv | subset=exact_twin_tasks | signal=a | model=M4p | refused_fail_mean | 116.6 | 104.8 | -11.8 |
| c1/gate.csv | subset=all | signal=b | model=M4p+plan | refused_succ_mean | 343.6 | 332 | -11.6 |
| c1/gate.csv | subset=libero_goal | signal=a | model=SH_M5-plan | refused_succ_mean | 52 | 63.6 | 11.6 |
| c1/gate.csv | subset=libero_10 | signal=b | model=M2 | refused_fail_mean | 178.4 | 166.8 | -11.6 |
| c1/gate.csv | subset=all | signal=b | model=M1 | refused_fail_mean | 343.4 | 331.8 | -11.6 |
| c1/gate.csv | subset=all | signal=b | model=M0 | refused_succ_mean | 286.2 | 297.6 | 11.4 |
| c1/gate.csv | subset=exact_twin_tasks | signal=a | model=M4p | refused_succ_mean | 137 | 125.6 | -11.4 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p+plan | refused_fail_mean | 100 | 111.4 | 11.4 |
| c1/gate.csv | subset=exact_twin_tasks | signal=a | model=M4p+plan #2 | refused_succ_mean | 70.2 | 81.6 | 11.4 |
| c1/gate.csv | subset=all | signal=b | model=M2 | refused_fail_mean | 351.4 | 340 | -11.4 |
| c1/gate.csv | subset=exact_twin_tasks | signal=a | model=SH_M2 | refused_fail_mean | 128.4 | 117.2 | -11.2 |
| c1/gate.csv | subset=libero_goal | signal=a | model=M5 | refused_succ_mean | 46.8 | 58 | 11.2 |
| c1/gate.csv | subset=all | signal=a | model=M1+plan | refused_succ_mean | 253.8 | 265 | 11.2 |
| c1/gate.csv | subset=all | signal=b | model=M4p | refused_fail_mean | 312.2 | 323.4 | 11.2 |
| c1/gate.csv | subset=libero_10 | signal=a | model=SH_M2 #2 | refused_succ_mean | 93 | 82 | -11 |
| c1/gate.csv | subset=libero_10 | signal=a | model=M4p+plan | refused_succ_mean | 124.2 | 135 | 10.8 |
| c1/gate.csv | subset=libero_10 | signal=b | model=M5 #2 | refused_succ_mean | 139.8 | 150.6 | 10.8 |
| c1/gate.csv | ... 4276 more | | | | |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M0 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M1 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M1+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M2 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M2+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M3 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M3+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M4p | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M4p+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M4w | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M4w+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M5 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M5-plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M6 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=M6t | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=SH_M2 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=SH_M4w | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=a | model=SH_M5-plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M0 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M1 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M1+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M2 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M2+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M3 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M3+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M4p | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M4p+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M4w | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M4w+plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M5 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M5-plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M6 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=M6t | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=SH_M2 | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=SH_M4w | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_goal | signal=b | model=SH_M5-plan | n_pairs | 1850 | 1864 | 14 |
| c1/metrics.csv | subset=libero_spatial | signal=a | model=M0 | n_pairs | 1864.2 | 1852 | -12.2 |
| c1/metrics.csv | subset=libero_spatial | signal=a | model=M1 | n_pairs | 1864.2 | 1852 | -12.2 |
| c1/metrics.csv | subset=libero_spatial | signal=a | model=M1+plan | n_pairs | 1864.2 | 1852 | -12.2 |
| c1/metrics.csv | subset=libero_spatial | signal=a | model=M2 | n_pairs | 1864.2 | 1852 | -12.2 |
| c1/metrics.csv | ... 2935 more | | | | |
| c1/per_task.csv | signal=a | model=M0 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M1 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M1+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M2 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M2+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M3 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M3+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M4p | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M4p+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M4w | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M4w+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M5 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M5-plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M6 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M6t | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=SH_M2 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=SH_M4w | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_i | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=SH_M5-plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_pla | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M0 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M1 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M1+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M2 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M2+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M3 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M3+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M4p | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M4p+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M4w | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M4w+plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M5 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M5-plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_ | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M6 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=M6t | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_o | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=SH_M2 | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=SH_M4w | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_i | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=b | model=SH_M5-plan | task=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_pla | n_pairs | 275.2 | 263 | -12.2 |
| c1/per_task.csv | signal=a | model=M0 | task=nom_goal/put_the_wine_bottle_on_the_rack | bench=libero_goal | n_pairs | 325.6 | 335.4 | 9.8 |
| c1/per_task.csv | signal=a | model=M1 | task=nom_goal/put_the_wine_bottle_on_the_rack | bench=libero_goal | n_pairs | 325.6 | 335.4 | 9.8 |
| c1/per_task.csv | signal=a | model=M1+plan | task=nom_goal/put_the_wine_bottle_on_the_rack | bench=libero_go | n_pairs | 325.6 | 335.4 | 9.8 |
| c1/per_task.csv | signal=a | model=M2 | task=nom_goal/put_the_wine_bottle_on_the_rack | bench=libero_goal | n_pairs | 325.6 | 335.4 | 9.8 |
| c1/per_task.csv | ... 4951 more | | | | |
| c1/preds_seed0.json | info.a.M5[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | info.a.SH_M5-plan[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed0.json | info.b.M5-plan[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | info.b.M5[2].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | info.b.M5[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | info.b.M6[2].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | info.b.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed0.json | (top) | seconds | 382.463 | 280.722 | -101.741 |
| c1/preds_seed0.json | info.b.M4p[1].cfg | d | 50 | 10 | -40 |
| c1/preds_seed0.json | info.a.M4w[0].cfg | d | 5 | 20 | 15 |
| c1/preds_seed0.json | info.b.M1[1].cfg | k | 20 | 5 | -15 |
| c1/preds_seed0.json | info.b.M4p[3].cfg | d | 20 | 5 | -15 |
| c1/preds_seed0.json | info.a.M4w+plan[3].cfg | d | 20 | 10 | -10 |
| c1/preds_seed0.json | info.b.M4p+plan[2].cfg | d | 20 | 10 | -10 |
| c1/preds_seed0.json | info.b.M4w+plan[4].cfg | d | 10 | 20 | 10 |
| c1/preds_seed0.json | info.a.SH_M4w[4].cfg | d | 10 | 2 | -8 |
| c1/preds_seed0.json | info.a.M1+plan[4].cfg | k | 5 | 10 | 5 |
| c1/preds_seed0.json | info.a.M4p+plan[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.a.M5-plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.a.M5[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.a.M5[4].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.a.SH_M5-plan[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.a.SH_M5-plan[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.a.SH_M5-plan[3].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.b.M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.b.M5-plan[3].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.b.M5[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.b.M5[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.b.M5[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.b.M6[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed0.json | info.b.M6t[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.b.SH_M5-plan[3].cfg | d | 5 | 10 | 5 |
| c1/preds_seed0.json | info.a.M0[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M1+plan[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M1[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M2+plan[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M2[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M3+plan[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M3[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | info.a.M4p+plan[1] | n_train_fail | 288 | 291 | 3 |
| c1/preds_seed0.json | ... 1950 more | | | | |
| c1/preds_seed1.json | info.a.M5[1].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed1.json | info.a.M5[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed1.json | info.a.SH_M5-plan[2].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed1.json | info.a.SH_M5-plan[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed1.json | info.b.M5-plan[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed1.json | info.b.M5-plan[2].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed1.json | (top) | seconds | 437.033 | 298.544 | -138.489 |
| c1/preds_seed1.json | info.a.M4p+plan[1].cfg | d | 50 | 5 | -45 |
| c1/preds_seed1.json | info.b.M4w+plan[2].cfg | d | 20 | 2 | -18 |
| c1/preds_seed1.json | info.a.SH_M4w[0].cfg | d | 5 | 20 | 15 |
| c1/preds_seed1.json | info.a.M1[1].cfg | k | 20 | 10 | -10 |
| c1/preds_seed1.json | info.b.SH_M4w[0].cfg | d | 10 | 20 | 10 |
| c1/preds_seed1.json | info.a.SH_M2[1].cfg | C | 0.01 | 10 | 9.99 |
| c1/preds_seed1.json | info.a.M3+plan[0].cfg | alpha | 0.1 | 10 | 9.9 |
| c1/preds_seed1.json | info.a.M6t[0].cfg | alpha | 0.1 | 10 | 9.9 |
| c1/preds_seed1.json | info.a.M2+plan[1].cfg | C | 10 | 1 | -9 |
| c1/preds_seed1.json | info.a.M3[0].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed1.json | info.a.M6[0].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed1.json | info.b.M2+plan[4].cfg | C | 1 | 10 | 9 |
| c1/preds_seed1.json | info.b.M3+plan[0].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed1.json | info.b.M6t[0].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed1.json | info.a.M4p[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.a.M5-plan[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.a.M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.a.M5-plan[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.a.M5-plan[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.a.M5[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.a.SH_M5-plan[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.a.SH_M5-plan[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.a.SH_M5-plan[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.b.M4p+plan[4].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.b.M5-plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.M5-plan[3].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.M5-plan[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.M5[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed1.json | info.b.M5[3].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.SH_M5-plan[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.SH_M5-plan[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.SH_M5-plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed1.json | info.b.M4w+plan[1].cfg | d | 5 | 2 | -3 |
| c1/preds_seed1.json | ... 2000 more | | | | |
| c1/preds_seed2.json | info.a.M5[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.a.M5[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.a.SH_M5-plan[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed2.json | info.a.SH_M5-plan[2].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed2.json | info.a.SH_M5-plan[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.a.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.b.M5-plan[1].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.b.M5-plan[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.b.M5[1].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.b.M5[4].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed2.json | info.b.SH_M5-plan[0].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed2.json | info.b.SH_M5-plan[4].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed2.json | (top) | seconds | 373.914 | 285.226 | -88.6884 |
| c1/preds_seed2.json | info.a.M4p+plan[0].cfg | d | 20 | 50 | 30 |
| c1/preds_seed2.json | info.a.M4p[3].cfg | d | 20 | 50 | 30 |
| c1/preds_seed2.json | info.b.M4p+plan[0].cfg | d | 20 | 50 | 30 |
| c1/preds_seed2.json | info.b.M4w+plan[0].cfg | d | 20 | 2 | -18 |
| c1/preds_seed2.json | info.b.M4w[4].cfg | d | 20 | 2 | -18 |
| c1/preds_seed2.json | info.b.M4p+plan[4].cfg | d | 20 | 10 | -10 |
| c1/preds_seed2.json | info.a.M3+plan[0].cfg | alpha | 10 | 1 | -9 |
| c1/preds_seed2.json | info.a.M3+plan[4].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed2.json | info.a.M6t[0].cfg | alpha | 10 | 1 | -9 |
| c1/preds_seed2.json | info.a.SH_M2[1].cfg | C | 1 | 10 | 9 |
| c1/preds_seed2.json | info.b.M3+plan[4].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed2.json | info.b.M6t[4].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed2.json | info.b.SH_M2[0].cfg | C | 10 | 1 | -9 |
| c1/preds_seed2.json | info.b.SH_M2[1].cfg | C | 10 | 1 | -9 |
| c1/preds_seed2.json | info.a.M1+plan[3].cfg | k | 5 | 10 | 5 |
| c1/preds_seed2.json | info.a.M5-plan[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.a.M5-plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.a.M5[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.a.SH_M4w[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed2.json | info.a.SH_M5-plan[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.a.SH_M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed2.json | info.a.SH_M5-plan[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed2.json | info.b.M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed2.json | info.b.M5-plan[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.b.M5[0].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.b.M5[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | info.b.M5[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed2.json | ... 2006 more | | | | |
| c1/preds_seed3.json | info.a.M5-plan[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.M5-plan[4].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.M5[0].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.M5[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.M5[3].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.SH_M5-plan[2].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.a.SH_M5-plan[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed3.json | info.a.SH_M5-plan[4].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.b.M5-plan[1].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.b.M5[0].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | info.b.SH_M5-plan[0].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed3.json | (top) | seconds | 364.431 | 285.518 | -78.9139 |
| c1/preds_seed3.json | info.a.M4p[4].cfg | d | 10 | 50 | 40 |
| c1/preds_seed3.json | info.b.M4p+plan[1].cfg | d | 50 | 10 | -40 |
| c1/preds_seed3.json | info.b.M4p[1].cfg | d | 50 | 10 | -40 |
| c1/preds_seed3.json | info.b.M4p[0].cfg | d | 20 | 5 | -15 |
| c1/preds_seed3.json | info.b.M4w+plan[1].cfg | d | 20 | 5 | -15 |
| c1/preds_seed3.json | info.b.SH_M4w[2].cfg | d | 20 | 5 | -15 |
| c1/preds_seed3.json | info.a.M1[2].cfg | k | 20 | 10 | -10 |
| c1/preds_seed3.json | info.b.SH_M2[3].cfg | C | 0.01 | 10 | 9.99 |
| c1/preds_seed3.json | info.a.M2[3].cfg | C | 10 | 0.1 | -9.9 |
| c1/preds_seed3.json | info.a.M3[4].cfg | alpha | 0.1 | 10 | 9.9 |
| c1/preds_seed3.json | info.a.M6[4].cfg | alpha | 0.1 | 10 | 9.9 |
| c1/preds_seed3.json | info.a.SH_M2[0].cfg | C | 10 | 1 | -9 |
| c1/preds_seed3.json | info.a.SH_M2[2].cfg | C | 1 | 10 | 9 |
| c1/preds_seed3.json | info.a.SH_M2[4].cfg | C | 1 | 10 | 9 |
| c1/preds_seed3.json | info.a.M4w+plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed3.json | info.a.M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed3.json | info.a.M5[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed3.json | info.a.M5[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed3.json | info.a.M5[3].cfg | d | 10 | 5 | -5 |
| c1/preds_seed3.json | info.a.SH_M5-plan[2].cfg | d | 10 | 5 | -5 |
| c1/preds_seed3.json | info.b.M5[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed3.json | info.b.SH_M5-plan[1].cfg | d | 10 | 5 | -5 |
| c1/preds_seed3.json | info.b.SH_M5-plan[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed3.json | info.b.M0[3] | n_train_fail | 573 | 570 | -3 |
| c1/preds_seed3.json | info.b.M1+plan[3] | n_train_fail | 573 | 570 | -3 |
| c1/preds_seed3.json | info.b.M1[3] | n_train_fail | 573 | 570 | -3 |
| c1/preds_seed3.json | info.b.M2+plan[3] | n_train_fail | 573 | 570 | -3 |
| c1/preds_seed3.json | info.b.M2[3] | n_train_fail | 573 | 570 | -3 |
| c1/preds_seed3.json | ... 2017 more | | | | |
| c1/preds_seed4.json | info.a.M5[0].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed4.json | info.a.M5[1].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed4.json | info.a.M5[3].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed4.json | info.a.SH_M5-plan[0].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed4.json | info.b.M5-plan[0].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed4.json | info.b.M5-plan[4].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed4.json | info.b.M5[2].cfg | iters | 300 | 100 | -200 |
| c1/preds_seed4.json | info.b.M5[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed4.json | info.b.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| c1/preds_seed4.json | (top) | seconds | 354.837 | 252.315 | -102.522 |
| c1/preds_seed4.json | info.b.M4p[0].cfg | d | 20 | 50 | 30 |
| c1/preds_seed4.json | info.a.M4p+plan[4].cfg | d | 20 | 10 | -10 |
| c1/preds_seed4.json | info.b.M1+plan[3].cfg | k | 20 | 10 | -10 |
| c1/preds_seed4.json | info.b.M4p[4].cfg | d | 10 | 20 | 10 |
| c1/preds_seed4.json | info.a.SH_M2[1].cfg | C | 0.01 | 10 | 9.99 |
| c1/preds_seed4.json | info.b.M3+plan[1].cfg | alpha | 0.1 | 10 | 9.9 |
| c1/preds_seed4.json | info.a.M3+plan[2].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed4.json | info.a.M3[1].cfg | alpha | 10 | 1 | -9 |
| c1/preds_seed4.json | info.a.M6[1].cfg | alpha | 10 | 1 | -9 |
| c1/preds_seed4.json | info.a.M6t[2].cfg | alpha | 1 | 10 | 9 |
| c1/preds_seed4.json | info.a.SH_M4w[4].cfg | d | 10 | 2 | -8 |
| c1/preds_seed4.json | info.a.M5[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed4.json | info.a.SH_M5-plan[4].cfg | d | 10 | 5 | -5 |
| c1/preds_seed4.json | info.b.M4p+plan[0].cfg | d | 5 | 10 | 5 |
| c1/preds_seed4.json | info.b.M4w+plan[2].cfg | d | 5 | 10 | 5 |
| c1/preds_seed4.json | info.b.M5-plan[1].cfg | d | 5 | 10 | 5 |
| c1/preds_seed4.json | info.a.M0[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M1+plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M1[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M2+plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M2[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M3+plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M3[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M4p+plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M4p[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M4w+plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M4w[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M5-plan[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M5[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | info.a.M6[4] | n_train_fail | 288 | 290 | 2 |
| c1/preds_seed4.json | ... 1948 more | | | | |
| episodes.csv | key=nom_goal/put_the_cream_cheese_in_the_bowl|seed0|init47 | bench=libero_goal | task=nom_ | T | 98 | 300 | 202 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init44 | bench=libero_goal | task=nom_g | T | 123 | 300 | 177 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init19 | bench=libero_goal | task=nom_g | T | 124 | 300 | 176 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init40 | bench=libero_goal | task=nom_g | T | 127 | 300 | 173 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init1 | bench=libero_goal | task=nom_go | T | 300 | 146 | -154 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init32 | bench=libero_10 | T | 500 | 379 | -121 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init4 | bench=libero_goal | task=nom_go | T | 300 | 184 | -116 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init45 | bench=libero_goal | task=nom_g | T | 192 | 294 | 102 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed4|init36 | bench=libero_10 | T | 414 | 500 | 86 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | bench=libero_10  | T | 500 | 415 | -85 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 343 | 283 | -60 |
| episodes.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | T | 494 | 435 | -59 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | bench=libero_10 | T | 500 | 441 | -59 |
| episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed0|init43 | bench=libero_goal  | T | 183 | 223 | 40 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init30 | bench=libero_10 | T | 434 | 469 | 35 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | bench=libero_10 | T | 450 | 482 | 32 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 363 | 339 | -24 |
| episodes.csv | key=nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate|seed0|init26 | T | 220 | 198 | -22 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init42 | bench=libero_goal | task=nom_g | T | 130 | 150 | 20 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init36 | bench=libero_10 | T | 481 | 500 | 19 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init31 | bench=libero_goal | task=nom_g | T | 148 | 130 | -18 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init17 | bench=libero_goal | task=nom_g | T | 141 | 124 | -17 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init8 | bench=libero_goal | task=nom_go | T | 147 | 131 | -16 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 368 | 353 | -15 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init9 | bench=libero_10  | T | 385 | 372 | -13 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init35 | bench=libero_10 | T | 358 | 370 | 12 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init12 | bench=libero_goal | task=nom_g | T | 138 | 130 | -8 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init36 | be | T | 272 | 266 | -6 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init23 | bench=libero_goal | task=nom_g | T | 133 | 137 | 4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init0 | ben | T | 251 | 247 | -4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init19 | bench=libero_10 | T | 377 | 381 | 4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init49 | bench=libero_10 | T | 445 | 449 | 4 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed0|init26 | bench=libero_goal | task=nom_g | T | 141 | 144 | 3 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 | ben | T | 227 | 230 | 3 |
| episodes.csv | key=nom_goal/open_the_middle_drawer_of_the_cabinet|seed0|init14 | bench=libero_goal | task | T | 127 | 129 | 2 |
| episodes.csv | key=nom_goal/open_the_top_drawer_and_put_the_bowl_inside|seed1|init12 | bench=libero_goal  | T | 186 | 188 | 2 |
| episodes.csv | key=nom_goal/put_the_wine_bottle_on_the_rack|seed1|init49 | bench=libero_goal | task=nom_g | T | 137 | 139 | 2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 | ben | T | 235 | 237 | 2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed3|init41 | be | T | 275 | 273 | -2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init46 | be | T | 226 | 228 | 2 |
| episodes.csv | ... 39 more | | | | |
| feature_checks.json | exact_replicates | hidden_not_identical | 2 | 1 | -1 |
| main/diffs.csv | subset=all | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | diff | -0.0238849 | -0.0103811 | 0.0135038 |
| main/diffs.csv | subset=all | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | lo | -0.0519768 | -0.0384865 | 0.0134903 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p | signal=b-a | hi | 0.00645427 | 0.018622 | 0.0121677 |
| main/diffs.csv | subset=all | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | hi | 0.00967386 | 0.0214454 | 0.0117715 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p | signal=b-a | diff | -0.0193975 | -0.00975452 | 0.00964296 |
| main/diffs.csv | subset=all | comparison=b - a | model=M1 | signal=b-a | lo | 0.00113676 | -0.00578606 | -0.00692282 |
| main/diffs.csv | subset=all | comparison=M5 - M5-plan | model=M5 | signal=a | hi | 0.00647585 | 0.0131211 | 0.00664525 |
| main/diffs.csv | subset=all | comparison=b - a | model=SH_M5-plan | signal=b-a | lo | -0.0326841 | -0.0266049 | 0.00607919 |
| main/diffs.csv | subset=all | comparison=M5 - M5-plan | model=M5 | signal=a | diff | -0.0220569 | -0.0160691 | 0.00598787 |
| main/diffs.csv | subset=all | comparison=b - a | model=M1 | signal=b-a | diff | 0.0313479 | 0.0255218 | -0.00582605 |
| main/diffs.csv | subset=all | comparison=M5 - M5-plan | model=M5 | signal=a | lo | -0.04719 | -0.0413872 | 0.00580281 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p | signal=b-a | lo | -0.04427 | -0.0388025 | 0.0054675 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p+plan | signal=b-a | hi | 0.0243666 | 0.0189722 | -0.00539437 |
| main/diffs.csv | subset=all | comparison=b - a | model=M6t | signal=b-a | hi | 0.0641342 | 0.0692787 | 0.00514448 |
| main/diffs.csv | subset=all | comparison=M1+plan - M1 | model=M1+plan | signal=b | hi | 0.0613663 | 0.0664811 | 0.00511483 |
| main/diffs.csv | subset=all | comparison=b - a | model=M6t | signal=b-a | lo | -0.000376707 | 0.00446136 | 0.00483807 |
| main/diffs.csv | subset=all | comparison=M3+plan - M3 | model=M3+plan | signal=b | lo | -0.00635357 | -0.00152832 | 0.00482525 |
| main/diffs.csv | subset=all | comparison=M3+plan - M3 | model=M3+plan | signal=b | diff | 0.0147554 | 0.0195783 | 0.00482285 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p+plan | signal=b-a | diff | -0.00206912 | -0.00688733 | -0.00481821 |
| main/diffs.csv | subset=all | comparison=b - a | model=M3+plan | signal=b-a | lo | -0.00520279 | -0.000397045 | 0.00480574 |
| main/diffs.csv | subset=all | comparison=M6t - M6 | model=M6t | signal=b | diff | 0.0351562 | 0.039937 | 0.00478081 |
| main/diffs.csv | subset=all | comparison=b - a | model=M2+plan | signal=b-a | hi | 0.0514642 | 0.0467439 | -0.00472033 |
| main/diffs.csv | subset=all | comparison=M1+plan - M1 | model=M1+plan | signal=b | lo | 0.00157384 | 0.00617574 | 0.00460189 |
| main/diffs.csv | subset=all | comparison=b - a | model=M2+plan | signal=b-a | diff | 0.0224232 | 0.0179704 | -0.00445277 |
| main/diffs.csv | subset=all | comparison=b - a | model=M6t | signal=b-a | diff | 0.0342536 | 0.0386922 | 0.00443862 |
| main/diffs.csv | subset=all | comparison=b - a | model=M1 | signal=b-a | hi | 0.0592605 | 0.0548238 | -0.00443668 |
| main/diffs.csv | subset=all | comparison=M6t - M6 | model=M6t | signal=b | lo | 0.00932416 | 0.0137051 | 0.00438093 |
| main/diffs.csv | subset=all | comparison=M3+plan - M3 | model=M3+plan | signal=b | hi | 0.0358708 | 0.0401307 | 0.00425985 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4p+plan | signal=b-a | lo | -0.0349452 | -0.039133 | -0.00418774 |
| main/diffs.csv | subset=all | comparison=b - a | model=M4w+plan | signal=b-a | lo | -0.0137382 | -0.0178536 | -0.00411542 |
| main/diffs.csv | subset=all | comparison=b - a | model=M3+plan | signal=b-a | diff | 0.0290413 | 0.0331154 | 0.00407418 |
| main/diffs.csv | subset=all | comparison=M1+plan - M1 | model=M1+plan | signal=b | diff | 0.0329217 | 0.036966 | 0.00404427 |
| main/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=a | lo | -0.0116345 | -0.00763058 | 0.00400392 |
| main/diffs.csv | subset=all | comparison=M6t - M6 | model=M6t | signal=b | hi | 0.0577924 | 0.0617557 | 0.00396326 |
| main/diffs.csv | subset=all | comparison=b - a | model=M2 | signal=b-a | hi | 0.0588934 | 0.0551056 | -0.00378787 |
| main/diffs.csv | subset=all | comparison=b - a | model=M2 | signal=b-a | diff | 0.0278675 | 0.0241136 | -0.00375392 |
| main/diffs.csv | subset=all | comparison=b - a | model=M2+plan | signal=b-a | lo | -0.0118751 | -0.015494 | -0.00361891 |
| main/diffs.csv | subset=all | comparison=b - a | model=M1+plan | signal=b-a | lo | 0.00426037 | 0.000744233 | -0.00351613 |
| main/diffs.csv | subset=all | comparison=b - a | model=M5-plan | signal=b-a | lo | -0.0397629 | -0.0363673 | 0.00339564 |
| main/diffs.csv | subset=all | comparison=b - a | model=M3 | signal=b-a | diff | 0.0255644 | 0.0221754 | -0.00338903 |
| main/diffs.csv | ... 53 more | | | | |
| main/eval_meta.json | cfg_counts.a|M1+plan | {"k": 10} | 12 | 16 | 4 |
| main/eval_meta.json | cfg_counts.a|M2+plan.{"C": 10 | 0} | 14 | 10 | -4 |
| main/eval_meta.json | cfg_counts.a|M6 | {"k": 10} | 2 | 6 | 4 |
| main/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 1 | 0, "d": 50} | 7 | 3 | -4 |
| main/eval_meta.json | cfg_counts.a|M2+plan.{"C": 1 | 0} | 2 | 5 | 3 |
| main/eval_meta.json | cfg_counts.a|M4p.{"C": 0 | 01, "d": 50} | 1 | 4 | 3 |
| main/eval_meta.json | cfg_counts.a|M4w+plan.{"C": 0 | 1, "d": 20} | 4 | 7 | 3 |
| main/eval_meta.json | cfg_counts.a|M4w+plan.{"C": 1 | 0, "d": 2} | 7 | 4 | -3 |
| main/eval_meta.json | cfg_counts.a|M5 | {"d": 10, "depth": 2, "iters": 300} | 6 | 9 | 3 |
| main/eval_meta.json | cfg_counts.a|M6t | {"k": 10} | 1 | 4 | 3 |
| main/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 0 | 1, "d": 50} | 2 | 5 | 3 |
| main/eval_meta.json | cfg_counts.b|M4p.{"C": 0 | 01, "d": 10} | 3 | 6 | 3 |
| main/eval_meta.json | cfg_counts.b|M4p.{"C": 0 | 1, "d": 10} | 4 | 1 | -3 |
| main/eval_meta.json | cfg_counts.b|M5-plan | {"d": 10, "depth": 3, "iters": 100} | 6 | 3 | -3 |
| main/eval_meta.json | cfg_counts.b|SH_M5-plan | {"d": 5, "depth": 3, "iters": 100} | 5 | 2 | -3 |
| main/eval_meta.json | m6_family_counts.a | M1 | 4 | 7 | 3 |
| main/eval_meta.json | m6_family_counts.a | M3 | 11 | 8 | -3 |
| main/eval_meta.json | reference_same_pairing.all_others | pairs | 26449.4 | 26447.2 | -2.2 |
| main/eval_meta.json | reference_same_pairing.m1 | pairs | 26449.4 | 26447.2 | -2.2 |
| main/eval_meta.json | cfg_counts.a|M1 | {"k": 10} | 15 | 17 | 2 |
| main/eval_meta.json | cfg_counts.a|M1 | {"k": 5} | 3 | 1 | -2 |
| main/eval_meta.json | cfg_counts.a|M1+plan | {"k": 3} | 4 | 2 | -2 |
| main/eval_meta.json | cfg_counts.a|M1+plan | {"k": 5} | 7 | 5 | -2 |
| main/eval_meta.json | cfg_counts.a|M2.{"C": 0 | 1} | 8 | 10 | 2 |
| main/eval_meta.json | cfg_counts.a|M2.{"C": 10 | 0} | 9 | 7 | -2 |
| main/eval_meta.json | cfg_counts.a|M4w+plan.{"C": 0 | 01, "d": 20} | 5 | 3 | -2 |
| main/eval_meta.json | cfg_counts.a|M4w+plan.{"C": 1 | 0, "d": 10} | 1 | 3 | 2 |
| main/eval_meta.json | cfg_counts.a|M5 | {"d": 10, "depth": 3, "iters": 100} | 5 | 3 | -2 |
| main/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 10, "depth": 2, "iters": 300} | 4 | 2 | -2 |
| main/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 10, "depth": 3, "iters": 100} | 2 | 4 | 2 |
| main/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 10, "depth": 3, "iters": 300} | 1 | 3 | 2 |
| main/eval_meta.json | cfg_counts.a|SH_M5-plan | {"d": 5, "depth": 3, "iters": 100} | 3 | 1 | -2 |
| main/eval_meta.json | cfg_counts.b|M1 | {"k": 5} | 5 | 3 | -2 |
| main/eval_meta.json | cfg_counts.b|M3.{"alpha": 1.0, "g": 0 | 3} | 4 | 2 | -2 |
| main/eval_meta.json | cfg_counts.b|M3.{"alpha": 10.0, "g": 0 | 3} | 3 | 5 | 2 |
| main/eval_meta.json | cfg_counts.b|M4p+plan.{"C": 0 | 01, "d": 50} | 6 | 8 | 2 |
| main/eval_meta.json | cfg_counts.b|M5 | {"d": 10, "depth": 2, "iters": 300} | 4 | 2 | -2 |
| main/eval_meta.json | cfg_counts.b|M5-plan | {"d": 10, "depth": 2, "iters": 100} | 3 | 5 | 2 |
| main/eval_meta.json | cfg_counts.b|M5-plan | {"d": 10, "depth": 2, "iters": 300} | 4 | 2 | -2 |
| main/eval_meta.json | cfg_counts.b|M6t.{"alpha": 10.0, "g": 1 | 0} | 4 | 2 | -2 |
| main/eval_meta.json | ... 134 more | | | | |
| main/gate.csv | subset=all | signal=a | model=M1+plan | refused_fail_mean | 141.4 | 163.4 | 22 |
| main/gate.csv | subset=all | signal=b | model=SH_M2 | refused_fail_mean | 191.4 | 171.2 | -20.2 |
| main/gate.csv | subset=all | signal=a | model=M5-plan | refused_fail_mean | 208.6 | 227.2 | 18.6 |
| main/gate.csv | subset=all | signal=b | model=SH_M5-plan #2 | refused_fail_mean | 81 | 99.2 | 18.2 |
| main/gate.csv | subset=all | signal=a | model=M1 | refused_fail_mean | 172 | 190.2 | 18.2 |
| main/gate.csv | subset=all | signal=a | model=M4w+plan | refused_succ_mean | 172.4 | 189.2 | 16.8 |
| main/gate.csv | subset=all | signal=b | model=M2 #2 | refused_fail_mean | 181.6 | 164.8 | -16.8 |
| main/gate.csv | subset=all | signal=b | model=SH_M2 #2 | refused_fail_mean | 95.8 | 79.8 | -16 |
| main/gate.csv | subset=all | signal=a | model=M1 | refused_succ_mean | 105 | 120.8 | 15.8 |
| main/gate.csv | subset=all | signal=a | model=SH_M5-plan #2 | refused_fail_mean | 95 | 110.4 | 15.4 |
| main/gate.csv | subset=all | signal=a | model=M1+plan | refused_succ_mean | 89.8 | 102.8 | 13 |
| main/gate.csv | subset=all | signal=b | model=M3+plan | refused_fail_mean | 278.6 | 266 | -12.6 |
| main/gate.csv | subset=all | signal=a | model=M4w+plan #2 | refused_succ_mean | 82.6 | 95.2 | 12.6 |
| main/gate.csv | subset=all | signal=b | model=SH_M2 | refused_succ_mean | 177 | 164.6 | -12.4 |
| main/gate.csv | subset=all | signal=a | model=SH_M4w | refused_fail_mean | 241.4 | 252.8 | 11.4 |
| main/gate.csv | subset=all | signal=b | model=M6t | refused_fail_mean | 251.8 | 240.4 | -11.4 |
| main/gate.csv | subset=all | signal=b | model=M2 | refused_fail_mean | 275.6 | 264.4 | -11.2 |
| main/gate.csv | subset=all | signal=b | model=M4p | refused_fail_mean | 250 | 261.2 | 11.2 |
| main/gate.csv | subset=all | signal=a | model=SH_M5-plan | refused_succ_mean | 190.6 | 180.2 | -10.4 |
| main/gate.csv | subset=all | signal=a | model=M5-plan #2 | refused_fail_mean | 109.4 | 119.8 | 10.4 |
| main/gate.csv | subset=all | signal=b | model=M4w+plan | refused_fail_mean | 216.6 | 206.6 | -10 |
| main/gate.csv | subset=all | signal=b | model=SH_M5-plan #2 | refused_succ_mean | 69.6 | 79.2 | 9.6 |
| main/gate.csv | subset=all | signal=b | model=M6 #2 | refused_fail_mean | 147.8 | 157 | 9.2 |
| main/gate.csv | subset=all | signal=b | model=M4p+plan | refused_fail_mean | 208.4 | 217.4 | 9 |
| main/gate.csv | subset=all | signal=b | model=M5 #2 | refused_fail_mean | 121.8 | 112.8 | -9 |
| main/gate.csv | subset=all | signal=b | model=M2 #2 | refused_succ_mean | 84.8 | 76 | -8.8 |
| main/gate.csv | subset=all | signal=b | model=M0 #2 | refused_fail_mean | 34.4 | 43 | 8.6 |
| main/gate.csv | subset=all | signal=b | model=M3 | refused_succ_mean | 177.2 | 168.6 | -8.6 |
| main/gate.csv | subset=all | signal=a | model=M3+plan | refused_succ_mean | 172.2 | 180.6 | 8.4 |
| main/gate.csv | subset=all | signal=a | model=M4p #2 | refused_succ_mean | 100.2 | 108.4 | 8.2 |
| main/gate.csv | subset=all | signal=b | model=M2+plan | refused_fail_mean | 260 | 251.8 | -8.2 |
| main/gate.csv | subset=all | signal=b | model=M6 | refused_succ_mean | 183.2 | 175.2 | -8 |
| main/gate.csv | subset=all | signal=a | model=M6 #2 | refused_fail_mean | 126.2 | 118.6 | -7.6 |
| main/gate.csv | subset=all | signal=b | model=SH_M5-plan | refused_fail_mean | 187.4 | 179.8 | -7.6 |
| main/gate.csv | subset=all | signal=a | model=M2 | refused_fail_mean | 223.6 | 230.8 | 7.2 |
| main/gate.csv | subset=all | signal=b | model=SH_M2 #2 | refused_succ_mean | 71.4 | 64.4 | -7 |
| main/gate.csv | subset=all | signal=b | model=SH_M4w | refused_fail_mean | 194.4 | 187.4 | -7 |
| main/gate.csv | subset=all | signal=a | model=M4w | refused_fail_mean | 241.4 | 247.8 | 6.4 |
| main/gate.csv | subset=all | signal=a | model=M5 #2 | refused_fail_mean | 113 | 119.4 | 6.4 |
| main/gate.csv | subset=all | signal=a | model=M5 | refused_fail_mean | 200.6 | 207 | 6.4 |
| main/gate.csv | ... 706 more | | | | |
| main/metrics.csv | subset=all | signal=a | model=M0 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M0 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M1 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M1 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M1+plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M1+plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M2 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M2 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M2+plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M2+plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M3 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M3 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M3+plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M3+plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4p | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4p | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4p+plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4p+plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4w | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4w | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4w+plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M4w+plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M5 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M5 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M5-plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M5-plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M6 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M6 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M6t | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=M6t | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M2 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M2 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M4w | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M4w | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M5-plan | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=a | model=SH_M5-plan | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=b | model=M0 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=b | model=M0 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=b | model=M1 | ge2_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | subset=all | signal=b | model=M1 | n_pairs | 26449.4 | 26447.2 | -2.2 |
| main/metrics.csv | ... 501 more | | | | |
| main/per_task.csv | signal=a | model=M0 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M1 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M1+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M2 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M2+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M3 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M3+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M4p | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M4p+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M4w | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M4w+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M5 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M5-plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M6 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M6t | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=SH_M2 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | be | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=SH_M4w | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | b | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=SH_M5-plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M0 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M1 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M1+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M2 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M2+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M3 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M3+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M4p | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M4p+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M4w | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M4w+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M5 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M5-plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M6 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=M6t | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | benc | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=SH_M2 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | be | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=SH_M4w | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | b | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=b | model=SH_M5-plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_pairs | 3021.6 | 3019.4 | -2.2 |
| main/per_task.csv | signal=a | model=M0 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_fail | 136 | 135 | -1 |
| main/per_task.csv | signal=a | model=M1 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_fail | 136 | 135 | -1 |
| main/per_task.csv | signal=a | model=M1+plan | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove |  | n_fail | 136 | 135 | -1 |
| main/per_task.csv | signal=a | model=M2 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | bench | n_fail | 136 | 135 | -1 |
| main/per_task.csv | ... 1307 more | | | | |
| main/preds_seed0.json | info.a.M5-plan[0].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.a.M5[0].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.a.SH_M5-plan[0].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.a.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed0.json | info.b.M5[1].cfg | iters | 100 | 300 | 200 |
| main/preds_seed0.json | info.b.M5[3].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.b.M5[4].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.b.SH_M5-plan[1].cfg | iters | 300 | 100 | -200 |
| main/preds_seed0.json | info.b.SH_M5-plan[2].cfg | iters | 100 | 300 | 200 |
| main/preds_seed0.json | (top) | seconds | 174.612 | 131.594 | -43.0178 |
| main/preds_seed0.json | info.b.M4p[3].cfg | d | 50 | 10 | -40 |
| main/preds_seed0.json | info.a.M4p+plan[4].cfg | d | 20 | 50 | 30 |
| main/preds_seed0.json | info.b.M4p+plan[1].cfg | d | 20 | 50 | 30 |
| main/preds_seed0.json | info.a.M4p[4].cfg | d | 20 | 10 | -10 |
| main/preds_seed0.json | info.b.SH_M2[1].cfg | C | 0.01 | 10 | 9.99 |
| main/preds_seed0.json | info.a.M2[1].cfg | C | 10 | 0.1 | -9.9 |
| main/preds_seed0.json | info.a.M2+plan[2].cfg | C | 10 | 1 | -9 |
| main/preds_seed0.json | info.a.M6t[2].cfg | C | 10 | 1 | -9 |
| main/preds_seed0.json | info.a.M1+plan[1].cfg | k | 5 | 10 | 5 |
| main/preds_seed0.json | info.a.M1+plan[4].cfg | k | 5 | 10 | 5 |
| main/preds_seed0.json | info.a.M6t[4].cfg | k | 5 | 10 | 5 |
| main/preds_seed0.json | info.b.M5[1].cfg | d | 10 | 5 | -5 |
| main/preds_seed0.json | info.b.SH_M5-plan[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed0.json | info.b.M0[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M1+plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M1[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M2+plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M2[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M3+plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M3[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M4p+plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M4p[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M4w+plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M4w[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M5-plan[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M5[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M6[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.M6t[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.SH_M2[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | info.b.SH_M4w[4] | n_train_fail | 698 | 695 | -3 |
| main/preds_seed0.json | ... 1710 more | | | | |
| main/preds_seed1.json | info.a.M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed1.json | info.a.SH_M5-plan[1].cfg | iters | 300 | 100 | -200 |
| main/preds_seed1.json | info.a.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed1.json | info.b.M5-plan[1].cfg | iters | 300 | 100 | -200 |
| main/preds_seed1.json | info.b.M5-plan[3].cfg | iters | 300 | 100 | -200 |
| main/preds_seed1.json | info.b.M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed1.json | info.b.M5[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed1.json | (top) | seconds | 244.924 | 111.534 | -133.39 |
| main/preds_seed1.json | info.a.M4p+plan[4].cfg | d | 10 | 50 | 40 |
| main/preds_seed1.json | info.a.M4p[4].cfg | d | 20 | 50 | 30 |
| main/preds_seed1.json | info.a.M4w+plan[1].cfg | d | 2 | 20 | 18 |
| main/preds_seed1.json | info.a.SH_M4w[3].cfg | d | 20 | 2 | -18 |
| main/preds_seed1.json | info.b.SH_M4w[3].cfg | d | 10 | 20 | 10 |
| main/preds_seed1.json | info.b.M2[1].cfg | C | 0.1 | 10 | 9.9 |
| main/preds_seed1.json | info.a.M2+plan[1].cfg | C | 10 | 1 | -9 |
| main/preds_seed1.json | info.a.M2[4].cfg | C | 10 | 1 | -9 |
| main/preds_seed1.json | info.b.M3[1].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed1.json | info.b.M6[1].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed1.json | info.a.M4w+plan[4].cfg | d | 2 | 10 | 8 |
| main/preds_seed1.json | info.b.M4w+plan[2].cfg | d | 10 | 2 | -8 |
| main/preds_seed1.json | info.a.M1+plan[3].cfg | k | 5 | 10 | 5 |
| main/preds_seed1.json | info.a.M1[1].cfg | k | 5 | 10 | 5 |
| main/preds_seed1.json | info.a.M5-plan[1].cfg | d | 10 | 5 | -5 |
| main/preds_seed1.json | info.b.M5[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed1.json | info.b.M5[4].cfg | d | 10 | 5 | -5 |
| main/preds_seed1.json | info.b.SH_M5-plan[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed1.json | info.a.M4w+plan[2].cfg | d | 5 | 2 | -3 |
| main/preds_seed1.json | info.b.M0[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M1+plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M1[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M1[4].cfg | k | 5 | 3 | -2 |
| main/preds_seed1.json | info.b.M2+plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M2[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M3+plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M3[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M4p+plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M4p[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M4w+plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M4w[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | info.b.M5-plan[0] | n_train_fail | 726 | 724 | -2 |
| main/preds_seed1.json | ... 1788 more | | | | |
| main/preds_seed2.json | info.a.M5[0].cfg | iters | 100 | 300 | 200 |
| main/preds_seed2.json | info.a.M5[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed2.json | info.a.M6[0].cfg | iters | 100 | 300 | 200 |
| main/preds_seed2.json | info.a.SH_M5-plan[3].cfg | iters | 300 | 100 | -200 |
| main/preds_seed2.json | info.b.M5-plan[1].cfg | iters | 300 | 100 | -200 |
| main/preds_seed2.json | info.b.SH_M5-plan[0].cfg | iters | 300 | 100 | -200 |
| main/preds_seed2.json | info.b.SH_M5-plan[1].cfg | iters | 100 | 300 | 200 |
| main/preds_seed2.json | info.b.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed2.json | (top) | seconds | 179.596 | 112.062 | -67.5338 |
| main/preds_seed2.json | info.a.M4p+plan[4].cfg | d | 50 | 10 | -40 |
| main/preds_seed2.json | info.a.M4w+plan[0].cfg | d | 2 | 20 | 18 |
| main/preds_seed2.json | info.a.M2+plan[4].cfg | C | 10 | 0.1 | -9.9 |
| main/preds_seed2.json | info.a.M3+plan[2].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed2.json | info.a.M3+plan[3].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed2.json | info.a.M6t[3].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed2.json | info.b.M3[3].cfg | alpha | 10 | 1 | -9 |
| main/preds_seed2.json | info.b.M6[3].cfg | alpha | 10 | 1 | -9 |
| main/preds_seed2.json | info.a.M1[2].cfg | k | 5 | 10 | 5 |
| main/preds_seed2.json | info.a.M6[2].cfg | k | 5 | 10 | 5 |
| main/preds_seed2.json | info.a.SH_M5-plan[3].cfg | d | 5 | 10 | 5 |
| main/preds_seed2.json | info.b.M5-plan[4].cfg | d | 10 | 5 | -5 |
| main/preds_seed2.json | info.b.M5[3].cfg | d | 5 | 10 | 5 |
| main/preds_seed2.json | info.b.M0[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M1+plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M1[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M2+plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M2[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M3+plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M3[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M4p+plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M4p[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M4w+plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M4w[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M5-plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M5[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M6[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.M6t[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.SH_M2[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.SH_M4w[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | info.b.SH_M5-plan[4] | n_train_fail | 739 | 736 | -3 |
| main/preds_seed2.json | ... 1744 more | | | | |
| main/preds_seed3.json | info.b.M5-plan[1].cfg | iters | 100 | 300 | 200 |
| main/preds_seed3.json | (top) | seconds | 257.406 | 180.318 | -77.0871 |
| main/preds_seed3.json | info.a.M4p+plan[0].cfg | d | 50 | 10 | -40 |
| main/preds_seed3.json | info.a.M4p+plan[4].cfg | d | 10 | 50 | 40 |
| main/preds_seed3.json | info.a.SH_M4w[4].cfg | d | 2 | 20 | 18 |
| main/preds_seed3.json | info.b.M3[1].cfg | alpha | 0.1 | 10 | 9.9 |
| main/preds_seed3.json | info.b.M6[1].cfg | alpha | 0.1 | 10 | 9.9 |
| main/preds_seed3.json | info.a.M2+plan[4].cfg | C | 10 | 1 | -9 |
| main/preds_seed3.json | info.a.M4p[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed3.json | info.a.SH_M5-plan[0].cfg | d | 5 | 10 | 5 |
| main/preds_seed3.json | info.b.M1[1].cfg | k | 5 | 10 | 5 |
| main/preds_seed3.json | info.b.M4p+plan[4].cfg | d | 10 | 5 | -5 |
| main/preds_seed3.json | info.b.M5-plan[1].cfg | d | 10 | 5 | -5 |
| main/preds_seed3.json | info.b.SH_M5-plan[3].cfg | d | 10 | 5 | -5 |
| main/preds_seed3.json | info.b.M0[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M1+plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M1[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M2+plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M2[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M3+plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M3[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M4p+plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M4p[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M4w+plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M4w[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M5-plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M5[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M6[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.M6t[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.SH_M2[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.SH_M4w[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.b.SH_M5-plan[1] | n_train_fail | 683 | 680 | -3 |
| main/preds_seed3.json | info.a.M3+plan[1].cfg | g | 3 | 1 | -2 |
| main/preds_seed3.json | info.b.M3+plan[3].cfg | g | 1 | 3 | 2 |
| main/preds_seed3.json | info.b.M6t[3].cfg | g | 1 | 3 | 2 |
| main/preds_seed3.json | info.a.M0[0] | n_train_fail | 121 | 120 | -1 |
| main/preds_seed3.json | info.a.M0[1] | n_train_fail | 111 | 110 | -1 |
| main/preds_seed3.json | info.a.M0[3] | n_train_fail | 111 | 110 | -1 |
| main/preds_seed3.json | info.a.M0[4] | n_train_fail | 123 | 122 | -1 |
| main/preds_seed3.json | info.a.M1+plan[0] | n_train_fail | 121 | 120 | -1 |
| main/preds_seed3.json | ... 1731 more | | | | |
| main/preds_seed4.json | info.a.M5[3].cfg | iters | 100 | 300 | 200 |
| main/preds_seed4.json | info.a.M5[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed4.json | info.a.SH_M5-plan[3].cfg | iters | 100 | 300 | 200 |
| main/preds_seed4.json | info.a.SH_M5-plan[4].cfg | iters | 300 | 100 | -200 |
| main/preds_seed4.json | info.b.M5-plan[0].cfg | iters | 300 | 100 | -200 |
| main/preds_seed4.json | info.b.M5-plan[3].cfg | iters | 100 | 300 | 200 |
| main/preds_seed4.json | info.b.SH_M5-plan[4].cfg | iters | 100 | 300 | 200 |
| main/preds_seed4.json | (top) | seconds | 198.687 | 116.819 | -81.8684 |
| main/preds_seed4.json | info.a.M4p[3].cfg | d | 10 | 50 | 40 |
| main/preds_seed4.json | info.b.M4p[0].cfg | d | 10 | 50 | 40 |
| main/preds_seed4.json | info.a.M4w+plan[0].cfg | d | 5 | 20 | 15 |
| main/preds_seed4.json | info.a.M4w+plan[1].cfg | d | 20 | 10 | -10 |
| main/preds_seed4.json | info.b.M4w[3].cfg | d | 20 | 10 | -10 |
| main/preds_seed4.json | info.b.SH_M4w[0].cfg | d | 20 | 10 | -10 |
| main/preds_seed4.json | info.b.M3[0].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed4.json | info.b.M6[0].cfg | alpha | 1 | 10 | 9 |
| main/preds_seed4.json | info.a.M1+plan[1].cfg | k | 3 | 10 | 7 |
| main/preds_seed4.json | info.a.M5-plan[0].cfg | d | 10 | 5 | -5 |
| main/preds_seed4.json | info.a.M5-plan[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed4.json | info.a.SH_M5-plan[1].cfg | d | 5 | 10 | 5 |
| main/preds_seed4.json | info.b.M5-plan[4].cfg | d | 10 | 5 | -5 |
| main/preds_seed4.json | info.b.SH_M5-plan[2].cfg | d | 10 | 5 | -5 |
| main/preds_seed4.json | info.b.M0[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M1+plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M1[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M2+plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M2[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M3+plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M3[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M4p+plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M4p[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M4w+plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M4w[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M5-plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M5[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M6[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.M6t[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.SH_M2[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.SH_M4w[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | info.b.SH_M5-plan[1] | n_train_fail | 730 | 727 | -3 |
| main/preds_seed4.json | ... 1710 more | | | | |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #6 | configuration x count (main) #3 | 100 | 300 | 200 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #6 | configuration x count (main) #7 | 300 | 100 | -200 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #5 | configuration x count (main) #14 | 5 | 50 | 45 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #5 | configuration x count (main) #20 | 50 | 5 | -45 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #20 | 50 | 10 | -40 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #5 | configuration x count (main) #17 | 20 | 50 | 30 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #5 | configuration x count (main) #23 | 50 | 20 | -30 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #17 | 20 | 50 | 30 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a | configuration x count (main) #5 | 5 | 20 | 15 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a | configuration x count (main) #7 | 20 | 5 | -15 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #11 | 5 | 20 | 15 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #2 | configuration x count (main) #1 | 10 | 0.1 | -9.9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #2 | configuration x count (main) #3 | 0.1 | 10 | 9.9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #13 | 10 | 0.1 | -9.9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #16 | 0.1 | 10 | 9.9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #2 | configuration x count (main) #5 | 1 | 10 | 9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #2 | configuration x count (main) #7 | 10 | 1 | -9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #10 | 10 | 1 | -9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #7 | 1 | 10 | 9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #4 | configuration x count (main) #11 | 5 | 10 | 5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #4 | configuration x count (main) #14 | 5 | 10 | 5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #4 | configuration x count (main) #23 | 10 | 5 | -5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #4 | configuration x count (main) #8 | 10 | 5 | -5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #23 | 10 | 5 | -5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #26 | 5 | 10 | 5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #5 | configuration x count (main) #5 | 10 | 5 | -5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #6 | configuration x count (main) #13 | 10 | 5 | -5 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #6 | configuration x count (main) #21 | 5 | 10 | 5 |
| summary.md | 4. Secondary: campaign 1, all 40 tasks (two seeds) / table 2 / M4p | a: gate 10 % succ. refused / fail time # | 44.9 | 40 | -4.9 |
| summary.md | 4. Secondary: campaign 1, all 40 tasks (two seeds) / table 2 / M4p+plan | a: gate 10 % succ. refused / fail time # | 34.6 | 38.9 | 4.3 |
| summary.md | 3. Per task (LIBERO-10), M6 (inner-CV selected; no test-set choice) and the repl / table 1 | M6 a AUROC [init] #3 | 50.5 | 46.4 | -4.1 |
| summary.md | 3. Per task (LIBERO-10), M6 (inner-CV selected; no test-set choice) and the repl / table 1 | M6 b AUROC [init] #3 | 78.3 | 74.4 | -3.9 |
| summary.md | 3. Per task (LIBERO-10), M6 (inner-CV selected; no test-set choice) and the repl / table 1 | M6 a AUROC [init] #3 | 74.2 | 78.1 | 3.9 |
| summary.md | 4. Secondary: campaign 1, all 40 tasks (two seeds) / table 1 / M4p | a: gate 10 % succ. refused / fail time # | 37.6 | 34.1 | -3.5 |
| summary.md | 4. Secondary: campaign 1, all 40 tasks (two seeds) / table 2 / M4p | b: gate 10 % succ. refused / fail time # | 56.6 | 59.6 | 3 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / a #6 | configuration x count (main) #4 | 6 | 9 | 3 |
| summary.md | 4. Secondary: campaign 1, all 40 tasks (two seeds) / table 2 / M1+plan | a: gate 10 % succ. refused / fail time # | 52 | 54.9 | 2.9 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #14 | 3 | 0.3 | -2.7 |
| summary.md | 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds) / table 1 / b #3 | configuration x count (main) #20 | 0.3 | 3 | 2.7 |
| summary.md | 2. Decision value (LIBERO-10): start gate 'refuse if predicted risk >= threshold / table 1 | 10 %: fail time avoided [init] #3 | 18.9 | 21.5 | 2.6 |
| summary.md | ... 1652 more | | | | |

Interval statements that changed: 4387; 289 of them are differences (the zero test applies to these only, --zero-diff-only); **14 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| c1/diffs.csv | subset=all | comparison=M1+plan - M1 | model=M1+plan | signal=a | (interval) | [0.0016112097404319902, 0.04179207857762189] | [-0.0017616921496210857, 0.040658910966322605] | excludes 0 | **includes 0** |
| c1/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | (interval) | [-0.004701929257094761, 0.054724919226366] | [0.009160279292103854, 0.07058409588405123] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=all | comparison=b - a | model=M1 | signal=b-a | (interval) | [-0.03580404818524542, 0.003191088120221309] | [-0.041004706649538175, -0.0004706387216971334] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M1+plan - M1 | model=M1+plan | signal=a | (interval) | [0.0004073963846177893, 0.06518857107259099] | [-0.003541343807732422, 0.06536984818107018] | excludes 0 | **includes 0** |
| c1/diffs.csv | subset=exact_twin_tasks | comparison=M6t - M6 | model=M6t | signal=a | (interval) | [-0.0001376174432431041, 0.06691171364076053] | [0.00019335833939566628, 0.06692552108632674] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=libero_10 | comparison=M3+plan - M3 | model=M3+plan | signal=a | (interval) | [-0.0023762019656300704, 0.06118573043408094] | [0.0031600476099580364, 0.06565426388079003] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=libero_10 | comparison=M3+plan - M3 | model=M3+plan | signal=b | (interval) | [-0.004889145716704132, 0.05666307374600688] | [0.005684263514132277, 0.06505579502067155] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=libero_10 | comparison=M6t - M6 | model=M6t | signal=a | (interval) | [-0.003113320665297245, 0.058652998331996525] | [0.004835284319192993, 0.06382556953080303] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=libero_spatial | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | (interval) | [0.0008375992707061836, 0.1238491822486288] | [-0.01394289600822043, 0.11619452047799327] | excludes 0 | **includes 0** |
| c1/diffs.csv | subset=libero_spatial | comparison=M4w+plan - M4w | model=M4w+plan | signal=b | (interval) | [-0.006940575442001039, 0.12117829529636638] | [0.005425174679298809, 0.1330488498419821] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=shifted_tasks | comparison=M2+plan - M2 | model=M2+plan | signal=b | (interval) | [0.00019419912791436298, 0.045237341690574404] | [-0.003734894472660874, 0.04554558788474515] | excludes 0 | **includes 0** |
| c1/diffs.csv | subset=shifted_tasks | comparison=M6t - M6 | model=M6t | signal=a | (interval) | [-0.00456734373558868, 0.044356268983663065] | [0.0006033747496636157, 0.05014668483505911] | includes 0 | **excludes 0** |
| main/diffs.csv | subset=all | comparison=b - a | model=M1 | signal=b-a | (interval) | [0.0011367611414435045, 0.05926048665294212] | [-0.005786058576301034, 0.05482380336199121] | excludes 0 | **includes 0** |
| main/diffs.csv | subset=all | comparison=b - a | model=M6t | signal=b-a | (interval) | [-0.00037670675229561055, 0.064134172850626] | [0.0044613633410583, 0.06927865312151787] | includes 0 | **excludes 0** |
| c1/diffs.csv | subset=all | comparison=M1+plan - M1 | model=M1+plan | signal=b | (interval) | [0.01800566825624687, 0.06340828627749624] | [0.02138749246587197, 0.066050874688158] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M2+plan - M2 | model=M2+plan | signal=a | (interval) | [0.005648723052974094, 0.04326948313074241] | [0.0041176435793012665, 0.0416864430478452] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M2+plan - M2 | model=M2+plan | signal=b | (interval) | [-0.0019785895191688496, 0.03447864544656776] | [-0.0035847310266015676, 0.034372730868334] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=M3+plan - M3 | model=M3+plan | signal=a | (interval) | [0.005160835442562806, 0.046158872130778156] | [0.008144544442336522, 0.04752448859820083] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M3+plan - M3 | model=M3+plan | signal=b | (interval) | [0.006132326158921695, 0.04580908487998554] | [0.01005001794023245, 0.04926555111087884] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M4p+plan - M4p | model=M4p+plan | signal=a | (interval) | [0.0039113601843615235, 0.05470905685510401] | [0.0009783883288474878, 0.05507327629902495] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M4p+plan - M4p | model=M4p+plan | signal=b | (interval) | [-0.002790036128556933, 0.05620253839323771] | [-0.006598749811996462, 0.05303360544329441] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=M4w+plan - M4w | model=M4w+plan | signal=a | (interval) | [-0.0030548962510246686, 0.053370395576555124] | [-0.001700684220249604, 0.0568543589804352] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=M5 - M5-plan | model=M5 | signal=a | (interval) | [-0.0020442408305158394, 0.04589108395899248] | [-0.0065006427551953655, 0.04410906689017524] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=M5 - M5-plan | model=M5 | signal=b | (interval) | [-0.0036155939168754313, 0.04092427853397631] | [-0.004576973744972806, 0.042748683975409985] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=M6t - M6 | model=M6t | signal=a | (interval) | [0.005235786615319313, 0.045033783232928976] | [0.00901750940666365, 0.048819637123693777] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=M6t - M6 | model=M6t | signal=b | (interval) | [0.001263548496227149, 0.038990823313747223] | [0.0040539477997075385, 0.0411450443531219] | excludes 0 | excludes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M1+plan | signal=b-a | (interval) | [-0.015535805333728506, 0.020264408458773787] | [-0.014710784202905258, 0.020370058370547218] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M2 | signal=b-a | (interval) | [-0.019405933507292805, 0.019140594816139205] | [-0.020708582914016324, 0.01720882158598818] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M2+plan | signal=b-a | (interval) | [-0.02707491118738923, 0.012030666451525836] | [-0.02661737502794413, 0.010965282560905117] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M3 | signal=b-a | (interval) | [-0.0170089552054152, 0.018600640066859294] | [-0.014285100029309078, 0.020476575992440457] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M3+plan | signal=b-a | (interval) | [-0.01687114350576253, 0.020793253254362175] | [-0.014356712308189981, 0.022459863627598723] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M4p | signal=b-a | (interval) | [-0.02238909489174964, 0.02783077426762326] | [-0.019533499683431214, 0.03713814955310119] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M4p+plan | signal=b-a | (interval) | [-0.017305595473103074, 0.018455372602370786] | [-0.016017219503058212, 0.02218455993428724] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M4w | signal=b-a | (interval) | [-0.019677662390241196, 0.017453488804948375] | [-0.023145408038180115, 0.013499732323494575] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M4w+plan | signal=b-a | (interval) | [-0.020698527174163452, 0.01984062483907396] | [-0.013113848692225583, 0.02855565355170692] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M5 | signal=b-a | (interval) | [-0.024961690155212216, 0.01303766245718256] | [-0.025255388666216995, 0.015734045574470716] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M5-plan | signal=b-a | (interval) | [-0.024605479005925215, 0.017985054065244158] | [-0.02524397672399596, 0.015876699002460245] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M6 | signal=b-a | (interval) | [-0.022232350140596508, 0.015262784752272822] | [-0.018088733410975374, 0.02134147111349601] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=M6t | signal=b-a | (interval) | [-0.026901141992954958, 0.011147514535034594] | [-0.022508810878347864, 0.016054016644488838] | includes 0 | includes 0 |
| c1/diffs.csv | subset=all | comparison=b - a | model=SH_M2 | signal=b-a | (interval) | [-0.030152162863427784, 0.02149779699911737] | [-0.03187234869057441, 0.019086071124051054] | includes 0 | includes 0 |

## `<AUDIT_ROOT>/results/pre_curve` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/pre_curve`

Directory summary: 5 files on both sides, 2312 numeric cells compared, 1217 different in 4 files, largest absolute difference 15; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| summary.md | 2184 | 1110 | 15 | 3 / 12 |
| repro_check.csv | 80 | 64 | 2.2 | 0 / 0 |
| equal_budget_diffs.csv | 36 | 36 | 0.385717 | 0 / 0 |
| points.csv | 12 | 7 | 2.2 | 708 / 708 |
| draws.csv | 0 | 0 | 0 | 312 / 312 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| equal_budget_diffs.csv | model=M1 | comparison=8x5 - 40x1 | lo | -3.47864 | -3.86435 | -0.385717 |
| equal_budget_diffs.csv | model=M1 | comparison=8x5 - 40x1 | diff | -1.38536 | -1.74091 | -0.355553 |
| equal_budget_diffs.csv | model=M1 | comparison=8x5 - 40x1 | hi | 0.83892 | 0.485623 | -0.353297 |
| equal_budget_diffs.csv | model=M2 | comparison=10x4 - 40x1 | lo | -4.85977 | -4.5788 | 0.280977 |
| equal_budget_diffs.csv | model=M3 | comparison=10x4 - 40x1 | lo | -4.26315 | -4.48168 | -0.218525 |
| equal_budget_diffs.csv | model=M2 | comparison=10x4 - 40x1 | hi | -0.125406 | 0.0760482 | 0.201455 |
| equal_budget_diffs.csv | model=M2 | comparison=10x4 - 40x1 | diff | -2.56799 | -2.37644 | 0.191547 |
| equal_budget_diffs.csv | model=M3 | comparison=10x4 - 40x1 | hi | -0.182902 | -0.336022 | -0.15312 |
| equal_budget_diffs.csv | model=M3 | comparison=20x2 - 40x1 | hi | 0.149397 | 0.301611 | 0.152214 |
| equal_budget_diffs.csv | model=M3 | comparison=10x4 - 40x1 | diff | -2.311 | -2.45773 | -0.146733 |
| equal_budget_diffs.csv | model=M1 | comparison=20x2 - 40x1 | hi | 1.49917 | 1.35663 | -0.142544 |
| equal_budget_diffs.csv | model=M3 | comparison=8x5 - 40x1 | lo | -5.12112 | -5.25286 | -0.131735 |
| equal_budget_diffs.csv | model=M1 | comparison=20x2 - 40x1 | diff | -0.0867696 | -0.205462 | -0.118693 |
| equal_budget_diffs.csv | model=M1 | comparison=20x2 - 40x1 | lo | -1.73217 | -1.85045 | -0.118288 |
| equal_budget_diffs.csv | model=M3+plan | comparison=8x5 - 40x1 | lo | -5.84199 | -5.72854 | 0.113455 |
| equal_budget_diffs.csv | model=M1 | comparison=10x4 - 40x1 | diff | -0.367447 | -0.471011 | -0.103564 |
| equal_budget_diffs.csv | model=M3+plan | comparison=10x4 - 40x1 | diff | -3.1652 | -3.06256 | 0.102643 |
| equal_budget_diffs.csv | model=M1 | comparison=10x4 - 40x1 | hi | 1.63732 | 1.54041 | -0.0969069 |
| equal_budget_diffs.csv | model=M3+plan | comparison=10x4 - 40x1 | lo | -5.1382 | -5.05155 | 0.086648 |
| equal_budget_diffs.csv | model=M3 | comparison=20x2 - 40x1 | diff | -1.33108 | -1.25166 | 0.079418 |
| equal_budget_diffs.csv | model=M3+plan | comparison=20x2 - 40x1 | lo | -2.92147 | -2.98814 | -0.0666696 |
| equal_budget_diffs.csv | model=M2 | comparison=20x2 - 40x1 | lo | -3.04485 | -2.97835 | 0.0664976 |
| equal_budget_diffs.csv | model=M3+plan | comparison=10x4 - 40x1 | hi | -0.972405 | -0.911189 | 0.0612165 |
| equal_budget_diffs.csv | model=M1 | comparison=10x4 - 40x1 | lo | -2.4228 | -2.48347 | -0.0606772 |
| equal_budget_diffs.csv | model=M3+plan | comparison=8x5 - 40x1 | diff | -3.81343 | -3.76197 | 0.0514619 |
| equal_budget_diffs.csv | model=M3 | comparison=8x5 - 40x1 | hi | -0.495919 | -0.544391 | -0.0484722 |
| equal_budget_diffs.csv | model=M3+plan | comparison=20x2 - 40x1 | hi | -0.00125985 | -0.0464994 | -0.0452396 |
| equal_budget_diffs.csv | model=M2 | comparison=8x5 - 40x1 | lo | -5.64931 | -5.60445 | 0.0448615 |
| equal_budget_diffs.csv | model=M3+plan | comparison=8x5 - 40x1 | hi | -1.47859 | -1.43789 | 0.040698 |
| equal_budget_diffs.csv | model=M2 | comparison=20x2 - 40x1 | diff | -1.36744 | -1.33667 | 0.030768 |
| equal_budget_diffs.csv | model=M2 | comparison=8x5 - 40x1 | diff | -3.34165 | -3.31737 | 0.0242738 |
| equal_budget_diffs.csv | model=M3 | comparison=8x5 - 40x1 | diff | -3.01568 | -3.03949 | -0.0238118 |
| equal_budget_diffs.csv | model=M2 | comparison=20x2 - 40x1 | hi | 0.438738 | 0.458017 | 0.0192784 |
| equal_budget_diffs.csv | model=M2 | comparison=8x5 - 40x1 | hi | -0.676574 | -0.683171 | -0.00659696 |
| equal_budget_diffs.csv | model=M3+plan | comparison=20x2 - 40x1 | diff | -1.5382 | -1.53339 | 0.00480751 |
| equal_budget_diffs.csv | model=M3 | comparison=20x2 - 40x1 | lo | -2.72387 | -2.72186 | 0.00200822 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | n_pairs | 26449.4 | 26447.2 | -2.2 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | init_hi | 53.1253 | 52.9576 | -0.167661 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | task_hi | 54.3799 | 54.2335 | -0.146319 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | init_lo | 50.3905 | 50.2494 | -0.141065 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | auroc | 51.8208 | 51.6808 | -0.140004 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | task_lo | 49.1904 | 49.0523 | -0.138071 |
| points.csv | curve=N | x=5 | model=M1 | cfg_counts={"{\"k\": 3}": 75} | sd_draws | 0.923231 | 0.957383 | 0.0341524 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M3+plan | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M3+plan | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M1 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M1 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M2 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M2 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3 | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3 | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | curve_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | pipeline_pairs | 26449.4 | 26447.2 | -2.2 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | curve_init_lo | 52.3697 | 51.8022 | -0.567497 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | pipeline_init_lo | 52.3697 | 51.8022 | -0.567497 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | curve_auroc | 56.2862 | 55.7708 | -0.51543 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | pipeline_auroc | 56.2862 | 55.7708 | -0.51543 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | curve_auroc | 59.2093 | 58.7247 | -0.484682 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | pipeline_auroc | 59.2093 | 58.7247 | -0.484682 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | curve_init_lo | 53.8025 | 53.3382 | -0.464266 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | pipeline_init_lo | 53.8025 | 53.3382 | -0.464266 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | curve_init_hi | 62.8054 | 62.3427 | -0.462746 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | pipeline_init_hi | 62.8054 | 62.3427 | -0.462746 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | curve_auroc | 58.7481 | 58.2979 | -0.450136 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | pipeline_auroc | 58.7481 | 58.2979 | -0.450136 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | curve_init_lo | 54.4056 | 53.9563 | -0.449301 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | pipeline_init_lo | 54.4056 | 53.9563 | -0.449301 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | curve_init_lo | 54.622 | 54.1921 | -0.429885 |
| repro_check.csv | point=N=40 | signal=b | model=M3 | pipeline_init_lo | 54.622 | 54.1921 | -0.429885 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | curve_init_hi | 61.3416 | 60.9202 | -0.421376 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | pipeline_init_hi | 61.3416 | 60.9202 | -0.421376 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | curve_init_hi | 62.2426 | 61.8302 | -0.412393 |
| repro_check.csv | point=N=40 | signal=b | model=M2 | pipeline_init_hi | 62.2426 | 61.8302 | -0.412393 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | curve_init_hi | 59.7482 | 59.3366 | -0.411618 |
| repro_check.csv | point=N=40 | signal=b | model=M1 | pipeline_init_hi | 59.7482 | 59.3366 | -0.411618 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | curve_auroc | 57.7808 | 57.3709 | -0.409816 |
| repro_check.csv | point=R=seed0 | signal=a | model=M3+plan | pipeline_auroc | 57.7808 | 57.3709 | -0.409816 |
| repro_check.csv | ... 24 more | | | | |
| summary.md | 4. Details (every point) / table 2 / - | chosen configs (count over fold seeds x  | 5 | 20 | 15 |
| summary.md | 4. Details (every point) / table 2 / - | chosen configs (count over fold seeds x  | 20 | 5 | -15 |
| summary.md | 4. Details (every point) / table 1 / - #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / - #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 10 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 10 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 10 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / 20 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 20 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / 20 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / 20 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 30 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / 30 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 1 / 30 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / - #2 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / - #2 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / 1 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / 1 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / 1 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / 1 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / 2 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / 2 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / 3 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 2 / 3 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / all | - #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 2 / all | - #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 10x4 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 3 / 10x4 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 10x4 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 20x2 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 3 / 20x2 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 20x2 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 20x2 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 3 / 40x1 #3 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 40x1 #3 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 3 / 40x1 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 3 / 40x1 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 8x5 #4 | chosen configs (count over fold seeds x  | 0.1 | 10 | 9.9 |
| summary.md | 4. Details (every point) / table 3 / 8x5 #4 | chosen configs (count over fold seeds x  | 10 | 0.1 | -9.9 |
| summary.md | 4. Details (every point) / table 1 / - #2 | chosen configs (count over fold seeds x  | 1 | 10 | 9 |
| summary.md | ... 1070 more | | | | |

Interval statements that changed: 228; 12 of them are differences (the zero test applies to these only, --zero-diff-only); **1 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| equal_budget_diffs.csv | model=M2 | comparison=10x4 - 40x1 | (interval) | [-4.859771934966884, -0.12540630891930213] | [-4.578795323310126, 0.07604821669178115] | excludes 0 | **includes 0** |
| equal_budget_diffs.csv | model=M1 | comparison=10x4 - 40x1 | (interval) | [-2.4227954203724344, 1.6373194030027047] | [-2.483472585779539, 1.5404124860332111] | includes 0 | includes 0 |
| equal_budget_diffs.csv | model=M1 | comparison=20x2 - 40x1 | (interval) | [-1.7321665755331666, 1.4991724971587836] | [-1.8504544151907103, 1.3566284698123705] | includes 0 | includes 0 |
| equal_budget_diffs.csv | model=M1 | comparison=8x5 - 40x1 | (interval) | [-3.4786354335989005, 0.8389198994271235] | [-3.8643522368548053, 0.48562251443620763] | includes 0 | includes 0 |
| equal_budget_diffs.csv | model=M2 | comparison=20x2 - 40x1 | (interval) | [-3.044848892341213, 0.4387382195128202] | [-2.9783512814373747, 0.4580166483642581] | includes 0 | includes 0 |
| equal_budget_diffs.csv | model=M2 | comparison=8x5 - 40x1 | (interval) | [-5.649313645643575, -0.6765741198961139] | [-5.604452164824733, -0.6831710817615335] | excludes 0 | excludes 0 |
| equal_budget_diffs.csv | model=M3 | comparison=10x4 - 40x1 | (interval) | [-4.2631517296100565, -0.1829022262912914] | [-4.481677039186239, -0.3360217526945711] | excludes 0 | excludes 0 |
| equal_budget_diffs.csv | model=M3 | comparison=20x2 - 40x1 | (interval) | [-2.7238653714464514, 0.14939703092748963] | [-2.721857154217705, 0.30161075992593045] | includes 0 | includes 0 |
| equal_budget_diffs.csv | model=M3 | comparison=8x5 - 40x1 | (interval) | [-5.1211200975738915, -0.49591888703612047] | [-5.252855050523865, -0.5443911122224494] | excludes 0 | excludes 0 |
| equal_budget_diffs.csv | model=M3+plan | comparison=10x4 - 40x1 | (interval) | [-5.138198982946812, -0.9724052947673466] | [-5.051550939565219, -0.9111887782718797] | excludes 0 | excludes 0 |
| equal_budget_diffs.csv | model=M3+plan | comparison=20x2 - 40x1 | (interval) | [-2.921473458355244, -0.0012598463473206816] | [-2.988143028781374, -0.046499401341186276] | excludes 0 | excludes 0 |
| equal_budget_diffs.csv | model=M3+plan | comparison=8x5 - 40x1 | (interval) | [-5.841994256648467, -1.478590421796749] | [-5.728539747600716, -1.4378924122499233] | excludes 0 | excludes 0 |

