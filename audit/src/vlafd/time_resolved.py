"""Round 3: time-resolved comparison of the geometric reach check (ReachTarget, privileged object positions) and the
internal instruction-contrast tests, as a function of the call index c (time before the first wrong-object contact).

At call c (pi0.5: env step 5(c-1), c = 1..12; SmolVLA: env step 10(c-1), c = 1..6; the step is read from each
episode's logged call times) an episode is evaluated iff
  - it has a finite ReachTarget[H=50,xy] score at some call (same episode set as results/round3/reach_target_*),
  - it is still running at call c (n_calls >= c),
  - positives only: no wrong-object contact before the step of call c (t_wrong_touch is None or > step),
  - every detector below is finite at call c (one common episode set per (target, setting, c)).
Detectors (higher = more anomalous):
  ReachTarget[H=50,xy|3d] @c        score of call c alone ("latest prediction")
  InvTrain / LowUncondGap mean1..c  running mean over calls 1..c (as in the existing tables, episode_stat(., c))
  InvTrain / LowUncondGap @c        score of call c alone
  Oracle x InvTrain, TrueScene+LLM7B x InvTrain  mean1..c (and @c, extra rows)
Lead time at c = (t_wrong_touch - step of call c) / 20 Hz, over evaluated positives with a wrong-object contact.

Usage: python -m vlafd.time_resolved --tag pi05|smolvla  -> results/round3/time_resolved_<tag>.csv (+ _meta.json)
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd.analyze import episode_stat
from vlafd.features import load_episodes
from vlafd.metrics import auroc
from vlafd.reach_target import POLICIES, add_reach_target, fit_alpha, load_action_stats, rt_key
from vlafd.summarize import boot_ci

C_MAX = {"pi05": 12, "smolvla": 6}
HZ = 20.0
SETTINGS = ["mixed", "withinCF/all"]
TARGETS = ("outcome_strict", "ground")
MAIN = ["ReachTarget[H=50,xy] @c", "ReachTarget[H=50,3d] @c", "InvTrain mean1..c", "InvTrain @c",
        "LowUncondGap mean1..c", "LowUncondGap @c", "Oracle x InvTrain mean1..c", "TrueScene+LLM7B x InvTrain mean1..c"]
EXTRA = ["Oracle x InvTrain @c", "TrueScene+LLM7B x InvTrain @c"]


def per_call_fns(dets_r2):
    """name -> (per-call score fn, 'mean' | 'alone')."""
    rt = lambda kk: (lambda sc: sc[kk])  # noqa: E731
    f = {"ReachTarget[H=50,xy] @c": (rt(rt_key(50, "xy")), "alone"),
         "ReachTarget[H=50,3d] @c": (rt(rt_key(50, "3d")), "alone")}
    for base in ["InvTrain", "LowUncondGap", "Oracle x InvTrain", "TrueScene+LLM7B x InvTrain"]:
        f[f"{base} mean1..c"] = (dets_r2[base], "mean")
        f[f"{base} @c"] = (dets_r2[base], "alone")
    return {n: f[n] for n in MAIN + EXTRA}


def score_at(per_call, c, how):
    x = np.asarray(per_call, float)
    if how == "mean":
        return episode_stat(x, c)  # nanmean of calls 1..c (as auroc_table with k = c)
    return float(x[c - 1]) if len(x) >= c else np.nan


def evaluate(dfe, series, fns, settings, c_max, n_boot=300):
    from vlafd.round2 import target_subset

    rows = []
    for target in TARGETS:
        for sname in SETTINGS:
            sub_all, y_all = target_subset(dfe[settings[sname](dfe)], target)
            n_pos_total = int(y_all.sum())
            for c in range(1, c_max + 1):
                run = (sub_all.n_calls >= c).values
                step = np.array([float(series[k]["sc"]["t"][c - 1]) if r else np.nan
                                 for k, r in zip(sub_all.key, run)])
                tw = pd.to_numeric(sub_all.t_wrong_touch, errors="coerce").values.astype(float)  # NaN = no contact
                pre = np.isnan(tw) | (tw > step)
                keep = run & (~y_all | pre)
                sk, y = sub_all[keep], y_all[keep]
                S = {n: np.array([score_at(f(series[k]["sc"]), c, how) for k in sk.key], float)
                     for n, (f, how) in fns.items()}
                fin = np.all(np.stack([np.isfinite(v) for v in S.values()]), 0)
                st = step[keep][fin]
                lead = (tw[keep][fin] - st)[y[fin]]
                has_c = np.isfinite(lead)
                steps_c = np.unique(st)
                info = dict(target=target, setting=sname, c=c,
                            step_min=int(steps_c.min()) if len(steps_c) else -1,
                            step_max=int(steps_c.max()) if len(steps_c) else -1,
                            n_pos_total=n_pos_total, n_pos_running=int((y_all & run).sum()),
                            n_pos_precontact=int((y_all & run & pre).sum()),
                            frac_pos_precontact=float((y_all & run & pre).sum() / max(n_pos_total, 1)),
                            n_neg_running=int((~y_all & run).sum()), n_excl_nonfinite=int((~fin).sum()),
                            n_pos=int(y[fin].sum()), n_neg=int((~y[fin]).sum()),
                            n_pos_no_wrong_contact=int((~has_c).sum()),
                            lead_s_median=float(np.median(lead[has_c]) / HZ) if has_c.any() else np.nan,
                            lead_s_q25=float(np.quantile(lead[has_c], 0.25) / HZ) if has_c.any() else np.nan,
                            lead_s_q75=float(np.quantile(lead[has_c], 0.75) / HZ) if has_c.any() else np.nan)
                for n, v in S.items():
                    vv, yy = v[fin], y[fin]
                    a, lo, hi = boot_ci(yy, vv, n=n_boot) if n_boot else (auroc(yy, vv), np.nan, np.nan)
                    rows.append(dict(**info, detector=n, auroc=a, ci_lo=lo, ci_hi=hi))
    return pd.DataFrame(rows)


def print_tables(tab, tag):
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
    for target in TARGETS:
        for sname in SETTINGS:
            t = tab[(tab.target == target) & (tab.setting == sname)]
            if not len(t):
                continue
            cell = t.auroc.map(lambda x: "  nan" if not np.isfinite(x) else f"{x:.3f}")
            ci = t.ci_lo.map(lambda x: "nan" if not np.isfinite(x) else f"{x:.2f}") + "-" + \
                t.ci_hi.map(lambda x: "nan" if not np.isfinite(x) else f"{x:.2f}")
            piv = t.assign(v=cell).pivot(index="detector", columns="c", values="v").reindex(MAIN + EXTRA)
            pci = t.assign(v=ci).pivot(index="detector", columns="c", values="v").reindex(MAIN + EXTRA)
            m = t.drop_duplicates("c").set_index("c")
            extra = pd.DataFrame({
                "step": m.step_min.astype(str) + np.where(m.step_min != m.step_max, "-" + m.step_max.astype(str), ""),
                "n_pos/n_neg": m.n_pos.astype(str) + "/" + m.n_neg.astype(str),
                "pre-contact frac": m.frac_pos_precontact.map("{:.2f}".format),
                "median lead [s]": m.lead_s_median.map("{:.2f}".format),
                "pos w/o wrong contact": m.n_pos_no_wrong_contact.astype(str),
                "excl. non-finite": m.n_excl_nonfinite.astype(str)}).T
            print(f"\n=== {tag} | target={target} | setting={sname} | n_pos_total={int(m.n_pos_total.iloc[0])} ===")
            print("AUROC:")
            print(pd.concat([piv, extra]).to_string())
            print("95% bootstrap CI:")
            print(pci.to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, choices=list(POLICIES))
    ap.add_argument("--n_boot", type=int, default=300)
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    args = ap.parse_args()
    from vlafd import round2 as R2

    t0 = time.time()
    P = POLICIES[args.tag]
    out = Path("results/round3")
    mean, std, _ = load_action_stats(args.tag)
    dirs = sorted(str(p) for p in Path(P["data"]).iterdir() if p.is_dir())
    recs = {r["key"]: r for r in load_episodes(dirs)}
    fit = fit_alpha(sorted(r["path"] for r in recs.values()))
    ref = json.load(open(out / f"reach_target_{args.tag}_meta.json"))
    assert np.isclose(fit["alpha"], ref["alpha_fit"]["alpha"], rtol=1e-9), (fit["alpha"], ref["alpha_fit"]["alpha"])
    df, series, _ = R2.prepare(P["data"], args.thumbs, R2.default_tau7())
    add_reach_target(df, series, recs, mean, std, fit["alpha"])
    rt_fin = np.array([np.isfinite(series[k]["sc"][rt_key(50, "xy")]).any() for k in df.key])
    dfe = df[rt_fin].reset_index(drop=True)
    assert len(dfe) == ref["n_episodes_evaluated"], (len(dfe), ref["n_episodes_evaluated"])
    avail = set.intersection(*[set(series[k]["sc"].keys()) for k in df.key])
    dets_r2, _ = R2.detectors_r2(avail)
    fns = per_call_fns(dets_r2)
    # decision steps per call index (should be replan * (c - 1) for every episode)
    rp = P["replan"]
    bad = [k for k in dfe.key if not np.array_equal(np.asarray(series[k]["sc"]["t"]),
                                                       rp * np.arange(len(series[k]["sc"]["t"])))]
    tab = evaluate(dfe, series, fns, R2.settings_r2(), C_MAX[args.tag], n_boot=args.n_boot)
    # consistency: c=1 must reproduce the k=1 rows of reach_target_<tag>_auroc.csv (all positives are pre-contact at
    # step 0 unless a contact happens at index 0, which would be excluded here only)
    rt_ref = pd.read_csv(out / f"reach_target_{args.tag}_auroc.csv")
    chk = []
    for target in TARGETS:
        for sname in SETTINGS:
            for mine, theirs in [("ReachTarget[H=50,xy] @c", "ReachTarget[H=50,xy]"), ("InvTrain mean1..c", "InvTrain"),
                                 ("TrueScene+LLM7B x InvTrain mean1..c", "TrueScene+LLM7B x InvTrain")]:
                a = tab[(tab.target == target) & (tab.setting == sname) & (tab.c == 1) & (tab.detector == mine)]
                b = rt_ref[(rt_ref.target == target) & (rt_ref.setting == sname) & (rt_ref.k == 1) & (rt_ref.detector == theirs)]
                chk.append(dict(target=target, setting=sname, detector=theirs, auroc_c1=float(a.auroc.iloc[0]),
                                n_c1=f"{int(a.n_pos.iloc[0])}/{int(a.n_neg.iloc[0])}", auroc_ref=float(b.auroc.iloc[0]),
                                n_ref=f"{int(b.n_pos.iloc[0])}/{int(b.n_neg.iloc[0])}"))
    chk = pd.DataFrame(chk)
    tab.to_csv(out / f"time_resolved_{args.tag}.csv", index=False)
    meta = dict(tag=args.tag, alpha=fit["alpha"], n_episodes=int(len(df)), n_episodes_finite_rt=int(len(dfe)),
                c_max=C_MAX[args.tag], replan=rp, n_episodes_irregular_call_times=len(bad),
                irregular_examples=bad[:5], c1_vs_reach_target_k1=chk.to_dict("records"), runtime_s=time.time() - t0)
    json.dump(meta, open(out / f"time_resolved_{args.tag}_meta.json", "w"), indent=1, default=str)
    print("episodes:", len(df), "finite RT:", len(dfe), "irregular call times:", len(bad))
    print("c=1 vs reach_target k=1:\n" + chk.to_string(index=False))
    print_tables(tab, args.tag)
    print(f"TIME_RESOLVED_DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
