"""Exp B2: non-learned per-call scores by failure type -> results/expB/raw_scores_long.csv, raw_scores.md
Also runs sanity checks (2) permutation-within-task and (3) constant-per-task scores."""
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import expB_metrics as M  # noqa: E402

RUN = HERE.parent
OUT = RUN / "results/expB"


def load():
    info = json.load(open(OUT / "dataset.json"))
    z = np.load(OUT / "dataset.npz")
    off = z["offsets"]
    meta = info["episodes"]
    assert list(z["keys"]) == [m["key"] for m in meta]
    sl = lambda a: [a[off[i]:off[i + 1]] for i in range(len(meta))]
    return meta, {k: sl(z[k]) for k in ["tce", "acm_exec", "acm_chunk"]}


def fmt(r):
    a = r["auroc"]
    if not np.isfinite(a):
        return "n/a"
    s = f"{a:.3f}"
    if np.isfinite(r["ci_lo"]):
        s += f" [{r['ci_lo']:.2f}, {r['ci_hi']:.2f}] {{{r['ci2_lo']:.2f}, {r['ci2_hi']:.2f}}} <{r['ci3_lo']:.2f}, {r['ci3_hi']:.2f}>"
    return s


def write_md(rows, path, title, detectors, notes):
    L = [f"# {title}\n"] + notes
    key = {(r["detector"], r["window"], r["set"], r["contrast"], r["pooling"]): r for r in rows}
    for cname in M.CONTRASTS:
        L.append(f"\n## Contrast {cname}\n")
        for setname in M.SETS:
            L.append(f"\n### set = {setname}\n")
            L.append("| detector | window | pooled AUROC [CI task x outcome] {CI outcome only} | within_pair AUROC [CI] {CI2} | n_pos | n_neg | within n_pairs | within n_tasks | largest task share of pairs | eps alone in (task,outcome) cell |")
            L.append("|---|---|---|---|---|---|---|---|---|---|")
            for det in detectors:
                for win in M.WINDOWS:
                    p = key.get((det, win, setname, cname, "pooled"))
                    w = key.get((det, win, setname, cname, "within_pair"))
                    if p is None:
                        continue
                    sh = w["max_task_pair_share"]
                    L.append(f"| {det} | {win} | {fmt(p)} | {fmt(w)} | {p['n_pos']} | {p['n_neg']} | {w['n_pairs']} | {w['n_tasks']} | "
                             f"{'%.2f' % sh if np.isfinite(sh) else '-'} | {p['n_singleton_cells']} |")
    path.write_text("\n".join(L) + "\n")


