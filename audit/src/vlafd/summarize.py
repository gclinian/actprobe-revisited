"""Report tables with bootstrap CIs + distribution figure. Run after analyze.py (reuses its functions).
Usage: python -m vlafd.summarize --data data/main --thumbs data/first_frames.npz --out results --figs figures [--tag pi05]
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from vlafd.analyze import add_embedding_scores, add_semantic_gate, build_table, detectors, episode_stat  # noqa: E402
from vlafd.metrics import auroc  # noqa: E402

MAIN_DETS = ["GatedLowGap [PRIMARY]", "SemGatedLowGap [pre-reg. 17:45]", "SemanticNovelty (LLM gate only)",
             "LLMGate(true scene) x LowGap [diagnostic]", "OracleGate x LowGap [oracle]", "LowUncondGap (-d[req,empty])", "HighUncondGap (+d[req,empty])",
             "AltAmbiguity (-d[req,train/alt])", "PriorConflict (gated)", "LowLangAttention (-attn task)",
             "InstructionNovelty (retrieval)", "SampleDiversity (std over noise)", "TemporalInconsistency (STAC-lite)",
             "EmbeddingkNN-OOD", "Gate x SampleDiversity", "Gate x TemporalIncons."]


def boot_ci(y, s, n=500, rng=0):
    R = np.random.default_rng(rng)
    y = np.asarray(y, bool); s = np.asarray(s, float)
    ok = np.isfinite(s); y, s = y[ok], s[ok]
    pos, neg = np.flatnonzero(y), np.flatnonzero(~y)
    if len(pos) < 2 or len(neg) < 2:
        return np.nan, np.nan, np.nan
    vals = []
    for _ in range(n):
        idx = np.concatenate([R.choice(pos, len(pos)), R.choice(neg, len(neg))])
        vals.append(auroc(y[idx], s[idx]))
    return auroc(y, s), np.nanpercentile(vals, 2.5), np.nanpercentile(vals, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/main")
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--out", default="results")
    ap.add_argument("--figs", default="figures")
    ap.add_argument("--tag", default="pi05")
    args = ap.parse_args()
    out, figs = Path(args.out), Path(args.figs)
    dirs = sorted(str(p) for p in Path(args.data).iterdir() if p.is_dir())
    df, series = build_table(dirs)
    nom_succ = df[(df.kind == "nominal") & (df.label == "success")]
    cal_keys = set(nom_succ[nom_succ.init % 2 == 0].key)
    thumbs = dict(np.load(args.thumbs)) if Path(args.thumbs).exists() else None
    add_embedding_scores(df, series, cal_keys, thumbs=thumbs)
    df = df[df.key.isin([k for k in df.key if "instr_novelty" in series[k]["sc"]])].reset_index(drop=True)
    df["in_bank"] = df.key.isin(cal_keys)
    import json as _json
    if Path("results/semgate_threshold.json").exists():
        add_semantic_gate(df, series, _json.load(open("results/semgate_threshold.json"))["threshold"],
                          "results/semantic_gate_cache.json")
    expl_f = out / "freeze_exploration_episodes.csv"
    expl = set(pd.read_csv(expl_f).key) if expl_f.exists() else set()
    df["phase"] = np.where(df.key.isin(expl), "exploration", "confirmation")
    settings = {
        "mixed (all suites)": lambda d: ~d.in_bank,
        "mixed, confirmation only": lambda d: ~d.in_bank & (d.phase == "confirmation"),
        "novel instr. (CF + paraphrase)": lambda d: d.kind.isin(["cf", "para"]),
        "within-CF (all suites)": lambda d: d.kind == "cf",
        "within-CF, confirmation only": lambda d: (d.kind == "cf") & (d.phase == "confirmation"),
        "within-CF spatial": lambda d: (d.kind == "cf") & (d.suite == "spatial"),
        "within-CF long": lambda d: (d.kind == "cf") & (d.suite == "long"),
        "paraphrase + nominal + goal (no CF)": lambda d: ~d.in_bank & (d.kind != "cf"),
    }
    dets = detectors()
    rows = []
    for sname, m in settings.items():
        sub = df[m(df)]
        sub = sub[sub.label.isin(["success", "wrong_task"])]
        for k in [1, 5]:
            sk = sub[sub.n_calls >= k]
            y = (sk.label == "wrong_task").values
            for d in MAIN_DETS:
                s = np.array([episode_stat(dets[d](series[key]["sc"]), k) for key in sk.key])
                a, lo, hi = boot_ci(y, s)
                rows.append(dict(setting=sname, k=k, detector=d, auroc=a, lo=lo, hi=hi, n_pos=int(y.sum()), n_neg=int((~y).sum())))
    tab = pd.DataFrame(rows)
    tab.to_csv(out / f"summary_ci_{args.tag}.csv", index=False)
    # markdown table: rows detectors, cols settings at k=1 (and k=5)
    lines = []
    for k in [1, 5]:
        t = tab[tab.k == k]
        cols = list(settings.keys())
        hdr = "| detector | " + " | ".join(f"{c} (n+={int(t[t.setting == c].n_pos.max() or 0)}, n-={int(t[t.setting == c].n_neg.max() or 0)})" for c in cols) + " |"
        lines += [f"\n**AUROC after k={k} policy call(s)** (95% bootstrap CI)\n", hdr, "|" + "---|" * (len(cols) + 1)]
        for d in MAIN_DETS:
            cells = []
            for c in cols:
                r = t[(t.setting == c) & (t.detector == d)]
                if len(r) == 0 or not np.isfinite(r.auroc.values[0]):
                    cells.append("–")
                else:
                    r = r.iloc[0]
                    cells.append(f"{r.auroc:.2f} [{r.lo:.2f},{r.hi:.2f}]")
            lines.append(f"| {d} | " + " | ".join(cells) + " |")
    (out / f"summary_table_{args.tag}.md").write_text("\n".join(lines))
    print("\n".join(lines))

    # gate decomposition + post-hoc tau sweep (semantic gate), at k=1 and k=5
    from vlafd.semantic_gate import SemanticGate
    g = SemanticGate("results/semantic_gate_cache.json")
    gd_rows = []
    gate_defs = {
        "string gate (retrieval)": lambda k: series[k]["sc"]["gate_novel"][0] > 0,
        "LLM gate (retrieval), tau=0.44": lambda k: series[k]["sc"].get("sem_novel", series[k]["sc"]["gate_novel"])[0] > 0,
        "LLM gate (true scene), tau=0.44": lambda k: series[k]["sc"].get("sem_novel_truescene", series[k]["sc"]["gate_novel"])[0] > 0,
        "oracle gate (is CF)": lambda k: series[k]["sc"].get("oracle_novel", series[k]["sc"]["gate_novel"])[0] > 0,
    }
    for tau in [0.1, 0.2, 0.3, 0.6]:
        gate_defs[f"LLM gate (retrieval), tau={tau} [post-hoc]"] = (lambda tau: (lambda k: series[k]["sc"].get("sem_p_same", np.zeros(1))[0] < tau))(tau)
    for sname in ["mixed (all suites)", "novel instr. (CF + paraphrase)"]:
        sub = df[settings[sname](df)]
        sub = sub[sub.label.isin(["success", "wrong_task"])]
        for k in [1, 5]:
            sk = sub[sub.n_calls >= k]
            y = (sk.label == "wrong_task").values
            for gname, gf in gate_defs.items():
                gate = np.array([gf(key) for key in sk.key])
                gap = np.array([episode_stat(series[key]["sc"]["d_req_empty"], k) for key in sk.key])
                s_gate_gap = np.where(gate, -gap, -1e3)
                a1 = boot_ci(y, s_gate_gap); a0 = boot_ci(y, gate.astype(float))
                gd_rows.append(dict(setting=sname, k=k, gate=gname, auroc_gate_x_lowgap=a1[0], lo=a1[1], hi=a1[2],
                                    auroc_gate_only=a0[0], gate_rate_neg=float(gate[~y].mean()), gate_rate_pos=float(gate[y].mean())))
    gd = pd.DataFrame(gd_rows)
    gd.to_csv(out / f"gate_decomposition_{args.tag}.csv", index=False)
    print(gd.round(3).to_string())

    # deployment table: threshold calibrated (split conformal) on held-out NOMINAL successes only,
    # alarm = running-mean score over the first H calls exceeds threshold at some call.
    from vlafd.metrics import conformal_threshold, running
    H = 8
    dep_rows = []
    nom = df[(df.kind == "nominal") & (df.label == "success") & ~df.in_bank]
    groups = {"nominal success (held-out)": None, "goal success": (df.suite == "goal") & (df.label == "success") & ~df.in_bank,
              "paraphrase success": (df.kind == "para") & (df.label == "success"),
              "paraphrase failure": (df.kind == "para") & (df.label != "success"),
              "CF success": (df.kind == "cf") & (df.label == "success"),
              "CF wrong-task": (df.kind == "cf") & (df.label == "wrong_task"),
              "CF other-fail": (df.kind == "cf") & (df.label == "other_fail")}
    R = np.random.default_rng(0)
    for d in MAIN_DETS:
        f = dets[d]
        runmax = {k: float(np.max(running(np.nan_to_num(f(series[k]["sc"]), nan=-1e9), "mean")[:H])) for k in df.key}
        for alpha in [0.05, 0.1]:
            res = defaultdict(list)
            nk = list(nom.key)
            for _ in range(50):
                perm = R.permutation(len(nk))
                cal = [nk[i] for i in perm[: len(nk) // 2]]
                test_nom = [nk[i] for i in perm[len(nk) // 2:]]
                thr = conformal_threshold([runmax[k] for k in cal], alpha)
                for gname, gm in groups.items():
                    keys = test_nom if gm is None else list(df[gm].key)
                    if keys:
                        res[gname].append(np.mean([runmax[k] > thr for k in keys]))
            row = dict(detector=d, alpha=alpha)
            for gname, gm in groups.items():
                n = len(nom) // 2 if gm is None else int(gm.sum())
                row[f"{gname} (n={n})"] = float(np.mean(res[gname])) if res[gname] else np.nan
            dep_rows.append(row)
    dep = pd.DataFrame(dep_rows)
    # lead-time histogram (alpha=0.1, threshold from ALL held-out nominal successes) for selected detectors
    fig, ax = plt.subplots(figsize=(6, 3.4))
    wr = df[(df.kind == "cf") & (df.label == "wrong_task")]
    lead_rows = []
    for d in ["OracleGate x LowGap [oracle]", "SemGatedLowGap [pre-reg. 17:45]", "GatedLowGap [PRIMARY]"]:
        f = dets[d]
        thr = conformal_threshold([float(np.max(running(np.nan_to_num(f(series[k]["sc"]), nan=-1e9), "mean")[:H])) for k in nom.key], 0.1)
        leads = []
        for _, row in wr.iterrows():
            sc = series[row.key]["sc"]
            rs = running(np.nan_to_num(f(sc), nan=-1e9), "mean")[:H]
            hit = np.flatnonzero(rs > thr)
            if len(hit) and pd.notna(row.t_wrong_touch):
                leads.append((row.t_wrong_touch - sc["t"][hit[0]]) / 20.0)
        leads = np.array(leads)
        if len(leads):
            ax.hist(leads, bins=30, alpha=0.5, label=f"{d} (n={len(leads)})")
            lead_rows.append(dict(detector=d, n_alarm_with_touch=len(leads), frac_before_touch=float((leads > 0).mean()),
                                  median_lead_s=float(np.median(leads)), p10_lead_s=float(np.percentile(leads, 10))))
    ax.axvline(0, color="k", lw=0.8); ax.set_xlabel("lead time before first wrong-object contact [s] (20 Hz)")
    ax.set_ylabel("# CF wrong-task episodes"); ax.legend(fontsize=6.5)
    fig.tight_layout(); fig.savefig(figs / f"lead_time_{args.tag}.png", dpi=130); plt.close(fig)
    pd.DataFrame(lead_rows).to_csv(out / f"lead_time_{args.tag}.csv", index=False)
    print(pd.DataFrame(lead_rows).round(2).to_string())
    print("first wrong-object touch (env steps) among CF wrong-task: median", float(np.nanmedian(wr.t_wrong_touch.astype(float))))
    dep.to_csv(out / f"deployment_alarm_rates_{args.tag}.csv", index=False)
    print(dep.round(3).to_string())

    # distribution figure of d(req, empty) at first call by group
    df["d0"] = [series[k]["sc"]["d_req_empty"][0] for k in df.key]
    df["dmean5"] = [np.mean(series[k]["sc"]["d_req_empty"][:5]) for k in df.key]
    groups = [("nominal", "success"), ("goal", "success"), ("para", "success"), ("cf", "success"), ("cf", "wrong_task")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, col, ttl in [(axes[0], "d0", "first call"), (axes[1], "dmean5", "mean of first 5 calls")]:
        data, labels = [], []
        for kind, lab in groups:
            if kind == "goal":
                v = df[(df.suite == "goal") & (df.label == lab)][col].values
            else:
                v = df[(df.kind == kind) & (df.suite != "goal") & (df.label == lab)][col].values
            if len(v):
                data.append(v); labels.append(f"{kind}/{lab}\n(n={len(v)})")
        ax.boxplot(data, showfliers=False)
        for i, v in enumerate(data):
            ax.scatter(np.full(len(v), i + 1) + np.random.uniform(-0.15, 0.15, len(v)), v, s=4, alpha=0.4)
        ax.set_xticks(range(1, len(labels) + 1)); ax.set_xticklabels(labels, fontsize=7)
        ax.set_ylabel("d(a(l), a(empty))"); ax.set_title(f"cond-vs-uncond gap, {ttl}", fontsize=9)
    fig.tight_layout(); fig.savefig(figs / f"gap_distribution_{args.tag}.png", dpi=130); plt.close(fig)
    df.drop(columns=[]).to_csv(out / f"episodes_scored_{args.tag}.csv", index=False)


if __name__ == "__main__":
    main()
