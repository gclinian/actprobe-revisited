# Comparison after stage S-D (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-21 05:34:57 by scripts/g0b_rebuild.sh; commit e1614f3; failed steps 0; steps: D01 D02 D03 D04 D05 D06 D07

## `<AUDIT_ROOT>/results/perturb` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/perturb`

Directory summary: 9 files on both sides, 2435 numeric cells compared, 906 different in 9 files, largest absolute difference 285; only after: 0, only before: 1.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| summary.md | 1036 | 391 | 285 | 18 / 4 |
| S3_different_noise.csv | 340 | 166 | 0.0653118 | 0 / 0 |
| S4_replicate_reference.csv | 192 | 131 | 63 | 0 / 0 |
| S2_same_noise.csv | 140 | 96 | 3 | 0 / 0 |
| S1_rerun_floor.csv | 250 | 49 | 285 | 70 / 40 |
| S0_status.csv | 119 | 24 | 0.008 | 0 / 0 |
| S6_stac_single_q025.csv | 56 | 23 | 63 | 0 / 0 |
| S5_per_task.csv | 250 | 18 | 0.04 | 0 / 0 |
| S1_first_diff.csv | 52 | 8 | 141 | 60 / 40 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| S0_status.csv | level_um=100 | fail_task_hi | 0.43205 | 0.42405 | -0.008 |
| S0_status.csv | level_um=100 | fail_minus_level0_task_hi | 0.04 | 0.034 | -0.006 |
| S0_status.csv | level_um=0 | fail_task_lo | 0.174 | 0.178 | 0.004 |
| S0_status.csv | level_um=100 | fail_init_lo | 0.256 | 0.252 | -0.004 |
| S0_status.csv | level_um=10000 | fail_minus_level0_task_hi | 0.072 | 0.076 | 0.004 |
| S0_status.csv | level_um=3000 | fail_minus_level0_task_hi | 0.042 | 0.046 | 0.004 |
| S0_status.csv | level_um=100 | fail | 0.288 | 0.286 | -0.002 |
| S0_status.csv | level_um=100 | fail_init_hi | 0.322 | 0.32 | -0.002 |
| S0_status.csv | level_um=100 | fail_minus_level0_init_lo | -0.038 | -0.04 | -0.002 |
| S0_status.csv | level_um=1000 | fail_minus_level0_task_hi | 0.052 | 0.054 | 0.002 |
| S0_status.csv | level_um=10000 | fail_minus_level0_init_hi | 0.078 | 0.08 | 0.002 |
| S0_status.csv | level_um=ref: campaign 1 seed 0 (original recording) | fail | 0.294 | 0.292 | -0.002 |
| S0_status.csv | level_um=ref: campaign 1 seed 0 (original recording) | fail_init_hi | 0.33 | 0.328 | -0.002 |
| S0_status.csv | level_um=ref: campaign 1 seed 0 (original recording) | fail_init_lo | 0.258 | 0.256 | -0.002 |
| S0_status.csv | level_um=ref: campaign 1 seed 0 (original recording) | fail_task_hi | 0.416 | 0.414 | -0.002 |
| S0_status.csv | level_um=ref: campaign 1 seed 0 (original recording) | fail_task_lo | 0.18 | 0.178 | -0.002 |
| S0_status.csv | level_um=100 | fail_minus_level0 | -0.004 | -0.006 | -0.002 |
| S0_status.csv | level_um=10000 | fail_minus_level0_task_lo | -0.004 | -0.006 | -0.002 |
| S0_status.csv | level_um=100 | fail_minus_level0_init_hi | 0.03 | 0.028 | -0.002 |
| S0_status.csv | level_um=100 | fail_task_lo | 0.154 | 0.15595 | 0.00195 |
| S0_status.csv | level_um=ref: campaign 2 seeds 2-5 (per scene mean) | fail_init_hi | 0.351 | 0.3505 | -0.0005 |
| S0_status.csv | level_um=3000 | fail_minus_level0_init_lo | -0.05005 | -0.05 | 5e-05 |
| S0_status.csv | level_um=3000 | fail_minus_level0_task_lo | -0.054 | -0.05405 | -5e-05 |
| S0_status.csv | level_um=0 | fail_task_hi | 0.41405 | 0.414 | -5e-05 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | len_c4 | 259 | 400 | 141 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | first_diff_step | 230 | 100 | -130 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49|pert | first_diff_step | 50 | 110 | 60 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | first_diff_call | 23 | 10 | -13 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49|pert | first_diff_call | 5 | 11 | 6 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | len_c4 | 213 | 210 | -3 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | len_c4 | 218 | 216 | -2 |
| S1_first_diff.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49|pert | len_c1 | 242 | 241 | -1 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w0 | scenes | 160 | 445 | 285 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w0 | identical | 151 | 419 | 268 |
| S1_rerun_floor.csv | stat= | by=original GPU | value=1 | scenes | 250 | 500 | 250 |
| S1_rerun_floor.csv | stat= | by=original GPU | value=1 | identical | 237 | 472 | 235 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w2 | scenes | 190 | 5 | -185 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w2 | identical | 180 | 5 | -175 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w1 | scenes | 150 | 50 | -100 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w1 | identical | 146 | 48 | -98 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w2 | scenes | 130 | 40 | -90 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w2 | identical | 126 | 39 | -87 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w0 | scenes | 120 | 40 | -80 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w0 | identical | 114 | 40 | -74 |
| S1_rerun_floor.csv | stat= | by=original GPU/worker | value=1/w1 | scenes | 130 | 180 | 50 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w1 | scenes | 130 | 180 | 50 |
| S1_rerun_floor.csv | stat= | by=original GPU/worker | value=1/w1 | identical | 123 | 167 | 44 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w1 | identical | 123 | 167 | 44 |
| S1_rerun_floor.csv | stat= | by=original GPU/worker | value=1/w3 | scenes | 120 | 160 | 40 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w3 | scenes | 120 | 160 | 40 |
| S1_rerun_floor.csv | stat= | by=original GPU/worker | value=1/w3 | identical | 114 | 152 | 38 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w3 | identical | 114 | 152 | 38 |
| S1_rerun_floor.csv | stat= | by=task | value=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | identical_pct | 88 | 80 | -8 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w2 | identical_pct | 94.7 | 100 | 5.3 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w0 | identical_pct | 95 | 100 | 5 |
| S1_rerun_floor.csv | stat=(c) bit-identical executed actions (whole episode) | by= | value= | count | 477 | 472 | -5 |
| S1_rerun_floor.csv | stat= | by=task | value=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | identical | 44 | 40 | -4 |
| S1_rerun_floor.csv | stat= | by=task | value=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | identical_pct | 86 | 84 | -2 |
| S1_rerun_floor.csv | stat= | by=original GPU/worker | value=1/w1 | identical_pct | 94.6 | 92.8 | -1.8 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w1 | identical_pct | 94.6 | 92.8 | -1.8 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w1 | identical_pct | 97.3 | 96 | -1.3 |
| S1_rerun_floor.csv | stat= | by=task | value=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | identical | 43 | 42 | -1 |
| S1_rerun_floor.csv | stat=(a) same outcome | by= | value= | count | 499 | 500 | 1 |
| S1_rerun_floor.csv | stat=(b) same outcome and same length | by= | value= | count | 490 | 489 | -1 |
| S1_rerun_floor.csv | stat=flip failure->success | by= | value= | count | 1 | 0 | -1 |
| S1_rerun_floor.csv | stat= | by=original worker | value=w2 | identical_pct | 96.9 | 97.5 | 0.6 |
| S1_rerun_floor.csv | stat= | by=original GPU | value=1 | identical_pct | 94.8 | 94.4 | -0.4 |
| S1_rerun_floor.csv | stat= | by=re-run worker | value=w0 | identical_pct | 94.4 | 94.2 | -0.2 |
| S1_rerun_floor.csv | stat=(c) bit-identical executed actions (whole episode) | by= | value= | share_task_lo | 0.916 | 0.894 | -0.022 |
| S1_rerun_floor.csv | stat=(c) bit-identical executed actions (whole episode) | by= | value= | share_init_lo | 0.936 | 0.924 | -0.012 |
| S1_rerun_floor.csv | stat=(c) bit-identical executed actions (whole episode) | by= | value= | share | 0.954 | 0.944 | -0.01 |
| S1_rerun_floor.csv | stat=(c) bit-identical executed actions (whole episode) | by= | value= | share_init_hi | 0.97 | 0.962 | -0.008 |
| S1_rerun_floor.csv | ... 9 more | | | | |
| S2_same_noise.csv | row 1 | n_same_outcome | 424 | 421 | -3 |
| S2_same_noise.csv | row 1 | flips_FS_vs_level0 | 39 | 41 | 2 |
| S2_same_noise.csv | row 1 | flips_FS_vs_c1 | 40 | 41 | 1 |
| S2_same_noise.csv | row 1 | flips_SF_vs_c1 | 37 | 38 | 1 |
| S2_same_noise.csv | row 1 | flips_SF_vs_level0 | 37 | 38 | 1 |
| S2_same_noise.csv | row 1 | n_both_success | 317 | 316 | -1 |
| S2_same_noise.csv | row 2 | flips_FS_vs_c1 | 61 | 60 | -1 |
| S2_same_noise.csv | row 3 | flips_FS_vs_c1 | 52 | 51 | -1 |
| S2_same_noise.csv | row 4 | flips_FS_vs_c1 | 65 | 64 | -1 |
| S2_same_noise.csv | row 2 | mean_abs_dT_both_success | 26.8705 | 26.4496 | -0.420863 |
| S2_same_noise.csv | row 2 | mean_abs_dT_same_outcome | 20.522 | 20.2005 | -0.321429 |
| S2_same_noise.csv | row 3 | mean_abs_dT_both_success | 18.571 | 18.8581 | 0.287129 |
| S2_same_noise.csv | row 4 | mean_abs_dT_both_success | 20.7577 | 21.0137 | 0.255973 |
| S2_same_noise.csv | row 3 | mean_abs_dT_same_outcome | 14.1382 | 14.3568 | 0.218593 |
| S2_same_noise.csv | row 4 | mean_abs_dT_same_outcome | 16.2187 | 16.4187 | 0.2 |
| S2_same_noise.csv | row 1 | mean_abs_dT_same_outcome | 8.77594 | 8.90736 | 0.13142 |
| S2_same_noise.csv | row 1 | mean_abs_dT_both_success | 11.7382 | 11.8671 | 0.128918 |
| S2_same_noise.csv | row 1 | dis_vs_level0_task_lo | 0.09 | 0.098 | 0.008 |
| S2_same_noise.csv | row 3 | dis_vs_c1_task_hi | 0.264 | 0.25605 | -0.00795 |
| S2_same_noise.csv | row 1 | dis_minus_fresh_task_hi | 0.001 | 0.008 | 0.007 |
| S2_same_noise.csv | row 1 | dis_vs_c1_task_hi | 0.218 | 0.224 | 0.006 |
| S2_same_noise.csv | row 1 | dis_vs_level0 | 0.152 | 0.158 | 0.006 |
| S2_same_noise.csv | row 1 | dis_vs_level0_init_hi | 0.182 | 0.188 | 0.006 |
| S2_same_noise.csv | row 1 | dis_vs_level0_task_hi | 0.218 | 0.224 | 0.006 |
| S2_same_noise.csv | row 1 | floor_level0_vs_c1_init_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 1 | floor_level0_vs_c1_task_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 2 | floor_level0_vs_c1_init_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 2 | floor_level0_vs_c1_task_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 3 | floor_level0_vs_c1_init_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 3 | floor_level0_vs_c1_task_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 4 | floor_level0_vs_c1_init_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 4 | floor_level0_vs_c1_task_hi | 0.006 | 0 | -0.006 |
| S2_same_noise.csv | row 3 | dis_vs_level0_task_hi | 0.262 | 0.25605 | -0.00595 |
| S2_same_noise.csv | row 1 | dis_minus_fresh_init_hi | -0.0049875 | 0.0005 | 0.0054875 |
| S2_same_noise.csv | row 1 | dis_vs_level0_init_lo | 0.12395 | 0.128 | 0.00405 |
| S2_same_noise.csv | row 2 | dis_minus_fresh_task_lo | 0.044 | 0.0399875 | -0.0040125 |
| S2_same_noise.csv | row 1 | dis_vs_c1 | 0.154 | 0.158 | 0.004 |
| S2_same_noise.csv | row 1 | dis_vs_c1_init_hi | 0.184 | 0.188 | 0.004 |
| S2_same_noise.csv | row 1 | dis_vs_c1_init_lo | 0.124 | 0.128 | 0.004 |
| S2_same_noise.csv | row 1 | dis_vs_c1_task_lo | 0.094 | 0.098 | 0.004 |
| S2_same_noise.csv | ... 56 more | | | | |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task_hi | 0.0462785 | -0.0190333 | -0.0653118 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task_hi | -0.00487843 | -0.0486646 | -0.0437862 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task_hi | -0.0562598 | -0.0868127 | -0.0305529 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_cross | 0.437396 | 0.408312 | -0.029084 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff | -0.115901 | -0.144964 | -0.0290626 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_lo | -0.246051 | -0.27455 | -0.0284993 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_hi | -0.00401931 | -0.0308267 | -0.0268074 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_hi | 0.553786 | 0.528192 | -0.0255931 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_lo | 0.288616 | 0.268371 | -0.020245 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_task_lo | -0.0166667 | 0.00333333 | 0.02 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_lo | 0.224971 | 0.205556 | -0.0194152 |
| S3_different_noise.csv | level=3000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task_hi | -0.121364 | -0.137962 | -0.016598 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_cross | 0.360496 | 0.345879 | -0.0146172 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_diff | -0.192592 | -0.207209 | -0.0146172 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_hi | -0.0790333 | -0.093503 | -0.0144697 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_lo | -0.321149 | -0.334351 | -0.0132017 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff_task_hi | 0.062696 | 0.0499126 | -0.0127834 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_init_hi | 0.0480083 | 0.0603333 | 0.012325 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | d_task_lo | -0.00333333 | 0.00833333 | 0.0116667 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_hi | 0.475655 | 0.464173 | -0.0114817 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff_init_lo | -0.110975 | -0.122289 | -0.0113144 |
| S3_different_noise.csv | level=100 | group=pooled | icc_cross | 0.450418 | 0.439372 | -0.0110457 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff | -0.0432036 | -0.05424 | -0.0110364 |
| S3_different_noise.csv | level=3000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_lo | 0.162407 | 0.152041 | -0.0103658 |
| S3_different_noise.csv | level=100 | group=pooled | icc_cross_init_lo | 0.369273 | 0.358941 | -0.0103322 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff_init_hi | 0.0191312 | 0.00892818 | -0.0102031 |
| S3_different_noise.csv | level=10000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task_hi | -0.217651 | -0.227688 | -0.0100377 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d | 0.0176667 | 0.0276667 | 0.01 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | D | 0.137 | 0.147 | 0.01 |
| S3_different_noise.csv | level=10000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_hi | -0.296926 | -0.306799 | -0.00987232 |
| S3_different_noise.csv | level=10000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_lo | -0.0226204 | -0.0323201 | -0.00969971 |
| S3_different_noise.csv | level=100 | group=pooled | icc_cross_init_hi | 0.515534 | 0.5059 | -0.00963448 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_hi | 0.0245214 | 0.0165372 | -0.00798418 |
| S3_different_noise.csv | level=3000 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init_lo | -0.388025 | -0.395913 | -0.00788849 |
| S3_different_noise.csv | level=3000 | group=KITCHEN/STUDY (5 tasks) | icc_cross | 0.30134 | 0.293534 | -0.00780625 |
| S3_different_noise.csv | level=3000 | group=KITCHEN/STUDY (5 tasks) | icc_diff | -0.251967 | -0.259774 | -0.00780625 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_task_hi | 0.0688889 | 0.0766667 | 0.00777778 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_init_lo | -0.00933333 | -0.001675 | 0.00765833 |
| S3_different_noise.csv | level=10000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init_hi | 0.240235 | 0.232639 | -0.00759658 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_diff | -0.0735286 | -0.0810382 | -0.00750963 |
| S3_different_noise.csv | ... 126 more | | | | |
| S4_replicate_reference.csv | level=0.1 mm #2 | n_pairs | 3804 | 3867 | 63 |
| S4_replicate_reference.csv | level=0.1 mm #3 | n_pairs | 3804 | 3867 | 63 |
| S4_replicate_reference.csv | level=0.1 mm #4 | n_pairs | 3804 | 3867 | 63 |
| S4_replicate_reference.csv | level=0.1 mm | n_pairs | 3804 | 3867 | 63 |
| S4_replicate_reference.csv | level=0 (re-run) #2 | n_pairs | 4214 | 4254 | 40 |
| S4_replicate_reference.csv | level=0 (re-run) #3 | n_pairs | 4214 | 4254 | 40 |
| S4_replicate_reference.csv | level=0 (re-run) #4 | n_pairs | 4214 | 4254 | 40 |
| S4_replicate_reference.csv | level=0 (re-run) | n_pairs | 4214 | 4254 | 40 |
| S4_replicate_reference.csv | level=ref: c1 seed 0 recording #2 | n_pairs | 4261 | 4254 | -7 |
| S4_replicate_reference.csv | level=ref: c1 seed 0 recording #3 | n_pairs | 4261 | 4254 | -7 |
| S4_replicate_reference.csv | level=ref: c1 seed 0 recording #4 | n_pairs | 4261 | 4254 | -7 |
| S4_replicate_reference.csv | level=ref: c1 seed 0 recording | n_pairs | 4261 | 4254 | -7 |
| S4_replicate_reference.csv | level=0.1 mm #4 | task_hi | 0.925908 | 0.912134 | -0.0137734 |
| S4_replicate_reference.csv | level=0.1 mm #4 | init_lo | 0.794656 | 0.781509 | -0.0131471 |
| S4_replicate_reference.csv | level=0.1 mm #2 | task_hi | 0.885634 | 0.872755 | -0.0128794 |
| S4_replicate_reference.csv | level=0.1 mm #3 | task_hi | 0.912983 | 0.90034 | -0.0126424 |
| S4_replicate_reference.csv | level=0.1 mm #4 | auroc | 0.841746 | 0.83023 | -0.0115154 |
| S4_replicate_reference.csv | level=0.1 mm #2 | init_lo | 0.759278 | 0.747797 | -0.011481 |
| S4_replicate_reference.csv | level=0.1 mm #3 | init_lo | 0.78215 | 0.770715 | -0.0114351 |
| S4_replicate_reference.csv | level=0.1 mm #3 | auroc | 0.827862 | 0.816718 | -0.0111437 |
| S4_replicate_reference.csv | level=0.1 mm #2 | auroc | 0.801941 | 0.791688 | -0.0102527 |
| S4_replicate_reference.csv | level=0.1 mm #4 | init_hi | 0.885523 | 0.875651 | -0.00987134 |
| S4_replicate_reference.csv | level=0.1 mm #3 | init_hi | 0.870065 | 0.860277 | -0.00978839 |
| S4_replicate_reference.csv | level=0.1 mm | task_hi | 0.820194 | 0.81058 | -0.00961398 |
| S4_replicate_reference.csv | level=0.1 mm | init_lo | 0.707044 | 0.698119 | -0.00892527 |
| S4_replicate_reference.csv | level=0.1 mm #2 | init_hi | 0.842187 | 0.833516 | -0.00867072 |
| S4_replicate_reference.csv | level=0.1 mm | auroc | 0.744217 | 0.7361 | -0.00811628 |
| S4_replicate_reference.csv | level=0.1 mm | init_hi | 0.780672 | 0.772659 | -0.00801251 |
| S4_replicate_reference.csv | level=3 mm #2 | task_hi | 0.7072 | 0.700069 | -0.00713124 |
| S4_replicate_reference.csv | level=0 (re-run) #4 | task_hi | 0.909282 | 0.902899 | -0.00638337 |
| S4_replicate_reference.csv | level=0 (re-run) #3 | task_hi | 0.888448 | 0.882205 | -0.00624216 |
| S4_replicate_reference.csv | level=0.1 mm #2 | task_lo | 0.726741 | 0.720788 | -0.00595251 |
| S4_replicate_reference.csv | level=3 mm #4 | task_hi | 0.733713 | 0.728038 | -0.00567429 |
| S4_replicate_reference.csv | level=0.1 mm #4 | task_lo | 0.754568 | 0.748949 | -0.00561836 |
| S4_replicate_reference.csv | level=0.1 mm #3 | task_lo | 0.744189 | 0.738779 | -0.00540996 |
| S4_replicate_reference.csv | level=3 mm #3 | task_hi | 0.722707 | 0.717578 | -0.00512823 |
| S4_replicate_reference.csv | level=0 (re-run) #2 | task_hi | 0.856106 | 0.851337 | -0.00476948 |
| S4_replicate_reference.csv | level=1 mm #2 | init_lo | 0.689071 | 0.684588 | -0.0044833 |
| S4_replicate_reference.csv | level=3 mm | task_hi | 0.669234 | 0.664775 | -0.00445948 |
| S4_replicate_reference.csv | level=0 (re-run) | task_hi | 0.790381 | 0.786216 | -0.00416587 |
| S4_replicate_reference.csv | ... 91 more | | | | |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | dis_vs_level0 | 0 | 0.04 | 0.04 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | fail | 0.6 | 0.56 | -0.04 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | d_D_minus_DE | -0.0166667 | 0.0133333 | 0.03 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | dis_vs_level0 | 0.36 | 0.38 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | dis_vs_level0 | 0.38 | 0.36 | -0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | dis_vs_level0 | 0.32 | 0.3 | -0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail | 0.44 | 0.42 | -0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | dis_vs_level0 | 0.08 | 0.1 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | d_D_minus_DE | 0.0133333 | 0.0333333 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | d_D_minus_DE | -0.02 | 0 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | fail | 0.02 | 0.04 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | dis_vs_level0 | 0.02 | 0.04 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | d_D_minus_DE | -0.02 | 0 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | fail | 0.02 | 0.04 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | dis_vs_level0 | 0.04 | 0.06 | 0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | dis_vs_level0 | 0.3 | 0.28 | -0.02 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | d_D_minus_DE | 0.133333 | 0.143333 | 0.01 |
| S5_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | d_D_minus_DE | 0.0433333 | 0.0533333 | 0.01 |
| S6_stac_single_q025.csv | series=0.1 mm | n_pairs | 3804 | 3867 | 63 |
| S6_stac_single_q025.csv | series=0 (re-run) | n_pairs | 4214 | 4254 | 40 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | n_pairs | 4261 | 4254 | -7 |
| S6_stac_single_q025.csv | series=ref: seeds 2-5 (all scenes) | task_lo | 0.601727 | 0.596918 | -0.00480958 |
| S6_stac_single_q025.csv | series=ref: seeds 2-5 (all scenes) | init_hi | 0.744022 | 0.740621 | -0.00340122 |
| S6_stac_single_q025.csv | series=ref: seeds 2-5 (all scenes) | init_lo | 0.66032 | 0.657192 | -0.003128 |
| S6_stac_single_q025.csv | series=ref: seeds 2-5 (all scenes) | auroc | 0.703934 | 0.700913 | -0.00302049 |
| S6_stac_single_q025.csv | series=0.1 mm | task_hi | 0.836182 | 0.833775 | -0.00240729 |
| S6_stac_single_q025.csv | series=0 (re-run) | init_hi | 0.781725 | 0.779344 | -0.00238082 |
| S6_stac_single_q025.csv | series=0.1 mm | auroc | 0.684805 | 0.682441 | -0.0023643 |
| S6_stac_single_q025.csv | series=0 (re-run) | auroc | 0.725914 | 0.724024 | -0.00188917 |
| S6_stac_single_q025.csv | series=0.1 mm | init_hi | 0.744778 | 0.742948 | -0.00182919 |
| S6_stac_single_q025.csv | series=0 (re-run) | task_hi | 0.844739 | 0.843041 | -0.00169768 |
| S6_stac_single_q025.csv | series=ref: seeds 2-5 (all scenes) | task_hi | 0.822784 | 0.821215 | -0.00156824 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | task_lo | 0.598905 | 0.597438 | -0.00146724 |
| S6_stac_single_q025.csv | series=0 (re-run) | task_lo | 0.59892 | 0.597669 | -0.00125064 |
| S6_stac_single_q025.csv | series=0 (re-run) | init_lo | 0.667239 | 0.666096 | -0.001143 |
| S6_stac_single_q025.csv | series=0.1 mm | init_lo | 0.620171 | 0.619224 | -0.000947127 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | init_lo | 0.66699 | 0.666096 | -0.000893693 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | init_hi | 0.779966 | 0.779173 | -0.000793404 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | auroc | 0.724478 | 0.723789 | -0.000688447 |
| S6_stac_single_q025.csv | series=ref: c1 seed 0 recording (all scenes) | task_hi | 0.843227 | 0.842832 | -0.000395158 |
| S6_stac_single_q025.csv | series=0.1 mm | task_lo | 0.576659 | 0.576604 | -5.46174e-05 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 160 | 445 | 285 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 151 | 419 | 268 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 250 | 500 | 250 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 240 | 472 | 232 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 190 | 5 | -185 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 180 | 5 | -175 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 150 | 50 | -100 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 146 | 48 | -98 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 130 | 40 | -90 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 130 | 40 | -90 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 126 | 39 | -87 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 123 | 39 | -84 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 120 | 40 | -80 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 120 | 40 | -80 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 114 | 40 | -74 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 114 | 40 | -74 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | S6. Run-level check: STAC-Single same-task AUROC at q = 0.25 / table 1 / 0.1 mm | same-task pairs | 3804 | 3867 | 63 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 130 | 180 | 50 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 130 | 180 | 50 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 123 | 167 | 44 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 126 | 167 | 41 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 120 | 160 | 40 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | scenes | 120 | 160 | 40 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4214 | 4254 | 40 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4214 | 4254 | 40 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4214 | 4254 | 40 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4214 | 4254 | 40 |
| summary.md | S6. Run-level check: STAC-Single same-task AUROC at q = 0.25 / table 1 / 0 (re-run) | same-task pairs | 4214 | 4254 | 40 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 114 | 152 | 38 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical | 114 | 152 | 38 |
| summary.md | S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same sc / table 2 | identical % | 88 | 80 | -8 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | S4. Replicate reference: episodes scored by the failure fraction of m exact repl / table 1 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | S6. Run-level check: STAC-Single same-task AUROC at q = 0.25 / table 1 / ref: c1 seed 0 re | same-task pairs | 4261 | 4254 | -7 |
| summary.md | ... 351 more | | | | |

