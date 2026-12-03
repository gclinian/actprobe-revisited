#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Validation runs for campaigns 7 (sensor noise) and 8 (displaced-scene replicates), ONE worker process at a
# time on GPU ${GPU:-1} (GPU 1 only since the lead decision of ~11:00) (sequential presets), memory guard MIN_FREE_MIB (default 7000 = 2.6 GB worker + 4 GB reserve).
#   tmux new-session -d -s ap-t7-validate "bash scripts/t7_validate_run.sh > logs/sensor/t7_validate_run.log 2>&1"
# Worker loop: scripts/t7_worker_loop.sh (memory guard under a start lock, no probe, crash limit). Each preset = its own campaign dir (own plan / episodes.jsonl); up to 3 restarts after a crash (MAX_RESTARTS); crashed episodes re-run at the end by the retry queue.
RUN=${ACTPROBE_AUDIT_ROOT}
cd $RUN
GPU=${GPU:-1}
ONLY=${ONLY:-}
run() {  # module preset dir
  local MOD=$1 PRE=$2 DIR=$RUN/data/smolvla_nominal/$3
  [ -n "$ONLY" ] && [[ ! " $ONLY " == *" $PRE "* ]] && return 0
  echo "[$(date '+%F %T')] === $MOD $PRE -> $DIR"
  ( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1
    python -m $MOD plan --campaign $DIR --preset $PRE 2>&1 | grep -v "WARNING\|\[info\]" )
  local L=$(date +%Y%m%d-%H%M%S)
  echo "$L start workers=[v0:$GPU] module=$MOD (t7_validate_run.sh)" >> $DIR/launches.txt
  MIN_FREE_MIB=${MIN_FREE_MIB:-7000} MAX_RESTARTS=${MAX_RESTARTS:-3} PROBE=0 bash $RUN/scripts/t7_worker_loop.sh $DIR v0 $GPU $L $MOD
  echo "[$(date '+%F %T')] === done $PRE"
}
run aprollout.rollout_sensor sensor0_validate _validate_sensor/a_sd0
run aprollout.rollout_sensor sensor_validate _validate_sensor/bcd_sd2
run aprollout.rollout_sensor sensor0_validate_c _validate_sensor/c_sd0
run aprollout.rollout_sensor sensor_validate_rerun _validate_sensor/d_rerun
run aprollout.rollout_perturb_rep perturb_rep_validate0 _validate_perturb_rep/reg0
run aprollout.rollout_perturb_rep perturb_rep_validate _validate_perturb_rep/rep
echo "[$(date '+%F %T')] all validation presets done"
