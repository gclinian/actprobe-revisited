ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Source me: `source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh`
# Rollout environment (SmolVLA / pi0.5 on LIBERO + LIBERO-CF). All caches inside the run directory.
export RUN_DIR=${ACTPROBE_AUDIT_ROOT}
export HF_HOME=$RUN_DIR/cache/hf
export UV_CACHE_DIR=$RUN_DIR/cache/rollout/uv
export PIP_CACHE_DIR=$RUN_DIR/cache/rollout/pip
export CONDA_PKGS_DIRS=$RUN_DIR/cache/rollout/conda_pkgs
export XDG_CACHE_HOME=$RUN_DIR/cache/rollout/xdg
export TORCH_HOME=$RUN_DIR/cache/rollout/torch
export TORCHINDUCTOR_CACHE_DIR=$RUN_DIR/cache/rollout/inductor
export TRITON_CACHE_DIR=$RUN_DIR/cache/rollout/triton
export MPLCONFIGDIR=$RUN_DIR/cache/rollout/mpl
export TMPDIR=$RUN_DIR/cache/rollout/tmp
# LIBERO / hf-libero reads its config from here (written by vlafd.rollout.write_libero_config); never ~/.libero
export LIBERO_CONFIG_PATH=$RUN_DIR/cache/rollout/libero_cfg
export MUJOCO_GL=egl
export PYOPENGL_PLATFORM=egl
export TOKENIZERS_PARALLELISM=false
export WANDB_MODE=disabled
export HF_HUB_DISABLE_TELEMETRY=1
export PYTHONNOUSERSITE=1
export PYTHONPATH=$RUN_DIR/src
mkdir -p "$UV_CACHE_DIR" "$PIP_CACHE_DIR" "$CONDA_PKGS_DIRS" "$XDG_CACHE_HOME" "$TORCH_HOME" "$TORCHINDUCTOR_CACHE_DIR" \
         "$TRITON_CACHE_DIR" "$MPLCONFIGDIR" "$TMPDIR" "$LIBERO_CONFIG_PATH" "$HF_HOME"
export PATH=$RUN_DIR/env_rollout/bin:$PATH
# Per-worker GPU: set CUDA_VISIBLE_DEVICES=<i> and MUJOCO_EGL_DEVICE_ID=<i> (same physical index) before launching.
