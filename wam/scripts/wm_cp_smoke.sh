#!/usr/bin/env bash
# [exp-cp] Smoke of Cosmos Policy on RoboCasa with the published settings (ROBOCASA.md): TurnOffMicrowave and
# PnPCounterToCab, trials 0-2, seed 195, chunk 32 / 16 executed, 5 action denoising steps, deterministic.
# Steps (each GPU step through scripts/wm_gpu_wait.sh):
#   0. model-only re-check (coverage + 12 synthetic queries)    -> data/cp_smoke/check_ckpt_and_bench_r2.json
#   1. smoke rollouts, 6 episodes                                -> data/cp_smoke/arm_official/
#   2. resume check: TurnOffMicrowave trial 2 again, fresh process -> data/cp_smoke/resume_check/ (must be bit-identical)
#   3. ActProbe features with the official extractor functions  -> data/cp_smoke/arm_official/features.jsonl
# launch: tmux new-session -d -s wm-cp-smoke "bash $WM_REPO/scripts/wm_cp_smoke.sh > $WM_RUN/logs/wm_cp_smoke.log 2>&1"
set -uo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
NEED=${WM_CP_NEED:-8500}
O=$WM_RUN/data/cp_smoke
mkdir -p $O
echo "$(date '+%F %T') step 0: model-only check"
( export HF_HUB_OFFLINE=1 NVTE_DEBUG=0 COSMOS_POLICY_VAE_PTH=$WM_RUN/weights/cosmos_policy/wan_vae/Wan2.1_VAE.pth
  D=$WM_RUN/weights/cosmos_policy; cd $WM_TP/cosmos-policy
  bash $WM_REPO/scripts/wm_gpu_wait.sh $NEED .venv/bin/python $WM_REPO/wm_cp/check_ckpt_and_bench.py \
    --ckpt $D/policy/Cosmos-Policy-RoboCasa-Predict2-2B.pt --stats $D/policy/robocasa_dataset_statistics.json \
    --t5 $D/policy/robocasa_t5_embeddings.pkl --out $O/check_ckpt_and_bench_r2.json --n_queries 12 \
  | grep -E "query_s|missing_keys|n_equal|Error|Traceback" )
echo "$(date '+%F %T') step 1: smoke rollouts"
bash $WM_REPO/scripts/wm_cp_run.sh $NEED $O/arm_official --tasks TurnOffMicrowave,PnPCounterToCab --seeds 195 --trials 0-2
echo "$(date '+%F %T') step 2: resume check"
bash $WM_REPO/scripts/wm_cp_run.sh $NEED $O/resume_check --tasks TurnOffMicrowave --seeds 195 --trials 2
python3.10 -I - $O <<'PY'
import json, sys
o = sys.argv[1]
a = {json.loads(l)["key"]: json.loads(l) for l in open(f"{o}/arm_official/episodes.jsonl")}
b = {json.loads(l)["key"]: json.loads(l) for l in open(f"{o}/resume_check/episodes.jsonl")}
for k, rb in b.items():
    ra = a.get(k, {})
    same = {f: ra.get(f) == rb.get(f) for f in ("sim_state_md5", "first_frame_md5", "chunks_md5", "actions_md5",
                                                  "success", "n_env_steps")}
    print("resume check", k, "identical" if all(same.values()) else "DIFFERS", same)
PY
echo "$(date '+%F %T') step 3: features"
$WM_TP/cosmos-policy/.venv/bin/python -I $WM_REPO/wm_cp/features.py $O/arm_official && $WM_TP/cosmos-policy/.venv/bin/python -I $WM_REPO/wm_cp/features.py $O/arm_official --space env | tail -3
echo "$(date '+%F %T') smoke done"
