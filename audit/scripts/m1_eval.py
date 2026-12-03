"""[exp-M1] Full evaluation of the FROZEN levels_v2 (prediction Q44 (f)) on the cross-validation TEST folds of the audit
(results/audit_CV) -- ONE run. Imports scripts/m_eval.py (v1 evaluation, commit ec64ef7) and reuses its roles, reference
scores, AUROC / alarm / decision / bootstrap code and its report writer unchanged; differences:

* the variant is `levels_v2` (results/method/configs/levels_v2.json; src/method/variants/m1_levels.py) and is FITTED ON
  THE UNION OF THE FOLD'S TRAIN AND VALIDATION SPLITS (members, weights, calibration, clock medians); its scores
  for the validation role are its CROSS-FITTED (out-of-fold, K = 3 inside the union) scores of the validation
  episodes; the test split is scored once by the model fitted on the whole union. ActProbe used the same two splits
  (train for fitting, validation for checkpoint selection).
* alarms of levels_v2 at alpha 0.15 (global and per-task thresholds) are calibrated on the cross-fitted scores of the
  union's successes (`cal` role); the references keep m_eval's calibration on the validation split.
* decision rules: unchanged procedure for every row (gate rates and timer from the train split, parameters chosen
  on the validation split with leave-one-out); levels_v2 enters with its cross-fitted validation scores.
* DR-M5 frontier comparison (m_frontier definitions: budgets 1-15 %, parameters chosen on the validation splits,
  evaluated on the test folds, mean vertical difference over realised loss 3-12 %, at 5 % and 10 %; task-level
  bootstrap of the whole procedure): gate + timer + levels_v2 evidence alarm against gate + timer + ActProbe alarm
  and against gate + timer + STAC-Single alarm.
* report results/method/eval_v2/m1_eval_report.md with the v1 value (stack_shrunk; results/method/eval/,
  results/method/frontier_test_posthoc.csv) next to every number; DR-M1 (i)-(iii) and Q44 (f) laid out as numbers.
Guard (refuses unless all hold): --run-token = current HEAD; results/method/configs/levels_v2.json equals the
registry entry; it, src/method/ (all of it), scripts/m1_eval.py, scripts/m_eval.py, scripts/m_frontier.py are
tracked and unchanged against HEAD; results/method/eval_v2/STARTED.json does not exist (one run only).
Usage:  python -B scripts/m1_eval.py --run-token HEAD [--procs 5]
        python -B scripts/m1_eval.py --dry-run-guard
        python -B scripts/m1_eval.py --selftest-dev   (code check on DEVELOPMENT data of protocol v3 only: the v3
            unlocked cache with its lock guard; outer folds 0-3; roles train = unlocked train split, val / test =
            halves of the unlocked validation split; every reference row = STAC-Single (stand-in, labelled);
            'locked' view = fold 3 (stand-in); output scratch/m1/eval_selftest/)
        python -B scripts/m1_eval.py --summarise-only (rebuild the reports from the saved results; no fit, no scoring)
Out:    results/method/eval_v2/{m_eval_report.md (m_eval's writer), cells.csv, means.csv, rules.csv, frontier.csv,
        frontier_points.csv, m1_eval_report.md, run_info.json, results.pkl}
"""
import argparse
import csv
import json
import math
import os
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

import m_eval as ME  # noqa: E402
from method import data as D1  # noqa: E402
from method import metrics as M  # noqa: E402
from method import variants as VR  # noqa: E402
from method.variants import m1_levels as ML  # noqa: E402,F401  (registers levels_v2)
from method.variants.base import Ctx  # noqa: E402

CL, A2 = M.CL, M.A2
VARIANT = "levels_v2"
OUT = RUN / "results/method/eval_v2"
SCORES = RUN / "scratch/m1/eval_scores"
V1 = RUN / "results/method/eval"
GUARDED = ["src/method", "results/method/configs/levels_v2.json", "scripts/m1_eval.py", "scripts/m_eval.py",
           "scripts/m_frontier.py", "scripts/m1_frontier_lib.py"]
D = D1                                  # data module (shim in selftest)


