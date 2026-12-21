#!/usr/bin/env python3
"""LaTeX number macros for the gated-fusion supplement (docs/plan/PLAN_GATED_FUSION.md; an exploratory supplement
added after the freeze of new experiments on 21 December 2026), generated from the result tables of its single
formal evaluation (run gf25_v1).

    python3 -B complementarity/scripts/gf_report_numbers.py          # write docs/report/gf_numbers.tex + poster copy
    python3 -B complementarity/scripts/gf_report_numbers.py --check  # regenerate in memory and re-derive

Sources (all in complementarity/results/gated_fusion/; read only):
    metrics.csv     same-scene AUROC of GF4, GF6, GF7 under true, perm and bern labels; phase-1 M4, M6, M7
    contrasts.csv   C1-C3 under true, perm and bern labels; D1-D5 (true labels, descriptive only)
    checks.json     pairs, unit tests, pre-checks, gate changes, parameter counts, phase-1 reproduction, train time
    manifest.json   counts of fits and selected models
    fits.csv, selected.csv  fits per label scheme; gate summaries of the selected true-label models
Outputs (byte-identical): docs/report/gf_numbers.tex, docs/poster/gf_numbers.tex. Input them after v3_numbers.tex
(e.g. right after \\input{v4d_numbers}); the file stops the build otherwise.

Ids and what each command prints (macros of v3_numbers.tex; \\Vt of the poster also works):
    GF-<TRUE|PERM|BERN>-<GF4|GF6|GF7>   level, metrics.csv source gf
    GF-P1-<M4|M6|M7>                    level, metrics.csv source phase1 (stored phase-1 scores; descriptive only)
        \\V{id}   point value, AUROC x 100, 1 decimal                       e.g. \\V{GF-TRUE-GF7} -> 68.6
        \\Vci{id} point value and the 95% interval                           e.g. 68.6 [63.9, 73.0]
        \\Vlo{id}, \\Vhi{id}  interval ends                                    e.g. \\Vlo{GF-PERM-GF7} -> 47.0
        \\Vnp{id}, \\Vns{id}, \\Vnt{id}  pairs, scenes, tasks (n_pairs, n_cells, n_tasks)   815, 151, 10
        <id>-S0, -S1, -S2: \\V only, one training seed (columns seed0..seed2)
    GF-<C1|C2|C3>-<TRUE|PERM|BERN>      difference, contrasts.csv rows C1-C3 (C1 = GF7 - GF6 main; C2 = GF7 - GF4,
                                        C3 = GF6 - GF4 exploratory; PERM and BERN rows are controls)
    GF-<D1|D2|D3|D4|D5>                 difference, contrasts.csv rows D1-D5 (descriptive only, no reading)
        \\V{id}   signed points, 1 decimal, math mode                        e.g. \\V{GF-C1-TRUE} -> $+4.8$
        \\Vci{id}, \\Vlo{id}, \\Vhi{id}, \\Vnp{id}, \\Vns{id}, \\Vnt{id} as above   e.g. $+4.8$ [$+0.4$, $+8.7$]
    Counts, \\V only (integers with {,}):
        GF-N-FITS (manifest counts.fits)  GF-N-FITS-PER-LABELS (fits.csv rows per label scheme, all equal)
        GF-N-SELECTED (manifest counts.selected)  GF-N-MODELS-PER-CELL (checks oof_coverage n_models, all equal)
        GF-N-PAIRS, GF-N-SCENES, GF-N-TASKS (checks pairs)  GF-N-PARAMS (checks counts.n_params_by_group, all equal)
        GF-N-UNITTESTS (unit_tests.json expected_tests)  GF-N-PRECHECK (precheck.json checks)
        GF-N-GATECHANGED (checks counts.gate_changed_true, fits per group with both gates changed, all equal)
    GF-TRAIN-MIN   \\V: summed training time of the fits in minutes, 1 decimal (checks train_time_s_total / 60)
    GF-P1-REPRO-MAXDIFF  \\V: largest absolute difference of the phase-1 reproduction, scientific ($1.1\\times10^{-16}$)
    GF-GATE-<GF6|GF7>-<G0|GT>-<MEANMIN|MEANMAX>  \\V: smallest / largest per-model mean gate value on the valid
        validation calls over the selected true-label models (selected.csv), 3 decimals, 0-1 scale (not points)

Formats and rounding are those of v3_numbers.tex (functions imported from v3_report_numbers.py, not modified):
rounded once, half to even, from the unrounded value in the CSV; a difference that rounds to 0 keeps the sign of its
raw value. Every macro is part of an exploratory supplement added after the freeze; the comment of each id repeats
its status and reading. Readings (C1-C3 under true labels only): plan section 7, unrounded values.

--check: (1) both files on disk equal what the generator writes now and each other; (2) every macro is re-derived
on a second code path (positional csv.reader, json, '%.nf' formatting, counts recounted from fits.csv, selected.csv
and unit_tests.json instead of the manifest) and compared; (3) the control conditions and reading words of C1-C3
are recomputed from the unrounded perm levels and differences (plan section 7) and equal those of contrasts.csv;
(4) no id collides with an id of v3_numbers.tex, v3_progress_numbers.tex, v4_numbers.tex or v4d_numbers.tex;
(5) every GF- id that docs/report/main.tex or docs/poster/poster.tex uses with a field is defined.
Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)
import v4_report_numbers as v4  # noqa: E402  (defined; not modified)

REPO = base.REPO
R = "complementarity/results/gated_fusion/"
METRICS = R + "metrics.csv"
CONTRASTS = R + "contrasts.csv"
CHECKS = R + "checks.json"
MANIFEST = R + "manifest.json"
FITS = R + "fits.csv"
SELECTED = R + "selected.csv"
UNITTESTS = R + "unit_tests.json"
PRECHECK = R + "precheck.json"
SOURCES = [METRICS, CONTRASTS, CHECKS, MANIFEST, FITS, SELECTED, UNITTESTS, PRECHECK]
OUTS = ["docs/report/gf_numbers.tex", "docs/poster/gf_numbers.tex"]
OLD = ["docs/report/v3_numbers.tex", "docs/report/v3_progress_numbers.tex", "docs/report/v4_numbers.tex",
       "docs/report/v4d_numbers.tex"]
USERS = ["docs/report/main.tex", "docs/poster/poster.tex"]
PREFIX = "GF-"
STATUS = "exploratory supplement added after the freeze (PLAN_GATED_FUSION.md, run gf25_v1)"
LABELS = ["true", "perm", "bern"]
GROUPS = ["GF4", "GF6", "GF7"]


def jload(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def all_equal(vals, what):
    vals = list(vals)
    assert vals and all(v == vals[0] for v in vals), (what, vals)
    return vals[0]


def entries() -> list:
    """[(id, kind, raw fields, comment)] in output order."""
    out = []
    empty = dict(v="", lo="", hi="", np="", ns="", nt="")
    for r in base.read_csv(METRICS):
        if r["source"] == "gf":
            i = f"GF-{r['labels'].upper()}-{r['group']}"
            role = {"estimate": "true labels", "control": f"{r['labels']} labels, control"}[r["role"]]
            com = (f"same-scene AUROC of {r['group']} (gated fusion, c = 25, max over calls 0..24, mean of 3 seeds), "
                   f"{role} [AUROC (0-1); {STATUS}; levels get no reading of their own]")
        else:
            assert r["source"] == "phase1" and r["role"] == "descriptive", r
            i = f"GF-P1-{r['group']}"
            com = (f"same-scene AUROC of the phase-1 monitor {r['group']} (stored scores) on the same pairs, reference "
                   f"[AUROC (0-1); descriptive only, no label control; listed with the {STATUS}]")
        out.append((i, "level", dict(v=r["estimate"], lo=r["ci_lo"], hi=r["ci_hi"], np=r["n_pairs"],
                                     ns=r["n_cells"], nt=r["n_tasks"]), com))
        for s in ("0", "1", "2"):
            st = STATUS if r["source"] == "gf" else "phase-1 reference, descriptive only"
            out.append((f"{i}-S{s}", "level", dict(empty, v=r["seed" + s]),
                        f"{i}, training seed {s} only [AUROC (0-1); {st}; no reading]"))
    for r in base.read_csv(CONTRASTS):
        if r["id"].startswith("C"):
            i = f"GF-{r['id']}-{r['labels'].upper()}"
            if r["labels"] == "true":
                ctl = (f"perm control: level condition {r['level_ok']}, difference condition {r['diff_ok']}, "
                       f"passed {r['control_pass']}")
                rd = f"reading: {r['reading_en']} ({r['reading_zh']})"
                if r["reading_en"] == "higher":
                    rd += ", write 'above zero'"
                elif r["reading_en"] == "lower":
                    rd += ", write 'below zero'"
                elif r["reading_en"] == "cannot be distinguished":
                    rd += ", write 'cannot be distinguished from zero'"
                com = f"{r['contrast']} ({r['role']}), true labels [difference in AUROC (0-1); {STATUS}; {ctl}; {rd}]"
            else:
                com = (f"{r['contrast']} under {r['labels']} labels, control row [difference in AUROC (0-1); "
                       f"{STATUS}; reading: none (control)]")
        else:
            i = f"GF-{r['id']}"
            com = (f"{r['contrast']}, true labels [difference in AUROC (0-1); {STATUS}; descriptive only, no reading "
                   f"word; {r['note']}]")
        out.append((i, "diff", dict(v=r["estimate"], lo=r["ci_lo"], hi=r["ci_hi"], np=r["n_pairs"],
                                    ns=r["n_cells"], nt=r["n_tasks"]), com))
    ck, mf = jload(CHECKS), jload(MANIFEST)
    fits = base.read_csv(FITS)
    per_lab = all_equal([sum(1 for f in fits if f["labels"] == lab) for lab in LABELS], "fits per labels")
    n_models = all_equal([v["n_models"] for v in ck["oof_coverage"].values()], "models per cell")
    n_params = all_equal([x for v in ck["counts"]["n_params_by_group"].values() for x in v], "n_params")
    gate_chg = all_equal([x for v in ck["counts"]["gate_changed_true"].values() for x in v.values()], "gates")
    counts = [
        ("GF-N-FITS", mf["counts"]["fits"], "fits of the formal run (true, perm, bern)"),
        ("GF-N-FITS-PER-LABELS", per_lab, "fits per label scheme (3 groups x 5 folds x 3 seeds x 4 settings)"),
        ("GF-N-SELECTED", mf["counts"]["selected"], "selected models (lowest validation BCE per labels, group, "
                                                    "fold, seed)"),
        ("GF-N-MODELS-PER-CELL", n_models, "selected models per labels and group (5 folds x 3 seeds)"),
        ("GF-N-PAIRS", ck["pairs"]["n_pairs"], "same-scene test pairs at c = 25"),
        ("GF-N-SCENES", ck["pairs"]["n_scenes"], "scenes of the test pairs"),
        ("GF-N-TASKS", ck["pairs"]["n_tasks"], "tasks of the test pairs"),
        ("GF-N-PARAMS", n_params, "parameters of each GF4, GF6, GF7 model (same shapes in all three groups)"),
        ("GF-N-UNITTESTS", len(jload(UNITTESTS)["expected_tests"]), "unit tests of the training side (all passed)"),
        ("GF-N-PRECHECK", len(jload(PRECHECK)["checks"]), "data checks before training (all passed)"),
        ("GF-N-GATECHANGED", gate_chg, "GF6 and GF7 fits per group in which both gates changed in training"),
    ]
    for i, n, what in counts:
        out.append((i, "count", dict(empty, v=str(n)), f"{what} [count; {STATUS}]"))
    out.append(("GF-TRAIN-MIN", "ms", dict(empty, v=repr(ck["train_time_s_total"] / 60)),
                f"summed training time of all fits, minutes [{STATUS}]"))
    md = max(v["max_abs_diff"] for v in ck["phase1_reproduction"]["rows"].values())
    out.append(("GF-P1-REPRO-MAXDIFF", "sci", dict(empty, v=repr(md)),
                f"largest absolute difference of the recomputed phase-1 M4, M6, M7 rows from official_table.csv "
                f"[0-1 scale; {STATUS}]"))
    sel = [r for r in base.read_csv(SELECTED) if r["labels"] == "true"]
    for g in ("GF6", "GF7"):
        for gate, col in (("G0", "g0_mean"), ("GT", "gt_mean")):
            vals = [r[col] for r in sel if r["group"] == g]
            assert len(vals) == 15 and all(vals), (g, gate)
            for suf, pick in (("MEANMIN", min), ("MEANMAX", max)):
                v = pick(vals, key=float)
                out.append((f"GF-GATE-{g}-{gate}-{suf}", "dist", dict(empty, v=v),
                            f"{'smallest' if pick is min else 'largest'} per-model mean of gate {gate.lower()} on "
                            f"the valid validation calls, {g}, selected true-label models [0-1 scale; {STATUS}; "
                            f"a training check, not evidence of image importance]"))
    ids = [e[0] for e in out]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    assert not dup, f"duplicate id: {dup}"
    assert all(x.startswith(PREFIX) for x in ids)
    return out


def macros(ents) -> list:
    res = []
    for id_, kind, raw, com in ents:
        res.append((id_, "v", base.fmt(kind, raw["v"]), com))
        assert (raw["lo"] == "") == (raw["hi"] == ""), id_
        if raw["lo"] != "":
            res.append((id_, "lo", base.fmt(kind, raw["lo"]), com))
            res.append((id_, "hi", base.fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            t = v4.count_text(raw[f])
            if t is not None:
                res.append((id_, f, t, com))
    return res


HEAD = r"""% gf_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/gf_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/gf_report_numbers.py   (self-test: add --check)
% docs/report/gf_numbers.tex and docs/poster/gf_numbers.tex are byte-identical.
%SRC%% Status: every number here belongs to the gated-fusion supplement, an EXPLORATORY SUPPLEMENT ADDED AFTER THE FREEZE
% (docs/plan/PLAN_GATED_FUSION.md). It enters no earlier conclusion; the V4 readings (G(Hybrid), I, Delta7 not
% judged) do not change. Only C1, C2, C3 under true labels have a reading (plan section 7); D1-D5 and the phase-1
% rows (GF-P1-) are descriptive only; perm and bern rows are controls.
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py):
% AUROC levels: points (x 100, 1 decimal); differences: signed points; counts: integers; gate means: 0-1, 3 decimals.
% Suffixes: -S0..-S2 one training seed.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname GfNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{gf_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname GfNumbersLoaded\endcsname{}
"""


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def render(ms) -> str:
    src = "".join(f"% Source: {p} (sha256 {sha(p)})\n" for p in SOURCES)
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


# ------------------------------------------------------------------------------------------------ --check
def independent() -> dict:
    """Second code path: positional csv.reader, json, '%.nf' formatting; counts recounted from the row files."""
    def sg(x, d):
        s = "%.*f" % (d, abs(x))
        return s if x == 0 else ("-" if x < 0 else "+") + s

    def cnt(n):
        return "{:,}".format(int(n)).replace(",", "{,}")

    def table(rel):
        with open(REPO / rel, newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            rows = list(rd)
        return {h: n for n, h in enumerate(hdr)}, rows

    out = {}
    ix, rows = table(METRICS)
    for x in rows:
        name = ("GF-P1-" if x[ix["source"]] == "phase1" else "GF-" + x[ix["labels"]].upper() + "-") + x[ix["group"]]
        for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
            out[(name, fld)] = "%.1f" % (100 * float(x[ix[col]]))
        for fld, col in (("np", "n_pairs"), ("ns", "n_cells"), ("nt", "n_tasks")):
            out[(name, fld)] = cnt(x[ix[col]])
        for k in range(3):
            out[(name + "-S%d" % k, "v")] = "%.1f" % (100 * float(x[ix["seed%d" % k]]))
    ix, rows = table(CONTRASTS)
    for x in rows:
        cid = x[ix["id"]]
        name = "GF-" + cid + ("-" + x[ix["labels"]].upper() if cid[0] == "C" else "")
        for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
            out[(name, fld)] = "$" + sg(100 * float(x[ix[col]]), 1) + "$"
        for fld, col in (("np", "n_pairs"), ("ns", "n_cells"), ("nt", "n_tasks")):
            out[(name, fld)] = cnt(x[ix[col]])
    ix, rows = table(FITS)
    out[("GF-N-FITS", "v")] = cnt(len(rows))
    per = {}
    for x in rows:
        per[x[ix["labels"]]] = per.get(x[ix["labels"]], 0) + 1
    assert len(set(per.values())) == 1, per
    out[("GF-N-FITS-PER-LABELS", "v")] = cnt(list(per.values())[0])
    assert sum(1 for x in rows if x[ix["selected"]] == "1") == len(table(SELECTED)[1])
    tot = sum(float(x[ix["train_time_s"]]) for x in rows)
    out[("GF-TRAIN-MIN", "v")] = "%.1f" % (tot / 60)
    pars = {x[ix["n_params"]] for x in rows}
    assert len(pars) == 1, pars
    out[("GF-N-PARAMS", "v")] = cnt(pars.pop())
    ix, rows = table(SELECTED)
    out[("GF-N-SELECTED", "v")] = cnt(len(rows))
    cells = {}
    for x in rows:
        cells[(x[ix["labels"]], x[ix["group"]])] = cells.get((x[ix["labels"]], x[ix["group"]]), 0) + 1
    assert len(cells) == 9 and len(set(cells.values())) == 1, cells
    out[("GF-N-MODELS-PER-CELL", "v")] = cnt(list(cells.values())[0])
    for g in ("GF6", "GF7"):
        for gate in ("g0", "gt"):
            m = [float(x[ix[gate + "_mean"]]) for x in rows if x[ix["labels"]] == "true" and x[ix["group"]] == g]
            out[("GF-GATE-%s-%s-MEANMIN" % (g, gate.upper()), "v")] = "%.3f" % min(m)
            out[("GF-GATE-%s-%s-MEANMAX" % (g, gate.upper()), "v")] = "%.3f" % max(m)
    with open(REPO / CHECKS, encoding="utf-8") as f:
        ck = json.load(f)
    for k, col in (("GF-N-PAIRS", "n_pairs"), ("GF-N-SCENES", "n_scenes"), ("GF-N-TASKS", "n_tasks")):
        out[(k, "v")] = cnt(ck["pairs"][col])
    with open(REPO / UNITTESTS, encoding="utf-8") as f:
        ut = json.load(f)
    assert ut["all_passed"] and all(t.get("passed") for t in ut["tests"].values())
    out[("GF-N-UNITTESTS", "v")] = cnt(len(ut["tests"]))
    with open(REPO / PRECHECK, encoding="utf-8") as f:
        pc = json.load(f)
    assert pc["passed"] and all(c["passed"] for c in pc["checks"].values())
    out[("GF-N-PRECHECK", "v")] = cnt(len(pc["checks"]))
    gc = {n for g in ck["counts"]["gate_changed_true"].values() for n in g.values()}
    assert len(gc) == 1, gc
    out[("GF-N-GATECHANGED", "v")] = cnt(gc.pop())
    md = max(abs(r["point"] - r["official_point"]) for r in ck["phase1_reproduction"]["rows"].values())
    md = max([md] + [abs(r[a] - r["official_" + a]) for r in ck["phase1_reproduction"]["rows"].values()
                     for a in ("lo95", "hi95")])
    mant, ex = ("%.1e" % md).split("e")
    out[("GF-P1-REPRO-MAXDIFF", "v")] = "$%s\\times10^{%d}$" % (mant, int(ex))
    return out


def readings() -> list:
    """Plan section 7 recomputed from the unrounded values; compared with contrasts.csv. [(id, reading)]."""
    lev = {(r["labels"], r["group"]): r for r in base.read_csv(METRICS) if r["source"] == "gf"}
    rows = base.read_csv(CONTRASTS)
    perm = {r["id"]: r for r in rows if r["labels"] == "perm"}
    res = []
    for r in rows:
        if r["labels"] != "true" or not r["id"].startswith("C"):
            continue
        x, y = [s.strip() for s in r["contrast"].split(" - ")]
        level_ok = float(lev[("perm", x)]["ci_lo"]) <= 0.5 and float(lev[("perm", y)]["ci_lo"]) <= 0.5
        p = perm[r["id"]]
        assert p["contrast"] == r["contrast"]
        diff_ok = float(p["ci_lo"]) <= 0 <= float(p["ci_hi"])
        if not (level_ok and diff_ok):
            rd = "not judged"
        elif float(r["ci_lo"]) > 0:
            rd = "higher"
        elif float(r["ci_hi"]) < 0:
            rd = "lower"
        else:
            rd = "cannot be distinguished"
        assert str(level_ok) == r["level_ok"] and str(diff_ok) == r["diff_ok"], r["id"]
        assert str(level_ok and diff_ok) == r["control_pass"], r["id"]
        if rd != "not judged":
            assert rd == r["reading_en"], (r["id"], rd, r["reading_en"])
        res.append((r["id"], rd))
    assert [i for i, _ in res] == ["C1", "C2", "C3"], res
    return res


USE_RE = re.compile(r"\\V(ci|lo|hi|np|ns|nt|t)?\{(GF-[^}]*)\}")
FIELDS = {None: ["v"], "t": ["v"], "ci": ["v", "lo", "hi"], "lo": ["lo"], "hi": ["hi"], "np": ["np"],
          "ns": ["ns"], "nt": ["nt"]}


def check() -> int:
    want = render(macros(entries()))
    texts = [(REPO / p).read_bytes() for p in OUTS]
    for p, t in zip(OUTS, texts):
        assert t.decode("utf-8") == want, f"{p} is stale; regenerate"
    assert texts[0] == texts[1], "report and poster copies differ"
    got = v4.defined(want)
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    rds = readings()
    old = old_ids()
    new_ids = {k[0] for k in got}
    coll = sorted(old & new_ids)
    assert not coll, f"ids defined in both files: {coll[:10]}"
    msg = []
    for u in USERS:
        txt = (REPO / u).read_text(encoding="utf-8")
        used = USE_RE.findall(txt)
        missing = sorted({(i, f) for m, i in used for f in FIELDS[m or None] if (i, f) not in got})
        assert not missing, f"{u} uses undefined GF- fields: {missing[:10]}"
        msg.append(f"{u}: {len(used)} GF- calls on {len({i for _, i in used})} ids, all defined, "
                   f"inputs gf_numbers: {chr(92) + 'input{gf_numbers}' in txt}")
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; both "
          f"files current and byte-identical; readings recomputed from the unrounded values (plan section 7) equal "
          f"contrasts.csv: {', '.join(f'{i} {r}' for i, r in rds)}; no id shared with {', '.join(OLD)} "
          f"({len(old)} ids); " + "; ".join(msg))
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
    print(f"wrote {' and '.join(OUTS)}: {len(ms)} macros for {len({m[0] for m in ms})} ids")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
