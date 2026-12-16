"""One-update monitor U (phase 2, addendum section B; EXPLORATORY): configuration selection, per-episode score files
and every evaluation of B5-B7.

  # 1) per-episode score files (selection by validation loss per (variant, cutoff, fold, seed))
  $COMP_PY -B complementarity/scripts/ou_eval.py scores --run main --variants every,last --cutoffs 13,25
  # 2) B7 shuffled-label control
  $COMP_PY -B complementarity/scripts/ou_eval.py scores --run negctl --variants every --cutoffs 25
  $COMP_PY -B complementarity/scripts/ou_eval.py negctl --run negctl --variants every --cutoffs 25 --out $COMP_WORK/out/07_one_update
  # 3) labelled reproduction of the published M4 (0.588 / 0.696) and the four B7 checks -> b7_checks.json
  $COMP_PY -B complementarity/scripts/ou_eval.py m4repro --cutoffs 13,25 --out $COMP_WORK/out/07_one_update
  $COMP_PY -B complementarity/scripts/ou_eval.py b7 --variants every,last --cutoffs 13,25 --out $COMP_WORK/out/07_one_update
  # 4) results: --b7 pass|fail is REQUIRED (it must agree with b7_checks.json)
  $COMP_PY -B complementarity/scripts/ou_eval.py report --run main --variants every,last,lr --cutoffs 13,25 \
      --pairings within,cross,same_task --b7 pass --out $COMP_WORK/out/07_one_update
  $COMP_PY -B complementarity/scripts/ou_eval.py summary --variants every,last --cutoffs 13,25 --out $COMP_WORK/out/07_one_update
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
'cross', 'same_task' and 'cross_restricted' (addendum A2, A4) come from comp.pairing (work item X1) through
ExternalPairing. Every comparison is computed on the same pairs and the same resamples.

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
    """Addendum A2 pairings from comp.pairing (work item X1): 'cross' = same task, same test fold, different scenes;
    'same_task' = within + cross; 'cross_restricted' = cross pairs whose two scenes both have a within-scene pair.
    Uses comp.pairing.eligible_pairs(c).pairing(kind) (a PairTable with f_key, s_key, task) and comp.pairing.estimate
    (scene bootstrap with weight w_i for within-scene and w_i * w_j for cross-scene pairs, task bootstrap; the same
    2,000 resamples as comp.pairs). Pair values: comp.pairs.compare_scores, tie tolerance 1e-6."""

    def __init__(self, c: int, kind: str):
        try:
            from comp import pairing as PG
        except ImportError as e:
            raise NotImplementedError("comp.pairing is not available; only --pairings within works") from e
        for fn in ("eligible_pairs", "estimate"):
            if not hasattr(PG, fn):
                raise NotImplementedError(f"comp.pairing has no {fn}(); adapt ExternalPairing to its interface")
        self.PG, self.c, self.name = PG, c, kind
        self.P = PG.eligible_pairs(c).pairing(kind)

    def value_matrix(self, seed_scores: list) -> np.ndarray:
        rows = []
        for s in seed_scores:
            av = np.fromiter((s[k] for k in self.P.f_key), float, len(self.P.f_key))
            bv = np.fromiter((s[k] for k in self.P.s_key), float, len(self.P.s_key))
            rows.append(CP.compare_scores(av, bv, TOL))
        return np.stack(rows)

    def bootstrap(self, values: np.ndarray):
        return self.PG.estimate(np.asarray(values, float), self.P)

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


B9_RULE = ("Addendum B9 (pre-registration section 7 table, delta = 0.03), exploratory: 95 % CI lower end > 0 -> "
           "supports 'one look at the current frame improves this monitor's prediction'; interval contains 0 and "
           "upper end >= delta -> insufficient evidence, a practically relevant gain is still possible; all B7 checks "
           "passed and upper end < delta -> limited gain (< delta), only a positive gain of this size is excluded, "
           "not equivalence; a B7 check failed -> not judged.")


def verdict_b9(lo: float, hi: float, b7_pass, delta: float = DELTA) -> str:
    """Addendum B9 (= pre-registration section 7 table with delta = 0.03) applied mechanically to the 95 % [init]
    interval of Delta-Update. b7_pass must be given explicitly: True (all four B7 checks passed) or False (at least one
    failed). Every reading carries the B7 condition it was made under."""
    if b7_pass is not True and b7_pass is not False:
        raise ValueError("verdict_b9 needs an explicit B7 outcome (True = all passed, False = a check failed)")
    if b7_pass is False:
        return "not judged (a B7 check failed) [B7: failed]"
    tag = " [B7: all four checks passed; exploratory]"
    if lo > 0:
        return "supports: one look at the current frame improves this monitor's prediction (lower end > 0)" + tag
    if lo <= 0 <= hi and hi >= delta:
        return ("insufficient evidence; a practically relevant gain is still possible (interval contains 0, "
                "upper >= delta)" + tag)
    if hi < delta:
        return "limited gain (< delta); only a positive gain of this size is excluded, not equivalence" + tag
    return "no rule matches" + tag


SECOND_TABLE = {
    1: "Visual Swap lowers the score, but one look at the current frame gives no clear improvement -> the model is "
       "sensitive to image-action mismatch; the present data do not show a practical benefit of looking again",
    2: "one look improves, but does not beat the same-scoring M4 -> the update helps this monitor that already read the "
       "initial image; whether the extra visual computation is worth it remains open",
    3: "one look improves and beats the same-scoring M4 -> supports that the current frame carries additional "
       "predictive cues; final outcome labels alone cannot establish which error the model saw",
}


def second_table_row(delta_lo: float, m4diff_lo: float, swap_hi: float):
    """Row of the second B9 table (operationalised with the A8 / B9 wording rule: 'clear improvement' = 95 % [init]
    lower end of Delta-Update > 0; 'beats the same-scoring M4' = 95 % [init] lower end of uF - M4 current > 0;
    'Visual Swap lowers the score' = 95 % [init] upper end of the phase-1 swap change of M7 at c = 25 < 0).
    Returns (row number or None, text)."""
    improved, beats, swap_lowers = delta_lo > 0, m4diff_lo > 0, swap_hi < 0
    if not improved and swap_lowers:
        return 1, SECOND_TABLE[1]
    if improved and not beats:
        return 2, SECOND_TABLE[2]
    if improved and beats:
        return 3, SECOND_TABLE[3]
    return None, "no row of the second table applies (no clear improvement and the swap does not lower the score)"


# ----------------------------------------------------------------------------------------------------------------
# 4) the same-scoring M4 baseline (stored phase-1 model, not retrained)
def m4_scores(rq3_root: Path, c: int, group: str = "M4") -> dict:
    """Current score of a stored phase-1 LSTM monitor (default M4) at call c-1 (test-fold model) and its stored
    running max. percall_allfolds of rq3/scores/main/lstm-<group>-c<c>.npz at the episode's test fold. Label-free
    check: the running max of those per-call scores reproduces the stored 'score' (max abs difference returned)."""
    with np.load(rq3_root / "scores" / "main" / f"lstm-{group}-c{c}.npz", allow_pickle=False) as z:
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
    expect = {13: 0.588, 25: 0.696}[c]                    # the numbers quoted in the addendum (3 decimals)
    return dict(c=c, auroc_recomputed=st.point, auroc_published=float(p.point),
                abs_diff=abs(st.point - float(p.point)), init_lo=st.lo("init"), init_lo_published=float(p.init_lo),
                init_hi=st.hi("init"), init_hi_published=float(p.init_hi), addendum_value=expect,
                rounds_to_addendum=bool(round(st.point, 3) == expect),
                pass_=bool(abs(st.point - float(p.point)) < 1e-4 and round(st.point, 3) == expect))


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


def cmd_m4repro(a):
    """Labelled reproduction of the published M4 (B6 baseline loader): running max of the stored per-call scores ->
    0.588 at c = 13 and 0.696 at c = 25, within 1e-4 of auroc_main.csv. Writes one_update_m4_reproduction.csv."""
    rows = []
    for c in ints(a.cutoffs):
        m4 = m4_scores(Path(a.rq3_root), c)
        assert m4["runmax_vs_stored_maxdiff"] <= 1e-12, m4["runmax_vs_stored_maxdiff"]
        rows.append(m4_published_check(a, c, m4))
    df = pd.DataFrame(rows)
    print(df.to_string())
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        df.to_csv(Path(a.out) / "one_update_m4_reproduction.csv", index=False)
    if not df.pass_.all():
        sys.exit("published M4 not reproduced")


# labels of the report tables
BRANCH = {"uF": ("fresh", "current"), "uR": ("stale", "current"), "rF": ("fresh", "running max"),
          "rR": ("stale", "running max"), "M4 current": ("M4 (stored phase-1)", "current"),
          "M4 running max": ("M4 (stored phase-1)", "running max"), "M6 current": ("M6 (stored phase-1)", "current"),
          "M7 current": ("M7 (stored phase-1)", "current")}
NOT_PRESPEC = "not pre-specified, no difference computed"
NEG_DIAG = "not pre-specified (shuffled-label diagnostic)"


def level_status(run, variant, c, kind, item) -> str:
    if item in ("M6 current", "M7 current"):
        return NOT_PRESPEC
    if item == "M4 running max":
        return "check (published M4 reproduction)"
    if variant == "lr":
        return "direction-check"
    if run.startswith("negctl"):
        return ("B7 check" if run == "negctl" and kind == "within" and item in ("uF", "uR")
                else NEG_DIAG)
    if variant == "every" and c == 25 and kind == "within" and item in ("uF", "uR"):
        return "main"
    if item in ("rF", "rR"):
        return "auxiliary"
    return "secondary"


def contrast_status(run, variant, c, kind, lab) -> str:
    if run.startswith("negctl"):
        return "B7 check" if run == "negctl" and kind == "within" and lab.startswith("Delta-Update") else NEG_DIAG
    if variant == "lr":
        return "direction-check"
    if variant == "every" and c == 25 and kind == "within" and lab.startswith("Delta-Update"):
        return "main"
    if lab.startswith("rF - rR"):
        return "auxiliary"
    return "secondary"


def check_finite_on_pairs(pairing, sd: list, item: str) -> None:
    eps = pairing.episodes()
    for s in sd:
        bad = [k for k in eps if not np.isfinite(s[k])]
        assert not bad, f"{item}: {len(bad)} paired episodes without a score (e.g. {bad[:2]})"


def read_b7(out: Path):
    p = out / "b7_checks.json"
    return json.loads(p.read_text()) if p.exists() else None


def cmd_report(a):
    """B5-B6 results (EXPLORATORY). --b7 pass|fail is required (B7 checks are judged before this runs; if
    b7_checks.json exists in --out it must agree). Writes into --out:
       one_update_scores[_<run>].csv     every AUROC level: variant, c, branch, pairing, scoring, point, intervals,
                                         per seed, counts, status (U: uF, uR, rF, rR; stored M4 current and running
                                         max; stored M6 and M7 current = reference rows, not pre-specified)
       one_update_paired_ci[_<run>].csv  uF - uR (Delta-Update), rF - rR, uF - M4 current, uR - M4 current
                                         (LR: uF - uR only); B9 reading on the main row only
       one_update_per_task[_<run>].csv, one_update_calibration[_<run>].csv, one_update_absdiff[_<run>].csv,
       one_update_donor[_<run>].csv (if donor files exist), one_update_m4_reproduction.csv"""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sfx = "" if a.run == "main" else f"_{a.run}"
    if a.b7 not in ("pass", "fail"):
        sys.exit("report needs an explicit --b7 pass|fail (judge the B7 checks first: ou_eval.py b7)")
    b7 = a.b7 == "pass"
    jb = read_b7(out)
    if jb is not None and a.run == "main":
        assert bool(jb["all_pass"]) == b7, f"--b7 {a.b7} disagrees with b7_checks.json (all_pass={jb['all_pass']})"
    d = RD.load_dataset(a.dataset)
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
        refs = {g: m4_scores(Path(a.rq3_root), c, g) for g in ("M6", "M7")}
        running = np.minimum(d.n_calls, RD.T_MAX) >= c        # test episodes still running at c (every episode is
        for v in strs(a.variants):                             # a test episode of exactly one fold)
            o = load_scores(a, v, c)
            assert np.array_equal(o["keys"].astype(str), d.keys)
            items = [k for k in ITEMS if k in o]
            sd = {k: seed_dicts(d.keys, o[k]) for k in items}
            if v != "lr":
                sd["M4 current"] = seed_dicts(d.keys, m4["uM4"])
                sd["M4 running max"] = seed_dicts(d.keys, m4["rM4"])
                for g in ("M6", "M7"):
                    sd[f"{g} current"] = seed_dicts(d.keys, refs[g]["uM4"])
            for kind in strs(a.pairings):
                pr = get_pairing(kind, c)
                Ms = {}
                for k in sd:
                    check_finite_on_pairs(pr, sd[k], k)
                    r, Ms[k] = auroc_row(pr, sd[k], k)
                    br, sc = BRANCH[k]
                    r["n_scenes"] = r.pop("n_cells", r.get("n_scenes"))
                    arows.append(dict(run=a.run, variant=v, c=c, branch=br, pairing=kind, scoring=sc,
                                      status=level_status(a.run, v, c, kind, k), **r))
                cons = [("uF", "uR", "Delta-Update = uF - uR")]
                if v != "lr":
                    cons += [("rF", "rR", "rF - rR (running max)"), ("uF", "M4 current", "uF - M4 current"),
                             ("uR", "M4 current", "uR - M4 current")]
                for ka, kb, lab in cons:
                    r = contrast_row(pr, Ms[ka], Ms[kb], lab)
                    r["n_scenes"] = r.pop("n_cells", r.get("n_scenes"))
                    stt = contrast_status(a.run, v, c, kind, lab)
                    r.update(run=a.run, variant=v, c=c, pairing=kind, status=stt,
                             b9_reading=verdict_b9(r["init_lo"], r["init_hi"], b7) if stt == "main" else "-")
                    crows.append(r)
                    for t in per_task_rows(pr, Ms[ka], Ms[kb], lab):
                        trows.append(dict(run=a.run, variant=v, c=c, pairing=kind, status=stt, **t))
            for r in calibration_rows(o["uR"], o["uF"], d.fail, d.cell_id, running):
                lrows.append(dict(run=a.run, variant=v, c=c, status=NEG_DIAG if a.run.startswith("negctl") else
                                  "direction-check" if v == "lr" else "secondary", **r))
            for r in absdiff_rows(o["uR"], o["uF"], running):
                xrows.append(dict(run=a.run, variant=v, c=c,
                                  status=NEG_DIAG if a.run.startswith("negctl") else "auxiliary", **r))
            if v != "lr":
                drows += donor_rows(a, v, c, d, o)
    first = ["run", "variant", "c", "branch", "pairing", "scoring", "item", "status", "point", "init_lo", "init_hi",
             "init_lo_975", "init_hi_975", "task_lo", "task_hi", "task_lo_975", "task_hi_975", "seed0", "seed1",
             "seed2", "sd_seeds", "n_pairs", "n_scenes", "n_tasks"]
    A = pd.DataFrame(arows)
    A[[x for x in first if x in A] + [x for x in A if x not in first]].to_csv(out / f"one_update_scores{sfx}.csv",
                                                                                index=False)
    first_c = ["run", "variant", "c", "pairing", "item", "status", "point", "init_lo", "init_hi", "init_lo_975",
               "init_hi_975", "task_lo", "task_hi", "task_lo_975", "task_hi_975", "paired_seed0", "paired_seed1",
               "paired_seed2", "n_pairs", "n_scenes", "n_tasks", "b9_reading"]
    C = pd.DataFrame(crows)
    C = C[[x for x in first_c if x in C] + [x for x in C if x not in first_c]]
    C.to_csv(out / f"one_update_paired_ci{sfx}.csv", index=False)
    pd.DataFrame(trows).to_csv(out / f"one_update_per_task{sfx}.csv", index=False)
    pd.DataFrame(lrows).to_csv(out / f"one_update_calibration{sfx}.csv", index=False)
    pd.DataFrame(xrows).to_csv(out / f"one_update_absdiff{sfx}.csv", index=False)
    pd.DataFrame(m4rows).to_csv(out / f"one_update_m4_reproduction{sfx}.csv", index=False)
    if drows:
        pd.DataFrame(drows).to_csv(out / f"one_update_donor{sfx}.csv", index=False)
    print(pd.DataFrame(m4rows).to_string())
    print(C[[x for x in first_c if x in C]].to_string())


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
            sdd = seed_dicts(d.keys, z["uF"])
            check_finite_on_pairs(pr, sdd, f"donor {p.stem}")
            Md = pr.value_matrix(sdd)
            reps.append(dict(repeat=p.stem, delta=float((Md.mean(0) - M0.mean(0)).mean()),
                             n_without_donor=int(z["n_without_donor"])))
        deltas.append(Md.mean(0) - M0.mean(0))
    st = pr.bootstrap(np.mean(deltas, 0))
    r = dict(run=a.run, variant=variant, c=c, item="AUROC(uF donor frame) - AUROC(uF)", status="auxiliary",
             n_repeats=len(files), max_without_donor=max(r["n_without_donor"] for r in reps),
             n_repeats_below_0=int(sum(r["delta"] < 0 for r in reps)),
             sd_over_repeats=float(np.std([r["delta"] for r in reps], ddof=1)) if len(reps) > 1 else np.nan,
             auroc_uF=float(M0.mean(0).mean()), **st.row())
    r["n_scenes"] = r.pop("n_cells", None)
    return [r]


def cmd_negctl(a):
    """B7 shuffled-label check (run trained with --shuffle-labels, configurations selected by validation loss with
    ou_eval.py scores): passes when the 95 % [init] interval of uF - uR contains 0 AND the 95 % [init] lower ends of
    AUROC(uF) and AUROC(uR) are both <= 0.5. Within-scene pairs. Also reported (not part of the rule): whether each
    AUROC interval contains 0.5 (two-sided reading)."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in ints(a.cutoffs):
        pr = WithinScene(c)
        for v in strs(a.variants):
            o = load_scores(a, v, c)
            keys = o["keys"].astype(str)
            sF, sR = seed_dicts(keys, o["uF"]), seed_dicts(keys, o["uR"])
            check_finite_on_pairs(pr, sF, "uF")
            check_finite_on_pairs(pr, sR, "uR")
            rF, MF = auroc_row(pr, sF, "uF shuffled")
            rR, MR = auroc_row(pr, sR, "uR shuffled")
            dr = contrast_row(pr, MF, MR, "uF - uR shuffled")
            ok = (dr["init_lo"] <= 0 <= dr["init_hi"]) and rF["init_lo"] <= 0.5 and rR["init_lo"] <= 0.5
            for r in (rF, rR, dr):
                r["n_scenes"] = r.pop("n_cells", None)
                rows.append(dict(run=a.run, variant=v, c=c, **r))
            rows.append(dict(run=a.run, variant=v, c=c, item="B7 shuffled-label check",
                             diff_ci_contains_0=bool(dr["init_lo"] <= 0 <= dr["init_hi"]),
                             auroc_uF_lo_not_above_05=bool(rF["init_lo"] <= 0.5),
                             auroc_uR_lo_not_above_05=bool(rR["init_lo"] <= 0.5),
                             two_sided_uF_ci_contains_05=bool(rF["init_lo"] <= 0.5 <= rF["init_hi"]),
                             two_sided_uR_ci_contains_05=bool(rR["init_lo"] <= 0.5 <= rR["init_hi"]), pass_=bool(ok)))
    df = pd.DataFrame(rows)
    df.to_csv(out / f"one_update_negctl_{a.run}.csv", index=False)
    print(df.to_string())


