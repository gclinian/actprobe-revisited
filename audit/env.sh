ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Source me: `source ${ACTPROBE_AUDIT_ROOT}/env.sh`
export RUN_DIR=${ACTPROBE_AUDIT_ROOT}
export HF_HOME=$RUN_DIR/cache/hf
export PIP_CACHE_DIR=$RUN_DIR/cache/pip
export CONDA_PKGS_DIRS=$RUN_DIR/cache/conda_pkgs
export XDG_CACHE_HOME=$RUN_DIR/cache/xdg
export TORCH_HOME=$RUN_DIR/cache/torch
export MPLCONFIGDIR=$RUN_DIR/cache/mpl
export TMPDIR=$RUN_DIR/cache/tmp
export TRITON_CACHE_DIR=$RUN_DIR/cache/xdg/triton
export PYTHONNOUSERSITE=1
mkdir -p "$HF_HOME" "$PIP_CACHE_DIR" "$CONDA_PKGS_DIRS" "$XDG_CACHE_HOME" "$TORCH_HOME" "$MPLCONFIGDIR" "$TMPDIR"
# activate the prefix env (no conda init needed)
source "${CONDA_ROOT:-$HOME/miniforge3}/bin/activate" "$RUN_DIR/env"
export ACTPROBE_PYTHON=$RUN_DIR/env/bin/python
