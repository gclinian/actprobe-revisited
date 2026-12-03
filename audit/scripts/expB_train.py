"""Exp B3: official ActProbeNet + official train()/predict()/score() (imported, unmodified) on the exp-B pi0.5 data.

One job = (protocol, variant, fold). CPU, 1 thread, deterministic (as the official Table 1 runner).
Input per call: [z(acm_exec), z(tce), k/100] (PAPER_FEAT_IDX order: action_norm, chunk_mse; timestamp last).
z-scoring = official splits.fit_norm on the training split (inside train()); masking is applied AFTER z-scoring by
substituting a masked subclass for _table1_core.CachedDataset (used by loader() in train, val and test alike).
Embedding: Qwen3-Embedding-0.6B of the requested instruction (results/expB/instr_emb.pkl), keyed by instruction
(benchmark name starts with 'pi05_' -> official code keys by ep['instruction']; max 400 epochs, val every 5, patience 50).
Label: 1 = failure (wrong_task or other_fail), 0 = success.

Protocols:
  T1-seen   : 5-fold CV over all episodes, stratified by (task, failure); 15% of each training fold (stratified) = val.
  T1-unseen : GroupKFold(5) by task; per (task, label) 70/30 train/val split of the training tasks (as split_unseen).
  T2-generic: 5-fold CV over nominal+para only (stratified as T1-seen, 15% val); each fold model also scores all cf eps.
"""
import argparse
import json
import os
import pickle
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.dont_write_bytecode = True
RUN = Path(__file__).resolve().parents[1]
AP = RUN / "third_party/actprobe"
sys.path[:0] = [str(AP / "benchmarks/pi0_libero/code"), str(AP / "scripts"), str(AP)]
import _table1_core as core  # noqa: E402
from lib import splits  # noqa: E402
from lib.data import PAPER_FEAT_IDX, METRIC_KEYS  # noqa: E402
from lib.methods import actprobe  # noqa: E402

OUT = RUN / "results/expB"
BENCH = "pi05_libero_expB"
VARIANTS = {  # (zero feature columns after z-scoring, zero embedding)
    "full": ((), False),
    "no_lang": ((), True),
    "feat_only": ((2,), True),
    "lang_time": ((0, 1), False),
    "lang_only": ((0, 1, 2), False),
    "time_only": ((0, 1), True),
}
PROTOCOLS = ["T1-seen", "T1-unseen", "T2-generic"]
NFOLD = 5


def load_episodes():
    info = json.load(open(OUT / "dataset.json"))
    z = np.load(OUT / "dataset.npz")
    off = z["offsets"]
    assert [METRIC_KEYS[i] for i in PAPER_FEAT_IDX] == ["action_norm", "chunk_mse"]
    eps = []
    for i, m in enumerate(info["episodes"]):
        raw = np.stack([z["acm_exec"][off[i]:off[i + 1]], z["tce"][off[i]:off[i + 1]]], 1).astype(np.float32)
        eps.append(dict(key=m["key"], task_id=m["task"], instruction=m["instruction"], kind=m["kind"],
                        outcome=m["label"], label=int(m["label"] != "success"), length=int(m["n_calls"]), raw=raw))
    return eps


def strat_folds(eps, n, seed):
    """Fold id per episode, stratified by failure (exact balance) and task (round-robin within class)."""
    rng = random.Random(seed)
    fold = {}
    for lab in (0, 1):
        tasks = sorted({e["task_id"] for e in eps if e["label"] == lab})
        rng.shuffle(tasks)
        order = []
        for t in tasks:
            g = [e["key"] for e in eps if e["label"] == lab and e["task_id"] == t]
            rng.shuffle(g)
            order += g
        off = rng.randrange(n)
        for i, k in enumerate(order):
            fold[k] = (i + off) % n
    return fold


def strat_holdout(eps, frac, seed):
    """Systematic stratified hold-out (by failure, then task): returns set of held-out keys."""
    rng = random.Random(seed)
    held = set()
    for lab in (0, 1):
        tasks = sorted({e["task_id"] for e in eps if e["label"] == lab})
        rng.shuffle(tasks)
        order = []
        for t in tasks:
            g = [e["key"] for e in eps if e["label"] == lab and e["task_id"] == t]
            rng.shuffle(g)
            order += g
        ph = rng.random()
        for i, k in enumerate(order):
            if int((i + 1) * frac + ph) > int(i * frac + ph):
                held.add(k)
    return held


