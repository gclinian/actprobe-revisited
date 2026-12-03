#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P5] Re-run the crashed (lost) episodes of a pi0.5 campaign (SRC, default campaign6) with the 'subset' preset
# (= scripts/pi0_rerun_crashed.sh for aprollout.rollout_pi05; the subset plan inherits the lean recording).
#   SRC=campaign6 bash scripts/pi05_rerun_crashed.sh [gpu=1] [min_free_mib=14336]   (DRY_RUN=1: plan in scratch/, print, launch nothing)
# Keys = data/pi05_nominal/<SRC>/crashed_keys.txt minus keys already finished without error in an earlier re-run
# batch. Each call makes a NEW batch directory data/pi05_nominal/<SRC>_rerun_b<N> (same keys, seeds, noise seeds,
# reset seed of noise seed 0 and reset_index as in <SRC> -> same scene) and starts ONE worker w0 on <gpu> in tmux
# ap-pi05-<SRC>_rerun_b<N> (log logs/rollout/pi05_<SRC>_rerun_b<N>_w0.log). Refuses if a pi0.5 worker (or waiting
# worker loop) is already bound to that GPU: run it after the campaign's workers have finished. For GPU 0 set
# WAIT_NO_SESS=ap-pi0diag- (worker waits while the pi0 diagnosis runs). scripts/rep_pi05_dataset.py picks the batch
# dirs up automatically (glob <SRC>_rerun_b*, group 'campaign').
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
GPU=${1:-1}; MIN=${2:-14336}
( export CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU; source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh ) || exit 97   # [exp-G0P] GPU 1 only
SRC=${SRC:-campaign6}
C3=$RUN_DIR/data/pi05_nominal/$SRC
ROOT=$RUN_DIR/data/pi05_nominal
[ "${DRY_RUN:-0}" = 1 ] && ROOT=$RUN_DIR/scratch/pi05_rerun_dry && mkdir -p $ROOT
[ -s $C3/crashed_keys.txt ] || { echo "no crashed keys ($C3/crashed_keys.txt empty or missing)"; exit 0; }
KEYS=$(python3 - "$C3/crashed_keys.txt" "$RUN_DIR/data/pi05_nominal" "$SRC" <<'PY'
import glob, json, sys
keys = [l.strip() for l in open(sys.argv[1]) if l.strip()]
done = set()
for f in glob.glob(sys.argv[2] + "/" + sys.argv[3] + "_rerun_b*/episodes.jsonl"):
    for l in open(f):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if not r.get("error"):
            done.add(r["key"])
print(",".join(k for k in keys if k not in done))
PY
)
[ -n "$KEYS" ] || { echo "all crashed keys already re-run successfully"; exit 0; }
n=1; while [ -e $RUN_DIR/data/pi05_nominal/${SRC}_rerun_b$n ] || [ -e $ROOT/${SRC}_rerun_b$n ]; do n=$((n + 1)); done
NAME=${SRC}_rerun_b$n
echo "re-run batch $NAME: $(echo $KEYS | tr ',' '\n' | wc -l) keys on GPU $GPU (MIN_FREE_MIB $MIN)"
if [ "${DRY_RUN:-0}" = 1 ]; then
  ( source $RUN_DIR/env_rollout.sh; HF_HUB_OFFLINE=1 python -m aprollout.rollout_pi05 plan --campaign $ROOT/$NAME --preset subset \
      --src $C3 --keys "$KEYS" 2>&1 | grep -v "WARNING\|\[info\]" )
  cut -c1-160 $ROOT/$NAME/plan.jsonl; rm -rf $ROOT; exit 0
fi
CAMP_ROOT=$ROOT PLAN_ARGS="--src $C3 --keys $KEYS" WORKERS="w0:$GPU:$MIN" MAX_RESTARTS=${MAX_RESTARTS:-10} \
  bash $RUN_DIR/src/aprollout/campaign_pi05.sh start $NAME subset
rc=$?
[ $rc -eq 0 ] && echo "- $(date '+%H:%M') [exp-P5] crashed-episode re-run started: $NAME ($(echo $KEYS | tr ',' '\n' | wc -l) keys of $SRC) on GPU $GPU, tmux ap-pi05-$NAME, dir data/pi05_nominal/$NAME" >> $RUN_DIR/JOURNAL.md
exit $rc
