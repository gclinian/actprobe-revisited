"""E2 launcher: all trained evidence models on all 52 C fold-cells x seeds 0-2 (ev_pool2 reused from C's feat_only,
not trained). GR00T first, then the other benchmarks; existing result.json -> skipped (rl_train.py checks too).
Slots: --per-gpu processes on each of --gpus. Logs: logs/runlevel/train/<job>.log, logs/runlevel/launch.log.

Usage: python -B scripts/rl_launch.py --gpus 1 --per-gpu 4
GPU 0 is broken (DECISIONS.md 2026-11-19): only --gpus 1 is accepted; children get CUDA_VISIBLE_DEVICES=1 and
--device cuda:0 (= physical GPU 1). [exp-G0J guard]
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402
import rl_common as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--gpus", default="1")
ap.add_argument("--per-gpu", type=int, default=4)
ap.add_argument("--benchmarks", default="groot_robocasa,openvla_libero,pi05_robocasa,pi0_libero,pi05_robocasa_multistage")
ap.add_argument("--models", default=",".join(m for m in R.EV_MODELS if m not in R.REUSE_FROM_C))
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19) [exp-G0J guard]: every child gets
# CUDA_VISIBLE_DEVICES=1 (physical GPU 1, device string cuda:0 inside the child); nothing may target GPU 0.
import os  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)
if a.gpus != "1":
    sys.exit(f"[gpu1 guard] REFUSED --gpus {a.gpus}: only 1")
PY = str(R.RUN / "env/bin/python")
LOGD = R.LOGS / "train"
LOGD.mkdir(parents=True, exist_ok=True)
LOG = (R.LOGS / "launch.log").open("a")


def log(m):
    s = f"{time.strftime('%H:%M:%S')} {m}"
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


jobs = []
for b in a.benchmarks.split(","):
    for seed in R.SEEDS:                      # seed-major so that a partial pool already has complete seeds
        for fold in C.fold_names(b):
            for m in a.models.split(","):
                if not (R.run_dir(b, fold, m, seed) / "result.json").exists():
                    jobs.append((b, fold, m, seed))
log(f"START {len(jobs)} jobs, gpus {a.gpus} x {a.per_gpu}")
if a.dry:
    for j in jobs[:20]:
        print(j)
    sys.exit(0)
slots = [g for g in a.gpus.split(",") for _ in range(a.per_gpu)]
running = {}   # slot index -> (Popen, job, t0, logfile)
n_ok = n_fail = 0
t_start = time.time()
while jobs or running:
    for si in range(len(slots)):
        if si not in running and jobs:
            b, fold, m, seed = jobs.pop(0)
            name = f"{b}__{fold}__{m}__seed{seed}"
            lf = (LOGD / f"{name}.log").open("w")
            p = subprocess.Popen([PY, "-B", str(R.RUN / "scripts/rl_train.py"), "--benchmark", b, "--fold", fold,
                                  "--model", m, "--seed", str(seed), "--device", "cuda:0"],   # = physical GPU slots[si] = 1
                                 stdout=lf, stderr=subprocess.STDOUT, cwd=str(R.RUN))
            running[si] = (p, name, time.time(), lf)
    time.sleep(5)
    for si in list(running):
        p, name, t0, lf = running[si]
        if p.poll() is not None:
            lf.close()
            last = [l for l in (LOGD / f"{name}.log").read_text().splitlines() if l.strip() and "Warn" not in l]
            ok = p.returncode == 0
            n_ok += ok
            n_fail += not ok
            log(f"{'DONE' if ok else 'FAIL'} cuda:{slots[si]} {name} rc={p.returncode} {time.time()-t0:.0f}s :: "
                f"{last[-1] if last else ''}")
            del running[si]
log(f"ALL_DONE ok={n_ok} fail={n_fail} wall={time.time()-t_start:.0f}s")
