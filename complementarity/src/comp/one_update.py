"""One-update monitor U (phase 2, PREREGISTRATION_ADDENDUM section B2-B4). EXPLORATORY analysis.

Question: the same monitor, with the same start, time, action history and weights, scored once with the FIRST frame
and once with the CURRENT frame in its image slot at the scoring call. Does the current frame improve the prediction?

Architecture (B2): exactly MonitorLSTM with the M6 / M7 slots (A, P, V0, Vt), 954,241 parameters, no branch id.
  stale stream  the Vt slot holds V0 at EVERY call; the LSTM state (h_t, c_t) is carried along this stream only;
                stale logit s^R_t = head(h_t).
  fresh output  for call t: start from the stale state after call t-1 (zero state for t = 0) and make ONE LSTM step
                whose Vt slot holds the current frame V_t (all other slot inputs, shared inputs and weights identical);
                fresh logit s^F_t. At t = 0 fresh == stale (V_0 is V0).
  At cutoff c the score uses calls 0..c-1; the scoring call is c-1: every image slot of calls 0..c-2 is V0 and only
  call c-1 has two branches.
  torch.nn.LSTM returns only the hidden states of a sequence, not the cell states, so the stale stream is stepped one
  call at a time (c <= 25); the fresh steps of all calls are then one batched single-step LSTM call. ou_selftest checks
  that the stepped stale stream equals the one-shot MonitorLSTM forward on the same (M6-style) inputs.
  Dropout (training only, as in MonitorLSTM): the A, P and V0 projections are computed once and shared by both
  branches (same dropout mask); the Vt projection of the fresh branch gets its own dropout draw.

Standardisation (B3): mean and sd per dimension from the TRAINING episodes only (valid calls t < min(L, c)), as in
comp.rq3_train.slot_stats; for the Vt slot the statistics are pooled over the inputs of both branches: the stale
inputs (V0 at every valid call) plus the fresh inputs (variant 'every': V_t at every valid call; variant 'last': V_{c-1}
of the episodes with L >= c), every input row weighted 1.

Loss (B3), label = final failure, binary cross-entropy on logits:
  'every' (PRIMARY design)   per valid call t < min(c, L): 0.5 * [BCE(stale_t) + BCE(fresh_t)]; mean over valid calls.
  'last'  (U-last, literal)  equal-weight average of the per-call loss of the all-stale sequence and of the sequence
                             whose last call (c-1) is fresh: stale weight 1 at t < c-1 and 0.5 at t = c-1, fresh weight
                             0.5 at t = c-1, only for episodes with L >= c (shorter ones: all-stale, weight 1); divided
                             by the number of valid calls. The fresh branch is then 0.5 / c of an episode's loss.
  In both variants w_stale + w_fresh = 1 at every valid call, so the normaliser is the number of valid calls. The
  validation loss is the same formula over all valid validation calls. Everything else as comp.rq3_train.fit_lstm
  (Adam with L2 weight decay, batch 64, at most 100 epochs, patience 10, best-epoch weights, seed_int, TF32 off).

Scoring (B4): per-call sigmoid scores of the stale stream and of the fresh output, (n, c), NaN beyond L.
  uR = stale[c-1], uF = fresh[c-1]                       (current scores; NaN when L < c)
  rR = max(stale[0..c-1]), rF = max(stale[0..c-2], fresh[c-1])   (running-max versions, for contrast only)
  The fresh slot can also be filled with a donor replicate's frame (image-content check B6; donor rule of
  comp.rq3_data.swap_donors, call 0 stays the episode's own frame) or with V0 (equivalence check B7).
"""
from __future__ import annotations

import copy
import time

import numpy as np
import torch
import torch.nn.functional as F

from comp import rq3_data as RD, rq3_train as RT
from comp.rq3_models import MonitorLSTM, n_params

