"""RQ3 evaluation: pick the grid configuration, write the per-episode score files, compute same-scene AUROC and contrasts.

  $COMP_PY -B complementarity/scripts/rq3_eval.py scores --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25
  $COMP_PY -B complementarity/scripts/rq3_eval.py report --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25 \
      --contrasts M4-M1,M1-stac_single,M1-actprobe_full --label secondary --out $COMP_WORK/out/03_rq3_novision
  $COMP_PY -B complementarity/scripts/rq3_eval.py swap --run main --group M7 --cutoffs 13,25 --out <dir>
  $COMP_PY -B complementarity/scripts/rq3_eval.py prune --run main     # delete weights of non-selected configurations
  $COMP_PY -B complementarity/scripts/rq3_eval.py aggdiag --run negctl_M4 --groups M4 --cutoffs 13 --out <dir>   # exploratory

Selection: for every (probe, group, cutoff, fold, training seed) the grid configuration with the lowest validation
loss (validation scenes only). The test score of an episode comes from the model whose test fold holds its scene.

Score files (one per probe, group and cutoff): <root>/scores/<run>/<probe>-<group>-c<c>.npz
  keys (N,)                episodes.csv key, episodes.csv row order (N = 3,000)
  test_fold (N,)           0..4
  seeds (S,)               training seeds (lstm: 0, 1, 2; lr: 0 only, deterministic)
  score (S, N)             score at cutoff c of every episode from its test-fold model (lstm: running max over calls
                           0..min(c, L)-1 of the per-call sigmoid; lr: probability from the summary of calls 0..c-1)
  score_allfolds (5, S, N) the same score from every fold's model (for calibration on validation parts)
  part (5, N)              role of each episode for each fold's model: 0 train, 1 val, 2 test
  percall_allfolds (5, S, N, c)  per-call scores, NaN beyond the episode's calls (lstm only)
  config (5, S), val_loss (5, S)  chosen grid configuration and its validation loss
and <probe>-<group>-c<c>.csv with columns key, test_fold, seed, score (the test scores in long form).
Evaluate one with comp.pairs: [dict(zip(keys, score[s])) for s in range(S)] -> CP.evaluate_new(..., c, tol=1e-6).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from comp import data as CD, pairs as CP, rq3_data as RD, rq3_train as RT

TOL = 1e-6


def strs(s):
    return [x for x in str(s).split(",") if x]


def ints(s):
    return [int(x) for x in strs(s)]


def models_dir(a, run=None) -> Path:
    return Path(a.root) / "runs" / (run or a.run) / "models"


def scores_path(a, probe, group, c, run=None) -> Path:
    return Path(a.root) / "scores" / (run or a.run) / f"{probe}-{group}-c{c}.npz"


@lru_cache(maxsize=2)
def dataset_keys(path: str) -> np.ndarray:
    with np.load(path, allow_pickle=False) as z:
        return z["keys"].astype(str)


# ----------------------------------------------------------------------------------------------------------------
def collect(a, probe, group, c, run=None) -> dict:
    md = models_dir(a, run)
    seeds = RT.probe_seeds(probe, ints(a.seeds))
    S, F_ = len(seeds), RD.N_FOLDS
    out = dict(config=np.empty((F_, S), dtype=object), val_loss=np.zeros((F_, S)), meta=[])
    keys = None
    ds_keys = dataset_keys(a.dataset or str(Path(a.root) / "dataset.npz"))
    for f in range(F_):
        for si, s in enumerate(seeds):
            cfg, meta, losses = RT.select_config(md, probe, group, c, f, s)
            mid = RT.model_id(probe, group, c, f, s, cfg)
            with np.load(md / f"{mid}.npz", allow_pickle=False) as z:
                zk = z["keys"].astype(str) if "keys" in z.files else ds_keys
                if "keys_sha" in z.files:
                    assert str(z["keys_sha"]) == RD.keys_sha(ds_keys), "model file and dataset differ in episode order"
                if keys is None:
                    keys = zk
                    N = len(keys)
                    out["part"] = np.zeros((F_, N), np.int8)
                    out["score_allfolds"] = np.zeros((F_, S, N))
                    if probe == "lstm":
                        out["percall_allfolds"] = np.zeros((F_, S, N, c), np.float32)
                assert np.array_equal(zk, keys)
                out["part"][f] = z["part"]
                if probe == "lstm":
                    pc = z["percall"]
                    out["percall_allfolds"][f, si] = pc
                    out["score_allfolds"][f, si] = RT.running_max_at(pc, c)
                else:
                    out["score_allfolds"][f, si] = z["score"]
            out["config"][f, si] = cfg
            out["val_loss"][f, si] = meta["val_loss"]
            all_m = [RT.read_meta(md / f"{RT.model_id(probe, group, c, f, s, k)}.npz") for k in RT.probe_configs(probe)]
            out["meta"].append(dict(fold=f, seed=s, chosen=cfg, chosen_val_loss=meta["val_loss"],
                                    val_losses=losses, train_time_s=[m["train_time_s"] for m in all_m],
                                    epochs_run=[m.get("epochs_run") for m in all_m],
                                    best_epoch=meta.get("best_epoch"), C=meta.get("C"),
                                    shuffle=meta.get("shuffle_labels"), n_params=meta.get("n_params")))
    tf = np.argmax(out["part"] == RD.PART_TEST, axis=0)
    assert np.all((out["part"] == RD.PART_TEST).sum(0) == 1), "every episode must be in exactly one test fold"
    out["score"] = out["score_allfolds"][tf, :, np.arange(len(keys))].T          # (S, N)
    out.update(keys=keys, test_fold=tf, seeds=np.array(seeds))
    return out


def write_scores(a, probe, group, c, run=None) -> dict:
    o = collect(a, probe, group, c, run)
    p = scores_path(a, probe, group, c, run)
    p.parent.mkdir(parents=True, exist_ok=True)
    arrs = {k: v for k, v in o.items() if k not in ("meta", "config")}
    arrs["config"] = o["config"].astype(str)
    np.savez(p.with_name(f".{p.stem}.tmp.npz"), **arrs)
    p.with_name(f".{p.stem}.tmp.npz").replace(p)
    rows = [dict(key=k, test_fold=int(f), seed=int(s), score=float(o["score"][si, i]))
            for si, s in enumerate(o["seeds"]) for i, (k, f) in enumerate(zip(o["keys"], o["test_fold"]))]
    pd.DataFrame(rows).to_csv(p.with_suffix(".csv"), index=False)
    (p.with_suffix(".meta.json")).write_text(json.dumps(o["meta"], indent=1))
    return o


def load_scores(a, probe, group, c, run=None) -> list:
    """[ {key: score} per seed ] from the score file."""
    with np.load(scores_path(a, probe, group, c, run), allow_pickle=False) as z:
        keys = z["keys"].astype(str)
        return [dict(zip(keys, z["score"][s].tolist())) for s in range(len(z["seeds"]))]


def cmd_scores(a):
    for c in ints(a.cutoffs):
        for g in strs(a.groups):
            for probe in strs(a.probes):
                o = write_scores(a, probe, g, c)
                print(f"{a.run} {probe} {g} c={c}: configs {dict(zip(*np.unique(o['config'], return_counts=True)))}")


# ----------------------------------------------------------------------------------------------------------------
def resolve(a, name, probe, c, run=None):
    """A group name (M1..M7) -> our score dicts (tol 1e-6); otherwise a comp.data detector name."""
    if name in RD.GROUPS:
        return load_scores(a, probe, name, c, run), TOL
    return name, None


def cmd_report(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, crow, trow, grow, timerow = [], [], [], [], []
    for c in ints(a.cutoffs):
        P = CP.build_pairs(c)
        for probe in strs(a.probes):
            for g in strs(a.groups):
                o = write_scores(a, probe, g, c)
                sc = [dict(zip(o["keys"], o["score"][s].tolist())) for s in range(len(o["seeds"]))]
                st = CP.evaluate(sc, P, TOL)
                rows.append(dict(run=a.run, label=a.label, probe=probe, group=g, c=c, n_seeds=len(sc), **st.row()))
                pt = CP.per_task(st.values, P)
                M = CP.pair_value_matrix(sc, P, TOL)          # per-seed pair values (seed spread per task)
                for r in pt.itertuples():
                    m = P.task == r.task
                    trow.append(dict(run=a.run, probe=probe, group=g, c=c, task=r.task, n_pairs=r.n_pairs,
                                     n_cells=r.n_cells, auroc_seed_mean=r.share,
                                     **{f"seed{i}": float(M[i, m].mean()) for i in range(M.shape[0])}))
                chosen = o["config"].astype(str) if probe == "lstm" else np.array([f"C={m['C']:g}" for m in o["meta"]])
                cfgs, cnt = np.unique(chosen, return_counts=True)
                for k, n in zip(cfgs, cnt):
                    grow.append(dict(run=a.run, probe=probe, group=g, c=c, config=k, n_chosen=int(n),
                                     n_models=int(o["config"].size)))
                tt = [t for m in o["meta"] for t in m["train_time_s"]]
                ep = [e for m in o["meta"] for e in m["epochs_run"] if e is not None]
                be = [m["best_epoch"] for m in o["meta"] if m["best_epoch"] is not None]
                timerow.append(dict(run=a.run, probe=probe, group=g, c=c, n_models_trained=len(tt),
                                    train_time_s_median=float(np.median(tt)), train_time_s_max=float(np.max(tt)),
                                    train_time_s_total=float(np.sum(tt)),
                                    epochs_run_median=float(np.median(ep)) if ep else None,
                                    best_epoch_median_chosen=float(np.median(be)) if be else None,
                                    n_params=o["meta"][0]["n_params"]))
            for con in strs(a.contrasts):
                ga, gb = con.split("-", 1)
                if ga not in strs(a.groups) or (gb in RD.GROUPS and gb not in strs(a.groups)):
                    continue
                sa, ta = resolve(a, ga, probe, c)
                sb, tb = resolve(a, gb, probe, c)
                d = CP.difference(sa, sb, P, tol_a=ta, tol_b=tb)
                crow.append(dict(run=a.run, label=a.label, probe=probe, contrast=f"{ga} - {gb}", c=c, **d.row()))
        if a.reference:
            for det in strs(a.reference):
                st = CP.evaluate(det, P)
                rows.append(dict(run="reference", label="RQ1 detector", probe="-", group=det, c=c,
                                 n_seeds=len(st.per_seed) if st.per_seed else 1, **st.row()))
    sfx = a.run
    pd.DataFrame(rows).to_csv(out / f"auroc_{sfx}.csv", index=False)
    if crow:
        pd.DataFrame(crow).to_csv(out / f"contrasts_{sfx}.csv", index=False)
    pd.DataFrame(trow).to_csv(out / f"per_task_{sfx}.csv", index=False)
    pd.DataFrame(grow).to_csv(out / f"grid_choice_{sfx}.csv", index=False)
    pd.DataFrame(timerow).to_csv(out / f"train_time_{sfx}.csv", index=False)
    cols = ["probe", "group", "c", "point", "init_lo", "init_hi", "task_lo", "task_hi", "sd_seeds", "n_pairs"]
    print(pd.DataFrame(rows)[[x for x in cols if x in pd.DataFrame(rows)]].to_string())
    if crow:
        print(pd.DataFrame(crow)[["probe", "contrast", "c", "point", "init_lo", "init_hi"]].to_string())


# ----------------------------------------------------------------------------------------------------------------
def cmd_swap(a):
    """Change of same-scene AUROC when Vt is swapped (swapped minus original, same model, same pairs)."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sd = Path(a.root) / "runs" / a.run / "swap"
    rows, rep_rows = [], []
    for c in ints(a.cutoffs):
        P = CP.build_pairs(c)
        with np.load(sd / f"{a.probe}-{a.group}-c{c}-orig.npz", allow_pickle=False) as z:
            keys = z["keys"].astype(str)
            orig = [dict(zip(keys, s.tolist())) for s in z["score"]]
        # consistency: the re-scored original must equal the stored test scores
        ref = load_scores(a, a.probe, a.group, c)
        mx = max(abs(orig[s][k] - ref[s][k]) for s in range(len(ref)) for k in set(P.f_key) | set(P.s_key))
        Mo = CP.pair_value_matrix(orig, P, TOL).mean(0)
        deltas, n_none = [], []
        r = 0
        while (sd / f"{a.probe}-{a.group}-c{c}-r{r:02d}.npz").exists():
            with np.load(sd / f"{a.probe}-{a.group}-c{c}-r{r:02d}.npz", allow_pickle=False) as z:
                sw = [dict(zip(keys, s.tolist())) for s in z["score"]]
                n_none.append(int(z["n_without_donor"]))
            Ms = CP.pair_value_matrix(sw, P, TOL).mean(0)
            deltas.append(Ms - Mo)
            rep_rows.append(dict(c=c, repeat=r, delta_point=float((Ms - Mo).mean()),
                                 auroc_swapped=float(Ms.mean()), n_without_donor=n_none[-1]))
            r += 1
        if not deltas:
            sys.exit("no swap repeats found")
        D = np.mean(deltas, axis=0)
        st = CP.bootstrap(D, P)
        rows.append(dict(run=a.run, probe=a.probe, group=a.group, c=c, n_repeats=len(deltas),
                         auroc_original=float(Mo.mean()), orig_vs_stored_maxdiff=mx,
                         delta_sd_over_repeats=float(np.std([x.mean() for x in deltas], ddof=1)) if len(deltas) > 1
                         else None, max_receivers_without_donor=max(n_none), **st.row("delta_")))
    pd.DataFrame(rows).to_csv(out / f"swap_{a.run}_{a.probe}_{a.group}.csv", index=False)
    pd.DataFrame(rep_rows).to_csv(out / f"swap_{a.run}_{a.probe}_{a.group}_repeats.csv", index=False)
    print(pd.DataFrame(rows).to_string())


