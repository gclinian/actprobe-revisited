# Campaign 10 preparation (direction D17, branching): noise mechanics, selection, plan, rollout module, launcher, analysis

[exp-C10P], 2026-11-21 04:42–05:21 (times from `date`). CPU only (`CUDA_VISIBLE_DEVICES=""`, renderer-free LIBERO env
of `aprollout.c9_simenv`), no policy loaded, no rollout, nothing started on any GPU, no tmux session left. Campaign 10
is **not** started: `data/smolvla_nominal/campaign10/STOP` exists from the beginning (05:15:13, before every other file
of the campaign; same for `_smoke_c10/STOP`), and the launcher refuses without `results/gpu0_rerun/RERUNS_DONE`.

**Main deviation from the plan in rounds/08/REPORT.md section 8:** the valid exact-replicate set E has only **188**
mixed-outcome LIBERO-10 scenes (not ≥ 200). All 188 qualify at q = .25; only **139** qualify at q = .50 (the others have
no success still running at step 250). Planned continuations: **2,616** (1,504 + 1,112), not 3,200; plus 80 controls.

## 1. Noise mechanics — what is re-seeded, and why that suffices

Code path of every campaign-1 / campaign-2 episode (unchanged files; line numbers of the current files):

| step | where | what is random |
|---|---|---|
| worker start | `src/aprollout/rollout_nominal.py:431` | `torch.manual_seed(0); np.random.seed(0)` once per process (global RNGs; see "established" below: nothing consumes them later) |
| env creation | `rollout_nominal.py:477`, `libero/.../bddl_base_domain.py:164-165` | `env.seed(seed)` = `np.random.seed(seed)`; irrelevant because np.random is re-seeded before the episode's reset |
| scene | `rollout_nominal.py:160` (EnvRecorder.reset) + plan field `reset_index` (`:488-490`, dummy hard resets) | `np.random.seed(reset_seed)` right before the episode's `env.reset()`; fixture / property samplers draw here. Scene = f(reset seed, reset index); reset seed = `crc32("reset\|{seed}\|{init}\|{task}")` (`:80`), campaign 2 with seed 0 (`reset_seed_from_seed`) |
| episode noise stream | `rollout_nominal.py:353` | `gen = torch.Generator().manual_seed(noise_seed)`, `noise_seed = crc32("{seed}\|{init}\|{task}") % 2**31` (`:76`); ONE CPU generator per episode, passed unchanged to every policy call (`src/vlafd/rollout.py:140`) |
| per policy call | `src/vlafd/policy_smolvla.py:80-85` | `policy.reset()` (no queue / observation history carried between calls; `n_obs_steps` = 1, `rtc_config` = None in the checkpoint config); `eps = torch.randn(5, 50, 32, generator=gen)`: row 0 executed noise (shared with the empty-instruction row), rows 1-4 the extra samples; passed as `noise=` to `predict_action_chunk` |
| inside the policy | `lerobot/policies/smolvla/modeling_smolvla.py:776-794` | `sample_actions` uses the given noise; `sample_noise` is called only when `noise is None`; 10 deterministic Euler steps |
| policy calls | `vlafd/rollout.py:131, 149-150` | called when the replan queue is empty; queue = first 10 actions of the executed chunk -> calls at t = 0, 10, 20, ... (n_calls = ceil(T / 10), checked on all 3,000 valid LIBERO-10 records) |

**Established** (code + measurement):
* The only random stream consumed after the seeded reset is the episode generator `gen` (5 × 50 × 32 normals per call).
* Renderer-free probe (`scratch/c10/c10_probe_rng.py`, all 10 LIBERO-10 tasks; `scratch/c10/c10_probe_rng.json`):
  np.random, python `random` and torch's global RNG are unchanged from right after the seeded reset through
  set_init_state, 10 settle steps and 200 env steps; two runs with the same (reset seed, reset index, init, actions) are
  bit-identical in sim state. robosuite's observation corrupters / delayers (the only `np.random` users in the step
  path, `robosuite/utils/observables.py:79,101,133,148`) are not active.
* Renderer-free replay through the worker's own episode function (section 5, test `replay`): with a stand-in policy
  that outputs the base record's actions while it is fed the base noise stream, 7 base rollouts (campaigns 1 and 2,
  reset index 1–10, reset-index source plan / rerun_extra / reconstructed, property-sampler tasks K4, K6, K8, seed-1
  twins) are reproduced **bit-exactly**: scene (state after reset / init / settle, fixture and all body poses), sim
  state, proprio state at every call, outcome and length. So the environment side of a replay is exact on this
  machine; any prefix divergence in the campaign will come from the policy's GPU numerics or from rendering.

**Re-seeding rule (what campaign 10 changes, `src/aprollout/c10_branch.py`):** from policy call `branch_call` on, the
recorder `C10ScorerRecorder` (line 297; subclass of the unchanged `rollout_nominal.ScorerRecorder`) hands the scorer a
NEW generator `torch.Generator().manual_seed(branch_seed)` instead of the episode's own (line 312). Calls
0 .. branch_call-1 consume the base stream exactly as in the original episode. Nothing else changes: same scene
construction (fresh env, `env.seed(seed)`, `env.reset()`, `reset_index − 1` dummy hard resets, seeded reset inside
`run_one`; `run_branch_episode`, line 366), same `rollout_nominal.run_one` / `vlafd.rollout.run_episode`, same policy
settings (replan 10, 4 extra noise rows, no alternatives), same npz schema.

