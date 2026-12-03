"""[exp-M1] Hidden-state cache for the development screen (protocol v3) of Q44 (c): the release's mean-pooled per-call
hidden states (raw_hs, 1024-d; loaded exactly as scripts/hs_train.py does, via scripts/hs_common.load_benchmark with
the release's sha256 check and the alignment check against the audit's folds_meta) of the UNLOCKED episodes only.

The set of episodes kept = the episodes of scratch/m0/cache_v3/<B>.pkl (the v3 development cache, which holds the
unlocked episodes only); every kept id is asserted not to be in its locked_ids, and lengths / labels / tasks are
asserted equal to the v3 cache. Hidden states of locked episodes are dropped right after loading and never written.
One process per benchmark (each release benchmark has its own package `lib`).

  python -B scripts/m1_build_hs_cache.py --benchmark pi05_robocasa
Out: scratch/m1/hs_cache_v3/<B>.pkl = {"hs": {audit_id: float32 (L, 1024)}, "n_kept", "n_dropped_locked"}
"""
import argparse
import os
import pickle
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import hs_common as H  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True, choices=H.BENCHMARKS)
a = ap.parse_args()
B = a.benchmark
H.setup_paths(B)
import numpy as np  # noqa: E402

with open(RUN / "scratch/m0/cache_v3" / f"{B}.pkl", "rb") as f:
    c3 = pickle.load(f)
keep = c3["episodes"]
locked = set(c3["locked_ids"])
assert not (set(keep) & locked)
index, meta, rep = H.load_benchmark(B)
hs, dropped = {}, 0
for aid, ep in index.items():
    if aid not in keep:
        assert aid in locked, aid
        dropped += 1
        continue
    e3 = keep[aid]
    assert (e3["task_id"], int(e3["label"]), int(e3["length"])) == (ep["task_id"], int(ep["label"]), int(ep["length"])), aid
    x = np.asarray(ep["raw_hs"], np.float32)
    assert x.shape == (e3["length"], 1024) and np.isfinite(x).all(), aid
    hs[aid] = x
del index
assert set(hs) == set(keep), (len(hs), len(keep))
out = RUN / "scratch/m1/hs_cache_v3"
out.mkdir(parents=True, exist_ok=True)
with open(out / f"{B}.pkl", "wb") as f:
    pickle.dump(dict(hs=hs, n_kept=len(hs), n_dropped_locked=dropped, alignment=dict(n_loaded=rep["n_loaded"])), f, protocol=4)
print(f"{B}: kept {len(hs)} unlocked episodes, dropped {dropped} locked; {sum(v.shape[0] for v in hs.values())} calls")
