#!/bin/bash
# [exp-lw] CPU-only code-path check of wm_lw/rollout_lightwam.py, NOT a campaign: no CUDA (CUDA_VISIBLE_DEVICES=""),
# MuJoCo rendering on Mesa llvmpipe (as scripts/wm_c3_smolvla_cpu_check.sh), so nothing touches the GPU.
# llvmpipe images can differ from NVIDIA EGL renders: CPU outcomes are not comparable to GPU runs.
# usage: scripts/wm_lw_cpu_check.sh OUT TASKS INITS [extra harness args, e.g. --max_calls 4 --scene_mode official]
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
source $WM_REPO/scripts/wm_lw_env.sh
export CUDA_VISIBLE_DEVICES="" __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json MUJOCO_EGL_DEVICE_ID=1
OUT=$1; TASKS=$2; INITS=$3; shift 3
cd $WM_REPO
exec nice -n 10 $LW_PY -m wm_lw.rollout_lightwam --device cpu --suite libero_10 --tasks $TASKS --inits $INITS \
  --seeds 0 --out $OUT --replan "$@"
