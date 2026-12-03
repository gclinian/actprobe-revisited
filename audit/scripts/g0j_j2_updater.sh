#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0J] Every 10 min (CPU only): job-by-job comparison of J2 (results/gpu0_rerun/jobs_effect_J2.csv, merged
# jobs_effect.csv/.md) and an atomic rebuild of the valid tree results/gpu0_rerun/valid/J2 with STATUS.json.
# Ends by itself when no J2 pool is running any more and a last update is done.  tmux: ap-g0j-j2valid
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"; source env.sh >/dev/null
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
LOG=logs/gpu0_rerun/J2/updater.log
while true; do
  running=$(pgrep -f "g0j_pool.py --jobs logs/gpu0_rerun/J2/jobs.jsonl" | wc -l)
  nice -n 10 python -B scripts/g0j_compare.py J2 >> $LOG 2>&1
  nice -n 10 python -B scripts/g0j_compare.py --merge >> $LOG 2>&1
  nice -n 10 python -B scripts/g0j_valid.py J2 >> $LOG 2>&1
  echo "$(date '+%F %H:%M:%S') update done (J2 pools running: $running)" >> $LOG
  [ "$running" = "0" ] && break
  sleep 600
done
echo "$(date '+%F %H:%M:%S') updater end" >> $LOG
