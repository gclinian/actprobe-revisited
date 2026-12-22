"""Training-length and data-amount supplement (EXPLORATORY RQ4 training diagnostic): subsets, labels, validation
pairs, candidate tracking and the long training function. Specification: docs/plan/PLAN_GF_LEARNING.md (sections 2-4);
model and training rules of docs/plan/PLAN_GATED_FUSION.md (sections 3, 4).

This module only ADDS code; comp.gf, comp.rq3_data, comp.rq3_train and comp.v4_train are imported and never modified.
Nothing in this module computes a quantity of TEST episodes: the fitting code sees NaN labels on every test episode and
on every training episode outside the subset; the validation AUROC uses validation episodes only. The only use of test
episodes is score_cands(), which stores per-call scores of all episodes (never evaluated here).

Shared file format (training side and evaluation side; $COMP_WORK/gated_fusion/<run>/):
  plan.json       run, smoke, settings, config_sha, batches, comparisons, eval_rules, plan_doc, plan_doc_sha256,
                  written_at
  fits/<id>.npz   meta (0-d str, JSON), percall (4, N, 25) float32 (candidates in CANDIDATES order, NaN beyond L),
                  part (N,) int8 (0 train used, 1 val, 2 test, 3 train unused), hist (E, 8) float64 (HIST_COLS),
                  ucheck (14, 3) float64 (cum_updates, val_bce, epoch), keys_sha (0-d str)
  fits/<id>.pt    torch.save({"states": {sha1: state_dict}, "cand_key": {cand: sha1}, "dims", "group", "meta"})
  id = gl-<labels>-<group>-p<PCT>-u<U>-f<fold>-s<seed>-<cfg>
Epoch numbers in hist, ucheck and meta are 1-based.

Candidates (plan section 2):
  A10    the weights comp.gf.fit_gf returns: lowest validation BCE before the first run of PATIENCE_SIM epochs without
         a new minimum (frozen at the epoch fit_gf stops); equal to A100 if that never happens
  A100   lowest validation BCE over all epochs (earliest on ties)
  ARANK  highest validation same-scene AUROC; ties: lower validation BCE, then earlier epoch; none without a valid
         validation pair (the A100 state is stored in its place, meta epoch null)
  U700   lowest validation BCE among the checks right after cumulative update 50, 100, ..., 700 (earliest on ties)
"""
from __future__ import annotations

import copy
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import torch

from comp import gf as GF
from comp import rq3_data as RD
from comp import rq3_train as RT
from comp import v4_train as V4
from comp.rq3_models import n_params

FORMAL = "gf_learning_v1"
SMOKE = "gf_learning_smoke"
RUNS = (FORMAL, SMOKE)
C = 25
GROUPS = ("GF4", "GF6", "GF7")
PERM_REPS = (0, 1, 2, 3, 4)
LABELS = ("true",) + tuple(f"perm{r}" for r in PERM_REPS)
SUBSET_SEEDS = (20261222, 20261223, 20261224)          # subset index u = 1, 2, 3; u = 0 = all training scenes
FRACTIONS = (25, 50, 75, 100)
SCENES_PER_TASK = {25: 8, 50: 16, 75: 24, 100: 32}
TRAIN_SCENES_PER_TASK = 32
MAX_EPOCHS = 100
PATIENCE_SIM = RT.PATIENCE                              # 10
BATCH = RT.BATCH                                        # 64
U_STEP = 50
U_MAX = 700
N_UCHECK = U_MAX // U_STEP                              # 14
CANDIDATES = ("A10", "A100", "ARANK", "U700")
TOL = 1e-6
FEATS = GF.FEATS
PART_TRAIN, PART_VAL, PART_TEST, PART_UNUSED = 0, 1, 2, 3
HIST_COLS = ("epoch", "train_bce", "val_bce", "val_auroc", "n_val_pairs", "updates_in_epoch", "cum_updates",
             "epoch_seconds")
