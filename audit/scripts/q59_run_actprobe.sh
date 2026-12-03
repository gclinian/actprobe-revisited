#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P2F] Q59: the 90 ActProbe fits, in the registered order: first the SmolVLA LIBERO-10 anchor (R', C', T' x
# unseen_0..4 x seeds 0-2 = 45), then pi0 (45). CPU, 1 thread per process, at most 4 processes, nice 15.
# Each fit: scripts/q59_actprobe_train.py (log logs/q59/actprobe_<policy>_<P>_<fold>_seed<S>.log).
# Requires results/method_own/q59/RUN_STARTED.json. Run inside tmux (ap-q59-*).
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
[ -s results/method_own/q59/RUN_STARTED.json ] || { echo "RUN_STARTED.json missing" >&2; exit 2; }
source "$RUN/env.sh" >/dev/null
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p logs/q59
for POL in smolvla pi0; do
  for P in R C T; do for k in 0 1 2 3 4; do for s in 0 1 2; do echo "$POL $P unseen_$k $s"; done; done; done | \
    xargs -P 4 -L 1 bash -c 'nice -n 15 python -B scripts/q59_actprobe_train.py --policy $0 --protocol $1 --fold $2 --variant full --seed $3 --device cpu > logs/q59/actprobe_$0_$1_$2_seed$3.log 2>&1; echo "$(date +%T) $0 $1 $2 seed$3 exit $?"'
  echo "$(date '+%F %T') $POL: all ActProbe fits returned"
done
