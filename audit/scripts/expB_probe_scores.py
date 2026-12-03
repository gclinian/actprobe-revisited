"""Exp B3 evaluation: assemble held-out per-call scores of the trained ActProbe replicas and compute metrics.
-> results/expB/scores_<protocol>_<variant>.npz, probe_scores_long.csv, probe_scores.md, train_summary.json"""
import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import expB_metrics as M  # noqa: E402
from expB_train import PROTOCOLS, VARIANTS, NFOLD  # noqa: E402

RUN = HERE.parent
OUT = RUN / "results/expB"
TR = OUT / "train"


def load_npz(p):
    z = np.load(p)
    off = z["offsets"]
    return {k: z["scores"][off[i]:off[i + 1]] for i, k in enumerate(z["keys"])}


def assemble(meta, protocol, variant):
    by_key = {}
    cf_sum = defaultdict(list)
    sums = []
    for f in range(NFOLD):
        d = TR / f"{protocol}_{variant}" / f"fold{f}"
        sums.append(json.load(open(d / "summary.json")))
        for k, v in load_npz(d / "test_scores.npz").items():
            assert k not in by_key, f"episode {k} tested twice"
            by_key[k] = v
        if protocol == "T2-generic":
            for k, v in load_npz(d / "extra_cf_scores.npz").items():
                cf_sum[k].append(v)
    if protocol == "T2-generic":
        for k, vs in cf_sum.items():
            assert len(vs) == NFOLD and k not in by_key
            by_key[k] = np.mean(np.stack(vs), 0)
    keys = [m["key"] for m in meta]
    assert set(by_key) == set(keys), (protocol, variant, len(by_key))
    pcs = [by_key[k] for k in keys]
    for m, s in zip(meta, pcs):
        assert len(s) == m["n_calls"]
    np.savez_compressed(OUT / f"scores_{protocol}_{variant}.npz", keys=np.array(keys),
                        offsets=np.concatenate([[0], np.cumsum([len(s) for s in pcs])]), scores=np.concatenate(pcs))
    return pcs, sums


def fmt(r, ci=True):
    if r is None or not np.isfinite(r["auroc"]):
        return "n/a"
    s = f"{r['auroc']:.3f}"
    if ci and np.isfinite(r["ci_lo"]):
        s += f" [{r['ci_lo']:.2f},{r['ci_hi']:.2f}] {{{r['ci2_lo']:.2f},{r['ci2_hi']:.2f}}} <{r['ci3_lo']:.2f},{r['ci3_hi']:.2f}>"
    return s


