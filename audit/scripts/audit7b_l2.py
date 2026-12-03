"""[exp-Audit7b] Level-2 re-derivation of the own-rollout test evaluation (results/method_own/eval/) from the saved
per-call scores (results/method_own/eval/scores/*.npz), the per-seed baseline score files
(results/own/audit/runs/all40/<fold>/<det>/seed<k>/), the valid-set episode records
(data/smolvla_nominal/campaign{1,2}_valid/episodes.jsonl) and the fold files (results/own/audit/folds/all40/).

Own code for: windows, probe tie snapping, same-task (still-running) AUROC, pooled (paper) AUROC, Platt task prior,
conformal alarm false-alarm rates, matched pairs inside a scene, task-level bootstrap (own resampling).
The decision frontier point estimate uses the project's rule library (src/method_own/frontier.py + decision.py +
scripts/opv_analysis2.py: grid, timer, alarm calibration, budget selection) driven by this script (draw 0 only);
it is a check of the data flow and aggregation, not of the rule library.

CPU only. Usage: env/bin/python scripts/audit7b_l2.py  -> scratch/audit7b/l2_values.json, l2_boot.json, l2_log.txt
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
EV = RUN / "results/method_own/eval"
OUTD = RUN / "scratch/audit7b"
OUTD.mkdir(parents=True, exist_ok=True)
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
TOL = 1e-6
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


# ------------------------------------------------------------------ data
def records():
    E = {}
    for c in (1, 2):
        with open(RUN / f"data/smolvla_nominal/campaign{c}_valid/episodes.jsonl") as fh:
            for line in fh:
                if not line.strip():
                    continue
                r = json.loads(line)
                E[r["key"]] = dict(campaign=c, suite=r["bench"], task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                                   label=int(not r["success"]), L=int(r["n_calls"]), T=int(r["T"]), gpu=str(r["gpu"]),
                                   source_dir=r.get("source_dir"), rerun=bool(r.get("rerun_of_gpu0")),
                                   scene=f"{r['task']}|init{r['init']}", file=r["file"])
    return E


def load_npz_scores(p):
    z = np.load(p, allow_pickle=False)
    off, vals = z["off"], z["values"]
    out = defaultdict(dict)
    for j, (k, f) in enumerate(zip(z["keys"], z["fold"])):
        out[str(f)][str(k)] = np.asarray(vals[off[j]:off[j + 1]], float)
    return dict(out)


def seed_scores(det, folds):
    """{seed: {fold: {uid: per-call}}} from the baseline run directories (val + test)."""
    out = {}
    for s in (0, 1, 2):
        out[s] = {}
        for f in folds:
            d = {}
            for pre in ("", "val_"):
                p = RUN / f"results/own/audit/runs/all40/{f}/{det}/seed{s}"
                eps = json.loads((p / f"{pre}episodes.json").read_text())
                z = np.load(p / f"{pre}scores.npz")
                for j, e in enumerate(eps):
                    d[e["audit_id"]] = np.asarray(z[f"episode_{j}"], float)
            out[s][f] = d
    return out


# ------------------------------------------------------------------ metric primitives (own)
LIMIT = {}          # suite step limit in policy calls = max n_calls in the suite (time-outs run to the limit)


def limit_calls(e):
    return LIMIT[e["suite"]]


def cutq(e, q):
    raw = max(1, math.ceil(q * limit_calls(e)))
    return min(raw, e["L"]), raw


def winmax(s, e, q):
    c, _ = cutq(e, q)
    return float(np.max(s[:c]))


def tie_snap(v, tol=TOL):
    v = np.asarray(v, float)
    if len(v) == 0:
        return v
    o = np.argsort(v, kind="stable")
    sv = v[o]
    out_sorted = sv.copy()
    start = 0
    for j in range(1, len(sv) + 1):
        if j == len(sv) or sv[j] - sv[j - 1] > tol:
            out_sorted[start:j] = sv[start]
            start = j
    out = np.empty_like(v)
    out[o] = out_sorted
    return out


def pair_u(a, b):
    """sum over pairs (failure score a_i, success score b_j) of 1[a>b] + .5 1[a=b]; count."""
    a, b = np.asarray(a), np.asarray(b)
    if not len(a) or not len(b):
        return 0.0, 0
    d = a[:, None] - b[None, :]
    return float((d > 0).sum() + 0.5 * (d == 0).sum()), len(a) * len(b)


# ------------------------------------------------------------------ per-suite sufficient statistics
def windows_fold(S, f, ids, E, q, probe):
    v = np.array([winmax(S[f][i], E[i], q) for i in ids])
    return tie_snap(v) if probe else v


def same_task_sums(S, folds, prot, E, q=0.25, probe=False, ids_filter=None):
    """{suite: {task: [U, N]}} same-task pairs (failure vs at-risk success), summed over the protocol's folds."""
    out = {s: defaultdict(lambda: [0.0, 0]) for s in SUITES}
    for f in [x for x in folds if x.startswith(prot)]:
        ids = folds[f]["test"]
        v = dict(zip(ids, windows_fold(S, f, ids, E, q, probe)))     # snapped over the whole test fold
        by = defaultdict(lambda: ([], []))
        for i in ids:
            if ids_filter is not None and not ids_filter(i, f):
                continue
            e = E[i]
            _, raw = cutq(e, q)
            if e["label"] == 1:
                by[(e["suite"], e["task"])][0].append(v[i])
            elif e["L"] >= raw:
                by[(e["suite"], e["task"])][1].append(v[i])
        for (s, t), (F, Sx) in by.items():
            u, n = pair_u(F, Sx)
            out[s][t][0] += u
            out[s][t][1] += n
    return out


