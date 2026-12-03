#!/bin/bash
# [exp-c3] Stock lerobot-eval, batch 1, ONE episode of one task (episode 0 = init 0, env seed = --seed),
# for comparison with the harness run with the same seeding:
#   python -m wm.rollout_lerobot --global_seed_once SEED --tasks TASK --inits 0 --n_action_steps NAS ...
# usage: scripts/wm_c3_lerobot_eval_one.sh NEED_MIB OUT_DIR TASK NAS [SEED]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=$1; OUT=$2; TASK=$3; NAS=$4; SEED=${5:-0}
CKPT=$(ls -d $HF_HOME/hub/models--lerobot--Cosmos3-Edge-Policy-LIBERO_10/snapshots/*)
export HF_HUB_OFFLINE=1 TQDM_DISABLE=1
cd $WM_RUN
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" $WM_RUN/env_lerobot/bin/lerobot-eval \
  --policy.path=$CKPT --policy.dtype=bfloat16 --policy.n_action_steps=$NAS --tf32=false --seed=$SEED \
  --env.type=libero --env.task=libero_10 "--env.task_ids=[$TASK]" \
  --env.observation_height=256 --env.observation_width=256 \
  --eval.n_episodes=1 --eval.batch_size=1 --eval.use_async_envs=false \
  --output_dir=$OUT
