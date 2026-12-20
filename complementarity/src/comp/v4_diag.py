"""V4 diagnostics (POST HOC, exploratory; docs/plan/PLAN_1223_V4_DIAG.md sections 3 and 4): score aggregation on the
stored per-call risks of the E1 models, and the estimates of one label-permutation replicate.

Everything here is post hoc: it was written after the V4 results were seen. It changes no V4 reading.

Model files (one directory, same layout as $COMP_WORK/v4/e1/models/ and $COMP_WORK/v4/diag/perm/r<rr>/models/):
  <arm>-<labels>-<group>-c25-f<fold>-s<seed>-<cfg>.npz  meta (json), percall (3000, 25) float32 sigmoid risks (NaN
  beyond the episode length), part (3000,) int8 (2 = test of this fold), keys_sha.
The stored BCE models of the main run ($COMP_WORK/rq3/runs/main/models/, arm 'stored', labels 'true') are named
lstm-<group>-c25-f<fold>-s<seed>-<cfg>.npz (comp.rq3_train.model_id) and have the same fields.

Selection (as complementarity/scripts/v4_eval.py): per (arm, labels, group, fold, seed) the grid configuration with
the lowest validation BCE ('val_loss' in meta), ties by configuration name. Out-of-fold (OOF): each episode takes the
per-call risks of the model whose test fold holds its scene.

Aggregations of the per-call risks p_0..p_24 (calls 0..24 only):
  max    max_t p_t (the original E1 metric; = comp.rq3_train.running_max_at(., 25))
  last   p_24
  mean   mean of p_0..p_24
  last5  mean of p_20..p_24
For an episode with fewer than 25 valid calls 'last' is its last valid call in the window, 'mean' and 'last5' skip
missing calls (last5 is NaN with fewer than 21 calls). Both members of the 815 test pairs have all 25 calls, so the
estimates use the definitions above exactly (checked by pair_valid_calls()).

Pair values, seed means and the bootstrap are those of v4_eval.py: 1 / 0.5 / 0 with tolerance 1e-6, mean over the
3 training seeds per pair, mean over pairs; 2,000 resamples of scenes within task (comp.pairs.boot_weights(), seed
20261118, scheme 'init'), 95 % percentile interval; differences per pair and per resample on the same pairs.
"""
from __future__ import annotations

import json
import warnings
from functools import lru_cache
from pathlib import Path

import numpy as np

from comp import pairs as CP, rq3_data as RD, rq3_train as RT

C = 25
TOL = 1e-6
SEEDS = (0, 1, 2)
AGGS = ("max", "last", "mean", "last5")
GROUPS = ("M4", "M7")
QUANTITIES = ("HYB-M4", "HYB-M7", "BCE-M4", "BCE-M7", "G-HYB", "G-BCE", "I", "D4", "D7")


# ----------------------------------------------------------------------------------------------------------------
# aggregations (input: per-call risks (..., >= 25) with NaN for calls that do not exist)
def _window(pc) -> np.ndarray:
    return np.asarray(pc, np.float64)[..., :C]


def agg_max(pc) -> np.ndarray:
    return RT.running_max_at(pc, C)


def agg_last(pc) -> np.ndarray:
    x = _window(pc)
    n = np.isfinite(x).sum(-1)
    if (n == 0).any():
        raise ValueError("an episode has no valid call in the window")
    return np.take_along_axis(x, (n - 1)[..., None], axis=-1)[..., 0]


def agg_mean(pc) -> np.ndarray:
    x = _window(pc)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(x, axis=-1)


def agg_last5(pc) -> np.ndarray:
    x = _window(pc)[..., C - 5:]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(x, axis=-1)


AGG_FN = {"max": agg_max, "last": agg_last, "mean": agg_mean, "last5": agg_last5}
AGG_DEF = {"max": "max of p_0..p_24 (original E1 metric)", "last": "p_24", "mean": "mean of p_0..p_24",
           "last5": "mean of p_20..p_24"}


def aggregate(pc, name: str) -> np.ndarray:
    return AGG_FN[name](pc)


# ----------------------------------------------------------------------------------------------------------------
# model files, selection, OOF per-call matrices
def model_id(arm: str, labels: str, group: str, fold: int, seed: int, cfg: str) -> str:
    if arm == "stored":
        assert labels == "true", "the stored main-run models have true labels only"
        return RT.model_id("lstm", group, C, fold, seed, cfg)
    return f"{arm}-{labels}-{group}-c{C}-f{fold}-s{seed}-{cfg}"


