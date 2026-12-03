#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-C4] Pre-execution failure predictors: rebuild results/pre/ from all finished episodes.
#   bash scripts/pre_pipeline.sh               (CPU only; <= 4 processes; nice 5; OMP_NUM_THREADS=1)
# Steps: (0) refresh the replicate dataset (scripts/rep_pipeline.sh, other agent's pipeline, unchanged; skip with
#        PRE_SKIP_REP=1), (1) features (scripts/pre_features.py), (2) nested CV fits, 2 settings x 5 fold seeds
#        (scripts/pre_models.py, 4 in parallel), (3) metrics + bootstrap (scripts/pre_eval.py), (4) summary
#        (scripts/pre_summary.py -> results/pre/summary.md).
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs/pre results/pre
STAMP=$(date +%Y%m%d-%H%M%S)
LOG=logs/pre/pre_pipeline_$STAMP.log
exec > >(tee -a "$LOG") 2>&1
echo "[$(date '+%F %T')] pre_pipeline start (log $LOG)"
if [ "${PRE_SKIP_REP:-0}" != "1" ]; then
  nice -n 5 bash scripts/rep_pipeline.sh > logs/pre/rep_pipeline_$STAMP.log 2>&1
  echo "[$(date '+%F %T')] rep_pipeline done (logs/pre/rep_pipeline_$STAMP.log)"
fi
nice -n 5 python scripts/pre_features.py --workers 4
rm -f results/pre/main/preds_seed*.npz results/pre/c1/preds_seed*.npz
printf "%s\n" main:0 main:1 main:2 main:3 main:4 c1:0 c1:1 c1:2 c1:3 c1:4 | \
  xargs -P 4 -I{} bash -c 's={}; nice -n 5 python scripts/pre_models.py --setting ${s%%:*} --fold-seed ${s##*:} \
     > logs/pre/models_${s%%:*}_seed${s##*:}_'"$STAMP"'.log 2>&1 && echo "[$(date +%T)] models {} ok" || { echo "models {} FAILED"; exit 255; }'
nice -n 5 python scripts/pre_eval.py --setting main &
P1=$!
nice -n 5 python scripts/pre_eval.py --setting c1 &
P2=$!
wait $P1
wait $P2
nice -n 5 python scripts/pre_summary.py
echo "[$(date '+%F %T')] pre_pipeline done"
