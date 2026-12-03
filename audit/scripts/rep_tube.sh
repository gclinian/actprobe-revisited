#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-B7] driver: replicate-referenced tube score, matched pairs + forward-in-time rules (CPU only, 1 thread).
#   bash scripts/rep_tube.sh            -> results/rep_tube/, log logs/rep_tube.log
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh 2>/dev/null || true
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs
nice -n 5 python -B scripts/rep_tube.py --n-boot 2000 "$@" 2>&1 | tee logs/rep_tube.log
