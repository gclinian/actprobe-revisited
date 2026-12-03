"""[exp-V5] SAFE-MLP (SAFE's own IndepModel, loss, regulariser, optimiser and schedule) on the own SmolVLA hidden
states, one (outer fold, lr, lambda_reg, seed) per call. CPU only, 1 thread.

What is SAFE's (imported from third_party/SAFE, untouched; conf from src/safe_patched/conf.py as in
scripts/safeown_safe_train.py): failure_prob.model.indep.IndepModel (projector Linear(D,256)-ReLU-Linear(256,1)-Sigmoid,
cumsum over calls), IndepModelConfig defaults (n_layers 2, hidden 256, batch 512, 1000 epochs, Adam, StepLR gamma 1 =
constant lr, no time weighting, no threshold), BaseModel.get_optimizer / compute_regularization_loss (lambda_reg x sum
of squared weights), failure_prob.model.utils.get_time_weight / aggregate_monitor_loss, RolloutDataset's class weights
[1/freq_fail, 1/freq_success] with freq = (count + 1) / n, seed_everything(seed) then model init, DataLoader(shuffle=True,
batch_size=512) for the batch order (same RNG use as SAFE's loader), the FINAL model after n_epochs (SAFE has no early
stopping / checkpoint selection). SAFE's intermediate evaluations (every 25 epochs) are skipped: they re-create loaders
with shuffle=False and do not touch the torch RNG, so the trained model is unaffected.
What differs (implementation, mathematically identical): the projector is applied to the valid calls only (packed
rows) and scattered into the (B, T_batch) score matrix; SAFE pads to the dataset's max length and masks. --check-equiv
verifies loss and gradients against SAFE's own forward_compute_loss on a padded batch.
Data (as scripts/rep_probes.py / ownaudit_hs_train.py): outer fold = results/own/audit/folds/all40/seen_k; training
episodes = its 'train' part (2,560 campaign-1 episodes, 40 tasks); the 'val' part (640 episodes, 20 % of the
non-test scenes, both twins together) is NOT used in training. Input = row-0 [agent-view, wrist, language] mean-pooled
prefix vectors (2880-d), z-scored with lib.splits.fit_norm over the train part (asserted equal to the reference
SAFE-MLP's stored norm).
Scores saved for: the fold's val part, every E / campaign-1-L10 episode whose scene is in the fold's val or test part
(scratch/v5/cache from rep_probes_sweep_prep.py).
Usage: python -B scripts/rep_probes_sweep_train.py --fold seen_0 --lr 1e-4 --reg 1e-2 --seed 0 --out DIR
       python -B scripts/rep_probes_sweep_train.py --check-equiv --fold seen_0 --lr 1e-3 --reg 1e-2 --seed 0 --out DIR
"""
from __future__ import annotations

import argparse
import dataclasses
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
HERE = Path(__file__).resolve().parent
RUN = HERE.parent
sys.path.insert(0, str(HERE))
SAFE = RUN / "third_party/SAFE"
CACHE = RUN / "scratch/v5/cache"
D_IN = 2880

ap = argparse.ArgumentParser()
ap.add_argument("--fold", required=True)
ap.add_argument("--lr", type=float, required=True)
ap.add_argument("--reg", type=float, required=True)
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--epochs", type=int, default=None, help="timing / smoke only; never for reported results")
ap.add_argument("--check-equiv", action="store_true")
a = ap.parse_args()

# ---------------- stubs (as scripts/safeown_safe_train.py; nothing installed, no network)
wandb = types.ModuleType("wandb")
wandb.log = lambda *x, **k: None
wandb.init = lambda *x, **k: types.SimpleNamespace()
wandb.finish = lambda *x, **k: None
wandb.Image = wandb.Table = lambda *x, **k: None
sys.modules["wandb"] = wandb
hydra = types.ModuleType("hydra")
hydra.main = lambda *x, **k: (lambda f: f)
sys.modules["hydra"] = hydra
sys.modules["hydra.core"] = types.ModuleType("hydra.core")
hcs = types.ModuleType("hydra.core.config_store")


class _CS:
    @staticmethod
    def instance():
        return _CS()

    def store(self, **k):
        pass


hcs.ConfigStore = _CS
sys.modules["hydra.core.config_store"] = hcs
om = types.ModuleType("omegaconf")
om.MISSING = "???"


class OmegaConf:
    @staticmethod
    def to_yaml(cfg):
        return json.dumps(dataclasses.asdict(cfg), indent=1, default=str)

    @staticmethod
    def to_container(cfg, resolve=True):
        return dataclasses.asdict(cfg)


om.OmegaConf = OmegaConf
om.listconfig = types.SimpleNamespace(ListConfig=list)
sys.modules["omegaconf"] = om
sys.modules["imageio"] = types.ModuleType("imageio")
sys.path.insert(0, str(SAFE))
import failure_prob  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


