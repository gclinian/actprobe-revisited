"""C4: metrics for experiment C -- a pure function of saved files in results/audit_CV/{runs,baselines,folds}.

AUROC is never computed across models: every failure-success pair is formed WITHIN one test fold and one seed
(or within one fold of a deterministic detector / of the seed ensemble). Aggregation over folds is by pair counts:
AUROC = sum_folds U / sum_folds pairs (U = concordant pairs, ties 0.5).
Windows: episode score = max of per-step scores over the first c = min(L, ceil(q * T_g)) steps, T_g = longest
episode of the task in the whole cohort (folds_meta.json); `first_call` c = 1; `official_q25` uses T_g from the
test fold (= official score()). Subsets: all / atrisk (L >= ceil(q T_g)). Poolings: pooled (raw scores),
within (same-task pairs; probe scores float-noise snapped, TIE_TOL as round 1), within_exact (probes, raw).
Seeds: probes 0,1,2 and 'ens' (per-step mean of the three seeds); baselines 'det'.

Outputs: results/audit_CV/metrics_long.csv (per fold + fold='ALL'), metrics_summary.csv (ALL rows, seeds side by
side + mean/sd(ddof=1)), sanity.md / sanity.json.
Usage: python -B scripts/cv_metrics.py [--workers 5]
"""
import argparse
import csv
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L  # noqa: E402

ROUND1_SEEN_FULL = {"pi0_libero": 79.7, "openvla_libero": 75.3, "groot_robocasa": 81.9, "pi05_robocasa": 69.0,
                    "pi05_robocasa_multistage": 82.9}


def det_seeds(det):
    return [0, 1, 2, "ens"] if det in L.PROBES else ["det"]


def bench_rows(b):
    rows, checks, missing = [], [], []
    for prot in L.PROTOCOLS:
        fl = L.folds(b, prot)
        for det in L.PROBES + L.BASELINES:
            for seed in det_seeds(det):
                ok = [f for f in fl if L.available(b, f, det, seed if det in L.PROBES else None)]
                if len(ok) < len(fl):
                    missing.append(f"{b}/{prot}/{det}/seed{seed}: {len(ok)}/{len(fl)} folds")
                if not ok:
                    continue
                agg = {}
                for f in ok:
                    sc, eps = L.load_scores(b, f, det, seed)
                    y = np.array([e["label"] for e in eps])
                    tasks = np.array([e["task_id"] for e in eps])
                    lens = np.array([e["length"] for e in eps])
                    for w in L.WINDOWS:
                        cut, raw = L.cut_for(eps, w, b)
                        v = L.window_scores(sc, cut)
                        vs = L.snap(v) if det in L.PROBES else v
                        if det == "full" and seed in L.SEEDS and w == "official_q25":
                            res = json.loads((L.det_dir(b, f, det, seed) / "result.json").read_text())
                            u, p = L.u_pairs(v, y)
                            if p:
                                assert abs(100 * u / p - res["auc_official_testfold_q25"]) < 1e-8, (b, f, seed)
                                checks.append((b, f, seed))
                        for sub in ["all", "atrisk"]:
                            m = np.ones(len(y), bool) if sub == "all" else lens >= raw
                            st = L.fold_stats(v[m], vs[m], y[m], tasks[m])
                            st.update(n_fail=int(y[m].sum()), n_succ=int((1 - y[m]).sum()),
                                      n_tasks=len(set(tasks[m].tolist())))
                            key = (w, sub)
                            a = agg.setdefault(key, dict(u_pooled=0., p_pooled=0, u_within=0., p_within=0,
                                                         u_within_exact=0., n_task_folds_within=0, n_fail=0,
                                                         n_succ=0, n_folds=0, tw=set(), ta=set()))
                            for k in ["u_pooled", "p_pooled", "u_within", "p_within", "u_within_exact", "n_fail",
                                      "n_succ"]:
                                a[k] += st[k]
                            a["n_folds"] += 1
                            a["n_task_folds_within"] += st["n_tasks_within"]
                            a["tw"] |= set(st["tasks_within"])
                            a["ta"] |= set(tasks[m].tolist())
                            st["n_task_folds_within"] = st["n_tasks_within"]
                            rows += mk_rows(b, prot, det, seed, w, sub, f, st, 1)
                for (w, sub), a in agg.items():
                    a["n_tasks_within"] = len(a["tw"])
                    a["n_tasks"] = len(a["ta"])
                    rows += mk_rows(b, prot, det, seed, w, sub, "ALL" if len(ok) == len(fl) else "PARTIAL", a,
                                    a["n_folds"])
    return rows, checks, missing


