"""Paths and campaign-record helpers shared by the scripts/own_*.py pipeline."""
from __future__ import annotations

import json
import os
from pathlib import Path

RUN_DIR = Path(os.environ.get("RUN_DIR", Path(__file__).resolve().parents[2]))
CAMPAIGN = RUN_DIR / "data/smolvla_nominal/campaign1"
OUT = RUN_DIR / "results/own"
DATASET = OUT / "dataset_v1"
REPLAY = OUT / "replay_v1"      # per-episode replay arrays (predicates, joints, fixture contacts, ...)
TIMELINE = OUT / "timeline_v1"  # per-episode event timelines (json)
BENCH_ORDER = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
REPLAN = 10
HORIZON = 50


def read_records(campaign: Path = CAMPAIGN) -> tuple[list[dict], list[dict]]:
    """Finished episodes of the campaign (last record per key wins) and crashed ones.
    Lines that do not parse (a line being written right now) are skipped."""
    p = Path(campaign) / "episodes.jsonl"
    recs = {}
    if p.exists():
        with open(p) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                recs[r["key"]] = r
    ok = [r for r in recs.values() if not r.get("error") and r.get("success") is not None and r.get("file")]
    bad = [r for r in recs.values() if r.get("error") or r.get("success") is None]
    return ok, bad


def stem(rec_or_file) -> str:
    f = rec_or_file["file"] if isinstance(rec_or_file, dict) else str(rec_or_file)
    return Path(f).name[:-4]


def task_short(task: str) -> str:
    return task.split("/", 1)[-1]


def atomic_write_text(path: Path, text: str):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)
