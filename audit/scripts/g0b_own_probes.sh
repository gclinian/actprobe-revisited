#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0B] J7: retrain the probes on own rollouts (ActProbe full / feat_only / lang_only and SAFE-MLP / SAFE-LSTM,
# 5 seen + 5 unseen folds of all40, seeds 0-2 = 150 trainings; the per-suite settings stay trimmed as decided on
# 2026-11-18 by results/own/audit/train_settings.json, and the all40@<suite> runs are derived on CPU by
# ownaudit_metrics/ownaudit_virtual in stage S-C2) on the VALID campaign-1 set, on GPU 1 only.
#
#   bash scripts/g0b_own_probes.sh [--out-root results] [--slots 4] [--max-mib 4096] [--list]
#     --out-root DIR  results root that holds own/audit/{dataset,folds} from stage S-C1 and receives own/audit/runs
#                     (default results = the real rebuild; e.g. scratch/g0b/out/dry1/root/results for a test)
#     --list          print the job list (CPU, no GPU) and exit
# Run in tmux (ap-g0b-j7), log logs/gpu0_rerun/g0b_own_probes.log. NOT started by the preparation task.
# Needs: stage S-C1 finished on the complete campaign1_valid (own/audit/dataset incl. audit_calls / hidden states /
# instr_emb.pkl, own/audit/folds), GPU 1 with >= 3 GB free; then stage S-C2 reads the runs (J7_COMPLETE marker).
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
OUTROOT=results; SLOTS=4; MAXMIB=4096; LIST=0
while [ $# -gt 0 ]; do
  case "$1" in
    --out-root) OUTROOT="$2"; shift 2 ;;
    --slots) SLOTS="$2"; shift 2 ;;
    --max-mib) MAXMIB="$2"; shift 2 ;;
    --list) LIST=1; shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
done
OUTROOT=$(realpath -m "$OUTROOT")
OWN=$OUTROOT/own
[ -d "$OWN/audit/dataset" ] && [ -s "$OWN/audit/folds/settings.json" ] || { echo "REFUSED: $OWN/audit/{dataset,folds} missing (run stage S-C1 first)" >&2; exit 3; }
if [ "$OUTROOT" = "$RUN/results" ]; then
  [ -e "$OWN/.g0b_rebuilding" ] || [ -e "$OWN/REBUILT_FROM_VALID.txt" ] || { echo "REFUSED: results/own is not a rebuild from valid sets (no marker)" >&2; exit 3; }
  grep -q "S-C1" "$OWN/REBUILT_FROM_VALID.txt" 2>/dev/null || grep -q "S-C1" "$OWN/.g0b_rebuilding" 2>/dev/null || \
    echo "WARNING: results/own carries no S-C1 marker yet (S-B only covers the LIBERO-10 keys)"
  python -B scripts/g0b_stages.py check S-C1 || { echo "REFUSED: campaign1_valid incomplete" >&2; exit 3; }
fi
# the 2026-11-18 trim decision (a configuration file, not a result): all40 only
[ -e "$OWN/audit/train_settings.json" ] || cp results_before_gpu0_rerun/own/audit/train_settings.json "$OWN/audit/train_settings.json"
export GPU1_GUARD_RENDER=0
if [ "$LIST" = 1 ]; then
  export CUDA_VISIBLE_DEVICES=""
else
  export CUDA_VISIBLE_DEVICES=1
  source scripts/gpu1_guard.sh || exit 97
fi
source env.sh >/dev/null
OV=${G0B_J7_ROOT:-$RUN/scratch/g0b/out/j7_root}   # a restarted pool uses a new root: running jobs keep theirs
python -B scripts/g0b_valid.py index >/dev/null || exit 1
python -B scripts/g0b_valid.py overlay "$OV" --mode real --stage J7 --logs "$RUN/logs/gpu0_rerun/g0b_own_probes_logs" >/dev/null || exit 1
rm -f "$OV/results/own"; ln -s "$OWN" "$OV/results/own"
export G0B_WRITE_ROOTS="$OWN:$RUN/logs/gpu0_rerun:$OV"
LOG=$RUN/logs/gpu0_rerun/g0b_own_probes.log
if [ "$LIST" = 1 ]; then
  ( cd "$OV" && source "$OV/env.sh" >/dev/null && export CUDA_VISIBLE_DEVICES="" && python -B scripts/g0b_own_probes_pool.py --dry-list )
  exit $?
fi
COMMIT=$(bash scripts/git_checkpoint.sh "J7 retraining of the probes on own rollouts (campaign1_valid, GPU 1) into $OWN/audit/runs" | tail -1)
echo "[$(date '+%F %T')] J7 start: out $OWN/audit/runs, slots $SLOTS, cap $MAXMIB MiB, commit $COMMIT" | tee -a "$LOG"
echo "$(date '+%Y-%m-%d %H:%M') [exp-G0B] J7 retraining launched (scripts/g0b_own_probes.sh, out $OWN/audit/runs, GPU 1, $SLOTS slots, <= $MAXMIB MiB), commit $COMMIT" >> "$RUN/JOURNAL.md"
( cd "$OV" && source "$OV/env.sh" >/dev/null && export CUDA_VISIBLE_DEVICES=1 G0B_COMMIT=$COMMIT && \
  setsid -w nice -n 15 python -B scripts/g0b_own_probes_pool.py --slots "$SLOTS" --max-mib "$MAXMIB" --min-free "${G0B_MIN_FREE:-2500}" ) >> "$LOG" 2>&1
RC=$?
echo "[$(date '+%F %T')] J7 end rc=$RC" | tee -a "$LOG"
[ -s "$OV/G0B_VIOLATIONS.txt" ] && { echo "GPU-0 assertion fired:"; tail -n 4 "$OV/G0B_VIOLATIONS.txt"; } | tee -a "$LOG"
exit $RC