UCHECK_COLS = ("cum_updates", "val_bce", "epoch")
META_KEYS = ("run", "id", "labels", "perm_rep", "group", "c", "fold", "seed", "cfg", "lr", "wd", "fraction", "subset",
             "subset_seed", "n_train_scenes", "n_train", "n_train_unused", "n_val", "n_test", "max_epochs",
             "epochs_run", "cand", "cand_state_sha1", "n_val_pairs", "overfit_sign", "train_time_s", "n_params",
             "seed_int", "y_fit_sha", "subset_sha", "init_sha1", "gpu_name", "device", "torch_version", "commit",
             "code_sha", "runner_sha", "config_sha", "keys_sha", "status", "finished_at")

# batches (plan section 3): (labels, fraction, subset, groups); expanded fold -> seed -> cfg
BATCH_CELLS = {
    "K1": [("true", 25, 1, ("GF4", "GF7")), ("true", 50, 1, ("GF4", "GF7")), ("true", 75, 1, ("GF4", "GF7")),
           ("true", 100, 0, ("GF4", "GF6", "GF7"))],
    "K2": [("perm0", 25, 1, ("GF4", "GF7")), ("perm0", 100, 0, ("GF4", "GF7"))],
    "K3": [("true", p, u, ("GF4", "GF7")) for p in (25, 50, 75) for u in (2, 3)],
    "K4": [(f"perm{r}", p, u, ("GF4", "GF7")) for r in (1, 2, 3, 4) for p, u in ((25, 1), (100, 0))],
}
BATCH_SIZES = {"K1": 540, "K2": 240, "K3": 720, "K4": 960}
BATCHES = tuple(BATCH_CELLS)


# ----------------------------------------------------------------------------------------------------------------
# ids and hashes
def subset_seed_of(u: int) -> int:
    return 0 if u == 0 else SUBSET_SEEDS[u - 1]


def perm_rep_of(labels: str):
    if labels == "true":
        return None
    assert labels.startswith("perm") and int(labels[4:]) in PERM_REPS, labels
    return int(labels[4:])


def fit_id(labels: str, group: str, fraction: int, u: int, fold: int, seed: int, cfg: str) -> str:
    assert labels in LABELS and group in GROUPS and fraction in FRACTIONS, (labels, group, fraction)
    assert (u == 0) == (fraction == 100) and u in (0, 1, 2, 3), (fraction, u)
    return f"gl-{labels}-{group}-p{fraction:03d}-u{u}-f{fold}-s{seed}-{cfg}"


def config_sha(settings: dict) -> str:
    return GF.config_sha(settings)


def sha256_file(path) -> str:
    return GF.sha256_file(path)


def code_sha() -> str:
    """sha256 of this file (complementarity/src/comp/gfl.py), recorded in every fit (meta code_sha)."""
    return sha256_file(Path(__file__).resolve())


def sd_sha1(sd: dict) -> str:
    """comp.v4_train.state_sha1 applied to a state dict (same key order as model.state_dict())."""
    h = hashlib.sha1()
    for k, v in sd.items():
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def rows_sha(rows) -> str:
    """sha1 of the int64 bytes of the sorted rows (meta subset_sha)."""
    return hashlib.sha1(np.sort(np.asarray(rows, np.int64)).astype(np.int64).tobytes()).hexdigest()


def y_fit_sha(y_fit: np.ndarray) -> str:
    return V4.y_fit_sha(y_fit)


# ----------------------------------------------------------------------------------------------------------------
# job list
def batch_jobs(batch: str, folds, seeds, grid) -> list:
    """Jobs of one batch in the fixed order labels -> fraction -> subset -> group -> fold -> seed -> cfg (the order of
    BATCH_CELLS is already labels -> fraction -> subset)."""
    jobs = []
    for labels, frac, u, groups in BATCH_CELLS[batch]:
        for g in groups:
            for f in folds:
                for s in seeds:
                    for gc in grid:
                        jobs.append(dict(batch=batch, labels=labels, perm_rep=perm_rep_of(labels), group=g,
                                         fraction=frac, subset=u, subset_seed=subset_seed_of(u), fold=f, seed=s,
                                         cfg=gc["cfg"], lr=gc["lr"], wd=gc["wd"],
                                         id=fit_id(labels, g, frac, u, f, s, gc["cfg"])))
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)), "duplicate job id"
    return jobs


