#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-E3] DRY pass of the own-rollout screening harness on the PARTIAL valid sets, LIBERO-10 only:
# every reference row and every variant once (proves the code runs inside the 60 CPU-minute budget).
# Outputs: results/method_own/dry/screen_dry.tsv (first line PARTIAL DATA), dry/rows/<variant>.json. NOT screen.tsv.
#   bash scripts/e3_batch_dry.sh <commit>
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh > /dev/null
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
C=${1:?commit}
V1="stac_single,stac_energy,lookup,gate_timer,ev_proprio_count,ev_proprio_hazard,ev_plus_stac,rec_predictor,disp_cum"
V2="hs_dyn_lr,hs_dyn_gbt"
V3="disp_dyn,all_gbt,priv_events_upper"
V4="replicate_twin_m1,replicate_twin_m2,replicate_twin_m4,replicate_twin_m1_stac,replicate_twin_m2_stac,replicate_twin_m4_stac"
nice -n 15 python -B scripts/e3_screen.py --variant stac_single --dry --suites libero_10 --commit "$C" > logs/method_own/e3_dry_p0.log 2>&1
V1=${V1#stac_single,}
i=1
for V in "$V1" "$V2" "$V3" "$V4"; do
  nice -n 15 python -B scripts/e3_screen.py --variant "$V" --dry --suites libero_10 --commit "$C" > logs/method_own/e3_dry_p$i.log 2>&1 &
  i=$((i+1))
done
wait
echo "E3_DRY_BATCH_DONE $(date '+%F %T')"
