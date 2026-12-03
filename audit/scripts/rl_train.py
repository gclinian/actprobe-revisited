"""E2: train one run-level evidence model f (never sees the instruction embedding or the step index).

Backbone = the benchmark's official ActProbeNet (class source exec'd with N_FEAT = number of inputs and the final
torch.sigmoid removed, so the module returns the logit f; parameter creation order and init are unchanged).
Inputs: z-scored per-step scalars (official splits.fit_norm on the TRAIN split, (x - mean) / (std + 1e-7) as the
official CachedDataset), the time column is present but zero and the embedding input is a zero vector -- exactly
the input layout of experiment C's `feat_only` variant (cv_train.py masks), so h0/c0 are learned constants.
Recipe = official _table1_core.train(): seeds S at start, AdamW(1e-3, wd 1e-4), cosine T_max = 300 (GR00T) / 400,
batch 64 shuffled, grad clip 1, prob clamp 1e-7, validation every 10 (GR00T) / 5 epochs, best + 1e-4 rule,
early stop after 50 stale epochs (not GR00T); GPU placement exactly as cv_train.py (train/val on --device, final
test/val predictions on CPU).

Objectives (rl_common.EV_MODELS):
  pool : official loss  sum_i sum_t BCE_it / sum_i L_i                         ; selection: official val metric
  bal  : sum_i w'_i * mean_t BCE_it / batch_size, w'_i = n_train * w_i,
         w_i = 1 / (2 n_{g,y} n_tasks_both) (0 for tasks with one outcome in train; asserted sums)
         -> every (task, outcome) cell of the train set carries the same total weight; each episode's weight is
            spread evenly over its steps (episode-mean of the per-step BCE), so episode length cannot re-weight the
            outcomes inside a task.  The n_train factor only rescales the loss to the official magnitude (the
            minibatch loss is an unbiased estimate of n_train * sum_i w_i mean_t BCE_it / n_train).
         selection: validation RUN = within-task, q = 0.25 (cohort T_g), at-risk AUROC on val episodes of the tasks
         that have both outcomes in TRAIN (probe tie snapping as C); if that has < 20 pairs -> official val metric.
  res  : official per-step loss on p = sigmoid(b_g + f), b_g = logit((n_fail+1)/(n+2)) of the TRAIN split (fixed);
         selection: official val metric on sigmoid(b_g + f).
Saved: scores.npz / val_scores.npz = sigmoid(f) (float32 like the official probe), logits.npz / val_logits.npz = f,
episodes.json / val_episodes.json, model.pt, history.json, result.json.

Usage: python -B scripts/rl_train.py --benchmark B --fold seen_0 --model ev_bal2 --seed 0 --device cuda:0
"""
import argparse
import copy
import inspect
import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402
import rl_common as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
ap.add_argument("--fold", required=True)
ap.add_argument("--model", required=True, choices=list(R.EV_MODELS))
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--device", default="cuda:0")
ap.add_argument("--out", type=Path, default=R.RL / "runs")
ap.add_argument("--epochs", type=int, default=None, help="smoke only; never used for reported results")
ap.add_argument("--overwrite", action="store_true")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): CUDA only on physical GPU 1 (CUDA_VISIBLE_DEVICES=1,
# device cuda / cuda:0); a CPU run hides all GPUs. [exp-G0J guard]
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
if a.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
else:
    assert_gpu1(render=False)
B = a.benchmark
C.setup_paths(B)
if a.device != "cpu":
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import numpy as np  # noqa: E402
import torch  # noqa: E402

import _table1_core as core  # noqa: E402  (official; used for dump-free helpers: score())
import cv_lib as CL  # noqa: E402
from lib import splits  # noqa: E402
from lib.methods import actprobe  # noqa: E402

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)

FEATS, OBJ = R.EV_MODELS[a.model]
KEY = "raw" if FEATS == "2" else R.full_key(B)

