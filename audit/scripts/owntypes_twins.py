"""F-types (B): twin analysis. Twins = the two episodes of the same (bench, task, initial state) with noise seeds 0 and 1.

  python scripts/owntypes_twins.py     (analysis env; reads labels_v3.jsonl, types_v2/features.npz, campaign records)
  -> results/own/failure_types_twins.md + failure_types_twins_*.csv

B1 both-fail pairs: type confusion (seed 0 x seed 1), observed agreement p_o, expected agreement p_e if the two types
   were drawn independently from the task's own failure-type distribution (all failures of the task, both seeds;
   per pair sum_k p_task(k)^2, averaged over pairs), kappa = (p_o - p_e) / (1 - p_e) pooled within task, bootstrap
   over pairs (p_e per pair held fixed). Same for type/sub-type. |t_event difference| for same-type pairs and whether
   the same object / fixture / focus predicate is involved.
B2 "systematic" failures (members of both-fail pairs) vs "chance" failures (failing member of a discordant pair):
   type distribution per suite / overall; chi-square on one failure per both-fail pair (seed 0) vs the chance
   failures, and a permutation p-value with labels permuted WITHIN task (controls for task mix).
B3 discordant pairs: share of pairs in which the failing twin has the higher score-so-far at K (ties within 1e-6 =
   0.5), successful twin still running at K (n_calls >= K); by type of the failing twin; bootstrap over pairs.
B4 discordant pairs, around the failing twin's event call c_e: difference failing - successful twin of tce (per call)
   and of stac_single (cumulative tce) at calls c_e + d, d = -5..+5, successful twin still running at that call.
"""
from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from apdata import common as C  # noqa: E402
import owntypes_analysis as A  # noqa: E402

OUT = C.OUT
NBOOT = 2000
RNG = np.random.default_rng(0)
DETS = ["stac_single", "stac_energy", "samp_var", "tce"]
KS = [5, 10, 20, "25%"]


def fmt_table(rows, header):
    return A.fmt_table(rows, header)


def ci(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return (float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))) if len(v) else (np.nan, np.nan)


