"""[exp-P2F] Q59: the only reader of the pi0 rollout records, data/pi0_nominal/campaign3b_valid (built 2026-11-21 13:54
by scripts/g0f_pi0_build_valid.py).

Every record must have gpu == "1" and be a finished episode (asserted; the process stops otherwise); the directory
must carry valid_set.json with complete == True, builder g0f_pi0_build_valid.py and the rule string below; 1,500 keys,
equal to the plan. Episode files are opened through the valid directory's symlinks only, and the resolved target
must lie in data/pi0_nominal/campaign3b/ or data/pi0_nominal/campaign3b_gpu1/. The meta of every opened file must say
policy pi0, mode lean, replan 5, chunk_size 50 and carry the record's key.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
NOM = RUN / "data/pi0_nominal"
VALID = NOM / "campaign3b_valid"
RULE = "original GPU-1 episodes + GPU-1 re-runs of GPU-0 keys with identical scene; no GPU-0 episode"
ALLOWED = [NOM / "campaign3b", NOM / "campaign3b_gpu1"]
N_KEYS = 1500


class GPU0Violation(RuntimeError):
    pass


def valid_info() -> dict:
    info = json.loads((VALID / "valid_set.json").read_text())
    if info.get("rule") != RULE or info.get("builder") != "scripts/g0f_pi0_build_valid.py" or not info.get("complete"):
        raise GPU0Violation(f"{VALID} is not a complete valid set of g0f_pi0_build_valid.py")
    return info


def records() -> list[dict]:
    valid_info()
    out = []
    for line in open(VALID / "episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        if str(r.get("gpu")) != "1":
            raise GPU0Violation(f"record {r.get('key')} has gpu={r.get('gpu')!r}")
        if r.get("error") or r.get("success") is None:
            raise GPU0Violation(f"record {r.get('key')} is not a finished episode")
        r["uid"] = r["key"]
        out.append(r)
    keys = [r["key"] for r in out]
    plan = {json.loads(l)["key"] for l in open(VALID / "plan.jsonl") if l.strip()}
    if len(keys) != N_KEYS or len(set(keys)) != N_KEYS or set(keys) != plan:
        raise GPU0Violation(f"{VALID}: {len(keys)} records, {len(set(keys))} keys, plan {len(plan)}")
    return out


def episode_path(rec: dict) -> Path:
    p = VALID / rec["file"]
    real = Path(os.path.realpath(p))
    if not any(str(real).startswith(str(Path(os.path.realpath(a))) + os.sep) for a in ALLOWED):
        raise GPU0Violation(f"{p} resolves to {real}, outside {ALLOWED}")
    return p


def load_episode(rec: dict):
    z = np.load(episode_path(rec), allow_pickle=False)
    m = json.loads(str(z["meta_json"]))
    ok = (m["key"] == rec["key"] and m.get("policy") == "pi0" and m.get("mode") == "lean" and int(m["replan"]) == 5
          and int(m.get("chunk_size", 0)) == 50)
    if not ok:
        z.close()
        raise GPU0Violation(f"file meta of {rec['key']} does not match (key / policy / mode / replan / chunk)")
    return z, m


def check_against_feasibility() -> dict:
    """Record-level comparison with the GPU-1 records counted by scripts/p2_counts.py (campaign3b gpu-1 originals +
    campaign3b_gpu1): same keys, success, T, n_calls, end_reason, sw_id?"""
    def jl(p):
        return [json.loads(l) for l in open(p) if l.strip()]
    a = [r for r in jl(NOM / "campaign3b/episodes.jsonl") if str(r.get("gpu")) == "1" and not r.get("error")]
    b = [r for r in jl(NOM / "campaign3b_gpu1/episodes.jsonl") if not r.get("error")]
    old = {r["key"]: r for r in a + b}
    new = {r["key"]: r for r in records()}
    diff = [k for k in new if k not in old or any(new[k][f] != old[k][f] for f in
                                                  ("success", "T", "n_calls", "end_reason", "gpu", "sw_id", "seed", "init"))]
    return dict(n_valid=len(new), n_feasibility=len(old), same_keys=set(new) == set(old), records_differing=len(diff),
                examples=diff[:5])
