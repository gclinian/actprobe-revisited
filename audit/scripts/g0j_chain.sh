#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0J] Chain of the GPU-1 re-runs of trainings that ran on GPU 0 (DECISIONS.md, "GPU 0 is broken"):
# J2 -> J1 -> J5 -> J4 (embedding, then the 90 trainings) -> J3 -> J6. Per group: pool (scripts/g0j_pool.py,
# <= 4 slots, <= 4000 MiB in total, CUDA_VISIBLE_DEVICES=1), then the job-by-job comparison
# (scripts/g0j_compare.py) and the valid tree (scripts/g0j_valid.py); after J2 the cross-validated
# headline table from the valid tree (scripts/g0j_headline.sh). Needs nobody; idempotent (finished jobs are
# skipped), so it can simply be started again after a stop.
#   start : tmux new-session -d -s ap-g0j-chain "bash scripts/g0j_chain.sh"
#   status: tail logs/gpu0_rerun/g0j_chain.log; tail -3 logs/gpu0_rerun/*/pool.log
#   stop  : touch logs/gpu0_rerun/G0J_STOP   (running trainings finish, no new one starts; rm the file to allow a restart)
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh >/dev/null
export CUDA_VISIBLE_DEVICES=1 GPU1_GUARD_RENDER=0
source scripts/gpu1_guard.sh
LOG=logs/gpu0_rerun/g0j_chain.log
mkdir -p logs/gpu0_rerun
say() { echo "$(date '+%F %H:%M:%S') $*" | tee -a $LOG; }
post() {   # group
  CUDA_VISIBLE_DEVICES="" nice -n 5 python -B scripts/g0j_compare.py $1 >> $LOG 2>&1 || say "compare $1 FAILED"
  CUDA_VISIBLE_DEVICES="" python -B scripts/g0j_compare.py --merge >> $LOG 2>&1
  CUDA_VISIBLE_DEVICES="" python -B scripts/g0j_valid.py $1 >> $LOG 2>&1 || say "valid $1 FAILED"
}
say "chain start (pid $$)"
for G in J2 J1 J5 J4 J4train J3 J6; do
  [ -f logs/gpu0_rerun/G0J_STOP ] && { say "STOP file present: chain ends before $G"; exit 0; }
  say "pool $G start ($(wc -l < logs/gpu0_rerun/$G/jobs.jsonl) jobs)"
  python -B scripts/g0j_pool.py --jobs logs/gpu0_rerun/$G/jobs.jsonl --log logs/gpu0_rerun/$G/pool.log \
    --slots 4 --mem-cap-mib 4000 --min-free-mib 2500
  rc=$?
  say "pool $G end rc=$rc ($(tail -1 logs/gpu0_rerun/$G/pool.log))"
  [ -f logs/gpu0_rerun/G0J_STOP ] && { say "STOP file present: chain ends after $G"; exit 0; }
  case $G in
    J4) ;;                         # embedding only: compared together with the trainings
    J4train) post J4 ;;
    *) post $G ;;
  esac
  if [ $G = J2 ]; then
    bash scripts/g0j_headline.sh >> $LOG 2>&1 && say "J2 headline written (results/gpu0_rerun/audit_CV_headline_valid.md)" \
      || say "J2 headline FAILED"
  fi
done
say "chain ALL_DONE"
