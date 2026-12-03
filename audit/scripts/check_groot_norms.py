"""Try to find which training set produced the GR00T bundled ckpts' norm stats."""
import json, sys
from pathlib import Path
import numpy as np, torch
RUN = Path(__file__).resolve().parents[1]; REPO = RUN / "third_party/actprobe"; bm = "groot_robocasa"
sys.path[:0] = [str(REPO / "benchmarks" / bm / "code"), str(REPO)]
from lib import data, splits
from lib.methods import actprobe
cfg = json.loads((REPO / "configs/table1.json").read_text())["benchmarks"][bm]
eps = data.load_metrics_logs()
for t, v in eps.items():
    for i, e in enumerate(v): e["audit_id"] = f"{t}/loader_row_{i}"
eps = actprobe.subset_2feat(eps); idx = {e["audit_id"]: e for v in eps.values() for e in v}
def d(m, s, cm, cs): return max(abs(m - cm).max() / abs(cm).max(), abs(s - cs).max() / abs(cs).max())
for r in cfg["runs"]:
    P = json.loads((REPO / r["partition"]).read_text())
    ck = torch.load(REPO / r["checkpoint"], map_location="cpu", weights_only=True)
    cm, cs = np.array(ck["norm_mean"]), np.array(ck["norm_std"])
    cands = {"train": P["train"], "train+val": P["train"] + P["val"], "all": list(idx), "test": P["test"]}
    res = {k: d(*splits.fit_norm([idx[i] for i in v], key="raw"), cm, cs) for k, v in cands.items()}
    best = None
    for seed in range(50):
        sp = splits.split_allseen(eps, seed) if r["split"] == "allseen" else splits.split_unseen(eps, seed)
        x = d(*splits.fit_norm(sp["train"], key="raw"), cm, cs)
        if best is None or x < best[1]: best = (seed, x)
    print(r["split"], r["id"], {k: "%.1e" % v for k, v in res.items()}, "best split-fn seed in 0..49:", best[0], "%.1e" % best[1])
