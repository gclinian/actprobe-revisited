"""F-audit A3.7: SAFE-MLP / SAFE-LSTM (the ActProbe release's training code) on the F-audit folds.

Copied from scripts/hs_train.py (experiment D; not edited there). Identical: the repo's
benchmarks/pi05_robocasa/code/train/train_<method>.py is read and exec'd in memory with the one side-effect line
(`CKPT_DIR.mkdir(...)`) removed, train() verbatim (Adam, 1000 epochs, batch 512, validation every 20 epochs,
best-val-AUC checkpoint), `num_workers=2` -> --num-workers (default 0 here: no worker processes; D showed it changes
only where collation runs), normalisation = repo fit_norm(train, "raw_hs") / apply_norm, scoring with the repo's
lib.methods.<method>.score_episodes; SAFE-MLP per-step g_t also saved and cumsum(g) == score asserted.
Different (necessary): (1) input dimension: the repo hard-codes `input_dim=1024` in the model constructor inside
train(); it is replaced by the dimension of our hidden state (asserted single occurrence). (2) data: hidden state per
policy call = row 0 (requested instruction) of the logged `emb`, the CONCATENATION of the three distinct mean-pooled
prefix outputs [agent-view image tokens, wrist image tokens, language tokens] (2880-d; no stored vector pools the
whole prefix, the 4th stored vector duplicates the language one). (3) output layout = cv_lib's (scores.npz with
episode_<j> keys + episodes.json; val_ prefix), so experiment C's metric code reads it.
Usage: CUDA_VISIBLE_DEVICES=1 python -B scripts/ownaudit_hs_train.py --setting S --fold F --method M --seeds 0 1 2
Output: results/own/audit/runs/<S>/<fold>/<method>/seed<S>/{scores.npz,episodes.json,val_scores.npz,
        val_episodes.json,g_scores.npz (safe_mlp),model.pt,result.json}
"""
import argparse
import hashlib
import json
import os
import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import hs_common as H  # noqa: E402

METHODS = ["safe_mlp", "safe_lstm"]
REPO_B = "pi05_robocasa"
ap = argparse.ArgumentParser()
ap.add_argument("--setting", required=True)
ap.add_argument("--fold", required=True)
ap.add_argument("--method", required=True, choices=METHODS)
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
ap.add_argument("--num-workers", type=int, default=0)
ap.add_argument("--epochs", type=int, default=None, help="smoke/timing only; never used for reported results")
ap.add_argument("--out", type=Path, default=O.AUD / "runs")
ap.add_argument("--overwrite", action="store_true")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): this script uses CUDA whenever it is visible, so
# CUDA_VISIBLE_DEVICES must be '1' (GPU 1) or '' (CPU); unset or '0' is refused. [exp-G0J guard]
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
assert_gpu1(cuda=os.environ.get("CUDA_VISIBLE_DEVICES", "unset") != "", render=False)
S_ = a.setting
import ownaudit_gpuguard as GG  # noqa: E402
if GG.trimmed(S_):
    sys.exit(0)
GG.acquire(int(os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0]))
H.setup_paths(REPO_B)

import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
D_IN = 2880

code = H.REPO / "benchmarks" / REPO_B / "code"
train_file = code / "train" / f"train_{a.method}.py"
src = train_file.read_text()
src_md5 = hashlib.md5(src.encode()).hexdigest()
cls = "SafeMLP" if a.method == "safe_mlp" else "SafeLSTM"
reps = [("CKPT_DIR.mkdir(parents=True, exist_ok=True)\n", "", 1),
        (f"model = {cls}(input_dim=1024, hidden=256)", f"model = {cls}(input_dim={D_IN}, hidden=256)", 1),
        ("num_workers=2)", f"num_workers={a.num_workers})", 2)]
if a.epochs is not None:
    reps.append(("EPOCHS = ", f"EPOCHS = {a.epochs}  # smoke\n_ORIG_EPOCHS = ", 1))
for o, n, c in reps:
    assert src.count(o) == c, (o, src.count(o))
    src = src.replace(o, n)

