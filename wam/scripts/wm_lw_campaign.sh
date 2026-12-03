#!/bin/bash
# [exp-lw] Light-WAM LIBERO-10 campaign arm L (resumable; DO NOT launch without the lead's go).
#   official setting: 32 predicted / 10 executed (overlap 22), 30 no-op steps, <= 700 policy steps, bf16,
#   l1ziang/lightwam-checkpoints @ 7cc8593f lightwam_libero_10 step_080000.pt -> $WM_RUN/data/lw_campL_nas10
# Keys: libero_10 tasks 0-9 x inits 0-49 x seed 0 (500), init-major order (init 0 for all tasks, then init 1, ...).
# Launch:  tmux new-session -d -s wm-lw-campL "bash $WM_REPO/scripts/wm_lw_campaign.sh > $WM_RUN/logs/wm_lw_campL.log 2>&1"
# Stop cleanly after the current episode: touch $WM_RUN/data/lw_campL_nas10/STOP   (remove it, re-run to resume).
# Every (re)start goes through scripts/wm_gpu_wait.sh (wm_lw_run.sh); the run is restarted after a crash (e.g. the
# CUDA-error abort, exit 3) at most MAX_RESTARTS times; finished keys are skipped (episodes.jsonl).
# NEED_MIB default 6000 is an ESTIMATE until the smoke has measured it (see wm_lw_smoke.sh).
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:-6000}; MAX_RESTARTS=${MAX_RESTARTS:-5}; SCENE=${SCENE:-lerobot}
OUT=$WM_RUN/data/lw_campL_nas10
for attempt in $(seq 0 $MAX_RESTARTS); do
  [ -e $OUT/STOP ] && { echo "$(date '+%F %T') STOP file present, not starting"; exit 0; }
  echo "$(date '+%F %T') arm L attempt $attempt"
  bash $WM_REPO/scripts/wm_lw_run.sh $NEED $OUT --suite libero_10 --tasks 0-9 --inits 0-49 --seeds 0 --scene_mode $SCENE
  rc=$?
  n_plan=$(wc -l < $OUT/plan.jsonl 2>/dev/null || echo 0)
  n_done=$($WM_RUN/env_lw/bin/python -c "
import json
ks={json.loads(l)['key'] for l in open('$OUT/episodes.jsonl') if l.strip()}
print(len(ks))" 2>/dev/null || echo 0)
  # errored keys count as recorded (as wm_c3_campaign.sh); re-run them by hand with --retry_errors
  echo "$(date '+%F %T') arm L exit $rc, $n_done / $n_plan keys recorded"
  [ "$n_done" -ge "$n_plan" ] && [ "$n_plan" -gt 0 ] && exit 0
  [ -e $OUT/STOP ] && exit 0
  sleep 60
done
echo "$(date '+%F %T') arm L: giving up after $MAX_RESTARTS restarts"; exit 1
