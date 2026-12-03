#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh  # [exp-G0S] 2026-11-19: refuse GPU 0 (broken; DECISIONS.md)
( sleep 60; nvidia-smi > logs/rollout/bench_nvidia_smi.txt ) &
python -m aprollout.bench --suite spatial --task 0 --out logs/rollout/bench_spatial.json
echo BENCH_EXIT=$?
# reproducibility: rerun long task 0 init 1 (same seed) into a separate dir, compare with data/smoke/default
python -m vlafd.rollout --policy smolvla --no_attn --replan 10 --suite long --kind nominal --seed 0 --inits 1 --tasks 0 --out data/smoke/repeat/long_nominal_t0_s0
echo REPEAT_EXIT=$?
