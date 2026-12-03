DEVELOPMENT DATA — LIBERO-10 development scenes of the DR-E1 protocol (locked scenes never read)

# Rehearsal-informed monitoring on development scenes ([exp-E3], scripts/e3_rim_dev.py; commit c90efa7, 2026-11-20 12:15)

Rows marked P are PRIVILEGED (need a simulator copy of the scene); the geometry row is deployable. d = difference to STAC-Single on the same episodes, [scene] [task] bootstrap intervals. run0 = prior only, before the first action (every monitor is at 50 there). Scene-geometry baseline: built from results/pre/main (M6, signal b; stage: S-C1   mode: real   finished: 2026-11-20 11:22:21   failed steps: 0).

| row | P | episodes (fail) / scenes | run0 | run25 | d run25 [scene] [task] | run50 | d run50 | paper (STAC) | far sd | frontier free d 3-12 % [task] | free at 10 % | charged d 3-12 % [task] | charge (points) | break-even sim speed-up |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rim_exact_m1_stac | P | 1760 (673) / 320 | 74.3 | 80.8 | +10.6 [+6.9, +14.7] [+5.5, +15.9] | 86.5 | +1.9 | 87.2 (73.2) | 14.2 | +6.6 [-2.9, +16.0] | +3.1 | -180.6 [-252.3, -150.0] | 187 | 28.4x |
| rim_exact_m1_all_gbt | P | 1760 (673) / 320 | 74.3 | 81.0 | +10.8 [+7.0, +15.0] [+5.1, +16.7] | 86.1 | +1.5 | 87.0 (73.2) | 15.7 | +8.8 [-1.0, +19.2] | +8.0 | -178.4 [-249.2, -146.9] | 187 | 21.3x |
| rim_exact_m2_stac | P | 1760 (673) / 320 | 79.2 | 83.4 | +13.2 [+8.8, +17.7] [+6.9, +19.9] | 87.7 | +3.0 | 88.6 (73.2) | 15.2 | +7.7 [-1.4, +19.7] | +4.9 | -366.6 [-533.9, -303.5] | 374 | 48.5x |
| rim_exact_m2_all_gbt | P | 1760 (673) / 320 | 79.2 | 82.8 | +12.7 [+8.5, +17.0] [+6.5, +18.8] | 87.3 | +2.7 | 88.4 (73.2) | 16.4 | +8.4 [+0.3, +22.6] | +8.8 | -365.9 [-530.3, -301.8] | 374 | 44.6x |
| rim_exact_m4_stac | P | 1760 (673) / 320 | 83.2 | 85.7 | +15.5 [+10.9, +20.3] [+7.8, +23.6] | 88.5 | +3.9 | 90.0 (73.2) | 17.2 | +11.1 [+1.0, +23.4] | +13.7 | -737.6 [-1083.8, -607.6] | 749 | 67.4x |
| rim_exact_m4_all_gbt | P | 1760 (673) / 320 | 83.2 | 85.2 | +15.0 [+10.5, +19.7] [+7.6, +22.5] | 88.2 | +3.5 | 89.8 (73.2) | 18.7 | +12.7 [+2.3, +25.3] | +15.9 | -735.9 [-1081.3, -606.7] | 749 | 58.9x |
| rim_disp_1mm_stac | P | 1440 (566) / 320 | 69.1 | 78.3 | +7.8 [+4.4, +11.5] [+2.0, +13.9] | 85.6 | +1.2 | 84.8 (73.3) | 16.8 | +9.2 [-1.8, +14.7] | +5.3 | -166.3 [-243.7, -139.0] | 176 | 19.0x |
| rim_disp_1mm_all_gbt | P | 1440 (566) / 320 | 69.1 | 77.7 | +7.3 [+4.0, +10.8] [+1.6, +13.1] | 84.8 | +0.4 | 84.7 (73.3) | 18.8 | +7.7 [-1.1, +16.9] | +7.4 | -167.8 [-241.2, -136.8] | 176 | 22.8x |
| rim_disp_3mm_stac | P | 1440 (566) / 320 | 61.1 | 72.8 | +2.4 [-0.5, +5.3] [+0.7, +4.3] | 85.5 | +1.0 | 81.9 (73.3) | 18.5 | +6.0 [-3.2, +12.9] | +5.1 | -170.4 [-254.1, -144.9] | 176 | 29.6x |
| rim_disp_3mm_all_gbt | P | 1440 (566) / 320 | 61.1 | 73.1 | +2.6 [-0.8, +6.0] [-0.4, +4.9] | 84.6 | +0.2 | 82.9 (73.3) | 18.8 | +8.4 [-1.7, +15.9] | +8.2 | -167.9 [-250.9, -140.1] | 176 | 20.9x |
| rim_disp_10mm_subset_stac | P | 763 (300) / 170 | 58.7 | 70.4 | +3.0 [-0.6, +6.7] [-2.1, +7.0] | 85.1 | +0.7 | 80.1 (67.7) | 28.2 | +5.9 [-7.5, +16.5] | -2.0 | -185.4 [-258.7, -158.2] | 191 | 32.3x |
| rim_disp_10mm_subset_all_gbt | P | 763 (300) / 170 | 58.7 | 70.4 | +3.0 [-1.4, +7.5] [-2.7, +8.5] | 83.2 | -1.2 | 80.5 (67.7) | 28.2 | +10.0 [-3.1, +18.9] | +8.4 | -181.3 [-256.0, -154.6] | 191 | 19.2x |
| rim_disp_3mm_m2_stac | P | 796 (316) / 227 | 65.5 | 74.2 | +5.4 [+1.8, +9.5] [+1.5, +8.6] | 87.0 | +1.1 | 84.2 (73.9) | 25.9 | +5.0 [-5.1, +13.8] | +6.1 | -345.9 [-555.0, -273.9] | 351 | 69.8x |
| rim_disp_3mm_m2_all_gbt | P | 796 (316) / 227 | 65.5 | 75.1 | +6.3 [+2.2, +10.6] [+0.8, +10.9] | 85.2 | -0.6 | 84.6 (73.9) | 23.3 | +7.7 [-4.9, +15.6] | +7.0 | -343.3 [-555.2, -272.8] | 351 | 45.9x |
| rim_disp_3mm_m1_on_m2set_stac | P | 796 (316) / 227 | 62.0 | 70.9 | +2.1 [-1.3, +5.5] [-0.0, +4.4] | 86.1 | +0.3 | 83.5 (73.9) | 25.6 | +6.3 [-5.0, +13.0] | +9.5 | -169.8 [-275.1, -137.3] | 176 | 27.9x |
| rim_disp_3mm_m1_on_m2set_all_gbt | P | 796 (316) / 227 | 62.0 | 73.2 | +4.4 [+0.4, +8.6] [-0.3, +8.5] | 85.0 | -0.8 | 84.4 (73.9) | 22.1 | +5.6 [-4.2, +16.1] | +7.3 | -170.6 [-273.9, -135.9] | 176 | 31.7x |
| rim_geometry_pre_stac |  | 1760 (673) / 320 | 53.6 | 70.8 | +0.6 [-0.6, +2.1] [-0.4, +2.2] | 85.0 | +0.4 | 81.2 (73.2) | 20.3 | +2.6 [-4.4, +12.1] | +4.1 | +2.6 [-4.4, +12.1] | 0 | – |
| rim_geometry_pre_all_gbt |  | 1760 (673) / 320 | 47.5 | 71.1 | +0.9 [-2.3, +3.6] [-2.6, +4.7] | 83.0 | -1.6 | 82.3 (73.2) | 18.5 | +7.1 [-2.3, +15.3] | +5.0 | +7.1 [-2.3, +15.3] | 0 | – |

