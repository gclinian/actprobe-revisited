# Campaign 9 preparation (direction D16): scene sampler, distribution check, plan, rollout module, launcher

[exp-C9P], 2026-11-21 01:40–04:25 (times from `date`). CPU only (`CUDA_VISIBLE_DEVICES=""`, renderer-free LIBERO
env), no policy loaded, no rollout, nothing started on any GPU. Campaign 9 is **not** started: `data/smolvla_nominal/campaign9/STOP`
exists since 01:52 (before any other file of the campaign), and the launcher refuses without `results/gpu0_rerun/RERUNS_DONE`.

Tables in this file come from `scripts/c9_report_tables.py` (copy of `results/method_own/c9_prepare_tables.md`);
raw outputs: `results/method_own/c9_dist_tasks.json`, `c9_dist_coords.csv`, `c9_dist_state_checks.csv`,
`c9_tests_*.json`, `c9_LOCK.json` (copy of the campaign's LOCK.json).

## 1. How LIBERO generated its initial states — established vs assumed

Code paths (installed `env_rollout/lib/python3.12/site-packages/`, robosuite 1.4.0, hf-libero 0.1.5, mujoco 3.8.1):

* Placement = one `reset()`: `libero/libero/envs/bddl_base_domain.py:733-778` (`_reset_internal`): property samplers
  (open/close, turn-on/off joints), `mj_step1` (no time integration, line 757), then the sequential placement sampler
  (`placement_initializer.sample()`, line 759, fixtures and objects from the BDDL regions, built in
  `_add_placement_initializer`, lines 564-731) and the conditional (on-site / on-object / in-region) samplers; movable
  objects get their free-joint qpos (line 771), fixtures get `model.body_pos / body_quat` (line 778).
  Region sampler: `envs/regions/base_region_sampler.py:179-185` (uniform x, y in the region, z = reference + z_offset
  − bottom_offset, rejection up to 5,000 tries, all from `np.random`).
* Robot: robosuite `robots/robot.py:64-68, 132-133`: initial joints + Gaussian noise of `initialization_noise`;
  LIBERO's problem classes default to `initialization_noise="default"` (= magnitude 0.02, `bddl_base_domain.py:50`),
  but `ControlEnv` / `OffScreenRenderEnv` (what every rollout uses) pass `None` (= no noise, `env_wrapper.py:19, 61`).
* Use: `benchmark/__init__.py:76, 164` loads `<task>.pruned_init` with `torch.load`; `env_wrapper.py:136-145`
  `set_init_state` = `set_state_from_flattened` + `forward` (+ check_success, post_process, observables). The state
  holds [time, qpos, qvel] only — **fixture poses are not in it**; in a benchmark rollout they come from the rollout's
  own `reset()` draw.
* LIBERO's own generation script is not in the package or in `third_party/` (VLA-CF ships
  `benchmark/regenerate_init_states.py`, which does `env.reset()` → state, i.e. the same idea, for its CF tasks).

Established from the 500 LIBERO-10 benchmark states themselves:
1. `time = 0` and `qvel = 0` in all 500 rows; object z is a per-object constant equal to the placement formula
   (e.g. 0.97 for every kitchen object) — **no physics step after the placement** (taken right after the reset, not
   settled). The sampler's states have the same constants (section 3, "constant coordinates": all equal).
2. The 7 arm joints vary with sd 0.017–0.021 rad around the robosuite initial pose, the gripper fingers do not —
   i.e. **robot init noise "default" (Gaussian 0.02)**. A first sampler version with the rollout env's `None` gave
   constant joints (`scratch/c9/c9_probe_qpos_nonoise_K3.txt`: sd 0.000 vs 0.018–0.022); the procedure was fixed to
   `initialization_noise="default"` before any test; after the fix the robot-joint KS / classifier tests below agree.
3. For LIBERO-10, `.pruned_init` = exactly the first 50 of the 100 rows of the `.init` file (all 10 tasks;
   in libero_spatial some rows are skipped, so a filter exists there). Whatever filter LIBERO applied removed none of
   the first 50 LIBERO-10 rows; no filter is applied by the sampler.

Assumed (not verifiable here): that the `.init` rows were produced by seeded/unseeded hard resets of a LIBERO problem
env with default noise and the same asset versions and BDDL regions as installed now (the distribution tests below
are consistent with that); the original LIBERO datasets / script are not available (no download).

## 2. Sampler (`scripts/c9_sample_scenes.py`, definition `src/aprollout/c9_scene.py`)

