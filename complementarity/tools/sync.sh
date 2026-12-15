#!/usr/bin/env bash
# Commit the given paths, push to GitHub and update the mirror checkout on the servers' shared disk.
#
#   bash complementarity/tools/sync.sh "<commit message>" <path> [<path> ...]
#   bash complementarity/tools/sync.sh --mirror-only          # only update the mirror
#
# Rules this script enforces:
#   - one writer at a time (a lock in .git), so several agents can call it from the same checkout;
#   - only the paths given are staged (never "git add -A");
#   - the staged changes pass complementarity/tools/leak_check.sh;
#   - the mirror is updated with "git pull --ff-only": nobody commits in the mirror.
# Private settings: complementarity/local/hosts.env (NAS_HOST, NAS_REPO) and commit_trailer.txt.
set -euo pipefail
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$REPO"
CFG=$REPO/complementarity/local/hosts.env
# shellcheck disable=SC1090
[ -f "$CFG" ] && source "$CFG"
exec 9>"$REPO/.git/comp_sync.lock"
flock -w 900 9 || { echo "sync: could not get the lock" >&2; exit 4; }

mirror() {
  if [ -n "${NAS_HOST:-}" ] && [ -n "${NAS_REPO:-}" ]; then
    timeout 120 ssh -o BatchMode=yes -o ConnectTimeout=10 "$NAS_HOST" "cd '$NAS_REPO' && git pull -q --ff-only && git log --oneline -1" \
      || echo "sync: WARNING mirror not updated" >&2
  fi
}

if [ "${1:-}" = "--mirror-only" ]; then mirror; exit 0; fi
msg=${1:?commit message}; shift
[ $# -gt 0 ] || { echo "sync: give the paths to commit" >&2; exit 2; }
git add -- "$@"
if git diff --cached --quiet; then
  echo "sync: nothing to commit for: $*"
else
  if ! bash "$REPO/complementarity/tools/leak_check.sh"; then
    git reset -q -- "$@"
    echo "sync: commit refused; fix the lines above and call again" >&2
    exit 3
  fi
  trailer=$REPO/complementarity/local/commit_trailer.txt
  if [ -s "$trailer" ]; then git commit -q -m "$msg" -m "$(cat "$trailer")"; else git commit -q -m "$msg"; fi
  echo "sync: committed $(git log --oneline -1)"
fi
git fetch -q origin main
if ! git merge-base --is-ancestor origin/main HEAD; then
  echo "sync: origin/main has new commits; rebasing"
  git pull -q --rebase --autostash origin main
fi
git push -q origin HEAD:main
echo "sync: pushed $(git log --oneline -1)"
mirror