episodes, embeddings, episode_index, EMB_KEY, setting = C.load_benchmark(B)
partition, fx = C.build_partition(B, a.fold, episode_index)
tr, va, te = partition["train"], partition["val"], partition["test"]
N_IN = tr[0][KEY].shape[1]
assert N_IN == (2 if FEATS == "2" else (6 if B == "openvla_libero" else 10)), N_IN

# ---- logit-output copy of the official class ----
src = inspect.getsource(actprobe.ActProbeNet)
assert src.count("torch.sigmoid(") == 1
ns = dict(vars(actprobe))
ns["N_FEAT"] = N_IN
exec(compile(src.replace("torch.sigmoid(", "("), actprobe.__file__ + "[logit]", "exec"), ns)
Net = ns["ActProbeNet"]

offsets, glob_logit, task_counts = R.task_offsets(tr)


def b_of(e):
    return offsets.get(e["task_id"], glob_logit)


wts, winfo = R.balanced_weights(tr)
for v in list(offsets.values()) + [glob_logit]:
    assert np.isfinite(v)
n_val_no_offset = sum(1 for e in va if e["task_id"] not in offsets)
n_test_no_offset = sum(1 for e in te if e["task_id"] not in offsets)


class DS(torch.utils.data.Dataset):
    """Same tensors as official CachedDataset with feat_only masks (time col 0, lang 0) + weight + offset."""
    def __init__(self, eps, mean, std, max_len, weights=None):
        self.items = []
        for j, ep in enumerate(eps):
            L = ep["length"]
            x = np.hstack([(ep[KEY] - mean) / (std + 1e-7), np.zeros((L, 1), np.float32)]).astype(np.float32)
            x = np.pad(x, ((0, max_len - L), (0, 0)))
            w = 0.0 if weights is None else weights[j]
            self.items.append((torch.from_numpy(x), torch.zeros(1024, dtype=torch.float32), torch.tensor(L),
                               torch.tensor(float(ep["label"])), ep["task_id"], torch.tensor(w, dtype=torch.float32),
                               torch.tensor(b_of(ep), dtype=torch.float32)))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def collate(batch):
    x, lang, lens, labels, tasks, w, off = zip(*batch)
    return (torch.stack(x), torch.stack(lang), torch.stack(lens), torch.stack(labels), list(tasks),
            torch.stack(w), torch.stack(off))


def loader(eps, mean, std, shuffle=False, max_len=None, weights=None):
    return torch.utils.data.DataLoader(DS(eps, mean, std, max_len or max(e["length"] for e in eps), weights),
                                       batch_size=64, shuffle=shuffle, collate_fn=collate, num_workers=0)


@torch.no_grad()
def predict(model, batches):
    """Per-episode (f, sigmoid(f), sigmoid(b_g + f)) as float32 numpy, all computed on the model's device (as the
    official probe computes its sigmoid inside forward); lengths stay on CPU (as official/cv_train)."""
    model.eval()
    out = []
    d = next(model.parameters()).device
    for x, lang, lengths, labels, tasks, w, off in batches:
        f = model(x.to(d), lang.to(d), lengths)
        p = torch.sigmoid(f).cpu()
        po = torch.sigmoid(f + off.to(d)[:, None]).cpu()
        f = f.cpu()
        for i, L in enumerate(lengths.tolist()):
            out.append((f[i, :L].numpy().copy(), p[i, :L].numpy().copy(), po[i, :L].numpy().copy()))
    return out


def official_val(eps, preds, add_offset):
    pr = [dict(scores=(po if add_offset else p), length=e["length"], label=int(e["label"]), task_id=e["task_id"])
          for e, (f, p, po) in zip(eps, preds)]
    return core.score(pr)[0] / 100


