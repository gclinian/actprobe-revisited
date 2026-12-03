#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0P] OBSOLETE: this waiter can place a worker on GPU 0, which is broken (DECISIONS.md 2026-11-19).
echo "[gpu1_guard] REFUSED: obsolete waiter that may use GPU 0 ($0)" >&2; exit 97
# [exp-P0] Waiter 2: start (or restart) pi0 worker w0 on GPU 1 in campaign NAME (default campaign3b, lean mode; first
# used for campaign3 after the lead stopped w0 at 14:07 for GPU-1 headroom) with the SAME launch id as the running
# worker(s) (last line of launches.txt). Run in tmux ap-pi0-wait2, log logs/rollout/pi0_w0_restart_waiter.log.
# Condition (re-checked every 5 min): tmux session ap-roll-campaign2 no longer exists AND GPU 1 has >= MIN_FREE_MIB
# (16000) MiB free. The restarted worker loop also uses MIN_FREE_MIB=16000 for every (re)start. Gives up at GIVEUP
# (23:00) with a journal line. Never a second pi0 worker on GPU 1 (checks python workers' CUDA_VISIBLE_DEVICES and the
# worker loops' GPU argument); never touches other users' processes or other sessions' windows.
# Why the same launch id: Queue.next_unit first returns units claimed by THIS worker name in THIS launch that still have
# unfinished keys (a restarted worker continues its own unit; crash-recorded keys count as done and are skipped), then
# the first unit not claimed by anybody in this launch -> units of the other worker stay 'taken', nothing runs twice.
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
cd $RUN_DIR
NAME=${NAME:-campaign3b}
CAMP=$RUN_DIR/data/pi0_nominal/$NAME
SESS=ap-pi0-$NAME
W=w0; G=1
MIN_FREE_MIB=${MIN_FREE_MIB:-16000}
GIVEUP=${GIVEUP:-23:00}
WATCH_S=${WATCH_S:-1200}
LOGD=$RUN_DIR/logs/rollout
WLOG=$LOGD/pi0_${NAME}_${W}.log
log() { echo "[$(date '+%F %T')] $*"; }
jr() { echo "- $(date '+%H:%M') [exp-P0] pi0 GPU-1 waiter ($NAME): $*" >> $RUN_DIR/JOURNAL.md; }
now_ge() { [ "$(date +%H%M)" -ge "$(echo $1 | tr -d :)" ]; }
free_mib() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $1 2>/dev/null | tr -d ' '; }
pi0_on_gpu() {  # number of pi0 python workers + worker loops (any campaign) of this user bound to GPU $1
  local n=0 p cvd
  for p in $(pgrep -u $(id -u) -f "aprollout.rollout_pi0 worker"); do
    cvd=$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^CUDA_VISIBLE_DEVICES=//p')
    [ "$cvd" = "$1" ] && n=$((n + 1))
  done
  # worker loops waiting for memory have no python child yet: args = <camp> <worker> <gpu> <launch>
  n=$((n + $(pgrep -u $(id -u) -af "bash .*worker_loop_pi0.sh " | awk -v g=$1 '{for (i=1;i<=NF;i++) if ($i ~ /worker_loop_pi0.sh$/) {if ($(i+3)==g) c++}} END {print c+0}')))
  echo $n
}
w0_running() { pgrep -u $(id -u) -f "worker_loop_pi0.sh $CAMP $W |aprollout.rollout_pi0 worker --campaign $CAMP --worker $W " >/dev/null; }

