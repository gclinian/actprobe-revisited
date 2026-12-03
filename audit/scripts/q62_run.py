"""[exp-Q62] Prediction Q62b (registered at fc4f7e4): design review of direction D16 on campaign 1 (post hoc, privileged,
on the seen test folds of the round-7 evaluation, token 928f258). ONE run. CPU only, <= 4 worker processes.

Data: campaign1_valid through the feature store (every record gpu = 1, asserted by the store); folds = e3_eval.build_folds
(seen_0..4; asserted equal to results/own/audit/folds/all40); saved per-call scores of the round-7 evaluation
(results/method_own/eval/scores: stac_single, all_gbt, actprobe_ens, safe_lstm_ens). No rollout, no training of a
baseline. Fitted here: the rehearsal composition (src/method_own/rim.py, unchanged) per seen fold on its TRAIN episodes.

Twin feature k(u) = outcome (1 = failure) of the OTHER noise seed of the same (task, init) in campaign 1; one rehearsal
(m = 1). Groups (repset.exact_twin of the two seeds' scene arrays, per task): EXACT = identical fixture and object
poses (libero_object 10 tasks + 5 LIBERO-10 tasks), DISPLACED = identical objects, fixtures displaced (libero_spatial,
libero_goal, 5 LIBERO-10 tasks). Suite-groups: object, L10_exact, L10_disp, spatial, goal.

Rows (seen folds; val + test scores):
  stac_single, all_gbt, actprobe (seed ensemble), safe_lstm (seed ensemble)   saved scores
  twin                       k(u) at every call (pre-execution prior alone)
  rim (twin + STAC-Single)   RIM fitted per fold on the TRAIN episodes, separately for EXACT and DISPLACED tasks
                             (parameters per twin error as the frozen config), evidence log1p(STAC / q), q = median STAC
                             of the fit calls; scored on val + test
  start gate (labelled)      'do not start when the twin failed' + gate + timer + STAC alarm (e3_twin_displaced._gate_ab),
                             fixed (always on) and optional (on / off chosen with the other parameters)
  SIMULATION A (twin flip)   k flipped independently per episode with prob eps(fold, group) = (1 - (T-50)/(A0-50)) / 2,
                             A0 = pre-execution same-task AUROC of the undegraded twin on the fold's TRAIN episodes of the
                             group (eps = 0 and flagged where A0 <= T); T in 58, 62, 66, 70; 20 replicates
                             (default_rng(1000 T + r)); composed with STAC-Single by the same RIM fit
  SIMULATION B (own flip)    the episode's OWN outcome flipped with eps = (100 - T) / 100 (expected pre-execution AUROC = T
                             on every task); default_rng(500000 + 1000 T + r); composed the same way. Independent of the
                             run's evidence given the outcome (optimistic).
Metrics: same-task still-running AUROC at q = .25 / .50 (pre-execution at q = 0 for priors) with e3_eval conventions
(pairs inside a fold; ActProbe / SAFE-LSTM windows tie-snapped over the fold's test set); intervals: task / scene with
INDEPENDENT draws per suite (boot_run 'perm' scheme, as eval_r9), plus seeds resampled within scenes (variance
components only). Pooled paper metric (q .25, raw windows). DR-M5 frontier (3-12 %) per suite (e3_eval.frontier_cell with
one column per episode; registered task / scene draws; extra seed draws), parameters on the suite's validation part,
evaluation on the test episodes of a subgroup's tasks (parameters unchanged). Group values: mean of suite-group values
per draw (registered reading) and pooled over the group's tasks (sums, per draw).
Checks before any new row (abort on failure): this code reproduces eval_r9 RESULT.json panel_ind (independent draws)
and eval RESULT.json frontier for stac_single / actprobe / all_gbt.
Output: scratch/q62/q62_result.pkl, results/method_own/q62_d16_design.json (via scripts/q62_report.py).
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import functools  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_eval as E  # noqa: E402
import e3_twin_displaced as TW  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_common as RC  # noqa: E402
from method_own import decision as DC  # noqa: E402
from method_own import featx as FX  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import rim as RIMm  # noqa: E402
from method_own import store as ST  # noqa: E402

OUT = RUN / "scratch/q62"
SUITES = E.SUITES
SHORT = {"libero_10": "L10", "libero_spatial": "spatial", "libero_goal": "goal", "libero_object": "object"}
PERM_SEED = 20261121
TARGETS = (58, 62, 66, 70)
NREP = 20
NWORK = 4
B = MO.N_BOOT
G = {}


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


# ---------------------------------------------------------------------------------------------- data
def load():
    ST.set_lock([], name="none (Q62b: post hoc on test folds read before)")
    idx, _ = ST.index()
    eps = {}
    for r in idx:
        if int(r["campaign"]) == 1:
            e = ST.episode(r["uid"])
            assert e["gpu"] == "1"
            eps[r["uid"]] = e
    folds = E.build_folds()
    seen = {f: fx for f, fx in folds.items() if f.startswith("seen")}
    by = defaultdict(dict)
    for u, e in eps.items():
        by[e["scene"]][e["seed"]] = u
    other, fixd, exact_task = {}, {}, defaultdict(set)
    for g, d in by.items():
        assert set(d) == {0, 1}, g
        ex, fx_, ob = RS.exact_twin(eps[d[0]], eps[d[1]])
        other[d[0]], other[d[1]] = d[1], d[0]
        t = eps[d[0]]["task"]
        exact_task[t].add(bool(ex))
        fixd.setdefault(t, []).append(fx_)
    assert all(len(v) == 1 for v in exact_task.values()), "exact / displaced not constant within a task"
    exact = {t: next(iter(v)) for t, v in exact_task.items()}
    for f, fx in seen.items():                         # both seeds of a scene on the same side of every split
        part = {u: p for p in ("train", "val", "test") for u in fx[p]}
        assert all(part[u] == part[other[u]] for u in part), f
    sg = {}
    for t in exact:
        s = next(e["suite"] for e in eps.values() if e["task"] == t)
        sg[t] = {"libero_object": "object", "libero_spatial": "spatial", "libero_goal": "goal"}.get(s) or \
            ("L10_exact" if exact[t] else "L10_disp")
    return eps, seen, other, exact, sg, {t: (float(np.median(v)), float(np.max(v))) for t, v in fixd.items()}


# ---------------------------------------------------------------------------------------------- item 1
def scene_effect(eps, exact, sg, fixd):
    out = {}
    scenes = defaultdict(list)
    for u, e in eps.items():
        scenes[e["scene"]].append(e)
    groups = {SHORT[s]: [t for t in exact if t.split("/")[0] == {"libero_10": "nom_long", "libero_spatial": "nom_spatial",
                                                                    "libero_goal": "nom_goal", "libero_object": "nom_object"}[s]]
              for s in SUITES}
    groups["L10_exact"] = [t for t in groups["L10"] if exact[t]]
    groups["L10_disp"] = [t for t in groups["L10"] if not exact[t]]
    groups["EXACT"] = [t for t in exact if exact[t]]
    groups["DISPLACED"] = [t for t in exact if not exact[t]]
    groups["ALL40"] = sorted(exact)
    for gi, (gname, tasks) in enumerate(groups.items()):
        tasks = sorted(tasks)
        tix = {t: j for j, t in enumerate(tasks)}
        sc = sorted(g for g in scenes if g.rsplit("|init", 1)[0] in tix)
        gt = np.array([tix[g.rsplit("|init", 1)[0]] for g in sc])
        n = np.full(len(sc), 2.0)
        k = np.array([sum(e["label"] for e in scenes[g]) for g in sc], float)
        pt = RA.icc_all(np.ones((1, len(sc))), n, k, gt, len(tasks))
        W = RC.boot_weights(gt, B, PERM_SEED + 700 + gi)
        bi = RA.icc_all(W["init"], n, k, gt, len(tasks))
        bt = RA.icc_all(W["task"], n, k, gt, len(tasks))
        per_task = {}
        for t in tasks:
            kk = k[gt == tix[t]]
            per_task[t] = dict(fail_rate=100 * kk.sum() / (2 * len(kk)), n_scenes=int(len(kk)),
                               scenes_0=int((kk == 0).sum()), scenes_1=int((kk == 1).sum()), scenes_2=int((kk == 2).sum()),
                               icc=float(pt["pair"][tix[t]][0]), icc_scene_ci=MO.interval(bi["pair"][tix[t]]),
                               exact=bool(exact[t]), fix_disp_median_mm=1000 * fixd[t][0], fix_disp_max_mm=1000 * fixd[t][1],
                               suite_group=sg[t])
        out[gname] = dict(tasks=tasks, n_scenes=len(sc), fail_rate=100 * k.sum() / (2 * len(sc)),
                          scenes_0=int((k == 0).sum()), scenes_1=int((k == 1).sum()), scenes_2=int((k == 2).sum()),
                          icc=float(pt["pair"]["pooled"][0]), icc_scene_ci=MO.interval(bi["pair"]["pooled"]),
                          icc_task_ci=MO.interval(bt["pair"]["pooled"]), icc_anova=float(pt["anova"]["pooled"][0]),
                          per_task=per_task)
    return out, groups


# ---------------------------------------------------------------------------------------------- rows
def rim_scores(seen, eps, kk, group_of):
    """RIM per seen fold, fitted on TRAIN episodes per twin group; {fold: {uid: per-call}} on val + test, + info."""
    S, P0, info = {}, {}, {}
    reh = {u: (int(kk[u]), 1) for u in eps}
    for f, fx in seen.items():
        S[f], P0[f] = {}, {}
        for grp in ("EXACT", "DISPLACED"):
            fit = [eps[u] for u in fx["train"] if group_of[eps[u]["task"]] == grp]
            q = float(np.median(np.concatenate([FX.stac(e) for e in fit]))) or 1.0
            ev = lambda u: np.log1p(FX.stac(eps[u]) / q)  # noqa: E731
            m = RIMm.RIM().fit(fit, reh, {e["uid"]: ev(e["uid"]) for e in fit})
            for u in fx["val"] + fx["test"]:
                if group_of[eps[u]["task"]] == grp:
                    S[f][u] = m.score(eps[u], reh, ev(u))
                    P0[f][u] = m.prior_only(eps[u], reh)
            info[f"{f}|{grp}"] = dict(kappa=m.kappa, a=m.a, b=m.b, c=m.c, q=q, n_fit=len(fit))
    return S, P0, info


def const_rows(seen, eps, kk):
    return {f: {u: np.full(eps[u]["n_calls"], float(kk[u])) for u in fx["val"] + fx["test"]} for f, fx in seen.items()}


def pre_auc(uids, eps, kk):
    """pre-execution same-task AUROC (%) of a binary per-episode prior among same-task rollouts (all pairs, ties .5)."""
    by = defaultdict(lambda: [[], []])
    for u in uids:
        by[eps[u]["task"]][int(eps[u]["label"])].append(kk[u])
    num = den = 0.0
    for t, (s0, s1) in by.items():
        if not s0 or not s1:
            continue
        a, b = np.array(s1, float), np.array(s0, float)
        M = MO.cmp(a, b)
        num += M.sum()
        den += M.size
    return 100 * num / den if den else math.nan


# ---------------------------------------------------------------------------------------------- same-task
class PermBoot(MO.Boot):
    def __init__(self, scene_task, si):
        super().__init__(scene_task)
        if si:
            p = np.random.default_rng(PERM_SEED + si).permutation(self.B)
            self.Wi, self.Wt = self.Wi[p], self.Wt[p]


def sums(blocks, boot):
    num = den = 0.0
    ni, di, nt, dt = (np.zeros(boot.B) for _ in range(4))
    for bl in blocks:
        U, N = bl["U"], bl["N"]
        u, n = U.sum(), N.sum()
        if n == 0:
            continue
        num += u
        den += n
        gi = np.array([boot.six[g] for g in bl["scenes"]])
        W = boot.Wi[:, gi]
        dU, dN = np.diag(U), np.diag(N)
        Uo, No = U - np.diag(dU), N - np.diag(dN)
        ni += W @ dU + ((W @ Uo) * W).sum(1)
        di += W @ dN + ((W @ No) * W).sum(1)
        mt = boot.Wt[:, gi[0]]
        nt += mt * u
        dt += mt * n
    return dict(num=num, den=den, ni=ni, di=di, nt=nt, dt=dt)


def add_sums(a, b):
    return {k: a[k] + b[k] for k in a}


def ratio(s):
    with np.errstate(invalid="ignore", divide="ignore"):
        return dict(value=100 * s["num"] / s["den"] if s["den"] else math.nan, scene=100 * s["ni"] / s["di"],
                    task=100 * s["nt"] / s["dt"], pairs=s["den"])


def seed_sums(units, q, taskset, wseed):
    """same-task pair sums with EPISODE weights (seeds resampled within scene): wseed {uid: (B,)}."""
    num = den = 0.0
    nb, db = np.zeros(B), np.zeros(B)
    for v, ep in units:
        y = np.array([int(e["label"]) for e in ep])
        L = np.array([e["length"] for e in ep])
        _, raw = MO.cut(ep, q)
        risk = L >= raw
        tasks = np.array([e["task"] for e in ep])
        for t in sorted(set(tasks) & taskset):
            m = tasks == t
            F = np.flatnonzero(m & (y == 1))
            S = np.flatnonzero(m & (y == 0) & risk)
            if not len(F) or not len(S):
                continue
            M = MO.cmp(v[F], v[S])
            WF = np.stack([wseed[ep[i]["uid"]] for i in F], 1)
            WS = np.stack([wseed[ep[i]["uid"]] for i in S], 1)
            num += M.sum()
            den += M.size
            nb += np.einsum("bf,fs,bs->b", WF, M, WS)
            db += WF.sum(1) * WS.sum(1)
    return num, den, nb, db


def windows(rows, seen, eps):
    """{(row, fold, q): {uid: window value}} on the fold's TEST ids (snapped for probes over the whole fold test set)."""
    Wv = {}
    for row, S in rows.items():
        for f, fx in seen.items():
            ids = fx["test"]
            ep = [eps[i] for i in ids]
            for q in (0.0, 0.25, 0.50):
                v = MO.window([S[f][i] for i in ids], MO.cut(ep, q)[0]) if q else np.array([S[f][i][0] for i in ids])
                raw = dict(zip(ids, v))
                Wv[(row, f, q, "raw")] = raw
                Wv[(row, f, q, "snap")] = dict(zip(ids, E.snap(v))) if row in ("actprobe", "safe_lstm") else raw
    return Wv


