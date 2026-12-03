#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Worker loop for campaigns 7 / 8 (= src/aprollout/worker_loop.sh, which stays unchanged, plus serialised
# starts, an optional GPU probe and a crash limit):
#   before EVERY start: take the per-GPU start lock (scratch/t7/gpu<g>_start.lock), wait until the GPU has
#   >= MIN_FREE_MIB free (default 7000 = 2.6 GB worker + 4 GB reserve + margin), start, and keep the lock for 120 s so
#   that the next worker's memory check sees this worker's model loaded (no two workers pass the guard together).
#   PROBE=1 (default 0 since the lead's decision of 11:00: the probe gates nothing) runs scripts/t7_gpu_probe.py first.
#   A worker that exits non-zero 3 times within 1 h is not restarted (journal line). Crashed episodes are re-run at the
#   end by the retry queue of the rollout module.
# Usage: t7_worker_loop.sh <campaign_dir> <worker> <gpu> <launch> <module>
CAMP=$1; W=$2; GPU=$3; LAUNCH=$4; MODULE=$5
RUN=${ACTPROBE_AUDIT_ROOT}
source $RUN/env_rollout.sh
cd $RUN
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh  # [exp-G0S] 2026-11-19: refuse GPU 0 (broken; DECISIONS.md)
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
MIN_FREE_MIB=${MIN_FREE_MIB:-7000}; PROBE_MAX=${PROBE_MAX:-18}; MAX_RESTARTS=${MAX_RESTARTS:-30}; PROBE=${PROBE:-0}
mkdir -p $RUN/scratch/t7
exec 8>$RUN/scratch/t7/gpu${GPU}_start.lock
jn() { echo "[exp-T7] $(date '+%Y-%m-%d %H:%M') $*" >> $RUN/JOURNAL.md; }
log() { echo "[$(date '+%F %T')] t7_worker_loop $W (GPU $GPU): $*"; }
wait_mem() {
  local free last=0
  while true; do
    [ -e "$CAMP/STOP" ] && return 1
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $GPU 2>/dev/null | tr -d ' ')
    if [[ "$free" =~ ^[0-9]+$ ]] && [ "$free" -ge "$MIN_FREE_MIB" ]; then return 0; fi
    if [ $(( $(date +%s) - last )) -ge 600 ]; then log "free '${free}' MiB < $MIN_FREE_MIB -> waiting"; last=$(date +%s); fi
    sleep 60
  done
}
crashes=(); n=0; nprobe=0
while true; do
  flock 8
  wait_mem || { flock -u 8; log "STOP file -> exit"; break; }
  if [ "$PROBE" = 1 ] && ! nice -n 5 python $RUN/scripts/t7_gpu_probe.py 8>&-; then
    flock -u 8
    nprobe=$((nprobe+1)); log "GPU probe failed ($nprobe in a row)"
    if [ $nprobe -ge $PROBE_MAX ]; then log "giving up after $nprobe failed probes"; jn "$W ($(basename $CAMP), GPU $GPU): gave up after $nprobe failed GPU probes (10 min apart)"; break; fi
    sleep 600; continue
  fi
  nprobe=0
  log "start (launch $LAUNCH, module $MODULE, restart #$n, GPU free $(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $GPU) MiB)"
  ( sleep 120; flock -u 8 ) &
  nice -n 5 python -u -m $MODULE worker --campaign "$CAMP" --worker "$W" --launch "$LAUNCH" 8>&- 2>&1 \
    | grep --line-buffered -v "^\[robosuite WARNING\]\|^\[info\] using task orders"
  rc=${PIPESTATUS[0]}
  log "python exit code $rc"
  [ "$rc" -eq 0 ] && break
  [ -e "$CAMP/STOP" ] && break
  now=$(date +%s); crashes+=($now); recent=0
  for t in "${crashes[@]}"; do [ $((now - t)) -le 3600 ] && recent=$((recent+1)); done
  if [ $recent -ge 3 ]; then log "3 crashes within 1 h -> not restarting"; jn "$W ($(basename $CAMP), GPU $GPU): 3 worker crashes within 1 h (last exit code $rc) -> worker not restarted; crashed episodes stay for the retry pass of the other workers / a resume"; break; fi
  n=$((n+1)); [ $n -gt $MAX_RESTARTS ] && { log "too many restarts"; break; }
  sleep 15
done
log "done"
