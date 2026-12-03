"""[exp-A] Per-call training-free chunk scores with the re-plan interval r as a parameter.

Copy of scripts/ownaudit_extra.py:feats (SmolVLA, r = 10 fixed there; that file and src/apdata/features.py are not
edited) with r as an argument. For r = 10 the output is asserted to be bit-identical to ownaudit_extra.feats
(scripts/rep_pi0_dataset.py, check on SmolVLA episodes).

Chunks C_k of call k: (6, H = 50, 7) in real action units (campaign field chunks_env); rows 0 = requested instruction /
noise eps0 (EXECUTED), 1 = empty instruction / eps0, 2-5 = requested instruction / eps1..eps4; S = rows 0, 2, 3, 4, 5.
Call k is made at env step r k and its chunk row 0 is executed for steps r k .. r k + r - 1, so the part of chunk k-1
that is still "in the future" when chunk k is made is C_{k-1}[r:H], aligned with C_k[0:H-r] (H - r overlapping steps:
40 for SmolVLA, r = 10; 45 for pi0, r = 5). Per call k (0 at k = 0 where call k-1 is needed):
  tce_k         = mean over the (H - r) x 7 overlap of (C_{k-1}[0, r:H] - C_k[0, 0:H-r])^2      (chunk-overlap error)
  stac_single_k = sum_{j <= k} tce_j                         (cumulative overlap error, "STAC-Single"; built downstream)
  stac_energy_k = energy distance between X = {C_{k-1}[i, r:H] flattened, i in S} and Y = {C_k[j, 0:H-r], j in S}
                  ((H - r) x 7 dimensions): 2 mean ||X_i - Y_j|| - mean_{i != i'} ||X_i - X_i'|| - mean_{j != j'}
                  ||Y_j - Y_j'||; the detector stac_energy = cumulative sum (built downstream)
  stac_multi_k  = mean over the 25 pairs (i, j in S) of mean((C_{k-1}[i, r:H] - C_k[j, 0:H-r])^2)
  samp_var_k    = mean over the whole H x 7 chunk of the variance (ddof 0) over the 5 rows S; samp_var_cum = cumsum
  instr_gap_k   = mean over H x 7 of (C_k[0] - C_k[1])^2
  acm_k         = sqrt(mean(C_k[0, 0:r]^2))   (RMS of the r executed actions)
Lean pi0 recording (campaign3b: 2 rows = requested/executed + empty instruction, no noise samples): only tce,
stac_single, acm and instr_gap are computable; stac_multi, stac_energy, samp_var (and samp_var_cum) are NaN = n/a.
Because pi0 makes twice as many calls per env step as SmolVLA, the cumulative scores of the two policies are sums over
different numbers of calls and are not on a common scale; all comparisons in the analysis are within one policy.
"""
from __future__ import annotations

import numpy as np

S_ROWS = [0, 2, 3, 4, 5]


SAMPLE_SCORES = ["stac_multi", "stac_energy", "samp_var"]   # need the noise-sample rows


def parse_rows(row_layout) -> dict:
    """Row roles from the campaign meta row_layout. Returns dict(exec=i, empty=j or None, samples=[rows with the
    requested instruction, executed row first]). Full SmolVLA / pi0 layout: 6 rows, samples [0, 2, 3, 4, 5]; lean pi0
    layout: 2 rows (0 requested / executed, 1 empty instruction), no noise samples."""
    rl = [str(x) for x in row_layout]
    ex = [i for i, x in enumerate(rl) if "EXECUTED" in x]
    em = [i for i, x in enumerate(rl) if "empty" in x]
    req = [i for i, x in enumerate(rl) if x.startswith("requested instruction")]
    assert len(ex) == 1 and ex[0] == 0 and len(em) <= 1 and ex[0] in req, rl
    return dict(exec=ex[0], empty=em[0] if em else None, samples=req, n_rows=len(rl))


def chunk_scores(Ch, r: int, row_layout=None) -> dict:
    """row_layout None = the 6-row layout. With fewer than 5 requested-instruction rows (lean pi0 files: 2 rows) the
    sample-based scores (stac_multi, stac_energy, samp_var) are NOT computable and returned as NaN arrays ('n/a')."""
    C_ = np.asarray(Ch).astype(np.float32)
    K, B, H, D = C_.shape
    roles = parse_rows(row_layout) if row_layout is not None else dict(exec=0, empty=1, samples=S_ROWS, n_rows=6)
    assert B == roles["n_rows"] and D == 7 and 0 < r < H, (C_.shape, roles)
    if roles["samples"] != S_ROWS:
        assert B == 2 and roles["empty"] == 1 and roles["samples"] == [0], roles
        out = {k: np.full(K, np.nan) for k in SAMPLE_SCORES}
        out["instr_gap"] = ((C_[:, 0] - C_[:, 1]).astype(np.float64) ** 2).mean((1, 2))
        c0 = C_[:, 0]
        tce = np.zeros(K, np.float32)
        if K > 1:
            tce[1:] = ((c0[:-1, r:] - c0[1:, : H - r]) ** 2).mean(1).mean(1)
        out["tce"] = tce
        out["acm"] = np.sqrt((c0[:, :r] ** 2).mean((1, 2)))
        return out
    assert B == 6, C_.shape
    S = C_[:, S_ROWS]
    sm = np.zeros(K, np.float64)
    en = np.zeros(K, np.float64)
    n = S.shape[1]
    off = ~np.eye(n, dtype=bool)
    for k in range(1, K):
        prev = S[k - 1][:, r:]
        cur = S[k][:, : H - r]
        d = prev[:, None] - cur[None, :]
        sm[k] = float((d.astype(np.float64) ** 2).mean())
        X = prev.reshape(n, -1).astype(np.float64)
        Y = cur.reshape(n, -1).astype(np.float64)
        dxy = np.linalg.norm(X[:, None] - Y[None], axis=-1)
        dxx = np.linalg.norm(X[:, None] - X[None], axis=-1)[off]
        dyy = np.linalg.norm(Y[:, None] - Y[None], axis=-1)[off]
        en[k] = 2 * dxy.mean() - dxx.mean() - dyy.mean()
    gap = ((C_[:, 0] - C_[:, 1]).astype(np.float64) ** 2).mean((1, 2))
    var = S.var(1).mean((1, 2))
    c0 = C_[:, 0]
    tce = np.zeros(K, np.float32)
    if K > 1:
        tce[1:] = ((c0[:-1, r:] - c0[1:, : H - r]) ** 2).mean(1).mean(1)
    acm = np.sqrt((c0[:, :r] ** 2).mean((1, 2)))
    return dict(stac_multi=sm, stac_energy=en, instr_gap=gap, samp_var=var.astype(np.float64), tce=tce, acm=acm)
