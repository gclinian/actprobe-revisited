#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0B] Master script of the rebuild after the GPU-0 re-run: runs ONE stage of results/gpu0_rerun/rebuild_map.md
# with the valid-input switch on (overlay root of scripts/g0b_valid.py + GPU-0 audit hook).
#
#   bash scripts/g0b_rebuild.sh <stage>                       REAL run: outputs into results/ (S-A ... S-G)
#   bash scripts/g0b_rebuild.sh <stage> --dry <dir> [--allow-partial] [--only A01,A03] [--from B20] [--keep-going]
#                                                             TEST run: outputs into <dir>/root/results (nothing in
#                                                             results/, data/, paper/ is written)
# Real run, in this order:
#   1. refuses if the stage's inputs are incomplete (python scripts/g0b_stages.py check <stage>: valid set with
#      missing keys, missing COMPLETE file of the re-run, valid job tree with MISSING.txt not empty, J7 not complete)
#   2. git checkpoint (bash scripts/git_checkpoint.sh "...") -> commit hash
#   3. every output directory of the stage that is not rebuilt yet is moved to results/gpu0_rerun/g0b_superseded/<stage>/
#      (the snapshot results_before_gpu0_rerun/ holds the same content) and re-created with a .g0b_rebuilding marker;
#      released-data trees (audit_CV, audit_P, audit_HS, expB, runlevel, table1_*) are computed in assembled roots
#      results/gpu0_rerun/g0b_assembled/<name> (inputs linked from results/gpu0_rerun/valid/J*) and their new
#      top-level analysis files installed into results/<name> afterwards (old ones moved to g0b_superseded)
#   4. overlay root scratch/g0b/out/real_<stage>/root (mode real), steps of the stage one after the other
#      (setsid, nice 15, <= 4 workers); a step that fails or trips the GPU-0 assertion stops the stage
#   5. REBUILT_FROM_VALID.txt (time, stage, steps, commit, valid-set provenance) in every rebuilt directory
#   6. python scripts/g0b_compare.py <dir> results_before_gpu0_rerun/<dir> for every output -> results/gpu0_rerun/compare_<stage>.md
# Every step runs under `timeout ${G0B_STEP_TIMEOUT:-43200}` s (12 h): pre_curve.py hangs instead of failing when an
# input is missing (a Pool initializer that raises is restarted for ever), seen in the dry run.
# Log: logs/gpu0_rerun/g0b_rebuild_<stage>.log (dry: <dir>/g0b_rebuild_<stage>.log).
# GPU: steps of kind "gpu" (J7 retraining) are never run here; they are printed (scripts/g0b_own_probes.sh).
# Steps of kind "render" (contact sheets, EGL) run only in real mode, on GPU 1 behind scripts/gpu1_guard.sh.
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
STAGE=${1:?usage: g0b_rebuild.sh <stage> [--dry DIR] [--allow-partial] [--only IDS] [--from ID] [--keep-going]}
shift
DRY=""; PARTIAL=""; ONLY=""; FROM=""; KEEP=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry) DRY=$(realpath -m "$2"); shift 2 ;;
    --allow-partial) PARTIAL=--allow-partial; shift ;;
    --only) ONLY=",$2,"; shift 2 ;;
    --from) FROM="$2"; shift 2 ;;
    --keep-going) KEEP=1; shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
done
grep -q "^### $STAGE:" results/gpu0_rerun/rebuild_map.md || { echo "unknown stage $STAGE" >&2; exit 2; }
[ -n "$PARTIAL" ] && [ -z "$DRY" ] && { echo "refusing: --allow-partial only with --dry" >&2; exit 2; }
export CUDA_VISIBLE_DEVICES=""      # nothing of a stage uses CUDA; render steps set their own GPU-1 variables
source env.sh >/dev/null
if [ -n "$DRY" ]; then
  MODE=dry; OV=$DRY/root; LOG=$DRY/g0b_rebuild_$STAGE.log; CMP=$DRY/compare_$STAGE.md; mkdir -p "$DRY"
