#!/usr/bin/env bash
# Build Cosmos Policy's uv env natively (no Docker) inside the run dir.
# Official: uv sync --extra cu128 --group robocasa --python 3.10 (ROBOCASA.md), then uv pip install -e robocasa fork.
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export UV_PYTHON_INSTALL_DIR=$WM_RUN/cache/uv_python
export UV_PYTHON_BIN_DIR=$WM_RUN/cache/uv_python_bin
export UV_TOOL_DIR=$WM_RUN/cache/uv_tools
export UV_HTTP_TIMEOUT=900
export UV_CACHE_DIR=$WM_RUN/cache/uv_cp   # own cache: the shared one is locked by another experimenter's uv run
export UV_LOCK_TIMEOUT=3600
export UV_CONCURRENT_DOWNLOADS=16
cd $WM_TP/cosmos-policy
echo "$(date '+%F %T') uv sync start"; uv --version
uv sync --frozen --extra cu128 --group robocasa --python 3.10
echo "$(date '+%F %T') uv sync done"
uv pip install -e $WM_TP/robocasa-cosmos-policy
echo "$(date '+%F %T') robocasa fork installed"
# the fork's setup.py pins numba 0.56.4 / protobuf 3.19.6, which breaks `import robosuite` under the locked numpy 2.2.6;
# re-sync the lock without removing robocasa (this is what the documented `uv run --extra cu128 --group robocasa` does)
uv sync --frozen --inexact --extra cu128 --group robocasa --python 3.10
echo "$(date '+%F %T') re-synced (inexact)"
.venv/bin/python -c "import torch,sys,flash_attn,natten,transformer_engine,numba,robosuite,robocasa,mujoco;print(sys.version, torch.__version__, torch.version.cuda, numba.__version__, robosuite.__version__, mujoco.__version__)"
.venv/bin/python -c "import cosmos_policy.experiments.robot.robocasa.run_robocasa_eval" && echo "eval module import OK"
rm -rf $UV_CACHE_DIR && echo "$(date '+%F %T') removed uv cache $UV_CACHE_DIR (venv is hard-linked; frees only the remainder)"