def mk_rows(b, prot, det, seed, w, sub, fold, st, nfo):
    out = []
    pools = [("pooled", "u_pooled", "p_pooled"), ("within", "u_within", "p_within")]
    if det in L.PROBES:
        pools.append(("within_exact", "u_within_exact", "p_within"))
    for name, uk, pk in pools:
        p = st[pk]
        out.append(dict(benchmark=b, protocol=prot, detector=det, seed=seed, window=w, subset=sub, pooling=name,
                        fold=fold, auroc=(st[uk] / p) if p else float("nan"), U=st[uk], n_pairs=p,
                        n_pooled_pairs=st["p_pooled"], n_within_pairs=st["p_within"],
                        n_tasks_within=st["n_tasks_within"], n_task_folds_within=st["n_task_folds_within"],
                        n_tasks=st["n_tasks"], n_fail=st["n_fail"],
                        n_succ=st["n_succ"], n_folds=nfo))
    return out


def shuffle_check(b, n_perm=200, seed=0):
    """Sanity (b): permute window scores within (fold, task); RUN (within/atrisk/q25) should be ~0.5."""
    rng = np.random.default_rng(seed)
    out = {}
    for prot in L.PROTOCOLS:
        for det, s in [("full", 0), ("stac_cumsum", None)]:
            fl = L.folds(b, prot)
            if not all(L.available(b, f, det, s) for f in fl):
                continue
            data = []
            for f in fl:
                sc, eps = L.load_scores(b, f, det, s if s is not None else "det")
                cut, raw = L.cut_for(eps, "q025", b)
                v = L.window_scores(sc, cut)
                v = L.snap(v) if det in L.PROBES else v
                lens = np.array([e["length"] for e in eps])
                m = lens >= raw
                data.append((v[m], np.array([e["label"] for e in eps])[m], np.array([e["task_id"] for e in eps])[m]))
            vals = []
            for _ in range(n_perm):
                U = P = 0.
                for v, y, t in data:
                    vp = v.copy()
                    for g in np.unique(t):
                        idx = np.where(t == g)[0]
                        vp[idx] = vp[rng.permutation(idx)]
                    st = L.fold_stats(vp, vp, y, t)
                    U += st["u_within"]
                    P += st["p_within"]
                vals.append(U / P if P else float("nan"))
            out[f"{prot}/{det}"] = (float(np.mean(vals)), float(np.std(vals)), n_perm)
    return out


