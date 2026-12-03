#!/usr/bin/env bash
# [exp-an] Round 3 / P19: final analysis of the official setting's SECOND noise seed (arm A seed 1,
# data/c3_campA_nas16_mon8_s1) and of both seeds together. CPU only. Log: logs/an_finish_c3A2.log.
#
# Usage:  bash scripts/wm_an_finish_c3A2.sh            run now (stops with a message if seed 1 is not complete)
#         bash scripts/wm_an_finish_c3A2.sh --wait     wait until tmux session wm-c3-campA-s1 has ended, then check and
#                                                      run (never runs when the campaign stopped early)
#         bash scripts/wm_an_finish_c3A2.sh --force    rerun although data/an/locks/finish_c3A2.done exists
# Tags: c3A = seed 0 only (unchanged, not recomputed); c3As1 = seed 1 alone; c3A2 = both seeds (1,000 episodes,
# protocol B only, every (task, init) scene in one fold). Steps (under the heavy-analysis lock, inherited by the
# campaign script):
#   0. check: seed-1 plan = 500 keys, all recorded, no key whose last record is an error (else STOP, nothing run)
#   1. wm_an_campaign.sh <s1> c3As1            (transfer sources pi0_bundled, pi0_released, smolvla_lw (+ env6 pair),
#   2. wm_an_campaign.sh <s0>,<s1> c3A2         c3B_env7; in-domain only with >= 30 failures; per-seed table if trained)
#   3. wm_an_label_free.py c3A2 c3As1           (group intervals of the label-free detectors; n/a below 15 failures)
#   4. wm_an_paired.py c3A c3As1                (seed against seed)
#   5. wm_an_stream_compare.py c3A2 c3B          -> results/an/c3A2/vs_c3B_stream.{md,csv}
#   6. wm_an_tce_motion.py (all sets + c3A2_env7) -> results/an/tce_motion.csv
#   7. wm_an_relcons.py c3A2_env6 --out-stem relcons_c3A2   (only with >= 15 failures; P18 floor rule)
#   8. wm_an_p19.py                              -> results/an/c3A2/p19_quantities.{md,csv}
#   9. wm_an_final.py (final cross-set re-render)
# Test hook (synthetic data only): FIN_TEST_PREFIX=fmtcheck_ FIN_S0=<dir> FIN_S1=<dir> FIN_NPLAN=<n> uses tags
# <prefix>c3As1 / <prefix>c3A2, its own log / lock / done names, and skips step 9.
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
PFX=${FIN_TEST_PREFIX:-}
S0=${FIN_S0:-data/c3_campA_nas16_mon8}
S1=${FIN_S1:-data/c3_campA_nas16_mon8_s1}
NPLAN=${FIN_NPLAN:-500}
T1=${PFX}c3As1
T2=${PFX}c3A2
LOG=$WM_LOGS/an_finish_${PFX}c3A2.log
exec > >(tee -a "$LOG") 2>&1
PY="$WM_RUN/env_ap/bin/python -W ignore"
LOCKS=$WM_RUN/data/an/locks
DONE=$LOCKS/finish_${PFX}c3A2.done
mkdir -p "$LOCKS"
say() { echo "=== [$(date '+%Y-%m-%d %H:%M %Z')] $*"; }
fail() { say "STOPPED: $*"; exit 1; }
MODE=${1:-run}

exec 8>"$LOCKS/finish_${PFX}c3A2.lock"
flock -n 8 || { say "another wm_an_finish_c3A2.sh is running; exiting"; exit 1; }
if [ -e "$DONE" ] && [ "$MODE" != "--force" ]; then
  say "already done ($(cat "$DONE")); use --force to rerun"; exit 0
fi

if [ "$MODE" = "--wait" ]; then
  say "waiting for tmux session wm-c3-campA-s1 to end (poll 60 s)"
  while tmux has-session -t wm-c3-campA-s1 2>/dev/null; do sleep 60; done
  say "wm-c3-campA-s1 has ended"
fi

