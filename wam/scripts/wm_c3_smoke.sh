#!/bin/bash
# [exp-c3] Smoke evaluation of Cosmos3-Edge-Policy-LIBERO_10 with the harness: (A) chunk 16 / n_action_steps 16,
# then (B) n_action_steps 8, both on libero_10 tasks 0-9 x inits 0,1, seed 0, bf16. Sequential (GPU memory).
# usage: scripts/wm_c3_smoke.sh NEED_MIB [INITS]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:-10000}; INITS=${2:-0,1}
bash $WM_REPO/scripts/wm_c3_run.sh $NEED $WM_RUN/data/c3_smoke_A_nas16 --suite libero_10 --tasks 0-9 --inits $INITS --seeds 0 --n_action_steps 16 --save_video_every 10
echo "A exit $?"
bash $WM_REPO/scripts/wm_c3_run.sh $NEED $WM_RUN/data/c3_smoke_B_nas8 --suite libero_10 --tasks 0-9 --inits $INITS --seeds 0 --n_action_steps 8 --save_video_every 10
echo "B exit $?"