def pooled_sums(Sv, folds, prot, E):
    """{suite: (tasks, U (T x T), N (T x T))}: all failure-success pairs inside a fold and suite, by (task_F, task_S).
    Sv: {fold: {uid: window value}}."""
    out = {}
    for s in SUITES:
        tasks = sorted({E[i]["task"] for f in folds if f.startswith(prot) for i in folds[f]["test"] if E[i]["suite"] == s})
        tx = {t: j for j, t in enumerate(tasks)}
        U = np.zeros((len(tasks), len(tasks)))
        N = np.zeros_like(U)
        for f in [x for x in folds if x.startswith(prot)]:
            ids = [i for i in folds[f]["test"] if E[i]["suite"] == s]
            F = [i for i in ids if E[i]["label"] == 1]
            Sx = [i for i in ids if E[i]["label"] == 0]
            for i in F:
                for j in Sx:
                    a, b = Sv[f][i], Sv[f][j]
                    U[tx[E[i]["task"]], tx[E[j]["task"]]] += 1.0 if a > b else (0.5 if a == b else 0.0)
                    N[tx[E[i]["task"]], tx[E[j]["task"]]] += 1
        out[s] = (tasks, U, N)
    return out


def pooled_value(ps):
    vals = {s: 100 * U.sum() / N.sum() for s, (_, U, N) in ps.items()}
    return vals, float(np.mean([vals[s] for s in SUITES]))


def st_value(sums):
    vals = {}
    for s in SUITES:
        U = sum(x[0] for x in sums[s].values())
        N = sum(x[1] for x in sums[s].values())
        vals[s] = 100 * U / N
    return vals, float(np.mean([vals[s] for s in SUITES]))


def st_pairs(sums):
    return {s: int(sum(x[1] for x in sums[s].values())) for s in SUITES}


# ------------------------------------------------------------------ Platt task prior (own logistic regression)
def logit(p):
    return math.log(p / (1 - p))


def logreg(X, y, iters=100):
    X1 = np.column_stack([X, np.ones(len(X))])
    w = np.zeros(X1.shape[1])
    for _ in range(iters):
        z = X1 @ w
        p = 1 / (1 + np.exp(-z))
        g = X1.T @ (y - p) - 1e-6 * np.r_[w[:-1], 0]       # C = 1e6 equivalent (penalty 1/(2C) |w|^2)
        H = (X1 * (p * (1 - p))[:, None]).T @ X1 + 1e-6 * np.diag(np.r_[np.ones(len(w) - 1), 0])
        step = np.linalg.solve(H, g)
        w += step
        if np.abs(step).max() < 1e-12:
            break
    return w


