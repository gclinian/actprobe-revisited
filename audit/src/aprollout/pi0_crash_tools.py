"""[exp-P0] Crash bookkeeping for pi0 campaigns (called by worker_loop_pi0.sh after a worker process exits).

  python -m aprollout.pi0_crash_tools record <campaign> <worker> <launch>
    1. records episodes this worker started in this launch but never finished as crashed (= Queue.recover_orphans,
       exactly what the worker's own restart would do; idempotent)
    2. rewrites <campaign>/crashed_keys.txt under the campaign lock: every key whose LAST record in episodes.jsonl has
       an error (any worker), one key per line, plan order. Re-run later with:
         python -m aprollout.rollout_pi0 plan --preset subset --src <campaign> --keys "$(paste -sd, crashed_keys.txt)"
           --campaign <new dir>
    3. prints the keys this worker lost in this launch (one line, ' ; ' separated) for the journal.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from aprollout.rollout_nominal import Queue, locked, read_jsonl


def record(camp: str, worker: str, launch: str):
    camp = Path(camp)
    q = Queue(camp, worker, launch)
    q.recover_orphans()
    with locked(camp):
        last = {}
        for r in read_jsonl(camp / "episodes.jsonl"):
            last[r["key"]] = r
        order = {x["key"]: x["idx"] for x in read_jsonl(camp / "plan.jsonl")}
        crashed = sorted((k for k, r in last.items() if r.get("error")), key=lambda k: order.get(k, 10 ** 9))
        tmp = camp / "crashed_keys.txt.tmp"
        tmp.write_text("".join(k + "\n" for k in crashed))
        os.replace(tmp, camp / "crashed_keys.txt")
    mine = [k for k in crashed if last[k].get("worker") == worker and last[k].get("launch") == launch]
    print(" ; ".join(mine) if mine else "none")


if __name__ == "__main__":
    assert sys.argv[1] == "record" and len(sys.argv) == 5, __doc__
    record(*sys.argv[2:])
