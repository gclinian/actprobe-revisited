#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-Ft] wait until the rollout campaign is complete (4000/4000 finished) or its tmux session is gone, then run
# the full F-types pipeline once.   tmux new -d -s ap-own-types-wait "bash scripts/owntypes_wait_and_run.sh"
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
LOG=logs/own/owntypes_wait_$(date +%Y%m%d-%H%M%S).log
{
  echo "[$(date '+%F %T')] waiting for campaign1"
  while true; do
    line=$(bash src/aprollout/status.sh campaign1 2>/dev/null | grep -m1 "episodes finished")
    if echo "$line" | grep -q "finished 4000/4000"; then echo "[$(date '+%F %T')] complete: $line"; break; fi
    if ! tmux has-session -t ap-roll-campaign1 2>/dev/null; then echo "[$(date '+%F %T')] campaign session gone: $line"; break; fi
    sleep 120
  done
  sleep 30
  bash scripts/owntypes_pipeline.sh > /dev/null 2>&1; echo "[$(date '+%F %T')] pipeline exit $?"
  bash src/aprollout/status.sh campaign1 2>/dev/null | head -8
} > "$LOG" 2>&1
