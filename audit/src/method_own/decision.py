"""[exp-E3] Decision value of the rule 'task gate + per-task timer + alarm' (and 'gate + timer') at a budget of lost
successes. COPIED from src/method/panel_v2.py ([exp-M0], audited by the lead in method batch 2) with the data layer
replaced: opv_analysis2's Setting / grid / select2 / ratios (imported, not edited) on in-memory scores.

Roles (per part of the inner cross-fitting, i.e. one fitted model): the part's two halves A, B; A plays train (task
gate rates, per-task timer from its successes, >= 5 else off) AND val (thresholds and rule parameters chosen on A
with leave-one-out for its own calibration successes, budget B on A's lost successes), B is evaluated; then B -> A;
test counts summed over parts and directions. Unseen protocol: no gate, one pooled timer from the train-role
successes. Detector threshold: one global conformal tau (opv v2 '<det>_global').
Returned per budget: dec = failing-attempt time saved (% of the failing time), lost = successes stopped (%), the
chosen parameters, and per-task [saved, failing total, lost, successes] for the paired task bootstrap.
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
for _p in [str(RUN / "scripts"), str(RUN / "third_party/actprobe")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as A2  # noqa: E402

INF = math.inf
BUDGETS = (0.05, 0.10)


def _sp(ids, rec, tix):
    return dict(ids=list(ids), task=np.array([rec[i]["task_id"] for i in ids]),
                ti=np.array([tix[rec[i]["task_id"]] for i in ids]),
                y=np.array([int(rec[i]["label"]) for i in ids]),
                L=np.array([int(rec[i]["length"]) for i in ids], dtype=float))


RULE_KINDS = {"timer": (None, False, True, False), "task_gate": (None, True, False, False),
              "gate+timer": (None, True, True, False)}


def rule_spec(rule):
    if rule in RULE_KINDS:
        return RULE_KINDS[rule]
    wg = rule.startswith("gate+")
    base = rule[5:] if wg else rule
    wt = base.endswith(" OR timer")
    base = base[:-9] if wt else base
    assert base.endswith("_global"), rule
    return base[:-7], wg, wt, True


class TrainTimerSetting(A2.Setting):
    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            ok = sp["train"]["y"] == 0
            ids = [i for i, o in zip(sp["train"]["ids"], ok) if o]
            Ls, ts = sp["train"]["L"][ok], sp["train"]["task"][ok]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            Q, fb = V1.calib_taus(Ls, ts, tg["task"], selfi, alpha, True, V1.q_higher)
            Q = np.where(fb, INF, Q)
            self.cache_t[key] = (V1.timer_abort(tg["L"], Q), fb)
        return self.cache_t[key][0]


class TrainPooledTimerSetting(A2.Setting):
    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            ok = sp["train"]["y"] == 0
            ids = [i for i, o in zip(sp["train"]["ids"], ok) if o]
            Ls = sp["train"]["L"][ok]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            Q = np.array([V1.q_higher(np.delete(Ls, s) if s >= 0 else Ls, alpha) for s in selfi])
            self.cache_t[key] = (V1.timer_abort(tg["L"], Q), np.zeros(len(Q), bool))
        return self.cache_t[key][0]


def _setting(name, prot, units, rec, dets):
    cls = TrainPooledTimerSetting if prot == "unseen" else TrainTimerSetting
    tasks = sorted({rec[i]["task_id"] for u in units for g in ("train", "val", "test") for i in u[g]})
    tix = {t: i for i, t in enumerate(tasks)}
    S = cls.__new__(cls)
    S.setting, S.folds = name, [u["name"] for u in units]
    S.F, S.kinds, S.tasks, S.sanity = {}, {}, tasks, {}
    for u in units:
        sp = {g: _sp(u[g], rec, tix) for g in ("train", "val", "test")}
        rates = np.full(len(tasks), -1.0)
        for t in np.unique(sp["train"]["ti"]):
            rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
        sc = {}
        for dn, per_unit in dets.items():
            d = per_unit[u["name"]]
            sc[(dn, "det")] = {g: A2.pad([np.maximum.accumulate(np.asarray(s, float)) for s in d[g]])
                               for g in ("val", "test")}
        S.F[u["name"]] = dict(split=sp, rates=rates, scores=sc)
    for dn in dets:
        S.kinds[dn] = ("det", ["det"])
    S.timer_fallback = "off"
    S.cache_t, S.cache_g, S.cache_p = {}, {}, {}
    S.cuts = [INF] if prot == "unseen" else [INF] + sorted({float(v) for f in S.folds for v in S.F[f]["rates"] if v >= 0},
                                                           reverse=True)
    return S


def _select(S, rule, budgets):
    det, wg, wt, wd = rule_spec(rule)
    rows, specs = [], []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        tot, kk = S.evaluate(spec)
        r = dict(setting=S.setting, rule=rule, seed="det", alpha="" if fa is None else fa,
                 c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=kk,
                 det_alpha="" if spec["da"] is None else spec["da"], timer_alpha="" if spec["ta"] is None else spec["ta"],
                 _i=len(rows))
        for split in A2.SPLITS:
            for key, v in A2.ratios(tot[split]).items():
                r[f"{split}_{key}"] = v
        rows.append(r)
        specs.append(spec)
    out = {}
    for B in budgets:
        sel = A2.select2(rows, B, "val_loo")[(S.setting, rule, "det")]
        out[B] = (sel, specs[sel["_i"]] if sel else None)
    return out


def decision(prot, parts, rec, scores, with_det=True, budgets=BUDGETS, name="e3"):
    """parts: list of (A ids, B ids) halves, one entry per part; rec: {id: dict(task_id, label, length)};
    scores: {id: per-call score} (ignored if with_det is False)."""
    rule = "gate+X_global OR timer" if with_det else "gate+timer"
    # unseen: the same rule family, the gate grid is {off} only (S.cuts = [inf]), as in src/method/panel_v2.py
    agg = {B: defaultdict(lambda: np.zeros(4)) for B in budgets}
    params = {B: [] for B in budgets}
    for k, (A, Bh) in enumerate(parts):
        for tr_h, te_h in ((A, Bh), (Bh, A)):
            unit = dict(name=f"p{k}", train=tr_h, val=tr_h, test=te_h)
            dets = {"X": {f"p{k}": {"val": [scores[i] for i in tr_h], "test": [scores[i] for i in te_h]}}} \
                if with_det else {}
            S = _setting(name, prot, [unit], rec, dets)
            for B, (sel, spec) in _select(S, rule, budgets).items():
                a = S.test_episode_arrays(spec) if sel else np.full(len(te_h), INF)
                params[B].append(A2.pstr(sel) if sel else "none feasible")
                for i, ai in zip(te_h, a):
                    e = rec[i]
                    L = e["length"]
                    t = agg[B][e["task_id"]]
                    if e["label"] == 1:
                        t[0] += L - min(ai, L)
                        t[1] += L
                    else:
                        t[2] += int(ai <= L)
                        t[3] += 1
    out = {}
    for B in budgets:
        tot = sum(agg[B].values()) if agg[B] else np.zeros(4)
        pct = int(round(100 * B))
        out[f"dec{pct}"] = 100 * tot[0] / tot[1] if tot[1] else math.nan
        out[f"lost{pct}"] = 100 * tot[2] / tot[3] if tot[3] else math.nan
        out[f"params{pct}"] = params[B]
        out[f"task_dec{pct}"] = {g: v.tolist() for g, v in agg[B].items()}
    return out


def boot_dec(task_v, task_r, draws):
    """Paired task bootstrap of decision value: draws (n_boot, n_tasks) task indices over sorted(set(task_v)|..)."""
    tasks = sorted(set(task_v) | set(task_r))
    W = np.stack([np.bincount(d, minlength=len(tasks)) for d in draws]).astype(float)
    Sv = np.array([task_v.get(t, [0, 0, 0, 0])[0] for t in tasks])
    Tv = np.array([task_v.get(t, [0, 0, 0, 0])[1] for t in tasks])
    Sr = np.array([task_r.get(t, [0, 0, 0, 0])[0] for t in tasks])
    Tr = np.array([task_r.get(t, [0, 0, 0, 0])[1] for t in tasks])
    with np.errstate(invalid="ignore", divide="ignore"):
        return 100 * (W @ Sv) / (W @ Tv), 100 * (W @ Sr) / (W @ Tr)
