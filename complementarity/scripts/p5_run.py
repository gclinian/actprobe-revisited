"""X3-prep (EXPLORATORY, addendum C): show that the phase-1 RQ3 trainer runs unchanged on the pi0.5 data set, and train
ONE smoke-test model. No test-scene score is computed or read here.

The replication itself needs no wrapper: scripts/rq3_run.py takes --root, --dataset, --vis and --cutoffs, and nothing on
its training path uses rq3_data.T_MAX or rq3_data.CUTOFFS (the sequence length comes from the data set; see
docs/experiments/08_second_policy/data.md for the exact commands). This script only checks that path and times it.

  source complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<i>                                   # from tools/gpu_status.sh
  $COMP_PY -B complementarity/scripts/p5_run.py check               # data path of rq3_run.do_train_worker, all groups
  $COMP_PY -B complementarity/scripts/p5_run.py smoke               # M7, fold 0, seed 0, c' = 26, lr 1e-3, wd 1e-4
  $COMP_PY -B complementarity/scripts/p5_run.py estimate            # time of the full replication from the smoke run

check     loads the data exactly as rq3_run.do_train_worker does (rq3_data.load_dataset, mmap_vis=False; DevData on the
          device; rq3_data.make_split for the five folds), and for M4, M6, M7 and c' = 26, 50, 25, 49 builds the LSTM
          inputs (DevData.inputs), the standardisation statistics (training scenes only) and the logistic-regression
          summaries, and checks shapes, finiteness, the hidden test labels and the M6 / M7 architecture identity.
smoke     rq3_train.fit_lstm for one grid configuration; reports validation loss, epochs, time and peak GPU memory.
          The model is NOT scored on any episode and is not saved.
Outputs: $COMP_WORK/out/08_second_policy/trainer_check.json, smoke_model.json, replication_estimate.json.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[_v] = "4"

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import p5_data as PD  # noqa: E402
from comp import rq3_data as RD  # noqa: E402
from comp import rq3_train as RT  # noqa: E402

OUT = Path(os.environ["COMP_WORK"]) / "out/08_second_policy"
GROUPS = ("M4", "M6", "M7")
SMOKE = dict(group="M7", fold=0, seed=0, c=26, cfg="lr0.001_wd0.0001")


def dump(name, res):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def device():
    import torch
    if torch.cuda.is_available():
        assert os.environ.get("CUDA_VISIBLE_DEVICES"), "set CUDA_VISIBLE_DEVICES (tools/gpu_status.sh)"
        return "cuda"
    return "cpu"


def cmd_check(a):
    import torch
    from comp.rq3_models import assert_m6_m7_identical

    RT.setup_torch(1)
    dev = device()
    d = RD.load_dataset(PD.dataset_path(), PD.vis_path(), mmap_vis=False)
    dd = RT.DevData(d, dev, True)
    res = dict(device=dev, N=d.N, T=dd.T, n_tasks=d.n_tasks, A=list(d.A.shape), P=list(d.P.shape), V=list(d.V.shape),
               rq3_data_T_MAX=RD.T_MAX, rq3_data_CUTOFFS=list(RD.CUTOFFS),
               m6_m7_identical=assert_m6_m7_identical(d.n_tasks), groups={})
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    res["splits"] = {f: dict(train=len(s.train), val=len(s.val), test=len(s.test), train_cells=len(s.train_cells),
                             val_cells=len(s.val_cells), test_cells=len(s.test_cells)) for f, s in splits.items()}
    sp = splits[0]
    y = RD.fit_labels(d, sp)
    res["test_labels_hidden"] = bool(np.isnan(y[sp.test]).all() and np.isfinite(y[sp.train]).all()
                                     and np.isfinite(y[sp.val]).all())
    ys = RD.fit_labels(d, sp, shuffle=True, seed=0)
    res["shuffle_keeps_task_rates"] = bool(all(np.nansum(ys[d.task_id == t]) == np.nansum(y[d.task_id == t])
                                               for t in range(d.n_tasks)))
    for g in GROUPS:
        slots = RD.GROUPS[g]
        for c in PD.CUTOFFS:
            ii = torch.as_tensor(sp.train[:64], device=dev)
            x, sh, m = dd.inputs(slots, ii, c)
            st = RT.slot_stats(dd, slots, sp.train, c)
            f = RD.summary_features(d, g, c, sp.train[:64])
            res["groups"][f"{g}-c{c}"] = dict(
                slots={k: list(v.shape) for k, v in x.items()}, shared=list(sh.shape), mask=list(m.shape),
                valid_calls_first64=int(m.sum()), time_input_last=float(sh[0, -1, -1]),
                expected_time_input_last=(c - 1) / 50.0, inputs_finite=bool(all(torch.isfinite(v.float()).all() for v in x.values())),
                stats_finite=bool(all(np.isfinite(mu).all() and np.isfinite(sd).all() for mu, sd in st.values())),
                lr_summary={k: list(v.shape) for k, v in f.items()},
                vt_differs_from_v0=bool(g != "M7" or not torch.equal(x["Vt"][:, 1:], x["V0"][:, 1:])),
                m6_vt_is_v0=bool(g != "M6" or torch.equal(x["Vt"], x["V0"])))
    ok = res["test_labels_hidden"] and res["shuffle_keeps_task_rates"] and all(
        v["inputs_finite"] and v["stats_finite"] and v["vt_differs_from_v0"] and v["m6_vt_is_v0"]
        and abs(v["time_input_last"] - v["expected_time_input_last"]) < 1e-6 for v in res["groups"].values())
    res["pass"] = bool(ok and dd.T == PD.T_MAX)
    dump("trainer_check.json", res)


def cmd_smoke(a):
    import torch

    RT.setup_torch(1)
    dev = device()
    d = RD.load_dataset(PD.dataset_path(), PD.vis_path(), mmap_vis=False)
    t0 = time.time()
    dd = RT.DevData(d, dev, True)
    sp = RD.make_split(d, SMOKE["fold"])
    y = RD.fit_labels(d, sp)
    g = {x["cfg"]: x for x in RT.grid_configs()}[SMOKE["cfg"]]
    if dev == "cuda":
        torch.cuda.reset_peak_memory_stats()
    model, info = RT.fit_lstm(dd, d, sp, y, SMOKE["group"], SMOKE["c"], g["lr"], g["wd"], SMOKE["seed"])
    res = dict(SMOKE, device=dev, gpu=torch.cuda.get_device_name(0) if dev == "cuda" else None,
               val_loss=info["val_loss"], best_epoch=info["best_epoch"], epochs_run=info["epochs_run"],
               train_time_s=info["train_time_s"], sec_per_epoch=info["train_time_s"] / info["epochs_run"],
               n_params=info["n_params"], n_train=len(sp.train), n_val=len(sp.val),
               train_loss_history=[h[0] for h in info["history"]], val_loss_history=[h[1] for h in info["history"]],
               peak_gpu_mem_mib=(torch.cuda.max_memory_allocated() / 2 ** 20) if dev == "cuda" else None,
               wall_incl_data_to_device_s=time.time() - t0,
               note="no episode was scored; the model was discarded")
    dump("smoke_model.json", res)


def cmd_estimate(a):
    """Model-seconds of the full replication from the smoke model's seconds per epoch.
    Scaling (assumptions, not measurements): time per epoch proportional to the cutoff (LSTM steps); M4 / M7 time per
    epoch ratio and epochs per model from the phase-1 SmolVLA medians (results/03_rq3_*/train_time_*.csv)."""
    sm = json.loads((OUT / "smoke_model.json").read_text())
    spe = sm["sec_per_epoch"]
    # phase-1 medians (lstm, run main): seconds per model / epochs run
    p1 = {("M4", 13): (2.510, 20.0), ("M4", 25): (3.437, 20.0), ("M6", 13): (1.209, 12.0), ("M6", 25): (1.749, 12.0),
          ("M7", 13): (1.780, 12.0), ("M7", 25): (2.911, 12.0)}
    per_ep = {k: v[0] / v[1] for k, v in p1.items()}
    ratio = {g: np.mean([per_ep[(g, c)] / per_ep[("M7", c)] for c in (13, 25)]) for g in GROUPS}
    epochs = {g: np.mean([p1[(g, c)][1] for c in (13, 25)]) for g in GROUPS}
    jobs = []
    for c in PD.CUTOFFS:
        for g in GROUPS:
            jobs.append(dict(run="main", group=g, c=c, n=5 * 3 * 4))
    for g in ("M6", "M7"):
        jobs.append(dict(run="negctl", group=g, c=26, n=5 * 3 * 4))
    tot = tot_worst = 0.0
    for j in jobs:
        t_ep = spe * ratio[j["group"]] * j["c"] / SMOKE["c"]
        j["sec_per_model"] = t_ep * epochs[j["group"]]
        j["sec_per_model_worst_100_epochs"] = t_ep * 100
        tot += j["n"] * j["sec_per_model"]
        tot_worst += j["n"] * j["sec_per_model_worst_100_epochs"]
    n_lstm = sum(j["n"] for j in jobs)
    n_lr = len(GROUPS) * 5 * len(PD.CUTOFFS)
    lr_s = 25.0 * n_lr * 0.5      # phase-1 LR fits took about 20-33 s each with 2,400 training+val episodes; half here
    res = dict(smoke_sec_per_epoch=spe, smoke_epochs_run=sm["epochs_run"], group_time_ratio_vs_M7=ratio,
               epochs_assumed=epochs, n_lstm_models=n_lstm, n_lr_models=n_lr,
               lstm_model_hours_typical=tot / 3600, lstm_model_hours_worst=tot_worst / 3600,
               lr_cpu_hours=lr_s / 3600,
               wall_hours_typical_4_workers=(tot / 4 + lr_s) / 3600, wall_hours_worst_4_workers=(tot_worst / 4 + lr_s) / 3600,
               jobs=jobs,
               note="estimate: time per epoch scaled by cutoff / 26 and by the phase-1 group ratio; epochs = phase-1 "
                    "medians (M4 20, M6 and M7 12); worst = every model runs 100 epochs; 4 workers share one GPU")
    dump("replication_estimate.json", res)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "smoke", "estimate"])
    a = ap.parse_args()
    {"check": cmd_check, "smoke": cmd_smoke, "estimate": cmd_estimate}[a.cmd](a)


if __name__ == "__main__":
    main()
