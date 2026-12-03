#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-Fa] Wait until the rollout campaign is complete (status.sh shows 4000/4000 finished, or tmux session
# ap-roll-campaign1 no longer exists), then run the full F-audit pipeline once (scripts/ownaudit_pipeline.sh).
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
LOG=logs/own_audit/wait_and_run.log
echo "[$(date '+%F %T')] waiting for campaign1 to complete" >> "$LOG"
while true; do
  if bash src/aprollout/status.sh campaign1 2>/dev/null | grep -q "episodes finished 4000/4000"; then
    echo "[$(date '+%F %T')] campaign complete (4000/4000)" >> "$LOG"; break
  fi
  if ! tmux has-session -t ap-roll-campaign1 2>/dev/null; then
    echo "[$(date '+%F %T')] tmux ap-roll-campaign1 gone: $(bash src/aprollout/status.sh campaign1 2>/dev/null | grep 'episodes finished')" >> "$LOG"; break
  fi
  sleep 120
done
sleep 60   # let the last episodes.jsonl record / npz be written
for try in 1 2 3; do
  bash scripts/ownaudit_pipeline.sh && break
  echo "[$(date '+%F %T')] pipeline exited non-zero (try $try; lock held or error); retry in 5 min" >> "$LOG"
  sleep 300
done
echo "[$(date '+%F %T')] pipeline finished" >> "$LOG"
