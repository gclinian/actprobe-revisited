"""[exp-M0] Metrics layer: thin wrappers around the audited implementations (imported, not re-written).

* AUROCs: scripts/cv_lib.py (cut_for, window_scores, snap, fold_stats) -- experiment C's definitions:
  PAPER = pooled / all / window q = 0.25 of the cohort T_g, episode score = running max up to the cut;
  RUN(q) = same-task (within) / at-risk (L >= ceil(q T_g)) / window q. Pairs are formed inside one unit (a fold, or
  a fold's dev part) and aggregated over units by pair counts. Probe-like float32 scores can be tie-snapped
  (TIE_TOL, C's convention for probes); baselines are not.
* Alarms at alpha: tau = fcp_tau (the repo's split-conformal threshold, third_party/actprobe/lib_shared/metrics.py)
  of the calibration successes' window-max (q = 0.25); alarm = target window-max >= tau; per-task false-alarm rate =
  alarm rate among the task's target successes pooled over units; spread = sd (ddof=1) over tasks with >= 5
  target successes, worst = max (as scripts/rl_alarms.py task_level).
* Decision value: scripts/opv_analysis2.py's Setting / grid / select2 / counts (v2 rules: gate c, per-task timer
  from train+val successes with fallback OFF, detector with a global tau calibrated on the val successes of the
  non-gated tasks; operating point chosen on val with leave-one-out for calibration successes at budget B; test
  counts summed over units before ratios), fed from memory instead of the results tree.
"""
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
for p in [str(RUN / "scripts"), str(RUN / "third_party/actprobe")]:
    if p not in sys.path:
        sys.path.insert(0, p)
import os  # noqa: E402
assert not os.environ.get("AP_CV_ROOT"), "AP_CV_ROOT must not be set for the screening harness"
import cv_lib as CL  # noqa: E402
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as A2  # noqa: E402
from lib_shared.metrics import fcp_tau  # noqa: E402

INF = math.inf
MIN_SUCC_FAR = 5


# --------------------------------------------------------------------------------------------- AUROC panel
def _cut(eps, q, b):
    return CL.cut_for(eps, f"q{int(round(q * 100)):03d}", b)


def auroc_units(units, b, snap=False, qs_run=(0.25, 0.50), q_paper=0.25):
    """units: list of (scores list, eps list). Returns dict with paper, run_q25, run_q50 (fractions) and pair counts."""
    acc = defaultdict(float)
    for sc, eps in units:
        y = np.array([int(e["label"]) for e in eps])
        t = np.array([e["task_id"] for e in eps])
        L = np.array([e["length"] for e in eps])
        cut, raw = _cut(eps, q_paper, b)
        v = CL.window_scores(sc, cut)
        st = CL.fold_stats(v, CL.snap(v) if snap else v, y, t)
        acc["u_paper"] += st["u_pooled"]
        acc["p_paper"] += st["p_pooled"]
        for q in qs_run:
            cut, raw = _cut(eps, q, b)
            v = CL.window_scores(sc, cut)
            m = L >= raw
            st = CL.fold_stats(v[m], (CL.snap(v) if snap else v)[m], y[m], t[m])
            k = f"q{int(round(q * 100)):03d}"
            acc[f"u_run_{k}"] += st["u_within"]
            acc[f"p_run_{k}"] += st["p_within"]
    out = dict(paper=acc["u_paper"] / acc["p_paper"] if acc["p_paper"] else float("nan"),
               n_pairs_paper=int(acc["p_paper"]))
    for q in qs_run:
        k = f"q{int(round(q * 100)):03d}"
        p = acc[f"p_run_{k}"]
        out[f"run_{k}"] = acc[f"u_run_{k}"] / p if p else float("nan")
        out[f"n_pairs_run_{k}"] = int(p)
    return out


