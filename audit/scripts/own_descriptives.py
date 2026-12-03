"""F4: first descriptive numbers on the own SmolVLA nominal campaign (no detector training).

  python scripts/own_descriptives.py   -> results/own/descriptives_v1.md (+ descriptives_v1.json)

* per task success rate with Wilson 95 % interval; episode length (policy calls) by outcome
* raw per-call features (tce, cumulative tce, acm_exec, sample dispersion, instruction contrast; normalised chunks
  `_n`, real action units `_e` in the appendix): score of an episode at K = running max of the feature over its first
  K calls, on episodes still running at K (n_calls >= K); failure = positive class. Pooled AUROC and within-task
  AUROC (pairs only inside a task) with the AUROC / within-pair functions of scripts/cv_lib.py (u_pairs, fold_stats;
  raw features are not tie-snapped, as for cv_lib baselines; single "fold").
* the same within-task AUROC per failure type (failures of that type vs successes of the same task).
Numbers resting on < 100 within-task pairs are flagged with `*`.
"""
from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from apdata import common as C  # noqa: E402
from apdata.dataset import load  # noqa: E402
from apdata.events import TYPES  # noqa: E402
import cv_lib  # noqa: E402

KS = [1, 3, 5, 10, 20]
MIN_PAIRS = 100
FEATS = ["tce", "cumtce", "acm_exec", "disp_exec", "disp_chunk", "contrast_exec", "contrast_chunk"]


def wilson(k, n, z=1.959964):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def episode_scores(ds, feat, space, K):
    """running max over the first K calls (cumtce: cumulative sum of tce, i.e. its value at call K-1)."""
    out = np.full(len(ds.eps), np.nan)
    base = "tce" if feat == "cumtce" else feat
    arr = ds.calls[f"{base}_{space}"]
    for i, (lo, hi) in enumerate(zip(ds.eps.call_lo.values, ds.eps.call_hi.values)):
        if hi - lo < K:
            continue
        x = arr[lo:lo + K].astype(np.float64)
        if feat == "cumtce":
            x = np.cumsum(x)
        out[i] = x.max()
    return out


def auc_cell(v, y, tasks, mask):
    m = mask & ~np.isnan(v)
    st = cv_lib.fold_stats(v[m], v[m], y[m], tasks[m])
    pooled = st["u_pooled"] / st["p_pooled"] if st["p_pooled"] else float("nan")
    within = st["u_within"] / st["p_within"] if st["p_within"] else float("nan")
    return dict(pooled=pooled, p_pooled=int(st["p_pooled"]), within=within, p_within=int(st["p_within"]),
                n=int(m.sum()), n_fail=int(y[m].sum()), n_tasks_within=st["n_tasks_within"])


def fmt(a, p):
    if not p or a != a:
        return "n/a"
    return f"{a:.3f}{'*' if p < MIN_PAIRS else ''}"


