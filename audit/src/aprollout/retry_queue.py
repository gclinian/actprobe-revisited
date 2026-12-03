"""[exp-T7] Work queue with a retry pass for crashed episodes (campaigns 7 and 8; existing campaigns do not use it).

RetryQueue = aprollout.rollout_nominal.Queue (unchanged: unit claims, own-unit continuation after a restart, orphan
recording, finished/crashed keys are not re-run in the main pass) + ONE addition: when the main pass has nothing left
for this worker, keys whose LAST record in episodes.jsonl has an error are re-run, in plan order, at most
MAX_ATTEMPTS attempts per key in total (first run included). A retry is claimed with a claims.jsonl line
{type: "retry", key, n_err, worker, launch}; the claim blocks other workers of the same launch only while no new record
of the key has appeared (n_err unchanged), so a retry that crashes again becomes retryable again (until the limit).
The analysis uses the LAST record of a key (as status.sh and the existing pipelines), so a successful retry replaces
the crash; the crash record stays in episodes.jsonl (append-only).
Used by swapping it in: rollout_nominal.Queue = RetryQueue before rollout_nominal.cmd_worker runs.
"""
from __future__ import annotations

import os
import time
from collections import Counter

from aprollout import rollout_nominal as RN

MAX_ATTEMPTS = 3


class RetryQueue(RN.Queue):
    def next_unit(self):
        u, todo = super().next_unit()
        if u is not None:
            return u, todo
        with RN.locked(self.camp):
            last, nerr = {}, Counter()
            for r in RN.read_jsonl(self.camp / "episodes.jsonl"):
                last[r["key"]] = r
                if r.get("error"):
                    nerr[r["key"]] += 1
            pending = set()
            for c in RN.read_jsonl(self.camp / "claims.jsonl"):
                if c.get("type") == "retry" and c["launch"] == self.launch and nerr[c["key"]] == c["n_err"]:
                    pending.add(c["key"])
            for it in sorted(self.items.values(), key=lambda x: x["idx"]):
                k = it["key"]
                r = last.get(k)
                if r is None or not r.get("error") or nerr[k] >= MAX_ATTEMPTS or k in pending:
                    continue
                RN.append_jsonl(self.camp / "claims.jsonl", dict(type="retry", key=k, n_err=nerr[k], worker=self.worker,
                                                                 launch=self.launch, pid=os.getpid(), t=time.time()))
                print(f"[{time.strftime('%H:%M:%S')}] retry pass: re-running crashed episode {k} "
                      f"(attempt {nerr[k] + 1} of at most {MAX_ATTEMPTS})", flush=True)
                unit = dict(unit=it["unit"], bench=it["bench"], task_id=it["task_id"], task=it["task"], seed=it["seed"],
                            inits=[it["init"]], keys=[k], retry=True)
                return unit, [k]
        return None, []
