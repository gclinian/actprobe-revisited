#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0J] Second (reverse-order) pool for the later groups of the chain ap-g0j-chain (lead, 2026-11-20): when the
# chain starts the pool of J1, J5 or J6 (trainers with a per-job O_EXCL lock: audit_train, hs_train, rl_train), start
# scripts/g0j_pool.py --reverse on the same job file, 4 slots; all g0j pools together stay <= 8 trainings and
# <= 4500 MiB (--total-slots / --total-cap-mib). J3 (train_seeded: no lock) and J4 (fixed worker partition) get none.
# A git checkpoint (scripts/git_checkpoint.sh) is made before each launch; its hash goes into JOURNAL.md.
# tmux: ap-g0j-revc ; stop: touch logs/gpu0_rerun/G0J_STOP (the pools stop launching) or kill this session.
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"; source env.sh >/dev/null
export CUDA_VISIBLE_DEVICES=1 GPU1_GUARD_RENDER=0
source scripts/gpu1_guard.sh
LOG=logs/gpu0_rerun/reverse_companion.log
say() { echo "$(date '+%F %H:%M:%S') $*" >> $LOG; }
say "companion start"
for G in J1 J5 J6; do
  until grep -q "pool $G start" logs/gpu0_rerun/g0j_chain.log 2>/dev/null; do
    [ -f logs/gpu0_rerun/G0J_STOP ] && { say "G0J_STOP present, end"; exit 0; }
    tmux has-session -t ap-g0j-chain 2>/dev/null || { say "chain session gone before $G, end"; exit 0; }
    sleep 30
  done
  sleep 60
  [ -f logs/gpu0_rerun/G0J_STOP ] && { say "G0J_STOP present, end"; exit 0; }
  H=$(bash scripts/git_checkpoint.sh "$G second pool (reverse order, 4 slots)" 2>>$LOG | tail -1)
  say "$G: git checkpoint $H; reverse pool start"
  echo "- $(date '+%H:%M') [exp-G0J] git checkpoint $H; $G second pool (reverse order, 4 slots, logs/gpu0_rerun/$G/pool_rev.log) started by scripts/g0j_reverse_companion.sh" >> JOURNAL.md
  python -B scripts/g0j_pool.py --jobs logs/gpu0_rerun/$G/jobs.jsonl --log logs/gpu0_rerun/$G/pool_rev.log \
    --slots 4 --mem-cap-mib 2300 --total-cap-mib 4500 --total-slots 8 --min-free-mib 2500 --reverse
  say "$G: reverse pool end rc=$? ($(tail -1 logs/gpu0_rerun/$G/pool_rev.log))"
done
say "companion ALL_DONE"
