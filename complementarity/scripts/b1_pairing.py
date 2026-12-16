"""Phase 2, batch 1 (pre-registration addendum, section A; EXPLORATORY): M1-M7 under three kinds of matched pairs,
the paired contrasts, D, the restricted D, coverage, per-task contrasts and the mid-episode baseline.

No model is trained: the stored TEST scores of the phase-1 RQ3 main run are re-sliced (array `score` of every score
file = each episode scored by the model of its own test fold; `score_allfolds` is never read).

  source complementarity/env.sh
  P="nice -n 10 $COMP_PY -B"; export CUDA_VISIBLE_DEVICES=""
  $P complementarity/scripts/b1_pairing.py freeze      # run_info.json: commit, sha256 of inputs, settings
  $P complementarity/scripts/b1_pairing.py gate        # addendum A5 -> gate.json (exit 1 if it fails)
  $P complementarity/scripts/b1_pairing.py tables      # A4 tables (refuses to run unless gate.json passed)
  $P complementarity/scripts/b1_pairing.py midpoint    # A7 -> midpoint_baseline.csv
  (all) = freeze, gate, tables, midpoint

Outputs: $COMP_WORK/out/06_pairing/ (small tables) and $COMP_WORK/pairing/ (pair lists, scratch).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from comp import data as CD, pairs as CP, pairing as PG, rq3_data as RD, rq3_train as RT

CUTOFFS = (13, 25)
GROUPS = ("M1", "M2", "M3", "M4", "M5", "M6", "M7")
MAIN_GROUPS = ("M4", "M6", "M7")
PROBES = ("lstm", "lr")
CONTRASTS = (("M6", "M4"), ("M7", "M6"), ("M7", "M4"))
SETS = ("within", "cross", "same_task", "cross_restricted")
TOL = 1e-6
GATE_TOL = 1e-4
TASK_CI_MIN_SCENES = 10      # per-task intervals only for tasks with >= 10 scenes holding within-scene pairs
STATUS_NOTE = "EXPLORATORY (phase 2, addendum A)"


def work() -> Path:
    return RD.work_dir()


def out_dir() -> Path:
    p = work() / "out" / "06_pairing"
    p.mkdir(parents=True, exist_ok=True)
    return p


def scratch() -> Path:
    p = work() / "pairing"
    p.mkdir(parents=True, exist_ok=True)
    return p


def score_path(probe, group, c) -> Path:
    return RD.default_root() / "scores" / "main" / f"{probe}-{group}-c{c}.npz"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def input_files() -> dict:
    files = {f"scores/main/{p}-{g}-c{c}.npz": score_path(p, g, c) for c in CUTOFFS for p in PROBES for g in GROUPS}
    files["dataset.npz"] = RD.default_root() / "dataset.npz"
    return files


# ----------------------------------------------------------------------------------------------------------------
class Inputs:
    """Episode frame, dataset keys and the TEST scores (S, N) of every probe / group / cutoff, checked for order."""

    def __init__(self):
        self.eps = PG.real_episode_frame()
        self.d = RD.load_dataset()
        assert np.array_equal(self.d.keys, self.eps.key.to_numpy()), "dataset and episodes.csv differ in order"
        assert np.array_equal(self.d.fold, self.eps.fold.to_numpy()), "dataset fold != comp.data.folds()"
        cl, _, _ = CP.cells()
        assert np.array_equal(self.d.cell_id, self.eps.g.to_numpy()), "dataset cell_id != comp.pairs.cells() index"
        self._sc = {}

    def scores(self, probe, group, c) -> np.ndarray:
        k = (probe, group, c)
        if k not in self._sc:
            with np.load(score_path(probe, group, c), allow_pickle=False) as z:
                keys = z["keys"].astype(str)
                assert np.array_equal(keys, self.d.keys), f"{k}: key order differs"
                assert np.array_equal(z["test_fold"], self.d.fold), f"{k}: test_fold differs from the dataset fold"
                s = np.asarray(z["score"], np.float64)          # (S, N): test-fold model only
                seeds = z["seeds"].tolist()
            assert s.shape == (len(seeds), self.d.N) and np.isfinite(s).all(), k
            self._sc[k] = s
        return self._sc[k]

    def stac(self, c) -> np.ndarray:
        sc = CD.score_at("stac_single", c)
        return np.array([[sc[k] for k in self.d.keys]])


def pair_tables() -> dict:
    T = {c: PG.eligible_pairs(c) for c in CUTOFFS}        # asserts within-scene == comp.pairs.build_pairs(c)
    return T


def values(inp: Inputs, T: PG.PairTable, probe, group, c) -> np.ndarray:
    if group == "STAC-Single":
        return PG.pair_values_seeds(inp.stac(c), T, 0.0)
    return PG.pair_values_seeds(inp.scores(probe, group, c), T, TOL)


# ----------------------------------------------------------------------------------------------------------------
def cmd_freeze(a):
    repo = Path(os.environ["COMP_REPO"])
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    info = dict(item="X1 phase 2 batch 1 (addendum A), EXPLORATORY", created=time.strftime("%Y-%m-%d %H:%M:%S"),
                git_commit=commit, cutoffs=list(CUTOFFS), training_seeds=[0, 1, 2], lr_seeds=[0],
                tie_tolerance_learned=TOL, tie_tolerance_stac_single=0.0, bootstrap_seed=CP.BOOT_SEED,
                n_resamples=CP.N_BOOT, schemes=list(CP.SCHEMES), levels=list(CP.LEVELS),
                score_array="score (test-fold model only); score_allfolds never read", run="main",
                gate_tolerance=GATE_TOL)
    d = RD.load_dataset()
    info["dataset_keys_sha1"] = RD.keys_sha(d.keys)
    info["n_episodes"] = int(d.N)
    info["sha256"] = {k: sha256(p) for k, p in input_files().items()}
    vis = RD.vis_path("dinov3_vitb16")
    info["sha256"]["vis_dinov3_vitb16.npy (initial-risk check)"] = sha256(vis)
    for k in ("03_rq3_vision/auroc_main.csv", "03_rq3_novision/auroc_main.csv"):
        info["sha256"][f"results/{k} (gate reference)"] = sha256(repo / "complementarity" / "results" / k)
    W = CP.boot_weights()
    info["boot_weights_sha256"] = {s: hashlib.sha256(np.ascontiguousarray(W[s]).tobytes()).hexdigest()
                                   for s in CP.SCHEMES}
    (out_dir() / "run_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


def check_frozen():
    """Inputs must be unchanged since freeze (sha256 of every score file and of the dataset)."""
    ri = json.loads((out_dir() / "run_info.json").read_text())
    for k, p in input_files().items():
        assert sha256(p) == ri["sha256"][k], f"input changed since freeze: {k}"
    return ri


# ----------------------------------------------------------------------------------------------------------------
REF_COLS = ["point", "init_lo", "init_hi", "init_lo_975", "init_hi_975", "task_lo", "task_hi", "task_lo_975",
            "task_hi_975", "seed0", "seed1", "seed2", "sd_seeds"]


def cmd_gate(a):
    check_frozen()
    repo = Path(os.environ["COMP_REPO"]) / "complementarity" / "results"
    refs = {"03_rq3_vision": pd.read_csv(repo / "03_rq3_vision" / "auroc_main.csv"),
            "03_rq3_novision": pd.read_csv(repo / "03_rq3_novision" / "auroc_main.csv")}
    inp = Inputs()
    T = pair_tables()
    expect = {13: (1190, 188), 25: (815, 151)}
    checks, rows = [], []
    for c in CUTOFFS:
        Tw, Tx, Ts = (T[c].pairing(n) for n in ("within", "cross", "same_task"))
        ok = (Tw.n_pairs, Tw.n_scenes) == expect[c]
        checks.append(dict(check=f"within-scene count c={c}", expected=f"{expect[c][0]} pairs / {expect[c][1]} scenes",
                           measured=f"{Tw.n_pairs} pairs / {Tw.n_scenes} scenes", passed=bool(ok)))
        checks.append(dict(check=f"n_within + n_cross = n_same_task c={c}",
                           expected=str(Ts.n_pairs), measured=f"{Tw.n_pairs} + {Tx.n_pairs} = {Tw.n_pairs + Tx.n_pairs}",
                           passed=bool(Tw.n_pairs + Tx.n_pairs == Ts.n_pairs)))
        for g in MAIN_GROUPS:
            st = PG.estimate(values(inp, Tw, "lstm", g, c), Tw).row()
            for src, ref in refs.items():
                r = ref[(ref.probe == "lstm") & (ref.group == g) & (ref.c == c)]
                if not len(r):
                    continue
                r = r.iloc[0]
                diffs = {k: abs(st[k] - float(r[k])) for k in REF_COLS}
                md = max(diffs.values())
                rows.append(dict(c=c, group=g, reference=f"results/{src}/auroc_main.csv", point=st["point"],
                                 ref_point=float(r["point"]), max_abs_diff=md,
                                 worst_column=max(diffs, key=diffs.get), n_pairs=st["n_pairs"],
                                 ref_n_pairs=int(r["n_pairs"]), n_scenes=st["n_scenes"], ref_n_cells=int(r["n_cells"])))
        # recombination: pair-weighted mean of within and cross AUROC = same-task AUROC (every group, probe)
        md = 0.0
        for probe in PROBES:
            for g in GROUPS:
                aw = values(inp, Tw, probe, g, c).mean(0).mean()
                ax = values(inp, Tx, probe, g, c).mean(0).mean()
                aS = values(inp, Ts, probe, g, c).mean(0).mean()
                md = max(md, abs((Tw.n_pairs * aw + Tx.n_pairs * ax) / Ts.n_pairs - aS))
        checks.append(dict(check=f"recombination of within and cross AUROC = same-task AUROC c={c} (14 monitors)",
                           expected="< 1e-12", measured=f"max |diff| = {md:.2e}", passed=bool(md < 1e-12)))
    rep = pd.DataFrame(rows)
    mx = float(rep.max_abs_diff.max())
    cnt_ok = bool((rep.n_pairs == rep.ref_n_pairs).all() and (rep.n_scenes == rep.ref_n_cells).all())
    checks.append(dict(check="six LSTM AUROC (M4, M6, M7 x c 13, 25) and all interval end points vs phase-1 files",
                       expected=f"max |diff| < {GATE_TOL:g}", measured=f"max |diff| = {mx:.2e} over {len(rep)} rows "
                       f"x {len(REF_COLS)} columns", passed=bool(mx < GATE_TOL and cnt_ok and len(rep) == 8)))   # 6 + M4 twice (novision)
    passed = all(x["passed"] for x in checks)
    rep.to_csv(out_dir() / "gate_reproduction.csv", index=False)
    g = dict(gate="addendum A5", passed=passed, checks=checks, max_abs_diff_auroc_and_ci=mx,
             columns_compared=REF_COLS)
    (out_dir() / "gate.json").write_text(json.dumps(g, indent=1))
    print(pd.DataFrame(checks).to_string())
    print(rep.to_string())
    print("GATE", "PASSED" if passed else "FAILED")
    for c in CUTOFFS:
        T[c].table().to_csv(scratch() / f"pairs_c{c}.csv.gz", index=False)
    sys.exit(0 if passed else 1)


def require_gate():
    p = out_dir() / "gate.json"
    if not p.exists() or not json.loads(p.read_text())["passed"]:
        sys.exit("gate.json missing or failed: run 'gate' first (addendum A5: no interpretation before it passes)")
    check_frozen()


# ----------------------------------------------------------------------------------------------------------------
def status_of(probe, group):
    if group == "STAC-Single":
        return "supplementary"
    if group in MAIN_GROUPS:
        return "main" if probe == "lstm" else "direction-check"
    return "supplementary"


def contrast_status(probe):
    return "main" if probe == "lstm" else "direction-check"


def cmd_tables(a):
    require_gate()
    inp = Inputs()
    T = pair_tables()
    vrows, crows, cov, trows = [], [], [], []
    for c in CUTOFFS:
        sets = {n: T[c].pairing(n) for n in SETS}
        # ---- AUROC by pairing
        est = {}
        for n, Tn in sets.items():
            for probe in PROBES:
                for g in GROUPS:
                    e = PG.estimate(values(inp, Tn, probe, g, c), Tn)
                    est[(n, probe, g)] = e
                    vrows.append(dict(pairing=PG.PAIRING_LABEL[n], cutoff=c, probe=probe, quantity=f"AUROC({g})",
                                      **e.row(), status=status_of(probe, g)))
            e = PG.estimate(values(inp, Tn, None, "STAC-Single", c), Tn)
            vrows.append(dict(pairing=PG.PAIRING_LABEL[n], cutoff=c, probe="training-free",
                              quantity="AUROC(STAC-Single)", **e.row(), status="supplementary"))
        # ---- paired contrasts and D
        for probe in PROBES:
            for ga, gb in CONTRASTS:
                for n in SETS:
                    d = est[(n, probe, ga)] - est[(n, probe, gb)]
                    crows.append(dict(pairing=PG.PAIRING_LABEL[n], cutoff=c, probe=probe, quantity=f"{ga} - {gb}",
                                      **d.row(), status=contrast_status(probe)))
            for ga, gb in CONTRASTS:
                for xn, label in (("cross", "D"), ("cross_restricted", "D restricted")):
                    dx = est[(xn, probe, ga)] - est[(xn, probe, gb)]
                    dw = est[("within", probe, ga)] - est[("within", probe, gb)]
                    D = dx - dw
                    r = D.row()
                    Tu = sets[xn]
                    r["n_pairs"] = sets[xn].n_pairs + sets["within"].n_pairs
                    r["n_scenes"] = len(set(Tu.gf.tolist()) | set(Tu.gs.tolist()) | set(sets["within"].gf.tolist()))
                    r["n_tasks"] = len(set(Tu.task.tolist()) | set(sets["within"].task.tolist()))
                    pre = (ga, gb) == ("M6", "M4")
                    st = contrast_status(probe) if pre else "not pre-specified"
                    crows.append(dict(pairing=f"{PG.PAIRING_LABEL[xn]} minus within-scene", cutoff=c, probe=probe,
                                      quantity=f"{label} = ({ga} - {gb})[{xn}] - ({ga} - {gb})[within]", **r,
                                      status=st))
        # ---- coverage per task
        ex = T[c].info["excluded"]
        for n in ("within", "cross", "same_task", "cross_restricted"):
            Tn = sets[n]
            for t in sorted(set(T[c].task.tolist()) | set(ex)):
                m = Tn.task == t
                Tt = Tn.subset(m)
                exd = ex.get(t, {})
                nr = {"within": exd.get("excluded_not_running_within", 0),
                      "cross": exd.get("excluded_not_running_cross", 0),
                      "same_task": exd.get("excluded_not_running_within", 0) + exd.get("excluded_not_running_cross", 0),
                      "cross_restricted": np.nan}[n]
                dfx = {"within": 0, "cross": exd.get("excluded_diff_fold", 0),
                       "same_task": exd.get("excluded_diff_fold", 0), "cross_restricted": np.nan}[n]
                cov.append(dict(task=t, cutoff=c, pairing=PG.PAIRING_LABEL[n], n_pairs=Tt.n_pairs,
                                n_scenes=Tt.n_scenes if Tt.n_pairs else 0,
                                n_fail_episodes=len(set(Tt.f_idx.tolist())),
                                n_success_episodes=len(set(Tt.s_idx.tolist())),
                                n_folds=len(set(Tt.fold.tolist())),
                                excluded_different_test_fold=dfx, excluded_success_not_running=nr))
        # ---- per-task contrasts and D
        Ww = sets["within"]
        for t in sorted(set(T[c].task.tolist())):
            n_sc_w = Ww.subset(Ww.task == t).n_scenes if (Ww.task == t).any() else 0
            ci_ok = n_sc_w >= TASK_CI_MIN_SCENES
            sub = {n: sets[n].subset(sets[n].task == t) for n in SETS}
            for probe in PROBES:
                for ga, gb in CONTRASTS:
                    per = {}
                    for n in SETS:
                        Ts_ = sub[n]
                        if not Ts_.n_pairs:
                            per[n] = None
                            continue
                        va = values(inp, Ts_, probe, ga, c)
                        vb = values(inp, Ts_, probe, gb, c)
                        per[n] = PG.estimate(va, Ts_, schemes=("init",)) - PG.estimate(vb, Ts_, schemes=("init",))
                    for n in SETS:
                        e = per[n]
                        trows.append(_task_row(t, c, probe, f"{ga} - {gb}", PG.PAIRING_LABEL[n], e, ci_ok, n_sc_w,
                                               sub[n]))
                    for xn, label in (("cross", "D"), ("cross_restricted", "D restricted")):
                        if per[xn] is None or per["within"] is None:
                            trows.append(_task_row(t, c, probe, f"{label} ({ga} - {gb})",
                                                   f"{PG.PAIRING_LABEL[xn]} minus within-scene", None, ci_ok, n_sc_w,
                                                   sub[xn]))
                            continue
                        D = per[xn] - per["within"]
                        trows.append(_task_row(t, c, probe, f"{label} ({ga} - {gb})",
                                               f"{PG.PAIRING_LABEL[xn]} minus within-scene", D, ci_ok, n_sc_w,
                                               sub[xn]))
        print(f"c={c} done", flush=True)
    od = out_dir()
    vb = pd.DataFrame(vrows)
    pc = pd.DataFrame(crows)
    vb.to_csv(od / "vision_by_pairing.csv", index=False)
    pc.to_csv(od / "paired_contrasts.csv", index=False)
    pd.DataFrame(cov).to_csv(od / "coverage_by_task.csv", index=False)
    ct = pd.DataFrame(trows)
    ct.to_csv(od / "contrasts_per_task.csv", index=False)
    directions(ct, pc).to_csv(od / "directions.csv", index=False)
    cols = ["pairing", "cutoff", "probe", "quantity", "point", "init_lo", "init_hi", "task_lo", "task_hi", "n_pairs",
            "n_scenes", "status"]
    print(vb[vb.status == "main"][cols].to_string())
    print(pc[pc.status != "not pre-specified"][cols].to_string())


def _task_row(t, c, probe, quantity, pairing, e, ci_ok, n_sc_w, Tsub):
    r = dict(task=t, cutoff=c, probe=probe, pairing=pairing, quantity=quantity,
             n_scenes_with_within_pairs=n_sc_w, interval_reported=bool(ci_ok and e is not None),
             n_pairs=Tsub.n_pairs, n_scenes=Tsub.n_scenes if Tsub.n_pairs else 0)
    if e is None:
        r.update(point=np.nan, init_lo=np.nan, init_hi=np.nan, seed0=np.nan, seed1=np.nan, seed2=np.nan,
                 note="no pairs of this kind in this task at this cutoff")
        return r
    lo, hi = e.ci("init") if ci_ok else (np.nan, np.nan)
    ps = e.per_seed or [np.nan] * 3
    r.update(point=e.point, init_lo=lo, init_hi=hi, seed0=ps[0] if len(ps) > 0 else np.nan,
             seed1=ps[1] if len(ps) > 1 else np.nan, seed2=ps[2] if len(ps) > 2 else np.nan,
             note="" if ci_ok else f"no interval: fewer than {TASK_CI_MIN_SCENES} scenes with within-scene pairs "
                                   "(threshold not pre-specified)")
    return r


def directions(ct: pd.DataFrame, pc: pd.DataFrame) -> pd.DataFrame:
    """Sign counts of every contrast and D over tasks and training seeds (and the LR probe), for the direction
    statement (descriptive)."""
    rows = []
    for (c, probe, pairing, q), g in ct.groupby(["cutoff", "probe", "pairing", "quantity"]):
        g = g[g.point.notna()]
        main =pc[(pc.cutoff == c) & (pc.probe == probe) & (pc.pairing == pairing)]
        if q.startswith("D"):
            ga_gb = q.split("(", 1)[1].rstrip(")")
            lab = q.split(" (")[0]
            main = main[main.quantity.str.startswith(f"{lab} = ({ga_gb})")]
        else:
            main = main[main.quantity == q]
        pt = float(main.point.iloc[0]) if len(main) else np.nan
        seeds = [float(main[f"seed{i}"].iloc[0]) for i in range(3)] if len(main) else []
        rows.append(dict(cutoff=c, probe=probe, pairing=pairing, quantity=q, point_all_tasks=pt,
                         n_tasks=len(g), n_tasks_pos=int((g.point > 0).sum()), n_tasks_neg=int((g.point < 0).sum()),
                         n_tasks_zero=int((g.point == 0).sum()),
                         pairs_in_pos_tasks=int(g.n_pairs[g.point > 0].sum()),
                         pairs_in_neg_tasks=int(g.n_pairs[g.point < 0].sum()),
                         n_seeds_pos=int(sum(x > 0 for x in seeds if np.isfinite(x))),
                         n_seeds_neg=int(sum(x < 0 for x in seeds if np.isfinite(x)))))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------------------------
def cmd_midpoint(a):
    """Addendum A7: per-seed and per-fold within-scene AUROC, validation loss, chosen configuration, best epoch of the
    chosen models of M4, M6, M7 (LSTM), and the intervals of M6 - M4 and M7 - M4 (descriptive)."""
    require_gate()
    inp = Inputs()
    T = pair_tables()
    md = RD.default_root() / "runs" / "main" / "models"
    rows = []
    for c in CUTOFFS:
        Tw = T[c].pairing("within")
        V = {g: values(inp, Tw, "lstm", g, c) for g in MAIN_GROUPS}
        est = {g: PG.estimate(V[g], Tw) for g in MAIN_GROUPS}
        for g in MAIN_GROUPS:
            r = est[g].row()
            rows.append(dict(cutoff=c, group=g, quantity="within-scene AUROC (seed mean)", fold="all", seed="mean",
                             value=r["point"], lo=r["init_lo"], hi=r["init_hi"], n_pairs=Tw.n_pairs,
                             n_scenes=Tw.n_scenes))
            for s in range(3):
                rows.append(dict(cutoff=c, group=g, quantity="within-scene AUROC", fold="all", seed=s,
                                 value=float(V[g][s].mean()), n_pairs=Tw.n_pairs, n_scenes=Tw.n_scenes))
            for f in range(RD.N_FOLDS):
                m = Tw.fold == f
                for s in range(3):
                    rows.append(dict(cutoff=c, group=g, quantity="within-scene AUROC", fold=f, seed=s,
                                     value=float(V[g][s][m].mean()) if m.any() else np.nan, n_pairs=int(m.sum()),
                                     n_scenes=len(set(Tw.gf[m].tolist()))))
                rows.append(dict(cutoff=c, group=g, quantity="within-scene AUROC (seed mean)", fold=f, seed="mean",
                                 value=float(V[g].mean(0)[m].mean()) if m.any() else np.nan, n_pairs=int(m.sum()),
                                 n_scenes=len(set(Tw.gf[m].tolist()))))
            # training facts of the chosen models (score file meta + model meta)
            meta = json.loads(score_path("lstm", g, c).with_suffix(".meta.json").read_text())
            for m_ in meta:
                f, s, cfg = m_["fold"], m_["seed"], m_["chosen"]
                mm = RT.read_meta(md / f"{RT.model_id('lstm', g, c, f, s, cfg)}.npz")
                hist = mm.get("history") or []
                be = int(mm["best_epoch"])
                facts = dict(chosen_config=cfg, val_loss_chosen=m_["chosen_val_loss"], best_epoch=be,
                             epochs_run_chosen=int(mm["epochs_run"]),
                             train_loss_at_best_epoch=hist[be][0] if hist else np.nan,
                             val_loss_epoch0=hist[0][1] if hist else np.nan,
                             train_loss_last_epoch=hist[-1][0] if hist else np.nan,
                             val_loss_last_epoch=hist[-1][1] if hist else np.nan,
                             n_params=mm.get("n_params"))
                for k, v in m_["val_losses"].items():
                    facts[f"val_loss_{k}"] = v
                for k, v in facts.items():
                    rows.append(dict(cutoff=c, group=g, quantity=k, fold=f, seed=s,
                                     value=v if not isinstance(v, str) else np.nan,
                                     value_text=v if isinstance(v, str) else ""))
        for ga, gb in (("M6", "M4"), ("M7", "M4"), ("M7", "M6")):
            d = est[ga] - est[gb]
            r = d.row()
            rows.append(dict(cutoff=c, group=f"{ga} - {gb}", quantity="within-scene AUROC difference (seed mean)",
                             fold="all", seed="mean", value=r["point"], lo=r["init_lo"], hi=r["init_hi"],
                             lo_975=r["init_lo_975"], hi_975=r["init_hi_975"], task_lo=r["task_lo"],
                             task_hi=r["task_hi"], n_pairs=Tw.n_pairs, n_scenes=Tw.n_scenes))
            for s in range(3):
                rows.append(dict(cutoff=c, group=f"{ga} - {gb}", quantity="within-scene AUROC difference "
                                 "(seed s minus seed s)", fold="all", seed=s, value=r[f"seed{s}"], n_pairs=Tw.n_pairs,
                                 n_scenes=Tw.n_scenes))
    df = pd.DataFrame(rows)
    df.insert(0, "status", "main (addendum A7, descriptive)")
    df.to_csv(out_dir() / "midpoint_baseline.csv", index=False)
    # compact summary per group and cutoff
    fx = df[df.fold != "all"]
    summ = []
    for (c, g), x in fx[fx.group.isin(MAIN_GROUPS)].groupby(["cutoff", "group"]):
        be = x[x.quantity == "best_epoch"].value.astype(float)
        vl = x[x.quantity == "val_loss_chosen"].value.astype(float)
        cfg = x[x.quantity == "chosen_config"].value_text.value_counts().to_dict()
        au = x[(x.quantity == "within-scene AUROC")].value.astype(float)
        summ.append(dict(cutoff=c, group=g, best_epoch_median=float(be.median()), best_epoch_min=float(be.min()),
                         best_epoch_max=float(be.max()), n_models_best_epoch_le_2=int((be <= 2).sum()),
                         n_models=len(be), val_loss_mean=float(vl.mean()), configs=json.dumps(cfg),
                         fold_seed_auroc_min=float(au.min()), fold_seed_auroc_max=float(au.max()),
                         train_loss_at_best_mean=float(x[x.quantity == "train_loss_at_best_epoch"].value.astype(float)
                                                       .mean())))
    pd.DataFrame(summ).to_csv(out_dir() / "midpoint_summary.csv", index=False)
    print(pd.DataFrame(summ).to_string())
    print(df[df.quantity.str.startswith("within-scene AUROC difference (seed mean)")][
        ["cutoff", "group", "value", "lo", "hi", "task_lo", "task_hi"]].to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["freeze", "gate", "tables", "midpoint", "all"])
    a = ap.parse_args()
    if a.cmd == "all":
        cmd_freeze(a)
        try:
            cmd_gate(a)
        except SystemExit as e:
            if e.code:
                raise
        cmd_tables(a)
        cmd_midpoint(a)
        return
    {"freeze": cmd_freeze, "gate": cmd_gate, "tables": cmd_tables, "midpoint": cmd_midpoint}[a.cmd](a)


if __name__ == "__main__":
    main()
