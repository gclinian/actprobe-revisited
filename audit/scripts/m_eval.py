"""[exp-M0] Full evaluation of the PROMOTED variants on the cross-validation TEST folds of the audit (results/audit_CV).

Guard (refuses unless all hold): results/method/PROMOTED.txt (written by the lead) names the item in its first
column; for a variant: results/method/configs/<name>.json equals the registry description and is committed; for a
decision rule `rule_rc+<variant>`: the variant passes the same check and src/method/rule_rc.py is committed;
everything under src/method/ is committed and unchanged (read-only git ls-files / diff / status).

Protocol (decided before any test number was seen; README section "Full evaluation"):
* Per setting, protocol and fold of results/audit_CV/folds: the variant is FITTED ON THE FOLD'S TRAIN SPLIT (its
  internal selection by nested splits inside it); the fold's VALIDATION split is used exactly as ActProbe used it --
  it never enters the fit; it serves the calibration / parameter choice of every alarm and decision rule (the same
  way for every row); the TEST split is scored once. (ActProbe was fitted on the same train split and selected its
  checkpoint on the validation split.) Seeds 0-2: the variant's random seeds are offset by 1000 * seed
  (ctx.k = fold index + 1000 * seed). Scores saved per (variant, setting, fold, seed) -> resume without refitting.
* Reference scores: saved test / validation scores of ActProbe (full, 3 seeds), action-only (feat_only), STAC-Single
  (stac_cumsum), lookup table (task_prior), read through src/method/data.load_saved (all runs valid: GPU-1 re-runs or
  GPU-1 / CPU originals; provenance recorded).
* AUROCs (cv_lib definitions, pairs within a fold, folds aggregated by pairs): paper metric (pooled / all / q .25) of
  the composed score (seen: Beta-binomial task prior from train + Platt evidence; unseen: kernel prior in
  instruction space) and of the evidence alone; same-task still-running AUROC q .25 / .50 of the evidence. Seed mean
  (mean of per-seed AUROCs) and seed ensemble (per-step mean of the three seeds' scores). Probe references are
  tie-snapped within task as in the audit.
* Alarms at alpha = 0.15: window max q .25; (a) one global conformal threshold fcp_tau of the validation successes
  (as ActProbe / cv_alarms); (b) per-task thresholds from the task's validation successes (>= 5, else the global
  one; held-out scores, the model never saw them); per-task false-alarm rate pooled over the folds of the view,
  sd and max over tasks with >= 5 test successes.
* Decision value: opv v2 rules, parameters chosen on the validation splits (leave-one-out for calibration
  successes), one parameter set per setting over all folds, evaluated on test, budgets 10 / 5 %:
  ActProbe alone (`full_global`), gate + timer, gate + timer + {ActProbe, STAC-Single, variant} alarm, and rule_rc
  (time-dependent threshold z_t + b t / m_g >= a, b in rule_rc.BETAS; z = evidence centred / scaled per fold by the
  median / IQR of that fold's VALIDATION scores -- label-free, no test statistic). Two selection modes for every
  row: `plain` (validation loss <= budget, as results/opvalue) and `crc` ((k + 1) / (n + 1) <= budget on the
  summed validation counts). Unseen protocol: no gate, one pooled timer from the train successes.
* Bootstrap: 2,000 draws, (a) episodes resampled within outcome, (b) task clusters; paired; per cell and for the
  means (draws of different cells combined per draw index). Views: all test folds; the locked folds only (seen_4,
  unseen_4); the other folds. Decision parameters are chosen once (all folds' validation data) and evaluated per view.
Usage:  python -B scripts/m_eval.py [--procs 6]                      (the promoted items)
        python -B scripts/m_eval.py --selftest-dev [--settings ...]   (code check on DEVELOPMENT data only: roles
                train = the fold's train split, val / test = halves A / B of the fold's VALIDATION split (on unseen folds
                the validation split is not task-disjoint: code check only); references from SAVED VALIDATION scores;
                no guard, no test-fold read; output scratch/m0/eval_selftest/)
Out:    results/method/eval/{<item>_cells.csv, rules.csv, means.csv, m_eval_report.md, metrics.json}
"""
import argparse
import csv
import json
import math
import os
import pickle
import subprocess
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data as D  # noqa: E402
from method import metrics as M  # noqa: E402
from method import rule_rc as RC  # noqa: E402
from method import variants as VR  # noqa: E402
from method.variants.base import Ctx  # noqa: E402

CL, A2, V1 = M.CL, M.A2, M.V1
INF = math.inf
SEEDS = [0, 1, 2]
N_BOOT = 2000
BOOT_SEED = 20261127
BUDGETS = (0.10, 0.05)
MODES = ("plain", "crc")
LOCKED = {"seen": "seen_4", "unseen": "unseen_4"}
NINE = [(b, p) for b in D.SETTINGS for p in D.PROTOCOLS if not (b == "pi05_robocasa_multistage" and p == "unseen")]
REFS = {"actprobe": ("full", True), "action_only": ("feat_only", True), "stac": ("stac_cumsum", False),
        "lookup": ("task_prior", False)}
OUT = RUN / "results/method/eval"
SCORES = RUN / "scratch/m0/eval_scores"


