"""Calibrate the semantic-gate threshold on LIBERO-90 instruction pairs (not used in any evaluation):
positives = rule-based paraphrases (templates different from the evaluation paraphrases),
negatives = two different LIBERO-90 tasks of the same scene. Threshold = midpoint of the max-balanced-accuracy
plateau containing the first argmax (round 2; see plateau_midpoint).
Usage: python -m vlafd.semgate_calib --out results/semgate_threshold.json
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict

import numpy as np

from vlafd import specs as S
from vlafd.semantic_gate import SemanticGate


def paraphrase(instr: str) -> list[str]:
    outs = [f"please {instr}", f"could you {instr}?"]
    s2 = instr.replace("pick up", "lift").replace("place it", "set it").replace("put ", "set ")
    if s2 != instr:
        outs.append(s2)
    return outs


def hard_paraphrase(instr: str) -> list[str]:
    """Round 2: harder rule-based rewrites (verb change, object-first reordering, dropped 'pick up').
    Deliberately disjoint from the evaluation templates (which use 'into', 'onto', 'grab', 'drop', 'move ... to')."""
    outs = []
    m = re.match(r"pick up the (.+?) and place it (.+)$", instr)
    if m:
        o, dst = m.groups()
        outs += [f"take the {o} and set it {dst}", f"place the {o} {dst}", f"the {o} should end up {dst}"]
    m = re.match(r"put the (.+?) (on|in|on top of|inside|under|to the right of|to the left of) (.+)$", instr)
    if m and not outs:
        o, rel, dst = m.groups()
        outs += [f"place the {o} {rel} {dst}", f"set the {o} {rel} {dst}", f"the {o} should end up {rel} {dst}"]
    m = re.match(r"turn on the (.+)$", instr)
    if m:
        outs += [f"switch on the {m.group(1)}", f"switch the {m.group(1)} on"]
    m = re.match(r"open the (.+)$", instr)
    if m:
        outs += [f"pull open the {m.group(1)}"]
    m = re.match(r"close the (.+)$", instr)
    if m:
        outs += [f"shut the {m.group(1)}"]
    return outs


GRID = np.linspace(0.001, 0.999, 999)


def bacc_at(pos, neg, t):
    """Balanced accuracy of 'same task iff P(same) >= t' (positives = same-task pairs)."""
    return float(0.5 * ((pos >= t).mean() + (neg < t).mean()))


def plateau_midpoint(pos, neg, grid=GRID, tol=1e-12):
    """Round-2 threshold rule (fixed by the research lead before any sensitivity numbers): on `grid`, take the
    contiguous run of grid points whose balanced accuracy is within `tol` of the maximum and that contains the first
    argmax; threshold = midpoint of that run (threshold_first = the first argmax, the round-1 rule on this grid)."""
    b = np.array([bacc_at(pos, neg, t) for t in grid])
    i0 = int(np.argmax(b))
    at_max = np.abs(b - b.max()) <= tol
    lo = i0
    while lo > 0 and at_max[lo - 1]:
        lo -= 1
    hi = i0
    while hi < len(grid) - 1 and at_max[hi + 1]:
        hi += 1
    return dict(rule="plateau_midpoint", threshold=float(0.5 * (grid[lo] + grid[hi])), threshold_first=float(grid[i0]),
                plateau_lo=float(grid[lo]), plateau_hi=float(grid[hi]), balanced_acc_max_grid=float(b.max()),
                grid=f"linspace({grid[0]:g},{grid[-1]:g},{len(grid)})", n_grid_at_max=int(at_max.sum()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="results/semantic_gate_cache.json")
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--hard", action="store_true", help="add round-2 harder calibration paraphrases")
    args = ap.parse_args()
    scenes = defaultdict(list)
    for p in sorted((S.BDDL_ROOT / "libero_90").glob("*.bddl")):
        m = re.match(r"([A-Z_]+SCENE\d+)_", p.name)
        scenes[m.group(1)].append(S.lang_from_fname(p.name))
    g = SemanticGate(args.cache, model=args.model)
    pos, neg = [], []
    R = np.random.default_rng(0)
    for sc, ins in scenes.items():
        ins = sorted(set(ins))
        for a in ins:
            for pa in paraphrase(a)[:2] + (hard_paraphrase(a) if args.hard else []):
                pos.append(g.p_same(pa, a))
        for i in range(len(ins)):
            for j in range(len(ins)):
                if i != j and R.random() < 0.5:
                    neg.append(g.p_same(ins[i], ins[j]))
    g.save()
    pos, neg = np.array(pos), np.array(neg)
    cal = plateau_midpoint(pos, neg)
    t = cal["threshold"]
    res = dict(model=args.model, hard=args.hard, threshold=t, rule=cal["rule"], threshold_first=cal["threshold_first"],
               plateau_lo=cal["plateau_lo"], plateau_hi=cal["plateau_hi"], grid=cal["grid"],
               balanced_acc=bacc_at(pos, neg, t), balanced_acc_max_grid=cal["balanced_acc_max_grid"],
               n_grid_at_max=cal["n_grid_at_max"],
               n_pos=len(pos), n_neg=len(neg),
               pos_median=float(np.median(pos)), neg_median=float(np.median(neg)),
               tpr=float((pos >= t).mean()), tnr=float((neg < t).mean()))
    json.dump(res, open(args.out, "w"), indent=1)
    print(res)


if __name__ == "__main__":
    main()
