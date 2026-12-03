"""[exp-B5] Diagnostic for the SAFE reproduction gap (CPU fp32 scores vs the stored GPU test scores of the audit).

Hypothesis: the stored SAFE scores were computed on an RTX 3090 (Ampere) where cuDNN runs the LSTM GEMMs in TF32 by
default (torch.backends.cudnn.allow_tf32 = True; plain matmul / nn.Linear defaults to fp32). TF32 is emulated on CPU
by rounding the operands of the INPUT GEMM to 10 mantissa bits (round to nearest, ties away; fp32 accumulation) in a
manual LSTM; the recurrent GEMM stays fp32:
  gates = r(x) r(W_ih)^T + b_ih + h W_hh^T + b_hh, gate order i, f, g, o (PyTorch), then fc in fp32.
(Variant search on 60 seen_0 / seed 0 episodes, max |diff| to the stored scores: no rounding 9.9e-4; both GEMMs RNA
4.2e-4; both RNE 4.6e-4; both truncated 4.9e-3; input GEMM truncated 2.7e-3; input GEMM RNA only 9.9e-6.)
SAFE-MLP: Linear layers -> cuBLAS fp32 (no TF32 by default), so only accumulation-order differences are expected.
Compares, for all campaign-1 LIBERO-10 test episodes of every seen fold and seeds 0-2: max |manual fp32 - torch CPU|,
max |manual fp32 - stored|, max |manual TF32 - stored|.  Usage: python -B scripts/rep_probes_tf32check.py [--folds 0 1 2 3 4]
Out: results/rep_probes/cache/tf32check.json (+ optional per-call TF32-emulated SAFE-LSTM scores of every scored episode
with --score-all: cache/scores_safe_lstm_tf32emu.npz).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", CUDA_VISIBLE_DEVICES="")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import torch  # noqa: E402

import ownaudit_common as O  # noqa: E402
import rep_probes as RP  # noqa: E402

torch.set_num_threads(1)


def tf32(a):
    a = np.ascontiguousarray(a, np.float32)
    b = a.view(np.uint32).astype(np.uint64)
    b = ((b + 0x1000) & 0xFFFFE000).astype(np.uint32)
    return b.view(np.float32)


def lstm_manual(x, sd, emu):
    r = tf32 if emu else (lambda v: np.asarray(v, np.float32))
    Wih, Whh = r(sd["rnn.weight_ih_l0"].numpy()), np.asarray(sd["rnn.weight_hh_l0"].numpy(), np.float32)
    b = (sd["rnn.bias_ih_l0"].numpy() + sd["rnn.bias_hh_l0"].numpy()).astype(np.float32)
    H = Whh.shape[1]
    xg = (r(x) @ Wih.T).astype(np.float32)
    h = np.zeros(H, np.float32)
    c = np.zeros(H, np.float32)
    hs = []
    sig = lambda v: 1 / (1 + np.exp(-v))  # noqa: E731
    for t in range(len(x)):
        g = xg[t] + h @ Whh.T + b
        i, f, gg, o = sig(g[:H]), sig(g[H:2 * H]), np.tanh(g[2 * H:3 * H]), sig(g[3 * H:])
        c = (f * c + i * gg).astype(np.float32)
        h = (o * np.tanh(c)).astype(np.float32)
        hs.append(h)
    hs = np.stack(hs)
    W, bb = sd["fc.weight"].numpy(), sd["fc.bias"].numpy()
    return sig((hs @ W.T + bb)[:, 0]).astype(np.float64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--score-all", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    RP_cache = RP.load_cache("safe_lstm_fp32")   # [exp-G0C] torch CPU fp32 scores (scores_safe_lstm.npz): load_cache("safe_lstm") maps to this script's own output since CACHE_NAME was added
    parts = O.hidden_states()
    tab = {r["audit_id"]: r for r in O.load_eps_table()}
    res = {}
    for k in a.folds:
        f = f"seen_{k}"
        test = [i for i in O.read_fold(RP.SETTING, f)["test"] if tab[i]["suite"] == "libero_10"]
        for s in RP.SEEDS:
            ck = torch.load(RP.run_dir(f, "safe_lstm", s) / "model.pt", map_location="cpu", weights_only=False)
            sd = ck["model_state_dict"]
            st = RP.stored_scores(f, "safe_lstm", s)
            m = dict(fp32_vs_torchcpu=0.0, fp32_vs_stored=0.0, tf32_vs_stored=0.0, torchcpu_vs_stored=0.0, n=0)
            for i in test:
                x = ((O.hs_of(tab[i], parts) - ck["norm_mean"]) / ck["norm_std"]).astype(np.float32)
                p32 = lstm_manual(x, sd, False)
                pe = lstm_manual(x, sd, True)
                cpu = RP_cache[i][s]
                m["fp32_vs_torchcpu"] = max(m["fp32_vs_torchcpu"], float(np.abs(p32 - cpu).max()))
                m["fp32_vs_stored"] = max(m["fp32_vs_stored"], float(np.abs(p32 - st[i]).max()))
                m["tf32_vs_stored"] = max(m["tf32_vs_stored"], float(np.abs(pe - st[i]).max()))
                m["torchcpu_vs_stored"] = max(m["torchcpu_vs_stored"], float(np.abs(cpu - st[i]).max()))
                m["n"] += 1
            res[f"{f}/seed{s}"] = m
            print(f, s, json.dumps(m), f"({time.time() - t0:.0f}s)", flush=True)
    summ = {k: max(v[k] for v in res.values()) for k in ["fp32_vs_torchcpu", "fp32_vs_stored", "tf32_vs_stored",
                                                         "torchcpu_vs_stored"]}
    out = dict(per_model=res, max=summ, n_episodes=sum(v["n"] for v in res.values()))
    if a.score_all:
        # TF32-emulated SAFE-LSTM scores for every episode of the B5 score set (same inputs as rep_probes.score_safe)
        import pandas as pd  # noqa: F401
        sys.path.insert(0, str(O.RUN / "src"))
        eps, _, _ = RP.episode_set()
        files = RP.campaign_files()
        sc = {s: [] for s in RP.SEEDS}
        cks = {}
        for j, e in enumerate(eps):
            if e["campaign"] == 1:
                raw = O.hs_of(e, parts)
            else:
                with np.load(files[e["key"]], allow_pickle=False) as z:
                    em = np.asarray(z["emb"])
                raw = em[:, 0, :3].astype(np.float16).astype(np.float32).reshape(em.shape[0], -1)
            for s in RP.SEEDS:
                key = (e["fold"], s)
                if key not in cks:
                    cks[key] = torch.load(RP.run_dir(e["fold"], "safe_lstm", s) / "model.pt", map_location="cpu",
                                          weights_only=False)
                ck = cks[key]
                x = ((raw - ck["norm_mean"]) / ck["norm_std"]).astype(np.float32)
                sc[s].append(lstm_manual(x, ck["model_state_dict"], True))
            if (j + 1) % 500 == 0:
                print(f"  emu {j + 1}/{len(eps)} ({time.time() - t0:.0f}s)", flush=True)
        RP.save_cache("safe_lstm_tf32emu", eps, sc)
        out["tf32emu_repro"] = RP.repro(eps, "safe_lstm", sc)
        print("tf32emu repro", json.dumps(out["tf32emu_repro"]), flush=True)
    (RP.CACHE / "tf32check.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(summ), flush=True)


if __name__ == "__main__":
    main()
