"""Fixed early decision time conformal evaluation: decide once after k policy calls using the mean score of
the first k calls; threshold = split-conformal (1-alpha) quantile on a random half of SUCCESS episodes.
Reports FPR (held-out successes), TPR (wrong-task), and the fraction of wrong-task episodes whose first wrong-object
contact happens after the decision time (i.e. alarm is genuinely before contact).
Usage: python -m vlafd.early_conformal --data data/main --thumbs data/first_frames.npz --out results/pi05
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd.analyze import add_embedding_scores, add_semantic_gate, build_table, detectors, episode_stat
from vlafd.metrics import conformal_threshold

DETS = ["LowUncondGap (-d[req,empty])", "AltAmbiguity (-d[req,train/alt])", "OracleGate x LowGap [oracle]",
        "LLMGate(true scene) x LowGap [diagnostic]", "SemGatedLowGap [pre-reg. 17:45]", "GatedLowGap [PRIMARY]",
        "SampleDiversity (std over noise)", "TemporalInconsistency (STAC-lite)", "EmbeddingkNN-OOD"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/main")
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--out", default="results/pi05")
    args = ap.parse_args()
    dirs = sorted(str(p) for p in Path(args.data).iterdir() if p.is_dir())
    df, series = build_table(dirs)
    nom_succ = df[(df.kind == "nominal") & (df.label == "success")]
    cal_keys = set(nom_succ[nom_succ.init % 2 == 0].key)
    thumbs = dict(np.load(args.thumbs))
    add_embedding_scores(df, series, cal_keys, thumbs=thumbs)
    df = df[df.key.isin([k for k in df.key if "instr_novelty" in series[k]["sc"]])].reset_index(drop=True)
    df["in_bank"] = df.key.isin(cal_keys)
    add_semantic_gate(df, series, json.load(open("results/semgate_threshold.json"))["threshold"], "results/semantic_gate_cache.json")
    dets = detectors()
    settings = {"within-CF spatial": lambda d: (d.kind == "cf") & (d.suite == "spatial"),
                "within-CF long": lambda d: (d.kind == "cf") & (d.suite == "long"),
                "within-CF object": lambda d: (d.kind == "cf") & (d.suite == "object"),
                "within-CF all": lambda d: d.kind == "cf",
                "novel (CF+para)": lambda d: d.kind.isin(["cf", "para"]),
                "mixed": lambda d: ~d.in_bank}
    R = np.random.default_rng(0)
    rows = []
    for sname, m in settings.items():
        sub = df[m(df)]
        sub = sub[sub.label.isin(["success", "wrong_task"])]
        for k in [1, 3, 5]:
            sk = sub[sub.n_calls >= k]
            succ = sk[sk.label == "success"]; wr = sk[sk.label == "wrong_task"]
            if len(succ) < 8 or len(wr) < 2:
                continue
            for d in DETS:
                f = dets[d]
                ss = np.array([episode_stat(np.nan_to_num(f(series[x]["sc"]), nan=-1e9), k) for x in succ.key])
                sw = np.array([episode_stat(np.nan_to_num(f(series[x]["sc"]), nan=-1e9), k) for x in wr.key])
                tdec = 5 * (k - 1)  # env step at which the k-th call happens (decision uses calls 1..k)
                after = np.array([(pd.isna(t) or t > tdec) for t in wr.t_wrong_touch.values])
                for alpha in [0.1, 0.2]:
                    fpr, tpr, tpre = [], [], []
                    for _ in range(100):
                        perm = R.permutation(len(ss)); cal, te = ss[perm[: len(ss) // 2]], ss[perm[len(ss) // 2:]]
                        thr = conformal_threshold(cal, alpha)
                        fpr.append(np.mean(te > thr)); det = sw > thr
                        tpr.append(det.mean()); tpre.append((det & after).mean())
                    rows.append(dict(setting=sname, k=k, detector=d, alpha=alpha, fpr=np.mean(fpr), tpr=np.mean(tpr),
                                     tpr_before_touch=np.mean(tpre), n_succ=len(ss), n_wrong=len(sw)))
    out = pd.DataFrame(rows)
    out.to_csv(Path(args.out) / "early_conformal.csv", index=False)
    pd.set_option("display.width", 250)
    print(out[(out.alpha == 0.1) & (out.k.isin([1, 3]))].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
