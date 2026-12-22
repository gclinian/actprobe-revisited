#!/usr/bin/env bash
# The two result files of gf_learning_v1 that are larger than the 3 MB limit of leak_check.sh are kept in the
# repository as byte parts of at most 2,500,000 bytes (docs/plan/PLAN_GF_LEARNING.md, section 13, decision two):
#   complementarity/results/gf_learning_v1/history.csv.gz.part-aa, -ab, ...
#   complementarity/results/gf_learning_v1/oof_scores.csv.gz.part-aa, -ab, ...
# The sha256 of each whole file is the one in manifest.json (written by the formal evaluation).
#
#   bash complementarity/tools/gf_learning_bigfiles.sh split    # cut the two whole files into parts (old parts replaced)
#   bash complementarity/tools/gf_learning_bigfiles.sh join     # recreate the two whole files from the parts
#   bash complementarity/tools/gf_learning_bigfiles.sh verify   # join into a temporary directory, compare with manifest.json
#
# split refuses a whole file whose sha256 differs from manifest.json. join writes a file only when the joined bytes
# have the manifest sha256. verify exits 1 on any difference or missing part. The whole files are not committed:
# after split, delete them (fetch_gf_learning.sh does split, verify and the deletion itself).
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
DIR=$REPO/complementarity/results/gf_learning_v1
FILES=(history.csv.gz oof_scores.csv.gz)
PART=2500000

want() {   # sha256 of $1 in manifest.json
  python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][sys.argv[2]])' "$DIR/manifest.json" "$1"
}
have() { sha256sum "$1" | cut -d' ' -f1; }
parts() { find "$DIR" -maxdepth 1 -name "$1.part-*" -printf '%f\n' | LC_ALL=C sort; }

cmd=${1:-}
case "$cmd" in
  split)
    for f in "${FILES[@]}"; do
      [ -f "$DIR/$f" ] || { echo "split: $f missing (run join or fetch first)" >&2; exit 1; }
      [ "$(have "$DIR/$f")" = "$(want "$f")" ] || { echo "split: $f differs from manifest.json" >&2; exit 1; }
      find "$DIR" -maxdepth 1 -name "$f.part-*" -delete
      (cd "$DIR" && split -b "$PART" -a 2 "$f" "$f.part-")
      n=$(parts "$f" | wc -l)
      echo "split: $f -> $n part(s)"
    done
    ;;
  join)
    for f in "${FILES[@]}"; do
      mapfile -t ps < <(parts "$f")
      [ "${#ps[@]}" -gt 0 ] || { echo "join: no parts of $f" >&2; exit 1; }
      tmp=$(mktemp "$DIR/.$f.join.XXXXXX")
      (cd "$DIR" && cat "${ps[@]}") > "$tmp"
      if [ "$(have "$tmp")" != "$(want "$f")" ]; then
        rm -f "$tmp"; echo "join: joined $f differs from manifest.json" >&2; exit 1
      fi
      mv "$tmp" "$DIR/$f"
      echo "join: $f recreated from ${#ps[@]} part(s), sha256 equals manifest.json"
    done
    ;;
  verify)
    tdir=$(mktemp -d)
    trap 'rm -rf "$tdir"' EXIT
    bad=0
    for f in "${FILES[@]}"; do
      mapfile -t ps < <(parts "$f")
      if [ "${#ps[@]}" -eq 0 ]; then echo "verify: no parts of $f" >&2; bad=1; continue; fi
      (cd "$DIR" && cat "${ps[@]}") > "$tdir/$f"
      if [ "$(have "$tdir/$f")" = "$(want "$f")" ]; then
        echo "verify: $f OK (${#ps[@]} part(s), sha256 $(want "$f"))"
      else
        echo "verify: $f DIFFERS from manifest.json" >&2; bad=1
      fi
    done
    exit "$bad"
    ;;
  *)
    echo "usage: bash complementarity/tools/gf_learning_bigfiles.sh split|join|verify" >&2
    exit 2
    ;;
esac
