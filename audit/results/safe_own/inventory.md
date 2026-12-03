# SAFE pre-collected rollouts: inventory (experiment G preparation)

Status (2026-11-18 06:33): **G1 done; G2-G4 NOT done - the archive could not be downloaded.**
Google Drive refused all 7 attempts (05:30-06:32, every 10 min) with "Too many users have viewed or downloaded this
file recently" (download quota on the shared file). No byte was received; nothing was extracted; no numbers about the
rollouts exist yet. Source tried: https://drive.google.com/file/d/1al7rUkUymx9HcT19Htl6-h76Yoy4RsAR/view?usp=drivesdk
(SAFE README table, `pi0fast-libero_10.zip`, 17.15 GB), via gdown 6.5.1, no cookies / no login. No Hugging Face copy under
the SAFE authors' account or the vla-safe organisation exists (search 05:29); a third-party repo `ryanhoangt/vla-safe-rollouts`
was not used because nothing from SAFE points to it.

## G1. How SAFE loads pi0-FAST LIBERO rollouts, builds features and splits, and computes ROC-AUC

All references: `third_party/SAFE` at commit b8e31df.

### Files and keys read per rollout (`failure_prob/data/pizero_fast.py:94-200`)
- Root = `${SAFE_OPENPI_ROLLOUT_ROOT}` + `pi0fast-libero_10` (`conf/dataset/pizero_fast.yaml:4-5`, prefix prepended in `conf/__init__.py:311-322`).
- `env_records/*.pkl` (one per rollout), natsorted (`:115,121`). Keys used: `model_infer_times` (number of policy calls),
  `replan_steps` (exec horizon), `task_suite_name`, `task_id`, `task_description`, `episode_idx` (typo `eposide_idx` fixed, `:134-136`),
  `episode_success`. The `.mp4` next to it is only referenced by path.
- `policy_records/*meta.pkl` (one per policy call), natsorted over the WHOLE folder and consumed sequentially:
  rollout k takes the next `model_infer_times` records (`:126,139-144`). There is no explicit link (no file-name match)
  between an env record and its policy records; alignment relies on both natsorted orders being chronological.
- Per policy record: `cfg.dataset.feat_name` array (n_tokens, 2048) bf16 and `actions` (pred_horizon, 7). `logits` is
  used only for hand-crafted token-uncertainty baselines (`:46-50`, `utils/failure_metrics.py:173-194`) and `actions`
  for STAC-Single (`:52-60`). Docstring (`:95-107`) lists further keys: `observation/state`, `prompt`, `decode_step`,
  `encoded`, `logits`, `pre_logits`, `raw_actions`, `state`, `action_start/end_index_in_vocab`.

### Hidden-state feature fed to SAFE-MLP / SAFE-LSTM
- `feat_name` default `pre_logits`, `token_idx_rel` default `"mean"` (`conf/__init__.py:73-88`, `PizeroFastDatasetConfig`).
- Pooling over tokens: `process_tensor_idx_rel` (`data/utils.py:352-401`): float r in [0,1] -> token `round((n_tok-1)*r)`;
  `"mean"` -> `A.mean(axis=-2)`; then cast to float32 (`pizero_fast.py:162`). One 2048-d vector per policy call;
  sequence length = number of policy calls (`model_infer_times`), not env steps.
- What the tensors are (official openpi fork, github.com/vla-safe/openpi, `src/openpi/models/pi0_fast.py`,
  `gemma_fast.py`, read on the web, not downloaded): `encoded` = output of the last Gemma transformer block (before the
  final RMSNorm); `pre_logits` = after the final RMSNorm (input of the vocabulary head); `logits` = vocabulary projection
  (stored slice: 2048 action-token vocabulary entries). Token axis: index 0 = last prefix (prompt+image) position from the
  prefill pass; index s+1 = the s-th generated token.
- The paper's batch script sweeps `dataset.feat_name=encoded,pre_logits` x `dataset.token_idx_rel=0.0,1.0,mean`
  x lr x lambda_reg, seeds 0-1-2 (`scripts/batch_training/submit_pi0fast_libero.bash:8-33`), and the reported number is
  the config with the best seed-mean `val_seen` score (`scripts/get_wandb_metrics.py:341-345`), i.e. hyper-parameters
  (including the feature/pooling) are selected on the same eval-seen rollouts that are reported. Which feature/pooling won
  for the paper's Table 1 is not recorded in the repo (only in their W&B project).
- `normalize_hidden_states` default False (`conf/__init__.py:28`).
- SAFE-MLP (`model/indep.py`): 2-layer MLP (hidden 256) + sigmoid per call, `cumsum=True` -> score = running SUM of
  per-call outputs (monotone non-decreasing in time). SAFE-LSTM (`model/lstm.py`): 1-layer LSTM (256) + sigmoid per call,
  `cumsum=False`.
- Side note (bug, no effect on SAFE-MLP/LSTM): `pad_rollout_batch` fills `action_vectors[i]` with the stale loop index `i`
  (`data/utils.py:250-252`), so padded action vectors are wrong; probes use only `features`.

### Seen/unseen tasks and train/eval rollouts per seed
- `train.py:50` seeds 0 before loading; `train.py:81` calls `seed_everything(seed)` (`utils/random.py`: python, numpy,
  torch) right before `split_rollouts` for each seed.
