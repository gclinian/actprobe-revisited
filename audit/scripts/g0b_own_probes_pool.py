"""[exp-G0B] GPU-1 queue for the J7 retraining (probes on own rollouts), started by scripts/g0b_own_probes.sh inside an
overlay root (so `results/own/audit` is the chosen output root and the GPU-0 audit hook is on in every child).

Same job list and order as scripts/ownaudit_launch.py (ActProbe full / feat_only / lang_only x seeds 0-2 through
scripts/ownaudit_train.py; SAFE-MLP / SAFE-LSTM x seeds 0-2 through scripts/ownaudit_hs_train.py; settings of
results/own/audit/folds/settings.json, all40 first; a run is done when its result.json carries the md5 of the
current fold file; settings not listed in results/own/audit/train_settings.json exit at once inside the training
script, as in the original run). Differences to ownaudit_launch.py: GPU 1 only, at most --slots (<= 4) jobs, and a
job is only started while the GPU memory held by this queue's children is below --max-mib (4096) minus the
largest per-job peak seen so far (start value 1,200 MiB), and GPU 1 has >= 3,000 MiB free. Writes J7_COMPLETE in
results/own/audit/runs when every job has finished with rc 0.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--slots", type=int, default=4)
ap.add_argument("--max-mib", type=int, default=4096)
ap.add_argument("--init-peak-ap", type=int, default=600, help="assumed MiB of an ActProbe job until one is observed "
                "(J2 measured 456-470 MiB with the same training code)")
ap.add_argument("--init-peak-hs", type=int, default=1600, help="assumed MiB of a SAFE job until one is observed "
                "(own SAFE-LSTM observed 1,510 MiB)")
ap.add_argument("--min-free", type=int, default=2500, help="start a job only while GPU 1 has at least this many MiB free")
ap.add_argument("--dry-list", action="store_true", help="print the job list and exit (no GPU)")
a = ap.parse_args()
assert 1 <= a.slots <= 4 and a.max_mib <= 4096
LOGD = O.RUN / "logs/own_audit_g0b/train"
LOGD.mkdir(parents=True, exist_ok=True)
LAUNCH_LOG = O.RUN / "logs/own_audit_g0b/launch.log"
PY = _AUDIT_ROOT + "/env/bin/python"


def done(setting, fold, det, s):
    md5 = O.sha_file(O.FOLDS / setting / f"{fold}.json")
    p = O.AUD / "runs" / setting / fold / det / f"seed{s}" / "result.json"
    return p.exists() and json.loads(p.read_text()).get("fold_md5") == md5


def jobs():
    out = []
    order = ["all40", "libero_10", "libero_spatial", "libero_goal", "libero_object"]
    tsp = O.AUD / "train_settings.json"
    train = set(json.loads(tsp.read_text())["train"]) if tsp.exists() else None
    for st in sorted(O.settings(), key=lambda s: order.index(s) if s in order else 99):
        if train is not None and st not in train:
            continue                      # the training script would exit at once (trimmed by the lead, 11-18)
        for f in O.fold_names(st):
            for m in ["safe_lstm", "safe_mlp"]:
                for s in [0, 1, 2]:
                    if not done(st, f, m, s):
                        out.append((f"{st}__{f}__{m}__seed{s}", ["scripts/ownaudit_hs_train.py", "--setting", st,
                                                                 "--fold", f, "--method", m, "--seeds", str(s)], "hs"))
            for v in ["full", "feat_only", "lang_only"]:
                for s in [0, 1, 2]:
                    if not done(st, f, v, s):
                        out.append((f"{st}__{f}__{v}__seed{s}", ["scripts/ownaudit_train.py", "--setting", st,
                                                                 "--fold", f, "--variant", v, "--seed", str(s),
                                                                 "--device", "cuda:0"], "ap"))
    # lead 2026-11-20: ActProbe full and the two SAFE probes (baselines of the method evaluation) first, then the other
    # ActProbe variants; stable sort keeps setting / fold / seed order inside each group
    prio = {"full": 0, "safe_lstm": 0, "safe_mlp": 0}
    return sorted(out, key=lambda j: prio.get(j[0].split("__")[2], 1))


def live_jobs():
    """J7 trainings already running (e.g. children of an earlier pool that was restarted): job name -> pid."""
    out = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            cmd = open(f"/proc/{d}/cmdline", "rb").read().split(b"\0")
        except OSError:
            continue
        cmd = [c.decode(errors="ignore") for c in cmd]
        if any(c.endswith(("ownaudit_hs_train.py", "ownaudit_train.py")) for c in cmd) and "--setting" in cmd:
            g = lambda k: cmd[cmd.index(k) + 1] if k in cmd else None   # noqa: E731
            det = g("--method") or g("--variant")
            sd = g("--seeds") or g("--seed")
            out[f"{g('--setting')}__{g('--fold')}__{det}__seed{sd}"] = int(d)
    return out


def gpu_mib_by_pid():
    r = subprocess.run(["nvidia-smi", "-i", "1", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True)
    out = {}
    for line in r.stdout.splitlines():
        try:
            pid, mem = [x.strip() for x in line.split(",")]
            out[int(pid)] = int(mem)
        except ValueError:
            pass
    return out


def free_mib():
    r = subprocess.run(["nvidia-smi", "-i", "1", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return 0


def log(msg):
    line = f"[{time.strftime('%F %T')}] {msg}"
    print(line, flush=True)
    with LAUNCH_LOG.open("a") as f:
        f.write(line + "\n")


queue = jobs()
if a.dry_list:
    for j in queue:
        print(j[0], " ".join(j[1]))
    print(f"{len(queue)} jobs ({sum(j[2] == 'ap' for j in queue)} ActProbe, {sum(j[2] == 'hs' for j in queue)} SAFE)")
    sys.exit(0)
# ownaudit_train.py takes an O_EXCL .lock in the run directory and leaves it behind when it crashes; a retry then
# prints "locked by another process, skip" and exits 0 without a result. This queue is the only trainer of these
# runs, so stale locks of pending jobs are removed before they start (and a job that exits 0 without result.json
# counts as a failure).
LIVE = live_jobs()          # adopted: not started again, their memory counts as held, watched until they end
if LIVE:
    print(f"adopting {len(LIVE)} running trainings: {sorted(LIVE)}", flush=True)
queue = [j for j in queue if j[0] not in LIVE]
for j in queue:
    st, f, det, sd = j[0].split("__")
    lk = O.AUD / "runs" / st / f / det / sd / ".lock"
    if lk.exists():
        lk.unlink()
        print(f"removed stale lock {lk}", flush=True)
log(f"start: {len(queue)} jobs ({sum(j[2] == 'ap' for j in queue)} ActProbe, {sum(j[2] == 'hs' for j in queue)} SAFE), "
    f"slots {a.slots}, cap {a.max_mib} MiB, min free {a.min_free} MiB, output {O.AUD / 'runs'}")
running, n_fail, peak, t0 = [], 0, {"ap": a.init_peak_ap, "hs": a.init_peak_hs}, time.time()
adopted = dict(LIVE)
while queue or running or adopted:
    mem = gpu_mib_by_pid()
    for nm, pid in list(adopted.items()):
        if not os.path.exists(f"/proc/{pid}"):
            st, f, det, sd = nm.split("__")
            ok = done(st, f, det, int(sd[4:]))
            n_fail += not ok
            log(f"{'DONE' if ok else 'FAIL (adopted, no result)'} {nm} (adopted pid {pid})")
            del adopted[nm]
        else:
            peak["hs" if "safe" in nm else "ap"] = max(peak["hs" if "safe" in nm else "ap"], mem.get(pid, 0))
    still = []
    for name, p, t, kind in running:
        rc = p.poll()
        if rc is None:
            peak[kind] = max(peak[kind], mem.get(p.pid, 0))
            still.append((name, p, t, kind))
        else:
            st, f, det, sd = name.split("__")
            if rc == 0 and not done(st, f, det, int(sd[4:])):
                rc = -999                         # exited 0 but no result.json with the current fold md5
            n_fail += rc != 0
            log(f"{'DONE' if rc == 0 else 'FAIL rc=%d' % rc} {name} {time.time() - t:.0f}s")
    running = still
    held = sum(mem.get(p.pid, 0) for _, p, _, _ in running) + sum(mem.get(pid, 0) for pid in adopted.values())
    if held > a.max_mib:
        log(f"WARNING: children hold {held} MiB > cap {a.max_mib}; no new job until below")
    # first job in priority order whose kind fits the memory cap (a small ActProbe job may pass a waiting SAFE job)
    pick = next((i for i, j in enumerate(queue) if held + peak[j[2]] <= a.max_mib), None)
    if queue and pick is not None and len(running) + len(adopted) < a.slots and free_mib() >= a.min_free:
        name, args, kind = queue.pop(pick)
        env = dict(os.environ, CUDA_VISIBLE_DEVICES="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        lf = open(LOGD / f"{name}.log", "w")
        p = subprocess.Popen(["nice", "-n", "15", PY, "-B"] + args, cwd=str(O.RUN), stdout=lf, stderr=subprocess.STDOUT, env=env)
        running.append((name, p, time.time(), kind))
        time.sleep(20)            # let the new job allocate before the next memory reading
        continue
    time.sleep(10)
log(f"finished: failures {n_fail}, wall {time.time() - t0:.0f}s, peak MiB per job {peak}")
if n_fail == 0 and not jobs():
    (O.AUD / "runs" / "J7_COMPLETE").write_text(f"{time.strftime('%F %T')} all J7 jobs done on GPU 1 "
                                                 f"(scripts/g0b_own_probes_pool.py); commit {os.environ.get('G0B_COMMIT', '?')}\n")
sys.exit(1 if n_fail else 0)
