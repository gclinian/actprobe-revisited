#!/bin/bash
# [exp-lw] Light-WAM LIBERO-10 weights only (Hugging Face, pinned revisions, allow_patterns), into $WM_RUN/weights/lightwam:
#   lightwam-checkpoints/        l1ziang/lightwam-checkpoints @ 7cc8593f...: lightwam_libero_10/{config.yaml,
#                                dataset_stats.json,checkpoints/weights/step_080000.pt} + README.md, config.yaml
#   lightwam-offline-cache/      l1ziang/lightwam-offline-cache (dataset) @ 995bd27d...: text_embeds_cache/libero.tar
#                                (T5 text embeddings of the 40 LIBERO prompts; replaces the 11.4 GB UMT5 encoder)
#   Wan-AI/Wan2.1-T2V-1.3B/      Wan-AI/Wan2.1-T2V-1.3B @ 37ec5126...: diffusion_pytorch_model.safetensors, config.json,
#                                LICENSE.txt; Wan2.1_VAE.pth = symlink to $WM_RUN/weights/cosmos_policy/wan_vae/... if
#                                its sha256 equals the hub LFS sha256 38071ab5...e442fd981 (else downloaded)
# DIFFSYNTH_MODEL_BASE_PATH=$WM_RUN/weights/lightwam gives Light-WAM's loader the layout <base>/<model_id>/<file>.
# Writes sha256 of every file to $WM_RUN/weights/lightwam/sha256_local.txt.
set -eu
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
W=$WM_RUN/weights/lightwam
mkdir -p $W/Wan-AI/Wan2.1-T2V-1.3B
PY=$WM_RUN/env_lerobot/bin/python
cd $TMPDIR
$PY -I - <<EOF
from huggingface_hub import snapshot_download
W = "$W"
snapshot_download("l1ziang/lightwam-checkpoints", revision="7cc8593fb95423a9cfbb93f82c95c2fa7d5357bd",
                  local_dir=W + "/lightwam-checkpoints",
                  allow_patterns=["README.md", "config.yaml", "lightwam_libero_10/config.yaml",
                                  "lightwam_libero_10/dataset_stats.json",
                                  "lightwam_libero_10/checkpoints/weights/step_080000.pt"])
snapshot_download("l1ziang/lightwam-offline-cache", repo_type="dataset",
                  revision="995bd27d4848cf5b0afefb4d33657ae127205076", local_dir=W + "/lightwam-offline-cache",
                  allow_patterns=["README.md", "text_embeds_cache/libero.tar"])
snapshot_download("Wan-AI/Wan2.1-T2V-1.3B", revision="37ec512624d61f7aa208f7ea8140a131f93afc9a",
                  local_dir=W + "/Wan-AI/Wan2.1-T2V-1.3B",
                  allow_patterns=["diffusion_pytorch_model.safetensors", "config.json", "LICENSE.txt"])
EOF
VAE_HUB=38071ab59bd94681c686fa51d75a1968f64e470262043be31f7a094e442fd981
VAE_LOCAL=$(find $WM_RUN/weights/cosmos_policy -name 'Wan2.1_VAE.pth' -o -name '*.pth' -path '*wan_vae*' | head -1)
if [ -n "$VAE_LOCAL" ] && [ "$(sha256sum "$(readlink -f $VAE_LOCAL)" | cut -d' ' -f1)" = "$VAE_HUB" ]; then
  ln -sfn "$(readlink -f $VAE_LOCAL)" $W/Wan-AI/Wan2.1-T2V-1.3B/Wan2.1_VAE.pth
  echo "VAE: symlink to $VAE_LOCAL (sha256 matches the hub)"
else
  $PY -I -c "from huggingface_hub import snapshot_download; snapshot_download('Wan-AI/Wan2.1-T2V-1.3B', revision='37ec512624d61f7aa208f7ea8140a131f93afc9a', local_dir='$W/Wan-AI/Wan2.1-T2V-1.3B', allow_patterns=['Wan2.1_VAE.pth'])"
  echo "VAE: downloaded"
fi
mkdir -p $W/text_embeds_cache && tar -xf $W/lightwam-offline-cache/text_embeds_cache/libero.tar -C $W/text_embeds_cache
( cd $W && find . -path ./'*'/.cache -prune -o \( -type f -o -type l \) -print | grep -v '/\.cache/' | sort | \
  while read f; do echo "$(sha256sum "$(readlink -f "$f")" | cut -d' ' -f1)  $f"; done ) > $W/sha256_local.txt
cat $W/sha256_local.txt | grep -v text_embeds_cache/libero/
echo DOWNLOAD_DONE
