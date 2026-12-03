"""[exp-P2F] Q59 copy of scripts/ownaudit_train.py (md5 59e9274218c8c7d647a6d687d6601a39, unchanged there), made
from the Q58 copy (scripts/q58_actprobe_train.py). CHANGES against ownaudit_train.py (nothing else differs: official
ActProbeNet + _table1_core.train with the seed patch, z-scoring on the training part inside the core, t/100, masks,
checks, saved files):
  (1) --policy {pi0, smolvla} --protocol {R, C, T}; folds from results/method_own/q59/folds/<policy>/<protocol>/<fold>.json
      (scripts/q59_folds.py);
  (2) episodes: smolvla = the own-audit dataset (ownaudit_common.episodes(): raw = [ACM, TCE] env units, R = 10), as
      J7 and Q58, checked against the all40 meta; pi0 = the Q59 store (src/method_own/q59_store.py: raw = [acm, tce]
      from rep_features.chunk_scores(chunks_env, r = 5), env units), checked n_calls / label / finite; instruction
      embedding = results/own/audit/dataset/instr_emb.pkl (the stored 1024-d Qwen3 vectors) keyed by task, as before;
  (3) partition check: disjoint parts, test tasks disjoint from train + val, (T) val tasks disjoint from train tasks
      (the original asserts train + val + test = all episodes of the setting, which does not hold for C / T);
  (4) output: results/method_own/q59/runs/<policy>/<protocol>/<fold>/<variant>/seed<S>/;
  (5) CPU only, no trim guard and no GPU slot lock.
Training-episode order: the fold file's sorted ids (the core's DataLoader shuffles with the patched seed).
Usage: python -B scripts/q59_actprobe_train.py --policy pi0 --protocol T --fold unseen_0 --variant full --seed 0

ORIGINAL DOCSTRING:
F-audit A3.6: ActProbe trainings on the F-audit folds (input-masked variants x model seeds).

Copied from scripts/cv_train.py (experiment C; not edited there). Identical: official ActProbeNet +
official _table1_core.train() (source-patched in memory only for the hard-coded seed 0 -> S and for moving
tensors to --device, the same anchors as cv_train.py), input masks applied after the official z-scoring inside a
CachedDataset subclass, variants full / feat_only / lang_only (+ feat_lang available), checks, saved files.
Different: the data. Episodes come from results/own/audit/dataset (ownaudit_common.episodes): raw = [ACM, TCE] per
policy call in real action units (repo column order action_norm, chunk_mse), task_id = task string, instruction
embedding = Qwen3-Embedding-0.6B (ownaudit_embed.py) keyed by task_id. The repo package used is
benchmarks/pi0_libero/code (LIBERO; train(benchmark="pi0_libero") -> embedding key task_id, at most 400 epochs,
validation every 5, early stop after 50 stale epochs).

Usage: python -B scripts/ownaudit_train.py --setting S --fold seen_0 --variant full --seed 0 --device cuda:0
Output: results/own/audit/runs/<S>/<fold>/<variant>/seed<S>/{scores.npz,episodes.json,val_scores.npz,
        val_episodes.json,model.pt,history.json,result.json}
"""
import argparse
import inspect
import json
import os
import pickle
import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import cv_common as C  # noqa: E402

VARIANTS = {   # variant -> (keep ACM+TCE columns, keep t/100 column, keep task embedding); same as cv_train.py
    "full":      (True,  True,  True),
    "feat_only": (True,  False, False),
    "feat_lang": (True,  False, True),
    "lang_only": (False, False, True),
}
REPO_B = "pi0_libero"

ap = argparse.ArgumentParser()
ap.add_argument("--policy", required=True, choices=["pi0", "smolvla"])   # [q59 change (1)]
ap.add_argument("--protocol", required=True, choices=["R", "C", "T"])
ap.add_argument("--fold", required=True)
ap.add_argument("--variant", required=True, choices=list(VARIANTS))
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--device", default="cpu")
ap.add_argument("--out", type=Path, default=O.RUN / "results/method_own/q59/runs")   # [q59 change (4)]
ap.add_argument("--epochs", type=int, default=None, help="smoke only; never used for reported results")
ap.add_argument("--overwrite", action="store_true")
a = ap.parse_args()
assert a.device == "cpu", "q59: CPU only"   # [q59 change (5)]
os.environ["CUDA_VISIBLE_DEVICES"] = ""
S_ = "all40"     # episode index / meta of the all40 setting (as J7)
Q58_FOLD = O.RUN / "results/method_own/q59/folds" / a.policy / a.protocol / f"{a.fold}.json"
C.setup_paths(REPO_B)
if a.device != "cpu":
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import numpy as np  # noqa: E402
import torch  # noqa: E402