def summarize(rows):
    idx = {}
    for r in rows:
        if r["fold"] not in ("ALL", "PARTIAL"):
            continue
        k = (r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])
        idx.setdefault(k, {})[str(r["seed"])] = r
    out = []
    for k, d in idx.items():
        row = dict(zip(["benchmark", "protocol", "detector", "window", "subset", "pooling"], k))
        if "det" in d:
            r = d["det"]
            row.update(value=r["auroc"], mean=r["auroc"], sd=0.0, ens=float("nan"), n_seeds=1)
        else:
            vals = [d[s]["auroc"] for s in ["0", "1", "2"] if s in d and d[s]["fold"] == "ALL"]
            row.update({f"seed{s}": d[s]["auroc"] if s in d else float("nan") for s in ["0", "1", "2"]})
            row.update(mean=float(np.mean(vals)) if vals else float("nan"),
                       sd=float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan"),
                       ens=d["ens"]["auroc"] if "ens" in d and d["ens"]["fold"] == "ALL" else float("nan"),
                       n_seeds=len(vals))
        r0 = next(iter(d.values()))
        row.update(n_fail=r0["n_fail"], n_succ=r0["n_succ"], n_pairs=r0["n_pairs"],
                   n_within_pairs=r0["n_within_pairs"], n_tasks_within=r0["n_tasks_within"],
                   n_task_folds_within=r0["n_task_folds_within"],
                   complete=all(v["fold"] == "ALL" for v in d.values()))
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--n-perm", type=int, default=200)
    a = ap.parse_args()
    with Pool(min(a.workers, 5)) as pool:
        res = pool.map(bench_rows, L.BENCHMARKS)
        shuf = pool.starmap(shuffle_check, [(b, a.n_perm) for b in L.BENCHMARKS])
    rows = [r for x in res for r in x[0]]
    checks = [c for x in res for c in x[1]]
    missing = [m for x in res for m in x[2]]
    cols = list(rows[0])
    with (L.CV / "metrics_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    summ = summarize(rows)
    scol = ["benchmark", "protocol", "detector", "window", "subset", "pooling", "value", "seed0", "seed1", "seed2",
            "mean", "sd", "ens", "n_seeds", "n_fail", "n_succ", "n_pairs", "n_within_pairs", "n_tasks_within",
            "n_task_folds_within", "complete"]
    with (L.CV / "metrics_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scol, extrasaction="ignore")
        w.writeheader()
        w.writerows(summ)
    sanity(rows, summ, checks, missing, dict(zip(L.BENCHMARKS, shuf)))
    print(f"rows={len(rows)} summary={len(summ)} official-score checks={len(checks)} missing={len(missing)}")


def sanity(rows, summ, checks, missing, shuf):
    S = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r for r in summ}
    lines = ["# Experiment C sanity checks", "",
             f"Official score() agreement: per-fold pooled `official_q25`/all AUROC of `full` equals "
             f"result.json (core.score) for {len(checks)} (fold, seed) runs (|diff| < 1e-8).", ""]
    if missing:
        lines += [f"**Incomplete detector/seed sets: {len(missing)}**", ""] + [f"- {m}" for m in missing[:40]] + [""]
    out = dict(a=[], b={}, c=[])
    lines += ["## (a) RUN (within / atrisk / q=0.25) must be 0.5 exactly for task-constant detectors", "",
              "| benchmark | protocol | detector | RUN seed0 | seed1 | seed2 | ens | det value | pass |", "|---|---|---|---|---|---|---|---|---|"]
    for b in L.BENCHMARKS:
        dets = ["task_prior", "step_index"] + (["lang_only", "lang_logreg", "lang_knn"] if b in L.PER_TASK_EMB else [])
        for prot in L.PROTOCOLS:
            for d in dets:
                r = S.get((b, prot, d, "q025", "atrisk", "within"))
                if r is None:
                    continue
                vals = [r.get(k) for k in ["seed0", "seed1", "seed2", "ens", "value"]]
                fv = [v for v in vals if v is not None and not (isinstance(v, float) and math.isnan(v))]
                ok = all(abs(v - 0.5) < 1e-12 for v in fv)
                out["a"].append(dict(benchmark=b, protocol=prot, detector=d, values=fv, pass_=ok))
                lines.append(f"| {b} | {prot} | {d} | " + " | ".join(
                    "" if (v is None or (isinstance(v, float) and math.isnan(v))) else f"{v:.6f}" for v in vals)
                    + f" | {'PASS' if ok else 'FAIL'} |")
    lines += ["", "For pi0.5 (embedding per instruction) lang_* are not constant within task; shown for reference:", ""]
    for b in ["pi05_robocasa", "pi05_robocasa_multistage"]:
        for prot in L.PROTOCOLS:
            for d in ["lang_only", "lang_logreg", "lang_knn"]:
                r = S.get((b, prot, d, "q025", "atrisk", "within"))
                if r:
                    lines.append(f"- {b}/{prot}/{d}: RUN mean {r['mean']:.4f}" +
                                 (f" (ens {r['ens']:.4f})" if not math.isnan(r.get('ens', float('nan'))) else ""))
    lines += ["", "## (b) Scores permuted within (fold, task): RUN should be ~0.5", "",
              "| benchmark | protocol/detector | mean RUN over permutations | sd | n_perm |", "|---|---|---|---|---|"]
    for b, d in shuf.items():
        for k, (m, s, n) in d.items():
            out["b"][f"{b}/{k}"] = (m, s, n)
            lines.append(f"| {b} | {k} | {m:.4f} | {s:.4f} | {n} |")
    lines += ["", "## (c) seen PAPER (pooled / all / q=0.25, cohort T_g) of `full` vs round-1 retrained numbers", "",
              "| benchmark | round 1 (official partitions, 1 run x 3 partitions) | CV seed0 | seed1 | seed2 | mean ± sd | ens | official_q25 (test-fold T_g) mean | diff (mean - round1) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for b in L.BENCHMARKS:
        r = S.get((b, "seen", "full", "q025", "all", "pooled"))
        o = S.get((b, "seen", "full", "official_q25", "all", "pooled"))
        if not r:
            continue
        out["c"].append(dict(benchmark=b, round1=ROUND1_SEEN_FULL[b], cv_mean=100 * r["mean"], cv_sd=100 * r["sd"],
                             official_mean=100 * o["mean"] if o else None))
        lines.append(f"| {b} | {ROUND1_SEEN_FULL[b]:.1f} | " + " | ".join(f"{100*r[k]:.1f}" for k in ["seed0", "seed1", "seed2"])
                     + f" | {100*r['mean']:.1f} ± {100*r['sd']:.1f} | {100*r['ens']:.1f} | "
                     + (f"{100*o['mean']:.1f}" if o else "") + f" | {100*r['mean']-ROUND1_SEEN_FULL[b]:+.1f} |")
    (L.CV / "sanity.md").write_text("\n".join(lines) + "\n")
    (L.CV / "sanity.json").write_text(json.dumps(out, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