def prior_windows(S, folds, prot, E):
    """{fold: {test uid: window max (q .25) of the prior-adjusted per-call score}} and the fitted coefficients."""
    out, coefs = {}, {}
    for f in [x for x in folds if x.startswith(prot)]:
        n, k = defaultdict(int), defaultdict(int)
        for i in folds[f]["train"]:
            n[E[i]["task"]] += 1
            k[E[i]["task"]] += E[i]["label"]
        glob = sum(k.values()) / sum(n.values())
        pr = lambda t: (k[t] + 1) / (n[t] + 2) if n[t] else glob  # noqa: E731
        val = folds[f]["val"]
        v = np.array([winmax(S[f][i], E[i], 0.25) for i in val])
        y = np.array([E[i]["label"] for i in val], float)
        lp = np.array([logit(pr(E[i]["task"])) for i in val])
        sd = float(np.std(v)) or 1.0
        a, b, c = logreg(np.column_stack([v / sd, lp]), y)
        coefs[f] = (a, b, c, sd)
        out[f] = {i: winmax(b * logit(pr(E[i]["task"])) + a * S[f][i] / sd + c, E[i], 0.25) for i in folds[f]["test"]}
    return out, coefs


# ------------------------------------------------------------------ alarms
def conformal_tau(x, alpha):
    n = len(x)
    if n == 0:
        return math.inf
    qq = min(math.ceil((n + 1) * (1 - alpha)) / n, 1.0)
    return float(np.quantile(np.asarray(x), qq))


def alarm_rates(S, folds, prot, E, alpha=0.15):
    res = {}
    for s in SUITES:
        per_task = defaultdict(lambda: [0, 0])
        fa = ns = 0
        for f in [x for x in folds if x.startswith(prot)]:
            val = folds[f]["val"]                                # all suites' val of the fold (one model)
            cv = [winmax(S[f][i], E[i], 0.25) for i in val if E[i]["label"] == 0]
            tau = conformal_tau(cv, alpha)
            for i in folds[f]["test"]:
                if E[i]["suite"] != s or E[i]["label"] != 0:
                    continue
                a = int(winmax(S[f][i], E[i], 0.25) >= tau)
                per_task[E[i]["task"]][0] += 1
                per_task[E[i]["task"]][1] += a
                ns += 1
                fa += a
        fars = [a / n for n, a in per_task.values() if n >= 5]
        res[s] = dict(fpr=100 * fa / ns, far_sd=100 * float(np.std(fars, ddof=1)))
    return dict(per_suite=res, fpr=float(np.mean([res[s]["fpr"] for s in SUITES])),
                far_sd=float(np.mean([res[s]["far_sd"] for s in SUITES])))


# ------------------------------------------------------------------ matched pairs inside a scene (LIBERO-10 set E)
def in_E(E):
    """exact replicate set: seeds 0, 2-5; seed 1 if fixture positions identical and first-step object positions
    within 1e-6 of seed 0 (store arrays, privileged scene state used only to define the set)."""
    idx = json.loads((RUN / "cache/e3/features/index.json").read_text())["episodes"]
    stem = {r["uid"]: (r["campaign"], r["stem"]) for r in idx}
    out = {}
    by = defaultdict(dict)
    for u, e in E.items():
        if e["suite"] == "libero_10":
            by[e["scene"]][e["seed"]] = u
    for g, d in by.items():
        ex = False
        if 0 in d and 1 in d:
            arr = []
            for sd in (0, 1):
                c, st = stem[d[sd]]
                with np.load(RUN / f"cache/e3/features/c{c}/{st}.npz", allow_pickle=False) as z:
                    arr.append((np.asarray(z["scene_fixture_pos"]), np.asarray(z["scene_obj0"], float)))
            (fa, oa), (fc, oc) = arr
            fix_ok = (fa.shape == fc.shape) and (fa.size == 0 or float(np.abs(fa - fc).max()) == 0)
            obj_ok = oa.shape == oc.shape and float(np.nanmax(np.abs(oa - oc))) <= 1e-6
            ex = bool(fix_ok and obj_ok)
        for sd, u in d.items():
            out[u] = sd in (0, 2, 3, 4, 5) or (sd == 1 and ex)
    return out


