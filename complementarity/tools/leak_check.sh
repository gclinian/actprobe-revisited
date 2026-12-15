#!/usr/bin/env bash
# Refuse a commit whose staged changes contain private identifiers (host names, absolute paths, user names),
# large files or binary data files. The patterns are private: complementarity/local/leak_patterns.txt
# (one extended regular expression per line, gitignored). Without that file the check fails closed.
set -u
REPO=$(git rev-parse --show-toplevel) || exit 2
PAT=$REPO/complementarity/local/leak_patterns.txt
[ -s "$PAT" ] || { echo "leak_check: $PAT is missing; refusing to commit" >&2; exit 2; }
bad=0
# 1. added lines
hits=$(git -C "$REPO" diff --cached -U0 --no-color | grep -a '^+' | grep -a -v '^+++' | grep -a -n -i -E -f "$PAT" | head -20)
if [ -n "$hits" ]; then echo "leak_check: private identifier in staged lines:" >&2; echo "$hits" >&2; bad=1; fi
# 2. file names
names=$(git -C "$REPO" diff --cached --name-only --diff-filter=AM)
nhits=$(echo "$names" | grep -i -E -f "$PAT" | head)
if [ -n "$nhits" ]; then echo "leak_check: private identifier in a file name:" >&2; echo "$nhits" >&2; bad=1; fi
# 3. size and type
while IFS= read -r f; do
  [ -n "$f" ] && [ -f "$REPO/$f" ] || continue
  sz=$(stat -c %s "$REPO/$f")
  if [ "$sz" -gt 3000000 ]; then echo "leak_check: $f is $sz bytes (limit 3 MB)" >&2; bad=1; fi
  case "$f" in *.npz|*.npy|*.pt|*.pth|*.pkl|*.safetensors|*.parquet|*.mp4|*.h5|*.bin)
    echo "leak_check: $f is a data / model file" >&2; bad=1;; esac
done <<< "$names"
exit $bad
