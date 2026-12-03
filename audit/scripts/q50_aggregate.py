"""[exp-Q50] Aggregates scratch/q50/jobs/*.pkl -> results/method/q50_agg.json (every number), Q50 / Q50b tables.

  env/bin/python -B scripts/q50_aggregate.py
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402

RUN = L.RUN
JOBS = RUN / "scratch/q50/jobs"
ROWS = ["gate+timer", "gate+timer+stack evidence", "gate+timer+STAC", "gate+timer+ActProbe"]
PAIRS = [("gate+timer+stack evidence", "gate+timer+ActProbe", "stack-ActProbe"),
         ("gate+timer+STAC", "gate+timer+ActProbe", "STAC-ActProbe"),
         ("gate+timer+stack evidence", "gate+timer+STAC", "stack-STAC")]
DETS = ["stack", "stac", "actprobe"]
CONFIGS = [("q50", "unseen", 5), ("q50", "unseen", 10), ("q50", "unseen", 20), ("q50", "seen", 10),
           ("q50b", "seen", 3), ("q50b", "seen", 5), ("q50b", "seen", 10), ("loo", "seen", 0), ("loo", "unseen", 0)]


def load():
    J = defaultdict(dict)
    for p in JOBS.glob("*.pkl"):
        with open(p, "rb") as f:
            r = pickle.load(f)
        J[(r["design"], r["protocol"], r["k"], r["seed"])][r["setting"]] = r
    return J


def dstat(vec):
    lo, hi = L.P.interval(vec[1:])
    return dict(point=float(vec[0]), lo=float(lo), hi=float(hi))


def one(jobs, settings, cond):
    """One draw (design, prot, k, seed), one condition: levels, differences (mean of settings and per setting)."""
    out = dict(level={}, level_setting={}, diff={}, diff_setting={}, panel={}, panel_setting={})
    F = {b: jobs[b][cond]["frontier"] for b in settings}
    for r in ROWS:
        out["level"][r] = float(np.mean([F[b][r]["m"][0] for b in settings]))
        out["level_setting"][r] = {b: float(F[b][r]["m"][0]) for b in settings}
    for A, B, lab in PAIRS:
        out["diff"][lab] = {key: dstat(np.mean([F[b][A][key] - F[b][B][key] for b in settings], 0)) for key in ("m", "a5", "a10")}
        out["diff_setting"][lab] = {b: {key: dstat(F[b][A][key] - F[b][B][key]) for key in ("m", "a5", "a10")} for b in settings}
    for d in DETS:
        P = {b: jobs[b][cond]["panel"][d] for b in settings}
        out["panel"][d] = {k: float(np.mean([P[b][k] for b in settings])) for k in ("fpr", "far_sd", "tpr", "run25", "run25_exact")}
        out["panel_setting"][d] = {b: {k: P[b][k] for k in ("fpr", "far_sd", "run25", "run25_exact")} for b in settings}
    return out


def over_draws(per_seed, get):
    v = np.array([get(x) for x in per_seed])
    return dict(mean=float(v.mean()), min=float(v.min()), max=float(v.max()), values=v.tolist())


def summarise_config(J, design, prot, k):
    seeds = sorted(s for (d, p, kk, s) in J if (d, p, kk) == (design, prot, k))
    settings = L.SETTINGS if not (design == "q50" and prot == "seen") else ["groot_robocasa"]
    seeds = [s for s in seeds if set(J[(design, prot, k, s)]) >= set(settings)]
    if not seeds:
        return None
    draws = {s: {c: one(J[(design, prot, k, s)], settings, c) for c in ("std", "control")} for s in seeds}
    out = dict(design=design, protocol=prot, k=k, settings=settings, n_draws=len(seeds), seeds=seeds, cond={})
    for c in ("std", "control"):
        D = [draws[s][c] for s in seeds]
        C = dict(level={r: over_draws(D, lambda x, r=r: x["level"][r]) for r in ROWS},
                 level_setting={r: {b: over_draws(D, lambda x, r=r, b=b: x["level_setting"][r][b]) for b in settings} for r in ROWS},
                 diff={}, diff_setting={}, panel={}, panel_setting={})
        for _, _, lab in PAIRS:
            C["diff"][lab] = {}
            for key in ("m", "a5", "a10"):
                pts = np.array([x["diff"][lab][key]["point"] for x in D])
                lo = np.array([x["diff"][lab][key]["lo"] for x in D])
                hi = np.array([x["diff"][lab][key]["hi"] for x in D])
                C["diff"][lab][key] = dict(mean=float(pts.mean()), min=float(pts.min()), max=float(pts.max()),
                                           draw0=D[0]["diff"][lab][key], mean_lo=float(lo.mean()), mean_hi=float(hi.mean()),
                                           n_incl0=int(((lo <= 0) & (hi >= 0)).sum()), n_pos=int((pts > 0).sum()),
                                           values=pts.tolist(), lo=lo.tolist(), hi=hi.tolist())
            C["diff_setting"][lab] = {b: dict(mean=float(np.mean([x["diff_setting"][lab][b]["m"]["point"] for x in D])),
                                              min=float(np.min([x["diff_setting"][lab][b]["m"]["point"] for x in D])),
                                              max=float(np.max([x["diff_setting"][lab][b]["m"]["point"] for x in D])),
                                              draw0=D[0]["diff_setting"][lab][b]["m"],
                                              n_pos=int(sum(x["diff_setting"][lab][b]["m"]["point"] > 0 for x in D)),
                                              values=[x["diff_setting"][lab][b]["m"]["point"] for x in D])
                                      for b in settings}
        for d in DETS:
            C["panel"][d] = {kk: over_draws(D, lambda x, d=d, kk=kk: x["panel"][d][kk]) for kk in ("fpr", "far_sd", "run25", "run25_exact")}
            C["panel_setting"][d] = {b: {kk: float(np.mean([x["panel_setting"][d][b][kk] for x in D])) for kk in ("fpr", "far_sd")}
                                     for b in settings}
        out["cond"][c] = C
    # (d)-type quantity: drop of ActProbe's level minus drop of the stack's level, against the control of the same draw
    dd = [(draws[s]["control"]["level"]["gate+timer+ActProbe"] - draws[s]["std"]["level"]["gate+timer+ActProbe"])
          - (draws[s]["control"]["level"]["gate+timer+stack evidence"] - draws[s]["std"]["level"]["gate+timer+stack evidence"])
          for s in seeds]
    out["drop_ap_minus_drop_stack"] = dict(mean=float(np.mean(dd)), min=float(np.min(dd)), max=float(np.max(dd)), values=dd)
    out["level_change_vs_control"] = {r: over_draws(seeds, lambda s, r=r: draws[s]["std"]["level"][r] - draws[s]["control"]["level"][r])
                                      for r in ROWS}
    # settings with positive stack - ActProbe per draw
    npos = [sum(draws[s]["std"]["diff_setting"]["stack-ActProbe"][b]["m"]["point"] > 0 for b in settings) for s in seeds]
    out["n_settings_pos_stack_ap_per_draw"] = npos
    # same-task check: standardised vs control on the same episodes
    chk = dict(run25=0.0, run25_exact=0.0)
    for s in seeds:
        for b in settings:
            for d in DETS:
                for kk in chk:
                    chk[kk] = max(chk[kk], abs(J[(design, prot, k, s)][b]["std"]["panel"][d][kk]
                                              - J[(design, prot, k, s)][b]["control"]["panel"][d][kk]))
    out["same_task_check_max_abs"] = chk
    j0 = J[(design, prot, k, seeds[0])]
    if design != "loo":
        out["n_removed"] = {b: j0[b]["n_removed"] for b in settings}
        out["n_removed_total"] = {g: float(np.mean([sum(J[(design, prot, k, s)][b]["n_removed"][g] for b in settings)
                                                    for s in seeds])) for g in ("val", "test")}
        out["n_removed_total_test_per_draw"] = [int(sum(J[(design, prot, k, s)][b]["n_removed"]["test"] for b in settings))
                                                for s in seeds]
        out["n_eval"] = {b: j0[b]["n_eval"] for b in settings}
        out["kinds"] = {b: j0[b]["kinds"] for b in settings}
        out["kinds_by_role"] = {b: {"|".join(map(str, kk)): v for kk, v in j0[b]["kinds_by_role"].items()} for b in settings}
        out["kinds_total"] = dict(sum((Counter(j0[b]["kinds"]) for b in settings), Counter()))
        out["pooled_cells"] = {b: j0[b]["pooled_cells"] for b in settings}
        out["n_cells"] = {b: j0[b]["n_cells"] for b in settings}
        same = all(sum(J[(design, prot, k, s)][b]["n_removed"].values()) == sum(j0[b]["n_removed"].values())
                   for s in seeds for b in settings)
        out["n_removed_same_every_draw"] = bool(same)
    else:
        out["n_fallback_episodes"] = {b: j0[b]["n_fallback_episodes"] for b in settings}
        out["n_cells"] = {b: j0[b]["n_cells"] for b in settings}
    out["n_floor"] = int(sum(J[(design, prot, k, s)][b]["n_floor"] for s in seeds for b in settings))
    out["coverage_draw0"] = {c: {b: {r: j0[b][c]["frontier"][r]["coverage"] for r in ROWS} for b in settings}
                             for c in ("std", "control")}
    out["seconds"] = float(sum(J[(design, prot, k, s)][b]["seconds"] for s in seeds for b in settings))
    return out


def inside(v, lo=None, hi=None):
    return (lo is None or v >= lo) and (hi is None or v <= hi)


def q_tables(A):
    T = {}
    u = A.get("q50|unseen|10")
    g = A.get("q50|seen|10")
    q50 = []
    if u:
        d = u["cond"]["std"]["diff"]["stack-ActProbe"]["m"]
        q50.append(dict(part="b", what="unseen mean of 5 settings, stack - ActProbe 3-12 % (std, k = 10)",
                        value=d["mean"], min=d["min"], max=d["max"], registered=">= +2 on the mean over draws; positive in >= 15 / 20 draws",
                        inside_mean=inside(d["mean"], 2), n_pos=d["n_pos"], inside_pos=d["n_pos"] >= 15,
                        draws_ge2=int(sum(x >= 2 for x in d["values"])), n_draws=u["n_draws"], draw0=d["draw0"],
                        n_incl0=d["n_incl0"], control_mean=u["cond"]["control"]["diff"]["stack-ActProbe"]["m"]["mean"]))
    for p in ("a", "c", "d", "e", "f"):
        row = dict(part=p, status="not evaluable as written")
        if g:
            S = g["cond"]["std"]
            info = dict(a=S["diff"]["stack-ActProbe"]["m"], c=S["diff"]["STAC-ActProbe"]["m"],
                        e=S["diff"]["stack-STAC"]["m"])
            if p in info:
                row["groot_seen_info"] = dict(mean=info[p]["mean"], min=info[p]["min"], max=info[p]["max"], n_pos=info[p]["n_pos"],
                                              n_incl0=info[p]["n_incl0"], draw0=info[p]["draw0"], n_draws=g["n_draws"])
            elif p == "d":
                row["groot_seen_info"] = {k: g["drop_ap_minus_drop_stack"][k] for k in ("mean", "min", "max")}
            else:
                row["groot_seen_info"] = dict(sign_stack_ap_mean=S["diff"]["stack-ActProbe"]["m"]["mean"])
        q50.append(row)
    T["q50_k10"] = q50
    b = A.get("q50b|seen|5")
    q50b = []
    if b:
        S = b["cond"]["std"]
        d = S["diff"]["stack-ActProbe"]["m"]
        excl = b["n_draws"] - d["n_incl0"]
        q50b.append(dict(part="a", value=d["mean"], min=d["min"], max=d["max"],
                         registered=">= +3 on the mean over draws; positive in >= 18 / 20; interval excluding 0 in >= 12 / 20",
                         inside_mean=inside(d["mean"], 3), n_pos=d["n_pos"], inside_pos=d["n_pos"] >= 18, n_excl0=excl,
                         inside_excl=excl >= 12, draws_ge3=int(sum(x >= 3 for x in d["values"])), draw0=d["draw0"]))
        c = S["diff"]["STAC-ActProbe"]["m"]
        q50b.append(dict(part="c", value=c["mean"], min=c["min"], max=c["max"], registered="> 0 on the mean over draws",
                         inside_mean=c["mean"] > 0, draws_inside=int(sum(x > 0 for x in c["values"]))))
        dd = b["drop_ap_minus_drop_stack"]
        q50b.append(dict(part="d", value=dd["mean"], min=dd["min"], max=dd["max"], registered=">= 3",
                         inside_mean=dd["mean"] >= 3, draws_inside=int(sum(x >= 3 for x in dd["values"]))))
        e = S["diff"]["stack-STAC"]["m"]
        q50b.append(dict(part="e", value=e["mean"], min=e["min"], max=e["max"], registered="-1 to +5",
                         inside_mean=inside(e["mean"], -1, 5), draws_inside=int(sum(inside(x, -1, 5) for x in e["values"]))))
        per = {bb: S["diff_setting"]["stack-ActProbe"][bb]["mean"] for bb in b["settings"]}
        npos = int(sum(v > 0 for v in per.values()))
        q50b.append(dict(part="f", value=npos, per_setting=per, registered=">= 4 of 5 settings positive",
                         inside_mean=npos >= 4, draws_inside=int(sum(x >= 4 for x in b["n_settings_pos_stack_ap_per_draw"]))))
    lo = A.get("loo|seen|0")
    if lo:
        d = lo["cond"]["std"]["diff"]["stack-ActProbe"]["m"]
        q50b.append(dict(part="g", value=d["mean"], registered=">= +3 on the mean of the five settings (one deterministic run)",
                         inside_mean=inside(d["mean"], 3), interval=[d["draw0"]["lo"], d["draw0"]["hi"]],
                         registered_unstd=lo["cond"]["control"]["diff"]["stack-ActProbe"]["m"]["mean"]))
    for r in q50b:
        r["n_draws"] = b["n_draws"] if b else 0
    T["q50b_k5"] = q50b
    return T


def main():
    J = load()
    A = {}
    for design, prot, k in CONFIGS:
        s = summarise_config(J, design, prot, k)
        if s is not None:
            A[f"{design}|{prot}|{k}"] = s
    A["tables"] = q_tables(A)
    (RUN / "results/method/q50_agg.json").write_text(json.dumps(A, indent=1, default=float))
    for key, v in A.items():
        if key == "tables":
            continue
        print(key, "draws", v["n_draws"], "stack-AP std", round(v["cond"]["std"]["diff"]["stack-ActProbe"]["m"]["mean"], 2),
              "ctl", round(v["cond"]["control"]["diff"]["stack-ActProbe"]["m"]["mean"], 2))
    print(json.dumps(A["tables"], indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()
