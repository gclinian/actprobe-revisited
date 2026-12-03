#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P0] Re-run the crashed (lost) episodes of a pi0 campaign (SRC, default campaign3b) with the 'subset' preset
# (the subset plan inherits the source's recording mode, lean for campaign3b).
#   SRC=campaign3b bash scripts/pi0_rerun_crashed.sh [gpu=1] [min_free_mib=16000]        (DRY_RUN=1: plan in scratch/, print, launch nothing)
# Keys = data/pi0_nominal/<SRC>/crashed_keys.txt minus keys already finished without error in an earlier re-run
# batch. Each call makes a NEW batch directory data/pi0_nominal/<SRC>_rerun_b<N> (subset plan: same keys, seeds,
# noise seeds, reset seed of noise seed 0 and reset_index as in <SRC> -> same scene) and starts ONE worker w0 on
# <gpu> in tmux ap-pi0-<SRC>_rerun_b<N> (log logs/rollout/pi0_<SRC>_rerun_b<N>_w0.log). Refuses if any pi0
# worker (or waiting worker loop) of this user is already bound to that GPU. Best run when <SRC>'s worker on that
# GPU has finished. Analysis: the batch dirs are separate campaign dirs; scripts/rep_pi0_dataset.py must list them
# (glob data/pi0_nominal/<SRC>_rerun_b*) in its SOURCES as group 'campaign' (episode keys = <SRC> keys; the
# <SRC> record of such a key is a crash record and is not a finished episode there).
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
GPU=${1:-1}; MIN=${2:-16000}
( export CUDA_VISIBLE_DEVICES=$GPU MUJOCO_EGL_DEVICE_ID=$GPU; source ${ACTPROBE_AUDIT_ROOT}/scripts/gpu1_guard.sh ) || exit 97   # [exp-G0P] GPU 1 only
SRC=${SRC:-campaign3b}
C3=$RUN_DIR/data/pi0_nominal/$SRC
ROOT=$RUN_DIR/data/pi0_nominal
[ "${DRY_RUN:-0}" = 1 ] && ROOT=$RUN_DIR/scratch/pi0_rerun_dry && mkdir -p $ROOT
[ -s $C3/crashed_keys.txt ] || { echo "no crashed keys ($C3/crashed_keys.txt empty or missing)"; exit 0; }
KEYS=$(python3 - "$C3/crashed_keys.txt" "$RUN_DIR/data/pi0_nominal" "$SRC" <<'EOF'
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
EOF
)
[ -n "$KEYS" ] || { echo "all crashed keys already re-run successfully"; exit 0; }
n=1; while [ -e $RUN_DIR/data/pi0_nominal/${SRC}_rerun_b$n ] || [ -e $ROOT/${SRC}_rerun_b$n ]; do n=$((n + 1)); done
NAME=${SRC}_rerun_b$n
busy=0
for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi0 worker"); do
  [ "$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')" = "$GPU" ] && busy=$((busy + 1))
done
busy=$((busy + $(pgrep -u $(id -u) -af "bash .*worker_loop_pi0.sh " | awk -v g=$GPU '{for (i=1;i<=NF;i++) if ($i ~ /worker_loop_pi0.sh$/) {if ($(i+3)==g) c++}} END {print c+0}')))
if [ "$busy" -gt 0 ] && [ "${DRY_RUN:-0}" != 1 ]; then echo "refusing: a pi0 worker is already bound to GPU $GPU"; exit 1; fi
echo "re-run batch $NAME: $(echo $KEYS | tr ',' '\n' | wc -l) keys on GPU $GPU (MIN_FREE_MIB $MIN; pi0 procs on GPU now: $busy)"
CAMP_ROOT=$ROOT PLAN_ARGS="--src $C3 --keys $KEYS" WORKERS="w0:$GPU" MIN_FREE_MIB=$MIN MAX_RESTARTS=${MAX_RESTARTS:-10} \
  bash $RUN_DIR/src/aprollout/campaign_pi0.sh start $NAME subset
rc=$?
if [ "${DRY_RUN:-0}" = 1 ]; then cat $ROOT/$NAME/plan.jsonl | cut -c1-160; rm -rf $ROOT; exit $rc; fi
[ $rc -eq 0 ] && echo "- $(date '+%H:%M') [exp-P0] crashed-episode re-run started: $NAME ($(echo $KEYS | tr ',' '\n' | wc -l) keys of $SRC) on GPU $GPU, tmux ap-pi0-$NAME, dir data/pi0_nominal/$NAME" >> $RUN_DIR/JOURNAL.md
exit $rc
