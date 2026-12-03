"""G3: level-0 references on SAFE's own pi0-FAST LIBERO-10 rollouts, computed THROUGH SAFE's own split and metric
functions (data/openvla.py:split_rollouts, utils/metrics.py:eval_scores_roc_prc).
Usage: python -I -B safeown_g3.py <data_dir> <out_json>"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import load_meta_rollouts, safe_split, safe_falert  # noqa
import safeown_splits_metrics as mine  # noqa

data_dir, out_json = sys.argv[1], sys.argv[2]
meta, rolls = load_meta_rollouts(data_dir)
for i, m in enumerate(meta):
    m["_i"] = i
fr_all = {t: np.mean([1 - r.episode_success for r in rolls if r.task_id == t]) for t in range(10)}


def pairs(rs):
    nf = sum(1 - r.episode_success for r in rs); ns = len(rs) - nf
    w = 0
    for t in {r.task_id for r in rs}:
        f = sum(1 - r.episode_success for r in rs if r.task_id == t); s = sum(r.episode_success for r in rs if r.task_id == t)
        w += f * s
    return {"n": len(rs), "n_fail": int(nf), "n_pairs": int(nf * ns), "n_pairs_within_task": int(w),
            "share_within": w / (nf * ns), "share_cross": 1 - w / (nf * ns)}


def metrics(rbs, sbs, name):
    lg = safe_falert(rbs, sbs, name)
    out = {}
    for sp in rbs:
        out[sp] = {"falert_early": lg[f"falert_early_roc_auc/{name}_{sp}"],
                   "falert_end": lg[f"falert_end_roc_auc/{name}_{sp}"],
                   "falert_early_taskwise_mean": lg[f"falert_early_roc_auc_taskwise/{name}_{sp}"],
                   **{f"tq{q}": lg[f"roc_auc/{name}_{sp}_tq{q}"] for q in [0.25, 0.5, 0.75, 1.0]}}
    return out


res = {"per_task_failure_rate": {t: float(fr_all[t]) for t in range(10)},
       "task_min_step": {t: int(next(r.task_min_step for r in rolls if r.task_id == t)) for t in range(10)},
       "all500": {}, "seeds": {}}
# whole set (in-sample)
A = {"all": rolls}
res["all500"]["pairs"] = pairs(rolls)
res["all500"]["oracle_task_rate"] = metrics(A, {"all": [np.full(len(r.hidden_states), fr_all[r.task_id]) for r in rolls]}, "oracle")["all"]
res["all500"]["step_index"] = metrics(A, {"all": [np.arange(len(r.hidden_states), dtype=float) for r in rolls]}, "step")["all"]
for seed in [0, 1, 2]:
    sp = safe_split(rolls, seed)
    # cross-check with reimplementation
    _, _, tr_m, vs_m, vu_m = mine.split(meta, seed, 0.3, 0.6)
    same = ([int(r.mp4_path) for r in sp["train"]] == [m["_i"] for m in tr_m] and
            [int(r.mp4_path) for r in sp["val_seen"]] == [m["_i"] for m in vs_m] and
            [int(r.mp4_path) for r in sp["val_unseen"]] == [m["_i"] for m in vu_m])
    seen = sorted({r.task_id for r in sp["train"]}); unseen = sorted({r.task_id for r in sp["val_unseen"]})
    trfr = {t: np.mean([1 - r.episode_success for r in sp["train"] if r.task_id == t]) for t in seen}
    d = {"split_identical_to_reimplementation": same, "seen_tasks": seen, "unseen_tasks": unseen,
         "counts": {k: pairs(v) for k, v in sp.items()},
         "train_failure_rate_per_task": {t: float(v) for t, v in trfr.items()}}
    ev = {k: sp[k] for k in ["val_seen", "val_unseen"]}
    d["task_prior_train"] = metrics({"val_seen": sp["val_seen"]},
                                    {"val_seen": [np.full(len(r.hidden_states), trfr[r.task_id]) for r in sp["val_seen"]]}, "prior")
    d["oracle_all500_rate"] = metrics(ev, {k: [np.full(len(r.hidden_states), fr_all[r.task_id]) for r in v] for k, v in ev.items()}, "oracle")
    evfr = {k: {t: np.mean([1 - r.episode_success for r in v if r.task_id == t]) for t in {r.task_id for r in v}} for k, v in ev.items()}
    d["oracle_evalsplit_rate"] = metrics(ev, {k: [np.full(len(r.hidden_states), evfr[k][r.task_id]) for r in v] for k, v in ev.items()}, "oracle2")
    d["step_index"] = metrics(ev, {k: [np.arange(len(r.hidden_states), dtype=float) for r in v] for k, v in ev.items()}, "step")
    res["seeds"][seed] = d


def ms(vals):
    v = np.asarray(vals, float); return [float(np.mean(v)), float(np.std(v, ddof=1))]


S = res["seeds"]
res["summary"] = {
    "task_prior_train_val_seen_falert_early": ms([S[s]["task_prior_train"]["val_seen"]["falert_early"] for s in S]),
    "oracle_all500_val_seen": ms([S[s]["oracle_all500_rate"]["val_seen"]["falert_early"] for s in S]),
    "oracle_all500_val_unseen": ms([S[s]["oracle_all500_rate"]["val_unseen"]["falert_early"] for s in S]),
    "oracle_evalsplit_val_seen": ms([S[s]["oracle_evalsplit_rate"]["val_seen"]["falert_early"] for s in S]),
    "oracle_evalsplit_val_unseen": ms([S[s]["oracle_evalsplit_rate"]["val_unseen"]["falert_early"] for s in S]),
    "share_within_val_seen": ms([S[s]["counts"]["val_seen"]["share_within"] for s in S]),
    "share_within_val_unseen": ms([S[s]["counts"]["val_unseen"]["share_within"] for s in S]),
    **{f"step_index_{sp}_{k}": ms([S[s]["step_index"][sp][k] for s in S]) for sp in ["val_seen", "val_unseen"]
       for k in ["falert_early", "falert_end", "tq0.25", "tq0.5", "tq0.75", "tq1.0"]},
}
json.dump(res, open(out_json, "w"), indent=1, default=float)
print(json.dumps(res["summary"], indent=1))
print("all500:", json.dumps(res["all500"], indent=1))
for s in S:
    print(s, S[s]["split_identical_to_reimplementation"], S[s]["seen_tasks"], S[s]["unseen_tasks"],
          {k: (v["n"], v["n_fail"], v["n_pairs"], round(v["share_within"], 3)) for k, v in S[s]["counts"].items()},
          "prior", round(S[s]["task_prior_train"]["val_seen"]["falert_early"], 4))