# --------------------------------------------------------------------------------------------------- guard
def guard(token):
    head = ME.git("rev-parse", "--short", "HEAD").stdout.strip()
    if token != head:
        sys.exit(f"REFUSED: a test-fold run needs --run-token {head} (the current HEAD); got {token!r}")
    cfg = RUN / "results/method/configs" / f"{VARIANT}.json"
    if VARIANT not in VR.R:
        sys.exit(f"REFUSED: {VARIANT} is not registered")
    if not cfg.exists() or json.loads(cfg.read_text()) != json.loads(json.dumps(VR.describe(VARIANT), default=str)):
        sys.exit(f"REFUSED: {cfg} missing or different from the registry entry")
    for p in GUARDED:
        if ME.git("ls-files", "--error-unmatch", p).returncode != 0:
            sys.exit(f"REFUSED: {p} is not tracked by git")
        if ME.git("diff", "--quiet", "HEAD", "--", p).returncode != 0:
            sys.exit(f"REFUSED: {p} differs from the committed version")
    st = ME.git("status", "--porcelain", "--", "src/method").stdout.strip()
    if st:
        sys.exit(f"REFUSED: uncommitted files under src/method:\n{st}")
    if (OUT / "STARTED.json").exists():
        sys.exit(f"REFUSED: {OUT / 'STARTED.json'} exists -- the one test run of levels_v2 on this protocol has started already")
    return head


# ------------------------------------------------------------------------------------------- selftest shim
class Shim:
    """Data module over the protocol-v3 development cache (unlocked episodes; lock guard on) for --selftest-dev."""

    def __init__(self):
        from method import data_v3 as DV
        DV.enter_screening_mode()
        self.DV = DV
        self.SETTINGS, self.SHORT, self.PROTOCOLS, self.SEEDS = DV.SETTINGS, DV.SHORT, DV.PROTOCOLS, D1.SEEDS
        self.HALF_SEED = D1.HALF_SEED
        self._halves = D1._halves
        self.read_fold_raw = D1.read_fold

    def cache(self, b):
        c = self.DV.cache(b)
        return dict(episodes=c["episodes"], emb=c["emb"], cohort_T_g=c["cohort_T_g_unlocked"], n_all=c["n_all"])

    def episodes(self, b, ids):
        return self.DV.episodes(b, ids)

    def embedding(self, b, k):
        return self.DV.embedding(b, k)

    def cohort_T_g(self, b):
        return self.DV.cohort_T_g(b)

    def n_features(self, b):
        return self.DV.n_features(b)

    def step_limit(self, b, ids):
        return self.DV.step_limit(b, ids)

    def folds(self, b, prot):
        return [f"{prot}_{k}" for k in self.DV.OUTER]

    def read_fold(self, b, f):
        fx = self.read_fold_raw(b, f)
        lk = self.DV.locked(b)
        return {g: [i for i in fx[g] if i not in lk] for g in ("train", "val")} | {"test": []}

    def provenance_summary(self, provs):
        return dict(flag="SELFTEST: STAC-Single stand-in")


def install_selftest():
    global D
    D = Shim()
    ME.D = D
    ME.LOCKED = {"seen": "seen_3", "unseen": "unseen_3"}          # stand-in view (fold 4 is locked)
    CL.meta = lambda b: dict(cohort_T_g=D.cohort_T_g(b))          # unlocked cohort T_g for the metric windows

    def ref_scores(b, fold, det, seed, R, selftest):
        out = {}
        for g in ("val", "test"):
            out[g] = {e["audit_id"]: (np.cumsum(e["raw2"][:, 1].astype(np.float32)).astype(np.float64),) * 2
                      for e in D.episodes(b, R[g])}
        return out, [dict(valid=True, flag="stand-in")]
    ME.ref_scores = ref_scores


# --------------------------------------------------------------------------------------------- fit / score
def fit_job(args):
    tag, v, b, fold, seed, selftest = args
    p = ME.score_path(tag, v, b, fold, seed)
    if p.exists():
        return (v, b, fold, seed, "exists", 0.0)
    R = ME.roles(b, fold, selftest)
    fit_ids = list(R["train"]) + list(R["val"])
    assert not (set(fit_ids) & set(R["test"]))
    t0 = time.process_time()
    ctx = Ctx(b, fold, dict(fit=fit_ids, dev=R["test"]), D)
    ctx.k = int(fold.split("_")[1]) + 1000 * seed
    m = VR.make(v)
    m.fit(ctx, D.episodes(b, fit_ids))
    eps = [ME.strip(e) for e in D.episodes(b, R["test"])]
    out = {"test": {e["audit_id"]: (np.asarray(s, np.float64), np.asarray(ev, np.float64)) for e, (s, ev) in zip(eps, m.score(ctx, eps))}}
    out["val"] = {i: (np.asarray(m.oof[i][0], np.float64), np.asarray(m.oof[i][1], np.float64)) for i in R["val"]}
    out["cal"] = {i: (np.asarray(m.oof[i][0], np.float64), np.asarray(m.oof[i][1], np.float64)) for i in fit_ids}
    info = dict(weights=m.w.tolist(), a=m.a, g=m.g, c0=m.c0, members=m.member_names, n_fit=len(fit_ids),
                degenerate=m.degenerate)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(dict(scores=out, info=info, cpu=time.process_time() - t0), f, protocol=4)
    tmp.replace(p)
    return (v, b, fold, seed, "fitted", time.process_time() - t0)