# ----------------------------------------------------------------------------------------------------------------
def models_split_check(a, run: str, shuffle: bool) -> dict:
    """B7 row 4 on the trained models (label-free): every model file's part equals the fold split (train / val /
    test scenes disjoint, comp.rq3_data.make_split asserts it), and its fit-label fingerprint equals that of the
    labels with every test episode hidden (NaN), unshuffled for run main, phase-1 permutation for negctl."""
    import hashlib
    from comp import one_update as OU
    d = RD.load_dataset(a.dataset)
    md = ou_root(a) / "runs" / run / "models"
    sp = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    n = bad_part = bad_sha = 0
    for p in sorted(md.glob("ou-*.npz")):
        m = RT.read_meta(p)
        f, s = m["fold"], m["seed"]
        with np.load(p, allow_pickle=False) as z:
            part = z["part"]
        y = RD.fit_labels(d, sp[f], shuffle=shuffle, seed=s)
        sha = hashlib.sha1(np.nan_to_num(y, nan=-1.0).astype(np.int8).tobytes()).hexdigest()
        n += 1
        bad_part += int(not np.array_equal(part, sp[f].part(d.N)))
        bad_sha += int(m.get("y_fit_sha") != sha or bool(m.get("shuffle_labels")) != shuffle)
    disjoint = all(len(np.intersect1d(sp[f].train_cells, sp[f].test_cells)) == 0 and
                   len(np.intersect1d(sp[f].val_cells, sp[f].test_cells)) == 0 and
                   len(np.intersect1d(sp[f].train_cells, sp[f].val_cells)) == 0 for f in sp)
    return dict(run=run, n_models=n, n_part_mismatch=bad_part, n_label_fingerprint_mismatch=bad_sha,
                cells_disjoint_all_folds=bool(disjoint), pass_=bool(n > 0 and bad_part == 0 and bad_sha == 0 and disjoint))