* `branch_seed = crc32(f"c10branch|{base_key}|q{100 q}|cont{i}") % 2**31` (line 80): deterministic in base key, branch
  time and continuation index. Distinct over all 395 base keys × 2 q × index 0–11 (9,480 seeds, so an m = 12 extension
  is covered) and never equal to a base noise seed.
* control: `branch_seed = None` -> the generator is never swapped: a plain replay of the whole episode.
* Run-time audit per episode (record fields `c10_rng_*`): torch CPU / CUDA global RNG and np.random hashed before and
  after every policy call and between calls (must stay 0 changes); per-call generator-state md5 saved
  (`c10_gen_state_md5`), checked against the planned streams by `scripts/c10_check_episodes.py`.

## 2. Branch definition

Policy calls happen at env steps t = 10 k. **branch_call = ceil(q × 500 / 10), branch_step = 10 × branch_call** = the
first policy call at or after step q × the suite's step limit (LIBERO-10: 500 steps after the 10 settle steps):
q = .25 -> call 13, step 130; q = .50 -> call 25, step 250. At a call boundary the replan queue is empty, so no
queued action of the base rollout is discarded or re-drawn; the continuation starts from the state the base had
when its call 13 / 25 was made. "Still running at the branch step" = T > branch_step (the policy is called at
branch_step). The monitors' window at q (metrics.cut: calls 0 .. ceil(q · 50) − 1 = 0–12 / 0–24) is exactly the
calls before the branch call, so the information the ceiling conditions on contains the monitors'.

## 3. Selection (`scripts/c10_plan.py`, seed 20261121 written in plan / meta / LOCK)

Data: valid GPU-1 sets only (`method_own.valid.records`, campaign1_valid + campaign2_valid, gpu == "1" asserted),
LIBERO-10; E = `method_own.repset.in_E` on the feature-store episodes (2,750 of 3,000: seeds 0, 2-5 + 250 seed-1
twins). Mixed = E replicates with both outcomes. Per q one failing and one succeeding running replicate per scene,
drawn uniformly; common random numbers across q (one random order of each scene's failing and of its succeeding
replicates; at each q the first running one is taken), so the marginal draw at each q is uniform and the overlap is
maximal. No subsampling was needed (qualifying ≤ 200 at both q; the stratified water-filling code is tested).

| task | mixed scenes | q .25 selected | q .25 continuations | q .50 selected | q .50 continuations |
|---|---|---|---|---|---|
| LIVING_ROOM_SCENE2 alphabet soup + tomato sauce | 21 | 21 | 168 | 21 | 168 |
| LIVING_ROOM_SCENE2 cream cheese + butter | 12 | 12 | 96 | 8 | 64 |
| KITCHEN_SCENE3 stove + moka pot | 6 | 6 | 48 | 4 | 32 |
| KITCHEN_SCENE4 bowl in drawer | 5 | 5 | 40 | 5 | 40 |
| LIVING_ROOM_SCENE5 mug left plate + pudding | 34 | 34 | 272 | 16 | 128 |
| STUDY_SCENE1 book in caddy | 6 | 6 | 48 | 1 | 8 |
| LIVING_ROOM_SCENE6 mug on plate + chocolate | 33 | 33 | 264 | 16 | 128 |
| LIVING_ROOM_SCENE1 alphabet soup + cream cheese | 23 | 23 | 184 | 21 | 168 |
| KITCHEN_SCENE8 both moka pots | 29 | 29 | 232 | 29 | 232 |
| KITCHEN_SCENE6 mug in microwave | 19 | 19 | 152 | 18 | 144 |
| **total** | **188** | **188** | **1,504** | **139** | **1,112** |

* base rollouts: 376 at q .25 (115 campaign 1, 261 campaign 2), 278 at q .50 (83 / 195); **259 shared** between the two
  branch times (395 distinct); of the 139 scenes present at both q, 120 have the identical pair.
* median length of the succeeding bases: 267.5 steps (q .25), 313 (q .50).
* controls: 40 base rollouts drawn among the 259 shared ones, one control at each branch time = 80 episodes.
* plan total: **2,696 episodes** (2,616 continuations + 80 controls), 654 units (one base × one q:
  [control], cont 0–3); order: all q .25 units, then q .50; inside q, scenes round robin over tasks, failing base
  then succeeding base (a prefix of the run has complete pairs, balanced over tasks).
* reset index: from the campaign-2 plan (456 base-q units), from the re-run record (`rerun_extra`, 84), reconstructed
  from campaign 1's worker history (`g0s_rollout_rerun.reconstruct_reset_index`, 114); all campaign-1 values equal
  init % 10 + 1. Every base npz's noise seed / reset seed / length was checked against the plan.
* Consequences for the analysis: STUDY_SCENE1 contributes 1 pair at q .50, KITCHEN_SCENE3 4; task-level intervals
  rest on 10 tasks with very unequal pair counts.

## 4. Plan files and hashes

`data/smolvla_nominal/campaign10/` (git-ignored; copies of LOCK and selection in `results/method_own/c10_LOCK.json`,
`c10_selection.json`): `STOP`, `plan.jsonl`, `units.jsonl`, `meta.json`, `LOCK.json` (sha256 of plan / units / all 395
base files, sha256 of the two valid `episodes.jsonl`, selection seed, base keys, control base keys), `selection.json`.

