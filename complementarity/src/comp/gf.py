"""Gated fusion supplement (EXPLORATORY, started after the V4 freeze): model, training function and file helpers.
Specification: docs/plan/PLAN_GATED_FUSION.md (sections 3, 4 and 6).

This module only ADDS code; comp.rq3_data, comp.rq3_models, comp.rq3_train and comp.v4_train are imported and never
modified. Nothing in this module computes a test metric: fit_gf sees NaN labels on every test episode, and the only
statistics computed after training (gate_stats) use the validation episodes.

Groups (all three trained from scratch with the four input slots of M7: A 350, P 8, V0 3072, Vt 3072):
  GF4  slots filled as M4 (A, P only); both image inputs are zero vectors after projection, no image is read, no image
       statistic is used and the gates are not computed. The image projections and the gates stay in the parameter
       list but receive no gradient (Adam skips them; checked by unused_unchanged).
  GF6  slots filled as M6 (V0 = image of call 0, Vt = image of call 0 again; both slots standardised with the
       statistics of the call-0 image).
  GF7  slots filled as M7 (V0 = image of call 0, Vt = image of the current call).

GatedMonitorLSTM.embed (plan section 3):
  z_s = dropout(Linear_s((x_s - mu_s) / sd_s))  for s in (A, P, V0, Vt), the slot order of MonitorLSTM
  u   = cat(zA, zP)                             (after dropout)
  g0  = sigmoid(gate0(u)), gt = sigmoid(gatet(u))      gate0, gatet = Linear(128, 64)
  x   = cat(zA, zP, g0 * zV0, gt * zVt, task one-hot 10, call index / 50)      (267 values)
forward(), the LSTM state passing and the output layer are inherited from MonitorLSTM. The gates are created AFTER
every module of MonitorLSTM with nn.Linear's default initialisation, so under the same torch seed the shared
parameters start equal to those of MonitorLSTM (test 6b).

fit_gf() runs the operations of comp.rq3_train.fit_lstm in the same order; only the model construction and the slot
mapping differ. With model_cls = MonitorLSTM and group M7 it reproduces fit_lstm bit for bit (test 6a).

Run files (shared with the evaluation side; $COMP_WORK/gated_fusion/<run>/):
  run.json        {"run", "smoke", "settings", "config_sha"}; config_sha = config_sha(settings)
  fits/<id>.npz   meta (0-d str, JSON), percall (3000, 25) float32, part (3000,) int8, keys_sha (0-d str)
  fits/<id>.pt    torch.save({"state_dict", "dims", "group", "meta"})
  id = gf-<labels>-<group>-c25-f<fold>-s<seed>-<cfg>
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from comp import rq3_data as RD
from comp import rq3_train as RT
from comp import v4_train as V4
from comp.rq3_models import DROPOUT, HIDDEN, PROJ, MonitorLSTM, n_params

GF_GROUPS = ("GF4", "GF6", "GF7")
SLOT_GROUP = {"GF4": "M4", "GF6": "M6", "GF7": "M7"}     # the rq3_data.GROUPS entry that fills the input slots
ARCH_GROUP = "M7"                                         # the slots (and dims) every gated model is built with
C = 25
LABEL_SCHEMES = V4.LABEL_SCHEMES                          # ("true", "perm", "bern")
FEATS = "dinov3_vitb16"
SLOT_ORDER = ("A", "P", "V0", "Vt")
GATE_PARAM_INCREMENT = 2 * (2 * PROJ * PROJ + PROJ)       # 16,512
META_KEYS = ("run", "id", "labels", "group", "c", "fold", "seed", "cfg", "lr", "wd", "val_loss", "best_epoch",
             "epochs_run", "max_epochs", "train_time_s", "history", "n_params", "seed_int", "y_fit_sha", "init_sha1",
             "state_sha1", "gate_changed", "unused_unchanged", "gate_stats", "gpu_name", "device", "torch_version",
             "commit", "code_sha", "config_sha", "keys_sha", "n_train", "n_val", "n_test", "status", "finished_at")


# ----------------------------------------------------------------------------------------------------------------
# ids, hashes, atomic writes
def fit_id(labels: str, group: str, fold: int, seed: int, cfg: str, c: int = C) -> str:
    return f"gf-{labels}-{group}-c{c}-f{fold}-s{seed}-{cfg}"


def config_sha(settings: dict) -> str:
    return hashlib.sha1(json.dumps(settings, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def sha256_file(path, chunk: int = 1 << 22) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def code_sha() -> str:
    """sha256 of this file (complementarity/src/comp/gf.py), recorded in every fit."""
    return sha256_file(Path(__file__).resolve())


def _tmp(path: Path, suffix: str) -> Path:
    return path.with_name(f".{path.name}.{os.getpid()}.tmp{suffix}")


def write_json_atomic(path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _tmp(path, "")
    tmp.write_text(json.dumps(obj, indent=1, default=str))
    os.replace(tmp, path)


def write_text_atomic(path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _tmp(path, "")
    tmp.write_text(text)
    os.replace(tmp, path)


def save_npz_atomic(path, **arrs) -> None:
    path = Path(path)
    tmp = _tmp(path, ".npz")            # np.savez keeps a name that ends in .npz
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def torch_save_atomic(path, obj) -> None:
    path = Path(path)
    tmp = _tmp(path, ".pt")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def state_sha1(model) -> str:
    return V4.state_sha1(model)


def y_fit_sha(y_fit: np.ndarray) -> str:
    return V4.y_fit_sha(y_fit)


def fit_labels(d: RD.Data, sp: RD.Split, scheme: str, seed: int) -> np.ndarray:
    """Labels of one (scheme, fold, training seed): comp.v4_train.fit_labels_v4 (test rows NaN). There is no group
    argument: the three groups of a (scheme, fold, seed) get the same labels."""
    assert scheme in LABEL_SCHEMES, scheme
    return V4.fit_labels_v4(d, sp, scheme, seed)


# ----------------------------------------------------------------------------------------------------------------
# model
class GatedMonitorLSTM(MonitorLSTM):
    """MonitorLSTM with sigmoid gates on the two image projections, driven by the action and proprioception
    projections (plan section 3). Only embed() is overridden."""

    def __init__(self, dims: dict, n_tasks: int = 10, vision: bool = True, proj: int = PROJ, hidden: int = HIDDEN,
                 dropout: float = DROPOUT):
        if tuple(dims) != SLOT_ORDER or dict(dims) != RD.slot_dims(ARCH_GROUP):
            raise ValueError(f"GatedMonitorLSTM is always built with the slots of {ARCH_GROUP}: "
                             f"{RD.slot_dims(ARCH_GROUP)}, got {dict(dims)}")
        super().__init__(dims, n_tasks, proj, hidden, dropout)
        # created after every module of MonitorLSTM, default nn.Linear initialisation
        self.gate0 = nn.Linear(2 * proj, proj)
        self.gatet = nn.Linear(2 * proj, proj)
        self.vision = bool(vision)
        self.exact_gates = False        # TEST ONLY: both gates replaced by exact ones (sigmoid bypassed)

    def _z(self, x: dict, s: str) -> torch.Tensor:
        return self.drop(self.proj[s]((x[s].float() - getattr(self, f"mu_{s}")) / getattr(self, f"sd_{s}")))

    def _gates(self, zA: torch.Tensor, zP: torch.Tensor) -> tuple:
        if self.exact_gates:
            one = torch.ones(zA.shape[:-1] + (self.gate0.out_features,), dtype=zA.dtype, device=zA.device)
            return one, one
        u = torch.cat([zA, zP], dim=-1)
        return torch.sigmoid(self.gate0(u)), torch.sigmoid(self.gatet(u))

    def embed(self, x: dict, shared: torch.Tensor) -> torch.Tensor:
        zA = self._z(x, "A")
        zP = self._z(x, "P")
        if not self.vision:
            # GF4: no image is read, no image statistic is used, the gates are not computed
            v0 = torch.zeros_like(zA)
            vt = torch.zeros_like(zA)
        else:
            zV0 = self._z(x, "V0")
            zVt = self._z(x, "Vt")
            g0, gt = self._gates(zA, zP)
            v0 = g0 * zV0
            vt = gt * zVt
        return torch.cat([zA, zP, v0, vt, shared], dim=-1)

    @torch.no_grad()
    def gate_values(self, x: dict, shared: torch.Tensor) -> tuple:
        """(g0, gt), each (B, c, 64), for the given inputs in the current mode (call model.eval() first for the
        values the model uses at scoring time)."""
        if not self.vision:
            raise ValueError("GF4 has no gates in its computation")
        return self._gates(self._z(x, "A"), self._z(x, "P"))


IMAGE_PARAMS = ("proj.V0.weight", "proj.V0.bias", "proj.Vt.weight", "proj.Vt.bias")
GATE_PARAMS = {"gate0": ("gate0.weight", "gate0.bias"), "gatet": ("gatet.weight", "gatet.bias")}


def slot_group_of(group: str) -> str:
    return SLOT_GROUP[group] if group in GF_GROUPS else group


def arch_dims(group: str) -> dict:
    return RD.slot_dims(ARCH_GROUP) if group in GF_GROUPS else RD.slot_dims(group)


def make_model(group: str, n_tasks: int, model_cls=None):
    """Model of a group (no .to(), no statistics). GF groups: GatedMonitorLSTM with the M7 slots (vision False for
    GF4). An RQ3 group (M1..M7): MonitorLSTM with that group's slots. model_cls replaces the class (test 6a)."""
    dims = arch_dims(group)
    if group in GF_GROUPS:
        cls = model_cls or GatedMonitorLSTM
        if cls is GatedMonitorLSTM or issubclass(cls, GatedMonitorLSTM):
            return cls(dims, n_tasks, vision=(group != "GF4"))
        return cls(dims, n_tasks)
    cls = model_cls or MonitorLSTM
    return cls(dims, n_tasks)


