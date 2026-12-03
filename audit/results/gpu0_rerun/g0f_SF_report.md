# Stage S-F (π0 checkpoint): what ran, and the prediction inputs as numbers

[exp-G0F], 2026-11-21. Runbook: `results/gpu0_rerun/g0f_runbook_S-F.md`. CPU only throughout
(`CUDA_VISIBLE_DEVICES=""`; GPU 1 was running campaign 10); threads 1; at most 4 processes, nice 15.

## Steps (times from `date`)

| time | step | result |
|---|---|---|
| 13:53 | 1. chain check | `chain done` 13:43; all six `*_gpu1` targets DONE with `scene_check.json` complete (1,074 / 100 / 100 / 20 / 2 / 51 keys, 0 failing rows); both `eval_info.json` present |
| 13:53-13:54 | 3. `g0f_pi0_build_valid.py` | rc 0; `data/pi0_nominal/campaign3b_valid` COMPLETE: 1,500 keys = 426 GPU-1 originals + 1,074 GPU-1 re-runs, every record gpu '1', 1,500 links, none dangling; the chain's check agrees key by key; the five diagnosis / validation `*_gpu1` sets usable as they are (E5 not needed). Commit bccd0e9 |
| 13:54 | 4. `g0f_pi0_effect.py` | rc 0 -> `pi0_campaign3b_effect.md` |
| 13:55 | 5. pre-S-F copy, `check S-F --real` | `scratch/g0f/pre_SF/` (35 MB); "S-F: inputs complete" |
| 13:55-13:56 | 5. `g0b_rebuild.sh S-F` (run 1, 4 workers; checkpoint 214d7a5) | **F01 rc 1** after 42 s: race in the label replay (below); F02 / F03 not run; stopped and reported |
| 13:58 | cleanup (coordinator's decision, option a) | aborted F01 caches moved to `scratch/g0f/aborted_F01_labels/`: `results/rep_pi0/labels/` (3,008 files incl. `_static/`; no `*.tmp` left) and `results/rep_pi0/feat_cache/` (1,522 files; written per episode through unique temp names, moved anyway so that the whole of F01 is recomputed). The other F01 files (`episodes.csv`, `calls.npz`, `dataset_checks.json`) are rewritten in full by the re-run |
| 13:59-14:04 | 5. `G0B_WORKERS=1 g0b_rebuild.sh S-F` (run 2; checkpoint 548d6e3) | F01 rc 0 (82 s), F02 rc 0 (0 s), F03 rc 0 (213 s); no guard violation; no "NOT YET RE-RUN" left; `compare_S-F.md` |
| 14:05 | 5. stand-alone checks in the S-F overlay | `lead_check_pi0.py` rc 0 -> `g0f_lead_check_pi0.txt`; `pi0_val_checks.py determinism` rc 0 -> `g0f_pi0_determinism.txt` (2 of 2 episodes bit-identical, GPU 1 x GPU 1). Before column: the same lead check on the mixed originals, read-only, `scratch/g0f/lead_check_pi0_before_mixed.txt` |
| 14:07 | 6.-7. `g0f_headline_SF.py --pre scratch/g0f/pre_SF`, `g0f_G5_numbers.py` | `headline_S-F.md` (+ .csv), `g0f_G5_numbers.md` |
| 14:07-14:08 | 8. figures (real S-G overlay) | `fig_three_policies` / `fig_two_policies` / `fig_decomp` rc 0, no violation; written to `scratch/figg/real_S-G/root/paper/figures/` (fig19_three_policies, fig19_two_policies, fig20_decomp + values csv); **not copied into paper/figures** (no edits under paper/ in this task). fig20 values byte-identical to paper/figures; max ICC x 100 upper bound 52.9 (axis 0-65) |
| ~14:10 | mapping, effect.md | `report_patchlist_SF.md` (`scripts/g0f_patchlist_SF.py`), π0 section appended to `effect.md` |

## The race in run 1, and the earlier stages

`rep_labels.py` splits a task's episodes into jobs of 40 for parallel workers. The first record of every job rewrites
the task's `_static/<task>.json` through `common.atomic_write_text`, which uses the fixed name `<file>.tmp`. Two jobs of
the same task running at once can collide: one `os.replace` moves the shared `.tmp` away and the other fails
(`FileNotFoundError`). That failure is caught per record, collected in `errs` and turned into `assert not errs`, so the
step stops with rc != 0. The file content is identical for every job of a task.

Checked for the earlier stages that ran label replays with several workers (S-B B20, S-C2 C36 for SmolVLA, S-E E01 /
E02 for π0.5; S-D steps D01-D07):
- every real-stage log (`logs/gpu0_rerun/g0b_rebuild_S-*.log`, `g0b_step_S-*_*.log`) was grepped for `FileNotFoundError`,
  `.json.tmp` and `.tmp' ->`. Hits outside S-F: one, in S-C1 (`results/expB/embedding_validation.json` missing; an input
  file, not the race);
- B20's rc 143 in the first S-B run was the R5 guard (journal 2026-11-20 07:26), not the race;
- every label-replay step of the stages used (B20 second run, C36, E01, E02, D01-D07) ended rc 0;
- all 154 `_static/*.json` under `results/rep/labels`, `results/rep_pi05*/labels`, `results/own/replay_v*` parse as
  complete JSON with a `version` field, and no `*.tmp` is left.

A torn file would have failed its JSON parse at the timeline step and stopped that step. So no earlier stage carries a
number produced through the race.

## Prediction inputs as numbers (no verdicts)

### G5 (registered: "Valid set of campaign 3b: failure rate 55-61 % (57.6 % before); within-scene correlation 0.07-0.19 (0.124 before); LeRobot's own evaluation on GPU 1 gives 30-52 successes of 100 in both settings (36 and 45 before). Refuted if outside.")

| quantity | registered range | before | after | after inside / outside |
|---|---|---|---|---|
| failure rate of the valid set | 55-61 % | 57.6 % (864 / 1,500) | 57.9 % (868 / 1,500) [Wilson 55.4, 60.3] | inside |
| within-scene correlation (pooled pairwise ICC) | 0.07-0.19 | 0.124 [0.064, 0.176] | 0.110 [init 0.047, 0.162] [task 0.080, 0.152] | inside |
| LeRobot, 50 executed actions | 30-52 of 100 | 36 | 36 [Wilson 27.3, 45.8] | inside |
| LeRobot, 10 executed actions | 30-52 of 100 | 45 | 44 [Wilson 34.7, 53.8] | inside |
| (not in G5) GPU-0 keys whose outcome differs | no range registered in G5 | - | 106 / 1,074 = 9.9 % [8.2, 11.8] | - |

Outcome differences of the three re-runs, one row each:

| policy | outcome differs (GPU-0 original vs GPU-1 re-run) | registered range |
|---|---|---|
| π0 checkpoint | 106 of 1,074 = 9.9 % [8.2, 11.8] | none (G5 registers no range for it) |
| π0.5 | 76 of 1,069 = 7.1 % [5.7, 8.8] | G4: 5-15 % |
| SmolVLA | 17 of 4,182 = 0.41 % [0.25, 0.65] | G2: at most 3 % |

### Q15 (registered: within-scene correlation at least 0.25; scene difficulty of the two policies correlates above 0.15 inside tasks, Spearman)

| part | threshold | before | after | before / after inside |
|---|---|---|---|---|
| (a) π0 within-scene correlation | >= 0.25 | 0.124 | 0.110 | outside / outside |
| (b) SmolVLA x π0 Spearman (Fisher, within task) | > 0.15 | 0.208 [0.127, 0.287] | 0.187 [0.110, 0.266] | inside / inside |
| (b) other form, task-centred Pearson | (> 0.15) | 0.172 | 0.141 | inside / outside |

### Q22 (registered: official path < 65 % on LIBERO-10; no single factor changes the harness's rate by more than 10 points)

| part | threshold | before | after | before / after inside |
|---|---|---|---|---|
| (a) LeRobot, 50 executed actions | < 65 % | 36 % | 36 % | inside / inside |
| (a) LeRobot, 10 executed actions | < 65 % | 45 % | 44 % | inside / inside |
| (b) ten executed actions vs harness baseline (120 / 300) | abs <= 10 points | +11.0 [-0.2, +22.0] (51 / 100) | +11.0 [-0.2, +22.0] (51 / 100) | outside / outside |
| (b) fifty executed actions | abs <= 10 | +1.0 [-9.7, +12.2] (41 / 100) | -2.0 [-12.5, +9.2] (38 / 100) | inside / inside |
| (b) float32 (51 cells; baseline restricted to them, 75 / 153) | abs <= 10 | -11.8 [-26.0, +4.0] (19 / 51) | -11.8 [-26.0, +4.0] (19 / 51) | outside / outside |

### G3 (registered: within-scene correlation of the exact replicates 0.45-0.51 (0.479 before); STAC-Single on matched pairs at q = .25 in 58.5-62.5 (60.5 before); same-task minus within-scene AUROC of STAC-Single negative with an interval excluding zero (-10.7 [-15.9, -5.8] before); no verdict of Q4-Q21, Q23, Q25, Q26 changes)

| part | range / condition | before | after (results/, unchanged by S-F) | inside / outside |
|---|---|---|---|---|
| SmolVLA within-scene ICC (rep/A1_icc.csv pooled) | 0.45-0.51 | 0.479 | 0.479 [0.414, 0.529] | inside |
| STAC-Single matched pairs q = .25 (rep/A4_matched_pairs.csv) | 58.5-62.5 | 60.5 | 60.7 [56.1, 65.0] (1,190 pairs) | inside |
| (b) - (c) STAC-Single q = .25 (rep_decomp/decomp_smolvla.csv) | negative, interval excluding 0 | -10.7 [-15.9, -5.8] | -10.3 [init -15.6, -5.2] [task -15.3, -4.8] | negative; both intervals exclude 0 |
| Q15 (the π0-dependent verdict among Q4-Q21) | inside / outside per part unchanged | (a) outside, (b) inside | (a) outside, (b) inside | same for both parts |

The other verdicts in G3's list (Q4-Q14, Q16-Q21, Q23, Q25, Q26) rest on SmolVLA data rebuilt in S-B ... S-D. S-F did
not change any SmolVLA file (byte-identical against `scratch/g0f/pre_SF/`), so their state is as reported in
`effect.md` §3; I did not re-examine them.

## Claim-level changes in the π0 tables (from `headline_S-F.md` §5; the entries for perturb_rep / replan / decomp_smolvla there are changes of S-D / S-C2 against the snapshot, not of S-F)

- `decomp_pi0` STAC-Single (b) - (c) at q = .50: -5.9 [-10.6, -1.4] -> -3.5 [-7.9, +0.8] (interval now includes 0);
  at q = .25: -4.2 [-8.2, -0.5] -> -5.0 [-8.7, -1.2] (still excludes 0). TCE (b) - (c) #2 [task] now includes 0.
- π0 x π0.5 scene difficulty: Spearman 0.078 [-0.009, 0.150] -> 0.122 [0.047, 0.211]; Pearson 0.064 -> 0.112
  (intervals now exclude 0).
- Many per-failure-type intervals of `campaign_A4_*` move (small cells: undone, wrong_object, carry_no_place).
- No π0 statistic moves by more than its interval scale. With 9.9 % of the GPU-0 keys flipping in both directions, the
  aggregate changes (ICC -0.014, Spearman -0.021, failures +4) are of the size the flips explain.

## Not done

- Copying the three figures into `paper/figures/` and rewriting the Fig. 19 caption (paper/ not edited here).
- Patching the drafts (mapping in `report_patchlist_SF.md`).
- `rebuild_map.md` not regenerated (F02 / F03 command column shows the commands before E2 / E3).
