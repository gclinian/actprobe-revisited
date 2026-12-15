"""RQ3 evaluation: pick the grid configuration, write the per-episode score files, compute same-scene AUROC and contrasts.

  $COMP_PY -B complementarity/scripts/rq3_eval.py scores --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25
  $COMP_PY -B complementarity/scripts/rq3_eval.py report --run main --groups M1,M2,M4 --probes lstm,lr --cutoffs 13,25 \
      --contrasts M4-M1,M1-stac_single,M1-actprobe_full --label secondary --out $COMP_WORK/out/03_rq3_novision
  $COMP_PY -B complementarity/scripts/rq3_eval.py swap --run main --group M7 --cutoffs 13,25 --out <dir>
  $COMP_PY -B complementarity/scripts/rq3_eval.py prune --run main     # delete weights of non-selected configurations
  $COMP_PY -B complementarity/scripts/rq3_eval.py aggdiag --run negctl_M4 --groups M4 --cutoffs 13 --out <dir>   # exploratory
  $COMP_PY -B complementarity/scripts/rq3_eval.py vision --run main --probes lstm,lr --cutoffs 13,25 --contrasts M7-M6,M5-M1,M4-M1 --out <dir>
  $COMP_PY -B complementarity/scripts/rq3_eval.py negsummary --runs negctl_M6M7,negctl_M6M7_extra --out <dir>
  $COMP_PY -B complementarity/scripts/rq3_eval.py vision --run negctl_M6M7 --probes lstm --cutoffs 13 --contrasts M7-M6 \
      --out <dir>     # seed-paired shuffled M7 - M6 (new files delta_vision*_negctl_M6M7.csv)
  $COMP_PY -B complementarity/scripts/rq3_eval.py explore --run main --cutoffs 13,25 --out <dir>       # exploratory
  $COMP_PY -B complementarity/scripts/rq3_eval.py cost --run main --encoder-json <enc.json> --monitor-json <mon.json> --out <dir>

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
        deltas, n_none, n_none_pairs = [], [], []
        kix = {k: i for i, k in enumerate(keys)}
        pair_idx = np.array(sorted({kix[k] for k in set(P.f_key) | set(P.s_key)}))
        r = 0
        while (sd / f"{a.probe}-{a.group}-c{c}-r{r:02d}.npz").exists():
            with np.load(sd / f"{a.probe}-{a.group}-c{c}-r{r:02d}.npz", allow_pickle=False) as z:
                sw = [dict(zip(keys, s.tolist())) for s in z["score"]]
                n_none.append(int(z["n_without_donor"]))
                n_none_pairs.append(int((z["donor"][pair_idx] == pair_idx).sum()))
            Ms = CP.pair_value_matrix(sw, P, TOL).mean(0)
            deltas.append(Ms - Mo)
            rep_rows.append(dict(c=c, repeat=r, delta_point=float((Ms - Mo).mean()),
                                 auroc_swapped=float(Ms.mean()), n_without_donor=n_none[-1],
                                 n_paired_receivers=len(pair_idx), n_paired_without_donor=n_none_pairs[-1],
                                 max_abs_score_change=float(max(abs(sw[si][k] - orig[si][k]) for si in range(len(sw))
                                                               for k in keys[pair_idx]))))
            r += 1
        if not deltas:
            sys.exit("no swap repeats found")
        D = np.mean(deltas, axis=0)
        st = CP.bootstrap(D, P)
        rows.append(dict(run=a.run, probe=a.probe, group=a.group, c=c, n_repeats=len(deltas),
                         auroc_original=float(Mo.mean()), orig_vs_stored_maxdiff=mx,
                         delta_sd_over_repeats=float(np.std([x.mean() for x in deltas], ddof=1)) if len(deltas) > 1
                         else None, max_receivers_without_donor=max(n_none), n_paired_receivers=len(pair_idx),
                         max_paired_receivers_without_donor=max(n_none_pairs),
                         mean_paired_receivers_without_donor=float(np.mean(n_none_pairs)),
                         n_repeats_delta_below_0=int(sum(x.mean() < 0 for x in deltas)),
                         **st.row("delta_")))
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

# ----------------------------------------------------------------------------------------------------------------
DELTA = 0.03          # practical threshold delta of pre-registration section 7 (AUROC, 0-1 scale)


def verdict_rule7(lo: float, hi: float, checks_pass: bool | None, delta: float = DELTA) -> str:
    """Pre-registration section 7, applied mechanically to a 95 % [init] interval.
    checks_pass None = not all checks are known yet (the 'limited gain' row then becomes conditional)."""
    if checks_pass is False:
        return "not judged (a check failed)"
    if lo > 0:
        return "supports an improvement (lower end > 0)"
    if lo <= 0 <= hi and hi >= delta:
        return "insufficient evidence (interval contains 0, upper end >= delta)"
    if hi < delta:
        if checks_pass:
            return "limited gain (< delta)"
        return "limited gain (< delta) IF all checks pass (pending)"
    return "no rule matches"


def _seed_list(a, probe, g, c, run=None):
    return load_scores(a, probe, g, c, run)


def cmd_vision(a):
    """Delta-Vision = AUROC(M7) - AUROC(M6) for every probe and cutoff (primary: lstm, c = 13), with the section 7
    reading, seed-paired differences, per-task differences and the direction summary for the robustness check.
    Also M5 - M1, M4 - M1 per task (secondary). Score files must exist (run 'report' first)."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, trows = [], []
    for c in ints(a.cutoffs):
        P = CP.build_pairs(c)
        for probe in strs(a.probes):
            for con in strs(a.contrasts):
                ga, gb = con.split("-", 1)
                A_ = _seed_list(a, probe, ga, c)
                B_ = _seed_list(a, probe, gb, c)
                d = CP.difference(A_, B_, P, tol_a=TOL, tol_b=TOL)
                MA, MB = CP.pair_value_matrix(A_, P, TOL), CP.pair_value_matrix(B_, P, TOL)
                # the primary comparison exists only for the real-label run; on a shuffled-label run the same
                # contrast is a negative-control check (seed-paired row of the negative-control table)
                primary = (con == "M7-M6" and probe == "lstm" and c == 13 and a.run == "main")
                negctl = a.run.startswith("negctl")
                r = dict(run=a.run, contrast=f"{ga} - {gb}", probe=probe, c=c,
                         role="PRIMARY" if primary else ("negative control" if negctl else "secondary"), **d.row())
                # seed-paired: seed s of A minus seed s of B (same init seed for every group, see rq3_train.seed_int)
                if MA.shape[0] == MB.shape[0] and MA.shape[0] > 1:
                    for i in range(MA.shape[0]):
                        r[f"paired_seed{i}"] = float((MA[i] - MB[i]).mean())
                r["auroc_a"] = float(MA.mean())
                r["auroc_b"] = float(MB.mean())
                r["rule7_reading"] = "-" if negctl else verdict_rule7(d.lo("init"), d.hi("init"), None)
                r["rule7_applies"] = ("yes (primary)" if primary else
                                      "no (shuffled labels: negative control, not a comparison)" if negctl else
                                      "no (secondary; reading shown for orientation)")
                rows.append(r)
                diff = MA.mean(0) - MB.mean(0)
                pt = CP.per_task(diff, P)
                for t in pt.itertuples():
                    m = P.task == t.task
                    tr = dict(contrast=f"{ga} - {gb}", probe=probe, c=c, task=t.task, n_pairs=t.n_pairs,
                              n_cells=t.n_cells, delta=t.share, auroc_a=float(MA.mean(0)[m].mean()),
                              auroc_b=float(MB.mean(0)[m].mean()))
                    if MA.shape[0] == MB.shape[0] and MA.shape[0] > 1:
                        for i in range(MA.shape[0]):
                            tr[f"paired_seed{i}"] = float((MA[i] - MB[i])[m].mean())
                    trows.append(tr)
    df, dt = pd.DataFrame(rows), pd.DataFrame(trows)
    df.to_csv(out / f"delta_vision_{a.run}.csv", index=False)
    dt.to_csv(out / f"delta_vision_per_task_{a.run}.csv", index=False)
    # direction summary (robustness, pre-registration section 6)
    drows = []
    for (con, probe, c), g in dt.groupby(["contrast", "probe", "c"]):
        r0 = df[(df.contrast == con) & (df.probe == probe) & (df.c == c)].iloc[0]
        seeds = [r0[k] for k in r0.index if k.startswith("paired_seed") and pd.notna(r0[k])]
        drows.append(dict(contrast=con, probe=probe, c=c, point=r0["point"], sign_point=int(np.sign(r0["point"])),
                          n_seeds_pos=int(sum(x > 0 for x in seeds)), n_seeds_neg=int(sum(x < 0 for x in seeds)),
                          n_seeds_zero=int(sum(x == 0 for x in seeds)),
                          n_tasks_pos=int((g.delta > 0).sum()), n_tasks_neg=int((g.delta < 0).sum()),
                          n_tasks_zero=int((g.delta == 0).sum()),
                          pairs_in_pos_tasks=int(g.n_pairs[g.delta > 0].sum()),
                          pairs_in_neg_tasks=int(g.n_pairs[g.delta < 0].sum())))
    pd.DataFrame(drows).to_csv(out / f"delta_vision_directions_{a.run}.csv", index=False)
    print(df[["contrast", "probe", "c", "role", "point", "init_lo", "init_hi", "init_lo_975", "init_hi_975", "task_lo",
              "task_hi", "rule7_reading"]].to_string())
    print(pd.DataFrame(drows).to_string())


