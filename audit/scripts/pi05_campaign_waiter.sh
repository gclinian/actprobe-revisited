#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] OBSOLETE: this waiter can place a worker on GPU 0, which is broken (DECISIONS.md 2026-11-19).
echo "[gpu1_guard] REFUSED: obsolete waiter that may use GPU 0 ($0)" >&2; exit 97
# [exp-P5] Waiter for the pi0.5 campaign 6 worker on GPU 0. Run in tmux ap-pi05-wait, log logs/rollout/pi05_campaign_waiter.log.
#  Every 60 s: wait until (1) no tmux session ^ap-pi0diag- exists (the pi0 diagnosis of [exp-D0] on GPU 0) AND
#  (2) GPU 0 has >= MIN_FREE_MIB (default 13107 = 12.8 GiB) free AND (3) no pi0.5 worker is bound to GPU 0.
#  Then: if tmux ap-pi05-campaign6 runs -> add worker w0 on GPU 0 with the SAME launch id (campaign_pi05.sh add);
#        otherwise start the campaign with w0 alone (campaign_pi05.sh start/resume).
#  The worker loop keeps the same conditions (memory guard MIN_FREE_MIB, WAIT_NO_SESS=ap-pi0diag-) before every restart.
#  Watchdog: first episode of w0 within WATCH_S (20 min) of its python start, no Traceback/ERROR in its log; on a
#  problem: journal line; if the waiter started the session itself -> campaign_pi05.sh stop; if it only added w0 ->
#  touch nothing else (w1 keeps running), only the worker loop's own restart logic applies.
#  Gives up after GIVEUP_S (8 h) without a start: log + journal line, exit.
# Never touches sessions or processes that are not ours.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
NAME=${NAME:-campaign6}; PRESET=${PRESET:-pi05_l10_lean}
CAMP_ROOT=${CAMP_ROOT:-$RUN_DIR/data/pi05_nominal}   # override only for tests in scratch/
export CAMP_ROOT
CAMP=$CAMP_ROOT/$NAME
JOURNAL=${JOURNAL:-$RUN_DIR/JOURNAL.md}
SESS=ap-pi05-$NAME
GPU=${GPU:-0}; W=${W:-w0}
MIN_FREE_MIB=${MIN_FREE_MIB:-13107}
BLOCK=${BLOCK:-ap-pi0diag-}
GIVEUP_S=${GIVEUP_S:-28800}
WATCH_S=${WATCH_S:-1200}
LOGD=${LOG_DIR:-$RUN_DIR/logs/rollout}
export LOG_DIR=$LOGD
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-P5] pi0.5 waiter: $*" >> $JOURNAL; }
free_mib() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $1 2>/dev/null | tr -d ' '; }
blocking() { tmux ls -F '#S' 2>/dev/null | grep -E "^$BLOCK" | tr '\n' ' '; }
busy() {
  local c=0 p
  for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi05 worker"); do
    [ "$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')" = "$GPU" ] && c=$((c + 1))
  done
  c=$((c + $(pgrep -u $(id -u) -af "bash .*worker_loop_pi05.sh " | awk -v g=$GPU '{for (i=1;i<=NF;i++) if ($i ~ /worker_loop_pi05.sh$/) {if ($(i+3)==g) n++}} END {print n+0}')))
  echo $c
}
ep_done() {  # $1 worker $2 launch -> finished (no error) episodes of that worker in that launch
  python3 - "$CAMP/episodes.jsonl" "$1" "$2" <<'EOF'
import json, sys
n = 0
try:
    for l in open(sys.argv[1]):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get("worker") == sys.argv[2] and r.get("launch") == sys.argv[3] and not r.get("error"):
            n += 1
except FileNotFoundError:
    pass
print(n)
EOF
}
t0=$(date +%s); last=0
log "waiter start: $W on GPU $GPU when no session ^$BLOCK, >= $MIN_FREE_MIB MiB free, no pi0.5 worker on GPU $GPU; give up after $((GIVEUP_S / 3600)) h"
while true; do
  [ -e $CAMP/STOP ] && { log "STOP file in $CAMP -> exit without starting $W"; jr "STOP present in $NAME, $W on GPU $GPU not started"; exit 0; }
  f=$(free_mib $GPU); b=$(blocking); nb=$(busy)
  if [ -z "$b" ] && [[ "$f" =~ ^[0-9]+$ ]] && [ "$f" -ge "$MIN_FREE_MIB" ] && [ "$nb" -eq 0 ]; then break; fi
  if [ $(( $(date +%s) - t0 )) -ge $GIVEUP_S ]; then
    log "GAVE UP after $((GIVEUP_S / 3600)) h: blocking sessions '${b}', GPU $GPU free ${f} MiB (need $MIN_FREE_MIB), pi0.5 workers on GPU $GPU: $nb"
    jr "GAVE UP after $((GIVEUP_S / 3600)) h: $W on GPU $GPU never started (blocking sessions '${b}', GPU $GPU free ${f} MiB, need $MIN_FREE_MIB)"
    exit 1
  fi
  if [ $(( $(date +%s) - last )) -ge 600 ]; then log "waiting: blocking sessions '${b}' GPU $GPU free ${f} MiB, pi0.5 workers on GPU $GPU: $nb"; last=$(date +%s); fi
  sleep 60