N_PARAMS = 954_241
VARIANTS = ("every", "last")
STALE_SLOTS = RD.GROUPS["M6"]          # (A, A), (P, P), (V0, V0), (Vt, V0): the stale inputs
SLOT_VT = "Vt"


# ----------------------------------------------------------------------------------------------------------------
def new_model(n_tasks: int = 10) -> MonitorLSTM:
    """The network of U: MonitorLSTM with the M7 slots (identical to M6), 954,241 parameters."""
    assert RD.slot_dims("M6") == RD.slot_dims("M7")
    m = MonitorLSTM(RD.slot_dims("M7"), n_tasks)
    assert m.slots == ["A", "P", "V0", "Vt"], m.slots
    assert n_params(m) == N_PARAMS, n_params(m)
    return m


def _proj(model: MonitorLSTM, slot: str, x: torch.Tensor) -> torch.Tensor:
    """Standardise with the model's buffers, project, dropout (MonitorLSTM.embed for one slot)."""
    return model.drop(model.proj[slot]((x.float() - getattr(model, f"mu_{slot}")) / getattr(model, f"sd_{slot}")))


def forward_ou(model: MonitorLSTM, x_stale: dict, fresh_vt: torch.Tensor, shared: torch.Tensor,
               return_states: bool = False):
    """Stale and fresh logits of a batch of sequences of length c.

    x_stale   {A, P, V0, Vt}: (B, c, dim) with Vt == V0 at every call (comp.rq3_train.DevData.inputs with the M6 slots)
    fresh_vt  (B, c, 3072): the frame placed in the Vt slot of the fresh step of each call
    shared    (B, c, 11) task one-hot and call index / 50
    Returns (stale (B, c), fresh (B, c)) logits [, (h (B, c, H), cell (B, c, H)) of the stale stream]."""
    z = {s: _proj(model, s, x_stale[s]) for s in model.slots}
    emb_s = torch.cat([z[s] for s in model.slots] + [shared], dim=-1)
    zf = dict(z)
    zf[SLOT_VT] = _proj(model, SLOT_VT, fresh_vt)
    emb_f = torch.cat([zf[s] for s in model.slots] + [shared], dim=-1)
    B, c, D = emb_s.shape
    H = model.lstm.hidden_size
    st = (emb_s.new_zeros(1, B, H), emb_s.new_zeros(1, B, H))
    hs, cs = [], []
    for t in range(c):                                   # stale stream, one call at a time (cell states needed)
        _, st = model.lstm(emb_s[:, t:t + 1], st)
        hs.append(st[0][0])
        cs.append(st[1][0])
    h_all = torch.stack(hs, 1)                          # (B, c, H)
    c_all = torch.stack(cs, 1)
    stale = model.head(h_all).squeeze(-1)
    zero = emb_s.new_zeros(B, 1, H)
    h_prev = torch.cat([zero, h_all[:, :-1]], 1).reshape(1, B * c, H).contiguous()
    c_prev = torch.cat([zero, c_all[:, :-1]], 1).reshape(1, B * c, H).contiguous()
    hf, _ = model.lstm(emb_f.reshape(B * c, 1, D), (h_prev, c_prev))   # one step from the previous stale state
    fresh = model.head(hf.reshape(B, c, H)).squeeze(-1)
    if return_states:
        return stale, fresh, (h_all, c_all)
    return stale, fresh


# ----------------------------------------------------------------------------------------------------------------
def fresh_input(dd: RT.DevData, idx: torch.Tensor, c: int, mode="own") -> torch.Tensor:
    """(B, c, 3072) frame for the fresh step of every call.
    mode 'own'  = V_t of the episode (the design); 'v0' = V0 at every call (equivalence check B7);
    a (N,) integer array / tensor = donor episode per receiver (image-content check B6): calls 1..c-1 take the
    donor's frame at the same call, call 0 keeps the episode's own frame (same convention as the phase-1 swap)."""
    if isinstance(mode, str):
        if mode == "own":
            return dd.V[idx, :c]
        if mode == "v0":
            return dd.V[idx, 0:1].expand(-1, c, -1)
        raise KeyError(mode)
    dn = torch.as_tensor(np.asarray(mode), device=dd.device)
    return torch.cat([dd.V[idx, 0:1], dd.V[dn[idx], 1:c]], dim=1)


