#!/usr/bin/env bash
# Training-length and data-amount supplement (exploratory): formal training driver (docs/plan/PLAN_GF_LEARNING.md
# section 6, step 5). Start it on the chosen server, inside tmux, from the mirror checkout:
#
#   bash complementarity/tools/gf_learning_driver.sh <run> <gpu_index> <workers> [K1,K2,K3,K4]
#
# <gpu_index> = the index printed by tools/gpu_status.sh (PCI bus order; never an excluded GPU).
# Steps (each logged with Taipei time stamps under $COMP_WORK/gated_fusion/<run>/logs/):
#   1. gf_learning.py --precheck (CPU)
#   2. for each batch in the given order: --batch <B> --resume --workers <workers>; then --status; DONE_<B> (counts,
#      times, commit) is written only if every fit of that batch is complete and the batch is uniform (one GPU
#      model, one code_sha, one runner_sha, one torch version: "BATCH <B> complete=n expected=n uniform=yes") AND
#      every complete fit of the run so far (all batches) is uniform in the same sense ("STATUS ... uniform=yes"), so
#      two batches run on different GPU models cannot both get a DONE file.
# A failed step stops the driver with a line "FAILED step ..." in the log; later batches are not started then.
# A STOP file in the run directory ends every worker after its current fit (the step then fails).
# This driver only trains; it never evaluates test episodes.
set -u
RUN=${1:?run name (gf_learning_v1)}
GPU=${2:?GPU index from tools/gpu_status.sh}
WORKERS=${3:?number of workers}
BATCHES=${4:-K1,K2,K3,K4}
[ "$RUN" = gf_learning_smoke ] && { echo "the smoke run is started with gf_learning.py --smoke" >&2; exit 2; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
cd "$REPO" || exit 2
# shellcheck disable=SC1091
source complementarity/env.sh >/dev/null
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=$GPU
ROOT=$COMP_WORK/gated_fusion/$RUN
mkdir -p "$ROOT/logs"
LOG=$ROOT/logs/driver_$(TZ=Asia/Taipei date '+%Y%m%d_%H%M%S').log
P=(nice -n 10 "$COMP_PY" -B complementarity/scripts/gf_learning.py --run "$RUN")
ts() { TZ=Asia/Taipei date '+%Y-%m-%d %H:%M:%S'; }
say() { echo "[$(ts) Taipei] $*" | tee -a "$LOG"; }
step() {
  local name=$1; shift
  say "step $name: start"
  "$@" >>"$LOG" 2>&1
  local rc=$?
  if [ $rc -ne 0 ]; then
    if [ -e "$ROOT/STOP" ]; then say "FAILED step $name (rc $rc; STOP file present)"; else say "FAILED step $name (rc $rc)"; fi
    say "driver stopped"
    exit 1
  fi
  say "step $name: done"
}
say "driver start: run $RUN, CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES, workers $WORKERS, batches $BATCHES, commit $(git rev-parse HEAD)"
step precheck env CUDA_VISIBLE_DEVICES= "${P[@]}" --precheck
IFS=, read -r -a BL <<< "$BATCHES"
for B in "${BL[@]}"; do
  case "$B" in K1|K2|K3|K4) ;; *) say "FAILED: unknown batch $B"; exit 1;; esac
  BSTART=$(ts)
  step "train_$B" "${P[@]}" --batch "$B" --resume --workers "$WORKERS"
  STATUS_OUT=$(env CUDA_VISIBLE_DEVICES= "${P[@]}" --status 2>>"$LOG")
  echo "$STATUS_OUT" >>"$LOG"
  line=$(echo "$STATUS_OUT" | grep "^BATCH $B ")
  n_ok=$(echo "$line" | sed -n 's/.*complete=\([0-9]*\).*/\1/p')
  n_exp=$(echo "$line" | sed -n 's/.*expected=\([0-9]*\).*/\1/p')
  uni=$(echo "$line" | sed -n 's/.*uniform=\([a-z]*\).*/\1/p')
  uni_run=$(echo "$STATUS_OUT" | grep "^STATUS " | sed -n 's/.*uniform=\([a-z]*\).*/\1/p')
  say "status $B: complete ${n_ok:-?} of ${n_exp:-?}; uniform ${uni:-?}; uniform over all batches ${uni_run:-?}"
  if [ -n "$n_ok" ] && [ "$n_ok" = "$n_exp" ] && [ "$n_exp" -gt 0 ] && [ "$uni" = yes ] && [ "$uni_run" = yes ]; then
    {
      echo "run: $RUN"
      echo "batch: $B"
      echo "started: $BSTART (Taipei)"
      echo "ended: $(ts) (Taipei)"
      echo "complete: $n_ok"
      echo "expected: $n_exp"
      echo "uniform: $uni"
      echo "uniform_all_batches: $uni_run"
      echo "workers: $WORKERS"
      echo "commit: $(git rev-parse HEAD)"
      echo "log: logs/$(basename "$LOG")"
      echo "$STATUS_OUT" | sed -n "/^-- batch $B\$/,/^BATCH $B /p"
    } > "$ROOT/.DONE_$B.tmp" && mv "$ROOT/.DONE_$B.tmp" "$ROOT/DONE_$B"
    say "DONE_$B written: $n_ok of $n_exp fits complete"
  else
    say "FAILED step status_$B: ${n_ok:-?} of ${n_exp:-?} fits complete, uniform ${uni:-?}, uniform over all batches ${uni_run:-?}; DONE_$B not written"
    exit 1
  fi
done
say "driver end: batches $BATCHES complete"
