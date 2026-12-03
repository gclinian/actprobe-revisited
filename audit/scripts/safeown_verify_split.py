"""Verify scripts/safeown_splits_metrics.py:split against SAFE's own code
(failure_prob/data/openvla.py:split_rollouts + data/utils.py:split_rollouts_by_seen_unseen),
imported from third_party/SAFE with hydra/omegaconf stubbed (only the config dataclasses need them).
Runs on the reduced meta.jsonl (no archive content is executed).
Usage: python -I safeown_verify_split.py <data_dir>
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json, os, sys, types
from dataclasses import dataclass

RUN = _AUDIT_ROOT
sys.path.insert(0, os.path.join(RUN, "scripts"))
sys.path.insert(1, os.path.join(RUN, "third_party/SAFE"))

# --- stub failure_prob.conf (needs hydra/omegaconf; only the Config type annotation is used by the split code)
import failure_prob  # noqa: E402  (empty package __init__)
_conf = types.ModuleType("failure_prob.conf")
class Config:  # noqa
    pass
_conf.Config = Config
sys.modules["failure_prob.conf"] = _conf

import torch
from failure_prob.data.utils import Rollout
from failure_prob.data.openvla import split_rollouts as safe_split
from failure_prob.utils.random import seed_everything
import safeown_splits_metrics as mine

data_dir = sys.argv[1]
meta = [json.loads(l) for l in open(os.path.join(data_dir, "meta.jsonl"))]
for i, r in enumerate(meta):
    r["_i"] = i
rolls = []
for i, r in enumerate(meta):
    ro = Rollout(hidden_states=torch.zeros(r["n_calls"], 1), task_suite_name="x", task_id=r["task_id"],
                 task_description="", episode_idx=r["episode_idx"], episode_success=r["episode_success"], mp4_path="")
    ro._i = i
    rolls.append(ro)
cfg = types.SimpleNamespace(dataset=types.SimpleNamespace(unseen_task_ratio=0.3, seen_train_ratio=0.6, data_path_unseen=None))
ok = True
for seed in [0, 1, 2]:
    seed_everything(seed)
    s = safe_split(cfg, rolls)
    seen_m, unseen_m, tr_m, vs_m, vu_m = mine.split(meta, seed, 0.3, 0.6)
    same = ([r._i for r in s["train"]] == [r["_i"] for r in tr_m] and
            [r._i for r in s["val_seen"]] == [r["_i"] for r in vs_m] and
            [r._i for r in s["val_unseen"]] == [r["_i"] for r in vu_m])
    print(f"seed {seed}: SAFE code train/val_seen/val_unseen = {len(s['train'])}/{len(s['val_seen'])}/{len(s['val_unseen'])}; identical to reimplementation: {same}")
    ok &= same
print("ALL IDENTICAL" if ok else "MISMATCH")
