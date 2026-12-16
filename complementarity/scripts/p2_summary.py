"""Official results table and summary figures of phase 2 (X4 / P2-sheet), built ONLY from the tracked result tables.

  $COMP_PY -B complementarity/scripts/p2_summary.py [--res complementarity/results] --out <dir> [--fig-out <dir>]

  <out>/official_table.csv          one row per quantity (blocks A-G below), raw 0-1 values and AUROC points (x 100,
                                    one decimal, rounded once from the raw value), interval type, status, reading,
                                    source file, selector and 1-based data row
  <out>/headline.md, tables.md      the same rows as Markdown (headline subset; complete table by block), for the
                                    summary document (numbers are never typed by hand)
  <out>/run_info.json               sha256 of this script and of every source file read
  <fig-out>/fig_p2_pairing.{pdf,png}   SmolVLA, three vision differences by pairing, c = 13 and c = 25 (7 in wide)
  <fig-out>/fig_p2_pairing_poster.{pdf,png}  poster variant of fig_p2_pairing (4.4 in wide, same font sizes in pt,
                                    no title in the figure); asserts that its plotted values equal fig_p2_pairing's
  <fig-out>/fig_p2_policies.{pdf,png}  SmolVLA and pi0.5, three within-scene differences, 130 / 250 env steps (7 in)
  <fig-out>/fig_p2_update.{pdf,png}    one-update monitor: Delta-Update and six related rows (3.3 in wide)
  <out>/fig_p2_*_values.csv         every plotted number (0-1 and points) with source file, selector and row

Blocks: A vision by pairing (06_pairing), B initial-risk check, C mid-episode baseline, D one update (07_one_update),
E label-free motion scores, F second policy pi0.5 (08_second_policy), G phase-1 references (02_rq2, 03_rq3_*).

Everything of phase 2 is EXPLORATORY. Readings are copied from the verified documents / result files (never derived
here); where a document gives the reading in words, the script asserts that it agrees with the interval it describes.

Asserts (the script stops with an error otherwise): every selector matches exactly one row; within-scene plus
cross-scene pair counts equal the same-task counts; every tabulated difference equals its source's own difference row
and that row equals the difference of the source's raw levels (rounded levels are never subtracted); values that
appear in two source files agree; the poster figure draws exactly the values of fig_p2_pairing and no text of it
is clipped or overlaps. PDF metadata carry no date, so a rerun reproduces every output byte for byte.
Needs pandas and matplotlib only (no data disk, no GPU).
Colours: Okabe-Ito (colour-blind safe); identity is never carried by colour alone (marker shape differs as well).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

DELTA = 0.03
TOL = 1e-12          # agreement of the same raw value in two source files (JSON keeps 16 significant digits)

# ----------------------------------------------------------------------------------------------------- vocabulary
S_PRI = "pre-registered primary (phase 1)"
S_SEC = "pre-registered secondary (phase 1)"
S_EXP = "exploratory, fixed in the addendum before its number"
S_NPS = "not pre-specified, descriptive"

INIT = "95% percentile bootstrap, scenes resampled within task, 2,000 resamples ([init])"
SEEDI = "95% t-interval over label/training seeds (mean +/- t*sd/sqrt(n)); test pairs fixed; rough"
NOI = "none"

RM = "running max over calls 0..c-1"
CUR = "current score at call c-1"
RMU = "running max: stale scores of calls 0..c-2 and the branch's score at call c-1"
LRP = "single probability (logistic regression on summaries of calls 0..c-1)"
LR0 = "single probability (L2 logistic regression on call-0 information)"

MON = {"M4": "M4 = A + P", "M6": "M6 = A + P + V0 (second image slot repeats V0)", "M7": "M7 = A + P + V0 + Vt"}
DIFF = {"M6 - M4": "M6 - M4 (initial image): (A + P + V0) minus (A + P)",
        "M7 - M6": "M7 - M6 (continued vision): (A + P + V0 + Vt) minus (A + P + V0)",
        "M7 - M4": "M7 - M4 (total vision): (A + P + V0 + Vt) minus (A + P)"}
U_R = "U stale branch uR (A + P + V0; image slot = V0 at every call)"
U_F = "U fresh branch uF (as uR, image slot = Vt at the scoring call c-1 only)"
U_D = "uF - uR (Delta-Update): fresh minus stale branch of U"
PAIR = {"within": "within-scene", "cross": "cross-scene", "same_task": "same-task",
        "within-scene": "within-scene", "cross-scene": "cross-scene", "same-task": "same-task"}
NA = "not applicable"

# Addendum A8 wording, English vocabulary of the verified file 08_second_policy/p5_contrasts.csv (column wording_A8)
IMPROVES = "improves (95% lower bound > 0)"
LOWER = "lower (95% upper bound < 0)"
CND_LO = "cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more"
CND_HI = "cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded"


def a8(lo: float, hi: float) -> str:
    """Category of addendum A8 for a 95 % interval; used only to ASSERT that a copied reading matches its interval."""
    if lo > 0:
        return IMPROVES
    if hi < 0:
        return LOWER
    return CND_LO if hi < DELTA else CND_HI


# Readings of the LSTM cross-scene / same-task differences as given (in Chinese) by the verified document
# docs/experiments/06_pairing/results.md, section 1.2, table "依 A8 的措辭逐格套用"; within-scene rows are read from
# 08_second_policy/side_by_side.csv (column smolvla_wording), which gives the same document's wording in English.
READ_A = {(13, "cross-scene", "M6 - M4"): LOWER, (13, "cross-scene", "M7 - M6"): CND_HI,
          (13, "cross-scene", "M7 - M4"): LOWER, (13, "same-task", "M6 - M4"): LOWER,
          (13, "same-task", "M7 - M6"): CND_HI, (13, "same-task", "M7 - M4"): LOWER,
          (25, "cross-scene", "M6 - M4"): LOWER, (25, "cross-scene", "M7 - M6"): IMPROVES,
          (25, "cross-scene", "M7 - M4"): LOWER, (25, "same-task", "M6 - M4"): LOWER,
          (25, "same-task", "M7 - M6"): IMPROVES, (25, "same-task", "M7 - M4"): LOWER}
# D (06_pairing/results.md section 2): no D clearly positive; c = 13 wholly below 0; c = 25 contains 0, upper < delta;
# restricted D: intervals contain 0. LR (section 1 summary and section 2): every LR difference and D contains 0.
NOT_POS = "D not clearly positive (A8: 95% lower bound not above 0)"
READ_D = {(13, "D"): NOT_POS + "; " + LOWER, (25, "D"): NOT_POS + "; " + CND_LO,
          (13, "Dr"): NOT_POS + "; interval contains 0", (25, "Dr"): NOT_POS + "; interval contains 0"}
READ_LR = "direction check only; interval contains 0"
# Initial-risk differences (06_pairing/results.md section 3): (2)-(1) cannot be distinguished; (3)-(2), (3)-(1) worse
READ_B = {"2-1": "cannot be distinguished (interval contains 0)",
          "3-2": "worse: loss higher with V0 (interval wholly above 0)",
          "3-1": "worse: loss higher (interval wholly above 0)"}
NOT_INTERP = "not interpreted: a B7 check failed, numbers only (07_one_update/results.md section 5)"
# Leave-one-task-out counts as stated in 08_second_policy/results.md section 5: (lower end > 0, upper end < 0)
LOTO_DOC = {(26, "M7 - M6"): (0, 0), (26, "M6 - M4"): (4, 0), (26, "M7 - M4"): (0, 0),
            (50, "M7 - M6"): (0, 0), (50, "M6 - M4"): (0, 9), (50, "M7 - M4"): (0, 8)}
LOTO_RUNS = {26: 10, 50: 9}


# ------------------------------------------------------------------------------------------------------ sources
class Sources:
    def __init__(self, res: Path):
        self.res, self.cache, self.used = res, {}, set()

    def df(self, f: str) -> pd.DataFrame:
        if f not in self.cache:
            self.cache[f] = pd.read_csv(self.res / f)
            self.used.add(f)
        return self.cache[f]

    def js(self, f: str) -> dict:
        self.used.add(f)
        return json.loads((self.res / f).read_text())

    def pick(self, f: str, **eq):
        """The single row of file f with column == value for every condition; its 1-based data row (header not
        counted) and the selector as text."""
        d = self.df(f)
        m = pd.Series(True, index=d.index)
        for k, v in eq.items():
            m &= d[k] == v
        sub = d[m]
        assert len(sub) == 1, f"{f}: {eq} matches {len(sub)} rows"
        return sub.iloc[0], int(sub.index[0]) + 1, "; ".join(f"{k}={v}" for k, v in eq.items())


def close(a, b, what: str, tol: float = TOL):
    assert abs(float(a) - float(b)) <= tol, f"sources disagree: {what}: {a!r} vs {b!r}"


def pts(x):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100.0 * float(x):.1f}"


# --------------------------------------------------------------------------------------------------- the table
COLS = ["id", "block", "policy", "monitor_or_score", "probe", "cutoff_calls", "env_steps", "scoring", "pairing",
        "quantity", "unit", "n_pairs", "n_scenes", "n_tasks", "point", "lo95", "hi95", "point_pts", "lo_pts", "hi_pts",
        "interval_type", "status", "reading", "note", "source_file", "source_selector", "source_row"]


class Table:
    def __init__(self):
        self.rows, self.ids = [], set()

    def add(self, id, block, policy, monitor, probe, c, env, scoring, pairing, quantity, unit, point, lo, hi,
            n_pairs, n_scenes, n_tasks, itype, status, reading, src, sel, rowno, note="", in_points=True):
        assert id not in self.ids, f"duplicate id {id}"
        assert status in (S_PRI, S_SEC, S_EXP, S_NPS), status
        self.ids.add(id)
        f = (lambda v: "" if v is None or (isinstance(v, float) and math.isnan(v)) else float(v))
        n = (lambda v: "" if v is None or (isinstance(v, float) and math.isnan(v)) else int(v))
        self.rows.append(dict(
            id=id, block=block, policy=policy, monitor_or_score=monitor, probe=probe, cutoff_calls=c, env_steps=env,
            scoring=scoring, pairing=pairing, quantity=quantity, unit=unit, n_pairs=n(n_pairs), n_scenes=n(n_scenes),
            n_tasks=n(n_tasks), point=f(point), lo95=f(lo), hi95=f(hi),
            point_pts=pts(point) if in_points else "", lo_pts=pts(lo) if in_points else "",
            hi_pts=pts(hi) if in_points else "", interval_type=itype, status=status, reading=reading, note=note,
            source_file=src, source_selector=sel, source_row=rowno))

    def get(self, id):
        return next(r for r in self.rows if r["id"] == id)


# ------------------------------------------------------------------------------------------------------ block A
def block_a(S: Sources, T: Table):
    fv, fc = "06_pairing/vision_by_pairing.csv", "06_pairing/paired_contrasts.csv"
    v, pc = S.df(fv), S.df(fc)
    sbs = S.df("08_second_policy/side_by_side.csv")
    # pair-count identity within + cross = same-task (levels and differences, both probes, both cutoffs)
    for d, col in ((v, "quantity"), (pc, "quantity")):
        for (c, probe, q), g in d.groupby(["cutoff", "probe", col]):
            byp = dict(zip(g.pairing, g.n_pairs))
            if {"within-scene", "cross-scene", "same-task"} <= set(byp):
                assert byp["within-scene"] + byp["cross-scene"] == byp["same-task"], (c, probe, q, byp)
    ab = {"within-scene": "wi", "cross-scene": "cr", "same-task": "st"}
    for c in (13, 25):
        env = 10 * c
        for pr in ("within-scene", "cross-scene", "same-task"):
            for m in ("M4", "M6", "M7"):
                r, k, sel = S.pick(fv, pairing=pr, cutoff=c, probe="lstm", quantity=f"AUROC({m})")
                assert r.status == "main"
                T.add(f"A-{c}-{ab[pr]}-{m}", "A vision by pairing", "SmolVLA", MON[m], "LSTM", c, env, RM, pr,
                      "AUROC (mean of 3 training seeds)", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs,
                      r.n_scenes, r.n_tasks, INIT, S_EXP, "", fv, sel, k)
            for q in ("M6 - M4", "M7 - M6", "M7 - M4"):
                r, k, sel = S.pick(fc, pairing=pr, cutoff=c, probe="lstm", quantity=q)
                assert r.status == "main"
                a, b = q.split(" - ")
                la = S.pick(fv, pairing=pr, cutoff=c, probe="lstm", quantity=f"AUROC({a})")[0].point
                lb = S.pick(fv, pairing=pr, cutoff=c, probe="lstm", quantity=f"AUROC({b})")[0].point
                close(r.point, la - lb, f"{fc} {sel} vs raw levels")
                if pr == "within-scene":
                    s = S.pick("08_second_policy/side_by_side.csv", contrast=q, smolvla_c=c, cutoff_role="aligned")[0]
                    close(s.smolvla_point, r.point, f"side_by_side smolvla {q} c={c}")
                    close(s.smolvla_lo, r.init_lo, "side_by_side lo")
                    close(s.smolvla_hi, r.init_hi, "side_by_side hi")
                    reading = s.smolvla_wording
                else:
                    reading = READ_A[(c, pr, q)]
                assert reading == a8(r.init_lo, r.init_hi), (c, pr, q, reading)
                T.add(f"A-{c}-{ab[pr]}-{a}m{b}", "A vision by pairing", "SmolVLA", DIFF[q], "LSTM", c, env, RM, pr,
                      "difference in AUROC (same pairs, same resamples)", "AUROC 0-1", r.point, r.init_lo, r.init_hi,
                      r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_EXP, reading, fc, sel, k)
        # D and restricted D (LSTM)
        for key, pr, q in (("D", "cross-scene minus within-scene", "D = (M6 - M4)[cross] - (M6 - M4)[within]"),
                           ("Dr", "cross-scene, both scenes with a within-scene pair minus within-scene",
                            "D restricted = (M6 - M4)[cross_restricted] - (M6 - M4)[within]")):
            r, k, sel = S.pick(fc, pairing=pr, cutoff=c, probe="lstm", quantity=q)
            assert r.status == "main"
            crp = "cross-scene" if key == "D" else "cross-scene, both scenes with a within-scene pair"
            dc = S.pick(fc, pairing=crp, cutoff=c, probe="lstm", quantity="M6 - M4")[0].point
            dw = S.pick(fc, pairing="within-scene", cutoff=c, probe="lstm", quantity="M6 - M4")[0].point
            close(r.point, dc - dw, f"{key} c={c} = cross diff - within diff")
            reading = READ_D[(c, key)]
            if key == "D":
                assert reading.endswith(a8(r.init_lo, r.init_hi)) and not r.init_lo > 0
            else:
                assert r.init_lo <= 0 <= r.init_hi
            # n_pairs / n_scenes of a D row count the within-scene pairs plus the (restricted) cross-scene pairs
            nw = S.pick(fc, pairing="within-scene", cutoff=c, probe="lstm", quantity="M6 - M4")[0]
            ncr = S.pick(fc, pairing=crp, cutoff=c, probe="lstm", quantity="M6 - M4")[0]
            assert int(r.n_pairs) == int(nw.n_pairs) + int(ncr.n_pairs), (key, c, r.n_pairs)
            note = ("n_pairs = within-scene pairs (%d) plus %s cross-scene pairs (%d) entering D"
                    % (int(nw.n_pairs), "restricted" if key == "Dr" else "all", int(ncr.n_pairs)))
            if key == "Dr":
                note += "; cross-scene restricted to pairs whose two scenes both have a within-scene pair at this cutoff"
            if key == "Dr" and c == 25:
                note += ("; A4: the point roughly halves after restriction, part of the gap may be sample composition "
                         "and is not read as an effect of the image (06_pairing/results.md section 2)")
            T.add(f"A-{c}-{key}", "A vision by pairing", "SmolVLA",
                  "D = (M6 - M4)cross-scene - (M6 - M4)within-scene" + (" (restricted cross)" if key == "Dr" else ""),
                  "LSTM", c, env, RM, "cross-scene minus within-scene", "D (difference of differences)",
                  "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_EXP,
                  reading, fc, sel, k, note=note)
        # logistic-regression direction check: differences and D
        for pr in ("within-scene", "cross-scene", "same-task"):
            for q in ("M6 - M4", "M7 - M6", "M7 - M4"):
                r, k, sel = S.pick(fc, pairing=pr, cutoff=c, probe="lr", quantity=q)
                assert r.status == "direction-check" and r.init_lo <= 0 <= r.init_hi
                a, b = q.split(" - ")
                la = S.pick(fv, pairing=pr, cutoff=c, probe="lr", quantity=f"AUROC({a})")[0].point
                lb = S.pick(fv, pairing=pr, cutoff=c, probe="lr", quantity=f"AUROC({b})")[0].point
                close(r.point, la - lb, f"LR {sel} vs raw levels")
                T.add(f"A-LR-{c}-{ab[pr]}-{a}m{b}", "A vision by pairing", "SmolVLA", DIFF[q],
                      "logistic regression", c, env, LRP, pr, "difference in AUROC (direction check)", "AUROC 0-1",
                      r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT,
                      S_EXP, READ_LR, fc, sel, k, note="deterministic model (one fit per fold)")
        for key, pr, q in (("D", "cross-scene minus within-scene", "D = (M6 - M4)[cross] - (M6 - M4)[within]"),
                           ("Dr", "cross-scene, both scenes with a within-scene pair minus within-scene",
                            "D restricted = (M6 - M4)[cross_restricted] - (M6 - M4)[within]")):
            r, k, sel = S.pick(fc, pairing=pr, cutoff=c, probe="lr", quantity=q)
            assert r.init_lo <= 0 <= r.init_hi
            T.add(f"A-LR-{c}-{key}", "A vision by pairing", "SmolVLA",
                  "D = (M6 - M4)cross-scene - (M6 - M4)within-scene" + (" (restricted cross)" if key == "Dr" else ""),
                  "logistic regression", c, env, LRP, "cross-scene minus within-scene",
                  "D (direction check)", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes,
                  r.n_tasks, INIT, S_EXP, READ_LR, fc, sel, k)
    # phase-1 identity: within-scene M7 - M6 at c = 13 is Delta-Vision
    dv = S.pick("03_rq3_vision/delta_vision_main.csv", contrast="M7 - M6", probe="lstm", c=13)[0]
    w = S.pick(fc, pairing="within-scene", cutoff=13, probe="lstm", quantity="M7 - M6")[0]
    for a_, b_ in (("point", "point"), ("init_lo", "init_lo"), ("init_hi", "init_hi")):
        close(dv[a_], w[b_], "Delta-Vision 03 vs 06")


# ------------------------------------------------------------------------------------------------------ block B
def block_b(S: Sources, T: Table):
    f = "06_pairing/initial_risk.csv"
    names = {"1": "model 1: task", "2": "model 2: task + P0", "3": "model 3: task + P0 + V0"}
    desc = {"1": "(1) task only", "2": "(2) task + P0 (proprioception of call 0)",
            "3": "(3) task + P0 + V0 (image features of call 0)"}
    for qty, qn, unit in (("test log loss", "log loss", "log loss (nats)"), ("test Brier score", "Brier",
                                                                              "Brier score")):
        lv = {}
        for m in ("1", "2", "3"):
            r, k, sel = S.pick(f, quantity=qty, item=names[m])
            lv[m] = r.point
            T.add(f"B-{qn.split()[0]}-{m}", "B initial-risk check", "SmolVLA", desc[m], "L2 logistic regression",
                  "call 0 only", 0, LR0, NA, f"test {qn} (final failure; 3,000 episodes)", unit, r.point, r.init_lo,
                  r.init_hi, None, r.n_scenes, r.n_tasks, INIT, S_EXP, "", f, sel, k, in_points=False)
        for a, b in (("2", "1"), ("3", "2"), ("3", "1")):
            r, k, sel = S.pick(f, quantity=qty, item=f"{names[a]} minus {names[b]}")
            close(r.point, lv[a] - lv[b], f"initial risk {qty} {a}-{b}")
            reading = READ_B[f"{a}-{b}"]
            if reading.startswith("worse"):
                assert r.init_lo > 0
            else:
                assert r.init_lo <= 0 <= r.init_hi
            T.add(f"B-{qn.split()[0]}-{a}m{b}", "B initial-risk check", "SmolVLA", f"model ({a}) minus model ({b})",
                  "L2 logistic regression", "call 0 only", 0, LR0, NA,
                  f"difference in test {qn} (positive = worse)", unit, r.point, r.init_lo, r.init_hi, None,
                  r.n_scenes, r.n_tasks, INIT, S_EXP, reading, f, sel, k, in_points=False)


# ------------------------------------------------------------------------------------------------------ block C
def block_c(S: Sources, T: Table):
    f = "06_pairing/midpoint_summary.csv"
    for m in ("M4", "M6", "M7"):
        r, k, sel = S.pick(f, cutoff=25, group=m)
        assert int(r.n_models) == 15
        common = dict(block="C mid-episode baseline", policy="SmolVLA", monitor=MON[m], probe="LSTM", c=25, env=250,
                      scoring=NA, pairing=NA, n_pairs=None, n_scenes=None, n_tasks=None, itype=NOI, status=S_EXP,
                      reading="", src=f, sel=sel, rowno=k, in_points=False)
        T.add(f"C-25-{m}-valloss", quantity="validation loss of the selected models (mean of 15 = 5 folds x 3 seeds)",
              unit="BCE (nats)", point=r.val_loss_mean, lo=None, hi=None, **common)
        T.add(f"C-25-{m}-trainloss", quantity="training loss at the best epoch (mean of 15 models)",
              unit="BCE (nats)", point=r.train_loss_at_best_mean, lo=None, hi=None, **common)
        T.add(f"C-25-{m}-bestepoch", quantity="best epoch (0-based), median of 15 models; lo95/hi95 = min/max",
              unit="epoch", point=r.best_epoch_median, lo=r.best_epoch_min, hi=r.best_epoch_max,
              **{**common, "itype": "range (min, max) over the 15 models"})
        T.add(f"C-25-{m}-le2", quantity="number of the 15 models whose best epoch is <= 2", unit="count of 15",
              point=r.n_models_best_epoch_le_2, lo=None, hi=None, **common)


# ------------------------------------------------------------------------------------------------------ block D
def block_d(S: Sources, T: Table):
    fs, fp = "07_one_update/one_update_scores.csv", "07_one_update/one_update_paired_ci.csv"
    blk = "D one update"
    dec = S.js("07_one_update/decision.json")
    b7 = S.js("07_one_update/b7_checks.json")
    pc = S.df(fp)
    for (var, c, item), g in pc.groupby(["variant", "c", "item"]):
        byp = dict(zip(g.pairing, g.n_pairs))
        assert byp["within"] + byp["cross"] == byp["same_task"], (var, c, item, byp)

    def lvl(var, c, branch_item, pairing="within", scoring="current"):
        return S.pick(fs, run="main", variant=var, c=c, pairing=pairing, scoring=scoring, item=branch_item)

    def diff_row(id, var, c, pairing, item, status, reading, monitor, scoring, note=""):
        r, k, sel = S.pick(fp, run="main", variant=var, c=c, pairing=pairing, item=item)
        # the difference row equals the difference of the raw levels of the same file
        a, b = {"Delta-Update = uF - uR": ("uF", "uR"), "uF - M4 current": ("uF", "M4 current"),
                "uR - M4 current": ("uR", "M4 current"), "rF - rR (running max)": ("rF", "rR")}[item]
        sc = "running max" if item.startswith("rF") else "current"
        la = lvl(var, c, a, pairing, sc)[0].point
        lb = lvl(var, c, b, pairing, sc)[0].point
        close(r.point, la - lb, f"{fp} {sel} vs levels")
        probe = "logistic regression" if var == "lr" else "LSTM"
        T.add(id, blk, "SmolVLA", monitor, probe, c, 10 * c, scoring, PAIR[pairing], "difference in AUROC",
              "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, status, reading,
              fp, sel, k, note=note)
        return r

    # main comparison
    r = diff_row("D-main", "every", 25, "within", "Delta-Update = uF - uR", S_EXP, dec["b9_reading"], U_D, CUR,
                 note="the ONLY primary comparison of batch 2 (addendum B5); formal reading 'not judged' because B7 "
                      "check (iii) failed; post-hoc second reading only as stated in addendum change-log entry 3; "
                      f"97.5% [{dec['ci975_init'][0]:+.3f}, {dec['ci975_init'][1]:+.3f}], task-level 95% "
                      f"[{dec['ci95_task'][0]:+.3f}, {dec['ci95_task'][1]:+.3f}] (decision.json)")
    assert r.status == "main" and r.b9_reading == dec["b9_reading"]
    close(dec["point"], r.point, "decision.json point")
    close(dec["ci95_init"][0], r.init_lo, "decision lo")
    close(dec["ci95_init"][1], r.init_hi, "decision hi")
    assert dec["b7_all_pass"] is False and b7["all_pass"] is False
    # B7 checks
    ch = b7["checks"]
    pf = (lambda x: "pass" if x else "fail")
    T.add("D-B7-i", blk, "SmolVLA", "B7 (i) time order: all inputs known at the scoring time", "LSTM", 25, 250, CUR,
          NA, "check outcome", "", None, None, None, None, None, None, NOI, S_EXP, pf(ch["(i) time order"]["pass_"]),
          "07_one_update/b7_checks.json", "checks/(i) time order/pass_", "")
    T.add("D-B7-ii", blk, "SmolVLA", "B7 (ii) equivalence: abs(fresh - stale) with V0 in both slots, dropout off",
          "LSTM", "13, 25", "130, 250", CUR, NA, "max absolute score difference over 240 models (rule <= 1e-6)",
          "probability", ch["(ii) equivalence"]["max_abs_diff"], None, None, None, None, None, NOI, S_EXP,
          pf(ch["(ii) equivalence"]["pass_"]), "07_one_update/b7_checks.json",
          "checks/(ii) equivalence/max_abs_diff", "", in_points=False)
    fn = "07_one_update/one_update_negctl_negctl.csv"
    c3 = ch["(iii) shuffled labels"]
    for id, item, key, mon in (("D-B7-iii-diff", "uF - uR shuffled", "diff", U_D),
                               ("D-B7-iii-uF", "uF shuffled", "auroc_uF", U_F),
                               ("D-B7-iii-uR", "uR shuffled", "auroc_uR", U_R)):
        r, k, sel = S.pick(fn, run="negctl", variant="every", c=25, item=item)
        for j, col in enumerate(("point", "init_lo", "init_hi")):
            close(c3[key][j], r[col], f"b7 (iii) {key}")
        rule = ("rule part: interval contains 0 -> met" if key == "diff" else
                "rule part: lower end not above 0.5 -> not met")
        assert (r.init_lo <= 0 <= r.init_hi) if key == "diff" else (r.init_lo > 0.5)
        T.add(id, blk, "SmolVLA", mon + "; trained on labels shuffled within task (seeds 0-2)", "LSTM", 25, 250,
              CUR, "within-scene", "AUROC" if key != "diff" else "difference in AUROC", "AUROC 0-1", r.point,
              r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_EXP,
              f"B7 (iii) {pf(c3['pass_'])}; {rule}", fn, sel, k)
    T.add("D-B7-iv", blk, "SmolVLA", "B7 (iv) scenes disjoint; test labels never reach the fitting code", "LSTM",
          "13, 25", "130, 250", NA, NA, "check outcome", "", None, None, None, None, None, None, NOI, S_EXP,
          pf(ch["(iv) scenes disjoint"]["pass_"]), "07_one_update/b7_checks.json", "checks/(iv) scenes disjoint/pass_",
          "")
    # levels at c = 25 (main design) and the same-scoring M4
    for id, item, mon in (("D-25-uF", "uF", U_F), ("D-25-uR", "uR", U_R),
                          ("D-25-M4cur", "M4 current", "M4 = A + P (stored phase-1 model), same scoring")):
        r, k, sel = lvl("every", 25, item)
        T.add(id, blk, "SmolVLA", mon, "LSTM", 25, 250, CUR, "within-scene", "AUROC (mean of 3 training seeds)",
              "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_EXP, "", fs, sel,
              k)
    # published M4 (running max) reproduced by the same reader
    r60 = lvl("every", 25, "M4 running max", scoring="running max")[0]
    close(r60.point, S.pick("06_pairing/vision_by_pairing.csv", pairing="within-scene", cutoff=25, probe="lstm",
                            quantity="AUROC(M4)")[0].point, "M4 running max 07 vs 06")
    r = diff_row("D-25-uFmM4", "every", 25, "within", "uF - M4 current", S_EXP, NOT_INTERP,
                 "uF minus same-scoring M4 (A + P)", CUR)
    close(dec["second_table"]["uF_minus_M4"][0], r.point, "decision.json uF - M4")
    diff_row("D-25-uRmM4", "every", 25, "within", "uR - M4 current", S_EXP, NOT_INTERP,
             "uR minus same-scoring M4 (A + P)", CUR)
    # secondary rows (B6)
    diff_row("D-13-main", "every", 13, "within", "Delta-Update = uF - uR", S_EXP, NOT_INTERP, U_D, CUR,
             note="trained separately at c = 13")
    diff_row("D-13-uFmM4", "every", 13, "within", "uF - M4 current", S_EXP, NOT_INTERP,
             "uF minus same-scoring M4 (A + P)", CUR)
    diff_row("D-13-uRmM4", "every", 13, "within", "uR - M4 current", S_EXP, NOT_INTERP,
             "uR minus same-scoring M4 (A + P)", CUR)
    for c in (25, 13):
        diff_row(f"D-{c}-last", "last", c, "within", "Delta-Update = uF - uR", S_EXP, NOT_INTERP,
                 U_D + "; U-last (fresh branch trained only at call c-1)", CUR)
        for pr, ab in (("cross", "cr"), ("same_task", "st")):
            diff_row(f"D-{c}-{ab}", "every", c, pr, "Delta-Update = uF - uR", S_EXP, NOT_INTERP, U_D, CUR)
        diff_row(f"D-{c}-rmax", "every", c, "within", "rF - rR (running max)", S_EXP, NOT_INTERP,
                 "rF - rR: running-max version of the two branches", RMU)
        diff_row(f"D-LR-{c}", "lr", c, "within", "Delta-Update = uF - uR", S_EXP,
                 "direction check only; " + NOT_INTERP,
                 "uF - uR, logistic-regression version (A, P summaries; V0; second image slot V0 or last image)",
                 LRP)
    # log loss and Brier improvement (all test episodes still running at c)
    fcal = "07_one_update/one_update_calibration.csv"
    for c in (25, 13):
        for item, qn, unit in (("log loss improvement uR - uF", "logloss", "log loss (nats)"),
                               ("Brier improvement uR - uF", "brier", "Brier score")):
            r, k, sel = S.pick(fcal, run="main", variant="every", c=c, item=item)
            st = S.pick(fcal, run="main", variant="every", c=c, item=item.replace(" improvement uR - uF", "") +
                        (" stale (uR)"))[0].point
            fr = S.pick(fcal, run="main", variant="every", c=c, item=item.replace(" improvement uR - uF", "") +
                        (" fresh (uF)"))[0].point
            close(r.point, st - fr, f"{fcal} {item} c={c}")
            T.add(f"D-{c}-{qn}", blk, "SmolVLA", f"{qn.replace('logloss', 'log loss').replace('brier', 'Brier')} "
                  "improvement: stale uR minus fresh uF (positive = fresh better)", "LSTM", c, 10 * c, CUR, NA,
                  "difference of mean test losses (episodes still running at c)", unit, r.point, r.init_lo,
                  r.init_hi, None, r.n_cells, r.n_tasks, INIT, S_EXP, NOT_INTERP, fcal, sel, k, in_points=False,
                  note=f"{int(r.n_episodes)} episodes")
    # donor frame (image-content check)
    fd = "07_one_update/one_update_donor.csv"
    for c in (25, 13):
        r, k, sel = S.pick(fd, run="main", variant="every", c=c)
        T.add(f"D-{c}-donor", blk, "SmolVLA", "AUROC(uF with a donor frame from another repeat of the same scene) "
              "minus AUROC(uF)", "LSTM", c, 10 * c, CUR, "within-scene", "difference in AUROC (mean of 20 donor "
              "draws)", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_EXP,
              NOT_INTERP + "; auxiliary", fd, sel, k)
    # label-scheme diagnosis (not pre-specified except the B7 run negctl, seeds 0-2)
    fl, fsi = "07_one_update/diag_label_schemes.csv", "07_one_update/diag_label_schemes_seed_interval.csv"
    runs = (("negctl", "within-task permutation, seeds 0-2 (the B7 run)", "wt02"),
            ("negctl_extra", "within-task permutation, seeds 3-12", "wt"),
            ("diag_bern", "truth-free Bernoulli(p_task), seeds 3-12", "bern"),
            ("diag_global", "permutation across all tasks, seeds 3-12", "glob"))
    # diag_label_schemes.csv has no n_tasks column: n_tasks is read from the source row of D-main (same test pairs),
    # after asserting that pairs and scenes agree
    rm, km, _ = S.pick(fp, run="main", variant="every", c=25, pairing="within", item="Delta-Update = uF - uR")
    for run, lab, ab in runs:
        stt = S_EXP if run == "negctl" else S_NPS
        for item, mon in (("uR", U_R), ("uF", U_F), ("uF - uR", U_D)):
            r, k, sel = S.pick(fl, run=run, item=item)
            assert int(r.n_pairs) == int(rm.n_pairs) and int(r.n_scenes) == int(rm.n_scenes), (run, item)
            ntk = int(rm.n_tasks)
            ntk_note = f"n_tasks from {fp} row {km} (the source row of D-main; same pairs and scenes)"
            iab = item.replace(" - ", "m").replace(" ", "")
            q = "difference in AUROC" if item == "uF - uR" else "AUROC"
            T.add(f"D-diag-{ab}-{iab}-scene", blk, "SmolVLA", f"{mon}; training labels: {lab}", "LSTM", 25, 250, CUR,
                  "within-scene", q + " (mean of the seeds)", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs,
                  r.n_scenes, ntk, INIT, stt, "", fl, sel, k,
                  note=("diagnosis after the result (X2c)" if run != "negctl" else "pre-specified B7 check run")
                  + "; " + ntk_note)
            s, k2, sel2 = S.pick(fsi, run=run, item=item)
            close(s.scene_point, r.point, f"seed interval vs scheme point {run} {item}")
            close(s.seed_mean, r.point, f"seed mean vs scheme point {run} {item}", tol=1e-9)
            T.add(f"D-diag-{ab}-{iab}-seed", blk, "SmolVLA", f"{mon}; training labels: {lab}", "LSTM", 25, 250, CUR,
                  "within-scene", q + f" (mean of {int(s.n_seeds)} seeds)", "AUROC 0-1", s.seed_mean, s.seed_lo,
                  s.seed_hi, r.n_pairs, r.n_scenes, ntk, SEEDI, S_NPS,
                  f"seed interval contains {s.reference:g}: {'yes' if s.seed_interval_contains_reference else 'no'}", fsi, sel2, k2,
                  note=f"n_pairs / n_scenes from {fl} row {k}; {ntk_note}; diagnosis after the result (X2c)")
    po = S.js("07_one_update/diag_predictions_outcome.json")
    for key, txt in (("P1", "P1 (truth-free labels reproduce the excess, same top task)"),
                     ("P2", "P2 (permutation across tasks removes the excess)"),
                     ("P3", "P3 (uF - uR contains 0 under both controls)")):
        T.add(f"D-diag-{key}", blk, "SmolVLA", txt, "LSTM", 25, 250, CUR, "within-scene", "prediction outcome", "",
              None, None, None, None, None, None, NOI, S_NPS, "held" if po[key]["held"] else "did not hold",
              "07_one_update/diag_predictions_outcome.json", f"{key}/held", "",
              note="predictions written before any diagnostic model (predictions.json); outcome by the fixed rule")
    T.add("D-diag-leak", blk, "SmolVLA", "leak pattern (full or partial) of the fixed rule", "LSTM", 25, 250, CUR,
          "within-scene", "rule outcome", "", None, None, None, None, None, None, NOI, S_NPS,
          "leak suspected" if po["leak_suspected"] else "leak not suspected",
          "07_one_update/diag_predictions_outcome.json", "leak_suspected", "")
    T.add("D-diag-H", blk, "SmolVLA", "hypothesis H: the excess comes from between-task failure-rate differences "
          "kept in within-task shuffled labels", "LSTM", 25, 250, CUR, "within-scene", "fixed-rule reading", "",
          None, None, None, None, None, None, NOI, S_NPS, po["H"], "07_one_update/diag_predictions_outcome.json",
          "H", "")
    # cost per episode at c = 25
    fco = "07_one_update/one_update_cost.csv"
    for m in ("M4", "M6", "U", "M7"):
        for setting, ab in (("features from cache", "cache"), ("encoding live", "live")):
            r, k, sel = S.pick(fco, monitor=m, c=25, setting=setting)
            T.add(f"D-cost-{m}-{ab}", blk, "SmolVLA", f"{m}: monitor time per episode up to c = 25 ({setting})",
                  "LSTM", 25, 250, NA, NA, "median latency per episode (RTX 3090, batch 1)", "ms", r.median_ms,
                  None, None, None, None, None, NOI, S_EXP, "", fco, sel, k, in_points=False,
                  note=f"n = {int(r.n)} timed repeats")
        r, k, sel = S.pick(fco, monitor=m, c=25, setting="encoding live")
        T.add(f"D-cost-{m}-nenc", blk, "SmolVLA", f"{m}: image encodings per episode up to c = 25", "LSTM", 25, 250,
              NA, NA, "number of image encodings (two camera images each)", "count", r.n_image_encodings, None, None,
              None, None, None, NOI, S_EXP, "", fco, sel + "; column n_image_encodings", k, in_points=False)


# ------------------------------------------------------------------------------------------------------ block E
E_TAG = {("i", "minus end-effector path length, calls 0..c-1"): "path",
         ("ii", "minus end-effector motion, last five call intervals before the cutoff"): "last5",
         ("iii", "minus action-chunk variability over the first c calls (raw env space)"): "chunkvar-raw",
         ("iii", "minus action-chunk variability over the first c calls (standardised)"): "chunkvar-std",
         ("ref", "STAC-Single (running max)"): "stac",
         ("ref", "M4 LSTM, running max (phase 1, seeds 0-2)"): "m4-rmax",
         ("ref", "M4 LSTM, current score at call c-1 (seeds 0-2)"): "m4-current",
         ("i - STAC", "(minus path length) - STAC-Single"): "path-minus-stac",
         ("ii - STAC", "(minus last-five motion) - STAC-Single"): "last5-minus-stac"}
def block_e(S: Sources, T: Table):
    f = "07_one_update/diag_motion_scores.csv"
    d = S.df(f)
    for c in (13, 25):
        sub = d[d.c == c]
        for _, r0 in sub.iterrows():
            r, k, sel = S.pick(f, c=c, kind=r0.kind, item=r0['item'])
            tag = E_TAG[(r.kind, r['item'])]
            assert r.gate_override_used and not r.gate_leak_suspected
            ref = r.kind == "ref"
            diff = " - STAC" in r.kind
            T.add(f"E-{c}-{tag}", "E label-free motion scores", "SmolVLA",
                  (f"reference: {r['item']}" if ref else f"({r.kind}) {r['item']}"),
                  "LSTM" if "M4" in r['item'] else "none (no training)", c, 10 * c,
                  (CUR if "current" in r['item'] else RM if ref else "fixed function of A or P over calls 0..c-1"),
                  "within-scene", "difference in AUROC" if diff else "AUROC", "AUROC 0-1", r.point, r.init_lo,
                  r.init_hi, r.n_pairs, r.n_scenes, r.n_tasks, INIT, S_NPS, "", f, sel, k,
                  note="not pre-specified; proposed after the data were seen; not used for any conclusion")
        stac = S.pick(f, c=c, kind="ref", item="STAC-Single (running max)")[0]
        close(stac.point, S.pick("03_rq3_novision/auroc_main.csv", run="reference", group="stac_single", c=c)[0].point,
              "STAC-Single 07 vs 03")
        m4c = S.pick(f, c=c, kind="ref", item="M4 LSTM, current score at call c-1 (seeds 0-2)")[0]
        close(m4c.point, S.pick("07_one_update/one_update_scores.csv", run="main", variant="every", c=c,
                                pairing="within", scoring="current", item="M4 current")[0].point, "M4 current")


# ------------------------------------------------------------------------------------------------------ block F
def block_f(S: Sources, T: Table):
    fa, fc = "08_second_policy/p5_auroc.csv", "08_second_policy/p5_contrasts.csv"
    blk = "F second policy pi0.5"
    for cp in (26, 50):
        for m in ("M4", "M6", "M7"):
            r, k, sel = S.pick(fa, probe="lstm", c=cp, group=m)
            T.add(f"F-{cp}-{m}", blk, "pi0.5", MON[m], "LSTM", cp, int(r.env_steps), RM, "within-scene",
                  "AUROC (mean of 3 training seeds)", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_cells,
                  r.n_tasks, INIT, S_EXP, "", fa, sel, k, note=f"aligned with SmolVLA c = {int(r.smolvla_c)}")
    for probe, cps in (("lstm", (26, 50, 25, 49)), ("lr", (26, 50))):
        for cp in cps:
            for q in ("M6 - M4", "M7 - M6", "M7 - M4"):
                r, k, sel = S.pick(fc, probe=probe, c=cp, contrast=q)
                a, b = q.split(" - ")
                la = S.pick(fa, probe=probe, c=cp, group=a)[0].point
                lb = S.pick(fa, probe=probe, c=cp, group=b)[0].point
                close(r.point, la - lb, f"{fc} {sel} vs levels")
                assert r.wording_A8 == a8(r.init_lo, r.init_hi)
                assert bool(r.readable_entry4)
                role = r.cutoff_role
                pid = "F" if probe == "lstm" else "F-LR"
                T.add(f"{pid}-{cp}-{a}m{b}", blk, "pi0.5", DIFF[q], "LSTM" if probe == "lstm" else
                      "logistic regression", cp, int(r.env_steps), RM if probe == "lstm" else LRP, "within-scene",
                      "difference in AUROC" + (" (direction check)" if probe == "lr" else ""), "AUROC 0-1", r.point,
                      r.init_lo, r.init_hi, r.n_pairs, r.n_cells, r.n_tasks, INIT, S_EXP,
                      ("direction check only; " if probe == "lr" else "") + r.wording_A8, fc, sel, k,
                      note=("alignment sensitivity (c' = 2c - 1)" if role != "aligned" else "aligned (c' = 2c)") +
                      f"; SmolVLA c = {int(r.smolvla_c)}")
    # side by side with SmolVLA (definition of 'replicates': change-log entry 2)
    fsb = "08_second_policy/side_by_side.csv"
    for cp in (26, 50, 25, 49):
        for q in ("M6 - M4", "M7 - M6", "M7 - M4"):
            r, k, sel = S.pick(fsb, contrast=q, pi05_c=cp)
            p = S.pick(fc, probe="lstm", c=cp, contrast=q)[0]
            close(r.pi05_point, p.point, "side_by_side pi05")
            s = S.pick("06_pairing/paired_contrasts.csv", pairing="within-scene", cutoff=int(r.smolvla_c),
                       probe="lstm", quantity=q)[0]
            close(r.smolvla_point, s.point, "side_by_side smolvla")
            a, b = q.split(" - ")
            reading = (f"same direction: {'yes' if r.same_direction else 'no'}; intervals overlap: "
                       f"{'yes' if r.intervals_overlap else 'no'}; replicates (change-log entry 2): "
                       f"{'yes' if r.replicates else 'no'}")
            T.add(f"F-sbs-{cp}-{a}m{b}", blk, "SmolVLA and pi0.5", DIFF[q], "LSTM",
                  f"SmolVLA {int(r.smolvla_c)} / pi0.5 {cp}", int(r.pi05_env_steps), RM, "within-scene",
                  "side-by-side comparison of the two policies' differences", "", None, None, None, None, None, None,
                  NOI, S_EXP, reading, fsb, sel, k,
                  note=f"values: A-{int(r.smolvla_c)}-wi-{a}m{b} and F-{cp}-{a}m{b}; interval widths "
                       f"SmolVLA {r.smolvla_width:.3f}, pi0.5 {r.pi05_width:.3f}; {r.cutoff_role}")
    # three label controls (c' = 26, LSTM)
    flc, ck = "08_second_policy/label_controls.csv", S.js("08_second_policy/checks.json")
    for run, ab in (("negctl_task", "wt"), ("neg_bern", "bern"), ("neg_global", "glob")):
        for name in ("M4", "M6", "M7", "M7 - M6", "M6 - M4", "M7 - M4"):
            r, k, sel = S.pick(flc, run=run, name=name)
            diff = " - " in name
            reading = ""
            if run == "negctl_task":
                if diff:
                    rd = ck["entry4"]["rule1_readable"][name]
                    close(rd["within_task_lo"], r.init_lo, "entry4 lo")
                    reading = ("interval contains 0: the real-label difference is readable (change-log entry 4, "
                               f"point 1): {'yes' if rd['readable'] else 'no'}")
                    if name == "M7 - M6":
                        reading += ("; change-log entry 2 difference condition: "
                                    f"{'met' if ck['entry2_conditions']['difference_condition_M7_M6'] else 'not met'}")
                else:
                    lv = ck["entry2_conditions"]["level_by_group"][name]
                    close(lv["within_task_lo"], r.init_lo, "entry2 lo")
                    reading = f"level condition (lower end not above 0.5): {'met' if lv['pass_'] else 'not met'}"
            monitor = (DIFF[name] if diff else MON[name]) + f"; training labels: {r.scheme}"
            T.add(f"F-ctl-{ab}-{name.replace(' - ', 'm')}", blk, "pi0.5", monitor, "LSTM", 26, 130, RM,
                  "within-scene", ("difference in AUROC" if diff else "AUROC") + " (label control)", "AUROC 0-1",
                  r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_cells, r.n_tasks, INIT, S_EXP, reading, flc, sel, k,
                  note=("" if run == "negctl_task" else
                        "change-log entry 4 points 2-3 not applied: the within-task level condition was met"))
    # leave-one-task-out counts (as stated in results.md section 5) and largest task share
    fl = "08_second_policy/p5_leave_one_task_out.csv"
    d = S.df(fl)
    for cp in (26, 50):
        for q in ("M6 - M4", "M7 - M6", "M7 - M4"):
            sub = d[(d.c == cp) & (d.contrast == q) & (d.left_out != "(none)")]
            assert len(sub) == LOTO_RUNS[cp], (cp, q, len(sub))
            n_lo, n_hi = int((sub.init_lo > 0).sum()), int((sub.init_hi < 0).sum())
            assert (n_lo, n_hi) == LOTO_DOC[(cp, q)], f"LOTO counts differ from results.md: {cp} {q} {n_lo} {n_hi}"
            rows = ",".join(str(i + 1) for i in sub.index)
            a, b = q.split(" - ")
            for tag, val, what in (("lo", n_lo, "95% lower end > 0"), ("hi", n_hi, "95% upper end < 0")):
                T.add(f"F-loto-{cp}-{a}m{b}-{tag}", blk, "pi0.5", DIFF[q], "LSTM", cp, 5 * cp, RM, "within-scene",
                      f"number of leave-one-task-out runs (of {len(sub)}) with {what}", "count", val, None, None,
                      None, None, None, NOI, S_EXP, "", fl, f"c={cp}; contrast={q}; left_out != (none); count of "
                      f"{'init_lo > 0' if tag == 'lo' else 'init_hi < 0'}", rows, in_points=False)
            T.add(f"F-loto-{cp}-{a}m{b}-range", blk, "pi0.5", DIFF[q], "LSTM", cp, 5 * cp, RM, "within-scene",
                  "range of the point estimate over the leave-one-task-out runs (point = all tasks)", "AUROC 0-1",
                  S.pick(fl, c=cp, contrast=q, left_out="(none)")[0].point, sub.point.min(), sub.point.max(), None,
                  None, None, "range (min, max) over runs", S_EXP, "", fl,
                  f"c={cp}; contrast={q}; point from left_out=(none); min/max over left_out != (none)",
                  rows)
    fpt = "08_second_policy/p5_pairs_by_task.csv"
    for cp in (26, 50):
        sub = S.df(fpt)[S.df(fpt).cutoff == cp]
        top = sub.loc[sub.n_pairs.idxmax()]
        tot = int(sub.n_pairs.sum())
        assert tot == {26: 158, 50: 127}[cp]
        T.add(f"F-share-{cp}", blk, "pi0.5", "pairs of the largest task / all pairs", NA, cp, 5 * cp, NA,
              "within-scene", f"share of pairs in the largest task ({top.task.split('/')[-1].split('_')[0]}_"
              f"{top.task.split('/')[-1].split('_')[1]})", "fraction", int(top.n_pairs) / tot, None, None, tot, None,
              None, NOI, S_NPS, "", fpt, f"cutoff={cp}; max n_pairs / sum n_pairs",
              ",".join(str(i + 1) for i in sub.index), in_points=False, note=f"{int(top.n_pairs)} of {tot} pairs")


# ------------------------------------------------------------------------------------------------------ block G
def block_g(S: Sources, T: Table):
    blk = "G phase-1 references"
    f = "02_rq2/fusion_diff.csv"
    r, k, sel = S.pick(f, c=13, calib="val", fusion="STAC-Single + SAFE-LSTM", minus="STAC-Single")
    dj = S.js("02_rq2/decision.json")
    close(dj["point"], r.point, "Delta-Fusion decision.json")
    T.add("G-dfusion", blk, "SmolVLA", "Delta-Fusion: percentile fusion (STAC-Single + SAFE-LSTM) minus STAC-Single",
          "fusion of two detectors", 13, 130, RM, "within-scene", "difference in AUROC", "AUROC 0-1", r.point,
          r.init_lo, r.init_hi, r.n_pairs, r.n_cells, r.n_tasks, INIT, S_PRI, dj["conclusion"], f, sel, k,
          note=f"reading from 02_rq2/decision.json; 97.5% [{r.init_lo_975:+.3f}, {r.init_hi_975:+.3f}]")
    f = "03_rq3_vision/delta_vision_main.csv"
    r, k, sel = S.pick(f, contrast="M7 - M6", probe="lstm", c=13)
    assert r.role == "PRIMARY"
    T.add("G-dvision", blk, "SmolVLA", "Delta-Vision: " + DIFF["M7 - M6"], "LSTM", 13, 130, RM, "within-scene",
          "difference in AUROC", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_cells, r.n_tasks, INIT,
          S_PRI, "limited gain (< delta); applies only to LSTM, c = 13 (pre-registration change-log entry 2); the "
          "stricter reading (a) would be 'not judged'; cite together with the shuffled-label M7 - M6", f, sel, k,
          note=f"reading from docs/experiments/README.md (RQ3); 97.5% [{r.init_lo_975:+.3f}, {r.init_hi_975:+.3f}]")
    f = "03_rq3_vision/contrasts_negctl_M6M7.csv"
    r, k, sel = S.pick(f, contrast="M7 - M6", probe="lstm", c=13)
    assert r.init_lo <= 0 <= r.init_hi
    T.add("G-negctl", blk, "SmolVLA", "M7 - M6 after training on shuffled labels (negative control)", "LSTM", 13, 130,
          RM, "within-scene", "difference in AUROC", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs,
          r.n_cells, r.n_tasks, INIT, S_SEC, "negative-control difference condition met (interval contains 0)", f, sel,
          k, note="as large as Delta-Vision: the point estimate may be a label-free offset of running max")
    f = "03_rq3_vision/swap_main_lstm_M7.csv"
    dec = S.js("07_one_update/decision.json")["second_table"]["phase1_swap_M7_c25"]
    for c in (13, 25):
        r, k, sel = S.pick(f, c=c)
        if c == 25:
            close(dec[0], r.delta_point, "swap 03 vs 07 decision.json")
        T.add(f"G-swap-{c}", blk, "SmolVLA", "Visual Swap on M7: Vt of calls 1..c-1 replaced by another repeat of the "
              "same scene; swapped minus original", "LSTM", c, 10 * c, RM, "within-scene",
              "difference in AUROC (mean of 20 swaps)", "AUROC 0-1", r.delta_point, r.delta_init_lo, r.delta_init_hi,
              r.delta_n_pairs, r.delta_n_cells, r.delta_n_tasks, INIT, S_SEC,
              "auxiliary; " + ("interval wholly below 0" if r.delta_init_hi < 0 else "interval contains 0"), f, sel,
              k, note="columns delta_*")
    f = "03_rq3_novision/auroc_main.csv"
    for c in (13, 25):
        r, k, sel = S.pick(f, run="reference", group="stac_single", c=c)
        T.add(f"G-stac-{c}", blk, "SmolVLA", "STAC-Single (training-free action-chunk consistency)", "none", c, 10 * c,
              RM, "within-scene", "AUROC", "AUROC 0-1", r.point, r.init_lo, r.init_hi, r.n_pairs, r.n_cells,
              r.n_tasks, INIT, S_SEC, "", f, sel, k)
    f = "03_rq3_vision/cost.csv"
    for m in ("M4", "M6", "M7"):
        r, k, sel = S.pick(f, group=m)
        T.add(f"G-cost-{m}", blk, "SmolVLA", f"{m}: encoder + monitor time per 25 calls (sum of parts)", "LSTM", 25,
              250, NA, NA, "latency per 25 calls (RTX 3090)", "ms", r.ms_per_25_calls, None, None, None, None, None,
              NOI, S_SEC, "", f, sel + "; column ms_per_25_calls", k, in_points=False,
              note="measured as a sum of parts; not comparable one-to-one with the per-episode timing of block D")


# ---------------------------------------------------------------------------------------------------- markdown
HEADLINE = [
    ("A-13-wi-M6mM4", "initial image M6 − M4"), ("A-25-wi-M6mM4", "initial image M6 − M4"),
    ("A-13-cr-M6mM4", "initial image M6 − M4"), ("A-25-cr-M6mM4", "initial image M6 − M4"),
    ("A-25-wi-M7mM6", "continued vision M7 − M6"), ("A-25-cr-M7mM6", "continued vision M7 − M6"),
    ("A-25-wi-M7mM4", "total vision M7 − M4"), ("A-25-cr-M7mM4", "total vision M7 − M4"),
    ("A-13-D", "D = (M6 − M4)cross − (M6 − M4)within"), ("A-25-D", "D = (M6 − M4)cross − (M6 − M4)within"),
    ("B-log-3m2", "initial risk: test log loss, (task + P₀ + V₀) − (task + P₀)"),
    ("D-main", "ΔUpdate = AUROC(uF) − AUROC(uR), main"),
    ("D-B7-iii-uF", "B7 (iii): AUROC(uF) after within-task shuffled labels"),
    ("D-B7-iii-uR", "B7 (iii): AUROC(uR) after within-task shuffled labels"),
    ("D-25-uFmM4", "uF − M4 (same scoring)"), ("D-13-main", "uF − uR at c = 13"),
    ("D-25-last", "U-last: uF − uR"),
    ("D-diag-bern-uFmuR-scene", "uF − uR, U trained on truth-free Bernoulli labels"),
    ("D-diag-glob-uFmuR-scene", "uF − uR, U trained on labels permuted across tasks"),
    ("E-25-path", "label-free score: −(end-effector path length)"), ("E-25-stac", "STAC-Single (reference)"),
    ("F-26-M6mM4", "π0.5 initial image M6 − M4"), ("F-50-M6mM4", "π0.5 initial image M6 − M4"),
    ("F-50-M7mM6", "π0.5 continued vision M7 − M6"),
    ("G-dfusion", "ΔFusion (phase 1, primary)"), ("G-dvision", "ΔVision = M7 − M6 (phase 1, primary)"),
    ("G-swap-25", "Visual Swap on M7 (phase 1)")]
SHORT_STATUS = {S_PRI: "P-pri", S_SEC: "P-sec", S_EXP: "E-fixed", S_NPS: "NPS"}
SHORT_SCORING = {RM: "running max", CUR: "current (call c−1)", RMU: "running max (U)", LRP: "LR probability",
                 LR0: "LR, call 0", NA: "—", "fixed function of A or P over calls 0..c-1": "fixed function"}


def f3(x, signed):
    if x == "" or x is None:
        return ""
    s = f"{x:+.3f}" if signed else f"{x:.3f}"
    if signed and float(s) == 0:
        s = "+0.000" if not s.startswith("-") else "−0.000"
    return s.replace("-", "−")


def fp1(s):
    return "" if s == "" else s.replace("-", "−")


def cell(r):
    """Point [lo, hi] on the 0-1 scale (3 decimals) and in points, or the natural unit."""
    if r["point"] == "":
        return "", ""
    signed = r["quantity"].startswith("difference") or r["quantity"].startswith("D ") or r["id"].endswith("-D") \
        or r["id"].endswith("-Dr")
    if r["unit"] == "AUROC 0-1":
        a = f3(r["point"], signed)
        if r["lo95"] != "":
            a += f" [{f3(r['lo95'], signed)}, {f3(r['hi95'], signed)}]"
        b = fp1(r["point_pts"]) if not signed or r["point_pts"].startswith("-") else "+" + r["point_pts"]
        if r["lo_pts"] != "":
            sg = (lambda s: fp1(s) if not signed or s.startswith("-") else "+" + s)
            b += f" [{sg(r['lo_pts'])}, {sg(r['hi_pts'])}]"
        return a, b
    if r["unit"] in ("count", "count of 15", "epoch"):
        a = f"{r['point']:g}"
        if r["lo95"] != "":
            a += f" ({r['lo95']:g}–{r['hi95']:g})"
        return a, ""
    if r["unit"] == "ms":
        return f"{r['point']:.1f} ms", ""
    if r["unit"] == "probability":
        return f"{r['point']:g}", ""
    signed = r["quantity"].startswith("difference")
    a = f3(r["point"], signed)
    if r["lo95"] != "":
        a += f" [{f3(r['lo95'], signed)}, {f3(r['hi95'], signed)}]"
    return a, ""


def markdown(T: Table, out: Path):
    def pairs(r):
        if r["n_pairs"] != "" and r["n_scenes"] != "":
            return f"{r['n_pairs']:,} / {r['n_scenes']}"
        return f"— / {r['n_scenes']}" if r["n_scenes"] != "" else ""

    def steps(r):
        return f"{r['cutoff_calls']} ({r['env_steps']})"

    by = {r["id"]: r for r in T.rows}
    head = ("| quantity | policy | c (env steps) | pairing | pairs / scenes | 0–1 scale [95% CI] | points [95% CI] | "
            "status | reading | id |\n|---|---|---|---|---|---|---|---|---|---|")
    lines = []
    for i, lab in HEADLINE:
        r = by[i]
        a, b = cell(r)
        lines.append(f"| {lab} | {r['policy'].replace('pi0.5', 'π0.5')} | {steps(r)} | {r['pairing']} | {pairs(r)} | "
                     f"{a} | {b} | {SHORT_STATUS[r['status']]} | {r['reading']} | `{i}` |")
    (out / "headline.md").write_text(head + "\n" + "\n".join(lines) + "\n")
    head = ("| id | policy | monitor or score | probe | c (env steps) | scoring | pairing | pairs / scenes | value [95%] | "
            "points | unit | status | reading |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    parts = []
    for blk in dict.fromkeys(r["block"] for r in T.rows):
        rows = []
        for r in T.rows:
            if r["block"] != blk:
                continue
            a, b = cell(r)
            unit = "" if r["unit"] == "AUROC 0-1" else r["unit"]
            rows.append(f"| `{r['id']}` | {r['policy'].replace('pi0.5', 'π0.5')} | {r['monitor_or_score']} | "
                        f"{r['probe']} | {steps(r)} | {SHORT_SCORING.get(r['scoring'], r['scoring'])} | "
                        f"{r['pairing']} | {pairs(r)} | {a} | {b} | {unit} | {SHORT_STATUS[r['status']]} | "
                        f"{r['reading']} |")
        parts.append(f"#### {blk}\n\n{head}\n" + "\n".join(rows) + "\n")
    (out / "tables.md").write_text("\n".join(parts))


# ----------------------------------------------------------------------------------------------------- figures
OI = dict(blue="#0072B2", orange="#E69F00", green="#009E73", vermillion="#D55E00", grey="#7F7F7F", black="#000000",
          sky="#56B4E9")
CON = ["M6 - M4", "M7 - M6", "M7 - M4"]
CLAB = {"M6 - M4": "M6 − M4\n(initial image)", "M7 - M6": "M7 − M6\n(continued vision)",
        "M7 - M4": "M7 − M4\n(total vision)"}


def style(size=8):
    plt.rcParams.update({"font.size": size, "axes.titlesize": size, "axes.labelsize": size,
                         "xtick.labelsize": size - 0.5, "ytick.labelsize": size - 0.5, "legend.fontsize": size - 0.5,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
                         "pdf.fonttype": 42, "ps.fonttype": 42,
                         "font.family": ["DejaVu Sans"]})


# PDF metadata without volatile entries (matplotlib writes the creation date by default), so that a rerun gives
# byte-identical files; Creator and Producer name the matplotlib version only. PNG metadata (Software) is not dated.
PDF_META = {"CreationDate": None, "ModDate": None}


def save(fig, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf", metadata=PDF_META)
    fig.savefig(out / f"{name}.png", dpi=250)
    plt.close(fig)
    for ext in ("pdf", "png"):
        sz = (out / f"{name}.{ext}").stat().st_size
        assert sz < 500_000, f"{name}.{ext} is {sz} bytes"
        print(f"{name}.{ext}: {sz / 1e3:.0f} kB")


def values_file(rows, path: Path, extra=None):
    out = []
    for lab, r, *rest in rows:
        out.append(dict(panel=rest[0] if rest else "", label=lab, table_id=r["id"], point=r["point"], lo95=r["lo95"],
                        hi95=r["hi95"], point_pts=100 * r["point"], lo_pts=100 * r["lo95"], hi_pts=100 * r["hi95"],
                        n_pairs=r["n_pairs"], n_scenes=r["n_scenes"], interval=r["interval_type"],
                        source_file=r["source_file"], source_selector=r["source_selector"],
                        source_row=r["source_row"]))
    pd.DataFrame(out).to_csv(path, index=False)


def band(ax):
    ax.axvspan(-100 * DELTA, 100 * DELTA, color="#e6e6e6", zorder=0, lw=0)
    ax.axvline(0, color="#555555", lw=0.8, zorder=1)
    ax.grid(axis="x", color="#f0f0f0", lw=0.6, zorder=0)


def tick_fmt(ax):
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: ("+" if v > 0 else "") + f"{v:g}".replace("-", "−")))


def fig_pairing(T: Table, fout: Path, vout: Path):
    style(8)
    by = {r["id"]: r for r in T.rows}
    P = [("wi", "within-scene", OI["blue"], "o"), ("cr", "cross-scene", OI["orange"], "s"),
         ("st", "same-task", OI["green"], "^")]
    fig = plt.figure(figsize=(7.0, 3.9))
    axes = [fig.add_axes([0.155, 0.205, 0.37, 0.5]), fig.add_axes([0.62, 0.205, 0.37, 0.5])]
    vals = []
    lim = max(max(abs(by[f"A-{c}-{p}-{q.replace(' - ', 'm')}"][k]) for c in (13, 25) for p, *_ in P for q in CON
                  for k in ("lo95", "hi95")) * 100 * 1.06, 10)
    for ax, c in zip(axes, (13, 25)):
        band(ax)
        for i, q in enumerate(CON):
            for j, (p, pn, col, mk) in enumerate(P):
                r = by[f"A-{c}-{p}-{q.replace(' - ', 'm')}"]
                y = i + (j - 1) * 0.25
                ax.plot([100 * r["lo95"], 100 * r["hi95"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(100 * r["point"], y, marker=mk, color=col, ms=5.5, mec="white", mew=0.8, ls="none", zorder=3,
                        label=pn if (i == 0 and c == 13) else None)
                vals.append((f"{q}, {pn}", r, f"c = {c}"))
        ax.set_xlim(-lim, lim)
        ax.set_ylim(2.55, -0.55)
        ax.set_yticks(range(3))
        ax.set_yticklabels([CLAB[q] for q in CON] if c == 13 else [])
        tick_fmt(ax)
        w, x_, s = (by[f"A-{c}-{p}-M4"] for p in ("wi", "cr", "st"))
        ax.set_title(f"SmolVLA, c = {c} calls ({10 * c} env steps)\n"
                     f"within {w['n_pairs']:,} pairs / {w['n_scenes']} scenes; cross {x_['n_pairs']:,} / "
                     f"{x_['n_scenes']};\nsame-task {s['n_pairs']:,} / {s['n_scenes']}", fontsize=7.5)
        ax.set_xlabel("difference in AUROC (points, ×100)")
    fig.suptitle("Vision by pairing (exploratory). LSTM monitors M4 = A+P, M6 = A+P+V₀, M7 = A+P+V₀+Vₜ;\n"
                 "A = executed action chunk, P = proprioception, V₀ / Vₜ = image features of call 0 / of the current "
                 "call;\nscore = running max over calls 0..c−1; mean of 3 training seeds", fontsize=7.5, y=0.995)
    from matplotlib.patches import Patch
    h, l = axes[0].get_legend_handles_labels()
    h.append(Patch(color="#e6e6e6", lw=0))
    l.append("±δ = ±3 points")
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.55, 0.0),
               title="pairs (failure vs success, same task, same test fold); 95% CI: scene bootstrap within task",
               title_fontsize=7)
    drawn = plotted(axes)
    save(fig, fout, "fig_p2_pairing")
    values_file(vals, vout / "fig_p2_pairing_values.csv")
    return drawn, vals


def plotted(axes):
    """Every line and marker drawn in the panels, read back from the figure: x and y data, colour, marker, width."""
    return [[(tuple(map(float, l.get_xdata())), tuple(map(float, l.get_ydata())), l.get_color(), l.get_marker(),
              l.get_markersize(), l.get_linewidth()) for l in ax.get_lines()]
            + [(tuple(map(tuple, p.get_patch_transform().transform(p.get_path().vertices).tolist())),
                p.get_facecolor()) for p in ax.patches] for ax in axes]


def check_layout(fig, groups):
    """Stop if a text or legend leaves the figure or if two of the given groups of artists overlap."""
    fig.canvas.draw()
    rr = fig.canvas.get_renderer()
    fb = fig.bbox
    boxes = []
    for name, arts in groups.items():
        for a in arts:
            if not a.get_visible() or (hasattr(a, "get_text") and not a.get_text()):
                continue
            b = a.get_window_extent(rr)
            assert b.x0 >= fb.x0 - 0.5 and b.y0 >= fb.y0 - 0.5 and b.x1 <= fb.x1 + 0.5 and b.y1 <= fb.y1 + 0.5, \
                f"layout: {name} is clipped ({b} outside {fb})"
            boxes.append((name, b))
    for i, (n1, b1) in enumerate(boxes):
        for n2, b2 in boxes[i + 1:]:
            if n1 != n2:
                assert not b1.overlaps(b2), f"layout: {n1} overlaps {n2}"


def fig_pairing_poster(T: Table, fout: Path, vout: Path, ref):
    """Poster variant of fig_p2_pairing: same data, colours, markers, band and panels, designed 4.4 in wide with the
    font sizes in points of the 7-in figure; no title in the figure (the poster caption carries policy, monitors and
    scoring); panel titles on two lines."""
    style(8)
    by = {r["id"]: r for r in T.rows}
    P = [("wi", "within-scene", OI["blue"], "o"), ("cr", "cross-scene", OI["orange"], "s"),
         ("st", "same-task", OI["green"], "^")]
    lab = {"M6 - M4": "M6 − M4\n(initial\nimage)", "M7 - M6": "M7 − M6\n(continued\nvision)",
           "M7 - M4": "M7 − M4\n(total\nvision)"}
    W, H = 4.4, 3.2
    fig = plt.figure(figsize=(W, H))
    x0, w, g, bot, top = 0.68, 1.62, 0.32, 0.88, 0.40          # inches: left edge, panel width, gap, bottom, top
    axes = [fig.add_axes([(x0 + k * (w + g)) / W, bot / H, w / W, (H - bot - top) / H]) for k in (0, 1)]
    vals = []
    lim = max(max(abs(by[f"A-{c}-{p}-{q.replace(' - ', 'm')}"][k]) for c in (13, 25) for p, *_ in P for q in CON
                  for k in ("lo95", "hi95")) * 100 * 1.06, 10)
    for ax, c in zip(axes, (13, 25)):
        band(ax)
        for i, q in enumerate(CON):
            for j, (p, pn, col, mk) in enumerate(P):
                r = by[f"A-{c}-{p}-{q.replace(' - ', 'm')}"]
                y = i + (j - 1) * 0.25
                ax.plot([100 * r["lo95"], 100 * r["hi95"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(100 * r["point"], y, marker=mk, color=col, ms=5.5, mec="white", mew=0.8, ls="none", zorder=3,
                        label=pn if (i == 0 and c == 13) else None)
                vals.append((f"{q}, {pn}", r, f"c = {c}"))
        ax.set_xlim(-lim, lim)
        ax.set_ylim(2.55, -0.55)
        ax.set_yticks(range(3))
        ax.set_yticklabels([lab[q] for q in CON] if c == 13 else [])
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(10))
        ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(5))
        tick_fmt(ax)
        w_, x_ = by[f"A-{c}-wi-M4"], by[f"A-{c}-cr-M4"]
        ax.set_title(f"c = {c} calls ({10 * c} env steps)\n"
                     f"within {w_['n_pairs']:,}/{w_['n_scenes']}, cross {x_['n_pairs']:,}/{x_['n_scenes']}",
                     fontsize=7.5)
    xl = fig.text((x0 + w + g / 2) / W, (bot - 0.36) / H, "difference in AUROC (points, ×100)",
                  ha="center", va="center", fontsize=8)
    from matplotlib.patches import Patch
    h, l = axes[0].get_legend_handles_labels()
    h.append(Patch(color="#e6e6e6", lw=0))
    l.append("±δ = ±3 points")
    leg = fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=((x0 + w + g / 2) / W, 0.0),
                     title="pairs (failure vs success, same task); 95% CI: scene bootstrap", title_fontsize=7,
                     handlelength=1.4, columnspacing=1.0, handletextpad=0.5, borderaxespad=0.1)
    tl = [t for ax in axes for t in ax.get_xticklabels() if abs(t.get_position()[0]) <= lim]   # drawn ticks only
    check_layout(fig, {"panel title 1": [axes[0].title], "panel title 2": [axes[1].title],
                       "row labels": axes[0].get_yticklabels(), "x tick labels": tl, "x label": [xl],
                       "legend": [leg], "panel 1": [axes[0]], "panel 2": [axes[1]]})
    drawn = plotted(axes)
    assert drawn == ref[0], "poster pairing figure: plotted values differ from fig_p2_pairing"
    assert [(a, r["id"], b) for a, r, b in vals] == [(a, r["id"], b) for a, r, b in ref[1]]
    save(fig, fout, "fig_p2_pairing_poster")
    values_file(vals, vout / "fig_p2_pairing_poster_values.csv")


def fig_policies(T: Table, fout: Path, vout: Path):
    style(8)
    by = {r["id"]: r for r in T.rows}
    POL = [("SmolVLA", "A-{c}-wi-{q}", OI["blue"], "o"), ("π0.5", "F-{cp}-{q}", OI["vermillion"], "D")]
    fig = plt.figure(figsize=(7.0, 3.9))
    axes = [fig.add_axes([0.155, 0.205, 0.37, 0.5]), fig.add_axes([0.62, 0.205, 0.37, 0.5])]
    vals = []
    ids = [t.format(c=c, cp=2 * c, q=q.replace(" - ", "m")) for c in (13, 25) for _, t, *_ in POL for q in CON]
    lim = max(max(abs(by[i][k]) for i in ids for k in ("lo95", "hi95")) * 100 * 1.06, 10)
    for ax, c in zip(axes, (13, 25)):
        band(ax)
        for i, q in enumerate(CON):
            for j, (pn, t, col, mk) in enumerate(POL):
                r = by[t.format(c=c, cp=2 * c, q=q.replace(" - ", "m"))]
                y = i + (j - 0.5) * 0.3
                ax.plot([100 * r["lo95"], 100 * r["hi95"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(100 * r["point"], y, marker=mk, color=col, ms=5.5, mec="white", mew=0.8, ls="none", zorder=3,
                        label=pn if (i == 0 and c == 13) else None)
                vals.append((f"{q}, {pn}", r, f"{10 * c} env steps"))
        ax.set_xlim(-lim, lim)
        ax.set_ylim(2.55, -0.55)
        ax.set_yticks(range(3))
        ax.set_yticklabels([CLAB[q] for q in CON] if c == 13 else [])
        tick_fmt(ax)
        s, p = by[f"A-{c}-wi-M4"], by[f"F-{2 * c}-M4"]
        ax.set_title(f"{10 * c} env steps, within-scene pairs\n"
                     f"SmolVLA c = {c} calls: {s['n_pairs']:,} pairs / {s['n_scenes']} scenes\n"
                     f"π0.5 c′ = {2 * c} calls: {p['n_pairs']} pairs / {p['n_scenes']} scenes", fontsize=7.5)
        ax.set_xlabel("difference in same-scene AUROC (points, ×100)")
    fig.suptitle("Two policies (exploratory). LSTM monitors M4 = A+P, M6 = A+P+V₀, M7 = A+P+V₀+Vₜ,\n"
                 "each trained on its own policy's rollouts of the same LIBERO-10 scenes;\n"
                 "score = running max over the calls before the cutoff; mean of 3 training seeds", fontsize=7.5,
                 y=0.995)
    from matplotlib.patches import Patch
    h, l = axes[0].get_legend_handles_labels()
    h.append(Patch(color="#e6e6e6", lw=0))
    l.append("±δ = ±3 points")
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.55, 0.0),
               title="policy (LIBERO-10, simulation); 95% CI: scene bootstrap within task", title_fontsize=7)
    save(fig, fout, "fig_p2_policies")
    values_file(vals, vout / "fig_p2_policies_values.csv")


def fig_update(T: Table, fout: Path, vout: Path):
    style(7)
    by = {r["id"]: r for r in T.rows}
    R = [("ΔUpdate = uF − uR\nc = 25 (main)", "D-main", "main"),
         ("uF − uR, c = 13", "D-13-main", "sec"),
         ("U-last: uF − uR, c = 25", "D-25-last", "sec"),
         ("uF − M4 (same scoring)\nc = 25", "D-25-uFmM4", "sec"),
         ("permuted within task", "D-diag-wt-uFmuR-scene", "ctl"),
         ("truth-free Bernoulli", "D-diag-bern-uFmuR-scene", "ctl"),
         ("permuted across tasks", "D-diag-glob-uFmuR-scene", "ctl")]
    W, H = 3.3, 3.7
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.445, 0.16, 0.53, 0.6])
    band(ax)
    st = {"main": dict(marker="D", color=OI["black"], ms=5.0, mfc=OI["black"], lw=1.9),
          "sec": dict(marker="o", color=OI["blue"], ms=4.2, mfc=OI["blue"], lw=1.2),
          "ctl": dict(marker="o", color=OI["grey"], ms=4.2, mfc="white", lw=1.2)}
    vals = []
    ys = [0, 1.05, 2.0, 3.05, 5.15, 6.05, 6.95]
    for y, (lab, id, kind) in zip(ys, R):
        r = by[id]
        s = st[kind]
        ax.plot([100 * r["lo95"], 100 * r["hi95"]], [y, y], color=s["color"], lw=s["lw"], solid_capstyle="round",
                zorder=2)
        ax.plot(100 * r["point"], y, marker=s["marker"], color=s["color"], mfc=s["mfc"], mec=s["color"], ms=s["ms"],
                ls="none", zorder=3)
        vals.append((lab.replace("\n", " "), r, ""))
    lim = max(abs(100 * by[id][k]) for _, id, _ in R for k in ("lo95", "hi95")) * 1.12
    ax.set_xlim(-lim, lim)
    ax.set_ylim(ys[-1] + 0.55, -0.85)
    ax.set_yticks(ys)
    ax.set_yticklabels([lab for lab, *_ in R])
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.text(0.0, -0.45, "not judged: a control failed", ha="center",  # just above the ΔUpdate row it labels
            va="center", fontsize=6.3, style="italic", bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none"),
            zorder=4)
    import matplotlib.transforms as mtr
    tr = mtr.blended_transform_factory(fig.transFigure, ax.transData)
    ax.axhline(3.75, color="#999999", lw=0.6, clip_on=False)
    fig.text(0.02, 4.35, "uF − uR, c = 25, U retrained\non control labels (seeds 3–12;\ndiagnosis, not pre-specified):",
             transform=tr, ha="left", va="center", fontsize=6.5, color="#333333")
    tick_fmt(ax)
    ax.set_xlabel("difference in same-scene AUROC\n(points, ×100)")
    d25, d13 = by["D-main"], by["D-13-main"]
    fig.text(0.02, 0.99, "One-update monitor U (exploratory). SmolVLA, LSTM;\n"
             "inputs A + P + V₀, image slot = V₀ (stale, uR) or Vₜ at\n"
             "the scoring call (fresh, uF); score = output at call c−1;\n"
             f"within-scene pairs: c = 25 calls (250 env steps) {d25['n_pairs']} /\n"
             f"{d25['n_scenes']} scenes; c = 13 (130 steps) {d13['n_pairs']:,} / {d13['n_scenes']}. Seeds 0–2.",
             ha="left", va="top", fontsize=6.6)
    fig.text(0.02, 0.008, "95% CI: scene bootstrap within task; grey band ±δ = ±3 points", ha="left", va="bottom",
             fontsize=6.3, color="#333333")
    save(fig, fout, "fig_p2_update")
    values_file(vals, vout / "fig_p2_update_values.csv")


# ------------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--res", default=str(Path(__file__).resolve().parents[1] / "results"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--fig-out", default=None)
    a = ap.parse_args()
    res, out = Path(a.res), Path(a.out)
    fout = Path(a.fig_out) if a.fig_out else out / "figures"
    out.mkdir(parents=True, exist_ok=True)
    S, T = Sources(res), Table()
    for blk in (block_a, block_b, block_c, block_d, block_e, block_f, block_g):
        blk(S, T)
    df = pd.DataFrame(T.rows, columns=COLS)
    assert df.id.is_unique
    df.to_csv(out / "official_table.csv", index=False, float_format="%.17g")
    markdown(T, out)
    ref = fig_pairing(T, fout, out)
    fig_pairing_poster(T, fout, out, ref)
    fig_policies(T, fout, out)
    fig_update(T, fout, out)
    sha = (lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest())
    (out / "run_info.json").write_text(json.dumps(dict(
        script="complementarity/scripts/p2_summary.py", script_sha256=sha(__file__),
        sources={f: sha(res / f) for f in sorted(S.used)}, n_rows=len(df),
        rows_per_block=df.groupby("block").size().to_dict(),
        note="pts columns = 100 x raw value, rounded once to one decimal; 0-1 columns are raw"), indent=1))
    print(df.groupby("block").size().to_string())
    print(f"{len(df)} rows -> {out / 'official_table.csv'}")


if __name__ == "__main__":
    main()
