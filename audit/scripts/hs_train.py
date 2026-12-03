"""D2: train the repo's hidden-state probes on the experiment-C folds and save per-step test/val scores.

The repo's training module code/train/train_<method>.py is NOT importable without a side effect (module level
`CKPT_DIR.mkdir(...)` would create third_party/actprobe/benchmarks/<B>/checkpoints/). Its source is therefore read
from the repo file and exec'd in memory with exactly that one line removed (asserted unique); train() and
everything else are verbatim. Optional --num-workers N replaces `num_workers=2` in the DataLoader calls (SAFE-MLP/
LSTM only; changes only where collation runs, not the data or the RNG stream -- see hs_check_workers in JOURNAL).
pi05_robocasa's TDQC scripts import lib.tdqc_strict, which the release only ships in pi05_robocasa_multistage/code/
lib/; for pi05_robocasa that file is loaded as lib.tdqc_strict (the two benchmarks' TDQC train scripts are
otherwise identical).

Normalisation exactly as the repo's main(): fit_norm(train, key="raw_hs"), apply_norm to train/val/test
("raw_hs" -> "normed_hs"). Scoring with the repo's lib.methods.<method>.score_episodes. For safe_mlp the per-step
output g_t = sigmoid(net(x_t)) is also saved (key g<j>; cumsum(g) == repo score is asserted).

Usage: CUDA_VISIBLE_DEVICES=1 python -B scripts/hs_train.py --benchmark B --fold F --method M --seeds 0 1 2
Output: results/audit_HS/runs/<B>/<fold>/<method>/seed<S>/{test.npz,test.json,val.npz,val.json,model.pt,result.json}
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_common as H  # noqa: E402

METHODS = ["safe_mlp", "safe_lstm", "safe_mlp_tdqc", "safe_lstm_tdqc"]
ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
ap.add_argument("--fold", required=True)
ap.add_argument("--method", required=True, choices=METHODS)
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
ap.add_argument("--num-workers", type=int, default=None)
ap.add_argument("--epochs", type=int, default=None, help="smoke/timing only; never used for reported results")
ap.add_argument("--out", type=Path, default=H.HS / "runs")
ap.add_argument("--overwrite", action="store_true")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): this script uses CUDA whenever it is visible, so
# CUDA_VISIBLE_DEVICES must be '1' (GPU 1) or '' (CPU); unset or '0' is refused. [exp-G0J guard]
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
assert_gpu1(cuda=os.environ.get("CUDA_VISIBLE_DEVICES", "unset") != "", render=False)
B = a.benchmark
H.setup_paths(B)

import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)
torch.set_num_interop_threads(1)

code = H.REPO / "benchmarks" / B / "code"
train_file = code / "train" / f"train_{a.method}.py"
src = train_file.read_text()
src_md5 = hashlib.md5(src.encode()).hexdigest()
reps = [("CKPT_DIR.mkdir(parents=True, exist_ok=True)\n", "")]
if a.num_workers is not None:
    assert a.method in ("safe_mlp", "safe_lstm")
    reps.append(("num_workers=2)", f"num_workers={a.num_workers})"))
if a.epochs is not None:
    reps.append(("EPOCHS = ", f"EPOCHS = {a.epochs}  # smoke\n_ORIG_EPOCHS = "))
for o, n in reps:
    cnt = src.count(o)
    assert cnt == (2 if o == "num_workers=2)" else 1), (o, cnt)
    src = src.replace(o, n)

import lib  # noqa: E402,F401  (this benchmark's package)
if a.method.endswith("_tdqc") and not (code / "lib" / "tdqc_strict.py").exists():
    alt = H.REPO / "benchmarks" / "pi05_robocasa_multistage" / "code" / "lib" / "tdqc_strict.py"
    spec = importlib.util.spec_from_file_location("lib.tdqc_strict", alt)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.modules["lib.tdqc_strict"] = mod
    tdqc_note = f"lib.tdqc_strict loaded from {alt.relative_to(H.RUN)}"
else:
    tdqc_note = None

tm = types.ModuleType(f"train_{a.method}")
tm.__file__ = str(train_file)
exec(compile(src, str(train_file), "exec"), tm.__dict__)
assert not (H.REPO / "benchmarks" / B / "checkpoints").exists(), "side effect in third_party"
from lib import splits as S  # noqa: E402
from lib.methods import safe_mlp, safe_lstm, safe_tdqc  # noqa: E402

DEVICE = tm.DEVICE
index, meta, rep = H.load_benchmark(B)
part, fx = H.build_partition(B, a.fold, index)
nm, ns = S.fit_norm(part["train"], key="raw_hs")
for g in ["train", "val", "test"]:
    S.apply_norm(part[g], nm, ns, "raw_hs", "normed_hs")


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
        return [rr["scores"] for rr in r], {"g": gs}
    if a.method in ("safe_lstm", "safe_lstm_tdqc"):
        r = safe_lstm.score_episodes(model, eps, DEVICE)
    else:
        r = safe_tdqc.score_mlp_episodes(model, eps, DEVICE)
    return [rr["scores"] for rr in r], None


for seed in a.seeds:
    d = a.out / B / a.fold / a.method / f"seed{seed}"
    if (d / "result.json").exists() and not a.overwrite:
        print(f"skip existing {d}", flush=True)
        continue
    d.mkdir(parents=True, exist_ok=True)
    try:   # per-seed lock so that two launchers never train the same run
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
    ts, tx = score(model, part["test"])
    vs, vx = score(model, part["val"])
    H.save_scores(d / "test.npz", part["test"], ts, tx)
    H.save_scores(d / "val.npz", part["val"], vs, vx)
    torch.save(dict(model_state_dict={k: v.cpu() for k, v in model.state_dict().items()},
                    norm_mean=nm, norm_std=ns), d / "model.pt")
    res = dict(benchmark=B, fold=a.fold, method=a.method, seed=seed, best_val_auc=float(best_auc),
               train_seconds=el, epochs_override=a.epochs, num_workers_override=a.num_workers,
               train_src=str(train_file.relative_to(H.RUN)), train_src_md5=src_md5, tdqc_note=tdqc_note,
               counts={g: len(v) for g, v in fx.items()}, torch=torch.__version__,
               device=str(DEVICE), cuda_name=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
    (d / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    os.remove(d / ".lock")
    print(f"{B} {a.fold} {a.method} seed{seed}: best_val_auc={best_auc:.4f} ({el:.0f}s)", flush=True)
