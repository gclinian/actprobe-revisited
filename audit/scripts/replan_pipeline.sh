#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-R5] Campaign 5 (SmolVLA re-plan 5) analysis: rebuild results/replan/summary.md + S*.csv from all FINISHED
# campaign-5 episodes (records in episodes.jsonl) and the complete re-plan-10 replicates (results/rep/ tables, built by
# scripts/rep_pipeline.sh). Re-runnable any time, also while campaign 5 is running (reads only finished episodes; never
# touches the workers). Incremental per-episode cache in results/replan/cache/.
#   bash scripts/replan_pipeline.sh [--n-boot 2000] [--workers 3]
# CPU only (CUDA_VISIBLE_DEVICES=""), OMP_NUM_THREADS=1, nice -n 5. Log: logs/replan/replan_pipeline_<ts>.log.
# A lock (results/replan/.replan_pipeline.lock) prevents two concurrent runs.
# Code-path test (not a result; writes elsewhere): REPLAN_C5=<dir> REPLAN_OUT=<scratch dir> REPLAN_R=10 REPLAN_SEEDS=2,3 REPLAN_TEST=1
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
OUTDIR=${REPLAN_OUT:-$RUN/results/replan}
mkdir -p logs/replan "$OUTDIR"
LOG=logs/replan/replan_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>"$OUTDIR/.replan_pipeline.lock"
flock -n 9 || { echo "another replan_pipeline run holds $OUTDIR/.replan_pipeline.lock" >&2; exit 1; }
for f in results/rep/episodes.csv results/rep/calls.npz results/rep/labels_c2.jsonl results/rep/A1_icc.csv \
         results/rep/A4_matched_pairs.csv results/rep_pi0/campaign_P3_level_table.csv; do
  [ -e "$f" ] || { echo "missing $f: run scripts/rep_pipeline.sh (and rep_pi0_pipeline.sh) first" >&2; exit 1; }
done
{
  echo "[$(date '+%F %T')] replan_pipeline start (out $OUTDIR)"
  ( source "$RUN/env.sh" >/dev/null
    /usr/bin/time -f "replan_analysis wall %e s, max RSS %M kB" nice -n 5 python scripts/replan_analysis.py "$@" )
  echo "[$(date '+%F %T')] replan_pipeline done"
} 2>&1 | tee "$LOG"
