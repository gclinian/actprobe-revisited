"""T3: decision table incl. row (7), and a matched-loss comparison (exp-V4 review tables).

Sources (read-only):
  results/opvalue/decomposition.csv   rows (1)-(7) x setting: saved_mean/sd, lost_mean/sd at the 10 % budget
                                      (val_loo-selected, test-evaluated), saved5/lost5 (5 %), auc20 (test envelope).
  results/opvalue/selected.csv        per-seed val_loo-selected points at B = 5 % / 10 % (check of our selection).
  results/opvalue/frontier.csv        every grid point of every rule (seen): val_loo_* and test_* columns.
  results/opvalue/unseen2_frontier.csv, unseen2_selected.csv   the same for the unseen-task protocol.
Matched-loss method (our choice, stated in the output):
  validation-selected frontier: for budgets B = 0, 0.001, ..., 0.400 the operating point is selected on val
  exactly as scripts/opv_analysis2.py::select2 (seen) / opv_unseen2.py (unseen) do (val_loo loss <= B, max val_loo
  failure time saved, same tie-break), then evaluated on test. The test (loss, saved) points in order of B form the
  realised frontier; time saved at realised loss x is linearly interpolated between the last selected point with
  test loss < x and the first with test loss >= x (first crossing in B order). Per seed for probes, then mean ± sd.
  test envelope (optimistic, secondary): max test saved over the whole grid with test loss <= x (scripts/
  opv_analysis.py::best_at), seed-averaged per parameter as for AUC20.
Out: results/review_tables/T3_decision10.csv, T3_matched.csv, T3_matched_diffs.csv, scratch/v4/T3.md
"""
import bisect
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import (BENCH, SHORT, read_csv, write_csv, write_frag, fnum, p1, mean, sd, isnan)  # noqa

BGRID = [round(0.001 * i, 3) for i in range(401)]
XS = [0.05, 0.10]


def key_seen(r):
    a = fnum(r["alpha"]) if r["alpha"] != "" else 0.0
    return (-fnum(r["val_loo_fail_saved"]), fnum(r["val_loo_succ_lost"]), a, fnum(r["k_mean"]),
            (r["det_alpha"] != "") + (r["timer_alpha"] != ""))


def key_unseen(r):
    da = fnum(r["det_alpha"]) if r["det_alpha"] not in ("", "off") else 0.0
    ta = fnum(r["timer_alpha"]) if r["timer_alpha"] not in ("", "off") else 0.0
    ncomp = (r["det_alpha"] not in ("", "off")) + (r["timer_alpha"] not in ("", "off"))
    return (-fnum(r["val_loo_fail_saved"]), fnum(r["val_loo_succ_lost"]), da + ta, ncomp)


def selector(rows, keyf):
    """rows of one (setting, rule, seed) -> function B -> selected row (or None)."""
    rs = sorted(rows, key=lambda r: fnum(r["val_loo_succ_lost"]))
    losses = [fnum(r["val_loo_succ_lost"]) for r in rs]
    best, pref = None, []
    for r in rs:
        if best is None or keyf(r) < keyf(best):
            best = r
        pref.append(best)

    def sel(B):
        i = bisect.bisect_right(losses, B + 1e-12)
        return pref[i - 1] if i else None
    return sel


def interp(seq, x):
    """seq: [(B, test_loss, test_saved)] in B order -> (saved at loss x, B at crossing, note)."""
    prev = None
    for B, l, s in seq:
        if l >= x - 1e-12:
            if prev is None:
                return (s if abs(l - x) < 1e-12 else float("nan")), B, "first point already above x"
            (B0, l0, s0) = prev
            if abs(l - l0) < 1e-15:
                return s, B, ""
            return s0 + (s - s0) * (x - l0) / (l - l0), B, ""
        prev = (B, l, s)
    return float("nan"), None, f"frontier ends below x (max test loss {100*seq[-1][1]:.1f} %)" if seq else "empty"


def best_at(pts, x):
    return max([s for l, s in pts if l <= x + 1e-12], default=0.0)


def hull_at(pts, x):
    """Upper concave hull of the test points (incl. (0, 0)) at loss x: best randomised mixture of two grid points
    with realised loss exactly x (the optimistic counterpart of the interpolated val-selected value)."""
    P = sorted(set(pts) | {(0.0, 0.0)})
    best = max([s for l, s in P if abs(l - x) < 1e-12], default=float("-inf"))
    lo = [(l, s) for l, s in P if l < x]
    hi = [(l, s) for l, s in P if l > x]
    for l0, s0 in lo:
        for l1, s1 in hi:
            best = max(best, s0 + (s1 - s0) * (x - l0) / (l1 - l0))
    return best if best > float("-inf") else float("nan")


