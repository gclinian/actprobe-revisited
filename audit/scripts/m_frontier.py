"""[exp-M0] Frontier comparison of decision value (DR-M5, predictions.tsv commit 77e7529).

For a rule, the budget B = 1 %, ..., 15 % traces a frontier: for every B the rule's parameters (gate c, timer alpha,
alarm level alpha, time slope b for rule_rc) are chosen on the selection data (plain selection: selection-data loss
<= B, maximal failing-attempt time saved; ties: lower loss, smaller alpha, fewer gated tasks, fewer components,
smaller b) and evaluated on held-out data -> one point (realised loss, failing-attempt time saved). The frontier is the
piecewise-linear interpolation through these points and (0, 0), sorted by realised loss (duplicates averaged; flat
beyond the largest realised loss -- the coverage is reported). Comparison A - B: (1) PRIMARY = mean vertical
difference over realised loss 3-12 % (grid 0.1 point); (2) differences at 5 % and 10 %. Intervals: task-level
bootstrap of the WHOLE procedure (2,000 draws, tasks resampled within setting with the panel's seeded draws, the
parameter choice repeated in every draw on the re-weighted selection data; the calibration quantities themselves --
conformal thresholds, timer quantiles, gate rates -- are held at their full-sample values); means over settings
combine the settings' draws per draw index.

Modes
  dev        protocol-v3 development scores (scratch/m0/v3_scores: ref_stac, stack_shrunk, d1_gbt_all_tstd), each
             outer fold's development set cut into halves A / B; selection on one half, evaluation on the other,
             both directions summed (src/method/panel_v2 roles: the selection half is train and val role).
             Analysis I: all development episodes. Analysis II ("AP subset"): only the episodes of the folds'
             VALIDATION splits (folds 0-3) that are not locked -- ActProbe's saved validation scores exist there --,
             cut into their own halves; every rule restricted to the same episodes; adds gate + timer + ActProbe alarm.
  test       POST-HOC re-analysis (promotes nothing) of the saved test scores of the evaluation of commit ec64ef7:
             roles of scripts/m_eval.py (fit on train, choice on the validation splits of all folds, evaluation on
             the test folds), rules already evaluated there.
Alarms (all opv v2 families; unseen protocol: no gate, pooled timer): gate+timer; gate+timer+X alarm for X in
{STAC-Single, stack_shrunk evidence, composed score (stack_shrunk's pooled score: shrunk prior + Platt evidence)};
timer+composed alarm without the separate gate; rule_rc (time-dependent threshold, b in rule_rc.BETAS) on each.
Usage: python -B scripts/m_frontier.py --mode dev|test --commit HASH [--procs 6]
Out:   results/method/frontier_dev.csv / frontier_dev_apsubset.csv / frontier_test_posthoc.csv (+ *_points.csv),
       results/method/frontier_dev.md / frontier_test_posthoc.md
"""
import argparse
import csv
import json
import math
import os
import pickle
import random
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data as D1  # noqa: E402
from method import data_v3 as DV  # noqa: E402
from method import metrics as M  # noqa: E402
from method import panel_v2 as P  # noqa: E402
from method import rule_rc as RC  # noqa: E402

P.D = DV
A2, V1, CL = M.A2, M.V1, M.CL
INF = math.inf
BUDGETS = [b / 100 for b in range(1, 16)]
GRID = np.round(np.arange(3.0, 12.0001, 0.1), 4)
N_BOOT = P.N_BOOT
OUT = RUN / "results/method"
V3S = RUN / "scratch/m0/v3_scores"
EVS = RUN / "scratch/m0/eval_scores/test_ec64ef7"


# ----------------------------------------------------------------------------------------- candidate tables
def candidates(S, rule, units, tasks, recd, tag):
    """All grid specs of `rule` in Setting S: per-task sums on the selection data (val_loo) and on the evaluation data
    (test) -> dict of arrays. tag = beta (or None)."""
    tix = {t: i for i, t in enumerate(tasks)}
    T = len(tasks)
    det, wg, wt, wd = M.rule_spec(rule)
    VS, VL, TS, TL, keys, specs = [], [], [], [], [], []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        vs, vl, ts, tl = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
        for u in units:
            for split, s_arr, l_arr, ids in (("val_loo", vs, vl, u["val"]), ("test", ts, tl, u["test"])):
                a = S.aborts(spec, u["name"], split)
                for i, ai in zip(ids, a):
                    e = recd[i]
                    j = tix[e["task_id"]]
                    if e["label"] == 1:
                        s_arr[j] += e["length"] - min(ai, e["length"])
                    elif ai <= e["length"]:
                        l_arr[j] += 1
        VS.append(vs)
        VL.append(vl)
        TS.append(ts)
        TL.append(tl)
        keys.append((fa if fa is not None else 0.0, spec["c"] if spec["c"] != INF else 9.0,
                     (spec["da"] is not None) + (spec["ta"] is not None), tag if tag is not None else 0.0))
        specs.append((spec, tag))
    return dict(VS=np.array(VS), VL=np.array(VL), TS=np.array(TS), TL=np.array(TL), keys=keys, specs=specs)


