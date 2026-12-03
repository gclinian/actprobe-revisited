#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-R9S] Q54 screen: all fit jobs, at most 6 in parallel at nice 15, CPU only, 1 thread each; then the D19 sanity.
#   tmux new-session -d -s ap-r9s-batch "bash scripts/r9_batch.sh"      (logs in logs/method_own/r9_*.log)
cd ${ACTPROBE_AUDIT_ROOT} || exit 1
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS="d18_stack:
d18_gru_task:0
d18_gru_task:1
d18_gru_task:2
d18_gru_scene:0
d18_gru_scene:1
d18_gru_scene:2
d9_gbt_hsmean32:
sanity_d18_gru_task_shuffled:
d9_logit_hsmean32:
d19_rangenorm_cum:
d19_rangenorm_ema:
d19_pos_cum:
d19_or_rank:
lookup:"
run() {
  n=${1%%:*}; s=${1#*:}
  if [ -n "$s" ]; then a="--fit $n --seed $s"; t="${n}_seed$s"; else a="--fit $n"; t="$n"; fi
  nice -n 15 python -B scripts/r9_screen.py $a > logs/method_own/r9_fit_$t.log 2>&1
  echo "$(date '+%H:%M:%S') done $t exit $? : $(tail -c 300 logs/method_own/r9_fit_$t.log | tr '\n' ' ')"
}
export -f run
echo "$JOBS" | xargs -P 6 -I{} bash -c 'run {}'
nice -n 15 python -B scripts/r9_sanity_d19.py > logs/method_own/r9_sanity_d19.log 2>&1
echo "$(date '+%H:%M:%S') sanity_d19 exit $?"
echo BATCH_DONE
