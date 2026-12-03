#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Git checkpoint of the run directory (rules of the researcher: DECISIONS.md, 2026-11-20, "git is yours to run").
#   bash scripts/git_checkpoint.sh "message"      -> commits everything trackable on the current branch, pushes it to
#                                                    origin, prints the short commit hash on the last line
#   NOPUSH=1 bash scripts/git_checkpoint.sh "…"   -> commit only
# Run it BEFORE every experiment (campaign, training pool, rebuild stage, method variant) and record the printed
# hash in the journal line of the launch and, when the experiment is finished, in results.tsv.
# Guarantees: the only remote is the origin named below (anything else: refuse); never a force-push; nothing above
# 50 MB is committed (and, as a habit of this run, nothing above 5 MB); works from the main checkout and from a
# worktree under worktrees/; calls are serialised with a lock, so several agents may call it.
set -u
ORIGIN_URL="${ACTPROBE_GIT_ORIGIN:-}"   # [release] the private remote of the original run was removed; set your own
MAIN=${ACTPROBE_AUDIT_ROOT}
TOP=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "[git_checkpoint] not inside the repository" >&2; exit 1; }
case "$TOP" in "$MAIN"|"$MAIN"/worktrees/*) ;; *) echo "[git_checkpoint] REFUSED: $TOP is not this run's repository" >&2; exit 1;; esac
cd "$TOP" || exit 1
for r in $(git remote); do
  [ "$r" = "origin" ] && [ "$(git remote get-url origin)" = "$ORIGIN_URL" ] && [ "$(git remote get-url --push origin)" = "$ORIGIN_URL" ] \
    || { echo "[git_checkpoint] REFUSED: unexpected remote '$r' ($(git remote get-url "$r" 2>/dev/null)); only origin = $ORIGIN_URL is allowed" >&2; exit 1; }
done
msg=${1:?usage: git_checkpoint.sh "message"}
exec 9> "$MAIN/.git/ap_checkpoint.lock"
flock -w 300 9 || { echo "[git_checkpoint] could not get the lock" >&2; exit 1; }
git add -A . > /dev/null 2>&1
if [ "$TOP" = "$MAIN" ]; then
  # small result tables and scratch text (ignored directories; selected by type, depth and size)
  python3 scripts/git_select.py > "$MAIN/.git/ap_selected.txt" 2> /dev/null
  [ -s "$MAIN/.git/ap_selected.txt" ] && git add -f --pathspec-from-file="$MAIN/.git/ap_selected.txt" > /dev/null 2>&1
fi
# size limit: nothing above 5 MB (the researcher's hard limit is 50 MB)
git diff --cached --name-only -z | while IFS= read -r -d '' f; do
  if [ -f "$f" ] && [ "$(stat -c %s "$f")" -gt 5000000 ]; then git reset -q -- "$f"; echo "[git_checkpoint] not committed (over 5 MB): $f" >&2; fi
done
if git diff --cached --quiet; then
  echo "[git_checkpoint] nothing to commit" >&2
else
  git commit -q -m "$msg" || { echo "[git_checkpoint] commit failed" >&2; exit 1; }
fi
if [ "${NOPUSH:-0}" != "1" ] && [ "$(git remote)" = "origin" ]; then
  br=$(git rev-parse --abbrev-ref HEAD)
  if [ "$br" != "HEAD" ]; then
    GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20" timeout 120 git push -q -u origin "$br" > "$MAIN/.git/ap_last_push.log" 2>&1 \
      || echo "[git_checkpoint] WARNING: push of $br failed (commit is local; see .git/ap_last_push.log); it will go out with the next successful push" >&2
  fi
fi
git rev-parse --short HEAD
