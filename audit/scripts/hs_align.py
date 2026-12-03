"""D1: alignment check of hidden-state episodes vs experiment C's ids.

Usage: python -B scripts/hs_align.py --benchmark B
Checks (a) every id of folds_meta.json maps to a loaded episode with the same task, label, length, instruction
(hs_common.load_benchmark, raises otherwise); (b) against experiment C's own loader (scripts/cv_common.py,
imported read-only): same episode_id per id and identical ActProbe features (probe_features_10[:, [0, 4]]).
Writes results/audit_HS/alignment_<B>.json.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_common as H  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
a = ap.parse_args()
B = a.benchmark
H.setup_paths(B)
import numpy as np  # noqa: E402

index, meta, rep = H.load_benchmark(B)
import cv_common as C  # noqa: E402  (experiment C, read-only)
c_eps, c_emb, c_index, _, _ = C.load_benchmark(B)
assert set(c_index) == set(index)
n_eid_mismatch = sum(c_index[i]["episode_id"] != index[i]["episode_id"] for i in index)
n_feat_mismatch = sum(not np.array_equal(c_index[i]["raw"], index[i]["raw"][:, [0, 4]]) for i in index)
n_len = sum(c_index[i]["length"] != index[i]["length"] or c_index[i]["label"] != index[i]["label"] for i in index)
# folds cover the cohort exactly
fold_report = {}
for f in H.fold_names(B):
    part, fx = H.build_partition(B, f, index)
    fold_report[f] = {g: [len(v), int(sum(e["label"] for e in v))] for g, v in part.items()}
rep.update(benchmark=B, n_episode_id_mismatch_vs_C=n_eid_mismatch, n_feature_mismatch_vs_C=n_feat_mismatch,
           n_len_label_mismatch_vs_C=n_len, folds=fold_report,
           n_tasks=len({e["task_id"] for e in index.values()}),
           hs_T_range=[min(e["length"] for e in index.values()), max(e["length"] for e in index.values())])
rep["mismatches"] = len(rep["mismatches"])
H.HS.mkdir(parents=True, exist_ok=True)
(H.HS / f"alignment_{B}.json").write_text(json.dumps(rep, indent=1) + "\n")
print(json.dumps({k: v for k, v in rep.items() if k != "folds"}, indent=1))
assert n_eid_mismatch == 0 and n_feat_mismatch == 0 and n_len == 0
print("ALIGNMENT OK")
