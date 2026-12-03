# R6 (prepared, not started): GPU-1 re-runs of the pi0 checkpoint's GPU-0 episodes  ([exp-G0P], 2026-11-19)

Plans written by `scripts/rr_pi0_prepare.py` (subset preset = same key, noise seed, reset seed, reset index, recording
mode and diagnosis factor as the original; keys in the source plan order; details in `pi0_rerun_plan.json`):

| target (data/pi0_nominal/) | source | keys | note |
|---|---|---|---|
| campaign3b_gpu1 | campaign3b | 1,074 | 1,073 GPU-0 keys + the key whose campaign-3b record is an error (re-run on GPU 0 in campaign3b_rerun_b1) |
| _diag_replan10_gpu1 | _diag_replan10 | 100 | diag replan 10 |
| _diag_replan50_gpu1 | _diag_replan50 | 100 | diag replan 50 |
| _validate_gpu1 | _validate | 20 | six-row full recording |
| _validate_rerun_gpu1 | _validate (keys of _validate_rerun) | 2 | determinism re-run |
| _diag_fp32_gpu1 | _diag_fp32 | 51 | the 51 finished keys (batch stopped at 51 of 100); float32: needs about 20 GB, MIN 22000 MiB |
| results/gpu0_rerun/pi0_official_gpu1/l10_nas50, l10_nas10 | LeRobot's own evaluation (scratch/pi0_diag/run_official.sh of [exp-D0]) | 2 x 100 | `scripts/rr_pi0_official.sh`; 10 vector envs in one process, MIN 21000 MiB |

Chain `scripts/rr_pi0_chain.sh` (NOT armed): waits for `data/pi05_nominal/campaign6_gpu1/COMPLETE`, then runs the
steps above one at a time with ONE pi0 process on GPU 1 (memory guard before every (re)start; crashed keys once;
`<target>/DONE` per step, re-arming resumes), then `scripts/rr_pi0_check.py` -> `results/gpu0_rerun/pi0_scene_check.csv`.
Arm: `tmux new-session -d -s ap-rr-pi0-wait "bash $PWD/scripts/rr_pi0_chain.sh >> $PWD/logs/gpu0_rerun/rr_pi0_chain.log 2>&1"`.
Estimate: campaign 3b 432,000 env steps (original lengths) at 33,300 steps/h (pi0, mostly alone on GPU 1) = 13 h;
diagnosis + validation about 2-3 h; LeRobot evaluation about 1 h; fp32 and the official evaluation need GPU 1 nearly to
themselves (about 20 GB), so they come last.
Code: src/aprollout/rollout_pi0.py differs from the campaign-3b / campaign-6 version (md5 2e9777ba, reconstructed in
scratch/rr_pi05/rollout_pi0.campaign6_version.py) only by the GPU guard, --keys-file and the support for subsets of
diagnosis campaigns (scratch/rr_pi05/rollout_pi0.diff_vs_campaign6.txt).