| file | sha256 |
|---|---|
| plan.jsonl | `798181a059934ec0edac642f45cd57a824d6b01d776fbd8393075d45ef658376` |
| units.jsonl | `a48e718597698a330fd1992a3af478447f692bdf044bb9d906599f78da933efc` |
| LOCK.json | `18a93f5d5b04021a3668e93666bdc25d4149326d0164c5db3d915765090555f8` |
| _smoke_c10/plan.jsonl | `375ec8f54ac741aef127400c3bff2070214d055f7dff4f6782b49e52fb1f1241` |

The plan was first built at 04:56 and rebuilt at 05:15 after the last code change (so that meta.json records the md5
of the final sources); plan.jsonl / units.jsonl are byte-identical between the two builds. `c10_plan.py --check`
regenerates the plan from the seed and compares (used by the launcher).

## 5. Rollout module, record schema, tests

`src/aprollout/c10_branch.py` (new; no existing file modified). Worker order: STOP -> exit 0 before anything is
imported (importing the module loads no torch / robosuite / mujoco / libero / lerobot) -> LOCK (plan / units / base-file
sha256; a smoke plan must consist of items of campaign 10's plan) -> exit 4 -> `gpuguard.assert_gpu1()` -> exit 97 ->
torch, env, policy. Queue = `aprollout.retry_queue.RetryQueue` (crashed keys re-run at the end, ≤ 3 attempts). Each
episode: base npz loaded through the valid directory (sha256 checked against LOCK), scene and noise stream as in
section 1, `run_one`, then `augment_record` rewrites the npz atomically: meta_json `key` = campaign-10 key
(`<base key>|c10q25|cont2`, `...|control`), `c10` block, arrays `c10_gen_state_md5`, `c10_gen_swapped`. Record fields
(episodes.jsonl and meta): `base_key, base_campaign, base_file, base_success, base_T, branch_q, branch_step,
branch_call, cont_index, branch_seed, control, pair_role, scene`; prefix check `c10_prefix_identical`,
`..._chunks_identical`, `..._chunks_env_identical`, `..._actions_identical`, `..._sim_identical`,
`..._call_state_identical`, `c10_state_at_branch_identical`, `c10_prefix_first_diff_call`, `..._first_diff_step`, max
abs differences; whole-episode comparison `c10_full_*` (controls); scene `c10_scene_identical` + max abs diffs;
`c10_gen_swap_as_planned`; `c10_rng_*` audit; `gpu` (= CUDA_VISIBLE_DEVICES) and meta `gpu` (device name) as
rollout_nominal, plus gpu name / UUID. A diverged prefix is not aborted: it runs to the end and is marked.

Tests (`scripts/c10_tests.py`, all renderer-free / policy-free, CPU; JSON in `results/method_own/c10_tests_<name>.json`,
logs `logs/c10/c10_tests_<name>.log`; all re-run on the final code after the 05:15 rebuild):

| suite | result | content |
|---|---|---|
| plan | 27/27 | keys / units / order, every base in E, still running at its branch step, one fail + one success per scene and q, dropped scenes really lack a running pair, cont 0-3 everywhere, branch call / step, seed rule and uniqueness, controls, LOCK hashes, verify_lock, STOP older than every other file, plan regenerated == file, water filling, smoke subset (first run 26/27: my expected water-fill value was wrong — the remainder goes to the first task of the given order, as documented; assertion corrected) |
| prefix | 13/13 | compare_prefix / compare_full / compare_scene on a real base record and on modified copies: identity, change after the branch only, divergence in a chunk / env chunk / action / sim state / the proprio state at the branch call (correct first differing call), replay ending before the branch, NaN handling, scene 1e-9 change |
| seeds | 14/14 | branch points (also other step limits), seed derivation (9,480 distinct, none equal to a base noise seed), key format; C10ScorerRecorder around a stand-in drawing noise exactly as SmolVLAScorer: control never swaps and sees the base stream; continuation swaps exactly at call 13, generator states == fresh branch stream; two continuations differ at every call ≥ 13; RNG audit 0, and it detects a policy consuming torch / numpy global RNG |
| replay | 65/65 | `run_branch_episode` (the worker's episode function) with a renderer-free env + stand-in policy: 21 episodes on 7 bases, section 1 |
| check | 2/2 | `scripts/c10_check_episodes.py` on the replay outputs: 203/203 checks; it flags a modified control and two identical continuations |
| queue | 6/6 | claims, own-unit continuation, orphan, retry pass (each crashed key once) |
| worker | 7/7 | STOP -> exit 0 in 0.1 s (even with CUDA_VISIBLE_DEVICES=1 nothing is loaded); `CUDA_VISIBLE_DEVICES=""` / unset -> gpuguard exit 97; plan item not in campaign 10 -> exit 4 before the guard; tampered campaign-10 copy -> refused; `scripts/gpu1_guard.sh` with `""` -> 97 |
| launch | 10/10 | section 6 |
| loader | 3/3 | `scripts/rep_dataset.py:one()` and `scripts/e3_features.py:one()` (the STAC-Single / all_gbt feature code) read campaign-10 records; a control's STAC-Single per call == the base's from the feature store |
| analyze | 14/14 | section 7 |

**Untested until the smoke test:** the policy (loading, GPU numerics, whether replays on GPU 1 reproduce the recorded
chunks — expected not always: two GPU-1 runs of a key agree in every chunk in 472 of 500 cases, first divergence at
call 5–49, median 13), rendering (EGL on device 1; image determinism), `run_branch_episode` with OffScreenRenderEnv
(model of the rendering env == renderer-free env: assumed, supported by the bit-exact scene match against records made
with the rendering env), GPU memory per worker, wall time and overhead of a fresh env + up to 9 dummy hard resets per
episode, EGL resource behaviour over hundreds of env creations per process, the torch / CUDA RNG audit with the real
policy, real file sizes, `t7_worker_loop.sh` with this module, the launcher's real start path.

## 6. Launcher and smoke script

`scripts/c10_launch.sh [workers]` (default 7, max 8): refuses (exit 2) unless RERUNS_DONE exists, STOP is absent,
plan / units / base files match LOCK.json and `c10_plan.py --check` regenerates the identical plan, tmux
`ap-roll-campaign10` does not exist, gpuguard numbering ok and GPU 1 has ≥ 7000 MiB free (the campaign-9 launcher's
rule), projected disk < 80 GB; then one `scripts/t7_worker_loop.sh` window per worker (GPU 1, gpu1_guard.sh, per-start
memory guard), logs `logs/rollout/campaign_campaign10_w<i>.log`, journal line. Refusal tests: real call (no
RERUNS_DONE) refused; 9 workers; test overrides ignored without dry run; dry runs on scratch copies: STOP present,
edited plan line (hash), session exists (a dummy session `ap-c10p-test-sess` created and killed by the test), MIN_FREE_MIB
above free; all checks passing -> prints 7 tmux commands, starts nothing (`scratch/c10/tests/launch_dryrun_stdout.txt`:
run directory 67.2 GB + 3.0 GB projected = 70.2 GB at 05:18).
`scripts/c10_smoke.sh` (written, NOT run): checks (RERUNS_DONE or `C10_SMOKE_WITHOUT_RERUNS_DONE=1` on the lead's
instruction, session, smoke plan check, gpuguard, ≥ 7000 MiB), removes `_smoke_c10/STOP`, starts tmux `ap-c10-smoke`:
one worker on GPU 1, then `c10_check_episodes.py` in the same window. Tested: refused without RERUNS_DONE; on a scratch
copy with tmux replaced by `echo` the checks pass and the command parses.

## 7. Analysis script (`scripts/c10_analyze.py`, tested on synthetic data only)

Per q: replay fidelity (prefix identical; actions identical = Q51 (a) quantity), scene identity, first differing
calls; control fidelity; per-base share of failing continuations (prefix-identical only = primary; all) ->
`c10_base_shares.csv`; ceiling = matched-pair AUROC inside a scene, ties ½, scene- and task-level bootstrap
(`method_own.metrics` Boot / stat, 2,000 draws); same-task AUROC over base rollouts; STAC-Single and all_gbt on the
same pairs at the same step from the evaluation's saved per-call scores (`results/method_own/eval/scores/`, seen fold
whose test part holds the episode / its scene, running max over calls 0..c−1 as `metrics.cut/window`): **no fit is
needed** — every base rollout has a saved all_gbt and STAC-Single test score (asserted); differences ceiling − monitor
and all_gbt − STAC with paired intervals; Q51 (d) ratio; DR-B1 three cases as numbers / booleans; Q51 (a)–(e) values
against the registered ranges, inside / outside. Split half (pairs with 4 counted continuations on both bases):
A_half (mean of AUROCs from {0,1} and {2,3}), A_4, r_half = correlation of the within-pair share differences of the two
halves, Spearman–Brown R_4 = 2r/(1+r), binormal disattenuation A_inf = Φ(Φ⁻¹(A_4)/√R_4), the consistency prediction of
A_4 from A_half, and A_m (m = 1..4) subset means. Assumptions: exchangeable independent continuations given the
state; classical measurement error with constant variance (violated by binomial errors); normal within-pair
differences (they are discrete) — a model-based extrapolation, not an unbiased estimate.
Refuses an incomplete campaign (exit 2) unless `--partial`; then every table is labelled "PARTIAL: n of N".

Synthetic tests (14/14): ceiling == independent recomputation; Q51 (a) == independent share; continuations copying
the base outcome -> 100 at both q; outcomes independent of the base -> 20 seeds: mean 50.04 (SE 0.64), coverage of 50
by the scene and task intervals 20/20 (first version used one seed and failed: 56.6 [52.3, 61.2], a ≈ 2 SE chance
deviation; replaced by the coverage test); partial refusal and labels; exactly one DR-B1 case met; no verdict words;
score reading: STAC-Single / all_gbt over all matched pairs of E reproduce the evaluation's replicate panel exactly
(60.67 / 60.00 at q .25, 75.46 / 74.97 at q .50 = RESULT.json; these are the already reported numbers, the tests use
synthetic monitor scores for the selected pairs). Split half on 20,000 synthetic pairs (latent normal model, m = 4):
A_4 underestimates the true ceiling by 3.1 / 6.1 / 8.5 points (truth 66.4 / 80.2 / 92.1), A_inf by 0.1 / 1.4 / 3.2;
A_4 predicted from A_half falls 0.6 / 1.2 / 2.1 points below the observed A_4. So m = 4 attenuates appreciably; A_inf
reduces but does not remove the bias in this model.

## 8. Commands (only on the lead's instruction; none was run)

```
# smoke (6 episodes, 1 worker, GPU 1; needs RERUNS_DONE or C10_SMOKE_WITHOUT_RERUNS_DONE=1); checks run automatically
bash scripts/c10_smoke.sh
cat logs/rollout/smoke_c10_check.log          # or: source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python -B scripts/c10_check_episodes.py data/smolvla_nominal/_smoke_c10
# campaign
rm data/smolvla_nominal/campaign10/STOP && bash scripts/c10_launch.sh 7
python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign10        # progress; touch .../campaign10/STOP to stop
# analysis (analysis env, CPU)
source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/c10_analyze.py [--partial]
#   -> results/method_own/c10_branch/{c10_analysis.md, c10_analysis.json, c10_base_shares.csv}
```

## 9. Time and disk

From existing GPU-1 records (LIBERO-10): campaign 1/2 (2 workers per GPU) success 50–52 s (T ≈ 255), failure 89–93 s
(T = 500); campaign 7 / 8 (6 workers on GPU 1) success 38 / 44 s, failure 72 / 85 s. Continuations come half from
failing, half from succeeding bases; their outcome mix is unknown, so ≈ 55–65 s per episode plus the fresh-env /
dummy-reset overhead (not measured with rendering). 2,696 episodes with 6–7 workers ≈ 6.5–9 h; GPU 1 had 13.1 GiB free
at 05:06 with the π0 re-run on it (≈ 3 workers fit), so with 3 workers ≈ 14–17 h. Disk: the base files of the plan
items average 0.89 MB (sum 2.4 GB); campaign-10 adds ≈ 10 KB per episode (generator md5s, meta) -> ≈ 2.4 GB (launcher
budget 1.1 MB/episode = 3.0 GB). Run directory 67.2 GB (du, 05:18); campaign 9 (if run) is budgeted at 7 GB.

## 10. Why a continuation might NOT be an independent draw given the state at t

1. GPU numerical nondeterminism (not a random stream, not re-seedable): replays may diverge from the record before t
   (detected and marked per episode; analysis primary = prefix-identical continuations). After t it acts as extra,
   independent perturbation — it does not tie the continuation to the base's own future, but it makes "the state at t"
   of a diverged replay a different state. Rendering nondeterminism would act the same way (untested).
2. Pseudo-random independence only: branch streams are mt19937 streams with crc32-derived seeds (distinct, not
   equal to any base seed); statistical independence of differently seeded streams is assumed, not proven.
3. Retries of crashed episodes reuse the same branch seed (same draw, by design), so a crash never adds a draw.
4. Selection: pairs are selected on the base outcome, not on continuations, and the base's own outcome is not part of
   its share; the share estimates P(fail | state at the branch call). It conditions on the full run history up to t
   (the replay reproduces it), and since the policy has no cross-call state (policy.reset per call, n_obs_steps 1, no
   RTC, empty replan queue at the boundary), that equals conditioning on the sim state (incl. controller state) at t.
5. Nothing else was found: no second random stream after the reset (np.random / python random / torch global unchanged,
   measured; audited per episode at run time), no cached noise (eps drawn per call), no deterministic env component
   depending on the episode seed after the reset (the reset seed only places fixtures, identical by construction).
6. The 4 extra noise rows (eps1–4) do not affect actions; they are drawn from the fresh stream as well, so the
   continuations' recorded sample features (STAC inputs after t) are also fresh.

## 11. Preparation of Q53 / DR-B2 (added 2026-11-21 06:53–07:23, [exp-C10P]; CPU only, renderer-free, no campaign-10 data used)

**What a valid base record stores** (npz of campaigns 1 / 2, `rollout_nominal.run_one`; "step" = after
`env.step(action[t])`, t = 0..T-1; "call" = policy call k at step 10 k):
* per step: `action` (7, executed), `eef` (3), `eef_quat` (4, robosuite x,y,z,w), `grip` (2 finger joint positions),
  `obj_pos` (f16) / `obj_pos_f32` / `obj_quat` (w,x,y,z) of every movable object (SceneTracker.objects, root bodies),
  `touch` / `touch_l` / `touch_r` (gripper–object contact flags per object), `cond` (the FULL requested goal only;
  no sub-goals), `env_done`, `sim_state` (float32 MjSimState [time, qpos, qvel], 123 values in LIBERO-10's basket task
  = all joint positions AND velocities incl. object free joints and articulated fixtures);
* per call: `call_t`, `chunks` / `chunks_env` (6 rows × 50 × 7), `call_state` (proprio fed to the policy), `emb`
  (pooled prefix embeddings = the hidden state of the feature store), `infer_ms`;
* static: compiled model XML, all model body poses, fixture poses, states after reset / init / settle, meta.
* NOT stored: object–object / object–fixture contacts, sub-goal predicates, goal-region poses, joint torques. They can
  be recomputed from the stored state: a renderer-free env of the task gets the record's model body poses and
  `sim_state[s]` (set_state_from_flattened + forward; no simulation step). Checked: object positions agree with the
  record to ≤ 1.04e-7 after one correction: the recorded `obj_pos_f32` (body_xpos after env.step) lags the recorded
  qpos by exactly one physics substep (|difference| = |v| × 0.002 s, correlation 1.0 over 79 moving objects; MuJoCo
  computes positions before it integrates). The full goal evaluated from stored states is false at the branch step
  for every base and true at the last step of every successful base (188/188, 139/139).

**Features** (`scripts/c10_features.py`, env_rollout, ≈ 15 s per branch time; `cache/c10/c10_features_q25.npz`,
`_q50.npz`, git-ignored, 61 MB). Branch call c = 13 / 25; per-call arrays cut to calls 0..c−1 and per-step arrays to
steps 0..10c−1 BEFORE any feature is computed (checked: (b) of the cut episode == row c−1 of the full episode for all
bases; (c) unchanged when every later step is overwritten).
* (a) 1: STAC-Single at the branch (running max over calls 0..c−1 of the saved per-call score, seen fold; as
  `c10_analyze.py`).
* (b) 46 + 12 = 58: all_gbt's deployable set, row c−1: stac group 9 (log1p STAC, TCE, running max / last-3 TCE, ACM,
  executed-action jerk / jump / cumulative jump, instruction gap = action-chunk statistics), disp 10 (dispersion of the
  5 sampled chunks), prop 8 (proprioception: finger width, eef speed / height / rise, gripper command, path length,
  calls since moving), ev 18 (proprioceptive grasp events), time 1; hidden state: 8 PCA components + 4 dynamics
  (||dh||, cos, cumulative ||dh||, ||h − h0||), PCA / mu / sd fitted fold-internally on the training rollouts' calls
  0..c−1 (all_gbt fits on all calls of its fit episodes: restricted here so that nothing after the branch enters).
  Constant at q .25: ev_n_slip, ev_n_unlifted.
