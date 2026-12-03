"""[exp-P2F] Q59: reader of the pi0 feature store cache/q59/pi0 (built by scripts/q59_features.py from
data/pi0_nominal/campaign3b_valid through src/method_own/q59_valid.py). Same role as src/method_own/store.py for the
SmolVLA store (cache/e3), with the cache root of this experiment; the index carries no outcome.
episode(uid) -> dict: meta fields (uid, suite, task, task_idx, seed, init, label, n_calls, T, limit_calls,
instruction, gpu) + per-call float64 arrays tce, acm, instr_gap; length = n_calls; scene = '<task>|init<init>';
campaign = 1 (one campaign; the harness functions build their outcome table from campaign-1 episodes).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
CACHE = RUN / "cache/q59/pi0"
_CACHE: dict = {}


def index():
    d = json.loads((CACHE / "index.json").read_text())
    return d["episodes"], d["info"]


def episode(uid, _idx={}):
    if not _idx:
        _idx.update({r["uid"]: r for r in index()[0]})
    if uid not in _CACHE:
        r = _idx[uid]
        with np.load(CACHE / "features" / f"{r['stem']}.npz", allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            assert m["uid"] == uid and m["gpu"] == "1", (uid, m.get("gpu"))
            e = dict(m)
            for k in ("tce", "acm", "instr_gap"):
                e[k] = np.asarray(z[k], np.float64)
        e["length"] = e["n_calls"]
        e["scene"] = f"{e['task']}|init{e['init']}"
        e["campaign"] = 1
        _CACHE[uid] = e
    return _CACHE[uid]
