#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-M0] Batch 4 Part B: ablations of stack_shrunk (development protocol v3). Usage: bash scripts/m_batch4abl.sh <commit> [list]
# list lines: "<variant> [extra flags]"; one variant at a time, 5 CPU worker processes, nice 15, one thread each.
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN" || exit 1
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
COMMIT=${1:?commit}
LIST=${2:-scratch/m0/batch4abl_list.txt}
mkdir -p logs/method/batch4abl
while read -r v flags; do
  [ -z "$v" ] && continue
  lf="logs/method/batch4abl/${v//:/_}.log"
  echo "$(date '+%F %T') start $v" >> logs/method/batch4abl/_progress.log
  nice -n 15 python -B scripts/m_screen_v3abl.py --variant "$v" --commit "$COMMIT" --procs 5 $flags > "$lf" 2>&1
  echo "$(date '+%F %T') done $v: $(tail -n 1 $lf)" >> logs/method/batch4abl/_progress.log
done < "$LIST"
if [ "${WITH_EXTRAS:-1}" = "1" ]; then
  for sc in m_rule_rc_v3 m_lcurve_v3; do
    echo "$(date '+%F %T') start $sc" >> logs/method/batch4abl/_progress.log
    nice -n 15 python -B scripts/$sc.py --commit "$COMMIT" --procs 5 > "logs/method/batch4abl/$sc.log" 2>&1
    echo "$(date '+%F %T') done $sc: $(tail -n 1 logs/method/batch4abl/$sc.log)" >> logs/method/batch4abl/_progress.log
  done
fi
echo "$(date '+%F %T') BATCH_DONE" >> logs/method/batch4abl/_progress.log
