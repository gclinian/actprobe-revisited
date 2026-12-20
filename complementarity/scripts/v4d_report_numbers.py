#!/usr/bin/env python3
"""LaTeX number macros for the V4 diagnostics (docs/plan/PLAN_1223_V4_DIAG.md; post hoc, exploratory work done after
the V4 results were seen), generated from the diagnostics tables.

    python3 -B complementarity/scripts/v4d_report_numbers.py          # write docs/report/v4d_numbers.tex + poster copy
    python3 -B complementarity/scripts/v4d_report_numbers.py --check  # regenerate in memory and re-derive

Sources (SOURCES below; one entry per table, read in this order; a table that does not exist yet is skipped with a
message, so a later table with the same pattern is added by listing one more entry):
    audit/results/final_1223_v4/diagnostics/swap_decomposition.csv   ids VD-SWAP-...   (section 2)
    audit/results/final_1223_v4/diagnostics/aggregation.csv          ids VD-AGG-...    (section 3)
    audit/results/final_1223_v4/diagnostics/reap/aggregation.csv     ids VD-REAP-...   (section 5.2)
    audit/results/final_1223_v4/diagnostics/reap/perm_folds.csv      ids VD-REAP-53-... (section 5.3)
    audit/results/final_1223_v4/diagnostics/permutations/summary_macros.csv  ids VD-PERM-... (sections 4.4-4.5, 4.7;
        summaries over the replicates r = 1..k, written by complementarity/scripts/v4_diag_perm_summary.py from the
        tables of v4_diag_perm_eval.py --final; the id list is in that script's docstring)
    audit/results/final_1223_v4/diagnostics/init_reference.csv       ids VD-INIT-...   (section 4.7)
(The entries "permutations.csv" and "permutations_summary.csv" of the first version were guesses made before the
evaluation existed: permutations.csv has one row per replicate and no id column, and its per-replicate values are
not macros; they go into the table file below.)
Outputs (byte-identical):
    docs/report/v4d_numbers.tex, docs/poster/v4d_numbers.tex
    (input after v3_numbers.tex, e.g. right after \\input{v4_numbers}; it stops the build otherwise)
    docs/report/v4d_perm_table.tex: a tabular of the replicates r = 0..k from permutations.csv (r = 0 first, apart):
    I under max with its 95% scene-bootstrap interval, G(Hybrid), G(lambda = 0), Hybrid - lambda = 0 for M4 and M7
    (max), conditions (a)-(d) of the original control (max; Y = holds), and I under last, mean, last5. Points, rounded
    once with the same functions; \\input it inside a table environment (booktabs). Cells follow permutations.md
    section 5.4 (perm_fmt): a value that is not 0 but rounds to 0.0 gets 2 decimals, a floating-point residue prints
    $0.0^{*}$; a note row under \\bottomrule says so.

Ids, as they are in the tables (each table's id column), plus derived ids:
    <id>-OFF     a second interval definition of the same row (swap_decomposition.csv: lo95_official/hi95_official,
                 comp.pairs.boot_weights(), sensitivity only); v is the row's value, lo/hi that interval. The id itself
                 carries the table's lo95/hi95 (for the swap rows: the supplement's resampling).
    <id>-S0..S2  per-training-seed value (columns seed0..seed2, value only), where a table has them.
    <id>-NCOMB   number of donor combinations (swap_decomposition.csv column combos), \\V only, where integral.
Counts (n_pairs, n_scenes, n_tasks) give \\Vnp, \\Vns, \\Vnt where the cell is an integer; difference rows of the
swap table have "327 vs 510" there and get no count macro (use the count of the two rows).

The file contains only \\VthreeDef{id}{field}{value} lines, so \\V, \\Vci, \\Vlo, \\Vhi, \\Vnp, \\Vns, \\Vnt of
docs/report/v3_numbers.tex (and \\Vt of the poster) work for the new ids unchanged. Formats and rounding are those of
v3_numbers.tex and v4_numbers.tex: the formatting functions are imported from v3_report_numbers.py and
v4_report_numbers.py, which are not modified. Rounding once, half to even, from the unrounded value (the CSV text):
    AUROC level                          points (x 100), 1 decimal, no sign            70.4
    difference (and difference of        points (x 100), 1 decimal, explicit sign,     $+1.0$, $-2.1$, $-0.0$
      differences) in AUROC              math mode; a value rounding to 0 keeps the sign of its raw value
    share (0-1)                          percent, 1 decimal                            1.3\\%
    count                                integer with thousands separator {,}          815
A raw value that is not zero but below 1e-12 in magnitude (floating-point residue) keeps the rule above (it prints
as $-0.0$ or $+0.0$); its comment says so, so that a writer does not read a sign into it.

Every macro of this file is post hoc and exploratory; the comment of each id repeats the table's status and reading.
The V4 readings do not change: G(Hybrid), I and Delta7 stay not judged.

--check: (1) both files on disk equal what the generator writes now and each other; (2) every macro is re-derived
on a second code path (positional csv.reader, '%.nf' formatting, its own unit and column tables) and compared;
(3) every printed v / lo / hi of a level or difference equals value_pts / lo_pts / hi_pts where the table has them;
(4) no id collides with an id of v3_numbers.tex, v3_progress_numbers.tex or v4_numbers.tex; (5) every VD- id that
docs/report/main.tex or docs/poster/poster.tex uses with a field is defined; (6) docs/report/v4d_perm_table.tex is
current and every cell equals its '%.1f' re-derivation (second code path), when permutations.csv exists.
Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import math
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)
import v4_report_numbers as v4  # noqa: E402  (count_text, defined; not modified)

REPO = base.REPO
D = "audit/results/final_1223_v4/diagnostics/"
OUTS = ["docs/report/v4d_numbers.tex", "docs/poster/v4d_numbers.tex"]
OLD = ["docs/report/v3_numbers.tex", "docs/report/v3_progress_numbers.tex", "docs/report/v4_numbers.tex"]
USERS = ["docs/report/main.tex", "docs/poster/poster.tex"]
PREFIX = "VD-"

UNIT = {"AUROC (0-1)": "level", "difference in AUROC (0-1)": "diff",
        "difference of differences in AUROC (0-1)": "diff", "share (0-1)": "share", "count": "count",
        # SD and bootstrap SE across replicates (summary_macros.csv): points, 1 decimal, no sign (format of a level)
        "spread in AUROC (0-1)": "level"}

# One entry per table. path: relative to the repo; prefix: every id must start with it; unit: used when the table
# has no unit column; alt: extra interval columns -> (lo col, hi col, id suffix, comment); seeds: per-seed value
# columns -> id suffix; counts_extra: integral column -> id suffix (value macro of kind count); note_cols: columns
# appended to the comment.
SOURCES = [
    dict(path=D + "swap_decomposition.csv", prefix="VD-SWAP-", unit="difference in AUROC (0-1)",
         alt=[("lo95_official", "hi95_official", "-OFF",
               "interval: comp.pairs.boot_weights() (seed 20261118, all scenes within task, 2,000 resamples), "
               "sensitivity only")],
         seeds={}, counts_extra={"combos": "-NCOMB"}, note_cols=["note"]),
    dict(path=D + "aggregation.csv", prefix="VD-AGG-", unit=None, alt=[],
         seeds={"seed0": "-S0", "seed1": "-S1", "seed2": "-S2"}, counts_extra={}, note_cols=["status", "note"]),
    dict(path=D + "reap/aggregation.csv", prefix="VD-REAP-", unit=None, alt=[], seeds={}, counts_extra={},
         note_cols=["status"]),
    # Tables that do not exist yet (skipped with a message until they do); same pattern.
    dict(path=D + "reap/perm_folds.csv", prefix="VD-REAP-53-", unit="AUROC (0-1)", alt=[], seeds={},
         counts_extra={}, note_cols=["status"],
         quantity=("same-scene AUROC of ReAP, training seed 0, {labels} labels, fold {fold}, pairs of the 815 whose "
                   "scene is in test fold {fold} (max over calls 0..24; {source})")),
    dict(path=D + "permutations/summary_macros.csv", prefix="VD-PERM-", unit=None, alt=[], seeds={},
         counts_extra={}, note_cols=["status", "note"]),
    dict(path=D + "init_reference.csv", prefix="VD-INIT-", unit=None, alt=[],
         seeds={"seed0": "-S0", "seed1": "-S1", "seed2": "-S2"}, counts_extra={}, note_cols=["status", "note"]),
]
POSTHOC = "post hoc, exploratory (PLAN_1223_V4_DIAG.md), after the V4 results were seen"


_TOLD = set()


def present() -> list:
    """Sources whose table exists; prints a message (once) for every skipped one."""
    out = []
    for s in SOURCES:
        if (REPO / s["path"]).exists():
            out.append(s)
        elif s["path"] not in _TOLD:
            _TOLD.add(s["path"])
            print(f"skipped (not there yet): {s['path']}", file=sys.stderr)
    return out


def residue_note(raw: str) -> str:
    x = float(raw)
    if x != 0 and abs(x) < 1e-12:
        return f"; value {raw} is below 1e-12 in magnitude (floating-point residue), printed with its sign by rule"
    return ""


def small_note(raw: str) -> str:
    """Comment for a VD-PERM difference that is not 0 and not a residue but prints as $+0.0$ / $-0.0$ (examination
    nit, v4d_perm_results.md): give the value in points with 2 significant digits so that a writer can use
    permutations.md's wording (more decimals). Comment only; the macro value keeps the rule of this file."""
    x = float(raw)
    if x == 0 or abs(x) < 1e-12 or base.fmt("diff", raw).strip("$+-") != "0.0":
        return ""
    return (f"; rounds to 0.0 points at 1 decimal (unrounded {100 * x:+.2g} points), printed with its sign by rule; "
            f"in text give it with more decimals, as permutations.md does")


