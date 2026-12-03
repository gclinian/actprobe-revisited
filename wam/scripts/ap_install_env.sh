#!/usr/bin/env bash
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
export UV_PYTHON_DOWNLOADS=never UV_HTTP_TIMEOUT=600 UV_CONCURRENT_DOWNLOADS=8
U=${UV:-uv}
PY=$WM_RUN/env_ap/bin/python
date; t0=$(date +%s)
$U pip install --python $PY 'torch==2.10.0' --index-url https://download.pytorch.org/whl/cpu
date; echo "torch step $(( $(date +%s)-t0 )) s"
$U pip install --python $PY -r $WM_REPO/requirements-table1.txt pandas matplotlib tqdm
date; echo "total $(( $(date +%s)-t0 )) s"
$PY -c 'import torch,numpy,scipy,sklearn,pandas,matplotlib,tqdm; print(torch.__version__, numpy.__version__, scipy.__version__, sklearn.__version__, pandas.__version__, matplotlib.__version__, tqdm.__version__, torch.cuda.is_available())'
$U pip freeze --python $PY > $WM_RUN/logs/ap_env_freeze.txt
echo INSTALL_DONE