def matched(S, folds, E, inE, probe, q=0.25, locked=None, view="all"):
    """within-scene (matched pairs), all same-task and between-scene AUROC on seen folds; S: {fold: {uid: per-call}}."""
    acc = dict(all=[0.0, 0], within=[0.0, 0], between=[0.0, 0])
    scenes = set()
    n_eps = 0
    for f in [x for x in folds if x.startswith("seen")]:
        tst = set(folds[f]["test"])
        ids = sorted(i for i in S.get(f, {}) if i in E and E[i]["suite"] == "libero_10" and inE.get(i)
                     and (i in tst or E[i]["campaign"] == 2))
        if locked is not None and view in ("locked", "other"):
            ids = [i for i in ids if (i in locked) == (view == "locked")]
        if not ids:
            continue
        n_eps += len(ids)
        v = np.array([winmax(S[f][i], E[i], q) for i in ids])
        v = tie_snap(v) if probe else v
        val = dict(zip(ids, v))
        bytask = defaultdict(list)
        for i in ids:
            bytask[E[i]["task"]].append(i)
            scenes.add(E[i]["scene"])
        for t, li in bytask.items():
            F = [i for i in li if E[i]["label"] == 1]
            Sx = [i for i in li if E[i]["label"] == 0 and E[i]["L"] >= cutq(E[i], q)[1]]
            for i in F:
                for j in Sx:
                    m = 1.0 if val[i] > val[j] else (0.5 if val[i] == val[j] else 0.0)
                    acc["all"][0] += m
                    acc["all"][1] += 1
                    k = "within" if E[i]["scene"] == E[j]["scene"] else "between"
                    acc[k][0] += m
                    acc[k][1] += 1
    return {k: (100 * u / n if n else math.nan, n) for k, (u, n) in acc.items()} | dict(n_scenes=len(scenes), n_eps=n_eps)


# ------------------------------------------------------------------ own task bootstrap
def task_draws(n_tasks, B, rng):
    return rng.multinomial(n_tasks, np.full(n_tasks, 1 / n_tasks), size=B).astype(float)


def boot_same_task_diff(sA, sB, B, rng, coupled=False):
    """mean4 difference of same-task AUROC, tasks resampled within each suite (independent per suite unless coupled)."""
    acc = np.zeros(B)
    shared = None
    for s in SUITES:
        tasks = sorted(set(sA[s]) | set(sB[s]))
        if coupled:
            if shared is None or shared.shape[1] != len(tasks):
                shared = task_draws(len(tasks), B, rng)
            W = shared
        else:
            W = task_draws(len(tasks), B, rng)
        UA = np.array([sA[s][t][0] if t in sA[s] else 0 for t in tasks]); NA = np.array([sA[s][t][1] if t in sA[s] else 0 for t in tasks])
        UB = np.array([sB[s][t][0] if t in sB[s] else 0 for t in tasks]); NB = np.array([sB[s][t][1] if t in sB[s] else 0 for t in tasks])
        with np.errstate(invalid="ignore", divide="ignore"):
            acc += 100 * (W @ UA) / (W @ NA) - 100 * (W @ UB) / (W @ NB)
    return acc / len(SUITES)


