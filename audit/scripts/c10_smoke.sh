#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-C10P] Campaign-10 smoke test: 2 base rollouts (the first failing and the first succeeding control base at
# q = .25 of campaign 10's plan) x {1 control, continuations 0 and 1} = 6 episodes into
# data/smolvla_nominal/_smoke_c10 (same keys / seeds as in campaign 10) with ONE worker on GPU 1
# (scripts/t7_worker_loop.sh: CUDA_VISIBLE_DEVICES=1, MUJOCO_EGL_DEVICE_ID=1, gpu1_guard.sh, memory guard >= 7000 MiB;
# the python worker checks the plan against campaign 10's LOCK.json and calls gpuguard.assert_gpu1() before loading
# the policy), followed in the same tmux window by scripts/c10_check_episodes.py (prefix identity, control == base
# record, the two continuations differ after the branch call, noise streams, RNG audit, schema).
# WRITTEN, NOT RUN by [exp-C10P]; run it only on the lead's instruction.
#
#   bash scripts/c10_smoke.sh      -> checks, removes _smoke_c10/STOP, starts tmux ap-c10-smoke
#   logs: logs/rollout/smoke_c10_w0.log (worker), logs/rollout/smoke_c10_check.log (checks; also _smoke_c10/c10_check.json)
#
# Refuses unless results/gpu0_rerun/RERUNS_DONE exists (override: C10_SMOKE_WITHOUT_RERUNS_DONE=1, only on the lead's
# explicit instruction), tmux ap-c10-smoke does not exist, the smoke plan regenerates identically and matches
# campaign 10's LOCK, the GPU numbering is verified and GPU 1 has >= 7000 MiB free. Stop: touch _smoke_c10/STOP.
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
CAMP=$RUN/data/smolvla_nominal/_smoke_c10
SESS=ap-c10-smoke
MIN_FREE_MIB=${MIN_FREE_MIB:-7000}
refuse() { echo "[c10_smoke] REFUSED: $*" >&2; exit 2; }
if [ ! -e $RUN/results/gpu0_rerun/RERUNS_DONE ] && [ "${C10_SMOKE_WITHOUT_RERUNS_DONE:-0}" != "1" ]; then
  refuse "results/gpu0_rerun/RERUNS_DONE does not exist (set C10_SMOKE_WITHOUT_RERUNS_DONE=1 only on the lead's instruction)"
fi
tmux has-session -t $SESS 2>/dev/null && refuse "tmux session $SESS exists"
CHK=$( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 OMP_NUM_THREADS=1; cd $RUN
  nice -n 15 python -B scripts/c10_plan.py --campaign $CAMP --preset smoke_c10 --check 2>&1 | grep -v "WARNING\|\[info\]" )
echo "$CHK"
echo "$CHK" | grep -q "plan exists and matches" && echo "$CHK" | grep -q "LOCK.json matches" || refuse "smoke plan check failed"
( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; cd $RUN; python -m gpuguard ) || refuse "gpuguard"
FREE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 1 2>/dev/null | tr -d ' ')
[[ "$FREE" =~ ^[0-9]+$ ]] && [ "$FREE" -ge "$MIN_FREE_MIB" ] || refuse "GPU 1 free '$FREE' MiB < $MIN_FREE_MIB"
L=smoke-$(date +%Y%m%d-%H%M%S)
mkdir -p $RUN/logs/rollout
rm -f $CAMP/STOP
echo "$L start workers=1 (GPU 1) module=aprollout.c10_branch (scripts/c10_smoke.sh)" >> $CAMP/launches.txt
CHECK="source $RUN/env_rollout.sh >/dev/null; cd $RUN; CUDA_VISIBLE_DEVICES='' nice -n 15 python -B scripts/c10_check_episodes.py $CAMP > $RUN/logs/rollout/smoke_c10_check.log 2>&1"
tmux new-session -d -s $SESS -n w0 "MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN/scripts/t7_worker_loop.sh $CAMP w0 1 $L aprollout.c10_branch >> $RUN/logs/rollout/smoke_c10_w0.log 2>&1; bash -c \"$CHECK\""
echo "[exp-C10P] $(date '+%Y-%m-%d %H:%M') campaign-10 smoke started: 6 episodes, 1 worker GPU 1, tmux $SESS, launch $L" >> $RUN/JOURNAL.md
echo "[c10_smoke] started tmux $SESS (launch $L); worker log logs/rollout/smoke_c10_w0.log; checks run when the worker ends -> logs/rollout/smoke_c10_check.log"