SUITE_OF_SG = {"object": "libero_object", "L10_exact": "libero_10", "L10_disp": "libero_10", "spatial": "libero_spatial",
               "goal": "libero_goal", "L10": "libero_10"}


def auc_cells(row_list, Wv, seen, eps, sg_tasks, boots, qs=(0.0, 0.25, 0.50)):
    """{(row, sg, q): sums} for the suite-groups (and full suites) with the suite's independent draws."""
    out = {}
    for row in row_list:
        for sgn, tasks in sg_tasks.items():
            s = SUITE_OF_SG[sgn]
            ts = set(tasks)
            for q in qs:
                units = []
                for f, fx in seen.items():
                    ids = [i for i in fx["test"] if eps[i]["task"] in ts]
                    if ids:
                        units.append((np.array([Wv[(row, f, q, "snap")][i] for i in ids]), [eps[i] for i in ids]))
                out[(row, sgn, q)] = sums(E.same_task_blocks(units, q if q else 1e-9), boots[s])
    return out


def pooled_paper(row, Wv, seen, eps, suite):
    units = []
    for f, fx in seen.items():
        ids = [i for i in fx["test"] if eps[i]["suite"] == suite]
        units.append((np.array([Wv[(row, f, 0.25, "raw")][i] for i in ids]), [eps[i] for i in ids]))
    return E.pooled_stat(units, None)["value"]


