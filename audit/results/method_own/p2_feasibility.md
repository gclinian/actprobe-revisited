# P2 feasibility: STAC-Single vs ActProbe decision comparison on π0.5 and π0 (rounds/09/REPORT.md §1g)

[exp-P2F], written 2026-11-21 12:56 (clock read with `date`), HEAD 991be01 at the start. Feasibility only: records were
read, counted and timed. **No detector score of a π0 / π0.5 episode was computed, against outcomes or otherwise**
(the STAC timing used synthetic arrays; the ActProbe / SAFE timings used SmolVLA LIBERO-10 data or synthetic arrays
with random labels). Every counted record has `gpu == "1"` (asserted); GPU-0 records of `campaign3b` were skipped
(1,073 records with gpu 0 + 1 crashed record without gpu field).

Scripts and raw outputs: `scripts/p2_counts.py` -> `scratch/p2/p2_counts.json` (records, folds, counts);
`scripts/p2_shapes.py` -> `scratch/p2/p2_shapes.json` (npy-header scan of all 4,000 files);
`scripts/p2_time_train.py` -> `scratch/p2/time/<mode>/result.json`, logs `logs/p2/p2_time_*.log`;
`scratch/p2/p2_stac_timing.py` (STAC timing, builder compatibility, printed only).

**A correction to the premise.** The figure 7.3 is *ours (all_gbt) − ActProbe* (unseen, four-suite mean, task
interval [+0.8, +13.2]). The training-free STAC-Single alarm against the ActProbe alarm is **+5.6 [−0.2, +11.3]**
(RESULT.json of the round-7 evaluation, `frontier.unseen.all.actprobe.mean4.vs_stac_single`, sign flipped). On
SmolVLA's **LIBERO-10 suite alone**, which is the only suite π0 / π0.5 have, the same contrast is **+0.5**, task
interval **[−2.5, +12.3]** (width 14.8), scene interval [−2.0, +8.0]. The four-suite gap comes mainly from
LIBERO-spatial (+17.7). Also, SmolVLA's ActProbe was trained on all40, so 32 tasks in every unseen fold, while a
LIBERO-10-only protocol trains on 8. The SmolVLA anchor for this comparison therefore has to be re-made in the same
LIBERO-10-only protocol (see 5).

## 1. What the records contain

All files of the valid inputs were scanned: 1,500 π0.5, 426 + 1,074 π0, and 1,000 SmolVLA LIBERO-10. Every file
passed every check: `n_calls == len(call_t) == ceil(T / replan)`, `call_t` every `replan` steps from 0, chunk / emb
/ call_state first dimension = K, per-step arrays of length T. On 4 + 4 + 2 files the executed actions equal row 0
of `chunks_env[:, 0, :r]` up to float16 rounding (≤ 5e-4), and `call_state[k]` equals eef / gripper at step r·k − 1.

