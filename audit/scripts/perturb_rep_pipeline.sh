#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Campaign 8 (replicates of the 3 mm displaced scenes) analysis: rebuild results/perturb_rep/summary.md + D*.csv
# from campaign 4's 3 mm episodes, all FINISHED campaign-8 episodes (last record per key) and the complete original
# replicates (results/rep/). Re-runnable any time, also while campaign 8 runs (or before it exists: then only the
# campaign-4 parts are computable). CPU only (CUDA_VISIBLE_DEVICES=""), OMP_NUM_THREADS=1, nice -n 5.
#   bash scripts/perturb_rep_pipeline.sh [--n-boot 2000]
# Log: logs/perturb_rep/perturb_rep_pipeline_<ts>.log. Lock: <out>/.perturb_rep_pipeline.lock.
# Code-path test (not a result; writes elsewhere): PREP_C8=<dir> PREP_OUT=<scratch dir> PREP_TEST=1
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
OUTDIR=${PREP_OUT:-$RUN/results/perturb_rep}
mkdir -p logs/perturb_rep "$OUTDIR"
LOG=logs/perturb_rep/perturb_rep_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>"$OUTDIR/.perturb_rep_pipeline.lock"
flock -n 9 || { echo "another perturb_rep_pipeline run holds $OUTDIR/.perturb_rep_pipeline.lock" >&2; exit 1; }
for f in results/rep/episodes.csv results/rep/calls.npz results/rep/A1_icc.csv results/perturb/S3_different_noise.csv \
         results/perturb/S4_replicate_reference.csv data/smolvla_nominal/campaign4/episodes.jsonl; do
  [ -e "$f" ] || { echo "missing $f" >&2; exit 1; }
done
{
  echo "[$(date '+%F %T')] perturb_rep_pipeline start (campaign 8 ${PREP_C8:-data/smolvla_nominal/campaign8}, out $OUTDIR)"
  ( source "$RUN/env.sh" >/dev/null
    /usr/bin/time -f "perturb_rep_analysis wall %e s, max RSS %M kB" nice -n 5 python scripts/perturb_rep_analysis.py "$@" )
  echo "[$(date '+%F %T')] perturb_rep_pipeline done"
} 2>&1 | tee "$LOG"