done
off=$(wc -l < $LOGD/pi05_${NAME}_${W}.log 2>/dev/null || echo 0)
if tmux has-session -t "=$SESS" 2>/dev/null; then MODE=add; else MODE=start; [ -s $CAMP/plan.jsonl ] && MODE=resume; fi
log "conditions met (GPU $GPU free ${f} MiB) -> campaign_pi05.sh $MODE with $W on GPU $GPU"
WORKERS="$W:$GPU:$MIN_FREE_MIB" WAIT_NO_SESS="$BLOCK" bash $RUN_DIR/src/aprollout/campaign_pi05.sh $MODE $NAME $PRESET
rc=$?
LAUNCH=$(tail -n 1 $CAMP/launches.txt 2>/dev/null | awk '{print $1}')
if [ $rc -ne 0 ] || [ -z "$LAUNCH" ]; then log "campaign_pi05.sh $MODE FAILED (rc $rc)"; jr "campaign_pi05.sh $MODE $W GPU $GPU FAILED (rc $rc)"; exit 1; fi
jr "$MODE: $W on GPU $GPU joined $SESS (launch $LAUNCH; GPU $GPU free before ${f} MiB); log logs/rollout/pi05_${NAME}_${W}.log"
LG=$LOGD/pi05_${NAME}_${W}.log; t_py=""
while true; do
  if tail -n +$((off + 1)) "$LG" 2>/dev/null | grep -qE "Traceback|ERROR "; then
    WHY="$W log shows: $(tail -n +$((off + 1)) "$LG" | grep -E -m1 "Traceback|ERROR " | cut -c1-200)"; break; fi
  if [ "$(ep_done $W $LAUNCH)" -ge 1 ]; then log "$W first episode finished OK"; jr "$W (GPU $GPU) first episode finished OK"; WHY=""; break; fi
  if [ -z "$t_py" ] && tail -n +$((off + 1)) "$LG" 2>/dev/null | grep -q "worker_loop_pi05 $W start"; then t_py=$(date +%s); log "$W python worker started"; fi
  if [ -n "$t_py" ] && [ $(( $(date +%s) - t_py )) -ge $WATCH_S ]; then WHY="no finished episode of $W $((WATCH_S / 60)) min after its python worker started"; break; fi
  if ! tmux has-session -t "=$SESS" 2>/dev/null; then WHY="session $SESS vanished"; break; fi
  sleep 30
done
if [ -n "$WHY" ]; then
  if [ $MODE = add ]; then log "WARNING: $WHY (other workers not touched)"; jr "WARNING $W GPU $GPU: $WHY (campaign not stopped)"
  else bash $RUN_DIR/src/aprollout/campaign_pi05.sh stop $NAME; log "PROBLEM: $WHY -> STOP"; jr "PROBLEM at first episode: $WHY -> campaign_pi05.sh stop $NAME"; fi
fi
nvidia-smi --query-gpu=index,memory.used,memory.free,utilization.gpu,temperature.gpu --format=csv,noheader
log "waiter done"