def stored_models_dir() -> Path:
    return RD.default_root() / "runs" / "main" / "models"


def select(models_dir, arm: str, labels: str, group: str, fold: int, seed: int) -> dict:
    """Selected configuration of one (arm, labels, group, fold, seed): lowest validation BCE, ties by name."""
    md = Path(models_dir)
    metas = {}
    for cfg in RT.probe_configs("lstm"):
        p = md / f"{model_id(arm, labels, group, fold, seed, cfg)}.npz"
        if not p.exists():
            raise FileNotFoundError(f"incomplete grid: {p.name}")
        metas[cfg] = RT.read_meta(p)
    best = min(metas, key=lambda k: (metas[k]["val_loss"], k))
    m = metas[best]
    return dict(arm=arm, labels=labels, group=group, fold=fold, seed=seed, cfg=best,
                id=model_id(arm, labels, group, fold, seed, best), val_bce=float(m["val_loss"]),
                best_epoch=int(m["best_epoch"]), epochs_run=int(m["epochs_run"]),
                val_bce_grid={k: float(v["val_loss"]) for k, v in sorted(metas.items())})


def load_oof_percall(models_dir, arm: str, labels: str, group: str, keys_sha: str | None = None,
                     n: int = 3000) -> tuple:
    """(pc, sel): pc = (3, n, 25) float32 out-of-fold per-call risks of the selected configurations (rows = training
    seeds 0, 1, 2); sel = list of the 15 selection dicts (select()). Every episode gets exactly one test fold."""
    md = Path(models_dir)
    pc = np.full((len(SEEDS), n, C), np.nan, np.float32)
    filled = np.zeros((len(SEEDS), n), bool)
    sel = []
    for fold in range(RD.N_FOLDS):
        for si, seed in enumerate(SEEDS):
            s = select(md, arm, labels, group, fold, seed)
            with np.load(md / f"{s['id']}.npz", allow_pickle=False) as z:
                x, part = z["percall"], z["part"]
                if keys_sha is not None and str(z["keys_sha"]) != keys_sha:
                    raise AssertionError(f"{s['id']}: episode order differs")
            assert x.shape == (n, C), (s["id"], x.shape)
            te = np.flatnonzero(part == RD.PART_TEST)
            assert not filled[si, te].any(), f"{s['id']}: an episode is in two test folds"
            pc[si, te] = x[te]
            filled[si, te] = True
            sel.append(s)
    assert filled.all(), f"{arm} {labels} {group}: an episode has no test fold"
    return pc, sel


# ----------------------------------------------------------------------------------------------------------------
# pairs and bootstrap
@lru_cache(maxsize=1)
def pair_context() -> dict:
    """The 815 test pairs (comp.pairs.build_pairs(25)) as dataset rows, with the test fold of every pair."""
    d = RD.load_dataset()
    P = CP.build_pairs(C)
    kix = d.key_index()
    f_rows = np.array([kix[k] for k in P.f_key])
    s_rows = np.array([kix[k] for k in P.s_key])
    pf = d.fold[f_rows]
    assert np.array_equal(pf, d.fold[s_rows]), "pair members in different test folds"
    return dict(d=d, P=P, f_rows=f_rows, s_rows=s_rows, pair_fold=pf, keys_sha=RD.keys_sha(d.keys))


def pair_values(scores: np.ndarray, ctx: dict) -> np.ndarray:
    """(3, n_pairs) per-seed pair values of (3, N) episode scores."""
    return np.stack([CP.compare_scores(x[ctx["f_rows"]], x[ctx["s_rows"]], TOL) for x in scores])


def stat(v: np.ndarray, ctx: dict) -> dict:
    """Pair mean, scene-bootstrap 95 % interval and bootstrap standard error of (n_pairs,) values."""
    v = np.asarray(v, float)
    bt = CP.bootstrap_distribution(v, ctx["P"], "init")
    lo, hi = CP.percentile_ci(bt, 0.95)
    b = bt[np.isfinite(bt)]
    return dict(value=float(v.mean()), lo95=lo, hi95=hi, boot_se=float(np.std(b, ddof=1)),
                folds=[float(v[ctx["pair_fold"] == f].mean()) for f in range(RD.N_FOLDS)])


