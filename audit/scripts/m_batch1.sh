#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-M0] Screening batch 1: reference rows, then D1-D7 variants, one variant at a time (5 worker processes,
# CPU only, nice 15, one thread each). Usage: bash scripts/m_batch1.sh <commit> [list-file]
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN" || exit 1
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
COMMIT=${1:?commit}
LIST=${2:-scratch/m0/batch1_list.txt}
mkdir -p logs/method/batch1
for v in $(cat "$LIST"); do
  echo "$(date '+%F %T') start $v" >> logs/method/batch1/_progress.log
  nice -n 15 python -B scripts/m_screen.py --variant "$v" --commit "$COMMIT" --procs 5 > "logs/method/batch1/$v.log" 2>&1
  echo "$(date '+%F %T') done $v: $(tail -n 1 logs/method/batch1/$v.log)" >> logs/method/batch1/_progress.log
done
echo "$(date '+%F %T') BATCH_DONE" >> logs/method/batch1/_progress.log
