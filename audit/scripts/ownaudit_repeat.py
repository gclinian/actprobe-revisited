"""F-audit A5: outcome repeatability of twins (no detector).

Twins = the two episodes of one (task, initial state) with noise seeds 0 and 1 (same LIBERO init state; different
policy noise stream and different reset seed, see counts.md for whether fixture placement differs). y = 1 failure.
Per suite and overall:
  * 2x2 table seed 0 x seed 1 outcomes;
  * agreement rate of twins vs agreement of two episodes of the SAME task with DIFFERENT initial states (all such
    pairs among the episodes of the twin pairs, pooled over tasks; expectation under within-task independence
    = 1 - 2 p_g (1 - p_g) averaged with the same pair weights);
  * ICC = covariance of twin outcomes within task / outcome variance within task: outcomes centred by the task mean
    (over the task's twin-pair episodes), ICC = sum_pairs c0 c1 / (sum_episodes c^2 / 2)  (pooled over tasks; per
    task for tasks with >= 10 failures and >= 10 successes among twin-pair episodes);
  * twin-score AUROC: score of an episode = its twin's outcome; same-task failure-success pairs (ties 0.5), pairs
    summed over tasks = what one other sample of the outcome under the same initial state tells (the ceiling for
    a pre-execution detector that sees only the initial state, estimated with one sample).
Bootstrap (2000, percentile 95 %): (i) over initial states = twin pairs resampled within task; (ii) over tasks = tasks
resampled with replacement with all their pairs. Task means are recomputed on every resample.
Usage: python scripts/ownaudit_repeat.py
Out: results/own/repeatability.md, results/own/repeatability.csv
"""
import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import numpy as np  # noqa: E402

N_BOOT = 2000
OUTMD = O.RUN / "results/own/repeatability.md"
OUTCSV = O.RUN / "results/own/repeatability.csv"


def stats(pairs_by_task):
    """pairs_by_task: {task: array (n, 2) of (y_seed0, y_seed1)}. Returns dict of statistics."""
    tab = np.zeros((2, 2))
    num = den = 0.
    ag_tw = n_tw = 0
    ag_d = n_d = exp_d = 0.
    U = P = 0.
    for t, A in pairs_by_task.items():
        if len(A) == 0:
            continue
        for a, b in A:
            tab[int(a), int(b)] += 1
        y = A.ravel().astype(float)
        p = y.mean()
        c = A - p
        num += (c[:, 0] * c[:, 1]).sum()
        den += (c ** 2).sum() / 2
        ag_tw += (A[:, 0] == A[:, 1]).sum()
        n_tw += len(A)
        n = len(y)
        nf = y.sum()
        ns = n - nf
        same_pairs = nf * (nf - 1) / 2 + ns * (ns - 1) / 2 - (A[:, 0] == A[:, 1]).sum()
        all_pairs = n * (n - 1) / 2 - len(A)
        ag_d += same_pairs
        n_d += all_pairs
        exp_d += all_pairs * (1 - 2 * p * (1 - p))
        # twin-score AUROC within task
        s = A[:, ::-1].ravel().astype(float)   # score = twin's outcome
        f, sc = s[y == 1], s[y == 0]
        if len(f) and len(sc):
            U += ((f[:, None] > sc[None]).sum() + 0.5 * (f[:, None] == sc[None]).sum())
            P += len(f) * len(sc)
    return dict(n_pairs=n_tw, tab=tab, agree_twins=ag_tw / n_tw if n_tw else np.nan,
                agree_diff_init=ag_d / n_d if n_d else np.nan, agree_diff_init_expected=exp_d / n_d if n_d else np.nan,
                icc=num / den if den > 0 else np.nan, twin_auroc=U / P if P else np.nan, twin_auroc_pairs=P)