def boot_pooled_diff(pA, pB, B, rng, coupled=False):
    acc = np.zeros(B)
    shared = None
    for s in SUITES:
        tasks, UA, NA = pA[s]
        tasks2, UB, NB = pB[s]
        assert tasks == tasks2
        if coupled:
            if shared is None:
                shared = task_draws(len(tasks), B, rng)
            W = shared
        else:
            W = task_draws(len(tasks), B, rng)

        def val(U, N):
            dU, dN = np.diag(U), np.diag(N)
            num = W @ dU + ((W @ (U - np.diag(dU))) * W).sum(1)     # t != u: m_t m_u; t = u: m_t (e3_eval rule)
            den = W @ dN + ((W @ (N - np.diag(dN))) * W).sum(1)
            return 100 * num / den
        acc += val(UA, NA) - val(UB, NB)
    return acc / len(SUITES)


def pct(x):
    x = x[np.isfinite(x)]
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


# ------------------------------------------------------------------ frontier (project rule library, own driver)
def frontier_level(S, folds, prot, E, rec):
    sys.path.insert(0, str(RUN / "src"))
    sys.path.insert(0, str(RUN / "scripts"))
    from method_own import frontier as FR  # noqa
    from method_own import decision as DC  # noqa
    curves = {}
    for s in SUITES:
        units = [dict(name=f, **{p: [i for i in folds[f][p] if E[i]["suite"] == s] for p in ("train", "val", "test")})
                 for f in folds if f.startswith(prot)]
        tasks = sorted({rec[i]["task_id"] for u in units for i in u["test"]})
        dets = {} if S is None else {"X": {u["name"]: {"val": [S[u["name"]][i] for i in u["val"]],
                                                       "test": [S[u["name"]][i] for i in u["test"]]} for u in units}}
        St = DC._setting("audit7b", prot, units, rec, dets)
        rule = "gate+X_global OR timer" if S is not None else "gate+timer"
        # tasks of the columns: test tasks plus validation-only tasks (unseen) -> use all tasks of val + test
        tasks = sorted({rec[i]["task_id"] for u in units for g in ("val", "test") for i in u[g]})
        tab = FR.candidates(St, rule, units, tasks, rec, None)
        tot = FR.totals(units, tasks, rec)
        C, cov, L0, S0 = FR.rule_curves([(tab, tot)], np.ones((1, len(tasks))))
        curves[s] = C[0]
    return curves


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    E = records()
    for e in E.values():
        LIMIT[e["suite"]] = max(LIMIT.get(e["suite"], 0), e["L"])
    log(f"suite limits (calls): {LIMIT}")
    folds = {f: json.loads((RUN / f"results/own/audit/folds/all40/{f}.json").read_text())
             for f in [f"{p}_{k}" for p in ("seen", "unseen") for k in range(5)]}
    # limit_calls cross-check against the store meta
    idx = json.loads((RUN / "cache/e3/features/index.json").read_text())["episodes"]
    ex = idx
    bad = 0
    for r in ex:
        with np.load(RUN / f"cache/e3/features/c{r['campaign']}/{r['stem']}.npz", allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
        bad += int(m["limit_calls"] != limit_calls(E[r["uid"]]) or m["n_calls"] != E[r["uid"]]["L"]
                   or m["label"] != E[r["uid"]]["label"])
    log(f"limit_calls/n_calls/label vs store meta: {len(ex)} checked (all), {bad} mismatches")
    V = {}
    rows = {}
    for name, fn in [("all_gbt", "all_gbt"), ("all_stack", "all_stack"), ("stac_single", "stac_single"),
                     ("lookup", "lookup"), ("actprobe", "actprobe_ens"), ("safe_mlp", "safe_mlp_ens"),
                     ("safe_lstm", "safe_lstm_ens")]:
        rows[name] = load_npz_scores(EV / "scores" / f"{fn}.npz")
    probe = {"actprobe", "safe_mlp", "safe_lstm"}
    # seeds and ens cross-check
    seeds = {}
    for b, det in (("actprobe", "full"), ("safe_mlp", "safe_mlp"), ("safe_lstm", "safe_lstm")):
        seeds[b] = seed_scores(det, folds)
        md = 0.0
        for f in folds:
            for i in folds[f]["test"] + folds[f]["val"]:
                m = np.mean([seeds[b][s][f][i] for s in (0, 1, 2)], 0)
                md = max(md, float(np.abs(m - rows[b][f][i]).max()))
        log(f"{b}: saved ens vs own mean of the three seed files, max |diff| = {md:.2e}")
    # ---- same-task q .25 / pooled / prior / alarms
    sums = {}
    for prot in ("seen", "unseen"):
        for r, S in rows.items():
            sums[(r, prot)] = same_task_sums(S, folds, prot, E, 0.25, r in probe)
            vals, m4 = st_value(sums[(r, prot)])
            V[f"run25/{r}/{prot}"] = dict(per_suite=vals, mean4=m4, pairs=st_pairs(sums[(r, prot)]))
            ex_vals = st_value(same_task_sums(S, folds, prot, E, 0.25, False))[1] if r in probe else None
            V[f"run25_exact/{r}/{prot}"] = ex_vals
        for b in probe:
            ms = []
            for s in (0, 1, 2):
                sm = same_task_sums(seeds[b][s], folds, prot, E, 0.25, True)
                sums[(f"{b}_seed{s}", prot)] = sm
                ms.append(st_value(sm)[1])
            V[f"run25/{b}_seedmean/{prot}"] = dict(mean4=float(np.mean(ms)), seeds=ms)
            ms_exact = [st_value(same_task_sums(seeds[b][s], folds, prot, E, 0.25, False))[1] for s in (0, 1, 2)]
            V[f"run25_exact/{b}_seedmean/{prot}"] = float(np.mean(ms_exact))
        log(f"same-task {prot} done ({time.time() - t0:.0f} s)")
    pooled = {}
    for prot in ("seen", "unseen"):
        for r in ("all_gbt", "stac_single", "actprobe", "all_stack", "safe_lstm", "safe_mlp", "lookup"):
            S = rows[r]
            Sv = {f: {i: winmax(S[f][i], E[i], 0.25) for i in folds[f]["test"]} for f in folds if f.startswith(prot)}
            ps = pooled_sums(Sv, folds, prot, E)
            pooled[(r, prot, "raw")] = ps
            V[f"paper/{r}/{prot}"] = dict(zip(("per_suite", "mean4"), pooled_value(ps)))
            Pw, coefs = prior_windows(S, folds, prot, E)
            ps2 = pooled_sums(Pw, folds, prot, E)
            pooled[(r, prot, "prior")] = ps2
            V[f"paper_prior/{r}/{prot}"] = dict(zip(("per_suite", "mean4"), pooled_value(ps2)))
            V[f"prior_coefs/{r}/{prot}"] = {f: [float(x) for x in c] for f, c in coefs.items()}
        log(f"pooled {prot} done ({time.time() - t0:.0f} s)")
    for r in ("actprobe", "stac_single", "all_gbt"):
        V[f"alarms/{r}/unseen"] = alarm_rates(rows[r], folds, "unseen", E)
        V[f"alarms/{r}/seen"] = alarm_rates(rows[r], folds, "seen", E)
    log(f"alarms done ({time.time() - t0:.0f} s)")
    # ---- matched pairs
    inE = in_E(E)
    lock = set(json.loads((RUN / "cache/e3/protocol/lock.json").read_text())["locked_uids"])
    rep = {}
    for r in ("stac_single", "all_gbt", "all_stack"):
        rep[r] = rows[r]
    for b in ("actprobe", "safe_lstm", "safe_mlp"):
        rep[b] = load_npz_scores(EV / "scores" / f"{b}_ens_replicates.npz")
    for r, S in rep.items():
        for view in ("all", "locked", "other"):
            V[f"matched/{r}/{view}"] = matched(S, folds, E, inE, r in probe, locked=lock, view=view)
    log(f"matched done ({time.time() - t0:.0f} s)")
    # ---- frontier point estimates (draw 0), project rule library
    rec = {i: dict(task_id=e["task"], label=e["label"], length=e["L"]) for i, e in E.items() if e["campaign"] == 1}
    fr = {}
    for prot in ("seen", "unseen"):
        for r in ("all_gbt", "actprobe", "stac_single", "safe_lstm", None):
            name = r or "gate_timer"
            fr[(name, prot)] = frontier_level(rows[r] if r else None, folds, prot, E, rec)
            C = np.mean([fr[(name, prot)][s] for s in SUITES], 0)
            V[f"frontier_level/{name}/{prot}"] = dict(mean4=float(C.mean()),
                                                     per_suite={s: float(fr[(name, prot)][s].mean()) for s in SUITES})
        for a, b in (("all_gbt", "actprobe"), ("all_gbt", "stac_single"), ("all_gbt", "safe_lstm"),
                     ("actprobe", "stac_single")):
            D = np.mean([fr[(a, prot)][s] - fr[(b, prot)][s] for s in SUITES], 0)
            grid = np.round(np.arange(3.0, 12.0001, 0.1), 4)
            V[f"frontier_diff/{a}-{b}/{prot}"] = dict(primary=float(D.mean()),
                                                      at5=float(D[int(np.argmin(np.abs(grid - 5)))]),
                                                      at10=float(D[int(np.argmin(np.abs(grid - 10)))]))
        log(f"frontier {prot} done ({time.time() - t0:.0f} s)")
    # ---- own bootstrap, three (four) differences, MC error from 20 independent bootstraps of 2,000 draws
    BOOT = {}
    diffs = {
        "run25 all_gbt - actprobe(ens) seen": ("st", ("all_gbt", "seen"), ("actprobe", "seen")),
        "run25 all_gbt - stac_single seen": ("st", ("all_gbt", "seen"), ("stac_single", "seen")),
        "run25 all_gbt - safe_lstm(ens) seen": ("st", ("all_gbt", "seen"), ("safe_lstm", "seen")),
        "paper all_gbt prior - actprobe(ens) raw seen": ("po", ("all_gbt", "seen", "prior"), ("actprobe", "seen", "raw")),
    }
    for nm, (kind, A, Bk) in diffs.items():
        for coupled in (False, True):
            ends = []
            for rep_i in range(20):
                rng = np.random.default_rng(7000 + rep_i + (100 if coupled else 0))
                if kind == "st":
                    d = boot_same_task_diff(sums[A], sums[Bk], 2000, rng, coupled)
                else:
                    d = boot_pooled_diff(pooled[A], pooled[Bk], 2000, rng, coupled)
                ends.append(pct(d))
            ends = np.array(ends)
            BOOT[f"{nm} | {'coupled across suites' if coupled else 'independent per suite'}"] = dict(
                lo_mean=float(ends[:, 0].mean()), lo_sd=float(ends[:, 0].std(ddof=1)),
                hi_mean=float(ends[:, 1].mean()), hi_sd=float(ends[:, 1].std(ddof=1)), first=ends[0].tolist())
    # does e3_eval's bootstrap use identical task draws in every suite? (diagnostic on its own weight function)
    sys.path.insert(0, str(RUN / "scripts"))
    import rep_common as RC  # noqa
    sig = {}
    for s in SUITES:
        sc = sorted({E[i]["scene"] for f in folds if f.startswith("seen") for i in folds[f]["test"] if E[i]["suite"] == s},
                    key=lambda g: (g.rsplit("|init", 1)[0], int(g.rsplit("|init", 1)[1])))
        tasks = sorted({g.rsplit("|init", 1)[0] for g in sc})
        gt = np.array([tasks.index(g.rsplit("|init", 1)[0]) for g in sc])
        W = RC.boot_weights(gt, 2000, 20261118)["task"]
        first = [int(np.flatnonzero(gt == t)[0]) for t in range(len(tasks))]
        sig[s] = W[:, first]
    same = all(np.array_equal(sig[SUITES[0]], sig[s]) for s in SUITES[1:])
    BOOT["diagnostic: e3_eval task draws identical across the four suites (seen, view all)"] = bool(same)
    (OUTD / "l2_values.json").write_text(json.dumps(V, indent=1, default=float))
    (OUTD / "l2_boot.json").write_text(json.dumps(BOOT, indent=1))
    (OUTD / "l2_log.txt").write_text("\n".join(LOG) + "\n")
    log(f"done ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