# validation RUN (bal): window q=0.25 cohort T_g, at-risk, within-task over tasks of the weight set
VAL_TASKS = set(winfo["tasks_both"])
vrec = [dict(task_id=e["task_id"], length=e["length"], label=int(e["label"])) for e in va]
v_cut, v_raw = CL.cut_for(vrec, "q025", B)
v_lens = np.array([e["length"] for e in vrec])
v_mask = (v_lens >= v_raw) & np.array([e["task_id"] in VAL_TASKS for e in vrec])
v_y = np.array([e["label"] for e in vrec])[v_mask]
v_t = np.array([e["task_id"] for e in vrec])[v_mask]
_st0 = CL.fold_stats(np.zeros(v_mask.sum()), np.zeros(v_mask.sum()), v_y, v_t)
VAL_RUN_PAIRS = int(_st0["p_within"])


def val_run(preds):
    sc = [p.astype(np.float64) for f, p, po in preds]
    v = CL.window_scores(sc, v_cut)[v_mask]
    st = CL.fold_stats(v, CL.snap(v), v_y, v_t)
    return st["u_within"] / st["p_within"]


if OBJ == "bal":
    CRIT = "val_RUN_q25_atrisk_within" if VAL_RUN_PAIRS >= R.VAL_MIN_PAIRS else "official_val_fallback"
else:
    CRIT = "official_val_full_logit" if OBJ == "res" else "official_val"

d = a.out / B / a.fold / a.model / f"seed{a.seed}"
if (d / "result.json").exists() and not a.overwrite:
    print(f"skip existing {d}", flush=True)
    sys.exit(0)
d.mkdir(parents=True, exist_ok=True)
try:
    fd = os.open(d / ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{os.getpid()} {a.device} {time.time()}\n".encode())
    os.close(fd)
except FileExistsError:
    print(f"locked by another process, skip {d}", flush=True)
    sys.exit(0)

# ---------------- training: official train() with the objective swapped ----------------
t0 = time.monotonic()
torch.manual_seed(a.seed)
np.random.seed(a.seed)
random.seed(a.seed)
mean, std = splits.fit_norm(tr, key=KEY)
max_len = max(e["length"] for e in tr + va)
n_train = len(tr)
wprime = [n_train * w for w in wts]
tr_loader = loader(tr, mean, std, True, max_len, weights=wprime)
va_loader = loader(va, mean, std, False, max_len)
dev = a.device
model = Net().to(dev)
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
maximum = 300 if B == "groot_robocasa" else 400
every = 10 if B == "groot_robocasa" else 5
if a.epochs is not None and (a.epochs < every or a.epochs > maximum):
    raise ValueError("bad --epochs")
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=maximum)
best, best_state, best_epoch, stale = -1., None, 0, 0
history = []
for epoch in range(1, (a.epochs or maximum) + 1):
    model.train()
    for x, lang, lengths, labels, _, w, off in tr_loader:
        x, lang, lengths, labels = x.to(dev), lang.to(dev), lengths.to(dev), labels.to(dev)
        f = model(x, lang, lengths)
        if OBJ == "res":
            f = f + off.to(dev)[:, None]
        scores = torch.sigmoid(f)
        mask = torch.arange(scores.shape[1], device=scores.device)[None, :] < lengths[:, None]
        errors = torch.nn.functional.binary_cross_entropy(scores.clamp(1e-7, 1 - 1e-7),
                                                          labels[:, None].expand_as(scores), reduction="none")
        if OBJ == "bal":
            per_ep = (errors * mask).sum(1) / lengths
            loss = (w.to(dev) * per_ep).sum() / len(lengths)
        else:
            loss = (errors * mask).sum(1).sum() / lengths.sum()
        if not torch.isfinite(loss):
            raise ValueError("Non-finite training loss")
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
        optimizer.step()
    scheduler.step()
    if epoch % every == 0:
        vl = predict(model, va_loader)
        off_auc = official_val(va, vl, add_offset=(OBJ == "res"))
        run_auc = val_run(vl) if VAL_RUN_PAIRS > 0 else float("nan")
        crit = run_auc if CRIT == "val_RUN_q25_atrisk_within" else off_auc
        if crit > best + 1e-4:
            best, best_epoch, best_state, stale = crit, epoch, copy.deepcopy(model.state_dict()), 0
        else:
            stale += every
        history.append(dict(epoch=epoch, criterion=crit * 100, official_val_auc=off_auc * 100,
                            val_run_auc=run_auc * 100, best_epoch=best_epoch))
        R.dump(d / "history.json", dict(history=history, finished=False, criterion=CRIT))
        if B != "groot_robocasa" and stale >= 50:
            break