def cmd_aggdiag(a):
    """EXPLORATORY: same-scene AUROC of other per-episode aggregations of the same per-call test scores (LSTM).
    The pre-registered score is the running maximum; the others only help to explain a result."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in ints(a.cutoffs):
        P = CP.build_pairs(c)
        for g in strs(a.groups):
            with np.load(scores_path(a, "lstm", g, c), allow_pickle=False) as z:
                keys = z["keys"].astype(str)
                tf = z["test_fold"]
                pc = z["percall_allfolds"][tf, :, np.arange(len(keys))].transpose(1, 0, 2)    # (S, N, c)
            aggs = {"max (pre-registered)": np.nanmax(pc, -1), "mean": np.nanmean(pc, -1), "first call": pc[..., 0],
                    "call c-1": pc[..., c - 1], "max over calls 1..c-1": np.nanmax(pc[..., 1:], -1),
                    "sd over calls": np.nanstd(pc, -1)}
            for name, sc in aggs.items():
                if not np.isfinite(sc[:, np.isin(keys, np.concatenate([P.f_key, P.s_key]))]).all():
                    continue
                st = CP.evaluate([dict(zip(keys, s.tolist())) for s in sc], P, TOL)
                rows.append(dict(run=a.run, label="exploratory", group=g, c=c, aggregation=name, **st.row()))
    pd.DataFrame(rows).to_csv(out / f"aggdiag_{a.run}.csv", index=False)
    print(pd.DataFrame(rows)[["group", "c", "aggregation", "point", "init_lo", "init_hi", "seed0", "seed1",
                              "seed2"]].to_string())


def cmd_prune(a):
    """Delete the weight files (.pt / .pkl) of grid configurations that were not selected."""
    md = models_dir(a)
    keep, n_del, freed = set(), 0, 0
    for p in md.glob("*.npz"):
        m = RT.read_meta(p)
        try:
            cfg, _, _ = RT.select_config(md, m["probe"], m["group"], m["c"], m["fold"], m["seed"])
        except FileNotFoundError:
            keep.add(p.stem)          # grid incomplete: keep everything
            continue
        if cfg == m["cfg"]:
            keep.add(p.stem)
    for ext in ("pt", "pkl"):
        for w in md.glob(f"*.{ext}"):
            if w.stem not in keep:
                freed += w.stat().st_size
                w.unlink()
                n_del += 1
    print(f"deleted {n_del} weight files ({freed / 1e6:.0f} MB); kept {len(keep)} models")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scores", "report", "swap", "prune", "aggdiag"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--dataset", default=None, help="default <root>/dataset.npz")
    ap.add_argument("--run", default="main")
    ap.add_argument("--groups", default="M1,M2,M4")
    ap.add_argument("--group", default="M7")
    ap.add_argument("--probes", default="lstm,lr")
    ap.add_argument("--probe", default="lstm")
    ap.add_argument("--cutoffs", default="13,25")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--contrasts", default="")
    ap.add_argument("--reference", default="stac_single,actprobe_full,safe_lstm")
    ap.add_argument("--label", default="secondary")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    a.root = a.root or str(RD.default_root())
    {"scores": cmd_scores, "report": cmd_report, "swap": cmd_swap, "prune": cmd_prune,
     "aggdiag": cmd_aggdiag}[a.cmd](a)


if __name__ == "__main__":
    main()
