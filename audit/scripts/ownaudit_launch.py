"""F-audit: GPU job queue for all probe trainings (ActProbe full / feat_only / lang_only x seeds 0-2: one process per
run; SAFE-MLP / SAFE-LSTM: one process per (fold, method, seed)). Order (lead): all40 (seen folds, then
unseen), libero_10, libero_spatial, libero_goal, libero_object (if it is a setting).
Slots per GPU: 3 while `tmux has-session -t ap-rl-train` succeeds, 6 afterwards (lead, 06:00) (re-checked before every launch);
a job is only started on a GPU with >= 3 GB free memory. A run counts as done when its result.json exists with the
md5 of the CURRENT fold file (otherwise the training script retrains it). Blocks until all jobs have finished.
Usage: python scripts/ownaudit_launch.py [--max-per-gpu N] [--gpus 0,1]
Logs: logs/own_audit/train/<setting>__<fold>__<det>[__seed<S>].log; summary line per job in logs/own_audit/launch.log
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--max-per-gpu", type=int, default=None)
ap.add_argument("--gpus", default="1")
ap.add_argument("--check", default=None, help="comma-separated settings: exit 0 iff all their runs are done")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19) [exp-G0J guard]: every child gets
# CUDA_VISIBLE_DEVICES=1 (physical GPU 1, device string cuda:0 inside the child); nothing may target GPU 0.
import os  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)
if a.gpus != "1":
    sys.exit(f"[gpu1 guard] REFUSED --gpus {a.gpus}: only 1 (GPU 0 is broken)")
GPUS = [int(g) for g in a.gpus.split(",")]
LOGD = O.RUN / "logs/own_audit/train"
LOGD.mkdir(parents=True, exist_ok=True)
LAUNCH_LOG = O.RUN / "logs/own_audit/launch.log"
PY = str(O.RUN / "env/bin/python")


def done(setting, fold, det, seeds):
    md5 = O.sha_file(O.FOLDS / setting / f"{fold}.json")
    for s in seeds:
        p = O.AUD / "runs" / setting / fold / det / f"seed{s}" / "result.json"
        if not p.exists() or json.loads(p.read_text()).get("fold_md5") != md5:
            return False
    return True


def jobs():
    out = []
    order = ["all40", "libero_10", "libero_spatial", "libero_goal", "libero_object"]
    sets = sorted(O.settings(), key=lambda s: order.index(s) if s in order else 99)
    for st in sets:
        for f in O.fold_names(st):
            for m in ["safe_lstm", "safe_mlp"]:
                for s in [0, 1, 2]:
                    if not done(st, f, m, [s]):
                        out.append((f"{st}__{f}__{m}__seed{s}", ["scripts/ownaudit_hs_train.py", "--setting", st,
                                                                 "--fold", f, "--method", m, "--seeds", str(s)], "hs"))
            for v in ["full", "feat_only", "lang_only"]:
                for s in [0, 1, 2]:
                    if not done(st, f, v, [s]):
                        out.append((f"{st}__{f}__{v}__seed{s}", ["scripts/ownaudit_train.py", "--setting", st,
                                                                 "--fold", f, "--variant", v, "--seed", str(s)], "ap"))
    return out


def limit():
    if a.max_per_gpu:
        return a.max_per_gpu
    r = subprocess.run(["tmux", "has-session", "-t", "ap-rl-train"], capture_output=True)
    return 3 if r.returncode == 0 else 6


def free_mb(g):
    r = subprocess.run(["nvidia-smi", "-i", str(g), "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return 0


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with LAUNCH_LOG.open("a") as f:
        f.write(line + "\n")


if a.check:
    want = set(a.check.split(","))
    tsp = O.AUD / "train_settings.json"   # lead 11:35: settings trimmed from training count as complete
    if tsp.exists():
        want &= set(json.loads(tsp.read_text())["train"])
    todo = [j for j in jobs() if j[0].split("__")[0] in want]
    sys.exit(0 if not todo else 1)
queue = jobs()
log(f"launch: {len(queue)} jobs ({sum(j[2] == 'ap' for j in queue)} ActProbe runs, "
    f"{sum(j[2] == 'hs' for j in queue)} SAFE runs)")
running = {g: [] for g in GPUS}
n_fail = 0
t0 = time.time()
while queue or any(running.values()):
    for g in GPUS:
        still = []
        for name, p, t in running[g]:
            rc = p.poll()
            if rc is None:
                still.append((name, p, t))
            else:
                n_fail += rc != 0
                log(f"{'DONE' if rc == 0 else 'FAIL rc=%d' % rc} {name} gpu{g} {time.time() - t:.0f}s")
        running[g] = still
    lim = limit()
    started = False
    for g in GPUS:
        if queue and len(running[g]) < lim and free_mb(g) >= 3000:
            name, args, kind = queue.pop(0)
            lf = open(LOGD / f"{name}.log", "w")
            env = dict(__import__("os").environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
            if kind == "hs":
                env["CUDA_VISIBLE_DEVICES"] = str(g)
                cmd = [PY, "-B"] + args
            else:   # [exp-G0J guard] physical GPU g (= 1) via CUDA_VISIBLE_DEVICES, device cuda:0 in the child
                env["CUDA_VISIBLE_DEVICES"] = str(g)
                cmd = [PY, "-B"] + args + ["--device", "cuda:0"]
            p = subprocess.Popen(cmd, cwd=str(O.RUN), stdout=lf, stderr=subprocess.STDOUT, env=env)
            running[g].append((name, p, time.time()))
            started = True
    if not started:
        time.sleep(5)
log(f"launch finished: failures {n_fail}, wall {time.time() - t0:.0f}s")
sys.exit(1 if n_fail else 0)