Per task (canonical LIBERO-10 order) and scene (split train 500 / test 100 / reserve 500, index):
`scene_seed = crc32(f"c9scene|{task_name}|{split}|{index}") % 2**31`; renderer-free `ControlEnv` with
`initialization_noise="default"`; `np.random.seed(scene_seed); env.reset()`; state = `env.get_sim_state()` (same row
layout as the `.pruned_init` files: [time, qpos, qvel], float64); fixture poses = model body_pos / body_quat of every
fixture root (same reset). Fresh env per scene for the 3 tasks whose env has property samplers (KITCHEN_SCENE4, 6, 8):
LIBERO appends one property sampler per hard reset, so a reused env makes the scene depend on the reset history
(measured: max |Δstate| 0.033 between reset index 1 and 6 with the same seed on KITCHEN_SCENE4); the other 7 tasks reuse
one env (history-independent). Determinism: the last scene of each of the 100 chunks re-sampled on a fresh env:
max |Δ| = 0 (state and all model body poses).

Renderer-free: `src/aprollout/c9_simenv.py` sets `MUJOCO_GL=disable` and pre-registers `robosuite.macros` (exact copy of
the installed file with `MUJOCO_GPU_RENDERING=False`; robosuite 1.4.0 would otherwise force EGL at import). No GL /
EGL library is mapped in the process (checked in `/proc/self/maps`); the only driver library mapped is `libcuda.so`,
mapped by `import torch` (CUDA not initialised, `CUDA_VISIBLE_DEVICES=""`). osmesa was not used (not checked whether
it is installed).

Outputs (`data/`, git-ignored, 6.8 MB): `data/smolvla_nominal/campaign9/scenes/<task_name>.npy` (1,100 rows: train
0–499, test 500–599, reserve 600–1099) and `<task_name>_meta.npz` (split, index, seed, plan `init`, fixture poses and
all model body poses per row); diagnostics `data/smolvla_nominal/campaign9/scene_diag/<task_name>.npz` and
`<task_name>__bench.npz` (the 50 benchmark states through the same measurements).

## 3. Is the sampler's distribution the benchmark's?

`scripts/c9_compare_dist.py`: 50 benchmark states vs 1,000 sampled (train + reserve; the test split is not used).
Per movable object x, y, z, yaw; articulated joints; 7 robot joints; fixtures x, y, z, yaw (benchmark side = the fixture
poses recorded in 100 campaign-1 GPU-1 episodes per task, because benchmark states carry none). KS two-sample per
coordinate, Bonferroni within task; classifiers on object poses (x, y, z, cos/sin yaw + articulated joints), 5-fold
out-of-fold AUROC, permutation intervals (LR 200, GBT 100 permutations). State checks in a worker-like env
(no robot noise; fixtures installed; 50 dummy-action env steps). The verdict rule was written into the script before
it was run.

### Per-task summary (c9_dist)