# ----------------------------------------------------------------------------------------------------------------
# subsets (plan section 3)
def _cell_task(d: RD.Data) -> dict:
    out = {}
    for c, t in zip(d.cell_id.tolist(), d.task_id.tolist()):
        out[int(c)] = int(t)
    return out


def subset_cells(d: RD.Data, sp: RD.Split, fraction: int, subset_seed: int) -> np.ndarray:
    """Training scenes (cell_id, ascending) of the subset: per task, the task's training scenes sorted by cell_id,
    order = default_rng([subset_seed, fold, task_id]).permutation(n), the first SCENES_PER_TASK[fraction]."""
    k = SCENES_PER_TASK[fraction]
    ct = _cell_task(d)
    chosen = []
    for t in range(d.n_tasks):
        cs = np.array(sorted(int(c) for c in sp.train_cells if ct[int(c)] == t), np.int64)
        assert len(cs) == TRAIN_SCENES_PER_TASK, f"fold {sp.fold} task {t}: {len(cs)} training scenes, expected 32"
        if fraction == 100:
            chosen.extend(cs.tolist())
            continue
        order = np.random.default_rng([subset_seed, sp.fold, t]).permutation(len(cs))
        chosen.extend(cs[order[:k]].tolist())
    return np.array(sorted(chosen), np.int64)


def subset_split(d: RD.Data, sp: RD.Split, fraction: int, subset_seed: int) -> RD.Split:
    """rq3_data.Split whose train rows and train cells are the subset; validation and test unchanged. At 100 percent
    the rows of sp.train are returned unchanged."""
    assert fraction in FRACTIONS, fraction
    if fraction == 100:
        cells = subset_cells(d, sp, 100, subset_seed)          # runs the 32-scenes-per-task assertion
        assert np.array_equal(cells, np.sort(sp.train_cells))
        return RD.Split(sp.fold, sp.train, sp.val, sp.test, sp.train_cells, sp.val_cells, sp.test_cells)
    cells = subset_cells(d, sp, fraction, subset_seed)
    # nested: every smaller fraction of the same seed is contained in this one
    for f2 in FRACTIONS:
        if f2 < fraction:
            assert np.isin(subset_cells(d, sp, f2, subset_seed), cells).all(), "subsets not nested"
    assert len(cells) == SCENES_PER_TASK[fraction] * d.n_tasks
    assert np.isin(cells, sp.train_cells).all()
    assert not np.isin(cells, sp.val_cells).any() and not np.isin(cells, sp.test_cells).any()
    rows = np.flatnonzero(np.isin(d.cell_id, cells))
    sub = RD.Split(sp.fold, rows, sp.val, sp.test, cells, sp.val_cells, sp.test_cells)
    sub.assert_fit_indices(rows, d.cell_id)
    return sub


def part_array(N: int, sp_full: RD.Split, sp_sub: RD.Split) -> np.ndarray:
    """0 = train row used by this fit, 1 = validation, 2 = test, 3 = train row of this fold not used."""
    p = np.full(N, -1, np.int8)
    p[sp_full.train] = PART_UNUSED
    p[sp_sub.train] = PART_TRAIN
    p[sp_full.val] = PART_VAL
    p[sp_full.test] = PART_TEST
    assert (p >= 0).all()
    assert np.isin(sp_sub.train, sp_full.train).all()
    return p


