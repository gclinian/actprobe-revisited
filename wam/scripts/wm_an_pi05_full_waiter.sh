#!/usr/bin/env bash
# [exp-an] Waiter + full analysis chain for the COMPLETE good-GPU pi0.5 set (tag pi05_full). CPU only.
# Run in tmux wm-an-pi05full, log logs/an_pi05_full.log:
#   tmux new -d -s wm-an-pi05full "bash scripts/wm_an_pi05_full_waiter.sh >> $WM_LOGS/an_pi05_full.log 2>&1"
# Resume the chain at a step (no waiting, no rebuild; same lock):  ... wm_an_pi05_full_waiter.sh --resume <step>
#   steps: features report signals disagreement transfers protocolB protocolA windowcheck final tcemotion
# 1. every 60 s: scripts/wm_an_build_pi05_full.py status (all 903 keys of campaign6_gpu1/keys_to_run.txt have a last
#    record with error empty and success set, episode file present with size == file_bytes; partial last line ignored);
#    deadline 2026-11-21 12:00 local -> writes logs/an_pi05_full_TIMEOUT and stops without analysing.
# 2. then 2 more minutes, then the list is rebuilt with every inclusion check; any failure -> logs/an_pi05_full_CHECKFAIL.txt
#    and stop before the analysis.
# 3. chain (under the heavy lock shared with wm_an_campaign.sh, so that at most one 8-worker analysis runs at a time):
#    features (env7, env6) -> completeness / policy -> signals -> disagreement -> transfers INTO pi05_full -> in-domain
#    protocol B (all 1,500) and A (seed-0 cohort, 50 per task) -> window check -> wm_an_final.py (matrix included)
#    -> wm_an_tce_motion.py with all tags.
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
PY="$WM_RUN/env_ap/bin/python -W ignore"
DEADLINE=$(date -d "2026-11-21 12:00" +%s)
say() { echo "[$(date '+%Y-%m-%d %H:%M %Z')] $*"; }
RESUME=""
if [ "${1:-}" = "--resume" ]; then RESUME="$2"; fi     # resume the chain at step RESUME (no waiting, no rebuild)
if [ -z "$RESUME" ]; then
say "waiter armed: polling every 60 s for the 903 re-runs (deadline 2026-11-21 12:00)"
while true; do
  if $PY scripts/wm_an_build_pi05_full.py status; then break; fi
  if [ "$(date +%s)" -ge "$DEADLINE" ]; then
    say "TIMEOUT: set not complete by 2026-11-21 12:00; no analysis"
    date '+%Y-%m-%d %H:%M %Z' > "$WM_LOGS/an_pi05_full_TIMEOUT"
    exit 3
  fi
  sleep 60
done
say "re-run complete; waiting 2 more minutes"
sleep 120
say "rebuilding the list with all inclusion checks"
$PY scripts/wm_an_build_pi05_full.py build; rc=$?
if [ $rc -ne 0 ]; then
  if [ -f "$WM_RUN/data/an/pi05_full/checkfail.txt" ]; then
    cp "$WM_RUN/data/an/pi05_full/checkfail.txt" "$WM_LOGS/an_pi05_full_CHECKFAIL.txt"
    say "CHECKFAIL: inclusion checks failed -> logs/an_pi05_full_CHECKFAIL.txt; no analysis"
  else
    say "list not complete although the re-run looked finished (build exit $rc); no analysis"
    echo "build exit $rc: not complete" > "$WM_LOGS/an_pi05_full_CHECKFAIL.txt"
  fi
  exit 2
fi
fi
mkdir -p "$WM_RUN/data/an/locks"
exec 9>"$WM_RUN/data/an/locks/heavy.lock"
say "waiting for the heavy-analysis lock (shared with wm_an_campaign.sh)"
flock 9
say "lock acquired; chain starts"
t0=$(date +%s)
run() { say "-> $*"; "$@" || { say "FAILED: $*"; exit 4; }; }
SKIP=0; [ -n "$RESUME" ] && SKIP=1
step() { if [ "$SKIP" = 1 ] && [ "$1" != "$RESUME" ]; then say "skip step $1 (resume at $RESUME)"; return 1; fi; SKIP=0; say "== step $1"; return 0; }
[ -n "$RESUME" ] && say "RESUME at step $RESUME"
if step features; then run $PY scripts/wm_an_features.py pi05_full; run $PY scripts/wm_an_features.py pi05_full_env6; fi
if step report; then for st in completeness policy indomain-check; do run $PY scripts/wm_an_report.py pi05_full --stage $st; done; fi
if step signals; then for t in pi05_full pi05_full_env6; do run $PY scripts/wm_an_signals.py $t; done; fi
step disagreement && run $PY scripts/wm_an_disagreement.py pi05_full
if step transfers; then
  for s in pi0_bundled pi0_released smolvla_lw; do run $PY scripts/wm_an_transfer.py $s pi05_full --workers 8; done
  run $PY scripts/wm_an_transfer.py smolvla_lw_env6 pi05_full_env6 --workers 8
fi
step protocolB && run $PY scripts/wm_an_run.py pi05_full --protocol B --workers 8
step protocolA && run $PY scripts/wm_an_run.py pi05_full --protocol A --workers 8
step windowcheck && run $PY scripts/wm_an_window_check.py pi05_full
step final && run $PY scripts/wm_an_final.py
step tcemotion || exit 0
TAGS="smolvla_lw smS_env7 lwL_env7 c3A_env7 pi0_released pi05_full"
[ -f "$WM_RUN/data/an/features/c3B_env7/meta.json" ] && TAGS="$TAGS c3B_env7"
run $PY scripts/wm_an_tce_motion.py $TAGS
say "CHAIN_DONE wall $(( $(date +%s)-t0 )) s"
