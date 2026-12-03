#!/bin/bash
# Download lerobot/Cosmos3-Edge-Policy-LIBERO_10 into $HF_HOME (snapshot) and print the revision.
# Uses the earlier run's env_rollout python read-only (PYTHONDONTWRITEBYTECODE) until env_lerobot exists.
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
PY=${PY:-$WM_RUN/env_lerobot/bin/python}
[ -x "$PY" ] && "$PY" -c "import huggingface_hub" 2>/dev/null || PY=${ACTPROBE_AUDIT_ROOT:-$WM_RUN/../actprobe-audit}/env_rollout/bin/python
export PYTHONDONTWRITEBYTECODE=1 HF_XET_HIGH_PERFORMANCE=1
"$PY" -I - <<'PYEOF'
import os
from huggingface_hub import snapshot_download, HfApi
repo = "lerobot/Cosmos3-Edge-Policy-LIBERO_10"
info = HfApi().model_info(repo, files_metadata=True)
print("sha", info.sha, "gated", info.gated)
for s in info.siblings: print(s.rfilename, s.size)
p = snapshot_download(repo, revision=info.sha, max_workers=8)
print("path", p)
PYEOF
echo EXIT=$?
