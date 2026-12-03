#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-S] Campaign 4 (scene sensitivity) analysis: rebuild results/perturb/summary.md + S*.csv from all FINISHED
# campaign-4 episodes (records in episodes.jsonl) and the complete campaigns 1 / 2 (results/rep/ tables, built by
# scripts/rep_pipeline.sh). Re-runnable any time, also while campaign 4 is running (reads only finished episodes;
# never touches the workers). Incremental per-episode cache in results/perturb/cache/.
#   bash scripts/perturb_pipeline.sh [--n-boot 2000] [--workers 3]
# CPU only (CUDA_VISIBLE_DEVICES=""), OMP_NUM_THREADS=1, nice -n 5. Log: logs/perturb/perturb_pipeline_<ts>.log.
# A lock (results/perturb/.perturb_pipeline.lock) prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mkdir -p logs/perturb results/perturb
LOG=logs/perturb/perturb_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>results/perturb/.perturb_pipeline.lock
flock -n 9 || { echo "another perturb_pipeline run holds results/perturb/.perturb_pipeline.lock" >&2; exit 1; }
for f in results/rep/episodes.csv results/rep/calls.npz results/rep/labels_c2.jsonl; do
  [ -e "$f" ] || { echo "missing $f: run scripts/rep_pipeline.sh first" >&2; exit 1; }
done
{
  echo "[$(date '+%F %T')] perturb_pipeline start"
  ( source "$RUN/env.sh" >/dev/null
    /usr/bin/time -f "perturb_analysis wall %e s, max RSS %M kB" nice -n 5 python scripts/perturb_analysis.py "$@" )
  echo "[$(date '+%F %T')] perturb_pipeline done"
} 2>&1 | tee "$LOG"
