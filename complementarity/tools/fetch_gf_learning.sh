#!/usr/bin/env bash
# Copy the small result files of the training-length and data-amount supplement (docs/plan/PLAN_GF_LEARNING.md) from
# the servers' shared disk.
#
#   bash complementarity/tools/fetch_gf_learning.sh
#
# Source:  <mirror>/complementarity/work/out/gf_learning/gf_learning_v1/   (gitignored on the servers)
# Target:  complementarity/results/gf_learning_v1/                        (tracked; commit it with tools/sync.sh)
# Same include rules as fetch_gf.sh (text tables, compressed tables, json, figures), size limit 25 MB per file,
# including superseded_* subfolders of a repeated evaluation. oof_scores_perm_reps.csv.gz always stays on the server.
# Nothing is deleted on the server. Files of these types above 25 MB are listed, and the script exits 1 when a file
# that a completed evaluation always writes is absent after the copy.
# history.csv.gz and oof_scores.csv.gz are above the 3 MB commit limit: at the end the script cuts them into parts
# (tools/gf_learning_bigfiles.sh split), checks the parts against manifest.json (verify) and deletes the whole copies, so
# the working tree keeps only the parts; "bash complementarity/tools/gf_learning_bigfiles.sh join" recreates them.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# shellcheck disable=SC1090
source "$REPO/complementarity/local/hosts.env"
SRC=complementarity/work/out/gf_learning/gf_learning_v1
DST=$REPO/complementarity/results/gf_learning_v1
mkdir -p "$DST"
rsync -a --prune-empty-dirs --max-size=25m \
  --exclude='oof_scores_perm_reps.csv.gz' \
  --include='*/' --include='*.md' --include='*.csv' --include='*.csv.gz' --include='*.json' --include='*.json.gz' \
  --include='*.tsv' --include='*.txt' --include='*.png' --include='*.pdf' --exclude='*' \
  -e 'ssh -o BatchMode=yes -o ConnectTimeout=10' \
  "$NAS_HOST:$NAS_REPO/$SRC/" "$DST/"
echo "fetched into complementarity/results/gf_learning_v1/"
big=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$NAS_HOST" \
  "cd '$NAS_REPO/$SRC' && find . -type f -size +26214400c ! -name 'oof_scores_perm_reps.csv.gz' \
   \( -name '*.md' -o -name '*.csv' -o -name '*.csv.gz' -o -name '*.json' -o -name '*.json.gz' -o -name '*.tsv' \
   -o -name '*.txt' -o -name '*.png' -o -name '*.pdf' \)")
if [ -n "$big" ]; then
  echo "fetch_gf_learning: WARNING not copied (above 25 MB):" >&2
  echo "$big" >&2
fi
if find "$DST" -name 'oof_scores_perm_reps.csv.gz' | grep -q .; then
  echo "fetch_gf_learning: oof_scores_perm_reps.csv.gz must not be in the repository; remove it" >&2
  exit 1
fi
fail=0
for f in eval_log.txt plan.json precheck.json unit_tests.json splits.csv timing.json fits.csv selected.csv \
         history.csv.gz ucheck.csv.gz \
         oof_scores.csv.gz by_pair.csv.gz metrics.csv contrasts.csv per_seed.csv training_summary.csv checks.json \
         tables_zh.md manifest.json; do
  if [ ! -s "$DST/$f" ]; then
    echo "fetch_gf_learning: MISSING after the copy: $f" >&2
    fail=1
  fi
done
[ "$fail" -eq 0 ] || { echo "fetch_gf_learning: incomplete copy (see above)" >&2; exit 1; }
echo "fetch_gf_learning: all expected files present"
bash "$REPO/complementarity/tools/gf_learning_bigfiles.sh" split
bash "$REPO/complementarity/tools/gf_learning_bigfiles.sh" verify
rm -f "$DST/history.csv.gz" "$DST/oof_scores.csv.gz"
echo "fetch_gf_learning: history.csv.gz and oof_scores.csv.gz kept as parts only (join with gf_learning_bigfiles.sh)"
