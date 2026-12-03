"""[exp-G0P] R4 item 5: effect of re-running the GPU-0 episodes of pi0.5 campaign 6 on GPU 1. CPU, partial-safe.

  python scripts/rr_pi05_effect.py [--n-boot 2000]
      -> results/gpu0_rerun/pi05_campaign6_effect.md, pi05_campaign6_effect_pairs.csv, pi05_campaign6_effect_tasks.csv,
         pi05_campaign6_effect_headline.csv

Inputs: data/pi05_nominal/campaign6 (originals), the check of scripts/rr_pi05_check.py (recomputed here: passing
GPU-1 re-run per GPU-0 key), data/pi05_nominal/campaign6_valid/build_info.json, and for the headline values
results/rep_pi05_s012/ (before = the three-seed build of 2026-11-19 15:24, campaign 6 as recorded, incl. GPU-0
episodes) and results/gpu0_rerun/rep_pi05_valid/ (after = the same pipeline on the merged valid set; only once that
build exists). Reference for "how often does a re-run change the outcome on a healthy GPU": the GPU-1 control rows of
results/gpu_check/rerun_episodes.csv (GPU-1 episodes of campaign 6 re-run on GPU 1).
Paired statistics use GPU-0 keys whose original finished (the one error record has no original outcome) and whose
re-run passed the check. Bootstrap: scenes (task, init) resampled within task, 2000 resamples, percentile 95 %.
CAUTION on partial data: the 166 re-runs from the GPU check were SELECTED (all GPU-0 failures + as many successes per
task), so until the remaining keys are re-run the paired set over-represents original failures.
"""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402

RUN = CK.RUN
RES = RUN / "results/gpu0_rerun"
BEFORE = RUN / "results/rep_pi05_s012"
AFTER = RES / "rep_pi05_valid"


def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def fr(k, n):
    if not n:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k} / {n} = {100 * k / n:.1f} % [{100 * lo:.1f}, {100 * hi:.1f}]"


def short(t):
    return t.split("/", 1)[-1][:48]


