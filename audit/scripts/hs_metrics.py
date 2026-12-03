"""D3: metrics for experiment D (pure function of results/audit_HS/runs), definitions = experiment C's
scripts/cv_metrics.py (primitives imported from scripts/cv_lib.py).

Pairs only within one test fold and one seed (or the seed ensemble / a deterministic detector); AUROC over folds
= sum U / sum pairs (ties 0.5). Windows q005..q100 (c = min(L, ceil(q T_g)), cohort T_g), first_call (c = 1),
official_q25 (test-fold T_g). Subsets all / atrisk (L >= ceil(q T_g)). Poolings: pooled (raw scores); within
(same-task pairs; neural probe scores snapped with TIE_TOL = 1e-6 as C does, other detectors raw); within_exact
(raw scores, all detectors); within_tol (snapped, all detectors -- sensitivity only).
Sanity: (a) task_prior / step_index RUN == 0.5 exactly; (b) scores permuted within (fold, task) -> RUN ~ 0.5;
(c) cross-check vs experiment C: per-step task_prior / stac_cumsum scores vs results/audit_CV/baselines and the
resulting AUROCs (and C's metrics_summary.csv if present).
Usage: python -B scripts/hs_metrics.py
Out: results/audit_HS/metrics_long.csv (per fold + fold=ALL), metrics_summary.csv, sanity.json
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_lib as L  # noqa: E402
CL = L.CL


def agg_add(a, st):
    for k in ["u_pooled", "p_pooled", "u_within", "p_within", "u_within_exact", "u_within_tol", "n_fail", "n_succ"]:
        a[k] = a.get(k, 0) + st[k]
    a["n_folds"] = a.get("n_folds", 0) + 1
    a["n_task_folds_within"] = a.get("n_task_folds_within", 0) + st["n_tasks_within"]
    a.setdefault("tw", set()).update(st["tasks_within"])
    a.setdefault("ta", set()).update(st["tasks"])


def stats(v, y, tasks, det):
    vs = CL.snap(v)
    st = CL.fold_stats(v, vs if L.snapped(det) else v, y, tasks)
    st_tol = CL.fold_stats(v, vs, y, tasks)
    st["u_within_tol"] = st_tol["u_within"]
    st.update(n_fail=int(y.sum()), n_succ=int((1 - y).sum()), tasks=set(tasks.tolist()))
    return st


def rows_for(b, prot, det, seed, w, sub, fold, st):
    out = []
    for name, uk in [("pooled", "u_pooled"), ("within", "u_within"), ("within_exact", "u_within_exact"),
                     ("within_tol", "u_within_tol")]:
        pk = "p_pooled" if name == "pooled" else "p_within"
        p = st[pk]
        out.append(dict(benchmark=b, protocol=prot, detector=det, seed=seed, window=w, subset=sub, pooling=name,
                        fold=fold, auroc=st[uk] / p if p else float("nan"), U=st[uk], n_pairs=p,
                        n_pooled_pairs=st["p_pooled"], n_within_pairs=st["p_within"],
                        n_tasks=len(st["ta"]) if "ta" in st else len(st["tasks"]),
                        n_tasks_within=len(st["tw"]) if "tw" in st else st["n_tasks_within"],
                        n_fail=st["n_fail"], n_succ=st["n_succ"], n_folds=st.get("n_folds", 1)))
    return out


def bench_rows(b):
    rows, missing = [], []
    for prot in L.PROTOCOLS:
        fl = L.folds(b, prot)
        for det in L.DETECTORS:
            for seed in L.seeds_of(det):
                ok = [f for f in fl if L.available(b, f, det, seed)]
                if len(ok) < len(fl):
                    missing.append(f"{b}/{prot}/{det}/seed{seed}: {len(ok)}/{len(fl)} folds")
                if len(ok) < len(fl):
                    continue        # only complete fold sets are aggregated
                agg = {}
                for f in fl:
                    sc, eps = L.load_scores(b, f, det, seed)
                    y = np.array([e["label"] for e in eps])
                    tasks = np.array([e["task_id"] for e in eps])
                    lens = np.array([e["length"] for e in eps])
                    for w in L.WINDOWS:
                        cut, raw = CL.cut_for(eps, w, b)
                        v = CL.window_scores(sc, cut)
                        for sub in ["all", "atrisk"]:
                            m = np.ones(len(y), bool) if sub == "all" else lens >= raw
                            st = stats(v[m], y[m], tasks[m], det)
                            rows += rows_for(b, prot, det, seed, w, sub, f, st)
                            agg_add(agg.setdefault((w, sub), {}), st)
                for (w, sub), a in agg.items():
                    rows += rows_for(b, prot, det, seed, w, sub, "ALL", a)
    return rows, missing


def shuffle_check(b, n_perm=200, seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for prot in L.PROTOCOLS:
        for det, s in [("safe_mlp", 0), ("safe_lstm", 0), ("safe_mlp", "ens"), ("cosine_knn", "det"),
                       ("hs0_logreg", "det"), ("stac_cumsum", "det")]:
            fl = L.folds(b, prot)
            if not all(L.available(b, f, det, s) for f in fl):
                continue
            data = []
            for f in fl:
                sc, eps = L.load_scores(b, f, det, s)
                cut, raw = CL.cut_for(eps, "q025", b)
                v = CL.window_scores(sc, cut)
                v = CL.snap(v) if L.snapped(det) else v
                m = np.array([e["length"] for e in eps]) >= raw
                data.append((v[m], np.array([e["label"] for e in eps])[m], np.array([e["task_id"] for e in eps])[m]))
            vals = []
            for _ in range(n_perm):
                U = P = 0.
                for v, y, t in data:
                    vp = v.copy()
                    for g in np.unique(t):
                        idx = np.where(t == g)[0]
                        vp[idx] = vp[rng.permutation(idx)]
                    st = CL.fold_stats(vp, vp, y, t)
                    U += st["u_within"]
                    P += st["p_within"]
                vals.append(U / P)
            out[f"{prot}/{det}/seed{s}"] = dict(mean=float(np.mean(vals)), sd=float(np.std(vals)), n_perm=n_perm)
    return out


def cross_check_C(b):
    """Per-step scores of our task_prior / stac_cumsum vs experiment C's files; AUROC with C's own files through
    the same aggregation; and vs C's metrics_summary.csv if present."""
    res = {}
    for det in ["task_prior", "stac_cumsum", "step_index"]:
        mx = 0.0
        n = 0
        agg_ours, agg_c = {}, {}
        for prot in L.PROTOCOLS:
            for f in L.folds(b, prot):
                d = CL.CV / "baselines" / b / f / det
                if not (d / "scores.npz").exists():
                    return {"note": f"C baseline file missing: {d}"}
                sc_c, eps_c = CL._load(d)
                sc_o, eps_o = L.load_scores(b, f, det, "det")
                assert [e["audit_id"] for e in eps_c] == [e["audit_id"] for e in eps_o]
                for s1, s2 in zip(sc_c, sc_o):
                    mx = max(mx, float(np.abs(np.asarray(s1) - np.asarray(s2)).max()))
                    n += 1
                for sc, eps, ag in [(sc_o, eps_o, agg_ours), (sc_c, eps_c, agg_c)]:
                    y = np.array([e["label"] for e in eps])
                    tasks = np.array([e["task_id"] for e in eps])
                    lens = np.array([e["length"] for e in eps])
                    for w in ["q025", "first_call", "q050"]:
                        cut, raw = CL.cut_for(eps, w, b)
                        v = CL.window_scores(sc, cut)
                        for sub in ["all", "atrisk"]:
                            m = np.ones(len(y), bool) if sub == "all" else lens >= raw
                            st = CL.fold_stats(v[m], v[m], y[m], tasks[m])
                            a = ag.setdefault((prot, w, sub), [0., 0, 0., 0])
                            a[0] += st["u_pooled"]; a[1] += st["p_pooled"]; a[2] += st["u_within"]; a[3] += st["p_within"]
        auc_diff = max(max(abs(agg_ours[k][0] / agg_ours[k][1] - agg_c[k][0] / agg_c[k][1]),
                           abs(agg_ours[k][2] / agg_ours[k][3] - agg_c[k][2] / agg_c[k][3])) for k in agg_ours)
        res[det] = dict(max_abs_score_diff=mx, n_episodes_compared=n, max_abs_auroc_diff=auc_diff)
    return res