* (c) 93, PRIVILEGED, at step s = 10c−1: two goal-object slots (the first argument of the task's `in` / `on`
  predicates, in goal order) × 29 [present; position 3; linear velocity 3 and angular speed (free-joint qvel); z rise,
  x/y displacement and 3-d displacement since t = 0 (settled state); lifted (> 2 cm); distance and vector to the eef;
  distance, vector and horizontal distance to its goal target (region site or object position from the env); contact
  any / left / right finger, both fingers, contact steps in the last 10; its sub-goal predicate; tilt]; articulated
  goal fixture 3 (present, first joint position, its predicate: stove on / drawer or microwave closed); eef 15
  (position, finite-difference velocity, mean speed over the last 10 steps, quaternion, finger width, finger joint
  positions, width change over 10 steps); other movable objects 4 (max displacement since t = 0, number moved > 2 cm,
  any gripper contact, max speed); goal summary 3 (sub-goals true, share, full goal); task one-hot 10. Slot 2 is
  missing (NaN, present = 0) in single-object tasks (19–20 % of rows), the articulated slot in 60–69 %. Constant at
  q .25: s1_present, s2_subgoal, oth_touch_any, full_goal.
* Sets: a 1, a+b 59, a+c 94, a+b+c 152 columns.

**Regression** (`scripts/c10_regress.py`, analysis env; settings and Q53 mechanics in its docstring): rows = bases
with ≥ 1 prefix-identical continuation; share-trained (weight = number of continuations) and outcome-trained
(recorded outcome); ridge (alpha 1–1e4) vs all_gbt's booster (lr 0.05, 8 leaves, from the STAC offset, 0–150 trees;
min_samples_leaf 10 / 30 because all_gbt's 200 is for ~40,000 call rows), chosen by inner StratifiedGroupKFold(3)
weighted MSE against the training target; outer StratifiedGroupKFold(5) by scene / task; matched-pair AUROC of the
out-of-fold prediction, scene / task bootstrap, differences to STAC-Single and the ceiling on the same pairs. Refuses
an incomplete campaign unless `--partial` (tested on the empty campaign: refused; `--partial` -> "PARTIAL: 0 of 2696",
no model fitted).

