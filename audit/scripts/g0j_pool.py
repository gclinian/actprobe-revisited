"""[exp-G0J] Job pool for the GPU-1 re-runs of trainings that ran on GPU 0 (DECISIONS.md, "GPU 0 is broken").

Input: a JSON-lines job file; each line {"id", "group", "cmd": [...], "cwd"?, "env"?: {...}, "done": <path that exists
when the job is complete>, "out": <output dir>}. Every job runs with CUDA_VISIBLE_DEVICES=1 (physical GPU 1; device
string cuda / cuda:0 inside the process); the pool itself calls gpuguard.assert_gpu1 first.
Limits (shared GPU 1): at most --slots concurrent jobs; a job starts only if (sum of the GPU memory of this pool's
running jobs + the largest per-job memory seen so far) <= --mem-cap-mib and GPU 1 has >= --min-free-mib free.
Jobs whose "done" path exists are skipped. STOP file: logs/gpu0_rerun/G0J_STOP (no new job starts; running ones finish).
After each job a provenance file <out>/gpu0_rerun_meta.json is written (physical GPU, UUID, times, rc, peak MiB).
Log: --log (one line per event), per-job stdout/stderr in logs/gpu0_rerun/<group>/<id>.log.

Usage: python -B scripts/g0j_pool.py --jobs <file.jsonl> --log logs/gpu0_rerun/<group>/pool.log [--slots 4]
v2 (2026-11-20 01:1x, lead): two pools may work on one queue (--reverse takes jobs from the end). Safety: the
training scripts' per-job O_EXCL .lock (cv_train / audit_train / hs_train / rl_train; NOT train_seeded / expB_train,
which therefore get no second pool); a pool skips a job whose done file or .lock exists just before launch, and a job
whose trainer printed "skip existing" / "locked by another process" is logged SKIP (not FAIL, no provenance file).
--total-cap-mib: the GPU memory of ALL running children of any g0j_pool.py process (plus the largest per-job memory
seen) must stay below it (lead: <= about 4.5 GB for all my trainings). Provenance of a training: gpu0_rerun_meta.json
and (v2 only) gpu0_rerun_meta_trained.json, which a v1 pool skipping the job afterwards cannot overwrite.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.append(str(RUN / "src"))
from gpuguard import GPU1_UUID, assert_gpu1  # noqa: E402

os.environ["CUDA_VISIBLE_DEVICES"] = "1"
assert_gpu1(render=False)

ap = argparse.ArgumentParser()
ap.add_argument("--jobs", required=True)
ap.add_argument("--log", required=True)
ap.add_argument("--slots", type=int, default=4)
ap.add_argument("--mem-cap-mib", type=int, default=4000)
ap.add_argument("--min-free-mib", type=int, default=2500)
ap.add_argument("--mem-guess-mib", type=int, default=500)
ap.add_argument("--reverse", action="store_true", help="take jobs from the end of the queue")
# v3 (lead, 2026-11-20 10:1x: GPU 1 nearly full; trainings lowest priority): defaults 4 slots / 2000 MiB over ALL g0j
# pools, and a hard free-memory floor of 3000 MiB on GPU 1 for every new launch (max of --min-free-mib and this).
ap.add_argument("--total-cap-mib", type=int, default=2000, help="cap over the children of all g0j pools")
ap.add_argument("--total-slots", type=int, default=4, help="cap on the trainings of all g0j pools together")
ap.add_argument("--free-floor-mib", type=int, default=3000, help="never launch when GPU 1 has less free")
a = ap.parse_args()
a.min_free_mib = max(a.min_free_mib, a.free_floor_mib)
a.mem_cap_mib = min(a.mem_cap_mib, a.total_cap_mib)
STOP = RUN / "logs/gpu0_rerun/G0J_STOP"
LOG = Path(a.log)
LOG.parent.mkdir(parents=True, exist_ok=True)


def log(msg):
    line = f"{time.strftime('%F %H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def gpu_state():
    """(free MiB of GPU 1, {pid: used MiB} of compute processes on GPU 1)."""
    q = subprocess.run(["nvidia-smi", "--query-gpu=uuid,memory.free", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True, timeout=60).stdout
    free = 0
    for l in q.strip().splitlines():
        u, f = [x.strip() for x in l.split(",")]
        if u == GPU1_UUID:
            free = int(f)
    q = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,gpu_uuid,used_memory", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True, timeout=60).stdout
    procs = {}
    for l in q.strip().splitlines():
        parts = [x.strip() for x in l.split(",")]
        if len(parts) == 3 and parts[1] == GPU1_UUID and parts[2].isdigit():
            procs[int(parts[0])] = int(parts[2])
        elif len(parts) == 3 and parts[1] != GPU1_UUID and parts[0].isdigit():
            procs.setdefault(-int(parts[0]), 0)   # process on another GPU: noted below
    return free, procs


jobs = [json.loads(l) for l in open(a.jobs) if l.strip()]
todo = [j for j in jobs if not Path(RUN / j["done"]).exists()]
if a.reverse:
    todo = todo[::-1]


def all_pool_children():
    """pids of processes whose parent is any running g0j_pool.py (this pool's and other pools' trainings)."""
    pools, kids = set(), set()
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                if "g0j_pool.py" in (d / "cmdline").read_bytes().decode(errors="replace"):
                    pools.add(int(d.name))
            except OSError:
                pass
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                ppid = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
                if ppid in pools:
                    kids.add(int(d.name))
            except (OSError, ValueError, IndexError):
                pass
    return kids
log(f"START {len(jobs)} jobs in {a.jobs}, {len(jobs) - len(todo)} already done, {len(todo)} to run; slots {a.slots}, "
    f"mem cap {a.mem_cap_mib} MiB, min free {a.min_free_mib} MiB")
running = {}   # pid -> dict(job, p, t0, fh, peak)
max_mem = a.mem_guess_mib
n_ok = n_fail = 0
t_start = time.time()
last_wait_log = 0
while todo or running:
    free, procs = gpu_state()
    for pid in list(running):
        r = running[pid]
        if pid in procs:
            r["peak"] = max(r["peak"], procs[pid])
        if -pid in procs:   # never expected: CUDA_VISIBLE_DEVICES=1 hides GPU 0
            log(f"ALARM {r['job']['id']} pid {pid} has a context on a GPU other than GPU 1 -> killing it")
            r["p"].kill()
        rc = r["p"].poll()
        if rc is None:
            continue
        r["fh"].close()
        el = time.time() - r["t0"]
        j = r["job"]
        tail = [l for l in Path(r["fh"].name).read_text(errors="replace").splitlines() if l.strip()]
        skipped = rc == 0 and any(("skip existing" in l or "locked by another process" in l) for l in tail) and \
            not any((" test_q25=" in l or "auc=" in l or "best_val_auc=" in l) for l in tail)
        if skipped:
            log(f"SKIP {j['id']} (trainer: {tail[-1][:120] if tail else ''})")
            r["fh"].close()
            del running[pid]
            continue
        ok = rc == 0 and Path(RUN / j["done"]).exists()
        n_ok += ok
        n_fail += not ok
        max_mem = max(max_mem, r["peak"])
        meta = dict(job_id=j["id"], group=j["group"], cmd=j["cmd"], env_extra=j.get("env", {}), cuda_visible_devices="1",
                    physical_gpu=1, gpu_uuid=GPU1_UUID, host=os.uname().nodename, start=r["start"],
                    end=time.strftime("%F %H:%M:%S"), wall_s=el, rc=rc, peak_gpu_mib=r["peak"])
        if j.get("out") and Path(RUN / j["out"]).is_dir():
            (RUN / j["out"] / "gpu0_rerun_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
            if ok:
                (RUN / j["out"] / "gpu0_rerun_meta_trained.json").write_text(json.dumps(meta, indent=1) + "\n")
        log(f"{'DONE' if ok else 'FAIL'} {j['id']} rc={rc} {el:.0f}s peak={r['peak']}MiB :: {tail[-1][:200] if tail else ''}")
        del running[pid]
    started = False
    if todo and len(running) < a.slots and not STOP.exists():
        # a job whose memory is not visible yet (starting up) counts with the largest per-job memory seen so far
        mine = sum(max(procs.get(pid, 0), r["peak"]) or max_mem for pid, r in running.items())
        kids = all_pool_children()
        total = sum(procs.get(k, 0) for k in kids) + sum(max_mem for pid, r in running.items()
                                                         if not procs.get(pid) and not r["peak"])
        n_all = sum(1 for k in kids if Path(f"/proc/{k}/cmdline").exists() and
                    b"python" in Path(f"/proc/{k}/cmdline").read_bytes()[:200])
        if mine + max_mem <= a.mem_cap_mib and total + max_mem <= a.total_cap_mib and free >= a.min_free_mib \
                and n_all < a.total_slots:
            j = todo.pop(0)
            if Path(RUN / j["done"]).exists() or (j.get("out") and Path(RUN / j["out"] / ".lock").exists()):
                log(f"SKIP {j['id']} before launch ({'done' if Path(RUN / j['done']).exists() else 'locked'} by another pool)")
                continue
            lf = RUN / "logs/gpu0_rerun" / j["group"] / f"{j['id'].replace('/', '__')}.log"
            lf.parent.mkdir(parents=True, exist_ok=True)
            fh = open(lf, "w")
            env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                       CUDA_VISIBLE_DEVICES="1", **j.get("env", {}))
            assert env["CUDA_VISIBLE_DEVICES"] == "1"
            env.pop("MUJOCO_EGL_DEVICE_ID", None)
            p = subprocess.Popen(j["cmd"], cwd=str(RUN / j.get("cwd", ".")), stdout=fh, stderr=subprocess.STDOUT, env=env)
            running[p.pid] = dict(job=j, p=p, t0=time.time(), fh=fh, peak=0, start=time.strftime("%F %H:%M:%S"))
            log(f"LAUNCH {j['id']} pid {p.pid} (running {len(running)}, mine {mine} MiB, max/job {max_mem} MiB, "
                f"GPU1 free {free} MiB)")
            started = True
        elif time.time() - last_wait_log > 600:
            log(f"WAIT memory: mine {mine} MiB (all pools {total}) + max/job {max_mem} > cap {a.mem_cap_mib} / "
                f"{a.total_cap_mib} or GPU1 free {free} < "
                f"{a.min_free_mib} or all-pool trainings {n_all} >= {a.total_slots} (running {len(running)})")
            last_wait_log = time.time()
    elif todo and STOP.exists() and time.time() - last_wait_log > 600:
        log(f"STOP file present: not launching ({len(todo)} left, {len(running)} running)")
        last_wait_log = time.time()
    if not started:
        time.sleep(3 if running else 10)
    if STOP.exists() and not running and todo:
        log(f"STOPPED by {STOP}: {len(todo)} jobs not started")
        break
log(f"ALL_DONE ok={n_ok} fail={n_fail} wall={time.time() - t_start:.0f}s")
sys.exit(1 if n_fail or todo else 0)
