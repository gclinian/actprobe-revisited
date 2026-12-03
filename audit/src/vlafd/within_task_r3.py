"""Within-task vs between-task decomposition of the CF AUROC (round-3 audit).

For kind=="cf" episodes and a target (outcome_strict / ground, via round2.target_subset), per task with >= min_per_class
episodes in each class (finite score), AUROC of a detector at decision call k (episode_stat mean over calls 1..k, episodes
with n_calls >= k). Reported: episode-weighted mean over tasks (weights = n episodes of the task used), n tasks, n episodes.
Same logic as analyze.within_task_auroc, with the round-2 labels and a min-per-class rule.
Between-task part: AUROC of the per-task mean score (mean over that task's episodes in the evaluated set) assigned to every
episode of the task -- the AUROC a detector would get from knowing only which task the episode belongs to.
Usage: python -m vlafd.within_task_r3 --tag pi05   -> results/round2/<tag>/within_task_auroc.csv
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd import round2 as R2
from vlafd.analyze import episode_stat
from vlafd.metrics import auroc

POLICIES = {"pi05": "data/main", "smolvla": "data/smolvla"}
DETS = ["InvTrain", "LowUncondGap", "SampleDiversity"]


def decompose(df, series, f, k, target, min_per_class=2):
    sk, y = R2.target_subset(df[(df.kind == "cf") & (df.n_calls >= k)], target)
    v = np.array([episode_stat(f(series[x]["sc"]), k) for x in sk.key], float)
    ok = np.isfinite(v)
    sk, y, v = sk[ok], y[ok], v[ok]
    tasks = sk.task.values
    vals, ws, elig = [], [], np.zeros(len(sk), bool)
    tmean = np.zeros(len(sk))
    for t in np.unique(tasks):
        m = tasks == t
        tmean[m] = v[m].mean()
        npos, nneg = int(y[m].sum()), int((~y[m]).sum())
        if npos >= min_per_class and nneg >= min_per_class:
            a = auroc(y[m], v[m])
            if np.isfinite(a):
                vals.append(a); ws.append(int(m.sum())); elig |= m
    return dict(within_task_auroc=float(np.average(vals, weights=ws)) if vals else np.nan,
                within_unweighted_mean=float(np.mean(vals)) if vals else np.nan,
                n_tasks=len(vals), n_eps=int(sum(ws)),
                n_pos_eligible=int(y[elig].sum()), n_neg_eligible=int((~y[elig]).sum()),
                pooled_auroc_allcf=auroc(y, v), between_task_auroc_allcf=auroc(y, tmean),
                n_pos_allcf=int(y.sum()), n_neg_allcf=int((~y).sum()), n_tasks_allcf=int(len(np.unique(tasks))),
                n_tasks_single_class=int(sum((y[tasks == t].all() or (~y[tasks == t]).all()) for t in np.unique(tasks))),
                pooled_auroc_eligible=auroc(y[elig], v[elig]) if elig.any() else np.nan,
                between_task_auroc_eligible=auroc(y[elig], tmean[elig]) if elig.any() else np.nan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, choices=list(POLICIES))
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    args = ap.parse_args()
    df, series, _ = R2.prepare(POLICIES[args.tag], args.thumbs, tau7=None)
    dets, _ = R2.detectors_r2()
    rows = []
    for target in ["outcome_strict", "ground"]:
        for k in (1, 3, 5):
            for mpc in (2, 1):
                for n in DETS:
                    rows.append(dict(tag=args.tag, target=target, k=k, min_per_class=mpc, detector=n,
                                     **decompose(df, series, dets[n], k, target, mpc)))
    out = pd.DataFrame(rows)
    p = Path("results/round2") / args.tag / "within_task_auroc.csv"
    if p.exists():
        bak = p.with_name("within_task_auroc_prev.csv")
        if not bak.exists():
            p.rename(bak)
            print("existing file moved to", bak)
    out.to_csv(p, index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(out[out.min_per_class == 2].drop(columns=["tag", "min_per_class"]).round(3).to_string(index=False))
    print("WITHIN_TASK_DONE", p)


if __name__ == "__main__":
    main()