def main():
    t0 = time.time()
    meta, F = load()
    dets = {
        "tce": F["tce"],
        "stac_cumsum": [np.cumsum(x) for x in F["tce"]],
        "acm_exec": F["acm_exec"],
        "neg_acm_exec": [-x for x in F["acm_exec"]],
        "acm_chunk": F["acm_chunk"],
        "step_index": [np.arange(len(x), dtype=float) for x in F["tce"]],
    }
    rows = M.evaluate(dets, meta, B=2000, seed=0)
    cols = ["detector", "window", "set", "contrast", "pooling", "auroc", "ci_lo", "ci_hi", "ci2_lo", "ci2_hi", "ci3_lo", "ci3_hi", "n_pos",
            "n_neg", "n_pairs", "n_tasks", "n_episodes", "n_singleton_cells", "max_task_pair_share"]
    with open(OUT / "raw_scores_long.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: r[k] for k in cols})

    # ---- sanity checks ----
    tasks = np.array([m["task"] for m in meta])
    labels = np.array([m["label"] for m in meta])
    ncalls = np.array([m["n_calls"] for m in meta])
    san = []
    rng = np.random.default_rng(123)
    for det in ["tce", "acm_exec"]:
        for win in ["K5", "taskmax_q25"]:
            es, risk = M.episode_window_scores(dets[det], ncalls, tasks, win)
            sel = risk & np.isin(labels, ["success", "wrong_task", "other_fail"])
            s, y, g = es[sel], labels[sel] != "success", tasks[sel]
            vals = []
            for _ in range(500):
                sp = s.copy()
                for t in np.unique(g):
                    ii = np.flatnonzero(g == t)
                    sp[ii] = sp[rng.permutation(ii)]
                vals.append(M.auc_within(sp, y, g)[0])
            san.append(f"- (2) permutation within task, detector {det}, window {win}, contrast any-fail vs success, set all: "
                       f"observed within_pair {M.auc_within(s, y, g)[0]:.3f}; 500 within-task shuffles: mean {np.mean(vals):.4f}, "
                       f"sd {np.std(vals):.4f}, [min, max] = [{np.min(vals):.3f}, {np.max(vals):.3f}]")
    # (3) constant-per-task score: per-call score = hash(task) constant over calls
    tid = {t: i for i, t in enumerate(sorted(set(tasks)))}
    const = [np.full(m["n_calls"], float(tid[m["task"]] % 7)) for m in meta]
    rowsc = M.evaluate({"const_task": const}, meta, B=0)
    bad = [r for r in rowsc if r["pooling"] == "within_pair" and np.isfinite(r["auroc"]) and r["auroc"] != 0.5]
    san.append(f"- (3) constant-per-task per-call score: within_pair AUROC == 0.5 exactly in "
               f"{sum(1 for r in rowsc if r['pooling']=='within_pair' and r['auroc']==0.5)} of "
               f"{sum(1 for r in rowsc if r['pooling']=='within_pair' and np.isfinite(r['auroc']))} finite rows (all windows, sets, contrasts); "
               f"exceptions: {len(bad)}.")
    # step_index under fixed-K windows is constant (K-1) for every at-risk episode
    si = [r for r in rows if r["detector"] == "step_index" and r["window"].startswith("K") and np.isfinite(r["auroc"])]
    san.append(f"- step_index with fixed-K windows (constant K-1 for all at-risk episodes): pooled and within_pair all == 0.5: "
               f"{all(r['auroc'] == 0.5 for r in si)} ({len(si)} rows). Under taskmin it is also constant per task "
               f"(within_pair == 0.5: {all(r['auroc'] == 0.5 for r in rows if r['detector']=='step_index' and r['window']=='taskmin' and r['pooling']=='within_pair' and np.isfinite(r['auroc']))}); "
               "under taskmax_q25 it encodes min(n_calls, cut) and thus episode length.")
    (OUT / "sanity_checks_B2.txt").write_text("\n".join(san) + "\n")

    notes = [
        "Per-call scores from row-0 (requested, executed) normalized chunks; episode score = max over the window. "
        "Fixed K windows and taskmin are evaluated on the AT-RISK set (n_calls >= K). taskmax_q25 = paper window "
        "(cut = min(n_calls, ceil(0.25 * longest episode of the task))) on all episodes. Positive class = failure; "
        "AUROC > 0.5 means higher score -> more likely failure. 95% CIs (2000 bootstrap resamples of episodes, stratified "
        "by task x outcome, in square brackets) only for K5, K10, taskmax_q25; curly brackets = sensitivity CI stratified by outcome only. Angle brackets = task-cluster bootstrap CI (resample tasks with replacement; within-pair resamples only the pair-contributing tasks; n/a if < 5 tasks). Many (task, outcome) cells hold a single episode (column 'eps alone in cell'); those episodes are never varied by the task x outcome bootstrap, so the square-bracket CIs are too narrow where that count is large. within_pair = pair-weighted within-task AUROC (only same-task "
        "failure/success pairs; n_tasks = tasks contributing pairs).\n",
        "Sanity checks:\n", *san, "",
        f"Wall time {time.time()-t0:.0f} s.\n",
    ]
    write_md(rows, OUT / "raw_scores.md", "Exp B2: non-learned action-space scores by failure type", list(dets), notes)
    print("\n".join(san))
    print(f"done in {time.time()-t0:.0f}s, rows {len(rows)}")


if __name__ == "__main__":
    main()
