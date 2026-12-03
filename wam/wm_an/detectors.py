"""[exp-an] Training-free detectors: one score per policy call, fixed sign (higher = more failure-like).

stac        : official lib.methods.stac.score_episodes(variant="cumsum") = cumulative sum of TCE (STAC-Single).
tce_runmax  : running maximum of TCE.
acm_runmean : running mean of ACM.
task_prior  : lookup table (n_fail + 1) / (n + 2) of the task on the TRAINING split; global training failure rate
              (unsmoothed) for tasks absent from training (E/scripts/cv_baselines.py, ownaudit_baselines.py).
              Constant over the episode.
clock       : call index k (0-based), as E/scripts/cv_baselines.py step_index.
"""
from __future__ import annotations

import numpy as np

from wm_an.dataset import official_lib


def free_scores(det, eps, train):
    """List of per-call float64 score arrays for the episodes `eps`; `train` = training episodes of the fold."""
    official_lib()
    from lib.data import METRIC_KEYS, PAPER_FEAT_IDX
    assert [METRIC_KEYS[i] for i in PAPER_FEAT_IDX] == ["action_norm", "chunk_mse"]
    if det == "stac":
        from lib.methods import stac
        # raw is the 2-feature subset [action_norm, chunk_mse]; stac reads column METRIC_KEYS.index("chunk_mse") = 1,
        # which is chunk_mse in the subset too (asserted).
        assert stac.CHUNK_MSE_IDX == 1 and PAPER_FEAT_IDX[1] == 1
        res = stac.score_episodes(eps, variant="cumsum")
        out = [np.asarray(r["scores"], np.float64) for r in res]
        for o, e in zip(out, eps):
            assert np.allclose(o, np.cumsum(e["raw"][:, 1].astype(np.float32)), rtol=0, atol=0)
        return out
    if det == "tce_runmax":
        return [np.maximum.accumulate(e["raw"][:, 1].astype(np.float64)) for e in eps]
    if det == "acm_runmean":
        return [np.cumsum(e["raw"][:, 0].astype(np.float64)) / np.arange(1, e["length"] + 1) for e in eps]
    if det == "clock":
        return [np.arange(e["length"], dtype=np.float64) for e in eps]
    if det == "task_prior":
        cnt = {}
        for e in train:
            n, f = cnt.get(e["task_id"], (0, 0))
            cnt[e["task_id"]] = (n + 1, f + int(e["label"]))
        prior = {t: (f + 1) / (n + 2) for t, (n, f) in cnt.items()}
        glob = float(np.mean([int(e["label"]) for e in train]))
        return [np.full(e["length"], prior.get(e["task_id"], glob), np.float64) for e in eps]
    raise ValueError(det)