| | π0.5 (`campaign6_valid`) | π0 (`campaign3b` GPU-1 originals + `campaign3b_gpu1`) | SmolVLA campaign 1 (`campaign1_valid`, LIBERO-10) |
|---|---|---|---|
| checkpoint | lerobot/pi05_libero_finetuned_v044, bf16, 10 flow steps | lerobot/pi0_libero_finetuned_v044, bf16, 10 flow steps | lerobot/smolvla_libero |
| recording mode | lean (2 rows) | lean (2 rows) | full (6 rows) |
| chunk H / replan R / overlap H−R | 50 / 5 / 45 steps | 50 / 5 / 45 | 50 / 10 / 40 |
| calls per episode | ceil(T/5); failures 100; successes q25/50/75 = 45/49/54 | failures 100; successes 46/52/60 | ceil(T/10); failures 50; successes 23/25/27 |
| `chunks` / `chunks_env` | (K, 2, 50, 7) float16: normalised policy output / env-space after post-processor; row 0 = requested instruction, noise eps0 (EXECUTED), row 1 = empty instruction '' with the same noise | same | (K, 6, 50, 7) float16; rows 0 executed, 1 empty instruction, 2-5 requested instruction with fresh noise eps1-eps4 |
| action dim | 7 (policy output 32-d, stored first 7) | 7 | 7 |
| hidden state `emb` | (K, 1, 4, 2048) float16, row 0 only: mean over PaliGemma/Gemma-2B last_hidden_state of the prefix pass of [agent-view image tokens, wrist image tokens, instruction tokens after 'Task: ', all valid language tokens of the prompt, which in π0.5 contains the discretised state] | (K, 1, 4, 2048) float16: same, after the final RMSNorm; 4th vector = BOS + task + newline | (K, 2, 4, 960) float16, rows 0 and 1: [agent-view, wrist, language, duplicate of language], SmolVLA prefix output |
| `attn` | (K, 1) placeholder (record_attn false) | same | same |
| proprioception | `call_state` (K, 8) float32 = eef pos 3, axis-angle 3, gripper qpos 2 (fed to the policy) | same | same |
| per call | `call_t`, `infer_ms` | same | same |
| per step (T) | action (T,7) f32, eef (T,3), eef_quat (T,4), grip (T,2), obj_pos / obj_pos_f32 (T,n_obj,3), obj_quat, touch / touch_l / touch_r (T,n_obj) bool, cond (T,1) (goal holds), env_done (T,), sim_state (T, n) f32 | same | same |
| per episode | meta_json (key, instruction, goal, bddl, init_file, seeds, reset seed / index, max_steps 500, replan, chunk_size, num_inference_steps, dtype, row_layout, emb description, sw); objects, tasks = [instruction, ''], sim_state_after_reset / after_init / settled, fixture, body and model arrays | same | same (no chunk_size / dtype / num_inference_steps in meta) |
| record (episodes.jsonl) | success, T, n_calls, end_reason, gpu, sw_id, noise / reset seeds, source_dir | same (no source_dir in the originals) | same |
| instruction string | identical to SmolVLA's for all 10 tasks | identical | — |
| seeds per scene | 3 (noise seeds 0, 1, 2; reset seed of noise seed 0, so all three share the scene) | 3 | 2 |

Lean recording, originals against GPU-1 re-runs: the arrays that matter have the same mode, the same 2-row layout,
the same emb layout, shapes and dtypes, and the same replan / chunk_size / flow steps / dtype in every file. π0.5:
430 GPU-1 originals plus 1,070 re-runs (903 in `campaign6_gpu1`, 166 in `campaign6_gpucheck`, 1 in
`campaign6_rerun_b1`). π0: 426 plus 1,074. Only `sw_id` differs:
- π0: f28b58ca344a for the originals, 41741bea71fe for the re-runs. The md5 of `rollout_pi0.py` and `policy_pi0.py`
  changed.
- π0.5: d8f7e942e3fc and 89781bb507d2. The md5 of `rollout_pi0.py` and `rollout_pi05.py` changed.

JOURNAL.md (04:45 [exp-D0], 23:40 / 23:49 [exp-G0P]) records these changes as additive diagnosis presets
("defaults unchanged, dry run identical"), GPU-1 guards and subset support. I did not diff the code versions
myself. The valid-set builder should keep checking settings equality, as `rr_pi05_check.py` did.

π0 availability now: all 1,500 planned keys exist as GPU-1 records (426 originals + 1,074 re-runs; `campaign3b_gpu1`
has had a DONE marker since 11:19, with 0 crashed keys). **0 keys are missing.** `campaign3b_valid` has not been
built yet. The chain (`ap-rr-pi0-wait`) is still running the diagnosis re-runs (`_diag_fp32_gpu1`), which are not
campaign keys. The counts below can change only if the builder excludes keys.

## 2. STAC-Single for both policies

- **Geometry.** For π0 and π0.5, call k is made at step 5k and executes `chunks_env[k, 0, 0:5]`. The part of chunk
  k−1 still in the future, `C_{k-1}[0, 5:50]`, overlaps `C_k[0, 0:45]`: 45 steps × 7 dims (SmolVLA: 40 × 7). That
  gives tce_k = mean over the overlap of the squared difference and STAC-Single_k = Σ_{j≤k} tce_j over up to 100
  calls (SmolVLA: 50).
