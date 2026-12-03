#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0F] J9: GPU-1 repeat of the pi0 row-noise tests of [exp-P0] (2026-11-18 12:22-12:28, device not recorded ->
# counted as GPU 0): scripts/pi0_row_noise_test.py unchanged, default flags, then PI0_DET=1; ONE process at a time, on
# GPU 1 behind the guard. Validation dir for the "logged call 0" line: data/pi0_nominal/_validate_gpu1 (GPU-1 re-run of
# _validate). Outputs: logs/gpu0_rerun/pi0_rowtest_gpu1/ (originals in logs/pi0_val/ are never written).
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
source $RUN_DIR/env_rollout.sh >/dev/null
cd $RUN_DIR
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
source $RUN_DIR/scripts/gpu1_guard.sh || exit 97
python -m gpuguard || exit 97
OUT=$RUN_DIR/logs/gpu0_rerun/pi0_rowtest_gpu1
[ -e $OUT ] && { echo "$OUT exists"; exit 1; }
mkdir -p $OUT
nvidia-smi --query-gpu=index,memory.used,temperature.gpu --format=csv > $OUT/nvidia_smi_before.txt
for tag in default det1; do
  echo "[$(date '+%F %T')] start rowtest_$tag (GPU 1)"
  if [ $tag = det1 ]; then export PI0_DET=1; else unset PI0_DET; fi
  nice -n 5 timeout 900 python -B scripts/pi0_row_noise_test.py data/pi0_nominal/_validate_gpu1 $OUT/rowtest_${tag}_gpu1.npz > $OUT/rowtest_${tag}_gpu1.log 2>&1
  echo "[$(date '+%F %T')] end rowtest_$tag rc=$?"
done
nvidia-smi --query-gpu=index,memory.used,temperature.gpu --format=csv > $OUT/nvidia_smi_after.txt
