"""[exp-an] Stage 3: signal analysis of the two ActProbe input signals (no training).

Usage: python scripts/wm_an_signals.py <tag>
Out:   results/an/<tag>/signals.csv (long format, column `section`), results/an/<tag>/geometry.csv (one row),
       results/an/<tag>/signals.png (pooled), results/an/<tag>/signals_by_task.png

Sections of signals.csv (cohort = all episodes; for multi-seed sets also `seed0` = the protocol-A cohort):
  decile      per-episode mean of TCE (calls k >= 1; TCE_0 = 0 by definition is excluded) and of ACM (all calls)
              inside each decile of normalised episode time (decile = floor(10 k / L)); then median, q25, q75 over
              episodes, per (task | ALL, outcome); plus ratio = failure median / success median.
  auroc       single-signal AUROCs (failure positive), window c = min(L, ceil(q * longest episode of the task in the
              cohort)), statistic computed over the first c calls: tce_runmean (mean TCE of calls 1..c-1, 0 if c = 1),
              tce_cumsum (sum of TCE of calls 0..c-1 = STAC-Single at c-1), acm_runmean (mean ACM of calls 0..c-1),
              acm_first (ACM of call 0). Pooling `pooled` (all pairs) and `same_task` (sum U / sum pairs within task,
              ties 0.5), subset all.
  ratio       median over failures / median over successes of the episode-mean TCE (calls >= 1) and ACM,
              per task and ALL.
  channels    (sets built from chunks; not the released pi0 features) channel decomposition: share of TCE (sum of
              squared overlap differences) and of ACM (sum of squares of the executed part) per action-dimension group
              (env7: translation 0-2, rotation 3-5, gripper 6; raw10: translation 0-2, rotation 3-8, gripper 9; env6:
              translation, rotation), (a) pooled over all calls k >= 1 of an outcome (`pooled`), (b) median / IQR over
              episodes of the per-episode share, overall and per decile of normalised time; gripper sign flips inside
              the overlap: share of compared overlap steps whose gripper command changes sign, and share of calls
              with at least one flip.
  direction   per signal (TCE over calls k >= 1, ACM over all calls) and window: (i) `early` = the first
              min(L, ceil(0.25 * longest episode of the task)) calls, (ii) `before_med_succ` = calls issued before the
              task's median env length of successful episodes (call k at env step k*s < median; at least the first
              call): episode-mean signal inside the window, median over failures and over successes, ratio
              failures / successes, pooled and same-task AUROC of the episode-window mean (failure positive; AUROCs
              "n/a (k failures)" with < 15 failures, C.MIN_FAIL_METRICS).
  spearman    Spearman rho of TCE vs ACM: pooled over all calls k >= 1 (`pooled_calls`) and median over episodes of
              the per-episode rho (`episode_median`, episodes with >= 5 calls >= 1).
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402
from wm_an.metrics import u_pairs  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

COL_FAIL, COL_SUCC = "#eb6834", "#2a78d6"    # categorical slots 2 / 1 of the dataviz reference palette
TCE_UNDEF = "TCE undefined (no overlap)"


def tnum(t):
    return int(t.split("_")[1])


def decile_rows(eps, cohort, tce_ok=True):
    rows = []
    per = []
    for e in eps:
        L = e["length"]
        k = np.arange(L)
        dec = np.minimum(10 * k // L, 9)
        tce, acm = e["raw"][:, 1].astype(float), e["raw"][:, 0].astype(float)
        for d in range(10):
            m = dec == d
            mt = m & (k >= 1)
            per.append(dict(task=e["task_id"], label=e["label"], decile=d,
                            tce=tce[mt].mean() if mt.any() else np.nan, acm=acm[m].mean() if m.any() else np.nan))
    P = pd.DataFrame(per)
    for task in ["ALL"] + sorted(P.task.unique(), key=tnum):
        S = P if task == "ALL" else P[P.task == task]
        for sig in (["tce", "acm"] if tce_ok else ["acm"]):
            for d in range(10):
                med = {}
                for lab, out in [(1, "failure"), (0, "success")]:
                    x = S[(S.label == lab) & (S.decile == d)][sig].dropna().to_numpy()
                    if len(x):
                        med[out] = np.median(x)
                        rows.append(dict(section="decile", cohort=cohort, signal=sig, task=task, outcome=out, decile=d,
                                         median=med[out], q25=np.percentile(x, 25), q75=np.percentile(x, 75),
                                         n=len(x)))
                if len(med) == 2:
                    rows.append(dict(section="decile", cohort=cohort, signal=sig, task=task, outcome="ratio_fail_succ",
                                     decile=d, median=med["failure"] / med["success"] if med["success"] else np.nan))
    return rows


def channel_frame(tag, eps):
    """Per-call channel fields from the feature jsonl (same episodes / order as the official loader)."""
    keys = {e["key"] for e in eps}
    rows = []
    for p in sorted((C.feature_dir(tag) / "metrics_logs").glob("task_*.jsonl")):
        for r in C.read_jsonl(p):
            if r["key"] not in keys:
                continue
            L = len(r["steps"])
            for k, st in enumerate(r["steps"]):
                d = dict(key=r["key"], task=f"task_{r['task_id']}", label=int(not r["success"]), k=k, L=L,
                         decile=min(10 * k // L, 9))
                d.update({x: v for x, v in st.items() if x.startswith(("tce_sse_", "acm_ss_")) or x in
                          ("grip_flip", "n_overlap")})
                rows.append(d)
    return pd.DataFrame(rows)


def channel_rows(tag, eps, cohort, tce_ok):
    F = channel_frame(tag, eps)
    if not len(F) or not any(c.startswith("acm_ss_") for c in F.columns):
        return [dict(section="channels", cohort=cohort, signal="all", task="ALL",
                     note="no chunks in this feature set (released features): channel decomposition not available")]
    groups = [c[len("acm_ss_"):] for c in F.columns if c.startswith("acm_ss_")]
    rows = []
    outs = [(1, "failure"), (0, "success")]
    for feat, pre, sub in ([("tce", "tce_sse_", F[F.k >= 1])] if tce_ok else []) + [("acm", "acm_ss_", F)]:
        cols = [pre + g for g in groups]
        tot = sub[cols].sum(1)
        for lab, out in outs:
            S = sub[sub.label == lab]
            if not len(S):
                continue
            T = S[cols].sum(1)
            for g in groups:
                rows.append(dict(section="channels", cohort=cohort, signal=f"{feat}_share_{g}", task="ALL",
                                 outcome=out, pooling="pooled", value=float(S[pre + g].sum() / T.sum())
                                 if T.sum() > 0 else np.nan, n=len(S)))
            E = S.groupby("key")[cols].sum()
            E = E[E.sum(1) > 0]
            for g in groups:
                v = (E[pre + g] / E.sum(1)).to_numpy()
                rows.append(dict(section="channels", cohort=cohort, signal=f"{feat}_share_{g}", task="ALL",
                                 outcome=out, pooling="episode_median", value=float(np.median(v)) if len(v) else np.nan,
                                 q25=float(np.percentile(v, 25)) if len(v) else np.nan,
                                 q75=float(np.percentile(v, 75)) if len(v) else np.nan, n=len(v)))
            ED = S.groupby(["key", "decile"])[cols].sum()
            ED = ED[ED.sum(1) > 0]
            for g in groups:
                sh = (ED[pre + g] / ED.sum(1)).groupby(level="decile")
                for dcl, v in sh:
                    v = v.to_numpy()
                    rows.append(dict(section="channels", cohort=cohort, signal=f"{feat}_share_{g}", task="ALL",
                                     outcome=out, pooling="episode_median", decile=int(dcl), value=float(np.median(v)),
                                     q25=float(np.percentile(v, 25)), q75=float(np.percentile(v, 75)), n=len(v)))
        del tot
    if tce_ok and "grip" in groups:
        sub = F[(F.k >= 1) & (F.n_overlap > 0)]
        for lab, out in outs:
            S = sub[sub.label == lab]
            if not len(S):
                continue
            rows.append(dict(section="channels", cohort=cohort, signal="grip_flip_step_share", task="ALL", outcome=out,
                             pooling="pooled", value=float(S.grip_flip.sum() / S.n_overlap.sum()), n=len(S)))
            rows.append(dict(section="channels", cohort=cohort, signal="grip_flip_call_share", task="ALL", outcome=out,
                             pooling="pooled", value=float((S.grip_flip > 0).mean()), n=len(S)))
    return rows


def direction_rows(eps, cohort, tce_ok, meta):
    s_ = int(meta["s"])
    tmax, med = {}, {}
    for e in eps:
        tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
    for t in tmax:
        v = [(e["length_env"] if e.get("length_env", -1) > 0 else e["length"] * s_) for e in eps
             if e["task_id"] == t and e["label"] == 0]
        med[t] = float(np.median(v)) if v else np.nan
    y = np.array([e["label"] for e in eps])
    tasks = np.array([e["task_id"] for e in eps])
    na = C.na_cell(int(y.sum()), len(y))
    rows = []
    for win in ["early", "before_med_succ"]:
        cut = []
        for e in eps:
            if win == "early":
                c = min(e["length"], max(1, math.ceil(0.25 * tmax[e["task_id"]])))
            else:
                m = med[e["task_id"]]
                c = e["length"] if not np.isfinite(m) else min(e["length"], max(1, int(math.ceil(m / s_))))
            cut.append(c)
        for sig in (["tce", "acm"] if tce_ok else ["acm"]):
            v = []
            for e, c in zip(eps, cut):
                if sig == "tce":
                    x = e["raw"][1:c, 1].astype(float)
                    v.append(float(x.mean()) if len(x) else np.nan)
                else:
                    v.append(float(e["raw"][:c, 0].astype(float).mean()))
            v = np.array(v)
            ok = np.isfinite(v)
            mf = float(np.median(v[ok & (y == 1)])) if (ok & (y == 1)).any() else np.nan
            msu = float(np.median(v[ok & (y == 0)])) if (ok & (y == 0)).any() else np.nan
            r = dict(section="direction", cohort=cohort, signal=sig, task="ALL", window=win, median_fail=mf,
                     median_succ=msu, ratio=mf / msu if msu else np.nan, n_fail=int((ok & (y == 1)).sum()),
                     n_succ=int((ok & (y == 0)).sum()), mean_window_calls=float(np.mean(cut)))
            if na:
                r.update(note=na)
            else:
                U, P = u_pairs(v[ok], y[ok])
                uw = pw = 0.
                for t in np.unique(tasks):
                    mk = ok & (tasks == t)
                    u, p = u_pairs(v[mk], y[mk])
                    uw += u
                    pw += p
                r.update(auroc_pooled=100 * U / P if P else np.nan, auroc_same_task=100 * uw / pw if pw else np.nan)
            rows.append(r)
    return rows


def window_stat(e, sig, c):
    tce, acm = e["raw"][:, 1].astype(float), e["raw"][:, 0].astype(float)
    if sig == "tce_runmean":
        return float(tce[1:c].mean()) if c > 1 else 0.0
    if sig == "tce_cumsum":
        return float(tce[:c].sum())
    if sig == "acm_runmean":
        return float(acm[:c].mean())
    if sig == "acm_first":
        return float(acm[0])
    raise ValueError(sig)


def auroc_rows(eps, cohort, tce_ok=True):
    tmax = {}
    for e in eps:
        tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
    y = np.array([e["label"] for e in eps])
    tasks = np.array([e["task_id"] for e in eps])
    rows = []
    na = C.na_cell(int(y.sum()), len(y))
    if na:
        return [dict(section="auroc", cohort=cohort, signal="all", task="ALL", note=na)]
    for q in C.QS:
        cut = [min(e["length"], max(1, math.ceil(q * tmax[e["task_id"]]))) for e in eps]
        for sig in (["tce_runmean", "tce_cumsum"] if tce_ok else []) + ["acm_runmean", "acm_first"]:
            v = np.array([window_stat(e, sig, c) for e, c in zip(eps, cut)])
            U, P = u_pairs(v, y)
            uw = pw = 0.
            for t in np.unique(tasks):
                m = tasks == t
                u, p = u_pairs(v[m], y[m])
                uw += u
                pw += p
            rows.append(dict(section="auroc", cohort=cohort, signal=sig, task="ALL", q=q, pooling="pooled",
                             value=100 * U / P if P else np.nan, n=P))
            rows.append(dict(section="auroc", cohort=cohort, signal=sig, task="ALL", q=q, pooling="same_task",
                             value=100 * uw / pw if pw else np.nan, n=pw))
    return rows


def ratio_spearman_rows(eps, cohort, tce_ok=True):
    rows = []
    em = pd.DataFrame([dict(task=e["task_id"], label=e["label"], tce=e["raw"][1:, 1].astype(float).mean(),
                            acm=e["raw"][:, 0].astype(float).mean()) for e in eps])
    for task in ["ALL"] + sorted(em.task.unique(), key=tnum):
        S = em if task == "ALL" else em[em.task == task]
        for sig in (["tce", "acm"] if tce_ok else ["acm"]):
            f, s = S[S.label == 1][sig], S[S.label == 0][sig]
            rows.append(dict(section="ratio", cohort=cohort, signal=f"episode_mean_{sig}", task=task,
                             value=f.median() / s.median() if len(f) and len(s) and s.median() else np.nan,
                             median_fail=f.median() if len(f) else np.nan, median_succ=s.median() if len(s) else np.nan,
                             n_fail=len(f), n_succ=len(s)))
    if not tce_ok:
        rows.append(dict(section="spearman", cohort=cohort, signal="tce_vs_acm", task="ALL", pooling="pooled_calls",
                         note=TCE_UNDEF))
        return rows
    tce = np.concatenate([e["raw"][1:, 1] for e in eps]).astype(float)
    acm = np.concatenate([e["raw"][1:, 0] for e in eps]).astype(float)
    rows.append(dict(section="spearman", cohort=cohort, signal="tce_vs_acm", task="ALL", pooling="pooled_calls",
                     value=float(spearmanr(tce, acm).statistic), n=len(tce)))
    per = [spearmanr(e["raw"][1:, 1], e["raw"][1:, 0]).statistic for e in eps if e["length"] >= 6]
    per = np.array([p for p in per if np.isfinite(p)])
    rows.append(dict(section="spearman", cohort=cohort, signal="tce_vs_acm", task="ALL", pooling="episode_median",
                     value=float(np.median(per)), q25=float(np.percentile(per, 25)), q75=float(np.percentile(per, 75)),
                     n=len(per)))
    return rows


def geometry(tag, eps):
    meta = C.load_feature_meta(tag)
    L = np.array([e["length"] for e in eps])
    Le = np.array([e["length_env"] for e in eps])
    y = np.array([e["label"] for e in eps])
    env_ok = (Le > 0).all()
    return dict(tag=tag, policy=meta["policy"], H=meta["H"], s=meta["s"], overlap=meta["H"] - meta["s"],
                tce_defined=bool(meta.get("tce_defined", meta["H"] > meta["s"])),
                overlap_fraction=(meta["H"] - meta["s"]) / meta["H"], action_dim=meta["action_dim"],
                n_episodes=len(eps), n_fail=int(y.sum()), success_rate=float(1 - y.mean()),
                calls_mean=float(L.mean()), calls_mean_fail=float(L[y == 1].mean()), calls_mean_succ=float(L[y == 0].mean()),
                env_steps_mean=float(Le.mean()) if env_ok else float((L * meta["s"]).mean()),
                env_steps_source="recorded" if env_ok else "approx = calls x s (not in the released features)",
                max_env_steps=meta.get("max_env_steps"))


def figures(df, tag, out, tce_ok=True):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    D = df[(df.section == "decile") & (df.cohort == "all")]
    x = np.arange(10) * 10 + 5

    def panel(ax, S, sig, title, legend):
        for out_, col in [("failure", COL_FAIL), ("success", COL_SUCC)]:
            s = S[(S.signal == sig) & (S.outcome == out_)].sort_values("decile")
            if not len(s):
                continue
            xx = s.decile.to_numpy() * 10 + 5
            ax.fill_between(xx, s.q25, s.q75, color=col, alpha=0.18, linewidth=0)
            ax.plot(xx, s["median"], color=col, lw=2, marker="o", ms=4, label=out_)
        ax.set_title(title, fontsize=9)
        ax.grid(alpha=0.25, lw=0.5)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        if legend:
            ax.legend(frameon=False, fontsize=8)

    def undef(ax):
        ax.text(0.5, 0.5, TCE_UNDEF, ha="center", va="center", transform=ax.transAxes, fontsize=9)
        ax.set_title("TCE (chunk_mse)", fontsize=9)
        ax.set_yticks([])

    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
    S = D[D.task == "ALL"]
    if tce_ok:
        panel(axs[0], S, "tce", "TCE (chunk_mse), calls >= 1", True)
    else:
        undef(axs[0])
    panel(axs[1], S, "acm", "ACM (action_norm)", not tce_ok)
    for ax in axs:
        ax.set_xlabel("normalised episode time (%), decile centre")
        ax.set_xticks(x[::2])
    axs[0].set_ylabel("per-episode decile mean\nmedian and IQR over episodes")
    fig.suptitle(f"{tag}: signals by outcome (pooled over tasks)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "signals.png", dpi=130)
    plt.close(fig)
    tasks = sorted([t for t in D.task.unique() if t != "ALL"], key=tnum)
    fig, axs = plt.subplots(2, len(tasks), figsize=(2.1 * len(tasks), 4.6), sharex=True)
    for j, t in enumerate(tasks):
        S = D[D.task == t]
        if tce_ok:
            panel(axs[0, j], S, "tce", f"{t} TCE", j == 0)
        else:
            undef(axs[0, j])
        panel(axs[1, j], S, "acm", f"{t} ACM", j == 0 and not tce_ok)
        axs[1, j].set_xticks([0, 50, 100])
    fig.suptitle(f"{tag}: per task (median and IQR over episodes; x = normalised time %)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "signals_by_task.png", dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--allow-incomplete", action="store_true", help="never for reported results")
    a = ap.parse_args()
    fm = C.load_feature_meta(a.tag)
    if fm.get("complete") is False and not a.allow_incomplete:
        sys.exit(f"REFUSED: feature set {a.tag} is incomplete; rebuild it with wm_an_features.py when complete.")
    eps = load_cohort(a.tag)
    meta = C.load_feature_meta(a.tag)
    tce_ok = bool(meta.get("tce_defined", meta["H"] > meta["s"]))
    cohorts = [("all", eps)]
    if len({e["seed"] for e in eps}) > 1:
        cohorts.append(("seed0", [e for e in eps if e["seed"] == 0]))
    rows = []
    for name, E in cohorts:
        rows += decile_rows(E, name, tce_ok) + auroc_rows(E, name, tce_ok) + ratio_spearman_rows(E, name, tce_ok)
    rows += channel_rows(a.tag, eps, "all", tce_ok)
    rows += direction_rows(eps, "all", tce_ok, meta)
    if not tce_ok:
        rows.append(dict(section="note", cohort="all", signal="tce", task="ALL", note=TCE_UNDEF + f": s = H = {meta['s']}, "
                         "the official chunk_mse is 0.0 at every call; no TCE statistic is computed"))
        print(f"{a.tag}: {TCE_UNDEF} (s = H = {meta['s']}); TCE statistics omitted")
    if C.na_cell(meta):
        print(f"{a.tag}: single-signal AUROCs {C.na_cell(meta)}")
    if meta["n_fail"] == 0 or meta["n_fail"] == meta["n_episodes"]:
        print(f"{a.tag}: only one outcome class ({meta['n_fail']} failures of {meta['n_episodes']}): AUROCs / ratios undefined")
    df = pd.DataFrame(rows)
    out = C.RES / a.tag
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "signals.csv", index=False, float_format="%.6g")
    g = geometry(a.tag, eps)
    pd.DataFrame([g]).to_csv(out / "geometry.csv", index=False, float_format="%.6g")
    figures(df, a.tag, out, tce_ok)
    print(pd.DataFrame([g]).T.to_string())
    A = df[(df.section == "auroc") & df.value.notna()] if "value" in df else df.iloc[:0]
    if len(A):
        print(A.pivot_table(index=["cohort", "signal"], columns=["pooling", "q"], values="value").round(1).to_string())
    R = df[(df.section == "ratio") & (df.task == "ALL")]
    print(R[["cohort", "signal", "value", "median_fail", "median_succ"]].to_string(index=False))
    if tce_ok:
        print(df[df.section == "spearman"][["cohort", "pooling", "value", "n"]].to_string(index=False))
    Dr = df[df.section == "direction"]
    print(Dr[[c for c in ["signal", "window", "median_fail", "median_succ", "ratio", "auroc_pooled", "auroc_same_task",
                          "note"] if c in Dr]].to_string(index=False))
    Ch = df[(df.section == "channels") & (df.get("decile").isna() if "decile" in df else True)]
    if "value" in Ch and Ch.value.notna().any():
        print(Ch[Ch.value.notna()].pivot_table(index=["signal"], columns=["outcome", "pooling"], values="value")
              .round(3).to_string())
    else:
        print(Ch[["section", "note"]].to_string(index=False))


if __name__ == "__main__":
    main()