def summarize(rows):
    idx = {}
    for r in rows:
        if r["fold"] != "ALL":
            continue
        k = (r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])
        idx.setdefault(k, {})[str(r["seed"])] = r
    out = []
    for k, d in idx.items():
        row = dict(zip(["benchmark", "protocol", "detector", "window", "subset", "pooling"], k))
        if "det" in d:
            v = d["det"]["auroc"]
            row.update(value=v, mean=v, sd=0.0, ens=v, n_seeds=1)
        else:
            vals = [d[s]["auroc"] for s in ["0", "1", "2"] if s in d]
            row.update({f"seed{s}": d[s]["auroc"] if s in d else float("nan") for s in ["0", "1", "2"]})
            row.update(value=float("nan"), mean=float(np.mean(vals)),
                       sd=float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan"),
                       ens=d["ens"]["auroc"] if "ens" in d else float("nan"), n_seeds=len(vals))
        r0 = next(iter(d.values()))
        row.update(n_fail=r0["n_fail"], n_succ=r0["n_succ"], n_pairs=r0["n_pairs"],
                   n_pooled_pairs=r0["n_pooled_pairs"], n_within_pairs=r0["n_within_pairs"],
                   n_tasks=r0["n_tasks"], n_tasks_within=r0["n_tasks_within"])
        out.append(row)
    return out


