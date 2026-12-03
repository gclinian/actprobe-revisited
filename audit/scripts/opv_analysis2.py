"""Experiment H, version 2 (follow-up H1-H4): global-threshold combinations, task-normalised STAC, timer fallback
OFF, paired bootstrap and the decomposition table. Pure function of saved scores; layout as in opv_analysis.py
(v1, kept unchanged for summary_v1.md).

Abort times / metrics: as v1 (a = 0 not started, t = aborted after t calls, inf = ran to its end; ratios of sums
over the test folds). Components of a decision rule:
  gate(c)        do not start tasks whose train-split failure rate is >= c (c = off: gate nothing)
  timer(a)       per task, abort at call Q+1 when L > Q, Q = (1-a) quantile ('higher') of the task's train+val
                 success lengths; tasks with < 5 such successes: timer OFF for that task (v2; --timer-fallback
                 pooled reproduces v1)
  det_global(a)  first call whose running max reaches tau = fcp_tau(whole-episode max of the VAL successes, a);
                 combined with a gate, tau is calibrated on the val successes of the NON-gated tasks only
  det_pertask(a) v1 per-task rule (task's own val successes if >= 5, else global over all tasks)
A combined rule aborts at the earliest alarm of its active components (gated tasks: a = 0). Grids:
  `gate+X`             c in {off} U {train failure rates}  x  X in {off} U {X at a, a in ALPHAS}
  `X OR timer`         for a in ALPHAS: (X at a/2 and timer at a/2) | (X at a) | (timer at a); plus both off
  `gate+X OR timer`    c x the `X OR timer` grid
so every combined family contains its parts (plain gate, plain timer, plain detector) at their own parameters.
Detectors: --dets (probes per seed); --tasknorm-dets adds `<det>_tasknorm`: the training-free detector's scores
divided, per task and fold, by the median whole-episode max of that task's TRAIN successes (pooled median if the
task has < 5 train successes). Train-episode scores of a training-free detector are taken from the test files of
the other folds (verified identical across folds, see sanity).
Operating points: chosen on val with leave-one-out for calibration successes (as v1), evaluated on test.
Bootstrap (H3): selected parameters held fixed; 2,000 paired resamples of the pooled test episodes, (a) stratified
by outcome, (b) task-cluster; per pair: difference in failure time saved and in successes lost; probes: seed 0 and
the mean over seeds of per-seed statistics on common resamples.

Usage: OMP_NUM_THREADS=1 python -B scripts/opv_analysis2.py --root results/audit_CV --out results/opvalue
       then python -B scripts/opv_plot2.py --out results/opvalue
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_analysis as V1  # noqa: E402
from opv_analysis import fcp_tau, INF, ALPHAS, BUDGETS, MIN_N, SPLITS, counts, add, ratios  # noqa: E402

RUN = V1.RUN
N_BOOT = 2000
BOOT_SEED = 20261118
PAIRS = [("gate+timer", "full_global"),
         ("gate+full_global OR timer", "gate+timer"),
         ("gate+feat_only_global OR timer", "gate+timer"),
         ("gate+stac_cumsum_tasknorm_global OR timer", "gate+timer"),
         ("full_global", "feat_only_global"),
         ("gate+feat_only_global", "full_global")]
DECOMP = [("(1) task gate only", "task_gate"), ("(2) timer only", "timer"), ("(3) gate + timer", "gate+timer"),
          ("(4) + STAC task-norm (no training)", "gate+stac_cumsum_tasknorm_global OR timer"),
          ("(5) + learned action evidence", "gate+feat_only_global OR timer"),
          ("(6) ActProbe as published", "full_global"),
          ("(7) gate + ActProbe OR timer", "gate+full_global OR timer")]


# --------------------------------------------------------------------------------------------- helpers
def loo_fcp(vals, alpha):
    """fcp_tau of vals with element i left out, for every i (exact: only three distinct cases exist)."""
    n = len(vals)
    out = np.full(n, INF)
    if n <= 1:
        return out
    if n <= 4:
        for i in range(n):
            out[i] = fcp_tau(np.delete(vals, i), alpha)
        return out
    order = np.argsort(vals, kind="stable")
    s = vals[order]
    m = n - 1
    q = min(np.ceil((m + 1) * (1 - alpha)) / m, 1.0)
    h = q * (m - 1)
    lo = int(np.floor(h))
    hi = min(lo + 1, m - 1)
    tau_sorted = np.empty(n)
    for a_, b_ in [(0, lo), (lo + 1, hi), (hi + 1, n - 1)]:
        if a_ <= b_:
            tau_sorted[a_:b_ + 1] = fcp_tau(np.delete(s, a_), alpha)
    out[order] = tau_sorted
    return out


def selftest_loo():
    rng = np.random.default_rng(0)
    for trial in range(300):
        n = int(rng.integers(1, 40))
        v = rng.integers(0, 8, n).astype(float) if trial % 2 else rng.random(n)
        for al in [0.005, 0.01, 0.025, 0.05, 0.1, 0.15, 0.3]:
            fast = loo_fcp(v, al)
            slow = np.array([fcp_tau(np.delete(v, i), al) for i in range(n)])
            assert np.array_equal(fast, slow), (n, al)
    return True


def pad(rms):
    Lm = max(len(r) for r in rms)
    M = np.full((len(rms), Lm), -np.inf)
    for i, r in enumerate(rms):
        M[i, :len(r)] = r
    return M


def first_cross(M, tau):
    tau = np.asarray(tau, float)
    hit = M >= (tau[:, None] if tau.ndim else tau)
    anyh = hit.any(1)
    return np.where(anyh, hit.argmax(1) + 1.0, INF)


# ---------------------------------------------------------------------------------------------- loading
def load(root, setting, folds, dets, tasknorm):
    meta = json.loads((root / "folds" / setting / "folds_meta.json").read_text())["episodes"]
    tasks = sorted({m["task"] for m in meta.values()})
    tix = {t: i for i, t in enumerate(tasks)}
    F = {}
    for f in folds:
        fx = json.loads((root / "folds" / setting / f"{f}.json").read_text())
        sp = {}
        for g in ["train", "val", "test"]:
            ids = list(fx[g])
            sp[g] = dict(ids=ids, task=np.array([meta[i]["task"] for i in ids]),
                         ti=np.array([tix[meta[i]["task"]] for i in ids]),
                         y=np.array([int(meta[i]["label"]) for i in ids]),
                         L=np.array([int(meta[i]["length"]) for i in ids], dtype=float))
        rates = np.full(len(tasks), -1.0)          # tasks absent from train: never gated
        for t in np.unique(sp["train"]["ti"]):
            rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
        F[f] = dict(split=sp, rates=rates, scores={})
    kinds = {}
    sanity = {}
    allsc = {}
    for name, dname in dets:
        if (root / "runs" / setting / folds[0] / dname).is_dir():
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
            allsc[name] = {}
        for (f, sd), d in dirs.items():
            for g, prefix in [("test", ""), ("val", "val_")]:
                sc, eps = V1._load(d, prefix)
                ids = F[f]["split"][g]["ids"]
                assert set(sc) == set(ids), (d, g)
                for e in eps:
                    m = meta[e["audit_id"]]
                    assert int(e["label"]) == int(m["label"]) and int(e["length"]) == int(m["length"]), (d, e)
                rms = [sc[i] for i in ids]
                F[f]["scores"][(name, sd)] = F[f]["scores"].get((name, sd), {})
                F[f]["scores"][(name, sd)][g] = pad(rms)
                if sd == "det":
                    for i in ids:
                        if i in allsc[name]:
                            assert np.array_equal(allsc[name][i], sc[i]), ("detector differs across folds", name, i)
                        allsc[name][i] = sc[i]
    # task-normalised training-free detectors
    tn_fb = []
    for base in tasknorm:
        if base not in allsc:
            raise ValueError(f"--tasknorm-dets {base}: must be a training-free detector in --dets")
        name = f"{base}_tasknorm"
        kinds[name] = ("det", ["det"])
        sanity[f"{name}_fold_independent_scores"] = len(allsc[base])
        for f in folds:
            sp = F[f]["split"]
            tr = sp["train"]
            missing = [i for i in tr["ids"] if i not in allsc[base]]
            assert not missing, f"{name}: train episodes without scores ({len(missing)})"
            mx = np.array([allsc[base][i][-1] for i in tr["ids"]])
            ok = tr["y"] == 0
            pooled = float(np.median(mx[ok]))
            med = np.full(len(tasks), pooled)
            nfb = 0
            for t in range(len(tasks)):
                m = ok & (tr["ti"] == t)
                if m.sum() >= MIN_N and np.median(mx[m]) > 0:
                    med[t] = np.median(mx[m])
                else:
                    nfb += 1
            if pooled <= 0:
                med[med <= 0] = 1.0
            tn_fb.append(dict(fold=f, n_tasks=len(tasks), n_fallback=nfb,
                              tasks_fallback=[tasks[t] for t in range(len(tasks)) if not ((ok & (tr["ti"] == t)).sum() >= MIN_N)]))
            F[f]["scores"][(name, "det")] = {g: F[f]["scores"][(base, "det")][g] / med[sp[g]["ti"]][:, None]
                                             for g in ["test", "val"]}
    sanity["tasknorm_fallback"] = tn_fb
    return F, kinds, tasks, sanity


# ------------------------------------------------------------------------------------------- components
class Setting:
    def __init__(self, root, setting, folds, dets, tasknorm, timer_fallback):
        self.setting, self.folds = setting, folds
        self.F, self.kinds, self.tasks, self.sanity = load(root, setting, folds, dets, tasknorm)
        self.timer_fallback = timer_fallback
        self.cache_t, self.cache_g, self.cache_p = {}, {}, {}
        self.cuts = [INF] + sorted({float(v) for f in folds for v in self.F[f]["rates"] if v >= 0}, reverse=True)

    def tg(self, f, split):
        sp = self.F[f]["split"]
        return sp["test"] if split == "test" else sp["val"]

    def gated(self, f, c):
        return np.zeros(len(self.tasks), bool) if c == INF else self.F[f]["rates"] >= c

    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
            ids = [i for i, yy in zip(sp["train"]["ids"] + sp["val"]["ids"], y) if yy == 0]
            Ls = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[y == 0]
            ts = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[y == 0]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            Q, fb = V1.calib_taus(Ls, ts, tg["task"], selfi, alpha, True, V1.q_higher)
            if self.timer_fallback == "off":
                Q = np.where(fb, INF, Q)
            self.cache_t[key] = (V1.timer_abort(tg["L"], Q), fb)
        return self.cache_t[key][0]

    def det_global(self, det, seed, alpha, f, split, gmask):
        key = (det, seed, alpha, f, split, gmask.tobytes())
        if key not in self.cache_g:
            sp = self.F[f]["split"]
            S = self.F[f]["scores"][(det, seed)]
            vlast = S["val"].max(1)
            cal = (sp["val"]["y"] == 0) & ~gmask[sp["val"]["ti"]]
            vals = vlast[cal]
            tau = fcp_tau(vals, alpha)
            if split == "test":
                a = first_cross(S["test"], tau)
            elif split == "val_in":
                a = first_cross(S["val"], tau)
            else:
                taus = np.full(len(vlast), tau)
                taus[cal] = loo_fcp(vals, alpha)
                a = first_cross(S["val"], taus)
            self.cache_g[key] = a
        return self.cache_g[key]

    def det_pertask(self, det, seed, alpha, f, split):
        key = (det, seed, alpha, f, split)
        if key not in self.cache_p:
            sp = self.F[f]["split"]
            S = self.F[f]["scores"][(det, seed)]
            vy = sp["val"]["y"]
            cal_val = S["val"].max(1)[vy == 0]
            cal_task = sp["val"]["task"][vy == 0]
            cal_ids = [i for i, y in zip(sp["val"]["ids"], vy) if y == 0]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], cal_ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            taus, fb = V1.calib_taus(cal_val, cal_task, tg["task"], selfi, alpha, True, fcp_tau)
            self.cache_p[key] = first_cross(S["test"] if split == "test" else S["val"], taus)
        return self.cache_p[key]

    def aborts(self, spec, f, split):
        """spec: dict(c, det, seed, mode, da, ta)."""
        tg = self.tg(f, split)
        a = np.full(len(tg["ids"]), INF)
        gm = self.gated(f, spec["c"])
        if spec["det"] is not None:
            if spec["mode"] == "global":
                a = np.minimum(a, self.det_global(spec["det"], spec["seed"], spec["da"], f, split, gm))
            else:
                a = np.minimum(a, self.det_pertask(spec["det"], spec["seed"], spec["da"], f, split))
        if spec["ta"] is not None:
            a = np.minimum(a, self.timer(spec["ta"], f, split))
        if spec["c"] != INF:
            a = a.copy()
            a[gm[tg["ti"]]] = 0
        return a

    def evaluate(self, spec):
        tot = {s: {} for s in SPLITS}
        for f in self.folds:
            for split in SPLITS:
                tg = self.tg(f, split)
                tot[split] = add(tot[split], counts(self.aborts(spec, f, split), tg["y"], tg["L"]))
        k = np.mean([int(((self.F[f]["rates"] >= spec["c"]) & (self.F[f]["rates"] >= 0)).sum()) if spec["c"] != INF
                     else 0 for f in self.folds])
        return tot, float(k)

    def test_episode_arrays(self, spec):
        a = np.concatenate([self.aborts(spec, f, "test") for f in self.folds])
        return a


# --------------------------------------------------------------------------------------------- grids
def grid(rule, det, seed, mode, cuts, with_gate, with_timer, with_det):
    """Yield (spec, family_alpha) for a rule family; components can be switched off (see docstring)."""
    out = []
    cs = cuts if with_gate else [INF]
    for c in cs:
        inner = []
        if with_det and with_timer:
            for a in ALPHAS:
                inner += [(a, a / 2, a / 2), (a, a, None), (a, None, a)]
            inner.append((None, None, None))
        elif with_det:
            inner = [(a, a, None) for a in ALPHAS] + ([(None, None, None)] if with_gate else [])
        elif with_timer:
            inner = [(a, None, a) for a in ALPHAS] + ([(None, None, None)] if with_gate else [])
        else:
            inner = [(None, None, None)]
        for fa, da, ta in inner:
            out.append((dict(rule=rule, c=c, det=det if da is not None else None, seed=seed, mode=mode, da=da,
                             ta=ta), fa))
    return out


def families(S, dets_all, gate_dets_pt, or_dets_pt):
    fams = [("timer", None, "det", None, False, True, False), ("task_gate", None, "det", None, True, False, False),
            ("gate+timer", None, "det", None, True, True, False)]
    for d in dets_all:
        for seed in S.kinds[d][1]:
            fams += [(f"{d}_global", d, seed, "global", False, False, True),
                     (f"gate+{d}_global", d, seed, "global", True, False, True),
                     (f"{d}_global OR timer", d, seed, "global", False, True, True),
                     (f"gate+{d}_global OR timer", d, seed, "global", True, True, True)]
            if not d.endswith("_tasknorm"):
                fams.append((f"{d}_pertask", d, seed, "pertask", False, False, True))
                if d in gate_dets_pt:
                    fams.append((f"gate+{d}_pertask", d, seed, "pertask", True, False, True))
                if d in or_dets_pt:
                    fams.append((f"{d}_pertask OR timer", d, seed, "pertask", False, True, True))
    return fams


def parts_of(rule):
    """Plain parts contained in a combined family (for the nesting check)."""
    p = []
    base = rule[5:] if rule.startswith("gate+") else rule
    if rule.startswith("gate+"):
        p.append("task_gate")
    if base.endswith(" OR timer"):
        p += ["timer", base[:-9]]
    elif base != rule:
        p.append(base)
    return [x for x in p if x != rule]


def select2(rows, B, vs):
    """Per (setting, rule, seed): val loss <= B, max val failure time saved; ties: lower val loss, smaller alpha,
    fewer gated tasks, fewer active components."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["setting"], r["rule"], r["seed"])].append(r)
    out = {}
    for key, rs in groups.items():
        feas = [r for r in rs if r[f"{vs}_succ_lost"] <= B + 1e-12]
        out[key] = min(feas, key=lambda r: (-r[f"{vs}_fail_saved"], r[f"{vs}_succ_lost"],
                                            r["alpha"] if r["alpha"] != "" else 0.0, r["k_mean"],
                                            (r["det_alpha"] != "") + (r["timer_alpha"] != ""))) if feas else None
    return out


