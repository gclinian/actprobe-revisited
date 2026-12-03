# [exp-uva] Source me after wm_env.sh: UVA-specific environment (shared by all wm_uva_* launchers).
export UVA_PY=$WM_RUN/env_uva/bin/python
# official LIBERO (github.com/Lifelong-Robot-Learning/LIBERO @ 8f1084e3) on PYTHONPATH; UVA's runner itself appends
# ../LIBERO relative to its working directory, which is the same clone ($WM_TP/LIBERO next to $WM_TP/unified_video_action).
# LIBERO's config is $LIBERO_CONFIG_PATH/config.yaml (wm_env.sh) -> $WM_RUN/third_party/libero/{bddl_files,init_files,assets}
export LIBERO_ROOT=$WM_TP/LIBERO
export PYTHONPATH=$WM_REPO:$WM_TP/unified_video_action:$LIBERO_ROOT${PYTHONPATH:+:$PYTHONPATH}
# CLIP text encoder (openai/clip-vit-base-patch32, loaded by the official policy constructor) comes from $HF_HOME;
# after it is cached (scripts/wm_uva_download.sh) every run is offline.
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-1} TRANSFORMERS_OFFLINE=${TRANSFORMERS_OFFLINE:-1}
export TQDM_DISABLE=1 HYDRA_FULL_ERROR=1 WANDB_MODE=disabled WANDB_DIR=$WM_RUN/cache/wandb
mkdir -p $WM_RUN/cache/wandb
