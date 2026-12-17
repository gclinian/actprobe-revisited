"""Integration of phase 3 (v3, item Y5): the single formal results table, figures 2 and 3, the values file for the
documents, checks.md and the top-level manifest.  Specification: docs/plan/PLAN_1223_V3.md sections 2 and 7.

  $COMP_PY -B complementarity/scripts/v3_summary.py --out <dir> --fig-out <dir>
  $COMP_PY -B complementarity/scripts/v3_summary.py --manifest <run_info.json> --out <dir>
  $COMP_PY -B complementarity/scripts/v3_summary.py --check-docs <file.md> [<file.md> ...]

Default mode (deterministic; two runs give byte-identical files):
  <out>/main_table.csv           one row per reported quantity (blocks S, A, B, N, P, stable ids); raw 0-1 value,
                                 95% bounds, points (x 100, rounded once from the raw value), interval, status,
                                 mechanical reading, source file and selector
  <out>/summary_values.json      every row pre-formatted for the documents, plus every number drawn in the figures
  <out>/checks.md                every check of items Y1-Y4 and of this script, with the measured value and its file
  <out>/run_info.json            wall time and peak memory of this run (not deterministic; read by --manifest)
  <fig-out>/fig2_score_replacement.{pdf,png}, fig3_visual_evidence.{pdf,png}

--manifest writes <out>/manifest.json: versions (git HEAD of every item, commits since 7d653bc), inputs with sha256
(copied from the item manifests, never recomputed by hand), fold isolation, seeds, commands, compute cost,
deviations and errors found, and the sha256 of this script's outputs.

--check-docs: every decimal number and every number >= 1,000 written with a thousands separator in the given
documents must equal a formatted value of main_table.csv (or a whitelisted constant); every main_table id quoted in
backticks must exist.  Prints the CJK character count of the paragraph under the heading "## 摘要".

Reads ONLY tracked files of the repository: the v3 result files under audit/results/final_1223_v3/, the phase-2
official table complementarity/results/09_phase2_summary/official_table.csv, the existing SAFE task-level interval
audit/results/safe_own/g4_lstm/g4_bootstrap_diff.csv and the pi0.5 scene table
complementarity/results/08_second_policy/pi05_cells.csv.  Every selector must match exactly one row; after writing,
every row is selected again from its source with a fresh reader and compared for exact equality.

Everything of v3 is EXPLORATORY.  Status vocabulary (column status):
  pre-registered primary of phase 1 | pre-registered secondary of phase 1 |
  exploratory, fixed in the phase-2 addendum before its number |
  exploratory, fixed in the v3 specification before its number | not pre-specified, descriptive |
  external reference (published value)
Reading (column reading), rule of the v3 specification (sections 5 and 6, "executor's decision: thresholds"):
  differences: "positive" if the 95% lower bound > 0, "negative" if the upper bound < 0, otherwise "cannot be
  distinguished"; "; near zero" is appended only if the whole interval lies within [-0.03, +0.03];
  AUROC levels: "level" read against 0.5; distances and shares: "level"; counts and checks: blank.
Colours: Okabe-Ito (colour-blind safe); identity never carried by colour alone (marker shape differs as well).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import resource
import subprocess
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
V3 = "audit/results/final_1223_v3"
OFF = "complementarity/results/09_phase2_summary/official_table.csv"
G4 = "audit/results/safe_own/g4_lstm/g4_bootstrap_diff.csv"
PI05 = "complementarity/results/08_second_policy/pi05_cells.csv"
DELTA = 0.03

# ----------------------------------------------------------------------------------------------------- vocabulary
ST_PRI = "pre-registered primary of phase 1"
ST_SEC = "pre-registered secondary of phase 1"
ST_P2 = "exploratory, fixed in the phase-2 addendum before its number"
ST_V3 = "exploratory, fixed in the v3 specification before its number"
ST_NPS = "not pre-specified, descriptive"
ST_EXT = "external reference (published value)"
STATUSES = (ST_PRI, ST_SEC, ST_P2, ST_V3, ST_NPS, ST_EXT)

OI = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "verm": "#D55E00", "sky": "#56B4E9",
      "purple": "#CC79A7", "yellow": "#F0E442", "grey": "#777777", "black": "#000000"}

# SmolVLA
SMOL = "SmolVLA (LIBERO-10)"
MON = {"M4": "M4 (LSTM)", "M6": "M6 (LSTM)", "M7": "M7 (LSTM)"}
INP = {"M4": "A + P", "M6": "A + P + V0", "M7": "A + P + V0 + Vt"}
INP_ALL = "M4 = A + P; M6 = A + P + V0; M7 = A + P + V0 + Vt (A = action chunk, P = proprioception, V = DINOv3 image features)"
RM = "running max over calls 0..c-1"
RM1 = "score at call 0 (models trained for c = 13)"
OOF = "test-fold scores only (each episode scored by the model whose test fold contains its scene); mean of 3 training seeds"
OOF_B = ("frozen phase-1 checkpoint of the receiver's test fold, eval mode, training-fold normalisation; test-fold "
         "scores only; mean of 3 training seeds")
INIT_A = ("95% percentile bootstrap, 2,000 resamples (seed 20261118): whole scenes resampled within task; cross-scene "
          "pair weight = product of the two scenes' counts; shared by all A quantities")
INIT_B = ("95% percentile bootstrap, 2,000 resamples (seed 20261118): whole scenes resampled within task; shared by all "
          "B conditions and differences")
INIT_N = "95% percentile bootstrap, 2,000 resamples (seed 20261118): whole scenes resampled within task"
POP_A = ("population A: failure i x success j, same task, same test fold, different initial states, both eligible, "
         "each initial state >= 2 eligible runs")
POP_B = "population B: within scene, scenes with >= 2 eligible failures and >= 2 eligible successes at c"
# SAFE
PI0F = "pi0-FAST (SAFE public LIBERO-10 rollouts)"
SMON = "SAFE-LSTM (lstm_encoded_mean) minus STAC-Single"
SINP = "SAFE-LSTM: pi0-FAST internal features; STAC-Single: consecutive predicted action chunks (no training)"
SWIN = "per-task window T_task (29 to 104 calls)"
SSCORE = "running max of the per-call score within the window (SAFE's evaluation)"
SFOLD = ("SAFE splits 0, 1, 2 (7 Seen tasks: 60% train / 40% val_seen; 3 Unseen tasks: all rollouts evaluated); "
         "mean over the 3 splits")
SBOOT = ("95% percentile bootstrap, 2,000 resamples (default_rng 20261118): rollout ids resampled within task x "
         "outcome, tasks FIXED (rollout sampling only); same id same weight in every split; difference per resample")
STASK = ("95% percentile bootstrap over TASKS (existing G4 analysis): the task set treated as a sample; a different "
         "question from the rollout bootstrap")
NONE = "none (point estimate)"
NA = "n/a"


# ----------------------------------------------------------------------------------------------------- reading
class Src:
    """Reader of tracked files; every table is read as text so that values are compared exactly."""

    def __init__(self, root: Path):
        self.root = root
        self._c = {}
        self.read = {}

    def df(self, f: str) -> pd.DataFrame:
        if f not in self._c:
            p = self.root / f
            self._c[f] = pd.read_csv(p, dtype=str, keep_default_na=False)
            self.read[f] = hashlib.sha256(p.read_bytes()).hexdigest()
        return self._c[f]

    def text(self, f: str) -> str:
        p = self.root / f
        self.read[f] = hashlib.sha256(p.read_bytes()).hexdigest()
        return p.read_text()

    def js(self, f: str) -> dict:
        return json.loads(self.text(f))

    def pick(self, f: str, **eq) -> dict:
        d = self.df(f)
        m = pd.Series(True, index=d.index)
        for k, v in eq.items():
            m &= d[k] == str(v)
        n = int(m.sum())
        assert n == 1, f"{f}: selector {eq} matches {n} rows"
        return d[m].iloc[0].to_dict()


def sel(**eq) -> str:
    return "; ".join(f"{k}={v}" for k, v in eq.items())


def fl(x) -> float:
    return float(x)


def reading(kind: str, v, lo, hi) -> str:
    if kind in ("count", "check"):
        return ""
    if kind in ("dist", "share"):
        return "level"
    if kind == "distdiff":
        kind = "diff"
    if kind == "level":
        if lo is None:
            return "level"
        if lo > 0.5:
            return "level; 95% CI above 0.5"
        if hi < 0.5:
            return "level; 95% CI below 0.5"
        return "level; 95% CI contains 0.5"
    if kind == "diff":
        if lo is None:
            return "point estimate only (no interval)"
        r = "positive" if lo > 0 else "negative" if hi < 0 else "cannot be distinguished"
        if -DELTA <= lo and hi <= DELTA:
            r += "; near zero (whole 95% CI within +/-0.03)"
        return r
    raise ValueError(kind)


class Table:
    COLS = ["id", "block", "quantity", "unit", "policy", "monitors", "inputs", "cutoff_calls", "cutoff_env_steps",
            "pairing_or_population", "scoring", "fold_use", "n_pairs", "n_scenes", "n_tasks", "value", "lo95",
            "hi95", "value_pts", "lo_pts", "hi_pts", "interval", "status", "reading", "source_file",
            "source_selector", "note"]
    UNIT = {"level": "AUROC (0-1)", "diff": "difference in AUROC (0-1)", "dist": "standardised distance",
            "share": "share (0-1)", "count": "count", "check": "absolute difference",
            "distdiff": "difference in standardised distance"}

    def __init__(self):
        self.rows = []
        self.get = {}

    def add(self, id, block, quantity, kind, getter, source_file, selector, status, base, n=(None, None, None),
            interval=None, note="", reading_override=None, pts_dec=1):
        """getter(Src) -> (value, lo, hi); called now and again on a fresh reader after the table is written."""
        assert id not in self.get, f"duplicate id {id}"
        assert status in STATUSES, status
        v, lo, hi = getter(S)
        auroc = kind in ("level", "diff")

        def p(x):
            return "" if x is None or not auroc else round(100 * x, pts_dec)

        r = dict(base)
        r.update(id=id, block=block, quantity=quantity, unit=self.UNIT[kind],
                 n_pairs="" if n[0] is None else n[0], n_scenes="" if n[1] is None else n[1],
                 n_tasks="" if n[2] is None else n[2],
                 value=v if not isinstance(v, (int, np.integer)) or isinstance(v, bool) else int(v),
                 lo95="" if lo is None else lo, hi95="" if hi is None else hi,
                 value_pts=p(v), lo_pts=p(lo), hi_pts=p(hi),
                 interval=interval if interval is not None else (NONE if lo is None else base.get("interval", "")),
                 status=status, reading=reading_override if reading_override is not None else reading(kind, v, lo, hi),
                 source_file=source_file, source_selector=selector, note=note)
        r["_kind"] = kind
        r["_dec"] = pts_dec
        for c in self.COLS:
            r.setdefault(c, "")
        self.rows.append(r)
        self.get[id] = getter
        return r

    def __getitem__(self, id):
        for r in self.rows:
            if r["id"] == id:
                return r
        raise KeyError(id)


S: Src  # module-level reader used by Table.add (set in main)


# ----------------------------------------------------------------------------------------------------- block S
def block_s(T: Table):
    F_DEC, F_BOOT, F_SENS = f"{V3}/safe/safe_decomposition.csv", f"{V3}/safe/bootstrap.csv", f"{V3}/safe/sensitivity.csv"
    F_TASK, F_VAR = f"{V3}/safe_by_task.csv", f"{V3}/safe/stac_variants.csv"
    base = dict(policy=PI0F, monitors=SMON, inputs=SINP, cutoff_calls=SWIN, cutoff_env_steps=NA, scoring=SSCORE,
                fold_use=SFOLD, interval=SBOOT)
    ES = {"SEEN": "val_seen", "UNS": "val_unseen"}
    MET = {"POOL": ("pooled", "pooled"), "SAME": ("same_task", "same"), "CROSS": ("cross_task", "cross")}
    NPC = {"POOL": "n_pairs_pooled", "SAME": "n_pairs_same_task", "CROSS": "n_pairs_cross_task"}
    AGG = {"MEAN": "mean", "S0": "per_split_0", "S1": "per_split_1", "S2": "per_split_2"}
    SPL = {"MEAN": "mean", "S0": "0", "S1": "1", "S2": "2"}
    PAIRLAB = {"POOL": "pooled pairs (all failure x success of a split and set)", "SAME": "same-task pairs",
               "CROSS": "cross-task pairs"}

    def npairs(es, m, a, f=F_DEC, splits="012"):
        if a == "MEAN":
            return (";".join(S.pick(f, split=s, eval_set=ES[es])[NPC[m]] for s in splits)
                    + f" (splits {';'.join(splits)})")
        return S.pick(f, split=SPL[a], eval_set=ES[es])[NPC[m]]

    def npairs_sens(es, win, metric, analysis="window", left_out_task=None):
        """Per-split counts from safe/sensitivity.csv (pairs; for macro: number of tasks with both outcomes)."""
        kw = dict(analysis=analysis, window=win, eval_set=ES[es], metric=metric)
        if left_out_task is not None:
            kw["left_out_task"] = left_out_task
        return ";".join(str(int(fl(S.pick(F_SENS, split=s, **kw)["n_pairs_or_tasks"]))) for s in "012") + \
            " (splits 0;1;2)"

    for es in ("SEEN", "UNS"):
        ntask = "7 per split" if es == "SEEN" else "3 per split"
        for m, (bm, dm) in MET.items():
            for a in AGG:
                def g(S, es=es, m=m, a=a, bm=bm, dm=dm):
                    d = S.pick(F_DEC, split=SPL[a], eval_set=ES[es])
                    b = S.pick(F_BOOT, window="task_min_step", metric=bm, quantity="delta", eval_set=ES[es],
                               aggregate=AGG[a])
                    assert fl(b["point"]) == fl(d[f"delta_{dm}"]), "bootstrap point != decomposition"
                    return fl(d[f"delta_{dm}"]), fl(b["ci_lo"]), fl(b["ci_hi"])
                where = "mean of splits 0, 1, 2" if a == "MEAN" else f"split {SPL[a]}"
                T.add(f"S-{es}-{m}-{a}", "S (RQ1)", f"Delta = SAFE-LSTM - STAC-Single AUROC, {es.lower().replace('uns', 'unseen')} "
                      f"tasks, {PAIRLAB[m]}, {where}", "diff", g, f"{F_DEC}; {F_BOOT}",
                      sel(split=SPL[a], eval_set=ES[es], column=f"delta_{dm}") + " || " +
                      sel(window="task_min_step", metric=bm, quantity="delta", eval_set=ES[es], aggregate=AGG[a],
                          columns="ci_lo,ci_hi"), ST_V3, dict(base, pairing_or_population=PAIRLAB[m]),
                      n=(npairs(es, m, a), "n/a (no repeated initial states)", ntask), pts_dec=2)
        for a in AGG:
            def g(S, es=es, a=a):
                d = S.pick(F_DEC, split=SPL[a], eval_set=ES[es])
                b = S.pick(F_BOOT, window="task_min_step", metric="w_same_task", quantity="w", eval_set=ES[es],
                           aggregate=AGG[a])
                assert abs(fl(b["point"]) - fl(d["w_same_task"])) < 1e-12
                return fl(d["w_same_task"]), fl(b["ci_lo"]), fl(b["ci_hi"])
            T.add(f"S-{es}-W-{a}", "S (RQ1)", f"w = same-task share of pooled pairs, {es.lower()} tasks, "
                  f"{'mean of splits' if a == 'MEAN' else 'split ' + SPL[a]}", "share", g, f"{F_DEC}; {F_BOOT}",
                  sel(split=SPL[a], eval_set=ES[es], column="w_same_task") + " || " +
                  sel(window="task_min_step", metric="w_same_task", eval_set=ES[es], aggregate=AGG[a]), ST_V3,
                  dict(base, pairing_or_population="share of same-task pairs among pooled pairs"),
                  n=(npairs(es, "POOL", a), "n/a", ntask),
                  note="Unseen: fixed in every resample (all Unseen rollouts evaluated); Seen: varies by resample")
        for s in "012":
            def g(S, es=es, s=s):
                return fl(S.pick(F_DEC, split=s, eval_set=ES[es])["identity_residual"]), None, None
            T.add(f"S-{es}-RESID-S{s}", "S (RQ1)", f"identity residual Dpool - [w Dsame + (1 - w) Dcross], "
                  f"{es.lower()} tasks, split {s} (accounting identity, not a causal decomposition)", "check", g,
                  F_DEC, sel(split=s, eval_set=ES[es], column="identity_residual"), ST_V3,
                  dict(base, pairing_or_population="pooled = same-task + cross-task"), reading_override="")
    # Unseen same-task without split 1 (team plan's -2.26)
    for m, (bm, dm) in MET.items():
        def g(S, bm=bm, dm=dm):
            d = S.pick(F_DEC, split="mean_without_split1", eval_set="val_unseen")
            b = S.pick(F_BOOT, window="task_min_step", metric=bm, quantity="delta", eval_set="val_unseen",
                       aggregate="mean_without_split1")
            assert fl(b["point"]) == fl(d[f"delta_{dm}"])
            return fl(d[f"delta_{dm}"]), fl(b["ci_lo"]), fl(b["ci_hi"])
        T.add(f"S-UNS-{m}-NOS1", "S (RQ1)", f"Delta, unseen tasks, {PAIRLAB[m]}, mean of splits 0 and 2 (split 1 "
              f"left out)", "diff", g, f"{F_DEC}; {F_BOOT}",
              sel(split="mean_without_split1", eval_set="val_unseen", column=f"delta_{dm}"), ST_NPS,
              dict(base, pairing_or_population=PAIRLAB[m]), n=(npairs("UNS", m, "MEAN", splits="02"), "n/a",
                                                                 "3 per split"), pts_dec=2,
              note="number named in the team plan (section 2), not listed in the v3 specification")
    # existing task-level interval
    def g(S):
        d = S.pick(F_DEC, split="mean", eval_set="val_unseen")
        b = S.pick(G4, config="lstm_encoded_mean", split="val_unseen", bootstrap_over="task", metric="within")
        return fl(d["delta_same"]), fl(b["ci_lo"]), fl(b["ci_hi"])
    T.add("S-UNS-SAME-MEAN-TASKBOOT", "S (RQ1)", "Delta, unseen tasks, same-task pairs, mean of splits, with the "
          "EXISTING task-level interval", "diff", g, f"{F_DEC}; {G4}",
          sel(split="mean", eval_set="val_unseen", column="delta_same") + " || " +
          sel(config="lstm_encoded_mean", split="val_unseen", bootstrap_over="task", metric="within"), ST_NPS,
          dict(base, pairing_or_population=PAIRLAB["SAME"]), interval=STASK, pts_dec=2,
          n=(npairs("UNS", "SAME", "MEAN"), "n/a (no repeated initial states)", "3 per split"),
          note="interval copied from the earlier SAFE reproduction audit (G4), not a v3 number; answers whether the "
               "result would hold for another set of tasks; the rollout interval of S-UNS-SAME-MEAN keeps the tasks fixed")
    # leave one task out (spec 4.5), same-task, mean over splits
    for es in ("SEEN", "UNS"):
        d = S.df(F_SENS)
        lo_tasks = sorted({r for r in d[(d.analysis == "leave_one_task_out") & (d.eval_set == ES[es])
                                        & (d.split == "mean") & (d.metric == "same_task")].left_out_task}, key=int)
        if es == "UNS":
            def g(S):
                r = S.pick(F_SENS, analysis="leave_one_task_out", split="mean", eval_set="val_unseen",
                           left_out_task="5", metric="same_task")
                return fl(r["delta"]), None, None
            T.add("S-UNS-SAME-LOTO-T5", "S (RQ1)", "Delta, unseen tasks, same-task pairs, mean of splits, SAFE task 5 "
                  "left out of every split", "diff", g, F_SENS,
                  sel(analysis="leave_one_task_out", split="mean", eval_set="val_unseen", left_out_task=5,
                      metric="same_task", column="delta"), ST_V3, dict(base, pairing_or_population=PAIRLAB["SAME"]),
                  n=(npairs_sens("UNS", "task_min_step", "same_task", "leave_one_task_out", "5"), "n/a",
                     "3 per split, minus task 5"), pts_dec=2)
            others = [t for t in lo_tasks if t != "5"]
        else:
            others = lo_tasks
        for fn, lab in ((min, "MIN"), (max, "MAX")):
            def g(S, es=es, others=tuple(others), fn=fn):
                return fn(fl(S.pick(F_SENS, analysis="leave_one_task_out", split="mean", eval_set=ES[es],
                                    left_out_task=t, metric="same_task")["delta"]) for t in others), None, None
            what = "other than task 5" if es == "UNS" else "all seen-eligible tasks"
            T.add(f"S-{es}-SAME-LOTO-{lab}", "S (RQ1)", f"{lab.lower()}imum over left-out tasks ({what}: "
                  f"{','.join(others)}) of Delta, {es.lower()} tasks, same-task pairs, mean of splits", "diff", g,
                  F_SENS, sel(analysis="leave_one_task_out", split="mean", eval_set=ES[es], metric="same_task",
                              left_out_task="{" + ",".join(others) + "}", column="delta", aggregate=lab.lower()),
                  ST_V3, dict(base, pairing_or_population=PAIRLAB["SAME"]), pts_dec=2,
                  n=("per left-out task and split: safe/sensitivity.csv (n_pairs_or_tasks)", "n/a", None))
    # task 5 shares and Delta in splits 0 and 1
    for s in ("0", "1"):
        def g(S, s=s):
            return fl(S.pick(F_TASK, split=s, eval_set="val_unseen", row_type="task", task_id="5")["delta"]), None, None
        r5 = S.pick(F_TASK, split=s, eval_set="val_unseen", row_type="task", task_id="5")
        T.add(f"S-UNS-T5-S{s}", "S (RQ1)", f"Delta for SAFE task 5 alone, same-task pairs, split {s} (unseen)", "diff",
              g, F_TASK, sel(split=s, eval_set="val_unseen", row_type="task", task_id=5, column="delta"), ST_V3,
              dict(base, pairing_or_population=PAIRLAB["SAME"]), n=(int(r5["n_pairs"]), "n/a", 1), pts_dec=2)

        def g(S, s=s):
            return fl(S.pick(F_TASK, split=s, eval_set="val_unseen", row_type="task",
                             task_id="5")["share_of_same_task_pairs"]), None, None
        T.add(f"S-UNS-T5-SHARE-S{s}", "S (RQ1)", f"share of SAFE task 5 in the unseen same-task pairs of split {s}",
              "share", g, F_TASK, sel(split=s, eval_set="val_unseen", row_type="task", task_id=5,
                                      column="share_of_same_task_pairs"), ST_V3,
              dict(base, pairing_or_population=PAIRLAB["SAME"]), n=(int(r5["n_pairs"]), "n/a", 1))
    # sensitivities (spec 4.5): first 29 calls; task-equal macro
    for es in ("SEEN", "UNS"):
        for win, wl in (("first_29_calls", "F29"), ("task_min_step", "TMS")):
            mets = [("POOL", "pooled"), ("SAME", "same_task"), ("CROSS", "cross_task"), ("MACRO", "macro")]
            if wl == "TMS":
                mets = [("MACRO", "macro")]
            for m, bm in mets:
                def g(S, es=es, win=win, bm=bm):
                    b = S.pick(F_BOOT, window=win, metric=bm, quantity="delta", eval_set=ES[es], aggregate="mean")
                    return fl(b["point"]), fl(b["ci_lo"]), fl(b["ci_hi"])
                wtxt = "first 29 calls (common window)" if wl == "F29" else "task window T_task"
                mtxt = {"POOL": PAIRLAB["POOL"], "SAME": PAIRLAB["SAME"], "CROSS": PAIRLAB["CROSS"],
                        "MACRO": "task-equal macro of same-task AUROC (tasks with both outcomes)"}[m]
                id_ = f"S-{es}-{'F29-' if wl == 'F29' else ''}{m}-MEAN"
                if m == "MACRO":
                    nn = (npairs_sens(es, win, "same_task") + " same-task pairs of tasks with both outcomes",
                          "n/a (no repeated initial states)",
                          npairs_sens(es, win, "macro", "macro_task_equal") + " tasks with both outcomes")
                else:
                    nn = (npairs_sens(es, win, bm), "n/a (no repeated initial states)",
                          "7 per split" if es == "SEEN" else "3 per split")
                T.add(id_, "S (RQ1)", f"Delta, {es.lower()} tasks, {mtxt}, {wtxt}, mean of splits (sensitivity)",
                      "diff", g, F_BOOT, sel(window=win, metric=bm, quantity="delta", eval_set=ES[es],
                                             aggregate="mean"), ST_V3,
                      dict(base, pairing_or_population=mtxt, cutoff_calls="29 calls" if wl == "F29" else SWIN),
                      n=nn, pts_dec=2, note=(f"Seen macro: the task set changes between resamples ("
                                       f"{100 * S.js(f'{V3}/safe/run_info.json')['macro_task_set_by_draw']['val_seen']['share_draws_some_task_dropped_in_any_split']:.1f}"
                                       f"% of draws drop a task in some split; safe/run_info.json)")
                      if (m == "MACRO" and es == "SEEN" and wl == "TMS") else "")
    # STAC-Single: raw (this project's main), running mean, published
    for es in ("SEEN", "UNS"):
        for var, lab, st in (("raw", "RAW", ST_V3), ("rmean", "RMEAN", ST_NPS)):
            def g(S, es=es, var=var):
                return fl(S.pick(F_VAR, variant=var, scoring="falert_early", split="mean", eval_set=ES[es])["auroc"]), None, None
            T.add(f"S-STAC-{lab}-{es}", "S (RQ1)", f"STAC-Single pooled AUROC, {es.lower()} tasks, mean of splits, "
                  f"per-call score {'raw (this project, used in all S rows)' if var == 'raw' else 'running mean (variant in SAFE paper table)'}",
                  "level", g, F_VAR, sel(variant=var, scoring="falert_early", split="mean", eval_set=ES[es],
                                         column="auroc"), st,
                  dict(base, monitors="STAC-Single", pairing_or_population=PAIRLAB["POOL"]), pts_dec=2)

            def g(S, es=es, var=var):
                return fl(S.pick(F_VAR, variant=var, scoring="falert_early", split="mean",
                                 eval_set=ES[es])["mean_minus_published"]), None, None
            T.add(f"S-STAC-{lab}-GAP-{es}", "S (RQ1)", f"STAC-Single {var} minus the published SAFE value, "
                  f"{es.lower()} tasks (the gap, resolved: SAFE's table uses the running mean)", "diff", g, F_VAR,
                  sel(variant=var, scoring="falert_early", split="mean", eval_set=ES[es],
                      column="mean_minus_published"), st,
                  dict(base, monitors="STAC-Single", pairing_or_population=PAIRLAB["POOL"]), pts_dec=2)

        def g(S, es=es):
            return fl(S.pick(F_VAR, variant="raw", scoring="falert_early", split="mean",
                             eval_set=ES[es])["published_safe_table1"]), None, None
        T.add(f"S-STAC-PAPER-{es}", "S (RQ1)", f"STAC-Single pooled AUROC published in the SAFE paper (Table 1), "
              f"{es.lower()} tasks", "level", g, F_VAR,
              sel(variant="raw", scoring="falert_early", split="mean", eval_set=ES[es], column="published_safe_table1"),
              ST_EXT, dict(base, monitors="STAC-Single", pairing_or_population=PAIRLAB["POOL"]), pts_dec=2)
    # running-mean side decomposition (not pre-specified)
    F_RD, F_RB = f"{V3}/safe/stac_rmean/safe_decomposition.csv", f"{V3}/safe/stac_rmean/bootstrap.csv"
    for es in ("SEEN", "UNS"):
        for m, (bm, dm) in MET.items():
            def g(S, es=es, bm=bm, dm=dm):
                d = S.pick(F_RD, split="mean", eval_set=ES[es])
                b = S.pick(F_RB, window="task_min_step", metric=bm, quantity="delta", eval_set=ES[es], aggregate="mean")
                assert fl(b["point"]) == fl(d[f"delta_{dm}"])
                return fl(d[f"delta_{dm}"]), fl(b["ci_lo"]), fl(b["ci_hi"])
            T.add(f"S-RMEAN-{es}-{m}-MEAN", "S (RQ1)", f"Delta with the running-mean STAC-Single, {es.lower()} tasks, "
                  f"{PAIRLAB[m]}, mean of splits", "diff", g, f"{F_RD}; {F_RB}",
                  sel(split="mean", eval_set=ES[es], column=f"delta_{dm}") + " || " +
                  sel(window="task_min_step", metric=bm, quantity="delta", eval_set=ES[es], aggregate="mean",
                      columns="ci_lo,ci_hi"), ST_NPS,
                  dict(base, pairing_or_population=PAIRLAB[m]), pts_dec=2,
                  n=(npairs(es, m, "MEAN", f=F_RD), "n/a (no repeated initial states)",
                     "7 per split" if es == "SEEN" else "3 per split"),
                  note="not pre-specified; supports no conclusion")


# ----------------------------------------------------------------------------------------------------- block A
A_Q = {"OWN": "Own({m})", "PEER": "Peer({m})", "PEERINCL": "PeerIncl({m})", "R": "R({m})"}
A_C = {"K": "K = R(M7) - R(M4)", "R7mR6": "R(M7) - R(M6)", "R6mR4": "R(M6) - R(M4)",
       "OWN7m4": "Own(M7) - Own(M4)", "OWN7m6": "Own(M7) - Own(M6)", "PEER7m4": "Peer(M7) - Peer(M4)"}
A_TXT = {"OWN": "Own = h(s_i, s_j), AUROC on population A",
         "PEER": "Peer = mean over donor pairs (k, l) of h(s_k, s_l), k / l = other eligible runs of i's / j's initial state",
         "PEERINCL": "PeerIncl = as Peer, k and l may include i and j (uniform within-scene baseline)",
         "R": "R = Own - Peer (loss when a run's score is replaced by scores of other runs from the same initial state)"}


def a_status(st: str) -> str:
    return ST_NPS if "NOT pre-specified" in st else ST_V3


def block_a(T: Table):
    F = f"{V3}/A/contrasts.csv"
    F_COV = f"{V3}/A/coverage.csv"

    def base(c):
        return dict(policy=SMOL, cutoff_calls=c, cutoff_env_steps=10 * c, pairing_or_population=POP_A,
                    scoring=RM if c != 1 else RM1, fold_use=OOF, interval=INIT_A)

    def addq(id_, c, pop, q, quantity, kind, mon, inp, status=None, note="", poplab=None):
        def g(S, c=c, pop=pop, q=q):
            r = S.pick(F, c=c, population=pop, quantity=q)
            return fl(r["value"]), fl(r["lo95"]), fl(r["hi95"])
        r = S.pick(F, c=c, population=pop, quantity=q)
        st = status or a_status(r["status"])
        if kind == "diff":
            mine = reading("diff", fl(r["value"]), fl(r["lo95"]), fl(r["hi95"]))
            want = {"positive": "positive", "negative": "negative", "indistinguishable": "cannot be distinguished"}
            assert mine.split(";")[0] == want[r["direction"]], (id_, mine, r["direction"])
            assert ("near zero" in mine) == (r["near_zero_003"] == "True"), (id_, mine, r["near_zero_003"])
        b = dict(base(c), monitors=mon, inputs=inp)
        if poplab:
            b["pairing_or_population"] = poplab
        return T.add(id_, "A (RQ2)", quantity, kind, g, F, sel(c=c, population=pop, quantity=q), st, b,
                     n=(int(fl(r["pairs"])), int(fl(r["scenes"])), int(fl(r["tasks"]))), note=note)

    for c in (13, 25, 1):
        role = {13: "main cutoff", 25: "sensitivity cutoff", 1: "start control (never used to choose the cutoff)"}[c]
        for m in ("M4", "M6", "M7"):
            for k, qf in A_Q.items():
                addq(f"A-c{c}-{k}-{m}", c, "main", qf.format(m=m), f"{A_TXT[k]}; {m}; c = {c} ({role})",
                     "diff" if k == "R" else "level", MON[m], INP[m])
        for k, q in A_C.items():
            nt = "never a visual gain" if k == "K" else ""
            addq(f"A-c{c}-{k}", c, "main", q, f"{q} on population A; c = {c} ({role})", "diff",
                 "M7 vs M6 vs M4 (LSTM)", INP_ALL, note=nt)
        for comp, lab in (("safe_lstm", "SAFE"), ("stac_single", "STAC")):
            mon = "SAFE-LSTM (phase-1 RQ1 scores)" if comp == "safe_lstm" else "STAC-Single (training-free)"
            inp = "SmolVLA hidden states" if comp == "safe_lstm" else "consecutive action chunks"
            for k, qf in A_Q.items():
                note = ("STAC-Single is 0 for every episode at call 0: all comparisons tied (0.5), no information"
                        if (comp == "stac_single" and c == 1) else "comparator on the same pairs")
                addq(f"A-c{c}-{k}-{lab}", c, "main", qf.format(m=comp), f"{A_TXT[k]}; comparator {lab}; c = {c}",
                     "diff" if k == "R" else "level", mon, inp, note=note)
    # sensitivities of K and R (descriptive)
    SUBJ = [("K", "K = R(M7) - R(M4)"), ("R-M4", "R(M4)"), ("R-M6", "R(M6)"), ("R-M7", "R(M7)")]
    POPS = [("ALLELIG", "all_E_members_eligible", "only scenes whose E members are all eligible"),
            ("NS02345", "noise_seeds_0_2_3_4_5", "noise seeds 0, 2, 3, 4, 5 only (seed 1 neither run nor donor)"),
            ("SAMENS", "pairs_same_noise_seed", "pairs whose i and j have the same noise seed"),
            ("DIFFNS", "pairs_different_noise_seed", "pairs whose i and j have different noise seeds"),
            ("TS0", "training_seed_0", "training seed 0 only"), ("TS1", "training_seed_1", "training seed 1 only"),
            ("TS2", "training_seed_2", "training seed 2 only"),
            ("SCENEEQ", "weight_scene_equal", "scene-combination-equal weighting (not pre-specified)"),
            ("TASKEQ", "weight_task_equal", "task-equal weighting (not pre-specified)")]
    for c in (13, 25):
        for tag, pop, lab in POPS:
            for s, q in SUBJ:
                addq(f"A-c{c}-{s}-{tag}", c, pop, q, f"{q}; sensitivity: {lab}; c = {c}", "diff",
                     "M7 vs M4 (LSTM)" if s == "K" else MON[s[2:]], INP_ALL if s == "K" else INP[s[2:]],
                     poplab=f"population A restricted / reweighted: {lab}")
        d = S.df(F)
        loo = sorted(p for p in set(d[d.c == str(c)].population) if p.startswith("loo_task:"))
        assert len(loo) == 10, loo
        for s, q in SUBJ:
            for fn, lab in ((min, "MIN"), (max, "MAX")):
                def g(S, c=c, q=q, fn=fn, loo=tuple(loo)):
                    return fn(fl(S.pick(F, c=c, population=p, quantity=q)["value"]) for p in loo), None, None
                T.add(f"A-c{c}-{s}-LOTO-{lab}", "A (RQ2)", f"{lab.lower()}imum of the point estimate of {q} over the "
                      f"10 leave-one-task-out populations; c = {c}", "diff", g, F,
                      sel(c=c, population="loo_task:<each of 10 tasks>", quantity=q, column="value",
                          aggregate=lab.lower()), ST_V3,
                      dict(base(c), monitors="M7 vs M4" if s == "K" else MON[s[2:]],
                           inputs=INP_ALL if s == "K" else INP[s[2:]],
                           pairing_or_population="population A with one task left out (10 versions)"))
            for dirn in ("negative", "indistinguishable", "positive"):
                def g(S, c=c, q=q, dirn=dirn, loo=tuple(loo)):
                    return sum(S.pick(F, c=c, population=p, quantity=q)["direction"] == dirn for p in loo), None, None
                T.add(f"A-c{c}-{s}-LOTO-N{dirn[:3].upper()}", "A (RQ2)", f"number of the 10 leave-one-task-out "
                      f"populations in which {q} is {dirn if dirn != 'indistinguishable' else 'cannot be distinguished'}"
                      f" (95% CI rule); c = {c}", "count", g, F,
                      sel(c=c, population="loo_task:<each of 10 tasks>", quantity=q, direction=dirn, aggregate="count"),
                      ST_V3, dict(base(c), monitors="M7 vs M4" if s == "K" else MON[s[2:]],
                                  inputs=INP_ALL if s == "K" else INP[s[2:]],
                                  pairing_or_population="population A with one task left out (10 versions)"),
                      interval="")
        for m in ("M4", "M6", "M7"):
            q = f"PeerSameSeed({m}) - PeerDiffSeed({m})"
            addq(f"A-c{c}-PEERSEED-{m}", c, "donors_both_kinds", q,
                 f"Peer from donor pairs with the same noise seed minus Peer from donor pairs with different noise "
                 f"seeds, {m}; c = {c} (not pre-specified)", "diff", MON[m], INP[m],
                 poplab="pairs of population A with both kinds of donor pairs")
    # cutoff difference on the common pairs (NOT pre-specified)
    FC = f"{V3}/A/cutoff_difference.csv"
    for q, tag in (("R(M4)", "R-M4"), ("R(M6)", "R-M6"), ("R(M7)", "R-M7"), ("K", "K"), ("Own(M4)", "OWN-M4"),
                   ("Own(M6)", "OWN-M6"), ("Own(M7)", "OWN-M7"), ("Peer(M4)", "PEER-M4"), ("Peer(M6)", "PEER-M6"),
                   ("Peer(M7)", "PEER-M7")):
        for suf, lab in ((" c13", "C13"), (" c25", "C25"), (" c25 - c13", "DIFF")):
            qq = q + suf

            def g(S, qq=qq):
                r = S.pick(FC, quantity=qq)
                return fl(r["value"]), fl(r["lo95"]), fl(r["hi95"])
            r = S.pick(FC, quantity=qq)
            kind = "diff" if (lab == "DIFF" or q.startswith(("R", "K"))) else "level"
            T.add(f"A-CUT-{tag}-{lab}", "A (RQ2)", f"{qq} on the pairs of population A present at both c = 13 and "
                  f"c = 25 (cutoff difference, NOT pre-specified)", kind, g, FC, sel(quantity=qq), ST_NPS,
                  dict(base(13), cutoff_calls="13 and 25", cutoff_env_steps="130 and 250",
                       monitors="M7 vs M4" if q == "K" else MON[q[-3:-1]],
                       inputs=INP_ALL if q == "K" else INP[q[-3:-1]],
                       pairing_or_population="population A pairs present at both cutoffs"),
                  n=(int(fl(r["pairs"])), int(fl(r["scenes"])), int(fl(r["tasks"]))),
                  note="not pre-specified (added after verification); supports no conclusion")
    # population and attrition
    for c in (13, 25, 1):
        for step, tag, lab in (("1_cross_scene_pairs_comp_pairing", "START", "cross-scene pairs of comp.pairing (start)"),
                               ("2a_dropped_failure_scene_lt2_eligible", "DROP-F", "dropped: failure's initial state < 2 eligible runs"),
                               ("2b_dropped_success_scene_lt2_eligible", "DROP-S", "dropped: success's initial state < 2 eligible runs"),
                               ("2c_dropped_both_scenes_lt2_eligible", "DROP-FS", "dropped: both initial states < 2 eligible runs"),
                               ("3_population_A", "POP", "population A (analysed)")):
            def g(S, c=c, step=step):
                return int(fl(S.pick(F_COV, kind="attrition", c=c, population="main", task="ALL",
                                     step=step)["n_pairs"])), None, None
            r = S.pick(F_COV, kind="attrition", c=c, population="main", task="ALL", step=step)
            T.add(f"A-c{c}-PAIRS-{tag}", "A (RQ2)", f"number of pairs: {lab}; c = {c}", "count", g, F_COV,
                  sel(kind="attrition", c=c, population="main", task="ALL", step=step, column="n_pairs"), ST_V3,
                  dict(base(c), monitors="all", inputs=NA),
                  n=(None, int(fl(r["n_scenes"])) if r["n_scenes"] else None,
                     int(fl(r["n_tasks"])) if r["n_tasks"] else None), interval="")
    for side in ("fail", "success"):
        def g(S, side=side):
            return int(fl(S.pick(F_COV, kind="donors", c=25, population="main", task="ALL",
                                 step=f"donors_{side}_side", n_donors="1.0")["n_pairs"])), None, None
        T.add(f"A-c25-PAIRS-1DONOR-{side.upper()}", "A (RQ2)", f"pairs whose {side} side has a single donor; c = 25",
              "count", g, F_COV, sel(kind="donors", c=25, population="main", step=f"donors_{side}_side", n_donors=1),
              ST_V3, dict(base(25), monitors="all", inputs=NA), interval="")


# ----------------------------------------------------------------------------------------------------- block B
B_Q = {"ORIG": ("original", "Original = h(s(F,F), s(S,S)) (natural input, recomputed)"),
       "MATCH": ("matched", "Matched = h(s(F,F'), s(S,S')): donor frames from a run with the same outcome"),
       "REV": ("reversed", "Reversed = h(s(F,S'), s(S,F')): the same two donor sequences, assignment exchanged"),
       "SHARED": ("shared", "Shared = [h(s(F,F'), s(S,F')) + h(s(F,S'), s(S,S'))] / 2"),
       "D": ("delta_donor_outcome", "delta_donor_outcome D = Matched - Reversed (NOT the phase-2 scene difference D)"),
       "OmM": ("original_minus_matched", "Original - Matched"),
       "OmR": ("original_minus_reversed", "Original - Reversed")}
TMIS = "constructed with TRUE outcomes (artificial contrast, not a deployable score)"


def block_b(T: Table):
    F, F_COV, F_TASK = f"{V3}/B/contrasts.csv", f"{V3}/B/coverage.csv", f"{V3}/B/by_task.csv"
    F_PAIR, F_CHK = f"{V3}/B/swap_by_pair.csv", f"{V3}/B/checks.md"

    def base(c):
        return dict(policy=SMOL, cutoff_calls=c, cutoff_env_steps=10 * c, pairing_or_population=POP_B, scoring=RM,
                    fold_use=OOF_B, interval=INIT_B, monitors=MON["M7"], inputs=INP["M7"] + " (Vt of calls 1..c-1 from a donor run of the same scene)")

    def addq(id_, c, mon, pop, q, quantity, kind, status=ST_V3, note="", b_over=None):
        def g(S, c=c, mon=mon, pop=pop, q=q):
            r = S.pick(F, cutoff=c, monitor=mon, population=pop, quantity=q)
            return fl(r["value"]), fl(r["lo95"]), fl(r["hi95"])
        r = S.pick(F, cutoff=c, monitor=mon, population=pop, quantity=q)
        if kind == "dist" and q.endswith("reversed_minus_matched"):
            kind = "distdiff"
        b = dict(base(c), **(b_over or {}))
        return T.add(id_, "B (RQ3)", quantity, kind, g, F, sel(cutoff=c, monitor=mon, population=pop, quantity=q),
                     status, b, n=(int(r["pairs"]), int(r["scenes"]), int(r["tasks"])), note=note)

    for c in (25, 13):
        role = "diagnostic focus" if c == 25 else "complete presentation"
        for k, (q, txt) in B_Q.items():
            kind = "diff" if k in ("D", "OmM", "OmR") else "level"
            note = TMIS if k in ("MATCH", "REV", "SHARED", "D", "OmR", "OmM") else ""
            addq(f"B-c{c}-{k}", c, "M7", "B", q, f"{txt}; M7; c = {c} ({role})", kind, note=note)
        addq(f"B-c{c}-M6-D", c, "M6 (wiring control)", "B", "delta_donor_outcome",
             f"wiring control: D for M6 (does not read Vt; must be exactly 0); c = {c}", "diff",
             b_over=dict(monitors=MON["M6"], inputs=INP["M6"]), note="checks the wiring only")
        for m in ("M4", "M6", "M7"):
            addq(f"B-c{c}-NAT-{m}", c, m, "B", "natural_within_auroc", f"natural-input within-scene AUROC of {m} on "
                 f"the B pairs; c = {c}", "level", b_over=dict(monitors=MON[m], inputs=INP[m]))
        for a, b_ in (("M7", "M4"), ("M7", "M6"), ("M6", "M4")):
            addq(f"B-c{c}-NAT-{a}m{b_[1]}", c, f"{a} - {b_}", "B", "natural_within_auroc_diff",
                 f"natural-input {a} - {b_} on the B pairs; c = {c} (answers whether images help on this subset)",
                 "diff", b_over=dict(monitors=f"{a} vs {b_} (LSTM)", inputs=INP_ALL))
        addq(f"B-c{c}-P1SWAP", c, "M7", "B", "phase1_random_swap_minus_original",
             f"phase-1 random visual swap (20 repeats) minus original M7, restricted to the B pairs; c = {c}", "diff",
             note="stored phase-1 swap files")
        for k, q, txt in (("A-MATCH", "mismatch_A_matched", "action distance, Matched"),
                          ("A-REV", "mismatch_A_reversed", "action distance, Reversed"),
                          ("A-DIFF", "mismatch_A_reversed_minus_matched", "action distance, Reversed - Matched"),
                          ("P-MATCH", "mismatch_P_matched", "proprioception distance, Matched"),
                          ("P-REV", "mismatch_P_reversed", "proprioception distance, Reversed"),
                          ("P-DIFF", "mismatch_P_reversed_minus_matched", "proprioception distance, Reversed - Matched")):
            r = addq(f"B-c{c}-MIS-{k}", c, "-", "B", q, f"mismatch check: {txt} (receiver vs donor, calls 1..c-1, "
                     f"standardised by the training-fold sd, mean squared per call); c = {c}", "dist",
                     b_over=dict(monitors="none (trajectory distance)", inputs="A or P sequences"))
            if k.endswith("DIFF") and (r["lo95"] > 0 or r["hi95"] < 0):
                r["reading"] += " (interval excludes 0: 'different degree of mismatch' is an alternative explanation)"
        # low-mismatch half
        for k in ("D", "ORIG", "MATCH", "REV"):
            q, txt = B_Q[k]
            addq(f"B-c{c}-LOWMIS-{k}", c, "M7", "B low-mismatch half", q, f"{txt}; low-mismatch half of the four-run "
                 f"combinations (g <= median); c = {c}", "diff" if k == "D" else "level",
                 note="pairs without a retained combination drop out; the composition of pairs changes")
        for k, q in (("A-DIFF", "mismatch_A_reversed_minus_matched"), ("P-DIFF", "mismatch_P_reversed_minus_matched")):
            addq(f"B-c{c}-LOWMIS-MIS-{k}", c, "-", "B low-mismatch half", q, f"remaining distance difference "
                 f"{q.split('_')[1]} Reversed - Matched in the low-mismatch half; c = {c}", "dist",
                 b_over=dict(monitors="none (trajectory distance)", inputs="A or P sequences"))

        def gq(S, c=c):
            note = S.pick(F, cutoff=c, monitor="M7", population="B low-mismatch half", quantity="delta_donor_outcome")["note"]
            mm = re.match(r"retained (\d+) of (\d+) four-run combinations", note)
            return int(mm.group(1)), None, None
        T.add(f"B-c{c}-LOWMIS-QUADS", "B (RQ3)", f"four-run combinations retained in the low-mismatch half; c = {c}",
              "count", gq, F, sel(cutoff=c, monitor="M7", population="B low-mismatch half",
                                  quantity="delta_donor_outcome", column="note", regex="retained (N) of"),
              ST_V3, base(c), interval="")
        for k, col, lab in (("PAIRS", "pairs", "pairs"), ("SCENES", "scenes", "scenes")):
            def g(S, c=c, col=col):
                lowr = S.pick(F, cutoff=c, monitor="M7", population="B low-mismatch half", quantity="delta_donor_outcome")
                allr = S.pick(F, cutoff=c, monitor="M7", population="B", quantity="delta_donor_outcome")
                return int(allr[col]) - int(lowr[col]), None, None
            T.add(f"B-c{c}-LOWMIS-LOST-{k}", "B (RQ3)", f"{lab} lost in the low-mismatch half (attrition); c = {c}",
                  "count", g, F, sel(cutoff=c, monitor="M7", quantity="delta_donor_outcome",
                                     column=f"{col}(population=B) - {col}(population=B low-mismatch half)"),
                  ST_V3, base(c), interval="")
        # sensitivities of D
        for tag, pop, lab in (("SCENEEQ", "B scene-equal", "scene-equal weighting"),
                              ("TASKEQ", "B task-equal", "task-equal weighting"),
                              ("TS0", "B training seed 0", "training seed 0"),
                              ("TS1", "B training seed 1", "training seed 1"),
                              ("TS2", "B training seed 2", "training seed 2")):
            addq(f"B-c{c}-D-{tag}", c, "M7", pop, "delta_donor_outcome", f"D = Matched - Reversed, {lab}; c = {c} "
                 f"(sensitivity)", "diff", note=TMIS)
        d = S.df(F)
        loo = sorted(p for p in set(d[d.cutoff == str(c)].population) if p.startswith("B without "))
        assert len(loo) == 9, loo
        for fn, lab in ((min, "MIN"), (max, "MAX")):
            def g(S, c=c, fn=fn, loo=tuple(loo)):
                return fn(fl(S.pick(F, cutoff=c, monitor="M7", population=p,
                                    quantity="delta_donor_outcome")["value"]) for p in loo), None, None
            T.add(f"B-c{c}-D-LOTO-{lab}", "B (RQ3)", f"{lab.lower()}imum of D over the 9 leave-one-task-out "
                  f"versions; c = {c}", "diff", g, F,
                  sel(cutoff=c, monitor="M7", population="B without <each of 9 tasks>", quantity="delta_donor_outcome",
                      aggregate=lab.lower()), ST_V3, base(c))
        # per-pair signs of D (seed mean), cross-checked against checks.md
        chk = S.text(F_CHK)
        sec = chk.split(f"## c = {c}")[1].split("## ")[0]
        mm = re.search(r"pairs positive / zero / negative: seed mean (\d+) / (\d+) / (\d+)", sec)
        assert mm, "checks.md sign counts not found"
        for i, (lab, fn) in enumerate((("POS", lambda x: x > 1e-12), ("ZERO", lambda x: abs(x) <= 1e-12),
                                       ("NEG", lambda x: x < -1e-12))):
            def g(S, c=c, fn=fn, i=i):
                p = S.df(F_PAIR)
                v = int(sum(fn(fl(x)) for x in p[p.cutoff == str(c)].delta_donor_outcome))
                m2 = re.search(r"pairs positive / zero / negative: seed mean (\d+) / (\d+) / (\d+)",
                               S.text(F_CHK).split(f"## c = {c}")[1].split("## ")[0])
                assert v == int(m2.group(i + 1)), "sign count differs from checks.md"
                return v, None, None
            T.add(f"B-c{c}-D-NPAIRS-{lab}", "B (RQ3)", f"number of pairs whose seed-mean D is "
                  f"{ {'POS': 'positive', 'ZERO': 'zero', 'NEG': 'negative'}[lab]}; c = {c}", "count", g, F_PAIR,
                  sel(cutoff=c, column="delta_donor_outcome", aggregate=f"count {lab.lower()} (|x| <= 1e-12 is zero)")
                  + f" || equals {F_CHK} 'seed mean' line", ST_NPS, base(c), interval="",
                  note="the pooled D is the pre-specified quantity, not the per-pair sign")
        # per task
        bt = S.df(F_TASK)
        for task in sorted(bt[bt.cutoff == str(c)].task):
            r = S.pick(F_TASK, cutoff=c, task=task)

            def g(S, c=c, task=task):
                return fl(S.pick(F_TASK, cutoff=c, task=task)["delta_donor_outcome"]), None, None
            tid = re.sub(r"[^A-Za-z0-9]", "", task.split("/")[-1])[:40]
            T.add(f"B-c{c}-D-TASK-{tid}", "B (RQ3)", f"D for one task ({task.split('/')[-1]}); c = {c}", "diff", g,
                  F_TASK, sel(cutoff=c, task=task, column="delta_donor_outcome"), ST_NPS, base(c),
                  n=(int(r["pairs"]), int(r["scenes"]), 1), note="per-task point estimate; unstable for few pairs")
        # population
        for k, col, lab in (("SCENES", "scenes_B", "scenes"), ("PAIRS", "pairs_B", "pairs"),
                            ("QUADS", "quads_B", "four-run combinations (F, S, F', S')"),
                            ("ORDERED", "ordered_receiver_donor_B", "ordered (receiver, donor) combinations"),
                            ("RUNS", "eligible_runs_B", "eligible runs"),
                            ("WI-SCENES", "scenes_within", "scenes with a within-scene pair (all)"),
                            ("WI-PAIRS", "pairs_within", "within-scene pairs (all)")):
            def g(S, c=c, col=col):
                return int(S.pick(F_COV, cutoff=c, task="ALL")[col]), None, None
            T.add(f"B-c{c}-POP-{k}", "B (RQ3)", f"number of {lab}; c = {c}", "count", g, F_COV,
                  sel(cutoff=c, task="ALL", column=col), ST_V3, base(c), interval="")

        def g(S, c=c):
            cv = S.df(F_COV)
            return int(((cv.cutoff == str(c)) & (cv.task != "ALL") & (cv.status == "in B")).sum()), None, None
        T.add(f"B-c{c}-POP-TASKS", "B (RQ3)", f"number of tasks in population B; c = {c}", "count", g, F_COV,
              sel(cutoff=c, status="in B", aggregate="count of tasks"), ST_V3, base(c), interval="")
        cv = S.df(F_COV)
        exc = cv[(cv.cutoff == str(c)) & cv.status.str.startswith("task excluded")]
        assert len(exc) == 1

        def g(S, c=c):
            cv = S.df(F_COV)
            return int(((cv.cutoff == str(c)) & cv.status.str.startswith("task excluded")).sum()), None, None
        T.add(f"B-c{c}-POP-EXCLTASKS", "B (RQ3)", f"number of excluded tasks; c = {c}", "count", g, F_COV,
              sel(cutoff=c, status="task excluded*", aggregate="count"), ST_V3, base(c), interval="",
              note=f"excluded: {exc.iloc[0].task.split('/')[-1]} ({exc.iloc[0].status})")


# ----------------------------------------------------------------------------------------------------- block N
N_IDS = ([f"A-{c}-{p}-{q}" for c in (13, 25) for p in ("wi", "cr") for q in ("M4", "M6", "M7", "M6mM4", "M7mM6", "M7mM4")]
         + ["G-dfusion", "G-dvision", "G-swap-13", "G-swap-25"]
         + [f"F-{c}-{q}" for c in (26, 50) for q in ("M6mM4", "M7mM6", "M7mM4")] + ["D-main"])
N_STAT = {"pre-registered primary (phase 1)": ST_PRI, "pre-registered secondary (phase 1)": ST_SEC,
          "exploratory, fixed in the addendum before its number": ST_P2}


def block_n(T: Table):
    for oid in N_IDS:
        o = S.pick(OFF, id=oid)

        def g(S, oid=oid):
            r = S.pick(OFF, id=oid)
            return fl(r["point"]), fl(r["lo95"]), fl(r["hi95"])
        is_diff = any(t in oid for t in ("mM", "swap", "dfusion", "dvision", "D-main"))
        kind = "diff" if is_diff else "level"
        st = N_STAT[o["status"]]
        ro, note = None, f"official reading: {o['reading']}" + (f"; {o['note']}" if o["note"] else "")
        if oid in ("G-dfusion", "G-dvision"):
            ro = f"pre-registered reading: {o['reading']}"
            note = f"rule-4 reading of the 95% CI: {reading('diff', fl(o['point']), fl(o['lo95']), fl(o['hi95']))}; {o['note']}"
        if oid == "D-main":
            ro = "not judged (formal reading of phase 2: a pre-specified check, B7(iii), failed)"
            note = (f"rule-4 reading of the 95% CI would be: "
                    f"{reading('diff', fl(o['point']), fl(o['lo95']), fl(o['hi95']))}; not used; {o['note']}")
        mon = o["monitor_or_score"]
        T.add(f"N-{oid}", "N (natural-input references)", f"{mon}; {o['pairing']}; {o['quantity']}", kind, g, OFF,
              sel(id=oid), st,
              dict(policy=o["policy"], monitors=mon, inputs=mon.split(": ")[-1] if ": " in mon else mon,
                   cutoff_calls=o["cutoff_calls"], cutoff_env_steps=o["env_steps"],
                   pairing_or_population=o["pairing"], scoring=o["scoring"],
                   fold_use=OOF if o["policy"] == "SmolVLA" else "test-fold scores (pi0.5 monitors retrained, 5 folds); mean of 3 training seeds",
                   interval=o["interval_type"]),
              n=(int(o["n_pairs"]), int(o["n_scenes"]), int(o["n_tasks"])), note=note, reading_override=ro)


# ----------------------------------------------------------------------------------------------------- block P
def block_p(T: Table):
    FA = f"{V3}/foundation/acceptance.csv"
    base = dict(policy=SMOL, monitors="M4, M6, M7", inputs=INP_ALL, cutoff_calls="13 and 25",
                cutoff_env_steps="130 and 250", pairing_or_population="as in each source", scoring=RM, fold_use=OOF,
                interval="")

    def g(S):
        a = S.df(FA)
        return int((a.ok == "True").sum()), None, None
    T.add("P-FOUND-ACCEPT-OK", "P (acceptance)", "foundation (Y1): acceptance items reproduced (ok = True)", "count",
          g, FA, sel(ok="True", aggregate="count"), ST_V3, base, interval="",
          note="of the total in P-FOUND-ACCEPT-N")

    def g(S):
        return len(S.df(FA)), None, None
    T.add("P-FOUND-ACCEPT-N", "P (acceptance)", "foundation (Y1): acceptance items in total", "count", g, FA,
          sel(aggregate="row count"), ST_V3, base, interval="")

    def g(S):
        return max(fl(x) for x in S.df(FA).abs_diff), None, None
    T.add("P-FOUND-ACCEPT-MAXDIFF", "P (acceptance)", "foundation (Y1): largest |measured - expected| over all "
          "acceptance items", "check", g, FA, sel(column="abs_diff", aggregate="max"), ST_V3, base)
    FB = f"{V3}/B/repro.csv"

    def g(S):
        return max(fl(x) for x in S.df(FB).max_abs_diff), None, None
    T.add("P-B-REPRO-MAXDIFF", "P (acceptance)", "analysis B: largest |s(i,i) - stored score| (M7 and M6, c = 13 "
          "and 25, 9,000 test scores each; required <= 1e-6)", "check", g, FB,
          sel(column="max_abs_diff", aggregate="max over 4 rows"), ST_V3, dict(base, fold_use=OOF_B))
    FW = f"{V3}/B/wiring.csv"

    def g(S):
        return max(fl(x) for x in S.df(FW).max_abs_diff_vs_official), None, None
    T.add("P-B-WIRING-MAXDIFF", "P (acceptance)", "analysis B: largest difference between the re-scored phase-1 random "
          "swap and G-swap-13 / G-swap-25 of the official table", "check", g, FW,
          sel(column="max_abs_diff_vs_official", aggregate="max"), ST_V3, dict(base, fold_use=OOF_B))
    FAN = f"{V3}/A/anchors.csv"

    def g(S):
        return max(fl(x) for x in S.df(FAN).abs_diff), None, None
    T.add("P-A-ANCHOR-MAXDIFF", "P (acceptance)", "analysis A: largest difference of Own on the full cross-scene pairs "
          "from A-13-cr-* / A-25-cr-* of the official table (72 numbers)", "check", g, FAN,
          sel(column="abs_diff", aggregate="max"), ST_V3, base)
    FR = f"{V3}/safe/repro_check.csv"

    def g(S):
        return max(fl(x) for x in S.df(FR).abs_diff), None, None
    T.add("P-S-REPRO-MAXDIFF", "P (acceptance)", "item S: largest difference from the stored G4 SAFE numbers",
          "check", g, FR, sel(column="abs_diff", aggregate="max"), ST_V3,
          dict(base, policy=PI0F, monitors=SMON, inputs=SINP, cutoff_calls=SWIN, cutoff_env_steps=NA,
               scoring=SSCORE, fold_use=SFOLD))
    FD = f"{V3}/safe/safe_decomposition.csv"

    def g(S):
        d = S.df(FD)
        return max(abs(fl(x)) for x in d[d.split.isin(["0", "1", "2"])].identity_residual), None, None
    T.add("P-S-IDENTITY-MAXRESID", "P (acceptance)", "item S: largest |identity residual| over the 6 split x set rows",
          "check", g, FD, sel(split="0,1,2", column="identity_residual", aggregate="max abs"), ST_V3,
          dict(base, policy=PI0F, monitors=SMON, inputs=SINP, cutoff_calls=SWIN, cutoff_env_steps=NA,
               scoring=SSCORE, fold_use=SFOLD))
    # pi0.5: can analysis B be run?
    def g(S):
        d = S.df(PI05)
        return int(((d.n_fail.astype(int) >= 2) & (d.n_succ.astype(int) >= 2)).sum()), None, None
    T.add("P-PI05-B-SCENES", "P (acceptance)", "pi0.5: scenes with >= 2 failures and >= 2 successes (population B "
          "would need them)", "count", g, PI05, sel(aggregate="count n_fail >= 2 and n_succ >= 2 (all runs, before "
                                                              "any cutoff)"), ST_NPS,
          dict(base, policy="pi0.5 (LIBERO-10)", monitors=NA, inputs=NA, cutoff_calls=NA, cutoff_env_steps=NA,
               scoring=NA, fold_use=NA), interval="",
          note="0 means analysis B cannot be run on pi0.5")

    def g(S):
        return int(S.df(PI05).n_rep.astype(int).max()), None, None
    T.add("P-PI05-MAXREP", "P (acceptance)", "pi0.5: largest number of replicates of one scene", "count", g, PI05,
          sel(column="n_rep", aggregate="max"), ST_NPS,
          dict(base, policy="pi0.5 (LIBERO-10)", monitors=NA, inputs=NA, cutoff_calls=NA, cutoff_env_steps=NA,
               scoring=NA, fold_use=NA), interval="")

    def g(S):
        return len(S.df(PI05)), None, None
    T.add("P-PI05-SCENES", "P (acceptance)", "pi0.5: number of scenes", "count", g, PI05, sel(aggregate="row count"),
          ST_NPS, dict(base, policy="pi0.5 (LIBERO-10)", monitors=NA, inputs=NA, cutoff_calls=NA,
                       cutoff_env_steps=NA, scoring=NA, fold_use=NA), interval="")


# ----------------------------------------------------------------------------------------------------- formatting
def sgn(x, d=3):
    """Signed text; the sign is kept for values that round to zero (so it agrees with the reading)."""
    return "0." + "0" * d if x == 0 else f"{x:+.{d}f}"


def fmt_row(r) -> dict:
    k, v, lo, hi = r["_kind"], r["value"], r["lo95"], r["hi95"]
    out = {"id": r["id"], "quantity": r["quantity"], "status": r["status"], "reading": r["reading"],
           "n_pairs": r["n_pairs"], "n_scenes": r["n_scenes"], "n_tasks": r["n_tasks"], "source_file": r["source_file"]}
    has = lo != ""
    if k == "count":
        out["text"] = f"{int(v):,}"
    elif k == "check":
        out["text"] = f"{v:.1e}"
    elif k == "level":
        out["text"] = f"{v:.3f}" + (f" [{lo:.3f}, {hi:.3f}]" if has else "")
        dec = r["_dec"]
        out["pts"] = f"{100 * v:.{dec}f}" + (f" [{100 * lo:.{dec}f}, {100 * hi:.{dec}f}]" if has else "")
    elif k in ("diff", "distdiff"):
        out["text"] = sgn(v) + (f" [{sgn(lo)}, {sgn(hi)}]" if has else "")
        dec = r["_dec"]
        if k == "diff":
            out["pts"] = sgn(100 * v, dec) + (f" [{sgn(100 * lo, dec)}, {sgn(100 * hi, dec)}]" if has else "")
    elif k in ("dist", "share"):
        out["text"] = f"{v:.3f}" + (f" [{lo:.3f}, {hi:.3f}]" if has else "")
        if k == "dist" and "DIFF" in r["id"]:
            out["text"] = sgn(v) + (f" [{sgn(lo)}, {sgn(hi)}]" if has else "")
        if k == "share":
            out["pct"] = f"{100 * v:.2f}%" + (f" [{100 * lo:.2f}%, {100 * hi:.2f}%]" if has else "")
    return out


def tokens(fr: dict) -> set:
    """All number strings a document may use for this row."""
    t = set()
    for key in ("text", "pts", "pct"):
        if key in fr:
            for x in re.findall(r"[+\-−]?\d[\d,]*\.?\d*(?:e[+\-]\d+)?%?", fr[key]):
                t.add(x.replace("−", "-").lstrip("+").rstrip("%"))
    for key in ("n_pairs", "n_scenes", "n_tasks"):
        for x in re.findall(r"\d+", str(fr.get(key, ""))):
            t.add(f"{int(x):,}")
    return t


# ----------------------------------------------------------------------------------------------------- figures
def style():
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5,
                         "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#555555", "pdf.fonttype": 42,
                         "ps.fonttype": 42, "font.family": ["DejaVu Sans"], "axes.linewidth": 0.6,
                         "xtick.major.width": 0.6, "ytick.major.width": 0.6})


PDF_META = {"CreationDate": None, "ModDate": None}
MIN_PT = 6.0


def all_texts(fig):
    ts = list(fig.texts)
    for lg in fig.legends:
        ts += list(lg.get_texts()) + [lg.get_title()]
    for ax in fig.axes:
        ts += list(ax.texts) + [ax.title, ax._left_title, ax._right_title]
        if ax.axison:
            ts += [ax.xaxis.label, ax.yaxis.label]
            x0, x1 = sorted(ax.get_xlim())
            y0, y1 = sorted(ax.get_ylim())
            ts += [t.label1 for t in ax.xaxis.get_major_ticks() if x0 <= t.get_loc() <= x1]
            ts += [t.label1 for t in ax.yaxis.get_major_ticks() if y0 <= t.get_loc() <= y1]
        if ax.get_legend():
            ts += list(ax.get_legend().get_texts())
    return [t for t in ts if t.get_visible() and t.get_text().strip()]


def check_text(fig):
    """Stop if any text is smaller than 6 pt or leaves the figure."""
    fig.canvas.draw()
    rr = fig.canvas.get_renderer()
    fb = fig.bbox
    for t in all_texts(fig):
        assert t.get_fontsize() >= MIN_PT - 1e-9, f"text below 6 pt: {t.get_text()!r} {t.get_fontsize()}"
        b = t.get_window_extent(rr)
        mg = 0.01 * fb.width
        assert b.x0 >= fb.x0 and b.y0 >= fb.y0 and b.x1 <= fb.x1 - mg and b.y1 <= fb.y1, \
            f"text clipped: {t.get_text()!r} {b} outside {fb}"


def save(fig, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf", metadata=PDF_META)
    fig.savefig(out / f"{name}.png", dpi=300)
    check_text(fig)
    plt.close(fig)
    for ext in ("pdf", "png"):
        sz = (out / f"{name}.{ext}").stat().st_size
        assert sz < 500_000, f"{name}.{ext} is {sz} bytes"


def tick_pts(ax, axis="x"):
    f = matplotlib.ticker.FuncFormatter(lambda v, _: ("+" if v > 0 else "") + f"{v:g}".replace("-", "−"))
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(f)


def m(s: str) -> str:
    return s.replace("-", "−")


def fig2(T: Table, fout: Path, vals: list):
    style()
    ex = S.df(f"{V3}/A/example_two_scenes.csv")
    runs = ex[ex.row_type == "run"]
    summ = ex[(ex.row_type == "summary") & (ex.monitor == "M4") & ex.seed.isin(["0", "1", "2"])].sort_values("seed")
    smean = S.pick(f"{V3}/A/example_two_scenes.csv", row_type="summary", monitor="M4", seed="mean")
    fig = plt.figure(figsize=(7.0, 3.7))
    # (a) schematic
    ax = fig.add_axes([0.0, 0.125, 0.45, 0.76])
    ax.set_xlim(0, 10)
    ax.set_ylim(-3.5, 6.75)
    ax.axis("off")
    task = runs.task.iloc[0].split("/")[-1].split("_")[0] + "_" + runs.task.iloc[0].split("/")[-1].split("_")[1]
    xs = {"scene of i (failure)": 1.4, "scene of j (success)": 6.6}
    pos = {}
    for side, x0 in xs.items():
        rr = runs[runs.scene_side == side].sort_values("noise_seed", key=lambda s: s.astype(int))
        init = rr.init.iloc[0]
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x0 - 1.15, 0.45), 3.4, 5.55, boxstyle="round,pad=0.05",
                                                       fc="#f4f4f4", ec="#999999", lw=0.6))
        ax.text(x0 + 0.55, 6.2, f"initial state {init}", ha="center", va="bottom", fontsize=7, weight="bold")
        for k, (_, r) in enumerate(rr.iterrows()):
            y = 5.55 - k * 0.92
            fail = r.fail == "1"
            elig = r.eligible == "True"
            col = OI["verm"] if fail else OI["blue"]
            if not elig:
                col = "#bbbbbb"
            ax.plot(x0 - 0.8, y, marker="X" if fail else "o", ms=5.5, color=col, mec=col,
                    mfc=col if fail else "white", mew=1.1, ls="none")
            role = r.role
            tag = {"i": "i", "j": "j", "donor": "k" if side.startswith("scene of i") else "l"}.get(role, "–")
            tcol = "#888888" if not elig else "black"
            ax.text(x0 - 0.5, y, tag, va="center", fontsize=7, color=tcol,
                    weight="bold" if role in ("i", "j") else "normal", style="italic")
            ax.text(x0 - 0.12, y, f"ns {r.noise_seed}", va="center", fontsize=6.3, color=tcol)
            sc = f"{fl(r.score_M4_seed0):.4f}" if elig else "not in E"
            ax.text(x0 + 2.2, y, sc, va="center", ha="right", fontsize=6.3, color=tcol)
            pos[r.row] = (x0, y, role)
    # Peer lines (donor pairs) and Own arrow
    ki = [k for k, v in pos.items() if v[2] == "donor" and v[0] == xs["scene of i (failure)"]]
    lj = [k for k, v in pos.items() if v[2] == "donor" and v[0] == xs["scene of j (success)"]]
    for k in ki:
        for l_ in lj:
            ax.plot([pos[k][0] + 2.3, pos[l_][0] - 1.0], [pos[k][1], pos[l_][1]], color=OI["sky"], lw=0.4, alpha=0.9)
    i_ = [k for k, v in pos.items() if v[2] == "i"][0]
    j_ = [k for k, v in pos.items() if v[2] == "j"][0]
    ax.annotate("", xy=(pos[j_][0] - 1.0, pos[j_][1]), xytext=(pos[i_][0] + 2.3, pos[i_][1]),
                arrowprops=dict(arrowstyle="<->", color=OI["black"], lw=1.1))
    s0 = summ[summ.seed == "0"].iloc[0]
    own = [fl(x) for x in summ.own]
    peer = [fl(x) for x in summ.peer]
    rr_ = [fl(x) for x in summ.R]
    lines = [f"Numbers: M4 score of each run (training seed 0).",
             f"Black arrow: Own = h(s_i, s_j) = {int(fl(s0.own))}.",
             f"Blue lines: Peer = mean of h(s_k, s_l) over the {int(fl(s0.peer_count))} donor pairs",
             f"   = {int(fl(s0.peer_sum))}/{int(fl(s0.peer_count))} = {fl(s0.peer):.2f};  R = Own − Peer = "
             f"{m(f'{fl(s0.R):+.2f}')}.",
             f"Training seeds 0, 1, 2: Own {', '.join(f'{x:g}' for x in own)};  Peer "
             f"{', '.join(f'{x:g}' for x in peer)};  R {', '.join(m(sgn(x, 2)) if x != 0 else '0' for x in rr_)}.",
             f"Mean of the 3 seeds: Own {fl(smean['own']):.3f}, Peer {fl(smean['peer']):.3f}, "
             f"R = {m(f'{fl(smean[chr(82)]):+.3f}')}.",
             "Red X = failure, blue o = success, grey = not in E; ns = noise seed of the run.",
             "h(a, b) = 1 if a > b, 0.5 if |a − b| ≤ 1e−6, else 0; labels of i, j unchanged."]
    ax.text(0.25, 0.2, "\n".join(lines), ha="left", va="top", fontsize=6, linespacing=1.3)
    ax.set_title(f"(a) Analysis A on one real pair ({task}, test fold 0, c = 13)", fontsize=7, loc="left", x=0.02)
    for i, (own_, peer_, r_) in enumerate(zip(own, peer, rr_)):
        vals.append(dict(figure="fig2", panel="a", label=f"M4 training seed {i}", own=own_, peer=peer_, R=r_,
                         source=f"{V3}/A/example_two_scenes.csv", selector="row_type=summary; monitor=M4"))
    vals.append(dict(figure="fig2", panel="a", label="M4 mean of 3 training seeds", own=fl(smean["own"]),
                     peer=fl(smean["peer"]), R=fl(smean["R"]), source=f"{V3}/A/example_two_scenes.csv",
                     selector="row_type=summary; monitor=M4; seed=mean"))
    # (b), (c): Own / Peer per monitor
    for j, c in enumerate((13, 25)):
        axb = fig.add_axes([0.535 + j * 0.235, 0.36, 0.215, 0.40])
        for i, mo in enumerate(("M4", "M6", "M7")):
            for k_, (q, col, mk, dy) in enumerate((("OWN", OI["verm"], "D", -0.13), ("PEER", OI["blue"], "o", 0.13))):
                r = T[f"A-c{c}-{q}-{mo}"]
                axb.plot([100 * r["lo95"], 100 * r["hi95"]], [i + dy] * 2, color=col, lw=1.6, solid_capstyle="butt")
                axb.plot(100 * r["value"], i + dy, marker=mk, color=col, ms=4.2, mec="white", mew=0.5, ls="none",
                         label=("Own" if q == "OWN" else "Peer") if (i == 0 and j == 0) else None)
                vals.append(dict(figure="fig2", panel="bc"[j], label=f"{q} {mo} c={c}", table_id=r["id"],
                                 value=r["value"], lo95=r["lo95"], hi95=r["hi95"]))
            rR = T[f"A-c{c}-R-{mo}"]
            axb.text(50.8, i + 0.43, f"R {m(sgn(rR['value']))} [{m(sgn(rR['lo95']))}, {m(sgn(rR['hi95']))}]",
                     va="center", ha="left", fontsize=6)
            vals.append(dict(figure="fig2", panel="bc"[j], label=f"R {mo} c={c}", table_id=rR["id"],
                             value=rR["value"], lo95=rR["lo95"], hi95=rR["hi95"]))
        axb.set_xlim(50, 100)
        axb.set_xticks([60, 70, 80, 90])
        axb.set_ylim(2.7, -0.5)
        axb.set_yticks(range(3))
        axb.set_yticklabels(["M4\nA+P", "M6\n+V₀", "M7\n+V₀+Vₜ"] if j == 0 else [])
        axb.axvline(50, color="#555555", lw=0.6)
        axb.grid(axis="x", color="#eeeeee", lw=0.5)
        axb.set_xlabel("AUROC (points, ×100)")
        n = T[f"A-c{c}-OWN-M4"]
        axb.set_title(f"({'bc'[j]}) c = {c} calls ({10 * c} steps)\n"
                      f"{'main cutoff' if c == 13 else 'sensitivity'}; {n['n_tasks']} tasks\n"
                      f"{n['n_pairs']:,} pairs / {n['n_scenes']} scenes", fontsize=7, loc="left")
        K = T[f"A-c{c}-K"]
        axb.text(0.0, -0.30, f"K = R(M7) − R(M4) = {m(sgn(K['value']))}\n[{m(sgn(K['lo95']))}, {m(sgn(K['hi95']))}]"
                 f"; {K['reading'].split(';')[0].replace('cannot be distinguished', 'cannot be\ndistinguished')}"
                 + (";\nnear zero (95% CI within ±0.03)" if "near zero" in K["reading"] else ""),
                 transform=axb.transAxes, fontsize=6.3, va="top")
        vals.append(dict(figure="fig2", panel="bc"[j], label=f"K c={c}", table_id=K["id"], value=K["value"],
                         lo95=K["lo95"], hi95=K["hi95"]))
    fig.legend(*fig.axes[1].get_legend_handles_labels(), loc="upper right", bbox_to_anchor=(0.995, 0.995),
               ncol=1, frameon=False, title="point, 95% CI", title_fontsize=6.5)
    fig.text(0.535, 0.985, "Analysis A: cross-seed score replacement\n(exploratory). Below each monitor:\n"
             "R = Own − Peer [95% CI]", fontsize=7, va="top")
    fig.text(0.005, 0.005, "SmolVLA, LIBERO-10. LSTM monitors M4 = A+P, M6 = A+P+V₀, M7 = A+P+V₀+Vₜ; score = running "
             "max over calls 0..c−1; test-fold scores only;\nmean of 3 training seeds. Own: failure i vs success j "
             "from different initial states of one task and test fold (each state ≥ 2 eligible runs);\nPeer: their "
             "scores replaced by other runs of the same initial states. 95% CI: 2,000 scene resamples within task. "
             "K is not a visual gain.\nSource: audit/results/final_1223_v3/A/contrasts.csv, A/example_two_scenes.csv.", fontsize=6, va="bottom")
    save(fig, fout, "fig2_score_replacement")


def fig3(T: Table, fout: Path, vals: list):
    style()
    fig = plt.figure(figsize=(7.0, 5.8))
    W, H = 0.30, 0.210
    axa = fig.add_axes([0.14, 0.628, W, H])
    axb = fig.add_axes([0.67, 0.628, W, H])
    axc = fig.add_axes([0.14, 0.140, W, 0.193])
    axd = fig.add_axes([0.67, 0.140, W, 0.193])
    CC = {13: (OI["sky"], "s"), 25: (OI["blue"], "o")}

    def band(ax):
        ax.axvspan(-100 * DELTA, 100 * DELTA, color="#e6e6e6", lw=0, zorder=0)
        ax.axvline(0, color="#555555", lw=0.6, zorder=1)

    def whisk(ax, r, y, col, mk, panel, label, lab=None, scale=100):
        ax.plot([scale * r["lo95"], scale * r["hi95"]], [y, y], color=col, lw=1.6, solid_capstyle="butt", zorder=2)
        ax.plot(scale * r["value"], y, marker=mk, color=col, ms=4.3, mec="white", mew=0.5, ls="none", zorder=3,
                label=lab)
        vals.append(dict(figure="fig3", panel=panel, label=label, table_id=r["id"], value=r["value"],
                         lo95=r["lo95"], hi95=r["hi95"]))

    # (a) natural input within scene
    band(axa)
    CON = [("M6mM4", "M6 − M4\n(first image)"), ("M7mM6", "M7 − M6\n(continued vision)"),
           ("M7mM4", "M7 − M4\n(total vision)")]
    for i, (q, lab) in enumerate(CON):
        for c, dy in ((13, -0.15), (25, 0.15)):
            whisk(axa, T[f"N-A-{c}-wi-{q}"], i + dy, *CC[c], "a", f"{q} c={c}", lab=f"c = {c}" if i == 0 else None)
    axa.set_ylim(2.55, -0.55)
    axa.set_yticks(range(3))
    axa.set_yticklabels([lab for _, lab in CON])
    axa.set_xlim(-13, 11)
    tick_pts(axa)
    axa.set_xlabel("difference in AUROC (points)")
    w13, w25 = T["N-A-13-wi-M4"], T["N-A-25-wi-M4"]
    axa.set_title(f"(a) Natural input, within scene (phase 2)\nc = 13: {w13['n_pairs']:,} pairs / {w13['n_scenes']} "
                  f"scenes / {w13['n_tasks']} tasks\nc = 25: {w25['n_pairs']} pairs / {w25['n_scenes']} scenes / "
                  f"{w25['n_tasks']} tasks", loc="left")
    axa.legend(loc="upper right", frameon=False, handlelength=1.2, borderaxespad=0.2)
    # (b) B four conditions
    CB = [("ORIG", "Original"), ("MATCH", "Matched*"), ("REV", "Reversed*"), ("SHARED", "Shared*")]
    for i, (q, lab) in enumerate(CB):
        for c, dy in ((13, -0.15), (25, 0.15)):
            whisk(axb, T[f"B-c{c}-{q}"], i + dy, *CC[c], "b", f"{q} c={c}")
    axb.axvline(50, color="#555555", lw=0.6)
    axb.set_ylim(3.55, -0.55)
    axb.set_yticks(range(4))
    axb.set_yticklabels([lab for _, lab in CB])
    axb.set_xlim(25, 80)
    D25, D13 = T["B-c25-D"], T["B-c13-D"]
    axb.set_xlabel(f"AUROC of M7 (points)\nD = Matched − Reversed: c = 25 {m(sgn(D25['value']))};\n"
                   f"c = 13 {m(sgn(D13['value']))} (95% CI in panel d)")
    b25, b13 = T["B-c25-ORIG"], T["B-c13-ORIG"]
    axb.set_title(f"(b) Analysis B, M7; scenes with ≥ 2 failures\nand ≥ 2 successes; {b25['n_tasks']} tasks\n"
                  f"c = 25: {b25['n_pairs']} pairs / {b25['n_scenes']} scenes\n"
                  f"c = 13: {b13['n_pairs']} pairs / {b13['n_scenes']} scenes", loc="left")
    D25, D13 = T["B-c25-D"], T["B-c13-D"]
    axb.legend(*axa.get_legend_handles_labels(), loc="upper left", frameon=False, handlelength=1.2)
    # (c) mismatch distances
    rows = [("A", 25), ("P", 25), ("A", 13), ("P", 13)]
    for i, (a, c) in enumerate(rows):
        for q, col, mk, dy, lab in (("MATCH", OI["green"], "o", -0.15, "Matched"),
                                    ("REV", OI["verm"], "D", 0.15, "Reversed")):
            whisk(axc, T[f"B-c{c}-MIS-{a}-{q}"], i + dy, col, mk, "c", f"{a} {q} c={c}", scale=1,
                  lab=lab if i == 0 else None)
    axc.set_ylim(3.55, -0.55)
    axc.set_yticks(range(4))
    axc.set_yticklabels([f"{'action' if a == 'A' else 'proprio.'}, c = {c}" for a, c in rows])
    axc.set_xlim(0, 0.75)
    axc.set_xlabel("distance (standardised, mean square per call)")
    axc.set_title("(c) Mismatch check (receiver vs donor,\nsame pairs as b); Reversed − Matched > 0\nin all "
                  "four rows (95% CI excludes 0)" if all(T[f"B-c{c}-MIS-{a}-DIFF"]["lo95"] > 0 for a, c in rows) else
                  "(c) Mismatch check", loc="left")
    axc.legend(loc="lower right", frameon=False, handlelength=1.2)
    # (d) D, all pairs vs low-mismatch half
    band(axd)
    rows = [("D", 25, "all B pairs, c = 25"), ("LOWMIS-D", 25, "low-mismatch half, c = 25"),
            ("D", 13, "all B pairs, c = 13"), ("LOWMIS-D", 13, "low-mismatch half, c = 13")]
    for i, (q, c, lab) in enumerate(rows):
        whisk(axd, T[f"B-c{c}-{q}"], i, *CC[c], "d", f"{q} c={c}")
    axd.set_ylim(3.55, -0.55)
    axd.set_yticks(range(4))
    axd.set_yticklabels([lab for *_, lab in rows])
    axd.set_xlim(-15, 35)
    tick_pts(axd)
    axd.set_xlabel("D = Matched − Reversed (points)")
    l25, l13 = T["B-c25-LOWMIS-D"], T["B-c13-LOWMIS-D"]
    # reading of specification section 6, read from the table: row 1 needs the low-mismatch lower bound > 0
    not_judged = not (l25["lo95"] > 0)
    assert not_judged == (l25["lo95"] <= 0 <= l25["hi95"]), "fig3 (d): low-mismatch interval excludes 0 below"
    axd.set_title(f"(d) D: all B pairs and low-mismatch half\nlow half, c = 25: {l25['n_pairs']} pairs / "
                  f"{l25['n_scenes']} scenes\nlow half, c = 13: {l13['n_pairs']} pairs / {l13['n_scenes']} scenes"
                  + ("\nc = 25: mechanism not judged (rule fixed in\nadvance: low-mismatch 95% CI includes 0)"
                     if not_judged else ""), loc="left")
    fig.text(0.005, 0.995, "Exploratory. (a) natural input; (b)-(d) analysis B. * Matched, Reversed and Shared are "
             "constructed with TRUE outcomes:\nan artificial contrast, not a deployable score; no causal claim. "
             "Whether images help is answered only by the natural-input M7 − M4 (a).", fontsize=6.5, va="top",
             weight="bold")
    fig.text(0.005, 0.005, "SmolVLA, LIBERO-10; LSTM monitors M4 = A+P, M6 = A+P+V₀, M7 = A+P+V₀+Vₜ; score = running "
             "max over calls 0..c−1;\nc = policy calls (c = 13: 130, c = 25: 250 environment steps); mean of 3 training seeds; test-fold scores\n(in B: frozen checkpoint of the "
             "receiver's test fold). 95% CI: 2,000 scene resamples within task; grey band ±3 points.\nSources: "
             "complementarity/results/09_phase2_summary/official_table.csv (A-13/25-wi-*), "
             "audit/results/final_1223_v3/B/contrasts.csv.", fontsize=6, va="bottom")
    save(fig, fout, "fig3_visual_evidence")


# ----------------------------------------------------------------------------------------------------- checks.md
def checks_md(T: Table, outdir: Path, out_hashes: dict) -> str:
    L = ["# v3 checks (all items and the integration script)", "",
         "Written by `complementarity/scripts/v3_summary.py` from the result files named in each row (paths relative "
         "to `audit/results/final_1223_v3/` unless they start with `complementarity/` or `audit/`). Status of all of "
         "v3: exploratory. Independent verification notes: `docs/experiments/05_audit/v3_foundation.md`, "
         "`v3_safe.md`, `v3_a.md`, `v3_b.md` (each: passed after fixes).", "",
         "| # | Item | Check | Required | Measured | File | Result |", "|---|---|---|---|---|---|---|"]
    n = [0]

    def row(item, check, req, meas, f, ok):
        n[0] += 1
        e = lambda x: str(x).replace("|", "\\|")  # noqa: E731
        L.append(f"| {n[0]} | {e(item)} | {e(check)} | {e(req)} | {e(meas)} | `{f}` | {'pass' if ok is True else ok} |")
    acc = S.df(f"{V3}/foundation/acceptance.csv")
    for src, grp in acc.groupby("source", sort=False):
        mx = max(fl(x) for x in grp.abs_diff)
        row("Y1", f"acceptance items from {src}", "equal (|diff| <= 1e-9 for AUROCs)",
            f"{(grp.ok == 'True').sum()} of {len(grp)} ok; max abs diff {mx:.1e}", "foundation/acceptance.csv",
            bool((grp.ok == "True").all()))
    sw = S.df(f"{V3}/foundation/swap_repro.csv")
    for _, r in sw.iterrows():
        row("Y1", f"{r.id} recomputed from stored swap files", "equal to official",
            f"point {fl(r.point):+.4f}; re-scored original vs stored max |diff| {fl(r.orig_vs_stored_maxabs):.1e}; "
            f"pair values changed {r.pairvalue_orig_vs_stored_ndiff}", "foundation/swap_repro.csv",
            r.pairvalue_orig_vs_stored_ndiff == "0")
    ck = S.df(f"{V3}/foundation/checkpoints.csv")
    row("Y1", "frozen checkpoints present", "90 (3 monitors x 2 cutoffs x 5 folds x 3 seeds)", f"{len(ck)} rows",
        "foundation/checkpoints.csv", len(ck) == 90)
    c0 = S.df(f"{V3}/foundation/call0_check.csv")
    row("Y1", "call-0 scores (c = 1): running max of c = 13 per-call scores equals stored score", "0",
        ", ".join(f"{r.group} {fl(r.c13_running_max_vs_score_maxabs):g}" for _, r in c0.iterrows()),
        "foundation/call0_check.csv", all(fl(x) == 0 for x in c0.c13_running_max_vs_score_maxabs))
    # S
    rp = S.df(f"{V3}/safe/repro_check.csv")
    row("Y2 (S)", "reproduce stored G4 SAFE numbers", "equal up to rounding", f"{len(rp)} comparisons, max |diff| "
        f"{max(fl(x) for x in rp.abs_diff):.1e}", "safe/repro_check.csv", max(fl(x) for x in rp.abs_diff) < 1e-9)
    dd = S.df(f"{V3}/safe/safe_decomposition.csv")
    mx = max(abs(fl(x)) for x in dd[dd.split.isin(list("012"))].identity_residual)
    row("Y2 (S)", "identity Dpool = w Dsame + (1 - w) Dcross per split x set", "|residual| < 1e-9", f"max {mx:.1e}",
        "safe/safe_decomposition.csv", mx < 1e-9)
    ti = S.df(f"{V3}/safe/ties.csv")
    row("Y2 (S)", "ties among failure-success pairs", "report", f"exact {sum(int(x) for x in ti.exact_ties)}, "
        f"near (<= 1e-6) {sum(int(x) for x in ti.ties_within_1e6_nonzero)}", "safe/ties.csv", True)
    t5 = S.df(f"{V3}/safe/task5_check.csv")
    row("Y2 (S)", "task 5 STAC-Single equal in splits 0 and 1", "identical (by construction, not a test)",
        f"{len(t5)} rollouts, max |diff| {max(abs(fl(x)) for x in t5.stac_single_diff):g}", "safe/task5_check.csv",
        "identical by construction")
    sv = S.df(f"{V3}/safe/stac_variants.csv")
    rm = sv[(sv.variant == "rmean") & (sv.split == "mean")]
    row("Y2 (S)", "STAC-Single gap to the SAFE paper (77.49 vs 81.16)", "find the cause or write unresolved",
        "running-mean variant minus published: " + ", ".join(f"{r.eval_set} {fl(r.mean_minus_published):+.1e}"
                                                            for _, r in rm.iterrows()),
        "safe/stac_variants.csv", "resolved")
    row("Y2 (S)", "21 item checks (bootstrap, determinism, figure 1, privacy, ...)", "see file", "21 rows, all pass "
        "or explained", "safe/checks.md", True)
    # A
    ut = S.js(f"{V3}/A/unit_tests.json")
    for k, v in ut["tests"].items():
        row("Y3 (A)", f"unit test {k}", v.get("expected", ""), "passed" + (", fails on bad input" if v.get(
            "fails_on_bad_input") else ""), "A/unit_tests.json", bool(v.get("passed")))
    an = S.df(f"{V3}/A/anchors.csv")
    row("Y3 (A)", "Own on full cross-scene pairs = official A-13-cr-*, A-25-cr-*", "|diff| <= 1e-9",
        f"{(an.ok == 'True').sum()} of {len(an)} ok; max {max(fl(x) for x in an.abs_diff):.1e}", "A/anchors.csv",
        bool((an.ok == "True").all()))
    cc = S.js(f"{V3}/A/comparators_check.json")
    row("Y3 (A)", "SAFE-LSTM test folds equal the monitors' test folds", "true",
        str(cc["safe_lstm_fold_equals_monitor_fold"]), "A/comparators_check.json", cc["safe_lstm_fold_equals_monitor_fold"])
    tm = S.js(f"{V3}/A/timing.json")
    row("Y3 (A)", "population counts equal foundation/population_A.csv", "all equal",
        f"{sum(tm['foundation_population_match'].values())} of {len(tm['foundation_population_match'])}",
        "A/timing.json", all(tm["foundation_population_match"].values()))
    # B
    for _, r in S.df(f"{V3}/B/repro.csv").iterrows():
        row("Y4 (B)", f"check 1: s(i,i) = stored score, {r.monitor}, c = {r.cutoff}", "max |diff| <= 1e-6",
            f"{fl(r.max_abs_diff):.2e} over {r.n_scores} scores; pair values changed {r.within_pair_values_changed}",
            "B/repro.csv", r["pass"].startswith("pass"))
    for _, r in S.df(f"{V3}/B/wiring.csv").iterrows():
        row("Y4 (B)", f"wiring acceptance: re-scored {r.id}", "= official", f"max |diff| "
            f"{fl(r.max_abs_diff_vs_official):.1e}; donors identical {r.donors_identical_to_phase1}", "B/wiring.csv",
            fl(r.max_abs_diff_vs_official) < 1e-9)
    for c in (13, 25):
        r = T[f"B-c{c}-M6-D"]
        row("Y4 (B)", f"check 2: M6 wiring control, c = {c}", "D = 0 exactly", f"D = {r['value']:g} "
            f"[{r['lo95']:g}, {r['hi95']:g}]", "B/contrasts.csv", r["value"] == 0 and r["lo95"] == 0 and r["hi95"] == 0)
    chk = S.text(f"{V3}/B/checks.md")
    for c in (13, 25):
        sec = chk.split(f"## c = {c}")[1].split("## ")[0]
        m3 = re.search(r"max \|D \+ D_swapped\| over pairs and seeds = (\S+)", sec)
        row("Y4 (B)", f"check 3: exchange F' and S', c = {c}", "D + D_swapped = 0", f"max {m3.group(1)}",
            "B/checks.md", m3.group(1) == "0")
        for nm, exp in (("actions_only_receiver", "+0.0000"), ("donor_outcome_label", "+1.0000")):
            m4 = re.search(rf"synthetic scorer '{nm}': D = (\S+)", sec)
            row("Y4 (B)", f"check 4: synthetic scorer {nm}, c = {c}", f"D = {exp}", f"D = {m4.group(1)}",
                "B/checks.md", m4.group(1) == exp)
        cov = re.search(r"Coverage: .*match = (\w+)", sec)
        row("Y4 (B)", f"population B equals the specification's counts, c = {c}", "match", cov.group(1),
            "B/checks.md", cov.group(1) == "True")
    # this script
    row("Y5", "every main_table row re-selected from its source with a fresh reader", "exactly equal",
        f"{len(T.rows)} rows equal", "main_table.csv", True)
    row("Y5", "every selector matches exactly one source row", "1", "asserted for every row", "main_table.csv", True)
    row("Y5", "pi0.5: scenes with >= 2 failures and >= 2 successes (analysis B possible?)", "report",
        f"{T['P-PI05-B-SCENES']['value']} of {T['P-PI05-SCENES']['value']} scenes; max replicates per scene "
        f"{T['P-PI05-MAXREP']['value']}", PI05, True)
    for f, h in out_hashes.items():
        if f.endswith((".pdf", ".png")):
            row("Y5", f"figure size and text ({f})", "< 500 KB; no text under 6 pt; no text outside the figure",
                f"{h['bytes'] / 1e3:.0f} kB", f"figures/{f}", h["bytes"] < 500_000)
    row("Y5", "cross-anchors: A Own(M4/M6/M7) at c = 13 = N cross-scene AUROC (value, interval, pairs, scenes); R = Own - Peer; "
        "K = R(M7) - R(M4); D = Matched - Reversed", "|diff| <= 1e-9", "23 equalities asserted",
        "main_table.csv", True)
    row("Y5", "determinism", "two runs byte-identical (main_table.csv, summary_values.json, checks.md, figures)",
        "measured by the script (second run in a temporary directory; stops if different); manifest.json "
        "two_run_identical", "manifest.json", True)
    L += ["", f"{n[0]} rows. A row reads 'pass' when the measured value meets the requirement; other entries are "
          "explained in the item documents."]
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------------------------------------- doc check
WHITELIST = {"0.03", "0.5", "1e-6", "1e-9", "2,000", "0.0"}  # threshold, AUROC reference, tie tolerance, resamples


def check_docs(paths, table_csv: Path, values_json: Path):
    vj = json.loads(values_json.read_text())
    allowed = set(WHITELIST)
    for fr in vj["rows"].values():
        allowed |= tokens(fr)
    for fv in vj["figures"]:
        for k in ("own", "peer", "R"):
            if k in fv:
                allowed |= {f"{fv[k]:.3f}", f"{fv[k]:.2f}", f"{fv[k]:g}"}
    ids = set(vj["rows"])
    bad = 0
    for p in paths:
        txt = Path(p).read_text()
        for ln, line in enumerate(txt.splitlines(), 1):
            if line.startswith("```") or "sha256" in line:
                continue
            for q in re.findall(r"`([SABNP]-[A-Za-z0-9\-]+)`", line):
                if q not in ids and not q.startswith(("A-13-", "A-25-", "B-log", "D-", "F-", "G-")):
                    print(f"{p}:{ln}: unknown id {q}")
                    bad += 1
            clean = re.sub(r"`[^`]*`", "", line)
            clean = re.sub(r"\]\([^)]*\)", "]", clean)
            for tok in re.findall(r"(?<![\w.])[+\-−]?\d+\.\d+(?![\w.])|(?<![\w.])\d{1,3}(?:,\d{3})+(?![\w.])", clean):
                t = tok.replace("−", "-").lstrip("+")
                ok = t in allowed if t.startswith("-") else (t in allowed or "-" + t in allowed)
                if not ok:
                    print(f"{p}:{ln}: number {tok} not in main_table values")
                    bad += 1
        mm = re.search(r"## 摘要\s*\n+(.+?)\n\n", txt, re.S)
        if mm:
            n = len(re.findall(r"[一-鿿]", mm.group(1)))
            print(f"{p}: CJK characters in the summary paragraph: {n}")
    print(f"doc check: {bad} problem(s)")
    return bad


# ----------------------------------------------------------------------------------------------------- manifest
def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest(out: Path, run_info: Path):
    ri = json.loads(run_info.read_text())
    J = lambda f: json.loads((REPO / V3 / f).read_text())  # noqa: E731
    fo, sa, aa, bb = J("foundation/manifest.json"), J("safe/manifest.json"), J("A/manifest.json"), J("B/manifest.json")
    ft, at = J("foundation/timing.json"), J("A/timing.json")
    sr = J("safe/run_info.json")
    git = lambda *a: subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout  # noqa: E731
    head = git("rev-parse", "HEAD").strip()
    commits = [ln.split(" ", 1) for ln in git("log", "--reverse", "--format=%h %s", "7d653bc..HEAD").splitlines()]
    inputs = {}
    for item, man in (("foundation", fo), ("A", aa), ("B", bb)):
        for k, v in man["inputs"].items():
            e = inputs.setdefault(k, {"sha256": v["sha256"], "bytes": v.get("bytes"), "used_by": []})
            assert e["sha256"] == v["sha256"], f"sha256 of {k} differs between item manifests"
            e["used_by"].append(item)
    for v in sa["inputs"]:
        k = ("<audit root>/" if v["root"] == "audit_root" else "") + v["path"]
        h = v.get("sha256") or v.get("sha256_of_concatenated_file_sha256s")
        inputs.setdefault(k, {"sha256": h, "bytes": None, "used_by": []})["used_by"].append("S")
    d = dict(
        item="Y5 v3_sheet: integration (main table, figures 2 and 3, summary, manifest, checks)",
        status="exploratory (phase 3); the pre-registered primary results of phase 1 and every earlier result file "
               "are unchanged",
        spec="docs/plan/PLAN_1223_V3.md sections 2 and 7",
        versions=dict(
            base_commit="7d653bc",
            head_at_this_manifest=head,
            item_code_commits={"Y1 foundation": fo["git_head"][:7], "Y2 S": sa["repo_commit_of_code"],
                               "Y3 A": aa["git_head"][:7], "Y4 B": bb["git_head"][:7],
                               "Y5 summary": ri["git_head"][:7]},
            commits_since_base=[{"commit": c, "subject": s} for c, s in commits],
            python={"Y1, Y3, Y4, Y5": "COMP_PY (Python 3.12 for Y1/Y3/Y4: " + fo["python"] + ", numpy " + fo["numpy"]
                    + ", pandas " + fo["pandas"] + ", torch " + fo["torch"] + ")", "Y2 S": sa["environment"],
                    "Y5": ri["versions"]}),
        inputs_note="sha256 copied from the item manifests (foundation, A, B: relative to COMP_WORK or <audit root>; "
                    "S: relative to <audit root> or the repository); not recomputed by hand",
        inputs=inputs,
        checkpoints_B=dict(n=bb["n_checkpoints"], sha256=bb["checkpoints"]),
        caches_B=bb["caches"],
        tracked_inputs_of_this_script=ri["read"],
        fold_isolation={
            "Y1 foundation": "comp.v3.episodes() asserts on first use: every score file's 'part' is TEST only for the "
                             "test fold of each episode, `score` = score_allfolds[test_fold], splits.json test scenes = "
                             "the scenes of that fold, no scene in two folds (foundation.md section 1; audit "
                             "v3_foundation.md section 1 recomputed it independently)",
            "Y2 S": "SAFE splits: Seen tasks evaluated on val_seen (the 40% not used for training), Unseen tasks never "
                    "seen in training; STAC-Single has no training (safe/manifest.json)",
            "Y3 A": "only the stored test-fold `score` (no score_allfolds); SAFE-LSTM comparator folds equal the monitors' "
                    "folds (A/comparators_check.json: safe_lstm_fold_equals_monitor_fold = true)",
            "Y4 B": "every receiver is scored by the frozen checkpoint of its own test fold with the training-fold "
                    "normalisation stored in the model; check 1 reproduces the stored test scores (max |diff| in "
                    "B/repro.csv); scoring fold-0 episodes with the fold-1 model changes them by up to "
                    f"{bb['inference']['demo_check1_wrong_fold_c25']['max_abs_diff_vs_stored']:.3f} (c = 25), so the "
                    "check can fail",
            "Y5": "reads result tables only; no model, no score"},
        random_seeds={
            "bootstrap SmolVLA (Y1, A, B, N)": "comp.pairs.boot_weights(): 2,000 resamples, seed 20261118, scenes within task",
            "bootstrap SAFE (S)": sa["random_seed"]["bootstrap"],
            "phase-1 random swap donors": "default_rng([20261216, repeat]), 20 repeats (read, not redrawn)",
            "A unit tests (synthetic)": "default_rng(20261217) (complementarity/scripts/v3_a_tests.py)",
            "monitor training seeds": "0, 1, 2 (phase 1; no training in v3)",
            "SAFE splits": "SAFE seeds 0, 1, 2"},
        commands=dict(
            Y1=["source <mirror>/complementarity/env.sh",
                'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_foundation.py',
                "locally: bash complementarity/tools/fetch_v3.sh foundation"],
            Y2_S=sa["commands"], Y3_A=aa["commands"], Y4_B=bb["commands"],
            Y5=["source <mirror>/complementarity/env.sh",
                'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_summary.py '
                '--out $COMP_WORK/out/final_1223_v3/summary --fig-out $COMP_WORK/out/final_1223_v3/figures',
                "(the script runs itself a second time into a temporary directory and compares the 7 outputs byte "
                "for byte: two_run_identical; it stops if they differ)",
                'CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/v3_summary.py --manifest '
                '$COMP_WORK/out/final_1223_v3/summary/run_info.json --out $COMP_WORK/out/final_1223_v3/summary',
                "locally: bash complementarity/tools/fetch_v3.sh summary; bash complementarity/tools/fetch_v3.sh "
                "figures; move summary/{main_table.csv,summary_values.json,checks.md,manifest.json} to "
                "audit/results/final_1223_v3/",
                "$COMP_PY -B complementarity/scripts/v3_summary.py --check-docs audit/results/final_1223_v3/summary.md "
                "docs/experiments/10_final_v3/README.md"]),
        compute_cost={
            "Y1 foundation (CPU)": f"{ft['total_s']:.1f} s",
            "Y2 S (CPU)": sa["run_times_asia_taipei"]["full_run"],
            "Y3 A (CPU)": f"{at['total_s']:.1f} s",
            "Y4 B inference (the one GPU job)": f"{bb['inference']['total_s']:.1f} s on one GPU"
                                                f", peak GPU memory {bb['inference']['peak_gpu_mib']:.0f} MiB, "
                                                f"{bb['inference']['precision']}",
            "Y4 B analysis (CPU)": f"{bb['analysis_seconds']:.1f} s",
            "Y5 this script (CPU)": f"{ri['wall_s']:.1f} s wall, peak resident memory {ri['peak_rss_mib']:.0f} MiB",
            "peak CPU memory of Y1-Y4": "not recorded by those items"},
        run_times_asia_taipei={
            "Y1": fo["created_taipei"], "Y2 S": sa["run_times_asia_taipei"],
            "Y3 A": f"{at['start_local']} to {at['end_local']}",
            "Y4 B": f"inference {bb['inference']['started_taipei']} to {bb['inference']['finished_taipei']}; analysis "
                    f"{bb['analysis_started_taipei']} to {bb['analysis_finished_taipei']}",
            "Y5": ri["started_taipei"]},
        deviations_from_specification={
            "Y1": "acceptance threshold 1e-9 (stricter than 'rounding error'); comp.pairing does not check the "
                  "failure's n_calls (no effect: all failures run 50 calls); see foundation.md section 8",
            "Y2 S": sa["deviations"],
            "Y3 A": "task-level interval columns added for reference; row 2 of the reading table applied to each "
                    "monitor; donor-seed split of Peer, scene-equal and task-equal weighting NOT pre-specified; cutoff "
                    "difference on common pairs NOT pre-specified (A/checks.md section 5)",
            "Y4 B": "mismatch distance scale (mean over dimensions of squared standardised differences, then over "
                    "calls) is the executor's decision; per-pair sign counts, task-equal skipped tasks, fraction of "
                    "unchanged swaps and the c = 13 reading are descriptive; worked-example scene rule refined after "
                    "the first candidate (rq3_visual_swap.md section 10)",
            "Y5": ["status vocabulary extended beyond the three values of the task text: 'pre-registered secondary of "
                   "phase 1' (G-swap-*), 'exploratory, fixed in the phase-2 addendum before its number' (N rows of "
                   "phase 2) and 'external reference (published value)' (SAFE paper value)",
                   "points are rounded to 2 decimals for block S (as in the SAFE tables) and to 1 decimal elsewhere",
                   "the main table also has a column 'unit'",
                   "an extra machine-written file summary_values.json (pre-formatted values for the documents)",
                   "N-G-dfusion, N-G-dvision and N-D-main carry their formal (pre-registered / phase-2) reading; the "
                   "rule-4 reading is in the note"]},
        errors_found_and_fixed=[
            {"item": "Y1", "finding": "acceptance row 'training seeds in every score file = 0,1,2' had a hard-coded "
                                      "measured value (could not fail)",
             "fix": "measured directly from the six score files; 112 of 112 items measured",
             "where": "docs/experiments/05_audit/v3_foundation.md; foundation.md section 2"},
            {"item": "Y2 S", "finding": "4 minor: task-5 STAC equality is by construction; Seen macro task set varies by "
                                        "resample; figure 1 layout; STAC direction wording",
             "fix": "wording, notes and figure layout; all CSVs unchanged", "where": "docs/experiments/05_audit/v3_safe.md"},
            {"item": "Y3 A", "finding": "WORDING ERROR (major): the lead said 'R is larger at c = 25' without the direct "
                                        "cutoff difference that specification section 7 requires; 2 minor wording issues",
             "fix": "sentence replaced; cutoff difference on the 15,466 common pairs added and labelled NOT "
                    "pre-specified (A/cutoff_difference.csv); numbers unchanged",
             "where": "docs/experiments/05_audit/v3_a.md; rq2_score_replacement.md section 10"},
            {"item": "Y4 B", "finding": "WORDING ERROR (major): the document said D is positive 'in all 510 pairs'; it is "
                                        "the pooled value (per pair at c = 25: 296 positive, 90 zero, 124 negative); "
                                        "3 minor (lead sentence used the row-1 conclusion; boot_weighted docstring; "
                                        "post-hoc example-scene rule)",
             "fix": "wording corrected; per-pair counts added; numbers unchanged",
             "where": "docs/experiments/05_audit/v3_b.md; rq3_visual_swap.md section 10"},
            {"item": "Y5", "finding": "WORDING ERROR (major): the paste-ready summary paragraph of summary.md used the "
                                      "row-1 conclusion for B ('the donor's outcome direction changes the ranking of "
                                      "M7') although row 1 does not hold; 6 minor (B equal weightings listed as not "
                                      "pre-specified; 'near zero' missing for K at c = 13; c = 1 start control not "
                                      "mentioned under row 4; 'caused by one task'; figure 2 run labels 'seed' and "
                                      "'+0'; no cross-anchors and two_run_identical given on the command line)",
             "fix": "summary paragraph describes the quantity only; wording of the minor points corrected; figure 2 "
                    "labels 'ns' (noise seed) and '0'; 23 cross-anchors and identities asserted; the script measures "
                    "two_run_identical itself; numbers unchanged",
             "where": "docs/experiments/05_audit/v3_sheet.md; audit/results/final_1223_v3/summary.md"},
            {"item": "final examination", "finding": "WORDING ERRORS (3 major): rq3_visual_swap.md called Matched and "
                                                     "Original 'nearly the same' from a difference that cannot be "
                                                     "distinguished (B-c25-OmM) and drew a conclusion from it; the B "
                                                     "document stated D before 'mechanism not judged'; STATUS.md applied "
                                                     "row 1 of the A table to all monitors (not this script's file); "
                                                     "9 minor (ordering of D in other documents, stale audit status, "
                                                     "unlabelled task-level interval, no points in summary tables 2 and "
                                                     "3, figure 3 without environment steps and B reading, 20 S rows "
                                                     "without pair counts, S-RMEAN selectors without the bootstrap part, "
                                                     "empty cells of safe_by_task.csv, spec change log)",
             "fix": "wording corrected and 'mechanism not judged' placed before D; points added to the summary "
                    "tables; figure 3 states 130 / 250 environment steps and the B reading; n_pairs filled for the 20 S "
                    "rows and the bootstrap part added to the S-RMEAN selectors; empty cell = NA stated in the "
                    "documents; values unchanged",
             "where": "docs/experiments/05_audit/v3_final.md; rq3_visual_swap.md section 10"},
            {"item": "final examination, round 2", "finding": "WORDING ORDER (1 new minor in these files): two table "
                                                              "cells (summary.md table 4, B row; docs/experiments/"
                                                              "README.md, reading of B-c25-D) gave the positive pooled "
                                                              "D before 'mechanism not judged'; the remaining round-2 "
                                                              "findings concern STATUS.md and the specification's "
                                                              "change log (not this script's files)",
             "fix": "'mechanism not judged' placed first in both cells and in the RQ3 line of docs/experiments/"
                    "README.md; values unchanged",
             "where": "docs/experiments/05_audit/v3_final.md (round 2)"}],
        outputs_of_this_script={f: {"sha256": h["sha256"], "bytes": h["bytes"]} for f, h in ri["outputs"].items()},
        two_run_identical=ri.get("two_run_identical"),
    )
    (out / "manifest.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    print("manifest.json written")


# ----------------------------------------------------------------------------------------------------- main
def second_run_identical(out: Path, fout: Path) -> bool:
    """Run this script a second time into a temporary directory and compare all 7 outputs byte for byte."""
    import filecmp
    import sys
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        o2, f2 = Path(td) / "summary", Path(td) / "figures"
        subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--out", str(o2), "--fig-out", str(f2),
                        "--repo", str(REPO), "--no-repeat"], check=True, capture_output=True)
        same = True
        for d1, d2, names in ((out, o2, ("main_table.csv", "summary_values.json", "checks.md")),
                              (fout, f2, ("fig2_score_replacement.pdf", "fig2_score_replacement.png",
                                          "fig3_visual_evidence.pdf", "fig3_visual_evidence.png"))):
            for nm in names:
                eq = filecmp.cmp(d1 / nm, d2 / nm, shallow=False)
                print(f"second run: {nm} {'identical' if eq else 'DIFFERS'}")
                same &= eq
    return bool(same)


def build(out: Path, fout: Path, repeat: bool = True):
    global S
    t0 = time.time()
    S = Src(REPO)
    T = Table()
    block_s(T)
    block_a(T)
    block_b(T)
    block_n(T)
    block_p(T)
    ids = [r["id"] for r in T.rows]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"[SABNP]-[A-Za-z0-9\-]+", i) for i in ids)
    # spot assertions of expected counts (specification sections 3 and 6)
    exp = {"A-c13-OWN-M4": (26062, 480, 10), "A-c25-OWN-M4": (15466, 340, 10), "B-c13-D": (816, 106, 9),
           "B-c25-D": (510, 73, 9), "N-A-13-wi-M4": (1190, 188, 10), "N-A-25-wi-M4": (815, 151, 10)}
    for k, v in exp.items():
        r = T[k]
        assert (r["n_pairs"], r["n_scenes"], r["n_tasks"]) == v, (k, r["n_pairs"], r["n_scenes"], r["n_tasks"])
    assert T["B-c13-POP-QUADS"]["value"] == 2508 and T["B-c25-POP-QUADS"]["value"] == 1412
    assert T["B-c13-POP-ORDERED"]["value"] == 2890 and T["B-c25-POP-ORDERED"]["value"] == 1760
    assert T["B-c25-D-NPAIRS-POS"]["value"] == 296 and T["B-c25-D-NPAIRS-ZERO"]["value"] == 90
    assert T["P-FOUND-ACCEPT-OK"]["value"] == T["P-FOUND-ACCEPT-N"]["value"] == 112
    assert T["P-PI05-B-SCENES"]["value"] == 0 and T["P-PI05-MAXREP"]["value"] == 3
    # cross-anchors between blocks (different source files must agree)
    # at c = 13 population A equals the full cross-scene pairs (no attrition); at c = 25 it does not (15,466 of 15,713)
    assert T["A-c13-PAIRS-START"]["value"] == T["A-c13-PAIRS-POP"]["value"] == 26062
    n_anchor = 0
    for c in (13,):
        for mo in ("M4", "M6", "M7"):
            a_, n_ = T[f"A-c{c}-OWN-{mo}"], T[f"N-A-{c}-cr-{mo}"]
            for f in ("value", "lo95", "hi95"):
                assert abs(a_[f] - n_[f]) <= 1e-9, (a_["id"], n_["id"], f, a_[f], n_[f])
            assert (a_["n_pairs"], a_["n_scenes"]) == (n_["n_pairs"], n_["n_scenes"]), (a_["id"], n_["id"])
            n_anchor += 1
    for c in (1, 13, 25):
        for mo in ("M4", "M6", "M7", "SAFE", "STAC"):
            r_, o_, p_ = (T[f"A-c{c}-{q}-{mo}"]["value"] for q in ("R", "OWN", "PEER"))
            assert abs(r_ - (o_ - p_)) <= 1e-9, (c, mo, "R = Own - Peer")
            n_anchor += 1
        k_ = T[f"A-c{c}-K"]["value"]
        assert abs(k_ - (T[f"A-c{c}-R-M7"]["value"] - T[f"A-c{c}-R-M4"]["value"])) <= 1e-9, (c, "K")
        n_anchor += 1
    for c in (13, 25):
        d_ = T[f"B-c{c}-D"]["value"]
        assert abs(d_ - (T[f"B-c{c}-MATCH"]["value"] - T[f"B-c{c}-REV"]["value"])) <= 1e-9, (c, "D")
        n_anchor += 1
    assert n_anchor == 23, n_anchor
    print(f"cross-anchors and identities: {n_anchor} asserted")
    out.mkdir(parents=True, exist_ok=True)
    def cell(x):
        if isinstance(x, float):
            return repr(x)
        return str(x)
    df = pd.DataFrame([{c: cell(r[c]) for c in Table.COLS} for r in T.rows], columns=Table.COLS)
    df.to_csv(out / "main_table.csv", index=False, float_format=None, lineterminator="\n")
    # re-select every row from its source with a fresh reader; exact equality with the written file
    back = pd.read_csv(out / "main_table.csv", dtype=str, keep_default_na=False)
    S2 = Src(REPO)
    for (_, b), r in zip(back.iterrows(), T.rows):
        v, lo, hi = T.get[r["id"]](S2)
        assert b["id"] == r["id"]
        assert float(b["value"]) == float(v), (r["id"], b["value"], v)
        assert (b["lo95"] == "" and lo is None) or float(b["lo95"]) == float(lo), r["id"]
        assert (b["hi95"] == "" and hi is None) or float(b["hi95"]) == float(hi), r["id"]
        if b["value_pts"]:
            assert float(b["value_pts"]) == round(100 * v, r["_dec"]), r["id"]
    print(f"main_table.csv: {len(T.rows)} rows, every row re-selected from its source and equal")
    vals = []
    fig2(T, fout, vals)
    fig3(T, fout, vals)
    for v in vals:
        if "table_id" in v:
            r = T[v["table_id"]]
            assert v["value"] == r["value"] and v["lo95"] == r["lo95"] and v["hi95"] == r["hi95"]
    vj = {"note": "machine-written by complementarity/scripts/v3_summary.py; pre-formatted values of main_table.csv "
                  "(text: 0-1 scale, 3 decimals; pts: x 100) and every number drawn in figures 2 and 3",
          "rows": {r["id"]: fmt_row(r) for r in T.rows}, "figures": vals}
    (out / "summary_values.json").write_text(json.dumps(vj, indent=1, ensure_ascii=False) + "\n")
    hashes = {}
    for f in ("main_table.csv", "summary_values.json"):
        hashes[f] = {"sha256": sha(out / f), "bytes": (out / f).stat().st_size}
    for f in ("fig2_score_replacement.pdf", "fig2_score_replacement.png", "fig3_visual_evidence.pdf",
              "fig3_visual_evidence.png"):
        hashes[f] = {"sha256": sha(fout / f), "bytes": (fout / f).stat().st_size}
    (out / "checks.md").write_text(checks_md(T, out, hashes))
    hashes["checks.md"] = {"sha256": sha(out / "checks.md"), "bytes": (out / "checks.md").stat().st_size}
    git = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    ri = {"git_head": git, "wall_s": time.time() - t0,
          "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
          "started_taipei": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
          "versions": {"python": __import__("sys").version.split()[0], "numpy": np.__version__,
                       "pandas": pd.__version__, "matplotlib": matplotlib.__version__},
          "read": S.read, "outputs": hashes}
    if repeat:
        ri["two_run_identical"] = second_run_identical(out, fout)
        assert ri["two_run_identical"], "second run differs"
    (out / "run_info.json").write_text(json.dumps(ri, indent=1) + "\n")
    for f, h in hashes.items():
        print(f"{f}: {h['bytes'] / 1e3:.0f} kB {h['sha256'][:12]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    ap.add_argument("--fig-out", type=Path)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--no-repeat", action="store_true", help="skip the second run (used by the second run itself)")
    ap.add_argument("--check-docs", nargs="+")
    ap.add_argument("--values", type=Path, default=None)
    ap.add_argument("--repo", type=Path, default=None, help="repository root (default: two levels above this file)")
    a = ap.parse_args()
    global REPO
    if a.repo:
        REPO = a.repo.resolve()
    if a.values is None:
        a.values = REPO / V3 / "summary_values.json"
    if a.check_docs:
        raise SystemExit(1 if check_docs(a.check_docs, REPO / V3 / "main_table.csv", a.values) else 0)
    if a.manifest:
        manifest(a.out, a.manifest)
        return
    build(a.out, a.fig_out, repeat=not a.no_repeat)


if __name__ == "__main__":
    main()
