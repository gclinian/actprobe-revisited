#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0F] TEST ONLY: stage S-F's three steps (F01-F03, commands from `python scripts/g0b_stages.py steps S-F`) in a
# DRY overlay whose upstream inputs are the REBUILT real result directories (read-only links), so the pipelines get
# past "results/own/twin_pairs.csv missing" (the plain dry overlay has empty fresh result directories) and their code
# paths run on the PARTIAL pi0 valid set. Nothing in results/, data/, paper/ is written: dry overlay, hook on,
# G0B_WRITE_ROOTS = the test directory (the hook refuses any write into the real results/ from a dry run, W1).
#   bash scripts/g0f_dryF_upstream.sh <testdir> [--patched]      e.g. scratch/g0f/out/dryF_up
# What differs from the real S-F overlay:
#   data/pi0_nominal/campaign3b -> scratch/g0f/data/pi0_nominal/campaign3b_valid (PARTIAL build of g0f_pi0_build_valid.py)
#   results/{rep,own,pre,rep_probes,perturb} -> real rebuilt dirs (links); results/audit_CV -> the real assembled root
#   results/{rep_pi0,rep_pi05,rep_pi05_s012,rep_decomp,replan,sensor,perturb_rep} = COPIES of the real rebuilt dirs
#   (state at the start of a real S-F); results/pi0_diag empty (as in real mode: the stale GPU-0 dir is moved aside)
#   --patched: the overlay COPY of scripts/pi0_diag_analyze.py gets the edit proposed for F02 (skip a missing source
#   directory) and results/pi0_diag/official -> results/gpu0_rerun/pi0_official_gpu1 (if present); shared scripts untouched
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
T=$(realpath -m "${1:?usage: g0f_dryF_upstream.sh <testdir> [--patched]}"); PATCH=${2:-}
case "$T" in "$RUN"/scratch/g0f/*) ;; *) echo "testdir must be under scratch/g0f" >&2; exit 2 ;; esac
OV=$T/root; mkdir -p "$T"; LOG=$T/dryF_up.log
exec > >(tee -a "$LOG") 2>&1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PV=$RUN/scratch/g0f/data/pi0_nominal/campaign3b_valid
[ -f "$PV/PARTIAL.txt" ] || [ -f "$PV/valid_set.json" ] || { echo "no partial valid set at $PV (run g0f_pi0_build_valid.py --partial)"; exit 2; }
echo "[$(date '+%F %T')] g0f_dryF_upstream: overlay $OV ($(cat "$PV/PARTIAL.txt" 2>/dev/null | head -1))"
rm -rf "$OV/results"
python -B scripts/g0b_valid.py overlay "$OV" --mode dry --stage S-F >/dev/null || exit 1
ln -sfn "$PV" "$OV/data/pi0_nominal/campaign3b"
for d in rep own pre rep_probes perturb; do
  [ -e "$RUN/results/$d/REBUILT_FROM_VALID.txt" ] || { echo "upstream results/$d not rebuilt"; exit 1; }
  rm -rf "$OV/results/$d"; ln -s "$RUN/results/$d" "$OV/results/$d"
done
rm -rf "$OV/results/audit_CV"; ln -s "$RUN/results/gpu0_rerun/g0b_assembled/audit_CV" "$OV/results/audit_CV"
for d in rep_pi0 rep_pi05 rep_pi05_s012 rep_decomp replan sensor perturb_rep; do
  rm -rf "$OV/results/$d"; cp -a "$RUN/results/$d" "$OV/results/$d"
done
rm -rf "$OV/results/pi0_diag"; mkdir -p "$OV/results/pi0_diag"
if [ "$PATCH" = --patched ]; then
  python - "$OV/scripts/pi0_diag_analyze.py" <<'EOF'
import sys
p = sys.argv[1]; s = open(p).read()
old = '        for r in read_jsonl(R / "data/pi0_nominal" / c / "episodes.jsonl"):\n'
new = ('        if not (R / "data/pi0_nominal" / c / "episodes.jsonl").exists():   # [exp-G0F] proposed: hidden GPU-0 dir\n'
       '            continue\n' + old)
assert s.count(old) == 1
open(p, "w").write(s.replace(old, new))
print("patched overlay copy:", p)
EOF
  [ -d "$RUN/results/gpu0_rerun/pi0_official_gpu1" ] && ln -s "$RUN/results/gpu0_rerun/pi0_official_gpu1" "$OV/results/pi0_diag/official"
fi
export G0B_WRITE_ROOTS="$T"
[ -s "$OV/G0B_VIOLATIONS.txt" ] && mv "$OV/G0B_VIOLATIONS.txt" "$OV/G0B_VIOLATIONS.$(date +%Y%m%d-%H%M%S).txt"
while IFS=$'\t' read -r ID ENV CMD; do
  case "$ENV" in rollout) PRE="source $OV/env_rollout.sh >/dev/null" ;; *) PRE="source $OV/env.sh >/dev/null" ;; esac
  echo "[$(date '+%F %T')] $ID start ($ENV): $CMD"
  T0=$(date +%s)
  ( cd "$OV" && setsid -w timeout 1200 nice -n 15 bash -c "set -o pipefail; $PRE; export W=4 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd $OV; $CMD" ) > "$T/step_$ID.log" 2>&1
  RC=$?
  echo "[$(date '+%F %T')] $ID rc=$RC ($(( $(date +%s) - T0 )) s) log $T/step_$ID.log"
  [ "$RC" != 0 ] && { grep -h "G0B-VALIDITY-VIOLATION" -A1 "$T/step_$ID.log" | head -4; tail -n 8 "$T/step_$ID.log" | sed 's/^/    | /'; }
done < <(python -B scripts/g0b_stages.py steps S-F)
[ -s "$OV/G0B_VIOLATIONS.txt" ] && { echo "GPU-0 assertion fired:"; tail -n 6 "$OV/G0B_VIOLATIONS.txt"; } || echo "no G0B violation"
for d in rep_pi0 pi0_diag rep_pi05 rep_pi05_s012 rep_decomp replan sensor perturb_rep; do
  echo "$(cat "$PV/PARTIAL.txt" | head -1) -- g0f_dryF_upstream test output, not a result" > "$OV/results/$d/PARTIAL_G0F.txt"
done
echo "[$(date '+%F %T')] g0f_dryF_upstream done"