- **Same statistic.**
  - The π0 / π0.5 replicate pipelines compute tce with `scripts/rep_features.chunk_scores(chunks_env, r = 5,
    row_layout)` (lean branch: row 0 only) and take STAC-Single = `np.cumsum(tce)` (`rep_analysis.py` l. 136).
  - The SmolVLA harness computes tce with `ownaudit_extra.feats` (r = 10, row 0) through `e3_features.py`, and
    `featx.stac` = cumsum.
  - `chunk_scores(r = 10)` is bit-identical to `ownaudit_extra.feats` on SmolVLA episodes (`dataset_checks.json` of
    `rep_pi05_s012`: 20 episodes, max diff 0; my check: 5 more, identical). The lean branch's tce equals the
    formula above with the same operation order (synthetic (100, 2, 50, 7) arrays).
  - So it is the same statistic with R as a parameter.
- **Not comparable across policies:** scale (cumulated over twice as many calls, 45- against 40-step overlap,
  another action head). The frontier uses per-model thresholds, so only within-policy comparisons are meaningful,
  which is what is planned.
- **What has to be adapted.**
  - The harness feature builder `e3_features.py` hard-codes 10-step calls (`extra_chunk`, the call_state check at
    10k−1, `LIMIT_CALLS` libero_10 = 50). It asserts `chunks_env.shape[:2] == (K, 6)` and `emb.shape[:3] ==
    (K, 2, 4)`, and it calls `ownaudit_extra.feats`, which fails on 2-row chunks (IndexError at row 2;
    `apdata.features.chunk_features` asserts B == 6).
  - A π store must call `rep_features.chunk_scores(chunks_env, 5, row_layout)` instead. That gives tce, acm,
    instr_gap. stac_multi / stac_energy / samp_var are NaN, because the lean recording has no noise samples.
  - The limit becomes 100 calls.
  - Cost: 0.17 ms per episode for the scores and 5.8 ms per episode to read chunks_env + emb + action + call_state
    (π0.5 files, I/O only). Under a minute per policy.

## 3. ActProbe (and SAFE) on these rollouts

- **Inputs in the own-audit pipeline.** These come from `ownaudit_train.py` and the official `_table1_core`. Per
  call, `raw = [ACM, TCE]` in env units (`ownaudit_common.SPACE = "e"`):
  - ACM = sqrt(mean(C_k[0, :R]²)), the RMS of the executed actions;
  - TCE = the per-call overlap error above;
  - z-scored on the training part, plus a third column t/100 (call index / 100).
  - Language: the Qwen3-Embedding-0.6B instruction embedding (1024-d), keyed by task (`pi0_libero` repo benchmark),
    feeding the LSTM h0 / c0.
  - Model: ActProbeNet (LSTM 32 + MLP skip). Training: AdamW 1e-3, cosine schedule, at most 400 epochs, validation
    every 5 epochs, early stop after 50 stale epochs; validation AUROC at q = .25 with `taskmax` windows.
  - Variants: full / feat_only / lang_only (input masks). The comparison needs `full` only.
- **Can the existing builder make them?** No. `own_build_dataset.py` / `apdata.features` (B == 6, REPLAN = 10),
  `ownaudit_extra.py` (rows 2-5, R = 10) and `ownaudit_dataset.py` (asserts ≤ 2 seeds per scene, emb 3 × 960) all
  refuse or mis-handle the lean π files. The features themselves are exactly `chunk_scores(..., r = 5)["acm"]` and
  `["tce"]`. For π, ACM is the RMS over 5 executed steps and t/100 runs to 0.99 instead of 0.49.
  - `ownaudit_train.py` also exits with code 0, without training, for any setting not in
    `results/own/audit/train_settings.json` (`{"train": ["all40"]}`; trim guard). A copy is needed.
- **Instruction embeddings:** `results/own/audit/dataset/instr_emb.pkl` (40 × 1024) contains all 10 LIBERO-10
  instructions exactly as π0 and π0.5 recorded them (string identity checked for all 10 tasks).