# ---------------------------------------------------------------------------------------------- per setting
def run_setting(args):
    root, setting, folds, dets, tasknorm, gate_pt, or_pt, timer_fb = args
    S = Setting(root, setting, folds, dets, tasknorm, timer_fb)
    dets_all = [n for n, _ in dets] + [f"{b}_tasknorm" for b in tasknorm]
    rows, specs = [], {}
    for rule, det, seed, mode, wg, wt, wd in families(S, dets_all, gate_pt, or_pt):
        for spec, fa in grid(rule, det, seed, mode, S.cuts, wg, wt, wd):
            tot, k = S.evaluate(spec)
            r = dict(setting=setting, rule=rule, seed=seed, alpha="" if fa is None else fa,
                     c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=k,
                     det_alpha="" if spec["da"] is None else spec["da"],
                     timer_alpha="" if spec["ta"] is None else spec["ta"])
            for split in SPLITS:
                for kk, v in ratios(tot[split]).items():
                    r[f"{split}_{kk}"] = v
                for kk, v in tot[split].items():
                    r[f"{split}_{kk}"] = v
            specs[len(rows)] = spec
            r["_i"] = len(rows)
            rows.append(r)
    # references
    refs = {}
    for nm in ["never", "oracle_start"]:
        tot = {s: {} for s in SPLITS}
        for f in folds:
            for split in SPLITS:
                tg = S.tg(f, split)
                a = np.full(len(tg["ids"]), INF) if nm == "never" else np.where(tg["y"] == 1, 0.0, INF)
                tot[split] = add(tot[split], counts(a, tg["y"], tg["L"]))
        refs[nm] = ratios(tot["test"])
    # selection
    sel = {}
    for B in BUDGETS:
        for vs in ["val_loo", "val_in"]:
            for key, r in select2(rows, B, vs).items():
                sel[(B, vs) + key] = r
    # nesting check
    nest = []
    for (B, vs, s_, rule, seed), r in sel.items():
        if vs != "val_loo":
            continue
        for p in parts_of(rule):
            pr = sel.get((B, vs, s_, p, seed)) or sel.get((B, vs, s_, p, "det"))
            if (B, vs, s_, p, seed) not in sel and (B, vs, s_, p, "det") not in sel:
                continue
            v_c = r["val_loo_fail_saved"] if r else 0.0
            v_p = pr["val_loo_fail_saved"] if pr else 0.0
            if v_c < v_p - 1e-12:
                nest.append(dict(budget=B, rule=rule, seed=seed, part=p, combo=v_c, part_val=v_p))
    # timer sanity (iv) + fallback counts
    viol, tfb = 0, []
    nab = 0
    for f in folds:
        sp = S.F[f]["split"]
        y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
        Ls = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[y == 0]
        ts = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[y == 0]
        mins = {g: Ls[ts == g].min() for g in np.unique(ts)}
        nsucc = Counter(ts.tolist())
        tt = np.unique(sp["test"]["task"])
        tfb.append(dict(fold=f, n_tasks=len(tt), n_timer_off=int(sum(nsucc.get(t, 0) < MIN_N for t in tt)),
                        tasks_off=[t for t in tt if nsucc.get(t, 0) < MIN_N]))
        for al in ALPHAS + [a / 2 for a in ALPHAS]:
            a = S.timer(al, f, "test")
            te = sp["test"]
            nab += int((a < INF).sum())
            viol += int(sum(1 for g, ai in zip(te["task"], a) if ai < INF and (g not in mins or ai <= mins[g])))
    sanity = dict(S.sanity, timer_violations=viol, timer_aborts=nab, timer_fallback=tfb, nesting_violations=nest,
                  refs=refs, cuts=len(S.cuts))
    # gate-all check
    gall = [r for r in rows if r["rule"] == "task_gate" and r["c"] != "off"]
    sanity["gate_all"] = min(((float(r["c"]), r["test_succ_lost"], r["test_fail_saved"], r["k_mean"]) for r in gall))
    # bootstrap
    boot = bootstrap(S, rows, specs, sel)
    # counts
    sp0 = S.F[folds[0]]["split"]
    yall = np.concatenate([sp0[g]["y"] for g in ["train", "val", "test"]])
    Lall = np.concatenate([sp0[g]["L"] for g in ["train", "val", "test"]])
    cnt = dict(n_episodes=int(len(yall)), n_fail=int(yall.sum()), n_tasks=len(S.tasks),
               mean_len_succ=float(Lall[yall == 0].mean()), mean_len_fail=float(Lall[yall == 1].mean()),
               fail_time_share=float(Lall[yall == 1].sum() / Lall.sum()), n_cuts=len(S.cuts))
    for r in rows:
        r.pop("_i", None)
    sel_out = {k: ({kk: v for kk, v in r.items() if kk != "_i"} if r else None) for k, r in sel.items()}
    return dict(setting=setting, rows=rows, sel=sel_out, sanity=sanity, boot=boot, counts=cnt)


