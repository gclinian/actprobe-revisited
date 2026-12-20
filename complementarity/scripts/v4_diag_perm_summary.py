#!/usr/bin/env python3
"""V4 diagnostics, track B (POST HOC, EXPLORATORY): summary numbers across the label-permutation replicates r = 1..k
in one long table with ids, for the number macros of the report (VD-PERM-...).
Specification: docs/plan/PLAN_1223_V4_DIAG.md sections 4.4, 4.5 and 4.7 (last bullet). Written after the V4 results
were seen and after the single evaluation (v4_diag_perm_eval.py --final). It only re-arranges and summarises the
evaluation's tables; it computes no new estimate. No V4 reading changes: G(Hybrid), I and Delta7 stay not judged.

    python3 -B complementarity/scripts/v4_diag_perm_summary.py          # write permutations/summary_macros.csv
    python3 -B complementarity/scripts/v4_diag_perm_summary.py --check  # recompute and compare with the file

Inputs (audit/results/final_1223_v4/diagnostics/): permutations/by_fold_seed.csv (per replicate, aggregation and
quantity: value, lo95, hi95, boot_se, seed0..2, fold0..4), permutations/summary_table.csv and permutations.csv (both
used only as cross-checks: every statistic they also contain must agree within 1e-12, and the macro takes their
value), permutations/summary.json (k and N).
Output: permutations/summary_macros.csv with columns id, aggregation, quantity_code, statistic, quantity, unit, value,
lo95, hi95, status, reading, note. Ids (AGG = MAX | LAST | MEAN | LAST5; Q = I | G-HYB | G-BCE0 | D4 | D7 | HYB-M4 |
HYB-M7 | BCE0-M4 | BCE0-M7):
    VD-PERM-K, VD-PERM-N                       k replicates used, N locked in the plan (counts)
    VD-PERM-AGG-Q-MED | -MEAN | -MIN | -MAX    median, mean, minimum, maximum over r = 1..k (AUROC unit of Q)
    VD-PERM-AGG-Q-SD                           SD over r = 1..k, ddof 1 (spread, printed without sign)
    VD-PERM-AGG-Q-MEDSE                        median over r = 1..k of the scene-bootstrap SE (spread)
    VD-PERM-AGG-Q-R0                           value of r = 0 (the original E1 permutation), listed apart
    VD-PERM-AGG-Q-NBELOWR0                     number of r = 1..k with a value below the unrounded r = 0 value
    VD-PERM-MAX-I-NBELOWR0RND                  same against the rounded -0.070 (-7.0 points), listed only
    VD-PERM-AGG-Q-NNEG, -SHNEG                 number and share (of k) with value < 0   (differences only)
    VD-PERM-AGG-Q-NEXCLPOS, -NEXCLNEG          number whose 95 % scene-bootstrap interval lies above 0 / below 0
                                               (differences); for AUROC levels above 0.5 / below 0.5
    VD-PERM-AGG-I-SHNEG-S0..S2, -MED-S0..S2    share of r with the seed-s value of I < 0; median of the seed-s values
    VD-PERM-AGG-I-SHNEG-F0..F4, -MED-F0..F4    the same for the fold-f values (pairs whose scene is in test fold f)
    VD-PERM-AGG-COND-A | B | C | D4 | D7 | D | ALL   number of r = 1..k meeting condition (a), (b), (c), (d) for M4,
                                               for M7, (d) for both, and all four, on that aggregation's intervals
    VD-PERM-MAX-I-SHBELOWR0                    share (of k) below the unrounded r = 0 value (tail descriptor)
Python standard library only; deterministic.
"""
import csv
import io
import json
import math
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
D = REPO / "audit/results/final_1223_v4/diagnostics"
OUT = D / "permutations/summary_macros.csv"
AGGS = ("max", "last", "mean", "last5")
QS = ("I", "G-HYB", "G-BCE", "D4", "D7", "HYB-M4", "HYB-M7", "BCE-M4", "BCE-M7")
LEVELS = ("HYB-M4", "HYB-M7", "BCE-M4", "BCE-M7")
PLAN_R0_I = -0.070
STATUS = ("post hoc, exploratory (PLAN_1223_V4_DIAG.md section 4.5), after the V4 results were seen; distribution "
          "over label permutations and training runs on one fixed test set; described only")