- **Training time on CPU** (1 thread, nice 15, official `core.train` unchanged, `scripts/p2_time_train.py`):

  | run | data | episodes (train/val) | calls (train) | epochs run | wall |
  |---|---|---|---|---|---|
  | `actprobe_smolvla` | SmolVLA LIBERO-10, own-audit fold libero_10/seen_0, real features and labels | 640 / 160 | 21,535 | 75 (best 25) | 10.7 s (0.14 s/epoch) |
  | `actprobe_synth` | synthetic, π-shaped (lengths: 58 % = 100 calls, rest uniform 29-100), random labels | 960 / 240 | 81,264 | 55 (early stop on noise) | 37.1 s (0.68 s/epoch) |

  For a real π fold, 0.68 s/epoch × the J7 range of 65-205 epochs gives about 0.7-2.3 min per training. The cap
  of 400 epochs gives 4.5 min. **No GPU is needed for ActProbe.** The J7 GPU trainings took a median of 13 min
  (`result.json` train_seconds, 4 slots on one card); I did not check why they were slower than one CPU thread. CPU results differ numerically from the GPU-trained J7 probes, so an anchor has to be
  trained the same way.
- **SAFE-MLP / SAFE-LSTM.** Hidden states exist: 4 × 2048 per call. For parity with SmolVLA's 3 distinct vectors,
  use [agent-view, wrist, instruction] = 6,144-d. The 4th π0.5 vector contains state tokens.
  `ownaudit_hs_train.py` hard-codes D_IN = 2880 and the trim guard. SAFE has no early stop: 1,000 epochs at batch
  512. Synthetic timing at D = 6144, 960 training episodes, 3 epochs:

  | model | per epoch | one training |
  |---|---|---|
  | SAFE-MLP | 5.4 s | 1.5 h on 1 CPU thread |
  | SAFE-LSTM | 30.6 s | 8.5 h |

  Peak memory was 7.4 GB. 30 trainings per method and policy would be 45 / 255 CPU-h, which is **not feasible on
  CPU under the 4-process rule**. SAFE needs GPU 1, or it is left out of the registered comparison.

## 4. Protocol and power

**Unseen tasks.**
- Folds: `src/method_own/folds.suite_folds`, unchanged, applied to each policy's LIBERO-10 table. It takes the 10
  planned tasks sorted, `random.Random(0).shuffle`, `np.array_split` into 5 groups of 2, and fold k tests group k.
  The task groups are identical to those of `results/own/audit/folds/libero_10` for both policies (as sets, all 5
  folds), so **the SmolVLA LIBERO-10 task partition is reused as is**. Sanity check: the same function on SmolVLA's
  valid LIBERO-10 records reproduces all 10 audit fold files exactly.
- Validation, as in the SmolVLA protocol: the 8 training tasks of the fold, split 70/30 by scenes per (task,
  scene-outcome pattern). Thresholds and rule parameters are therefore calibrated on scenes of the 8 training tasks,
  not on held-out tasks. This is the mechanism that produced ActProbe's 37.5 % false-alarm rate on SmolVLA's unseen
  tasks, so it must stay identical. A task-disjoint validation (e.g. 2 of the 8 tasks) would be a different question.
- Timer pooled over tasks, no gate (`decision.py`).

**Seen tasks.**
- Scenes are split within task: StratifiedKFold(5) over scenes, strata = task | outcome pattern, and validation =
  20 % of the rest.
- All seeds of a scene stay on one side: 0 scenes split across train / val / test in any of the 10 folds for either
  policy (checked).

**Counts per policy and fold** (episodes; f = failures; t5 = tasks with ≥ 5 failures and ≥ 5 successes; pairs =
same-task failure–success pairs).

