#!/usr/bin/env bash
# Copy the small result files of the v3 work (plan docs/plan/PLAN_1223_V3.md) from the servers' shared disk.
#
#   bash complementarity/tools/fetch_v3.sh [subdir]        # subdir: foundation | safe | A | B | figures | ...
#
# Source:  <mirror>/complementarity/work/out/final_1223_v3/[subdir]   (gitignored on the servers)
# Target:  audit/results/final_1223_v3/[subdir]                       (tracked; commit it with tools/sync.sh)
# Only text tables, compressed tables and figures under 3 MB are copied. Nothing is deleted on either side.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# shellcheck disable=SC1090
source "$REPO/complementarity/local/hosts.env"
sub=${1:-}
mkdir -p "$REPO/audit/results/final_1223_v3/$sub"
rsync -a --prune-empty-dirs --max-size=3m \
  --include='*/' --include='*.md' --include='*.csv' --include='*.csv.gz' --include='*.json' --include='*.tsv' \
  --include='*.txt' --include='*.png' --include='*.pdf' --exclude='*' \
  -e 'ssh -o BatchMode=yes -o ConnectTimeout=10' \
  "$NAS_HOST:$NAS_REPO/complementarity/work/out/final_1223_v3/$sub/" "$REPO/audit/results/final_1223_v3/$sub/"
echo "fetched into audit/results/final_1223_v3/$sub"