| task | objects | coords tested | worst KS p (coord) | coords below Bonferroni | LR AUROC [perm 95 %] p | GBT AUROC [perm 95 %] p | robot-joint LR AUROC p | in the air: bench / sampled | penetration > 5 mm: bench / sampled | drift > 2 cm: bench / sampled | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K3_turn_on_the_stove_and_put_the_moka_pot_on_it | 2 | 13 | 0.055 (robot0_joint6) | 0 (+0 const) | 0.489 [0.381, 0.624] 0.58 | 0.539 [0.404, 0.616] 0.22 | 0.537 0.3 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| K4_put_the_black_bowl_in_the_bottom_drawer_of_th | 2 | 16 | 0.15 (robot0_joint3) | 0 (+0 const) | 0.449 [0.380, 0.596] 0.83 | 0.557 [0.385, 0.598] 0.2 | 0.491 0.49 | 0.00 / 0.01 | 0.00 / 0.01 | 0.00 / 0.02 | indistinguishable |
| K6_put_the_yellow_and_white_mug_in_the_microwave | 2 | 14 | 0.27 (robot0_joint2) | 0 (+0 const) | 0.401 [0.376, 0.599] 0.96 | 0.459 [0.423, 0.601] 0.79 | 0.388 0.95 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| K8_put_both_moka_pots_on_the_stove | 2 | 14 | 0.081 (moka_pot_2.x) | 0 (+0 const) | 0.535 [0.379, 0.588] 0.27 | 0.591 [0.407, 0.588] 0.03 | 0.493 0.54 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | different in: object-pose classifier GBT |
| LR1_put_both_the_alphabet_soup_and_the_cream_che | 5 | 17 | 0.049 (ketchup_1.y) | 0 (+0 const) | 0.462 [0.374, 0.610] 0.69 | 0.464 [0.385, 0.596] 0.78 | 0.553 0.14 | 1.00 / 1.00 | 1.00 / 1.00 | 0.02 / 0.00 | indistinguishable |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | 8 | 23 | 0.0057 (robot0_joint4) | 0 (+0 const) | 0.393 [0.394, 0.584] 0.98 | 0.468 [0.402, 0.596] 0.77 | 0.587 0.05 | 1.00 / 1.00 | 1.00 / 1.00 | 0.06 / 0.03 | indistinguishable |
| LR2_put_both_the_cream_cheese_box_and_the_butter | 8 | 23 | 0.079 (tomato_sauce_1.x) | 0 (+0 const) | 0.597 [0.387, 0.598] 0.035 | 0.495 [0.387, 0.607] 0.52 | 0.449 0.76 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.02 | different in: object-pose classifier LR |
| LR5_put_the_white_mug_on_the_left_plate_and_put_ | 5 | 17 | 0.13 (plate_2.x) | 0 (+0 const) | 0.455 [0.386, 0.603] 0.81 | 0.475 [0.400, 0.605] 0.7 | 0.447 0.81 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| LR6_put_the_white_mug_on_the_plate_and_put_the_c | 4 | 15 | 0.0038 (robot0_joint5) | 0 (+0 const) | 0.464 [0.367, 0.605] 0.7 | 0.534 [0.407, 0.613] 0.27 | 0.595 0.04 | 0.00 / 0.00 | 0.00 / 0.00 | 0.04 / 0.02 | indistinguishable |
| S1_pick_up_the_book_and_place_it_in_the_back_com | 2 | 14 | 8.8e-04 (desk_caddy_1.x) | 1 (+0 const) | 0.496 [0.366, 0.579] 0.47 | 0.420 [0.392, 0.580] 0.9 | 0.442 0.81 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | different in: desk_caddy_1.x |

In the air = some object > 1 cm above its rest height at the first policy observation (env step 10 vs 50, dummy
actions); penetration = deepest contact penetration of an object at the state; drift = an object ends > 2 cm
(horizontal) from its state position at env step 50. Fractions of states (50 benchmark, 1,000 sampled).