def boot(pairs_by_task, rng):
    keys = sorted(pairs_by_task)
    out_i, out_t = defaultdict(list), defaultdict(list)
    for _ in range(N_BOOT):
        bi = {t: pairs_by_task[t][rng.integers(0, len(pairs_by_task[t]), len(pairs_by_task[t]))] for t in keys}
        si = stats(bi)
        tk = rng.integers(0, len(keys), len(keys))
        bt = {f"{keys[j]}#{n}": pairs_by_task[keys[j]] for n, j in enumerate(tk)}
        st = stats(bt)
        for k in ["agree_twins", "agree_diff_init", "icc", "twin_auroc"]:
            out_i[k].append(si[k])
            out_t[k].append(st[k])

    def ci(v):
        v = np.array(v, float)
        v = v[np.isfinite(v)]
        return (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) if len(v) else (np.nan, np.nan)
    return {k: ci(v) for k, v in out_i.items()}, {k: ci(v) for k, v in out_t.items()}


def strata_section(rng, rows):
    """S1 (exact vs fixture-shifted twins) and S3 (dose check), lead 09:35. Uses ownaudit_twinlib.twin_strata()."""
    import ownaudit_twinlib as TL
    st = TL.twin_strata()
    md = ["", "## S1. Exact twins vs fixture-shifted twins", "",
          "Exact twins = identical fixture positions after reset AND identical object positions at the first policy "
          "step (max |diff| <= 1e-6 m); fixture-shifted = the rest (fixture placement comes from the per-seed reset "
          "seed). Which tasks have fixtures that move between resets:", ""]
    by_task = defaultdict(list)
    for g, v in st.items():
        by_task[(v["suite"], v["task"])].append(v)
    lines = defaultdict(list)
    for (su, t), vs in sorted(by_task.items()):
        lines[su].append((t.split("/", 1)[1], sum(not x["exact"] for x in vs), len(vs)))
    for su in O.SUITES:
        if su in lines:
            sh = [f"{t} ({k}/{n})" for t, k, n in lines[su] if k]
            md.append(f"- {su}: {sum(1 for _, k, _ in lines[su] if k)} of {len(lines[su])} tasks fixture-shifted"
                      + (": " + "; ".join(sh) if sh else ""))
    mixed = [k for k, vs in by_task.items() if 0 < sum(not x["exact"] for x in vs) < len(vs)]
    md += ["", f"Tasks with BOTH strata: {len(mixed)}. " + (
        "The stratum is a property of the task (scene), not of the pair: every task is either all-exact or "
        "all-shifted, so exact vs shifted is confounded with task / scene; the comparison below is BETWEEN tasks "
        "and cannot separate fixture placement from scene differences (within-task evidence: S3)."
        if not mixed else ""), "",
           "| scope | stratum | pairs | tasks | SS | discordant | FF | failure rate | agreement | ICC [init] [task] | "
           "twin-score AUROC [init] [task] |", "|---|---|---|---|---|---|---|---|---|---|---|"]

    def pb_of(filt):
        d = defaultdict(list)
        for v in st.values():
            if filt(v):
                d[v["task"]].append(v["labels"])
        return {t: np.array(x) for t, x in d.items()}

    scopes = [("all", lambda v: True)] + [(su, (lambda su_: lambda v: v["suite"] == su_)(su)) for su in O.SUITES
                                           if any(v["suite"] == su for v in st.values())]
    diffs = []
    for name, f in scopes:
        per = {}
        for sname, sf in [("exact", lambda v: v["exact"]), ("shifted", lambda v: not v["exact"])]:
            pb = pb_of(lambda v: f(v) and sf(v))
            if not pb:
                md.append(f"| {name} | {sname} | 0 | 0 | | | | | | | |")
                continue
            r = stats(pb)
            bi, bt = boot(pb, rng)
            tb = r["tab"]
            fr = (tb[1].sum() + tb[:, 1].sum()) / (2 * tb.sum())
            g = lambda k: f"{r[k]:.3f} [{bi[k][0]:.3f}, {bi[k][1]:.3f}] [{bt[k][0]:.3f}, {bt[k][1]:.3f}]"  # noqa: E731
            md.append(f"| {name} | {sname} | {r['n_pairs']} | {len(pb)} | {int(tb[0, 0])} | {int(tb[0, 1] + tb[1, 0])} | "
                      f"{int(tb[1, 1])} | {fr:.3f} | {g('agree_twins')} | {g('icc')} | {g('twin_auroc')} |")
            rows.append(dict(scope=f"{name}|{sname}", level="stratum", n_pairs=r["n_pairs"], n_tasks=len(pb),
                             SS=int(tb[0, 0]), SF=int(tb[0, 1]), FS=int(tb[1, 0]), FF=int(tb[1, 1]), fail_rate=fr,
                             agree_twins=r["agree_twins"], icc=r["icc"], icc_ci_init_lo=bi["icc"][0],
                             icc_ci_init_hi=bi["icc"][1], icc_ci_task_lo=bt["icc"][0], icc_ci_task_hi=bt["icc"][1],
                             twin_auroc=r["twin_auroc"], twin_auroc_pairs=r["twin_auroc_pairs"]))
            per[sname] = pb
        if len(per) == 2:
            e, s_ = per["exact"], per["shifted"]
            pt = stats(e)["icc"] - stats(s_)["icc"]
            di, dt = [], []
            ke, ks = sorted(e), sorted(s_)
            for _ in range(N_BOOT):
                be = {t: e[t][rng.integers(0, len(e[t]), len(e[t]))] for t in ke}
                bs = {t: s_[t][rng.integers(0, len(s_[t]), len(s_[t]))] for t in ks}
                di.append(stats(be)["icc"] - stats(bs)["icc"])
                te = rng.integers(0, len(ke), len(ke))
                ts = rng.integers(0, len(ks), len(ks))
                dt.append(stats({f"{ke[j]}#{n}": e[ke[j]] for n, j in enumerate(te)})["icc"]
                          - stats({f"{ks[j]}#{n}": s_[ks[j]] for n, j in enumerate(ts)})["icc"])
            q = lambda x: np.nanpercentile(np.array(x, float), [2.5, 97.5])  # noqa: E731
            diffs.append((name, pt, q(di), q(dt), len(ke), len(ks)))
    md += ["", "ICC difference exact - shifted (bootstrap over initial states within task / over tasks within "
           "stratum; between-task comparison, see above):", "",
           "| scope | ICC exact - shifted | [init] | [task] | tasks exact / shifted |", "|---|---|---|---|---|"]
    for name, pt, a, b, ne, ns in diffs:
        md.append(f"| {name} | {pt:+.3f} | [{a[0]:+.3f}, {a[1]:+.3f}] | [{b[0]:+.3f}, {b[1]:+.3f}] | {ne} / {ns} |")
        rows.append(dict(scope=f"{name}|icc_exact_minus_shifted", level="stratum_diff", icc=pt,
                         icc_ci_init_lo=a[0], icc_ci_init_hi=a[1], icc_ci_task_lo=b[0], icc_ci_task_hi=b[1]))
    # S3 dose check
    sh = [v for v in st.values() if not v["exact"]]
    md += ["", "## S3. Dose check: discordance vs size of the fixture shift (fixture-shifted pairs only)", ""]
    if len(sh) >= 30:
        fd = np.array([v["fix_disp"] for v in sh])
        dis = np.array([float(v["labels"][0] != v["labels"][1]) for v in sh])
        tk = np.array([v["task"] for v in sh])
        edges = np.quantile(fd, [1 / 3, 2 / 3])
        bins = np.digitize(fd, edges)
        tmean = {t: dis[tk == t].mean() for t in set(tk)}
        cen = dis - np.array([tmean[t] for t in tk])
        md += [f"{len(sh)} pairs, {len(set(tk))} tasks; bins = tertiles of max fixture displacement over all shifted "
               "pairs; task-adjusted = mean of (discordant - the task's discordance rate among its shifted pairs), "
               "i.e. a within-task comparison.", "",
               "| bin | fixture shift range (cm) | pairs | discordant | discordance rate | task-adjusted |",
               "|---|---|---|---|---|---|"]
        for k in range(3):
            m = bins == k
            md.append(f"| {k + 1} | {100 * fd[m].min():.2f}-{100 * fd[m].max():.2f} | {int(m.sum())} | {int(dis[m].sum())} | "
                      f"{dis[m].mean():.3f} | {cen[m].mean():+.3f} |")
            rows.append(dict(scope=f"S3_bin{k + 1}", level="dose", n_pairs=int(m.sum()), discordant=int(dis[m].sum()),
                             discordance=float(dis[m].mean()), task_adjusted=float(cen[m].mean()),
                             fix_lo_m=float(fd[m].min()), fix_hi_m=float(fd[m].max())))
        # bootstrap of bin3 - bin1 task-adjusted, pairs resampled within task (task means recomputed)
        ut = sorted(set(tk))
        idx_t = {t: np.where(tk == t)[0] for t in ut}
        bb = []
        for _ in range(N_BOOT):
            sel = np.concatenate([rng.choice(idx_t[t], len(idx_t[t])) for t in ut])
            d_, b_, t_ = dis[sel], bins[sel], tk[sel]
            mu = {t: d_[t_ == t].mean() for t in ut}
            c_ = d_ - np.array([mu[t] for t in t_])
            if (b_ == 2).any() and (b_ == 0).any():
                bb.append(c_[b_ == 2].mean() - c_[b_ == 0].mean())
        pt = cen[bins == 2].mean() - cen[bins == 0].mean()
        lo, hi = np.percentile(bb, [2.5, 97.5])
        md += ["", f"Task-adjusted discordance, top minus bottom tertile: {pt:+.3f} [{lo:+.3f}, {hi:+.3f}] "
               "(bootstrap over initial states within task)."]
        rows.append(dict(scope="S3_bin3_minus_bin1", level="dose", task_adjusted=float(pt), ci_lo=float(lo), ci_hi=float(hi)))
    else:
        md.append(f"Only {len(sh)} fixture-shifted pairs: not computed.")
    return md