GROUPS_SG = {"EXACT": ["object", "L10_exact"], "DISPLACED": ["spatial", "goal", "L10_disp"],
             "ALL40": ["L10", "spatial", "goal", "object"], "L10": ["L10"]}


def group_auc(cells, row, ref, q):
    """differences row - ref per group: mean of suite-group values (per draw) and pooled over the group's tasks."""
    res = {}
    for gname, sgs in list(GROUPS_SG.items()) + [(k, [k]) for k in ("object", "L10_exact", "L10_disp", "spatial", "goal")]:
        A = [ratio(cells[(row, s, q)]) for s in sgs]
        R = [ratio(cells[(ref, s, q)]) for s in sgs] if ref else None
        mean_v = float(np.mean([a["value"] for a in A]))
        d = dict(level=mean_v, level_task_ci=MO.interval(np.mean([a["task"] for a in A], 0)))
        if ref:
            d["d"] = mean_v - float(np.mean([r["value"] for r in R]))
            d["d_task_ci"] = MO.interval(np.mean([a["task"] - r["task"] for a, r in zip(A, R)], 0))
            d["d_scene_ci"] = MO.interval(np.mean([a["scene"] - r["scene"] for a, r in zip(A, R)], 0))
            d["_d_task"] = np.mean([a["task"] - r["task"] for a, r in zip(A, R)], 0)
            d["_d_scene"] = np.mean([a["scene"] - r["scene"] for a, r in zip(A, R)], 0)
        sa = functools.reduce(add_sums, [cells[(row, s, q)] for s in sgs])
        pa = ratio(sa)
        d["pooled_level"] = pa["value"]
        if ref:
            sr = ratio(functools.reduce(add_sums, [cells[(ref, s, q)] for s in sgs]))
            d["pooled_d"] = pa["value"] - sr["value"]
            d["pooled_d_task_ci"] = MO.interval(pa["task"] - sr["task"])
            d["pooled_d_scene_ci"] = MO.interval(pa["scene"] - sr["scene"])
            d["_pooled_d_task"], d["_pooled_d_scene"] = pa["task"] - sr["task"], pa["scene"] - sr["scene"]
        res[gname] = d
    return res


