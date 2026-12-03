#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Fresh build of ./env_rollout replicating the sibling env (python 3.12.16 conda-forge + pinned PyPI packages
# from the sibling env's dist-info listing, see requirements_pinned.txt). Low CPU: 4 concurrent installs/downloads.
set -x
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export UV_CONCURRENT_INSTALLS=4 UV_CONCURRENT_BUILDS=1 UV_CONCURRENT_DOWNLOADS=4 MAKEFLAGS=-j4 CMAKE_BUILD_PARALLEL_LEVEL=4
CONDA=${CONDA_EXE:-conda}
$CONDA create -y --prefix $RUN_DIR/env_rollout -c conda-forge --override-channels python=3.12.16 pip
echo CONDA_EXIT=$?
nice -n 10 ~/.local/bin/uv pip install --python $RUN_DIR/env_rollout/bin/python -r $RUN_DIR/src/aprollout/requirements_pinned.txt
echo INSTALL_EXIT=$?
