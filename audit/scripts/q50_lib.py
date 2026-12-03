"""[exp-Q50] Library for the Q50 re-analysis (per-task standardisation from k successes on ActProbe's released data).

Works ONLY from saved per-call scores of the evaluation of commit ec64ef7 (cross-validated protocol):
  * stack_shrunk (3 seeds): scratch/m0/eval_scores/test_ec64ef7/stack_shrunk/<B>/<fold>_s<seed>.pkl,
    scores[role][id] = (composed score with prior, EVIDENCE without prior); index 1 is what m_frontier.py uses;
  * retrained ActProbe 'full' (3 seeds) and STAC-Single ('stac_cumsum', training-free) through
    src/method/data.load_saved (val_ and test files of the audit runs), as scripts/m_frontier.py --mode test reads them.
Nothing is fitted or scored. The frontier is scripts/m_frontier.py's test_job, rewritten as a function of injected
scores and (possibly reduced) role lists; all its building blocks (candidates, totals, merge, rule_curves) and the
task draws (panel_v2._draws) are imported from m_frontier (which has a __main__ guard; importing runs nothing).
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import pickle  # noqa: E402
import sys  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import m_frontier as MF  # noqa: E402  (guarded by __main__; import runs nothing)

D1, M, P, CL = MF.D1, MF.M, MF.P, MF.CL
SETTINGS, PROTOCOLS, SHORT = D1.SETTINGS, D1.PROTOCOLS, D1.SHORT
SEEDS = D1.SEEDS
EVS = MF.EVS
# frontier rows: name -> detector key; ActProbe and stack: mean of the three seeds' frontier curves (as m_frontier)
ROWS = {"gate+timer+ActProbe": "actprobe", "gate+timer+STAC": "stac", "gate+timer+stack evidence": "stack"}
GT = "gate+timer"


def roles_full(b, prot):
    R = {}
    for f in D1.folds(b, prot):
        fx = D1.read_fold(b, f)
        R[f] = dict(train=list(fx["train"]), val=list(fx["val"]), test=list(fx["test"]))
    return R


def records(b):
    E = D1.cache(b)["episodes"]
    return {i: dict(task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in E.items()}


def load_scores(b, prot):
    """{det: {seed: {fold: {role: {id: per-call raw score array}}}}} for det in actprobe / stac / stack (evidence)."""
    out = {"actprobe": {}, "stac": {}, "stack": {}}
    R = roles_full(b, prot)
    for f in R:
        for s in SEEDS:
            dd = {}
            for g in ("val", "test"):
                sc, eps, provs = D1.load_saved(b, f, "full", s, g)
                assert all(p["valid"] for p in provs)
                dd[g] = {e["audit_id"]: np.asarray(x, np.float64) for e, x in zip(eps, sc)}
                assert set(dd[g]) == set(R[f][g])
            out["actprobe"].setdefault(s, {})[f] = dd
            with open(EVS / "stack_shrunk" / b / f"{f}_s{s}.pkl", "rb") as fh:
                st = pickle.load(fh)["scores"]
            out["stack"].setdefault(s, {})[f] = {g: {i: np.asarray(st[g][i][1], np.float64) for i in R[f][g]}
                                                 for g in ("val", "test")}
        dd = {}
        for g in ("val", "test"):
            sc, eps, _ = D1.load_saved(b, f, "stac_cumsum", None, g)
            dd[g] = {e["audit_id"]: np.asarray(x, np.float64) for e, x in zip(eps, sc)}
        out["stac"].setdefault(None, {})[f] = dd
    return out


# ----------------------------------------------------------------------------------------------- frontier
def frontier(b, prot, scores, R, R_full, recd, boot=True, gt=True):
    """m_frontier.test_job for gate + timer and the three alarms, from injected raw scores and role lists R (reduced
    or full); task list and bootstrap draws from the FULL test folds (identical draws to the post-hoc analysis).
    Returns {row: dict(C=curves (n_draws+1 or 1, |GRID|), loss=, saved= (draw-0 points, seed mean))}."""
    folds = list(R)
    tasks = sorted({recd[i]["task_id"] for f in folds for i in R_full[f]["test"]})
    dr = P._draws(b, tasks)
    if boot:
        Wb = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(MF.N_BOOT)]).astype(float)
        Wall = np.vstack([np.ones((1, len(tasks))), Wb])
    else:
        Wall = np.ones((1, len(tasks)))
    tix = set(tasks)
    units = [dict(name=f, train=R[f]["train"], val=R[f]["val"], test=R[f]["test"]) for f in folds]
    alltasks = sorted({recd[i]["task_id"] for u in units for g in ("val", "test") for i in u[g]})
    alltasks_full = sorted({recd[i]["task_id"] for f in folds for g in ("val", "test") for i in R_full[f][g]})
    assert alltasks == alltasks_full
    Wt = np.ones((Wall.shape[0], len(alltasks)))
    for j, t in enumerate(alltasks):
        if t in tix:
            Wt[:, j] = Wall[:, tasks.index(t)]
    tot = MF.totals(units, alltasks, recd)
    out = {}
    # gate + timer alone (no score; T1_RULES' definition, same Setting builder as test_job)
    if gt:
        S = M.build_setting(b, units, recd, {}, pooled_timer=(prot == "unseen"))
        tab = MF.merge([MF.candidates(S, GT, units, alltasks, recd, None)])
        C, cov, l0, s0 = MF.rule_curves([(tab, tot)], Wt)
        out[GT] = dict(C=C, loss=l0.tolist(), saved=s0.tolist(), coverage=float(cov[0]))
    for name, det in ROWS.items():
        Cs, L0, S0, CV = [], [], [], []
        for s, per_f in scores[det].items():
            dets = {"X": {}}
            for f in folds:
                vs = np.concatenate([per_f[f]["val"][i] for i in R[f]["val"]])
                med = float(np.median(vs))
                q75, q25 = np.percentile(vs, [75, 25])
                sc_ = float(q75 - q25) or float(np.std(vs)) or 1.0
                dets["X"][f] = {g: [(per_f[f][g][i] - med) / sc_ for i in R[f][g]] for g in ("val", "test")}
            S = M.build_setting(b, units, recd, dets, pooled_timer=(prot == "unseen"))
            tab = MF.merge([MF.candidates(S, "gate+X_global OR timer", units, alltasks, recd, None)])
            C, cov, l0, s0 = MF.rule_curves([(tab, tot)], Wt)
            Cs.append(C)
            L0.append(l0)
            S0.append(s0)
            CV.append(cov[0])
        out[name] = dict(C=np.mean(Cs, 0), loss=np.mean(L0, 0).tolist(), saved=np.mean(S0, 0).tolist(),
                         coverage=float(np.mean(CV)))
    return out


def diff_stats(Ca, Cb):
    """m_frontier.diffs for one curve pair (already a mean over settings if wanted): primary / at5 / at10 with the
    task-level interval (P.interval of draws 1..N) when bootstrap draws exist."""
    g5, g10 = int(np.argmin(np.abs(MF.GRID - 5))), int(np.argmin(np.abs(MF.GRID - 10)))
    m = Ca - Cb
    out = {}
    for key, vec in (("mean3_12", m.mean(1)), ("at5", m[:, g5]), ("at10", m[:, g10])):
        if len(vec) > 1:
            lo, hi = P.interval(vec[1:])
        else:
            lo = hi = float("nan")
        out[key] = (float(vec[0]), float(lo), float(hi))
    return out


# ------------------------------------------------------------------------------------------------ panel
def alarms_global(b, per_fold, R, folds):
    """COPY of scripts/m_eval.alarms, mode 'global' only (tau = fcp_tau(0.15) of the fold's validation successes'
    window max at q .25, alarms on the fold's test episodes; per-task false-alarm rate pooled over folds, sd over tasks
    with >= 5 test successes). per_fold: {f: {role: {id: per-call score}}}."""
    E = D1.cache(b)["episodes"]

    def rec(ids):
        return [dict(audit_id=i, task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in ids]
    pt = defaultdict(lambda: [0, 0])
    tot = [0, 0, 0, 0]
    for f in folds:
        ve, te = rec(R[f]["val"]), rec(R[f]["test"])
        vv = CL.window_scores([per_fold[f]["val"][e["audit_id"]] for e in ve], CL.cut_for(ve, "q025", b)[0])
        tv = CL.window_scores([per_fold[f]["test"][e["audit_id"]] for e in te], CL.cut_for(te, "q025", b)[0])
        vy = np.array([e["label"] for e in ve])
        tau = M.fcp_tau(vv[vy == 0], 0.15)
        for e, x in zip(te, tv):
            a = int(x >= tau)
            if e["label"] == 0:
                pt[e["task_id"]][0] += 1
                pt[e["task_id"]][1] += a
                tot[0] += 1
                tot[1] += a
            else:
                tot[2] += 1
                tot[3] += a
    fars = [a / n for n, a in pt.values() if n >= 5]
    return dict(far_sd=100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"),
                fpr=100 * tot[1] / max(tot[0], 1), tpr=100 * tot[3] / max(tot[2], 1))


def same_task(b, per_fold, R, folds, snap):
    """Same-task still-running AUROC q .25 of the score on the test folds (scripts/m_eval.aurocs' run25)."""
    E = D1.cache(b)["episodes"]
    us = []
    for f in folds:
        ids = R[f]["test"]
        eps = [dict(audit_id=i, task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in ids]
        us.append(([per_fold[f]["test"][i] for i in ids], eps))
    return 100 * M.auroc_units(us, b, snap=snap)["run_q025"]


SNAP = {"actprobe": True, "stac": False, "stack": False}      # m_eval: probe references tie-snapped, variants not


def panel(b, scores, R, folds):
    """Seed mean (as m_eval) of fpr / far_sd / tpr at alpha .15 and of run25 (snapped as m_eval, and exact)."""
    out = {}
    for det, per_seed in scores.items():
        al = [alarms_global(b, pf, R, folds) for pf in per_seed.values()]
        r_sn = [same_task(b, pf, R, folds, SNAP[det]) for pf in per_seed.values()]
        r_ex = [same_task(b, pf, R, folds, False) for pf in per_seed.values()]
        out[det] = dict({k: float(np.nanmean([a[k] for a in al])) for k in al[0]}, run25=float(np.mean(r_sn)),
                        run25_exact=float(np.mean(r_ex)), run25_seeds=r_sn, run25_exact_seeds=r_ex)
    return out


# ---------------------------------------------------------------------------------------- calibration cells
def success_cells(b, prot, R, recd):
    """{(setting, fold, role, task): sorted success ids} for role in (val, test); success = label 0."""
    out = {}
    for f, fx in R.items():
        for role in ("val", "test"):
            for i in fx[role]:
                key = (b, f, role, recd[i]["task_id"])
                out.setdefault(key, [])
                if recd[i]["label"] == 0:
                    out[key].append(i)
    return {k: sorted(v) for k, v in out.items()}


def cell_plan(succ, k, keep=5):
    """Number of calibration episodes per cell under the fixed rule (no random draw needed for counts):
    k if >= k + keep successes, else max(n - keep, 0); a cell with <= keep successes gets the pooled calibration
    calls of the other tasks of the same (setting, fold, role) -- POSSIBLE only if one of them has calibration
    episodes."""
    m = {key: (k if len(s) >= k + keep else max(len(s) - keep, 0)) for key, s in succ.items()}
    groups = defaultdict(list)
    for key in m:
        groups[key[:3]].append(key)
    plan = {}
    for key, n_cal in m.items():
        if n_cal > 0:
            kind = "full_k" if n_cal == k else "all_but_5"
            ok = True
        else:
            kind = "pooled_other_tasks"
            ok = any(m[o] > 0 for o in groups[key[:3]] if o != key)
        plan[key] = dict(n_succ=len(succ[key]), n_cal=n_cal, kind=kind, possible=ok)
    return plan


# ================================================================ step 3 (coordinator's decision, commit c8eb8b1)
def summarise(fr):
    """Compact per-draw summary of frontier curves: primary (mean over 3-12 %), value at 5 % and 10 % per draw
    (linear in the curve, so differences and means over settings can be formed afterwards per draw index)."""
    g5, g10 = int(np.argmin(np.abs(MF.GRID - 5))), int(np.argmin(np.abs(MF.GRID - 10)))
    return {r: dict(m=v["C"].mean(1), a5=v["C"][:, g5].copy(), a10=v["C"][:, g10].copy(), loss=v["loss"],
                    saved=v["saved"], coverage=v["coverage"]) for r, v in fr.items()}


def cells(design, b, prot, R, recd):
    """Calibration cells -> sorted success ids, and the cell of every (fold, role, id).
    design 'q50' (Q50 as written): (b, fold, role, task); group for the pooled rule (b, fold, role).
    design 'q50b' (seen only): (b, fold, task) pooling val and test roles; group (b, fold)."""
    succ, member = {}, {}
    for f, fx in R.items():
        for role in ("val", "test"):
            for i in fx[role]:
                t = recd[i]["task_id"]
                key = (b, f, role, t) if design == "q50" else (b, f, t)
                member[(f, role, i)] = key
                succ.setdefault(key, [])
                if recd[i]["label"] == 0:
                    succ[key].append(i)
    return {k: sorted(v) for k, v in succ.items()}, member


def group_of(key):
    return key[:-1]


def draw(succ_all, k, seed, keep=5):
    """One numpy default_rng(seed) stream over ALL cells of the design in sorted key order (Q49 convention):
    k successes without replacement (k if >= k + keep successes, else all but keep; none if <= keep)."""
    rng = np.random.default_rng(seed)
    cal, kind = {}, {}
    for key in sorted(succ_all):
        s = succ_all[key]
        m = k if len(s) >= k + keep else max(len(s) - keep, 0)
        kind[key] = "full_k" if m == k else ("all_but_5" if m > 0 else "pooled_other_tasks")
        cal[key] = sorted(rng.choice(s, size=m, replace=False).tolist()) if m > 0 else []
    return cal, kind


def reduce_roles(R, cal, b):
    rem = {cid for key, ids in cal.items() if key[0] == b for cid in ((key[1], i) for i in ids)}
    return {f: dict(train=list(fx["train"]), val=[i for i in fx["val"] if (f, i) not in rem],
                    test=[i for i in fx["test"] if (f, i) not in rem]) for f, fx in R.items()}


def role_index(R):
    return {(f, i): g for f, fx in R.items() for g in ("val", "test") for i in fx[g]}


def standardise(per_f, R, member, cal, gsd):
    """s -> (s - mean) / max(sd, 1e-6 gsd), mean / sd (ddof 0) over all calls of the cell's calibration episodes;
    a cell without calibration episodes uses the pooled calibration calls of the other cells of its group.
    Applied to every episode of the fold (removed ones included; they are not evaluated). Returns scores, n_floor."""
    ri = role_index(R)
    stats, nfloor = {}, 0
    keys = {k for k in member.values()}
    by_group = defaultdict(list)
    for key in keys:
        by_group[group_of(key)].append(key)

    def calls(key):
        f = key[1]
        return [per_f[f][ri[(f, i)]][i] for i in cal.get(key, [])]
    for key in keys:
        xs = calls(key)
        if not xs:
            xs = [x for o in by_group[group_of(key)] if o != key for x in calls(o)]
            assert xs, ("pooled rule undefined", key)
        x = np.concatenate(xs)
        mu, sd = float(x.mean()), float(x.std())
        if sd < 1e-6 * gsd:
            nfloor += 1
            sd = 1e-6 * gsd
        stats[key] = (mu, sd)
    out = {}
    for f, fx in R.items():
        out[f] = {}
        for g in ("val", "test"):
            out[f][g] = {}
            for i in fx[g]:
                mu, sd = stats[member[(f, g, i)]]
                out[f][g][i] = (per_f[f][g][i] - mu) / sd
    return out, nfloor


def standardise_loo(per_f, R, member, succ, gsd):
    """Leave-one-out: every episode standardised with the calls of the OTHER successes of its cell; fewer than 2
    such -> all successes of the other cells of its group. Returns scores, n_fallback_episodes, n_floor."""
    ri = role_index(R)
    by_group = defaultdict(list)
    for key in succ:
        by_group[group_of(key)].append(key)
    out, nfb, nfloor = {}, 0, 0
    for f, fx in R.items():
        out[f] = {}
        for g in ("val", "test"):
            out[f][g] = {}
            for i in fx[g]:
                key = member[(f, g, i)]
                others = [j for j in succ[key] if j != i]
                if len(others) < 2:
                    nfb += 1
                    others = [j for o in by_group[group_of(key)] if o != key for j in succ[o]]
                    assert others, ("loo fallback undefined", key)
                x = np.concatenate([per_f[f][ri[(f, j)]][j] for j in others])
                mu, sd = float(x.mean()), float(x.std())
                if sd < 1e-6 * gsd:
                    nfloor += 1
                    sd = 1e-6 * gsd
                out[f][g][i] = (per_f[f][g][i] - mu) / sd
    return out, nfb, nfloor