- `pizero_fast.split_rollouts` (`data/pizero_fast.py:234-236`) -> `openvla.split_rollouts` (`data/openvla.py:162-176`) since
  `data_path_unseen` is None: `task_ids = list(set(task_ids))`; `n_unseen = round(0.3*10) = 3`; `np.random.shuffle(task_ids)`;
  seen = first 7, unseen = last 3 (`unseen_task_ratio=0.3`, `conf/__init__.py:80`).
- `split_rollouts_by_seen_unseen` (`data/utils.py:140-179`): for each seen task in shuffled order,
  `torch.randperm(n_task)`; first `int(0.6*n_task)` -> train, rest -> val_seen (`seen_train_ratio=0.6`, `conf/__init__.py:81`);
  all rollouts of unseen tasks -> val_unseen.
- Verified: `numpy.random.seed(0); shuffle(list(range(10)))` gives seen [2,8,4,9,1,6,7] / unseen [3,0,5], identical to
  the hard-coded `TASK_SPLITS["openvla"]` in `utils/constants.py:102-124` (that constant is not used by the code).

### ROC-AUC reported in the paper
- `scripts/get_wandb_metrics.py:198` reports `falert_early_roc_auc` (v2 metric). Computed in
  `utils/metrics.py:166-198`: for each split (val_seen, val_unseen) ALL rollouts of the split are pooled across tasks;
  score per rollout = `max(s[:task_min_step])` (max-so-far up to T); label 1 = failure; `sklearn roc_curve` + `auc`.
- T = `task_min_step` = the minimum number of policy calls over ALL rollouts of that task in the dataset (train and eval
  together; `data/utils.py:257-270`, called at load time `pizero_fast.py:198`). Since LIBERO stops an episode at success,
  this is the length of the task's fastest success.
- Also logged (not the paper metric): `roc_auc/..._tq{q}` (`utils/metrics.py:50-76`), score at single index
  `round((task_min_step-1)*q)`, q in {0.25,0.5,0.75,1.0} (`utils/constants.py:93-100`), no max; and
  `falert_end_roc_auc` = max over the full rollout (`utils/metrics.py:214-221`).
- The value is the W&B run summary, i.e. the evaluation after the final epoch (`train.py:152-163`).

## G2/G3: ready-to-run pipeline (not executed on real data)

Scripts (all read the archive only through `zipfile` + a restricted unpickler; run with `python -I -B`):
- `scripts/safeown_download.py <drive_id> <out_zip> [bytes]` - gdown, `use_cookies=False`, resume, 10-min pauses, ~1 h budget,
  aborts if the run directory is within 20 GB of the 80 GB cap. Launch with HOME redirected to `cache/home_gdown`
  (gdown otherwise uses `~/.cache/gdown`).
- `scripts/safeown_list.py <zip> <out.tsv>` - member names / sizes / types, path-traversal check.
- `scripts/safeown_unpickle.py` - allowlist unpickler: numpy reconstruct/frombuffer/scalar/dtype, `ml_dtypes.bfloat16`
  (mapped to raw uint16 bits; ml_dtypes is not installed), `_codecs.encode`, basic builtins, OrderedDict/defaultdict;
  everything else (incl. persistent ids, object arrays) is refused and reported; plus a static `pickletools` scan.
  Tested on synthetic pickles (protocols 2/4/5, Fortran arrays; `collections.Counter` and `os.system` refused).
- `scripts/safeown_reduce_pi0fast.py <zip> <out_dir>` - SAFE loader replica: natsorted env/policy records, sequential
  assignment by `model_infer_times`; stores per rollout (`rollouts/rNNNN.npz` + `meta.jsonl`): all scalar env-record fields
  (task id/description, episode index, success, replan steps, ...), n_calls, per-call actions chunk (float32), state,
  raw action tokens, decode_step, n_tokens, the 4 SAFE token-uncertainty metrics from `logits`, and features
  `feat_{pre_logits,encoded}_{mean,0.0,1.0}` in float16 (default = `feat_pre_logits_mean`), `mean` emulating numpy's
  bfloat16 accumulation as SAFE's code would compute it. It also checks prompt == task_description per call and reports
  fp16 overflow. Untested on the real archive (structure only known from the loader docstring).
- `scripts/safeown_splits_metrics.py <out_dir> <out.json>` - SAFE split for seeds 0,1,2 + task-prior / oracle / pair-share /
  step-count AUROCs under `falert_early` (max to task_min_step), `tq{0.25,0.5,0.75,1.0}` and `falert_end`.
- `scripts/safeown_verify_split.py <out_dir>` - runs SAFE's own `openvla.split_rollouts` (imported from third_party/SAFE)
  and asserts identical train/val_seen/val_unseen membership; passed for seeds 0,1,2 on a synthetic 10x50 set.

Data-independent facts already fixed: task split per seed (task ids 0-9, assuming LIBERO-10 ids 0-9 as in the archive):
seed 0 seen [2,8,4,9,1,6,7] / unseen [3,0,5]; seed 1 seen [2,9,6,4,0,3,1] / unseen [7,8,5]; seed 2 seen [4,1,5,0,7,2,3] /
unseen [6,9,8]. With 50 rollouts per task: train 210, val_seen 140, val_unseen 150 per seed.

Analytical note for the step-count score under SAFE's convention: any score that only grows with time, evaluated as
max(s[:task_min_step]) or at index round((task_min_step-1)*q), becomes a per-task constant (a function of the task's
shortest rollout), so its AUROC is a task-level quantity; SAFE-MLP's cumsum score is monotone too, so its paper score is
its value at call task_min_step-1.
