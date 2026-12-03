"""Experiment H: operational value of the three levels (task gate / pre-execution / run-level monitor).

Pure function of saved scores. Layout expected under --root (same as results/audit_CV, results/runlevel,
results/own/audit):
  folds/<setting>/folds_meta.json   ("episodes": {id: {task, label, length}})
  folds/<setting>/<fold>.json       ({"train": [...], "val": [...], "test": [...]})
  runs/<setting>/<fold>/<det>/seed<S>/{scores.npz, episodes.json, val_scores.npz, val_episodes.json}   (probes)
  baselines/<setting>/<fold>/<det>/{same files}                                                     (no seed)
A detector is a probe if runs/<setting>/<fold>/<det>/ exists, else it is read from baselines/. `--dets` entries may
be `name=dirname` (e.g. `stac=stac_single` for results/own/audit).

Abort time a_i (calls spent): 0 = not started; t = aborted after t calls (first call whose running max reaches tau,
the call itself counted); inf = ran to its end. Aborted = a_i <= L_i.
  successes lost      = #{y=0, aborted} / #{y=0}
  failure time saved  = sum_{y=1} (L_i - min(a_i, L_i)) / sum_{y=1} L_i
  failures caught     = #{y=1, a_i < L_i} / #{y=1}
  total time saved    = sum_i (L_i - min(a_i, L_i)) / sum_i L_i
Numerators and denominators are summed over the folds before ratios are taken.

Rules (thresholds never use the test fold):
  timer               per task tau_g = (1-alpha) quantile (numpy method 'higher', i.e. an observed length) of the
                      lengths of that task's train+val successes (pooled over tasks if the task has < 5); abort at
                      call tau_g + 1 if L_i > tau_g.
  task_gate           do not start tasks with train-split failure rate >= c; c over the union (over folds) of the
                      distinct train rates, plus c = inf (gate nothing). c = min rate gates all tasks.
  <det>_global        tau = fcp_tau(whole-episode max of the fold's val successes, alpha), all tasks.
  <det>_pertask       tau_g from the task's val successes; global tau if the task has < 5 val successes.
  gate+<det>_pertask, gate+timer   gate (c), then the rule on the remaining tasks; grid c x alpha.
  <det>_pertask OR timer           earlier of the two alarms, each at alpha / 2.
Operating points at budget B: parameters chosen on the VAL split (val successes lost <= B, max val failure time
saved; ties: lower val loss, then smaller alpha, then fewer gated tasks), reported on TEST. The val quantities of
calibrated rules are LEAVE-ONE-OUT for the calibration successes (a val success is judged against the threshold
computed without it; in-sample evaluation with ">=" makes every calibration maximum alarm on itself, see summary);
the in-sample ("val_in") selection is reported as a sensitivity. Task-gate val numbers: val episodes, train rates.

Usage (seen protocol, released settings):
  OMP_NUM_THREADS=1 python -B scripts/opv_analysis.py --root results/audit_CV --out results/opvalue \
      --dets full feat_only stac_cumsum --gate-dets stac_cumsum feat_only --or-dets stac_cumsum feat_only
  then python -B scripts/opv_plot.py --out results/opvalue
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "third_party/actprobe"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_shared.metrics import fcp_tau  # noqa: E402  (the repo's split-conformal threshold)

ALPHAS = [0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30]
BUDGETS = [0.05, 0.10]
MIN_N = 5
SETTINGS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
INF = math.inf
SPLITS = ["test", "val_loo", "val_in"]


# ----------------------------------------------------------------------------------------------------- loading
def parse_dets(items):
    out = []
    for it in items:
        name, _, d = it.partition("=")
        out.append((name, d or name))
    return out


def _load(d, prefix):
    eps = json.loads((d / f"{prefix}episodes.json").read_text())
    z = np.load(d / f"{prefix}scores.npz")
    sc = {}
    for j, e in enumerate(eps):
        s = np.asarray(z[f"episode_{j}"], dtype=np.float64)
        assert len(s) == e["length"], (d, j)
        sc[e["audit_id"]] = np.maximum.accumulate(s)
    return sc, eps


def load_setting(root, setting, folds, dets):
    meta = json.loads((root / "folds" / setting / "folds_meta.json").read_text())["episodes"]
    F = {}
    for f in folds:
        fx = json.loads((root / "folds" / setting / f"{f}.json").read_text())
        sp = {}
        for g in ["train", "val", "test"]:
            ids = list(fx[g])
            sp[g] = dict(ids=ids, task=np.array([meta[i]["task"] for i in ids]),
                         y=np.array([int(meta[i]["label"]) for i in ids]),
                         L=np.array([int(meta[i]["length"]) for i in ids], dtype=float))
        assert not (set(sp["train"]["ids"]) & set(sp["test"]["ids"])) and not (set(sp["val"]["ids"]) & set(sp["test"]["ids"]))
        F[f] = dict(split=sp, scores={})
    kinds = {}
    for name, dname in dets:
        pdir = root / "runs" / setting / folds[0] / dname
        if pdir.is_dir():
            seeds = None
            for f in folds:
                s = {p.name for p in (root / "runs" / setting / f / dname).glob("seed*") if (p / "scores.npz").exists()}
                seeds = s if seeds is None else seeds & s
            seeds = sorted(seeds, key=lambda x: int(x[4:]))
            kinds[name] = ("probe", seeds)
            dirs = {(f, sd): root / "runs" / setting / f / dname / sd for f in folds for sd in seeds}
        else:
            kinds[name] = ("det", ["det"])
            dirs = {(f, "det"): root / "baselines" / setting / f / dname for f in folds}
        for (f, sd), d in dirs.items():
            if not (d / "scores.npz").exists():
                raise FileNotFoundError(d)
            out = {}
            for g, prefix in [("test", ""), ("val", "val_")]:
                sc, eps = _load(d, prefix)
                ids = F[f]["split"][g]["ids"]
                assert set(sc) == set(ids), (d, g, "episode ids differ from the fold definition")
                for e in eps:
                    m = meta[e["audit_id"]]
                    assert int(e["label"]) == int(m["label"]) and int(e["length"]) == int(m["length"]), (d, e)
                out[g] = [sc[i] for i in ids]
            F[f]["scores"][(name, sd)] = out
    return F, kinds


# ------------------------------------------------------------------------------------------------- thresholds
def calib_taus(cal_val, cal_task, tgt_task, tgt_self, alpha, pertask, qfun, valid=False):
    """Threshold per target. cal_* = calibration successes; tgt_self = index of the target in the calibration set
    (leave it out) or -1. pertask: the task's own calibration set if it has >= MIN_N members (counted on the FULL
    set), else the pooled set. Returns (taus, fallback flag per target)."""
    n_task = Counter(cal_task.tolist())
    taus = np.empty(len(tgt_task))
    fb = np.zeros(len(tgt_task), bool)
    cache = {}
    for i, (g, s) in enumerate(zip(tgt_task, tgt_self)):
        ng = n_task.get(g, 0)
        use_task = pertask and ng >= MIN_N and (not valid or math.ceil((ng + 1) * (1 - alpha)) <= ng)
        fb[i] = pertask and not use_task
        key = (g if use_task else None, s)
        if key not in cache:
            m = (cal_task == g) if use_task else np.ones(len(cal_val), bool)
            if s >= 0:
                m = m.copy()
                m[s] = False
            cache[key] = qfun(cal_val[m], alpha)
        taus[i] = cache[key]
    return taus, fb


def q_higher(x, alpha):
    return float(np.quantile(x, 1 - alpha, method="higher")) if len(x) else INF


def det_abort(runmax, taus):
    a = np.full(len(runmax), INF)
    for i, (rm, t) in enumerate(zip(runmax, taus)):
        k = int(np.searchsorted(rm, t, side="left"))
        if k < len(rm):
            a[i] = k + 1
    return a


def timer_abort(L, Q):
    return np.where(L > Q, np.floor(Q) + 1, INF)


def self_index(tgt_ids, cal_ids):
    pos = {i: k for k, i in enumerate(cal_ids)}
    return np.array([pos.get(i, -1) for i in tgt_ids])


# ----------------------------------------------------------------------------------------------- base aborts
def targets(sp, split):
    """(episode dict, whether calibration successes are left out) for split in test / val_loo / val_in."""
    return (sp["test"], False) if split == "test" else (sp["val"], split == "val_loo")


def timer_aborts(sp, alpha):
    cal_ids = sp["train"]["ids"] + sp["val"]["ids"]
    cal_y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
    cal_L = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[cal_y == 0]
    cal_t = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[cal_y == 0]
    cal_ids = [i for i, y in zip(cal_ids, cal_y) if y == 0]
    out = {}
    for split in SPLITS:
        tg, loo = targets(sp, split)
        selfi = self_index(tg["ids"], cal_ids) if loo else np.full(len(tg["ids"]), -1)
        Q, fb = calib_taus(cal_L, cal_t, tg["task"], selfi, alpha, True, q_higher)
        out[split] = (timer_abort(tg["L"], Q), fb, Q)
    return out


def det_aborts(Fd, name, seed, alpha, pertask, valid=False):
    sp = Fd["split"]
    sc = Fd["scores"][(name, seed)]
    vy = sp["val"]["y"]
    cal_val = np.array([rm[-1] for rm, y in zip(sc["val"], vy) if y == 0])
    cal_task = sp["val"]["task"][vy == 0]
    cal_ids = [i for i, y in zip(sp["val"]["ids"], vy) if y == 0]
    out = {}
    for split in SPLITS:
        tg, loo = targets(sp, split)
        rms = sc["test"] if split == "test" else sc["val"]
        selfi = self_index(tg["ids"], cal_ids) if loo else np.full(len(tg["ids"]), -1)
        taus, fb = calib_taus(cal_val, cal_task, tg["task"], selfi, alpha, pertask, fcp_tau, valid)
        out[split] = (det_abort(rms, taus), fb, taus)
    return out


def train_rates(sp):
    r = {}
    for g in np.unique(sp["train"]["task"]):
        r[g] = float(sp["train"]["y"][sp["train"]["task"] == g].mean())
    return r


def gate_mask(tasks, rates, c):
    return np.array([rates.get(g, -1.0) >= c for g in tasks])   # tasks absent from train are never gated


# ---------------------------------------------------------------------------------------------------- metrics
def counts(a, y, L):
    spent = np.minimum(a, L)
    ab = a <= L
    s, f = y == 0, y == 1
    return dict(n_succ=int(s.sum()), n_succ_lost=int((ab & s).sum()), n_fail=int(f.sum()),
                n_fail_caught=int((f & (a < L)).sum()), fail_time_total=float(L[f].sum()),
                fail_time_saved=float((L - spent)[f].sum()), time_total=float(L.sum()),
                time_saved=float((L - spent).sum()))


def add(c1, c2):
    return {k: c1.get(k, 0) + v for k, v in c2.items()} if c1 else dict(c2)


def ratios(c):
    d = lambda a, b: a / b if b else float("nan")  # noqa: E731
    return dict(succ_lost=d(c["n_succ_lost"], c["n_succ"]), fail_saved=d(c["fail_time_saved"], c["fail_time_total"]),
                fail_caught=d(c["n_fail_caught"], c["n_fail"]), total_saved=d(c["time_saved"], c["time_total"]))


# ------------------------------------------------------------------------------------------------- per setting
def run_setting(args):
    root, setting, folds, dets, gate_dets, or_dets = args
    F, kinds = load_setting(root, setting, folds, dets)
    rows = []          # frontier rows
    fallback = []      # per fold x rule-type x alpha (x seed) fallback stats
    sanity = {}
    rates = {f: train_rates(F[f]["split"]) for f in folds}
    cuts = sorted({v for f in folds for v in rates[f].values()}, reverse=True)
    cuts = [INF] + cuts

    def emit(rule, family, seed, alpha, c, per_split_counts, kmean):
        r = dict(setting=setting, rule=rule, family=family, seed=seed,
                 alpha="" if alpha is None else alpha, c="" if c is None else ("inf" if c == INF else round(c, 6)),
                 k_mean=kmean)
        for split in SPLITS:
            cc = per_split_counts[split]
            for k, v in ratios(cc).items():
                r[f"{split}_{k}"] = v
            for k, v in cc.items():
                r[f"{split}_{k}"] = v
        rows.append(r)

    def evaluate(base_fn, rule, family, seed, alpha, cvals):
        """base_fn(f) -> {split: abort array}; one row per gate cut in cvals (None = no gate)."""
        base = {f: base_fn(f) for f in folds}
        for c in cvals:
            tot = {s: {} for s in SPLITS}
            ks = []
            for f in folds:
                sp = F[f]["split"]
                ks.append(0 if c is None else sum(v >= c for v in rates[f].values()))
                for split in SPLITS:
                    tg, _ = targets(sp, split)
                    a = base[f][split].copy() if base[f] is not None else np.full(len(tg["ids"]), INF)
                    if c is not None:
                        a[gate_mask(tg["task"], rates[f], c)] = 0
                    tot[split] = add(tot[split], counts(a, tg["y"], tg["L"]))
            emit(rule, family, seed, alpha, c, tot, float(np.mean(ks)))

    # references
    for f_name, mk in [("never", lambda tg: np.full(len(tg["ids"]), INF)),
                       ("oracle_start", lambda tg: np.where(tg["y"] == 1, 0.0, INF))]:
        tot = {s: {} for s in SPLITS}
        for f in folds:
            for split in SPLITS:
                tg, _ = targets(F[f]["split"], split)
                tot[split] = add(tot[split], counts(mk(tg), tg["y"], tg["L"]))
        emit(f_name, f_name, "det", None, None, tot, 0.0)

    # R2 task gate
    evaluate(lambda f: None, "task_gate", "task_gate", "det", None, cuts)

    # R1 timer (+ fallback stats, sanity iv)
    timer_cache = {}
    viol = {}
    for alpha in ALPHAS:
        for f in folds:
            timer_cache[(f, alpha)] = timer_aborts(F[f]["split"], alpha)
            sp = F[f]["split"]
            a, fb, Q = timer_cache[(f, alpha)]["test"]
            tr_ok = np.concatenate([sp["train"]["y"], sp["val"]["y"]]) == 0
            tr_L = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[tr_ok]
            tr_t = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[tr_ok]
            mins = {g: tr_L[tr_t == g].min() for g in np.unique(tr_t)}
            te = sp["test"]
            bad = np.array([ai < INF and g in mins and ai <= mins[g] for g, ai in zip(te["task"], a)], bool)
            viol[(f, alpha)] = dict(n_aborted=int((a < INF).sum()), n_violations=int(bad.sum()),
                                    n_violations_nonfallback=int((bad & ~fb).sum()))
            n_task = Counter(tr_t.tolist())
            fallback.append(dict(setting=setting, fold=f, rule="timer", seed="det", alpha=alpha,
                                 n_tasks_test=len(np.unique(te["task"])),
                                 n_tasks_fallback=int(sum(n_task.get(g, 0) < MIN_N for g in np.unique(te["task"]))),
                                 share_test_eps_fallback=float(fb.mean()),
                                 calib_succ_per_task=" ".join(str(n_task.get(g, 0)) for g in sorted(np.unique(te["task"])))))
    sanity["timer_violations"] = {f"{f}|{a}": v for (f, a), v in viol.items()}
    for alpha in ALPHAS:
        evaluate(lambda f, al=alpha: {s: timer_cache[(f, al)][s][0] for s in SPLITS}, "timer", "timer", "det",
                 alpha, [None])
        evaluate(lambda f, al=alpha: {s: timer_cache[(f, al)][s][0] for s in SPLITS}, "gate+timer", "gate+timer",
                 "det", alpha, cuts)

    # R3 / R4 / R5 / R6
    for name, _ in dets:
        kind, seeds = kinds[name]
        for seed in seeds:
            for alpha in ALPHAS:
                g = {f: det_aborts(F[f], name, seed, alpha, False) for f in folds}
                p = {f: det_aborts(F[f], name, seed, alpha, True) for f in folds}
                evaluate(lambda f: {s: g[f][s][0] for s in SPLITS}, f"{name}_global", f"{name}_global", seed, alpha, [None])
                evaluate(lambda f: {s: p[f][s][0] for s in SPLITS}, f"{name}_pertask", f"{name}_pertask", seed, alpha, [None])
                for f in folds:
                    sp = F[f]["split"]
                    vt = sp["val"]["task"][sp["val"]["y"] == 0]
                    n_task = Counter(vt.tolist())
                    tt = np.unique(sp["test"]["task"])
                    fallback.append(dict(setting=setting, fold=f, rule=f"{name}_pertask", seed=seed, alpha=alpha,
                                         n_tasks_test=len(tt),
                                         n_tasks_fallback=int(sum(n_task.get(t, 0) < MIN_N for t in tt)),
                                         share_test_eps_fallback=float(p[f]["test"][1].mean()),
                                         calib_succ_per_task=" ".join(str(n_task.get(t, 0)) for t in sorted(tt))))
                # extra (sensitivity): per-task threshold only where the task's conformal quantile is not capped
                # at the maximum, i.e. ceil((n+1)(1-alpha)) <= n, so the per-task coverage guarantee holds
                pv = {f: det_aborts(F[f], name, seed, alpha, True, valid=True) for f in folds}
                evaluate(lambda f: {s: pv[f][s][0] for s in SPLITS}, f"{name}_pertaskV", f"{name}_pertaskV", seed,
                         alpha, [None])
                for f in folds:
                    fallback.append(dict(setting=setting, fold=f, rule=f"{name}_pertaskV", seed=seed, alpha=alpha,
                                         n_tasks_test=len(np.unique(F[f]["split"]["test"]["task"])),
                                         n_tasks_fallback=-1, share_test_eps_fallback=float(pv[f]["test"][1].mean()),
                                         calib_succ_per_task=""))
                if name in gate_dets:
                    evaluate(lambda f: {s: p[f][s][0] for s in SPLITS}, f"gate+{name}_pertask",
                             f"gate+{name}_pertask", seed, alpha, cuts)
            if name in or_dets:
                for alpha in ALPHAS:
                    h = alpha / 2
                    p = {f: det_aborts(F[f], name, seed, h, True) for f in folds}
                    t = {f: timer_aborts(F[f]["split"], h) for f in folds}
                    evaluate(lambda f: {s: np.minimum(p[f][s][0], t[f][s][0]) for s in SPLITS},
                             f"{name}_pertask OR timer", f"{name}_pertask OR timer", seed, alpha, [None])

    # setting counts
    sp0 = F[folds[0]]["split"]
    allep = {k: np.concatenate([sp0[g][k] for g in ["train", "val", "test"]]) for k in ["task", "y", "L"]}
    test_all = {k: np.concatenate([F[f]["split"]["test"][k] for f in folds]) for k in ["task", "y", "L"]}
    cnt = dict(setting=setting, n_episodes=int(len(allep["y"])), n_fail=int(allep["y"].sum()),
               n_tasks=int(len(np.unique(allep["task"]))), mean_len_succ=float(allep["L"][allep["y"] == 0].mean()),
               mean_len_fail=float(allep["L"][allep["y"] == 1].mean()),
               n_test_total=int(len(test_all["y"])), n_test_fail=int(test_all["y"].sum()),
               test_ids_unique=int(len({i for f in folds for i in F[f]["split"]["test"]["ids"]})),
               fail_time_share=float(allep["L"][allep["y"] == 1].sum() / allep["L"].sum()),
               n_gate_cuts=len(cuts), kinds={k: v for k, v in kinds.items()})
    return rows, fallback, sanity, cnt


# ------------------------------------------------------------------------------------------------- selection
def select(rows, B, val_split):
    """One operating point per (setting, rule, seed)."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["setting"], r["rule"], r["seed"])].append(r)
    out = {}
    for key, rs in groups.items():
        feas = [r for r in rs if r[f"{val_split}_succ_lost"] <= B + 1e-12]
        if not feas:
            out[key] = None
            continue

        def k(r):
            alpha = r["alpha"] if r["alpha"] != "" else 0.0
            cc = INF if r["c"] in ("", "inf") else float(r["c"])
            return (-r[f"{val_split}_fail_saved"], r[f"{val_split}_succ_lost"], alpha, -cc)
        out[key] = min(feas, key=k)
    return out


