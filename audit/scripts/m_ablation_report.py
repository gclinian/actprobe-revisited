"""[exp-M0] Batch 4 Part B: ablations of stack_shrunk on development data (protocol v3; not on test).

Reads the stored out-of-fold development scores of the ablation runs (scratch/m0/v3abl_scores/<variant>/<B>.pkl,
written by scripts/m_screen_v3abl.py --store-scores) and their panel task statistics
(results/method/screen_v3_ablation/<variant>/taskstats.json). Differences to the full stack (abl_full, identical to
stack_shrunk) with paired task-level bootstrap intervals (2,000 draws, the panel's seeded per-setting task draws, the
same draws for every row):
  same-task AUROC q .25 (evidence; pairs inside one inner held-out part) -- task U / pairs;
  paper metric of the composed score (pooled / all / q .25, pairs inside one inner held-out part across tasks) --
      task x task concordance matrices, re-weighted per draw;
  decision value at 10 % (panel rule gate + timer + alarm, halves) -- per-task saved / total.
A row is "not distinguishable from the full stack" when its interval includes 0.
Usage: python -B scripts/m_ablation_report.py --commit HASH
Out:   results/method/ablation_v3.md, results/method/ablation_v3.csv
"""
import argparse
import csv
import json
import os
import pickle
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data_v3 as DV  # noqa: E402

DV.enter_screening_mode()
from method import panel_v2 as P  # noqa: E402

P.D = DV
CL = P.CL
SC = RUN / "scratch/m0/v3abl_scores"
TS = RUN / "results/method/screen_v3_ablation"
ROWS = [("abl_no_stac", "members: without STAC-Single"), ("abl_no_gbt", "members: without the boosted member"),
        ("abl_no_d7", "members: without the self-referenced member"), ("ref_stac", "member alone: STAC-Single"),
        ("d1_gbt_all_tstd", "member alone: boosted (all features)"), ("d7_self_tce", "member alone: self-referenced"),
        ("abl_lam0", "shrinkage off (lambda = 0)"), ("abl_laminf", "STAC-only weights (lambda -> inf)"),
        ("abl_pooledw", "weights by pooled loss instead of same-task ranking"), ("abl_gbt2", "boosted member on two features"),
        ("abl_prior_none", "prior: none"), ("abl_prior_raw", "prior: per-task rate without shrinkage"),
        ("abl_prior_kernel", "prior: kernel prior also on seen tasks")]
REF = "abl_full"


def load(v, b):
    with open(SC / v / f"{b}.pkl", "rb") as f:
        st = pickle.load(f)
    return st


