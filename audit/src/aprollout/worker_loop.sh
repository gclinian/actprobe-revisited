#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# One campaign worker with automatic restart after a crash (the restarted process records the episode that was
# running when the process died as crashed, then continues). Exit 0 from the worker = queue empty or STOP file.
# Usage: worker_loop.sh <campaign_dir> <worker_name> <gpu> <launch_id>
CAMP=$1; W=$2; GPU=$3; LAUNCH=$4
MODULE=${ROLLOUT_MODULE:-aprollout.rollout_nominal}  # aprollout.rollout_perturb for campaign 4
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export HF_HUB_OFFLINE=1
export CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh  # [exp-G0S] 2026-11-19: refuse GPU 0 (broken; DECISIONS.md)
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
MAX_RESTARTS=${MAX_RESTARTS:-30}
# Optional GPU memory guard ([exp-R5]; OFF unless MIN_FREE_MIB is set, so earlier launches behave as before): before
# EVERY start (first start and each restart) wait until GPU <gpu> has at least MIN_FREE_MIB free (re-check every 60 s;
# a STOP file ends the wait without starting). Set MIN_FREE_MIB = worker footprint (~2.7 GB) + the reserve to keep.
MIN_FREE_MIB=${MIN_FREE_MIB:-}
wait_mem() {  # 0 = enough memory (or guard off), 1 = STOP file appeared
  [ -z "$MIN_FREE_MIB" ] && return 0
  local free last=0
  while true; do
    [ -e "$CAMP/STOP" ] && return 1
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $GPU 2>/dev/null | tr -d ' ')
    if [[ "$free" =~ ^[0-9]+$ ]] && [ "$free" -ge "$MIN_FREE_MIB" ]; then
      echo "[$(date '+%F %T')] worker_loop $W: GPU $GPU free ${free} MiB >= $MIN_FREE_MIB -> start"; return 0
    fi
    if [ $(( $(date +%s) - last )) -ge 600 ]; then
      echo "[$(date '+%F %T')] worker_loop $W: GPU $GPU free '${free}' MiB < $MIN_FREE_MIB -> waiting (re-check every 60 s)"
      last=$(date +%s)
    fi
    sleep 60
  done
}
n=0
while true; do
  if ! wait_mem; then echo "[$(date '+%F %T')] worker_loop $W: STOP file while waiting for GPU memory -> exit"; break; fi
  echo "[$(date '+%F %T')] worker_loop $W start (GPU $GPU, launch $LAUNCH, module $MODULE, restart #$n)"
  nice -n 5 python -u -m $MODULE worker --campaign "$CAMP" --worker "$W" --launch "$LAUNCH" 2>&1 \
    | grep --line-buffered -v "^\[robosuite WARNING\]\|^\[info\] using task orders"
  rc=${PIPESTATUS[0]}
  echo "[$(date '+%F %T')] worker_loop $W python exit code $rc"
  [ "$rc" -eq 0 ] && break
  [ -e "$CAMP/STOP" ] && break
  n=$((n+1))
  if [ "$n" -gt "$MAX_RESTARTS" ]; then echo "[$(date '+%F %T')] worker_loop $W: too many restarts, giving up"; break; fi
  sleep 15
done
echo "[$(date '+%F %T')] worker_loop $W done"
