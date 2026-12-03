#!/bin/bash
# [exp-uva] UVA LIBERO-10 campaign arm U (resumable; DO NOT launch without the lead's go).
#   released setting: 16 predicted / 8 executed (overlap 8), 16 stacked frames (4 used), 128 x 128 agentview only,
#   absolute OSC_POSE actions, <= 500 env steps, fp32, 100 action-diffusion steps, video NOT decoded (policy mode),
#   libero10.ckpt (Google Drive 11c2VrmaRp48yw__5A5xpcu8EPzkexHSi) -> $WM_RUN/data/uva_campU_nas8
# Keys: libero_10 tasks 0-9 x inits 0-49 x seed 0 (500), init-major order, LIBERO init_states[i] with the other arms'
# reset sequence (--scene_mode lerobot).
# Launch:  tmux new-session -d -s wm-uva-campU "bash $WM_REPO/scripts/wm_uva_campaign.sh > $WM_RUN/logs/wm_uva_campU.log 2>&1"
# Stop cleanly after the current episode: touch $WM_RUN/data/uva_campU_nas8/STOP   (remove it, re-run to resume).
# Every (re)start goes through scripts/wm_gpu_wait.sh (wm_uva_run.sh); the run is restarted after a crash (e.g. the
# CUDA-error abort, exit 3) at most MAX_RESTARTS times; finished keys are skipped (episodes.jsonl).
# NEED_MIB default: see wm_uva_smoke.sh (measured there).
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${1:-__NEED__}; MAX_RESTARTS=${MAX_RESTARTS:-5}; SCENE=${SCENE:-lerobot}
OUT=${UVA_OUT:-$WM_RUN/data/uva_campU_nas8}
for attempt in $(seq 0 $MAX_RESTARTS); do
  [ -e $OUT/STOP ] && { echo "$(date '+%F %T') STOP file present, not starting"; exit 0; }
  echo "$(date '+%F %T') arm U attempt $attempt"
  bash $WM_REPO/scripts/wm_uva_run.sh $NEED $OUT --suite libero_10 --tasks 0-9 --inits 0-49 --seeds 0 --scene_mode $SCENE
  rc=$?
  n_plan=$(wc -l < $OUT/plan.jsonl 2>/dev/null || echo 0)
  n_done=$($WM_RUN/env_uva/bin/python -I -c "
import json
ks={json.loads(l)['key'] for l in open('$OUT/episodes.jsonl') if l.strip()}
print(len(ks))" 2>/dev/null || echo 0)
  # errored keys count as recorded (as wm_c3_campaign.sh); re-run them by hand with --retry_errors
  echo "$(date '+%F %T') arm U exit $rc, $n_done / $n_plan keys recorded"
  [ "$n_done" -ge "$n_plan" ] && [ "$n_plan" -gt 0 ] && exit 0
  [ -e $OUT/STOP ] && exit 0
  sleep 60
done
echo "$(date '+%F %T') arm U: giving up after $MAX_RESTARTS restarts"; exit 1
