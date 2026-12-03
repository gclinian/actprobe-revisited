#!/usr/bin/env bash
# GPU job: checkpoint-coverage proof + policy-query benchmark (no simulator). Launch through the queue gate:
#   tmux new -d -s wm-cp-bench "bash scripts/wm_gpu_wait.sh 9500 bash scripts/wm_cp_check_bench.sh > logs/wm_cp_check_bench.log 2>&1"
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 MUJOCO_EGL_DEVICE_ID=0 NVTE_DEBUG=1 NVTE_DEBUG_LEVEL=2
D=$WM_RUN/weights/cosmos_policy
export COSMOS_POLICY_VAE_PTH=$D/wan_vae/Wan2.1_VAE.pth
mkdir -p $WM_RUN/data/cp_smoke
cd $WM_TP/cosmos-policy
nvidia-smi --query-gpu=uuid,memory.used,memory.free --format=csv
.venv/bin/python $WM_REPO/wm_cp/check_ckpt_and_bench.py --ckpt $D/policy/Cosmos-Policy-RoboCasa-Predict2-2B.pt \
  --stats $D/policy/robocasa_dataset_statistics.json --t5 $D/policy/robocasa_t5_embeddings.pkl \
  --out $WM_RUN/data/cp_smoke/check_ckpt_and_bench.json --n_queries 12