@torch.no_grad()
def gate_stats(model, dd: RT.DevData, slot_group: str, idx: np.ndarray, c: int, chunk: int = 512) -> dict:
    """{"g0": {"mean", "min", "max"}, "gt": {...}} over every valid call (t < min(L, c)) of the episodes idx and all 64
    gate units, eval mode. Called with the VALIDATION episodes only."""
    model.eval()
    slots = RD.GROUPS[slot_group]
    acc = {k: [0.0, 0, np.inf, -np.inf] for k in ("g0", "gt")}
    for s in range(0, len(idx), chunk):
        ii = torch.as_tensor(idx[s:s + chunk], device=dd.device)
        x, sh, m = dd.inputs(slots, ii, c)
        g0, gt = model.gate_values(x, sh)
        valid = m > 0
        for k, g in (("g0", g0), ("gt", gt)):
            v = g[valid].double()
            a = acc[k]
            a[0] += float(v.sum())
            a[1] += int(v.numel())
            if v.numel():
                a[2] = min(a[2], float(v.min()))
                a[3] = max(a[3], float(v.max()))
    return {k: dict(mean=a[0] / a[1] if a[1] else float("nan"), min=a[2], max=a[3]) for k, a in acc.items()}


def _params_equal(a: dict, b: dict, names) -> bool:
    return all(torch.equal(a[n].cpu(), b[n].cpu()) for n in names)


