#!/usr/bin/env python3
"""LaTeX number macros for the v3 report and poster, generated from the two formal results tables.

    python3 -B complementarity/scripts/v3_report_numbers.py          # write the two .tex files
    python3 -B complementarity/scripts/v3_report_numbers.py --check  # re-derive every macro on a second code path

Inputs (every row of both):
    audit/results/final_1223_v3/main_table.csv                         ids as they are (e.g. A-c13-K)
    complementarity/results/09_phase2_summary/official_table.csv       ids with the prefix P2: (e.g. P2:A-25-wi-M7mM4)
Outputs (identical bytes):
    docs/report/v3_numbers.tex, docs/poster/v3_numbers.tex

Macros in the document (all take one id):
    \\V{id}    value                 \\Vlo{id}, \\Vhi{id}   ends of the 95% interval
    \\Vci{id}  value followed by \\ci{lo}{hi} (\\ci is defined by main.tex and poster.tex)
    \\Vnp{id}, \\Vns{id}, \\Vnt{id}   pairs, scenes, tasks (only when the cell is one integer)
An unknown id, or a field the row does not have, stops the LaTeX run with \\PackageError.

Formats (decided by the unit column; official_table.csv also by its quantity column):
    AUROC level                    points (x 100), 1 decimal, no sign                     67.7
    difference in AUROC            points (x 100), 1 decimal, explicit sign, math mode    $+3.4$, $-1.5$
    share / fraction               percent, 1 decimal                                     19.5\\%
    count                          integer, thousands separator {,}                       26{,}062
    standardised distance          3 decimals (not x 100)                                 0.577
    difference in std. distance    3 decimals, explicit sign                              $+0.145$
    absolute difference (checks)   scientific, 1 decimal                                  $8.3\\times10^{-17}$
    phase-2 losses (Brier, nats)   3 decimals (differences signed); ms: 1 decimal
A value that rounds to zero keeps the sign of its raw value ($-0.0$); an exact zero has no sign.
Rounding: once, from the raw CSV string, with decimal.Decimal and ROUND_HALF_EVEN applied to the exact value of
the double float(raw) * scale. This is the rule of the pre-formatted strings in
audit/results/final_1223_v3/summary_values.json (v3_summary.py formats that double with Python's '%.nf'); the
script asserts the equality for every id and every pre-formatted string there.
Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAIN = "audit/results/final_1223_v3/main_table.csv"
OFF = "complementarity/results/09_phase2_summary/official_table.csv"
SUMV = "audit/results/final_1223_v3/summary_values.json"
OUTS = ["docs/report/v3_numbers.tex", "docs/poster/v3_numbers.tex"]
P2 = "P2:"

MAIN_UNIT = {"AUROC (0-1)": "level", "difference in AUROC (0-1)": "diff", "count": "count",
             "share (0-1)": "share", "absolute difference": "sci", "standardised distance": "dist",
             "difference in standardised distance": "distdiff"}


# ------------------------------------------------------------------------------------------------ formatting
def q(raw: str, scale: int, dec: int) -> Decimal:
    """Round once, with the rule of v3_summary.py: the CSV string is read as a binary double (as pandas does),
    multiplied by scale in double arithmetic, and the exact value of that double is rounded half to even by
    decimal.Decimal. (Rounding the exact decimal string instead differs at true ties: 0.1645 -> 0.164 vs 0.165.)"""
    return Decimal(float(raw) * scale).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_EVEN)


def plain(raw: str, scale: int, dec: int) -> str:
    x = q(raw, scale, dec)
    assert x >= 0, (raw, "unsigned format for a negative value")
    return format(abs(x), "f")


def signed_txt(raw: str, scale: int, dec: int) -> str:
    """ASCII signed text: '+3.4', '-1.5', '-0.0' (sign of the raw value kept), '0.0' for an exact zero."""
    d = Decimal(raw)
    body = format(abs(q(raw, scale, dec)), "f")
    return body if d == 0 else ("-" if d < 0 else "+") + body


def signed_tex(raw: str, scale: int, dec: int) -> str:
    return f"${signed_txt(raw, scale, dec)}$"


def thousands(n: int) -> str:
    s = f"{n:,}"
    return s.replace(",", "{,}")


def as_int(raw: str) -> int:
    d = Decimal(raw)
    assert d == d.to_integral_value(), (raw, "count is not an integer")
    return int(d)


def sci_parts(raw: str):
    """(mantissa with 1 decimal, exponent) of the double float(raw), rounded half to even by Decimal."""
    s = format(Decimal(float(raw)), ".1e")
    mant, ex = s.split("e")
    return mant, int(ex)


def sci_tex(raw: str) -> str:
    if Decimal(raw) == 0:
        return "$0$"
    mant, ex = sci_parts(raw)
    return f"${mant}\\times10^{{{ex}}}$"


def fmt(kind: str, raw: str) -> str:
    if kind == "level":
        return plain(raw, 100, 1)
    if kind == "diff":
        return signed_tex(raw, 100, 1)
    if kind == "share":
        return plain(raw, 100, 1) + "\\%"
    if kind == "count":
        return thousands(as_int(raw))
    if kind == "dist":
        return plain(raw, 1, 3)
    if kind == "distdiff":
        return signed_tex(raw, 1, 3)
    if kind == "sci":
        return sci_tex(raw)
    if kind == "ms":
        return plain(raw, 1, 1)
    if kind == "loss":
        return plain(raw, 1, 3)
    if kind == "lossdiff":
        return signed_tex(raw, 1, 3)
    raise ValueError(kind)


def off_kind(r: dict) -> str:
    u, qn = r["unit"], r["quantity"]
    if u == "AUROC 0-1":
        return "level" if qn.startswith("AUROC") else "diff"
    if u in ("count", "count of 15", "epoch"):
        return "count"
    if u == "fraction":
        return "share"
    if u == "probability":
        return "sci"
    if u == "ms":
        return "ms"
    if u in ("Brier score", "log loss (nats)", "BCE (nats)"):
        return "lossdiff" if qn.startswith("difference") else "loss"
    if u == "":
        return "none"
    raise ValueError(f"unknown unit {u!r} in {r['id']}")


INT_RE = re.compile(r"^\d+$")


# ------------------------------------------------------------------------------------------------ reading
def read_csv(rel: str) -> list:
    with open(REPO / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def entries() -> list:
    """[(id, kind, {'v','lo','hi','np','ns','nt'} -> raw string, comment)] for every row of both tables."""
    out = []
    for r in read_csv(MAIN):
        kind = MAIN_UNIT[r["unit"]]
        out.append((r["id"], kind, dict(v=r["value"], lo=r["lo95"], hi=r["hi95"], np=r["n_pairs"],
                                        ns=r["n_scenes"], nt=r["n_tasks"]),
                    f"{r['quantity']} [{r['unit']}; {r['status']}]"))
    for r in read_csv(OFF):
        kind = off_kind(r)
        out.append((P2 + r["id"], kind, dict(v=r["point"], lo=r["lo95"], hi=r["hi95"], np=r["n_pairs"],
                                             ns=r["n_scenes"], nt=r["n_tasks"]),
                    f"{r['monitor_or_score']}; {r['quantity']} [{r['unit'] or 'no unit'}; {r['status']}]"))
    ids = [e[0] for e in out]
    assert len(ids) == len(set(ids)), "duplicate id"
    return out


def macros(ents) -> list:
    """[(id, field, text, comment)] in table order."""
    res = []
    for id_, kind, raw, com in ents:
        if kind != "none":
            if raw["v"] != "":
                res.append((id_, "v", fmt(kind, raw["v"]), com))
            assert (raw["lo"] == "") == (raw["hi"] == ""), id_
            if raw["lo"] != "":
                assert raw["v"] != "", id_
                res.append((id_, "lo", fmt(kind, raw["lo"]), com))
                res.append((id_, "hi", fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            if INT_RE.match(raw[f].strip()):
                res.append((id_, f, thousands(int(raw[f].strip())), com))
    return res


# ------------------------------------------------------------------------------------------------ assertions
def summary_strings(kind: str, raw: dict, dec: int) -> dict:
    """The strings summary_values.json stores, rebuilt with this script's rounding."""
    v, lo, hi = raw["v"], raw["lo"], raw["hi"]
    has = lo != ""
    out = {}
    if kind == "count":
        out["text"] = f"{as_int(v):,}"
    elif kind == "sci":
        mant, ex = sci_parts(v)
        out["text"] = f"{mant}e{ex:+03d}"
    elif kind == "level":
        out["text"] = plain(v, 1, 3) + (f" [{plain(lo, 1, 3)}, {plain(hi, 1, 3)}]" if has else "")
        out["pts"] = plain(v, 100, dec) + (f" [{plain(lo, 100, dec)}, {plain(hi, 100, dec)}]" if has else "")
    elif kind in ("diff", "distdiff"):
        out["text"] = signed_txt(v, 1, 3) + (f" [{signed_txt(lo, 1, 3)}, {signed_txt(hi, 1, 3)}]" if has else "")
        if kind == "diff":
            out["pts"] = signed_txt(v, 100, dec) + (
                f" [{signed_txt(lo, 100, dec)}, {signed_txt(hi, 100, dec)}]" if has else "")
    elif kind in ("dist", "share"):
        out["text"] = plain(v, 1, 3) + (f" [{plain(lo, 1, 3)}, {plain(hi, 1, 3)}]" if has else "")
        if kind == "share":
            out["pct"] = plain(v, 100, 2) + "%" + (f" [{plain(lo, 100, 2)}%, {plain(hi, 100, 2)}%]" if has else "")
    return out


