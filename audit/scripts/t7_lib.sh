#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] shared functions for the campaign-7 / -8 waiters (sourced). Rules (lead decision 2026-11-19 ~11:00):
#   GPU 1 ONLY (GPU 0 not used at all for campaigns 7 / 8 or their validation).
#   campaign workers only when campaign 5 has ended (no tmux ap-roll-campaign5): up to 5 workers while the pi0.5
#   campaign-6 session exists, 6 when it has gone; every worker start: memory guard MIN_FREE_MIB=7000 (2.6 GB + 4 GB
#   reserve + margin) under a per-GPU start lock (t7_worker_loop.sh), so >= 4 GB stay free;
#   at most 6 of our SmolVLA workers on campaigns 7 + 8 (campaign 8 only after campaign 7's session has ended).
RUN=${ACTPROBE_AUDIT_ROOT}
GPU=1
jn() { echo "[exp-T7] $(date '+%Y-%m-%d %H:%M') $*" >> $RUN/JOURNAL.md; }
log() { echo "[$(date '+%F %T')] $*"; }
free_mib() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $1 2>/dev/null | tr -d ' '; }
has_sess() { tmux has-session -t "$1" 2>/dev/null; }
# add_workers <name> <module> <launch> <w...>: windows in tmux ap-roll-<name> on GPU 1
add_workers() {
  local NAME=$1 MOD=$2 L=$3; shift 3
  local CAMP=$RUN/data/smolvla_nominal/$NAME SESS=ap-roll-$NAME
  mkdir -p $RUN/logs/rollout
  for w in "$@"; do
    local LOG=$RUN/logs/rollout/campaign_${NAME}_${w}.log
    local C="MIN_FREE_MIB=7000 bash $RUN/scripts/t7_worker_loop.sh $CAMP $w $GPU $L $MOD >> $LOG 2>&1"
    if has_sess $SESS; then tmux new-window -t $SESS -n $w "$C"; else tmux new-session -d -s $SESS -n $w "$C"; fi
    echo "$L add worker $w:$GPU module=$MOD (t7_lib.sh add_workers)" >> $CAMP/launches.txt
    log "added worker $w on GPU $GPU to $SESS (log $LOG; starts serialised by the memory guard / start lock)"
    sleep 5
  done
}
# run_slots <name> <module> <preset> <deadline_epoch>
run_slots() {
  local NAME=$1 MOD=$2 PRESET=$3 DEADLINE=$4
  local CAMP=$RUN/data/smolvla_nominal/$NAME
  ( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1; cd $RUN
    python -m $MOD plan --campaign $CAMP --preset $PRESET 2>&1 | grep -v "WARNING\|\[info\]" ) || return 1
  local L=$(date +%Y%m%d-%H%M%S) n=0 last=0
  echo "$L start (t7 waiter) module=$MOD preset=$PRESET" >> $CAMP/launches.txt
  log "$NAME: launch id $L"
  local WS=(w0 w1 w2 w3 w4 w5)
  while true; do
    if python3 $RUN/scripts/t7_campaign_done.py $CAMP >/dev/null; then log "$NAME complete"; return 0; fi
    [ -e $CAMP/STOP ] && { log "$NAME: STOP file -> waiter stops adding workers"; return 0; }
    if ! has_sess ap-roll-campaign5; then
      local target=5; has_sess ap-pi05-campaign6 || target=6
      if [ $n -lt $target ]; then
        add_workers $NAME $MOD $L "${WS[@]:$n:$((target - n))}"
        jn "$NAME: workers ${WS[*]:$n:$((target - n))} added on GPU 1 (tmux ap-roll-$NAME, launch $L; total $target; each start waits for >= 7000 MiB free)"
        n=$target
      fi
      [ $n -ge 6 ] && { log "$NAME: 6 workers -> waiter done"; return 0; }
    fi
    if [ $(date +%s) -ge $DEADLINE ]; then jn "$NAME waiter: gave up after 16 h ($n workers added)"; return 2; fi
    [ $(( $(date +%s) - last )) -ge 1800 ] && { log "$NAME: $n workers; campaign5 session $(has_sess ap-roll-campaign5 && echo present || echo gone), pi05 session $(has_sess ap-pi05-campaign6 && echo present || echo gone)"; last=$(date +%s); }
    sleep 60
  done
}