READING = "described only, no reading"
QTEXT = {"I": "I = G(Hybrid) - G(lambda=0)", "G-HYB": "G(Hybrid) = M7 - M4", "G-BCE": "G(lambda=0) = M7 - M4",
         "D4": "M4: Hybrid - lambda=0", "D7": "M7: Hybrid - lambda=0", "HYB-M4": "AUROC of Hybrid M4",
         "HYB-M7": "AUROC of Hybrid M7", "BCE-M4": "AUROC of lambda=0 M4", "BCE-M7": "AUROC of lambda=0 M7"}
UNIT = {"I": "difference of differences in AUROC (0-1)", "G-HYB": "difference in AUROC (0-1)",
        "G-BCE": "difference in AUROC (0-1)", "D4": "difference in AUROC (0-1)", "D7": "difference in AUROC (0-1)",
        "HYB-M4": "AUROC (0-1)", "HYB-M7": "AUROC (0-1)", "BCE-M4": "AUROC (0-1)", "BCE-M7": "AUROC (0-1)"}
SPREAD = "spread in AUROC (0-1)"
COLS = ["id", "aggregation", "quantity_code", "statistic", "quantity", "unit", "value", "lo95", "hi95", "status",
        "reading", "note"]


def qid(q: str) -> str:
    return q.replace("BCE", "BCE0")


