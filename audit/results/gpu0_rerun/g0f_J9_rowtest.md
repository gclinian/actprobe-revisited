# J9: the π0 row-noise tests, re-run on GPU 1

[exp-G0F], 2026-11-21 13:50. Inventory item J9, "row-noise tests", device not recorded, so counted as GPU 0
(`results/gpu0_rerun/inventory_jobs.md` row J9 and surprise 7).

## What the tests are

- **Script:** `scripts/pi0_row_noise_test.py` ([exp-P0], 2026-11-18): GPU, one process, read-only on data. It builds one
  real observation: LIBERO-10 task 0, init 0, the campaign's reset path, 10 settle steps. Then it makes four calls of
  the π0 scorer as used by `aprollout.rollout_pi0` (6 rows: requested instruction, empty instruction, 4 more noise
  draws):
  - (A) a normal call with the episode's noise seed;
  - (B) the same call with all noise draws forced equal, so rows 0 and 2-5 must coincide;
  - (C) call A repeated in the same process (in-process determinism);
  - a comparison of call A with the logged first call of the validation episode, which ran in another process.
- **Original runs** (`JOURNAL.md:477-479`, the second half of the [exp-P0] validation session, which ran on GPU 0
  according to the session's launch line, `JOURNAL.md:450`):
  - `logs/pi0_val/rowtest_default.{log,npz}` (12:22-12:25), against `data/pi0_nominal/_validate` (GPU 0);
  - `logs/pi0_val/rowtest_det1.log` (12:28) with `PI0_DET=1` (deterministic algorithms, cudnn.deterministic,
    `CUBLAS_WORKSPACE_CONFIG`). It died at its first call with "CUDA error: an illegal memory access" and was not
    retried.
- **Statement that rests on them:** Paper B §10, `paper/B/draft.md:755-757`: "the π0 checkpoint is not
  [bit-reproducible on one GPU] (a repeated call differs by about 0.02 in normalised action units)". The 0.02 is
  line C of `rowtest_default.log` (0.0206). The same statement is in `rounds/04/REPORT.md:351` (history). No other
  sentence of the drafts or REPORT.md uses them. `results/rep_pi0/validation.md` does not exist, neither in results/
  nor in the snapshot.

## What was run

- **Script:** `scripts/g0f_J9_rowtest.sh` (tmux `ap-g0f-J9`, log `logs/gpu0_rerun/g0f_J9_rowtest.log`).
  - GPU 1 only: `CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1`, `scripts/gpu1_guard.sh` and `python -m gpuguard`
    both passed.
  - One process at a time; GPU 1 empty before the start. The script `pi0_row_noise_test.py` was unchanged.
  - Validation directory: `data/pi0_nominal/_validate_gpu1` (the GPU-1 re-run of `_validate`).
- **Runs:** default flags 13:45:04-13:46:24 (rc 0), then `PI0_DET=1` 13:46:24-13:47:47 (rc 0). That is about 3 min of
  GPU time; peak 9.4 GB allocated.
- **Outputs:** `logs/gpu0_rerun/pi0_rowtest_gpu1/rowtest_{default,det1}_gpu1.{log,npz}`. The originals in
  `logs/pi0_val/` are untouched.
- **Also run (CPU, read-only):** `scripts/pi0_val_checks.py determinism` on the two keys run twice in separate
  processes: `_validate_gpu1` x `_validate_rerun_gpu1` (GPU 1 x GPU 1), and `_validate` x `_validate_rerun`
  (GPU 0 x GPU 0, the original).

## Original (GPU 0) vs GPU 1

| line of the test | GPU 0, default (2026-11-18) | GPU 1, default | GPU 1, PI0_DET=1 |
|---|---|---|---|
| B: all noise equal, max abs(row 0 - row r), r = 2..5 | 0.0 / 0.0047 / 0.0058 / 0.0058 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| B: row 0 vs row 1 (empty instruction) | 2.777 (rms 0.907) | 2.777 (rms 0.907) | 2.784 (rms 0.907) |
| A vs B, rows 0 and 1 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| **C vs A: same call repeated in the same process** (chunks / emb) | **0.0206 / 0.031** | **0.0 / 0.0** | 0.0 / 0.0 |
| logged first call of the validation episode (other process) vs A (chunks fp16 / emb) | 0.0107 / 0.0625 (vs `_validate`, GPU 0) | **0.0 / 0.0** (vs `_validate_gpu1`) | 0.0139 / 0.0625 (deterministic kernels differ from the default ones that logged the episode) |
| run completes | default yes; PI0_DET=1 crashed ("illegal memory access") | yes | **yes** |

- **Same input:** the observation state is identical on both cards (max diff 0.0).
- **Call A across cards (default flags):** GPU 0 vs GPU 1 differs by 0.0033 in the chunks; the embedding is equal.

**Whole episodes run twice in separate processes** (`pi0_val_checks.py determinism`, 2 keys, all 34 recorded fields
compared):

| card | KITCHEN_SCENE4 bowl / drawer (t3 i1) | KITCHEN_SCENE6 mug / microwave (t9 i0) |
|---|---|---|
| GPU 0 x GPU 0 (`_validate` x `_validate_rerun`) | chunks differ by 2.03, actions by 0.11; both succeed at T 231 | chunks 6.11, actions 2.03, eef up to 0.36; both fail |
| GPU 1 x GPU 1 (`_gpu1` sets) | **bit-identical** (action, chunks, emb, sim state, ...: 0.0); both fail at T 500 | **bit-identical** in every array; both fail. Only `model_xml_zlib` differs in length (7,596 vs 7,575 bytes; the scene check compares the XML after normalisation) |

The key t3 i1 succeeds at T 231 on GPU 0 and fails at T 500 on GPU 1.

## What changes

- **Paper B §10, lines 755-757, "the π0 checkpoint is not (a repeated call differs by about 0.02 in normalised
  action units)": the GPU-1 measurements do not reproduce it.**
  - On the healthy card, the same call repeated in one process is bit-identical.
  - The fresh call equals the call logged by another process.
  - Two whole 500-step episodes re-run in separate processes are bit-identical in every array.
  - The 0.02, the batch-position differences between rows (0.005), the cross-process 0.011 and the PI0_DET=1 crash
    were all measured on GPU 0.
  - The sentence and the corresponding line of the B §10 note have to be rewritten from the GPU-1 numbers above
    (marker B:757 of the runbook). The source becomes this file plus `logs/gpu0_rerun/pi0_rowtest_gpu1/`.
- **Caution on the evidence:** it is one observation (A/B/C) and two episodes. It shows reproducibility on GPU 1, not
  bit-identity across two healthy cards.
- **Effect on comparisons:** the GPU-0 x GPU-1 comparison of campaign 3b (outcome differs in ~11.6 % of the keys in
  the partial preview; 2 of 623 bit-identical) now has a healthy-card reference of 2 of 2 bit-identical. No other
  statement of the drafts or REPORT.md rests on the row tests (grep).

Files: `scripts/g0f_J9_rowtest.sh`, `logs/gpu0_rerun/g0f_J9_rowtest.log`, `logs/gpu0_rerun/pi0_rowtest_gpu1/`.
