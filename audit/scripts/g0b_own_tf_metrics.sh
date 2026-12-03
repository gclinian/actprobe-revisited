#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0B] Training-free rows of the own-rollout audit (Table F0 / A7: lookup table = task_prior, STAC-Single, ...)
# BEFORE the probes are retrained: the unchanged ownaudit_metrics.py / ownaudit_bootstrap.py run on the rebuilt
# results/own/audit (dataset, folds, baselines) with no probe runs present (the probes are reported missing by the
# scripts themselves). Switch on; outputs only in scratch/g0b/out/own_tf/ (results/own/audit/metrics_* and bootstrap
# are stage-S-C2 outputs and are not touched). CPU, <= 4 workers.
#   bash scripts/g0b_own_tf_metrics.sh   -> scratch/g0b/out/own_tf/root/results/own/audit/{metrics_summary,bootstrap}.csv
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export CUDA_VISIBLE_DEVICES=""
source env.sh >/dev/null
D=$RUN/scratch/g0b/out/own_tf
mkdir -p "$D"
python -B scripts/g0b_valid.py overlay "$D/root" --mode dry --stage own_tf >/dev/null || exit 1
O=$D/root/results/own
rm -rf "$O"; mkdir -p "$O/audit"
for p in "$RUN"/results/own/*; do [ "$(basename "$p")" = audit ] || ln -s "$p" "$O/$(basename "$p")"; done
for p in "$RUN"/results/own/audit/*; do
  case "$(basename "$p")" in metrics_*|bootstrap*|alarms_*|sanity*|summary*|snapshots|MILESTONE_*|runs) ;; *) ln -s "$p" "$O/audit/$(basename "$p")" ;; esac
done
mkdir -p "$O/audit/runs"
export G0B_WRITE_ROOTS="$D"
R=$D/root
( cd "$R" && source "$R/env.sh" >/dev/null && export CUDA_VISIBLE_DEVICES="" && \
  setsid -w nice -n 15 python -B scripts/ownaudit_metrics.py --workers 4 && \
  setsid -w nice -n 15 python -B scripts/ownaudit_bootstrap.py --n-boot 2000 --workers 4 ) > "$D/own_tf.log" 2>&1
RC=$?
echo "rc=$RC (log $D/own_tf.log)"
[ -s "$R/G0B_VIOLATIONS.txt" ] && tail -3 "$R/G0B_VIOLATIONS.txt"
exit $RC
