#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-B5] driver for scripts/rep_probes.py: CPU only, 1 thread per process, nice 5; the two scoring families run in
# parallel (separate processes: each imports its own ActProbe benchmark package `lib`), then the analysis.
# Usage: bash scripts/rep_probes.sh   (log: logs/rep_probes/)
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
source $RUN/env.sh >/dev/null 2>&1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p $RUN/logs/rep_probes $RUN/results/rep_probes/cache
cd $RUN
TS=$(date +%Y%m%d-%H%M%S)
nice -n 5 python -B scripts/rep_probes.py score --family actprobe > logs/rep_probes/score_actprobe_$TS.log 2>&1 &
P1=$!
nice -n 5 python -B scripts/rep_probes.py score --family safe > logs/rep_probes/score_safe_$TS.log 2>&1 &
P2=$!
wait $P1; wait $P2
nice -n 5 python -B scripts/rep_probes_tf32check.py --score-all > logs/rep_probes/tf32check_$TS.log 2>&1
nice -n 5 python -B scripts/rep_probes.py analyze > logs/rep_probes/analyze_$TS.log 2>&1
echo "done $TS"
