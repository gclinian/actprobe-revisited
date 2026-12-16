"""Logistic-regression version of the one-update comparison (phase 2, addendum B6; EXPLORATORY, direction check only).

  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/ou_lr.py --cutoffs 13,25
  # then: ou_eval.py report --variants every,last,lr ...   (the file below is read as variant 'lr')

Model (one per cutoff and fold; deterministic, recorded as seed 0), following comp.rq3_models.SummaryLR:
  slot A   summary [mean, last, range] of the action chunks over calls 0..min(L, c)-1 (comp.rq3_data.summary_features)
  slot P   the same summary of the proprioception
  slot V0  the image features of call 0 (3,072)
  slot Vx  stale branch: V0 again; fresh branch: the image features of the last valid call min(L, c)-1
  plus the task one-hot. The rows of BOTH branches of every training episode are pooled to fit ONE model (each
  episode appears twice with the same label); standardisation and whitened PCA (at most 32 components per slot) are
  fitted on the pooled training rows (for A, P and V0 the two copies are identical, so this equals fitting on the
  training episodes once; for Vx both branches are pooled, as B6 says); C from comp.rq3_models.LR_C_GRID by the
  validation log loss computed on both branches of the validation episodes. Test labels are NaN in the fitting code
  (comp.rq3_data.fit_labels) and asserted unused.
  Every test episode is scored on both branches: uR (stale) and uF (fresh); NaN where the episode has fewer than c
  calls (as the current scores of U).

Output <root>/scores/main/ou-lr-c<c>.npz: keys, test_fold, seeds [0], n_calls, uR (1, N), uF (1, N), C (5,),
val_loss (5,); plus .meta.json (per fold: C, validation-loss grid, PCA components, time).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import json
import time
from pathlib import Path

import numpy as np

from comp import rq3_data as RD
from comp.rq3_models import SummaryLR

SLOTS = ["A", "P", "V0", "Vx"]


def feats(d: RD.Data, c: int, idx: np.ndarray) -> tuple:
    """(stale feats, fresh feats) dicts for the episodes idx."""
    ap = RD.summary_features(d, "M4", c, idx)                  # {"A": (n, 1050), "P": (n, 24)}
    V0 = np.asarray(d.V[idx, 0], np.float32)
    last = np.minimum(d.L[idx], c) - 1
    Vl = np.asarray(d.V[idx, last], np.float32)
    st = dict(A=ap["A"], P=ap["P"], V0=V0, Vx=V0)
    fr = dict(A=ap["A"], P=ap["P"], V0=V0, Vx=Vl)
    return st, fr


def pool(a: dict, b: dict) -> dict:
    return {k: np.concatenate([a[k], b[k]]) for k in a}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cutoffs", default="13,25")
    ap.add_argument("--root", default=None, help="default $COMP_WORK/ou")
    a = ap.parse_args()
    root = Path(a.root or RD.work_dir() / "ou")
    d = RD.load_dataset(None, RD.vis_path("dinov3_vitb16"), mmap_vis=False)
    for c in [int(x) for x in a.cutoffs.split(",")]:
        uR = np.full((1, d.N), np.nan)
        uF = np.full((1, d.N), np.nan)
        Cs, vls, meta = np.zeros(RD.N_FOLDS), np.zeros(RD.N_FOLDS), []
        for f in range(RD.N_FOLDS):
            t0 = time.time()
            sp = RD.make_split(d, f)
            sp.assert_fit_indices(sp.train, d.cell_id)
            sp.assert_fit_indices(sp.val, d.cell_id)
            y = RD.fit_labels(d, sp)
            assert np.isnan(y[sp.test]).all(), "test labels must be hidden from the fitting code"
            tr_s, tr_f = feats(d, c, sp.train)
            va_s, va_f = feats(d, c, sp.val)
            ytr = np.concatenate([y[sp.train], y[sp.train]])
            yva = np.concatenate([y[sp.val], y[sp.val]])
            ttr = np.concatenate([d.task_id[sp.train]] * 2)
            tva = np.concatenate([d.task_id[sp.val]] * 2)
            m = SummaryLR(SLOTS, d.n_tasks).fit(pool(tr_s, tr_f), ttr, ytr, pool(va_s, va_f), tva, yva)
            te_s, te_f = feats(d, c, sp.test)
            uR[0, sp.test] = m.predict(te_s, d.task_id[sp.test])
            uF[0, sp.test] = m.predict(te_f, d.task_id[sp.test])
            Cs[f], vls[f] = m.C, m.best_val_loss
            meta.append(dict(fold=f, C=m.C, val_loss=m.best_val_loss,
                             val_loss_grid={str(k): v for k, v in m.val_loss.items()},
                             pca_k={s: int(m.pre[s][2].n_components_) for s in SLOTS},
                             n_train_rows=int(len(ytr)), n_val_rows=int(len(yva)), time_s=time.time() - t0))
            print(f"c={c} fold {f}: C={m.C} val {m.best_val_loss:.4f} {time.time() - t0:.1f} s", flush=True)
        has = np.minimum(d.n_calls, RD.T_MAX) >= c
        uR[:, ~has] = np.nan
        uF[:, ~has] = np.nan
        assert np.isfinite(uR[:, has]).all() and np.isfinite(uF[:, has]).all()
        p = root / "scores" / "main" / f"ou-lr-c{c}.npz"
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(f".{p.stem}.tmp.npz")
        np.savez(tmp, keys=d.keys, test_fold=d.fold, seeds=np.array([0]), n_calls=d.n_calls, uR=uR, uF=uF, C=Cs,
                 val_loss=vls)
        tmp.replace(p)
        p.with_suffix(".meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