else
  MODE=real; OV=$RUN/scratch/g0b/out/real_$STAGE/root; LOG=$RUN/logs/gpu0_rerun/g0b_rebuild_$STAGE.log
  CMP=$RUN/results/gpu0_rerun/compare_$STAGE.md; mkdir -p logs/gpu0_rerun
fi
exec > >(tee -a "$LOG") 2>&1
echo "[$(date '+%F %T')] g0b_rebuild $STAGE mode=$MODE overlay=$OV"
python -B scripts/g0b_stages.py check "$STAGE" $PARTIAL $([ "$MODE" = real ] && echo --real) $([ -n "$ONLY" ] && echo "--only ${ONLY:1:-1}") || { echo "REFUSED: inputs of $STAGE incomplete"; exit 3; }
python -B scripts/g0b_valid.py index >/dev/null || exit 1
# [exp-G0C] with --only, the outputs are those of the SELECTED steps only (before: all steps of the stage, so a partial
# run moved aside, marked REBUILT_FROM_VALID and installed the outputs of steps it never ran, e.g. results/runlevel of
# A07 in S-A); NOTRUN = the steps of the stage left out, written into every marker of a partial run
OUTS=$(python - "$STAGE" "${ONLY:1:-1}" <<'EOF'
import sys; sys.path.insert(0, "scripts")
import g0b_stages as G
only = set(filter(None, sys.argv[2].split(","))) if len(sys.argv) > 2 else set()
print(" ".join(sorted({w[4:] for s in G.S if s["stage"] == sys.argv[1] and (not only or s["id"] in only)
                       for w in s["writes"] if w.startswith("res:")})))
EOF
)
NOTRUN=""
if [ -n "$ONLY" ]; then
  NOTRUN=$(python -B scripts/g0b_stages.py steps "$STAGE" | cut -f1 | while read -r i; do [[ "$ONLY" == *",$i,"* ]] || printf '%s ' "$i"; done)
  echo "partial stage run (--only ${ONLY:1:-1}); steps of $STAGE not run: ${NOTRUN:-none}"
fi
echo "outputs: $OUTS"
COMMIT=dry-run
if [ "$MODE" = real ]; then
  COMMIT=$(bash scripts/git_checkpoint.sh "g0b_rebuild $STAGE: before the rebuild from valid sets" | tail -1)
  [ -n "$COMMIT" ] || { echo "git checkpoint failed"; exit 1; }
  echo "git checkpoint: $COMMIT"
  SUP=results/gpu0_rerun/g0b_superseded/$STAGE; mkdir -p "$SUP"
  for d in $OUTS; do
    case "$(python -B -c "import sys; sys.path.insert(0,'scripts'); import g0b_valid as V; print(V.classify('$d'))")" in
      affected)
        if [ -e "results/$d/REBUILT_FROM_VALID.txt" ] || [ -e "results/$d/.g0b_rebuilding" ]; then
          echo "  results/$d: already being rebuilt by an earlier stage -> kept, written on top"
        else
          [ -e "results/$d" ] && mv "results/$d" "$SUP/$d" && echo "  results/$d -> $SUP/$d"
          case "$d" in
            *.md|*.json) mkdir -p results/gpu0_rerun/g0b_rebuilt_files
                         echo "$STAGE rebuilding $(date '+%F %T') $COMMIT" > "results/gpu0_rerun/g0b_rebuilt_files/$d" ;;
            *) mkdir -p "results/$d"; echo "$STAGE $(date '+%F %T') $COMMIT" > "results/$d/.g0b_rebuilding" ;;
          esac
        fi ;;
      jtree) echo "  results/$d: computed in results/gpu0_rerun/g0b_assembled/$d, installed afterwards" ;;
      *) echo "REFUSED: $d is not an affected result directory"; exit 1 ;;
    esac
  done
  # outputs labelled PARTIAL by an earlier stage are unlabelled before this stage writes on top of them
  for d in $OUTS; do
    [ -e "results/$d/PARTIAL.txt" ] && echo "  results/$d: $(python -B scripts/g0b_valid.py partial-label "results/$d" --off)"
  done
  export G0B_WRITE_ROOTS="$RUN/results/gpu0_rerun/g0b_assembled:$RUN/logs/gpu0_rerun:$RUN/scratch/g0b/out/real_$STAGE:$RUN/scratch/g0b/out/real_shared_scratch"
  for d in $OUTS; do case "$d" in *.md|*.json) G0B_WRITE_ROOTS="$G0B_WRITE_ROOTS:$RUN/results/$d" ;; esac; done
  python -B scripts/g0b_valid.py overlay "$OV" --mode real --stage "$STAGE" --logs "$RUN/logs/gpu0_rerun/g0b_rebuild_${STAGE}_logs" >/dev/null || exit 1
  # results/<d> files at the top level (table1_repro.md ...) are written through the overlay's results/ dir: link them
  for d in $OUTS; do case "$d" in *.md|*.json) rm -f "$OV/results/$d"; ln -s "$RUN/results/$d" "$OV/results/$d" ;; esac; done
