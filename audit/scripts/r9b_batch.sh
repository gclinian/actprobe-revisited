#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-R9S] Q55 screen: fit jobs (<= 6 parallel, nice 15, CPU, 1 thread), then the length diagnostic (not part of Q55).
#   tmux new-session -d -s ap-r9s-b "bash scripts/r9b_batch.sh > logs/method_own/r9b_batch.log 2>&1"
cd ${ACTPROBE_AUDIT_ROOT} || exit 1
source env.sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS="d18b_stack:
d18b_gru_task:0
d18b_gru_task:1
d18b_gru_task:2
d18b_gru_task_rep:0
d18b_gru_task_rep:1
d18b_gru_task_rep:2
d18b_gru_scene:0
d18b_gru_scene:1
d18b_gru_scene:2
control_d18b_gru_task_shuffled:0
control_d18b_gru_task_shuffled:1
control_d18b_gru_task_shuffled:2"
run() {
  n=${1%%:*}; s=${1#*:}
  if [ -n "$s" ]; then a="--fit $n --seed $s"; t="${n}_seed$s"; else a="--fit $n"; t="$n"; fi
  nice -n 15 python -B scripts/r9_screen.py $a > logs/method_own/r9b_fit_$t.log 2>&1
  echo "$(date '+%H:%M:%S') done $t exit $? : $(tail -c 200 logs/method_own/r9b_fit_$t.log | tr '\n' ' ')"
}
export -f run
echo "$JOBS" | xargs -P 6 -I{} bash -c 'run {}'
nice -n 15 python -B scripts/r9b_length_diag.py > logs/method_own/r9b_length_diag.log 2>&1
echo "$(date '+%H:%M:%S') length_diag exit $?"
echo BATCH_DONE
