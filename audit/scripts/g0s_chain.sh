#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0S] SmolVLA GPU-0 re-run chain (lead's plan items R2, R3, R7). All workers on GPU 1 only.
# (Rewritten 2026-11-19 ~23:58 under this name after scripts/gpu0_rerun_chain.sh was overwritten by another agent.)
#   bash scripts/g0s_chain.sh start    start (or resume) the chain in tmux ap-rr-smolvla (window "chain")
#   bash scripts/g0s_chain.sh stop     graceful stop: workers finish their current episode, chain exits
#   bash scripts/g0s_chain.sh status   progress of every stage, checks, GPU memory, processes per GPU
# Stages (order of the lead's task):
#   1 campaign 1 LIBERO-10 keys   -> data/smolvla_nominal/campaign1_gpu1   (RR_BENCHES=libero_10)
#   2 campaign 2                  -> data/smolvla_nominal/campaign2_gpu1   (+ COMPLETE)
#   3 campaign 1 other suites     -> data/smolvla_nominal/campaign1_gpu1   (+ COMPLETE)
#   4 campaign 4                  -> data/smolvla_nominal/campaign4_gpu1   (+ COMPLETE)
#   5 validation sets             -> validate_gpu1, _validate_perturb/<name>_gpu1 (+ COMPLETE each)
# Workers per stage, memory guard etc.: scripts/g0s_conf.sh (re-read at every stage start).
# Resumable: plans are fixed (aprollout.g0s_rollout_rerun plan refuses to change them), finished keys are never re-run,
# a stage whose keys are all done is skipped. Crashed keys: re-run once at the end of the stage (RetryQueue, 2 attempts).
# STOP: `stop` (= touch logs/gpu0_rerun/G0S_STOP) -> the chain touches STOP in the running campaign dir; workers exit
# after their current episode; the chain exits. `start` removes these STOP files and continues where it stopped.
# COMPLETE (other jobs wait for it): written into <dst>/COMPLETE only when every planned key has a successful GPU-1
# record AND scripts/g0s_scene_check.py reports all scenes identical, all noise seeds equal, all on GPU 1.
RUN=${ACTPROBE_AUDIT_ROOT}
N=$RUN/data/smolvla_nominal
SESS=ap-rr-smolvla
LOGD=$RUN/logs/gpu0_rerun
CHAIN_STOP=$LOGD/G0S_STOP
PY=$RUN/env_rollout/bin/python
mkdir -p $LOGD
jn() { echo "[exp-G0S] $(date '+%Y-%m-%d %H:%M') $*" >> $RUN/JOURNAL.md; }
log() { echo "[$(date '+%F %T')] $*" >> $LOGD/g0s_chain.log; }
VALDIRS="validate_gpu1 _validate_perturb/run1_gpu1 _validate_perturb/rerun_gpu1 _validate_perturb/diag_hook_a_gpu1 _validate_perturb/diag_hook_b_gpu1 _validate_perturb/diag_orig_gpu1 _validate_perturb/smoke_v2_gpu1"
ALLDSTS="campaign1_gpu1 campaign2_gpu1 campaign4_gpu1 $VALDIRS"
stage_spec() {  # sets DSTS BENCHES COMPLETE_AFTER
  case $1 in
    1) DSTS="campaign1_gpu1"; BENCHES="libero_10"; COMPLETE_AFTER=0 ;;
    2) DSTS="campaign2_gpu1"; BENCHES=""; COMPLETE_AFTER=1 ;;
    3) DSTS="campaign1_gpu1"; BENCHES=""; COMPLETE_AFTER=1 ;;
    4) DSTS="campaign4_gpu1"; BENCHES=""; COMPLETE_AFTER=1 ;;
    5) DSTS="$VALDIRS"; BENCHES=""; COMPLETE_AFTER=1 ;;
  esac
}
progress() { CUDA_VISIBLE_DEVICES="" $PY $RUN/scripts/g0s_progress.py $N/$1 --benches "$2" "${@:3}"; }
scene_check() { ( source $RUN/env_rollout.sh >/dev/null; CUDA_VISIBLE_DEVICES="" python $RUN/scripts/g0s_scene_check.py $N/$1 --quiet ); }
summary_field() { python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$1" "$2" 2>/dev/null; }
check_dir() {  # results dir of g0s_scene_check.py for a dst
  local b=${1%_gpu1}; echo $RUN/results/gpu0_rerun/smolvla_${b//\//__}
}
units_left() {  # number of units with keys still to run (for the selected benches)
  CUDA_VISIBLE_DEVICES="" $PY - "$N/$1" "$2" <<'EOF'
import json, sys
from pathlib import Path
d, b = Path(sys.argv[1]), [x for x in sys.argv[2].split(",") if x]
ok = set()
for l in open(d / "episodes.jsonl") if (d / "episodes.jsonl").exists() else []:
    try:
        r = json.loads(l)
    except Exception:
        continue
    if not r.get("error"):
        ok.add(r["key"])
print(sum(1 for l in open(d / "units.jsonl") for u in [json.loads(l)] if (not b or u["bench"] in b) and set(u["keys"]) - ok))
EOF
}
stopped() { [ -e $CHAIN_STOP ]; }
propagate_stop() {  # chain STOP -> STOP of the running campaign dir
  if stopped && [ ! -e $N/$1/STOP ]; then touch $N/$1/STOP; echo "$N/$1/STOP" >> $LOGD/g0s_stop_propagated.txt; log "STOP propagated to $1"; fi
}
periodic_check() {  # $1 dst; halts the chain on systematic scene / noise problems
  scene_check $1; local rc=$? cd=$(check_dir $1)
  local ni=$(summary_field $cd/summary.json scene_not_identical) nm=$(summary_field $cd/summary.json noise_seed_mismatch)
  local ng=$(python3 -c "import json; print(len(json.load(open('$cd/summary.json'))['rerun_not_on_gpu1']))" 2>/dev/null)
  local ck=$(summary_field $cd/summary.json checked)
  log "check $1: checked $ck, scene not identical ${ni:-?}, noise mismatch ${nm:-?}, not on GPU 1 ${ng:-?} (rc $rc)"
  if [ "${ni:-0}" -gt "$SCENE_HALT_N" ] || [ "${nm:-0}" -gt 0 ] || [ "${ng:-0}" -gt 0 ]; then
    touch $CHAIN_STOP
    log "HALT: systematic problem in $1 -> chain STOP"
    jn "re-run chain HALTED in $1: scene not identical ${ni}, noise-seed mismatch ${nm}, not on GPU 1 ${ng} (see $cd/summary.json); STOP touched; resume with: bash scripts/g0s_chain.sh start"
  elif [ "${ni:-0}" -gt 0 ]; then
    [ -e $cd/.alerted_$ni ] || { jn "re-run $1: ${ni} scene(s) NOT identical so far (flagged, see $cd/summary.json / scene_check.csv); chain continues (halts above $SCENE_HALT_N)"; touch $cd/.alerted_$ni; }
  fi
}
run_dst() {  # $1 stage  $2 dst  $3 benches  $4 n workers ; returns 0 done, 1 stopped
  local st=$1 dst=$2 b=$3 nw=$4 nl
  local CAMP=$N/$dst tag=$(echo ${dst%_gpu1} | tr / _)
  for nl in $(seq 1 $MAX_LAUNCHES_PER_STAGE); do
    progress $dst "$b" >/dev/null && { log "stage $st $dst [$b]: nothing left"; return 0; }
    stopped && return 1
    [ -e $CAMP/STOP ] && { log "stage $st $dst: STOP file in campaign dir -> chain exits"; touch $CHAIN_STOP; return 1; }
    local ul=$(units_left $dst "$b"); local n=$(( ul < nw ? ul : nw )); [ $n -lt 1 ] && n=1
    local L=rr$st-$(date +%Y%m%d-%H%M%S)
    echo "$L start workers=$n (GPU 1) module=aprollout.g0s_rollout_rerun benches=[${b:-all}] (g0s_chain.sh stage $st, launch $nl)" >> $CAMP/launches.txt
    log "stage $st $dst [${b:-all}]: launch $L with $n workers ($ul units left; $(progress $dst "$b"))"
    for i in $(seq 0 $((n-1))); do
      propagate_stop $dst; stopped && break
      tmux new-window -d -t $SESS -n s${st}w$i "RR_BENCHES=$b ROLLOUT_MODULE=aprollout.g0s_rollout_rerun MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN/src/aprollout/worker_loop.sh $CAMP w$i 1 $L >> $LOGD/g0s_${tag}_w$i.log 2>&1"
      [ $i -lt $((n-1)) ] && sleep $STAGGER_S
    done
    local last=$(date +%s)
    while tmux list-windows -t $SESS -F '#W' 2>/dev/null | grep -q "^s${st}w"; do
      sleep 30
      propagate_stop $dst
      if [ $(( $(date +%s) - last )) -ge $CHECK_EVERY_S ]; then
        periodic_check $dst; log "progress: $(progress $dst "$b")"; last=$(date +%s)
      fi
    done
    log "stage $st $dst: all workers of $L ended ($(progress $dst "$b"))"
    stopped && return 1
    [ -e $CAMP/STOP ] && { touch $CHAIN_STOP; return 1; }
  done
  progress $dst "$b" >/dev/null && return 0
  log "stage $st $dst: keys left after $MAX_LAUNCHES_PER_STAGE launches: $(progress $dst "$b")"
  jn "re-run stage $st $dst: keys left after $MAX_LAUNCHES_PER_STAGE launches ($(progress $dst "$b")); chain continues with the next stage; COMPLETE not written"
  return 0
}
finish_dst() {  # scene check + COMPLETE
  local dst=$1 cd=$(check_dir $1)
  scene_check $dst; local rc=$?
  local comp=$(summary_field $cd/summary.json complete)
  if [ "$rc" = 0 ] && [ "$comp" = "True" ]; then
    { echo "complete and checked $(date '+%F %T') by scripts/g0s_chain.sh ([exp-G0S])"; cat $cd/summary.json; } > $N/$dst/COMPLETE
    log "COMPLETE written: $dst"
    jn "re-run $dst COMPLETE and checked: $(python3 -c "import json; s=json.load(open('$cd/summary.json')); print(f\"{s['checked']}/{s['planned']} episodes, scene identical {s['scene_identical']}, noise seeds equal, outcome differs {s['outcome_differs']}, first chunk (executed row) identical {s['first_chunk_exec_zero']}, all chunks identical {s['all_chunks_identical']}\")") -> $N/$dst/COMPLETE"
  else
    log "NOT complete: $dst (rc $rc, complete=$comp)"
    jn "re-run $dst finished its stage but is NOT complete/checked (rc $rc; see $cd/summary.json); COMPLETE not written"
    cp $cd/summary.json $N/$dst/NOT_COMPLETE.json 2>/dev/null
  fi
}
cmd_run() {
  source $RUN/scripts/g0s_conf.sh
  export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1
  source $RUN/scripts/gpu1_guard.sh
  log "chain start (pid $$)"
  if ! progress campaign1_gpu1 libero_10 >/dev/null; then
    local w=0
    while tmux has-session -t ap-roll-campaign8 2>/dev/null || pgrep -f "campaign8 --worker" >/dev/null; do
      [ $w = 0 ] && { log "waiting for campaign 8 (tmux ap-roll-campaign8 / its workers) to end"; w=1; }
      stopped && { log "STOP while waiting for campaign 8"; return; }
      sleep 60
    done
    [ $w = 1 ] && { log "campaign 8 ended"; jn "re-run chain: campaign 8 session has ended -> starting the re-run stages"; }
  fi
  for st in 1 2 3 4 5; do
    source $RUN/scripts/g0s_conf.sh
    stage_spec $st
    local nw_var=W_STAGE$st; local nw=${!nw_var}
    log "== stage $st: $DSTS [${BENCHES:-all}] workers $nw"
    for dst in $DSTS; do
      run_dst $st $dst "$BENCHES" $nw || { log "chain stopped in stage $st ($dst)"; jn "re-run chain stopped (STOP) in stage $st, $dst: $(progress $dst "$BENCHES"); resume: bash scripts/g0s_chain.sh start"; return; }
      if [ "$COMPLETE_AFTER" = 1 ]; then finish_dst $dst; else periodic_check $dst; fi
    done
    log "== stage $st done"
    jn "re-run chain: stage $st done ($(for d in $DSTS; do progress $d "$BENCHES"; done | tr '\n' ' '))"
  done
  log "chain finished"
  jn "re-run chain FINISHED (all five stages)"
}
cmd_status() {
  echo "chain session: $(tmux has-session -t $SESS 2>/dev/null && tmux list-windows -t $SESS -F '#W' | tr '\n' ' ' || echo none)"
  [ -e $CHAIN_STOP ] && echo "chain STOP file present ($CHAIN_STOP)"
  echo "stage 1: $(progress campaign1_gpu1 libero_10)"
  echo "stage 2: $(progress campaign2_gpu1 '')"
  echo "stage 3: $(progress campaign1_gpu1 libero_spatial,libero_goal,libero_object)"
  echo "stage 4: $(progress campaign4_gpu1 '')"
  for d in $VALDIRS; do echo "stage 5: $(progress $d '')"; done
  for d in $ALLDSTS; do [ -e $N/$d/COMPLETE ] && echo "COMPLETE: $d"; [ -e $N/$d/NOT_COMPLETE.json ] && echo "NOT COMPLETE: $d"; done
  for d in campaign1 campaign2 campaign4; do
    f=$RUN/results/gpu0_rerun/smolvla_$d/summary.json
    [ -e $f ] && python3 -c "import json; s=json.load(open('$f')); print(f\"check {s['rerun_dir']}: checked {s['checked']}, scene identical {s['scene_identical']}, NOT identical {s['scene_not_identical']}, noise mismatch {s['noise_seed_mismatch']}, outcome differs {s['outcome_differs']} ({s['time']})\")"
  done
  echo "last chain log lines:"; tail -4 $LOGD/g0s_chain.log 2>/dev/null
  nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader
  echo "compute processes per GPU (GPU 0 = GPU-64434c04-..., GPU 1 = GPU-88f40f8b-...):"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader | awk -F, '{print $1}' | sort | uniq -c
  nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q GPU-64434c04 && echo "WARNING: a process is on GPU 0" || echo "GPU 0: no compute process"
}
case ${1:-status} in
  start)
    if tmux has-session -t $SESS 2>/dev/null; then echo "tmux session $SESS already running"; exit 1; fi
    rm -f $CHAIN_STOP
    if [ -e $LOGD/g0s_stop_propagated.txt ]; then while read f; do rm -f "$f"; done < $LOGD/g0s_stop_propagated.txt; rm -f $LOGD/g0s_stop_propagated.txt; fi
    for d in $ALLDSTS; do rm -f $N/$d/STOP; done
    tmux new-session -d -s $SESS -n chain "bash $RUN/scripts/g0s_chain.sh run >> $LOGD/g0s_chain_stdout.log 2>&1"
    echo "started $SESS; log $LOGD/g0s_chain.log; status: bash $RUN/scripts/g0s_chain.sh status" ;;
  run) cmd_run ;;
  stop) touch $CHAIN_STOP; echo "STOP requested ($CHAIN_STOP): workers exit after their current episode, then the chain exits (tmux ls | grep $SESS)" ;;
  status) cmd_status ;;
  *) echo "usage: $0 start|stop|status"; exit 1 ;;
esac
