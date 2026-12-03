# Development protocol of the own-rollout screening harness ([exp-E3], scripts/e3_protocol.py)

Valid sets built {1: '2026-11-20 10:47:10', 2: '2026-11-20 07:06:43'}; keys md5 ca9bbe983bac35b0b531d956a2aa1bbd; lock.json md5 2c9a2f5bcef5e0c2447610579d9cb8d1, dev.json md5 048b451048672ac1c4386ae5c54efa13 (cache/e3/protocol).

LOCK = test episodes of own-audit folds seen_4 and unseen_4 of every suite, extended to every rollout of a locked scene (campaigns 1 and 2) and every episode of an unseen-locked task.
Unseen-locked tasks: put_the_cream_cheese_in_the_bowl, turn_on_the_stove, LIVING_ROOM_SCENE2_put_both_the_cream_ch, STUDY_SCENE1_pick_up_the_book_and_place_, pick_up_the_milk_and_place_it_in_the_bas, pick_up_the_tomato_sauce_and_place_it_in, pick_up_the_black_bowl_on_the_cookie_box, pick_up_the_black_bowl_on_the_wooden_cab.

| suite | campaign | episodes | locked | locked failures | dev | dev failures | dev scenes | dev tasks |
|---|---|---|---|---|---|---|---|---|
| libero_10 | 1 | 1000 | 360 | 84 | 640 | 228 | 320 | 8 |
| libero_10 | 2 | 2000 | 720 | 162 | 1280 | 482 | 320 | 8 |
| libero_spatial | 1 | 1000 | 360 | 65 | 640 | 149 | 320 | 8 |
| libero_goal | 1 | 1000 | 360 | 64 | 640 | 62 | 320 | 8 |
| libero_object | 1 | 1000 | 360 | 34 | 640 | 36 | 320 | 8 |

Inner parts and halves of the development episodes (campaign 1 = main panel; campaign 2 = LIBERO-10 replicates):

| protocol | suite | part | half | c1 episodes | c1 failures | c2 episodes | c2 failures | scenes | tasks |
|---|---|---|---|---|---|---|---|---|---|
| seen | libero_10 | 0 | 0 | 160 | 56 | 320 | 121 | 80 | 8 |
| seen | libero_10 | 0 | 1 | 160 | 57 | 320 | 134 | 80 | 8 |
| seen | libero_10 | 1 | 0 | 160 | 58 | 320 | 113 | 80 | 8 |
| seen | libero_10 | 1 | 1 | 160 | 57 | 320 | 114 | 80 | 8 |
| seen | libero_goal | 0 | 0 | 160 | 16 | 0 | 0 | 80 | 8 |
| seen | libero_goal | 0 | 1 | 160 | 15 | 0 | 0 | 80 | 8 |
| seen | libero_goal | 1 | 0 | 160 | 15 | 0 | 0 | 80 | 8 |
| seen | libero_goal | 1 | 1 | 160 | 16 | 0 | 0 | 80 | 8 |
| seen | libero_object | 0 | 0 | 160 | 11 | 0 | 0 | 80 | 8 |
| seen | libero_object | 0 | 1 | 160 | 7 | 0 | 0 | 80 | 8 |
| seen | libero_object | 1 | 0 | 160 | 10 | 0 | 0 | 80 | 8 |
| seen | libero_object | 1 | 1 | 160 | 8 | 0 | 0 | 80 | 8 |
| seen | libero_spatial | 0 | 0 | 160 | 37 | 0 | 0 | 80 | 8 |
| seen | libero_spatial | 0 | 1 | 160 | 36 | 0 | 0 | 80 | 8 |
| seen | libero_spatial | 1 | 0 | 160 | 37 | 0 | 0 | 80 | 8 |
| seen | libero_spatial | 1 | 1 | 160 | 39 | 0 | 0 | 80 | 8 |
| unseen | libero_10 | 0 | 0 | 160 | 51 | 320 | 107 | 80 | 2 |
| unseen | libero_10 | 0 | 1 | 160 | 51 | 320 | 115 | 80 | 2 |
| unseen | libero_10 | 1 | 0 | 160 | 50 | 320 | 101 | 80 | 2 |
| unseen | libero_10 | 1 | 1 | 160 | 76 | 320 | 159 | 80 | 2 |
| unseen | libero_goal | 0 | 0 | 160 | 21 | 0 | 0 | 80 | 2 |
| unseen | libero_goal | 0 | 1 | 160 | 4 | 0 | 0 | 80 | 2 |
| unseen | libero_goal | 1 | 0 | 160 | 16 | 0 | 0 | 80 | 2 |
| unseen | libero_goal | 1 | 1 | 160 | 21 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 0 | 0 | 160 | 6 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 0 | 1 | 160 | 0 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 1 | 0 | 160 | 16 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 1 | 1 | 160 | 14 | 0 | 0 | 80 | 2 |
| unseen | libero_spatial | 0 | 0 | 160 | 6 | 0 | 0 | 80 | 2 |
| unseen | libero_spatial | 0 | 1 | 160 | 46 | 0 | 0 | 80 | 2 |
| unseen | libero_spatial | 1 | 0 | 160 | 17 | 0 | 0 | 80 | 2 |
| unseen | libero_spatial | 1 | 1 | 160 | 80 | 0 | 0 | 80 | 2 |

Invariants checked: every scene in exactly one (part, half) per protocol; unseen parts task-disjoint; no development episode or scene is locked.
