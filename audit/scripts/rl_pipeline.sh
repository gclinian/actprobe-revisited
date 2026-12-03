#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# E phase 2: wait until experiment C's training session (tmux ap-cv-train) is gone, then train the pool
# (4 processes per GPU, GR00T first), derive composed / stac_tasknorm detectors, metrics, bootstrap, alarms, summary.
# Run inside tmux ap-rl-train; log logs/runlevel/pipeline.log; marker logs/runlevel/PIPELINE_DONE (or PIPELINE_FAILED).
cd ${ACTPROBE_AUDIT_ROOT}
source env.sh
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
log() { echo "$(date '+%H:%M:%S') $*"; }
fail() { log "FAILED: $*"; touch logs/runlevel/PIPELINE_FAILED; exit 1; }
log "waiting for tmux session ap-cv-train to end"
while tmux has-session -t ap-cv-train 2>/dev/null; do sleep 60; done
log "ap-cv-train gone; nvidia-smi:"; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv
python -B scripts/rl_launch.py --gpus 0,1 --per-gpu 4 || fail "launch"
grep -q "fail=0" <(tail -1 logs/runlevel/launch.log) || log "WARNING: some trainings failed (see launch.log)"
log "derive"
for B in groot_robocasa openvla_libero pi05_robocasa pi0_libero pi05_robocasa_multistage; do
  python -B scripts/rl_derive.py --benchmark $B > logs/runlevel/derive_$B.log 2>&1 || fail "derive $B"
done
log "metrics"; python -B scripts/rl_metrics.py --workers 5 > logs/runlevel/metrics.log 2>&1 || fail metrics
log "bootstrap"; python -B scripts/rl_bootstrap.py --workers 5 > logs/runlevel/bootstrap.log 2>&1 || fail bootstrap
log "alarms"; python -B scripts/rl_alarms.py --workers 5 > logs/runlevel/alarms.log 2>&1 || fail alarms
log "summary"; python -B scripts/rl_summary.py > logs/runlevel/summary.log 2>&1 || fail summary
log "PIPELINE_DONE"; touch logs/runlevel/PIPELINE_DONE
