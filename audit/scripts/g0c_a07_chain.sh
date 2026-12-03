#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0C] Chain for step A07 (run-level evidence models E) after the J6 re-run, CPU only, no GPU:
#   1. wait until tmux session ap-g0j-chain is gone AND results/gpu0_rerun/valid/J6/MISSING.txt exists and is empty
#      (give up after ${A07_LIMIT_S:-72000} s = 20 h, with a journal line)
#   2. check results/gpu0_rerun/jobs_effect_J6.csv: every re-run complete; count bit-identical / different (log + journal)
#   3. bash scripts/g0b_rebuild.sh S-A --only A07 (commits first, overlay, markers, comparison)
#   4. comparison -> results/gpu0_rerun/compare_S-A_part2.md (+ _part2 interval csvs); headline A11 ->
#      results/gpu0_rerun/headline_S-A_part2.md (scripts/g0c_headline_SA2.py); journal line; git checkpoint
# Usage: tmux new-session -d -s ap-g0c-A07 "bash scripts/g0c_a07_chain.sh"     Log: logs/gpu0_rerun/g0c_a07_chain.log
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export CUDA_VISIBLE_DEVICES=""
LOG=logs/gpu0_rerun/g0c_a07_chain.log
exec >> "$LOG" 2>&1
J() { echo "$(date '+%F %H:%M') [exp-G0C] $*" >> JOURNAL.md; echo "[$(date '+%F %T')] $*"; }
LIM=${A07_LIMIT_S:-72000}; T0=$(date +%s)
echo "[$(date '+%F %T')] chain start (limit $LIM s)"
while true; do
  M=results/gpu0_rerun/valid/J6/MISSING.txt
  if ! tmux has-session -t ap-g0j-chain 2>/dev/null && [ -e "$M" ] && [ ! -s "$M" ]; then break; fi
  if [ $(( $(date +%s) - T0 )) -ge "$LIM" ]; then
    J "A07 chain GAVE UP after $LIM s: J6 not complete (ap-g0j-chain $(tmux has-session -t ap-g0j-chain 2>/dev/null && echo running || echo gone); MISSING.txt $([ -e "$M" ] && wc -w < "$M" || echo absent) entries); nothing run"
    exit 2
  fi
  sleep 120
done
echo "[$(date '+%F %T')] J6 complete; checking jobs_effect_J6.csv"
source env.sh >/dev/null
CHK=$(python -B - <<'EOF'
import pandas as pd
d = pd.read_csv("results/gpu0_rerun/jobs_effect_J6.csv")
n = len(d); comp = int(d.rerun_complete.astype(str).eq("True").sum())
bi = int(d.scores_bit_identical.astype(str).eq("True").sum())
mx = pd.to_numeric(d.max_abs_score_diff, errors="coerce").max()
print(f"{n} {comp} {bi} {n - bi} {mx}")
EOF
)
read -r N COMP BI DIFF MX <<< "$CHK"
echo "jobs_effect_J6.csv: rows $N, re-runs complete $COMP, scores bit-identical $BI, different $DIFF, max |score diff| $MX"
if [ -z "${N:-}" ] || [ "$COMP" != "$N" ] || [ "$N" -lt 498 ]; then
  J "A07 chain STOPPED: jobs_effect_J6.csv incomplete (rows ${N:-?}, complete ${COMP:-?} of 498 expected); A07 not run"
  exit 3
fi
J "J6 re-run complete: $COMP of $N evidence-model trainings re-run on GPU 1; scores bit-identical $BI, different $DIFF (max |score diff| $MX) (results/gpu0_rerun/jobs_effect_J6.csv); starting S-A --only A07"
bash scripts/g0b_rebuild.sh S-A --only A07
RC=$?
echo "[$(date '+%F %T')] g0b_rebuild S-A --only A07 rc=$RC"
G=results/gpu0_rerun
if [ -e $G/compare_S-A.md ]; then
  for f in $G/compare_S-A_intervals_*.csv; do [ -e "$f" ] && mv "$f" "${f/compare_S-A_intervals_/compare_S-A_part2_intervals_}"; done
  { echo "**S-A part 2: step A07 only (run-level evidence models E on the valid tree J6); A01-A06, A08, A09 are in compare_S-A_part1.md. rc of the stage: $RC.**"; echo
    sed 's/compare_S-A_intervals_/compare_S-A_part2_intervals_/g' $G/compare_S-A.md; } > $G/compare_S-A_part2.md && rm $G/compare_S-A.md
fi
if [ "$RC" = 0 ]; then
  python -B scripts/g0c_headline_SA2.py && \
    { echo "## Byte-level check"; echo; echo '```'; python -B scripts/g0c_filecheck.py $G/g0b_assembled/runlevel results_before_gpu0_rerun/runlevel --show 20 | grep -v 'only in snapshot: \(runs\|smoke\|derived\)/'; echo '```'; } >> $G/compare_S-A_part2.md
  H=$(grep -m1 'DR1 flags' $G/headline_S-A_part2.md)
  J "S-A part 2 (A07) REAL done: rc 0; $G/compare_S-A_part2.md, $G/headline_S-A_part2.md ($H)"
  bash scripts/git_checkpoint.sh "[exp-G0C] S-A part 2 (A07 run-level evidence models) rebuilt from valid J6; headline_S-A_part2.md, compare_S-A_part2.md" | tail -1
else
  J "S-A part 2 (A07) FAILED rc $RC: see logs/gpu0_rerun/g0b_rebuild_S-A.log and g0b_step_S-A_A07.log; no headline written"
fi
echo "[$(date '+%F %T')] chain end"
