"""Metrics for the audit: pure function of results/audit_P/<benchmark>/<cell>/<detector>/{scores.npz,episodes.json}.

Writes results/audit_P/metrics_long.csv, pair_fractions.csv, summary.md, unseen_overlap.md.
Bootstrap is in scripts/audit_bootstrap.py (shares the helpers here).
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
OUT = RUN / "results/audit_P"
CONFIG = json.loads((REPO / "configs/table1.json").read_text())
BENCHMARKS = list(CONFIG["benchmarks"])
VARIANTS = ["full", "no_lang", "feat_only", "feat_lang", "lang_time", "lang_only", "time_only"]
BASELINES = ["task_prior", "task_oracle", "lang_logreg", "lang_knn", "lang_knn_task", "step_index",
             "stac_cumsum", "tce_max", "acm_max", "neg_acm"]
WINDOWS = ["taskmax_q25", "taskmax_q50", "full", "taskmin_q100", "taskmin_q25"]


def load(d):
    z = np.load(d / "scores.npz")
    eps = json.loads((d / "episodes.json").read_text())
    scores = [z[f"episode_{j}"] for j in range(len(eps))]
    for s, e in zip(scores, eps):
        assert len(s) == e["length"], d
    return scores, eps


def cutoffs(eps, window):
    """Return (cut per episode, uncapped cut per episode)."""
    tmax, tmin = {}, {}
    for e in eps:
        t = e["task_id"]
        tmax[t] = max(tmax.get(t, 0), e["length"])
        tmin[t] = min(tmin.get(t, 10 ** 9), e["length"])
    cut, raw = [], []
    for e in eps:
        L, t = e["length"], e["task_id"]
        if window.startswith("taskmax_q"):
            q = int(window[len("taskmax_q"):]) / 100
            c = max(1, int(math.ceil(q * tmax[t])))        # = metrics.task_max_cutoff before clamping
        elif window == "full":
            c = L
        elif window == "taskmin_q100":
            c = tmin[t]
        elif window == "taskmin_q25":
            c = round((tmin[t] - 1) * 0.25) + 1             # = metrics.task_min_cutoff before clamping
            c = max(1, c)
        else:
            raise ValueError(window)
        raw.append(c)
        cut.append(min(c, L))
    return np.array(cut), np.array(raw)


def episode_scores(scores, cut):
    return np.array([float(s[:c].max()) for s, c in zip(scores, cut)])


# Learned probes output float32 sigmoids; identical inputs (e.g. same task embedding, zeroed features) were
# measured to give scores differing by up to ~1.2e-7 (batch-position float noise). For the probe variants the
# episode scores of a (cell, detector, window) are "snapped" before ranking: sorted scores whose consecutive gaps
# are <= TIE_TOL are merged into one tie group (value = group minimum). Baselines are never snapped.
# `pooled` is always exact (sklearn roc_auc_score on raw scores, = official score()); `pooled_tol` and the
# within-task metrics use snapped scores; `within_pair_exact` uses raw scores.
TIE_TOL = 1e-6
SNAP_LOG = []


def snap(v, tol, tag=None):
    if tol <= 0 or len(v) == 0:
        return v
    o = np.argsort(v, kind="stable")
    sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]          # group minimum
    span = float((sv - first).max())
    out = np.empty_like(v); out[o] = first
    SNAP_LOG.append((tag, span, int(len(v) - (gid[-1] + 1))))
    return out


def tol_for(det):
    return TIE_TOL if det in VARIANTS else 0.0


def u_stat(v, y, tol=0.0):
    """Concordant failure>success pairs (ties 0.5)."""
    nf = int(y.sum()); ns = len(y) - nf
    if nf == 0 or ns == 0:
        return 0.0, 0
    if tol == 0.0:
        r = rankdata(v)
        return float(r[y == 1].sum() - nf * (nf + 1) / 2), nf * ns
    d = v[y == 1][:, None] - v[y == 0][None, :]
    return float((d > tol).sum() + 0.5 * (np.abs(d) <= tol).sum()), nf * ns


def pooled(v, y):
    if len(set(y.tolist())) < 2:
        return float("nan")
    return float(roc_auc_score(y, v))


def within(v, y, tasks, tol=0.0):
    num = den = 0.0
    per = []
    n_used = n_macro = 0
    for t in sorted(set(tasks)):
        m = tasks == t
        u, p = u_stat(v[m], y[m], tol)
        if p:
            num += u; den += p; n_used += 1
        nf = int(y[m].sum()); ns = int(m.sum()) - nf
        if nf >= 2 and ns >= 2:
            per.append(u / p); n_macro += 1
    pair = num / den if den else float("nan")
    macro = float(np.mean(per)) if per else float("nan")
    return pair, int(den), n_used, macro, n_macro


def cell_dirs():
    for b in BENCHMARKS:
        for r in CONFIG["benchmarks"][b]["runs"]:
            yield b, r["split"], r["id"], OUT / b / f"{r['split']}_{r['id']}"


def main():
    sys.path.insert(0, str(REPO / "scripts"))
    sys.path.insert(0, str(REPO))
    from _table1_core import score as official_score   # noqa: E402
    from lib_shared import metrics as shared_metrics   # noqa: E402

    rows, frac_rows, missing, checks = [], [], [], []
    for b, split, run, cd in cell_dirs():
        for det in VARIANTS + BASELINES:
            d = cd / det
            if not (d / "scores.npz").exists():
                if det != "lang_knn_task" or b.startswith("pi05_"):
                    missing.append(f"{b}/{split}_{run}/{det}")
                continue
            scores, eps = load(d)
            y = np.array([e["label"] for e in eps])
            tasks = np.array([e["task_id"] for e in eps])
            if det == "full":
                preds = [dict(scores=s.astype(np.float32), length=e["length"], label=e["label"],
                              task_id=e["task_id"]) for s, e in zip(scores, eps)]
                auc_off = official_score(preds)[0] / 100
                auc_sh = shared_metrics.q_auc(preds, mode="taskmax", q=.25)
                res = json.loads((d / "result.json").read_text())
            for w in WINDOWS:
                cut, rawc = cutoffs(eps, w)
                v_raw = episode_scores(scores, cut)
                v = snap(v_raw, tol_for(det), (b, split, run, det, w))
                for subset in ["all", "atrisk"]:
                    m = np.ones(len(eps), bool) if subset == "all" else (np.array([e["length"] for e in eps]) >= rawc)
                    vv, yy, tt, vr = v[m], y[m], tasks[m], v_raw[m]
                    nf, ns = int(yy.sum()), int(len(yy) - yy.sum())
                    pa = pooled(vr, yy)
                    wp, wden, wused, wm, wmused = within(vv, yy, tt)
                    base = dict(benchmark=b, split=split, run=run, detector=det, window=w, subset=subset,
                                n_fail=nf, n_succ=ns)
                    rows.append(dict(base, pooling="pooled", auroc=pa, n_pairs=nf * ns,
                                     n_tasks_used=len(set(tt.tolist()))))
                    rows.append(dict(base, pooling="within_pair", auroc=wp, n_pairs=wden, n_tasks_used=wused))
                    rows.append(dict(base, pooling="within_macro", auroc=wm, n_pairs=wden, n_tasks_used=wmused))
                    if tol_for(det) > 0:   # exact-comparison version, for transparency
                        wpe = within(vr, yy, tt)
                        rows.append(dict(base, pooling="within_pair_exact", auroc=wpe[0], n_pairs=wpe[1],
                                         n_tasks_used=wpe[2]))
                        rows.append(dict(base, pooling="pooled_tol", auroc=pooled(vv, yy),
                                         n_pairs=nf * ns, n_tasks_used=len(set(tt.tolist()))))
                    if det == "full" and w == "taskmax_q25" and subset == "all":
                        assert abs(pa - auc_off) < 1e-12, (b, split, run, pa, auc_off)
                        assert abs(pa - auc_sh) < 1e-12
                        assert abs(100 * pa - res["auc_taskmax_q25"]) < 1e-9
                        checks.append(f"{b}/{split}_{run}: pooled={pa:.6f} official_score={auc_off:.6f}")
                    if det == "full":
                        tot = nf * ns
                        frac_rows.append(dict(benchmark=b, split=split, run=run, window=w, subset=subset,
                                              n_pairs_total=tot, n_pairs_within=wden,
                                              frac_cross_task=(1 - wden / tot) if tot else float("nan")))
    cols = ["benchmark", "split", "run", "detector", "window", "subset", "pooling", "auroc",
            "n_fail", "n_succ", "n_pairs", "n_tasks_used"]
    with (OUT / "metrics_long.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols); wr.writeheader(); wr.writerows(rows)
    if frac_rows:
        with (OUT / "pair_fractions.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(frac_rows[0])); wr.writeheader(); wr.writerows(frac_rows)
    print(f"rows={len(rows)} missing={len(missing)}")
    for m in missing[:50]:
        print("  missing", m)
    print("official-score check passed for", len(checks), "cells")
    spans = sorted(SNAP_LOG, key=lambda x: -x[1])
    print("snap: max tie-group span", spans[0][1], spans[0][0], "| total merged episodes", sum(x[2] for x in SNAP_LOG))
    with (OUT / "snap_log.csv").open("w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["benchmark", "split", "run", "detector", "window", "max_group_span", "n_merged"])
        for t, sp, n in SNAP_LOG:
            wr.writerow(list(t) + [sp, n])
    write_summary(rows, frac_rows, missing)
    write_overlap()


def fmt(vals):
    vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
    if not vals:
        return "n/a"
    return f"{100*np.mean(vals):.1f} ± {100*np.std(vals):.1f}" + ("" if len(vals) == 3 else f" (n={len(vals)})")


def write_summary(rows, frac_rows, missing):
    idx = {}
    for r in rows:
        idx[(r["benchmark"], r["split"], r["run"], r["detector"], r["window"], r["subset"], r["pooling"])] = r
    cols = [("(i) pooled q25 all [paper]", "taskmax_q25", "all", "pooled"),
            ("(i-snap) pooled q25 all, float-noise ties merged", "taskmax_q25", "all", "pooled_tol"),
            ("(ii) within_pair q25 all", "taskmax_q25", "all", "within_pair"),
            ("(iii) within_pair q25 atrisk", "taskmax_q25", "atrisk", "within_pair"),
            ("(iv) within_pair taskmin_q100", "taskmin_q100", "all", "within_pair"),
            ("pooled q25 atrisk", "taskmax_q25", "atrisk", "pooled"),
            ("pooled taskmin_q100", "taskmin_q100", "all", "pooled"),
            ("within_macro q25 all", "taskmax_q25", "all", "within_macro")]
    L = ["# Audit P summary", "",
         "AUROC x100, mean ± std (ddof=0) over the 3 fixed partitions of each benchmark x split. "
         "Window taskmax_q25 = paper metric cutoff; atrisk = episodes with length >= uncapped cutoff; "
         "taskmin_q100 = cutoff at the task's shortest test episode. `task_oracle` uses TEST labels (diagnostic only). "
         "Within-task columns and (i-snap) use float-noise-snapped scores for the 7 probe variants (sorted episode scores with "
         "gaps <= 1e-6 merged into ties; identical inputs gave up to 1.2e-7 differences); (i) and the other pooled columns "
         "are exact on raw scores (= official score()). Baselines are never snapped. "
         "Generated by scripts/audit_metrics.py from results/audit_P/.", ""]
    if missing:
        L += [f"**Missing detector outputs: {len(missing)}** (first: {missing[:5]})", ""]
    for b in BENCHMARKS:
        for split in ["allseen", "unseen"]:
            runs = [r["id"] for r in CONFIG["benchmarks"][b]["runs"] if r["split"] == split]
            if not runs:
                continue
            pub = CONFIG["benchmarks"][b]["paper_targets"][split]
            L += [f"## {b} / {split}  (published ActProbe: {pub})", ""]
            cnt = []
            for run in runs:
                for sub in ["all", "atrisk"]:
                    r = idx.get((b, split, run, "full", "taskmax_q25", sub, "pooled"))
                    rw = idx.get((b, split, run, "full", "taskmax_q25", sub, "within_pair"))
                    if r:
                        cnt.append(f"{run}/{sub}: n_fail={r['n_fail']} n_succ={r['n_succ']} n_pairs={r['n_pairs']} "
                                   f"within_pairs={rw['n_pairs']} tasks_with_both={rw['n_tasks_used']}")
            devs = sorted({json.loads(p.read_text())["device"] for p in (OUT / b).glob(f"{split}_*/*/result.json")})
            L += ["Test sets (q25 window): " + "; ".join(cnt), "", f"Probe training device(s): {devs}", ""]
            L.append("| detector | " + " | ".join(c[0] for c in cols) + " |")
            L.append("|---|" + "---|" * len(cols))
            for det in VARIANTS + BASELINES:
                vals = []
                for _, w, s, p in cols:
                    pp = p if (p != "pooled_tol" or det in VARIANTS) else "pooled"
                    vals.append(fmt([idx[k]["auroc"] for k in [(b, split, run, det, w, s, pp) for run in runs] if k in idx]))
                if all(v == "n/a" for v in vals):
                    continue
                L.append(f"| {det} | " + " | ".join(vals) + " |")
            fr = [f for f in frac_rows if f["benchmark"] == b and f["split"] == split and f["window"] == "taskmax_q25"]
            L += ["", "Cross-task fraction of failure-success pairs (taskmax_q25): " +
                  "; ".join(f"{f['run']}/{f['subset']}: {f['frac_cross_task']:.3f}" for f in fr), ""]
    (OUT / "summary.md").write_text("\n".join(L) + "\n")


def write_overlap():
    L = ["# Held-out task sets of unseen partitions", ""]
    for b in BENCHMARKS:
        sets = {}
        for r in CONFIG["benchmarks"][b]["runs"]:
            if r["split"] != "unseen":
                continue
            meta = json.loads((OUT / b / f"unseen_{r['id']}" / "cell_meta.json").read_text())
            sets[r["id"]] = set(meta["test_tasks"])
        if not sets:
            continue
        L.append(f"## {b}")
        for k, v in sets.items():
            L.append(f"- {k}: {sorted(v)}")
        ks = list(sets)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                inter = sets[ks[i]] & sets[ks[j]]
                L.append(f"- {ks[i]} ∩ {ks[j]}: {len(inter)} shared {sorted(inter)}"
                         + ("  **IDENTICAL**" if sets[ks[i]] == sets[ks[j]] else ""))
        L.append("")
    (OUT / "unseen_overlap.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
