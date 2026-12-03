"""Experiment H2, unseen-task protocol: detector OR pooled timer. Question: on unseen tasks, is the value of the learned
probes over the training-free score (STAC-Single) explained by a clock?

Reuses scripts/opv_extra.py (loaders, SettingX with timer_pooled / det_global, make_row) and scripts/opv_analysis2.py
(fcp_tau thresholds, leave-one-out val selection select2, time-saved accounting, paired bootstrap). Nothing there is
modified; outputs of opv_extra.py are only read (for the reproduction assert).

Rules (folds unseen_* of results/audit_CV):
  the four existing ones, built exactly as in opv_extra.py --part unseen: full_global, feat_only_global,
  stac_cumsum_global (seeds: probes 3, STAC det), timer_pooled; plus `never`.
  new: `<det>_global OR timer_pooled` for det in stac_cumsum, feat_only, full: abort at the earlier of the detector
  alarm (tau = fcp_tau of the whole-episode max of the fold's val successes, detector alpha da) and the pooled timer
  (timer alpha ta). Full 2-D grid: da in {off} U ALPHAS, ta in {off} U ALPHAS (8 x 8 = 64 points, both off = never),
  so the single rules are nested in the combination at identical parameters.
  `alpha` column of a combined point (only used by the select2 tie-break 'smaller alpha') = da + ta of the active
  components (rounded to 1e-6), empty when both are off.
Selection: select2 (val loss <= B, max val failure time saved; ties: lower val loss, smaller alpha, fewer active
components), val_loo (leave-one-out for calibration successes) and val_in; budgets 5 %, 10 %. Test: sums over folds.
Bootstrap: opv_analysis2.bootstrap (2,000 paired resamples, seed 20261118, outcome-stratified and task-cluster, mean
over seeds) for the six pairs below plus the two existing unseen pairs (must reproduce unseen_bootstrap.csv).
Task 1.4: for the selected 10 % (val_loo) points of the single detector rules, among caught test failures (alarm a < L):
median a / L, and the share with a < the abort time of timer_pooled at its own selected 10 % point (inf if the
timer does not fire on that episode).

Usage: source env.sh; OMP_NUM_THREADS=1 python -B scripts/opv_unseen2.py [--procs 3]
Out:   results/opvalue/summary_unseen2.md, unseen2_selected.csv, unseen2_frontier.csv, unseen2_bootstrap.csv,
       unseen2_alarmtiming.csv
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as A2  # noqa: E402
import opv_extra as X  # noqa: E402
from opv_analysis2 import INF, ALPHAS, BUDGETS  # noqa: E402

OUT = X.OUT
CV = X.CV
DETS = [("full", "cv", "full"), ("feat_only", "cv", "feat_only"), ("stac_cumsum", "cv", "stac_cumsum")]
OLD_RULES = ["full_global", "feat_only_global", "stac_cumsum_global", "timer_pooled"]
NEW_RULES = ["stac_cumsum_global OR timer_pooled", "feat_only_global OR timer_pooled", "full_global OR timer_pooled"]
ALL_RULES = OLD_RULES + NEW_RULES
PAIRS_NEW = [("feat_only_global OR timer_pooled", "stac_cumsum_global OR timer_pooled"),
             ("full_global OR timer_pooled", "stac_cumsum_global OR timer_pooled"),
             ("stac_cumsum_global OR timer_pooled", "timer_pooled"),
             ("stac_cumsum_global OR timer_pooled", "stac_cumsum_global"),
             ("feat_only_global", "stac_cumsum_global OR timer_pooled"),
             ("feat_only_global OR timer_pooled", "feat_only_global")]
PAIRS_ALL = PAIRS_NEW + X.PAIRS_U


def or_grid(rule, det, seed):
    out = []
    for da in [None] + ALPHAS:
        for ta in [None] + ALPHAS:
            act = [x for x in (da, ta) if x is not None]
            fa = round(sum(act), 6) if act else None
            out.append((dict(rule=rule, c=INF, det=det if da is not None else None, seed=seed, mode="global", da=da,
                             ta=ta, tmode="pooled"), fa))
    return out


def run(args):
    setting, folds = args
    S = X.SettingX(setting, folds, DETS)
    rows, specs = [], {}

    def add_row(rule, seed, fa, spec):
        r = X.make_row(S, rule, seed, fa, spec, False)
        specs[len(rows)] = spec
        r["_i"] = len(rows)
        rows.append(r)

    # --- existing rules, exactly as opv_extra.run(part='unseen')
    add_row("never", "det", None, dict(c=INF, det=None, seed="det", mode="global", da=None, ta=None))
    for a in ALPHAS:
        add_row("timer_pooled", "det", a, dict(c=INF, det=None, seed="det", mode="global", da=None, ta=a, tmode="pooled"))
    for d, _, _ in DETS:
        for sd in S.kinds[d][1]:
            for spec, fa in A2.grid(f"{d}_global", d, sd, "global", S.cuts, False, False, True):
                add_row(f"{d}_global", sd, fa, spec)
    # --- new OR families
    for d in ["stac_cumsum", "feat_only", "full"]:
        for sd in S.kinds[d][1]:
            for spec, fa in or_grid(f"{d}_global OR timer_pooled", d, sd):
                add_row(f"{d}_global OR timer_pooled", sd, fa, spec)
    sel = {}
    for B in BUDGETS:
        for vs in ["val_loo", "val_in"]:
            for key, r in A2.select2(rows, B, vs).items():
                sel[(B, vs) + key] = r
    A2.PAIRS = PAIRS_ALL
    boot = A2.bootstrap(S, rows, specs, sel)

    # --- task 1.4: alarm timing of the single detector rules at their 10 % points
    y = np.concatenate([S.F[f]["split"]["test"]["y"] for f in folds])
    L = np.concatenate([S.F[f]["split"]["test"]["L"] for f in folds])
    rt = sel[(0.10, "val_loo", setting, "timer_pooled", "det")]
    a_t = S.test_episode_arrays(specs[rt["_i"]]) if rt else np.full(len(y), INF)
    timing = []
    for d in ["stac_cumsum", "feat_only", "full"]:
        for sd in S.kinds[d][1]:
            r = sel[(0.10, "val_loo", setting, f"{d}_global", sd)]
            a = S.test_episode_arrays(specs[r["_i"]]) if r else np.full(len(y), INF)
            caught = (y == 1) & (a < L)
            frac = a[caught] / L[caught]
            timing.append(dict(setting=setting, rule=f"{d}_global", seed=sd, params=A2.pstr(r),
                               timer_params=A2.pstr(rt), n_fail=int((y == 1).sum()), n_caught=int(caught.sum()),
                               median_alarm_frac=float(np.median(frac)) if caught.any() else float("nan"),
                               share_before_timer=float(np.mean(a[caught] < a_t[caught])) if caught.any() else float("nan"),
                               n_timer_fires_on_caught=int((a_t[caught] < INF).sum()),
                               timer_median_frac_on_its_caught=float(np.median(a_t[(y == 1) & (a_t < L)] / L[(y == 1) & (a_t < L)]))
                               if ((y == 1) & (a_t < L)).any() else float("nan")))
    # --- nesting
    nest = []
    for (B, vs, s_, rule, seed), r in sel.items():
        if rule not in NEW_RULES:
            continue
        for p, ps in [(rule.split(" OR ")[0], seed), ("timer_pooled", "det")]:
            pr = sel[(B, vs, s_, p, ps)]
            v_c = r[f"{vs}_fail_saved"] if r else 0.0
            v_p = pr[f"{vs}_fail_saved"] if pr else 0.0
            nest.append(dict(budget=B, val_split=vs, rule=rule, seed=seed, part=p, combo=v_c, part_val=v_p,
                             ok=bool(v_c >= v_p - 1e-12)))
    for r in rows:
        r.pop("_i", None)
    sel_out = {k: ({kk: v for kk, v in r.items() if kk != "_i"} if r else None) for k, r in sel.items()}
    return dict(setting=setting, rows=rows, sel=sel_out, boot=boot, timing=timing, nest=nest,
                kinds={k: v for k, v in S.kinds.items()})


def check_reproduction(res):
    """Rows of the 4 existing rules (+ never) in our selection vs results/opvalue/unseen_selected.csv; exact."""
    old = {}
    for r in csv.DictReader((OUT / "unseen_selected.csv").open()):
        old[(r["setting"], r["rule"], r["seed"], float(r["budget"]), r["val_split"])] = r
    n, bad = 0, []
    for x in res:
        for (B, vs, s_, rule, seed), r in x["sel"].items():
            if rule not in OLD_RULES + ["never"]:
                continue
            o = old[(s_, rule, str(seed), B, vs)]
            n += 1
            mine = dict(feasible=str(r is not None), params=A2.pstr(r))
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                mine[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                mine[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            for k, v in mine.items():
                ov = o[k]
                same = (ov == v) if isinstance(v, str) else (float(ov) == float(v) or (np.isnan(float(ov)) and np.isnan(v)))
                if not same:
                    bad.append((s_, rule, seed, B, vs, k, ov, v))
    nkeys = sum(1 for k in old)
    return n, nkeys, bad


def check_boot(res):
    old = {(r["setting"], r["pair"], float(r["budget"])): r for r in csv.DictReader((OUT / "unseen_bootstrap.csv").open())}
    n, bad = 0, []
    for x in res:
        for b in x["boot"]:
            k = (b["setting"], b["pair"], b["budget"])
            if k not in old:
                continue
            n += 1
            for kk, v in b.items():
                if kk in ("setting", "pair", "budget"):
                    continue
                if float(old[k][kk]) != float(v):
                    bad.append((k, kk, old[k][kk], v))
    return n, bad


def write_csvs(res):
    rows = [r for x in res for r in x["rows"]]
    with (OUT / "unseen2_frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sr = []
    for x in res:
        for (B, vs, s_, rule, seed), r in x["sel"].items():
            row = dict(setting=s_, rule=rule, seed=seed, budget=B, val_split=vs, feasible=r is not None,
                       params=A2.pstr(r))
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                row[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                row[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            sr.append(row)
    with (OUT / "unseen2_selected.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sr[0]))
        w.writeheader()
        w.writerows(sr)
    boot = [b for x in res for b in x["boot"]]
    with (OUT / "unseen2_bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(boot[0]))
        w.writeheader()
        w.writerows(boot)
    tm = [t for x in res for t in x["timing"]]
    with (OUT / "unseen2_alarmtiming.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tm[0]))
        w.writeheader()
        w.writerows(tm)


def summary(R, settings, repro, bootrep):
    T = X.Tab(R)
    L = ["# Experiment H2, unseen-task protocol: detector OR pooled timer", "",
         "Script `scripts/opv_unseen2.py` (reuses `opv_extra.py` / `opv_analysis2.py`: loaders, fcp_tau thresholds, "
         "leave-one-out val selection, time-saved accounting, paired bootstrap). Folds `unseen_*` of results/audit_CV. "
         "`<det>_global OR timer_pooled`: abort at the earlier of the detector alarm (tau = fcp_tau of the whole-episode "
         "max of the fold's val successes, alpha da) and the pooled timer (one threshold for all tasks = (1-ta) quantile "
         "of the other tasks' train+val success lengths, abort at call Q+1). Grid: da and ta each in {off, "
         + ", ".join(f"{a:g}" for a in ALPHAS) + "} (64 points, singles nested). Selection on val (LOO for "
         "calibration successes): val loss <= B, max val failure time saved (ties: lower val loss, smaller da+ta, "
         "fewer components). Test numbers in %, summed over folds; probes mean ± sd over 3 seeds. Existing four rows "
         "recomputed with the same code path and asserted identical to `unseen_selected.csv`.", ""]

    def params(s, rule, B):
        return "; ".join(A2.pstr(r) for r in T.sel(s, rule, B))

    for B in [0.10, 0.05]:
        L += [f"## Budget {B:.0%}: test failure time saved % (realised test successes lost %)", "",
              "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
        for rule in ALL_RULES:
            L.append(f"| {rule} | " + " | ".join(T.cell(s, rule, B) for s in settings) + " |")
        L += ["", f"Chosen parameters at {B:.0%} (per seed):", ""]
        for rule in ALL_RULES:
            L.append(f"- `{rule}`: " + " | ".join(f"{s}: {params(s, rule, B)}" for s in settings))
        L.append("")
    L += ["## AUC20 of the test frontier (optimistic: test-selected envelope over each family's whole grid)", "",
          "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for rule in ALL_RULES:
        L.append(f"| {rule} | " + " | ".join(f"{100*T.env(s, rule):.1f}" for s in settings) + " |")
    L += ["", "## Paired bootstrap", "", X.BOOT_NOTE, ""]
    pn = {f"{a} - {b}" for a, b in PAIRS_NEW}
    for B in [0.10, 0.05]:
        Lb = X.boot_table({s: dict(R[s], boot=[b for b in R[s]["boot"] if b["pair"] in pn]) for s in settings}, settings, B)
        L += [f"### Budget {B:.0%}", ""] + Lb + [""]
    L += ["## Alarm timing of the single detector rules at their selected 10 % points (test failures caught)", "",
          "`median a/L` = median over caught test failures (alarm a < L) of alarm call / failure length; `before timer` = "
          "share of those caught failures whose alarm comes strictly before the abort call of `timer_pooled` at its own "
          "selected 10 % point (timer not firing on the episode counts as 'before'). Probes: mean ± sd over seeds "
          "(per-seed values in unseen2_alarmtiming.csv).", "",
          "| setting | timer_pooled 10 % point | rule | caught / failures | median a/L | before timer (%) | timer fires on caught (%) |",
          "|---|---|---|---|---|---|---|"]
    for s in settings:
        for rule in ["stac_cumsum_global", "feat_only_global", "full_global"]:
            ts = [t for t in R[s]["timing"] if t["rule"] == rule]
            f = lambda k, p=1: V1.fmt([t[k] for t in ts], pct=(p == 100), nd=2 if p == 1 else 1)  # noqa: E731
            L.append(f"| {s} | {ts[0]['timer_params']} | {rule} | "
                     f"{'/'.join(str(t['n_caught']) for t in ts)} of {ts[0]['n_fail']} | {f('median_alarm_frac')} | "
                     f"{f('share_before_timer', 100)} | "
                     f"{V1.fmt([t['n_timer_fires_on_caught'] / t['n_caught'] for t in ts if t['n_caught']])} |")
    L += ["", "Median a/L of the timer itself on the failures it catches: " +
          "; ".join(f"{s} {R[s]['timing'][0]['timer_median_frac_on_its_caught']:.2f}" for s in settings), ""]
    L += ["## Sanity checks", ""]
    n, nkeys, bad = repro
    L.append(f"- Reproduction: {n} selected rows of never / {', '.join(OLD_RULES)} (both budgets, val_loo and val_in, "
             f"all seeds) compared field by field with `unseen_selected.csv` ({nkeys} rows there): "
             f"{'all identical' if not bad and n == nkeys else str(len(bad)) + ' DIFFERENCES'}.")
    nb, bb = bootrep
    L.append(f"- Bootstrap reproduction: the {nb} rows of the existing unseen pairs recomputed here are "
             f"{'identical' if not bb else 'DIFFERENT (' + str(len(bb)) + ' fields)'} to `unseen_bootstrap.csv` "
             "(same resampling stream).")
    nest = [z for s in settings for z in R[s]["nest"]]
    viol = [z for z in nest if not z["ok"]]
    L.append(f"- Nesting: {len(nest)} comparisons (3 combinations x seeds x 2 parts x 2 budgets x val_loo/val_in): "
             f"combination's selected val failure time saved below a part's in {len(viol)} cases"
             + ("" if not viol else ": " + "; ".join(f"{z['rule']} {z['seed']} B={z['budget']} {z['val_split']} vs "
                                                         f"{z['part']}: {z['combo']:.4f} < {z['part_val']:.4f}" for z in viol)) + ".")
    eq = []
    for s in settings:
        for B in BUDGETS:
            for rule in NEW_RULES:
                for r in T.sel(s, rule, B):
                    if r is not None:
                        eq.append("det" if r["timer_alpha"] == "" else "timer" if r["det_alpha"] == "" else "both")
    L.append(f"- Selected combined points (val_loo, all settings, budgets, seeds; n = {len(eq)}): both components "
             f"active {eq.count('both')}, detector only {eq.count('det')}, timer only {eq.count('timer')}.")
    L += ["", "Files: `unseen2_frontier.csv`, `unseen2_selected.csv`, `unseen2_bootstrap.csv` (six new pairs + the two "
          "existing pairs), `unseen2_alarmtiming.csv`.", ""]
    (OUT / "summary_unseen2.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    assert A2.selftest_loo()
    settings = V1.SETTINGS
    jobs = []
    for s in settings:
        folds = sorted((p.stem for p in (CV / "folds" / s).glob("unseen_*.json")), key=lambda x: int(x.split("_")[-1]))
        jobs.append((s, folds))
    with Pool(max(1, min(a.procs, 3))) as pool:
        res = pool.map(run, jobs)
    R = {x["setting"]: x for x in res}
    repro = check_reproduction(res)
    bootrep = check_boot(res)
    write_csvs(res)
    summary(R, settings, repro, bootrep)
    n, nkeys, bad = repro
    print(f"rows {sum(len(x['rows']) for x in res)}; reproduction {n}/{nkeys} rows, {len(bad)} differences; "
          f"bootstrap reproduction {bootrep[0]} rows, {len(bootrep[1])} differences; "
          f"nesting violations {sum(not z['ok'] for x in res for z in x['nest'])}")
    assert not bad and n == nkeys, bad[:10]
    assert not bootrep[1], bootrep[1][:10]


if __name__ == "__main__":
    main()
