"""[exp-S] Campaign 4 ("scene sensitivity") analysis: S0-S6 -> results/perturb/summary.md + one csv per table.

  python scripts/perturb_analysis.py [--n-boot 2000] [--workers 3]      (analysis env: source env.sh; CPU only)
  driver: bash scripts/perturb_pipeline.sh  (lock, nice 5, log)

Data (only FINISHED episodes without error, i.e. records in episodes.jsonl):
  campaign 4 = data/smolvla_nominal/campaign4: LIBERO-10 scenes of campaign-1 noise seed 0, noise seed 0, every movable
    object displaced horizontally by delta (levels 0 / 0.1 / 10 / 1 / 3 mm; level 0 = re-run through the same hook);
  campaign 1 LIBERO-10 seed 0 (the original recording of the same scene and noise) and seed 1;
  campaign 2 seeds 2-5 (exact replicates of the scene, other noise) -- via rep_analysis.Data (results/rep/episodes.csv,
    calls.npz; run scripts/rep_pipeline.sh first if campaigns 1/2 change; they are complete).
Step 1 (cached, incremental, results/perturb/cache/<stem>.npz): per campaign-4 episode the per-call chunk-overlap
  error tce (scripts/ownaudit_extra.py:feats on chunks_env, = rep_dataset.py) and, for level 0, the comparison with the
  campaign-1 seed-0 file of the same scene (executed actions, first differing step / policy call, proprio state,
  simulator state, embedding and chunk at that call).
Bootstrap: rep_analysis.Data weights (RC.boot_weights over the 500 LIBERO-10 initial states, seed 20261118, 2000
  resamples): [init] = initial states resampled within task, [task] = tasks resampled; percentile 95 %. Means over
  scenes give every scene weight 1. A level is reported only if >= MIN_SCENES scenes are finished.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_pi0_analysis as RP  # noqa: E402  (score_auroc; importing has no side effects)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

# env overrides for code-path tests only (e.g. on data/smolvla_nominal/_validate_perturb/run1 into scratch/)
C4 = Path(os.environ.get("PERTURB_C4", RC.RUN / "data/smolvla_nominal/campaign4"))
C1 = RC.CAMP[1]
OUT = Path(os.environ.get("PERTURB_OUT", RC.RUN / "results/perturb"))
CACHE = OUT / "cache"
MIN_SCENES = int(os.environ.get("PERTURB_MIN_SCENES", 50))
REP_SEEDS = [2, 3, 4, 5]
CACHE_VERSION = 1
f3, pct, fmt_ci = RA.f3, RA.pct, RA.fmt_ci


def lname(um):
    return "0 (re-run)" if um == 0 else f"{um / 1000:g} mm"


# ===================================================================================================== step 1: cache
def _stem(rec):
    return Path(rec["file"]).name[:-4]


def cache_one(args):
    rec, c1file = args
    out = CACHE / (_stem(rec) + ".npz")
    try:
        src = C4 / rec["file"]
        sig = f"{CACHE_VERSION}|{src.stat().st_size}|{src.stat().st_mtime_ns}"
        if out.exists():
            with np.load(out, allow_pickle=False) as z:
                if str(z["sig"]) == sig:
                    return rec["key"], None
        import ownaudit_extra as OX
        with np.load(src, allow_pickle=False) as a:
            A = {k: a[k] for k in ["chunks_env", "action", "call_t", "call_state", "sim_state", "sim_state_settled",
                                   "sim_state_after_init", "emb"]}
        tce = OX.feats(np.asarray(A["chunks_env"]))["tce"]
        cmp = {}
        if c1file is not None:
            with np.load(C1 / c1file, allow_pickle=False) as b:
                B = {k: b[k] for k in A}
            same_init = bool(np.array_equal(A["sim_state_after_init"], B["sim_state_after_init"]))
            same_settled = bool(np.array_equal(A["sim_state_settled"], B["sim_state_settled"]))
            ident = A["action"].shape == B["action"].shape and bool(np.array_equal(A["action"], B["action"]))
            cmp = dict(same_init_state=same_init, same_first_obs_state=same_settled, actions_identical=ident,
                       len_c4=int(len(A["action"])), len_c1=int(len(B["action"])))
            if not ident:
                L = min(len(A["action"]), len(B["action"]))
                dif = np.flatnonzero(np.any(A["action"][:L] != B["action"][:L], axis=1))
                t = int(dif[0]) if len(dif) else L
                k = int(np.searchsorted(A["call_t"], t, side="right") - 1)
                ok = k < len(B["call_t"]) and k < len(A["call_t"]) and int(A["call_t"][k]) == int(B["call_t"][k])
                st = int(A["call_t"][k])

                def simstate(Z):
                    return Z["sim_state_settled"].astype(np.float32) if st == 0 else Z["sim_state"][st - 1]
                cmp.update(first_diff_step=t, prefix_identical=bool(not len(dif)), first_diff_call=k,
                           call_t_aligned=bool(ok),
                           proprio_equal_at_call=bool(ok and np.array_equal(A["call_state"][k], B["call_state"][k])),
                           sim_equal_at_call=bool(ok and np.array_equal(simstate(A), simstate(B))),
                           emb_equal_at_call=bool(ok and np.array_equal(A["emb"][k], B["emb"][k])),
                           chunk_equal_at_call=bool(ok and np.array_equal(A["chunks_env"][k], B["chunks_env"][k])))
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, sig=np.array(sig), tce=tce, cmp=np.array(json.dumps(cmp)))
        os.replace(tmp, out)
        return rec["key"], None
    except Exception as e:  # noqa: BLE001
        return rec["key"], f"{type(e).__name__}: {e}"


# ===================================================================================================== load
def cache_c4(workers):
    """Step 1, run BEFORE the replicate tables are loaded (small worker processes)."""
    plan = RC.load_json_lines(C4 / "plan.jsonl")
    recs = list({r["key"]: r for r in RC.load_json_lines(C4 / "episodes.jsonl")}.values()) \
        if (C4 / "episodes.jsonl").exists() else []
    ok = [r for r in recs if not r.get("error")]
    c1rec = {(r["task"], int(r["init"])): r for r in RC.load_json_lines(C1 / "episodes.jsonl")
             if r["bench"] == RC.BENCH and int(r["seed"]) == 0 and not r.get("error")}
    todo = [(r, c1rec[(r["task"], int(r["init"]))]["file"] if r["perturb_um"] == 0 else None) for r in ok]
    t0 = time.time()
    with Pool(workers) as pool:
        errs = [x for x in pool.imap_unordered(cache_one, todo, chunksize=4) if x[1]]
    assert not errs, errs[:5]
    return plan, recs, ok, c1rec, time.time() - t0


def load_c4(D, ok):
    rows = []
    for r in ok:
        with np.load(CACHE / (_stem(r) + ".npz"), allow_pickle=False) as z:
            tce, cmp = np.asarray(z["tce"]), json.loads(str(z["cmp"]))
        g = (r["task"], int(r["init"]))
        rows.append(dict(key=r["key"], um=int(r["perturb_um"]), level=int(r["perturb_level"]), task=r["task"],
                         t=D.tix[r["task"]], init=int(r["init"]), gi=D.gix[g], fail=int(not r["success"]), T=int(r["T"]),
                         n_calls=int(r["n_calls"]), worker=r["worker"], gpu=str(r["gpu"]), launch=r["launch"],
                         flag=bool(r.get("perturb_flag")), redraws=int(r.get("perturb_redraws_total", 0)),
                         proc_episode_index=r.get("proc_episode_index"), cmp=cmp,
                         stac_single=np.cumsum(tce.astype(np.float64))))  # = rep calls.npz (float64)
    return pd.DataFrame(rows)


# ===================================================================================================== helpers
def wstat(D, gi, x):
    """mean over scenes (weight 1 each) + [init] / [task] bootstrap CI."""
    gi = np.asarray(gi, int)
    x = np.asarray(x, float)
    if not len(x):
        return np.nan, (np.nan, np.nan), (np.nan, np.nan)
    out = [float(x.mean())]
    for k in ("init", "task"):
        w = D.W[k][:, gi]
        s = w.sum(1)
        out.append(RC.ci(np.where(s > 0, (w * x).sum(1) / np.maximum(s, 1e-12), np.nan)))
    return out[0], out[1], out[2]


def cell(v, scale=100, d=1, signed=False, task=True):
    pt, ci_i, ci_t = v
    if not np.isfinite(pt):
        return ["-", "-"] + (["-"] if task else [])
    p = f"{scale * pt:+.{d}f}" if signed else f"{scale * pt:.{d}f}"
    return [p, fmt_ci(ci_i, scale, d)] + ([fmt_ci(ci_t, scale, d)] if task else [])


def rec_of(name, v):
    return {name: v[0], f"{name}_init_lo": v[1][0], f"{name}_init_hi": v[1][1], f"{name}_task_lo": v[2][0],
            f"{name}_task_hi": v[2][1]}


def reps(D, g):
    """seeds 2-5 replicates of the scene (rows of rep episodes.csv)."""
    d = D.by_g[g]
    return [d[s] for s in REP_SEEDS if s in d]


def icc_pairs(D, gi, t, P, YY, Y, N, K):
    """Pooled pairwise ICC (A1 definition) from per-scene pair sums, task rate p_t = sum K / sum N over the scenes'
    episodes (recomputed in every bootstrap resample). P = pairs, YY = sum y_j y_k, Y = sum (y_j + y_k) per scene.
    Returns (point, ci_init, ci_task)."""
    gi = np.asarray(gi, int)
    t = np.asarray(t, int)
    arrs = [np.asarray(a, float) for a in (P, YY, Y, N, K)]

    def ev(w):
        num = np.zeros(w.shape[0])
        den = np.zeros(w.shape[0])
        for tt in np.unique(t):
            m = t == tt
            wm = w[:, m]
            Pm, YYm, Ym, Nm, Km = [a[m] for a in arrs]
            n_ = (wm * Nm).sum(1)
            p = np.where(n_ > 0, (wm * Km).sum(1) / np.maximum(n_, 1e-12), 0.0)[:, None]
            num += (wm * (YYm - p * Ym + Pm * p ** 2)).sum(1)
            den += (wm * (Ym * (1 - 2 * p) / 2 + Pm * p ** 2)).sum(1)
        return np.where(den > 0, num / np.maximum(den, 1e-300), np.nan)
    pt = float(ev(np.ones((1, len(gi))))[0])
    return pt, RC.ci(ev(D.W["init"][:, gi])), RC.ci(ev(D.W["task"][:, gi])), ev


def icc_diff(D, gi, t, A, Bp):
    """A, Bp: tuples (P, YY, Y) for two pair sets on the same scenes, common centring (N, K) given in A[3:], -> diff."""
    a = icc_pairs(D, gi, t, *A)
    b = icc_pairs(D, gi, t, *Bp)
    out = [a[0] - b[0]]
    for k in ("init", "task"):
        w = D.W[k][:, np.asarray(gi, int)]
        out.append(RC.ci(a[3](w) - b[3](w)))
    return a[:3], b[:3], (out[0], out[1], out[2])


GROUPS = [("pooled", None), ("KITCHEN/STUDY (5 tasks)", False), ("LIVING_ROOM (5 tasks)", True)]


def in_group(D, t, exact):
    return exact is None or D.exact_task[D.tasks[t]] == exact


# ===================================================================================================== sections
def status_header(plan, recs, c4):
    planned = Counter(p["perturb_um"] for p in plan)
    fin = Counter(r["perturb_um"] for r in recs)
    order = list(dict.fromkeys(p["perturb_um"] for p in plan))
    comp = [lname(u) for u in order if fin[u] >= planned[u]]
    part = [f"{lname(u)} ({fin[u]}/{planned[u]})" for u in order if 0 < fin[u] < planned[u]]
    none = [lname(u) for u in order if fin[u] == 0]
    rep = sorted(c4.um.unique()) if len(c4) else []
    rep = [u for u in order if u in rep and c4[c4.um == u].gi.nunique() >= MIN_SCENES]
    s = (f"Campaign 4 status at build time: {len(recs)} of {len(plan)} planned episodes finished "
         f"({sum(1 for r in recs if r.get('error'))} with an error). Levels complete: {', '.join(comp) or 'none'}. "
         f"In progress: {', '.join(part) or 'none'}. Not started: {', '.join(none) or 'none'}. Reported here (>= "
         f"{MIN_SCENES} finished scenes): {', '.join(lname(u) for u in rep) or 'none'}.")
    return s, order, rep


def section_S0(D, plan, recs, c4, order, rep, md, csvs):
    md.append("\n## S0. Data status\n")
    md.append("Failure rate = mean over finished scenes [init] [task] (each scene weight 1). Paired difference = "
              "failure of the level's episode minus failure of the level-0 re-run, on scenes finished at both, "
              "percentage points. Flagged = penetration rule not satisfiable after 20 redraws. Levels with fewer than "
              f"{MIN_SCENES} finished scenes: counts only.\n")
    planned = Counter(p["perturb_um"] for p in plan)
    rows, out = [], []
    z = c4[c4.um == 0].set_index("gi") if len(c4) else None
    for u in order:
        fin = [r for r in recs if r["perturb_um"] == u]
        sub = c4[c4.um == u] if len(c4) else c4
        r = [lname(u), planned[u], len(fin), sum(1 for x in fin if x.get("error")), sub.gi.nunique() if len(sub) else 0,
             int(sub.flag.sum()) if len(sub) else 0, int(sub.redraws.sum()) if len(sub) else 0]
        o = dict(level_um=u, planned=planned[u], finished=len(fin), errors=r[3], scenes=r[4], flagged=r[5], redraws=r[6])
        if u in rep:
            v = wstat(D, sub.gi.values, sub.fail.values)
            r += cell(v)
            o.update(rec_of("fail", v))
            if u != 0 and z is not None and len(z):
                com = sub[sub.gi.isin(z.index)]
                d = com.fail.values - z.loc[com.gi.values, "fail"].values
                vd = wstat(D, com.gi.values, d)
                r += [len(com)] + cell(vd, signed=True)
                o.update(common_scenes=len(com), **rec_of("fail_minus_level0", vd))
            else:
                r += ["-"] * 4
        else:
            r += ["-"] * 7
        rows.append(r)
        out.append(o)
    # reference: campaign-1 seed 0 and seeds 2-5 on all 500 scenes
    for lab, seeds in (("ref: campaign 1 seed 0 (original recording)", [0]), ("ref: campaign 2 seeds 2-5 (per scene mean)", REP_SEEDS)):
        gi, x = [], []
        for g in D.inits:
            ys = [D.by_g[g][s].fail for s in seeds if s in D.by_g[g]]
            if ys:
                gi.append(D.gix[g]); x.append(np.mean(ys))
        v = wstat(D, gi, x)
        rows.append([lab, "-", "-", "-", len(gi), "-", "-"] + cell(v) + ["-"] * 4)
        out.append(dict(level_um=lab, scenes=len(gi), **rec_of("fail", v)))
    md.append(RC.fmt_table(rows, ["level", "planned", "finished", "errors", "scenes ok", "flagged", "redraws",
                                  "failure %", "[init]", "[task]", "common scenes with level 0",
                                  "failure - level 0 (points)", "[init]", "[task]"]))
    csvs["S0_status"] = pd.DataFrame(out)


def section_S1(D, c4, c1rec, md, csvs):
    md.append("\n## S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same scene\n")
    sub = c4[c4.um == 0]
    if sub.gi.nunique() < MIN_SCENES:
        md.append(f"Level 0 has {sub.gi.nunique()} finished scenes (< {MIN_SCENES}): not reported.\n")
        return
    y1 = np.array([D.by_g[(r.task, r.init)][0].fail for r in sub.itertuples()])
    T1 = np.array([int(D.by_g[(r.task, r.init)][0].T_steps) for r in sub.itertuples()])
    same_o = (sub.fail.values == y1).astype(float)
    same_oT = same_o * (sub["T"].values == T1)
    ident = np.array([bool(c["actions_identical"]) for c in sub.cmp], float)
    scene_ok = np.array([bool(c["same_init_state"] and c["same_first_obs_state"]) for c in sub.cmp])
    md.append(f"{sub.gi.nunique()} scenes. Simulator state after init AND at the first policy observation identical to "
              f"campaign 1 in {int(scene_ok.sum())} of {len(sub)} scenes. Shares with [init] [task] intervals.\n")
    rows, out = [], []
    for lab, x in (("(a) same outcome", same_o), ("(b) same outcome and same length", same_oT),
                   ("(c) bit-identical executed actions (whole episode)", ident)):
        v = wstat(D, sub.gi.values, x)
        rows.append([lab, len(x), int(x.sum())] + cell(v))
        out.append(dict(stat=lab, n=len(x), count=int(x.sum()), **rec_of("share", v)))
    f_sf = int(((y1 == 0) & (sub.fail.values == 1)).sum())
    f_fs = int(((y1 == 1) & (sub.fail.values == 0)).sum())
    rows.append(["outcome flips: campaign-1 success -> re-run failure", len(sub), f_sf, "-", "-", "-"])
    rows.append(["outcome flips: campaign-1 failure -> re-run success", len(sub), f_fs, "-", "-", "-"])
    out += [dict(stat="flip success->failure", n=len(sub), count=f_sf), dict(stat="flip failure->success", n=len(sub), count=f_fs)]
    md.append(RC.fmt_table(rows, ["statistic", "scenes", "count", "share %", "[init]", "[task]"]))
    nid = [c for c in sub.cmp if not c["actions_identical"]]
    if nid:
        k = np.array([c["first_diff_call"] for c in nid])
        bins = [(0, 0), (1, 4), (5, 9), (10, 19), (20, 29), (30, 39), (40, 49)]
        md.append(f"\nNot bit-identical: {len(nid)} episodes. First policy call whose executed chunk differs (from the "
                  f"first differing executed action; call index 0-based): median {np.median(k):.0f}, quartiles "
                  f"{np.percentile(k, 25):.0f} / {np.percentile(k, 75):.0f}, min {k.min()}, max {k.max()}. Counts: "
                  + ", ".join(f"{a}-{b}: {int(((k >= a) & (k <= b)).sum())}" for a, b in bins) + ".\n")
        md.append(f"At that call: proprio state identical in {sum(c['proprio_equal_at_call'] for c in nid)}, simulator "
                  f"state identical in {sum(c['sim_equal_at_call'] for c in nid)}, VLM embedding identical in "
                  f"{sum(c['emb_equal_at_call'] for c in nid)}, stored chunk identical in "
                  f"{sum(c['chunk_equal_at_call'] for c in nid)} of {len(nid)}; identical up to the shorter episode's "
                  f"end (lengths differ only): {sum(c['prefix_identical'] for c in nid)}.\n")
        csvs["S1_first_diff"] = pd.DataFrame([dict(key=sub.key.values[i], **c) for i, c in enumerate(sub.cmp)
                                              if not c["actions_identical"]])
    # breakdown of (c)
    brow = []
    o1 = [c1rec[(r.task, r.init)] for r in sub.itertuples()]
    dims = [("original GPU", [str(x["gpu"]) for x in o1]), ("original worker", [x["worker"] for x in o1]),
            ("original GPU/worker", [f"{x['gpu']}/{x['worker']}" for x in o1]),
            ("re-run GPU", list(sub.gpu)), ("re-run worker", list(sub.worker)),
            ("task", [RC.short_task(t) for t in sub.task])]
    for dname, vals in dims:
        for val in sorted(set(vals)):
            m = np.array([v == val for v in vals])
            brow.append([dname, val, int(m.sum()), int(ident[m].sum()), pct(ident[m].mean())])
    md.append("\nBreakdown of (c), bit-identical executed actions:\n\n" +
              RC.fmt_table(brow, ["by", "value", "scenes", "identical", "identical %"]))
    csvs["S1_rerun_floor"] = pd.concat([pd.DataFrame(out), pd.DataFrame(brow, columns=["by", "value", "scenes",
                                                                                         "identical", "identical_pct"])])


def section_S2(D, c4, rep, md, csvs):
    md.append("\n## S2. Same-noise curve: perturbed episode against the level-0 re-run (same noise seed 0)\n")
    md.append("Scenes finished at the level AND at level 0. Disagreement = share of scenes whose outcome differs, %, "
              "[init] [task]. Flips relative to level 0 (S->F: level-0 success, perturbed failure). |dT| = mean absolute "
              "length difference (env steps) over same-outcome pairs (both-success pairs in brackets). Reference rows on "
              "the same scenes: floor = level 0 vs the campaign-1 recording; fresh noise = mean over seeds 2-5 replicates "
              "of [level-0 outcome != replicate outcome]. Paired difference = per-scene disagreement minus the fresh-noise "
              "value, mean over scenes (points).\n")
    z = c4[c4.um == 0].set_index("gi")
    rows, out = [], []
    for u in rep:
        if u == 0:
            continue
        sub = c4[(c4.um == u) & c4.gi.isin(z.index)]
        if sub.gi.nunique() < MIN_SCENES:
            continue
        gi = sub.gi.values
        y0, T0 = z.loc[gi, "fail"].values, z.loc[gi, "T"].values
        y, T = sub.fail.values, sub["T"].values
        y1 = np.array([D.by_g[D.inits[g]][0].fail for g in gi])
        dis = (y != y0).astype(float)
        dis1 = (y != y1).astype(float)
        floor = (y0 != y1).astype(float)
        fresh, keep = [], []
        for j, g in enumerate(gi):
            rr = reps(D, D.inits[g])
            if rr:
                fresh.append(np.mean([y0[j] != r.fail for r in rr])); keep.append(j)
        fresh = np.array(fresh)
        keep = np.array(keep, int)
        so = y == y0
        bs = so & (y == 0)
        vd, v1, vf, vfr = (wstat(D, gi, dis), wstat(D, gi, dis1), wstat(D, gi, floor), wstat(D, gi[keep], fresh))
        vpd = wstat(D, gi[keep], dis[keep] - fresh)
        rows.append([lname(u), len(sub)] + cell(vd) + [f"{int(((y0 == 0) & (y == 1)).sum())} / {int(((y0 == 1) & (y == 0)).sum())}",
                     (f"{np.abs(T - T0)[so].mean():.1f} (" + (f"{np.abs(T - T0)[bs].mean():.1f}" if bs.any() else "-") + ")")
                     if so.any() else "-"]
                    + cell(v1, task=False) + [f"{int(((y1 == 0) & (y == 1)).sum())} / {int(((y1 == 1) & (y == 0)).sum())}"]
                    + cell(vf, task=False) + cell(vfr, task=False) + cell(vpd, signed=True))
        out.append(dict(level_um=u, scenes=len(sub), **rec_of("dis_vs_level0", vd), **rec_of("dis_vs_c1", v1),
                        **rec_of("floor_level0_vs_c1", vf), **rec_of("fresh_noise_level0_vs_s2_5", vfr),
                        **rec_of("dis_minus_fresh", vpd), flips_SF_vs_level0=int(((y0 == 0) & (y == 1)).sum()),
                        flips_FS_vs_level0=int(((y0 == 1) & (y == 0)).sum()),
                        flips_SF_vs_c1=int(((y1 == 0) & (y == 1)).sum()), flips_FS_vs_c1=int(((y1 == 1) & (y == 0)).sum()),
                        mean_abs_dT_same_outcome=float(np.abs(T - T0)[so].mean()) if so.any() else np.nan,
                        mean_abs_dT_both_success=float(np.abs(T - T0)[bs].mean()) if bs.any() else np.nan,
                        n_same_outcome=int(so.sum()), n_both_success=int(bs.sum())))
    if not rows:
        md.append("No level with >= 50 scenes finished at the level and at level 0 yet.\n")
        return
    md.append(RC.fmt_table(rows, ["level", "scenes", "disagree vs level 0 %", "[init]", "[task]", "flips S->F / F->S",
                                  "|dT| same outcome (both succ)", "disagree vs c1 recording %", "[init]",
                                  "flips vs c1 S->F / F->S", "floor: level 0 vs c1 %", "[init]",
                                  "fresh noise: level 0 vs s2-5 %", "[init]", "level - fresh (points)", "[init]", "[task]"]))
    csvs["S2_same_noise"] = pd.DataFrame(out)


def _S3_scene_arrays(D, gi_list, y_of):
    """Per scene: D (mean disagreement level episode vs seeds 2-5), DE (pairs among seeds 2-5), pair sums for the
    ICC (cross pairs and among-replicate pairs) and the centring counts (level episode + replicates)."""
    res = defaultdict(list)
    for g in gi_list:
        rr = reps(D, D.inits[g])
        if len(rr) < 2:
            continue
        y0 = y_of[g]
        ys = [r.fail for r in rr]
        res["gi"].append(g); res["t"].append(D.g_task[g])
        res["D"].append(np.mean([y0 != v for v in ys]))
        pa = list(combinations(ys, 2))
        res["DE"].append(np.mean([a != b for a, b in pa]))
        res["Pc"].append(len(ys)); res["YYc"].append(sum(y0 * v for v in ys)); res["Yc"].append(sum(y0 + v for v in ys))
        res["Pa"].append(len(pa)); res["YYa"].append(sum(a * b for a, b in pa)); res["Ya"].append(sum(a + b for a, b in pa))
        res["N"].append(1 + len(ys)); res["K"].append(y0 + sum(ys))
    return {k: np.array(v) for k, v in res.items()}


def section_S3(D, c4, rep, md, csvs):
    md.append("\n## S3. Different-noise curve: level episode against the exact replicates of seeds 2-5\n")
    md.append("Per scene: D = mean over seeds 2-5 replicates of [level episode outcome != replicate outcome]; DE = mean "
              "over pairs of seeds 2-5 replicates (pairs not involving seed 0) of [outcomes differ]; d = D - DE, mean "
              "over scenes, points [init] [task]. If the level episode were one more exact replicate, E[D] = E[DE]. "
              "Correlation form: pooled pairwise ICC (A1 definition: sum over pairs c_j c_k / sum over pairs (c_j^2 + "
              "c_k^2)/2, c = outcome - task failure rate) for the pairs (level episode, seed 2-5 replicate) and for the "
              "pairs among seeds 2-5; ONE task rate per task over all episodes used (level episodes + seeds 2-5 of the "
              "same scenes), recomputed in every resample; difference = cross - among. Reference rows: the campaign-1 "
              "seed-0 recording treated as a level, and the fixture-shift result of results/rep/A3 (seed 1 against the "
              "exact replicates seeds 0, 2-5; its DE includes seed 0, so it is not on exactly the same footing).\n")
    rows, out = [], []
    series = [(lname(u), u, {int(r.gi): int(r.fail) for r in c4[c4.um == u].itertuples()}) for u in rep]
    series.append(("ref: c1 seed 0 recording", "c1s0", {D.gix[g]: D.by_g[g][0].fail for g in D.inits if 0 in D.by_g[g]}))
    for lab, u, y_of in series:
        A = _S3_scene_arrays(D, sorted(y_of), y_of)
        if not len(A.get("gi", [])) or len(A["gi"]) < MIN_SCENES:
            continue
        for gname, ex in GROUPS:
            m = np.array([in_group(D, t, ex) for t in A["t"]])
            if not m.any():
                continue
            gi, t = A["gi"][m], A["t"][m]
            vD, vE, vd = wstat(D, gi, A["D"][m]), wstat(D, gi, A["DE"][m]), wstat(D, gi, A["D"][m] - A["DE"][m])
            NK = (A["N"][m], A["K"][m])
            ic, ia, idf = icc_diff(D, gi, t, (A["Pc"][m], A["YYc"][m], A["Yc"][m]) + NK,
                                   (A["Pa"][m], A["YYa"][m], A["Ya"][m]) + NK)
            tk = len(set(t)) > 1
            cd, ci_ = cell(vd, signed=True), cell(idf, scale=1, d=3, signed=True)
            if not tk:
                cd[-1] = ci_[-1] = "-"
            rows.append([lab, gname, len(gi), pct(vD[0]), pct(vE[0])] + cd + [f3(ic[0]), f3(ia[0])] + ci_)
            out.append(dict(level=str(u), group=gname, scenes=len(gi), D=vD[0], DE=vE[0], **rec_of("d", vd),
                            icc_cross=ic[0], icc_cross_init_lo=ic[1][0], icc_cross_init_hi=ic[1][1], icc_among=ia[0],
                            **rec_of("icc_diff", idf)))
    a3p = RC.OUT / "A3_fixture_shift.csv"
    if a3p.exists():
        a3 = pd.read_csv(a3p)
        for r in a3[a3.subset == "all"].itertuples():
            rows.append([f"ref: fixture shift (A3, seed 1, {r.group})", "-", int(r.n_inits), pct(r.D1), pct(r.DE),
                         f"{100 * r.d:+.1f}", fmt_ci((r.d_init_lo, r.d_init_hi), 100, 1), fmt_ci((r.d_task_lo, r.d_task_hi), 100, 1),
                         "-", "-", "-", "-", "-"])
            out.append(dict(level=f"A3 fixture shift {r.group}", group="-", scenes=int(r.n_inits), D=r.D1, DE=r.DE, d=r.d,
                            d_init_lo=r.d_init_lo, d_init_hi=r.d_init_hi, d_task_lo=r.d_task_lo, d_task_hi=r.d_task_hi))
    md.append(RC.fmt_table(rows, ["level", "task group", "scenes", "D %", "DE %", "d = D - DE (points)", "[init]", "[task]",
                                  "ICC cross", "ICC among s2-5", "cross - among", "[init]", "[task]"]))
    md.append("\n([task] intervals only where the group has more than one task.)\n")
    csvs["S3_different_noise"] = pd.DataFrame(out)


def section_S4(D, c4, rep, md, csvs):
    md.append("\n## S4. Replicate reference: episodes scored by the failure fraction of m exact replicates (seeds 2-5)\n")
    md.append("Score of an episode = failure fraction of m of the seeds 2-5 replicates of its scene (exact average over "
              "all m-subsets, hypergeometric; definition of A2's seed-1 rows, with the replicate pool = seeds 2-5 only). "
              "Same-task AUROC %, pair-weighted over tasks, [init] [task].\n")
    rows, out = [], []
    series = [(lname(u), {int(r.gi): int(r.fail) for r in c4[c4.um == u].itertuples()}) for u in rep]
    series.append(("ref: c1 seed 0 recording", {D.gix[g]: D.by_g[g][0].fail for g in D.inits if 0 in D.by_g[g]}))
    for lab, y_of in series:
        for m in range(1, len(REP_SEEDS) + 1):
            ent = []
            for g, y in y_of.items():
                rr = reps(D, D.inits[g])
                if len(rr) < m:
                    continue
                n_, k_ = len(rr), sum(r.fail for r in rr)
                ent.append((D.g_task[g], g, int(y), stats.hypergeom(n_, k_, m).pmf(np.arange(m + 1))))
            if len({e[1] for e in ent}) < MIN_SCENES:
                continue
            R = RA.ref_auroc(D, ent, m)
            rows.append([lab, m, R["n_inits"], int(R["P"]), pct(R["auc"]), fmt_ci(R["ci"]["init"], 100, 1),
                         fmt_ci(R["ci"]["task"], 100, 1)])
            out.append(dict(level=lab, m=m, scenes=R["n_inits"], n_pairs=int(R["P"]), auroc=R["auc"],
                            init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1], task_lo=R["ci"]["task"][0],
                            task_hi=R["ci"]["task"][1]))
    md.append(RC.fmt_table(rows, ["episodes scored", "m", "scenes", "same-task pairs", "AUROC %", "[init]", "[task]"]))
    csvs["S4_replicate_reference"] = pd.DataFrame(out)


def section_S5(D, c4, rep, md, csvs):
    md.append("\n## S5. Per task\n")
    md.append("Per level: failure % / S2 disagreement with the level-0 re-run % / S3 d = D - DE points (scenes). "
              "No intervals here (see S2 / S3 for pooled intervals).\n")
    z = {int(r.gi): int(r.fail) for r in c4[c4.um == 0].itertuples()}
    rows, out = [], []
    for t, task in enumerate(D.tasks):
        r = [RC.short_task(task)]
        for u in rep:
            sub = c4[(c4.um == u) & (c4.t == t)]
            if not len(sub):
                r.append("-"); continue
            fr = sub.fail.mean()
            com = sub[sub.gi.isin(list(z))]
            dis = np.mean([y != z[g] for g, y in zip(com.gi, com.fail)]) if u != 0 and len(com) else np.nan
            y_of = {int(a.gi): int(a.fail) for a in sub.itertuples()}
            A = _S3_scene_arrays(D, sorted(y_of), y_of)
            d = float(np.mean(A["D"] - A["DE"])) if len(A.get("gi", [])) else np.nan
            r.append(f"{pct(fr)} / {pct(dis) if u != 0 else '-'} / {'-' if not np.isfinite(d) else f'{100 * d:+.1f}'} ({len(sub)})")
            out.append(dict(task=task, level_um=u, scenes=len(sub), fail=fr, dis_vs_level0=dis, d_D_minus_DE=d))
        rows.append(r)
    md.append(RC.fmt_table(rows, ["task"] + [lname(u) for u in rep]))
    csvs["S5_per_task"] = pd.DataFrame(out)


def section_S6(D, c4, rep, md, csvs):
    md.append("\n## S6. Run-level check: STAC-Single same-task AUROC at q = 0.25\n")
    c = RA.cut_of(0.25, D)
    md.append(f"Definition of P3: episode score = running max of the cumulative chunk-overlap error over the first {c} "
              f"calls ({c * D.replan} env steps); failures and successes still running at the cutoff; all same-task "
              f"pairs, pair-weighted over tasks. AUROC % [init] [task].\n")
    rows, out = [], []
    series = []
    for u in rep:
        sub = c4[c4.um == u]
        series.append((lname(u), [(int(r.t), int(r.gi), int(r.fail), int(r.n_calls), r.stac_single) for r in sub.itertuples()]))
    for lab, seeds in (("ref: c1 seed 0 recording (all scenes)", [0]), ("ref: seeds 2-5 (all scenes)", REP_SEEDS)):
        e = []
        for g in D.inits:
            for s in seeds:
                if s in D.by_g[g]:
                    r = D.by_g[g][s]
                    e.append((int(D.g_task[D.gix[g]]), D.gix[g], int(r.fail), int(r.n_calls), D.series[r.uid]["stac_single"]))
        series.append((lab, e))
    for lab, e in series:
        ent = [(t, g, y, float(np.max(s[:c]))) for t, g, y, n, s in e if y or n >= c]
        R = RP.score_auroc(D, ent)
        rows.append([lab, len({x[1] for x in e}), R["n_eps"], R["n_pairs"], pct(R["auc"]), fmt_ci(R["ci"]["init"], 100, 1),
                     fmt_ci(R["ci"]["task"], 100, 1)])
        out.append(dict(series=lab, scenes=len({x[1] for x in e}), n_eps=R["n_eps"], n_pairs=R["n_pairs"], auroc=R["auc"],
                        init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1], task_lo=R["ci"]["task"][0],
                        task_hi=R["ci"]["task"][1]))
    md.append(RC.fmt_table(rows, ["episodes", "scenes", "episodes used", "same-task pairs", "AUROC %", "[init]", "[task]"]))
    csvs["S6_stac_single_q025"] = pd.DataFrame(out)


def consistency_checks(D, c4):
    """tce of bit-identical level-0 episodes must equal the campaign-1 episode's (same code path as rep_dataset)."""
    sub = c4[c4.um == 0]
    n = bad = 0
    for r in sub.itertuples():
        if r.cmp.get("actions_identical"):
            n += 1
            ref = D.series[D.by_g[(r.task, r.init)][0].uid]["stac_single"]
            if not (len(ref) == len(r.stac_single) and np.array_equal(np.asarray(ref, np.float64), np.asarray(r.stac_single, np.float64))):
                bad += 1
    return n, bad


