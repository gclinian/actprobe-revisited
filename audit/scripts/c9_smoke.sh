#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-C9P] Campaign-9 smoke test: 4 episodes (KITCHEN_SCENE3 and LIVING_ROOM_SCENE2 alphabet-soup basket task,
# training scenes 0 and 1, noise seed 0 = the same keys as in campaign 9) into data/smolvla_nominal/_smoke_c9 with ONE
# worker on GPU 1 (scripts/t7_worker_loop.sh: CUDA_VISIBLE_DEVICES=1, MUJOCO_EGL_DEVICE_ID=1, gpu1_guard.sh, memory
# guard >= 7000 MiB; the python worker checks the scenes against campaign 9's LOCK.json and calls
# gpuguard.assert_gpu1() before loading the policy). WRITTEN, NOT RUN by [exp-C9P]; run it only on the lead's instruction.
#
#   bash scripts/c9_smoke.sh            -> plan + start (tmux ap-c9-smoke, log logs/rollout/smoke_c9_w0.log)
#   then, when the session has ended:   python3 scripts/c9_check_episodes.py data/smolvla_nominal/_smoke_c9
#
# Refuses unless results/gpu0_rerun/RERUNS_DONE exists (override: C9_SMOKE_WITHOUT_RERUNS_DONE=1, only on the lead's
# explicit instruction), tmux ap-c9-smoke does not exist, and GPU 1 has >= 7000 MiB free. The smoke directory has no
# STOP file (touch data/smolvla_nominal/_smoke_c9/STOP to stop it).
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
CAMP=$RUN/data/smolvla_nominal/_smoke_c9
SESS=ap-c9-smoke
MIN_FREE_MIB=${MIN_FREE_MIB:-7000}
refuse() { echo "[c9_smoke] REFUSED: $*" >&2; exit 2; }
if [ ! -e $RUN/results/gpu0_rerun/RERUNS_DONE ] && [ "${C9_SMOKE_WITHOUT_RERUNS_DONE:-0}" != "1" ]; then
  refuse "results/gpu0_rerun/RERUNS_DONE does not exist (set C9_SMOKE_WITHOUT_RERUNS_DONE=1 only on the lead's instruction)"
fi
tmux has-session -t $SESS 2>/dev/null && refuse "tmux session $SESS exists"
( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1; cd $RUN
  python -m aprollout.c9_rollout plan --campaign $CAMP --preset smoke_c9 2>&1 | grep -v "WARNING\|\[info\]" ) || refuse "plan failed"
( source $RUN/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1; cd $RUN; python -m gpuguard ) || refuse "gpuguard"
FREE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 1 2>/dev/null | tr -d ' ')
[[ "$FREE" =~ ^[0-9]+$ ]] && [ "$FREE" -ge "$MIN_FREE_MIB" ] || refuse "GPU 1 free '$FREE' MiB < $MIN_FREE_MIB"
L=smoke-$(date +%Y%m%d-%H%M%S)
mkdir -p $RUN/logs/rollout
echo "$L start workers=1 (GPU 1) module=aprollout.c9_rollout (scripts/c9_smoke.sh)" >> $CAMP/launches.txt
tmux new-session -d -s $SESS -n w0 "MIN_FREE_MIB=$MIN_FREE_MIB bash $RUN/scripts/t7_worker_loop.sh $CAMP w0 1 $L aprollout.c9_rollout >> $RUN/logs/rollout/smoke_c9_w0.log 2>&1"
echo "[exp-C9P] $(date '+%Y-%m-%d %H:%M') campaign-9 smoke started: 4 episodes, 1 worker GPU 1, tmux $SESS, launch $L" >> $RUN/JOURNAL.md
echo "[c9_smoke] started tmux $SESS (launch $L); log logs/rollout/smoke_c9_w0.log; check: python3 scripts/c9_check_episodes.py $CAMP"