def inputs(dd: RT.DevData, idx: torch.Tensor, c: int, mode="own"):
    x, sh, m = dd.inputs(STALE_SLOTS, idx, c)
    return x, fresh_input(dd, idx, c, mode), sh, m


def loss_weights(variant: str, L: torch.Tensor, c: int):
    """(w_stale, w_fresh), each (B, c); w_stale + w_fresh = 1 on every valid call (t < min(L, c)), 0 elsewhere."""
    valid = (torch.arange(c, device=L.device)[None, :] < L[:, None]).float()
    if variant == "every":
        return 0.5 * valid, 0.5 * valid
    if variant == "last":
        ws = valid.clone()
        wf = torch.zeros_like(valid)
        has = L >= c
        ws[has, c - 1] = 0.5
        wf[has, c - 1] = 0.5
        return ws, wf
    raise KeyError(variant)


def loss_sums(stale, fresh, y, ws, wf):
    """(sum of weighted BCE, number of valid calls) of one batch."""
    yy = y[:, None].expand_as(stale)
    bs = F.binary_cross_entropy_with_logits(stale, yy, reduction="none")
    bf = F.binary_cross_entropy_with_logits(fresh, yy, reduction="none")
    return (bs * ws + bf * wf).sum(), (ws + wf).sum()


@torch.no_grad()
def ou_stats(dd: RT.DevData, idx: np.ndarray, c: int, variant: str, chunk: int = 256) -> dict:
    """Standardisation statistics from the episodes idx (the TRAINING episodes): A, P, V0 exactly as
    comp.rq3_train.slot_stats over the valid calls; Vt pooled over the stale inputs (V0 at every valid call) and the
    fresh inputs of the variant (see the module docstring)."""
    st = RT.slot_stats(dd, STALE_SLOTS, idx, c, chunk)
    s1 = s2 = n = None
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        L = dd.L[ii]
        valid = (torch.arange(c, device=dd.device)[None, :] < L[:, None]).double()
        v0 = dd.V[ii, 0].double()                                         # stale inputs: V0 x n_valid
        nv = valid.sum(1)
        a1 = (v0 * nv[:, None]).sum(0)
        a2 = (v0 * v0 * nv[:, None]).sum(0)
        an = nv.sum()
        if variant == "every":
            fv = dd.V[ii, :c].double() * valid[..., None]
            a1 = a1 + fv.sum((0, 1))
            a2 = a2 + (fv * fv).sum((0, 1))
            an = an + valid.sum()
        elif variant == "last":
            has = L >= c
            fv = dd.V[ii[has], c - 1].double()
            a1 = a1 + fv.sum(0)
            a2 = a2 + (fv * fv).sum(0)
            an = an + has.double().sum()
        else:
            raise KeyError(variant)
        s1, s2, n = (a1, a2, an) if s1 is None else (s1 + a1, s2 + a2, n + an)
    mu = s1 / n
    var = torch.clamp(s2 / n - mu * mu, min=0.0)
    st[SLOT_VT] = (mu.float().cpu().numpy(), var.sqrt().float().cpu().numpy())
    return st