def assert_summary_and_n(ents):
    sv = json.loads((REPO / SUMV).read_text(encoding="utf-8"))["rows"]
    by = {e[0]: e for e in ents}
    main_ids = [r["id"] for r in read_csv(MAIN)]
    assert sorted(sv) == sorted(main_ids), "summary_values.json and main_table.csv list different ids"
    npts = 0
    for id_, fr in sv.items():
        _, kind, raw, _ = by[id_]
        dec = len(fr["pts"].split()[0].split(".")[1]) if "pts" in fr else 1
        mine = summary_strings(kind, raw, dec)
        for key in ("pts", "text", "pct"):
            if key in fr:
                assert mine.get(key) == fr[key], f"{id_} {key}: {mine.get(key)!r} != summary_values {fr[key]!r}"
                npts += key == "pts"
        if "pts" in fr:   # the 1-decimal points of the report agree with the summary's at 1 decimal
            if dec == 1:
                assert fmt(kind, raw["v"]).strip("$") == fr["pts"].split()[0], id_
    # N block: equal to the official_table.csv row named in source_selector
    off = {r["id"]: r for r in read_csv(OFF)}
    nn = 0
    for r in read_csv(MAIN):
        if r["block"].startswith("N"):
            m = re.fullmatch(r"id=(\S+)", r["source_selector"].strip())
            assert m and r["source_file"] == OFF, r["id"]
            o = off[m.group(1)]
            for a, b in (("value", "point"), ("lo95", "lo95"), ("hi95", "hi95"), ("n_pairs", "n_pairs"),
                         ("n_scenes", "n_scenes"), ("n_tasks", "n_tasks")):
                assert r[a] == o[b], f"N row {r['id']} column {a}: {r[a]!r} != official {o['id']} {o[b]!r}"
            assert [x[2] for x in macros([by[r["id"]]])] == [x[2] for x in macros([by[P2 + o["id"]]])], r["id"]
            nn += 1
    # the pre-formatted points of official_table.csv (1 decimal) agree with this rounding
    npo = 0
    for r in read_csv(OFF):
        for a, b in (("point", "point_pts"), ("lo95", "lo_pts"), ("hi95", "hi_pts")):
            if r[b] != "":
                assert Decimal(r[b]) == q(r[a], 100, 1), f"P2:{r['id']} {b}"
                npo += 1
    return npts, nn, npo