_orig_alarms = ME.alarms


def alarms(b, per_fold, R, folds):
    """m_eval.alarms; for a detector with a `cal` role (levels_v2) the thresholds come from the cross-fitted scores
    of the union train + validation (its successes; per-task: the task's >= 5 successes there)."""
    if "cal" not in per_fold[folds[0]]:
        return _orig_alarms(b, per_fold, R, folds)
    from collections import defaultdict
    out = {}
    for mode in ("global", "pertask"):
        pt = defaultdict(lambda: [0, 0])
        tot = [0, 0, 0, 0]
        for f in folds:
            cal_ids = list(R[f]["train"]) + list(R[f]["val"])
            ve, te = ME.rec(b, cal_ids), ME.rec(b, R[f]["test"])
            vv = CL.window_scores([per_fold[f]["cal"][e["audit_id"]][1] for e in ve], CL.cut_for(ve, "q025", b)[0])
            tv = CL.window_scores([per_fold[f]["test"][e["audit_id"]][1] for e in te], CL.cut_for(te, "q025", b)[0])
            vy = np.array([e["label"] for e in ve])
            vt = np.array([e["task_id"] for e in ve])
            tau_g = M.fcp_tau(vv[vy == 0], 0.15)
            for e, x in zip(te, tv):
                tau = tau_g
                if mode == "pertask":
                    s_ = vv[(vy == 0) & (vt == e["task_id"])]
                    if len(s_) >= 5:
                        tau = M.fcp_tau(s_, 0.15)
                a = int(x >= tau)
                if e["label"] == 0:
                    pt[e["task_id"]][0] += 1
                    pt[e["task_id"]][1] += a
                    tot[0] += 1
                    tot[1] += a
                else:
                    tot[2] += 1
                    tot[3] += a
        fars = [a / n for n, a in pt.values() if n >= 5]
        out[f"far_sd_{mode}"] = 100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan")
        out[f"far_max_{mode}"] = 100 * float(np.max(fars)) if fars else float("nan")
        out[f"fpr_{mode}"] = 100 * tot[1] / max(tot[0], 1)
        out[f"tpr_{mode}"] = 100 * tot[3] / max(tot[2], 1)
    return out


ME.alarms = alarms


# ------------------------------------------------------------------------------------------------ frontier
def frontier_job(args):
    """DR-M5 frontier on the test folds (m_frontier.test_job procedure) for gate + timer + {ActProbe, STAC-Single,
    levels_v2 evidence} alarms."""
    import m1_frontier_lib as FL
    tag, b, prot, selftest = args
    return FL.cv_frontier(D, ME, tag, VARIANT, b, prot, selftest)


