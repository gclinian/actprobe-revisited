"""V4, experiment E2 (EXPLORATORY) evaluation of the ReAP adaptation: out-of-fold scores, pair values on the 815 test
pairs, the estimands of PLAN_1223_V4 section 4.3, checks and the result files. CPU only, no GPU, no model loaded
except the step field of the checkpoints. Run ONCE, after ALL E2 training has finished and the test scenes of every
fold x seed have been scored by v4_reap_score.py (and, for the leak check, v4_reap_perm.py score).

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_eval.py

Definitions (external_method.md section 8.8, PLAN section 2 and 4.3):
  episode score  running max of the per-call ReAP predictor sigmoid over calls 0..24 (column score_c25 of the
                 per-fold score files), from the model whose TEST fold holds the episode's scene (out-of-fold)
  pairs          comp.pairs.build_pairs(25): 815 pairs, 151 scenes, 10 tasks
  pair value     1 if failure score > success score + 1e-6, 0.5 if |difference| <= 1e-6, else 0; per training seed,
                 then the mean over the seeds per pair, then the mean over pairs (same-scene AUROC)
  intervals      comp.pairs.boot_weights() (2,000 resamples of scenes within task, seed 20261118, scheme 'init'),
                 95 % percentile; differences per pair and per resample on the same pairs
  references     the stored out-of-fold scores comp.v3.oof('M4' | 'M7', 25), mean of their 3 seeds
  wording        higher / lower / cannot be distinguished (lower bound above / upper bound below the reference)

Outputs in $COMP_WORK/out/final_1223_v4/e2/: oof_scores.csv.gz, by_pair.csv.gz, fits.csv, estimates.csv,
table_e2.csv, checks.md, checks.json, manifest.json.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import hashlib  # noqa: E402
import importlib.metadata as im  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD  # noqa: E402

C25 = 25
TOL = 1e-6
FOLDS = (0, 1, 2, 3, 4)
PLANNED_SEEDS = (0, 1, 2)
NAME = "smolvla_l10"
REAP_URL = "https://github.com/jerryliujy/ReAP"
REAP_COMMIT = "8cabd01d2babab61787b251cc9f80768d4e1879e"
DINO = "facebook/dinov2-large"
DINO_REVISION = "47b73eefe95e8d44ec3623f8890bd894b6ea2d6c"
CAL_SEED = 20261219
STATUS = ("exploratory (V4 E2), adaptation of the official ReAP code; definition fixed in "
          "docs/experiments/11_final_v4/external_method.md section 8 before the pilot and before any test score")
INTERVAL = ("95% percentile bootstrap, scenes resampled within task, 2,000 resamples (seed 20261118, [init]); "
            "differences per pair and per resample on the same pairs")
POP = ("within-scene pairs (comp.pairs.build_pairs(25)): E, one failure and one success, success still running at "
       "call 25")
SCORING = "running max of the per-call sigmoid over calls 0..24"
OFFICIAL = {"M4": "A-25-wi-M4", "M7": "A-25-wi-M7", "M7-M4": "A-25-wi-M7mM4"}
DEVIATIONS = [
    "Adaptation of the official code (external_method.md section 8.10): one sample per policy call, first 25 calls; "
    "uncompressed stored frames through our AdapterDataModule instead of the LeRobot-v3 loader; call 24 of an "
    "episode longer than 25 calls has no stored future frame and is left out of predictor training; action q01 / q99 "
    "from the fold's train episodes; calibration and checkpoint-selection halves from the fold's validation scenes; "
    "stage-2 observation latents computed once per run (mathematically equivalent); micro-batch 64 x 1 instead of "
    "4 x 16 (same samples per optimizer step, same mean loss); software versions differ from the official pins; "
    "E2 score = running max of the raw per-call predictor sigmoid, not the official thresholded alarm.",
    "Code fix after the definition was committed (99fa758): DataLoader worker sockets in a short private directory "
    "under /tmp (AF_UNIX path limit); no definition or value changed.",
    "Runs used RTX 4090 and RTX 5090 GPUs (fits.csv, column gpu); the LSTM rule on one GPU model (PLAN section 2) "
    "concerns the LSTM training, not E2.",
    "No internal no-vision control exists in ReAP: only the whole method is compared with M4 and M7.",
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def git_head(root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def word(lo, hi, ref) -> str:
    if lo > ref:
        return "higher"
    if hi < ref:
        return "lower"
    return "cannot be distinguished"


def stat(v: np.ndarray, P: CP.PairSet) -> dict:
    v = np.asarray(v, float)
    lo, hi = CP.percentile_ci(CP.bootstrap_distribution(v, P, "init"), 0.95)
    tlo, thi = CP.percentile_ci(CP.bootstrap_distribution(v, P, "task"), 0.95)
    return dict(value=float(v.mean()), lo95=lo, hi95=hi, task_lo95=tlo, task_hi95=thi, n_pairs=len(P),
                n_scenes=P.n_cells, n_tasks=P.n_tasks)


def ckpt_step(p: Path):
    import torch
    try:
        c = torch.load(p, map_location="cpu", weights_only=False, mmap=True)
        return int(c["step"])
    except Exception:  # noqa: BLE001
        return None


def server_of_runs(queue_log: Path) -> dict:
    """(fold, seed) -> server letter from the queue log (the pilot (0, 0) ran on server D)."""
    out = {(0, 0): "D"}
    if queue_log.exists():
        for line in queue_log.read_text().splitlines():
            m = re.search(r"server([A-D]) dev=\d+ start f(\d) s(\d)", line)
            if m:
                out[(int(m[2]), int(m[3]))] = m[1]
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="output folder (default $COMP_WORK/out/final_1223_v4/e2)")
    ap.add_argument("--dry-run", action="store_true",
                    help="program test on SYNTHETIC score files placed in --out/scores (no training check)")
    a = ap.parse_args()
    t0 = time.time()
    w = RD.work_dir()
    e2 = w / "v4" / "e2"
    out = Path(a.out) if a.out else w / "out" / "final_1223_v4" / "e2"
    out.mkdir(parents=True, exist_ok=True)
    croot = Path(os.environ["COMP_ROOT"])
    repo = Path(os.environ["COMP_REPO"])
    from comp import v3
    d = RD.load_dataset()
    N = d.N
    ep = v3.episodes()
    assert np.array_equal(ep.key.to_numpy(), d.keys.astype(str)), "episode order"

    # ------------------------------------------------------------------ which seeds finished
    def done(f, s, root=e2 / "runs"):
        return (root / f"fold{f}" / "runs" / NAME / f"seed{s}" / "predictor" / "final.pt").exists()

    seeds = [s for s in PLANNED_SEEDS if a.dry_run or all(done(f, s) for f in FOLDS)]
    assert seeds, "no complete seed"
    for s in PLANNED_SEEDS:
        for f in FOLDS:
            if s in seeds:
                assert (out / "scores" / f"test_f{f}_s{s}.csv.gz").exists(), f"test scores of fold {f} seed {s} missing"

    # ------------------------------------------------------------------ check 1: test scenes untouched
    checks = {}
    split_rows = []
    ok_split = True
    for f in FOLDS:
        sp = RD.make_split(d, f)
        fd = e2 / "data" / f"fold{f}"
        ids = {n: np.array(json.loads((fd / f"{n}.json").read_text()), np.int64)
               for n in ("train", "calibration", "validation", "test")}
        test_cells = set(sp.test_cells.tolist())
        r = dict(fold=f)
        for n in ("train", "calibration", "validation"):
            rows = ids[n]
            bad_fold = int(np.sum(d.fold[rows] == f))
            bad_cell = len(set(d.cell_id[rows].tolist()) & test_cells)
            r[f"{n}_episodes"] = int(len(rows))
            r[f"{n}_test_rows"] = bad_fold
            r[f"{n}_test_scenes"] = bad_cell
            ok_split &= bad_fold == 0 and bad_cell == 0
        ok_split &= bool(np.array_equal(np.sort(ids["train"]), np.sort(sp.train)))
        ok_split &= bool(np.array_equal(np.sort(ids["test"]), np.sort(sp.test)))
        ok_split &= bool(np.all(d.fail[ids["calibration"]] == 0))
        ok_split &= len(set(ids["calibration"].tolist()) & set(ids["validation"].tolist())) == 0
        ok_split &= set(d.cell_id[ids["calibration"]].tolist()) <= set(sp.val_cells.tolist())
        ok_split &= set(d.cell_id[ids["validation"]].tolist()) <= set(sp.val_cells.tolist())
        r["test_episodes"] = int(len(ids["test"]))
        split_rows.append(r)
    checks["test_scenes_untouched_by_split_files"] = bool(ok_split)
    checks["split_table"] = split_rows

    # ------------------------------------------------------------------ OOF scores
    R = np.full((len(seeds), N), np.nan)
    D_ = np.full((len(seeds), N), np.nan)
    for i, s in enumerate(seeds):
        for f in FOLDS:
            df = pd.read_csv(out / "scores" / f"test_f{f}_s{s}.csv.gz", float_precision="round_trip")
            rows = df.row.to_numpy()
            assert np.all(d.fold[rows] == f), f"fold {f} seed {s}: a scored row is not in the test fold"
            assert set(rows.tolist()) == set(np.flatnonzero(d.fold == f).tolist()), f"fold {f}: test rows differ"
            assert np.array_equal(df.fail.to_numpy(), d.fail[rows]) and np.array_equal(df.cell_id, d.cell_id[rows])
            assert np.all(np.isnan(R[i, rows]))
            R[i, rows] = df.score_c25.to_numpy()
            D_[i, rows] = df.detector_c25.to_numpy()
    assert np.isfinite(R).all(), "an episode has no OOF score"
    oof_long = pd.concat([pd.DataFrame(dict(row=np.arange(N), test_fold=d.fold, seed=s, score=R[i]))
                          for i, s in enumerate(seeds)], ignore_index=True)
    oof_long.to_csv(out / "oof_scores.csv.gz", index=False, float_format="%.17g")
    o2 = pd.read_csv(out / "oof_scores.csv.gz", float_precision="round_trip")
    assert np.array_equal(o2.score.to_numpy(), oof_long.score.to_numpy()), "oof csv round trip"

    # ------------------------------------------------------------------ pairs and pair values
    P = CP.build_pairs(C25)
    kix = d.key_index()
    f_rows = np.array([kix[k] for k in P.f_key])
    s_rows = np.array([kix[k] for k in P.s_key])
    checks["pairs"] = dict(n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks)
    assert (len(P), P.n_cells, P.n_tasks) == (815, 151, 10)
    finite = np.isfinite(R[:, f_rows]).all(0) & np.isfinite(R[:, s_rows]).all(0)
    checks["pairs_scored"] = int(finite.sum())
    checks["pairs_missing"] = [CP.pair_id(a, b) for a, b, ok in zip(P.f_key, P.s_key, finite) if not ok]
    assert finite.all()

    def vals(sc):
        return np.stack([CP.compare_scores(x[f_rows], x[s_rows], TOL) for x in sc])

    S = {"ReAP": R, "M4": v3.oof("M4", C25), "M7": v3.oof("M7", C25)}
    V = {k: vals(x) for k, x in S.items()}
    M = {k: v.mean(0) for k, v in V.items()}
    cols = {}
    for k in ("ReAP", "M4", "M7"):
        sl = seeds if k == "ReAP" else PLANNED_SEEDS
        for i, s in enumerate(sl):
            cols[f"{k}.s{s}"] = V[k][i]
    bp = pd.DataFrame(dict(pair_index=np.arange(len(P)), pair_id=[CP.pair_id(a, b) for a, b in zip(P.f_key, P.s_key)],
                           scene=P.gi, task=P.task, test_fold=d.fold[f_rows], f_row=f_rows, s_row=s_rows, **cols))
    bp.to_csv(out / "by_pair.csv.gz", index=False)

    # ------------------------------------------------------------------ anchors of M4 and M7
    off = pd.read_csv(croot / "results" / "09_phase2_summary" / "official_table.csv").set_index("id")
    anchors, worst = {}, 0.0
    for k, oid in OFFICIAL.items():
        v = M["M4"] if k == "M4" else M["M7"] if k == "M7" else M["M7"] - M["M4"]
        st = stat(v, P)
        o = off.loc[oid]
        dd = max(abs(st["value"] - o.point), abs(st["lo95"] - o.lo95), abs(st["hi95"] - o.hi95))
        worst = max(worst, dd)
        anchors[oid] = dict(point=st["value"], lo95=st["lo95"], hi95=st["hi95"], official_point=float(o.point),
                            official_lo95=float(o.lo95), official_hi95=float(o.hi95), max_abs_diff=dd)
    checks["anchors"] = anchors
    checks["anchors_max_abs_diff"] = worst
    checks["anchors_reproduced_le_1e-9"] = bool(worst <= 1e-9)

    # ------------------------------------------------------------------ estimands
    nseed_note = ("" if len(seeds) == 3 else
                  f"ReAP: only seeds {seeds} finished; M4 and M7 are still the mean of their 3 stored seeds")
    rows = []

    def add(id_, quantity, v, unit, monitors, inputs, sel, Pset=P, note="", status=STATUS, src="by_pair.csv.gz"):
        st = stat(v, Pset)
        ref = 0.5 if unit.startswith("AUROC") else 0.0
        rows.append(dict(id=id_, quantity=quantity, unit=unit, monitors=monitors, inputs=inputs, **st,
                         reading=word(st["lo95"], st["hi95"], ref), source_selector=sel, note=note, status=status,
                         source_file=f"audit/results/final_1223_v4/e2/{src}"))
        return st

    reap_in = ("agent and wrist camera frames of call k (frozen DINOv2-L patch tokens) + first 10 steps of the action "
               "chunk of call k")
    sl = ", ".join(f"ReAP.s{s}" for s in seeds)
    add("V4-E2-REAP", "same-scene AUROC of ReAP (adaptation of the official code), mean of training seeds",
        M["ReAP"], "AUROC (0-1)", "ReAP (stage-2 predictor risk)", reap_in, f"seed mean per pair of {sl}", note=nseed_note)
    add("V4-E2-REAPmM4", "ReAP - M4 (whole-method comparison; ReAP has no no-vision control, the difference cannot "
        "be attributed to vision)", M["ReAP"] - M["M4"], "difference in AUROC (0-1)", "ReAP minus M4 (LSTM)",
        f"{reap_in} minus A + P", f"seed mean of {sl} minus seed mean of M4.s0..s2", note=nseed_note)
    add("V4-E2-REAPmM7", "ReAP - M7 (whole-method comparison)", M["ReAP"] - M["M7"], "difference in AUROC (0-1)",
        "ReAP minus M7 (LSTM)", f"{reap_in} minus A + P + V0 + Vt",
        f"seed mean of {sl} minus seed mean of M7.s0..s2", note=nseed_note)
    for i, s in enumerate(seeds):
        add(f"V4-E2-REAP-S{s}", f"same-scene AUROC of ReAP, training seed {s} only", V["ReAP"][i], "AUROC (0-1)",
            "ReAP (stage-2 predictor risk)", reap_in, f"ReAP.s{s}", note="descriptive (one seed)")
    add("V4-E2-REF-M4", "same-scene AUROC of M4 (stored phase-1 OOF scores; anchor A-25-wi-M4)", M["M4"],
        "AUROC (0-1)", "M4 (LSTM)", "A + P", "seed mean per pair of M4.s0..s2", note="reference (stored)")
    add("V4-E2-REF-M7", "same-scene AUROC of M7 (stored phase-1 OOF scores; anchor A-25-wi-M7)", M["M7"],
        "AUROC (0-1)", "M7 (LSTM)", "A + P + V0 + Vt", "seed mean per pair of M7.s0..s2", note="reference (stored)")

    # ------------------------------------------------------------------ leak check (fold 0, seed 0), descriptive
    perm_csv = out / "perm" / "perm_test_f0_s0.csv.gz"
    leak = {"done": perm_csv.exists()}
    if perm_csv.exists():
        dfp = pd.read_csv(perm_csv, float_precision="round_trip")
        Rp = np.full(N, np.nan)
        assert np.all(d.fold[dfp.row] == 0)
        Rp[dfp.row.to_numpy()] = dfp.score_c25.to_numpy()
        m0 = d.fold[f_rows] == 0
        P0 = P.subset(m0)
        fr0, sr0 = f_rows[m0], s_rows[m0]
        assert np.isfinite(Rp[fr0]).all() and np.isfinite(Rp[sr0]).all()
        vp = CP.compare_scores(Rp[fr0], Rp[sr0], TOL)
        bp0 = pd.DataFrame(dict(pair_index=np.flatnonzero(m0), pair_id=bp.pair_id[m0].to_numpy(), scene=P0.gi,
                                task=P0.task, f_row=fr0, s_row=sr0, **{"ReAP_perm.s0": vp}))
        if 0 in seeds:
            bp0["ReAP.s0"] = V["ReAP"][seeds.index(0)][m0]
        bp0.to_csv(out / "perm" / "by_pair_f0.csv.gz", index=False)
        st_p = add("V4-E2-PERM-F0S0", "leak check: same-scene AUROC of ReAP retrained with within-task permuted "
                   "labels (fold 0, seed 0), pairs of the 815 whose scene is in test fold 0", vp, "AUROC (0-1)",
                   "ReAP, permuted labels", reap_in, "ReAP_perm.s0", Pset=P0,
                   note="descriptive leak check (PLAN 4.3); true labels in evaluation", src="perm/by_pair_f0.csv.gz")
        leak["perm"] = st_p
        if 0 in seeds:
            st_t = add("V4-E2-TRUE-F0S0", "same-scene AUROC of ReAP with true labels (fold 0, seed 0), same pairs as "
                       "V4-E2-PERM-F0S0", V["ReAP"][seeds.index(0)][m0], "AUROC (0-1)", "ReAP (true labels)", reap_in,
                       "ReAP.s0", Pset=P0, note="descriptive, companion of the leak check",
                       src="perm/by_pair_f0.csv.gz")
            leak["true_same_subset"] = st_t
        # descriptive: episode length (policy calls) by TRUE outcome in the fold-0 train part; the official progress
        # target uses this length, which is not permuted (external_method.md section 8.4)
        tr0 = RD.make_split(d, 0).train
        leak["train_f0_n_calls_by_true_outcome"] = {
            ("failure" if o else "success"): dict(episodes=int((d.fail[tr0] == o).sum()),
                                                  n_calls_min=int(d.n_calls[tr0][d.fail[tr0] == o].min()),
                                                  n_calls_median=float(np.median(d.n_calls[tr0][d.fail[tr0] == o])),
                                                  n_calls_max=int(d.n_calls[tr0][d.fail[tr0] == o].max()))
            for o in (0, 1)}
        lab = out / "perm" / "labels_f0_s0.json"
        leak["labels"] = json.loads(lab.read_text()) if lab.exists() else None
    checks["leak_check"] = leak

    est = pd.DataFrame(rows)
    est.to_csv(out / "estimates.csv", index=False)

    # ------------------------------------------------------------------ table_e2.csv
    main_cols = pd.read_csv(repo / "audit" / "results" / "final_1223_v3" / "main_table.csv",
                            nrows=1).columns.tolist()
    fold_use = ("test-fold (OOF) scores; checkpoint chosen by the official validation bTWA on the selection half of "
                "the validation scenes, thresholds on the calibration half; mean of training seeds "
                + ",".join(map(str, seeds)))
    tab = []
    for r in rows:
        is_perm = r["id"] in ("V4-E2-PERM-F0S0", "V4-E2-TRUE-F0S0")
        tab.append(dict(id=r["id"], block="V4 E2 external method (PLAN section 4.3)" if not is_perm else
                        "V4 E2 leak check (PLAN section 4.3)", quantity=r["quantity"], unit=r["unit"],
                        policy="SmolVLA (LIBERO-10)", monitors=r["monitors"], inputs=r["inputs"], cutoff_calls=C25,
                        cutoff_env_steps=10 * C25,
                        pairing_or_population=POP if not is_perm else POP + "; only pairs of test fold 0",
                        scoring=SCORING, fold_use=fold_use if not is_perm else "fold 0, training seed 0 only",
                        n_pairs=r["n_pairs"], n_scenes=r["n_scenes"], n_tasks=r["n_tasks"], value=r["value"],
                        lo95=r["lo95"], hi95=r["hi95"], value_pts=round(100 * r["value"], 1),
                        lo_pts=round(100 * r["lo95"], 1), hi_pts=round(100 * r["hi95"], 1), interval=INTERVAL,
                        status=r["status"] if not (r["note"].startswith("descriptive") or r["note"].startswith(
                            "reference")) else r["status"] + "; " + r["note"], reading=r["reading"],
                        source_file=r["source_file"], source_selector=r["source_selector"], note=r["note"]))
    tdf = pd.DataFrame(tab)
    for c in main_cols:
        if c not in tdf:
            tdf[c] = ""
    tdf = tdf[main_cols]
    assert tdf.id.is_unique and tdf.id.str.startswith("V4-E2-").all()
    tdf.to_csv(out / "table_e2.csv", index=False)

    # ------------------------------------------------------------------ fits.csv
    srv = server_of_runs(e2 / "queue" / "queue.log")
    frows = []
    jobs = [("true", f, s, e2 / "runs") for f in FOLDS for s in PLANNED_SEEDS] + [("perm", 0, 0, e2 / "runs_perm")]
    for lab, f, s, rroot in jobs:
        if True:
            base = rroot / f"fold{f}" / "runs" / NAME / f"seed{s}"
            tj = json.loads((base / "timing.json").read_text()) if (base / "timing.json").exists() else {}
            for stg in ("detector", "predictor"):
                sd = base / stg
                if not sd.exists():
                    continue
                h = json.loads((sd / "validation_history.json").read_text()) if (sd / "validation_history.json").exists() else []
                at = [json.loads(x) for x in (sd / "adapter_timing.jsonl").read_text().splitlines()] if (sd / "adapter_timing.jsonl").exists() else []
                r = dict(labels=lab, fold=f, seed=s, stage=stg, finished=(sd / "final.pt").exists(),
                         steps=ckpt_step(sd / "final.pt") if (sd / "final.pt").exists() else None,
                         selected_step=ckpt_step(sd / "best.pt") if (sd / "best.pt").exists() else None,
                         wall_seconds=tj.get(f"{stg}_wall_seconds"),
                         process_seconds=sum(a.get("seconds_this_process", 0) for a in at),
                         latent_seconds=(at[-1].get("latent_cache") or {}).get("seconds") if at else None,
                         resumed=any(a.get("resumed_from") for a in at), gpu=";".join(sorted({a["gpu"] for a in at})),
                         server=srv.get((f, s), "") if lab == "true" else "D", started=tj.get("started"), ended=tj.get("finished"))
                for x in h:
                    r[f"val_bTWA_{x['step']}"] = x["bTWA"]
                    r[f"val_loss_{x['step']}"] = x["loss"]
                    r[f"val_protocol_{x['step']}"] = x["protocol"]
                if h:
                    b = max(h, key=lambda x: x["bTWA"])
                    r["best_bTWA_by_history"] = b["bTWA"]
                    r["best_step_by_history"] = b["step"]
                frows.append(r)
    fits = pd.DataFrame(frows)
    fits.to_csv(out / "fits.csv", index=False)
    checks["fits_finished"] = int(fits[(fits.stage == "predictor") & (fits.labels == "true")].finished.sum())
    fin = fits[fits.finished]
    checks["selected_step_matches_history"] = bool(
        (fin.selected_step.astype(float) == fin.best_step_by_history.astype(float)).all())

    # ------------------------------------------------------------------ checks.json / checks.md
    (out / "checks.json").write_text(json.dumps(checks, indent=1, default=str) + "\n")
    L = ["# V4 E2（ReAP，官方程式的改寫）的檢查（探索性）", "",
         f"- 由 `complementarity/scripts/v4_reap_eval.py` 產生；完成的 training seed：{seeds}。", "",
         "| 檢查 | 結果 | 內容 |", "|---|---|---|"]
    L.append(f"| Test 場景不參與訓練、選模與 calibration | {'通過' if checks['test_scenes_untouched_by_split_files'] else '未通過'} | "
             "五折的 train、calibration、validation 切分檔都不含該折 test fold 的 episode 或場景；train、test 與 "
             "`rq3_data.make_split` 相同；calibration 只含成功的 episode，calibration 與 validation 都只來自 validation "
             "場景、互不重疊。訓練時轉接程式與官方程式另有斷言（external_method.md 第 9.3 節），所有訓練都正常結束。 |")
    L.append(f"| 815 對都有分數 | {'通過' if not checks['pairs_missing'] else '未通過'} | "
             f"{checks['pairs']['n_pairs']} 對、{checks['pairs']['n_scenes']} 個場景、{checks['pairs']['n_tasks']} 個任務；"
             f"有分數的配對 {checks['pairs_scored']}；缺少 {len(checks['pairs_missing'])} 對 |")
    L.append(f"| M4、M7 的既有數字重現 | {'通過' if checks['anchors_reproduced_le_1e-9'] else '未通過'} | "
             f"點估計與區間上下界最大差 {checks['anchors_max_abs_diff']:.3g}（門檻 1e-9） |")
    L.append(f"| 選出的 checkpoint 與 validation 紀錄一致 | {'是' if checks['selected_step_matches_history'] else '否'} | "
             "每個 stage 的 best.pt 的 step 等於 validation bTWA 最高的那一步 |")
    L.append(f"| 外洩檢查（fold 0、seed 0，任務內置換標籤） | {'已做' if leak['done'] else '未做'} | 只作描述，見 table_e2.csv |")
    L += ["", "## 既有數字（M4、M7）", "", "| id | 重算 | 正式結果表 | 最大差 |", "|---|---|---|---|"]
    for k, v in anchors.items():
        L.append(f"| {k} | {v['point']:.6f} [{v['lo95']:.6f}, {v['hi95']:.6f}] | {v['official_point']:.6f} "
                 f"[{v['official_lo95']:.6f}, {v['official_hi95']:.6f}] | {v['max_abs_diff']:.3g} |")
    L += ["", "## 每折的切分（episode 數；test 的 episode 與場景數都應為 0）", "",
          "| fold | train | calibration | validation | test | 含 test 的列 |", "|---|---|---|---|---|---|"]
    for r in split_rows:
        bad = sum(r[f"{n}_test_rows"] + r[f"{n}_test_scenes"] for n in ("train", "calibration", "validation"))
        L.append(f"| {r['fold']} | {r['train_episodes']} | {r['calibration_episodes']} | {r['validation_episodes']} | "
                 f"{r['test_episodes']} | {bad} |")
    (out / "checks.md").write_text("\n".join(L) + "\n")

    # ------------------------------------------------------------------ manifest
    vers = {}
    for p in ("torch", "transformers", "numpy", "pandas", "av", "pyarrow", "scikit-learn", "pyyaml"):
        try:
            vers[p] = im.version(p)
        except Exception:  # noqa: BLE001
            vers[p] = None
    vers["python"] = platform.python_version()
    inputs = {"rq3/dataset.npz": RD.default_root() / "dataset.npz",
              "rq3/scores/main/lstm-M4-c25.npz": v3.score_path("M4", C25),
              "rq3/scores/main/lstm-M7-c25.npz": v3.score_path("M7", C25),
              "v4/e2/cache/frames224_index.npz": e2 / "cache" / "frames224_index.npz"}
    for f in FOLDS:
        for n in ("train", "calibration", "validation", "test", "normalization", "adapter"):
            inputs[f"v4/e2/data/fold{f}/{n}.json"] = e2 / "data" / f"fold{f}" / f"{n}.json"
    for f in FOLDS:
        for s in seeds:
            inputs[f"out/final_1223_v4/e2/scores/test_f{f}_s{s}.csv.gz"] = out / "scores" / f"test_f{f}_s{s}.csv.gz"
    if perm_csv.exists():
        inputs["out/final_1223_v4/e2/perm/perm_test_f0_s0.csv.gz"] = perm_csv
    man = dict(item="V4 E2: ReAP (adaptation of the official code) as the external multimodal failure detector, c = 25",
               status=STATUS, spec="docs/plan/PLAN_1223_V4.md sections 2, 4, 5, 6, 7, 8; "
                                   "docs/experiments/11_final_v4/external_method.md sections 8, 9",
               code=dict(url=REAP_URL, commit=REAP_COMMIT, licence="MIT", copied_into_repo=False),
               encoder=dict(name=DINO, revision=DINO_REVISION, precision="bf16"),
               repo_commit=git_head(repo), environment=vers,
               inputs={k: dict(sha256=sha256(Path(p))) for k, p in inputs.items() if Path(p).exists()},
               inputs_not_hashed={"v4/e2/cache/frames224.u8": "21.5 GB frame cache (deleted after E2); built by "
                                  "v4_reap_data.py frames from $COMP_WORK/frames, checked by its selftest",
                                  "v4/e2/cache/frames224_index.npz": "deleted with the cache; sha256 at the first "
                                  "evaluation run (2026-12-19 23:41 Taipei time): "
                                  "c9f33b97df444bb3a9b378d35a6b77315dafad04ad51088bc271f783856efacd"},
               settings=dict(c=C25, tol=TOL, n_boot=CP.N_BOOT, boot_seed=CP.BOOT_SEED, boot_scheme="init",
                             seeds_planned=list(PLANNED_SEEDS), seeds_finished=seeds, folds=list(FOLDS),
                             steps_per_stage=10000, effective_batch=64, micro_batch="64 x 1", lr=1e-4,
                             weight_decay=0.01, warmup=500, save_and_select_every=2000, augmentation=False,
                             calibration_seed=CAL_SEED, horizon_calls=1, horizon_env_steps=10,
                             leak_check_perm_seed=20261220, score="running max over calls 0..24 of the predictor "
                             "sigmoid"),
               n_runs=int(len(fits[(fits.stage == "predictor") & (fits.labels == "true")])),
               gpu_models_by_stage=fits[fits.labels == "true"].gpu.value_counts().to_dict(),
               train_seconds_total=float(np.nansum(fits[fits.labels == "true"].wall_seconds.astype(float))),
               leak_check_train_seconds=float(np.nansum(fits[fits.labels == "perm"].wall_seconds.astype(float))),
               deviations=DEVIATIONS,
               files=sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()),
               eval_seconds=None)
    man["eval_seconds"] = round(time.time() - t0, 1)
    (out / "manifest.json").write_text(json.dumps(man, indent=1, default=str) + "\n")
    print(tdf[["id", "n_pairs", "value_pts", "lo_pts", "hi_pts", "reading"]].to_string())
    print(json.dumps({k: v for k, v in checks.items() if k not in ("split_table", "anchors")}, indent=1, default=str))


if __name__ == "__main__":
    main()
