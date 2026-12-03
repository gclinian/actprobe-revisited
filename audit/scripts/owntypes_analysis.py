"""F-types T2 + T4-T7: which failure types are visible to training-free action-space detectors among rollouts of the
SAME task, and do the scores rise before the failure event (prediction) or only after it (recognition)?

  python scripts/owntypes_analysis.py      (analysis env: source env.sh; reads labels_v3 + types_v2/features.npz)

Outputs results/own/failure_types.md, results/own/failure_types_*.csv, results/own/failure_types_fig/*.png.

Conventions
* Calls: call c covers env steps 10c..10c+9; its chunk (and every detector value at c) exists at step 10c.
  Event call c_e = floor(t_event / 10). Offsets d = c - c_e.  One call = 10 steps = 0.5 s (LIBERO control_freq 20 Hz).
* Score-so-far s(c) = running max of the per-call series over calls 0..c (for cumulative detectors = their value).
* Types with < MIN_TYPE failures over all suites are merged into `other` (decided on the current label counts).
* Same-task AUROC (T4): failures of a type vs successes of the SAME task, pairs only within a task, summed over tasks;
  |f - s| <= 1e-6 counts 0.5. At K calls: score s(K-1); successes only if still running at K (n_calls >= K);
  failures always run to the step limit. K = "25%" = floor(0.25 * step limit / 10) calls; "all" = whole episode
  (every success, its full length).
* T5: percentile rank (0-100, ties 0.5) of a failure's s(c) among s(c) of same-task successes still running at c
  (n_calls > c); undefined when fewer than MIN_REF such successes.
* T6: per task and call c, threshold = 90th percentile (numpy linear) of s(c) over same-task successes running at c
  (n_ref >= MIN_REF; later calls carry the last defined threshold forward); a success's own thresholds exclude
  the episodes of its own initial state (both noise seeds). Alarm = first c with s(c) > threshold.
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
from apdata import common as C  # noqa: E402

OUT = C.OUT
FIG = OUT / "failure_types_fig"
MIN_TYPE = 15
MIN_PAIRS = 100
MIN_REF = 5
TOL = 1e-6
SEC_PER_CALL = 10 / 20.0
OFFS = list(range(-10, 11))
KS = [5, 10, 20, "25%", "all"]
DET = ["tce", "stac_single", "neg_acm_exec", "samp_var", "samp_var_cum", "stac_multi", "stac_energy", "instr_gap",
       "neg_instr_gap", "step_index"]
INST = ["tce_inst", "samp_var_inst", "stac_energy_inst"]
QS = (0.9, 0.95, 0.98, 1.0)


def series(f, name):
    if name == "tce":
        return f["tce"]
    if name == "stac_single":
        return np.cumsum(f["tce"])
    if name == "neg_acm_exec":
        return -f["acm_exec"]
    if name == "samp_var":
        return f["samp_var"]
    if name == "samp_var_cum":
        return np.cumsum(f["samp_var"])
    if name == "stac_multi":
        return np.cumsum(f["stac_multi_inst"])
    if name == "stac_energy":
        return np.cumsum(f["stac_energy_inst"])
    if name == "instr_gap":
        return f["instr_gap"]
    if name == "neg_instr_gap":
        return -f["instr_gap"]
    if name == "step_index":
        return np.arange(len(f["tce"]), dtype=float)
    raise KeyError(name)


def so_far(f, name):
    """score-so-far (running max) for detectors; instantaneous value for the *_inst names"""
    if name == "tce_inst":
        return f["tce"]
    if name == "samp_var_inst":
        return f["samp_var"]
    if name == "stac_energy_inst":
        return f["stac_energy_inst"]
    return np.maximum.accumulate(series(f, name))


def auc_counts(F, S):
    F = np.asarray(F, float)[:, None]
    S = np.asarray(S, float)[None, :]
    gt = (F > S + TOL).sum()
    tie = (np.abs(F - S) <= TOL).sum()
    return float(gt + 0.5 * tie), F.shape[0] * S.shape[1]


def prank(x, ref):
    ref = np.asarray(ref, float)
    return 100.0 * ((ref < x - TOL).sum() + 0.5 * (np.abs(ref - x) <= TOL).sum()) / len(ref)


def fmt_table(rows, header):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def q3(v):
    v = np.asarray(v, float)
    if not len(v):
        return "-"
    a, b, c = np.quantile(v, [0.25, 0.5, 0.75])
    return f"{b:.2f} [{a:.2f}, {c:.2f}]"


def load():
    labels = [json.loads(l) for l in open(OUT / "labels_v3.jsonl") if l.strip()]
    z = np.load(OUT / "types_v2" / "features.npz")
    idx = {k: i for i, k in enumerate(z["keys"])}
    raw = [k for k in z.files if k not in ("keys", "off")]
    eps = []
    for x in labels:
        i = idx.get(x["key"])
        if i is None:
            continue
        lo, hi = int(z["off"][i]), int(z["off"][i + 1])
        x = dict(x)
        x["f"] = {k: np.asarray(z[k][lo:hi], float) for k in raw}
        x["n_calls"] = hi - lo
        eps.append(x)
    return eps, len(labels)




FA_SUF = "@first_anomaly"


def in_type(e, t):
    t = t.split("@")[0]
    if t == "ALL_FAILURES":
        return True
    return e["mtype"] == t


def ref_call(e, t):
    """event call used as reference time; for '<type>@first_anomaly' the earlier of the first anomaly (slip / drop /
    wrong contact) and t_event (whichever exists)"""
    if t.endswith(FA_SUF):
        v = [x for x in (e.get("t_first_anomaly"), e.get("t_event")) if x is not None]
        return min(v) // C.REPLAN if v else None
    return e["c_event"]


# ===================================================================================================================
# L3: lead time with a studentised band and an episode-level threshold (main T6 from labels v3 on)
BAND_MIN_SUCC = 10
BAND_Q = 0.9
LEAD_DET = ["tce", "stac_single", "stac_energy", "samp_var"]


def band_alarms(eps, by_task, det):
    """Per episode: z(c) = (s(c) - mean_ref(c)) / sd_ref(c), ref = same-task successes still running at c (>= MIN_REF),
    excluding both episodes of the episode's own initial state; sd (ddof 1) floored at 1e-6 x the pooled sd of all
    success scores-so-far of this detector; m = max_c z(c); tau = 90th pct of m over the task's successes
    (leave-own-init-out for a success, all successes for a failure); alarm = first evaluated c with z(c) > tau."""
    pool = np.concatenate([e["sf"][det] for e in eps if e["success"]])
    floor = 1e-6 * float(np.std(pool)) if len(pool) else 1e-12
    out = {}
    skipped = []
    twins = dict(succ=0, succ_twin_any=0, succ_twin_success=0)
    for task, E in by_task.items():
        S = [e for e in E if e["success"]]
        if len(S) < BAND_MIN_SUCC:
            skipped.append((task, len(S), sum(not e["success"] for e in E)))
            continue
        n_max = max(e["n_calls"] for e in E)
        z = {}
        for g in sorted({e["init"] for e in E}):
            R = [s for s in S if s["init"] != g]
            mu = np.full(n_max, np.nan)
            sd = np.full(n_max, np.nan)
            for c in range(n_max):
                v = [s["sf"][det][c] for s in R if s["n_calls"] > c]
                if len(v) >= MIN_REF:
                    mu[c] = np.mean(v)
                    sd[c] = max(float(np.std(v, ddof=1)), floor)
            for e in E:
                if e["init"] == g:
                    n = e["n_calls"]
                    z[e["key"]] = (e["sf"][det] - mu[:n]) / sd[:n]
        m = {k: (float(np.nanmax(v)) if np.isfinite(v).any() else np.nan) for k, v in z.items()}
        mS = [(s["init"], m[s["key"]]) for s in S if np.isfinite(m[s["key"]])]
        lens = [(s["init"], s["n_calls"]) for s in S]
        clock_all = int(math.ceil(np.quantile([v for _, v in lens], BAND_Q)))
        tau_all = float(np.quantile([v for _, v in mS], BAND_Q)) if mS else np.nan
        for e in E:
            if e["success"]:
                ref = [v for i, v in mS if i != e["init"]]
                tau = float(np.quantile(ref, BAND_Q)) if len(ref) else np.nan
                twins["succ"] += 1
                tw = [x for x in E if x["init"] == e["init"] and x["key"] != e["key"]]
                twins["succ_twin_any"] += int(bool(tw))
                twins["succ_twin_success"] += int(any(x["success"] for x in tw))
                c_clock = int(math.ceil(np.quantile([v for i, v in lens if i != e["init"]], BAND_Q)))
            else:
                tau = tau_all
                c_clock = clock_all
            zz = z[e["key"]]
            hit = np.flatnonzero(np.isfinite(zz) & (zz > tau)) if np.isfinite(tau) else np.array([], int)
            # timer: alarm at call c_clock if the episode is still running then (it has run longer than t_clock calls)
            out[e["key"]] = dict(t_alarm=int(hit[0]) if len(hit) else None, m=m[e["key"]], tau=tau, c_clock=c_clock,
                                 timer=c_clock if e["n_calls"] > c_clock else None)
    return out, skipped, twins


def band_tables(eps, by_task, types, suites):
    rows, fa_rows, info, clock_rows = [], [], {}, []
    tx = [x for t in types + ["ALL_FAILURES"] for x in (t, t + FA_SUF)]
    for det in DET:
        al, skipped, twins = band_alarms(eps, by_task, det)
        sk_tasks = {t for t, _, _ in skipped}
        info[det] = dict(skipped=skipped, twins=twins,
                         skipped_by_type=Counter(e["mtype"] for e in eps if not e["success"] and e["task"] in sk_tasks),
                         skipped_by_type_event=Counter(e["mtype"] for e in eps if not e["success"] and e["task"] in sk_tasks
                                                       and e["c_event"] is not None))
        if det == DET[0]:
            for b in suites + ["ALL"]:
                Sx = [e for e in eps if e["success"] and e["key"] in al and (b == "ALL" or e["bench"] == b)]
                if Sx:
                    info["timer_fa"] = info.get("timer_fa", {})
                    info["timer_fa"][b] = (len(Sx), 100 * np.mean([al[e["key"]]["timer"] is not None for e in Sx]))
        for b in ["ALL"]:
            Sx = [e for e in eps if e["success"] and e["key"] in al]
            uni = 100 * np.mean([al[e["key"]]["timer"] is not None or al[e["key"]]["t_alarm"] is not None for e in Sx])
            info.setdefault("union_fa", {})[det] = uni
        # T6c: pre-event alarms against chance (same-task successes, same leave-own-init-out thresholds)
        if det in LEAD_DET:
            rng = np.random.default_rng(0)
            succ_by_task = defaultdict(list)
            for e in eps:
                if e["success"] and e["key"] in al:
                    succ_by_task[e["task"]].append(al[e["key"]]["t_alarm"])
            for t in types + ["ALL_FAILURES"]:
                F = [e for e in eps if not e["success"] and e["key"] in al and e["c_event"] is not None and in_type(e, t)]
                if not F:
                    continue
                for g in (1, 2, 4):  # alarm at a call <= c_e - g (g = 1: any call before the event call)
                    obs = np.array([float(al[e["key"]]["t_alarm"] is not None and al[e["key"]]["t_alarm"] <= e["c_event"] - g)
                                    for e in F])
                    ch = np.array([np.mean([a_ is not None and a_ <= e["c_event"] - g for a_ in succ_by_task[e["task"]]])
                                   for e in F])
                    dif = obs - ch
                    bo = [dif[rng.integers(0, len(F), len(F))].mean() for _ in range(2000)]
                    lo, hi = np.quantile(bo, [0.025, 0.975])
                    info.setdefault("t6c", []).append([det, t, g, len(F), 100 * obs.mean(), 100 * ch.mean(),
                                                       100 * dif.mean(), 100 * lo, 100 * hi])
        # clock reference table (whole episode)
        for t in tx:
            F = [e for e in eps if not e["success"] and e["key"] in al and in_type(e, t) and ref_call(e, t) is not None]
            if not F:
                continue
            n = len(F)
            a_ = b_ = c_ = cu = 0
            ce_le = 0
            dce, dca = [], []
            for e in F:
                ta, cc, ce = al[e["key"]]["t_alarm"], al[e["key"]]["c_clock"], ref_call(e, t)
                dce.append((cc - ce) * SEC_PER_CALL)
                ce_le += int(cc <= ce)
                if ta is None or ta >= cc:
                    c_ += 1
                elif ta < ce:
                    a_ += 1
                    dca.append((cc - ta) * SEC_PER_CALL)
                else:
                    b_ += 1
                    dca.append((cc - ta) * SEC_PER_CALL)
                tu = min([x for x in (ta, al[e["key"]]["timer"]) if x is not None], default=None)
                cu += int(tu is None or tu > cc)
            clock_rows.append([det, t, n, 100 * a_ / n, 100 * b_ / n, 100 * c_ / n, 100 * cu / n, 100 * ce_le / n,
                               float(np.median(dce)), float(np.median(dca)) if dca else float("nan")])
        for b in suites + ["ALL"]:
            Sx = [e for e in eps if e["success"] and e["key"] in al and (b == "ALL" or e["bench"] == b)]
            if Sx:
                k25 = lambda e: int(math.floor(0.25 * e["max_steps"] / C.REPLAN))  # noqa: E731
                fa = 100 * np.mean([al[e["key"]]["t_alarm"] is not None for e in Sx])
                fa25 = 100 * np.mean([al[e["key"]]["t_alarm"] is not None and al[e["key"]]["t_alarm"] < k25(e) for e in Sx])
                fa_rows.append([det, b, len(Sx), fa, fa25])
        for window in ("whole", "first25"):
            for t in tx:
                F = [e for e in eps if not e["success"] and e["key"] in al and ref_call(e, t) is not None and in_type(e, t)]
                if not F:
                    continue
                d = []
                for e in F:
                    ta = al[e["key"]]["t_alarm"]
                    if ta is not None and window == "first25" and ta >= int(math.floor(0.25 * e["max_steps"] / C.REPLAN)):
                        ta = None
                    d.append(None if ta is None else ta - ref_call(e, t))
                dd = np.array([x for x in d if x is not None], float)
                n = len(F)
                qq = np.quantile(dd, [0.25, 0.5, 0.75]) * SEC_PER_CALL if len(dd) else [np.nan] * 3
                rows.append([det, window, t, n, 100 * (dd < 0).sum() / n, 100 * ((dd >= 0) & (dd <= 5)).sum() / n,
                             100 * (dd > 5).sum() / n, 100 * (n - len(dd)) / n, qq[1], qq[0], qq[2]])
    return rows, fa_rows, info, clock_rows


def main_figure(t5, types_main):
    """L4: event-aligned median percentile (stac_single, stac_energy), offsets in seconds, n >= 15 per point."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Okabe-Ito (colour-blind safe), fixed order per type; markers + line styles as a second encoding
    sty = {"grasp_fail": ("#0072B2", "o", "-"), "lost_object": ("#E69F00", "s", "--"),
           "misplace": ("#009E73", "^", "-."), "wrong_object": ("#CC79A7", "D", ":")}
    lk = {(r[0], r[1], r[2]): r for r in t5}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True)
    for ax, det, title in zip(axes, ["stac_single", "stac_energy"], ["stac_single (cumulative TCE)", "stac_energy"]):
        for t in types_main:
            col, mk, ls = sty[t]
            pts = [lk[(det, t, o)] for o in OFFS if (det, t, o) in lk and lk[(det, t, o)][3] >= 15]
            if not pts:
                continue
            x = np.array([r[2] * SEC_PER_CALL for r in pts])
            ax.fill_between(x, [r[6] for r in pts], [r[7] for r in pts], color=col, alpha=0.15, lw=0)
            nmin = min(r[3] for r in pts)
            ax.plot(x, [r[5] for r in pts], ls=ls, marker=mk, ms=3.5, lw=1.6, color=col,
                    label=f"{t.replace('_', ' ')} (n \u2265 {nmin})" if det == "stac_single" else None)
        ax.axhline(50, color="0.45", lw=0.8, ls="--")
        ax.axvline(0, color="0.2", lw=0.8)
        ax.set_xlim(-5.2, 5.2)
        ax.set_ylim(0, 100)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("time from failure event (s)", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(axis="y", color="0.9", lw=0.5)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("percentile among same-task\nsuccesses still running", fontsize=8)
    fig.legend(loc="lower center", ncol=4, fontsize=7, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"event_aligned_main.{ext}", dpi=300)
    plt.close(fig)


def main():
    t0 = time.time()
    FIG.mkdir(parents=True, exist_ok=True)
    eps, n_lab = load()
    fails = [e for e in eps if not e["success"]]
    raw_cnt = Counter(e["type"] for e in fails)
    keep = {t for t, n in raw_cnt.items() if n >= MIN_TYPE and t != "other"}
    for e in eps:
        e["mtype"] = "success" if e["success"] else (e["type"] if e["type"] in keep else "other")
        e["c_event"] = None if e.get("t_event") is None else int(e["t_event"]) // C.REPLAN
        e["c_ref"] = e["c_event"] if e["c_event"] is not None else (None if e["success"] else int(e["t_fail"]) // C.REPLAN)
    types = sorted(keep, key=lambda t: -raw_cnt[t]) + ["other"]
    suites = [b for b in C.BENCH_ORDER if any(e["bench"] == b for e in eps)]
    by_task = defaultdict(list)
    for e in eps:
        by_task[e["task"]].append(e)
    for e in eps:
        e["sf"] = {d: so_far(e["f"], d) for d in DET + INST}
    md = []
    csv = {}

    # ------------------------------------------------------------------ counts
    cnt_rows = []
    for b in suites + ["ALL"]:
        E = [e for e in eps if b == "ALL" or e["bench"] == b]
        c = Counter(e["mtype"] for e in E)
        cr = Counter(e["type"] for e in E if not e["success"])
        cnt_rows.append([b, len(E), c["success"], len(E) - c["success"]] + [c.get(t, 0) for t in types] +
                        ["; ".join(f"{k} {v}" for k, v in sorted(cr.items()) if k not in keep)])
    md.append("## Episodes and failure types per suite (labels_v3)\n")
    md.append(fmt_table(cnt_rows, ["suite", "episodes", "successes", "failures"] + types +
                        ["raw types merged into other"]))
    csv["counts"] = [["suite", "episodes", "successes", "failures"] + types] + [r[:-1] for r in cnt_rows]

    # ------------------------------------------------------------------ T2 event times
    clock = {}
    for task, E in by_task.items():
        S = [e for e in E if e["success"]]
        if S:
            clock[task] = int(math.ceil(np.quantile([e["n_calls"] for e in S], 0.9)))
    t2 = []
    for b in suites + ["ALL"]:
        for t in types:
            F = [e for e in fails if e["mtype"] == t and (b == "ALL" or e["bench"] == b)]
            if not F:
                continue
            ev = [e for e in F if e["t_event"] is not None]
            r = np.array([e["t_event"] / e["max_steps"] for e in ev])
            bases = Counter(e["t_event_basis"] for e in F)
            fa = [e for e in F if e.get("t_first_anomaly") is not None]
            ck = [clock[e["task"]] * C.REPLAN / e["max_steps"] for e in F if clock.get(e["task"]) is not None]
            t2.append([b, t, len(F), len(ev), len(F) - len(ev),
                       q3(r) if len(r) else "-",
                       f"{q3([e['t_first_anomaly'] / e['max_steps'] for e in fa]) if fa else '-'} (n={len(fa)}; earlier than t_event: "
                       f"{sum(1 for e in fa if e.get('t_event') is not None and e['t_first_anomaly'] < e['t_event'])})",
                       f"{q3(ck) if ck else '-'} (n={len(ck)})",
                       q3([e["t_fail"] / e["max_steps"] for e in F]),
                       "; ".join(f"{k} ({v})" for k, v in bases.most_common())])
    csv["t2_events"] = [["suite", "type", "n", "with_event", "no_event", "t_event_over_limit_median_q25_q75",
                         "t_first_anomaly_over_limit", "t_clock_over_limit", "t_fail_over_limit_median_q25_q75", "bases"]] + t2

    # ------------------------------------------------------------------ T4 same-task AUROC
    def Kc(e, K):
        if K == "all":
            return None
        if K == "25%":
            return int(math.floor(0.25 * e["max_steps"] / C.REPLAN))
        return int(K)

    t4 = []
    for b in suites + ["ALL"]:
        for t in types + ["ALL_FAILURES"]:
            for d in DET:
                for K in KS:
                    num = den = 0.0
                    ntask = nf = 0
                    ns = set()
                    for task, E in by_task.items():
                        if b != "ALL" and E[0]["bench"] != b:
                            continue
                        F = [e for e in E if not e["success"] and (t == "ALL_FAILURES" or e["mtype"] == t)]
                        if not F:
                            continue
                        k = Kc(E[0], K)
                        S = [e for e in E if e["success"] and (k is None or e["n_calls"] >= k)]
                        F = [e for e in F if k is None or e["n_calls"] >= k]
                        if not F or not S:
                            continue
                        fs = [e["sf"][d][-1 if k is None else k - 1] for e in F]
                        ss = [e["sf"][d][-1 if k is None else k - 1] for e in S]
                        a, n = auc_counts(fs, ss)
                        num += a
                        den += n
                        ntask += 1
                        nf += len(F)
                        ns.update(e["key"] for e in S)
                    t4.append([b, t, d, K, (num / den) if den else float("nan"), int(den), ntask, nf, len(ns)])
    csv["t4_auroc"] = [["suite", "type", "detector", "K", "auroc", "n_pairs", "n_tasks", "n_fail", "n_succ_at_risk"]] + t4

    def t4_md(b, Ksel):
        rows = []
        look = {(r[1], r[2], r[3]): r for r in t4 if r[0] == b}
        for t in types + ["ALL_FAILURES"]:
            for K in Ksel:
                rr = [t, K]
                for d in DET:
                    r = look.get((t, d, K))
                    if r is None or not r[5]:
                        rr.append("-")
                    else:
                        rr.append(f"{r[4]:.2f}" + ("*" if r[5] < MIN_PAIRS else ""))
                r0 = look.get((t, DET[0], K))
                rr.append(f"{r0[5]} / {r0[6]} / {r0[7]} / {r0[8]}" if r0 else "-")
                rows.append(rr)
        return fmt_table(rows, ["type", "K"] + DET + ["pairs / tasks / fail / succ at risk"])

    # ------------------------------------------------------------------ T5 event-aligned percentile ranks
    t5 = []
    curves = {}
    for d in DET + INST:
        for t in types + ["misplace" + FA_SUF]:
            F = [e for e in fails if in_type(e, t) and ref_call(e, t) is not None]
            vals = defaultdict(list)
            for e in F:
                S = [s for s in by_task[e["task"]] if s["success"]]
                for o in OFFS:
                    c = ref_call(e, t) + o
                    if c < 0 or c >= e["n_calls"]:
                        continue
                    ref = [s["sf"][d][c] for s in S if s["n_calls"] > c]
                    if len(ref) < MIN_REF:
                        continue
                    vals[o].append(prank(e["sf"][d][c], ref))
            for o in OFFS:
                v = np.array(vals[o])
                if len(v):
                    q = np.quantile(v, [0.25, 0.5, 0.75])
                    t5.append([d, t, o, len(v), len(F), q[1], q[0], q[2], float((v > 90).mean())])
                else:
                    t5.append([d, t, o, 0, len(F), float("nan"), float("nan"), float("nan"), float("nan")])
            curves[(d, t)] = t5[-len(OFFS):]
    csv["t5_event_aligned"] = [["detector", "type", "offset_calls", "n_defined", "n_fail_with_event", "median_prank",
                                "q25", "q75", "frac_above_90"]] + t5
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        cols = plt.rcParams["axes.prop_cycle"].by_key()["color"]
        for d in DET + INST:
            fig, ax = plt.subplots(figsize=(7, 4.2))
            for i, t in enumerate(types):
                rows = [r for r in curves[(d, t)] if r[3] > 0]
                if not rows:
                    continue
                x = [r[2] for r in rows]
                ax.plot(x, [r[5] for r in rows], "-o", ms=3, color=cols[i % len(cols)],
                        label=f"{t} (n<={max(r[3] for r in rows)})")
                ax.fill_between(x, [r[6] for r in rows], [r[7] for r in rows], color=cols[i % len(cols)], alpha=0.15)
            ax.axhline(50, color="gray", lw=0.8, ls="--")
            ax.axhline(90, color="gray", lw=0.8, ls=":")
            ax.axvline(0, color="k", lw=0.8)
            ax.set_xlabel("offset d = call - event call")
            ax.set_ylabel("percentile among same-task successes running")
            ax.set_ylim(0, 100)
            ax.set_title(f"{d}: median and IQR over failures (all suites)")
            ax.legend(fontsize=7, loc="lower right")
            fig.tight_layout()
            fig.savefig(FIG / f"{d}.png", dpi=110)
            plt.close(fig)
    except Exception as ex:  # noqa: BLE001
        print("figure error", ex)

    # ------------------------------------------------------------------ T6 lead time
    def thresholds(S_list, n_max, exclude_init=None, qs=(0.9,)):
        thr = np.full((len(qs), n_max), np.nan)
        last = np.full(len(qs), np.nan)
        for c in range(n_max):
            ref = [s for s in S_list if s["n_calls"] > c and (exclude_init is None or s["init"] != exclude_init)]
            if len(ref) >= MIN_REF:
                last = np.quantile([s["_sc"][c] for s in ref], qs)
            thr[:, c] = last
        return thr

    t6_rows = []
    per_ep = []
    per_ep_q = []
    for d in DET:
        for task, E in by_task.items():
            S = [e for e in E if e["success"]]
            for e in E:
                e["_sc"] = e["sf"][d]
            n_max = max(e["n_calls"] for e in E)
            thr_f = thresholds(S, n_max, qs=QS)
            for e in E:
                thr_all = thr_f if not e["success"] else thresholds(S, e["n_calls"], exclude_init=e["init"], qs=QS)
                sc = e["_sc"]
                for qi, qv in enumerate(QS):
                    thr = thr_all[qi]
                    ok = ~np.isnan(thr[:len(sc)])
                    hit = np.flatnonzero(ok & (sc > thr[:len(sc)]))
                    ta = int(hit[0]) if len(hit) else None
                    rec = dict(det=d, q=qv, key=e["key"], bench=e["bench"], task=task, mtype=e["mtype"],
                               success=e["success"], t_alarm=ta, c_ref=e["c_ref"], c_event=e["c_event"],
                               thr_defined=bool(ok.any()))
                    (per_ep if qv == 0.9 else per_ep_q).append(rec)
                    if qv == 0.9:
                        per_ep_q.append(rec)
    for subset in ("all", "event_only"):
        for b in suites + ["ALL"]:
            for d in DET:
                P = [p for p in per_ep if p["det"] == d and (b == "ALL" or p["bench"] == b)]
                Sx = [p for p in P if p["success"] and p["thr_defined"]]
                fa = float(np.mean([p["t_alarm"] is not None for p in Sx])) if Sx else float("nan")
                for t in types + ["ALL_FAILURES"]:
                    F = [p for p in P if not p["success"] and (t == "ALL_FAILURES" or p["mtype"] == t) and p["thr_defined"]]
                    if subset == "event_only":
                        F = [p for p in F if p["c_event"] is not None]
                    if not F:
                        continue
                    diff = [p["t_alarm"] - p["c_ref"] for p in F if p["t_alarm"] is not None]
                    n = len(F)
                    before = sum(x < 0 for x in diff)
                    w05 = sum(0 <= x <= 5 for x in diff)
                    later = sum(x > 5 for x in diff)
                    never = n - len(diff)
                    med = float(np.median(diff)) if diff else float("nan")
                    t6_rows.append([subset, b, d, t, n, 100 * before / n, 100 * w05 / n, 100 * later / n,
                                    100 * never / n, med, med * SEC_PER_CALL, 100 * fa, len(Sx)])
    csv["t6_lead_time"] = [["subset", "suite", "detector", "type", "n_fail", "pct_before", "pct_0_5_after",
                            "pct_later", "pct_never", "median_alarm_minus_event_calls", "median_seconds",
                            "pct_successes_alarmed", "n_successes"]] + t6_rows
    n_skip = sum(1 for p in per_ep if p["det"] == DET[0] and not p["success"] and not p["thr_defined"])
    # T6b (addition): per detector the smallest per-call quantile q in QS whose realised success alarm rate
    # (leave-own-init-out) is <= 10 % over all suites (else the largest q), deadline-free subset
    t6b = []
    for d in DET:
        chosen = None
        fas = {}
        for qv in QS:
            Sx = [p for p in per_ep_q if p["det"] == d and p["q"] == qv and p["success"] and p["thr_defined"]]
            fas[qv] = float(np.mean([p["t_alarm"] is not None for p in Sx])) if Sx else float("nan")
            if chosen is None and fas[qv] <= 0.10:
                chosen = qv
        if chosen is None:
            chosen = QS[-1]
        P = [p for p in per_ep_q if p["det"] == d and p["q"] == chosen]
        for t in types + ["ALL_FAILURES"]:
            F = [p for p in P if not p["success"] and (t == "ALL_FAILURES" or p["mtype"] == t) and p["thr_defined"]
                 and p["c_event"] is not None]
            if not F:
                continue
            diff = [p["t_alarm"] - p["c_ref"] for p in F if p["t_alarm"] is not None]
            n = len(F)
            med = float(np.median(diff)) if diff else float("nan")
            t6b.append([d, chosen, t, n, 100 * sum(x < 0 for x in diff) / n, 100 * sum(0 <= x <= 5 for x in diff) / n,
                        100 * sum(x > 5 for x in diff) / n, 100 * (n - len(diff)) / n, med, med * SEC_PER_CALL,
                        100 * fas[chosen], " ".join(f"{qv}:{100 * fas[qv]:.0f}%" for qv in QS)])
    csv["t6b_calibrated"] = [["detector", "q", "type", "n_fail", "pct_before", "pct_0_5_after", "pct_later",
                              "pct_never", "median_calls", "median_seconds", "pct_successes_alarmed",
                              "success_alarm_rate_per_q"]] + t6b

    # ------------------------------------------------------------------ L3 band lead time, L4 figure
    brows, bfa, binfo, crows = band_tables(eps, by_task, types, suites)
    csv["t6_band_clock_reference"] = [["detector", "type", "n_fail", "pct_a_before_event", "pct_b_event_to_clock",
                                       "pct_c_not_before_clock", "pct_c_union_detector_or_timer", "pct_clock_not_after_event",
                                       "median_clock_minus_event_s", "median_clock_minus_alarm_s"]] + crows
    csv["t6_band_lead_time"] = [["detector", "window", "type", "n_fail_with_event", "pct_before", "pct_0_5_after",
                                 "pct_later", "pct_never", "median_s", "q25_s", "q75_s"]] + brows
    csv["t6_band_false_alarms"] = [["detector", "suite", "n_successes", "pct_alarmed", "pct_alarmed_in_first25"]] + bfa
    try:
        main_figure(t5, [t for t in ["grasp_fail", "lost_object", "misplace", "wrong_object"] if t in types])
    except Exception as ex:  # noqa: BLE001
        print("main figure error", ex)

    # ------------------------------------------------------------------ write csv
    for name, rows in csv.items():
        with open(OUT / f"failure_types_{name}.csv", "w") as fh:
            for r in rows:
                fh.write(",".join(f"{x:.4f}" if isinstance(x, float) else str(x).replace(",", ";") for x in r) + "\n")

    # ------------------------------------------------------------------ markdown
    head = [f"# Failure types x training-free action-space detectors (F-types)\n",
            f"Built {time.strftime('%Y-%m-%d %H:%M')} by scripts/owntypes_analysis.py (one command: "
            f"`bash scripts/owntypes_pipeline.sh`). Episodes: {len(eps)} with labels_v3 + detector features "
            f"({len(fails)} failures). **Interim unless the campaign shows 4000/4000.** Types with < {MIN_TYPE} "
            f"failures over all suites are merged into `other`. `*` = fewer than {MIN_PAIRS} within-task pairs. "
            f"One policy call = 10 env steps = {SEC_PER_CALL} s (LIBERO control_freq 20 Hz). All detectors in real "
            f"action units (chunks_env).\n"]
    body = []
    body += md
    body.append("\n## T2: event times (t_event = physical event, never a deadline) relative to the step limit\n")
    body.append("Cell = median [q25, q75] of t_event / step limit over failures with an event; t_fail (v1 semantics, "
                "may be a deadline) for comparison.\n")
    body.append("t_first_anomaly = first slip / drop of a goal object or first wrong-object / non-goal-fixture contact; "
                "t_clock = the task's 90th percentile of successful episode lengths (calls, rounded up) x 10 steps, "
                "all successes of the task (tasks without successes: none).\n\n")
    body.append(fmt_table(t2, ["suite", "type", "n", "with t_event", "no_event", "t_event / limit",
                               "t_first_anomaly / limit", "t_clock / limit", "t_fail / limit", "t_event basis (count)"]))
    for b in ["ALL"] + suites:
        body.append(f"\n## T4: same-task AUROC, {b}, K = 10 calls and K = 25 % of the step limit\n")
        body.append(t4_md(b, [10, "25%"]))
    body.append("\n## T4 (all suites), all K\n")
    body.append(t4_md("ALL", KS))
    body.append("\nK in calls (score at call K-1); 25% = floor(0.25 x limit / 10) = 12 (libero_10), 5 (spatial), 7 "
                "(goal, object); all = whole episode, which for step_index only measures episode length (failures "
                "always run to the limit). Successes shorter than K drop out (at-risk), so at large K the reference "
                "set is the slow successes.\n")
    # T5 table
    body.append("\n## T5: event-aligned percentile rank among same-task successes still running (all suites)\n")
    body.append(f"Cell = median [q25, q75] percentile rank at offset d (calls) over failures with t_event; n = failures "
                f"with a defined rank (>= {MIN_REF} same-task successes still running at that call). Full grid "
                f"d = -10..+10 in failure_types_t5_event_aligned.csv; plots in failure_types_fig/<detector>.png.\n")
    dsel = [-10, -5, -3, -1, 0, 1, 3, 5, 10]
    lk = {(r[0], r[1], r[2]): r for r in t5}
    rows = []
    for d in DET + INST:
        for t in types + ["misplace" + FA_SUF]:
            rr = [d, t]
            for o in dsel:
                r = lk[(d, t, o)]
                rr.append("-" if r[3] == 0 else f"{r[5]:.0f} [{r[6]:.0f},{r[7]:.0f}] n{r[3]}")
            rows.append(rr)
    body.append(fmt_table(rows, ["detector", "type"] + [f"d={o}" for o in dsel]))
    # T6 (L3, main)
    body.append("\n## T6: lead time with a studentised band and an honest episode-level false-alarm rate (failures with a t_event, all suites)\n")
    sk = binfo[DET[0]]["skipped"]
    tw = binfo[DET[0]]["twins"]
    body.append(f"Per task and detector: z(c) = (s(c) - mean_ref(c)) / sd_ref(c), ref = score-so-far at call c of the same-task "
                f"successes still running at c, without both episodes of the episode's own initial state (evaluated only "
                f"with >= {MIN_REF} such successes; sd floor 1e-6 x pooled sd); m = max_c z(c); tau = {int(100 * BAND_Q)}th "
                f"percentile of m over the task's successes (leave-own-initial-state-out for each success; all successes "
                f"for failures); alarm = first evaluated c with z(c) > tau. Tasks with < {BAND_MIN_SUCC} successes left "
                f"out: {len(sk)} tasks ({sum(x[2] for x in sk)} failures): "
                + ", ".join(f"{C.task_short(t)[:40]} ({ns} succ)" for t, ns, nf in sk) + ". "
                f"Successes used: {tw['succ']}; with a twin episode (same initial state, other noise seed): "
                f"{tw['succ_twin_any']}; twin also a success (so excluded from the reference): {tw['succ_twin_success']}. "
                f"before = alarm call < event call; 0-5 = the event call or 1-5 calls after (the event call's chunk is "
                f"produced at step 10c, up to 9 steps before the event). Times in s (1 call = {SEC_PER_CALL} s).\n")
    body.append("\n### Realised false-alarm rate (% of successes that ever alarm)\n")
    fr = defaultdict(dict)
    for r in bfa:
        fr[r[0]][r[1]] = f"{r[3]:.1f} ({r[4]:.1f})"
    body.append(fmt_table([[d] + [fr[d].get(b, "-") for b in suites + ["ALL"]] for d in DET],
                          ["detector"] + suites + ["ALL"]) + "\nCell = whole episode (alarm within the first 25 % of the step limit).\n")
    for window, title in (("whole", "alarms anywhere in the episode"),
                          ("first25", "only alarms raised before the first 25 % of the step limit ends (later alarms count as never)")):
        body.append(f"\n### {title}\n")
        rr = [[r[0], r[2], r[3], f"{r[4]:.0f}", f"{r[5]:.0f}", f"{r[6]:.0f}", f"{r[7]:.0f}",
               "-" if math.isnan(r[8]) else f"{r[8]:+.1f} [{r[9]:+.1f}, {r[10]:+.1f}]"]
              for r in brows if r[1] == window and (r[0] in LEAD_DET or window == "whole")]
        body.append(fmt_table(rr, ["detector", "type", "n fail", "% before event", "% event call / 1-5 after", "% later",
                                   "% never", "alarm - event, s: median [q25, q75]"]))
    tf = binfo.get("timer_fa", {})
    body.append("\n### Clock reference (timer) and the band detectors\n")
    body.append(f"t_clock = per task the {int(100 * BAND_Q)}th percentile of the successful episodes' lengths in calls "
                f"(leave-own-initial-state-out for successes, all successes for failures); the timer alarms at call "
                f"ceil(t_clock) if the episode is still running. Realised timer false-alarm rate (% of successes still "
                f"running at ceil(t_clock)): " + ", ".join(f"{b} {v[1]:.1f} % (n={v[0]})" for b, v in tf.items()) +
                ". Union 'detector OR timer' success alarm rate: " +
                ", ".join(f"{d} {v:.1f} %" for d, v in binfo.get("union_fa", {}).items() if d in LEAD_DET) + ".\n\n"
                "(a) detector alarm before the event (and before the clock); (b) detector alarm at/after the event call "
                "but before the clock; (c) no detector alarm before the clock (the timer catches these at the same "
                "false-alarm level, no later); (c-union) = (c) for the alarm 'detector OR timer' (sanity check, must be "
                "0); 'clock <= event' = failures whose clock call is not after the event call. Reference = t_event "
                f"(rows <type>@first_anomaly: the earlier of t_first_anomaly and t_event). Failures left out (tasks with "
                f"< {BAND_MIN_SUCC} successes), by type: " + ", ".join(f"{k} {v}" for k, v in sorted(binfo[DET[0]]['skipped_by_type'].items())) +
                " (with a t_event: " + ", ".join(f"{k} {v}" for k, v in sorted(binfo[DET[0]]['skipped_by_type_event'].items())) + ").\n")
    body.append(fmt_table([[r[0], r[1], r[2], f"{r[3]:.0f}", f"{r[4]:.0f}", f"{r[5]:.0f}", f"{r[6]:.0f}", f"{r[7]:.0f}",
                            f"{r[8]:+.1f}", "-" if math.isnan(r[9]) else f"{r[9]:+.1f}"] for r in crows if r[0] in LEAD_DET],
                          ["detector", "type", "n fail", "(a) % before event", "(b) % event..clock", "(c) % not before clock",
                           "(c-union) %", "% clock <= event", "median clock - event (s)", "median clock - alarm (s)"]))
    t6c = binfo.get("t6c", [])
    with open(OUT / "failure_types_t6c_pre_event_vs_chance.csv", "w") as fh:
        for r in [["detector", "type", "min_calls_before_event", "n_fail", "observed_pct", "chance_pct", "diff_pct",
                   "diff_ci_lo", "diff_ci_hi"]] + t6c:
            fh.write(",".join(f"{x:.4f}" if isinstance(x, float) else str(x) for x in r) + "\n")
    body.append("\n### T6c: pre-event alarms against chance\n")
    body.append("Observed = % of failures (with a t_event, tasks with >= 10 successes) whose band alarm comes at a call "
                "<= c_e - g (g = 1: any call before the event call; g = 2: >= 1 s before; g = 4: >= 2 s before). Chance = "
                "for each such failure, the share of the SAME task's successes (their own leave-own-initial-state-out "
                "thresholds; successes that ended before c_e count with whatever they did while running) that alarmed at a "
                "call <= c_e - g, averaged over the failures = the expected % if the failing rollouts behaved like "
                "successes up to the event. Difference with a 95 % bootstrap interval over failures (2000 resamples).\n\n")
    body.append(fmt_table([[r[0], r[1], f">= {r[2]} call{'s' if r[2] > 1 else ''} ({r[2] * SEC_PER_CALL:.1f} s)", r[3],
                            f"{r[4]:.1f}", f"{r[5]:.1f}", f"{r[6]:+.1f} [{r[7]:+.1f}, {r[8]:+.1f}]"] for r in t6c],
                          ["detector", "type", "alarm before the event call by", "n fail", "observed %", "chance %",
                           "observed - chance (pp) [95 % CI]"]))
    body.append("\nFigure: failure_types_fig/event_aligned_main.{png,pdf} (T5 medians / IQR for stac_single and stac_energy, "
                "points with >= 15 failures).\n")
    body.append("\n# Appendix: earlier lead-time rules (v2 report)\n")
    # T6 (old)
    for subset, title in (("all", "all failures (reference time = t_event, else the v1 t_fail, which may be a deadline)"),
                          ("event_only", "deadline-free subset (failures with a t_event only)")):
        body.append(f"\n## Appendix A: lead time, per-call 90th-percentile rule, {title}, all suites\n")
        rows = []
        for r in t6_rows:
            if r[0] == subset and r[1] == "ALL":
                rows.append([r[2], r[3], r[4], f"{r[5]:.0f}", f"{r[6]:.0f}", f"{r[7]:.0f}", f"{r[8]:.0f}",
                             f"{r[9]:+.1f}" if not math.isnan(r[9]) else "-",
                             f"{r[10]:+.1f}" if not math.isnan(r[10]) else "-", f"{r[11]:.0f}"])
        body.append(fmt_table(rows, ["detector", "type", "n fail", "% before event", "% 0-5 calls after",
                                     "% later", "% never", "median alarm - event (calls)", "(s)",
                                     "% successes ever alarmed"]))
    body.append(f"\nThreshold: per task and call, 90th percentile of same-task successes still running (>= {MIN_REF}; "
                f"carried forward after that); successes use thresholds without their own initial state's episodes. "
                f"'before' = alarm call < event call (an alarm in the event call itself counts as 0 and happens at "
                f"step 10c, i.e. up to 9 steps before the event step). Failures in tasks with < {MIN_REF} successes "
                f"have no threshold and are left out ({n_skip} failures). Per-suite rows in failure_types_t6_lead_time.csv.\n")
    _fa = [r[11] for r in t6_rows if r[0] == "all" and r[1] == "ALL" and r[3] == "ALL_FAILURES" and r[2] != "step_index"]
    fa_rng = f"{min(_fa):.0f}-{max(_fa):.0f} %" if _fa else "?"
    body.append("\n## Appendix B: lead time with a threshold calibrated to <= 10 % alarmed successes, deadline-free subset, all suites\n")
    body.append("The 90th-percentile-per-call rule of appendix A alarms " + fa_rng + " of the successes at least once (multiplicity over "
                "calls; step_index excluded), which makes 'before the event' cheap. Here, per detector, the per-call quantile q is raised to "
                "the smallest of " + ", ".join(str(q) for q in QS) + " whose realised (leave-own-init-out) success "
                "alarm rate over all suites is <= 10 % (q = 1.0 = the maximum of the other successes; if even that "
                "exceeds 10 %, q = 1.0 is used and its rate shown).\n")
    body.append(fmt_table([[r[0], r[1], r[2], r[3], f"{r[4]:.0f}", f"{r[5]:.0f}", f"{r[6]:.0f}", f"{r[7]:.0f}",
                            f"{r[8]:+.1f}" if not math.isnan(r[8]) else "-", f"{r[9]:+.1f}" if not math.isnan(r[9]) else "-",
                            f"{r[10]:.0f}", r[11]] for r in t6b],
                          ["detector", "q", "type", "n fail", "% before event", "% 0-5 calls after", "% later", "% never",
                           "median alarm - event (calls)", "(s)", "% successes ever alarmed", "success alarm % per q"]))
    extra = OUT / "failure_types_labelchecks.md"
    if extra.exists():
        body.append("\n" + extra.read_text())
    C.atomic_write_text(OUT / "failure_types.md", "\n".join(head + body))
    print(f"[{time.strftime('%H:%M:%S')}] failure_types.md: {len(eps)} eps ({len(fails)} fail), types {types}; "
          f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
