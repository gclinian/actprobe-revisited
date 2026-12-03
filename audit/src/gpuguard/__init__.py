"""GPU guard. One GPU (index 0) of the server was faulty hardware (researcher's decision of 2026-11-19, DECISIONS.md):
it must never be used again - not for CUDA, not for EGL rendering, not for a smoke test.

    from gpuguard import assert_gpu1
    assert_gpu1()                 # CUDA job that also renders (rollouts)
    assert_gpu1(render=False)     # CUDA job without rendering (trainings)
    assert_gpu1(cuda=False)       # CPU job that renders with EGL

Rules enforced (process exits with code 97 otherwise):
  * CUDA_VISIBLE_DEVICES must be set, and be "1" (or the UUID of GPU 1) for a CUDA job, or "" for a CPU job.
    Unset is refused: then every GPU is visible and cuda / cuda:0 is the broken card.
  * a job that renders must have MUJOCO_EGL_DEVICE_ID=1 (unset means EGL device 0).
  * if torch has CUDA initialised, the visible device must have the UUID of GPU 1.
"""
import os
import subprocess
import sys

GPU0_UUID = "GPU-00000000-0000-0000-0000-000000000000"   # broken
GPU1_UUID = "GPU-11111111-1111-1111-1111-111111111111"


def _die(msg):
    sys.stderr.write(f"[gpuguard] REFUSED: {msg} (GPU 0 is broken and must not be used; see DECISIONS.md)\n")
    sys.stderr.flush()
    os._exit(97)


def assert_gpu1(cuda=True, render=True):
    cvd = os.environ.get("CUDA_VISIBLE_DEVICES")
    if cvd is None:
        _die("CUDA_VISIBLE_DEVICES is not set")
    if cuda:
        if cvd not in ("1", GPU1_UUID):
            _die(f"CUDA_VISIBLE_DEVICES={cvd!r}, must be '1'")
    elif cvd not in ("", "1", GPU1_UUID):
        _die(f"CUDA_VISIBLE_DEVICES={cvd!r}, must be '' or '1'")
    if render and os.environ.get("MUJOCO_EGL_DEVICE_ID") != "1":
        _die(f"MUJOCO_EGL_DEVICE_ID={os.environ.get('MUJOCO_EGL_DEVICE_ID')!r}, must be '1'")
    if cuda:
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"], capture_output=True,
                                 text=True, timeout=30).stdout
            idx = {l.split(",")[0].strip(): l.split(",")[1].strip() for l in out.strip().splitlines() if "," in l}
            if idx.get("1") != GPU1_UUID or idx.get("0") != GPU0_UUID:
                _die(f"GPU numbering changed: nvidia-smi says {idx}")
        except Exception as e:  # nvidia-smi missing: refuse rather than guess
            _die(f"could not verify GPU numbering ({e})")
    return True