def boot_paired(df, n_boot, rng):
    """df: rows with task_id, init, before (fail 0/1), after. Returns (diff point, lo, hi) of mean(after - before) with
    scene resampling within task."""
    cells = df.groupby(["task_id", "init"]).agg(nb=("before", "sum"), na=("after", "sum"), n=("before", "size")).reset_index()
    if not len(cells):
        return np.nan, np.nan, np.nan
    pt = (cells.na.sum() - cells.nb.sum()) / cells.n.sum()
    bs = []
    by = [g for _, g in cells.groupby("task_id")]
    for _ in range(n_boot):
        s = [g.iloc[rng.integers(0, len(g), len(g))] for g in by]
        s = pd.concat(s)
        bs.append((s.na.sum() - s.nb.sum()) / s.n.sum())
    return pt, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def headline(d):
    """headline values of one pipeline build directory (campaign group), or None."""
    if not (d / "campaign_A1_icc.csv").exists():
        return None
    out = {}
    ic = pd.read_csv(d / "campaign_A1_icc.csv")
    r = ic[ic.task == "pooled"].iloc[0]
    out["episodes"] = (int(r.n_episodes), None, None, "")
    out["failure rate %"] = (100 * r.n_fail / r.n_episodes, None, None, f"{int(r.n_fail)} / {int(r.n_episodes)}")
    out["within-scene correlation (pooled pairwise ICC)"] = (r.icc_pair, r.icc_pair_init_lo, r.icc_pair_init_hi, "")
    a2 = pd.read_csv(d / "campaign_A2_reference_auroc.csv")
    for m in (1, 2):
        x = a2[a2.score == f"E_m{m}"]
        if len(x):
            x = x.iloc[0]
            out[f"replicate reference m = {m}, AUROC %"] = (100 * x.auroc, 100 * x.init_lo, 100 * x.init_hi, f"{int(x.n_pairs)} pairs")
    lt = pd.read_csv(d / "campaign_P3_level_table.csv")
    lt = lt[lt.policy == "pi0.5"]
    for st, nm in (("matched_stac_single_q025", "matched pairs STAC-Single q = 0.25, %"),
                   ("matched_stac_single_q050", "matched pairs STAC-Single q = 0.50, %"),
                   ("stac_single_q025_same_task", "STAC-Single same-task q = 0.25, AUROC %")):
        x = lt[lt.stat == st]
        if len(x):
            x = x.iloc[0]
            out[nm] = (100 * x.value, 100 * x.init_lo, 100 * x.init_hi, f"{int(x.n_pairs)} pairs / {int(x.n_inits)} inits")
    pc = pd.read_csv(d / "campaign_P2_correlation.csv")
    x = pc[pc.task == "pooled"].iloc[0]
    out["cross-policy SmolVLA / pi0.5: task-centred Pearson"] = (x.pearson_centred, x.get("pearson_centred_lo", np.nan),
                                                                x.get("pearson_centred_hi", np.nan), f"{int(x.cells)} cells")
    out["cross-policy SmolVLA / pi0.5: Spearman (Fisher, within task)"] = (x.spearman, x.spearman_lo, x.spearman_hi, "")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    a = ap.parse_args()
    rng = np.random.default_rng(20261119)
    keys0, c6, plan, df = CK.run_checks()
    use = df[df.passed].drop_duplicates("key")
    P = use[use.orig_error == False].copy()  # noqa: E712
    P["before"] = (~P.orig_success.astype(bool)).astype(int)
    P["after"] = (~P.rerun_success.astype(bool)).astype(int)
    P.to_csv(RES / "pi05_campaign6_effect_pairs.csv", index=False)
    L = ["# pi0.5 campaign 6: GPU-0 episodes re-run on GPU 1 — effect\n",
         f"Built {time.strftime('%Y-%m-%d %H:%M')} by `python scripts/rr_pi05_effect.py` (CPU). GPU 0 is broken "
         "(DECISIONS.md 2026-11-19); every campaign-6 episode recorded on GPU 0 is re-run on GPU 1 with the same key, "
         "noise seed, reset path, preset and code (code differs only by the GPU guard, --keys-file and an additive "
         "preset; scratch/rr_pi05/rollout_pi0{,5}.diff_vs_campaign6.txt).\n"]
    kinds = use.kind.value_counts().to_dict()
    complete = len(use) == len(keys0)
    L.append(f"**{'COMPLETE' if complete else 'PARTIAL'}: {len(use)} of {len(keys0)} GPU-0 keys have a GPU-1 re-run that "
             f"passed the check** ({kinds}; 'linked' = re-runs from the GPU check of 2026-11-19 and the crash re-run, "
             f"'new' = data/pi05_nominal/campaign6_gpu1). Check rows not passing: "
             f"{int((~df.passed & (df.kind != 'missing')).sum())}; scene identical in "
             f"{int(use.scene_identical.sum())} of {len(use)} used re-runs (simulator state after reset / init / settle, "
             f"fixtures, bodies, XML, first state: difference exactly 0; data/pi05_nominal/campaign6_gpu1/scene_check.csv). "
             f"Bit-identical trajectories: {int(use.get('bit_identical', pd.Series(dtype=float)).fillna(False).astype(bool).sum())} "
             f"of {int(use.bit_identical.notna().sum())} with an original file.\n")
    if not complete:
        L.append("CAUTION: partial data. The 166 linked re-runs were selected by the GPU check (all GPU-0 failures known "
                 "at 15:09 plus as many successes per task), so the paired set over-represents original failures until "
                 "the remaining keys are re-run.\n")
    # 2 x 2
    n = len(P)
    ss = int(((P.before == 0) & (P.after == 0)).sum()); sf = int(((P.before == 0) & (P.after == 1)).sum())
    fs = int(((P.before == 1) & (P.after == 0)).sum()); ff = int(((P.before == 1) & (P.after == 1)).sum())
    L.append(f"## Outcomes of the GPU-0 keys: original (GPU 0) x re-run (GPU 1), {n} keys\n")
    L.append("| original \\ re-run | success | failure | total |\n|---|---|---|---|")
    L.append(f"| success | {ss} | {sf} | {ss + sf} |\n| failure | {fs} | {ff} | {fs + ff} |\n| total | {ss + fs} | {sf + ff} | {n} |")
    L.append(f"\nOutcome differs: {fr(sf + fs, n)}; original successes that fail on GPU 1: {fr(sf, ss + sf)}; original "
             f"failures that succeed on GPU 1: {fr(fs, fs + ff)}.")
    gc = RUN / "results/gpu_check/rerun_episodes.csv"
    if gc.exists():
        g = pd.read_csv(gc)
        g = g[(g.orig_gpu.astype(str) == "1") & g.rerun_done]
        gs, gf = g[g.orig_success == True], g[g.orig_success == False]  # noqa: E712
        L.append(f"\nReference on a healthy GPU (results/gpu_check: GPU-1 episodes re-run on GPU 1, selected the same way): "
                 f"successes that fail {fr(int((gs.rerun_success == False).sum()), len(gs))}; failures that succeed "  # noqa: E712
                 f"{fr(int((gf.rerun_success == True).sum()), len(gf))}.\n")  # noqa: E712
    # failure rate before / after per task
    L.append("## Failure rate of the GPU-0 keys before (GPU 0) and after (GPU-1 re-run), paired\n")
    L.append("Difference = after - before (points); 95 % bootstrap over scenes within task.\n")
    L.append("| task | keys | before | after | difference [bootstrap] |\n|---|---|---|---|---|")
    trows = []
    for t, d in list(P.groupby("task_id")) + [("all", P)]:
        if not len(d):
            continue
        pt, lo, hi = boot_paired(d, a.n_boot, rng)
        name = "**all**" if t == "all" else f"t{t} {short(c6[d.key.iloc[0]]['task'])}"
        L.append(f"| {name} | {len(d)} | {fr(int(d.before.sum()), len(d))} | {fr(int(d.after.sum()), len(d))} | "
                 f"{100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] |")
        trows.append(dict(task=t, keys=len(d), fail_before=int(d.before.sum()), fail_after=int(d.after.sum()),
                          diff=pt, lo=lo, hi=hi))
    pd.DataFrame(trows).to_csv(RES / "pi05_campaign6_effect_tasks.csv", index=False)
    # campaign-level
    vi = CK.D5 / "campaign6_valid/build_info.json"
    allc6 = [r for r in c6.values() if not r.get("error")]
    k6 = sum(not r["success"] for r in allc6)
    L.append("\n## Whole campaign 6\n")
    L.append(f"- As recorded (GPU 0 + GPU 1): {fr(k6, len(allc6))} failures.")
    g1 = [r for r in allc6 if r["gpu"] == "1"]
    L.append(f"- GPU-1 originals only: {fr(sum(not r['success'] for r in g1), len(g1))}.")
    if vi.exists():
        info = json.loads(vi.read_text())
        V = [json.loads(l) for l in open(CK.D5 / "campaign6_valid/episodes.jsonl")]
        L.append(f"- Merged valid set (data/pi05_nominal/campaign6_valid, built {info['built']}): "
                 f"{fr(sum(not r['success'] for r in V), len(V))} failures; {info['missing']} keys still missing"
                 + (" (PARTIAL)" if info["missing"] else "") + ".")
    # headline
    L.append("\n## Headline values before / after\n")
    hb, ha = headline(BEFORE), headline(AFTER)
    L.append(f"Before = results/rep_pi05_s012 (three-seed build of 2026-11-19 15:24, campaign 6 as recorded). After = "
             f"results/gpu0_rerun/rep_pi05_valid ({'present' if ha else 'NOT YET BUILT: built by the chain when all GPU-0 keys are re-run'}; "
             f"`bash scripts/rep_pi05_pipeline.sh --campaign campaign6_valid --seeds 0,1,2 --out results/gpu0_rerun/rep_pi05_valid`). "
             "The SmolVLA side of the cross-policy rows is results/rep in both, which itself still contains GPU-0 "
             "episodes until the SmolVLA re-runs are merged.\n")
    L.append("| value | before | after |\n|---|---|---|")
    hrows = []

    def f(v):
        if v is None:
            return "-"
        x, lo, hi, extra = v
        s = f"{x:.3f}" if abs(x) < 1.5 and not float(x).is_integer() else (f"{x:.1f}" if not float(x).is_integer() else f"{int(x)}")
        if lo is not None and np.isfinite(lo):
            s += f" [{lo:.3f}, {hi:.3f}]" if abs(x) < 1.5 else f" [{lo:.1f}, {hi:.1f}]"
        return s + (f" ({extra})" if extra else "")
    for k in (hb or {}):
        L.append(f"| {k} | {f(hb.get(k))} | {f(ha.get(k)) if ha else 'pending'} |")
        hrows.append(dict(value=k, before=hb[k][0], before_lo=hb[k][1], before_hi=hb[k][2],
                          after=ha[k][0] if ha and k in ha else np.nan, after_lo=ha[k][1] if ha and k in ha else np.nan,
                          after_hi=ha[k][2] if ha and k in ha else np.nan))
    pd.DataFrame(hrows).to_csv(RES / "pi05_campaign6_effect_headline.csv", index=False)
    L.append("\nFiles: results/gpu0_rerun/pi05_campaign6_effect.md, pi05_campaign6_effect_pairs.csv, "
             "pi05_campaign6_effect_tasks.csv, pi05_campaign6_effect_headline.csv; scene check "
             "results/gpu0_rerun/pi05_scene_check.csv.\n")
    (RES / "pi05_campaign6_effect.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
