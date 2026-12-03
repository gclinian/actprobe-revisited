"""[exp-M0] Build the screening data cache of one benchmark (one process per benchmark: each has its own `lib`).

Loads the released data exactly as experiment C did (scripts/cv_common.load_benchmark: same loader, same audit ids,
same OpenVLA subsample, same cohort/sha checks) and stores, per episode: audit_id, task_id, label, length, the
paper's two per-call features ("raw" = [ACM, TCE] as cv_train.py fed them), all released per-call features
("raw10" / OpenVLA "raw_full"), the instruction-embedding key; plus the embedding vectors of all keys.
Asserts that every episode id of results/audit_CV/folds/<B>/folds_meta.json is present with the same label/length.

Usage: CUDA_VISIBLE_DEVICES="" python -B scripts/m_build_cache.py --benchmark B
Out:   scratch/m0/cache/<B>.pkl
"""
import argparse
import json
import os
import pickle
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
a = ap.parse_args()
B = a.benchmark
C.setup_paths(B)
import numpy as np  # noqa: E402

episodes, embeddings, index, EMB_KEY, setting = C.load_benchmark(B)
full_key = "raw_full" if B == "openvla_libero" else "raw10"
meta = json.loads((C.RUN / "results/audit_CV/folds" / B / "folds_meta.json").read_text())
assert set(meta["episodes"]) == set(index), "cache ids differ from folds_meta"
eps = {}
for i in sorted(index):
    e = index[i]
    m = meta["episodes"][i]
    assert m["task"] == e["task_id"] and int(m["label"]) == int(e["label"]) and int(m["length"]) == int(e["length"])
    assert str(EMB_KEY(e)) == m["emb_key"]
    r2 = np.asarray(e["raw"], dtype=np.float32)
    ra = np.asarray(e[full_key], dtype=np.float32)
    assert r2.shape == (e["length"], 2) and ra.shape[0] == e["length"]
    eps[i] = dict(audit_id=i, task_id=e["task_id"], label=int(e["label"]), length=int(e["length"]),
                  raw2=r2, rawall=ra, emb_key=str(EMB_KEY(e)))
nall = {v["rawall"].shape[1] for v in eps.values()}
assert len(nall) == 1
keys = sorted({v["emb_key"] for v in eps.values()})
emb = {k: np.asarray(embeddings[k], dtype=np.float32) for k in keys}
out = C.RUN / "scratch/m0/cache" / f"{B}.pkl"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "wb") as f:
    pickle.dump(dict(benchmark=B, episodes=eps, emb=emb, full_key=full_key, n_all=nall.pop(),
                     cohort_T_g=meta["cohort_T_g"], emb_key_name=meta["emb_key"]), f, protocol=4)
print(B, len(eps), "episodes", len(keys), "embedding keys ->", out)
