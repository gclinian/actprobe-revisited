"""[exp-C10P] Worker for the m = 12 extension of campaign 10 (data/smolvla_nominal/campaign10b_q25 / _q50, written by
scripts/c10_plan_m12.py): continuation indices 4-11 of the same base rollouts at one branch time.

= aprollout.c10_branch.cmd_worker unchanged (STOP first, LOCK, gpuguard, same episode function, recording, branch
seeds crc32(f"c10branch|{base_key}|q{100 q}|cont{i}")), with two substitutions made at run time (c10_branch.py itself
is not modified: the smoke-test records were produced with it):
  * the LOCK check accepts an extension directory: its own LOCK.json (sha256 of plan / units), campaign 10's LOCK.json
    unchanged since the extension was planned (sha256 recorded), every item = campaign 10's cont-0 item of the same
    base rollout and branch time with only key / idx / unit / cont_index / branch_seed changed, cont_index in 4-11,
    branch seed by the derivation, base files == campaign 10's LOCK;
  * preset "campaign10b" is accepted;
  * env C10M12_Q ("0.25" / "0.5"; unset = all): only that branch time's units are taken from the queue
    (scripts/c10m12_launch.sh --q sets it). Seed rule for indices 4-11: the same crc32 derivation as 0-3, so the
    seeds of 0-3 are never reproduced (distinct index in the hashed string; checked: no collision).

  python -m aprollout.c10_branch_m12 worker --campaign data/smolvla_nominal/campaign10b_q25 --worker w0 --launch <id>
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from aprollout import c10_branch as CB

PRESET = "campaign10b"
INDICES = tuple(range(4, 12))
VARYING = ("key", "idx", "unit", "cont_index", "branch_seed")


def expected_items(q: float, c10_plan: list[dict]) -> list[dict]:
    """the extension's items in plan order (campaign 10's unit order at q; cont 4..11 per base)."""
    items = []
    for it in c10_plan:
        if it["branch_q"] != q or it["control"] or it["cont_index"] != 0:
            continue
        for i in INDICES:
            items.append(dict(it, key=CB.c10_key(it["base_key"], q, i, False), cont_index=i,
                              branch_seed=CB.branch_seed(it["base_key"], q, i)))
    for j, it in enumerate(items):
        it["idx"] = j
    return items


def verify_lock_m12(camp, items=None, check_files: bool = True) -> dict:
    camp = Path(camp)
    bad = []
    try:
        lock = json.load(open(camp / "LOCK.json"))
        c10_lock = json.load(open(CB.C10_DIR / "LOCK.json"))
    except Exception as e:  # noqa: BLE001
        print(f"[c10_branch_m12] REFUSED: LOCK missing ({e})", file=sys.stderr)
        raise SystemExit(CB.EXIT_LOCK)
    if items is None:
        items = CB.read_jsonl(camp / "plan.jsonl")
    for f in ("plan.jsonl", "units.jsonl"):
        if not (camp / f).exists() or CB.sha256(camp / f) != lock["sha256"][f]:
            bad.append(f)
    if CB.sha256(CB.C10_DIR / "LOCK.json") != lock["c10_lock_sha256"]:
        bad.append("campaign 10 LOCK.json changed since the extension was planned")
    c10 = {(it["base_key"], it["branch_q"]): it for it in CB.read_jsonl(CB.C10_DIR / "plan.jsonl")
           if not it["control"] and it["cont_index"] == 0}
    strip = lambda d: {k: v for k, v in d.items() if k not in VARYING}  # noqa: E731
    for it in items:
        ref = c10.get((it["base_key"], it["branch_q"]))
        if (ref is None or strip(ref) != strip(it) or it["cont_index"] not in INDICES or it["control"] or
                it["branch_seed"] != CB.branch_seed(it["base_key"], it["branch_q"], it["cont_index"]) or
                it["key"] != CB.c10_key(it["base_key"], it["branch_q"], it["cont_index"], False)):
            bad.append(f"item {it.get('key')}")
    if len(items) != lock["n_episodes"]:
        bad.append(f"n_episodes {len(items)} != {lock['n_episodes']}")
    if check_files:
        for f in CB.lock_files(items):
            p = CB.RUN_DIR / f
            if c10_lock["base_sha256"].get(f) is None or not p.exists() or CB.sha256(p) != c10_lock["base_sha256"][f]:
                bad.append(f)
    if bad:
        print(f"[c10_branch_m12] REFUSED: {bad[:10]}", file=sys.stderr)
        raise SystemExit(CB.EXIT_LOCK)
    return lock


def q_filter():
    """branch time(s) this worker may run: env C10M12_Q = "0.25", "0.5" or unset / "" (= all in the plan)."""
    v = os.environ.get("C10M12_Q", "")
    return None if v == "" else {float(x) for x in v.split(",")}


def restricted_queue_class(qs):
    """RetryQueue restricted to the units / items of the branch times qs (as g0s_rollout_rerun's bench stages)."""
    from aprollout import retry_queue as RQ
    Base = RQ.RetryQueue

    class QQueue(Base):
        def __init__(self, c, w, l):
            super().__init__(c, w, l)
            self.units = [u if u.get("branch_q") in qs else dict(u, keys=[]) for u in self.units]
            self.items = {k: x for k, x in self.items.items() if x["branch_q"] in qs}
    return QQueue


def cmd_worker(args):
    CB.verify_lock = verify_lock_m12
    CB.PRESETS = tuple(CB.PRESETS) + (PRESET,)
    qs = q_filter()
    if qs is not None and not (Path(args.campaign) / "STOP").exists():
        from aprollout import retry_queue as RQ
        RQ.RetryQueue = restricted_queue_class(qs)  # c10_branch.cmd_worker imports it at call time
        print(f"[c10_branch_m12] worker restricted to branch time(s) {sorted(qs)}", flush=True)
    return CB.cmd_worker(args)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    a = ap.parse_args()
    sys.exit(cmd_worker(a) or 0)


if __name__ == "__main__":
    main()
