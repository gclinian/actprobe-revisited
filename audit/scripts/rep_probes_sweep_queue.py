"""[exp-V5] CPU job queue for scripts/rep_probes_sweep_train.py: at most --workers processes (default 8), each
1 thread, nice 15, CUDA hidden. A job is skipped if its out dir already has result.json.
  python -B scripts/rep_probes_sweep_queue.py make-sweep            -> results/rep_probes_sweep/jobs_sweep.json
  python -B scripts/rep_probes_sweep_queue.py run <jobs.json> [--workers 8]
Grid = SAFE's MLP optimisation grid (results/safe_own/sweep_mlp_agg: lr {1e-5, 1e-4, 3e-4, 1e-3} x lambda_reg
{1e-3, 1e-2, 1e-1}); the feature / token axis of SAFE's 72 has no counterpart on the own hidden state.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/rep_probes_sweep"
LOGD = RUN / "logs/rep_probes_sweep/jobs"
LRS = ["1e-5", "1e-4", "3e-4", "1e-3"]
REGS = ["1e-3", "1e-2", "1e-1"]
FOLDS = [f"seen_{k}" for k in range(5)]


def cfg_name(lr, reg):
    return f"lr{lr}_reg{reg}"


def job(fold, lr, reg, seed):
    name = f"{fold}__{cfg_name(lr, reg)}__seed{seed}"
    return dict(name=name, out=str(OUT / "runs" / fold / cfg_name(lr, reg) / f"seed{seed}"),
                args=["--fold", fold, "--lr", lr, "--reg", reg, "--seed", str(seed)])


def make_sweep():
    jobs = [job(f, lr, reg, 0) for lr in LRS for reg in REGS for f in FOLDS]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "jobs_sweep.json").write_text(json.dumps(jobs, indent=1) + "\n")
    print(len(jobs), "jobs")


def live_train_outs():
    """--out dirs of every rep_probes_sweep_train.py process alive on the machine (also ones this queue did not start)."""
    outs = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            argv = open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")
        except OSError:
            continue
        argv = [x.decode(errors="replace") for x in argv]
        if any(x.endswith("rep_probes_sweep_train.py") for x in argv) and "--out" in argv and argv[0] != "nice":
            outs.append(argv[argv.index("--out") + 1])
    return outs


def run(path, workers):
    jobs = json.loads(Path(path).read_text())
    LOGD.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    pending = [j for j in jobs if not (Path(j["out"]) / "result.json").exists()]
    print(f"[{time.strftime('%H:%M:%S')}] {len(jobs)} jobs, {len(pending)} pending, {workers} workers", flush=True)
    running, fails = {}, []
    while pending or running or any(o in {j["out"] for j in jobs} for o in live_train_outs()):
        for n, (p, t0) in list(running.items()):
            if p.poll() is not None:
                print(f"[{time.strftime('%H:%M:%S')}] done {n} rc={p.returncode} {time.time() - t0:.0f}s", flush=True)
                if p.returncode != 0:
                    fails.append(n)
                del running[n]
        live = live_train_outs()   # [17:40 change] total train processes on the machine <= workers (orphans included)
        while pending and len(live) < workers:
            j = pending.pop(0)
            if j["out"] in live or (Path(j["out"]) / "result.json").exists():
                continue
            live.append(j["out"])
            Path(j["out"]).mkdir(parents=True, exist_ok=True)
            cmd = ["nice", "-n", "15", sys.executable, "-B", str(RUN / "scripts/rep_probes_sweep_train.py")] + \
                j["args"] + ["--out", j["out"]]
            p = subprocess.Popen(cmd, stdout=open(LOGD / f"{j['name']}.log", "w"), stderr=subprocess.STDOUT, env=env,
                                 cwd=str(RUN))
            running[j["name"]] = (p, time.time())
            print(f"[{time.strftime('%H:%M:%S')}] start {j['name']} ({len(pending)} left)", flush=True)
        time.sleep(15)
    print(f"[{time.strftime('%H:%M:%S')}] ALL DONE, failures: {fails}", flush=True)
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1] == "make-sweep":
        make_sweep()
    else:
        w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
        sys.exit(run(sys.argv[2], w))
