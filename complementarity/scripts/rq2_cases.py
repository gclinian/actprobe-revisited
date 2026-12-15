"""RQ2 part D2: case list of matched pairs in each overlap cell of STAC-Single x SAFE-LSTM at c = 13.

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES= nice -n 10 $COMP_PY -B complementarity/scripts/rq2_cases.py [--c 13]       # seconds, CPU

Writes $COMP_WORK/out/02_rq2/cases_c{c}.csv (one row per matched pair) and cases_c{c}_candidates.csv (the marked rows).

SAFE-LSTM is represented by its SEED ENSEMBLE: the per-call scores of the three training seeds of the test-fold model
are averaged, then the running max at c is taken (as comp.data seed 'ens'); tie rule |diff| <= 1e-6. The per-seed
judgements and their majority are listed as extra columns. STAC-Single: exact ties.

Columns:
  overlap_cell   both_right / only_stac_right / only_safe_right / both_wrong / tie (either detector ties)
  *_score_fail, *_score_success   raw scores at c;  *_pct_*  percentile in the calibration set of the test fold
                 (validation part of that fold, running at c; mid-rank, comp.fusion)
  margin_stac, margin_safe        percentile(failing) - percentile(successful): > 0 means right
  fail_type      failure type of the failing rollout (labels v3 of part 2); shown_as = name used in the report
  fail_t_event   env step of the failure event of the label (empty = no event)
  candidate      1 for up to 4 clear examples per (overlap cell, failure type): the largest selection margin, at most
                 one pair per scene. Selection margin: both_right min(m_stac, m_safe); only_stac_right
                 min(m_stac, -m_safe); only_safe_right min(-m_stac, m_safe); both_wrong min(-m_stac, -m_safe).
  candidate_rank 1 = clearest
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from comp import fusion as FU
from comp import pairs as CP

SHOWN = {"grasp_fail": "missed grasp", "lost_object": "dropped object", "stall": "stalled motion"}
N_CAND = 4


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--c", type=int, default=13)
    args = ap.parse_args()
    c = args.c
    od = Path(os.environ["COMP_WORK"]) / "out" / "02_rq2"
    od.mkdir(parents=True, exist_ok=True)
    m = FU.meta()
    keys, tf = m["keys"], m["test_fold"]
    n = len(keys)
    pos = {k: i for i, k in enumerate(keys)}

    # STAC-Single
    stac = FU.test_scores("stac_single", c)[0]
    stac_p = FU.percentiles("stac_single", c, "val")[0]
    # SAFE-LSTM seed ensemble: mean of the per-call scores of the three seeds, then running max at c
    z = FU.allfolds("safe_lstm")
    Fens = FU._rmax_at(z["scores"].mean(1), z["off"], c)                 # (5, 3000)
    safe = Fens[tf, np.arange(n)]
    safe_p = np.empty(n)
    for k in range(FU.N_FOLDS):
        idx = np.flatnonzero(tf == k)
        safe_p[idx] = FU.midrank(safe[idx], Fens[k, FU.calib_mask(c, k, "val")], FU.TOL_RAW["safe_lstm"])
    # check against comp.data's seed ensemble (cache of parts 1-3)
    from comp import data as CD
    ens_cd = CD.score_at("safe_lstm", c, "ens")
    max_dev = max(abs(ens_cd[k] - safe[i]) for i, k in enumerate(keys))

    P = CP.build_pairs(c)
    v_stac = CP.pair_values(dict(zip(keys, stac)), P, 0.0)
    v_safe = CP.pair_values(dict(zip(keys, safe)), P, FU.TOL_RAW["safe_lstm"])
    Vseed = CP.pair_value_matrix(FU.as_dicts(FU.test_scores("safe_lstm", c)), P, FU.TOL_RAW["safe_lstm"])
    lab = FU.failure_labels()
    fi = np.array([pos[k] for k in P.f_key])
    si = np.array([pos[k] for k in P.s_key])

    def cell_of(a, b):
        if a == 0.5 or b == 0.5:
            return "tie"
        return {(1, 1): "both_right", (1, 0): "only_stac_right", (0, 1): "only_safe_right",
                (0, 0): "both_wrong"}[(int(a), int(b))]

    df = P.table()
    df["test_fold"] = [f"seen_{tf[i]}" for i in fi]
    df["fail_type"] = [lab[k]["type"] for k in P.f_key]
    df["shown_as"] = df.fail_type.map(SHOWN).fillna("")
    df["fail_t_event"] = [lab[k]["t_event"] for k in P.f_key]
    df["stac_score_fail"], df["stac_score_success"] = stac[fi], stac[si]
    df["safe_ens_score_fail"], df["safe_ens_score_success"] = safe[fi], safe[si]
    df["stac_pct_fail"], df["stac_pct_success"] = stac_p[fi], stac_p[si]
    df["safe_pct_fail"], df["safe_pct_success"] = safe_p[fi], safe_p[si]
    df["stac_value"], df["safe_ens_value"] = v_stac, v_safe
    for s in FU.SEEDS:
        df[f"safe_seed{s}_value"] = Vseed[s]
    df["safe_majority_right"] = ((Vseed == 1).sum(0) >= 2).astype(int)
    df["overlap_cell"] = [cell_of(a, b) for a, b in zip(v_stac, v_safe)]
    df["margin_stac"] = df.stac_pct_fail - df.stac_pct_success
    df["margin_safe"] = df.safe_pct_fail - df.safe_pct_success
    ms, mf = df.margin_stac.to_numpy(), df.margin_safe.to_numpy()
    sel = {"both_right": np.minimum(ms, mf), "only_stac_right": np.minimum(ms, -mf),
           "only_safe_right": np.minimum(-ms, mf), "both_wrong": np.minimum(-ms, -mf)}
    df["selection_margin"] = [sel[cl][i] if cl in sel else np.nan for i, cl in enumerate(df.overlap_cell)]
    df["candidate"], df["candidate_rank"] = 0, 0
    for (cl, ft), g in df[df.overlap_cell != "tie"].groupby(["overlap_cell", "fail_type"]):
        g = g.sort_values(["selection_margin", "pair_id"], ascending=[False, True])
        g = g[g.selection_margin > 0].drop_duplicates("cell")
        for r, idx in enumerate(g.index[:N_CAND], start=1):
            df.loc[idx, "candidate"] = 1
            df.loc[idx, "candidate_rank"] = r
    df.to_csv(od / f"cases_c{c}.csv", index=False, float_format="%.6g")
    cand = df[df.candidate == 1].sort_values(["overlap_cell", "fail_type", "candidate_rank"])
    cand.to_csv(od / f"cases_c{c}_candidates.csv", index=False, float_format="%.6g")
    print(df.overlap_cell.value_counts().to_string())
    print(pd.crosstab(df.fail_type, df.overlap_cell).to_string())
    print(f"candidates: {len(cand)}; max |npz ensemble - comp.data ensemble| = {max_dev:.3g}")
    print(f"SAFE-LSTM ensemble same-scene AUROC at c={c}: {v_safe.mean():.4f}; STAC-Single {v_stac.mean():.4f}")


if __name__ == "__main__":
    sys.exit(main())