def entries() -> list:
    """[(id, kind, raw fields, comment, source path)] for every row (and derived id) of every present table."""
    out = []
    for s in present():
        for r in base.read_csv(s["path"]):
            i = r["id"]
            assert i.startswith(s["prefix"]) and i.startswith(PREFIX), (s["path"], i)
            unit = r.get("unit") or s["unit"]
            assert unit in UNIT, (s["path"], i, unit)
            kind = UNIT[unit]
            rd = r.get("reading") or "no reading"
            notes = "; ".join(r[c] for c in s["note_cols"] if r.get(c))
            q = r.get("quantity") or s.get("quantity", "").format(**r)  # perm_folds.csv has no quantity column
            com = f"{q} [{unit}; {status_text(notes)}; reading: {rd}"
            raw = dict(v=r["value"], lo=r["lo95"], hi=r["hi95"], np=r.get("n_pairs", ""), ns=r.get("n_scenes", ""),
                       nt=r.get("n_tasks", ""))
            small = small_note(r["value"]) if (kind == "diff" and i.startswith("VD-PERM-")) else ""
            out.append((i, kind, raw, com + residue_note(r["value"]) + small + "]", s["path"]))
            for lo_c, hi_c, suf, what in s["alt"]:
                if r.get(lo_c, "") != "":
                    out.append((i + suf, kind, dict(raw, lo=r[lo_c], hi=r[hi_c]),
                                f"same row as {i}; {what} [{unit}; {POSTHOC}; reading: {rd}]", s["path"]))
            for col, suf in s["seeds"].items():
                if r.get(col, "") != "":
                    out.append((i + suf, kind, dict(v=r[col], lo="", hi="", np="", ns="", nt=""),
                                f"{i}, training seed {col[-1]} only [{unit}; {POSTHOC}; reading: {rd}"
                                + residue_note(r[col]) + "]", s["path"]))
            for col, suf in s["counts_extra"].items():
                if v4.count_text(r.get(col, "")) is not None:
                    out.append((i + suf, "count", dict(v=r[col], lo="", hi="", np="", ns="", nt=""),
                                f"{i}: number of donor combinations ({col}) [count; {POSTHOC}]", s["path"]))
    ids = [e[0] for e in out]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    assert not dup, f"duplicate id: {dup[:10]}"
    return out


