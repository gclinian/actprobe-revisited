#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-V1] driver for scripts/rep_decomp.py: CPU only, one process, 1 thread, nice 10. Log: logs/rep_decomp/.
# Usage: bash scripts/rep_decomp.sh
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd $RUN
source env.sh > /dev/null 2>&1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs/rep_decomp results/rep_decomp
TS=$(date +%Y%m%d_%H%M%S)
nice -n 10 python -B scripts/rep_decomp.py --n-boot 2000 > logs/rep_decomp/rep_decomp_$TS.log 2>&1
echo "log: logs/rep_decomp/rep_decomp_$TS.log"