def read(rel: str) -> list:
    with open(D / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def contains0(lo: float, hi: float) -> bool:
    return lo <= 0 <= hi


def build() -> list:
    bfs = read("permutations/by_fold_seed.csv")
    summ = json.loads((D / "permutations/summary.json").read_text())
    k, n_plan = int(summ["k"]), int(summ["N_plan"])
    reps = sorted({int(r["r"]) for r in bfs if int(r["r"]) >= 1})
    assert reps == list(range(1, k + 1)), reps
    tab = {(r["aggregation"], r["quantity"]): r for r in read("permutations/summary_table.csv")}
    X = {}
    for r in bfs:
        X[(int(r["r"]), r["aggregation"], r["quantity"])] = {c: float(v) for c, v in r.items()
                                                             if c not in ("r", "aggregation", "quantity")}
    rows = []

    def add(id_, agg, q, stat, text, unit, value, note=""):
        if isinstance(value, bool):
            raise TypeError(id_)
        rows.append(dict(id=id_, aggregation=agg, quantity_code=q, statistic=stat, quantity=text, unit=unit,
                         value=repr(float(value)) if unit not in ("count",) else str(int(value)), lo95="", hi95="",
                         status=STATUS, reading=READING, note=note))

    def same(agg, q, col, mine):
        """The value in summary_table.csv, after checking it against the value computed here."""
        t = tab[(agg, q)][col]
        if t == "":
            return mine
        tv = float(t)
        assert abs(tv - mine) <= 1e-12, (agg, q, col, tv, mine)
        return tv

    add("VD-PERM-K", "", "", "k", "number of replicates used (r = 1..k; plan section 8, 16:07 rule)", "count", k)
    add("VD-PERM-N", "", "", "N", "number of replicates locked in plan section 8 before any r >= 1 model existed",
        "count", n_plan)
    for agg in AGGS:
        A = agg.upper()
        for q in QS:
            base = f"VD-PERM-{A}-{qid(q)}"
            v = [X[(r, agg, q)]["value"] for r in reps]
            lo = [X[(r, agg, q)]["lo95"] for r in reps]
            hi = [X[(r, agg, q)]["hi95"] for r in reps]
            se = [X[(r, agg, q)]["boot_se"] for r in reps]
            r0 = X[(0, agg, q)]["value"]
            txt = f"{QTEXT[q]}, {agg} aggregation, over replicates r = 1..{k}"
            u = UNIT[q]
            add(base + "-MED", agg, q, "median", "median of " + txt, u, same(agg, q, "median", statistics.median(v)))
            add(base + "-MEAN", agg, q, "mean", "mean of " + txt, u, same(agg, q, "mean", math.fsum(v) / len(v)))
            add(base + "-SD", agg, q, "sd", "SD (ddof 1) of " + txt, SPREAD, same(agg, q, "sd", statistics.stdev(v)))
            add(base + "-MIN", agg, q, "min", "minimum of " + txt, u, same(agg, q, "min", min(v)))
            add(base + "-MAX", agg, q, "max", "maximum of " + txt, u, same(agg, q, "max", max(v)))
            add(base + "-MEDSE", agg, q, "median_boot_se", "median scene-bootstrap SE of " + txt, SPREAD,
                same(agg, q, "median_boot_se", statistics.median(se)))
            add(base + "-R0", agg, q, "r0_value", f"{QTEXT[q]}, {agg} aggregation, r = 0 (original E1 permutation, "
                "listed apart)", u, same(agg, q, "r0_value", r0))
            nb = sum(x < r0 for x in v)
            if agg == "max" and q == "I":
                assert int(float(tab[(agg, q)]["n_below_r0"])) == nb
            add(base + "-NBELOWR0", agg, q, "n_below_r0", f"number of r = 1..{k} with a value below the unrounded "
                f"r = 0 value; {txt}", "count", nb)
            if q in LEVELS:
                above = sum(a > 0.5 for a in lo)
                below = sum(b < 0.5 for b in hi)
                assert int(float(tab[(agg, q)]["n_lo95_above_0_5"])) == above
                add(base + "-NEXCLPOS", agg, q, "n_interval_above_0.5", f"number of r = 1..{k} whose 95% scene-"
                    f"bootstrap interval lies above 0.5; {txt}", "count", above)
                add(base + "-NEXCLNEG", agg, q, "n_interval_below_0.5", f"number of r = 1..{k} whose 95% scene-"
                    f"bootstrap interval lies below 0.5; {txt}", "count", below)
            else:
                nneg = sum(x < 0 for x in v)
                assert int(float(tab[(agg, q)]["n_negative"])) == nneg
                pos = sum(a > 0 for a in lo)
                neg = sum(b < 0 for b in hi)
                assert int(float(tab[(agg, q)]["n_interval_excludes_0"])) == pos + neg
                add(base + "-NNEG", agg, q, "n_negative", f"number of r = 1..{k} with a value < 0; {txt}", "count",
                    nneg)
                add(base + "-SHNEG", agg, q, "share_negative", f"share of the {k} replicates with a value < 0; {txt}",
                    "share (0-1)", same(agg, q, "share_negative", nneg / k))
                add(base + "-NEXCLPOS", agg, q, "n_interval_above_0", f"number of r = 1..{k} whose 95% scene-"
                    f"bootstrap interval lies above 0; {txt}", "count", pos)
                add(base + "-NEXCLNEG", agg, q, "n_interval_below_0", f"number of r = 1..{k} whose 95% scene-"
                    f"bootstrap interval lies below 0; {txt}", "count", neg)
            if q == "I":
                for s in (0, 1, 2):
                    sv = [X[(r, agg, q)][f"seed{s}"] for r in reps]
                    add(f"{base}-SHNEG-S{s}", agg, q, f"share_negative_seed{s}", f"share of the {k} replicates whose "
                        f"training-seed-{s} value is < 0; {txt}", "share (0-1)",
                        same(agg, q, f"share_negative_seed{s}", sum(x < 0 for x in sv) / k))
                    add(f"{base}-MED-S{s}", agg, q, f"median_seed{s}", f"median of the training-seed-{s} values; {txt}",
                        u, statistics.median(sv))
                for f in range(5):
                    fv = [X[(r, agg, q)][f"fold{f}"] for r in reps]
                    add(f"{base}-SHNEG-F{f}", agg, q, f"share_negative_fold{f}", f"share of the {k} replicates whose "
                        f"value on the pairs of test fold {f} is < 0; {txt}", "share (0-1)",
                        sum(x < 0 for x in fv) / k)
                    add(f"{base}-MED-F{f}", agg, q, f"median_fold{f}", f"median of the values on the pairs of test fold "
                        f"{f}; {txt}", u, statistics.median(fv))
        # conditions (a)-(d) of PLAN_1223_V4.md section 3.5 on this aggregation's intervals
        cnt = dict(A=0, B=0, C=0, D4=0, D7=0, D=0, ALL=0)
        for r in reps:
            g = {q: X[(r, agg, q)] for q in QS}
            a = g["HYB-M4"]["lo95"] <= 0.5 and g["HYB-M7"]["lo95"] <= 0.5
            b = contains0(g["G-HYB"]["lo95"], g["G-HYB"]["hi95"])
            c = contains0(g["I"]["lo95"], g["I"]["hi95"])
            d4 = contains0(g["D4"]["lo95"], g["D4"]["hi95"])
            d7 = contains0(g["D7"]["lo95"], g["D7"]["hi95"])
            for key, val in (("A", a), ("B", b), ("C", c), ("D4", d4), ("D7", d7), ("D", d4 and d7),
                             ("ALL", a and b and c and d4 and d7)):
                cnt[key] += bool(val)
        if agg == "max":   # cross-check with the evaluation's own condition columns
            pc = [r for r in read("permutations.csv") if int(r["r"]) >= 1]
            T = lambda c: sum(r[f"max_cond_{c}"] == "True" for r in pc)  # noqa: E731
            assert cnt["A"] == T("a") and cnt["B"] == T("b_G_hybrid_contains_0") and cnt["C"] == T("c_I_contains_0")
            assert cnt["D4"] == T("d_M4_hyb_minus_bce_contains_0") and cnt["D7"] == T("d_M7_hyb_minus_bce_contains_0")
        names = dict(A="(a) the intervals of Hybrid M4 and M7 both have a lower end not above 0.5",
                     B="(b) the interval of G(Hybrid) contains 0", C="(c) the interval of I contains 0",
                     D4="(d) for M4: the interval of Hybrid - lambda=0 contains 0",
                     D7="(d) for M7: the interval of Hybrid - lambda=0 contains 0",
                     D="(d) for both M4 and M7", ALL="all four conditions (a)-(d)")
        for key, n in cnt.items():
            add(f"VD-PERM-{A}-COND-{key}", agg, "COND", f"n_cond_{key}", f"number of r = 1..{k} meeting {names[key]}, "
                f"{agg} aggregation (conditions of PLAN_1223_V4.md section 3.5, mechanical)", "count", n)
    nb = sum(X[(r, "max", "I")]["value"] < X[(0, "max", "I")]["value"] for r in reps)
    add("VD-PERM-MAX-I-SHBELOWR0", "max", "I", "share_below_r0", f"share of the {k} replicates whose I (max) is below "
        "the unrounded r = 0 value (tail descriptor of plan section 4.5)", "share (0-1)", nb / k)
    nr = sum(X[(r, "max", "I")]["value"] < PLAN_R0_I for r in reps)
    assert int(float(tab[("max", "I")]["n_below_plan_value_minus_0_070"])) == nr
    add("VD-PERM-MAX-I-NBELOWR0RND", "max", "I", "n_below_rounded_r0", f"number of r = 1..{k} whose I (max) is below "
        "the rounded -0.070 (listed only; the descriptor uses the unrounded value)", "count", nr)
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate id"
    return rows


def render(rows) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv) -> int:
    txt = render(build())
    if "--check" in argv:
        assert OUT.read_text(encoding="utf-8") == txt, f"{OUT.relative_to(REPO)} is stale"
        print(f"--check: {OUT.relative_to(REPO)} current ({txt.count(chr(10)) - 1} rows)")
        return 0
    OUT.write_text(txt, encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)} ({txt.count(chr(10)) - 1} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
