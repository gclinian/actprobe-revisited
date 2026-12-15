# Source me on a server, from anywhere:  source <checkout>/complementarity/env.sh
#
# Environment of the complementarity study (part 5). It reads the rollouts, scores and trained probes of parts 1-3
# from the run directory ACTPROBE_AUDIT_ROOT and NEVER writes there: every cache, log and output goes to
# complementarity/work/ (gitignored).
#
# Machine-specific values come from complementarity/local/paths.env (gitignored), which must define
#   ACTPROBE_AUDIT_ROOT   run directory of parts 1-3 (data/, results/, env/, env_rollout/, third_party/)
# and may define COMP_PY (Python of the rollout environment) and COMP_PY_ANALYSIS (Python of the analysis environment).
_here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export COMP_ROOT=$_here
export COMP_REPO=$(cd "$_here/.." && pwd)
export COMP_WORK=$COMP_ROOT/work
if [ -f "$COMP_ROOT/local/paths.env" ]; then source "$COMP_ROOT/local/paths.env"; fi
: "${ACTPROBE_AUDIT_ROOT:?set ACTPROBE_AUDIT_ROOT in complementarity/local/paths.env}"
export ACTPROBE_AUDIT_ROOT
export COMP_PY=${COMP_PY:-$ACTPROBE_AUDIT_ROOT/env_rollout/bin/python}
export COMP_PY_ANALYSIS=${COMP_PY_ANALYSIS:-$ACTPROBE_AUDIT_ROOT/env/bin/python}

# caches and temporary files: inside work/, never in the run directory of parts 1-3 or in $HOME
export HF_HOME=$COMP_WORK/cache/hf
export TORCH_HOME=$COMP_WORK/cache/torch
export XDG_CACHE_HOME=$COMP_WORK/cache/xdg
export MPLCONFIGDIR=$COMP_WORK/cache/mpl
export TMPDIR=$COMP_WORK/cache/tmp
export PIP_CACHE_DIR=$COMP_WORK/cache/pip
export TORCHINDUCTOR_CACHE_DIR=$COMP_WORK/cache/inductor
export TRITON_CACHE_DIR=$COMP_WORK/cache/triton
export LIBERO_CONFIG_PATH=$COMP_WORK/cache/libero_cfg
export NUMBA_CACHE_DIR=$COMP_WORK/cache/numba   # robosuite's numba caches must not land in the run directory
mkdir -p "$HF_HOME" "$TORCH_HOME" "$XDG_CACHE_HOME" "$MPLCONFIGDIR" "$TMPDIR" "$PIP_CACHE_DIR" \
         "$TORCHINDUCTOR_CACHE_DIR" "$TRITON_CACHE_DIR" "$LIBERO_CONFIG_PATH" "$NUMBA_CACHE_DIR" \
         "$COMP_WORK/logs" "$COMP_WORK/out" "$COMP_WORK/pydeps"

export MUJOCO_GL=egl
export PYOPENGL_PLATFORM=egl
export TOKENIZERS_PARALLELISM=false
export WANDB_MODE=disabled
export HF_HUB_DISABLE_TELEMETRY=1
export PYTHONNOUSERSITE=1
export PYTHONDONTWRITEBYTECODE=1
# our code first, extra packages installed with "pip install --target $COMP_WORK/pydeps", then the code of parts 1-3
export PYTHONPATH=$COMP_ROOT/src:$COMP_WORK/pydeps:$COMP_REPO/audit/src
# Per job: export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>  (same physical index; see tools/gpu_status.sh)