def cmd_b7(a):
    """Collect the four B7 checks into <out>/b7_checks.json BEFORE any Delta-Update number is computed. Reads only:
    timeorder.json (X2a), v0_equivalence_main.csv (ou_run.py rescore --mode v0), one_update_negctl_negctl.csv
    (ou_eval.py negctl), selftest_b7.json (ou_selftest.py model, rerun after the full training), the model files."""
    out = Path(a.out)
    to = json.loads((out / "timeorder.json").read_text())
    eq = pd.read_csv(out / "v0_equivalence_main.csv")
    ng = pd.read_csv(out / "one_update_negctl_negctl.csv")
    stf = json.loads((out / "selftest_b7.json").read_text())
    n_expected = len(strs(a.variants)) * len(ints(a.cutoffs)) * RD.N_FOLDS * len(ints(a.seeds)) * 4
    r1 = dict(rule="all inputs known at the scoring time (B1)", source="timeorder.json (X2a; independently re-checked "
              "in docs/experiments/05_audit/p2_x2a_one_update_prep.md section 2)", pass_=bool(to["summary"]["pass"]))
    r2 = dict(rule="dropout off, V0 in the fresh slot: |fresh - stale| <= 1e-6 on every trained model of run main",
              source="v0_equivalence_main.csv", n_models=int(len(eq)), n_models_expected=n_expected,
              max_abs_diff=float(eq.max_abs_diff_v0_fresh_vs_stale.max()),
              n_values_total=int(eq.n_values.sum()),
              pass_=bool(len(eq) == n_expected and eq.max_abs_diff_v0_fresh_vs_stale.max() <= 1e-6))
    g = ng[ng.item == "B7 shuffled-label check"].iloc[0]
    rows = {r.item: r for r in ng.itertuples()}
    rF, rR, dr = rows["uF shuffled"], rows["uR shuffled"], rows["uF - uR shuffled"]
    r3 = dict(rule="c = 25, variant every, train + val labels shuffled within task, configurations selected by "
                   "validation loss: 95 % CI of shuffled uF - uR contains 0 AND the 95 % CI lower end of the "
                   "same-scene AUROC of each branch is not above 0.5", source="one_update_negctl_negctl.csv",
              diff=[float(dr.point), float(dr.init_lo), float(dr.init_hi)],
              auroc_uF=[float(rF.point), float(rF.init_lo), float(rF.init_hi)],
              auroc_uR=[float(rR.point), float(rR.init_lo), float(rR.init_hi)],
              n_pairs=int(dr.n_pairs), n_scenes=int(dr.n_scenes),
              two_sided_uF_ci_contains_05=bool(g.two_sided_uF_ci_contains_05),
              two_sided_uR_ci_contains_05=bool(g.two_sided_uR_ci_contains_05), pass_=bool(g.pass_))
    sm = {run: models_split_check(a, run, run == "negctl") for run in ("main", "negctl")}
    r4 = dict(rule="train, validation and test scenes disjoint for every fold; test labels never reach the fitting code",
              source="selftest_b7.json (ou_selftest.py model 'no_test', rerun) and the model files",
              selftest_no_test=bool(stf["tests"]["no_test"]["pass_"]),
              selftest_all=bool(stf["pass"]), selftest_tests={k: bool(v["pass_"]) for k, v in stf["tests"].items()},
              models=sm,
              pass_=bool(stf["pass"] and stf["tests"]["no_test"]["pass_"] and all(v["pass_"] for v in sm.values())))
    res = {"(i) time order": r1, "(ii) equivalence": r2, "(iii) shuffled labels": r3, "(iv) scenes disjoint": r4}
    res = dict(checks=res, all_pass=bool(all(v["pass_"] for v in res.values())),
               note="written before any Delta-Update number was computed (ou_eval.py b7 runs before report)")
    (out / "b7_checks.json").write_text(json.dumps(res, indent=1, default=lambda x: x.item() if hasattr(x, "item")
                                                   else str(x)))
    print(json.dumps(res, indent=1, default=str))


