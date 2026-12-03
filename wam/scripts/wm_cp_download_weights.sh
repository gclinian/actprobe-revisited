#!/usr/bin/env bash
# Download Cosmos Policy RoboCasa checkpoint (ungated) and the ungated Wan2.1 VAE (byte-identical to the gated
# Cosmos-Predict2 tokenizer.pth per HF LFS sha256) at pinned revisions, into $WM_RUN/weights/cosmos_policy.
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
D=$WM_RUN/weights/cosmos_policy; mkdir -p $D/policy $D/wan_vae
PREV=4b2a04c80d97202f86127ebec80461e8016ec1dc   # nvidia/Cosmos-Policy-RoboCasa-Predict2-2B
WREV=37ec512624d61f7aa208f7ea8140a131f93afc9a   # Wan-AI/Wan2.1-T2V-1.3B
get() { curl -fL --retry 10 --retry-delay 5 -C - -sS -o "$2" "$1"; echo "$(date '+%F %T') got $2 $(stat -c %s "$2")"; }
for f in README.md config.json robocasa_dataset_statistics.json; do
  get https://huggingface.co/nvidia/Cosmos-Policy-RoboCasa-Predict2-2B/resolve/$PREV/$f $D/policy/$f; done
get https://huggingface.co/nvidia/Cosmos-Policy-RoboCasa-Predict2-2B/resolve/$PREV/robocasa_t5_embeddings.pkl $D/policy/robocasa_t5_embeddings.pkl &
get https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B/resolve/$WREV/Wan2.1_VAE.pth $D/wan_vae/Wan2.1_VAE.pth &
get https://huggingface.co/nvidia/Cosmos-Policy-RoboCasa-Predict2-2B/resolve/$PREV/Cosmos-Policy-RoboCasa-Predict2-2B.pt $D/policy/Cosmos-Policy-RoboCasa-Predict2-2B.pt &
wait
cd $D; sha256sum policy/*.pt policy/*.pkl wan_vae/*.pth | tee $D/sha256_local.txt
