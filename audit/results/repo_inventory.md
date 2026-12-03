# ActProbe official repo — inventory

Repo: https://github.com/air-embodied-brain/actprobe, cloned to `third_party/actprobe`, commit
`bcdd52d201527100e0c337addfbc7d8be4a38e38` ("Update README", 2026-10-20; 12 commits total).
All numbers below were computed by `scripts/inventory_data.py` (raw JSON in `results/inventory/<bm>.json`,
per-task tables in `results/inventory/per_task_tables.md`) using the repo's own loaders, on exactly the cohort the
Table-1 runner evaluates. Paths are relative to `third_party/actprobe/` unless they start with `results/` or `scripts/`.

Entry point for Table 1: `scripts/run_table1.sh` -> `scripts/reproduce_table1.py` (+ `scripts/_table1_core.py`,
`lib_shared/metrics.py`, `configs/table1.json`, fixed partitions `artifacts/table1/partitions/<bm>/<split>_run_<k>.json`).
`run_table1.sh` creates `.venv-table1` inside the repo and pip-installs CPU torch 2.10 + pins **unless**
`ACTPROBE_PYTHON` is set (we always set it to `./env/bin/python`). Output goes to `--output` (we use `results/`);
default would be `third_party/actprobe/results/`. Nothing it does writes outside the repo/output dir.

## (a) Data per benchmark

Lengths are in **chunk (decision) steps** = number of probe inputs per episode.

| benchmark | file format | tasks | eps/task (as evaluated) | overall SR | succ length min/med/max | fail length min/med/max | timeout T (chunk steps) | H / s |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | `benchmarks/pi0_libero/data/metrics_logs/task_{0..9}.jsonl`, 1 episode/line | 10 (LIBERO-10) | 50 | 73.2 % (366/500) | 27/50/103 | 35/104/104 | **104** (100 of 134 failures end exactly at 104; 34 failures end earlier) | s = 5 (`REPLAN_STEPS = 5`, `scripts/collect/extract_features.py:43`); H not recorded in shipped data (pi0 default 50) |
| openvla_libero | `.../openvla_libero/data/metrics_logs/task_{0..9}.jsonl` | 10 (LIBERO-10) | 50 (subsampled from 200 raw/task by `data.subsample_50eps(seed=42)`, label-stratified; `reproduce_table1.py:63`) | 57.6 % (288/500); raw 2000 eps: 57.5 % | 139/267/518 | **520/520/520** (all) | **520** | H = s = 1 (autoregressive; TCE = consecutive-action MSE, `openvla_libero/scripts/collect/extract_features.py:145-146`) |
| groot_robocasa | `.../groot_robocasa/data/metrics_logs/<Task>_PandaOmron_Env.jsonl` (24 files shipped, 22 used) | 22 (`CloseDrawer`, `CloseSingleDoor` excluded: `code/lib/categories.py:16` "zero failures") | 193–201 (4390 total) | 63.7 % (2798/4390) | 8/33/90 | **90/90/90** (all) | **90** (= 720 env steps / 8) | s = 8 (`n_action_steps`, `scripts/collect/rollout_log_metrics.py`), TCE overlap = H − s; H not stored |
| pi05_robocasa | `.../pi05_robocasa/data/probe_data/<Task>.pkl` (list of dicts) | 24 (no exclusions; `CloseDrawer`, `OpenDoubleDoor` have 0 failures) | 48–50 (1197 total) | 82.1 % (983/1197) | **1**/12/70 | 10/25/49 | **not identifiable**: failures end at very different lengths (10–49, per-task max 11–49); collector says `MAX_STEPS = 500`, `REPLAN_STEPS = 5` (`scripts/collect/eval_log_metrics.py:79-81`) which would give 100 — shipped data does not match that | s = 5 (collector default) |
| pi05_robocasa_multistage | `.../pi05_robocasa_multistage/data/probe_data/<Task>.pkl` | 5 | 50 (250 total) | 48.8 % (122/250) | 23/34.5/91 | 45/71/143 | not identifiable (failures 45–143, per-task max differs) | s = 5 presumably (same collector) |