def main():
    t0 = time.time()
    meta = json.load(open(OUT / "dataset.json"))["episodes"]
    tasks = np.array([m["task"] for m in meta])
    ncalls = np.array([m["n_calls"] for m in meta])
    allrows, trsum, const_check = [], {}, []
    for p in PROTOCOLS:
        for v in VARIANTS:
            pcs, sums = assemble(meta, p, v)
            trsum[f"{p}_{v}"] = [{k: s[k] for k in ["fold", "train", "val", "test", "extra_cf", "selected_epoch",
                                                    "epochs_run", "best_val_auc", "wall_s", "device"]} for s in sums]
            rows = M.evaluate({v: pcs}, meta, B=2000, seed=0, extra=dict(protocol=p))
            allrows += rows
            if v in ("lang_only",):
                # is the per-call score sequence identical for all episodes of a task (up to their length)?
                nconst = 0
                for t in np.unique(tasks):
                    ii = np.flatnonzero(tasks == t)
                    L = min(ncalls[ii])
                    ref = pcs[ii[0]][:L]
                    nconst += all(np.array_equal(pcs[i][:L], ref) for i in ii)
                wp = [r for r in rows if r["pooling"] == "within_pair" and np.isfinite(r["auroc"])]
                fixed = [r for r in wp if r["window"].startswith("K") or r["window"] == "taskmin"]
                const_check.append(
                    f"- {p} lang_only: per-call sequence identical within task (common prefix) for {nconst}/{len(np.unique(tasks))} tasks; "
                    f"within_pair == 0.5 exactly in {sum(r['auroc'] == 0.5 for r in fixed)}/{len(fixed)} fixed-length-window rows "
                    f"(K*, taskmin; range {min(r['auroc'] for r in fixed):.3f}-{max(r['auroc'] for r in fixed):.3f}); "
                    f"taskmax_q25 rows: " + ", ".join(f"{r['contrast'][:1]}/{r['set']}={r['auroc']:.3f}" for r in wp if r['window'] == 'taskmax_q25'))
            print(p, v, f"{time.time()-t0:.0f}s", flush=True)
    cols = ["protocol", "detector", "window", "set", "contrast", "pooling", "auroc", "ci_lo", "ci_hi", "ci2_lo", "ci2_hi", "ci3_lo", "ci3_hi",
            "n_pos", "n_neg", "n_pairs", "n_tasks", "n_episodes", "n_singleton_cells", "max_task_pair_share"]
    with open(OUT / "probe_scores_long.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in allrows:
            w.writerow({k: r[k] for k in cols})
    (OUT / "train_summary.json").write_text(json.dumps(trsum, indent=1))

    key = {(r["protocol"], r["detector"], r["window"], r["set"], r["contrast"], r["pooling"]): r for r in allrows}
    L = ["# Exp B3: trained ActProbe replica (official ActProbeNet + train recipe) on pi0.5 LIBERO / LIBERO-CF\n",
         "Held-out per-call scores (`scores_<protocol>_<variant>.npz`); episode score = max over window; positive = failure. "
         "Fixed K windows / taskmin on the AT-RISK set; taskmax_q25 = paper window on all episodes. "
         "CIs: [square] 2000 episode bootstrap resamples stratified by task x outcome (K5, K10, taskmax_q25 only); "
         "{curly} sensitivity CI stratified by outcome only (episodes alone in their task x outcome cell get no resampling "
         "variance under the first scheme, so [square] CIs are too narrow where failures are spread one per task). "
         "<angle> task-cluster bootstrap CI (resample tasks; within-pair: only pair-contributing tasks; nan if < 5 tasks). "
         "Variant = which inputs are kept (masking after z-scoring): full; no_lang (emb=0); feat_only (emb=0, time=0); "
         "lang_time (ACM,TCE=0); lang_only (ACM,TCE,time=0); time_only (ACM,TCE=0, emb=0).\n",
         "Training: GPU (CUDA) copy of the official `_table1_core.train` (bit-identical to it on CPU in a smoke test; "
         "GPU numerics differ slightly), torch seed 0, AdamW 1e-3/1e-4, cosine T_max 400, max 400 epochs, val every 5 "
         "with official `score()` (taskmax_q25 AUROC on the val split), patience 50.\n"]
    # training counts
    L.append("## Training splits (summed over the 5 folds) and early stopping\n")
    L.append("| protocol | variant | train n / fail / wrong / other (per fold avg) | val n / fail | selected epoch (min-max) | epochs run (min-max) | best val AUROC (mean) | wall s (sum) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for p in PROTOCOLS:
        for v in VARIANTS:
            ss = trsum[f"{p}_{v}"]
            a = lambda g, k: np.mean([s[g][k] for s in ss])
            L.append(f"| {p} | {v} | {a('train','n'):.0f} / {a('train','n_fail'):.1f} / {a('train','n_wrong'):.1f} / {a('train','n_other'):.1f} | "
                     f"{a('val','n'):.0f} / {a('val','n_fail'):.1f} | {min(s['selected_epoch'] for s in ss)}-{max(s['selected_epoch'] for s in ss)} | "
                     f"{min(s['epochs_run'] for s in ss)}-{max(s['epochs_run'] for s in ss)} | {np.mean([s['best_val_auc'] for s in ss]):.1f} | "
                     f"{sum(s['wall_s'] for s in ss):.0f} |")
    L.append("\nMinimum failures in any validation fold: " + ", ".join(
        f"{p}: {min(s['val']['n_fail'] for v in VARIANTS for s in trsum[f'{p}_{v}'])}" for p in PROTOCOLS) + "\n")
    L.append("## Paper metric (pooled AUROC, window taskmax_q25, contrast any-failure vs success, set all)\n")
    L.append("| protocol | " + " | ".join(VARIANTS) + " |")
    L.append("|---|" + "---|" * len(VARIANTS))
    for p in PROTOCOLS:
        L.append(f"| {p} | " + " | ".join(fmt(key.get((p, v, "taskmax_q25", "all", "c_anyfail_vs_succ", "pooled")))
                                          for v in VARIANTS) + " |")
    L.append("\n## Sanity check (3): lang_only / constant-per-task\n")
    L += const_check
    for cname in M.CONTRASTS:
        L.append(f"\n## Contrast {cname}\n")
        for setname in M.SETS:
            L.append(f"\n### set = {setname}\n")
            L.append("| protocol | variant | K5 pooled | K5 within | K10 pooled | K10 within | q25 pooled | q25 within | n_pos/n_neg K5 | K10 | q25 | within pairs/tasks K5 | K10 | q25 |")
            L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
            for p in PROTOCOLS:
                for v in VARIANTS:
                    g = lambda win, pool: key.get((p, v, win, setname, cname, pool))
                    cells = [fmt(g(w, pl)) for w in ("K5", "K10", "taskmax_q25") for pl in ("pooled", "within_pair")]
                    ns = [f"{g(w,'pooled')['n_pos']}/{g(w,'pooled')['n_neg']}" for w in ("K5", "K10", "taskmax_q25")]
                    nw = [f"{g(w,'within_pair')['n_pairs']}/{g(w,'within_pair')['n_tasks']}" for w in ("K5", "K10", "taskmax_q25")]
                    L.append(f"| {p} | {v} | " + " | ".join(cells + ns + nw) + " |")
            L.append("\nOther windows (point estimates, pooled / within_pair):\n")
            L.append("| protocol | variant | K1 | K3 | K20 | taskmin |")
            L.append("|---|---|---|---|---|---|")
            for p in PROTOCOLS:
                for v in VARIANTS:
                    g = lambda win, pool: key.get((p, v, win, setname, cname, pool))
                    L.append(f"| {p} | {v} | " + " | ".join(f"{fmt(g(w,'pooled'), False)} / {fmt(g(w,'within_pair'), False)}"
                                                         for w in ("K1", "K3", "K20", "taskmin")) + " |")
    L.append(f"\nEvaluation wall time {time.time()-t0:.0f} s.")
    (OUT / "probe_scores.md").write_text("\n".join(L) + "\n")
    print("\n".join(const_check))


if __name__ == "__main__":
    main()
