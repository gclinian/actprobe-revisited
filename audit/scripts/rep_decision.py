"""[exp-B6] Forward-in-time composition of replicate history and run-time monitor on LIBERO-10 (SmolVLA, set E).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python -B scripts/rep_decision.py [--n-boot 2000]   (driver: rep_decision.sh)

DATA. Every LIBERO-10 scene (task, init), 10 tasks x 50 inits, has five exact replicates with noise seeds 0 (campaign
1) and 2, 3, 4, 5 (campaign 2) from the identical simulator state (scripts/rep_common.py, loader
scripts/rep_analysis.py:Data). HISTORY of a scene = its seeds 0 and 2, k = number of failures among them (0 / 1 / 2).
DECISION episodes = seeds 3, 4, 5 (1,500). Rules act on decision episodes only; history episodes are never stopped.
Episode length L = number of policy calls (re-plan every 10 env steps; step limit 500 env steps = 50 calls; every
failure runs to the limit). Score: STAC-Single = cumulative chunk-overlap error stac_single_k = sum_{j<=k} tce_j
(rep_features.py), per call; the alarm uses its running max (= itself, non-negative increments).
Optional detector `actprobe`: ActProbe full, seed ensemble (mean over the 3 training seeds of the per-call scores,
results/rep_probes/cache/scores_full.npz; each scene scored by the all40 seen-fold model whose TEST part holds the
scene -- cross-fitted: the calibration scores of val scenes come from models whose training data contained campaign-1
episodes (seeds 0 / 1, never decision episodes) of other scenes, incl. the fold's test scenes).

FOLDS. The audit's seen folds of LIBERO-10 (results/own/audit/folds/libero_10/seen_{0..4}.json, built by
scripts/ownaudit_folds.py on campaign-1 outcomes only; scene = group, all episodes of a scene in one part; per fold
train 64 % / val 16 % / test 20 % of the scenes, within-task stratified). Every scene is a test scene exactly once.
Use of the parts (decision episodes of the part's scenes only, as v2 uses its parts):
  train  -> task failure rates of the task gate;
  train + val successes -> timer quantiles;
  val    -> conformal calibration of detector thresholds (whole-episode max of val successes) and parameter selection
            (leave-one-out for the calibration successes, v2);
  test   -> reported numbers (pooled over the 5 test folds).

METRICS (v1 / v2, scripts/opv_analysis.py): abort time a (calls spent): 0 = not started, t = stopped after t calls,
inf = runs to the end; stopped = a <= L.
  successes lost %          = #{success, a <= L} / #{success}
  failing-attempt time saved % = sum_{failures} (L - min(a, L)) / sum_{failures} L
  failures caught %         = #{failure, a < L} / #{failure}
Sums over the test folds before ratios.

COMPONENTS (v2 definitions, reused code):
  task gate(c)   refuse (a = 0) every decision episode of a task whose train failure rate >= c; c in {off} U union
                 over folds of the train rates.
  timer(a)       per task Q = (1-a) quantile ('higher') of the task's train+val success lengths; stop at call
                 floor(Q)+1 if L > Q; task with < 5 such successes: timer off (v2 fallback off).
  det global(a)  tau = fcp_tau(whole-episode max of the val successes, a) (split conformal of the repo, ONE threshold
                 for all tasks); alarm at the first call whose score >= tau (a = that call, counted); with a task gate
                 (and replicate gate) tau is calibrated on the val successes that start.
RULES
  R0   `gate+timer` (v2 grid c x {off, timer a in ALPHAS}).
  R1   `stac_global`: det global(a), a in ALPHAS.
  R1b  `gate+stac_global OR timer` (v2 grid: c x [for a in ALPHAS: (det a/2 + timer a/2) | det a | timer a] + all off).
  R2   replicate gate alone: refuse a decision episode if k >= j, j in {1, 2} selected on val; R2_j1, R2_j2 fixed.
  R3   replicate gate (j in {off, 2, 1}) then the R1b family on the admitted episodes; joint grid j x c x inner
       (contains R1b (j = off) and R2 (all components off)); detector tau calibrated on the val successes that
       are admitted and not task-gated (opv_own `--rep-cal started` analogue); timer and gate rates unchanged.
  R4   history-dependent threshold: per k in {0, 1, 2} a level l_k in {+inf = never alarm} U TA U {-inf = refuse at
       start}, TA = ALPHAS U ALPHAS/2 = {0.005, 0.01, 0.02, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3}; tau_k =
       fcp_tau(whole-episode max of the val successes with history count k, l_k) (LOO on val); OR per-task timer at
       a_T in {off} U TA. Grid 12^3 x 11 = 19,008 points. No task gate.
  R5   (reference, NOT deployable) R4 with k replaced by k5 = failures among the scene's other FOUR replicates
       (seeds {0, 2, 3, 4, 5} minus the episode itself, 0..4; uses outcomes of the other decision episodes);
       grid 12^5 x 11.
  *_P  the same rules with `actprobe` in place of STAC-Single (R1_P, R1b_P, R3_P, R4_P).
SELECTION at budget B (2.5, 5, 7.5, 10, 15 %): among grid points with val (LOO) successes lost <= B, max val failing
time saved; ties: v2's select2 key (lower val loss, smaller family alpha, fewer gated tasks, fewer components), then
grid order (R3: replicate gate off before j = 2 before j = 1; R4 / R5: first point in lexicographic order of levels
k = 0, 1, ... ordered least to most aggressive (+inf, 0.005, ..., 0.3, -inf), then timer off, 0.005, ...).
No feasible point -> the rule does nothing in that fold (0 / 0).
  PRIMARY ("per-fold"): parameters for test fold f chosen on fold f's val part only (strictly non-test scenes).
  SENSITIVITY ("pooled", exactly v2 / opv_own): one parameter tuple chosen on the val counts SUMMED over the 5 folds
  (the val parts of the other folds contain fold f's test scenes), thresholds still per fold.
BOOTSTRAP: selected parameters fixed; 2,000 resamples (rep_common.boot_weights(g_task, 2000, 20261118), the A-section
resamples): `init` = scenes resampled with replacement within task; `task` = tasks resampled with all their scenes.
Percentile 95 %. Paired differences on common resamples.
CHARGED (R2-R4, R5 for reference): the two history attempts of every test scene count as executed and never stopped:
successes += history successes, failing time += history failing time (numerators unchanged).
Reproduction check (C1): the same engine on campaign-1 LIBERO-10 (seeds 0 / 1, the audit folds' own train / val /
test parts) must reproduce results/opvalue_own/frontier.csv rows of R0 / R1 / R1b families exactly.

Reused unchanged (imported): opv_analysis2.Setting (timer, det_global, aborts, gated), opv_analysis2.grid,
select2, loo_fcp, first_cross, pad, selftest_loo; opv_analysis fcp_tau, counts, ratios, ALPHAS, MIN_N;
rep_analysis.Data (loader, labels, bootstrap weights). New here: the episode/fold container (DecSetting.__init__),
the replicate gate inside R3 (DecSetting.aborts/det_global_rep, an adaptation of opv_own.OwnSetting), the per-k
threshold tables and joint selection of R4 / R5, per-fold selection, scene bootstrap, charged accounting.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as V2  # noqa: E402
from opv_analysis import fcp_tau, INF, ALPHAS, counts, ratios  # noqa: E402
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402

RUN = RC.RUN
FOLDS = [f"seen_{k}" for k in range(5)]
FOLD_DIR = RUN / "results/own/audit/folds/libero_10"
HIST_SEEDS = [0, 2]
DEC_SEEDS = [3, 4, 5]
TA = sorted(set(ALPHAS) | {a / 2 for a in ALPHAS})
LEVELS = [INF] + TA + [-INF]
TIMERS = [None] + TA
FIELDS = ["n_succ", "n_succ_lost", "n_fail", "n_fail_caught", "fail_time_total", "fail_time_saved", "time_total",
          "time_saved"]
FI = {k: i for i, k in enumerate(FIELDS)}
BUDGETS_ALL = [0.025, 0.05, 0.075, 0.10, 0.15]
MAIN_B = [0.10, 0.05]
SPL = ["val_loo", "test"]
MODES = ["perfold", "pooled"]


# ------------------------------------------------------------------------------------------------ container
class DecSetting(V2.Setting):
    """v2 Setting built from in-memory episodes (v2's file loader is bypassed; all v2 methods are inherited)."""

    def __init__(self, name, parts, EP, dets):
        self.setting, self.folds, self.timer_fallback = name, list(parts), "off"
        self.cache_t, self.cache_g, self.cache_p, self.cache_r = {}, {}, {}, {}
        self.tasks = sorted({EP[u]["task"] for f in parts for g in parts[f] for u in parts[f][g]})
        tix = {t: i for i, t in enumerate(self.tasks)}
        self.F = {}
        for f in self.folds:
            sp = {}
            for g in ["train", "val", "test"]:
                ids = list(parts[f][g])
                sp[g] = dict(ids=ids, task=np.array([EP[u]["task"] for u in ids]),
                             ti=np.array([tix[EP[u]["task"]] for u in ids]),
                             y=np.array([EP[u]["y"] for u in ids]), L=np.array([EP[u]["L"] for u in ids], float),
                             k=np.array([EP[u].get("k", -1) for u in ids]), k5=np.array([EP[u].get("k5", -1) for u in ids]),
                             scene=np.array([EP[u].get("scene", -1) for u in ids]))
            assert not (set(sp["train"]["ids"]) | set(sp["val"]["ids"])) & set(sp["test"]["ids"])
            rates = np.full(len(self.tasks), -1.0)
            for t in np.unique(sp["train"]["ti"]):
                rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
            sc = {(d, "det"): {g: V2.pad([EP[u]["rm"][d] for u in sp[g]["ids"]]) for g in ["test", "val"]} for d in dets}
            self.F[f] = dict(split=sp, rates=rates, scores=sc)
        self.kinds = {d: ("det", ["det"]) for d in dets}
        self.cuts = [INF] + sorted({float(v) for f in self.folds for v in self.F[f]["rates"] if v >= 0}, reverse=True)
        self.sanity = {}

    def det_global_rep(self, det, seed, alpha, f, split, gmask, j):
        key = (det, seed, alpha, f, split, gmask.tobytes(), j)
        if key not in self.cache_r:
            sp = self.F[f]["split"]
            S = self.F[f]["scores"][(det, seed)]
            vlast = S["val"].max(1)
            cal = (sp["val"]["y"] == 0) & ~gmask[sp["val"]["ti"]] & (sp["val"]["k"] < j)
            vals = vlast[cal]
            tau = fcp_tau(vals, alpha)
            if split == "test":
                a = V2.first_cross(S["test"], tau)
            else:
                taus = np.full(len(vlast), tau)
                taus[cal] = V2.loo_fcp(vals, alpha)
                a = V2.first_cross(S["val"], taus)
            self.cache_r[key] = a
        return self.cache_r[key]

    def aborts(self, spec, f, split):
        j = spec.get("rep")
        if j is None:
            return super().aborts(spec, f, split)
        tg = self.tg(f, split)
        a = np.full(len(tg["ids"]), INF)
        gm = self.gated(f, spec["c"])
        if spec["det"] is not None:
            a = np.minimum(a, self.det_global_rep(spec["det"], spec["seed"], spec["da"], f, split, gm, j))
        if spec["ta"] is not None:
            a = np.minimum(a, self.timer(spec["ta"], f, split))
        a = a.copy()
        if spec["c"] != INF:
            a[gm[tg["ti"]]] = 0
        a[tg["k"] >= j] = 0
        return a

    # ---------------------------------------------------------------- R4 / R5: per-group threshold tables
    def hist_det(self, det, key, grp, level, f, split):
        """Detector aborts of the target split for history group `grp` (others: INF) at a level."""
        tg = self.tg(f, split)
        sp = self.F[f]["split"]
        S = self.F[f]["scores"][(det, "det")]
        m = tg[key] == grp
        if level == INF:
            a = np.full(len(tg["ids"]), INF)
        elif level == -INF:
            a = np.zeros(len(tg["ids"]))
        else:
            vlast = S["val"].max(1)
            cal = (sp["val"]["y"] == 0) & (sp["val"][key] == grp)
            vals = vlast[cal]
            tau = fcp_tau(vals, level)
            if split == "test":
                a = V2.first_cross(S["test"], tau)
            else:
                taus = np.full(len(vlast), tau)
                taus[cal] = V2.loo_fcp(vals, level)
                a = V2.first_cross(S["val"], taus)
        return np.where(m, a, INF)

    def hist_timer(self, ta, f, split):
        tg = self.tg(f, split)
        return np.full(len(tg["ids"]), INF) if ta is None else self.timer(ta, f, split)

    def hist_table(self, det, key, G, f, split):
        tg = self.tg(f, split)
        T = np.zeros((G, len(LEVELS), len(TIMERS), len(FIELDS)))
        tms = [self.hist_timer(ta, f, split) for ta in TIMERS]
        for g in range(G):
            m = tg[key] == g
            for li, lev in enumerate(LEVELS):
                a = self.hist_det(det, key, g, lev, f, split)
                for ti_, tm in enumerate(tms):
                    c = counts(np.minimum(a, tm)[m], tg["y"][m], tg["L"][m])
                    T[g, li, ti_] = [c[x] for x in FIELDS]
        return T

    def hist_aborts(self, det, key, G, levels, ta, f, split):
        tg = self.tg(f, split)
        a = np.full(len(tg["ids"]), INF)
        for g in range(G):
            a = np.minimum(a, self.hist_det(det, key, g, levels[g], f, split))
        return np.minimum(a, self.hist_timer(ta, f, split))


# ------------------------------------------------------------------------------------------------ grids / rows
def v2_family(S, rule, det, kind):
    """(spec, family alpha) list. kind: R0 / R1 / R1b / R2 / R3."""
    if kind == "R0":
        out = V2.grid(rule, None, "det", None, S.cuts, True, True, False)
    elif kind == "R1":
        out = V2.grid(rule, det, "det", "global", S.cuts, False, False, True)
    elif kind == "R1b":
        out = V2.grid(rule, det, "det", "global", S.cuts, True, True, True)
    elif kind == "R2":
        out = [(dict(rule=rule, c=INF, det=None, seed="det", mode=None, da=None, ta=None, rep=j), None) for j in (2, 1)]
    elif kind == "R3":
        out = []
        for j in (None, 2, 1):
            for spec, fa in V2.grid(rule, det, "det", "global", S.cuts, True, True, True):
                spec = dict(spec, rep=j)
                out.append((spec, fa))
    else:
        raise ValueError(kind)
    for spec, _ in out:
        spec.setdefault("rep", None)
    return out


def eval_family(S, fam):
    """-> list of dicts: spec, fa, cnt[f][split] (FIELDS dict)."""
    res = []
    for spec, fa in fam:
        cnt = {f: {s: counts(S.aborts(spec, f, s), S.tg(f, s)["y"], S.tg(f, s)["L"]) for s in SPL} for f in S.folds}
        res.append(dict(spec=spec, fa=fa, cnt=cnt))
    return res


def v2_row(S, x, fold, setting):
    """Row in v2's format for select2; fold = one fold or None (= sum over folds)."""
    spec = x["spec"]
    fl = S.folds if fold is None else [fold]
    tot = {s: {} for s in SPL}
    for f in fl:
        for s in SPL:
            tot[s] = V1.add(tot[s], x["cnt"][f][s])
    gk = [int(((S.F[f]["rates"] >= spec["c"]) & (S.F[f]["rates"] >= 0)).sum()) if spec["c"] != INF else 0 for f in fl]
    r = dict(setting=setting, rule=spec["rule"], seed="det", alpha="" if x["fa"] is None else x["fa"],
             c="" if spec["rule"] in ("R1", "R1_P", "R2") else ("off" if spec["c"] == INF else round(spec["c"], 6)),
             k_mean=float(np.mean(gk)), det_alpha="" if spec["da"] is None else spec["da"],
             timer_alpha="" if spec["ta"] is None else spec["ta"],
             rep="off" if spec.get("rep") is None else spec["rep"])
    for s in SPL:
        for kk, v in ratios(tot[s]).items():
            r[f"{s}_{kk}"] = v
        for kk, v in tot[s].items():
            r[f"{s}_{kk}"] = v
    return r


def pstr(spec):
    if spec is None:
        return "none feasible"
    p = []
    if spec.get("rep") is not None:
        p.append(f"rep k>={spec['rep']}")
    if spec["c"] != INF:
        p.append(f"gate c={round(spec['c'], 4)}")
    if spec["da"] is not None:
        p.append(f"det a={spec['da']:g}")
    if spec["ta"] is not None:
        p.append(f"timer a={spec['ta']:g}")
    return " + ".join(p) if p else "nothing"


def lev_str(lv):
    return "never" if lv == INF else ("refuse" if lv == -INF else f"{lv:g}")


def hstr(h):
    if h is None:
        return "none feasible"
    lv, ta = h
    return "/".join(lev_str(x) for x in lv) + (" + timer " + (f"{ta:g}" if ta is not None else "off"))


# ------------------------------------------------------------------------------------------------ R4 / R5 selection
def combine(T, field):
    """T (G, NL, NT, NF) -> array (NL,)*G + (NT,) of the field summed over groups."""
    G, NL, NT, _ = T.shape
    acc = np.zeros((NL,) * G + (NT,))
    for g in range(G):
        sh = [1] * G + [NT]
        sh[g] = NL
        acc = acc + T[g, :, :, FI[field]].reshape(sh)
    return acc


def select_hist(T, B):
    """Joint selection of (levels per group, timer) on val table T. Returns ((levels, ta), val ratios) or (None, None)."""
    G = T.shape[0]
    n_succ = T[:, 0, 0, FI["n_succ"]].sum()
    ftt = T[:, 0, 0, FI["fail_time_total"]].sum()
    assert n_succ > 0 and ftt > 0
    lost = combine(T, "n_succ_lost") / n_succ
    saved = combine(T, "fail_time_saved") / ftt
    feas = lost <= B + 1e-12
    if not feas.any():
        return None, None
    best = saved[feas].max()
    cand = feas & (saved == best)
    lmin = lost[cand].min()
    cand &= lost == lmin
    idx = np.unravel_index(int(np.flatnonzero(cand.ravel())[0]), cand.shape)
    lv = tuple(LEVELS[i] for i in idx[:G])
    return (lv, TIMERS[idx[G]]), dict(succ_lost=float(lost[idx]), fail_saved=float(saved[idx]))


# ------------------------------------------------------------------------------------------------ data
def load_all(n_boot, with_probe):
    D = RA.Data(n_boot)
    eps = D.eps
    probe = None
    if with_probe:
        z = np.load(RUN / "results/rep_probes/cache/scores_full.npz", allow_pickle=False)
        off = z["off"]
        arr = {s: z[f"seed{s}"] for s in (0, 1, 2)}
        probe, pfold = {}, {}
        for i, k in enumerate(z["keys"]):
            lo, hi = int(off[i]), int(off[i + 1])
            probe[str(k)] = np.maximum.accumulate(np.mean([arr[s][lo:hi] for s in (0, 1, 2)], axis=0).astype(np.float64))
            pfold[str(k)] = str(z["fold"][i])
        probe = (probe, pfold)
    EP = {}
    for r in eps.itertuples():
        s = D.series.get(r.uid)
        assert s is not None and len(s["stac_single"]) == int(r.n_calls), r.uid
        rm = {"stac": np.maximum.accumulate(np.asarray(s["stac_single"], np.float64))}
        EP[r.uid] = dict(task=r.task, init=int(r.init), seed=int(r.seed), y=int(r.fail), L=int(r.n_calls),
                         in_E=int(r.in_E), rm=rm)
        if r.fail:
            assert int(r.n_calls) == 50, r.uid
    if probe:
        for u, e in EP.items():
            if u in probe[0]:
                assert len(probe[0][u]) == e["L"], u
                e["rm"]["actprobe"] = probe[0][u]
    return D, EP, probe


def read_folds():
    meta = json.loads((FOLD_DIR / "folds_meta.json").read_text())["episodes"]
    parts = {}
    for f in FOLDS:
        fx = json.loads((FOLD_DIR / f"{f}.json").read_text())
        parts[f] = {g: list(fx[g]) for g in ["train", "val", "test"]}
    return meta, parts


def scene_parts(meta, parts):
    """{fold: {part: set of (task, init)}}; asserts every scene in exactly one part per fold (both seeds)."""
    out = {}
    for f, P in parts.items():
        out[f] = {}
        seen = {}
        for g, ids in P.items():
            for i in ids:
                sc = (meta[i]["task"], int(meta[i]["init"]))
                assert seen.get(sc, g) == g, ("scene split across parts", f, sc)
                seen[sc] = g
            out[f][g] = {sc for sc, gg in seen.items() if gg == g}
        assert len(seen) == 500, (f, len(seen))
    tests = [sc for f in out for sc in out[f]["test"]]
    assert len(tests) == len(set(tests)) == 500
    return out


# ------------------------------------------------------------------------------------------------ C1 reproduction
def c1_repro(EP, meta, parts, out_rows):
    """Campaign-1 LIBERO-10 (seeds 0 / 1, audit parts): our engine vs results/opvalue_own/frontier.csv."""
    for f in parts:
        for g in parts[f]:
            for i in parts[f][g]:
                e = EP[i]
                assert e["y"] == int(meta[i]["label"]) and e["L"] == int(meta[i]["length"]), i
    S = DecSetting("c1", parts, EP, ["stac"])
    fams = [("gate+timer", "R0"), ("stac_cumsum_global", "R1"), ("gate+stac_cumsum_global OR timer", "R1b")]
    ref = defaultdict(dict)
    for r in csv.DictReader(open(RUN / "results/opvalue_own/frontier.csv")):
        if r["setting"] == "libero_10" and r["rule"] in {x for x, _ in fams}:
            ref[r["rule"]][(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])] = r
    keys = [f"{s}_{k}" for s in SPL for k in ["n_succ", "n_succ_lost", "n_fail", "n_fail_caught", "fail_time_total",
                                               "fail_time_saved"]]
    rep = {}
    rows_all = []
    for rule, kind in fams:
        fam = v2_family(S, rule, "stac", kind)
        for spec, _ in fam:
            spec["det"] = "stac" if spec["det"] is not None else None
        res = eval_family(S, fam)
        n, nbad, nmiss = 0, 0, 0
        rows = []
        for x in res:
            r = v2_row(S, x, None, "c1")
            r["rule"] = rule
            if kind == "R1":
                r["c"] = ""
            rows.append(r)
            key = (str(r["alpha"]), str(r["c"]), str(r["det_alpha"]), str(r["timer_alpha"]))
            rr = ref[rule].get(key)
            if rr is None:
                nmiss += 1
                continue
            n += 1
            if any(abs(float(rr[k]) - float(r[k])) > 1e-9 for k in keys):
                nbad += 1
        rows_all += rows
        sel = {B: V2.select2(rows, B, "val_loo") for B in MAIN_B}
        rep[rule] = dict(n_grid=len(res), n_ref=len(ref[rule]), n_matched=n, n_mismatch=nbad, n_missing=nmiss,
                         sel={B: (100 * s[("c1", rule, "det")]["test_fail_saved"], 100 * s[("c1", rule, "det")]["test_succ_lost"])
                              for B, s in sel.items()})
    # selected.csv of opv_own for the same rules
    for r in csv.DictReader(open(RUN / "results/opvalue_own/selected.csv")):
        if r["setting"] == "libero_10" and r["rule"] in rep and r["val_split"] == "val_loo" and float(r["budget"]) in MAIN_B:
            rep[r["rule"]].setdefault("opv_own_selected", {})[float(r["budget"])] = (100 * float(r["test_fail_saved"]),
                                                                                     100 * float(r["test_succ_lost"]))
    out_rows += rows_all
    return rep


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--out", default="results/rep_decision")
    ap.add_argument("--no-probe", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    out = RUN / a.out
    out.mkdir(parents=True, exist_ok=True)
    assert V2.selftest_loo()
    D, EP, probe = load_all(a.n_boot, not a.no_probe)
    dets = ["stac"] + (["actprobe"] if probe else [])
    meta, parts_c1 = read_folds()
    scp = scene_parts(meta, parts_c1)
    print(f"loaded {len(EP)} episodes ({time.time()-t0:.0f} s)", flush=True)

    # ---------------- C1 reproduction
    c1_rows = []
    c1 = c1_repro(EP, meta, parts_c1, c1_rows)
    print("C1 reproduction:", {k: {kk: v[kk] for kk in ["n_grid", "n_ref", "n_matched", "n_mismatch", "n_missing"]} for k, v in c1.items()}, flush=True)

    # ---------------- decision episodes
    by_scene = defaultdict(dict)
    for u, e in EP.items():
        if e["in_E"] and e["seed"] in HIST_SEEDS + DEC_SEEDS:
            by_scene[(e["task"], e["init"])][e["seed"]] = u
    assert len(by_scene) == 500 and all(sorted(v) == [0, 2, 3, 4, 5] for v in by_scene.values())
    hist = {}
    for sc, d in by_scene.items():
        gi = D.gix[sc]
        ys = {s: EP[d[s]]["y"] for s in d}
        k = ys[0] + ys[2]
        hist[gi] = dict(k=k, hs=sum(1 - ys[s] for s in HIST_SEEDS),
                        hft=float(sum(EP[d[s]]["L"] * ys[s] for s in HIST_SEEDS)), hf=sum(ys[s] for s in HIST_SEEDS))
        for s in DEC_SEEDS:
            u = d[s]
            EP[u]["k"] = k
            EP[u]["k5"] = sum(ys.values()) - ys[s]
            EP[u]["scene"] = gi
    if probe:
        # the probe's fold of a scene must be the seen fold whose test part holds it
        tf = {sc: f for f in FOLDS for sc in scp[f]["test"]}
        badf = sum(1 for sc, d in by_scene.items() for s in d if probe[1][d[s]] != tf[sc])
        assert badf == 0, f"{badf} episodes scored by a model whose test part does not hold the scene"
    parts = {f: {g: [by_scene[sc][s] for sc in sorted(scp[f][g]) for s in DEC_SEEDS] for g in ["train", "val", "test"]}
             for f in FOLDS}
    S = DecSetting("dec", parts, EP, dets)
    print(f"decision setting built; cuts {len(S.cuts)} ({time.time()-t0:.0f} s)", flush=True)

    # test-episode table (pooled over folds, fold order)
    TE = {k: np.concatenate([S.F[f]["split"]["test"][k] for f in S.folds]) for k in ["y", "L", "k", "k5", "scene", "ti"]}
    TE["ids"] = [i for f in S.folds for i in S.F[f]["split"]["test"]["ids"]]
    assert len(TE["ids"]) == len(set(TE["ids"])) == 1500

    # ---------------- v2-type families
    FAMS = [("R0", "R0", None), ("R1", "R1", "stac"), ("R1b", "R1b", "stac"), ("R2", "R2", None), ("R3", "R3", "stac")]
    if probe:
        FAMS += [("R1_P", "R1", "actprobe"), ("R1b_P", "R1b", "actprobe"), ("R3_P", "R3", "actprobe")]
    EV = {}
    for name, kind, det in FAMS:
        tt = time.time()
        EV[name] = eval_family(S, v2_family(S, name, det, kind))
        print(f"  {name}: {len(EV[name])} grid points x 5 folds ({time.time()-tt:.0f} s)", flush=True)
    # fixed R2 variants
    FIX = {"R2_j1": dict(rule="R2_j1", c=INF, det=None, seed="det", mode=None, da=None, ta=None, rep=1),
           "R2_j2": dict(rule="R2_j2", c=INF, det=None, seed="det", mode=None, da=None, ta=None, rep=2)}

    frontier_rows = []
    SEL = {}   # (rule, B, mode) -> dict(per fold: spec or None / hist tuple, a_test array, val totals)
    for name in EV:
        rows_pf = {f: [v2_row(S, x, f, f) for x in EV[name]] for f in S.folds}
        rows_po = [v2_row(S, x, None, "pooled") for x in EV[name]]
        for i, r in enumerate(rows_po):
            r["_i"] = i
        for f in S.folds:
            for i, r in enumerate(rows_pf[f]):
                r["_i"] = i
        frontier_rows += [dict(r, fold="pooled") for r in rows_po] + [dict(r, fold=f) for f in S.folds for r in rows_pf[f]]
        for B in BUDGETS_ALL:
            spo = V2.select2(rows_po, B, "val_loo")[("pooled", name, "det")]
            for mode in MODES:
                chosen = {}
                for f in S.folds:
                    sel = V2.select2(rows_pf[f], B, "val_loo")[(f, name, "det")] if mode == "perfold" else spo
                    chosen[f] = None if sel is None else EV[name][sel["_i"]]["spec"]
                SEL[(name, B, mode)] = dict(kind="v2", chosen=chosen)
    for name, spec in FIX.items():
        for B in BUDGETS_ALL:
            for mode in MODES:
                SEL[(name, B, mode)] = dict(kind="v2", chosen={f: spec for f in S.folds}, fixed=True)

    # ---------------- R4 / R5 tables
    HT = {}
    HRULES = [("R4", "stac", "k", 3), ("R5", "stac", "k5", 5)] + ([("R4_P", "actprobe", "k", 3)] if probe else [])
    for name, det, key, G in HRULES:
        tt = time.time()
        HT[name] = {(f, s): S.hist_table(det, key, G, f, s) for f in S.folds for s in SPL}
        for B in BUDGETS_ALL:
            for mode in MODES:
                chosen, vrat = {}, {}
                if mode == "pooled":
                    Tv = sum(HT[name][(f, "val_loo")] for f in S.folds)
                    h, vr = select_hist(Tv, B)
                    chosen = {f: h for f in S.folds}
                else:
                    for f in S.folds:
                        chosen[f], vrat[f] = select_hist(HT[name][(f, "val_loo")], B)
                SEL[(name, B, mode)] = dict(kind="hist", chosen=chosen, det=det, key=key, G=G)
        print(f"  {name}: tables + selection ({time.time()-tt:.0f} s)", flush=True)

    # ---------------- per-selection val / test totals and test abort arrays
    hist_checks = dict(n=0, bad=0)

    def realise(name, sel):
        tot = {s: {} for s in SPL}
        a_test = []
        for f in S.folds:
            ch = sel["chosen"][f]
            for s in SPL:
                tg = S.tg(f, s)
                if ch is None:
                    a = np.full(len(tg["ids"]), INF)
                elif sel["kind"] == "v2":
                    a = S.aborts(ch, f, s)
                else:
                    a = S.hist_aborts(sel["det"], sel["key"], sel["G"], ch[0], ch[1], f, s)
                    # direct evaluation must equal the table sum
                    T = HT[name][(f, s)]
                    idx = [LEVELS.index(x) for x in ch[0]]
                    tix = TIMERS.index(ch[1])
                    c = counts(a, tg["y"], tg["L"])
                    tsum = {x: sum(T[g, idx[g], tix, FI[x]] for g in range(sel["G"])) for x in FIELDS}
                    hist_checks["n"] += 1
                    if any(abs(c[x] - tsum[x]) > 1e-9 for x in FIELDS):
                        hist_checks["bad"] += 1
                tot[s] = V1.add(tot[s], counts(a, tg["y"], tg["L"]))
                if s == "test":
                    a_test.append(a)
        return tot, np.concatenate(a_test)

    for key_, sel in SEL.items():
        sel["tot"], sel["a"] = realise(key_[0], sel)
    print(f"realised {len(SEL)} selections; R4/R5 table-vs-direct checks {hist_checks} ({time.time()-t0:.0f} s)", flush=True)

    # ---------------- bootstrap
    W = D.W
    G_ = len(D.inits)
    y, L, scn = TE["y"], TE["L"], TE["scene"]
    hs = np.zeros(G_)
    hft = np.zeros(G_)
    for gi, h in hist.items():
        hs[gi], hft[gi] = h["hs"], h["hft"]
    test_scenes = np.zeros(G_, bool)
    test_scenes[np.unique(scn)] = True
    assert test_scenes.all()
    den_s = np.bincount(scn, weights=(y == 0).astype(float), minlength=G_)
    den_f = np.bincount(scn, weights=np.where(y == 1, L, 0.0), minlength=G_)
    den_nf = np.bincount(scn, weights=(y == 1).astype(float), minlength=G_)

    def scene_stats(aa):
        lost = np.bincount(scn, weights=((aa <= L) & (y == 0)).astype(float), minlength=G_)
        saved = np.bincount(scn, weights=np.where(y == 1, L - np.minimum(aa, L), 0.0), minlength=G_)
        caught = np.bincount(scn, weights=((aa < L) & (y == 1)).astype(float), minlength=G_)
        return lost, saved, caught

    def boot_ratio(num, den):
        pt = num.sum() / den.sum()
        b = {w: (W[w] @ num) / np.maximum(W[w] @ den, 1e-12) for w in ["init", "task"]}
        return pt, b

    STATS = {}
    for key_, sel in SEL.items():
        lost, saved, caught = scene_stats(sel["a"])
        st = {}
        for acc in ["eval", "charged"]:
            ds = den_s + (hs if acc == "charged" else 0)
            df = den_f + (hft if acc == "charged" else 0)
            st[acc] = dict(saved=boot_ratio(saved, df), lost=boot_ratio(lost, ds), caught=boot_ratio(caught, den_nf))
        STATS[key_] = st

    def civ(b, w):
        return RC.ci(b[w])

    main_rows = []
    RULES = ["R0", "R1", "R1b", "R2", "R2_j1", "R2_j2", "R3", "R4", "R5"] + (["R1_P", "R1b_P", "R3_P", "R4_P"] if probe else [])
    for (name, B, mode), sel in SEL.items():
        st = STATS[(name, B, mode)]
        tot = sel["tot"]
        nfeas = sum(sel["chosen"][f] is not None for f in S.folds)
        params = []
        for f in S.folds:
            ch = sel["chosen"][f]
            params.append(f"{f[-1]}: " + (hstr(ch) if sel["kind"] == "hist" else pstr(ch)))
        row = dict(rule=name, budget=B, mode=mode, n_folds_feasible=nfeas,
                   val_saved=ratios(tot["val_loo"])["fail_saved"], val_lost=ratios(tot["val_loo"])["succ_lost"],
                   test_n_succ=tot["test"]["n_succ"], test_n_succ_lost=tot["test"]["n_succ_lost"],
                   test_n_fail=tot["test"]["n_fail"], test_n_fail_caught=tot["test"]["n_fail_caught"],
                   test_fail_time_total=tot["test"]["fail_time_total"], test_fail_time_saved=tot["test"]["fail_time_saved"],
                   params=" | ".join(params))
        for acc in ["eval", "charged"]:
            for m in ["saved", "lost", "caught"]:
                pt, b = st[acc][m]
                row[f"{acc}_{m}"] = pt
                for w in ["init", "task"]:
                    lo, hi = civ(b, w)
                    row[f"{acc}_{m}_{w}_lo"], row[f"{acc}_{m}_{w}_hi"] = lo, hi
        assert abs(row["eval_saved"] - ratios(tot["test"])["fail_saved"]) < 1e-12
        assert abs(row["eval_lost"] - ratios(tot["test"])["succ_lost"]) < 1e-12
        main_rows.append(row)

    # ---------------- (a) paired differences
    PAIRS = [("R3", "R1b"), ("R4", "R1b"), ("R4", "R3"), ("R2", "R0"), ("R5", "R4"), ("R1b", "R1"), ("R3", "R2"),
             ("R4", "R1")]
    if probe:
        PAIRS += [("R1_P", "R1"), ("R3_P", "R3"), ("R4_P", "R4")]
    diff_rows = []
    for mode in MODES:
        for B in BUDGETS_ALL:
            for r1, r2 in PAIRS:
                row = dict(pair=f"{r1} - {r2}", budget=B, mode=mode)
                for acc in ["eval", "charged"]:
                    for m in ["saved", "lost"]:
                        p1, b1 = STATS[(r1, B, mode)][acc][m]
                        p2, b2 = STATS[(r2, B, mode)][acc][m]
                        row[f"{acc}_d_{m}"] = p1 - p2
                        for w in ["init", "task"]:
                            lo, hi = RC.ci(b1[w] - b2[w])
                            row[f"{acc}_d_{m}_{w}_lo"], row[f"{acc}_d_{m}_{w}_hi"] = lo, hi
                diff_rows.append(row)

    # ---------------- (b) R1 by history count
    byk_rows = []
    for mode in MODES:
        for rule in ["R1"] + (["R1_P"] if probe else []):
            for B in MAIN_B:
                aa = SEL[(rule, B, mode)]["a"]
                for key, vals in [("k", [0, 1, 2]), ("k5", [0, 1, 2, 3, 4])]:
                    for v in vals:
                        m = TE[key] == v
                        c = counts(aa[m], y[m], L[m])
                        rr = ratios(c)
                        lost, saved, caught = scene_stats(np.where(m, aa, INF))
                        dsm = np.bincount(scn, weights=((y == 0) & m).astype(float), minlength=G_)
                        dfm = np.bincount(scn, weights=np.where((y == 1) & m, L, 0.0), minlength=G_)
                        _, bs = boot_ratio(saved, dfm)
                        _, bl = boot_ratio(lost, dsm)
                        byk_rows.append(dict(rule=rule, budget=B, mode=mode, group=key, value=v, n_eps=int(m.sum()),
                                             n_fail=c["n_fail"], n_succ=c["n_succ"], fail_saved=rr["fail_saved"],
                                             succ_lost=rr["succ_lost"], fail_caught=rr["fail_caught"],
                                             n_succ_lost=c["n_succ_lost"], n_fail_caught=c["n_fail_caught"],
                                             saved_init_lo=RC.ci(bs["init"])[0], saved_init_hi=RC.ci(bs["init"])[1],
                                             lost_init_lo=RC.ci(bl["init"])[0], lost_init_hi=RC.ci(bl["init"])[1],
                                             n_scenes=int(len(np.unique(scn[m])))))

    # ---------------- counts per k
    cnt_rows = []
    for key, vals in [("k", [0, 1, 2]), ("k5", [0, 1, 2, 3, 4])]:
        for v in vals:
            m = TE[key] == v
            cnt_rows.append(dict(group=key, value=v, n_scenes=int(len(np.unique(scn[m]))), n_decision_eps=int(m.sum()),
                                 n_fail=int(y[m].sum()), n_succ=int((y[m] == 0).sum())))
    hk = Counter(h["k"] for h in hist.values())
    hist_tot = dict(n_scenes=500, hist_eps=1000, hist_fail=int(sum(h["hf"] for h in hist.values())),
                    hist_succ=int(sum(h["hs"] for h in hist.values())), scenes_by_k={int(k): v for k, v in sorted(hk.items())})

    # ---------------- nesting checks (val, per fold and pooled): combination >= contained family
    NEST = [("R3", "R1b"), ("R3", "R2"), ("R1b", "R0"), ("R1b", "R1"), ("R4", "R2")] + \
        ([("R3_P", "R1b_P"), ("R3_P", "R2"), ("R1b_P", "R1_P")] if probe else [])
    nest = dict(n=0, viol=[])
    for mode in MODES:
        for B in BUDGETS_ALL:
            for big, small in NEST:
                fl = S.folds if mode == "perfold" else [None]
                for f in fl:
                    def vsaved(rule):
                        sel = SEL[(rule, B, mode)]
                        ff = S.folds if f is None else [f]
                        tot = {}
                        for g in ff:
                            ch = sel["chosen"][g]
                            tg = S.tg(g, "val_loo")
                            if ch is None:
                                a = np.full(len(tg["ids"]), INF)
                            elif sel["kind"] == "v2":
                                a = S.aborts(ch, g, "val_loo")
                            else:
                                a = S.hist_aborts(sel["det"], sel["key"], sel["G"], ch[0], ch[1], g, "val_loo")
                            tot = V1.add(tot, counts(a, tg["y"], tg["L"]))
                        return ratios(tot)["fail_saved"]
                    nest["n"] += 1
                    vb, vs_ = vsaved(big), vsaved(small)
                    if vb < vs_ - 1e-12:
                        nest["viol"].append(dict(mode=mode, B=B, big=big, small=small, fold=f, big_val=vb, small_val=vs_))

    # ---------------- write csvs
    def wcsv(name, rows):
        if not rows:
            return
        with (out / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            w.writeheader()
            w.writerows(rows)
    for r in frontier_rows:
        r.pop("_i", None)
    wcsv("main.csv", main_rows)
    wcsv("diffs.csv", diff_rows)
    wcsv("by_k.csv", byk_rows)
    wcsv("counts.csv", cnt_rows)
    wcsv("frontier_v2families.csv", frontier_rows)
    wcsv("c1_repro_frontier.csv", c1_rows)
    ht_rows = []
    for name, d in HT.items():
        for (f, s), T in d.items():
            for g in range(T.shape[0]):
                for li, lev in enumerate(LEVELS):
                    for ti_, ta in enumerate(TIMERS):
                        ht_rows.append(dict(rule=name, fold=f, split=s, group=g, level=lev_str(lev),
                                            timer="off" if ta is None else ta,
                                            **{x: T[g, li, ti_, FI[x]] for x in FIELDS}))
    wcsv("hist_tables.csv", ht_rows)
    # per-fold selected parameters
    selrows = []
    for (name, B, mode), sel in SEL.items():
        for f in S.folds:
            ch = sel["chosen"][f]
            selrows.append(dict(rule=name, budget=B, mode=mode, fold=f,
                                params=hstr(ch) if sel["kind"] == "hist" else pstr(ch)))
    wcsv("selected_params.csv", selrows)
    sanity = dict(c1_repro=c1, hist_table_checks=hist_checks, nesting=dict(n=nest["n"], n_viol=len(nest["viol"]), viol=nest["viol"]),
                  hist=hist_tot, cuts=len(S.cuts), probe=bool(probe), t_s=round(time.time() - t0, 1),
                  n_boot=a.n_boot, levels=[lev_str(x) for x in LEVELS], timers=[str(x) for x in TIMERS])
    (out / "sanity.json").write_text(json.dumps(sanity, indent=1, default=str))
    write_summary(out, main_rows, diff_rows, byk_rows, cnt_rows, hist_tot, sanity, RULES, PAIRS, probe, S)
    print(f"done in {time.time()-t0:.0f} s -> {out}", flush=True)


# ------------------------------------------------------------------------------------------------ summary
LABEL = {"R0": "R0 task gate + timer", "R1": "R1 STAC-Single, global tau", "R1b": "R1b gate + STAC-Single OR timer",
         "R2": "R2 replicate gate (j on val)", "R2_j1": "R2 fixed j = 1 (refuse if k >= 1)",
         "R2_j2": "R2 fixed j = 2 (refuse if k = 2)", "R3": "R3 replicate gate, then gate + STAC OR timer",
         "R4": "R4 per-k STAC threshold OR timer", "R5": "R5 (reference) per-k5 threshold OR timer",
         "R1_P": "R1_P ActProbe, global tau", "R1b_P": "R1b_P gate + ActProbe OR timer",
         "R3_P": "R3_P replicate gate, then gate + ActProbe OR timer", "R4_P": "R4_P per-k ActProbe threshold OR timer"}


def p1(x):
    return "-" if x is None or not np.isfinite(x) else f"{100*x:.1f}"


def write_summary(out, main_rows, diff_rows, byk_rows, cnt_rows, hist_tot, sanity, RULES, PAIRS, probe, S):
    M = {(r["rule"], r["budget"], r["mode"]): r for r in main_rows}
    c1 = sanity["c1_repro"]
    L = ["# B6: forward-in-time composition of replicate history and run-time monitor (LIBERO-10, SmolVLA, set E)", "",
         "Script `scripts/rep_decision.py` (driver `scripts/rep_decision.sh`); every definition below is also in the "
         "script's docstring. CPU only, pure function of saved scores / labels.", "",
         "## Design and definitions", "",
         "- **Scenes and episodes.** 500 LIBERO-10 scenes (10 tasks x 50 initial states). Each scene has five exact "
         "replicates (same simulator state, different policy noise): seed 0 (campaign 1) and seeds 2, 3, 4, 5 "
         "(campaign 2). HISTORY = seeds 0 and 2; k = number of failures among them (0, 1, 2). DECISION episodes = "
         "seeds 3, 4, 5 (1,500). Rules act on decision episodes only; history episodes are never stopped.",
         "- **Length / time.** L = number of policy calls (re-plan every 10 env steps); every failure runs to the "
         "step limit (500 env steps = 50 calls). Abort time a: 0 = not started (refused), t = stopped after t calls, "
         "inf = runs to its end; stopped means a <= L.",
         "- **Metrics** (v1/v2 definitions, `scripts/opv_analysis.py`). Failing-attempt time saved % = "
         "sum over failures of (L - min(a, L)) / sum over failures of L. Successes lost % = successes with a <= L / "
         "successes. Failures caught % = failures with a < L / failures. Sums over the pooled test folds before ratios.",
         "- **Score.** STAC-Single = cumulative chunk-overlap error, stac_single_k = sum_{j<=k} tce_j (`rep_features.py`, "
         "replan 10, overlap 40 steps); alarm at the first call whose score reaches the threshold.",
         "- **Folds.** The audit's 5 seen folds of LIBERO-10 (`results/own/audit/folds/libero_10/seen_*.json`, "
         "`scripts/ownaudit_folds.py`, built on campaign-1 outcomes only): scene-level, all episodes of a scene in one "
         "part, train 64 % / val 16 % / test 20 % of the scenes per fold; every scene is a test scene exactly once. "
         "Only DECISION episodes of a part are used inside it: train -> task failure rates (task gate); train + val "
         "successes -> timer quantiles; val -> conformal calibration of thresholds and parameter selection (leave-one-out "
         "for calibration successes); test -> reported numbers, pooled over the 5 test folds (1,500 decision episodes).",
         "- **Components** (v2, code reused unchanged). Task gate(c): refuse every episode of a task whose train failure "
         "rate >= c (c in {off} U the train rates of all folds). Timer(a): per task Q = (1-a) quantile (numpy 'higher') "
         "of the task's train+val success lengths, stop at call floor(Q)+1 if L > Q; off for a task with < 5 such "
         "successes. Detector global(a): ONE threshold tau = split-conformal `fcp_tau` (ceil((n+1)(1-a))/n quantile, "
         "capped at the max) of the whole-episode max score of the val successes that start; ALPHAS = "
         f"{ALPHAS}.",
         "- **R0** task gate + per-task timer: v2 `gate+timer` grid (c x {off, timer a}).",
         "- **R1** STAC-Single alone, global tau, a in ALPHAS.",
         "- **R1b** task gate + STAC-Single OR timer: v2 `gate+X_global OR timer` grid: c x ([for a: det a/2 with timer "
         "a/2 | det a alone | timer a alone] + all off); tau calibrated on the val successes of non-gated tasks.",
         "- **R2** replicate gate alone: refuse (a = 0) a decision episode if k >= j; j in {1, 2} chosen on val; R2_j1 / "
         "R2_j2 = fixed j (no selection).",
         "- **R3** replicate gate then R1b: joint grid j in {off, 2, 1} x the R1b grid (contains R1b = j off, and R2 = "
         "all other components off); tau calibrated on val successes that are admitted (k < j) and not task-gated; "
         "timer and gate rates unchanged.",
         f"- **R4** history-dependent threshold: for each k in {{0, 1, 2}} a level l_k in {{+inf = never alarm}} U TA U "
         f"{{-inf = refuse at start}}, TA = {TA}; tau_k = fcp_tau(whole-episode max of the val successes with history "
         "count k, l_k) (LOO on val); OR per-task timer at a_T in {off} U TA. Joint grid 12^3 x 11 = 19,008 points. "
         "No task gate. R4 contains R2 (levels never/refuse) and the timer alone, but not R1 (its thresholds are "
         "calibrated per k).",
         "- **R5** (reference, NOT deployable): R4 with k replaced by k5 = failures among the scene's other four "
         "replicates (seeds {0, 2, 3, 4, 5} without the episode itself; uses the outcomes of the other decision "
         "episodes); grid 12^5 x 11.",
         ("- **_P rows** (optional): the same rules with ActProbe full (seed ensemble = mean of the 3 training seeds' "
          "per-call scores, `results/rep_probes/cache/scores_full.npz`) in place of STAC-Single. Each scene is scored "
          "by the all40 seen-fold model whose test part holds the scene (asserted); hence val-scene calibration scores "
          "come from models trained on campaign-1 episodes (seeds 0/1) of other scenes including the fold's test "
          "scenes (never on decision episodes): cross-fitted, a mild departure from strict fold separation." if probe else ""),
         "- **Selection** at budget B: among grid points with val (LOO) successes lost <= B, the one with the highest "
         "val failing time saved; ties as v2 `select2` (lower val loss, smaller family alpha, fewer gated tasks, "
         "fewer components), remaining ties by grid order (R3: replicate gate off, then j = 2, then j = 1; R4/R5: "
         "least aggressive levels first, k = 0 first). No feasible point in a fold -> the rule does nothing there "
         "(0 / 0). **Primary = per-fold**: test fold f uses parameters selected on fold f's val scenes only (strictly "
         "non-test scenes). **Sensitivity = pooled** (exactly v2 / opv_own): one parameter tuple selected on val counts "
         "summed over the 5 folds (these val parts contain fold f's test scenes), thresholds still per fold.",
         "- **Bootstrap**: selected parameters fixed; 2,000 resamples shared by all rules (`rep_common.boot_weights`, "
         "seed 20261118, the resamples of results/rep/summary.md): `init` = scenes resampled with replacement within "
         "task, `task` = tasks resampled with all their scenes; 95 % percentile intervals; differences paired on common "
         "resamples.",
         "- **Charged** accounting (c): the two history attempts of every test scene are counted as executed and never "
         "stopped: successes += history successes (1,000 history episodes: "
         f"{hist_tot['hist_succ']} successes, {hist_tot['hist_fail']} failures x 50 calls), failing time += history "
         "failing time; numerators unchanged; same selected parameters. For R0 / R1 / R1b, which use no history, the "
         "charged numbers are given only for comparison (a deployment of them would not need the history attempts).", ""]

    L += ["## Counts (decision episodes, pooled test folds)", "",
          "| group | value | scenes | decision episodes | failures | successes |", "|---|---|---|---|---|---|"]
    for r in cnt_rows:
        L.append(f"| {r['group']} | {r['value']} | {r['n_scenes']} | {r['n_decision_eps']} | {r['n_fail']} | {r['n_succ']} |")
    L += ["", f"Total decision episodes {sum(r['n_decision_eps'] for r in cnt_rows if r['group']=='k')}, failures "
          f"{sum(r['n_fail'] for r in cnt_rows if r['group']=='k')}, successes {sum(r['n_succ'] for r in cnt_rows if r['group']=='k')}. "
          f"History: {hist_tot['hist_eps']} episodes, {hist_tot['hist_fail']} failures; scenes by k: {hist_tot['scenes_by_k']}.", ""]

    def cell(r, acc, m):
        lo1, hi1 = r[f"{acc}_{m}_init_lo"], r[f"{acc}_{m}_init_hi"]
        lo2, hi2 = r[f"{acc}_{m}_task_lo"], r[f"{acc}_{m}_task_hi"]
        return f"{p1(r[f'{acc}_{m}'])} [{p1(lo1)}, {p1(hi1)}] [{p1(lo2)}, {p1(hi2)}]"

    def main_table(mode, acc, rules, budgets, title, params=True):
        out_ = []
        for B in budgets:
            out_ += [f"### {title}, budget {B:.0%}", "",
                     "| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible |" + (" params per fold |" if params else ""),
                     "|---|---|---|---|---|---|" + ("---|" if params else "")]
            for rule in rules:
                r = M[(rule, B, mode)]
                out_.append(f"| {LABEL[rule]} | {cell(r, acc, 'saved')} | {cell(r, acc, 'lost')} | {p1(r[f'{acc}_caught'])} | "
                            f"{p1(r['val_saved'])} / {p1(r['val_lost'])} | {r['n_folds_feasible']}/5 |" +
                            (f" {r['params']} |" if params else ""))
            out_.append("")
        return out_

    L += ["## Main table (primary: per-fold selection; evaluated on decision episodes)", "",
          "Test numbers (%) pooled over the 5 test folds, intervals = 95 % bootstrap [scenes within task] [tasks]. val = "
          "pooled over folds of each fold's val (LOO) value at its selected point. Params: fold: R4/R5 levels for k = "
          "0/1/2 (R5: k5 = 0..4) + timer; 'never' = +inf, 'refuse' = -inf.", ""]
    L += main_table("perfold", "eval", RULES, MAIN_B, "Per-fold selection")

    L += ["## (a) Paired bootstrap differences (rule 1 - rule 2, percentage points; per-fold selection)", "",
          "Read Δ saved together with Δ lost: the rules are not at the same realised loss.", "",
          "| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |", "|---|---|---|---|"]
    for B in MAIN_B:
        for r1, r2 in PAIRS:
            d = [x for x in diff_rows if x["pair"] == f"{r1} - {r2}" and x["budget"] == B and x["mode"] == "perfold"][0]
            iv = lambda k: f"[{100*d[k+'_init_lo']:+.1f}, {100*d[k+'_init_hi']:+.1f}] [{100*d[k+'_task_lo']:+.1f}, {100*d[k+'_task_hi']:+.1f}]"  # noqa: E731
            L.append(f"| {B:.0%} | {r1} - {r2} | {100*d['eval_d_saved']:+.1f} {iv('eval_d_saved')} | "
                     f"{100*d['eval_d_lost']:+.1f} {iv('eval_d_lost')} |")
    L.append("")

    L += ["## (b) Where R1's saving comes from (R1 = STAC-Single global tau, per-fold selection), split by history", "",
          "k = failures among seeds 0 and 2 (the deployable history); k5 = failures among the scene's other four "
          "replicates (R5's leave-one-out count). saved / lost: init-bootstrap 95 % interval.", ""]
    for rule in ["R1"] + (["R1_P"] if probe else []):
        for B in MAIN_B:
            L += [f"### {LABEL[rule]}, budget {B:.0%}", "",
                  "| group | value | scenes | decision eps | failures | successes | failing time saved % | successes lost % (n) | failures alarmed before the end % (n) |",
                  "|---|---|---|---|---|---|---|---|---|"]
            for r in byk_rows:
                if r["rule"] == rule and r["budget"] == B and r["mode"] == "perfold":
                    L.append(f"| {r['group']} | {r['value']} | {r['n_scenes']} | {r['n_eps']} | {r['n_fail']} | {r['n_succ']} | "
                             f"{p1(r['fail_saved'])} [{p1(r['saved_init_lo'])}, {p1(r['saved_init_hi'])}] | "
                             f"{p1(r['succ_lost'])} [{p1(r['lost_init_lo'])}, {p1(r['lost_init_hi'])}] ({r['n_succ_lost']}) | "
                             f"{p1(r['fail_caught'])} ({r['n_fail_caught']}) |")
            L.append("")

    L += ["## (c) Charged: history attempts counted as executed, never stopped (per-fold selection)", "",
          "Same selected parameters as the main table; denominators include the 1,000 history attempts of the test "
          "scenes (their successes and their failing time). R0 / R1 / R1b do not use the history; their charged rows "
          "are only a common-denominator comparison.", ""]
    L += main_table("perfold", "charged", RULES, MAIN_B, "Charged, per-fold selection", params=False)
    L += ["Charged paired differences:", "", "| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |", "|---|---|---|---|"]
    for B in MAIN_B:
        for r1, r2 in PAIRS:
            d = [x for x in diff_rows if x["pair"] == f"{r1} - {r2}" and x["budget"] == B and x["mode"] == "perfold"][0]
            iv = lambda k: f"[{100*d[k+'_init_lo']:+.1f}, {100*d[k+'_init_hi']:+.1f}] [{100*d[k+'_task_lo']:+.1f}, {100*d[k+'_task_hi']:+.1f}]"  # noqa: E731
            L.append(f"| {B:.0%} | {r1} - {r2} | {100*d['charged_d_saved']:+.1f} {iv('charged_d_saved')} | "
                     f"{100*d['charged_d_lost']:+.1f} {iv('charged_d_lost')} |")
    L.append("")

    L += ["## (d) Frontier: validation-selected point per budget (per-fold selection; test saved % (test lost %))", "",
          "| rule | " + " | ".join(f"B = {100*B:g} %" for B in BUDGETS_ALL) + " |", "|---|" + "---|" * len(BUDGETS_ALL)]
    for rule in RULES:
        L.append(f"| {LABEL[rule]} | " + " | ".join(
            f"{p1(M[(rule, B, 'perfold')]['eval_saved'])} ({p1(M[(rule, B, 'perfold')]['eval_lost'])})" +
            ("" if M[(rule, B, 'perfold')]['n_folds_feasible'] == 5 else f" †{5 - M[(rule, B, 'perfold')]['n_folds_feasible']}")
            for B in BUDGETS_ALL) + " |")
    L += ["", "†n = n folds without a feasible point (rule inactive there). Same with pooled (v2) selection:", "",
          "| rule | " + " | ".join(f"B = {100*B:g} %" for B in BUDGETS_ALL) + " |", "|---|" + "---|" * len(BUDGETS_ALL)]
    for rule in RULES:
        L.append(f"| {LABEL[rule]} | " + " | ".join(
            f"{p1(M[(rule, B, 'pooled')]['eval_saved'])} ({p1(M[(rule, B, 'pooled')]['eval_lost'])})" +
            ("" if M[(rule, B, 'pooled')]['n_folds_feasible'] == 5 else " never*")
            for B in BUDGETS_ALL) + " |")
    L.append("")

    L += ["## Sensitivity: pooled (v2 / opv_own) selection", ""]
    L += main_table("pooled", "eval", RULES, MAIN_B, "Pooled selection")
    L += ["Pooled-selection paired differences:", "", "| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |", "|---|---|---|---|"]
    for B in MAIN_B:
        for r1, r2 in PAIRS:
            d = [x for x in diff_rows if x["pair"] == f"{r1} - {r2}" and x["budget"] == B and x["mode"] == "pooled"][0]
            iv = lambda k: f"[{100*d[k+'_init_lo']:+.1f}, {100*d[k+'_init_hi']:+.1f}] [{100*d[k+'_task_lo']:+.1f}, {100*d[k+'_task_hi']:+.1f}]"  # noqa: E731
            L.append(f"| {B:.0%} | {r1} - {r2} | {100*d['eval_d_saved']:+.1f} {iv('eval_d_saved')} | "
                     f"{100*d['eval_d_lost']:+.1f} {iv('eval_d_lost')} |")
    L.append("")

    L += ["## Sanity checks", ""]
    for rule, v in c1.items():
        L.append(f"- C1 reproduction, `{rule}` on campaign-1 LIBERO-10 (seeds 0/1, 1,000 episodes, audit parts): "
                 f"{v['n_grid']} grid points, {v['n_matched']} matched to `results/opvalue_own/frontier.csv` "
                 f"({v['n_ref']} rows there), {v['n_mismatch']} with any count differing (test and val LOO), "
                 f"{v['n_missing']} not found. Pooled selection by our run: 10 % {v['sel'][0.10][0]:.1f} ({v['sel'][0.10][1]:.1f}), "
                 f"5 % {v['sel'][0.05][0]:.1f} ({v['sel'][0.05][1]:.1f}); opv_own selected.csv: " +
                 ", ".join(f"{100*B:g} % {x[0]:.1f} ({x[1]:.1f})" for B, x in sorted(v.get('opv_own_selected', {}).items(), reverse=True)) + ".")
    for B in MAIN_B:
        rp = M[("R1", B, "pooled")]
        rf = M[("R1", B, "perfold")]
        L.append(f"- R1 (no gates, no history) on the 1,500 decision episodes at {B:.0%}: pooled selection "
                 f"{p1(rp['eval_saved'])} ({p1(rp['eval_lost'])}), per-fold {p1(rf['eval_saved'])} ({p1(rf['eval_lost'])}); "
                 f"results/opvalue_own selected.csv LIBERO-10 `stac_cumsum_global` (campaign 1, 1,000 other episodes, "
                 f"pooled selection): " + "%.1f (%.1f)" % c1["stac_cumsum_global"]["opv_own_selected"][B] + ".")
    hc = sanity["hist_table_checks"]
    L.append(f"- R4/R5: direct evaluation of every selected tuple equals the sum of the per-k tables in "
             f"{hc['n'] - hc['bad']} of {hc['n']} (fold, split) checks.")
    ns = sanity["nesting"]
    L.append(f"- Nesting on val (a family's selected val saving >= that of a family its grid contains: R3 >= R1b, R2; "
             f"R1b >= R0, R1; R4 >= R2" + ("; probe analogues" if probe else "") + f"), all budgets, both modes, per fold "
             f"for per-fold mode: {ns['n_viol']} violations in {ns['n']} checks." +
             (" Violations: " + "; ".join(f"{v['mode']} B={v['B']} {v['big']}<{v['small']} fold {v['fold']} ({100*v['big_val']:.1f} < {100*v['small_val']:.1f})" for v in ns["viol"][:10]) if ns["viol"] else ""))
    if probe:
        L.append("- ActProbe: every E episode's score comes from the seen-fold model whose test part holds its scene "
                 "(asserted); score length = number of calls (asserted).")
    L.append("- Every failure has L = 50 calls (asserted); every scene has seeds 0, 2, 3, 4, 5 (asserted); each scene "
             "is in exactly one part per fold and a test scene exactly once (asserted). LOO conformal fast path "
             "checked against brute force at start (v2 selftest).")
    L.append(f"- Runtime {sanity['t_s']:.0f} s, CPU, 1 thread.")
    L += ["", "## Files", "", f"`{out.relative_to(RUN)}/`: `main.csv` (rule x budget x selection mode: test saved / lost / "
          "caught, evaluated and charged, bootstrap intervals, val values, params per fold), `diffs.csv` (paired "
          "differences, all budgets, both modes, evaluated and charged), `by_k.csv` ((b), R1 and R1_P), `counts.csv`, "
          "`selected_params.csv`, `frontier_v2families.csv` (every grid point of R0/R1/R1b/R2/R3(_P), per fold and "
          "pooled, val LOO and test counts), `hist_tables.csv` (R4/R5 per-group tables: every level x timer, per fold "
          "and split; the full grid is the sum over groups), `c1_repro_frontier.csv`, `sanity.json`.", ""]
    (out / "summary.md").write_text("\n".join(x for x in L if x is not None) + "\n")


if __name__ == "__main__":
    main()