def totals(units, tasks, recd):
    tix = {t: i for i, t in enumerate(tasks)}
    T = len(tasks)
    VF, VN, TF, TN = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
    for u in units:
        for ids, F_, N_ in ((u["val"], VF, VN), (u["test"], TF, TN)):
            for i in ids:
                e = recd[i]
                if e["label"] == 1:
                    F_[tix[e["task_id"]]] += e["length"]
                else:
                    N_[tix[e["task_id"]]] += 1
    return dict(VF=VF, VN=VN, TF=TF, TN=TN)


def merge(tabs):
    out = {k: np.concatenate([t[k] for t in tabs]) for k in ("VS", "VL", "TS", "TL")}
    out["keys"] = [k for t in tabs for k in t["keys"]]
    return out


def frontier_points(tab, tot, W):
    """W: (n_draws, T) task weights. Returns loss, saved arrays (n_draws, n_budgets) of the held-out points (%).
    Selection per draw: feasible = weighted selection loss <= B; key = saved, then -loss, then static tie order."""
    order = np.lexsort(np.array([[k[3] for k in tab["keys"]], [k[2] for k in tab["keys"]], [k[1] for k in tab["keys"]],
                                 [k[0] for k in tab["keys"]]]))       # static tie order: alpha, c, components, beta
    rank = np.empty(len(order))
    rank[order] = np.arange(len(order))
    with np.errstate(invalid="ignore", divide="ignore"):
        vsav = (tab["VS"] @ W.T) / (W @ tot["VF"])[None, :]
        vlos = (tab["VL"] @ W.T) / (W @ tot["VN"])[None, :]
    tsav = tab["TS"] @ W.T
    tlos = tab["TL"] @ W.T
    TFw, TNw = W @ tot["TF"], W @ tot["TN"]
    vsav = np.nan_to_num(vsav)
    keyb = vsav - 1e-7 * vlos - 1e-12 * rank[:, None]
    outL = np.zeros((W.shape[0], len(BUDGETS)))
    outS = np.zeros_like(outL)
    d = np.arange(W.shape[0])
    for jb, B in enumerate(BUDGETS):
        k = np.where(vlos <= B + 1e-12, keyb, -np.inf)
        idx = k.argmax(0)
        none = ~np.isfinite(k[idx, d])
        s = np.where(none, 0.0, tsav[idx, d])
        l_ = np.where(none, 0.0, tlos[idx, d])
        outS[:, jb], outL[:, jb] = s, l_
    return outL, outS, TFw, TNw


def curve(L, S):
    """Frontier values on GRID from points (loss %, saved %) plus the origin; L, S: (n_budgets,)."""
    pts = defaultdict(list)
    pts[0.0].append(0.0)
    for l_, s_ in zip(L, S):
        pts[round(float(l_), 9)].append(float(s_))
    xs = np.array(sorted(pts))
    ys = np.array([np.mean(pts[x]) for x in xs])
    return np.interp(GRID, xs, ys), float(xs.max())


def rule_curves(dirs, W):
    """dirs: list of (tab, tot) per direction. Sum held-out counts over directions -> per-draw curves (n_draws, |GRID|)."""
    Ls = Ss = Fs = Ns = 0
    for tab, tot in dirs:
        L_, S_, F_, N_ = frontier_points(tab, tot, W)
        Ls, Ss = Ls + L_, Ss + S_
        Fs, Ns = Fs + F_, Ns + N_
    with np.errstate(invalid="ignore", divide="ignore"):
        loss = 100 * Ls / Ns[:, None]
        saved = 100 * Ss / Fs[:, None]
    C = np.zeros((W.shape[0], len(GRID)))
    cov = np.zeros(W.shape[0])
    for d in range(W.shape[0]):
        C[d], cov[d] = curve(loss[d], saved[d])
    return C, cov, loss[0], saved[0]


