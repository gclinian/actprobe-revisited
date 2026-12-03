#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0B] Proof that the "π0 not yet re-run" mode (G0B_PI0_PENDING=1) leaves every SmolVLA (and π0.5) number
# bit-identical. Switch OFF, snapshot inputs (results_before_gpu0_rerun/), outputs only in scratch/g0b/out/pending_proof/.
#   A = original behaviour (flag off): rep_pi0_analysis, rep_decomp, rep_pi05_analysis (three seeds), replan, sensor
#   B = pending mode: g0b_rep_pi0_pending.py into an EMPTY results/rep_pi0 (no π0 input exists), then the same four
#       with G0B_PI0_PENDING=1
# then python scripts/g0b_pending_proof.py compares A, B and the snapshot.   CPU only, <= 3 workers, nice 15.
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export CUDA_VISIBLE_DEVICES=""
source env.sh >/dev/null
P=$RUN/scratch/g0b/out/pending_proof
mkdir -p "$P"
W="rep_decomp,rep_pi05_s012,replan,sensor"
python -B scripts/g0b_valid.py snapshot-overlay "$P/A" --writable "rep_pi0,$W" || exit 1
python -B scripts/g0b_valid.py snapshot-overlay "$P/B" --writable "$W" --empty rep_pi0 || exit 1
# B starts without any π0-derived output of the π0.5 analysis (only its π0.5 inputs: dataset / labels files)
rm -f "$P"/B/results/rep_pi05_s012/*_P4_*.csv "$P"/B/results/rep_pi05_s012/*_P3_*.csv "$P"/B/results/rep_pi05_s012/summary.md
run() {   # root flag log cmd...
  local R=$1 F=$2 L=$3; shift 3
  ( cd "$R" && source "$R/env.sh" >/dev/null && export G0B_PI0_PENDING=$F OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      OPENBLAS_NUM_THREADS=1 REP_PI05_OUT=$R/results/rep_pi05_s012 REP_PI05_SEEDS=0,1,2 && \
      /usr/bin/time -f "%e s" nice -n 15 "$@" ) > "$P/$L.log" 2>&1
  echo "  $L rc=$? ($(tail -1 "$P/$L.log"))"
}
for X in A B; do
  R=$P/$X; F=$([ $X = B ] && echo 1 || echo 0)
  echo "== $X (G0B_PI0_PENDING=$F)"
  if [ $X = A ]; then run $R 0 A_rep_pi0 python -B scripts/rep_pi0_analysis.py
  else run $R 1 B_rep_pi0_pending python -B scripts/g0b_rep_pi0_pending.py; fi
  run $R $F ${X}_rep_decomp python -B scripts/rep_decomp.py --n-boot 2000
  run $R $F ${X}_rep_pi05 python -B scripts/rep_pi05_analysis.py
  run $R $F ${X}_replan python -B scripts/replan_analysis.py
  run $R $F ${X}_sensor python -B scripts/sensor_analysis.py
done
python -B scripts/g0b_pending_proof.py "$P" | tee "$P/proof.md"