# ===================================================================================================== main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    plan, recs, ok, c1rec, t_cache = cache_c4(a.workers)
    t1 = time.time()
    D = RA.Data(a.n_boot)
    c4 = load_c4(D, ok)
    t_load = time.time() - t1
    head, order, rep = status_header(plan, recs, c4)
    md = [f"# Campaign 4: scene sensitivity (SmolVLA, LIBERO-10) -- built {time.strftime('%Y-%m-%d %H:%M')}\n",
          head + "\n",
          "Built by scripts/perturb_pipeline.sh -> scripts/perturb_analysis.py. Scenes = LIBERO-10 initial states (10 "
          "tasks x 50). Every campaign-4 episode replicates the campaign-1 noise-seed-0 episode of its scene except for "
          "the displacement delta of every movable object (results/perturb/validation.md). Bootstrap "
          f"{a.n_boot} resamples, rep_analysis weights; [init] = initial states within task, [task] = tasks. No "
          "interpretation in this file.\n"]
    csvs = {}
    if len(c4):
        n_id, bad = consistency_checks(D, c4)
        assert bad == 0, f"{bad} of {n_id} bit-identical level-0 episodes have a different tce series than campaign 1"
        md.append(f"Check: in all {n_id} level-0 episodes with bit-identical actions the per-call STAC series equals the "
                  f"campaign-1 series exactly.\n")
    section_S0(D, plan, recs, c4, order, rep, md, csvs)
    if len(c4):
        section_S1(D, c4, c1rec, md, csvs)
        section_S2(D, c4, rep, md, csvs)
        section_S3(D, c4, rep, md, csvs)
        section_S4(D, c4, rep, md, csvs)
        section_S5(D, c4, rep, md, csvs)
        section_S6(D, c4, rep, md, csvs)
    for k, df in csvs.items():
        tmp = OUT / f".{k}.csv.tmp"
        df.to_csv(tmp, index=False)
        os.replace(tmp, OUT / f"{k}.csv")
    rel = OUT.relative_to(RC.RUN) if OUT.is_relative_to(RC.RUN) else OUT
    md.append(f"\nFiles: {', '.join(f'{rel}/{k}.csv' for k in csvs)}. Run time {time.time() - t0:.0f} s "
              f"(load {t_load:.0f} s, campaign-4 cache {t_cache:.0f} s).\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"wrote {OUT / 'summary.md'} and {len(csvs)} csv files in {time.time() - t0:.0f} s; {head}")


if __name__ == "__main__":
    main()