# ------------------------------------------------------------------------------------------------- guard
def git(*args):
    return subprocess.run(["git", *args], cwd=RUN, capture_output=True, text=True)


def guard():
    prom = RUN / "results/method/PROMOTED.txt"
    if not prom.exists():
        sys.exit("REFUSED: results/method/PROMOTED.txt does not exist")
    items = [ln.split("\t")[0].strip() for ln in prom.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    if not items:
        sys.exit("REFUSED: PROMOTED.txt names nothing")
    variants, rules = [], []
    for it in items:
        if it.startswith("rule_rc+"):
            rules.append(it)
            base = it.split("+", 1)[1]
            if base not in variants:
                variants.append(base)
        else:
            variants.append(it)
    paths = [Path("src/method")]
    for v in variants:
        if v not in VR.R:
            sys.exit(f"REFUSED: {v} is not a registry variant")
        cfg = RUN / "results/method/configs" / f"{v}.json"
        if not cfg.exists() or json.loads(cfg.read_text()) != json.loads(json.dumps(VR.describe(v), default=str)):
            sys.exit(f"REFUSED: {cfg} missing or different from the registry entry")
        paths.append(cfg.relative_to(RUN))
    for p in paths:
        if git("ls-files", "--error-unmatch", str(p)).returncode != 0:
            sys.exit(f"REFUSED: {p} is not tracked by git")
        if git("diff", "--quiet", "HEAD", "--", str(p)).returncode != 0:
            sys.exit(f"REFUSED: {p} differs from the committed version")
    st = git("status", "--porcelain", "--", "src/method").stdout.strip()
    if st:
        sys.exit(f"REFUSED: uncommitted files under src/method:\n{st}")
    return git("rev-parse", "--short", "HEAD").stdout.strip(), variants, rules, items


# ------------------------------------------------------------------------------------------------- roles
def roles(b, fold, selftest):
    if selftest:                       # development data only: the fold's validation split cut into halves A / B
        fx = D.read_fold(b, fold)
        E = D.cache(b)["episodes"]
        A, B = D._halves(fx["val"], {i: E[i]["task_id"] for i in fx["val"]}, {i: E[i]["label"] for i in fx["val"]},
                         D.HALF_SEED + 7 + int(fold.split("_")[1]) + 50 * fold.startswith("unseen"))
        return dict(train=list(fx["train"]), val=A, test=B)
    fx = D.read_fold(b, fold)
    return dict(train=list(fx["train"]), val=list(fx["val"]), test=list(fx["test"]))


def strip(e):
    return {k: v for k, v in e.items() if k != "label"}


def score_path(tag, v, b, fold, seed):
    return SCORES / tag / v / b / f"{fold}_s{seed}.pkl"


def fit_job(args):
    tag, v, b, fold, seed, selftest = args
    p = score_path(tag, v, b, fold, seed)
    if p.exists():
        return (v, b, fold, seed, "exists", 0.0)
    R = roles(b, fold, selftest)
    t0 = time.process_time()
    ctx = Ctx(b, fold, dict(fit=R["train"], dev=R["val"] + R["test"]), D)
    ctx.k = int(fold.split("_")[1]) + 1000 * seed
    m = VR.make(v)
    m.fit(ctx, D.episodes(b, R["train"]))
    out = {}
    for g in ("val", "test"):
        eps = [strip(e) for e in D.episodes(b, R[g])]
        out[g] = {e["audit_id"]: (np.asarray(s, np.float64), np.asarray(ev, np.float64))
                  for e, (s, ev) in zip(eps, m.score(ctx, eps))}
    info = {a: getattr(m, a) for a in ("n_trees", "lam", "chosen") if hasattr(m, a)}
    if hasattr(m, "w") and isinstance(m.w, np.ndarray):
        info["weights"] = m.w.tolist()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(dict(scores=out, info=info, cpu=time.process_time() - t0), f, protocol=4)
    tmp.replace(p)
    return (v, b, fold, seed, "fitted", time.process_time() - t0)


# ------------------------------------------------------------------------------------------- score access
def var_scores(tag, v, b, fold, seed):
    with open(score_path(tag, v, b, fold, seed), "rb") as f:
        return pickle.load(f)["scores"]


def ref_scores(b, fold, det, seed, R, selftest):
    """{'val': {id: (s, s)}, 'test': {...}}, provenance list. selftest: val and test roles both from the SAVED
    VALIDATION scores (dev halves A / B are parts of the fold's validation split)."""
    out, provs = {}, []
    if selftest:
        sc, eps, p = D.load_saved(b, fold, det, seed, "val")
        m = {e["audit_id"]: (s, s) for e, s in zip(eps, sc)}
        return {g: {i: m[i] for i in R[g]} for g in ("val", "test")}, p
    for g in ("val", "test"):
        sc, eps, p = D.load_saved(b, fold, det, seed, g)
        out[g] = {e["audit_id"]: (s, s) for e, s in zip(eps, sc)}
        provs += p
    return out, provs


def ens(per_seed):
    """per-step mean over seeds of {g: {id: (s, e)}}."""
    out = {}
    for g in ("val", "test"):
        ids = per_seed[0][g].keys()
        out[g] = {i: (np.mean([d[g][i][0] for d in per_seed], 0), np.mean([d[g][i][1] for d in per_seed], 0)) for i in ids}
    return out


# ------------------------------------------------------------------------------------------------ metrics
def rec(b, ids):
    E = D.cache(b)["episodes"]
    return [dict(audit_id=i, task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in ids]


def aurocs(b, per_fold, R, folds, snap):
    us, ue = [], []
    for f in folds:
        ids = R[f]["test"]
        eps = rec(b, ids)
        us.append(([per_fold[f]["test"][i][0] for i in ids], eps))
        ue.append(([per_fold[f]["test"][i][1] for i in ids], eps))
    a_s = M.auroc_units(us, b, snap=snap)
    a_e = M.auroc_units(ue, b, snap=snap)
    return dict(paper=100 * a_s["paper"], paper_ev=100 * a_e["paper"], run25=100 * a_e["run_q025"],
                run50=100 * a_e["run_q050"], n_pairs_run25=a_e["n_pairs_run_q025"])


def alarms(b, per_fold, R, folds):
    """(a) global tau (fcp_tau of val successes' window max), (b) per-task tau (task's val successes >= 5)."""
    out = {}
    for mode in ("global", "pertask"):
        pt = defaultdict(lambda: [0, 0])
        tot = [0, 0, 0, 0]
        for f in folds:
            ve, te = rec(b, R[f]["val"]), rec(b, R[f]["test"])
            vv = CL.window_scores([per_fold[f]["val"][e["audit_id"]][1] for e in ve], CL.cut_for(ve, "q025", b)[0])
            tv = CL.window_scores([per_fold[f]["test"][e["audit_id"]][1] for e in te], CL.cut_for(te, "q025", b)[0])
            vy = np.array([e["label"] for e in ve])
            vt = np.array([e["task_id"] for e in ve])
            tau_g = M.fcp_tau(vv[vy == 0], 0.15)
            for e, x in zip(te, tv):
                tau = tau_g
                if mode == "pertask":
                    s_ = vv[(vy == 0) & (vt == e["task_id"])]
                    if len(s_) >= 5:
                        tau = M.fcp_tau(s_, 0.15)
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
        out[f"far_sd_{mode}"] = 100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan")
        out[f"far_max_{mode}"] = 100 * float(np.max(fars)) if fars else float("nan")
        out[f"fpr_{mode}"] = 100 * tot[1] / max(tot[0], 1)
        out[f"tpr_{mode}"] = 100 * tot[3] / max(tot[2], 1)
    return out


# ------------------------------------------------------------------------------------------- decision rules
def decision(b, prot, R, folds, per_fold, rule, betas):
    """Select on the summed validation counts (val_loo) of ALL folds, for every (mode, budget); returns
    {(mode, B): (per-fold test abort arrays, parameter string)}."""
    E = D.cache(b)["episodes"]
    recd = {i: dict(task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in E}
    with_det = per_fold is not None
    best = {(m_, B): None for m_ in MODES for B in BUDGETS}
    for bb in (betas if with_det else (None,)):
        units, dets = [], {"X": {}}
        for f in folds:
            units.append(dict(name=f, train=R[f]["train"], val=R[f]["val"], test=R[f]["test"]))
            if with_det:
                vs = np.concatenate([per_fold[f]["val"][i][1] for i in R[f]["val"]])
                med = float(np.median(vs))
                q75, q25 = np.percentile(vs, [75, 25])
                sc = float(q75 - q25) or float(np.std(vs)) or 1.0
                ev = {g: {i: (per_fold[f][g][i][1] - med) / sc for i in R[f][g]} for g in ("val", "test")}
                if bb is not None:
                    succ = [recd[i]["length"] for i in R[f]["train"] if recd[i]["label"] == 0]
                    pooled = float(np.median(succ))
                    mg = {}
                    for i in R[f]["val"] + R[f]["test"]:
                        g_ = recd[i]["task_id"]
                        if g_ not in mg:
                            Ls = [recd[j]["length"] for j in R[f]["train"] if recd[j]["label"] == 0 and recd[j]["task_id"] == g_]
                            mg[g_] = float(np.median(Ls)) if (prot == "seen" and len(Ls) >= 5) else pooled
                    ev = {g: {i: ev[g][i] + bb * np.arange(1, len(ev[g][i]) + 1) / mg[recd[i]["task_id"]] for i in R[f][g]}
                          for g in ("val", "test")}
                dets["X"][f] = {g: [ev[g][i] for i in R[f][g]] for g in ("val", "test")}
        S = M.build_setting(b, units, recd, dets if with_det else {}, pooled_timer=(prot == "unseen"))
        det, wg, wt, wd = M.rule_spec(rule)
        for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
            tot, kk = S.evaluate(spec)
            v = tot["val_loo"]
            if v["n_succ"] == 0:
                continue
            lost = v["n_succ_lost"] / v["n_succ"]
            saved = v["fail_time_saved"] / v["fail_time_total"] if v["fail_time_total"] else 0.0
            key = (-saved, lost, fa if fa is not None else 0.0, kk, (spec["da"] is not None) + (spec["ta"] is not None),
                   bb if bb is not None else 0.0)
            for (m_, B) in best:
                ok = lost <= B + 1e-12 if m_ == "plain" else (v["n_succ_lost"] + 1) / (v["n_succ"] + 1) <= B + 1e-12
                if ok and (best[(m_, B)] is None or key < best[(m_, B)][0]):
                    best[(m_, B)] = (key, spec, S, bb)
    out = {}
    for mb, x in best.items():
        if x is None:
            out[mb] = ({f: np.full(len(R[f]["test"]), INF) for f in folds}, "none feasible")
            continue
        key, spec, S, bb = x
        arr = {f: S.aborts(spec, f, "test") for f in folds}
        par = A2.pstr(dict(c=("" if not M.rule_spec(rule)[1] else ("off" if spec["c"] == INF else round(spec["c"], 6))),
                           det_alpha="" if spec["da"] is None else spec["da"], timer_alpha="" if spec["ta"] is None else spec["ta"],
                           k_mean=0.0)) + ("" if bb is None else f" b={bb:g}")
        out[mb] = (arr, par)
    return out


def dec_counts(b, R, folds, arr):
    E = D.cache(b)["episodes"]
    sv = tot = lo = ns = 0.0
    for f in folds:
        for i, a in zip(R[f]["test"], arr[f]):
            L, y = E[i]["length"], E[i]["label"]
            if y == 1:
                sv += L - min(a, L)
                tot += L
            else:
                lo += int(a <= L)
                ns += 1
    return dict(dec=100 * sv / tot if tot else float("nan"), lost=100 * lo / ns if ns else float("nan"))


# --------------------------------------------------------------------------------------------- bootstrap
class Boot:
    """Resampling weights of the pooled test episodes of a view (episodes within outcome; task clusters)."""

    def __init__(self, b, R, folds, seed):
        self.ids = [i for f in folds for i in R[f]["test"]]
        self.pos = {i: j for j, i in enumerate(self.ids)}
        E = D.cache(b)["episodes"]
        y = np.array([E[i]["label"] for i in self.ids])
        tasks = sorted({E[i]["task_id"] for i in self.ids})
        ti = np.array([tasks.index(E[i]["task_id"]) for i in self.ids])
        rng = np.random.default_rng(seed)
        N = len(self.ids)
        We = np.zeros((N_BOOT, N), np.float32)
        for lab in (0, 1):
            idx = np.nonzero(y == lab)[0]
            if len(idx) == 0:
                continue
            dr = rng.integers(0, len(idx), (N_BOOT, len(idx)))
            for k in range(N_BOOT):
                We[k] += np.bincount(idx[dr[k]], minlength=N)
        td = rng.integers(0, len(tasks), (N_BOOT, len(tasks)))
        Wt = np.stack([np.bincount(td[k], minlength=len(tasks))[ti] for k in range(N_BOOT)]).astype(np.float32)
        self.W = {"episodes": We, "tasks": Wt}
        self.y, self.E = y, E

    def auroc_draws(self, b, R, folds, per_fold, snap):
        """{resample: (N_BOOT, 4)} for paper (score), paper (evidence), run25, run50."""
        out = {}
        for wn, W in self.W.items():
            num = np.zeros((N_BOOT, 4))
            den = np.zeros((N_BOOT, 4))
            for f in folds:
                tid = R[f]["test"]
                eps = rec(b, tid)
                yy = np.array([e["label"] for e in eps])
                L = np.array([e["length"] for e in eps])
                tt = np.array([e["task_id"] for e in eps])
                cols = [self.pos[i] for i in tid]
                Wf = W[:, cols]
                for j, (which, q, within) in enumerate([(0, 0.25, False), (1, 0.25, False), (1, 0.25, True), (1, 0.50, True)]):
                    cut, raw = CL.cut_for(eps, f"q{int(q * 100):03d}", b)
                    v = CL.window_scores([per_fold[f]["test"][i][which] for i in tid], cut)
                    m = (L >= raw) if within else np.ones(len(eps), bool)
                    if within and snap:
                        v = CL.snap(v)
                    F_ = np.nonzero(m & (yy == 1))[0]
                    S_ = np.nonzero(m & (yy == 0))[0]
                    if not len(F_) or not len(S_):
                        continue
                    C = CL.comparison_matrix(v[F_], v[S_]).astype(np.float32)
                    Pm = np.ones_like(C)
                    if within:
                        same = (tt[F_][:, None] == tt[S_][None, :]).astype(np.float32)
                        C, Pm = C * same, same
                    wF, wS = Wf[:, F_], Wf[:, S_]
                    num[:, j] += np.einsum("bj,bj->b", wF @ C, wS)
                    den[:, j] += np.einsum("bj,bj->b", wF @ Pm, wS)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[wn] = 100 * num / den
        return out

    def dec_draws(self, b, R, folds, arr):
        a = np.concatenate([arr[f] for f in folds])
        L = np.array([self.E[i]["length"] for i in self.ids], float)
        y = self.y
        saved = np.where(y == 1, L - np.minimum(a, L), 0.0)
        lost = ((a <= L) & (y == 0)).astype(float)
        out = {}
        for wn, W in self.W.items():
            with np.errstate(invalid="ignore", divide="ignore"):
                out[wn] = (100 * (W @ saved) / (W @ (L * (y == 1))), 100 * (W @ lost) / (W @ (y == 0).astype(float)))
        return out


def iv(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    return (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (float("nan"), float("nan"))


# -------------------------------------------------------------------------------------------- one cell
def cell(args):
    tag, b, prot, variants, rules, selftest = args
    t0 = time.time()
    folds = D.folds(b, prot)
    R = {f: roles(b, f, selftest) for f in folds}
    views = {"all": folds, "locked": [LOCKED[prot]], "other": [f for f in folds if f != LOCKED[prot]]}
    # scores
    dets = {}
    for v in variants:
        per_seed = [{f: var_scores(tag, v, b, f, s) for f in folds} for s in SEEDS]
        dets[v] = dict(seeds=per_seed, ens={f: ens([ps[f] for ps in per_seed]) for f in folds}, snap=False)
    provs = defaultdict(list)
    for name, (det, probe) in REFS.items():
        seeds = SEEDS if probe else [None]
        per_seed = []
        for s in seeds:
            d = {}
            for f in folds:
                d[f], p = ref_scores(b, f, det, s, R[f], selftest)
                provs[name] += p
            per_seed.append(d)
        dets[name] = dict(seeds=per_seed, ens={f: ens([ps[f] for ps in per_seed]) for f in folds} if probe else per_seed[0],
                          snap=probe)
    res = dict(setting=b, protocol=prot, views={}, provenance={k: D.provenance_summary(v) for k, v in provs.items()})
    bts = {vn: Boot(b, R, vf, BOOT_SEED + 1000 * D.SETTINGS.index(b) + 100 * (prot == "unseen") + 10 * i)
           for i, (vn, vf) in enumerate(views.items())}
    for vn, vf in views.items():
        bt = bts[vn]
        V = dict(auroc={}, alarms={}, rules={}, draws={}, dec_draws={})
        for name, d in dets.items():
            ps = [aurocs(b, s_, R, vf, d["snap"]) for s_ in d["seeds"]]
            V["auroc"][name] = dict(seeds=ps, mean={k: float(np.mean([p[k] for p in ps])) for k in ps[0]},
                                    ens=aurocs(b, d["ens"], R, vf, d["snap"]))
            al = [alarms(b, s_, R, vf) for s_ in d["seeds"]]
            V["alarms"][name] = {k: float(np.nanmean([a[k] for a in al])) for k in al[0]}
            dr = [bt.auroc_draws(b, R, vf, s_, d["snap"]) for s_ in d["seeds"]]
            V["draws"][name] = {wn: np.mean([x[wn] for x in dr], 0) for wn in bt.W}
        res["views"][vn] = V
    # decision rules: selection once on all folds' validation data, evaluation per view
    rule_defs = [("ActProbe alone", "X_global", "actprobe", (None,)), ("gate+timer", "gate+timer", None, (None,)),
                 ("gate+timer+ActProbe", "gate+X_global OR timer", "actprobe", (None,)),
                 ("gate+timer+STAC", "gate+X_global OR timer", "stac", (None,))]
    for v in variants:
        rule_defs.append((f"gate+timer+{v}", "gate+X_global OR timer", v, (None,)))
    for r in rules:
        rule_defs.append((r, "gate+X_global OR timer", r.split("+", 1)[1], tuple(RC.BETAS)))
    for label, rule, det, betas in rule_defs:
        seeds = dets[det]["seeds"] if det else [None]
        sel = [decision(b, prot, R, folds, s_, rule, betas) for s_ in seeds]
        for mode in MODES:
            for B in BUDGETS:
                arrs = [x[(mode, B)][0] for x in sel]
                pars = [x[(mode, B)][1] for x in sel]
                for vn, vf in views.items():
                    bt = bts[vn]
                    cs = [dec_counts(b, R, vf, a_) for a_ in arrs]
                    res["views"][vn]["rules"][(label, mode, B)] = dict(
                        dec=float(np.mean([c["dec"] for c in cs])), lost=float(np.mean([c["lost"] for c in cs])),
                        per_seed=cs, params=pars)
                    dd = [bt.dec_draws(b, R, vf, a_) for a_ in arrs]
                    res["views"][vn]["dec_draws"][(label, mode, B)] = {
                        wn: (np.mean([x[wn][0] for x in dd], 0), np.mean([x[wn][1] for x in dd], 0)) for wn in bt.W}
    res["seconds"] = time.time() - t0
    return res


# ------------------------------------------------------------------------------------------------ summary
METR = [("paper", 0, "paper metric (composed score)"), ("paper_ev", 1, "paper metric (evidence alone)"),
        ("run25", 2, "same-task AUROC q .25"), ("run50", 3, "same-task AUROC q .50")]
GROUPS = {"seen mean (5)": [(b, "seen") for b in D.SETTINGS], "unseen mean (5)": [(b, "unseen") for b in D.SETTINGS],
          "all ten": [(b, p) for b in D.SETTINGS for p in D.PROTOCOLS], "nine Table-1 cells": NINE}


def summarise(results, variants, rules, head, out, selftest, fit_log):
    C = {(r["setting"], r["protocol"]): r for r in results}
    global GROUPS
    GROUPS = {g: [c for c in cs if c in C] for g, cs in GROUPS.items()}
    GROUPS = {g: cs for g, cs in GROUPS.items() if cs}
    L = [f"# Full evaluation on the test folds — cross-validated protocol of the audit ({'SELFTEST on development data — NOT a test result' if selftest else 'test folds'})", "",
         f"Commit **{head}**. `scripts/m_eval.py` (protocol in its docstring). Items: {', '.join(variants + rules)}. "
         "Values x100 / %. Differences: point = seed mean of the variant minus seed mean of the reference; intervals "
         "95 % percentile over 2,000 paired draws: [episodes] resampled within outcome, [tasks] task clusters; means "
         "over cells combine the cells' draws per draw index. Probe references tie-snapped within task (audit "
         "convention). Views: `all` = all test folds; `locked` = seen_4 / unseen_4 only (never read by screening "
         "protocols v2 / v3; batch 1 read them); `other` = the remaining folds.", ""]
    prov = {}
    for r in results:
        for k, p in r["provenance"].items():
            prov.setdefault(k, []).append(p["flag"])
    L.append("Reference provenance: " + "; ".join(f"{k}: {sorted(set(v))}" for k, v in prov.items()) + ".")
    L.append("")
    if not selftest:
        # sanity: the reference rows of the `all` view must equal results/audit_CV/metrics_summary.csv (seed means)
        ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
              for r in csv.DictReader(open(RUN / "results/audit_CV/metrics_summary.csv"))}
        chk, bad = 0, []
        for (b, p), r in C.items():
            for name, (det, probe) in REFS.items():
                A = r["views"]["all"]["auroc"][name]["mean"]
                for mk, key in [("paper", ("q025", "all", "pooled")), ("run25", ("q025", "atrisk", "within")),
                                ("run50", ("q050", "atrisk", "within"))]:
                    a_ = float(ms[(b, p, det) + key]["mean"]) * 100
                    chk += 1
                    if abs(a_ - A[mk]) > 1e-6:
                        bad.append(f"{b}/{p}/{det}/{mk}: {A[mk]:.4f} vs audit {a_:.4f}")
        L += [f"Sanity: reference rows (`all` view, seed means) against results/audit_CV/metrics_summary.csv: {chk} values, "
              f"{len(bad)} differ" + (": " + "; ".join(bad[:10]) if bad else " (all equal to 1e-6; the GPU-1 re-runs are bit-identical to the originals)") + ".", ""]
    rows_csv = []
    means_csv = []
    for vn in ("all", "locked", "other"):
        L += [f"## View `{vn}`", ""]
        # per-cell values
        for mk, j, mt in METR:
            L += [f"### {mt}: per cell (seed mean; ensemble in parentheses)", "",
                  "| cell | " + " | ".join(variants + list(REFS)) + " |", "|---|" + "---|" * (len(variants) + len(REFS))]
            for (b, p), r in C.items():
                A = r["views"][vn]["auroc"]
                L.append(f"| {D.SHORT[b]} {p} | " + " | ".join(
                    f"{A[d]['mean'][mk]:.1f} ({A[d]['ens'][mk]:.1f})" for d in variants + list(REFS)) + " |")
                for d in variants + list(REFS):
                    rows_csv.append(dict(view=vn, setting=b, protocol=p, detector=d, metric=mk, seed_mean=A[d]["mean"][mk],
                                         ensemble=A[d]["ens"][mk], seeds=[x[mk] for x in A[d]["seeds"]],
                                         n_pairs_run25=A[d]["mean"]["n_pairs_run25"]))
            L.append("")
        # differences: means and per cell
        for v in variants:
            for refn in ("actprobe", "stac", "action_only"):
                L += [f"### `{v}` − {refn}: differences (point [episodes] [tasks])", "",
                      "| cell / mean | " + " | ".join(mt for _, _, mt in METR) + " |", "|---|" + "---|" * len(METR)]
                for gname, cells in list(GROUPS.items()) + [(f"{D.SHORT[b]} {p}", [(b, p)]) for b, p in C]:
                    vals = []
                    for mk, j, mt in METR:
                        pt = np.mean([C[c]["views"][vn]["auroc"][v]["mean"][mk] - C[c]["views"][vn]["auroc"][refn]["mean"][mk]
                                      for c in cells])
                        cis = {}
                        for wn in ("episodes", "tasks"):
                            dd = np.mean([C[c]["views"][vn]["draws"][v][wn][:, j] - C[c]["views"][vn]["draws"][refn][wn][:, j]
                                          for c in cells], 0)
                            cis[wn] = iv(dd)
                        vals.append(f"{pt:+.1f} [{cis['episodes'][0]:+.1f}, {cis['episodes'][1]:+.1f}] [{cis['tasks'][0]:+.1f}, {cis['tasks'][1]:+.1f}]")
                        means_csv.append(dict(view=vn, group=gname, variant=v, reference=refn, metric=mk, diff=pt,
                                              ep_lo=cis["episodes"][0], ep_hi=cis["episodes"][1],
                                              task_lo=cis["tasks"][0], task_hi=cis["tasks"][1]))
                    L.append(f"| {gname} | " + " | ".join(vals) + " |")
                L.append("")
        # means of absolute values
        L += ["### Means of the cells (seed mean)", "", "| group | detector | " + " | ".join(mt for _, _, mt in METR) + " |",
              "|---|---|" + "---|" * len(METR)]
        for gname, cells in GROUPS.items():
            for d in variants + list(REFS):
                L.append(f"| {gname} | {d} | " + " | ".join(
                    f"{np.mean([C[c]['views'][vn]['auroc'][d]['mean'][mk] for c in cells]):.1f}" for mk, _, _ in METR) + " |")
        L.append("")
        # alarms
        L += ["### Alarms at alpha = 0.15 (seed mean): per-task false-alarm sd / worst task; global threshold | per-task thresholds", "",
              "| cell | " + " | ".join(variants + ["actprobe", "stac"]) + " |", "|---|" + "---|" * (len(variants) + 2)]
        for (b, p), r in C.items():
            A = r["views"][vn]["alarms"]
            L.append(f"| {D.SHORT[b]} {p} | " + " | ".join(
                f"{A[d]['far_sd_global']:.1f} / {A[d]['far_max_global']:.1f} \\| {A[d]['far_sd_pertask']:.1f} / {A[d]['far_max_pertask']:.1f}"
                for d in variants + ["actprobe", "stac"]) + " |")
        for gname in [g for g in ("seen mean (5)", "unseen mean (5)") if g in GROUPS]:
            cells = GROUPS[gname]
            L.append(f"| {gname} | " + " | ".join(
                f"{np.nanmean([C[c]['views'][vn]['alarms'][d]['far_sd_global'] for c in cells]):.1f} / "
                f"{np.nanmean([C[c]['views'][vn]['alarms'][d]['far_max_global'] for c in cells]):.1f} \\| "
                f"{np.nanmean([C[c]['views'][vn]['alarms'][d]['far_sd_pertask'] for c in cells]):.1f} / "
                f"{np.nanmean([C[c]['views'][vn]['alarms'][d]['far_max_pertask'] for c in cells]):.1f}" for d in variants + ["actprobe", "stac"]) + " |")
        L.append("")
        # decision rules
        labels = sorted({k[0] for r in results for k in r["views"][vn]["rules"]}, key=lambda x: (x != "ActProbe alone", x))
        for mode in MODES:
            for B in BUDGETS:
                L += [f"### Decision value, {mode} selection, budget {int(B*100)} %: failing time saved (realised loss) — seen / unseen means and per seen cell", "",
                      "| rule | seen mean | unseen mean | " + " | ".join(f"{D.SHORT[b]} seen" for b in D.SETTINGS) + " |",
                      "|---|---|---|" + "---|" * len(D.SETTINGS)]
                for lab in labels:
                    k = (lab, mode, B)
                    sm = [C[(b, "seen")]["views"][vn]["rules"][k] for b in D.SETTINGS if (b, "seen") in C]
                    um = [C[(b, "unseen")]["views"][vn]["rules"][k] for b in D.SETTINGS if (b, "unseen") in C]
                    f2 = lambda xs: f"{np.mean([x['dec'] for x in xs]):.1f} ({np.mean([x['lost'] for x in xs]):.1f})" if xs else "n/a"  # noqa: E731
                    L.append(f"| {lab} | {f2(sm)} | {f2(um)} | " + " | ".join(f"{x['dec']:.1f} ({x['lost']:.1f})" for x in sm) + " |")
                L.append("")
                cmp_ = [(lab, ref) for lab in labels for ref in ("gate+timer+ActProbe", "gate+timer+STAC")
                        if lab not in ("gate+timer+ActProbe", "gate+timer+STAC", "ActProbe alone", "gate+timer")]
                L += [f"Matched-loss comparison ({mode}, {int(B*100)} %): Δ saved [episodes] [tasks], Δ lost; matched = realised loss not above the reference's by more than 0.5 point", "",
                      "| rule | reference | group | Δ saved | Δ lost | matched |", "|---|---|---|---|---|---|"]
                for lab, ref in cmp_:
                    for gname in [g for g in ("seen mean (5)", "unseen mean (5)") if g in GROUPS]:
                        cells = GROUPS[gname]
                        ks, kr = (lab, mode, B), (ref, mode, B)
                        dsv = np.mean([C[c]["views"][vn]["rules"][ks]["dec"] - C[c]["views"][vn]["rules"][kr]["dec"] for c in cells])
                        dlo = np.mean([C[c]["views"][vn]["rules"][ks]["lost"] - C[c]["views"][vn]["rules"][kr]["lost"] for c in cells])
                        ci = {}
                        for wn in ("episodes", "tasks"):
                            ds = np.mean([C[c]["views"][vn]["dec_draws"][ks][wn][0] - C[c]["views"][vn]["dec_draws"][kr][wn][0] for c in cells], 0)
                            dl = np.mean([C[c]["views"][vn]["dec_draws"][ks][wn][1] - C[c]["views"][vn]["dec_draws"][kr][wn][1] for c in cells], 0)
                            ci[wn] = (iv(ds), iv(dl))
                        matched = dlo <= 0.5
                        L.append(f"| {lab} | {ref} | {gname} | {dsv:+.1f} [{ci['episodes'][0][0]:+.1f}, {ci['episodes'][0][1]:+.1f}] "
                                 f"[{ci['tasks'][0][0]:+.1f}, {ci['tasks'][0][1]:+.1f}] | {dlo:+.1f} [{ci['tasks'][1][0]:+.1f}, {ci['tasks'][1][1]:+.1f}] | "
                                 f"{'yes' if matched else 'NOT matched'} |")
                        means_csv.append(dict(view=vn, group=gname, variant=lab, reference=ref, metric=f"dec{int(B*100)}_{mode}",
                                              diff=dsv, ep_lo=ci["episodes"][0][0], ep_hi=ci["episodes"][0][1],
                                              task_lo=ci["tasks"][0][0], task_hi=ci["tasks"][0][1], dlost=dlo,
                                              dlost_task_lo=ci["tasks"][1][0], dlost_task_hi=ci["tasks"][1][1], matched=matched))
                L.append("")
    (out / "m_eval_report.md").write_text("\n".join(L) + "\n")
    with (out / "cells.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_csv[0]))
        w.writeheader()
        w.writerows(rows_csv)
    cols = sorted({k for r in means_csv for k in r}, key=lambda k: ["view", "group", "variant", "reference", "metric"].index(k) if k in ["view", "group", "variant", "reference", "metric"] else 9)
    with (out / "means.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(means_csv)
    rr = []
    for r in results:
        for vn, V in r["views"].items():
            for (lab, mode, B), x in V["rules"].items():
                rr.append(dict(view=vn, setting=r["setting"], protocol=r["protocol"], rule=lab, mode=mode, budget=B,
                               dec=x["dec"], lost=x["lost"], per_seed=x["per_seed"], params=x["params"]))
    with (out / "rules.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rr[0]))
        w.writeheader()
        w.writerows(rr)
    (out / "fit_log.json").write_text(json.dumps(fit_log, indent=1, default=str) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--settings", nargs="+", default=D.SETTINGS)
    ap.add_argument("--protocols", nargs="+", default=D.PROTOCOLS)
    ap.add_argument("--selftest-dev", action="store_true")
    ap.add_argument("--items", nargs="*", default=None, help="selftest only: items to evaluate")
    ap.add_argument("--summarise-only", action="store_true", help="rebuild the report from results.pkl (no fitting, no scoring)")
    ap.add_argument("--run-token", default=None, help="REQUIRED for a test-fold run: the current HEAD short hash")
    ap.add_argument("--dry-run-guard", action="store_true", help="evaluate the guard only and exit; never fits or scores")
    a = ap.parse_args()
    if a.dry_run_guard:                    # [after the two accidental starts] guard check without any fitting
        try:
            r_ = guard()
            print(f"DRY RUN: guard passes (HEAD {r_[0]}, items {r_[3]}); nothing fitted, nothing scored")
        except SystemExit as ex:
            print(f"DRY RUN: guard refuses: {ex}")
        return
    if not a.selftest_dev and not a.summarise_only:
        head_now = git("rev-parse", "--short", "HEAD").stdout.strip()
        if a.run_token != head_now:
            sys.exit(f"REFUSED: a test-fold run needs --run-token {head_now} (the current HEAD); got {a.run_token!r}")
    if a.selftest_dev:
        head, tag = "selftest", "selftest"
        items = a.items or ["stack_shrunk", "d1_gbt_all_tstd", "rule_rc+d1_gbt_all_tstd"]
        variants = []
        for it in items:
            base = it.split("+", 1)[1] if it.startswith("rule_rc+") else it
            if base not in variants:
                variants.append(base)
        rules = [it for it in items if it.startswith("rule_rc+")]
        out = RUN / "scratch/m0/eval_selftest"
    else:
        head, variants, rules, items = guard()
        tag = f"test_{head}"
        out = OUT
    out.mkdir(parents=True, exist_ok=True)
    if a.summarise_only:
        with open(out / "results.pkl", "rb") as f:
            results = pickle.load(f)
        fl = json.loads((out / "fit_log.json").read_text()) if (out / "fit_log.json").exists() else []
        if (out / "run_info.json").exists():
            head = json.loads((out / "run_info.json").read_text())["head"]
        summarise(results, variants, rules, head, out, a.selftest_dev, fl)
        print(f"rewrote {out}", flush=True)
        return
    jobs = [(tag, v, b, f, s, a.selftest_dev) for v in variants for b in a.settings for p in a.protocols
            for f in D.folds(b, p) for s in SEEDS]
    jobs.sort(key=lambda j: -len(D.cache(j[2])["episodes"]))      # big settings first
    t0 = time.time()
    fit_log = []
    with Pool(min(a.procs, 6)) as pool:
        for r in pool.imap_unordered(fit_job, jobs):
            fit_log.append(r)
            print("fit", r, f"{time.time() - t0:.0f}s", flush=True)
    cells = [(tag, b, p, variants, rules, a.selftest_dev) for b in a.settings for p in a.protocols]
    with Pool(min(a.procs, 6)) as pool:
        results = pool.map(cell, cells)
    with open(out / "results.pkl", "wb") as f:
        pickle.dump(results, f, protocol=4)
    (out / "run_info.json").write_text(json.dumps(dict(head=head, items=variants + rules, start=t0, end=time.time(),
                                                       settings=a.settings, protocols=a.protocols), indent=1) + "\n")
    summarise(results, variants, rules, head, out, a.selftest_dev, fit_log)
    print(f"wrote {out}", flush=True)


if __name__ == "__main__":
    main()
