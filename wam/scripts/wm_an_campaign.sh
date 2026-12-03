#!/usr/bin/env bash
# [exp-an] Analyse one harness campaign directory end to end (idempotent; works on a PARTIAL campaign, read-only on
# the campaign directory).
# Usage: bash scripts/wm_an_campaign.sh <campaign_dir> <tag>     e.g.  data/c3_campA_nas16_mon8 c3A
# Steps: features (env7 PRIMARY, raw10, env6) -> completeness -> policy summary -> signals (3 spaces) -> transfer INTO
# the campaign (pi0_bundled, pi0_released, smolvla_lw -> <tag>_env7; smolvla_lw_env6 -> <tag>_env6; both
# normalisations; references cross-fitted on the campaign) -> in-domain ActProbe (protocol B, + A for a complete
# 50-per-task cohort) ONLY IF >= 30 failures (pre-registered) -> results/an/<tag>/summary.md -> cross-policy
# results/an/summary.md. CPU only, <= 8 workers. Log: $WM_LOGS/an_campaign_<tag>.log (tee).
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
cd "$WM_REPO"
DIR=$1; TAG=$2
PY="$WM_RUN/env_ap/bin/python -W ignore"
W=${AN_WORKERS:-8}   # <= 8 (machine shared with the rollouts)
mkdir -p "$WM_RUN/data/an/locks"
if [ "${WM_AN_LOCK_HEAVY:-}" = "held" ]; then   # re-entrant: a caller (scripts/wm_an_finish_c3A.sh) already holds it
  echo "=== [$(date '+%Y-%m-%d %H:%M %Z')] heavy-analysis lock held by the caller"
else
  exec 9>"$WM_RUN/data/an/locks/heavy.lock"     # one heavy (8-worker) analysis at a time: campaigns and the pi0.5 chain
  echo "=== [$(date '+%Y-%m-%d %H:%M %Z')] waiting for the heavy-analysis lock (data/an/locks/heavy.lock)"
  flock 9
  export WM_AN_LOCK_HEAVY=held
fi
t0=$(date +%s)
step() { echo "=== [$(date '+%Y-%m-%d %H:%M %Z')] $*"; }
fail() { echo "ERROR in step: $*"; exit 1; }

step "1/8 features (env7 primary, raw10, env6) from $DIR"
$PY scripts/wm_an_features.py --src "$DIR" --tag "$TAG" --space all --workers $W > "$WM_LOGS/an_features_$TAG.log" 2>&1 \
  || fail "features (see $WM_LOGS/an_features_$TAG.log)"
grep -E "^verify|WARNING|NOTE" "$WM_LOGS/an_features_$TAG.log" | cut -c1-220 | sed "s/^/  /"

OV=$($PY -c "import json; m=json.load(open('$WM_RUN/data/an/features/${TAG}_env7/meta.json')); print(int(m['overlap'] > 8))")
if [ "$OV" = "1" ]; then
  echo "  overlap > 8: building the overlap-restricted sensitivity set ${TAG}_ov8 (TCE on overlap positions 0-7, ACM on the first 8 steps)"
  $PY scripts/wm_an_features.py --src "$DIR" --tag "$TAG" --variant ov8 --workers $W >> "$WM_LOGS/an_features_$TAG.log" 2>&1 \
    || fail "features ov8"
fi

step "2/8 completeness"
$PY scripts/wm_an_report.py "$TAG" --stage completeness || fail completeness

step "3/8 policy summary"
$PY scripts/wm_an_report.py "$TAG" --stage policy || fail policy

step "4/8 signal analysis"
for sp in env7 raw10 env6 ov8; do
  [ "$sp" = "ov8" ] && [ "$OV" != "1" ] && continue
  if grep -q "NOTE: ${TAG}_$sp skipped" "$WM_LOGS/an_features_$TAG.log"; then
    echo "  [$sp] skipped (space does not apply)"; continue
  fi
  $PY scripts/wm_an_signals.py "${TAG}_$sp" --allow-incomplete > "$WM_LOGS/an_signals_${TAG}_$sp.log" 2>&1 \
    || fail "signals $sp (see $WM_LOGS/an_signals_${TAG}_$sp.log)"
  grep -E "undefined|outcome class|n/a \(" "$WM_LOGS/an_signals_${TAG}_$sp.log" | sed "s/^/  [$sp] /"
done

$PY scripts/wm_an_disagreement.py "$TAG" > "$WM_LOGS/an_disagreement_$TAG.log" 2>&1 || fail "disagreement (see log)"
echo "  chunk disagreement -> results/an/$TAG/disagreement.csv"