**Synthetic tests** (labelled SYNTHETIC; the recorded outcomes are not used anywhere in them; `scratch/c10/tests/q53/`,
`results/method_own/c10_tests_q53*.json`). Per base p; share ~ Binomial(4, p)/4; pair labels from the exact
conditional of two Bernoulli(p) given one failure. Planted: p = sigmoid(3(2u − 1)), u = rank within task of
s1_ang_speed (angular speed of the first goal object at the branch step), fixed from feature statistics only
(within-scene share of its within-task variance 0.44 / 0.52; grouped 5-fold LINEAR ridge R² from b ≈ 0). Two earlier
generator versions were discarded before the suite: a globally standardised s1_tilt (too little within-scene
variation: ceiling 56.6) and a within-scene-centred feature (not a function of the feature itself: unlearnable).
* planted (3 seeds × 2 q): a+c share-trained above a in 6/6 runs, mean +14.2 (6.9–17.3); a+b+c +14.9; **a+b also
  gains, mean +5.2 (−1.4 to 12.2): the check "not in b" FAILED** — the planted angular speed is partly readable from
  the deployable set (non-linearly; the linear R² was ≈ 0). Means q .25 / .50: ceiling 69.6 / 72.7, a+c 64.9 / 65.0,
  a+b 57.1 / 54.7, a 52.3 / 49.2, STAC 47.5 / 50.8; share- minus outcome-trained a+c +4.4 / +2.4, a+b+c +8.2 / +7.4.
