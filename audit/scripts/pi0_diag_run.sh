#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-D0] pi0 diagnosis, Part 3: run ONE one-factor variant of the campaign3b setting in our harness on GPU 0.
#   scripts/pi0_diag_run.sh smoke <variant>   2 episodes into scratch/pi0_diag/smoke/_diag_<variant> (then STOP)
#   scripts/pi0_diag_run.sh batch <variant>   100 episodes (10 tasks x inits 0-9, seed 0) into data/pi0_nominal/_diag_<variant>
# variant in: replan50 replan10 fp32 single steps520 (presets pi0_diag_<variant> of aprollout.rollout_pi0).
# One worker (w0) on GPU 0 via src/aprollout/worker_loop_pi0.sh (memory guard, crash bookkeeping). After a non-complete
# exit (e.g. CUDA error) the batch waits 300 s and resumes ONCE. Run inside tmux ap-pi0diag-<variant>.
set -u
R=${ACTPROBE_AUDIT_ROOT}
KIND=$1; V=$2
PRESET=pi0_diag_$V
GPU=0
if [ "$KIND" = smoke ]; then CAMP=$R/scratch/pi0_diag/smoke/_diag_$V; else CAMP=$R/data/pi0_nominal/_diag_$V; fi
case $CAMP in */campaign3b*) echo "refusing: $CAMP"; exit 1;; esac
MINFREE=12800; [ "$V" = fp32 ] && MINFREE=20000
source $R/env_rollout.sh
cd $R
echo "[$(date '+%F %T')] pi0_diag_run $KIND $V -> $CAMP"
nvidia-smi --query-gpu=index,memory.used,memory.total,temperature.gpu,utilization.gpu --format=csv
HF_HUB_OFFLINE=1 python -m aprollout.rollout_pi0 plan --campaign $CAMP --preset $PRESET 2>&1 | grep -v "WARNING\|\[info\]"
[ -s $CAMP/plan.jsonl ] || { echo "no plan"; exit 1; }
rm -f $CAMP/STOP
n_done() { [ -e $CAMP/episodes.jsonl ] && wc -l < $CAMP/episodes.jsonl || echo 0; }
for attempt in 1 2; do
  LAUNCH=$(date +%Y%m%d-%H%M%S)
  echo "$LAUNCH $KIND attempt$attempt workers=[w0:$GPU]" >> $CAMP/launches.txt
  if [ "$KIND" = smoke ]; then
    ( while [ "$(n_done)" -lt 2 ]; do sleep 5; done; touch $CAMP/STOP ) &
    WATCH=$!
  fi
  JOURNAL=$R/JOURNAL.md MAX_RESTARTS=0 MIN_FREE_MIB=$MINFREE bash $R/src/aprollout/worker_loop_pi0.sh $CAMP w0 $GPU $LAUNCH
  [ "$KIND" = smoke ] && { kill $WATCH 2>/dev/null; break; }
  nd=$(n_done); echo "[$(date '+%F %T')] after attempt $attempt: $nd episode records"
  [ "$nd" -ge 100 ] && break
  [ -e $CAMP/STOP ] && break
  if [ $attempt = 1 ]; then echo "[$(date '+%F %T')] incomplete -> wait 300 s, resume once"; sleep 300; fi
done
nvidia-smi --query-gpu=index,memory.used,temperature.gpu --format=csv
echo "[$(date '+%F %T')] pi0_diag_run $KIND $V finished: $(n_done) records"
