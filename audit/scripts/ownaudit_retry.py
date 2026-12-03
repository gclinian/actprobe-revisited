"""F-audit: retry (once) every training that the launcher logged as FAIL (e.g. transient CUDA errors on the shared
GPUs). Watches logs/own_audit/launch.log until the launcher has finished and no retry is running. The stale .lock of
the failed run is removed first; the training script itself skips runs that are done. GPU = the one with fewer
active F-audit trainings (ownaudit_gpuguard caps 5 per GPU). Log: logs/own_audit/retry.log.
Usage: python scripts/ownaudit_retry.py   (run in tmux ap-own-audit-retry)
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
LOG = RUN / "logs/own_audit/launch.log"
RLOG = RUN / "logs/own_audit/retry.log"
ACT = RUN / "results/own/audit/.gpu_active"
PY = str(RUN / "env/bin/python")
start = time.time()
done, running = set(), {}


def log(m):
    with RLOG.open("a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {m}\n")


log("retry watcher start")
while True:
    txt = LOG.read_text()
    fails = re.findall(r"FAIL rc=\d+ (\S+) gpu\d", txt)
    for name in fails:
        if name in done or name in running:
            continue
        st, fold, det, seed = name.split("__")
        s = seed.replace("seed", "")
        d = RUN / "results/own/audit/runs" / st / fold / det / seed
        (d / ".lock").unlink(missing_ok=True)
        g = 1   # [exp-G0J guard] GPU 0 is broken (DECISIONS.md 2026-11-19): retries only on physical GPU 1
        env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        if det.startswith("safe"):
            env["CUDA_VISIBLE_DEVICES"] = str(g)
            cmd = [PY, "-B", "scripts/ownaudit_hs_train.py", "--setting", st, "--fold", fold, "--method", det, "--seeds", s]
        else:
            cmd = [PY, "-B", "scripts/ownaudit_train.py", "--setting", st, "--fold", fold, "--variant", det, "--seed", s,
                   "--device", "cuda:0"]
            env["CUDA_VISIBLE_DEVICES"] = str(g)
        lf = open(RUN / f"logs/own_audit/train/{name}__retry.log", "w")
        running[name] = (subprocess.Popen(cmd, cwd=str(RUN), stdout=lf, stderr=subprocess.STDOUT, env=env), time.time())
        log(f"RETRY {name} on gpu{g}")
    for name, (p, t) in list(running.items()):
        rc = p.poll()
        if rc is not None:
            log(f"{'DONE' if rc == 0 else 'FAIL AGAIN rc=%d' % rc} {name} {time.time() - t:.0f}s")
            done.add(name)
            del running[name]
    if "launch finished" in txt.split("launch: ")[-1] and not running:
        log("launcher finished and no retry running -> exit")
        break
    time.sleep(30)