def cmd_negsummary(a):
    """Negative control (pre-registration section 6 and change log 1) from the report files of the shuffled runs:
    (i) original criterion: 95 % [init] interval contains 0.5; (ii) amended: lower end not above 0.5;
    (iii) shuffled M7 - M6 interval contains 0."""
    out = Path(a.out)
    rows = []
    for run in strs(a.runs):
        au = pd.read_csv(out / f"auroc_{run}.csv")
        co = pd.read_csv(out / f"contrasts_{run}.csv") if (out / f"contrasts_{run}.csv").exists() else None
        for r in au.itertuples():
            rows.append(dict(run=run, item=f"{r.group} shuffled", c=r.c, point=r.point, init_lo=r.init_lo,
                             init_hi=r.init_hi, task_lo=r.task_lo, task_hi=r.task_hi, n_seeds=r.n_seeds,
                             crit_original_contains_05=bool(r.init_lo <= 0.5 <= r.init_hi),
                             crit_amended_lo_not_above_05=bool(r.init_lo <= 0.5),
                             clearly_above_05=bool(r.init_lo > 0.5)))
        if co is not None:
            for r in co.itertuples():
                rows.append(dict(run=run, item=f"{r.contrast} (shuffled)", c=r.c, point=r.point, init_lo=r.init_lo,
                                 init_hi=r.init_hi, task_lo=r.task_lo, task_hi=r.task_hi,
                                 crit_diff_contains_0=bool(r.init_lo <= 0 <= r.init_hi),
                                 clearly_above_0=bool(r.init_lo > 0)))
    df = pd.DataFrame(rows)
    df.to_csv(out / "negctl_summary.csv", index=False)
    print(df.to_string())
    # pairing: shuffled M6 and M7 of one (fold, seed) must have been fitted on the SAME shuffled labels
    prow = []
    for run in strs(a.runs):
        md = models_dir(a, run)
        metas = {}
        for p in md.glob("lstm-M[67]-*.npz"):
            m = RT.read_meta(p)
            metas.setdefault((m["fold"], m["seed"]), {}).setdefault(m["group"], set()).add(m.get("y_fit_sha"))
        n_same = sum(1 for v in metas.values() if len(v.get("M6", set()) | v.get("M7", set())) == 1
                     and None not in v.get("M6", {None}) and v.get("M6") == v.get("M7"))
        shas = {k: next(iter(v.get("M6", {None}))) for k, v in metas.items()}
        prow.append(dict(run=run, n_fold_seed=len(metas), n_fold_seed_same_labels_M6_M7=n_same,
                         n_distinct_label_sets=len(set(shas.values())),
                         all_shuffled=all(RT.read_meta(p)["shuffle_labels"] for p in md.glob("lstm-*.npz"))))
    pd.DataFrame(prow).to_csv(out / "negctl_pairing.csv", index=False)
    print(pd.DataFrame(prow).to_string())


