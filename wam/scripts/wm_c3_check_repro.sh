#!/bin/bash
# [exp-c3] scene/seed reproducibility + memory + speed check (wm/check_repro.py) through the GPU gate.
# usage: scripts/wm_c3_check_repro.sh NEED_MIB OUT_JSON [extra args]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=$1; OUT=$2; shift 2
export HF_HUB_OFFLINE=1
cd $WM_REPO
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" $WM_RUN/env_lerobot/bin/python -m wm.check_repro \
  --policy_path lerobot/Cosmos3-Edge-Policy-LIBERO_10 --out "$OUT" "$@"