def main():
    t0 = time.time()
    eps, _ = A.load()
    fails_all = [e for e in eps if not e["success"]]
    cnt = Counter(e["type"] for e in fails_all)
    keep = {t for t, n in cnt.items() if n >= A.MIN_TYPE and t != "other"}
    for e in eps:
        e["mtype"] = "success" if e["success"] else (e["type"] if e["type"] in keep else "other")
        e["c_event"] = None if e.get("t_event") is None else int(e["t_event"]) // C.REPLAN
        e["sf"] = {d: A.so_far(e["f"], d) for d in DETS}
    types = sorted(keep, key=lambda t: -cnt[t]) + ["other"]
    by = defaultdict(dict)
    for e in eps:
        by[(e["bench"], e["task"], e["init"])][e["seed"]] = e
    pairs = [(v[0], v[1]) for v in by.values() if 0 in v and 1 in v]
    bf = [(a, b) for a, b in pairs if not a["success"] and not b["success"]]
    bs = [(a, b) for a, b in pairs if a["success"] and b["success"]]
    disc = [((a, b) if not a["success"] else (b, a)) for a, b in pairs if a["success"] != b["success"]]  # (fail, succ)
    md = [f"# Twins: same task and initial state, noise seeds 0 and 1 (F-types B)\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M')} by scripts/owntypes_twins.py from labels_v3 ({len(eps)} episodes). "
          f"Twin pairs: {len(pairs)} (both succeed {len(bs)}, discordant {len(disc)}, both fail {len(bf)}); episodes "
          f"without a twin: {len(eps) - 2 * len(pairs)}. Types with < {A.MIN_TYPE} failures overall are merged into "
          f"`other` for the merged-type statistics.\n"]
    csv = {}
    suites = [b for b in C.BENCH_ORDER if any(e["bench"] == b for e in eps)]
    md.append(fmt_table([[b, sum(a["bench"] == b for a, _ in pairs), sum(a["bench"] == b for a, _ in bs),
                          sum(f["bench"] == b for f, _ in disc), sum(a["bench"] == b for a, _ in bf)] for b in suites],
                        ["suite", "pairs", "both succeed", "discordant", "both fail"]))

    # ------------------------------------------------------------------ B1
    md.append("\n## B1: do both-fail twins fail in the same way?\n")
    task_dist = {}
    for kind, key in (("raw v3 type", lambda e: e["type"]), ("merged type", lambda e: e["mtype"]),
                      ("v3 type / sub-type", lambda e: f"{e['type']}/{e['detail'].get('sub') or '-'}")):
        td = defaultdict(Counter)
        for e in fails_all:
            td[e["task"]][key(e)] += 1
        pe = np.array([sum((n / sum(td[a["task"]].values())) ** 2 for n in td[a["task"]].values()) for a, _ in bf])
        agree = np.array([key(a) == key(b) for a, b in bf], float)
        po, pe_m = float(agree.mean()), float(pe.mean())
        kap = (po - pe_m) / (1 - pe_m) if pe_m < 1 else np.nan
        bo = []
        for _ in range(NBOOT):
            i = RNG.integers(0, len(bf), len(bf))
            a_, p_ = agree[i].mean(), pe[i].mean()
            bo.append((a_, (a_ - p_) / (1 - p_) if p_ < 1 else np.nan))
        bo = np.array(bo)
        lo_po, hi_po = ci(bo[:, 0])
        lo_k, hi_k = ci(bo[:, 1])
        md.append(f"\n**{kind}** ({len(bf)} both-fail pairs in {len({a['task'] for a, _ in bf})} tasks): observed agreement "
                  f"{po:.3f} [{lo_po:.3f}, {hi_po:.3f}], expected under independence within task {pe_m:.3f}, "
                  f"kappa {kap:.3f} [{lo_k:.3f}, {hi_k:.3f}] (95 % bootstrap over pairs, {NBOOT} resamples; p_e per pair "
                  f"from the task's failure-type distribution incl. the pair itself).\n")
        task_dist[kind] = (po, pe_m, kap, lo_k, hi_k)
        if kind != "v3 type / sub-type":
            labs = sorted({key(a) for a, _ in bf} | {key(b) for _, b in bf})
            cm = Counter((key(a), key(b)) for a, b in bf)
            rows = [[r] + [cm.get((r, c), "") for c in labs] + [sum(cm.get((r, c), 0) for c in labs)] for r in labs]
            rows.append(["total"] + [sum(cm.get((r, c), 0) for r in labs) for c in labs] + [len(bf)])
            md.append(fmt_table(rows, ["seed 0 \\ seed 1"] + labs + ["total"]))
            csv[f"b1_confusion_{kind.split()[0]}"] = [["seed0\\seed1"] + labs] + [r[:-1] for r in rows[:-1]]
        # per suite
        if kind == "merged type":
            rows = []
            for b in suites:
                P = [(a, c) for a, c in bf if a["bench"] == b]
                if not P:
                    continue
                ag = np.mean([key(a) == key(c) for a, c in P])
                pe_b = np.mean([pe[k] for k, (a, c) in enumerate(bf) if a["bench"] == b])
                rows.append([b, len(P), f"{ag:.3f}", f"{pe_b:.3f}", f"{(ag - pe_b) / (1 - pe_b):.3f}" if pe_b < 1 else "-"])
            md.append("\nPer suite (merged types):\n\n" + fmt_table(rows, ["suite", "both-fail pairs", "observed", "expected", "kappa"]))
    # timing and objects for same-type pairs
    same = [(a, b) for a, b in bf if a["type"] == b["type"]]
    dt = [abs(a["c_event"] - b["c_event"]) for a, b in same if a["c_event"] is not None and b["c_event"] is not None]
    rows = []
    for t in sorted({a["type"] for a, _ in same}):
        P = [(a, b) for a, b in same if a["type"] == t]
        d_ = [abs(a["c_event"] - b["c_event"]) for a, b in P if a["c_event"] is not None and b["c_event"] is not None]
        objp = [(a, b) for a, b in P if a["detail"].get("obj") or b["detail"].get("obj")]
        rows.append([t, len(P), len(d_), A.q3(d_) if d_ else "-",
                     f"{sum(x <= 2 for x in d_)}/{len(d_)}" if d_ else "-",
                     f"{sum(a.get('focus_pred') == b.get('focus_pred') for a, b in P)}/{len(P)}",
                     f"{sum(a['detail'].get('obj') == b['detail'].get('obj') for a, b in objp)}/{len(objp)}" if objp else "-"])
    md.append(f"\n**Same-type both-fail pairs** ({len(same)} pairs; {len(dt)} with t_event in both): |t_event(seed 0) - "
              f"t_event(seed 1)| in calls, median [q25, q75] = {A.q3(dt) if dt else '-'}; within 2 calls: "
              f"{sum(x <= 2 for x in dt)}/{len(dt)}.\n\n")
    md.append(fmt_table(rows, ["type", "pairs", "with both t_event", "|dt| calls median [q25, q75]", "|dt| <= 2 calls",
                               "same focus predicate (same goal object)", "same wrong object / fixture (where named)"]))
    # ------------------------------------------------------------------ B2
    md.append("\n## B2: systematic (both twins fail) vs chance (discordant) failures\n")
    sysf = [x for a, b in bf for x in (a, b)]
    chf = [f for f, _ in disc]
    rows = []
    for b in suites + ["ALL"]:
        S1 = [e for e in sysf if b == "ALL" or e["bench"] == b]
        S2 = [e for e in chf if b == "ALL" or e["bench"] == b]
        c1, c2 = Counter(e["mtype"] for e in S1), Counter(e["mtype"] for e in S2)
        rows.append([b, len(S1), len(S2)] + [f"{100 * c1.get(t, 0) / max(1, len(S1)):.0f} / {100 * c2.get(t, 0) / max(1, len(S2)):.0f}"
                                            for t in types])
    md.append(f"Cell = % of systematic failures / % of chance failures with that (merged) type. Systematic = both "
              f"members of the {len(bf)} both-fail pairs; chance = the failing member of the {len(disc)} discordant pairs.\n\n")
    md.append(fmt_table(rows, ["suite", "n systematic", "n chance"] + types))
    csv["b2_types"] = [["suite", "n_systematic", "n_chance"] + types] + rows
    # tests: one failure per both-fail pair (seed 0) vs chance
    from scipy.stats import chi2_contingency

    U = [(a, 1) for a, _ in bf] + [(f, 0) for f in chf]
    tab = np.array([[sum(1 for e, g in U if g == gg and e["mtype"] == t) for t in types] for gg in (1, 0)])
    tab = tab[:, tab.sum(0) > 0]
    chi2, p_chi, dof, _ = chi2_contingency(tab)

    def stat(lbl):
        tb = np.array([[sum(1 for (e, _), g in zip(U, lbl) if g == gg and e["mtype"] == t) for t in types] for gg in (1, 0)])
        tb = tb[:, tb.sum(0) > 0]
        ex = tb.sum(1, keepdims=True) * tb.sum(0, keepdims=True) / tb.sum()
        return float(((tb - ex) ** 2 / np.where(ex > 0, ex, 1)).sum())

    lbl0 = [g for _, g in U]
    s0 = stat(lbl0)
    idx_task = defaultdict(list)
    for i, (e, _) in enumerate(U):
        idx_task[e["task"]].append(i)
    nperm, ge = 2000, 0
    for _ in range(nperm):
        lbl = list(lbl0)
        for ii in idx_task.values():
            vals = [lbl0[i] for i in ii]
            RNG.shuffle(vals)
            for i, v in zip(ii, vals):
                lbl[i] = v
        ge += stat(lbl) >= s0 - 1e-12
    p_perm = (ge + 1) / (nperm + 1)
    md.append(f"\nTest (one failure per both-fail pair = seed 0 member, {len(bf)}, vs {len(chf)} chance failures; merged "
              f"types): chi-square = {chi2:.2f}, dof {dof}, p = {p_chi:.3g}; permutation p (labels permuted within task, "
              f"{nperm} permutations, same statistic) = {p_perm:.3g}.\n")
    rows = []
    for nm, G in (("systematic", sysf), ("chance", chf)):
        for t in types + ["ALL"]:
            v = [e["t_event"] / e["max_steps"] for e in G if (t == "ALL" or e["mtype"] == t) and e.get("t_event") is not None]
            n = sum(1 for e in G if t == "ALL" or e["mtype"] == t)
            rows.append([nm, t, n, len(v), A.q3(v) if v else "-"])
    md.append("\nt_event / step limit (median [q25, q75]) by group:\n\n" +
              fmt_table(rows, ["group", "type", "failures", "with t_event", "t_event / limit"]))
    # ------------------------------------------------------------------ B3
    md.append("\n## B3: within-twin AUROC for discordant pairs (failing twin scores higher)\n")
    b3 = []
    for d in DETS:
        for t in types + ["ALL"]:
            P = [(f, s) for f, s in disc if t == "ALL" or f["mtype"] == t]
            for K in KS:
                v = []
                for f, s in P:
                    k = int(math.floor(0.25 * f["max_steps"] / C.REPLAN)) if K == "25%" else K
                    if s["n_calls"] < k or f["n_calls"] < k:
                        continue
                    x, y = f["sf"][d][k - 1], s["sf"][d][k - 1]
                    v.append(1.0 if x > y + A.TOL else (0.5 if abs(x - y) <= A.TOL else 0.0))
                v = np.array(v)
                if len(v):
                    bo = [v[RNG.integers(0, len(v), len(v))].mean() for _ in range(NBOOT)]
                    lo, hi = ci(bo)
                    b3.append([d, t, K, len(P), len(v), float(v.mean()), lo, hi])
                else:
                    b3.append([d, t, K, len(P), 0, np.nan, np.nan, np.nan])
    csv["b3_twin_auroc"] = [["detector", "fail_type", "K", "n_disc_pairs", "n_pairs_at_risk", "share_fail_higher",
                             "ci_lo", "ci_hi"]] + b3
    lk = {(r[0], r[1], r[2]): r for r in b3}
    rows = []
    for d in DETS:
        for t in types + ["ALL"]:
            rows.append([d, t, lk[(d, t, 5)][3]] + [("-" if not lk[(d, t, K)][4] else
                                                     f"{lk[(d, t, K)][5]:.2f} [{lk[(d, t, K)][6]:.2f}, {lk[(d, t, K)][7]:.2f}] n{lk[(d, t, K)][4]}")
                                                    for K in KS])
    md.append("Cell = share of discordant pairs with the failing twin's score-so-far higher at K calls (ties 0.5) "
              "[95 % bootstrap over pairs] n = pairs whose successful twin is still running at K. 25% = floor(0.25 x "
              "limit / 10) calls.\n\n")
    md.append(fmt_table(rows, ["detector", "failing twin's type", "discordant pairs"] + [f"K={K}" for K in KS]))
    # ------------------------------------------------------------------ B4
    md.append("\n## B4: failing minus successful twin around the failing twin's event (discordant pairs)\n")
    b4 = []
    for nm, getter in (("tce (per call)", lambda e: e["f"]["tce"]), ("stac_single (cumulative)", lambda e: e["sf"]["stac_single"])):
        for t in types + ["ALL"]:
            P = [(f, s) for f, s in disc if (t == "ALL" or f["mtype"] == t) and f["c_event"] is not None]
            for o in range(-5, 6):
                v = []
                for f, s in P:
                    c = f["c_event"] + o
                    if c < 0 or c >= f["n_calls"] or c >= s["n_calls"]:
                        continue
                    v.append(getter(f)[c] - getter(s)[c])
                v = np.array(v)
                b4.append([nm, t, o, len(P), len(v), float(np.median(v)) if len(v) else np.nan,
                           float((v > 0).mean()) if len(v) else np.nan])
    csv["b4_event_aligned"] = [["series", "fail_type", "offset_calls", "n_pairs_with_event", "n_defined",
                                "median_diff", "share_positive"]] + b4
    lk = {(r[0], r[1], r[2]): r for r in b4}
    rows = []
    for nm in ("tce (per call)", "stac_single (cumulative)"):
        for t in types + ["ALL"]:
            rows.append([nm, t, lk[(nm, t, 0)][3]] + [("-" if not lk[(nm, t, o)][4] else
                                                       f"{lk[(nm, t, o)][6]:.2f} ({lk[(nm, t, o)][5]:+.3f}) n{lk[(nm, t, o)][4]}")
                                                      for o in range(-5, 6)])
    md.append("Cell = share of pairs with failing - successful > 0 (median difference, real action units^2) n = pairs "
              "with both twins running at that call. Offsets in calls relative to the failing twin's event call.\n\n")
    md.append(fmt_table(rows, ["series", "failing twin's type", "pairs with t_event"] + [f"d={o:+d}" for o in range(-5, 6)]))
    # ------------------------------------------------------------------ write
    for name, rows in csv.items():
        with open(OUT / f"failure_types_twins_{name}.csv", "w") as fh:
            for r in rows:
                fh.write(",".join(f"{x:.4f}" if isinstance(x, float) else str(x).replace(",", ";") for x in r) + "\n")
    C.atomic_write_text(OUT / "failure_types_twins.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] twins: {len(pairs)} pairs ({len(bs)} SS, {len(disc)} disc, {len(bf)} FF); "
          f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
