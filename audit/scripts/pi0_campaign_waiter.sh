#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] OBSOLETE: this waiter can place a worker on GPU 0, which is broken (DECISIONS.md 2026-11-19).
echo "[gpu1_guard] REFUSED: obsolete waiter that may use GPU 0 ($0)" >&2; exit 97
# [exp-P0] Waiter for the pi0 campaign (data/pi0_nominal/campaign3, preset pi0_l10). Run in tmux ap-pi0-wait,
# log logs/rollout/pi0_campaign_waiter.log.
#  1. wait until results/own/audit/MILESTONE_final exists OR tmux session ap-own-audit-final is gone (= trainings
#     ended; time first observed = T_END). Then place the FIRST worker (w0), checking every 60 s:
#       GPU 1 if it has >= MIN_FREE_MIB free (preferred: GPU 0 had 4 CUDA illegal-memory-access failures today);
#       GPU 0 only if GPU 1 has lacked the memory for > FALLBACK_S (30 min) after T_END and GPU 0 has the memory.
#     Give up with a journal line at GIVEUP (20:00) if w0 could not be started.
#  2. launch: WORKERS="w0:<gpu>" bash src/aprollout/campaign_pi0.sh start campaign3 pi0_l10
#     watchdog: if the w0 log shows a Traceback/ERROR, or no episode of this launch has finished 20 min after the
#     python worker started -> campaign_pi0.sh stop campaign3 + journal line + exit.
#  3. add w1 on the OTHER GPU with the SAME launch id (safe: Queue.next_unit treats units claimed in the current launch
#     as taken; recover_orphans only looks at the worker's own name; a NEW launch id would re-run in-progress units) as
#     soon as that GPU has >= MIN_FREE_MIB free (re-check every 5 min). Never a second pi0 worker on a GPU. Watch w1's
#     first episode (journal line on problems, no stop). Exit when both workers run. If the other GPU never has room,
#     the campaign runs with one worker; the waiter keeps checking until the campaign ends or STOP appears.
# Never touches other sessions or other users' processes. worker_loop_pi0.sh itself re-checks memory before EVERY
# (re)start and stops restarting a worker after 3 CUDA crashes within 1 h (journal line, crashed_keys.txt).
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
NAME=campaign3; PRESET=pi0_l10
CAMP=$RUN_DIR/data/pi0_nominal/$NAME
SESS=ap-pi0-$NAME
MIN_FREE_MIB=${MIN_FREE_MIB:-12800}   # 12.5 GiB
GIVEUP=${GIVEUP:-20:00}
FALLBACK_S=${FALLBACK_S:-1800}
WATCH_S=${WATCH_S:-1200}
LOGD=$RUN_DIR/logs/rollout
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-P0] pi0 waiter: $*" >> $RUN_DIR/JOURNAL.md; }
now_ge() { [ "$(date +%H%M)" -ge "$(echo $1 | tr -d :)" ]; }
free_mib() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $1 2>/dev/null | tr -d ' '; }
audit_done() { [ -e $RUN_DIR/results/own/audit/MILESTONE_final ] || ! tmux has-session -t =ap-own-audit-final 2>/dev/null; }
n_pi0_workers() { pgrep -f "aprollout.rollout_pi0 worker --campaign $CAMP " | wc -l; }
has_window() { tmux list-windows -t "=$SESS:" -F '#W' 2>/dev/null | grep -qx "$1"; }
ep_done() {  # $1 worker $2 launch -> prints number of finished (no error) episodes of that worker in that launch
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
# watch the first episode of worker $1 (log $2, log line offset $3, launch $4); returns 0 ok, 1 problem (reason in WHY)
watch_first() {
  local w=$1 lg=$2 off=$3 L=$4 t_py=""
  while true; do
    if tail -n +$((off + 1)) "$lg" 2>/dev/null | grep -qE "Traceback|ERROR "; then
      WHY="$w log shows: $(tail -n +$((off + 1)) "$lg" | grep -E -m1 "Traceback|ERROR " | cut -c1-200)"; return 1; fi
    if [ "$(ep_done $w $L)" -ge 1 ]; then return 0; fi
    if [ -z "$t_py" ] && tail -n +$((off + 1)) "$lg" 2>/dev/null | grep -q "worker_loop_pi0 $w start"; then
      t_py=$(date +%s); log "$w python worker started; first episode expected within $((WATCH_S / 60)) min"; fi
    if [ -n "$t_py" ] && [ $(( $(date +%s) - t_py )) -ge $WATCH_S ]; then
      WHY="no finished episode of $w $((WATCH_S / 60)) min after its python worker started"; return 1; fi
    if [ -z "$t_py" ] && now_ge $GIVEUP; then WHY="$w still waiting for GPU memory at $GIVEUP"; return 1; fi
    if ! tmux has-session -t "=$SESS" 2>/dev/null; then WHY="session $SESS vanished during the first episode"; return 1; fi
    sleep 30
  done
}

log "waiter start: MIN_FREE_MIB=$MIN_FREE_MIB GIVEUP=$GIVEUP FALLBACK_S=$FALLBACK_S; first worker prefers GPU 1"
last=0; T_END=""
while true; do
  if tmux has-session -t "=$SESS" 2>/dev/null; then log "$SESS already exists -> not launching, exit"; jr "$SESS already existed, nothing launched"; exit 1; fi
  if [ -e $CAMP/STOP ]; then log "STOP file present in $CAMP -> exit without launch"; jr "STOP present, campaign not launched"; exit 0; fi
  f0=$(free_mib 0); f1=$(free_mib 1); G1=""
  if [ -z "$T_END" ] && audit_done; then T_END=$(date +%s); log "trainings ended (audit milestone / session gone); GPU0 free ${f0} GPU1 free ${f1} MiB"; fi
  if [ -n "$T_END" ]; then
    if [[ "$f1" =~ ^[0-9]+$ ]] && [ "$f1" -ge "$MIN_FREE_MIB" ]; then G1=1; FREE1ST=$f1
    elif [ $(( $(date +%s) - T_END )) -gt $FALLBACK_S ] && [[ "$f0" =~ ^[0-9]+$ ]] && [ "$f0" -ge "$MIN_FREE_MIB" ]; then
      G1=0; FREE1ST=$f0; log "GPU 1 lacked ${MIN_FREE_MIB} MiB for > $((FALLBACK_S / 60)) min after the trainings ended -> first worker on GPU 0"
    fi
  fi
  [ -n "$G1" ] && break
  if now_ge $GIVEUP; then
    log "gave up at $GIVEUP: trainings ended=$([ -n "$T_END" ] && echo yes || echo no), GPU0 free ${f0}, GPU1 free ${f1} MiB"
    jr "GAVE UP at $GIVEUP: w0 not started (trainings ended: $([ -n "$T_END" ] && echo yes || echo no); GPU 0 free ${f0}, GPU 1 free ${f1} MiB, need $MIN_FREE_MIB); campaign3 not launched"
    exit 1
  fi
  if [ $(( $(date +%s) - last )) -ge 600 ]; then
    log "waiting: trainings ended=$([ -n "$T_END" ] && echo yes || echo no) MILESTONE_final=$([ -e $RUN_DIR/results/own/audit/MILESTONE_final ] && echo yes || echo no) GPU0 free ${f0} GPU1 free ${f1} MiB"
    last=$(date +%s)
  fi
  sleep 60
done
G2=$((1 - G1))
log "conditions met -> launching w0 on GPU $G1 (free ${FREE1ST} MiB); second worker w1 later on GPU $G2"
off0=$(wc -l < $LOGD/pi0_${NAME}_w0.log 2>/dev/null || echo 0)
WORKERS="w0:$G1" bash $RUN_DIR/src/aprollout/campaign_pi0.sh start $NAME $PRESET
rc=$?
LAUNCH=$(tail -n 1 $CAMP/launches.txt 2>/dev/null | awk '{print $1}')
if [ $rc -ne 0 ] || [ -z "$LAUNCH" ] || ! tmux has-session -t "=$SESS" 2>/dev/null; then
  log "launch FAILED (rc $rc, launch '$LAUNCH')"; jr "campaign_pi0.sh start FAILED (rc $rc); nothing running"; exit 1
fi
jr "launched campaign3 (pi0_l10) w0 on GPU $G1, launch $LAUNCH, tmux $SESS (GPU $G1 free before ${FREE1ST} MiB); log logs/rollout/pi0_${NAME}_w0.log"
if ! watch_first w0 $LOGD/pi0_${NAME}_w0.log $off0 $LAUNCH; then
  bash $RUN_DIR/src/aprollout/campaign_pi0.sh stop $NAME
  log "PROBLEM: $WHY -> STOP requested"; jr "PROBLEM at first episode: $WHY -> campaign_pi0.sh stop campaign3"; exit 1
fi
log "w0 first episode finished OK"
jr "w0 first episode finished OK (launch $LAUNCH)"

# ---- add w1 on the other GPU ($G2) with the same launch id
last=0
while true; do
  if [ -e $CAMP/STOP ]; then log "STOP present -> not adding w1, exit"; jr "STOP present, w1 not added"; exit 0; fi
  if ! tmux has-session -t "=$SESS" 2>/dev/null; then log "$SESS gone (campaign ended?) -> exit"; jr "$SESS ended before w1 could be added (GPU $G2 never had ${MIN_FREE_MIB} MiB free)"; exit 0; fi
  if has_window w1 || pgrep -f "aprollout.rollout_pi0 worker --campaign $CAMP --worker w1 " >/dev/null; then
    log "w1 already exists -> exit"; exit 0; fi
  f2=$(free_mib $G2); nw=$(n_pi0_workers)
  if [[ "$f2" =~ ^[0-9]+$ ]] && [ "$f2" -ge "$MIN_FREE_MIB" ] && [ "$nw" -le 1 ]; then break; fi
  if [ $(( $(date +%s) - last )) -ge 1800 ]; then log "w1 waiting: GPU $G2 free ${f2} MiB (need $MIN_FREE_MIB), pi0 workers running $nw"; last=$(date +%s); fi
  sleep 300
done
off1=$(wc -l < $LOGD/pi0_${NAME}_w1.log 2>/dev/null || echo 0)
tmux new-window -t "=$SESS:" -n w1 "MAX_RESTARTS=30 MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN_DIR/src/aprollout/worker_loop_pi0.sh $CAMP w1 $G2 $LAUNCH >> $LOGD/pi0_${NAME}_w1.log 2>&1"
echo "$LAUNCH add workers=[w1:$G2] (pi0_campaign_waiter.sh, same launch id)" >> $CAMP/launches.txt
log "added w1 on GPU $G2 (launch $LAUNCH, GPU $G2 free before ${f2} MiB)"
jr "added w1 on GPU $G2 to $SESS with the same launch id $LAUNCH (GPU $G2 free before ${f2} MiB); log logs/rollout/pi0_${NAME}_w1.log"
if watch_first w1 $LOGD/pi0_${NAME}_w1.log $off1 $LAUNCH; then
  log "w1 first episode finished OK"; jr "w1 first episode finished OK; both workers running; waiter exits"
else
  log "WARNING w1: $WHY (not stopping; worker_loop restart logic applies)"; jr "WARNING w1: $WHY (campaign not stopped; w0 continues)"
fi
nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader
log "waiter done"
