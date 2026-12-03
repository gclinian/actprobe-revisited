"""[exp-an] One training run of the official ActProbe recipe (CPU, 1 thread, deterministic) in a pool worker.

Adapted from E/scripts/ownaudit_train.py (itself from cv_train.py): the official scripts/_table1_core.py is imported,
its source is patched IN MEMORY at exactly one anchor (the hard-coded `torch.manual_seed(0) / np.random.seed(0) /
random.seed(0)` -> model seed S; S = 0 reproduces the file byte for byte) and executed as a fresh module; the
official CachedDataset is subclassed to zero masked inputs AFTER the official z-scoring (input masking variants);
`train`, `loader`, `predict`, `score`, `ActProbeNet` (lib.methods.actprobe) and `lib.splits.fit_norm` are the
official objects. Settings as scripts/reproduce_table1.py worker(): torch.set_num_threads(1),
set_num_interop_threads(1), use_deterministic_algorithms(True), benchmark = "pi0_libero" (400 epochs max,
validation every 5, early stop after 50 stale epochs, embedding key = task_id).
Optional torch.set_flush_denormal(True) (flag `flush_denormal`), recorded in result.json.
"""
from __future__ import annotations

import inspect
import json
import os
import sys
import time
import types

from wm_an import common as C

_STATE = {}


def init_worker(flush_denormal):
    os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    for key in ["ACTPROBE_Q_AUC_MODE", "GROOT_ROOT", "PI0_ROOT", "PI05_ROOT", "OPENVLA_LIBERO_ROOT"]:
        os.environ.pop(key, None)
    os.environ["CUDA_VISIBLE_DEVICES"] = ""          # CPU only
    sys.path[:0] = [str(C.OFFICIAL_CODE), str(C.REPO), str(C.REPO / "scripts")]
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if flush_denormal:
        assert torch.set_flush_denormal(True), "flush-denormal not supported on this CPU"
    _STATE["flush_denormal"] = bool(flush_denormal)


def patched_core(seed):
    """Official _table1_core with the seed line replaced (seed 0 -> identical source)."""
    if seed in _STATE.setdefault("cores", {}):
        return _STATE["cores"][seed]
    import _table1_core as core0
    src = inspect.getsource(core0)
    old = "    torch.manual_seed(0)\n    np.random.seed(0)\n    random.seed(0)\n"
    new = f"    torch.manual_seed({seed})\n    np.random.seed({seed})\n    random.seed({seed})\n"
    assert src.count(old) == 1, "seed anchor not found / not unique"
    src2 = src.replace(old, new)
    if seed == 0:
        assert src2 == src
    core = types.ModuleType("_table1_core")
    core.__file__ = core0.__file__
    exec(compile(src2, core0.__file__ + f"[seed={seed}]", "exec"), core.__dict__)

    import torch

    class MaskedDataset(core0.CachedDataset):
        """Official CachedDataset (z-scoring + t/100), then zero the masked inputs (as E/scripts/ownaudit_train.py)."""
        keep = (True, True, True, True)

        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            ka, kt, kc, kl = self.keep
            if all(self.keep):
                return
            new = []
            for x, lang, length, label, task in self.items:
                x = x.clone()
                if not ka:
                    x[:, 0] = 0.
                if not kt:
                    x[:, 1] = 0.
                if not kc:
                    x[:, 2] = 0.
                if not kl:
                    lang = torch.zeros_like(lang)
                new.append((x, lang, length, label, task))
            self.items = new

    core.CachedDataset = MaskedDataset
    _STATE["cores"][seed] = core
    return core


def _cohort(tag, protocol):
    k = (tag, protocol)
    if k not in _STATE.setdefault("cohorts", {}):
        from wm_an.dataset import embeddings, load_cohort
        seeds = C.protocol_a_seeds(tag) if protocol in ("A", "Afixed") else None
        coh = load_cohort(tag, seeds=seeds)
        _STATE["cohorts"][k] = ({e["audit_id"]: e for e in coh}, embeddings(tag))
    return _STATE["cohorts"][k]