import _table1_core as core0  # noqa: E402

src = inspect.getsource(core0)
reps = [("    torch.manual_seed(0)\n    np.random.seed(0)\n    random.seed(0)\n",
         f"    torch.manual_seed({a.seed})\n    np.random.seed({a.seed})\n    random.seed({a.seed})\n")]
if a.device != "cpu":
    reps += [
        ("    model = model_module.ActProbeNet()\n", f"    model = model_module.ActProbeNet().to('{a.device}')\n"),
        ("        for x, lang, lengths, labels, _ in tr_loader:\n",
         "        for x, lang, lengths, labels, _ in tr_loader:\n"
         f"            x, lang, lengths, labels = x.to('{a.device}'), lang.to('{a.device}'), lengths.to('{a.device}'), labels.to('{a.device}')\n"),
        ("torch.arange(scores.shape[1])[None, :]", "torch.arange(scores.shape[1], device=scores.device)[None, :]"),
        ("    for x, lang, lengths, labels, tasks in batches:\n        scores = model(x, lang, lengths)\n",
         "    for x, lang, lengths, labels, tasks in batches:\n        _d = next(model.parameters()).device\n"
         "        scores = model(x.to(_d), lang.to(_d), lengths).cpu()\n"),
        ("    model.load_state_dict(best_state)\n", "    model.load_state_dict(best_state)\n    model = model.cpu()\n"),
    ]
for o, n in reps:
    assert src.count(o) == 1, f"patch anchor not unique/found: {o!r}"
    src = src.replace(o, n)
core = types.ModuleType("_table1_core")
core.__file__ = core0.__file__
exec(compile(src, core0.__file__ + f"[seed={a.seed},device={a.device}]", "exec"), core.__dict__)
sys.modules["_table1_core"] = core

from lib import splits  # noqa: E402
from lib.methods import actprobe  # noqa: E402
from lib.data import PAPER_FEAT_IDX, METRIC_KEYS  # noqa: E402
from lib_shared import metrics  # noqa: E402

assert [METRIC_KEYS[i] for i in PAPER_FEAT_IDX] == ["action_norm", "chunk_mse"]
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)

_fx_ids = json.loads(Q58_FOLD.read_text())          # [q59 change (2)]
_ids = sorted(set(_fx_ids["train"]) | set(_fx_ids["val"]) | set(_fx_ids["test"]))
if a.policy == "smolvla":
    meta = O.read_meta(S_)
    index_all = O.episodes()
    episode_index = {i: index_all[i] for i in _ids}
else:
    sys.path.insert(0, str(O.RUN / "src"))
    from method_own import q59_store as QS  # noqa: E402
    episode_index = {}
    for i in _ids:
        e = QS.episode(i)
        assert len(e["tce"]) == len(e["acm"]) == e["n_calls"] <= 100 and (e["label"] == 0 or e["n_calls"] == 100)
        episode_index[i] = dict(audit_id=i, task_id=e["task"], instruction=e["instruction"], label=int(e["label"]),
                                length=int(e["n_calls"]), suite=e["suite"],
                                raw=np.stack([e["acm"], e["tce"]], 1).astype(np.float32))
    meta = {"episodes": {i: dict(task=v["task_id"], label=v["label"], length=v["length"]) for i, v in episode_index.items()}}
instr = pickle.load(open(O.DS / "instr_emb.pkl", "rb"))
embeddings = {}
for e in episode_index.values():
    v = np.asarray(instr[e["instruction"]], np.float32)
    if e["task_id"] in embeddings:
        assert np.array_equal(embeddings[e["task_id"]], v)
    embeddings[e["task_id"]] = v
    if e["length"] != len(e["raw"]) or e["raw"].shape[1] != 2 or not np.isfinite(e["raw"]).all():
        raise ValueError(f"Bad features: {e['audit_id']}")
    m = meta["episodes"][e["audit_id"]]
    assert (m["task"], m["label"], m["length"]) == (e["task_id"], e["label"], e["length"])
fx = json.loads(Q58_FOLD.read_text())          # [q58 change (1), (2)]
partition = {g: [episode_index[i] for i in fx[g]] for g in ["train", "val", "test"]}
_sets = [set(fx[g]) for g in ["train", "val", "test"]]
assert not (_sets[0] & _sets[1]) and not (_sets[0] & _sets[2]) and not (_sets[1] & _sets[2])
assert set().union(*_sets) <= set(meta["episodes"])
_tt = {g: {e["task_id"] for e in partition[g]} for g in partition}
assert not (_tt["test"] & (_tt["train"] | _tt["val"]))
if a.protocol == "T":
    assert not (_tt["val"] & _tt["train"])


