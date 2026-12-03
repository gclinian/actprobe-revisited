"""Event-conditioned discrimination (review response R-V2): after a FIRST FAILED GRASP ATTEMPT, does the score tell
eventual failure from recovery?

  source env.sh; CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python scripts/own_event_conditioned.py

Inputs (read-only): results/own/labels_v3.jsonl, results/own/task_stats_v3.json, results/own/timeline_v3/,
results/own/types_v2/features.npz (per-call tce, via scripts/owntypes_analysis.load), probe per-call outputs of the
F-audit all40 SEEN folds (results/own/audit/runs/all40/seen_k/<variant>/seed<s>/scores.npz, via
scripts/owntypes_probes.load_probe_scores; every episode is a test episode exactly once per seed).
Outputs: results/own/event_conditioned.md, results/own/event_conditioned_*.csv. Nothing is trained or re-fitted.

Definitions (also written into the .md):
* failed grasp attempt = labeller v3 definition (src/apdata/events.py label_core): a close-command run whose eef comes
  within R_near of a placement subject (or touches it) and starts no carry of that subject. Recomputed here from the
  timelines' grasp_attempts + task_stats_v3 R_near (checked against labels_v3 n_failed_grasps for all 4,000 episodes).
  One close run that is a failed attempt on two subjects counts once (distinct runs). t_first = the run's t_closed
  (step at which the fingers stop closing; = t_event of grasp_fail failures when the focus subject is the first).
* time zero c0 = t_first // 10 (call c covers env steps 10c..10c+9; its chunk and every score at c exist at step 10c).
* offset k: call c0 + k; a rollout enters only if 0 <= c0 + k < n_calls (still running; failures run to the limit).
"""
from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from apdata import common as C  # noqa: E402
from apdata import events as EV  # noqa: E402
import owntypes_analysis as A  # noqa: E402
import owntypes_probes as P  # noqa: E402

OUT = C.OUT
TL = OUT / "timeline_v3"
KS = [-3, -2, -1, 0, 1, 2, 3, 5, 8]
NBOOT = 2000
TOL = A.TOL
MIN_REF = A.MIN_REF
BAND_MIN_SUCC = 10
PROBES = ["full", "feat_only", "safe_mlp", "safe_lstm"]
PROBE_NAME = {"full": "ActProbe full", "feat_only": "ActProbe action-only (feat_only)", "safe_mlp": "SAFE-MLP",
              "safe_lstm": "SAFE-LSTM"}
SEEDS = [0, 1, 2]
SUITES = list(C.BENCH_ORDER)


def tl_file(e):
    return TL / e["bench"] / (e["key"].replace("/", "__").replace("|", "__") + ".json")


# ================================================================================================ anomalies
def anomalies(tl, st):
    R = st.get("R_near", {})
    runs = {}
    n_lab = 0
    succ_runs = {a_["t"] for lst in tl.get("grasp_attempts", {}).values() for a_ in lst if a_["success"]}
    succ_start = {s_: [a_["t"] for a_ in lst if a_["success"]] for s_, lst in tl.get("grasp_attempts", {}).items()}
    rel = {o: sorted((int(r["t"]), r["kind"] == "dropped" or bool(r.get("slip"))) for r in d["releases"])
           for o, d in tl["objects"].items()}

    def post_grasp(s_, t):
        """re-closure after this subject was already grasped successfully (close run starting after the start of a
        successful grasp of s_), unless the last release of s_ before t was a slip / drop (genuine re-grasp); a run
        that starts a carry of ANY subject also counts as non-genuine"""
        if t in succ_runs:
            return True
        if not any(t0 < t for t0 in succ_start.get(s_, [])):
            return False
        prev = [sl for tr, sl in rel.get(s_, []) if tr <= t]
        return not (prev and prev[-1])
    for s_, lst in tl.get("grasp_attempts", {}).items():
        r_ = R.get(s_, EV.R_NEAR_MAX)
        for a_ in lst:
            if (a_["near"] <= r_ or a_["touched"]) and not a_["success"]:
                n_lab += 1
                x = runs.setdefault(a_["t"], dict(t=a_["t"], t_closed=a_["t_closed"], subj=[], post=[]))
                x["subj"].append(s_)
                x["post"].append(post_grasp(s_, a_["t"]))
    fa = sorted(runs.values(), key=lambda x: (x["t_closed"], x["t"]))
    slips, drops = [], []
    subj_contact = []
    for o, d in tl["objects"].items():
        if d["role"] != "subject":
            continue
        if d["t_contact"] is not None:
            subj_contact.append(d["t_contact"])
        for r in d["releases"]:
            if r.get("slip") and r["kind"] in ("set_down", "dropped"):
                slips.append(int(r["t"]))
            elif r["kind"] == "dropped":
                drops.append(int(r["t"]))
    wrong_obj = []
    for t, o in tl.get("non_goal_engagements", []):
        tc = tl["objects"].get(o, {}).get("t_contact")
        wrong_obj.append(int(tc if tc is not None else t))
    wrong_fix = [int(t) for t, f, _ in tl.get("non_goal_fixture_engagements", [])]
    first_subj = min(subj_contact) if subj_contact else None
    wrong_any = wrong_obj + wrong_fix
    wrong_first = bool(wrong_any) and (first_subj is None or min(wrong_any) < first_subj)
    anom = slips + drops + wrong_any  # = labeller v3 t_first_anomaly candidates
    fa_p = [x for x in fa if not all(x["post"])]
    return dict(fa=[(x["t_closed"], x["t"]) for x in fa], n_fa=len(fa), n_fa_label=n_lab,
                fa_p=[(x["t_closed"], x["t"]) for x in fa_p], n_fa_p=len(fa_p),
                fa_cross=sum(1 for x in fa if x["t"] in succ_runs),
                t_slip=min(slips) if slips else None, t_drop=min(drops) if drops else None,
                t_wrong_obj=min(wrong_obj) if wrong_obj else None, t_wrong_fix=min(wrong_fix) if wrong_fix else None,
                wrong_first=wrong_first, t_first_anomaly=min(anom) if anom else None)


# ================================================================================================ band (Table E)
def band(eps, gkey, skey):
    """Exactly owntypes_analysis.band_alarms / owntypes_probes.band, for score array e[skey] (score-so-far), groups
    gkey(e); returns {key: dict(z, t_alarm, tau)} and the skipped groups. z(c) uses the group's successes still running
    at c without both episodes of the own initial state (>= MIN_REF; sd ddof 1, floor 1e-6 x pooled success sd)."""
    pool = np.concatenate([e[skey] for e in eps if e["success"]])
    floor = 1e-6 * float(np.std(pool))
    G = defaultdict(list)
    for e in eps:
        G[gkey(e)].append(e)
    out, skipped = {}, []
    for g, E in G.items():
        S = [e for e in E if e["success"]]
        if len(S) < BAND_MIN_SUCC:
            skipped.append((g, len(S), [e["key"] for e in E if not e["success"]]))
            continue
        n_max = max(e["n_calls"] for e in E)
        Smat = np.full((len(S), n_max), np.nan)
        for i, s in enumerate(S):
            Smat[i, :s["n_calls"]] = s[skey]
        s_init = np.array([s["init"] for s in S])
        z = {}
        for ini in sorted({e["init"] for e in E}):
            Rm = Smat[s_init != ini]
            cnt = np.isfinite(Rm).sum(0)
            with np.errstate(all="ignore"):
                mu = np.nanmean(Rm, 0)
                sd = np.nanstd(Rm, 0, ddof=1)
            ok = cnt >= MIN_REF
            mu = np.where(ok, mu, np.nan)
            sd = np.where(ok, np.maximum(sd, floor), np.nan)
            for e in E:
                if e["init"] == ini:
                    z[e["key"]] = (e[skey] - mu[:e["n_calls"]]) / sd[:e["n_calls"]]
        m = {k: (float(np.nanmax(v)) if np.isfinite(v).any() else np.nan) for k, v in z.items()}
        mS = [(s["init"], m[s["key"]]) for s in S if np.isfinite(m[s["key"]])]
        tau_all = float(np.quantile([v for _, v in mS], 0.9)) if mS else np.nan
        for e in E:
            if e["success"]:
                ref = [v for i, v in mS if i != e["init"]]
                tau = float(np.quantile(ref, 0.9)) if ref else np.nan
            else:
                tau = tau_all
            zz = z[e["key"]]
            hit = np.flatnonzero(np.isfinite(zz) & (zz > tau)) if np.isfinite(tau) else np.array([], int)
            out[e["key"]] = dict(z=zz, t_alarm=int(hit[0]) if len(hit) else None, tau=tau)
    return out, skipped


def prank_series(eps, skey):
    """percentile rank (0-100, ties 0.5) of e[skey][c] among same-task successes still running at c without both
    episodes of the own initial state; NaN with < MIN_REF references."""
    by = defaultdict(list)
    for e in eps:
        by[e["task"]].append(e)
    out = {}
    for t, E in by.items():
        S = [e for e in E if e["success"]]
        n_max = max(e["n_calls"] for e in E)
        Smat = np.full((len(S), n_max), np.nan)
        for i, s in enumerate(S):
            Smat[i, :s["n_calls"]] = s[skey]
        s_init = np.array([s["init"] for s in S])
        for e in E:
            Rm = Smat[s_init != e["init"], :e["n_calls"]]
            fin = np.isfinite(Rm)
            x = e[skey][None, :]
            less = ((Rm < x - TOL) & fin).sum(0)
            tie = ((np.abs(Rm - x) <= TOL) & fin).sum(0)
            n = fin.sum(0)
            with np.errstate(all="ignore"):
                out[e["key"]] = np.where(n >= MIN_REF, 100.0 * (less + 0.5 * tie) / n, np.nan)
    return out


