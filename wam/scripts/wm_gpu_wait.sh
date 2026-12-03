#!/usr/bin/env bash
# wm_gpu_wait.sh NEED_MIB cmd [args...]
# Queue gate for the shared RTX 4090 (researcher's decision 2026-11-20: the limit is the card's own 24 GB; if another
# user's job holds memory we need, WAIT -- never kill or squeeze other users' jobs).
#   * waits until the GPU has NEED_MIB + margin MiB free, then starts cmd;
#   * our own jobs start one at a time (start lock held while the new job allocates), so two of them cannot both
#     pass the check on the same free memory;
#   * the margin (default 1500 MiB) is left free so that the other user's job has room to breathe.
# Env: WM_GPU_MARGIN (MiB, default 1500), WM_GPU_SETTLE (s, default 120), WM_GPU_POLL (s, default 60).
set -u
[ $# -ge 2 ] || { echo "usage: $0 NEED_MIB cmd [args...]" >&2; exit 2; }
NEED=$1; shift
: "${WM_RUN:?source wm_env.sh first}"
MARGIN=${WM_GPU_MARGIN:-1500}; SETTLE=${WM_GPU_SETTLE:-120}; POLL=${WM_GPU_POLL:-60}
LOCK=$WM_RUN/cache/gpu_start.lock
pid=
{
  flock 9
  while :; do
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 0 | tr -d ' ')
    [ "$free" -ge $((NEED + MARGIN)) ] && break
    echo "$(date '+%F %T') wm_gpu_wait: free ${free} MiB < need ${NEED} + margin ${MARGIN}; waiting ${POLL}s" >&2
    sleep "$POLL"
  done
  echo "$(date '+%F %T') wm_gpu_wait: free ${free} MiB; GPU $(nvidia-smi --query-gpu=uuid --format=csv,noheader -i 0); starting: $*" >&2
  "$@" 9>&- &
  pid=$!
  for _ in $(seq "$SETTLE"); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
} 9>"$LOCK"
wait "$pid"
