"""Phase 4 (V4, EXPLORATORY), experiment E1: BCE plus a same-scene pairwise ranking term (specification
docs/plan/PLAN_1223_V4.md, sections 2 and 3).

This module only ADDS code; comp.rq3_data, comp.rq3_models and comp.rq3_train are imported and never modified.

Contents
  fit_v4()            one training function. lam = 0 runs exactly the operations of comp.rq3_train.fit_lstm in the same
                      order (no pair forward, no extra random draw), so it reproduces fit_lstm bit for bit; lam > 0 adds
                      R = mean softplus(s_success - s_failure) of the pairs of the step (section 3.2). The model class is
                      an argument (default MonitorLSTM): any class with the constructor (dims, n_tasks, **kwargs),
                      set_stats(stats) and forward(x, shared) -> per-call logits (B, c) can be trained through the same
                      code with lam = 0 (BCE only) or lam > 0.
  build_pool()        the pair pool of one fold and part (section 3.1): same scene, both in E, both in the part, both
                      n_calls >= 25, fit labels one failure and one success.
  draw_epoch()        the pair draws of one (fold, training seed, epoch), verbatim section 3.2.
  repair()            the same-task re-pairing of section 3.6 (SS-c / ST-c), with the 'unpairable' marks.
  PairSchedule        draws of every epoch for one arm: hybrid (all draws), ssc (kept draws, original pairs), stc (kept
                      draws, re-paired successes).
  fit_labels_v4()     label schemes of section 3.5: true, perm (within task, train and validation separately, seed
                      20261220), bern (Bernoulli with the per-part, per-task failure rate, seed 20261221).

Leak guards (as fit_lstm): test labels are NaN when they reach the fitting code; every index used for fitting, for
selection or in a pair is checked against the test scenes (Split.assert_fit_indices).
"""
from __future__ import annotations

import copy
import hashlib
import time
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F

from comp import rq3_data as RD
from comp import rq3_train as RT
from comp.rq3_models import MonitorLSTM, n_params

C_V4 = 25                    # the only cutoff of V4
POOL_MIN_CALLS = 25          # both members of a pair have all 25 calls
PAIR_SEED = 20261222         # pair draws: default_rng([PAIR_SEED, fold, seed, epoch])
PERM_SEED = 20261220         # within-task permutation: default_rng([PERM_SEED, fold, seed])
BERN_SEED = 20261221         # Bernoulli labels: default_rng([BERN_SEED, fold, seed])
PAIRS_PER_STEP = 16
LAMBDA = 0.5
ARMS = ("bce0", "hybrid", "ssc", "stc")
ARM_LAMBDA = {"bce0": 0.0, "hybrid": LAMBDA, "ssc": LAMBDA, "stc": LAMBDA}
LABEL_SCHEMES = ("true", "perm", "bern")


# ----------------------------------------------------------------------------------------------------------------
# labels (section 3.5)
def fit_labels_v4(d: RD.Data, sp: RD.Split, scheme: str, seed: int) -> np.ndarray:
    """Fit labels (float, 1 = failure, NaN on every TEST episode). Depends only on (scheme, fold, training seed) and the
    dataset, never on the group, arm or grid configuration."""
    y_true = RD.fit_labels(d, sp)                      # true labels, test NaN
    if scheme == "true":
        return y_true
    y = y_true.copy()
    if scheme == "perm":
        rng = np.random.default_rng([PERM_SEED, sp.fold, seed])
        for part in (sp.train, sp.val):
            for t in range(d.n_tasks):
                idx = np.sort(part[d.task_id[part] == t])
                y[idx] = y_true[rng.permutation(idx)]
    elif scheme == "bern":
        rng = np.random.default_rng([BERN_SEED, sp.fold, seed])
        fit = np.sort(np.concatenate([sp.train, sp.val]))
        part_of = sp.part(d.N)
        p = np.full((2, d.n_tasks), np.nan)
        for k, part in ((RD.PART_TRAIN, sp.train), (RD.PART_VAL, sp.val)):
            for t in range(d.n_tasks):
                m = part[d.task_id[part] == t]
                if len(m):
                    p[k, t] = float(y_true[m].mean())
        pr = p[part_of[fit], d.task_id[fit]]
        assert np.isfinite(pr).all()
        y[fit] = (rng.random(len(fit)) < pr).astype(np.float64)
    else:
        raise KeyError(scheme)
    assert np.isnan(y[sp.test]).all()
    return y


