#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-C10P] Launch the m = 12 extension of campaign 10 (rules DR-B1 / DR-B2, "in between" -> m = 12 continuations on
# the same rollouts at the undecided branch time): continuations 4-11 of campaign 10's base rollouts and branch calls.
# Plan data/smolvla_nominal/campaign10_m12 (scripts/c10_plan_m12.py --q both, from campaign 10's LOCKED plan; never
# campaign 10's own directory), module aprollout.c10_branch_m12, GPU 1. Copy of scripts/c10_launch.sh, adapted.
#
#   rm data/smolvla_nominal/campaign10_m12/STOP && bash scripts/c10m12_launch.sh --q 25|50|both [workers]   (default 7, max 8)
#
# --q selects which branch time's units are run (worker filter C10M12_Q; the plan holds both, locked once). Seeds:
# branch_seed = crc32(f"c10branch|{base_key}|q{25|50}|cont{i}") % 2**31 for i = 4..11 (campaign 10: i = 0..3; the
# index is part of the hashed string, and the plan check verifies distinctness and disjointness from campaign 10's).
# Refuses (exit 2, nothing started) unless ALL of:
#   1. --q is 25, 50 or both and the plan contains that branch time;
#   2. results/gpu0_rerun/RERUNS_DONE exists;
#   3. data/smolvla_nominal/campaign10_m12/STOP does not exist (created with the plan; remove it deliberately);
#   4. sha256 of plan.jsonl / units.jsonl == the extension's LOCK.json, campaign 10's LOCK.json unchanged since the
#      extension was planned, every base file == campaign 10's LOCK, and scripts/c10_plan_m12.py --check regenerates
#      the identical plan from campaign 10's locked plan;
#   5. tmux ap-roll-campaign10m12 does not exist AND campaign 10's session ap-roll-campaign10 is not running;
#   6. GPU numbering verified (python -m gpuguard), GPU 1 has >= MIN_FREE_MIB (default 7000) free;
#   7. projected disk (run directory now + chosen episodes x 1.1 MB) < 80 GB (warning if du takes > 5 min).
# Then one scripts/t7_worker_loop.sh window per worker (CUDA_VISIBLE_DEVICES=1, MUJOCO_EGL_DEVICE_ID=1, gpu1_guard.sh,
# per-start memory guard), env C10M12_Q set; the python worker checks STOP, the extension LOCK and gpuguard before
# loading the policy. Logs logs/rollout/campaign_campaign10m12_w<i>.log. Progress:
# python3 scripts/t7_campaign_done.py data/smolvla_nominal/campaign10_m12 (counts all units of the plan); stop: touch .../STOP.
#
# Test mode: C10M12_DRYRUN=1 runs every check and prints the tmux commands instead of running them; only then may
# C10M12_CAMP, C10M12_RERUNS_DONE, C10M12_SESSION and C10M12_C10SESSION point elsewhere.
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
Q=""; N=7
while [ $# -gt 0 ]; do
  case "$1" in
    --q) Q=${2:-}; shift 2 ;;
    --q=*) Q=${1#--q=}; shift ;;
    *) N=$1; shift ;;
  esac
done
DRY=${C10M12_DRYRUN:-0}
CAMP=$RUN/data/smolvla_nominal/campaign10_m12
DONE=$RUN/results/gpu0_rerun/RERUNS_DONE
SESS=ap-roll-campaign10m12
C10SESS=ap-roll-campaign10
if [ "$DRY" = "1" ]; then CAMP=${C10M12_CAMP:-$CAMP}; DONE=${C10M12_RERUNS_DONE:-$DONE}; SESS=${C10M12_SESSION:-$SESS}; C10SESS=${C10M12_C10SESSION:-$C10SESS}; fi
MIN_FREE_MIB=${MIN_FREE_MIB:-7000}
MODULE=aprollout.c10_branch_m12
PER_WORKER_MIB=2700; RESERVE_MIB=4000; EP_MB=1.1; DISK_LIMIT_GB=80
say() { echo "[c10m12_launch $(date '+%F %T')] $*"; }
refuse() { echo "[c10m12_launch] REFUSED: $*" >&2; exit 2; }

