#!/bin/bash
# [exp-lw] Run the Light-WAM rollout harness (wm_lw/rollout_lightwam.py) through the GPU queue gate.
# usage: scripts/wm_lw_run.sh NEED_MIB OUT_DIR [harness args...]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
source $WM_REPO/scripts/wm_lw_env.sh
NEED=$1; OUT=$2; shift 2
# guard: one physical GPU on this machine; EGL and CUDA must name the same one
[ "$CUDA_VISIBLE_DEVICES" = "0" ] && [ "$MUJOCO_EGL_DEVICE_ID" = "0" ] || { echo "GPU env mismatch" >&2; exit 2; }
cd $WM_REPO
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" "$LW_PY" -m wm_lw.rollout_lightwam --device cuda --out "$OUT" "$@"