if best_state is None:
    raise RuntimeError("Training did not produce a validated checkpoint")
model.load_state_dict(best_state)
model = model.cpu()
elapsed = time.monotonic() - t0
R.dump(d / "history.json", dict(history=history, finished=True, selected_epoch=best_epoch, epochs_run=epoch,
                                elapsed_seconds=elapsed, criterion=CRIT))

# ---------------- predictions (CPU, as cv_train.py) ----------------
te_loader = loader(te, mean, std)
xb = next(iter(te_loader))
assert xb[0].shape[-1] == N_IN + 1 and torch.count_nonzero(xb[0][..., N_IN]) == 0 and torch.count_nonzero(xb[1]) == 0
test_f = predict(model, te_loader)
val_f = predict(model, loader(va, mean, std))


def save(eps, preds, prefix):
    for (f, p, po), e in zip(preds, eps):
        assert p.shape == (e["length"],) and np.isfinite(p).all() and np.isfinite(f).all()
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(p, dtype=np.float64)
                                                       for j, (f, p, po) in enumerate(preds)})
    np.savez_compressed(d / f"{prefix}logits.npz", **{f"episode_{j}": np.asarray(f, dtype=np.float64)
                                                       for j, (f, p, po) in enumerate(preds)})
    R.dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                               length=int(e["length"])) for e in eps])


save(te, test_f, "")
save(va, val_f, "val_")
torch.save(dict(model_state_dict=model.state_dict(), norm_mean=mean.tolist(), norm_std=std.tolist(),
                selected_epoch=best_epoch, device=a.device, seed=a.seed, model=a.model, n_in=N_IN, key=KEY,
                fold=a.fold), d / "model.pt")
# test metrics for the log only (official pooled q25 on sigmoid(f) and on sigmoid(b+f))
try:
    auc_f = official_val(te, test_f, False) * 100
    auc_bf = official_val(te, test_f, True) * 100
except ValueError:
    auc_f = auc_bf = float("nan")
R.dump(d / "result.json", dict(
    benchmark=B, fold=a.fold, model=a.model, seed=a.seed, device=a.device, features=FEATS, input_key=KEY,
    n_inputs=N_IN, objective=OBJ, selection_criterion=CRIT, val_run_pairs=VAL_RUN_PAIRS,
    val_run_tasks=sorted(VAL_TASKS & {e["task_id"] for e in va}), selected_epoch=best_epoch, best_criterion=best * 100,
    epochs_limit=a.epochs, epochs_run=epoch, train_seconds=elapsed, weights=winfo,
    offsets=offsets, global_logit=glob_logit, task_counts_train={t: list(v) for t, v in task_counts.items()},
    n_val_without_offset=n_val_no_offset, n_test_without_offset=n_test_no_offset,
    test_official_q25_sigmoid_f=auc_f, test_official_q25_sigmoid_b_plus_f=auc_bf,
    torch=str(torch.__version__), norm_mean=mean.tolist(), norm_std=std.tolist(),
    counts={g: len(v) for g, v in fx.items()}, host=os.uname().nodename))
os.remove(d / ".lock")
print(f"{B} {a.fold} {a.model} seed{a.seed} [{a.device}] crit={CRIT} (val pairs {VAL_RUN_PAIRS}): "
      f"best={best*100:.2f} epoch={best_epoch}/{epoch} test_q25 f={auc_f:.2f} b+f={auc_bf:.2f} ({elapsed:.0f}s)",
      flush=True)