def clocks(eps):
    out = {}
    by = defaultdict(list)
    for e in eps:
        by[e["task"]].append(e)
    for t, E in by.items():
        S = [e for e in E if e["success"]]
        if not S:
            continue
        ca = int(math.ceil(np.quantile([s["n_calls"] for s in S], 0.9)))
        for e in E:
            if e["success"]:
                v = [s["n_calls"] for s in S if s["init"] != e["init"]]
                out[e["key"]] = int(math.ceil(np.quantile(v, 0.9))) if v else None
            else:
                out[e["key"]] = ca
    return out


# ================================================================================================ AUROC engine
class Boot:
    """within-task pair counts aggregated to (failure initial state, success initial state) matrices; bootstrap =
    multinomial resampling of initial states within each task (both noise seeds stay together), same draws for
    every cell."""

    def __init__(self, eps, seed=0):
        rng = np.random.default_rng(seed)
        self.inits = {}
        self.W = {}
        by = defaultdict(set)
        for e in eps:
            by[e["task"]].add(e["init"])
        for t in sorted(by):
            ii = sorted(by[t])
            self.inits[t] = {i: j for j, i in enumerate(ii)}
            n = len(ii)
            self.W[t] = rng.multinomial(n, np.full(n, 1.0 / n), size=NBOOT).astype(np.float64)

    def mats(self, t, fi, fv, si, sv, fmask=None):
        n = len(self.inits[t])
        d = fv[:, None] - sv[None, :]
        G = (d > TOL) + 0.5 * (np.abs(d) <= TOL)
        Nn = np.ones_like(G)
        if fmask is not None:
            G = G * fmask
            Nn = Nn * fmask
        M = np.zeros((n, n))
        N = np.zeros((n, n))
        np.add.at(M, (fi[:, None], si[None, :]), G)
        np.add.at(N, (fi[:, None], si[None, :]), Nn)
        return M, N

    def boot(self, mats):
        """mats: {task: (M, N)} -> point, boot array"""
        num = sum(M.sum() for M, N in mats.values())
        den = sum(N.sum() for M, N in mats.values())
        nb = np.zeros(NBOOT)
        db = np.zeros(NBOOT)
        for t, (M, N) in mats.items():
            W = self.W[t]
            nb += ((W @ M) * W).sum(1)
            db += ((W @ N) * W).sum(1)
        with np.errstate(all="ignore"):
            return (num / den if den else np.nan), nb / db, den

    def boot_pooled(self, units, M, N):
        """cross-task pairs: units = [(task, init_idx)], M/N over units"""
        W = np.concatenate([self.W[t][:, [j]] for t, j in units], 1)
        with np.errstate(all="ignore"):
            return M.sum() / N.sum(), ((W @ M) * W).sum(1) / ((W @ N) * W).sum(1), N.sum()


def ci(b):
    b = b[np.isfinite(b)]
    if not len(b):
        return np.nan, np.nan
    lo, hi = np.quantile(b, [0.025, 0.975])
    return float(lo), float(hi)


