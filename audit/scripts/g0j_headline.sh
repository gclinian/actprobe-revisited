#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0J] Headline table of the cross-validated audit (C) recomputed from the valid tree results/gpu0_rerun/valid/J2
# (GPU-1 originals + GPU-1 re-runs) with the unchanged scripts/cv_metrics.py (root switched by AP_CV_ROOT), then
# compared with the original results/audit_CV/metrics_summary.csv -> results/gpu0_rerun/audit_CV_headline_valid.md.
# CPU only. Partial trees give a partial table, labelled as such (researcher's rule: no stand-in data).
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
source env.sh >/dev/null
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
V=results/gpu0_rerun/valid/J2
python -B scripts/g0j_valid.py J2 || exit 1
# an incomplete tree is allowed: cv_metrics skips runs without scores (marker dirs), and g0j_headline_table.py
# shows ONLY the benchmarks that STATUS.json marks complete; the others appear as "not yet re-run".
[ -s $V/MISSING.txt ] && echo "valid tree J2 incomplete: $(wc -l < $V/MISSING.txt) runs missing (partial table)"
AP_CV_ROOT=$RUN/$V nice -n 5 python -B scripts/cv_metrics.py --workers 4 > logs/gpu0_rerun/J2/cv_metrics_valid.log 2>&1 || exit 1
# keep the metrics out of the valid tree (they contain partial rows of incomplete settings): move them aside
M=results/gpu0_rerun/audit_CV_metrics_valid; mkdir -p $M
for f in metrics_long.csv metrics_summary.csv sanity.md sanity.json; do mv -f $V/$f $M/$f; done
cp $V/STATUS.json $M/STATUS_at_build.json
echo "cv_metrics.py outputs on the valid tree J2 as of $(date '+%F %H:%M'); rows of benchmarks with complete=false in STATUS_at_build.json are PARTIAL DATA (missing GPU-0 runs not yet re-run) and must not be used." > $M/README.txt
python -B scripts/g0j_headline_table.py
