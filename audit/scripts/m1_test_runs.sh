#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-M1] The two test runs of the frozen levels_v2 (one per protocol), sequential, 4 worker processes at nice 15, CPU.
# Usage: bash scripts/m1_test_runs.sh <run token = HEAD short hash at launch> [cv|t1|both]
# If HEAD moves between the two runs (another agent's checkpoint), the Table-1 run refuses; it is then started by hand
# with the new HEAD as token (the guard re-checks that every guarded file equals the committed version).
set -u
T=${1:?run token}
W=${2:-both}
cd ${ACTPROBE_AUDIT_ROOT}
source env.sh > /dev/null 2>&1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
if [ "$W" = both ] || [ "$W" = cv ]; then
  echo "CV START $(date '+%F %T')"
  nice -n 15 python -B scripts/m1_eval.py --run-token "$T" --procs 4
  echo "CV END rc=$? $(date '+%F %T')"
fi
if [ "$W" = both ] || [ "$W" = t1 ]; then
  echo "T1 START $(date '+%F %T')"
  nice -n 15 python -B scripts/m1_eval_table1.py --run-token "$T" --procs 4
  echo "T1 END rc=$? $(date '+%F %T')"
fi