Coordinates with KS p < 0.01: LR2 alphabet-soup robot0_joint4 (p 0.0057), LR6 robot0_joint3 / joint5 (0.0065 /
0.0038), S1 desk_caddy_1.x (8.8e-4; the only one below its task's Bonferroni threshold 0.0036). No constant
coordinate differs (object z, fixed yaws, closed drawers / stove button, fixture z all identical).

**Reading.**
* By the pre-written rule, 7 tasks are "indistinguishable" and 3 "different": K8 (GBT p 0.030), LR2 cream-cheese
  (LR p 0.035), S1 (desk_caddy x). The two classifier flags are 2 of 20 classifier tests at α = 0.05 (≈ 1 expected by
  chance; neither survives a Bonferroni correction over the 20, threshold 0.0025; the other classifier of the same
  task is at p 0.27 / 0.52). I read them as chance, but that is an interpretation, not the rule.
* S1 desk_caddy_1.x is a **fixture** coordinate, and the deviation is on the benchmark-rollout side: the sampler's
  1,000 draws are uniform on the BDDL range [−0.41, −0.39] (KS vs uniform p = 0.62), the 100 campaign-1 rollout draws
  are not (p = 0.002; mean −0.4016 vs −0.3999). My seeded resets for the benchmark states reproduce the campaign-1
  draws (KS p 1.00 between them). Both use the same sampler code; the campaign-1 values are a specific finite set of
  reset seeds. Not a sampler defect, but campaign-9 fixture x in S1 is on average 1.7 mm further right than in the
  benchmark episodes.
* Robot joints: sd matches (0.017–0.021 vs 0.019–0.021); two robot-joint classifiers at p 0.04 / 0.05 (LR6, LR2), none
  below Bonferroni.
* **In the air:** reproduced exactly. In the three basket tasks every benchmark state AND every sampled state has
  ketchup_1 0.542 m and (LR2 tasks) milk_1 / orange_juice_1 0.382 m above rest at the first observation: these objects
  are placed 2.92 / 2.65 cm below their resting height (penetration 2.92 / 2.65 cm) by LIBERO's placement formula
  (z constant; also alphabet_soup_1 1.54 cm and butter_1 0.55 cm penetrating, without ejection). It is a property of
  the placement code, not of the benchmark files, so campaign 9 has the same artefact in the same three tasks.
  Rare events: K4 wine_bottle_1 in the air / penetrating / drifting in 1–2 % of sampled states (0 of 50 benchmark).
* **Fixture placement differs structurally** (not a distribution difference of the marginals): in benchmark episodes
  the fixtures are drawn by the rollout's reset independently of the init state; in campaign 9 they are the sampler's
  draw from the same reset as the objects and are installed at rollout time. Reset-drawn vs installed fixture poses
  differ by up to 1.5–1.9 cm in the tests (section 5), so without the installation the scenes would not be the sampled
  ones and the two test seeds of a scene would not share fixtures.

## 4. Plan, LOCK, STOP

`aprollout.c9_rollout plan --preset campaign9` → `data/smolvla_nominal/campaign9/`: `plan.jsonl` (7,000 episodes),
`units.jsonl` (700 units of 10 scenes of one task / seed / split), `meta.json`, `LOCK.json`, `STOP`.
Order: all training units (scene blocks of 10, round robin over the 10 tasks, seed 0: any prefix has equal scenes per
task), then test seed 0, then test seed 1. Keys `"<task>|seed<s>|init<init>"` with init = 10000 + train index /
20000 + test index (never 0..49); noise seed = crc32(f"{seed}|{init}|{task}") as campaign 1. Plan items carry
task_name, scene_split, scene_index, scene_seed, scene_row, states_file, scene_meta_file.

| | count |
|---|---|
| training: 10 tasks × 500 scenes × seed 0 | 5,000 |
| test: 10 tasks × 100 scenes × seeds 0, 1 | 2,000 |
| total / units | 7,000 / 700 |

sha256 (full values in `LOCK.json`, copy `results/method_own/c9_LOCK.json`): plan.jsonl
`6c1242c886cbcf8a6dcdc3123b155134fb022f3f9514bc8d030508ed24c404b2`, units.jsonl
`69b946375677fea0cc9654f12973953834ceb547a0ddb8cab0e01f66d725d73e`, LOCK.json itself
`97dd60d8644f5683bf7b6ff92cc164addb4b68b48c733878861f64dd7986d47f`; plus the 10 states and 10 meta files.
LOCK.json lists the 2,000 test keys and 1,000 test scenes. Checks (`c9_tests_plan.json`, 12/12): counts, unique keys,
units, LOCK keys and hashes, all 11,000 scene seeds distinct, plan rows ↔ meta rows, test scenes distinct from every
training scene (min object-pose distance per task 1.1–28 mm > 0), no duplicate within train / test, STOP present.

## 5. Rollout module (`src/aprollout/c9_rollout.py`; no existing source file modified)

Same loop as campaign 1 (`rollout_nominal.run_one` → `vlafd.rollout.run_episode`, same scorer recorder, policy seeding,
replan 10, 4 extra noise rows, npz + episodes.jsonl schema, `gpu` recorded as rollout_nominal does), RetryQueue,
plus: scene row from the states file; fixture installation right after the episode's `env.reset()` (recorded
fixture_pos / model_body_pos are the installed ones; the reset's draw is kept as `c9_fixture_*_reset_drawn`); first
frames `first_img_agentview` / `first_img_wrist` (uint8 256×256×3, as fed to the policy at the first call); state at
t = 0 (`c9_sim_state_t0`) and object poses at t = 0; per-episode assertions (state after set_init_state == scene row,
fixtures == scene). Worker order: STOP → exit 0 before importing torch / robosuite; LOCK hashes → refuse; 
`gpuguard.assert_gpu1()` → exit 97; only then the policy.

Tests (all renderer-free, no policy):

| test | result |
|---|---|
| state injection, 10 tasks × 5 scenes, through the campaign-9 recorder (`c9_tests_inject.json`) | state after set_init_state == row: max abs diff 0; fixtures and every model body pose == sampler's: 0; state after the 10 settle steps identical for two reset seeds / env histories: 0 (reset-drawn fixtures differ from the scene's by up to 1.9 cm) — 10/10 |
| plan / LOCK / scenes (`c9_tests_plan.json`) | 12/12 |
| claim logic (RetryQueue on an 80-episode copy, 3 simulated workers, crashes, resume, orphan) (`c9_tests_queue.json`) | 5/5 (one test assertion of mine was wrong on the first run — orphan of an already-finished key — fixed and re-run) |
| schema of a dummy record (`c9_tests_schema.json`): real campaign-1 GPU-1 episode + real campaign-4 first frames through `augment_record` | all campaign-1 arrays / meta keys present, same dtypes; frames uint8 — 4/4 |
| existing loader `scripts/rep_dataset.py:one()` on the dummy record (`c9_tests_loader.json`) | reads it — 1/1 |
| worker paths (`c9_tests_worker.json`) | STOP → exit 0 in 0.12 s; `CUDA_VISIBLE_DEVICES=""` → gpuguard exit 97; states file not in LOCK → refused — 3/3 |
| STOP respected by the launchers' loops | `src/aprollout/worker_loop.sh` (ROLLOUT_MODULE=aprollout.c9_rollout): python exits 0 at STOP; `scripts/t7_worker_loop.sh`: checks STOP only after taking the shared GPU-1 start lock — the real run waited 15 min on the lock (held by a campaign-8 worker waiting for memory) and timed out without starting anything; a copy differing only in the lock path exits at STOP in 0.03 s (`scratch/c9/tests/`) |