# ---------------------------------------------------------------------------------------------- frontier
def frontier_points2(tab, tot, Wv, Wt):
    """frontier.frontier_points with separate weights for the selection (val) and evaluation (test) columns."""
    order = np.lexsort(np.array([[k[3] for k in tab["keys"]], [k[2] for k in tab["keys"]], [k[1] for k in tab["keys"]],
                                 [k[0] for k in tab["keys"]]]))
    rank = np.empty(len(order))
    rank[order] = np.arange(len(order))
    with np.errstate(invalid="ignore", divide="ignore"):
        vsav = (tab["VS"] @ Wv.T) / (Wv @ tot["VF"])[None, :]
        vlos = (tab["VL"] @ Wv.T) / (Wv @ tot["VN"])[None, :]
    tsav = tab["TS"] @ Wt.T
    tlos = tab["TL"] @ Wt.T
    TFw, TNw = Wt @ tot["TF"], Wt @ tot["TN"]
    vsav = np.nan_to_num(vsav)
    keyb = vsav - 1e-7 * vlos - 1e-12 * rank[:, None]
    nb = len(FR.BUDGETS)
    outL = np.zeros((Wv.shape[0], nb))
    outS = np.zeros_like(outL)
    d = np.arange(Wv.shape[0])
    for jb, Bb in enumerate(FR.BUDGETS):
        k = np.where(vlos <= Bb + 1e-12, keyb, -np.inf)
        idx = k.argmax(0)
        none = ~np.isfinite(k[idx, d])
        outS[:, jb] = np.where(none, 0.0, tsav[idx, d])
        outL[:, jb] = np.where(none, 0.0, tlos[idx, d])
    return outL, outS, TFw, TNw


def curve_of(parts):
    """parts: list of (L, S, F, N): summed, then the frontier curve per draw (FR.curve)."""
    L = sum(p[0] for p in parts)
    S = sum(p[1] for p in parts)
    F = sum(p[2] for p in parts)
    N = sum(p[3] for p in parts)
    with np.errstate(invalid="ignore", divide="ignore"):
        loss = 100 * L / N[:, None]
        saved = 100 * S / F[:, None]
    C = np.zeros((L.shape[0], len(FR.GRID)))
    for d in range(L.shape[0]):
        C[d] = FR.curve(loss[d], saved[d])[0]
    return C


def fr_setup(s, si):
    seen, eps, rec = G["seen"], G["eps"], G["rec"]
    units = [dict(name=f, **{p: [i for i in seen[f][p] if eps[i]["suite"] == s] for p in ("train", "val", "test")})
             for f in sorted(seen)]
    colix, ckeys = {}, []
    for u in units:
        for sp, g in (("val_loo", "val"), ("test", "test")):
            idx = []
            for i in u[g]:
                idx.append(len(ckeys))
                ckeys.append((u["name"], g, i))
            colix[f"{u['name']}|{sp}"] = np.array(idx, dtype=int)
    n = len(ckeys)
    scene_task = {eps[i]["scene"]: eps[i]["task"] for (_, _, i) in ckeys}
    boot = MO.Boot(scene_task, seed=MO.BOOT_SEED + 7 + si)
    six = np.array([boot.six[eps[i]["scene"]] for (_, _, i) in ckeys])
    one = np.ones((1, n))
    Wt = np.vstack([one, boot.Wt[:, six]])
    Wsc = np.vstack([one, boot.Wi[:, six]])
    rng = np.random.default_rng(MO.BOOT_SEED + 400 + si)
    sd = {}
    for g in sorted(scene_task):
        sd[g] = rng.multinomial(2, [0.5, 0.5], size=B).astype(float)           # (B, 2): weights of seeds 0, 1
    Wsd = np.vstack([one, np.stack([sd[eps[i]["scene"]][:, eps[i]["seed"]] for (_, _, i) in ckeys], 1)])
    is_test = np.array([g == "test" for (_, g, _) in ckeys])
    col_task = np.array([eps[i]["task"] for (_, _, i) in ckeys])
    return dict(units=units, colix=colix, n=n, W=dict(task=Wt, scene=Wsc, seed=Wsd), is_test=is_test, col_task=col_task)


