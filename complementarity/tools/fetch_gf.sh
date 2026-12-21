#!/usr/bin/env bash
# Copy the small result files of the gated fusion supplement (plan docs/plan/PLAN_GATED_FUSION.md) from the servers'
# shared disk.
#
#   bash complementarity/tools/fetch_gf.sh
#
# Source:  <mirror>/complementarity/work/out/gated_fusion/gf25_v1/   (gitignored on the servers)
# Target:  complementarity/results/gated_fusion/                     (tracked; commit it with tools/sync.sh)
# Only text tables, compressed tables and figures under 3 MB are copied (same rules as fetch_v4.sh), including the
# superseded_* subfolders of a repeated evaluation. Nothing is deleted on either side.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# shellcheck disable=SC1090
source "$REPO/complementarity/local/hosts.env"
mkdir -p "$REPO/complementarity/results/gated_fusion"
rsync -a --prune-empty-dirs --max-size=3m \
  --include='*/' --include='*.md' --include='*.csv' --include='*.csv.gz' --include='*.json' --include='*.json.gz' \
  --include='*.tsv' --include='*.txt' --include='*.png' --include='*.pdf' --exclude='*' \
  -e 'ssh -o BatchMode=yes -o ConnectTimeout=10' \
  "$NAS_HOST:$NAS_REPO/complementarity/work/out/gated_fusion/gf25_v1/" "$REPO/complementarity/results/gated_fusion/"
echo "fetched into complementarity/results/gated_fusion/"
