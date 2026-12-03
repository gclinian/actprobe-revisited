**Read first.** `results/rep` is FINAL after stage S-B (campaign-1 LIBERO-10 1,000 of 1,000 keys + campaign 2 2,000 of 2,000, valid sets). `results/own` is PARTIAL: campaign 1 had 2,634 of 4,000 keys (LIBERO-10 complete, the other three suites not); every table there carries a PARTIAL first line / json key and is overwritten by stage S-C1, so its differences below are mostly the missing episodes, not GPU effects. Zero crossings are flagged for difference rows only (--zero-diff-only); full interval listings: compare_S-B_intervals_<dir>.csv. Headline table: headline_S-B.md.

# Comparison after stage S-B (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-20 07:31:52 by scripts/g0b_rebuild.sh; commit 2b14205; failed steps 0; steps: B01 B02 B03 B04 B05 B06 B07 B08 B09 B10 B11 B12 B14 B15 B16 B17 B20

## `<AUDIT_ROOT>/results/own` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/own`

Directory summary: 45 files on both sides, 150204 numeric cells compared, 87164 different in 38 files, largest absolute difference 1.04892e+06; only after: 0, only before: 35.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| twins_bootstrap.csv | 33348 | 20110 | 2000 | 0 / 40593 |
| audit/dataset/audit_eps.json | 23706 | 18176 | 31571 | 0 / 12294 |
| failure_types_t5_event_aligned.csv | 13377 | 8446 | 131 | 0 / 3822 |
| failure_types.md | 9601 | 7104 | 19026 | 90 / 1094 |
| twins.csv | 10080 | 7083 | 2388 | 0 / 24864 |
| failure_types_t4_auroc.csv | 8750 | 6984 | 19026 | 0 / 2500 |
| twins.md | 6663 | 4680 | 120 | 21 / 8516 |
| failure_types_t6_lead_time.csv | 5040 | 4047 | 1146 | 0 / 1080 |
| descriptives_v1.json | 2745 | 2701 | 1.04892e+06 | 395 / 0 |
| failure_types_t6_band_lead_time.csv | 2080 | 1422 | 153 | 0 / 320 |
| failure_types_twins.md | 1172 | 969 | 400 | 48 / 246 |
| failure_types_t6_band_clock_reference.csv | 1040 | 803 | 153 | 0 / 160 |
| failure_types_twins_b3_twin_auroc.csv | 560 | 512 | 120 | 0 / 160 |
| labels_v1.md | 1017 | 507 | 85940 | 218 / 73 |
| failure_types_twins_b4_event_aligned.csv | 770 | 486 | 99 | 0 / 220 |
| failure_types_t6c_pre_event_vs_chance.csv | 504 | 432 | 145 | 0 / 0 |
| labels_v3.md | 1245 | 430 | 60879 | 57 / 77 |
| labels_v2.md | 1204 | 407 | 60879 | 66 / 86 |
| repeatability.md | 417 | 301 | 23340 | 0 / 88 |
| repeatability.csv | 936 | 277 | 23340 | 0 / 396 |
| audit/counts.md | 421 | 254 | 1366 | 0 / 0 |
| descriptives_v1.md | 268 | 197 | 654 | 669 / 315 |
| failure_types_t6_band_false_alarms.csv | 150 | 140 | 1146 | 0 / 0 |
| task_stats_v2.json | 400 | 139 | 91 | 0 / 0 |
| task_stats_v3.json | 400 | 139 | 91 | 0 / 0 |
| task_stats_v1.json | 263 | 133 | 135 | 49 / 0 |
| failure_types_labelchecks.md | 242 | 111 | 1148 | 1 / 7 |
| failure_types_counts.csv | 45 | 39 | 1366 | 0 / 10 |
| audit/dataset/manifest.json | 36 | 24 | 71239 | 0 / 0 |
| failure_types_twins_b1_confusion_merged.csv | 36 | 21 | 44 | 0 / 28 |
| twin_identity.json | 22 | 14 | 1086 | 0 / 0 |
| audit/dataset/episodes.csv | 15798 | 13 | 60 | 6 / 8202 |
| audit/taskid_all40.json | 226 | 13 | 1366 | 0 / 0 |
| audit/taskid_libero_goal.json | 76 | 13 | 450 | 0 / 0 |
| audit/taskid_libero_object.json | 76 | 13 | 480 | 0 / 0 |
| audit/taskid_libero_spatial.json | 76 | 13 | 436 | 0 / 0 |
| audit/dataset/audit_info.json | 25 | 7 | 1366 | 0 / 0 |
| twin_pairs.csv | 7304 | 4 | 6 | 8 / 8696 |
| audit/dataset/extra/failed.json | 0 | 0 | 0 | 0 / 0 |
| audit/dataset/failed_loads.json | 0 | 0 | 0 | 0 / 0 |
| audit/taskid_libero_10.json | 76 | 0 | 0 | 0 / 0 |
| failure_types_t2_events.csv | 9 | 0 | 0 | 72 / 99 |
| failure_types_t6b_calibrated.csv | 0 | 0 | 0 | 540 / 540 |
| failure_types_twins_b1_confusion_raw.csv | 0 | 0 | 0 | 132 / 144 |
| failure_types_twins_b2_types.csv | 0 | 0 | 0 | 10 / 10 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| audit/counts.md | Per suite / table 1 / all | episodes | 4000 | 2634 | -1366 |
| audit/counts.md | Per suite / table 1 / all | successes | 3278 | 2130 | -1148 |
| audit/counts.md | Per suite / table 1 / all | init states with both seeds | 2000 | 914 | -1086 |
| audit/counts.md | Per suite / table 1 / all | seed 0 | 2000 | 1304 | -696 |
| audit/counts.md | Per suite / table 1 / all | seed 1 | 2000 | 1330 | -670 |
| audit/counts.md | Per suite / table 1 / libero_object | episodes | 1000 | 520 | -480 |
| audit/counts.md | Per suite / table 1 / libero_goal | episodes | 1000 | 550 | -450 |
| audit/counts.md | Per suite / table 1 / libero_object | successes | 930 | 487 | -443 |
| audit/counts.md | Per suite / table 1 / libero_spatial | episodes | 1000 | 564 | -436 |
| audit/counts.md | Per suite / table 1 / libero_object | init states with both seeds | 500 | 100 | -400 |
| audit/counts.md | Per suite / table 1 / libero_goal | successes | 876 | 492 | -384 |
| audit/counts.md | Per suite / table 1 / libero_spatial | init states with both seeds | 500 | 144 | -356 |
| audit/counts.md | Per suite / table 1 / libero_goal | init states with both seeds | 500 | 170 | -330 |
| audit/counts.md | Per suite / table 1 / libero_spatial | successes | 785 | 463 | -322 |
| audit/counts.md | Per suite / table 1 / libero_object | seed 0 | 500 | 250 | -250 |
| audit/counts.md | Per suite / table 1 / libero_goal | seed 1 | 500 | 270 | -230 |
| audit/counts.md | Per suite / table 1 / libero_object | seed 1 | 500 | 270 | -230 |
| audit/counts.md | Per suite / table 1 / libero_spatial | seed 0 | 500 | 274 | -226 |
| audit/counts.md | Per suite / table 1 / libero_goal | seed 0 | 500 | 280 | -220 |
| audit/counts.md | Per suite / table 1 / all | failures | 722 | 504 | -218 |
| audit/counts.md | Per suite / table 1 / libero_spatial | seed 1 | 500 | 290 | -210 |
| audit/counts.md | Per suite / table 1 / libero_spatial | failures | 215 | 101 | -114 |
| audit/counts.md | Per task / table 1 / libero_goal | open_the_top_drawer_and_put_the_bowl_inside | episodes | 100 | 30 | -70 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_chocolate_pudding_and_place_it_in_the_bas | episodes | 100 | 30 | -70 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_wooden_cabinet_and_pla | episodes | 100 | 30 | -70 |
| audit/counts.md | Per suite / table 1 / libero_goal | failures | 124 | 58 | -66 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_bowl_on_the_stove | episodes | 100 | 40 | -60 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_the_rack | episodes | 100 | 40 | -60 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_bbq_sauce_and_place_it_in_the_basket | episodes | 100 | 40 | -60 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_chocolate_pudding_and_place_it_in_the_bas | successes | 86 | 26 | -60 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_ketchup_and_place_it_in_the_basket | episodes | 100 | 40 | -60 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_bowl_on_the_stove | successes | 97 | 39 | -58 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_bbq_sauce_and_place_it_in_the_basket | successes | 97 | 39 | -58 |
| audit/counts.md | Per task / table 1 / libero_object | pick_up_the_ketchup_and_place_it_in_the_basket | successes | 93 | 37 | -56 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_on_the_wooden_cabinet_and_pla | successes | 83 | 27 | -56 |
| audit/counts.md | Per task / table 1 / libero_spatial | pick_up_the_black_bowl_next_to_the_cookie_box_and_pl | episodes | 100 | 46 | -54 |
| audit/counts.md | Per task / table 1 / libero_goal | open_the_top_drawer_and_put_the_bowl_inside | successes | 78 | 25 | -53 |
| audit/counts.md | Per task / table 1 / libero_goal | push_the_plate_to_the_front_of_the_stove | episodes | 100 | 50 | -50 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_cream_cheese_in_the_bowl | episodes | 100 | 50 | -50 |
| audit/counts.md | Per task / table 1 / libero_goal | put_the_wine_bottle_on_top_of_the_cabinet | episodes | 100 | 50 | -50 |
| audit/counts.md | ... 214 more | | | | |
| audit/dataset/audit_eps.json | [844] | hs_hi | 1885 | 33456 | 31571 |
| audit/dataset/audit_eps.json | [843] | hs_hi | 1875 | 33429 | 31554 |
| audit/dataset/audit_eps.json | [844] | hs_lo | 1875 | 33429 | 31554 |
| audit/dataset/audit_eps.json | [842] | hs_hi | 1866 | 33400 | 31534 |
| audit/dataset/audit_eps.json | [843] | hs_lo | 1866 | 33400 | 31534 |
| audit/dataset/audit_eps.json | [841] | hs_hi | 1857 | 33371 | 31514 |
| audit/dataset/audit_eps.json | [842] | hs_lo | 1857 | 33371 | 31514 |
| audit/dataset/audit_eps.json | [840] | hs_hi | 1827 | 33321 | 31494 |
| audit/dataset/audit_eps.json | [841] | hs_lo | 1827 | 33321 | 31494 |
| audit/dataset/audit_eps.json | [839] | hs_hi | 1818 | 33275 | 31457 |
| audit/dataset/audit_eps.json | [840] | hs_lo | 1818 | 33275 | 31457 |
| audit/dataset/audit_eps.json | [838] | hs_hi | 1808 | 33248 | 31440 |
| audit/dataset/audit_eps.json | [839] | hs_lo | 1808 | 33248 | 31440 |
| audit/dataset/audit_eps.json | [837] | hs_hi | 1798 | 33210 | 31412 |
| audit/dataset/audit_eps.json | [838] | hs_lo | 1798 | 33210 | 31412 |
| audit/dataset/audit_eps.json | [836] | hs_hi | 1790 | 33185 | 31395 |
| audit/dataset/audit_eps.json | [837] | hs_lo | 1790 | 33185 | 31395 |
| audit/dataset/audit_eps.json | [835] | hs_hi | 1781 | 33135 | 31354 |
| audit/dataset/audit_eps.json | [836] | hs_lo | 1781 | 33135 | 31354 |
| audit/dataset/audit_eps.json | [833] | hs_hi | 1772 | 33108 | 31336 |
| audit/dataset/audit_eps.json | [835] | hs_lo | 1772 | 33108 | 31336 |
| audit/dataset/audit_eps.json | [831] | hs_hi | 1733 | 33033 | 31300 |
| audit/dataset/audit_eps.json | [832] | hs_lo | 1733 | 33033 | 31300 |
| audit/dataset/audit_eps.json | [832] | hs_hi | 1763 | 33058 | 31295 |
| audit/dataset/audit_eps.json | [833] | hs_lo | 1763 | 33058 | 31295 |
| audit/dataset/audit_eps.json | [830] | hs_hi | 1703 | 32996 | 31293 |
| audit/dataset/audit_eps.json | [831] | hs_lo | 1703 | 32996 | 31293 |
| audit/dataset/audit_eps.json | [829] | hs_hi | 1673 | 32946 | 31273 |
| audit/dataset/audit_eps.json | [830] | hs_lo | 1673 | 32946 | 31273 |
| audit/dataset/audit_eps.json | [828] | hs_hi | 1664 | 32915 | 31251 |
| audit/dataset/audit_eps.json | [829] | hs_lo | 1664 | 32915 | 31251 |
| audit/dataset/audit_eps.json | [827] | hs_hi | 1655 | 32879 | 31224 |
| audit/dataset/audit_eps.json | [828] | hs_lo | 1655 | 32879 | 31224 |
| audit/dataset/audit_eps.json | [826] | hs_hi | 1645 | 32853 | 31208 |
| audit/dataset/audit_eps.json | [827] | hs_lo | 1645 | 32853 | 31208 |
| audit/dataset/audit_eps.json | [825] | hs_hi | 1615 | 32803 | 31188 |
| audit/dataset/audit_eps.json | [826] | hs_lo | 1615 | 32803 | 31188 |
| audit/dataset/audit_eps.json | [824] | hs_hi | 1607 | 32779 | 31172 |
| audit/dataset/audit_eps.json | [825] | hs_lo | 1607 | 32779 | 31172 |
| audit/dataset/audit_eps.json | [822] | hs_hi | 1598 | 32729 | 31131 |
| audit/dataset/audit_eps.json | ... 18136 more | | | | |
| audit/dataset/audit_info.json | (top) | n_episodes | 4000 | 2634 | -1366 |
| audit/dataset/audit_info.json | twins | pairs | 2000 | 914 | -1086 |
| audit/dataset/audit_info.json | twins | same_init_state | 2000 | 914 | -1086 |
| audit/dataset/audit_info.json | twins | same_init_obj_pos_1e-4 | 1983 | 911 | -1072 |
| audit/dataset/audit_info.json | twins | same_fixture_pos_1e-6 | 750 | 350 | -400 |
| audit/dataset/audit_info.json | (top) | n_groups | 2000 | 1720 | -280 |
| audit/dataset/audit_info.json | (top) | seconds | 16.1 | 14.3 | -1.8 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 343 | 283 | -60 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | bench=libero_10 | T | 450 | 482 | 32 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 363 | 339 | -24 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T | 368 | 353 | -15 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 35 | 29 | -6 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | bench=libero_10 | n_calls | 45 | 49 | 4 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 | ben | T | 227 | 230 | 3 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 37 | 34 | -3 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 | ben | T | 235 | 237 | 2 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init10 | be | T | 244 | 243 | -1 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init18 | be | T | 242 | 243 | 1 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49 | be | T | 242 | 241 | -1 |
| audit/dataset/episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 37 | 36 | -1 |
| audit/dataset/manifest.json | suites.libero_object | steps | 146745 | 75506 | -71239 |
| audit/dataset/manifest.json | suites.libero_goal | steps | 133675 | 69815 | -63860 |
| audit/dataset/manifest.json | suites.libero_spatial | steps | 129891 | 69996 | -59895 |
| audit/dataset/manifest.json | suites.libero_object | calls | 15074 | 7767 | -7307 |
| audit/dataset/manifest.json | suites.libero_goal | calls | 13764 | 7211 | -6553 |
| audit/dataset/manifest.json | suites.libero_spatial | calls | 13337 | 7204 | -6133 |
| audit/dataset/manifest.json | (top) | n_episodes | 4000 | 2634 | -1366 |
| audit/dataset/manifest.json | suites.libero_object | episodes | 1000 | 520 | -480 |
| audit/dataset/manifest.json | suites.libero_goal | episodes | 1000 | 550 | -450 |
| audit/dataset/manifest.json | suites.libero_object | successes | 930 | 487 | -443 |
| audit/dataset/manifest.json | suites.libero_spatial | episodes | 1000 | 564 | -436 |
| audit/dataset/manifest.json | suites.libero_goal | successes | 876 | 492 | -384 |
| audit/dataset/manifest.json | suites.libero_spatial | successes | 785 | 463 | -322 |
| audit/dataset/manifest.json | suites.libero_10 | steps | 331555 | 331433 | -122 |
| audit/dataset/manifest.json | suites.libero_object | emb_MB | 86.8 | 44.7 | -42.1 |
| audit/dataset/manifest.json | suites.libero_goal | emb_MB | 79.3 | 41.5 | -37.8 |
| audit/dataset/manifest.json | suites.libero_spatial | emb_MB | 76.8 | 41.5 | -35.3 |
| audit/dataset/manifest.json | suites.libero_10 | calls | 33467 | 33456 | -11 |
| audit/dataset/manifest.json | suites.libero_object | shard_MB | 19 | 9.8 | -9.2 |
| audit/dataset/manifest.json | suites.libero_spatial | shard_MB | 14.7 | 8 | -6.7 |
| audit/dataset/manifest.json | (top) | build_seconds | 28.4 | 35 | 6.6 |
| audit/dataset/manifest.json | suites.libero_goal | shard_MB | 13.3 | 7 | -6.3 |
| audit/dataset/manifest.json | suites.libero_10 | successes | 687 | 688 | 1 |
| audit/dataset/manifest.json | suites.libero_10 | emb_MB | 192.8 | 192.7 | -0.1 |
| audit/taskid_all40.json | (top) | n_correct | 4000 | 2634 | -1366 |
| audit/taskid_all40.json | (top) | n_test | 4000 | 2634 | -1366 |
| audit/taskid_all40.json | folds.seen_3 | n_correct | 800 | 526 | -274 |
| audit/taskid_all40.json | folds.seen_3 | n_test | 800 | 526 | -274 |
| audit/taskid_all40.json | folds.seen_4 | n_correct | 800 | 526 | -274 |
| audit/taskid_all40.json | folds.seen_4 | n_test | 800 | 526 | -274 |
| audit/taskid_all40.json | folds.seen_1 | n_correct | 800 | 527 | -273 |
| audit/taskid_all40.json | folds.seen_1 | n_test | 800 | 527 | -273 |
| audit/taskid_all40.json | folds.seen_2 | n_correct | 800 | 527 | -273 |
| audit/taskid_all40.json | folds.seen_2 | n_test | 800 | 527 | -273 |
| audit/taskid_all40.json | folds.seen_0 | n_correct | 800 | 528 | -272 |
| audit/taskid_all40.json | folds.seen_0 | n_test | 800 | 528 | -272 |
| audit/taskid_all40.json | (top) | majority_baseline | 0.025 | 0.0379651 | 0.0129651 |
| audit/taskid_libero_goal.json | (top) | n_correct | 1000 | 550 | -450 |
| audit/taskid_libero_goal.json | (top) | n_test | 1000 | 550 | -450 |
| audit/taskid_libero_goal.json | folds.seen_0 | n_correct | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_0 | n_test | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_1 | n_correct | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_1 | n_test | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_2 | n_correct | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_2 | n_test | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_3 | n_correct | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_3 | n_test | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_4 | n_correct | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | folds.seen_4 | n_test | 200 | 110 | -90 |
| audit/taskid_libero_goal.json | (top) | majority_baseline | 0.1 | 0.145455 | 0.0454545 |
| audit/taskid_libero_object.json | (top) | n_correct | 1000 | 520 | -480 |
| audit/taskid_libero_object.json | (top) | n_test | 1000 | 520 | -480 |
| audit/taskid_libero_object.json | folds.seen_0 | n_correct | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_0 | n_test | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_1 | n_correct | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_1 | n_test | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_2 | n_correct | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_2 | n_test | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_3 | n_correct | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_3 | n_test | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_4 | n_correct | 200 | 104 | -96 |
| audit/taskid_libero_object.json | folds.seen_4 | n_test | 200 | 104 | -96 |
| audit/taskid_libero_object.json | (top) | majority_baseline | 0.1 | 0.134615 | 0.0346154 |
| audit/taskid_libero_spatial.json | (top) | n_correct | 1000 | 564 | -436 |
| audit/taskid_libero_spatial.json | (top) | n_test | 1000 | 564 | -436 |
| audit/taskid_libero_spatial.json | folds.seen_3 | n_correct | 200 | 112 | -88 |
| audit/taskid_libero_spatial.json | folds.seen_3 | n_test | 200 | 112 | -88 |
| audit/taskid_libero_spatial.json | folds.seen_4 | n_correct | 200 | 112 | -88 |
| audit/taskid_libero_spatial.json | folds.seen_4 | n_test | 200 | 112 | -88 |
| audit/taskid_libero_spatial.json | folds.seen_1 | n_correct | 200 | 113 | -87 |
| audit/taskid_libero_spatial.json | folds.seen_1 | n_test | 200 | 113 | -87 |
| audit/taskid_libero_spatial.json | folds.seen_2 | n_correct | 200 | 113 | -87 |
| audit/taskid_libero_spatial.json | folds.seen_2 | n_test | 200 | 113 | -87 |
| audit/taskid_libero_spatial.json | folds.seen_0 | n_correct | 200 | 114 | -86 |
| audit/taskid_libero_spatial.json | folds.seen_0 | n_test | 200 | 114 | -86 |
| audit/taskid_libero_spatial.json | (top) | majority_baseline | 0.1 | 0.138298 | 0.0382979 |
| descriptives_v1.json | auroc.acm_exec_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.acm_exec_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.acm_exec_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.acm_exec_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_chunk_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.contrast_exec_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.cumtce_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_chunk_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.disp_exec_n|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.tce_e|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.tce_e|K3 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.tce_e|K5 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
| descriptives_v1.json | auroc.tce_n|K1 | p_pooled | 24600 | 1.07352e+06 | 1.04892e+06 |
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
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=20 #1 | 0.376 | 0.548 | 0.172 |
| descriptives_v1.md | AUROC of the running max over the first K calls (real action units, `_e`), failu / table 1 | K=20 #1 | 0.301 | 0.459 | 0.158 |
| descriptives_v1.md | AUROC of the running max over the first K calls (normalised chunks, `_n`), failu / table 1 | K=20 #1 | 0.55 | 0.689 | 0.139 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | 95 % CI #2 | 0.83 | 0.7 | -0.13 |
| descriptives_v1.md | Success rate per task (Wilson 95 % CI) and episode length in policy calls / table 1 / libe | 95 % CI #1 | 0.2 | 0.33 | 0.13 |
| descriptives_v1.md | ... 157 more | | | | |
| failure_types.md | T4 (all suites), all K / table 1 / ALL_FAILURES #4 | pairs / tasks / fail / succ at risk #1 | 43452 | 24426 | -19026 |
| failure_types.md | T4 (all suites), all K / table 1 / ALL_FAILURES | all | pairs / tasks / fail / succ at risk #1 | 43452 | 24426 | -19026 |
| failure_types.md | T4 (all suites), all K / table 1 / ALL_FAILURES | pairs / tasks / fail / succ at risk #1 | 43452 | 24426 | -19026 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / ALL_FAIL | pairs / tasks / fail / succ at risk #1 | 43452 | 24426 | -19026 |
| failure_types.md | T4 (all suites), all K / table 1 / ALL_FAILURES #2 | pairs / tasks / fail / succ at risk #1 | 38207 | 22544 | -15663 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / ALL_FAIL | pairs / tasks / fail / succ at risk #1 | 38207 | 22544 | -15663 |
| failure_types.md | T4 (all suites), all K / table 1 / grasp_fail #4 | pairs / tasks / fail / succ at risk #1 | 22761 | 13186 | -9575 |
| failure_types.md | T4 (all suites), all K / table 1 / grasp_fail | all | pairs / tasks / fail / succ at risk #1 | 22761 | 13186 | -9575 |
| failure_types.md | T4 (all suites), all K / table 1 / grasp_fail | pairs / tasks / fail / succ at risk #1 | 22761 | 13186 | -9575 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / grasp_fa | pairs / tasks / fail / succ at risk #1 | 22761 | 13186 | -9575 |
| failure_types.md | T4 (all suites), all K / table 1 / grasp_fail #2 | pairs / tasks / fail / succ at risk #1 | 20477 | 12529 | -7948 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / grasp_fa | pairs / tasks / fail / succ at risk #1 | 20477 | 12529 | -7948 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 9833 | 2625 | -7208 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 9780 | 2598 | -7182 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 8509 | 2127 | -6382 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 5859 | 1214 | -4645 |
| failure_types.md | T4: same-task AUROC, libero_object, K = 10 calls and K = 25 % of the step limit / table 1  | pairs / tasks / fail / succ at risk #1 | 6284 | 1645 | -4639 |
| failure_types.md | T4: same-task AUROC, libero_object, K = 10 calls and K = 25 % of the step limit / table 1  | pairs / tasks / fail / succ at risk #1 | 6284 | 1645 | -4639 |
| failure_types.md | T4: same-task AUROC, libero_object, K = 10 calls and K = 25 % of the step limit / table 1  | pairs / tasks / fail / succ at risk #1 | 5368 | 1468 | -3900 |
| failure_types.md | T4: same-task AUROC, libero_object, K = 10 calls and K = 25 % of the step limit / table 1  | pairs / tasks / fail / succ at risk #1 | 5368 | 1468 | -3900 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace #4 | pairs / tasks / fail / succ at risk #1 | 7747 | 3964 | -3783 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace | all | pairs / tasks / fail / succ at risk #1 | 7747 | 3964 | -3783 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace | pairs / tasks / fail / succ at risk #1 | 7747 | 3964 | -3783 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / misplace | pairs / tasks / fail / succ at risk #1 | 7747 | 3964 | -3783 |
| failure_types.md | T4 (all suites), all K / table 1 / misplace #2 | pairs / tasks / fail / succ at risk #1 | 6249 | 3159 | -3090 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / misplace | pairs / tasks / fail / succ at risk #1 | 6249 | 3159 | -3090 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 3967 | 1048 | -2919 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 3688 | 894 | -2794 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 3573 | 964 | -2609 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 3377 | 884 | -2493 |
| failure_types.md | T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit / table 1 | pairs / tasks / fail / succ at risk #1 | 2977 | 710 | -2267 |
| failure_types.md | T4 (all suites), all K / table 1 / lost_object #4 | pairs / tasks / fail / succ at risk #1 | 3736 | 2022 | -1714 |
| failure_types.md | T4 (all suites), all K / table 1 / lost_object | all | pairs / tasks / fail / succ at risk #1 | 3736 | 2022 | -1714 |
| failure_types.md | T4 (all suites), all K / table 1 / lost_object | pairs / tasks / fail / succ at risk #1 | 3736 | 2022 | -1714 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / lost_obj | pairs / tasks / fail / succ at risk #1 | 3736 | 2022 | -1714 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 1994 | 401 | -1593 |
| failure_types.md | Episodes and failure types per suite (labels_v3) / table 1 / ALL | episodes | 4000 | 2634 | -1366 |
| failure_types.md | T4 (all suites), all K / table 1 / lost_object #2 | pairs / tasks / fail / succ at risk #1 | 3238 | 1954 | -1284 |
| failure_types.md | T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit / table 1 / lost_obj | pairs / tasks / fail / succ at risk #1 | 3238 | 1954 | -1284 |
| failure_types.md | T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit / table 1 /  | pairs / tasks / fail / succ at risk #1 | 2059 | 809 | -1250 |
| failure_types.md | ... 7064 more | | | | |
| failure_types_counts.csv | suite=ALL | episodes | 4000 | 2634 | -1366 |
| failure_types_counts.csv | suite=ALL | successes | 3278 | 2130 | -1148 |
| failure_types_counts.csv | suite=libero_object | episodes | 1000 | 520 | -480 |
| failure_types_counts.csv | suite=libero_goal | episodes | 1000 | 550 | -450 |
| failure_types_counts.csv | suite=libero_object | successes | 930 | 487 | -443 |
| failure_types_counts.csv | suite=libero_spatial | episodes | 1000 | 564 | -436 |
| failure_types_counts.csv | suite=libero_goal | successes | 876 | 492 | -384 |
| failure_types_counts.csv | suite=libero_spatial | successes | 785 | 463 | -322 |
| failure_types_counts.csv | suite=ALL | failures | 722 | 504 | -218 |
| failure_types_counts.csv | suite=libero_spatial | failures | 215 | 101 | -114 |
| failure_types_counts.csv | suite=ALL | grasp_fail | 386 | 280 | -106 |
| failure_types_counts.csv | suite=libero_goal | failures | 124 | 58 | -66 |
| failure_types_counts.csv | suite=libero_spatial | grasp_fail | 99 | 49 | -50 |
| failure_types_counts.csv | suite=ALL | misplace | 121 | 82 | -39 |
| failure_types_counts.csv | suite=libero_object | failures | 70 | 33 | -37 |
| failure_types_counts.csv | suite=libero_object | grasp_fail | 60 | 30 | -30 |
| failure_types_counts.csv | suite=libero_spatial | misplace | 55 | 25 | -30 |
| failure_types_counts.csv | suite=libero_goal | grasp_fail | 48 | 22 | -26 |
| failure_types_counts.csv | suite=ALL | lost_object | 54 | 33 | -21 |
| failure_types_counts.csv | suite=ALL | wrong_object | 45 | 26 | -19 |
| failure_types_counts.csv | suite=ALL | other | 48 | 65 | 17 |
| failure_types_counts.csv | suite=libero_spatial | wrong_object | 29 | 12 | -17 |
| failure_types_counts.csv | suite=libero_10 | other | 23 | 39 | 16 |
| failure_types_counts.csv | suite=libero_goal | misplace | 25 | 15 | -10 |
| failure_types_counts.csv | suite=libero_goal | lost_object | 13 | 4 | -9 |
| failure_types_counts.csv | suite=ALL | carry_no_place | 25 | 18 | -7 |
| failure_types_counts.csv | suite=libero_spatial | lost_object | 7 | 1 | -6 |
| failure_types_counts.csv | suite=libero_goal | carry_no_place | 6 | 1 | -5 |
| failure_types_counts.csv | suite=libero_goal | other | 9 | 14 | 5 |
| failure_types_counts.csv | suite=libero_object | lost_object | 6 | 2 | -4 |
| failure_types_counts.csv | suite=libero_spatial | other | 16 | 12 | -4 |
| failure_types_counts.csv | suite=libero_10 | lost_object | 28 | 26 | -2 |
| failure_types_counts.csv | suite=libero_10 | failures | 313 | 312 | -1 |
| failure_types_counts.csv | suite=libero_10 | misplace | 41 | 42 | 1 |
| failure_types_counts.csv | suite=libero_10 | successes | 687 | 688 | 1 |
| failure_types_counts.csv | suite=libero_goal | wrong_object | 3 | 2 | -1 |
| failure_types_counts.csv | suite=libero_object | carry_no_place | 2 | 1 | -1 |
| failure_types_counts.csv | suite=libero_object | wrong_object | 1 | 0 | -1 |
| failure_types_counts.csv | suite=libero_spatial | carry_no_place | 3 | 2 | -1 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / successes | n | 3278 | 2130 | -1148 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 930 | 487 | -443 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 492 | -384 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 785 | 463 | -322 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / ALL | failures | 722 | 504 | -218 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | n | 722 | 504 | -218 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | mismatch steps | 365 | 212 | -153 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | eps with mismatch | 321 | 194 | -127 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | eps: all mismatches within the 5 steps u | 319 | 193 | -126 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / ALL | t_fail deadline-based | 435 | 311 | -124 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 215 | 101 | -114 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 215 | 101 | -114 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / grasp_f | grasp_fail | 347 | 250 | -97 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / grasp_f | total | 347 | 250 | -97 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | eps | 100 | 30 | -70 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | implicit container #3 | 100 | 30 | -70 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | mismatch steps | 167 | 98 | -69 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 58 | -66 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 124 | 58 | -66 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | eps with mismatch | 138 | 80 | -58 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | eps: all mismatches within the 5 steps u | 133 | 76 | -57 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | succ | 78 | 25 | -53 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | t_fail deadline-based | 101 | 52 | -49 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | t_fail deadline-based | 79 | 34 | -45 |
| failure_types_labelchecks.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 70 | 33 | -37 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | failures | 70 | 33 | -37 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / misplac | total | 125 | 88 | -37 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / misplac | misplace | 114 | 78 | -36 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / lost_ob | total | 92 | 58 | -34 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | final low-speed run (steps) #5 | 141 | 174 | 33 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | eps | 100 | 70 | -30 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | succ | 96 | 66 | -30 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | eps | 100 | 70 | -30 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / libero_ | t_fail deadline-based | 59 | 29 | -30 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | longest low-speed run anywhere (steps) # | 87 | 116 | 29 |
| failure_types_labelchecks.md | Articulated-object tasks (explicit articulated predicates or implicit containers / table 1 | succ | 96 | 68 | -28 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | longest low-speed run anywhere (steps) # | 181 | 209 | 28 |
| failure_types_labelchecks.md | Share of `other` (unlabelled) and of failures without a physical event / table 1 / ALL | no_event | 121 | 94 | -27 |
| failure_types_labelchecks.md | v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type) / table 1 / wrong_o | total | 59 | 32 | -27 |
| failure_types_labelchecks.md | Stall threshold check (`ends_in_stall`) / table 1 / failures | final low-speed run (steps) #4 | 20 | 45 | 25 |
| failure_types_labelchecks.md | ... 71 more | | | | |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=instr_gap | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=instr_gap | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=instr_gap | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_acm_exec | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_acm_exec | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_acm_exec | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_instr_gap | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_instr_gap | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_instr_gap | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var_cum | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var_cum | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var_cum | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_energy | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_energy | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_energy | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_multi | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_multi | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_multi | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_single | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_single | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_single | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=step_index | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=step_index | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=step_index | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=tce | K=25% | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=tce | K=5 | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=tce | K=all | n_pairs | 43452 | 24426 | -19026 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=instr_gap | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_acm_exec | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=neg_instr_gap | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=samp_var_cum | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_energy | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_multi | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=stac_single | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=step_index | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | suite=ALL | type=ALL_FAILURES | detector=tce | K=10 | n_pairs | 38207 | 22544 | -15663 |
| failure_types_t4_auroc.csv | ... 6944 more | | | | |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=instr_gap | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_acm_exec | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=neg_instr_gap | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_cum | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=samp_var_inst | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=grasp_fail #10 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=grasp_fail #11 | n_defined | 340 | 209 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=grasp_fail #12 | n_defined | 333 | 202 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=grasp_fail #8 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | detector=stac_energy_inst | type=grasp_fail #9 | n_defined | 341 | 210 | -131 |
| failure_types_t5_event_aligned.csv | ... 8406 more | | | | |
| failure_types_t6_band_clock_reference.csv | detector=instr_gap | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var_cum | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=step_index | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=tce | type=ALL_FAILURES@first_anomaly | n_fail | 527 | 374 | -153 |
| failure_types_t6_band_clock_reference.csv | detector=instr_gap | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var_cum | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=step_index | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=tce | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6_band_clock_reference.csv | detector=instr_gap | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var_cum | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=step_index | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=tce | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6_band_clock_reference.csv | detector=instr_gap | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=neg_acm_exec | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=neg_instr_gap | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=samp_var_cum | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=stac_energy | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=stac_multi | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=stac_single | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=step_index | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | detector=tce | type=grasp_fail@first_anomaly | n_fail | 304 | 221 | -83 |
| failure_types_t6_band_clock_reference.csv | ... 763 more | | | | |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=ALL | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_object | n_successes | 930 | 487 | -443 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_goal | n_successes | 876 | 492 | -384 |
| failure_types_t6_band_false_alarms.csv | detector=instr_gap | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=neg_acm_exec | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=neg_instr_gap | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=samp_var_cum | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=stac_energy | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=stac_multi | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=stac_single | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=step_index | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | detector=tce | suite=libero_spatial | n_successes | 780 | 460 | -320 |
| failure_types_t6_band_false_alarms.csv | ... 100 more | | | | |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=samp_var | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=samp_var | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=step_index | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=step_index | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=tce | window=first25 | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=tce | window=whole | type=ALL_FAILURES@first_anomaly | n_fail_with_event | 527 | 374 | -153 |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=instr_gap | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=neg_acm_exec | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=neg_instr_gap | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=samp_var | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=samp_var | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=samp_var_cum | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_energy | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_multi | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=stac_single | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=step_index | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=step_index | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=tce | window=first25 | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | detector=tce | window=whole | type=ALL_FAILURES | n_fail_with_event | 509 | 364 | -145 |
| failure_types_t6_band_lead_time.csv | ... 1382 more | | | | |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=other | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=instr_gap | type=wrong_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=other | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_acm_exec | type=wrong_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=other | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=neg_instr_gap | type=wrong_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=other | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var | type=wrong_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=other | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=samp_var_cum | type=wrong_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=stac_energy | type=ALL_FAILURES | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=stac_energy | type=carry_no_place | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=stac_energy | type=grasp_fail | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=stac_energy | type=lost_object | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | subset=all | suite=ALL | detector=stac_energy | type=misplace | n_successes | 3273 | 2127 | -1146 |
| failure_types_t6_lead_time.csv | ... 4007 more | | | | |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=ALL_FAILURES #2 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=ALL_FAILURES #3 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=ALL_FAILURES #2 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=ALL_FAILURES #3 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=ALL_FAILURES #2 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=ALL_FAILURES #3 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=ALL_FAILURES #2 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=ALL_FAILURES #3 | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=ALL_FAILURES | n_fail | 509 | 364 | -145 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=grasp_fail #2 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=grasp_fail #3 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=grasp_fail #2 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=grasp_fail #3 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=grasp_fail #2 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=grasp_fail #3 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=grasp_fail #2 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=grasp_fail #3 | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=grasp_fail | n_fail | 302 | 218 | -84 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=misplace #2 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=misplace #3 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=misplace | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace #2 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace #3 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=misplace | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace #2 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace #3 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=misplace | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=misplace #2 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=misplace #3 | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=misplace | n_fail | 105 | 75 | -30 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | n_fail | 51 | 32 | -19 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #3 | n_fail | 51 | 32 | -19 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | n_fail | 51 | 32 | -19 |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=lost_object #2 | n_fail | 51 | 32 | -19 |
| failure_types_t6c_pre_event_vs_chance.csv | ... 392 more | | | | |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_obj | pairs | 500 | 100 | -400 |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_obj | both succeed | 453 | 93 | -360 |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_spa | pairs | 500 | 144 | -356 |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_goa | pairs | 500 | 170 | -330 |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_goa | both succeed | 408 | 148 | -260 |
| failure_types_twins.md | Twins: same task and initial state, noise seeds 0 and 1 (F-types B) / table 1 / libero_spa | both succeed | 357 | 110 | -247 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / ALL | n systematic | 466 | 266 | -200 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | failures | 466 | 266 | -200 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | with t_event | 395 | 211 | -184 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / ALL | n chance | 256 | 136 | -120 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / chance | ALL | failures | 256 | 136 | -120 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | failures | 268 | 148 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=25% #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=5 #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | discordant pairs | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=25% #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=5 #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | discordant pairs | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=25% #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=5 #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | discordant pairs | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=25% #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=5 #4 | 256 | 136 | -120 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | discordant pairs | 256 | 136 | -120 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / systematic |  | with t_event | 244 | 126 | -118 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 1 / libero_spatia | n systematic | 144 | 32 | -112 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / samp_v | K=10 #4 | 228 | 124 | -104 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_e | K=10 #4 | 228 | 124 | -104 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / stac_s | K=10 #4 | 228 | 124 | -104 |
| failure_types_twins.md | B3: within-twin AUROC for discordant pairs (failing twin scores higher) / table 1 / tce |  | K=10 #4 | 228 | 124 | -104 |
| failure_types_twins.md | B1: do both-fail twins fail in the same way? / table 1 / total | total | 233 | 133 | -100 |
| failure_types_twins.md | B1: do both-fail twins fail in the same way? / table 2 / total | total | 233 | 133 | -100 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 206 | 107 | -99 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | pairs with t_event | 206 | 107 | -99 |
| failure_types_twins.md | B2: systematic (both twins fail) vs chance (discordant) failures / table 2 / chance | ALL | with t_event | 206 | 107 | -99 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-3 #3 | 195 | 103 | -92 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-4 #3 | 194 | 102 | -92 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-3 #3 | 195 | 103 | -92 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-4 #3 | 194 | 102 | -92 |
| failure_types_twins.md | B4: failing minus successful twin around the failing twin's event (discordant pa / table 1 | d=-2 #3 | 189 | 101 | -88 |
| failure_types_twins.md | ... 929 more | | | | |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | grasp_fail | 105 | 61 | -44 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | misplace | 11 | 3 | -8 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | wrong_object | 8 | 1 | -7 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=misplace | misplace | 17 | 12 | -5 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=wrong_object | grasp_fail | 8 | 3 | -5 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | grasp_fail | 5 | 2 | -3 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=other | grasp_fail | 1 | 3 | 2 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | lost_object | 3 | 2 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=grasp_fail | other | 4 | 3 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | lost_object | 3 | 2 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | misplace | 3 | 2 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | other | 1 | 2 | 1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=misplace | carry_no_place | 2 | 1 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=misplace | grasp_fail | 7 | 6 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=other | other | 12 | 13 | 1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=wrong_object | wrong_object | 6 | 5 | -1 |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=lost_object | wrong_object | 2 | - | - |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=misplace | wrong_object | 3 | - | - |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=other | lost_object | 1 | - | - |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=wrong_object | lost_object | 1 | - | - |
| failure_types_twins_b1_confusion_merged.csv | seed0\seed1=wrong_object | other | - | 1 | - |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=10 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=20 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=25% | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=5 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=10 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=20 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=25% | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=5 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=10 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=20 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=25% | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=5 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=10 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=20 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=25% | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=25% | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=5 | n_disc_pairs | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=5 | n_pairs_at_risk | 256 | 136 | -120 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 124 | -104 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 124 | -104 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_single | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 124 | -104 |
| failure_types_twins_b3_twin_auroc.csv | detector=tce | fail_type=ALL | K=10 | n_pairs_at_risk | 228 | 124 | -104 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=10 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=20 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=25% | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=25% | n_pairs_at_risk | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=5 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=samp_var | fail_type=grasp_fail | K=5 | n_pairs_at_risk | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=10 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=20 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=25% | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=25% | n_pairs_at_risk | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=5 | n_disc_pairs | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | detector=stac_energy | fail_type=grasp_fail | K=5 | n_pairs_at_risk | 118 | 70 | -48 |
| failure_types_twins_b3_twin_auroc.csv | ... 472 more | | | | |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #10 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #11 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #2 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #3 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #4 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #5 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #6 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #7 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #8 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #9 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #10 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #11 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #2 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #3 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #4 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #5 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #6 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #7 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #8 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #9 | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL | n_pairs_with_event | 206 | 107 | -99 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #2 | n_defined | 194 | 102 | -92 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #3 | n_defined | 195 | 103 | -92 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #2 | n_defined | 194 | 102 | -92 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #3 | n_defined | 195 | 103 | -92 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #4 | n_defined | 189 | 101 | -88 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #4 | n_defined | 189 | 101 | -88 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #5 | n_defined | 178 | 96 | -82 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #5 | n_defined | 178 | 96 | -82 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | n_defined | 177 | 97 | -80 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL | n_defined | 177 | 97 | -80 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #6 | n_defined | 163 | 88 | -75 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #6 | n_defined | 163 | 88 | -75 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #7 | n_defined | 151 | 83 | -68 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #7 | n_defined | 151 | 83 | -68 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #8 | n_defined | 142 | 78 | -64 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #8 | n_defined | 142 | 78 | -64 |
| failure_types_twins_b4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL #9 | n_defined | 134 | 71 | -63 |
| failure_types_twins_b4_event_aligned.csv | series=tce (per call) | fail_type=ALL #9 | n_defined | 134 | 71 | -63 |
| failure_types_twins_b4_event_aligned.csv | ... 446 more | | | | |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 89493 | 175433 | 85940 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 73500 | 156000 | 82500 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 3177 | 66266 | 63089 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 560 | 9240 | 8680 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 41544 | 47776 | 6232 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 48169 | 52415 | 4246 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 19200 | 17400 | -1800 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | eps | 1525 | 2634 | 1109 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | succ | 1207 | 2130 | 923 |
| labels_v1.md | Sub-types and flags / table 2 / success |  | n | 1207 | 2130 | 923 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 23100 | 22220 | -880 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 24 | 487 | 463 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | episodes | 353 | 688 | 335 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | fail | 318 | 504 | 186 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | n | 318 | 504 | 186 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | episodes | 147 | 312 | 165 |
| labels_v1.md | Goal predicates per task / table 1 / LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plat | slowest-success first-hold step per pred | 344 | 479 | 135 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / put_the_bow | D_lift per subject #2 | 58 | 190 | 132 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / LIVING_ROOM | D_lift per subject #4 | 310 | 440 | 130 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / KITCHEN_SCE | D_lift per subject #2 | 242 | 370 | 128 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / LIVING_ROOM | D_lift per subject #4 | 244 | 367 | 123 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 184 | 307 | 123 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / KITCHEN_SCE | D_lift per subject #2 | 189 | 300 | 111 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 147 | 250 | 103 |
| labels_v1.md | Sub-types and flags / table 1 / grasp_fail | - | n | 147 | 250 | 103 |
| labels_v1.md | Sub-types and flags / table 2 / grasp_fail | n | 147 | 250 | 103 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 147 | 250 | 103 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis | 147 | 250 | 103 |
| labels_v1.md | Goal predicates per task / table 1 / KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot | slowest-success first-hold step per pred | 297 | 397 | 100 |
| labels_v1.md | Goal predicates per task / table 1 / LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the | slowest-success first-hold step per pred | 395 | 482 | 87 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / pick_up_the | D_lift per subject #2 | 74 | 158 | 84 |
| labels_v1.md | Goal predicates per task / table 1 / KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_mi | slowest-success first-hold step per pred | 384 | 455 | 71 |
| labels_v1.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 395 | 463 | 68 |
| labels_v1.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #4 | 51 | 118 | 67 |
| labels_v1.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / LIVING_ROOM | D_lift per subject #4 | 112 | 177 | 65 |
| labels_v1.md | Goal predicates per task / table 1 / LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the | slowest-success first-hold step per pred | 217 | 280 | 63 |
| labels_v1.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_salad_ | eps | 8 | 70 | 62 |
| labels_v1.md | Goal predicates per task / table 1 / pick_up_the_alphabet_soup_and_place_it_in_the_basket | eps | 8 | 70 | 62 |
| labels_v1.md | Goal predicates per task / table 1 / pick_up_the_salad_dressing_and_place_it_in_the_basket | eps | 8 | 70 | 62 |
| labels_v1.md | Goal predicates per task / table 1 / pick_up_the_alphabet_soup_and_place_it_in_the_basket | slowest-success first-hold step per pred | 210 | 271 | 61 |
| labels_v1.md | ... 467 more | | | | |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 127145 | 66266 | -60879 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 96475 | 52415 | -44060 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 82591 | 47776 | -34815 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 47300 | 22220 | -25080 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 37200 | 17400 | -19800 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 19600 | 9240 | -10360 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | eps | 4000 | 2634 | -1366 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | succ | 3278 | 2130 | -1148 |
| labels_v2.md | Sub-types and flags / table 2 / success |  | n | 3278 | 2130 | -1148 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 156500 | 156000 | -500 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 930 | 487 | -443 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 492 | -384 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 175055 | 175433 | 378 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 785 | 463 | -322 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | fail | 722 | 504 | -218 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | n | 722 | 504 | -218 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps where AND(predicates) != cond | 365 | 212 | -153 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes with any mismatch | 321 | 194 | -127 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 432 | 310 | -122 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 215 | 101 | -114 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 347 | 250 | -97 |
| labels_v2.md | Sub-types and flags / table 1 / grasp_fail | failed_attempt | n | 314 | 217 | -97 |
| labels_v2.md | Sub-types and flags / table 2 / grasp_fail | n | 347 | 250 | -97 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 347 | 250 | -97 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis | 347 | 250 | -97 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_between_the_plate_and_the_rame | slowest-success first-hold step per pred | 175 | 84 | -91 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_wooden_cabinet_and_plac | slowest-success first-hold step per pred | 204 | 126 | -78 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_chocol | eps | 100 | 30 | -70 |
| labels_v2.md | Goal predicates per task / table 1 / open_the_top_drawer_and_put_the_bowl_inside | eps | 100 | 30 | -70 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_wooden_cabinet_and_plac | eps | 100 | 30 | -70 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_chocolate_pudding_and_place_it_in_the_bas | eps | 100 | 30 | -70 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps where AND(predicates) != cond | 167 | 98 | -69 |
| labels_v2.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 58 | -66 |
| labels_v2.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #9 | 121 | 58 | -63 |
| labels_v2.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / pick_up_the | D_lift per subject #2 | 129 | 67 | -62 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_chocol | succ | 86 | 26 | -60 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_ketchu | eps | 100 | 40 | -60 |
| labels_v2.md | Failure type x task (failed episodes; last col = successes) / table 1 / put_the_bowl_on_th | eps | 100 | 40 | -60 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_bbq_sauce_and_place_it_in_the_basket | eps | 100 | 40 | -60 |
| labels_v2.md | Goal predicates per task / table 1 / pick_up_the_chocolate_pudding_and_place_it_in_the_bas | succ | 86 | 26 | -60 |
| labels_v2.md | ... 367 more | | | | |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 127145 | 66266 | -60879 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 96475 | 52415 | -44060 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 82591 | 47776 | -34815 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps | 47300 | 22220 | -25080 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps | 37200 | 17400 | -19800 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | steps | 19600 | 9240 | -10360 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | eps | 4000 | 2634 | -1366 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | succ | 3278 | 2130 | -1148 |
| labels_v3.md | Sub-types and flags / table 2 / success |  | n | 3278 | 2130 | -1148 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / failure | steps | 156500 | 156000 | -500 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_object | episodes | 930 | 487 | -443 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 876 | 492 | -384 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / success | steps | 175055 | 175433 | 378 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 785 | 463 | -322 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | fail | 722 | 504 | -218 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | n | 722 | 504 | -218 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | steps where AND(predicates) != cond | 365 | 212 | -153 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes with any mismatch | 321 | 194 | -127 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | t_fail basis #1 | 435 | 311 | -124 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_spatia | episodes | 215 | 101 | -114 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / **total** | grasp_fail | 386 | 280 | -106 |
| labels_v3.md | Sub-types and flags / table 2 / grasp_fail | n | 386 | 280 | -106 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | n | 386 | 280 | -106 |
| labels_v3.md | Sub-types and flags / table 1 / grasp_fail | failed_attempt | n | 314 | 217 | -97 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / grasp_fail | t_fail basis #1 | 347 | 250 | -97 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_between_the_plate_and_the_rame | slowest-success first-hold step per pred | 175 | 84 | -91 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_wooden_cabinet_and_plac | slowest-success first-hold step per pred | 204 | 126 | -78 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_chocol | eps | 100 | 30 | -70 |
| labels_v3.md | Goal predicates per task / table 1 / open_the_top_drawer_and_put_the_bowl_inside | eps | 100 | 30 | -70 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_black_bowl_on_the_wooden_cabinet_and_plac | eps | 100 | 30 | -70 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_chocolate_pudding_and_place_it_in_the_bas | eps | 100 | 30 | -70 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | steps where AND(predicates) != cond | 167 | 98 | -69 |
| labels_v3.md | Predicate verification (replayed logged states vs logged `cond`) / table 1 / libero_goal | | episodes | 124 | 58 | -66 |
| labels_v3.md | Task stats from successes (deadlines = slowest successful episode) / table 1 / pick_up_the | D_lift per subject #2 | 129 | 67 | -62 |
| labels_v3.md | t_fail relative to the step limit (t_fail / max_steps) / table 1 / ALL | histogram, 10 bins of 0.1 #9 | 119 | 57 | -62 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_chocol | succ | 86 | 26 | -60 |
| labels_v3.md | Failure type x task (failed episodes; last col = successes) / table 1 / pick_up_the_ketchu | eps | 100 | 40 | -60 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_bbq_sauce_and_place_it_in_the_basket | eps | 100 | 40 | -60 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_chocolate_pudding_and_place_it_in_the_bas | succ | 86 | 26 | -60 |
| labels_v3.md | Goal predicates per task / table 1 / pick_up_the_ketchup_and_place_it_in_the_basket | eps | 100 | 40 | -60 |
| labels_v3.md | ... 390 more | | | | |
| repeatability.csv | level=all | scope=all | twin_auroc_pairs | 43452 | 20112 | -23340 |
| repeatability.csv | level=stratum | scope=all|shifted | twin_auroc_pairs | 26059 | 8628 | -17431 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | twin_auroc_pairs | 9833 | 1048 | -8785 |
| repeatability.csv | level=suite | scope=libero_spatial | twin_auroc_pairs | 9833 | 1048 | -8785 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | twin_auroc_pairs | 9780 | 1131 | -8649 |
| repeatability.csv | level=suite | scope=libero_goal | twin_auroc_pairs | 9780 | 1131 | -8649 |
| repeatability.csv | level=stratum | scope=all|exact | twin_auroc_pairs | 17393 | 11484 | -5909 |
| repeatability.csv | level=stratum | scope=libero_object|exact | twin_auroc_pairs | 6284 | 375 | -5909 |
| repeatability.csv | level=suite | scope=libero_object | twin_auroc_pairs | 6284 | 375 | -5909 |
| repeatability.csv | level=all | scope=all | n_pairs | 2000 | 914 | -1086 |
| repeatability.csv | level=all | scope=all | SS | 1511 | 645 | -866 |
| repeatability.csv | level=stratum | scope=all|shifted | n_pairs | 1250 | 564 | -686 |
| repeatability.csv | level=stratum | scope=all|shifted | SS | 942 | 436 | -506 |
| repeatability.csv | level=stratum | scope=all|exact | n_pairs | 750 | 350 | -400 |
| repeatability.csv | level=stratum | scope=libero_object|exact | n_pairs | 500 | 100 | -400 |
| repeatability.csv | level=suite | scope=libero_object | n_pairs | 500 | 100 | -400 |
| repeatability.csv | level=stratum | scope=all|exact | SS | 569 | 209 | -360 |
| repeatability.csv | level=stratum | scope=libero_object|exact | SS | 453 | 93 | -360 |
| repeatability.csv | level=suite | scope=libero_object | SS | 453 | 93 | -360 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | n_pairs | 500 | 144 | -356 |
| repeatability.csv | level=suite | scope=libero_spatial | n_pairs | 500 | 144 | -356 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | n_pairs | 500 | 170 | -330 |
| repeatability.csv | level=suite | scope=libero_goal | n_pairs | 500 | 170 | -330 |
| repeatability.csv | level=stratum | scope=libero_goal|shifted | SS | 408 | 148 | -260 |
| repeatability.csv | level=suite | scope=libero_goal | SS | 408 | 148 | -260 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | SS | 357 | 110 | -247 |
| repeatability.csv | level=suite | scope=libero_spatial | SS | 357 | 110 | -247 |
| repeatability.csv | level=dose | scope=S3_bin1 | n_pairs | 417 | 188 | -229 |
| repeatability.csv | level=dose | scope=S3_bin3 | n_pairs | 417 | 188 | -229 |
| repeatability.csv | level=dose | scope=S3_bin2 | n_pairs | 416 | 188 | -228 |
| repeatability.csv | level=all | scope=all | FF | 233 | 133 | -100 |
| repeatability.csv | level=stratum | scope=all|shifted | FF | 131 | 50 | -81 |
| repeatability.csv | level=all | scope=all | SF | 136 | 75 | -61 |
| repeatability.csv | level=all | scope=all | FS | 120 | 61 | -59 |
| repeatability.csv | level=stratum | scope=libero_spatial|shifted | FF | 72 | 16 | -56 |
| repeatability.csv | level=suite | scope=libero_spatial | FF | 72 | 16 | -56 |
| repeatability.csv | level=stratum | scope=all|shifted | SF | 92 | 39 | -53 |
| repeatability.csv | level=dose | scope=S3_bin1 | discordant | 72 | 26 | -46 |
| repeatability.csv | level=stratum | scope=all|shifted | FS | 85 | 39 | -46 |
| repeatability.csv | level=dose | scope=S3_bin3 | discordant | 54 | 20 | -34 |
| repeatability.csv | ... 237 more | | | | |
| repeatability.md | Per suite and overall / table 1 / all | twin-score same-task AUROC (pairs) #6 | 43452 | 20112 | -23340 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | twin-score same-task AUROC (pairs) #6 | 9833 | 1048 | -8785 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | twin-score same-task AUROC (pairs) #6 | 9780 | 1131 | -8649 |
| repeatability.md | Per suite and overall / table 1 / libero_object | twin-score same-task AUROC (pairs) #6 | 6284 | 375 | -5909 |
| repeatability.md | Per suite and overall / table 1 / all | twin pairs | 2000 | 914 | -1086 |
| repeatability.md | Per suite and overall / table 1 / all | seed0 S / seed1 S | 1511 | 645 | -866 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | pairs | 1250 | 564 | -686 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | SS | 942 | 436 | -506 |
| repeatability.md | Per suite and overall / table 1 / libero_object | twin pairs | 500 | 100 | -400 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | exact | pairs | 750 | 350 | -400 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_object | exact | pairs | 500 | 100 | -400 |
| repeatability.md | Per suite and overall / table 1 / libero_object | seed0 S / seed1 S | 453 | 93 | -360 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | exact | SS | 569 | 209 | -360 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_object | exact | SS | 453 | 93 | -360 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | twin pairs | 500 | 144 | -356 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | pairs | 500 | 144 | -356 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | twin pairs | 500 | 170 | -330 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | pairs | 500 | 170 | -330 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | seed0 S / seed1 S | 408 | 148 | -260 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | SS | 408 | 148 | -260 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | seed0 S / seed1 S | 357 | 110 | -247 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | SS | 357 | 110 | -247 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | pairs | 417 | 188 | -229 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | pairs | 417 | 188 | -229 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | pairs | 416 | 188 | -228 |
| repeatability.md | Per suite and overall / table 1 / all | F / F | 233 | 133 | -100 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | discordant | 177 | 78 | -99 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / all | shifted | FF | 131 | 50 | -81 |
| repeatability.md | Per suite and overall / table 1 / all | S / F | 136 | 75 | -61 |
| repeatability.md | Per suite and overall / table 1 / all | F / S | 120 | 61 | -59 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | F / F | 72 | 16 | -56 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | FF | 72 | 16 | -56 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_spatial | shifted | discordant | 71 | 18 | -53 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | discordant | 72 | 26 | -46 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | discordant | 60 | 15 | -45 |
| repeatability.md | S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs  / table 1 | discordant | 54 | 20 | -34 |
| repeatability.md | Per suite and overall / table 1 / libero_spatial | S / F | 38 | 9 | -29 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | F / F | 32 | 7 | -25 |
| repeatability.md | S1. Exact twins vs fixture-shifted twins / table 1 / libero_goal | shifted | FF | 32 | 7 | -25 |
| repeatability.md | Per suite and overall / table 1 / libero_goal | S / F | 27 | 3 | -24 |
| repeatability.md | ... 261 more | | | | |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_whi | D_pred[1] | 344 | 479 | 135 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_the_plate.D_lift | akita_black_bowl_1 | 58 | 190 | 132 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket. | tomato_sauce_1 | 310 | 440 | 130 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it.D_lift | moka_pot_1 | 242 | 370 | 128 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_whi | white_yellow_mug_1 | 244 | 367 | 123 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it.D_lift | white_yellow_mug_1 | 189 | 300 | 111 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | D_pred[1] | 297 | 397 | 100 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | D_pred[1] | 395 | 482 | 87 |
| task_stats_v1.json | nom_spatial/pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 74 | 158 | 84 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | D_pred[1] | 384 | 455 | 71 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | D_part[1] | 366 | 432 | 66 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket.D_l | cream_cheese_1 | 112 | 177 | 65 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_bas | D_pred[0] | 217 | 280 | 63 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | n | 8 | 70 | 62 |
| task_stats_v1.json | nom_object/pick_up_the_salad_dressing_and_place_it_in_the_basket | n | 8 | 70 | 62 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | D_pred[0] | 210 | 271 | 61 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | D_pred[0] | 188 | 247 | 59 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket. | alphabet_soup_1 | 122 | 180 | 58 |
| task_stats_v1.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | n_success | 7 | 65 | 58 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | D_pred[1] | 362 | 418 | 56 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | D_pred[1] | 146 | 200 | 54 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | D_pred[0] | 197 | 251 | 54 |
| task_stats_v1.json | nom_object/pick_up_the_salad_dressing_and_place_it_in_the_basket | n_success | 7 | 60 | 53 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_bas | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_whi | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_t | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | n | 50 | 100 | 50 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | akita_black_bowl_1 | 102 | 151 | 49 |
| task_stats_v1.json | nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket.D_l | butter_1 | 321 | 369 | 48 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | n_success | 46 | 93 | 47 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | n_success | 48 | 95 | 47 |
| task_stats_v1.json | nom_goal/put_the_bowl_on_the_plate | D_pred[0] | 171 | 216 | 45 |
| task_stats_v1.json | nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_i | D_pred[0] | 367 | 411 | 44 |
| task_stats_v1.json | nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | n_success | 46 | 90 | 44 |
| task_stats_v1.json | ... 93 more | | | | |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_p | D_pred[0] | 175 | 84 | -91 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | D_pred[0] | 204 | 126 | -78 |
| task_stats_v2.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside | n | 100 | 30 | -70 |
| task_stats_v2.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket | n | 100 | 30 | -70 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | n | 100 | 30 | -70 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 129 | 67 | -62 |
| task_stats_v2.json | nom_goal/put_the_bowl_on_the_stove | n | 100 | 40 | -60 |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_the_rack | n | 100 | 40 | -60 |
| task_stats_v2.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket.D_lift | alphabet_soup_1 | 158 | 98 | -60 |
| task_stats_v2.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | n | 100 | 40 | -60 |
| task_stats_v2.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket | n_success | 86 | 26 | -60 |
| task_stats_v2.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket.R_near_n | chocolate_pudding_1 | 86 | 26 | -60 |
| task_stats_v2.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket | n | 100 | 40 | -60 |
| task_stats_v2.json | nom_goal/put_the_bowl_on_the_stove | n_success | 97 | 39 | -58 |
| task_stats_v2.json | nom_goal/put_the_bowl_on_the_stove.R_near_n | akita_black_bowl_1 | 97 | 39 | -58 |
| task_stats_v2.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | n_success | 97 | 39 | -58 |
| task_stats_v2.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket.R_near_n | bbq_sauce_1 | 97 | 39 | -58 |
| task_stats_v2.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket.R_near_n | ketchup_1 | 94 | 37 | -57 |
| task_stats_v2.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket | D_pred[0] | 229 | 172 | -57 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate.R_near_ | akita_black_bowl_1 | 84 | 27 | -57 |
| task_stats_v2.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket | n_success | 93 | 37 | -56 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | n_success | 83 | 27 | -56 |
| task_stats_v2.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside.R_near_n | akita_black_bowl_1 | 81 | 26 | -55 |
| task_stats_v2.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket.D_lift | orange_juice_1 | 167 | 112 | -55 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate | n | 100 | 46 | -54 |
| task_stats_v2.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside | n_success | 78 | 25 | -53 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 181 | 129 | -52 |
| task_stats_v2.json | nom_goal/push_the_plate_to_the_front_of_the_stove | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_goal/put_the_cream_cheese_in_the_bowl | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_goal/put_the_wine_bottle_on_top_of_the_cabinet | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n_success | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket.R_near_n | cream_cheese_1 | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_milk_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_object/pick_up_the_tomato_sauce_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_place_it_on | n | 100 | 50 | -50 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate | n_success | 95 | 45 | -50 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate.R_near | akita_black_bowl_1 | 95 | 45 | -50 |
| task_stats_v2.json | nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | n | 100 | 50 | -50 |
| task_stats_v2.json | ... 99 more | | | | |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_p | D_pred[0] | 175 | 84 | -91 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | D_pred[0] | 204 | 126 | -78 |
| task_stats_v3.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside | n | 100 | 30 | -70 |
| task_stats_v3.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket | n | 100 | 30 | -70 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | n | 100 | 30 | -70 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 129 | 67 | -62 |
| task_stats_v3.json | nom_goal/put_the_bowl_on_the_stove | n | 100 | 40 | -60 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_the_rack | n | 100 | 40 | -60 |
| task_stats_v3.json | nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket.D_lift | alphabet_soup_1 | 158 | 98 | -60 |
| task_stats_v3.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | n | 100 | 40 | -60 |
| task_stats_v3.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket | n_success | 86 | 26 | -60 |
| task_stats_v3.json | nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket.R_near_n | chocolate_pudding_1 | 86 | 26 | -60 |
| task_stats_v3.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket | n | 100 | 40 | -60 |
| task_stats_v3.json | nom_goal/put_the_bowl_on_the_stove | n_success | 97 | 39 | -58 |
| task_stats_v3.json | nom_goal/put_the_bowl_on_the_stove.R_near_n | akita_black_bowl_1 | 97 | 39 | -58 |
| task_stats_v3.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | n_success | 97 | 39 | -58 |
| task_stats_v3.json | nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket.R_near_n | bbq_sauce_1 | 97 | 39 | -58 |
| task_stats_v3.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket.R_near_n | ketchup_1 | 94 | 37 | -57 |
| task_stats_v3.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket | D_pred[0] | 229 | 172 | -57 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate.R_near_ | akita_black_bowl_1 | 84 | 27 | -57 |
| task_stats_v3.json | nom_object/pick_up_the_ketchup_and_place_it_in_the_basket | n_success | 93 | 37 | -56 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | n_success | 83 | 27 | -56 |
| task_stats_v3.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside.R_near_n | akita_black_bowl_1 | 81 | 26 | -55 |
| task_stats_v3.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket.D_lift | orange_juice_1 | 167 | 112 | -55 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate | n | 100 | 46 | -54 |
| task_stats_v3.json | nom_goal/open_the_top_drawer_and_put_the_bowl_inside | n_success | 78 | 25 | -53 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate.D_lift | akita_black_bowl_1 | 181 | 129 | -52 |
| task_stats_v3.json | nom_goal/push_the_plate_to_the_front_of_the_stove | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_goal/put_the_cream_cheese_in_the_bowl | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_goal/put_the_wine_bottle_on_top_of_the_cabinet | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | n_success | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket.R_near_n | cream_cheese_1 | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_milk_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_object/pick_up_the_tomato_sauce_and_place_it_in_the_basket | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_place_it_on | n | 100 | 50 | -50 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate | n_success | 95 | 45 | -50 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate.R_near | akita_black_bowl_1 | 95 | 45 | -50 |
| task_stats_v3.json | nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | n | 100 | 50 | -50 |
| task_stats_v3.json | ... 99 more | | | | |
| twin_identity.json | counts | identical_after_init | 2000 | 914 | -1086 |
| twin_identity.json | counts | identical_md5_init | 2000 | 914 | -1086 |
| twin_identity.json | counts | identical_state0 | 2000 | 914 | -1086 |
| twin_identity.json | counts | pairs | 2000 | 914 | -1086 |
| twin_identity.json | counts | identical_settled | 1749 | 849 | -900 |
| twin_identity.json | counts | pairs_shifted | 1250 | 564 | -686 |
| twin_identity.json | counts | identical_body | 750 | 350 | -400 |
| twin_identity.json | counts | identical_emb0_row0 | 750 | 350 | -400 |
| twin_identity.json | counts | identical_emb0_row0_exact | 750 | 350 | -400 |
| twin_identity.json | counts | identical_fix | 750 | 350 | -400 |
| twin_identity.json | counts | pairs_exact | 750 | 350 | -400 |
| twin_identity.json | emb0_row0_median_abs_diff | shifted | 0.415741 | 0.421875 | 0.00613403 |
| twin_identity.json | max_abs_diff | body | 0.0197322 | 0.0197051 | -2.7097e-05 |
| twin_identity.json | max_abs_diff | fix | 0.0197322 | 0.0197051 | -2.7097e-05 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed0 | 35 | 29 | -6 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | id_seed0= | len_calls_seed0 | 45 | 49 | 4 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed1 | 37 | 34 | -3 |
| twin_pairs.csv | suite=libero_10 | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_ | len_calls_seed0 | 37 | 36 | -1 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=acm | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=hs0_logreg | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=init_knn | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=instr_gap | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=samp_var_cum | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_energy | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_multi | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_single | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_single | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_single | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=stac_single | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=step_index | seed=det | window=first_call | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=step_index | seed=det | window=q005 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=step_index | seed=det | window=q010 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | setting=all40 | detector=step_index | seed=det | window=q015 | n_T4_FF | 4884 | 2496 | -2388 |
| twins.csv | ... 7043 more | | | | |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | pooled | 256 | 136 | -120 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | first_call | 256 | 136 | -120 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q005 | 256 | 136 | -120 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q010 | 256 | 136 | -120 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q015 | 256 | 136 | -120 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q025 | 256 | 136 | -120 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 #4 | T2 - T1 #4 | 4.9 | -100 | -104.9 |
| twins.md | q = 0.25 / table 1 / stac_single #4 | T2 - T1 #4 | 4.9 | -100 | -104.9 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 #4 | T2 - T1 #2 | 4.3 | -100 | -104.3 |
| twins.md | q = 0.25 / table 1 / stac_single #4 | T2 - T1 #2 | 4.3 | -100 | -104.3 |
| twins.md | q = 0.25 / table 1 / stac_energy #4 | T2 - T1 #4 | 3.8 | -100 | -103.8 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q035 | 225 | 123 | -102 |
| twins.md | q = 0.25 / table 1 / stac_multi #4 | T2 - T1 #4 | 1 | -100 | -101 |
| twins.md | q = 0.25 / table 1 / stac_multi #4 | T2 - T1 #2 | -0.3 | -100 | -99.7 |
| twins.md | q = 0.25 / table 1 / stac_energy #4 | T2 - T1 #2 | -0.6 | -100 | -99.4 |
| twins.md | S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step  / table 1 | fixture-shifted | 177 | 78 | -99 |
| twins.md | q = 0.25 / table 1 / samp_var #4 | T2 - T1 #3 | 9.1 | 100 | 90.9 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 #4 | T2 - T1 #2 | -9.6 | -100 | -90.4 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q015 #4 | T2 - T1 #4 | -10 | -100 | -90 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 #4 | T2 - T1 #4 | -11.6 | -100 | -88.4 |
| twins.md | q = 0.25 / table 1 / acm #4 | T4 FF - disc #4 | -15.3 | -100 | -84.7 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / instr_g | q050 | 15.8 | 100 | 84.2 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / stac_en | q050 | 84.2 | 0 | -84.2 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / stac_mu | q050 | 84.2 | 0 | -84.2 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / stac_si | q050 | 84.2 | 0 | -84.2 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q015 #4 | T2 - T1 #2 | -17.1 | -100 | -82.9 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #3 | T1 all #4 | 80.3 | 0 | -80.3 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / at-risk | q050 | 172 | 92 | -80 |
| twins.md | q = 0.25 / table 1 / stac_single #4 | T1 on T2 subset #4 | 21.2 | 100 | 78.8 |
| twins.md | q = 0.25 / table 1 / hs0_logreg #4 | T4 FF - disc #3 | 22 | 100 | 78 |
| twins.md | q = 0.25 / table 1 / acm #4 | T4 FF - disc #2 | -22.3 | -100 | -77.7 |
| twins.md | q = 0.25 / table 1 / instr_gap #3 | T4 FF - disc #2 | -2 | -78.7 | -76.7 |
| twins.md | q = 0.25 / table 1 / stac_multi #4 | T1 on T2 subset #4 | 23.8 | 100 | 76.2 |
| twins.md | q = 0.25 / table 1 / tce #4 | T4 FF - disc #5 | 25.5 | 100 | 74.5 |
| twins.md | q = 0.25 / table 1 / stac_energy #4 | T1 on T2 subset #4 | 25.9 | 100 | 74.1 |
| twins.md | q = 0.25 / table 1 / stac_single #4 | T4 FF - disc #5 | 25.9 | 100 | 74.1 |
| twins.md | T1 at-risk by window (point; at-risk discordant pairs in the last row) / table 1 / instr_g | q035 | 26.7 | 100 | 73.3 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 #2 | T4 disc #4 | 73 | 0 | -73 |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 #4 | T2 - T1 #3 | 27.6 | 100 | 72.4 |
| twins.md | q = 0.25 / table 1 / stac_multi #4 | T4 FF - disc #5 | 28 | 100 | 72 |
| twins.md | ... 4640 more | | | | |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=init_knn | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=instr_gap | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var_cum | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var_cum | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=samp_var_cum | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_energy | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_energy | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_energy | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_multi | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_multi | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_multi | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_single | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_single | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=stac_single | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=step_index | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=step_index | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=step_index | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=task_prior | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=task_prior | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=task_prior | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=tce | seed=det | window=q050 | stat=T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=tce | seed=det | window=q050 | stat=T2_fw | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=tce | seed=det | window=q050 | stat=T2_fw-T1_sub | pair_n | 2000 | 0 | -2000 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 0 | -1999 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw | task_n | 1999 | 0 | -1999 |
| twins_bootstrap.csv | setting=libero_goal | detector=acm | seed=det | window=q050 | stat=T2_fw-T1_sub | task_n | 1999 | 0 | -1999 |
| twins_bootstrap.csv | setting=libero_goal | detector=hs0_logreg | seed=det | window=q050 | stat=T1_sub | task_n | 1999 | 0 | -1999 |
| twins_bootstrap.csv | ... 20070 more | | | | |