# ------------------------------------------------------------------------------------------------ scores
def load_v3(v, b):
    with open(V3S / v / f"{b}.pkl", "rb") as f:
        st = pickle.load(f)
    return {p: {k: {i: (np.asarray(s, float), np.asarray(e, float)) for i, (s, e) in d.items()} for k, d in st[p].items()}
            for p in st}


def as_alarm(per_outer, which):
    """which 1 = evidence, 0 = composed score as the alarm score."""
    return {k: {i: (x[0], x[which]) for i, x in d.items()} for k, d in per_outer.items()}


def time_term(ev, ids, train_ids, recd, prot, bb):
    succ = [recd[i]["length"] for i in train_ids if recd[i]["label"] == 0]
    pooled = float(np.median(succ))
    mg = {}
    for i in ids:
        g = recd[i]["task_id"]
        if g not in mg:
            Ls = [recd[j]["length"] for j in train_ids if recd[j]["label"] == 0 and recd[j]["task_id"] == g]
            mg[g] = float(np.median(Ls)) if (prot == "seen" and len(Ls) >= 5) else pooled
    return {i: ev[i] + bb * np.arange(1, len(ev[i]) + 1) / mg[recd[i]["task_id"]] for i in ids}


def dev_tables(b, prot, alarm_scores, halves, rule, betas, recd, tasks):
    """alarm_scores: {k: {id: per-step alarm score}} (already normalised) or None; halves: {k: (A, B)}.
    Returns [(tab, tot)] for the two directions."""
    out = []
    for direction in (0, 1):
        units = []
        for k, (A, B) in halves.items():
            sel, ev_ = (A, B) if direction == 0 else (B, A)
            units.append(dict(name=f"o{k}", train=sel, val=sel, test=ev_))
        tabs = []
        for bb in (betas if alarm_scores is not None else (None,)):
            dets = {}
            if alarm_scores is not None:
                dets = {"X": {}}
                for u in units:
                    k = int(u["name"][1:])
                    ev = {i: alarm_scores[k][i] for i in u["val"] + u["test"]}
                    if bb is not None:
                        ev = time_term(ev, u["val"] + u["test"], u["train"], recd, prot, bb)
                    dets["X"][u["name"]] = {"val": [ev[i] for i in u["val"]], "test": [ev[i] for i in u["test"]]}
            S = P._setting(b, prot, units, recd, dets)
            tabs.append(candidates(S, rule, units, tasks, recd, bb))
        out.append((merge(tabs), totals(units, tasks, recd)))
    return out


