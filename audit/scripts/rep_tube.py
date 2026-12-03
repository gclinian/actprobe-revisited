"""[exp-B7] Replicate-referenced "tube score": distance of a rollout's proprio trajectory to the path of a SUCCESSFUL
rollout from the same scene (LIBERO-10, SmolVLA, exact-replicate set E).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python -B scripts/rep_tube.py [--n-boot 2000]   (driver: rep_tube.sh)

STATE. Per policy call t (one row per 10 env steps) the recorder (src/aprollout/rollout_nominal.py, ScorerRecorder)
stores in the episode file field `call_state` the 8-dim proprio state the policy received
(src/vlafd/rollout.py: np.concatenate([robot0_eef_pos (3, m), quat2axisangle(robot0_eef_quat) (3, rad, axis-angle
vector), robot0_gripper_qpos (2, m, the two finger joints)])), float32, taken from the observation BEFORE call t.
Feature sets: all = dims 0-7, pos = dims 0-2, grip = dims 6-7. Orientation is used as given (axis-angle vector, no
unwrapping).

STANDARDISATION. For an episode of scene s = (task, init): every dimension is divided by its pooled standard deviation
(ddof 0) over ALL calls of ALL E episodes of the same task whose scene is NOT s (leave-scene-out; no centring, which
does not matter for distances). The same divisor is used for the episode and its references (they share s).

DISTANCE. z_i(t) standardised state of episode i at call t (t = 0..T_i-1), reference set R of successful replicates of
the same scene (never containing i), W = 3 calls:
  d_{i,r}(t) = min over tau in [t-W, t+W] cap [0, T_r-1] of ||z_i(t) - z_r(tau)||_2      (if that set is non-empty)
  if t - W > T_r - 1 (reference r has finished):  path -> r is skipped at t;  hold -> ||z_i(t) - z_r(T_r - 1)||_2
  d_i(t) = min over r in R of d_{i,r}(t)  (path: undefined if every r is skipped)
  score S_i(c) = max over t < c of d_i(t) (running max over the defined values; `cumsum` variant: sum over t < c of the
  defined d_i(t)).

(i) MATCHED PAIRS = results/rep A4 pair set: every (failed i, successful j) pair of E replicates of one scene; at cutoff
c = ceil(q x 500 / 10) calls, q in {0.05, 0.10, 0.15, 0.25, 0.35, 0.50}, only pairs with T_j >= c; statistic = share of
pairs with S_i(c) > S_j(c) (ties 0.5). Tube reference R = successful replicates of s other than i and j (the same R for
both members; for j it is its leave-one-out set). Pairs with empty R (scene with exactly one success) are dropped.
STAC-Single / tce are recomputed with rep_analysis.pair_stats (imported) on exactly the remaining pairs and on all A4
pairs. Bootstrap: rep_analysis.Data resamples (2,000, seed 20261118; init = scenes within task, task = tasks);
paired differences on common resamples. Event-aligned: as rep_analysis.event_aligned (call floor((t_event + o) / 10),
o = -50..+50 env steps, both rollouts running at that call), with the per-call d(t) instead of tce; a pair is skipped
at an offset where d is undefined (path) for either member.
COMBINATION (no fitting): comb(c) = STAC(c) / m_STAC(task, s, c) + tube(c) / m_tube(task, s, c), where m_X = median of
X(c) over the successful E episodes of the SAME task and OTHER scenes that are still running at c (T >= c; for the tube
score additionally with a non-empty leave-one-out reference set, scored with R = the other successful replicates of
their scene). Both members of a pair share the divisors.

(ii) FORWARD IN TIME (scripts/rep_decision.py imported: DecSetting, v2_family, eval_family, v2_row, select_hist,
load_all, read_folds, scene_parts; v2's select2 / grid / fcp_tau / first_cross / timer). History = seeds 0, 2;
decisions on seeds 3, 4, 5; k = failures among the history; tube reference R = the successful history rollouts of the
scene (k = 0: 2, k = 1: 1, k = 2: none -> tube score set to -inf = never alarms; every rule below refuses k = 2).
The scene / part assembly of rep_decision.main (≈ 25 lines: by_scene, k per decision episode, parts) is re-done here
with the same logic (it lives inside main() there and is not importable); R3 / R4 are recomputed through the imported
engine and compared with results/rep_decision/main.csv.
  T1  replicate gate (k = 2 refuse, fixed) then tube(all, hold) with ONE global conformal threshold OR per-task timer:
      v2 grid without task gate: for a in ALPHAS [det a/2 + timer a/2 | det a | timer a] + all off; tau = fcp_tau of
      the whole-episode max of the val successes with k < 2 (DecSetting.det_global_rep, LOO on val).
  T2  as T1 with tube(all, path).
  T3  replicate gate (k = 2 refuse) then alarm at the first call where STAC-Single >= tau_S OR tube(hold) >= tau_T OR
      timer; tau_S / tau_T = fcp_tau at levels (l_S, l_T) in ({never} U TA)^2 of the val successes with k < 2 (LOO);
      timer in {off} U TA; joint grid 11 x 11 x 11 = 1,331 points, chosen jointly on val.
  T4  as T3 with one pair (l_S, l_T) per history count k in {0, 1} (calibrated on the val successes with that k, as
      R4's DecSetting.hist_det), each k also allowed `refuse`; k = 2 refuse; one per-task timer; grid 122^2 x 11.
  T4s EXTRA (not in the brief): T4 with k = 2 allowed STAC-Single alone at an R4 level (never / TA / refuse; threshold
      on val successes with k = 2) -- sensitivity for the forced k = 2 refusal; grid 122^2 x 12 x 11.
Selection (per fold, primary of rep_decision): val (LOO) successes lost <= B, max val failing time saved; T1 / T2 ties
by v2 select2; T3 / T4 ties: lower val loss, then grid order (levels never, 0.005, ..., 0.3 [, refuse], STAC level
before tube level, k = 0 before k = 1, timer last). Budgets 10 % and 5 %. Bootstrap as rep_decision (scene_stats /
boot_ratio re-implemented identically; asserted equal to main.csv for R3 / R4).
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as V2  # noqa: E402
from opv_analysis import INF, ALPHAS, counts, ratios  # noqa: E402
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_decision as RD  # noqa: E402
from apdata import common as AC  # noqa: E402

RUN = RC.RUN
WIN = 3
FSETS = {"all": list(range(8)), "pos": [0, 1, 2], "grip": [6, 7]}
VARS = ["hold", "path"]
QS = RA.QS
OFFS = RA.OFFS_STEPS
LIM = 50
TA = RD.TA
LV = [INF] + TA                      # detector levels without refuse
TIMERS = RD.TIMERS
MAIN_B = RD.MAIN_B
FIELDS = RD.FIELDS
FI = RD.FI


def lev_s(x):
    return RD.lev_str(x)


def cut(q):
    """= rep_analysis.cut_of(q, D) for SmolVLA (replan 10): ceil(q x 500 / 10) calls."""
    return max(1, math.ceil(q * RA.LIMIT_STEPS / 10))


# ------------------------------------------------------------------------------------------------ states
def load_states(D, cache):
    """call_state (T, 8) float32 of every E episode; cached in cache/states.npz."""
    p = cache / "states.npz"
    keys = [str(u) for u in D.eps.uid[D.eps.in_E == 1]]
    if p.exists():
        z = np.load(p, allow_pickle=False)
        if list(map(str, z["keys"])) == keys:
            off = z["off"]
            return {k: z["state"][off[i]:off[i + 1]].astype(np.float64) for i, k in enumerate(keys)}, dict(source="cache")
    files = {}
    for camp in (1, 2):
        ok, _ = AC.read_records(RC.CAMP[camp])
        for r in ok:
            if r["bench"] == RC.BENCH:
                files[r["key"]] = RC.CAMP[camp] / r["file"]
    st, off, arr = {}, [0], []
    nct = 0
    for u in keys:
        with np.load(files[u], allow_pickle=False) as z:
            cs = np.asarray(z["call_state"], np.float32)
            ct = np.asarray(z["call_t"])
        L = int(D.eps.loc[D.eps.uid == u, "n_calls"].iloc[0])
        assert cs.shape == (L, 8), (u, cs.shape, L)
        nct += int(not np.array_equal(ct, 10 * np.arange(L)))
        st[u] = cs.astype(np.float64)
        arr.append(cs)
        off.append(off[-1] + L)
    assert nct == 0, f"{nct} episodes with call_t != 10 * arange"
    cache.mkdir(parents=True, exist_ok=True)
    np.savez(p, keys=np.array(keys), off=np.array(off), state=np.concatenate(arr))
    return st, dict(source="episode files", n=len(keys))


def state_diag(st, D):
    """What the state looks like (for the report)."""
    X = np.concatenate(list(st.values()))
    aa = np.linalg.norm(X[:, 3:6], axis=1)
    jumps = 0
    ncons = 0
    for v in st.values():
        dv = np.abs(np.diff(v[:, 3:6], axis=0)).max(1) if len(v) > 1 else np.zeros(0)
        jumps += int((dv > 1.0).sum())
        ncons += len(dv)
    # identical first-call state across replicates of a scene?
    same0, n0 = 0, 0
    for g, d in D.E.items():
        us = list(d)
        for u in us[1:]:
            n0 += 1
            same0 += int(np.array_equal(st[u][0], st[us[0]][0]))
    return dict(n_eps=len(st), n_calls=int(len(X)), dims=["eef_x", "eef_y", "eef_z", "aa_x", "aa_y", "aa_z", "grip_q1", "grip_q2"],
                min=X.min(0).round(4).tolist(), max=X.max(0).round(4).tolist(), sd=X.std(0).round(4).tolist(),
                axis_angle_norm_min=float(aa.min()), axis_angle_norm_max=float(aa.max()),
                axis_angle_norm_gt_3=float((aa > 3.0).mean()),
                consecutive_calls_with_orientation_jump_gt_1rad=jumps, consecutive_call_pairs=ncons,
                first_call_state_identical_to_first_replicate=f"{same0}/{n0}")


def sd_table(st, D):
    """{(task, init): sd vector (8,)} leave-scene-out pooled sd over calls of E episodes of the task."""
    acc = {}
    for g, d in D.E.items():
        X = np.concatenate([st[u] for u in d])
        acc[g] = (len(X), X.sum(0), (X ** 2).sum(0))
    out = {}
    for g in acc:
        t = g[0]
        n = sum(acc[h][0] for h in acc if h[0] == t and h != g)
        s1 = sum(acc[h][1] for h in acc if h[0] == t and h != g)
        s2 = sum(acc[h][2] for h in acc if h[0] == t and h != g)
        m = s1 / n
        out[g] = np.sqrt(np.maximum(s2 / n - m ** 2, 0.0))
        assert (out[g] > 0).all(), (g, out[g])
    return out


def dist_ir(zi, zr):
    """-> (hold, path) arrays of length T_i (path NaN where r is skipped)."""
    Ti, Tr = len(zi), len(zr)
    M = np.linalg.norm(zi[:, None, :] - zr[None, :, :], axis=-1)
    hold = np.empty(Ti)
    path = np.empty(Ti)
    for t in range(Ti):
        lo, hi = max(0, t - WIN), min(Tr - 1, t + WIN)
        if lo <= hi:
            hold[t] = path[t] = M[t, lo:hi + 1].min()
        else:
            assert t - WIN > Tr - 1
            hold[t] = M[t, Tr - 1]
            path[t] = np.nan
    return hold, path


def pairwise(st, sd, D, cache):
    """PW[fs][(i, r)] = (hold, path) for every E episode i and successful E replicate r != i of the same scene."""
    PW = {fs: {} for fs in FSETS}
    rows = []
    for g, d in D.E.items():
        succ = [u for u, r in d.items() if r.fail == 0]
        for i in d:
            for r in succ:
                if r == i:
                    continue
                for fs, dims in FSETS.items():
                    zi = st[i][:, dims] / sd[g][dims]
                    zr = st[r][:, dims] / sd[g][dims]
                    PW[fs][(i, r)] = dist_ir(zi, zr)
                rows.append((i, r))
    # cache
    off = [0]
    for i, r in rows:
        off.append(off[-1] + len(st[i]))
    arrs = {}
    for fs in FSETS:
        for vi, v in enumerate(VARS):
            arrs[f"{fs}_{v}"] = np.concatenate([PW[fs][(i, r)][vi] for i, r in rows])
    np.savez_compressed(cache / "pairwise_d.npz", i=np.array([i for i, _ in rows]), r=np.array([r for _, r in rows]),
                        off=np.array(off), W=np.array(WIN), **arrs)
    return PW


def d_over(PW, fs, var, i, R):
    """d_i(t) over reference set R (list of uids); NaN where undefined."""
    vi = VARS.index(var)
    A = np.stack([PW[fs][(i, r)][vi] for r in R])
    if var == "hold":
        return A.min(0)
    out = np.where(np.isnan(A), np.inf, A).min(0)
    out[np.isinf(out)] = np.nan
    return out


def rmax(d):
    """running max over the defined values (NaN = undefined; stays)."""
    out = np.fmax.accumulate(d)
    assert np.isfinite(out).all(), "undefined d at t = 0"
    return out


def csum(d):
    return np.nancumsum(d)


# ------------------------------------------------------------------------------------------------ pair statistics
def share_rows(name, RF, RS, Ls, gi, types, W, G, keep_boot):
    """Same statistic / bootstrap as rep_analysis.pair_stats for one score given per-pair running series."""
    out = []
    for q in QS:
        c = cut(q)
        ok = Ls >= c
        x = np.where(RF[:, c - 1] > RS[:, c - 1], 1.0, np.where(RF[:, c - 1] == RS[:, c - 1], 0.5, 0.0))
        for tp in ["ALL"] + sorted(set(types)):
            m = ok & ((types == tp) if tp != "ALL" else True)
            row = dict(score=name, window=RA.wname(q), cut_calls=c, fail_type=tp, n_pairs=int(m.sum()))
            if not m.sum():
                out.append(row)
                continue
            S_ = np.bincount(gi[m], weights=x[m], minlength=G)
            N_ = np.bincount(gi[m], minlength=G).astype(float)
            bt = {}
            for k, Wk in W.items():
                num, den = Wk @ S_, Wk @ N_
                bt[k] = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
            ci_i, ci_t = RC.ci(bt["init"]), RC.ci(bt["task"])
            row.update(n_inits=int((N_ > 0).sum()), n_tasks=None, share=float(x[m].mean()), init_lo=ci_i[0],
                       init_hi=ci_i[1], task_lo=ci_t[0], task_hi=ci_t[1])
            if keep_boot:
                row["_bt"] = bt
                row["_x"] = x
                row["_m"] = m
            out.append(row)
    return out


def event_rows(name, FD, SD, P, W, G):
    """rep_analysis.event_aligned logic with pair-specific per-call series FD[j] / SD[j] (NaN = undefined -> skip)."""
    out = []
    idx = [j for j, p in enumerate(P) if p["t_event"] is not None and np.isfinite(p["t_event"])]
    for tp in ["ALL"] + sorted({P[j]["ftype"] for j in idx}):
        Q = [j for j in idx if tp == "ALL" or P[j]["ftype"] == tp]
        for o in OFFS:
            xs, gs, nund = [], [], 0
            for j in Q:
                p = P[j]
                c = (int(p["t_event"]) + o) // 10
                if c < 0 or c >= p["Lf"] or c >= p["Ls"]:
                    continue
                a, b = FD[j][c], SD[j][c]
                if not (np.isfinite(a) and np.isfinite(b)):
                    nund += 1
                    continue
                xs.append(1.0 if a > b else (0.5 if a == b else 0.0))
                gs.append(p["gi"])
            row = dict(series=name, fail_type=tp, offset=o, n_pairs_with_event=len(Q), n_pairs=len(xs),
                       n_skipped_undefined=nund)
            if xs:
                xs, gs = np.array(xs), np.array(gs)
                S_ = np.bincount(gs, weights=xs, minlength=G)
                N_ = np.bincount(gs, minlength=G).astype(float)
                den = W["init"] @ N_
                ci_i = RC.ci(np.where(den > 0, (W["init"] @ S_) / np.maximum(den, 1e-12), np.nan))
                row.update(n_inits=int((N_ > 0).sum()), share=float(xs.mean()), init_lo=ci_i[0], init_hi=ci_i[1])
            out.append(row)
    return out


def section_pairs(D, st, PW, out):
    W = D.wsets()
    G = len(D.inits)
    P_all = RA.build_pairs(D, "E")
    succ = {g: [u for u, r in d.items() if r.fail == 0] for g, d in D.E.items()}
    P = []
    for p in P_all:
        g = D.inits[p["gi"]]
        R = [u for u in succ[g] if u != p["s"]]
        if R:
            P.append(dict(p, R=R))
    print(f"pairs: A4 {len(P_all)}, with non-empty R {len(P)}", flush=True)
    Ls = np.array([p["Ls"] for p in P])
    gi = np.array([p["gi"] for p in P])
    types = np.array([p["ftype"] for p in P])
    # ---- STAC / tce via rep_analysis.pair_stats (imported) on all A4 pairs and on the remaining pairs
    ref_all = [r for r in RA.pair_stats(D, P_all, W) if r["detector"] in ("stac_single", "tce")]
    ref_rem = [r for r in RA.pair_stats(D, P, W) if r["detector"] in ("stac_single", "tce")]
    # check all-pairs result vs results/rep/A4_matched_pairs.csv
    a4 = {}
    for r in csv.DictReader(open(RUN / "results/rep/A4_matched_pairs.csv")):
        if r["pairs"] == "E":
            a4[(r["detector"], r["window"], r["fail_type"])] = r
    maxd, nchk = 0.0, 0
    for r in ref_all:
        rr = a4[(r["detector"], r["window"], r["fail_type"])]
        assert int(rr["n_pairs"]) == r["n_pairs"]
        if r["n_pairs"]:
            for k in ["share", "init_lo", "init_hi", "task_lo", "task_hi"] if D.B == RC.N_BOOT else ["share"]:
                maxd = max(maxd, abs(float(rr[k]) - r[k]))
            nchk += 1
    assert maxd < 1e-12, maxd
    # ---- series per pair
    def mat(vs):
        A = np.full((len(P), LIM), np.nan)
        for j, v in enumerate(vs):
            A[j, :len(v)] = v
        return A
    SER, DPC = {}, {}
    cachez = {}
    for fs in FSETS:
        for var in VARS:
            dF = [d_over(PW, fs, var, p["f"], p["R"]) for p in P]
            dS = [d_over(PW, fs, var, p["s"], p["R"]) for p in P]
            cachez[f"{fs}_{var}_fail"] = np.concatenate(dF)
            cachez[f"{fs}_{var}_succ"] = np.concatenate(dS)
            SER[f"tube_{fs}_{var}"] = (mat([rmax(v) for v in dF]), mat([rmax(v) for v in dS]))
            if fs == "all":
                DPC[var] = (dF, dS)
                SER[f"tube_all_{var}_cumsum"] = (mat([csum(v) for v in dF]), mat([csum(v) for v in dS]))
    offF = np.concatenate([[0], np.cumsum([p["Lf"] for p in P])])
    offS = np.concatenate([[0], np.cumsum([p["Ls"] for p in P])])
    np.savez_compressed(out / "cache" / "pairs_d.npz", f=np.array([p["f"] for p in P]), s=np.array([p["s"] for p in P]),
                        R=np.array(["|".join(p["R"]) for p in P]), off_fail=offF, off_succ=offS, **cachez)
    stac = lambda u: np.maximum.accumulate(D.series[u]["stac_single"])  # noqa: E731
    SER["stac_single"] = (mat([stac(p["f"]) for p in P]), mat([stac(p["s"]) for p in P]))
    SER["tce"] = (mat([np.maximum.accumulate(D.series[p["f"]]["tce"]) for p in P]),
                  mat([np.maximum.accumulate(D.series[p["s"]]["tce"]) for p in P]))
    # ---- combination normalisers: LOO tube score of every successful E episode
    loo = {}
    for g, us in succ.items():
        for u in us:
            R = [v for v in us if v != u]
            if R:
                loo[u] = {var: rmax(d_over(PW, "all", var, u, R)) for var in VARS}
    med_rows = []
    MED = {}
    for g in D.inits:
        t = g[0]
        others = [u for h in D.inits if h[0] == t and h != g for u in succ.get(h, [])]
        for q in QS:
            c = cut(q)
            run = [u for u in others if len(st[u]) >= c]
            ms = np.median([stac(u)[c - 1] for u in run]) if run else np.nan
            mt = {var: (np.median([loo[u][var][c - 1] for u in run if u in loo]) if any(u in loo for u in run) else np.nan)
                  for var in VARS}
            MED[(g, c)] = (ms, mt)
            med_rows.append(dict(task=t, init=g[1], window=RA.wname(q), cut_calls=c, n_succ_running=len(run),
                                 n_succ_running_with_loo_ref=sum(u in loo for u in run), med_stac=ms,
                                 med_tube_hold=mt["hold"], med_tube_path=mt["path"]))
    for var in VARS:
        TF, TS = SER[f"tube_all_{var}"]
        SF, SS = SER["stac_single"]
        CF = np.full_like(TF, np.nan)
        CS = np.full_like(TS, np.nan)
        for q in QS:
            c = cut(q)
            for j, p in enumerate(P):
                ms, mt = MED[(D.inits[p["gi"]], c)]
                assert ms > 0 and mt[var] > 0, (p, c, ms, mt)
                CF[j, c - 1] = SF[j, c - 1] / ms + TF[j, c - 1] / mt[var]
                CS[j, c - 1] = SS[j, c - 1] / ms + TS[j, c - 1] / mt[var]
        SER[f"comb_stac+tube_all_{var}"] = (CF, CS)
    # ---- share rows
    ROWS = {}
    for name, (RF, RS) in SER.items():
        ROWS[name] = share_rows(name, RF, RS, Ls, gi, types, W, G, True)
    # my implementation vs rep_analysis.pair_stats on the same pairs
    lk = {(r["detector"], r["window"], r["fail_type"]): r for r in ref_rem}
    maxd2 = 0.0
    for name in ("stac_single", "tce"):
        for r in ROWS[name]:
            rr = lk[(name, r["window"], r["fail_type"])]
            assert rr["n_pairs"] == r["n_pairs"]
            if r["n_pairs"]:
                for k in ["share", "init_lo", "init_hi", "task_lo", "task_hi"]:
                    maxd2 = max(maxd2, abs(rr[k] - r[k]))
    assert maxd2 < 1e-12, maxd2
    # differences to STAC-Single on the same pairs
    base = {(r["window"], r["fail_type"]): r for r in ROWS["stac_single"]}
    diff_rows = []
    for name, rows in ROWS.items():
        if name == "stac_single":
            continue
        for r in rows:
            b = base[(r["window"], r["fail_type"])]
            if not r["n_pairs"]:
                continue
            d = dict(score=name, window=r["window"], cut_calls=r["cut_calls"], fail_type=r["fail_type"],
                     n_pairs=r["n_pairs"], share=r["share"], stac_share=b["share"], diff=r["share"] - b["share"])
            for w in ["init", "task"]:
                lo, hi = RC.ci(r["_bt"][w] - b["_bt"][w])
                d[f"diff_{w}_lo"], d[f"diff_{w}_hi"] = lo, hi
            diff_rows.append(d)
    # event-aligned
    ev = []
    for var in VARS:
        ev += event_rows(f"tube_all_{var} d(t) (per call)", DPC[var][0], DPC[var][1], P, W, G)
    ev += event_rows("tce (per call), same pairs", [D.series[p["f"]]["tce"] for p in P],
                     [D.series[p["s"]]["tce"] for p in P], P, W, G)
    ref_ev = [r for r in RA.event_aligned(D, P, W) if r["series"] == "tce (per call)"]
    lke = {(r["fail_type"], r["offset"]): r for r in ref_ev}
    maxd3 = 0.0
    for r in ev:
        if r["series"].startswith("tce") and r["n_pairs"]:
            rr = lke[(r["fail_type"], r["offset"])]
            assert rr["n_pairs"] == r["n_pairs"]
            maxd3 = max(maxd3, abs(rr["share"] - r["share"]), abs(rr["init_lo"] - r["init_lo"]))
    assert maxd3 < 1e-12, maxd3
    # counts per cutoff
    cnt = []
    for q in QS:
        c = cut(q)
        ma = np.array([p["Ls"] >= c for p in P_all])
        mr = Ls >= c
        cnt.append(dict(window=RA.wname(q), cut_calls=c, a4_pairs=int(ma.sum()),
                        a4_inits=len({p["gi"] for p, m in zip(P_all, ma) if m}),
                        kept_pairs=int(mr.sum()), kept_inits=len(set(gi[mr])), kept_tasks=len(set(D.g_task[gi[mr]])),
                        dropped_pairs=int(ma.sum() - mr.sum()),
                        dropped_inits=len({p["gi"] for p, m in zip(P_all, ma) if m} - set(gi[mr]))))
    # n_tasks for my rows
    for rows in ROWS.values():
        for r in rows:
            if r.get("_m") is not None:
                r["n_tasks"] = len(set(D.g_task[gi[r["_m"]]]))
    nR = Counter(len(p["R"]) for p in P)
    return dict(P_all=P_all, P=P, ROWS=ROWS, ref_all=ref_all, ref_rem=ref_rem, diff=diff_rows, ev=ev, cnt=cnt,
                med=med_rows, checks=dict(a4_repro_cells=nchk, a4_repro_maxdiff=maxd, own_vs_pair_stats_maxdiff=maxd2,
                                          own_vs_event_aligned_maxdiff=maxd3, refset_size_counts=dict(sorted(nR.items())),
                                          n_succ_with_loo_ref=len(loo)))


# ------------------------------------------------------------------------------------------------ decision
class TubeSetting(RD.DecSetting):
    def det_lv(self, det, lev, f, split):
        """global threshold at level lev on val successes with k < 2 (replicate gate j = 2, no task gate)."""
        if lev == INF:
            return np.full(len(self.tg(f, split)["ids"]), INF)
        return self.det_global_rep(det, "det", lev, f, split, np.zeros(len(self.tasks), bool), 2)


def section_decision(n_boot, out, st, sd, PW, D, EP):
    t0 = time.time()
    meta, parts_c1 = RD.read_folds()
    scp = RD.scene_parts(meta, parts_c1)
    # ---- same assembly as rep_decision.main
    by_scene = defaultdict(dict)
    for u, e in EP.items():
        if e["in_E"] and e["seed"] in RD.HIST_SEEDS + RD.DEC_SEEDS:
            by_scene[(e["task"], e["init"])][e["seed"]] = u
    assert len(by_scene) == 500 and all(sorted(v) == [0, 2, 3, 4, 5] for v in by_scene.values())
    hist = {}
    nref = Counter()
    dec_cache = {}
    for sc, d in by_scene.items():
        gi = D.gix[sc]
        ys = {s: EP[d[s]]["y"] for s in d}
        k = ys[0] + ys[2]
        hist[gi] = dict(k=k, hs=sum(1 - ys[s] for s in RD.HIST_SEEDS),
                        hft=float(sum(EP[d[s]]["L"] * ys[s] for s in RD.HIST_SEEDS)))
        R = [d[s] for s in RD.HIST_SEEDS if ys[s] == 0]
        for s in RD.DEC_SEEDS:
            u = d[s]
            EP[u]["k"] = k
            EP[u]["k5"] = sum(ys.values()) - ys[s]
            EP[u]["scene"] = gi
            nref[(k, len(R))] += 1
            for var in VARS:
                if R:
                    dd = d_over(PW, "all", var, u, R)
                    EP[u]["rm"][f"tube_{var}"] = rmax(dd)
                    dec_cache[f"{u}::{var}"] = dd
                else:
                    EP[u]["rm"][f"tube_{var}"] = np.full(EP[u]["L"], -np.inf)
    assert all(kk == 2 for (kk, n) in nref if n == 0) and all(kk != 2 for (kk, n) in nref if n > 0)
    keys = sorted({k.split("::")[0] for k in dec_cache})
    off = np.concatenate([[0], np.cumsum([len(dec_cache[f"{u}::hold"]) for u in keys])])
    np.savez_compressed(out / "cache" / "decision_d.npz", keys=np.array(keys), off=off,
                        **{f"all_{v}": np.concatenate([dec_cache[f"{u}::{v}"] for u in keys]) for v in VARS})
    parts = {f: {g: [by_scene[sc][s] for sc in sorted(scp[f][g]) for s in RD.DEC_SEEDS] for g in ["train", "val", "test"]}
             for f in RD.FOLDS}
    S = TubeSetting("dec", parts, EP, ["stac", "tube_hold", "tube_path"])
    TE = {k: np.concatenate([S.F[f]["split"]["test"][k] for f in S.folds]) for k in ["y", "L", "k", "scene"]}
    assert len(TE["y"]) == 1500
    SEL = {}
    # ---- R3 and T1 / T2 (v2-type families, per-fold select2)
    fams = {"R3": RD.v2_family(S, "R3", "stac", "R3")}
    for name, det in (("T1", "tube_hold"), ("T2", "tube_path")):
        fam = []
        for spec, fa in V2.grid(name, det, "det", "global", [INF], False, True, True):
            fam.append((dict(spec, rep=2), fa))
        fams[name] = fam
    for name, fam in fams.items():
        EV = RD.eval_family(S, fam)
        rows_pf = {f: [RD.v2_row(S, x, f, f) for x in EV] for f in S.folds}
        for f in S.folds:
            for i, r in enumerate(rows_pf[f]):
                r["_i"] = i
        for B in MAIN_B:
            ch = {}
            for f in S.folds:
                sel = V2.select2(rows_pf[f], B, "val_loo")[(f, name, "det")]
                ch[f] = None if sel is None else EV[sel["_i"]]["spec"]
            SEL[(name, B)] = dict(kind="v2", chosen=ch)
        print(f"  {name}: {len(fam)} grid points ({time.time()-t0:.0f} s)", flush=True)
    # ---- R4 (imported tables + select_hist)
    HT = {(f, s): S.hist_table("stac", "k", 3, f, s) for f in S.folds for s in RD.SPL}
    for B in MAIN_B:
        SEL[("R4", B)] = dict(kind="hist", chosen={f: RD.select_hist(HT[(f, "val_loo")], B)[0] for f in S.folds})
    # ---- T3: joint (l_S, l_T, timer), k = 2 refused
    G3 = [(ls, lt, ta) for ls in LV for lt in LV for ta in TIMERS]

    def ab_T3(p, f, s):
        ls, lt, ta = p
        tg = S.tg(f, s)
        a = np.minimum(S.det_lv("stac", ls, f, s), S.det_lv("tube_hold", lt, f, s))
        if ta is not None:
            a = np.minimum(a, S.timer(ta, f, s))
        a = a.copy()
        a[tg["k"] >= 2] = 0
        return a

    for B in MAIN_B:
        ch, vr = {}, {}
        for f in S.folds:
            tg = S.tg(f, "val_loo")
            best = None
            for gi_, p in enumerate(G3):
                c = counts(ab_T3(p, f, "val_loo"), tg["y"], tg["L"])
                rr = ratios(c)
                if rr["succ_lost"] <= B + 1e-12:
                    key = (-rr["fail_saved"], rr["succ_lost"], gi_)
                    if best is None or key < best[0]:
                        best = (key, p)
            ch[f] = None if best is None else best[1]
        SEL[("T3", B)] = dict(kind="T3", chosen=ch)
    print(f"  T3: {len(G3)} grid points ({time.time()-t0:.0f} s)", flush=True)
    # ---- T4: per k in {0, 1} a pair (l_S, l_T) or refuse; k = 2 refuse; one timer
    OPTS = [(ls, lt) for ls in LV for lt in LV] + ["refuse"]

    def ab_T4grp(o, g, ta, f, s):
        tg = S.tg(f, s)
        if o == "refuse":
            a = np.zeros(len(tg["ids"]))
        else:
            a = np.minimum(S.hist_det("stac", "k", g, o[0], f, s), S.hist_det("tube_hold", "k", g, o[1], f, s))
            a = np.minimum(a, S.hist_timer(ta, f, s))
        return a

    # group-2 options: T4 = refuse only; T4s (extra, sensitivity) = STAC-Single alone at an R4 level (incl. refuse)
    OPT2 = {"T4": ["refuse"], "T4s": list(RD.LEVELS)}

    def ab_grp2(o, ta, f, s):
        tg = S.tg(f, s)
        if o == "refuse" or o == -INF:
            return np.zeros(len(tg["ids"]))
        return np.minimum(S.hist_det("stac", "k", 2, o, f, s), S.hist_timer(ta, f, s))

    T4tab = {}
    for f in S.folds:
        for s in RD.SPL:
            tg = S.tg(f, s)
            T = np.zeros((2, len(OPTS), len(TIMERS), len(FIELDS)))
            for g in (0, 1):
                m = tg["k"] == g
                for oi, o in enumerate(OPTS):
                    for ti_, ta in enumerate(TIMERS):
                        c = counts(ab_T4grp(o, g, ta, f, s)[m], tg["y"][m], tg["L"][m])
                        T[g, oi, ti_] = [c[x] for x in FIELDS]
            m2 = tg["k"] == 2
            T2 = {}
            for name, opts in OPT2.items():
                T2[name] = np.zeros((len(opts), len(TIMERS), len(FIELDS)))
                for oi, o in enumerate(opts):
                    for ti_, ta in enumerate(TIMERS):
                        c = counts(ab_grp2(o, ta, f, s)[m2], tg["y"][m2], tg["L"][m2])
                        T2[name][oi, ti_] = [c[x] for x in FIELDS]
            T4tab[(f, s)] = (T, T2)

    def t4_select(T, T2, B):
        def comb(field):
            return (T[0, :, None, None, :, FI[field]] + T[1, None, :, None, :, FI[field]] +
                    T2[None, None, :, :, FI[field]])
        lost = comb("n_succ_lost") / comb("n_succ")
        saved = comb("fail_time_saved") / comb("fail_time_total")
        feas = lost <= B + 1e-12
        if not feas.any():
            return None
        cand = feas & (saved == saved[feas].max())
        cand &= lost == lost[cand].min()
        return np.unravel_index(int(np.flatnonzero(cand.ravel())[0]), cand.shape)

    for name in OPT2:
        for B in MAIN_B:
            ch = {}
            for f in S.folds:
                T, T2 = T4tab[(f, "val_loo")]
                ix = t4_select(T, T2[name], B)
                ch[f] = None if ix is None else (OPTS[ix[0]], OPTS[ix[1]], OPT2[name][ix[2]], TIMERS[ix[3]])
            SEL[(name, B)] = dict(kind="T4", chosen=ch, opt2=name)
    print(f"  T4 / T4s: {len(OPTS)}^2 x (1 | {len(OPT2['T4s'])}) x {len(TIMERS)} grid ({time.time()-t0:.0f} s)", flush=True)

    # ---- realise
    nchk = dict(n=0, bad=0)

    def aborts(name, sel, f, s):
        ch = sel["chosen"][f]
        tg = S.tg(f, s)
        if ch is None:
            return np.full(len(tg["ids"]), INF)
        if sel["kind"] == "v2":
            return S.aborts(ch, f, s)
        if sel["kind"] == "hist":
            return S.hist_aborts("stac", "k", 3, ch[0], ch[1], f, s)
        if sel["kind"] == "T3":
            return ab_T3(ch, f, s)
        o0, o1, o2, ta = ch
        a = np.full(len(tg["ids"]), INF)
        for g, o in ((0, o0), (1, o1)):
            a = np.where(tg["k"] == g, ab_T4grp(o, g, ta, f, s), a)
        a = np.where(tg["k"] == 2, ab_grp2(o2, ta, f, s), a)
        if o2 in ("refuse", -INF):
            assert (a[tg["k"] == 2] == 0).all()
        # table check
        T, T2 = T4tab[(f, s)]
        opts2 = OPT2[sel["opt2"]]
        cc = counts(a, tg["y"], tg["L"])
        it = TIMERS.index(ta)
        tsum = T[0, OPTS.index(o0), it] + T[1, OPTS.index(o1), it] + T2[sel["opt2"]][opts2.index(o2), it]
        nchk["n"] += 1
        nchk["bad"] += int(any(abs(cc[x] - tsum[FI[x]]) > 1e-9 for x in FIELDS))
        return a

    for key_, sel in SEL.items():
        tot = {s: {} for s in RD.SPL}
        at = []
        for f in S.folds:
            for s in RD.SPL:
                tg = S.tg(f, s)
                a = aborts(key_[0], sel, f, s)
                tot[s] = V1.add(tot[s], counts(a, tg["y"], tg["L"]))
                if s == "test":
                    at.append(a)
        sel["tot"], sel["a"] = tot, np.concatenate(at)
    assert nchk["bad"] == 0, nchk
    # ---- bootstrap (identical to rep_decision.main)
    W = D.W
    G_ = len(D.inits)
    y, L, scn = TE["y"], TE["L"], TE["scene"]
    den_s = np.bincount(scn, weights=(y == 0).astype(float), minlength=G_)
    den_f = np.bincount(scn, weights=np.where(y == 1, L, 0.0), minlength=G_)
    den_nf = np.bincount(scn, weights=(y == 1).astype(float), minlength=G_)

    def scene_stats(aa):
        lost = np.bincount(scn, weights=((aa <= L) & (y == 0)).astype(float), minlength=G_)
        saved = np.bincount(scn, weights=np.where(y == 1, L - np.minimum(aa, L), 0.0), minlength=G_)
        caught = np.bincount(scn, weights=((aa < L) & (y == 1)).astype(float), minlength=G_)
        return lost, saved, caught

    def boot_ratio(num, den):
        return num.sum() / den.sum(), {w: (W[w] @ num) / np.maximum(W[w] @ den, 1e-12) for w in ["init", "task"]}

    def pstr(name, ch):
        if ch is None:
            return "none feasible"
        if name in ("R3", "T1", "T2"):
            return RD.pstr(ch)
        if name == "R4":
            return RD.hstr(ch)
        if name == "T3":
            return f"rep k>=2 + STAC {lev_s(ch[0])} / tube {lev_s(ch[1])} + timer {'off' if ch[2] is None else f'{ch[2]:g}'}"
        o = ["refuse" if x == "refuse" else f"{lev_s(x[0])},{lev_s(x[1])}" for x in ch[:2]]
        o2 = "refuse" if ch[2] in ("refuse", -INF) else f"STAC {lev_s(ch[2])}"
        return f"k0 {o[0]} / k1 {o[1]} / k2 {o2} + timer {'off' if ch[3] is None else f'{ch[3]:g}'}"

    STATS, main_rows = {}, []
    for (name, B), sel in SEL.items():
        lost, saved, caught = scene_stats(sel["a"])
        st_ = dict(saved=boot_ratio(saved, den_f), lost=boot_ratio(lost, den_s), caught=boot_ratio(caught, den_nf))
        STATS[(name, B)] = st_
        tot = sel["tot"]
        row = dict(rule=name, budget=B, mode="perfold", n_folds_feasible=sum(sel["chosen"][f] is not None for f in S.folds),
                   val_saved=ratios(tot["val_loo"])["fail_saved"], val_lost=ratios(tot["val_loo"])["succ_lost"],
                   test_n_succ=tot["test"]["n_succ"], test_n_succ_lost=tot["test"]["n_succ_lost"],
                   test_n_fail=tot["test"]["n_fail"], test_n_fail_caught=tot["test"]["n_fail_caught"],
                   test_fail_time_total=tot["test"]["fail_time_total"], test_fail_time_saved=tot["test"]["fail_time_saved"],
                   params=" | ".join(f"{f[-1]}: " + pstr(name, sel["chosen"][f]) for f in S.folds))
        for m in ["saved", "lost", "caught"]:
            pt, b = st_[m]
            row[f"eval_{m}"] = pt
            for w in ["init", "task"]:
                row[f"eval_{m}_{w}_lo"], row[f"eval_{m}_{w}_hi"] = RC.ci(b[w])
        main_rows.append(row)
    # ---- sanity vs results/rep_decision/main.csv
    ref = {(r["rule"], float(r["budget"])): r for r in csv.DictReader(open(RUN / "results/rep_decision/main.csv"))
           if r["mode"] == "perfold"}
    san = {}
    for r in main_rows:
        if r["rule"] in ("R3", "R4"):
            rr = ref[(r["rule"], r["budget"])]
            num = [k for k in r if k.startswith("eval_") or k.startswith("val_") or k.startswith("test_")]
            md = max(abs(float(rr[k]) - float(r[k])) for k in num)
            san[f"{r['rule']}@{r['budget']}"] = dict(max_abs_diff=md, params_equal=rr["params"] == r["params"],
                                                    n_fields=len(num))
            if n_boot == RC.N_BOOT:   # intervals only comparable with the same resamples
                assert md < 1e-12 and rr["params"] == r["params"], (r["rule"], r["budget"], md)
    # ---- differences
    PAIRS = ([(t, b) for t in ("T1", "T2", "T3", "T4") for b in ("R3", "R4")] + [("T3", "T1"), ("T4", "T3")] +
             [("T4s", "R4"), ("T4s", "T4")])
    diff_rows = []
    for B in MAIN_B:
        for r1, r2 in PAIRS:
            row = dict(pair=f"{r1} - {r2}", budget=B)
            for m in ["saved", "lost"]:
                p1, b1 = STATS[(r1, B)][m]
                p2, b2 = STATS[(r2, B)][m]
                row[f"d_{m}"] = p1 - p2
                for w in ["init", "task"]:
                    row[f"d_{m}_{w}_lo"], row[f"d_{m}_{w}_hi"] = RC.ci(b1[w] - b2[w])
            diff_rows.append(row)
    cnt = Counter((int(k), int(yy)) for k, yy in zip(TE["k"], TE["y"]))
    k2val = {}
    for f in S.folds:
        v = S.F[f]["split"]["val"]
        ns = int((v["y"] == 0).sum())
        n2 = int(((v["y"] == 0) & (v["k"] == 2)).sum())
        k2val[f] = f"{n2}/{ns} = {100 * n2 / ns:.1f} %"
    info = dict(val_succ_lost_by_forced_k2_refusal=k2val, refs_by_k={f"k={k}, |R|={n}": v for (k, n), v in sorted(nref.items())}, t4_table_checks=nchk,
                decision_counts={f"k={k}": dict(fail=cnt[(k, 1)], succ=cnt[(k, 0)]) for k in (0, 1, 2)})
    return main_rows, diff_rows, san, info


# ------------------------------------------------------------------------------------------------ output
def wcsv(path, rows):
    rows = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
    if not rows:
        return
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def f3(x):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.3f}"


def ci3(lo, hi, sign=False):
    if lo is None or not np.isfinite(lo):
        return "-"
    return f"[{lo:+.3f}, {hi:+.3f}]" if sign else f"[{lo:.3f}, {hi:.3f}]"


def p1(x):
    return f"{100 * x:.1f}"


def pci(lo, hi, sign=False):
    return f"[{100*lo:+.1f}, {100*hi:+.1f}]" if sign else f"[{100*lo:.1f}, {100*hi:.1f}]"


SCORE_ORDER = (["stac_single", "tce"] + [f"tube_{fs}_{v}" for fs in FSETS for v in VARS] +
               ["tube_all_hold_cumsum", "tube_all_path_cumsum", "comb_stac+tube_all_hold", "comb_stac+tube_all_path"])


def write_summary(out, PR, DEC, diag, sdrows, t_s):
    ROWS = PR["ROWS"]
    L = ["# B7: replicate-referenced tube score (LIBERO-10, SmolVLA, set E)", "",
         "Script `scripts/rep_tube.py` (driver `scripts/rep_tube.sh`, log `logs/rep_tube.log`); CPU only; every "
         "definition is also in the script's docstring. Cached per-call distances: `results/rep_tube/cache/` "
         "(`states.npz` raw call_state of the E episodes; `pairwise_d.npz` d_{i,r}(t) for every episode i and successful "
         "replicate r != i of its scene, per feature set and variant; `pairs_d.npz` d(t) of both members of every kept "
         "matched pair; `decision_d.npz` d(t) of the decision episodes against their successful history).", "",
         "## Definitions", "",
         "- **State.** Per policy call t (one row per 10 env steps; t = 0..T-1, call t made at env step 10 t) the episode "
         "field `call_state` = the 8-dim proprio state the policy received before call t (`src/vlafd/rollout.py`): "
         "end-effector position `robot0_eef_pos` (3, m), end-effector orientation `quat2axisangle(robot0_eef_quat)` "
         "(3, axis-angle vector, rad), gripper finger joints `robot0_gripper_qpos` (2, m). Used as given (no unwrapping "
         "of the axis-angle vector). Feature sets: `all` = 8 dims, `pos` = the 3 position dims, `grip` = the 2 gripper "
         "joints.",
         "- **Standardisation.** For an episode of scene s: every dimension divided by its pooled standard deviation "
         "(ddof 0, no centring) over all calls of all E episodes of the same task from the 49 other scenes "
         "(leave-scene-out; `sd_by_scene.csv`). Episode and references share the divisor (same scene).",
         "- **Distance** (W = 3 calls). d_{i,r}(t) = min over tau in [t-3, t+3] cap [0, T_r-1] of ||z_i(t) - z_r(tau)||_2. "
         "When t - 3 > T_r - 1 (the reference has finished): `path` skips r at t; `hold` uses ||z_i(t) - z_r(T_r-1)||_2. "
         "d_i(t) = min over r in R (path: undefined if every r is skipped). Score S_i(c) = max over t < c of the defined "
         "d_i(t) (running max); `cumsum` = sum over t < c of the defined d_i(t).",
         "- **Matched pairs** = the A4 pair set (every (failed i, successful j) pair of E replicates of one scene; at "
         "cutoff c = ceil(q x 500 / 10) calls only pairs with T_j >= c; share of pairs with S_i(c) > S_j(c), ties 0.5). "
         "Tube reference R = successful replicates of the scene other than i and j (for j this is its leave-one-out "
         "set); pairs with empty R (scenes with exactly one success) are dropped. STAC-Single / tce recomputed with "
         "`rep_analysis.pair_stats` on exactly the kept pairs (and on all A4 pairs as reproduction check). Intervals: "
         "95 % bootstrap, the A-section resamples (2,000, seed 20261118): [init] scenes within task, [task] tasks. "
         "Differences paired on common resamples.",
         "- **Combination** (no fitting): comb(c) = STAC(c) / m_STAC + tube_all(c) / m_tube, m_X = median of X(c) over "
         "the successful E episodes of the same task, other scenes, still running at c (tube: those with a non-empty "
         "leave-one-out reference set, scored against the other successful replicates of their own scene). Both pair "
         "members share the divisors (`combination_medians.csv`).",
         "- **Event-aligned**: as A4 for tce: call floor((t_event + o) / 10), o = -50..+50 env steps, both rollouts "
         "running at that call, share of pairs with d_i > d_j (per-call d, not the running max); pairs where d is "
         "undefined (path) for either member at that call are skipped (counted).", ""]
    # ---- state
    L += ["## State diagnostics", "",
          f"E episodes {diag['n_eps']}, calls {diag['n_calls']}. Per-dimension min / max / sd over all calls: "
          + "; ".join(f"{n} {a:.3f} / {b:.3f} / {c:.3f}" for n, a, b, c in zip(diag["dims"], diag["min"], diag["max"], diag["sd"]))
          + f". Axis-angle norm range {diag['axis_angle_norm_min']:.3f} .. {diag['axis_angle_norm_max']:.3f} rad "
          f"({100*diag['axis_angle_norm_gt_3']:.1f} % of calls above 3.0 rad); consecutive calls with an orientation-component "
          f"jump > 1 rad: {diag['consecutive_calls_with_orientation_jump_gt_1rad']} of {diag['consecutive_call_pairs']} "
          f"(axis-angle wrap near pi). First-call state identical to the scene's first replicate: "
          f"{diag['first_call_state_identical_to_first_replicate']}.", ""]
    # ---- counts
    L += ["## (i) Matched pairs", "", "### Pair counts", "",
          "| cutoff | calls | A4 pairs (inits) | kept pairs / inits / tasks | dropped pairs (inits) |", "|---|---|---|---|---|"]
    for r in PR["cnt"]:
        L.append(f"| {r['window']} | {r['cut_calls']} | {r['a4_pairs']} ({r['a4_inits']}) | {r['kept_pairs']} / "
                 f"{r['kept_inits']} / {r['kept_tasks']} | {r['dropped_pairs']} ({r['dropped_inits']}) |")
    ch = PR["checks"]
    L += ["", f"Reference-set size |R| over kept pairs: {ch['refset_size_counts']}. Reproduction: STAC-Single / tce on "
          f"all A4 pairs equal results/rep/A4_matched_pairs.csv in {ch['a4_repro_cells']} cells (max |diff| "
          f"{ch['a4_repro_maxdiff']:.1e}); this script's pair statistic equals rep_analysis.pair_stats on the kept pairs "
          f"(max |diff| {ch['own_vs_pair_stats_maxdiff']:.1e}); event-aligned tce equals rep_analysis.event_aligned on "
          f"the kept pairs (max |diff| {ch['own_vs_event_aligned_maxdiff']:.1e}).", ""]
    # all-A4 reference rows
    L += ["STAC-Single / tce on ALL A4 pairs (reference):", "",
          "| score | " + " | ".join(RA.wname(q) for q in QS) + " |", "|---|" + "---|" * len(QS)]
    lka = {(r["detector"], r["window"]): r for r in PR["ref_all"] if r["fail_type"] == "ALL"}
    for d in ("stac_single", "tce"):
        L.append(f"| {d} | " + " | ".join(f"{f3(lka[(d, RA.wname(q))]['share'])} (n {lka[(d, RA.wname(q))]['n_pairs']})"
                                           for q in QS) + " |")
    # main share table
    lk = {(n, r["window"], r["fail_type"]): r for n, rows in ROWS.items() for r in rows}
    dk = {(r["score"], r["window"], r["fail_type"]): r for r in PR["diff"]}
    L += ["", "### Share of kept pairs in which the failing rollout scores higher (all failure types)", "",
          "Cell: share [init] [task]; second line in csv. n = kept pairs at the cutoff (same for every score).", ""]
    L += ["| score | " + " | ".join(f"{RA.wname(q)} (n {lk[('stac_single', RA.wname(q), 'ALL')]['n_pairs']})" for q in QS) + " |",
          "|---|" + "---|" * len(QS)]
    for n in SCORE_ORDER:
        L.append(f"| {n} | " + " | ".join(
            f"{f3(lk[(n, RA.wname(q), 'ALL')]['share'])} {ci3(lk[(n, RA.wname(q), 'ALL')]['init_lo'], lk[(n, RA.wname(q), 'ALL')]['init_hi'])} "
            f"{ci3(lk[(n, RA.wname(q), 'ALL')]['task_lo'], lk[(n, RA.wname(q), 'ALL')]['task_hi'])}" for q in QS) + " |")
    L += ["", "### Paired difference to STAC-Single on the same pairs (share - STAC share)", "",
          "| score | " + " | ".join(RA.wname(q) for q in QS) + " |", "|---|" + "---|" * len(QS)]
    for n in SCORE_ORDER[1:]:
        L.append(f"| {n} | " + " | ".join(
            f"{dk[(n, RA.wname(q), 'ALL')]['diff']:+.3f} {ci3(dk[(n, RA.wname(q), 'ALL')]['diff_init_lo'], dk[(n, RA.wname(q), 'ALL')]['diff_init_hi'], True)} "
            f"{ci3(dk[(n, RA.wname(q), 'ALL')]['diff_task_lo'], dk[(n, RA.wname(q), 'ALL')]['diff_task_hi'], True)}" for q in QS) + " |")
    # by type
    L += ["", "### By failure type of the failing rollout (q = 0.25 and 0.50; types with >= 60 kept pairs at the cutoff)", "",
          "Cell: share [init] (diff to STAC-Single [init]).", ""]
    for q in (0.25, 0.50):
        w = RA.wname(q)
        tps = sorted([r["fail_type"] for r in ROWS["stac_single"] if r["window"] == w and r["fail_type"] != "ALL"
                      and r["n_pairs"] >= 60], key=lambda t: -lk[("stac_single", w, t)]["n_pairs"])
        L += [f"**{w}**", "", "| score | " + " | ".join(f"{t} (n {lk[('stac_single', w, t)]['n_pairs']})" for t in tps) + " |",
              "|---|" + "---|" * len(tps)]
        for n in SCORE_ORDER:
            cells = []
            for t in tps:
                r = lk[(n, w, t)]
                c = f"{f3(r['share'])} {ci3(r['init_lo'], r['init_hi'])}"
                if n != "stac_single":
                    d = dk[(n, w, t)]
                    c += f" ({d['diff']:+.3f} {ci3(d['diff_init_lo'], d['diff_init_hi'], True)})"
                cells.append(c)
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        L.append("")
    # event aligned
    L += ["### Event-aligned (all failure types; kept pairs with a v3 t_event)", "",
          "Cell: share (n pairs used); per type and init intervals in `event_aligned.csv`.", "",
          "| series | pairs with t_event | " + " | ".join(f"d={o:+d}" for o in OFFS) + " |", "|---|---|" + "---|" * len(OFFS)]
    lke = {(r["series"], r["fail_type"], r["offset"]): r for r in PR["ev"]}
    for s in dict.fromkeys(r["series"] for r in PR["ev"]):
        L.append(f"| {s} | {lke[(s, 'ALL', 0)]['n_pairs_with_event']} | " + " | ".join(
            (f"{f3(lke[(s, 'ALL', o)]['share'])} (n{lke[(s, 'ALL', o)]['n_pairs']})" if lke[(s, 'ALL', o)]["n_pairs"] else "-")
            for o in OFFS) + " |")
    L.append("")
    # ---- decision
    main_rows, diff_rows, san, info = DEC
    L += ["## (ii) Forward in time (history = seeds 0, 2; decisions on seeds 3-5; per-fold selection)", "",
          "Rules: T1 = replicate gate (k = 2 refuse) + tube(all, hold) global conformal threshold OR per-task timer (v2 "
          "grid: for a in ALPHAS det a/2 + timer a/2 | det a | timer a, + all off); T2 = same with tube(all, path); "
          "T3 = replicate gate + (STAC-Single >= tau_S OR tube(hold) >= tau_T) OR timer, levels (l_S, l_T) in ({never} "
          f"U TA)^2, timer in {{off}} U TA, TA = {TA}, chosen jointly on val, thresholds on val successes with k < 2; "
          "T4s (EXTRA, not in the brief; sensitivity for the forced k = 2 refusal): T4 with k = 2 allowed STAC-Single "
          "alone at an R4 level (never / TA / refuse, thresholds on val successes with k = 2). "
          "T4 = per k in {0, 1} a pair (l_S, l_T) (thresholds on val successes with that k) or refuse, k = 2 refuse, one "
          "timer. R3 / R4 = results/rep_decision rules recomputed in this run. Tube reference R = successful history "
          f"rollouts of the scene: {info['refs_by_k']} decision episodes. Decision episodes (pooled test folds): "
          f"{info['decision_counts']}; 1,500 episodes, 488 failures, 1,012 successes.", "",
          "Metrics as rep_decision (evaluated on decision episodes, history not charged): failing-attempt time saved % "
          "and successes lost %, 95 % bootstrap [scenes within task] [tasks].", ""]
    M = {(r["rule"], r["budget"]): r for r in main_rows}
    for B in MAIN_B:
        L += [f"### Budget {int(B*100)} %", "",
              "| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | "
              "val saved / lost % | folds feasible | params per fold |", "|---|---|---|---|---|---|---|"]
        for rule in ("R3", "R4", "T1", "T2", "T3", "T4", "T4s"):
            r = M[(rule, B)]
            L.append(f"| {rule} | {p1(r['eval_saved'])} {pci(r['eval_saved_init_lo'], r['eval_saved_init_hi'])} "
                     f"{pci(r['eval_saved_task_lo'], r['eval_saved_task_hi'])} | {p1(r['eval_lost'])} "
                     f"{pci(r['eval_lost_init_lo'], r['eval_lost_init_hi'])} {pci(r['eval_lost_task_lo'], r['eval_lost_task_hi'])} | "
                     f"{p1(r['eval_caught'])} | {p1(r['val_saved'])} / {p1(r['val_lost'])} | {r['n_folds_feasible']}/5 | {r['params']} |")
        L.append("")
    L += ["### Paired differences (percentage points)", "", "| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |",
          "|---|---|---|---|"]
    for r in diff_rows:
        L.append(f"| {int(r['budget']*100)}% | {r['pair']} | {100*r['d_saved']:+.1f} {pci(r['d_saved_init_lo'], r['d_saved_init_hi'], True)} "
                 f"{pci(r['d_saved_task_lo'], r['d_saved_task_hi'], True)} | {100*r['d_lost']:+.1f} "
                 f"{pci(r['d_lost_init_lo'], r['d_lost_init_hi'], True)} {pci(r['d_lost_task_lo'], r['d_lost_task_hi'], True)} |")
    L += ["", "## Sanity", "",
          f"- R3 / R4 recomputed vs results/rep_decision/main.csv (per-fold rows): {json.dumps(san)}.",
          f"- T4 table-vs-direct count checks: {info['t4_table_checks']}.",
          f"- Val successes lost by the forced k = 2 refusal alone (T1-T4), per fold: "
          f"{info['val_succ_lost_by_forced_k2_refusal']}; where this exceeds the budget no grid point is feasible and the "
          "rule does nothing in that fold (rep_decision convention, 0 / 0): folds 0 and 2 at 5 %. R3 / R4 / T4s can "
          "avoid it (R3: replicate gate off; R4 / T4s: STAC-only level for k = 2).",
          f"- A4 reproduction and own-vs-imported statistic checks: see Pair counts above.",
          f"- Run time {t_s:.0f} s.", ""]
    RC.atomic_write_text(out / "summary.md", "\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--out", default="results/rep_tube")
    a = ap.parse_args()
    t0 = time.time()
    out = RUN / a.out
    (out / "cache").mkdir(parents=True, exist_ok=True)
    assert V2.selftest_loo()
    D, EP, _ = RD.load_all(a.n_boot, False)
    st, src = load_states(D, out / "cache")
    diag = state_diag(st, D)
    diag["source"] = src
    print(f"states loaded ({src}); {time.time()-t0:.0f} s", flush=True)
    sd = sd_table(st, D)
    sdrows = [dict(task=g[0], init=g[1], **{f"sd_{n}": v for n, v in zip(diag["dims"], sd[g])}) for g in sorted(sd)]
    wcsv(out / "sd_by_scene.csv", sdrows)
    PW = pairwise(st, sd, D, out / "cache")
    print(f"pairwise distances: {len(PW['all'])} (i, r) pairs; {time.time()-t0:.0f} s", flush=True)
    PR = section_pairs(D, st, PW, out)
    print(f"matched pairs done; {time.time()-t0:.0f} s", flush=True)
    DEC = section_decision(a.n_boot, out, st, sd, PW, D, EP)
    print(f"decision done; {time.time()-t0:.0f} s", flush=True)
    # csvs
    wcsv(out / "pair_counts.csv", PR["cnt"])
    allrows = [dict(r, pair_set="kept") for n in SCORE_ORDER for r in PR["ROWS"][n]]
    allrows += [dict(score=r["detector"], **{k: v for k, v in r.items() if k != "detector"}, pair_set="all_A4") for r in PR["ref_all"]]
    wcsv(out / "matched_pairs.csv", [r for r in allrows if r["fail_type"] == "ALL"])
    wcsv(out / "matched_pairs_by_type.csv", [r for r in allrows if r["fail_type"] != "ALL"])
    wcsv(out / "matched_pairs_diff_vs_stac.csv", PR["diff"])
    wcsv(out / "event_aligned.csv", PR["ev"])
    wcsv(out / "combination_medians.csv", PR["med"])
    wcsv(out / "decision_main.csv", DEC[0])
    wcsv(out / "decision_diffs.csv", DEC[1])
    sanity = dict(pairs=PR["checks"], decision=DEC[2], decision_info=DEC[3], state=diag, n_boot=a.n_boot,
                  t_s=round(time.time() - t0, 1))
    (out / "sanity.json").write_text(json.dumps(sanity, indent=1, default=str))
    write_summary(out, PR, DEC, diag, sdrows, time.time() - t0)
    print(f"done in {time.time()-t0:.0f} s -> {out}", flush=True)


if __name__ == "__main__":
    main()