# --------------------------------------------------------------------------------------------------- report
def read_csv(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def m1_report(out, head, selftest, results, fr):
    C = {(r["setting"], r["protocol"]): r for r in results}
    v1c = {} if selftest else {(r["view"], r["setting"], r["protocol"], r["detector"], r["metric"]): fnum(r["seed_mean"])
                               for r in read_csv(V1 / "cells.csv")}
    v1m = {} if selftest else {(r["view"], r["group"], r["variant"], r["reference"], r["metric"]): r for r in read_csv(V1 / "means.csv")}
    v1r = {} if selftest else {(r["view"], r["setting"], r["protocol"], r["rule"], r["mode"], r["budget"]): r for r in read_csv(V1 / "rules.csv")}
    v1f = {} if selftest else {(r["protocol"], r["setting"], r["rule"], r["reference"]): r
                               for r in read_csv(RUN / "results/method/frontier_test_posthoc.csv")}
    groups = {"seen mean (5)": [(b, "seen") for b in D.SETTINGS], "unseen mean (5)": [(b, "unseen") for b in D.SETTINGS],
              "all ten": [(b, p) for b in D.SETTINGS for p in D.PROTOCOLS], "nine Table-1 cells": ME.NINE}
    groups = {g: [c for c in cs if c in C] for g, cs in groups.items()}
    METR = ME.METR
    L = [f"# levels_v2 on the cross-validation test folds — {'SELFTEST on development data (stand-in references; NOT a test result)' if selftest else 'test folds, one run'} (prediction Q44 (f))", "",
         f"Commit **{head}**. `scripts/m1_eval.py` (protocol in its docstring). Values x100 / %. levels_v2 fitted on train + "
         "validation (cross-fitting inside the union); v1 = stack_shrunk (results/method/eval/, commit ec64ef7; fitted on "
         "train only) shown as `v1 …` next to each number. Intervals: 95 % percentile over 2,000 paired draws, "
         "[episodes] [tasks]. Count of variants scored on these test folds so far: three (v1 run) + levels_v2 = four.", ""]

    def dline(vn, gname, cells, ref, mk, j):
        pt = np.mean([C[c]["views"][vn]["auroc"][VARIANT]["mean"][mk] - C[c]["views"][vn]["auroc"][ref]["mean"][mk] for c in cells])
        cis = {}
        for wn in ("episodes", "tasks"):
            dd = np.mean([C[c]["views"][vn]["draws"][VARIANT][wn][:, j] - C[c]["views"][vn]["draws"][ref][wn][:, j] for c in cells], 0)
            cis[wn] = ME.iv(dd)
        r1 = v1m.get((vn, gname, "stack_shrunk", ref, mk))
        v1s = f"v1 {fnum(r1['diff']):+.1f} [{fnum(r1['task_lo']):+.1f}, {fnum(r1['task_hi']):+.1f}]" if r1 else "v1 n/a"
        return pt, cis, f"{pt:+.1f} [{cis['episodes'][0]:+.1f}, {cis['episodes'][1]:+.1f}] [{cis['tasks'][0]:+.1f}, {cis['tasks'][1]:+.1f}] ({v1s})"

    summary = {}
    for vn in ("all", "locked", "other"):
        L += [f"## View `{vn}`", ""]
        for mk, j, mt in METR:
            L += [f"### {mt}: per cell (seed mean; v1 in parentheses)", "",
                  "| cell | levels_v2 (v1) | ActProbe | STAC-Single | action-only | lookup | Δ ActProbe (v1 Δ) | Δ STAC (v1 Δ) |", "|---|---|---|---|---|---|---|---|"]
            for (b, p), r in C.items():
                A = r["views"][vn]["auroc"]
                x = A[VARIANT]["mean"][mk]
                x1 = v1c.get((vn, b, p, "stack_shrunk", mk), float("nan"))
                ap, st = A["actprobe"]["mean"][mk], A["stac"]["mean"][mk]
                L.append(f"| {D.SHORT[b]} {p} | {x:.1f} ({x1:.1f}) | {ap:.1f} | {st:.1f} | {A['action_only']['mean'][mk]:.1f} | "
                         f"{A['lookup']['mean'][mk]:.1f} | {x - ap:+.1f} ({x1 - ap:+.1f}) | {x - st:+.1f} ({x1 - st:+.1f}) |")
            L.append("")
        for ref in ("actprobe", "stac", "action_only"):
            L += [f"### levels_v2 − {ref}: point [episodes] [tasks] (v1 point [tasks])", "",
                  "| group / cell | " + " | ".join(mt for _, _, mt in METR) + " |", "|---|" + "---|" * len(METR)]
            for gname, cells in list(groups.items()) + [(f"{D.SHORT[b]} {p}", [(b, p)]) for b, p in C]:
                vals = []
                for mk, j, mt in METR:
                    pt, cis, txt = dline(vn, gname, cells, ref, mk, j)
                    vals.append(txt)
                    summary[(vn, gname, ref, mk)] = (pt, cis["tasks"][0], cis["tasks"][1])
                L.append(f"| {gname} | " + " | ".join(vals) + " |")
            L.append("")
        # absolute means
        L += ["### Means of the cells (seed mean; v1 in parentheses)", "", "| group | detector | " + " | ".join(mt for _, _, mt in METR) + " |",
              "|---|---|" + "---|" * len(METR)]
        for gname, cells in groups.items():
            for d in [VARIANT] + list(ME.REFS):
                vals = []
                for mk, _, _ in METR:
                    x = np.mean([C[c]["views"][vn]["auroc"][d]["mean"][mk] for c in cells])
                    if d == VARIANT:
                        x1 = np.mean([v1c.get((vn, c[0], c[1], "stack_shrunk", mk), float("nan")) for c in cells])
                        vals.append(f"{x:.1f} ({x1:.1f})")
                    else:
                        vals.append(f"{x:.1f}")
                    summary[(vn, gname, d, mk, "abs")] = x
                L.append(f"| {gname} | {d} | " + " | ".join(vals) + " |")
        L.append("")
        # alarms
        L += ["### Alarms at alpha 0.15: per-task false-alarm sd / worst task, global | per-task thresholds (levels_v2 calibrated on the cross-fitted union)", "",
              "| cell | levels_v2 | ActProbe | STAC-Single |", "|---|---|---|---|"]
        for (b, p), r in C.items():
            A = r["views"][vn]["alarms"]
            L.append(f"| {D.SHORT[b]} {p} | " + " | ".join(
                f"{A[d]['far_sd_global']:.1f} / {A[d]['far_max_global']:.1f} \\| {A[d]['far_sd_pertask']:.1f} / {A[d]['far_max_pertask']:.1f} (fpr {A[d]['fpr_global']:.1f})"
                for d in (VARIANT, "actprobe", "stac")) + " |")
        L.append("")
        # decision value, old definition
        for mode in ME.MODES:
            for B in ME.BUDGETS:
                L += [f"### Decision value (old definition), {mode} selection, budget {int(B * 100)} %: saved (realised loss); v1 rule = gate+timer+stack_shrunk", "",
                      "| rule | seen mean | unseen mean | v1 seen mean | v1 unseen mean |", "|---|---|---|---|---|"]
                for lab in ("gate+timer", "gate+timer+ActProbe", "gate+timer+STAC", f"gate+timer+{VARIANT}"):
                    k = (lab, mode, B)
                    out_ = []
                    for p in ("seen", "unseen"):
                        xs = [C[(b, p)]["views"][vn]["rules"][k] for b in D.SETTINGS if (b, p) in C]
                        out_.append(f"{np.mean([x['dec'] for x in xs]):.1f} ({np.mean([x['lost'] for x in xs]):.1f})" if xs else "n/a")
                    lab1 = "gate+timer+stack_shrunk" if lab == f"gate+timer+{VARIANT}" else lab
                    for p in ("seen", "unseen"):
                        xs = [v1r.get((vn, b, p, lab1, mode, str(B))) for b in D.SETTINGS]
                        xs = [x for x in xs if x]
                        out_.append(f"{np.mean([fnum(x['dec']) for x in xs]):.1f} ({np.mean([fnum(x['lost']) for x in xs]):.1f})" if len(xs) == 5 else "n/a")
                    L.append(f"| {lab} | " + " | ".join(out_) + " |")
                L.append("")
                for ref in ("gate+timer+ActProbe", "gate+timer+STAC"):
                    for gname in ("seen mean (5)", "unseen mean (5)"):
                        cells = groups.get(gname, [])
                        if not cells:
                            continue
                        ks, kr = (f"gate+timer+{VARIANT}", mode, B), (ref, mode, B)
                        dsv = np.mean([C[c]["views"][vn]["rules"][ks]["dec"] - C[c]["views"][vn]["rules"][kr]["dec"] for c in cells])
                        dlo = np.mean([C[c]["views"][vn]["rules"][ks]["lost"] - C[c]["views"][vn]["rules"][kr]["lost"] for c in cells])
                        ds = np.mean([C[c]["views"][vn]["dec_draws"][ks]["tasks"][0] - C[c]["views"][vn]["dec_draws"][kr]["tasks"][0] for c in cells], 0)
                        lo, hi = ME.iv(ds)
                        r1 = v1m.get((vn, gname, "gate+timer+stack_shrunk", ref, f"dec{int(B * 100)}_{mode}"))
                        v1s = f"v1 {fnum(r1['diff']):+.1f} [{fnum(r1['task_lo']):+.1f}, {fnum(r1['task_hi']):+.1f}], Δlost {fnum(r1['dlost']):+.1f}" if r1 else "v1 n/a"
                        summary[(vn, gname, "old", ref, mode, B)] = (dsv, lo, hi, dlo)
                        L.append(f"- gate+timer+levels_v2 − {ref}, {gname}: Δ saved {dsv:+.1f} [tasks {lo:+.1f}, {hi:+.1f}], Δ lost {dlo:+.1f} "
                                 f"({'matched' if dlo <= 0.5 else 'NOT matched'}) ({v1s})")
                L.append("")
    # frontier
    L += ["## Decision value by the frontier definition (DR-M5), test folds", "",
          "gate + timer + levels_v2 evidence alarm − reference; budgets 1–15 %, parameters chosen on the validation splits "
          "(levels_v2: its cross-fitted validation scores), evaluated on the test folds; primary = mean difference over "
          "realised loss 3–12 %; [task 95 %] = task-level bootstrap of the whole procedure. v1 = gate + timer + stack_shrunk "
          "evidence (post-hoc analysis of the ec64ef7 scores, results/method/frontier_test_posthoc.csv).", "",
          "| protocol | reference | Δ mean 3–12 % | Δ at 5 % | Δ at 10 % | v1 Δ mean 3–12 % | per setting (Δ mean 3–12 %) |", "|---|---|---|---|---|---|---|"]
    import m1_frontier_lib as FL
    FR = {(r["setting"], r["protocol"]): r for r in fr}
    frows = []
    for prot in ("seen", "unseen"):
        cells = [c for c in FR if c[1] == prot]
        if not cells:
            continue
        for ref in ("gate+timer+ActProbe", "gate+timer+STAC"):
            d = FL.diffs(FR, f"gate+timer+{VARIANT}", ref, cells)
            per = []
            for c in cells:
                dc = FL.diffs(FR, f"gate+timer+{VARIANT}", ref, [c])["mean3_12"]
                per.append(f"{D.SHORT[c[0]]} {dc[0]:+.1f} [{dc[1]:+.1f}, {dc[2]:+.1f}]")
                frows.append(dict(protocol=prot, setting=c[0], rule=f"gate+timer+{VARIANT}", reference=ref, d_mean3_12=dc[0], lo=dc[1], hi=dc[2]))
            frows.append(dict(protocol=prot, setting="MEAN", rule=f"gate+timer+{VARIANT}", reference=ref, d_mean3_12=d["mean3_12"][0],
                              lo=d["mean3_12"][1], hi=d["mean3_12"][2], d_at5=d["at5"][0], at5_lo=d["at5"][1], at5_hi=d["at5"][2],
                              d_at10=d["at10"][0], at10_lo=d["at10"][1], at10_hi=d["at10"][2]))
            r1 = v1f.get((prot, "MEAN", "gate+timer+stack evidence", ref))
            v1s = f"{fnum(r1['d_mean3_12']):+.1f} [{fnum(r1['lo']):+.1f}, {fnum(r1['hi']):+.1f}]" if r1 else "n/a"
            f3 = lambda x: f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]"  # noqa: E731
            summary[("frontier", prot, ref)] = d
            L.append(f"| {prot} | {ref} | {f3(d['mean3_12'])} | {f3(d['at5'])} | {f3(d['at10'])} | {v1s} | {'; '.join(per)} |")
    L.append("")
    L += ["Frontier points (budget 1, 5, 10, 15 %: realised loss → saved), seen settings:", "",
          "| rule | " + " | ".join(D.SHORT[b] for b in D.SETTINGS) + " |", "|---|" + "---|" * len(D.SETTINGS)]
    for n in ("gate+timer+ActProbe", "gate+timer+STAC", f"gate+timer+{VARIANT}"):
        cs = []
        for b in D.SETTINGS:
            if (b, "seen") in FR:
                p_ = FR[(b, "seen")]["points"][n]
                cs.append(" ".join(f"{p_['loss'][j]:.1f}→{p_['saved'][j]:.1f}" for j in (0, 4, 9, 14)))
        L.append(f"| {n} | " + " | ".join(cs) + " |")
    L.append("")
    # DR-M1 and Q44 (f)
    S = summary
    g9, gs, gu = "nine Table-1 cells", "seen mean (5)", "unseen mean (5)"
    pc = [C[c]["views"]["all"]["auroc"][VARIANT]["mean"]["paper"] - C[c]["views"]["all"]["auroc"]["actprobe"]["mean"]["paper"] for c in groups[g9]]
    i_ = S[("all", g9, "actprobe", "paper")]
    ii_ = S[("all", g9, "actprobe", "run25")]
    ii10 = S[("all", "all ten", "actprobe", "run25")]
    st9 = S[("all", g9, "stac", "run25")]
    st10 = S[("all", "all ten", "stac", "run25")]
    fr_s = S.get(("frontier", "seen", "gate+timer+ActProbe"))
    old_s = S.get(("all", gs, "old", "gate+timer+ActProbe", "plain", 0.10))
    L += ["## DR-M1 read literally on this protocol (all test folds)", "",
          f"(i) paper metric (composed), mean of the nine Table-1 cells − ActProbe: {i_[0]:+.1f} [tasks {i_[1]:+.1f}, {i_[2]:+.1f}]; "
          f"worst cell {min(pc):+.1f} → {'MET' if (i_[1] > 0 and min(pc) >= -1.0) else 'NOT met'}",
          f"(ii) same-task q .25 − ActProbe: nine cells {ii_[0]:+.1f} [tasks {ii_[1]:+.1f}, {ii_[2]:+.1f}], ten cells {ii10[0]:+.1f} "
          f"[{ii10[1]:+.1f}, {ii10[2]:+.1f}]; − STAC-Single: nine {st9[0]:+.1f}, ten {st10[0]:+.1f} → "
          f"{'MET' if (ii_[1] > 0 and st9[0] >= 0) else 'NOT met'} (nine-cell reading)" + (f"; ten-cell reading {'MET' if (ii10[1] > 0 and st10[0] >= 0) else 'NOT met'}"),
          ("(iii) decision value vs gate + timer + ActProbe, seen mean of the five settings: frontier (DR-M5) "
           f"{fr_s['mean3_12'][0]:+.1f} [tasks {fr_s['mean3_12'][1]:+.1f}, {fr_s['mean3_12'][2]:+.1f}] → {'MET' if fr_s['mean3_12'][1] > 0 else 'NOT met'}"
           if fr_s else "(iii) frontier n/a")
          + (f"; old definition (10 %, plain): Δ saved {old_s[0]:+.1f} [tasks {old_s[1]:+.1f}, {old_s[2]:+.1f}], Δ lost {old_s[3]:+.1f} → "
             f"{'MET' if (old_s[1] > 0 and old_s[3] <= 0.5) else 'NOT met'}" if old_s else ""), ""]
    q_f = S[("all", g9, "actprobe", "paper")]
    q_s = S[("all", gs, "actprobe", "run25")]
    L += ["## Q44 (f) laid out as numbers (the lead writes the verdict)", "",
          f"(f) cross-validated protocol: pooled (paper metric, composed) − ActProbe on the nine cells {q_f[0]:+.1f} [tasks {q_f[1]:+.1f}, {q_f[2]:+.1f}] "
          f"(registered +4 to +7; v1 {fnum(v1m.get(('all', g9, 'stack_shrunk', 'actprobe', 'paper'), {}).get('diff')):+.1f}); "
          f"same-task q .25 − ActProbe, seen mean {q_s[0]:+.1f} [tasks {q_s[1]:+.1f}, {q_s[2]:+.1f}] (registered +5 to +8; "
          f"v1 {fnum(v1m.get(('all', gs, 'stack_shrunk', 'actprobe', 'run25'), {}).get('diff')):+.1f})", ""]
    # wins / losses per cell
    L += ["## Per-cell wins / losses of levels_v2 (all test folds; point estimates; '*' = task interval excludes 0)", "",
          "| cell | paper vs ActProbe | same-task vs ActProbe | same-task vs STAC-Single | paper vs STAC-Single |", "|---|---|---|---|---|"]
    for (b, p) in C:
        cs = []
        for ref, mk in (("actprobe", "paper"), ("actprobe", "run25"), ("stac", "run25"), ("stac", "paper")):
            x = S[("all", f"{D.SHORT[b]} {p}", ref, mk)]
            cs.append(f"{'win' if x[0] > 0 else ('loss' if x[0] < 0 else 'tie')} {x[0]:+.1f}{'*' if (x[1] > 0 or x[2] < 0) else ''}")
        L.append(f"| {D.SHORT[b]} {p} | " + " | ".join(cs) + " |")
    L.append("")
    (out / "m1_eval_report.md").write_text("\n".join(L) + "\n")
    for fn, rows in (("frontier.csv", frows),):
        cols = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        with (out / fn).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    pts = []
    for (b, p), r in FR.items():
        for n, pp in r["points"].items():
            for j, B in enumerate(FL.BUDGETS):
                pts.append(dict(protocol=p, setting=b, rule=n, budget=B, loss=pp["loss"][j], saved=pp["saved"][j]))
    with (out / "frontier_points.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pts[0]))
        w.writeheader()
        w.writerows(pts)
    with open(out / "summary.pkl", "wb") as f:
        pickle.dump(summary, f, protocol=4)


# ----------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=5)
    ap.add_argument("--settings", nargs="+", default=D1.SETTINGS)
    ap.add_argument("--protocols", nargs="+", default=D1.PROTOCOLS)
    ap.add_argument("--selftest-dev", action="store_true")
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--run-token", default=None)
    ap.add_argument("--dry-run-guard", action="store_true")
    a = ap.parse_args()
    a.procs = min(a.procs, 5)
    global OUT
    if a.dry_run_guard:
        try:
            h = guard(ME.git("rev-parse", "--short", "HEAD").stdout.strip())
            print(f"DRY RUN: guard passes (HEAD {h}, variant {VARIANT}); nothing fitted, nothing scored")
        except SystemExit as ex:
            print(f"DRY RUN: guard refuses: {ex}")
        return
    if a.selftest_dev:
        install_selftest()
        head, tag, OUT = "selftest", "selftest", RUN / "scratch/m1/eval_selftest"
    elif a.summarise_only:
        head = json.loads((OUT / "run_info.json").read_text())["head"]
        tag = f"test_{head}"
    else:
        head = guard(a.run_token)
        tag = f"test_{head}"
    ME.SCORES = SCORES
    OUT.mkdir(parents=True, exist_ok=True)
    if a.summarise_only:
        with open(OUT / "results.pkl", "rb") as f:
            results = pickle.load(f)
        with open(OUT / "frontier.pkl", "rb") as f:
            fr = pickle.load(f)
        fl = json.loads((OUT / "fit_log.json").read_text())
        ME.summarise(results, [VARIANT], [], head, OUT, a.selftest_dev, fl)
        m1_report(OUT, head, a.selftest_dev, results, fr)
        print(f"rewrote {OUT}", flush=True)
        return
    t0 = time.time()
    if not a.selftest_dev:
        (OUT / "STARTED.json").write_text(json.dumps(dict(head=head, start=t0, variant=VARIANT,
                                                          config=VR.describe(VARIANT)), indent=1, default=str) + "\n")
    jobs = [(tag, VARIANT, b, f, s, a.selftest_dev) for b in a.settings for p in a.protocols for f in D.folds(b, p) for s in ME.SEEDS]
    jobs.sort(key=lambda j: -len(D.cache(j[2])["episodes"]))
    fit_log = []
    with Pool(a.procs) as pool:
        for r in pool.imap_unordered(fit_job, jobs):
            fit_log.append(r)
            print("fit", r, f"{time.time() - t0:.0f}s", flush=True)
    cells = [(tag, b, p, [VARIANT], [], a.selftest_dev) for b in a.settings for p in a.protocols]
    with Pool(a.procs) as pool:
        results = pool.map(ME.cell, cells)
    with open(OUT / "results.pkl", "wb") as f:
        pickle.dump(results, f, protocol=4)
    (OUT / "fit_log.json").write_text(json.dumps(fit_log, indent=1, default=str) + "\n")
    print(f"cells done {time.time() - t0:.0f}s", flush=True)
    with Pool(a.procs) as pool:
        fr = pool.map(frontier_job, [(tag, b, p, a.selftest_dev) for b in a.settings for p in a.protocols])
    with open(OUT / "frontier.pkl", "wb") as f:
        pickle.dump(fr, f, protocol=4)
    (OUT / "run_info.json").write_text(json.dumps(dict(head=head, items=[VARIANT], start=t0, end=time.time(),
                                                       settings=a.settings, protocols=a.protocols), indent=1) + "\n")
    ME.summarise(results, [VARIANT], [], head, OUT, a.selftest_dev, fit_log)
    m1_report(OUT, head, a.selftest_dev, results, fr)
    print(f"wrote {OUT} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
