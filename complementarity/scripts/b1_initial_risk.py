"""Phase 2, batch 1, addendum A6 (EXPLORATORY): initial-risk check. Before the first action is executed, can the
outcome of an episode be predicted?

Inputs of call 0 only: P0 = P[:, 0, :] (the 8 proprioception values the policy read at call 0) and V0 = the image slot
of call 0 (3,072 values: agent and wrist camera, CLS and patch mean of the frozen DINOv3 ViT-B/16). Three nested L2
logistic regressions (comp.rq3_models.SummaryLR, the RQ3 logistic-regression probe):
  model 1  task one-hot only
  model 2  task + P0
  model 3  task + P0 + V0
Folds and validation scenes from comp.rq3_data.make_split (the RQ3 splits; the fitting code gets NaN for every test
label, comp.rq3_data.fit_labels); standardisation and whitened PCA (at most 32 components per modality) fitted on the
training scenes only; C from comp.rq3_models.LR_C_GRID by validation log loss. Target: final failure of all 3,000
episodes (scenes that always succeed or always fail are kept); out-of-fold predictions (each episode predicted by the
model of its test fold).

Metrics: test log loss and Brier score of each model over the 3,000 episodes; differences model 2 - model 1,
model 3 - model 2, model 3 - model 1 (negative = the added input lowers the loss). Intervals: the same 2,000 resamples
as every phase-1 number (comp.pairs.boot_weights): scene bootstrap = weight w_scene on every episode of the scene;
task bootstrap = weight m on every episode of a task drawn m times.
Supplementary: within-scene, cross-scene and same-task AUROC of each model's risk score with comp.pairing.
Before the image-feature file is read, its sha256 is compared with the value recorded in run_info.json by
"b1_pairing.py freeze"; the script stops if they differ.

  source complementarity/env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 10 $COMP_PY -B complementarity/scripts/b1_initial_risk.py
Outputs: $COMP_WORK/out/06_pairing/initial_risk.csv, initial_risk_models.csv, initial_risk_identity.csv,
         $COMP_WORK/pairing/initial_risk_predictions.npz
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from comp import pairs as CP, pairing as PG, rq3_data as RD
from comp.rq3_models import SummaryLR, LR_C_GRID, PCA_K

MODELS = {"model 1: task": [], "model 2: task + P0": ["P0"], "model 3: task + P0 + V0": ["P0", "V0"]}
DIFFS = (("model 2: task + P0", "model 1: task"), ("model 3: task + P0 + V0", "model 2: task + P0"),
         ("model 3: task + P0 + V0", "model 1: task"))
EPS_CLIP = 1e-15


def out_dir() -> Path:
    p = RD.work_dir() / "out" / "06_pairing"
    p.mkdir(parents=True, exist_ok=True)
    return p


def identity_check(d: RD.Data, P0: np.ndarray, V0: np.ndarray) -> pd.DataFrame:
    """Per task: largest within-scene spread (max - min over replicates, max over dimensions and scenes) of P0 and V0,
    for the replicates of set E and for all episodes; the scene is the unit of the check only if they are identical."""
    rows = []
    for t in range(d.n_tasks):
        for subset in ("E", "all"):
            m = (d.task_id == t) & ((d.in_E == 1) if subset == "E" else True)
            sp_p, sp_v, cos, n_cells, n_diff_p, n_diff_v = 0.0, 0.0, 0.0, 0, 0, 0
            for g in np.unique(d.cell_id[m]):
                ii = np.flatnonzero(m & (d.cell_id == g))
                if len(ii) < 2:
                    continue
                n_cells += 1
                p = P0[ii].astype(np.float64)
                v = V0[ii].astype(np.float64)
                rp = float((p.max(0) - p.min(0)).max())
                rv = float((v.max(0) - v.min(0)).max())
                vn = v / np.linalg.norm(v, axis=1, keepdims=True)
                cd = float((1 - vn @ vn.T).max())
                sp_p, sp_v, cos = max(sp_p, rp), max(sp_v, rv), max(cos, cd)
                n_diff_p += int(rp > 0)
                n_diff_v += int(rv > 0)
            rows.append(dict(task=str(d.tasks[t]), episodes=subset, n_scenes_with_replicates=n_cells,
                             P0_max_within_scene_range=sp_p, n_scenes_P0_not_identical=n_diff_p,
                             V0_max_within_scene_range=sp_v, n_scenes_V0_not_identical=n_diff_v,
                             V0_max_within_scene_cosine_distance=cos))
    return pd.DataFrame(rows)


def weighted_dist(x: np.ndarray, cell: np.ndarray, W: np.ndarray) -> np.ndarray:
    """(K, B) bootstrap distribution of the episode mean of x (K, N) with weight W[b, cell of the episode]."""
    G = W.shape[1]
    x = np.atleast_2d(x)
    n = np.bincount(cell, minlength=G).astype(float)
    s = np.stack([np.bincount(cell, weights=v, minlength=G) for v in x])
    return (s @ W.T) / (W @ n)[None, :]


VIS_KEY = "vis_dinov3_vitb16.npy (initial-risk check)"   # key written by b1_pairing.py freeze


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def check_vis_frozen(vis: Path) -> str:
    """The image-feature file must be the one recorded in run_info.json at freeze time; stop otherwise."""
    ri = json.loads((out_dir() / "run_info.json").read_text())
    rec = ri["sha256"][VIS_KEY]
    got = sha256(vis)
    assert got == rec, f"input changed since freeze: {vis.name} sha256 {got} != recorded {rec}"
    print(f"sha256 of {vis.name} matches run_info.json: {got}")
    return got


def main():
    t0 = time.time()
    vis = RD.vis_path("dinov3_vitb16")
    check_vis_frozen(vis)                              # before the file is read
    d = RD.load_dataset(vis=vis, mmap_vis=True)
    P0 = np.asarray(d.P[:, 0, :], np.float32)
    V0 = np.asarray(d.V[:, 0, :], np.float32)
    assert np.isfinite(P0).all() and np.isfinite(V0).all()
    feats_all = {"P0": P0, "V0": V0}
    ident = identity_check(d, P0, V0)
    ident.to_csv(out_dir() / "initial_risk_identity.csv", index=False)
    print(ident.to_string())

    y = d.fail.astype(float)
    pred = {k: np.full(d.N, np.nan) for k in MODELS}
    mrows = []
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        yfit = RD.fit_labels(d, sp)                    # NaN on every test episode
        assert np.isnan(yfit[sp.test]).all()
        for name, slots in MODELS.items():
            ftr = {s: feats_all[s][sp.train] for s in slots}
            fva = {s: feats_all[s][sp.val] for s in slots}
            pr = SummaryLR(slots, d.n_tasks, k=PCA_K, c_grid=LR_C_GRID).fit(
                ftr, d.task_id[sp.train], yfit[sp.train], fva, d.task_id[sp.val], yfit[sp.val])
            pred[name][sp.test] = pr.predict({s: feats_all[s][sp.test] for s in slots}, d.task_id[sp.test])
            mrows.append(dict(model=name, fold=f, C=pr.C, val_log_loss=pr.best_val_loss,
                              val_loss_grid=json.dumps({str(k): v for k, v in pr.val_loss.items()}),
                              pca_components=json.dumps({s: int(pr.pre[s][2].n_components_) for s in slots}),
                              n_train=len(sp.train), n_val=len(sp.val), n_test=len(sp.test),
                              n_train_scenes=len(sp.train_cells), n_val_scenes=len(sp.val_cells),
                              n_test_scenes=len(sp.test_cells)))
    pd.DataFrame(mrows).to_csv(out_dir() / "initial_risk_models.csv", index=False)
    for k, p in pred.items():
        assert np.isfinite(p).all(), k
    np.savez(RD.work_dir() / "pairing" / "initial_risk_predictions.npz", keys=d.keys,
             **{k.split(":")[0].replace(" ", "_"): v for k, v in pred.items()})

    # ---- losses with scene / task intervals
    W = CP.boot_weights()
    names = list(MODELS)
    rows = []
    for metric in ("test log loss", "test Brier score"):
        L = []
        for k in names:
            p = np.clip(pred[k], EPS_CLIP, 1 - EPS_CLIP)
            L.append(-(y * np.log(p) + (1 - y) * np.log(1 - p)) if metric == "test log loss" else (pred[k] - y) ** 2)
        L = np.stack(L)
        dist = {sc: weighted_dist(L, d.cell_id, W[sc]) for sc in ("init", "task")}
        items = [(k, np.eye(len(names))[i]) for i, k in enumerate(names)]
        items += [(f"{a} minus {b}", np.eye(len(names))[names.index(a)] - np.eye(len(names))[names.index(b)])
                  for a, b in DIFFS]
        for lab, wv in items:
            r = dict(analysis="initial risk (A6)", quantity=metric, item=lab, point=float(wv @ L.mean(1)))
            for sc in ("init", "task"):
                bt = wv @ dist[sc]
                for lv, suf in ((0.95, ""), (0.975, "_975")):
                    lo, hi = CP.percentile_ci(bt, lv)
                    r[f"{sc}_lo{suf}"], r[f"{sc}_hi{suf}"] = lo, hi
            r.update(n_episodes=d.N, n_scenes=len(np.unique(d.cell_id)), n_tasks=d.n_tasks, n_pairs=np.nan,
                     status="main (addendum A6)")
            rows.append(r)
    # ---- supplementary: AUROC of the risk scores under the three pairings (comp.pairing), both cutoffs
    for c in (13, 25):
        T = PG.eligible_pairs(c)
        for pn in ("within", "cross", "same_task"):
            Tn = T.pairing(pn)
            est = {k: PG.estimate(PG.pair_values_seeds(pred[k][None, :], Tn, PG.TOL), Tn) for k in names}
            for lab, e in [(k, est[k]) for k in names] + [(f"{a} minus {b}", est[a] - est[b]) for a, b in DIFFS]:
                r = e.row()
                rows.append(dict(analysis="initial risk (A6)", quantity=f"AUROC, {PG.PAIRING_LABEL[pn]} pairs, c={c}",
                                 item=lab, point=r["point"],
                                 **{k: r[k] for k in r if k.startswith(("init_", "task_"))},
                                 n_episodes=np.nan, n_scenes=r["n_scenes"], n_tasks=r["n_tasks"],
                                 n_pairs=r["n_pairs"], status="supplementary"))
    # base rate for orientation
    rows.append(dict(analysis="initial risk (A6)", quantity="failure rate (all 3,000 episodes)", item="data",
                     point=float(y.mean()), n_episodes=d.N, status="descriptive"))
    df = pd.DataFrame(rows)
    df.insert(0, "label", "EXPLORATORY (phase 2, addendum A6)")
    df.to_csv(out_dir() / "initial_risk.csv", index=False)
    print(df[["quantity", "item", "point", "init_lo", "init_hi", "task_lo", "task_hi", "status"]].to_string())
    print(pd.DataFrame(mrows)[["model", "fold", "C", "val_log_loss", "pca_components"]].to_string())
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
