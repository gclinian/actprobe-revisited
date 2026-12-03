#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Throughput measurement for audit trainings: CPU 1/4/8 parallel jobs, GPU (physical GPU 1) 1/4/8 parallel jobs,
# plus a GPU run-to-run determinism repeat of the sanity cell. Outputs results/audit_P/_timing/, log logs/audit_P/timing.log
source ${ACTPROBE_AUDIT_ROOT}/env.sh
cd "$RUN_DIR"
# [exp-G0J guard] GPU 0 is broken (DECISIONS.md 2026-11-19): GPU runs on physical GPU 1 only (CUDA_VISIBLE_DEVICES=1,
# device cuda:0 inside the process; was: --device cuda:1 with all GPUs visible).
export CUDA_VISIBLE_DEVICES=1 GPU1_GUARD_RENDER=0
source scripts/gpu1_guard.sh
T=results/audit_P/_timing
summ() {  # dir label
  python -B - "$1" "$2" <<'EOF'
import json,sys,glob
d,lab=sys.argv[1],sys.argv[2]
r=[json.load(open(p)) for p in glob.glob(d+'/**/result.json',recursive=True)]
spe=[x['train_seconds']/x['epochs_run'] for x in r]
print(f"{lab}: n={len(r)} s/epoch mean={sum(spe)/len(spe):.2f} min={min(spe):.2f} max={max(spe):.2f}",flush=True)
EOF
}
for n in 1 4 8; do
  for k in $(seq 1 $n); do
    CUDA_VISIBLE_DEVICES="" python -B scripts/audit_train.py --benchmark pi05_robocasa --cells allseen_run_1 --variants full \
      --epochs 20 --out $T/cpu_n$n/job$k > logs/audit_P/timing_cpu_n${n}_$k.log 2>&1 &
  done; wait
  echo "load: $(cut -d' ' -f1-3 /proc/loadavg)"; summ $T/cpu_n$n "CPU pi05_robocasa x$n parallel"
done
for n in 1 4 8; do
  for k in $(seq 1 $n); do
    python -B scripts/audit_train.py --benchmark groot_robocasa --cells allseen_run_1 --variants full --device cuda:0 \
      --epochs 20 --out $T/gpu_groot_n$n/job$k > logs/audit_P/timing_gpu_groot_n${n}_$k.log 2>&1 &
  done; wait
  summ $T/gpu_groot_n$n "GPU1 groot_robocasa x$n parallel"
done
for n in 1 4; do
  for k in $(seq 1 $n); do
    python -B scripts/audit_train.py --benchmark openvla_libero --cells allseen_run_1 --variants full --device cuda:0 \
      --epochs 20 --out $T/gpu_openvla_n$n/job$k > logs/audit_P/timing_gpu_openvla_n${n}_$k.log 2>&1 &
  done; wait
  summ $T/gpu_openvla_n$n "GPU1 openvla_libero x$n parallel"
done
python -B scripts/audit_train.py --benchmark pi0_libero --cells allseen_run_1 --variants full --device cuda:0 \
  --out $T/gpu_repeat > logs/audit_P/timing_gpu_repeat.log 2>&1
cat logs/audit_P/timing_gpu_repeat.log
echo TIMING_DONE
