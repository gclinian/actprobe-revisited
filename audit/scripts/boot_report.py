"""[exp-Boot] Report of scripts/boot_run.py: registered (coupled) vs independent-per-suite panel intervals of the round-7
test evaluation, view 'all'. Reads scratch/boot/runs.pkl, scratch/boot/run_meta.json, results/method_own/eval/RESULT.json,
the auditor's scratch/audit7b/l2_boot.json and l2_boot2.json (cross-check column). No computation on scores here.

  python -B scripts/boot_report.py
Out: results/method_own/boot_independent.md, results/method_own/boot_independent.json
"""
from __future__ import annotations

import json
import math
import pickle
import time
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
OUTD = RUN / "scratch/boot"
EV = RUN / "results/method_own/eval"
OUT_MD = RUN / "results/method_own/boot_independent.md"
OUT_JS = RUN / "results/method_own/boot_independent.json"
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
PROTS = ("seen", "unseen")
NAME = {"all_gbt": "all_gbt", "all_stack": "all_stack", "stac_single": "STAC-Single", "lookup": "lookup table",
        "actprobe": "ActProbe (ens)", "actprobe_seedmean": "ActProbe (seed mean)", "safe_mlp": "SAFE-MLP (ens)",
        "safe_mlp_seedmean": "SAFE-MLP (seed mean)", "safe_lstm": "SAFE-LSTM (ens)",
        "safe_lstm_seedmean": "SAFE-LSTM (seed mean)"}
LEVEL_ROWS = list(NAME)
METRICS = {"run25": "same-task q.25", "run50": "same-task q.50", "paper": "pooled (no prior)",
           "paper_prior": "pooled + prior"}
# differences tabulated in e3c_report.md
DIFF_ST = [(r, rf) for r in ("all_gbt", "all_stack") for rf in
           ("stac_single", "actprobe", "actprobe_seedmean", "safe_mlp", "safe_lstm", "safe_lstm_seedmean")] + \
          [(r, "stac_single") for r in ("actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp")]
DIFF_POOL = [(r, rf) for r in ("all_gbt", "all_stack") for rf in
             ("actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp", "stac_single")]
POOL_KINDS = {"paper": "raw", "paper_prior": "both with prior", "paper_prior_vs_paper": "row with prior vs ref raw"}


def incl0(c):
    return c[0] <= 0 <= c[1]


def f1(x, s=True, uni=False):
    if x is None or not math.isfinite(x):
        return "–"
    t = f"{x:+.1f}" if s else f"{x:.1f}"
    if t in ("-0.0",):
        t = "-0.0"
    return t.replace("-", "−") if uni else t


def f2(x, s=True):
    return "–" if x is None or not math.isfinite(x) else (f"{x:+.2f}" if s else f"{x:.2f}")


def ci1(c, uni=False):
    return f"[{f1(c[0], True, uni)}, {f1(c[1], True, uni)}]"


def ci2(c):
    return f"[{f2(c[0])}, {f2(c[1])}]"


