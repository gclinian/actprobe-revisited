#!/usr/bin/env bash
# [exp-an] Run the remaining protocol stages one after another (<= 12 worker processes at any time), then the summary.
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
PY=$WM_RUN/env_ap/bin/python
t0=$(date +%s)
for job in "smolvla_lw A" "pi0_released B" "smolvla_lw B"; do
  set -- $job
  echo "=== $1 protocol $2 start $(date '+%F %T %Z')"
  s=$(date +%s)
  $PY -W ignore scripts/wm_an_run.py "$1" --protocol "$2" --workers 12 > "$WM_LOGS/an_${1}_${2}.log" 2>&1
  echo "=== $1 protocol $2 exit $? wall $(( $(date +%s)-s )) s"
done
$PY -W ignore scripts/wm_an_summary.py pi0_released smolvla_lw > "$WM_LOGS/an_summary.log" 2>&1
echo "=== summary exit $? ; chain wall $(( $(date +%s)-t0 )) s"
echo CHAIN_DONE