def bootstrap(S, rows, specs, sel):
    folds = S.folds
    y = np.concatenate([S.F[f]["split"]["test"]["y"] for f in folds])
    L = np.concatenate([S.F[f]["split"]["test"]["L"] for f in folds])
    ti = np.concatenate([S.F[f]["split"]["test"]["ti"] for f in folds])
    N = len(y)
    rng = np.random.default_rng(BOOT_SEED)
    Ws = np.zeros((N_BOOT, N), np.float32)
    for lab in (0, 1):
        idx = np.nonzero(y == lab)[0]
        draws = rng.integers(0, len(idx), (N_BOOT, len(idx)))
        for b in range(N_BOOT):
            Ws[b] += np.bincount(idx[draws[b]], minlength=N).astype(np.float32)
    nt = len(S.tasks)
    present = np.unique(ti)
    td = rng.integers(0, len(present), (N_BOOT, len(present)))
    Wt = np.zeros((N_BOOT, N), np.float32)
    for b in range(N_BOOT):
        tw = np.bincount(present[td[b]], minlength=nt).astype(np.float32)
        Wt[b] = tw[ti]
    ok, fl = (y == 0).astype(np.float64), (y == 1).astype(np.float64)

    def ep_stats(a):
        lost = ((a <= L) & (y == 0)).astype(np.float64)
        saved = np.where(y == 1, L - np.minimum(a, L), 0.0)
        return lost, saved

    def stats(W, lost, saved):
        with np.errstate(invalid="ignore", divide="ignore"):
            return (W @ saved) / (W @ (L * fl)), (W @ lost) / (W @ ok)

    out = []
    for B in BUDGETS:
        for r1, r2 in PAIRS:
            res = dict(budget=B, pair=f"{r1} - {r2}")
            per = {}
            for rule in (r1, r2):
                seeds = sorted({k[4] for k in sel if k[:4] == (B, "val_loo", S.setting, rule)})
                if not seeds:
                    break
                per[rule] = {}
                for sd in seeds:
                    r = sel[(B, "val_loo", S.setting, rule, sd)]
                    a = S.test_episode_arrays(specs[r["_i"]]) if r else np.full(N, INF)
                    per[rule][sd] = ep_stats(a)
            if len(per) < 2:
                continue

            def seedlist(rule):
                return sorted(per[rule], key=str)

            def point(rule, sd):
                lost, saved = per[rule][sd]
                return saved.sum() / (L * fl).sum(), lost.sum() / ok.sum()

            s1, s2 = seedlist(r1), seedlist(r2)
            s0_1 = "seed0" if "seed0" in per[r1] else s1[0]
            s0_2 = "seed0" if "seed0" in per[r2] else s2[0]
            p1 = np.mean([point(r1, s) for s in s1], axis=0)
            p2 = np.mean([point(r2, s) for s in s2], axis=0)
            q1, q2 = point(r1, s0_1), point(r2, s0_2)
            res.update(saved_1=p1[0], lost_1=p1[1], saved_2=p2[0], lost_2=p2[1], d_saved=p1[0] - p2[0],
                       d_lost=p1[1] - p2[1], d_saved_seed0=q1[0] - q2[0], d_lost_seed0=q1[1] - q2[1],
                       n_seeds_1=len(s1), n_seeds_2=len(s2))
            for wname, W in [("strat", Ws), ("task", Wt)]:
                st = {}
                for rule, sl in [(r1, s1), (r2, s2)]:
                    st[rule] = {sd: stats(W, *per[rule][sd]) for sd in sl}
                ds0 = st[r1][s0_1][0] - st[r2][s0_2][0]
                dl0 = st[r1][s0_1][1] - st[r2][s0_2][1]
                dsm = np.mean([st[r1][s][0] for s in s1], 0) - np.mean([st[r2][s][0] for s in s2], 0)
                dlm = np.mean([st[r1][s][1] for s in s1], 0) - np.mean([st[r2][s][1] for s in s2], 0)
                for nm, v in [("saved_seed0", ds0), ("lost_seed0", dl0), ("saved_mean", dsm), ("lost_mean", dlm)]:
                    v = v[np.isfinite(v)]
                    res[f"{wname}_{nm}_lo"] = float(np.percentile(v, 2.5))
                    res[f"{wname}_{nm}_hi"] = float(np.percentile(v, 97.5))
                    res[f"{wname}_{nm}_nvalid"] = int(len(v))
            res["setting"] = S.setting
            out.append(res)
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/audit_CV")
    ap.add_argument("--out", default="results/opvalue")
    ap.add_argument("--settings", nargs="+", default=V1.SETTINGS)
    ap.add_argument("--fold-prefix", default="seen")
    ap.add_argument("--dets", nargs="+", default=["full", "feat_only", "stac_cumsum"])
    ap.add_argument("--tasknorm-dets", nargs="*", default=["stac_cumsum"])
    ap.add_argument("--gate-dets", nargs="*", default=["stac_cumsum", "feat_only"], help="v1 gate+<det>_pertask")
    ap.add_argument("--or-dets", nargs="*", default=["stac_cumsum", "feat_only"], help="v1 <det>_pertask OR timer")
    ap.add_argument("--timer-fallback", choices=["off", "pooled"], default="off")
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--check", default="pi0_libero:stac_cumsum:0.15")
    a = ap.parse_args()
    assert selftest_loo()
    root = RUN / a.root if not Path(a.root).is_absolute() else Path(a.root)
    out = RUN / a.out if not Path(a.out).is_absolute() else Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dets = V1.parse_dets(a.dets)
    jobs = []
    for s in a.settings:
        folds = sorted((p.stem for p in (root / "folds" / s).glob(f"{a.fold_prefix}_*.json")),
                       key=lambda x: int(x.split("_")[-1]))
        jobs.append((root, s, folds, dets, a.tasknorm_dets, set(a.gate_dets), set(a.or_dets), a.timer_fallback))
    with Pool(max(1, min(a.procs, 2))) as pool:
        res = pool.map(run_setting, jobs)
    R = {x["setting"]: x for x in res}
    rows = [r for x in res for r in x["rows"]]
    fields = list(rows[0])
    with (out / "frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    sel_rows = []
    for x in res:
        for (B, vs, s_, rule, seed), r in x["sel"].items():
            row = dict(setting=s_, rule=rule, seed=seed, budget=B, val_split=vs, feasible=r is not None,
                       params=pstr(r))
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                row[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                row[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            sel_rows.append(row)
    with (out / "selected.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sel_rows[0]))
        w.writeheader()
        w.writerows(sel_rows)
    boot = [b for x in res for b in x["boot"]]
    with (out / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(boot[0]))
        w.writeheader()
        w.writerows(boot)
    chk = None
    if a.check:
        from opv_check import independent_cell
        cs, cd, ca = a.check.split(":")
        if cs in R:
            fl = jobs[[j[1] for j in jobs].index(cs)][2]
            ind = independent_cell(root, cs, cd, float(ca), folds=tuple(fl))
            mine = [r for r in R[cs]["rows"] if r["rule"] == f"{cd}_global" and r["alpha"] == float(ca)][0]
            chk = dict(cell=a.check, independent=ind, analysis_n_succ_lost=mine["test_n_succ_lost"],
                       analysis_fail_time_saved=mine["test_fail_time_saved"],
                       match=ind["n_succ_lost"] == mine["test_n_succ_lost"]
                       and abs(ind["fail_time_saved"] - mine["test_fail_time_saved"]) < 1e-9)
    json.dump(dict(sanity={s: R[s]["sanity"] for s in R}, counts={s: R[s]["counts"] for s in R}, check_iii=chk,
                   args=vars(a)), (out / "sanity.json").open("w"), indent=1, default=str)
    write_summary(out, a, R, rows, chk, [n for n, _ in dets] + [f"{b}_tasknorm" for b in a.tasknorm_dets])
    print(f"rows {len(rows)}; bootstrap rows {len(boot)}; wrote {out}")


def pstr(r):
    if r is None:
        return "none feasible"
    p = []
    if r["c"] not in ("", "off"):
        p.append(f"gate c={r['c']} (k={r['k_mean']:.1f})")
    if r["det_alpha"] != "":
        p.append(f"det a={r['det_alpha']:g}")
    if r["timer_alpha"] != "":
        p.append(f"timer a={r['timer_alpha']:g}")
    return " + ".join(p) if p else "nothing (never)"


def write_summary(out, a, R, rows, chk, dets_all):
    settings = list(R)
    fmt = V1.fmt
    main_rules = ["timer", "task_gate", "gate+timer"]
    for d in dets_all:
        main_rules += [f"{d}_global", f"gate+{d}_global", f"{d}_global OR timer", f"gate+{d}_global OR timer"]
    v1_rules = []
    for d in [n for n in dets_all if not n.endswith("_tasknorm")]:
        v1_rules += [f"{d}_pertask"] + ([f"gate+{d}_pertask"] if d in a.gate_dets else []) + \
            ([f"{d}_pertask OR timer"] if d in a.or_dets else [])
    rules = main_rules + v1_rules

    def sel(s, rule, B, vs="val_loo"):
        return [r for (BB, v, ss, rr, sd), r in sorted(R[s]["sel"].items(), key=lambda kv: str(kv[0][4]))
                if BB == B and v == vs and rr == rule]

    def vals(s, rule, B, key, vs="val_loo"):
        return [(r[f"test_{key}"] if r else 0.0) for r in sel(s, rule, B, vs)]

    def ninf(s, rule, B, vs="val_loo"):
        rs = sel(s, rule, B, vs)
        k = sum(r is None for r in rs)
        return "all" if rs and k == len(rs) else k

    def xcell(s, rule, B, vs="val_loo"):
        sv = vals(s, rule, B, "fail_saved", vs)
        if not sv:
            return "n/a"
        n = ninf(s, rule, B, vs)
        if n == "all":
            return "never*"
        if all(r is not None and pstr(r) == "nothing (never)" for r in sel(s, rule, B, vs)):
            return "off° (0 / 0)"
        return f"{fmt(sv)} ({fmt(vals(s, rule, B, 'succ_lost', vs))})" + (f" †{n}" if n else "")

    def env(s, rule):
        pts = defaultdict(list)
        for r in R[s]["rows"]:
            if r["rule"] == rule:
                pts[(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append((r["test_succ_lost"], r["test_fail_saved"]))
        P = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in pts.values()]
        return V1.envelope_area(P) if P else float("nan"), P

    L = ["# Experiment H v2: operational value, global-threshold combinations (seen protocol)", "",
         f"Root `{a.root}`; folds `{a.fold_prefix}_*`; detectors {', '.join(dets_all)}; timer fallback "
         f"**{a.timer_fallback}** (task with < 5 train+val successes: timer off). Script `scripts/opv_analysis2.py` "
         "(definitions in its docstring); v1 results in `summary_v1.md`. Test numbers in %, sums over the 5 folds; "
         "parameters chosen on val (leave-one-out for calibration successes) at budget B, then evaluated on test. "
         "Probes: mean ± sd over 3 seeds. Combined families contain their parts (each component can be off; in "
         "`X OR timer` the alpha is split evenly when both are on, otherwise the active component gets the whole "
         "alpha). `gate+<det>_global`: tau calibrated on the val successes of the non-gated tasks. "
         "`never*`: no parameter meets the budget on val; `†k`: k seeds infeasible (counted as 0 / 0); `off°`: the "
         "val-selected point of a combined family is 'all components off' (every active setting exceeds the budget "
         "on val).", ""]
    L += ["## Counts", "", "| setting | episodes | failures | tasks | mean len success | mean len failure | failure share of robot time | gate cuts |",
          "|---|---|---|---|---|---|---|---|"]
    for s in settings:
        c = R[s]["counts"]
        L.append(f"| {s} | {c['n_episodes']} | {c['n_fail']} ({100*c['n_fail']/c['n_episodes']:.1f} %) | {c['n_tasks']} | "
                 f"{c['mean_len_succ']:.1f} | {c['mean_len_fail']:.1f} | {100*c['fail_time_share']:.1f} % | {c['n_cuts']} |")
    L.append("")

    # H4 decomposition
    L += ["## H4: decomposition at the 10 % budget (test failure time saved %, realised test successes lost % in parentheses)", "",
          "AUC20 = mean over loss levels 0-20 % of the best test failure time saved at test loss <= x, over the "
          "family's whole grid (test-selected envelope: OPTIMISTIC, for comparison of families only).", "",
          "| row | rule | " + " | ".join(settings) + " |", "|---|---|" + "---|" * len(settings)]
    dec_rows = []
    for lab, rule in DECOMP:
        L.append(f"| {lab} | `{rule}` | " + " | ".join(xcell(s, rule, 0.10) for s in settings) + " |")
        for s in settings:
            sv, lv = vals(s, rule, 0.10, "fail_saved"), vals(s, rule, 0.10, "succ_lost")
            dec_rows.append(dict(row=lab, rule=rule, setting=s, saved_mean=np.mean(sv) if sv else float("nan"),
                                 saved_sd=np.std(sv, ddof=1) if len(sv) > 1 else 0.0,
                                 lost_mean=np.mean(lv) if lv else float("nan"),
                                 lost_sd=np.std(lv, ddof=1) if len(lv) > 1 else 0.0,
                                 saved5_mean=np.mean(vals(s, rule, 0.05, "fail_saved")) if sv else float("nan"),
                                 lost5_mean=np.mean(vals(s, rule, 0.05, "succ_lost")) if sv else float("nan"),
                                 auc20=env(s, rule)[0], n_infeasible=ninf(s, rule, 0.10)))
    L += ["", "Same rows, 5 % budget:", "", "| row | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for lab, rule in DECOMP:
        L.append(f"| {lab} | " + " | ".join(xcell(s, rule, 0.05) for s in settings) + " |")
    L += ["", "Same rows, AUC20 (optimistic):", "", "| row | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for lab, rule in DECOMP:
        L.append(f"| {lab} | " + " | ".join(f"{100*env(s, rule)[0]:.1f}" for s in settings) + " |")
    L.append("")
    with (out / "decomposition.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dec_rows[0]))
        w.writeheader()
        w.writerows(dec_rows)

    # H3 bootstrap
    L += ["## H3: paired bootstrap of differences (selected parameters fixed; 2,000 resamples)", "",
          "Δ saved / Δ lost = rule 1 minus rule 2, percentage points of test failure time saved / test successes lost "
          "(the two rules are NOT at the same realised loss: read Δ saved together with Δ lost). Point = mean over "
          "seeds of per-seed values; intervals: 95 % percentile, `strat` = episodes resampled within outcome, `task` "
          "= task-cluster; `mean` = mean over seeds of per-seed statistics on common resamples, `s0` = seed 0 only.", ""]
    for B in BUDGETS:
        L += [f"### Budget {B:.0%}", "", "| setting | pair | Δ saved | strat mean | task mean | strat s0 | task s0 | Δ lost | strat mean | task mean |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for s in settings:
            for b in R[s]["boot"]:
                if b["budget"] != B:
                    continue
                iv = lambda k: f"[{100*b[k+'_lo']:+.1f}, {100*b[k+'_hi']:+.1f}]"  # noqa: E731
                L.append(f"| {s} | {b['pair']} | {100*b['d_saved']:+.1f} | {iv('strat_saved_mean')} | {iv('task_saved_mean')} | "
                         f"{iv('strat_saved_seed0')} | {iv('task_saved_seed0')} | {100*b['d_lost']:+.1f} | "
                         f"{iv('strat_lost_mean')} | {iv('task_lost_mean')} |")
        L.append("")

    # best combination
    combos = ["gate+timer"] + [r for r in main_rules if ("gate+" in r or " OR " in r) and r != "gate+timer"]
    L += ["## Best combination per setting", "",
          "Among the combined families (gate+timer and the H1 global combinations): highest honest test failure "
          "time saved at the 10 % budget (seed mean), and highest AUC20 (optimistic).", "",
          "| setting | best at 10 % (saved / lost) | runner-up | best AUC20 | runner-up |", "|---|---|---|---|---|"]
    best = {}
    for s in settings:
        h = sorted(((np.mean(vals(s, r, 0.10, "fail_saved")), r) for r in combos if vals(s, r, 0.10, "fail_saved")), reverse=True)
        e = sorted(((env(s, r)[0], r) for r in combos), reverse=True)
        best[s] = (h, e)
        f2 = lambda x: f"{x[1]} ({100*x[0]:.1f} / {100*np.mean(vals(s, x[1], 0.10, 'succ_lost')):.1f})"  # noqa: E731
        L.append(f"| {s} | {f2(h[0])} | {f2(h[1])} | {e[0][1]} ({100*e[0][0]:.1f}) | {e[1][1]} ({100*e[1][0]:.1f}) |")
    L.append("")
    json.dump({s: dict(best10=[r for _, r in best[s][0][:3]], best_auc=[r for _, r in best[s][1][:3]]) for s in settings},
              (out / "best_combo.json").open("w"), indent=1)

    # full tables
    L += ["## Cross-setting tables (all rules)", "", "### 10 % budget", "", "| rule | " + " | ".join(settings) + " |",
          "|---|" + "---|" * len(settings)]
    for rule in rules:
        L.append(f"| {rule}{' (v1)' if rule in v1_rules else ''} | " + " | ".join(xcell(s, rule, 0.10) for s in settings) + " |")
    L += ["", "### 5 % budget", "", "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for rule in rules:
        L.append(f"| {rule}{' (v1)' if rule in v1_rules else ''} | " + " | ".join(xcell(s, rule, 0.05) for s in settings) + " |")
    L += ["", "### Sensitivity: in-sample val selection, 10 % budget", "", "| rule | " + " | ".join(settings) + " |",
          "|---|" + "---|" * len(settings)]
    for rule in main_rules:
        L.append(f"| {rule} | " + " | ".join(xcell(s, rule, 0.10, "val_in") for s in settings) + " |")
    L += ["", "### AUC20 (optimistic)", "", "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for rule in rules:
        L.append(f"| {rule} | " + " | ".join(f"{100*env(s, rule)[0]:.1f}" for s in settings) + " |")
    L.append("")
    for s in settings:
        L += [f"## {s}: per-rule detail (test %, val-selected)", "",
              "| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for rule in rules:
            cells = []
            for B in BUDGETS:
                n = ninf(s, rule, B)
                for key in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                    c = fmt(vals(s, rule, B, key))
                    cells.append("never*" if n == "all" else c + (f" †{n}" if n else ""))
            p = " / ".join("; ".join(pstr(r) for r in sel(s, rule, B)) for B in BUDGETS)
            L.append(f"| {rule} | " + " | ".join(cells) + f" | {p} |")
        L.append("")

    # realised vs budget
    L += ["## Realised test loss far above budget (> 1.5 x B) at chosen points", ""]
    fl = []
    for s in settings:
        for (B, vs, ss, rule, sd), r in R[s]["sel"].items():
            if vs == "val_loo" and r and r["test_succ_lost"] > 1.5 * B and rule in rules:
                fl.append(f"- {s} / {rule} / {sd} / B={B:.0%}: test {100*r['test_succ_lost']:.1f} % (val "
                          f"{100*r['val_loo_succ_lost']:.1f} %), {pstr(r)}")
    L += fl or ["none"]
    L.append("")

    # sanity
    L += ["## Sanity checks", ""]
    for s in settings:
        sn = R[s]["sanity"]
        ga = sn["gate_all"]
        tfb = sn["timer_fallback"]
        L.append(f"- {s}: (i) never {100*sn['refs']['never']['succ_lost']:.1f} / {100*sn['refs']['never']['fail_saved']:.1f}, "
                 f"oracle_start {100*sn['refs']['oracle_start']['succ_lost']:.1f} / {100*sn['refs']['oracle_start']['fail_saved']:.1f}. "
                 f"(ii) task_gate at c = {ga[0]:g} (k = {ga[3]:.1f}): {100*ga[1]:.1f} / {100*ga[2]:.1f}. "
                 f"(iv) timer aborts at or before the task's shortest train+val success: {sn['timer_violations']} of "
                 f"{sn['timer_aborts']} timer aborts (14 alphas incl. halves, 5 folds); timer off for "
                 f"{sum(x['n_timer_off'] for x in tfb)} task x folds ({', '.join(sorted({t for x in tfb for t in x['tasks_off']})) or 'none'}). "
                 f"Nesting (combination never worse on val than its parts): {len(sn['nesting_violations'])} violations. "
                 f"STAC task-norm: pooled-median fallback for "
                 f"{sum(x['n_fallback'] for x in sn['tasknorm_fallback'])} of {sum(x['n_tasks'] for x in sn['tasknorm_fallback'])} task x folds; "
                 f"STAC scores identical across folds for all {sn.get('stac_cumsum_tasknorm_fold_independent_scores', 'n/a')} episodes.")
    if chk:
        L.append(f"- (iii) `{chk['cell']}` independent: {chk['independent']['n_succ_lost']} successes lost, "
                 f"{chk['independent']['fail_time_saved']:.0f} failure calls saved; analysis "
                 f"{chk['analysis_n_succ_lost']}, {chk['analysis_fail_time_saved']:.0f}; match = {chk['match']}.")
    L.append("- Leave-one-out conformal thresholds: fast exact implementation checked against brute force "
             "(300 random arrays x 7 alphas, exact equality) at start-up.")
    L += ["", "## Files", "", "`frontier.csv` (every grid point; det_alpha / timer_alpha empty = component off; c = off: no "
          "gate), `selected.csv`, `bootstrap.csv`, `decomposition.csv`, `best_combo.json`, `sanity.json`, figures in "
          "`fig/` (`scripts/opv_plot2.py`). v1 files: `*_v1.*`.", ""]
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
