#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Smoke test: SmolVLA, 2 episodes of one nominal LIBERO-10 ("long") task and 2 of one nominal LIBERO-Spatial task,
# using the copied sibling rollout code as-is (python -m vlafd.rollout). Usage: smoke.sh <gpu> [tag] [extra rollout args]
GPU=${1:-1}; TAG=${2:-default}; shift 2; EXTRA="$@"
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export HF_HUB_OFFLINE=1
export CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh  # [exp-G0S] 2026-11-19: refuse GPU 0 (broken; DECISIONS.md)
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
mkdir -p logs/rollout data/smoke
for job in "long 0" "spatial 0"; do
  set -- $job
  suite=$1; task=$2
  out=data/smoke/${TAG}/${suite}_nominal_t${task}_s0
  echo "[$(date +%H:%M:%S)] START $suite task=$task tag=$TAG extra='$EXTRA'"
  /usr/bin/time -v nice -n 5 python -m vlafd.rollout --policy smolvla --no_attn --replan 10 --suite $suite --kind nominal \
      --seed 0 --inits 0-1 --tasks $task --out $out $EXTRA 2> >(tee logs/rollout/smoke_${TAG}_${suite}.time >&2)
  echo "[$(date +%H:%M:%S)] END $suite exit=$?"
done