Fields:
- LIBERO / GR00T JSONL: `{episode_id, task_id, task_description, success, length, steps:[{t, action_norm, chunk_mse,
  action_jerk, gripper_oscillation, denoising_curvature, eef_z, ...}]}`. pi0 steps also carry `eef_z_vel, eef_speed_3d,
  gripper_qpos_mean, gripper_qpos_vel, chunk_mse_mmd`; OpenVLA steps only the first 6; GR00T steps carry
  `is_replan, chunk_mse, action_norm, gripper_oscillation, denoising_curvature, physics_info{state.end_effector_position_absolute (3), state.gripper_qpos (2)}`
  (GR00T has no `task_description`; instructions come from `data/task_instructions.json`).
- pi0.5 PKL record: `episode_id, success, length, hidden_states (T,1024) float32, probe_features_10 (T,10),
  [probe_features_3 (T,3) single-stage only], task_name, instruction, [task_emb (512,) legacy], seed`.
  236 unique instructions over 24 tasks (instruction-level Qwen3 embeddings `data/qwen3_emb.pkl`); 19 over 5 multistage tasks.
- Task embeddings: LIBERO/GR00T `data/task_embeddings.npy` = dict task -> (1024,) Qwen3; pi0.5 keyed by instruction.
- Loaders drop episodes with `T < 5` (LIBERO, GR00T: `data.py` `if T < 5: continue`); pi0.5 does not, hence a
  success of length 1 (TurnOffMicrowave).
- Per-task success rates and length distributions: `results/inventory/per_task_tables.md`. Highlights: pi0 task_7
  has 0 failures, task_8 has 47/50 failures; OpenVLA per-task SR 0.26–0.80; pi0.5 single-stage per-task failures 0–26.
- **Successes end early (terminate on success); failures run to the timeout** for OpenVLA and GR00T (all), and for
  most pi0 failures. Sequences are *not* padded in the data; padding to the batch max happens only inside the
  DataLoader and is masked (loss) / unpacked (`pack_padded_sequence`).

## (b) Raw action chunks? Other per-step features?

- **No raw action chunks are shipped** for any benchmark — only per-step scalars. ActProbe uses two of them:
  `action_norm` (ACM) and `chunk_mse` (TCE) (`PAPER_FEAT_IDX`: `[0,1]` in the LIBERO schema, `[0,4]` in the
  GR00T/pi0.5 10-feature schema; `benchmarks/*/code/lib/data.py`). The README confirms raw rollouts were dropped
  (`.gitignore`: "drop the large baseline artifacts (hidden states, raw rollouts)").
- Other per-step scalars shipped: `action_jerk, gripper_oscillation, denoising_curvature` (OpenVLA: token entropy
  stored in this slot per extractor docstring), `eef_z`, and for pi0/GR00T/pi0.5 also EEF z-velocity, 3-D EEF speed,
  gripper qpos mean/vel (GR00T: full EEF xyz + gripper qpos in `physics_info`; derived features computed in
  `groot_robocasa/code/lib/data.py:76-88`). pi0 additionally has `chunk_mse_mmd`.
- **Hidden states (for SAFE / Cosine k-NN / LogpZO-as-implemented) are shipped only for the two pi0.5 benchmarks**
  (`hidden_states` (T,1024), already mean-pooled). Not shipped for pi0, OpenVLA, GR00T (`load_hs()` /
  `load_hs_meanpool()` point to `data/hidden_states*/` which do not exist in the release).

## (c) "First q fraction" and the timestep feature

The Table-1 runner scores with `_table1_core.score` (`scripts/_table1_core.py:66-80`):