def main():
    tab = O.load_eps_table()
    info = json.loads((O.DS / "audit_info.json").read_text())
    by_g = defaultdict(dict)
    for r in tab:
        by_g[(r["suite"], r["task_id"], r["init"])][r["seed"]] = r["label"]
    pairs = defaultdict(lambda: defaultdict(list))
    for (s, t, i), d in by_g.items():
        if 0 in d and 1 in d:
            pairs[s][t].append((d[0], d[1]))
    rng = np.random.default_rng(0)
    rows = []
    md = ["# Outcome repeatability of twins (F-audit A5)", "",
          f"Data: results/own/audit/dataset built {info['built']} ({info['n_episodes']} episodes of 4,000 planned). "
          "Twins = same task and LIBERO initial state, noise seeds 0 and 1 (different policy noise and reset seed). "
          f"Twin pairs: {info['twins'].get('pairs', 0)}; identical init state for "
          f"{info['twins'].get('same_init_state', 0)}, identical initial object positions for "
          f"{info['twins'].get('same_init_obj_pos_1e-4', 0)}, identical fixture positions after reset for "
          f"{info['twins'].get('same_fixture_pos_1e-6', 0)}. y = 1 failure. Generated by scripts/ownaudit_repeat.py; "
          "definitions in its docstring. Intervals: 95 % percentile bootstrap, 2000 resamples, [over initial "
          "states (pairs within task)] [over tasks].", ""]
    n_all = sum(len(v) for s in pairs.values() for v in s.values())
    if n_all == 0:
        md += ["**No (task, initial state) has both seeds finished yet** (the campaign runs all seed-0 episodes "
               "first). Nothing in this file can be computed yet; rerun `bash scripts/ownaudit_pipeline.sh` when "
               "seed-1 episodes exist.", ""]
        OUTMD.write_text("\n".join(md) + "\n")
        with OUTCSV.open("w", newline="") as f:
            csv.writer(f).writerow(["scope", "n_pairs", "note"])
            csv.writer(f).writerow(["all", 0, "no twin pairs yet"])
        print("no twins yet")
        return
    scopes = [(s, dict((t, np.array(v)) for t, v in pairs[s].items())) for s in O.SUITES if s in pairs]
    scopes.append(("all", {t: np.array(v) for s in pairs for t, v in pairs[s].items()}))
    md += ["## Per suite and overall", "",
           "| scope | twin pairs | tasks | seed0 S / seed1 S | S / F | F / S | F / F | failure rate | twin agreement "
           "| different-init agreement (independence expectation) | ICC | twin-score same-task AUROC (pairs) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, pb in scopes:
        st = stats(pb)
        bi, bt = boot(pb, rng)
        tb = st["tab"]
        fr = (tb[1].sum() + tb[:, 1].sum()) / (2 * tb.sum())
        f = lambda k: f"{st[k]:.3f} [{bi[k][0]:.3f}, {bi[k][1]:.3f}] [{bt[k][0]:.3f}, {bt[k][1]:.3f}]"  # noqa: E731
        md.append(f"| {name} | {st['n_pairs']} | {len(pb)} | {int(tb[0, 0])} | {int(tb[0, 1])} | {int(tb[1, 0])} | "
                  f"{int(tb[1, 1])} | {fr:.3f} | {f('agree_twins')} | {f('agree_diff_init')} "
                  f"({st['agree_diff_init_expected']:.3f}) | {f('icc')} | {f('twin_auroc')} ({int(st['twin_auroc_pairs'])}) |")
        rows.append(dict(scope=name, level="suite" if name != "all" else "all", n_pairs=st["n_pairs"], n_tasks=len(pb),
                         SS=int(tb[0, 0]), SF=int(tb[0, 1]), FS=int(tb[1, 0]), FF=int(tb[1, 1]), fail_rate=fr,
                         **{f"{k}{suf}": v for k in ["agree_twins", "agree_diff_init", "icc", "twin_auroc"]
                            for suf, v in [("", st[k]), ("_ci_init_lo", bi[k][0]), ("_ci_init_hi", bi[k][1]),
                                           ("_ci_task_lo", bt[k][0]), ("_ci_task_hi", bt[k][1])]},
                         agree_diff_init_expected=st["agree_diff_init_expected"],
                         twin_auroc_pairs=st["twin_auroc_pairs"]))
    md += ["", "## Per task (tasks with >= 10 failures and >= 10 successes among twin-pair episodes)", "",
           "| suite | task | twin pairs | failures / episodes | twin agreement | ICC [over initial states] | "
           "twin-score AUROC |", "|---|---|---|---|---|---|---|"]
    for s in O.SUITES:
        for t in sorted(pairs.get(s, {})):
            A = np.array(pairs[s][t])
            nf = int(A.sum())
            if nf < 10 or 2 * len(A) - nf < 10:
                continue
            st = stats({t: A})
            ics = []
            for _ in range(N_BOOT):
                ics.append(stats({t: A[rng.integers(0, len(A), len(A))]})["icc"])
            ics = np.array(ics)
            ics = ics[np.isfinite(ics)]
            lo, hi = np.percentile(ics, [2.5, 97.5])
            md.append(f"| {s} | {t.split('/', 1)[1]} | {len(A)} | {nf} / {2 * len(A)} | {st['agree_twins']:.3f} | "
                      f"{st['icc']:.3f} [{lo:.3f}, {hi:.3f}] | {st['twin_auroc']:.3f} |")
            rows.append(dict(scope=t, level="task", n_pairs=len(A), n_tasks=1, fail_rate=nf / (2 * len(A)),
                             agree_twins=st["agree_twins"], icc=st["icc"], icc_ci_init_lo=lo, icc_ci_init_hi=hi,
                             twin_auroc=st["twin_auroc"], twin_auroc_pairs=st["twin_auroc_pairs"]))
    md += strata_section(rng, rows)
    n_seed0 = sum(1 for r in tab if r["seed"] == 0)
    md += ["", f"Episodes: {len(tab)} ({n_seed0} seed 0, {len(tab) - n_seed0} seed 1); twin pairs {n_all}. "
           f"Generated {time.strftime('%Y-%m-%d %H:%M')}."]
    OUTMD.write_text("\n".join(md) + "\n")
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("scope", "level", "n_pairs"), k))
    with OUTCSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("\n".join(md[:20]))


if __name__ == "__main__":
    main()
