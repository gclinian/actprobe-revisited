#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] pi0.5 campaign worker (= worker_loop_pi0.sh with module aprollout.rollout_pi05) with automatic restart after
# a crash (the restarted process records the episode that was running when the process died as crashed, then
# continues). Exit 0 from the worker = queue empty or STOP file. MAX_RESTARTS=0 -> no restart.
# GPU memory guard: before EVERY start (first start and each restart) wait until GPU <gpu> (nvidia-smi index) has at
# least MIN_FREE_MIB free AND (if WAIT_NO_SESS is set, a regex) no tmux session matching ^WAIT_NO_SESS exists;
# re-check every 60 s; a STOP file ends the wait (exit, no start).
# CUDA crash limit: a non-zero exit whose output tail matches CUDA_PAT counts as a CUDA crash; after CUDA_CRASH_LIMIT (3)
# such crashes within CUDA_CRASH_WINDOW_S (3600 s) this worker stops restarting and writes a JOURNAL.md line [exp-P5].
# After every python exit: orphaned episode recorded as crashed + <campaign>/crashed_keys.txt rewritten
# (aprollout.pi0_crash_tools, policy-independent; re-run them later with scripts/pi05_rerun_crashed.sh).
# Usage: worker_loop_pi05.sh <campaign_dir> <worker_name> <gpu> <launch_id>
CAMP=$1; W=$2; GPU=$3; LAUNCH=$4
source ${ACTPROBE_AUDIT_ROOT}/env_rollout.sh
cd $RUN_DIR
export HF_HUB_OFFLINE=1
export CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU
source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh   # [exp-G0P] GPU 0 is broken: exits 97 unless GPU 1
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
MAX_RESTARTS=${MAX_RESTARTS:-30}
MIN_FREE_MIB=${MIN_FREE_MIB:-14336}
WAIT_NO_SESS=${WAIT_NO_SESS:-}
CUDA_CRASH_LIMIT=${CUDA_CRASH_LIMIT:-3}
CUDA_CRASH_WINDOW_S=${CUDA_CRASH_WINDOW_S:-3600}
JOURNAL=${JOURNAL:-$RUN_DIR/JOURNAL.md}
RUNLOG=$RUN_DIR/scratch/pi05_worker_$(basename $CAMP)_${W}_lastrun.log   # output of the current python process only
mkdir -p $RUN_DIR/scratch
CUDA_PAT='CUDA error|CUDA out of memory|CUDA driver|cudaError|CUBLAS_STATUS|CUDNN_STATUS|AcceleratorError|illegal memory access|OutOfMemoryError'
cuda_crash_times=()
wait_mem() {  # 0 = enough memory (and no blocking session), 1 = STOP file appeared
  local free last=0 blk
  while true; do
    [ -e "$CAMP/STOP" ] && return 1
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $GPU 2>/dev/null | tr -d ' ')
    blk=""
    [ -n "$WAIT_NO_SESS" ] && blk=$(tmux ls -F '#S' 2>/dev/null | grep -E "^$WAIT_NO_SESS" | tr '\n' ' ')
    if [[ "$free" =~ ^[0-9]+$ ]] && [ "$free" -ge "$MIN_FREE_MIB" ] && [ -z "$blk" ]; then
      echo "[$(date '+%F %T')] worker_loop_pi05 $W: GPU $GPU free ${free} MiB >= $MIN_FREE_MIB${WAIT_NO_SESS:+, no session ^$WAIT_NO_SESS} -> start"; return 0
    fi
    if [ $(( $(date +%s) - last )) -ge 600 ]; then
      echo "[$(date '+%F %T')] worker_loop_pi05 $W: GPU $GPU free '${free}' MiB (need $MIN_FREE_MIB)${blk:+, blocking sessions: $blk} -> waiting (re-check every 60 s)"
      last=$(date +%s)
    fi
    sleep 60
  done
}
crash_bookkeeping() {  # prints this worker's lost keys of this launch
  python -m aprollout.pi0_crash_tools record "$CAMP" "$W" "$LAUNCH" 2>&1 | grep -v "WARNING\|\[info\]" | tail -n 1
}
n=0
while true; do
  if ! wait_mem; then echo "[$(date '+%F %T')] worker_loop_pi05 $W: STOP file while waiting for GPU memory -> exit"; break; fi
  echo "[$(date '+%F %T')] worker_loop_pi05 $W start (GPU $GPU, launch $LAUNCH, restart #$n)"
  if [ -n "$TEST_WORKER_CMD" ]; then CMDLINE="$TEST_WORKER_CMD"  # tests only (no GPU): replaces the python worker
  else CMDLINE="nice -n 5 python -u -m aprollout.rollout_pi05 worker --campaign $CAMP --worker $W --launch $LAUNCH"; fi
  $CMDLINE 2>&1 \
    | grep --line-buffered -v "^\[robosuite WARNING\]\|^\[info\] using task orders" | tee "$RUNLOG"
  rc=${PIPESTATUS[0]}
  echo "[$(date '+%F %T')] worker_loop_pi05 $W python exit code $rc"
  [ "$rc" -eq 0 ] && break
  lost=$(crash_bookkeeping)
  echo "[$(date '+%F %T')] worker_loop_pi05 $W: crashed episodes of this worker in launch $LAUNCH so far: $lost"
  if tail -n 60 "$RUNLOG" | grep -qE "$CUDA_PAT"; then
    now=$(date +%s); cuda_crash_times+=("$now")
    recent=0; for t in "${cuda_crash_times[@]}"; do [ $((now - t)) -le $CUDA_CRASH_WINDOW_S ] && recent=$((recent + 1)); done
    echo "[$(date '+%F %T')] worker_loop_pi05 $W: CUDA crash ($recent within $((CUDA_CRASH_WINDOW_S / 60)) min): $(tail -n 60 "$RUNLOG" | grep -E "$CUDA_PAT" | tail -n 1 | cut -c1-200)"
    if [ "$recent" -ge "$CUDA_CRASH_LIMIT" ]; then
      echo "[$(date '+%F %T')] worker_loop_pi05 $W: $recent CUDA crashes within $((CUDA_CRASH_WINDOW_S / 60)) min -> no more restarts"
      echo "- $(date '+%H:%M') [exp-P5] pi0.5 worker $W on GPU $GPU ($(basename $CAMP), launch $LAUNCH): $recent CUDA crashes within $((CUDA_CRASH_WINDOW_S / 60)) min -> restarts STOPPED for this worker (others keep running). Lost (crashed) episodes of $W in this launch: $lost. All crashed keys: $CAMP/crashed_keys.txt (re-run: bash scripts/pi05_rerun_crashed.sh)." >> $JOURNAL
      break
    fi
  fi
  [ -e "$CAMP/STOP" ] && break
  n=$((n+1))
  if [ "$n" -gt "$MAX_RESTARTS" ]; then echo "[$(date '+%F %T')] worker_loop_pi05 $W: too many restarts, giving up"; break; fi
  sleep 15
done
crash_bookkeeping > /dev/null
echo "[$(date '+%F %T')] worker_loop_pi05 $W done"