Interval statements that changed: 9540; 612 of them are differences (the zero test applies to these only, --zero-diff-only); **89 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | grasp_fail #2 | observed - chance (pp) [95 % C | +3.1 [-0.0, +6.8] | +4.2 [+0.3, +8.6] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object #2 | observed - chance (pp) [95 % C | +1.9 [-6.0, +11.5] | -6.8 [-10.3, -0.2] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object #3 | observed - chance (pp) [95 % C | +1.1 [-6.4, +9.4] | -8.5 [-9.5, -7.4] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | lost_object | observed - chance (pp) [95 % C | +1.7 [-6.1, +11.3] | -7.0 [-10.5, -0.4] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / samp_var | wrong_object #3 | observed - chance (pp) [95 % C | +16.2 [+1.5, +35.0] | +15.6 [-1.3, +34.0] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | other #2 | observed - chance (pp) [95 % C | +12.2 [-0.5, +27.4] | +18.4 [+0.9, +35.9] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | other | observed - chance (pp) [95 % C | +12.0 [-1.0, +25.8] | +18.4 [+1.3, +36.7] | includes 0 | **excludes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | wrong_object #2 | observed - chance (pp) [95 % C | +20.5 [+3.0, +39.2] | +15.4 [-1.6, +34.4] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | wrong_object #3 | observed - chance (pp) [95 % C | +21.1 [+3.8, +39.6] | +15.7 [-1.6, +34.3] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_energy | wrong_object | observed - chance (pp) [95 % C | +25.5 [+6.8, +45.3] | +15.1 [-1.2, +33.6] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_single | lost_object #3 | observed - chance (pp) [95 % C | +10.8 [+0.4, +22.3] | +9.8 [-2.6, +23.0] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_single | wrong_object #2 | observed - chance (pp) [95 % C | +18.8 [+1.0, +37.7] | +6.7 [-5.5, +24.3] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_single | wrong_object #3 | observed - chance (pp) [95 % C | +20.6 [+3.5, +39.3] | +8.4 [-4.0, +25.3] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / stac_single | wrong_object | observed - chance (pp) [95 % C | +23.7 [+4.9, +43.7] | +13.0 [-3.6, +31.5] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / tce | misplace #3 | observed - chance (pp) [95 % C | +12.7 [+5.2, +20.7] | +7.7 [-0.3, +16.5] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / tce | wrong_object #2 | observed - chance (pp) [95 % C | +18.8 [+1.0, +37.5] | +7.0 [-5.2, +24.4] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / tce | wrong_object #3 | observed - chance (pp) [95 % C | +20.2 [+3.4, +38.6] | +8.5 [-3.8, +25.5] | excludes 0 | **includes 0** |
| failure_types.md | T6c: pre-event alarms against chance / table 1 / tce | wrong_object | observed - chance (pp) [95 % C | +23.7 [+5.0, +43.6] | +13.1 [-3.4, +31.5] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / instr_gap | misplace | alarm - event, s: median [q25, | -3.8 [-5.0, +1.1] | -4.0 [-5.0, -0.2] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_acm_exec | lost_object | alarm - event, s: median [q25, | +2.0 [+0.8, +4.2] | +2.8 [-1.6, +3.5] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_acm_exec | lost_object@first_anom | alarm - event, s: median [q25, | +2.0 [+0.8, +4.2] | +2.8 [-1.6, +3.5] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | grasp_fail@first_anom | alarm - event, s: median [q25, | -2.0 [-3.5, +0.0] | -2.5 [-8.5, -0.5] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | misplace | alarm - event, s: median [q25, | +0.5 [+0.0, +8.5] | +3.0 [+0.5, +9.2] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / neg_instr_gap | misplace@first_anomal | alarm - event, s: median [q25, | +0.5 [+0.0, +8.5] | +3.0 [+0.5, +9.2] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / samp_var | other@first_anomaly | alarm - event, s: median [q25, | +2.0 [+1.5, +3.8] | +1.5 [-1.8, +3.0] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / samp_var_cum | wrong_object | alarm - event, s: median [q25, | +1.5 [-1.2, +2.8] | +2.2 [+0.2, +3.0] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / stac_energy | wrong_object | alarm - event, s: median [q25, | +1.0 [-1.2, +1.5] | +1.0 [+1.0, +2.2] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / stac_multi | other | alarm - event, s: median [q25, | +1.5 [+1.5, +2.0] | +1.5 [-4.9, +1.9] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / stac_multi | wrong_object | alarm - event, s: median [q25, | +1.0 [-2.2, +1.0] | +1.0 [+1.0, +1.5] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / stac_single | wrong_object | alarm - event, s: median [q25, | +1.0 [-0.9, +1.0] | +1.0 [+1.0, +1.5] | includes 0 | **excludes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / tce | misplace | alarm - event, s: median [q25, | -4.0 [-6.5, -1.8] | -3.0 [-7.0, +1.5] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / tce | misplace@first_anomaly | alarm - event, s: median [q25, | -3.5 [-6.0, -0.4] | -3.0 [-5.8, +3.4] | excludes 0 | **includes 0** |
| failure_types.md | alarms anywhere in the episode / table 1 / tce | wrong_object | alarm - event, s: median [q25, | +1.0 [-2.5, +1.0] | +1.0 [+0.6, +1.0] | includes 0 | **excludes 0** |
| failure_types.md | only alarms raised before the first 25 % of the step limit ends (later alarms co | alarm - event, s: median [q25, | -4.2 [-8.9, -2.1] | -3.0 [-8.5, +0.5] | excludes 0 | **includes 0** |
| failure_types.md | only alarms raised before the first 25 % of the step limit ends (later alarms co | alarm - event, s: median [q25, | -4.2 [-8.9, -2.1] | -3.0 [-8.5, +0.5] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=grasp_fail #2 | diff_ci | [-0.0212, 6.7716] | [0.2629, 8.5841] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #2 | diff_ci | [-5.9778, 11.5200] | [-10.3115, -0.2134] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object #3 | diff_ci | [-6.4297, 9.3809] | [-9.4950, -7.4050] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=lost_object | diff_ci | [-6.1341, 11.3479] | [-10.5365, -0.4026] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=samp_var | type=wrong_object #3 | diff_ci | [1.4923, 35.0377] | [-1.3393, 34.0454] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=other #2 | diff_ci | [-0.4577, 27.4464] | [0.8744, 35.9466] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=other | diff_ci | [-1.0078, 25.7835] | [1.2900, 36.7178] | includes 0 | **excludes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=wrong_object #2 | diff_ci | [3.0011, 39.1771] | [-1.5659, 34.3970] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=wrong_object #3 | diff_ci | [3.7973, 39.6375] | [-1.5625, 34.3453] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_energy | type=wrong_object | diff_ci | [6.8093, 45.3289] | [-1.1787, 33.6351] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=lost_object #3 | diff_ci | [0.4369, 22.3222] | [-2.5866, 23.0284] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=wrong_object #2 | diff_ci | [0.9591, 37.7486] | [-5.4799, 24.2835] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=wrong_object #3 | diff_ci | [3.4882, 39.2733] | [-3.9970, 25.3062] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=stac_single | type=wrong_object | diff_ci | [4.8983, 43.7159] | [-3.5714, 31.4701] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=misplace #3 | diff_ci | [5.1529, 20.6833] | [-0.3360, 16.5163] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=wrong_object #2 | diff_ci | [0.9981, 37.4634] | [-5.1823, 24.4324] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=wrong_object #3 | diff_ci | [3.3869, 38.5639] | [-3.8482, 25.4532] | excludes 0 | **includes 0** |
| failure_types_t6c_pre_event_vs_chance.csv | detector=tce | type=wrong_object | diff_ci | [4.9522, 43.5643] | [-3.4226, 31.4608] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T1 all | 45.8 [29.2, 66.7] [31.2, 64.7] | 0.0 [0.0, 0.0] [0.0, 0.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T1 at-risk | 45.8 [29.2, 66.7] [31.2, 64.7] | 0.0 [0.0, 0.0] [0.0, 0.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T2 (fw) | 55.2 [40.6, 69.3] [35.9, 73.9] | 61.1 [0.0, 100.0] [0.0, 91.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T3 | 64.0 [49.6, 78.1] [46.3, 80.0] | 78.6 [0.0, 100.0] [0.0, 91.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T4 FF | 44.0 [29.7, 58.7] [26.7, 52.0] | 12.5 [0.0, 44.4] [2.8, 41.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q005 | T4 disc | 55.1 [39.5, 70.4] [35.9, 74.0] | 78.6 [0.0, 100.0] [0.0, 91.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T1 all | 45.8 [25.0, 66.7] [28.9, 70.6] | 33.3 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T1 at-risk | 45.8 [25.0, 66.7] [28.9, 70.6] | 33.3 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T2 (fw) | 57.4 [43.5, 71.5] [45.7, 67.8] | 50.0 [0.0, 100.0] [0.0, 75.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T3 | 56.3 [42.5, 70.3] [42.3, 68.4] | 64.3 [0.0, 100.0] [0.0, 75.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T4 FF | 40.0 [29.6, 50.4] [31.3, 44.1] | 14.6 [0.0, 38.3] [11.1, 25.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q010 | T4 disc | 57.2 [42.5, 72.2] [45.1, 68.0] | 64.3 [0.0, 100.0] [0.0, 75.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q015 | T2 (fw) | 61.1 [47.0, 74.5] [45.7, 76.6] | 66.7 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q015 | T3 | 53.1 [37.9, 68.0] [43.2, 61.7] | 57.1 [0.0, 100.0] [0.0, 66.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q015 | T4 disc | 60.9 [45.9, 75.0] [45.3, 76.7] | 85.7 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 | T2 (fw) | 72.4 [60.5, 83.4] [56.0, 84.5] | 66.7 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 | T2 - T1 | +22.4 [+4.3, +39.7] [+4.9, +40.9] | -33.3 [-100.0, +0.0] [-100.0, +0.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 | T3 | 69.1 [54.3, 82.2] [56.9, 78.6] | 35.7 [0.0, 100.0] [0.0, 41.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q025 | T4 disc | 72.5 [59.5, 84.0] [56.0, 84.8] | 85.7 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T1 at-risk | 83.3 [68.2, 96.3] [64.7, 92.6] | 33.3 [0.0, 100.0] [0.0, 50.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T2 (fw) | 79.8 [66.3, 92.9] [62.5, 87.5] | 50.0 [0.0, 100.0] [50.0, 50.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T3 | 47.7 [32.4, 63.8] [27.3, 50.0] | 50.0 [0.0, 100.0] [50.0, 50.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T4 disc | 81.7 [68.2, 92.2] [63.8, 87.8] | 14.3 [0.0, 100.0] [0.0, 20.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T2 - T1 | +13.0 [+1.1, +26.2] [-1.6, +27.1] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q035 | T3 | 78.0 [64.5, 89.3] [67.3, 87.3] | 57.1 [0.0, 100.0] [0.0, 66.7] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 | T1 at-risk | 84.2 [66.6, 100.0] [50.0, 100.0] | 100.0 [0.0, 100.0] [0.0, 100.0] | excludes 0 | **includes 0** |
| twins.md | STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc / table 1 / q050 | T3 | 41.1 [15.6, 68.6] [40.2, 60.0] | 0.0 [0.0, 0.0] [0.0, 0.0] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / hs0_logreg #2 | T2 - T1 | -0.9 [-14.6, +13.0] [-12.8, +10.0] | +33.5 [+0.9, +57.2] [+11.2, +66.7] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / hs0_logreg #3 | T2 - T1 | -14.3 [-28.0, -0.7] [-30.2, -0.9] | -6.8 [-31.2, +25.3] [-30.8, +28.1] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / hs0_logreg #4 | T2 - T1 | +15.6 [+0.4, +29.5] [+1.5, +31.6] | -27.8 [-50.0, +50.0] [-50.0, -16.7] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / init_knn #4 | T4 FF - disc | +23.8 [+8.5, +38.7] [+13.1, +32.0] | +4.2 [-52.1, +57.6] [+0.0, +5.6] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / init_knn #5 | T4 FF - disc | +6.9 [+0.4, +13.8] [+1.9, +12.1] | +2.5 [-7.3, +12.4] [-5.7, +10.6] | excludes 0 | **includes 0** |
| twins.md | q = 0.25 / table 1 / samp_var_cum #3 | T2 - T1 | +8.0 [-1.4, +18.4] [+0.2, +15.4] | +18.9 [+1.2, +43.7] [-2.1, +40.9] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / samp_var_cum #5 | T4 FF - disc | +6.4 [-0.6, +12.9] [-1.2, +13.6] | +10.7 [+1.4, +20.9] [-0.9, +22.9] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / samp_var_cum | T4 FF - disc | +10.4 [-0.1, +21.1] [-1.3, +23.9] | +11.5 [+1.1, +21.7] [+0.3, +24.4] | includes 0 | **excludes 0** |
| twins.md | q = 0.25 / table 1 / stac_single #4 | T2 - T1 | +22.4 [+4.3, +39.7] [+4.9, +40.9] | -33.3 [-100.0, +0.0] [-100.0, +0.0] | excludes 0 | **includes 0** |

Files only before: `audit/alarms_agg.csv`, `audit/alarms_fold.csv`, `audit/alarms_sweep.csv`, `audit/alarms_task.csv`, `audit/alarms_thirds.csv`, `audit/bootstrap.csv`, `audit/metrics_long.csv`, `audit/metrics_summary.csv`, `audit/sanity.json`, `audit/sanity.md`, `audit/summary.md`, `audit/summary_interim.md`, `audit/train_settings.json`, `event_conditioned.md`, `event_conditioned_A_base_rates.csv`, `event_conditioned_A_first_attempt_time.csv`, `event_conditioned_A_n_attempts.csv`, `event_conditioned_B_auroc.csv`, `event_conditioned_B_reference.csv`, `event_conditioned_C_trivial.csv`, `event_conditioned_D_exclusions.csv`, `event_conditioned_D_successes.csv`, `event_conditioned_D_timing.csv`, `event_conditioned_population.csv`, `failure_types_probes.md`, `failure_types_probes_t4.csv`, `failure_types_probes_t5_event_aligned.csv`, `failure_types_probes_t6_lead_time.csv`, `failure_types_probes_t6c_pre_event_vs_chance.csv`, `failure_types_probes_t7_twins.csv`, `failure_types_probes_t7_twins_event_aligned.csv`, `v1_snapshot_libero10_346/descriptives_v1.json`, `v1_snapshot_libero10_346/descriptives_v1.md`, `v1_snapshot_libero10_346/labels_v1.md`, `v1_snapshot_libero10_346/task_stats_v1.json`

## `<AUDIT_ROOT>/results/rep` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/rep`

Directory summary: 15 files on both sides, 62441 numeric cells compared, 5534 different in 14 files, largest absolute difference 121; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| A4_matched_pairs.csv | 14850 | 3511 | 3 | 0 / 0 |
| summary.md | 3360 | 1009 | 21 | 0 / 0 |
| A4_event_aligned.csv | 2156 | 498 | 4 | 0 / 0 |
| A6_gate.csv | 210 | 152 | 3 | 0 / 0 |
| A1_k_distribution.csv | 546 | 110 | 2 | 0 / 0 |
| A2_reference_auroc.csv | 140 | 66 | 21 | 0 / 0 |
| episodes.csv | 36000 | 56 | 121 | 0 / 0 |
| A2_oracle_ceiling.csv | 36 | 27 | 21 | 0 / 0 |
| A1_betabinom_fits.csv | 50 | 23 | 0.004 | 0 / 0 |
| A5_types.csv | 270 | 23 | 37 | 0 / 0 |
| A3_fixture_shift.csv | 135 | 22 | 0.016 | 0 / 0 |
| A1_icc.csv | 143 | 18 | 1 | 0 / 0 |
| A3_fixture_shift_per_init.csv | 4500 | 16 | 2 | 0 / 0 |
| labels_checks.json | 18 | 3 | 1 | 0 / 0 |
| dataset_checks.json | 27 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | task_rate | 0.544 | 0.54 | -0.004 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_task | 0.541787 | 0.538232 | -0.00355493 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_common | 0.539244 | 0.53609 | -0.00315384 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_task | 0.424561 | 0.425494 | 0.000933107 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | rho_common | 0.487796 | 0.487906 | 0.000110113 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | mu_common | 0.353768 | 0.353784 | 1.53151e-05 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | mu_common | 0.131584 | 0.131599 | 1.50503e-05 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | mu_common | 0.0746072 | 0.0746171 | 9.85085e-06 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | mu_common | 0.63164 | 0.63163 | -9.77046e-06 |
| A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | mu_common | 0.0772031 | 0.0772119 | 8.75238e-06 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | mu_common | 0.0432955 | 0.0433013 | 5.80138e-06 |
| A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | mu_common | 0.319865 | 0.31987 | 5.5263e-06 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | mu_common | 0.537483 | 0.537478 | -5.06564e-06 |
| A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | mu_common | 0.4432 | 0.443205 | 4.82086e-06 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | n_fail | 136 | 135 | -1 |
| A1_icc.csv | task=pooled | category=- | n_fail | 903 | 902 | -1 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_pair | 0.427567 | 0.428341 | 0.000774305 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_anova | 0.43383 | 0.434603 | 0.000772903 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_pair_init_hi | 0.563998 | 0.564643 | 0.00064538 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_anova_init_hi | 0.569716 | 0.570358 | 0.000641383 |
| A1_icc.csv | task=pooled | category=- | icc_anova_init_hi | 0.535356 | 0.535794 | 0.000437897 |
| A1_icc.csv | task=pooled | category=- | icc_pair_init_lo | 0.414643 | 0.414252 | -0.000390209 |
| A1_icc.csv | task=pooled | category=- | icc_pair_task_lo | 0.412447 | 0.412655 | 0.000208058 |
| A1_icc.csv | task=pooled | category=- | icc_anova_init_lo | 0.421516 | 0.421321 | -0.000194619 |
| A1_icc.csv | task=pooled | category=- | icc_anova_task_lo | 0.415834 | 0.416012 | 0.000177406 |
| A1_icc.csv | task=pooled | category=- | icc_anova | 0.485089 | 0.485178 | 8.89784e-05 |
| A1_icc.csv | task=pooled | category=- | icc_anova_task_hi | 0.557759 | 0.557841 | 8.22833e-05 |
| A1_icc.csv | task=pooled | category=- | icc_pair | 0.479218 | 0.479294 | 7.65669e-05 |
| A1_icc.csv | task=pooled | category=- | icc_pair_init_hi | 0.529178 | 0.529254 | 7.64058e-05 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_anova_init_lo | 0.280513 | 0.280449 | -6.38293e-05 |
| A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | icc_pair_init_lo | 0.274354 | 0.27429 | -6.36284e-05 |
| A1_icc.csv | task=pooled | category=- | icc_pair_task_hi | 0.556363 | 0.556424 | 6.11163e-05 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | observed | 6 | 4 | -2 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | observed | 7 | 9 | 2 |
| A1_k_distribution.csv | scope=pooled #3 | observed | 13 | 11 | -2 |
| A1_k_distribution.csv | scope=pooled #4 | observed | 16 | 18 | 2 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | observed | 7 | 8 | 1 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | observed | 9 | 8 | -1 |
| A1_k_distribution.csv | scope=pooled #2 | observed | 20 | 21 | 1 |
| A1_k_distribution.csv | scope=pooled #5 | observed | 16 | 15 | -1 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | binomial | 9.98391 | 9.77851 | -0.205391 |
| A1_k_distribution.csv | scope=pooled #5 | binomial | 12.2177 | 12.0123 | -0.205391 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | binomial | 5.88028 | 6.04457 | 0.164282 |
| A1_k_distribution.csv | scope=pooled #2 | binomial | 59.389 | 59.5533 | 0.164282 |
| A1_k_distribution.csv | scope=pooled #3 | binomial | 37.0078 | 37.1693 | 0.161438 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | binomial | 14.0302 | 14.1916 | 0.161438 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | betabinom_task | 8.83625 | 8.98992 | 0.153673 |
| A1_k_distribution.csv | scope=pooled | betabinom_task | 161.407 | 161.56 | 0.153673 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #6 | betabinom_common_icc | 13.7991 | 13.6519 | -0.147198 |
| A1_k_distribution.csv | scope=pooled #6 | betabinom_common_icc | 21.5641 | 21.4203 | -0.143772 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #6 | betabinom_task | 12.3206 | 12.1796 | -0.141023 |
| A1_k_distribution.csv | scope=pooled #6 | betabinom_task | 23.5842 | 23.4432 | -0.141023 |
| A1_k_distribution.csv | scope=pooled | betabinom_common_icc | 160.639 | 160.77 | 0.131609 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | betabinom_common_icc | 10.371 | 10.4995 | 0.128509 |
| A1_k_distribution.csv | scope=pooled #6 | binomial | 2.60988 | 2.52358 | -0.0862996 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #6 | binomial | 2.38212 | 2.29583 | -0.0862996 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | binomial | 16.7377 | 16.6597 | -0.0780323 |
| A1_k_distribution.csv | scope=pooled #4 | binomial | 25.8917 | 25.8136 | -0.0780323 |
| A1_k_distribution.csv | scope=pooled #5 | betabinom_task | 14.9839 | 14.9356 | -0.0483079 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | betabinom_task | 8.08112 | 8.03281 | -0.0483079 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | betabinom_task | 7.02077 | 7.06524 | 0.0444689 |
| A1_k_distribution.csv | scope=pooled #2 | betabinom_task | 20.9733 | 21.0178 | 0.0444689 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | binomial | 0.985812 | 1.02981 | 0.0440026 |
| A1_k_distribution.csv | scope=pooled | binomial | 112.884 | 112.928 | 0.0440026 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | betabinom_common_icc | 6.54835 | 6.58327 | 0.0349174 |
| A1_k_distribution.csv | scope=pooled #2 | betabinom_common_icc | 23.0069 | 23.038 | 0.0311276 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | betabinom_common_icc | 7.31036 | 7.28436 | -0.0260059 |
| A1_k_distribution.csv | scope=pooled #5 | betabinom_common_icc | 14.504 | 14.4782 | -0.02572 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | betabinom_task | 7.01593 | 6.9987 | -0.0172323 |
| A1_k_distribution.csv | scope=pooled #4 | betabinom_task | 13.871 | 13.8538 | -0.0172323 |
| A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | betabinom_common_icc | 5.88792 | 5.90062 | 0.0126971 |
| A1_k_distribution.csv | scope=pooled #13 | betabinom_common_icc | 46.1248 | 46.1363 | 0.0115244 |
| A1_k_distribution.csv | ... 70 more | | | | |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | pair_weight | 138761 | 138782 | 21 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | pair_weight | 138761 | 138782 | 21 |
| A2_oracle_ceiling.csv | model=per-task beta-binomial | pair_weight | 138761 | 138782 | 21 |
| A2_oracle_ceiling.csv | model=per-task beta-binomial | task3 | 0.875993 | 0.87629 | 0.000297423 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task3 | 0.898056 | 0.897983 | -7.30258e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task8 | 0.90115 | 0.901191 | 4.13279e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task7 | 0.901694 | 0.901735 | 4.11257e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task5 | 0.90597 | 0.906009 | 3.92766e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task4 | 0.907222 | 0.907261 | 3.83116e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task2 | 0.910693 | 0.910731 | 3.80276e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task3 | 0.90119 | 0.901161 | -2.93218e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task8 | 0.898039 | 0.898068 | 2.92669e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task7 | 0.898445 | 0.898474 | 2.91909e-05 |
| A2_oracle_ceiling.csv | model=per-task beta-binomial | auroc | 0.905541 | 0.905569 | 2.88005e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task5 | 0.901902 | 0.901931 | 2.8532e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task4 | 0.904456 | 0.904484 | 2.80306e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task2 | 0.905445 | 0.905473 | 2.7833e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | auroc | 0.913287 | 0.913314 | 2.64342e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task6 | 0.947399 | 0.94742 | 2.11502e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task6 | 0.941914 | 0.941933 | 1.92168e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task9 | 0.957071 | 0.957086 | 1.48615e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task9 | 0.96545 | 0.965464 | 1.44377e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task0 | 0.966426 | 0.966439 | 1.35327e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | auroc | 0.909538 | 0.909552 | 1.34111e-05 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task0 | 0.962972 | 0.962985 | 1.30409e-05 |
| A2_oracle_ceiling.csv | model=common-rho beta-binomial | task1 | 0.979136 | 0.979145 | 8.58949e-06 |
| A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task1 | 0.983505 | 0.983511 | 6.15575e-06 |
| A2_reference_auroc.csv | score=E_m1 | n_pairs | 138761 | 138782 | 21 |
| A2_reference_auroc.csv | score=E_m2 | n_pairs | 138761 | 138782 | 21 |
| A2_reference_auroc.csv | score=E_m3 | n_pairs | 138761 | 138782 | 21 |
| A2_reference_auroc.csv | score=E_m4 | n_pairs | 138761 | 138782 | 21 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m1 | n_pairs | 41489 | 41510 | 21 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m2 | n_pairs | 41489 | 41510 | 21 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m3 | n_pairs | 41489 | 41510 | 21 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m4 | n_pairs | 41489 | 41510 | 21 |
| A2_reference_auroc.csv | score=seed1_shifted_m2 | init_hi | 0.767887 | 0.76014 | -0.0077478 |
| A2_reference_auroc.csv | score=seed1_shifted_m3 | init_hi | 0.791404 | 0.784094 | -0.00731067 |
| A2_reference_auroc.csv | score=seed1_shifted_m2 | task_lo | 0.555978 | 0.54932 | -0.0066575 |
| A2_reference_auroc.csv | score=seed1_shifted_m4 | auroc | 0.724607 | 0.718477 | -0.00612984 |
| A2_reference_auroc.csv | score=seed1_shifted_m3 | auroc | 0.711773 | 0.705724 | -0.00604869 |
| A2_reference_auroc.csv | score=seed1_shifted_m5 | init_lo | 0.64157 | 0.635777 | -0.0057932 |
| A2_reference_auroc.csv | score=seed1_shifted_m3 | init_lo | 0.62598 | 0.620282 | -0.00569739 |
| A2_reference_auroc.csv | score=seed1_shifted_m2 | auroc | 0.692591 | 0.686948 | -0.00564295 |
| A2_reference_auroc.csv | score=seed1_shifted_m5 | auroc | 0.735331 | 0.729713 | -0.00561798 |
| A2_reference_auroc.csv | score=seed1_shifted_m4 | init_hi | 0.804599 | 0.799317 | -0.0052821 |
| A2_reference_auroc.csv | score=seed1_shifted_m3 | task_lo | 0.557195 | 0.55235 | -0.00484537 |
| A2_reference_auroc.csv | score=seed1_shifted_m4 | init_lo | 0.634206 | 0.629637 | -0.00456873 |
| A2_reference_auroc.csv | score=seed1_shifted_m1 | init_hi | 0.717649 | 0.713172 | -0.00447714 |
| A2_reference_auroc.csv | score=seed1_shifted_m1 | auroc | 0.654307 | 0.649938 | -0.00436954 |
| A2_reference_auroc.csv | score=seed1_shifted_m2 | init_lo | 0.61239 | 0.608051 | -0.0043393 |
| A2_reference_auroc.csv | score=seed1_shifted_m1 | init_lo | 0.588482 | 0.584448 | -0.00403374 |
| A2_reference_auroc.csv | score=seed1_shifted_m5 | init_hi | 0.819033 | 0.81518 | -0.0038531 |
| A2_reference_auroc.csv | score=seed1_shifted_m4 | task_lo | 0.557376 | 0.553767 | -0.00360938 |
| A2_reference_auroc.csv | score=seed1_shifted_m1 | task_lo | 0.545591 | 0.542581 | -0.00301075 |
| A2_reference_auroc.csv | score=seed1_shifted_m5 | task_lo | 0.558026 | 0.555308 | -0.00271771 |
| A2_reference_auroc.csv | score=seed1_shifted_m4 | task_hi | 0.841458 | 0.839868 | -0.00159061 |
| A2_reference_auroc.csv | score=seed1_shifted_m3 | task_hi | 0.824716 | 0.8233 | -0.00141601 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m3 | init_lo | 0.799454 | 0.800774 | 0.00131946 |
| A2_reference_auroc.csv | score=seed1_shifted_m5 | task_hi | 0.855343 | 0.854167 | -0.00117608 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m1 | init_lo | 0.707305 | 0.70824 | 0.000934213 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m2 | init_hi | 0.860895 | 0.861822 | 0.000926601 |
| A2_reference_auroc.csv | score=seed1_shifted_m2 | task_hi | 0.794238 | 0.793383 | -0.000855333 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m1 | init_hi | 0.801377 | 0.802075 | 0.000698097 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m4 | init_lo | 0.813552 | 0.813077 | -0.000475109 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m4 | init_hi | 0.897964 | 0.89842 | 0.000456586 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m2 | init_lo | 0.770647 | 0.7711 | 0.000453493 |
| A2_reference_auroc.csv | score=E_shifted_tasks_m1 | task_lo | 0.711858 | 0.712228 | 0.00036929 |
| A2_reference_auroc.csv | ... 26 more | | | | |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | d_init_hi | 0.184 | 0.2 | 0.016 |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | d | 0.084 | 0.096 | 0.012 |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | d_task_hi | 0.084 | 0.096 | 0.012 |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | d_init_lo | -0.004 | 0.008 | 0.012 |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | d_task_lo | 0.084 | 0.096 | 0.012 |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_counts={"5": | D1 | 0.368 | 0.38 | 0.012 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | D1 | 0.17381 | 0.183333 | 0.00952381 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | d_init_lo | 0.0103876 | 0.0175804 | 0.00719276 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | d | 0.0666667 | 0.0738095 | 0.00714286 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | d_task_lo | 0.010897 | 0.0176471 | 0.00675009 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | d_init_hi | 0.129549 | 0.1359 | 0.00635142 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_task_hi | 0.0872067 | 0.092 | 0.00479333 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_init_hi | 0.092 | 0.0952 | 0.0032 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_init_lo | 0.0256 | 0.0288 | 0.0032 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | d_task_hi | 0.133333 | 0.136471 | 0.00313725 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 3 (12.9-19.7 mm) | n_ref_counts={"5": 83} | D1 | 0.156627 | 0.154217 | -0.00240964 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 3 (12.9-19.7 mm) | n_ref_counts={"5": 83} | DE | 0.137349 | 0.13494 | -0.00240964 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d | 0.0576 | 0.06 | 0.0024 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | D1 | 0.1848 | 0.1872 | 0.0024 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": 84} | DE | 0.107143 | 0.109524 | 0.00238095 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_task_lo | 0.02638 | 0.0268143 | 0.000434286 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 3 (12.9-19.7 mm) | n_ref_counts={"5": 83} | d_init_lo | -0.0260974 | -0.0260974 | -6.93889e-18 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #37 | k_ref | 1 | 3 | 2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #28 | k_ref | 2 | 1 | -1 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #33 | k_ref | 2 | 1 | -1 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #9 | k_ref | 4 | 3 | -1 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #33 | d | 0 | 0.4 | 0.4 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #37 | D1 | 0.2 | 0.6 | 0.4 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #33 | D1 | 0.6 | 0.8 | 0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #28 | D1 | 0.4 | 0.2 | -0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #37 | d | -0.2 | 0 | 0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #9 | D1 | 0.2 | 0.4 | 0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #28 | DE | 0.6 | 0.4 | -0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #33 | DE | 0.6 | 0.4 | -0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #37 | DE | 0.4 | 0.6 | 0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #9 | DE | 0.4 | 0.6 | 0.2 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #28 | d | -0.2 | -0.2 | -5.55112e-17 |
| A3_fixture_shift_per_init.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | group=shifted #9 | d | -0.2 | -0.2 | 5.55112e-17 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #11 | n_pairs | 588 | 592 | 4 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 341 | 345 | 4 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #11 | n_pairs | 588 | 592 | 4 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 341 | 345 | 4 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #10 | n_pairs | 621 | 624 | 3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #9 | n_pairs | 669 | 672 | 3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 362 | 365 | 3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 402 | 405 | 3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #10 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #11 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #2 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #3 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #4 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #5 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #6 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #7 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #8 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #9 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #10 | n_pairs | 621 | 624 | 3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #9 | n_pairs | 669 | 672 | 3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 362 | 365 | 3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 402 | 405 | 3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #10 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #11 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #2 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #3 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #4 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #5 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #6 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #7 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #8 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #9 | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E | n_pairs_with_event | 127 | 124 | -3 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #2 | n_pairs | 850 | 852 | 2 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #3 | n_pairs | 838 | 840 | 2 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #4 | n_pairs | 824 | 826 | 2 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #5 | n_pairs | 806 | 808 | 2 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #6 | n_pairs | 788 | 790 | 2 |
| A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #7 | n_pairs | 770 | 772 | 2 |
| A4_event_aligned.csv | ... 458 more | | | | |
| A4_matched_pairs.csv | detector=samp_var | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=100 steps | fail_type=grasp_fail | pairs=E_with_campaign2_membe | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=100 steps | fail_type=lost_object | pairs=E_with_campaign2_memb | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=200 steps | fail_type=grasp_fail | pairs=E | n_pairs | 608 | 611 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=200 steps | fail_type=grasp_fail | pairs=E_with_campaign2_membe | n_pairs | 580 | 583 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=200 steps | fail_type=lost_object | pairs=E | n_pairs | 118 | 115 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=200 steps | fail_type=lost_object | pairs=E_with_campaign2_memb | n_pairs | 112 | 109 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=50 steps | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=50 steps | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=50 steps | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=50 steps | fail_type=lost_object | pairs=E_with_campaign2_membe | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.05 | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.05 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.05 | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.05 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.10 | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.10 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.10 | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.10 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.15 | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.15 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.15 | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.15 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.25 | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.25 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.25 | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.25 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.35 | fail_type=grasp_fail | pairs=E | n_pairs | 611 | 614 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.35 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 583 | 586 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.35 | fail_type=lost_object | pairs=E | n_pairs | 118 | 115 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.35 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 112 | 109 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.50 | fail_type=grasp_fail | pairs=E | n_pairs | 441 | 444 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.50 | fail_type=grasp_fail | pairs=E_with_campaign2_member | n_pairs | 422 | 425 | 3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.50 | fail_type=lost_object | pairs=E | n_pairs | 93 | 90 | -3 |
| A4_matched_pairs.csv | detector=samp_var | window=q=0.50 | fail_type=lost_object | pairs=E_with_campaign2_member | n_pairs | 88 | 85 | -3 |
| A4_matched_pairs.csv | detector=samp_var_cum | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 614 | 617 | 3 |
| A4_matched_pairs.csv | detector=samp_var_cum | window=100 steps | fail_type=grasp_fail | pairs=E_with_campaign2_m | n_pairs | 586 | 589 | 3 |
| A4_matched_pairs.csv | detector=samp_var_cum | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 127 | 124 | -3 |
| A4_matched_pairs.csv | detector=samp_var_cum | window=100 steps | fail_type=lost_object | pairs=E_with_campaign2_ | n_pairs | 121 | 118 | -3 |
| A4_matched_pairs.csv | ... 3471 more | | | | |
| A5_types.csv | stat=dt_event_diff_init_same_type | n_pairs | 21114 | 21151 | 37 |
| A5_types.csv | stat=types_n5_k3 | n_pairs | 48 | 54 | 6 |
| A5_types.csv | stat=types_n5_k2 | n_pairs | 26 | 22 | -4 |
| A5_types.csv | stat=types_n5_k4 | n_pairs | 64 | 60 | -4 |
| A5_types.csv | stat=dt_event_same_init_same_type | n_pairs | 892 | 895 | 3 |
| A5_types.csv | stat=types_n5_k2 | grasp_fail | 15 | 12 | -3 |
| A5_types.csv | stat=types_n5_k3 | grasp_fail | 27 | 30 | 3 |
| A5_types.csv | stat=dt_event_same_init_any | n_pairs | 1147 | 1149 | 2 |
| A5_types.csv | stat=type_agreement | n_pairs | 1526 | 1524 | -2 |
| A5_types.csv | stat=types_n5_k1 | grasp_fail | 7 | 9 | 2 |
| A5_types.csv | stat=types_n5_k3 | carry_no_place | 4 | 6 | 2 |
| A5_types.csv | stat=types_n5_k4 | carry_no_place | 5 | 3 | -2 |
| A5_types.csv | stat=types_n5_k4 | grasp_fail | 34 | 32 | -2 |
| A5_types.csv | stat=type_agreement | n_inits | 211 | 210 | -1 |
| A5_types.csv | stat=types_n5_k1 | carry_no_place | 2 | 1 | -1 |
| A5_types.csv | stat=types_n5_k1 | n_pairs | 20 | 21 | 1 |
| A5_types.csv | stat=types_n5_k2 | lost_object | 3 | 2 | -1 |
| A5_types.csv | stat=types_n5_k3 | slow | 1 | 2 | 1 |
| A5_types.csv | stat=type_agreement | kappa_hi | 0.542038 | 0.543186 | 0.0011483 |
| A5_types.csv | stat=type_agreement | pe | 0.48324 | 0.484095 | 0.000855811 |
| A5_types.csv | stat=type_agreement | kappa_lo | 0.361771 | 0.36122 | -0.000550959 |
| A5_types.csv | stat=type_agreement | kappa | 0.454714 | 0.454364 | -0.000349459 |
| A5_types.csv | stat=type_agreement | po | 0.718218 | 0.718504 | 0.000286375 |
| A6_gate.csv | row 3 | refused_succ | 50 | 47 | -3 |
| A6_gate.csv | row 1 | refused_fail | 429 | 427 | -2 |
| A6_gate.csv | row 1 | refused_succ | 159 | 157 | -2 |
| A6_gate.csv | row 4 | hist_fail | 466 | 464 | -2 |
| A6_gate.csv | row 4 | hist_succ | 1034 | 1036 | 2 |
| A6_gate.csv | row 5 | hist_fail | 466 | 464 | -2 |
| A6_gate.csv | row 5 | hist_succ | 1034 | 1036 | 2 |
| A6_gate.csv | row 5 | refused_fail | 236 | 234 | -2 |
| A6_gate.csv | row 5 | refused_succ | 64 | 62 | -2 |
| A6_gate.csv | row 6 | hist_fail | 466 | 464 | -2 |
| A6_gate.csv | row 6 | hist_succ | 1034 | 1036 | 2 |
| A6_gate.csv | row 1 | hist_fail | 147 | 146 | -1 |
| A6_gate.csv | row 1 | hist_succ | 353 | 354 | 1 |
| A6_gate.csv | row 10 | hist_fail | 625 | 624 | -1 |
| A6_gate.csv | row 10 | hist_succ | 1375 | 1376 | 1 |
| A6_gate.csv | row 2 | hist_fail | 303 | 302 | -1 |
| A6_gate.csv | row 2 | hist_succ | 697 | 698 | 1 |
| A6_gate.csv | row 2 | refused_fail | 410 | 411 | 1 |
| A6_gate.csv | row 2 | refused_succ | 193 | 192 | -1 |
| A6_gate.csv | row 3 | hist_fail | 303 | 302 | -1 |
| A6_gate.csv | row 3 | hist_succ | 697 | 698 | 1 |
| A6_gate.csv | row 4 | eval_fail | 325 | 326 | 1 |
| A6_gate.csv | row 4 | eval_succ | 675 | 674 | -1 |
| A6_gate.csv | row 4 | refused_fail | 304 | 305 | 1 |
| A6_gate.csv | row 4 | refused_succ | 158 | 157 | -1 |
| A6_gate.csv | row 5 | eval_fail | 325 | 326 | 1 |
| A6_gate.csv | row 5 | eval_succ | 675 | 674 | -1 |
| A6_gate.csv | row 6 | eval_fail | 325 | 326 | 1 |
| A6_gate.csv | row 6 | eval_succ | 675 | 674 | -1 |
| A6_gate.csv | row 7 | hist_fail | 625 | 624 | -1 |
| A6_gate.csv | row 7 | hist_succ | 1375 | 1376 | 1 |
| A6_gate.csv | row 8 | hist_fail | 625 | 624 | -1 |
| A6_gate.csv | row 8 | hist_succ | 1375 | 1376 | 1 |
| A6_gate.csv | row 8 | refused_fail | 140 | 141 | 1 |
| A6_gate.csv | row 8 | refused_succ | 47 | 46 | -1 |
| A6_gate.csv | row 9 | hist_fail | 625 | 624 | -1 |
| A6_gate.csv | row 9 | hist_succ | 1375 | 1376 | 1 |
| A6_gate.csv | row 9 | refused_fail | 106 | 105 | -1 |
| A6_gate.csv | row 5 | ft_eval_lo | 0.662327 | 0.650639 | -0.0116881 |
| A6_gate.csv | row 5 | ft_eval_hi | 0.787425 | 0.778853 | -0.00857254 |
| A6_gate.csv | ... 112 more | | | | |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init32 | task=nom_long/K | T_steps | 500 | 379 | -121 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed4|init36 | task=nom_long/K | T_steps | 414 | 500 | 86 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | task=nom_long/KI | T_steps | 500 | 415 | -85 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T_steps | 343 | 283 | -60 |
| episodes.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | T_steps | 494 | 435 | -59 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | task=nom_long/K | T_steps | 500 | 441 | -59 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init30 | task=nom_long/K | T_steps | 434 | 469 | 35 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | task=nom_long/K | T_steps | 450 | 482 | 32 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T_steps | 363 | 339 | -24 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init36 | task=nom_long/K | T_steps | 481 | 500 | 19 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | T_steps | 368 | 353 | -15 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init9 | task=nom_long/KI | T_steps | 385 | 372 | -13 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init32 | task=nom_long/K | n_calls | 50 | 38 | -12 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed5|init35 | task=nom_long/K | T_steps | 358 | 370 | 12 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init8 | task=nom_long/KI | n_calls | 50 | 42 | -8 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed4|init36 | task=nom_long/K | n_calls | 42 | 50 | 8 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init36 | ta | T_steps | 272 | 266 | -6 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 35 | 29 | -6 |
| episodes.csv | key=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|see | n_calls | 50 | 44 | -6 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init27 | task=nom_long/K | n_calls | 50 | 45 | -5 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init0 | tas | T_steps | 251 | 247 | -4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | task=nom_long/K | n_calls | 45 | 49 | 4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init19 | task=nom_long/K | T_steps | 377 | 381 | 4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init49 | task=nom_long/K | T_steps | 445 | 449 | 4 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init2 | tas | T_steps | 227 | 230 | 3 |
| episodes.csv | key=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_clo | n_calls | 37 | 34 | -3 |
| episodes.csv | key=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init30 | task=nom_long/K | n_calls | 44 | 47 | 3 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init1 | tas | T_steps | 235 | 237 | 2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed3|init41 | ta | T_steps | 275 | 273 | -2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init46 | ta | T_steps | 226 | 228 | 2 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init10 | ta | T_steps | 244 | 243 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init18 | ta | T_steps | 242 | 243 | 1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init49 | ta | T_steps | 242 | 241 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init0 | tas | n_calls | 26 | 25 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init24 | ta | T_steps | 229 | 228 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed2|init41 | ta | T_steps | 274 | 273 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init36 | ta | n_calls | 28 | 27 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init4 | tas | T_steps | 239 | 238 | -1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init45 | ta | T_steps | 237 | 238 | 1 |
| episodes.csv | key=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed4|init47 | ta | T_steps | 258 | 259 | 1 |
| episodes.csv | ... 16 more | | | | |
| labels_checks.json | (top) | c2_replay_cond_mismatch_steps | 63 | 64 | 1 |
| labels_checks.json | c2_types | carry_no_place | 29 | 28 | -1 |
| labels_checks.json | c2_types | slow | 12 | 13 | 1 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 1 / E, m = 1 | same-task pairs | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 1 / E, m = 2 | same-task pairs | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 1 / E, m = 3 | same-task pairs | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 1 / E, m = 4 | same-task pairs | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 2 / E episodes, sam | same-task pairs | 41489 | 41510 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 2 / E episodes, sam | same-task pairs | 41489 | 41510 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 2 / E episodes, sam | same-task pairs | 41489 | 41510 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (SmolVLA) / table 2 / E episodes, sam | same-task pairs | 41489 | 41510 | 21 |
| summary.md | A5. Failure types among exact replicates (SmolVLA) / table 1 /  |  | failures | 48 | 54 | 6 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 7 / E | stac_single (cumulati | d=+50 #2 | 588 | 592 | 4 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 7 / E | tce (per call) | d=+50 #2 | 588 | 592 | 4 |
| summary.md | A5. Failure types among exact replicates (SmolVLA) / table 1 /  |  #2 | failures | 64 | 60 | -4 |
| summary.md | A5. Failure types among exact replicates (SmolVLA) / table 1 /  |  |  |  |  | failures | 26 | 22 | -4 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #2 | grasp_fail #4 | 441 | 444 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #2 | lost_object #4 | 93 | 90 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #3 | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #3 | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #4 | grasp_fail #4 | 608 | 611 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var #4 | lost_object #4 | 118 | 115 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #2 | grasp_fail #4 | 441 | 444 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #2 | lost_object #4 | 93 | 90 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #3 | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #3 | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #4 | grasp_fail #4 | 608 | 611 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum #4 | lost_object #4 | 118 | 115 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / samp_var_cum | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #2 | grasp_fail #4 | 441 | 444 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #2 | lost_object #4 | 93 | 90 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #3 | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #3 | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #4 | grasp_fail #4 | 608 | 611 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy #4 | lost_object #4 | 118 | 115 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_energy | lost_object #4 | 127 | 124 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_single #2 | grasp_fail #4 | 441 | 444 | 3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_single #2 | lost_object #4 | 93 | 90 | -3 |
| summary.md | A4. Matched pairs inside one initial state (SmolVLA) / table 6 / stac_single #3 | grasp_fail #4 | 614 | 617 | 3 |
| summary.md | ... 969 more | | | | |

Interval statements that changed: 1558; 7 of them are differences (the zero test applies to these only, --zero-diff-only); **1 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_co | d_init | [-0.003999999999999998, 0.184] | [0.008000000000000007, 0.2] | includes 0 | **excludes 0** |
| A3_fixture_shift.csv | group=shifted | subset=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | n_ref_co | d_task | [0.084, 0.08400000000000002] | [0.096, 0.09600000000000003] | excludes 0 | excludes 0 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_init | [0.0256, 0.09200000000000003] | [0.02879999999999999, 0.09520000000000002] | excludes 0 | excludes 0 |
| A3_fixture_shift.csv | group=shifted | subset=all | n_ref_counts={"5": 250} | d_task | [0.026379999999999994, 0.08720666666666668] | [0.026814285714285728, 0.092] | excludes 0 | excludes 0 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": | d_init | [0.010387602088633017, 0.12954857642357642] | [0.017580357142857144, 0.13590000000000002] | excludes 0 | excludes 0 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 1 (1.2-8.1 mm) | n_ref_counts={"5": | d_task | [0.010896969696969702, 0.13333333333333333] | [0.017647058823529415, 0.13647058823529415] | excludes 0 | excludes 0 |
| A3_fixture_shift.csv | group=shifted | subset=fixture shift tertile 3 (12.9-19.7 mm) | n_ref_counts={"5 | d_init | [-0.02609743321110529, 0.07629155565851964] | [-0.026097433211105296, 0.07629155565851964] | includes 0 | includes 0 |

