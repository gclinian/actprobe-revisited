#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] R4 chain: re-run the GPU-0 keys of pi0.5 campaign 6 on GPU 1 -> data/pi05_nominal/campaign6_gpu1, check,
# merged valid set, analysis, effect table. Run in tmux ap-rr-pi05-wait; log logs/gpu0_rerun/rr_pi05_chain.log.
#  1. wait (every 60 s) until data/smolvla_nominal/campaign2_gpu1/COMPLETE exists AND GPU 1 has >= MIN (15000) MiB free
#     AND no pi0.5 worker is bound to GPU 1; give up after GIVEUP_S (30 h) with a journal line
#  2. ONE worker w0 on GPU 1: campaign_pi05.sh start campaign6_gpu1 subset (plan = the 903 keys of keys_to_run.txt,
#     same keys / noise seeds / reset path as campaign 6; memory guard MIN before every (re)start)
#  3. start check: after the first 3 finished episodes, scripts/rr_pi05_check.py check must report no failing row
#     (scene identical, settings + noise seed equal); a Traceback, a failing row, or < 3 episodes 45 min after the python
#     start -> campaign_pi05.sh stop campaign6_gpu1 + journal line, exit
#  4. when the session ends: crashed keys once -> SRC=campaign6_gpu1 scripts/pi05_rerun_crashed.sh 1 MIN
#  5. rr_pi05_check.py check; complete -> touch data/pi05_nominal/campaign6_gpu1/COMPLETE, build the valid set
#     (rr_pi05_build_valid.py), pipeline on it -> results/gpu0_rerun/rep_pi05_valid, effect table (rr_pi05_effect.py);
#     incomplete -> valid set + effect table on the partial data, journal line, no COMPLETE.
# GPU 0 is never used (guard). Never touches sessions or processes that are not ours.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
( export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; source $RUN_DIR/scripts/gpu1_guard.sh ) || exit 97
NAME=campaign6_gpu1
CAMP=$RUN_DIR/data/pi05_nominal/$NAME
SRC6=$RUN_DIR/data/pi05_nominal/campaign6
SESS=ap-pi05-$NAME
MIN=${MIN:-15000}
GIVEUP_S=${GIVEUP_S:-108000}
WATCH_S=${WATCH_S:-2700}
GATE=${GATE:-$RUN_DIR/data/smolvla_nominal/campaign2_gpu1/COMPLETE}
LG=$RUN_DIR/logs/rollout/pi05_${NAME}_w0.log
LD=$RUN_DIR/logs/gpu0_rerun; mkdir -p $LD
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-G0P] rr-pi05 chain: $*" >> $RUN_DIR/JOURNAL.md; }
free1() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 1 2>/dev/null | tr -d ' '; }
busy1() {
  local c=0 p
  for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi05 worker"); do
    [ "$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')" = "1" ] && c=$((c + 1))
  done
  echo $c
}
nok() { python3 -c "
import json
n=0
try:
    for l in open('$CAMP/episodes.jsonl'):
        try: n += not json.loads(l).get('error')
        except Exception: pass
except FileNotFoundError: pass
print(n)"; }
cpu_py() { ( source $RUN_DIR/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1; nice -n 15 python "$@" ); }
t0=$(date +%s); last=0
log "start: waiting for $GATE and GPU 1 >= $MIN MiB free (give up after $((GIVEUP_S / 3600)) h)"
while true; do
  [ -e $CAMP/STOP ] && { log "STOP in $CAMP -> exit"; jr "STOP present in $NAME, nothing started"; exit 0; }
  f=$(free1); g=$([ -e "$GATE" ] && echo yes || echo no); nb=$(busy1)
  if [ "$g" = yes ] && [[ "$f" =~ ^[0-9]+$ ]] && [ "$f" -ge "$MIN" ] && [ "$nb" -eq 0 ]; then break; fi
  if [ $(( $(date +%s) - t0 )) -ge $GIVEUP_S ]; then
    log "GAVE UP: gate=$g, GPU 1 free ${f} MiB (need $MIN), pi0.5 workers on GPU 1: $nb"
    jr "GAVE UP after $((GIVEUP_S / 3600)) h: $NAME not started (gate $(basename $(dirname $GATE))/COMPLETE=$g, GPU 1 free ${f} MiB, need $MIN)"; exit 1
  fi
  if [ $(( $(date +%s) - last )) -ge 1800 ]; then log "waiting: gate=$g, GPU 1 free ${f} MiB, pi0.5 workers on GPU 1: $nb"; last=$(date +%s); fi
  sleep 60
done
off=$(wc -l < $LG 2>/dev/null || echo 0)
log "conditions met (GPU 1 free ${f} MiB) -> start $NAME"
PLAN_ARGS="--src $SRC6 --keys-file $CAMP/keys_to_run.txt" WORKERS="w0:1:$MIN" MAX_RESTARTS=${MAX_RESTARTS:-30} \
  bash $RUN_DIR/src/aprollout/campaign_pi05.sh start $NAME subset
rc=$?
if [ $rc -ne 0 ]; then log "start FAILED rc $rc"; jr "campaign_pi05.sh start $NAME FAILED (rc $rc)"; exit 1; fi
jr "$NAME started: tmux $SESS, w0 on GPU 1 (free before ${f} MiB, MIN_FREE_MIB $MIN), $(wc -l < $CAMP/plan.jsonl) keys, log logs/rollout/pi05_${NAME}_w0.log"
t_py=""; WHY=""
while true; do
  if tail -n +$((off + 1)) "$LG" 2>/dev/null | grep -qE "Traceback|ERROR "; then WHY="w0 log: $(tail -n +$((off + 1)) "$LG" | grep -E -m1 "Traceback|ERROR " | cut -c1-200)"; break; fi
  [ "$(nok)" -ge 3 ] && break
  if [ -z "$t_py" ] && tail -n +$((off + 1)) "$LG" 2>/dev/null | grep -q "worker_loop_pi05 w0 start"; then t_py=$(date +%s); fi
  if [ -n "$t_py" ] && [ $(( $(date +%s) - t_py )) -ge $WATCH_S ]; then WHY="fewer than 3 episodes $((WATCH_S / 60)) min after the python start"; break; fi
  if ! tmux has-session -t "=$SESS" 2>/dev/null; then WHY="session $SESS vanished"; break; fi
  sleep 30
done
if [ -z "$WHY" ]; then
  cpu_py scripts/rr_pi05_check.py check > $LD/rr_pi05_startcheck.txt 2>&1
  bad=$(python3 -c "import json; print(json.load(open('$CAMP/scene_check.json'))['failed_rows'])" 2>/dev/null || echo err)
  [ "$bad" = 0 ] || WHY="start check: failing re-run rows = $bad (see $LD/rr_pi05_startcheck.txt)"
fi
if [ -n "$WHY" ]; then
  bash $RUN_DIR/src/aprollout/campaign_pi05.sh stop $NAME
  log "PROBLEM: $WHY -> STOP"; jr "PROBLEM: $WHY -> campaign_pi05.sh stop $NAME"; exit 1
fi
log "start check passed"; jr "start check passed on the first $(nok) re-runs (scene identical, settings + noise seed equal; data/pi05_nominal/$NAME/scene_check.csv)"
while tmux has-session -t "=$SESS" 2>/dev/null; do sleep 300; done
log "$SESS ended"
missing=$(python3 -c "
import json
p=[json.loads(l)['key'] for l in open('$CAMP/plan.jsonl')]; s=set()
for l in open('$CAMP/episodes.jsonl'):
    try: s.add(json.loads(l)['key'])
    except Exception: pass
print(sum(k not in s for k in p))")
jr "$SESS ended: $(nok) finished, $(wc -l < $CAMP/crashed_keys.txt 2>/dev/null || echo 0) crashed keys, $missing planned keys without record"
if [ "$missing" = 0 ] && [ -s $CAMP/crashed_keys.txt ]; then
  SRC=$NAME bash scripts/pi05_rerun_crashed.sh 1 $MIN > $LD/rr_pi05_crash_rerun.log 2>&1
  b=$(ls -d $RUN_DIR/data/pi05_nominal/${NAME}_rerun_b* 2>/dev/null | sort -V | tail -n 1)
  [ -n "$b" ] && { sleep 90; while tmux has-session -t "=ap-pi05-$(basename $b)" 2>/dev/null; do sleep 120; done; jr "crash re-run $(basename $b) finished"; }
fi
cpu_py scripts/rr_pi05_check.py check > $LD/rr_pi05_finalcheck.txt 2>&1
crc=$?
cpu_py scripts/rr_pi05_build_valid.py > $LD/rr_pi05_build_valid.txt 2>&1
if [ $crc -eq 0 ]; then
  touch $CAMP/COMPLETE
  jr "all 1,070 GPU-0 keys of campaign 6 re-run on GPU 1 and checked -> $NAME/COMPLETE; valid set data/pi05_nominal/campaign6_valid complete"
  bash $RUN_DIR/scripts/rep_pi05_pipeline.sh --campaign campaign6_valid --seeds 0,1,2 --out results/gpu0_rerun/rep_pi05_valid > $LD/rr_pi05_pipeline.log 2>&1
  jr "pipeline on the valid set (rc $?) -> results/gpu0_rerun/rep_pi05_valid/summary.md"
else
  jr "final check INCOMPLETE (rc $crc; $LD/rr_pi05_finalcheck.txt): no COMPLETE file; valid set and effect table built on partial data"
fi
cpu_py scripts/rr_pi05_effect.py > $LD/rr_pi05_effect.txt 2>&1
jr "effect table results/gpu0_rerun/pi05_campaign6_effect.md written (rc $?)"
log "chain done"
