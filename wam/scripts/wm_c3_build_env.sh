#!/bin/bash
# Build $WM_RUN/env_lerobot: same pins as the 2026-11-17-actprobe rollout env
# (~/agent-runs/2026-11-17-actprobe/src/aprollout/{build_env.sh,requirements_pinned.txt}, copied verbatim to
# scripts/wm_c3_requirements_pinned.txt) + the lerobot[cosmos3] extra (transformers-dep is already pinned at 5.22.2;
# diffusers-dep = diffusers>=0.38.0,<0.40.0).
# conda: CONDA_REGISTER_ENVS=false so that ~/.conda/environments.txt is not touched.
set -x
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd $WM_RUN
export UV_CONCURRENT_INSTALLS=4 UV_CONCURRENT_BUILDS=1 UV_CONCURRENT_DOWNLOADS=16 MAKEFLAGS=-j4 CMAKE_BUILD_PARALLEL_LEVEL=4
export UV_HTTP_TIMEOUT=600
export CONDA_REGISTER_ENVS=false
CONDA=${CONDA_EXE:-conda}
ENV=$WM_RUN/env_lerobot
if [ ! -x $ENV/bin/python ]; then
  $CONDA create -y --prefix $ENV -c conda-forge --override-channels python=3.12.16 pip
  echo CONDA_EXIT=$?
fi
nice -n 10 ~/.local/bin/uv pip install --python $ENV/bin/python \
  -r $WM_REPO/scripts/wm_c3_requirements_pinned.txt diffusers==0.39.0 \
  --override $WM_REPO/scripts/wm_c3_overrides.txt \
  --find-links $WM_RUN/cache/wheels   # sha256-verified copies of the 11 largest PyPI wheels (wm_c3_fetch_wheels.py)
echo INSTALL_EXIT=$?
$ENV/bin/python -m pip freeze > $WM_RUN/logs/wm_c3_env_freeze.txt
echo FREEZE_EXIT=$?
