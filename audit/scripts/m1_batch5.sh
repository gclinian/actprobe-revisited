#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-M1] Development screen of Q44 (protocol v3; m1_screen_v3.py). Usage: bash scripts/m1_batch5.sh <commit>
# Sequential variants, each with <= 5 worker processes at nice 15, one thread each, CPU only.
set -u
C=${1:?commit}
cd ${ACTPROBE_AUDIT_ROOT}
source env.sh > /dev/null 2>&1
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
S="nice -n 15 python -B scripts/m1_screen_v3.py --commit $C --store-scores --procs 5"
$S --variant ref_stac --notes "reference row of the m1 screen (training-free)"
$S --variant m1_lv2_noclock --notes "Q44 (a)/(c-part): levels_v2 without the clock"
$S --variant m1_lv2_clock --notes "Q44 (b): levels_v2 with the clock term"
P="--settings pi05_robocasa pi05_robocasa_multistage"
$S --variant m1_hs_pca_gbt $P --notes "Q44 (c) diagnostic: hidden-state member alone (pi0.5 settings only)"
$S --variant m1_lv2_hs_noclock $P --notes "Q44 (c): levels_v2 (no clock) + hidden-state member on the two pi0.5 settings"
echo "BATCH5 DONE $(date '+%F %T')"
