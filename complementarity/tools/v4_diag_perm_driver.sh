#!/usr/bin/env bash
# V4 diagnostics, track B (post hoc, exploratory): run the label-permutation replicates FIRST..LAST one after another
# (docs/plan/PLAN_1223_V4_DIAG.md sections 4.1-4.3). Run it on the server, inside the mirror, in tmux.
#
#   export CUDA_VISIBLE_DEVICES=<i>     # the GPU picked by tools/gpu_status.sh (never an excluded one)
#   bash complementarity/tools/v4_diag_perm_driver.sh FIRST LAST "YYYY-MM-DD HH:MM"   # deadline, Taipei time
#
# A replicate is complete when its 240 npz files exist (v4_diag_perm_run.py status); the next one starts only then.
# No new replicate starts after the deadline or when a STOP file exists ($COMP_WORK/v4/diag/perm/STOP or
# $COMP_WORK/STOP; a STOP file also ends the running replicate after the current model of every worker).
# At the end $COMP_WORK/v4/diag/perm/DONE lists the complete replicates and the reason the driver ended.
# This driver only trains; it never evaluates test pairs.
set -u
FIRST=${1:?FIRST replicate}
LAST=${2:?LAST replicate}
DEADLINE=${3:?deadline, e.g. "2026-12-21 08:00" (Taipei time)}
: "${CUDA_VISIBLE_DEVICES:?set CUDA_VISIBLE_DEVICES to the GPU picked by tools/gpu_status.sh}"
REPO=$(cd "$(dirname "$0")/.." && pwd)            # complementarity/
cd "$REPO/.."
# shellcheck disable=SC1091
source complementarity/env.sh >/dev/null
ROOT=${V4_DIAG_PERM_ROOT:-$COMP_WORK/v4/diag/perm}   # override only for tests of the driver
mkdir -p "$ROOT" "$COMP_WORK/logs"
LOG=$COMP_WORK/logs/v4_diag_perm_driver_$(TZ=Asia/Taipei date '+%Y%m%d_%H%M%S').log
DL=$(TZ=Asia/Taipei date -d "$DEADLINE" '+%s') || { echo "bad deadline: $DEADLINE" >&2; exit 2; }
PY=${V4_DIAG_PERM_SCRIPT:-complementarity/scripts/v4_diag_perm_run.py}
P="nice -n 10 $COMP_PY -B $PY --root $ROOT"
ts() { TZ=Asia/Taipei date '+%Y-%m-%d %H:%M:%S'; }
say() { echo "[$(ts) Taipei] $*" | tee -a "$LOG"; }
complete() { $P status --rep "$1" 2>>"$LOG" | grep -q ' complete$'; }
stopfile() { [ -e "$ROOT/STOP" ] || [ -e "$COMP_WORK/STOP" ]; }

say "driver start: replicates $FIRST..$LAST, deadline $DEADLINE (Taipei), CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES, commit $(git rev-parse HEAD)"
reason="all replicates $FIRST..$LAST complete"
for r in $(seq "$FIRST" "$LAST"); do
  if complete "$r"; then say "r$r already complete"; continue; fi
  if stopfile; then reason="STOP file found before replicate $r"; break; fi
  if [ "$(date '+%s')" -ge "$DL" ]; then reason="deadline $DEADLINE (Taipei) reached before replicate $r"; break; fi
  say "r$r start"
  $P train --rep "$r" --workers 4 >>"$LOG" 2>&1
  rc=$?
  if complete "$r"; then
    say "r$r complete (rc $rc)"
  else
    if stopfile; then reason="STOP file found during replicate $r (incomplete)"; else reason="replicate $r incomplete after the run (rc $rc)"; fi
    say "$reason"
    break
  fi
done
done_list=()
for r in $(seq "$FIRST" "$LAST"); do complete "$r" && done_list+=("$r"); done
{
  echo "ended: $(ts) (Taipei)"
  echo "range: $FIRST..$LAST"
  echo "deadline: $DEADLINE (Taipei)"
  echo "complete: ${done_list[*]:-}"
  echo "n_complete: ${#done_list[@]}"
  echo "reason: $reason"
  echo "log: logs/$(basename "$LOG")"
  echo "commit: $(git rev-parse HEAD)"
} > "$ROOT/DONE"
say "DONE written: ${#done_list[@]} complete; $reason"
