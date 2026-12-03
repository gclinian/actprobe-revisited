"""[exp-Q60] What sets the early window of the paper metric, and what a clock scores under it (predictions.tsv Q60,
registered at commit f8bbccb). Stored scores only (results/audit_CV: runs, baselines, folds); no training; CPU.

Windows (raw window r per fold and task, in calls; cut c_i = min(L_i, r), episode score = max of the first c_i
per-call scores, exactly as scripts/cv_lib.cut_for / window_scores):
  W_test   r = max(1, ceil(0.25 * longest TEST-fold episode of the task))  (released code; = cv_lib 'official_q25')
  W_cohort r = max(1, ceil(0.25 * T_g)), T_g = longest episode of the task in the whole cohort (Table A; cv_lib 'q025')
  W_train  r = max(1, ceil(0.25 * longest episode of the task in the fold's TRAIN split)); a task without training
           episodes in the fold (all unseen-fold test tasks) uses the longest episode of the fold's train split
  W_fix    r = max(1, ceil(0.25 * longest episode of the fold's train split)), the same for every task
Scores: step index s_t = t (t = 1..L; running max inside the window = c_i); window length alone (score = r of the
episode's task, constant over the episode; pooled AUROC with ties counted 1/2, cv_lib.u_pairs = rank-sum with average
ranks); ActProbe full (seed ensemble = per-call mean of seeds 0-2, cv_lib.load_scores 'ens'; and seed mean of the
per-seed AUROCs, sd ddof 1); task-prior lookup (results/audit_CV/baselines task_prior). Pooled AUROC: pairs inside one
test fold, folds aggregated by pair counts (cv_metrics.py). Same-task at-risk AUROC of the step index: within-task
pairs of episodes with L >= r.

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q60_window_clock.py
Out: results/audit/q60_window_clock.md / .json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import csv  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import cv_lib as L  # noqa: E402

OUT = RUN / "results/audit"
WINS = ["W_test", "W_cohort", "W_train", "W_fix"]
SHORT = {"pi0_libero": "pi0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "pi0.5-S",
         "pi05_robocasa_multistage": "pi0.5-L"}
Q = 0.25
TABLE_A_FULL = {  # paper/A/draft.md line 305 (ActProbe (full), mean ± sd over seeds), for the reproduction check
    ("pi0_libero", "seen"): (83.3, 0.6), ("pi0_libero", "unseen"): (72.2, 1.5), ("openvla_libero", "seen"): (75.1, 1.9),
    ("openvla_libero", "unseen"): (62.8, 3.7), ("groot_robocasa", "seen"): (83.4, 0.2), ("groot_robocasa", "unseen"): (64.5, 2.5),
    ("pi05_robocasa", "seen"): (76.6, 0.3), ("pi05_robocasa", "unseen"): (66.0, 1.7),
    ("pi05_robocasa_multistage", "seen"): (76.8, 0.1), ("pi05_robocasa_multistage", "unseen"): (69.8, 2.2)}


def r_of(L_, ):
    return max(1, int(math.ceil(Q * L_)))


def windows(b, fold, eps):
    """{window: {task: raw window r}} for the tasks of the fold's test episodes; plus fallbacks used."""
    fx = json.loads((L.CV / "folds" / b / f"{fold}.json").read_text())
    meta = L.meta(b)
    em = meta["episodes"]
    tr = fx["train"]
    tr_len = {}
    for i in tr:
        t = em[i]["task"]
        tr_len[t] = max(tr_len.get(t, 0), int(em[i]["length"]))
    bench_tr = max(int(em[i]["length"]) for i in tr)
    te_len = {}
    for e in eps:
        te_len[e["task_id"]] = max(te_len.get(e["task_id"], 0), e["length"])
    out = {w: {} for w in WINS}
    fb = []
    for t in te_len:
        out["W_test"][t] = r_of(te_len[t])
        out["W_cohort"][t] = r_of(meta["cohort_T_g"][t])
        if t in tr_len:
            out["W_train"][t] = r_of(tr_len[t])
        else:
            out["W_train"][t] = r_of(bench_tr)
            fb.append(t)
        out["W_fix"][t] = r_of(bench_tr)
    return out, fb, bench_tr


