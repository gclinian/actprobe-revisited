#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# K concurrent SmolVLA rollout workers on one GPU, each 3 episodes of nominal spatial task 0 (distinct inits).
K=$1; G=${2:-1}
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh; cd $RUN_DIR
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=$G MUJOCO_EGL_DEVICE_ID=$G OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh  # [exp-G0S] 2026-11-19: refuse GPU 0 (broken; DECISIONS.md)
for i in $(seq 0 $((K-1))); do
  a=$((10 + 3*i)); b=$((a + 2))
  python -m vlafd.rollout --policy smolvla --no_attn --replan 10 --suite spatial --kind nominal --seed 0 --inits $a-$b --tasks 0 \
    --out data/smoke/conc$K/w$i > logs/rollout/conc${K}_w$i.log 2>&1 &
done
( sleep 45; nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader > logs/rollout/conc${K}_gpu.txt ) &
wait; echo CONC_DONE $K