@torch.no_grad()
def eval_loss(model, dd: RT.DevData, idx: np.ndarray, y: torch.Tensor, c: int, variant: str,
              chunk: int = 512) -> dict:
    """Validation loss of the variant (the selection criterion, key 'loss') and, for information, the mean BCE of
    the stale stream on all valid calls, of the fresh output on all valid calls and of the fresh output at call c-1
    (episodes with L >= c). All on the episodes idx (validation scenes)."""
    model.eval()
    tot = n = 0.0
    acc = dict(stale=[0.0, 0.0], fresh_all=[0.0, 0.0], fresh_last=[0.0, 0.0])
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, fv, sh, m = inputs(dd, ii, c)
        st, fr = forward_ou(model, x, fv, sh)
        ws, wf = loss_weights(variant, dd.L[ii], c)
        a, b = loss_sums(st, fr, y[ii], ws, wf)
        tot += float(a)
        n += float(b)
        yy = y[ii][:, None].expand_as(st)
        bs = F.binary_cross_entropy_with_logits(st, yy, reduction="none")
        bf = F.binary_cross_entropy_with_logits(fr, yy, reduction="none")
        acc["stale"][0] += float((bs * m).sum())
        acc["stale"][1] += float(m.sum())
        acc["fresh_all"][0] += float((bf * m).sum())
        acc["fresh_all"][1] += float(m.sum())
        has = (dd.L[ii] >= c).float()
        acc["fresh_last"][0] += float((bf[:, c - 1] * has).sum())
        acc["fresh_last"][1] += float(has.sum())
    out = dict(loss=tot / n)
    for k, (a, b) in acc.items():
        out[f"bce_{k}"] = a / b if b else float("nan")
    return out


def fit_ou(dd: RT.DevData, d: RD.Data, sp: RD.Split, y_fit: np.ndarray, variant: str, c: int, lr: float, wd: float,
           seed: int, max_epochs: int = RT.MAX_EPOCHS, patience: int = RT.PATIENCE, batch: int = RT.BATCH):
    """Train one U; mirrors comp.rq3_train.fit_lstm step by step (same guards, seed, optimiser, batching, early
    stopping). Returns (model with the best-validation weights, info dict)."""
    assert variant in VARIANTS
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isfinite(y_fit[sp.train]).all() and np.isfinite(y_fit[sp.val]).all()
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    t0 = time.time()
    si = RT.seed_int(seed, sp.fold, c)
    torch.manual_seed(si)
    model = new_model(d.n_tasks).to(dd.device)
    model.set_stats(ou_stats(dd, sp.train, c, variant))
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    g = torch.Generator().manual_seed(si)
    y = torch.as_tensor(np.nan_to_num(y_fit, nan=-1.0), dtype=torch.float32, device=dd.device)  # test rows unused
    tr = torch.as_tensor(sp.train)
    best, best_state, best_ep, best_parts, wait, hist = np.inf, None, -1, None, 0, []
    for ep in range(max_epochs):
        model.train()
        perm = tr[torch.randperm(len(tr), generator=g)].to(dd.device)
        tl, tn = 0.0, 0.0
        for b in range(0, len(perm), batch):
            ii = perm[b:b + batch]
            x, fv, sh, m = inputs(dd, ii, c)
            st, fr = forward_ou(model, x, fv, sh)
            ws, wf = loss_weights(variant, dd.L[ii], c)
            s_, n_ = loss_sums(st, fr, y[ii], ws, wf)
            loss = s_ / n_
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tl += float(s_.detach())
            tn += float(n_)
        ev = eval_loss(model, dd, sp.val, y, c, variant)
        vl = ev["loss"]
        hist.append((tl / tn, vl))
        if not np.isfinite(vl):
            raise FloatingPointError(f"validation loss {vl} at epoch {ep}")
        if vl < best:
            best, best_ep, wait, best_parts = vl, ep, 0, ev
            best_state = copy.deepcopy(model.state_dict())
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    model.eval()
    info = dict(val_loss=float(best), best_epoch=int(best_ep), epochs_run=len(hist), train_time_s=time.time() - t0,
                history=[[float(a), float(b)] for a, b in hist], n_params=n_params(model), seed_int=si,
                val_parts={k: float(v) for k, v in best_parts.items()})
    return model, info


