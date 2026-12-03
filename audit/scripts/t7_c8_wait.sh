#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] Waiter ap-c8-wait (GPU 1 only): campaign 8 starts when campaign 7 is complete (every key finished, or crashed with all 3
# attempts used: scripts/t7_campaign_done.py) AND its tmux session ap-roll-campaign7 has ended (no more than 6 of our
# workers in total) AND results/perturb_rep/validation_gate.json passes; same worker layout rules (t7_lib.sh run_slots).
# Gives up 16 h after start. Log: logs/perturb_rep/c8_wait.log.
#   tmux new-session -d -s ap-c8-wait "bash scripts/t7_c8_wait.sh >> logs/perturb_rep/c8_wait.log 2>&1"
source ${ACTPROBE_AUDIT_ROOT}/scripts/t7_lib.sh
cd $RUN
DEADLINE=$(( $(date +%s) + 16 * 3600 ))
log "c8 waiter start; deadline $(date -d @$DEADLINE '+%F %T')"
last=0
while true; do
  [ -e data/smolvla_nominal/campaign8/STOP ] && { log "STOP"; exit 0; }
  if python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign7 >/dev/null && ! has_sess ap-roll-campaign7; then
    G8=$(python3 -c "import json;d=json.load(open('results/perturb_rep/validation_gate.json'));print(int(d['complete'] and d['pass_']))" 2>/dev/null)
    if [ "$G8" = 1 ]; then
      jn "ap-c8-wait: campaign 7 complete ($(python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign7)) -> starting campaign 8"
      run_slots campaign8 aprollout.rollout_perturb_rep perturb_rep_l10 $DEADLINE
      log "c8 waiter done (rc $?)"; exit 0
    else
      jn "ap-c8-wait: campaign 7 complete but the campaign-8 validation gate does not pass -> campaign 8 NOT launched"; exit 4
    fi
  fi
  if [ $(date +%s) -ge $DEADLINE ]; then jn "ap-c8-wait: gave up after 16 h waiting for campaign 7 ($(python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign7 2>&1))"; exit 2; fi
  [ $(( $(date +%s) - last )) -ge 1800 ] && { log "waiting: campaign 7 $(python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign7 2>&1); session ap-roll-campaign7 $(has_sess ap-roll-campaign7 && echo running || echo absent)"; last=$(date +%s); }
  sleep 120
done
