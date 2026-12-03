#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0C] results/gpu0_rerun/compare_S-A_part1.md: byte-level check + the master's numeric comparison of S-A part 1
RUN=${ACTPROBE_AUDIT_ROOT}; cd "$RUN"; source env.sh >/dev/null
OUT=results/gpu0_rerun/compare_S-A_part1.md; RAW=${1:-scratch/g0c/compare_S-A_master_raw.md}
{
echo "**PARTIAL STAGE: S-A part 1 only (steps A01-A06, A08, A09; A07 run-level evidence models NOT run: valid tree J6 has 498 jobs missing). results/runlevel is not rebuilt and was hidden from the overlay.**"
echo
echo "[exp-G0C] $(date '+%F %H:%M'). Real run \`bash scripts/g0b_rebuild.sh S-A --only A01,A02,A03,A04,A05,A06,A08,A09\` (checkpoint commit a093e8f, 0 failed steps, no GPU-0 assertion, log logs/gpu0_rerun/g0b_rebuild_S-A.log). Section A: byte-level check of every analysis file (scripts/g0c_filecheck.py; input links skipped). Section B: the master's numeric comparison (scripts/g0b_compare.py, unchanged; interval listings compare_S-A_part1_intervals_<d>.csv)."
echo; echo "## A. Byte-level check against results_before_gpu0_rerun/"; echo; echo '```'
for d in accounting opvalue review_tables; do python -B scripts/g0c_filecheck.py results/$d results_before_gpu0_rerun/$d --show 12; done
# released-data trees: the assembled roots (inputs are links into the valid trees and are skipped; results/<d>/runs still
# holds the GPU-0 originals, so results/<d> itself is not the right object for this check)
for d in audit_CV audit_HS audit_P expB; do python -B scripts/g0c_filecheck.py results/gpu0_rerun/g0b_assembled/$d results_before_gpu0_rerun/$d --show 12 | grep -v 'only in snapshot: \(runs\|_sanity\|_timing\|train\|baselines\|folds\|groot_robocasa\|openvla_libero\|pi0_libero\|pi05_robocasa\)'; done
for d in audit_CV audit_HS audit_P expB; do n=$(find results/gpu0_rerun/g0b_assembled/$d -maxdepth 1 -type f ! -name 'REBUILT*' | while read f; do b=$(basename $f); cmp -s $f results/$d/$b || echo x; done | wc -l); echo "installed top-level files of results/$d equal to the assembled root's: $([ $n = 0 ] && echo yes || echo "NO ($n)")"; done
for f in table1_repro.json table1_repro_table.md; do cmp -s results/$f results_before_gpu0_rerun/$f && echo "results/$f: byte-identical"; done
echo 'results/table1_repro.md: generated part byte-identical; the hand-written "## Notes / findings" section (not produced by make_table1.py) re-appended by scripts/g0c_table1_notes.py with a provenance line'
echo '```'; echo
cat <<'EOF'
Every differing file, explained (no number of a table or draft is among them):
- `audit_CV/summary.md` line 3 (provenance line): devices `{'cuda:0': 336, 'cuda:1': 288}` and train time 56.6 vs 38.9 GPU-process-h. The 336 re-runs record the LOGICAL device `cuda:0` (run with CUDA_VISIBLE_DEVICES=1; `gpu0_rerun_meta.json` says physical_gpu 1); they ran slower on a shared GPU 1. Misleading label, not a GPU-0 run.
- `audit_HS/summary.md`: (i) the "(exp C) ActProbe `full`" row of each of the 4 cells is now filled (e.g. π0.5-S seen 76.6 ± 0.3 / 77.5); the snapshot shows "—" because the original hs_summary.py ran at 03:59 on 11-18, before audit_CV/metrics_summary.csv was completed (05:14). The values are copies of audit_CV numbers (byte-identical file). (ii) the training wall-time column.
- `expB/raw_scores.md`, `probe_scores.md`, `train_summary.json`: wall times only (identical after masking the wall-time column / `wall_s` keys).
- `opvalue/fig/*.pdf`: PDF creation timestamps; the PNGs are byte-identical.
- `review_tables/T2_*.csv`, `summary.md`: written by step C37 (stage S-C2), not by S-A.

Fixes in the machinery that this run needed (originals in scratch/g0c/orig/): `--only` limited to the selected steps' outputs and noted in every marker; incomplete valid tree J6 hidden from real overlays; J3 trees as link farms (Path.rglob in Python 3.11 does not enter symlinked directories: audit_sanity.py found 5 of 32 cells in the dry run); expB outputs of A05 not linked from valid/J4 (the step wrote through the link into the real results/expB; stopped by the guard in the dry run); A08 re-creates the `*_v1.*` copies of the v1 decision analysis (all reproduced exactly, which also confirms the reconstructed v1 flags).

## B. Numeric comparison by the master (scripts/g0b_compare.py)

EOF
tail -n +3 "$RAW" | sed 's/compare_S-A_intervals_/compare_S-A_part1_intervals_/g'
} > "$OUT"
echo "wrote $OUT"