* noise (p ~ U(0.1, 0.9) independent of all features; 10 seeds × 2 q): STAC and all 8 model rows at chance (means
  48.7–51.3, each within 2.5 SE of 50), scene-level intervals cover 50 in 18–20 of 20 runs, task-level in 15–19 of 20
  (10 tasks: task-level intervals under-cover somewhat). The first evaluation (6/9) also required the ceiling row to be
  at chance; that was my error — with p varying between bases and labels drawn from p the share is informative by
  construction (66.2); re-evaluated on the saved runs (`c10_tests_q53_recheck.json`, 4/5 with the (b) failure kept).
* features 8/8, m12 19/19.

**m = 12 extension** (`scripts/c10_plan_m12.py --q 0.25|0.5` -> `data/smolvla_nominal/campaign10b_q25|_q50`, STOP
first, own LOCK incl. sha256 of campaign 10's LOCK; 376 × 8 = 3,008 / 278 × 8 = 2,224 episodes, indices 4–11, seeds
by the same derivation, disjoint from campaign 10's; worker `python -m aprollout.c10_branch_m12 worker ...` = the
unchanged c10 worker with an extension LOCK check). Tested on scratch directories (deleted); the real directories were
not created. No launcher for the extension exists yet (a copy of c10_launch.sh with CAMP / SESS / MODULE / plan check
replaced is needed).