class MaskedDataset(core.CachedDataset):
    """Official CachedDataset (z-scoring + t/100 inside), then zero the masked inputs (as cv_train.py)."""
    keep = (True, True, True)

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        kf, kt, kl = self.keep
        if kf and kt and kl:
            return
        new = []
        for x, lang, length, label, task in self.items:
            x = x.clone()
            if not kf:
                x[:, 0:2] = 0.
            if not kt:
                x[:, 2] = 0.
            if not kl:
                lang = torch.zeros_like(lang)
            new.append((x, lang, length, label, task))
        self.items = new


core.CachedDataset = MaskedDataset


def check_batch(batch, keep):
    x, lang, lengths, labels, tasks = batch
    kf, kt, kl = keep
    assert x.shape[-1] == 3 and lang.shape[-1] == 1024
    assert (torch.count_nonzero(x[..., 0:2]) > 0) == kf
    assert (torch.count_nonzero(x[..., 2]) > 0) == kt
    assert (torch.count_nonzero(lang) > 0) == kl


def save_scores(d, eps, score_list, prefix=""):
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                                       for j, s in enumerate(score_list)})
    core.dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"],
                                                  label=int(e["label"]), length=int(e["length"]))
                                             for e in eps])


keep = VARIANTS[a.variant]
MaskedDataset.keep = keep
d = a.out / a.policy / a.protocol / a.fold / a.variant / f"seed{a.seed}"    # [q59 change (4)]
fold_md5 = O.sha_file(Q58_FOLD)
if (d / "result.json").exists() and not a.overwrite:
    if json.loads((d / "result.json").read_text()).get("fold_md5") == fold_md5:
        print(f"skip existing {d}", flush=True)
        sys.exit(0)
    os.remove(d / "result.json")   # stale (folds changed): retrain
d.mkdir(parents=True, exist_ok=True)
try:
    fd = os.open(d / ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{os.getpid()} {a.device} {time.time()}\n".encode())
    os.close(fd)
except FileExistsError:
    print(f"locked by another process, skip {d}", flush=True)
    sys.exit(0)
t0 = time.monotonic()
model, mean, std, epoch = core.train(partition, embeddings, splits, actprobe, REPO_B, d, a.epochs)
elapsed = time.monotonic() - t0
test_loader = core.loader(partition["test"], embeddings, mean, std, REPO_B)
check_batch(next(iter(test_loader)), keep)
preds = core.predict(model, test_loader)
for p, e in zip(preds, partition["test"]):
    assert p["length"] == e["length"] and p["task_id"] == e["task_id"] and p["label"] == int(e["label"])
auc = core.score(preds)[0] if len({p["label"] for p in preds}) == 2 else float("nan")
if auc == auc:
    assert abs(auc - 100 * metrics.q_auc(preds, mode="taskmax", q=.25)) < 1e-10
val_loader = core.loader(partition["val"], embeddings, mean, std, REPO_B)
check_batch(next(iter(val_loader)), keep)
vp = core.predict(model, val_loader)
for p, e in zip(vp, partition["val"]):
    assert p["length"] == e["length"] and p["task_id"] == e["task_id"] and p["label"] == int(e["label"])
torch.save(dict(model_state_dict=model.state_dict(), norm_mean=mean.tolist(), norm_std=std.tolist(),
                selected_epoch=epoch, device=a.device, seed=a.seed, variant=a.variant, keep=list(keep),
                fold=a.fold), d / "model.pt")
save_scores(d, partition["test"], [p["scores"] for p in preds])
save_scores(d, partition["val"], [p["scores"] for p in vp], prefix="val_")
hist = json.loads((d / "history.json").read_text())
core.dump(d / "result.json", dict(
    setting=S_ if a.policy == "smolvla" else "pi0_libero_10", policy=a.policy, protocol=a.protocol, fold=a.fold, variant=a.variant, seed=a.seed, device=a.device, repo_benchmark=REPO_B,
    keep_feat=keep[0], keep_time=keep[1], keep_lang=keep[2], feature_space=O.SPACE, fold_md5=fold_md5,
    auc_official_testfold_q25=auc, selected_epoch=epoch, epochs_limit=a.epochs, epochs_run=hist.get("epochs_run"),
    best_val_auc=max(h["validation_auc"] for h in hist["history"]),
    torch=str(torch.__version__), train_seconds=elapsed, norm_mean=mean.tolist(), norm_std=std.tolist(),
    counts={g: len(v) for g, v in fx.items()}, host=os.uname().nodename))
os.remove(d / ".lock")
print(f"{a.policy} {a.protocol} {a.fold} {a.variant} seed{a.seed} [{a.device}]: test_q25={auc:.4f} epoch={epoch} "
      f"({elapsed:.0f}s, {hist.get('epochs_run')} epochs)", flush=True)
