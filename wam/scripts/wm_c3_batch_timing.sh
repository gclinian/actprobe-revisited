#!/bin/bash
# [exp-c3] batch-size timing (wm/c3_batch_timing.py), after the stock-compare session ends; through the GPU gate.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export HF_HUB_OFFLINE=1 TQDM_DISABLE=1
while tmux has-session -t wm-c3-stock 2>/dev/null || tmux has-session -t wm-c3-smoke 2>/dev/null; do sleep 30; done
cd $WM_REPO
bash $WM_REPO/scripts/wm_gpu_wait.sh ${1:-11000} $WM_RUN/env_lerobot/bin/python -m wm.c3_batch_timing --batches 1,2,4 \
  --out $WM_RUN/data/c3_check/batch_timing.json