def compare_C_summary(summ):
    p = CL.CV / "metrics_summary.csv"
    if not p.exists():
        return {"note": "results/audit_CV/metrics_summary.csv not present"}
    ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
          for r in csv.DictReader(p.open())}
    out = {}
    for r in summ:
        if r["detector"] not in ("task_prior", "stac_cumsum", "step_index") or r["pooling"] not in ("pooled", "within"):
            continue
        c = ms.get((r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]))
        if c is None or c["value"] in ("", "nan"):
            continue
        out.setdefault(r["detector"], []).append(abs(float(c["value"]) - r["value"]))
    return {k: dict(max_abs_diff=max(v), n_compared=len(v)) for k, v in out.items()}


def main():
    rows, missing = [], []
    shuf, xc = {}, {}
    for b in L.BENCHMARKS:
        r, m = bench_rows(b)
        rows += r
        missing += m
        shuf[b] = shuffle_check(b)
        xc[b] = cross_check_C(b)
    cols = list(rows[0])
    with (L.HS / "metrics_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    summ = summarize(rows)
    scol = ["benchmark", "protocol", "detector", "window", "subset", "pooling", "value", "seed0", "seed1", "seed2",
            "mean", "sd", "ens", "n_seeds", "n_fail", "n_succ", "n_pairs", "n_pooled_pairs", "n_within_pairs",
            "n_tasks", "n_tasks_within"]
    with (L.HS / "metrics_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scol, extrasaction="ignore")
        w.writeheader()
        w.writerows(summ)
    S = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r for r in summ}
    san_a = []
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            for d in ["task_prior", "step_index", "hs0_logreg", "hs0_3_logreg"]:
                r = S.get((b, prot, d, "q025", "atrisk", "within"))
                if r:
                    san_a.append(dict(benchmark=b, protocol=prot, detector=d, RUN=r["value"],
                                      exact_half=abs(r["value"] - 0.5) < 1e-12,
                                      required=d in ("task_prior", "step_index")))
    sanity = dict(a_task_constant_RUN=san_a, b_shuffle_within_task=shuf, c_cross_check_C_scores=xc,
                  c_cross_check_C_summary=compare_C_summary(summ), missing=missing)
    (L.HS / "sanity.json").write_text(json.dumps(sanity, indent=1, default=str) + "\n")
    print(json.dumps(dict(a=san_a, c=xc, c2=sanity["c_cross_check_C_summary"]), indent=1, default=str))
    print(f"rows={len(rows)} summary={len(summ)} missing={len(missing)}")
    for m in missing:
        print("  missing:", m)


if __name__ == "__main__":
    main()
