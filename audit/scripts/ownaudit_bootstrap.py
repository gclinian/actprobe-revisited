"""F-audit A4: paired bootstrap intervals. Copy of scripts/cv_bootstrap.py::cell (experiment C) with three changes:
  (1) episode bootstrap resamples (task, initial state) GROUPS instead of episodes, so that the two noise seeds of
      one initial state ("twins") stay together: in every test fold the groups are stratified by their outcome
      pattern (e.g. "F", "S", "FF", "FS", "SS"), resampled with replacement within each stratum (sizes kept); every
      episode gets its group's multiplicity, every pair is weighted w_f * w_s. With singleton groups this is exactly
      C's outcome-stratified episode bootstrap.
  (2) detectors / differences / metrics of F-audit; metric FIRST_W = first call (c = 1), same-task pairs, all
      episodes; FIRST_P = first call pooled.
  (3) seeds of the RNG per (setting index, protocol).
Task-cluster bootstrap unchanged (tasks of the setting drawn with replacement, fold structure kept; pooled pairs
between tasks g, h weighted m_g m_h; within-task pairs weighted m_g). 2000 resamples, percentile 95 % intervals,
same resample indices for all detectors of a (setting, protocol) -> paired differences.
Usage: python -B scripts/ownaudit_bootstrap.py [--n-boot 2000] [--workers 4]
Out: results/own/audit/bootstrap.csv
"""
import argparse
import csv
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import ownaudit_lib  # noqa: E402

L = ownaudit_lib.install()

METRICS = {"PAPER": ("q025", "all", "pooled"), "RUN": ("q025", "atrisk", "within"),
           "RUN_q10": ("q010", "atrisk", "within"), "RUN_q50": ("q050", "atrisk", "within"),
           "FIRST_W": ("first_call", "all", "within"), "FIRST_P": ("first_call", "all", "pooled")}
DETS = ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm", "task_prior", "stac_single", "tce", "acm",
        "samp_var", "samp_var_cum", "stac_multi", "stac_energy", "instr_gap", "hs0_logreg", "init_knn"]
DIFFS = [("full", "task_prior"), ("full", "stac_single"), ("safe_mlp", "stac_single"), ("safe_lstm", "stac_single"),
         ("samp_var_cum", "stac_single"), ("stac_multi", "stac_single"), ("stac_energy", "stac_single"),
         ("full", "feat_only"), ("hs0_logreg", "init_knn"), ("safe_mlp", "task_prior"), ("feat_only", "stac_single")]
SEEDSETS = ["ens", 0]


def cell(args):
    b, prot, n_boot = args
    fl = L.folds(b, prot)
    rng = np.random.default_rng(2000 + 10 * L.BENCHMARKS.index(b) + L.PROTOCOLS.index(prot))
    em = L.meta(b)["episodes"]
    tasks_all = sorted(set(e["task"] for e in em.values()))
    tix = {t: i for i, t in enumerate(tasks_all)}
    G = len(tasks_all)
    m_task = rng.multinomial(G, np.full(G, 1 / G), size=n_boot).astype(np.float64)
    fold_data = []
    for f in fl:
        _, eps = L.load_scores(b, f, "task_prior", "det")
        y = np.array([e["label"] for e in eps])
        tk = np.array([tix[e["task_id"]] for e in eps])
        grp = [em[e["audit_id"]]["group"] for e in eps]
        gids = sorted(set(grp))
        gix = {g: i for i, g in enumerate(gids)}
        gi = np.array([gix[g] for g in grp])
        pat = {}
        for g, lab in zip(grp, y):
            pat[g] = pat.get(g, "") + ("F" if lab else "S")
        pat = {g: "".join(sorted(p)) for g, p in pat.items()}
        Wg = np.zeros((n_boot, len(gids)))
        for p in sorted(set(pat.values())):
            idx = np.array([gix[g] for g in gids if pat[g] == p])
            Wg[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
        W = Wg[:, gi]
        fold_data.append(dict(fold=f, eps=eps, y=y, tk=tk, W=W))
    acc = {}
    for ss in SEEDSETS:
        for det in DETS:
            seed = ss if det in L.PROBES else "det"
            if not all(L.available(b, f, det, seed if det in L.PROBES else None) for f in fl):
                continue
            for mname in METRICS:
                acc[(mname, ss, det)] = dict(eU=np.zeros(n_boot), eP=np.zeros(n_boot), tU=np.zeros(n_boot),
                                             tP=np.zeros(n_boot), U=0., P=0.)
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
                    Sm = (fd["tk"][fi][:, None] == fd["tk"][si][None, :]).astype(np.float64)
                    if pool == "within":
                        M = M * Sm
                        Pm = Sm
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
                                 task_lo=t_lo, task_hi=t_hi, task_sd=t_sd, task_n=t_n, n_pairs=min(a1["P"], a2["P"])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [(b, p, a.n_boot) for b in L.BENCHMARKS for p in L.PROTOCOLS]
    with Pool(min(a.workers, 4)) as pool:
        res = pool.map(cell, jobs)
    rows = [r for x in res for r in x]
    ms = {}
    p = O.AUD / "metrics_summary.csv"
    for r in csv.DictReader(p.open()):
        ms[(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])] = r
    n_chk = 0
    for r in rows:
        if r["kind"] != "single":
            continue
        w, sub, pool_ = METRICS[r["metric"]]
        m = ms.get((r["benchmark"], r["protocol"], r["detector"], w, sub, pool_))
        if m is None or m["complete"] != "True":
            continue
        ref = m["ens"] if (r["detector"] in L.PROBES and r["seedset"] == "ens") else \
            (m["seed0"] if r["detector"] in L.PROBES else m["value"])
        if ref not in ("", "nan") and not math.isnan(r["point"]):
            assert abs(float(ref) - r["point"]) < 1e-9, (r, ref)
            n_chk += 1
    print(f"point estimates checked against metrics_summary.csv: {n_chk}")
    with (O.AUD / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (O.AUD / "bootstrap_check.txt").write_text(f"n_boot={a.n_boot} point estimates checked={n_chk}\n")


if __name__ == "__main__":
    main()