# --------------------------------------------------------------------------------------------------- alarms
def alarm_units(pairs, b, alpha=0.15, q=0.25, min_succ=MIN_SUCC_FAR):
    """pairs: list of ((cal_scores, cal_eps), (tgt_scores, tgt_eps)). tau from the calibration successes of each pair,
    alarms on its targets; per-task rates pooled over pairs."""
    per_task = defaultdict(lambda: dict(ns=0, nf=0, fa=0, ta=0))
    num = den = 0.0
    tot = dict(ns=0, nf=0, fa=0, ta=0)
    unit_fpr, unit_tpr, unit_inf = [], [], []
    for (csc, ceps), (tsc, teps) in pairs:
        un = ud = 0.0
        cv = CL.window_scores(csc, _cut(ceps, q, b)[0])
        cy = np.array([int(e["label"]) for e in ceps])
        tau = fcp_tau(cv[cy == 0], alpha)
        tv = CL.window_scores(tsc, _cut(teps, q, b)[0])
        ty = np.array([int(e["label"]) for e in teps])
        tt = np.array([e["task_id"] for e in teps])
        pred = (tv >= tau).astype(int)
        for g in np.unique(tt):
            m = tt == g
            d = per_task[g]
            d["ns"] += int((ty[m] == 0).sum())
            d["nf"] += int((ty[m] == 1).sum())
            d["fa"] += int(pred[m & (ty == 0)].sum())
            d["ta"] += int(pred[m & (ty == 1)].sum())
            nf, ns = int((ty[m] == 1).sum()), int((ty[m] == 0).sum())
            if nf and ns:
                num += nf * ns * (pred[m & (ty == 1)].mean() - pred[m & (ty == 0)].mean())
                den += nf * ns
                un += nf * ns * (pred[m & (ty == 1)].mean() - pred[m & (ty == 0)].mean())
                ud += nf * ns
        unit_fpr.append(100 * pred[ty == 0].sum() / max((ty == 0).sum(), 1))
        unit_tpr.append(100 * pred[ty == 1].sum() / max((ty == 1).sum(), 1))
        unit_inf.append(100 * un / ud if ud else float("nan"))
        tot["ns"] += int((ty == 0).sum())
        tot["nf"] += int((ty == 1).sum())
        tot["fa"] += int(pred[ty == 0].sum())
        tot["ta"] += int(pred[ty == 1].sum())
    fars = [d["fa"] / d["ns"] for d in per_task.values() if d["ns"] >= min_succ]
    return dict(far_sd=100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"),
                far_max=100 * float(np.max(fars)) if fars else float("nan"), n_tasks_far=len(fars),
                fpr=100 * tot["fa"] / max(tot["ns"], 1), tpr=100 * tot["ta"] / max(tot["nf"], 1),
                informedness=100 * num / den if den else float("nan"),
                fpr_unit_mean=float(np.mean(unit_fpr)), tpr_unit_mean=float(np.mean(unit_tpr)),
                informedness_unit_mean=float(np.nanmean(unit_inf)) if np.isfinite(unit_inf).any() else float("nan"))


# -------------------------------------------------------------------------------------------- decision value
def _sp(ids, rec, tix):
    return dict(ids=list(ids), task=np.array([rec[i]["task_id"] for i in ids]),
                ti=np.array([tix[rec[i]["task_id"]] for i in ids]),
                y=np.array([int(rec[i]["label"]) for i in ids]),
                L=np.array([int(rec[i]["length"]) for i in ids], dtype=float))


class PooledTimerSetting(A2.Setting):
    """Unseen protocol: no task history -> one pooled timer from the TRAIN-role (fit) successes only
    (as opv_extra's timer_pooled, without the val part, which holds the unseen task's own episodes here)."""

    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            Ls = sp["train"]["L"][sp["train"]["y"] == 0]
            Q = V1.q_higher(Ls, alpha)
            tg = self.tg(f, split)
            self.cache_t[key] = (V1.timer_abort(tg["L"], np.full(len(tg["L"]), Q)), np.zeros(len(tg["L"]), bool))
        return self.cache_t[key][0]