```python
maxima[p["task_id"]] = max(maxima.get(p["task_id"], 0), p["length"])      # over the EVALUATION set
cut = min(p["length"], math.ceil(.25 * maxima[p["task_id"]]))
values.append(float(p["scores"][:cut].max()))
```
and asserts equality with `lib_shared.metrics.q_auc(..., mode="taskmax", q=.25)` (`reproduce_table1.py:128`;
`task_max_cutoff`, `lib_shared/metrics.py:61-65`: "task_max is the maximum episode length within the task (≈ timeout)").

So the window is **a fraction of the per-task maximum episode length observed in the test set** (≈ the timeout T
where failures run to timeout), i.e. **the same absolute number of steps for every episode of a task**, clamped to the
episode's own length — **not** a fraction of each episode's own length. Resulting cutoffs: pi0 26 steps
(= ceil(.25·104)), OpenVLA 130, GR00T 23, pi0.5-S per task 3–18 (median 7–11, because the per-task test max is a
variable-length failure or even a success), RoboCasaL 16–36. Episodes shorter than the cutoff (all successes) are
scored over their full length: 0 % of test episodes for LIBERO/RoboCasaL, 9–27 % for GR00T, 1–3 % for pi0.5-S.
Note the cutoff uses test-set lengths (future information, though label-agnostic), and for pi0.5-S it depends on
which failures land in the test set.
(`lib_shared/metrics.py` also implements `perep` = ceil(q·own length) and `taskmin`; all five benchmark shims now
call `mode="taskmax"` even though their docstrings still say "perep"/"task_min" — stale docs.)

Timestep feature (`scripts/_table1_core.py:28`, same in every `lib/methods/actprobe.py::score_episodes`):
```python
ts = (np.arange(length, dtype=np.float32) / 100.).reshape(-1, 1)
```
i.e. **absolute step index / 100**, not t/(T−1) as written in the paper (configs/table1.json: `"timestamp": "absolute
step index / 100"`). It does not depend on episode length (unit test `test_timestamp_does_not_depend_on_length`).
Successful episodes are **shorter sequences** (terminated on success); they are zero-padded to the batch max only for
batching and the padding is masked.

## (d) Seen / unseen splits

The runner uses **fixed partition files** (`artifacts/table1/partitions/<bm>/{allseen,unseen}_run_{1,2,3}.json`,
lists of `"<task>/loader_row_<i>"`), checked by SHA-256 — no seed is used at evaluation or training time. The
partitions are reproduced exactly by the repo split functions (`benchmarks/<bm>/code/lib/splits.py`;
seen: 70/15/15 per task×label with `random.Random(seed)`; unseen: tasks shuffled with `random.Random(seed+1000)`,
first `N_UNSEEN` held out, seen tasks split **70/30 train/val**) with these seeds:

| benchmark | run_1/2/3 = split-fn seed | N_UNSEEN (of tasks) |
|---|---|---|
| pi0_libero | 0 / 2 / 4 | 3 of 10 |
| openvla_libero | 0 / 4 / 5 | 3 of 10 |
| groot_robocasa | 0 / 1 / 2 | 7 of 22 |
| pi05_robocasa | 0 / 3 / 5 | 6 of 24 |
| pi05_robocasa_multistage | no match for seeds 0–9, 42, 123, 1234, 2024–2026 (seen only; `split_unseen` raises) | — |

So the "seeds {0,1,2}" of the paper (appendix, line 1102 of `papers/actprobe/actprobe_v1.txt`) are **not** what the
released partitions use for 3 of 5 benchmarks. Within the runner, the model seed is hard-coded:
`torch.manual_seed(0); np.random.seed(0); random.seed(0)` (`_table1_core.py:84-86`) for every run.

Held-out tasks / test-set sizes (succ / fail):

