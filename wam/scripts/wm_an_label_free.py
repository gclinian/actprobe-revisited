"""[exp-an] Detectors that need no label of the target set, with (task, init)-group intervals (P19 (c)).

Usage: python scripts/wm_an_label_free.py <stem>    (e.g. c3A2; target set <stem>_env7)
Out:   results/an/<stem>/label_free.{csv,md}

At q = 0.25 (taskmax window of the target: ceil(0.25 x longest target episode of the task)), all target episodes:
  * transferred ActProbe models applied unchanged: c3B_env7 (arm B's 15 protocol-B seen-fold models, own
    normalisation = norm src) and pi0_bundled (the paper's 3 shipped checkpoints; norm src = unchanged, norm dst =
    label-free re-normalisation on the target), read from data/an/transfer/<src>__<tag>_episodes.csv.gz (window
    maximum w25 per model and episode, written by wm_an_transfer.py);
  * STAC-Single on the target (training-free; same window).
Pooled and same-task AUROC (failure positive, ties 0.5; learned scores snapped at 1e-6 for same-task, as
wm_an_transfer.py). For a set of models the statistic is the pair-pooled AUROC over the models (pairs within one
model), which equals the mean over models because every model is scored on the same episodes. Intervals:
wm_an.bootstrap.run_bootstrap (2,000 draws, [init] = (task, init) groups resampled within task, [task] = tasks),
the same draws for the detector and STAC -> paired difference detector - STAC. Points are asserted equal to the
transfer csv (mean over models of auroc_q025 / same_task_q025; STAC: ref_all_stac_*). "n/a (k failures)" below 15.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import bootstrap as BS  # noqa: E402
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402
from wm_an.detectors import free_scores  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SOURCES = [("c3B_env7", "src", "ActProbe trained on arm B, unchanged"),
           ("pi0_bundled", "src", "shipped pi0 ActProbe, unchanged"),
           ("pi0_bundled", "dst", "shipped pi0 ActProbe, label-free re-normalised")]


def stac_w25(eps):
    from lib_shared import metrics
    sc = free_scores("stac", eps, eps)
    tm = {}
    for e in eps:
        tm[e["task_id"]] = max(tm.get(e["task_id"], 0), e["length"])
    return np.array([metrics.quantile_max(x, e["length"], metrics.task_max_cutoff(tm[e["task_id"]], .25, e["length"]))
                     for x, e in zip(sc, eps)])


def main(stem):
    tag = f"{stem}_env7"
    eps = load_cohort(tag)
    y = np.array([e["label"] for e in eps])
    na = C.na_cell(int(y.sum()), len(y))
    out = C.RES / stem
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    if na:
        rows.append(dict(set=tag, note=na))
    else:
        groups = {e["group"]: e["task_id"] for e in eps}
        base = pd.DataFrame(dict(audit_id=[e["audit_id"] for e in eps], group=[e["group"] for e in eps],
                                 task_id=[e["task_id"] for e in eps], label=y, length=[e["length"] for e in eps],
                                 rawcut_q025=0, fold="all"))
        stac = base.assign(detector="stac", seed="0", v_q025=stac_w25(eps))
        for src, norm, name in SOURCES:
            p = C.DATA_AN / "transfer" / f"{src}__{tag}_episodes.csv.gz"
            t = C.RES / "transfer" / f"{src}__{tag}.csv"
            if not p.exists() or not t.exists():
                rows.append(dict(set=tag, source=src, norm=norm, name=name, note="no transfer run"))
                continue
            D = pd.read_csv(p)
            D = D[D.norm == norm]
            assert set(D.audit_id) == set(base.audit_id), (src, norm, "episodes differ from the cohort")
            act = base.merge(D[["audit_id", "model", "w25"]], on="audit_id").rename(columns={"model": "seed", "w25": "v_q025"})
            act["detector"] = "actprobe"
            old = BS.DIFFS
            BS.DIFFS = [("actprobe", "stac")]
            try:
                B = pd.DataFrame(BS.run_bootstrap(pd.concat([act, stac], ignore_index=True), groups))
            finally:
                BS.DIFFS = old
            B = B[B.subset == "all"]
            T = pd.read_csv(t)
            T = T[(T.detector == "actprobe") & (T.norm == norm)]
            if "inputs" in T:
                T = T[T["inputs"].fillna("full") == "full"]
            ref = {("actprobe", "auroc"): T.auroc_q025.mean(), ("actprobe", "auroc_same_task"): T.same_task_q025.mean(),
                   ("stac", "auroc"): T.ref_all_stac_auroc_q025.iloc[0],
                   ("stac", "auroc_same_task"): T.ref_all_stac_same_task_q025.iloc[0]}
            std = {"auroc": T.auroc_q025.std(ddof=0), "auroc_same_task": T.same_task_q025.std(ddof=0)}
            for r in B.itertuples():
                det = "stac" if r.detector == "stac" else ("actprobe" if r.kind_of_row == "single" else "diff")
                if det != "diff":
                    assert abs(r.point - ref[(det, r.metric)]) < 1e-4, (src, norm, det, r.metric, r.point, ref[(det, r.metric)])
                if det == "stac" and any(x["detector"] == "STAC-Single" and x["metric"] == r.metric for x in rows):
                    continue
                rows.append(dict(set=tag, source="-" if det == "stac" else src, norm="-" if det == "stac" else norm,
                                 name="STAC-Single" if det == "stac" else (name if det == "actprobe" else f"{name} - STAC-Single"),
                                 detector="STAC-Single" if det == "stac" else ("actprobe" if det == "actprobe" else "actprobe - stac"),
                                 metric=r.metric, point=r.point,
                                 std_over_models=std[r.metric] if det == "actprobe" else np.nan,
                                 n_models=int(T.model.nunique()) if det != "stac" else 1,
                                 init_lo=r.init_lo, init_hi=r.init_hi, task_lo=r.task_lo, task_hi=r.task_hi,
                                 n_failures=int(y.sum()), n_episodes=len(y)))
    R = pd.DataFrame(rows)
    R.to_csv(out / "label_free.csv", index=False, float_format="%.10g")
    st = C.status_label(C.load_feature_meta(tag))
    L = [f"**Label-free detectors on {tag} ({st}), q = 0.25, with group intervals** — generated by "
         f"`scripts/wm_an_label_free.py {stem}` (definitions in its docstring). AUROC x100; transferred models: "
         "pair-pooled over models = mean over models (± std over models); 95 % intervals [init] = (task, init) groups "
         "within task, [task] = tasks, 2,000 draws; differences on the same draws.", ""]
    if na:
        L.append(f"{na}: not computed.")
    else:
        L += ["| detector | metric | point | ± std over models | 95 % [init] | 95 % [task] | models |", "|---|---|---|---|---|---|---|"]
        f = lambda v: "" if not np.isfinite(v) else f"{v:.1f}"  # noqa: E731
        for r in R.itertuples():
            if isinstance(getattr(r, "note", None), str) and r.note:
                L.append(f"| {r.name} | - | {r.note} | | | | |")
                continue
            sgn = "+" if "-" in r.detector and r.point >= 0 else ""
            L.append(f"| {r.name} | {r.metric} | {sgn}{r.point:.1f} | {f(r.std_over_models)} | [{r.init_lo:.1f}, {r.init_hi:.1f}] | "
                     f"[{r.task_lo:.1f}, {r.task_hi:.1f}] | {r.n_models} |")
    (out / "label_free.md").write_text("\n".join(L) + "\n")
    print(f"wrote {out}/label_free.{{csv,md}} ({len(R)} rows)")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)
