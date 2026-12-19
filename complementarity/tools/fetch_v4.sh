#!/usr/bin/env bash
# Copy the small result files of the V4 work (plan docs/plan/PLAN_1223_V4.md) from the servers' shared disk.
#
#   bash complementarity/tools/fetch_v4.sh [subdir]        # subdir: e1 | e2 | figures | ...
#
# Source:  <mirror>/complementarity/work/out/final_1223_v4/[subdir]   (gitignored on the servers)
# Target:  audit/results/final_1223_v4/[subdir]                       (tracked; commit it with tools/sync.sh)
# Only text tables, compressed tables and figures under 3 MB are copied. Nothing is deleted on either side.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# shellcheck disable=SC1090
source "$REPO/complementarity/local/hosts.env"
sub=${1:-}
mkdir -p "$REPO/audit/results/final_1223_v4/$sub"
rsync -a --prune-empty-dirs --max-size=3m \
  --include='*/' --include='*.md' --include='*.csv' --include='*.csv.gz' --include='*.json' --include='*.json.gz' \
  --include='*.tsv' --include='*.txt' --include='*.png' --include='*.pdf' --exclude='*' \
  -e 'ssh -o BatchMode=yes -o ConnectTimeout=10' \
  "$NAS_HOST:$NAS_REPO/complementarity/work/out/final_1223_v4/$sub/" "$REPO/audit/results/final_1223_v4/$sub/"
echo "fetched into audit/results/final_1223_v4/$sub"
