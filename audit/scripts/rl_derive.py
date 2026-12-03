"""E3: derived detectors from saved files (CPU, no training).

stac_tasknorm (seen folds only, deterministic):
    C_t = cumsum(TCE)[t]; z_t = (C_t - mu_g(t)) / s_g(t), mu_g(t), sd_g(t) = mean / sd (ddof=1) at step t of C_t over
    the TRAIN successes of task g that are still running at t (L > t). s_g(t) = max(sd_g(t), s_pool_g) where
    s_pool_g = pooled-over-steps within-step sd = sqrt(sum_t sum_e (C_et - mu_g(t))^2 / sum_t (n_t - 1)) over steps
    with n_t >= 2; steps with n_t == 1 use s_pool_g; steps beyond the longest train success use the last available
    mu / s. Task with 0 train successes -> statistics of all train successes of all tasks pooled; task with 1 ->
    its own mu, the all-task s_pool (counts recorded).
comp_<f>, compknn_<f> (per seed, f in rl_common.COMP_BASES), per-step logit = prior_logit + evidence logit:
    ev_res*: evidence logit = f (it was trained with the fixed offset b_g).
    ev_bal*: evidence logit = a * f + c, (a, c) fitted on the VALIDATION split by Platt scaling with offset b_g
             (per-step BCE of sigmoid(b_g + a f_t + c) against the episode label, each val episode weight 1 spread
             over its steps; scipy L-BFGS from (1, 0)).
    prior_logit: seen folds b_g (train split, smoothed, = rl_common.task_offsets); unseen folds: comp = global
             train failure-rate logit (constant), compknn = 0.5 * logit(clip(lang_knn, 1e-4, 1 - 1e-4)) + 0.5 *
             global logit, lang_knn = C's baseline score of the episode. Val scores use the same rule as test (seen:
             b_g; unseen: global / knn prior from C's val lang_knn) so that val-derived thresholds match the test
             scale. compknn on seen folds is identical to comp (not written; rl_lib maps it to comp).
    Saved scores = sigmoid(prior_logit + evidence logit) (float64).
Usage: python -B scripts/rl_derive.py --benchmark B [--what all|stac|comp]
Out:   results/runlevel/derived/<B>/<fold>/<det>/[seed<S>/]{scores.npz,episodes.json,val_scores.npz,val_episodes.json,meta.json}
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402
import rl_common as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
ap.add_argument("--what", default="all", choices=["all", "stac", "comp"])
ap.add_argument("--runs", type=Path, default=R.RL / "runs")
ap.add_argument("--out", type=Path, default=R.RL / "derived")
ap.add_argument("--folds", default=None, help="comma list (smoke)")
ap.add_argument("--seeds", default="0,1,2")
a = ap.parse_args()
B = a.benchmark
C.setup_paths(B)
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

FOLDS = a.folds.split(",") if a.folds else C.fold_names(B)
SEEDS = [int(s) for s in a.seeds.split(",")]


def save(d, eps, scores, prefix=""):
    d.mkdir(parents=True, exist_ok=True)
    for s, e in zip(scores, eps):
        assert s.shape == (e["length"],) and np.isfinite(s).all(), d
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                                       for j, s in enumerate(scores)})
    R.dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                               length=int(e["length"])) for e in eps])


def load_npz(p, eps):
    z = np.load(p)
    out = [z[f"episode_{j}"] for j in range(len(eps))]
    for s, e in zip(out, eps):
        assert len(s) == e["length"]
    return out


# ---------------------------------------------------------------- stac_tasknorm
def step_stats(curves):
    """mu(t), sd(t) (nan if n_t < 2), n(t), pooled within-step sd over steps with n_t >= 2."""
    T = max(len(c) for c in curves)
    M = np.full((len(curves), T), np.nan)
    for i, c in enumerate(curves):
        M[i, :len(c)] = c
    n = (~np.isnan(M)).sum(0)
    mu = np.nanmean(M, 0)
    ss = np.nansum((M - mu) ** 2, 0)
    sd = np.where(n >= 2, np.sqrt(ss / np.maximum(n - 1, 1)), np.nan)
    m2 = n >= 2
    s_pool = math.sqrt(ss[m2].sum() / (n[m2] - 1).sum()) if m2.any() and (n[m2] - 1).sum() > 0 else float("nan")
    return mu, sd, n, s_pool


def stac_tasknorm(fold, part):
    tr = part["train"]
    cum = lambda e: np.cumsum(e["raw"][:, 1].astype(np.float32)).astype(np.float64)  # noqa: E731  (= stac_cumsum)
    succ = {}
    for e in tr:
        if int(e["label"]) == 0:
            succ.setdefault(e["task_id"], []).append(cum(e))
    all_curves = [c for v in succ.values() for c in v]
    g_mu, g_sd, g_n, g_pool = step_stats(all_curves)
    stats, info = {}, {}
    for t in sorted({e["task_id"] for e in tr + part["test"] + part["val"]}):
        cs = succ.get(t, [])
        if len(cs) == 0:
            mu, sd, n, pool, src = g_mu, g_sd, g_n, g_pool, "all_tasks(0 train successes)"
        else:
            mu, sd, n, pool = step_stats(cs)
            src = "task"
            if len(cs) == 1:
                pool, src = g_pool, "task_mu+all_tasks_s_pool(1 train success)"
        assert np.isfinite(pool) and pool > 0, (t, pool)
        s = np.where(np.isfinite(sd), np.maximum(sd, pool), pool)
        stats[t] = (mu, s)
        info[t] = dict(n_train_succ=len(cs), source=src, s_pool=pool, T_stats=int(len(mu)),
                       frac_steps_floored=float(np.mean(~np.isfinite(sd) | (sd < pool))))

    def score(e):
        c = cum(e)
        mu, s = stats[e["task_id"]]
        idx = np.minimum(np.arange(len(c)), len(mu) - 1)
        return (c - mu[idx]) / s[idx]
    d = a.out / B / fold / "stac_tasknorm"
    save(d, part["test"], [score(e) for e in part["test"]])
    save(d, part["val"], [score(e) for e in part["val"]], "val_")
    R.dump(d / "meta.json", dict(detector="stac_tasknorm", fold=fold, benchmark=B, tasks=info))
    return info


# ---------------------------------------------------------------- composed
def platt(val_eps, val_f, b):
    """min over (a, c) of sum_e mean_t BCE(y_e, sigmoid(b_e + a f_et + c)) / n_val."""
    F = np.concatenate(val_f)
    Bv = np.concatenate([np.full(len(f), b(e)) for e, f in zip(val_eps, val_f)])
    Y = np.concatenate([np.full(len(f), float(e["label"])) for e, f in zip(val_eps, val_f)])
    W = np.concatenate([np.full(len(f), 1.0 / len(f)) for f in val_f]) / len(val_f)

    def obj(p):
        z = Bv + p[0] * F + p[1]
        # BCE = softplus(z) - y z
        l = np.logaddexp(0, z) - Y * z
        s = 1 / (1 + np.exp(-z)) - Y
        return float((W * l).sum()), np.array([(W * s * F).sum(), (W * s).sum()])
    r = minimize(obj, np.array([1.0, 0.0]), jac=True, method="L-BFGS-B")
    l0 = obj(np.array([1.0, 0.0]))[0]
    return float(r.x[0]), float(r.x[1]), dict(success=bool(r.success), loss=float(r.fun), loss_at_1_0=l0,
                                              nit=int(r.nit), message=str(r.message))


def composed(fold, part, knn_test, knn_val):
    unseen = fold.startswith("unseen")
    out = []
    for base in R.COMP_BASES:
        obj = R.EV_MODELS[base][1]
        for seed in SEEDS:
            rd = a.runs / B / fold / base / f"seed{seed}"
            if not (rd / "result.json").exists():
                continue
            res = json.loads((rd / "result.json").read_text())
            teps = json.loads((rd / "episodes.json").read_text())
            veps = json.loads((rd / "val_episodes.json").read_text())
            assert [e["audit_id"] for e in teps] == [e["audit_id"] for e in part["test"]]
            assert [e["audit_id"] for e in veps] == [e["audit_id"] for e in part["val"]]
            ft = load_npz(rd / "logits.npz", teps)
            fv = load_npz(rd / "val_logits.npz", veps)
            off, glob = res["offsets"], res["global_logit"]
            b_tr = lambda e: off[e["task_id"]] if e["task_id"] in off else glob  # noqa: E731
            assert all(e["task_id"] in off for e in veps), "val task without train offset"
            if obj == "bal":
                A_, c_, pinfo = platt(veps, fv, b_tr)
            else:
                A_, c_, pinfo = 1.0, 0.0, None
            ev_t = [A_ * f + c_ for f in ft]
            ev_v = [A_ * f + c_ for f in fv]
            kinds = [("comp", None)] + ([("compknn", None)] if unseen else [])
            for kind, _ in kinds:
                if not unseen:
                    pr_t = [b_tr(e) for e in teps]
                    pr_v = [b_tr(e) for e in veps]
                    assert all(e["task_id"] in off for e in teps)
                elif kind == "comp":
                    pr_t = [glob] * len(teps)
                    pr_v = [glob] * len(veps)
                else:
                    sh = lambda p: 0.5 * R.logit(min(max(p, 1e-4), 1 - 1e-4)) + 0.5 * glob  # noqa: E731
                    pr_t = [sh(knn_test[e["audit_id"]]) for e in teps]
                    pr_v = [sh(knn_val[e["audit_id"]]) for e in veps]
                st = [1 / (1 + np.exp(-(p + z))) for p, z in zip(pr_t, ev_t)]
                sv = [1 / (1 + np.exp(-(p + z))) for p, z in zip(pr_v, ev_v)]
                d = a.out / B / fold / f"{kind}_{base}" / f"seed{seed}"
                save(d, teps, st)
                save(d, veps, sv, "val_")
                meta = dict(detector=f"{kind}_{base}", base=base, seed=seed, fold=fold,
                            objective=obj, platt_a=A_, platt_c=c_, platt=pinfo,
                            prior=("b_g" if not unseen else ("global" if kind == "comp" else
                                                                             "0.5*logit(lang_knn)+0.5*global")),
                                             global_logit=glob, prior_test_min=float(min(pr_t)),
                                             prior_test_max=float(max(pr_t)))
                R.dump(d / "meta.json", meta)
                R.dump(d / "result.json", meta)   # availability marker for cv_lib.available()
                out.append((f"{kind}_{base}", seed, A_, c_))
    return out


episodes, embeddings, index, EMB_KEY, setting = C.load_benchmark(B)
for fold in FOLDS:
    part, fx = C.build_partition(B, fold, index)
    msg = [f"{B} {fold}:"]
    if a.what in ("all", "stac") and fold.startswith("seen"):
        info = stac_tasknorm(fold, part)
        nfb = sum(1 for v in info.values() if v["source"] != "task")
        msg.append(f"stac_tasknorm ({nfb} tasks with fallback stats)")
    if a.what in ("all", "comp"):
        kd = C.CV / "baselines" / B / fold / "lang_knn"
        knn_t = {e["audit_id"]: float(s[0]) for e, s in zip(json.loads((kd / "episodes.json").read_text()),
                                                            [np.load(kd / "scores.npz")[f"episode_{j}"] for j in
                                                             range(len(part["test"]))])}
        veps_k = json.loads((kd / "val_episodes.json").read_text())
        zv = np.load(kd / "val_scores.npz")
        knn_v = {e["audit_id"]: float(zv[f"episode_{j}"][0]) for j, e in enumerate(veps_k)}
        res = composed(fold, part, knn_t, knn_v)
        neg = [r for r in res if r[2] < 0]
        msg.append(f"{len(res)} composed score sets" + (f"; NEGATIVE Platt slope: {neg}" if neg else ""))
    print(" ".join(msg), flush=True)
print("DERIVE_DONE", B)
