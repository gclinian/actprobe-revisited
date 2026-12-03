# Source me:  source <run>/worktrees/worldmodel/wm_env.sh
# Common environment for the world-model side task. Everything (caches, envs, data, logs) stays inside the run dir.
export WM_REPO="${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"   # [release] the ActProbe checkout (commit bcdd52d) with this overlay
export WM_RUN="${WM_RUN:-$(cd "$WM_REPO/../.." && pwd)}"   # [release] run directory (envs, caches, data, logs, third_party);
                                                          # original layout: $WM_REPO = $WM_RUN/worktrees/worldmodel. Set WM_RUN to change it.
export WM_DATA=$WM_RUN/data
export WM_LOGS=$WM_RUN/logs
export WM_TP=$WM_RUN/third_party
export HF_HOME=$WM_RUN/cache/hf
export HF_HUB_DISABLE_TELEMETRY=1
export PIP_CACHE_DIR=$WM_RUN/cache/pip
export UV_CACHE_DIR=$WM_RUN/cache/uv
export CONDA_PKGS_DIRS=$WM_RUN/cache/conda_pkgs
export XDG_CACHE_HOME=$WM_RUN/cache/xdg
export TORCH_HOME=$WM_RUN/cache/torch
export TORCHINDUCTOR_CACHE_DIR=$WM_RUN/cache/inductor
export TRITON_CACHE_DIR=$WM_RUN/cache/triton
export TRITON_HOME=$WM_RUN/cache/triton_home          # keeps triton out of ~/.triton
export MPLCONFIGDIR=$WM_RUN/cache/mpl
export TMPDIR=$WM_RUN/cache/tmp
export LIBERO_CONFIG_PATH=$WM_RUN/cache/libero_cfg   # never ~/.libero
export MUJOCO_GL=egl
export PYOPENGL_PLATFORM=egl
export MUJOCO_EGL_DEVICE_ID=0
export CUDA_VISIBLE_DEVICES=0
export TOKENIZERS_PARALLELISM=false
export WANDB_MODE=disabled
export PYTHONNOUSERSITE=1
export PYTHONHASHSEED=0
export PYTHONPYCACHEPREFIX=$WM_RUN/cache/pycache   # no .pyc files next to shared interpreters outside the run dir
mkdir -p "$HF_HOME" "$PIP_CACHE_DIR" "$UV_CACHE_DIR" "$CONDA_PKGS_DIRS" "$XDG_CACHE_HOME" "$TORCH_HOME" \
         "$TORCHINDUCTOR_CACHE_DIR" "$TRITON_CACHE_DIR" "$MPLCONFIGDIR" "$TMPDIR" "$LIBERO_CONFIG_PATH" \
         "$WM_DATA" "$WM_LOGS" "$WM_TP"
