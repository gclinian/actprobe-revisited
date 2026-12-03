#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-R2] Waiter: add workers w2 (GPU 0) and w3 (GPU 1) to the RUNNING campaign2 once tmux session ap-rl-train is
# gone (or at DEADLINE regardless), then exit. Run in tmux ap-roll2-scale; log logs/rollout/roll2_scale.log.
# Safety: the new workers join with the SAME launch id as the running ones (last line of launches.txt). Queue.next_unit
# treats every unit claimed in the current launch as taken, so w2/w3 only claim unclaimed units; recover_orphans only
# looks at claims of the worker's own name (w2/w3 have none). A NEW launch id would NOT be safe: units claimed by w0/w1
# but not finished would count as free for the new launch and be run twice concurrently.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
NAME=campaign2
CAMP=$RUN_DIR/data/smolvla_nominal/$NAME
SESS=ap-roll-$NAME
DEADLINE=${DEADLINE:-12:30}       # add anyway at this time if ap-rl-train still exists
MEM_DEADLINE=${MEM_DEADLINE:-13:30} # give up if the GPUs never have room by then
MIN_FREE_MB=${MIN_FREE_MB:-5000}
NEW="w2:0 w3:1"
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-R2] $*" >> $RUN_DIR/JOURNAL.md; }
now_ge() { [ "$(date +%H%M)" -ge "$(echo $1 | tr -d :)" ]; }
log "waiter start: waiting for ap-rl-train to end (deadline $DEADLINE), then add [$NEW] to $SESS"
while true; do
  if ! tmux has-session -t $SESS 2>/dev/null; then log "$SESS not running -> nothing to scale, exit"; jr "roll2_scale: $SESS gone before scale-up, no workers added"; exit 0; fi
  if [ -e $CAMP/STOP ]; then log "STOP file present -> exit without adding"; jr "roll2_scale: STOP present, no workers added"; exit 0; fi
  if ! tmux has-session -t ap-rl-train 2>/dev/null; then log "ap-rl-train gone"; WHY="ap-rl-train ended"; break; fi
  if now_ge $DEADLINE; then log "deadline $DEADLINE reached, ap-rl-train still running"; WHY="deadline $DEADLINE (ap-rl-train still running)"; break; fi
  sleep 60
done
LAUNCH=$(tail -n 1 $CAMP/launches.txt | awk '{print $1}')
[ -n "$LAUNCH" ] || { log "no launch id found -> exit"; jr "roll2_scale: no launch id, no workers added"; exit 1; }
for wg in $NEW; do
  w=${wg%%:*}; g=${wg##*:}
  if tmux list-windows -t $SESS -F '#W' | grep -qx $w; then log "window $w already exists -> skip"; continue; fi
  while true; do
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $g | tr -d ' ')
    [ "$free" -ge "$MIN_FREE_MB" ] && break
    if now_ge $MEM_DEADLINE; then log "GPU $g free ${free} MiB < $MIN_FREE_MB at $MEM_DEADLINE -> not adding $w"; jr "roll2_scale: GPU $g never had ${MIN_FREE_MB} MiB free, $w NOT added"; continue 2; fi
    log "GPU $g free ${free} MiB < $MIN_FREE_MB, waiting"; sleep 60
  done
  tmux has-session -t $SESS 2>/dev/null || { log "$SESS vanished -> exit"; exit 0; }
  [ -e $CAMP/STOP ] && { log "STOP appeared -> exit"; exit 0; }
  LOG=$RUN_DIR/logs/rollout/campaign_${NAME}_${w}.log
  tmux new-window -t $SESS -n $w "bash $RUN_DIR/src/aprollout/worker_loop.sh $CAMP $w $g $LAUNCH >> $LOG 2>&1"
  echo "$LAUNCH add workers=[$wg] (roll2_scale.sh, same launch id)" >> $CAMP/launches.txt
  log "added $w on GPU $g (launch $LAUNCH, GPU free before ${free} MiB), log $LOG"
  sleep 30
done
nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader
jr "roll2_scale: $WHY -> added workers to $SESS with same launch id $LAUNCH: $(tmux list-windows -t $SESS -F '#W' | tr '\n' ' ')"
log "waiter done"
