#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-T7] GPU memory / utilisation / temperature + per-process memory every 30 s (read-only nvidia-smi queries).
OUT=${1:-${ACTPROBE_AUDIT_ROOT}/logs/sensor/gpu_log.csv}
while true; do
  t=$(date '+%F %T')
  nvidia-smi --query-gpu=index,memory.used,memory.free,utilization.gpu,temperature.gpu --format=csv,noheader,nounits | sed "s/^/$t,gpu,/" >> $OUT
  nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader,nounits | sed "s/^/$t,proc,/" >> $OUT
  sleep 30
done
