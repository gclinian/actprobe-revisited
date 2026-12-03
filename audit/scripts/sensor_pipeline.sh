#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Campaign 7 (SmolVLA, Gaussian image noise sd 2) analysis: rebuild results/sensor/summary.md + N*.csv from all
# FINISHED campaign-7 episodes (last record per key in episodes.jsonl) and the complete clean replicates (results/rep/,
# built by scripts/rep_pipeline.sh). Re-runnable any time, also while campaign 7 runs (reads only finished episodes;
# never touches the workers). Incremental per-episode cache in results/sensor/cache/.
#   bash scripts/sensor_pipeline.sh [--n-boot 2000] [--workers 3]
# CPU only (CUDA_VISIBLE_DEVICES=""), OMP_NUM_THREADS=1, nice -n 5. Log: logs/sensor/sensor_pipeline_<ts>.log.
# Code-path test (not a result; writes elsewhere): SENSOR_C7=<dir> SENSOR_OUT=<scratch dir> SENSOR_SEEDS=2,3 SENSOR_TEST=1
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
OUTDIR=${SENSOR_OUT:-$RUN/results/sensor}
mkdir -p logs/sensor "$OUTDIR"
LOG=logs/sensor/sensor_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>"$OUTDIR/.sensor_pipeline.lock"
flock -n 9 || { echo "another sensor_pipeline run holds $OUTDIR/.sensor_pipeline.lock" >&2; exit 1; }
C7DIR=${SENSOR_C7:-$RUN/data/smolvla_nominal/campaign7}
[ -e "$C7DIR/meta.json" ] || { echo "no campaign at $C7DIR (meta.json missing)" >&2; exit 1; }
for f in results/rep/episodes.csv results/rep/calls.npz results/rep/A1_icc.csv results/rep/A4_matched_pairs.csv \
         results/rep_pi0/campaign_P3_level_table.csv results/perturb/S1_rerun_floor.csv results/perturb/S2_same_noise.csv; do
  [ -e "$f" ] || { echo "missing $f" >&2; exit 1; }
done
{
  echo "[$(date '+%F %T')] sensor_pipeline start (campaign $C7DIR, out $OUTDIR)"
  ( source "$RUN/env.sh" >/dev/null
    /usr/bin/time -f "sensor_analysis wall %e s, max RSS %M kB" nice -n 5 python scripts/sensor_analysis.py "$@" )
  echo "[$(date '+%F %T')] sensor_pipeline done"
} 2>&1 | tee "$LOG"