def acc_pooled(acc, v, y):
    u, p = L.u_pairs(v, y)
    acc[0] += u
    acc[1] += p


def main():
    res = dict(cells={}, window_stats={}, checks={})
    git = subprocess.run(["git", "-C", str(RUN / "third_party/actprobe"), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(RUN / "third_party/actprobe"), "status", "--short"], capture_output=True, text=True).stdout.strip()
    res["released_repo"] = dict(commit=git, clean=(dirty == ""))
    ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
          for r in csv.DictReader(open(RUN / "results/audit_CV/metrics_summary.csv"))}
    maxdiff_ms = 0.0
    n_ms = 0
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            fl = L.folds(b, prot)
            A = {}          # (score, window) -> [U, P]
            W = {"step_at_risk_within": {w: [0.0, 0] for w in WINS}}
            units = {w: [] for w in WINS}     # (fold, task): (r, n_fail, n_test)
            fallbacks = {}
            per_seed = {w: {s: [0.0, 0] for s in L.SEEDS} for w in WINS}
            for f in fl:
                sc_e, eps = L.load_scores(b, f, "full", "ens")
                y = np.array([e["label"] for e in eps])
                Ls = np.array([e["length"] for e in eps])
                tk = np.array([e["task_id"] for e in eps])
                wd, fb, _ = windows(b, f, eps)
                fallbacks[f] = len(fb)
                # same cut as cv_lib for W_test / W_cohort (checked below against cut_for)
                c_test_lib, _ = L.cut_for(eps, "official_q25", b)
                c_coh_lib, _ = L.cut_for(eps, "q025", b)
                seeds = {s: L.load_scores(b, f, "full", s)[0] for s in L.SEEDS}
                tp = L.load_scores(b, f, "task_prior", None)[0] if L.available(b, f, "task_prior", None) else None
                for w in WINS:
                    r = np.array([wd[w][t] for t in tk])
                    c = np.minimum(Ls, r)
                    if w == "W_test":
                        assert np.array_equal(c, c_test_lib)
                    if w == "W_cohort":
                        assert np.array_equal(c, c_coh_lib)
                    acc_pooled(A.setdefault(("step", w), [0.0, 0]), c.astype(float), y)
                    acc_pooled(A.setdefault(("window_alone", w), [0.0, 0]), r.astype(float), y)
                    acc_pooled(A.setdefault(("actprobe_ens", w), [0.0, 0]), L.window_scores(sc_e, c), y)
                    for s in L.SEEDS:
                        acc_pooled(per_seed[w][s], L.window_scores(seeds[s], c), y)
                    if tp is not None:
                        acc_pooled(A.setdefault(("task_prior", w), [0.0, 0]), L.window_scores(tp, c), y)
                    # same-task at-risk AUROC of the step index (L >= r)
                    m = Ls >= r
                    for t in np.unique(tk[m]):
                        mm = m & (tk == t)
                        u, p = L.u_pairs(c[mm].astype(float), y[mm])
                        W["step_at_risk_within"][w][0] += u
                        W["step_at_risk_within"][w][1] += p
                    for t in np.unique(tk):
                        mt = tk == t
                        units[w].append((f, str(t), int(wd[w][t]), int(y[mt].sum()), int(mt.sum())))
            cell = {}
            for (sname, w), (u, p) in A.items():
                cell.setdefault(sname, {})[w] = 100 * u / p
            ps = {w: [100 * per_seed[w][s][0] / per_seed[w][s][1] for s in L.SEEDS] for w in WINS}
            cell["actprobe_seed_mean"] = {w: float(np.mean(ps[w])) for w in WINS}
            cell["actprobe_seed_sd"] = {w: float(np.std(ps[w], ddof=1)) for w in WINS}
            cell["actprobe_seeds"] = ps
            cell["step_at_risk_within"] = {w: (100 * u / p if p else float("nan")) for w, (u, p) in W["step_at_risk_within"].items()}
            cell["n_pairs_at_risk_within"] = {w: int(p) for w, (u, p) in W["step_at_risk_within"].items()}
            cell["w_train_fallback_tasks_per_fold"] = fallbacks
            # window statistics: (fold, task) units
            st = {}
            for w in WINS:
                rr = np.array([x[2] for x in units[w]], float)
                nf = np.array([x[3] for x in units[w]])
                fr = nf / np.array([x[4] for x in units[w]])
                rho = spearmanr(rr, fr).correlation if len(set(rr)) > 1 else float("nan")
                st[w] = dict(mean_window_all=float(rr.mean()), min=int(rr.min()), max=int(rr.max()),
                             mean_window_with_failure=float(rr[nf > 0].mean()) if (nf > 0).any() else float("nan"),
                             mean_window_without_failure=float(rr[nf == 0].mean()) if (nf == 0).any() else float("nan"),
                             n_units=len(rr), n_units_without_failure=int((nf == 0).sum()), spearman_window_failrate=float(rho),
                             per_unit=[dict(fold=x[0], task=x[1], window=x[2], n_fail=x[3], n_test=x[4]) for x in units[w]])
            res["window_stats"][f"{b}|{prot}"] = st
            res["cells"][f"{b}|{prot}"] = cell
            # checks against the audit's own summary (official_q25 = W_test, q025 = W_cohort)
            for w, wn in (("W_test", "official_q25"), ("W_cohort", "q025")):
                for det, key in (("full", "actprobe_seed_mean"), ("full_ens", "actprobe_ens"), ("step_index", "step"),
                                 ("task_prior", "task_prior")):
                    d = "full" if det.startswith("full") else det
                    rr_ = ms.get((b, prot, d, wn, "all", "pooled"))
                    if rr_ is None or key not in cell:
                        continue
                    ref = float(rr_["ens"] if det == "full_ens" else rr_["mean"]) * 100
                    maxdiff_ms = max(maxdiff_ms, abs(ref - cell[key][w]))
                    n_ms += 1
                rr_ = ms.get((b, prot, "step_index", wn, "atrisk", "within"))
                if rr_ is not None and rr_["mean"] not in ("", "nan"):
                    maxdiff_ms = max(maxdiff_ms, abs(float(rr_["mean"]) * 100 - cell["step_at_risk_within"][w]))
                    n_ms += 1
            ta = TABLE_A_FULL[(b, prot)]
            res["checks"][f"{b}|{prot}|tableA"] = dict(mine=(round(cell["actprobe_seed_mean"]["W_cohort"], 1),
                                                             round(cell["actprobe_seed_sd"]["W_cohort"], 1)), tableA=ta,
                                                       equal=(round(cell["actprobe_seed_mean"]["W_cohort"], 1) == ta[0]
                                                              and round(cell["actprobe_seed_sd"]["W_cohort"], 1) == ta[1]))
            print(b, prot, {k: {w: round(v, 1) for w, v in cell[k].items()} for k in ("step", "window_alone", "actprobe_ens")}, flush=True)
    res["checks"]["max_abs_diff_vs_metrics_summary"] = maxdiff_ms
    res["checks"]["n_values_vs_metrics_summary"] = n_ms
    res["checks"]["tableA_all_equal"] = all(v["equal"] for k, v in res["checks"].items() if k.endswith("tableA"))
    # five-setting means
    means = {}
    for prot in L.PROTOCOLS:
        cs = [res["cells"][f"{b}|{prot}"] for b in L.BENCHMARKS]
        means[prot] = {k: {w: float(np.mean([c[k][w] for c in cs])) for w in WINS}
                       for k in ("step", "window_alone", "actprobe_ens", "actprobe_seed_mean", "step_at_risk_within")}
        if all("task_prior" in c for c in cs):
            means[prot]["task_prior"] = {w: float(np.mean([c["task_prior"][w] for c in cs])) for w in WINS}
    res["means"] = means
    s = means["seen"]
    stepc = {b: res["cells"][f"{b}|seen"]["step"]["W_test"] for b in L.BENCHMARKS}
    res["q60"] = [
        dict(part="a", value=s["step"]["W_test"], n_settings_ge65=int(sum(v >= 65 for v in stepc.values())), per_setting=stepc,
             registered="seen mean >= 60 and >= 65 in two or more settings",
             inside=bool(s["step"]["W_test"] >= 60 and sum(v >= 65 for v in stepc.values()) >= 2)),
        dict(part="b", value=s["step"]["W_test"] - s["step"]["W_train"], w_test=s["step"]["W_test"], w_train=s["step"]["W_train"],
             registered="W_train seen mean at least 5 points lower than W_test", inside=bool(s["step"]["W_test"] - s["step"]["W_train"] >= 5)),
        dict(part="c", value=s["window_alone"]["W_test"], registered="seen mean >= 58", inside=bool(s["window_alone"]["W_test"] >= 58)),
        dict(part="d", value=s["actprobe_ens"]["W_test"] - s["actprobe_ens"]["W_train"], w_test=s["actprobe_ens"]["W_test"],
             w_train=s["actprobe_ens"]["W_train"], registered="|W_test - W_train| < 3 (seed ensemble)",
             inside=bool(abs(s["actprobe_ens"]["W_test"] - s["actprobe_ens"]["W_train"]) < 3),
             seed_mean_diff=s["actprobe_seed_mean"]["W_test"] - s["actprobe_seed_mean"]["W_train"]),
        dict(part="e", value=s["step"]["W_cohort"], registered="seen mean >= 55", inside=bool(s["step"]["W_cohort"] >= 55))]
    stamp = subprocess.run(["date", "+%F %T %Z"], capture_output=True, text=True).stdout.strip()
    res["written"] = stamp
    (OUT / "q60_window_clock.json").write_text(json.dumps(res, indent=1, default=float))
    write_md(res, stamp)
    print(json.dumps(res["checks"], default=float)[:1500])
    print(json.dumps(res["q60"], default=float))


