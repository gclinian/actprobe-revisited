#!/usr/bin/env python3
"""LaTeX number macros for the four-question report and poster, part B of the number ledger (RQ3, RQ4, appendix A
of docs/研究報告整理.md and the gated-fusion numbers of the team's handoff). Only quantities that no existing macro
file prints get a macro here; the ledger (docs/experiments/15_four_questions/ledger_B.csv) maps every other number
of that scope to its existing macro.

    python3 -B complementarity/scripts/rqb_report_numbers.py          # write qb_numbers.tex (report + poster copy)
                                                                     # and the poster data file
    python3 -B complementarity/scripts/rqb_report_numbers.py --check  # regenerate in memory and re-derive

Sources (read only; none is changed):
    complementarity/results/04_controls/probe_auroc.csv, probe_differences.csv, label_summary.json, strata_info.json
        object-lift probes of the phase-1 positive control
    complementarity/results/03_rq3_vision/auroc_main.csv          seven input groups M1-M7 (LSTM), c = 13 and 25
    complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv, swap_main_lstm_M7_repeats.csv   visual swap on M7
    complementarity/results/08_second_policy/inventory.json        second-policy (pi0.5) rollout counts
    complementarity/results/gated_fusion/fits.csv, selected.csv    training length of the gated-fusion fits
  and, for the poster data file only:
    audit/results/final_1223_v3/progress/progress_table.csv        RQ3 scores on the progress-matched (NEAR) pairs
    audit/results/final_1223_v3/main_table.csv                     M7 - M4 at mid-episode (N-A-25-wi-M7mM4)
    complementarity/results/gated_fusion/contrasts.csv             GF7 - GF4, GF7 - GF6 (true and permuted labels)
Outputs: docs/report/qb_numbers.tex and docs/poster/qb_numbers.tex (byte-identical; input after v3_numbers.tex,
which defines \\VthreeDef, \\V, \\Vci, \\Vlo, \\Vhi, \\Vnp, \\Vns, \\Vnt) and
docs/experiments/15_four_questions/data/poster_rq3_rq4.csv (unrounded values with their sources).

Ids (all start with QB-); formats, rounding and fields are those of v3_numbers.tex (functions imported from
v3_report_numbers.py, not modified): AUROC levels in points (x 100, 1 decimal), differences signed points, counts
integers with {,}; rounded once, half to even, from the unrounded value of the source.
    QB-LIFT-IMG-POOLED, QB-LIFT-IMG-STRAT, QB-LIFT-PROPLIN-STRAT, QB-LIFT-PROPTC-STRAT   level, v lo hi
    QB-LIFT-IMGmPROPTC-STRAT                                                             difference, v lo hi
    QB-LIFT-CM, QB-LIFT-NSTRATA, QB-LIFT-NSTRATA-USED, QB-LIFT-NCALLS-USED, QB-LIFT-NPOS-USED   counts
    QB-SEVEN-<M1|M2|M3|M5>-C<13|25>   level, v lo hi np ns nt (M4, M6, M7: use N-A-<13|25>-wi-M<4|6|7>)
    QB-SEVEN-NGROUPS, QB-SEVEN-NSEEDS  counts
    QB-SWAP-C25-SWAPPED  level, v only (mean of the 20 swapped AUROCs)   QB-SWAP-NREPEATS, QB-SWAP-C25-NDOWN  counts
    QB-PI05-NEPISODES, QB-PI05-NSCENES, QB-PI05-NREP, QB-PI05-NTASKS, QB-PI05-REPLAN   counts
    QB-GF-TRUE-NFITS, QB-GF-TRUE-NSTOPPED, QB-GF-TRUE-EPRUN-MAX, QB-GF-SEL-N   counts
    QB-GF-<SEL|TRUE>-<GF4|GF6|GF7>-<BESTEP1|EPRUN>-MED   counts: median best epoch counted from 1 (0-based + 1) and
        median number of epochs run, over the selected true-label models (SEL, 15 per group) or over all true-label
        fits (TRUE, 60 per group)

--check: (1) all outputs on disk equal what the generator writes now, and the two .tex copies are equal; (2) every
macro and every poster row is re-derived on a second code path (positional csv.reader, regular expressions on the
json text, '%.1f' formatting, other files where they exist: the no-vision run for M1 and M2, the pi0.5 episode and
cell tables for the counts, auroc_original + delta_point for the swapped level, a sorted-middle median) and
compared; (3) no QB- id is defined in any other docs/report/*_numbers.tex file (collision check) and no id of this
file lacks the prefix. Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import json
import math
import re
import statistics
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)
import v4_report_numbers as v4  # noqa: E402  (count_text, defined; not modified)

REPO = base.REPO
PC = "complementarity/results/04_controls/"
PROBE, PDIFF, LABSUM, STRATA = (PC + "probe_auroc.csv", PC + "probe_differences.csv", PC + "label_summary.json",
                                PC + "strata_info.json")
R3 = "complementarity/results/03_rq3_vision/"
AUROC7, SWAP, SWAPREP = R3 + "auroc_main.csv", R3 + "swap_main_lstm_M7.csv", R3 + "swap_main_lstm_M7_repeats.csv"
AUROC_NOVIS = "complementarity/results/03_rq3_novision/auroc_main.csv"
P5 = "complementarity/results/08_second_policy/"
INV, P5EPI, P5CELLS = P5 + "inventory.json", P5 + "pi05_episodes.csv", P5 + "pi05_cells.csv"
GF = "complementarity/results/gated_fusion/"
GFFITS, GFSEL, GFCON = GF + "fits.csv", GF + "selected.csv", GF + "contrasts.csv"
PROG = "audit/results/final_1223_v3/progress/progress_table.csv"
MAINT = "audit/results/final_1223_v3/main_table.csv"
SOURCES = [PROBE, PDIFF, LABSUM, STRATA, AUROC7, AUROC_NOVIS, SWAP, SWAPREP, INV, P5EPI, P5CELLS, GFFITS, GFSEL,
           GFCON, PROG, MAINT]
OUTS = ["docs/report/qb_numbers.tex", "docs/poster/qb_numbers.tex"]
POSTER = "docs/experiments/15_four_questions/data/poster_rq3_rq4.csv"
PREFIX = "QB-"
# Training rule of the gated-fusion fits (docs/plan/PLAN_GATED_FUSION.md; main.tex, gated-fusion appendix):
# at most 100 epochs, patience 10 on the validation BCE, best epoch counted from 0 in fits.csv.
MAX_EPOCHS, PATIENCE = 100, 10
STRAT = "within (task, call) strata"

ST_GATE = ("phase-1 positive control; the pre-registered gate is this pooled value >= 80 (passed); not a failure "
           "prediction")
ST_STRAT = ("phase-1 positive control, stratified value reported with the gate (not the gate; exploratory column 0 "
            "of probe_auroc.csv); population: calls of the 155 (task, call) strata with both classes")
ST_HGB = ("exploratory, added after the independent review of the positive control (post hoc; exploratory column 1 "
          "of probe_auroc.csv); different classifier type than the image probe")
ST_SEVEN = ("phase-1 level of an input group (pre-registered study; levels are secondary and get no reading of "
            "their own; only M7 - M6 at c = 13 is primary); mean of 3 training seeds")
ST_SWAP = "pre-registered secondary of phase 1 (auxiliary); the 20 repeats share models and pairs (not independent)"
ST_P5 = "descriptive count of the second-policy data (exploratory follow-up of the phase-2 addendum)"
ST_GF = ("exploratory supplement added after the freeze (PLAN_GATED_FUSION.md, run gf25_v1); training description "
         "only, no reading")


def jload(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def one(rows, what, **kv):
    rs = [r for r in rows if all(r[k] == v for k, v in kv.items())]
    assert len(rs) == 1, (what, kv, len(rs))
    return rs[0]


def all_equal(vals, what):
    vals = list(vals)
    assert vals and all(v == vals[0] for v in vals), (what, vals)
    return vals[0]


def int_text(x) -> str:
    """Integral number (int, float or Decimal) as a plain integer string for base.fmt('count')."""
    d = Decimal(str(x))
    assert d == d.to_integral_value(), (x, "not an integer")
    return str(int(d))


E = dict(v="", lo="", hi="", np="", ns="", nt="")


def entries() -> list:
    """[(id, kind, raw fields, comment)] in output order. Raw fields are the unrounded source strings."""
    out = []
    # ---------------------------------------------------------------- object-lift probes (positive control)
    probe = base.read_csv(PROBE)
    for i, row, kind, what, st in (
            ("QB-LIFT-IMG-POOLED", "image", "pooled", "linear probe on the image features (agent + wrist DINOv3, "
             "3,072 values), pooled over calls", ST_GATE),
            ("QB-LIFT-IMG-STRAT", "image", STRAT, "linear probe on the image features, within strata of equal task "
             "and call index", ST_STRAT),
            ("QB-LIFT-PROPLIN-STRAT", "proprio", STRAT, "linear probe on proprioception (call_state, 8 values), "
             "within strata of equal task and call index", ST_STRAT),
            ("QB-LIFT-PROPTC-STRAT", "proprio_tc_hgb", STRAT, "non-linear probe (HistGradientBoosting) on "
             "proprioception + task id + call index, within strata of equal task and call index", ST_HGB)):
        r = one(probe, PROBE, row=row, kind=kind)
        com = (f"AUROC of the object-lift label (a tracked object >= 2 cm above its rest height), {what}; "
               f"{PROBE} row={row}, kind={kind}, columns auroc/lo95/hi95; unrounded {r['auroc']} "
               f"[{r['lo95']}, {r['hi95']}] [AUROC (0-1); {st}]")
        out.append((i, "level", dict(E, v=r["auroc"], lo=r["lo95"], hi=r["hi95"]), com))
    r = one(base.read_csv(PDIFF), PDIFF, row="image|strat - proprio_tc_hgb|strat")
    out.append(("QB-LIFT-IMGmPROPTC-STRAT", "diff", dict(E, v=r["auroc"], lo=r["lo95"], hi=r["hi95"]),
                f"image probe minus non-linear proprioception probe, within strata, same resamples; {PDIFF} "
                f"row=image|strat - proprio_tc_hgb|strat, columns auroc/lo95/hi95; unrounded {r['auroc']} "
                f"[{r['lo95']}, {r['hi95']}] [difference in AUROC (0-1); {ST_HGB}]"))
    ls, si = jload(LABSUM), jload(STRATA)
    cm = Decimal(str(ls["definition"]["lift_m"])) * 100
    for i, val, what in (
            ("QB-LIFT-CM", cm, f"lift threshold in cm ({LABSUM} definition.lift_m = {ls['definition']['lift_m']} m)"),
            ("QB-LIFT-NSTRATA", si["n_strata"], f"(task, call) strata ({STRATA} n_strata)"),
            ("QB-LIFT-NSTRATA-USED", si["n_strata_used"], f"strata with both classes ({STRATA} n_strata_used)"),
            ("QB-LIFT-NCALLS-USED", si["rows_in_used"], f"calls in the used strata ({STRATA} rows_in_used)"),
            ("QB-LIFT-NPOS-USED", si["pos_in_used"], f"positive calls in the used strata ({STRATA} pos_in_used)")):
        out.append((i, "count", dict(E, v=int_text(val)), f"{what} [count; {ST_STRAT.split(';')[0]}]"))
    # ---------------------------------------------------------------- seven input groups (appendix A)
    lstm = [r for r in base.read_csv(AUROC7) if r["probe"] == "lstm"]
    for g in ("M1", "M2", "M3", "M5"):
        for c in ("13", "25"):
            r = one(lstm, AUROC7, group=g, c=c)
            com = (f"same-scene AUROC of {g} (LSTM, mean of {r['n_seeds']} seeds), c = {c} ({int(c) * 10} steps); "
                   f"{AUROC7} probe=lstm, group={g}, c={c}, columns point/init_lo/init_hi; unrounded {r['point']} "
                   f"[{r['init_lo']}, {r['init_hi']}] [AUROC (0-1); {ST_SEVEN}]")
            out.append((f"QB-SEVEN-{g}-C{c}", "level", dict(v=r["point"], lo=r["init_lo"], hi=r["init_hi"],
                                                            np=r["n_pairs"], ns=r["n_cells"], nt=r["n_tasks"]), com))
    groups = sorted({r["group"] for r in lstm})
    assert groups == [f"M{k}" for k in range(1, 8)], groups
    out.append(("QB-SEVEN-NGROUPS", "count", dict(E, v=str(len(groups))),
                f"input groups M1-M7 ({AUROC7}, probe=lstm, distinct group) [count; {ST_SEVEN.split(';')[0]}]"))
    out.append(("QB-SEVEN-NSEEDS", "count", dict(E, v=all_equal([r["n_seeds"] for r in lstm], "n_seeds")),
                f"training seeds per LSTM level ({AUROC7} n_seeds, equal in all LSTM rows) [count]"))
    # ---------------------------------------------------------------- visual swap on M7
    sw = one(base.read_csv(SWAP), SWAP, c="25")
    rep = [r for r in base.read_csv(SWAPREP) if r["c"] == "25"]
    assert len(rep) == int(sw["n_repeats"]), (len(rep), sw["n_repeats"])
    swapped = math.fsum(float(r["auroc_swapped"]) for r in rep) / len(rep)
    out.append(("QB-SWAP-C25-SWAPPED", "level", dict(E, v=repr(swapped)),
                f"same-scene AUROC of M7 at c = 25 after the visual swap, mean over the {len(rep)} repeats; {SWAPREP} "
                f"c=25, column auroc_swapped, mean; unrounded {swapped!r} (original {sw['auroc_original']}, "
                f"difference {sw['delta_point']} = N-G-swap-25) [AUROC (0-1); {ST_SWAP}]"))
    out.append(("QB-SWAP-NREPEATS", "count", dict(E, v=sw["n_repeats"]),
                f"swap repeats ({SWAP} c=25, n_repeats) [count; {ST_SWAP}]"))
    out.append(("QB-SWAP-C25-NDOWN", "count", dict(E, v=sw["n_repeats_delta_below_0"]),
                f"repeats with a negative change at c = 25 ({SWAP} c=25, n_repeats_delta_below_0) [count; "
                f"{ST_SWAP}]"))
    # ---------------------------------------------------------------- second policy pi0.5
    inv = jload(INV)
    ep, chk = inv["episodes"], inv["per_episode_checks"]
    reps = list(ep["replicates_per_scene"])
    assert len(reps) == 1 and ep["replicates_per_scene"][reps[0]] == ep["n_scenes"], ep["replicates_per_scene"]
    assert len(chk["replan"]) == 1, chk["replan"]
    for i, val, what in (("QB-PI05-NEPISODES", ep["n"], "episodes.n"), ("QB-PI05-NSCENES", ep["n_scenes"],
                         "episodes.n_scenes"), ("QB-PI05-NREP", reps[0], "episodes.replicates_per_scene (one key)"),
                         ("QB-PI05-NTASKS", ep["n_tasks"], "episodes.n_tasks"),
                         ("QB-PI05-REPLAN", chk["replan"][0], "per_episode_checks.replan (environment steps per "
                                                               "policy call)")):
        out.append((i, "count", dict(E, v=int_text(val)), f"pi0.5 rollouts: {INV} {what} [count; {ST_P5}]"))
    # ---------------------------------------------------------------- gated fusion: training length
    fits = [r for r in base.read_csv(GFFITS) if r["labels"] == "true"]
    sel = [r for r in base.read_csv(GFSEL) if r["labels"] == "true"]
    stopped = [r for r in fits if int(r["epochs_run"]) == int(r["best_epoch"]) + 1 + PATIENCE
               and int(r["epochs_run"]) < MAX_EPOCHS]
    for i, val, what in (
            ("QB-GF-TRUE-NFITS", len(fits), f"true-label fits ({GFFITS} labels=true, rows)"),
            ("QB-GF-TRUE-NSTOPPED", len(stopped), f"true-label fits stopped early by the patience rule "
             f"(epochs_run = best_epoch + 1 + {PATIENCE} < {MAX_EPOCHS}; {GFFITS})"),
            ("QB-GF-TRUE-EPRUN-MAX", max(int(r["epochs_run"]) for r in fits), f"largest epochs_run over the "
             f"true-label fits ({GFFITS}; limit {MAX_EPOCHS})"),
            ("QB-GF-SEL-N", len(sel), f"selected true-label models ({GFSEL} labels=true, rows)")):
        out.append((i, "count", dict(E, v=int_text(val)), f"{what} [count; {ST_GF}]"))
    for g in ("GF4", "GF6", "GF7"):
        for pop, rows, label in (("SEL", sel, f"selected true-label models of {g} ({GFSEL})"),
                                 ("TRUE", fits, f"true-label fits of {g} ({GFFITS})")):
            rs = [r for r in rows if r["group"] == g]
            b1 = statistics.median(int(r["best_epoch"]) + 1 for r in rs)
            er = statistics.median(int(r["epochs_run"]) for r in rs)
            out.append((f"QB-GF-{pop}-{g}-BESTEP1-MED", "count", dict(E, v=int_text(b1)),
                        f"median best epoch counted from 1 (best_epoch + 1) over the {len(rs)} {label}; unrounded {b1} "
                        f"[count; {ST_GF}]"))
            out.append((f"QB-GF-{pop}-{g}-EPRUN-MED", "count", dict(E, v=int_text(er)),
                        f"median epochs run (epochs_run) over the {len(rs)} {label}; unrounded {er} [count; {ST_GF}]"))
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


HEAD = r"""% qb_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/rqb_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/rqb_report_numbers.py   (self-test: add --check)
% docs/report/qb_numbers.tex and docs/poster/qb_numbers.tex are byte-identical.
%SRC%% Part B of the number ledger of the four-question report (docs/experiments/15_four_questions/ledger_B.csv):
% only quantities that no other macro file prints. The comment of each id names its source row, column,
% unrounded value and status. No new analysis: every value is read from an existing result table.
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py):
% AUROC levels: points (x 100, 1 decimal); differences: signed points; counts: integers.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname QbNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{qb_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname QbNumbersLoaded\endcsname{}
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


# ------------------------------------------------------------------------------------------------ poster data
POSTER_COLS = ["panel", "row", "label", "quantity", "unit", "estimate", "ci_lo", "ci_hi", "n_pairs", "n_scenes",
               "n_tasks", "status", "reading", "macro_id", "macro_file", "source_file", "source_key",
               "source_columns"]


def poster_rows() -> list:
    prog = base.read_csv(PROG)
    mt = base.read_csv(MAINT)
    con = base.read_csv(GFCON)
    rows = []
    for k, (pid, label) in enumerate((("PG-b-c25-MOTION-NEAR", "Total path length (less = riskier)"),
                                      ("PG-b-c25-MOTIONL5-NEAR", "Recent motion, last five call intervals"),
                                      ("PG-b-c25-ACTPROBE-NEAR", "ActProbe")), 1):
        r = one(prog, PROG, id=pid)
        rows.append(dict(panel="RQ3", row=f"RQ3-{k}", label=label, quantity=r["quantity"], unit=r["unit"],
                         estimate=r["value"], ci_lo=r["lo95"], ci_hi=r["hi95"], n_pairs=r["n_pairs"],
                         n_scenes=r["n_scenes"], n_tasks=r["n_tasks"], status=r["status"],
                         reading="level; chance = 0.5; no interval for differences between these scores",
                         macro_id=pid, macro_file="docs/report/v3_progress_numbers.tex", source_file=PROG,
                         source_key=f"id={pid}", source_columns="value,lo95,hi95,n_pairs,n_scenes,n_tasks"))
    r = one(mt, MAINT, id="N-A-25-wi-M7mM4")
    rows.append(dict(panel="RQ4", row="RQ4-1", label="M7 - M4, mid-episode (250 steps)", quantity=r["quantity"],
                     unit=r["unit"], estimate=r["value"], ci_lo=r["lo95"], ci_hi=r["hi95"], n_pairs=r["n_pairs"],
                     n_scenes=r["n_scenes"], n_tasks=r["n_tasks"], status=r["status"],
                     reading="cannot be distinguished from zero", macro_id="N-A-25-wi-M7mM4",
                     macro_file="docs/report/v3_numbers.tex", source_file=MAINT, source_key="id=N-A-25-wi-M7mM4",
                     source_columns="value,lo95,hi95,n_pairs,n_scenes,n_tasks"))
    gfst = "exploratory supplement added after the freeze (PLAN_GATED_FUSION.md, run gf25_v1)"
    for k, (cid, lab, label, mid, rd) in enumerate((
            ("C2", "true", "GF7 - GF4 (gated fusion, 250 steps)", "GF-C2-TRUE",
             "cannot be distinguished from zero (exploratory comparison)"),
            ("C1", "true", "GF7 - GF6 (gated fusion, 250 steps)", "GF-C1-TRUE",
             "above zero (main comparison of the supplement); never shown without GF7 - GF4 and the permuted row"),
            ("C1", "perm", "GF7 - GF6, permuted labels (control)", "GF-C1-PERM",
             "control row, no reading; nothing is subtracted from the true-label value")), 2):
        r = one(con, GFCON, id=cid, labels=lab)
        rows.append(dict(panel="RQ4", row=f"RQ4-{k}", label=label, quantity=f"{r['contrast']} ({r['role']}), "
                         f"{lab} labels; difference in same-scene AUROC", unit="difference in AUROC (0-1)",
                         estimate=r["estimate"], ci_lo=r["ci_lo"], ci_hi=r["ci_hi"], n_pairs=r["n_pairs"],
                         n_scenes=r["n_cells"], n_tasks=r["n_tasks"], status=gfst, reading=rd, macro_id=mid,
                         macro_file="docs/report/gf_numbers.tex", source_file=GFCON,
                         source_key=f"id={cid}; labels={lab}",
                         source_columns="estimate,ci_lo,ci_hi,n_pairs,n_cells,n_tasks"))
    return rows


def poster_text(rows) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=POSTER_COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def other_ids() -> dict:
    """{id: file} of every other macro file in docs/report (existing ones and any added by other agents)."""
    ids = {}
    for p in sorted((REPO / "docs/report").glob("*_numbers.tex")):
        rel = str(p.relative_to(REPO))
        if rel == OUTS[0]:
            continue
        for k in v4.defined(p.read_text(encoding="utf-8")):
            ids.setdefault(k[0], rel)
    return ids


# ------------------------------------------------------------------------------------------------ --check
def independent() -> dict:
    """Second code path for every macro: positional csv.reader, regular expressions on json text, '%.1f'."""
    def sg(x):
        s = "%.1f" % abs(x)
        return s if x == 0 else ("-" if x < 0 else "+") + s

    def cnt(n):
        return "{:,}".format(int(n)).replace(",", "{,}")

    def table(rel):
        with open(REPO / rel, newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            return {h: n for n, h in enumerate(hdr)}, list(rd)

    def jnum(rel, key):
        txt = (REPO / rel).read_text(encoding="utf-8")
        m = re.findall(r'"%s"\s*:\s*([-0-9.eE]+)' % re.escape(key), txt)
        assert len(m) == 1, (rel, key, m)
        return m[0]

    def med(vals):
        v = sorted(vals)
        n = len(v)
        return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2

    out = {}
    ix, rows = table(PROBE)
    for name, row, kind in (("QB-LIFT-IMG-POOLED", "image", "pooled"), ("QB-LIFT-IMG-STRAT", "image", STRAT),
                            ("QB-LIFT-PROPLIN-STRAT", "proprio", STRAT),
                            ("QB-LIFT-PROPTC-STRAT", "proprio_tc_hgb", STRAT)):
        x = [x for x in rows if x[ix["row"]] == row and x[ix["kind"]] == kind]
        assert len(x) == 1
        for fld, col in (("v", "auroc"), ("lo", "lo95"), ("hi", "hi95")):
            out[(name, fld)] = "%.1f" % (100 * float(x[0][ix[col]]))
    ix, rows = table(PDIFF)
    x = [x for x in rows if x[ix["row"]] == "image|strat - proprio_tc_hgb|strat"]
    assert len(x) == 1
    for fld, col in (("v", "auroc"), ("lo", "lo95"), ("hi", "hi95")):
        out[("QB-LIFT-IMGmPROPTC-STRAT", fld)] = "$" + sg(100 * float(x[0][ix[col]])) + "$"
    out[("QB-LIFT-CM", "v")] = cnt(round(float(jnum(LABSUM, "lift_m")) * 100))
    for name, key in (("QB-LIFT-NSTRATA", "n_strata"), ("QB-LIFT-NSTRATA-USED", "n_strata_used"),
                      ("QB-LIFT-NCALLS-USED", "rows_in_used"), ("QB-LIFT-NPOS-USED", "pos_in_used")):
        out[(name, "v")] = cnt(jnum(STRATA, key))
    # seven groups: M1, M2 from the no-vision run (same models, second file); M3, M5 from the vision run
    for rel, gs in ((AUROC_NOVIS, ("M1", "M2")), (AUROC7, ("M3", "M5"))):
        ix, rows = table(rel)
        for g in gs:
            for c in ("13", "25"):
                x = [x for x in rows if x[ix["probe"]] == "lstm" and x[ix["group"]] == g and x[ix["c"]] == c]
                assert len(x) == 1, (rel, g, c)
                name = f"QB-SEVEN-{g}-C{c}"
                for fld, col in (("v", "point"), ("lo", "init_lo"), ("hi", "init_hi")):
                    out[(name, fld)] = "%.1f" % (100 * float(x[0][ix[col]]))
                for fld, col in (("np", "n_pairs"), ("ns", "n_cells"), ("nt", "n_tasks")):
                    out[(name, fld)] = cnt(x[0][ix[col]])
    ix, rows = table(AUROC7)
    lst = [x for x in rows if x[ix["probe"]] == "lstm"]
    out[("QB-SEVEN-NGROUPS", "v")] = cnt(len({x[ix["group"]] for x in lst}))
    ns = {x[ix["n_seeds"]] for x in lst}
    assert len(ns) == 1
    out[("QB-SEVEN-NSEEDS", "v")] = cnt(ns.pop())
    ix, rows = table(SWAP)
    x = [x for x in rows if x[ix["c"]] == "25"][0]
    out[("QB-SWAP-C25-SWAPPED", "v")] = "%.1f" % (100 * (float(x[ix["auroc_original"]]) + float(x[ix["delta_point"]])))
    ixr, rr = table(SWAPREP)
    r25 = [y for y in rr if y[ixr["c"]] == "25"]
    out[("QB-SWAP-NREPEATS", "v")] = cnt(len(r25))
    out[("QB-SWAP-C25-NDOWN", "v")] = cnt(sum(1 for y in r25 if float(y[ixr["delta_point"]]) < 0))
    dmean = math.fsum(float(y[ixr["delta_point"]]) for y in r25) / len(r25)
    assert abs(dmean - float(x[ix["delta_point"]])) < 1e-12, (dmean, x[ix["delta_point"]])
    ix, rows = table(P5EPI)
    out[("QB-PI05-NEPISODES", "v")] = cnt(len(rows))
    out[("QB-PI05-NTASKS", "v")] = cnt(len({x[ix["task_id"]] for x in rows}))
    rp = {x[ix["replan"]] for x in rows}
    assert len(rp) == 1
    out[("QB-PI05-REPLAN", "v")] = cnt(rp.pop())
    ixc, cells = table(P5CELLS)
    out[("QB-PI05-NSCENES", "v")] = cnt(len({(x[ixc["task_id"]], x[ixc["init"]]) for x in cells}))
    nr = {x[ixc["n_rep"]] for x in cells}
    assert len(nr) == 1
    out[("QB-PI05-NREP", "v")] = cnt(nr.pop())
    ix, rows = table(GFFITS)
    tr = [x for x in rows if x[ix["labels"]] == "true"]
    out[("QB-GF-TRUE-NFITS", "v")] = cnt(len(tr))
    out[("QB-GF-TRUE-NSTOPPED", "v")] = cnt(sum(1 for x in tr if int(x[ix["epochs_run"]]) - int(x[ix["best_epoch"]])
                                                == PATIENCE + 1 and int(x[ix["epochs_run"]]) < MAX_EPOCHS))
    out[("QB-GF-TRUE-EPRUN-MAX", "v")] = cnt(max(int(x[ix["epochs_run"]]) for x in tr))
    ixs, srows = table(GFSEL)
    st = [x for x in srows if x[ixs["labels"]] == "true"]
    out[("QB-GF-SEL-N", "v")] = cnt(len(st))
    # selected models also from fits.csv (selected = 1), checked against selected.csv
    tsel = [x for x in tr if x[ix["selected"]] == "1"]
    assert sorted(x[ix["id"]] for x in tsel) == sorted(x[ixs["id"]] for x in st)
    for g in ("GF4", "GF6", "GF7"):
        for pop, rr2, ii in (("SEL", tsel, ix), ("TRUE", tr, ix)):
            rs = [x for x in rr2 if x[ii["group"]] == g]
            b = med([int(x[ii["best_epoch"]]) for x in rs]) + 1
            e = med([int(x[ii["epochs_run"]]) for x in rs])
            assert b == int(b) and e == int(e), (g, pop, b, e)
            out[(f"QB-GF-{pop}-{g}-BESTEP1-MED", "v")] = cnt(b)
            out[(f"QB-GF-{pop}-{g}-EPRUN-MED", "v")] = cnt(e)
    return out


def independent_poster() -> list:
    """Poster rows again, from positional readers; compared field by field with poster_rows()."""
    def table(rel):
        with open(REPO / rel, newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            return {h: n for n, h in enumerate(hdr)}, list(rd)
    res = []
    ix, rows = table(PROG)
    for pid in ("PG-b-c25-MOTION-NEAR", "PG-b-c25-MOTIONL5-NEAR", "PG-b-c25-ACTPROBE-NEAR"):
        x = [x for x in rows if x[0] == pid][0]
        res.append(tuple(x[ix[c]] for c in ("value", "lo95", "hi95", "n_pairs", "n_scenes", "n_tasks")))
    ix, rows = table(MAINT)
    x = [x for x in rows if x[0] == "N-A-25-wi-M7mM4"][0]
    res.append(tuple(x[ix[c]] for c in ("value", "lo95", "hi95", "n_pairs", "n_scenes", "n_tasks")))
    ix, rows = table(GFCON)
    for cid, lab in (("C2", "true"), ("C1", "true"), ("C1", "perm")):
        x = [x for x in rows if x[0] == cid and x[1] == lab][0]
        res.append(tuple(x[ix[c]] for c in ("estimate", "ci_lo", "ci_hi", "n_pairs", "n_cells", "n_tasks")))
    return res


def check() -> int:
    want = render(macros(entries()))
    texts = [(REPO / p).read_bytes() for p in OUTS]
    for p, t in zip(OUTS, texts):
        assert t.decode("utf-8") == want, f"{p} is stale; regenerate"
    assert texts[0] == texts[1], "report and poster copies differ"
    prow = poster_rows()
    assert (REPO / POSTER).read_text(encoding="utf-8") == poster_text(prow), f"{POSTER} is stale; regenerate"
    got = v4.defined(want)
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    ip = independent_poster()
    mine = [tuple(r[c] for c in ("estimate", "ci_lo", "ci_hi", "n_pairs", "n_scenes", "n_tasks")) for r in prow]
    assert ip == mine, (ip, mine)
    # the poster rows equal the macros the report prints for them
    allm = {}
    for p in sorted((REPO / "docs/report").glob("*_numbers.tex")):
        allm.update(v4.defined(p.read_text(encoding="utf-8")))
    for r in prow:
        kind = "diff" if r["unit"].startswith("difference") else "level"
        for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
            assert allm[(r["macro_id"], fld)] == base.fmt(kind, r[col]), (r["macro_id"], fld)
        assert allm[(r["macro_id"], "np")] == v4.count_text(r["n_pairs"]), r["macro_id"]
    others = other_ids()
    new_ids = {k[0] for k in got}
    coll = sorted(new_ids & set(others))
    assert not coll, f"ids defined in another macro file: {[(i, others[i]) for i in coll[:10]]}"
    foreign = sorted(i for i in others if i.startswith(PREFIX))
    assert not foreign, f"another file defines {PREFIX} ids: {foreign[:10]}"
    assert all(i.startswith(PREFIX) for i in new_ids)
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; "
          f"{len(prow)} poster rows re-derived and equal to the report macros; both .tex files and {POSTER} current "
          f"and the .tex copies byte-identical; no id shared with the {len(others)} ids of the other "
          f"docs/report/*_numbers.tex files")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = macros(entries())
    txt = render(ms)
    coll = sorted(set(other_ids()) & {m[0] for m in ms})
    assert not coll, f"ids defined in another macro file: {coll[:10]}"
    for p in OUTS:
        (REPO / p).write_text(txt, encoding="utf-8")
    (REPO / POSTER).parent.mkdir(parents=True, exist_ok=True)
    (REPO / POSTER).write_text(poster_text(poster_rows()), encoding="utf-8")
    print(f"wrote {' and '.join(OUTS)}: {len(ms)} macros for {len({m[0] for m in ms})} ids; wrote {POSTER}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
