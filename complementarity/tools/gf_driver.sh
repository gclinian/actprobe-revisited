#!/usr/bin/env bash
# Gated fusion supplement (exploratory): formal training driver (docs/plan/PLAN_GATED_FUSION.md section 5, step 5).
# Start it on the chosen server, inside tmux, from the mirror checkout:
#
#   bash complementarity/tools/gf_driver.sh <run> <gpu_index> <workers>      # e.g. gf25_v1 <i> 3
#
# <gpu_index> = the index printed by tools/gpu_status.sh (PCI bus order; never an excluded GPU).
# Steps (each logged with Taipei time stamps under $COMP_WORK/gated_fusion/<run>/logs/):
#   1. gf_run.py --precheck (CPU)            2. --labels true --resume          3. --labels perm,bern --resume
#   4. --status; DONE (counts, times, commit) is written only if every fit of the run (540) is complete and the
#      complete fits share one GPU model, one code_sha (gf.py) and one runner_sha (gf_run.py) ("uniform=yes").
# A failed step stops the driver with a line "FAILED step ..." in the log; DONE is not written then.
# A STOP file in the run directory ends every worker after its current fit (the step then fails).
# This driver only trains; it never evaluates test episodes.
set -u
RUN=${1:?run name (gf25_v1)}
GPU=${2:?GPU index from tools/gpu_status.sh}
WORKERS=${3:?number of workers}
[ "$RUN" = smoke ] && { echo "the smoke run is started with gf_run.py --smoke, not with this driver" >&2; exit 2; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
cd "$REPO" || exit 2
# shellcheck disable=SC1091
source complementarity/env.sh >/dev/null
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=$GPU
ROOT=$COMP_WORK/gated_fusion/$RUN
mkdir -p "$ROOT/logs"
LOG=$ROOT/logs/driver_$(TZ=Asia/Taipei date '+%Y%m%d_%H%M%S').log
P=(nice -n 10 "$COMP_PY" -B complementarity/scripts/gf_run.py --run "$RUN")
ts() { TZ=Asia/Taipei date '+%Y-%m-%d %H:%M:%S'; }
say() { echo "[$(ts) Taipei] $*" | tee -a "$LOG"; }
step() {
  local name=$1; shift
  say "step $name: start"
  "$@" >>"$LOG" 2>&1
  local rc=$?
  if [ $rc -ne 0 ]; then
    if [ -e "$ROOT/STOP" ]; then say "FAILED step $name (rc $rc; STOP file present)"; else say "FAILED step $name (rc $rc)"; fi
    say "driver stopped; DONE not written"
    exit 1
  fi
  say "step $name: done"
}
START=$(ts)
say "driver start: run $RUN, CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES, workers $WORKERS, commit $(git rev-parse HEAD)"
step precheck env CUDA_VISIBLE_DEVICES= "${P[@]}" --precheck
step train_true "${P[@]}" --labels true --resume --workers "$WORKERS"
step train_perm_bern "${P[@]}" --labels perm,bern --resume --workers "$WORKERS"
STATUS_OUT=$("${P[@]}" --status 2>>"$LOG")
echo "$STATUS_OUT" >>"$LOG"
line=$(echo "$STATUS_OUT" | grep '^STATUS ')
n_ok=$(echo "$line" | sed -n 's/.*complete=\([0-9]*\).*/\1/p')
n_exp=$(echo "$line" | sed -n 's/.*expected=\([0-9]*\).*/\1/p')
uni=$(echo "$line" | sed -n 's/.*uniform=\([a-z]*\).*/\1/p')
say "status: complete ${n_ok:-?} of ${n_exp:-?}; uniform ${uni:-?}"
if [ -n "$n_ok" ] && [ "$n_ok" = "$n_exp" ] && [ "$n_exp" = 540 ] && [ "$uni" = yes ]; then
  {
    echo "run: $RUN"
    echo "started: $START (Taipei)"
    echo "ended: $(ts) (Taipei)"
    echo "complete: $n_ok"
    echo "expected: $n_exp"
    echo "uniform: $uni"
    echo "commit: $(git rev-parse HEAD)"
    echo "log: logs/$(basename "$LOG")"
    echo "$STATUS_OUT"
  } > "$ROOT/.DONE.tmp" && mv "$ROOT/.DONE.tmp" "$ROOT/DONE"
  say "DONE written: $n_ok of $n_exp fits complete"
else
  say "FAILED step status: ${n_ok:-?} of ${n_exp:-?} fits complete, uniform ${uni:-?}; DONE not written"
  exit 1
fi
