"""Diagnostic: P(same task) of both LLM judges for every distinct (request, scene training instruction) pair of the
evaluation episodes, kind 'para' (should be HIGH) and 'cf' (should be LOW). Same argument order as the gates
(request, training instruction). Writes a per-pair CSV and a per (judge, threshold, kind, suite) summary CSV.
Usage: python -m vlafd.llm_judge_eval --episodes results/round2/pi05_test/episodes.csv --out results/round2/llm_judge_eval_pairs.csv
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from vlafd.semantic_gate import SemanticGate

JUDGES = {  # name -> (model, cache, {threshold name: threshold json})
    "1.5B": ("Qwen/Qwen2.5-1.5B-Instruct", "results/semantic_gate_cache.json",
             {"r1": "results/semgate_threshold.json", "hard": "results/semgate_threshold_1p5b_hard.json"}),
    "7B": ("Qwen/Qwen2.5-7B-Instruct", "results/semantic_gate_cache_7b.json",
           {"hard": "results/semgate_threshold_7b.json", "easy": "results/semgate_threshold_7b_easy.json"}),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", default="results/round2/pi05_test/episodes.csv")
    ap.add_argument("--out", default="results/round2/llm_judge_eval_pairs.csv")
    args = ap.parse_args()
    d = pd.read_csv(args.episodes)
    d = d[d.kind.isin(["para", "cf"])]
    pairs = d.groupby(["kind", "suite", "req_instr", "train_instr"]).size().rename("n_episodes").reset_index()
    summ = []
    for jn, (model, cache, thrs) in JUDGES.items():
        g = SemanticGate(cache, model=model)
        col = f"p_same_{jn}"
        pairs[col] = [g.p_same(r, t) for r, t in zip(pairs.req_instr, pairs.train_instr)]
        g.save()
        for tn, tp in thrs.items():
            tau = json.load(open(tp))["threshold"]
            # correct side: para -> p >= tau (judged same task = seen); cf -> p < tau (judged different = novel)
            ok = np.where(pairs.kind == "para", pairs[col] >= tau, pairs[col] < tau)
            pairs[f"correct_{jn}_{tn}thr"] = ok
            for (kd, su), gk in pairs.assign(_ok=ok).groupby(["kind", "suite"]):
                summ.append(dict(judge=jn, threshold_name=tn, threshold=tau, kind=kd, suite=su, n_pairs=len(gk),
                                 n_episodes=int(gk.n_episodes.sum()), median_p=float(gk[col].median()),
                                 frac_correct_pairs=float(gk._ok.mean()),
                                 frac_correct_episodes=float((gk._ok * gk.n_episodes).sum() / gk.n_episodes.sum())))
            for kd, gk in pairs.assign(_ok=ok).groupby("kind"):
                summ.append(dict(judge=jn, threshold_name=tn, threshold=tau, kind=kd, suite="all", n_pairs=len(gk),
                                 n_episodes=int(gk.n_episodes.sum()), median_p=float(gk[col].median()),
                                 frac_correct_pairs=float(gk._ok.mean()),
                                 frac_correct_episodes=float((gk._ok * gk.n_episodes).sum() / gk.n_episodes.sum())))
    pairs.to_csv(args.out, index=False)
    s = pd.DataFrame(summ)
    s.to_csv(args.out.replace(".csv", "_summary.csv"), index=False)
    pd.set_option("display.width", 250)
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
