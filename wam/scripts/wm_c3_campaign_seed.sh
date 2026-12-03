#!/bin/bash
# [exp-c3] Another noise seed of a Cosmos3-Edge campaign arm, in its OWN directory (never merged into seed 0).
# Sibling of wm_c3_campaign.sh (not edited: a running arm's bash executes that file from disk).
# usage: scripts/wm_c3_campaign_seed.sh ARM SEED [NEED_MIB=10800]
#   B 1 -> $WM_RUN/data/c3_campB_nas8_s1: same harness arguments as arm B (wm_c3_run.sh -> wm_gpu_wait.sh; Cosmos3-Edge
#          bf16, libero_10, tasks 0-9 x inits 0-49, --n_action_steps 8, stock cuDNN setting) except --seeds SEED.
#   A S -> $WM_RUN/data/c3_campA_nas16_mon8_s<S> (same arguments as arm A), for completeness.
# Scenes: env reset seed = init (independent of SEED), init state = LIBERO init_states[init]: the same 500 scenes as
# seed 0; per-episode noise seed = crc32(f"{SEED}|{init}|{instruction}") % 2**31; keys "...|seed<SEED>|init<i>".
# Stop cleanly after the current episode: touch <OUT>/STOP (remove it and re-run the same command to resume).
# Restarted after a crash at most MAX_RESTARTS times; finished keys are skipped (episodes.jsonl).
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
ARM=${1:?A or B}; SEED=${2:?seed}; NEED=${3:-10800}; MAX_RESTARTS=${MAX_RESTARTS:-5}
[[ "$SEED" =~ ^[1-9][0-9]*$ ]] || { echo "SEED must be a positive integer (seed 0 lives in the arm's own directory)" >&2; exit 2; }
case $ARM in
  A) OUT=$WM_RUN/data/c3_campA_nas16_mon8_s$SEED; EXTRA=(--n_action_steps 16 --monitor_stride 8);;
  B) OUT=$WM_RUN/data/c3_campB_nas8_s$SEED;       EXTRA=(--n_action_steps 8);;
  *) echo "arm must be A or B" >&2; exit 2;;
esac
for attempt in $(seq 0 $MAX_RESTARTS); do
  [ -e $OUT/STOP ] && { echo "$(date '+%F %T') STOP file present in $OUT, not starting"; exit 0; }
  echo "$(date '+%F %T') arm $ARM seed $SEED attempt $attempt -> $OUT"
  bash $WM_REPO/scripts/wm_c3_run.sh $NEED $OUT --suite libero_10 --tasks 0-9 --inits 0-49 --seeds $SEED "${EXTRA[@]}"
  rc=$?
  n_plan=$(wc -l < $OUT/plan.jsonl 2>/dev/null || echo 0)
  n_done=$($WM_RUN/env_lerobot/bin/python -c "
import json,sys
ks={json.loads(l)['key'] for l in open('$OUT/episodes.jsonl') if l.strip()}
print(len(ks))" 2>/dev/null || echo 0)
  echo "$(date '+%F %T') arm $ARM seed $SEED exit $rc, $n_done / $n_plan keys recorded"
  [ "$n_done" -ge "$n_plan" ] && [ "$n_plan" -gt 0 ] && exit 0
  [ -e $OUT/STOP ] && exit 0
  sleep 60
done
echo "$(date '+%F %T') arm $ARM seed $SEED: giving up after $MAX_RESTARTS restarts"; exit 1
