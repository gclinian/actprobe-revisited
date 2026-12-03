#!/bin/bash
# GPU guard for launch scripts: `source scripts/gpu1_guard.sh` AFTER exporting CUDA_VISIBLE_DEVICES / MUJOCO_EGL_DEVICE_ID.
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): refuse anything that could touch it.
#   GPU1_GUARD_CUDA=0   -> CPU job (CUDA_VISIBLE_DEVICES must be "" or 1)
#   GPU1_GUARD_RENDER=0 -> job does not render (MUJOCO_EGL_DEVICE_ID not required)
if [ -z "${CUDA_VISIBLE_DEVICES+x}" ]; then echo "[gpu1_guard] REFUSED: CUDA_VISIBLE_DEVICES is not set" >&2; exit 97; fi
if [ "${GPU1_GUARD_CUDA:-1}" = "1" ]; then
  [ "$CUDA_VISIBLE_DEVICES" = "1" ] || { echo "[gpu1_guard] REFUSED: CUDA_VISIBLE_DEVICES='$CUDA_VISIBLE_DEVICES' (must be 1; GPU 0 is broken)" >&2; exit 97; }
else
  [ -z "$CUDA_VISIBLE_DEVICES" ] || [ "$CUDA_VISIBLE_DEVICES" = "1" ] || { echo "[gpu1_guard] REFUSED: CUDA_VISIBLE_DEVICES='$CUDA_VISIBLE_DEVICES'" >&2; exit 97; }
fi
if [ "${GPU1_GUARD_RENDER:-1}" = "1" ]; then
  [ "${MUJOCO_EGL_DEVICE_ID:-}" = "1" ] || { echo "[gpu1_guard] REFUSED: MUJOCO_EGL_DEVICE_ID='${MUJOCO_EGL_DEVICE_ID:-}' (must be 1; GPU 0 is broken)" >&2; exit 97; }
fi
