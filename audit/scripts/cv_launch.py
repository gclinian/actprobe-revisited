"""C2 job pool: one process per (benchmark, fold, variant, seed), all on GPU.
Each GPU gets --per-gpu slots; GR00T (slow) jobs are capped at --heavy-per-gpu slots per GPU while small jobs are
waiting, so the small benchmarks run alongside; when the small queue is empty GR00T may use every slot.
Existing result.json / .lock are skipped. Log: logs/audit_CV/launch.log; per job logs/audit_CV/train/*.log
Usage: python -B scripts/cv_launch.py --gpus cuda:0 --per-gpu 4 --heavy-per-gpu 4
GPU 0 is broken (DECISIONS.md 2026-11-19): children run with CUDA_VISIBLE_DEVICES=1, so the only allowed --gpus
value is cuda:0 (= physical GPU 1). [exp-G0J guard]
"""
import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--gpus", nargs="+", default=["cuda:0"])
ap.add_argument("--per-gpu", type=int, default=4)
ap.add_argument("--heavy-per-gpu", type=int, default=4)
ap.add_argument("--only", nargs="*")
ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2])
ap.add_argument("--variants", nargs="*", default=["full", "feat_lang", "feat_only", "lang_only"])
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19) [exp-G0J guard]: every child gets
# CUDA_VISIBLE_DEVICES=1 (physical GPU 1, device string cuda:0 inside the child); nothing may target GPU 0.
import os  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)
if a.gpus != ["cuda:0"]:
    sys.exit(f"[gpu1 guard] REFUSED --gpus {a.gpus}: only cuda:0 (= physical GPU 1 under CUDA_VISIBLE_DEVICES=1)")
LOG = C.RUN / "logs/audit_CV/train"
LOG.mkdir(parents=True, exist_ok=True)
OUT = C.CV / "runs"


def log(msg):
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


heavy, small = [], []
for b in ["groot_robocasa", "openvla_libero", "pi05_robocasa", "pi0_libero", "pi05_robocasa_multistage"]:
    if a.only and b not in a.only:
        continue
    for s in a.seeds:                       # seed-major: all folds of seed 0 first
        for f in C.fold_names(b):
            for v in a.variants:
                d = OUT / b / f / v / f"seed{s}"
                if (d / "result.json").exists() or (d / ".lock").exists():
                    continue
                (heavy if b == "groot_robocasa" else small).append((b, f, v, s))
running = {g: [] for g in a.gpus}
log(f"START heavy={len(heavy)} small={len(small)} gpus={a.gpus} per_gpu={a.per_gpu} heavy_per_gpu={a.heavy_per_gpu}")
n_fail, n_done, t0 = 0, 0, time.time()
fails = []
while heavy or small or any(running.values()):
    for g in a.gpus:
        still = []
        for p, job, st, fh in running[g]:
            if p.poll() is None:
                still.append((p, job, st, fh))
                continue
            fh.close()
            lines = Path(fh.name).read_text().strip().splitlines()
            n_done += 1
            if p.returncode != 0:
                n_fail += 1
                fails.append(job)
            log(f"DONE {g} {job[0]} {job[1]} {job[2]} seed{job[3]} rc={p.returncode} {time.time()-st:.0f}s :: "
                f"{lines[-1] if lines else ''}")
        running[g] = still
    for g in a.gpus:
        while len(running[g]) < a.per_gpu and (heavy or small):
            n_heavy = sum(j[0] == "groot_robocasa" for _, j, _, _ in running[g])
            if heavy and (n_heavy < a.heavy_per_gpu or not small):
                job = heavy.pop(0)
            elif small:
                job = small.pop(0)
            else:
                break
            b, f, v, s = job
            cmd = [sys.executable, "-B", str(C.RUN / "scripts/cv_train.py"), "--benchmark", b, "--fold", f,
                   "--variant", v, "--seed", str(s), "--device", g]
            fh = open(LOG / f"{b}__{f}__{v}__seed{s}.log", "w")
            p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=C.RUN)
            running[g].append((p, job, time.time(), fh))
    time.sleep(3)
log(f"ALL_FINISHED done={n_done} failures={n_fail} wall={time.time()-t0:.0f}s fails={fails}")
