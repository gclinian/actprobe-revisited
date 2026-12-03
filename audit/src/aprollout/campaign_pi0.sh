#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# pi0 nominal LIBERO-10 campaign control (= campaign.sh for aprollout.rollout_pi0; campaigns under data/pi0_nominal).
#   campaign_pi0.sh start  [name=campaign3] [preset=pi0_l10]  create plan (if missing) + launch workers in tmux ap-pi0-<name>
#   campaign_pi0.sh resume [name] [preset]   same as start (plan must match; finished/crashed episodes are skipped)
#   campaign_pi0.sh stop   [name]            graceful: touch STOP, workers exit after their current episode
#   campaign_pi0.sh kill   [name]            immediate: kill the tmux session (running episodes are re-run on resume)
#   campaign_pi0.sh status [name]            = src/aprollout/status_pi0.sh
# Env: WORKERS="w0:0 w1:1" (name:gpu[:min_free_mib], default one worker per GPU; at most ONE pi0 worker per GPU);
#      MAX_RESTARTS (default 30), MIN_FREE_MIB (default 12800) passed to worker_loop_pi0.sh (memory guard before every start);
#      DRY_RUN=1: run the plan check, print the launch id and the exact tmux commands, create/write nothing else;
#      PLAN_ARGS: extra plan arguments (preset subset: PLAN_ARGS="--src <campaign> --keys k1,k2");
#      CAMP_ROOT (default data/pi0_nominal), LOG_DIR (default logs/rollout): only for tests in scratch/.
# To ADD a worker to a running launch, use the SAME launch id (last line of launches.txt), never a new start: see
# scripts/pi0_campaign_waiter.sh. pi0 needs ~11.7 GB GPU memory per worker (bf16, 6 rows).
set -e
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
CMD=${1:-status}; NAME=${2:-campaign3}; PRESET=${3:-pi0_l10}
CAMP_ROOT=${CAMP_ROOT:-$RUN_DIR/data/pi0_nominal}
LOG_DIR=${LOG_DIR:-$RUN_DIR/logs/rollout}
CAMP=$CAMP_ROOT/$NAME
SESS=ap-pi0-$NAME
WORKERS=${WORKERS:-"w0:0 w1:1"}
case $CMD in
  start|resume)
    if tmux has-session -t "=$SESS" 2>/dev/null; then echo "tmux session $SESS already running"; exit 1; fi
    gpus=$(for wg in $WORKERS; do g=${wg#*:}; echo ${g%%:*}; done | sort | uniq -d)   # lead 2026-11-21: gpu = second field of name:gpu[:min_free_mib]
    if [ -n "$gpus" ]; then echo "refusing: more than one pi0 worker on GPU(s) $gpus"; exit 1; fi
    mkdir -p $LOG_DIR
    # [exp-G0P] GPU 0 is broken (DECISIONS.md 2026-11-19): every worker must be on GPU 1; the plan step is a CPU job
    for wg in $WORKERS; do g=${wg#*:}; g=${g%%:*}
      ( export CUDA_VISIBLE_DEVICES=$g MUJOCO_EGL_DEVICE_ID=$g; source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh ) || { echo "refusing: worker $wg is not on GPU 1"; exit 97; }
    done
    ( export CUDA_VISIBLE_DEVICES=""; GPU1_GUARD_CUDA=0 GPU1_GUARD_RENDER=0 source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh; source $RUN_DIR/env_rollout.sh; cd $RUN_DIR; HF_HUB_OFFLINE=1 python -m aprollout.rollout_pi0 plan \
        --campaign $CAMP --preset $PRESET ${PLAN_ARGS:-} 2>&1 | grep -v "WARNING\|\[info\]" )
    [ -s $CAMP/plan.jsonl ] || { echo "plan missing after plan step"; exit 1; }
    LAUNCH=$(date +%Y%m%d-%H%M%S)
    if [ "${DRY_RUN:-0}" = 1 ]; then
      echo "DRY_RUN: would rm -f $CAMP/STOP; append '$LAUNCH $CMD workers=[$WORKERS]' to $CAMP/launches.txt"
    else
      rm -f $CAMP/STOP
      echo "$LAUNCH $CMD workers=[$WORKERS]" >> $CAMP/launches.txt
    fi
    first=1
    for wg in $WORKERS; do
      w=${wg%%:*}; rest=${wg#*:}; g=${rest%%:*}; mf=${MIN_FREE_MIB:-12800}; [ "$rest" != "$g" ] && mf=${rest#*:}   # lead 2026-11-21: name:gpu[:min_free_mib] as campaign_pi05.sh (the chain passed w0:1:15000 and the last field was taken as the GPU; the guard refused it)
      LOG=$LOG_DIR/pi0_${NAME}_${w}.log
      C="MAX_RESTARTS=${MAX_RESTARTS:-30} MIN_FREE_MIB=$mf bash $RUN_DIR/src/aprollout/worker_loop_pi0.sh $CAMP $w $g $LAUNCH >> $LOG 2>&1"
      if [ "${DRY_RUN:-0}" = 1 ]; then
        if [ $first = 1 ]; then echo "DRY_RUN: tmux new-session -d -s $SESS -n $w \"$C\""; first=0
        else echo "DRY_RUN: tmux new-window -t $SESS -n $w \"$C\""; fi
        continue
      fi
      if [ $first = 1 ]; then tmux new-session -d -s $SESS -n $w "$C"; first=0; else tmux new-window -t "=$SESS:" -n $w "$C"; fi
      sleep 60   # stagger model loading (7 GB checkpoint over NFS)
    done
    [ "${DRY_RUN:-0}" = 1 ] && { echo "DRY_RUN done (nothing launched)"; exit 0; }
    echo "launched $SESS (launch $LAUNCH), logs $LOG_DIR/pi0_${NAME}_<worker>.log" ;;
  stop) touch $CAMP/STOP; echo "STOP requested: workers exit after their current episode (check: tmux ls | grep $SESS)" ;;
  kill) tmux kill-session -t "=$SESS" && echo "killed $SESS" ;;
  status) bash $RUN_DIR/src/aprollout/status_pi0.sh $NAME ;;
  *) echo "unknown command $CMD"; exit 1 ;;
esac
