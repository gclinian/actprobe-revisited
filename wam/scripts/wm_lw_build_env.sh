#!/bin/bash
# [exp-lw] Build $WM_RUN/env_lw for Light-WAM LIBERO evaluation, following Light-WAM's scripts/libero_env.full.yml
# (commit db7d05e) as closely as the download rules allow:
#   * python 3.10.20 from conda-forge (--override-channels; the yml's `defaults` channel needs an Anaconda ToS
#     acceptance written to the home dir). The yml's other conda packages (ffmpeg / OpenVINO / X11 / fonts) serve
#     torchcodec video decoding for training and are not installed (no eval code path imports torchcodec).
#   * pip section verbatim (scripts/wm_lw_requirements.txt, see its header for the substitutions:
#     torch 2.7.1 / torchvision 0.22.1 from PyPI = CUDA 12.6 build instead of +cu128).
#   * deepspeed / egl-probe / robomimic (sdists) in a second step, --no-deps --no-build-isolation; a failure there is
#     logged and does not stop the build (none of them is imported by the LIBERO eval path).
#   * `pip install -e . --no-deps` of the Light-WAM clone (the README's step).
# Own caches (deleted afterwards by hand once the env imports cleanly): $WM_RUN/cache/lw_{uv,conda_pkgs,pip,wheels}.
# conda: CONDA_REGISTER_ENVS=false so that ~/.conda/environments.txt is not touched.
set -x
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export UV_CACHE_DIR=$WM_RUN/cache/lw_uv CONDA_PKGS_DIRS=$WM_RUN/cache/lw_conda_pkgs PIP_CACHE_DIR=$WM_RUN/cache/lw_pip
export UV_CONCURRENT_INSTALLS=4 UV_CONCURRENT_BUILDS=1 UV_CONCURRENT_DOWNLOADS=16 MAKEFLAGS=-j4 CMAKE_BUILD_PARALLEL_LEVEL=4
export UV_HTTP_TIMEOUT=600 CONDA_REGISTER_ENVS=false
mkdir -p $UV_CACHE_DIR $CONDA_PKGS_DIRS $PIP_CACHE_DIR
CONDA=${CONDA_EXE:-conda}
ENV=$WM_RUN/env_lw
WHL=$WM_RUN/cache/lw_wheels
UV=~/.local/bin/uv
cd $WM_RUN
if [ ! -x $ENV/bin/python ]; then
  $CONDA create -y --prefix $ENV -c conda-forge --override-channels python=3.10.20 pip
  echo CONDA_EXIT=$?
fi
# the largest wheels with parallel range requests (sha256 checked against PyPI's JSON)
$WM_RUN/env_lerobot/bin/python -I $WM_REPO/scripts/wm_lw_fetch_wheels.py $WHL \
  torch==2.7.1 nvidia-cudnn-cu12==9.5.1.17 nvidia-cublas-cu12==12.6.4.1 nvidia-cusparse-cu12==12.5.4.2 \
  nvidia-cufft-cu12==11.3.0.4 nvidia-nccl-cu12==2.26.2 nvidia-cusolver-cu12==11.7.1.2 nvidia-cusparselt-cu12==0.6.3 \
  triton==3.3.1 nvidia-curand-cu12==10.3.7.77
echo FETCH_EXIT=$?
nice -n 10 $UV pip install --python $ENV/bin/python -r $WM_REPO/scripts/wm_lw_requirements.txt --find-links $WHL
echo INSTALL_EXIT=$?
nice -n 10 $UV pip install --python $ENV/bin/python --no-deps --no-build-isolation deepspeed==0.18.5
echo DEEPSPEED_EXIT=$?
nice -n 10 $UV pip install --python $ENV/bin/python --no-deps --no-build-isolation egl-probe==1.0.2
echo EGLPROBE_EXIT=$?
nice -n 10 $UV pip install --python $ENV/bin/python --no-deps robomimic==0.2.0
echo ROBOMIMIC_EXIT=$?
# matplotlib: missing from the yml (its deps cycler/fonttools/kiwisolver/pyparsing are listed), imported by official
# LIBERO's envs/env_wrapper.py (colormaps for the segmentation env only); version = LIBERO's requirements.txt pin
nice -n 10 $UV pip install --python $ENV/bin/python --no-deps matplotlib==3.5.3
echo MATPLOTLIB_EXIT=$?
cd $WM_TP/Light-WAM && nice -n 10 $UV pip install --python $ENV/bin/python --no-deps --no-build-isolation -e .
echo LIGHTWAM_EXIT=$?
$ENV/bin/python -m pip freeze > $WM_LOGS/wm_lw_env_freeze.txt
echo FREEZE_EXIT=$?
