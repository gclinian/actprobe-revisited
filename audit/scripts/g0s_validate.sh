#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0S] Validation of the GPU-1 re-run tooling: one worker on GPU 1, the five validation dirs one after the other
# (data/smolvla_nominal/_rr_validate/{c1,c2,c4,c1_rep,c2_rep}), then the scene / noise / first-chunk check of each.
# Run in tmux ap-rr-validate; log logs/gpu0_rerun/g0s_validate.log.
RUN=${ACTPROBE_AUDIT_ROOT}
export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1
source $RUN/scripts/gpu1_guard.sh
V=$RUN/data/smolvla_nominal/_rr_validate
for n in ${DIRS:-c1 c2 c4 c1_rep c2_rep}; do
  L=val-$(date +%Y%m%d-%H%M%S)
  echo "[$(date '+%F %T')] validate $n launch $L"
  echo "$L start workers=[v0:1] module=aprollout.g0s_rollout_rerun (g0s_validate.sh)" >> $V/$n/launches.txt
  ROLLOUT_MODULE=aprollout.g0s_rollout_rerun MIN_FREE_MIB=${MIN_FREE_MIB:-7000} MAX_RESTARTS=1 \
    bash $RUN/src/aprollout/worker_loop.sh $V/$n v0 1 $L >> $RUN/logs/gpu0_rerun/g0s_validate_$n.log 2>&1
  ( source $RUN/env_rollout.sh; CUDA_VISIBLE_DEVICES="" python $RUN/scripts/g0s_scene_check.py $V/$n ); echo "check $n rc=$?"
done
echo "[$(date '+%F %T')] VALIDATION RUNS DONE"
