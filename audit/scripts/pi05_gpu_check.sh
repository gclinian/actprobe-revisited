#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] GPU-0 fault check C: compare campaign-6 originals with their GPU-1 re-runs -> results/gpu_check/rerun.md.
#   bash scripts/pi05_gpu_check.sh [extra args of scripts/gpu_check_rerun.py]
# CPU only, one process, nice 15. Safe to re-run any time (reads campaign6, campaign6_gpucheck(+_rerun_b*), writes
# only results/gpu_check/rerun*). Log logs/gpu_check/rerun_<time>.log.
RUN=${ACTPROBE_AUDIT_ROOT}
cd $RUN
source $RUN/env_rollout.sh >/dev/null
export OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mkdir -p logs/gpu_check
nice -n 15 python scripts/gpu_check_rerun.py "$@" 2>&1 | tee logs/gpu_check/rerun_$(date +%Y%m%d-%H%M%S).log
exit ${PIPESTATUS[0]}
