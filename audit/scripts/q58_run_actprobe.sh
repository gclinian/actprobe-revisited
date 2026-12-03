#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-P2F] Q58: the 30 ActProbe fits (protocols C, T x unseen_0..4 x seeds 0-2; variant full; CPU, 1 thread each,
# at most 6 processes, nice 15). Each fit: scripts/q58_actprobe_train.py (log logs/q58/actprobe_<P>_<fold>_seed<S>.log).
# Requires results/method_own/q58/RUN_STARTED.json. Run inside tmux (ap-q58-*).
set -u
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
[ -s results/method_own/q58/RUN_STARTED.json ] || { echo "RUN_STARTED.json missing" >&2; exit 2; }
source "$RUN/env.sh" >/dev/null
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p logs/q58
for P in C T; do for k in 0 1 2 3 4; do for s in 0 1 2; do echo "$P unseen_$k $s"; done; done; done | \
  xargs -P 6 -L 1 bash -c 'nice -n 15 python -B scripts/q58_actprobe_train.py --protocol $0 --fold $1 --variant full --seed $2 --device cpu > logs/q58/actprobe_$0_$1_seed$2.log 2>&1; echo "$(date +%T) $0 $1 seed$2 exit $?"'
echo "$(date '+%F %T') all ActProbe fits returned"
