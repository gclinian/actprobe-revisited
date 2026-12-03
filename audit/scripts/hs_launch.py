"""D2 launcher: run hs_train.py jobs (benchmark x fold x method, 3 seeds each) with at most --workers concurrent
processes, alternating GPUs. Order: safe_mlp, safe_lstm (all folds) first, then the TDQC variants.

Usage: python -B scripts/hs_launch.py --workers 3 [--methods ...] [--reverse]
Per-seed .lock files in hs_train.py make two launchers (one --reverse) safe.
Logs: logs/audit_HS/train/<B>_<fold>_<method>.log, logs/audit_HS/launch.log
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_common as H  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--gpus", default="1")
ap.add_argument("--reverse", action="store_true", help="process the job list from the end (second launcher)")
ap.add_argument("--methods", nargs="+", default=["safe_mlp", "safe_lstm", "safe_mlp_tdqc", "safe_lstm_tdqc"])
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19) [exp-G0J guard]: every child gets
# CUDA_VISIBLE_DEVICES=1 (physical GPU 1, device string cuda:0 inside the child); nothing may target GPU 0.
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)
if a.gpus != "1":
    sys.exit(f"[gpu1 guard] REFUSED --gpus {a.gpus}: only 1 (GPU 0 is broken)")
gpus = a.gpus.split(",")
logdir = H.RUN / "logs/audit_HS/train"
logdir.mkdir(parents=True, exist_ok=True)
jobs = [(B, f, m) for m in a.methods for B in H.BENCHMARKS for f in H.fold_names(B)]
if a.reverse:
    jobs = jobs[::-1]
running, k, n_fail = [], 0, 0
log = open(H.RUN / ("logs/audit_HS/launch_rev.log" if a.reverse else "logs/audit_HS/launch.log"), "a")


def say(msg):
    log.write(time.strftime("%H:%M:%S ") + msg + "\n")
    log.flush()


say(f"start {len(jobs)} jobs, workers={a.workers}")
t0 = time.time()
while jobs or running:
    for p, j, g in list(running):
        if p.poll() is not None:
            running.remove((p, j, g))
            n_fail += p.returncode != 0
            say(f"done rc={p.returncode} {j} gpu{g}")
    while jobs and len(running) < a.workers:
        B, f, m = jobs.pop(0)
        used = [g for _, _, g in running]
        g = min(gpus, key=lambda x: used.count(x))
        cmd = [sys.executable, "-B", str(H.RUN / "scripts/hs_train.py"), "--benchmark", B, "--fold", f,
               "--method", m, "--seeds", "0", "1", "2"]
        if m in ("safe_mlp", "safe_lstm"):
            cmd += ["--num-workers", "0"]
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=g, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1")
        lf = open(logdir / f"{B}_{f}_{m}.log", "a")
        running.append((subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, env=env), (B, f, m), g))
        say(f"launch {(B, f, m)} gpu{g}")
    time.sleep(5)
say(f"ALL DONE failures={n_fail} wall={time.time() - t0:.0f}s")