conf = _load("failure_prob.conf", RUN / "src/safe_patched/conf.py")
failure_prob.conf = conf

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
# [exp-V5, added 17:30 after 45 of 60 sweep runs] flush float32 denormals: strongly regularised configs drift into
# denormal weights/activations and ran 5-10x slower on CPU (as noted by scripts/safeown_safe_train.py SAFE_FTZ=1).
# Only values < 1.2e-38 are affected. Recorded per run in result.json (flush_denormal).
FTZ = os.environ.get("V5_NO_FTZ") != "1"
if FTZ:
    torch.set_flush_denormal(True)
from failure_prob.model.indep import IndepModel  # noqa: E402
from failure_prob.model.utils import get_time_weight, aggregate_monitor_loss  # noqa: E402
from failure_prob.utils.random import seed_everything  # noqa: E402

import ownaudit_common as O  # noqa: E402
import hs_common as H  # noqa: E402

H.setup_paths("pi05_robocasa")   # ActProbe repo lib.splits (fit_norm, as the reference SAFE-MLP)
torch.set_num_threads(1)
from lib import splits as S  # noqa: E402


def cfg_for(lr, reg):
    MD = conf.IndepModelConfig(lr=lr, lambda_reg=reg)
    DS = conf.PizeroFastDatasetConfig(data_path="unused", feat_name="own_prefix_meanpool", token_idx_rel="mean",
                                     load_to_cuda=False)
    TR = conf.TrainConfig(seed=a.seed, wandb_group_name="local", exp_suffix="indep")
    return conf.Config(dataset=DS, model=MD, train=TR)


class Packed:
    """episodes -> packed rows (float32 tensor), lengths, labels (SAFE convention: success 1)."""

    def __init__(self, xs, labels_fail):
        self.L = torch.tensor([len(x) for x in xs], dtype=torch.long)
        self.off = torch.cat([torch.zeros(1, dtype=torch.long), torch.cumsum(self.L, 0)])
        self.X = torch.from_numpy(np.ascontiguousarray(np.concatenate(xs).astype(np.float32)))
        self.succ = torch.tensor([1 - int(f) for f in labels_fail], dtype=torch.long)
        self.rows = [torch.arange(int(self.off[i]), int(self.off[i + 1])) for i in range(len(xs))]

    def batch(self, idx):
        idx = [int(i) for i in idx]
        L = self.L[idx]
        T = int(L.max())
        rows = torch.cat([self.rows[i] for i in idx])
        bpos = torch.repeat_interleave(torch.arange(len(idx)), L)
        tpos = torch.cat([torch.arange(int(l)) for l in L])
        vm = (torch.arange(T)[None, :] < L[:, None]).float()
        return rows, bpos, tpos, vm, self.succ[idx], T


def packed_scores(model, P, rows, bpos, tpos, B, T):
    g = model.projector(P.X.index_select(0, rows)).squeeze(-1)      # (n_rows,)
    out = torch.zeros(B, T, dtype=g.dtype)
    out = out.index_put((bpos, tpos), g)
    return torch.cumsum(out, dim=1), g                                # IndepModel: cumsum over time


def loss_packed(model, cfg, P, idx, weights):
    """= IndepModel.forward_compute_loss (+ the caller adds compute_regularization_loss), on packed rows."""
    rows, bpos, tpos, vm, labels, T = P.batch(idx)
    scores, _ = packed_scores(model, P, rows, bpos, tpos, len(idx), T)
    assert not cfg.model.use_threshold
    time_weights = get_time_weight(cfg.model.use_time_weighting, vm).to(scores)
    seq_loss_success = torch.relu(scores - 0)
    seq_loss_fail = time_weights * (-scores)
    losses = (labels == 1).float()[:, None] * seq_loss_success + (labels == 0).float()[:, None] * seq_loss_fail
    monitor_loss, _, _ = aggregate_monitor_loss(losses, vm, labels, weights)
    return monitor_loss


