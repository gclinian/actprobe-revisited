#!/usr/bin/env python3
"""LaTeX number macros for the section-10 additions of the v3 report (not pre-specified, descriptive).

    python3 -B complementarity/scripts/v3_progress_numbers.py          # write docs/report/v3_progress_numbers.tex
    python3 -B complementarity/scripts/v3_progress_numbers.py --check  # regenerate in memory and compare

Input (every row, nothing else):
    audit/results/final_1223_v3/progress/progress_table.csv    ids as they are (all start with PG-)
Output:
    docs/report/v3_progress_numbers.tex    (the report only; the poster is not changed)

The file contains only \\VthreeDef{id}{field}{value} lines, with the same fields (v, lo, hi, np, ns, nt) and the
same formats and rounding as docs/report/v3_numbers.tex gives to rows of main_table.csv: the formatting, rounding
and macro-building functions are imported from v3_report_numbers.py, which is not modified. The file must be
input after v3_numbers.tex (which defines \\VthreeDef, \\V, \\Vci, ...); it stops the build with an error otherwise.
An id used in main.tex that is defined in neither file stops the build, as before (\\PackageError of \\VthreeGet).

--check: (1) the file on disk equals what the generator writes now (from the table's current sha256);
(2) every macro is re-derived on a second code path (positional csv.reader, '%.nf' formatting, its own unit
table) and compared; (3) no id collides with an id of docs/report/v3_numbers.tex; (4) every PG- id that
docs/report/main.tex uses with a field is defined; (5) docs/report/v3_numbers.tex and docs/poster/v3_numbers.tex
are byte-identical (their sha256 is printed).
Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting, rounding and macro building; not modified)

REPO = base.REPO
TABLE = "audit/results/final_1223_v3/progress/progress_table.csv"
OUT = "docs/report/v3_progress_numbers.tex"
V3 = "docs/report/v3_numbers.tex"
V3_POSTER = "docs/poster/v3_numbers.tex"
MAIN_TEX = "docs/report/main.tex"
PREFIX = "PG-"


def entries() -> list:
    """[(id, kind, raw fields, comment)] for every row of progress_table.csv, as base.entries() does for
    main_table.csv (same unit table, same fields, same comment)."""
    out = []
    for r in base.read_csv(TABLE):
        assert r["id"].startswith(PREFIX), r["id"]
        kind = base.MAIN_UNIT[r["unit"]]
        out.append((r["id"], kind, dict(v=r["value"], lo=r["lo95"], hi=r["hi95"], np=r["n_pairs"],
                                        ns=r["n_scenes"], nt=r["n_tasks"]),
                    f"{r['quantity']} [{r['unit']}; {r['status']}]"))
    ids = [e[0] for e in out]
    assert len(ids) == len(set(ids)), "duplicate id"
    return out


HEAD = r"""% v3_progress_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/v3_progress_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/v3_progress_numbers.py   (self-test: add --check)
% Source: audit/results/final_1223_v3/progress/progress_table.csv (sha256 %TAB%)
% Status of every row: not pre-specified; proposed after the v3 results were seen; descriptive (v3 plan, Sec. 10).
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py).
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname VthreeProgressNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{v3_progress_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname VthreeProgressNumbersLoaded\endcsname{}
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
        raise ValueError(k)

    units = {"AUROC (0-1)": "L", "difference in AUROC (0-1)": "D", "count": "C", "absolute difference": "E",
             "standardised distance": "X", "difference in standardised distance": "XD"}
    out = {}
    for x in rows:
        k = units[x[ix["unit"]]]
        i = x[ix["id"]]
        for fld, col in (("v", "value"), ("lo", "lo95"), ("hi", "hi95")):
            if x[ix[col]]:
                out[(i, fld)] = form(k, x[ix[col]])
        for fld, col in (("np", "n_pairs"), ("ns", "n_scenes"), ("nt", "n_tasks")):
            s = x[ix[col]].strip()
            if s.isdigit():
                out[(i, fld)] = "{:,}".format(int(s)).replace(",", "{,}")
    return out


USE_RE = re.compile(r"\\V(ci|lo|hi|np|ns|nt)?\{(PG-[^}]*)\}")
FIELDS = {None: ["v"], "ci": ["v", "lo", "hi"], "lo": ["lo"], "hi": ["hi"], "np": ["np"], "ns": ["ns"],
          "nt": ["nt"]}


def check() -> int:
    text = (REPO / OUT).read_text(encoding="utf-8")
    # (1) current
    assert text == render(base.macros(entries())), f"{OUT} is stale; regenerate"
    got = defined(text)
    # (2) second code path
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    # (3) no collision with v3_numbers.tex
    v3 = (REPO / V3).read_text(encoding="utf-8")
    old_ids = {k[0] for k in defined(v3)}
    new_ids = {k[0] for k in got}
    coll = sorted(old_ids & new_ids)
    assert not coll, f"ids defined in both files: {coll[:10]}"
    # (4) every PG- id used in main.tex is defined with the field the macro needs
    used = USE_RE.findall((REPO / MAIN_TEX).read_text(encoding="utf-8"))
    missing = sorted({(i, f) for m, i in used for f in FIELDS[m or None] if (i, f) not in got})
    assert not missing, f"main.tex uses undefined PG- fields: {missing[:10]}"
    # (5) the two copies of v3_numbers.tex are identical
    h1, h2 = sha(V3), sha(V3_POSTER)
    assert h1 == h2, "docs/report/v3_numbers.tex and docs/poster/v3_numbers.tex differ"
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; file "
          f"current; no id shared with {V3} ({len(old_ids)} ids); main.tex uses {len(used)} PG- macro calls on "
          f"{len({i for _, i in used})} ids, all defined; v3_numbers.tex report = poster, sha256 {h1}")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = base.macros(entries())
    txt = render(ms)
    v3_ids = {k[0] for k in defined((REPO / V3).read_text(encoding="utf-8"))}
    coll = sorted(v3_ids & {m[0] for m in ms})
    assert not coll, f"ids defined in both files: {coll[:10]}"
    (REPO / OUT).write_text(txt, encoding="utf-8")
    print(f"wrote {OUT}: {len(ms)} macros for {len({m[0] for m in ms})} ids (table sha256 {sha(TABLE)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
