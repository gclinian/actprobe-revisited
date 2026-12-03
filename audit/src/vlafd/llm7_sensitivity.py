"""Sensitivity of the 7B-judge-gated results to the judge threshold tau7 (pi0.5 by default).
All scoring goes through vlafd.round2 (prepare, add_llm_gate, gate_table, detectors_r2, auroc_table, early_conformal);
only the 7B gate is recomputed per tau7. LLM answers come from the cache (no model is loaded).
Usage: python -m vlafd.llm7_sensitivity --data data/main --out results/round2/llm7_threshold_sensitivity.csv
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from vlafd import round2 as R2

DETS = ["TrueScene+LLM7B x InvTrain", "TrueScene+LLM7B x LowGap", "Retrieval+LLM7B x LowGap", "TrueScene+LLM7B (gate only)"]
# fixed references (do not depend on tau7; repeated per tau7 as a check that they stay constant)
REF_DETS = ["Oracle x InvTrain", "Oracle x LowGap", "LowUncondGap"]
CONF_DETS = ["TrueScene+LLM7B x InvTrain", "TrueScene+LLM7B x LowGap", "Retrieval+LLM7B x LowGap"] + REF_DETS
SETTINGS = ["mixed", "novel(CF+para)"]


def tau_list(extra=True):
    """(role, tau) pairs: the requested values, then (clearly labelled) extra values."""
    c = json.load(open(R2.THR7_FILE))
    assert c.get("rule") == "plateau_midpoint", c
    out = [("old_first_argmax_coarse_grid", 0.01), ("plateau_midpoint", c["threshold"]), ("plateau_hi", c["plateau_hi"]),
           ("natural_0.5", 0.5)]
    if extra:
        # extra, not the rule: midpoint / upper end of the fine-grid bacc run that contains 0.01 (the old plateau)
        out += [("extra_run_containing_0.01_midpoint", 0.1385), ("extra_run_containing_0.01_hi", 0.268)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/main")
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--n_boot", type=int, default=300)
    ap.add_argument("--out", default="results/round2/llm7_threshold_sensitivity.csv")
    ap.add_argument("--no_extra", action="store_true")
    args = ap.parse_args()
    df, series, _ = R2.prepare(args.data, args.thumbs, tau7=None)
    sets_all = R2.settings_r2()
    sets = {s: sets_all[s] for s in SETTINGS}
    rows = []
    done = {}
    for role, tau in tau_list(not args.no_extra):
        if tau in done:  # identical value under another role: copy the rows
            rows += [dict(r, tau_role=role) for r in done[tau]]
            continue
        R2.add_llm_gate(df, series, tau, R2.CACHE7, R2.LLM7, "llm7")
        rr = []
        gt = R2.gate_table(df, series)
        g = gt[(gt.gate == "TrueScene+LLM7B") & gt.group.isin(["para", "cf"])]
        for _, r in g.iterrows():
            rr.append(dict(section="frac_flagged_novel", item=f"{r.group}", setting=f"suite={r.suite}",
                           value=r.frac_novel, n=r.n_finite))
        avail = set.intersection(*[set(series[k]["sc"].keys()) for k in df.key])
        dets, _ = R2.detectors_r2(avail)
        dets = {n: dets[n] for n in DETS + REF_DETS}
        tab = R2.auroc_table(df, series, dets, sets, ks=(1,), n_boot=args.n_boot, target="outcome_strict")
        for _, r in tab.iterrows():
            rr.append(dict(section="auroc_k1_outcome_strict", item=r.detector, setting=r.setting, value=r.auroc,
                           ci_lo=r.ci_lo, ci_hi=r.ci_hi, n_pos=r.n_pos, n_neg=r.n_neg))
        ec = R2.early_conformal(df, series, dets, {"mixed": sets["mixed"]}, CONF_DETS, ks=(1,), alphas=(0.1,),
                                target="outcome_strict")
        for _, r in ec.iterrows():
            for m in ["fpr", "tpr"]:
                rr.append(dict(section=f"early_conformal_k1_a0.1_outcome_strict_{m}", item=r.detector, setting=r.setting,
                               value=r[m], n_pos=r.n_pos, n_neg=r.n_neg))
        rr = [dict(r, tau7=tau) for r in rr]
        done[tau] = rr
        rows += [dict(r, tau_role=role) for r in rr]
    out = pd.DataFrame(rows)[["tau_role", "tau7", "section", "item", "setting", "value", "ci_lo", "ci_hi", "n_pos", "n_neg", "n"]]
    out.to_csv(args.out, index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    out["v"] = out.value.map(lambda v: f"{v:.3f}") + np.where(out.ci_lo.notna(), " [" + out.ci_lo.map(lambda v: f"{v:.3f}")
                                                               + "," + out.ci_hi.map(lambda v: f"{v:.3f}") + "]", "")
    print(out.pivot_table(index=["section", "item", "setting"], columns=["tau_role"], values="v", aggfunc="first",
                          sort=False).to_string())
    print("SENS_DONE")


if __name__ == "__main__":
    main()
