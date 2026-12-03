#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] pi0.5 nominal LIBERO-10 campaign control (= campaign_pi0.sh for aprollout.rollout_pi05; campaigns under
# data/pi05_nominal, tmux ap-pi05-<name>, logs logs/rollout/pi05_<name>_<worker>.log).
#   campaign_pi05.sh start  [name=campaign6] [preset=pi05_l10_lean]  create plan (if missing) + launch workers
#   campaign_pi05.sh resume [name] [preset]   same as start (plan must match; finished/crashed episodes are skipped)
#   campaign_pi05.sh add    [name] [preset]   add the WORKERS to the RUNNING session with the SAME launch id (last
#                                             line of launches.txt; a new launch id would re-run in-progress units)
#   campaign_pi05.sh stop   [name]            graceful: touch STOP, workers exit after their current episode
#   campaign_pi05.sh kill   [name]            immediate: kill the tmux session (running episodes are re-run on resume)
#   campaign_pi05.sh status [name]            = src/aprollout/status_pi05.sh
# Env: WORKERS="w0:0 w1:1" (name:gpu[:min_free_mib]; at most ONE pi0.5 worker per GPU, also counted against pi0.5
#      worker processes already running on that GPU); MIN_FREE_MIB (default 14336) = memory guard of worker_loop_pi05.sh
#      for workers without their own value; WAIT_NO_SESS (regex, optional; worker_loop waits while a tmux session
#      ^WAIT_NO_SESS exists, e.g. 'ap-pi0diag-' for GPU 0); MAX_RESTARTS (30);
#      DRY_RUN=1: plan check only on an existing plan (never writes into the campaign dir), print the tmux commands;
#      PLAN_ARGS: extra plan arguments (subset: PLAN_ARGS="--src <campaign> --keys k1,k2");
#      CAMP_ROOT (default data/pi05_nominal), LOG_DIR (default logs/rollout): only for tests in scratch/.
set -e
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
CMD=${1:-status}; NAME=${2:-campaign6}; PRESET=${3:-pi05_l10_lean}
CAMP_ROOT=${CAMP_ROOT:-$RUN_DIR/data/pi05_nominal}
LOG_DIR=${LOG_DIR:-$RUN_DIR/logs/rollout}
CAMP=$CAMP_ROOT/$NAME
SESS=ap-pi05-$NAME
WORKERS=${WORKERS:-"w0:0 w1:1"}
busy_on_gpu() {  # number of pi0.5 worker processes (python) or worker loops of this user bound to GPU $1
  local g=$1 c=0 p
  for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi05 worker" || true); do
    [ "$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')" = "$g" ] && c=$((c + 1))
  done
  c=$((c + $(pgrep -u $(id -u) -af "bash .*worker_loop_pi05.sh " | awk -v g=$g '{for (i=1;i<=NF;i++) if ($i ~ /worker_loop_pi05.sh$/) {if ($(i+3)==g) n++}} END {print n+0}')))
  echo $c
}
case $CMD in
  start|resume|add)
    if [ $CMD = add ]; then
      tmux has-session -t "=$SESS" 2>/dev/null || { echo "add: session $SESS not running"; exit 1; }
    elif tmux has-session -t "=$SESS" 2>/dev/null; then echo "tmux session $SESS already running (use add)"; exit 1; fi
    gpus=$(for wg in $WORKERS; do g=${wg#*:}; echo ${g%%:*}; done | sort | uniq -d)
    if [ -n "$gpus" ]; then echo "refusing: more than one pi0.5 worker on GPU(s) $gpus"; exit 1; fi
    for wg in $WORKERS; do g=${wg#*:}; g=${g%%:*}
      b=$(busy_on_gpu $g); if [ "$b" -gt 0 ] && [ "${DRY_RUN:-0}" != 1 ]; then echo "refusing: a pi0.5 worker is already bound to GPU $g"; exit 1; fi
    done
    mkdir -p $LOG_DIR
    DRYARG=""; [ "${DRY_RUN:-0}" = 1 ] && DRYARG="--dry"
    # [exp-G0P] GPU 0 is broken (DECISIONS.md 2026-11-19): every worker must be on GPU 1; the plan step is a CPU job
    for wg in $WORKERS; do g=${wg#*:}; g=${g%%:*}
      ( export CUDA_VISIBLE_DEVICES=$g MUJOCO_EGL_DEVICE_ID=$g; source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh ) || { echo "refusing: worker $wg is not on GPU 1"; exit 97; }
    done
    ( export CUDA_VISIBLE_DEVICES=""; GPU1_GUARD_CUDA=0 GPU1_GUARD_RENDER=0 source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh; source $RUN_DIR/env_rollout.sh; cd $RUN_DIR; HF_HUB_OFFLINE=1 python -m aprollout.rollout_pi05 plan \
        --campaign $CAMP --preset $PRESET $DRYARG ${PLAN_ARGS:-} 2>&1 | grep -v "WARNING\|\[info\]" )
    [ -s $CAMP/plan.jsonl ] || { echo "plan missing after plan step"; exit 1; }
    if [ $CMD = add ]; then LAUNCH=$(tail -n 1 $CAMP/launches.txt | awk '{print $1}'); else LAUNCH=$(date +%Y%m%d-%H%M%S); fi
    [ -n "$LAUNCH" ] || { echo "no launch id"; exit 1; }
    if [ "${DRY_RUN:-0}" = 1 ]; then
      echo "DRY_RUN: would rm -f $CAMP/STOP (start/resume only); append '$LAUNCH $CMD workers=[$WORKERS]' to $CAMP/launches.txt"
    else
      [ $CMD = add ] || rm -f $CAMP/STOP
      echo "$LAUNCH $CMD workers=[$WORKERS]${WAIT_NO_SESS:+ wait_no_sess=$WAIT_NO_SESS}" >> $CAMP/launches.txt
    fi
    first=1; [ $CMD = add ] && first=0
    for wg in $WORKERS; do
      w=${wg%%:*}; rest=${wg#*:}; g=${rest%%:*}; mf=${MIN_FREE_MIB:-14336}; [ "$rest" != "$g" ] && mf=${rest#*:}
      LOG=$LOG_DIR/pi05_${NAME}_${w}.log
      C="MAX_RESTARTS=${MAX_RESTARTS:-30} MIN_FREE_MIB=$mf WAIT_NO_SESS='${WAIT_NO_SESS:-}' bash $RUN_DIR/src/aprollout/worker_loop_pi05.sh $CAMP $w $g $LAUNCH >> $LOG 2>&1"
      if [ "${DRY_RUN:-0}" = 1 ]; then
        if [ $first = 1 ]; then echo "DRY_RUN: tmux new-session -d -s $SESS -n $w \"$C\""; first=0
        else echo "DRY_RUN: tmux new-window -t =$SESS: -n $w \"$C\""; fi
        continue
      fi
      if [ $first = 1 ]; then tmux new-session -d -s $SESS -n $w "$C"; first=0; else tmux new-window -t "=$SESS:" -n $w "$C"; fi
      sleep 60   # stagger model loading (7.5 GB checkpoint over NFS)
    done
    [ "${DRY_RUN:-0}" = 1 ] && { echo "DRY_RUN done (nothing launched)"; exit 0; }
    echo "$CMD $SESS (launch $LAUNCH), logs $LOG_DIR/pi05_${NAME}_<worker>.log" ;;
  stop) touch $CAMP/STOP; echo "STOP requested: workers exit after their current episode (check: tmux ls | grep $SESS)" ;;
  kill) tmux kill-session -t "=$SESS" && echo "killed $SESS" ;;
  status) bash $RUN_DIR/src/aprollout/status_pi05.sh $NAME ;;
  *) echo "unknown command $CMD"; exit 1 ;;
esac
