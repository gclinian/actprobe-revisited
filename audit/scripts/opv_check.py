"""Experiment H, sanity check (iii): independent few-line recomputation of one cell.

Recomputes `<det>_global` at one alpha on one setting directly from the raw npz / json files, without any code
from opv_analysis.py or cv_lib.py: tau = split-conformal quantile (written out here, same formula as the repo's
fcp_tau) of the whole-episode max scores of the fold's VAL successes; a test episode is aborted after
t = (first call index with score >= tau) + 1 calls; summed over the folds.

Usage: python -B scripts/opv_check.py [--root results/audit_CV] [--setting pi0_libero] [--det stac_cumsum] [--alpha 0.15]
"""
import argparse
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]


def independent_cell(root, setting, det, alpha, folds=("seen_0", "seen_1", "seen_2", "seen_3", "seen_4")):
    lost = n_succ = 0
    saved = ftot = 0.0
    for f in folds:
        d = Path(root) / "baselines" / setting / f / det
        ve = json.loads((d / "val_episodes.json").read_text())
        vz = np.load(d / "val_scores.npz")
        vmax = np.array([vz[f"episode_{j}"].max() for j, e in enumerate(ve) if e["label"] == 0])
        n = len(vmax)
        tau = np.quantile(vmax, min(np.ceil((n + 1) * (1 - alpha)) / n, 1.0))
        te = json.loads((d / "episodes.json").read_text())
        tz = np.load(d / "scores.npz")
        for j, e in enumerate(te):
            s = tz[f"episode_{j}"]
            hit = np.nonzero(s >= tau)[0]
            if e["label"] == 0:
                n_succ += 1
                lost += len(hit) > 0
            else:
                ftot += e["length"]
                if len(hit):
                    saved += e["length"] - (hit[0] + 1)
    return dict(succ_lost=lost / n_succ, fail_saved=saved / ftot, n_succ_lost=int(lost), n_succ=int(n_succ),
                fail_time_saved=float(saved), fail_time_total=float(ftot))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(RUN / "results/audit_CV"))
    ap.add_argument("--setting", default="pi0_libero")
    ap.add_argument("--det", default="stac_cumsum")
    ap.add_argument("--alpha", type=float, default=0.15)
    a = ap.parse_args()
    print(json.dumps(independent_cell(a.root, a.setting, a.det, a.alpha), indent=1))
