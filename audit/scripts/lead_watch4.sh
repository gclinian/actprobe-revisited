#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Lead's read-only watcher for round 4: prints one line whenever the coarse state of the running jobs changes.
# Reads marker files, record counts and tmux session names only; changes nothing.
cd ${ACTPROBE_AUDIT_ROOT} || exit 1
prev=""
while true; do
  c=$(wc -l < data/smolvla_nominal/campaign2/episodes.jsonl 2>/dev/null)
  c=${c:-0}
  cq=$(( c / 250 * 250 ))
  if [ "$c" -ge 2000 ]; then camp="done"; else camp="${cq}+ of 2000"; fi
  tc=gone
  if tmux has-session -t ap-roll-campaign2 2>/dev/null; then tc=up; fi
  m1=no; m2=no
  if [ -f results/own/audit/MILESTONE_all40_L10 ]; then m1=yes; fi
  if [ -f results/own/audit/MILESTONE_final ]; then m2=yes; fi
  nfail=0
  if [ -f logs/own_audit/launch.log ]; then nfail=$(grep -c 'FAIL' logs/own_audit/launch.log); fi
  nd=0
  if [ -f logs/own_audit/launch.log ]; then nd=$(grep -c 'DONE' logs/own_audit/launch.log); fi
  ndq=$(( nd / 50 * 50 ))
  ta=gone
  if tmux has-session -t ap-own-audit-final 2>/dev/null; then ta=up; fi
  p0=0; p0c=0
  if [ -f data/pi0_nominal/campaign3b/episodes.jsonl ]; then
    p0=$(wc -l < data/pi0_nominal/campaign3b/episodes.jsonl)
    p0c=$(grep -c '"error": "' data/pi0_nominal/campaign3b/episodes.jsonl)
  fi
  p0q=$(( p0 / 100 * 100 ))
  tp=gone
  if tmux has-session -t ap-pi0-campaign3b 2>/dev/null; then tp=up; fi
  cur="campaign2=$camp (tmux $tc) | pi0 campaign3b=${p0q}+ of 1500, records with error $p0c (tmux $tp) | audit final=$m2"
  if [ "$cur" != "$prev" ]; then
    echo "$(date '+%H:%M') $cur"
    prev="$cur"
  fi
  sleep 60
done
