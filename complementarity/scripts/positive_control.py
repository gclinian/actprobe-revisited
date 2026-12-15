"""W6 positive control (pre-registration section 6): linear probe on frozen DINOv3 features -> "a tracked object is
lifted" (label from simulator state; definition in comp/poscontrol.py).

Subcommands (run on a server after "source complementarity/env.sh"; all outputs under $COMP_WORK/poscontrol and
$COMP_WORK/out/04_controls; the run directory of parts 1-3 is only read):
    labels    [--workers 8]                 per-call labels of all 3,000 episodes, task summary, inclusion decision
    features                                feature matrix of the rendered calls (float16, same row order as labels)
    probe     --names image,tc,... [--workers W --threads T]   nested scene-grouped CV, out-of-fold scores
    evaluate  [--threads T]                 AUROC tables, stratified AUROC, shift curves, bootstrap intervals
    sheets                                  contact sheets (random examples, most confident errors)
    recompute --n 20 --label L              GPU: recompute features of random episodes from the frames and compare
    resummarize --label L                   rebuild recompute_summary_L.json from recompute_episodes_L.csv (no GPU)
    plot                                    shift_curve.png from shift_calls.csv and shift_steps_exploratory.csv
A STOP file in $COMP_WORK/poscontrol ends `probe` between (probe, fold) jobs; finished jobs are skipped on rerun.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261216
C_GRID = (1e-4, 1e-3, 1e-2, 1e-1, 1.0)
INCLUDE_MIN_POS = 50          # a task is used if it has >= 50 positive rendered calls ...
INCLUDE_MIN_CELLS = 10        # ... spread over >= 10 scenes (decided before any probe was fitted)
PROBES = {
    "image": "4 image features (agent CLS, agent patch mean, wrist CLS, wrist patch mean), 3,072 values",
    "agent": "agent-view CLS + patch mean, 1,536 values",
    "wrist": "wrist CLS + patch mean, 1,536 values",
    "tc": "task one-hot + call-index one-hot + (task x call index) one-hot, 285 values",
    "proprio": "call_state (8 values: end-effector position, axis-angle, gripper)",
    "image_tc": "image (3,072) + tc (285)",
    # exploratory, added after the independent audit (docs/experiments/05_audit/w3_positive_control.md): non-linear
    # proprioception baselines (HistGradientBoosting), to ask how much of the lifted-state information is only visual
    "proprio_hgb": "call_state (8 values), HistGradientBoosting",
    "proprio_tc_hgb": "call_state (8) + task id (categorical) + call index, HistGradientBoosting",
    "proprio_tc_img_hgb": "call_state (8) + task id + call index + image PCA 64 (scaler and PCA fitted on training "
                          "scenes only), HistGradientBoosting",
}
EXPLORATORY = {"proprio_hgb", "proprio_tc_hgb", "proprio_tc_img_hgb"}
HGB_GRID = (15, 63)            # max_leaf_nodes, chosen like C (leave-one-fold-out over the 4 training folds)
HGB_PCA = 64
STORED_FEATURE_GPU = "RTX 4090"   # the GPU model that computed feats/dinov3_vitb16 (docs/experiments/01_rendering/full_render.md)


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def set_threads(n: int):
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[v] = str(n)


# ------------------------------------------------------------------------------------------------------------------
def _labels_one(e):
    from comp import poscontrol as PC
    return e, PC.episode_labels(e)


def cmd_labels(a):
    from multiprocessing import Pool
    from comp import data as CD, poscontrol as PC
    from comp.render import l10_episodes
    eps = l10_episodes()
    folds = CD.folds()
    rows, objrows, steps, offs = [], [], [], [0]
    with Pool(a.workers) as pool:
        for i, (e, L) in enumerate(pool.imap(_labels_one, eps, chunksize=8)):
            n = L["n"]
            assert n == e["n_calls"], (e["key"], n, e["n_calls"])
            df = pd.DataFrame(dict(
                key=e["key"], stem=e["stem"], task_id=e["task_id"], init=e["init"], seed=e["seed"],
                success=e["success"], fold=int(folds[e["key"]][-1]), call=np.arange(n), n_calls=n,
                obs_step=L["obs_step"], lifted=L["lifted"].astype(int), lifted_goal=L["lifted_goal"].astype(int),
                lifted_inhand=L["lifted_inhand"].astype(int), dz_max=L["dz_max"], obj_max=L["obj_max"]))
            for j in range(8):
                df[f"p{j}"] = L["call_state"][:, j]
            rows.append(df)
            for k, o in enumerate(L["objects"]):
                objrows.append(dict(key=e["key"], task_id=e["task_id"], obj=o, goal=int(o in L["goal"]),
                                    z_rest=L["z_rest"][k], t_set=int(L["t_set"][k]),
                                    early_touch=int(L["early_touch"][k]), T=int(L["T"]), ever_lifted=int(L["ever_lifted"][k]),
                                    n_lifted_steps=int(L["n_lifted_steps"][k])))
            steps.append(np.stack([L["step_any"], L["step_goal"], L["step_inhand"]], 1))
            offs.append(offs[-1] + L["T"])
            if i % 500 == 0:
                log(f"labels {i}/{len(eps)}")
    lab = pd.concat(rows, ignore_index=True)
    lab["has_frame"] = (lab.call < PC.N_FRAMES_MAX).astype(int)
    ob = pd.DataFrame(objrows)
    pc = PC.pc_dir()
    lab.to_csv(pc / "labels_calls.csv.gz", index=False)
    ob.to_csv(pc / "objects.csv.gz", index=False)
    np.savez(pc / "labels_steps.npz", steps=np.concatenate(steps), off=np.array(offs),
             keys=np.array([e["key"] for e in eps]))
    summarize_labels(lab, ob)


def summarize_labels(lab, ob):
    from comp import poscontrol as PC
    out = PC.out_dir()
    r = lab[lab.has_frame == 1]
    tasks = []
    for t, g in r.groupby("task_id"):
        pos = g[g.lifted == 1]
        tasks.append(dict(
            task_id=t, task=g.key.iloc[0].split("|")[0].split("/")[-1], episodes=g.key.nunique(), calls=len(g),
            positives=len(pos), negatives=int((g.lifted == 0).sum()), base_rate=len(pos) / len(g),
            scenes_with_pos=pos.groupby(["init"]).ngroups, episodes_with_pos=pos.key.nunique(),
            pos_goal=int(g.lifted_goal.sum()), pos_inhand=int(g.lifted_inhand.sum()),
            pos_nongoal_only=int(((g.lifted == 1) & (g.lifted_goal == 0)).sum()),
            pos_at_call0=int(g[(g.call == 0)].lifted.sum()),
            first_pos_call_median=float(pos.groupby("key").call.min().median()) if len(pos) else np.nan))
    tt = pd.DataFrame(tasks)
    tt["included"] = ((tt.positives >= INCLUDE_MIN_POS) & (tt.scenes_with_pos >= INCLUDE_MIN_CELLS)).astype(int)
    tt.to_csv(out / "label_summary_per_task.csv", index=False)
    # which bodies produce the positives
    rp = r[r.lifted == 1]
    rp.groupby(["task_id", "obj_max"]).size().rename("positive_calls").reset_index().to_csv(
        out / "label_positive_objects.csv", index=False)
    inc = tt[tt.included == 1]
    s = dict(
        definition=dict(lift_m=PC.LIFT_M, rest_window_steps=list(PC.REST_WIN), settle_tol_m=PC.SETTLE_TOL,
                        obs_step="call_t - 1 (call 0: step 0)", include_rule=f"positives >= {INCLUDE_MIN_POS} and "
                        f"scenes with a positive >= {INCLUDE_MIN_CELLS}"),
        n_calls_all=int(len(lab)), n_calls_rendered=int(len(r)),
        tasks_included=[int(x) for x in inc.task_id], n_rows_probe=int(inc.calls.sum()),
        positives=int(inc.positives.sum()), negatives=int(inc.negatives.sum()),
        base_rate=float(inc.positives.sum() / inc.calls.sum()),
        objects_early_touch=int(ob.early_touch.sum()),
        objects_never_settled=int((ob.t_set >= ob["T"]).sum()),
        t_set_max_settled=int(ob.t_set[ob.t_set < ob["T"]].max()),
        objects_t_set_after_step10=int((ob.t_set > 10).sum()),
        pos_calls_all_calls=int(lab.lifted.sum()))
    (out / "label_summary.json").write_text(json.dumps(s, indent=1) + "\n")
    log(json.dumps(s, indent=1))
    print(tt.to_string())


# ------------------------------------------------------------------------------------------------------------------
def probe_rows():
    from comp import poscontrol as PC
    lab = pd.read_csv(PC.pc_dir() / "labels_calls.csv.gz")
    tt = pd.read_csv(PC.out_dir() / "label_summary_per_task.csv")
    inc = set(tt.task_id[tt.included == 1])
    r = lab[lab.has_frame == 1].reset_index(drop=True)
    r["row_all"] = np.arange(len(r))                      # row in X.npy
    r = r[r.task_id.isin(inc)].reset_index(drop=True)
    return r


def cmd_features(a):
    from comp import poscontrol as PC
    lab = pd.read_csv(PC.pc_dir() / "labels_calls.csv.gz")
    r = lab[lab.has_frame == 1]
    X = np.lib.format.open_memmap(PC.pc_dir() / "X.tmp.npy", mode="w+", dtype=np.float16, shape=(len(r), 3072))
    i = 0
    for stem, g in r.groupby("stem", sort=False):
        f = PC.load_features(stem)
        assert len(f) == len(g) and (g.call.values == np.arange(len(g))).all(), stem
        with np.load(PC.work() / "feats" / PC.FEAT_TAG / f"{stem}.npz") as z:
            assert (z["call_idx"] == np.arange(len(g))).all()
        X[i:i + len(g)] = f
        i += len(g)
    assert i == len(r)
    X.flush()
    del X
    os.replace(PC.pc_dir() / "X.tmp.npy", PC.pc_dir() / "X.npy")
    log(f"features: {len(r)} rows")


def design(name, r, X):
    """Design matrix of a probe for the rows r (probe_rows order)."""
    blocks = []
    if name in ("image", "image_tc"):
        blocks.append(X[r.row_all.values].astype(np.float32))
    if name == "agent":
        blocks.append(X[r.row_all.values, :1536].astype(np.float32))
    if name == "wrist":
        blocks.append(X[r.row_all.values, 1536:].astype(np.float32))
    if name in ("tc", "image_tc"):
        t = r.task_id.values
        c = r.call.values
        oh = np.zeros((len(r), 10 + 25 + 250), np.float32)
        oh[np.arange(len(r)), t] = 1
        oh[np.arange(len(r)), 10 + c] = 1
        oh[np.arange(len(r)), 35 + t * 25 + c] = 1
        blocks.append(oh)
    if name in ("proprio", "proprio_hgb", "proprio_tc_hgb", "proprio_tc_img_hgb"):
        blocks.append(r[[f"p{j}" for j in range(8)]].values.astype(np.float32))
    if name in ("proprio_tc_hgb", "proprio_tc_img_hgb"):          # columns 8 (task id, categorical) and 9 (call)
        blocks.append(np.stack([r.task_id.values, r.call.values], 1).astype(np.float32))
    if name == "proprio_tc_img_hgb":                                # columns 10.. : image, reduced inside fit_predict
        blocks.append(X[r.row_all.values].astype(np.float32))
    return np.concatenate(blocks, 1)


def fit_predict(name, Xtr, ytr, Xte, hp):
    """Fit on the training rows only and score the test rows. hp: C (logistic) or max_leaf_nodes (HGB)."""
    from sklearn.preprocessing import StandardScaler
    if not name.endswith("_hgb"):
        from sklearn.linear_model import LogisticRegression
        sc = StandardScaler().fit(Xtr)
        m = LogisticRegression(C=hp, max_iter=3000, tol=1e-4)
        m.fit(sc.transform(Xtr), ytr)
        return m.decision_function(sc.transform(Xte)), int(m.n_iter_[0])
    from sklearn.ensemble import HistGradientBoostingClassifier
    if name == "proprio_tc_img_hgb":
        from sklearn.decomposition import PCA
        sc = StandardScaler().fit(Xtr[:, 10:])
        pca = PCA(HGB_PCA, svd_solver="randomized", random_state=0).fit(sc.transform(Xtr[:, 10:]))
        Xtr = np.concatenate([Xtr[:, :10], pca.transform(sc.transform(Xtr[:, 10:]))], 1)
        Xte = np.concatenate([Xte[:, :10], pca.transform(sc.transform(Xte[:, 10:]))], 1)
    cat = [8] if name != "proprio_hgb" else None
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1, max_leaf_nodes=int(hp), early_stopping=False,
                                       categorical_features=cat, random_state=0)
    m.fit(Xtr, ytr)
    return m.decision_function(Xte), int(m.n_iter_)


def probe_job(args):
    name, k, threads = args
    set_threads(threads)
    from threadpoolctl import threadpool_limits
    from sklearn.metrics import roc_auc_score
    from comp import poscontrol as PC
    dst = PC.pc_dir() / "probe" / f"{name}_fold{k}.npz"
    if dst.exists():
        return name, k, "skipped"
    t0 = time.time()
    with threadpool_limits(threads):
        r = probe_rows()
        X = np.load(PC.pc_dir() / "X.npy", mmap_mode="r")
        D = design(name, r, X)
        y = r.lifted.values
        tr = r.fold.values != k
        te = ~tr
        inner = []                                     # leave-one-fold-out over the 4 training folds
        for C in (HGB_GRID if name.endswith("_hgb") else C_GRID):
            aucs = []
            for j in sorted(set(r.fold[tr])):
                itr = tr & (r.fold.values != j)
                iva = r.fold.values == j
                s, _ = fit_predict(name, D[itr], y[itr], D[iva], C)
                aucs.append(roc_auc_score(y[iva], s))
            inner.append(dict(C=C, inner_auc_mean=float(np.mean(aucs)), inner_aucs=aucs))
        best = max(inner, key=lambda d: d["inner_auc_mean"])["C"]
        s, nit = fit_predict(name, D[tr], y[tr], D[te], best)
    dst.parent.mkdir(exist_ok=True)
    np.savez(dst, idx=np.flatnonzero(te), score=s, C=best, n_iter=nit,
             inner=json.dumps(inner), seconds=time.time() - t0)
    return name, k, f"C={best} test_auc={roc_auc_score(y[te], s):.4f} {time.time() - t0:.0f}s"


def cmd_probe(a):
    from multiprocessing import get_context
    from comp import poscontrol as PC
    jobs = [(n, k, a.threads) for n in a.names.split(",") for k in range(5)]
    stop = PC.pc_dir() / "STOP"
    with get_context("spawn").Pool(a.workers, maxtasksperchild=1) as pool:
        its = [pool.apply_async(probe_job, (j,)) for j in jobs]
        for it in its:
            if stop.exists():
                log("STOP file found; terminating")
                pool.terminate()
                return
            log("done %s fold %d: %s" % it.get())


def oof(name, r):
    from comp import poscontrol as PC
    s = np.full(len(r), np.nan)
    Cs = []
    for k in range(5):
        z = np.load(PC.pc_dir() / "probe" / f"{name}_fold{k}.npz")
        s[z["idx"]] = z["score"]
        Cs.append(float(z["C"]))
    assert np.isfinite(s).all()
    return s, Cs


# ------------------------------------------------------------------------------------------------------------------
def row_weight_fn(r):
    """Bootstrap row weights: each row gets the multiplicity of its scene in the within-task scene resampling of
    comp.pairs.boot_weights()['init'] (2,000 draws, seed 20261118, the resampling of RQ1/RQ2)."""
    from comp import pairs as CP
    cl, _, tasks = CP.cells()
    gi = {c: i for i, c in enumerate(cl)}
    task_str = r.key.str.split("|").str[0]
    cell_idx = np.array([gi[(t, i)] for t, i in zip(task_str, r.init)])
    Wc = CP.boot_weights()["init"]

    def fn(b0, b1):
        return Wc[b0:b1][:, cell_idx]
    return fn, Wc.shape[0]


def stat_row(label, point, bt, **kw):
    from comp import pairs as CP
    lo, hi = CP.percentile_ci(bt, 0.95)
    return dict(row=label, auroc=point, lo95=lo, hi95=hi, n_boot_valid=int(np.isfinite(bt).sum()), **kw)


def cmd_evaluate(a):
    set_threads(a.threads)
    from comp import poscontrol as PC
    out = PC.out_dir()
    r = probe_rows()
    y = r.lifted.values.astype(bool)
    wfn, B = row_weight_fn(r)
    strata = r.task_id.values * 100 + r.call.values
    names = [n for n in PROBES if (PC.pc_dir() / "probe" / f"{n}_fold4.npz").exists()]
    S, dist, rows = {}, {}, []
    for n in names:
        S[n], Cs = oof(n, r)
        p, bt = PC.boot_auc(S[n], y, wfn, B)
        ps, bts = PC.boot_auc(S[n], y, wfn, B, strata=strata)
        ps2, bts2 = PC.boot_auc(S[n], y, wfn, B, strata=strata * 10 + r.fold.values)
        dist[n], dist[n + "|strat"], dist[n + "|strat_fold"] = bt, bts, bts2
        folds_auc = [PC.auc_point(S[n][r.fold == k], y[r.fold == k]) for k in range(5)]
        ex = int(n in EXPLORATORY)
        rows.append(stat_row(n, p, bt, kind="pooled", inputs=PROBES[n], C_per_fold=" ".join(f"{c:g}" for c in Cs),
                             fold_auroc=" ".join(f"{x:.4f}" for x in folds_auc), exploratory=ex))
        rows.append(stat_row(n, ps, bts, kind="within (task, call) strata", inputs=PROBES[n], exploratory=ex))
        rows.append(stat_row(n, ps2, bts2, kind="within (task, call, test fold) strata", inputs=PROBES[n],
                             exploratory=ex))
        log(f"{n}: pooled {p:.4f}, stratified {ps:.4f}")
    pd.DataFrame(rows).to_csv(out / "probe_auroc.csv", index=False)
    # paired differences (same bootstrap draws)
    diffs = []
    for a_, b_ in [("image", "tc"), ("image", "proprio"), ("image_tc", "tc"), ("image|strat", "proprio|strat"),
                   ("image", "agent"), ("image", "wrist"), ("wrist", "agent"),
                   ("wrist|strat", "agent|strat"), ("image_tc", "image"),
                   # exploratory (after the audit): image vs non-linear proprioception
                   ("image", "proprio_hgb"), ("image|strat", "proprio_hgb|strat"),
                   ("image", "proprio_tc_hgb"), ("image|strat", "proprio_tc_hgb|strat"),
                   ("proprio_tc_img_hgb", "proprio_tc_hgb"), ("proprio_tc_img_hgb|strat", "proprio_tc_hgb|strat"),
                   ("proprio_hgb|strat", "proprio|strat")]:
        if a_ in dist and b_ in dist:
            kind = {"": "pooled", "strat": "within (task, call) strata"}[a_.split("|")[1] if "|" in a_ else ""]
            pa = [x for x in rows if x["row"] == a_.split("|")[0] and x["kind"] == kind][0]
            pb = [x for x in rows if x["row"] == b_.split("|")[0] and x["kind"] == kind][0]
            ex = int(any(x.split("|")[0] in EXPLORATORY for x in (a_, b_)))
            diffs.append(stat_row(f"{a_} - {b_}", pa["auroc"] - pb["auroc"], dist[a_] - dist[b_], exploratory=ex))
    pd.DataFrame(diffs).to_csv(out / "probe_differences.csv", index=False)
    # strata used by the stratified AUROC
    g = pd.DataFrame(dict(t=r.task_id, c=r.call, y=y)).groupby(["t", "c"]).y.agg(["sum", "count"])
    used = g[(g["sum"] > 0) & (g["sum"] < g["count"])]
    st = dict(n_strata=int(len(g)), n_strata_used=int(len(used)), rows_in_used=int(used["count"].sum()),
              pos_in_used=int(used["sum"].sum()), pairs_in_used=int((used["sum"] * (used["count"] - used["sum"])).sum()))
    (out / "strata_info.json").write_text(json.dumps(st, indent=1) + "\n")
    # per task (descriptive)
    pt = []
    for t in sorted(set(r.task_id)):
        m = (r.task_id == t).values
        d = dict(task_id=t, calls=int(m.sum()), positives=int(y[m].sum()))
        for n in names:
            d[n] = PC.auc_point(S[n][m], y[m])
        pt.append(d)
    pd.DataFrame(pt).to_csv(out / "probe_auroc_per_task.csv", index=False)
    # shift curve in calls: score of call i vs label of call i+k, on the calls where every shift exists
    lab = pd.read_csv(PC.pc_dir() / "labels_calls.csv.gz")
    labk = {(k_, c): v for k_, c, v in zip(lab.key, lab.call, lab.lifted)}
    sh = []
    common = ((r.call >= 2) & (r.call + 2 <= r.n_calls - 1)).values
    for n in [x for x in ("image", "tc", "proprio", "wrist", "agent", "proprio_tc_hgb") if x in S]:
        base = None
        for k in (-2, -1, 0, 1, 2):
            yk = np.array([labk[(kk, c + k)] for kk, c in zip(r.key[common], r.call[common])]).astype(bool)
            idx = np.flatnonzero(common)

            def wf(b0, b1, idx=idx):
                return wfn(b0, b1)[:, idx]
            p, bt = PC.boot_auc(S[n][common], yk, wf, B)
            if k == 0:
                base = (p, bt)
            sh.append(dict(probe=n, shift_calls=k, rows=int(common.sum()), positives=int(yk.sum()), auroc=p,
                           bt=bt))
        for d in sh:
            if d["probe"] == n:
                from comp import pairs as CP
                d["lo95"], d["hi95"] = CP.percentile_ci(d["bt"], 0.95)
                d["minus_shift0"] = d["auroc"] - base[0]
                d["minus_shift0_lo95"], d["minus_shift0_hi95"] = CP.percentile_ci(d["bt"] - base[1], 0.95)
    pd.DataFrame([{k: v for k, v in d.items() if k != "bt"} for d in sh]).to_csv(out / "shift_calls.csv", index=False)
    # exploratory: shift in env steps (label at obs_step + s), image probe, same rows as above
    stp = np.load(PC.pc_dir() / "labels_steps.npz")
    off = dict(zip(stp["keys"], stp["off"][:-1]))
    T = dict(zip(stp["keys"], np.diff(stp["off"])))
    steps_any = stp["steps"][:, 0]
    S2 = []
    obs = r.obs_step.values
    keys = r.key.values
    valid = np.array([(o - 20 >= 0) and (o + 20 < T[k_]) for k_, o in zip(keys, obs)])
    for n in [x for x in ("image", "wrist", "agent") if x in S]:
        for s in range(-20, 21, 2):
            ys = np.array([steps_any[off[k_] + o + s] for k_, o in zip(keys[valid], obs[valid])]).astype(bool)
            S2.append(dict(probe=n, shift_steps=s, rows=int(valid.sum()), positives=int(ys.sum()),
                           auroc=PC.auc_point(S[n][valid], ys)))
    pd.DataFrame(S2).to_csv(out / "shift_steps_exploratory.csv", index=False)
    # exploratory: the same scores against the label variants
    var = []
    for lab_name in ("lifted", "lifted_goal", "lifted_inhand"):
        yv = r[lab_name].values.astype(bool)
        for n in [x for x in ("image", "tc", "proprio", "proprio_tc_hgb") if x in S]:
            var.append(dict(label=lab_name, probe=n, positives=int(yv.sum()), auroc=PC.auc_point(S[n], yv),
                            auroc_strat=PC.boot_auc(S[n], yv, wfn, 0, strata=strata)[0]))
    pd.DataFrame(var).to_csv(out / "label_variants_exploratory.csv", index=False)
    # oof scores for the contact sheets
    keep = r[["key", "stem", "task_id", "init", "seed", "call", "fold", "lifted", "lifted_inhand", "dz_max",
              "obj_max"]].copy()
    for n in S:
        keep[f"s_{n}"] = S[n]
    keep.to_csv(PC.pc_dir() / "oof_scores.csv.gz", index=False)
    cmd_plot(a)
    log("evaluate done")


def cmd_plot(a):
    """shift_curve.png: left, shift in policy calls with 95% scene-bootstrap CIs (shift_calls.csv); right, exploratory
    shift in env steps (shift_steps_exploratory.csv)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from comp import poscontrol as PC
    out = PC.out_dir()
    sc = pd.read_csv(out / "shift_calls.csv")
    ss = pd.read_csv(out / "shift_steps_exploratory.csv")
    col = {"image": "#1f5fa8", "wrist": "#2a9d8f", "agent": "#e9a23b", "tc": "#888888", "proprio": "#b5446e",
           "proprio_tc_hgb": "#6a4c93"}
    lab = {"proprio_tc_hgb": "proprio_tc_hgb (exploratory)"}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.9))
    for n in [x for x in col if x in set(sc.probe)]:
        g = sc[sc.probe == n].sort_values("shift_calls")
        a1.errorbar(g.shift_calls, g.auroc, yerr=[g.auroc - g.lo95, g.hi95 - g.auroc], marker="o", ms=4, capsize=3,
                    color=col[n], label=lab.get(n, n), ls="--" if n in EXPLORATORY else "-")
    a1.set_xticks(range(-2, 3))
    a1.set_xlabel("label shift (policy calls; label of call i+k vs score of call i)")
    a1.set_ylabel("pooled AUROC (0-1)")
    a1.set_title("shift in calls (95% scene bootstrap CI)", fontsize=9)
    a1.legend(fontsize=8)
    for n in [x for x in ("image", "wrist", "agent") if x in set(ss.probe)]:
        g = ss[ss.probe == n].sort_values("shift_steps")
        a2.plot(g.shift_steps, g.auroc, marker="o", ms=3, color=col[n], label=n)
    a2.axvline(0, color="k", lw=0.6)
    a2.set_xlabel("label shift (env steps; 10 steps = 1 call)")
    a2.set_title("exploratory: shift in env steps", fontsize=9)
    a2.legend(fontsize=8)
    for ax in (a1, a2):
        ax.grid(alpha=0.3)
    fig.tight_layout()
    figdir = out / "figures"
    figdir.mkdir(exist_ok=True)
    fig.savefig(figdir / "shift_curve.png", dpi=100)
    plt.close(fig)
    log(f"shift_curve.png {os.path.getsize(figdir / 'shift_curve.png') / 1e6:.2f} MB")