# ----------------------------------------------------------------------------------------------------------------
# labels (plan section 3)
def perm_labels(d: RD.Data, sp: RD.Split, rng: np.random.Generator) -> np.ndarray:
    """The procedure of comp.v4_train.fit_labels_v4(scheme='perm') with a given generator: true labels (test NaN),
    then the train part and the validation part of sp each permuted within task."""
    y_true = RD.fit_labels(d, sp)
    y = y_true.copy()
    for part in (sp.train, sp.val):
        for t in range(d.n_tasks):
            idx = np.sort(part[d.task_id[part] == t])
            y[idx] = y_true[rng.permutation(idx)]
    return y


def fit_labels_l(d: RD.Data, sp_full: RD.Split, sp_sub: RD.Split, labels: str, seed: int) -> np.ndarray:
    """Fit labels of one (labels, fraction, subset, fold, training seed); no group argument (GF4 and GF7 share them).
    true: rq3_data.fit_labels. perm0: comp.v4_train.fit_labels_v4(d, sp_sub, 'perm', seed). perm r >= 1: the same
    procedure with default_rng([v4_train.PERM_SEED, fold, seed, r]). Then NaN on the unused train rows; test NaN."""
    assert labels in LABELS, labels
    assert sp_full.fold == sp_sub.fold and np.array_equal(sp_full.val, sp_sub.val) \
        and np.array_equal(sp_full.test, sp_sub.test)
    if labels == "true":
        y = RD.fit_labels(d, sp_full)
    elif labels == "perm0":
        y = V4.fit_labels_v4(d, sp_sub, "perm", seed)
    else:
        r = perm_rep_of(labels)
        y = perm_labels(d, sp_sub, np.random.default_rng([V4.PERM_SEED, sp_sub.fold, seed, r]))
    y = y.copy()
    unused = np.setdiff1d(sp_full.train, sp_sub.train)
    y[unused] = np.nan
    assert np.isnan(y[sp_full.test]).all() and np.isnan(y[unused]).all()
    assert np.isfinite(y[sp_sub.train]).all() and np.isfinite(y[sp_sub.val]).all()
    return y


# ----------------------------------------------------------------------------------------------------------------
# validation pairs and the validation AUROC (plan section 2)
def val_pairs(d: RD.Data, sp: RD.Split, y_fit: np.ndarray, c: int = C) -> tuple:
    """(f rows, s rows): validation episodes of the fold with in_E == 1, same scene (cell_id), f with fit label 1, s
    with fit label 0 and n_calls >= c. Order: scene ascending, then f ascending, then s ascending."""
    v = np.asarray(sp.val)
    yv = y_fit[v]
    assert np.isfinite(yv).all(), "validation labels must be finite"
    keep = d.in_E[v] == 1
    rows = v[keep]
    yy = yv[keep]
    f_out, s_out = [], []
    for cell in np.unique(d.cell_id[rows]):
        m = d.cell_id[rows] == cell
        F = np.sort(rows[m & (yy == 1)])
        S = np.sort(rows[m & (yy == 0) & (d.n_calls[rows] >= c)])
        for fi in F:
            for si in S:
                f_out.append(int(fi))
                s_out.append(int(si))
    f_arr, s_arr = np.array(f_out, np.int64), np.array(s_out, np.int64)
    if len(f_arr):
        assert np.isin(f_arr, sp.val).all() and np.isin(s_arr, sp.val).all()
        sp.assert_fit_indices(np.concatenate([f_arr, s_arr]), d.cell_id)
    return f_arr, s_arr


def pair_value(a, b, tol: float = TOL) -> np.ndarray:
    """1 if a > b + tol, 0.5 if |a - b| <= tol, 0 otherwise (comp.pairs.compare_scores)."""
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("non-finite scores")
    dd = a - b
    return np.where(dd > tol, 1.0, np.where(dd >= -tol, 0.5, 0.0))