def status_text(notes: str) -> str:
    return notes if "post hoc" in notes else (POSTHOC + ("; " + notes if notes else ""))


def macros(ents) -> list:
    """[(id, field, text, comment)] in table order (as v4_report_numbers.macros)."""
    res = []
    for id_, kind, raw, com, _ in ents:
        if raw["v"] != "":
            res.append((id_, "v", base.fmt(kind, raw["v"]), com))
        assert (raw["lo"] == "") == (raw["hi"] == ""), id_
        if raw["lo"] != "":
            assert raw["v"] != "", id_
            res.append((id_, "lo", base.fmt(kind, raw["lo"]), com))
            res.append((id_, "hi", base.fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            t = v4.count_text(raw[f])
            if t is not None:
                res.append((id_, f, t, com))
    return res


HEAD = r"""% v4d_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/v4d_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/v4d_report_numbers.py   (self-test: add --check)
% docs/report/v4d_numbers.tex and docs/poster/v4d_numbers.tex are byte-identical.
%SRC%% Status: every number here is POST HOC and EXPLORATORY (docs/plan/PLAN_1223_V4_DIAG.md, after the V4 results were
% seen). The V4 readings do not change: G(Hybrid), I and Delta7 stay not judged. The comment of each id gives its
% status; a quantity marked "described only, no reading" gets no reading word in the text.
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py):
% AUROC levels: points (x 100, 1 decimal); differences: signed points; shares: percent (1 decimal); counts: integers.
% A difference printed $-0.0$ or $+0.0$ is either a small value (VD-PERM comments give it with 2 significant digits)
% or a floating-point residue below 1e-12 that is really 0 (the comment says so); do not read a sign into either.
% Suffixes: -OFF second interval definition of the same row; -S0..-S2 one training seed; -NCOMB donor combinations.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname VfourDiagNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{v4d_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname VfourDiagNumbersLoaded\endcsname{}
"""


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def render(ms) -> str:
    src = "".join(f"% Source: {s['path']} (sha256 {sha(s['path'])})\n" for s in SOURCES
                  if (REPO / s["path"]).exists())
    src += "".join(f"% Not there yet (skipped): {s['path']}\n" for s in SOURCES
                   if not (REPO / s["path"]).exists())
    buf = io.StringIO()
    buf.write(HEAD.replace("%SRC%", src))
    last = None
    for id_, f, text, com in ms:
        c = ""
        if id_ != last:
            c = " % " + re.sub(r"\s+", " ", com).replace("\\", "/")
            last = id_
        buf.write(f"\\VthreeDef{{{id_}}}{{{f}}}{{{text}}}{c}\n")
    buf.write("\\endinput\n")
    return buf.getvalue()


def old_ids() -> set:
    ids = set()
    for p in OLD:
        ids |= {k[0] for k in v4.defined((REPO / p).read_text(encoding="utf-8"))}
    return ids


# ------------------------------------------------------------------------------------------------ replicate table
PERM_CSV = D + "permutations.csv"
PERM_TABLE = "docs/report/v4d_perm_table.tex"
PERM_COND = ["max_cond_a", "max_cond_b_G_hybrid_contains_0", "max_cond_c_I_contains_0",
             "max_cond_d_M4_hyb_minus_bce_contains_0", "max_cond_d_M7_hyb_minus_bce_contains_0"]


RESIDUE = 1e-12  # |raw| below this and not 0: floating-point residue (really 0)


def perm_fmt(kind: str, raw: str) -> str:
    """Cell format of the replicate table, the convention of permutations.md section 5.4 (examination nit of
    v4d_perm_results.md): a residue prints as $0.0^{*}$ (no sign); a value that is not a residue but rounds to 0.0
    at 1 decimal prints with 2 decimals and its sign ($-0.04$); everything else as base.fmt (1 decimal, signed)."""
    assert kind == "diff"
    x = float(raw)
    if x != 0 and abs(x) < RESIDUE:
        return "$0.0^{*}$"
    t = base.fmt(kind, raw)
    if x != 0 and t.strip("$+-") == "0.0":
        t = base.signed_tex(raw, 100, 2)
        assert t.strip("$+-") != "0.00", (raw, "rounds to 0 at 2 decimals; extend the rule")
    return t


PERM_NOTE = ("\\multicolumn{13}{l}{\\footnotesize Points (AUROC $\\times$ 100), rounded once. A value that rounds to "
             "0.0 is shown with 2 decimals; $0.0^{*}$: floating-point residue} \\\\\n"
             "\\multicolumn{13}{l}{\\footnotesize (unrounded value not 0 but below $10^{-12}$ in magnitude, really 0; "
             "its effect on the counts is listed in} \\\\\n"
             "\\multicolumn{13}{l}{\\footnotesize docs/experiments/12\\_v4\\_diagnostics/permutations.md, section 5.7, "
             "in the repository).} \\\\\n")


def perm_cells(r: dict, form) -> list:
    """Cells of one replicate row; form(kind, raw) formats a value ('diff' only here)."""
    yn = {"True": "Y", "False": "N"}
    c = [yn[r[x]] for x in PERM_COND]
    return [r["r"], f"{form('diff', r['max_I_value'])} [{form('diff', r['max_I_lo95'])}, "
                    f"{form('diff', r['max_I_hi95'])}]",
            form("diff", r["max_G-HYB_value"]), form("diff", r["max_G-BCE_value"]), form("diff", r["max_D4_value"]),
            form("diff", r["max_D7_value"]), c[0], c[1], c[2], f"{c[3]}/{c[4]}",
            form("diff", r["last_I_value"]), form("diff", r["mean_I_value"]), form("diff", r["last5_I_value"])]


def perm_table(form=perm_fmt) -> str:
    """docs/report/v4d_perm_table.tex from permutations.csv (None while the table does not exist)."""
    if not (REPO / PERM_CSV).exists():
        return None
    rows = sorted(base.read_csv(PERM_CSV), key=lambda r: int(r["r"]))
    assert int(rows[0]["r"]) == 0 and [int(r["r"]) for r in rows[1:]] == list(range(1, len(rows)))
    k = len(rows) - 1
    head = (f"% v4d_perm_table.tex -- MACHINE-WRITTEN by complementarity/scripts/v4d_report_numbers.py from {PERM_CSV}\n"
            f"% (sha256 {sha(PERM_CSV)}); do not edit by hand. POST HOC, EXPLORATORY (PLAN_1223_V4_DIAG.md section 4.4):\n"
            "% one row per label-permutation replicate; r = 0 is the original E1 permutation, listed apart. Points\n"
            "% (AUROC x 100), rounded once from the unrounded value; [ ] = 95% scene-bootstrap interval of that replicate\n"
            "% (not the distribution over replicates). (a)-(d): conditions of the original control (PLAN_1223_V4.md\n"
            "% section 3.5) on the max intervals of that replicate, Y = holds, N = does not; (d) for M4/M7. Described\n"
            "% only: no reading; the V4 readings (G(Hybrid), I, Delta7 not judged) do not change.\n"
            "% Cells as permutations.md section 5.4: a value that is not 0 but rounds to 0.0 has 2 decimals ($-0.04$);\n"
            "% $0.0^{*}$ = floating-point residue (unrounded value not 0, below 1e-12 in magnitude; really 0, e.g. r = 39,\n"
            "% I under last). The table ends with a note row that says this.\n")
    lines = [head, "\\begin{tabular}{rlrrrrcccclll}\n", "\\toprule\n",
             "& \\multicolumn{9}{c}{max (original metric)} & \\multicolumn{3}{c}{$I$ under} \\\\\n",
             "\\cmidrule(lr){2-10}\\cmidrule(lr){11-13}\n",
             "$r$ & $I$ [95\\% CI] & $G$(Hyb.) & $G(\\lambda{=}0)$ & $\\Delta_4$ & $\\Delta_7$ & (a) & (b) & (c) & (d) "
             "& last & mean & last5 \\\\\n", "\\midrule\n"]
    for r in rows:
        lines.append(" & ".join(perm_cells(r, form)) + " \\\\\n")
        if r["r"] == "0":
            lines.append(f"\\midrule\n\\multicolumn{{13}}{{l}}{{replicates $r = 1..{k}$}} \\\\\n")
    lines.append("\\bottomrule\n" + PERM_NOTE + "\\end{tabular}\n")
    return "".join(lines)


# ------------------------------------------------------------------------------------------------ --check
# Second code path: its own description of the tables (not SOURCES), positional csv.reader, '%.nf' formatting.
IND = {  # path -> (default unit letter or None, [(lo col, hi col, suffix)], [(seed col, suffix)], [(col, suffix)])
    D + "swap_decomposition.csv": ("D", [("lo95_official", "hi95_official", "-OFF")], [], [("combos", "-NCOMB")]),
    D + "aggregation.csv": (None, [], [("seed0", "-S0"), ("seed1", "-S1"), ("seed2", "-S2")], []),
    D + "reap/aggregation.csv": (None, [], [], []),
    D + "reap/perm_folds.csv": ("L", [], [], []),
    D + "permutations/summary_macros.csv": (None, [], [], []),
    D + "init_reference.csv": (None, [], [("seed0", "-S0"), ("seed1", "-S1"), ("seed2", "-S2")], []),
}
IND_UNITS = {"AUROC (0-1)": "L", "difference in AUROC (0-1)": "D", "difference of differences in AUROC (0-1)": "D",
             "share (0-1)": "S", "count": "C", "spread in AUROC (0-1)": "L"}


def independent() -> dict:
    def sg(x, d):
        s = "%.*f" % (d, abs(x))
        if x == 0:
            return s
        return ("-" if x < 0 else "+") + s

    def form(k, s):
        x = float(s)
        if k == "L":
            return "%.1f" % (100 * x)
        if k == "D":
            return "$" + sg(100 * x, 1) + "$"
        if k == "S":
            return "%.1f\\%%" % (100 * x)
        if k == "C":
            assert x == int(x)
            return "{:,}".format(int(x)).replace(",", "{,}")
        raise ValueError(k)

    def cnt(s):
        s = s.strip()
        try:
            x = float(s)
        except ValueError:
            return None
        return "{:,}".format(int(x)).replace(",", "{,}") if x == int(x) and x >= 0 else None

    out = {}
    for path, (dunit, alts, seeds, extra) in IND.items():
        if not (REPO / path).exists():
            continue
        with open(REPO / path, newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            rows = list(rd)
        ix = {h: n for n, h in enumerate(hdr)}
        for x in rows:
            k = IND_UNITS[x[ix["unit"]]] if "unit" in ix and x[ix["unit"]] else dunit
            i = x[ix["id"]]
            for fld, col in (("v", "value"), ("lo", "lo95"), ("hi", "hi95")):
                if x[ix[col]]:
                    out[(i, fld)] = form(k, x[ix[col]])
            cnts = {}
            for fld, col in (("np", "n_pairs"), ("ns", "n_scenes"), ("nt", "n_tasks")):
                if col in ix and cnt(x[ix[col]]) is not None:
                    cnts[fld] = cnt(x[ix[col]])
                    out[(i, fld)] = cnts[fld]
            for lo_c, hi_c, suf in alts:
                if x[ix[lo_c]]:
                    out[(i + suf, "v")] = form(k, x[ix["value"]])
                    out[(i + suf, "lo")] = form(k, x[ix[lo_c]])
                    out[(i + suf, "hi")] = form(k, x[ix[hi_c]])
                    for fld, t in cnts.items():
                        out[(i + suf, fld)] = t
            for col, suf in seeds:
                if col in ix and x[ix[col]]:
                    out[(i + suf, "v")] = form(k, x[ix[col]])
            for col, suf in extra:
                if col in ix and cnt(x[ix[col]]) is not None:
                    out[(i + suf, "v")] = cnt(x[ix[col]])
    return out


def pts_agree(got: dict) -> tuple:
    """Printed v / lo / hi of a level or difference equals value_pts / lo_pts / hi_pts (numerically, sign of zero
    included) where the table has these columns. (n compared, rows)."""
    n = rows = 0
    for s in present():
        for r in base.read_csv(s["path"]):
            if "value_pts" not in r:
                continue
            unit = r.get("unit") or s["unit"]
            if UNIT[unit] not in ("level", "diff"):
                continue
            rows += 1
            for fld, col in (("v", "value_pts"), ("lo", "lo_pts"), ("hi", "hi_pts")):
                if r.get(col, "") == "":
                    continue
                p = float(got[(r["id"], fld)].strip("$"))
                t = float(r[col])
                assert p == t and math.copysign(1, p) == math.copysign(1, t), (r["id"], fld, p, r[col])
                n += 1
    return n, rows


USE_RE = re.compile(r"\\V(ci|lo|hi|np|ns|nt|t)?\{(VD-[^}]*)\}")
FIELDS = {None: ["v"], "t": ["v"], "ci": ["v", "lo", "hi"], "lo": ["lo"], "hi": ["hi"], "np": ["np"],
          "ns": ["ns"], "nt": ["nt"]}


def check() -> int:
    want = render(macros(entries()))
    texts = [(REPO / p).read_bytes() for p in OUTS]
    # (1) current, and the two copies identical
    for p, t in zip(OUTS, texts):
        assert t.decode("utf-8") == want, f"{p} is stale; regenerate"
    assert texts[0] == texts[1], "report and poster copies differ"
    got = v4.defined(want)
    # (2) second code path
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    # (3) printed values equal the *_pts columns
    npts, nrows = pts_agree(got)
    # (4) no collision with the earlier number files
    old = old_ids()
    new_ids = {k[0] for k in got}
    coll = sorted(old & new_ids)
    assert not coll, f"ids defined in both files: {coll[:10]}"
    # (5) VD- ids used in the report and the poster
    msg = []
    for u in USERS:
        txt = (REPO / u).read_text(encoding="utf-8")
        used = USE_RE.findall(txt)
        missing = sorted({(i, f) for m, i in used for f in FIELDS[m or None] if (i, f) not in got})
        assert not missing, f"{u} uses undefined VD- fields: {missing[:10]}"
        msg.append(f"{u}: {len(used)} VD- calls on {len({i for _, i in used})} ids, all defined, "
                   f"inputs v4d_numbers: {chr(92) + 'input{v4d_numbers}' in txt}")
    # (6) the replicate table: current, and every cell equal on the second code path ('%.1f' formatting)
    tab = perm_table()
    tmsg = "replicate table: permutations.csv not there yet"
    if tab is not None:
        assert (REPO / PERM_TABLE).read_text(encoding="utf-8") == tab, f"{PERM_TABLE} is stale; regenerate"

        def form2(kind, raw):
            assert kind == "diff"
            x = 100 * float(raw)
            if x != 0 and abs(x) < 100 * 1e-12:
                return "$0.0^{*}$"
            body = "%.1f" % abs(x)
            if x != 0 and body == "0.0":
                body = "%.2f" % abs(x)
            return "$" + (body if x == 0 else ("-" if x < 0 else "+") + body) + "$"
        assert perm_table(form2) == tab, "replicate table differs on the second code path"
        tmsg = f"{PERM_TABLE} current and equal on the second code path ({tab.count(chr(10))} lines)"
    srcs = [s["path"] for s in present()]
    print(f"--check: {len(got)} macros for {len(new_ids)} ids from {len(srcs)} tables re-derived on a second code "
          f"path, all equal; both files current and byte-identical; {npts} printed values of {nrows} "
          f"level/difference rows with *_pts columns equal value_pts/lo_pts/hi_pts; no id shared with "
          f"{', '.join(OLD)} ({len(old)} ids); " + "; ".join(msg) + "; " + tmsg)
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = macros(entries())
    txt = render(ms)
    coll = sorted(old_ids() & {m[0] for m in ms})
    assert not coll, f"ids defined in both files: {coll[:10]}"
    for p in OUTS:
        (REPO / p).write_text(txt, encoding="utf-8")
    tab = perm_table()
    if tab is not None:
        (REPO / PERM_TABLE).write_text(tab, encoding="utf-8")
        print(f"wrote {PERM_TABLE}")
    npts, nrows = pts_agree(v4.defined(txt))
    print(f"wrote {' and '.join(OUTS)}: {len(ms)} macros for {len({m[0] for m in ms})} ids; {npts} printed values "
          f"of {nrows} level/difference rows equal value_pts/lo_pts/hi_pts")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
