#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Lead's read-only watcher: prints one line whenever the state of the round-3 jobs changes.
# Reads marker files, log tails and tmux session names only; changes nothing.
cd ${ACTPROBE_AUDIT_ROOT} || exit 1
prev=""
while true; do
  c=$(wc -l < data/smolvla_nominal/campaign1/episodes.jsonl 2>/dev/null)
  c=${c:-0}
  if [ "$c" -ge 4000 ]; then camp=done; else camp=running; fi
  e=running
  if [ -f logs/runlevel/PIPELINE_DONE ]; then e=DONE; fi
  if [ -f logs/runlevel/PIPELINE_FAILED ]; then e=FAILED; fi
  m1=no; m2=no
  if [ -f results/own/audit/MILESTONE_all40_L10 ]; then m1=yes; fi
  if [ -f results/own/audit/MILESTONE_final ]; then m2=yes; fi
  al=$(ls -t logs/own_audit/pipeline_*.log 2>/dev/null | head -n 1)
  astep=""; aerr=0
  if [ -n "$al" ]; then
    astep=$(grep -E '^\[20' "$al" | tail -n 1 | cut -c1-90)
    aerr=$(grep -c -E 'Traceback|Error' "$al")
  fi
  ta=gone; tt=gone; te=gone
  if tmux has-session -t ap-own-audit-final 2>/dev/null; then ta=up; fi
  if tmux has-session -t ap-own-types-wait 2>/dev/null; then tt=up; fi
  if tmux has-session -t ap-rl-train 2>/dev/null; then te=up; fi
  cur="campaign=$camp | E=$e (tmux $te) | audit: all40+L10=$m1 final=$m2 tmux=$ta errs=$aerr step=[$astep] | types tmux=$tt"
  if [ "$cur" != "$prev" ]; then
    echo "$(date '+%H:%M') $cur"
    prev="$cur"
  fi
  sleep 60
done
