"""[exp-an] Does the official early window leak test labels? Re-evaluation of saved predictions (no training).

Usage: python scripts/wm_an_window_check.py <tag> [...]
The official Table-1 score (_table1_core.score, lib_shared q_auc taskmax) uses, for every test episode, the window
min(L, ceil(0.25 * T_task)) with T_task = the longest episode of the task IN THE EVALUATED TEST SET. Failures run to the
step limit, so T_task is long in a test set that contains a failure of that task and short otherwise.
Windows (same saved predictions; protocol B seen-task folds, protocol A allseen splits, Afixed for pi0_released):
  official : T_task = longest TEST episode of the task in the run (asserted equal to the saved window scores);
  train    : T_task = longest TRAINING episode of the task in the run -- label-free w.r.t. the test set;
  all      : T_task = longest episode of the task in the whole data set (reference).
Per window: pooled and same-task AUROC (q = 0.25), pairs pooled within runs (folds x seeds) as Table 1; for
`official` and `train` the 95 % group-bootstrap intervals ((task, init) groups within task, 2,000 draws;
wm_an.bootstrap.run_bootstrap, as Table 1) of ActProbe - lookup (pooled) and ActProbe - STAC-Single (same-task); and
F1 / normalised first-alarm time (T-det) of ActProbe at alpha = 0.15 (mean +- population std over runs):
  official : lib_shared f1_at_alpha(taskmax) = Table 1 (window from test + validation task maxima);
  train    : threshold = fcp_tau of the validation successes' window maxima with the validation windows also fixed from
             the training split; test window maxima with the training-split window; T-det = official detection_metrics
             (whole episode, so it depends on the window only through the threshold).
Out: results/an/<tag>/window_check.{csv,md}, results/an/<tag>/window_check_folds.csv (window per run and task, with /
     without a failure of that task in the test set).
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402
from wm_an.metrics import fold_stats, snap  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DETS = ["actprobe", "task_prior", "stac", "clock"]
KIND = {"B": "seen", "A": "allseen", "Afixed": "allseen"}


def runs_of(tag, prot):
    base = C.PRED / tag / prot / KIND[prot]
    return sorted(p.name for p in base.iterdir() if (p / "partition.json").exists()) if base.exists() else []


def check(tag):
    import wm_an_run as R
    from lib_shared import metrics as LM
    from wm_an.bootstrap import run_bootstrap
    coh = {e["audit_id"]: e for e in load_cohort(tag, seeds=None)}
    groups = {}
    rows, detail, F = [], [], []
    for prot in ["B", "A", "Afixed"]:
        folds = runs_of(tag, prot)
        if not folds:
            continue
        cohp = coh if prot == "B" else {e["audit_id"]: e for e in load_cohort(tag, seeds=C.protocol_a_seeds(tag))}
        T_all = {}
        for e in cohp.values():
            T_all[e["task_id"]] = max(T_all.get(e["task_id"], 0), e["length"])
        Wsaved = pd.read_csv(C.PRED / tag / f"window_scores_{prot}.csv.gz", dtype={"seed": str, "fold": str})
        acc, Wrows = {}, []
        kind = KIND[prot]
        for fold in folds:
            fx = json.loads((C.PRED / tag / prot / kind / fold / "partition.json").read_text())
            T_tr = {}
            for i in fx["train"]:
                e = cohp[i]
                T_tr[e["task_id"]] = max(T_tr.get(e["task_id"], 0), e["length"])
            test = [cohp[i] for i in fx["test"]]
            val = [cohp[i] for i in fx["val"]]
            T_te = {}
            for e in test:
                T_te[e["task_id"]] = max(T_te.get(e["task_id"], 0), e["length"])
            for t in sorted(T_te, key=lambda x: int(x.split("_")[1])):
                te = [e for e in test if e["task_id"] == t]
                detail.append(dict(protocol=prot, fold=fold, task=t, n_test=len(te), n_fail_test=sum(e["label"] for e in te),
                                   cut_official=math.ceil(0.25 * T_te[t]), cut_train=math.ceil(0.25 * T_tr[t]),
                                   cut_all=math.ceil(0.25 * T_all[t])))
            y = np.array([e["label"] for e in test])
            tasks = np.array([e["task_id"] for e in test])
            L = np.array([e["length"] for e in test])
            Tsets = [("official", T_te), ("train", T_tr), ("all", T_all)]
            raw = {w: np.array([max(1, math.ceil(0.25 * T[e["task_id"]])) for e in test]) for w, T in Tsets}
            for det in DETS:
                for s in (R.model_seeds(prot) if det in C.DETECTORS_LEARNED else ["det"]):
                    d = R.run_dir(tag, prot, kind, fold, det, s)
                    pr = R.load_scores(d, "test")
                    assert [p["audit_id"] for p in pr] == fx["test"]
                    for w, _ in Tsets:
                        cut = np.minimum(L, raw[w])
                        v = np.array([float(p["scores"][:c].max()) for p, c in zip(pr, cut)])
                        if w == "official":
                            ref = Wsaved[(Wsaved.kind == kind) & (Wsaved.fold == fold) & (Wsaved.seed == str(s)) &
                                         (Wsaved.detector == det)]
                            assert np.allclose(ref.set_index("audit_id").loc[fx["test"], "v_q025"].to_numpy(), v,
                                               rtol=1e-8, atol=1e-9), (tag, prot, fold, det, s)
                        st = fold_stats(v, snap(v) if det in C.DETECTORS_LEARNED else v, y, tasks)
                        a_ = acc.setdefault((det, w), [0., 0., 0., 0.])
                        for j, k in enumerate(["u_pooled", "p_pooled", "u_within", "p_within"]):
                            a_[j] += st[k]
                        if w in ("official", "train"):
                            for e, vv, rc in zip(test, v, raw[w]):
                                Wrows.append(dict(window=w, fold=fold, seed=str(s), detector=det, audit_id=e["audit_id"],
                                                  group=e["group"], task_id=e["task_id"], label=e["label"],
                                                  length=e["length"], v_q025=vv, rawcut_q025=rc))
                    if det == "actprobe":
                        prv = R.load_scores(d, "val")
                        f_off = LM.f1_at_alpha(pr, prv, mode="taskmax", alpha=C.ALPHA, q=0.25)
                        dm_off = LM.detection_metrics(pr, f_off["tau"])
                        cv = [min(p["length"], max(1, math.ceil(0.25 * T_tr[p["task_id"]]))) for p in prv]
                        vs = [float(p["scores"][:c].max()) for p, c in zip(prv, cv) if p["label"] == 0]
                        tau = LM.fcp_tau(np.asarray(vs), C.ALPHA)
                        ct = np.minimum(L, raw["train"])
                        wt = np.array([float(p["scores"][:c].max()) for p, c in zip(pr, ct)])
                        from sklearn.metrics import f1_score
                        f1_tr = float(f1_score(y, (wt >= tau).astype(int)) * 100)
                        dm_tr = LM.detection_metrics(pr, tau)
                        F.append(dict(protocol=prot, fold=fold, seed=str(s), f1_official=f_off["f1"],
                                      tdet_official=dm_off["tdet"], f1_train=f1_tr, tdet_train=dm_tr["tdet"]))
        for e in cohp.values():
            groups[e["group"]] = e["task_id"]
        WB = pd.DataFrame(Wrows)
        boot = {}
        for w, wd in WB.groupby("window"):
            for r in run_bootstrap(wd, {g: t for g, t in groups.items() if g in set(wd.group)}):
                boot[(w, r["detector"], r["metric"], r["subset"])] = r
        Fd = pd.DataFrame(F)
        Fd = Fd[Fd.protocol == prot]
        for w in ["official", "train", "all"]:
            r = dict(tag=tag, protocol=prot, kind=kind, window=w, n_runs=len(Fd))
            for det in DETS:
                u, p, uw, pw = acc[(det, w)]
                r[f"{det}_pooled"] = 100 * u / p
                r[f"{det}_same_task"] = 100 * uw / pw if pw else np.nan
            r["actprobe_minus_lookup"] = r["actprobe_pooled"] - r["task_prior_pooled"]
            r["same_task_actprobe_minus_stac"] = r["actprobe_same_task"] - r["stac_same_task"]
            for name, key in [("actprobe_minus_lookup", ("actprobe - task_prior", "auroc", "all")),
                              ("same_task_actprobe_minus_stac", ("actprobe - stac", "auroc_same_task", "all"))]:
                b = boot.get((w,) + key)
                r[f"{name}_lo"] = b["init_lo"] if b else np.nan
                r[f"{name}_hi"] = b["init_hi"] if b else np.nan
            if w in ("official", "train") and len(Fd):
                for k in ["f1", "tdet"]:
                    v = Fd[f"{k}_{w}"].to_numpy(float)
                    r[f"{k}_mean"], r[f"{k}_std"] = float(np.nanmean(v)), float(np.nanstd(v))
            rows.append(r)
    D = pd.DataFrame(rows)
    out = C.RES / tag
    D.to_csv(out / "window_check.csv", index=False, float_format="%.6g")
    pd.DataFrame(detail).to_csv(out / "window_check_folds.csv", index=False)
    (out / "window_check.md").write_text("\n".join(md_table(D, f"Window check: {tag} ({C.status_label(C.load_feature_meta(tag))})")) + "\n")
    return D


def fmt(x, nd=1, sign=False):
    return "n/a" if x is None or not np.isfinite(x) else (f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}")


def md_table(D, title):
    L = [f"**{title}** — pooled early AUROC (q = 0.25, failure positive) under the official window (ceil(0.25 x "
         "longest TEST episode of the task)) and the label-free window (ceil(0.25 x longest TRAINING episode of the "
         "task)); pairs pooled within runs; [95 % group-bootstrap interval, (task, init) groups within task]. "
         "Protocol A runs share episodes (intervals indicative). Generated by `scripts/wm_an_window_check.py`.", "",
         "| data set | protocol | window | ActProbe | lookup | STAC-Single | clock | ActProbe − lookup [95 %] | "
         "same-task ActProbe | same-task STAC | same-task ActProbe − STAC [95 %] | F1@0.15 | T-det@0.15 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in D.itertuples():
        if r.window == "all":
            continue
        L.append(f"| {r.tag} | {r.protocol} ({r.kind}) | {'official' if r.window == 'official' else 'label-free (train)'} | "
                 f"{fmt(r.actprobe_pooled)} | {fmt(r.task_prior_pooled)} | {fmt(r.stac_pooled)} | {fmt(r.clock_pooled)} | "
                 f"{fmt(r.actprobe_minus_lookup, sign=True)} [{fmt(r.actprobe_minus_lookup_lo, sign=True)}, "
                 f"{fmt(r.actprobe_minus_lookup_hi, sign=True)}] | {fmt(r.actprobe_same_task)} | {fmt(r.stac_same_task)} | "
                 f"{fmt(r.same_task_actprobe_minus_stac, sign=True)} [{fmt(r.same_task_actprobe_minus_stac_lo, sign=True)}, "
                 f"{fmt(r.same_task_actprobe_minus_stac_hi, sign=True)}] | "
                 f"{fmt(getattr(r, 'f1_mean', np.nan))} ± {fmt(getattr(r, 'f1_std', np.nan))} | "
                 f"{fmt(getattr(r, 'tdet_mean', np.nan), 3)} ± {fmt(getattr(r, 'tdet_std', np.nan), 3)} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    a = ap.parse_args()
    allD = []
    for t in a.tags:
        if not (C.PRED / t / "B").exists() and not (C.PRED / t / "A").exists():
            print(f"{t}: no in-domain predictions; skipped")
            continue
        if C.indomain_state(t) != "current":
            print(f"{t}: in-domain predictions are not stamped for the current cohort ({C.indomain_state(t)}); skipped")
            continue
        D = check(t)
        allD.append(D)
        print("\n".join(md_table(D, t)[2:]))
    if allD and len(a.tags) > 1:      # cross-policy files (as committed in cb4afb4, now with intervals / F1 / T-det)
        A = pd.concat(allD)
        A.to_csv(C.RES / "window_check.csv", index=False, float_format="%.6g")
        (C.RES / "window_check.md").write_text("\n".join(md_table(A, "Window check, all sets")) + "\n")
        pd.concat([pd.read_csv(C.RES / t / "window_check_folds.csv").assign(tag=t) for t in A.tag.unique()]) \
            .to_csv(C.RES / "window_check_folds.csv", index=False)


if __name__ == "__main__":
    main()