def make_partition(eps, protocol, fold):
    if protocol in ("T1-seen", "T2-generic"):
        pool = eps if protocol == "T1-seen" else [e for e in eps if e["kind"] in ("nominal", "para")]
        f = strat_folds(pool, NFOLD, seed=0)
        test = [e for e in pool if f[e["key"]] == fold]
        rest = [e for e in pool if f[e["key"]] != fold]
        held = strat_holdout(rest, 0.15, seed=100 + fold)
        tr = [e for e in rest if e["key"] not in held]
        va = [e for e in rest if e["key"] in held]
        extra = [e for e in eps if e["kind"] == "cf"] if protocol == "T2-generic" else []
    elif protocol == "T1-unseen":
        from sklearn.model_selection import GroupKFold
        groups = [e["task_id"] for e in eps]
        tr_idx, te_idx = list(GroupKFold(n_splits=NFOLD).split(np.zeros(len(eps)), groups=groups))[fold]
        test = [eps[i] for i in te_idx]
        seen = sorted({eps[i]["task_id"] for i in tr_idx})
        rng = random.Random(fold)
        tr, va = [], []
        for t in seen:  # as splits.split_unseen: per task per label, 70% train / 30% val
            for lv in (0, 1):
                grp = [e for e in eps if e["task_id"] == t and e["label"] == lv]
                rng.shuffle(grp)
                ntr = int(len(grp) * 0.70)
                tr += grp[:ntr]
                va += grp[ntr:]
        extra = []
        assert not ({e["task_id"] for e in test} & {e["task_id"] for e in tr + va})
    else:
        raise ValueError(protocol)
    keys = [set(e["key"] for e in s) for s in (tr, va, test)]
    assert not (keys[0] & keys[1] or keys[0] & keys[2] or keys[1] & keys[2])
    return tr, va, test, extra


def masked_dataset_class(cols, zero_lang):
    base = core.CachedDataset

    class Masked(base):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            new = []
            for x, lang, length, label, task in self.items:
                x = x.clone()
                for c in cols:
                    x[:, c] = 0.0
                if zero_lang:
                    lang = torch.zeros_like(lang)
                new.append((x, lang, length, label, task))
            self.items = new

    return Masked


@torch.no_grad()
def predict_dev(model, batches, dev):
    """= _table1_core.predict, with inputs moved to `dev` and outputs moved back to CPU."""
    model.eval()
    result = []
    for x, lang, lengths, labels, tasks in batches:
        scores = model(x.to(dev), lang.to(dev), lengths.to(dev)).cpu()
        for i, (length, label, task) in enumerate(zip(lengths.tolist(), labels.tolist(), tasks)):
            result.append(dict(scores=scores[i, :length].numpy().copy(), length=length,
                               label=int(label), task_id=task))
    return result


def train_dev(partition, embeddings, splits, model_module, benchmark, output, epochs=None, dev="cpu"):
    """Line-by-line copy of _table1_core.train (same seeds, optimizer, schedule, loss, validation, early stopping);
    only change: model and batch tensors live on `dev`. With dev='cpu' it must equal core.train bit-for-bit."""
    import copy
    torch.manual_seed(0)
    np.random.seed(0)
    random.seed(0)
    tr, va = partition["train"], partition["val"]
    mean, std = splits.fit_norm(tr, key="raw")
    max_len = max(e["length"] for e in tr + va)
    tr_loader = core.loader(tr, embeddings, mean, std, benchmark, True, max_len)
    va_loader = core.loader(va, embeddings, mean, std, benchmark, False, max_len)
    model = model_module.ActProbeNet().to(dev)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    maximum = 300 if benchmark == "groot_robocasa" else 400
    every = 10 if benchmark == "groot_robocasa" else 5
    if epochs is not None and (epochs < every or epochs > maximum):
        raise ValueError(f"--epochs must be between {every} and {maximum} for {benchmark}")
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=maximum)
    best, best_state, best_epoch, stale = -1., None, 0, 0
    history = []
    start = time.monotonic()
    for epoch in range(1, (epochs or maximum)+1):
        model.train()
        for x, lang, lengths, labels, _ in tr_loader:
            x, lang, lengths, labels = x.to(dev), lang.to(dev), lengths.to(dev), labels.to(dev)
            scores = model(x, lang, lengths)
            mask = torch.arange(scores.shape[1], device=scores.device)[None, :] < lengths[:, None]
            errors = torch.nn.functional.binary_cross_entropy(scores.clamp(1e-7, 1-1e-7),
                labels[:, None].expand_as(scores), reduction="none")
            loss = (errors * mask).sum(1).sum() / lengths.sum()
            if not torch.isfinite(loss):
                raise ValueError("Non-finite training loss")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
            optimizer.step()
        scheduler.step()
        if epoch % every == 0:
            auc = core.score(predict_dev(model, va_loader, dev))[0]/100
            if auc > best + 1e-4:
                best, best_epoch, best_state, stale = auc, epoch, copy.deepcopy(model.state_dict()), 0
            else:
                stale += every
            history.append(dict(epoch=epoch, validation_auc=auc*100, best_epoch=best_epoch))
            core.dump(output/"history.json", dict(history=history, finished=False))
            if benchmark != "groot_robocasa" and stale >= 50:
                break
    if best_state is None:
        raise RuntimeError("Training did not produce a validated checkpoint")
    model.load_state_dict(best_state)
    core.dump(output/"history.json", dict(history=history, finished=True, selected_epoch=best_epoch,
        epochs_run=epoch, elapsed_seconds=time.monotonic()-start))
    return model, mean, std, best_epoch


