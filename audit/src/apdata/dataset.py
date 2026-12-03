"""Loader for results/own/dataset_v1 (built by scripts/own_build_dataset.py).

    from apdata.dataset import load
    ds = load()                      # all suites present; embeddings memory-mapped
    ds.eps                           # pandas DataFrame, one row per episode (+ call_lo/call_hi/step_lo/step_hi)
    ds.calls["tce_n"]                # per-call arrays concatenated over suites, rows ds.eps.call_lo:call_hi
    ds.emb                           # (n_calls, 3, 960) float16 (np.memmap per suite, concatenated lazily)
    ds.steps["libero_10"]["obj_pos"] # per-step arrays per suite (object columns differ by suite)
    ds.episode_calls(i, "tce_n")     # helper
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from apdata.common import BENCH_ORDER, DATASET


@dataclass
class Dataset:
    eps: "object"
    calls: dict
    steps: dict
    emb_parts: list = field(default_factory=list)
    manifest: dict = field(default_factory=dict)

    @property
    def emb(self):
        if len(self.emb_parts) == 1:
            return self.emb_parts[0]
        return np.concatenate(self.emb_parts)

    def episode_calls(self, i: int, name: str):
        r = self.eps.iloc[i]
        return self.calls[name][r.call_lo:r.call_hi]

    def episode_steps(self, i: int, name: str):
        r = self.eps.iloc[i]
        return self.steps[r.bench][name][r.step_lo_suite:r.step_hi_suite]


def load(root: Path = DATASET, benches=None, emb: bool = True) -> Dataset:
    import pandas as pd

    root = Path(root)
    man = json.loads((root / "manifest.json").read_text())
    benches = [b for b in BENCH_ORDER if b in man["suites"]] if benches is None else list(benches)
    tabs, calls, steps, embs = [], {}, {}, []
    off = 0
    for b in benches:
        z = np.load(root / f"{b}.npz", allow_pickle=False)
        E = len(z["ep_key"])
        df = pd.DataFrame(dict(
            key=z["ep_key"], bench=b, task=z["ep_task"], task_id=z["ep_task_id"], instruction=z["ep_instruction"],
            seed=z["ep_seed"], init=z["ep_init"], success=z["ep_success"], T=z["ep_T"], n_calls=z["ep_n_calls"],
            max_steps=z["ep_max_steps"], n_obj=z["ep_n_obj"]))
        df["goal"] = [json.loads(s) for s in z["ep_goal_json"]]
        df["objects"] = [[o for o in row if o] for row in z["ep_objects"]]
        co, so = z["call_off"], z["step_off"]
        df["call_lo"] = co[:-1] + off
        df["call_hi"] = co[1:] + off
        df["step_lo_suite"] = so[:-1]
        df["step_hi_suite"] = so[1:]
        off += int(co[-1])
        tabs.append(df)
        for k in z.files:
            if k.startswith("c_"):
                calls.setdefault(k[2:], []).append(z[k])
        steps[b] = {k[2:]: z[k] for k in z.files if k.startswith("s_")}
        if emb:
            embs.append(np.load(root / f"{b}_emb_req.npy", mmap_mode="r"))
        assert E == len(df)
    eps = pd.concat(tabs, ignore_index=True)
    calls = {k: np.concatenate(v) for k, v in calls.items()}
    return Dataset(eps=eps, calls=calls, steps=steps, emb_parts=embs, manifest=man)
