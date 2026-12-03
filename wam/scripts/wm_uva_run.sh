#!/bin/bash
# [exp-uva] Run the UVA rollout harness (wm_uva/rollout_uva.py) through the GPU queue gate.
# usage: scripts/wm_uva_run.sh NEED_MIB OUT_DIR [harness args...]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
source $WM_REPO/scripts/wm_uva_env.sh
NEED=$1; OUT=$2; shift 2
# guard: one physical GPU on this machine; EGL and CUDA must name the same one
[ "$CUDA_VISIBLE_DEVICES" = "0" ] && [ "$MUJOCO_EGL_DEVICE_ID" = "0" ] || { echo "GPU env mismatch" >&2; exit 2; }
cd $WM_REPO
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" "$UVA_PY" -m wm_uva.rollout_uva --device cuda --out "$OUT" "$@"
