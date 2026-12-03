#!/bin/bash
# [exp-c3] Cosmos3-Edge-Policy-LIBERO_10 campaign arm (resumable; DO NOT launch without the lead's go).
#   arm A: 16 executed steps + monitoring-only calls every 8 steps -> $WM_RUN/data/c3_campA_nas16_mon8
#   arm B: 8 executed steps, no monitoring                       -> $WM_RUN/data/c3_campB_nas8
# Keys: libero_10 tasks 0-9 x inits 0-49 x seed 0 (500), init-major order (init 0 for all tasks, then init 1, ...).
# Launch:  tmux new-session -d -s wm-c3-campA "bash $WM_REPO/scripts/wm_c3_campaign.sh A > $WM_RUN/logs/wm_c3_campA.log 2>&1"
#          tmux new-session -d -s wm-c3-campB "bash $WM_REPO/scripts/wm_c3_campaign.sh B > $WM_RUN/logs/wm_c3_campB.log 2>&1"
# Stop cleanly after the current episode: touch <OUT>/STOP   (remove it to resume; re-run the same command).
# Every (re)start goes through scripts/wm_gpu_wait.sh (wm_c3_run.sh); the run is restarted after a crash (e.g. the
# CUDA-error abort, exit 3) at most MAX_RESTARTS times; finished keys are skipped (episodes.jsonl).
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
ARM=${1:?A or B}; NEED=${2:-10800}; MAX_RESTARTS=${MAX_RESTARTS:-5}
case $ARM in
  A) OUT=$WM_RUN/data/c3_campA_nas16_mon8; EXTRA=(--n_action_steps 16 --monitor_stride 8);;
  B) OUT=$WM_RUN/data/c3_campB_nas8;       EXTRA=(--n_action_steps 8);;
  *) echo "arm must be A or B" >&2; exit 2;;
esac
# optional extra harness arguments for every (re)start, e.g. C3_EXTRA="--cudnn_benchmark 0" (JOURNAL 2026-11-20 19:35)
# shellcheck disable=SC2206
EXTRA+=(${C3_EXTRA:-})
for attempt in $(seq 0 $MAX_RESTARTS); do
  [ -e $OUT/STOP ] && { echo "$(date '+%F %T') STOP file present, not starting"; exit 0; }
  echo "$(date '+%F %T') arm $ARM attempt $attempt"
  bash $WM_REPO/scripts/wm_c3_run.sh $NEED $OUT --suite libero_10 --tasks 0-9 --inits 0-49 --seeds 0 "${EXTRA[@]}"
  rc=$?
  n_plan=$(wc -l < $OUT/plan.jsonl 2>/dev/null || echo 0)
  n_done=$($WM_RUN/env_lerobot/bin/python -c "
import json,sys
ks={json.loads(l)['key'] for l in open('$OUT/episodes.jsonl') if l.strip()}
print(len(ks))" 2>/dev/null || echo 0)
  echo "$(date '+%F %T') arm $ARM exit $rc, $n_done / $n_plan keys recorded"
  [ "$n_done" -ge "$n_plan" ] && [ "$n_plan" -gt 0 ] && exit 0
  [ -e $OUT/STOP ] && exit 0
  sleep 60
done
echo "$(date '+%F %T') arm $ARM: giving up after $MAX_RESTARTS restarts"; exit 1
