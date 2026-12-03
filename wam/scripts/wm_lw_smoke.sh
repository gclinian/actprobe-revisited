#!/bin/bash
# [exp-lw] GPU smoke of Light-WAM LIBERO-10 (DO NOT launch without the lead's go): tasks 0-9 x inits 0,1 x seed 0
# = 20 episodes, official setting (32 predicted / 10 executed, 30 no-op steps, 700 policy steps, bf16, released
# step_080000.pt), to compare with the published 93.0 % (465/500, eval_logs/summary_libero_10.json).
#   -> $WM_RUN/data/lw_smoke   (log: $WM_RUN/logs/wm_lw_smoke.log)
# Launch:  tmux new-session -d -s wm-lw-smoke "bash $WM_REPO/scripts/wm_lw_smoke.sh > $WM_RUN/logs/wm_lw_smoke.log 2>&1"
# NEED_MIB default 6000 is an ESTIMATE, not measured: authors' 4.1 GiB peak (paper Table 4) + CUDA context
# (~0.5 GiB) + the MuJoCo EGL renderer (~0.7 GiB, as measured for the Cosmos3 arm). The gate adds a 1500 MiB margin,
# so it starts when >= 7500 MiB are free. The first records' nvsmi_proc_mib_max_sampled give the measured value.
# --check_seed_independence: verifies once on the GPU that the chunk does not depend on the global seed.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:-6000}; SCENE=${SCENE:-lerobot}
bash $WM_REPO/scripts/wm_lw_run.sh $NEED $WM_RUN/data/lw_smoke --suite libero_10 --tasks 0-9 --inits 0,1 --seeds 0 \
  --scene_mode $SCENE --check_seed_independence --save_video_every 5
