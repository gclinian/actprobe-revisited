#!/bin/bash
# [exp-uva] Downloads for UVA on LIBERO-10 (researcher's approval 2026-11-21, DECISIONS.md item (b)):
#   1. libero10.ckpt: the ONE file from Google Drive, id 11c2VrmaRp48yw__5A5xpcu8EPzkexHSi (the "Libero10" link of
#      UVA's README @ fe3dec8), with gdown 5.2.0 (the authors' pin, PyPI), into $WM_RUN/weights/uva/; sha256 and size
#      written next to it (libero10.ckpt.sha256).
#   2. the CLIP text encoder the official policy constructor loads (openai/clip-vit-base-patch32, Hugging Face), at a
#      pinned revision, only the files from_pretrained needs for PyTorch (no tf / flax weights), into $HF_HOME.
set -eu
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
PY=$WM_RUN/env_uva/bin/python
D=$WM_RUN/weights/uva
mkdir -p $D
if [ ! -s $D/libero10.ckpt.sha256 ]; then
  $WM_RUN/env_uva/bin/gdown 11c2VrmaRp48yw__5A5xpcu8EPzkexHSi -O $D/libero10.ckpt.part
  mv $D/libero10.ckpt.part $D/libero10.ckpt
  (cd $D && sha256sum libero10.ckpt > libero10.ckpt.sha256 && stat -c '%s bytes' libero10.ckpt >> libero10.ckpt.sha256)
fi
cat $D/libero10.ckpt.sha256
HF_HUB_OFFLINE=0 $PY -I -c "
from huggingface_hub import snapshot_download
p = snapshot_download('openai/clip-vit-base-patch32', revision='3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268',
    allow_patterns=['config.json', 'pytorch_model.bin', 'tokenizer.json', 'tokenizer_config.json', 'vocab.json',
                    'merges.txt', 'special_tokens_map.json'])
print(p)"
du -sh $D $HF_HOME/hub/models--openai--clip-vit-base-patch32
