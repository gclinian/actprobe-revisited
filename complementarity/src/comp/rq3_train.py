"""RQ3 training and scoring (pre-registration 5.3).

LSTM: Adam (weight decay = L2 term of torch.optim.Adam), batch 64, at most 100 epochs, early stopping on the
validation loss with patience 10 (the weights of the best epoch are kept). Loss: binary cross-entropy per call with the
final outcome of the episode as the label (1 = failure), on calls with index < min(c, calls of the episode); the
loss of a batch is the mean over its valid calls, the validation loss the mean over all valid validation calls.

Leak guards: the fitting code receives the labels with NaN on every test episode (rq3_data.fit_labels), standardisation
statistics come from the training episodes only, and every index set used for fitting or selection is checked against
the test cells (Split.assert_fit_indices).

Episode score at cutoff c: running maximum of the per-call score over calls 0..min(c, L)-1 (LSTM). The logistic
regression gives one score per episode from the summary of calls 0..c-1 (no running maximum: it has no per-call output).
"""
from __future__ import annotations

import copy
import time

import numpy as np
import torch
import torch.nn.functional as F

from comp import rq3_data as RD
from comp.rq3_models import MonitorLSTM, SummaryLR, n_params

LR_GRID = (1e-3, 3e-4)
WD_GRID = (1e-4, 1e-2)
BATCH = 64
MAX_EPOCHS = 100
PATIENCE = 10


def grid_configs() -> list:
    return [dict(lr=lr, wd=wd, cfg=f"lr{lr:g}_wd{wd:g}") for lr in LR_GRID for wd in WD_GRID]


def seed_int(seed: int, fold: int, c: int) -> int:
    """Torch seed of one training run; the same for every group and grid configuration."""
    return 1_000_003 * (seed + 1) + 1009 * fold + c


def setup_torch(threads: int = 1) -> None:
    torch.set_num_threads(threads)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


class DevData:
    """The dataset as tensors on one device. Image features stay float16 and are converted per batch."""

    def __init__(self, d: RD.Data, device: str, vision: bool):
        self.device = device
        self.n_tasks = d.n_tasks
        self.A = torch.as_tensor(np.asarray(d.A)).to(device)
        self.P = torch.as_tensor(np.asarray(d.P, np.float32)).to(device)
        self.V = None
        if vision:
            if d.V is None:
                raise ValueError("image groups need the image features (--feats)")
            self.V = torch.as_tensor(np.ascontiguousarray(d.V)).to(device)
        self.task = torch.as_tensor(d.task_id).to(device)
        self.L = torch.as_tensor(d.L).to(device)
        self.T = d.A.shape[1]

    def inputs(self, slots, idx: torch.Tensor, c: int, donor: torch.Tensor | None = None):
        x = {}
        for name, src in slots:
            if src == "A":
                x[name] = self.A[idx, :c]
            elif src == "P":
                x[name] = self.P[idx, :c]
            elif src == "V0":
                x[name] = self.V[idx, 0:1].expand(-1, c, -1)
            elif src == "Vt":
                if donor is None:
                    x[name] = self.V[idx, :c]
                else:
                    # visual swap (pre-registration 5.4) replaces V_1:t only: calls 1..c-1 come from the donor,
                    # call 0 always stays the receiver's own frame
                    x[name] = torch.cat([self.V[idx, 0:1], self.V[donor[idx], 1:c]], dim=1)
            else:
                raise KeyError(src)
        B = len(idx)
        oh = F.one_hot(self.task[idx], self.n_tasks).float()[:, None, :].expand(-1, c, -1)
        tt = (torch.arange(c, device=self.device, dtype=torch.float32) / 50.0)[None, :, None].expand(B, -1, -1)
        shared = torch.cat([oh, tt], dim=-1)
        mask = (torch.arange(c, device=self.device)[None, :] < self.L[idx][:, None]).float()
        return x, shared, mask


