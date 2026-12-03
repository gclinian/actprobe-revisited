#!/usr/bin/env bash
# [exp-an] Final analysis of Cosmos3-Edge arm A (data/c3_campA_nas16_mon8), incl. P17 (arm B's trained detectors
# applied unchanged to arm A's monitoring stream). CPU only. Log: logs/an_finish_c3A.log.
#
# Usage:  bash scripts/wm_an_finish_c3A.sh            run now (stops with a message if arm A is not complete)
#         bash scripts/wm_an_finish_c3A.sh --wait     wait until tmux session wm-c3-next has ended, then check and run
#                                                     (never runs when the chain stopped before arm A was complete)
#         bash scripts/wm_an_finish_c3A.sh --force    rerun although data/an/locks/finish_c3A.done exists
# Steps (under the heavy-analysis lock, shared with wm_an_campaign.sh, which inherits it):
#   0. check: plan = 500 keys, every plan key recorded, no key whose last record is an error (else STOP, nothing run)
#   1. bash scripts/wm_an_campaign.sh data/c3_campA_nas16_mon8 c3A   (features rebuilt for all keys; completeness;
#      signals; Table 6; transfer into arm A from pi0_bundled, pi0_released, smolvla_lw AND c3B_env7 (P17); in-domain
#      training only with >= 30 failures; failure cases incl. c3B as source + success_alarms.csv; summaries; final)
#   2. check that the P17 outputs exist
#   3. scripts/wm_an_paired.py c3A c3B
#   4. scripts/wm_an_tce_motion.py pi0_released smolvla_lw smS_env7 lwL_env7 c3A_env7 c3B_env7 pi05_full
#   5. scripts/wm_an_stream_compare.py c3A c3B   -> results/an/c3A/vs_c3B_stream.{md,csv}
#   6. scripts/wm_an_final.py (final cross-set re-render)
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
LOG=$WM_LOGS/an_finish_c3A.log
exec > >(tee -a "$LOG") 2>&1
PY="$WM_RUN/env_ap/bin/python -W ignore"
DIR=data/c3_campA_nas16_mon8
LOCKS=$WM_RUN/data/an/locks
DONE=$LOCKS/finish_c3A.done
mkdir -p "$LOCKS"
say() { echo "=== [$(date '+%Y-%m-%d %H:%M %Z')] $*"; }
fail() { say "STOPPED: $*"; exit 1; }
MODE=${1:-run}

exec 8>"$LOCKS/finish_c3A.lock"
flock -n 8 || { say "another wm_an_finish_c3A.sh is running; exiting"; exit 1; }
if [ -e "$DONE" ] && [ "$MODE" != "--force" ]; then
  say "already done ($(cat "$DONE")); use --force to rerun"; exit 0
fi

if [ "$MODE" = "--wait" ]; then
  say "waiting for tmux session wm-c3-next to end (poll 60 s)"
  while tmux has-session -t wm-c3-next 2>/dev/null; do sleep 60; done
  say "wm-c3-next has ended"
fi

say "0/6 check: arm A complete?"
$PY - "$WM_RUN/$DIR" <<'EOF' || fail "arm A is not complete (see the line above); nothing was run"
import json, sys
sys.path.insert(0, ".")
from pathlib import Path
from wm_an import sources
root = Path(sys.argv[1])
plan = [json.loads(l)["key"] for l in open(root / "plan.jsonl") if l.strip()]
recs, n_err, n_bad = sources.harness_records(root)
keys = {r["key"] for r in recs}
missing = set(plan) - keys
print(f"plan keys {len(plan)} (unique {len(set(plan))}); recorded {len(keys)}; missing {len(missing)}; keys whose last "
      f"record is an error {n_err}; not in plan {len(keys - set(plan))}; unparsable lines {n_bad}")
ok = len(plan) == 500 and len(set(plan)) == 500 and not missing and n_err == 0 and not (keys - set(plan))
sys.exit(0 if ok else 1)
EOF

exec 9>"$LOCKS/heavy.lock"
say "waiting for the heavy-analysis lock (data/an/locks/heavy.lock)"
flock 9
export WM_AN_LOCK_HEAVY=held
T0=$(date +%s)

say "1/6 campaign analysis of arm A (incl. P17 transfer c3B_env7 -> c3A_env7)"
bash scripts/wm_an_campaign.sh "$DIR" c3A || fail "wm_an_campaign.sh (see $WM_LOGS/an_campaign_c3A.log)"

say "2/6 P17 outputs present?"
for f in results/an/transfer/c3B_env7__c3A_env7.csv "$WM_RUN/data/an/transfer/c3B_env7__c3A_env7_episodes.csv.gz" \
         results/an/c3A/success_alarms.csv results/an/c3A/failure_cases.csv; do
  [ -s "$f" ] || fail "missing P17 output $f"
done
grep -q "c3B_env7" results/an/c3A/success_alarms.csv || fail "success_alarms.csv has no c3B_env7 rows"
echo "  ok"

say "3/6 paired comparison arm A vs arm B"
$PY scripts/wm_an_paired.py c3A c3B > "$WM_LOGS/an_paired_c3A_c3B.log" 2>&1 || fail "wm_an_paired.py (see log)"
echo "  results/an/paired/c3A__c3B.{md,csv}"

say "4/6 TCE vs motion (all sets; the script overwrites results/an/tce_motion.csv)"
$PY scripts/wm_an_tce_motion.py pi0_released smolvla_lw smS_env7 lwL_env7 c3A_env7 c3B_env7 pi05_full \
  > "$WM_LOGS/an_tce_motion.log" 2>&1 || fail "wm_an_tce_motion.py (see log)"

say "5/6 feature statistics arm A vs arm B (successes)"
$PY scripts/wm_an_stream_compare.py c3A c3B > "$WM_LOGS/an_stream_compare.log" 2>&1 || fail "wm_an_stream_compare.py (see log)"
echo "  results/an/c3A/vs_c3B_stream.{md,csv}"

say "6/6 final cross-set re-render"
$PY scripts/wm_an_final.py || fail "wm_an_final.py"

date '+%Y-%m-%d %H:%M %Z' > "$DONE"
say "done, wall $(( $(date +%s) - T0 )) s"