else
  export G0B_WRITE_ROOTS="$DRY"
  python -B scripts/g0b_valid.py overlay "$OV" --mode dry --stage "$STAGE" >/dev/null || exit 1
  # tables at rest in a dry output are labelled PARTIAL DATA; unlabel for the duration of this invocation
  echo "dry labels: $(python -B scripts/g0b_valid.py dry-label "$OV" --off)"
  if [ -n "${G0B_DRY_SUBSET:-}" ]; then   # dry runs only: scenes with campaign-1 seeds 0 and 1 present
    echo "DRY SUBSET: $(python -B scripts/g0b_valid.py dry-subset "$OV")"
  fi
fi
# violations of an earlier invocation stay in G0B_VIOLATIONS.<time>.txt; this invocation starts with an empty log
[ -s "$OV/G0B_VIOLATIONS.txt" ] && mv "$OV/G0B_VIOLATIONS.txt" "$OV/G0B_VIOLATIONS.$(date +%Y%m%d-%H%M%S).txt"
export W=${G0B_WORKERS:-4}
[ "$W" -le 4 ] || { echo "refusing more than 4 workers"; exit 2; }
NFAIL=0; STARTED=$([ -z "$FROM" ] && echo 1 || echo 0); DONE_STEPS=""
while IFS=$'\t' read -r ID ENV CMD; do
  [ "$ID" = "$FROM" ] && STARTED=1
  [ "$STARTED" = 1 ] || continue
  [ -n "$ONLY" ] && [[ "$ONLY" != *",$ID,"* ]] && continue
  if [ "$ENV" = gpu ]; then echo "[$(date '+%T')] $ID SKIPPED (GPU step; launch separately): $CMD"; continue; fi
  if [ "$ENV" = render ] && [ "$MODE" = dry ]; then echo "[$(date '+%T')] $ID SKIPPED in dry mode (EGL rendering): $CMD"; continue; fi
  case "$ENV" in
    rollout) PRE="source $OV/env_rollout.sh >/dev/null" ;;
    render)  PRE="source $OV/env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1 GPU1_GUARD_RENDER=1; source $RUN/scripts/gpu1_guard.sh" ;;
    *)       PRE="source $OV/env.sh >/dev/null" ;;
  esac
  echo "[$(date '+%F %T')] $ID start ($ENV): $CMD"
  T0=$(date +%s)
  ( cd "$OV" && setsid -w timeout "${G0B_STEP_TIMEOUT:-43200}" nice -n 15 bash -c "set -o pipefail; $PRE; export W=$W OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd $OV; $CMD" ) > "$(dirname "$LOG")/g0b_step_${STAGE}_$ID.log" 2>&1
  RC=$?
  echo "[$(date '+%F %T')] $ID rc=$RC ($(( $(date +%s) - T0 )) s) log $(dirname "$LOG")/g0b_step_${STAGE}_$ID.log"
  if [ "$RC" != 0 ]; then
    grep -h "G0B-VALIDITY-VIOLATION" -A1 "$(dirname "$LOG")/g0b_step_${STAGE}_$ID.log" | head -4
    tail -n 6 "$(dirname "$LOG")/g0b_step_${STAGE}_$ID.log" | sed 's/^/    | /'
    NFAIL=$((NFAIL+1)); [ "$KEEP" = 1 ] || break
  else
    DONE_STEPS="$DONE_STEPS $ID"
  fi
