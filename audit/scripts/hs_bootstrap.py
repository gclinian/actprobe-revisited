"""D5: bootstrap intervals for experiment D on the seed-ensemble scores (deterministic detectors as they are).

Same resampling design and computation as experiment C's scripts/cv_bootstrap.py (its cell() logic, re-implemented
here only because C's loader is tied to C's file layout; primitives imported from scripts/cv_lib.py):
episode bootstrap : in every test fold, failures and successes resampled with replacement separately (outcome-
                    stratified, sizes kept); multiplicities weight each pair by w_f * w_s; atrisk applied after.
task-cluster      : the benchmark's tasks drawn with replacement (n_tasks draws), multiplicity m_g, fold structure
                    kept; pooled pairs between tasks g, h weighted m_g * m_h; within-task pairs of g weighted m_g.
Same resamples for all detectors of a (benchmark, protocol) -> paired differences. 2000 resamples, percentile 95 %.
Resamples with zero pairs are dropped (count reported).
Metrics: PAPER = q025/all/pooled; RUN = q025/atrisk/within; FC_pooled = first_call/all/pooled;
FC_within = first_call/all/within (first_call: every episode is at risk, so all == atrisk).
Usage: python -B scripts/hs_bootstrap.py [--n-boot 2000]
Out: results/audit_HS/bootstrap.csv
"""
import argparse
import csv
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_lib as L  # noqa: E402
CL = L.CL

METRICS = {"PAPER": ("q025", "all", "pooled"), "RUN": ("q025", "atrisk", "within"),
           "FC_pooled": ("first_call", "all", "pooled"), "FC_within": ("first_call", "all", "within")}
DIFFS = [("safe_mlp", "stac_cumsum"), ("safe_lstm", "stac_cumsum"), ("safe_mlp", "hs0_logreg"),
         ("safe_lstm", "hs0_logreg"), ("safe_mlp", "task_prior")]


def cell(b, prot, n_boot):
    fl = L.folds(b, prot)
    rng = np.random.default_rng(2000 + 10 * L.BENCHMARKS.index(b) + L.PROTOCOLS.index(prot))
    tasks_all = sorted(set(e["task"] for e in CL.meta(b)["episodes"].values()))
    tix = {t: i for i, t in enumerate(tasks_all)}
    G = len(tasks_all)
    m_task = rng.multinomial(G, np.full(G, 1 / G), size=n_boot).astype(np.float64)
    fold_data = []
    for f in fl:
        _, eps = L.load_scores(b, f, "task_prior", "det")
        y = np.array([e["label"] for e in eps])
        W = np.zeros((n_boot, len(y)))
        for lab in [0, 1]:
            idx = np.where(y == lab)[0]
            if len(idx):
                W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
        fold_data.append(dict(fold=f, eps=eps, y=y, tk=np.array([tix[e["task_id"]] for e in eps]), W=W))
    acc = {}
    for det in L.DETECTORS:
        seed = "ens" if det in L.TRAINED else "det"
        if not all(L.available(b, f, det, seed) for f in fl):
            print(f"  skip {b}/{prot}/{det}: incomplete", flush=True)
            continue
        for mname in METRICS:
            acc[(mname, det)] = dict(eU=np.zeros(n_boot), eP=np.zeros(n_boot), tU=np.zeros(n_boot),
                                     tP=np.zeros(n_boot), U=0., P=0.)
        for fd in fold_data:
            sc, eps = L.load_scores(b, fd["fold"], det, seed)
            assert [e["audit_id"] for e in eps] == [e["audit_id"] for e in fd["eps"]]
            lens = np.array([e["length"] for e in eps])
            for mname, (w, sub, pool) in METRICS.items():
                a = acc[(mname, det)]
                cut, raw = CL.cut_for(eps, w, b)
                v = CL.window_scores(sc, cut)
                if pool == "within" and L.snapped(det):
                    v = CL.snap(v)
                m = np.ones(len(v), bool) if sub == "all" else lens >= raw
                fi = np.where(m & (fd["y"] == 1))[0]
                si = np.where(m & (fd["y"] == 0))[0]
                if len(fi) == 0 or len(si) == 0:
                    continue
                M = CL.comparison_matrix(v[fi], v[si])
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
                tf, ts = fd["tk"][fi], fd["tk"][si]
                if pool == "within":
                    a["tU"] += m_task @ np.bincount(tf, weights=M.sum(1), minlength=G)
                    a["tP"] += m_task @ np.bincount(tf, weights=Pm.sum(1), minlength=G)
                else:
                    A = np.zeros((G, G))
                    np.add.at(A, (tf[:, None].repeat(len(ts), 1), ts[None, :].repeat(len(tf), 0)), M)
                    AP = np.outer(np.bincount(tf, minlength=G), np.bincount(ts, minlength=G)).astype(float)
                    a["tU"] += np.einsum("bg,gh,bh->b", m_task, A, m_task)
                    a["tP"] += np.einsum("bg,gh,bh->b", m_task, AP, m_task)

    def auc(a, kind):
        U, P = a[kind + "U"], a[kind + "P"]
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(P > 0, U / np.where(P > 0, P, 1), np.nan)

    def ci(x):
        x = x[np.isfinite(x)]
        if len(x) == 0:
            return float("nan"), float("nan"), 0
        return float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)), int(len(x))

    rows = []
    for (mname, det), a in acc.items():
        pt = a["U"] / a["P"] if a["P"] else float("nan")
        el, eh, en = ci(auc(a, "e"))
        tl, th, tn = ci(auc(a, "t"))
        rows.append(dict(benchmark=b, protocol=prot, metric=mname, kind="single", detector=det, point=pt,
                         ep_lo=el, ep_hi=eh, ep_n=en, task_lo=tl, task_hi=th, task_n=tn, n_pairs=a["P"]))
    for mname in METRICS:
        for d1, d2 in DIFFS:
            if d2 == "task_prior" and prot == "unseen":
                continue
            if (mname, d1) not in acc or (mname, d2) not in acc:
                continue
            a1, a2 = acc[(mname, d1)], acc[(mname, d2)]
            pt = a1["U"] / a1["P"] - a2["U"] / a2["P"] if a1["P"] and a2["P"] else float("nan")
            el, eh, en = ci(auc(a1, "e") - auc(a2, "e"))
            tl, th, tn = ci(auc(a1, "t") - auc(a2, "t"))
            rows.append(dict(benchmark=b, protocol=prot, metric=mname, kind="diff", detector=f"{d1} - {d2}",
                             point=pt, ep_lo=el, ep_hi=eh, ep_n=en, task_lo=tl, task_hi=th, task_n=tn,
                             n_pairs=min(a1["P"], a2["P"])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    a = ap.parse_args()
    rows = []
    for b in L.BENCHMARKS:
        for p in L.PROTOCOLS:
            rows += cell(b, p, a.n_boot)
            print(f"{b}/{p} done", flush=True)
    # point estimates must equal metrics_summary.csv (ens for trained, value for deterministic)
    ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
          for r in csv.DictReader((L.HS / "metrics_summary.csv").open())}
    n_chk = 0
    for r in rows:
        if r["kind"] != "single":
            continue
        m = ms.get((r["benchmark"], r["protocol"], r["detector"], *METRICS[r["metric"]]))
        if m is None:
            continue
        ref = float(m["ens"])
        if not math.isnan(ref) and not math.isnan(r["point"]):
            assert abs(ref - r["point"]) < 1e-9, (r, ref)
            n_chk += 1
    print(f"point estimates checked against metrics_summary.csv: {n_chk}")
    with (L.HS / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
