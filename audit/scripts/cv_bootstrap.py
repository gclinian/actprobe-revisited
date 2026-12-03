"""C5: bootstrap intervals for experiment C (pure function of saved scores).

Metrics: PAPER = pooled/all/q=0.25; RUN = within/atrisk/q=0.25; RUN_q10, RUN_q50 (within/atrisk at q=0.10/0.50).
Score sets: seed ensemble ('ens') and seed 0 for the probes; deterministic detectors are the same in both.
Pairs are always formed within one test fold; AUROC* = sum_folds U* / sum_folds pairs* on each resample.

episode bootstrap : in every fold, failures and successes are resampled with replacement separately (stratified by
                    outcome only, sizes kept); the resampled episode multiplicities w_e weight every pair by
                    w_f * w_s (the atrisk subset is applied after resampling).
task-cluster      : tasks of the benchmark are drawn with replacement (n_tasks draws); task multiplicity m_g;
                    the fold structure is kept. Pooled pairs between tasks g and h get weight m_g * m_h
                    (a task drawn twice counts twice, incl. pairs between its two copies); within-task pairs of
                    task g get weight m_g (each copy is its own task).
Same resample indices for all detectors / metrics / score sets of a (benchmark, protocol) -> paired differences.
2000 resamples, percentile 95 % intervals; resamples with zero pairs are dropped (count reported).
Exact rank-equivalent computation: U = w_f^T M w_s with M[i,j] = 1{s_i > s_j} + 0.5 * 1{s_i = s_j}.
Usage: python -B scripts/cv_bootstrap.py [--n-boot 2000] [--workers 5]
Out: results/audit_CV/bootstrap.csv, bootstrap.md
"""
import argparse
import csv
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L  # noqa: E402

METRICS = {"PAPER": ("q025", "all", "pooled"), "RUN": ("q025", "atrisk", "within"),
           "RUN_q10": ("q010", "atrisk", "within"), "RUN_q50": ("q050", "atrisk", "within")}
DETS = ["full", "feat_lang", "feat_only", "lang_only", "task_prior", "lang_logreg", "stac_cumsum", "tce_cal", "acm_cal"]
DIFFS = [("full", "stac_cumsum"), ("feat_only", "stac_cumsum"), ("full", "feat_only"), ("full", "lang_only"),
         ("full", "task_prior"), ("full", "lang_logreg")]
SEEDSETS = ["ens", 0]


