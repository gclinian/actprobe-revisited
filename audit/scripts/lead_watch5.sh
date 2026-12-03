#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Lead's read-only watcher for the end of round 4: prints one line whenever the coarse state of the running jobs
# changes. Reads record counts and tmux session names only; changes nothing.
cd ${ACTPROBE_AUDIT_ROOT} || exit 1
prev=""
while true; do
  p0=0; p0c=0
  if [ -f data/pi0_nominal/campaign3b/episodes.jsonl ]; then
    p0=$(wc -l < data/pi0_nominal/campaign3b/episodes.jsonl)
    p0c=$(grep -c '"error": "' data/pi0_nominal/campaign3b/episodes.jsonl)
  fi
  p0q=$(( p0 / 100 * 100 ))
  tp=gone
  if tmux has-session -t ap-pi0-campaign3b 2>/dev/null; then tp=up; fi
  c4=0; c4c=0
  if [ -f data/smolvla_nominal/campaign4/episodes.jsonl ]; then
    c4=$(wc -l < data/smolvla_nominal/campaign4/episodes.jsonl)
    c4c=$(grep -c '"error": "' data/smolvla_nominal/campaign4/episodes.jsonl)
  fi
  c4q=$(( c4 / 250 * 250 ))
  t4=gone
  if tmux has-session -t ap-roll-campaign4 2>/dev/null; then t4=up; fi
  sw=$(ls results/safe_own/sweep_mlp 2>/dev/null | wc -l)
  swq=$(( sw / 12 * 12 ))
  ts=gone
  if tmux has-session -t ap-safe-sweep 2>/dev/null; then ts=up; fi
  cur="pi0 campaign3b=${p0q}+ of 1500, errors $p0c (tmux $tp) | campaign4=${c4q}+ of 2500, errors $c4c (tmux $t4) | SAFE sweep dirs=${swq}+ (tmux $ts)"
  if [ "$cur" != "$prev" ]; then
    echo "$(date '+%H:%M') $cur"
    prev="$cur"
  fi
  sleep 60
done