def pair_valid_calls(pc: np.ndarray, ctx: dict) -> dict:
    """Both members of every pair have all 25 calls (dataset lengths and finite per-call risks of every seed)."""
    d = ctx["d"]
    rows = np.concatenate([ctx["f_rows"], ctx["s_rows"]])
    fin = np.isfinite(pc[:, rows, :C])
    return dict(L_ge_25=bool((d.L[rows] >= C).all()), n_calls_ge_25=bool((d.n_calls[rows] >= C).all()),
                percall_all_finite=bool(fin.all()), n_pair_members=int(len(np.unique(rows))))


# ----------------------------------------------------------------------------------------------------------------
def contains0(s: dict) -> bool:
    return s["lo95"] <= 0 <= s["hi95"]


def conditions(q: dict) -> dict:
    """Conditions (a)-(d) of PLAN_1223_V4.md section 3.5 evaluated on the intervals of q (one aggregation)."""
    a4 = q["HYB-M4"]["lo95"] <= 0.5
    a7 = q["HYB-M7"]["lo95"] <= 0.5
    return {"a_M4_lo_not_above_0.5": a4, "a_M7_lo_not_above_0.5": a7, "a": a4 and a7,
            "b_G_hybrid_contains_0": contains0(q["G-HYB"]), "c_I_contains_0": contains0(q["I"]),
            "d_M4_hyb_minus_bce_contains_0": contains0(q["D4"]), "d_M7_hyb_minus_bce_contains_0": contains0(q["D7"])}


def estimates_from_scores(S: dict, ctx: dict) -> tuple:
    """S = {(col, group): (3, N) episode scores} with col in ('hyb', 'bce'). Returns (quantities, V) where
    quantities[name] = dict(value, seeds, folds, lo95, hi95, boot_se) and V = per-seed pair values.
    Seed means are combined in the same order as v4_eval.py (M = V.mean(0), then differences)."""
    V = {k: pair_values(sc, ctx) for k, sc in S.items()}
    M = {k: v.mean(0) for k, v in V.items()}
    h4, h7, b4, b7 = ("hyb", "M4"), ("hyb", "M7"), ("bce", "M4"), ("bce", "M7")

    def combos(X):
        return {"HYB-M4": X[h4], "HYB-M7": X[h7], "BCE-M4": X[b4], "BCE-M7": X[b7],
                "G-HYB": X[h7] - X[h4], "G-BCE": X[b7] - X[b4], "I": (X[h7] - X[h4]) - (X[b7] - X[b4]),
                "D4": X[h4] - X[b4], "D7": X[h7] - X[b7]}

    mean_vec = combos(M)
    seed_vec = combos(V)               # (3, n_pairs) each
    q = {}
    for name in QUANTITIES:
        st = stat(mean_vec[name], ctx)
        st["seeds"] = [float(x) for x in seed_vec[name].mean(1)]
        q[name] = st
    return q, V


def replicate_estimates(models_dir, labels: str, aggs=AGGS, bce: str = "bce0", stored_dir=None,
                        return_scores: bool = False) -> dict:
    """Estimates of one models directory and one label scheme.

    Columns: Hybrid = arm 'hybrid'; BCE column = arm 'bce0' of the same directory (bce='bce0', the lambda = 0 fits)
    or the stored main-run BCE models (bce='stored', true labels only; directory stored_dir, default
    $COMP_WORK/rq3/runs/main/models). Groups M4 and M7.

    Returns {'labels', 'bce', 'models_dir', 'estimates': {agg: {quantity: {value, seeds[3], folds[5], lo95, hi95,
    boot_se}}}, 'conditions': {agg: {...}}, 'selected': [selection dicts], 'valid_calls': {...}} and, with
    return_scores, 'percall' {(col, group): (3, N, 25)} and 'pair_values' {agg: {(col, group): (3, n_pairs)}}.
    Quantities: HYB-M4, HYB-M7, BCE-M4, BCE-M7 (same-scene AUROC), G-HYB, G-BCE (M7 - M4), I = G-HYB - G-BCE,
    D4, D7 (Hybrid minus BCE column)."""
    ctx = pair_context()
    N = ctx["d"].N
    pcs, sel, valid = {}, [], {}
    for col in ("hyb", "bce"):
        for g in GROUPS:
            if col == "hyb":
                arm, lab, md = "hybrid", labels, models_dir
            elif bce == "stored":
                arm, lab, md = "stored", "true", (stored_dir or stored_models_dir())
            else:
                arm, lab, md = bce, labels, models_dir
            pc, s = load_oof_percall(md, arm, lab, g, ctx["keys_sha"], N)
            pcs[(col, g)] = pc
            sel += s
            valid[f"{arm}.{lab}.{g}"] = pair_valid_calls(pc, ctx)
    out = dict(labels=labels, bce=bce, models_dir=str(models_dir), estimates={}, conditions={}, selected=sel,
               valid_calls=valid)
    pv = {}
    for a in aggs:
        S = {k: aggregate(pc, a) for k, pc in pcs.items()}
        q, V = estimates_from_scores(S, ctx)
        out["estimates"][a] = q
        out["conditions"][a] = conditions(q)
        pv[a] = V
    if return_scores:
        out["percall"] = pcs
        out["pair_values"] = pv
    return out


