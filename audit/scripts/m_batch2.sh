#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-M0] Screening batch 2 (development protocol v2, DR-M3). Usage: bash scripts/m_batch2.sh <commit> [list]
# list lines: "<variant> [extra flags]"; one variant at a time, 5 CPU worker processes, nice 15, one thread each.
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN" || exit 1
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
COMMIT=${1:?commit}
LIST=${2:-scratch/m0/batch2_list.txt}
mkdir -p logs/method/batch2
while read -r v flags; do
  [ -z "$v" ] && continue
  lf="logs/method/batch2/${v//:/_}.log"
  echo "$(date '+%F %T') start $v" >> logs/method/batch2/_progress.log
  nice -n 15 python -B scripts/m_screen_v2.py --variant "$v" --commit "$COMMIT" --procs 5 $flags > "$lf" 2>&1
  echo "$(date '+%F %T') done $v: $(tail -n 1 $lf)" >> logs/method/batch2/_progress.log
done < "$LIST"
echo "$(date '+%F %T') BATCH_DONE" >> logs/method/batch2/_progress.log
