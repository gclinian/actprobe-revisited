#!/usr/bin/env bash
# Retrain the two LIBERO Table-1 settings with the official recipe (CPU). Run from anywhere.
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
echo "start $(date '+%F %T %Z')"; t0=$(date +%s)
ACTPROBE_PYTHON=$WM_RUN/env_ap/bin/python bash scripts/run_table1.sh --mode train \
  --benchmarks pi0_libero openvla_libero --output results/ap_table1/train_libero
echo "end $(date '+%F %T %Z') wall $(( $(date +%s)-t0 )) s"
echo TRAIN_DONE
