#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-Fa] F-audit: rebuild everything in results/own/audit/ (+ results/own/repeatability.*) from all FINISHED
# episodes of data/smolvla_nominal/campaign1, incrementally where possible. One command:
#   bash scripts/ownaudit_pipeline.sh            (run it inside tmux, e.g. tmux new -s ap-own-audit ...)
#   SKIP_TRAIN=1 bash scripts/ownaudit_pipeline.sh   (analysis only, on the runs that exist)
# Steps: A1 dataset (own_build_dataset.py --out results/own/audit/dataset, extra features, assembly, instruction
# embeddings) -> A2 folds -> A3 deterministic detectors (<= 4 CPU processes) -> A3 GPU trainings (ownaudit_launch.py:
# 2 per GPU while ap-rl-train exists, else 5; runs whose fold file changed are retrained) -> A4 metrics, bootstrap,
# alarms -> A5 repeatability -> A6 summary (+ snapshot copy under results/own/audit/snapshots/).
# Log: logs/own_audit/pipeline_<YYYYmmdd-HHMMSS>.log. A lock prevents two concurrent runs.
set -euo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source "$RUN/env.sh" >/dev/null
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
mkdir -p logs/own_audit results/own/audit/snapshots
LOG=logs/own_audit/pipeline_$(date +%Y%m%d-%H%M%S).log
exec 9>results/own/audit/.pipeline.lock
flock -n 9 || { echo "another ownaudit_pipeline run holds results/own/audit/.pipeline.lock" >&2; exit 1; }
{
  echo "[$(date '+%F %T')] ownaudit_pipeline start"
  nice -n 5 python scripts/own_build_dataset.py --out results/own/audit/dataset --workers 3
  nice -n 5 python scripts/ownaudit_extra.py --workers 3
  python scripts/ownaudit_dataset.py | tail -n 25
  python scripts/ownaudit_embed.py
  python scripts/ownaudit_folds.py
  echo "[$(date '+%F %T')] A3 deterministic detectors"
  SETS=$(python -c "import json;print(' '.join(json.load(open('results/own/audit/folds/settings.json'))['settings']))")
  rm -rf results/own/audit/baselines
  for s in $SETS; do python -B scripts/ownaudit_baselines.py --setting "$s" > "logs/own_audit/baselines_$s.log" 2>&1 & done
  wait
  for s in $SETS; do tail -n 2 "logs/own_audit/baselines_$s.log"; grep -q BASELINES_DONE "logs/own_audit/baselines_$s.log"; done
  N=$(python -c "import json;print(json.load(open('results/own/audit/dataset/audit_info.json'))['n_episodes'])")
  analysis() {   # $1 = tag for the snapshot copy
    echo "[$(date '+%F %T')] A4 metrics / bootstrap / alarms ($1)"
    python -B scripts/ownaudit_metrics.py --workers 4
    python -B scripts/ownaudit_bootstrap.py --n-boot 2000 --workers 4
    python -B scripts/ownaudit_alarms.py
    echo "[$(date '+%F %T')] A5 repeatability"
    python scripts/ownaudit_repeat.py | tail -n 15
    echo "[$(date '+%F %T')] A6 summary"
    python -B scripts/ownaudit_summary.py
    python -B scripts/ownaudit_summary.py --training-free
    cp results/own/audit/summary.md "results/own/audit/snapshots/summary_${N}eps_$1.md"
    cp results/own/repeatability.md "results/own/audit/snapshots/repeatability_${N}eps.md"
    echo "[$(date '+%F %T')] analysis done ($1, ${N} episodes)"
  }
  rm -f results/own/audit/MILESTONE_*
  if [ -z "${SKIP_TRAIN:-}" ]; then
    echo "[$(date '+%F %T')] A3 GPU trainings (order all40, libero_10, libero_spatial, libero_goal, libero_object)"
    python scripts/ownaudit_launch.py > logs/own_audit/launch_stdout_$(date +%Y%m%d-%H%M%S).log 2>&1 &
    LPID=$!
    until python scripts/ownaudit_launch.py --check all40,libero_10; do
      kill -0 $LPID 2>/dev/null || break
      sleep 60
    done
    if python scripts/ownaudit_launch.py --check all40,libero_10; then
      analysis all40_L10
      touch results/own/audit/MILESTONE_all40_L10
    fi
    wait $LPID || echo "launcher reported failures (see logs/own_audit/launch.log)"
  fi
  analysis final
  touch results/own/audit/MILESTONE_final
  echo "[$(date '+%F %T')] ownaudit_pipeline done (${N} episodes)"
} 2>&1 | grep --line-buffered -v -E "Loading weights|unauthenticated requests" | tee "$LOG"
exit "${PIPESTATUS[0]}"