**Untested until the smoke test:** anything that renders (OffScreenRenderEnv on EGL device 1, the frames' content and
orientation, camera views), the policy (loading, first call, chunk shapes), the full `run_one` + `augment_record` path
on a real episode, GPU memory per worker, `scripts/c9_check_episodes.py` (written, never run on real episodes), the
equality of physics between the rendering env and the renderer-free env (the check script compares t = 0 object
positions with the renderer-free diagnostics), wall time per episode, actual file sizes.

## 6. Launcher and smoke test (written; refusal paths tested; nothing started)

`scripts/c9_launch.sh [workers]` (default 7, max 8): refuses unless RERUNS_DONE exists, STOP is absent, hashes match
LOCK.json and the plan equals the code's plan, tmux `ap-roll-campaign9` does not exist, gpuguard numbering ok and GPU 1
has ≥ 7000 MiB free, projected disk < 80 GB; then one `t7_worker_loop.sh` window per worker (GPU 1, gpu1_guard.sh,
per-start memory guard), logs `logs/rollout/campaign_campaign9_w<i>.log`. Refusal tests
(`scratch/c9/tests/c9_launch_refusals.txt`): no RERUNS_DONE (real call) → refused; 9 workers → refused; STOP present →
refused; tampered plan → refused (hash); session exists → refused; MIN_FREE_MIB above free → refused; all checks
passing (dry run with a fake RERUNS_DONE on a copy) → prints the tmux commands, starts nothing; test overrides ignored
without dry run. (A bug found by these tests and fixed: `tee /dev/stderr` truncated the caller's log.)

Commands (only on the lead's instruction):
```
# smoke (4 episodes, 1 worker, GPU 1; needs RERUNS_DONE or C9_SMOKE_WITHOUT_RERUNS_DONE=1)
bash scripts/c9_smoke.sh
env_rollout/bin/python scripts/c9_check_episodes.py data/smolvla_nominal/_smoke_c9
# campaign
rm data/smolvla_nominal/campaign9/STOP && bash scripts/c9_launch.sh 7
python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign9      # progress; touch .../STOP to stop
```

## 7. Disk

Dummy record (KITCHEN_SCENE3 episode, T = 242): 0.527 MB → 0.656 MB; the two frames add 0.127 MB compressed.
Campaign-1 GPU-1 LIBERO-10 episodes average 0.72 MB (0.33–1.16), so ≈ 0.85 MB per campaign-9 episode, ≈ 6 GB for 7,000
(launcher budget 1.0 MB → 7 GB). The run directory is at 70.5 GB (du, 04:22), so 77.5 GB projected — close to the
80 GB limit.

## 8. What could make the sampled scenes not comparable to the benchmark's

1. Fixtures coherent with objects (installed) vs independent in benchmark rollouts; S1 fixture x mean differs by
   1.7 mm (benchmark-side draw).
2. Robot init noise: matched by construction (default 0.02), the specific draws differ, of course.
3. The in-air / penetration artefact of the three basket tasks is present in both (identical).
4. Any unknown filter LIBERO applied when creating `.init` (none visible for LIBERO-10) is not applied.
5. Asset / BDDL versions: assumed identical to those used for the benchmark files; supported by identical constants
   and matching marginals, not proven.
6. Rare placements (K4 wine bottle in the air in 1 % of sampled states) are not represented in 50 benchmark states.
