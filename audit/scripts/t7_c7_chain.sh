#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Waiter ap-c7-wait (GPU 1 only, lead decision 2026-11-19 ~11:00):
#  (1) validation of campaigns 7 + 8 with ONE worker process on GPU 1 as soon as GPU 1 has >= VAL_FREE (6900) MiB free
#      (>= 5 GB free and >= 4 GB still free after the ~2.6 GB worker); the worker's own guard re-checks the same;
#  (2) scripts/sensor_validate.py + perturb_rep_validate.py + t7_validation_md.py -> results/{sensor,perturb_rep}/
#      validation.md + validation_gate.json;
#  (3) campaign 7 launched ONLY if its gate passes (t7_lib.sh run_slots: after campaign 5 has ended, 5 workers, 6 when
#      the pi0.5 session is gone). Gives up 16 h after start. Log: logs/sensor/c7_chain.log.
#   tmux new-session -d -s ap-c7-wait "bash scripts/t7_c7_chain.sh >> logs/sensor/c7_chain.log 2>&1"
source ${ACTPROBE_AUDIT_ROOT}/scripts/t7_lib.sh
cd $RUN
VAL_FREE=${VAL_FREE:-6900}
DEADLINE=$(( $(date +%s) + 16 * 3600 ))
VDIRS="_validate_sensor/a_sd0 _validate_sensor/bcd_sd2 _validate_sensor/c_sd0 _validate_sensor/d_rerun _validate_perturb_rep/reg0 _validate_perturb_rep/rep"
vdone() { for d in $VDIRS; do python3 scripts/t7_campaign_done.py data/smolvla_nominal/$d >/dev/null 2>&1 || return 1; done; return 0; }
log "c7 chain start (GPU 1 only); deadline $(date -d @$DEADLINE '+%F %T')"
attempt=0; last=0
while ! vdone; do
  [ $(date +%s) -ge $DEADLINE ] && { jn "ap-c7-wait: gave up after 16 h, validation incomplete"; exit 2; }
  [ -e data/smolvla_nominal/campaign7/STOP ] && { log "STOP"; exit 0; }
  f=$(free_mib 1)
  if [[ "$f" =~ ^[0-9]+$ ]] && [ "$f" -ge $VAL_FREE ]; then
    attempt=$((attempt+1)); log "validation attempt $attempt on GPU 1 (free $f MiB)"
    jn "ap-c7-wait: validation attempt $attempt started on GPU 1 (free $f MiB; one worker process)"
    GPU=1 MIN_FREE_MIB=$VAL_FREE bash scripts/t7_validate_run.sh >> logs/sensor/t7_validate_run.log 2>&1
    if [ $attempt -ge 6 ] && ! vdone; then jn "ap-c7-wait: validation still incomplete after 6 attempts -> stop, campaign 7 NOT launched"; exit 3; fi
  elif [ $(( $(date +%s) - last )) -ge 1800 ]; then
    log "waiting for GPU 1 free >= $VAL_FREE MiB (now '$f')"; last=$(date +%s)
  fi
  sleep 60
done
log "validation episodes complete -> checks"
( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=""
  python scripts/sensor_validate.py > logs/sensor/sensor_validate_out.txt 2>&1
  python scripts/perturb_rep_validate.py > logs/sensor/perturb_rep_validate_out.txt 2>&1
  python scripts/t7_validation_md.py 2>&1 )
G7=$(python3 -c "import json;d=json.load(open('results/sensor/validation_gate.json'));print(int(d['complete'] and d['pass_']))" 2>/dev/null)
G8=$(python3 -c "import json;d=json.load(open('results/perturb_rep/validation_gate.json'));print(int(d['complete'] and d['pass_']))" 2>/dev/null)
jn "ap-c7-wait: validation written (results/sensor/validation.md gate=$G7, results/perturb_rep/validation.md gate=$G8)"
if [ "$G7" != 1 ]; then jn "ap-c7-wait: campaign 7 NOT launched (validation gate fails or missing; see results/sensor/validation.md)"; exit 4; fi
run_slots campaign7 aprollout.rollout_sensor sensor_l10 $DEADLINE
log "c7 chain done (rc $?)"
