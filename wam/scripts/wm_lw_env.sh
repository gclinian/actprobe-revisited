# [exp-lw] Source me after wm_env.sh: Light-WAM-specific environment (shared by all wm_lw_* launchers).
export LW_PY=$WM_RUN/env_lw/bin/python
export DIFFSYNTH_MODEL_BASE_PATH=$WM_RUN/weights/lightwam   # <base>/Wan-AI/Wan2.1-T2V-1.3B/{DiT, VAE}
export DIFFSYNTH_SKIP_DOWNLOAD=true                           # never download (default source would be ModelScope)
export DIFFSYNTH_DOWNLOAD_SOURCE=huggingface
export HF_HUB_OFFLINE=1 TQDM_DISABLE=1 HYDRA_FULL_ERROR=1
# official LIBERO (github.com/Lifelong-Robot-Learning/LIBERO @ 8f1084e3) on PYTHONPATH as Light-WAM's README says;
# its config is $LIBERO_CONFIG_PATH/config.yaml (wm_env.sh) -> $WM_RUN/third_party/libero/{bddl_files,init_files,assets}
export LIBERO_ROOT=$WM_TP/LIBERO
# LIBERO's benchmark calls torch.load(init_states) without weights_only; torch >= 2.6 defaults to weights_only=True,
# which rejects the numpy pickles of the init files. This flag restores the pre-2.6 default where it is not passed.
export TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
