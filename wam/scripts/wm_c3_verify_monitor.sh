#!/bin/bash
# [exp-c3] Verification of the monitoring mode on 4 smoke-A keys (tasks 0,3,5,8 x init 0; task 8 = long episode):
# (1) plain repeat of smoke A (nas16, no monitoring) in a new process -> yardstick vs data/c3_smoke_A_nas16;
# (2) same keys with --monitor_stride 8 -> executed actions / steps / success must equal (1) exactly.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:-10800}
bash $WM_REPO/scripts/wm_c3_run.sh $NEED $WM_RUN/data/c3_verify_plain_nas16 --tasks 0,3,5,8 --inits 0 --seeds 0 --n_action_steps 16
echo "plain exit $?"
bash $WM_REPO/scripts/wm_c3_run.sh $NEED $WM_RUN/data/c3_verify_mon8_nas16 --tasks 0,3,5,8 --inits 0 --seeds 0 --n_action_steps 16 --monitor_stride 8
echo "mon exit $?"
