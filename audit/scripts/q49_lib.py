"""[exp-Q49] Library for the Q49 re-analysis (per-task standardisation of detector scores from k successes).

Works ONLY from the saved per-call scores of the evaluation of token 928f258 (results/method_own/eval/scores/) and the
episode metadata (label, length, task, scene; read from the meta_json member of the feature-store files, the same
fields the evaluation's eps_all carried). Nothing is fitted or scored. The DR-M5 frontier, the false-alarm rates,
the pooled metric and the same-task metric are computed with the evaluation's own functions (imported from
scripts/e3_eval.py, which has a __main__ guard, and src/method_own/*), restricted to view 'all' and task draws.

Column structure of the frontier bootstrap (one column = (fold, role, scene)) and the bootstrap draws are taken from
the FULL episode sets, exactly as in the evaluation; removed calibration episodes simply no longer contribute to
their column. So the task draws are identical to the evaluation's in every configuration.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_eval as EV  # noqa: E402  (guarded by __main__; import runs nothing)
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import decision as DC  # noqa: E402

SUITES = EV.SUITES
SCORES = RUN / "results/method_own/eval/scores"
ROWS = {"all_gbt": "all_gbt.npz", "actprobe": "actprobe_ens.npz", "stac_single": "stac_single.npz",
        "safe_lstm": "safe_lstm_ens.npz"}
META_CACHE = RUN / "scratch/q49/meta_c1.json"


def load_meta():
    """{uid: dict(task, suite, label, n_calls, length, limit_calls, init, scene, campaign)} for campaign-1 episodes."""
    if META_CACHE.exists():
        return json.loads(META_CACHE.read_text())
    idx = json.loads((RUN / "cache/e3/features/index.json").read_text())["episodes"]
    out = {}
    for r in idx:
        if r["campaign"] != 1:
            continue
        p = RUN / "cache/e3/features" / f"c{r['campaign']}" / f"{r['stem']}.npz"
        with np.load(p, allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
        assert m["uid"] == r["uid"] and m["gpu"] == "1"
        out[r["uid"]] = dict(task=m["task"], suite=m["suite"], label=int(m["label"]), n_calls=int(m["n_calls"]),
                             length=int(m["n_calls"]), limit_calls=int(m["limit_calls"]), init=int(m["init"]),
                             scene=f"{m['task']}|init{m['init']}", campaign=1)
    META_CACHE.parent.mkdir(parents=True, exist_ok=True)
    META_CACHE.write_text(json.dumps(out))
    return out


def load_folds():
    ref = RUN / "results/own/audit/folds/all40"
    folds = {}
    for prot in ("seen", "unseen"):
        for k in range(5):
            f = f"{prot}_{k}"
            j = json.loads((ref / f"{f}.json").read_text())
            folds[f] = {p: sorted(j[p]) for p in ("train", "val", "test")}
    return folds


def load_rows():
    return {r: EV.load_scores(SCORES / fn) for r, fn in ROWS.items()}


# --------------------------------------------------------------------------------------------- calibration draws
def success_counts(folds, eps):
    """{(fold, role, task): sorted list of success uids} for role in (val, test)."""
    out = {}
    for f, fx in folds.items():
        for role in ("val", "test"):
            for i in fx[role]:
                e = eps[i]
                key = (f, role, e["task"])
                out.setdefault(key, [])
                if e["label"] == 0:
                    out[key].append(i)
    return {k: sorted(v) for k, v in out.items()}


def draw_calibration(succ, k, seed, keep=5):
    """{(fold, role, task): calibration uids}; k successes drawn without replacement; a cell with fewer than k + keep
    successes uses all but `keep` of them (none if it has <= keep). Same draw for every detector."""
    rng = np.random.default_rng(seed)
    cal, short = {}, []
    for key in sorted(succ):
        s = succ[key]
        m = k if len(s) >= k + keep else max(len(s) - keep, 0)
        if m < k:
            short.append(dict(fold=key[0], role=key[1], task=key[2], n_succ=len(s), n_cal=m))
        cal[key] = sorted(rng.choice(s, size=m, replace=False).tolist()) if m > 0 else []
    return cal, short


def reduced_folds(folds, cal):
    rem = {}
    for (f, role, _), ids in cal.items():
        rem.setdefault((f, role), set()).update(ids)
    out = {}
    for f, fx in folds.items():
        out[f] = dict(train=list(fx["train"]),
                      val=[i for i in fx["val"] if i not in rem.get((f, "val"), set())],
                      test=[i for i in fx["test"] if i not in rem.get((f, "test"), set())])
    return out


def global_sd(S, folds):
    v = np.concatenate([S[f][i] for f, fx in folds.items() for role in ("val", "test") for i in fx[role]])
    return float(np.std(v))


def standardise(S, folds, eps, cal, gsd):
    """Per (fold, role, task): s -> (s - mean) / max(sd, 1e-6 * gsd), mean / sd over all calls of the calibration
    episodes. Cells without calibration episodes (none here if counts allow; asserted by the caller) are left raw."""
    out = {}
    stats = {}
    for f, fx in folds.items():
        d = {}
        for role in ("val", "test"):
            by_task = {}
            for i in fx[role]:
                by_task.setdefault(eps[i]["task"], []).append(i)
            for t, ids in by_task.items():
                c = cal.get((f, role, t), [])
                if not c:
                    for i in ids:
                        d[i] = S[f][i]
                    stats[(f, role, t)] = None
                    continue
                x = np.concatenate([S[f][i] for i in c])
                mu, sd = float(x.mean()), float(x.std())
                sd = max(sd, 1e-6 * gsd)
                stats[(f, role, t)] = (mu, sd)
                for i in ids:
                    d[i] = (S[f][i] - mu) / sd
        out[f] = d
    return out, stats


# --------------------------------------------------------------------------------------------- frontier (view all)
def candidates_cols_n(S, rule, units, colix, rec, n):
    """COPY of e3_eval.candidates_cols with the number of columns n passed in (the original infers n from the largest
    used column index, which is wrong once removed episodes leave the last column empty). Otherwise identical."""
    det, wg, wt, wd = DC.rule_spec(rule)
    INF = math.inf
    lab = {k: np.array([rec[i]["label"] for i in ids]) for k, ids in
           ((("%s|%s" % (u["name"], sp)), u[g]) for u in units for sp, g in (("val_loo", "val"), ("test", "test")))}
    Ls = {k: np.array([rec[i]["length"] for i in ids], float) for k, ids in
          ((("%s|%s" % (u["name"], sp)), u[g]) for u in units for sp, g in (("val_loo", "val"), ("test", "test")))}
    VS, VL, TS, TL, keys, specs = [], [], [], [], [], []
    for spec, fa in EV.A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        arr = {"val_loo": (np.zeros(n), np.zeros(n)), "test": (np.zeros(n), np.zeros(n))}
        for u in units:
            for split in ("val_loo", "test"):
                key = f"{u['name']}|{split}"
                cols = colix[key]
                if not len(cols):
                    continue
                a = S.aborts(spec, u["name"], split)
                y, L = lab[key], Ls[key]
                fail = y == 1
                s_arr, l_arr = arr[split]
                np.add.at(s_arr, cols[fail], (L - np.minimum(a, L))[fail])
                np.add.at(l_arr, cols[~fail], (a <= L)[~fail].astype(float))
        VS.append(arr["val_loo"][0])
        VL.append(arr["val_loo"][1])
        TS.append(arr["test"][0])
        TL.append(arr["test"][1])
        keys.append((fa if fa is not None else 0.0, spec["c"] if spec["c"] != INF else 9.0,
                     (spec["da"] is not None) + (spec["ta"] is not None), 0.0))
        specs.append((spec, None))
    return dict(VS=np.array(VS), VL=np.array(VL), TS=np.array(TS), TL=np.array(TL), keys=keys, specs=specs)


def frontier_suite(prot, s, si, rows_scores, folds_full, folds_red, eps, boot=True):
    """Per-suite DR-M5 curves (task draws, view 'all') of every row and gate + timer, as EV.frontier_cell does it,
    with the column structure / draws from the full sets and the episode lists from the reduced sets.
    Returns {row: C (n_draws + 1 or 1, |GRID|)}, coverage."""
    rec = {i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"])) for i, e in eps.items()}
    fl = [f for f in folds_full if f.startswith(prot)]
    full_units = [dict(name=f, **{p: [i for i in folds_full[f][p] if eps[i]["suite"] == s] for p in ("train", "val", "test")})
                  for f in fl]
    units = [dict(name=f, **{p: [i for i in folds_red[f][p] if eps[i]["suite"] == s] for p in ("train", "val", "test")})
             for f in fl]
    cols = {}
    for u in full_units:
        for sp, g in (("val_loo", "val"), ("test", "test")):
            for i in u[g]:
                cols.setdefault((u["name"], g, eps[i]["scene"]), len(cols))
    colix = {}
    for u in units:
        for sp, g in (("val_loo", "val"), ("test", "test")):
            colix[f"{u['name']}|{sp}"] = np.array([cols[(u["name"], g, eps[i]["scene"])] for i in u[g]], dtype=int)
    n = len(cols)
    ckeys = sorted(cols, key=cols.get)
    if boot:
        scene_task = {g: EV.task_of_scene(g) for (_, _, g) in ckeys}
        bt = MO.Boot(scene_task, seed=MO.BOOT_SEED + 7 + si + (0 if prot == "seen" else 50))
        six = np.array([bt.six[g] for (_, _, g) in ckeys])
        is_test = np.array([k[1] == "test" for k in ckeys])
        col_task = [EV.task_of_scene(g) for (_, _, g) in ckeys]
        tA = {t for t, it in zip(col_task, is_test) if it}
        assert set(col_task) == tA, "view 'all' has validation-only tasks: stratified draws would be needed"
        W = np.vstack([np.ones((1, n)), bt.Wt[:, six]])
    else:
        W = np.ones((1, n))
    out = {}
    for row, S in list(rows_scores.items()) + [("gate_timer", None)]:
        dets = {} if S is None else {"X": {u["name"]: {"val": [S[u["name"]][i] for i in u["val"]],
                                                       "test": [S[u["name"]][i] for i in u["test"]]} for u in units}}
        St = DC._setting("e3eval", prot, units, rec, dets)
        tab = candidates_cols_n(St, "gate+X_global OR timer" if S is not None else "gate+timer", units, colix, rec, n)
        tot = EV.totals_cols(units, colix, rec, n)
        C, cov, L0, S0 = FR.rule_curves([(tab, tot)], W)
        out[row] = (C, float(cov[0]), L0.tolist(), S0.tolist())
    return out


PAIRS = [("all_gbt", "actprobe"), ("stac_single", "actprobe"), ("all_gbt", "stac_single"), ("all_gbt", "safe_lstm")]


def frontier_summary(per_suite):
    """per_suite: {suite: {row: (C, cov, ...)}} -> levels and differences of the four-suite mean (FR.summary)."""
    rows = list(next(iter(per_suite.values())).keys())
    M = {r: np.mean([per_suite[s][r][0] for s in SUITES], 0) for r in rows}
    out = dict(level={r: float(M[r][0].mean()) for r in rows},
               level_suite={r: {s: float(per_suite[s][r][0][0].mean()) for s in SUITES} for r in rows},
               coverage={r: {s: per_suite[s][r][1] for s in SUITES} for r in rows}, diff={})
    for a, b in PAIRS:
        sm = FR.summary(M[a], M[b])
        out["diff"][f"{a}-{b}"] = {k: (sm[k] if M[a].shape[0] > 1 or not k.endswith("_ci") else None)
                                   for k in ("primary", "primary_ci", "at5", "at5_ci", "at10", "at10_ci")}
    return out


# --------------------------------------------------------------------------------------------- panel metrics
def panel_metrics(rows_scores, folds_red, eps, prot):
    """Per suite and mean4: false alarms at alpha .15 (MO.alarms as EV.panel: tau from the fold's whole val, alarms on
    the suite's test ids), pooled paper metric q .25 (raw windows), same-task AUROC q .25 (snapped for probes, and
    exact). Points only."""
    fl = [f for f in folds_red if f.startswith(prot)]
    res = {}
    for row, S in rows_scores.items():
        probe = EV.is_probe(row)
        Wsn, Wraw = {}, {}
        for f in fl:
            ids = folds_red[f]["test"]
            e_ = [eps[i] for i in ids]
            v = MO.window([S[f][i] for i in ids], MO.cut(e_, 0.25)[0])
            Wraw[f] = dict(zip(ids, v))
            Wsn[f] = dict(zip(ids, EV.snap(v) if probe else v))
        cell = {}
        for s in SUITES:
            units = [(f, [i for i in folds_red[f]["test"] if eps[i]["suite"] == s]) for f in fl]
            units = [(f, ids) for f, ids in units if ids]
            c = {}
            un = [(np.array([Wsn[f][i] for i in ids]), [eps[i] for i in ids]) for f, ids in units]
            c["run25"] = MO.stat(EV.same_task_blocks(un, 0.25), "all")["value"]
            ue = [(np.array([Wraw[f][i] for i in ids]), [eps[i] for i in ids]) for f, ids in units]
            c["run25_exact"] = MO.stat(EV.same_task_blocks(ue, 0.25), "all")["value"]
            c["paper"] = EV.pooled_stat(ue, None)["value"]
            hp = []
            for f, ids in units:
                val = folds_red[f]["val"]
                hp.append((([S[f][i] for i in val], [eps[i] for i in val]), ([S[f][i] for i in ids], [eps[i] for i in ids])))
            a = MO.alarms(hp)
            c.update(fpr=a["fpr"], tpr=a["tpr"], far_sd=a["far_sd"], far_max=a["far_max"])
            cell[s] = c
        cell["mean4"] = {k: float(np.mean([cell[s][k] for s in SUITES])) for k in cell[SUITES[0]]}
        res[row] = cell
    return res