def far_spread(b, prot, alarm_scores, halves, recd):
    """Per-task false-alarm sd / worst task at alpha 0.15 (window q .25; tau from one half's successes, alarms on the
    other half, both ways; tasks with >= 5 successes)."""
    pt = defaultdict(lambda: [0, 0])
    for k, (A, B) in halves.items():
        for cal, tg in ((A, B), (B, A)):
            ce = [dict(task_id=recd[i]["task_id"], label=recd[i]["label"], length=recd[i]["length"]) for i in cal]
            te = [dict(task_id=recd[i]["task_id"], label=recd[i]["label"], length=recd[i]["length"]) for i in tg]
            cv = CL.window_scores([alarm_scores[k][i] for i in cal], P.cut(ce, 0.25, b)[0])
            tau = M.fcp_tau(cv[np.array([e["label"] for e in ce]) == 0], 0.15)
            tv = CL.window_scores([alarm_scores[k][i] for i in tg], P.cut(te, 0.25, b)[0])
            for e, x in zip(te, tv):
                if e["label"] == 0:
                    pt[e["task_id"]][0] += 1
                    pt[e["task_id"]][1] += int(x >= tau)
    fars = [a / n for n, a in pt.values() if n >= 5]
    return (100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"), 100 * float(np.max(fars)) if fars else float("nan"))


def normalise_units(b, prot, per_outer):
    """Label-free per inner part (median / IQR of its own steps) -- panel_v2.normalise on the given episodes."""
    return {k: {i: x[1] for i, x in d.items()} for k, d in P.normalise(b, prot, per_outer).items()}


def ap_subset(b, prot):
    """Unlocked episodes of the VALIDATION split of folds 0-3 (per fold), with their own halves."""
    out = {}
    lk = DV.locked(b)
    E = DV.cache(b)["episodes"]
    for k in DV.OUTER:
        fx = D1.read_fold(b, f"{prot}_{k}")
        ids = sorted(i for i in fx["val"] if i not in lk)
        assert set(ids) <= set(DV.outer_dev(b, prot, k))
        out[k] = D1._halves(ids, {i: E[i]["task_id"] for i in ids}, {i: E[i]["label"] for i in ids},
                            20261128 + 100 * (prot == "unseen") + k)
    return out


def actprobe_val(b, prot, seed, keep):
    """ActProbe's saved VALIDATION scores of folds 0-3, restricted to `keep` ids per fold (locked ids discarded on
    load, asserted)."""
    out = {}
    lk = DV.locked(b)
    for k in DV.OUTER:
        sc, eps, provs = D1.load_saved(b, f"{prot}_{k}", "full", seed, "val")
        m = {}
        for e, s in zip(eps, sc):
            if e["audit_id"] in lk:
                continue
            m[e["audit_id"]] = s
        assert all(p["valid"] for p in provs)
        out[k] = {i: m[i] for i in keep[k]}
    return out


# -------------------------------------------------------------------------------------------------- dev job
DEV_ALARMS = [  # name, source (variant, which) or None, rule
    ("gate+timer", None, "gate+timer"),
    ("gate+timer+STAC", ("ref_stac", 1), "gate+X_global OR timer"),
    ("gate+timer+stack evidence", ("stack_shrunk", 1), "gate+X_global OR timer"),
    ("gate+timer+composed", ("stack_shrunk", 0), "gate+X_global OR timer"),
    ("timer+composed (no gate)", ("stack_shrunk", 0), "X_global OR timer"),
]


def dev_job(args):
    b, prot, analysis = args
    E = DV.cache(b)["episodes"]
    recd = {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}
    tasks = sorted({e["task_id"] for e in E.values()})
    W = np.ones((1, len(tasks)))
    dr = P._draws(b, tasks)
    Wb = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(N_BOOT)]).astype(float)
    Wall = np.vstack([W, Wb])
    stored = {v: load_v3(v, b)[prot] for v in ("ref_stac", "stack_shrunk")}
    if analysis == "all":
        halves = {k: DV.halves(b, prot, k) for k in DV.OUTER}
        keep = {k: sorted(A + B) for k, (A, B) in halves.items()}
    else:
        halves = ap_subset(b, prot)
        keep = {k: sorted(A + B) for k, (A, B) in halves.items()}
    alarms = {}
    for name, src, rule in DEV_ALARMS:
        if src is None:
            continue
        v, which = src
        po = as_alarm({k: {i: stored[v][k][i] for i in stored[v][k]} for k in stored[v]}, which)
        norm = normalise_units(b, prot, po)                 # per inner part, on all its development episodes
        alarms[name] = {k: {i: norm[k][i] for i in keep[k]} for k in keep}
    ap = {}
    if analysis == "apsubset":
        for s in D1.SEEDS:
            a_ = actprobe_val(b, prot, s, keep)
            # one ActProbe model per outer fold: centre / scale per fold (label-free)
            for k in a_:
                allv = np.concatenate(list(a_[k].values()))
                med = float(np.median(allv))
                q75, q25 = np.percentile(allv, [75, 25])
                sc = float(q75 - q25) or float(np.std(allv)) or 1.0
                a_[k] = {i: (x - med) / sc for i, x in a_[k].items()}
            ap[s] = a_
    curves, pts, spreads = {}, {}, {}
    rules = []
    for name, src, rule in DEV_ALARMS:
        rules.append((name, rule, (None,), [alarms.get(name)] if src else [None]))
        if src is not None:
            rules.append((f"rule_rc {name.replace('gate+timer+', '').replace(' (no gate)', ' no gate')}", rule, tuple(RC.BETAS), [alarms[name]]))
    if analysis == "apsubset":
        rules.append(("gate+timer+ActProbe", "gate+X_global OR timer", (None,), [ap[s] for s in D1.SEEDS]))
        rules.append(("rule_rc ActProbe", "gate+X_global OR timer", tuple(RC.BETAS), [ap[s] for s in D1.SEEDS]))
    for name, rule, betas, sources in rules:
        Cs, covs, L0, S0 = [], [], [], []
        for src_ in sources:
            dirs = dev_tables(b, prot, src_, halves, rule, betas, recd, tasks)
            C, cov, l0, s0 = rule_curves(dirs, Wall)
            Cs.append(C)
            covs.append(cov)
            L0.append(l0)
            S0.append(s0)
        curves[name] = np.mean(Cs, 0)
        pts[name] = dict(loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist(), coverage=float(np.mean([c[0] for c in covs])))
    for name, src, rule in DEV_ALARMS:
        if src is not None:
            spreads[name] = far_spread(b, prot, alarms[name], halves, recd)
    if analysis == "apsubset":
        sp = [far_spread(b, prot, ap[s], halves, recd) for s in D1.SEEDS]
        spreads["gate+timer+ActProbe"] = tuple(float(np.nanmean([x[j] for x in sp])) for j in (0, 1))
    n_eps = sum(len(v) for v in keep.values())
    return dict(setting=b, protocol=prot, analysis=analysis, curves=curves, points=pts, spreads=spreads, n_episodes=n_eps,
                n_tasks=len({E[i]["task_id"] for v in keep.values() for i in v}))


