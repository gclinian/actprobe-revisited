#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] GPU-0 fault check, part B: waiter that starts the re-runs on GPU 1 once campaign 6 is complete.
# Run in tmux ap-pi05-gpucheck-wait; log logs/gpu_check/waiter.log.
#  1. wait until campaign 6 is complete: every planned key has a record in episodes.jsonl (finished or crashed) AND
#     tmux ap-pi05-campaign6 has ended (check every 5 min; give up after GIVEUP_S = 30 h)
#  2. crashed keys of campaign 6: SRC=campaign6 bash scripts/pi05_rerun_crashed.sh 1 $MIN  (one worker on GPU 1,
#     tmux ap-pi05-campaign6_rerun_b<N>); wait until that session has ended
#  3. selection (scripts/gpu_check_select.py -> results/gpu_check/selection/{selection.csv,keys.txt}), subset plan
#     data/pi05_nominal/campaign6_gpucheck (src campaign6: same key, seed, noise seed, reset seed, reset index), ONE
#     worker on GPU 1: campaign_pi05.sh start campaign6_gpucheck subset (tmux ap-pi05-campaign6_gpucheck); wait for it
#  4. analysis: bash scripts/pi05_gpu_check.sh
# GPU 1 only (GPU 0 is never used). Memory guard of the worker loop: MIN (default 15000 MiB = peak ~11.7 GB of one
# pi0.5 worker + >= 3 GB that must stay free) before every (re)start. A STOP file in a target campaign dir stops it.
# Never touches sessions or processes that are not ours.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
( export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh ) || exit 97   # [exp-G0P] these waiters start GPU-1 workers only
MIN=${MIN:-15000}
GIVEUP_S=${GIVEUP_S:-108000}
C6=$RUN_DIR/data/pi05_nominal/campaign6
SEL=$RUN_DIR/results/gpu_check/selection
GC=campaign6_gpucheck
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-P5] gpucheck waiter: $*" >> $RUN_DIR/JOURNAL.md; }
missing() { python3 - "$C6" <<'EOF'
import json, sys
c = sys.argv[1]
plan = [json.loads(l)["key"] for l in open(c + "/plan.jsonl")]
seen = set()
for l in open(c + "/episodes.jsonl"):
    try:
        seen.add(json.loads(l)["key"])
    except Exception:
        pass
print(sum(k not in seen for k in plan))
EOF
}
wait_sess() {  # $1 session name: wait until gone
  while tmux has-session -t "=$1" 2>/dev/null; do sleep 120; done
}
t0=$(date +%s); last=0; noted=
log "start: waiting for campaign 6 to complete (MIN_FREE_MIB $MIN on GPU 1)"
while true; do
  m=$(missing)
  if [ "$m" = 0 ] && ! tmux has-session -t =ap-pi05-campaign6 2>/dev/null; then break; fi
  if [ "$m" != 0 ] && ! tmux has-session -t =ap-pi05-campaign6 2>/dev/null && [ -z "$noted" ]; then
    noted=1; log "session ap-pi05-campaign6 ended but $m planned keys have no record (a worker stopped inside a unit?) -> keep waiting for a resume"
    jr "ap-pi05-campaign6 ended with $m planned keys without record; waiting (resume: WORKERS=\"w1:1:14336\" bash src/aprollout/campaign_pi05.sh resume campaign6)"; fi
  if [ $(( $(date +%s) - t0 )) -ge $GIVEUP_S ]; then log "GAVE UP: campaign 6 still incomplete ($m keys without record)"; jr "GAVE UP after $((GIVEUP_S / 3600)) h: campaign 6 incomplete ($m keys without record); no re-runs started"; exit 1; fi
  if [ $(( $(date +%s) - last )) -ge 3600 ]; then log "waiting: $m planned keys without record; session ap-pi05-campaign6 $(tmux has-session -t =ap-pi05-campaign6 2>/dev/null && echo running || echo ended)"; last=$(date +%s); fi
  sleep 300
done
log "campaign 6 complete"; jr "campaign 6 complete (all 1500 keys recorded, session ended)"
# 2. crashed keys
if [ -s $C6/crashed_keys.txt ]; then
  out=$(SRC=campaign6 bash scripts/pi05_rerun_crashed.sh 1 $MIN 2>&1); rc=$?
  log "pi05_rerun_crashed.sh rc $rc: $(echo "$out" | tail -n 2 | tr '\n' ' ')"
  b=$(ls -d $RUN_DIR/data/pi05_nominal/campaign6_rerun_b* 2>/dev/null | sort -V | tail -n 1)
  if [ $rc -eq 0 ] && [ -n "$b" ]; then
    log "waiting for ap-pi05-$(basename $b)"; sleep 90; wait_sess ap-pi05-$(basename $b); log "crash re-run session ended"
    jr "crash re-run $(basename $b) finished: $(python3 -c "
import json; r=[json.loads(l) for l in open('$b/episodes.jsonl')]; print(sum(not x.get('error') for x in r), 'ok,', sum(bool(x.get('error')) for x in r), 'crashed of', len(r))" 2>/dev/null)"
  fi
fi
# 3. selection + gpucheck re-runs
source $RUN_DIR/env_rollout.sh >/dev/null
nice -n 15 python scripts/gpu_check_select.py $SEL > $SEL.log 2>&1 || { log "selection FAILED"; jr "selection FAILED (see $SEL.log)"; exit 1; }
n=$(wc -l < $SEL/keys.txt)
log "selection: $n keys"; jr "selection written (results/gpu_check/selection/, $n keys); starting $GC on GPU 1"
KEYS=$(paste -sd, $SEL/keys.txt)
PLAN_ARGS="--src $C6 --keys $KEYS" WORKERS="w0:1:$MIN" MAX_RESTARTS=${MAX_RESTARTS:-10} \
  bash $RUN_DIR/src/aprollout/campaign_pi05.sh start $GC subset > $RUN_DIR/logs/gpu_check/start_gpucheck.log 2>&1
rc=$?
if [ $rc -ne 0 ]; then log "start $GC FAILED rc $rc"; jr "start of $GC FAILED (rc $rc; logs/gpu_check/start_gpucheck.log)"; exit 1; fi
jr "$GC started: tmux ap-pi05-$GC, w0 on GPU 1 (MIN_FREE_MIB $MIN), $n keys, log logs/rollout/pi05_${GC}_w0.log"
sleep 90; wait_sess ap-pi05-$GC
log "$GC session ended"
# crashed keys of the gpucheck run: one retry pass (same subset mechanism, new batch dir)
if [ -s $RUN_DIR/data/pi05_nominal/$GC/crashed_keys.txt ]; then
  SRC=$GC bash scripts/pi05_rerun_crashed.sh 1 $MIN > $RUN_DIR/logs/gpu_check/gpucheck_crash_rerun.log 2>&1 && { sleep 90; wait_sess ap-pi05-${GC}_rerun_b1; }
fi
bash $RUN_DIR/scripts/pi05_gpu_check.sh > $RUN_DIR/logs/gpu_check/analysis_auto.log 2>&1
log "analysis rc $? -> results/gpu_check/rerun.md"; jr "$GC finished; analysis written results/gpu_check/rerun.md (bash scripts/pi05_gpu_check.sh)"
log "waiter done"
