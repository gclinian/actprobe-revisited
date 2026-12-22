#!/usr/bin/env python3
"""LaTeX number macros for the training-length (A) and data-amount (B) experiments of RQ4
(docs/plan/PLAN_GF_LEARNING.md; an exploratory training diagnostic added on 22 December 2026 after all earlier
results), generated from the result tables of the single formal evaluation of run gf_learning_v1.

    python3 -B complementarity/scripts/gf_learning_report_numbers.py          # write docs/report/gfl_numbers.tex
                                                                             # and the byte-identical poster copy
    python3 -B complementarity/scripts/gf_learning_report_numbers.py --check  # regenerate in memory, re-derive

Sources (all in complementarity/results/gf_learning_v1/; read only):
    metrics.csv           same-scene AUROC of every arm (true labels, perm0-perm4, pooled subsets, reference rows)
    contrasts.csv         the eight judged contrasts (true labels and their perm0 control rows) and 45 descriptive rows
    perm_replicates.csv   the judged contrasts and the control levels under each of the five permutation sets
    training_summary.csv  per arm: fits, A10 stops, share of fits with the overfitting sign, epoch quartiles
    checks.json           pairs, controls, regression against gf25_v1, unit tests, self-test, training time
    manifest.json         counts of fits per batch, arms, selections; settings
    selected.csv          the selected candidate per arm, fold, seed and rule (median selected epochs, A10 = A100)
    fits.csv, splits.csv, unit_tests.json, precheck.json   second code path of --check and counts
Outputs (byte-identical): docs/report/gfl_numbers.tex, docs/poster/gfl_numbers.tex. Input after v3_numbers.tex
(e.g. right after \\input{qb_numbers}); the file stops the build otherwise.

Ids (all start with GL-) and what each command prints (macros of v3_numbers.tex):
  Levels, one per row of metrics.csv (v lo hi np ns nt; AUROC x 100, 1 decimal):
    GL-<TRUE|PERM0..PERM4>-<GF4|GF6|GF7>-P<025|050|075|100>-U<0..3|POOL>-<A10|A100|ARANK|U700>
        e.g. \\Vci{GL-TRUE-GF4-P100-U0-A100} -> 71.4 [66.9, 75.5]
        U0 = all training scenes (100 %); U1..U3 = subset seeds 20261222..20261224; POOL = mean of subsets 1-3
    <level id>-S0, -S1, -S2   one training seed (\\V only), true-label rows
    <perm level id>-FLAG      $^{\\dagger}$ if the lower bound is above 50 (level condition violated), else empty
    GL-REF-GF25-<GF4|GF6|GF7>, GL-REF-P1-<M4|M6|M7>   reference rows (gf25_v1 and the phase-1 monitors)
  Differences (signed points, v lo hi np ns nt):
    GL-<id>           contrasts.csv, true labels; id upper-cased, e.g. GL-A-DD, GL-B-DD, GL-A-DRANK, GL-B-D25-U2,
                      GL-B-D25-POOL, GL-REG-GF4, GL-REF-M. Judged: A-D10 A-D100 A-DD A-OWN7 A-OWN4 B-D25 B-D100
                      B-DD; every other row is descriptive (no reading word).
    GL-<id>-PERM0     the same judged contrast under permutation 0 (control row of contrasts.csv)
    GL-<id>-PERM1..4  under permutation sets 1-4 (perm_replicates.csv), controls
    GL-<id>-PERM<r>-FLAG   $^{\\dagger}$ if set r violates the control of this contrast (checks.json), else empty
    GL-<id>-PERM0-MAXLO    largest lower bound of the perm0 arms of the contrast (level, points)
    GL-<id>-NVIOL          permutation sets (of 5) that violate the control condition (count)
  Counts (\\V, integers): GL-N-FITS, GL-N-FITS-K1..K4, GL-N-FITS-PER-ARM, GL-N-ARMS, GL-N-SELECTIONS,
    GL-N-MODELS-PER-ARM, GL-N-PAIRS, GL-N-SCENES, GL-N-TASKS, GL-N-EPOCHS, GL-N-PATIENCE, GL-N-GRID, GL-N-FOLDS,
    GL-N-SEEDS, GL-N-PERMSETS, GL-N-SUBSETS, GL-N-JUDGED, GL-N-UNSTABLE, GL-N-UCHECKS, GL-U-STEP, GL-U-MAX, GL-N-TRSCENES-P<pct>,
    GL-N-TRRUNS-P<pct>, GL-N-A10STOPPED, GL-N-UNITTESTS, GL-N-PRECHECK, GL-N-EVALSELFTEST,
    GL-REG-NCELLS, GL-REG-NIDENT, GL-REG-NSEL, GL-REG-NSELEQ
  GL-REG-MAXDIFF  largest absolute difference of the A10 scores at 100 % from gf25_v1 (scientific)
  GL-TRAIN-H      summed training time of all fits, hours, 1 decimal
  Training curves (descriptive):
    GL-OVF-<TRUE|PERM0..4>-<group>-P<pct>-U<u>   share of the arm's 60 fits with the overfitting sign (percent,
        1 decimal; plan section 5: validation BCE at epoch 100 above the fit's minimum and train BCE at epoch 100
        below the train BCE at the epoch of that minimum)
    GL-OVF-TRUE-MIN, -MAX; GL-OVF-PERM-MIN, -MAX   smallest / largest of these shares over the true / permuted arms
    GL-SELEP-<TRUE>-<group>-P<pct>-U<u>-<rule>-<MED|MIN|MAX>   epoch (counted from 1) of the selected weights over
        the 15 selected models (fold x seed) of the arm (selected.csv cand_epoch); median, smallest, largest
    GL-A10STOP-TRUE-<group>-P<pct>-U<u>-MED   median epoch at which the patience-10 rule fired, over the 60 fits
    GL-SAMEW-TRUE-<group>-P<pct>-U<u>   number of the 15 (fold, seed) in which A10 and A100 selected the same
        grid cell and epoch
Formats and rounding are those of v3_numbers.tex (functions imported from v3_report_numbers.py, not modified):
rounded once, half to even, from the unrounded value in the CSV; a difference that rounds to 0 keeps the sign of its
raw value; an exact 0 prints as 0.0. Medians of epochs are integers or halves and are printed exactly.

--check: (1) both files on disk equal what the generator writes now and each other; (2) every macro is re-derived
on a second code path (positional csv.reader, '%.1f' formatting, counts and epochs recounted from fits.csv and
splits.csv, flags recomputed from the unrounded perm_replicates.csv values with an own map of contrast -> arms) and
compared; (3) the control conditions, readings and numbers of violating permutation sets of the eight judged
contrasts are recomputed from the unrounded values (plan section 5) and equal those of contrasts.csv; (4) no GL- id
is defined in any other docs/report/*_numbers.tex file and every id has the prefix; (5) every GL- id that
docs/report/main_rq4.tex (and, if they use any, docs/report/main.tex and the poster sources) uses with a field is
defined. Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)
import v4_report_numbers as v4  # noqa: E402  (count_text, defined; not modified)

REPO = base.REPO
R = "complementarity/results/gf_learning_v1/"
METRICS = R + "metrics.csv"
CONTRASTS = R + "contrasts.csv"
PERMREP = R + "perm_replicates.csv"
TSUM = R + "training_summary.csv"
CHECKS = R + "checks.json"
MANIFEST = R + "manifest.json"
SELECTED = R + "selected.csv"
FITS = R + "fits.csv"
SPLITS = R + "splits.csv"
UNITTESTS = R + "unit_tests.json"
PRECHECK = R + "precheck.json"
SOURCES = [METRICS, CONTRASTS, PERMREP, TSUM, CHECKS, MANIFEST, SELECTED, FITS, SPLITS, UNITTESTS, PRECHECK]
OUTS = ["docs/report/gfl_numbers.tex", "docs/poster/gfl_numbers.tex"]
USERS = ["docs/report/main_rq4.tex", "docs/report/main.tex", "docs/poster/poster.tex", "docs/poster/poster_v5.tex"]
PREFIX = "GL-"
STATUS = "exploratory training diagnostic added after all earlier results (PLAN_GF_LEARNING.md, run gf_learning_v1)"
JUDGED = ["A-D10", "A-D100", "A-DD", "A-OWN7", "A-OWN4", "B-D25", "B-D100", "B-DD"]
RULES = ["A10", "A100", "ARANK", "U700"]
FLAG = "$^{\\dagger}$"
EPCOL = {"A10": "a10_epoch", "A100": "a100_epoch", "ARANK": "arank_epoch", "U700": "u700_epoch"}


def jload(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def all_equal(vals, what):
    vals = list(vals)
    assert vals and all(v == vals[0] for v in vals), (what, vals)
    return vals[0]


def arm_key(labels, group, fraction, subset) -> str:
    """'TRUE-GF4-P025-U1' from the columns of metrics.csv / training_summary.csv / selected.csv."""
    u = "POOL" if subset == "pool" else "U" + str(int(subset))
    return f"{labels.upper()}-{group}-P{int(fraction):03d}-{u}"


def level_id(arm_id: str) -> str:
    if arm_id.startswith("ref-gf25_v1-"):
        return "GL-REF-GF25-" + arm_id.split("-")[-1]
    if arm_id.startswith("ref-phase1-"):
        return "GL-REF-P1-" + arm_id.split("-")[-1]
    lab, grp, p, u, rule = arm_id.split("-")
    return "GL-" + "-".join([lab.upper(), grp, p.upper(), u.upper(), rule])


def median_txt(vals) -> str:
    """Median of integers, printed exactly (integer or .5)."""
    s = sorted(Decimal(v) for v in vals)
    n = len(s)
    m = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    assert m * 2 == (m * 2).to_integral_value(), m
    return str(int(m)) if m == m.to_integral_value() else format(m.normalize(), "f")


def fmt(kind: str, raw: str) -> str:
    if kind == "flag":
        return raw
    if kind == "med":
        return median_txt([raw])
    return base.fmt(kind, raw)


# Own map contrast -> arms used by the level condition (plan section 5); checked against checks.json.
def arms_of(cid: str, lab: str) -> list:
    def a(g, p, u, r):
        return f"{lab}-{g}-p{p}-u{u}-{r}"
    m = {
        "A-D10": [a("GF7", "100", 0, "A10"), a("GF4", "100", 0, "A10")],
        "A-D100": [a("GF7", "100", 0, "A100"), a("GF4", "100", 0, "A100")],
        "A-OWN7": [a("GF7", "100", 0, "A100"), a("GF7", "100", 0, "A10")],
        "A-OWN4": [a("GF4", "100", 0, "A100"), a("GF4", "100", 0, "A10")],
        "B-D25": [a("GF7", "025", 1, "A100"), a("GF4", "025", 1, "A100")],
    }
    m["A-DD"] = m["A-D10"] + m["A-D100"]
    m["B-D100"] = m["A-D100"]
    m["B-DD"] = m["A-D100"] + m["B-D25"]
    return m[cid]


# ------------------------------------------------------------------------------------------------ entries
def entries() -> list:
    """[(id, kind, raw fields, comment)] in output order."""
    out = []
    empty = dict(v="", lo="", hi="", np="", ns="", nt="")
    met = base.read_csv(METRICS)
    for r in met:
        i = level_id(r["arm_id"])
        role = r["role"]
        if role == "reference":
            com = (f"same-scene AUROC, reference row {r['arm_id']} (rule {r['rule']}) on the same 815 pairs "
                   f"[AUROC (0-1); listed with the {STATUS}; descriptive only]")
        else:
            what = {"estimate": "true labels", "pooled": "true labels, mean of subsets 1-3",
                    "control": f"labels {r['labels']} (permuted within task), control"}[role]
            com = (f"same-scene AUROC of {r['group']} at {r['fraction']} % of the training scenes, subset "
                   f"{r['subset']}, rule {r['rule']}, c = 25, mean of 3 seeds, {what}, batch {r['batch']} "
                   f"[AUROC (0-1); {STATUS}; levels get no reading word]")
        out.append((i, "level", dict(v=r["estimate"], lo=r["ci_lo"], hi=r["ci_hi"], np=r["n_pairs"],
                                     ns=r["n_cells"], nt=r["n_tasks"]), com))
        if r["labels"] == "true" and role in ("estimate", "pooled"):
            for s in ("0", "1", "2"):
                out.append((f"{i}-S{s}", "level", dict(empty, v=r["seed" + s]),
                            f"{i}, training seed {s} only [AUROC (0-1); {STATUS}; descriptive]"))
        if role == "control":
            fl = FLAG if float(r["ci_lo"]) > 0.5 else ""
            out.append((f"{i}-FLAG", "flag", dict(empty, v=fl),
                        f"{i}: dagger if its lower bound is above 50 (level condition of the control violated)"))
    ck = jload(CHECKS)
    for r in base.read_csv(CONTRASTS):
        cid = r["id"]
        if r["labels"] == "true":
            i = "GL-" + cid.upper()
            if cid in JUDGED:
                rd = {"higher": "above zero", "lower": "below zero",
                      "cannot be distinguished": "cannot be distinguished from zero"}.get(r["reading_en"], "")
                note = r["note"] or "no note"
                com = (f"{cid} = {r['contrast']}, rule {r['rule']}, {r['role']} (judged), true labels [difference "
                       f"in AUROC (0-1); {STATUS}; perm0 control: level {r['level_ok']}, difference {r['diff_ok']}, "
                       f"passed {r['control_pass']}; reading: {r['reading_en']} ({r['reading_zh']}), write "
                       f"'{rd}'; {note}]")
            else:
                com = (f"{cid} = {r['contrast']}, rule {r['rule']}, true labels [difference in AUROC (0-1); "
                       f"{STATUS}; descriptive only, no reading word]")
        else:
            assert r["labels"] == "perm0" and r["role"] == "control" and cid in JUDGED, r
            i = "GL-" + cid.upper() + "-PERM0"
            com = (f"{cid} under permutation 0 (decides the control) [difference in AUROC (0-1); {STATUS}; "
                   f"control row, no reading]")
        out.append((i, "diff", dict(v=r["estimate"], lo=r["ci_lo"], hi=r["ci_hi"], np=r["n_pairs"],
                                    ns=r["n_cells"], nt=r["n_tasks"]), com))
    con_true = {r["id"]: r for r in base.read_csv(CONTRASTS) if r["labels"] == "true"}
    for r in base.read_csv(PERMREP):
        if r["kind"] != "contrast" or r["perm_rep"] == "0":
            continue
        cid = r["id"]
        out.append((f"GL-{cid.upper()}-PERM{r['perm_rep']}", "diff",
                    dict(empty, v=r["estimate"], lo=r["ci_lo"], hi=r["ci_hi"]),
                    f"{cid} under permutation set {r['perm_rep']} (replicate; control, no reading) "
                    f"[difference in AUROC (0-1); {STATUS}]"))
    for cid in JUDGED:
        c = ck["controls"][cid]
        for rep in range(5):
            x = c["replicates"][str(rep)]
            fl = "" if (x["level_ok"] and x["diff_ok"]) else FLAG
            out.append((f"GL-{cid}-PERM{rep}-FLAG", "flag", dict(empty, v=fl),
                        f"{cid}: dagger if permutation set {rep} violates its control condition (level "
                        f"{x['level_ok']}, difference {x['diff_ok']})"))
        mx = max(c["perm0"]["arms_ci_lo"].values(), key=float)
        out.append((f"GL-{cid}-PERM0-MAXLO", "level", dict(empty, v=repr(mx)),
                    f"{cid}: largest lower bound of its perm0 arms (level condition: not above 50) "
                    f"[AUROC (0-1); {STATUS}]"))
        assert c["n_reps_violating"] == int(con_true[cid]["n_reps_violating"]), cid
        out.append((f"GL-{cid}-NVIOL", "count", dict(empty, v=str(c["n_reps_violating"])),
                    f"{cid}: permutation sets of 5 that violate a control condition; 2 or more: note "
                    f"'control unstable' (plan section 5) [count; {STATUS}]"))
    mf = jload(MANIFEST)
    st = mf["settings"]
    ts = base.read_csv(TSUM)
    sp = base.read_csv(SPLITS)
    reg = ck["regression_vs_gf25_v1"]
    gate = ck["completeness_gate"]
    ut = jload(UNITTESTS)
    pc = jload(PRECHECK)
    assert ut["all_passed"] and pc["passed"]
    trscenes = {p: n * 10 for p, n in st["scenes_per_task"].items()}
    assert len({r["task_id"] for r in sp}) == 10
    counts = [
        ("GL-N-FITS", mf["counts"]["fits"], "fits of the formal run, batches K1-K4"),
        ("GL-N-ARMS", mf["counts"]["arms"], "arms (labels x group x fraction x subset x rule)"),
        ("GL-N-SELECTIONS", mf["counts"]["selections"], "selections (arm x fold x seed)"),
        ("GL-N-FITS-PER-ARM", all_equal([int(r["n_fits"]) for r in ts], "fits per arm"),
         "fits per labels x group x fraction x subset (5 folds x 3 seeds x 4 grid cells)"),
        ("GL-N-MODELS-PER-ARM", len(st["folds"]) * len(st["seeds"]), "selected models per arm and rule"),
        ("GL-N-PAIRS", ck["pairs"]["n_pairs"], "same-scene test pairs at c = 25"),
        ("GL-N-SCENES", ck["pairs"]["n_scenes"], "scenes of the test pairs"),
        ("GL-N-TASKS", ck["pairs"]["n_tasks"], "tasks of the test pairs"),
        ("GL-N-EPOCHS", st["max_epochs"], "epochs of every fit (no early stopping)"),
        ("GL-N-PATIENCE", st["patience_sim"], "patience simulated by rule A10"),
        ("GL-N-GRID", len(st["grid"]), "grid cells (learning rate x weight decay)"),
        ("GL-N-FOLDS", len(st["folds"]), "scene-grouped folds"),
        ("GL-N-SEEDS", len(st["seeds"]), "training seeds"),
        ("GL-N-PERMSETS", len(st["perm_reps"]), "permutation sets (0 decides, 1-4 replicates)"),
        ("GL-N-SUBSETS", len(st["subset_seeds"]), "subset draws of the smaller fractions"),
        ("GL-N-UCHECKS", st["u_max"] // st["u_step"], "update checks of rule U700"),
        ("GL-U-STEP", st["u_step"], "updates between two checks of rule U700"),
        ("GL-U-MAX", st["u_max"], "last update check of rule U700"),
        ("GL-N-A10STOPPED", sum(int(r["n_a10_stopped"]) for r in ts), "fits in which the patience-10 rule fired"),
        ("GL-N-UNITTESTS", len(ut["expected_tests"]), "unit tests of the training side (all passed)"),
        ("GL-N-PRECHECK", len(pc["checks"]), "data checks before training (all passed)"),
        ("GL-N-EVALSELFTEST", gate["selftest"]["n_tests"], "self-tests of the evaluation script (all passed)"),
        ("GL-N-JUDGED", len(JUDGED), "comparisons with a reading word (plan section 5)"),
        ("GL-N-UNSTABLE", sum(1 for c in JUDGED if ck["controls"][c]["n_reps_violating"] >= 2),
         "judged comparisons with the note 'control unstable' (2 or more of 5 permutation sets violate)"),
        ("GL-REG-NCELLS", reg["n_cells"], "A10 fits at 100 % compared with gf25_v1"),
        ("GL-REG-NIDENT", reg["n_bit_identical"], "of them bit-identical in their scores"),
        ("GL-REG-NSEL", reg["n_selected"], "selections compared with gf25_v1"),
        ("GL-REG-NSELEQ", reg["n_selection_equal"], "of them equal"),
    ]
    for b in ("K1", "K2", "K3", "K4"):
        counts.append((f"GL-N-FITS-{b}", mf["counts"]["fits_per_batch"][b], f"fits of batch {b}"))
    for p in ("25", "50", "75", "100"):
        counts.append((f"GL-N-TRSCENES-P{int(p):03d}", trscenes[p], f"training scenes per fold at {p} %"))
        runs = all_equal([sum(int(r["n_episodes"]) for r in sp if r["fold"] == f and r["fraction"] == p
                              and r["subset"] == su)
                          for f in {r["fold"] for r in sp} for su in {r["subset"] for r in sp if r["fraction"] == p}],
                         "runs per fold")
        counts.append((f"GL-N-TRRUNS-P{int(p):03d}", runs, f"training runs per fold at {p} %"))
    for i, n, what in counts:
        out.append((i, "count", dict(empty, v=str(n)), f"{what} [count; {STATUS}]"))
    out.append(("GL-REG-MAXDIFF", "sci", dict(empty, v=repr(reg["max_abs_diff"])),
                f"largest absolute difference of the A10 scores at 100 % from gf25_v1 [0-1 scale; {STATUS}]"))
    out.append(("GL-TRAIN-H", "ms", dict(empty, v=repr(ck["train_time_s_total"] / 3600)),
                f"summed training time of all fits, hours [{STATUS}]"))
    # training curves
    shares = {"true": [], "perm": []}
    for r in ts:
        k = arm_key(r["labels"], r["group"], r["fraction"], r["subset"])
        out.append((f"GL-OVF-{k}", "share", dict(empty, v=r["share_overfit_sign"]),
                    f"share of the 60 fits of {k} with the overfitting sign (plan section 5) [share (0-1); "
                    f"{STATUS}; descriptive]"))
        shares["true" if r["labels"] == "true" else "perm"].append(r["share_overfit_sign"])
        if r["labels"] == "true":
            out.append((f"GL-A10STOP-{k}-MED", "med", dict(empty, v=r["a10_stop_epoch_median"]),
                        f"median epoch (from 1) at which the patience-10 rule fired, 60 fits of {k} [{STATUS}]"))
    for lab in ("true", "perm"):
        for suf, pick in (("MIN", min), ("MAX", max)):
            out.append((f"GL-OVF-{lab.upper()}-{suf}", "share", dict(empty, v=pick(shares[lab], key=float)),
                        f"{'smallest' if pick is min else 'largest'} share of fits with the overfitting sign over "
                        f"the {lab} arms [share (0-1); {STATUS}; descriptive]"))
    sel = [r for r in base.read_csv(SELECTED) if r["labels"] == "true"]
    arms = []
    for r in sel:
        k = arm_key(r["labels"], r["group"], r["fraction"], r["subset"])
        if k not in arms:
            arms.append(k)
    for k in arms:
        rows = [r for r in sel if arm_key(r["labels"], r["group"], r["fraction"], r["subset"]) == k]
        for rule in RULES:
            ep = [r["cand_epoch"] for r in rows if r["rule"] == rule]
            assert len(ep) == 15, (k, rule)
            for suf, val in (("MED", median_txt(ep)), ("MIN", str(min(int(e) for e in ep))),
                             ("MAX", str(max(int(e) for e in ep)))):
                out.append((f"GL-SELEP-{k}-{rule}-{suf}", "med", dict(empty, v=val),
                            f"{suf.lower()} epoch (from 1) of the weights selected by rule {rule}, 15 selected "
                            f"models of {k} [{STATUS}; descriptive]"))
        same = 0
        for f in range(5):
            for s in range(3):
                pick = {r["rule"]: (r["cfg"], r["cand_epoch"]) for r in rows
                        if r["fold"] == str(f) and r["seed"] == str(s)}
                same += pick["A10"] == pick["A100"]
        out.append((f"GL-SAMEW-{k}", "count", dict(empty, v=str(same)),
                    f"(fold, seed) of 15 in which A10 and A100 selected the same grid cell and epoch, {k} "
                    f"[count; {STATUS}]"))
    ids = [e[0] for e in out]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    assert not dup, f"duplicate id: {dup}"
    assert all(x.startswith(PREFIX) for x in ids)
    return out


def macros(ents) -> list:
    res = []
    for id_, kind, raw, com in ents:
        res.append((id_, "v", fmt(kind, raw["v"]), com))
        assert (raw["lo"] == "") == (raw["hi"] == ""), id_
        if raw["lo"] != "":
            res.append((id_, "lo", fmt(kind, raw["lo"]), com))
            res.append((id_, "hi", fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            t = v4.count_text(raw[f])
            if t is not None:
                res.append((id_, f, t, com))
    return res


HEAD = r"""% gfl_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/gf_learning_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/gf_learning_report_numbers.py   (self-test: add --check)
% docs/report/gfl_numbers.tex and docs/poster/gfl_numbers.tex are byte-identical.
%SRC%% Status: every number here belongs to the training-length (A) and data-amount (B) experiments of RQ4, an
% EXPLORATORY TRAINING DIAGNOSTIC ADDED AFTER ALL EARLIER RESULTS (docs/plan/PLAN_GF_LEARNING.md, run
% gf_learning_v1). It enters no earlier conclusion; earlier readings (V4: G(Hybrid), I, Delta7 not judged; gf25_v1)
% are unchanged. Only the eight judged contrasts under true labels (A-D10, A-D100, A-DD, A-OWN7, A-OWN4, B-D25,
% B-D100, B-DD) have a reading (plan section 5; the reading follows permutation 0); every other row is descriptive;
% PERM rows are controls.
% Same fields, formats and rounding as v3_numbers.tex (functions imported from v3_report_numbers.py):
% AUROC levels: points (x 100, 1 decimal); differences: signed points; shares: percent; counts: integers.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname GflNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{gfl_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname GflNumbersLoaded\endcsname{}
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


def other_ids() -> set:
    ids = set()
    for p in sorted((REPO / "docs/report").glob("*_numbers.tex")):
        if p.name == "gfl_numbers.tex":
            continue
        ids |= {k[0] for k in v4.defined(p.read_text(encoding="utf-8"))}
    return ids


# ------------------------------------------------------------------------------------------------ --check
def table(rel):
    with open(REPO / rel, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        rows = list(rd)
    return {h: n for n, h in enumerate(hdr)}, rows


def independent() -> dict:
    """Second code path: positional csv.reader, '%.nf' formatting; counts, epochs, shares and flags recounted from
    fits.csv, splits.csv and the unrounded control values."""
    def sg(x, d):
        s = "%.*f" % (d, abs(x))
        return s if x == 0 else ("-" if x < 0 else "+") + s

    def cnt(n):
        return "{:,}".format(int(n)).replace(",", "{,}")

    def pct(x):
        return "%.1f\\%%" % (100 * x)

    def med(v):
        v = sorted(v)
        n = len(v)
        m = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        return "%d" % m if m == int(m) else "%.1f" % m

    out = {}
    ix, rows = table(METRICS)
    perm_lo = {}
    for x in rows:
        a = x[ix["arm_id"]]
        parts = a.split("-")
        if parts[0] == "ref":
            name = ("GL-REF-GF25-" if parts[1] == "gf25_v1" else "GL-REF-P1-") + parts[2]
        else:
            name = "GL-" + "-".join(p.upper() if k in (0, 2, 3) else p for k, p in enumerate(parts))
        for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
            out[(name, fld)] = "%.1f" % (100 * float(x[ix[col]]))
        for fld, col in (("np", "n_pairs"), ("ns", "n_cells"), ("nt", "n_tasks")):
            out[(name, fld)] = cnt(x[ix[col]])
        if x[ix["labels"]] == "true" and x[ix["role"]] in ("estimate", "pooled"):
            for k in range(3):
                out[(name + "-S%d" % k, "v")] = "%.1f" % (100 * float(x[ix["seed%d" % k]]))
        if x[ix["role"]] == "control":
            perm_lo[a] = float(x[ix["ci_lo"]])
    ix, rows = table(PERMREP)
    pdiff = {}
    for x in rows:
        r = int(x[ix["perm_rep"]])
        if x[ix["kind"]] == "level":
            a = x[ix["arm_id"]]
            lo = float(x[ix["ci_lo"]])
            assert perm_lo[a] == lo, a
            nm = "GL-" + "-".join(p.upper() if k in (0, 2, 3) else p for k, p in enumerate(a.split("-")))
            out[(nm + "-FLAG", "v")] = "$^{\\dagger}$" if lo > 0.5 else ""
            assert (x[ix["level_ok"]] == "True") == (lo <= 0.5), a
        else:
            cid = x[ix["id"]]
            pdiff[(cid, r)] = (float(x[ix["ci_lo"]]), float(x[ix["ci_hi"]]))
            if r > 0:
                for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
                    out[("GL-%s-PERM%d" % (cid.upper(), r), fld)] = "$" + sg(100 * float(x[ix[col]]), 1) + "$"
    ix, rows = table(CONTRASTS)
    for x in rows:
        cid = x[ix["id"]]
        name = "GL-" + cid.upper() + ("-PERM0" if x[ix["labels"]] == "perm0" else "")
        if x[ix["labels"]] == "perm0":
            assert pdiff[(cid, 0)] == (float(x[ix["ci_lo"]]), float(x[ix["ci_hi"]])), cid
        for fld, col in (("v", "estimate"), ("lo", "ci_lo"), ("hi", "ci_hi")):
            out[(name, fld)] = "$" + sg(100 * float(x[ix[col]]), 1) + "$"
        for fld, col in (("np", "n_pairs"), ("ns", "n_cells"), ("nt", "n_tasks")):
            out[(name, fld)] = cnt(x[ix[col]])
    n_unst = 0
    for cid in JUDGED:
        nv = 0
        for r in range(5):
            lev = all(perm_lo[a] <= 0.5 for a in arms_of(cid, "perm%d" % r))
            lo, hi = pdiff[(cid, r)]
            ok = lev and lo <= 0 <= hi
            nv += not ok
            out[("GL-%s-PERM%d-FLAG" % (cid, r), "v")] = "" if ok else "$^{\\dagger}$"
        out[("GL-%s-NVIOL" % cid, "v")] = cnt(nv)
        n_unst += nv >= 2
        out[("GL-%s-PERM0-MAXLO" % cid, "v")] = "%.1f" % (100 * max(perm_lo[a] for a in arms_of(cid, "perm0")))
    out[("GL-N-UNSTABLE", "v")] = cnt(n_unst)
    ix, rows = table(CONTRASTS)
    out[("GL-N-JUDGED", "v")] = cnt(sum(1 for x in rows if x[ix["labels"]] == "true"
                                        and x[ix["role"]] in ("judged", "main")))
    # counts from fits.csv and splits.csv
    ix, rows = table(FITS)
    out[("GL-N-FITS", "v")] = cnt(len(rows))
    for b in ("K1", "K2", "K3", "K4"):
        out[("GL-N-FITS-" + b, "v")] = cnt(sum(1 for x in rows if x[ix["batch"]] == b))
    armfits = {}
    for x in rows:
        k = (x[ix["labels"]], x[ix["group"]], x[ix["fraction"]], x[ix["subset"]])
        armfits.setdefault(k, []).append(x)
    assert len({len(v) for v in armfits.values()}) == 1
    out[("GL-N-FITS-PER-ARM", "v")] = cnt(len(next(iter(armfits.values()))))
    out[("GL-N-ARMS", "v")] = cnt(4 * len(armfits))
    out[("GL-N-SELECTIONS", "v")] = cnt(sum(1 for x in rows for rule in RULES if x[ix["selected_" + rule]] == "1"))
    out[("GL-N-MODELS-PER-ARM", "v")] = cnt(len({(x[ix["fold"]], x[ix["seed"]]) for x in rows}))
    out[("GL-N-GRID", "v")] = cnt(len({x[ix["cfg"]] for x in rows}))
    out[("GL-N-FOLDS", "v")] = cnt(len({x[ix["fold"]] for x in rows}))
    out[("GL-N-SEEDS", "v")] = cnt(len({x[ix["seed"]] for x in rows}))
    out[("GL-N-PERMSETS", "v")] = cnt(len({x[ix["labels"]] for x in rows if x[ix["labels"]] != "true"}))
    out[("GL-N-SUBSETS", "v")] = cnt(len({x[ix["subset"]] for x in rows if x[ix["subset"]] != "0"}))
    out[("GL-N-A10STOPPED", "v")] = cnt(sum(1 for x in rows if x[ix["a10_stopped"]] == "True"))
    out[("GL-TRAIN-H", "v")] = "%.1f" % (sum(float(x[ix["train_time_s"]]) for x in rows) / 3600)
    shares = {"true": [], "perm": []}
    for k, v in armfits.items():
        lab, g, p, u = k
        key = "%s-%s-P%03d-U%d" % (lab.upper(), g, int(p), int(u))
        sh = sum(1 for x in v if x[ix["overfit_sign"]] == "True") / len(v)
        out[("GL-OVF-" + key, "v")] = pct(sh)
        shares["true" if lab == "true" else "perm"].append(sh)
        if lab == "true":
            out[("GL-A10STOP-%s-MED" % key, "v")] = med([int(x[ix["a10_stop_epoch"]]) for x in v])
            for rule in RULES:
                ep = [int(x[ix[EPCOL[rule]]]) for x in v if x[ix["selected_" + rule]] == "1"]
                assert len(ep) == 15, (key, rule)
                out[("GL-SELEP-%s-%s-MED" % (key, rule), "v")] = med(ep)
                out[("GL-SELEP-%s-%s-MIN" % (key, rule), "v")] = "%d" % min(ep)
                out[("GL-SELEP-%s-%s-MAX" % (key, rule), "v")] = "%d" % max(ep)
            same = 0
            for x in v:
                if x[ix["selected_A10"]] == "1":
                    same += x[ix["selected_A100"]] == "1" and x[ix["a10_epoch"]] == x[ix["a100_epoch"]]
            out[("GL-SAMEW-" + key, "v")] = cnt(same)
    for lab in ("true", "perm"):
        out[("GL-OVF-%s-MIN" % lab.upper(), "v")] = pct(min(shares[lab]))
        out[("GL-OVF-%s-MAX" % lab.upper(), "v")] = pct(max(shares[lab]))
    ix, rows = table(SPLITS)
    for p in ("25", "50", "75", "100"):
        sc = {(x[ix["fold"]], x[ix["subset"]]): 0 for x in rows if x[ix["fraction"]] == p}
        ru = dict(sc)
        for x in rows:
            if x[ix["fraction"]] == p:
                sc[(x[ix["fold"]], x[ix["subset"]])] += int(x[ix["n_scenes"]])
                ru[(x[ix["fold"]], x[ix["subset"]])] += int(x[ix["n_episodes"]])
        assert len(set(sc.values())) == 1 and len(set(ru.values())) == 1, p
        out[("GL-N-TRSCENES-P%03d" % int(p), "v")] = cnt(list(sc.values())[0])
        out[("GL-N-TRRUNS-P%03d" % int(p), "v")] = cnt(list(ru.values())[0])
    # json values, read with regular expressions on the raw text
    txt = (REPO / CHECKS).read_text(encoding="utf-8")
    for k, col in (("GL-N-PAIRS", "n_pairs"), ("GL-N-SCENES", "n_scenes"), ("GL-N-TASKS", "n_tasks")):
        out[(k, "v")] = cnt(re.search(r'"pairs":\s*\{[^}]*?"%s":\s*(\d+)' % col, txt).group(1))
    reg = re.search(r'"regression_vs_gf25_v1":\s*\{\s*"n_cells":\s*(\d+),\s*"n_bit_identical":\s*(\d+),\s*'
                    r'"max_abs_diff":\s*([0-9.e-]+),\s*"n_a10_val_epoch_stop_equal":\s*\d+,\s*"n_selected":\s*(\d+),'
                    r'\s*"n_selection_equal":\s*(\d+)', txt)
    out[("GL-REG-NCELLS", "v")], out[("GL-REG-NIDENT", "v")] = cnt(reg.group(1)), cnt(reg.group(2))
    out[("GL-REG-NSEL", "v")], out[("GL-REG-NSELEQ", "v")] = cnt(reg.group(4)), cnt(reg.group(5))
    out[("GL-REG-MAXDIFF", "v")] = "$0$" if float(reg.group(3)) == 0 else "$%s$" % reg.group(3)
    out[("GL-N-EVALSELFTEST", "v")] = cnt(re.search(r'"selftest":\s*\{[^}]*"n_tests":\s*(\d+)', txt).group(1))
    mtxt = (REPO / MANIFEST).read_text(encoding="utf-8")
    for k, col in (("GL-N-EPOCHS", "max_epochs"), ("GL-N-PATIENCE", "patience_sim"), ("GL-U-STEP", "u_step"),
                   ("GL-U-MAX", "u_max")):
        out[(k, "v")] = cnt(re.search(r'"%s":\s*(\d+)' % col, mtxt).group(1))
    out[("GL-N-UCHECKS", "v")] = cnt(int(out[("GL-U-MAX", "v")]) // int(out[("GL-U-STEP", "v")]))
    with open(REPO / UNITTESTS, encoding="utf-8") as f:
        ut = json.load(f)
    assert ut["all_passed"] and all(t.get("passed") for t in ut["tests"].values())
    out[("GL-N-UNITTESTS", "v")] = cnt(len(ut["tests"]))
    with open(REPO / PRECHECK, encoding="utf-8") as f:
        pc = json.load(f)
    assert pc["passed"] and all(c["passed"] for c in pc["checks"].values())
    out[("GL-N-PRECHECK", "v")] = cnt(len(pc["checks"]))
    return out


def readings() -> list:
    """Plan section 5 recomputed from the unrounded values; compared with contrasts.csv. [(id, reading, note)]."""
    lev = {r["arm_id"]: float(r["ci_lo"]) for r in base.read_csv(METRICS) if r["role"] == "control"}
    rows = base.read_csv(CONTRASTS)
    perm0 = {r["id"]: r for r in rows if r["labels"] == "perm0"}
    reps = {(r["id"], int(r["perm_rep"])): r for r in base.read_csv(PERMREP) if r["kind"] == "contrast"}
    ck = jload(CHECKS)
    res = []
    for r in rows:
        if r["labels"] != "true" or r["id"] not in JUDGED:
            assert r["labels"] == "perm0" or r["role"] == "descriptive", r["id"]
            if r["labels"] == "true":
                assert r["reading_en"] in ("descriptive only", "") or "descript" in r["reading_en"], r["id"]
            continue
        cid = r["id"]
        assert sorted(ck["controls"][cid]["arms"]) == sorted(a.replace("perm0", "true")
                                                             for a in arms_of(cid, "perm0")), cid
        level_ok = all(lev[a] <= 0.5 for a in arms_of(cid, "perm0"))
        p = perm0[cid]
        diff_ok = float(p["ci_lo"]) <= 0 <= float(p["ci_hi"])
        if not (level_ok and diff_ok):
            rd = "not judged"
        elif float(r["ci_lo"]) > 0:
            rd = "higher"
        elif float(r["ci_hi"]) < 0:
            rd = "lower"
        else:
            rd = "cannot be distinguished"
        assert str(level_ok) == r["level_ok"] and str(diff_ok) == r["diff_ok"], cid
        assert str(level_ok and diff_ok) == r["control_pass"], cid
        assert rd == r["reading_en"], (cid, rd, r["reading_en"])
        nv = 0
        for k in range(5):
            lk = all(lev[a] <= 0.5 for a in arms_of(cid, "perm%d" % k))
            q = reps[(cid, k)]
            dk = float(q["ci_lo"]) <= 0 <= float(q["ci_hi"])
            nv += not (lk and dk)
        assert nv == int(r["n_reps_violating"]) and (nv >= 2) == (r["control_unstable"] == "True"), cid
        res.append((cid, rd, "control unstable" if nv >= 2 else "no note", nv))
    assert [x[0] for x in res] == JUDGED, res
    return res


USE_RE = re.compile(r"\\V(ci|lo|hi|np|ns|nt|t)?\{(GL-[^}]*)\}")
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
    old = other_ids()
    new_ids = {k[0] for k in got}
    assert all(i.startswith(PREFIX) for i in new_ids)
    coll = sorted(old & new_ids)
    assert not coll, f"ids defined in another docs/report/*_numbers.tex: {coll[:10]}"
    assert not any(i.startswith(PREFIX) for i in old), "a GL- id is defined in another file"
    msg = []
    for u in USERS:
        if not (REPO / u).exists():
            continue
        txt = (REPO / u).read_text(encoding="utf-8")
        used = USE_RE.findall(txt)
        missing = sorted({(i, f) for m, i in used for f in FIELDS[m or None] if (i, f) not in got})
        assert not missing, f"{u} uses undefined GL- fields: {missing[:10]}"
        if used:
            msg.append(f"{u}: {len(used)} GL- calls on {len({i for _, i in used})} ids, all defined")
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; both "
          f"files current and byte-identical; control, reading and violating sets of the eight judged contrasts "
          f"recomputed from the unrounded values (plan section 5) equal contrasts.csv: "
          f"{'; '.join(f'{i} {r} ({n}, {v} of 5)' for i, r, n, v in rds)}; no GL- id in the other "
          f"docs/report/*_numbers.tex files ({len(old)} ids); " + ("; ".join(msg) or "no user file uses GL- yet"))
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = macros(entries())
    txt = render(ms)
    coll = sorted(other_ids() & {m[0] for m in ms})
    assert not coll, f"ids defined in another file: {coll[:10]}"
    for p in OUTS:
        (REPO / p).write_text(txt, encoding="utf-8")
    print(f"wrote {' and '.join(OUTS)}: {len(ms)} macros for {len({m[0] for m in ms})} ids")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