# ------------------------------------------------------------------------------------------------------------------
def cmd_sheets(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from comp import poscontrol as PC
    d = pd.read_csv(PC.pc_dir() / "oof_scores.csv.gz")
    rng = np.random.default_rng(SEED)
    figdir = PC.out_dir() / "figures"
    figdir.mkdir(exist_ok=True)
    pos = d[d.lifted == 1]
    neg = d[d.lifted == 0]
    sel = {
        "sheet_random_positives": pos.iloc[rng.choice(len(pos), 12, replace=False)],
        "sheet_random_negatives": neg.iloc[rng.choice(len(neg), 12, replace=False)],
        "sheet_errors_lowest_scored_positives": pos.nsmallest(12, "s_image"),
        "sheet_errors_highest_scored_negatives": neg.nlargest(12, "s_image"),
    }
    listing = []
    for name, g in sel.items():
        fig, axes = plt.subplots(4, 6, figsize=(12, 8.6))
        for j, (_, row) in enumerate(g.iterrows()):
            with np.load(PC.work() / "frames" / f"{row.stem}.npz") as z:
                ag, wr = z["agent"][row.call], z["wrist"][row.call]
            ax1 = axes[(j // 3)][(j % 3) * 2]
            ax2 = axes[(j // 3)][(j % 3) * 2 + 1]
            ax1.imshow(ag[::2, ::2])
            ax2.imshow(wr[::2, ::2])
            for ax in (ax1, ax2):
                ax.set_xticks([])
                ax.set_yticks([])
            ax1.set_title(f"#{j} t{row.task_id} i{row.init} s{row.seed} c{row.call}", fontsize=7)
            ax2.set_title(f"y={row.lifted} dz={row.dz_max * 100:.1f}cm sc={row.s_image:.1f}", fontsize=7)
            listing.append(dict(sheet=name, panel=j, key=row.key, call=row.call, lifted=row.lifted,
                                lifted_inhand=row.lifted_inhand, dz_max_cm=row.dz_max * 100, obj_max=row.obj_max,
                                score_image=row.s_image))
        fig.suptitle(f"{name} (each panel: agent view | wrist; y = label, dz = highest object above rest, "
                     f"sc = image-probe logit)", fontsize=9)
        fig.tight_layout()
        fig.savefig(figdir / f"{name}.png", dpi=80)
        plt.close(fig)
        log(f"{name}.png {os.path.getsize(figdir / f'{name}.png') / 1e6:.2f} MB")
    pd.DataFrame(listing).to_csv(PC.out_dir() / "sheet_listing.csv", index=False)


# ------------------------------------------------------------------------------------------------------------------
def cmd_recompute(a):
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set")
    from comp import poscontrol as PC
    from comp.render import l10_episodes
    from comp.vision import load_encoder
    sys.path.insert(0, str(Path(__file__).parent))
    from extract_features import gpu_name
    eps = l10_episodes()
    pick = np.random.default_rng(SEED).choice(len(eps), a.n, replace=False)
    enc = load_encoder(PC.FEAT_TAG)
    res = []
    for i in sorted(pick):
        e = eps[i]
        with np.load(PC.work() / "frames" / f"{e['stem']}.npz") as z:
            fr = {c: z[c] for c in ("agent", "wrist")}
        with np.load(PC.work() / "feats" / PC.FEAT_TAG / f"{e['stem']}.npz") as z:
            st = {c: z[c].astype(np.float32) for c in PC.CAMS}
        d = dict(key=e["key"], n=len(fr["agent"]))
        for cam in ("agent", "wrist"):
            cls, pm = enc.encode(fr[cam], batch_size=128)
            for nm, v in (("cls", cls), ("pm", pm)):
                ref = st[f"{cam}_{nm}"]
                d[f"{cam}_{nm}_maxabs"] = float(np.abs(v - ref).max())
                d[f"{cam}_{nm}_maxabs_f16"] = float(np.abs(v.astype(np.float16).astype(np.float32) - ref).max())
                d[f"{cam}_{nm}_frac_f16_equal"] = float((v.astype(np.float16) == ref.astype(np.float16)).mean())
                d[f"{cam}_{nm}_cos_min"] = float(((v * ref).sum(1) / np.linalg.norm(v, axis=1)
                                                  / np.linalg.norm(ref, axis=1)).min())
        res.append(d)
        log(json.dumps(d))
    df = pd.DataFrame(res)
    sfx = f"_{a.label}" if a.label else ""
    df.to_csv(PC.out_dir() / f"recompute_episodes{sfx}.csv", index=False)
    write_recompute_summary(df, gpu_name(), sfx)


def write_recompute_summary(df, gpu, sfx):
    from comp import poscontrol as PC
    mx = {c: float(df[c].max()) for c in df.columns if c.endswith("maxabs") or c.endswith("maxabs_f16")}
    mn = {c: float(df[c].min()) for c in df.columns if c.endswith("cos_min") or c.endswith("f16_equal")}
    same = STORED_FEATURE_GPU in gpu
    s = dict(gpu=gpu, stored_feature_gpu=STORED_FEATURE_GPU, same_gpu_model=same, n_episodes=len(df),
             n_calls=int(df.n.sum()), max=mx, min=mn,
             max_abs_overall=float(max(df[[c for c in df.columns if c.endswith("_maxabs")]].max())),
             note=f"stored features: float16, computed on {STORED_FEATURE_GPU}; recomputed here in float32 on {gpu} "
                  f"({'the same' if same else 'a different'} GPU model)")
    (PC.out_dir() / f"recompute_summary{sfx}.json").write_text(json.dumps(s, indent=1) + "\n")
    log(json.dumps(s, indent=1))


def cmd_resummarize(a):
    """Rebuild recompute_summary_<label>.json from recompute_episodes_<label>.csv; the GPU name is taken from the
    existing summary (written by the GPU run). No GPU needed."""
    from comp import poscontrol as PC
    sfx = f"_{a.label}" if a.label else ""
    old = json.loads((PC.out_dir() / f"recompute_summary{sfx}.json").read_text())
    write_recompute_summary(pd.read_csv(PC.out_dir() / f"recompute_episodes{sfx}.csv"), old["gpu"], sfx)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["labels", "features", "probe", "evaluate", "sheets", "recompute", "resummarize",
                                    "plot"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--names", default="image")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--label", default="", help="suffix of the recompute output files (e.g. the server label)")
    a = ap.parse_args()
    set_threads(a.threads)
    {"labels": cmd_labels, "features": cmd_features, "probe": cmd_probe, "evaluate": cmd_evaluate,
     "sheets": cmd_sheets, "recompute": cmd_recompute, "resummarize": cmd_resummarize, "plot": cmd_plot}[a.cmd](a)


if __name__ == "__main__":
    main()