def chunk_variability(d: RD.Data, c: int, standardise: bool) -> np.ndarray:
    """EXPLORATORY training-free score: sum over the 350 action-chunk dimensions of the standard deviation (ddof 0)
    of the EXECUTED chunk A over calls 0..min(L, c)-1. standardise=True first divides every dimension by its sd
    over all valid calls (t < min(L, c)) of all 3,000 episodes (label-free statistics, includes test episodes)."""
    A = np.asarray(d.A, np.float64)[:, :c]
    n = np.minimum(d.L, c)
    m = (np.arange(A.shape[1])[None, :] < n[:, None])[..., None]
    if standardise:
        tot = m.sum()
        mu = (A * m).sum((0, 1)) / tot
        sd = np.sqrt(np.maximum(((A - mu) ** 2 * m).sum((0, 1)) / tot, 0))
        A = (A - mu) / np.maximum(sd, 1e-6)
    mean = (A * m).sum(1) / n[:, None]
    var = (((A - mean[:, None, :]) ** 2) * m).sum(1) / n[:, None]
    return np.sqrt(var).sum(1)


def cmd_explore(a):
    """EXPLORATORY (decided after seeing data; never used for a verdict):
    (a) mean-over-calls instead of running max for M6 and M7 (LSTM), and M7 - M6 under it;
    (b) training-free action-chunk variability over the first c calls (and its negative) as a failure score,
        against STAC-Single."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in ints(a.cutoffs):
        P = CP.build_pairs(c)
        mean_sc = {}
        for g in ("M6", "M7"):
            with np.load(scores_path(a, "lstm", g, c), allow_pickle=False) as z:
                keys = z["keys"].astype(str)
                tf = z["test_fold"]
                pc = z["percall_allfolds"][tf, :, np.arange(len(keys))].transpose(1, 0, 2)
            mean_sc[g] = [dict(zip(keys, s.tolist())) for s in np.nanmean(pc, -1)]
            st = CP.evaluate(mean_sc[g], P, TOL)
            rows.append(dict(analysis="a_mean_over_calls", item=f"{g} lstm mean over calls", c=c, **st.row()))
        st = CP.difference(mean_sc["M7"], mean_sc["M6"], P, tol_a=TOL, tol_b=TOL)
        rows.append(dict(analysis="a_mean_over_calls", item="M7 - M6 lstm mean over calls", c=c, **st.row()))
        d = RD.load_dataset(Path(a.root) / "dataset.npz")
        for std in (False, True):
            v = chunk_variability(d, c, std)
            nm = "chunk variability" + (" (standardised)" if std else " (raw env space)")
            sc = dict(zip(d.keys, v.tolist()))
            neg = dict(zip(d.keys, (-v).tolist()))
            rows.append(dict(analysis="b_chunk_variability", item=nm, c=c, **CP.evaluate(sc, P, 0.0).row()))
            rows.append(dict(analysis="b_chunk_variability", item="minus " + nm, c=c, **CP.evaluate(neg, P, 0.0).row()))
            rows.append(dict(analysis="b_chunk_variability", item=f"(minus {nm}) - STAC-Single", c=c,
                             **CP.difference(neg, "stac_single", P, tol_a=0.0).row()))
        rows.append(dict(analysis="reference", item="STAC-Single", c=c, **CP.evaluate("stac_single", P).row()))
    df = pd.DataFrame(rows)
    df.insert(0, "label", "EXPLORATORY (after seeing data)")
    df.to_csv(out / "exploratory.csv", index=False)
    print(df[["analysis", "item", "c", "point", "init_lo", "init_hi", "task_lo", "task_hi"]].to_string())


def cmd_cost(a):
    """Per-call latency of continued vision (encoder + monitor) next to the measured benefit.
    Encoder: one call = two images (agent + wrist), median ms; monitor: one call, batch 1, median ms (GPU)."""
    out = Path(a.out)
    enc = json.loads(Path(a.encoder_json).read_text())
    mon = json.loads(Path(a.monitor_json).read_text())
    mg = {(r["group"], r["device"]): r for r in mon["results"]}
    e_ms = float(enc["latency_ms_median"])
    dv = pd.read_csv(out / f"delta_vision_{a.run}.csv")
    au = pd.read_csv(out / f"auroc_{a.run}.csv")
    rows = []
    for g, enc_calls in (("M4", 0), ("M6", 1), ("M7", 25)):
        # M6 and M7 are the same network (identical slots, dimensions and parameter count; rq3_models
        # .assert_m6_m7_identical): if M6 was not timed separately, its monitor latency is that of M7
        src = g if (g, "cuda") in mg else ("M7" if g == "M6" else g)
        m_ms = float(mg[(src, "cuda")]["median_ms"])
        r = dict(group=g, monitor_latency_measured_on=src, encoder_gpu=enc["gpu"], monitor_gpu=mg[(src, "cuda")]["gpu"],
                 encoder_ms_per_call=e_ms,
                 monitor_ms_per_call=m_ms, encoder_calls_per_25=enc_calls,
                 ms_call0=m_ms + (e_ms if enc_calls >= 1 else 0.0),
                 ms_later_call=m_ms + (e_ms if enc_calls == 25 else 0.0),
                 ms_per_25_calls=25 * m_ms + enc_calls * e_ms,
                 n_params=mg[(src, "cuda")]["n_params"])
        for c in (13, 25):
            x = au[(au.group == g) & (au.probe == "lstm") & (au.c == c)]
            if len(x):
                r[f"auroc_lstm_c{c}"] = float(x.point.iloc[0])
        rows.append(r)
    for c in (13, 25):
        x = dv[(dv.contrast == "M7 - M6") & (dv.probe == "lstm") & (dv.c == c)].iloc[0]
        rows[2][f"delta_vision_c{c}"] = float(x.point)
        rows[2][f"delta_vision_c{c}_init_lo"] = float(x.init_lo)
        rows[2][f"delta_vision_c{c}_init_hi"] = float(x.init_hi)
    df = pd.DataFrame(rows)
    df.to_csv(out / "cost.csv", index=False)
    print(df.T.to_string())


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
    ap.add_argument("cmd", choices=["scores", "report", "swap", "prune", "aggdiag", "vision", "negsummary", "explore",
                                    "cost"])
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
    ap.add_argument("--runs", default="", help="negsummary: runs whose auroc_/contrasts_ files to read")
    ap.add_argument("--encoder-json", default=None)
    ap.add_argument("--monitor-json", default=None)
    a = ap.parse_args()
    a.root = a.root or str(RD.default_root())
    {"scores": cmd_scores, "report": cmd_report, "swap": cmd_swap, "prune": cmd_prune,
     "aggdiag": cmd_aggdiag, "vision": cmd_vision, "negsummary": cmd_negsummary, "explore": cmd_explore,
     "cost": cmd_cost}[a.cmd](a)


if __name__ == "__main__":
    main()