import lib  # noqa: E402,F401
tm = types.ModuleType(f"train_{a.method}")
tm.__file__ = str(train_file)
exec(compile(src, str(train_file), "exec"), tm.__dict__)
assert not (H.REPO / "benchmarks" / REPO_B / "checkpoints").exists(), "side effect in third_party"
from lib import splits as S  # noqa: E402
from lib.methods import safe_mlp, safe_lstm  # noqa: E402

DEVICE = tm.DEVICE
meta = O.read_meta(S_)
index_all = O.episodes()
index = {i: index_all[i] for i in meta["episodes"]}
parts = O.hidden_states()
for e in index.values():
    e["raw_hs"] = O.hs_of(e, parts)
    assert e["raw_hs"].shape == (e["length"], D_IN) and np.isfinite(e["raw_hs"]).all()
part, fx = O.build_partition(S_, a.fold, index)
nm, ns = S.fit_norm(part["train"], key="raw_hs")
for g in ["train", "val", "test"]:
    S.apply_norm(part[g], nm, ns, "raw_hs", "normed_hs")
fold_md5 = O.sha_file(O.FOLDS / S_ / f"{a.fold}.json")


def score(model, eps):
    if a.method == "safe_mlp":
        r = safe_mlp.score_episodes(model, eps, DEVICE)
        gs = []
        with torch.no_grad():
            for ep in eps:
                x = torch.from_numpy(ep["normed_hs"]).unsqueeze(0).to(DEVICE)
                gs.append(torch.sigmoid(model.net(x).squeeze(-1)).squeeze(0).cpu().numpy()[:ep["length"]])
        for rr, g in zip(r, gs):
            assert np.allclose(np.cumsum(g.astype(np.float64)), rr["scores"], rtol=1e-4, atol=1e-3)
        return [rr["scores"] for rr in r], gs
    r = safe_lstm.score_episodes(model, eps, DEVICE)
    return [rr["scores"] for rr in r], None


def save_scores(d, eps, score_list, prefix=""):
    for s, e in zip(score_list, eps):
        assert len(s) == e["length"] and np.isfinite(s).all()
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                                       for j, s in enumerate(score_list)})
    (d / f"{prefix}episodes.json").write_text(json.dumps(
        [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]), length=int(e["length"]))
         for e in eps], indent=1) + "\n")


for seed in a.seeds:
    d = a.out / S_ / a.fold / a.method / f"seed{seed}"
    if (d / "result.json").exists() and not a.overwrite:
        if json.loads((d / "result.json").read_text()).get("fold_md5") == fold_md5:
            print(f"skip existing {d}", flush=True)
            continue
        os.remove(d / "result.json")
    d.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(d / ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f"{os.getpid()} {time.time()}\n".encode())
        os.close(fd)
    except FileExistsError:
        print(f"locked by another process, skip {d}", flush=True)
        continue
    t0 = time.monotonic()
    model, best_auc = tm.train({"train": part["train"], "val": part["val"]}, seed)
    el = time.monotonic() - t0
    model.eval()
    ts, tg = score(model, part["test"])
    vs, vg = score(model, part["val"])
    save_scores(d, part["test"], ts)
    save_scores(d, part["val"], vs, "val_")
    if tg is not None:
        np.savez_compressed(d / "g_scores.npz", **{f"episode_{j}": np.asarray(g, np.float64) for j, g in enumerate(tg)})
    torch.save(dict(model_state_dict={k: v.cpu() for k, v in model.state_dict().items()},
                    norm_mean=nm, norm_std=ns), d / "model.pt")
    res = dict(setting=S_, fold=a.fold, method=a.method, seed=seed, best_val_auc=float(best_auc), fold_md5=fold_md5,
               train_seconds=el, epochs_override=a.epochs, num_workers=a.num_workers, input_dim=D_IN,
               hidden_state="row0 concat [agent-view, wrist, language] mean-pooled prefix outputs",
               train_src=str(train_file.relative_to(H.RUN)), train_src_md5=src_md5,
               counts={g: len(v) for g, v in fx.items()}, torch=torch.__version__, device=str(DEVICE),
               cuda_visible=os.environ.get("CUDA_VISIBLE_DEVICES"),
               cuda_name=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
    (d / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    os.remove(d / ".lock")
    print(f"{S_} {a.fold} {a.method} seed{seed}: best_val_auc={best_auc:.4f} ({el:.0f}s)", flush=True)