def y_fit_sha(y_fit: np.ndarray) -> str:
    """Same definition as complementarity/scripts/rq3_run.py (meta 'y_fit_sha')."""
    return hashlib.sha1(np.nan_to_num(y_fit, nan=-1.0).astype(np.int8).tobytes()).hexdigest()


# ----------------------------------------------------------------------------------------------------------------
# pair pool (section 3.1)
@dataclass
class PairPool:
    fold: int
    part: str                  # "train" or "val"
    cells: np.ndarray          # pool scenes (cell_id), ascending
    F: list                    # per scene: failing rows (ascending)
    S: list                    # per scene: successful rows (ascending)
    task: np.ndarray           # task id per scene

    @property
    def n_F(self) -> np.ndarray:
        return np.array([len(x) for x in self.F], np.int64)

    @property
    def n_S(self) -> np.ndarray:
        return np.array([len(x) for x in self.S], np.int64)

    @property
    def n_pairs(self) -> int:
        return int((self.n_F * self.n_S).sum())

    def all_pairs(self) -> tuple:
        """Every eligible pair: (f rows, s rows, scene) ordered by scene, then j = (F[j // n_S], S[j % n_S])."""
        f, s, g = [], [], []
        for c, Fc, Sc in zip(self.cells, self.F, self.S):
            for j in range(len(Fc) * len(Sc)):
                f.append(Fc[j // len(Sc)])
                s.append(Sc[j % len(Sc)])
                g.append(c)
        return np.array(f, np.int64), np.array(s, np.int64), np.array(g, np.int64)

    def rows(self) -> np.ndarray:
        if not len(self.cells):
            return np.zeros(0, np.int64)
        return np.sort(np.concatenate([np.concatenate([a, b]) for a, b in zip(self.F, self.S)]))


def build_pool(d: RD.Data, sp: RD.Split, y_fit: np.ndarray, part: str, min_calls: int = POOL_MIN_CALLS) -> PairPool:
    idx = {"train": sp.train, "val": sp.val}[part]
    y = y_fit[idx]
    assert np.isfinite(y).all(), "fit labels of the pool part must be finite"
    ok = (d.in_E[idx] == 1) & (d.n_calls[idx] >= min_calls)
    rows = idx[ok]
    yy = y_fit[rows]
    cells, F_, S_, task = [], [], [], []
    for c in np.unique(d.cell_id[rows]):
        r = rows[d.cell_id[rows] == c]
        f = np.sort(r[yy[d.cell_id[rows] == c] == 1])
        s = np.sort(r[yy[d.cell_id[rows] == c] == 0])
        if len(f) and len(s):
            cells.append(int(c))
            F_.append(f.astype(np.int64))
            S_.append(s.astype(np.int64))
            task.append(int(d.task_id[r[0]]))
    pool = PairPool(sp.fold, part, np.array(cells, np.int64), F_, S_, np.array(task, np.int64))
    # leak guards: pool scenes are scenes of the part, never test scenes
    if len(pool.cells):
        sp.assert_fit_indices(pool.rows(), d.cell_id)
        assert np.isin(pool.cells, sp.train_cells if part == "train" else sp.val_cells).all()
    return pool


# ----------------------------------------------------------------------------------------------------------------
# pair draws (section 3.2) and the same-task re-pairing (section 3.6)
def n_steps_of(n_train: int, batch: int = RT.BATCH) -> int:
    return (n_train + batch - 1) // batch


def draw_epoch(pool: PairPool, fold: int, seed: int, epoch: int, n_steps: int, per_step: int = PAIRS_PER_STEP) -> dict:
    """Draws of one epoch, verbatim section 3.2. Returns dict(f, s, cell, task) of length n_steps * per_step (empty
    arrays when the pool is empty). Depends only on (fold, seed, epoch) and the pool (= the fit labels)."""
    n = n_steps * per_step
    if not len(pool.cells):
        z = np.zeros(0, np.int64)
        return dict(f=z, s=z, cell=z, task=z)
    rng = np.random.default_rng([PAIR_SEED, fold, seed, epoch])
    nF, nS = pool.n_F, pool.n_S
    a = rng.integers(0, len(pool.cells), size=n)
    j = rng.integers(0, nF[a] * nS[a])
    f = np.array([pool.F[ai][ji // nS[ai]] for ai, ji in zip(a, j)], np.int64)
    s = np.array([pool.S[ai][ji % nS[ai]] for ai, ji in zip(a, j)], np.int64)
    return dict(f=f, s=s, cell=pool.cells[a], task=pool.task[a])


def repair(cell: np.ndarray, task: np.ndarray, s: np.ndarray) -> tuple:
    """Same-task re-pairing of one epoch's draws (section 3.6).
    Returns (s_new, unpairable): s_new[i] = the successful row paired with draw i's failure in ST-c (= s[i] for
    unpairable draws, which neither arm uses); unpairable (bool) = draws dropped from BOTH SS-c and ST-c."""
    cell, task, s = np.asarray(cell), np.asarray(task), np.asarray(s)
    s_new = s.copy()
    drop = np.zeros(len(s), bool)
    for t in np.unique(task):
        pos = np.flatnonzero(task == t)                       # positions in the list, ascending
        order = pos[np.lexsort((pos, cell[pos]))]             # sorted by (cell_id, position)
        m = len(order)
        u, cnt = np.unique(cell[order], return_counts=True)   # cell ids ascending
        b = int(cnt.max())
        top = int(u[int(np.argmax(cnt))])                     # ties: smallest cell_id
        if 2 * b <= m:
            kept, shift = order, b
        else:
            n_drop = 2 * b - m
            top_pos = order[cell[order] == top]               # in sorted order (contiguous)
            dropped = top_pos[len(top_pos) - n_drop:]
            drop[dropped] = True
            kept = order[~np.isin(order, dropped)]
            shift = m - b
        mk = len(kept)
        if mk:
            s_new[kept] = s[kept[(np.arange(mk) + shift) % mk]]
    return s_new, drop


class PairSchedule:
    """Pairs of every epoch for one arm (hybrid, ssc, stc), one fold, one training seed and one label set.
    epoch(ep) -> dict(f, s, keep): f and s rows of the n_steps * 16 draws; keep = False for draws the arm does not use.
    force_no_drop (unit test only): treat the 'unpairable' marks as empty (SS-c must then equal Hybrid)."""

    def __init__(self, pool: PairPool, fold: int, seed: int, n_steps: int, arm: str, force_no_drop: bool = False):
        assert arm in ("hybrid", "ssc", "stc"), arm
        self.pool, self.fold, self.seed, self.n_steps, self.arm = pool, fold, seed, n_steps, arm
        self.force_no_drop = force_no_drop

    @property
    def empty(self) -> bool:
        return not len(self.pool.cells)

    def epoch(self, ep: int) -> dict:
        dr = draw_epoch(self.pool, self.fold, self.seed, ep, self.n_steps)
        f, s = dr["f"], dr["s"]
        keep = np.ones(len(f), bool)
        if self.arm in ("ssc", "stc") and len(f):
            s_new, drop = repair(dr["cell"], dr["task"], s)
            if self.force_no_drop:
                drop = np.zeros_like(drop)
            keep = ~drop
            if self.arm == "stc":
                s = s_new
        return dict(f=f, s=s, keep=keep, cell=dr["cell"], task=dr["task"])

    def sha1(self, n_epochs: int) -> str:
        """Fingerprint of the pairs of epochs 0..n_epochs-1 (f, s, keep), independent of the group and grid
        configuration by construction."""
        h = hashlib.sha1()
        for ep in range(n_epochs):
            e = self.epoch(ep)
            h.update(np.asarray(e["f"], np.int64).tobytes())
            h.update(np.asarray(e["s"], np.int64).tobytes())
            h.update(np.asarray(e["keep"], np.int8).tobytes())
        return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------
# loss pieces
def episode_max_logit(logit: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """s = max over the existing calls of the per-call logit; calls that do not exist (mask 0) never win."""
    return logit.masked_fill(mask <= 0, float("-inf")).max(dim=1).values


def ranknet(s_fail: torch.Tensor, s_succ: torch.Tensor) -> torch.Tensor:
    """RankNet pair loss, mean over pairs of softplus(s_success - s_failure)."""
    return F.softplus(s_succ - s_fail).mean()


@torch.no_grad()
def eval_rank_loss(model, dd: RT.DevData, slots, f: np.ndarray, s: np.ndarray, c: int, chunk: int = 512) -> float:
    """Mean over the given pairs (equal weight) of softplus(s_success - s_failure), eval mode, no random draw.
    NaN when there is no pair."""
    if not len(f):
        return float("nan")
    model.eval()
    rows = np.unique(np.concatenate([f, s]))
    sc = {}
    for b in range(0, len(rows), chunk):
        ii = torch.as_tensor(rows[b:b + chunk], device=dd.device)
        x, sh, m = dd.inputs(slots, ii, c)
        v = episode_max_logit(model(x, sh), m).double().cpu().numpy()
        sc.update(zip(rows[b:b + chunk].tolist(), v.tolist()))
    sf = torch.tensor([sc[int(i)] for i in f], dtype=torch.float64)
    ss = torch.tensor([sc[int(i)] for i in s], dtype=torch.float64)
    return float(F.softplus(ss - sf).mean())


def state_sha1(model) -> str:
    h = hashlib.sha1()
    for k, v in model.state_dict().items():
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------
def fit_v4(dd: RT.DevData, d: RD.Data, sp: RD.Split, y_fit: np.ndarray, group: str, c: int, lr: float, wd: float,
           seed: int, lam: float = 0.0, schedule: PairSchedule | None = None, val_pool: PairPool | None = None,
           model_cls=MonitorLSTM, model_kwargs: dict | None = None, max_epochs: int = RT.MAX_EPOCHS,
           patience: int = RT.PATIENCE, batch: int = RT.BATCH):
    """Train one monitor; returns (model with the best-validation weights, info dict).

    lam = 0: the operations of rq3_train.fit_lstm in the same order (the schedule is not used, nothing is drawn).
    lam > 0: every step = BCE forward of the 64-episode batch -> pair forward of [f_1..f_k, s_1..s_k] (train mode) ->
    loss = BCE + lam * R -> one backward -> one opt.step(). k = the kept draws of the step (16 for Hybrid); no pair
    forward when k = 0 (R = 0). Early stopping and selection use the validation BCE only. The validation ranking loss
    (all pairs of val_pool, equal weight, eval mode) is recorded per epoch and never used for a decision."""
    slots = RD.GROUPS[group]
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isfinite(y_fit[sp.train]).all() and np.isfinite(y_fit[sp.val]).all()
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    use_rank = lam > 0
    n_steps = n_steps_of(len(sp.train), batch)
    if use_rank:
        assert schedule is not None, "lam > 0 needs a pair schedule"
        assert schedule.fold == sp.fold and schedule.n_steps == n_steps
        if len(schedule.pool.cells):
            sp.assert_fit_indices(schedule.pool.rows(), d.cell_id)
            assert np.isin(schedule.pool.rows(), sp.train).all(), "training pairs must come from the train part"
    vf, vs = (np.zeros(0, np.int64),) * 2
    if val_pool is not None and len(val_pool.cells):
        vf, vs, _ = val_pool.all_pairs()
        sp.assert_fit_indices(np.concatenate([vf, vs]), d.cell_id)
        assert np.isin(np.concatenate([vf, vs]), sp.val).all()
    t0 = time.time()
    si = RT.seed_int(seed, sp.fold, c)
    torch.manual_seed(si)
    model = model_cls(RD.slot_dims(group), d.n_tasks, **(model_kwargs or {})).to(dd.device)
    model.set_stats(RT.slot_stats(dd, slots, sp.train, c))
    init_sha = state_sha1(model)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    g = torch.Generator().manual_seed(si)
    y = torch.as_tensor(np.nan_to_num(y_fit, nan=-1.0), dtype=torch.float32, device=dd.device)  # test rows unused
    tr = torch.as_tensor(sp.train)
    best, best_state, best_ep, wait, hist = np.inf, None, -1, 0, []
    vrank, trank, n_drop, n_draw, n_used = [], [], 0, 0, 0
    for ep in range(max_epochs):
        model.train()
        perm = tr[torch.randperm(len(tr), generator=g)].to(dd.device)
        if use_rank:
            sch = schedule.epoch(ep)
            if len(sch["f"]):
                assert len(sch["f"]) == n_steps * PAIRS_PER_STEP
                n_draw += len(sch["f"])
                n_drop += int((~sch["keep"]).sum())
        tl, tn, rl, rn = 0.0, 0.0, 0.0, 0
        for b in range(0, len(perm), batch):
            ii = perm[b:b + batch]
            x, sh, m = dd.inputs(slots, ii, c)
            s_, n_ = RT._masked_bce(model(x, sh), y[ii], m)
            loss = s_ / n_
            if use_rank and len(sch["f"]):
                st = b // batch
                sl = slice(PAIRS_PER_STEP * st, PAIRS_PER_STEP * (st + 1))
                kp = sch["keep"][sl]
                fr, sr = sch["f"][sl][kp], sch["s"][sl][kp]
                k = len(fr)
                if k:
                    pi = torch.as_tensor(np.concatenate([fr, sr]), device=dd.device)
                    xp, shp, mp = dd.inputs(slots, pi, c)
                    sc = episode_max_logit(model(xp, shp), mp)
                    r = ranknet(sc[:k], sc[k:])
                    loss = loss + lam * r
                    rl += float(r.detach()) * k
                    rn += k
                    n_used += k
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tl += float(s_.detach())
            tn += float(n_)
        vl = RT.eval_loss(model, dd, slots, sp.val, y, c)
        hist.append((tl / tn, vl))
        vrank.append(eval_rank_loss(model, dd, slots, vf, vs, c))
        trank.append(rl / rn if rn else float("nan"))
        if not np.isfinite(vl):
            raise FloatingPointError(f"validation loss {vl} at epoch {ep}")
        if vl < best:
            best, best_ep, wait = vl, ep, 0
            best_state = copy.deepcopy(model.state_dict())
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    model.eval()
    info = dict(val_loss=float(best), best_epoch=int(best_ep), epochs_run=len(hist), train_time_s=time.time() - t0,
                history=[[float(a), float(b)] for a, b in hist], n_params=n_params(model), seed_int=si,
                lam=float(lam), val_rank_history=[float(v) for v in vrank],
                train_rank_history=[float(v) for v in trank],
                val_rank_loss=float(vrank[best_ep]), n_val_pairs=int(len(vf)),
                n_draws_run=int(n_draw), n_dropped_run=int(n_drop), n_pairs_used=int(n_used),
                rank_empty=bool(use_rank and schedule.empty), init_sha1=init_sha, model_cls=model_cls.__name__)
    return model, info
