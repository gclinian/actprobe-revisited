#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] Replicate analysis for pi0.5 on LIBERO-10 + SmolVLA / pi0 / pi0.5 cross-policy comparisons -> results/rep_pi05/.
# Parameterised copy of scripts/rep_pi0_pipeline.sh (unchanged). Runs on whatever pi0.5 episodes are finished
# (campaign 6 = main group; validation batch = separate flagged group, never pooled). Incremental caches; safe to
# re-run any time. Reads results/rep/ (SmolVLA) and results/rep_pi0/ (pi0) as they are, never writes there.
#   bash scripts/rep_pi05_pipeline.sh [--n-boot 2000] [--groups campaign[,validation]]
# CPU only (CUDA_VISIBLE_DEVICES=""), <= 3 processes, OMP_NUM_THREADS=1, nice -n 15.
# Steps:
#   1 scripts/rep_pi05_dataset.py   (analysis env)  episode table + per-call scores (replan 5); checks
#   2 scripts/rep_pi05_labels.py    (rollout env, MuJoCo replay, no rendering)  unchanged v3 labels (one retry: the
#                                   first run of a new task can hit the known per-task static-file rename race)
#   3 scripts/rep_pi05_analysis.py  (analysis env)  F, A1, A2, A4, A5, P2 (vs SmolVLA), P3, P4 (vs pi0)
# Log: logs/rep/rep_pi05_pipeline_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
# [exp-P5] 2026-11-19 (campaign 9): main group = campaign 6 (seeds 0-2) + campaign 9 (seeds 3-5) by default ->
# results/rep_pi05 (adds sections G forward gate and D scene decomposition, writes results/rep_decomp/decomp_pi05*.csv).
#   --seeds 0,1,2   three-seed LEGACY build (campaign 6 only, same sections as the build of 2026-11-19 15:24) ->
#                   results/rep_pi05_s012 (unless --out is given)
#   --out DIR       output directory (relative to the run dir), e.g. scratch/... for a check
#   --campaign NAME [exp-G0P] main group = data/pi05_nominal/NAME alone (e.g. campaign6_valid, the merged GPU-1 valid
#                   set); requires --out outside results/rep_pi05*:
#                   bash scripts/rep_pi05_pipeline.sh --campaign campaign6_valid --seeds 0,1,2 --out results/gpu0_rerun/rep_pi05_valid
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
ARGS=(); SEEDS=""; OUTD=""; CAMPAIGN=""
while [ $# -gt 0 ]; do
  case "$1" in
    --seeds) SEEDS="$2"; shift 2 ;;
    --out) OUTD="$2"; shift 2 ;;
    --campaign) CAMPAIGN="$2"; shift 2 ;;
    *) ARGS+=("$1"); shift ;;
  esac
done
if [ -z "$OUTD" ]; then
  if [ -z "$SEEDS" ]; then OUTD=results/rep_pi05
  elif [ "$SEEDS" = "0,1,2" ]; then OUTD=results/rep_pi05_s012
  else OUTD=results/rep_pi05_s$(echo $SEEDS | tr -d ,); fi
fi
if [ -n "$CAMPAIGN" ]; then   # [exp-G0P] never write a --campaign build into the original result directories
  case "$OUTD" in results/rep_pi05|results/rep_pi05/|results/rep_pi05_s012|results/rep_pi05_s012/) echo "refusing: --campaign $CAMPAIGN needs --out outside results/rep_pi05*" >&2; exit 2 ;; esac
fi
export REP_PI05_OUT=$RUN/$OUTD REP_PI05_SEEDS=$SEEDS REP_PI05_CAMPAIGN=$CAMPAIGN
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mkdir -p logs/rep $OUTD
LOG=logs/rep/rep_pi05_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>$OUTD/.rep_pi05_pipeline.lock
flock -n 9 || { echo "another rep_pi05_pipeline run holds $OUTD/.rep_pi05_pipeline.lock" >&2; exit 1; }
FILTER='robosuite WARNING|private macro|setup_macros'
HOME_LIBERO_BEFORE=$([ -e "$HOME/.libero" ] && echo yes || echo no)
{
  echo "[$(date '+%F %T')] rep_pi05_pipeline start (out $OUTD, seeds '${SEEDS:-all}', campaign '${CAMPAIGN:-default}')"
  ( source "$RUN/env.sh" >/dev/null
    nice -n 15 python scripts/rep_pi05_dataset.py --workers 3 )
  ( source "$RUN/env_rollout.sh" >/dev/null
    export CUDA_VISIBLE_DEVICES=""
    nice -n 15 python scripts/rep_pi05_labels.py --workers 3 || {
      echo "[$(date '+%F %T')] label step failed once -> retry (incremental)"; nice -n 15 python scripts/rep_pi05_labels.py --workers 3; } )
  ( source "$RUN/env.sh" >/dev/null
    nice -n 15 python scripts/rep_pi05_analysis.py ${ARGS[@]+"${ARGS[@]}"} )
  if [ "$HOME_LIBERO_BEFORE" = no ] && [ -e "$HOME/.libero" ]; then
    echo "WARNING: $HOME/.libero appeared during the run (remove it and journal it)"
  fi
  echo "[$(date '+%F %T')] rep_pi05_pipeline done"
} 2>&1 | grep --line-buffered -v -E "$FILTER" | tee "$LOG"