| policy | protocol | train n / f | val n / f | test n | test f per fold | test t5 per fold | pairs (sum over folds) |
|---|---|---|---|---|---|---|---|
| π0.5 | unseen | 801-807 / 32-80 | 393-399 / 28-53 | 300 | 20, 8, 81, 18, 14 | 1, 1, 2, 2, 2 | 15,685 |
| π0.5 | seen | 960 / 86-93 | 240 / 21-25 | 300 | 24, 26, 28, 29, 34 | 1, 1, 1, 1, 2 | 3,111 |
| π0 | unseen | 789-795 / 414-515 | 405-411 / 209-252 | 300 | 245, 157, 220, 101, 145 | 2, 2, 2, 2, 2 | 44,182 |
| π0 | seen | 960 / 555-560 | 240 / 136-140 | 300 | 173, 175, 177, 173, 170 | 10, 10, 10, 9, 9 | 8,798 |
| SmolVLA L10 (ref.) | unseen | 540-542 / 139-190 | 258-260 / 73-96 | 200 | 100, 63, 90, 33, 26 | 2, 2, 2, 2, 2 | 17,558 |
| SmolVLA L10 (ref.) | seen | 640 / 198-203 | 160 / 49-51 | 200 | 58, 62, 64, 63, 65 | 5, 6, 6, 6, 6 | 3,490 |

Failures per task (of 150; SmolVLA of 100):

| policy | failures per task, in the order K3, K4, K6, K8, LR1, LR2-soup, LR2-cheese, LR5, LR6, S1 |
|---|---|
| π0.5 | 11, 2, 7, **68**, 13, 6, 6, 1, 19, 8 (141) |
| π0 | 32, 41, 69, 107, 113, 116, 85, 118, 127, 60 (868) |
| SmolVLA | 7, 5, 26, 51, 39, 58, 16, 45, 55, 10 (312) |

Scene outcome patterns over the 3 seeds:

| policy | SSS | FSS | FFS | FFF |
|---|---|---|---|---|
| π0.5 | 408 | 56 | 23 | 13 |
| π0 | 86 | 112 | 150 | 152 |

**Can π0.5 support an unseen-task frontier comparison?** No, not as a confirmatory test.
- Every failure runs to the 100-call limit, so failing time is proportional to failure count. One task (KITCHEN_SCENE8,
  68 of 141 failures) holds 48 % of all failing time. The effective number of tasks, weighted by failing time
  (1/Σw²), is **3.6 of 10**, against 7.1 for SmolVLA LIBERO-10 and 8.8 for π0.
- In a task-level bootstrap of 10 tasks, 35 % of draws omit KITCHEN_SCENE8 altogether, so the curve swings with that
  one task. Two tasks have 1 and 2 failures, so their test folds carry almost no failing time. Fold unseen_1 tests 8
  failures, unseen_2 81.
- SmolVLA's own LIBERO-10 unseen interval for ActProbe − STAC-Single is 14.8 points wide at the task level (19 at the
  5 % and 10 % points). Scaling by √(7.1 / 3.6) suggests about **20 points** for π0.5. This is a rough heuristic that
  assumes similar per-task heterogeneity.
- On seen tasks, π0.5 has 1-2 tasks per test part with ≥ 5 failures and ≥ 5 successes, so its same-task metrics are
  essentially KITCHEN_SCENE8.
- π0.5 can be reported descriptively, at most as "consistent / not consistent". The 141 failures cannot resolve a
  difference of the size seen on SmolVLA (+5.6 four-suite, +0.5 on LIBERO-10).

**π0 is feasible on both protocols.**
- All 10 tasks have ≥ 5 failures and ≥ 5 successes in their unseen test fold, and 9-10 tasks in every seen test part.
- Failing time is spread over the tasks (largest share 15 %).
- Expected task-level width ≈ SmolVLA LIBERO-10's × √(7.1 / 8.8), about **13 points** for the unseen primary. It can
  resolve only differences of roughly ≥ 7 points. The SmolVLA LIBERO-10 point value for the same contrast is +0.5.

## 5. What must be written, and what cannot be reused

