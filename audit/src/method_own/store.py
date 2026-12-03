"""[exp-E3] Guarded reader of the feature store (cache/e3/, built by scripts/e3_features.py from the valid sets).

The LOCK GUARD lives here: after set_lock(uids) every request for one of those episodes (features, hidden states,
outcome, privileged labels) raises LockedEpisodeError, and the episode's file is never opened. The index
(features/index.json) carries no outcome, so a screening run learns nothing about a locked episode.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
CACHE = RUN / "cache/e3"
_LOCK: set = set()
_LOCK_NAME = None
_CACHE: dict = {}
_HS: dict = {}
_ACCESS_LOG = {"denied": 0}


class LockedEpisodeError(PermissionError):
    pass


def set_lock(uids, name="lock"):
    global _LOCK, _LOCK_NAME
    _LOCK = set(uids)
    _LOCK_NAME = name
    for u in list(_CACHE):
        if u in _LOCK:
            del _CACHE[u]
    for u in list(_HS):
        if u in _LOCK:
            del _HS[u]


def lock_size():
    return len(_LOCK)


def _check(uid):
    if uid in _LOCK:
        _ACCESS_LOG["denied"] += 1
        raise LockedEpisodeError(f"episode {uid} is LOCKED ({_LOCK_NAME}): a screening run may not read it")


def index():
    d = json.loads((CACHE / "features/index.json").read_text())
    return d["episodes"], d["info"]


_IDX = None


def _row(uid):
    global _IDX
    if _IDX is None:
        _IDX = {r["uid"]: r for r in index()[0]}
    return _IDX[uid]


def episode(uid):
    """dict: meta fields + per-call arrays (float64) + steps arrays. Guarded."""
    _check(uid)
    if uid not in _CACHE:
        r = _row(uid)
        p = CACHE / "features" / f"c{r['campaign']}" / f"{r['stem']}.npz"
        with np.load(p, allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            assert m["uid"] == uid and m["gpu"] == "1", (uid, m.get("gpu"))
            e = dict(m)
            for k in z.files:
                if k not in ("meta_json", "version"):
                    e[k] = z[k] if z[k].dtype.kind in "fiub" else str(z[k])
        e["length"] = e["n_calls"]
        e["scene"] = f"{e['task']}|init{e['init']}"
        _CACHE[uid] = e
    return _CACHE[uid]


def hidden(uid):
    """(n_calls, 2880) float32 hidden state. Guarded."""
    _check(uid)
    if uid not in _HS:
        r = _row(uid)
        _HS[uid] = np.load(CACHE / "hs" / f"c{r['campaign']}" / f"{r['stem']}.npy").astype(np.float32)
    return _HS[uid]


def privileged(uid):
    """PRIVILEGED simulator-state label + anomalies of one episode (cache/e3/priv/c<camp>/<stem>.json, split from
    cache/e3/labels by scripts/e3_features.py). Guarded. Analysis and upper-bound rows only."""
    _check(uid)
    r = _row(uid)
    return json.loads((CACHE / "priv" / f"c{r['campaign']}" / f"{r['stem']}.json").read_text())


def denied_count():
    return _ACCESS_LOG["denied"]