def build_setting(setting, units, rec, dets, pooled_timer=False, timer_fallback="off"):
    """In-memory opv_analysis2.Setting.
    units: list of dict(name, train, val, test) id lists; rec: {id: record with task_id, label, length};
    dets: {det_name: {unit_name: {"val": [per-step scores per val id], "test": [... per test id]}}}."""
    tasks = sorted({rec[i]["task_id"] for u in units for g in ("train", "val", "test") for i in u[g]})
    tix = {t: i for i, t in enumerate(tasks)}
    S = (PooledTimerSetting if pooled_timer else A2.Setting).__new__(PooledTimerSetting if pooled_timer else A2.Setting)
    S.setting, S.folds = setting, [u["name"] for u in units]
    S.F, S.kinds, S.tasks, S.sanity = {}, {}, tasks, {}
    for u in units:
        sp = {g: _sp(u[g], rec, tix) for g in ("train", "val", "test")}
        rates = np.full(len(tasks), -1.0)
        for t in np.unique(sp["train"]["ti"]):
            rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
        sc = {}
        for name, per_unit in dets.items():
            d = per_unit[u["name"]]
            sc[(name, "det")] = {g: A2.pad([np.maximum.accumulate(np.asarray(s, float)) for s in d[g]])
                                 for g in ("val", "test")}
        S.F[u["name"]] = dict(split=sp, rates=rates, scores=sc)
    for name in dets:
        S.kinds[name] = ("det", ["det"])
    S.timer_fallback = timer_fallback
    S.cache_t, S.cache_g, S.cache_p = {}, {}, {}
    S.cuts = [INF] if pooled_timer else [INF] + sorted({float(v) for f in S.folds for v in S.F[f]["rates"] if v >= 0},
                                                        reverse=True)
    return S


RULE_KINDS = {
    "timer": (None, False, True, False),
    "task_gate": (None, True, False, False),
    "gate+timer": (None, True, True, False),
}


def rule_spec(rule):
    """(det, with_gate, with_timer, with_det) of 'timer', 'task_gate', 'gate+timer', '<d>_global',
    'gate+<d>_global', '<d>_global OR timer', 'gate+<d>_global OR timer'."""
    if rule in RULE_KINDS:
        return RULE_KINDS[rule]
    wg = rule.startswith("gate+")
    base = rule[5:] if wg else rule
    wt = base.endswith(" OR timer")
    base = base[:-9] if wt else base
    assert base.endswith("_global"), rule
    return base[:-7], wg, wt, True


def evaluate_rules(S, rules, budgets=(0.05, 0.10), val_split="val_loo"):
    """For each rule: all grid points (A2.grid), selection on `val_split` at each budget (A2.select2 rule),
    returns {(rule, B): dict(test counts, ratios, params, val ratios)}."""
    out = {}
    for rule in rules:
        det, wg, wt, wd = rule_spec(rule)
        rows = []
        for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
            tot, k = S.evaluate(spec)
            r = dict(setting=S.setting, rule=rule, seed="det", alpha="" if fa is None else fa,
                     c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=k,
                     det_alpha="" if spec["da"] is None else spec["da"],
                     timer_alpha="" if spec["ta"] is None else spec["ta"])
            for split in A2.SPLITS:
                for kk, v in A2.ratios(tot[split]).items():
                    r[f"{split}_{kk}"] = v
                for kk, v in tot[split].items():
                    r[f"{split}_{kk}"] = v
            rows.append(r)
        for B in budgets:
            sel = A2.select2(rows, B, val_split)[(S.setting, rule, "det")]
            out[(rule, B)] = sel
    return out


def sum_selected(sels):
    """Sum the TEST counts of several selected rows (e.g. the two directions of the dev halves); None = 'never'."""
    keys = ["n_succ", "n_succ_lost", "n_fail", "n_fail_caught", "fail_time_total", "fail_time_saved", "time_total",
            "time_saved"]
    tot = {k: 0.0 for k in keys}
    params = []
    for s in sels:
        if s is None:
            params.append("none feasible")
            continue
        for k in keys:
            tot[k] += s[f"test_{k}"]
        params.append(A2.pstr(s))
    return dict(A2.ratios(tot) if tot["n_succ"] else {}, counts=tot, params=params)


# ---------------------------------------------------------------------------------------- STAC task-norm
def stac_tasknorm_scale(train_ids, rec, train_scores_full, tasks_of_targets):
    """opv_analysis2.load's task-norm rule: per task, the median whole-episode max of the TRAIN successes'
    scores (>= 5 successes and median > 0), else the pooled median; returns {task: divisor}."""
    mx = np.array([float(np.max(train_scores_full[i])) for i in train_ids])
    y = np.array([int(rec[i]["label"]) for i in train_ids])
    t = np.array([rec[i]["task_id"] for i in train_ids])
    ok = y == 0
    pooled = float(np.median(mx[ok]))
    out = {}
    for g in set(tasks_of_targets) | set(t.tolist()):
        m = ok & (t == g)
        out[g] = float(np.median(mx[m])) if (m.sum() >= V1.MIN_N and np.median(mx[m]) > 0) else pooled
        if out[g] <= 0:
            out[g] = 1.0
    return out