# ----------------------------------------------------------------------------------------------------------------
# within-episode variation of the per-call risks (descriptive)
def episode_variation(pc: np.ndarray) -> dict:
    """Per (seed, episode) of (3, n, 25) per-call risks: sd (ddof 0) over valid calls, max - mean, first peak call,
    number of valid calls."""
    x = _window(pc)
    fin = np.isfinite(x)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        sd = np.nanstd(x, axis=-1)
        mx = np.nanmax(x, axis=-1)
        mn = np.nanmean(x, axis=-1)
    peak = np.argmax(np.where(fin, x, -np.inf), axis=-1)     # first call that reaches the maximum
    return dict(sd=sd, max_minus_mean=mx - mn, peak=peak, n_valid=fin.sum(-1))


def variation_rows(pc: np.ndarray, ctx: dict) -> tuple:
    """(rows, paired): rows = one dict per true outcome of the pair members (unique episodes of the failure ends and
    of the success ends of the 815 pairs; per seed, then the mean over the 3 seeds); paired = share of pairs whose
    failure end has the larger within-episode sd (ties 0.5; per seed, seed mean per pair) with its interval."""
    d = ctx["d"]
    ev = episode_variation(pc)
    rows = []
    for end, r in (("failure", ctx["f_rows"]), ("success", ctx["s_rows"])):
        u = np.unique(r)
        per = []
        for si in range(len(SEEDS)):
            pk = ev["peak"][si, u]
            per.append(dict(sd_mean=ev["sd"][si, u].mean(), max_minus_mean_mean=ev["max_minus_mean"][si, u].mean(),
                            peak_mean=pk.mean(), peak_median=float(np.median(pk)), share_peak_call0=(pk == 0).mean(),
                            share_peak_ge20=(pk >= 20).mean()))
        row = dict(end=end, n_episodes=int(len(u)), n_pair_slots=int(len(r)))
        for k in per[0]:
            row[k] = float(np.mean([p[k] for p in per]))
            for si in range(len(SEEDS)):
                row[f"{k}_s{si}"] = float(per[si][k])
        nv = ev["n_valid"][:, u]
        row.update(valid_calls_mean=float(nv.mean()), valid_calls_min=int(nv.min()),
                   total_calls_mean=float(d.n_calls[u].mean()), total_calls_median=float(np.median(d.n_calls[u])))
        rows.append(row)
    v = np.stack([CP.compare_scores(ev["sd"][si, ctx["f_rows"]], ev["sd"][si, ctx["s_rows"]], 0.0)
                  for si in range(len(SEEDS))])
    st = stat(v.mean(0), ctx)
    paired = dict(end="pair: failure sd > success sd", n_pairs=int(len(ctx["f_rows"])),
                  share_fail_sd_larger=st["value"], lo95=st["lo95"], hi95=st["hi95"], boot_se=st["boot_se"],
                  **{f"share_fail_sd_larger_s{si}": float(v[si].mean()) for si in range(len(SEEDS))})
    return rows, paired


def to_jsonable(o):
    """json.dumps helper for the result dicts (tuple keys become 'a.b')."""
    if isinstance(o, dict):
        return {(".".join(map(str, k)) if isinstance(k, tuple) else k): to_jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [to_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def dumps(o) -> str:
    return json.dumps(to_jsonable(o), indent=1)
