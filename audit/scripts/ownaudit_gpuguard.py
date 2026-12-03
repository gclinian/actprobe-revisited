"""F-audit training guards (lead, 10:00): (1) trim -- if results/own/audit/train_settings.json exists, trainings of
settings not listed under "train" exit immediately with rc 0 (no result written); (2) GPU cap -- at most MAX_PER_GPU
F-audit trainings hold a GPU at the same time, independent of the launcher's slot count (marker files
results/own/audit/.gpu_active/g<gpu>_<pid>, counted under a flock mutex; markers of dead processes are ignored).
"""
import atexit
import fcntl
import json
import os
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
AUD = RUN / "results/own/audit"
ACT = AUD / ".gpu_active"
MAX_PER_GPU = 5


def trimmed(setting):
    p = AUD / "train_settings.json"
    if p.exists() and setting not in json.loads(p.read_text())["train"]:
        print(f"setting {setting} not in {p} (queue trimmed by the lead): skip, no training", flush=True)
        return True
    return False


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def acquire(gpu, maxn=MAX_PER_GPU):
    ACT.mkdir(parents=True, exist_ok=True)
    me = ACT / f"g{gpu}_{os.getpid()}"
    waited = 0
    while True:
        with open(ACT / ".mutex", "a+") as m:
            fcntl.flock(m, fcntl.LOCK_EX)
            n = 0
            for f in ACT.glob(f"g{gpu}_*"):
                pid = int(f.name.split("_")[1])
                if _alive(pid):
                    n += 1
                else:
                    f.unlink(missing_ok=True)
            if n < maxn:
                me.write_text(f"{time.time()}\n")
                fcntl.flock(m, fcntl.LOCK_UN)
                atexit.register(lambda: me.unlink(missing_ok=True))
                if waited:
                    print(f"gpu guard: waited {waited}s for a slot on GPU {gpu}", flush=True)
                return
            fcntl.flock(m, fcntl.LOCK_UN)
        time.sleep(15)
        waited += 15