def _fr_job(args):
    row, s, si, subsets, wtypes, gate = args
    key = (s, si)
    if key not in G["fr_setup"]:
        G["fr_setup"][key] = fr_setup(s, si)
    st = G["fr_setup"][key]
    rec = G["rec"]
    units, colix, n = st["units"], st["colix"], st["n"]
    tot = E.totals_cols(units, colix, rec, n)

    def tab_for(S, gate_on):
        dets = {} if S is None else {"X": {u["name"]: {"val": [S[u["name"]][i] for i in u["val"]],
                                                       "test": [S[u["name"]][i] for i in u["test"]]} for u in units}}
        St = DC._setting("q62", "seen", units, rec, dets)
        if gate_on:
            St.aborts = functools.partial(TW._gate_ab, St, gate=G["gate"])
        return E.candidates_cols(St, "gate+X_global OR timer" if S is not None else "gate+timer", units, colix, rec)
    S = G["rows"][row] if row != "gate_timer" and not row.startswith("startgate") else \
        (G["rows"]["stac_single"] if row.startswith("startgate") else None)
    if row == "startgate_fixed":
        tab = tab_for(S, True)
    elif row == "startgate_optional":
        t0, t1 = tab_for(S, False), tab_for(S, True)
        tab = {k: np.concatenate([t0[k], t1[k]]) for k in ("VS", "VL", "TS", "TL")}
        tab["keys"] = [k for k in t0["keys"]] + [(k[0], k[1], k[2], 1.0) for k in t1["keys"]]
    else:
        tab = tab_for(S, False)
    out = {}
    for sub, tasks in subsets.items():
        mt = st["is_test"] & np.isin(st["col_task"], list(tasks))
        mv = ~st["is_test"]
        for wt in wtypes:
            W = st["W"][wt]
            out[(sub, wt)] = frontier_points2(tab, tot, W * mv[None, :], W * mt[None, :])
    return row, s, out


def frontier_rows(rows_needed, subsets_by_suite, wtypes, log_every=50):
    jobs = [(r, s, si, subsets_by_suite[s], wtypes, None) for r in rows_needed for si, s in enumerate(SUITES)]
    res = {}
    import multiprocessing as mp
    with mp.get_context("fork").Pool(NWORK) as pool:
        for j, (row, s, out) in enumerate(pool.imap_unordered(_fr_job, jobs, chunksize=1)):
            for k, v in out.items():
                res[(row, s) + k] = v
            if (j + 1) % log_every == 0:
                log(f"  frontier jobs {j + 1}/{len(jobs)}")
    return res


FR_SG = {"object": ("libero_object", "all"), "L10_exact": ("libero_10", "exact"), "L10_disp": ("libero_10", "disp"),
         "spatial": ("libero_spatial", "all"), "goal": ("libero_goal", "all"), "L10": ("libero_10", "all")}


def fr_group(FRr, row, ref, wt):
    out = {}
    for gname, sgs in list(GROUPS_SG.items()) + [(k, [k]) for k in FR_SG]:
        Ca = [curve_of([FRr[(row,) + FR_SG[g] + (wt,)]]) for g in sgs]
        Cr = [curve_of([FRr[(ref,) + FR_SG[g] + (wt,)]]) for g in sgs]
        Dm = np.mean([a - r for a, r in zip(Ca, Cr)], 0)
        sm = FR.summary(Dm, np.zeros_like(Dm))
        Pa = curve_of([FRr[(row,) + FR_SG[g] + (wt,)] for g in sgs])
        Pr = curve_of([FRr[(ref,) + FR_SG[g] + (wt,)] for g in sgs])
        sp = FR.summary(Pa, Pr)
        out[gname] = dict(primary=sm["primary"], primary_ci=sm["primary_ci"], at5=sm["at5"], at10=sm["at10"],
                          level=float(np.mean([c[0].mean() for c in Ca])), pooled_primary=sp["primary"],
                          pooled_primary_ci=sp["primary_ci"], _draws=Dm.mean(1)[1:], _pdraws=(Pa - Pr).mean(1)[1:],
                          finite=int(np.isfinite(Dm[1:]).all(1).sum()))
    return out


