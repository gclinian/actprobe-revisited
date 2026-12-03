"""Data / partition inventory for one ActProbe benchmark, using the repo's own loaders.

Usage: python -B scripts/inventory_data.py <benchmark>   (writes results/inventory/<benchmark>.json)
Loads exactly the cohort that scripts/reproduce_table1.py evaluates (incl. openvla subsample).
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
bm = sys.argv[1]
sys.path[:0] = [str(REPO / "benchmarks" / bm / "code"), str(REPO)]
from lib import data, splits  # noqa: E402

cfg = json.loads((REPO / "configs/table1.json").read_text())["benchmarks"][bm]


def lstats(xs):
    if not xs:
        return None
    a = np.asarray(xs)
    return dict(n=int(len(a)), min=int(a.min()), p25=float(np.percentile(a, 25)), median=float(np.median(a)),
                mean=round(float(a.mean()), 2), p75=float(np.percentile(a, 75)), max=int(a.max()))


out = {"benchmark": bm}
eps = data.load_metrics_logs()
for task, items in eps.items():  # same as reproduce_table1.py: ids assigned BEFORE subsampling
    for i, ep in enumerate(items):
        ep["audit_id"] = f"{task}/loader_row_{i}"
if bm == "openvla_libero":
    out["raw_before_subsample"] = {
        "per_task_n": {t: len(v) for t, v in eps.items()},
        "per_task_fail": {t: sum(e["label"] for e in v) for t, v in eps.items()},
        "len_success": lstats([e["length"] for v in eps.values() for e in v if e["label"] == 0]),
        "len_failure": lstats([e["length"] for v in eps.values() for e in v if e["label"] == 1]),
    }
    eps = data.subsample_50eps(eps, seed=42)

allep = [e for v in eps.values() for e in v]
out["n_tasks"] = len(eps)
out["n_episodes"] = len(allep)
out["n_fail"] = int(sum(e["label"] for e in allep))
out["success_rate"] = round(1 - out["n_fail"] / len(allep), 4)
out["n_features_raw"] = int(allep[0]["raw"].shape[1])
pt = {}
for t, v in eps.items():
    ls = [e["length"] for e in v if e["label"] == 0]
    lf = [e["length"] for e in v if e["label"] == 1]
    mx = max(e["length"] for e in v)
    pt[t] = dict(n=len(v), n_succ=len(ls), n_fail=len(lf), succ_rate=round(len(ls) / len(v), 3),
                 max_len=mx, fail_at_max=sum(1 for x in lf if x == mx),
                 succ_len=lstats(ls), fail_len=lstats(lf))
out["per_task"] = pt
out["len_success"] = lstats([e["length"] for e in allep if e["label"] == 0])
out["len_failure"] = lstats([e["length"] for e in allep if e["label"] == 1])
out["len_failure_counts_top"] = Counter(e["length"] for e in allep if e["label"] == 1).most_common(8)
out["len_success_counts_top"] = Counter(e["length"] for e in allep if e["label"] == 0).most_common(5)
# trailing-zero padding check on the 2 paper features
from lib.methods import actprobe  # noqa: E402
idx = actprobe.PAPER_FEAT_IDX if hasattr(actprobe, "PAPER_FEAT_IDX") else data.PAPER_FEAT_IDX
out["paper_feat_idx"] = list(map(int, idx))
out["paper_feat_names"] = [data.METRIC_KEYS[i] for i in idx]
z_tail = sum(1 for e in allep if np.all(e["raw"][-1, idx] == 0))
out["episodes_with_last_step_both_feats_zero"] = z_tail
out["first_step_tce_zero_frac"] = round(float(np.mean([e["raw"][0, idx[1]] == 0 for e in allep])), 3)
if bm.startswith("pi05_"):
    out["n_unique_instructions"] = len({e["instruction"] for e in allep})
    out["instructions_per_task"] = {t: len({e["instruction"] for e in v}) for t, v in eps.items()}

# ---- partitions
index = {e["audit_id"]: e for e in allep}
parts = []
for run in cfg["runs"]:
    P = json.loads((REPO / run["partition"]).read_text())
    rec = dict(split=run["split"], run=run["id"], reference_auc=run["reference_auc"])
    for g in ["train", "val", "test"]:
        es = [index[i] for i in P[g]]
        rec[g] = dict(n=len(es), n_fail=sum(e["label"] for e in es), n_succ=sum(1 - e["label"] for e in es),
                      tasks=sorted({e["task_id"] for e in es}) if g == "test" and run["split"] == "unseen" else len({e["task_id"] for e in es}))
    test = [index[i] for i in P["test"]]
    tmax = defaultdict(int)
    for e in test:
        tmax[e["task_id"]] = max(tmax[e["task_id"]], e["length"])
    cuts = [min(e["length"], math.ceil(.25 * tmax[e["task_id"]])) for e in test]
    rec["taskmax_cutoff_steps"] = lstats(cuts)
    rec["test_task_max_vs_cohort_max"] = {t: [tmax[t], pt[t]["max_len"]] for t in sorted(tmax)}
    rec["frac_test_eps_shorter_than_cutoff_target"] = round(float(np.mean(
        [e["length"] < math.ceil(.25 * tmax[e["task_id"]]) for e in test])), 3)
    # does the fixed partition equal the repo's seeded split function for some seed?
    match = None
    sub = {t: [e for e in v] for t, v in eps.items()}
    for seed in list(range(0, 10)) + [42, 123, 1234, 2024, 2025, 2026]:
        try:
            sp = splits.split_allseen(sub, seed) if run["split"] == "allseen" else splits.split_unseen(sub, seed)
        except NotImplementedError:
            break
        if all(sorted(e["audit_id"] for e in sp[g]) == sorted(P[g]) for g in ["train", "val", "test"]):
            match = seed
            break
        if run["split"] == "unseen" and sorted({e["task_id"] for e in sp["test"]}) == sorted({e["task_id"] for e in test}) and match is None:
            rec.setdefault("unseen_task_set_matches_split_seed", seed)
    rec["matches_repo_split_fn_seed"] = match
    parts.append(rec)
out["partitions"] = parts
dst = RUN / "results/inventory" / f"{bm}.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print(json.dumps({k: out[k] for k in ["benchmark", "n_tasks", "n_episodes", "n_fail", "success_rate",
                                       "len_success", "len_failure", "len_failure_counts_top"]}, default=str))
for r in parts:
    print(r["split"], r["run"], "train", r["train"], "val", r["val"], "test", r["test"],
          "cut", r["taskmax_cutoff_steps"], "seedmatch", r["matches_repo_split_fn_seed"],
          "unseen_taskset_seed", r.get("unseen_task_set_matches_split_seed"))
