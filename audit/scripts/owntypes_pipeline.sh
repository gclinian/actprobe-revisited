#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-Ft] F-types: rebuild everything from the current state of the rollout campaign (incremental, re-runnable).
#   bash scripts/owntypes_pipeline.sh          (<= 3 CPU processes, OMP_NUM_THREADS=1; one EGL renderer for the
#                                               contact sheets on GPU $MUJOCO_EGL_DEVICE_ID, default 1)
# Steps (env):
#   1 dataset_v1 shards                     scripts/own_build_dataset.py            (rollout env)
#   2 replay_v3 / timeline_v3 / labels_v3   scripts/own_label_failures.py --version 3 (rollout env)
#     + labels_v2 (frozen v2 rules) on the same episodes, for the v2 -> v3 confusion table
#   3 contact sheets: v3 audit sample (4 per suite x v3 type, all fixture_collision, 6 random other) ->
#     contact_sheets_v3/; episodes whose type changed v2 -> v3 (2 per transition) -> contact_sheets_v3_moved/
#                                           scripts/owntypes_contact_sheets.py --version 3 --stratified | --moved
#     (the per suite x type audit sheets of labels_v2 in contact_sheets_v2/ are frozen from the interim run;
#      re-make them with: python scripts/owntypes_contact_sheets.py --version 2 --per 2 --max 40)
#   4 detectors (T3)                        scripts/owntypes_features.py            (analysis env)
#   5 label checks (T1)                     scripts/owntypes_labelchecks.py         (analysis env)
#   6 T2, T4-T7 tables / csv / figures      scripts/owntypes_analysis.py            (analysis env)
# Outputs: results/own/labels_v3.* (+ labels_v2.*), results/own/contact_sheets_v3/, results/own/types_v2/, results/own/failure_types*.
# Log: logs/own/owntypes_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MUJOCO_EGL_DEVICE_ID=${MUJOCO_EGL_DEVICE_ID:-1}
mkdir -p logs/own results/own
LOG=logs/own/owntypes_$(date +%Y%m%d-%H%M%S).log
exec 9>results/own/.owntypes.lock
flock -n 9 || { echo "another owntypes_pipeline run holds results/own/.owntypes.lock" >&2; exit 1; }
FILTER='robosuite WARNING|private macro|setup_macros'
{
  echo "[$(date '+%F %T')] owntypes_pipeline start"
  bash src/aprollout/status.sh campaign1 2>/dev/null | head -3 || true
  ( source "$RUN/env_rollout.sh" >/dev/null
    nice -n 5 python scripts/own_build_dataset.py --workers 3
    nice -n 5 python scripts/own_label_failures.py --workers 3 --version 3
    nice -n 5 python scripts/own_label_failures.py --workers 3 --version 2
    nice -n 5 python scripts/owntypes_contact_sheets.py --version 3 --moved --per 2 --max 40
    nice -n 5 python scripts/owntypes_contact_sheets.py --version 3 --stratified --per 4 --n_other 6 --max 400 )
  ( source "$RUN/env.sh" >/dev/null
    export PYTHONPATH="$RUN/src"
    nice -n 5 python scripts/owntypes_features.py --workers 3
    nice -n 5 python scripts/owntypes_labelchecks.py
    nice -n 5 python scripts/owntypes_analysis.py
    nice -n 5 python scripts/owntypes_twins.py )
  echo "[$(date '+%F %T')] owntypes_pipeline done"
} 2>&1 | grep --line-buffered -v -E "$FILTER" | tee "$LOG"