LAUNCH=$(tail -n 1 $CAMP/launches.txt | awk '{print $1}')
[ -n "$LAUNCH" ] || { log "no launch id -> exit"; jr "no launch id in launches.txt, w0 not restarted"; exit 1; }
log "waiter2 start: restart $W on GPU $G (launch $LAUNCH) when ap-roll-campaign2 is gone AND GPU $G free >= $MIN_FREE_MIB MiB; give up $GIVEUP"
last=0
while true; do
  if [ -e $CAMP/STOP ]; then log "STOP present -> exit"; jr "STOP present in $NAME, w0 not started"; exit 0; fi
  if w0_running; then log "$W already running -> exit"; jr "$W already running, nothing done"; exit 0; fi
  c2=$(tmux has-session -t =ap-roll-campaign2 2>/dev/null && echo running || echo gone)
  f=$(free_mib $G); np=$(pi0_on_gpu $G)
  if [ "$c2" = gone ] && [[ "$f" =~ ^[0-9]+$ ]] && [ "$f" -ge "$MIN_FREE_MIB" ] && [ "$np" -eq 0 ]; then break; fi
  if now_ge $GIVEUP; then
    log "gave up at $GIVEUP: campaign2 $c2, GPU $G free ${f} MiB, pi0 on GPU $G: $np"
    jr "GAVE UP at $GIVEUP: w0 not restarted (ap-roll-campaign2 $c2; GPU $G free ${f} MiB, need $MIN_FREE_MIB; pi0 procs on GPU $G: $np); $NAME continues with w1 only"
    exit 1
  fi
  if [ $(( $(date +%s) - last )) -ge 1800 ]; then log "waiting: campaign2 $c2, GPU $G free ${f} MiB, pi0 procs on GPU $G: $np"; last=$(date +%s); fi
  sleep 300
done
off=$(wc -l < $WLOG 2>/dev/null || echo 0)
C="MAX_RESTARTS=30 MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN_DIR/src/aprollout/worker_loop_pi0.sh $CAMP $W $G $LAUNCH >> $WLOG 2>&1"
if tmux has-session -t "=$SESS" 2>/dev/null; then tmux new-window -t "=$SESS:" -n $W "$C"
else tmux new-session -d -s $SESS -n $W "$C"; fi
echo "$LAUNCH restart workers=[$W:$G] (pi0_w0_restart_waiter.sh, same launch id, MIN_FREE_MIB=$MIN_FREE_MIB)" >> $CAMP/launches.txt
log "restarted $W on GPU $G (launch $LAUNCH, GPU free before ${f} MiB)"
jr "restarted $W on GPU $G in $SESS with the same launch id $LAUNCH (ap-roll-campaign2 gone, GPU $G free before ${f} MiB, worker loop MIN_FREE_MIB=$MIN_FREE_MIB); log logs/rollout/pi0_${NAME}_${W}.log"
# watch the first episode of the restarted worker (journal line on problems; w1 is not affected)
t0=$(date +%s); t_py=""
while true; do
  if tail -n +$((off + 1)) $WLOG 2>/dev/null | grep -qE "Traceback|ERROR "; then
    m=$(tail -n +$((off + 1)) $WLOG | grep -E -m1 "Traceback|ERROR " | cut -c1-200); log "PROBLEM: $m"; jr "WARNING restarted $W: log shows '$m' (not stopped; worker loop restart/crash limit applies)"; break; fi
  if tail -n +$((off + 1)) $WLOG 2>/dev/null | grep -qE "^\[[0-9:]+\] nom_.* -> "; then log "$W first episode after restart finished"; jr "restarted $W: first episode finished OK"; break; fi
  [ -z "$t_py" ] && tail -n +$((off + 1)) $WLOG 2>/dev/null | grep -q "worker_loop_pi0 $W start" && t_py=$(date +%s)
  if [ -n "$t_py" ] && [ $(( $(date +%s) - t_py )) -ge $WATCH_S ]; then log "no episode $((WATCH_S / 60)) min after start"; jr "WARNING restarted $W: no finished episode $((WATCH_S / 60)) min after its python worker started (not stopped)"; break; fi
  if [ -z "$t_py" ] && [ $(( $(date +%s) - t0 )) -ge 3600 ]; then log "worker loop still waiting for memory after 60 min"; jr "NOTE restarted $W: worker loop still waiting for GPU memory 60 min after restart"; break; fi
  sleep 30
done
log "waiter2 done"