def val_auroc(scores: np.ndarray, f: np.ndarray, s: np.ndarray, tol: float = TOL) -> float:
    """Mean pair value; scores indexed by episode row (an (N,) array). NaN without a pair."""
    if not len(f):
        return float("nan")
    sc = np.asarray(scores, np.float64)
    return float(pair_value(sc[f], sc[s], tol).mean())


@torch.no_grad()
def episode_scores(model, dd: RT.DevData, slot_group: str, rows: np.ndarray, c: int, N: int) -> np.ndarray:
    """(N,) array, NaN except at rows: max of the sigmoid scores over the valid calls 0..c-1 (eval mode, no random
    draw; rq3_train.score_lstm)."""
    out = np.full(N, np.nan)
    if len(rows):
        pc = RT.score_lstm(model, dd, slot_group, rows, c).astype(np.float64)
        out[rows] = np.nanmax(pc, axis=1)
    return out


# ----------------------------------------------------------------------------------------------------------------
# candidate tracking (shared by fit_long and the unit tests)
class CandTracker:
    """Tracks the four candidates from the per-epoch validation BCE / AUROC and the update checks.
    snapshot() returns a copy of the current weights (called at most once per event; the same copy is shared by the
    candidates that change at that event). Epochs are 1-based."""

    def __init__(self, patience: int = PATIENCE_SIM, snapshot=None, u_step: int = U_STEP, u_max: int = U_MAX):
        self.patience, self.u_step, self.u_max = patience, u_step, u_max
        self.snapshot = snapshot or (lambda: None)
        self.a10 = dict(val_bce=np.inf, epoch=None, state=None, wait=0, stopped=False, stop_epoch=None)
        self.a100 = dict(val_bce=np.inf, epoch=None, state=None)
        self.arank = dict(val_auroc=None, val_bce=None, epoch=None, state=None)
        self.u700 = dict(val_bce=np.inf, updates=None, epoch=None, state=None)
        self.checks = []              # (cum_updates, val_bce, epoch)
        self.epochs = {}              # epoch -> (val_bce, val_auroc)

    def is_check(self, cum: int) -> bool:
        return cum % self.u_step == 0 and 0 < cum <= self.u_max

    def epoch(self, ep: int, vl: float, auc: float) -> None:
        if not np.isfinite(vl):
            raise FloatingPointError(f"validation loss {vl} at epoch {ep}")
        self.epochs[ep] = (float(vl), float(auc))
        snap = []

        def get():
            if not snap:
                snap.append(self.snapshot())
            return snap[0]

        a = self.a10
        if not a["stopped"]:
            if vl < a["val_bce"]:
                a.update(val_bce=float(vl), epoch=ep, state=get(), wait=0)
            else:
                a["wait"] += 1
                if a["wait"] >= self.patience:
                    a.update(stopped=True, stop_epoch=ep)
        b = self.a100
        if vl < b["val_bce"]:
            b.update(val_bce=float(vl), epoch=ep, state=get())
        r = self.arank
        if np.isfinite(auc):
            if r["epoch"] is None or auc > r["val_auroc"] or (auc == r["val_auroc"] and vl < r["val_bce"]):
                r.update(val_auroc=float(auc), val_bce=float(vl), epoch=ep, state=get())

    def update(self, cum: int, vl: float, ep: int) -> None:
        assert self.is_check(cum), cum
        if not np.isfinite(vl):
            raise FloatingPointError(f"validation loss {vl} at update {cum}")
        self.checks.append((int(cum), float(vl), int(ep)))
        u = self.u700
        if vl < u["val_bce"]:
            u.update(val_bce=float(vl), updates=int(cum), epoch=int(ep), state=self.snapshot())

    def result(self) -> tuple:
        """(states {cand: state}, cand meta). ARANK without a valid validation pair and U700 without a check carry
        the A100 state with epoch / updates null."""
        a, b, r, u = self.a10, self.a100, self.arank, self.u700
        assert b["epoch"] is not None, "no epoch recorded"
        if not a["stopped"]:
            assert a["epoch"] == b["epoch"] and a["val_bce"] == b["val_bce"]
        ea = self.epochs
        states = {"A10": a["state"], "A100": b["state"],
                  "ARANK": r["state"] if r["epoch"] is not None else b["state"],
                  "U700": u["state"] if u["updates"] is not None else b["state"]}
        meta = {"A10": dict(epoch=a["epoch"], val_bce=a["val_bce"], val_auroc=ea[a["epoch"]][1],
                            stopped=bool(a["stopped"]), stop_epoch=a["stop_epoch"]),
                "A100": dict(epoch=b["epoch"], val_bce=b["val_bce"], val_auroc=ea[b["epoch"]][1]),
                "ARANK": (dict(epoch=r["epoch"], val_bce=r["val_bce"], val_auroc=r["val_auroc"])
                          if r["epoch"] is not None else dict(epoch=None, val_bce=None, val_auroc=float("nan"))),
                "U700": (dict(updates=u["updates"], epoch=u["epoch"], val_bce=u["val_bce"])
                         if u["updates"] is not None else dict(updates=None, epoch=None, val_bce=None))}
        return states, meta

    def ucheck_array(self) -> np.ndarray:
        out = np.full((N_UCHECK, 3), np.nan)
        for k, (cum, vl, ep) in enumerate(self.checks):
            out[k] = (cum, vl, ep)
        return out