@torch.no_grad()
def score_ou(model, dd: RT.DevData, idx: np.ndarray, c: int, mode="own", chunk: int = 512):
    """Per-call sigmoid scores (stale, fresh), each (len(idx), c) float32, NaN beyond L. mode: see fresh_input."""
    model.eval()
    outs, outf = [], []
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, fv, sh, m = inputs(dd, ii, c, mode)
        st, fr = forward_ou(model, x, fv, sh)
        nan = torch.full_like(st, float("nan"))
        outs.append(torch.where(m > 0, torch.sigmoid(st), nan).float().cpu().numpy())
        outf.append(torch.where(m > 0, torch.sigmoid(fr), nan).float().cpu().numpy())
    if not outs:
        return np.zeros((0, c), np.float32), np.zeros((0, c), np.float32)
    return np.concatenate(outs), np.concatenate(outf)


def current_scores(stale: np.ndarray, fresh: np.ndarray, c: int) -> dict:
    """uR, uF (score of call c-1; NaN if the episode has fewer than c calls) and the running-max versions
    rR = max(stale[0..c-1]), rF = max(stale[0..c-2], fresh[c-1]) (NaN if fewer than c calls).
    stale, fresh: (..., >= c) per-call scores with NaN beyond the episode's calls."""
    s = np.asarray(stale, np.float64)[..., :c]
    f = np.asarray(fresh, np.float64)[..., :c]
    uR, uF = s[..., c - 1], f[..., c - 1]
    ok = np.isfinite(uR) & np.isfinite(uF)
    rR = np.where(ok, np.nanmax(np.where(np.isfinite(s), s, -np.inf), axis=-1), np.nan)
    prev = np.where(np.isfinite(s[..., :c - 1]), s[..., :c - 1], -np.inf).max(axis=-1) if c > 1 else -np.inf
    rF = np.where(ok, np.maximum(prev, uF), np.nan)
    return dict(uR=uR, uF=uF, rR=rR, rF=rF)


# ----------------------------------------------------------------------------------------------------------------
# result files: <COMP_WORK>/ou/runs/<run>/models/<id>.npz (meta json, stale (N, c), fresh (N, c), part (N,), keys_sha)
#               and <id>.pt (state dict, dims, n_tasks, meta)
def model_id(variant: str, c: int, fold: int, seed: int, cfg: str) -> str:
    return f"ou-{variant}-c{c}-f{fold}-s{seed}-{cfg}"


def default_root():
    return RD.work_dir() / "ou"


def select_config(models_dir, variant: str, c: int, fold: int, seed: int) -> tuple:
    """(chosen cfg, its meta, {cfg: val_loss}): lowest validation loss of the four grid configurations (validation
    scenes only; ties broken by the configuration name, as comp.rq3_train.select_config)."""
    from pathlib import Path
    losses, metas = {}, {}
    for g in RT.grid_configs():
        p = Path(models_dir) / f"{model_id(variant, c, fold, seed, g['cfg'])}.npz"
        if not p.exists():
            raise FileNotFoundError(p)
        m = RT.read_meta(p)
        losses[g["cfg"]], metas[g["cfg"]] = m["val_loss"], m
    best = min(losses, key=lambda k: (losses[k], k))
    return best, metas[best], losses


def load_model(path, device: str):
    ck = torch.load(path, map_location=device, weights_only=False)
    m = MonitorLSTM(ck["dims"], ck["n_tasks"]).to(device)
    m.load_state_dict(ck["state_dict"])
    m.eval()
    assert n_params(m) == N_PARAMS
    return m, ck.get("meta", {})