**What makes Q53 not computable exactly as registered**
1. "contacts": only gripper–object contacts are stored per step; object–object / object–fixture contacts are not in
   (c) (recomputable from the stored state; not done).
2. Model selection criterion is not specified by Q53; I use inner weighted MSE against the training target (so the
   share-trained model never sees outcomes and vice versa). all_gbt's min_samples_leaf 200 is not applicable.
3. Q53 (a) "deployable feature set of all_gbt" is taken as a+b (STAC included; all_gbt boosts from STAC).
4. The gap condition uses the point estimate of ceiling − STAC (Q53 states no interval; DR-B1 / DR-B2 do).
5. Hidden-state PCA restricted to calls before the branch (all_gbt's PCA uses all calls of its fit episodes).
6. Power: ~300 rows / 188 (139) pairs; the planted test shows recovery ~5 points below the noisy ceiling, task-level
   intervals ±6–10 points, and branch-supervision gains of the size Q53 (c) asks (≥ 2) are +2.4 to +8.2 even in the
   planted world — part (c) is close to its resolution. STUDY_SCENE1 has 1 pair at q .50.
7. (b) is not cleanly separable from (c): privileged object motion is partly predictable from deployable signals
   (synthetic finding above), so "within 3 points of STAC" for a+b need not mean the state is unreadable.

Commands (after campaign 10 is complete):
```
source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""; for q in 0.25 0.5; do nice -n 15 python -B scripts/c10_features.py --q $q; done
source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/c10_regress.py [--partial]
#   -> results/method_own/c10_branch/c10_q53.{md,json}   (≈ 3–4 min per branch time, one process)
# m = 12 extension, only if DR-B1 / DR-B2 end "in between" (on the lead's instruction):
source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python -B scripts/c10_plan_m12.py --q 0.25    # or 0.5
```

## 12. Launcher of the m = 12 extension (added 2026-11-21 15:05–15:25, [exp-C10P]; CPU only; nothing started)

* Plan: `scripts/c10_plan_m12.py --q both` (now also `--q 0.25 | 0.5`; default directory
  `data/smolvla_nominal/campaign10_m12`) from campaign 10's locked plan (its LOCK verified; its sha256 recorded in the
  extension's LOCK). Written 15:08:50, STOP first: 5,232 episodes = 3,008 (q .25: 376 bases × continuations 4–11) +
  2,224 (q .50: 278 × 8), 654 units, q .25 units first. sha256 plan `a8f2fdb4…26d827a`, units `2572e025…acaf74`,
  LOCK `a5184a76…68db0`. Seeds: `crc32(f"c10branch|{base_key}|q{25|50}|cont{i}") % 2**31`, i = 4..11 (campaign 10:
  i = 0..3); all 5,232 distinct and disjoint from campaign 10's 2,616 (tested).
* Worker: `aprollout.c10_branch_m12` (unchanged c10 worker + extension LOCK check) with the branch-time filter
  `C10M12_Q` (0.25 / 0.5 / empty = both): one locked plan, only the chosen branch time's units are claimed.
* `scripts/c10m12_launch.sh --q 25|50|both [workers]`: copy of `c10_launch.sh` with its own directory, session
  `ap-roll-campaign10m12`, module, the extension LOCK + campaign 10 LOCK + base-file checks, `c10_plan_m12.py --check`,
  and the additional refusal "campaign 10's session `ap-roll-campaign10` still running". Dry-run mode
  `C10M12_DRYRUN=1` (test overrides only there).
* Tests: `c10_tests.py m12` 19/19 (one condition of mine updated: it required campaign10/STOP, removed at the
  campaign's launch). `m12_launch` (plan, seeds, verify_lock_m12, the worker filter claims only the chosen q, refusals:
  real call (STOP), bad --q, no --q, 9 workers, overrides ignored without dry run, no RERUNS_DONE, STOP, edited plan,
  campaign 10's session running, extension session exists, MIN_FREE_MIB; dry runs for 25 / 50 / both): first run
  21/22 (my assertion for the RERUNS_DONE message was wrong: the message prints the overridden path; the refusal
  itself worked, exit 2) with all three dry runs passing every check at 15:10–15:13; re-run after the fix 19/22: the
  three dry runs were refused by the GPU-1 memory guard (6,899–6,933 MiB free < 7,000 while campaign 10's seven
  workers hold GPU 1) — the guard working, not a defect. The tests only queried `nvidia-smi` (read-only).

| choice | command | episodes | GPU 1 at campaign 10's measured ≈ 250 episodes / h | disk (1.1 MB / episode budget) |
|---|---|---|---|---|
| q .25 only | `rm data/smolvla_nominal/campaign10_m12/STOP && bash scripts/c10m12_launch.sh --q 25 7` | 3,008 | ≈ 12.0 h | 3.3 GB |
| q .50 only | `rm .../campaign10_m12/STOP && bash scripts/c10m12_launch.sh --q 50 7` | 2,224 | ≈ 8.9 h | 2.4 GB |
| both | `rm .../campaign10_m12/STOP && bash scripts/c10m12_launch.sh --q both 7` | 5,232 | ≈ 20.9 h | 5.8 GB |

Disk: `du` gave 70.5 GB at 15:10 (the coordinator quotes 71.9 GB). Campaign 10's remaining ≈ 2,430 episodes add
≈ 2.2–2.7 GB, so after campaign 10 ≈ 72.7–74.6 GB; then q .25 ≈ 76–78, q .50 ≈ 75–77, **both ≈ 78.5–80.4 GB:
"both" may be refused by the launcher's own < 80 GB check** unless space is freed or one branch time is run first.

`c10_analyze.py` does not read the extension (docstring note added; logic unchanged): merging the m12 records
(cont 4–11) with campaign 10's, the split half's hard-coded "4 continuations", and which thresholds apply to the
m = 12 ceiling are a logic change / a decision, described in its docstring.

## 13. DR-B2 / DR-B3 blocks, reading the m = 12 extension, pair accounting (added 2026-11-21 15:17–15:38, [exp-C10P]; before campaign 10 is complete; tested on synthetic fixtures only)

* `scripts/c10_analyze.py`:
  - **DR-B2** block (q .50, m = 4, prefix-identical continuations, task-level interval): case "state" (d ≥ 8 and
    task-CI lower > 0), "ceiling at both" (d < 4 and upper < 8 at both branch times), "extend" (otherwise).
  - **DR-B3** block per extended branch time: the same thresholds on the m = 12 ceiling, with the tie-break input
    Q53 (b) on the m = 12 shares read from `c10_regress.py`'s JSON (`--regress`, default `<out>/c10_q53.json`; run
    the regression first).
  - **"what the rules say"**: the status per branch time (state / at ceiling / in between; from m = 12 where
    extended, else m = 4), then the actions in registered wording, in DR-B1 + DR-B2 + DR-B3's order. Both undecided
    → q .50 first. q .25 is extended only if q .50 did not decide for the branch-supervised direction (this includes
    the q .50 tie-break; while that input is missing, the q .25 action is stated as conditional on it). "At the
    ceiling at both" may combine m = 4 and m = 12.
  - **Extension reading** (`--extension`, default `data/smolvla_nominal/campaign10_m12`; `--no-extension`): a
    branch time is extended when the extension holds finished episodes there; incomplete → refused unless
    `--partial` (labelled "PARTIAL extension q = …: n of N"). Merge per (base rollout, branch time) of continuations
    0–3 and 4–11.
    + Share = failing among ALL available prefix-identical continuations.
    + **Minimum: ≥ 1 counted continuation per base, as at m = 4.** The number of bases with fewer than 12 and the
      distribution of counts are reported.
    + Split half: **halves fixed by continuation-index parity**: even {0, 2, …, 10} vs odd {1, 3, …, 11}, on pairs
      with 12 counted on both bases; A_m for m = 1..12.
    + Per-base m = 12 shares are written to `c10_base_shares_m12.csv`.
  - **Pair accounting** per task and branch time (m = 4 and m = 12): planned; entering the ceiling
    (prefix-identical; all); dropped because a base has finished continuations but none prefix-identical (listed:
    scene, role, finished / identical); pending.
  - m = 4 outputs unchanged: new keys and sections only; the m = 4 pair code was moved into a function verbatim.
* `scripts/c10_regress.py`: `--campaign`, `--extension`, `--no-extension`. At an extended branch time the same
  pipeline is fitted on the merged m = 12 shares (same minimum, same refusal) → `results[q]["m12"]`, with
  `dr_b3_tiebreak` = a+c (privileged state) share-trained − STAC-Single, task CI, met = value ≥ 4 and lower > 0.
  m = 4 unchanged: the fitting code was factored out unchanged, with the same seeds.
* `scripts/c10_check_episodes.py`: one closing line. Prefix divergence is an expected, marked event; the exit code
  is 1 whenever any check fails; the per-check counts are in `c10_check.json`.
* Tests (synthetic records and synthetic monitor scores; outputs in `scratch/c10/tests/drb/out/`, never committed):
  - `c10_tests.py drb` 25/25:
    + rule logic: thresholds incl. edge cases; both undecided; q .50 state; q .25 state; ceiling at both with m = 4
      and with m = 4 + m = 12; tie-break met / not met / missing; q .25 after a q .50 tie-break; not decidable.
    + three DR-B2 outcomes end-to-end: q .50 "copy" → state; "mirror" (ceiling = STAC pair by pair, d = 0) →
      ceiling at both; "mirror6" (6 ≤ d < 8) → extend, with the rules line "extend q = .50 first".
    + unchanged m = 4, three fixtures: the old script (42329d2) vs the new one with and without the default
      extension directory. Every value of the old JSON is identical in the new, the CSV is byte-identical, and every
      old report line appears in order.
    + extension at q .50 only, coin outcomes, 10 % diverged replays:
      * m = 4 identical to the run without extension; m12 block only at q .50;
      * bases with < 12 counted correctly (151; counts 8–12);
      * m = 12 ceiling equals an independent recomputation;
      * split-half pairs (26) correct; halves checked on a toy input;
      * the rules line takes m = 12 at q .50 and m = 4 at q .25;
      * partial extension refused / labelled.
    + `extension_targets` counts equal independent counts.
  - `drb_regress` 3/3: `c10_regress.py` old (42329d2) vs new without extension vs new with extension. All m = 4
    results and the Q53 block are identical; m12 block with tie-break present. Real recorded labels and STAC enter
    these runs: nothing of them was printed.
  - Re-runs after the changes: `analyze` 14/14, `check` 2/2. The synthetic planted run of the new regression equals
    the 07:xx output of the old code exactly (all results).
  - One logic gap was found by my own test reading, before any data: q .25's extension after an undecided q .50
    must wait for q .50's tie-break. Fixed in `rules()` and tested.
