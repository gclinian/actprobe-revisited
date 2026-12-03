#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0C] wait for results/own/audit/runs/J7_COMPLETE, give up after ${1:-14400} s; writes scratch/g0c/J7_WAIT_RESULT
RUN=${ACTPROBE_AUDIT_ROOT}
LIM=${1:-14400}; T0=$(date +%s); OUT=$RUN/scratch/g0c/J7_WAIT_RESULT; rm -f "$OUT"
while true; do
  if [ -e "$RUN/results/own/audit/runs/J7_COMPLETE" ]; then echo "COMPLETE $(date '+%F %T') $(cat $RUN/results/own/audit/runs/J7_COMPLETE)" > "$OUT"; exit 0; fi
  if [ $(( $(date +%s) - T0 )) -ge "$LIM" ]; then echo "TIMEOUT $(date '+%F %T') after $LIM s; DONE lines: $(grep -c DONE $RUN/logs/gpu0_rerun/g0b_own_probes_logs/own_audit_g0b/launch.log)" > "$OUT"; exit 1; fi
  sleep 60
done
