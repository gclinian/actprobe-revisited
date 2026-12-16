"""Cost of the one-update monitor U and of M4, M6, M7 (phase 2, addendum B6; EXPLORATORY). One machine, one session.

  # GPU picked by tools/gpu_status.sh (about 4,000 MiB)
  $COMP_PY -B complementarity/scripts/ou_cost.py --out-json <dir>/one_update_cost.json --out-csv <dir>/one_update_cost.csv

Measured here (random weights and random images: latency does not depend on their values):
  encoder    one image encoding = the two camera images of one policy call (agent view and wrist, uint8 256 x 256),
             frozen DINOv3 ViT-B/16 (comp.vision), preprocessing included, CLS and patch mean back on the host, then
             the 3,072-dim feature put on the device (what a live monitor does with it).
  monitor    one policy call, batch 1, LSTM state carried (as rq3_run.py latency): M4 network, M6 / M7 network (same
             network), U stale step (= one M6 step) and U fresh step (one extra step from the previous stale state
             with the current frame, state discarded).
  episode    loops of c = 13 and 25 calls, timed end to end: 'cache' = features already in memory (monitor only);
             'live' = the encoder runs inside the loop at the calls that need a new image:
             M4 none; M6 call 0; U call 0 and the scoring call c-1; M7 every call.
             U per episode = c stale steps + one fresh step at call c-1.
Number of image encodings per episode up to the cutoff: M4 0, M6 1, U 2, M7 c.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

from comp import rq3_data as RD
from comp.rq3_models import MonitorLSTM, n_params

N_ENC = {"M4": lambda c: 0, "M6": lambda c: 1, "U": lambda c: 2, "M7": lambda c: c}


def med(x):
    return dict(median_ms=float(np.median(x)), p10_ms=float(np.percentile(x, 10)), p90_ms=float(np.percentile(x, 90)),
                n=len(x))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--live-reps", type=int, default=50)
    ap.add_argument("--warmup", type=int, default=30)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-csv", required=True)
    a = ap.parse_args()
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set (use the GPU picked by tools/gpu_status.sh)")
    assert torch.cuda.is_available()
    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    sync = torch.cuda.synchronize
    from comp.vision import load_encoder
    enc = load_encoder("dinov3_vitb16", dev)
    rng = np.random.default_rng(0)
    two = rng.integers(0, 256, (2, 256, 256, 3), dtype=np.uint8)

    def encode():
        cls, pm = enc.encode(two, batch_size=2)                 # (2, 768) each, on the host
        f = np.concatenate([cls[0], pm[0], cls[1], pm[1]])      # agent cls, agent pm, wrist cls, wrist pm
        return torch.as_tensor(f, device=dev).view(1, 1, -1)

    res = dict(definition=__doc__.split("Measured here")[1].strip(), gpu=torch.cuda.get_device_name(0),
               cpu=platform.processor() or platform.machine(), torch=torch.__version__, reps=a.reps,
               live_reps=a.live_reps, warmup=a.warmup, results={})
    # 1) encoder
    for _ in range(a.warmup):
        encode()
    sync()
    t = []
    for _ in range(a.reps):
        t0 = time.perf_counter()
        encode()
        sync()
        t.append((time.perf_counter() - t0) * 1e3)
    res["results"]["encoder_one_call_two_images"] = med(t)
    # 2) monitors, one call
    torch.manual_seed(0)
    nets = {"M4": MonitorLSTM(RD.slot_dims("M4")).to(dev).eval(), "M7": MonitorLSTM(RD.slot_dims("M7")).to(dev).eval()}
    res["n_params"] = {k: n_params(v) for k, v in nets.items()}
    sh = torch.zeros(1, 1, 11, device=dev)
    sh[0, 0, 0] = 1
    xs = {g: {s: torch.randn(1, 1, dim, device=dev) for s, dim in RD.slot_dims(g).items()} for g in ("M4", "M7")}

    @torch.no_grad()
    def step(g, x, st):
        out, st2 = nets[g](x, sh, st, return_state=True)
        torch.sigmoid(out).item()                               # score back on the host
        return st2

    def time_fn(fn, reps):
        for _ in range(a.warmup):
            fn()
        sync()
        tt = []
        for _ in range(reps):
            t0 = time.perf_counter()
            fn()
            sync()
            tt.append((time.perf_counter() - t0) * 1e3)
        return med(tt)

    st0 = {g: step(g, xs[g], None) for g in nets}
    res["results"]["monitor_call_M4"] = time_fn(lambda: step("M4", xs["M4"], st0["M4"]), a.reps)
    res["results"]["monitor_call_M6_M7_and_U_stale"] = time_fn(lambda: step("M7", xs["M7"], st0["M7"]), a.reps)
    xf = dict(xs["M7"])
    xf["Vt"] = torch.randn(1, 1, 3072, device=dev)
    res["results"]["monitor_U_extra_fresh_step"] = time_fn(lambda: step("M7", xf, st0["M7"]), a.reps)

    # 3) per-episode loops
    def loop(kind, c, live):
        g = "M4" if kind == "M4" else "M7"
        st = None
        v0 = None
        for t in range(c):
            x = dict(xs[g])
            if kind != "M4":
                if t == 0:
                    v0 = encode() if live else x["V0"]
                x["V0"] = v0
                if kind == "M7":
                    x["Vt"] = (v0 if t == 0 else encode()) if live else x["Vt"]
                else:
                    x["Vt"] = v0                                   # M6 and the U stale stream
            prev = st
            st = step(g, x, st)
            if kind == "U" and t == c - 1:                          # one extra fresh step at the scoring call
                xf_ = dict(x)
                xf_["Vt"] = encode() if live else xf["Vt"]
                step(g, xf_, prev)

    rows = []
    for c in (13, 25):
        for kind in ("M4", "M6", "U", "M7"):
            for live in (False, True):
                r = time_fn(lambda: loop(kind, c, live), a.live_reps if live else a.reps)
                rows.append(dict(monitor=kind, c=c, setting="encoding live" if live else "features from cache",
                                 n_image_encodings=N_ENC[kind](c), **r))
                print(rows[-1], flush=True)
    enc_ms = res["results"]["encoder_one_call_two_images"]["median_ms"]
    for r in rows:
        r["sum_of_parts_ms"] = (next(x["median_ms"] for x in rows if x["monitor"] == r["monitor"] and x["c"] == r["c"]
                                     and x["setting"] == "features from cache")
                                + (r["n_image_encodings"] * enc_ms if r["setting"] == "encoding live" else 0.0))
    res["episode"] = rows
    Path(a.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out_json).write_text(json.dumps(res, indent=1))
    import pandas as pd
    pd.DataFrame(rows).to_csv(a.out_csv, index=False)
    print(json.dumps(res["results"], indent=1))
    print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    main()