# ----------------------------------------------------------------------------------------------------------------
def fit_gf(dd: RT.DevData, d: RD.Data, sp: RD.Split, y_fit: np.ndarray, group: str, c: int, lr: float, wd: float,
           seed: int, max_epochs: int = RT.MAX_EPOCHS, patience: int = RT.PATIENCE, batch: int = RT.BATCH,
           model_cls=None):
    """Train one monitor; returns (model with the best-validation weights, info dict).

    The operations of comp.rq3_train.fit_lstm in the same order (guards, seed_int, torch.manual_seed, model
    construction, set_stats(slot_stats(train)), Adam with weight decay, the batch generator, masked BCE per valid call,
    validation BCE per epoch, early stopping, best state restored). Differences: the model is built by make_model()
    and the inputs come from the slot group SLOT_GROUP[group]. The extra records (initial state, sha1) draw no random
    number. Validation-only gate statistics are computed after training."""
    sg = slot_group_of(group)
    slots = RD.GROUPS[sg]
    sp.assert_fit_indices(sp.train, d.cell_id)
    sp.assert_fit_indices(sp.val, d.cell_id)
    assert np.isfinite(y_fit[sp.train]).all() and np.isfinite(y_fit[sp.val]).all()
    assert np.isnan(y_fit[sp.test]).all(), "test labels must be hidden from the fitting code"
    t0 = time.time()
    si = RT.seed_int(seed, sp.fold, c)
    torch.manual_seed(si)
    model = make_model(group, d.n_tasks, model_cls).to(dd.device)
    model.set_stats(RT.slot_stats(dd, slots, sp.train, c))
    init_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    init_sha = state_sha1(model)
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
            s_, n_ = RT._masked_bce(model(x, sh), y[ii], m)
            loss = s_ / n_
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tl += float(s_.detach())
            tn += float(n_)
        vl = RT.eval_loss(model, dd, slots, sp.val, y, c)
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
    train_time = time.time() - t0
    final = model.state_dict()
    gated = isinstance(model, GatedMonitorLSTM)
    gate_changed = unused_unchanged = gstats = None
    if gated and model.vision:
        gate_changed = {k: not _params_equal(init_state, final, names) for k, names in GATE_PARAMS.items()}
        gstats = gate_stats(model, dd, sg, sp.val, c)
    elif gated:
        names = IMAGE_PARAMS + GATE_PARAMS["gate0"] + GATE_PARAMS["gatet"]
        unused_unchanged = _params_equal(init_state, final, names)
    info = dict(val_loss=float(best), best_epoch=int(best_ep), epochs_run=len(hist), train_time_s=train_time,
                history=[[float(a), float(b)] for a, b in hist], n_params=n_params(model), seed_int=si,
                init_sha1=init_sha, state_sha1=state_sha1(model), gate_changed=gate_changed,
                unused_unchanged=unused_unchanged, gate_stats=gstats, model_cls=type(model).__name__,
                slot_group=sg)
    return model, info


def score_all(model, dd: RT.DevData, group: str, n: int, c: int = C) -> np.ndarray:
    """Per-call sigmoid scores (n, c) float32 of every episode (NaN beyond L), via rq3_train.score_lstm with the slot
    group. Stored in the fit file; never evaluated here."""
    return RT.score_lstm(model, dd, slot_group_of(group), np.arange(n), c).astype(np.float32)
