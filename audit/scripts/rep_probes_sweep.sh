#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-V5] driver: SAFE-MLP grid on own hidden states (scripts/rep_probes_sweep_*.py). CPU only, 8 x 1-thread workers,
# nice 15. Usage: bash scripts/rep_probes_sweep.sh sweep | select | test | final     (logs: logs/rep_probes_sweep/)
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
source $RUN/env.sh >/dev/null 2>&1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd $RUN
mkdir -p logs/rep_probes_sweep results/rep_probes_sweep
case "$1" in
  prep)   nice -n 15 python -B scripts/rep_probes_sweep_prep.py ;;
  sweep)  python -B scripts/rep_probes_sweep_queue.py run results/rep_probes_sweep/jobs_sweep.json --workers 8 ;;
  select) nice -n 15 python -B scripts/rep_probes_sweep_analyze.py select ;;
  test)   python -B scripts/rep_probes_sweep_queue.py run results/rep_probes_sweep/jobs_test.json --workers 8 ;;
  final)  nice -n 15 python -B scripts/rep_probes_sweep_analyze.py final ;;
  after-sweep) bash $0 select && bash $0 test && bash $0 final ;;
esac