def check_batch(batch, keep):
    import torch
    x, lang, lengths, labels, tasks = batch
    ka, kt, kc, kl = keep
    assert x.shape[-1] == 3 and lang.shape[-1] == 1024
    assert (torch.count_nonzero(x[..., 0]) > 0) == ka
    assert (torch.count_nonzero(x[..., 1]) > 0) == kt
    assert (torch.count_nonzero(x[..., 2]) > 0) == kc
    assert (torch.count_nonzero(lang) > 0) == kl


def run(job):
    """job: dict(tag, protocol, kind, fold, detector, seed, out). Writes test/val scores, model, history, result."""
    import numpy as np
    import torch
    from pathlib import Path
    from lib import splits
    from lib.methods import actprobe
    from lib.data import METRIC_KEYS, PAPER_FEAT_IDX
    from lib_shared import metrics
    assert [METRIC_KEYS[i] for i in PAPER_FEAT_IDX] == ["action_norm", "chunk_mse"]
    d = Path(job["out"])
    if (d / "result.json").exists() and not job.get("overwrite"):
        return json.loads((d / "result.json").read_text())
    d.mkdir(parents=True, exist_ok=True)
    index, emb = _cohort(job["tag"], job["protocol"])
    fx = json.loads((d.parents[1] / "partition.json").read_text())
    part = {g: [index[i] for i in fx[g]] for g in ["train", "val", "test"]}
    core = patched_core(job["seed"])
    keep = C.MASKS[job["detector"]]
    core.CachedDataset.keep = keep
    t0 = time.monotonic()
    model, mean, std, epoch = core.train(part, emb, splits, actprobe, C.OFFICIAL_BENCH, d, None)
    train_s = time.monotonic() - t0
    out = {}
    for g in ["test", "val"]:
        ld = core.loader(part[g], emb, mean, std, C.OFFICIAL_BENCH)
        check_batch(next(iter(ld)), keep)
        pr = core.predict(model, ld)
        for p, e in zip(pr, part[g]):
            assert p["length"] == e["length"] and p["task_id"] == e["task_id"] and p["label"] == int(e["label"])
        out[g] = pr
        np.savez_compressed(d / f"{g}_scores.npz", **{f"episode_{j}": p["scores"] for j, p in enumerate(pr)})
        C.dump(d / f"{g}_episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                              length=int(e["length"])) for e in part[g]])
    auc = core.score(out["test"])[0] if len({p["label"] for p in out["test"]}) == 2 else float("nan")
    if auc == auc:
        assert abs(auc - 100 * metrics.q_auc(out["test"], mode="taskmax", q=.25)) < 1e-10
    if all(keep):   # official reference check of reproduce_table1.py
        ref = actprobe.score_episodes(model, part["test"][:3], emb, mean, std, device="cpu")
        for a_, b_ in zip(out["test"][:3], ref):
            np.testing.assert_allclose(a_["scores"], b_["scores"], rtol=2e-5, atol=2e-6)
    torch.save(dict(model_state_dict=model.state_dict(), norm_mean=mean.tolist(), norm_std=std.tolist(),
                    selected_epoch=epoch, feat_idx=list(actprobe.PAPER_FEAT_IDX)), d / "model.pt")
    hist = json.loads((d / "history.json").read_text())
    res = dict(job={k: v for k, v in job.items() if k != "overwrite"}, keep=list(keep), auc_official_q25=auc,
               selected_epoch=epoch, epochs_run=hist.get("epochs_run"), train_seconds=train_s,
               best_val_auc=max(h["validation_auc"] for h in hist["history"]),
               flush_denormal=_STATE.get("flush_denormal"), torch=str(torch.__version__), pid=os.getpid(),
               counts={g: len(fx[g]) for g in ["train", "val", "test"]}, host=os.uname().nodename)
    C.dump(d / "result.json", res)
    return res