# ----------------------------------------------------------------------------------------------------------------
def stored_percall(rq3_root: Path, run: str, group: str, c: int):
    """(keys, (S, N, c) per-call scores of the test-fold model, stored running-max score (S, N)) of a phase-1 LSTM."""
    with np.load(rq3_root / "scores" / run / f"lstm-{group}-c{c}.npz", allow_pickle=False) as z:
        keys = z["keys"].astype(str)
        tf = z["test_fold"]
        pc = z["percall_allfolds"][tf, :, np.arange(len(keys))].transpose(1, 0, 2).astype(float)
        return keys, pc, z["score"].astype(float)


def scorings(pc: np.ndarray, c: int) -> dict:
    """Episode scores of per-call scores (S, N, c): current (call c-1; NaN if absent), running max, per-call mean,
    call 0, call c//2."""
    x = pc[..., :c]
    return {"current (call c-1)": x[..., c - 1], "running max": np.nanmax(x, -1), "per-call mean": np.nanmean(x, -1),
            "call 0": x[..., 0], f"call {c // 2}": x[..., c // 2]}


def cmd_negdiag(a):
    """NOT PRE-SPECIFIED diagnostics of a failed B7 shuffled-label check (uses labels; no Delta-Update number):
    (1) shuffled U (runs given by --negruns, c = 25): same-scene AUROC of uF and uR per (fold, seed) and of other
    scorings of the stale stream (running max, per-call mean, call 0, call 12); (2) the stored phase-1 shuffled-label
    LSTMs (negctl_M4, negctl_M4_extra, negctl_M6M7, negctl_M6M7_extra; c = 13): the same scorings, in particular the
    current score at call c-1. Writes one_update_negdiag.csv and one_update_negdiag_folds.csv."""
    out = Path(a.out)
    rows, frows = [], []
    for run in strs(a.negruns):
        c = 25
        p = scores_path(a, "every", c, run)
        if not p.exists():
            continue
        o = load_scores(a, "every", c, run)
        keys = o["keys"].astype(str)
        pr = WithinScene(c)
        tf = o["test_fold"]
        st = o["stale_allfolds"][tf, :, np.arange(len(keys))].transpose(1, 0, 2).astype(float)
        sc = {"uF (fresh, current)": o["uF"], "uR (stale, current)": o["uR"], "rF (fresh, running max)": o["rF"]}
        sc.update({f"stale {k}": v for k, v in scorings(st, c).items() if k != "current (call c-1)"})
        kidx = {k: i for i, k in enumerate(keys)}
        pfold = tf[[kidx[k] for k in pr.P.f_key]]
        for lab, arr in sc.items():
            r, M = auroc_row(pr, seed_dicts(keys, arr), lab)
            r["n_scenes"] = r.pop("n_cells", None)
            rows.append(dict(source=f"U {run}", model="U every", c=c, n_seeds=len(arr), **r))
            if lab.startswith(("uF", "uR")):
                for si, s in enumerate(o["seeds"]):
                    for f in range(RD.N_FOLDS):
                        m = pfold == f
                        frows.append(dict(source=f"U {run}", item=lab, seed=int(s), fold=f, n_pairs=int(m.sum()),
                                          auroc=float(M[si][m].mean())))
    for run, groups in (("negctl_M4", ["M4"]), ("negctl_M4_extra", ["M4"]), ("negctl_M6M7", ["M6", "M7"]),
                        ("negctl_M6M7_extra", ["M6", "M7"])):
        for g in groups:
            c = 13
            keys, pc, score = stored_percall(Path(a.rq3_root), run, g, c)
            pr = WithinScene(c)
            for lab, arr in scorings(pc, c).items():
                r, _ = auroc_row(pr, seed_dicts(keys, arr), lab)
                r["n_scenes"] = r.pop("n_cells", None)
                rows.append(dict(source=f"phase-1 {run}", model=g, c=c, n_seeds=len(arr), **r))
    df = pd.DataFrame(rows)
    df["status"] = "not pre-specified (diagnostic of the failed B7 shuffled-label check)"
    df.to_csv(out / "one_update_negdiag.csv", index=False)
    F = pd.DataFrame(frows)
    F.to_csv(out / "one_update_negdiag_folds.csv", index=False)
    print(df[["source", "model", "c", "item", "n_seeds", "point", "init_lo", "init_hi"]].to_string())
    if len(F):
        print(F.pivot_table(index=["source", "item", "seed"], columns="fold", values="auroc").round(3).to_string())


def cmd_atyp(a):
    """NOT PRE-SPECIFIED diagnostic of the failed shuffled-label check: is the score of a shuffled-label model at the
    scoring call higher for atypical inputs? Atypicality of an episode at call c-1 (c = 25) = mean squared z-score of
    its A (or P) input at that call, with the mean and sd of the training episodes' valid calls of its test fold.
    Reports (label-free) the Spearman correlation between atypicality and the seed-mean shuffled-label uR over the
    test episodes still running at c, the mean shuffled-label score against the task failure rate, and (uses labels,
    descriptive) the same-scene AUROC of atypicality used as a score (tie tolerance 0). Writes
    one_update_negdiag_atyp.csv."""
    from scipy.stats import spearmanr
    out = Path(a.out)
    d = RD.load_dataset(a.dataset)
    c = 25
    has = np.minimum(d.n_calls, RD.T_MAX) >= c
    atyp = {k: np.full(d.N, np.nan) for k in ("A", "P")}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        tr = sp.train
        valid = np.arange(RD.T_MAX)[None, :] < np.minimum(d.L[tr], c)[:, None]
        for k, X in (("A", d.A), ("P", d.P)):
            xt = np.asarray(X[tr], np.float64)[valid]
            mu, sd = xt.mean(0), xt.std(0)
            sd = np.where(sd < 1e-6, 1.0, sd)
            te = sp.test[has[sp.test]]
            z = (np.asarray(X[te, c - 1], np.float64) - mu) / sd
            atyp[k][te] = (z ** 2).mean(1)
    rows = []
    pr = WithinScene(c)
    for k in ("A", "P"):
        r, _ = auroc_row(pr, [dict(zip(d.keys, atyp[k]))], f"atypicality of {k} at call c-1 as a score")
        r["n_scenes"] = r.pop("n_cells", None)
        rows.append(dict(kind="same-scene AUROC (uses labels)", **r))
    for run in strs(a.negruns) + ["main"]:
        p = scores_path(a, "every", c, run)
        if not p.exists():
            continue
        o = load_scores(a, "every", c, run)
        u = np.nanmean(o["uR"], 0)
        for k in ("A", "P"):
            rho = spearmanr(u[has], atyp[k][has]).correlation
            rows.append(dict(kind="Spearman (label-free)", item=f"{run}: seed-mean uR vs atypicality of {k}",
                             point=float(rho), n_episodes=int(has.sum())))
        rows.append(dict(kind="mean score (label-free)", item=f"{run}: mean uR over running test episodes",
                         point=float(np.nanmean(u[has])), n_episodes=int(has.sum())))
    rows.append(dict(kind="failure rate (labels)", item="all episodes", point=float(d.fail.mean()), n_episodes=d.N))
    rows.append(dict(kind="failure rate (labels)", item="episodes still running at c = 25",
                     point=float(d.fail[has].mean()), n_episodes=int(has.sum())))
    df = pd.DataFrame(rows)
    df["status"] = "not pre-specified (diagnostic of the failed B7 shuffled-label check)"
    df.to_csv(out / "one_update_negdiag_atyp.csv", index=False)
    print(df.to_string())


# ----------------------------------------------------------------------------------------------------------------
def cmd_summary(a):
    """After report (and ou_lr.py): decision.json (B5 / B9), direction table, grid choices and best epochs, training
    time per run. Reads the csv files of --out and the score meta files."""
    out = Path(a.out)
    C = pd.read_csv(out / "one_update_paired_ci.csv")
    T = pd.read_csv(out / "one_update_per_task.csv")
    b7j = read_b7(out)
    b7 = bool(b7j["all_pass"])
    du = "Delta-Update = uF - uR"
    main = C[(C.variant == "every") & (C.c == 25) & (C.pairing == "within") & (C.item == du)].iloc[0]
    m4d = C[(C.variant == "every") & (C.c == 25) & (C.pairing == "within") & (C.item == "uF - M4 current")].iloc[0]
    sw = pd.read_csv(Path(a.repo) / "complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv")
    sw = sw[sw.c == 25].iloc[0]
    if b7:
        row, text = second_table_row(main.init_lo, m4d.init_lo, sw.delta_init_hi)
    else:
        row, text = None, ("not applied: a B7 check failed, so B9 gives 'not judged' for Delta-Update and no row of "
                           "the second table is read")
    dec = dict(status="EXPLORATORY (addendum B, proposed after the phase-1 results were seen)",
               comparison="Delta-Update = same-scene AUROC(uF) - same-scene AUROC(uR); variant every, c = 25, "
                          "within-scene pairs of comp.pairs.build_pairs(25), tie tolerance 1e-6, mean over training "
                          "seeds 0-2; scene bootstrap within task (2,000 resamples, seed 20261118)",
               point=float(main.point), ci95_init=[float(main.init_lo), float(main.init_hi)],
               ci975_init=[float(main.init_lo_975), float(main.init_hi_975)],
               ci95_task=[float(main.task_lo), float(main.task_hi)],
               per_seed=[float(main.paired_seed0), float(main.paired_seed1), float(main.paired_seed2)],
               n_pairs=int(main.n_pairs), n_scenes=int(main.n_scenes), n_tasks=int(main.n_tasks), delta=DELTA,
               b7_all_pass=b7, rule=B9_RULE, b9_reading=verdict_b9(main.init_lo, main.init_hi, b7),
               second_table=dict(
                   rule="second table of B9; 'clear improvement' = 95 % lower end of Delta-Update > 0; 'beats the "
                        "same-scoring M4' = 95 % lower end of uF - M4 current > 0 (variant every, c = 25, within); "
                        "'Visual Swap lowers the score' = 95 % upper end of the phase-1 M7 swap change at c = 25 < 0",
                   uF_minus_M4=[float(m4d.point), float(m4d.init_lo), float(m4d.init_hi)],
                   phase1_swap_M7_c25=[float(sw.delta_point), float(sw.delta_init_lo), float(sw.delta_init_hi)],
                   phase1_swap_source="complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv",
                   row=row, reading=text),
               source="one_update_paired_ci.csv (row variant every, c 25, pairing within, item Delta-Update)")
    (out / "decision.json").write_text(json.dumps(dec, indent=1))
    print(json.dumps(dec, indent=1))
    # direction table of Delta-Update
    rows = []
    def add(setting, val, n=None, status="direction-check"):
        rows.append(dict(setting=setting, delta_update=float(val), direction="+" if val > 1e-12 else "-"
                         if val < -1e-12 else "0", n_pairs=n, status=status))
    add("main: every, c = 25, within, seed mean", main.point, int(main.n_pairs), "main")
    for i in range(3):
        add(f"every, c = 25, within, seed {i}", main[f"paired_seed{i}"], int(main.n_pairs))
    tm = T[(T.variant == "every") & (T.c == 25) & (T.pairing == "within") & (T.item == du)]
    for t in tm.itertuples():
        add(f"every, c = 25, within, task {t.task}", t.delta, int(t.n_pairs))
    for v, c in (("last", 25), ("every", 13), ("last", 13)):
        r = C[(C.variant == v) & (C.c == c) & (C.pairing == "within") & (C.item == du)]
        if len(r):
            add(f"{v}, c = {c}, within", r.iloc[0].point, int(r.iloc[0].n_pairs))
    for c in (25, 13):
        r = C[(C.variant == "lr") & (C.c == c) & (C.pairing == "within") & (C.item == du)]
        if len(r):
            add(f"logistic regression, c = {c}, within", r.iloc[0].point, int(r.iloc[0].n_pairs))
    D = pd.DataFrame(rows)
    D.to_csv(out / "one_update_direction.csv", index=False)
    # per-seed table: AUROC levels (seed s) and contrasts (seed s of A minus seed s of B), LSTM variants
    A_ = pd.read_csv(out / "one_update_scores.csv")
    ps = []
    for r in A_[A_.variant != "lr"].itertuples():
        for i in range(3):
            ps.append(dict(variant=r.variant, c=r.c, pairing=r.pairing, item=r.item, kind="AUROC", status=r.status,
                           seed=i, value=getattr(r, f"seed{i}")))
    for r in C[C.variant != "lr"].itertuples():
        for i in range(3):
            ps.append(dict(variant=r.variant, c=r.c, pairing=r.pairing, item=r.item, kind="difference (same seed)",
                           status=r.status, seed=i, value=getattr(r, f"paired_seed{i}")))
    pd.DataFrame(ps).to_csv(out / "one_update_per_seed.csv", index=False)
    print(D.to_string())
    # grid choices, best epochs, training time
    gr, tt = [], []
    for run, vs, cs in (("main", strs(a.variants), ints(a.cutoffs)), ("negctl", ["every"], [25]),
                        ("negctl_extra", ["every"], [25])):
        for v in vs:
            for c in cs:
                mp = scores_path(a, v, c, run).with_suffix(".meta.json")
                if not mp.exists():
                    continue
                for m in json.loads(mp.read_text()):
                    ci = [g["cfg"] for g in RT.grid_configs()].index(m["chosen"])
                    gr.append(dict(run=run, variant=v, c=c, fold=m["fold"], seed=m["seed"], chosen=m["chosen"],
                                   val_loss=m["chosen_val_loss"], best_epoch=m["best_epoch"][ci],
                                   epochs_run=m["epochs_run"][ci], **{f"val_loss_{k}": x for k, x in
                                                                     m["val_losses"].items()}))
                    for g_, t_, e_, be, mem in zip(RT.grid_configs(), m["train_time_s"], m["epochs_run"],
                                                   m["best_epoch"], m["peak_gpu_mem_reserved_mib"]):
                        tt.append(dict(run=run, variant=v, c=c, fold=m["fold"], seed=m["seed"], cfg=g_["cfg"],
                                       train_time_s=t_, epochs_run=e_, best_epoch=be, peak_mem_reserved_mib=mem))
    G = pd.DataFrame(gr)
    G.to_csv(out / "one_update_grid_choice.csv", index=False)
    TT = pd.DataFrame(tt)
    if TT.empty:
        return
    agg = TT.groupby(["run", "variant", "c"]).agg(n_models=("cfg", "size"), train_time_s_sum=("train_time_s", "sum"),
                                                   train_time_s_median=("train_time_s", "median"),
                                                   epochs_run_median=("epochs_run", "median"),
                                                   best_epoch_median=("best_epoch", "median"),
                                                   best_epoch_max=("best_epoch", "max"),
                                                   peak_mem_reserved_mib_max=("peak_mem_reserved_mib", "max")).reset_index()
    agg.to_csv(out / "one_update_train_time.csv", index=False)
    print(agg.to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scores", "report", "negctl", "m4check", "m4repro", "b7", "summary", "negdiag",
                                       "atyp"])
    ap.add_argument("--negruns", default="negctl,negctl_extra")
    ap.add_argument("--root", default=None, help="default $COMP_WORK/ou")
    ap.add_argument("--rq3-root", default=None, help="default $COMP_WORK/rq3 (read-only)")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--repo", default=os.environ.get("COMP_REPO", "."))
    ap.add_argument("--run", default="main")
    ap.add_argument("--variants", default="every")
    ap.add_argument("--cutoffs", default="25")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--pairings", default="within")
    ap.add_argument("--b7", default=None, choices=["pass", "fail"], help="report: required, judged before report")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    a.root = a.root or str(RD.work_dir() / "ou")
    a.rq3_root = a.rq3_root or str(RD.default_root())
    a.dataset = a.dataset or str(Path(a.rq3_root) / "dataset.npz")
    {"scores": cmd_scores, "report": cmd_report, "negctl": cmd_negctl, "m4check": cmd_m4check, "m4repro": cmd_m4repro,
     "b7": cmd_b7, "summary": cmd_summary, "negdiag": cmd_negdiag,
     "atyp": cmd_atyp}[a.cmd](a)


if __name__ == "__main__":
    main()
