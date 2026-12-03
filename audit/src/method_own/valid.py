"""[exp-E3] The only reader of rollout records: data/smolvla_nominal/campaign1_valid and campaign2_valid.

Every record must have gpu == "1" (asserted, the process stops otherwise); the directory must be a valid set built by
scripts/g0s_build_valid.py (valid_set.json present, rule string checked). Episode files are opened through the valid
directory's symlinks only, and the resolved target must lie in <campaign>/ or <campaign>_gpu1/ (never another
campaign directory). The original campaign directories are never listed or read directly.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
NOM = RUN / "data/smolvla_nominal"
VALID = {1: NOM / "campaign1_valid", 2: NOM / "campaign2_valid"}
RULE = "original GPU-1 episodes + GPU-1 re-runs of GPU-0 keys with identical scene; no GPU-0 episode"


class GPU0Violation(RuntimeError):
    pass


def valid_info(camp: int) -> dict:
    p = VALID[camp] / "valid_set.json"
    info = json.loads(p.read_text())
    if info.get("rule") != RULE or info.get("builder") != "scripts/g0s_build_valid.py":
        raise GPU0Violation(f"{p} is not a valid set built by g0s_build_valid.py")
    return info


def records(camp: int) -> list[dict]:
    """All records of the valid set (asserted gpu == '1'); adds campaign and uid (= episode key)."""
    valid_info(camp)
    out = []
    with open(VALID[camp] / "episodes.jsonl") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if str(r.get("gpu")) != "1":
                raise GPU0Violation(f"record {r.get('key')} in {VALID[camp]} has gpu={r.get('gpu')!r}")
            if r.get("error") or r.get("success") is None:
                raise GPU0Violation(f"record {r.get('key')} in {VALID[camp]} is not a finished episode")
            r["campaign"] = camp
            r["uid"] = r["key"]
            out.append(r)
    keys = [r["key"] for r in out]
    assert len(keys) == len(set(keys)), f"duplicate keys in {VALID[camp]}"
    return out


def episode_path(rec: dict) -> Path:
    camp = int(rec["campaign"])
    p = VALID[camp] / rec["file"]
    real = Path(os.path.realpath(p))
    allowed = [Path(os.path.realpath(NOM / f"campaign{camp}")), Path(os.path.realpath(NOM / f"campaign{camp}_gpu1"))]
    if not any(str(real).startswith(str(a) + os.sep) for a in allowed):
        raise GPU0Violation(f"{p} resolves to {real}, outside {allowed}")
    src = rec.get("source_dir", "")
    if not str(real).startswith(str(Path(os.path.realpath(RUN / src))) + os.sep):
        raise GPU0Violation(f"{p} resolves to {real}, but the record says source_dir={src}")
    return p


def load_episode(rec: dict):
    """np.load of the episode file (context manager); checks the file's own key."""
    z = np.load(episode_path(rec), allow_pickle=False)
    m = json.loads(str(z["meta_json"]))
    if m["key"] != rec["key"]:
        z.close()
        raise GPU0Violation(f"file key {m['key']} != record key {rec['key']}")
    return z