# ----------------------------------------------------------------------------------------------------------------
# fit-label schemes of the shuffled-label diagnosis (work item X2c; NOT pre-specified, diagnosis after the result)
#   true            the real outcomes of the training and validation episodes (run main)
#   shuffle_task    the pre-specified control (B7): permuted within task, comp.rq3_data.fit_labels(shuffle=True),
#                   default_rng([NEG_SEED, fold, seed]); runs negctl, negctl_extra
#   bernoulli_task  truth-free: label ~ Bernoulli(p_task) independently per fit episode, p_task = failure rate of the
#                   task among the fit episodes of the fold, default_rng([BERN_SEED, fold, seed]). The function that
#                   draws the labels receives only p_task, the task ids and the indices, never an outcome
#   shuffle_global  permuted across ALL fit episodes of the fold regardless of task, default_rng([GLOBAL_SEED, fold,
#                   seed]) (task failure rates equal in expectation)
# Test episodes are NaN in every scheme (the fitting code cannot see them).
LABEL_MODES = ("true", "shuffle_task", "bernoulli_task", "shuffle_global")
BERN_SEED = 20261218
GLOBAL_SEED = 20261219


def task_fail_rates(fail: np.ndarray, task_id: np.ndarray, fit_idx: np.ndarray, n_tasks: int) -> np.ndarray:
    """Failure rate of every task among the fit (training + validation) episodes; the only use of true outcomes in
    the bernoulli_task scheme."""
    fit_idx = np.asarray(fit_idx)
    return np.array([float(np.mean(fail[fit_idx[task_id[fit_idx] == t]])) for t in range(n_tasks)])


def draw_bernoulli_labels(p_task: np.ndarray, task_id: np.ndarray, fit_idx: np.ndarray, n: int, fold: int,
                          seed: int) -> np.ndarray:
    """Truth-free labels: (n,) float, NaN everywhere except the fit episodes, which get independent Bernoulli(p_task)
    draws in ascending index order from default_rng([BERN_SEED, fold, seed]). Receives no outcome of any episode."""
    fit = np.sort(np.asarray(fit_idx))
    rng = np.random.default_rng([BERN_SEED, fold, seed])
    y = np.full(n, np.nan)
    y[fit] = (rng.random(len(fit)) < np.asarray(p_task, float)[task_id[fit]]).astype(np.float64)
    return y


def global_shuffle_labels(fail: np.ndarray, fit_idx: np.ndarray, test_idx: np.ndarray, fold: int,
                          seed: int) -> np.ndarray:
    """Labels of the fit episodes permuted across all of them regardless of task; test episodes NaN."""
    y = np.asarray(fail, np.float64).copy()
    y[np.asarray(test_idx)] = np.nan
    fit = np.sort(np.asarray(fit_idx))
    rng = np.random.default_rng([GLOBAL_SEED, fold, seed])
    y[fit] = y[rng.permutation(fit)]
    return y


def make_fit_labels(d: RD.Data, sp: RD.Split, mode: str, seed: int) -> tuple:
    """(labels (N,) with NaN on the test episodes, info dict for the model meta)."""
    assert mode in LABEL_MODES, mode
    fit = np.sort(np.concatenate([sp.train, sp.val]))
    info = dict(label_mode=mode)
    if mode in ("true", "shuffle_task"):
        y = RD.fit_labels(d, sp, shuffle=mode == "shuffle_task", seed=seed)
        info["label_rng"] = f"default_rng([{RD.NEG_SEED}, {sp.fold}, {seed}])" if mode == "shuffle_task" else None
    elif mode == "bernoulli_task":
        p = task_fail_rates(d.fail.astype(np.float64), d.task_id, fit, d.n_tasks)
        y = draw_bernoulli_labels(p, d.task_id, fit, d.N, sp.fold, seed)
        info.update(label_rng=f"default_rng([{BERN_SEED}, {sp.fold}, {seed}])", p_task=p.tolist())
    else:
        y = global_shuffle_labels(d.fail, fit, sp.test, sp.fold, seed)
        info["label_rng"] = f"default_rng([{GLOBAL_SEED}, {sp.fold}, {seed}])"
    assert np.isnan(y[sp.test]).all() and np.isfinite(y[fit]).all()
    info["fit_task_rate"] = task_fail_rates(y, d.task_id, fit, d.n_tasks).tolist()
    info["fit_true_task_rate"] = task_fail_rates(d.fail.astype(np.float64), d.task_id, fit, d.n_tasks).tolist()
    return y, info
