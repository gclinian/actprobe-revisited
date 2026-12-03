#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-C5] Learning curves of the pre-execution predictors (curve N, curve R, equal budget) -> results/pre_curve/.
#   bash scripts/pre_curve.sh        (CPU only; 4 worker processes; nice 5; OMP_NUM_THREADS=1; reads results/pre only)
# Steps: (1) fits, one job per (fold seed, outer fold) (scripts/pre_curve.py fit), (2) metrics + bootstrap + summary
#        (scripts/pre_curve.py eval), (3) figure 17 (scripts/fig_pre_curve.py).
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs/pre_curve results/pre_curve
STAMP=$(date +%Y%m%d-%H%M%S)
LOG=logs/pre_curve/pre_curve_$STAMP.log
exec > >(tee -a "$LOG") 2>&1
echo "[$(date '+%F %T')] pre_curve start (log $LOG)"
rm -f results/pre_curve/preds/R*_f*.npz results/pre_curve/preds/R*_f*.json
nice -n 5 python -B scripts/pre_curve.py fit --workers 4 --draws "${PRE_CURVE_DRAWS:-3}"
nice -n 5 python -B scripts/pre_curve.py eval
if [ -f scripts/fig_pre_curve.py ]; then nice -n 5 python -B scripts/fig_pre_curve.py; fi
echo "[$(date '+%F %T')] pre_curve done"