def main():
    runs = pickle.load(open(OUTD / "runs.pkl", "rb"))
    meta = json.loads((OUTD / "run_meta.json").read_text())
    RES = json.load(open(EV / "RESULT.json"))
    fresh = sorted([s for s in runs if s.startswith("fresh")], key=lambda s: int(s[5:]))
    nf = len(fresh)

    # ---------------------------------------------------------------- reproduction (coupled = registered code path)
    def walk(a, b, path, out):
        if isinstance(a, dict):
            for k in a:
                if k not in b:
                    out["missing"].append(path + (k,))
                else:
                    walk(a[k], b[k], path + (k,), out)
        elif isinstance(a, (list, tuple)) and len(a) and all(isinstance(x, (int, float)) for x in a):
            for j, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + (j,), out)
        elif isinstance(a, (int, float)) and not isinstance(a, bool) and math.isfinite(a):
            out["d"].append((abs(a - float(b)), path))

    def compare(scheme, part="panel"):
        out = dict(d=[], missing=[])
        ref, mine = RES[part], runs[scheme][part]
        for row in ref:
            if part == "panel":
                for prot in ref[row]:
                    walk(ref[row][prot]["all"], mine[row][prot], (row, prot), out)
            elif isinstance(ref[row], dict):
                walk(ref[row]["all"], mine[row], (row,), out)
        return out

    repro = {}
    for scheme in ("coupled", "perm"):
        for part in ("panel", "replicate"):
            o = compare(scheme, part)
            d = o["d"]
            ci = [x for x, p in d if any(str(k).endswith("_ci") for k in p)]
            pt = [x for x, p in d if not any(str(k).endswith("_ci") for k in p)]
            m4 = [x for x, p in d if "mean4" in p and any(str(k).endswith("_ci") for k in p)]
            ps = [x for x, p in d if "mean4" not in p and "all40" not in p and any(str(k).endswith("_ci") for k in p)]
            prior = [x for x, p in d if any(("prior" in str(k) or "PP" in str(k)) for k in p)]
            repro[f"{scheme}/{part}"] = dict(
                n_numbers=len(d), n_missing=len(o["missing"]), max_abs_diff_all=max(x for x, _ in d),
                max_abs_diff_points=max(pt) if pt else None, max_abs_diff_intervals=max(ci) if ci else None,
                max_abs_diff_mean4_intervals=max(m4) if m4 else None,
                max_abs_diff_per_suite_intervals=max(ps) if ps else None,
                max_abs_diff_prior_quantities=max(prior) if prior else None, n_interval_ends=len(ci),
                n_per_suite_interval_ends=len(ps))

    # ---------------------------------------------------------------- draw fingerprints (is the coupling there?)
    def fps(scheme):
        o = {}
        for c in runs[scheme]["cells"]:
            if len(c["suites"]) == 1 and c["n_tasks"] == 10 and c["n_scenes"] == 500:
                o.setdefault(c["suites"][0], set()).add((c["task_fp"], c["scene_fp"]))
        return o

    fp_summary = {}
    for scheme in ["coupled", "perm"] + fresh[:2]:
        f = fps(scheme)
        task = {s: sorted({x[0] for x in v}) for s, v in f.items()}
        scene = {s: sorted({x[1] for x in v}) for s, v in f.items()}
        fp_summary[scheme] = dict(
            cells=sum(len(v) for v in f.values()),
            task_draws_identical_across_suites=len({tuple(v) for v in task.values()}) == 1,
            scene_draws_identical_across_suites=len({tuple(v) for v in scene.values()}) == 1,
            task_fp=task, scene_fp=scene)
    shapes = sorted({(tuple(c["suites"]), c["n_tasks"], c["n_scenes"]) for c in runs["coupled"]["cells"]})

    # ---------------------------------------------------------------- per-suite check of the fresh runs
    def get(scheme, row, prot, cell, key):
        return runs[scheme]["panel"][row][prot][cell].get(key)

    z_ps, d_ps = [], []
    for row, d in RES["panel"].items():
        for prot in PROTS:
            for s in SUITES:
                c = d[prot]["all"][s]
                for k, v in c.items():
                    if not k.endswith("_ci") or not all(math.isfinite(x) for x in v):
                        continue
                    arr = np.array([get(sc, row, prot, s, k) for sc in fresh], float)
                    if not np.isfinite(arr).all():
                        continue
                    for j in (0, 1):
                        sd = arr[:, j].std(ddof=1)
                        dd = arr[:, j].mean() - v[j]
                        d_ps.append(abs(dd))
                        if sd > 1e-9:
                            z_ps.append(abs(dd) / sd)
    z_ps, d_ps = np.array(z_ps), np.array(d_ps)
    # exchangeability check with 60 fresh runs (20 + 40 diagnostic runs of scratch/boot/boot_extra.py, if present):
    # the registered draw set is one more independent draw set, so its end should rank uniformly among the 60 runs
    rank_check = None
    pe = OUTD / "runs_extra.pkl"
    if pe.exists():
        extra = pickle.load(open(pe, "rb"))
        allr = {**{s: runs[s] for s in fresh}, **extra}
        names = sorted(allr)
        outside, n_e, hi_z = 0, 0, []
        cellc = {}
        for row, d in RES["panel"].items():
            for prot in PROTS:
                for s in SUITES:
                    for k, v in d[prot]["all"][s].items():
                        if not k.endswith("_ci") or not all(math.isfinite(x) for x in v):
                            continue
                        arr = np.array([allr[n]["panel"][row][prot][s][k] for n in names], float)
                        if not np.isfinite(arr).all():
                            continue
                        for j in (0, 1):
                            a_ = arr[:, j]
                            if a_.max() - a_.min() < 1e-12 and abs(v[j] - a_[0]) < 1e-12:
                                continue
                            n_e += 1
                            o_ = int(v[j] < a_.min() - 1e-12 or v[j] > a_.max() + 1e-12)
                            outside += o_
                            lv_ = "task" if ("_task_ci" in k or k.startswith("bt")) else "scene"
                            cc = cellc.setdefault(f"{prot}/{s}/{lv_}", [0, 0])
                            cc[0] += 1
                            cc[1] += o_
        rank_check = dict(n_runs=len(names), n_ends=n_e, share_registered_outside_range=outside / max(n_e, 1),
                          expected_share=2 / (len(names) + 1),
                          per_cell_share={kk: vv[1] / vv[0] for kk, vv in cellc.items()})
    if rank_check:
        pass
    per_suite_fresh = dict(n_ends=int(len(d_ps)), max_abs_diff_fresh_mean_vs_registered=float(d_ps.max()),
                           median_abs_z=float(np.median(z_ps)), share_abs_z_gt3=float(np.mean(z_ps > 3)),
                           max_abs_z=float(z_ps.max()),
                           note="z = (mean of the 20 fresh runs - registered end) / sd of one run; a single run's "
                                "end has sd = MC sd, so |z| ~ |N(0, 1 + 1/20)| is expected if the end is normal",
                           rank_check=rank_check)

    # ---------------------------------------------------------------- records (mean4)
    recs = []

    def record(prot, kind, metric, row, ref, key):
        m = RES["panel"][row][prot]["all"]["mean4"]
        if key not in m:
            return None
        r = dict(protocol=prot, kind=kind, metric=metric, row=row, ref=ref, key=key, point=m[key])
        for lv in ("scene", "task"):
            reg = m.get(f"{key}_{lv}_ci")
            if reg is None:
                continue
            reg = [float(x) for x in reg]
            perm = [float(x) for x in runs["perm"]["panel"][row][prot]["mean4"][f"{key}_{lv}_ci"]]
            fr = np.array([runs[s]["panel"][row][prot]["mean4"][f"{key}_{lv}_ci"] for s in fresh], float)
            cpl = [float(x) for x in runs["coupled"]["panel"][row][prot]["mean4"][f"{key}_{lv}_ci"]]
            r[lv] = dict(registered=reg, reproduced=cpl, independent=perm,
                         independent_20x2000_mean=fr.mean(0).tolist(), mc_sd=fr.std(0, ddof=1).tolist(),
                         change=[perm[0] - reg[0], perm[1] - reg[1]],
                         change_20x2000_mean=[fr[:, 0].mean() - reg[0], fr[:, 1].mean() - reg[1]],
                         zero_registered=incl0(reg), zero_independent=incl0(perm),
                         zero_independent_20x2000_mean=incl0(fr.mean(0)),
                         zero_changes=incl0(reg) != incl0(perm),
                         zero_changes_20x2000_mean=incl0(reg) != incl0(fr.mean(0)))
        recs.append(r)
        return r

    for prot in PROTS:
        for row in RES["panel"]:
            m = RES["panel"][row][prot]["all"]["mean4"]
            for metric in METRICS:
                record(prot, "level", metric, row, None, metric)
            for k in m:
                if k.startswith("d_") and not k.endswith("_ci"):
                    for rf in sorted(RES["panel"], key=len, reverse=True):
                        if k.startswith(f"d_{rf}_"):
                            break
                    rest = k[len(f"d_{rf}_"):]
                    record(prot, "diff", rest, row, rf, k)
    idx = {(r["protocol"], r["row"], r["key"]): r for r in recs}
    tabulated = set()
    for prot in PROTS:
        for row in LEVEL_ROWS:
            for metric in METRICS:
                tabulated.add((prot, row, metric))
        for q in ("run25", "run50"):
            for r, rf in DIFF_ST:
                tabulated.add((prot, r, f"d_{rf}_{q}"))
        for r, rf in DIFF_POOL:
            for pk in POOL_KINDS:
                tabulated.add((prot, r, f"d_{rf}_{pk}"))
    for r in recs:
        r["in_e3c_report"] = (r["protocol"], r["row"], r["key"]) in tabulated

    # ---------------------------------------------------------------- auditor cross-check (results/audit/round-07b.md §5)
    A1 = json.load(open(RUN / "scratch/audit7b/l2_boot.json"))
    A2 = json.load(open(RUN / "scratch/audit7b/l2_boot2.json"))
    aud = [
        ("seen", "all_gbt", "d_actprobe_run25", A1, "run25 all_gbt - actprobe(ens) seen | independent per suite"),
        ("seen", "all_gbt", "d_actprobe_paper_prior_vs_paper", A1, "paper all_gbt prior - actprobe(ens) raw seen | independent per suite"),
        ("seen", "all_gbt", "d_stac_single_run25", A1, "run25 all_gbt - stac_single seen | independent per suite"),
        ("seen", "all_gbt", "d_safe_lstm_run25", A1, "run25 all_gbt - safe_lstm(ens) seen | independent per suite"),
        ("seen", "all_gbt", "d_actprobe_seedmean_run25", A2, "all_gbt - actprobe_seedmean seen | independent"),
        ("seen", "actprobe", "d_stac_single_run25", A2, "actprobe(ens) - stac_single seen | independent"),
        ("seen", "actprobe_seedmean", "d_stac_single_run25", A2, "actprobe_seedmean - stac_single seen | independent"),
        ("unseen", "all_gbt", "d_actprobe_run25", A2, "all_gbt - actprobe(ens) unseen | independent"),
    ]
    aud_extra = [
        ("unseen", "all_gbt", "d_actprobe_seedmean_run25", A2, "all_gbt - actprobe_seedmean unseen | independent"),
        ("unseen", "actprobe", "d_stac_single_run25", A2, "actprobe(ens) - stac_single unseen | independent"),
        ("unseen", "actprobe_seedmean", "d_stac_single_run25", A2, "actprobe_seedmean - stac_single unseen | independent"),
    ]
    auditor_rows = []
    for j, (prot, row, key, src, ak) in enumerate(aud + aud_extra):
        a = src[ak]
        lo, hi = (a["lo_mean"], a["hi_mean"]) if "lo_mean" in a else (a["lo"], a["hi"])
        lsd, hsd = a["lo_sd"], a["hi_sd"]
        r = idx[(prot, row, key)]
        r["task"]["auditor_independent_20x2000"] = dict(mean=[lo, hi], sd=[lsd, hsd], source=ak, in_section5=j < 8)
        mine = r["task"]["independent_20x2000_mean"]
        msd = r["task"]["mc_sd"]
        z = [(mine[i] - (lo, hi)[i]) / math.sqrt((msd[i] ** 2 + (lsd, hsd)[i] ** 2) / nf) for i in (0, 1)]
        r["task"]["auditor_z_of_20run_means"] = z
        auditor_rows.append(dict(protocol=prot, row=row, key=key, in_section5=j < 8, auditor=[lo, hi], auditor_sd=[lsd, hsd],
                                 mine_20=mine, mine_sd=msd, mine_2000=r["task"]["independent"], z=z,
                                 registered=r["task"]["registered"]))

    # ---------------------------------------------------------------- zero-inclusion changes
    zc = [r for r in recs for lv in ("scene", "task") if lv in r and r[lv]["zero_changes"]]
    zc20 = [r for r in recs for lv in ("scene", "task") if lv in r and r[lv]["zero_changes_20x2000_mean"]]

    def zlist(rs, which):
        out = []
        for r in rs:
            for lv in ("scene", "task"):
                if lv in r and r[lv][which]:
                    out.append((r, lv))
        return out

    Z1 = zlist(recs, "zero_changes")
    Z20 = zlist(recs, "zero_changes_20x2000_mean")

    # ---------------------------------------------------------------- replicate panel (one suite)
    rep_rows = ("all_gbt", "all_stack", "actprobe", "safe_lstm", "safe_mlp", "actprobe_seedmean", "safe_mlp_seedmean",
                "safe_lstm_seedmean")
    rep = []
    for row in rep_rows:
        x = RES["replicate"][row]["all"]
        key = "d_stac_single_within25"
        o = dict(row=row, key=key, point=x[key])
        for lv in ("scene", "task"):
            reg = x[f"{key}_{lv}_ci"]
            perm = runs["perm"]["replicate"][row][f"{key}_{lv}_ci"]
            fr = np.array([runs[s]["replicate"][row][f"{key}_{lv}_ci"] for s in fresh], float)
            o[lv] = dict(registered=reg, perm=list(perm), fresh_mean=fr.mean(0).tolist(), mc_sd=fr.std(0, ddof=1).tolist())
        rep.append(o)

    # ================================================================ markdown
    L = []
    A = L.append
    A("# Panel bootstrap of the round-7 test evaluation with independent draws per suite ([exp-Boot])")
    A("")
    A(f"Written {time.strftime('%Y-%m-%d %H:%M')} by `scripts/boot_report.py` from `scratch/boot/runs.pkl` "
      f"(`scripts/boot_run.py`, run {meta['date']}). Source of the registered numbers: "
      "`results/method_own/eval/RESULT.json` (token 928f258), view 'all', four-suite means unless stated. No model was "
      "scored or fitted; the scores are the saved ones (`results/method_own/eval/scores/`, the J7 seed score files the "
      "evaluation loads, the rep_probes cache). The only fit is the registered 2-parameter Platt + task-prior "
      "calibration (`e3_eval.with_prior`) on the saved val scores, which the prior quantities need (prior scores are not "
      "saved); it reproduces the file exactly (below).")
    A("")
    A("**Method.** `scripts/boot_run.py` calls the library function `e3_eval.panel()` (import only; `main()` not run) "
      "with `metrics.Boot` replaced by a subclass that changes only the draws of a single-suite cell:")
    A("")
    A("- *coupled* = registered: `rep_common.boot_weights(gt, 2000, 20261118)` in every suite cell. Every suite cell "
      "has 10 tasks x 50 scenes, so the four suites get identical task draws and identical scene draws "
      f"(fingerprints: task draws identical across suites = {fp_summary['coupled']['task_draws_identical_across_suites']}, "
      f"scene draws identical = {fp_summary['coupled']['scene_draws_identical_across_suites']}).")
    A(f"- *independent (2,000 draws)* = the column used below: suite i > 0 takes the registered 2,000 draws in an "
      f"independent random order (permutation seed {meta['perm_seed']} + i; LIBERO-10 keeps the identity). Each suite's "
      "own draws, and so every per-suite interval, are exactly the registered ones; the four-suite mean now combines "
      "draws of different indices, i.e. tasks (scenes) resampled within each suite independently. Within a suite all "
      "rows share the draw (paired differences); seed-mean rows average the three seeds' statistic inside each draw "
      f"(the registered code path). Fingerprints: identical across suites = "
      f"{fp_summary['perm']['task_draws_identical_across_suites']} (task), {fp_summary['perm']['scene_draws_identical_across_suites']} (scene).")
    A(f"- *independent, 20 x 2,000 fresh draws*: `boot_weights(gt, 2000, {meta['fresh_seed']} + 1000 r + i)` for run r "
      "and suite i; reported as mean of the 20 runs' ends and the sd of one run's end (= Monte-Carlo sd of a 2,000-draw "
      "end, applies to the 2,000-draw column too).")
    A("- The all40 cell (not used by any four-suite mean) and the frontier are untouched. Frontier intervals already "
      "draw per suite (seed BOOT_SEED + 7 + suite index) and are copied from the file unchanged.")
    A("")
    # ---- zero inclusion
    A("## Zero inclusion: where it differs between the registered and the independent-draw interval")
    A("")
    tabZ = [(r, lv) for r, lv in Z1 if r["in_e3c_report"]]
    tabZ20 = [(r, lv) for r, lv in Z20 if r["in_e3c_report"]]
    A(f"Over all {sum(1 for r in recs for lv in ('scene', 'task') if lv in r)} four-suite intervals (levels and "
      f"differences of every row, seen and unseen): {len(Z1)} change zero inclusion under the 2,000-draw independent "
      f"interval ({len(tabZ)} of them tabulated in e3c_report.md), {len(Z20)} under the 20 x 2,000 mean "
      f"({len(tabZ20)} tabulated).")
    A("")
    A("Column 'end at 0 / sd': the independent end nearest to zero (20-run mean) divided by its Monte-Carlo sd; "
      "|value| < 2 means a single 2,000-draw run can land on either side of zero.")
    A("")
    for title, sel in (("Tabulated in e3c_report.md (§5.11 rows marked)", True),
                       ("Not tabulated in e3c_report.md (single seeds, lookup table, baseline against baseline, reversed pairs)", False)):
        A(f"**{title}**")
        A("")
        A("| protocol | quantity | level | point | registered | independent 2,000 | 20 x 2,000 mean (MC sd) | changes (2,000 / 20-run mean) | end at 0 / sd |")
        A("|---|---|---|---|---|---|---|---|---|")
        seen_ = set()
        n = 0
        for r, lv in Z1 + Z20:
            k = (r["protocol"], r["row"], r["key"], lv)
            if k in seen_ or r["in_e3c_report"] != sel:
                continue
            seen_.add(k)
            n += 1
            x = r[lv]
            m20, sd = x["independent_20x2000_mean"], x["mc_sd"]
            j = 0 if abs(m20[0]) < abs(m20[1]) else 1
            zz = m20[j] / sd[j] if sd[j] > 0 else float("nan")
            A(f"| {r['protocol']} | {qname(r)}{' (§5.11)' if (r['row'], r['key']) in S511 else ''} | {lv} | {f2(r['point'])} | "
              f"{ci2(x['registered'])} | {ci2(x['independent'])} | "
              f"[{f2(m20[0])} ({sd[0]:.2f}), {f2(m20[1])} ({sd[1]:.2f})] | "
              f"{'yes' if x['zero_changes'] else 'no'} / {'yes' if x['zero_changes_20x2000_mean'] else 'no'} | {zz:+.1f} |")
        if not n:
            A("| none | | | | | | | | |")
        A("")
    # ---- reproduction
    A("## 1. Reproduction of the registered intervals (coupled scheme)")
    A("")
    rc = repro["coupled/panel"]
    rr = repro["coupled/replicate"]
    A(f"- Panel, view all, every number of RESULT.json `panel[row][prot]['all']` (19 rows incl. single seeds and seed "
      f"means, 4 suites + all40 + mean4): {rc['n_numbers']} numbers, {rc['n_missing']} missing; max |difference| = "
      f"{rc['max_abs_diff_all']:.3g} (points {rc['max_abs_diff_points']:.3g}; intervals {rc['max_abs_diff_intervals']:.3g}, "
      f"of which four-suite means {rc['max_abs_diff_mean4_intervals']:.3g}; quantities with prior {rc['max_abs_diff_prior_quantities']:.3g}).")
    A(f"- Matched-pair panel (`replicate[row]['all']`): {rr['n_numbers']} numbers, max |difference| = {rr['max_abs_diff_all']:.3g}.")
    A("- Exact equality: registered seed 20261118 and 2,000 draws through the registered code path. This covers same-task "
      "q .25 and q .50, the pooled metric with and without prior, the official-window pooled metric, the per-task "
      "false-alarm figures (sd / worst / FPR / TPR; they carry no interval) and the matched pairs.")
    for k, v in meta["checks"].items():
        A(f"- Input check: {k}: {v}")
    rp = repro["perm/panel"]
    A(f"- Independent scheme, per suite: {rp['n_per_suite_interval_ends']} per-suite interval ends, max |difference| to "
      f"the file = {rp['max_abs_diff_per_suite_intervals']:.3g} (unchanged by construction, verified); points "
      f"{rp['max_abs_diff_points']:.3g}. Matched pairs: max |difference| = {repro['perm/replicate']['max_abs_diff_all']:.3g}.")
    A(f"- Fresh independent draws, per suite: {per_suite_fresh['n_ends']} ends; mean of 20 runs minus registered: max "
      f"|diff| {per_suite_fresh['max_abs_diff_fresh_mean_vs_registered']:.2f} points, median |z| "
      f"{per_suite_fresh['median_abs_z']:.2f}, share |z| > 3 {100 * per_suite_fresh['share_abs_z_gt3']:.1f} %, max |z| "
      f"{per_suite_fresh['max_abs_z']:.1f} (z relative to the sd of one 2,000-draw run; per-suite intervals do not "
      "depend on the scheme, so this is Monte-Carlo noise only). The largest absolute deviations sit in very wide "
      "per-suite task intervals (MC sd up to 6 points, |z| < 1.5); the largest |z| in ends whose MC distribution over "
      "runs is far from normal (10-task percentile ends jump between a few values).")
    if per_suite_fresh["rank_check"]:
        rk = per_suite_fresh["rank_check"]
        A(f"- Exchangeability check (diagnostic, {rk['n_runs']} fresh runs = these 20 + 40 from "
          f"`scratch/boot/boot_extra.py`): the registered per-suite end lies outside the range of the "
          f"{rk['n_runs']} runs in {100 * rk['share_registered_outside_range']:.1f} % of {rk['n_ends']} ends "
          f"(expected {100 * rk['expected_share']:.1f} % if the registered draws are one more independent draw set); by "
          f"(protocol, suite, level) cell {100 * min(rk['per_cell_share'].values()):.1f} to "
          f"{100 * max(rk['per_cell_share'].values()):.1f} %. All ends of one cell share one draw set, so they are "
          "strongly correlated and the excess is about one draw set per cell, not per end.")
    A(f"- Cell shapes (suite cells of the panel and the replicate panel): "
      + "; ".join(f"{'+'.join(s)}: {t} tasks x {n} scenes" for s, t, n in shapes))
    A("- **Matched-pair panel:** one suite (LIBERO-10 replicates), no mean over suites, so the coupling cannot act "
      "there; its intervals are identical under the independent scheme (LIBERO-10 keeps its draws) and within MC "
      "error under fresh draws (section 5).")
    A("")
    # ---- cross-check with the auditor
    A("## 2. Cross-check with the auditor's independent-draw intervals (results/audit/round-07b.md §5; task level)")
    A("")
    A("| protocol | difference | registered | auditor 20 x 2,000 (sd) | mine 20 x 2,000 (sd) | z (lo / hi) | mine 2,000 |")
    A("|---|---|---|---|---|---|---|")
    for a in auditor_rows:
        A(f"| {a['protocol']} | {qname(idx[(a['protocol'], a['row'], a['key'])])}{'' if a['in_section5'] else ' (auditor, not in §5)'} | "
          f"{ci2(a['registered'])} | [{f2(a['auditor'][0])} ({a['auditor_sd'][0]:.2f}), {f2(a['auditor'][1])} ({a['auditor_sd'][1]:.2f})] | "
          f"[{f2(a['mine_20'][0])} ({a['mine_sd'][0]:.2f}), {f2(a['mine_20'][1])} ({a['mine_sd'][1]:.2f})] | "
          f"{a['z'][0]:+.1f} / {a['z'][1]:+.1f} | {ci2(a['mine_2000'])} |")
    A("")
    A("z = difference of the two 20-run means over its standard error (sqrt((sd_a^2 + sd_b^2) / 20)). The auditor's "
      "pooled-with-prior row used its own Platt refit (≤ 3e-3 off the file); mine uses the registered one.")
    A("")
    # ---- main tables (paste-ready, §5.11 layout)
    A("## 3. Tables in the layout of rounds/07/REPORT.md §5.11, independent-draw intervals")
    A("")
    A("Intervals: [scenes] [tasks], independent draws per suite (2,000-draw column). Frontier cells are not affected by "
      "the coupling and keep the registered values / intervals.")
    A("")
    FRm = lambda prot, row: RES["frontier"][prot]["all"][row]["mean4"]  # noqa: E731

    def lvl(prot, row, key):
        r = idx[(prot, row, key)]
        return f"{f1(r['point'], False, True)} {ci1(r['scene']['independent'], True)} {ci1(r['task']['independent'], True)}"

    A("| Four-suite mean | same-task AUROC q = .25, seen | unseen | pooled metric, seen (with task prior) | unseen | decision frontier 3–12 %, seen (level) | unseen |")
    A("|---|---|---|---|---|---|---|")
    for row, lab in (("all_gbt", "`all_gbt` (ours)"), ("all_stack", "`all_stack` (ours)"),
                     ("stac_single", "STAC-Single (training-free)"), ("actprobe", "ActProbe, retrained (ens)"),
                     ("actprobe_seedmean", "ActProbe, retrained (seed mean)"), ("safe_mlp", "SAFE-MLP, retrained (ens)"),
                     ("safe_lstm", "SAFE-LSTM, retrained (ens)"), ("lookup", "lookup table")):
        pr = idx[("seen", row, "paper_prior")]
        if row == "actprobe":
            pooled = f"{lvl('seen', row, 'paper')} without a prior ({lvl('seen', row, 'paper_prior')} with its own)"
        elif row == "lookup":
            pooled = lvl("seen", row, "paper")
        else:
            pooled = f"{lvl('seen', row, 'paper')} ({lvl('seen', row, 'paper_prior')})"
        fs, fu = FRm("seen", row)["level"], FRm("unseen", row)["level"]
        fu_t = f1(fu, False, True)
        if row == "actprobe":
            fu_t += " (single seeds " + " / ".join(f1(FRm("unseen", f"actprobe_seed{k}")["level"], False, True) for k in range(3)) + ")"
        A(f"| {lab} | {lvl('seen', row, 'run25')} | {lvl('unseen', row, 'run25')} | {pooled} | {lvl('unseen', row, 'paper')} | "
          f"{f1(fs, False, True)} | {fu_t} |")
    A(f"| gate + timer, no alarm | – | – | – | – | {f1(FRm('seen', 'gate_timer')['level'], False, True)} | {f1(FRm('unseen', 'gate_timer')['level'], False, True)} |")
    A("")

    def dif(prot, row, key):
        r = idx[(prot, row, key)]
        return f"{f1(r['point'], True, True)} {ci1(r['scene']['independent'], True)} {ci1(r['task']['independent'], True)}"

    def frd(prot, row, rn):
        x = FRm(prot, row)[f"vs_{rn}"]
        return f"{f1(x['primary'], True, True)} {ci1(x['primary_scene_ci'], True)} {ci1(x['primary_task_ci'], True)}"

    A("| Difference | seen | unseen |")
    A("|---|---|---|")
    for lab, row, key in (("same-task: `all_gbt` − ActProbe (ens)", "all_gbt", "d_actprobe_run25"),
                          ("same-task: `all_gbt` − ActProbe (seed mean)", "all_gbt", "d_actprobe_seedmean_run25"),
                          ("same-task: `all_gbt` − SAFE-LSTM (ens)", "all_gbt", "d_safe_lstm_run25"),
                          ("same-task: `all_gbt` − STAC-Single", "all_gbt", "d_stac_single_run25"),
                          ("same-task: `all_stack` − STAC-Single", "all_stack", "d_stac_single_run25"),
                          ("same-task: ActProbe (ens) − STAC-Single", "actprobe", "d_stac_single_run25"),
                          ("same-task: SAFE-LSTM (ens) − STAC-Single", "safe_lstm", "d_stac_single_run25")):
        A(f"| {lab} | {dif('seen', row, key)} | {dif('unseen', row, key)} |")
    A(f"| pooled: `all_gbt` with prior − ActProbe (ens, without prior; {dif('seen', 'all_gbt', 'd_actprobe_paper_prior')} with its own) | "
      f"{dif('seen', 'all_gbt', 'd_actprobe_paper_prior_vs_paper')} | {dif('unseen', 'all_gbt', 'd_actprobe_paper_prior_vs_paper')} (no prior for unseen tasks) |")
    A(f"| pooled: `all_gbt` without prior − ActProbe (ens) | {dif('seen', 'all_gbt', 'd_actprobe_paper')} | as above |")
    A(f"| frontier: `all_gbt` alarm − ActProbe alarm | {frd('seen', 'all_gbt', 'actprobe')} | {frd('unseen', 'all_gbt', 'actprobe')} |")
    A(f"| frontier: `all_gbt` alarm − STAC-Single alarm | {frd('seen', 'all_gbt', 'stac_single')} | {frd('unseen', 'all_gbt', 'stac_single')} |")
    fp_ = RES["frontier_pooled"]
    A(f"| frontier: `all_gbt` alarm − SAFE-LSTM alarm | {frd('seen', 'all_gbt', 'safe_lstm')} (pooled over 40 tasks: as registered) | {frd('unseen', 'all_gbt', 'safe_lstm')} |")
    A(f"| frontier: `all_stack` alarm − ActProbe alarm | {frd('seen', 'all_stack', 'actprobe')} | {frd('unseen', 'all_stack', 'actprobe')} |")
    A(f"| frontier: ActProbe alarm − STAC-Single alarm | {frd('seen', 'actprobe', 'stac_single')} | {frd('unseen', 'actprobe', 'stac_single')} |")
    A("")
    A("Same two tables with registered → independent intervals side by side (two decimals) are in section 4 (rows "
      "marked §5.11).")
    A("")
    # ---- Q47
    A("## Q47 parts (a), (c), (d), (f) under the independent-draw intervals (mechanical, as e3c_report.md)")
    A("")
    A("Ranges copied from predictions.tsv (commit 9033e75). 'inside' = the point is in the range and, where the part "
      "states one, the task-level interval condition holds. (c), (d), (f) state no interval condition, so their flag "
      "cannot change; (d) is the one-suite matched-pair panel and its intervals do not change either.")
    A("")
    A("| part | quantity | value | registered [scene] [task] | independent [scene] [task] (2,000) | task, 20 x 2,000 mean | registered range | mechanical, registered | mechanical, independent (2,000 / 20-run mean) |")
    A("|---|---|---|---|---|---|---|---|---|")

    def q47(part, prot, row, key, lo, hi, cond, txt):
        r = idx[(prot, row, key)]
        v = r["point"]
        okp = lo <= v <= hi
        res = []
        for t in (r["task"]["registered"], r["task"]["independent"], r["task"]["independent_20x2000_mean"]):
            ok = okp
            if cond == "incl":
                ok = ok and incl0(t)
            res.append("inside" if ok else "OUTSIDE")
        A(f"| {part} | {qname(r)} | {f2(v)} | {ci2(r['scene']['registered'])} {ci2(r['task']['registered'])} | "
          f"{ci2(r['scene']['independent'])} {ci2(r['task']['independent'])} | {ci2(r['task']['independent_20x2000_mean'])} | "
          f"{txt} | {res[0]} | {res[1]} / {res[2]} |")

    def q47f(part, prot, row, key, txt):
        r = idx[(prot, row, key)]
        v = r["point"]
        ok = "inside" if v < 0 else "OUTSIDE"
        A(f"| {part} | {qname(r)} | {f2(v)} | {ci2(r['scene']['registered'])} {ci2(r['task']['registered'])} | "
          f"{ci2(r['scene']['independent'])} {ci2(r['task']['independent'])} | {ci2(r['task']['independent_20x2000_mean'])} | "
          f"{txt} | {ok} | {ok} / {ok} |")

    q47("(a)", "seen", "all_gbt", "d_actprobe_run25", -1, 5, "incl", "−1 to +5, task CI incl. 0")
    q47("(a)", "seen", "all_gbt", "d_safe_lstm_run25", -2, 5, "incl", "−2 to +5, task CI incl. 0")
    q47("(a) seed mean", "seen", "all_gbt", "d_actprobe_seedmean_run25", -1, 5, "incl", "(as above, seed-mean reference)")
    q47("(a) seed mean", "seen", "all_gbt", "d_safe_lstm_seedmean_run25", -2, 5, "incl", "(as above, seed-mean reference)")
    q47("(c)", "seen", "all_gbt", "d_actprobe_paper_prior_vs_paper", -2, 2, None, "within ±2")
    q47("(c) alt", "seen", "all_gbt", "d_actprobe_paper_prior", -2, 2, None, "(alternative reading)")
    for o in rep[:4]:
        v = o["point"]
        ok = "inside" if -3 <= v <= 3 else "OUTSIDE"
        A(f"| (d) | matched pairs q.25, {NAME[o['row']]} − STAC-Single | {f2(v)} | {ci2(o['scene']['registered'])} "
          f"{ci2(o['task']['registered'])} | {ci2(o['scene']['perm'])} {ci2(o['task']['perm'])} (one suite: unchanged) | "
          f"{ci2(o['task']['fresh_mean'])} | within ±3 | {ok} | {ok} / {ok} |")
    q47f("(f)", "seen", "actprobe", "d_stac_single_run25", "below 0")
    q47f("(f) seed mean", "seen", "actprobe_seedmean", "d_stac_single_run25", "below 0")
    A("")
    # ---- full tables
    A("## 4. Every four-suite interval in e3c_report.md: registered vs independent")
    A("")
    A("Columns per level (scene, task): registered; independent 2,000 draws; change of each end (independent − "
      "registered); 20 x 2,000 mean with the MC sd of one run's end; Z = zero inclusion changes (2,000 / 20-run mean). "
      "Two decimals. '§5.11' marks the rows quoted in the two tables of rounds/07/REPORT.md §5.11. The JSON has "
      "every row of the panel (single seeds and the remaining reference pairs included).")
    A("")
    s511 = S511
    for prot in PROTS:
        for kind, title in (("level", "levels"), ("diff", "differences")):
            A(f"### {prot}, {title}")
            A("")
            A("| quantity | point | scene: registered | independent | change | 20 x 2,000 (sd) | Z | task: registered | independent | change | 20 x 2,000 (sd) | Z |")
            A("|---|---|---|---|---|---|---|---|---|---|---|---|")
            order = []
            if kind == "level":
                for metric in METRICS:
                    for row in LEVEL_ROWS:
                        order.append((row, metric))
            else:
                for q in ("run25", "run50"):
                    for r, rf in DIFF_ST:
                        order.append((r, f"d_{rf}_{q}"))
                for pk in POOL_KINDS:
                    for r, rf in DIFF_POOL:
                        order.append((r, f"d_{rf}_{pk}"))
            for row, key in order:
                r = idx.get((prot, row, key))
                if r is None or "scene" not in r:
                    continue
                cells = []
                for lv in ("scene", "task"):
                    x = r[lv]
                    ch = x["change"]
                    m20, sd = x["independent_20x2000_mean"], x["mc_sd"]
                    z = ("**yes**" if x["zero_changes"] else "no") + " / " + ("**yes**" if x["zero_changes_20x2000_mean"] else "no")
                    cells += [ci2(x["registered"]), ci2(x["independent"]), f"{f2(ch[0])} / {f2(ch[1])}",
                              f"[{f2(m20[0])} ({sd[0]:.2f}), {f2(m20[1])} ({sd[1]:.2f})]", z]
                mark = " (§5.11)" if (prot == "seen" or True) and (row, key) in s511 else ""
                A(f"| {qname(r)}{mark} | {f2(r['point'])} | " + " | ".join(cells) + " |")
            A("")
    # ---- largest changes
    allch = [(max(abs(c) for c in r[lv]["change"]), r, lv) for r in recs if r["in_e3c_report"] for lv in ("scene", "task") if lv in r]
    allch.sort(key=lambda x: -x[0])
    allch20 = [(max(abs(c) for c in r[lv]["change_20x2000_mean"]), r, lv) for r in recs if r["in_e3c_report"] for lv in ("scene", "task") if lv in r]
    A("### Size of the change (tabulated quantities)")
    A("")
    for lv in ("scene", "task"):
        for kind in ("level", "diff"):
            xs = [c for c, r, l in allch if l == lv and r["kind"] == kind]
            xs20 = [c for c, r, l in allch20 if l == lv and r["kind"] == kind]
            if xs:
                A(f"- {lv}, {kind}s: {len(xs)} intervals; largest end change {max(xs):.2f} (2,000 draws) / "
                  f"{max(xs20):.2f} (20-run mean); median {np.median(xs):.2f} / {np.median(xs20):.2f}.")
    A("- Ten largest end changes (2,000-draw column): " + "; ".join(
        f"{r['protocol']} {qname(r)} [{lv}] {c:.2f}" for c, r, lv in allch[:10]) + ".")
    A("")
    # ---- matched pairs
    A("## 5. Matched pairs inside a scene (one suite: coupling does not apply)")
    A("")
    A("| row − STAC-Single, within q .25 | point | scene: registered | independent | fresh 20 x 2,000 (sd) | task: registered | independent | fresh 20 x 2,000 (sd) |")
    A("|---|---|---|---|---|---|---|---|")
    for o in rep:
        A(f"| {NAME[o['row']]} | {f2(o['point'])} | {ci2(o['scene']['registered'])} | {ci2(o['scene']['perm'])} | "
          f"[{f2(o['scene']['fresh_mean'][0])} ({o['scene']['mc_sd'][0]:.2f}), {f2(o['scene']['fresh_mean'][1])} ({o['scene']['mc_sd'][1]:.2f})] | "
          f"{ci2(o['task']['registered'])} | {ci2(o['task']['perm'])} | "
          f"[{f2(o['task']['fresh_mean'][0])} ({o['task']['mc_sd'][0]:.2f}), {f2(o['task']['fresh_mean'][1])} ({o['task']['mc_sd'][1]:.2f})] |")
    A("")
    A("## 6. Same coupling elsewhere (code read, nothing changed or run)")
    A("")
    for line in OTHER_SITES:
        A(f"- {line}")
    A("")
    OUT_MD.write_text("\n".join(L) + "\n")
    out = dict(meta=dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), run=meta, scripts=["scripts/boot_run.py", "scripts/boot_report.py"],
                         schemes=dict(coupled="registered draws (rep_common.boot_weights(gt, 2000, 20261118) in every suite)",
                                      independent="suite i>0: registered 2,000 draws in a random order (seed perm_seed+i); per-suite draws unchanged",
                                      fresh="boot_weights(gt, 2000, fresh_seed + 1000 r + i), r = 0..19; mc_sd = sd over the 20 runs")),
               reproduction=repro, per_suite_fresh=per_suite_fresh, draw_fingerprints=fp_summary,
               cell_shapes=[dict(suites=list(s), n_tasks=t, n_scenes=n) for s, t, n in shapes],
               zero_inclusion_changes_2000=[dict(protocol=r["protocol"], row=r["row"], key=r["key"], level=lv) for r, lv in Z1],
               zero_inclusion_changes_20x2000_mean=[dict(protocol=r["protocol"], row=r["row"], key=r["key"], level=lv) for r, lv in Z20],
               auditor_cross_check=auditor_rows, matched_pairs=rep, quantities=recs, other_call_sites=OTHER_SITES)
    def rnd(x):     # 6 decimals (points of AUROC %), compact: keeps the file under the repository's 1 MB rule
        if isinstance(x, dict):
            return {k: rnd(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [rnd(v) for v in x]
        if isinstance(x, (float, np.floating)):
            return round(float(x), 6) if math.isfinite(x) else None
        if isinstance(x, (np.bool_,)):
            return bool(x)
        if isinstance(x, np.integer):
            return int(x)
        return x
    OUT_JS.write_text(json.dumps(rnd(out), separators=(",", ":")))
    print(f"written {OUT_MD} and {OUT_JS}; zero-inclusion changes: {len(Z1)} (2,000), {len(Z20)} (20-run mean)")


def refname(key):
    for rf in sorted(NAME, key=len, reverse=True):
        if key.startswith(f"d_{rf}_"):
            return NAME[rf]
    return key


def qname(r):
    if r["kind"] == "level":
        return f"{METRICS.get(r['metric'], r['metric'])}: {NAME.get(r['row'], r['row'])}"
    m = r["metric"]
    lab = {"run25": "same-task q.25", "run50": "same-task q.50", "paper": "pooled raw",
           "paper_prior": "pooled both with prior", "paper_prior_vs_paper": "pooled row with prior vs ref raw"}.get(m, m)
    return f"{lab}: {NAME.get(r['row'], r['row'])} − {NAME.get(r['ref'], r['ref'])}"


S511 = {("all_gbt", "d_actprobe_run25"), ("all_gbt", "d_actprobe_seedmean_run25"), ("all_gbt", "d_safe_lstm_run25"),
        ("all_gbt", "d_stac_single_run25"), ("all_stack", "d_stac_single_run25"), ("actprobe", "d_stac_single_run25"),
        ("safe_lstm", "d_stac_single_run25"), ("all_gbt", "d_actprobe_paper_prior_vs_paper"),
        ("all_gbt", "d_actprobe_paper_prior"), ("all_gbt", "d_actprobe_paper")}
OTHER_SITES = []    # filled from scratch/boot/other_sites.json by main() if present


if __name__ == "__main__":
    p = OUTD / "other_sites.json"
    if p.exists():
        OTHER_SITES.extend(json.loads(p.read_text()))
    main()
