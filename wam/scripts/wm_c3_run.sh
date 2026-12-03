#!/bin/bash
# [exp-c3] Run the LeRobot rollout harness (wm/rollout_lerobot.py) through the GPU queue gate.
# usage: scripts/wm_c3_run.sh NEED_MIB OUT_DIR [harness args...]
#   e.g. scripts/wm_c3_run.sh 11500 $WM_RUN/data/c3_smoke_A --tasks 0-9 --inits 0,1 --n_action_steps 16
# Policy defaults to lerobot/Cosmos3-Edge-Policy-LIBERO_10 in bf16 unless --policy_path is given in the args.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=$1; OUT=$2; shift 2
PY=$WM_RUN/env_lerobot/bin/python
# guard: one physical GPU on this machine; EGL and CUDA must name the same one
[ "$CUDA_VISIBLE_DEVICES" = "0" ] && [ "$MUJOCO_EGL_DEVICE_ID" = "0" ] || { echo "GPU env mismatch" >&2; exit 2; }
ARGS=("$@")
case " $* " in *" --policy_path "*) ;; *) ARGS=(--policy_path lerobot/Cosmos3-Edge-Policy-LIBERO_10 "${ARGS[@]}");; esac
case " $* " in *" --dtype "*) ;; *) ARGS+=(--dtype bfloat16);; esac
export HF_HUB_OFFLINE=1 TQDM_DISABLE=1
cd $WM_REPO
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" "$PY" -m wm.rollout_lerobot --out "$OUT" "${ARGS[@]}"