case "$Q" in 25) QF=0.25 ;; 50) QF=0.5 ;; both) QF="" ;; *) refuse "--q must be 25, 50 or both (got '$Q')" ;; esac
[[ "$N" =~ ^[0-9]+$ ]] && [ "$N" -ge 1 ] && [ "$N" -le 8 ] || refuse "workers must be 1..8 (got '$N')"
[ -e "$DONE" ] || refuse "$DONE does not exist (the GPU-0 re-runs are not declared finished)"
[ -e "$CAMP/STOP" ] && refuse "$CAMP/STOP exists (created with the plan; remove it deliberately to launch)"
for f in plan.jsonl units.jsonl meta.json LOCK.json; do [ -s "$CAMP/$f" ] || refuse "$CAMP/$f missing (plan: python -B scripts/c10_plan_m12.py --q both)"; done
# 4a. hashes: extension LOCK, campaign 10 LOCK unchanged, base files == campaign 10's LOCK; count of the chosen q
NEP=$(python3 - "$CAMP" "$RUN" "$QF" <<'EOF'
import hashlib, json, sys
from pathlib import Path
camp, run, qf = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
lock = json.load(open(camp / "LOCK.json"))
c10 = run / "data/smolvla_nominal/campaign10"
c10lock = json.load(open(c10 / "LOCK.json"))
plan = [json.loads(l) for l in open(camp / "plan.jsonl") if l.strip()]
bad = [f for f in ("plan.jsonl", "units.jsonl") if sha(camp / f) != lock["sha256"][f]]
if sha(c10 / "LOCK.json") != lock["c10_lock_sha256"]:
    bad.append("campaign 10 LOCK.json changed since the extension was planned")
for f in sorted({p["base_file"] for p in plan}):
    if c10lock["base_sha256"].get(f) is None or not (run / f).exists() or sha(run / f) != c10lock["base_sha256"][f]:
        bad.append(f)
if len(plan) != lock["n_episodes"]:
    bad.append(f"n_episodes {len(plan)} != {lock['n_episodes']}")
qs = {p["branch_q"] for p in plan}
want = {0.25, 0.5} if qf == "" else {float(qf)}
if not want <= qs:
    bad.append(f"plan holds branch times {sorted(qs)}, --q asks for {sorted(want)}")
if bad:
    print("[c10m12_launch] hash / plan mismatch:", bad[:10], file=sys.stderr); sys.exit(1)
n = sum(p["branch_q"] in want for p in plan)
print(f"[c10m12_launch] LOCK ok: {len(plan)} planned episodes, {n} for branch time(s) {sorted(want)}", file=sys.stderr)
print(n)
EOF
) || refuse "extension plan / LOCK / base-file hashes do not match (or the plan lacks the chosen branch time)"
# 4b. plan regenerated from campaign 10's locked plan
PLANCHK=$( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 OMP_NUM_THREADS=1; cd $RUN
  nice -n 15 python -B scripts/c10_plan_m12.py --q both --campaign "$CAMP" --check 2>&1 | grep -v "WARNING\|\[info\]" )
echo "$PLANCHK"
echo "$PLANCHK" | grep -q "plan exists and matches" || refuse "scripts/c10_plan_m12.py --check failed (plan differs or LOCK mismatch)"
# 5. sessions
tmux has-session -t "$SESS" 2>/dev/null && refuse "tmux session $SESS already exists"
tmux has-session -t "$C10SESS" 2>/dev/null && refuse "campaign 10 is still running (tmux $C10SESS exists); the extension starts after it"
# 6. GPU numbering + memory on GPU 1
( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; cd $RUN; python -m gpuguard ) \
  || refuse "gpuguard check failed (GPU numbering)"
FREE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 1 2>/dev/null | tr -d ' ')
[[ "$FREE" =~ ^[0-9]+$ ]] || refuse "could not read the free memory of GPU 1 ('$FREE')"
[ "$FREE" -ge "$MIN_FREE_MIB" ] || refuse "GPU 1 has $FREE MiB free < $MIN_FREE_MIB MiB needed for the first worker"
FIT=$(( (FREE - RESERVE_MIB) / PER_WORKER_MIB ))
say "GPU 1 free $FREE MiB: about $FIT worker(s) fit now; the others start when the per-start guard sees >= $MIN_FREE_MIB MiB"
# 7. disk
USED_KB=$(timeout 300 du -sk "$RUN" 2>/dev/null | cut -f1)
if [[ "$USED_KB" =~ ^[0-9]+$ ]]; then
  NEED_KB=$(python3 -c "print(int($NEP * $EP_MB * 1e3))")
  TOT_GB=$(python3 -c "print(round(($USED_KB + $NEED_KB) / 1e6, 1))")
  say "run directory $(python3 -c "print(round($USED_KB / 1e6, 1))") GB + projected extension ($NEP episodes, --q $Q) $(python3 -c "print(round($NEED_KB / 1e6, 1))") GB = $TOT_GB GB (limit $DISK_LIMIT_GB)"
  python3 -c "import sys; sys.exit(0 if $TOT_GB < $DISK_LIMIT_GB else 1)" || refuse "projected disk use $TOT_GB GB >= $DISK_LIMIT_GB GB"
else
  say "WARNING: du did not answer within 5 min; disk projection skipped"
fi
# launch
L=$(date +%Y%m%d-%H%M%S)
mkdir -p $RUN/logs/rollout
if [ "$DRY" = "1" ]; then say "DRY RUN: all checks passed; would start $N worker(s) in tmux $SESS (--q $Q, $NEP episodes) with launch id $L:"; fi
[ "$DRY" = "1" ] || echo "$L start workers=$N (GPU 1) module=$MODULE --q $Q ($NEP episodes) (scripts/c10m12_launch.sh)" >> $CAMP/launches.txt
for i in $(seq 0 $((N - 1))); do
  w=w$i
  LOG=$RUN/logs/rollout/campaign_campaign10m12_${w}.log
  C="C10M12_Q=$QF MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN/scripts/t7_worker_loop.sh $CAMP $w 1 $L $MODULE >> $LOG 2>&1"
  if [ "$DRY" = "1" ]; then echo "  tmux $( [ $i = 0 ] && echo "new-session -d -s $SESS" || echo "new-window -t $SESS" ) -n $w \"$C\""; continue; fi
  if tmux has-session -t "$SESS" 2>/dev/null; then tmux new-window -t "$SESS" -n $w "$C"; else tmux new-session -d -s "$SESS" -n $w "$C"; fi
  say "worker $w added to $SESS (log $LOG)"
  sleep 5
done
[ "$DRY" = "1" ] && exit 0
echo "[exp-C10P] $(date '+%Y-%m-%d %H:%M') campaign 10 m=12 extension launched: --q $Q, $NEP episodes, $N workers on GPU 1, tmux $SESS, launch $L (scripts/c10m12_launch.sh)" >> $RUN/JOURNAL.md
say "launched; progress: python3 scripts/t7_campaign_done.py $CAMP"
