#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-A] Replicate analysis for pi0 on LIBERO-10 + SmolVLA / pi0 cross-policy comparison -> results/rep_pi0/.
# Runs on whatever pi0 episodes are finished (campaign 3 = main group; validation batch + re-runs = separate flagged
# group, never pooled). Incremental caches; safe to re-run any time.
#   bash scripts/rep_pi0_pipeline.sh [--with-smolvla] [--n-boot 2000]
#     --with-smolvla   first rebuild the SmolVLA side (bash scripts/rep_pipeline.sh -> results/rep/); otherwise the
#                      current results/rep/ snapshot is used (its build time is printed in the summary)
# CPU only (CUDA_VISIBLE_DEVICES=""), <= 4 processes, OMP_NUM_THREADS=1, nice -n 5.
# Steps:
#   1 scripts/rep_pi0_dataset.py   (analysis env)  episode table + per-call scores (replan 5); checks
#   2 scripts/rep_pi0_labels.py    (rollout env, MuJoCo replay, no rendering)  unchanged v3 labels; call-rate check
#   3 scripts/rep_pi0_analysis.py  (analysis env)  P1 (A1, A2, A4, A5 for pi0), P2 cross-policy, P3 level table
# Log: logs/rep/rep_pi0_pipeline_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
WITH_SMOLVLA=0
ARGS=()
for a in "$@"; do
  if [ "$a" = "--with-smolvla" ]; then WITH_SMOLVLA=1; else ARGS+=("$a"); fi
done
if [ "$WITH_SMOLVLA" = 1 ]; then bash scripts/rep_pipeline.sh ${ARGS[@]+"${ARGS[@]}"}; fi
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mkdir -p logs/rep results/rep_pi0
LOG=logs/rep/rep_pi0_pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>results/rep_pi0/.rep_pi0_pipeline.lock
flock -n 9 || { echo "another rep_pi0_pipeline run holds results/rep_pi0/.rep_pi0_pipeline.lock" >&2; exit 1; }
FILTER='robosuite WARNING|private macro|setup_macros'
HOME_LIBERO_BEFORE=$([ -e "$HOME/.libero" ] && echo yes || echo no)
{
  echo "[$(date '+%F %T')] rep_pi0_pipeline start"
  ( source "$RUN/env.sh" >/dev/null
    nice -n 5 python scripts/rep_pi0_dataset.py --workers 4 )
  ( source "$RUN/env_rollout.sh" >/dev/null
    export CUDA_VISIBLE_DEVICES=""
    nice -n 5 python scripts/rep_pi0_labels.py --workers 4 )
  ( source "$RUN/env.sh" >/dev/null
    nice -n 5 python scripts/rep_pi0_analysis.py ${ARGS[@]+"${ARGS[@]}"} )
  if [ "$HOME_LIBERO_BEFORE" = no ] && [ -e "$HOME/.libero" ]; then
    echo "WARNING: $HOME/.libero appeared during the run (remove it and journal it)"
  fi
  echo "[$(date '+%F %T')] rep_pi0_pipeline done"
} 2>&1 | grep --line-buffered -v -E "$FILTER" | tee "$LOG"
