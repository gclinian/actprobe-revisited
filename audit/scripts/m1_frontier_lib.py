"""[exp-M1] DR-M5 frontier comparison for the test runs of levels_v2 (scripts/m1_eval.py, m1_eval_table1.py).

Thin copies of scripts/m_frontier.py's test_job (cross-validated protocol) and table1_job (Table-1 partitions) with
the rule list gate + timer + {ActProbe, STAC-Single, levels_v2 evidence} alarm; every other step is m_frontier's own
code (candidates, totals, merge, rule_curves, diffs: budgets 1-15 %, plain selection on the validation split with
leave-one-out, evaluation on the test split, frontier through (0, 0), mean difference over realised loss 3-12 %, task
bootstrap of the whole procedure with 2,000 draws). levels_v2's validation-role scores are its cross-fitted scores
(it was fitted on train + validation); every rule's evidence is centred / scaled by the median / IQR of its own
validation-role scores (label-free), as in m_frontier.
"""
import pickle
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import m_frontier as MF  # noqa: E402
from method import metrics as M  # noqa: E402
from method import panel_v2 as P  # noqa: E402

BUDGETS = MF.BUDGETS
diffs = MF.diffs
RULE = "gate+X_global OR timer"


def _norm(dd, val_ids, ids_by_g):
    vs = np.concatenate([dd["val"][i] for i in val_ids])
    med = float(np.median(vs))
    q75, q25 = np.percentile(vs, [75, 25])
    sc = float(q75 - q25) or float(np.std(vs)) or 1.0
    return {g: {i: (dd[g][i] - med) / sc for i in ids_by_g[g]} for g in ("val", "test")}


def cv_frontier(D, ME, tag, variant, b, prot, selftest):
    E = D.cache(b)["episodes"]
    recd = {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}
    folds = D.folds(b, prot)
    R = {f: ME.roles(b, f, selftest) for f in folds}
    tasks = sorted({recd[i]["task_id"] for f in folds for i in R[f]["test"]})
    dr = P._draws(b, tasks)
    Wb = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(P.N_BOOT)]).astype(float)
    Wall = np.vstack([np.ones((1, len(tasks))), Wb])
    tix = set(tasks)
    rules = [("gate+timer+ActProbe", "actprobe"), ("gate+timer+STAC", "stac"), (f"gate+timer+{variant}", variant)]
    curves, pts = {}, {}
    for name, det in rules:
        seeds = ME.SEEDS if det in ("actprobe", variant) else [None]
        Cs, L0, S0 = [], [], []
        for s in seeds:
            per = {}
            for f in folds:
                if det == variant:
                    st = ME.var_scores(tag, variant, b, f, s)
                    dd = {g: {i: st[g][i][1] for i in R[f][g]} for g in ("val", "test")}
                else:
                    sc_, _ = ME.ref_scores(b, f, ME.REFS[det][0], s, R[f], selftest)
                    dd = {g: {i: sc_[g][i][1] for i in R[f][g]} for g in ("val", "test")}
                per[f] = _norm(dd, R[f]["val"], R[f])
            units = [dict(name=f, train=R[f]["train"], val=R[f]["val"], test=R[f]["test"]) for f in folds]
            dets = {"X": {f: {g: [per[f][g][i] for i in R[f][g]] for g in ("val", "test")} for f in folds}}
            S = M.build_setting(b, units, recd, dets, pooled_timer=(prot == "unseen"))
            alltasks = sorted({recd[i]["task_id"] for u in units for g in ("val", "test") for i in u[g]})
            tab = MF.merge([MF.candidates(S, RULE, units, alltasks, recd, None)])
            tot = MF.totals(units, alltasks, recd)
            Wt = np.ones((Wall.shape[0], len(alltasks)))
            for j, t in enumerate(alltasks):
                if t in tix:
                    Wt[:, j] = Wall[:, tasks.index(t)]
            C, cov, l0, s0 = MF.rule_curves([(tab, tot)], Wt)
            Cs.append(C)
            L0.append(l0)
            S0.append(s0)
        curves[name] = np.mean(Cs, 0)
        pts[name] = dict(loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist())
    return dict(setting=b, protocol=prot, analysis="test_v2", curves=curves, points=pts, spreads={},
                n_episodes=sum(len(R[f]["test"]) for f in folds), n_tasks=len(tasks))


