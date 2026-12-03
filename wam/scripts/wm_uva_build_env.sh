#!/bin/bash
# [exp-uva] Build $WM_RUN/env_uva for UVA's LIBERO-10 evaluation (github.com/ShuangLI59/unified_video_action @ fe3dec8),
# following the authors' conda_environment.yml as closely as the download rules allow; pins and substitutions are
# listed in scripts/wm_uva_requirements.txt.
#   1. python 3.9 from conda-forge (--override-channels; CONDA_REGISTER_ENVS=false keeps ~/.conda untouched);
#   2. uv pip install of scripts/wm_uva_requirements.txt (PyPI);
#   3. gym==0.21.0 (yml pin; sdist whose setup.py modern setuptools rejects) built with setuptools<66 / wheel<0.39;
#   4. robomimic==0.2.0 (LIBERO's pin) --no-deps (its deps are in the requirements file; egl_probe only if needed);
#   5. pytorch3d 0.7.5 (py39_cu121_pyt210) from the official conda channel `pytorch3d`, --no-deps (only
#      pytorch3d.transforms is used: rotation_6d <-> axis-angle);
#   6. `pip install -e . --no-deps` of the UVA clone (its setup.py; the README runs from the repo root instead).
# Own caches inside the run dir, deleted at the end: $WM_RUN/cache/uva_{uv,conda_pkgs}.
set -x
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export UV_CACHE_DIR=$WM_RUN/cache/uva_uv CONDA_PKGS_DIRS=$WM_RUN/cache/uva_conda_pkgs
export UV_CONCURRENT_INSTALLS=4 UV_CONCURRENT_BUILDS=1 UV_CONCURRENT_DOWNLOADS=8 UV_HTTP_TIMEOUT=600
export CONDA_REGISTER_ENVS=false UV_LINK_MODE=hardlink
mkdir -p $UV_CACHE_DIR $CONDA_PKGS_DIRS
CONDA=${CONDA_EXE:-conda}
ENV=$WM_RUN/env_uva
UV=${UV:-uv}
cd $WM_RUN
if [ ! -x $ENV/bin/python ]; then
  $CONDA create -y --prefix $ENV -c conda-forge --override-channels python=3.9 pip=22.1
  echo CONDA_EXIT=$?
fi
nice -n 10 $UV pip install --python $ENV/bin/python -r $WM_REPO/scripts/wm_uva_requirements.txt
echo INSTALL_EXIT=$?
printf 'setuptools<66\nwheel<0.39\n' > $UV_CACHE_DIR/gym_build_constraints.txt
nice -n 10 $UV pip install --python $ENV/bin/python --build-constraint $UV_CACHE_DIR/gym_build_constraints.txt gym==0.21.0
echo GYM_EXIT=$?
nice -n 10 $UV pip install --python $ENV/bin/python --no-deps robomimic==0.2.0
echo ROBOMIMIC_EXIT=$?
$CONDA install -y --prefix $ENV -c pytorch3d --override-channels --no-deps pytorch3d=0.7.5=py39_cu121_pyt210
echo PYTORCH3D_EXIT=$?
cd $WM_TP/unified_video_action && nice -n 10 $UV pip install --python $ENV/bin/python --no-deps --no-build-isolation -e .
echo UVA_EXIT=$?
$UV pip freeze --python $ENV/bin/python > $WM_LOGS/wm_uva_env_freeze.txt
echo FREEZE_EXIT=$?
rm -rf $WM_RUN/cache/uva_uv $WM_RUN/cache/uva_conda_pkgs
du -sh $ENV
echo BUILD_DONE