step "5/8 transfer into the campaign"
SRCS="pi0_bundled pi0_released smolvla_lw"
if [[ "${TAG#fmtcheck_}" =~ ^(c3A|c3As1|c3A2)$ ]]; then     # (fmtcheck_ = synthetic format tests)
  # P17 / P19: arm B's protocol-B seen-fold models applied unchanged to the official setting's monitoring stream (arm A
  # seed 0, seed 1, both seeds; arm B is never a source for itself or for c3B2 / c3Bs1). Requires c3B's in-domain
  # predictions to be current.
  STATE=$($PY -c "import sys; sys.path.insert(0, '.'); from wm_an import common as C; print(C.indomain_state('c3B_env7'))")
  [ "$STATE" = "current" ] || fail "P17 source c3B_env7 has no current protocol-B models (state: $STATE)"
  SRCS="$SRCS c3B_env7"
fi
for src in $SRCS; do
  $PY scripts/wm_an_transfer.py $src "${TAG}_env7" --workers $W --allow-incomplete > "$WM_LOGS/an_transfer_${src}__${TAG}_env7.log" 2>&1 \
    || fail "transfer $src (see log)"
  grep -E "^${src} -> .*n/a|^wall" "$WM_LOGS/an_transfer_${src}__${TAG}_env7.log" | sed "s/^/  [$src -> env7] /"
done
if [ -f "$WM_REPO/results/an/smolvla_lw_env6/metrics.csv" ] && grep -q ",B," "$WM_REPO/results/an/smolvla_lw_env6/metrics.csv"; then
  $PY scripts/wm_an_transfer.py smolvla_lw_env6 "${TAG}_env6" --workers $W --allow-incomplete > "$WM_LOGS/an_transfer_smolvla_lw_env6__${TAG}_env6.log" 2>&1 \
    || fail "transfer smolvla_lw_env6"
  grep -E "^smolvla_lw_env6 -> .*n/a|^wall" "$WM_LOGS/an_transfer_smolvla_lw_env6__${TAG}_env6.log" | sed "s/^/  [smolvla_lw_env6 -> env6] /"
else
  echo "  smolvla_lw_env6 protocol-B models not available yet: env6 -> env6 transfer skipped"
fi

step "6/8 in-domain training (pre-registered: only with >= 30 failures)"
PROTS=$($PY scripts/wm_an_report.py "$TAG" --stage indomain-check) || fail indomain-check
if [ "$PROTS" = "skip" ]; then
  echo "  in-domain training skipped (see results/an/${TAG}_env7/indomain_status.json)"
else
  for p in $PROTS; do
    $PY scripts/wm_an_run.py "${TAG}_env7" --protocol $p --workers $W --allow-incomplete --rebuild-on-change \
      > "$WM_LOGS/an_run_${TAG}_env7_$p.log" 2>&1 || fail "in-domain protocol $p (see log)"
    tail -1 "$WM_LOGS/an_run_${TAG}_env7_$p.log" | sed "s/^/  [protocol $p] /"
  done
fi

step "7/8 failure cases"
$PY scripts/wm_an_report.py "$TAG" --stage failure-cases > "$WM_LOGS/an_failcases_$TAG.log" 2>&1 || fail "failure cases (see log)"
head -3 "$WM_LOGS/an_failcases_$TAG.log" | tail -1 | cut -c1-160 | sed "s/^/  /"

step "7b/8 window check (official vs label-free early window; only with in-domain predictions)"
if [ -d "$WM_RUN/data/an/pred/${TAG}_env7/B" ] || [ -d "$WM_RUN/data/an/pred/${TAG}_env7/A" ]; then
  $PY scripts/wm_an_window_check.py "${TAG}_env7" > "$WM_LOGS/an_window_check_$TAG.log" 2>&1 || fail "window check (see log)"
  echo "  results/an/${TAG}_env7/window_check.md"
else
  echo "  no in-domain predictions: window check skipped"
fi

NSEEDS=$($PY -c "import sys; sys.path.insert(0, '.'); from wm_an import common as C; print(len(C.seeds_of('${TAG}_env7')))")
if [ "$NSEEDS" -gt 1 ] && [ -d "$WM_RUN/data/an/pred/${TAG}_env7/B" ]; then
  step "7b'/8 per-noise-seed evaluation of the out-of-fold predictions ($NSEEDS seeds)"
  $PY scripts/wm_an_per_seed.py "${TAG}_env7" > "$WM_LOGS/an_per_seed_$TAG.log" 2>&1 || fail "per-seed (see log)"
  echo "  results/an/${TAG}_env7/per_seed.md"
fi

step "7c/8 per-campaign summary (earliness tables included when trained)"
$PY scripts/wm_an_report.py "$TAG" --stage summary || fail summary

step "8/8 cross-policy outputs: ONE renderer for all sets (independent of which arm ran last)"
if [ "${AN_SKIP_FINAL:-0}" = "1" ]; then
  echo "  AN_SKIP_FINAL=1: cross-set rendering skipped (format tests only)"
else
  $PY scripts/wm_an_final.py || fail "final rendering"
fi
echo "=== done $(date '+%Y-%m-%d %H:%M %Z'), wall $(( $(date +%s)-t0 )) s"