Interval statements that changed: 286; 123 of them are differences (the zero test applies to these only, --zero-diff-only); **6 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| S2_same_noise.csv | row 1 | dis_minus_fresh_init | [-0.0625125, -0.004987500000000068] | [-0.059512499999999996, 0.0005] | excludes 0 | **includes 0** |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | d_task | [-0.0033333333333333288, 0.03266666666666667] | [0.008333333333333335, 0.03266666666666667] | includes 0 | **excludes 0** |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_task | [-0.01666666666666666, 0.0688888888888889] | [0.003333333333333335, 0.07666666666666665] | includes 0 | **excludes 0** |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task | [-0.28773877375645124, 0.04627853630726658] | [-0.28853240172337713, -0.019033292725904982] | includes 0 | **excludes 0** |
| summary.md | S2. Same-noise curve: perturbed episode against the level-0 re-run (same noise s | [init] | [-6.3, -0.5] | [-6.0, 0.1] | excludes 0 | **includes 0** |
| summary.md | S3. Different-noise curve: level episode against the exact replicates of seeds 2 | [task] | [-0.288, 0.046] | [-0.289, -0.019] | includes 0 | **excludes 0** |
| S0_status.csv | level_um=100 | fail_minus_level0_init | [-0.038, 0.03] | [-0.04, 0.028] | includes 0 | includes 0 |
| S0_status.csv | level_um=100 | fail_minus_level0_task | [-0.042, 0.04] | [-0.042, 0.034] | includes 0 | includes 0 |
| S0_status.csv | level_um=1000 | fail_minus_level0_task | [-0.048, 0.052] | [-0.048, 0.054] | includes 0 | includes 0 |
| S0_status.csv | level_um=10000 | fail_minus_level0_init | [-0.014, 0.078] | [-0.014, 0.08] | includes 0 | includes 0 |
| S0_status.csv | level_um=10000 | fail_minus_level0_task | [-0.004, 0.072] | [-0.006, 0.076] | includes 0 | includes 0 |
| S0_status.csv | level_um=3000 | fail_minus_level0_init | [-0.05005, 0.036] | [-0.05, 0.036] | includes 0 | includes 0 |
| S0_status.csv | level_um=3000 | fail_minus_level0_task | [-0.054, 0.042] | [-0.054049999999999994, 0.046] | includes 0 | includes 0 |
| S2_same_noise.csv | row 1 | dis_minus_fresh_task | [-0.0675125, 0.001] | [-0.066, 0.008] | includes 0 | includes 0 |
| S2_same_noise.csv | row 2 | dis_minus_fresh_init | [0.0475, 0.126] | [0.0455, 0.124] | excludes 0 | excludes 0 |
| S2_same_noise.csv | row 2 | dis_minus_fresh_task | [0.044, 0.14301249999999993] | [0.0399875, 0.14201249999999993] | excludes 0 | excludes 0 |
| S2_same_noise.csv | row 3 | dis_minus_fresh_init | [-0.0145, 0.0535] | [-0.0165, 0.051] | includes 0 | includes 0 |
| S2_same_noise.csv | row 3 | dis_minus_fresh_task | [-0.03, 0.064] | [-0.0315, 0.0615] | includes 0 | includes 0 |
| S2_same_noise.csv | row 4 | dis_minus_fresh_init | [0.025, 0.1045] | [0.0234875, 0.102] | excludes 0 | excludes 0 |
| S2_same_noise.csv | row 4 | dis_minus_fresh_task | [0.028, 0.111] | [0.025475, 0.10901249999999993] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | d_init | [-0.008999999999999996, 0.044000000000000004] | [-0.005674999999999999, 0.049] | includes 0 | includes 0 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init | [0.34691150081945954, 0.5844434497176835] | [0.34124589575365266, 0.5794938724347761] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init | [-0.18537990704145893, 0.0245213669113929] | [-0.19183749832999486, 0.01653718870611782] | includes 0 | includes 0 |
| S3_different_noise.csv | level=0 | group=KITCHEN/STUDY (5 tasks) | icc_diff_task | [-0.120997759707272, -0.004878429101608073] | [-0.120997759707272, -0.04866462864098433] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=0 | group=pooled | d_init | [-0.009833333333333331, 0.031] | [-0.008833333333333332, 0.033833333333333326] | includes 0 | includes 0 |
| S3_different_noise.csv | level=0 | group=pooled | d_task | [-0.005666666666666661, 0.025670833333333313] | [-0.0031666666666666588, 0.026833333333333327] | includes 0 | includes 0 |
| S3_different_noise.csv | level=0 | group=pooled | icc_cross_init | [0.38163278928120037, 0.521191690820864] | [0.37969646922050754, 0.5200082480912862] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=0 | group=pooled | icc_diff_init | [-0.09385782215571052, 0.022698969707102255] | [-0.09577542225410961, 0.021092963777289878] | includes 0 | includes 0 |
| S3_different_noise.csv | level=0 | group=pooled | icc_diff_task | [-0.07298004503420122, 0.014546335453446859] | [-0.07490425327859791, 0.010190646540221077] | includes 0 | includes 0 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | d_init | [-0.009333333333333329, 0.048008333333333306] | [-0.0016749999999999962, 0.060333333333333336] | includes 0 | includes 0 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init | [0.2886157939982133, 0.5537855882291173] | [0.26837083176116516, 0.5281924949132242] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=100 | group=KITCHEN/STUDY (5 tasks) | icc_diff_init | [-0.24605080929839382, -0.00401931463712097] | [-0.27455012453957417, -0.03082670274774769] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=100 | group=pooled | d_init | [-0.015333333333333327, 0.02683333333333334] | [-0.010999999999999996, 0.0325083333333333] | includes 0 | includes 0 |
| S3_different_noise.csv | level=100 | group=pooled | d_task | [-0.02716666666666667, 0.04517499999999995] | [-0.022170833333333338, 0.04849999999999995] | includes 0 | includes 0 |
| S3_different_noise.csv | level=100 | group=pooled | icc_cross_init | [0.3692728906888264, 0.515534136396944] | [0.3589406687019345, 0.5058996589620974] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff_init | [-0.11097483051993501, 0.019131230293438196] | [-0.12228923911999397, 0.008928179834406946] | includes 0 | includes 0 |
| S3_different_noise.csv | level=100 | group=pooled | icc_diff_task | [-0.17721054614970574, 0.06269603918154697] | [-0.18341611891385146, 0.04991264311315054] | includes 0 | includes 0 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | d_init | [0.021666666666666674, 0.09366666666666666] | [0.026991666666666667, 0.09733333333333334] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | d_task | [0.014655555555555559, 0.11633333333333333] | [0.02166666666666667, 0.11888888888888895] | excludes 0 | excludes 0 |
| S3_different_noise.csv | level=1000 | group=KITCHEN/STUDY (5 tasks) | icc_cross_init | [0.2249708252606079, 0.4756549298203593] | [0.20555561798668334, 0.4641732539359512] | excludes 0 | excludes 0 |

Files only before: `validation.md`

## `<AUDIT_ROOT>/results/perturb_rep` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/perturb_rep`

Directory summary: 8 files on both sides, 910 numeric cells compared, 650 different in 4 files, largest absolute difference 44532; only after: 0, only before: 2.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| D2_cross.csv | 507 | 405 | 4500 | 0 / 0 |
| summary.md | 307 | 199 | 44532 | 425 / 0 |
| D4_replicate_reference.csv | 63 | 44 | 44532 | 27 / 0 |
| D0_status.csv | 3 | 2 | 1000 | 1 / 1 |
| D1_within.csv | 0 | 0 | 0 | 312 / 0 |
| D3_latent.csv | 0 | 0 | 0 | 286 / 0 |
| validation.md | 30 | 0 | 0 | 0 / 0 |
| validation_gate.json | 0 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| D0_status.csv | row 1 | c8_used | 0 | 1000 | 1000 |
| D0_status.csv | row 1 | planned | 0 | 1000 | 1000 |
| D2_cross.csv | scope=pooled | diff_pairs | 2250 | 6750 | 4500 |
| D2_cross.csv | scope=LIVING_ROOM (5 tasks) | diff_pairs | 1250 | 3750 | 2500 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | diff_pairs | 1000 | 3000 | 2000 |
| D2_cross.csv | scope=pooled | same_pairs | 500 | 1500 | 1000 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | same_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM (5 tasks) | same_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | diff_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | diff_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | diff_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | diff_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | diff_pairs | 250 | 750 | 500 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | diff_pairs | 200 | 600 | 400 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | diff_pairs | 200 | 600 | 400 |
| D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | diff_pairs | 200 | 600 | 400 |
| D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_pairs | 200 | 600 | 400 |
| D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | diff_pairs | 200 | 600 | 400 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | same_pairs | 50 | 150 | 100 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed_init_hi | 0.0206361 | 0.715552 | 0.694916 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_init_lo | -0.662864 | 0.0027645 | 0.665629 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed | -0.00596125 | 0.507576 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed_task_hi | -0.00596125 | 0.507576 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among | -0.3603 | 0.153237 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_task_hi | -0.3603 | 0.153237 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed_task_lo | -0.00596125 | 0.507576 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_task_lo | -0.3603 | 0.153237 | 0.513537 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_same_seed_init_hi | -0.010101 | 0.486301 | 0.496402 |
| D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | icc_cross_same_seed_init_hi | 1 | 0.644277 | -0.355723 |
| D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | icc_cross_same_seed | 0.6337 | 0.336577 | -0.297123 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_same_seed | -0.0204082 | 0.268649 | 0.289058 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | icc_cross_same_seed_init_lo | -0.136364 | 0.100649 | 0.237013 |
| D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_diff_seed_minus_among_init_lo | -0.652252 | -0.443857 | 0.208395 |
| D2_cross.csv | ... 365 more | | | | |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | n_pairs | 94250 | 138782 | 44532 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | n_pairs | 4099 | 38538 | 34439 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | n_pairs | 4099 | 38538 | 34439 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | n_pairs | 4099 | 38538 | 34439 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | n_episodes | 500 | 1500 | 1000 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | n_episodes | 500 | 1500 | 1000 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | n_episodes | 500 | 1500 | 1000 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | n_episodes | 2250 | 2750 | 500 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | n_pairs | 138761 | 138782 | 21 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | n_pairs | 138761 | 138782 | 21 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds | n_pairs | 138761 | 138782 | 21 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | task_lo | 0.594328 | 0.633309 | 0.0389809 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | task_lo | 0.588948 | 0.624945 | 0.0359968 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | task_lo | 0.571977 | 0.605462 | 0.0334852 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | task_hi | 0.735727 | 0.704727 | -0.0310005 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | init_lo | 0.564637 | 0.594267 | 0.0296303 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | init_lo | 0.604186 | 0.633699 | 0.0295127 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | task_lo | 0.575093 | 0.604207 | 0.0291147 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | init_lo | 0.593694 | 0.6203 | 0.0266051 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | auroc | 0.603029 | 0.625836 | 0.0228073 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | init_lo | 0.576524 | 0.597745 | 0.0212206 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | task_hi | 0.707995 | 0.687214 | -0.0207815 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | auroc | 0.659717 | 0.677555 | 0.0178381 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | auroc | 0.64225 | 0.65871 | 0.01646 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | init_hi | 0.642648 | 0.657191 | 0.0145427 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | auroc | 0.616431 | 0.629287 | 0.0128558 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | task_hi | 0.670063 | 0.657481 | -0.0125814 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=displaced rollouts, other seeds | task_hi | 0.645313 | 0.650845 | 0.00553176 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #2 | init_hi | 0.692698 | 0.696147 | 0.00344876 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds | init_hi | 0.657862 | 0.66075 | 0.00288838 |
| D4_replicate_reference.csv | scored=displaced episodes | pool=original exact replicates, other seeds #3 | init_hi | 0.717582 | 0.718891 | 0.00130872 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | init_lo | 0.766826 | 0.767017 | 0.000191001 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds | init_lo | 0.707693 | 0.70756 | -0.000133111 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | init_lo | 0.810909 | 0.811034 | 0.000124938 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | init_hi | 0.866879 | 0.867 | 0.00012105 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | init_hi | 0.82544 | 0.825328 | -0.000112794 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds | init_hi | 0.76487 | 0.764811 | -5.90359e-05 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds | auroc | 0.739858 | 0.739898 | 3.93637e-05 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | task_lo | 0.752627 | 0.752666 | 3.90623e-05 |
| D4_replicate_reference.csv | scored=original episodes (exact replicates) | pool=original exact replicates, other seeds  | auroc | 0.801681 | 0.80172 | 3.90158e-05 |
| D4_replicate_reference.csv | ... 4 more | | | | |
| summary.md | D4. Replicate reference both ways / table 1 / original episodes (exact replicates) | displ | same-task pairs | 94250 | 138782 | 44532 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | same-task pairs | 4099 | 38538 | 34439 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | same-task pairs | 4099 | 38538 | 34439 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | same-task pairs | 4099 | 38538 | 34439 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / pooled | diff-seed pairs | 2250 | 6750 | 4500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / LIVING_ROOM ( | diff-seed pairs | 1250 | 3750 | 2500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / KITCHEN/STUDY | diff-seed pairs | 1000 | 3000 | 2000 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / pooled | same-seed pairs | 500 | 1500 | 1000 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | episodes | 500 | 1500 | 1000 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | episodes | 500 | 1500 | 1000 |
| summary.md | D4. Replicate reference both ways / table 1 / displaced episodes | original exact replicat | episodes | 500 | 1500 | 1000 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #5 | diff-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #6 | diff-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #7 | diff-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #8 | diff-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #9 | diff-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / KITCHEN/STUDY | same-seed pairs | 250 | 750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / LIVING_ROOM ( | same-seed pairs | 250 | 750 | 500 |
| summary.md | D4. Replicate reference both ways / table 1 / original episodes (exact replicates) | displ | episodes | 2250 | 2750 | 500 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #10 | diff-seed pairs | 200 | 600 | 400 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #2 | diff-seed pairs | 200 | 600 | 400 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #3 | diff-seed pairs | 200 | 600 | 400 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #4 | diff-seed pairs | 200 | 600 | 400 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - | diff-seed pairs | 200 | 600 | 400 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #10 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #2 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #3 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #4 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #5 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #6 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #7 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #8 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #9 | same-seed pairs | 50 | 150 | 100 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - | same-seed pairs | 50 | 150 | 100 |
| summary.md | D4. Replicate reference both ways / table 1 / original episodes (exact replicates) | origi | same-task pairs | 138761 | 138782 | 21 |
| summary.md | D4. Replicate reference both ways / table 1 / original episodes (exact replicates) | origi | same-task pairs | 138761 | 138782 | 21 |
| summary.md | D4. Replicate reference both ways / table 1 / original episodes (exact replicates) | origi | same-task pairs | 138761 | 138782 | 21 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #5 | [init] #2 | 29.9 | 20.7 | -9.2 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #10 | same seed % | 6 | 13.3 | 7.3 |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #6 | same seed % | 42 | 34.7 | -7.3 |
| summary.md | ... 159 more | | | | |

Interval statements that changed: 204; 136 of them are differences (the zero test applies to these only, --zero-diff-only); **19 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_minus_among | [-0.03300000000000001, 0.013999999999999999] | [-0.03566666666666667, -0.004333333333333335] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_init | [-0.662864067027794, 0.03774805867126835] | [0.002764499801458653, 0.18000725487230634] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | disagree_diff_seed_minus_among | [-0.003024999999999999, 0.198] | [0.02130833333333334, 0.2080166666666666] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_seed_minus_among | [-0.05502500000000002, 0.11802499999999985] | [0.00464166666666666, 0.15767499999999995] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_seed_minus_among_init | [-0.2580407677904957, 0.10009323960532387] | [-0.330232898919981, -0.010990540067913572] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_cross_diff_seed_init | [-0.10556436798230488, 0.3352940568949463] | [0.08270301941635225, 0.4199344102250074] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | disagree_diff_seed_minus_among | [-0.013333333333333303, 0.17733333333333334] | [0.00666666666666667, 0.14269999999999985] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_cross_diff_seed_init | [-0.0017025805414155753, 0.3642302477631077] | [0.05997149137930674, 0.3441111440685499] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_diff_seed_minus_among_init | [-0.34876778312681117, 0.022120130565845858] | [-0.2833938137700965, -0.009365508693854675] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | icc_cross_diff_seed_init | [-0.06573594332244422, 0.3274383423696446] | [0.042374009433196066, 0.30953572212006125] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | disagree_diff_seed_minus_among | [-0.0009999999999999987, 0.11802499999999987] | [0.006999999999999998, 0.13767499999999996] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | | [init] | [-0.663, 0.038] | [0.003, 0.180] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | | [init] | [-0.258, 0.100] | [-0.330, -0.011] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | | [init] | [-0.349, 0.022] | [-0.283, -0.009] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - # | [init] | [-0.1, 11.8] | [0.7, 13.8] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - # | [init] | [-3.3, 1.4] | [-3.6, -0.4] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - # | [init] | [-0.3, 19.8] | [2.1, 20.8] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - # | [init] | [-5.5, 11.8] | [0.5, 15.8] | includes 0 | **excludes 0** |
| summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - # | [init] | [-1.3, 17.7] | [0.7, 14.3] | includes 0 | **excludes 0** |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_seed_init | [0.143, 0.218] | [0.1596666666666667, 0.22400000000000003] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_seed_minus_among | [0.0178, 0.08859999999999998] | [0.03319666666666666, 0.09580999999999995] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_seed_minus_among | [0.013999999999999997, 0.0875] | [0.020165277777777775, 0.09733333333333333] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_seed_task | [0.0825, 0.2779642857142856] | [0.07833333333333335, 0.3043333333333333] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_cross_diff_seed_init | [0.16229164333297683, 0.4179024330784034] | [0.13569445070316946, 0.37370237297758024] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_cross_diff_seed_task | [0.1799157921196506, 0.36303440333957093] | [0.21195768555398523, 0.33739036414040235] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_diff_seed_minus_among_init | [-0.34994820838957763, -0.10028174161089703] | [-0.372310476082818, -0.14863552634912156] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_diff_seed_minus_among_task | [-0.39162936533480597, -0.09328688691335202] | [-0.36581749778055106, -0.1454670553450081] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | disagree_diff_seed_init | [0.07, 0.255] | [0.07833333333333332, 0.215] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | disagree_diff_seed_minus_among | [0.012, 0.19502499999999987] | [0.019999999999999997, 0.1573333333333333] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | disagree_diff_seed_minus_among | [0.1, 0.1] | [0.085, 0.085] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | disagree_diff_seed_task | [0.16, 0.16] | [0.145, 0.14500000000000002] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | icc_cross_diff_seed_init | [-0.12475548793740492, 0.4746358760523944] | [-0.1129618601821528, 0.467449495731706] | includes 0 | includes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | icc_cross_diff_seed_task | [0.11286347954657465, 0.11286347954657468] | [0.13639070875521145, 0.13639070875521145] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | icc_diff_seed_minus_among_init | [-0.8172417949311387, -0.1305728569539925] | [-0.8101053836508327, -0.12482014520427728] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | icc_diff_seed_minus_among_task | [-0.4795278248012515, -0.4795278248012513] | [-0.45600059559261474, -0.4560005955926145] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_init | [0.005, 0.07] | [0.005, 0.04333333333333333] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_minus_among | [-0.010000000000000005, -0.010000000000000002] | [-0.01833333333333334, -0.018333333333333337] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_task | [0.03, 0.03] | [0.021666666666666664, 0.021666666666666667] | excludes 0 | excludes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed_init | [-0.01951899616591146, 0.0206361146798294] | [-0.012177763719753286, 0.7155517432339233] | includes 0 | includes 0 |
| D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed_task | [-0.0059612518628912045, -0.005961251862891197] | [0.5075757575757576, 0.5075757575757577] | excludes 0 | excludes 0 |

Files only before: `validation_gate_v1_20261119-1637.json`, `validation_v1_20261119-1637.md`

## `<AUDIT_ROOT>/results/replan` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/replan`

Directory summary: 7 files on both sides, 20416 numeric cells compared, 444 different in 7 files, largest absolute difference 21; only after: 0, only before: 1.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| S4_cross_setting.csv | 611 | 120 | 0.0328355 | 0 / 0 |
| summary.md | 864 | 113 | 21 | 0 / 0 |
| S3_reference_auroc.csv | 136 | 76 | 21 | 0 / 0 |
| S1_failure_rate.csv | 351 | 55 | 0.0133333 | 0 / 0 |
| S2_icc.csv | 350 | 48 | 0.00680614 | 0 / 0 |
| S5_stac_single.csv | 104 | 30 | 21 | 0 / 0 |
| S0_status.csv | 18000 | 2 | 0.25 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| S0_status.csv | uid=r5|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | schedule_ok=T | fc_emb0_maxabs | 0.25 | 0 | -0.25 |
| S0_status.csv | uid=r5|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | schedule_ok=T | fc_chunk0_maxabs | 0.0151367 | 0 | -0.0151367 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_matched_init_hi | 0.633333 | 0.62 | -0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init_lo | 0.06 | 0.0733333 | 0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched | 0.153333 | 0.166667 | 0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task_hi | 0.153333 | 0.166667 | 0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init_hi | 0.24 | 0.253333 | 0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task_lo | 0.153333 | 0.166667 | 0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_matched | 0.533333 | 0.52 | -0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_matched_init_lo | 0.433333 | 0.42 | -0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_matched_task_hi | 0.533333 | 0.52 | -0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_matched_task_lo | 0.533333 | 0.52 | -0.0133333 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_task_hi | 0.0957111 | 0.104556 | 0.00884444 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init_lo | 0.052 | 0.0586667 | 0.00666667 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_r10_matched_task_hi | 0.4002 | 0.395578 | -0.00462222 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_exact_init_lo | 0.444 | 0.44 | -0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact | 0.142667 | 0.146667 | 0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_exact | 0.544 | 0.54 | -0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_exact_task_hi | 0.544 | 0.54 | -0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_exact_task_lo | 0.544 | 0.54 | -0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task_hi | 0.142667 | 0.146667 | 0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task_lo | 0.142667 | 0.146667 | 0.004 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_r10_exact_init_hi | 0.64 | 0.636 | -0.004 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_matched_task_hi | 0.0566667 | 0.0600167 | 0.00335 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init_lo | -0.00936667 | -0.00666667 | 0.0027 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_r10_matched | 0.217333 | 0.214667 | -0.00266667 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched | 0.0186667 | 0.0213333 | 0.00266667 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init_hi | 0.0453333 | 0.048 | 0.00266667 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_r10_matched_init_hi | 0.254667 | 0.252 | -0.00266667 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_r10_matched_init_lo | 0.181333 | 0.178667 | -0.00266667 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init_hi | 0.233333 | 0.236 | 0.00266667 |
| S1_failure_rate.csv | scope=pooled | fail_r10_matched_task_hi | 0.43 | 0.42735 | -0.00265 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_task_hi | 0.0918289 | 0.0938889 | 0.00206 |
| S1_failure_rate.csv | scope=pooled | fail_r10_matched_task_lo | 0.194667 | 0.192667 | -0.002 |
| S1_failure_rate.csv | scope=pooled | fail_r10_matched_init_hi | 0.339333 | 0.33735 | -0.00198333 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_r10_exact_task_hi | 0.40812 | 0.406733 | -0.00138667 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_exact_task_hi | 0.04607 | 0.0474067 | 0.00133667 |
| S1_failure_rate.csv | scope=pooled | fail_r10_matched | 0.310667 | 0.309333 | -0.00133333 |
| S1_failure_rate.csv | scope=pooled | fail_r10_matched_init_lo | 0.281333 | 0.28 | -0.00133333 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_init_hi | 0.0445333 | 0.0458667 | 0.00133333 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_matched | 0.016 | 0.0173333 | 0.00133333 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_matched_init_lo | -0.00933333 | -0.008 | 0.00133333 |
| S1_failure_rate.csv | ... 15 more | | | | |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init_lo | -0.189658 | -0.196464 | -0.00680614 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_r10_matched_init_lo | 0.166069 | 0.169602 | 0.00353313 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_r10_matched_init_hi | 0.538462 | 0.541449 | 0.00298784 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_init_lo | -0.142941 | -0.140111 | 0.00283013 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_matched_init_lo | 0.333568 | 0.336324 | 0.00275592 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init_hi | 0.306426 | 0.304247 | -0.0021793 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init_hi | 0.204227 | 0.202211 | -0.00201647 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_exact_init_lo | 0.414611 | 0.416479 | 0.00186843 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched | 0.0851211 | 0.0832896 | -0.0018315 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task_hi | 0.0851211 | 0.0832896 | -0.0018315 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_r10_matched | 0.357143 | 0.358974 | 0.0018315 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task_lo | 0.0851211 | 0.0832896 | -0.0018315 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init_hi | 0.191308 | 0.189615 | -0.00169266 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init_lo | -0.150886 | -0.152545 | -0.00165937 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_exact_init_hi | 0.602754 | 0.60415 | 0.00139619 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_init_lo | -0.0831113 | -0.084087 | -0.000975662 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact | 0.0146969 | 0.0139226 | -0.000774305 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task_hi | 0.0146969 | 0.0139226 | -0.000774305 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_r10_exact | 0.427567 | 0.428341 | 0.000774305 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task_lo | 0.0146969 | 0.0139226 | -0.000774305 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_r10_exact_init_hi | 0.563998 | 0.564643 | 0.00064538 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_task_hi | 0.0388676 | 0.0382653 | -0.000602259 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_matched_init_hi | 0.559552 | 0.56015 | 0.000598346 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_task_hi | 0.136331 | 0.13575 | -0.000581177 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched | 0.05417 | 0.0535941 | -0.000575943 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_matched | 0.454762 | 0.455338 | 0.000575943 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_matched_init_hi | 0.113299 | 0.11282 | -0.000479369 |
| S2_icc.csv | scope=pooled | icc_r10_exact_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| S2_icc.csv | scope=reference r10 exact all 500 scenes | icc_r10_exact_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| S2_icc.csv | scope=pooled | icc_r10_matched_init_lo | 0.369117 | 0.368774 | -0.000342424 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact | -0.0120256 | -0.012268 | -0.000242349 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_r10_exact | 0.520957 | 0.5212 | 0.000242349 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init_lo | -0.0836657 | -0.0839012 | -0.000235515 |
| S2_icc.csv | scope=pooled | icc_r10_matched_init_hi | 0.509274 | 0.509509 | 0.000235248 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_init_hi | 0.110307 | 0.110083 | -0.000224126 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_matched | 0.0261655 | 0.0259428 | -0.000222704 |
| S2_icc.csv | scope=pooled | icc_r10_matched | 0.447779 | 0.448001 | 0.000222704 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_init_hi | 0.0657161 | 0.0655637 | -0.000152408 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_task_hi | 0.0600487 | 0.059931 | -0.000117667 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_task_lo | -0.0891892 | -0.089272 | -8.27922e-05 |
| S2_icc.csv | ... 8 more | | | | |
| S3_reference_auroc.csv | scored=reference r10 exact all scenes | pool=other exact replicates | m=1 | n_pairs | 138761 | 138782 | 21 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=other r10 matched rollouts (same seeds as r5) | m=1 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=other r10 matched rollouts (same seeds as r5) | m=2 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 exact replicates except itself | m=1 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 exact replicates except itself | m=2 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 exact replicates except itself | m=all | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=1 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | n_pairs | 39658 | 39674 | 16 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | auroc | 0.800431 | 0.799176 | -0.0012554 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | auroc | 0.800431 | 0.799176 | -0.0012554 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | init_hi | 0.832183 | 0.83124 | -0.000942914 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | init_hi | 0.832183 | 0.83124 | -0.000942914 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=all | init_lo | 0.765479 | 0.766413 | 0.000933571 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | init_hi | 0.787025 | 0.786267 | -0.000757773 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | init_hi | 0.787025 | 0.786267 | -0.000757773 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=all | init_hi | 0.834572 | 0.835324 | 0.000751929 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | task_lo | 0.746496 | 0.745771 | -0.000724441 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | task_lo | 0.746496 | 0.745771 | -0.000724441 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=other r10 matched rollouts (same seeds as r5) | m=2 | init_hi | 0.815799 | 0.816477 | 0.000678485 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=1 | init_hi | 0.770449 | 0.769819 | -0.0006301 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | auroc | 0.752078 | 0.751572 | -0.000506572 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | auroc | 0.752078 | 0.751572 | -0.000506572 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=1 | init_lo | 0.674742 | 0.675208 | 0.000466436 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | task_hi | 0.804932 | 0.804483 | -0.000448977 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | task_hi | 0.804932 | 0.804483 | -0.000448977 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | task_hi | 0.85517 | 0.854724 | -0.000446236 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | task_hi | 0.85517 | 0.854724 | -0.000446236 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | init_lo | 0.763536 | 0.763091 | -0.000444903 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | init_lo | 0.763536 | 0.763091 | -0.000444903 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 rollouts with noise seeds [4, 5] | m=1 | auroc | 0.741465 | 0.741065 | -0.000399845 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=all | auroc | 0.801969 | 0.802346 | 0.000376682 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=r10 exact replicates except itself | m=all | init_lo | 0.807944 | 0.807567 | -0.000376646 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=2 | init_lo | 0.724189 | 0.724565 | 0.000376431 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=2 | task_lo | 0.711723 | 0.711377 | -0.000345626 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 rollouts with noise seeds [4, 5] | m=all | task_lo | 0.711723 | 0.711377 | -0.000345626 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=other r10 matched rollouts (same seeds as r5) | m=2 | auroc | 0.784835 | 0.785174 | 0.000338827 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=1 | auroc | 0.702858 | 0.703192 | 0.000334468 |
| S3_reference_auroc.csv | scored=r10 matched episodes | pool=other r10 matched rollouts (same seeds as r5) | m=2 | task_lo | 0.733884 | 0.734217 | 0.000333144 |
| S3_reference_auroc.csv | scored=r5 episodes | pool=r10 exact replicates except the same noise seed | m=2 | auroc | 0.756194 | 0.75652 | 0.000325808 |
| S3_reference_auroc.csv | ... 36 more | | | | |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise_init_lo | 0.269103 | 0.236268 | -0.0328355 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_init_hi | 0.155823 | 0.126411 | -0.0294126 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_init_lo | -0.167874 | -0.193762 | -0.0258886 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among | -0.00203815 | -0.027255 | -0.0252168 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_task_hi | -0.00203815 | -0.027255 | -0.0252168 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_task_lo | -0.00203815 | -0.027255 | -0.0252168 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise | 0.425529 | 0.401086 | -0.0244425 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise_init_hi | 0.569609 | 0.549661 | -0.0199482 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise_init_hi | 0.346667 | 0.36 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise_task_lo | 0.273333 | 0.286667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among_task_lo | -0.0106667 | 0.00266667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among | -0.0106667 | 0.00266667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among_task_hi | -0.0106667 | 0.00266667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among_init_lo | -0.084 | -0.0706667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise | 0.273333 | 0.286667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise_init_lo | 0.2 | 0.213333 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise_task_hi | 0.273333 | 0.286667 | 0.0133333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among_init_hi | 0.0680333 | 0.0813333 | 0.0133 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_task_hi | 0.0320843 | 0.0196077 | -0.0124766 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init_lo | -0.150251 | -0.160233 | -0.00998182 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_noise_init_lo | 0.365879 | 0.356019 | -0.00986057 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among | -0.0480556 | -0.0572752 | -0.00921961 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_noise | 0.472902 | 0.463924 | -0.00897727 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_minus_among_init_lo | -0.259426 | -0.250734 | 0.00869223 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init_hi | 0.051938 | 0.0432621 | -0.00867585 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_noise_init_hi | 0.559753 | 0.552478 | -0.00727496 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_same_minus_among_task_lo | -0.0024 | 0.00466667 | 0.00706667 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_noise_init_hi | 0.469755 | 0.474493 | 0.00473766 |
| S4_cross_setting.csv | scope=pooled | icc_same_minus_among_init_hi | -0.0115192 | -0.0160344 | -0.00451525 |
| S4_cross_setting.csv | scope=pooled | icc_same_minus_among_init_lo | -0.129249 | -0.133752 | -0.00450373 |
| S4_cross_setting.csv | scope=pooled | icc_same_noise_init_lo | 0.342188 | 0.337879 | -0.00430895 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_noise | 0.31716 | 0.321426 | 0.00426618 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_minus_among_task_hi | -0.110407 | -0.106915 | 0.00349188 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_minus_among | -0.110407 | -0.106915 | 0.00349188 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_minus_among_task_lo | -0.110407 | -0.106915 | 0.00349188 |
| S4_cross_setting.csv | scope=pooled | icc_same_minus_among_task_hi | -0.00471803 | -0.00819071 | -0.00347268 |
| S4_cross_setting.csv | scope=pooled | icc_same_minus_among | -0.0705199 | -0.0739273 | -0.00340749 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_minus_among_init_hi | 0.11035 | 0.107017 | -0.00333333 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_noise_init_hi | 0.405 | 0.401667 | -0.00333333 |
| S4_cross_setting.csv | scope=pooled | icc_same_noise | 0.408698 | 0.405367 | -0.00333092 |
| S4_cross_setting.csv | ... 80 more | | | | |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | n_pairs | 138761 | 138782 | 21 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=same_task | cutoff=q=0.25 | n_pairs | 138761 | 138782 | 21 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | n_pairs | 39658 | 39674 | 16 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | value | 0.698565 | 0.708134 | 0.00956938 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.627273 | 0.635134 | 0.00786081 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.767457 | 0.775241 | 0.0077843 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.699881 | 0.707504 | 0.00762327 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.699881 | 0.707504 | 0.00762327 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | value | 0.747239 | 0.754601 | 0.00736196 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | value | 0.747239 | 0.754601 | 0.00736196 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.793238 | 0.800493 | 0.00725456 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.793238 | 0.800493 | 0.00725456 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.51119 | 0.515608 | 0.00441759 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.641573 | 0.64568 | 0.00410695 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | value | 0.578767 | 0.582192 | 0.00342466 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | init_hi | 0.746269 | 0.744089 | -0.00218043 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=same_task | cutoff=q=0.25 | init_hi | 0.746269 | 0.744089 | -0.00218043 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | value | 0.710935 | 0.708759 | -0.00217557 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=same_task | cutoff=q=0.25 | value | 0.710935 | 0.708759 | -0.00217557 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | init_lo | 0.670693 | 0.668544 | -0.00214878 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=same_task | cutoff=q=0.25 | init_lo | 0.670693 | 0.668544 | -0.00214878 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | value | 0.605042 | 0.606723 | 0.00168067 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | value | 0.605042 | 0.606723 | 0.00168067 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.648399 | 0.649957 | 0.00155735 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.648399 | 0.649957 | 0.00155735 |
| S5_stac_single.csv | set=r10 exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.559778 | 0.561329 | 0.00155133 |
| S5_stac_single.csv | set=r10 exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.559778 | 0.561329 | 0.00155133 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | value | 0.69827 | 0.697409 | -0.000861328 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | init_hi | 0.740567 | 0.739727 | -0.000840372 |
| S5_stac_single.csv | set=r10 matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | init_lo | 0.655 | 0.654209 | -0.000791876 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 138761 | 138782 | 21 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 138761 | 138782 | 21 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S3. Replicate reference: an episode scored by the failure fraction of other roll / table 1 | same-task pairs | 39658 | 39674 | 16 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 39658 | 39674 | 16 |
| summary.md | S4. Cross-setting: r5 outcome against r10 outcomes of the same scene / table 2 / - | - #4 | same noise - r10 among (points) | -1.1 | 0.3 | 1.4 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | r5 - r10 matched (points) | 15.3 | 16.7 | 1.4 |
| summary.md | S4. Cross-setting: r5 outcome against r10 outcomes of the same scene / table 2 / - | - #4 | r5 vs r10 same noise % | 27.3 | 28.7 | 1.4 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | fail % r10 matched | 53.3 | 52 | -1.3 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 69.9 | 70.8 | 0.9 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 62.7 | 63.5 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 76.7 | 77.5 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 74.7 | 75.5 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 70 | 70.8 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 74.7 | 75.5 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 70 | 70.8 | 0.8 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 79.3 | 80 | 0.7 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 79.3 | 80 | 0.7 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | [init] #1 | 5.2 | 5.9 | 0.7 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 51.1 | 51.6 | 0.5 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | fail % r10 exact | 54.4 | 54 | -0.4 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | r5 - r10 exact (points) | 14.3 | 14.7 | 0.4 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 64.2 | 64.6 | 0.4 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 57.9 | 58.2 | 0.3 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / - | - #4 | [init] #2 | 23.3 | 23.6 | 0.3 |
| summary.md | S4. Cross-setting: r5 outcome against r10 outcomes of the same scene / table 2 / - | - #4 | [init] #2 | 11 | 10.7 | -0.3 |
| summary.md | S4. Cross-setting: r5 outcome against r10 outcomes of the same scene / table 2 / KITCHEN/S | same noise - r10 among (points) | 1.1 | 1.4 | 0.3 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / pooled | fail % r10 matched | 31.1 | 30.9 | -0.2 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 60.5 | 60.7 | 0.2 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 64.8 | 65 | 0.2 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 60.5 | 60.7 | 0.2 |
| summary.md | S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 64.8 | 65 | 0.2 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / KITCHEN/STUDY (5 tasks | [task] #2 | 9.2 | 9.4 | 0.2 |
| summary.md | S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes) / table 1 / KITCHEN/STUDY (5 tasks | r5 - r10 matched (points) | 1.9 | 2.1 | 0.2 |
| summary.md | ... 73 more | | | | |

Interval statements that changed: 170; 65 of them are differences (the zero test applies to these only, --zero-diff-only); **1 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_same_minus_among_task | [-0.0024000000000000093, 0.028799999999999992] | [0.004666666666666661, 0.029113888888888866] | includes 0 | **excludes 0** |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_init | [-0.010940000000000005, 0.04453333333333331] | [-0.009866666666666664, 0.04586666666666665] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_task | [-0.05646222222222222, 0.09182888888888883] | [-0.05644444444444444, 0.09388888888888877] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init | [-0.009366666666666674, 0.04533333333333334] | [-0.006666666666666666, 0.048] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_task | [-0.055555555555555546, 0.09571111111111097] | [-0.055555555555555546, 0.10455555555555544] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init | [0.05199999999999999, 0.23333333333333328] | [0.05866666666666667, 0.2359999999999999] | excludes 0 | excludes 0 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task | [0.14266666666666666, 0.1426666666666667] | [0.14666666666666664, 0.14666666666666667] | excludes 0 | excludes 0 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init | [0.06000000000000001, 0.24000000000000005] | [0.07333333333333336, 0.25333333333333335] | excludes 0 | excludes 0 |
| S1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task | [0.15333333333333332, 0.15333333333333332] | [0.16666666666666663, 0.16666666666666666] | excludes 0 | excludes 0 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_exact_init | [-0.016136666666666685, 0.03053833333333331] | [-0.016138333333333334, 0.03100333333333331] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_exact_task | [-0.0302, 0.04607] | [-0.0302, 0.047406666666666625] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_matched_init | [-0.00933333333333333, 0.03933333333333334] | [-0.007999999999999998, 0.04066666666666666] | includes 0 | includes 0 |
| S1_failure_rate.csv | scope=pooled | diff_r5_minus_r10_matched_task | [-0.022666666666666665, 0.05666666666666664] | [-0.022666666666666665, 0.06001666666666656] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_init | [-0.14294130780928146, 0.1103074718269154] | [-0.14011118072366086, 0.11008334619554164] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_exact_task | [-0.08954196077533805, 0.038867557638340065] | [-0.08954196077533805, 0.0382652987265008] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_init | [-0.0836657301614249, 0.1913079608035429] | [-0.08390124475099452, 0.18961529624364973] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_r5_minus_r10_matched_task | [-0.02929939703554224, 0.13633078473886406] | [-0.02929939703554224, 0.1357496078443285] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_init | [-0.18965824319772204, 0.2042271903867802] | [-0.19646437909624864, 0.20221071920560388] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_exact_task | [0.014696915578982228, 0.01469691557898245] | [0.013922610179222639, 0.01392261017922275] | excludes 0 | excludes 0 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_init | [-0.15088566514266333, 0.3064264949579909] | [-0.15254503690495524, 0.30424719747470796] | includes 0 | includes 0 |
| S2_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_r5_minus_r10_matched_task | [0.0851211378994895, 0.08512113789948966] | [0.08328963606798756, 0.08328963606798767] | excludes 0 | excludes 0 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_init | [-0.0831113140020366, 0.06571606898512973] | [-0.08408697623663905, 0.06556366114821388] | includes 0 | includes 0 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_exact_task | [-0.08918918228716732, 0.06004870454468888] | [-0.08927197453424056, 0.059931037970658844] | includes 0 | includes 0 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_matched_init | [-0.06273694898651576, 0.11329945848094819] | [-0.06273243381854303, 0.11282008976345095] | includes 0 | includes 0 |
| S2_icc.csv | scope=pooled | diff_r5_minus_r10_matched_task | [-0.06429477382011613, 0.10651207593492847] | [-0.06429477382011613, 0.10650345406021153] | includes 0 | includes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_minus_among_init | [0.002531666666666667, 0.04673499999999999] | [0.0022, 0.04706833333333334] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_minus_among_task | [0.010118749999999998, 0.03867222222222222] | [0.009999999999999998, 0.038333333333333344] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_noise_init | [0.12465833333333332, 0.17933333333333334] | [0.12433333333333335, 0.178675] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_diff_noise_task | [0.06099166666666666, 0.2571291666666666] | [0.06099166666666666, 0.25668333333333326] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_same_minus_among_init | [-0.01386666666666667, 0.03759999999999999] | [-0.010933333333333338, 0.040799999999999996] | includes 0 | includes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_diff_minus_among_init | [-0.1937361123518683, -0.016760450426726033] | [-0.19273030579637626, -0.01616252766236695] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_diff_minus_among_task | [-0.13426721968515754, -0.04496159997681726] | [-0.13336478655454653, -0.04496159997681726] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_diff_noise_init | [0.314504782199685, 0.5077714347090275] | [0.3168019795914787, 0.5098366074437258] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init | [-0.15025139070914575, 0.05193795621436036] | [-0.16023320585403036, 0.043262103334234275] | includes 0 | includes 0 |
| S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_task | [-0.1353524359347939, 0.032084303661882196] | [-0.1353524359347939, 0.01960772246686566] | includes 0 | includes 0 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_minus_among_init | [-0.025691666666666665, 0.11034999999999989] | [-0.02733333333333333, 0.10701666666666658] | includes 0 | includes 0 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_minus_among_task | [0.039333333333333324, 0.03933333333333333] | [0.037666666666666654, 0.03766666666666666] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_noise_init | [0.24666666666666665, 0.405] | [0.245, 0.4016666666666667] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_noise_task | [0.3233333333333333, 0.3233333333333333] | [0.32166666666666666, 0.32166666666666666] | excludes 0 | excludes 0 |
| S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among_init | [-0.084, 0.06803333333333315] | [-0.07066666666666668, 0.08133333333333331] | includes 0 | includes 0 |

Files only before: `validation.md`

## `<AUDIT_ROOT>/results/review_controls` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/review_controls`

Directory summary: 12 files on both sides, 103593 numeric cells compared, 14381 different in 11 files, largest absolute difference 455; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| C6_pairs.csv | 34930 | 10539 | 455 | 70 / 70 |
| summary.md | 4177 | 1522 | 63 | 0 / 0 |
| C1_gate.csv | 1980 | 1392 | 3 | 0 / 0 |
| C2_all_five_attempts.csv | 540 | 480 | 50 | 0 / 0 |
| C6_flip_rates.csv | 480 | 168 | 1 | 0 / 0 |
| C3_gate_charged_uncharged.csv | 117 | 104 | 0.0116881 | 0 / 0 |
| C7_inner_cv_curve.csv | 90 | 75 | 0.892202 | 90 / 90 |
| C5_robustness.csv | 84 | 67 | 21 | 0 / 0 |
| C6_divergence_summary.csv | 95 | 17 | 7 | 0 / 0 |
| C4_objects_episodes.csv | 56000 | 9 | 0.00101686 | 0 / 0 |
| C4_scenes.csv | 4500 | 8 | 2 | 0 / 0 |
| C4_objects_by_task.csv | 600 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | refused_fail | 124 | 121 | -3 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 1 of 2 failed | refused_fail | 123 | 121 | -2 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | refused_succ | 83 | 85 | 2 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=ref: c1 seed-0 recording | rule=>= 1 of 2 failed | refused_fail | 123 | 121 | -2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 1 of 4 failed | refused_fail | 137 | 135 | -2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 1 of 4 failed | refused_succ | 106 | 108 | 2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 2 of 4 failed | refused_fail | 124 | 122 | -2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 2 of 4 failed | refused_succ | 59 | 61 | 2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 3 of 4 failed | refused_fail | 99 | 97 | -2 |
| C1_gate.csv | history=H4 (seeds 2-5) | decision=0.1 mm | rule=>= 3 of 4 failed | refused_succ | 35 | 37 | 2 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 1 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 1 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 1 of 2 failed | refused_succ | 84 | 85 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 2 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0 (re-run) | rule=>= 2 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | n_fail | 144 | 143 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 1 of 2 failed | n_succ | 356 | 357 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | n_fail | 144 | 143 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | n_succ | 356 | 357 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | refused_fail | 83 | 82 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=0.1 mm | rule=>= 2 of 2 failed | refused_succ | 29 | 30 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=1 mm | rule=>= 1 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=1 mm | rule=>= 1 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=1 mm | rule=>= 1 of 2 failed | refused_fail | 117 | 116 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=1 mm | rule=>= 2 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=1 mm | rule=>= 2 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=10 mm | rule=>= 1 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=10 mm | rule=>= 1 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=10 mm | rule=>= 1 of 2 failed | refused_fail | 105 | 104 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=10 mm | rule=>= 2 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=10 mm | rule=>= 2 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=3 mm | rule=>= 1 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=3 mm | rule=>= 1 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=3 mm | rule=>= 1 of 2 failed | refused_fail | 102 | 101 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=3 mm | rule=>= 2 of 2 failed | hist_fail | 319 | 318 | -1 |
| C1_gate.csv | history=H2 (seeds 2, 3) | decision=3 mm | rule=>= 2 of 2 failed | hist_succ | 681 | 682 | 1 |
| C1_gate.csv | ... 1352 more | | | | |
| C2_all_five_attempts.csv | monitor=R1 | variant=(i) monitor on all 5 | rule_3_5=R1 | k_input=- #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(i) monitor on all 5 | rule_3_5=R1 | k_input=- | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(i) monitor on all 5 | rule_3_5=R1b | k_input=- #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(i) monitor on all 5 | rule_3_5=R1b | k_input=- | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b | fail_time_total | 39550 | 39500 | -50 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(i) monitor on all 5 | rule_3_5=R1 | k_input=- #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(i) monitor on all 5 | rule_3_5=R1 | k_input=- | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(i) monitor on all 5 | rule_3_5=R1b | k_input=- #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(i) monitor on all 5 | rule_3_5=R1b | k_input=- | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b | n_succ | 1709 | 1710 | 1 |
| C2_all_five_attempts.csv | ... 440 more | | | | |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_eval_lo | 0.662327 | 0.650639 | -0.0116881 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_eval_hi | 0.787425 | 0.778853 | -0.00857254 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_eval | 0.726154 | 0.717791 | -0.00836244 |
| C3_gate_charged_uncharged.csv | rule=at least 3 of 4 failed | source=results/rep/A6_gate.csv h=4 j=3 | ft_eval_hi | 0.710526 | 0.70423 | -0.00629653 |
| C3_gate_charged_uncharged.csv | rule=at least 3 of 4 failed | source=results/rep/A6_gate.csv h=4 j=3 | ft_eval | 0.638554 | 0.63253 | -0.0060241 |
| C3_gate_charged_uncharged.csv | rule=at least 3 of 4 failed | source=results/rep/A6_gate.csv h=4 j=3 | ft_eval_lo | 0.56213 | 0.556249 | -0.0058811 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep/A6_gate.csv h=2 j=2 | sr_eval_hi | 0.068861 | 0.0647412 | -0.00411978 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval_hi | 0.068861 | 0.0647412 | -0.00411978 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval_hi | 0.068861 | 0.0647412 | -0.00411978 |
| C3_gate_charged_uncharged.csv | rule=refuse if the one earlier attempt failed (1 of 1) | source=results/rep/A6_gate.csv h= | ft_eval_lo | 0.604075 | 0.599993 | -0.00408201 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | sr_eval_lo | 0.0692592 | 0.0656929 | -0.00356631 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep/A6_gate.csv h=2 j=1 | ft_eval_lo | 0.791828 | 0.795177 | 0.00334893 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.05 perfold | ft_eval_lo | 0.791828 | 0.795177 | 0.00334893 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.1 perfold | ft_eval_lo | 0.791828 | 0.795177 | 0.00334893 |
| C3_gate_charged_uncharged.csv | rule=refuse if the one earlier attempt failed (1 of 1) | source=results/rep/A6_gate.csv h= | ft_eval | 0.666149 | 0.663043 | -0.00310559 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep/A6_gate.csv h=2 j=2 | sr_eval | 0.0494071 | 0.0464427 | -0.00296443 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval | 0.0494071 | 0.0464427 | -0.00296443 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval | 0.0494071 | 0.0464427 | -0.00296443 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep/A6_gate.csv h=2 j=2 | sr_eval_lo | 0.032446 | 0.0294985 | -0.00294747 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval_lo | 0.032446 | 0.0294985 | -0.00294747 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_eval_lo | 0.032446 | 0.0294985 | -0.00294747 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | sr_eval | 0.0948148 | 0.0919881 | -0.00282668 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_charged_lo | 0.275523 | 0.272724 | -0.00279892 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | sr_eval_hi | 0.122097 | 0.11965 | -0.00244674 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep/A6_gate.csv h=2 j=2 | sr_charged_hi | 0.0408788 | 0.0385306 | -0.00234824 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_charged_hi | 0.0408788 | 0.0385306 | -0.00234824 |
| C3_gate_charged_uncharged.csv | rule=refuse if both of two failed (2 of 2) | source=results/rep_decision/main.csv R2_j2 0. | sr_charged_hi | 0.0408788 | 0.0385306 | -0.00234824 |
| C3_gate_charged_uncharged.csv | rule=refuse if the one earlier attempt failed (1 of 1) | source=results/rep/A6_gate.csv h= | sr_eval_lo | 0.0913638 | 0.0890195 | -0.00234431 |
| C3_gate_charged_uncharged.csv | rule=refuse if the one earlier attempt failed (1 of 1) | source=results/rep/A6_gate.csv h= | ft_charged_lo | 0.498078 | 0.495911 | -0.00216695 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_charged | 0.298357 | 0.296203 | -0.00215398 |
| C3_gate_charged_uncharged.csv | rule=at least 2 of 3 failed | source=results/rep/A6_gate.csv h=3 j=2 | ft_charged_hi | 0.31936 | 0.317296 | -0.00206414 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep/A6_gate.csv h=2 j=1 | ft_eval | 0.840164 | 0.842213 | 0.00204918 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.05 perfold | ft_eval | 0.840164 | 0.842213 | 0.00204918 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.1 perfold | ft_eval | 0.840164 | 0.842213 | 0.00204918 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep/A6_gate.csv h=2 j=1 | ft_charged | 0.518331 | 0.520253 | 0.00192194 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.05 perfold | ft_charged | 0.518331 | 0.520253 | 0.00192194 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.1 perfold | ft_charged | 0.518331 | 0.520253 | 0.00192194 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep/A6_gate.csv h=2 j=1 | ft_charged_lo | 0.494098 | 0.496009 | 0.00191143 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.05 perfold | ft_charged_lo | 0.494098 | 0.496009 | 0.00191143 |
| C3_gate_charged_uncharged.csv | rule=at least 1 of 2 failed | source=results/rep_decision/main.csv R2_j1 0.1 perfold | ft_charged_lo | 0.494098 | 0.496009 | 0.00191143 |
| C3_gate_charged_uncharged.csv | ... 64 more | | | | |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | 0.0286827 | 0.0296996 | 0.00101686 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | 0.0355105 | 0.0348291 | -0.00068146 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | 0.0161173 | 0.0158799 | -0.000237465 |
| C4_objects_episodes.csv | src=c1 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | 0.0279958 | 0.0279426 | -5.32269e-05 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | 0.0279958 | 0.0279426 | -5.32269e-05 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | zmin100_minus_rest | -5.08428e-05 | 0 | 5.08428e-05 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | zmin100_minus_rest | -0.000376105 | -0.000385106 | -9.0003e-06 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | zmin100_minus_rest | -0.00114441 | -0.00115126 | -6.85453e-06 |
| C4_objects_episodes.csv | src=c4 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabin | dz_50_100 | -5.96046e-08 | -2.98023e-07 | -2.38419e-07 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail | 1 | 3 | 2 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail | 2 | 1 | -1 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail | 2 | 1 | -1 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail | 4 | 3 | -1 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail_frac | 0.2 | 0.6 | 0.4 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail_frac | 0.8 | 0.6 | -0.2 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail_frac | 0.4 | 0.2 | -0.2 |
| C4_scenes.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | abnormal_rest=False | abnor | E_fail_frac | 0.4 | 0.2 | -0.2 |
| C5_robustness.csv | variant=(i) all 500 scenes | pairs_m1 | 138761 | 138782 | 21 |
| C5_robustness.csv | variant=(i) all 500 scenes | pairs_m4 | 138761 | 138782 | 21 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | pairs_m1 | 134310 | 134331 | 21 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | pairs_m4 | 134310 | 134331 | 21 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | pairs_m1 | 86031 | 86052 | 21 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | pairs_m4 | 86031 | 86052 | 21 |
| C5_robustness.csv | variant=(iv) without both | pairs_m1 | 84347 | 84368 | 21 |
| C5_robustness.csv | variant=(iv) without both | pairs_m4 | 84347 | 84368 | 21 |
| C5_robustness.csv | variant=(i) all 500 scenes | failures | 903 | 902 | -1 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | failures | 872 | 871 | -1 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | failures | 569 | 568 | -1 |
| C5_robustness.csv | variant=(iv) without both | failures | 557 | 556 | -1 |
| C5_robustness.csv | variant=(iv) without both | icc_init_lo | 0.349571 | 0.352111 | 0.0025396 |
| C5_robustness.csv | variant=(iv) without both | icc_init_hi | 0.489446 | 0.49101 | 0.0015638 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | icc_init_lo | 0.357143 | 0.358631 | 0.00148791 |
| C5_robustness.csv | variant=(iv) without both | auc_m1_init_lo | 0.676332 | 0.677503 | 0.00117122 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | auc_m4_init_hi | 0.848418 | 0.849266 | 0.000847828 |
| C5_robustness.csv | variant=(iv) without both | auc_m1_init_hi | 0.746027 | 0.746675 | 0.00064818 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | auc_m1_init_hi | 0.747111 | 0.747702 | 0.000591008 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | auc_m4_init_lo | 0.778173 | 0.778692 | 0.000518424 |
| C5_robustness.csv | variant=(i) all 500 scenes | icc_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | icc_init_hi | 0.523937 | 0.524287 | 0.000350645 |
| C5_robustness.csv | variant=(iv) without both | auc_m4_init_hi | 0.848107 | 0.848435 | 0.000327915 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | auc_m4_init_lo | 0.807409 | 0.80773 | 0.000320475 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | auc_m1_init_lo | 0.705295 | 0.705611 | 0.000315476 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | icc_init_lo | 0.411503 | 0.411254 | -0.000248916 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | icc_init_hi | 0.492748 | 0.492977 | 0.000228377 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | auc_m1_init_lo | 0.6798 | 0.680022 | 0.000221891 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | auc_m1_init_hi | 0.761998 | 0.762215 | 0.000217545 |
| C5_robustness.csv | variant=(i) all 500 scenes | icc_task_lo | 0.412447 | 0.412655 | 0.000208058 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | icc_task_lo | 0.404868 | 0.405023 | 0.000155272 |
| C5_robustness.csv | variant=(iv) without both | icc_task_hi | 0.54801 | 0.548162 | 0.000151145 |
| C5_robustness.csv | variant=(iv) without both | icc_task_lo | 0.364748 | 0.364895 | 0.000146684 |
| C5_robustness.csv | variant=(ii) without abnormal-reset scenes | auc_m4_init_hi | 0.864007 | 0.864146 | 0.000138786 |
| C5_robustness.csv | variant=(iv) without both | icc | 0.428627 | 0.428765 | 0.000137772 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | icc | 0.433932 | 0.434067 | 0.000135226 |
| C5_robustness.csv | variant=(iii) without the 3 basket tasks | icc_task_hi | 0.546992 | 0.547127 | 0.000135161 |
| C5_robustness.csv | variant=(i) all 500 scenes | auc_m1_init_lo | 0.707693 | 0.70756 | -0.000133111 |
| C5_robustness.csv | variant=(i) all 500 scenes | auc_m4_init_lo | 0.810909 | 0.811034 | 0.000124938 |
| C5_robustness.csv | variant=(i) all 500 scenes | auc_m4_init_hi | 0.866879 | 0.867 | 0.00012105 |
| C5_robustness.csv | ... 27 more | | | | |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.05_never | 9 | 16 | 7 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | eef_step_median | 188 | 181 | -7 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | eef_never | 13 | 19 | 6 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.2_never | 13 | 18 | 5 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.2_q75 | 25.75 | 20.75 | -5 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | n | 23 | 28 | 5 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.05_q75 | 23.25 | 20.25 | -3 |
| C6_divergence_summary.csv | pair=0.1 mm | flips | 76 | 79 | 3 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.05_median | 19 | 17 | -2 |
| C6_divergence_summary.csv | pair=0.1 mm | div_call_0.2_never | 45 | 47 | 2 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.2_q25 | 14.25 | 15.25 | 1 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | flips | 1 | 0 | -1 |
| C6_divergence_summary.csv | pair=1 mm | div_call_0.2_never | 16 | 15 | -1 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.05_q25 | 14.25 | 14.75 | 0.5 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | div_call_0.2_median | 17.5 | 18 | 0.5 |
| C6_divergence_summary.csv | pair=0 re-run vs c1 (23 non-identical) | flip_rate | 0.0434783 | 0 | -0.0434783 |
| C6_divergence_summary.csv | pair=0.1 mm | flip_rate | 0.152 | 0.158 | 0.006 |
| C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls 1-9 | n | 354 | 355 | 1 |
| C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls >= 10 | n | 28 | 27 | -1 |
| C6_flip_rates.csv | level=pooled | split=div_call_0.05 | group=calls 1-9 | n | 1014 | 1015 | 1 |
| C6_flip_rates.csv | level=pooled | split=div_call_0.05 | group=calls >= 10 | n | 188 | 187 | -1 |
| C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls >= 10 | task_lo | 0 | 0.25 | 0.25 |
| C6_flip_rates.csv | level=1000 | split=scene_type | group=mixed k4 = 2 | task_hi | 0.521791 | 0.463436 | -0.0583545 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 2 | task_hi | 0.47501 | 0.418605 | -0.0564056 |
| C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls >= 10 | task_hi | 0.391304 | 0.347826 | -0.0434783 |
| C6_flip_rates.csv | level=10000 | split=scene_type | group=mixed k4 = 1 | task_hi | 0.509814 | 0.466688 | -0.0431256 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 1 | task_hi | 0.294118 | 0.326531 | 0.032413 |
| C6_flip_rates.csv | level=pooled | split=div_call_0.05 | group=calls >= 10 | task_lo | 0.0410959 | 0.0689655 | 0.0278696 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=always-fail (k4 = 4) | task_hi | 0.25 | 0.273973 | 0.0239726 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 2 | init_lo | 0.199911 | 0.176471 | -0.0234401 |
| C6_flip_rates.csv | level=1000 | split=scene_type | group=mixed k4 = 2 | init_hi | 0.553621 | 0.530628 | -0.0229928 |
| C6_flip_rates.csv | level=1000 | split=scene_type | group=mixed k4 = 2 | init_lo | 0.27268 | 0.25 | -0.0226799 |
| C6_flip_rates.csv | level=100 | split=div_call_0.05 | group=calls >= 10 | init_hi | 0.239275 | 0.260014 | 0.0207387 |
| C6_flip_rates.csv | level=1000 | split=scene_type | group=mixed k4 = 2 | flip | 0.408163 | 0.387755 | -0.0204082 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 2 | flip | 0.326531 | 0.306122 | -0.0204082 |
| C6_flip_rates.csv | level=1000 | split=div_call_0.05 | group=calls >= 10 | init_hi | 0.5 | 0.52 | 0.02 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 1 | init_hi | 0.345455 | 0.365079 | 0.0196248 |
| C6_flip_rates.csv | level=3000 | split=scene_type | group=mixed k4 = 1 | init_hi | 0.508772 | 0.489383 | -0.0193894 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 2 | init_hi | 0.463415 | 0.444444 | -0.0189702 |
| C6_flip_rates.csv | level=pooled | split=div_call_0.05 | group=calls >= 10 | init_hi | 0.262893 | 0.281772 | 0.0188782 |
| C6_flip_rates.csv | level=100 | split=div_call_0.05 | group=calls >= 10 | task_lo | 0.0441096 | 0.0629798 | 0.0188702 |
| C6_flip_rates.csv | level=100 | split=div_call_0.05 | group=calls >= 10 | flip | 0.176101 | 0.194969 | 0.0188679 |
| C6_flip_rates.csv | level=10000 | split=scene_type | group=mixed k4 = 1 | init_lo | 0.28 | 0.261522 | -0.0184783 |
| C6_flip_rates.csv | level=10000 | split=scene_type | group=mixed k4 = 1 | init_hi | 0.525424 | 0.507937 | -0.0174872 |
| C6_flip_rates.csv | level=100 | split=div_call_0.05 | group=calls >= 10 | init_lo | 0.11875 | 0.136054 | 0.0173044 |
| C6_flip_rates.csv | level=pooled | split=div_call_0.05 | group=calls >= 10 | flip | 0.196809 | 0.213904 | 0.0170952 |
| C6_flip_rates.csv | level=3000 | split=scene_type | group=mixed k4 = 1 | flip | 0.383333 | 0.366667 | -0.0166667 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 1 | flip | 0.233333 | 0.25 | 0.0166667 |
| C6_flip_rates.csv | level=10000 | split=scene_type | group=mixed k4 = 1 | flip | 0.4 | 0.383333 | -0.0166667 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=mixed k4 = 1 | init_lo | 0.132052 | 0.147541 | 0.0154887 |
| C6_flip_rates.csv | level=100 | split=scene_type | group=always-fail (k4 = 4) | init_hi | 0.219186 | 0.234571 | 0.0153846 |
| C6_flip_rates.csv | level=100 | split=div_call_0.05 | group=calls >= 10 | task_hi | 0.274029 | 0.288146 | 0.0141169 |
| C6_flip_rates.csv | level=3000 | split=first_exec_diff_tertile | group=T1 | task_lo | 0.140925 | 0.15436 | 0.0134356 |
| C6_flip_rates.csv | level=100 | split=first_exec_diff_tertile | group=T2 | init_hi | 0.205675 | 0.218935 | 0.0132601 |
| C6_flip_rates.csv | level=3000 | split=scene_type | group=mixed k4 = 1 | init_lo | 0.258621 | 0.245606 | -0.0130149 |
| C6_flip_rates.csv | level=fresh noise (delta 0 vs seeds 2-5) | split=scene_type | group=mixed k4 = 3 | init_lo | 0.416667 | 0.429481 | 0.0128145 |
| C6_flip_rates.csv | level=3000 | split=scene_type | group=mixed k4 = 1 | task_hi | 0.487195 | 0.47439 | -0.0128049 |
| C6_flip_rates.csv | ... 128 more | | | | |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #17 | eef_step | 454 | -1 | -455 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #21 | eef_step | -1 | 454 | 455 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #18 | eef_step | 285 | -1 | -286 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #22 | eef_step | -1 | 285 | 286 |
| C6_pairs.csv | pair=100 | identical=False #83 | eef_step | -1 | 273 | 274 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #16 | eef_step | 270 | -1 | -271 |
| C6_pairs.csv | pair=100 | identical=False #87 | eef_step | 243 | -1 | -244 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #23 | eef_step | 230 | -1 | -231 |
| C6_pairs.csv | pair=100 | identical=False #400 | eef_step | 393 | 169 | -224 |
| C6_pairs.csv | pair=100 | identical=False #404 | eef_step | 169 | 393 | 224 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #12 | eef_step | -1 | 203 | 204 |
| C6_pairs.csv | pair=100 | identical=False #123 | eef_step | 99 | 302 | 203 |
| C6_pairs.csv | pair=100 | identical=False #127 | eef_step | 302 | 99 | -203 |
| C6_pairs.csv | pair=100 | identical=False #17 | eef_step | -1 | 197 | 198 |
| C6_pairs.csv | pair=100 | identical=False #21 | eef_step | 197 | -1 | -198 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #3 | eef_step | -1 | 197 | 198 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #15 | eef_step | -1 | 181 | 182 |
| C6_pairs.csv | pair=100 | identical=False #280 | eef_step | 242 | 63 | -179 |
| C6_pairs.csv | pair=100 | identical=False #284 | eef_step | 63 | 242 | 179 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #9 | eef_step | 166 | -1 | -167 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #13 | eef_step | -1 | 165 | 166 |
| C6_pairs.csv | pair=100 | identical=False #209 | eef_step | 229 | 65 | -164 |
| C6_pairs.csv | pair=100 | identical=False #213 | eef_step | 65 | 229 | 164 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #7 | eef_step | 161 | -1 | -162 |
| C6_pairs.csv | pair=100 | identical=False #212 | eef_step | 211 | 50 | -161 |
| C6_pairs.csv | pair=100 | identical=False #216 | eef_step | 50 | 211 | 161 |
| C6_pairs.csv | pair=100 | identical=False #121 | eef_step | 92 | 250 | 158 |
| C6_pairs.csv | pair=100 | identical=False #125 | eef_step | 250 | 92 | -158 |
| C6_pairs.csv | pair=100 | identical=False #247 | eef_step | 68 | 226 | 158 |
| C6_pairs.csv | pair=100 | identical=False #266 | eef_step | 223 | 66 | -157 |
| C6_pairs.csv | pair=100 | identical=False #270 | eef_step | 66 | 223 | 157 |
| C6_pairs.csv | pair=100 | identical=False #290 | eef_step | 220 | 75 | -145 |
| C6_pairs.csv | pair=100 | identical=False #294 | eef_step | 75 | 220 | 145 |
| C6_pairs.csv | pair=rerun_vs_c1 | identical=False #20 | eef_step | -1 | 144 | 145 |
| C6_pairs.csv | pair=3000 | identical=False #19 | eef_step | 21 | 160 | 139 |
| C6_pairs.csv | pair=3000 | identical=False #23 | eef_step | 160 | 21 | -139 |
| C6_pairs.csv | pair=1000 | identical=False #37 | eef_step | 48 | 186 | 138 |
| C6_pairs.csv | pair=1000 | identical=False #41 | eef_step | 186 | 48 | -138 |
| C6_pairs.csv | pair=1000 | identical=False #212 | eef_step | 18 | 152 | 134 |
| C6_pairs.csv | pair=1000 | identical=False #216 | eef_step | 152 | 18 | -134 |
| C6_pairs.csv | ... 10499 more | | | | |
| C7_inner_cv_curve.csv | curve=N | x=40 | model=M3 | chosen= | task_lo | 53.0368 | 52.1446 | -0.892202 |
| C7_inner_cv_curve.csv | curve=R | x=all | model=M3 | chosen= | task_lo | 53.0368 | 52.1446 | -0.892202 |
| C7_inner_cv_curve.csv | curve=R | x=3 | model=M3 | chosen= | task_hi | 64.7481 | 64.2078 | -0.5403 |
| C7_inner_cv_curve.csv | curve=N | x=40 | model=M3 | chosen= | auroc | 59.2093 | 58.7247 | -0.484682 |
| C7_inner_cv_curve.csv | curve=R | x=all | model=M3 | chosen= | auroc | 59.2093 | 58.7247 | -0.484682 |
| C7_inner_cv_curve.csv | curve=N | x=40 | model=M3 | chosen= | init_hi | 62.8054 | 62.3427 | -0.462746 |
| C7_inner_cv_curve.csv | curve=R | x=all | model=M3 | chosen= | init_hi | 62.8054 | 62.3427 | -0.462746 |
| C7_inner_cv_curve.csv | curve=N | x=40 | model=M3 | chosen= | init_lo | 54.622 | 54.1921 | -0.429885 |
| C7_inner_cv_curve.csv | curve=R | x=all | model=M3 | chosen= | init_lo | 54.622 | 54.1921 | -0.429885 |
| C7_inner_cv_curve.csv | curve=N | x=20 | model=M3 | chosen= | task_hi | 61.8359 | 61.4336 | -0.402302 |
| C7_inner_cv_curve.csv | curve=R | x=3 | model=M3 | chosen= | init_hi | 61.7115 | 61.3245 | -0.387041 |
| C7_inner_cv_curve.csv | curve=R | x=3 | model=M3 | chosen= | auroc | 58.4703 | 58.0898 | -0.380495 |
| C7_inner_cv_curve.csv | curve=EB | x=40x1 | model=M3 | chosen= | task_hi | 61.6859 | 61.3108 | -0.375125 |
| C7_inner_cv_curve.csv | curve=R | x=1 | model=M3 | chosen= | task_hi | 61.6859 | 61.3108 | -0.375125 |
| C7_inner_cv_curve.csv | curve=R | x=3 | model=M3 | chosen= | init_lo | 54.4017 | 54.0726 | -0.329104 |
| C7_inner_cv_curve.csv | curve=R | x=seed0 | model=M3 | chosen= | task_lo | 52.5494 | 52.2463 | -0.303074 |
| C7_inner_cv_curve.csv | curve=R | x=5 | model=M3 | chosen= | task_hi | 65.157 | 64.9196 | -0.237372 |
| C7_inner_cv_curve.csv | curve=EB | x=10x4 | model=M3 | chosen= | task_hi | 57.6771 | 57.455 | -0.222172 |
| C7_inner_cv_curve.csv | curve=N | x=20 | model=M3 | chosen= | auroc | 57.4159 | 57.1975 | -0.218477 |
| C7_inner_cv_curve.csv | curve=EB | x=10x4 | model=M3 | chosen= | auroc | 54.6951 | 54.4871 | -0.207964 |
| C7_inner_cv_curve.csv | curve=EB | x=10x4 | model=M3 | chosen= | task_lo | 51.9387 | 51.7437 | -0.194986 |
| C7_inner_cv_curve.csv | curve=N | x=40 | model=M3 | chosen= | task_hi | 65.4537 | 65.2635 | -0.190181 |
| C7_inner_cv_curve.csv | curve=R | x=all | model=M3 | chosen= | task_hi | 65.4537 | 65.2635 | -0.190181 |
| C7_inner_cv_curve.csv | curve=EB | x=10x4 | model=M3 | chosen= | init_hi | 56.6497 | 56.4704 | -0.179287 |
| C7_inner_cv_curve.csv | curve=R | x=5 | model=M3 | chosen= | auroc | 59.0456 | 58.871 | -0.174603 |
| C7_inner_cv_curve.csv | curve=N | x=20 | model=M3 | chosen= | init_lo | 54.1221 | 53.9477 | -0.174375 |
| C7_inner_cv_curve.csv | curve=R | x=5 | model=M3 | chosen= | init_hi | 62.4266 | 62.2633 | -0.163282 |
| C7_inner_cv_curve.csv | curve=N | x=10 | model=M3 | chosen= | task_lo | 52.3209 | 52.1595 | -0.161369 |
| C7_inner_cv_curve.csv | curve=EB | x=20x2 | model=M3 | chosen= | task_hi | 59.6249 | 59.7813 | 0.156385 |
| C7_inner_cv_curve.csv | curve=R | x=seed0 | model=M3 | chosen= | init_lo | 52.6065 | 52.4528 | -0.153762 |
| C7_inner_cv_curve.csv | curve=R | x=2 | model=M3 | chosen= | task_lo | 52.6014 | 52.7552 | 0.153717 |
| C7_inner_cv_curve.csv | curve=R | x=3 | model=M3 | chosen= | task_lo | 52.4743 | 52.3257 | -0.148661 |
| C7_inner_cv_curve.csv | curve=R | x=seed0 | model=M3 | chosen= | auroc | 56.6529 | 56.5071 | -0.14578 |
| C7_inner_cv_curve.csv | curve=N | x=30 | model=M3 | chosen= | task_lo | 53.8485 | 53.7036 | -0.14499 |
| C7_inner_cv_curve.csv | curve=N | x=20 | model=M3 | chosen= | init_hi | 59.9962 | 59.8671 | -0.129152 |
| C7_inner_cv_curve.csv | curve=EB | x=10x4 | model=M3 | chosen= | init_lo | 52.3794 | 52.2506 | -0.128759 |
| C7_inner_cv_curve.csv | curve=EB | x=8x5 | model=M3 | chosen= | task_hi | 56.938 | 56.8127 | -0.125275 |
| C7_inner_cv_curve.csv | curve=R | x=2 | model=M3 | chosen= | task_hi | 62.8445 | 62.7243 | -0.120141 |
| C7_inner_cv_curve.csv | curve=R | x=5 | model=M3 | chosen= | init_lo | 54.7877 | 54.67 | -0.117671 |
| C7_inner_cv_curve.csv | curve=EB | x=8x5 | model=M3 | chosen= | init_lo | 51.82 | 51.7049 | -0.115086 |
| C7_inner_cv_curve.csv | ... 35 more | | | | |
| summary.md | C1. Replicate start gate under displacement / table 2 / H2 (seeds 2, 3) #2 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | C1. Replicate start gate under displacement / table 2 / H4 (seeds 2-5) #2 | same-task pairs | 3804 | 3867 | 63 |
| summary.md | C6. Divergence under displacement / table 1 / 0 re-run vs c1 (23 non-identical) | EEF > 1 cm: step #3 | 260 | 203 | -57 |
| summary.md | C1. Replicate start gate under displacement / table 2 / H2 (seeds 2, 3) | same-task pairs | 4214 | 4254 | 40 |
| summary.md | C1. Replicate start gate under displacement / table 2 / H4 (seeds 2-5) | same-task pairs | 4214 | 4254 | 40 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / N #3 | chosen model counts (fold seeds x folds  | 12 | 23 | 11 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / R #5 | chosen model counts (fold seeds x folds  | 16 | 5 | -11 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / N #3 | chosen model counts (fold seeds x folds  | 24 | 15 | -9 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #1 | attempts 3-5: saved / lost #1 | 56.3 | 47.6 | -8.7 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #5 | attempts 3-5: saved / lost #1 | 56.3 | 47.6 | -8.7 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #4 | attempts 3-5: saved / lost #1 | 54.4 | 46.4 | -8 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #9 | attempts 3-5: saved / lost #1 | 54.4 | 46.4 | -8 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 3 / 5 % #4 | evaluated saved | 54.4 | 46.4 | -8 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / EB #4 | chosen model counts (fold seeds x folds  | 31 | 23 | -8 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / EB #4 | chosen model counts (fold seeds x folds  | 19 | 27 | 8 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / R #5 | chosen model counts (fold seeds x folds  | 5 | 13 | 8 |
| summary.md | C1. Replicate start gate under displacement / table 2 / H2 (seeds 2, 3) #6 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | C1. Replicate start gate under displacement / table 2 / H4 (seeds 2-5) #6 | same-task pairs | 4261 | 4254 | -7 |
| summary.md | C6. Divergence under displacement / table 1 / 0 re-run vs c1 (23 non-identical) | EEF > 1 cm: step #1 | 188 | 181 | -7 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #1 | failing time saved % #2 | 46.3 | 40.1 | -6.2 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #5 | failing time saved % #2 | 46.3 | 40.1 | -6.2 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #1 | failing time saved % #1 | 49.7 | 43.7 | -6 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #1 | failing time saved % #3 | 53.1 | 47.1 | -6 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #5 | failing time saved % #1 | 49.7 | 43.7 | -6 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #5 | failing time saved % #3 | 53.1 | 47.1 | -6 |
| summary.md | C6. Divergence under displacement / table 1 / 0 re-run vs c1 (23 non-identical) | never | 13 | 19 | 6 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / R | chosen model counts (fold seeds x folds  | 9 | 3 | -6 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #4 | failing time saved % #1 | 48.6 | 42.9 | -5.7 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #9 | failing time saved % #1 | 48.6 | 42.9 | -5.7 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #4 | failing time saved % #2 | 44.9 | 39.4 | -5.5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #4 | failing time saved % #3 | 52.1 | 46.6 | -5.5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #9 | failing time saved % #2 | 44.9 | 39.4 | -5.5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 1 / 5 % #9 | failing time saved % #3 | 52.1 | 46.6 | -5.5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 2 / (ii-b) | Δ failing time saved #2 | 8.1 | 3.1 | -5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 2 / (ii-b) | Δ failing time saved #2 | 8.1 | 3.1 | -5 |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table 3 / 5 % #4 | charged saved | 33.6 | 28.6 | -5 |
| summary.md | C6. Divergence under displacement / table 1 / 0 re-run vs c1 (23 non-identical) | div. call thr 0.2 #3 | 26 | 21 | -5 |
| summary.md | C6. Divergence under displacement / table 1 / 0 re-run vs c1 (23 non-identical) | pairs | 23 | 28 | 5 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / N #5 | chosen model counts (fold seeds x folds  | 7 | 2 | -5 |
| summary.md | C7. Targets for the pre-execution predictor / table 3 / R #3 | chosen model counts (fold seeds x folds  | 14 | 9 | -5 |
| summary.md | ... 1482 more | | | | |

Interval statements that changed: 1210; 125 of them are differences (the zero test applies to these only, --zero-diff-only); **26 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_init | [-0.001184167718663565, 0.021637743422335827] | [0.0011874557697293322, 0.021893815184223706] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_task | [-0.004010829413912336, 0.027614031696946262] | [0.0005565044579861192, 0.02268190734121255] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_init | [0.008458688972865325, 0.03665135164013249] | [-0.0011827496072139643, 0.01870407865074726] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_task | [0.005715478653057072, 0.04338061920747281] | [-0.0033185837185481597, 0.022020065633433873] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_init | [-0.01592004612623143, 0.014269356567945398] | [0.01091248693164585, 0.036821032895739805] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_task | [-0.022742946364928872, 0.020487541260156433] | [0.010325400679941725, 0.03949849777435984] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_init | [0.016616603424279827, 0.044586181806862794] | [-1.3766519823787696e-05, 0.019814870559903667] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_task | [0.017354236782530556, 0.0472954511346248] | [-0.00154669299772392, 0.021563438387254115] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_init | [-0.001184167718663565, 0.021637743422335827] | [0.0011874557697293322, 0.021893815184223706] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_lost_task | [-0.004010829413912336, 0.027614031696946262] | [0.0005565044579861192, 0.02268190734121255] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_init | [-0.03512854149161931, -0.004624210670433408] | [-0.005319622170061339, 0.020040123996680963] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_task | [-0.041851337839425455, -0.0032684398536061672] | [-0.015534933708448636, 0.02439063552485235] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_init | [0.008458688972865325, 0.03665135164013249] | [-0.0011827496072139643, 0.01870407865074726] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_lost_task | [0.005715478653057072, 0.04338061920747281] | [-0.0033185837185481597, 0.022020065633433873] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-a) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_lost_init | [-0.023646461442400263, 0.009447068083431704] | [0.004087431418853107, 0.03653743624279864] | includes 0 | **excludes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_init | [0.016616603424279827, 0.044586181806862794] | [-1.3766519823787696e-05, 0.019814870559903667] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1b | variant=(ii-b) R1b on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=b #2 | d_lost_task | [0.017354236782530556, 0.0472954511346248] | [-0.00154669299772392, 0.021563438387254115] | excludes 0 | **includes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | -0.8 [-2.4, +0.9] [-3.0, +1.3] | +2.0 [+0.4, +3.7] [-0.4, +4.3] | includes 0 | **excludes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | -0.1 [-1.6, +1.4] [-2.3, +2.0] | +2.4 [+1.1, +3.7] [+1.0, +3.9] | includes 0 | **excludes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +1.0 [-0.1, +2.2] [-0.4, +2.8] | +1.1 [+0.1, +2.2] [+0.1, +2.3] | includes 0 | **excludes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +2.2 [+0.8, +3.7] [+0.6, +4.3] | +0.8 [-0.1, +1.9] [-0.3, +2.2] | excludes 0 | **includes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +1.0 [-0.1, +2.2] [-0.4, +2.8] | +1.1 [+0.1, +2.2] [+0.1, +2.3] | includes 0 | **excludes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +2.2 [+0.8, +3.7] [+0.6, +4.3] | +0.8 [-0.1, +1.9] [-0.3, +2.2] | excludes 0 | **includes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | -2.0 [-3.5, -0.5] [-4.2, -0.3] | +0.7 [-0.5, +2.0] [-1.6, +2.4] | excludes 0 | **includes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +3.0 [+1.7, +4.5] [+1.7, +4.7] | +0.9 [-0.0, +2.0] [-0.2, +2.2] | excludes 0 | **includes 0** |
| summary.md | C2. Like-for-like decision comparison over all five attempts of a scene / table  | Δ successes lost | +3.0 [+1.7, +4.5] [+1.7, +4.7] | +0.9 [-0.0, +2.0] [-0.2, +2.2] | excludes 0 | **includes 0** |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_saved_init | [0.03385024245853675, 0.09266946094106897] | [0.029700849827812657, 0.08927225526343757] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a #2 | d_saved_task | [0.032854053386060254, 0.09081282627918441] | [0.03361613475177302, 0.08769970818557915] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_init | [-0.02939523648075945, 0.0029173662257538247] | [-0.003642009850291559, 0.02420328570896752] | includes 0 | includes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_lost_task | [-0.03444304081588386, 0.008260002301428829] | [-0.004600787051476883, 0.03238885900199393] | includes 0 | includes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_saved_init | [0.07093160399301192, 0.1259256950324174] | [0.09827480158730155, 0.15265613738282016] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=a | d_saved_task | [0.07153506354015482, 0.1235838884312955] | [0.09758506617886659, 0.15007646603074937] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_saved_init | [0.06671740407104407, 0.12179565767053264] | [0.022808141009607104, 0.08323440311645869] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a #2 | d_saved_task | [0.06447371473714736, 0.12007131122596353] | [0.026732103599338832, 0.08441894339119299] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_saved_init | [0.10716773968809729, 0.152702808446957] | [0.12417940155836543, 0.17032978951806502] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-a) R1 on 1-2, R4 on 3-5 | rule_3_5=R4 | k_input=a | d_saved_task | [0.1051353084415584, 0.1572506865322244] | [0.12045104807911533, 0.17329771502831187] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | d_lost_init | [0.006884582892513698, 0.027630561494197847] | [0.00353294898022441, 0.02422278492422985] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | d_lost_task | [0.007316818575283874, 0.03131381892443839] | [0.0031894969994323255, 0.024876074998414117] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | d_saved_init | [0.04164468293808782, 0.09931660664436251] | [0.03825194615538624, 0.09837870005889096] | excludes 0 | excludes 0 |
| C2_all_five_attempts.csv | monitor=R1 | variant=(ii-b) R1 on 1-2, R3 on 3-5 | rule_3_5=R3 | k_input=b #2 | d_saved_task | [0.03912704584166479, 0.09969417962940971] | [0.040679574275362305, 0.09510192638235766] | excludes 0 | excludes 0 |

## `<AUDIT_ROOT>/results/sensor` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/sensor`

Directory summary: 13 files on both sides, 37726 numeric cells compared, 544 different in 12 files, largest absolute difference 4500; only after: 0, only before: 2.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| summary.md | 987 | 111 | 21 | 0 / 0 |
| N4_cross.csv | 546 | 94 | 0.0130262 | 0 / 0 |
| N2_same_noise.csv | 416 | 66 | 2 | 0 / 0 |
| N1_failure_rate.csv | 351 | 58 | 0.0133333 | 0 / 0 |
| N4_replicate_reference.csv | 80 | 50 | 21 | 0 / 0 |
| N3_icc.csv | 336 | 48 | 0.00871655 | 0 / 0 |
| c2_ranges.json | 130 | 44 | 4500 | 0 / 0 |
| N5_stac_single.csv | 84 | 30 | 21 | 0 / 0 |
| N0_status.csv | 22500 | 18 | 36 | 0 / 0 |
| N2_per_episode.csv | 12000 | 18 | 36 | 0 / 0 |
| N2_divergence.csv | 72 | 5 | 1 | 0 / 0 |
| validation.md | 224 | 2 | 3 | 0 / 0 |
| validation_gate.json | 0 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init44 | scene_identi | clean_div_call_0.2 | 47 | 11 | -36 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | scene_identi | clean_div_call_0.2 | 28 | 11 | -17 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | clean_div_call_0.2 | 15 | -1 | -16 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init24 | | clean_div_call_0.05 | 9 | 18 | 9 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 |  | clean_div_call_0.05 | 17 | 10 | -7 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 |  | clean_div_call_0.05 | 20 | 14 | -6 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49 | | clean_div_call_0.05 | 7 | 9 | 2 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | clean_div_call_0.2 | 26 | 24 | -2 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | scene_identi | clean_div_call_0.05 | 13 | 11 | -2 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init44 | scene_identi | clean_div_call_0.05 | 13 | 11 | -2 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | clean_div_call_0.2 | 16 | 15 | -1 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | clean_div_call_0.05 | 16 | 15 | -1 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init18 | scene_identi | clean_div_call_0.05 | 12 | 11 | -1 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init18 | scene_identi | clean_div_call_0.2 | 12 | 11 | -1 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | scene_identic | clean_emb0_maxabs | 0.34375 | 0.28125 | -0.0625 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | scene_identic | clean_chunk0_maxabs | 0.0493164 | 0.0395508 | -0.00976562 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | scene_identic | clean_chunk0_row0_meanabs | 0.00755317 | 0.00656711 | -0.000986057 |
| N0_status.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | scene_identic | clean_first_exec_diff | 0.00546622 | 0.0053336 | -0.00013262 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_matched_init_hi | 0.633333 | 0.62 | -0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_init_hi | 0.08 | 0.0933333 | 0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_task_lo | 0.0133333 | 0.0266667 | 0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_task_hi | 0.0133333 | 0.0266667 | 0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | 0.0133333 | 0.0266667 | 0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_init_lo | -0.06 | -0.0466667 | 0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_matched | 0.533333 | 0.52 | -0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_matched_init_lo | 0.433333 | 0.42 | -0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_matched_task_hi | 0.533333 | 0.52 | -0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_matched_task_lo | 0.533333 | 0.52 | -0.0133333 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_task_hi | 0.0209714 | 0.0266667 | 0.00569524 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_clean_matched_task_hi | 0.4002 | 0.395578 | -0.00462222 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_exact_init_lo | 0.444 | 0.44 | -0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact | 0.00266667 | 0.00666667 | 0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_task_lo | 0.00266667 | 0.00666667 | 0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_exact | 0.544 | 0.54 | -0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_exact_task_hi | 0.544 | 0.54 | -0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_exact_task_lo | 0.544 | 0.54 | -0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_task_hi | 0.00266667 | 0.00666667 | 0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_clean_exact_init_hi | 0.64 | 0.636 | -0.004 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_init_hi | 0.0653333 | 0.0680333 | 0.0027 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_clean_matched | 0.217333 | 0.214667 | -0.00266667 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | -0.004 | -0.00133333 | 0.00266667 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_init_hi | 0.02 | 0.0226667 | 0.00266667 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_init_lo | -0.0653333 | -0.0626667 | 0.00266667 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_clean_matched_init_hi | 0.254667 | 0.252 | -0.00266667 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_clean_matched_init_lo | 0.181333 | 0.178667 | -0.00266667 |
| N1_failure_rate.csv | scope=pooled | fail_clean_matched_task_hi | 0.43 | 0.42735 | -0.00265 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_init_lo | -0.0293333 | -0.0267 | 0.00263333 |
| N1_failure_rate.csv | scope=pooled | fail_clean_matched_task_lo | 0.194667 | 0.192667 | -0.002 |
| N1_failure_rate.csv | scope=pooled | fail_clean_matched_init_hi | 0.339333 | 0.33735 | -0.00198333 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | fail_clean_exact_task_hi | 0.40812 | 0.406733 | -0.00138667 |
| N1_failure_rate.csv | scope=pooled | fail_clean_matched | 0.310667 | 0.309333 | -0.00133333 |
| N1_failure_rate.csv | scope=pooled | fail_clean_matched_init_lo | 0.281333 | 0.28 | -0.00133333 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched_task_hi | 0.0153333 | 0.0166667 | 0.00133333 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched | -0.002 | -0.000666667 | 0.00133333 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_init_hi | 0.0181333 | 0.0194667 | 0.00133333 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched_init_hi | 0.0186667 | 0.02 | 0.00133333 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched_init_lo | -0.0226667 | -0.0213333 | 0.00133333 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_task_lo | -0.0386667 | -0.0377778 | 0.000888889 |
| N1_failure_rate.csv | ... 18 more | | | | |
| N2_divergence.csv | subset=all | div_0.2_never | 186 | 187 | 1 |
| N2_divergence.csv | subset=outcome same | div_0.2_never | 182 | 183 | 1 |
| N2_divergence.csv | subset=scene type: never-fail | div_0.2_never | 158 | 159 | 1 |
| N2_divergence.csv | subset=outcome same | div_0.2_q75 | 15 | 14.25 | -0.75 |
| N2_divergence.csv | subset=scene type: always-fail | div_0.2_q75 | 14.75 | 14 | -0.75 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init44 | type=always- | div_call_0.2 | 47 | 11 | -36 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | type=mixed | div_call_0.2 | 28 | 11 | -17 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | div_call_0.2 | 15 | -1 | -16 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init24 | | div_call_0.05 | 9 | 18 | 9 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 |  | div_call_0.05 | 17 | 10 | -7 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 |  | div_call_0.05 | 20 | 14 | -6 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49 | | div_call_0.05 | 7 | 9 | 2 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | div_call_0.2 | 26 | 24 | -2 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | type=mixed | div_call_0.05 | 13 | 11 | -2 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init44 | type=always- | div_call_0.05 | 13 | 11 | -2 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | div_call_0.2 | 16 | 15 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | div_call_0.05 | 16 | 15 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | type=mixed | clean_fail | 1 | 0 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init18 | type=mixed | div_call_0.05 | 12 | 11 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init18 | type=mixed | div_call_0.2 | 12 | 11 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | type=mixed | clean_fail | 1 | 0 | -1 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | type=mixed | chunk0_maxabs | 0.0493164 | 0.0395508 | -0.00976562 |
| N2_per_episode.csv | uid=c7|nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | type=mixed | first_exec_diff | 0.00546622 | 0.0053336 | -0.00013262 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | clean_failures | 163 | 161 | -2 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | clean_successes | 587 | 589 | 2 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | clean_failures | 80 | 78 | -2 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | clean_successes | 70 | 72 | 2 |
| N2_same_noise.csv | scope=pooled | clean_failures | 466 | 464 | -2 |
| N2_same_noise.csv | scope=pooled | clean_successes | 1034 | 1036 | 2 |
| N2_same_noise.csv | scope=scene type: mixed | clean_failures | 262 | 260 | -2 |
| N2_same_noise.csv | scope=scene type: mixed | clean_successes | 302 | 304 | 2 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | flips_FS | 49 | 48 | -1 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | flips_SF | 46 | 47 | 1 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | flips_FS | 21 | 20 | -1 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | flips_SF | 23 | 24 | 1 |
| N2_same_noise.csv | scope=pooled | flips_FS | 128 | 127 | -1 |
| N2_same_noise.csv | scope=pooled | flips_SF | 125 | 126 | 1 |
| N2_same_noise.csv | scope=scene type: mixed | flips_FS | 112 | 111 | -1 |
| N2_same_noise.csv | scope=scene type: mixed | flips_SF | 104 | 105 | 1 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_init_hi | 0.386667 | 0.38 | -0.00666667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_perturb_definition_init_hi | 0.400125 | 0.405 | 0.004875 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_init_hi | 0.0633333 | 0.06 | -0.00333333 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_task_hi | -8.88178e-18 | -0.00166667 | -0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh | -1.77636e-17 | -0.00166667 | -0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_task_lo | -1.44329e-17 | -0.00166667 | -0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_init_lo | -0.07 | -0.0683333 | 0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_noise_same_scenes | 0.293333 | 0.295 | 0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_noise_same_scenes_init_hi | 0.37 | 0.371667 | 0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_noise_same_scenes_init_lo | 0.22 | 0.221667 | 0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_noise_same_scenes_task_hi | 0.293333 | 0.295 | 0.00166667 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fresh_noise_same_scenes_task_lo | 0.293333 | 0.295 | 0.00166667 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_init_hi | 0.42573 | 0.424549 | -0.00118104 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_minus_fresh_init_hi | -0.0676393 | -0.068657 | -0.00101773 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_minus_fresh_init_hi | 0.0176667 | 0.0166667 | -0.001 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | fresh_perturb_definition_init_lo | 0.109 | 0.108 | -0.001 |
| N2_same_noise.csv | scope=scene type: mixed | fresh_perturb_definition_init_hi | 0.53718 | 0.538071 | 0.000891006 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_minus_fresh_task_hi | -0.0846182 | -0.0854317 | -0.000813529 |
| N2_same_noise.csv | scope=scene type: mixed | fresh_noise_same_scenes_task_hi | 0.508616 | 0.509393 | 0.000777349 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | fresh_noise_same_scenes_init_hi | 0.158667 | 0.159333 | 0.000666667 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | fresh_noise_same_scenes_task_hi | 0.227789 | 0.228367 | 0.000577778 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_minus_fresh | -0.107624 | -0.108067 | -0.000443262 |
| N2_same_noise.csv | scope=scene type: mixed | fresh_noise_same_scenes | 0.490603 | 0.491046 | 0.000443262 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_minus_fresh_task_hi | 0.00875 | 0.00833333 | -0.000416667 |
| N2_same_noise.csv | ... 26 more | | | | |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_init_hi | 0.170173 | 0.161457 | -0.00871655 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_clean_matched_init_lo | 0.166069 | 0.169602 | 0.00353313 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_init_hi | 0.239334 | 0.236249 | -0.00308591 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_clean_matched_init_hi | 0.538462 | 0.541449 | 0.00298784 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_matched_init_lo | 0.333568 | 0.336324 | 0.00275592 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_init_hi | 0.0277196 | 0.0251229 | -0.00259668 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_exact_init_lo | 0.414611 | 0.416479 | 0.00186843 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | 0.051035 | 0.0492035 | -0.0018315 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_task_hi | 0.051035 | 0.0492035 | -0.0018315 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_clean_matched | 0.357143 | 0.358974 | 0.0018315 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_task_lo | 0.051035 | 0.0492035 | -0.0018315 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_exact_init_hi | 0.602754 | 0.60415 | 0.00139619 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_task_hi | 0.0968078 | 0.0957372 | -0.00107058 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched_init_lo | -0.132042 | -0.133027 | -0.000984244 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_matched_init_hi | 0.0820822 | 0.0811325 | -0.000949691 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_init_lo | -0.199636 | -0.200484 | -0.000848229 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact | -0.0193892 | -0.0201635 | -0.000774305 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_task_hi | -0.0193892 | -0.0201635 | -0.000774305 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_clean_exact | 0.427567 | 0.428341 | 0.000774305 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_task_lo | -0.0193892 | -0.0201635 | -0.000774305 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_clean_exact_init_hi | 0.563998 | 0.564643 | 0.00064538 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_exact_init_hi | 0.0357652 | 0.0363838 | 0.000618607 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_matched_init_hi | 0.559552 | 0.56015 | 0.000598346 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | -0.0123085 | -0.0128845 | -0.000575943 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_matched | 0.454762 | 0.455338 | 0.000575943 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_init_lo | -0.133162 | -0.133725 | -0.000563278 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_task_hi | 0.0203098 | 0.0197948 | -0.000514916 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched_init_hi | 0.103228 | 0.102753 | -0.000474928 |
| N3_icc.csv | scope=pooled | icc_clean_exact_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| N3_icc.csv | scope=reference clean exact all 500 scenes | icc_clean_exact_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| N3_icc.csv | scope=pooled | icc_clean_matched_init_lo | 0.369117 | 0.368774 | -0.000342424 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_exact_init_lo | -0.0920633 | -0.0918171 | 0.000246206 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact | -0.0785042 | -0.0787465 | -0.000242349 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_exact | 0.520957 | 0.5212 | 0.000242349 |
| N3_icc.csv | scope=pooled | icc_clean_matched_init_hi | 0.509274 | 0.509509 | 0.000235248 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_matched_task_hi | 0.0514339 | 0.051205 | -0.000228919 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_matched | 0.00385148 | 0.00362877 | -0.000222704 |
| N3_icc.csv | scope=pooled | icc_clean_matched | 0.447779 | 0.448001 | 0.000222704 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_exact_task_lo | -0.0831321 | -0.083218 | -8.58386e-05 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_init_lo | -0.188583 | -0.188661 | -7.75899e-05 |
| N3_icc.csv | ... 8 more | | | | |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_init_hi | 0.143827 | 0.1308 | -0.0130262 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_minus_among_init_lo | -0.16225 | -0.154124 | 0.00812557 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise_init_lo | 0.217766 | 0.225414 | 0.00764797 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_minus_among_init_hi | 0.133757 | 0.126328 | -0.00742864 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise_init_hi | 0.583579 | 0.576755 | -0.00682416 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_noise_init_hi | 0.386667 | 0.38 | -0.00666667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_minus_among | 0.041144 | 0.0371914 | -0.00395268 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_minus_among_task_hi | 0.041144 | 0.0371914 | -0.00395268 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_minus_among_task_lo | 0.041144 | 0.0371914 | -0.00395268 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_init_lo | -0.065675 | -0.062 | 0.003675 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_noise_init_hi | 0.583201 | 0.579606 | -0.00359569 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among_init_hi | 0.00738536 | 0.00386208 | -0.00352328 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_noise_init_lo | 0.416592 | 0.420017 | 0.0034248 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init_hi | 0.1049 | 0.101552 | -0.00334737 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_minus_among_init_lo | -0.0568314 | -0.0601074 | -0.00327596 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_other_noise | 0.468711 | 0.465533 | -0.00317838 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init_lo | -0.0872751 | -0.0841931 | 0.00308201 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among_task_hi | 0.0367473 | 0.0344058 | -0.00234144 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_init_hi | 0.0273417 | 0.0293417 | 0.002 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_among_init_lo | 0.414611 | 0.416479 | 0.00186843 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_noise_init_hi | 0.549542 | 0.547808 | -0.00173326 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_noise_init_lo | 0.203333 | 0.205 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_noise_task_lo | 0.263333 | 0.265 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among | -0.0206667 | -0.019 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_task_lo | -0.0206667 | -0.019 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_task_hi | -0.0206667 | -0.019 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_noise | 0.263333 | 0.265 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_noise_init_hi | 0.325 | 0.326667 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_noise_task_hi | 0.263333 | 0.265 | 0.00166667 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_noise_init_lo | 0.369619 | 0.368053 | -0.00156645 |
| N4_cross.csv | scope=pooled | icc_other_noise_init_hi | 0.510259 | 0.508738 | -0.00152139 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among | -0.0532461 | -0.0546696 | -0.00142353 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_clean_among_init_hi | 0.602754 | 0.60415 | 0.00139619 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_noise | 0.467711 | 0.46653 | -0.00118118 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_same_noise | 0.409554 | 0.410714 | 0.0011598 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among_init_lo | -0.116121 | -0.117227 | -0.00110566 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_other_minus_among_init_lo | -0.00133667 | -0.000266667 | 0.00107 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_noise_init_hi | 0.617283 | 0.616335 | -0.000947519 |
| N4_cross.csv | scope=pooled | icc_other_minus_among_task_hi | 0.0241028 | 0.023289 | -0.000813799 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_clean_among_init_hi | 0.1528 | 0.152 | -0.0008 |
| N4_cross.csv | ... 54 more | | | | |
| N4_replicate_reference.csv | scored=reference clean exact all scenes | pool=other exact replicates | m=1 | n_pairs | 138761 | 138782 | 21 |
| N4_replicate_reference.csv | scored=reference clean exact all scenes | pool=other exact replicates | m=4 | n_pairs | 138761 | 138782 | 21 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=1 | n_pairs | 39658 | 39674 | 16 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=2 | n_pairs | 39658 | 39674 | 16 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | n_pairs | 39658 | 39674 | 16 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=all | n_pairs | 39658 | 39674 | 16 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=all | init_lo | 0.805355 | 0.804886 | -0.000469513 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | init_lo | 0.801592 | 0.801188 | -0.00040385 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | init_hi | 0.863794 | 0.863408 | -0.000386693 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=all | init_lo | 0.807944 | 0.807567 | -0.000376646 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=1 | init_lo | 0.700398 | 0.700041 | -0.000357752 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=1 | init_hi | 0.756122 | 0.755822 | -0.000300306 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=2 | auroc | 0.788577 | 0.788298 | -0.000278387 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=4 | auroc | 0.832045 | 0.831768 | -0.000277337 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=all | auroc | 0.838237 | 0.83796 | -0.000277337 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=4 | init_hi | 0.85815 | 0.857895 | -0.000254983 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=1 | auroc | 0.729883 | 0.729669 | -0.000214306 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=2 | auroc | 0.79603 | 0.795858 | -0.000171896 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=all | task_hi | 0.896357 | 0.896205 | -0.000152036 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=4 | task_lo | 0.772903 | 0.772756 | -0.000146571 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=1 | auroc | 0.735997 | 0.735852 | -0.000145585 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=all | auroc | 0.845958 | 0.845818 | -0.00013952 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=2 | task_lo | 0.748846 | 0.748707 | -0.00013933 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | auroc | 0.839249 | 0.839112 | -0.000136814 |
| N4_replicate_reference.csv | scored=reference clean exact all scenes | pool=other exact replicates | m=1 | init_lo | 0.707693 | 0.70756 | -0.000133111 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=all | init_hi | 0.863636 | 0.863762 | 0.000125629 |
| N4_replicate_reference.csv | scored=reference clean exact all scenes | pool=other exact replicates | m=4 | init_lo | 0.810909 | 0.811034 | 0.000124938 |
| N4_replicate_reference.csv | scored=reference clean exact all scenes | pool=other exact replicates | m=4 | init_hi | 0.866879 | 0.867 | 0.00012105 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=2 | init_hi | 0.822852 | 0.822733 | -0.000118235 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | task_lo | 0.788504 | 0.788391 | -0.00011313 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=1 | task_lo | 0.69224 | 0.692127 | -0.000112899 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=1 | task_lo | 0.679795 | 0.679688 | -0.000106715 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=1 | task_hi | 0.783598 | 0.783503 | -9.45282e-05 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=1 | init_lo | 0.703464 | 0.703552 | 8.79286e-05 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=2 | init_lo | 0.756635 | 0.75655 | -8.44804e-05 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=2 | init_lo | 0.76092 | 0.760848 | -7.12205e-05 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=4 | task_hi | 0.889932 | 0.889865 | -6.69177e-05 |
| N4_replicate_reference.csv | scored=noisy episodes | pool=clean exact replicates, other seeds | m=4 | init_lo | 0.799107 | 0.799041 | -6.64518e-05 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=all | task_hi | 0.895927 | 0.895864 | -6.31826e-05 |
| N4_replicate_reference.csv | scored=clean matched episodes | pool=clean exact replicates, other seeds | m=all | task_lo | 0.796378 | 0.796317 | -6.15892e-05 |
| N4_replicate_reference.csv | ... 10 more | | | | |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | n_pairs | 138761 | 138782 | 21 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=same_task | cutoff=q=0.25 | n_pairs | 138761 | 138782 | 21 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | n_pairs | 39658 | 39674 | 16 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | value | 0.698565 | 0.708134 | 0.00956938 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.627273 | 0.635134 | 0.00786081 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.767457 | 0.775241 | 0.0077843 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.699881 | 0.707504 | 0.00762327 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | init_lo | 0.699881 | 0.707504 | 0.00762327 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | value | 0.747239 | 0.754601 | 0.00736196 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | value | 0.747239 | 0.754601 | 0.00736196 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.793238 | 0.800493 | 0.00725456 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.50 | init_hi | 0.793238 | 0.800493 | 0.00725456 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.51119 | 0.515608 | 0.00441759 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.641573 | 0.64568 | 0.00410695 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=matched_pairs | cutoff=q=0.25 | value | 0.578767 | 0.582192 | 0.00342466 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | init_hi | 0.746269 | 0.744089 | -0.00218043 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=same_task | cutoff=q=0.25 | init_hi | 0.746269 | 0.744089 | -0.00218043 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | value | 0.710935 | 0.708759 | -0.00217557 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=same_task | cutoff=q=0.25 | value | 0.710935 | 0.708759 | -0.00217557 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=same_task | cutoff=q=0.25 | init_lo | 0.670693 | 0.668544 | -0.00214878 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=same_task | cutoff=q=0.25 | init_lo | 0.670693 | 0.668544 | -0.00214878 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | value | 0.605042 | 0.606723 | 0.00168067 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | value | 0.605042 | 0.606723 | 0.00168067 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.648399 | 0.649957 | 0.00155735 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | init_hi | 0.648399 | 0.649957 | 0.00155735 |
| N5_stac_single.csv | set=clean exact (all 500 scenes; reference) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.559778 | 0.561329 | 0.00155133 |
| N5_stac_single.csv | set=clean exact (same scenes) | kind=matched_pairs | cutoff=q=0.25 | init_lo | 0.559778 | 0.561329 | 0.00155133 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | value | 0.69827 | 0.697409 | -0.000861328 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | init_hi | 0.740567 | 0.739727 | -0.000840372 |
| N5_stac_single.csv | set=clean matched (same cells and seeds) | kind=same_task | cutoff=q=0.25 | init_lo | 0.655 | 0.654209 | -0.000791876 |
| c2_ranges.json | pct.chunks | n_values | 2.01909e+07 | 2.01864e+07 | -4500 |
| c2_ranges.json | pct.chunks_env | n_values | 2.01909e+07 | 2.01864e+07 | -4500 |
| c2_ranges.json | pct.action | n_values | 667116 | 666986 | -130 |
| c2_ranges.json | action | min[1] | -0.922558 | -0.93555 | -0.0129923 |
| c2_ranges.json | pct.action | bound_lo[1] | -1.32112 | -1.32418 | -0.00306296 |
| c2_ranges.json | pct.action | q001[1] | -0.875459 | -0.877906 | -0.00244772 |
| c2_ranges.json | pct.chunks | bound_hi[2] | 3.5896 | 3.59204 | 0.00244141 |
| c2_ranges.json | pct.chunks | q9999[2] | 2.5 | 2.50195 | 0.00195312 |
| c2_ranges.json | pct.action | bound_hi[1] | 1.35284 | 1.35346 | 0.000628233 |
| c2_ranges.json | pct.chunks_env | bound_lo[1] | -1.31921 | -1.31982 | -0.000610352 |
| c2_ranges.json | pct.chunks | bound_lo[2] | -2.948 | -2.94849 | -0.000488281 |
| c2_ranges.json | pct.chunks_env | q001[1] | -0.874512 | -0.875 | -0.000488281 |
| c2_ranges.json | pct.action | bound_lo[6] | -1.61757 | -1.61796 | -0.000389457 |
| c2_ranges.json | pct.action | q001[6] | -1.08157 | -1.08187 | -0.000309229 |
| c2_ranges.json | pct.chunks_env | bound_hi[5] | 0.569885 | 0.56958 | -0.000305176 |
| c2_ranges.json | pct.chunks_env | q9999[5] | 0.390625 | 0.390381 | -0.000244141 |
| c2_ranges.json | pct.chunks_env | bound_hi[3] | 0.28775 | 0.287903 | 0.000152588 |
| c2_ranges.json | pct.chunks_env | bound_hi[1] | 1.349 | 1.34912 | 0.00012207 |
| c2_ranges.json | pct.chunks_env | q9999[3] | 0.19873 | 0.198853 | 0.00012207 |
| c2_ranges.json | pct.action | bound_hi[6] | 1.59846 | 1.59855 | 9.17912e-05 |
| c2_ranges.json | pct.chunks_env | bound_lo[5] | -0.505676 | -0.505615 | 6.10352e-05 |
| c2_ranges.json | pct.chunks_env | bound_lo[3] | -0.246368 | -0.246399 | -3.05176e-05 |
| c2_ranges.json | pct.action | bound_hi[2] | 1.50013 | 1.50016 | 2.41995e-05 |
| c2_ranges.json | pct.action | bound_lo[2] | -1.35811 | -1.35813 | -1.97887e-05 |
| c2_ranges.json | pct.action | bound_hi[3] | 0.288518 | 0.288537 | 1.88351e-05 |
| c2_ranges.json | pct.action | q9999[2] | 1.02376 | 1.02378 | 1.69277e-05 |
| c2_ranges.json | pct.action | q9999[3] | 0.201457 | 0.201472 | 1.50502e-05 |
| c2_ranges.json | pct.action | q9999[1] | 0.907177 | 0.90719 | 1.30534e-05 |
| c2_ranges.json | pct.action | q001[2] | -0.881737 | -0.881749 | -1.24574e-05 |
| c2_ranges.json | pct.action | q9999[6] | 1.06246 | 1.06247 | 1.15633e-05 |
| c2_ranges.json | pct.action | bound_hi[0] | 1.42985 | 1.42986 | 9.89437e-06 |
| c2_ranges.json | pct.action | q9999[0] | 0.97568 | 0.975688 | 7.80821e-06 |
| c2_ranges.json | pct.action | bound_hi[5] | 0.571694 | 0.571699 | 4.76837e-06 |
| c2_ranges.json | pct.action | bound_lo[5] | -0.513608 | -0.513612 | -3.99351e-06 |
| c2_ranges.json | pct.action | bound_lo[3] | -0.233851 | -0.233855 | -3.96371e-06 |
| c2_ranges.json | pct.action | q9999[5] | 0.390811 | 0.390814 | 3.30806e-06 |
| c2_ranges.json | pct.action | bound_lo[4] | -0.259609 | -0.259612 | -2.98023e-06 |
| c2_ranges.json | pct.action | bound_lo[0] | -1.29519 | -1.2952 | -2.86102e-06 |
| c2_ranges.json | pct.action | bound_hi[4] | 0.282572 | 0.282574 | 2.563e-06 |
| c2_ranges.json | pct.action | q001[5] | -0.332725 | -0.332727 | -2.5332e-06 |
| c2_ranges.json | ... 4 more | | | | |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 138761 | 138782 | 21 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 138761 | 138782 | 21 |
| summary.md | N4. Noisy outcome against clean outcomes of the same scene / table 3 / clean matched episo | same-task pairs | 39658 | 39674 | 16 |
| summary.md | N4. Noisy outcome against clean outcomes of the same scene / table 3 / clean matched episo | same-task pairs | 39658 | 39674 | 16 |
| summary.md | N4. Noisy outcome against clean outcomes of the same scene / table 3 / clean matched episo | same-task pairs | 39658 | 39674 | 16 |
| summary.md | N4. Noisy outcome against clean outcomes of the same scene / table 3 / clean matched episo | same-task pairs | 39658 | 39674 | 16 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | pairs | 39658 | 39674 | 16 |
| summary.md | N1. Failure rate, noisy vs clean (same scenes) / table 1 / - | - #4 | noisy - clean matched (points) | 1.3 | 2.7 | 1.4 |
| summary.md | N1. Failure rate, noisy vs clean (same scenes) / table 1 / - | - #4 | fail % clean matched | 53.3 | 52 | -1.3 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #1 | 23 | 24 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #2 | 21 | 20 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #1 | 46 | 47 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #2 | 49 | 48 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #1 | 125 | 126 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #2 | 128 | 127 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #1 | 104 | 105 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | flips S->F / F->S #2 | 112 | 111 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 2 | never | 186 | 187 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 2 | div. call thr 0.2 #3 | 15 | 14 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 2 | never | 182 | 183 | 1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 2 | div. call thr 0.2 #3 | 15 | 14 | -1 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 2 | never | 158 | 159 | 1 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 69.9 | 70.8 | 0.9 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 74.7 | 75.5 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 70 | 70.8 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 62.7 | 63.5 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 76.7 | 77.5 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 74.7 | 75.5 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 70 | 70.8 | 0.8 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 79.3 | 80 | 0.7 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 79.3 | 80 | 0.7 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | S->F % of clean succ. / F->S % of clean  | 26.2 | 25.6 | -0.6 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | [init] #2 | 40 | 40.5 | 0.5 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #1 | 51.1 | 51.6 | 0.5 |
| summary.md | N1. Failure rate, noisy vs clean (same scenes) / table 1 / - | - #4 | noisy - clean exact (points) | 0.3 | 0.7 | 0.4 |
| summary.md | N4. Noisy outcome against clean outcomes of the same scene / table 2 / - #4 | [init] #1 | -6.6 | -6.2 | 0.4 |
| summary.md | N1. Failure rate, noisy vs clean (same scenes) / table 1 / - | - #4 | fail % clean exact | 54.4 | 54 | -0.4 |
| summary.md | N2. Same noise seed: noisy outcome against the clean outcome with the same noise / table 1 | S->F % of clean succ. / F->S % of clean  | 32.9 | 33.3 | 0.4 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | [init] #2 | 64.2 | 64.6 | 0.4 |
| summary.md | N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on / table 1 | AUROC / share % | 57.9 | 58.2 | 0.3 |
| summary.md | ... 71 more | | | | |
| validation.md | (a) sd = 0 through the new code path vs the campaign-2 recording: PASS (6 of 6 i / table 1 | episode | 5 | 2 | -3 |
| validation.md | (a) sd = 0 through the new code path vs the campaign-2 recording: PASS (6 of 6 i / table 1 | episode | 2 | 5 | 3 |

Interval statements that changed: 166; 68 of them are differences (the zero test applies to these only, --zero-diff-only); **0 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_i | [-0.028800000000000006, 0.018133333333333324] | [-0.02827333333333335, 0.019466666666666653] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_t | [-0.03866666666666667, 0.01999999999999999] | [-0.037777777777777806, 0.020666666666666653] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | [-0.02933333333333334, 0.020000000000000004] | [-0.02670000000000001, 0.02266666666666667] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | [-0.03206666666666667, 0.020971428571428558] | [-0.03206666666666666, 0.02666666666666667] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_i | [-0.06533333333333335, 0.06533333333333331] | [-0.06266666666666669, 0.06803333333333314] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_t | [0.0026666666666666453, 0.002666666666666652] | [0.006666666666666649, 0.006666666666666651] | excludes 0 | excludes 0 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | [-0.05999999999999999, 0.08] | [-0.04666666666666666, 0.09333333333333334] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | [0.013333333333333332, 0.013333333333333334] | [0.02666666666666667, 0.02666666666666667] | excludes 0 | excludes 0 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_exact_i | [-0.03020166666666667, 0.007533333333333328] | [-0.029470000000000007, 0.007933333333333317] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_exact_t | [-0.02993500000000001, 0.007533333333333324] | [-0.029666666666666675, 0.008066666666666663] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched | [-0.022666666666666658, 0.01866666666666667] | [-0.021333333333333336, 0.02] | includes 0 | includes 0 |
| N1_failure_rate.csv | scope=pooled | diff_noisy_minus_clean_matched | [-0.019999999999999983, 0.01533333333333333] | [-0.01933333333333333, 0.01666666666666667] | includes 0 | includes 0 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_minus_fresh_init | [-0.029333333333333336, 0.01766666666666666] | [-0.02900000000000001, 0.016666666666666653] | includes 0 | includes 0 |
| N2_same_noise.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_minus_fresh_task | [-0.025, 0.008749999999999985] | [-0.025, 0.008333333333333321] | includes 0 | includes 0 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_init | [-0.07, 0.06333333333333332] | [-0.06833333333333334, 0.059999999999999984] | includes 0 | includes 0 |
| N2_same_noise.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_minus_fresh_task | [-1.4432899320127036e-17, -8.881784197001253e-18] | [-0.0016666666666666817, -0.0016666666666666785] | excludes 0 | excludes 0 |
| N2_same_noise.csv | scope=pooled | disagree_minus_fresh_init | [-0.034100000000000005, 0.002334999999999988] | [-0.03393416666666669, 0.0023349999999999803] | includes 0 | includes 0 |
| N2_same_noise.csv | scope=pooled | disagree_minus_fresh_task | [-0.02713416666666667, -0.00429916666666668] | [-0.027300000000000005, -0.004599166666666675] | excludes 0 | excludes 0 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_minus_fresh_init | [-0.14822234954587898, -0.06763927954773319] | [-0.14845377166442558, -0.06865700663889614] | excludes 0 | excludes 0 |
| N2_same_noise.csv | scope=scene type: mixed | disagree_minus_fresh_task | [-0.1407072246565483, -0.08461818403741396] | [-0.14094338247542892, -0.085431712962963] | excludes 0 | excludes 0 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_i | [-0.18858327780996142, 0.02771959190426048] | [-0.18866086769282064, 0.025122912297500917] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_exact_t | [-0.19875724003584425, 0.0203097647903241] | [-0.19875724003584425, 0.01979484837689372] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | [-0.13316159069753325, 0.10322815888426491] | [-0.13372486899793448, 0.10275323111289558] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN/STUDY (5 tasks) | diff_noisy_minus_clean_matched | [-0.12330657911714826, 0.096807797075881] | [-0.12330657911714826, 0.0957372139815637] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_i | [-0.199635786605762, 0.17017331253168574] | [-0.20048401573729083, 0.16145676252459185] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_exact_t | [-0.01938917415489949, -0.019389174154899325] | [-0.02016347955465908, -0.020163479554659025] | excludes 0 | excludes 0 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | [-0.13204231427615654, 0.23933447870557578] | [-0.1330265586280727, 0.23624857235054547] | includes 0 | includes 0 |
| N3_icc.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | diff_noisy_minus_clean_matched | [0.05103504816560778, 0.05103504816560789] | [0.04920354633410584, 0.049203546334105897] | excludes 0 | excludes 0 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_exact_i | [-0.09206331208891087, 0.03576516743776243] | [-0.09181710604948128, 0.03638377394184384] | includes 0 | includes 0 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_exact_t | [-0.08313214559286956, 0.02298184238096182] | [-0.08321798417156463, 0.022906101976653877] | includes 0 | includes 0 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_matched | [-0.06928927745095159, 0.082082153732371] | [-0.06924039856116639, 0.08113246254742199] | includes 0 | includes 0 |
| N3_icc.csv | scope=pooled | diff_noisy_minus_clean_matched | [-0.04860254176137132, 0.05143394952016312] | [-0.04860254176137132, 0.0512050304325978] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_other_minus_among_ini | [-0.0013366666666666685, 0.03206666666666667] | [-0.00026666666666666435, 0.03186833333333334] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_other_minus_among_tas | [-0.011416666666666665, 0.049000000000000016] | [-0.011, 0.049000000000000016] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among_init | [-0.1161209708623362, 0.007385357171423494] | [-0.11722662794854535, 0.003862078853746527] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_other_minus_among_task | [-0.1677748766186648, 0.03674728197013433] | [-0.1677748766186648, 0.034405841515410596] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_init | [-0.08727508318178887, 0.10489950136419948] | [-0.08419307321953602, 0.10155212750690816] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN/STUDY (5 tasks) | icc_same_minus_among_task | [-0.03594728968129507, 0.12753174586319527] | [-0.035817856593582886, 0.12753174586319527] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_ini | [-0.065675, 0.027341666666666625] | [-0.062, 0.029341666666666624] | includes 0 | includes 0 |
| N4_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_other_minus_among_tas | [-0.02066666666666667, -0.020666666666666663] | [-0.019000000000000003, -0.019] | excludes 0 | excludes 0 |

Files only before: `validation_gate_v1_20261119-1637.json`, `validation_v1_20261119-1637.md`