def overfit_sign(hist: np.ndarray) -> bool:
    """Plan section 5: validation BCE of the last epoch above the fit's minimum AND train BCE of the last epoch below
    the train BCE of the epoch of that minimum (earliest minimum)."""
    vb, tb = hist[:, 2], hist[:, 1]
    k = int(np.argmin(vb))                # first occurrence = earliest on ties
    return bool(vb[-1] > vb[k] and tb[-1] < tb[k])


# ----------------------------------------------------------------------------------------------------------------
def fit_long(dd: RT.DevData, d: RD.Data, sp_sub: RD.Split, y_fit: np.ndarray, group: str, c: int, lr: float,
             wd: float, seed: int, max_epochs: int = MAX_EPOCHS, patience_sim: int = PATIENCE_SIM, batch: int = BATCH,
             record: bool = True, model_cls=None):
    """Train one monitor for max_epochs epochs; returns (model with the final weights, {cand: state_dict}, info).

    The operations of comp.gf.fit_gf in the same order (guards, seed_int, torch.manual_seed, make_model,
    set_stats(slot_stats(train rows used)), Adam, the batch generator over the train rows used, masked BCE, validation
    BCE per epoch via rq3_train.eval_loss). Differences: no break at the patience limit (A10 is frozen where fit_gf
    stops); record=True adds, after every epoch, the validation same-scene AUROC and, right after optimizer step
    50, 100, ..., 700, a validation BCE check. Both run in eval mode under no_grad and draw no random number; the
    model is put back in train mode after an update check. record=False switches both additions off."""
    sg = GF.slot_group_of(group)
    slots = RD.GROUPS[sg]
    sp = sp_sub
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isfinite(y_fit[sp.train]).all() and np.isfinite(y_fit[sp.val]).all()
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    rest = np.setdiff1d(np.arange(d.N), np.concatenate([sp.train, sp.val]))
    assert np.isnan(y_fit[rest]).all(), "labels outside the train rows used and the validation rows must be NaN"
    vf, vs = val_pairs(d, sp, y_fit, c) if record else (np.zeros(0, np.int64), np.zeros(0, np.int64))
    vrows = np.unique(np.concatenate([vf, vs])) if len(vf) else np.zeros(0, np.int64)
    t0 = time.time()
    si = RT.seed_int(seed, sp.fold, c)
    torch.manual_seed(si)
    model = GF.make_model(group, d.n_tasks, model_cls).to(dd.device)
    model.set_stats(RT.slot_stats(dd, slots, sp.train, c))
    init_sha = GF.state_sha1(model)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    g = torch.Generator().manual_seed(si)
    y = torch.as_tensor(np.nan_to_num(y_fit, nan=-1.0), dtype=torch.float32, device=dd.device)  # unused rows never read
    tr = torch.as_tensor(sp.train)
    tracker = CandTracker(patience_sim, snapshot=lambda: copy.deepcopy(model.state_dict()))
    hist = np.full((max_epochs, len(HIST_COLS)), np.nan)
    cum = 0
    for ep in range(max_epochs):
        te = time.time()
        model.train()
        perm = tr[torch.randperm(len(tr), generator=g)].to(dd.device)
        tl, tn, n_up = 0.0, 0.0, 0
        for b in range(0, len(perm), batch):
            ii = perm[b:b + batch]
            x, sh, m = dd.inputs(slots, ii, c)
            s_, n_ = RT._masked_bce(model(x, sh), y[ii], m)
            loss = s_ / n_
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tl += float(s_.detach())
            tn += float(n_)
            cum += 1
            n_up += 1
            if record and tracker.is_check(cum):
                vlu = RT.eval_loss(model, dd, slots, sp.val, y, c)       # eval mode, no_grad
                tracker.update(cum, vlu, ep + 1)
                model.train()
        vl = RT.eval_loss(model, dd, slots, sp.val, y, c)
        if not np.isfinite(vl):
            raise FloatingPointError(f"validation loss {vl} at epoch {ep}")
        auc = float("nan")
        if record and len(vf):
            auc = val_auroc(episode_scores(model, dd, sg, vrows, c, d.N), vf, vs)
        tracker.epoch(ep + 1, vl, auc)
        hist[ep] = (ep + 1, tl / tn, vl, auc, len(vf), n_up, cum, time.time() - te)
    train_time = time.time() - t0
    states, cmeta = tracker.result()
    shas = {k: sd_sha1(v) for k, v in states.items()}
    info = dict(epochs_run=int(max_epochs), max_epochs=int(max_epochs), hist=hist, ucheck=tracker.ucheck_array(),
                cand=cmeta, cand_state_sha1=shas, n_val_pairs=int(len(vf)), overfit_sign=overfit_sign(hist),
                train_time_s=float(train_time), n_params=int(n_params(model)), seed_int=int(si), init_sha1=init_sha,
                n_train=int(len(sp.train)), n_val=int(len(sp.val)), n_test=int(len(sp.test)),
                subset_sha=rows_sha(sp.train), y_fit_sha=y_fit_sha(y_fit), slot_group=sg,
                n_ucheck=len(tracker.checks), model_cls=type(model).__name__, record=bool(record))
    return model, states, info


def score_cands(model, states: dict, dd: RT.DevData, group: str, n: int, c: int = C) -> np.ndarray:
    """(4, n, c) float32: per-call sigmoid scores of every episode for the candidates in CANDIDATES order, via
    comp.gf.score_all (rq3_train.score_lstm); identical states are scored once. The model's weights are replaced.
    Stored in the fit file; never evaluated here."""
    out = np.full((len(CANDIDATES), n, c), np.nan, np.float32)
    done = {}
    for k, cand in enumerate(CANDIDATES):
        sha = sd_sha1(states[cand])
        if sha not in done:
            model.load_state_dict(states[cand])
            model.eval()
            done[sha] = GF.score_all(model, dd, group, n, c)
        out[k] = done[sha]
    return out


def dedup_states(states: dict) -> tuple:
    """({sha1: state_dict on cpu}, {cand: sha1}) with identical candidate states stored once."""
    st, key = {}, {}
    for cand in CANDIDATES:
        sha = sd_sha1(states[cand])
        key[cand] = sha
        if sha not in st:
            st[sha] = {k: v.detach().cpu().clone() for k, v in states[cand].items()}
    return st, key


def meta_json(meta: dict) -> str:
    return json.dumps(meta)
