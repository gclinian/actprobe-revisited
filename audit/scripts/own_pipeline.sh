#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-F] Rebuild everything in results/own/ from the current state of the rollout campaign, incrementally.
#   bash scripts/own_pipeline.sh            (safe to re-run while the campaign is writing; <= 3 CPU processes,
#                                             one EGL renderer for the contact sheets, no GPU compute)
# Steps: F1 dataset -> F2 replay/timelines/labels -> F3 contact sheets -> F4 descriptives.
# Log: logs/own/pipeline_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source "$RUN/env_rollout.sh" >/dev/null
export MUJOCO_EGL_DEVICE_ID=${MUJOCO_EGL_DEVICE_ID:-1}
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs/own results/own
LOG=logs/own/pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>results/own/.pipeline.lock
flock -n 9 || { echo "another own_pipeline run holds results/own/.pipeline.lock" >&2; exit 1; }
{
  echo "[$(date '+%F %T')] own_pipeline start (EGL device $MUJOCO_EGL_DEVICE_ID)"
  nice -n 5 python scripts/own_build_dataset.py --workers 3
  nice -n 5 python scripts/own_label_failures.py --workers 3
  nice -n 5 python scripts/own_contact_sheets.py --per_type 3
  nice -n 5 python scripts/own_descriptives.py
  echo "[$(date '+%F %T')] own_pipeline done"
} 2>&1 | grep -v -E "robosuite WARNING|private macro|setup_macros" | tee "$LOG"