# ------------------------------------------------------------------------------------------------ writing
HEAD = r"""% v3_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/v3_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/v3_report_numbers.py   (self-test: add --check)
% Sources: audit/results/final_1223_v3/main_table.csv (sha256 %MAIN%)
%          complementarity/results/09_phase2_summary/official_table.csv (sha256 %OFF%), ids with the prefix P2:
% Use: \V{id} value; \Vlo{id}, \Vhi{id} interval ends; \Vci{id} value then \ci{lo}{hi};
%      \Vnp{id}, \Vns{id}, \Vnt{id} pairs, scenes, tasks. An unknown id stops the build with an error.
% AUROC levels: points (x 100, 1 decimal); differences in AUROC: signed points; shares: percent (1 decimal);
% counts: integers; standardised distances: 3 decimals; residual checks: scientific. Rounded once, half to even.
\ifcsname VthreeNumbersLoaded\endcsname\endinput\fi
\expandafter\def\csname VthreeNumbersLoaded\endcsname{}
\def\VthreeDef#1#2#3{\expandafter\def\csname v3@#2@#1\endcsname{#3}}
\def\VthreeGet#1#2{\ifcsname v3@#1@#2\endcsname\csname v3@#1@#2\endcsname\else
  \PackageError{v3numbers}{Unknown id '\detokenize{#2}' or no field '#1' for it}{The id is not in
  main_table.csv or official_table.csv (prefix P2:), or that row has no such field.}\fi}
\def\V#1{\VthreeGet{v}{#1}}
\def\Vlo#1{\VthreeGet{lo}{#1}}
\def\Vhi#1{\VthreeGet{hi}{#1}}
\def\Vnp#1{\VthreeGet{np}{#1}}
\def\Vns#1{\VthreeGet{ns}{#1}}
\def\Vnt#1{\VthreeGet{nt}{#1}}
\def\Vci#1{\ifcsname v3@lo@#1\endcsname\VthreeGet{v}{#1}\ \ci{\VthreeGet{lo}{#1}}{\VthreeGet{hi}{#1}}\else
  \ifcsname v3@v@#1\endcsname\PackageError{v3numbers}{No interval for id '\detokenize{#1}'}{This row has no
  95\% interval; use \string\V.}\else\PackageError{v3numbers}{Unknown id '\detokenize{#1}'}{The id is not in
  main_table.csv or official_table.csv (prefix P2:).}\fi\fi}
"""


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def render(ms) -> str:
    buf = io.StringIO()
    buf.write(HEAD.replace("%MAIN%", sha(MAIN)).replace("%OFF%", sha(OFF)))
    last = None
    for id_, f, text, com in ms:
        c = ""
        if id_ != last:
            c = " % " + re.sub(r"\s+", " ", com).replace("\\", "/")
            last = id_
        buf.write(f"\\VthreeDef{{{id_}}}{{{f}}}{{{text}}}{c}\n")
    buf.write("\\endinput\n")
    return buf.getvalue()


