#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] R6 chain (PREPARED, NOT ARMED): GPU-1 re-runs of every pi0 episode that ran on GPU 0, one pi0 process at a
# time. Arm with:  tmux new-session -d -s ap-rr-pi0-wait "bash $PWD/scripts/rr_pi0_chain.sh >> $PWD/logs/gpu0_rerun/rr_pi0_chain.log 2>&1"
#  0. wait (every 60 s) until data/pi05_nominal/campaign6_gpu1/COMPLETE exists, GPU 1 has >= 15000 MiB free and no
#     pi0 / pi0.5 worker of ours is bound to GPU 1; give up after GIVEUP_S (30 h) with a journal line
#  1. steps in this order (plans written by scripts/rr_pi0_prepare.py; subset = same key / noise seed / reset path /
#     recording mode / diagnosis factor as the original): campaign3b_gpu1 (1,074), _diag_replan10_gpu1 (100),
#     _diag_replan50_gpu1 (100), _validate_gpu1 (20), _validate_rerun_gpu1 (2), _diag_fp32_gpu1 (51; float32 needs more
#     memory: MIN 22000), then LeRobot's own evaluation l10_nas50 and l10_nas10 (scripts/rr_pi0_official.sh, 10 vector
#     envs in one process: MIN 21000) -> results/gpu0_rerun/pi0_official_gpu1/
#     each rollout step: ONE worker w0 on GPU 1 via campaign_pi0.sh start <target> subset (memory guard before every
#     (re)start), wait for its session to end, crashed keys once (scripts/pi0_rerun_crashed.sh), then <target>/DONE;
#     a step whose DONE exists is skipped (re-arming the chain resumes where it stopped)
#  2. scripts/rr_pi0_check.py (scene identical, settings + noise seed equal) -> results/gpu0_rerun/pi0_scene_check.csv
# Never uses GPU 0 (guards); never touches sessions or processes that are not ours.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
( export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; source $RUN_DIR/scripts/gpu1_guard.sh ) || exit 97
P0=$RUN_DIR/data/pi0_nominal
GATE=${GATE:-$RUN_DIR/data/pi05_nominal/campaign6_gpu1/COMPLETE}
MIN=${MIN:-15000}
GIVEUP_S=${GIVEUP_S:-108000}
LD=$RUN_DIR/logs/gpu0_rerun; mkdir -p $LD
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-G0P] rr-pi0 chain: $*" >> $RUN_DIR/JOURNAL.md; }
free1() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 1 2>/dev/null | tr -d ' '; }
busy1() {
  local c=0 p
  for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi0 worker|aprollout.rollout_pi05 worker|lerobot-eval"); do
    [ "$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')" = "1" ] && c=$((c + 1))
  done
  echo $c
}
wait_mem() {  # $1 MiB; returns 1 on give-up
  local t0=$(date +%s) last=0 f nb
  while true; do
    f=$(free1); nb=$(busy1)
    if [[ "$f" =~ ^[0-9]+$ ]] && [ "$f" -ge "$1" ] && [ "$nb" -eq 0 ]; then return 0; fi
    [ $(( $(date +%s) - t0 )) -ge $GIVEUP_S ] && return 1
    if [ $(( $(date +%s) - last )) -ge 1800 ]; then log "waiting for $1 MiB on GPU 1 (free ${f}, our GPU-1 jobs $nb)"; last=$(date +%s); fi
    sleep 60
  done
}
t0=$(date +%s)
log "start: waiting for $GATE"
while [ ! -e "$GATE" ]; do
  [ $(( $(date +%s) - t0 )) -ge $GIVEUP_S ] && { log "GAVE UP waiting for $GATE"; jr "GAVE UP after $((GIVEUP_S / 3600)) h: $GATE never appeared; nothing started"; exit 1; }
  sleep 60
done
run_target() {  # $1 target $2 source $3 MIN
  local T=$1 S=$2 M=$3 C=$P0/$1
  [ -e $C/DONE ] && { log "$T: DONE exists -> skip"; return 0; }
  wait_mem $M || { jr "GAVE UP waiting for $M MiB on GPU 1 before $T"; return 1; }
  log "$T: start (GPU 1 free $(free1) MiB)"
  PLAN_ARGS="--src $P0/$S --keys-file $C/keys.txt" WORKERS="w0:1:$M" MAX_RESTARTS=${MAX_RESTARTS:-30} \
    bash $RUN_DIR/src/aprollout/campaign_pi0.sh start $T subset > $LD/rr_pi0_start_$T.log 2>&1 || { jr "start of $T FAILED ($LD/rr_pi0_start_$T.log)"; return 1; }
  jr "$T started on GPU 1 ($(wc -l < $C/plan.jsonl) keys, tmux ap-pi0-$T, MIN_FREE_MIB $M)"
  sleep 90; while tmux has-session -t "=ap-pi0-$T" 2>/dev/null; do sleep 120; done
  if [ -s $C/crashed_keys.txt ]; then
    SRC=$T bash $RUN_DIR/scripts/pi0_rerun_crashed.sh 1 $M > $LD/rr_pi0_crash_$T.log 2>&1 && {
      sleep 90; b=$(ls -d $P0/${T}_rerun_b* 2>/dev/null | sort -V | tail -n 1); while tmux has-session -t "=ap-pi0-$(basename $b)" 2>/dev/null; do sleep 120; done; }
  fi
  # lead 2026-11-21: never mark a step DONE when its worker did not run (04:01 the first start was refused by the
  # GPU guard through a mis-parsed worker specification and the step would have been marked DONE with no record)
  nok=$(python3 -c "
import json,os,sys
p='$C/episodes.jsonl'
print(sum(not json.loads(l).get('error') for l in open(p)) if os.path.exists(p) else 0)"); npl=$(wc -l < $C/plan.jsonl)
  if [ "$nok" -lt $(( npl * 9 / 10 )) ]; then log "$T: only $nok ok records of $npl planned -> NOT done, chain stops"; jr "$T NOT complete ($nok ok of $npl planned): chain stopped, nothing marked DONE"; return 1; fi
  touch $C/DONE; jr "$T finished ($(python3 -c "
import json; r=[json.loads(l) for l in open('$C/episodes.jsonl')]; print(sum(not x.get('error') for x in r), 'ok /', len(r), 'records')"))"
}
run_target campaign3b_gpu1 campaign3b $MIN || exit 1
run_target _diag_replan10_gpu1 _diag_replan10 $MIN || exit 1
run_target _diag_replan50_gpu1 _diag_replan50 $MIN || exit 1
run_target _validate_gpu1 _validate $MIN || exit 1
run_target _validate_rerun_gpu1 _validate $MIN || exit 1
run_target _diag_fp32_gpu1 _diag_fp32 22000 || exit 1
for spec in "l10_nas50 50" "l10_nas10 10"; do
  set -- $spec
  [ -e $RUN_DIR/results/gpu0_rerun/pi0_official_gpu1/$1/eval_info.json ] && continue
  wait_mem 21000 || { jr "GAVE UP waiting for 21000 MiB before official $1"; exit 1; }
  bash $RUN_DIR/scripts/rr_pi0_official.sh $1 $2 > $LD/rr_pi0_official_$1.log 2>&1
  jr "LeRobot evaluation $1 on GPU 1 finished (rc $?; results/gpu0_rerun/pi0_official_gpu1/$1)"
done
( source $RUN_DIR/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python scripts/rr_pi0_check.py ) > $LD/rr_pi0_check.txt 2>&1
jr "pi0 re-run check rc $? (results/gpu0_rerun/pi0_scene_check.csv; $LD/rr_pi0_check.txt)"
log "chain done"
