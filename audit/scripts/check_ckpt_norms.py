"""Do the bundled checkpoints' norm_mean/std equal fit_norm() on the released train partitions?"""
import json, sys
from pathlib import Path
import numpy as np, torch
RUN = Path(__file__).resolve().parents[1]; REPO = RUN / "third_party/actprobe"; bm = sys.argv[1]
sys.path[:0] = [str(REPO / "benchmarks" / bm / "code"), str(REPO)]
from lib import data, splits
from lib.methods import actprobe
cfg = json.loads((REPO / "configs/table1.json").read_text())["benchmarks"][bm]
eps = data.load_metrics_logs()
for t, v in eps.items():
    for i, e in enumerate(v): e["audit_id"] = f"{t}/loader_row_{i}"
if bm == "openvla_libero": eps = data.subsample_50eps(eps, seed=42)
eps = actprobe.subset_2feat(eps); idx = {e["audit_id"]: e for v in eps.values() for e in v}
for r in cfg["runs"]:
    P = json.loads((REPO / r["partition"]).read_text())
    m, s = splits.fit_norm([idx[i] for i in P["train"]], key="raw")
    ck = torch.load(REPO / r["checkpoint"], map_location="cpu", weights_only=True)
    cm, cs = np.array(ck["norm_mean"]), np.array(ck["norm_std"])
    print(bm, r["split"], r["id"], "max|dmean|=%.2e max|dstd|=%.2e" % (abs(m - cm).max(), abs(s - cs).max()), "match" if np.allclose(m, cm, rtol=1e-4) and np.allclose(s, cs, rtol=1e-4) else "MISMATCH")