CODE = """\
Released repository copy: third_party/actprobe, commit {commit} (working tree clean: {clean}).

- `benchmarks/<B>/code/lib/metrics.py` (all five shims, e.g. pi0_libero lines 15-17, groot_robocasa lines 15-17,
  pi05_robocasa lines 18-19): `return _q_auc(test_results, mode="taskmax", ...)` - every benchmark uses mode
  "taskmax"; the `task_min_steps` argument is passed through but not used in that mode.
- `lib_shared/metrics.py` lines 106-115 (inside `q_auc`): "For taskmax mode: compute task_max from test_results (max ep
  length per task ≈ timeout)": `_tmax[tid] = max length over the episodes passed in`, i.e. over the evaluation (test)
  set given to q_auc, per task.
- `lib_shared/metrics.py` lines 61-65: `cutoff = max(1, int(math.ceil(q * task_max)))`; `return min(cutoff, T_ep)` -
  rounding up, and clipped to the episode's own length.
- `lib_shared/metrics.py` lines 40-43 (`quantile_max`): `cutoff = max(1, min(cutoff, length))`; `scores[:cutoff].max()`
  - episode score = maximum of the first cutoff per-call scores.
- `benchmarks/<B>/code/eval/eval_main_table.py`: `qauc = M.q_auc(test_r, ...)` at line 177 (pi0_libero, groot_robocasa,
  pi05_robocasa), 178 (pi05_robocasa_multistage), 208 (openvla_libero), with `test_r` = scores of `sp["test"]` (e.g.
  pi0_libero line 57, openvla_libero line 60); pi0_libero line 174: "task_min from TEST split (paper protocol; train
  would miss unseen tasks)".
- `scripts/_table1_core.py` lines 66-80 (`score`, used by the one-command Table 1 reproduction): "caps are computed
  within this evaluation set": `maxima[task] = max(length)` over the predictions of the test partition;
  `cut = min(p["length"], math.ceil(.25 * maxima[p["task_id"]]))`; `values = scores[:cut].max()`;
  `scripts/reproduce_table1.py` line 128 asserts it equals `metrics.q_auc(predictions, mode="taskmax", q=.25)`.
- Note: the module docstring of `lib_shared/metrics.py` (lines 3-5) still says only "perep" and "taskmin" are
  supported; the code and every benchmark shim use "taskmax". An environment variable ACTPROBE_Q_AUC_MODE
  (lines 24-26, 94-95) would override the mode; nothing in the repository sets it.

Rule: window r = ceil(0.25 x the longest episode of the task among the episodes of the TEST set being evaluated),
at least 1; each episode is scored on its first min(L_i, r) calls (an episode shorter than r is scored on its whole
length). This is "25 % of the longest test-fold episode of the task", with rounding up and clipping to the episode's
own length; the draft's phrase "the same number of calls for every episode of a task" (paper/A/draft.md §3, fact (i))
holds only for episodes at least r calls long. On the cross-validated folds the test set is the fold's test part, so
the window is set per (fold, task) by the test episodes' lengths - and a failure that runs to the step limit makes the
task's longest test episode the step limit. The audit implements this as window `official_q25` in
scripts/cv_lib.cut_for (lines 82-97); Table A uses `q025` with the cohort T_g instead."""


