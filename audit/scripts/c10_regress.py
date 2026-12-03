"""[exp-C10P] Q53: regressions of the share of failing continuations at the branch time on features up to that time.
WRITTEN AND TESTED ON SYNTHETIC TARGETS ONLY (--synthetic); not run on campaign-10 data by [exp-C10P].

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/c10_regress.py                      complete campaign 10 only (refused otherwise)
  nice -n 15 python -B scripts/c10_regress.py --partial            labelled "PARTIAL: n of N"
  nice -n 15 python -B scripts/c10_regress.py --synthetic planted|noise --seed K [--out DIR]     TEST ONLY
Features: cache/c10/c10_features_q25.npz / _q50.npz (scripts/c10_features.py; calls 0 .. c-1 / steps < 10 c only).

Rows = base rollouts at the branch time with >= 1 continuation whose prefix is identical to the base record.
Target (share-trained): share of failing continuations (prefix-identical), weight = their number; (outcome-trained):
the base's single recorded outcome (1 = failure), weight 1. Same rows for both.
Feature sets: a = STAC-Single at the branch (1); a+b = a + all_gbt's deployable set (46 + 8 hidden-state PCA
components + 4 hidden-state dynamics, PCA / mu / sd fitted on the outer-training rollouts' calls 0 .. c-1 only, as
method_own.variants.HsBase); a+c = a + privileged simulator state (93); a+b+c.
Models (the better by inner cross-validation, criterion = weighted mean squared error against the training target):
  * ridge: standardised features (training mean / sd; missing -> 0 after standardising), alpha in {1, 10, 1e2, 1e3,
    1e4}, prediction clipped to [0, 1] for the criterion;
  * boosted trees = all_gbt's estimator (method_own.variants.OffsetBooster: logistic Newton boosting from the exact
    STAC offset log1p(STAC / median) + intercept, learning rate 0.05, 8 leaves), number of trees in {0, 10, ..., 150};
    min_samples_leaf in {10, 30} instead of all_gbt's 200 (that value is for ~40,000 call rows; here ~300 rollout
    rows: not applicable). With 0 trees the model is a monotone map of STAC-Single.
  inner: StratifiedGroupKFold(3) over the outer-training rows (groups = scene, strata = task); the outer-training
  PCA is reused inside (small leak within model selection only). Outer: StratifiedGroupKFold(5, shuffled, seed),
  groups = scene (both rollouts of a matched pair in one fold), strata = task; out-of-fold predictions.
Score: matched-pair AUROC inside a scene of the out-of-fold prediction (ties 1/2) over the pairs whose two bases both
have a row; scene- and task-level bootstrap intervals (method_own.metrics Boot / stat, 2,000 draws); differences to
STAC-Single on the same pairs (paired per draw); the ceiling (the share itself) on the same pairs for reference.
Q53 per branch time (mechanical; ranges as registered): gap = ceiling - STAC (point value);
  (a) a+b share-trained - STAC in [-3, 3] (at both branch times);
  (b) a+c share-trained - STAC >= 4 where gap >= 8, in [-3, 3] where gap < 8;
  (c) where gap >= 8 and (b) >= 4: (a+c share-trained) - (a+c outcome-trained) >= 2; else "not evaluable".
m = 12 extension (--extension DIR, default data/smolvla_nominal/campaign10_m12; --no-extension; --campaign DIR):
at a branch time where the extension holds finished episodes the same models are fitted again on the merged m = 12
shares (prefix-identical continuations 0-11, >= 1 per base; extension incomplete -> refused unless --partial) ->
results[q]["m12"], with dr_b3_tiebreak = Q53 (b) on the m = 12 shares (a+c share-trained - STAC-Single, task CI,
met = value >= 4 and task-CI lower > 0), read by c10_analyze.py's DR-B3 block. m = 4 results unchanged (tested).
Synthetic mode (TEST ONLY, every table labelled SYNTHETIC; the recorded outcomes are not used): per base a
probability p; continuation share ~ Binomial(4, p) / 4; the pair label (which base of the scene "fails") is drawn
from the exact conditional of two independent Bernoulli(p) outcomes given that exactly one fails.
  planted: p = sigmoid(3 (2 u - 1)), u = rank within its task of s1_ang_speed (angular speed of the first goal
           object at the branch step). Fixed before the tests from feature statistics only (no outcome): about half of
           its within-task variance is within scenes (0.44 / 0.52 at q .25 / .50) and set b (+ task) predicts it with
           grouped 5-fold ridge R^2 ~ 0 (-0.00 / -0.02): a signal that exists in c and not in b. (Two earlier generator
           versions were discarded: a globally standardised s1_tilt (too little within-scene variation: ceiling 56.6)
           and a within-scene-centred one (not a function of the feature: no model can learn it).)
  noise: p ~ U(0.1, 0.9) independent of every feature.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import json
import math
import os
import sys
import warnings
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from method_own import featx as FX  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own.variants import OffsetBooster  # noqa: E402
import c10_analyze as CA  # noqa: E402

warnings.filterwarnings("ignore")
FEAT = RUN / "cache/c10"
C10 = RUN / "data/smolvla_nominal/campaign10"
EXT = None  # m = 12 extension directory (main(): --extension, default data/smolvla_nominal/campaign10_m12)
SETS = ["a", "a+b", "a+c", "a+b+c"]
ALPHAS = [1.0, 10.0, 1e2, 1e3, 1e4]
TREES = list(range(0, 151, 10))
MIN_LEAF = [10, 30]
N_PC = 8
PLANT = "s1_ang_speed"  # angular speed of the first goal object at the branch step (see the docstring)


def load_features(q):
    z = np.load(FEAT / f"c10_features_q{int(q * 100)}.npz", allow_pickle=False)
    m = json.loads(str(z["meta_json"]))
    return dict(m, Xa=z["Xa"], Xb=z["Xb"], Xc=z["Xc"], H=z["H"].astype(np.float32))


# ------------------------------------------------------------------ design matrices
class Design:
    """fold-specific design: hidden-state PCA (calls 0..c-1 of the training rollouts) as HsBase."""

    def __init__(self, F, train_idx, seed):
        from sklearn.decomposition import PCA
        self.F = F
        H = F["H"][train_idx].reshape(-1, F["H"].shape[-1])
        self.mu, self.sd = H.mean(0), H.std(0) + 1e-6
        self.pca = PCA(N_PC, svd_solver="randomized", random_state=seed).fit((H - self.mu) / self.sd)

    def hs(self, idx):
        out = []
        for i in idx:
            Hn = (self.F["H"][i] - self.mu) / self.sd
            z = self.pca.transform(Hn[-1:])[0]
            dyn = FX.hs_dyn(None, Hn)[-1]
            out.append(np.concatenate([z, dyn]))
        return np.array(out)

    def X(self, which, idx):
        F = self.F
        parts = [np.log1p(F["Xa"][idx])]
        if "b" in which:
            parts += [F["Xb"][idx], self.hs(idx)]
        if "c" in which:
            parts.append(F["Xc"][idx])
        return np.concatenate(parts, 1)


def standardize(Xtr, Xte):
    mu = np.nanmean(Xtr, 0)
    sd = np.nanstd(Xtr, 0)
    sd[~np.isfinite(sd) | (sd == 0)] = 1.0
    mu[~np.isfinite(mu)] = 0.0
    f = lambda X: np.nan_to_num((X - mu) / sd, nan=0.0)  # noqa: E731
    return f(Xtr), f(Xte)


def stac_offset(sa, y, w):
    q = float(np.median(sa))
    q = q if q > 0 else 1.0
    z = np.log1p(sa / q)
    c = 0.0
    for _ in range(50):
        p = 1 / (1 + np.exp(-(z + c)))
        g = (w * (y - p)).sum()
        h = (w * p * (1 - p)).sum() + 1e-9
        c += g / h
        if abs(g / h) < 1e-10:
            break
    return q, c


def fit_predict(kind, hp, Xtr, ytr, wtr, satr, Xte, sate):
    """returns predictions for Xte (probability scale for gbt, raw for ridge) for every value of the tree grid."""
    if kind == "ridge":
        from sklearn.linear_model import Ridge
        A, B = standardize(Xtr, Xte)
        m = Ridge(alpha=hp).fit(A, ytr, sample_weight=wtr)
        return m.predict(B)
    A, B = standardize(Xtr, Xte)
    qm, c = stac_offset(satr, ytr, wtr)
    off_tr, off_te = np.log1p(satr / qm) + c, np.log1p(sate / qm) + c
    b = OffsetBooster(lr=0.05, leaves=8, min_leaf=hp, seed=0)
    b.fit(A, ytr, wtr, off_tr, max(TREES))
    out = {}
    acc = np.zeros(len(B))
    k = 0
    for n in TREES:
        while k < n:
            acc += b.lr * b.trees[k].predict(B)
            k += 1
        out[n] = 1 / (1 + np.exp(-(off_te + acc)))
    return out


def select_and_predict(Xtr, ytr, wtr, satr, groups, strata, Xte, sate, seed):
    from sklearn.model_selection import StratifiedGroupKFold
    cands = [("ridge", a, None) for a in ALPHAS] + [("gbt", ml, n) for ml in MIN_LEAF for n in TREES]
    err = {cd: 0.0 for cd in cands}
    tot = 0.0
    inner = StratifiedGroupKFold(3, shuffle=True, random_state=seed)
    for itr, iva in inner.split(Xtr, strata, groups):
        for a in ALPHAS:
            p = np.clip(fit_predict("ridge", a, Xtr[itr], ytr[itr], wtr[itr], satr[itr], Xtr[iva], satr[iva]), 0, 1)
            err[("ridge", a, None)] += float((wtr[iva] * (p - ytr[iva]) ** 2).sum())
        for ml in MIN_LEAF:
            P = fit_predict("gbt", ml, Xtr[itr], ytr[itr], wtr[itr], satr[itr], Xtr[iva], satr[iva])
            for n in TREES:
                err[("gbt", ml, n)] += float((wtr[iva] * (P[n] - ytr[iva]) ** 2).sum())
        tot += float(wtr[iva].sum())
    best = min(cands, key=lambda cd: (err[cd], cands.index(cd)))
    kind, hp, n = best
    pred = fit_predict(kind, hp, Xtr, ytr, wtr, satr, Xte, sate)
    return (pred if kind == "ridge" else pred[n]), dict(kind=kind, hp=hp, n_trees=n, inner_mse=err[best] / tot)


def oof(F, rows, target, weight, which, seed):
    from sklearn.model_selection import StratifiedGroupKFold
    scenes = np.array([F["bases"][i]["scene"] for i in rows])
    strata = np.array([F["bases"][i]["task_id"] for i in rows])
    sa = F["Xa"][rows, 0]
    pred = np.full(len(rows), np.nan)
    chosen = []
    outer = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
    for f, (tr, te) in enumerate(outer.split(np.zeros(len(rows)), strata, scenes)):
        D = Design(F, rows[tr], seed + f)
        Xtr, Xte = D.X(which, rows[tr]), D.X(which, rows[te])
        p, info = select_and_predict(Xtr, target[tr], weight[tr], sa[tr], scenes[tr], strata[tr], Xte, sa[te], seed + 10 * f)
        pred[te] = p
        chosen.append(info)
    return pred, chosen


# ------------------------------------------------------------------ scoring
def pair_stats(F, rows, label, scores: dict):
    """matched pairs = scenes whose two rows have different labels (1 = fail). scores: name -> per-row value."""
    by = {}
    for j, i in enumerate(rows):
        by.setdefault(F["bases"][i]["scene"], []).append(j)
    pairs = []
    for g, js in by.items():
        if len(js) == 2 and label[js[0]] != label[js[1]]:
            jf, js_ = (js[0], js[1]) if label[js[0]] == 1 else (js[1], js[0])
            pairs.append((F["bases"][rows[jf]]["task"], g, jf, js_))
    if not pairs:
        return dict(n_pairs=0), {}
    boot = MO.Boot({g: t for t, g, _, _ in pairs})
    out, bt = dict(n_pairs=len(pairs), n_tasks=len({p[0] for p in pairs})), {}
    for name, v in scores.items():
        st = MO.stat(CA.pair_blocks([(t, g, v[jf], v[js]) for t, g, jf, js in pairs]), "within", boot)
        out[name] = dict(value=st["value"], scene_ci=MO.interval(st["boot_scene"]), task_ci=MO.interval(st["boot_task"]))
        bt[name] = (st["boot_scene"], st["boot_task"])
    return out, bt


def diff(out, bt, a, b):
    return dict(value=out[a]["value"] - out[b]["value"], scene_ci=MO.interval(bt[a][0] - bt[b][0]),
                task_ci=MO.interval(bt[a][1] - bt[b][1]))


# ------------------------------------------------------------------ targets
def real_targets(q, partial):
    plan = [json.loads(l) for l in open(C10 / "plan.jsonl")]
    last = {}
    if (C10 / "episodes.jsonl").exists():
        for l in open(C10 / "episodes.jsonl"):
            r = json.loads(l)
            last[r["key"]] = r
    done = {k: r for k, r in last.items() if not r.get("error") and r.get("success") is not None}
    n_done, N = sum(1 for it in plan if it["key"] in done), len(plan)
    if n_done < N and not partial:
        print(f"[c10_regress] REFUSED: campaign 10 incomplete ({n_done} of {N}); use --partial", file=sys.stderr)
        sys.exit(2)
    nf, nn = {}, {}
    for it in plan:
        if it["branch_q"] != q or it["control"]:
            continue
        r = done.get(it["key"])
        if r is not None and r.get("c10_prefix_identical"):
            nn[it["base_key"]] = nn.get(it["base_key"], 0) + 1
            nf[it["base_key"]] = nf.get(it["base_key"], 0) + int(not r["success"])
    return nf, nn, ("" if n_done == N else f"PARTIAL: {n_done} of {N}")


def extension_targets(q, partial, nf4, nn4):
    """m = 12 targets at q: campaign 10's prefix-identical continuations 0-3 (nf4 / nn4) + the extension's 4-11 (EXT
    directory, written by scripts/c10_plan_m12.py), merged per base rollout, as scripts/c10_analyze.py m12_block.
    None when the extension holds no finished episode at q; refused (exit 2) when it is incomplete at q unless
    partial. A base enters with >= 1 prefix-identical continuation (as at m = 4)."""
    if EXT is None or not (EXT / "plan.jsonl").exists():
        return None
    plan = [json.loads(l) for l in open(EXT / "plan.jsonl")]
    its = [it for it in plan if it["branch_q"] == q]
    last = {}
    if (EXT / "episodes.jsonl").exists():
        for l in open(EXT / "episodes.jsonl"):
            r = json.loads(l)
            last[r["key"]] = r
    done = {k: r for k, r in last.items() if not r.get("error") and r.get("success") is not None}
    n = sum(1 for it in its if it["key"] in done)
    if n == 0:
        return None
    if n < len(its) and not partial:
        print(f"[c10_regress] REFUSED: extension incomplete at q = {q} ({n} of {len(its)}); use --partial", file=sys.stderr)
        sys.exit(2)
    nf, nn = dict(nf4), dict(nn4)
    for it in its:
        r = done.get(it["key"])
        if r is not None and r.get("c10_prefix_identical"):
            nn[it["base_key"]] = nn.get(it["base_key"], 0) + 1
            nf[it["base_key"]] = nf.get(it["base_key"], 0) + int(not r["success"])
    return nf, nn, ("" if n == len(its) else f"PARTIAL extension q = {q}: {n} of {len(its)}")


def synthetic_targets(F, mode, seed):
    g = np.random.default_rng([seed, int(F["c"])])
    n = len(F["bases"])
    info = {}
    if mode == "noise":
        p = g.uniform(0.1, 0.9, n)
    else:
        from scipy.stats import rankdata
        nc = F["names_c"]
        x = np.nan_to_num(F["Xc"][:, nc.index(PLANT)], nan=0.0)
        tk = np.array([b["task_id"] for b in F["bases"]])
        u = np.zeros(n)
        for t in np.unique(tk):
            m = tk == t
            u[m] = (rankdata(x[m]) - 0.5) / m.sum()
        p = 1 / (1 + np.exp(-3.0 * (2 * u - 1)))
        info = dict(planted_feature=PLANT, p="sigmoid(3 (2 u - 1)), u = rank of the feature within its task in (0, 1)")
    nfail = g.binomial(4, p)
    # pair labels: exact conditional of two independent Bernoulli(p) outcomes given exactly one failure
    label = np.zeros(n, int)
    by = {}
    for i, b in enumerate(F["bases"]):
        by.setdefault(b["scene"], []).append(i)
    for js in by.values():
        if len(js) != 2:
            continue
        i, j = js
        a = p[i] * (1 - p[j])
        bb = p[j] * (1 - p[i])
        if g.random() < a / (a + bb):
            label[i] = 1
        else:
            label[j] = 1
    return nfail, np.full(n, 4), label, info


# ------------------------------------------------------------------ main
def run_q(q, args):
    F = load_features(q)
    B = F["bases"]
    if args.synthetic:
        nf, nn, label, info = synthetic_targets(F, args.synthetic, args.seed)
        rows = np.arange(len(B))
        share = nf / nn
        w = nn.astype(float)
        lab_rows = label
        tag = f"SYNTHETIC ({args.synthetic}, seed {args.seed})"
    else:
        nfd, nnd, tag = real_targets(q, args.partial)
        rows = np.array([i for i, b in enumerate(B) if nnd.get(b["base_key"], 0) > 0], int)
        share = np.array([nfd[B[i]["base_key"]] / nnd[B[i]["base_key"]] for i in rows])
        w = np.array([nnd[B[i]["base_key"]] for i in rows], float)
        lab_rows = np.array([int(not B[i]["success"]) for i in rows])
        info = {}
    if args.synthetic:
        share, w, lab = share[rows], w[rows], lab_rows[rows]
    else:
        lab = lab_rows
    R = fit_and_score(F, q, rows, share, w, lab, tag, info, args.seed)
    if not args.synthetic:
        e = extension_targets(q, args.partial, nfd, nnd)
        if e is not None:
            nf12, nn12, tag12 = e
            rows12 = np.array([i for i, b in enumerate(B) if nn12.get(b["base_key"], 0) > 0], int)
            share12 = np.array([nf12[B[i]["base_key"]] / nn12[B[i]["base_key"]] for i in rows12])
            w12 = np.array([nn12[B[i]["base_key"]] for i in rows12], float)
            lab12 = np.array([int(not B[i]["success"]) for i in rows12])
            M = fit_and_score(F, q, rows12, share12, w12, lab12, " / ".join(x for x in (tag, tag12) if x), {}, args.seed)
            M["n_bases_lt12_identical"] = int(sum(nn12.get(b["base_key"], 0) < 12 for b in B))
            d = M.get("diff_vs_stac", {}).get("a+c|share")
            M["dr_b3_tiebreak"] = None if d is None else dict(
                value=d["value"], task_ci=d["task_ci"], rule="Q53 (b) on the m = 12 shares: a+c (privileged state) "
                "share-trained - STAC-Single >= 4 with task-CI lower > 0",
                met=bool(d["value"] >= 4 and d["task_ci"][0] > 0))
            R["m12"] = M
    return R


def fit_and_score(F, q, rows, share, w, lab, tag, info, seed):
    """models of every feature set / target on the given rows and their matched-pair AUROCs (unchanged code of
    run_q, factored out so that the m = 12 shares go through exactly the same path)."""
    class _A:  # the seed is the only argument the path below used
        pass
    args = _A()
    args.seed = seed
    B = F["bases"]
    if len(rows) < 20 or len({B[i]["scene"] for i in rows}) < 10:
        return dict(q=q, label=tag, n_rows=len(rows), info=info, chosen={}, pairs=dict(n_pairs=0),
                    note="fewer than 20 rows / 10 scenes with a counted continuation: no model fitted")
    scores = dict(stac_single=F["Xa"][rows, 0], ceiling=share)
    chosen = {}
    for which in SETS:
        for tgt in ("share", "outcome"):
            y, ww = (share, w) if tgt == "share" else (lab.astype(float), np.ones(len(rows)))
            pr, ch = oof(F, rows, y, ww, which, args.seed)
            scores[f"{which}|{tgt}"] = pr
            chosen[f"{which}|{tgt}"] = ch
    out, bt = pair_stats(F, rows, lab, scores)
    R = dict(q=q, label=tag, n_rows=len(rows), info=info, chosen=chosen, pairs=out)
    if out.get("n_pairs"):
        R["diff_vs_stac"] = {k: diff(out, bt, k, "stac_single") for k in scores if k != "stac_single"}
        R["share_minus_outcome"] = {w_: diff(out, bt, f"{w_}|share", f"{w_}|outcome") for w_ in SETS}
    return R


def q53(Rs):
    res = {}
    for q, R in Rs.items():
        d = R.get("diff_vs_stac")
        if not d:
            res[q] = "no pairs"
            continue
        gap = d["ceiling"]["value"]
        da, db = d["a+b|share"]["value"], d["a+c|share"]["value"]
        pa = dict(value=da, range="[-3, 3]", status="inside" if -3 <= da <= 3 else "outside")
        if gap >= 8:
            pb = dict(value=db, range=">= 4 (gap >= 8)", status="inside" if db >= 4 else "outside")
        else:
            pb = dict(value=db, range="[-3, 3] (gap < 8)", status="inside" if -3 <= db <= 3 else "outside")
        if gap >= 8 and db >= 4:
            dc = R["share_minus_outcome"]["a+c"]["value"]
            pc = dict(value=dc, range=">= 2", status="inside" if dc >= 2 else "outside")
        else:
            pc = dict(value=None, range=">= 2", status="not evaluable (no ceiling gap >= 8 with a gain in (b))")
        res[q] = dict(gap=gap, gap_task_ci=d["ceiling"]["task_ci"], a=pa, b=pb, c=pc)
    qs = [q for q in res if isinstance(res[q], dict)]
    res["a_both"] = ("inside" if all(res[q]["a"]["status"] == "inside" for q in qs) else "outside") if len(qs) == 2 else "n/a"
    return res


def write_md(Rs, Q, path):
    f = lambda x, nd=1: "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (  # noqa: E731
        f"[{x[0]:.{nd}f}, {x[1]:.{nd}f}]" if isinstance(x, (list, tuple)) else f"{x:.{nd}f}")
    L = ["# Q53: regressions of the continuation share (campaign 10)", ""]
    for q, R in Rs.items():
        lab = R["label"] + " -- " if R["label"] else ""
        P = R["pairs"]
        L += [f"## {lab}q = {q}: {R['n_rows']} rows, {P.get('n_pairs', 0)} matched pairs, {P.get('n_tasks', 0)} tasks", ""]
        if R["info"]:
            L += [f"{lab}synthetic generator: {json.dumps(R['info'])}", ""]
        if not P.get("n_pairs"):
            continue
        L += [f"### {lab}matched-pair AUROC of out-of-fold predictions (q = {q})", "",
              "| row | AUROC | scene CI | task CI | - STAC-Single | task CI | models chosen (outer folds) |", "|---|---|---|---|---|---|---|"]
        for k in ["stac_single", "ceiling"] + [f"{w}|{t}" for w in SETS for t in ("share", "outcome")]:
            x = P[k]
            d = R["diff_vs_stac"].get(k, {})
            ch = R["chosen"].get(k, [])
            chs = ", ".join(f"{c['kind']}:{c['hp']}" + (f"/{c['n_trees']}" if c["kind"] == "gbt" else "") for c in ch)
            L.append(f"| {k} | {f(x['value'])} | {f(x['scene_ci'])} | {f(x['task_ci'])} | {f(d.get('value'))} | {f(d.get('task_ci'))} | {chs} |")
        L += ["", f"{lab}share-trained minus outcome-trained (same features)", "", "| set | difference | task CI |", "|---|---|---|"]
        for w, x in R["share_minus_outcome"].items():
            L.append(f"| {w} | {f(x['value'])} | {f(x['task_ci'])} |")
        L.append("")
    labs = {R["label"] for R in Rs.values() if R["label"]}
    lab = (" / ".join(sorted(labs)) + " -- ") if labs else ""
    L += [f"## {lab}Q53 parts (values against the registered ranges)", "",
          "| q | ceiling - STAC | part | value | registered range | inside / outside |", "|---|---|---|---|---|---|"]
    for q, x in Q.items():
        if q == "a_both" or not isinstance(x, dict):
            continue
        for part in ("a", "b", "c"):
            L.append(f"| {q} | {f(x['gap'])} {f(x['gap_task_ci'])} | ({part}) | {f(x[part]['value'])} | {x[part]['range']} | {x[part]['status']} |")
    L += ["", f"(a) at both branch times: {Q.get('a_both')}", ""]
    for q, R in Rs.items():  # m = 12 shares of an extended branch time (new section; DR-B3 tie-break input)
        M = R.get("m12")
        if not M:
            continue
        lab = " / ".join(x for x in (M["label"],) if x)
        lab = lab + " -- " if lab else ""
        P = M["pairs"]
        L += [f"## {lab}q = {q}, m = 12 shares (campaign 10 continuations 0-3 + extension 4-11): {M['n_rows']} rows, "
              f"{P.get('n_pairs', 0)} matched pairs; bases with fewer than 12 prefix-identical continuations: "
              f"{M['n_bases_lt12_identical']}", ""]
        if P.get("n_pairs"):
            L += ["| row | AUROC | task CI | - STAC-Single | task CI |", "|---|---|---|---|---|"]
            for k in ["stac_single", "ceiling"] + [f"{w}|{t}" for w in SETS for t in ("share", "outcome")]:
                x, d = P[k], M["diff_vs_stac"].get(k, {})
                L.append(f"| {k} | {f(x['value'])} | {f(x['task_ci'])} | {f(d.get('value'))} | {f(d.get('task_ci'))} |")
            tb = M.get("dr_b3_tiebreak")
            if tb:
                L += ["", f"{lab}DR-B3 tie-break input (Q53 (b) on the m = 12 shares): {tb['rule']}: value {f(tb['value'])}, "
                      f"task CI {f(tb['task_ci'])}, condition met: {tb['met']}"]
        L.append("")
    Path(path).write_text("\n".join(L) + "\n")


def main():
    global C10, EXT
    ap = argparse.ArgumentParser()
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--campaign", default=str(C10))
    ap.add_argument("--extension", default=str(RUN / "data/smolvla_nominal/campaign10_m12"),
                    help="m = 12 extension directory (read when it holds finished episodes at a branch time)")
    ap.add_argument("--no-extension", action="store_true")
    ap.add_argument("--synthetic", choices=["planted", "noise"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--qs", default="0.25,0.5")
    ap.add_argument("--out", default=str(RUN / "results/method_own/c10_branch"))
    a = ap.parse_args()
    C10 = Path(a.campaign)
    EXT = None if a.no_extension else Path(a.extension)
    Rs = {str(float(q)): run_q(float(q), a) for q in a.qs.split(",")}
    Q = q53(Rs)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = "c10_q53" + (f"_SYNTHETIC_{a.synthetic}_s{a.seed}" if a.synthetic else "")
    json.dump(dict(created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), results=Rs, q53=Q,
                   synthetic=a.synthetic, seed=a.seed), open(out / f"{stem}.json", "w"), indent=1, default=float)
    write_md(Rs, Q, out / f"{stem}.md")
    print((out / f"{stem}.md").read_text())


if __name__ == "__main__":
    main()