def count(s):
    return dict(n=len(s), n_fail=sum(e["label"] for e in s),
                n_wrong=sum(e["outcome"] == "wrong_task" for e in s),
                n_other=sum(e["outcome"] == "other_fail" for e in s), n_tasks=len({e["task_id"] for e in s}))


def run_job(eps, emb, protocol, variant, fold, outroot, epochs, impl, dev):
    out = Path(outroot) / f"{protocol}_{variant}" / f"fold{fold}"
    if (out / "summary.json").exists():
        print("skip existing", out, flush=True)
        return
    out.mkdir(parents=True, exist_ok=True)
    tr, va, test, extra = make_partition(eps, protocol, fold)
    cols, zl = VARIANTS[variant]
    core.CachedDataset = ORIG_DATASET
    core.CachedDataset = masked_dataset_class(cols, zl)  # loader() looks this name up at call time
    t0 = time.time()
    if impl == "official":
        assert dev == "cpu"
        model, mean, std, best_epoch = core.train(dict(train=tr, val=va), emb, splits, actprobe, BENCH, out, epochs)
        pred = lambda b: core.predict(model, b)
    else:
        model, mean, std, best_epoch = train_dev(dict(train=tr, val=va), emb, splits, actprobe, BENCH, out, epochs, dev)
        pred = lambda b: predict_dev(model, b, dev)
    hist = json.load(open(out / "history.json"))
    for name, s in (("test", test), ("extra_cf", extra)):
        if not s:
            continue
        preds = pred(core.loader(s, emb, mean, std, BENCH))
        assert [p["length"] for p in preds] == [e["length"] for e in s]
        vals = [p["scores"].astype(np.float32) for p in preds]
        np.savez_compressed(out / f"{name}_scores.npz", keys=np.array([e["key"] for e in s]),
                            offsets=np.concatenate([[0], np.cumsum([len(v) for v in vals])]),
                            scores=np.concatenate(vals))
    val_auc = max(h["validation_auc"] for h in hist["history"])
    summary = dict(protocol=protocol, variant=variant, fold=fold, masked_cols=list(cols), zero_lang=zl,
                   train=count(tr), val=count(va), test=count(test), extra_cf=count(extra) if extra else None,
                   norm_mean=mean.tolist(), norm_std=std.tolist(), selected_epoch=best_epoch,
                   epochs_run=hist["epochs_run"], best_val_auc=val_auc, wall_s=time.time() - t0,
                   test_tasks=sorted({e["task_id"] for e in test}), impl=impl, device=dev, torch=torch.__version__)
    torch.save(dict(model_state_dict={k: v.cpu() for k, v in model.state_dict().items()}, norm_mean=mean.tolist(),
                    norm_std=std.tolist(), selected_epoch=best_epoch), out / "model.pt")
    core.dump(out / "summary.json", summary)
    print(time.strftime("%H:%M:%S"), json.dumps({k: summary[k] for k in ["protocol", "variant", "fold", "selected_epoch",
          "epochs_run", "best_val_auc", "wall_s"]}), flush=True)


ORIG_DATASET = core.CachedDataset


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True, help="comma list protocol:variant:fold, or 'all'")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--epochs", type=int, default=None, help="smoke test only")
    ap.add_argument("--impl", default="copy", choices=["official", "copy"],
                    help="official = _table1_core.train on CPU; copy = identical recipe (train_dev) on --device")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--outroot", default=str(OUT / "train"))
    ap.add_argument("--emb", default=str(OUT / "instr_emb.pkl"), help="instruction embeddings (default: the original)")
    args = ap.parse_args()
    # One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): CUDA only on physical GPU 1 (CUDA_VISIBLE_DEVICES=1,
    # device cuda / cuda:0); a CPU run hides all GPUs. [exp-G0J guard]
    sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
    from gpuguard import assert_gpu1  # noqa: E402
    if args.device == "cpu":
        os.environ["CUDA_VISIBLE_DEVICES"] = ""
    else:
        assert_gpu1(render=False)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if args.jobs == "all":
        jobs = [(p, v, f) for p in PROTOCOLS for v in VARIANTS for f in range(NFOLD)]
    else:
        jobs = [(a, b, int(c)) for a, b, c in (j.split(":") for j in args.jobs.split(","))]
    jobs = jobs[args.worker::args.nworkers]
    eps = load_episodes()
    emb = pickle.load(open(args.emb, "rb"))
    assert all(e["instruction"] in emb for e in eps)
    for p, v, f in jobs:
        run_job(eps, emb, p, v, f, args.outroot, args.epochs, args.impl, args.device)


if __name__ == "__main__":
    main()
