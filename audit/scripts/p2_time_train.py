"""[exp-P2F] CPU timing of ONE ActProbe training (official _table1_core.train, unchanged) and of SAFE epochs.
No pi0 / pi0.5 record is read: the data are either SmolVLA LIBERO-10 (own-audit dataset, valid rebuild) or synthetic
arrays with the pi0 / pi0.5 shapes and RANDOM labels.

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/p2_time_train.py --mode M
modes
  actprobe_smolvla  official ActProbe 'full' training (seed 0, cpu, early stop as released) on the SmolVLA LIBERO-10
                    own-audit fold libero_10/seen_0 (train 640 / val 160 episodes, <= 50 calls) = the real feature
                    builder output (ownaudit_common.episodes: raw = [ACM, TCE] env units; Qwen3 task embedding)
  actprobe_synth    the same official training on 1,200 synthetic episodes shaped like a pi0 / pi0.5 seen fold
                    (train 960 / val 240; 10 tasks; lengths: 58 % = 100 calls, rest uniform 29..100, i.e. the pi0
                    failure share and the success-length range, NOT per-episode data; raw lognormal noise; labels
                    Bernoulli(.5) independent of everything; random unit task embeddings)
  safe_synth        SAFE-MLP / SAFE-LSTM (repo model classes, the repo's loop: Adam, batch 512, per-step BCE, class
                    weights) per-epoch time on 960 synthetic episodes of the same lengths with D = 6144 (3 x 2048:
                    agent-view, wrist, instruction vectors of the pi emb) ; --epochs epochs, extrapolated to the repo's
                    1,000 (no early stop in SAFE)
Output: scratch/p2/time/<mode>/{result.json, history.json}.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))

ap = argparse.ArgumentParser()
ap.add_argument("--mode", required=True, choices=["actprobe_smolvla", "actprobe_synth", "safe_synth"])
ap.add_argument("--epochs", type=int, default=3, help="safe_synth only")
ap.add_argument("--dim", type=int, default=6144, help="safe_synth only")
a = ap.parse_args()
OUT = RUN / "scratch/p2/time" / a.mode
OUT.mkdir(parents=True, exist_ok=True)


def synth_eps(n, seed, n_tasks=10):
    import numpy as np
    rng = np.random.default_rng(seed)
    eps = []
    for i in range(n):
        L = 100 if rng.random() < 0.58 else int(rng.integers(29, 101))
        t = f"synth_task_{i % n_tasks}"
        eps.append(dict(audit_id=f"s{seed}_{i}", task_id=t, instruction=t, length=L,
                        label=int(rng.random() < 0.5),
                        raw=rng.lognormal(0, 1, (L, 2)).astype(np.float32)))
    return eps


if a.mode.startswith("actprobe"):
    import cv_common as C
    C.setup_paths("pi0_libero")
    import numpy as np
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    import _table1_core as core
    from lib import splits
    from lib.methods import actprobe
    if a.mode == "actprobe_smolvla":
        import pickle
        import ownaudit_common as O
        meta = O.read_meta("libero_10")
        allx = O.episodes()
        index = {i: allx[i] for i in meta["episodes"]}
        instr = pickle.load(open(O.DS / "instr_emb.pkl", "rb"))
        emb = {e["task_id"]: np.asarray(instr[e["instruction"]], np.float32) for e in index.values()}
        part, _ = O.build_partition("libero_10", "seen_0", index)
        part = {"train": part["train"], "val": part["val"]}
    else:
        tr, va = synth_eps(960, 1), synth_eps(240, 2)
        rng = np.random.default_rng(3)
        emb = {}
        for e in tr + va:
            if e["task_id"] not in emb:
                v = rng.normal(size=1024).astype(np.float32)
                emb[e["task_id"]] = v / np.linalg.norm(v)
        part = {"train": tr, "val": va}
    n_calls = {g: int(sum(e["length"] for e in v)) for g, v in part.items()}
    t0 = time.monotonic()
    cpu0 = time.process_time()
    model, mean, std, epoch = core.train(part, emb, splits, actprobe, "pi0_libero", OUT, None)
    wall, cpu = time.monotonic() - t0, time.process_time() - cpu0
    hist = json.loads((OUT / "history.json").read_text())
    res = dict(mode=a.mode, episodes={g: len(v) for g, v in part.items()}, calls=n_calls,
               max_len=max(e["length"] for e in part["train"] + part["val"]), selected_epoch=epoch,
               epochs_run=hist.get("epochs_run"), wall_s=round(wall, 1), cpu_s=round(cpu, 1),
               s_per_epoch=round(wall / hist.get("epochs_run"), 3), torch=torch.__version__, threads=1,
               note="synthetic random labels: val AUC is noise, early stop fires early; use s_per_epoch x epochs"
               if a.mode == "actprobe_synth" else "real SmolVLA LIBERO-10 fold libero_10/seen_0")
else:
    import hs_common as H
    H.setup_paths("pi05_robocasa")
    import numpy as np
    import torch
    import torch.nn as nn
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    from lib.methods.safe_lstm import SafeLSTM
    from lib.methods.safe_mlp import SafeMLP
    rng = np.random.default_rng(5)
    eps = synth_eps(960, 4)
    for e in eps:
        e["x"] = rng.standard_normal((e["length"], a.dim), dtype=np.float32)
    n_fail = sum(e["label"] for e in eps)
    w_fail, w_succ = len(eps) / n_fail, len(eps) / (len(eps) - n_fail)
    res = dict(mode=a.mode, dim=a.dim, episodes=len(eps), calls=int(sum(e["length"] for e in eps)),
               epochs_timed=a.epochs, threads=1, torch=torch.__version__)
    for name, M in (("safe_mlp", SafeMLP), ("safe_lstm", SafeLSTM)):
        torch.manual_seed(0)
        model = M(input_dim=a.dim, hidden=256)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
        times = []
        for ep in range(a.epochs):
            t0 = time.monotonic()
            order = rng.permutation(len(eps))
            for b0 in range(0, len(eps), 512):
                bt = [eps[j] for j in order[b0:b0 + 512]]
                T = max(e["length"] for e in bt)
                x = np.zeros((len(bt), T, a.dim), np.float32)
                for i, e in enumerate(bt):
                    x[i, :e["length"]] = e["x"]
                lens = torch.tensor([e["length"] for e in bt])
                lab = torch.tensor([e["label"] for e in bt], dtype=torch.float32)
                xs = torch.from_numpy(x)
                sc = model(xs, lens)
                if sc.dim() == 3:
                    sc = sc.squeeze(-1)
                mask = (torch.arange(T)[None] < lens[:, None]).float()
                if name == "safe_mlp":   # repo train_safe_mlp loss on the cumulative score
                    per = (1 - lab)[:, None] * torch.relu(sc) + lab[:, None] * (-sc)
                else:                    # repo train_safe_lstm per-step BCE
                    per = nn.functional.binary_cross_entropy(sc.clamp(1e-7, 1 - 1e-7), lab[:, None].expand_as(sc),
                                                             reduction="none")
                seq = (per * mask).sum(1) / mask.sum(1).clamp(min=1)
                loss = (seq * (lab * w_fail + (1 - lab) * w_succ)).sum() / len(bt)
                opt.zero_grad()
                loss.backward()
                opt.step()
            times.append(time.monotonic() - t0)
        res[name] = dict(s_per_epoch=[round(t, 2) for t in times], est_1000_epochs_h=round(np.mean(times) * 1000 / 3600, 2))
        print(name, res[name], flush=True)
(OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))