say "0/9 check: seed 1 complete? ($S1)"
S1ABS=$S1; [[ "$S1ABS" = /* ]] || S1ABS=$WM_RUN/$S1
$PY - "$S1ABS" "$NPLAN" <<'EOF' || fail "seed 1 is not complete (see the line above); nothing was run"
import json, sys
sys.path.insert(0, ".")
from pathlib import Path
from wm_an import sources
root, n_plan = Path(sys.argv[1]), int(sys.argv[2])
plan = [json.loads(l)["key"] for l in open(root / "plan.jsonl") if l.strip()]
recs, n_err, n_bad = sources.harness_records(root)
keys = {r["key"] for r in recs}
missing = set(plan) - keys
print(f"plan keys {len(plan)} (unique {len(set(plan))}); recorded {len(keys)}; missing {len(missing)}; keys whose last "
      f"record is an error {n_err}; not in plan {len(keys - set(plan))}; unparsable lines {n_bad}")
ok = len(plan) == n_plan and len(set(plan)) == n_plan and not missing and n_err == 0 and not (keys - set(plan))
sys.exit(0 if ok else 1)
EOF

exec 9>"$LOCKS/heavy.lock"
say "waiting for the heavy-analysis lock (data/an/locks/heavy.lock)"
flock 9
export WM_AN_LOCK_HEAVY=held
T0=$(date +%s)

say "1/9 campaign analysis of seed 1 alone ($T1)"
AN_SKIP_FINAL=1 bash scripts/wm_an_campaign.sh "$S1" "$T1" || fail "campaign $T1 (see $WM_LOGS/an_campaign_$T1.log)"
say "2/9 campaign analysis of both seeds ($T2)"
AN_SKIP_FINAL=1 bash scripts/wm_an_campaign.sh "$S0,$S1" "$T2" || fail "campaign $T2 (see $WM_LOGS/an_campaign_$T2.log)"
for f in "results/an/transfer/c3B_env7__${T2}_env7.csv" "$WM_RUN/data/an/transfer/c3B_env7__${T2}_env7_episodes.csv.gz"; do
  [ -s "$f" ] || fail "missing arm-B transfer output $f"
done

say "3/9 label-free detectors with group intervals"
$PY scripts/wm_an_label_free.py "$T2" "$T1" > "$WM_LOGS/an_label_free_${PFX}c3A2.log" 2>&1 || fail "wm_an_label_free.py (see log)"
echo "  results/an/$T2/label_free.md, results/an/$T1/label_free.md"

say "4/9 seed against seed (c3A vs $T1)"
$PY scripts/wm_an_paired.py c3A "$T1" > "$WM_LOGS/an_paired_c3A_$T1.log" 2>&1 || fail "wm_an_paired.py (see log)"
echo "  results/an/paired/c3A__$T1.{md,csv}"

say "5/9 feature statistics, both seeds vs arm B (successes)"
$PY scripts/wm_an_stream_compare.py "$T2" c3B > "$WM_LOGS/an_stream_compare_$T2.log" 2>&1 || fail "wm_an_stream_compare.py (see log)"
echo "  results/an/$T2/vs_c3B_stream.{md,csv}"

say "6/9 TCE vs motion (all sets + ${T2}_env7; overwrites results/an/tce_motion.csv)"
$PY scripts/wm_an_tce_motion.py pi0_released smolvla_lw smS_env7 lwL_env7 c3A_env7 c3B_env7 pi05_full "${T2}_env7" \
  > "$WM_LOGS/an_tce_motion.log" 2>&1 || fail "wm_an_tce_motion.py (see log)"

NF=$($PY -c "import sys; sys.path.insert(0, '.'); from wm_an import common as C; print(C.load_feature_meta('${T2}_env6')['n_fail'])")
if [ "$NF" -ge 15 ]; then
  say "7/9 P18 consistency score on ${T2}_env6 ($NF failures; same floor rule)"
  $PY scripts/wm_an_relcons.py "${T2}_env6" --out-stem "relcons_$T2" > "$WM_LOGS/an_relcons_$T2.log" 2>&1 \
    || fail "wm_an_relcons.py (see log)"
  echo "  results/an/relcons_$T2.{md,csv}"
else
  say "7/9 P18 consistency score skipped: ${T2}_env6 has $NF failures < 15"
fi

say "8/9 P19 quantities"
$PY scripts/wm_an_p19.py --two "$T2" --one "$T1" > "$WM_LOGS/an_p19_$T2.log" 2>&1 || fail "wm_an_p19.py (see log)"
echo "  results/an/$T2/p19_quantities.{md,csv}"

if [ -n "$PFX" ]; then
  say "9/9 final re-render skipped (test prefix $PFX)"
else
  say "9/9 final cross-set re-render"
  $PY scripts/wm_an_final.py || fail "wm_an_final.py"
fi

date '+%Y-%m-%d %H:%M %Z' > "$DONE"
say "done, wall $(( $(date +%s) - T0 )) s"
