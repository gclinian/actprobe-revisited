#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-E3] Own-rollout screening on the COMPLETE valid sets. NOT to be started before the lead has registered the
# prediction (predictions.tsv) and given the go-ahead.
#   bash scripts/e3_batch.sh prepare            rebuild valid sets (must be complete), privileged labels, feature
#                                               store, protocol + lock (+ guard demo); no variant is scored
#   bash scripts/e3_batch.sh verify <REF_ROOT>  harness verification against the rebuilt own-audit / replicate
#                                               outputs (REF_ROOT = run directory after the G0B rebuild of S-B/S-C1,
#                                               or a G0B overlay root on the complete valid sets)
#   bash scripts/e3_batch.sh screen <RUN_TOKEN> [VARIANTS]
#                                               RUN_TOKEN = the short hash printed by `bash scripts/git_checkpoint.sh
#                                               "<what is about to start>"`, run by hand just before; refused unless it
#                                               is the current HEAD commit (read from .git, no git command). Then every
#                                               reference row and variant (default: all) on the four suites
#                                               (replicate_twin_*: LIBERO-10), leaderboard
# Logs: logs/method_own/e3_batch_<stage>_<time>.log. CPU only, nice 15, <= 4 processes.
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
STAGE=${1:?stage}
LOG=logs/method_own/e3_batch_${STAGE}_$(date +%Y%m%d-%H%M%S).log
exec > >(tee "$LOG") 2>&1
echo "[$(date '+%F %T')] e3_batch $STAGE"
case "$STAGE" in
  prepare)
    source env.sh > /dev/null
    # rebuild a valid set only if it is not complete yet (a rebuild swaps the directory under other agents' readers)
    for C in campaign1 campaign2; do
      python3 -c "import json,sys; sys.exit(0 if json.load(open('data/smolvla_nominal/${C}_valid/valid_set.json'))['complete'] else 1)" \
        || nice -n 15 python scripts/g0s_build_valid.py $C || exit 1
    done
    # fresh store: the partial-data store / labels of the dry run are removed (moved aside) before the complete build
    STAMP=$(date +%Y%m%d-%H%M%S)
    mkdir -p cache/e3/dry_store_$STAMP
    for d in features hs priv labels; do [ -d cache/e3/$d ] && mv cache/e3/$d cache/e3/dry_store_$STAMP/; done
    python -B -c "
import sys; sys.path.insert(0, 'src')
from method_own import valid as V
for c in (1, 2):
    i = V.valid_info(c); print(c, i['present'], i['planned'], i['complete'])
    assert i['complete'], f'campaign{c}_valid incomplete'" || exit 1
    ( source env_rollout.sh > /dev/null; NUMBA_CACHE_DIR=$RUN/cache/e3/numba nice -n 15 python -B scripts/e3_labels.py --workers 3 \
        2>&1 | grep -v -E 'robosuite WARNING|private macro|setup_macros' ) || exit 1
    nice -n 15 python -B scripts/e3_features.py --workers 3 || exit 1
    nice -n 15 python -B scripts/e3_protocol.py || exit 1
    ;;
  verify)
    source env.sh > /dev/null
    REF=${2:?REF_ROOT}
    nice -n 15 python -B scripts/e3_verify.py --ref "$REF" --out results/method_own || exit 1
    ;;
  screen)
    source env.sh > /dev/null
    [ -f cache/e3/protocol/lock.json ] || { echo "no complete-data protocol: run 'prepare' first"; exit 1; }
    H=${2:-}
    [ -n "$H" ] || { echo "REFUSED: screen needs the run token (short hash printed by scripts/git_checkpoint.sh)"; exit 3; }
    HEADREF=$(sed -n 's/^ref: //p' .git/HEAD)
    if [ -n "$HEADREF" ]; then
      FULL=$(cat ".git/$HEADREF" 2>/dev/null || awk -v r="$HEADREF" '$2 == r {print $1}' .git/packed-refs)
    else
      FULL=$(cat .git/HEAD)
    fi
    case "$FULL" in "$H"*) ;; *) echo "REFUSED: run token $H is not the current HEAD commit ($FULL)"; exit 3;; esac
    [ ${#H} -ge 7 ] || { echo "REFUSED: run token must have at least 7 characters"; exit 3; }
    echo "run token $H = HEAD $FULL"
    ALL=${3:-"stac_single,stac_energy,lookup,gate_timer,ev_proprio_count,ev_proprio_hazard,ev_plus_stac,rec_predictor,disp_cum|hs_dyn_lr,hs_dyn_gbt,stack2_own|disp_dyn,all_gbt,priv_events_upper|all_stack"}
    nice -n 15 python -B scripts/e3_screen.py --variant stac_single --commit "$H" > logs/method_own/e3_screen_p0.log 2>&1
    i=1
    PIDS=()
    IFS='|' read -ra GROUPS_ <<< "$ALL"
    for V in "${GROUPS_[@]}"; do
      V=${V#stac_single,}
      nice -n 15 python -B scripts/e3_screen.py --variant "$V" --commit "$H" > logs/method_own/e3_screen_p$i.log 2>&1 &
      PIDS+=($!)
      i=$((i+1))
    done
    wait "${PIDS[@]}"      # a bare 'wait' would also wait for the tee of the log redirection and never return
    nice -n 15 python -B scripts/e3_screen.py --suites libero_10 --commit "$H" \
      --variant replicate_twin_m1,replicate_twin_m2,replicate_twin_m4,replicate_twin_m1_stac,replicate_twin_m2_stac,replicate_twin_m4_stac \
      > logs/method_own/e3_screen_rt.log 2>&1
    python -B scripts/e3_leaderboard.py
    ;;
  *) echo "unknown stage $STAGE"; exit 2;;
esac
echo "[$(date '+%F %T')] e3_batch $STAGE done"
