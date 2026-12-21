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
# Files of these types above 3 MB are listed (rsync skips them without a message), and the script exits 1 when a file
# that a completed evaluation always writes is absent after the copy.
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
big=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$NAS_HOST" \
  "cd '$NAS_REPO/complementarity/work/out/gated_fusion/gf25_v1' && find . -type f -size +3145728c \
   \( -name '*.md' -o -name '*.csv' -o -name '*.csv.gz' -o -name '*.json' -o -name '*.json.gz' -o -name '*.tsv' \
   -o -name '*.txt' -o -name '*.png' -o -name '*.pdf' \)")
if [ -n "$big" ]; then
  echo "fetch_gf: WARNING not copied (above 3 MB):" >&2
  echo "$big" >&2
fi
fail=0
for f in eval_log.txt fits.csv selected.csv gate_stats.csv oof_scores.csv.gz by_pair.csv.gz metrics.csv contrasts.csv \
         per_task.csv checks.json tables_zh.md manifest.json unit_tests.json precheck.json; do
  if [ ! -s "$REPO/complementarity/results/gated_fusion/$f" ]; then
    echo "fetch_gf: MISSING after the copy: $f" >&2
    fail=1
  fi
done
[ "$fail" -eq 0 ] || { echo "fetch_gf: incomplete copy (see above)" >&2; exit 1; }
echo "fetch_gf: all expected files present"