# ------------------------------------------------------------------------------------------------- test job
TEST_RULES = [("gate+timer+ActProbe", "actprobe", "gate+X_global OR timer", (None,)),
              ("gate+timer+STAC", "stac", "gate+X_global OR timer", (None,)),
              ("gate+timer+stack evidence", "stack_shrunk", "gate+X_global OR timer", (None,)),
              ("rule_rc+d1_gbt_all_tstd", "d1_gbt_all_tstd", "gate+X_global OR timer", tuple(RC.BETAS))]


def test_job(args):
    b, prot = args
    E = D1.cache(b)["episodes"]
    recd = {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}
    folds = D1.folds(b, prot)
    R = {}
    for f in folds:
        fx = D1.read_fold(b, f)
        R[f] = dict(train=list(fx["train"]), val=list(fx["val"]), test=list(fx["test"]))
    tasks = sorted({recd[i]["task_id"] for f in folds for i in R[f]["test"]})
    dr = P._draws(b, tasks)
    Wb = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(N_BOOT)]).astype(float)
    Wall = np.vstack([np.ones((1, len(tasks))), Wb])
    tix = set(tasks)
    curves, pts = {}, {}
    for name, det, rule, betas in TEST_RULES:
        seeds = D1.SEEDS if det in ("actprobe", "stack_shrunk", "d1_gbt_all_tstd") else [None]
        Cs, L0, S0 = [], [], []
        for s in seeds:
            per = {}
            for f in folds:
                if det == "actprobe" or det == "stac":
                    dd = {}
                    for g in ("val", "test"):
                        sc, eps, _ = D1.load_saved(b, f, "full" if det == "actprobe" else "stac_cumsum", s, g)
                        dd[g] = {e["audit_id"]: x for e, x in zip(eps, sc)}
                else:
                    with open(EVS / det / b / f"{f}_s{s}.pkl", "rb") as fh:
                        st = pickle.load(fh)["scores"]
                    dd = {g: {i: st[g][i][1] for i in st[g]} for g in ("val", "test")}
                vs = np.concatenate([dd["val"][i] for i in R[f]["val"]])
                med = float(np.median(vs))
                q75, q25 = np.percentile(vs, [75, 25])
                sc_ = float(q75 - q25) or float(np.std(vs)) or 1.0
                per[f] = {g: {i: (dd[g][i] - med) / sc_ for i in R[f][g]} for g in ("val", "test")}
            units = [dict(name=f, train=R[f]["train"], val=R[f]["val"], test=R[f]["test"]) for f in folds]
            tabs = []
            for bb in betas:
                dets = {"X": {}}
                for f in folds:
                    ev = {g: per[f][g] for g in ("val", "test")}
                    if bb is not None:
                        ids = R[f]["val"] + R[f]["test"]
                        comb = time_term({**ev["val"], **ev["test"]}, ids, R[f]["train"], recd, prot, bb)
                        ev = {g: {i: comb[i] for i in R[f][g]} for g in ("val", "test")}
                    dets["X"][f] = {g: [ev[g][i] for i in R[f][g]] for g in ("val", "test")}
                S = M.build_setting(b, units, recd, dets, pooled_timer=(prot == "unseen"))
                alltasks = sorted({recd[i]["task_id"] for u in units for g in ("val", "test") for i in u[g]})
                tab = candidates(S, rule, units, alltasks, recd, bb)
                tabs.append(tab)
            tab = merge(tabs)
            tot = totals(units, alltasks, recd)
            # task weights: tasks of the test folds resampled; a task never in a test fold keeps weight 1
            Wt = np.ones((Wall.shape[0], len(alltasks)))
            for j, t in enumerate(alltasks):
                if t in tix:
                    Wt[:, j] = Wall[:, tasks.index(t)]
            C, cov, l0, s0 = rule_curves([(tab, tot)], Wt)
            Cs.append(C)
            L0.append(l0)
            S0.append(s0)
        curves[name] = np.mean(Cs, 0)
        pts[name] = dict(loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist())
    return dict(setting=b, protocol=prot, analysis="test_posthoc", curves=curves, points=pts, spreads={},
                n_episodes=sum(len(R[f]["test"]) for f in folds), n_tasks=len(tasks))


