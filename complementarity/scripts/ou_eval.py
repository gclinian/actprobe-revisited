"""One-update monitor U (phase 2, addendum section B; EXPLORATORY): configuration selection, per-episode score files
and every evaluation of B5-B7.

  # 1) per-episode score files (selection by validation loss per (variant, cutoff, fold, seed))
  $COMP_PY -B complementarity/scripts/ou_eval.py scores --run main --variants every,last --cutoffs 13,25
  # 2) results (run by the agent that owns the results; NOT run in X2a)
  $COMP_PY -B complementarity/scripts/ou_eval.py report --run main --variants every,last --cutoffs 13,25 \
      --pairings within --b7 pending --out $COMP_WORK/out/07_one_update
  # 3) B7 shuffled-label control
  $COMP_PY -B complementarity/scripts/ou_eval.py scores --run negctl --variants every --cutoffs 25
  $COMP_PY -B complementarity/scripts/ou_eval.py negctl --run negctl --variants every --cutoffs 25 --out $COMP_WORK/out/07_one_update
  # label-free checks of the stored M4 file (no AUROC): running max of the stored per-call scores == stored score
  $COMP_PY -B complementarity/scripts/ou_eval.py m4check --cutoffs 13,25 --out <dir>

Score file <root>/scores/<run>/ou-<variant>-c<c>.npz (root default $COMP_WORK/ou):
  keys (N,), test_fold (N,), seeds (S,), n_calls (N,), part (5, N)
  stale_allfolds, fresh_allfolds (5, S, N, c)  per-call sigmoid scores of every fold's selected model, NaN beyond L
  uR, uF, rR, rF (S, N)   from the TEST-FOLD model only (comp.one_update.current_scores; NaN where L < c)
  config (5, S), val_loss (5, S)  selected grid configuration and its validation loss
plus .meta.json (per fold and seed: the four validation losses, chosen configuration, epochs, times, peak memory).

Pairings. 'within' = the phase-1 same-scene pairs of comp.pairs (build_pairs(c): 1,190 / 188 at c = 13, 815 / 151 at
c = 25) and its bootstrap (2,000 resamples within task by scene, seed 20261118; 95 % and 97.5 %; task-level).
'cross' and 'same_task' (addendum A2) come from comp.pairing (another work item); ExternalPairing below is the adapter
and states the interface it expects. Every comparison is computed on the same pairs and the same resamples.

The tie tolerance of learned scores is 1e-6 (pre-registration section 2). Pair values of the three training seeds are
averaged per pair before the bootstrap (comp.pairs convention).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from comp import pairs as CP, rq3_data as RD, rq3_train as RT

TOL = 1e-6
DELTA = 0.03            # practical threshold of pre-registration section 7 (AUROC, 0-1 scale), used by B9
EPS_P = 1e-7            # probability clip for the log loss
ITEMS = ("uR", "uF", "rR", "rF")


def strs(s):
    return [x for x in str(s).split(",") if x]


def ints(s):
    return [int(x) for x in strs(s)]


def ou_root(a) -> Path:
    return Path(a.root)


def scores_path(a, variant, c, run=None) -> Path:
    return ou_root(a) / "scores" / (run or a.run) / f"ou-{variant}-c{c}.npz"


# ----------------------------------------------------------------------------------------------------------------
# 1) selection and score files
def collect(models_dir: Path, variant: str, c: int, seeds: list, ds_keys: np.ndarray, n_calls: np.ndarray) -> dict:
    """Selected configuration per (fold, seed) and the per-episode arrays (see the module docstring)."""
    from comp import one_update as OU
    S, F_, N = len(seeds), RD.N_FOLDS, len(ds_keys)
    out = dict(config=np.empty((F_, S), dtype=object), val_loss=np.zeros((F_, S)), meta=[],
               part=np.zeros((F_, N), np.int8), stale_allfolds=np.full((F_, S, N, c), np.nan, np.float32),
               fresh_allfolds=np.full((F_, S, N, c), np.nan, np.float32))
    for f in range(F_):
        for si, s in enumerate(seeds):
            cfg, meta, losses = OU.select_config(models_dir, variant, c, f, s)
            with np.load(models_dir / f"{OU.model_id(variant, c, f, s, cfg)}.npz", allow_pickle=False) as z:
                assert str(z["keys_sha"]) == RD.keys_sha(ds_keys), "model file and dataset differ in episode order"
                out["part"][f] = z["part"]
                out["stale_allfolds"][f, si] = z["stale"]
                out["fresh_allfolds"][f, si] = z["fresh"]
            out["config"][f, si] = cfg
            out["val_loss"][f, si] = meta["val_loss"]
            all_m = [RT.read_meta(models_dir / f"{OU.model_id(variant, c, f, s, g['cfg'])}.npz")
                     for g in RT.grid_configs()]
            out["meta"].append(dict(fold=f, seed=s, chosen=cfg, chosen_val_loss=meta["val_loss"], val_losses=losses,
                                    val_parts_chosen=meta.get("val_parts"),
                                    train_time_s=[m["train_time_s"] for m in all_m],
                                    epochs_run=[m["epochs_run"] for m in all_m],
                                    best_epoch=[m["best_epoch"] for m in all_m],
                                    peak_gpu_mem_reserved_mib=[m.get("peak_gpu_mem_reserved_mib") for m in all_m],
                                    shuffle=meta.get("shuffle_labels"), y_fit_sha=meta.get("y_fit_sha"),
                                    n_params=meta.get("n_params")))
    assert np.all((out["part"] == RD.PART_TEST).sum(0) == 1), "every episode must be in exactly one test fold"
    tf = np.argmax(out["part"] == RD.PART_TEST, axis=0)
    ar = np.arange(N)
    st = out["stale_allfolds"][tf, :, ar].transpose(1, 0, 2)          # (S, N, c) test-fold model
    fr = out["fresh_allfolds"][tf, :, ar].transpose(1, 0, 2)
    cur = OU.current_scores(st, fr, c)
    out.update(cur, keys=ds_keys, test_fold=tf, seeds=np.array(seeds), n_calls=n_calls)
    # consistency: current scores exist exactly for the episodes with at least c calls
    has = np.minimum(n_calls, RD.T_MAX) >= c
    assert np.all(np.isfinite(cur["uR"][:, has])) and np.all(np.isnan(cur["uR"][:, ~has]))
    return out


def write_scores(a, variant, c, run=None) -> dict:
    d = RD.load_dataset(a.dataset)
    o = collect(ou_root(a) / "runs" / (run or a.run) / "models", variant, c, ints(a.seeds), d.keys, d.n_calls)
    p = scores_path(a, variant, c, run)
    p.parent.mkdir(parents=True, exist_ok=True)
    arrs = {k: v for k, v in o.items() if k not in ("meta", "config")}
    arrs["config"] = o["config"].astype(str)
    tmp = p.with_name(f".{p.stem}.tmp.npz")
    np.savez(tmp, **arrs)
    tmp.replace(p)
    p.with_suffix(".meta.json").write_text(json.dumps(o["meta"], indent=1))
    return o


def load_scores(a, variant, c, run=None) -> dict:
    with np.load(scores_path(a, variant, c, run), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def seed_dicts(keys, arr) -> list:
    """(S, N) array -> [ {key: score} per seed ] (comp.pairs input format)."""
    return [dict(zip(keys, np.asarray(x, float).tolist())) for x in arr]


def cmd_scores(a):
    for c in ints(a.cutoffs):
        for v in strs(a.variants):
            o = write_scores(a, v, c)
            print(f"{a.run} {v} c={c}: configs {dict(zip(*np.unique(o['config'].astype(str), return_counts=True)))}")


# ----------------------------------------------------------------------------------------------------------------
# 2) pairings
class WithinScene:
    """Phase-1 same-scene pairs and bootstrap (comp.pairs, never re-implemented)."""
    name = "within"

    def __init__(self, c: int):
        self.c = c
        self.P = CP.build_pairs(c)

    def value_matrix(self, seed_scores: list) -> np.ndarray:
        return CP.pair_value_matrix(seed_scores, self.P, TOL)

    def bootstrap(self, values: np.ndarray) -> CP.Stat:
        return CP.bootstrap(values, self.P)

    def per_task(self, values: np.ndarray) -> pd.DataFrame:
        return CP.per_task(values, self.P)

    def task_of_pairs(self) -> np.ndarray:
        return np.asarray(self.P.task)

    def episodes(self) -> set:
        return set(self.P.f_key) | set(self.P.s_key)


class ExternalPairing:
    """Adapter for comp.pairing (addendum A2: 'cross' = same task, same test fold, different scenes; 'same_task' =
    within + cross). Expected interface of comp.pairing (adapt the three calls below to the real names once that
    module exists):
        pairs = comp.pairing.build_pairs(c, kind)      # object with arrays f_key, s_key, task (one entry per pair)
        stat  = comp.pairing.bootstrap(values, pairs)  # comp.pairs.Stat-like: .point, .lo(scheme, level), .row()
                                                       # (scene weights w_i for within, w_i * w_j for cross pairs)
    Pair values are computed here with comp.pairs.compare_scores (tie tolerance 1e-6)."""

    def __init__(self, c: int, kind: str):
        try:
            from comp import pairing as PG
        except ImportError as e:
            raise NotImplementedError("comp.pairing is not available yet; only --pairings within works") from e
        for fn in ("build_pairs", "bootstrap"):
            if not hasattr(PG, fn):
                raise NotImplementedError(f"comp.pairing has no {fn}(); adapt ExternalPairing to its interface")
        self.PG, self.c, self.name = PG, c, kind
        self.P = PG.build_pairs(c, kind)

    def value_matrix(self, seed_scores: list) -> np.ndarray:
        rows = []
        for s in seed_scores:
            av = np.fromiter((s[k] for k in self.P.f_key), float, len(self.P.f_key))
            bv = np.fromiter((s[k] for k in self.P.s_key), float, len(self.P.s_key))
            rows.append(CP.compare_scores(av, bv, TOL))
        return np.stack(rows)

    def bootstrap(self, values: np.ndarray):
        return self.PG.bootstrap(values, self.P)

    def per_task(self, values: np.ndarray) -> pd.DataFrame:
        df = pd.DataFrame(dict(task=np.asarray(self.P.task), v=np.asarray(values, float)))
        g = df.groupby("task")
        return pd.DataFrame(dict(n_pairs=g.size(), share=g.v.mean())).reset_index()

    def task_of_pairs(self) -> np.ndarray:
        return np.asarray(self.P.task)

    def episodes(self) -> set:
        return set(self.P.f_key) | set(self.P.s_key)


def get_pairing(kind: str, c: int):
    return WithinScene(c) if kind == "within" else ExternalPairing(c, kind)


# ----------------------------------------------------------------------------------------------------------------
# 3) statistics
def auroc_row(pairing, seed_scores: list, label: str) -> dict:
    M = pairing.value_matrix(seed_scores)
    st = pairing.bootstrap(M.mean(0))
    r = dict(item=label, **st.row())
    for i in range(M.shape[0]):
        r[f"seed{i}"] = float(M[i].mean())
    if M.shape[0] > 1:
        r["sd_seeds"] = float(np.std([M[i].mean() for i in range(M.shape[0])], ddof=1))
    return r, M


def contrast_row(pairing, MA: np.ndarray, MB: np.ndarray, label: str) -> dict:
    """AUROC(A) - AUROC(B): seed-mean pair values of A minus those of B, same pairs and resamples; per seed: seed s of A
    minus seed s of B (U and the M4 baseline both have training seeds 0-2 with the same seed_int per (seed, fold, c))."""
    st = pairing.bootstrap(MA.mean(0) - MB.mean(0))
    r = dict(item=label, **st.row())
    if MA.shape[0] == MB.shape[0]:
        for i in range(MA.shape[0]):
            r[f"paired_seed{i}"] = float((MA[i] - MB[i]).mean())
    return r


def per_task_rows(pairing, MA, MB, label) -> list:
    rows = []
    diff = MA.mean(0) - MB.mean(0)
    pt = pairing.per_task(diff)
    task = pairing.task_of_pairs()
    for t in pt.itertuples():
        m = task == t.task
        r = dict(item=label, task=t.task, n_pairs=int(t.n_pairs), n_cells=int(getattr(t, "n_cells", -1)),
                 delta=float(t.share), auroc_a=float(MA.mean(0)[m].mean()), auroc_b=float(MB.mean(0)[m].mean()))
        if MA.shape[0] == MB.shape[0]:
            for i in range(MA.shape[0]):
                r[f"paired_seed{i}"] = float((MA[i] - MB[i])[m].mean())
        rows.append(r)
    return rows


def episode_bootstrap(values: np.ndarray, cell_id: np.ndarray, levels=CP.LEVELS, schemes=CP.SCHEMES) -> CP.Stat:
    """Mean of a per-EPISODE quantity with the comp.pairs resamples applied to episodes: an episode of cell g gets the
    weight of cell g in a resample ('init': scenes resampled within task; 'task': tasks resampled). cell_id indexes
    comp.pairs.cells() (as comp.rq3_data)."""
    v = np.asarray(values, float)
    g = np.asarray(cell_id)
    assert v.shape == g.shape and np.isfinite(v).all()
    W = CP.boot_weights()
    G = W["init"].shape[1]
    S_ = np.bincount(g, weights=v, minlength=G)
    N_ = np.bincount(g, minlength=G).astype(float)
    cl, g_task, _ = CP.cells()
    st = CP.Stat(point=float(v.mean()), n_pairs=len(v), n_cells=len(np.unique(g)),
                 n_tasks=len(np.unique(g_task[g])), values=v)
    for sc in schemes:
        den = W[sc] @ N_
        bt = np.where(den > 0, (W[sc] @ S_) / np.maximum(den, 1e-12), np.nan)
        for lv in levels:
            st.ci[(sc, lv)] = CP.percentile_ci(bt, lv)
    return st


def log_loss_ep(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, float), EPS_P, 1 - EPS_P)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def calibration_rows(uR: np.ndarray, uF: np.ndarray, y: np.ndarray, cell_id: np.ndarray, running: np.ndarray) -> list:
    """B6: log-loss improvement (stale - fresh) and Brier difference (stale - fresh) over the test episodes still
    running at c (running mask). uR, uF: (S, N) test-fold scores. Per episode the seed mean, then the episode mean with
    scene-level (and task-level) intervals. Positive = the fresh frame lowers the loss."""
    m = np.asarray(running, bool)
    yy = np.asarray(y, float)[m]
    llR = np.mean([log_loss_ep(x[m], yy) for x in uR], axis=0)
    llF = np.mean([log_loss_ep(x[m], yy) for x in uF], axis=0)
    brR = np.mean([(x[m] - yy) ** 2 for x in uR], axis=0)
    brF = np.mean([(x[m] - yy) ** 2 for x in uF], axis=0)
    rows = []
    for name, v in (("log loss stale (uR)", llR), ("log loss fresh (uF)", llF),
                    ("log loss improvement uR - uF", llR - llF), ("Brier stale (uR)", brR),
                    ("Brier fresh (uF)", brF), ("Brier improvement uR - uF", brR - brF)):
        st = episode_bootstrap(v, np.asarray(cell_id)[m])
        r = st.row()
        r["n_episodes"] = r.pop("n_pairs")
        rows.append(dict(item=name, **r))
    for i in range(len(uR)):
        rows.append(dict(item=f"log loss improvement uR - uF seed{i}",
                         point=float((log_loss_ep(uR[i][m], yy) - log_loss_ep(uF[i][m], yy)).mean()),
                         n_episodes=int(m.sum())))
    return rows


def absdiff_rows(uR: np.ndarray, uF: np.ndarray, running: np.ndarray) -> list:
    """Label-free: distribution of |uF - uR| over the test episodes still running at c (pooled seeds and per seed)."""
    m = np.asarray(running, bool)
    rows = []
    for lab, x in [("pooled", np.abs(uF[:, m] - uR[:, m]).ravel())] + \
                  [(f"seed{i}", np.abs(uF[i, m] - uR[i, m])) for i in range(len(uR))]:
        q = np.quantile(x, [0.1, 0.25, 0.5, 0.75, 0.9, 0.99])
        rows.append(dict(set=lab, n=int(len(x)), mean=float(x.mean()), q10=q[0], q25=q[1], median=q[2], q75=q[3],
                         q90=q[4], q99=q[5], max=float(x.max()), frac_gt_1e6=float((x > 1e-6).mean()),
                         frac_gt_001=float((x > 0.01).mean()), frac_gt_005=float((x > 0.05).mean())))
    return rows


def verdict_b9(lo: float, hi: float, b7_pass, delta: float = DELTA) -> str:
    """Addendum B9 (= pre-registration section 7 table with delta = 0.03) applied mechanically to the 95 % [init]
    interval of Delta-Update. b7_pass: True, False or None (not all B7 checks known yet)."""
    if b7_pass is False:
        return "not judged (a B7 check failed)"
    if lo > 0:
        return "supports: one look at the current frame improves this monitor's prediction (lower end > 0)"
    if lo <= 0 <= hi and hi >= delta:
        return "insufficient evidence; a practically relevant gain is still possible (interval contains 0, upper >= delta)"
    if hi < delta:
        return ("limited gain (< delta); only a positive gain of this size is excluded, not equivalence" if b7_pass
                else "limited gain (< delta) IF every B7 check passes (pending)")
    return "no rule matches"


# ----------------------------------------------------------------------------------------------------------------
# 4) the same-scoring M4 baseline (stored phase-1 model, not retrained)
def m4_scores(rq3_root: Path, c: int) -> dict:
    """Current score of the stored M4 at call c-1 (test-fold model) and its stored running max.
    percall_allfolds of rq3/scores/main/lstm-M4-c<c>.npz at the episode's test fold. Label-free check: the running max
    of those per-call scores reproduces the stored 'score' (max abs difference returned)."""
    with np.load(rq3_root / "scores" / "main" / f"lstm-M4-c{c}.npz", allow_pickle=False) as z:
        keys = z["keys"].astype(str)
        tf = z["test_fold"]
        pc = z["percall_allfolds"][tf, :, np.arange(len(keys))].transpose(1, 0, 2)     # (S, N, c)
        score = z["score"]
        seeds = z["seeds"]
    rmax = RT.running_max_at(pc, c)
    cur = pc[..., c - 1].astype(float)
    has = np.isfinite(cur).all(0)
    return dict(keys=keys, test_fold=tf, seeds=seeds, uM4=cur, rM4=score, has=has,
                runmax_vs_stored_maxdiff=float(np.abs(rmax - score).max()))


def m4_published_check(a, c: int, m4: dict) -> dict:
    """Uses labels: same-scene AUROC of the stored M4 running-max score vs the published value in
    complementarity/results/03_rq3_novision/auroc_main.csv (must agree within 1e-4)."""
    st = CP.evaluate(seed_dicts(m4["keys"], m4["rM4"]), c, TOL)
    pub = pd.read_csv(Path(a.repo) / "complementarity/results/03_rq3_novision/auroc_main.csv")
    p = pub[(pub.probe == "lstm") & (pub.group == "M4") & (pub.c == c)].iloc[0]
    return dict(c=c, auroc_recomputed=st.point, auroc_published=float(p.point),
                abs_diff=abs(st.point - float(p.point)), init_lo=st.lo("init"), init_lo_published=float(p.init_lo),
                pass_=abs(st.point - float(p.point)) < 1e-4)


# ----------------------------------------------------------------------------------------------------------------
def cmd_m4check(a):
    """Label-free: the running max of the stored M4 per-call test-fold scores equals the stored score; how many
    episodes have a call c-1."""
    rows = []
    for c in ints(a.cutoffs):
        m4 = m4_scores(Path(a.rq3_root), c)
        rows.append(dict(c=c, runmax_vs_stored_maxdiff=m4["runmax_vs_stored_maxdiff"],
                         n_with_call_c_minus_1=int(m4["has"].sum()), n_seeds=len(m4["seeds"])))
    df = pd.DataFrame(rows)
    print(df.to_string())
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        df.to_csv(Path(a.out) / "m4_labelfree_check.csv", index=False)


def cmd_report(a):
    """B5-B6 results (EXPLORATORY). Writes into --out:
       one_update_scores[_<run>].csv     AUROC of uF, uR, rF, rR, M4 current, M4 running max (per pairing, variant, c)
       one_update_paired_ci[_<run>].csv  uF - uR (Delta-Update), rF - rR, uF - M4cur, uR - M4cur; B9 reading for the
                                         primary row (variant every, c = 25, within) only
       one_update_per_task[_<run>].csv, one_update_calibration[_<run>].csv, one_update_absdiff[_<run>].csv,
       one_update_donor[_<run>].csv (if donor files exist), one_update_m4_reproduction.csv"""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sfx = "" if a.run == "main" else f"_{a.run}"
    b7 = {"pass": True, "fail": False, "pending": None}[a.b7]
    d = RD.load_dataset(a.dataset)
    # cell order of the dataset = comp.pairs.cells() (checked)
    from comp import data as CD
    cl, _, _ = CP.cells()
    ep = CD.episodes().set_index("key")
    assert all(cl[g] == ep.loc[k, "cell"] for k, g in zip(d.keys, d.cell_id))
    arows, crows, trows, lrows, xrows, drows, m4rows = [], [], [], [], [], [], []
    for c in ints(a.cutoffs):
        m4 = m4_scores(Path(a.rq3_root), c)
        assert np.array_equal(m4["keys"], d.keys)
        assert m4["runmax_vs_stored_maxdiff"] <= 1e-12, m4["runmax_vs_stored_maxdiff"]
        m4rows.append(m4_published_check(a, c, m4))
        running = np.minimum(d.n_calls, RD.T_MAX) >= c        # test episodes still running at c (every episode is
        for v in strs(a.variants):                             # a test episode of exactly one fold)
            o = load_scores(a, v, c)
            assert np.array_equal(o["keys"], d.keys)
            sd = {k: seed_dicts(d.keys, o[k]) for k in ITEMS}
            sd["M4 current"] = seed_dicts(d.keys, m4["uM4"])
            sd["M4 running max"] = seed_dicts(d.keys, m4["rM4"])
            for kind in strs(a.pairings):
                pr = get_pairing(kind, c)
                Ms = {}
                for k, lab in (("uF", "uF (fresh, current)"), ("uR", "uR (stale, current)"),
                               ("rF", "rF (fresh, running max)"), ("rR", "rR (stale, running max)"),
                               ("M4 current", "M4 current score at call c-1"),
                               ("M4 running max", "M4 running max (published scoring)")):
                    r, Ms[k] = auroc_row(pr, sd[k], lab)
                    arows.append(dict(run=a.run, variant=v, c=c, pairing=kind, **r))
                for ka, kb, lab in (("uF", "uR", "Delta-Update = uF - uR"), ("rF", "rR", "rF - rR (running max)"),
                                    ("uF", "M4 current", "uF - M4 current"), ("uR", "M4 current", "uR - M4 current")):
                    r = contrast_row(pr, Ms[ka], Ms[kb], lab)
                    primary = (a.run == "main" and v == "every" and c == 25 and kind == "within"
                               and lab.startswith("Delta-Update"))
                    r.update(run=a.run, variant=v, c=c, pairing=kind,
                             role="PRIMARY (exploratory, addendum B5)" if primary else "secondary (addendum B6)",
                             b9_reading=verdict_b9(r["init_lo"], r["init_hi"], b7) if primary else "-")
                    crows.append(r)
                    for t in per_task_rows(pr, Ms[ka], Ms[kb], lab):
                        trows.append(dict(run=a.run, variant=v, c=c, pairing=kind, **t))
            for r in calibration_rows(o["uR"], o["uF"], d.fail, d.cell_id, running):
                lrows.append(dict(run=a.run, variant=v, c=c, **r))
            for r in absdiff_rows(o["uR"], o["uF"], running):
                xrows.append(dict(run=a.run, variant=v, c=c, **r))
            drows += donor_rows(a, v, c, d, o)
    pd.DataFrame(arows).to_csv(out / f"one_update_scores{sfx}.csv", index=False)
    pd.DataFrame(crows).to_csv(out / f"one_update_paired_ci{sfx}.csv", index=False)
    pd.DataFrame(trows).to_csv(out / f"one_update_per_task{sfx}.csv", index=False)
    pd.DataFrame(lrows).to_csv(out / f"one_update_calibration{sfx}.csv", index=False)
    pd.DataFrame(xrows).to_csv(out / f"one_update_absdiff{sfx}.csv", index=False)
    pd.DataFrame(m4rows).to_csv(out / "one_update_m4_reproduction.csv", index=False)
    if drows:
        pd.DataFrame(drows).to_csv(out / f"one_update_donor{sfx}.csv", index=False)
    cols = ["variant", "c", "pairing", "item", "point", "init_lo", "init_hi", "init_lo_975", "init_hi_975", "task_lo",
            "task_hi", "n_pairs", "n_cells"]
    print(pd.DataFrame(m4rows).to_string())
    print(pd.DataFrame(crows)[[x for x in cols + ["role", "b9_reading"] if x in pd.DataFrame(crows)]].to_string())


def donor_rows(a, variant, c, d, o) -> list:
    """B6 image-content check: AUROC(uF with a donor's frame) - AUROC(uF), per repeat and averaged over repeats
    (per-pair mean over repeats, then the bootstrap). Within-scene pairs only."""
    dd_ = ou_root(a) / "runs" / a.run / "donor"
    files = sorted(dd_.glob(f"ou-{variant}-c{c}-r*.npz"))
    if not files:
        return []
    pr = WithinScene(c)
    M0 = pr.value_matrix(seed_dicts(d.keys, o["uF"]))
    deltas, reps = [], []
    for p in files:
        with np.load(p, allow_pickle=False) as z:
            assert np.array_equal(z["keys"].astype(str), d.keys)
            Md = pr.value_matrix(seed_dicts(d.keys, z["uF"]))
            reps.append(dict(repeat=p.stem, delta=float((Md.mean(0) - M0.mean(0)).mean()),
                             n_without_donor=int(z["n_without_donor"])))
        deltas.append(Md.mean(0) - M0.mean(0))
    st = pr.bootstrap(np.mean(deltas, 0))
    return [dict(run=a.run, variant=variant, c=c, item="AUROC(uF donor frame) - AUROC(uF)", n_repeats=len(files),
                 max_without_donor=max(r["n_without_donor"] for r in reps),
                 n_repeats_below_0=int(sum(r["delta"] < 0 for r in reps)), **st.row())]


def cmd_negctl(a):
    """B7 shuffled-label check (run trained with --shuffle-labels): passes when the 95 % [init] interval of uF - uR
    contains 0 AND the 95 % [init] lower ends of AUROC(uF) and AUROC(uR) are both <= 0.5. Within-scene pairs.
    Also confirms that the fit labels are the phase-1 permutation (y_fit_sha of the phase-1 negctl_M6M7 models)."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in ints(a.cutoffs):
        pr = WithinScene(c)
        for v in strs(a.variants):
            o = load_scores(a, v, c)
            keys = o["keys"].astype(str)
            rF, MF = auroc_row(pr, seed_dicts(keys, o["uF"]), "uF shuffled")
            rR, MR = auroc_row(pr, seed_dicts(keys, o["uR"]), "uR shuffled")
            dr = contrast_row(pr, MF, MR, "uF - uR shuffled")
            ok = (dr["init_lo"] <= 0 <= dr["init_hi"]) and rF["init_lo"] <= 0.5 and rR["init_lo"] <= 0.5
            for r in (rF, rR, dr):
                rows.append(dict(run=a.run, variant=v, c=c, **r))
            rows.append(dict(run=a.run, variant=v, c=c, item="B7 shuffled-label check",
                             diff_ci_contains_0=bool(dr["init_lo"] <= 0 <= dr["init_hi"]),
                             auroc_uF_lo_not_above_05=bool(rF["init_lo"] <= 0.5),
                             auroc_uR_lo_not_above_05=bool(rR["init_lo"] <= 0.5), pass_=bool(ok)))
    df = pd.DataFrame(rows)
    df.to_csv(out / f"one_update_negctl_{a.run}.csv", index=False)
    print(df.to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scores", "report", "negctl", "m4check"])
    ap.add_argument("--root", default=None, help="default $COMP_WORK/ou")
    ap.add_argument("--rq3-root", default=None, help="default $COMP_WORK/rq3 (read-only)")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--repo", default=os.environ.get("COMP_REPO", "."))
    ap.add_argument("--run", default="main")
    ap.add_argument("--variants", default="every")
    ap.add_argument("--cutoffs", default="25")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--pairings", default="within")
    ap.add_argument("--b7", default="pending", choices=["pass", "fail", "pending"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    a.root = a.root or str(RD.work_dir() / "ou")
    a.rq3_root = a.rq3_root or str(RD.default_root())
    a.dataset = a.dataset or str(Path(a.rq3_root) / "dataset.npz")
    {"scores": cmd_scores, "report": cmd_report, "negctl": cmd_negctl, "m4check": cmd_m4check}[a.cmd](a)


if __name__ == "__main__":
    main()