def paper_mats(b, prot, per_outer, tasks):
    """Task x task concordance (U) and pair (Pm) matrices of the composed score, pairs inside inner parts."""
    T = len(tasks)
    tix = {t: i for i, t in enumerate(tasks)}
    U, Pm = np.zeros((T, T)), np.zeros((T, T))
    for (k, j), ids in P.units_of(b, prot, per_outer).items():
        eps = P._rec(b, ids)
        cut, _ = P.cut(eps, 0.25, b)
        v = CL.window_scores([np.asarray(per_outer[k][i][0], float) for i in ids], cut)
        y = np.array([e["label"] for e in eps])
        t = np.array([tix[e["task_id"]] for e in eps])
        F, S = np.nonzero(y == 1)[0], np.nonzero(y == 0)[0]
        C = CL.comparison_matrix(v[F], v[S])
        for a in np.unique(t[F]):
            for c in np.unique(t[S]):
                m1, m2 = t[F] == a, t[S] == c
                U[a, c] += C[np.ix_(m1, m2)].sum()
                Pm[a, c] += m1.sum() * m2.sum()
    return U, Pm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    names = [REF] + [r for r, _ in ROWS]
    draws = {}          # (name, b, prot, metric) -> per-draw values
    point = {}
    for b in DV.SETTINGS:
        tasks = sorted({e["task_id"] for e in DV.cache(b)["episodes"].values()})
        dr = P._draws(b, tasks)
        W = np.vstack([np.ones(len(tasks)), np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(P.N_BOOT)])]).astype(float)
        for n in names:
            st = load(n, b)
            tsj = json.loads((TS / n / "taskstats.json").read_text())[b]
            for prot in DV.PROTOCOLS:
                po = {k: {i: (np.asarray(s, float), np.asarray(e, float)) for i, (s, e) in d.items()} for k, d in st[prot].items()}
                tr = tsj[prot]["task_run25"]
                Uv = np.array([tr.get(t, [0, 0])[0] for t in tasks])
                Pv = np.array([tr.get(t, [0, 0])[1] for t in tasks])
                with np.errstate(invalid="ignore", divide="ignore"):
                    draws[(n, b, prot, "run25")] = 100 * (W @ Uv) / (W @ Pv)
                U, Pm = paper_mats(b, prot, po, tasks)
                with np.errstate(invalid="ignore", divide="ignore"):
                    draws[(n, b, prot, "paper")] = 100 * np.einsum("di,ij,dj->d", W, U, W) / np.einsum("di,ij,dj->d", W, Pm, W)
                td = tsj[prot]["task_dec10"]
                Sv = np.array([td.get(t, [0, 0, 0, 0])[0] for t in tasks])
                Fv = np.array([td.get(t, [0, 0, 0, 0])[1] for t in tasks])
                with np.errstate(invalid="ignore", divide="ignore"):
                    draws[(n, b, prot, "dec10")] = 100 * (W @ Sv) / (W @ Fv)
    L = ["# Ablations of stack_shrunk — development data (protocol v3; batch 4 Part B; not on test)", "",
         f"Commit {a.commit}. `scripts/m_ablation_report.py`. Differences to the full stack (`abl_full`, bit-identical to "
         "stack_shrunk); [task 95 %] = paired task-level bootstrap (2,000 draws). Means over the five settings. "
         "`·` = interval includes 0 (the data cannot distinguish the row from the full stack).", "",
         "| ablation | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen dec10 | unseen dec10 |",
         "|---|---|---|---|---|---|---|"]
    rows = []
    full = {}
    for prot in DV.PROTOCOLS:
        for m in ("run25", "paper", "dec10"):
            full[(prot, m)] = float(np.mean([draws[(REF, b, prot, m)][0] for b in DV.SETTINGS]))
    L.append(f"| full stack (absolute) | {full[('seen', 'run25')]:.1f} | {full[('unseen', 'run25')]:.1f} | {full[('seen', 'paper')]:.1f} | "
             f"{full[('unseen', 'paper')]:.1f} | {full[('seen', 'dec10')]:.1f} | {full[('unseen', 'dec10')]:.1f} |")
    for n, desc in ROWS:
        cells = []
        for prot, m in (("seen", "run25"), ("unseen", "run25"), ("seen", "paper"), ("unseen", "paper"), ("seen", "dec10"), ("unseen", "dec10")):
            d = np.mean([draws[(n, b, prot, m)] - draws[(REF, b, prot, m)] for b in DV.SETTINGS], 0)
            lo, hi = P.interval(d[1:])
            tag = "" if (lo > 0 or hi < 0) else " ·"
            cells.append(f"{d[0]:+.1f} [{lo:+.1f}, {hi:+.1f}]{tag}")
            per = {DV.SHORT[b]: float(draws[(n, b, prot, m)][0] - draws[(REF, b, prot, m)][0]) for b in DV.SETTINGS}
            rows.append(dict(ablation=n, description=desc, protocol=prot, metric=m, diff=float(d[0]), lo=lo, hi=hi, **per))
        L.append(f"| {desc} (`{n}`) | " + " | ".join(cells) + " |")
    L += ["", "Per-setting differences (same-task q .25, seen): see ablation_v3.csv."]
    (RUN / "results/method/ablation_v3.md").write_text("\n".join(L) + "\n")
    with (RUN / "results/method/ablation_v3.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote ablation_v3.md")


if __name__ == "__main__":
    main()
