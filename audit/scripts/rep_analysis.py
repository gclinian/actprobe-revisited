"""[exp-A] A1-A6: analysis of exact-replicate rollouts on LIBERO-10 (several noise seeds from the same scene).

  python scripts/rep_analysis.py [--n-boot 2000]      (analysis env; after rep_dataset.py and rep_labels.py)

Inputs: results/rep/episodes.csv + calls.npz (rep_dataset.py), results/own/labels_v3.jsonl (campaign 1),
results/rep/labels_c2.jsonl (campaign 2, rep_labels.py), results/own/twin_pairs.csv, results/opvalue_own/summary.md.
Exact-replicate set E of an initial state (task, init): seeds {0, 2, 3, 4, 5} + seed 1 where exact_twin (see
rep_common.py). n_i = number of FINISHED episodes of E, k_i = failures among them.
Bootstrap (all sections share the same resamples, --n-boot, percentile 95 %): 'init' = initial states resampled with
replacement within their task (task mix fixed, task rates recomputed); 'task' = tasks resampled with replacement with
all their initial states.
Out: results/rep/summary.md, results/rep/A*.csv, results/rep/fig/k_distribution.{png,pdf}.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import optimize, stats  # noqa: E402

DETS = ["stac_single", "tce", "stac_energy", "samp_var", "samp_var_cum"]
QS = [0.05, 0.10, 0.15, 0.25, 0.35, 0.50]
STEP_WINDOWS = [50, 100, 200]          # env steps = K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls
LIMIT_STEPS = 500                      # LIBERO-10 step limit
OFFS_STEPS = list(range(-50, 51, 10))  # event-aligned offsets in env steps (= -5..+5 SmolVLA calls)
POLICY_NAME = {"smolvla": "SmolVLA", "pi0": "pi0"}


def f3(x, d=3):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def pct(x, d=1):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:.{d}f}"


def cis(bt):
    """bt: {'init': arr, 'task': arr} -> '[lo, hi] / [lo, hi]' strings."""
    a = RC.ci(bt["init"])
    b = RC.ci(bt["task"]) if "task" in bt else (np.nan, np.nan)
    return a, b


def fmt_ci(c, scale=1.0, d=3):
    if not np.isfinite(c[0]):
        return "-"
    return f"[{c[0] * scale:.{d}f}, {c[1] * scale:.{d}f}]"


# =====================================================================================================================
def load_smolvla():
    """SmolVLA LIBERO-10 (campaign 1 seeds 0/1 + campaign 2 seeds 2-5): episode table, per-call raw arrays, labels."""
    eps = pd.read_csv(RC.OUT / "episodes.csv")
    eps["uid"] = eps["key"]
    z = np.load(RC.OUT / "calls.npz", allow_pickle=False)
    f = {}
    for i, k in enumerate(z["keys"]):
        lo, hi = int(z["off"][i]), int(z["off"][i + 1])
        f[str(k)] = {n: z[n][lo:hi] for n in ["tce", "samp_var", "stac_energy"]}
    lab = {x["key"]: x for x in RC.load_json_lines(RC.RUN / "results/own/labels_v3.jsonl") if x["bench"] == RC.BENCH}
    lab.update({x["key"]: x for x in RC.load_json_lines(RC.OUT / "labels_c2.jsonl")})
    return eps, f, lab


def load_pi0(group):
    """pi0 LIBERO-10 (results/rep_pi0, rep_pi0_dataset.py / rep_pi0_labels.py). group: 'campaign' (campaign 3),
    'validation' (validation + re-run batch), 'campaign3_sixrow', or 'campaign_plus_extra' / 'all' (every group). Every finished episode of a cell is a replicate (in_E = 1)."""
    out = RC.RUN / "results/rep_pi0"
    eps = pd.read_csv(out / "episodes.csv")
    if group not in ("all", "campaign_plus_extra"):
        eps = eps[eps.group == group].reset_index(drop=True)
    z = np.load(out / "calls.npz", allow_pickle=False)
    f = {}
    keep = set(eps.uid)
    for i, k in enumerate(z["keys"]):
        if str(k) in keep:
            lo, hi = int(z["off"][i]), int(z["off"][i + 1])
            f[str(k)] = {n: z[n][lo:hi] for n in ["tce", "samp_var", "stac_energy"]}
    lab = {x["uid"]: x for x in RC.load_json_lines(out / "labels.jsonl")} if (out / "labels.jsonl").exists() else {}
    return eps, f, lab


class Data:
    def __init__(self, n_boot, policy="smolvla", group="campaign"):
        self.policy = policy
        self.group = group
        self.name = POLICY_NAME[policy]
        self.replan = 10 if policy == "smolvla" else 5
        self.limit_calls = LIMIT_STEPS // self.replan
        self.out = RC.OUT if policy == "smolvla" else RC.RUN / "results/rep_pi0"
        self.fig_name = "k_distribution" if policy == "smolvla" else f"k_distribution_{group}"
        eps, self.f, lab = load_smolvla() if policy == "smolvla" else load_pi0(group)
        self.eps = eps
        miss = [k for k in eps.uid if k not in lab]
        assert not miss, f"{len(miss)} episodes without a label, e.g. {miss[:3]}"
        self.lab = lab
        e = self.eps
        e["type"] = [lab[k]["type"] for k in e.uid]
        e["t_event"] = [lab[k].get("t_event") for k in e.uid]
        bad = int((e["success"].astype(bool) != e["type"].eq("success")).sum())
        assert bad == 0, f"{bad} label/outcome disagreements"
        self.twins = RC.twin_table()
        self.tasks = sorted({t for t, _ in self.twins})
        self.tix = {t: i for i, t in enumerate(self.tasks)}
        self.exact_task = {t: self.twins[(t, 0)]["exact_twin"] for t in self.tasks}
        for t in self.tasks:
            assert len({self.twins[(t, i)]["exact_twin"] for i in range(50)}) == 1, t
        self.inits = sorted(self.twins)          # all (task, init) of LIBERO-10 (500)
        self.gix = {g: i for i, g in enumerate(self.inits)}
        self.g_task = np.array([self.tix[t] for t, _ in self.inits])
        self.by_g = defaultdict(dict)            # by noise seed (SmolVLA only: seeds unique per cell)
        self.E = defaultdict(dict)               # by episode uid: the replicates of the cell
        for r in e.itertuples():
            self.by_g[(r.task, r.init)][r.seed] = r
            if r.in_E == 1:
                self.E[(r.task, r.init)][r.uid] = r
        self.n = np.array([len(self.E.get(g, {})) for g in self.inits])
        self.k = np.array([sum(r.fail for r in self.E.get(g, {}).values()) for g in self.inits])
        self.W = RC.boot_weights(self.g_task, n_boot, 20261118)
        self.B = n_boot
        # running-max / cumulative detector series
        self.series = {}
        for key, d in self.f.items():
            s = dict(tce=d["tce"], stac_single=np.cumsum(d["tce"]), stac_energy=np.cumsum(d["stac_energy"]),
                     samp_var=d["samp_var"], samp_var_cum=np.cumsum(d["samp_var"]))
            self.series[key] = s
        # detectors computable for EVERY episode (lean pi0 files have no noise samples: sample-based scores are NaN)
        self.avail = [d for d in DETS if all(np.all(np.isfinite(v[d])) for v in self.series.values())]

    def wsets(self):
        return {"init": self.W["init"], "task": self.W["task"]}


# =====================================================================================================================
# A1
def icc_all(w, n, k, g_task, T):
    """w: (B, G). Returns dict with per-task and pooled pairwise + ANOVA ICC, task rates; arrays (B,)."""
    out = {"pair": {}, "anova": {}, "p": {}}
    numP = denP = 0
    SSB = SSW = dfb = 0
    Ntot = Gtot = 0
    n0num = 0
    has = n > 0
    nn = np.where(has, n, 1)
    for t in range(T):
        m = g_task == t
        wm, nm_, km, hm = w[:, m], n[m], k[m], has[m]
        Wn = (wm * nm_).sum(1)
        p = np.where(Wn > 0, (wm * km).sum(1) / np.maximum(Wn, 1e-12), np.nan)[:, None]
        S1 = km - nm_ * p
        S2 = km * (1 - p) ** 2 + (nm_ - km) * p ** 2
        num = (wm * (S1 ** 2 - S2) / 2).sum(1)
        den = (wm * (nm_ - 1) / 2 * S2).sum(1)
        out["pair"][t] = np.where(den > 0, num / np.maximum(den, 1e-300), np.nan)
        out["p"][t] = p[:, 0]
        numP = numP + np.nan_to_num(num)
        denP = denP + np.nan_to_num(den)
        g = (wm * hm).sum(1)
        ssb = (wm * nm_ * (km / nn[m] - p) ** 2).sum(1)
        ssw = (wm * (km - km ** 2 / nn[m])).sum(1)
        n2 = (wm * nm_ ** 2).sum(1)
        msb = ssb / np.maximum(g - 1, 1e-12)
        msw = ssw / np.maximum(Wn - g, 1e-12)
        n0 = (Wn - n2 / np.maximum(Wn, 1e-12)) / np.maximum(g - 1, 1e-12)
        dd = msb + (n0 - 1) * msw
        out["anova"][t] = np.where((g > 1) & (dd > 0), (msb - msw) / np.where(dd > 0, dd, 1), np.nan)
        ok = np.isfinite(p[:, 0]) & (p[:, 0] > 0) & (p[:, 0] < 1)
        SSB = SSB + np.where(ok, ssb, 0)
        SSW = SSW + np.where(ok, ssw, 0)
        dfb = dfb + np.where(ok, g - 1, 0)
        Ntot = Ntot + np.where(ok, Wn, 0)
        Gtot = Gtot + np.where(ok, g, 0)
        n0num = n0num + np.where(ok, Wn - n2 / np.maximum(Wn, 1e-12), 0)
    out["pair"]["pooled"] = np.where(denP > 0, numP / np.maximum(denP, 1e-300), np.nan)
    msb = SSB / np.maximum(dfb, 1e-12)
    msw = SSW / np.maximum(Ntot - Gtot, 1e-12)
    n0 = n0num / np.maximum(dfb, 1e-12)
    with np.errstate(invalid="ignore", divide="ignore"):
        out["anova"]["pooled"] = (msb - msw) / (msb + (n0 - 1) * msw)
    return out


def bb_ll(k, n, mu, rho):
    if rho <= 0:
        return stats.binom.logpmf(k, n, mu)
    s = (1 - rho) / rho
    return stats.betabinom.logpmf(k, n, mu * s, (1 - mu) * s)


def fit_bb_task(k, n):
    """MLE (mu, rho) of a beta-binomial; None if degenerate (no failure or no success)."""
    if k.sum() == 0 or k.sum() == n.sum():
        return None
    p0 = k.sum() / n.sum()

    def nll(x):
        mu, rho = 1 / (1 + np.exp(-x[0])), 1 / (1 + np.exp(-x[1]))
        return -bb_ll(k, n, mu, rho).sum()
    best = None
    for r0 in (0.05, 0.3, 0.7):
        res = optimize.minimize(nll, [math.log(p0 / (1 - p0)), math.log(r0 / (1 - r0))], method="L-BFGS-B",
                                bounds=[(-15, 15), (-12, 12)])
        if best is None or res.fun < best.fun:
            best = res
    mu, rho = 1 / (1 + np.exp(-best.x[0])), 1 / (1 + np.exp(-best.x[1]))
    if rho < 1e-4:   # MLE runs into the lower bound (likelihood monotone towards rho = 0): binomial
        rho = 0.0
    return dict(mu=float(mu), rho=float(rho), ll=float(-best.fun))


def fit_bb_common(groups):
    """groups: list of (k, n) arrays per non-degenerate task. One rho, one mu per task."""
    T = len(groups)
    p0 = [g[0].sum() / g[1].sum() for g in groups]

    def nll(x):
        rho = 1 / (1 + np.exp(-x[-1]))
        return -sum(bb_ll(k, n, 1 / (1 + np.exp(-x[i])), rho).sum() for i, (k, n) in enumerate(groups))
    best = None
    for r0 in (0.05, 0.3, 0.7):
        x0 = [math.log(p / (1 - p)) for p in p0] + [math.log(r0 / (1 - r0))]
        res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=[(-15, 15)] * T + [(-12, 12)])
        if best is None or res.fun < best.fun:
            best = res
    mus = [float(1 / (1 + np.exp(-v))) for v in best.x[:-1]]
    return dict(mus=mus, rho=float(1 / (1 + np.exp(-best.x[-1]))), ll=float(-best.fun))


def beta_auc(mu, rho):
    """AUROC of the true per-init failure probability p ~ Beta(a, b): P(X > Y), X ~ Beta(a+1, b) (p given failure),
    Y ~ Beta(a, b+1) (p given success)."""
    if rho is None or not np.isfinite(rho) or rho <= 0:
        return 0.5
    s = (1 - rho) / rho
    a, b = mu * s, (1 - mu) * s
    # E_X[F_Y(X)] = integral over u in (0, 1) of F_Y(F_X^-1(u)) (bounded integrand; midpoint rule, 20,000 nodes)
    u = (np.arange(20000) + 0.5) / 20000
    return float(np.mean(stats.beta(a, b + 1).cdf(stats.beta(a + 1, b).ppf(u))))


def beta_auc_mc(mu, rho, n=200000, seed=0):
    rng = np.random.default_rng(seed)
    s = 1 / rho - 1
    a, b = mu * s, (1 - mu) * s
    x = rng.beta(a + 1, b, n)
    y = rng.beta(a, b + 1, n)
    return float(np.mean(x > y) + 0.5 * np.mean(x == y))


def section_A1(D, md, csvs):
    T = len(D.tasks)
    n2 = np.where(D.n >= 2, D.n, 0)
    k2 = np.where(D.n >= 2, D.k, 0)
    pt = icc_all(np.ones((1, len(n2))), n2, k2, D.g_task, T)
    bt = {kind: icc_all(W, n2, k2, D.g_task, T) for kind, W in D.wsets().items()}
    rows, crow = [], []
    for t in list(range(T)) + ["pooled"]:
        m = (D.g_task == t) if t != "pooled" else np.ones(len(n2), bool)
        m2 = m & (D.n >= 2)
        name = RC.short_task(D.tasks[t]) if t != "pooled" else "**pooled within task**"
        cat = ("exact" if D.exact_task[D.tasks[t]] else "shifted") if t != "pooled" else "-"
        ne, nf = int(n2[m].sum()), int(k2[m].sum())
        r = [name, cat, int(m2.sum()), ne, nf, pct(nf / ne if ne else np.nan)]
        rec = dict(task=D.tasks[t] if t != "pooled" else "pooled", category=cat, n_inits=int(m2.sum()), n_episodes=ne,
                   n_fail=nf)
        for est in ("pair", "anova"):
            p_ = float(pt[est][t][0])
            ci_i = RC.ci(bt["init"][est][t])
            ci_t = RC.ci(bt["task"][est][t]) if t == "pooled" else (np.nan, np.nan)
            r += [f3(p_), fmt_ci(ci_i), fmt_ci(ci_t) if t == "pooled" else ""]
            rec.update({f"icc_{est}": p_, f"icc_{est}_init_lo": ci_i[0], f"icc_{est}_init_hi": ci_i[1],
                        f"icc_{est}_task_lo": ci_t[0], f"icc_{est}_task_hi": ci_t[1]})
        crow.append(rec)
        rows.append(r)
    md.append(f"## A1. Outcome repeatability among exact replicates ({D.name})\n")
    md.append("Initial states with >= 2 finished exact replicates only; task rate = failure rate over those episodes. "
              "Pairwise ICC = sum over all within-init pairs of c_j c_k / sum over pairs of (c_j^2 + c_k^2)/2, c = y - "
              "task rate (= ownaudit_repeat.py / lead_check_twins.py for 2 replicates; inits with more replicates carry "
              "more pairs). ANOVA ICC = one-way random effects (MSB - MSW) / (MSB + (n0 - 1) MSW) per task; pooled = "
              "sums of squares and df pooled over tasks with task means removed (tasks with rate 0 or 1 left out). "
              "CI: 95 % bootstrap over initial states within task [init]; pooled also over tasks [task].\n")
    md.append(RC.fmt_table(rows, ["task", "fixtures", "inits (n>=2)", "episodes", "failures", "fail %",
                                  "pairwise ICC", "[init]", "[task]", "ANOVA ICC", "[init]", "[task]"]))
    csvs["A1_icc"] = pd.DataFrame(crow)
    # by category (exact-scene tasks vs fixture tasks): pooled ICC restricted
    rows = []
    for cat in ("exact", "shifted"):
        keep = np.array([D.exact_task[D.tasks[t]] == (cat == "exact") for t in D.g_task])
        nn_, kk_ = np.where(keep, n2, 0), np.where(keep, k2, 0)
        p_ = icc_all(np.ones((1, len(nn_))), nn_, kk_, D.g_task, T)
        b_ = icc_all(D.W["init"], nn_, kk_, D.g_task, T)
        rows.append([cat, int(((nn_ >= 2)).sum()), int(nn_.sum()), f3(p_["pair"]["pooled"][0]),
                     fmt_ci(RC.ci(b_["pair"]["pooled"])), f3(p_["anova"]["pooled"][0]), fmt_ci(RC.ci(b_["anova"]["pooled"]))])
    md.append(("\nBy task group (exact = 5 LIVING_ROOM tasks, replicates incl. seed 1; shifted = 4 KITCHEN + STUDY_SCENE1, "
               "replicates = seeds 0, 2-5 only):\n\n" if D.policy == "smolvla" else
               "\nBy task group (exact = 5 LIVING_ROOM tasks without movable fixtures; shifted = 4 KITCHEN + STUDY_SCENE1, "
               "which have fixtures; for pi0 every replicate of a cell has the same scene in both groups):\n\n") + RC.fmt_table(rows, ["group", "inits", "episodes", "pairwise ICC",
                                                                             "[init]", "ANOVA ICC", "[init]"]))
    # ---------------------------------------------------------------- k distribution
    task_rate = {t: float(pt["p"][t][0]) for t in range(T)}
    fits, groups, gt_idx = {}, [], []
    for t in range(T):
        m = (D.g_task == t) & (D.n >= 2)
        fits[t] = fit_bb_task(D.k[m].astype(float), D.n[m].astype(float))
        if fits[t] is not None:
            groups.append((D.k[m].astype(float), D.n[m].astype(float)))
            gt_idx.append(t)
    common = fit_bb_common(groups) if groups else None
    cfit = {t: (common["mus"][j], common["rho"]) for j, t in enumerate(gt_idx)} if common else {}
    ns = sorted({int(x) for x in D.n if x >= 2})
    krows, kcsv = [], []
    exp_store = {}
    ll = dict(binom=0.0, bb_task=0.0, bb_common=0.0)
    for scope in list(range(T)) + ["pooled"]:
        for nv in ns:
            m = (D.n == nv) & ((D.g_task == scope) if scope != "pooled" else True)
            if not m.sum():
                continue
            obs = np.bincount(D.k[m], minlength=nv + 1)[: nv + 1].astype(float)
            eb, et, ec = np.zeros(nv + 1), np.zeros(nv + 1), np.zeros(nv + 1)
            for gi in np.flatnonzero(m):
                t = D.g_task[gi]
                p = task_rate[t]
                kk = np.arange(nv + 1)
                eb += stats.binom.pmf(kk, nv, p)
                if fits[t] is not None:
                    et += np.exp(bb_ll(kk, nv, fits[t]["mu"], fits[t]["rho"]))
                    mu_c, rho_c = cfit[t]
                    ec += np.exp(bb_ll(kk, nv, mu_c, rho_c))
                else:
                    et += stats.binom.pmf(kk, nv, p)
                    ec += stats.binom.pmf(kk, nv, p)
            exp_store[(scope, nv)] = (obs, eb, et, ec)
            name = RC.short_task(D.tasks[scope]) if scope != "pooled" else "**pooled**"
            krows.append([name, nv, int(m.sum()), " / ".join(str(int(x)) for x in obs),
                          " / ".join(f"{x:.1f}" for x in eb), " / ".join(f"{x:.1f}" for x in et),
                          " / ".join(f"{x:.1f}" for x in ec)])
            for kk in range(nv + 1):
                kcsv.append(dict(scope=D.tasks[scope] if scope != "pooled" else "pooled", n_replicates=nv,
                                 n_inits=int(m.sum()), k=kk, observed=int(obs[kk]), binomial=eb[kk], betabinom_task=et[kk],
                                 betabinom_common_icc=ec[kk]))
    for gi in np.flatnonzero(D.n >= 2):
        t, nv, kv = D.g_task[gi], D.n[gi], D.k[gi]
        ll["binom"] += float(stats.binom.logpmf(kv, nv, task_rate[t])) if 0 < task_rate[t] < 1 else 0.0
        if fits[t] is not None:
            ll["bb_task"] += float(bb_ll(kv, nv, fits[t]["mu"], fits[t]["rho"]))
            ll["bb_common"] += float(bb_ll(kv, nv, *cfit[t]))
    nd = len(gt_idx)
    md.append("\n### k = failures among the available exact replicates of an initial state\n")
    md.append("Observed number of initial states with k = 0 / 1 / ... / n failures, against the expectation (summed "
              "over the same initial states) under (i) independence = Binomial(n, task rate), (ii) beta-binomial fitted "
              "per task (MLE of mean and ICC rho), (iii) beta-binomial with one common rho and a mean per task (joint "
              "MLE). Tasks without any failure or without any success among these episodes are degenerate: their "
              "expectation is the binomial one under every model.\n")
    md.append(RC.fmt_table(krows, ["scope", "n replicates", "inits", "observed k=0/1/..", "binomial", "beta-binomial per task",
                                   "beta-binomial common rho"]))
    frows = []
    for t in range(T):
        f = fits[t]
        frows.append([RC.short_task(D.tasks[t]), f3(task_rate[t]), f3(f["mu"]) if f else "degenerate",
                      f3(f["rho"]) if f else "-", f3(cfit[t][0]) if t in cfit else "-"])
    if nd == 0:
        fit_txt = ("no non-degenerate task (every task has only failures or only successes among these episodes): "
                   "nothing to fit.")
    else:
        fit_txt = ((f"common rho = {common['rho']:.3f} ({nd} non-degenerate tasks). " if common else "") +
                   f"Log-likelihood over the {int((D.n >= 2).sum())} initial states with n >= 2 (non-degenerate tasks; "
                   f"degenerate tasks contribute 0 to all): binomial {ll['binom']:.1f} ({nd} parameters), beta-binomial per "
                   f"task {ll['bb_task']:.1f} ({2 * nd}), common rho {ll['bb_common']:.1f} ({nd + 1}); AIC binomial "
                   f"{-2 * ll['binom'] + 2 * nd:.1f}, per task {-2 * ll['bb_task'] + 4 * nd:.1f}, common "
                   f"{-2 * ll['bb_common'] + 2 * (nd + 1):.1f}.")
    md.append("\nBeta-binomial fits: " + fit_txt + "\n\n" +
              RC.fmt_table(frows, ["task", "task rate", "BB mu (per task)", "BB rho (per task)", "BB mu (common rho)"]))
    csvs["A1_k_distribution"] = pd.DataFrame(kcsv)
    csvs["A1_betabinom_fits"] = pd.DataFrame([dict(task=D.tasks[t], task_rate=task_rate[t],
                                                   mu_task=fits[t]["mu"] if fits[t] else np.nan,
                                                   rho_task=fits[t]["rho"] if fits[t] else np.nan,
                                                   mu_common=cfit[t][0] if t in cfit else np.nan,
                                                   rho_common=common["rho"] if (common and t in cfit) else np.nan)
                                              for t in range(T)])
    fig_k(D, exp_store, ns)
    return dict(pt=pt, task_rate=task_rate, fits=fits, cfit=cfit, common=common, ll=ll)


def fig_k(D, store, ns):
    sys.path.insert(0, str(RC.RUN / "scripts"))
    import fig_common as FC
    import matplotlib.pyplot as plt

    FC.setup_style()
    panels = [nv for nv in ns if ("pooled", nv) in store]
    if not panels:
        return
    fig, axes = plt.subplots(1, len(panels), figsize=(2.3 * len(panels) + 0.4, 2.0), squeeze=False)
    for ax, nv in zip(axes[0], panels):
        obs, eb, et, ec = store[("pooled", nv)]
        N = obs.sum()
        x = np.arange(nv + 1)
        ax.bar(x, obs / N, width=0.65, color=FC.NEUTRAL, label="observed", zorder=2)
        ax.plot(x, eb / N, "o", ms=3.5, color=FC.DET_COLOR["task_prior"], label="binomial (task rate)", zorder=3)
        ax.plot(x, et / N, "s", ms=3.2, mfc="none", mew=0.9, color=FC.DET_COLOR["full"], label="beta-binomial, per task", zorder=3)
        ax.plot(x, ec / N, "^", ms=3.2, mfc="none", mew=0.9, color=FC.DET_COLOR["stac_cumsum"], label="beta-binomial, common ICC", zorder=3)
        ax.set_xticks(x)
        ax.set_xlabel(f"failures k among n = {nv} exact replicates")
        ax.set_title(f"n = {nv}: {int(N)} initial states")
    axes[0][0].set_ylabel("share of initial states")
    h, l = axes[0][0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h, l, frameon=False, loc="lower center", ncol=4, fontsize=6.5, bbox_to_anchor=(0.5, 0.0))
    out = D.out / "fig"
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{D.fig_name}.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


# =====================================================================================================================
# A2
def _cmp_matrix(m):
    a = np.arange(m + 1)
    return np.where(a[:, None] > a[None, :], 1.0, np.where(a[:, None] == a[None, :], 0.5, 0.0))


def ref_auroc(D, entries, m):
    """entries: list of (task_idx, g_idx, y, pmf over 0..m). Same-task AUROC pair-weighted over tasks + per task with
    init / task bootstrap. Returns dict."""
    Lm = _cmp_matrix(m)
    W = D.wsets()
    res = dict(U=0.0, P=0.0, bU={k: np.zeros(D.B) for k in W}, bP={k: np.zeros(D.B) for k in W}, per_task={},
               n_inits=len({e[1] for e in entries}), n_eps=len(entries))
    for t in sorted({e[0] for e in entries}):
        F = [e for e in entries if e[0] == t and e[2] == 1]
        S = [e for e in entries if e[0] == t and e[2] == 0]
        if not F or not S:
            res["per_task"][t] = dict(auc=np.nan, nf=len(F), ns=len(S), ci=(np.nan, np.nan))
            continue
        PF = np.stack([e[3] for e in F])
        PS = np.stack([e[3] for e in S])
        M = PF @ Lm @ PS.T
        gf = np.array([e[1] for e in F])
        gs = np.array([e[1] for e in S])
        res["U"] += M.sum()
        res["P"] += M.size
        tb = None
        for k, Wk in W.items():
            wf, ws = Wk[:, gf], Wk[:, gs]
            u = ((wf @ M) * ws).sum(1)
            p = wf.sum(1) * ws.sum(1)
            res["bU"][k] += u
            res["bP"][k] += p
            if k == "init":
                tb = np.where(p > 0, u / np.maximum(p, 1e-12), np.nan)
        res["per_task"][t] = dict(auc=float(M.mean()), nf=len(F), ns=len(S), ci=RC.ci(tb))
    res["auc"] = res["U"] / res["P"] if res["P"] else np.nan
    res["ci"] = {k: RC.ci(np.where(res["bP"][k] > 0, res["bU"][k] / np.maximum(res["bP"][k], 1e-12), np.nan)) for k in W}
    return res


def section_A2(D, A1, md, csvs):
    md.append(f"\n## A2. Replicate reference as a pre-execution predictor ({D.name})\n")
    md.append("Score of an episode of E = failure fraction of m OTHER exact replicates of its initial state. For m below "
              "the number of available others the AUROC is the exact average over all m-subsets (subset drawn "
              "independently per episode; computed from the hypergeometric distribution of the score, no sampling). "
              "Only episodes whose initial state has >= m + 1 finished exact replicates enter the m row. Same-task AUROC "
              "(failure vs success of the same task, any initial state, ties 0.5), pair-weighted over tasks; 95 % "
              "bootstrap over initial states within task [init] and over tasks [task]. Identity for 2 replicates: "
              "AUROC(m = 1) = 0.5 + ICC/2.\n")
    rows, crow = [], []
    maxm = int(max(D.n.max() - 1, 0))
    per_task_rows = defaultdict(dict)
    for m in range(1, max(maxm, 1) + 1):
        ent = []
        for gi, g in enumerate(D.inits):
            n_, k_ = D.n[gi], D.k[gi]
            if n_ < m + 1:
                continue
            for s, r in D.E[g].items():
                pmf = stats.hypergeom(n_ - 1, k_ - r.fail, m).pmf(np.arange(m + 1))
                ent.append((D.g_task[gi], gi, int(r.fail), pmf))
        if not ent:
            continue
        R = ref_auroc(D, ent, m)
        nt = sum(1 for v in R["per_task"].values() if np.isfinite(v["auc"]))
        rows.append([f"E, m = {m}", R["n_eps"], R["n_inits"], nt, int(R["P"]), pct(R["auc"]), fmt_ci(R["ci"]["init"], 100, 1),
                     fmt_ci(R["ci"]["task"], 100, 1)])
        crow.append(dict(score=f"E_m{m}", m=m, n_episodes=R["n_eps"], n_inits=R["n_inits"], n_tasks_with_pairs=nt,
                         n_pairs=R["P"], auroc=R["auc"], init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1],
                         task_lo=R["ci"]["task"][0], task_hi=R["ci"]["task"][1]))
        for t, v in R["per_task"].items():
            per_task_rows[t][m] = v
    # seed-1 episodes of the fixture-shifted tasks scored by the exact replicates of their init
    srows = []
    for m in (range(1, int(D.n.max()) + 1) if D.policy == "smolvla" else []):
        ent, entE = [], []
        for gi, g in enumerate(D.inits):
            t = D.tasks[D.g_task[gi]]
            if D.exact_task[t] or 1 not in D.by_g[g]:
                continue
            n_, k_ = D.n[gi], D.k[gi]
            if n_ < m:
                continue
            r1 = D.by_g[g][1]
            ent.append((D.g_task[gi], gi, int(r1.fail), stats.hypergeom(n_, k_, m).pmf(np.arange(m + 1))))
            if n_ >= m + 1:
                for s, r in D.E[g].items():
                    entE.append((D.g_task[gi], gi, int(r.fail), stats.hypergeom(n_ - 1, k_ - r.fail, m).pmf(np.arange(m + 1))))
        for lab, e_ in (("seed-1 (shifted scene) episodes", ent), ("E episodes, same tasks", entE)):
            if not e_:
                continue
            R = ref_auroc(D, e_, m)
            srows.append([lab, m, R["n_eps"], R["n_inits"], int(R["P"]), pct(R["auc"]), fmt_ci(R["ci"]["init"], 100, 1),
                          fmt_ci(R["ci"]["task"], 100, 1)])
            crow.append(dict(score=("seed1_shifted" if lab.startswith("seed") else "E_shifted_tasks") + f"_m{m}", m=m,
                             n_episodes=R["n_eps"], n_inits=R["n_inits"], n_pairs=R["P"], auroc=R["auc"],
                             init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1], task_lo=R["ci"]["task"][0],
                             task_hi=R["ci"]["task"][1]))
    # oracle ceiling from the beta-binomial fits
    W_t = {}
    for t in range(len(D.tasks)):
        m_ = (D.g_task == t) & (D.n >= 2)
        nf = int(D.k[m_].sum())
        ns_ = int(D.n[m_].sum()) - nf
        W_t[t] = nf * ns_
    ceil = {}
    chk = None
    for name, getp in (("per-task beta-binomial", lambda t: (A1["fits"][t]["mu"], A1["fits"][t]["rho"]) if A1["fits"][t] else None),
                       ("common-rho beta-binomial", lambda t: A1["cfit"].get(t)),
                       ("moments (task rate, pooled pairwise ICC)",
                        lambda t: (A1["task_rate"][t], float(A1["pt"]["pair"]["pooled"][0])) if 0 < A1["task_rate"][t] < 1 else None)):
        num = den = 0.0
        per = {}
        for t in range(len(D.tasks)):
            p = getp(t)
            if p is None or W_t[t] == 0:
                continue
            a_ = beta_auc(p[0], p[1])
            per[t] = a_
            num += W_t[t] * a_
            den += W_t[t]
            if p[1] > 0:
                mc = beta_auc_mc(p[0], p[1])
                if chk is None or abs(a_ - mc) > abs(chk[0] - chk[1]):
                    chk = (a_, mc)
        ceil[name] = (num / den if den else np.nan, int(den), per)
    if chk is not None:
        assert abs(chk[0] - chk[1]) < 0.005, chk
    md.append(RC.fmt_table(rows, ["score", "episodes", "inits", "tasks with pairs", "same-task pairs", "AUROC %", "[init]",
                                  "[task]"]))
    icc_p = float(A1["pt"]["pair"]["pooled"][0])
    md.append(f"\nCheck: 0.5 + pooled pairwise ICC / 2 = {pct(0.5 + icc_p / 2)} % (equals the m = 1 row only for a "
              f"balanced design with 2 replicates per initial state).\n")
    if srows:
        md.append("\n**Fixture-shifted scene (4 KITCHEN tasks + STUDY_SCENE1):** seed-1 episode scored by the failure "
                  "fraction of m exact replicates of its initial state (seed 1 is not in E there), next to the E "
                  "episodes of the same tasks scored by m OTHER exact replicates.\n\n")
        md.append(RC.fmt_table(srows, ["episodes scored", "m", "episodes", "inits", "same-task pairs", "AUROC %", "[init]",
                                       "[task]"]))
    md.append("\n**Oracle ceiling** = same-task AUROC of the TRUE per-init failure probability p_i if p_i ~ Beta (fitted "
              "beta-binomial of A1), pair-weighted over tasks with the observed failure x success counts (as "
              "lead_level1_ceiling.py; no CI):\n")
    md.append("\n".join(f"- {k}: {pct(v[0])} % (weight {v[1]} pairs; per task: "
                        + ", ".join(f"{RC.short_task(D.tasks[t])[:22]} {pct(a)}" for t, a in v[2].items()) + ")"
                        for k, v in ceil.items()) + "\n")
    if chk is not None:
        md.append(f"(numerical integration vs Monte Carlo, 200,000 draws, largest difference over all tasks and models: {chk[0]:.4f} vs {chk[1]:.4f})\n")
    # per task
    ms = sorted({m for d in per_task_rows.values() for m in d})
    prow = []
    for t in sorted(per_task_rows):
        r = [RC.short_task(D.tasks[t])]
        for m in ms:
            v = per_task_rows[t].get(m)
            r.append("-" if v is None or not np.isfinite(v["auc"]) else f"{pct(v['auc'])} {fmt_ci(v['ci'], 100, 1)} ({v['nf']}F/{v['ns']}S)")
        prow.append(r)
    md.append("\nPer task (AUROC % [init bootstrap] (failures / successes)):\n\n" +
              RC.fmt_table(prow, ["task"] + [f"m = {m}" for m in ms]))
    csvs["A2_reference_auroc"] = pd.DataFrame(crow)
    csvs["A2_oracle_ceiling"] = pd.DataFrame([dict(model=k, auroc=v[0], pair_weight=v[1], **{f"task{t}": a for t, a in v[2].items()})
                                              for k, v in ceil.items()])


# =====================================================================================================================
# A3
def section_A3(D, md, csvs):
    md.append("\n## A3. Fixture shift within task: seed 1 vs the exact replicates\n")
    md.append("Per initial state: D1 = share of exact replicates whose outcome differs from the seed-1 episode, DE = "
              "share of pairs of exact replicates with different outcomes (needs >= 2 exact replicates); paired "
              "difference d = D1 - DE, mean over initial states (each init weight 1); 95 % bootstrap over initial "
              "states within task [init] and over tasks [task]. If seed 1 were one more exact replicate, E[D1] = "
              "E[DE] = E[2 p_i (1 - p_i)]. Fixture-shifted tasks: reference = E (seeds 0, 2-5). Control = LIVING_ROOM "
              "tasks, where seed 1 IS an exact replicate: reference = E without seed 1.\n")
    rec = []
    for gi, g in enumerate(D.inits):
        t = D.tasks[D.g_task[gi]]
        if 1 not in D.by_g[g]:
            continue
        ref = [r for r in D.E[g].values() if r.seed != 1]
        if len(ref) < 2:
            continue
        y1 = D.by_g[g][1].fail
        ys = [r.fail for r in ref]
        d1 = float(np.mean([y1 != y for y in ys]))
        de = float(np.mean([a != b for a, b in combinations(ys, 2)]))
        rec.append(dict(gi=gi, task=t, init=g[1], group="shifted" if not D.exact_task[t] else "control (exact)",
                        n_ref=len(ys), y1=y1, k_ref=sum(ys), D1=d1, DE=de, d=d1 - de,
                        fixture_disp_max_m=D.twins[g]["fixture_disp_max_m"]))
    df = pd.DataFrame(rec)
    rows = []
    out = []
    W = D.wsets()

    def agg(sub, label, grp):
        if not len(sub):
            rows.append([grp, label, 0, "-", "-", "-", "-", "-", "-"])
            return
        gi = sub.gi.values
        vals = {}
        for c in ("D1", "DE", "d"):
            x = sub[c].values
            pt = float(x.mean())
            b = {}
            for k, Wk in W.items():
                w = Wk[:, gi]
                b[k] = np.where(w.sum(1) > 0, (w * x).sum(1) / np.maximum(w.sum(1), 1e-12), np.nan)
            vals[c] = (pt, RC.ci(b["init"]), RC.ci(b["task"]))
        rows.append([grp, label, len(sub), sub.task.nunique(), pct(vals["D1"][0]), pct(vals["DE"][0]),
                     f"{100 * vals['d'][0]:+.1f}", fmt_ci(vals["d"][1], 100, 1),
                     fmt_ci(vals["d"][2], 100, 1) if sub.task.nunique() > 1 else "-"])
        out.append(dict(group=grp, subset=label, n_inits=len(sub), n_tasks=sub.task.nunique(),
                        D1=vals["D1"][0], DE=vals["DE"][0], d=vals["d"][0], d_init_lo=vals["d"][1][0],
                        d_init_hi=vals["d"][1][1], d_task_lo=vals["d"][2][0], d_task_hi=vals["d"][2][1],
                        n_ref_counts=json.dumps(dict(Counter(sub.n_ref.astype(int).tolist())))))
    if len(df):
        for grp in ("shifted", "control (exact)"):
            sub = df[df.group == grp]
            agg(sub, "all", grp)
            if grp == "shifted" and len(sub) >= 3:
                q = np.quantile(sub.fixture_disp_max_m, [1 / 3, 2 / 3])
                tert = np.digitize(sub.fixture_disp_max_m, q, right=True)
                for j in range(3):
                    s_ = sub[tert == j]
                    lo = s_.fixture_disp_max_m.min() if len(s_) else np.nan
                    hi = s_.fixture_disp_max_m.max() if len(s_) else np.nan
                    agg(s_, f"fixture shift tertile {j + 1} ({1000 * lo:.1f}-{1000 * hi:.1f} mm)", grp)
            for t in sorted(sub.task.unique()):
                agg(sub[sub.task == t], RC.short_task(t), grp)
    md.append(RC.fmt_table(rows, ["group", "subset", "inits", "tasks", "D1 seed 1 vs replicates %", "DE among replicates %",
                                  "d = D1 - DE (points)", "[init]", "[task]"]))
    if len(df):
        md.append(f"\nReference replicates per init: {dict(Counter(df.n_ref.astype(int).tolist()))} (inits x group: "
                  f"{dict(Counter(df.group))}).\n")
    csvs["A3_fixture_shift"] = pd.DataFrame(out)
    csvs["A3_fixture_shift_per_init"] = df


# =====================================================================================================================
# A4
def cut_of(w, D):
    """Cutoff in calls of D's policy. w float = fraction q of the step limit -> ceil(q x limit / replan) calls;
    w int = env steps -> ceil(steps / replan) calls. The score uses calls 0..c-1 (= the first c x replan env steps)."""
    if isinstance(w, int):
        return max(1, math.ceil(w / D.replan))
    return max(1, math.ceil(w * LIMIT_STEPS / D.replan))


def wname(w):
    return f"{w} steps" if isinstance(w, int) else f"q={w:.2f}"


def build_pairs(D, mode):
    """mode 'E': all (fail, success) pairs of exact replicates inside one init; 'c1': seed 0 / seed 1 of campaign 1."""
    P = []
    for gi, g in enumerate(D.inits):
        if mode in ("E", "Enew"):
            eps = list(D.E.get(g, {}).values())
        else:
            d = D.by_g[g]
            eps = [d[s] for s in (0, 1) if s in d]
            if len(eps) < 2:
                continue
        F = [r for r in eps if r.fail == 1]
        S = [r for r in eps if r.fail == 0]
        for f in F:
            for s in S:
                if mode == "Enew" and f.campaign != 2 and s.campaign != 2:
                    continue
                P.append(dict(gi=gi, task=D.g_task[gi], f=f.uid, s=s.uid, Ls=int(s.n_calls), Lf=int(f.n_calls),
                              ftype=f.type, t_event=f.t_event))
    return P


def pair_stats(D, P, W):
    """T1-type shares for all detectors / windows; returns rows (point, CIs, counts) incl. split by failure type."""
    G = len(D.inits)
    out = []
    if not P:
        return out
    gi = np.array([p["gi"] for p in P])
    Ls = np.array([p["Ls"] for p in P])
    types = np.array([p["ftype"] for p in P])
    for det in [d for d in DETS if d in D.avail]:
        RF = np.full((len(P), D.limit_calls), np.nan)
        RS = np.full((len(P), D.limit_calls), np.nan)
        for j, p in enumerate(P):
            a = np.maximum.accumulate(D.series[p["f"]][det])
            b = np.maximum.accumulate(D.series[p["s"]][det])
            RF[j, :len(a)] = a
            RS[j, :len(b)] = b
        for w in QS + STEP_WINDOWS:
            c = cut_of(w, D)
            ok = Ls >= c
            x = np.where(RF[:, c - 1] > RS[:, c - 1], 1.0, np.where(RF[:, c - 1] == RS[:, c - 1], 0.5, 0.0))
            for tp in ["ALL"] + sorted(set(types)):
                m = ok & ((types == tp) if tp != "ALL" else True)
                if not m.sum():
                    out.append(dict(detector=det, window=wname(w), cut_calls=c, cut_steps=c * D.replan, fail_type=tp, n_pairs=0, n_inits=0,
                                    n_tasks=0, share=np.nan))
                    continue
                S_ = np.bincount(gi[m], weights=x[m], minlength=G)
                N_ = np.bincount(gi[m], minlength=G).astype(float)
                bt = {}
                for k, Wk in W.items():
                    num, den = Wk @ S_, Wk @ N_
                    bt[k] = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
                ci_i, ci_t = RC.ci(bt["init"]), RC.ci(bt["task"])
                out.append(dict(detector=det, window=wname(w), cut_calls=c, cut_steps=c * D.replan, fail_type=tp, n_pairs=int(m.sum()),
                                n_inits=int((N_ > 0).sum()), n_tasks=len({D.g_task[g] for g in np.flatnonzero(N_ > 0)}),
                                share=float(x[m].mean()), init_lo=ci_i[0], init_hi=ci_i[1], task_lo=ci_t[0],
                                task_hi=ci_t[1]))
    return out


def event_aligned(D, P, W):
    G = len(D.inits)
    out = []
    PE = [p for p in P if p["t_event"] is not None and np.isfinite(p["t_event"])]
    for nm, fn in (("tce (per call)", lambda k: D.series[k]["tce"]), ("stac_single (cumulative)", lambda k: D.series[k]["stac_single"])):
        for tp in ["ALL"] + sorted({p["ftype"] for p in PE}):
            Q = [p for p in PE if tp == "ALL" or p["ftype"] == tp]
            for o in OFFS_STEPS:
                xs, gs = [], []
                for p in Q:
                    c = (int(p["t_event"]) + o) // D.replan   # call whose chunk is executing at env step t_event + o
                    if c < 0 or c >= p["Lf"] or c >= p["Ls"]:
                        continue
                    a, b = fn(p["f"])[c], fn(p["s"])[c]
                    xs.append(1.0 if a > b else (0.5 if a == b else 0.0))
                    gs.append(p["gi"])
                if not xs:
                    out.append(dict(series=nm, fail_type=tp, offset=o, n_pairs_with_event=len(Q), n_pairs=0, share=np.nan))
                    continue
                xs, gs = np.array(xs), np.array(gs)
                S_ = np.bincount(gs, weights=xs, minlength=G)
                N_ = np.bincount(gs, minlength=G).astype(float)
                Wk = W["init"]
                den = Wk @ N_
                ci_i = RC.ci(np.where(den > 0, (Wk @ S_) / np.maximum(den, 1e-12), np.nan))
                out.append(dict(series=nm, fail_type=tp, offset=o, n_pairs_with_event=len(Q), n_pairs=len(xs),
                                n_inits=int((N_ > 0).sum()), share=float(xs.mean()), init_lo=ci_i[0], init_hi=ci_i[1]))
    return out


def _cell(a, keys=("init_lo", "init_hi")):
    return fmt_ci((a.get(keys[0], np.nan), a.get(keys[1], np.nan)))


def section_A4(D, md, csvs):
    W = D.wsets()
    sm = D.policy == "smolvla"
    PE_ = build_pairs(D, "E")
    rE = pair_stats(D, PE_, W)
    P1 = build_pairs(D, "c1") if sm else []
    PN = build_pairs(D, "Enew") if sm else []
    r1 = pair_stats(D, P1, W)
    rN = pair_stats(D, PN, W)
    n_chk, maxd = 0, 0.0
    if sm:
        # reproduction check against results/own/twins.csv (campaign-1 seed 0 / seed 1, T1_atrisk, deterministic dets)
        tw = pd.read_csv(RC.RUN / "results/own/twins.csv")
        tw = tw[(tw.setting == RC.BENCH) & (tw.seed == "det")]
        wmap = {"q005": "q=0.05", "q010": "q=0.10", "q015": "q=0.15", "q025": "q=0.25", "q035": "q=0.35", "q050": "q=0.50"}
        lk1 = {(r["detector"], r["window"]): r for r in r1 if r["fail_type"] == "ALL"}
        for r in tw.itertuples():
            if r.detector in DETS and r.window in wmap:
                mine = lk1[(r.detector, wmap[r.window])]
                assert mine["n_pairs"] == r.n_disc_atrisk, (r.detector, r.window, mine["n_pairs"], r.n_disc_atrisk)
                maxd = max(maxd, abs(mine["share"] - r.T1_atrisk))
                n_chk += 1
        assert maxd < 1e-12, maxd
    md.append(f"\n## A4. Matched pairs inside one initial state ({D.name})\n")
    md.append(f"Pairs = every (failed, successful) pair of replicates of one initial state ({len(PE_)} pairs in "
              f"{len({p['gi'] for p in PE_})} initial states, {len({p['task'] for p in PE_})} tasks). Share of pairs in "
              "which the failing rollout's running-max score up to the cutoff is higher (ties 0.5), successful rollout "
              "still running at the cutoff (length >= cutoff calls). "
              f"{D.name} re-plans every {D.replan} env steps (step limit {LIMIT_STEPS} steps = {D.limit_calls} calls). "
              f"Cutoff q = ceil(q x {LIMIT_STEPS} / {D.replan}) calls; 'S steps' = ceil(S / {D.replan}) calls (50 / 100 / "
              "200 steps = K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls); the score covers the first "
              "calls x replan env steps (column 'steps'). Pair-weighted; 95 % bootstrap over initial states within task "
              "[init] and over tasks [task].")
    if sm:
        md.append(" In the LIVING_ROOM tasks E contains seeds 0 and 1, so the E pairs include the campaign-1 seed-0 / "
                  "seed-1 pairs; 'E-new' = only the E pairs with at least one campaign-2 member. Campaign 1 = the 500 "
                  "seed-0 / seed-1 pairs of LIBERO-10 (incl. the fixture-shifted ones, as in ownaudit_twins.py "
                  f"T1_atrisk) computed with the same code; reproduces results/own/twins.csv T1_atrisk for {n_chk} "
                  f"detector x window cells (max |diff| {maxd:.1e}, same pair counts).")
    md.append("\n")
    lkE = {(r["detector"], r["window"], r["fail_type"]): r for r in rE}
    lk1a = {(r["detector"], r["window"], r["fail_type"]): r for r in r1}
    lkN = {(r["detector"], r["window"], r["fail_type"]): r for r in rN}
    na = [d for d in DETS if d not in D.avail]
    if na:
        md.append(f"\nNot available for these {D.name} episodes (n/a, not computed): {', '.join(na)} -- they need the "
                  f"noise-sample rows, which the lean recording does not store.\n")
    for det in DETS:
        if det in na:
            md.append(f"\n**{det}**: n/a\n")
            continue
        rows = []
        for w in QS + STEP_WINDOWS:
            a = lkE.get((det, wname(w), "ALL"))
            c = cut_of(w, D)
            row = [wname(w), c, c * D.replan,
                   f3(a["share"]) if a and a["n_pairs"] else "-",
                   _cell(a) if a and a["n_pairs"] else "-",
                   _cell(a, ("task_lo", "task_hi")) if a and a["n_pairs"] else "-",
                   f"{a['n_pairs']} / {a['n_inits']} / {a['n_tasks']}" if a else "0"]
            if sm:
                b = lk1a.get((det, wname(w), "ALL"))
                nw = lkN.get((det, wname(w), "ALL"))
                row += [(f"{f3(nw['share'])} {_cell(nw)} {nw['n_pairs']}/{nw['n_inits']}") if nw and nw["n_pairs"] else "-",
                        f3(b["share"]) if b and b["n_pairs"] else "-",
                        _cell(b) if b and b["n_pairs"] else "-",
                        f"{b['n_pairs']} / {b['n_inits']} / {b['n_tasks']}" if b else "0"]
            rows.append(row)
        hdr = ["cutoff", "calls", "steps", "share fail higher", "[init]", "[task]", "pairs / inits / tasks"]
        if sm:
            hdr += ["E-new: share [init] pairs/inits", "c1 s0/s1: share", "[init]", "c1: pairs / inits / tasks"]
        md.append(f"\n**{det}**\n\n" + RC.fmt_table(rows, hdr))
    # by failure type, four windows per detector
    tps = [t for t, _ in Counter(p["ftype"] for p in PE_).most_common()]
    rows = []
    for det in DETS:
        for w in (0.25, 0.50, 100, 200):
            r = [det, wname(w)]
            if det in na:
                rows.append(r + ["n/a"] * len(tps))
                continue
            for tp in tps:
                a = lkE.get((det, wname(w), tp))
                r.append(f"{f3(a['share'], 2)} {fmt_ci((a.get('init_lo', np.nan), a.get('init_hi', np.nan)), 1, 2)} n{a['n_pairs']}/{a['n_inits']}"
                         if a and a["n_pairs"] else "-")
            rows.append(r)
    md.append("\nBy failure type of the failing rollout (cell = share [init bootstrap] n pairs / inits; all windows in "
              "A4_matched_pairs.csv):\n\n" + (RC.fmt_table(rows, ["detector", "cutoff"] + tps) if tps else "no pairs\n"))
    # event aligned
    evE = event_aligned(D, PE_, W)
    ev1 = event_aligned(D, P1, W) if sm else []
    rows = []
    for lab, ev in ((("E" if sm else D.name), evE),) + ((("c1 s0/s1", ev1),) if sm else ()):
        lk = {(r["series"], r["fail_type"], r["offset"]): r for r in ev}
        for nm in ("tce (per call)", "stac_single (cumulative)"):
            r0 = lk.get((nm, "ALL", 0))
            row = [lab, nm, r0["n_pairs_with_event"] if r0 else 0]
            for o in OFFS_STEPS:
                x = lk.get((nm, "ALL", o))
                row.append(f"{f3(x['share'], 2)} n{x['n_pairs']}" if x and x["n_pairs"] else "-")
            rows.append(row)
    md.append(f"\n**Event-aligned** (failing rollouts with a v3 t_event, an env step): share of matched pairs in which the "
              f"failing rollout's value of the call executing at env step t_event + d (call floor((t_event + d) / "
              f"{D.replan})) is the higher one (ties 0.5), successful rollout still running at that call; d in env steps "
              "(10 steps = 1 SmolVLA call = 2 pi0 calls); all failure types pooled; by type in A4_event_aligned.csv with "
              "init bootstrap CIs.\n\n" + RC.fmt_table(rows, ["pairs", "series", "pairs with t_event"] + [f"d={o:+d}" for o in OFFS_STEPS]))
    parts = [pd.DataFrame(rE).assign(pairs="E")]
    if sm:
        parts += [pd.DataFrame(rN).assign(pairs="E_with_campaign2_member"), pd.DataFrame(r1).assign(pairs="c1_seed0_seed1")]
    csvs["A4_matched_pairs"] = pd.concat(parts)
    csvs["A4_event_aligned"] = pd.concat([pd.DataFrame(evE).assign(pairs="E")] + ([pd.DataFrame(ev1).assign(pairs="c1_seed0_seed1")] if sm else []))
    return dict(n_pairs=len(PE_), n_chk=n_chk, rows=rE)


# =====================================================================================================================
# A5
def section_A5(D, md, csvs):
    md.append(f"\n## A5. Failure types among exact replicates ({D.name})\n")
    fails = {g: [r for r in D.E.get(g, {}).values() if r.fail == 1] for g in D.inits}
    td = defaultdict(Counter)
    for g, F in fails.items():
        for r in F:
            td[r.task][r.type] += 1
    pairs = []
    for gi, g in enumerate(D.inits):
        F = fails[g]
        if len(F) < 2:
            continue
        pe_ = sum((c / sum(td[g[0]].values())) ** 2 for c in td[g[0]].values())
        for a, b in combinations(F, 2):
            pairs.append(dict(gi=gi, task=g[0], agree=float(a.type == b.type), pe=pe_, ta=a.type, tb=b.type,
                              ea=a.t_event, eb=b.t_event))
    rows = []
    if pairs:
        pdf = pd.DataFrame(pairs)
        G = len(D.inits)
        gi = pdf.gi.values
        A_ = np.bincount(gi, weights=pdf.agree.values, minlength=G)
        PE = np.bincount(gi, weights=pdf.pe.values, minlength=G)
        N_ = np.bincount(gi, minlength=G).astype(float)
        po, pe = A_.sum() / N_.sum(), PE.sum() / N_.sum()
        kap = (po - pe) / (1 - pe) if pe < 1 else np.nan
        Wk = D.W["init"]
        bpo, bpe = (Wk @ A_) / np.maximum(Wk @ N_, 1e-12), (Wk @ PE) / np.maximum(Wk @ N_, 1e-12)
        bk = np.where(bpe < 1, (bpo - bpe) / np.maximum(1 - bpe, 1e-12), np.nan)
        n_init = int((N_ > 0).sum())
        md.append(f"Initial states with >= 2 failures among E: {n_init} ({len(pdf)} failure pairs inside an init, "
                  f"{pdf.task.nunique()} tasks). Observed type agreement p_o = {po:.3f} {fmt_ci(RC.ci(bpo))}, expected "
                  f"from the task's type distribution (all E failures of the task) p_e = {pe:.3f}, kappa = {f3(kap)} "
                  f"{fmt_ci(RC.ci(bk))} (95 % bootstrap over initial states within task; as owntypes_twins.py B1 with "
                  f"pairs of failures inside one init).\n")
        cm = Counter(tuple(sorted((p["ta"], p["tb"]))) for p in pairs)
        md.append("Type pairs (count): " + ", ".join(f"{a}/{b}: {n}" for (a, b), n in cm.most_common()) + "\n")
        # t_event spread
        same = [p for p in pairs if p["ea"] is not None and p["eb"] is not None and np.isfinite(p["ea"]) and np.isfinite(p["eb"])]
        dt_any = [abs(p["ea"] - p["eb"]) for p in same]
        dt_same = [abs(p["ea"] - p["eb"]) for p in same if p["ta"] == p["tb"]]
        # reference: failure pairs of the same task, same type, DIFFERENT inits
        ref = []
        allF = [r for F in fails.values() for r in F if r.t_event is not None and np.isfinite(r.t_event)]
        byt = defaultdict(list)
        for r in allF:
            byt[(r.task, r.type)].append(r)
        for v in byt.values():
            for a, b in combinations(v, 2):
                if a.init != b.init:
                    ref.append(abs(a.t_event - b.t_event))

        def q3(v):
            return f"{np.median(v):.1f} [{np.quantile(v, .25):.1f}, {np.quantile(v, .75):.1f}] (n={len(v)})" if len(v) else "-"
        md.append(f"\n|t_event difference| in env steps (10 steps = 1 SmolVLA call = 2 pi0 calls), median [q25, q75]: same init, any types {q3(dt_any)}; same init, "
                  f"same type {q3(dt_same)}; reference = same task and same type, different initial states {q3(ref)}.\n")
        rows.append(dict(stat="type_agreement", po=po, pe=pe, kappa=kap, kappa_lo=RC.ci(bk)[0], kappa_hi=RC.ci(bk)[1],
                         n_pairs=len(pdf), n_inits=n_init))
        rows.append(dict(stat="dt_event_same_init_any", median=np.median(dt_any) if dt_any else np.nan, n_pairs=len(dt_any)))
        rows.append(dict(stat="dt_event_same_init_same_type", median=np.median(dt_same) if dt_same else np.nan, n_pairs=len(dt_same)))
        rows.append(dict(stat="dt_event_diff_init_same_type", median=np.median(ref) if ref else np.nan, n_pairs=len(ref)))
    else:
        md.append("No initial state has >= 2 failures among E yet.\n")
    # type distribution by k
    trow = []
    allt = sorted({r.type for F in fails.values() for r in F})
    groups = {}
    for gi, g in enumerate(D.inits):
        for r in fails[g]:
            groups.setdefault((int(D.n[gi]), int(D.k[gi])), []).append(r.type)
    for (nv, kv) in sorted(groups):
        c = Counter(groups[(nv, kv)])
        trow.append([nv, kv, len(groups[(nv, kv)])] + [c.get(t, "") for t in allt])
    k1 = [t for (nv, kv), v in groups.items() if kv == 1 for t in v]
    k4 = [t for (nv, kv), v in groups.items() if kv >= 4 for t in v]
    md.append(f"\nType distribution of the failures by (n replicates, k failures of their init) (counts):\n\n" +
              RC.fmt_table(trow, ["n", "k", "failures"] + allt))
    c1, c4 = Counter(k1), Counter(k4)
    md.append(f"\nk = 1 (isolated failures): {len(k1)} failures; k >= 4: {len(k4)} failures" +
              ("" if k4 else " -- none yet (needs initial states with >= 4 finished exact replicates)") + ". Shares % (k=1 / k>=4): " +
              ", ".join(f"{t} {100 * c1.get(t, 0) / max(1, len(k1)):.0f} / {100 * c4.get(t, 0) / max(1, len(k4)):.0f}" for t in allt) + "\n")
    csvs["A5_types"] = pd.DataFrame(rows + [dict(stat=f"types_n{nv}_k{kv}", n_pairs=len(v), **{t: Counter(v).get(t, 0) for t in allt})
                                            for (nv, kv), v in sorted(groups.items())])


# =====================================================================================================================
# A6
def opv_rows():
    p = RC.RUN / "results/opvalue_own/summary.md"
    if not p.exists():   # [exp-G0B] rebuild stage S-B runs before opvalue_own exists (S-C2); section omitted, re-run in S-C2
        return []
    txt = p.read_text().splitlines()
    out = []
    sec = None
    col = None
    for line in txt:
        if line.startswith("## "):
            sec = line[3:].strip()
            col = None
            continue
        if sec and sec.startswith("Main rows") and line.startswith("| row |"):
            hdr = [x.strip() for x in line.strip("|").split("|")]
            col = hdr.index("libero_10")
            continue
        if col is not None and line.startswith("| ("):
            cells = [x.strip() for x in line.strip("|").split("|")]
            if re.match(r"\((3|5|R0)\)", cells[0]):
                out.append((sec, cells[0], cells[col]))
        if sec == "Replicate start gate" and line.startswith("| libero_10 |"):
            cells = [x.strip() for x in line.strip("|").split("|")]
            if len(cells) == 8 and cells[1] in ("exact", "shifted", "pooled"):
                out.append((sec, line, ""))
    return out


def section_A6(D, md, csvs):
    md.append("\n## A6. Replicate start gate, honestly charged\n")
    md.append("Exact replicates of an init ordered as seeds 0, 2, 3, 4, 5 (seed 1 not used). History = the first h; the "
              "rule 'refuse if >= j of the h failed' is applied to the remaining seeds of the list that have finished. "
              "An init enters (h, j) only if all h history seeds have finished and >= 1 later seed has. Saved failing "
              "time: a refused failure saves its whole length (= step limit, 50 calls, every failure runs to the limit), "
              "so failing time avoided % = refused failures / failures. 'evaluated' = denominators over the evaluated "
              "(non-history) attempts; 'charged' = the h history attempts count as executed: their failing time is in "
              "the denominator and not saved, their successes count as not refused. 95 % bootstrap over initial states "
              "within task.\n")
    rows, out = [], []
    G = len(D.inits)
    Wk = D.W["init"]
    for h in range(1, 5):
        for j in range(1, h + 1):
            acc = {k: np.zeros(G) for k in ["rs", "s", "rf", "f", "hs", "hf"]}
            n_in = 0
            for gi, g in enumerate(D.inits):
                d = {r.seed: r for r in D.E.get(g, {}).values()}
                hist = RC.EXACT_SEEDS[:h]
                if not all(s in d for s in hist):
                    continue
                ev = [d[s] for s in RC.EXACT_SEEDS[h:] if s in d]
                if not ev:
                    continue
                n_in += 1
                refuse = sum(d[s].fail for s in hist) >= j
                acc["s"][gi] = sum(1 - r.fail for r in ev)
                acc["f"][gi] = sum(r.fail for r in ev)
                acc["rs"][gi] = acc["s"][gi] * refuse
                acc["rf"][gi] = acc["f"][gi] * refuse
                acc["hs"][gi] = sum(1 - d[s].fail for s in hist)
                acc["hf"][gi] = sum(d[s].fail for s in hist)
            if n_in == 0:
                rows.append([h, j, 0, "-", "-", "-", "-", "-", "-", "-"])
                out.append(dict(h=h, j=j, n_inits=0))
                continue
            S = {k: v.sum() for k, v in acc.items()}
            B = {k: Wk @ v for k, v in acc.items()}

            def r_(num, den, src):
                return src[num] / np.maximum(sum(src[x] for x in den), 1e-12)
            m = dict(sr_eval=(["rs"], ["s"]), ft_eval=(["rf"], ["f"]), sr_charged=(["rs"], ["s", "hs"]),
                     ft_charged=(["rf"], ["f", "hf"]))
            vals = {}
            for k_, (num, den) in m.items():
                pt = float(S[num[0]] / max(sum(S[x] for x in den), 1e-12))
                bt = B[num[0]] / np.maximum(sum(B[x] for x in den), 1e-12)
                vals[k_] = (pt, RC.ci(bt))
            rows.append([h, j, n_in, f"{int(S['s'])} / {int(S['f'])}", f"{int(S['rs'])} / {int(S['rf'])}",
                         f"{pct(vals['sr_eval'][0])} {fmt_ci(vals['sr_eval'][1], 100, 1)}",
                         f"{pct(vals['ft_eval'][0])} {fmt_ci(vals['ft_eval'][1], 100, 1)}",
                         f"{int(S['hs'])} / {int(S['hf'])}",
                         f"{pct(vals['sr_charged'][0])} {fmt_ci(vals['sr_charged'][1], 100, 1)}",
                         f"{pct(vals['ft_charged'][0])} {fmt_ci(vals['ft_charged'][1], 100, 1)}"])
            out.append(dict(h=h, j=j, n_inits=n_in, eval_succ=int(S["s"]), eval_fail=int(S["f"]), refused_succ=int(S["rs"]),
                            refused_fail=int(S["rf"]), hist_succ=int(S["hs"]), hist_fail=int(S["hf"]),
                            **{f"{k}": v[0] for k, v in vals.items()},
                            **{f"{k}_lo": v[1][0] for k, v in vals.items()}, **{f"{k}_hi": v[1][1] for k, v in vals.items()}))
    md.append(RC.fmt_table(rows, ["h", "j", "inits", "evaluated succ / fail", "refused succ / fail",
                                  "successes refused % (evaluated)", "failing time avoided % (evaluated)",
                                  "history succ / fail", "successes refused % (charged)", "failing time avoided % (charged)"]))
    ov = opv_rows()
    if ov:
        md.append("\nFor comparison, from results/opvalue_own/summary.md (campaign 1, all 1,000 LIBERO-10 episodes, seen "
                  "protocol, val-selected operating points; cell = test failure time saved % (realised successes lost %); "
                  "the detectors there save only the time after the alarm):\n")
        for sec, r, v in ov:
            if sec == "Replicate start gate":
                md.append(f"- {sec}: `{r}` (columns: setting, subset, pairs, tasks, successes, failures, successes lost %, failure time saved %)")
            else:
                md.append(f"- {sec}: {r}: libero_10 = {v}")
        md.append("")
    csvs["A6_gate"] = pd.DataFrame(out)


# =====================================================================================================================
def status_block(D):
    e = D.eps
    per = e.groupby(["campaign", "seed"]).size().to_dict()
    comp = [s for s in RC.ALL_SEEDS if int(e[e.seed == s].shape[0]) == 500]
    nE = Counter(int(x) for x in D.n)
    cat = np.array([D.exact_task[D.tasks[t]] for t in D.g_task])
    nE_ex = Counter(int(x) for x in D.n[cat])
    nE_sh = Counter(int(x) for x in D.n[~cat])
    c2 = e[e.campaign == 2]
    lines = [f"- Episodes used: {len(e)} LIBERO-10 episodes ({', '.join(f'campaign {c} seed {s}: {n}' for (c, s), n in sorted(per.items()))}); "
             f"campaign 2 = {len(c2)} of the planned 2,000.",
             f"- Seeds complete (500 episodes): {comp}; incomplete: {[s for s in RC.ALL_SEEDS if s not in comp]}.",
             f"- Exact replicates per initial state (n = finished episodes in E): all 500 inits {dict(sorted(nE.items()))}; "
             f"LIVING_ROOM (exact seed 1) {dict(sorted(nE_ex.items()))}; fixture-shifted tasks {dict(sorted(nE_sh.items()))}.",
             f"- Exact-replicate episodes: {int(e.in_E.sum())} ({int(e[e.in_E == 1].fail.sum())} failures); seed-1 "
             f"fixture-shifted episodes: {int(((e.in_E == 0)).sum())}."]
    if len(c2):
        lines.append(f"- Campaign-2 failure rate so far: {int(c2.fail.sum())}/{len(c2)} = {100 * c2.fail.mean():.1f} %; "
                     f"campaign-1 seed 0 on the same (task, init): "
                     f"{int(sum(D.by_g[(r.task, r.init)][0].fail for r in c2.itertuples()))}/{len(c2)}.")
    return lines


def thin_block(D, csvs):
    """What the current data cannot support yet (generated from the data, not hand-written)."""
    nmax = int(D.n.max())
    cat = np.array([D.exact_task[D.tasks[t]] for t in D.g_task])
    L = ["\n### Thin or not yet computable with the current data\n"]
    L.append(f"- Largest exact-replicate set: n = {nmax} (LIVING_ROOM max {int(D.n[cat].max())}, fixture-shifted tasks max "
             f"{int(D.n[~cat].max())}); full design = 6 (LIVING_ROOM) / 5 (others). A2 rows exist for m <= {max(nmax - 1, 0)}"
             + ("." if nmax >= 6 else f" only; m = {max(nmax, 1)}..5 not computable yet."))
    a6 = csvs.get("A6_gate")
    if a6 is not None and len(a6):
        empty = sorted({int(h) for h, n in zip(a6.h, a6.n_inits) if n == 0})
        if empty:
            L.append(f"- A6: no initial state has the history for h = {empty} yet (needs seeds {RC.EXACT_SEEDS[:max(empty) + 1]}).")
    nk4 = int((D.k >= 4).sum())
    L.append(f"- A5: initial states with k >= 4 failures: {nk4}" + (" (the k >= 4 type comparison is empty)." if nk4 == 0 else "."))
    sh = (~cat) & (D.n >= 2)
    L.append(f"- Fixture-shifted tasks: {int(sh.sum())} initial states with >= 2 exact replicates, "
             f"{int(D.k[sh].sum())} failures among them; their per-task ICC / beta-binomial fits / A3 tertiles rest on "
             f"few failures (per-task rho at the optimiser bound = 0 or ~1 is a small-sample artefact).")
    L.append("- Campaign 2 runs seed by seed in units of 10 initial states per task, so the covered initial states are "
             "the first ones of every task (not a random subset).")
    return L + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    a = ap.parse_args()
    t0 = time.time()
    D = Data(a.n_boot)
    chk_d = json.loads((RC.OUT / "dataset_checks.json").read_text())
    chk_l = json.loads((RC.OUT / "labels_checks.json").read_text())
    md = [f"# Replicate rollouts on LIBERO-10 (exact replicates of one scene), A1-A6\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/rep_pipeline.sh` (scripts/rep_dataset.py, "
          f"rep_labels.py, rep_analysis.py; {a.n_boot} bootstrap resamples). BANNER\n", "## Data status\n"]
    sb = status_block(D)
    # banner generated from the data status (lead's fix 2026-11-18: it was hard-coded as partial)
    md[1] = md[1].replace("BANNER", "Complete data: all six noise seeds of every (task, initial state) cell."
                          if any("incomplete: []" in x for x in sb) else
                          "**Partial data: campaign 2 is still running; re-run the pipeline when it is complete.**")
    md += sb
    md.append(f"\nChecks passed: features of all {chk_d['c1_vs_audit_calls']['episodes_compared']} campaign-1 LIBERO-10 "
              f"episodes equal results/own/audit/dataset/audit_calls.npz bit for bit (tce, samp_var, stac_energy, "
              f"stac_multi, acm, instr_gap) and types_v2/features.npz within {chk_d['c1_vs_types_v2_features']['tol']} "
              f"relative; {chk_d['c2_vs_c1_seed0_scene']['episodes_compared']} campaign-2 episodes have the init-state "
              f"md5, first-step object positions and fixture positions of campaign-1 seed 0 (0 mismatches); "
              f"re-labelling {chk_l['c1_sample']} campaign-1 episodes ({chk_l['c1_sample_failures']} failures; types "
              f"{', '.join(chk_l['types_in_sample'])}) with the unchanged v3 rules reproduces labels_v3.jsonl exactly; "
              f"campaign-2 labels use the frozen campaign-1 deadlines (task_stats_v3.json); campaign-2 replay: "
              f"{chk_l.get('c2_replay_cond_mismatch_steps')} steps with predicate != logged success flag, "
              f"{chk_l.get('c2_replay_pred_errors')} predicate errors.\n")
    csvs = {}
    pos_thin = len(md)
    A1 = section_A1(D, md, csvs)
    section_A2(D, A1, md, csvs)
    section_A3(D, md, csvs)
    section_A4(D, md, csvs)
    section_A5(D, md, csvs)
    section_A6(D, md, csvs)
    md[pos_thin:pos_thin] = thin_block(D, csvs)
    for name, df in csvs.items():
        df.to_csv(RC.OUT / f"{name}.csv", index=False)
    md.append(f"\nFiles: results/rep/summary.md, {', '.join(f'results/rep/{n}.csv' for n in csvs)}, "
              f"results/rep/fig/k_distribution.png/.pdf, results/rep/episodes.csv, results/rep/calls.npz, "
              f"results/rep/labels_c2.jsonl. Analysis time {time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(RC.OUT / "summary.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] analysis done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
