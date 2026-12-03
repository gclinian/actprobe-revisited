#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-A] Replicate analysis (LIBERO-10, campaign 1 seeds 0/1 + campaign 2 seeds 2-5): rebuild everything in
# results/rep/ from all FINISHED episodes (records in episodes.jsonl). Incremental caches; safe to re-run any time.
#   bash scripts/rep_pipeline.sh [--n-boot 2000]
# CPU only (CUDA_VISIBLE_DEVICES=""), <= 4 processes, OMP_NUM_THREADS=1, nice -n 5.
# Steps:
#   1 scripts/rep_dataset.py   (analysis env)  episode table + per-call features; asserts vs existing campaign-1 values
#   2 scripts/rep_labels.py    (rollout env, MuJoCo replay without rendering)  v3 failure labels of campaign 2;
#                                               asserts that re-labelling a campaign-1 sample reproduces labels_v3.jsonl
#   3 scripts/rep_analysis.py  (analysis env)  A1-A6 -> results/rep/summary.md, results/rep/A*.csv, results/rep/fig/
# Log: logs/rep/rep_pipeline_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mkdir -p logs/rep results/rep
LOG=logs/rep/rep_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>results/rep/.rep_pipeline.lock
flock -n 9 || { echo "another rep_pipeline run holds results/rep/.rep_pipeline.lock" >&2; exit 1; }
FILTER='robosuite WARNING|private macro|setup_macros'
HOME_LIBERO_BEFORE=$([ -e "$HOME/.libero" ] && echo yes || echo no)
{
  echo "[$(date '+%F %T')] rep_pipeline start"
  ( source "$RUN/env.sh" >/dev/null
    nice -n 5 python scripts/rep_dataset.py --workers 4 )
  ( source "$RUN/env_rollout.sh" >/dev/null
    export CUDA_VISIBLE_DEVICES=""
    nice -n 5 python scripts/rep_labels.py --workers 4 )
  ( source "$RUN/env.sh" >/dev/null
    nice -n 5 python scripts/rep_analysis.py "$@" )
  if [ "$HOME_LIBERO_BEFORE" = no ] && [ -e "$HOME/.libero" ]; then
    echo "WARNING: $HOME/.libero appeared during the run (remove it and journal it)"
  fi
  echo "[$(date '+%F %T')] rep_pipeline done"
} 2>&1 | grep --line-buffered -v -E "$FILTER" | tee "$LOG"
