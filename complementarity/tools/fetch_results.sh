#!/usr/bin/env bash
# Copy the small result files of the complementarity study from the servers' shared disk into this checkout.
#
#   bash complementarity/tools/fetch_results.sh [subdir]
#
# Source:  <mirror>/complementarity/work/out/[subdir]     (gitignored on the servers)
# Target:  complementarity/results/[subdir]               (tracked; commit it with tools/sync.sh)
# Only text tables and figures under 2 MB are copied. Nothing is deleted on either side.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# shellcheck disable=SC1090
source "$REPO/complementarity/local/hosts.env"
sub=${1:-}
mkdir -p "$REPO/complementarity/results/$sub"
rsync -a --prune-empty-dirs --max-size=2m \
  --include='*/' --include='*.md' --include='*.csv' --include='*.json' --include='*.tsv' --include='*.txt' \
  --include='*.png' --include='*.pdf' --include='*.tex' --exclude='*' \
  -e 'ssh -o BatchMode=yes -o ConnectTimeout=10' \
  "$NAS_HOST:$NAS_REPO/complementarity/work/out/$sub/" "$REPO/complementarity/results/$sub/"
echo "fetched into complementarity/results/$sub"
