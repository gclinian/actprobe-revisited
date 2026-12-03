"""[exp-C10P] Plan of the m = 12 extension of campaign 10 at ONE branch time (DR-B1 / DR-B2 "in between" case):
continuation indices 4-11 for the same base rollouts (campaign 10's indices 0-3 stay the existing ones; same seed
derivation crc32(f"c10branch|{base_key}|q{100 q}|cont{i}")). Written into a NEW directory with its own STOP (first
file) and LOCK; campaign10/ is only read (its LOCK must verify, and its sha256 is recorded).

  source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""
  python -B scripts/c10_plan_m12.py --q both          -> data/smolvla_nominal/campaign10_m12  (3,008 q .25 + 2,224 q .50)
  python -B scripts/c10_plan_m12.py --q 0.25 | 0.5    -> the same directory with one branch time only
  options: --campaign DIR (other target, e.g. a scratch test directory), --check (regenerate and compare only)
Order (--q both): all q .25 units, then all q .50 units (campaign 10's unit order inside each). The launcher
(scripts/c10m12_launch.sh --q 25|50|both) runs only the chosen branch time's units of this one locked plan
(worker filter C10M12_Q, aprollout.c10_branch_m12). Worker: python -m aprollout.c10_branch_m12 worker ...
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import json
import os
import sys
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
from aprollout import c10_branch as CB  # noqa: E402
from aprollout import c10_branch_m12 as M  # noqa: E402


def date():
    return os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip()


def build(qs):
    c10 = CB.read_jsonl(CB.C10_DIR / "plan.jsonl")
    items = [it for q in qs for it in M.expected_items(q, c10)]
    for j, it in enumerate(items):
        it["idx"] = j
    units, umap = [], {}
    for it in items:
        k = (it["base_key"], it["branch_q"])
        if k not in umap:
            umap[k] = len(units)
            units.append(dict(unit=len(units), bench=it["bench"], task_id=it["task_id"], task=it["task"], seed=it["seed"],
                              inits=[], keys=[], base_key=k[0], branch_q=k[1]))
        u = units[umap[k]]
        it["unit"] = u["unit"]
        u["inits"].append(it["init"]); u["keys"].append(it["key"])
    return items, units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", required=True, choices=["0.25", "0.5", "both"])
    ap.add_argument("--campaign", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    qs = [0.25, 0.5] if a.q == "both" else [float(a.q)]
    camp = Path(a.campaign) if a.campaign else RUN / "data/smolvla_nominal/campaign10_m12"
    if not camp.is_absolute():
        camp = RUN / camp
    assert camp.resolve() != CB.C10_DIR.resolve(), "never write into campaign10/"
    CB.verify_lock(CB.C10_DIR)  # campaign 10's plan, units and base files as locked
    if not a.check and not (camp / "plan.jsonl").exists():
        camp.mkdir(parents=True, exist_ok=True)
        if not (camp / "STOP").exists():
            (camp / "STOP").write_text(f"created {date()} by scripts/c10_plan_m12.py before any other file; remove "
                                       f"deliberately to launch\n")
    items, units = build(qs)
    pl = [json.dumps(x) for x in items]
    ul = [json.dumps(u) for u in units]
    if (camp / "plan.jsonl").exists() or a.check:
        same = (camp / "plan.jsonl").exists() and (camp / "plan.jsonl").read_text().splitlines() == pl and \
            (camp / "units.jsonl").read_text().splitlines() == ul
        if not same:
            print("PLAN MISMATCH", file=sys.stderr)
            sys.exit(3)
        M.verify_lock_m12(camp)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units; LOCK.json matches")
        return
    (camp / "plan.jsonl").write_text("\n".join(pl) + "\n")
    (camp / "units.jsonl").write_text("\n".join(ul) + "\n")
    meta = json.load(open(CB.C10_DIR / "meta.json"))
    meta.update(preset=M.PRESET, created=date(), n_episodes=len(items), n_units=len(units),
                c10b=dict(branch_qs=qs, cont_indices=list(M.INDICES), extends="data/smolvla_nominal/campaign10",
                          module="aprollout.c10_branch_m12", plan_script="scripts/c10_plan_m12.py",
                          note="same base rollouts, branch call, scene / noise-stream construction and recording as "
                               "campaign 10; only continuation indices 4-11 (branch seeds by the same derivation)"))
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    lock = dict(created=date(), preset=M.PRESET, branch_qs=qs, n_episodes=len(items), n_units=len(units),
                n_episodes_per_q={str(q): sum(it["branch_q"] == q for it in items) for q in qs},
                sha256={"plan.jsonl": CB.sha256(camp / "plan.jsonl"), "units.jsonl": CB.sha256(camp / "units.jsonl")},
                c10_lock_sha256=CB.sha256(CB.C10_DIR / "LOCK.json"),
                base_keys=sorted({it["base_key"] for it in items}),
                note="base files are checked against campaign 10's LOCK.json (base_sha256)")
    json.dump(lock, open(camp / "LOCK.json", "w"), indent=1)
    print(f"wrote extension plan: {len(items)} episodes, {len(units)} units -> {camp}")


if __name__ == "__main__":
    main()
