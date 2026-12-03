#!/bin/bash
# [exp-c3] VLA arm in the identical harness (resumable; DO NOT launch without the lead's go). Sibling of
# wm_c3_campaign.sh (that file is not edited: arm A's bash is executing it from disk).
#   arm S: SmolVLA lerobot/smolvla_libero (rev a24f1f380461b665158d52acd140152c79e8b36d), chunk 50, 10 executed
#          steps, no monitoring -> $WM_RUN/data/smolvla_campS_nas10
# Overrides of the checkpoint config: n_action_steps 50 -> 10, device -> cuda. dtype: not overridden (--dtype none;
# the stock path loads the SmolVLM2 backbone in bf16 because the checkpoint config has load_vlm_weights=true).
# Observation keys: --rename_map image->camera1, image2->camera2 (lerobot-eval needs the same --rename_map for this
# checkpoint; its saved preprocessor has that mapping, which eval_main's override would otherwise replace by {}).
# Keys: libero_10 tasks 0-9 x inits 0-49 x seed 0 (500), init-major; same per-episode seeding and fresh env per
# episode as arms A/B (wm/rollout_lerobot.py).
# Launch:  tmux new-session -d -s wm-vla-campS "bash $WM_REPO/scripts/wm_vla_campaign.sh S > $WM_RUN/logs/wm_vla_campS.log 2>&1"
# Stop cleanly after the current episode: touch $WM_RUN/data/smolvla_campS_nas10/STOP
# NEED_MIB default 4000 is an ESTIMATE (not measured on this GPU: SmolVLA 0.45 B params bf16 + CUDA context + EGL);
# the first episodes' nvsmi_proc_mib_max_sampled field gives the measured value.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
ARM=${1:?S}; NEED=${2:-4000}; MAX_RESTARTS=${MAX_RESTARTS:-5}
case $ARM in
  S) OUT=$WM_RUN/data/smolvla_campS_nas10
     EXTRA=(--policy_path lerobot/smolvla_libero --dtype none --n_action_steps 10
            --rename_map '{"observation.images.image": "observation.images.camera1", "observation.images.image2": "observation.images.camera2"}');;
  *) echo "arm must be S" >&2; exit 2;;
esac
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