# ------------------------------------------------------------------------------------------- table-1 job
T1S = RUN / "scratch/m0/eval_t1_scores/t1_588480b"
T1_RULES = [("gate+timer", None, "gate+timer"), ("gate+timer+ActProbe", "actprobe", "gate+X_global OR timer"),
            ("gate+timer+STAC", "stac", "gate+X_global OR timer"),
            ("gate+timer+stack evidence", "stack_shrunk", "gate+X_global OR timer")]


def table1_job(args):
    """Saved scores of the Table-1 run (commit 588480b; no fit): per partition, parameters chosen on its validation
    split (leave-one-out, opv v2), evaluated on its test split; the three partitions' held-out counts summed per budget."""
    b, split = args
    sys.path.insert(0, str(RUN / "scripts"))
    import m_eval_table1 as T1
    E = D1.cache(b)["episodes"]
    recd = {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}
    prot = "seen" if split == "allseen" else "unseen"
    Rs = {r: T1.roles(b, split, r, False) for r in T1.RUNS}
    tasks = sorted({recd[i]["task_id"] for r in T1.RUNS for g in ("train", "val", "test") for i in Rs[r][g]})
    test_tasks = sorted({recd[i]["task_id"] for r in T1.RUNS for i in Rs[r]["test"]})
    rng = np.random.default_rng(20261131 + 13 * T1.CELLS.index((b, split)))
    td = rng.integers(0, len(test_tasks), (N_BOOT, len(test_tasks)))
    Wtest = np.stack([np.bincount(td[k], minlength=len(test_tasks)) for k in range(N_BOOT)]).astype(float)
    W = np.ones((N_BOOT + 1, len(tasks)))
    for j, t in enumerate(tasks):
        if t in test_tasks:
            W[1:, j] = Wtest[:, test_tasks.index(t)]
    curves, pts, cov = {}, {}, {}
    for name, det, rule in T1_RULES:
        seeds = T1.SEEDS if det == "stack_shrunk" else [None]
        Cs, L0, S0, CV = [], [], [], []
        for sd in seeds:
            dirs = []
            for r in T1.RUNS:
                R = Rs[r]
                dets = {}
                if det is not None:
                    if det == "stack_shrunk":
                        with open(T1S / b / f"{split}_{r}_s{sd}.pkl", "rb") as fh:
                            st = pickle.load(fh)["scores"]
                        dd = {g: {i: st[g][i][1] for i in R[g]} for g in ("val", "test")}
                    elif det == "actprobe":
                        a_ = T1.ref_actprobe(b, split, r, R, False)
                        dd = {g: {i: a_[g][i][1] for i in R[g]} for g in ("val", "test")}
                    else:
                        dd = {g: {i: np.cumsum(E[i]["raw2"][:, 1].astype(np.float32)).astype(np.float64) for i in R[g]}
                              for g in ("val", "test")}
                    vs = np.concatenate([dd["val"][i] for i in R["val"]])
                    med = float(np.median(vs))
                    q75, q25 = np.percentile(vs, [75, 25])
                    sc_ = float(q75 - q25) or float(np.std(vs)) or 1.0
                    dets = {"X": {r: {g: [(dd[g][i] - med) / sc_ for i in R[g]] for g in ("val", "test")}}}
                units = [dict(name=r, train=R["train"], val=R["val"], test=R["test"])]
                S = M.build_setting(b, units, recd, dets, pooled_timer=(prot == "unseen"))
                dirs.append((candidates(S, rule, units, tasks, recd, None), totals(units, tasks, recd)))
            C, cv, l0, s0 = rule_curves(dirs, W)
            Cs.append(C)
            L0.append(l0)
            S0.append(s0)
            CV.append(cv[0])
        curves[name] = np.mean(Cs, 0)
        pts[name] = dict(loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist(), coverage=float(np.mean(CV)))
    return dict(setting=b, protocol=prot, analysis="table1", curves=curves, points=pts, spreads={},
                n_episodes=sum(len(Rs[r]["test"]) for r in T1.RUNS), n_tasks=len(test_tasks))