# ---------------------------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    eps, seen, other, exact, sg, fixd = load()
    log(f"loaded {len(eps)} campaign-1 episodes; seen folds {sorted(seen)}; exact tasks {sum(exact.values())}")
    kk = {u: int(eps[other[u]]["label"]) for u in eps}
    group_of = {t: ("EXACT" if exact[t] else "DISPLACED") for t in exact}
    # ---- item 1
    SE, groups = scene_effect(eps, exact, sg, fixd)
    log("scene effect done")
    sg_tasks = {"object": groups["object"], "L10_exact": groups["L10_exact"], "L10_disp": groups["L10_disp"],
                "spatial": groups["spatial"], "goal": groups["goal"], "L10": groups["L10"]}
    # ---- references
    rows = {}
    for r, fn in (("stac_single", "stac_single"), ("all_gbt", "all_gbt"), ("actprobe", "actprobe_ens"),
                  ("safe_lstm", "safe_lstm_ens")):
        S = E.load_scores(RUN / "results/method_own/eval/scores" / f"{fn}.npz")
        rows[r] = {f: S[f] for f in seen}
    rows["twin"] = const_rows(seen, eps, kk)
    boots = {}
    for si, s in enumerate(SUITES):
        ids = [i for f in seen for i in seen[f]["test"] if eps[i]["suite"] == s]
        boots[s] = PermBoot({eps[i]["scene"]: eps[i]["task"] for i in ids}, si)
    # ---- checks against the registered evaluation (before any new row)
    Wv = windows({k: rows[k] for k in ("stac_single", "all_gbt", "actprobe")}, seen, eps)
    cells = auc_cells(["stac_single", "all_gbt", "actprobe"], Wv, seen, eps,
                      {"L10": groups["L10"], "spatial": groups["spatial"], "goal": groups["goal"], "object": groups["object"]},
                      boots, qs=(0.25, 0.50))
    r9 = json.loads((RUN / "results/method_own/eval_r9/RESULT.json").read_text())["panel_ind"]
    reg = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    dmax = 0.0
    nchk = 0
    for row in ("stac_single", "all_gbt", "actprobe"):
        for s in SUITES:
            for q, k in ((0.25, "run25"), (0.50, "run50")):
                v = ratio(cells[(row, SHORT[s] if s != "libero_10" else "L10", q)])["value"]
                dmax = max(dmax, abs(v - r9[row]["seen"]["all"][s][k]))
                nchk += 1
            p = pooled_paper(row, Wv, seen, eps, s)
            dmax = max(dmax, abs(p - reg["panel"][row]["seen"]["all"][s]["paper"]))
            nchk += 1
    for row in ("stac_single", "all_gbt"):
        a = [ratio(cells[(row, k, 0.25)])["task"] - ratio(cells[("actprobe", k, 0.25)])["task"] for k in ("L10", "spatial", "goal", "object")]
        ci = MO.interval(np.mean(a, 0))
        rci = r9[row]["seen"]["all"]["mean4"]["d_actprobe_run25_task_ci"]
        dmax = max(dmax, abs(ci[0] - rci[0]), abs(ci[1] - rci[1]))
        nchk += 2
    log(f"check same-task / pooled vs registered: {nchk} numbers, max |diff| {dmax:.3g}")
    assert dmax <= 1e-9, dmax
    G.update(seen=seen, eps=eps, rec={i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"]))
                                      for i, e in eps.items()}, rows=rows, fr_setup={}, gate={u: bool(kk[u]) for u in eps})
    subsets = {s: {"all": set(groups[SHORT[s] if s != "libero_10" else "L10"])} for s in SUITES}
    subsets["libero_10"].update(exact=set(groups["L10_exact"]), disp=set(groups["L10_disp"]))
    FRc = frontier_rows(["stac_single", "all_gbt", "actprobe"], {s: {"all": subsets[s]["all"]} for s in SUITES}, ("task",))
    dmax = 0.0
    nchk = 0
    for row in ("stac_single", "all_gbt"):
        Cs = {s: (curve_of([FRc[(row, s, "all", "task")]]), curve_of([FRc[("actprobe", s, "all", "task")]])) for s in SUITES}
        for s in SUITES:
            sm = FR.summary(*Cs[s])
            rv = reg["frontier"]["seen"]["all"][row][s]["vs_actprobe"]
            dmax = max(dmax, abs(sm["primary"] - rv["primary"]), abs(sm["primary_ci"][0] - rv["primary_task_ci"][0]))
            nchk += 2
        Dm = np.mean([a - b for a, b in Cs.values()], 0)
        sm = FR.summary(Dm, np.zeros_like(Dm))
        rv = reg["frontier"]["seen"]["all"][row]["mean4"]["vs_actprobe"]
        dmax = max(dmax, abs(sm["primary"] - rv["primary"]), abs(sm["primary_ci"][0] - rv["primary_task_ci"][0]),
                   abs(sm["primary_ci"][1] - rv["primary_task_ci"][1]))
        nchk += 3
    log(f"check frontier vs registered: {nchk} numbers, max |diff| {dmax:.3g}")
    assert dmax <= 1e-9, dmax
    checks = dict(same_task_pooled_max=float(dmax), frontier_max=float(dmax))
    # ---- item 2: privileged upper bound
    rows["rim"], rows["rim_prior"], rim_info = rim_scores(seen, eps, kk, group_of)
    G["rows"] = rows
    log("rim fitted per fold")
    main_rows = ["stac_single", "all_gbt", "actprobe", "safe_lstm", "twin", "rim"]
    Wv = windows({k: rows[k] for k in main_rows + ["rim_prior"]}, seen, eps)
    cells = auc_cells(main_rows + ["rim_prior"], Wv, seen, eps, sg_tasks, boots)
    A = {}
    for row in main_rows:
        for q in (0.25, 0.50):
            A[(row, q, "level")] = group_auc(cells, row, None, q)
            for ref in ("stac_single", "actprobe", "all_gbt", "safe_lstm"):
                if ref != row:
                    A[(row, q, ref)] = group_auc(cells, row, ref, q)
    for row in ("twin", "rim_prior"):
        A[(row, 0.0, "level")] = group_auc(cells, row, None, 0.0)
        A[(row, 0.0, "actprobe")] = group_auc(cells, row, "actprobe", 0.0)
    paper = {row: {s: pooled_paper(row, Wv, seen, eps, s) for s in SUITES} for row in main_rows}
    log("same-task panel done")
    # seed-level bootstrap for variance components (same-task), episode weights within scene
    rng = np.random.default_rng(MO.BOOT_SEED + 450)
    wseed = {}
    for g in sorted({e["scene"] for e in eps.values()}):
        d = rng.multinomial(2, [0.5, 0.5], size=B).astype(float)
        for s_ in (0, 1):
            wseed[g + f"|s{s_}"] = d[:, s_]
    wseed_u = {u: wseed[e["scene"] + f"|s{e['seed']}"] for u, e in eps.items()}
    VSD = {}
    for gname, sgs in GROUPS_SG.items():
        ts = set(t for g_ in sgs for t in sg_tasks[g_])
        for row in ("rim", "actprobe", "stac_single"):
            units = []
            for f, fx in seen.items():
                ids = [i for i in fx["test"] if eps[i]["task"] in ts]
                units.append((np.array([Wv[(row, f, 0.25, "snap")][i] for i in ids]), [eps[i] for i in ids]))
            VSD[(gname, row)] = seed_sums(units, 0.25, ts, wseed_u)
    # frontier: main rows, subsets, three weight types
    fr_main = ["actprobe", "stac_single", "all_gbt", "rim", "safe_lstm", "startgate_fixed", "startgate_optional"]
    FRm = frontier_rows(fr_main, subsets, ("task", "scene", "seed"))
    FRm.update({k: v for k, v in FRc.items()})
    log("frontier main rows done")
    FG = {}
    for row in fr_main:
        for ref in ("actprobe", "stac_single", "all_gbt"):
            if ref != row:
                for wt in ("task", "scene", "seed"):
                    FG[(row, ref, wt)] = fr_group(FRm, row, ref, wt)
    gate_rates = {}
    for gname, sgs in GROUPS_SG.items():
        ts = set(t for g_ in sgs for t in sg_tasks[g_])
        te = [i for f in seen for i in seen[f]["test"] if eps[i]["task"] in ts]
        gate_rates[gname] = dict(refuses_successes=100 * float(np.mean([kk[i] for i in te if eps[i]["label"] == 0])),
                                 refuses_failures=100 * float(np.mean([kk[i] for i in te if eps[i]["label"] == 1])))
    # ---- item 3: SIMULATION
    A0 = {}
    for f, fx in seen.items():
        for grp in ("EXACT", "DISPLACED"):
            A0[(f, grp)] = pre_auc([u for u in fx["train"] if group_of[eps[u]["task"]] == grp], eps, kk)
    sim = {}
    sim_rows = []
    test_fold_of = {u: f for f, fx in seen.items() for u in fx["test"]}
    assert len(test_fold_of) == len(eps)
    for mode in ("A", "B"):
        for T in TARGETS:
            for r in range(NREP):
                rng = np.random.default_rng((0 if mode == "A" else 500000) + 1000 * T + r)
                flip_u = rng.random(len(eps))
                uids = sorted(eps)
                kd = {}
                eps_used = {}
                for j, u in enumerate(uids):
                    grp = group_of[eps[u]["task"]]
                    f = test_fold_of[u]                                  # the fold whose test part holds u
                    if mode == "A":
                        a0 = A0[(f, grp)]
                        e_ = 0.5 * (1 - (T - 50) / (a0 - 50)) if a0 > T else 0.0
                        base = kk[u]
                    else:
                        e_ = (100 - T) / 100
                        base = int(eps[u]["label"])
                    kd[u] = int(base) ^ int(flip_u[j] < e_)
                    eps_used[(f, grp)] = e_
                name = f"sim{mode}_{T}_{r}"
                S, _, _ = rim_scores(seen, eps, kd, group_of)
                rows[name] = S
                sim[name] = dict(mode=mode, T=T, r=r, eps=dict(eps_used), unreachable=sorted(
                    f"{f}|{g}" for (f, g), v in eps_used.items() if mode == "A" and A0[(f, g)] <= T),
                    pre_auc_test={gname: pre_auc([i for f in seen for i in seen[f]["test"]
                                                  if eps[i]["task"] in set(t for g_ in sgs for t in sg_tasks[g_])], eps, kd)
                                  for gname, sgs in GROUPS_SG.items()})
                sim_rows.append(name)
    log(f"simulation rows composed: {len(sim_rows)}")
    # note: the flip uses ONE eps per (test fold, group) for every episode (train / val / test) of that test fold's
    # assignment; training episodes of a fold are test episodes of another fold and carry that fold's eps
    G["rows"] = rows
    Wvs = windows({k: rows[k] for k in sim_rows + ["actprobe", "safe_lstm", "stac_single"]}, seen, eps)
    cells_s = auc_cells(sim_rows + ["actprobe", "safe_lstm", "stac_single"], Wvs, seen, eps,
                        {k: sg_tasks[k] for k in ("L10", "spatial", "goal", "object")}, boots, qs=(0.25,))
    FRs = frontier_rows(sim_rows, {s: {"all": subsets[s]["all"]} for s in SUITES}, ("task",))
    FRs.update({k: v for k, v in FRc.items()})
    log("simulation frontier done")
    simres = {}
    for name in sim_rows:
        out = {}
        for design, sgs in (("L10", ["L10"]), ("ALL40", ["L10", "spatial", "goal", "object"])):
            d = {}
            for ref in ("stac_single", "actprobe", "safe_lstm"):
                Aa = [ratio(cells_s[(name, s, 0.25)]) for s in sgs]
                Rr = [ratio(cells_s[(ref, s, 0.25)]) for s in sgs]
                d[f"d_{ref}"] = float(np.mean([a["value"] for a in Aa]) - np.mean([x["value"] for x in Rr]))
                d[f"d_{ref}_task_ci"] = MO.interval(np.mean([a["task"] - x["task"] for a, x in zip(Aa, Rr)], 0))
            Ca = [curve_of([FRs[(name, FR_SG[g][0], "all", "task")]]) for g in sgs]
            Cr = [curve_of([FRs[("actprobe", FR_SG[g][0], "all", "task")]]) for g in sgs]
            Dm = np.mean([a - r for a, r in zip(Ca, Cr)], 0)
            sm = FR.summary(Dm, np.zeros_like(Dm))
            d["fr_vs_actprobe"], d["fr_vs_actprobe_task_ci"] = sm["primary"], sm["primary_ci"]
            ss = [SUITES[["L10", "spatial", "goal", "object"].index(g)] for g in sgs]
            pp = np.mean([pooled_paper(name, Wvs, seen, eps, s) for s in ss])
            pa = np.mean([pooled_paper("actprobe", Wvs, seen, eps, s) for s in ss])
            d["paper"], d["paper_actprobe"] = float(pp), float(pa)
            d["dra1_frontier"] = sm["primary_ci"][0] > 0
            d["dra1_sametask"] = d["d_actprobe_task_ci"][0] > 0 and d["d_safe_lstm_task_ci"][0] > 0
            d["dra1_pooled"] = pp >= pa
            d["dra1_all"] = d["dra1_frontier"] and d["dra1_sametask"] and d["dra1_pooled"]
            out[design] = d
        simres[name] = dict(sim[name], **out)
        del rows[name]
    # ---- item 4: variance components
    VC = {}
    S0 = 50
    for gname, sgs in GROUPS_SG.items():
        T0 = len(set(t for g_ in sgs for t in sg_tasks[g_]))
        ent = {}
        # same-task rim - actprobe, pooled over the group's tasks
        dp = A[("rim", 0.25, "actprobe")][gname]
        vt, vs = float(np.nanvar(dp["_pooled_d_task"])), float(np.nanvar(dp["_pooled_d_scene"]))
        nr, dr, nbr, dbr = VSD[(gname, "rim")]
        na, da, nba, dba = VSD[(gname, "actprobe")]
        with np.errstate(invalid="ignore", divide="ignore"):
            vd = float(np.nanvar(100 * nbr / dbr - 100 * nba / dba))
        ent["sametask_rim_minus_actprobe"] = dict(var_task=vt, var_scene=vs, var_seed=vd)
        for wt_name, key in (("frontier_rim_vs_actprobe", ("rim", "actprobe")),):
            vtf = float(np.nanvar(FG[key + ("task",)][gname]["_pdraws"]))
            vsf = float(np.nanvar(FG[key + ("scene",)][gname]["_pdraws"]))
            vdf = float(np.nanvar(FG[key + ("seed",)][gname]["_pdraws"]))
            ent[wt_name] = dict(var_task=vtf, var_scene=vsf, var_seed=vdf)
        for k_, v in ent.items():
            s2b = max(0.0, T0 * (v["var_task"] - v["var_scene"]))
            vsc = max(0.0, T0 * (v["var_scene"] - v["var_seed"]))
            vse = T0 * v["var_seed"]
            v.update(T0=T0, S0=S0, sigma2_task=s2b, v_scene=vsc, v_seed=vse,
                     observed_halfwidth=1.96 * math.sqrt(v["var_task"]))
            pred = {}
            for (Tn, Sn) in ((10, 100), (40, 25), (40, 50), (10, 50), (T0, S0)):
                pred[f"{Tn}x{Sn}"] = 1.96 * math.sqrt((s2b + (vsc + vse) * S0 / Sn) / Tn)
            v["pred_halfwidth"] = pred
        VC[gname] = ent
    log("variance components done")
    res = dict(date=time.strftime("%Y-%m-%d %H:%M"), seconds=round(time.time() - t0, 1), checks=checks,
               scene_effect=SE, groups={k: v for k, v in groups.items()}, exact=exact, suite_group=sg,
               fixture_disp={t: dict(median_mm=1000 * a, max_mm=1000 * b) for t, (a, b) in fixd.items()},
               rim_info=rim_info, A=A, paper=paper, FG=FG, gate_rates=gate_rates, A0=A0, sim=simres, VC=VC,
               lock_denied=ST.denied_count())
    with open(OUT / "q62_result.pkl", "wb") as fh:
        pickle.dump(res, fh)
    log(f"written {OUT / 'q62_result.pkl'} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
