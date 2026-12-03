#!/bin/bash
# [exp-c3] GPU chain after arm B's seed 0 (lead's rule, JOURNAL 2026-11-20 22:24):
#   0. wait until tmux session wm-c3-campB no longer exists (poll every 60 s; never kills or signals anything);
#   1. check data/c3_campB_nas8: all 500 distinct plan.jsonl keys recorded, no record with an error; otherwise write
#      logs/wm_c3_next_ABORT.txt with the counts and exit without launching anything;
#   2. count seed-0 failures; < 30 -> stage S1 = arm B seed 1 (scripts/wm_c3_campaign_seed.sh B 1 ->
#      data/c3_campB_nas8_s1) to completion; >= 30 -> skip it;
#   3. stage A = rest of arm A: remove data/c3_campA_nas16_mon8/STOP, run scripts/wm_c3_campaign.sh A to completion.
# Every stage goes through wm_c3_run.sh -> wm_gpu_wait.sh (queues if the GPU memory is taken; nothing else).
# STOP: touch <dir of the running stage>/STOP stops that stage after the current episode, and the chain then exits
# without starting the next stage. Also: touch $WM_RUN/logs/wm_c3_next.STOP to stop the chain before its next stage.
# Resume: remove the STOP file(s) and start the chain again (finished keys are skipped; completed stages pass at once):
#   rm -f <dir>/STOP $WM_RUN/logs/wm_c3_next.STOP
#   tmux new-session -d -s wm-c3-next "bash $WM_REPO/scripts/wm_c3_next.sh >> $WM_RUN/logs/wm_c3_next.log 2>&1"
# Note: a restart removes data/c3_campA_nas16_mon8/STOP again when it reaches stage A (that is the resume of stage A).
set -u
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
B0=$WM_RUN/data/c3_campB_nas8
S1=$WM_RUN/data/c3_campB_nas8_s1
A=$WM_RUN/data/c3_campA_nas16_mon8
ABORT=$WM_RUN/logs/wm_c3_next_ABORT.txt
CHAIN_STOP=$WM_RUN/logs/wm_c3_next.STOP
THRESH=30
ts() { date '+%F %T'; }
PY=$WM_RUN/env_lerobot/bin/python

# completeness check of a campaign dir: prints "n_plan n_recorded_plan_keys n_error_records n_fail" (last record per key)
check_dir() {
  CUDA_VISIBLE_DEVICES="" $PY -I - "$1" <<'EOF'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
plan = [json.loads(l)["key"] for l in open(d / "plan.jsonl") if l.strip()] if (d / "plan.jsonl").exists() else []
recs = [json.loads(l) for l in open(d / "episodes.jsonl") if l.strip()] if (d / "episodes.jsonl").exists() else []
n_err = sum(1 for r in recs if r.get("error"))
last = {}
for r in recs:
    last[r["key"]] = r
pk = set(plan)
done = [k for k in pk if k in last and not last[k].get("error")]
n_fail = sum(1 for k in done if not last[k]["success"])
print(len(pk), len(done), n_err, n_fail)
EOF
}

echo "$(ts) chain start (pid $$); waiting for tmux session wm-c3-campB to end"
while tmux has-session -t "=wm-c3-campB" 2>/dev/null; do sleep 60; done
echo "$(ts) wm-c3-campB has ended"

read -r NP ND NE NF <<< "$(check_dir $B0)"
echo "$(ts) arm B seed 0 ($B0): plan keys $NP, recorded $ND, error records $NE, failures $NF"
if [ "$NP" != 500 ] || [ "$ND" != 500 ] || [ "$NE" != 0 ]; then
  { echo "$(ts) ABORT: arm B seed 0 not complete or has errors; nothing launched"
    echo "dir $B0: plan keys $NP (expected 500), recorded plan keys $ND (expected 500), error records $NE (expected 0), failures $NF"; } | tee $ABORT
  exit 1
fi

if [ "$NF" -lt $THRESH ]; then
  echo "$(ts) BRANCH (i): $NF failures < $THRESH -> stage S1: arm B seed 1 into $S1, then the rest of arm A"
  [ -e $CHAIN_STOP ] && { echo "$(ts) $CHAIN_STOP present: not starting stage S1"; exit 0; }
  [ -e $S1/STOP ] && { echo "$(ts) $S1/STOP present: not starting stage S1 (remove it to resume)"; exit 0; }
  bash $WM_REPO/scripts/wm_c3_campaign_seed.sh B 1
  rc=$?
  read -r NP1 ND1 NE1 NF1 <<< "$(check_dir $S1)"
  echo "$(ts) stage S1 exit $rc: plan keys $NP1, recorded $ND1, error records $NE1, failures $NF1"
  if [ -e $S1/STOP ]; then echo "$(ts) STOP in $S1: chain stops here, stage A not started"; exit 0; fi
  if [ "$NP1" != 500 ] || [ "$ND1" != 500 ]; then
    echo "$(ts) stage S1 incomplete ($ND1 of $NP1): chain stops here, stage A not started"; exit 1
  fi
else
  echo "$(ts) BRANCH (ii): $NF failures >= $THRESH -> no second seed; next: the rest of arm A"
fi

[ -e $CHAIN_STOP ] && { echo "$(ts) $CHAIN_STOP present: not starting stage A"; exit 0; }
read -r NPA NDA NEA NFA <<< "$(check_dir $A)"
echo "$(ts) stage A: arm A before start: plan keys $NPA, recorded $NDA, error records $NEA, failures $NFA; removing $A/STOP"
rm -f $A/STOP
bash $WM_REPO/scripts/wm_c3_campaign.sh A
rc=$?
read -r NPA NDA NEA NFA <<< "$(check_dir $A)"
echo "$(ts) stage A exit $rc: plan keys $NPA, recorded $NDA, error records $NEA, failures $NFA"
[ -e $A/STOP ] && echo "$(ts) STOP in $A: stage A stopped"
echo "$(ts) chain done"