# ---------------------------------------------------------------------------------------------- summarise
def diffs(res, a, ref, cells):
    rows = {}
    grid5, grid10 = int(np.argmin(np.abs(GRID - 5))), int(np.argmin(np.abs(GRID - 10)))
    dd = [res[c]["curves"][a] - res[c]["curves"][ref] for c in cells]
    m = np.mean(dd, 0)
    prim = m.mean(1)
    for key, vec in (("mean3_12", prim), ("at5", m[:, grid5]), ("at10", m[:, grid10])):
        lo, hi = P.interval(vec[1:])
        rows[key] = (float(vec[0]), lo, hi)
    return rows


def write(results, mode, commit, fname, title):
    R = {}
    for r in results:
        R.setdefault(r["analysis"], {})[(r["setting"], r["protocol"])] = r
    L = [f"# {title}", "", f"Commit {commit}. `scripts/m_frontier.py --mode {mode}` (definitions in its docstring; DR-M5). "
         "Values: failing-attempt time saved (%) on the frontier against realised loss of successes (%); Δ = rule − "
         "reference; primary = mean over realised loss 3–12 %; [task 95 %] = task-level bootstrap of the whole "
         "procedure (2,000 draws).", ""]
    rows_csv, pts_csv = [], []
    for analysis, C in R.items():
        names = list(next(iter(C.values()))["curves"])
        refs = ["gate+timer+STAC"] + (["gate+timer+ActProbe"] if "gate+timer+ActProbe" in names else [])
        L += [f"## Analysis `{analysis}`", ""]
        if analysis == "apsubset":
            L += ["Episodes: the unlocked episodes of the VALIDATION splits of folds 0-3 (ActProbe's saved validation "
                  "scores; its checkpoints were selected on them); every rule is restricted to these episodes and cut into "
                  "the same halves. Per setting: " + ", ".join(f"{DV.SHORT[b]} {p} {r['n_episodes']} episode-folds / {r['n_tasks']} tasks"
                                                            for (b, p), r in C.items()), ""]
        elif analysis == "table1":
            L += ["Saved scores of the Table-1 run (commit 588480b; no new fit): the nine cells, three released partitions each; "
                  "for every budget the rule's parameters are chosen on the partition's VALIDATION split (leave-one-out for "
                  "calibration successes), evaluated on its TEST split; the three partitions' counts summed. stack_shrunk: "
                  "mean of the three seeds' frontiers; ActProbe: the J1 valid tree (one seed per partition); STAC-Single "
                  "training-free. Bootstrap: tasks of the test partitions resampled (2,000 draws), the choice repeated per draw. "
                  "Coverage (largest realised loss of the frontier, %) per rule: " + "; ".join(
                      f"{DV.SHORT[b]} {p}: " + ", ".join(f"{n} {C[(b, p)]['points'][n]['coverage']:.1f}" for n in C[(b, p)]["points"])
                      for (b, p) in C) + ". Below a frontier's lowest point (other than 0) the curve is interpolated "
                  "linearly from (0, 0); beyond its largest realised loss it is held flat.", ""]
        elif analysis == "all":
            L += ["Episodes: all protocol-v3 development episodes of outer folds 0-3 (" + ", ".join(
                f"{DV.SHORT[b]} {p} {r['n_episodes']}" for (b, p), r in C.items()) + " episode-folds).", ""]
        else:
            L += ["POST-HOC re-analysis of the saved test scores of the evaluation of commit ec64ef7 (promotes nothing); "
                  "roles of m_eval.py (choice on the validation splits, evaluation on the test folds).", ""]
        for prot in ("seen", "unseen"):
            cells = [c for c in C if c[1] == prot]
            if not cells:
                continue
            for ref in refs:
                L += [f"### {prot}: Δ against `{ref}` (mean of {len(cells)} settings)", "",
                      "| rule | Δ mean 3–12 % [task 95 %] | Δ at 5 % | Δ at 10 % | per setting (Δ mean 3–12 %) |", "|---|---|---|---|---|"]
                for n in names:
                    if n == ref:
                        continue
                    d = diffs(C, n, ref, cells)
                    per = []
                    for c in cells:
                        dc = diffs(C, n, ref, [c])["mean3_12"]
                        per.append(f"{DV.SHORT[c[0]]} {dc[0]:+.1f} [{dc[1]:+.1f}, {dc[2]:+.1f}]")
                        rows_csv.append(dict(analysis=analysis, protocol=prot, setting=c[0], rule=n, reference=ref,
                                             d_mean3_12=dc[0], lo=dc[1], hi=dc[2]))
                    rows_csv.append(dict(analysis=analysis, protocol=prot, setting="MEAN", rule=n, reference=ref,
                                         d_mean3_12=d["mean3_12"][0], lo=d["mean3_12"][1], hi=d["mean3_12"][2],
                                         d_at5=d["at5"][0], at5_lo=d["at5"][1], at5_hi=d["at5"][2],
                                         d_at10=d["at10"][0], at10_lo=d["at10"][1], at10_hi=d["at10"][2]))
                    f3 = lambda x: f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]"  # noqa: E731
                    L.append(f"| {n} | {f3(d['mean3_12'])} | {f3(d['at5'])} | {f3(d['at10'])} | {'; '.join(per)} |")
                L.append("")
            L += [f"### {prot}: frontier points (budget 1–15 %; realised loss → saved, all-task point estimate; coverage = largest realised loss)", "",
                  "| rule | " + " | ".join(f"{DV.SHORT[c[0]]}" for c in cells) + " |", "|---|" + "---|" * len(cells)]
            for n in names:
                cells_txt = []
                for c in cells:
                    p_ = C[c]["points"][n]
                    sel = [0, 4, 9, 14]
                    cells_txt.append(" ".join(f"{p_['loss'][j]:.1f}→{p_['saved'][j]:.1f}" for j in sel))
                    for j, B in enumerate(BUDGETS):
                        pts_csv.append(dict(analysis=analysis, protocol=prot, setting=c[0], rule=n, budget=B,
                                            loss=p_["loss"][j], saved=p_["saved"][j]))
                L.append(f"| {n} | " + " | ".join(cells_txt) + " |")
            L.append("")
            if any(C[c]["spreads"] for c in cells):
                L += [f"### {prot}: per-task false-alarm sd / worst task of each alarm at alpha = 0.15 (development halves)", "",
                      "| alarm | " + " | ".join(DV.SHORT[c[0]] for c in cells) + " | mean |", "|---|" + "---|" * (len(cells) + 1)]
                for n in C[cells[0]]["spreads"]:
                    v = [C[c]["spreads"][n] for c in cells]
                    L.append(f"| {n} | " + " | ".join(f"{x[0]:.1f} / {x[1]:.1f}" for x in v)
                             + f" | {np.nanmean([x[0] for x in v]):.1f} / {np.nanmean([x[1] for x in v]):.1f} |")
                L.append("")
    (OUT / f"{fname}.md").write_text("\n".join(L) + "\n")
    for suffix, rows in (("", rows_csv), ("_points", pts_csv)):
        cols = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        with (OUT / f"{fname}{suffix}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["dev", "test", "table1"])
    ap.add_argument("--commit", required=True)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--settings", nargs="+", default=D1.SETTINGS)
    ap.add_argument("--protocols", nargs="+", default=D1.PROTOCOLS)
    ap.add_argument("--analyses", nargs="+", default=["all", "apsubset"])
    a = ap.parse_args()
    if a.mode == "dev":
        jobs = [(b, p, an) for an in a.analyses for b in a.settings for p in a.protocols]
        with Pool(min(a.procs, 6)) as pool:
            res = pool.map(dev_job, jobs)
        write(res, "dev", a.commit, "frontier_dev", "Frontier comparison of decision value — development data (protocol v3), batch 4")
    elif a.mode == "table1":
        sys.path.insert(0, str(RUN / "scripts"))
        import m_eval_table1 as T1
        jobs = [c for c in T1.CELLS if c[0] in a.settings]
        with Pool(min(a.procs, 4)) as pool:
            res = pool.map(table1_job, jobs)
        write(res, "table1", a.commit, "frontier_table1", "Decision-value frontiers on the saved scores of the Table-1 run (commit 588480b; no new fit; Q43)")
    else:
        jobs = [(b, p) for b in a.settings for p in a.protocols]
        with Pool(min(a.procs, 6)) as pool:
            res = pool.map(test_job, jobs)
        write(res, "test", a.commit, "frontier_test_posthoc", "POST-HOC frontier re-analysis of the saved test scores (evaluation of commit ec64ef7; promotes nothing)")
    with open(RUN / "scratch/m0" / f"frontier_{a.mode}_results.pkl", "wb") as f:
        pickle.dump(res, f, protocol=4)
    print("done", a.mode)


if __name__ == "__main__":
    main()