Frontier: gate + timer + alarm on the composed score vs gate + timer + STAC-Single alarm (DR-M5; parameters on one half of a part, evaluated on the other). CHARGED: every evaluated attempt is preceded by its m rehearsals; each costs its own duration in policy calls at simulator real time, counted as failing time not saved (total rehearsal time of all attempts / total failing time, per bootstrap draw); 'charge' = that subtraction in points; break-even = the simulator speed-up at which the charged gain is zero.

## Fitted shrinkage and weights (per part: the model of part j is fitted on part 1 - j)

| row | kappa part 0 / 1 | a part 0 / 1 | b part 0 / 1 |
|---|---|---|---|
| rim_exact_m1_stac | 1.0 / 1.0 | 0.797 / 0.599 | 1.445 / 1.379 |
| rim_exact_m1_all_gbt | 1.0 / 1.0 | 0.774 / 0.561 | 0.986 / 0.957 |
| rim_exact_m2_stac | 1.0 / 1.0 | 0.772 / 0.662 | 1.385 / 1.332 |
| rim_exact_m2_all_gbt | 1.0 / 1.0 | 0.756 / 0.629 | 0.944 / 0.922 |
| rim_exact_m4_stac | 1.0 / 1.0 | 0.813 / 0.696 | 1.334 / 1.260 |
| rim_exact_m4_all_gbt | 1.0 / 1.0 | 0.803 / 0.666 | 0.906 / 0.872 |
| rim_disp_1mm_stac | 2.0 / 2.0 | 0.674 / 0.638 | 1.412 / 1.431 |
| rim_disp_1mm_all_gbt | 2.0 / 2.0 | 0.619 / 0.591 | 0.978 / 0.994 |
| rim_disp_3mm_stac | 8.0 / 2.0 | 0.193 / 0.508 | 1.453 / 1.402 |
| rim_disp_3mm_all_gbt | 8.0 / 2.0 | 0.128 / 0.447 | 1.008 / 0.977 |
| rim_disp_10mm_subset_stac | 4.0 / 8.0 | 0.806 / 0.290 | 1.501 / 1.236 |
| rim_disp_10mm_subset_all_gbt | 4.0 / 8.0 | 0.696 / 0.210 | 1.029 / 0.865 |
| rim_disp_3mm_m2_stac | 8.0 / 4.0 | 0.278 / 0.531 | 1.467 / 1.463 |
| rim_disp_3mm_m2_all_gbt | 8.0 / 4.0 | 0.205 / 0.448 | 1.016 / 1.009 |
| rim_disp_3mm_m1_on_m2set_stac | 8.0 / 2.0 | 0.148 / 0.538 | 1.448 / 1.469 |
| rim_disp_3mm_m1_on_m2set_all_gbt | 8.0 / 2.0 | 0.082 / 0.477 | 1.006 / 1.012 |
| rim_geometry_pre_stac | None / None | 0.264 / 0.037 | 1.508 / 1.415 |
| rim_geometry_pre_all_gbt | None / None | 0.228 / -0.029 | 1.047 / 0.991 |

(481.9 s)