def main():
    t0 = time.time()
    a.out.mkdir(parents=True, exist_ok=True)
    meta = O.read_meta("all40")
    index_all = O.episodes()
    index = {i: index_all[i] for i in meta["episodes"]}
    part, fx = O.build_partition("all40", a.fold, index)
    parts = O.hidden_states()
    for e in part["train"] + part["val"]:
        e["raw_hs"] = O.hs_of(e, parts)
    nm, ns = S.fit_norm(part["train"], key="raw_hs")
    ref = torch.load(O.AUD / "runs/all40" / a.fold / "safe_mlp/seed0/model.pt", map_location="cpu", weights_only=False)
    assert np.array_equal(ref["norm_mean"], nm) and np.array_equal(ref["norm_std"], ns), "norm differs from reference"
    S.apply_norm(part["train"], nm, ns, "raw_hs", "normed_hs")
    tr = part["train"]
    P = Packed([e["normed_hs"] for e in tr], [e["label"] for e in tr])
    for e in tr:
        del e["raw_hs"], e["normed_hs"]
    cfg = cfg_for(a.lr, a.reg)
    n = len(tr)
    freq_0 = (sum(int(s) == 0 for s in P.succ.tolist()) + 1) / n     # RolloutDataset.weights (episode_success == 0)
    freq_1 = (sum(int(s) == 1 for s in P.succ.tolist()) + 1) / n
    weights = [1. / freq_0 * cfg.model.lambda_fail, 1. / freq_1 * cfg.model.lambda_success]

    seed_everything(a.seed)
    model = IndepModel(cfg, D_IN)
    model.to("cpu")
    optimizer, lr_scheduler = model.get_optimizer()

    if a.check_equiv:
        idx = list(range(64))
        rows, bpos, tpos, vm, labels, T = P.batch(idx)
        Tp = 50
        feats = torch.zeros(64, Tp, D_IN)
        vmp = torch.zeros(64, Tp)
        for j, i in enumerate(idx):
            L = int(P.L[i])
            feats[j, :L] = P.X[P.rows[i]]
            vmp[j, :L] = 1
        batch = dict(features=feats, valid_masks=vmp, success_labels=P.succ[idx])
        l1, _ = model.forward_compute_loss(batch, weights)
        r1, _ = model.compute_regularization_loss(cfg.model.lambda_reg)
        model.zero_grad()
        (l1 + r1).backward()
        g1 = [p.grad.clone() for p in model.parameters()]
        l2 = loss_packed(model, cfg, P, idx, weights)
        r2, _ = model.compute_regularization_loss(cfg.model.lambda_reg)
        model.zero_grad()
        (l2 + r2).backward()
        g2 = [p.grad.clone() for p in model.parameters()]
        rel = [float((x - y).abs().max() / (x.abs().max() + 1e-30)) for x, y in zip(g1, g2)]
        res = dict(loss_safe=float(l1), loss_packed=float(l2), reg=float(r1), grad_max_rel_diff=rel,
                   safe_pad_T=Tp, batch_T=T)
        print(json.dumps(res), flush=True)
        (a.out / "check_equiv.json").write_text(json.dumps(res, indent=1) + "\n")
        assert abs(float(l1) - float(l2)) <= 1e-5 * max(1.0, abs(float(l1))) and max(rel) < 1e-4
        return

    loader = DataLoader(list(range(n)), batch_size=cfg.model.batch_size, shuffle=True, num_workers=0)
    n_epochs = a.epochs or cfg.model.n_epochs
    hist = []
    t1 = time.time()
    for epoch in range(n_epochs):
        model.train()
        tot = []
        for idx in loader:
            loss = loss_packed(model, cfg, P, idx, weights)
            reg, _ = model.compute_regularization_loss(cfg.model.lambda_reg)
            total = loss + reg
            optimizer.zero_grad()
            total.backward()
            optimizer.step()
            tot.append(total.item())
        if lr_scheduler is not None:
            lr_scheduler.step()
        if epoch % 50 == 0 or epoch == n_epochs - 1:
            hist.append(dict(epoch=epoch + 1, avg_loss=sum(tot) / len(tot), s=round(time.time() - t1, 1)))
            print(json.dumps(hist[-1]), flush=True)
    train_s = time.time() - t1
    model.eval()
    del P
    # ---------------- scoring
    eps_meta = json.loads((CACHE / "episodes.json").read_text())
    z = np.load(CACHE / "hs_E.npz")
    off = z["off"]
    hsE = z["hs"]
    sets = {}
    for j, r in enumerate(eps_meta):
        if a.fold in r["val_folds"] or r["test_fold"] == a.fold:
            sets[r["key"]] = hsE[off[j]:off[j + 1]].astype(np.float32)
    nE = len(sets)
    for e in part["val"]:
        x = e["raw_hs"]
        if e["audit_id"] in sets:
            assert np.array_equal(sets[e["audit_id"]], x)
        sets[e["audit_id"]] = x
    keys = sorted(sets)
    out_s, out_g = [], []
    with torch.no_grad():
        for k in keys:
            x = torch.from_numpy(((sets[k] - nm) / ns).astype(np.float32))
            g = model.projector(x).squeeze(-1)
            out_g.append(g.numpy().astype(np.float64))
            out_s.append(torch.cumsum(g, 0).numpy().astype(np.float64))
    offs = np.concatenate([[0], np.cumsum([len(x) for x in out_s])]).astype(np.int64)
    np.savez_compressed(a.out / "scores.tmp.npz", keys=np.array(keys, dtype=str), off=offs,
                        score=np.concatenate(out_s), g=np.concatenate(out_g))
    torch.save(dict(model_state_dict=model.state_dict()), a.out / "model.pt")
    res = dict(fold=a.fold, lr=a.lr, lambda_reg=a.reg, seed=a.seed, epochs=n_epochs, epochs_override=a.epochs,
               n_train=n, weights=weights, n_scored=len(keys), n_scored_E_or_c1L10=nE, n_val_part=len(part["val"]),
               train_seconds=train_s, total_seconds=time.time() - t0, history=hist,
               cfg_model=dataclasses.asdict(cfg.model), flush_denormal=FTZ, torch=torch.__version__, threads=torch.get_num_threads(),
               norm="lib.splits.fit_norm(train part) == reference SAFE-MLP stored norm (asserted)")
    os.replace(a.out / "scores.tmp.npz", a.out / "scores.npz")
    (a.out / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"done {a.fold} lr={a.lr} reg={a.reg} seed={a.seed} train {train_s:.0f}s total {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
