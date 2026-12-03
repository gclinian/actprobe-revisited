#!/bin/bash
# [lead] Test of the candidate cause of the cross-process difference found at arm A's pause (JOURNAL 2026-11-20 18:38):
# four keys of arm A in monitoring mode with cuDNN's per-process algorithm search switched off
# (--cudnn_benchmark 0; stock lerobot-eval and all our other runs use 1), run twice in separate processes.
#   -> $WM_RUN/data/c3_cudnn0_r1, $WM_RUN/data/c3_cudnn0_r2 ; comparisons printed at the end.
# Launch: tmux new-session -d -s wm-c3-cudnn "bash $WM_REPO/scripts/wm_c3_cudnn_test.sh > $WM_RUN/logs/wm_c3_cudnn_test.log 2>&1"
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
for r in 1 2; do
  bash $WM_REPO/scripts/wm_c3_run.sh 10800 $WM_RUN/data/c3_cudnn0_r$r --suite libero_10 --tasks 0,3 --inits 0,2 \
    --seeds 0 --n_action_steps 16 --monitor_stride 8 --cudnn_benchmark 0
done
PY=$WM_RUN/env_lerobot/bin/python
cd $WM_REPO
echo "=== benchmark-off run 1 vs run 2 (two processes)"
$PY -m wm.c3_compare_runs $WM_RUN/data/c3_cudnn0_r1 $WM_RUN/data/c3_cudnn0_r2
echo "=== common class (c3_verify2, benchmark on) vs benchmark-off run 1"
$PY -m wm.c3_compare_runs $WM_RUN/data/c3_verify2_mon8_nas16 $WM_RUN/data/c3_cudnn0_r1
echo "=== arm A campaign process (benchmark on) vs benchmark-off run 1"
$PY -m wm.c3_compare_runs $WM_RUN/data/c3_campA_nas16_mon8 $WM_RUN/data/c3_cudnn0_r1
