#!/usr/bin/env python3
"""LaTeX number macros for the V4 results (docs/plan/PLAN_1223_V4.md), generated from the formal V4 table.

    python3 -B complementarity/scripts/v4_report_numbers.py          # write docs/report/v4_numbers.tex
    python3 -B complementarity/scripts/v4_report_numbers.py --check  # regenerate in memory and re-derive

Input (every row, nothing else):
    audit/results/final_1223_v4/v4_table.csv     ids as they are (all start with V4-); built by v4_summary.py
Output:
    docs/report/v4_numbers.tex                   (input it after v3_numbers.tex; it stops the build otherwise)

The file contains only \\VthreeDef{id}{field}{value} lines, so \\V{id}, \\Vci{id}, \\Vlo{id}, \\Vhi{id}, \\Vnp{id},
\\Vns{id}, \\Vnt{id} of docs/report/v3_numbers.tex work for V4 ids, with an unknown id stopping the build as before.
Formats and rounding are those of v3_numbers.tex: the formatting functions are imported from v3_report_numbers.py,
which is not modified. Rounding once, half to even, from the unrounded value (the CSV text):
    AUROC level                          points (x 100), 1 decimal, no sign            70.4
    difference (and difference of        points (x 100), 1 decimal, explicit sign,     $+1.0$, $-2.1$, $-0.0$
      differences) in AUROC              math mode; a value rounding to 0 keeps the sign of its raw value
    share (0-1)                          percent, 1 decimal                            1.3\\%
    count (n_pairs, n_scenes, n_tasks)   integer with thousands separator {,}          815
Counts in v4_table.csv are written as "815.0" (pandas floats); they are accepted only when integral.

The comment on the first line of each id gives the quantity, unit, status and the FORMAL reading of v4_table.csv
(e.g. "not judged (label-permutation control, ...)"), followed by the status phrase of the note column ("formal:
interpretable", "descriptive", "listed only", ...), so that a writer sees the formal status next to the value.

--check: (1) the file on disk equals what the generator writes now (from the table's current sha256);
(2) every macro is re-derived on a second code path (positional csv.reader, '%.nf' formatting, its own unit
table) and compared; (3) every printed v / lo / hi of an AUROC level or difference equals the value_pts / lo_pts /
hi_pts column of v4_table.csv (after removing $ and a leading +); (4) no id collides with an id of
docs/report/v3_numbers.tex or docs/report/v3_progress_numbers.tex; (5) every V4- id that docs/report/main.tex
uses with a field is defined (when main.tex inputs this file).
Check (5) reads the report itself, docs/report/main.tex. Until 2026-12-20 the three-stage report was the draft
docs/report/main_v4.tex and the check read that file; the draft then replaced main.tex and was removed.
Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)

REPO = base.REPO
TABLE = "audit/results/final_1223_v4/v4_table.csv"
OUT = "docs/report/v4_numbers.tex"
V3 = "docs/report/v3_numbers.tex"
V3P = "docs/report/v3_progress_numbers.tex"
MAIN_TEX = "docs/report/main.tex"
PREFIX = "V4-"

UNIT = {"AUROC (0-1)": "level", "difference in AUROC (0-1)": "diff",
        "difference of differences in AUROC (0-1)": "diff", "share (0-1)": "share", "count": "count"}


def count_text(raw: str):
    """Integer text with thousands separator for an integral count cell ('815' or '815.0'); None if empty or not
    integral."""
    s = raw.strip()
    if not s:
        return None
    try:
        d = Decimal(s)
    except Exception:
        return None
    if d != d.to_integral_value() or d < 0:
        return None
    return base.thousands(int(d))


# Formal-status phrases that v4_summary.py writes into the note column; the first one found is repeated in the
# comment, so that a writer sees, e.g., "listed only" next to an interval word of a row that is not read.
STATUS_TAGS = ("formal status: interpretable", "descriptive (no permutation control)",
               "listed only (reading table not applied)", "listed only (Bernoulli diagnosis",
               "control of section 3.5; the interval word describes the control",
               # E2 (plan 4.3; phrases written by v4_summary.py)
               "whole-method comparison; no no-vision variant", "described only (leak check", "described only",
               "reference (stored)")


def status_tag(note: str) -> str:
    for t in STATUS_TAGS:
        if t in note:
            shown = {"formal status: interpretable": "interpretable",
                     "listed only (Bernoulli diagnosis": "listed only (Bernoulli diagnosis only when (a) fails)",
                     "whole-method comparison; no no-vision variant": "whole-method comparison; no no-vision "
                     "variant; not attributable to vision or to a single factor (plan 4.3)",
                     "described only (leak check": "described only (leak check of plan 4.3)"}
            return "; formal: " + shown.get(t, t)
    return ""


def entries() -> list:
    """[(id, kind, raw fields, comment)] for every row of v4_table.csv."""
    out = []
    for r in base.read_csv(TABLE):
        assert r["id"].startswith(PREFIX), r["id"]
        kind = UNIT[r["unit"]]
        rd = r["reading"] or "no reading"
        out.append((r["id"], kind, dict(v=r["value"], lo=r["lo95"], hi=r["hi95"], np=r["n_pairs"],
                                        ns=r["n_scenes"], nt=r["n_tasks"]),
                    f"{r['quantity']} [{r['unit']}; {r['status']}; reading: {rd}{status_tag(r['note'])}]"))
    ids = [e[0] for e in out]
    assert len(ids) == len(set(ids)), "duplicate id"
    return out


def macros(ents) -> list:
    """[(id, field, text, comment)] in table order (as base.macros, with integral float counts accepted)."""
    res = []
    for id_, kind, raw, com in ents:
        if raw["v"] != "":
            res.append((id_, "v", base.fmt(kind, raw["v"]), com))
        assert (raw["lo"] == "") == (raw["hi"] == ""), id_
        if raw["lo"] != "":
            assert raw["v"] != "", id_
            res.append((id_, "lo", base.fmt(kind, raw["lo"]), com))
            res.append((id_, "hi", base.fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            t = count_text(raw[f])
            if t is not None:
                res.append((id_, f, t, com))
    return res


HEAD = r"""% v4_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/v4_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/v4_summary.py && python3 -B complementarity/scripts/v4_report_numbers.py
%             (self-test: add --check to each)
% Source: audit/results/final_1223_v4/v4_table.csv (sha256 %TAB%)
% Status: exploratory (V4, fixed in docs/plan/PLAN_1223_V4.md before any V4 number). The comment of each id gives
% the formal reading of v4_table.csv; a quantity marked "not judged" gets no reading word in the text.
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py):
% AUROC levels: points (x 100, 1 decimal); differences: signed points; shares: percent (1 decimal); counts: integers.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname VfourNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{v4_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname VfourNumbersLoaded\endcsname{}
"""


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def render(ms) -> str:
    buf = io.StringIO()
    buf.write(HEAD.replace("%TAB%", sha(TABLE)))
    last = None
    for id_, f, text, com in ms:
        c = ""
        if id_ != last:
            c = " % " + re.sub(r"\s+", " ", com).replace("\\", "/")
            last = id_
        buf.write(f"\\VthreeDef{{{id_}}}{{{f}}}{{{text}}}{c}\n")
    buf.write("\\endinput\n")
    return buf.getvalue()


def defined(text: str) -> dict:
    got = {}
    for line in text.splitlines():
        m = re.match(r"\\VthreeDef\{([^}]*)\}\{([a-z]+)\}\{(.*?)\}(?: % .*)?$", line)
        if m:
            key = (m.group(1), m.group(2))
            assert key not in got, key
            got[key] = m.group(3)
    return got


def independent() -> dict:
    """Second code path: positional csv.reader, '%.nf' formatting, its own unit table. {(id, field): text}."""
    with open(REPO / TABLE, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        rows = list(rd)
    ix = {h: n for n, h in enumerate(hdr)}

    def sg(x, d):
        s = "%.*f" % (d, abs(x))
        return s if x == 0 else ("-" if x < 0 else "+") + s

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

    units = {"AUROC (0-1)": "L", "difference in AUROC (0-1)": "D", "difference of differences in AUROC (0-1)": "D",
             "share (0-1)": "S", "count": "C"}
    out = {}
    for x in rows:
        k = units[x[ix["unit"]]]
        i = x[ix["id"]]
        for fld, col in (("v", "value"), ("lo", "lo95"), ("hi", "hi95")):
            if x[ix[col]]:
                out[(i, fld)] = form(k, x[ix[col]])
        for fld, col in (("np", "n_pairs"), ("ns", "n_scenes"), ("nt", "n_tasks")):
            s = x[ix[col]].strip()
            if s and float(s) == int(float(s)):
                out[(i, fld)] = "{:,}".format(int(float(s))).replace(",", "{,}")
    return out


def pts_agree() -> tuple:
    """Every printed v / lo / hi of a level or difference equals value_pts / lo_pts / hi_pts. (n compared, rows)."""
    got = defined(render(macros(entries())))
    n = 0
    rows = 0
    for r in base.read_csv(TABLE):
        if UNIT[r["unit"]] not in ("level", "diff"):
            continue
        rows += 1
        for fld, col in (("v", "value_pts"), ("lo", "lo_pts"), ("hi", "hi_pts")):
            if r[col] == "":
                continue
            printed = got[(r["id"], fld)].strip("$").lstrip("+")
            assert printed == r[col], (r["id"], fld, printed, r[col])
            n += 1
    return n, rows


USE_RE = re.compile(r"\\V(ci|lo|hi|np|ns|nt)?\{(V4-[^}]*)\}")
FIELDS = {None: ["v"], "ci": ["v", "lo", "hi"], "lo": ["lo"], "hi": ["hi"], "np": ["np"], "ns": ["ns"],
          "nt": ["nt"]}


def check() -> int:
    text = (REPO / OUT).read_text(encoding="utf-8")
    # (1) current
    assert text == render(macros(entries())), f"{OUT} is stale; regenerate"
    got = defined(text)
    # (2) second code path
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    # (3) printed values equal the *_pts columns
    npts, nrows = pts_agree()
    # (4) no collision with the v3 files
    old_ids = {k[0] for k in defined((REPO / V3).read_text(encoding="utf-8"))}
    old_ids |= {k[0] for k in defined((REPO / V3P).read_text(encoding="utf-8"))}
    new_ids = {k[0] for k in got}
    coll = sorted(old_ids & new_ids)
    assert not coll, f"ids defined in both files: {coll[:10]}"
    # (5) V4- ids used in main.tex
    main = (REPO / MAIN_TEX).read_text(encoding="utf-8")
    used = USE_RE.findall(main)
    missing = sorted({(i, f) for m, i in used for f in FIELDS[m or None] if (i, f) not in got})
    assert not missing, f"main.tex uses undefined V4- fields: {missing[:10]}"
    inputs = "\\input{v4_numbers}" in main
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; file "
          f"current; {npts} printed values of {nrows} level/difference rows equal value_pts/lo_pts/hi_pts; no id "
          f"shared with {V3} or {V3P} ({len(old_ids)} ids); {MAIN_TEX} uses {len(used)} V4- macro calls on "
          f"{len({i for _, i in used})} ids, all defined; main.tex inputs v4_numbers: {inputs}; "
          f"table sha256 {sha(TABLE)}")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = macros(entries())
    txt = render(ms)
    old = {k[0] for k in defined((REPO / V3).read_text(encoding="utf-8"))}
    old |= {k[0] for k in defined((REPO / V3P).read_text(encoding="utf-8"))}
    coll = sorted(old & {m[0] for m in ms})
    assert not coll, f"ids defined in both files: {coll[:10]}"
    (REPO / OUT).write_text(txt, encoding="utf-8")
    npts, nrows = pts_agree()
    print(f"wrote {OUT}: {len(ms)} macros for {len({m[0] for m in ms})} ids (table sha256 {sha(TABLE)}); "
          f"{npts} printed values of {nrows} level/difference rows equal value_pts/lo_pts/hi_pts")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
