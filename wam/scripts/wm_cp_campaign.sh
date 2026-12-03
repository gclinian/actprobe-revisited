#!/bin/bash
# [exp-cp] Cosmos Policy RoboCasa campaign, published protocol (ROBOCASA.md): 24 tasks x 50 trials x seeds 195,196,197
# = 3,600 episodes, chunk 32 / 16 executed, 5 action denoising steps, deterministic. Resumable. DO NOT launch without
# the lead's go.
#   usage: wm_cp_campaign.sh [SEEDS] [NEED_MIB]     (default SEEDS=195,196,197, NEED_MIB=8500)
#   launch: tmux new-session -d -s wm-cp-camp "bash $WM_REPO/scripts/wm_cp_campaign.sh > $WM_RUN/logs/wm_cp_camp.log 2>&1"
# Output: $WM_RUN/data/cp_campaign/{plan.jsonl,episodes.jsonl,episodes/<key>.npz}
# Stop cleanly after the current episode: touch $WM_RUN/data/cp_campaign/STOP (remove it and re-run to resume).
# Each (re)start waits in scripts/wm_gpu_wait.sh; finished keys are skipped; error records are retried on restart
# (--retry_errors) at most MAX_RESTARTS times.
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
SEEDS=${1:-195,196,197}; NEED=${2:-8500}; MAX_RESTARTS=${MAX_RESTARTS:-5}
OUT=${WM_CP_CAMP_OUT:-$WM_RUN/data/cp_campaign}
mkdir -p $OUT
for attempt in $(seq 0 $MAX_RESTARTS); do
  [ -e $OUT/STOP ] && { echo "$(date '+%F %T') STOP file present, not starting"; exit 0; }
  echo "$(date '+%F %T') attempt $attempt (seeds $SEEDS)"
  bash $WM_REPO/scripts/wm_cp_run.sh $NEED $OUT --seeds $SEEDS --trials 0-49 --retry_errors
  rc=$?
  read n_ok n_plan < <(python3.10 -I - "$OUT" <<'PY'
import json, sys, os
o = sys.argv[1]
plan = [json.loads(l)["key"] for l in open(os.path.join(o, "plan.jsonl")) if l.strip()] if os.path.exists(os.path.join(o, "plan.jsonl")) else []
ok = set()
if os.path.exists(os.path.join(o, "episodes.jsonl")):
    for l in open(os.path.join(o, "episodes.jsonl")):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if "error" not in r:
            ok.add(r["key"])
print(len(ok & set(plan)), len(plan))
PY
)
  echo "$(date '+%F %T') exit $rc, $n_ok / $n_plan keys recorded without error"
  [ "$n_plan" -gt 0 ] && [ "$n_ok" -ge "$n_plan" ] && { echo "campaign complete"; exit 0; }
  [ -e $OUT/STOP ] && exit 0
  sleep 60
done
echo "$(date '+%F %T') giving up after $MAX_RESTARTS restarts"; exit 1