def t1_frontier(D, T1, tag, variant, b, split, selftest, actprobe_fn):
    """m_frontier.table1_job with levels_v2: per partition, parameters chosen on its validation split, evaluated on its
    test split; the three partitions' held-out counts summed per budget; variant = mean of the three seeds' frontiers."""
    E = D.cache(b)["episodes"]
    recd = {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}
    prot = "seen" if split == "allseen" else "unseen"
    Rs = {r: T1.roles(b, split, r, selftest) for r in T1.RUNS}
    tasks = sorted({recd[i]["task_id"] for r in T1.RUNS for g in ("train", "val", "test") for i in Rs[r][g]})
    test_tasks = sorted({recd[i]["task_id"] for r in T1.RUNS for i in Rs[r]["test"]})
    rng = np.random.default_rng(20261131 + 13 * T1.CELLS.index((b, split)))
    td = rng.integers(0, len(test_tasks), (P.N_BOOT, len(test_tasks)))
    Wtest = np.stack([np.bincount(td[k], minlength=len(test_tasks)) for k in range(P.N_BOOT)]).astype(float)
    W = np.ones((P.N_BOOT + 1, len(tasks)))
    for j, t in enumerate(tasks):
        if t in test_tasks:
            W[1:, j] = Wtest[:, test_tasks.index(t)]
    rules = [("gate+timer", None, "gate+timer"), ("gate+timer+ActProbe", "actprobe", RULE), ("gate+timer+STAC", "stac", RULE),
             (f"gate+timer+{variant}", variant, RULE)]
    curves, pts = {}, {}
    for name, det, rule in rules:
        seeds = T1.SEEDS if det == variant else [None]
        Cs, L0, S0, CV = [], [], [], []
        for sd in seeds:
            dirs = []
            for r in T1.RUNS:
                R = Rs[r]
                dets = {}
                if det is not None:
                    if det == variant:
                        with open(T1.SCORES / tag / b / f"{split}_{r}_s{sd}.pkl", "rb") as fh:
                            st = pickle.load(fh)["scores"]
                        dd = {g: {i: st[g][i][1] for i in R[g]} for g in ("val", "test")}
                    elif det == "actprobe":
                        a_ = actprobe_fn(b, split, r, R)
                        dd = {g: {i: a_[g][i][1] for i in R[g]} for g in ("val", "test")}
                    else:
                        dd = {g: {i: np.cumsum(E[i]["raw2"][:, 1].astype(np.float32)).astype(np.float64) for i in R[g]}
                              for g in ("val", "test")}
                    nn = _norm(dd, R["val"], R)
                    dets = {"X": {r: {g: [nn[g][i] for i in R[g]] for g in ("val", "test")}}}
                units = [dict(name=r, train=R["train"], val=R["val"], test=R["test"])]
                S = M.build_setting(b, units, recd, dets, pooled_timer=(prot == "unseen"))
                dirs.append((MF.candidates(S, rule, units, tasks, recd, None), MF.totals(units, tasks, recd)))
            C, cv, l0, s0 = MF.rule_curves(dirs, W)
            Cs.append(C)
            L0.append(l0)
            S0.append(s0)
            CV.append(cv[0])
        curves[name] = np.mean(Cs, 0)
        pts[name] = dict(loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist(), coverage=float(np.mean(CV)))
    return dict(setting=b, protocol=prot, analysis="table1_v2", curves=curves, points=pts, spreads={},
                n_episodes=sum(len(Rs[r]["test"]) for r in T1.RUNS), n_tasks=len(test_tasks))