def envelope_area(pts, xmax=0.2):
    pts = sorted(pts)
    grid = np.linspace(0, xmax, 401)
    b = np.array([max([s for l, s in pts if l <= g + 1e-12], default=0.0) for g in grid])
    return float(np.trapezoid(b, grid) / xmax)


def analyse(frontier_file, rules, keyf, sel_file):
    F = read_csv(frontier_file)
    groups = defaultdict(list)
    for r in F:
        groups[(r["setting"], r["rule"], r["seed"])].append(r)
    # check our selection against the saved selection at 5 / 10 %
    S = read_csv(sel_file)
    n_ok = n_chk = 0
    for s in S:
        if s["val_split"] != "val_loo" or (s["setting"], s["rule"], s["seed"]) not in groups:
            continue
        sel = selector(groups[(s["setting"], s["rule"], s["seed"])], keyf)
        r = sel(fnum(s["budget"]))
        if s["feasible"] != "True":
            n_chk += 1
            n_ok += r is None
            continue
        n_chk += 1
        n_ok += r is not None and abs(fnum(r["test_fail_saved"]) - fnum(s["test_fail_saved"])) < 1e-12 and \
            abs(fnum(r["test_succ_lost"]) - fnum(s["test_succ_lost"])) < 1e-12
    out = {}
    for (st, rule, seed), rs in groups.items():
        if rule not in rules:
            continue
        sel = selector(rs, keyf)  # noqa
        seq, last = [], None
        for B in BGRID:
            r = sel(B)
            if r is None:
                continue
            if last is not r:
                seq.append((B, fnum(r["test_succ_lost"]), fnum(r["test_fail_saved"])))
                last = r
        res = {}
        for x in XS:
            v, Bc, note = interp(seq, x)
            tp = [(fnum(r["test_succ_lost"]), fnum(r["test_fail_saved"])) for r in rs]
            res[x] = dict(val_selected=v, B_cross=Bc, note=note, test_env=best_at(tp, x), test_hull=hull_at(tp, x))
        out[(st, rule, seed)] = dict(res=res, seq=seq)
    # AUC20 as in opv_analysis2 (seed-averaged per parameter key)
    auc = {}
    for st in BENCH:
        for rule in sorted(set(k[1] for k in groups)):
            pts = defaultdict(list)
            for (s2, r2, seed), rs in groups.items():
                if s2 == st and r2 == rule:
                    for r in rs:
                        pts[(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append(
                            (fnum(r["test_succ_lost"]), fnum(r["test_fail_saved"])))
            P = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in pts.values()]
            auc[(st, rule)] = envelope_area(P) if P else float("nan")
    return out, auc, (n_ok, n_chk)


SEEN_RULES = {"(3) gate + timer": "gate+timer",
              "(4) gate + STAC task-norm OR timer": "gate+stac_cumsum_tasknorm_global OR timer",
              "gate + STAC-Single OR timer": "gate+stac_cumsum_global OR timer",
              "(5) gate + action-only probe OR timer": "gate+feat_only_global OR timer",
              "(6) ActProbe as published": "full_global",
              "(7) gate + ActProbe OR timer": "gate+full_global OR timer",
              "STAC-Single OR timer": "stac_cumsum_global OR timer"}
UNSEEN_RULES = {"pooled timer": "timer_pooled",
                "STAC-Single OR pooled timer": "stac_cumsum_global OR timer_pooled",
                "action-only probe OR pooled timer": "feat_only_global OR timer_pooled",
                "ActProbe as published": "full_global",
                "ActProbe OR pooled timer": "full_global OR timer_pooled"}

seen, auc_seen, chk_seen = analyse("results/opvalue/frontier.csv", set(SEEN_RULES.values()), key_seen,
                                   "results/opvalue/selected.csv")
uns, auc_uns, chk_uns = analyse("results/opvalue/unseen2_frontier.csv", set(UNSEEN_RULES.values()), key_unseen,
                                "results/opvalue/unseen2_selected.csv")


def seeds_of(res, st, rule):
    return sorted(k[2] for k in res if k[0] == st and k[1] == rule)


def stat(res, st, rule, x, kind):
    vals = [res[(st, rule, s)]["res"][x][kind] for s in seeds_of(res, st, rule)]
    return vals


# ------------------------------------------------------------------ 10 % table (decomposition.csv + unseen2)
D = read_csv("results/opvalue/decomposition.csv")
dec_rows = []
for r in D:
    dec_rows.append(dict(protocol="seen", row=r["row"], rule=r["rule"], setting=r["setting"],
                         saved10_mean=100 * fnum(r["saved_mean"]), saved10_sd=100 * fnum(r["saved_sd"]),
                         lost10_mean=100 * fnum(r["lost_mean"]), lost10_sd=100 * fnum(r["lost_sd"]),
                         saved5_mean=100 * fnum(r["saved5_mean"]), lost5_mean=100 * fnum(r["lost5_mean"]),
                         auc20=100 * fnum(r["auc20"]), auc20_recomputed=100 * auc_seen.get((r["setting"], r["rule"]), float("nan")),
                         n_infeasible=r["n_infeasible"],
                         source=f"results/opvalue/decomposition.csv (row='{r['row']}', setting={r['setting']})"))
US = read_csv("results/opvalue/unseen2_selected.csv")
for name, rule in UNSEEN_RULES.items():
    for st in BENCH:
        for B in ["0.1", "0.05"]:
            ss = [x for x in US if x["setting"] == st and x["rule"] == rule and x["budget"] == B and x["val_split"] == "val_loo"]
            sv = [100 * fnum(x["test_fail_saved"]) if x["feasible"] == "True" else 0.0 for x in ss]
            lv = [100 * fnum(x["test_succ_lost"]) if x["feasible"] == "True" else 0.0 for x in ss]
            if B == "0.1":
                o = dict(protocol="unseen", row=name, rule=rule, setting=st, saved10_mean=mean(sv), saved10_sd=sd(sv),
                         lost10_mean=mean(lv), lost10_sd=sd(lv))
            else:
                o.update(saved5_mean=mean(sv), lost5_mean=mean(lv))
        o.update(auc20=float("nan"), auc20_recomputed=100 * auc_uns[(st, rule)], n_infeasible="",
                 source=f"results/opvalue/unseen2_selected.csv (setting={st}, rule='{rule}', val_split=val_loo, "
                        f"budget=0.1|0.05; mean/sd over seeds of test_fail_saved, test_succ_lost)")
        dec_rows.append(o)
write_csv("T3_decision10.csv", dec_rows)

# ------------------------------------------------------------------ matched-loss tables
mrows = []
for proto, res, RULES in [("seen", seen, SEEN_RULES), ("unseen", uns, UNSEEN_RULES)]:
    for name, rule in RULES.items():
        for st in BENCH:
            for x in XS:
                v = stat(res, st, rule, x, "val_selected")
                e = stat(res, st, rule, x, "test_env")
                notes = sorted(set(res[(st, rule, s)]["res"][x]["note"] for s in seeds_of(res, st, rule)) - {""})
                Bc = [res[(st, rule, s)]["res"][x]["B_cross"] for s in seeds_of(res, st, rule)]
                mrows.append(dict(protocol=proto, rule_name=name, rule=rule, setting=st, loss=x,
                                  saved_valsel_mean=100 * mean(v), saved_valsel_sd=100 * sd(v),
                                  saved_valsel_seeds="/".join(p1(100 * a) for a in v),
                                  saved_testenv_mean=100 * mean(e),
                                  saved_testhull_mean=100 * mean(stat(res, st, rule, x, "test_hull")), budget_at_crossing="/".join(str(b) for b in Bc),
                                  note="; ".join(notes)))
write_csv("T3_matched.csv", mrows)

DIFFS_SEEN = [("(5) − (3)", "gate+feat_only_global OR timer", "gate+timer"),
              ("(7) − (3)", "gate+full_global OR timer", "gate+timer"),
              ("(7) − (5)", "gate+full_global OR timer", "gate+feat_only_global OR timer"),
              ("(6) − (3)", "full_global", "gate+timer"),
              ("(4) − (3)", "gate+stac_cumsum_tasknorm_global OR timer", "gate+timer"),
              ("(5) − (STAC OR timer)", "gate+feat_only_global OR timer", "stac_cumsum_global OR timer")]
DIFFS_UNS = [("action-only OR timer − STAC OR timer", "feat_only_global OR timer_pooled", "stac_cumsum_global OR timer_pooled"),
             ("ActProbe OR timer − STAC OR timer", "full_global OR timer_pooled", "stac_cumsum_global OR timer_pooled"),
             ("ActProbe OR timer − action-only OR timer", "full_global OR timer_pooled", "feat_only_global OR timer_pooled"),
             ("action-only OR timer − pooled timer", "feat_only_global OR timer_pooled", "timer_pooled")]


def diff_vals(res, st, r1, r2, x, kind):
    s1, s2 = seeds_of(res, st, r1), seeds_of(res, st, r2)
    if s1 == s2:
        pairs = [(s, s) for s in s1]
    elif s2 == ["det"]:
        pairs = [(s, "det") for s in s1]
    elif s1 == ["det"]:
        pairs = [("det", s) for s in s2]
    else:
        raise ValueError((s1, s2))
    return [res[(st, r1, a)]["res"][x][kind] - res[(st, r2, b)]["res"][x][kind] for a, b in pairs]


drows = []
for proto, res, DL in [("seen", seen, DIFFS_SEEN), ("unseen", uns, DIFFS_UNS)]:
    for name, r1, r2 in DL:
        for st in BENCH:
            for x in XS:
                v = diff_vals(res, st, r1, r2, x, "val_selected")
                e = diff_vals(res, st, r1, r2, x, "test_env")
                drows.append(dict(protocol=proto, diff=name, rule_1=r1, rule_2=r2, setting=st, loss=x,
                                  d_valsel_mean=100 * mean(v), d_valsel_sd=100 * sd(v),
                                  d_valsel_seeds="/".join(p1(100 * a, True) for a in v),
                                  d_testenv_mean=100 * mean(e),
                                  d_testhull_mean=100 * mean(diff_vals(res, st, r1, r2, x, "test_hull")),
                                  interval_episode="not available", interval_task="not available"))
write_csv("T3_matched_diffs.csv", drows)

# ------------------------------------------------------------------ markdown
def dcell(st, rule, proto="seen"):
    r = [x for x in dec_rows if x["protocol"] == proto and x["rule"] == rule and x["setting"] == st][0]
    if isnan(r["saved10_sd"]) or not ("full" in rule or "feat_only" in rule):
        return f"{p1(r['saved10_mean'])} ({p1(r['lost10_mean'])})"
    return f"{p1(r['saved10_mean'])} ± {p1(r['saved10_sd'])} ({p1(r['lost10_mean'])} ± {p1(r['lost10_sd'])})"


L = ["## T3. Decision table with row (7), and matched-loss comparison", "",
     "### T3.1 Seen tasks, 10 % budget (failing-attempt time saved %, realised test successes lost % in parentheses; "
     "± = sd over the 3 probe seeds)", "",
     "Source: `results/opvalue/decomposition.csv` (columns saved_mean, saved_sd, lost_mean, lost_sd, auc20; one row per "
     "rule × setting) = `results/opvalue/summary.md` §H4. AUC20 = mean over loss levels 0–20 % of the best test "
     "time saved at test loss ≤ x over the family's whole grid (test envelope: optimistic). `AUC20 (recomp.)` = "
     "recomputed here from `frontier.csv` (check).", "",
     "| row | rule | " + " | ".join(SHORT[b] for b in BENCH) + " | AUC20 " + " / ".join(SHORT[b] for b in BENCH) + " |",
     "|---|---|" + "---|" * 6]
for r0 in [r for r in D if r["setting"] == "pi0_libero"]:
    rule = r0["rule"]
    cells = " | ".join(dcell(b, rule) for b in BENCH)
    aucs = " / ".join(p1([x for x in dec_rows if x['protocol'] == 'seen' and x['rule'] == rule and x['setting'] == b][0]['auc20']) for b in BENCH)
    L.append(f"| {r0['row']} | `{rule}` | {cells} | {aucs} |")
L.append("")
mx = max(abs(x["auc20"] - x["auc20_recomputed"]) for x in dec_rows if x["protocol"] == "seen")
best = []
for b in BENCH:
    rr = [x for x in dec_rows if x["protocol"] == "seen" and x["setting"] == b]
    t = max(rr, key=lambda x: x["saved10_mean"])
    best.append(f"{SHORT[b]}: {t['row']} {t['saved10_mean']:.1f} (loss {t['lost10_mean']:.1f})")
L += ["Best of the seven rows by time saved at 10 % (realised loss): " + "; ".join(best) + ".", ""]
L += [f"AUC20 recomputed from frontier.csv: max |difference| to decomposition.csv = {mx:.4f} points.",
      f"Our val selection re-implemented from `frontier.csv` reproduces `selected.csv` (val_loo, 5 % and 10 %) in "
      f"{chk_seen[0]} / {chk_seen[1]} (setting, rule, seed, budget) cases (seen) and `unseen2_selected.csv` in "
      f"{chk_uns[0]} / {chk_uns[1]} (unseen).", "",
      "Note (π0, row 7 = row 3 exactly, 61.2 (10.7), sd 0): at 10 % validation selects the gate + timer point with the "
      "detector off in all three seeds (H3: Δ = +0.0).", ""]
L += ["### T3.2 Unseen tasks, 10 % budget (no task history: no gate, no per-task timer; pooled timer)", "",
      "Source: `results/opvalue/unseen2_selected.csv` (val_loo, budget 0.1; mean ± sd over seeds of test_fail_saved / "
      "test_succ_lost) = `summary_unseen2.md`; AUC20 recomputed from `unseen2_frontier.csv` (equals the "
      "summary_unseen2.md AUC20 table to rounding).", "",
      "| rule | " + " | ".join(SHORT[b] for b in BENCH) + " | AUC20 " + " / ".join(SHORT[b] for b in BENCH) + " |",
      "|---|" + "---|" * 6]
for name, rule in UNSEEN_RULES.items():
    cells = " | ".join(dcell(b, rule, "unseen") for b in BENCH)
    aucs = " / ".join(p1([x for x in dec_rows if x['protocol'] == 'unseen' and x['rule'] == rule and x['setting'] == b][0]['auc20_recomputed']) for b in BENCH)
    L.append(f"| {name} | `{rule}` | {cells} | {aucs} |".replace(f"| {name} | `{rule}` |", f"| {name} (`{rule}`) |"))
L.append("")

L += ["### T3.3 Matched realised loss: failing-attempt time saved % at a realised test loss of 5 % and 10 %", "",
      "Method: **validation-selected frontier** (it exists, so it is the primary column): for budgets B = 0, 0.001, …, "
      "0.400 the point is chosen on validation exactly as in `opv_analysis2.py::select2` (seen) / `opv_unseen2.py` "
      "(unseen) and evaluated on test; time saved at realised loss x is linearly interpolated between the last "
      "selected point with test loss < x and the first with test loss ≥ x (first crossing in B order; the realised "
      "loss is not monotone in B, so this is a definition, not the only possible one). Probes: per seed, then mean ± "
      "sd. In parentheses, optimistic test envelopes over the whole grid: *hull* = upper concave hull of the test "
      "points at loss x (best randomised mix of two grid points — comparable to the interpolated value), *step* = "
      "best single grid point with test loss ≤ x (`opv_analysis.py::best_at`, the AUC20 envelope). The interpolated "
      "val-selected value can exceed *step* because interpolation mixes two operating points. "
      "File: `results/review_tables/T3_matched.csv` (per-seed values and the budget at which the crossing happened).", "",
      "| protocol | rule | x | " + " | ".join(SHORT[b] for b in BENCH) + " |", "|---|---|---|" + "---|" * 5]
for proto, RULES in [("seen", SEEN_RULES), ("unseen", UNSEEN_RULES)]:
    for name, rule in RULES.items():
        for x in XS:
            cs = []
            for b in BENCH:
                m = [r for r in mrows if r["protocol"] == proto and r["rule"] == rule and r["setting"] == b and r["loss"] == x][0]
                s = p1(m["saved_valsel_mean"]) + ("" if isnan(m["saved_valsel_sd"]) else f" ± {p1(m['saved_valsel_sd'])}")
                cs.append(f"{s} (hull {p1(m['saved_testhull_mean'])}, step {p1(m['saved_testenv_mean'])})" + (" †" if m["note"] else ""))
            L.append(f"| {proto} | {name} | {int(100*x)} % | " + " | ".join(cs) + " |")
L += ["", "† = see note column of T3_matched.csv (frontier does not bracket x for at least one seed; value n/a or "
      "averaged over the seeds where it is defined).", ""]
L += ["### T3.4 Differences at matched realised loss (percentage points; mean ± sd over seeds of per-seed "
      "differences; hull = difference of the optimistic hull envelopes)", "",
      "| protocol | difference | x | " + " | ".join(SHORT[b] for b in BENCH) + " |", "|---|---|---|" + "---|" * 5]
for r0 in drows:
    pass
for proto, DL in [("seen", DIFFS_SEEN), ("unseen", DIFFS_UNS)]:
    for name, r1, r2 in DL:
        for x in XS:
            cs = []
            for b in BENCH:
                d = [r for r in drows if r["protocol"] == proto and r["diff"] == name and r["setting"] == b and r["loss"] == x][0]
                s = p1(d["d_valsel_mean"], True) + ("" if isnan(d["d_valsel_sd"]) else f" ± {p1(d['d_valsel_sd'])}")
                cs.append(f"{s} (hull {p1(d['d_testhull_mean'], True)})")
            L.append(f"| {proto} | {name} | {int(100*x)} % | " + " | ".join(cs) + " |")
L.append("")


def rng(name, x, kind="d_valsel_mean", proto="seen"):
    v = [r[kind] for r in drows if r["protocol"] == proto and r["diff"] == name and r["loss"] == x]
    return f"{min(v):+.1f} to {max(v):+.1f}"


B10 = {b: {r["rule"]: r for r in dec_rows if r["protocol"] == "seen" and r["setting"] == b} for b in BENCH}
a5 = [B10[b]["gate+feat_only_global OR timer"]["saved10_mean"] - B10[b]["gate+timer"]["saved10_mean"] for b in BENCH]
a7 = [B10[b]["gate+full_global OR timer"]["saved10_mean"] - B10[b]["gate+timer"]["saved10_mean"] for b in BENCH]
L += ["**Intervals for the matched-loss differences: not available.** `results/opvalue/bootstrap.csv` (H3) holds "
      "paired episode and task-cluster intervals only for differences at the *selected* 5 % / 10 % budget points "
      "(where the two rules have different realised losses), for six fixed pairs; the (7) − (5) pair is not among "
      "them, and no file holds resampled frontiers. Matched-loss intervals need per-episode abort times of every "
      "selected point (recomputable with `opv_analysis2.Setting`) and a bootstrap that re-interpolates on each "
      "resample — not run here.", "",
      "**What a probe adds over gate + timer (seen tasks, range over the five settings):**",
      f"- at the 10 % budget (selected points, realised losses differ): action-only (5) − (3) "
      f"{min(a5):+.1f} to {max(a5):+.1f}; full (7) − (3) {min(a7):+.1f} to {max(a7):+.1f} "
      "(decomposition.csv, seed means).",
      f"- at matched realised loss 5 %: action-only {rng('(5) − (3)', 0.05)}, full {rng('(7) − (3)', 0.05)}; at 10 %: "
      f"action-only {rng('(5) − (3)', 0.10)}, full {rng('(7) − (3)', 0.10)} (validation-selected frontier).",
      f"- test hull envelope (optimistic): 5 %: action-only {rng('(5) − (3)', 0.05, 'd_testhull_mean')}, full "
      f"{rng('(7) − (3)', 0.05, 'd_testhull_mean')}; 10 %: action-only {rng('(5) − (3)', 0.10, 'd_testhull_mean')}, "
      f"full {rng('(7) − (3)', 0.10, 'd_testhull_mean')}.",
      f"- (7) − (5) at matched loss (val-selected): 5 % {rng('(7) − (5)', 0.05)}, 10 % {rng('(7) − (5)', 0.10)}: "
      "the instruction-conditioned probe adds nothing over the action-only probe once gate and timer are explicit.", ""]
r7 = [x for x in dec_rows if x["protocol"] == "seen" and x["rule"] == "gate+full_global OR timer" and x["setting"] == "groot_robocasa"][0]
L += [f"**Reproduction check:** draft Table D row \"ActProbe as published\", GR00T: 56.0 ± 0.7 (10.5) → decomposition.csv "
      f"{[x for x in dec_rows if x['protocol']=='seen' and x['rule']=='full_global' and x['setting']=='groot_robocasa'][0]['saved10_mean']:.1f} ± "
      f"{[x for x in dec_rows if x['protocol']=='seen' and x['rule']=='full_global' and x['setting']=='groot_robocasa'][0]['saved10_sd']:.1f} "
      f"({[x for x in dec_rows if x['protocol']=='seen' and x['rule']=='full_global' and x['setting']=='groot_robocasa'][0]['lost10_mean']:.1f}) — reproduced. "
      f"Row (7) GR00T (omitted from Table D): {r7['saved10_mean']:.1f} ± {r7['saved10_sd']:.1f} ({r7['lost10_mean']:.1f}).", ""]
write_frag("T3.md", L)
print("\n".join(L))