# ================================================================================================ main
def main():
    t0 = time.time()
    labels = {json.loads(l)["key"]: json.loads(l) for l in open(OUT / "labels_v3.jsonl") if l.strip()}
    stats = json.loads((OUT / "task_stats_v3.json").read_text())
    eps, n_lab = A.load()
    assert len(eps) == 4000 == n_lab, (len(eps), n_lab)
    # ---- timelines
    n_mis = 0
    fa_cross_eps = 0
    for e in eps:
        tl = json.loads(tl_file(e).read_text())
        assert tl["key"] == e["key"] and tl["success"] == e["success"]
        a = anomalies(tl, stats[e["task"]])
        n_mis += int(a["n_fa_label"] != sum(e["n_failed_grasps"].values()))
        fa_cross_eps += int(a["fa_cross"] > 0)
        if not e["success"]:
            assert a["t_first_anomaly"] == e["t_first_anomaly"], (e["key"], a["t_first_anomaly"], e["t_first_anomaly"])
        e.update(a)
        e["t_first"] = a["fa"][0][0] if a["fa"] else None
        e["c0"] = e["t_first"] // C.REPLAN if a["fa"] else None
        e["fa_calls"] = [tc // C.REPLAN for tc, _ in a["fa"]]
        e["t_first_p"] = a["fa_p"][0][0] if a["fa_p"] else None
        e["c0p"] = e["t_first_p"] // C.REPLAN if a["fa_p"] else None
        e["fa_calls_p"] = [tc // C.REPLAN for tc, _ in a["fa_p"]]
        anyt = [x for x in (e["t_first"], a["t_first_anomaly"]) if x is not None]
        e["t_any"] = min(anyt) if anyt else None
        e["c_any"] = e["t_any"] // C.REPLAN if anyt else None
        e["mtype"] = "success" if e["success"] else e["type"]
        e["c_event"] = None if e.get("t_event") is None else int(e["t_event"]) // C.REPLAN
    assert n_mis == 0, n_mis
    print(f"[{time.strftime('%H:%M:%S')}] timelines read; n_failed_grasps reproduced for all {len(eps)} episodes",
          flush=True)
    med_succ_T = {}
    for t in {e["task"] for e in eps}:
        v = [e["T"] for e in eps if e["task"] == t and e["success"]]
        med_succ_T[t] = float(np.median(v)) if v else np.nan
    for e in eps:
        e["t_first_frac"] = e["t_first"] / med_succ_T[e["task"]] if e["t_first"] is not None else None
        e["t_first_p_frac"] = e["t_first_p"] / med_succ_T[e["task"]] if e["t_first_p"] is not None else None

    # ---- scores
    for e in eps:
        tce = e["f"]["tce"]
        e["tce"] = tce
        e["tce_rm"] = np.maximum.accumulate(tce)
        e["stac"] = np.cumsum(tce)
        e["cum_tce"] = np.concatenate([[0.0], np.cumsum(tce)])
    bz, bz_skip = band(eps, lambda e: e["task"], "stac")
    pr = prank_series(eps, "stac")
    for e in eps:
        e["z"] = bz[e["key"]]["z"] if e["key"] in bz else np.full(e["n_calls"], np.nan)
        e["prank"] = pr[e["key"]]
    print(f"[{time.strftime('%H:%M:%S')}] band z / percentile done", flush=True)
    P.PROBES = PROBES
    sc, fold_of = P.load_probe_scores()
    for e in eps:
        e["fold"] = fold_of[e["key"]]
        for v in PROBES:
            for s in SEEDS:
                x, meta = sc[(v, s)][e["key"]]
                assert int(meta["label"]) == int(not e["success"]) and len(x) == e["n_calls"] and meta["task_id"] == e["task"]
                e[f"{v}_s{s}"] = x
    del sc
    print(f"[{time.strftime('%H:%M:%S')}] probe scores mapped ({len(PROBES)} variants x {len(SEEDS)} seeds)", flush=True)

    by_task = defaultdict(list)
    for e in eps:
        by_task[e["task"]].append(e)
    B = Boot(eps)
    csv = {}
    md = []

    # ================================================================ A. base rates
    def rate_rows(flag, name):
        rows = []
        for b in SUITES + ["ALL"]:
            E = [e for e in eps if b == "ALL" or e["bench"] == b]
            S = [e for e in E if e["success"]]
            F = [e for e in E if not e["success"]]
            sw = sum(flag(e) for e in S)
            fw = sum(flag(e) for e in F)
            nw = sw + fw
            nn = len(E) - nw
            rows.append([name, b, len(S), len(F), sw, 100 * sw / len(S), fw, 100 * fw / len(F),
                         100 * fw / nw if nw else np.nan, 100 * (len(F) - fw) / nn if nn else np.nan, nw])
        return rows

    a1 = rate_rows(lambda e: e["n_fa"] > 0, "failed grasp attempt")
    a4 = []
    for name, fl in [("failed grasp attempt", lambda e: e["n_fa"] > 0),
                     ("failed grasp attempt, post-grasp re-closures excluded", lambda e: e["n_fa_p"] > 0),
                     ("slip (release after a carry < 10 steps or < 5 cm)", lambda e: e["t_slip"] is not None),
                     ("drop after a transport (release mid-air + fall > 3 cm, not a slip)", lambda e: e["t_drop"] is not None),
                     ("slip or drop", lambda e: e["t_slip"] is not None or e["t_drop"] is not None),
                     ("wrong-object engagement (non-goal object)", lambda e: e["t_wrong_obj"] is not None),
                     ("non-goal fixture engagement", lambda e: e["t_wrong_fix"] is not None),
                     ("wrong object / fixture engaged before any goal-subject contact", lambda e: e["wrong_first"]),
                     ("first anomaly v3 (slip, drop, wrong object / fixture)", lambda e: e["t_first_anomaly"] is not None),
                     ("any of the above incl. failed grasp attempt", lambda e: e["t_any"] is not None)]:
        a4 += rate_rows(fl, name)
    hdrA = ["anomaly", "suite", "successes", "failures", "succ with", "% succ with", "fail with", "% fail with",
            "P(fail given with) %", "P(fail given none) %", "rollouts with"]
    csv["A_base_rates"] = [hdrA] + a4
    # number of failed attempts
    bins = ["0", "1", "2", "3", "4", "5+"]

    def nb(n):
        return bins[min(n, 5)]
    a2 = []
    for defn, nk in (("label definition", "n_fa"), ("post-grasp re-closures excluded", "n_fa_p")):
        for b in SUITES + ["ALL"]:
            for outc in ("success", "failure"):
                E = [e for e in eps if (b == "ALL" or e["bench"] == b) and e["success"] == (outc == "success")]
                c = Counter(nb(e[nk]) for e in E)
                W = [e[nk] for e in E if e[nk] > 0]
                a2.append([defn, b, outc, len(E)] + [c.get(x, 0) for x in bins] +
                          [float(np.mean(W)) if W else np.nan, float(np.median(W)) if W else np.nan])
    csv["A_n_attempts"] = [["definition", "suite", "outcome", "n"] + [f"n_fa={x}" for x in bins] +
                           ["mean n_fa given >=1", "median n_fa given >=1"]] + a2
    a3 = []
    for defn, nk, tk in (("label definition", "n_fa", "t_first"), ("post-grasp re-closures excluded", "n_fa_p", "t_first_p")):
        for b in SUITES + ["ALL"]:
            for outc in ("success", "failure"):
                E = [e for e in eps if (b == "ALL" or e["bench"] == b) and e["success"] == (outc == "success") and e[nk] > 0]
                t = np.array([e[tk] for e in E], float)
                fr = np.array([e[tk + "_frac"] for e in E], float)
                end = np.array([e["n_calls"] - e[tk] // C.REPLAN for e in E], float)
                a3.append([defn, b, outc, len(E)] + list(np.quantile(t, [0.25, 0.5, 0.75])) +
                          list(np.quantile(fr, [0.25, 0.5, 0.75])) + [int((end <= 2).sum())])
    csv["A_first_attempt_time"] = [["definition", "suite", "outcome", "n with >=1 failed attempt", "t_first q25", "t_first median",
                                    "t_first q75", "frac q25", "frac median", "frac q75",
                                    "n with first attempt in the last 2 calls of the episode"]] + a3

    # ================================================================ B. event-conditioned AUROC
    pop = [e for e in eps if e["c0"] is not None]
    pop_p = [e for e in eps if e["c0p"] is not None]
    pop_any = [e for e in eps if e["c_any"] is not None]
    nprobe = {}

    def V_abs(name):
        """score at absolute call c (None for increment)"""
        if name in ("tce", "tce_rm", "stac", "z", "prank"):
            return lambda e, c: e[name][c]
        if name.startswith(tuple(PROBES)):
            return lambda e, c: e[name][c]
        return None

    def V_rel(name, czero="c0", fk="fa_calls"):
        if name == "inc":
            return lambda e, c, k: (e["cum_tce"][c + 1] - e["cum_tce"][e[czero]]) if k >= 0 else np.nan
        if name == "n_further":
            return lambda e, c, k: float(sum(1 for cc in e[fk][1:] if cc <= c)) if k >= 0 else np.nan
        f = V_abs(name)
        return lambda e, c, k: f(e, c)

    def cond_mats(P_, k, name, czero="c0", filt=None, fold=False, fk="fa_calls"):
        vf = V_rel(name, czero, fk)
        mats = {}
        nF = nS = 0
        cells = {}
        P_by = defaultdict(list)
        for e in P_:
            P_by[e["task"]].append(e)
        for t, E in P_by.items():
            F, S = [], []
            for e in E:
                c = e[czero] + k
                if c < 0 or c >= e["n_calls"]:
                    continue
                if filt is not None and not filt(e, c, k):
                    continue
                v = vf(e, c, k)
                if not np.isfinite(v):
                    continue
                (S if e["success"] else F).append((B.inits[t][e["init"]], v, e["fold"], c))
            cells[t] = (F, S)
            if not F or not S:
                continue
            fi = np.array([x[0] for x in F])
            si = np.array([x[0] for x in S])
            fm = (np.array([x[2] for x in F])[:, None] == np.array([x[2] for x in S])[None, :]).astype(float) if fold else None
            M, N = B.mats(t, fi, np.array([x[1] for x in F], float), si, np.array([x[1] for x in S], float), fm)
            if N.sum() == 0:
                continue
            mats[t] = (M, N)
            nF += len(F)
            nS += len(S)
        return mats, nF, nS, cells

    def run_cell(P_, k, name, czero="c0", filt=None, fold=False, fk="fa_calls"):
        """returns point, lo, hi, pairs, ntasks, nF, nS, cells (seed mean for probe base names)"""
        if name in PROBES:
            pts, bs = [], []
            for s in SEEDS:
                mats, nF, nS, cells = cond_mats(P_, k, f"{name}_s{s}", czero, filt, fold, fk)
                p, b, den = B.boot(mats)
                pts.append(p)
                bs.append(b)
            p = float(np.mean(pts))
            b = np.mean(bs, 0)
        else:
            mats, nF, nS, cells = cond_mats(P_, k, name, czero, filt, fold, fk)
            p, b, den = B.boot(mats)
        lo, hi = ci(b)
        return p, lo, hi, int(den), len(mats), nF, nS, cells, set(mats)

    def ref_r2(cells, tasks, name):
        """conditioned failures (at their own call) vs ALL same-task successes running at that call"""
        names = [f"{name}_s{s}" for s in SEEDS] if name in PROBES else [name]
        pts, bs, dens = [], [], []
        for nm in names:
            f = V_abs(nm)
            mats = {}
            for t in tasks:
                F, _ = cells[t]
                S_all = [s for s in by_task[t] if s["success"]]
                Ms = np.zeros((len(B.inits[t]),) * 2)
                Ns = np.zeros_like(Ms)
                for (fi, fv_, ff, c) in F:
                    ss = [s for s in S_all if s["n_calls"] > c]
                    # failure's value recomputed with the absolute score (identical for absolute scores)
                    sv = np.array([f(s, c) for s in ss], float)
                    ok = np.isfinite(sv)
                    if not ok.any():
                        continue
                    si = np.array([B.inits[t][s["init"]] for s in ss])[ok]
                    M, N = B.mats(t, np.array([fi]), np.array([fv_], float), si, sv[ok])
                    Ms += M
                    Ns += N
                if Ns.sum():
                    mats[t] = (Ms, Ns)
            p, b, den = B.boot(mats)
            pts.append(p)
            bs.append(b)
            dens.append(den)
        lo, hi = ci(np.mean(bs, 0))
        return float(np.mean(pts)), lo, hi, int(dens[0])

    def ref_r1(cells, tasks, name):
        """all same-task failures vs all same-task successes at the absolute call c, with each c weighted by the number
        of conditioned rollouts (both outcomes) that sit at c at this offset (weights follow the bootstrap)"""
        names = [f"{name}_s{s}" for s in SEEDS] if name in PROBES else [name]
        pts, bs, dens = [], [], []
        for nm in names:
            f = V_abs(nm)
            num = den = 0.0
            nb_ = np.zeros(NBOOT)
            db_ = np.zeros(NBOOT)
            for t in tasks:
                F, S = cells[t]
                n = len(B.inits[t])
                calls = sorted({x[3] for x in F + S})
                cidx = {c: j for j, c in enumerate(calls)}
                Emat = np.zeros((n, len(calls)))
                for x in F + S:
                    Emat[x[0], cidx[x[3]]] += 1
                W = B.W[t]
                mult_b = W @ Emat
                mult = Emat.sum(0)
                for c in calls:
                    Fa = [e for e in by_task[t] if not e["success"] and e["n_calls"] > c]
                    Sa = [e for e in by_task[t] if e["success"] and e["n_calls"] > c]
                    fv = np.array([f(e, c) for e in Fa], float)
                    sv = np.array([f(e, c) for e in Sa], float)
                    okf, oks = np.isfinite(fv), np.isfinite(sv)
                    if not okf.any() or not oks.any():
                        continue
                    M, N = B.mats(t, np.array([B.inits[t][e["init"]] for e in Fa])[okf], fv[okf],
                                  np.array([B.inits[t][e["init"]] for e in Sa])[oks], sv[oks])
                    j = cidx[c]
                    num += mult[j] * M.sum()
                    den += mult[j] * N.sum()
                    nb_ += mult_b[:, j] * ((W @ M) * W).sum(1)
                    db_ += mult_b[:, j] * ((W @ N) * W).sum(1)
            pts.append(num / den if den else np.nan)
            with np.errstate(all="ignore"):
                bs.append(nb_ / db_)
            dens.append(den)
        lo, hi = ci(np.mean(bs, 0))
        return float(np.mean(pts)), lo, hi, dens[0]

    def pooled(P_, k, name, czero="c0", filt=None):
        """cross-task pairs (failure of any task vs success of any task) for task-standardised scores"""
        mats, nF, nS, cells = cond_mats(P_, k, name, czero, filt)
        F = [(t, x) for t, (Fs, Ss) in cells.items() for x in Fs]
        S = [(t, x) for t, (Fs, Ss) in cells.items() for x in Ss]
        if not F or not S:
            return [np.nan] * 4
        units = sorted({(t, x[0]) for t, x in F + S})
        ui = {u: j for j, u in enumerate(units)}
        fi = np.array([ui[(t, x[0])] for t, x in F])
        si = np.array([ui[(t, x[0])] for t, x in S])
        fv = np.array([x[1] for t, x in F])
        sv = np.array([x[1] for t, x in S])
        d = fv[:, None] - sv[None, :]
        G = (d > TOL) + 0.5 * (np.abs(d) <= TOL)
        n = len(units)
        M = np.zeros((n, n))
        N = np.zeros((n, n))
        np.add.at(M, (fi[:, None], si[None, :]), G)
        np.add.at(N, (fi[:, None], si[None, :]), 1.0)
        p, b, den = B.boot_pooled(units, M, N)
        lo, hi = ci(b)
        return p, lo, hi, int(den)

    SC_B = [("tce", "(i) per-call tce"), ("tce_rm", "(i') running max of tce (T4/T6 score-so-far of tce)"),
            ("stac", "(ii) cumulative STAC-Single"), ("inc", "(iii) STAC-Single increment since time zero"),
            ("z", "(iv) band z of STAC-Single (Table E statistic, in-sample, task)"),
            ("prank", "(iv') percentile of STAC-Single among same-task successes running")] + \
           [(v, f"(v) {PROBE_NAME[v]} per-call output, seed mean") for v in PROBES]
    rowsB = []
    hdrB = ["population", "score", "pairing", "k", "auroc_x100", "ci_lo", "ci_hi", "pairs", "tasks", "n_fail", "n_succ"]
    refs = []
    for name, lab in SC_B:
        for k in KS:
            if name == "inc" and k < 0:
                continue
            p, lo, hi, den, nt, nF, nS, cells, tasks = run_cell(pop, k, name)
            rowsB.append(["first_failed_grasp", name, "task", k, 100 * p, 100 * lo, 100 * hi, den, nt, nF, nS])
            if name in ("stac", "z", "inc") or name in PROBES:
                pf = run_cell(pop, k, name, fold=True)
                rowsB.append(["first_failed_grasp", name, "task+fold", k, 100 * pf[0], 100 * pf[1], 100 * pf[2],
                              pf[3], pf[4], pf[5], pf[6]])
            if name != "inc":
                r1 = ref_r1(cells, tasks, name)
                r2 = ref_r2(cells, tasks, name)
                refs.append(["first_failed_grasp", name, k, "R1 all failures vs all successes, matched absolute call",
                             100 * r1[0], 100 * r1[1], 100 * r1[2], r1[3], len(tasks)])
                refs.append(["first_failed_grasp", name, k, "R2 conditioned failures vs all successes, same absolute call",
                             100 * r2[0], 100 * r2[1], 100 * r2[2], r2[3], len(tasks)])
            if name in ("z", "prank"):
                pp = pooled(pop, k, name)
                rowsB.append(["first_failed_grasp", name, "pooled across tasks", k, 100 * pp[0], 100 * pp[1],
                              100 * pp[2], pp[3], "-", nF, nS])
        print(f"[{time.strftime('%H:%M:%S')}] B {name} done", flush=True)
    # sensitivity population: first failed attempt that is not a post-grasp re-closure
    for name, lab in SC_B:
        for k in KS:
            if name == "inc" and k < 0:
                continue
            p, lo, hi, den, nt, nF, nS, cells, tasks = run_cell(pop_p, k, name, czero="c0p", fk="fa_calls_p")
            rowsB.append(["first_failed_grasp_excl_post_grasp", name, "task", k, 100 * p, 100 * lo, 100 * hi, den,
                          nt, nF, nS])
            if name != "inc":
                r1 = ref_r1(cells, tasks, name)
                r2 = ref_r2(cells, tasks, name)
                refs.append(["first_failed_grasp_excl_post_grasp", name, k,
                             "R1 all failures vs all successes, matched absolute call", 100 * r1[0], 100 * r1[1],
                             100 * r1[2], r1[3], len(tasks)])
                refs.append(["first_failed_grasp_excl_post_grasp", name, k,
                             "R2 conditioned failures vs all successes, same absolute call", 100 * r2[0], 100 * r2[1],
                             100 * r2[2], r2[3], len(tasks)])
    # secondary population: first anomaly of any kind
    for name in ("tce", "stac", "inc", "z"):
        for k in KS:
            if name == "inc" and k < 0:
                continue
            p, lo, hi, den, nt, nF, nS, cells, tasks = run_cell(pop_any, k, name, czero="c_any")
            rowsB.append(["first_anomaly_any", name, "task", k, 100 * p, 100 * lo, 100 * hi, den, nt, nF, nS])
    csv["B_auroc"] = [hdrB] + rowsB
    csv["B_reference"] = [["population", "score", "k", "reference", "auroc_x100", "ci_lo", "ci_hi", "pairs (R1: weighted)",
                           "tasks"]] + refs
    print(f"[{time.strftime('%H:%M:%S')}] B done", flush=True)

    # ================================================================ C. trivial explanations
    rowsC = []
    for pname, P_, cz, fk, nk, tk in (("label definition", pop, "c0", "fa_calls", "n_fa", "t_first"),
                                      ("post-grasp re-closures excluded", pop_p, "c0p", "fa_calls_p", "n_fa_p",
                                       "t_first_p")):
        for k in [k for k in KS if k >= 0]:
            p = run_cell(P_, k, "n_further", czero=cz, fk=fk)
            rowsC.append([pname, "C1 number of further failed attempts in calls c0..c0+k", "all", k,
                          *[100 * x for x in p[:3]], *p[3:7]])
            for name in ("inc", "z", "tce"):
                p = run_cell(P_, k, name, czero=cz, fk=fk, filt=lambda e, c, k, nk=nk: e[nk] == 1)
                rowsC.append([pname, f"C1b {name}, given exactly one failed attempt in the episode", "n_fa == 1", k,
                              *[100 * x for x in p[:3]], *p[3:7]])
                p = run_cell(P_, k, name, czero=cz, fk=fk, filt=lambda e, c, k, fk=fk: all(cc > c for cc in e[fk][1:]))
                rowsC.append([pname, f"C1c {name}, given no further failed attempt up to call c0+k", "no further attempt yet",
                              k, *[100 * x for x in p[:3]], *p[3:7]])
        # C2 timing of the first attempt (k-independent; all rollouts of the population)
        mats = {}
        nF = nS = 0
        P_by = defaultdict(list)
        for e in P_:
            P_by[e["task"]].append(e)
        for t, E in P_by.items():
            F = [e for e in E if not e["success"]]
            S = [e for e in E if e["success"]]
            if not F or not S:
                continue
            mats[t] = B.mats(t, np.array([B.inits[t][e["init"]] for e in F]), np.array([e[tk] for e in F], float),
                             np.array([B.inits[t][e["init"]] for e in S]), np.array([e[tk] for e in S], float))
            nF += len(F)
            nS += len(S)
        p, b, den = B.boot(mats)
        lo, hi = ci(b)
        rowsC.append([pname, "C2 env step of the first failed attempt (later = failure)", "all", "-", 100 * p, 100 * lo,
                      100 * hi, int(den), len(mats), nF, nS])
        # pooled across tasks: fraction of the task's median success duration
        units = sorted({(e["task"], B.inits[e["task"]][e["init"]]) for e in P_})
        ui = {u: j for j, u in enumerate(units)}
        F = [e for e in P_ if not e["success"]]
        S = [e for e in P_ if e["success"]]
        fv = np.array([e[tk + "_frac"] for e in F])
        sv = np.array([e[tk + "_frac"] for e in S])
        d = fv[:, None] - sv[None, :]
        G = (d > TOL) + 0.5 * (np.abs(d) <= TOL)
        n = len(units)
        M = np.zeros((n, n))
        N = np.zeros((n, n))
        fi = np.array([ui[(e["task"], B.inits[e["task"]][e["init"]])] for e in F])
        si = np.array([ui[(e["task"], B.inits[e["task"]][e["init"]])] for e in S])
        np.add.at(M, (fi[:, None], si[None, :]), G)
        np.add.at(N, (fi[:, None], si[None, :]), 1.0)
        p, b, den = B.boot_pooled(units, M, N)
        lo, hi = ci(b)
        rowsC.append([pname, "C2 first failed attempt / task median success duration, pooled across tasks", "all", "-",
                      100 * p, 100 * lo, 100 * hi, int(den), "-", len(F), len(S)])
    csv["C_trivial"] = [["definition", "check", "subset", "k", "auroc_x100", "ci_lo", "ci_hi", "pairs", "tasks", "n_fail",
                         "n_succ"]] + rowsC
    print(f"[{time.strftime('%H:%M:%S')}] C done", flush=True)

    # ================================================================ D. Table E restated
    clk = clocks(eps)
    variants = {}
    al_in, sk_in = band(eps, lambda e: e["task"], "stac")
    al_fd, sk_fd = band(eps, lambda e: (e["task"], e["fold"]), "stac")
    variants["in-sample (task references; Table E)"] = (al_in, sk_in, lambda e: e["task"])
    variants["test-fold (task AND test-fold references)"] = (al_fd, sk_fd, lambda e: (e["task"], e["fold"]))
    rng = np.random.default_rng(1)
    rowsD, rowsDS, rowsDX = [], [], []
    for vname, (al, sk, gk) in variants.items():
        Fev = [e for e in eps if not e["success"] and e["c_event"] is not None]
        Fin = [e for e in Fev if e["key"] in al]
        sk_keys = {k_ for _, _, ks in sk for k_ in ks}
        rowsDX.append([vname, "failures", sum(not e["success"] for e in eps)])
        noev = Counter(e["type"] for e in eps if not e["success"] and e["c_event"] is None)
        for t_, n_ in sorted(noev.items()):
            rowsDX.append([vname, f"excluded: no t_event, type {t_}", n_])
        skc = Counter(e["type"] for e in Fev if e["key"] in sk_keys)
        for t_, n_ in sorted(skc.items()):
            rowsDX.append([vname, f"excluded: t_event but group with < {BAND_MIN_SUCC} successes, type {t_}", n_])
        rowsDX.append([vname, f"skipped groups (< {BAND_MIN_SUCC} successes)", "; ".join(
            f"{C.task_short(g if isinstance(g, str) else g[0])[:45]}{'' if isinstance(g, str) else ' ' + g[1]} ({ns} succ)"
            for g, ns, _ in sk)])
        rowsDX.append([vname, "entering", len(Fin)])
        succ_by_g = defaultdict(list)
        for e in eps:
            if e["success"] and e["key"] in al:
                succ_by_g[gk(e)].append(al[e["key"]]["t_alarm"])
        for subset, FF in [("all failures with a t_event", Fin),
                           ("of which with >= 1 failed grasp attempt", [e for e in Fin if e["n_fa"] > 0]),
                           ("grasp_fail", [e for e in Fin if e["type"] == "grasp_fail"])]:
            n = len(FF)
            a_ = b_ = c_late = c_never = 0
            obs, ch = [], []
            for e in FF:
                ta, cc, ce = al[e["key"]]["t_alarm"], clk[e["key"]], e["c_event"]
                if ta is None:
                    c_never += 1
                elif ta >= cc:
                    c_late += 1
                elif ta < ce:
                    a_ += 1
                else:
                    b_ += 1
                obs.append(float(ta is not None and ta <= ce - 1))
                ch.append(np.mean([x is not None and x <= ce - 1 for x in succ_by_g[gk(e)]]))
            obs, ch = np.array(obs), np.array(ch)
            dif = obs - ch
            bo = [dif[rng.integers(0, n, n)].mean() for _ in range(NBOOT)]
            lo, hi = np.quantile(bo, [0.025, 0.975])
            rowsD.append([vname, subset, n, 100 * a_ / n, 100 * obs.mean(), 100 * ch.mean(), 100 * dif.mean(), 100 * lo,
                          100 * hi, 100 * b_ / n, 100 * (c_late + c_never) / n, 100 * c_late / n, 100 * c_never / n,
                          a_, b_, c_late, c_never])
        # successes
        Sx = [e for e in eps if e["success"] and e["key"] in al]
        for subset, SS in [("all successes", Sx), ("with >= 1 failed grasp attempt", [e for e in Sx if e["n_fa"] > 0]),
                           ("without a failed grasp attempt", [e for e in Sx if e["n_fa"] == 0]),
                           ("with >= 1 failed attempt, post-grasp re-closures excluded", [e for e in Sx if e["n_fa_p"] > 0]),
                           ("without such an attempt (post-grasp re-closures excluded)", [e for e in Sx if e["n_fa_p"] == 0])]:
            n = len(SS)
            alr = [al[e["key"]]["t_alarm"] is not None for e in SS]
            tim = [e["n_calls"] > clk[e["key"]] for e in SS]
            uni = [x or y for x, y in zip(alr, tim)]
            rowsDS.append([vname, "success", subset, n, sum(alr), 100 * np.mean(alr), 100 * np.mean(tim), 100 * np.mean(uni)])
        # alarm after the first failed attempt: failures vs successes with >= 1 failed attempt
        for dn, nk, cz in (("", "n_fa", "c0"), (" [post-grasp re-closures excluded]", "n_fa_p", "c0p")):
          for outc in ("success", "failure"):
            PP = [e for e in eps if e["key"] in al and e[nk] > 0 and e["success"] == (outc == "success")]
            n = len(PP)
            before = sum(1 for e in PP if al[e["key"]]["t_alarm"] is not None and al[e["key"]]["t_alarm"] < e[cz])
            after = sum(1 for e in PP if al[e["key"]]["t_alarm"] is not None and al[e["key"]]["t_alarm"] >= e[cz])
            after_bc = sum(1 for e in PP if al[e["key"]]["t_alarm"] is not None and e[cz] <= al[e["key"]]["t_alarm"] < clk[e["key"]])
            rowsDS.append([vname, outc, ">= 1 failed attempt" + dn + ": first band alarm before c0 / at or after c0 / at or "
                           "after c0 and before the timer", n, f"{before} / {after} / {after_bc}",
                           f"{100 * before / n:.1f} / {100 * after / n:.1f} / {100 * after_bc / n:.1f}", "", ""])
    csv["D_timing"] = [["variant", "failures", "n", "pct_before_event_and_timer", "pct_alarm_le_event_call_minus_1 (T6c observed)",
                        "chance_pct", "excess_pp", "excess_ci_lo", "excess_ci_hi", "pct_event_to_timer",
                        "pct_not_before_timer", "pct_alarm_at_or_after_timer", "pct_never_alarmed", "n_before",
                        "n_event_to_timer", "n_at_or_after_timer", "n_never"]] + rowsD
    csv["D_successes"] = [["variant", "outcome", "subset", "n", "n alarmed (band, any call)", "% alarmed (band)",
                           "% still running at the timer call", "% band OR timer"]] + rowsDS
    csv["D_exclusions"] = [["variant", "item", "count"]] + rowsDX
    # population file
    csv["population"] = [["key", "task", "bench", "init", "seed", "success", "type", "n_calls", "n_fa", "t_first",
                          "c0", "t_first_frac", "fa_calls", "fa_run_also_successful_grasp_of_other_subject"]] + [
        [e["key"], e["task"], e["bench"], e["init"], e["seed"], int(e["success"]), e["type"], e["n_calls"], e["n_fa"],
         e["t_first"], e["c0"], f"{e['t_first_frac']:.4f}", " ".join(map(str, e["fa_calls"])), e["fa_cross"]] for e in pop]
    for name, rows in csv.items():
        with open(OUT / f"event_conditioned_{name}.csv", "w") as fh:
            for r in rows:
                fh.write(",".join(f"{x:.4f}" if isinstance(x, (float, np.floating)) else str(x).replace(",", ";")
                                  for x in r) + "\n")
    import pickle
    (RUN / "scratch" / "v2").mkdir(parents=True, exist_ok=True)
    with open(RUN / "scratch" / "v2" / "results.pkl", "wb") as fh:
        pickle.dump(dict(csv=csv, fa_cross_eps=fa_cross_eps, n_pop=len(pop), n_pop_p=len(pop_p), n_pop_any=len(pop_any),
                         bz_skip=[(g, n, len(k)) for g, n, k in bz_skip], med_succ_T=med_succ_T), fh)
    print(f"[{time.strftime('%H:%M:%S')}] csv written ({time.time() - t0:.0f}s); fa_cross episodes {fa_cross_eps}",
          flush=True)
    write_md()


# ================================================================================================ report
def fm(x, d=1):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    return "-" if not np.isfinite(x) else f"{x:.{d}f}"


def table(rows, header):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def write_md():
    import pickle
    info = pickle.load(open(RUN / "scratch" / "v2" / "results.pkl", "rb"))
    csv = info["csv"]
    B_ = csv["B_auroc"][1:]
    R_ = csv["B_reference"][1:]
    C_ = csv["C_trivial"][1:]
    POPN = {"first_failed_grasp": "label definition", "first_failed_grasp_excl_post_grasp": "post-grasp re-closures excluded",
            "first_anomaly_any": "first anomaly of any kind"}
    SCN = {"tce": "(i) tce, per call", "tce_rm": "(i') tce running max", "stac": "(ii) STAC-Single cumulative",
           "inc": "(iii) STAC-Single increment since c0", "z": "(iv) band z (Table E statistic)",
           "prank": "(iv') percentile among same-task successes", "full": "(v) ActProbe full",
           "feat_only": "(v) ActProbe action-only", "safe_mlp": "(v) SAFE-MLP", "safe_lstm": "(v) SAFE-LSTM"}

    def b(pop, sc_, pairing, k):
        for r in B_:
            if r[0] == pop and r[1] == sc_ and r[2] == pairing and str(r[3]) == str(k):
                return r
        return None

    def cellB(r):
        return "-" if r is None else f"{fm(r[4])} [{fm(r[5])}, {fm(r[6])}]"

    def refr(pop, sc_, k, which):
        for r in R_:
            if r[0] == pop and r[1] == sc_ and str(r[2]) == str(k) and r[3].startswith(which):
                return r
        return None

    def bt(pop, pairing, scores):
        rows = []
        for sc_ in scores:
            rows.append([SCN[sc_]] + [cellB(b(pop, sc_, pairing, k)) for k in KS])
        return table(rows, ["score"] + [f"k={k:+d}" for k in KS])

    def counts(pop, pairing, scores):
        rows = []
        for sc_ in scores:
            rows.append([SCN[sc_]] + [("-" if b(pop, sc_, pairing, k) is None else
                                       "{} / {} / {} / {}".format(*b(pop, sc_, pairing, k)[7:11])) for k in KS])
        return table(rows, ["pairs / tasks / failures / successes"] + [f"k={k:+d}" for k in KS])

    ALLS = ["tce", "tce_rm", "stac", "inc", "z", "prank", "full", "feat_only", "safe_mlp", "safe_lstm"]
    md = []
    md.append("# Event-conditioned discrimination: after a first failed grasp attempt, does the score tell eventual "
              "failure from recovery?\n")
    md.append(f"Built {time.strftime('%Y-%m-%d %H:%M')} by `scripts/own_event_conditioned.py` (CPU only; `source env.sh; "
              "CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 nice -n 10 python scripts/own_event_conditioned.py`, about 1 min). "
              "Inputs (read-only): labels_v3.jsonl, task_stats_v3.json, timeline_v3/, types_v2/features.npz (per-call tce), "
              "probe per-call outputs of the F-audit all40 SEEN folds (audit/runs/all40/seen_k/<variant>/seed<s>/scores.npz; "
              "every episode is a test episode of exactly one fold per seed, so every probe score used here is held out). "
              "Nothing was trained or re-fitted. Campaign 1: 4,000 episodes, 722 failures, 40 tasks x 50 initial states x 2 "
              "noise seeds. CSV files: `results/own/event_conditioned_*.csv` (one per table; "
              "`event_conditioned_population.csv` lists the conditioned rollouts).\n")
    md.append("## Definitions\n")
    md.append(
        "* **Failed grasp attempt (label definition)** = labeller v3 (`src/apdata/events.py`, label_core): a close-command run "
        "(gripper action > 0, gaps <= 2 steps closed) that starts with the end effector within R_near of a placement subject "
        "(R_near = 1.2 x the largest distance of a successful close in the task's successes, clipped to [5, 15] cm) or touches "
        "it, and starts no carry of that subject. Recomputed from `timeline_v3/*/grasp_attempts` + `task_stats_v3.json`; it "
        "reproduces `n_failed_grasps` of labels_v3 for all 4,000 episodes (check in the script). A close run that is a failed "
        "attempt on two subjects counts once. t_first = t_closed of the earliest such run (step at which the fingers stop "
        "closing; this is t_event of grasp_fail failures when the first failed attempt is on the focus subject).\n"
        "* **Post-grasp re-closures excluded (sensitivity definition, added here)**: the label definition also counts a "
        "close command issued right after the gripper opens to release an object that is being placed (example: "
        "`nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket|seed0|init3`, successful grasp run 50-132, "
        "'placed' release at 138, a 'failed attempt' at 140, success at 141). Of the 326 successes with a failed attempt, "
        f"69 have their first one in the last 2 calls of the episode. The sensitivity definition drops a failed run on "
        "subject s if (a) the same close run starts a carry of any subject ({fa_cross} episodes have such a run), or "
        "(b) a successful grasp of s started earlier and the last release of s before the run was not a slip or drop "
        "(re-grasps after a slip / drop are kept). Uses only the past of the run (release kinds look up to 30 steps "
        "ahead, as in the labeller).\n".replace("{fa_cross}", str(info["fa_cross_eps"])) +
        "* **Time zero** c0 = t_first // 10: the policy call whose 10 executed steps contain t_first (call c covers env "
        "steps 10c..10c+9; its chunk and every score at c are computed at step 10c, i.e. up to 9 steps before t_first at "
        "k = 0). Offset k = call c0 + k. A rollout enters at k only if 0 <= c0 + k < n_calls (still running; failures run "
        "to the step limit, successes stop at success). The same rule is applied to successes and failures.\n"
        "* **AUROC** (x100) = P(score of the eventual failure > score of the eventual success) + 0.5 P(tie, |diff| <= 1e-6) "
        "over pairs from the SAME task (pair counts summed over tasks, as T4 of failure_types.md). Both rollouts are taken "
        "at their own call c0 + k, i.e. at the same time relative to their own first failed attempt, generally at "
        "different absolute calls. **Interval** = 2.5 / 97.5 % percentiles of 2,000 bootstrap draws that resample the 50 "
        "initial states of each task with replacement (both noise seeds of an initial state stay together, and a "
        "drawn initial state brings all its rollouts, failure and success); the same draws for every cell. Probes: "
        "AUROC averaged over the 3 training seeds (point and every bootstrap draw).\n"
        "* **Scores**: (i) tce(c) = mean squared difference between the overlapping parts of the executed chunks of calls "
        "c-1 and c (tce(0) = 0); (i') running max of tce (the score-so-far T4/T6 use for tce); (ii) STAC-Single(c) = "
        "sum_{j<=c} tce(j); (iii) increment = sum_{j=c0}^{c0+k} tce(j) (k >= 0 only); (iv) band z(c) = (STAC(c) - "
        "mean_ref(c)) / sd_ref(c), ref = same-task successes still running at c without both rollouts of the own initial "
        "state, >= 5 references (else undefined; the task with 5 successes is undefined throughout) - the per-call "
        "statistic thresholded in Table E (in-sample, task references); (iv') percentile rank of STAC(c) in the same "
        "reference set (T5 statistic, leave-own-initial-state-out); (v) the probes' raw per-call outputs (SAFE-MLP's "
        "output is cumulative by construction).\n"
        "* **Pairings**: `task` (main); `task+fold` = also same test fold (probe scores of different folds come from "
        "different models; twins share a fold); `pooled` (z and percentile only, which are already standardised per "
        "task and call) = failures and successes of all tasks compared with each other.\n"
        "* **References (no conditioning)**: R1 = all failures vs all successes of the task, both at the SAME absolute "
        "call c, with every call c weighted by the number of conditioned rollouts (both outcomes) that sit at c at this "
        "offset (so R1 looks at the same calls as the conditioned cell; weights follow the bootstrap); restricted to the "
        "tasks of the conditioned cell. R2 = the conditioned failures (at their call c0 + k) vs ALL successes of the "
        "task still running at that same absolute call (conditioning on the failure side only). There is no reference "
        "for (iii), which needs a time zero.\n")

    # ---------------- A
    md.append("## A. Base rates\n")
    A_ = csv["A_base_rates"]
    hdr = A_[0]
    rowsA = [[r[0], r[1], r[2], r[3], f"{r[4]} ({fm(r[5])} %)", f"{r[6]} ({fm(r[7])} %)", fm(r[8]), fm(r[9])]
             for r in A_[1:] if r[0].startswith("failed grasp attempt")]
    md.append("### A1. Failed grasp attempts per suite\n")
    md.append(table(rowsA, ["definition", "suite", "successes", "failures", "successes with >= 1", "failures with >= 1",
                            "P(failure given >= 1) %", "P(failure given none) %"]))
    md.append("\n### A2. Number of failed attempts (distinct close runs), all suites\n")
    A2 = csv["A_n_attempts"]
    md.append(table([r[:4] + r[4:10] + [fm(r[10], 2), fm(r[11], 1)] for r in A2[1:] if r[1] == "ALL"], A2[0]))
    md.append("Per suite: event_conditioned_A_n_attempts.csv.\n")
    md.append("\n### A3. Time of the first failed attempt (rollouts with >= 1)\n")
    A3 = csv["A_first_attempt_time"]
    md.append(table([r[:4] + [f"{fm(r[5], 0)} [{fm(r[4], 0)}, {fm(r[6], 0)}]", f"{fm(r[8], 2)} [{fm(r[7], 2)}, {fm(r[9], 2)}]",
                            r[10]] for r in A3[1:]],
                    ["definition", "suite", "outcome", "n", "env step: median [q25, q75]",
                     "/ task median success length: median [q25, q75]", "first attempt in the last 2 calls"]))
    md.append("\n### A4. Other recoverable anomalies (all suites; per suite in event_conditioned_A_base_rates.csv)\n")
    md.append("From `timeline_v3`: releases of goal subjects with kind (placed / set_down / dropped) and slip flag, "
              "non-goal object engagements (two-finger contact, push > 5 cm or lift), non-goal fixture engagements, first "
              "contact with each subject. The labels file itself carries t_first_anomaly for failures only; it is "
              "recomputed here for successes with the same rule (reproduces labels_v3 for all 722 failures). "
              "'Re-grasped after a slip' cannot be separated from 'slipped' with the label files except through the "
              "outcome (every slip in a success that needs the object was followed by a re-grasp).\n\n")
    md.append(table([[r[0], f"{r[4]} ({fm(r[5])} %)", f"{r[6]} ({fm(r[7])} %)", fm(r[8]), fm(r[9])]
                     for r in A_[1:] if r[1] == "ALL"],
                    ["anomaly", "successes with (of 3278)", "failures with (of 722)", "P(failure given with) %",
                     "P(failure given none) %"]))

    # ---------------- B
    md.append("\n## B. Event-conditioned discrimination (eventual failure vs eventual success, same task)\n")
    md.append("### B1. Label definition of the failed attempt; task pairing; AUROC x100 [95 % bootstrap interval]\n")
    md.append(bt("first_failed_grasp", "task", ALLS))
    md.append("\nCounts (pairs / tasks contributing / failures / successes entering):\n\n")
    md.append(counts("first_failed_grasp", "task", ["stac", "z"]))
    md.append("Rows (i), (i'), (ii), (iii), (v) have the counts of the stac row, (iv') those of the z row.\n")
    md.append("\n### B2. Post-grasp re-closures excluded; task pairing\n")
    md.append(bt("first_failed_grasp_excl_post_grasp", "task", ALLS))
    md.append("\n")
    md.append(counts("first_failed_grasp_excl_post_grasp", "task", ["stac", "z"]))
    md.append("\n### B3. References without conditioning on the success side (same calls)\n")
    rows = []
    for pop in ("first_failed_grasp", "first_failed_grasp_excl_post_grasp"):
        for sc_ in [x for x in ALLS if x != "inc"]:
            for which in ("R1", "R2"):
                rr = [refr(pop, sc_, k, which) for k in KS]
                rows.append([POPN[pop], SCN[sc_], which] + ["-" if r is None else f"{fm(r[4])} [{fm(r[5])}, {fm(r[6])}]"
                                                             for r in rr])
    md.append(table(rows, ["definition", "score", "reference"] + [f"k={k:+d}" for k in KS]))
    rr = [refr("first_failed_grasp", "stac", k, "R2") for k in KS]
    md.append("\nR2 pairs (stac, label definition): " + ", ".join(f"k={k:+d}: {r[7]}" for k, r in zip(KS, rr)) +
              ". R1 compares ~0.5-1.1 M weighted pairs per cell (csv).\n")
    md.append("\n### B4. Task AND test-fold pairing (label definition)\n")
    md.append(bt("first_failed_grasp", "task+fold", ["stac", "inc", "z", "full", "feat_only", "safe_mlp", "safe_lstm"]))
    md.append("\n")
    md.append(counts("first_failed_grasp", "task+fold", ["stac", "z"]))
    md.append("\n### B5. Pooled across tasks (task-standardised scores; label definition)\n")
    md.append(bt("first_failed_grasp", "pooled across tasks", ["z", "prank"]))
    md.append("\n### B6. Secondary population: first anomaly of any kind (failed attempt by the label definition, slip, "
              "drop, wrong object / fixture); time zero = its call\n")
    md.append(bt("first_anomaly_any", "task", ["tce", "stac", "inc", "z"]))
    md.append("\n")
    md.append(counts("first_anomaly_any", "task", ["stac", "z"]))

    # ---------------- C
    md.append("\n## C. Trivial explanations\n")
    md.append("C1 = number of further failed attempts (the first excluded) whose t_closed falls in calls c0..c0+k, used "
              "as a score (an oracle from the simulator state); C1b = the score restricted to rollouts with exactly one "
              "failed attempt in the whole episode (conditions on the future; as requested); C1c = restricted to rollouts "
              "without a further failed attempt up to call c0+k (causal version of C1b); C2 = the env step of the first "
              "failed attempt itself as a score (within task), and its fraction of the task's median success length "
              "pooled across tasks.\n\n")
    ks0 = [k for k in KS if k >= 0]
    rows = []
    for defn in ("label definition", "post-grasp re-closures excluded"):
        checks = []
        for r in C_:
            if r[0] == defn and r[1] not in checks and not r[1].startswith("C2"):
                checks.append(r[1])
        for ch in checks:
            cells = []
            for k in ks0:
                r = next((x for x in C_ if x[0] == defn and x[1] == ch and str(x[3]) == str(k)), None)
                cells.append("-" if r is None else f"{fm(r[4])} [{fm(r[5])}, {fm(r[6])}] ({r[7]}/{r[9]}/{r[10]})")
            rows.append([defn, ch] + cells)
    md.append(table(rows, ["definition", "check"] + [f"k={k:+d}" for k in ks0]))
    md.append("Cell = AUROC x100 [interval] (pairs / failures / successes).\n\n")
    md.append(table([[r[0], r[1], f"{fm(r[4])} [{fm(r[5])}, {fm(r[6])}]", r[7], r[8], r[9], r[10]] for r in C_
                     if r[1].startswith("C2")], ["definition", "check", "AUROC x100 [interval]", "pairs", "tasks",
                                                 "failures", "successes"]))

    # ---------------- D
    md.append("\n## D. Table E restated, in-sample and out of sample\n")
    md.append(
        "Band rule (owntypes_analysis.band_alarms; reimplemented here and checked against the published numbers): per "
        "reference group, z(c) as in B (iv) on STAC-Single; m = max_c z(c); tau = 90th percentile of m over the group's "
        "successes (leave-own-initial-state-out for a success, all successes for a failure); alarm = first call with "
        "z(c) > tau; groups with < 10 successes are left out. Timer = per TASK the 90th percentile of success lengths in "
        "calls, rounded up (leave-own-initial-state-out for successes); it fires at that call if the episode still runs. "
        "Failure categories (failures with a t_event, event call c_e = t_event // 10, timer call c_t): before the event = "
        "alarm < c_e and < c_t; event..timer = c_e <= alarm < c_t; not before the timer = alarm >= c_t (split: alarm at "
        "or after the timer / never alarmed). Chance (T6c) = per failure the share of its group's successes that alarm "
        "at a call <= c_e - 1, averaged; observed = share of failures alarmed at <= c_e - 1; excess = observed - chance, "
        "bootstrap over failures (2,000 draws, seed 1; the published intervals used seed 0 and a different draw order, "
        "so the interval ends can differ in the first decimal). **In-sample** = groups are tasks (Table E, "
        "failure_types.md T6); **test-fold** = groups are (task, test fold) as in failure_types_probes.md P-T6 "
        "(only successes of the same fold serve as reference; STAC-Single has no fitted parameters, so this variant "
        "changes only the reference set and the threshold).\n\n")
    D1 = csv["D_timing"][1:]
    md.append(table([[r[0], r[1], r[2], f"{fm(r[3])} ({r[13]})", f"{fm(r[4])} / {fm(r[5])} / {fm(r[6], 1)} "
                      f"[{fm(r[7])}, {fm(r[8])}]", f"{fm(r[9])} ({r[14]})", f"{fm(r[10])}",
                      f"{fm(r[11])} ({r[15]})", f"{fm(r[12])} ({r[16]})"] for r in D1],
                    ["variant", "failures", "n", "% before event (n)", "observed / chance / excess [CI] (alarm <= c_e - 1)",
                     "% event..timer (n)", "% not before timer", "of which alarm at/after timer % (n)",
                     "of which never alarmed % (n)"]))
    md.append("\nExcluded failures (722 -> entering):\n\n")
    DX = csv["D_exclusions"][1:]
    md.append(table([[r[0], r[1], r[2]] for r in DX], ["variant", "item", "count"]))
    md.append("\nSuccesses alarmed by the same rule (any call), and the timer:\n\n")
    DS = csv["D_successes"][1:]
    md.append(table([[r[0], r[1], r[2], r[3], r[4], fm(r[5]) if r[5] != "" else "", fm(r[6]) if r[6] != "" else "",
                      fm(r[7]) if r[7] != "" else ""] for r in DS],
                    ["variant", "outcome", "subset", "n", "n alarmed", "% alarmed (band)", "% running at timer",
                     "% band OR timer"]))
    md.append("\nFor the last rows of each variant the cells are counts and % of the subset: first band alarm before c0 / "
              "at or after c0 / at or after c0 and before the timer (c0 = call of the first failed attempt).\n")
    md.append(READING(info, b, refr, C_, D1, DS, csv))
    C.atomic_write_text(OUT / "event_conditioned.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] event_conditioned.md written", flush=True)


def READING(info, b, refr, C_, D1, DS, csv):
    """plain reading; every number is looked up from the tables above"""
    L = "first_failed_grasp"
    P_ = "first_failed_grasp_excl_post_grasp"

    def v(pop, sc_, k, pairing="task"):
        r = b(pop, sc_, pairing, k)
        return f"{fm(r[4])} [{fm(r[5])}, {fm(r[6])}]"

    def pt(pop, sc_, k, pairing="task"):
        return fm(b(pop, sc_, pairing, k)[4])

    def rf(pop, sc_, k, w):
        return fm(refr(pop, sc_, k, w)[4])

    def rng_(pop, scs, ks, pairing="task"):
        x = [float(b(pop, s_, pairing, k)[4]) for s_ in scs for k in ks if b(pop, s_, pairing, k) is not None]
        return f"{min(x):.0f}-{max(x):.0f}"

    def rrng(pop, scs, ks, w):
        x = [float(refr(pop, s_, k, w)[4]) for s_ in scs for k in ks]
        return f"{min(x):.0f}-{max(x):.0f}"

    A_ = {(r[0], r[1]): r for r in csv["A_base_rates"][1:]}
    a0 = A_[("failed grasp attempt", "ALL")]
    a1 = A_[("failed grasp attempt, post-grasp re-closures excluded", "ALL")]
    A3 = {(r[0], r[1], r[2]): r for r in csv["A_first_attempt_time"][1:]}
    A2 = {(r[0], r[1], r[2]): r for r in csv["A_n_attempts"][1:]}
    c = lambda d, ch, k: next(x for x in C_ if x[0] == d and x[1].startswith(ch) and str(x[3]) == str(k))  # noqa: E731
    c2 = [x for x in C_ if x[1].startswith("C2 env")]
    ds = {(r[0][:4], r[1], r[2][:60]): r for r in DS}
    d1 = {(r[0][:4], r[1]): r for r in D1}
    SC4 = ["tce", "stac", "inc", "z", "prank", "full", "feat_only", "safe_mlp", "safe_lstm"]
    s = ["\n## Reading (numbers only)\n"]
    s.append(
        f"* **A.** {a0[4]} of {a0[2]} successes ({fm(a0[5])} %) and {a0[6]} of {a0[3]} failures ({fm(a0[7])} %) contain a "
        f"failed grasp attempt by the label definition; P(failure | >= 1 attempt) = {fm(a0[8])} %, so {fm(100 - float(a0[8]))} % "
        f"of these rollouts succeed (the reviewer's 9.9 % / 39 %), against P(failure | none) = {fm(a0[9])} %. "
        f"{A3[('label definition', 'ALL', 'success')][10]} of the {a0[4]} successes have their first 'failed attempt' in the "
        f"last two calls of the episode (libero_object: {A3[('label definition', 'libero_object', 'success')][10]}); these are "
        f"close commands around the final release (see Definitions). Without such post-grasp re-closures: {a1[4]} successes "
        f"({fm(a1[5])} %) and {a1[6]} failures ({fm(a1[7])} %), P(failure | >= 1) = {fm(a1[8])} %. Failures repeat the "
        f"attempt more often (median {fm(A2[('label definition', 'ALL', 'failure')][11], 0)} vs "
        f"{fm(A2[('label definition', 'ALL', 'success')][11], 0)} attempts; 5 or more: "
        f"{A2[('label definition', 'ALL', 'failure')][9]} of 722 failures vs {A2[('label definition', 'ALL', 'success')][9]} of "
        f"3278 successes). The first attempt comes at a median of {fm(A3[('label definition', 'ALL', 'failure')][5], 0)} steps "
        f"in failures and {fm(A3[('label definition', 'ALL', 'success')][5], 0)} in successes "
        f"({fm(A3[('post-grasp re-closures excluded', 'ALL', 'failure')][5], 0)} vs "
        f"{fm(A3[('post-grasp re-closures excluded', 'ALL', 'success')][5], 0)} without re-closures). Slips, drops and "
        f"wrong-object / fixture contacts are rare in successes (0.2-0.7 % each) and P(failure | with) is 79-92 % for each of them.\n")
    def diffs(pop, scs, ks):
        x = [float(refr(pop, s_, k, "R2")[4]) - float(b(pop, s_, "task", k)[4]) for s_ in scs for k in ks]
        return f"{min(x):.0f}-{max(x):.0f}"

    def lows(pops, scs, ks):
        x = [float(b(pp, s_, "task", k)[5]) for pp in pops for s_ in scs for k in ks if b(pp, s_, "task", k) is not None]
        return f"{min(x):.0f}-{max(x):.0f}"

    def fdiff(scs, ks):
        x = [abs(float(b(L, s_, "task+fold", k)[4]) - float(b(L, s_, "task", k)[4])) for s_ in scs for k in ks
             if b(L, s_, "task+fold", k) is not None]
        return f"{max(x):.1f}"

    def pdiff(sc_):
        x = [float(b(L, sc_, "pooled across tasks", k)[4]) - float(b(L, sc_, "task", k)[4]) for k in KS]
        return f"{min(x):+.1f} to {max(x):+.1f}"
    R2S = ["tce", "stac", "z", "full", "feat_only"]
    s.append(
        f"* **B, after the event.** Conditioned on a first failed attempt, eventual failures and eventual successes of the "
        f"same task are separated with AUROC {rng_(L, SC4, [1, 2, 3])} at k = +1..+3 calls (0.5-1.5 s; all scores, label "
        f"definition), e.g. STAC-Single {v(L, 'stac', 1)} at k = +1, band z {v(L, 'z', 1)}. Without post-grasp re-closures "
        f"the range is {rng_(P_, SC4, [1, 2, 3])}: band z {v(P_, 'z', 1)}, increment {v(P_, 'inc', 1)}, per-call tce "
        f"{v(P_, 'tce', 1)} at k = +1. At the same calls, conditioned failures against ALL successes still running (R2) "
        f"give {rrng(L, R2S, [1, 2, 3], 'R2')} for tce, STAC-Single, band z and the two ActProbe variants, and all failures "
        f"against all successes (R1) {rrng(L, R2S, [1, 2, 3], 'R1')}. For these five scores the conditioned AUROC is "
        f"{diffs(L, R2S, [1, 2, 3])} points below R2 at k = +1..+3 (label definition; {diffs(P_, R2S, [1, 2, 3])} without "
        f"re-closures). At k = +5 and +8 (2.5 and 4 s) the conditioned AUROC is "
        f"{rng_(L, ['tce', 'stac', 'inc', 'z', 'full', 'feat_only', 'safe_lstm'], [5, 8])} "
        f"({rng_(P_, ['tce', 'stac', 'inc', 'z', 'full', 'feat_only', 'safe_lstm'], [5, 8])} without re-closures; SAFE-MLP "
        f"{pt(L, 'safe_mlp', 5)} / {pt(L, 'safe_mlp', 8)}); the successes still running at these offsets are those that "
        f"have not finished 2.5-4 s after their first failed attempt (counts in B1/B2).\n")
    s.append(
        f"* **B, before the event and across scores.** At k = -3..-1 the conditioned AUROC is "
        f"{rng_(L, SC4, [-3, -2, -1])} (label definition) and {rng_(P_, SC4, [-3, -2, -1])} without re-closures; the lower "
        f"interval ends of these cells are {lows([L, P_], SC4, [-3, -2, -1])}. At k = -3..-1 (label definition) the "
        f"ActProbe variants and SAFE-LSTM give {rng_(L, ['full', 'feat_only', 'safe_lstm'], [-3, -2, -1])}, cumulative "
        f"STAC-Single {rng_(L, ['stac'], [-3, -2, -1])} and band z {rng_(L, ['z'], [-3, -2, -1])}; at k >= +1 all scores "
        f"except SAFE-MLP and the tce running max are within {rng_(L, ['tce', 'stac', 'inc', 'z', 'prank', 'full', 'feat_only', 'safe_lstm'], [1, 2, 3])} "
        f"(k = +1..+3) and {rng_(L, ['tce', 'stac', 'inc', 'z', 'prank', 'full', 'feat_only', 'safe_lstm'], [5, 8])} "
        f"(k = +5, +8). The intervals are per score, not for differences between scores. Pairing within the test fold "
        f"(B4) changes a cell by at most {fdiff(['stac', 'inc', 'z', 'full', 'feat_only', 'safe_mlp', 'safe_lstm'], KS)} "
        f"points (about 4-5 times fewer pairs); pooling across tasks (B5) changes band z by {pdiff('z')} and the percentile "
        f"by {pdiff('prank')} points relative to within-task pairs.\n")
    s.append(
        f"* **C.** The number of further failed attempts within c0..c0+k does not separate the groups for k <= +3 "
        f"({fm(c('label definition', 'C1 ', 1)[4])}, {fm(c('label definition', 'C1 ', 2)[4])}, "
        f"{fm(c('label definition', 'C1 ', 3)[4])} at k = +1, +2, +3) and reaches {fm(c('label definition', 'C1 ', 5)[4])} / "
        f"{fm(c('label definition', 'C1 ', 8)[4])} at k = +5 / +8. Restricted to rollouts with exactly one failed attempt in "
        f"the episode the increment gives {fm(c('label definition', 'C1b inc', 1)[4])} / {fm(c('label definition', 'C1b inc', 2)[4])} / "
        f"{fm(c('label definition', 'C1b inc', 3)[4])} at k = +1 / +2 / +3 (about {c('label definition', 'C1b inc', 1)[9]} "
        f"failures and {c('label definition', 'C1b inc', 1)[10]} successes; intervals about +-11), without re-closures "
        f"{fm(c('post-grasp re-closures excluded', 'C1b inc', 1)[4])} / {fm(c('post-grasp re-closures excluded', 'C1b inc', 2)[4])} / "
        f"{fm(c('post-grasp re-closures excluded', 'C1b inc', 3)[4])}; the causal restriction (no further attempt yet) gives "
        f"{fm(c('label definition', 'C1c inc', 1)[4])} / {fm(c('label definition', 'C1c inc', 2)[4])} / "
        f"{fm(c('label definition', 'C1c inc', 3)[4])}. The time of the first attempt itself: within-task AUROC "
        f"{fm(c2[0][4])} [{fm(c2[0][5])}, {fm(c2[0][6])}] (label definition) and {fm(c2[1][4])} [{fm(c2[1][5])}, "
        f"{fm(c2[1][6])}] (re-closures excluded).\n")
    r_in, r_fd = d1[("in-s", "all failures with a t_event")], d1[("test", "all failures with a t_event")]
    sw = ds[("in-s", "success", "with >= 1 failed grasp attempt")]
    so = ds[("in-s", "success", "without a failed grasp attempt")]
    swp = ds[("in-s", "success", "with >= 1 failed attempt, post-grasp re-closures excluded")]
    key = lambda var, outc, ex: next(r for r in DS if r[0].startswith(var) and r[1] == outc and r[2].startswith(">= 1 failed attempt" + ex))  # noqa: E731
    s.append(
        f"* **D.** The in-sample band reproduces Table E: {r_in[2]} failures, {fm(r_in[3], 0)} / {fm(r_in[9], 0)} / "
        f"{fm(r_in[10], 0)} % (before the event / event..timer / not before the timer; the last = {fm(r_in[11])} % alarmed "
        f"at or after the timer + {fm(r_in[12])} % never alarmed), excess over chance {fm(r_in[6])} [{fm(r_in[7])}, "
        f"{fm(r_in[8])}] points. Test-fold references: {r_fd[2]} failures, {fm(r_fd[3], 0)} / {fm(r_fd[9], 0)} / "
        f"{fm(r_fd[10], 0)} %, excess {fm(r_fd[6])} [{fm(r_fd[7])}, {fm(r_fd[8])}]. The same rule alarms {fm(sw[5])} % of "
        f"the {sw[3]} successes with a failed attempt and {fm(so[5])} % of the {so[3]} without ({fm(swp[5])} % of {swp[3]} "
        f"with re-closures excluded); {fm(sw[6])} % of the successes with a failed attempt also run past the timer. Among "
        f"rollouts with a failed attempt, the first band alarm falls at or after the attempt's call and before the timer "
        f"in {key('in-s', 'failure', ':')[5].split(' / ')[2]} % of failures and {key('in-s', 'success', ':')[5].split(' / ')[2]} % "
        f"of successes (in-sample; {key('in-s', 'failure', ' [')[5].split(' / ')[2]} vs "
        f"{key('in-s', 'success', ' [')[5].split(' / ')[2]} % without re-closures; test-fold "
        f"{key('test', 'failure', ':')[5].split(' / ')[2]} vs {key('test', 'success', ':')[5].split(' / ')[2]} %).\n")
    return "\n".join(s)


if __name__ == "__main__":
    if "--md-only" in sys.argv:
        write_md()
    else:
        main()
