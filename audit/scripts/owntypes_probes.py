"""F-types round 4 (B3): failure-type and timing tables for the LEARNED probes (F-audit all40 runs, SEEN folds).

  python scripts/owntypes_probes.py [--workers 4]      (analysis env: source env.sh; CPU only)
  -> results/own/failure_types_probes.md, failure_types_probes_*.csv, failure_types_fig/event_aligned_probes.{png,pdf}

Inputs (read-only): results/own/audit/runs/all40/seen_<k>/<variant>/seed<S>/{scores.npz (episode_<i>),
episodes.json (audit_id, task_id, label, length)} for variant in full, feat_only, lang_only (ActProbe) and safe_mlp,
safe_lstm (hidden-state probes), seeds 0-2; audit_id = campaign episode key (scripts/ownaudit_common.py docstring),
checked here against labels_v3 (outcome) and the detector features (number of calls) for all 4,000 episodes.
Score per call: the probe's own per-call output (higher = failure); score-so-far = running max (safe_mlp's score is
already cumulative). Each seed is evaluated separately and the statistic is averaged over the 3 seeds ("seed mean");
"ens" = the mean score over the 3 seeds evaluated as one detector. stac_single (cumulative TCE) is recomputed on the
same episodes as the reference.

Definitions = results/own/failure_types.md, with GROUP = (task, test fold) instead of task wherever successes serve as
the reference (probe scores of different folds come from different models); twins share a fold.
  P-T4 same-group AUROC per type at K = 5, 10, 20 calls and 25 % of the limit (successes still running at K).
  P-T5 event-aligned percentile rank among same-group successes still running (>= 5), offsets -10..+10 calls.
  P-T6 studentised band per group (leave-own-initial-state-out; tau = 90th percentile of the success maxima;
       groups with < 10 successes left out); clock reference per TASK (90th percentile of success lengths,
       leave-own-initial-state-out for successes) as before; T6c pre-event alarms against chance.
  P-T7 discordant twins: share with the failing twin scoring higher at K = 10 and 25 %; event-aligned twin
       difference for safe_lstm and full (+ stac_single).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from apdata import common as C  # noqa: E402
import owntypes_analysis as A  # noqa: E402

OUT = C.OUT
AUDRUNS = OUT / "audit" / "runs" / "all40"
PROBES = ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"]
SEEDS = [0, 1, 2]
KS = [5, 10, 20, "25%"]
OFFS = list(range(-10, 11))
BAND_MIN_SUCC = 10
NBOOT = 2000

EPS = None   # set in main (inherited by forked workers)
GROUPS = None
TYPES = None


# ------------------------------------------------------------------------------------------------ loading
def load_probe_scores():
    """{(variant, seed): {key: scores}}, {key: fold}"""
    fold_of = {}
    sc = {}
    for v in PROBES:
        for s in SEEDS:
            d = {}
            for k in range(5):
                p = AUDRUNS / f"seen_{k}" / v / f"seed{s}"
                eps = json.loads((p / "episodes.json").read_text())
                z = np.load(p / "scores.npz")
                assert len(z.files) == len(eps)
                for i, e in enumerate(eps):
                    key = e["audit_id"]
                    assert key not in d, (v, s, key)
                    x = np.asarray(z[f"episode_{i}"], np.float64)
                    assert len(x) == e["length"], (v, s, key)
                    d[key] = (x, e)
                    f = f"seen_{k}"
                    assert fold_of.setdefault(key, f) == f, (key, fold_of[key], f)
            sc[(v, s)] = d
    return sc, fold_of


def k_of(e, K):
    return int(math.floor(0.25 * e["max_steps"] / C.REPLAN)) if K == "25%" else int(K)


# ------------------------------------------------------------------------------------------------ metrics
def t4(det, group_key):
    """rows [type, K, auroc, n_pairs, n_groups]"""
    rows = []
    by = defaultdict(list)
    for e in EPS:
        by[group_key(e)].append(e)
    for t in TYPES + ["ALL_FAILURES"]:
        for K in KS:
            num = den = 0.0
            ng = 0
            for g, E in by.items():
                F = [e for e in E if not e["success"] and A.in_type(e, t)]
                if not F:
                    continue
                k = k_of(E[0], K)
                S = [e for e in E if e["success"] and e["n_calls"] >= k]
                F = [e for e in F if e["n_calls"] >= k]
                if not F or not S:
                    continue
                a, n = A.auc_counts([e["sc"][det][k - 1] for e in F], [e["sc"][det][k - 1] for e in S])
                num += a
                den += n
                ng += 1
            rows.append([t, K, num / den if den else float("nan"), int(den), ng])
    return rows


def t5(det):
    rows = []
    for t in TYPES:
        F = [e for e in EPS if not e["success"] and A.in_type(e, t) and e["c_event"] is not None]
        vals = defaultdict(list)
        for e in F:
            S = [s for s in GROUPS[e["group"]] if s["success"]]
            for o in OFFS:
                c = e["c_event"] + o
                if c < 0 or c >= e["n_calls"]:
                    continue
                ref = [s["sc"][det][c] for s in S if s["n_calls"] > c]
                if len(ref) < A.MIN_REF:
                    continue
                vals[o].append(A.prank(e["sc"][det][c], ref))
        for o in OFFS:
            v = np.array(vals[o])
            q = np.quantile(v, [0.25, 0.5, 0.75]) if len(v) else [np.nan] * 3
            rows.append([t, o, len(v), len(F), q[1], q[0], q[2]])
    return rows


def band(det):
    """studentised band per (task, fold) group; returns per-episode dict and group info"""
    pool = np.concatenate([e["sc"][det] for e in EPS if e["success"]])
    floor = 1e-6 * float(np.std(pool))
    out, skipped = {}, []
    for g, E in GROUPS.items():
        S = [e for e in E if e["success"]]
        if len(S) < BAND_MIN_SUCC:
            skipped.append((g, len(S), [e["mtype"] for e in E if not e["success"]]))
            continue
        n_max = max(e["n_calls"] for e in E)
        z = {}
        for ini in sorted({e["init"] for e in E}):
            R = [s for s in S if s["init"] != ini]
            mu = np.full(n_max, np.nan)
            sd = np.full(n_max, np.nan)
            for c in range(n_max):
                v = [s["sc"][det][c] for s in R if s["n_calls"] > c]
                if len(v) >= A.MIN_REF:
                    mu[c] = np.mean(v)
                    sd[c] = max(float(np.std(v, ddof=1)), floor)
            for e in E:
                if e["init"] == ini:
                    z[e["key"]] = (e["sc"][det] - mu[:e["n_calls"]]) / sd[:e["n_calls"]]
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
            out[e["key"]] = int(hit[0]) if len(hit) else None
    return out, skipped


def clocks():
    """per episode: clock call (task-level, leave-own-init-out for successes)"""
    out = {}
    byt = defaultdict(list)
    for e in EPS:
        byt[e["task"]].append(e)
    for t, E in byt.items():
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


def t6(det, clock):
    al, skipped = band(det)
    rng = np.random.default_rng(0)
    res = dict(fa={}, fa_n={}, rows=[], t6c=[], early={}, skipped=skipped)
    for b in A_SUITES + ["ALL"]:
        Sx = [e for e in EPS if e["success"] and e["key"] in al and (b == "ALL" or e["bench"] == b)]
        res["fa"][b] = 100 * np.mean([al[e["key"]] is not None for e in Sx]) if Sx else np.nan
        res["fa_n"][b] = len(Sx)
    alarms = [al[k] for k in al if al[k] is not None]
    fal = [al[e["key"]] for e in EPS if not e["success"] and e["key"] in al and al[e["key"]] is not None]
    sal = [al[e["key"]] for e in EPS if e["success"] and e["key"] in al and al[e["key"]] is not None]
    res["early"] = dict(fail_n=len(fal), fail_pct01=100 * np.mean([a <= 1 for a in fal]) if fal else np.nan,
                        succ_n=len(sal), succ_pct01=100 * np.mean([a <= 1 for a in sal]) if sal else np.nan,
                        all_n=len(alarms))
    succ_by_group = defaultdict(list)
    for e in EPS:
        if e["success"] and e["key"] in al:
            succ_by_group[e["group"]].append(al[e["key"]])
    for t in TYPES + ["ALL_FAILURES"]:
        F = [e for e in EPS if not e["success"] and e["key"] in al and e["c_event"] is not None and A.in_type(e, t)]
        if not F:
            continue
        n = len(F)
        a_ = b_ = c_ = 0
        d_ev = []
        for e in F:
            ta, cc, ce = al[e["key"]], clock[e["key"]], e["c_event"]
            if ta is not None:
                d_ev.append((ta - ce) * A.SEC_PER_CALL)
            if ta is None or ta >= cc:
                c_ += 1
            elif ta < ce:
                a_ += 1
            else:
                b_ += 1
        res["rows"].append([t, n, 100 * a_ / n, 100 * b_ / n, 100 * c_ / n,
                            float(np.median(d_ev)) if d_ev else np.nan, 100 * len(d_ev) / n])
        for g in (1, 2, 4):
            obs = np.array([float(al[e["key"]] is not None and al[e["key"]] <= e["c_event"] - g) for e in F])
            ch = np.array([np.mean([x is not None and x <= e["c_event"] - g for x in succ_by_group[e["group"]]])
                           for e in F])
            dif = obs - ch
            bo = [dif[rng.integers(0, n, n)].mean() for _ in range(NBOOT)]
            lo, hi = np.quantile(bo, [0.025, 0.975])
            res["t6c"].append([t, g, n, 100 * obs.mean(), 100 * ch.mean(), 100 * dif.mean(), 100 * lo, 100 * hi])
    return res


def twins(det):
    pairs = defaultdict(dict)
    for e in EPS:
        pairs[(e["task"], e["init"])][e["seed"]] = e
    disc = []
    for v in pairs.values():
        if 0 in v and 1 in v and v[0]["success"] != v[1]["success"]:
            f, s = (v[0], v[1]) if not v[0]["success"] else (v[1], v[0])
            assert f["group"] == s["group"]
            disc.append((f, s))
    rows = []
    for t in TYPES + ["ALL_FAILURES"]:
        P = [(f, s) for f, s in disc if A.in_type(f, t)]
        for K in (10, "25%"):
            v = []
            for f, s in P:
                k = k_of(f, K)
                if s["n_calls"] < k:
                    continue
                x, y = f["sc"][det][k - 1], s["sc"][det][k - 1]
                v.append(1.0 if x > y + A.TOL else (0.5 if abs(x - y) <= A.TOL else 0.0))
            rows.append([t, K, len(P), len(v), float(np.mean(v)) if v else np.nan])
    b4 = []
    for t in TYPES + ["ALL_FAILURES"]:
        P = [(f, s) for f, s in disc if A.in_type(f, t) and f["c_event"] is not None]
        for o in range(-5, 6):
            v = []
            for f, s in P:
                c = f["c_event"] + o
                if 0 <= c < f["n_calls"] and c < s["n_calls"]:
                    v.append(f["inst"][det][c] - s["inst"][det][c])
            v = np.array(v)
            b4.append([t, o, len(P), len(v), float(np.median(v)) if len(v) else np.nan,
                       float((v > 0).mean()) if len(v) else np.nan])
    return rows, b4, len(disc)


def run_det(det):
    t0 = time.time()
    clock = clocks()
    r = dict(det=det, t4=t4(det, lambda e: e["group"]), t5=t5(det), t6=t6(det, clock))
    tw, b4, nd = twins(det)
    r.update(tw=tw, b4=b4, n_disc=nd)
    if det == "stac_single":
        r["t4_task"] = t4(det, lambda e: e["task"])
    r["sec"] = time.time() - t0
    return r


A_SUITES = []


def main():
    global EPS, GROUPS, TYPES, A_SUITES
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    t0 = time.time()
    eps, _ = A.load()
    fails = [e for e in eps if not e["success"]]
    cnt = Counter(e["type"] for e in fails)
    keep = {t for t, n in cnt.items() if n >= A.MIN_TYPE and t != "other"}
    TYPES = sorted(keep, key=lambda t: -cnt[t]) + ["other"]
    sc, fold_of = load_probe_scores()
    # ---- mapping assertion: all 4000 episodes, outcome and length
    keys = {e["key"] for e in eps}
    n_ok = 0
    for (v, s), d in sc.items():
        assert set(d) == keys, (v, s, len(set(d) ^ keys))
    for e in eps:
        for (v, s), d in sc.items():
            x, meta = d[e["key"]]
            assert int(meta["label"]) == int(not e["success"]), (e["key"], v, s)
            assert int(meta["length"]) == e["n_calls"] == len(x), (e["key"], v, s)
            assert meta["task_id"] == e["task"]
        n_ok += 1
    mapping = (f"mapping check: {n_ok} of {len(eps)} episodes found in every one of the {len(sc)} (variant, seed) score "
               f"sets, each exactly once per seed; label (1 = failure) == not success, length == number of policy calls "
               f"== len(scores), task_id == task: all equal (assert).")
    print(mapping, flush=True)
    for e in eps:
        e["mtype"] = "success" if e["success"] else (e["type"] if e["type"] in keep else "other")
        e["c_event"] = None if e.get("t_event") is None else int(e["t_event"]) // C.REPLAN
        e["group"] = (e["task"], fold_of[e["key"]])
        e["sc"] = {"stac_single": A.so_far(e["f"], "stac_single")}
        e["inst"] = {"stac_single": e["f"]["tce"]}
        for v in PROBES:
            xs = [sc[(v, s)][e["key"]][0] for s in SEEDS]
            for s, x in zip(SEEDS, xs):
                e["sc"][f"{v}_s{s}"] = np.maximum.accumulate(x)
                e["inst"][f"{v}_s{s}"] = x
            ens = np.mean(xs, 0)
            e["sc"][f"{v}_ens"] = np.maximum.accumulate(ens)
            e["inst"][f"{v}_ens"] = ens
        del e["f"]
    EPS = eps
    A_SUITES = [b for b in C.BENCH_ORDER if any(e["bench"] == b for e in eps)]
    GROUPS = defaultdict(list)
    for e in eps:
        GROUPS[e["group"]].append(e)
    dets = ["stac_single"] + [f"{v}_{s}" for v in PROBES for s in ["s0", "s1", "s2", "ens"]]
    print(f"[{time.strftime('%H:%M:%S')}] {len(eps)} eps, {len(GROUPS)} (task, fold) groups, {len(dets)} detectors; "
          f"types {TYPES}", flush=True)
    with Pool(max(1, min(4, args.workers))) as pool:
        res = {r["det"]: r for r in pool.imap_unordered(run_det, dets)}
    print(f"[{time.strftime('%H:%M:%S')}] metrics done ({time.time() - t0:.0f}s)", flush=True)
    write(res, mapping, eps)
    print(f"[{time.strftime('%H:%M:%S')}] done ({time.time() - t0:.0f}s)", flush=True)


# ------------------------------------------------------------------------------------------------ report
def seedmean(res, v, getter):
    vals = [getter(res[f"{v}_s{s}"]) for s in SEEDS]
    return float(np.nanmean(vals)), vals


def write(res, mapping, eps):
    FIG = OUT / "failure_types_fig"
    FIG.mkdir(parents=True, exist_ok=True)
    md, csv = [], {}
    names = ["stac_single"] + PROBES
    fails = [e for e in eps if not e["success"]]

    def lk(rows, *key, idx):
        for r in rows:
            if tuple(r[:len(key)]) == key:
                return r[idx]
        return np.nan

    # ---------- P-T4
    rows_csv = []
    for d, r in res.items():
        for row in r["t4"]:
            rows_csv.append([d, "task_fold"] + row)
        for row in r.get("t4_task", []):
            rows_csv.append([d, "task_only"] + row)
    csv["t4"] = [["detector", "pairing", "type", "K", "auroc", "n_pairs", "n_groups"]] + rows_csv

    def cell(d, t, K):
        if d == "stac_single":
            return lk(res[d]["t4"], t, K, idx=2)
        return seedmean(res, d, lambda r: lk(r["t4"], t, K, idx=2))[0]

    def ens(d, t, K):
        return lk(res[f"{d}_ens"]["t4"], t, K, idx=2)

    t4rows = []
    for t in TYPES + ["ALL_FAILURES"]:
        for K in KS:
            n = lk(res["stac_single"]["t4"], t, K, idx=3)
            ng = lk(res["stac_single"]["t4"], t, K, idx=4)
            nf = sum(1 for e in fails if A.in_type(e, t))
            t4rows.append([t, K] + [f"{cell(d, t, K):.2f}" + ("" if d == "stac_single" else f" ({ens(d, t, K):.2f})")
                                    for d in names] + [f"{n} / {ng} / {nf}" + (" *" if n < A.MIN_PAIRS else "")])
    st_task = {(r[0], r[1]): r for r in res["stac_single"]["t4_task"]}
    st_grp = {(r[0], r[1]): r for r in res["stac_single"]["t4"]}
    diff = [st_grp[k][2] - st_task[k][2] for k in st_grp if np.isfinite(st_grp[k][2]) and np.isfinite(st_task[k][2])]
    cmp_rows = [[t, K, f"{st_task[(t, K)][2]:.3f}", st_task[(t, K)][3], f"{st_grp[(t, K)][2]:.3f}", st_grp[(t, K)][3]]
                for t in TYPES + ["ALL_FAILURES"] for K in KS]

    # ---------- P-T6
    t6rows, t6c_rows, fa_rows, early_rows, t6_csv, t6c_csv = [], [], [], [], [], []
    for d in names:
        if d == "stac_single":
            R = [res[d]]
        else:
            R = [res[f"{d}_s{s}"] for s in SEEDS]
        Re = res[f"{d}_ens"] if d != "stac_single" else None
        fa = np.mean([r["t6"]["fa"]["ALL"] for r in R])
        fa_rows.append([d] + [f"{np.mean([r['t6']['fa'][b] for r in R]):.1f}" for b in A_SUITES + ["ALL"]] +
                       [f"{Re['t6']['fa']['ALL']:.1f}" if Re else "-", R[0]["t6"]["fa_n"]["ALL"]])
        early_rows.append([d, f"{np.mean([r['t6']['early']['fail_pct01'] for r in R]):.0f}",
                           f"{np.mean([r['t6']['early']['fail_n'] for r in R]):.0f}",
                           f"{np.mean([r['t6']['early']['succ_pct01'] for r in R]):.0f}",
                           f"{np.mean([r['t6']['early']['succ_n'] for r in R]):.0f}"])
        for t in TYPES + ["ALL_FAILURES"]:
            rr = [next((x for x in r["t6"]["rows"] if x[0] == t), None) for r in R]
            if rr[0] is None:
                continue
            m = np.nanmean(np.array([x[1:] for x in rr], float), 0)
            t6rows.append([d, t, int(rr[0][1]), f"{m[1]:.0f}", f"{m[2]:.0f}", f"{m[3]:.0f}",
                           "-" if np.isnan(m[4]) else f"{m[4]:+.1f}"])
            for x, s in zip(rr, ["s0", "s1", "s2"] if d != "stac_single" else ["-"]):
                t6_csv.append([d, s] + x)
            for g in (1, 2, 4):
                cc = [next(x for x in r["t6"]["t6c"] if x[0] == t and x[1] == g) for r in R]
                m = np.mean(np.array([x[3:] for x in cc], float), 0)
                for x, s in zip(cc, ["s0", "s1", "s2"] if d != "stac_single" else ["-"]):
                    t6c_csv.append([d, s] + x)
                if t in ("ALL_FAILURES", "grasp_fail", "misplace", "lost_object", "wrong_object") or g == 1:
                    t6c_rows.append([d, t, f">= {g}", cc[0][2], f"{m[0]:.1f}", f"{m[1]:.1f}",
                                     f"{m[2]:+.1f} [{m[3]:+.1f}, {m[4]:+.1f}]"])
        if Re:
            for t in TYPES + ["ALL_FAILURES"]:
                x = next((x for x in Re["t6"]["rows"] if x[0] == t), None)
                if x:
                    t6_csv.append([d, "ens"] + x)
            for x in Re["t6"]["t6c"]:
                t6c_csv.append([d, "ens"] + x)
    csv["t6_lead_time"] = [["detector", "seed", "type", "n_fail", "pct_before_event", "pct_event_to_clock",
                            "pct_not_before_clock", "median_alarm_minus_event_s", "pct_alarmed"]] + t6_csv
    csv["t6c_pre_event_vs_chance"] = [["detector", "seed", "type", "min_calls_before", "n_fail", "observed_pct",
                                       "chance_pct", "diff_pct", "ci_lo", "ci_hi"]] + t6c_csv
    sk = res["stac_single"]["t6"]["skipped"]
    sk_types = Counter(t for _, _, ts in sk for t in ts)

    # ---------- P-T5
    t5csv = []
    for d in res:
        for row in res[d]["t5"]:
            t5csv.append([d] + row)
    csv["t5_event_aligned"] = [["detector", "type", "offset_calls", "n_defined", "n_fail_with_event", "median_prank",
                                "q25", "q75"]] + t5csv

    def t5_seedmean(d, t, o, idx):
        if d == "stac_single":
            return lk(res[d]["t5"], t, o, idx=idx)
        return float(np.nanmean([lk(res[f"{d}_s{s}"]["t5"], t, o, idx=idx) for s in SEEDS]))

    t5rows = []
    for d in ["stac_single", "full", "safe_lstm", "safe_mlp", "feat_only", "lang_only"]:
        for t in TYPES:
            t5rows.append([d, t] + [("-" if not lk(res["stac_single"]["t5"], t, o, idx=2) else
                                     f"{t5_seedmean(d, t, o, 4):.0f} [{t5_seedmean(d, t, o, 5):.0f},{t5_seedmean(d, t, o, 6):.0f}] "
                                     f"n{lk(res['stac_single']['t5'], t, o, idx=2)}") for o in (-5, -3, -1, 0, 1, 3, 5)])
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        sty = {"grasp_fail": ("#0072B2", "o", "-"), "lost_object": ("#E69F00", "s", "--"),
               "misplace": ("#009E73", "^", "-."), "wrong_object": ("#CC79A7", "D", ":")}
        fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.7), sharey=True)
        for ax, d, title in zip(axes, ["stac_single", "full", "safe_lstm"],
                                ["stac_single (cumulative TCE)", "ActProbe full (seed mean)", "SAFE-LSTM (seed mean)"]):
            for t in [x for x in sty if x in TYPES]:
                col, mk, ls = sty[t]
                pts = [o for o in OFFS if lk(res["stac_single"]["t5"], t, o, idx=2) >= 15]
                if not pts:
                    continue
                x = np.array(pts) * A.SEC_PER_CALL
                ax.fill_between(x, [t5_seedmean(d, t, o, 5) for o in pts], [t5_seedmean(d, t, o, 6) for o in pts],
                                color=col, alpha=0.15, lw=0)
                nmin = min(lk(res["stac_single"]["t5"], t, o, idx=2) for o in pts)
                ax.plot(x, [t5_seedmean(d, t, o, 4) for o in pts], ls=ls, marker=mk, ms=3, lw=1.5, color=col,
                        label=f"{t.replace('_', ' ')} (n ≥ {nmin})" if d == "stac_single" else None)
            ax.axhline(50, color="0.45", lw=0.8, ls="--")
            ax.axvline(0, color="0.2", lw=0.8)
            ax.set_xlim(-5.2, 5.2)
            ax.set_ylim(0, 100)
            ax.set_title(title, fontsize=8.5)
            ax.set_xlabel("time from failure event (s)", fontsize=8)
            ax.tick_params(labelsize=7)
            ax.grid(axis="y", color="0.9", lw=0.5)
            for spn in ("top", "right"):
                ax.spines[spn].set_visible(False)
        axes[0].set_ylabel("percentile among same-task,\nsame-fold successes running", fontsize=7.5)
        fig.legend(loc="lower center", ncol=4, fontsize=7, frameon=False, bbox_to_anchor=(0.5, -0.01))
        fig.tight_layout(rect=(0, 0.1, 1, 1))
        for ext in ("png", "pdf"):
            fig.savefig(FIG / f"event_aligned_probes.{ext}", dpi=300)
        plt.close(fig)
    except Exception as ex:  # noqa: BLE001
        print("figure error", ex)

    # ---------- P-T7
    twcsv, b4csv = [], []
    for d in res:
        for row in res[d]["tw"]:
            twcsv.append([d] + row)
        for row in res[d]["b4"]:
            b4csv.append([d] + row)
    csv["t7_twins"] = [["detector", "fail_type", "K", "n_disc_pairs", "n_pairs_at_risk", "share_fail_higher"]] + twcsv
    csv["t7_twins_event_aligned"] = [["detector", "fail_type", "offset_calls", "n_pairs_with_event", "n_defined",
                                      "median_diff_instantaneous", "share_positive"]] + b4csv
    t7rows = []
    for t in TYPES + ["ALL_FAILURES"]:
        for K in (10, "25%"):
            n = lk(res["stac_single"]["tw"], t, K, idx=3)
            np_ = lk(res["stac_single"]["tw"], t, K, idx=2)
            t7rows.append([t, K, f"{n}/{np_}"] + [
                f"{(lk(res[d]['tw'], t, K, idx=4) if d == 'stac_single' else seedmean(res, d, lambda r: lk(r['tw'], t, K, idx=4))[0]):.2f}"
                for d in names])
    b4rows = []
    for d in ["stac_single", "full", "safe_lstm"]:
        for t in ["grasp_fail", "misplace", "lost_object", "ALL_FAILURES"]:
            def g_(o, idx):
                if d == "stac_single":
                    return lk(res[d]["b4"], t, o, idx=idx)
                return float(np.nanmean([lk(res[f"{d}_s{s}"]["b4"], t, o, idx=idx) for s in SEEDS]))
            b4rows.append([d if d == "stac_single" else d + " (seed mean)", t] +
                          [f"{g_(o, 5):.2f} n{int(lk(res['stac_single']['b4'], t, o, idx=3))}" for o in (-5, -3, -1, 0, 1, 3, 5)])

    # ---------- answers (computed text)
    def g4(d, t, K):
        return cell(d, t, K)

    def t6v(d, t, col):
        R = [res[d]] if d == "stac_single" else [res[f"{d}_s{s}"] for s in SEEDS]
        return float(np.mean([next(x for x in r["t6"]["rows"] if x[0] == t)[col] for r in R]))

    def t6cv(d, t, g, col):
        R = [res[d]] if d == "stac_single" else [res[f"{d}_s{s}"] for s in SEEDS]
        return float(np.mean([next(x for x in r["t6"]["t6c"] if x[0] == t and x[1] == g)[col] for r in R]))

    q1 = []
    for t in ("misplace", "lost_object"):
        q1.append(f"{t}: AUROC at K=10 / 25 % stac_single {g4('stac_single', t, 10):.2f} / {g4('stac_single', t, '25%'):.2f}, "
                  f"safe_lstm {g4('safe_lstm', t, 10):.2f} / {g4('safe_lstm', t, '25%'):.2f}, safe_mlp "
                  f"{g4('safe_mlp', t, 10):.2f} / {g4('safe_mlp', t, '25%'):.2f}, full {g4('full', t, 10):.2f} / "
                  f"{g4('full', t, '25%'):.2f}; not before the clock: stac_single {t6v('stac_single', t, 4):.0f} %, "
                  f"safe_lstm {t6v('safe_lstm', t, 4):.0f} %, safe_mlp {t6v('safe_mlp', t, 4):.0f} %, full {t6v('full', t, 4):.0f} %")
    q2 = (f"pre-event excess over chance (all failures with a t_event, alarm >= 1 call / >= 2 s before the event, pp): "
          + "; ".join(f"{d} {t6cv(d, 'ALL_FAILURES', 1, 5):+.1f} / {t6cv(d, 'ALL_FAILURES', 4, 5):+.1f}" for d in names))
    q3 = ("discordant twins, share with the failing twin higher at K = 10 / 25 % (all failure types): "
          + "; ".join(f"{d} {(lk(res[d]['tw'], 'ALL_FAILURES', 10, idx=4) if d == 'stac_single' else seedmean(res, d, lambda r: lk(r['tw'], 'ALL_FAILURES', 10, idx=4))[0]):.2f} / "
                      f"{(lk(res[d]['tw'], 'ALL_FAILURES', '25%', idx=4) if d == 'stac_single' else seedmean(res, d, lambda r: lk(r['tw'], 'ALL_FAILURES', '25%', idx=4))[0]):.2f}"
                      for d in names))

    head = [f"# Failure types x LEARNED probes (F-types round 4, B3)\n",
            f"Built {time.strftime('%Y-%m-%d %H:%M')} by scripts/owntypes_probes.py. Episodes: {len(eps)} "
            f"({len(fails)} failures, labels_v3); probe scores of the F-audit all40 SEEN folds (5 folds x 3 seeds per "
            f"variant; each episode is a test episode exactly once per seed; twins share a fold). Probe cells = mean over "
            f"the 3 seeds, (in brackets) = the seed-ensemble score. Reference set everywhere = same task AND same test "
            f"fold ({len(GROUPS)} groups). stac_single recomputed on the same episodes and groups. `*` = < {A.MIN_PAIRS} "
            f"pairs. Merged types as in failure_types.md.\n",
            f"\n{mapping}\n",
            "\n## Answers (computed from the tables below)\n",
            "(1) misplace / lost_object visibility: " + " | ".join(q1) + ".\n",
            "(2) " + q2 + ".\n",
            "(3) " + q3 + ".\n"]
    md += head
    md.append("\n## P-T4: same-task, same-fold AUROC per failure type\n")
    md.append(A.fmt_table(t4rows, ["type", "K"] + names + ["pairs / (task, fold) groups / failures of the type"]))
    md.append(f"\nFold restriction for stac_single (task-only pairs as in failure_types.md vs task-and-fold pairs here): "
              f"mean change {np.mean(diff):+.3f}, range {min(diff):+.3f} .. {max(diff):+.3f} over {len(diff)} cells.\n\n")
    md.append(A.fmt_table(cmp_rows, ["type", "K", "stac_single AUROC task pairs", "pairs", "task+fold pairs", "pairs"]))
    md.append("\n## P-T6: studentised band per (task, fold) group\n")
    md.append(f"Groups with < {BAND_MIN_SUCC} successes left out: {len(sk)} of {len(GROUPS)} groups, "
              f"{sum(len(x[2]) for x in sk)} failures (" + ", ".join(f"{k} {v}" for k, v in sorted(sk_types.items())) +
              "). Clock reference per task as in failure_types.md.\n\n### Realised false-alarm rate (% of successes ever alarmed; seed mean)\n")
    md.append(A.fmt_table(fa_rows, ["detector"] + A_SUITES + ["ALL", "ALL (ensemble)", "successes evaluated"]))
    md.append("\n### Share of alarms raised at call 0 or 1 (seed mean)\n")
    md.append(A.fmt_table(early_rows, ["detector", "failures: % of alarms at call 0/1", "alarmed failures",
                                       "successes: % of alarms at call 0/1", "alarmed successes"]))
    md.append("\n### Alarm before the event / between event and clock / not before the clock (failures with a t_event)\n")
    md.append(A.fmt_table(t6rows, ["detector", "type", "n fail", "% before event", "% event..clock",
                                   "% not before clock", "median alarm - event (s)"]))
    md.append("\n### T6c: pre-event alarms against chance (same-group successes, same thresholds; bootstrap over failures)\n")
    md.append(A.fmt_table(t6c_rows, ["detector", "type", "calls before event", "n fail", "observed %", "chance %",
                                     "observed - chance (pp) [95 % CI, seed mean of the bounds]"]))
    md.append("\n## P-T5: event-aligned percentile among same-task, same-fold successes still running\n")
    md.append("Cell = median [q25, q75] (seed means for probes); n = failures with a defined rank (stac_single; the same "
              "episodes for every detector). Full grid -10..+10 in failure_types_probes_t5_event_aligned.csv; figure "
              "failure_types_fig/event_aligned_probes.{png,pdf}.\n\n")
    md.append(A.fmt_table(t5rows, ["detector", "type"] + [f"d={o:+d}" for o in (-5, -3, -1, 0, 1, 3, 5)]))
    md.append("\n## P-T7: discordant twins\n")
    md.append(A.fmt_table(t7rows, ["failing twin's type", "K", "pairs at risk / discordant pairs"] + names))
    md.append("\nEvent-aligned twin comparison: share of pairs with failing - successful > 0 of the INSTANTANEOUS score "
              "(stac_single: per-call tce) at offsets around the failing twin's event (n = pairs with both running).\n\n")
    md.append(A.fmt_table(b4rows, ["detector", "failing twin's type"] + [f"d={o:+d}" for o in (-5, -3, -1, 0, 1, 3, 5)]))
    for name, rows in csv.items():
        with open(OUT / f"failure_types_probes_{name}.csv", "w") as fh:
            for r in rows:
                fh.write(",".join(f"{x:.4f}" if isinstance(x, float) else str(x).replace(",", ";") for x in r) + "\n")
    C.atomic_write_text(OUT / "failure_types_probes.md", "\n".join(md))


GROUPS = {}

if __name__ == "__main__":
    main()