def cell(args):
    b, prot, n_boot = args
    fl = L.folds(b, prot)
    rng = np.random.default_rng(1000 + 10 * L.BENCHMARKS.index(b) + L.PROTOCOLS.index(prot))
    tasks_all = sorted(set(e["task"] for e in L.meta(b)["episodes"].values()))
    tix = {t: i for i, t in enumerate(tasks_all)}
    G = len(tasks_all)
    # task multiplicities (shared by all folds)
    m_task = rng.multinomial(G, np.full(G, 1 / G), size=n_boot).astype(np.float64)   # (n_boot, G)
    fold_data = []
    for f in fl:
        _, eps = L.load_scores(b, f, "task_prior", "det")
        y = np.array([e["label"] for e in eps])
        tk = np.array([tix[e["task_id"]] for e in eps])
        W = np.zeros((n_boot, len(y)))
        for lab in [0, 1]:
            idx = np.where(y == lab)[0]
            if len(idx):
                cnt = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
                W[:, idx] = cnt
        fold_data.append(dict(fold=f, eps=eps, y=y, tk=tk, W=W))
    # accumulators: key (metric, seedset, det) -> dict of arrays
    acc = {}
    point = {}
    have = {}
    for ss in SEEDSETS:
        for det in DETS:
            seed = ss if det in L.PROBES else "det"
            if not all(L.available(b, f, det, seed if det in L.PROBES else None) for f in fl):
                continue
            have[(ss, det)] = True
            for mname, (w, sub, pool) in METRICS.items():
                k = (mname, ss, det)
                acc[k] = dict(eU=np.zeros(n_boot), eP=np.zeros(n_boot), tU=np.zeros(n_boot), tP=np.zeros(n_boot),
                              U=0., P=0.)
            for fd in fold_data:
                sc, eps = L.load_scores(b, fd["fold"], det, seed)
                assert [e["audit_id"] for e in eps] == [e["audit_id"] for e in fd["eps"]]
                lens = np.array([e["length"] for e in eps])
                for mname, (w, sub, pool) in METRICS.items():
                    a = acc[(mname, ss, det)]
                    cut, raw = L.cut_for(eps, w, b)
                    v = L.window_scores(sc, cut)
                    if pool == "within" and det in L.PROBES:
                        v = L.snap(v)
                    m = np.ones(len(v), bool) if sub == "all" else lens >= raw
                    fi = np.where(m & (fd["y"] == 1))[0]
                    si = np.where(m & (fd["y"] == 0))[0]
                    if len(fi) == 0 or len(si) == 0:
                        continue
                    M = L.comparison_matrix(v[fi], v[si])
                    S = (fd["tk"][fi][:, None] == fd["tk"][si][None, :]).astype(np.float64)
                    if pool == "within":
                        M = M * S
                        Pm = S
                    else:
                        Pm = np.ones_like(M)
                    a["U"] += M.sum()
                    a["P"] += Pm.sum()
                    Wf, Ws = fd["W"][:, fi], fd["W"][:, si]
                    a["eU"] += ((Wf @ M) * Ws).sum(1)
                    a["eP"] += ((Wf @ Pm) * Ws).sum(1)
                    # task cluster
                    tf, ts = fd["tk"][fi], fd["tk"][si]
                    if pool == "within":
                        Ug = np.bincount(tf, weights=M.sum(1), minlength=G)   # all M nonzero only same-task
                        Pg = np.bincount(tf, weights=Pm.sum(1), minlength=G)
                        a["tU"] += m_task @ Ug
                        a["tP"] += m_task @ Pg
                    else:
                        A = np.zeros((G, G))
                        np.add.at(A, (tf[:, None].repeat(len(ts), 1), ts[None, :].repeat(len(tf), 0)), M)
                        AP = np.outer(np.bincount(tf, minlength=G), np.bincount(ts, minlength=G)).astype(float)
                        a["tU"] += np.einsum("bg,gh,bh->b", m_task, A, m_task)
                        a["tP"] += np.einsum("bg,gh,bh->b", m_task, AP, m_task)
    rows = []

    def auc(a, kind):
        U, P = a[kind + "U"], a[kind + "P"]
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(P > 0, U / np.where(P > 0, P, 1), np.nan)

    def ci(x):
        x = x[np.isfinite(x)]
        if len(x) == 0:
            return float("nan"), float("nan"), 0, float("nan")
        return float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)), int(len(x)), float(np.std(x, ddof=1))

    for (mname, ss, det), a in acc.items():
        pt = a["U"] / a["P"] if a["P"] else float("nan")
        e_lo, e_hi, e_n, e_sd = ci(auc(a, "e"))
        t_lo, t_hi, t_n, t_sd = ci(auc(a, "t"))
        rows.append(dict(benchmark=b, protocol=prot, metric=mname, seedset=ss, kind="single", detector=det,
                         point=pt, ep_lo=e_lo, ep_hi=e_hi, ep_sd=e_sd, ep_n=e_n, task_lo=t_lo, task_hi=t_hi,
                         task_sd=t_sd, task_n=t_n, n_pairs=a["P"]))
    for mname in METRICS:
        for ss in SEEDSETS:
            for d1, d2 in DIFFS:
                if d2 == "task_prior" and prot == "unseen":
                    continue
                k1, k2 = (mname, ss, d1), (mname, ss, d2)
                if k1 not in acc or k2 not in acc:
                    continue
                a1, a2 = acc[k1], acc[k2]
                pt = (a1["U"] / a1["P"] - a2["U"] / a2["P"]) if a1["P"] and a2["P"] else float("nan")
                e_lo, e_hi, e_n, e_sd = ci(auc(a1, "e") - auc(a2, "e"))
                t_lo, t_hi, t_n, t_sd = ci(auc(a1, "t") - auc(a2, "t"))
                rows.append(dict(benchmark=b, protocol=prot, metric=mname, seedset=ss, kind="diff",
                                 detector=f"{d1} - {d2}", point=pt, ep_lo=e_lo, ep_hi=e_hi, ep_sd=e_sd, ep_n=e_n,
                                 task_lo=t_lo, task_hi=t_hi, task_sd=t_sd, task_n=t_n,
                                 n_pairs=min(a1["P"], a2["P"])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    jobs = [(b, p, a.n_boot) for b in L.BENCHMARKS for p in L.PROTOCOLS]
    with Pool(min(a.workers, 8)) as pool:
        res = pool.map(cell, jobs)
    rows = [r for x in res for r in x]
    # cross-check point estimates against metrics_summary.csv
    ms = {}
    p = L.CV / "metrics_summary.csv"
    if p.exists():
        for r in csv.DictReader(p.open()):
            ms[(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])] = r
    n_chk = 0
    for r in rows:
        if r["kind"] != "single":
            continue
        w, sub, pool_ = METRICS[r["metric"]]
        m = ms.get((r["benchmark"], r["protocol"], r["detector"], w, sub, pool_))
        if m is None:
            continue
        ref = m["ens"] if (r["detector"] in L.PROBES and r["seedset"] == "ens") else \
            (m["seed0"] if r["detector"] in L.PROBES else m["value"])
        if ref not in ("", "nan") and not math.isnan(r["point"]):
            assert abs(float(ref) - r["point"]) < 1e-9, (r, ref)
            n_chk += 1
    print(f"point estimates checked against metrics_summary.csv: {n_chk}")
    cols = list(rows[0])
    with (L.CV / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    write_md(rows, a.n_boot, n_chk)


def write_md(rows, n_boot, n_chk):
    f = lambda x: "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100*x:.1f}"  # noqa: E731
    sg = lambda x: "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100*x:+.1f}"  # noqa: E731
    L_ = ["# Experiment C bootstrap", "",
          f"{n_boot} resamples; percentile 95 % intervals; AUROC x100. ep = episode bootstrap (outcome-stratified "
          "within fold); task = task-cluster bootstrap (fold structure kept). Score set `ens` = seed-ensemble probe "
          "scores, `0` = seed 0; deterministic detectors identical in both. Point estimates equal metrics_summary.csv "
          f"({n_chk} checked). Generated by scripts/cv_bootstrap.py.", ""]
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            for ss in SEEDSETS:
                rs = [r for r in rows if r["benchmark"] == b and r["protocol"] == prot and str(r["seedset"]) == str(ss)]
                if not rs:
                    continue
                L_ += [f"## {b} / {prot} / scores: {'seed ensemble' if ss == 'ens' else 'seed 0'}", "",
                       "| detector | " + " | ".join(f"{m} point [ep] [task]" for m in METRICS) + " |",
                       "|---|" + "---|" * len(METRICS)]
                names = [d for d in DETS] + [f"{a} - {c}" for a, c in DIFFS]
                for n in names:
                    cells = []
                    for m in METRICS:
                        r = next((x for x in rs if x["detector"] == n and x["metric"] == m), None)
                        if r is None:
                            cells.append("")
                            continue
                        g = sg if r["kind"] == "diff" else f
                        cells.append(f"{g(r['point'])} [{g(r['ep_lo'])}, {g(r['ep_hi'])}] [{g(r['task_lo'])}, {g(r['task_hi'])}]"
                                     + (f" (valid {r['ep_n']}/{r['task_n']})" if min(r['ep_n'], r['task_n']) < n_boot else ""))
                    if any(cells):
                        L_.append(f"| {n} | " + " | ".join(cells) + " |")
                L_.append("")
    (L.CV / "bootstrap.md").write_text("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