done < <(python -B scripts/g0b_stages.py steps "$STAGE")
[ -s "$OV/G0B_VIOLATIONS.txt" ] && { echo "GPU-0 assertion fired:"; tail -n 6 "$OV/G0B_VIOLATIONS.txt"; }
# markers + install + compare
VS=$(python -B -c "import sys,json; sys.path.insert(0,'scripts'); import g0b_valid as V; print(json.dumps(V.valid_set_info()))")
marker() {   # dir ; a stage with failed steps leaves .g0b_rebuilding in place and writes REBUILD_INCOMPLETE.txt
  if [ "$NFAIL" != 0 ]; then
    { echo "stage $STAGE ($MODE) INCOMPLETE: $NFAIL failed steps; completed:$DONE_STEPS; $(date '+%F %T'); commit $COMMIT"; } > "$1/REBUILD_INCOMPLETE.txt"
    return
  fi
  rm -f "$1/REBUILD_INCOMPLETE.txt"
  # [exp-G0C] a directory rebuilt by an earlier stage too (results/own: S-B, S-C1, S-C2) keeps that stage's marker
  # below the new one (before: overwritten, so the provenance of the earlier stage's files was lost)
  local PREV=""; [ -e "$1/REBUILT_FROM_VALID.txt" ] && PREV=$(cat "$1/REBUILT_FROM_VALID.txt")
  { echo "rebuilt from valid inputs (GPU-1 episodes and GPU-1 / CPU trainings only) by scripts/g0b_rebuild.sh"
    echo "stage: $STAGE   mode: $MODE   finished: $(date '+%F %T')   failed steps: $NFAIL"
    echo "steps completed:$DONE_STEPS"
    if [ -n "$NOTRUN" ]; then
      echo "NOTE: partial stage run (--only); steps of $STAGE NOT run: $NOTRUN"
      python -B - "$STAGE" "$(basename "$1")" "$NOTRUN" <<'EOF'
import sys; sys.path.insert(0, "scripts")
import g0b_stages as G
st, d, nr = sys.argv[1], sys.argv[2], set(sys.argv[3].split())
w = [s["id"] for s in G.S if s["stage"] == st and s["id"] in nr and f"res:{d}" in s["writes"]]
print(f"NOTE: steps not run that are listed as writers of {d} in the map: {' '.join(w)}" if w else
      f"no step that was not run is listed as a writer of {d}")
EOF
    fi
    echo "git commit (checkpoint before the stage): $COMMIT"
    [ -e "$1/PARTIAL.txt" ] && echo "NOTE: PARTIAL OUTPUT — $(cat "$1/PARTIAL.txt")"
    [ -e "$1/PI0_PENDING.txt" ] && echo "NOTE: pi0 rows / sections of this directory are PENDING ($(head -1 "$1/PI0_PENDING.txt")); filled in stage S-F"
    echo "inputs (valid sets / valid job trees) with their counts at the time:"
    python -B -c "import sys; sys.path.insert(0,'scripts'); import g0b_valid as V; print(V.inputs_lines())"
    echo "raw: $VS"
    [ -n "$PREV" ] && { echo; echo "---- marker of an earlier rebuild of this directory (files not rewritten since keep its provenance) ----"; echo "$PREV"; }
  } > "$1/REBUILT_FROM_VALID.txt"
  rm -f "$1/.g0b_rebuilding"
}
# real stages on an incomplete campaign 1 (S-B: LIBERO-10 keys complete, other suites not): every table of
# results/own is labelled PARTIAL (first line / json key / PARTIAL.txt); stage S-C1 unlabels and overwrites them
if [ "$MODE" = real ] && [ "$NFAIL" = 0 ] && [ "$STAGE" = S-B ] && \
   ! python -B scripts/g0b_stages.py check S-C1 --only C01 >/dev/null 2>&1; then
  echo "partial outputs: $(python -B scripts/g0b_valid.py partial-label results/own --campaign1)"
