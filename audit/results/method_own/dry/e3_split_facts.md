PARTIAL DATA — 4032 of 6000 keys

# Development protocol of the own-rollout screening harness ([exp-E3], scripts/e3_protocol.py)

Valid sets built {1: '2026-11-20 04:18:16', 2: '2026-11-20 04:18:20'}; keys md5 70ca3241dd4bf2310803afabf81ccbc4; lock.json md5 c650dc818506733712c5be8c210c7f37, dev.json md5 a4d361c98c1500919bc4bb9ab150ef70 (cache/e3/protocol_dry).

LOCK = test episodes of own-audit folds seen_4 and unseen_4 of every suite, extended to every rollout of a locked scene (campaigns 1 and 2) and every episode of an unseen-locked task.
Unseen-locked tasks: put_the_cream_cheese_in_the_bowl, turn_on_the_stove, LIVING_ROOM_SCENE2_put_both_the_cream_ch, STUDY_SCENE1_pick_up_the_book_and_place_, pick_up_the_milk_and_place_it_in_the_bas, pick_up_the_tomato_sauce_and_place_it_in, pick_up_the_black_bowl_on_the_cookie_box, pick_up_the_black_bowl_on_the_wooden_cab.

Fold construction vs the real ownaudit_folds.py output in scratch/g0b/out/dry4/root/results/own/audit/folds: ALL EQUAL (40 folds in 4 suites)

| suite | campaign | episodes | locked | locked failures | dev | dev failures | dev scenes | dev tasks |
|---|---|---|---|---|---|---|---|---|
| libero_10 | 1 | 1000 | 360 | 84 | 640 | 228 | 320 | 8 |
| libero_10 | 2 | 1432 | 457 | 123 | 975 | 361 | 320 | 8 |
| libero_spatial | 1 | 530 | 186 | 32 | 344 | 67 | 272 | 8 |
| libero_goal | 1 | 550 | 206 | 30 | 344 | 28 | 240 | 8 |
| libero_object | 1 | 520 | 184 | 17 | 336 | 16 | 264 | 8 |

Inner parts and halves of the development episodes (campaign 1 = main panel; campaign 2 = LIBERO-10 replicates):

| protocol | suite | part | half | c1 episodes | c1 failures | c2 episodes | c2 failures | scenes | tasks |
|---|---|---|---|---|---|---|---|---|---|
| seen | libero_10 | 0 | 0 | 160 | 56 | 251 | 95 | 80 | 8 |
| seen | libero_10 | 0 | 1 | 160 | 57 | 241 | 98 | 80 | 8 |
| seen | libero_10 | 1 | 0 | 160 | 58 | 237 | 78 | 80 | 8 |
| seen | libero_10 | 1 | 1 | 160 | 57 | 246 | 90 | 80 | 8 |
| seen | libero_goal | 0 | 0 | 86 | 5 | 0 | 0 | 60 | 8 |
| seen | libero_goal | 0 | 1 | 86 | 7 | 0 | 0 | 60 | 8 |
| seen | libero_goal | 1 | 0 | 86 | 8 | 0 | 0 | 60 | 8 |
| seen | libero_goal | 1 | 1 | 86 | 8 | 0 | 0 | 60 | 8 |
| seen | libero_object | 0 | 0 | 84 | 2 | 0 | 0 | 66 | 8 |
| seen | libero_object | 0 | 1 | 84 | 5 | 0 | 0 | 66 | 8 |
| seen | libero_object | 1 | 0 | 84 | 4 | 0 | 0 | 66 | 8 |
| seen | libero_object | 1 | 1 | 84 | 5 | 0 | 0 | 66 | 8 |
| seen | libero_spatial | 0 | 0 | 87 | 17 | 0 | 0 | 68 | 8 |
| seen | libero_spatial | 0 | 1 | 85 | 16 | 0 | 0 | 68 | 8 |
| seen | libero_spatial | 1 | 0 | 86 | 16 | 0 | 0 | 68 | 8 |
| seen | libero_spatial | 1 | 1 | 86 | 18 | 0 | 0 | 68 | 8 |
| unseen | libero_10 | 0 | 0 | 160 | 51 | 258 | 88 | 80 | 2 |
| unseen | libero_10 | 0 | 1 | 160 | 51 | 212 | 80 | 80 | 2 |
| unseen | libero_10 | 1 | 0 | 160 | 50 | 242 | 72 | 80 | 2 |
| unseen | libero_10 | 1 | 1 | 160 | 76 | 263 | 121 | 80 | 2 |
| unseen | libero_goal | 0 | 0 | 88 | 8 | 0 | 0 | 48 | 2 |
| unseen | libero_goal | 0 | 1 | 72 | 0 | 0 | 0 | 56 | 2 |
| unseen | libero_goal | 1 | 0 | 96 | 10 | 0 | 0 | 64 | 2 |
| unseen | libero_goal | 1 | 1 | 88 | 10 | 0 | 0 | 72 | 2 |
| unseen | libero_object | 0 | 0 | 64 | 1 | 0 | 0 | 56 | 2 |
| unseen | libero_object | 0 | 1 | 96 | 0 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 1 | 0 | 112 | 9 | 0 | 0 | 80 | 2 |
| unseen | libero_object | 1 | 1 | 64 | 6 | 0 | 0 | 48 | 2 |
| unseen | libero_spatial | 0 | 0 | 96 | 2 | 0 | 0 | 72 | 2 |
| unseen | libero_spatial | 0 | 1 | 88 | 20 | 0 | 0 | 64 | 2 |
| unseen | libero_spatial | 1 | 0 | 88 | 7 | 0 | 0 | 72 | 2 |
| unseen | libero_spatial | 1 | 1 | 72 | 38 | 0 | 0 | 64 | 2 |

Invariants checked: every scene in exactly one (part, half) per protocol; unseen parts task-disjoint; no development episode or scene is locked.
