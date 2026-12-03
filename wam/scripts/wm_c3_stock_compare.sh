#!/bin/bash
# [exp-c3] Stock lerobot-eval vs harness on the same episode (libero_10 task TASK, init 0, env seed 0,
# torch seed 0 set once before the policy is built, as lerobot-eval does). Runs after the smoke session ends.
# usage: scripts/wm_c3_stock_compare.sh NEED_MIB TASK NAS
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=$1; TASK=$2; NAS=$3
while tmux has-session -t wm-c3-smoke 2>/dev/null; do sleep 30; done
bash $WM_REPO/scripts/wm_c3_lerobot_eval_one.sh $NEED $WM_RUN/data/c3_stock_eval_t${TASK}_nas${NAS} $TASK $NAS 0
echo "stock exit $?"
bash $WM_REPO/scripts/wm_c3_run.sh $NEED $WM_RUN/data/c3_stock_harness_t${TASK}_nas${NAS} --tasks $TASK --inits 0 --seeds 0 \
  --n_action_steps $NAS --global_seed_once 0
echo "harness exit $?"