fi
CMPDIRS=""
for d in $OUTS; do
  if [ "$MODE" = dry ]; then t=$OV/results/$d; else t=$RUN/results/$d; fi
  c=$(python -B -c "import sys; sys.path.insert(0,'scripts'); import g0b_valid as V; print(V.classify('$d'))")
  if [ "$c" = jtree ]; then
    A=$([ "$MODE" = dry ] && echo "$OV/results/$d" || echo "$RUN/results/gpu0_rerun/g0b_assembled/$d")
    [ -d "$A" ] && marker "$A"
    if [ "$MODE" = real ] && [ "$NFAIL" = 0 ]; then   # install the new top-level analysis files into results/<d>
      mkdir -p "$SUP/$d"
      find "$A" -maxdepth 1 -type f | while read -r f; do
        b=$(basename "$f"); [ -e "results/$d/$b" ] && mv "results/$d/$b" "$SUP/$d/$b"; cp -p "$f" "results/$d/$b"; done
      for sub in $(find "$A" -mindepth 1 -maxdepth 1 -type d ! -type l -printf '%f\n'); do
        [ -e "results/$d/$sub" ] && mv "results/$d/$sub" "$SUP/$d/$sub"; cp -rp "$A/$sub" "results/$d/$sub"; done
      echo "installed from $A (inputs in results/gpu0_rerun/valid; runs/ here still holds the GPU-0 originals)" >> "results/$d/REBUILT_FROM_VALID.txt"
      cat "$A/REBUILT_FROM_VALID.txt" >> "results/$d/REBUILT_FROM_VALID.txt"
    fi
    CMPDIRS="$CMPDIRS $A:$RUN/results_before_gpu0_rerun/$d"
  elif [ -d "$t" ]; then
    marker "$t"; CMPDIRS="$CMPDIRS $t:$RUN/results_before_gpu0_rerun/$d"
  elif [ -f "$t" ]; then
    [ "$MODE" = real ] && echo "$STAGE rebuilt $(date '+%F %T') commit $COMMIT failed steps $NFAIL" > "results/gpu0_rerun/g0b_rebuilt_files/$d"
    CMPDIRS="$CMPDIRS $t:$RUN/results_before_gpu0_rerun/$d"
  fi
done
if [ "$MODE" = dry ]; then
  echo "dry labels: $(python -B scripts/g0b_valid.py dry-label "$OV")"
  DRYBANNER="**$(python -B -c "import sys; sys.path.insert(0,'scripts'); import g0b_valid as V; print(V.partial_banner())")** (the comparison below is of a dry run)"
else
  DRYBANNER=""
fi
{ [ -n "$DRYBANNER" ] && { echo "$DRYBANNER"; echo; }
  echo "# Comparison after stage $STAGE ($MODE) with the snapshot results_before_gpu0_rerun/"; echo
  echo "Built $(date '+%F %T') by scripts/g0b_rebuild.sh; commit $COMMIT; failed steps $NFAIL; steps:$DONE_STEPS"; echo; } > "$CMP"
for p in $CMPDIRS; do
  # zero crossings flagged for difference rows only; the full interval listing goes to compare_<stage>_intervals_<d>.csv
  python -B scripts/g0b_compare.py "${p%%:*}" "${p##*:}" --md --zero-diff-only \
      --intervals-csv "${CMP%.md}_intervals_$(basename "${p%%:*}").csv" >> "$CMP" 2>&1 || echo "(compare failed for $p)" >> "$CMP"
done
echo "[$(date '+%F %T')] g0b_rebuild $STAGE done: failed steps $NFAIL; comparison $CMP"
[ "$NFAIL" = 0 ]