def write_md(res, stamp):
    B = L.BENCHMARKS
    M = ["# Q60: what sets the early window of the paper metric, and what a clock scores under it", "",
         f"[exp-Q60], written {stamp}. Script scripts/q60_window_clock.py (one run); every number in "
         "results/audit/q60_window_clock.json. Stored scores of results/audit_CV (runs, baselines, folds); no training; CPU.", "",
         "## 1. The window rule in the released code", "", CODE.format(**res["released_repo"]), "",
         "## Definitions used here (fixed before any number)", "",
         "- W_test: r = max(1, ceil(0.25 x longest test-fold episode of the task)) (released rule; asserted equal to cv_lib "
         "'official_q25' cut per episode). W_cohort: r = max(1, ceil(0.25 x T_g)), T_g = longest episode of the task in the "
         "cohort (folds_meta.json; asserted equal to cv_lib 'q025', Table A). W_train: r from the longest episode of the "
         "task in the fold's TRAIN split (validation split not included); tasks without training episodes in the fold "
         "(the test tasks of unseen folds) use the longest episode of the fold's train split. W_fix: r from the longest "
         "episode of the fold's train split, for every task. Cut c_i = min(L_i, r) in every window.",
         "- Step index: s_t = t (1-based); its running maximum inside the window = c_i. Window length alone: score = r of the "
         "episode's task (constant; ties counted 1/2 by the audit's rank-sum U with average ranks, cv_lib.u_pairs). "
         "ActProbe full: seed ensemble (per-call mean of seeds 0-2) and seed mean ± sd (ddof 1) of per-seed AUROCs. Task "
         "prior: results/audit_CV/baselines task_prior (seen folds; Table A shows no unseen row).",
         "- Pooled AUROC: all failure-success pairs inside one test fold, folds aggregated by pair counts (cv_metrics.py); "
         "same-task at-risk AUROC: within-task pairs of episodes with L_i >= r. Window statistics are over (fold, task) "
         "units of the test folds: mean window of units with at least one test failure against units with none, and the "
         "Spearman correlation between a unit's window and its test failure rate.", ""]
    ch = res["checks"]
    M += ["## Reproduction", "",
          f"- Table A, ActProbe (full) row (W_cohort, seed mean ± sd, rounded to 0.1): equal in all ten cells: "
          f"{ch['tableA_all_equal']} (" + "; ".join(f"{SHORT[k.split('|')[0]]} {k.split('|')[1]} {v['mine'][0]:.1f} ± {v['mine'][1]:.1f}"
                                                   for k, v in ch.items() if k.endswith("tableA")) + ").",
          f"- Against results/audit_CV/metrics_summary.csv (ActProbe seed mean and ensemble, step_index and task_prior, "
          f"pooled under official_q25 = W_test and q025 = W_cohort, and step_index at-risk within): {ch['n_values_vs_metrics_summary']} "
          f"values, max |difference| {ch['max_abs_diff_vs_metrics_summary']:.1e}.",
          "- Note: the audit's baseline `step_index` (results/audit_CV/baselines, cv_baselines.py line 129, s_t = t - 1) and "
          "its rows under q025 and official_q25 already existed in metrics_summary.csv before Q60 was registered; the "
          "W_train / W_fix numbers and the window-length-alone score are new here.", ""]
    # tables
    rows = [("step", "step index"), ("window_alone", "window length alone"), ("actprobe_ens", "ActProbe full (ens)"),
            ("actprobe_seed_mean", "ActProbe full (seed mean)"), ("task_prior", "task prior (lookup)")]
    for prot in L.PROTOCOLS:
        M += [f"## 2. Pooled AUROC x 100, {prot} folds", "", "| score | window | mean of 5 | " + " | ".join(SHORT[b] for b in B) + " |",
              "|---|---|---|" + "---|" * len(B)]
        for k, lab in rows:
            if k not in res["means"][prot]:
                continue
            for w in WINS:
                M.append(f"| {lab} | {w} | {res['means'][prot][k][w]:.1f} | " + " | ".join(
                    f"{res['cells'][f'{b}|{prot}'][k][w]:.1f}" for b in B) + " |")
        M += ["", "Same-task (at-risk) AUROC of the step index (information): " + "; ".join(
            f"{w} {res['means'][prot]['step_at_risk_within'][w]:.1f} (" + ", ".join(
                f"{SHORT[b]} {res['cells'][f'{b}|{prot}']['step_at_risk_within'][w]:.1f}" for b in B) + ")" for w in WINS) + ".", ""]
        M += [f"Windows (calls) per (fold, task) unit, {prot}: mean (min-max); mean for units with >= 1 test failure / with "
              "none (n units without failure); Spearman(window, test failure rate):", "",
              "| setting | " + " | ".join(WINS) + " |", "|---|" + "---|" * len(WINS)]
        for b in B:
            st = res["window_stats"][f"{b}|{prot}"]
            M.append(f"| {SHORT[b]} | " + " | ".join(
                f"{st[w]['mean_window_all']:.1f} ({st[w]['min']}-{st[w]['max']}); {st[w]['mean_window_with_failure']:.1f} / "
                f"{st[w]['mean_window_without_failure']:.1f} (n {st[w]['n_units_without_failure']}/{st[w]['n_units']}); "
                f"rho {st[w]['spearman_window_failrate']:+.2f}" for w in WINS) + " |")
        M.append("")
    M += ["## Q60 as numbers (seen folds, five-setting means; inside / outside mechanically)", "",
          "| part | value | registered | inside / outside |", "|---|---|---|---|"]
    for q in res["q60"]:
        extra = ""
        if q["part"] == "a":
            extra = f" ({q['n_settings_ge65']} settings >= 65: " + ", ".join(f"{SHORT[b]} {v:.1f}" for b, v in q["per_setting"].items()) + ")"
        if q["part"] in ("b", "d"):
            extra = f" (W_test {q['w_test']:.1f}, W_train {q['w_train']:.1f})"
        if q["part"] == "d":
            extra += f"; seed mean difference {q['seed_mean_diff']:+.1f}"
        M.append(f"| ({q['part']}) | {q['value']:+.1f}{extra} | {q['registered']} | {'inside' if q['inside'] else 'outside'} |")
    # paragraph
    ch_ = []
    for b in B:
        for prot in L.PROTOCOLS:
            c = res["cells"][f"{b}|{prot}"]["actprobe_seed_mean"]
            ch_.append(f"{SHORT[b]} {prot} {c['W_cohort']:.1f} -> {c['W_train']:.1f} ({c['W_train'] - c['W_cohort']:+.1f})")
    nofail = []
    for b in B:
        for prot in L.PROTOCOLS:
            st = res["window_stats"][f"{b}|{prot}"]["W_test"]
            nofail.append(f"{SHORT[b]} {prot} {st['n_units_without_failure']}/{st['n_units']}")
    M += ["", "## 5. Table A under W_train (ActProbe full, seed mean as published style)", "",
          "Change of each Table A cell from W_cohort to W_train: " + "; ".join(ch_) + ". (fold, task) units of the test folds "
          "without any test failure (where W_test, W_cohort and W_train can differ most): " + "; ".join(nofail) + ".", ""]
    (OUT / "q60_window_clock.md").write_text("\n".join(M) + "\n")


if __name__ == "__main__":
    main()
