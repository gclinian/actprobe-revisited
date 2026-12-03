#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Retrain ActProbe for the 9 Table-1 settings.
#   cpu  : official = repo run_table1.sh --mode train (seed 0 hard-coded in _table1_core.train);
#          seedS    = scripts/train_seeded.py (identical worker, only the RNG seed patched).
#   gpu  : gpu_seedS = scripts/train_seeded.py --device cuda (same recipe, tensors on GPU; not bitwise = CPU).
# Usage: bash scripts/launch_table1_train.sh {cpu|gpu} <parallelism>
# [exp-G0J guard] GPU 0 is broken (DECISIONS.md 2026-11-19): gpu jobs run on physical GPU 1 only (was (seed+len(b))%2).
source ${ACTPROBE_AUDIT_ROOT}/env.sh
cd "$RUN_DIR"
mode=$1; P=$2
jobs=()
add() { [[ -f results/table1_train_$1/$2_$3/$2/results.json ]] || jobs+=("$1 $2 $3"); }
if [[ $mode == cpu ]]; then
  for b in pi0_libero pi05_robocasa pi05_robocasa_multistage openvla_libero groot_robocasa; do for s in allseen unseen; do
    [[ $b == pi05_robocasa_multistage && $s == unseen ]] && continue; add official $b $s; done; done
  for t in seed1 seed2; do for b in pi0_libero pi05_robocasa pi05_robocasa_multistage; do for s in allseen unseen; do
    [[ $b == pi05_robocasa_multistage && $s == unseen ]] && continue; add $t $b $s; done; done; done
  for t in seed1 seed2; do for b in openvla_libero groot_robocasa; do for s in allseen unseen; do add $t $b $s; done; done; done
elif [[ $mode == cpu2 ]]; then
  # pi0 / pi0.5 on CPU (repo-exact); GR00T/OpenVLA seed 0 on CPU split per run (wrapper seed 0 == official, verified)
  for b in pi0_libero; do for s in allseen unseen; do add official $b $s; done; done
  for t in seed1 seed2; do for b in pi0_libero pi05_robocasa; do for s in allseen unseen; do add $t $b $s; done; done; done
  for b in groot_robocasa openvla_libero; do for s in allseen unseen; do for r in run_1 run_2 run_3; do
    [[ -f results/table1_train_cpuseed0/${b}_${s}_${r}/$b/results.json ]] || jobs+=("cpuseed0 $b $s $r"); done; done; done
else
  for t in gpu_seed0 gpu_seed1 gpu_seed2; do for b in groot_robocasa openvla_libero pi0_libero pi05_robocasa pi05_robocasa_multistage; do for s in allseen unseen; do
    [[ $b == pi05_robocasa_multistage && $s == unseen ]] && continue; add $t $b $s; done; done; done
fi
run_one() {
  set -- $1
  tag=$1; b=$2; s=$3; r=${4:-}; name=${tag}_${b}_${s}${r:+_$r}; log=logs/train/$name.log; out=$RUN_DIR/results/table1_train_${tag}/${b}_${s}${r:+_$r}
  rm -rf "$out"; start=$(date +%s)
  if [[ $tag == official ]]; then
    CUDA_VISIBLE_DEVICES="" ACTPROBE_PYTHON=$RUN_DIR/env/bin/python bash third_party/actprobe/scripts/run_table1.sh --mode train \
      --benchmarks $b --splits $s --output $out > $log 2>&1
  elif [[ $tag == gpu_seed* ]]; then
    seed=${tag#gpu_seed}; gpu=1
    ( export CUDA_VISIBLE_DEVICES=$gpu GPU1_GUARD_RENDER=0; source scripts/gpu1_guard.sh ) || { echo "$name REFUSED by gpu1_guard"; return 97; }
    CUDA_VISIBLE_DEVICES=$gpu python -B scripts/train_seeded.py --device cuda --seed $seed --benchmark $b --split $s --output $out > $log 2>&1
  elif [[ $tag == cpuseed0 ]]; then
    CUDA_VISIBLE_DEVICES="" python -B scripts/train_seeded.py --seed 0 --run $r --benchmark $b --split $s --output $out > $log 2>&1
  else
    CUDA_VISIBLE_DEVICES="" python -B scripts/train_seeded.py --seed ${tag#seed} --benchmark $b --split $s --output $out > $log 2>&1
  fi
  rc=$?
  echo "$(date '+%H:%M:%S') DONE $name rc=$rc $(( $(date +%s)-start ))s :: $(grep -E ': [0-9]+\.[0-9]+$' $log | tr '\n' ' ')"
}
export -f run_one
echo "$(date '+%H:%M:%S') START mode=$mode P=$P ${#jobs[@]} jobs: ${jobs[*]}"
printf '%s\n' "${jobs[@]}" | xargs -P $P -I{} bash -c 'run_one "{}"'
echo "$(date '+%H:%M:%S') ALL_FINISHED"
