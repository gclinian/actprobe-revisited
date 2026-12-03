#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-B6] driver: forward-in-time replicate history x run-time monitor decision analysis (CPU only, 1 thread).
#   bash scripts/rep_decision.sh            -> results/rep_decision/, log logs/rep_decision.log
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh 2>/dev/null || true
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs
nice -n 5 python -B scripts/rep_decision.py --n-boot 2000 "$@" 2>&1 | tee logs/rep_decision.log
