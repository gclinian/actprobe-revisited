#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-D0] Part 3 chain: for each variant (in priority order): smoke (2 eps, scratch) -> automatic check -> batch (100 eps).
# Stops the chain if a smoke check fails or if the file scratch/pi0_diag/CHAIN_STOP exists. Run in tmux ap-pi0diag-chain.
# Usage: scripts/pi0_diag_chain.sh replan50 replan10 fp32 single
R=${ACTPROBE_AUDIT_ROOT}
L=$R/logs/pi0_diag
source $R/env_rollout.sh
cd $R
for V in "$@"; do
  [ -e $R/scratch/pi0_diag/CHAIN_STOP ] && { echo "[$(date '+%F %T')] CHAIN_STOP -> stop before $V"; break; }
  echo "[$(date '+%F %T')] chain: smoke $V"
  bash $R/scripts/pi0_diag_run.sh smoke $V > $L/smoke_$V.log 2>&1
  if ! python -B $R/scripts/pi0_diag_smoke_check.py $V >> $L/smoke_$V.log 2>&1; then
    echo "[$(date '+%F %T')] chain: smoke check FAILED for $V -> chain stopped"; tail -5 $L/smoke_$V.log; exit 1
  fi
  tail -3 $L/smoke_$V.log
  [ -e $R/scratch/pi0_diag/CHAIN_STOP ] && { echo "[$(date '+%F %T')] CHAIN_STOP -> stop before batch $V"; break; }
  echo "[$(date '+%F %T')] chain: batch $V"
  bash $R/scripts/pi0_diag_run.sh batch $V > $L/batch_$V.log 2>&1
  echo "[$(date '+%F %T')] chain: batch $V done: $(wc -l < $R/data/pi0_nominal/_diag_$V/episodes.jsonl) records"
done
echo "[$(date '+%F %T')] chain finished"
