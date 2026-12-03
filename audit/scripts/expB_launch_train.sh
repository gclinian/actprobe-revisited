#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Exp B3 training: 90 jobs (3 protocols x 6 variants x 5 folds), 4 worker processes (1 thread each).
# [exp-G0J guard] GPU 0 is broken (DECISIONS.md 2026-11-19): all 4 workers on physical GPU 1 (was: 2 per GPU).
cd ${ACTPROBE_AUDIT_ROOT}
source env.sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
mkdir -p logs/expB
for w in 0 1 2 3; do
  gpu=1
  ( export CUDA_VISIBLE_DEVICES=$gpu GPU1_GUARD_RENDER=0; source scripts/gpu1_guard.sh ) || exit 97
  CUDA_VISIBLE_DEVICES=$gpu python scripts/expB_train.py --jobs all --worker $w --nworkers 4 --impl copy --device cuda \
     > logs/expB/train_w$w.log 2>&1 &
done
wait
echo ALLDONE >> logs/expB/train_w0.log