def main():
    t0 = time.time()
    ds = load(emb=False)
    eps = ds.eps
    labels = {}
    lp = C.OUT / "labels_v1.jsonl"
    if lp.exists():
        for l in open(lp):
            if l.strip():
                x = json.loads(l)
                labels[x["key"]] = x
    eps["type"] = [labels[k]["type"] if k in labels else ("success" if s else "unlabelled")
                   for k, s in zip(eps.key, eps.success)]
    y = (~eps.success.values).astype(int)
    tasks = eps.task.values
    md = [f"# Descriptives v1 (own SmolVLA nominal campaign)\n\nBuilt {time.strftime('%Y-%m-%d %H:%M')} by "
          f"scripts/own_descriptives.py from results/own/dataset_v1 ({len(eps)} episodes, "
          f"{', '.join(f'{b}: {n}' for b, n in eps.bench.value_counts().items())}) and results/own/labels_v1.jsonl. "
          f"The campaign is still running: all numbers are interim. `*` = fewer than {MIN_PAIRS} within-task "
          f"failure/success pairs.\n"]
    # ---------------- success rates
    md.append("\n## Success rate per task (Wilson 95 % CI) and episode length in policy calls\n")
    md.append("| suite | task | n | succ | rate | 95 % CI | calls success: median [q25, q75] | calls failure: median | step limit |\n"
              "|---|---|---|---|---|---|---|---|---|\n")
    res = dict(tasks=[], auroc={}, by_type={})
    for (b, t), g in eps.groupby(["bench", "task"], sort=False):
        n, k = len(g), int(g.success.sum())
        lo, hi = wilson(k, n)
        cs = g.n_calls[g.success]
        cf = g.n_calls[~g.success]
        qs = f"{cs.median():.0f} [{cs.quantile(.25):.0f}, {cs.quantile(.75):.0f}]" if len(cs) else "-"
        md.append(f"| {b} | {C.task_short(t)[:60]} | {n} | {k} | {k / n:.2f} | [{lo:.2f}, {hi:.2f}] | {qs} | "
                  f"{cf.median() if len(cf) else '-'} | {g.max_steps.iloc[0]} |\n")
        res["tasks"].append(dict(bench=b, task=t, n=n, succ=k, rate=k / n, ci=[lo, hi]))
    for b, g in eps.groupby("bench"):
        n, k = len(g), int(g.success.sum())
        lo, hi = wilson(k, n)
        md.append(f"| {b} | **all tasks** | {n} | {k} | {k / n:.2f} | [{lo:.2f}, {hi:.2f}] | "
                  f"{g.n_calls[g.success].median():.0f} | {g.n_calls[~g.success].median() if (~g.success).any() else '-'} | |\n")
    md.append("\nFailures always run to the step limit (episodes end only at success or the limit), so failure "
              "length = limit / 10 calls.\n")
    # ---------------- AUROC
    for space, title in (("n", "normalised chunks"), ("e", "real action units")):
        md.append(f"\n## AUROC of the running max over the first K calls ({title}, `_{space}`), failure positive\n")
        md.append("Cell = pooled / within-task. Episodes: those with n_calls >= K.\n\n")
        md.append("| feature | " + " | ".join(f"K={K}" for K in KS) + " |\n|---|" + "---|" * len(KS) + "\n")
        cnt_line = None
        for f in FEATS:
            cells = []
            for K in KS:
                v = episode_scores(ds, f, space, K)
                c = auc_cell(v, y, tasks, np.ones(len(y), bool))
                res["auroc"][f"{f}_{space}|K{K}"] = c
                cells.append(f"{fmt(c['pooled'], c['p_pooled'])} / {fmt(c['within'], c['p_within'])}")
                if f == "tce":
                    cnt_line = cnt_line or []
                    cnt_line.append(f"K={K}: n={c['n']} ({c['n_fail']} fail), pooled pairs {int(c['p_pooled'])}, "
                                    f"within pairs {int(c['p_within'])} in {c['n_tasks_within']} tasks")
            md.append(f"| {f} | " + " | ".join(cells) + " |\n")
        md.append("\nCounts: " + "; ".join(cnt_line) + "\n")
    # ---------------- by failure type (normalised space)
    md.append("\n## Within-task AUROC by failure type (failures of the type vs successes of the same task; `_n`)\n")
    types = [t for t in TYPES if (eps.type == t).any()]
    succ = eps.success.values
    for ty in types:
        mt = (eps.type.values == ty) | succ
        n_ty = int((eps.type.values == ty).sum())
        tasks_ty = sorted(set(eps.task[eps.type == ty]))
        md.append(f"\n### {ty} ({n_ty} failures in {len(tasks_ty)} tasks)\n\n| feature | " +
                  " | ".join(f"K={K}" for K in KS) + " |\n|---|" + "---|" * len(KS) + "\n")
        pairs = []
        for f in FEATS:
            cells = []
            for K in KS:
                v = episode_scores(ds, f, "n", K)
                c = auc_cell(v, y, tasks, mt)
                res["by_type"][f"{ty}|{f}_n|K{K}"] = c
                cells.append(fmt(c["within"], c["p_within"]))
                if f == FEATS[0]:
                    pairs.append(f"K={K}: {int(c['p_within'])} pairs ({c['n_fail']} fail)")
            md.append(f"| {f} | " + " | ".join(cells) + " |\n")
        md.append("\nWithin-task pairs: " + "; ".join(pairs) + "\n")
    tc = Counter(eps.type)
    md.append(f"\nLabel counts used: {dict(tc)}\n")
    md.append(f"\nNotes: K counts policy calls (call k covers steps 10k..10k+9); the tce of call 0 is 0 by definition, so "
              f"tce / cumtce at K=1 carry no information (0.5). Successes shorter than K calls drop out at K "
              f"(selection: at large K the remaining successes are the slow ones). Within-task AUROC = sum over tasks "
              f"of concordant pairs / sum of pairs (cv_lib.fold_stats). Runtime {time.time() - t0:.1f}s.\n")
    C.atomic_write_text(C.OUT / "descriptives_v1.md", "".join(md))
    C.atomic_write_text(C.OUT / "descriptives_v1.json", json.dumps(res, indent=1, default=float))
    print(f"wrote {C.OUT / 'descriptives_v1.md'} ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
