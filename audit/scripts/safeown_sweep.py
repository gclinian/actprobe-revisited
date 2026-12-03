"""Simple CPU job queue for SAFE trainings (each job = one safeown_safe_train.py process, 2 threads).
Max parallel jobs is re-read from <queue_dir>/max_workers before each launch (so it can be raised later).
Jobs whose out dir already has logs.json are skipped. Usage: python -I -B safeown_sweep.py <jobs.json> <queue_dir>"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json, os, subprocess, sys, time
RUN = _AUDIT_ROOT
jobs = json.load(open(sys.argv[1])); qd = sys.argv[2]; os.makedirs(qd, exist_ok=True)
logd = os.path.join(RUN, "logs/safe_own/sweep"); os.makedirs(logd, exist_ok=True)
env = dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", SAFE_THREADS="2", SAFE_FTZ="1")
running = {}
pending = [j for j in jobs if not os.path.exists(os.path.join(j["out"], "logs.json"))]
print(f"{len(jobs)} jobs, {len(pending)} pending", flush=True)
while pending or running:
    for n, (p, t0) in list(running.items()):
        if p.poll() is not None:
            print(f"[{time.strftime('%H:%M:%S')}] done {n} rc={p.returncode} {time.time()-t0:.0f}s", flush=True)
            del running[n]
    try:
        mw = int(open(os.path.join(qd, "max_workers")).read().strip())
    except Exception:
        mw = 1
    while pending and len(running) < mw:
        j = pending.pop(0); os.makedirs(j["out"], exist_ok=True)
        cmd = [sys.executable, "-I", "-B", os.path.join(RUN, "scripts/safeown_safe_train.py")] + j["args"] + ["--out", j["out"]]
        p = subprocess.Popen(cmd, stdout=open(os.path.join(logd, j["name"] + ".log"), "w"), stderr=subprocess.STDOUT, env=env, cwd=RUN)
        running[j["name"]] = (p, time.time())
        print(f"[{time.strftime('%H:%M:%S')}] start {j['name']} ({len(pending)} left)", flush=True)
    time.sleep(20)
print("ALL DONE", flush=True)