**Reusable unchanged:**
- `src/method_own/frontier.py` (curves, task draws, summary);
- `decision.py` (gate + timer + alarm; unseen = pooled timer, no gate);
- `metrics.py` (`Boot`, same-task AUROC);
- `variants.StacSingle` / `featx.stac` (cumsum of the store's `tce`);
- `folds.suite_folds` / `merge_rare` (with the policy's plan tasks);
- `scripts/rep_features.chunk_scores` (lean, r = 5);
- the official ActProbe core and model, `instr_emb.pkl`, `opv_analysis2`.

**Hard-wired to the SmolVLA store:**
- `valid.py`: campaign 1/2 only. Requires `valid_set.json` with g0s's rule string; the π0.5 set has
  `build_info.json`. Allows symlink targets only in `<campaign>/` or `<campaign>_gpu1/`; π0.5's set also links into
  `campaign6_gpucheck/` and `campaign6_rerun_b1/`, which would raise.
- `store.py`: `cache/e3`, index by campaign c1/c2.
- `folds.plan_tasks` / `all_folds`: SmolVLA plan, four suites.
- `protocol.py`: development lock on SmolVLA.
- `e3_features.py`: see §2.
- `e3_eval.py`:
  - `build_folds` asserts equality with `results/own/audit/folds/all40`;
  - `base_scores` reads `runs/all40`;
  - `SUITES` = 4 and "mean4";
  - campaign-2 replicates;
  - `rep_probes` cache;
  - lock views.
- `ownaudit_train.py` / `ownaudit_hs_train.py`: trim guard, SmolVLA audit store, D_IN 2880.
- `featx` groups other than `stac`: `disp` needs the noise rows, `ev` / `prop` use 10-step windows. These are not
  needed for this comparison.

**Files to write** (new, `p2_` prefix; sizes are rough):
1. `src/method_own/p2_valid.py` (~80 lines): reader of `data/pi05_nominal/campaign6_valid` and (when built)
   `data/pi0_nominal/campaign3b_valid`. Asserts gpu == '1', allowed symlink targets per policy, file key == record
   key, and lean / replan 5 / chunk 50 from meta.
2. `scripts/p2_features.py` (~150 lines): store `cache/p2/<policy>/` with per episode tce / acm / instr_gap
   (`chunk_scores`, r = 5), call_state, hs (K, 6144) f16, and meta with label, n_calls, limit 100. The index carries
   no outcome. Asserts failures == 100 calls.
3. `src/method_own/p2_store.py` (~60 lines): `store.py` with the cache root as a parameter.
4. `scripts/p2_folds.py` (~70 lines): `suite_folds` per policy -> `results/p2/<policy>/folds/libero_10/{seen_k,
   unseen_k}.json` + `folds_meta.json` (audit format), with a check that the task groups equal the SmolVLA LIBERO-10
   groups.
5. `scripts/p2_actprobe_train.py` (~200 lines): copy of `ownaudit_train.py` reading the p2 store, CPU, out
   `results/p2/<policy>/runs/libero_10/<fold>/full/seed<S>/`, no trim guard.
6. Optional, GPU 1: `scripts/p2_safe_train.py` (~170 lines): copy of `ownaudit_hs_train.py` with D_IN = 6144.
7. `scripts/p2_eval.py` (~450 lines): the subset of `e3_eval.py` that matters here.
   - Rows: STAC-Single, ActProbe three-seed ensemble (plus single seeds and the seed mean), gate + timer.
   - `frontier_cell` adapted to one suite and the view 'all'; same-task AUROC panel; scene and task draws.
   - Guards: HEAD token, valid set complete, 30 runs per policy present, folds equal; one run only.
8. A SmolVLA anchor in the same protocol: ActProbe retrained **LIBERO-10-only** on the existing (valid)
   `results/own/audit/folds/libero_10` folds, 30 CPU trainings of about 11 s each. This is a copy of 5 pointed at the
   own-audit store. It is needed because the registered SmolVLA number used probes trained on 32 tasks.
9. `scripts/p2_selftest.py` (~100 lines): run `p2_eval` on SmolVLA LIBERO-10 with the J7 (all40) scores and
   reproduce `RESULT.json`'s LIBERO-10 STAC-Single / ActProbe frontier cells exactly. This verifies the code path
   without any π outcome.

Total about 1,300 lines, mostly adapted copies.

**CPU time:**
- features: about 1 min per policy;
- ActProbe: 60 π trainings (2 policies × 10 folds × 3 seeds), 0.7-4.5 min each, so 1-4.5 CPU-h, plus 30 SmolVLA
  anchor trainings (about 6 min);
- frontiers: the SmolVLA LIBERO-10 cells took 91 / 108 s with about 20 rows and 5 views, so a few minutes per
  policy and protocol;
- **in all about 2-5 CPU-h, about 1-1.5 h wall with 4 workers**, without SAFE.
- SAFE adds 120 trainings (2 methods × 2 policies × 30) that need GPU 1.

## 6. Risks to validity

- **All failures are timeouts, for every policy.** Every failure ends at the 500-step limit: π0 868/868, π0.5
  141/141, SmolVLA 312/312; no failure ends early. Success lengths (timer):

  | policy | steps q25/50/75 (max) | calls q25/50/75 of 100 | successes ≥ 400 / ≥ 450 steps |
  |---|---|---|---|
  | π0 | 227/257/296 (498) | 46/52/60 | 43 / 19 of 632 |
  | π0.5 | 223/244/267 (496) | 45/49/54 | 59 / 30 of 1,359 |
  | SmolVLA L10 | 221/242/268 (483) | 23/25/27 of 50 | 26 / 9 of 688 |

  π0's successes are slower, so its timer cut-off sits later. The relative timer geometry is otherwise similar.
- **π0 is weak and scene-determined.** 152 of 500 scenes fail on all three seeds and 86 succeed on all three. The
  gate (seen protocol: task failure rate) and the timer take a large share before any alarm, so the alarm is measured
  as an increment on a strong baseline.
- **Failure types.** For π0 there are no valid failure-type labels yet: `results/rep_pi0` is from before the
  re-run, and stage S-F fills it. π0.5 (valid labels in `rep_pi05_s012/labels.jsonl`): grasp_fail 44, slow 24,
  lost_object 18, misplace 17, undone 16, others 22. KITCHEN_SCENE8 alone has 23 grasp_fail and 16 slow.
- **π0.5 concentration**: see 4; a π0.5 result is essentially a KITCHEN_SCENE8 result.
- **Training-task count.** 8 training tasks (LIBERO-10-only), against 32 in SmolVLA's registered comparison.
  ActProbe's task / instruction pathway sees 8 instructions; it may overfit task identity more, or less. Hence
  anchor 8.
- **Chunk statistics are not comparable across policies.** R = 5 against 10, 100 against 50 calls, 45- against
  40-step overlap, and different action heads. ACM covers 5 executed steps; t/100 doubles its range; the lean files
  have no noise rows, so no STAC-energy / sample-variance variants. Only within-policy contrasts are valid.
- **bf16 non-determinism (π).** A re-run is not guaranteed bit-identical (campaign meta). The three seeds are noise
  replicates on one scene.
- **Scene dependence.** 3 seeds per scene. Folds keep every scene on one side (checked). In the unseen protocol,
  validation scenes come from the training tasks, as for SmolVLA. Bootstraps must resample scenes and tasks, not
  episodes.
- **Hidden-state semantics differ** (Gemma 2048-d prefix means; π0.5's 4th vector includes state tokens). SAFE inputs
  are not equivalent across policies.
- **π0 valid set not yet built.** My π0 counts use the GPU-1 records directly. The builder may add exclusions, and
  `sw_id` differs between originals and re-runs, so its settings check matters.
- **Order dependence** of fits (round 9 §2.7) applies to ActProbe too. Three seeds help; a fixed, sorted training
  order should be stated in the registration.

## Recommendation

| | unseen | seen |
|---|---|---|
| **π0** | feasible (all 10 tasks usable; task interval ≈ 13 points expected) | feasible |
| **π0.5** | not able to support a confirmatory frontier comparison (effective 3.6 tasks; one task = 48 % of failing time; 2 tasks with < 5 failures) | weak (1-2 tasks per test part with ≥ 5 F / ≥ 5 S) |

Report π0.5 descriptively.
- Register the comparison against the **SmolVLA LIBERO-10-only anchor** (8), not against the four-suite +5.6 or
  the +7.3 (which is all_gbt).
- ActProbe needs no GPU. SAFE does (GPU 1) or should be left out.