@torch.no_grad()
def slot_stats(dd: DevData, slots, idx: np.ndarray, c: int, chunk: int = 256) -> dict:
    """Per-dimension mean and sd of every slot over the valid calls (t < min(L, c)) of the episodes idx."""
    acc = {}
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, _, m = dd.inputs(slots, ii, c)
        for name, v in x.items():
            v = v.double() * m[..., None].double()
            s1, s2 = v.sum((0, 1)), (v * v).sum((0, 1))
            n = m.double().sum()
            if name in acc:
                acc[name] = [acc[name][0] + s1, acc[name][1] + s2, acc[name][2] + n]
            else:
                acc[name] = [s1, s2, n]
    out = {}
    for name, (s1, s2, n) in acc.items():
        mu = s1 / n
        var = torch.clamp(s2 / n - mu * mu, min=0.0)
        out[name] = (mu.float().cpu().numpy(), var.sqrt().float().cpu().numpy())
    return out


def _masked_bce(logit, y, mask):
    yy = y[:, None].expand_as(logit)
    return (F.binary_cross_entropy_with_logits(logit, yy, reduction="none") * mask).sum(), mask.sum()


@torch.no_grad()
def eval_loss(model, dd: DevData, slots, idx: np.ndarray, y: torch.Tensor, c: int, chunk: int = 512) -> float:
    model.eval()
    tot, n = 0.0, 0.0
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, sh, m = dd.inputs(slots, ii, c)
        a, b = _masked_bce(model(x, sh), y[ii], m)
        tot += float(a)
        n += float(b)
    return tot / n


def fit_lstm(dd: DevData, d: RD.Data, sp: RD.Split, y_fit: np.ndarray, group: str, c: int, lr: float, wd: float,
             seed: int, max_epochs: int = MAX_EPOCHS, patience: int = PATIENCE, batch: int = BATCH):
    """Train one MonitorLSTM; returns (model with the best-validation weights, info dict)."""
    slots = RD.GROUPS[group]
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isfinite(y_fit[sp.train]).all() and np.isfinite(y_fit[sp.val]).all()
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    t0 = time.time()
    si = seed_int(seed, sp.fold, c)
    torch.manual_seed(si)
    model = MonitorLSTM(RD.slot_dims(group), d.n_tasks).to(dd.device)
    model.set_stats(slot_stats(dd, slots, sp.train, c))
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    g = torch.Generator().manual_seed(si)
    y = torch.as_tensor(np.nan_to_num(y_fit, nan=-1.0), dtype=torch.float32, device=dd.device)  # test rows unused
    tr = torch.as_tensor(sp.train)
    best, best_state, best_ep, wait, hist = np.inf, None, -1, 0, []
    for ep in range(max_epochs):
        model.train()
        perm = tr[torch.randperm(len(tr), generator=g)].to(dd.device)
        tl, tn = 0.0, 0.0
        for b in range(0, len(perm), batch):
            ii = perm[b:b + batch]
            x, sh, m = dd.inputs(slots, ii, c)
            s_, n_ = _masked_bce(model(x, sh), y[ii], m)
            loss = s_ / n_
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tl += float(s_.detach())
            tn += float(n_)
        vl = eval_loss(model, dd, slots, sp.val, y, c)
        hist.append((tl / tn, vl))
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
                history=[[float(a), float(b)] for a, b in hist], n_params=n_params(model), seed_int=si)
    return model, info


@torch.no_grad()
def score_lstm(model, dd: DevData, group: str, idx: np.ndarray, c: int, donor: np.ndarray | None = None,
               chunk: int = 512) -> np.ndarray:
    """Per-call scores (sigmoid) of the episodes idx over calls 0..c-1: (len(idx), c) float32, NaN beyond L."""
    model.eval()
    slots = RD.GROUPS[group]
    dn = None if donor is None else torch.as_tensor(donor, device=dd.device)
    out = []
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, sh, m = dd.inputs(slots, ii, c, dn)
        p = torch.sigmoid(model(x, sh))
        p = torch.where(m > 0, p, torch.full_like(p, float("nan")))
        out.append(p.float().cpu().numpy())
    return np.concatenate(out) if out else np.zeros((0, c), np.float32)


