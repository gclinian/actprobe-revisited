#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] R6: LeRobot's own LIBERO evaluation of the pi0 checkpoint, re-run on GPU 1 (= scratch/pi0_diag/run_official.sh
# of [exp-D0] with CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1, the guard, and a new output directory; same command
# line: lerobot 0.7.0 lerobot-eval, checkpoint via scratch/pi0_diag/ckpt_official, libero_10 tasks 0-9, 10 episodes
# per task, batch 10, 256 x 256, compile off). Originals: results/pi0_diag/official/l10_nas{50,10} (GPU 0, invalid).
# Usage: rr_pi0_official.sh <tag> <n_action_steps>    e.g. l10_nas50 50 ; l10_nas10 10
TAG=$1; NAS=$2; TASKS="[0,1,2,3,4,5,6,7,8,9]"; NEP=10; BS=10
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1 OMP_NUM_THREADS=4
source $RUN_DIR/scripts/gpu1_guard.sh
python -m gpuguard || exit 97
OUT=$RUN_DIR/results/gpu0_rerun/pi0_official_gpu1/$TAG
[ -e $OUT ] && { echo "output $OUT exists"; exit 1; }
mkdir -p $(dirname $OUT)
nvidia-smi --query-gpu=index,memory.used,temperature.gpu --format=csv
echo "[$(date '+%F %T')] start $TAG n_action_steps=$NAS tasks=$TASKS n_episodes=$NEP batch=$BS (GPU 1)"
nice -n 5 lerobot-eval \
  --policy.path=$RUN_DIR/scratch/pi0_diag/ckpt_official \
  --policy.n_action_steps=$NAS \
  --policy.compile_model=false \
  --policy.device=cuda \
  --env.type=libero --env.task=libero_10 "--env.task_ids=$TASKS" \
  --env.observation_height=256 --env.observation_width=256 \
  --eval.n_episodes=$NEP --eval.batch_size=$BS --eval.use_async_envs=false \
  --output_dir=$OUT
rc=$?
echo "[$(date '+%F %T')] end $TAG rc=$rc"
nvidia-smi --query-gpu=index,memory.used,temperature.gpu --format=csv
exit $rc
