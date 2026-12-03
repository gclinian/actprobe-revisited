#!/bin/bash
# [exp-c3] CPU-only code-path check of the harness with SmolVLA (lerobot/smolvla_libero), NOT a campaign:
# no CUDA (CUDA_VISIBLE_DEVICES=""), MuJoCo rendering on Mesa llvmpipe (EGL device 1 of the Mesa vendor), so
# nothing touches the GPU. Images rendered by llvmpipe can differ from NVIDIA EGL: outcomes are not comparable.
# usage: scripts/wm_c3_smolvla_cpu_check.sh TASKS
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export CUDA_VISIBLE_DEVICES="" __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json MUJOCO_EGL_DEVICE_ID=1
export HF_HUB_OFFLINE=1 TQDM_DISABLE=1
cd $WM_REPO
exec nice -n 10 $WM_RUN/env_lerobot/bin/python -m wm.rollout_lerobot --device cpu \
  --policy_path lerobot/smolvla_libero --dtype none --n_action_steps 10 \
  --rename_map '{"observation.images.image": "observation.images.camera1", "observation.images.image2": "observation.images.camera2"}' \
  --suite libero_10 --tasks ${1:-0} --inits 0 --seeds 0 --out $WM_RUN/data/smolvla_cpucheck_nas10 --replan
