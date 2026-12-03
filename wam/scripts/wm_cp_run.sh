#!/usr/bin/env bash
# [exp-cp] One gated run of the Cosmos Policy RoboCasa harness (wm_cp/rollout_robocasa.py).
#   usage: wm_cp_run.sh NEED_MIB OUT_DIR [harness args: --tasks --seeds --trials --max_episodes ...]
# Waits in scripts/wm_gpu_wait.sh until NEED_MIB + margin is free (never squeezes other jobs), then runs from the
# cosmos-policy clone with HF offline, the local Wan2.1 VAE, EGL on the same (only) GPU.
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:?NEED_MIB}; OUT=${2:?OUT_DIR}; shift 2
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 MUJOCO_EGL_DEVICE_ID=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
[ "$CUDA_VISIBLE_DEVICES" = 0 ] && [ "$MUJOCO_EGL_DEVICE_ID" = 0 ] || { echo "GPU guard failed" >&2; exit 4; }
D=$WM_RUN/weights/cosmos_policy
export COSMOS_POLICY_VAE_PTH=$D/wan_vae/Wan2.1_VAE.pth
FX=$WM_TP/robocasa-cosmos-policy/robocasa/models/assets
for f in fixtures/microwaves/curved_door/visuals/model_0.obj textures objects/objaverse; do
  [ -e $FX/$f ] || { echo "RoboCasa asset $FX/$f missing; abort" >&2; exit 3; }; done
[ -x $WM_TP/cosmos-policy/.venv/bin/python ] || { echo "venv missing" >&2; exit 3; }
mkdir -p "$OUT"
cd $WM_TP/cosmos-policy
exec bash $WM_REPO/scripts/wm_gpu_wait.sh "$NEED" .venv/bin/python $WM_REPO/wm_cp/rollout_robocasa.py --out "$OUT" \
  --ckpt $D/policy/Cosmos-Policy-RoboCasa-Predict2-2B.pt --stats $D/policy/robocasa_dataset_statistics.json \
  --t5 $D/policy/robocasa_t5_embeddings.pkl "$@"