# ------------------------------------------------------------------------------------------------ --check
def independent(rel_main: str, rel_off: str) -> dict:
    """Second code path: positional csv.reader, float formatting with '%.nf' (half to even on the binary value,
    the rule of v3_summary.py), its own unit table. Returns {(id, field): text}."""
    def rows(rel):
        with open(REPO / rel, newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            return hdr, [x for x in rd]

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
        if k == "X":
            return "%.3f" % x
        if k == "XD":
            return "$" + sg(x, 3) + "$"
        if k == "E":
            if x == 0:
                return "$0$"
            m, e = ("%.1e" % x).split("e")
            return "$%s\\times10^{%d}$" % (m, int(e))
        if k == "MS":
            return "%.1f" % x
        raise ValueError(k)

    out = {}
    unit_m = {"AUROC (0-1)": "L", "difference in AUROC (0-1)": "D", "count": "C", "share (0-1)": "S",
              "absolute difference": "E", "standardised distance": "X", "difference in standardised distance": "XD"}
    for rel, pre in ((rel_main, ""), (rel_off, P2)):
        hdr, rr = rows(rel)
        ix = {h: n for n, h in enumerate(hdr)}
        vcol = "value" if "value" in ix else "point"
        for x in rr:
            unit = x[ix["unit"]]
            qn = x[ix["quantity"]]
            if pre == "":
                k = unit_m[unit]
            elif unit == "AUROC 0-1":
                k = "L" if qn[:5] == "AUROC" else "D"
            elif unit in ("count", "count of 15", "epoch"):
                k = "C"
            elif unit == "fraction":
                k = "S"
            elif unit == "probability":
                k = "E"
            elif unit == "ms":
                k = "MS"
            elif unit in ("Brier score", "log loss (nats)", "BCE (nats)"):
                k = "XD" if qn.split(" ")[0] == "difference" else "X"
            else:
                k = None
            i = pre + x[ix["id"]]
            if k is not None:
                for f, col in (("v", vcol), ("lo", "lo95"), ("hi", "hi95")):
                    if x[ix[col]]:
                        out[(i, f)] = form(k, x[ix[col]])
            for f, col in (("np", "n_pairs"), ("ns", "n_scenes"), ("nt", "n_tasks")):
                s = x[ix[col]].strip()
                if s.isdigit():
                    out[(i, f)] = "{:,}".format(int(s)).replace(",", "{,}")
    return out


def check() -> int:
    texts = [(REPO / p).read_text(encoding="utf-8") for p in OUTS]
    assert texts[0] == texts[1], "report and poster copies differ"
    got = {}
    for line in texts[0].splitlines():
        m = re.match(r"\\VthreeDef\{([^}]*)\}\{([a-z]+)\}\{(.*?)\}(?: % .*)?$", line)
        if m:
            key = (m.group(1), m.group(2))
            assert key not in got, key
            got[key] = m.group(3)
    ref = independent(MAIN, OFF)
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    # the file on disk is what the generator writes now
    assert texts[0] == render(macros(entries())), "v3_numbers.tex is stale; regenerate"
    print(f"--check: {len(got)} macros re-derived on a second code path, all equal; both copies identical "
          f"and current")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ents = entries()
    npts, nn, npo = assert_summary_and_n(ents)
    ms = macros(ents)
    txt = render(ms)
    for p in OUTS:
        (REPO / p).write_text(txt, encoding="utf-8")
    n_ids = len({m[0] for m in ms})
    print(f"wrote {', '.join(OUTS)}: {len(ms)} macros for {n_ids} ids ({len(ents)} rows read); "
          f"{npts} points strings equal summary_values.json; {nn} N rows equal official_table.csv; "
          f"{npo} official *_pts cells equal")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