| setting | run_1 | run_2 | run_3 |
|---|---|---|---|
| pi0 seen | 62/28 (90) | 62/28 | 62/28 |
| pi0 unseen | tasks 4,5,7: 128/22 | tasks 0,4,5: 118/32 | **tasks 4,5,7 again**: 128/22 |
| OpenVLA seen | 52/41 (93) | 52/41 | 52/41 |
| OpenVLA unseen | tasks 4,5,7: 91/59 | **tasks 4,5,7 again**: 91/59 | tasks 0,1,3: 100/50 |
| GR00T seen | 442/260 (702) | 442/260 | 442/260 |
| GR00T unseen | CloseDoubleDoor, CoffeePressButton, OpenDoubleDoor, PnPCounterToMicrowave, TurnOffSinkFaucet, TurnOnSinkFaucet, TurnSinkSpout: 1011/388 | OpenDoubleDoor, PnPCabToCounter, PnPCounterToCab, PnPStoveToCounter, TurnOffMicrowave, TurnOnSinkFaucet, TurnSinkSpout: 920/473 | CoffeeSetupMug, OpenDrawer, PnPMicrowaveToCounter, PnPStoveToCounter, TurnOffMicrowave, TurnOnStove, TurnSinkSpout: 891/503 |
| pi0.5-S seen | 170/53 (223) | 170/53 | 170/53 |
| pi0.5-S unseen | CloseDoubleDoor, CoffeeServeMug, OpenDoubleDoor, OpenSingleDoor, PnPCabToCounter, TurnOffMicrowave: 254/46 | CoffeePressButton, CoffeeServeMug, OpenDoubleDoor, PnPCabToCounter, PnPStoveToCounter, TurnSinkSpout: 272/27 | CloseSingleDoor, OpenDrawer, OpenSingleDoor, PnPCounterToCab, PnPMicrowaveToCounter, TurnOnSinkFaucet: 250/50 |
| RoboCasaL seen | 22/24 (46) | 22/24 | 22/24 |

Train/val sizes: pi0 seen 342/68, unseen 239/111; OpenVLA seen 342/65, unseen 238–240/110–112; GR00T seen 3051/637,
unseen ~2080/~913; pi0.5-S seen 816/158, unseen ~612/~286; RoboCasaL 170/34. Test sets are small for LIBERO
(22–59 failures) and RoboCasaL (24 failures) -> large run-to-run variance (pi0 unseen bundled: 77.8 / 58.3 / 78.0).
The paper (Table 2 caption) says pi0.5 unseen uses "7 held-out tasks"; the code uses 6.

## (e) Baselines runnable from what is shipped

| method | code | data needed | runnable here? |
|---|---|---|---|
| STAC-Single | `lib/methods/stac.py` (cumsum of `chunk_mse`) in pi0, GR00T, pi0.5-S/L; **missing for OpenVLA** (paper omits it there) | shipped TCE scalars | **Yes**, all (done: `scripts/run_baselines.py`, OpenVLA with the same formula) |
| Cosine k-NN | `lib/methods/cosine_knn.py` (all 5) | hidden states | **pi0.5-S and RoboCasaL only** (done); not pi0/OpenVLA/GR00T (no hidden states) |
| SAFE-MLP / SAFE-LSTM (+TDQC) | methods in all 5; training scripts `code/train/train_safe_*.py` only for GR00T, pi0.5-S, pi0.5-L | hidden states + training (weights not shipped) | trainable for **pi0.5-S / RoboCasaL only**; GR00T has code but no hidden states; pi0/OpenVLA have neither training scripts nor hidden states. Not run in this task. |
| LogpZO | `lib/methods/logpzo.py` (two UNets on **hidden states**, `LOGPZO_IN_DIM = 20`), `train_logpzo.py` for GR00T / pi0.5 | hidden states (as implemented) | trainable for pi0.5-S / RoboCasaL only. Paper text describes LogpZO "over action sequences" — the code operates on hidden states. Not run. |
| FIPER, K-resampling variants (Table 2) | not in repo | resampled chunks | No |
| `eval_main_table.py` per benchmark | expects `checkpoints/<method>/<split>_seed{N}.pt` and seeded splits (not the fixed partitions) | — | not usable without baseline checkpoints |

