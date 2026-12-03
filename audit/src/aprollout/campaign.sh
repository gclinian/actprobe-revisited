#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# SmolVLA nominal LIBERO campaign control.
#   campaign.sh start  [name] [preset]   create plan (if missing) + launch 4 workers (2 per GPU) in tmux ap-roll-<name>
#   campaign.sh resume [name]            same as start (plan must match; finished/crashed episodes are skipped)
#   campaign.sh stop   [name]            graceful: touch STOP, workers exit after their current episode
#   campaign.sh kill   [name]            immediate: kill the tmux session (running episodes are re-run on resume)
#   campaign.sh status [name]            = src/aprollout/status.sh
# Env: WORKERS="w0:1 w1:1 w2:1 w3:1" (name:gpu) to override the worker/GPU layout.
#      ROLLOUT_MODULE=aprollout.rollout_perturb for campaign 4 (presets perturb_*); default aprollout.rollout_nominal.
#      ROLLOUT_MODULE=aprollout.rollout_replan for campaign 5 (presets replan5_l10, replan5_validate, replan10_validate).
#      MIN_FREE_MIB: optional GPU memory guard passed to worker_loop.sh (wait before every worker start until the GPU
#      has >= MIN_FREE_MIB free); unset = no guard (behaviour of earlier launches). No DRY_RUN mode in this script.
set -e
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
CMD=${1:-status}; NAME=${2:-campaign1}; PRESET=${3:-campaign}
CAMP=$RUN_DIR/data/smolvla_nominal/$NAME
SESS=ap-roll-$NAME
WORKERS=${WORKERS:-"w0:1 w1:1 w2:1 w3:1"}  # GPU 1 only: GPU 0 is broken (DECISIONS.md); worker_loop.sh refuses GPU 0
MODULE=${ROLLOUT_MODULE:-aprollout.rollout_nominal}
case $CMD in
  start|resume)
    if tmux has-session -t $SESS 2>/dev/null; then echo "tmux session $SESS already running"; exit 1; fi
    mkdir -p $RUN_DIR/logs/rollout
    ( source $RUN_DIR/env_rollout.sh; cd $RUN_DIR; HF_HUB_OFFLINE=1 python -m $MODULE plan \
        --campaign $CAMP --preset $PRESET 2>&1 | grep -v "WARNING\|\[info\]" )
    rm -f $CAMP/STOP
    LAUNCH=$(date +%Y%m%d-%H%M%S)
    echo "$LAUNCH $CMD workers=[$WORKERS] module=$MODULE" >> $CAMP/launches.txt
    first=1
    for wg in $WORKERS; do
      w=${wg%%:*}; g=${wg##*:}
      LOG=$RUN_DIR/logs/rollout/campaign_${NAME}_${w}.log
      C="ROLLOUT_MODULE=$MODULE MIN_FREE_MIB=${MIN_FREE_MIB:-} bash $RUN_DIR/src/aprollout/worker_loop.sh $CAMP $w $g $LAUNCH >> $LOG 2>&1"
      if [ $first = 1 ]; then tmux new-session -d -s $SESS -n $w "$C"; first=0; else tmux new-window -t $SESS -n $w "$C"; fi
      sleep 20   # stagger model loading
    done
    echo "launched $SESS (launch $LAUNCH), logs $RUN_DIR/logs/rollout/campaign_${NAME}_<worker>.log" ;;
  stop) touch $CAMP/STOP; echo "STOP requested: workers exit after their current episode (check: tmux ls | grep $SESS)" ;;
  kill) tmux kill-session -t $SESS && echo "killed $SESS" ;;
  status) bash $RUN_DIR/src/aprollout/status.sh $NAME ;;
  *) echo "unknown command $CMD"; exit 1 ;;
esac