def running_max_at(percall: np.ndarray, c: int) -> np.ndarray:
    """Episode score at cutoff c: max of the per-call scores over calls 0..c-1 (NaN entries = calls that do not
    exist are skipped). percall: (..., >= 1 valid call, T)."""
    x = np.asarray(percall, np.float64)[..., :c]
    if np.isnan(x[..., 0]).any():
        raise ValueError("an episode has no valid first call")
    return np.nanmax(x, axis=-1)


# ----------------------------------------------------------------------------------------------------------------
def fit_lr(d: RD.Data, sp: RD.Split, y_fit: np.ndarray, group: str, c: int):
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    t0 = time.time()
    slots = [n for n, _ in RD.GROUPS[group]]
    ftr = RD.summary_features(d, group, c, sp.train)
    fva = RD.summary_features(d, group, c, sp.val)
    pr = SummaryLR(slots, d.n_tasks).fit(ftr, d.task_id[sp.train], y_fit[sp.train], fva, d.task_id[sp.val],
                                         y_fit[sp.val])
    info = dict(val_loss=pr.best_val_loss, C=pr.C, val_loss_grid={str(k): v for k, v in pr.val_loss.items()},
                train_time_s=time.time() - t0,
                pca_k={s: int(pr.pre[s][2].n_components_) for s in slots})
    return pr, info


def score_lr(pr: SummaryLR, d: RD.Data, group: str, idx: np.ndarray, c: int, donor=None) -> np.ndarray:
    f = RD.summary_features(d, group, c, idx, donor)
    return pr.predict(f, d.task_id[idx])


# ----------------------------------------------------------------------------------------------------------------
# result files of one run directory (<root>/runs/<run>/models/)
#   <id>.npz   meta (json string), percall (N, c) float32 NaN beyond L [lstm] or score (N,) [lr], part (N,) int8
#              (0 train, 1 val, 2 test of this fold), keys_sha = rq3_data.keys_sha of the dataset keys (row order)
#   <id>.pt    LSTM state dict (+ meta); <id>.pkl  fitted SummaryLR
# id = <probe>-<group>-c<c>-f<fold>-s<seed>-<cfg>   (lr: cfg = "lrC", seed = 0; C chosen inside the job)
PROBES = ("lstm", "lr")


def model_id(probe: str, group: str, c: int, fold: int, seed: int, cfg: str) -> str:
    return f"{probe}-{group}-c{c}-f{fold}-s{seed}-{cfg}"


def probe_seeds(probe: str, seeds) -> list:
    """The logistic regression is deterministic (lbfgs, full-SVD PCA): one run, recorded as seed 0."""
    return list(seeds) if probe == "lstm" else [0]


def probe_configs(probe: str) -> list:
    return [g["cfg"] for g in grid_configs()] if probe == "lstm" else ["lrC"]


def read_meta(path) -> dict:
    import json
    with np.load(path, allow_pickle=False) as z:
        return json.loads(str(z["meta"]))


def select_config(models_dir, probe: str, group: str, c: int, fold: int, seed: int) -> tuple:
    """(chosen cfg, its meta, {cfg: val_loss}): the grid configuration with the lowest validation loss.
    Raises FileNotFoundError if a configuration is missing."""
    from pathlib import Path
    losses, metas = {}, {}
    for cfg in probe_configs(probe):
        p = Path(models_dir) / f"{model_id(probe, group, c, fold, seed, cfg)}.npz"
        if not p.exists():
            raise FileNotFoundError(p)
        m = read_meta(p)
        losses[cfg], metas[cfg] = m["val_loss"], m
    best = min(losses, key=lambda k: (losses[k], k))
    return best, metas[best], losses
