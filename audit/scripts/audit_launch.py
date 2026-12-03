"""Job pool for the audit trainings: one process per (benchmark, cell, variant).
GPU queue (groot_robocasa, openvla_libero) -> physical GPU 1 (CUDA_VISIBLE_DEVICES=1, device cuda:0; GPU 0 is
broken, DECISIONS.md 2026-11-19), CPU queue (others, CUDA_VISIBLE_DEVICES=""). Existing result.json are skipped.
Usage: python -B scripts/audit_launch.py --gpu-workers 6 --cpu-workers 4
Log: logs/audit_P/launch.log ; per-job logs/audit_P/train/<benchmark>__<cell>__<variant>.log
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
CONFIG = json.loads((RUN / "third_party/actprobe/configs/table1.json").read_text())
VARIANTS = ["full", "no_lang", "feat_only", "feat_lang", "lang_time", "lang_only", "time_only"]
GPU_BENCH = {"groot_robocasa": "cuda:0", "openvla_libero": "cuda:0"}   # cuda:0 under CUDA_VISIBLE_DEVICES=1 = GPU 1

ap = argparse.ArgumentParser()
ap.add_argument("--gpu-workers", type=int, default=6)
ap.add_argument("--cpu-workers", type=int, default=4)
ap.add_argument("--only", nargs="*", help="restrict to these benchmarks")
ap.add_argument("--gpu-device", default=None, help="override GPU device for this pool")
ap.add_argument("--reverse", action="store_true", help="take jobs from the end of the queue")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19) [exp-G0J guard]: every child gets
# CUDA_VISIBLE_DEVICES=1 (physical GPU 1, device string cuda:0 inside the child); nothing may target GPU 0.
import os  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)
if a.gpu_device not in (None, "cuda", "cuda:0"):
    sys.exit(f"[gpu1 guard] REFUSED --gpu-device {a.gpu_device}: only cuda:0 (= physical GPU 1)")
if a.gpu_device:
    GPU_BENCH = {k: a.gpu_device for k in GPU_BENCH}
LOG = RUN / "logs/audit_P/train"
LOG.mkdir(parents=True, exist_ok=True)
OUT = RUN / "results/audit_P"


def log(msg):
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


queues = {"gpu": [], "cpu": []}
order = ["groot_robocasa", "openvla_libero", "pi05_robocasa", "pi0_libero", "pi05_robocasa_multistage"]
for b in order:
    if a.only and b not in a.only:
        continue
    for r in CONFIG["benchmarks"][b]["runs"]:
        cell = f"{r['split']}_{r['id']}"
        for v in VARIANTS:
            if (OUT / b / cell / v / "result.json").exists() or (OUT / b / cell / v / ".lock").exists():
                continue
            queues["gpu" if b in GPU_BENCH else "cpu"].append((b, cell, v))
limits = {"gpu": a.gpu_workers, "cpu": a.cpu_workers}
running = {"gpu": [], "cpu": []}
log(f"START gpu_jobs={len(queues['gpu'])} cpu_jobs={len(queues['cpu'])} limits={limits}")
n_fail = 0
t0 = time.time()
while any(queues.values()) or any(running.values()):
    for q in queues:
        still = []
        for p, job, st, fh in running[q]:
            if p.poll() is None:
                still.append((p, job, st, fh))
                continue
            fh.close()
            tail = Path(fh.name).read_text().strip().splitlines()
            last = tail[-1] if tail else ""
            if p.returncode != 0:
                n_fail += 1
            log(f"DONE {q} {' '.join(job)} rc={p.returncode} {time.time()-st:.0f}s :: {last}")
        running[q] = still
        while queues[q] and len(running[q]) < limits[q]:
            b, cell, v = job = queues[q].pop(-1 if a.reverse else 0)
            cmd = [sys.executable, "-B", str(RUN / "scripts/audit_train.py"), "--benchmark", b, "--cells", cell,
                   "--variants", v, "--device", GPU_BENCH.get(b, "cpu")]
            env = dict(os.environ, CUDA_VISIBLE_DEVICES="1")   # [exp-G0J guard] GPU queue: physical GPU 1 only
            if q == "cpu":
                env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
            lp = LOG / ("__".join(job) + (f".{a.gpu_device.replace(':', '')}" if a.gpu_device else "") + ".log")
            fh = open(lp, "w")
            p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=RUN, env=env)
            running[q].append((p, job, time.time(), fh))
    time.sleep(5)
log(f"ALL_FINISHED failures={n_fail} wall={time.time()-t0:.0f}s")
