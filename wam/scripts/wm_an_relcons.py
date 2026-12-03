"""[exp-an] P18: motion-normalised, training-free consistency score r_k = sqrt(TCE_k) / ACM_k (env6: arm motion only).

Usage: python scripts/wm_an_relcons.py [TAG ...] [--out-stem NAME]
       (default tags: lwL_env6 smolvla_lw_env6 smS_env6 pi05_full_env6 c3B_env6)
Out:   results/an/<NAME>.{csv,md}, default NAME = relcons (P18). No training; single process (CPU).

Per query k >= 1 of the env6 feature set (TCE_k = official chunk_mse, ACM_k = official action_norm, both without the
gripper dimension): r_k = sqrt(TCE_k) / max(ACM_k, floor) and (free variant) q_k = TCE_k / max(ACM_k, floor)^2.
FLOOR RULE (fixed before any AUROC was computed, JOURNAL 2026-11-21 09:11): floor = 1st percentile of ACM_k pooled
over all queries k >= 1 of the set's SUCCESSFUL episodes; queries with ACM_k < floor are clamped to the floor (no
query dropped); the number of clamped queries is reported per set. Query 0 has no TCE (TCE_0 = 0, r_0 = q_0 = 0).
Conventions = wm_an_signals.py (all episodes of the set, failure positive, ties 0.5; pooled = all pairs, same-task =
sum U / sum pairs within task):
  windows q = 0.25 / 0.5 / 1.0: c = min(L, ceil(q * longest episode of the task)) queries; <x>_runmean = mean of x over
    queries 1..c-1 (0 if c = 1), <x>_cumsum = sum over queries 0..c-1 (= running maximum of the cumulative sum, i.e.
    the STAC-style score at the window end)   [the `auroc` section of signals.csv / "Single-signal AUROCs"];
  window before_med_succ: queries issued before the task's median env length of successful episodes (query k at env
    step k*s; at least query 0); runmean = mean over queries 1..c-1, episodes with an empty window excluded
    [the `direction` section / Table 5]; cumsum as above.
The raw env6 TCE versions (tce_runmean, tce_cumsum) come from the same code path and are ASSERTED equal to the set's
signals.csv (auroc rows at every q; direction rows tce, windows early and before_med_succ) to 1e-5 relative
(signals.csv stores 6 significant digits).
Ratio rows: median over failures / median over successes of the episode-mean r (queries 1..c-1) in the early window
(q = 0.25 cut) and over the whole episode (as Table 5 for TCE).
Bootstrap: wm_an.bootstrap.run_bootstrap (2,000 draws; [init] = (task, init) groups resampled within task, [task] =
tasks resampled), same draws for all signals of a set -> paired differences r - TCE (runmean, cumsum), q = 0.25.
Light-WAM (lwL_env6): per-task same-task AUROC of r_cumsum (and tce_cumsum) at q = 0.25, tasks with >= 5 failures.
AUROCs are "n/a (k failures)" below 15 failures (C.MIN_FAIL_METRICS).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import bootstrap as BS  # noqa: E402
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402
from wm_an.metrics import u_pairs  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

TAGS = ["lwL_env6", "smolvla_lw_env6", "smS_env6", "pi05_full_env6", "c3B_env6"]
SIGNALS = ["r_runmean", "r_cumsum", "tce_runmean", "tce_cumsum", "q_runmean", "q_cumsum"]
WINDOWS = [("q025", 0.25), ("q050", 0.5), ("q100", 1.0), ("before_med_succ", None)]
NAMES = {"lwL_env6": "Light-WAM", "smolvla_lw_env6": "SmolVLA", "smS_env6": "SmolVLA arm S",
         "pi05_full_env6": "π0.5 (earlier run)", "c3B_env6": "Cosmos3-Edge B",
         "c3A2_env6": "Cosmos3-Edge official setting, two noise seeds"}


def per_query(eps):
    """Per episode arrays tce, acm (float64), the floor, and r, q per query (index 0 = query 0)."""
    succ_acm = np.concatenate([e["raw"][1:, 0].astype(float) for e in eps if e["label"] == 0])
    floor = float(np.percentile(succ_acm, 1))
    n_q = n_cl = n_cl_f = n_q_f = 0
    for e in eps:
        tce, acm = e["raw"][:, 1].astype(float), e["raw"][:, 0].astype(float)
        den = np.maximum(acm, floor)
        r, q = np.sqrt(tce) / den, tce / den ** 2
        r[0] = q[0] = 0.0
        e["_x"] = dict(tce=tce, r=r, q=q)
        cl = int((acm[1:] < floor).sum())
        n_q += len(acm) - 1
        n_cl += cl
        if e["label"] == 1:
            n_q_f += len(acm) - 1
            n_cl_f += cl
    return floor, dict(n_queries=n_q, n_clamped=n_cl, share_clamped=n_cl / n_q, n_queries_fail=n_q_f,
                       n_clamped_fail=n_cl_f)


def cuts(eps, meta):
    s = int(meta["s"])
    tmax, med = {}, {}
    for e in eps:
        tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
    for t in tmax:
        v = [(e["length_env"] if e.get("length_env", -1) > 0 else e["length"] * s) for e in eps
             if e["task_id"] == t and e["label"] == 0]
        med[t] = float(np.median(v)) if v else np.nan
    out = {}
    for name, q in WINDOWS:
        if q is not None:
            out[name] = [min(e["length"], max(1, math.ceil(q * tmax[e["task_id"]]))) for e in eps]
        else:
            out[name] = [e["length"] if not np.isfinite(med[e["task_id"]]) else
                         min(e["length"], max(1, int(math.ceil(med[e["task_id"]] / s)))) for e in eps]
    return out


def stat(e, sig, c, direction):
    x = e["_x"][sig.split("_")[0]]
    if sig.endswith("_cumsum"):
        return float(x[:c].sum())
    if c > 1:
        return float(x[1:c].mean())
    return np.nan if direction else 0.0


def aucs(v, y, tasks):
    ok = np.isfinite(v)
    U, P = u_pairs(v[ok], y[ok])
    uw = pw = 0.
    for t in np.unique(tasks):
        m = ok & (tasks == t)
        u, p = u_pairs(v[m], y[m])
        uw, pw = uw + u, pw + p
    return (100 * U / P if P else np.nan), (100 * uw / pw if pw else np.nan), int(ok.sum())


def check_tce(tag, R):
    S = pd.read_csv(C.RES / tag / "signals.csv")
    S = S[S.cohort == "all"]
    n = 0
    for name, q in WINDOWS:
        for sig in ["tce_runmean", "tce_cumsum"]:
            mine = R[(R.signal == sig) & (R.window == name)].iloc[0]
            if q is not None:
                for pool, col in [("pooled", "auroc_pooled"), ("same_task", "auroc_same_task")]:
                    ref = S[(S.section == "auroc") & (S.signal == sig) & (S.q == q) & (S.pooling == pool)].value
                    assert len(ref) == 1, (tag, sig, q, pool)
                    assert abs(float(ref.iloc[0]) - mine[col]) <= 1e-5 * abs(mine[col]), (tag, sig, q, pool, ref.iloc[0], mine[col])
                    n += 1
            if sig == "tce_runmean" and name in ("q025", "before_med_succ"):
                win = "early" if name == "q025" else "before_med_succ"
                mine_d = R[(R.signal == sig) & (R.window == name)].iloc[0] if name != "q025" else \
                    R[(R.signal == "tce_runmean_dir") & (R.window == "q025")].iloc[0]
                ref = S[(S.section == "direction") & (S.signal == "tce") & (S.window == win)]
                assert len(ref) == 1, (tag, win)
                for col in ["auroc_pooled", "auroc_same_task"]:
                    assert abs(float(ref[col].iloc[0]) - mine_d[col]) <= 1e-5 * abs(mine_d[col]), (tag, win, col, ref[col].iloc[0],
                                                                                    mine_d[col])
                    n += 1
    return n


def one(tag):
    meta = C.load_feature_meta(tag)
    assert meta.get("space") == "env6", (tag, meta.get("space"))
    eps = load_cohort(tag)
    y = np.array([e["label"] for e in eps])
    tasks = np.array([e["task_id"] for e in eps])
    floor, fl = per_query(eps)
    cut = cuts(eps, meta)
    na = C.na_cell(int(y.sum()), len(y))
    rows, vals = [], {}
    for name, _ in WINDOWS:
        dirn = name == "before_med_succ"
        for sig in SIGNALS + (["tce_runmean_dir"] if name == "q025" else []):
            base = sig.replace("_dir", "")
            v = np.array([stat(e, base, c, dirn or sig.endswith("_dir")) for e, c in zip(eps, cut[name])])
            vals[(sig, name)] = v
            p, st, nv = aucs(v, y, tasks)
            rows.append(dict(set=tag, name=NAMES.get(tag, tag), signal=sig, window=name, auroc_pooled=p,
                             auroc_same_task=st, n_episodes=nv, n_fail=int(y[np.isfinite(v)].sum()),
                             floor=floor, **fl, note=na or ""))
    R = pd.DataFrame(rows)
    n_assert = check_tce(tag, R)
    R = R[R.signal != "tce_runmean_dir"].copy()
    if na:
        R["auroc_pooled"] = R["auroc_same_task"] = np.nan
    # ratio failures / successes of the median episode-mean r (queries 1..c-1), early (q = 0.25 cut) and whole episode
    for wname, cc in [("early", cut["q025"]), ("whole", [e["length"] for e in eps])]:
        v = np.array([stat(e, "r_runmean", c, True) for e, c in zip(eps, cc)])
        ok = np.isfinite(v)
        mf, ms = float(np.median(v[ok & (y == 1)])), float(np.median(v[ok & (y == 0)]))
        R = pd.concat([R, pd.DataFrame([dict(set=tag, name=NAMES.get(tag, tag), signal="r_episode_mean_ratio",
                                             window=wname, median_fail=mf, median_succ=ms, ratio_fail_succ=mf / ms,
                                             n_episodes=int(ok.sum()), n_fail=int((ok & (y == 1)).sum()),
                                             floor=floor, **fl)])], ignore_index=True)
    # bootstrap at q = 0.25 (same draws for all signals -> paired differences)
    if not na:
        groups = {e["group"]: e["task_id"] for e in eps}
        win = pd.concat([pd.DataFrame(dict(detector=sig, fold="all", seed="0", audit_id=[e["audit_id"] for e in eps],
                                           group=[e["group"] for e in eps], task_id=tasks, label=y,
                                           length=[e["length"] for e in eps], v_q025=vals[(sig, "q025")],
                                           rawcut_q025=0))
                         for sig in ["r_runmean", "r_cumsum", "tce_runmean", "tce_cumsum"]], ignore_index=True)
        old = BS.DIFFS
        BS.DIFFS = [("r_runmean", "tce_runmean"), ("r_cumsum", "tce_cumsum")]
        try:
            B = pd.DataFrame(BS.run_bootstrap(win, groups))
        finally:
            BS.DIFFS = old
        B = B[(B.metric == "auroc_same_task") & (B.subset == "all")]
        for r in B.itertuples():
            m = (R.signal == r.detector) & (R.window == "q025")
            if r.kind_of_row == "single":
                assert abs(r.point - float(R.loc[m, "auroc_same_task"].iloc[0])) < 1e-9, (tag, r.detector)
                R.loc[m, ["boot_same_task_init_lo", "boot_same_task_init_hi", "boot_same_task_task_lo",
                          "boot_same_task_task_hi"]] = [r.init_lo, r.init_hi, r.task_lo, r.task_hi]
            else:
                R = pd.concat([R, pd.DataFrame([dict(set=tag, name=NAMES.get(tag, tag), signal=r.detector.replace(" ", ""),
                                                     window="q025", diff_same_task=r.point, boot_same_task_init_lo=r.init_lo,
                                                     boot_same_task_init_hi=r.init_hi, boot_same_task_task_lo=r.task_lo,
                                                     boot_same_task_task_hi=r.task_hi, floor=floor, **fl)])],
                              ignore_index=True)
    # Light-WAM: per-task same-task AUROC at q = 0.25, tasks with >= 5 failures
    if tag == "lwL_env6" and not na:
        for t in sorted(np.unique(tasks), key=lambda x: int(x.split("_")[1])):
            m = tasks == t
            if int(y[m].sum()) < 5:
                continue
            row = dict(set=tag, name=NAMES[tag], signal="per_task", window="q025", task=t, n_episodes=int(m.sum()),
                       n_fail=int(y[m].sum()), floor=floor)
            for sig in ["r_cumsum", "tce_cumsum"]:
                u, p = u_pairs(vals[(sig, "q025")][m], y[m])
                row[f"{sig}_same_task"] = 100 * u / p
            R = pd.concat([R, pd.DataFrame([row])], ignore_index=True)
    print(f"{tag}: floor {floor:.6g}; clamped queries {fl['n_clamped']} of {fl['n_queries']}; "
          f"{n_assert} TCE values reproduced signals.csv", flush=True)
    return R


def fmt(v, nd=1):
    return "" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{nd}f}"


def render(R):
    L = ["# P18: motion-normalised consistency r = sqrt(TCE) / ACM (env6, training-free)", "",
         "Generated by `scripts/wm_an_relcons.py` (definitions in its docstring). Per query k >= 1: r_k = sqrt(TCE_k) / "
         "max(ACM_k, floor), q_k = TCE_k / max(ACM_k, floor)^2, env6 (no gripper). Floor rule, fixed before any AUROC: "
         "1st percentile of ACM_k over all queries k >= 1 of the set's successful episodes; queries below it are clamped "
         "to the floor (none dropped). All episodes of the set; failure positive; pooled and same-task AUROC (x100) as "
         "the Single-signal AUROCs (windows q) and Table 5 (window before_med_succ: queries before the task's median "
         "success length; runmean over queries >= 1, empty windows excluded). runmean = mean over queries 1..c-1, cumsum "
         "= sum over queries 0..c-1 (STAC-style, value at the window end). The tce_* rows come from the same code and "
         "reproduce signals.csv of each env6 set (asserted to its 6 stored significant digits). Brackets: 95 % group bootstrap, 2,000 draws, [init] = "
         "(task, init) groups within task, [task] = tasks.", "", "## Floor per set", "",
         "| set | floor (ACM, env6) | queries k >= 1 | clamped | share | clamped in failures (of queries) |",
         "|---|---|---|---|---|---|"]
    for tag, g in R.groupby("set", sort=False):
        r = g.iloc[0]
        L.append(f"| {r['name']} ({tag}) | {r.floor:.4g} | {int(r.n_queries)} | {int(r.n_clamped)} | "
                 f"{100 * r.share_clamped:.2f} % | {int(r.n_clamped_fail)} of {int(r.n_queries_fail)} |")
    L += ["", "## AUROC (set x signal x window)", "",
          "| set | signal | window | episodes | failures | pooled | same-task | same-task 95 % [init] | [task] |",
          "|---|---|---|---|---|---|---|---|---|"]
    A = R[R.signal.isin(SIGNALS)]
    for r in A.itertuples():
        if r.note:
            pp = st = r.note
        else:
            pp, st = fmt(r.auroc_pooled), fmt(r.auroc_same_task)
        bi = f"[{fmt(r.boot_same_task_init_lo)}, {fmt(r.boot_same_task_init_hi)}]" \
            if "boot_same_task_init_lo" in R and np.isfinite(getattr(r, "boot_same_task_init_lo", np.nan)) else ""
        bt = f"[{fmt(r.boot_same_task_task_lo)}, {fmt(r.boot_same_task_task_hi)}]" \
            if "boot_same_task_task_lo" in R and np.isfinite(getattr(r, "boot_same_task_task_lo", np.nan)) else ""
        L.append(f"| {r.name} | {r.signal} | {r.window} | {int(r.n_episodes)} | {int(r.n_fail)} | {pp} | {st} | {bi} | {bt} |")
    D = R[R.signal.str.contains("-", regex=False)]
    if len(D):
        L += ["", "## Same-task AUROC difference r - raw TCE (q = 0.25, same episodes, same bootstrap draws)", "",
              "| set | difference | point | 95 % [init] | [task] |", "|---|---|---|---|---|"]
        for r in D.itertuples():
            L.append(f"| {r.name} | {r.signal} | {r.diff_same_task:+.1f} | [{r.boot_same_task_init_lo:+.1f}, "
                     f"{r.boot_same_task_init_hi:+.1f}] | [{r.boot_same_task_task_lo:+.1f}, {r.boot_same_task_task_hi:+.1f}] |")
    Q = R[R.signal == "r_episode_mean_ratio"]
    L += ["", "## Median episode-mean r, failures / successes", "",
          "| set | window | median failures | median successes | ratio | episodes | failures |", "|---|---|---|---|---|---|---|"]
    for r in Q.itertuples():
        L.append(f"| {r.name} | {r.window} | {r.median_fail:.4g} | {r.median_succ:.4g} | {r.ratio_fail_succ:.3f} | "
                 f"{int(r.n_episodes)} | {int(r.n_fail)} |")
    T = R[R.signal == "per_task"]
    if len(T):
        L += ["", "## Light-WAM: per-task same-task AUROC at q = 0.25 (tasks with >= 5 failures)", "",
              "| task | episodes | failures | r_cumsum | tce_cumsum |", "|---|---|---|---|---|"]
        for r in T.itertuples():
            L.append(f"| {r.task} | {int(r.n_episodes)} | {int(r.n_fail)} | {fmt(r.r_cumsum_same_task)} | {fmt(r.tce_cumsum_same_task)} |")
    return L


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="*")
    ap.add_argument("--out-stem", default="relcons", help="results/an/<stem>.{csv,md} (default relcons = P18's file)")
    a = ap.parse_args()
    tags = a.tags or TAGS
    R = pd.concat([one(t) for t in tags], ignore_index=True)
    R.to_csv(C.RES / f"{a.out_stem}.csv", index=False, float_format="%.10g")
    L = render(R)
    (C.RES / f"{a.out_stem}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
