"""[exp-G0B] "π0 not yet re-run" mode (G0B_PI0_PENDING=1).

The SmolVLA (and π0.5) analyses must not wait for the π0 re-run (lead, 2026-11-20). With G0B_PI0_PENDING=1:
  * scripts/g0b_rep_pi0_pending.py writes results/rep_pi0/campaign_P3_level_table.csv with the SmolVLA rows computed
    by rep_pi0_analysis.section_P3 from results/rep alone and the π0 rows as explicit pending rows (value NaN, n_pairs 0,
    status = PENDING_TEXT), plus a summary.md and PI0_PENDING.txt; no π0 input is read.
  * rep_decomp.py and rep_pi05_analysis.py (minimal guarded edits) skip every π0 input and write pending rows / lines
    instead; with the flag off they run exactly as before.
  * replan / sensor / perturb_rep read only the SmolVLA rows of that P3 table, so they need no change.
Stage S-F later runs the real rep_pi0 pipeline (flag off) and re-runs what reads it.
"""
import os

import numpy as np

PENDING = os.environ.get("G0B_PI0_PENDING") == "1"
PENDING_TEXT = "pi0: NOT YET RE-RUN on GPU 1 (GPU-0 episodes excluded); filled in stage S-F"
FINAL_TEXT = "final"
P3_STATS = ["task_prior_pooled", "stac_single_q025_same_task", "replicate_reference_m1", "matched_stac_single_q025",
            "matched_stac_single_q050"]


def p3_pending_rows(group="campaign"):
    return [dict(policy="pi0", group=group, stat=k, value=np.nan, n_pairs=0, n_inits=0, init_lo=np.nan, init_hi=np.nan,
                 cut_calls=None, cut_steps=None, status=PENDING_TEXT) for k in P3_STATS]


def md_pending_row(n_cols):
    return ["pi0", PENDING_TEXT] + ["not yet re-run"] * (n_cols - 2)