def envelope_area(pts, xmax=0.2):
    """Mean over loss levels x in [0, xmax] of the best failure time saved with loss <= x (step envelope)."""
    pts = sorted(pts)
    if not pts:
        return float("nan")
    grid = np.linspace(0, xmax, 401)
    best = np.array([max([s for l, s in pts if l <= x + 1e-12], default=0.0) for x in grid])
    return float(np.trapezoid(best, grid) / xmax)


def best_at(pts, x):
    return max([s for l, s in pts if l <= x + 1e-12], default=0.0)


# -------------------------------------------------------------------------------------------------- reporting
RULE_ORDER = None


def fmt(vals, pct=True, nd=1):
    vals = [v for v in vals if v is not None and not math.isnan(v)]
    if not vals:
        return "n/a"
    s = 100 if pct else 1
    if len(vals) == 1:
        return f"{s*vals[0]:.{nd}f}"
    return f"{s*np.mean(vals):.{nd}f} ± {s*np.std(vals, ddof=1):.{nd}f}"


def param_str(r):
    if r is None:
        return "none feasible"
    p = []
    if r["alpha"] != "":
        p.append(f"a={r['alpha']}")
    if r["c"] not in ("",):
        p.append(f"c={r['c']}" + (f" (k={r['k_mean']:.1f})" if r["c"] != "inf" else " (k=0)"))
    return ", ".join(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/audit_CV")
    ap.add_argument("--out", default="results/opvalue")
    ap.add_argument("--settings", nargs="+", default=SETTINGS)
    ap.add_argument("--fold-prefix", default="seen")
    ap.add_argument("--dets", nargs="+", default=["full", "feat_only", "stac_cumsum"])
    ap.add_argument("--gate-dets", nargs="+", default=["stac_cumsum", "feat_only"])
    ap.add_argument("--or-dets", nargs="+", default=["stac_cumsum", "feat_only"])
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--check", default="pi0_libero:stac_cumsum:0.15", help="setting:det:alpha for sanity (iii), or ''")
    a = ap.parse_args()
    root = (RUN / a.root) if not Path(a.root).is_absolute() else Path(a.root)
    out = (RUN / a.out) if not Path(a.out).is_absolute() else Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dets = parse_dets(a.dets)
    jobs = []
    for s in a.settings:
        folds = sorted(p.stem for p in (root / "folds" / s).glob(f"{a.fold_prefix}_*.json"))
        folds = sorted(folds, key=lambda x: int(x.split("_")[-1]))
        jobs.append((root, s, folds, dets, set(a.gate_dets), set(a.or_dets)))
    with Pool(max(1, min(a.procs, 2))) as pool:
        res = pool.map(run_setting, jobs)
    rows = [r for x in res for r in x[0]]
    fb_rows = [r for x in res for r in x[1]]
    sanity = {j[1]: x[2] for j, x in zip(jobs, res)}
    cnts = {j[1]: x[3] for j, x in zip(jobs, res)}
    folds_used = {j[1]: j[2] for j in jobs}

    with (out / "frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with (out / "fallback.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fb_rows[0]))
        w.writeheader()
        w.writerows(fb_rows)

    sel = {(B, vs): select([r for r in rows if r["rule"] not in ("never", "oracle_start")], B, vs)
           for B in BUDGETS for vs in ["val_loo", "val_in"]}
    sel_rows = []
    for (B, vs), d in sel.items():
        for (s, rule, seed), r in d.items():
            row = dict(setting=s, rule=rule, seed=seed, budget=B, val_split=vs, params=param_str(r),
                       feasible=r is not None)
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                row[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                row[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            row["test_n_succ_lost"] = r["test_n_succ_lost"] if r else 0
            row["test_n_succ"] = r["test_n_succ"] if r else ""
            sel_rows.append(row)
    with (out / "selected.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sel_rows[0]))
        w.writeheader()
        w.writerows(sel_rows)

    # sanity (iii)
    chk = None
    if a.check:
        from opv_check import independent_cell
        cs, cd, ca = a.check.split(":")
        if cs in folds_used:
            ind = independent_cell(root, cs, cd, float(ca), folds=tuple(folds_used[cs]))
            mine = [r for r in rows if r["setting"] == cs and r["rule"] == f"{cd}_global" and r["alpha"] == float(ca)]
            chk = dict(cell=a.check, independent=ind,
                       analysis=dict(succ_lost=mine[0]["test_succ_lost"], fail_saved=mine[0]["test_fail_saved"],
                                     n_succ_lost=mine[0]["test_n_succ_lost"],
                                     fail_time_saved=mine[0]["test_fail_time_saved"]) if mine else None)
            chk["match"] = bool(mine) and ind["n_succ_lost"] == mine[0]["test_n_succ_lost"] and \
                abs(ind["fail_time_saved"] - mine[0]["test_fail_time_saved"]) < 1e-9
    json.dump(dict(sanity=sanity, counts=cnts, check_iii=chk), (out / "sanity.json").open("w"), indent=1, default=str)
    write_summary(out, a, rows, fb_rows, sel, sanity, cnts, chk, dets)
    print(f"rows {len(rows)}, fallback rows {len(fb_rows)}; wrote {out}")


def summary_rules(a, dets):
    names = [n for n, _ in dets]
    r = ["timer", "task_gate"]
    for n in names:
        r += [f"{n}_global", f"{n}_pertask"]
    r += [f"gate+{n}_pertask" for n in a.gate_dets if n in names]
    r += ["gate+timer"]
    r += [f"{n}_pertask OR timer" for n in a.or_dets if n in names]
    r += [f"{n}_pertaskV" for n in names]          # extra sensitivity rows (not in the spec)
    return r


def write_summary(out, a, rows, fb_rows, sel, sanity, cnts, chk, dets):
    rules = summary_rules(a, dets)
    L = ["# Experiment H: operational value of failure detectors (seen protocol)", "",
         f"Root: `{a.root}`; settings: {', '.join(a.settings)}; folds `{a.fold_prefix}_*` (every episode tested once); "
         f"detectors: {', '.join(n + ('' if n == d else '=' + d) for n, d in dets)}. Script: `scripts/opv_analysis.py` "
         "(definitions in its docstring). All ratios are sums over the 5 test folds. Probes: mean ± sd over seeds "
         "(each seed selects its own parameters); training-free rules are deterministic.", "",
         "**Operating points.** Parameters (alpha, gate cut c) are chosen per rule on the VAL split (val successes "
         "lost <= budget B, maximal val failure time saved, summed over folds), then evaluated on TEST. Val numbers of "
         "calibrated rules are leave-one-out for the calibration successes (decision of experiment H: with the "
         "rule's `>=` comparison, in-sample, every calibration maximum alarms on itself, so a per-task threshold "
         "from n val successes loses >= 1/n of them on val by construction; the in-sample selection is given as a "
         "sensitivity below). Timer quantile: numpy `method='higher'` (an observed length), abort at call Q+1. "
         "Gate cuts c: union over folds of the train-split failure rates (+ inf); a gated task's episodes are not "
         "started (a = 0). Successes aborted at their last call count as lost; a failure counts as caught only if "
         "aborted before its last call.", ""]
    # counts
    L += ["## Counts", "", "| setting | episodes | failures | tasks | mean length success | mean length failure | "
          "failure share of robot time | test episodes (sum over folds) | gate cuts |", "|---|---|---|---|---|---|---|---|---|"]
    for s in a.settings:
        c = cnts[s]
        L.append(f"| {s} | {c['n_episodes']} | {c['n_fail']} ({100*c['n_fail']/c['n_episodes']:.1f} %) | {c['n_tasks']} | "
                 f"{c['mean_len_succ']:.1f} | {c['mean_len_fail']:.1f} | {100*c['fail_time_share']:.1f} % | "
                 f"{c['n_test_total']} ({c['test_ids_unique']} unique) | {c['n_gate_cuts']} |")
    L.append("")

    def cell_vals(s, rule, B, vs, key):
        d = sel[(B, vs)]
        vals = [(r[f"test_{key}"] if r else 0.0) for (ss, rr, sd), r in d.items() if ss == s and rr == rule]
        return vals

    def n_infeasible(s, rule, B, vs):
        rs = [r for (ss, rr, sd), r in sel[(B, vs)].items() if ss == s and rr == rule]
        k = sum(r is None for r in rs)
        return "all" if rs and k == len(rs) else k

    def xcell(s, rule, B, vs):
        sv = cell_vals(s, rule, B, vs, "fail_saved")
        lv = cell_vals(s, rule, B, vs, "succ_lost")
        if not sv:
            return "n/a"
        ninf = n_infeasible(s, rule, B, vs)
        if ninf == "all":
            return "never*"
        return f"{fmt(sv)} ({fmt(lv)})" + (f" †{ninf}" if ninf else "")

    def chosen(s, rule, B, vs):
        d = sel[(B, vs)]
        return [param_str(r) for (ss, rr, sd), r in sorted(d.items(), key=lambda kv: str(kv[0][2])) if ss == s and rr == rule]

    for s in a.settings:
        L += [f"## {s}", "",
              "Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time "
              "saved, caught = failures caught, total = total robot time saved.", "",
              "| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for rule in rules:
            if not any(r for (ss, rr, _), r in sel[(0.05, "val_loo")].items() if ss == s and rr == rule):
                if not any(1 for (ss, rr, _) in sel[(0.05, "val_loo")] if ss == s and rr == rule):
                    continue
            cells = []
            for B in BUDGETS:
                ninf = n_infeasible(s, rule, B, "val_loo")
                for key in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                    c = fmt(cell_vals(s, rule, B, "val_loo", key))
                    cells.append("never*" if ninf == "all" else (c + (f" †{ninf}" if ninf else "")))
            p5 = "; ".join(chosen(s, rule, 0.05, "val_loo"))
            p10 = "; ".join(chosen(s, rule, 0.10, "val_loo"))
            L.append(f"| {rule}{' (extra)' if rule.endswith('_pertaskV') else ''} | " + " | ".join(cells) + f" | {p5} / {p10} |")
        L += ["", "`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing "
              "(0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` "
              "(extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not "
              "capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, "
              "`oracle_start` = 0 lost / 100 saved (see sanity checks).", ""]

    # cross-setting table
    L += ["## Cross-setting: test failure time saved (%) at the 10 % budget (realised test successes lost in parentheses)", "",
          "| rule | " + " | ".join(a.settings) + " |", "|---|" + "---|" * len(a.settings)]
    for rule in rules:
        L.append(f"| {rule} | " + " | ".join(xcell(s, rule, 0.10, "val_loo") for s in a.settings) + " |")
    L.append("")
    L += ["### Same, 5 % budget", "", "| rule | " + " | ".join(a.settings) + " |", "|---|" + "---|" * len(a.settings)]
    for rule in rules:
        L.append(f"| {rule} | " + " | ".join(xcell(s, rule, 0.05, "val_loo") for s in a.settings) + " |")
    L.append("")
    L += ["### Sensitivity: in-sample val selection (`>=`, calibration successes included), 10 % budget", "",
          "| rule | " + " | ".join(a.settings) + " |", "|---|" + "---|" * len(a.settings)]
    for rule in rules:
        L.append(f"| {rule} | " + " | ".join(xcell(s, rule, 0.10, "val_in") for s in a.settings) + " |")
    L.append("")

    # frontier quality (test envelope)
    L += ["## Frontier quality on test (test-selected envelope, optimistic; for ranking rule families only)", "",
          "Per rule: seed-mean test points per parameter value; AUC20 = mean over loss levels x in [0, 20 %] of the "
          "best failure time saved with test successes lost <= x; S5 / S10 = best saved with test lost <= 5 / 10 %.", ""]
    L += ["| rule | " + " | ".join(f"{s} AUC20 / S5 / S10" for s in a.settings) + " |", "|---|" + "---|" * len(a.settings)]
    best = {}
    env = {}
    for rule in rules:
        cells = []
        for s in a.settings:
            pts = defaultdict(list)
            for r in rows:
                if r["setting"] == s and r["rule"] == rule:
                    pts[(r["alpha"], r["c"])].append((r["test_succ_lost"], r["test_fail_saved"]))
            P = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in pts.values()]
            if not P:
                cells.append("n/a")
                continue
            auc = envelope_area(P)
            env[(s, rule)] = auc
            cells.append(f"{100*auc:.1f} / {100*best_at(P, .05):.1f} / {100*best_at(P, .10):.1f}")
        L.append(f"| {rule} | " + " | ".join(cells) + " |")
    for s in a.settings:
        cand = sorted(((v, r) for (ss, r), v in env.items() if ss == s), reverse=True)
        best[s] = cand[:3]
    L += ["", "Best three rules by AUC20 per setting: " + "; ".join(
        f"{s}: " + ", ".join(f"{r} ({100*v:.1f})" for v, r in best[s]) for s in a.settings), ""]

    # nominal vs realised
    L += ["## Nominal alpha vs realised successes lost (%): test (val LOO), calibrated rules, mean over seeds", "",
          "The val LOO loss at the smallest alpha is the lowest loss a rule can certify on val; budgets below it are "
          "infeasible (with n calibration successes and the quantile capped at the maximum, LOO loss >= 1/n).", "",
          "| setting | rule | " + " | ".join(f"a={x}" for x in ALPHAS) + " |", "|---|---|" + "---|" * len(ALPHAS)]
    for s in a.settings:
        for rule in [r for r in rules if r.endswith("_global") or r.endswith("_pertask") or r.endswith("_pertaskV")
                     or r == "timer"]:
            cells = []
            for al in ALPHAS:
                rr = [r for r in rows if r["setting"] == s and r["rule"] == rule and r["alpha"] == al]
                cells.append(f"{100*np.mean([r['test_succ_lost'] for r in rr]):.1f} "
                             f"({100*np.mean([r['val_loo_succ_lost'] for r in rr]):.1f})" if rr else "n/a")
            L.append(f"| {s} | {rule} | " + " | ".join(cells) + " |")
    L.append("")

    # val-vs-test at chosen points: flag exceedances
    L += ["## Realised test loss vs budget at the chosen points", ""]
    flags = []
    for B in BUDGETS:
        inf = defaultdict(list)
        for (s, rule, seed), r in sel[(B, "val_loo")].items():
            if r is None:
                inf[s].append(f"{rule}" + ("" if seed == "det" else f"[{seed}]"))
        for s, v in inf.items():
            flags.append(f"- B={B:.0%}, {s}: no feasible parameter on val for " + ", ".join(v))
        for (s, rule, seed), r in sel[(B, "val_loo")].items():
            if r is None:
                continue
            elif r["test_succ_lost"] > 1.5 * B:
                flags.append(f"- {s} / {rule} / seed {seed} / B={B:.0%}: test lost {100*r['test_succ_lost']:.1f} % "
                             f"(val {100*r['val_loo_succ_lost']:.1f} %), params {param_str(r)}")
    L += (["Cases with realised test loss > 1.5 x budget, or no feasible parameter:", ""] + flags) if flags else \
        ["No chosen point has test loss > 1.5 x the budget."]
    L.append("")

    # fallback
    L += ["## Per-task threshold fallback (task has < 5 calibration successes -> global / pooled threshold)", "",
          "Calibration successes: val successes of the task (detectors) or train+val successes (timer), per fold. "
          "Numbers are over the 5 folds (identical for all alphas and seeds).", "",
          "| setting | rule | tasks x folds | fallback tasks x folds | share of test episodes on fallback | calibration successes per task (min / median / max) |",
          "|---|---|---|---|---|---|"]
    seen = set()
    for r in fb_rows:
        if r["rule"].endswith("_pertaskV"):
            continue
        base = "timer" if r["rule"] == "timer" else "det_pertask"
        key = (r["setting"], base)
        if key in seen:
            continue
        seen.add(key)
        rs = [x for x in fb_rows if x["setting"] == r["setting"] and x["rule"] == r["rule"] and x["seed"] == r["seed"]
              and x["alpha"] == r["alpha"]]
        nums = [int(v) for x in rs for v in x["calib_succ_per_task"].split()]
        L.append(f"| {r['setting']} | {'timer' if base == 'timer' else 'detector per-task (all dets, val successes)'} | "
                 f"{sum(x['n_tasks_test'] for x in rs)} | {sum(x['n_tasks_fallback'] for x in rs)} | "
                 f"{100*np.mean([x['share_test_eps_fallback'] for x in rs]):.1f} % | "
                 f"{min(nums)} / {np.median(nums):.0f} / {max(nums)} |")
    L.append("")
    for s in a.settings:
        rs = [x for x in fb_rows if x["setting"] == s and x["rule"].endswith("_pertask") and x["alpha"] == ALPHAS[0]]
        if rs:
            r0 = [x for x in rs if x["rule"] == rs[0]["rule"] and x["seed"] == rs[0]["seed"]]
            L.append(f"- {s}, val successes per task (tasks in sorted order), per fold: " +
                     "; ".join(f"{x['fold']}: {x['calib_succ_per_task']}" for x in r0))
        v = []
        for al in [0.05, 0.10, 0.15, 0.20]:
            xs = [x for x in fb_rows if x["setting"] == s and x["rule"].endswith("_pertaskV") and x["alpha"] == al]
            if xs:
                v.append(f"a={al}: {100*np.mean([x['share_test_eps_fallback'] for x in xs]):.1f} %")
        if v:
            L.append(f"  - extra `_pertaskV`: share of test episodes on the global threshold: " + ", ".join(v))
    L.append("")

    # sanity
    L += ["## Sanity checks", ""]
    for s in a.settings:
        nv = [r for r in rows if r["setting"] == s and r["rule"] == "never"][0]
        orc = [r for r in rows if r["setting"] == s and r["rule"] == "oracle_start"][0]
        gall = [r for r in rows if r["setting"] == s and r["rule"] == "task_gate" and r["c"] != "inf"]
        gmin = min(gall, key=lambda r: float(r["c"]))
        tv = sanity[s]["timer_violations"]
        nviol = sum(v["n_violations"] for v in tv.values())
        nviol_nf = sum(v["n_violations_nonfallback"] for v in tv.values())
        nab = sum(v["n_aborted"] for v in tv.values())
        L.append(f"- {s}: (i) never {100*nv['test_succ_lost']:.1f} / {100*nv['test_fail_saved']:.1f}; oracle_start "
                 f"{100*orc['test_succ_lost']:.1f} / {100*orc['test_fail_saved']:.1f}. (ii) task_gate at c = "
                 f"{gmin['c']} (k = {gmin['k_mean']:.1f} of all tasks): {100*gmin['test_succ_lost']:.1f} / "
                 f"{100*gmin['test_fail_saved']:.1f}. (iv) timer aborts at or before the shortest train+val success of "
                 f"the task: {nviol} of {nab} timer aborts (all alphas, folds; {nviol_nf} on tasks with their own "
                 f"threshold).")
    if chk:
        L.append(f"- (iii) independent recomputation of `{chk['cell']}` (scripts/opv_check.py): independent "
                 f"{100*chk['independent']['succ_lost']:.2f} / {100*chk['independent']['fail_saved']:.2f} "
                 f"({chk['independent']['n_succ_lost']} successes lost, {chk['independent']['fail_time_saved']:.0f} "
                 f"failure calls saved); analysis {100*chk['analysis']['succ_lost']:.2f} / "
                 f"{100*chk['analysis']['fail_saved']:.2f} ({chk['analysis']['n_succ_lost']}, "
                 f"{chk['analysis']['fail_time_saved']:.0f}); match = {chk['match']}.")
    L.append("")
    L += ["## Files", "", "- `frontier.csv`: every operating point (rule, seed, alpha, c, mean number of gated tasks "
          "k_mean) with test / val_loo / val_in counts and ratios.",
          "- `selected.csv`: chosen point per (setting, rule, seed, budget, val selection mode).",
          "- `fallback.csv`: per-fold fallback counts and calibration successes per task.",
          "- `sanity.json`; figures in `fig/` (scripts/opv_plot.py).", ""]
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