## (f) The 27 bundled checkpoints

`artifacts/table1/<bm>/{allseen,unseen}_run_{1,2,3}.pt` — 5 benchmarks × (seen, unseen) × 3 runs, minus RoboCasaL
unseen = 27. Each is a state dict of `ActProbeNet` (22,945 params; OpenVLA uses different module names `lp/h0_lin/c0_lin`)
plus `norm_mean`, `norm_std` (and `selected_epoch=25` for RoboCasaL only). `run_k` is tied to partition `run_k`
(table above), not to a seed. Their AUCs on the fixed partitions are recorded as `reference_auc` in
`configs/table1.json`; the runner fails if it is off by > 0.01.
Provenance check (`scripts/check_ckpt_norms.py`, `results/inventory/ckpt_norm_check.txt`): for pi0, OpenVLA, pi0.5-S,
RoboCasaL the checkpoint normalisation stats equal `fit_norm()` of the released train partition exactly;
**for all 6 GR00T checkpoints they do not** (2–4 % relative difference; no split-function seed 0–49, train+val, or full
cohort matches). The GR00T checkpoints were therefore trained on a training set that is not the released one
(different data version or partition), so we cannot verify that their test episodes were unseen in training.
README: "complete historical training recipes are not available for every archived checkpoint."

## (g) Code vs paper differences

1. Timestep feature: code `t/100` (absolute), paper `t/(T−1)` with T = episode timeout.
2. ACM: paper "L2 norm of the current action chunk treated as a flat vector"; code = **RMS of the executed part
   only**: `executed = actions[:replan_steps]; sqrt(mean(executed**2))` (`pi0_libero/scripts/collect/extract_features.py:60-63`,
   same in GR00T/pi0.5 collectors). OpenVLA: norm of the single action.
3. q-window: paper "maximum score within the first q fraction of each rollout"; code = first ceil(q·max test-set length
   of the task) steps, same for all episodes of the task ("taskmax"), computed on the test set.
4. Model selection: paper "monitors validation ROC-AUC"; code selects on validation **q=0.25 taskmax AUC**.
5. Training budget: paper 400 epochs cosine, eval every 5, early stop after 50 epochs for all; code for GR00T uses
   300 epochs, eval every 10, **no early stopping** (`_table1_core.py:94-95,125`).
6. Unseen protocol: paper "train and val drawn from seen tasks using the same 70/15 split"; code 70/30 train/val.
7. Seeds: paper "3 random seeds {0,1,2}"; released partitions = split seeds {0,2,4}/{0,4,5}/{0,1,2}/{0,3,5}/unknown,
   model init seed always 0; two unseen settings contain a duplicated held-out task set (pi0 run_1 = run_3,
   OpenVLA run_1 = run_2), so "3 seeds" is effectively 2 distinct held-out sets there.
8. Architecture matches the appendix (Linear(1024,16)+ReLU, two Linear(16,32) for h0/c0, LSTM(3,32), dropout 0.4 on LSTM
   output, MLP 35->16->8->1, sigmoid; 22,945 params vs "≈24K"). Loss = BCE with label broadcast, averaged over valid
   steps (matches). Features z-scored with train mean/std (+1e-8 / +1e-7) as described.
9. pi0.5 unseen: paper caption says 7 held-out tasks; code holds out 6 (`pi05_robocasa/code/lib/splits.py:8`).
10. pi0.5 language conditioning is per **instruction** (236 instruction variants) rather than per task (README/code).
11. GR00T excludes 2 tasks with zero failures; pi0.5-S keeps 2 zero-failure tasks.
12. LogpZO is described over action sequences but implemented on hidden states.
13. `benchmarks/*/code/train/train_actprobe.py` (original per-benchmark trainer) uses seeded splits and seed = split
    seed, and `eval_main_table.py` uses seeded splits; the Table-1 runner instead uses fixed partitions + seed 0.
    These are different workflows; README says so.
