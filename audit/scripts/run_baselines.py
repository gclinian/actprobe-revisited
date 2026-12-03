"""Training-free baselines on the released fixed Table-1 partitions, scored with the runner's taskmax metric.

- STAC-Single (repo lib/methods/stac.py, variant 'cumsum' = paper version; 'perstep' = ablation)
- Cosine k-NN (repo lib/methods/cosine_knn.py; needs hidden states -> only pi05_* benchmarks ship them)

Usage: python -B scripts/run_baselines.py <benchmark>   -> results/baselines/<benchmark>.json
"""
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
bm = sys.argv[1]
sys.path[:0] = [str(REPO / "benchmarks" / bm / "code"), str(REPO), str(REPO / "scripts")]
from lib import data, splits  # noqa: E402
try:
    from lib.methods import stac  # noqa: E402
except ImportError:  # openvla_libero ships no stac.py -> same formula as the other benchmarks' stac.py
    class stac:  # noqa: N801
        @staticmethod
        def score_episodes(episodes, variant="cumsum"):
            j = data.METRIC_KEYS.index("chunk_mse")
            f = np.cumsum if variant == "cumsum" else (lambda x: x)
            return [dict(scores=f(e["raw"][:, j].astype(np.float32)), label=e["label"], length=e["length"],
                         task_id=e["task_id"]) for e in episodes]
from _table1_core import score  # noqa: E402

cfg = json.loads((REPO / "configs/table1.json").read_text())["benchmarks"][bm]


def load(fn):
    eps = fn()
    for task, items in eps.items():
        for i, ep in enumerate(items):
            ep["audit_id"] = f"{task}/loader_row_{i}"
    if bm == "openvla_libero":
        eps = data.subsample_50eps(eps, seed=42)
    assert {k: len(v) for k, v in eps.items()} == cfg["cohort_per_task"]
    return {e["audit_id"]: e for v in eps.values() for e in v}


idx = load(data.load_metrics_logs)
hs = load(data.load_hs_meanpool) if bm.startswith("pi05_") else None
if hs is not None:
    from lib.methods import cosine_knn  # noqa: E402
rows = []
for run in cfg["runs"]:
    P = json.loads((REPO / run["partition"]).read_text())
    test = [idx[i] for i in P["test"]]
    row = dict(split=run["split"], run=run["id"], n_test=len(test),
               n_fail=sum(e["label"] for e in test))
    for variant in ["cumsum", "perstep"]:
        row[f"stac_{variant}"] = score(stac.score_episodes(test, variant=variant))[0]
    if hs is not None:
        tr = [dict(hs[i]) for i in P["train"]]
        te = [dict(hs[i]) for i in P["test"]]
        assert [e["label"] for e in te] == [e["label"] for e in test]
        nm, ns = splits.fit_norm(tr, key="raw_hs")
        splits.apply_norm(tr, nm, ns, "raw_hs", "normed_hs")
        splits.apply_norm(te, nm, ns, "raw_hs", "normed_hs")
        row["cosine_knn"] = score(cosine_knn.score_episodes(tr, te))[0]
    rows.append(row)
    print(json.dumps(row), flush=True)
dst = RUN / "results/baselines" / f"{bm}.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(rows, indent=1))
