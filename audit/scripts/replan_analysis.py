"""[exp-R5] Campaign 5 (SmolVLA, LIBERO-10, re-plan every 5 env steps) against the re-plan-10 rollouts of the same
scenes: S0-S5 -> results/replan/summary.md + one csv per table.

  python scripts/replan_analysis.py [--n-boot 2000] [--workers 3]       (analysis env: source env.sh; CPU only)
  driver: bash scripts/replan_pipeline.sh  (lock, nice 5, log logs/replan/)

Data (only FINISHED episodes without error = records in episodes.jsonl; runs on partial data):
  r5  = data/smolvla_nominal/campaign5 (preset replan5_l10): 500 cells (task, init) x noise seeds 0, 2, 3; every episode
        starts from the scene of the campaign-1 seed-0 episode of its cell (checked per episode in step 1).
  r10 = the existing replicates via rep_analysis.Data (results/rep/episodes.csv + calls.npz; campaign 1 seeds 0 / 1,
        campaign 2 seeds 2-5; complete). "r10 matched" = the r10 episodes of the SAME cells and noise seeds as the r5
        episodes used (complete campaign: seeds 0, 2, 3); "r10 exact" = all exact r10 replicates E of the cell (seeds 0,
        2-5, + seed 1 in the five LIVING_ROOM tasks, see rep_common.py).
Step 1 (cached, incremental, results/replan/cache/<stem>.npz): per r5 episode the per-call chunk-overlap error tce
  (scripts/rep_features.py:chunk_scores on chunks_env with r = 5: overlap C_{k-1}[5:50] vs C_k[0:45], as the pi0
  pipeline), the scene check against the campaign-1 seed-0 file of its cell (sim state after set_init_state / after
  the settle steps, fixtures, model body poses), the first-call chunk against the r10 episode with the same cell and
  noise seed (campaign 1 seed 0 / campaign 2 seeds 2, 3) and the call schedule (call_t = 0, 5, ..., n_calls = ceil(T/5)).
Statistics:
  S1 failure rate per task / overall (mean over scenes of the scene's failure fraction, every scene weight 1), r5 vs
     r10 matched and vs r10 exact; paired difference per scene, mean over scenes.
  S2 within-task outcome correlation = pooled pairwise ICC (rep_analysis A1 definition; identical to
     perturb_analysis.icc_pairs) among the r5 rollouts of a scene (scenes with >= 2), next to the same statistic for r10
     matched and r10 exact on the same scenes; difference with interval (same bootstrap resamples).
  S3 replicate reference (rep_analysis A2 definition: score = failure fraction of m rollouts of the scene, exact
     average over m-subsets, same-task AUROC pair-weighted over tasks): r5 episode scored by 1 / 2 other r5 rollouts;
     by the r10 rollouts with noise seeds 4, 5 (not used in campaign 5); by all r10 exact replicates except the one
     with the same noise seed; r10 matched episodes scored the same way for comparison.
  S4 cross-setting: pooled pairwise ICC of pairs (r5 outcome, r10 outcome) of one scene (i) with the same noise seed,
     (ii) with a different noise seed (r10 exact replicates of other seeds); next to the ICC among r10 exact
     replicates of the same scenes; share of (cell, seed) where the same-noise outcomes differ, vs the share of r10
     replicate pairs with different outcomes.
  S5 STAC-Single (running max of the cumulative chunk-overlap error) same-task AUROC at q = 0.25 of the 500-step
     limit (r5: ceil(125 / 5) = 25 calls = 125 steps; also 26 calls = 130 steps; r10: 13 calls = 130 steps) and
     matched pairs (failed x successful rollout of one scene, rep_analysis A4: share of pairs in which the failing
     rollout's score at the cutoff is higher, ties 0.5) at q = 0.25 / 0.50.
Bootstrap: rep_analysis.Data weights (RC.boot_weights over the 500 LIBERO-10 initial states, seed 20261118, --n-boot
  resamples): [init] = scenes resampled within task, [task] = tasks resampled; percentile 95 %. Every r5 / r10
  comparison uses the same resamples.
Reproduction checks (asserted): r10 exact on all 500 scenes reproduces results/rep/A1 pooled pairwise ICC,
  results/rep_pi0 P3 SmolVLA STAC-Single same-task q = 0.25 and replicate reference m = 1, and results/rep A4 matched
  STAC-Single q = 0.25.
Env overrides for code-path tests only: REPLAN_C5 (campaign dir), REPLAN_OUT (output dir), REPLAN_R (re-plan interval
  of that campaign), REPLAN_SEEDS (noise seeds to use), REPLAN_TEST=1 (banner).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict, namedtuple
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_pi0_analysis as RP  # noqa: E402  (score_auroc)
import perturb_analysis as PA  # noqa: E402  (wstat, icc_pairs, icc_diff, GROUPS; importing has no side effects)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

C5 = Path(os.environ.get("REPLAN_C5", RC.RUN / "data/smolvla_nominal/campaign5"))
C1, C2 = RC.CAMP[1], RC.CAMP[2]
OUT = Path(os.environ.get("REPLAN_OUT", RC.RUN / "results/replan"))
CACHE = OUT / "cache"
R5 = int(os.environ.get("REPLAN_R", 5))
SEEDS5 = [int(s) for s in os.environ.get("REPLAN_SEEDS", "0,2,3").split(",")]
OTHER_SEEDS = [s for s in (4, 5) if s not in SEEDS5]
TEST = os.environ.get("REPLAN_TEST", "0") == "1"
CACHE_VERSION = 1
f3, pct, fmt_ci = RA.f3, RA.pct, RA.fmt_ci
wstat, cell, rec_of = PA.wstat, PA.cell, PA.rec_of
Row = namedtuple("Row", "uid task init seed fail n_calls type t_event campaign T")


# ===================================================================================================== step 1: cache
def _stem(rec):
    return Path(rec["file"]).name[:-4]


def _mad(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return float("inf")
    if a.size == 0:
        return 0.0
    return float(np.nanmax(np.abs(a.astype(np.float64) - b.astype(np.float64))))


def cache_one(args):
    rec, c1file, reffile = args
    out = CACHE / (_stem(rec) + ".npz")
    try:
        src = C5 / rec["file"]
        sig = f"{CACHE_VERSION}|{R5}|{src.stat().st_size}|{src.stat().st_mtime_ns}"
        if out.exists():
            with np.load(out, allow_pickle=False) as z:
                if str(z["sig"]) == sig:
                    return rec["key"], None
        from rep_features import chunk_scores
        keys = ["chunks_env", "chunks", "emb", "call_t", "call_state", "sim_state_after_init", "sim_state_settled",
                "fixture_pos", "fixture_quat", "model_body_pos", "model_body_quat", "meta_json"]
        with np.load(src, allow_pickle=False) as a:
            A = {k: a[k] for k in keys}
        meta = json.loads(str(A["meta_json"]))
        tce = chunk_scores(np.asarray(A["chunks_env"]), R5, meta["row_layout"])["tce"]
        T = int(rec["T"])
        chk = dict(meta_replan=int(meta["replan"]), max_steps=int(meta["max_steps"]),
                   schedule_ok=bool(np.array_equal(A["call_t"], np.arange(0, T, R5))) and len(A["call_t"]) == math.ceil(T / R5))
        with np.load(C1 / c1file, allow_pickle=False) as b:
            B = {k: b[k] for k in keys}
        sc = {k: _mad(A[k], B[k]) for k in ["sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
                                            "model_body_pos", "model_body_quat"]}
        sc["call_state0"] = _mad(A["call_state"][0], B["call_state"][0])
        chk["scene"] = sc
        chk["scene_identical"] = all(v == 0.0 for v in sc.values())
        if reffile is not None:
            with np.load(reffile, allow_pickle=False) as b:
                Rf = {k: b[k] for k in ["chunks", "emb", "meta_json"]}
            mr = json.loads(str(Rf["meta_json"]))
            chk["first_chunk"] = dict(ref_replan=int(mr["replan"]), noise_seed_equal=mr["noise_seed"] == meta["noise_seed"],
                                      chunk0_maxabs=_mad(A["chunks"][0], Rf["chunks"][0]),
                                      emb0_maxabs=_mad(A["emb"][0], Rf["emb"][0]))
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, sig=np.array(sig), tce=tce, chk=np.array(json.dumps(chk)))
        os.replace(tmp, out)
        return rec["key"], None
    except Exception as e:  # noqa: BLE001
        return rec["key"], f"{type(e).__name__}: {e}"


def cache_c5(workers):
    plan = RC.load_json_lines(C5 / "plan.jsonl")
    meta = json.load(open(C5 / "meta.json"))
    assert int(meta["replan"]) == R5, (meta["replan"], R5)
    recs = list({r["key"]: r for r in RC.load_json_lines(C5 / "episodes.jsonl")}.values()) \
        if (C5 / "episodes.jsonl").exists() else []
    ok = [r for r in recs if not r.get("error") and r["bench"] == RC.BENCH and int(r["seed"]) in SEEDS5]
    c1rec = {(r["task"], int(r["init"]), int(r["seed"])): r for r in RC.load_json_lines(C1 / "episodes.jsonl")
             if r["bench"] == RC.BENCH and not r.get("error")}
    c2rec = {(r["task"], int(r["init"]), int(r["seed"])): r for r in RC.load_json_lines(C2 / "episodes.jsonl")
             if not r.get("error")}
    todo = []
    for r in ok:
        g = (r["task"], int(r["init"]), int(r["seed"]))
        ref = c1rec.get(g) if g[2] in (0, 1) else c2rec.get(g)
        reffile = None if ref is None else str((C1 if g[2] in (0, 1) else C2) / ref["file"])
        todo.append((r, c1rec[(r["task"], int(r["init"]), 0)]["file"], reffile))
    t0 = time.time()
    if todo:
        with Pool(workers) as pool:
            errs = [x for x in pool.imap_unordered(cache_one, todo, chunksize=4) if x[1]]
        assert not errs, errs[:5]
    return plan, meta, recs, ok, time.time() - t0


def load_c5(D, ok):
    rows, chks = {}, {}
    for r in ok:
        with np.load(CACHE / (_stem(r) + ".npz"), allow_pickle=False) as z:
            tce, chk = np.asarray(z["tce"]), json.loads(str(z["chk"]))
        uid = "r5|" + r["key"]
        rows[uid] = (Row(uid=uid, task=r["task"], init=int(r["init"]), seed=int(r["seed"]), fail=int(not r["success"]),
                         n_calls=int(r["n_calls"]), type="failure" if not r["success"] else "success", t_event=None,
                         campaign=5, T=int(r["T"])), np.cumsum(tce.astype(np.float64)))
        chks[uid] = chk
    return rows, chks


# ===================================================================================================== containers
class Shim:
    """Minimal stand-in for rep_analysis.Data, for one rollout set (E map: (task, init) -> {uid: row})."""

    def __init__(self, D, E, replan, series, name):
        self.inits, self.g_task, self.W, self.B, self.tasks = D.inits, D.g_task, D.W, D.B, D.tasks
        self.E, self.replan, self.series, self.name = E, replan, series, name
        self.limit_calls = RA.LIMIT_STEPS // replan
        self.avail = ["stac_single"]
        self.policy, self.by_g = "smolvla", {}

    def wsets(self):
        return {"init": self.W["init"], "task": self.W["task"]}


def build_sets(D, rows5):
    E5 = defaultdict(dict)
    for uid, (r, _) in rows5.items():
        E5[(r.task, r.init)][uid] = r
    E10m, E10x, missing = defaultdict(dict), defaultdict(dict), []
    for g, d in E5.items():
        for r in d.values():
            r10 = D.by_g[g].get(r.seed)
            if r10 is None or r10.in_E != 1:
                missing.append(r.uid)
                continue
            E10m[g][r10.uid] = r10
        E10x[g] = dict(D.E[g])
    return E5, E10m, E10x, missing


def nk(D, E):
    n = np.array([len(E.get(g, {})) for g in D.inits])
    k = np.array([sum(r.fail for r in E.get(g, {}).values()) for g in D.inits])
    return n, k


def within_pairs(D, E, gis):
    """per scene: P, YY, Y (pairs inside the set), N, K (episodes of the set)."""
    out = defaultdict(list)
    for gi in gis:
        ys = [r.fail for r in E.get(D.inits[gi], {}).values()]
        pa = list(combinations(ys, 2))
        out["P"].append(len(pa)); out["YY"].append(sum(a * b for a, b in pa)); out["Y"].append(sum(a + b for a, b in pa))
        out["N"].append(len(ys)); out["K"].append(sum(ys))
    return tuple(np.array(out[k], float) for k in ("P", "YY", "Y", "N", "K"))


def groups_rows(D, gis):
    """[(label, mask over gis)] for pooled, the two task groups, every task."""
    t = D.g_task[np.asarray(gis, int)] if len(gis) else np.array([], int)
    res = [(g, np.array([PA.in_group(D, tt, ex) for tt in t], bool)) for g, ex in PA.GROUPS]
    res += [(RC.short_task(D.tasks[ti]), t == ti) for ti in range(len(D.tasks))]
    return res


# ===================================================================================================== sections
def section_S0(D, plan, meta, recs, ok, rows5, chks, missing, md, csvs):
    md.append("\n## S0. Status and per-episode checks\n")
    fin = Counter(int(r["seed"]) for r in recs if not r.get("error"))
    err = [r for r in recs if r.get("error")]
    pl = Counter(int(p["seed"]) for p in plan)
    sc_ok = sum(c["scene_identical"] for c in chks.values())
    sch_ok = sum(c["schedule_ok"] and c["meta_replan"] == R5 for c in chks.values())
    fc = [c["first_chunk"] for c in chks.values() if "first_chunk" in c]
    fc_eq = sum(x["chunk0_maxabs"] == 0.0 for x in fc)
    fc_max = max((x["chunk0_maxabs"] for x in fc), default=np.nan)
    emb_max = max((x["emb0_maxabs"] for x in fc), default=np.nan)
    worst = {}
    for c in chks.values():
        for k, v in c["scene"].items():
            worst[k] = max(worst.get(k, 0.0), v)
    md.append(f"Campaign: {C5.relative_to(RC.RUN) if C5.is_relative_to(RC.RUN) else C5} (preset {meta['preset']}, "
              f"re-plan {meta['replan']}). Finished without error per noise seed: "
              + ", ".join(f"seed {s} {fin.get(s, 0)}/{pl.get(s, 0)}" for s in sorted(pl)) +
              f"; with error: {len(err)}. Episodes used: {len(rows5)} (seeds {SEEDS5}; {len({(r.task, r.init) for r, _ in rows5.values()})} scenes).\n")
    md.append(f"\n- Scene identical to the campaign-1 seed-0 episode of the cell (sim state after set_init_state and "
              f"after the settle steps, fixture pos / quat, model body pos / quat, first proprio state; exact equality): "
              f"{sc_ok} / {len(chks)}. Largest |difference| over episodes: "
              + ", ".join(f"{k} {v:.3g}" for k, v in worst.items()) + ".\n"
              f"- Call schedule (call_t = 0, {R5}, {2 * R5}, ...; n_calls = ceil(T / {R5}); meta replan = {R5}): {sch_ok} / {len(chks)}.\n"
              f"- First-call chunk (6 rows, normalised fp16) equal to the r10 episode with the same cell and noise seed: "
              f"{fc_eq} / {len(fc)} bit-identical; largest |difference| {fc_max:.3g} (first-call VLM embedding: {emb_max:.3g}).\n"
              f"- r5 episodes without a matching r10 exact replicate of the same seed: {len(missing)}.\n")
    csvs["S0_status"] = pd.DataFrame([dict(uid=u, **{k: v for k, v in c.items() if k not in ("scene", "first_chunk")},
                                           **{f"scene_{k}": v for k, v in c["scene"].items()},
                                           **{f"fc_{k}": v for k, v in c.get("first_chunk", {}).items()})
                                      for u, c in chks.items()])


def section_S1(D, E5, E10m, E10x, md, csvs):
    md.append(f"\n## S1. Failure rate, re-plan {R5} vs re-plan 10 (same scenes)\n")
    md.append("Mean over scenes of the scene's failure fraction (scene weight 1; equals the episode rate when every "
              "scene has the same number of rollouts). r10 matched = the same cells and noise seeds as the r5 "
              "rollouts; r10 exact = all exact r10 replicates of the same scenes. Differences are paired per scene. "
              "[init] = 95 % bootstrap over scenes within task; [task] = over tasks (pooled / group rows).\n")
    gis = [D.gix[g] for g in sorted(E5, key=lambda g: D.gix[g]) if E10m.get(g)]
    f5 = np.array([np.mean([r.fail for r in E5[D.inits[g]].values()]) for g in gis])
    f10m = np.array([np.mean([r.fail for r in E10m[D.inits[g]].values()]) for g in gis])
    f10x = np.array([np.mean([r.fail for r in E10x[D.inits[g]].values()]) for g in gis])
    n5 = np.array([len(E5[D.inits[g]]) for g in gis])
    rows, out = [], []
    gis = np.array(gis, int)
    for lab, m in groups_rows(D, gis):
        if not m.any():
            continue
        tk = lab in [g for g, _ in PA.GROUPS] and len(set(D.g_task[gis[m]])) > 1
        v5, vm, vx = wstat(D, gis[m], f5[m]), wstat(D, gis[m], f10m[m]), wstat(D, gis[m], f10x[m])
        dm, dx = wstat(D, gis[m], f5[m] - f10m[m]), wstat(D, gis[m], f5[m] - f10x[m])
        c_dm, c_dx = cell(dm, signed=True), cell(dx, signed=True)
        if not tk:
            c_dm[-1] = c_dx[-1] = "-"
        rows.append([lab, int(m.sum()), int(n5[m].sum())] + cell(v5, task=False) + cell(vm, task=False) + c_dm
                    + cell(vx, task=False) + c_dx)
        out.append(dict(scope=lab, scenes=int(m.sum()), r5_episodes=int(n5[m].sum()), **rec_of("fail_r5", v5),
                        **rec_of("fail_r10_matched", vm), **rec_of("diff_r5_minus_r10_matched", dm),
                        **rec_of("fail_r10_exact", vx), **rec_of("diff_r5_minus_r10_exact", dx)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", f"r{R5} episodes", f"fail % r{R5}", "[init]", "fail % r10 matched",
                                  "[init]", f"r{R5} - r10 matched (points)", "[init]", "[task]", "fail % r10 exact", "[init]",
                                  f"r{R5} - r10 exact (points)", "[init]", "[task]"]))
    csvs["S1_failure_rate"] = pd.DataFrame(out)


def section_S2(D, E5, E10m, E10x, md, csvs):
    md.append(f"\n## S2. Within-task outcome correlation among the rollouts of a scene (pooled pairwise ICC)\n")
    md.append("rep_analysis A1 pairwise ICC (sum over within-scene pairs c_j c_k / sum over pairs (c_j^2 + c_k^2) / 2, "
              "c = outcome - task failure rate of the same set, recomputed in every resample), on the scenes with >= 2 "
              f"r{R5} rollouts; r10 matched / exact on the SAME scenes. Differences use the same resamples. "
              "Reference row: r10 exact on all 500 scenes (= results/rep A1 pooled, asserted).\n")
    gis = np.array([D.gix[g] for g in sorted(E5, key=lambda g: D.gix[g]) if len(E5[g]) >= 2], int)
    rows, out = [], []
    # reference: r10 exact, all scenes == results/rep/A1
    allg = np.arange(len(D.inits))
    ref = PA.icc_pairs(D, allg, D.g_task[allg], *within_pairs(D, D.E, allg))
    a1 = pd.read_csv(RC.OUT / "A1_icc.csv")
    a1p = float(a1[a1.task == "pooled"].icc_pair.iloc[0])
    assert abs(ref[0] - a1p) < 1e-9, (ref[0], a1p)
    if len(gis):
        for lab, m in groups_rows(D, gis):
            if not m.any():
                continue
            g_, t_ = gis[m], D.g_task[gis[m]]
            A5 = within_pairs(D, E5, g_)
            if A5[0].sum() == 0:
                continue
            Am, Ax = within_pairs(D, E10m, g_), within_pairs(D, E10x, g_)
            i5, im, dm = PA.icc_diff(D, g_, t_, A5, Am)
            _, ix, dx = PA.icc_diff(D, g_, t_, A5, Ax)
            tk = lab in [g for g, _ in PA.GROUPS] and len(set(t_)) > 1
            c_dm, c_dx = cell(dm, 1, 3, True), cell(dx, 1, 3, True)
            if not tk:
                c_dm[-1] = c_dx[-1] = "-"
            rows.append([lab, len(g_), int(A5[3].sum()), int(A5[0].sum()), f3(i5[0]), fmt_ci(i5[1]),
                         fmt_ci(i5[2]) if tk else "-", f3(im[0]), fmt_ci(im[1])] + c_dm + [f3(ix[0]), fmt_ci(ix[1])] + c_dx)
            out.append(dict(scope=lab, scenes=len(g_), r5_episodes=int(A5[3].sum()), r5_pairs=int(A5[0].sum()),
                            icc_r5=i5[0], icc_r5_init_lo=i5[1][0], icc_r5_init_hi=i5[1][1], icc_r5_task_lo=i5[2][0],
                            icc_r5_task_hi=i5[2][1], icc_r10_matched=im[0], icc_r10_matched_init_lo=im[1][0],
                            icc_r10_matched_init_hi=im[1][1], **rec_of("diff_r5_minus_r10_matched", dm),
                            icc_r10_exact=ix[0], icc_r10_exact_init_lo=ix[1][0], icc_r10_exact_init_hi=ix[1][1],
                            r10_exact_pairs=int(Ax[0].sum()), **rec_of("diff_r5_minus_r10_exact", dx)))
    if rows:
        md.append(RC.fmt_table(rows, ["scope", "scenes", f"r{R5} episodes", f"r{R5} pairs", f"ICC r{R5}", "[init]", "[task]",
                                      "ICC r10 matched", "[init]", "r5 - r10 matched", "[init]", "[task]",
                                      "ICC r10 exact", "[init]", "r5 - r10 exact", "[init]", "[task]"]))
    else:
        md.append(f"\nNo scene has >= 2 finished r{R5} rollouts yet: not computable.\n")
    md.append(f"\nReference: r10 exact replicates, all 500 scenes: {f3(ref[0])} {fmt_ci(ref[1])} [task] {fmt_ci(ref[2])} "
              f"(results/rep/A1_icc.csv pooled: {a1p:.6f}).\n")
    out.append(dict(scope="reference r10 exact all 500 scenes", scenes=500, icc_r10_exact=ref[0],
                    icc_r10_exact_init_lo=ref[1][0], icc_r10_exact_init_hi=ref[1][1]))
    csvs["S2_icc"] = pd.DataFrame(out)


def _ref_entries(D, E_scored, pool_of, m):
    """entries for RA.ref_auroc: every episode of E_scored whose pool (list of outcomes) has >= m members; score
    distribution = hypergeometric over m-subsets of the pool."""
    ent = []
    for g, d in E_scored.items():
        gi = D.gix[g]
        for r in d.values():
            pool = pool_of(g, r)
            if len(pool) < m:
                continue
            ent.append((D.g_task[gi], gi, int(r.fail), stats.hypergeom(len(pool), sum(pool), m).pmf(np.arange(m + 1))))
    return ent


def _all_entries(D, E_scored, pool_of):
    ent = []
    for g, d in E_scored.items():
        gi = D.gix[g]
        for r in d.values():
            pool = pool_of(g, r)
            if pool:
                ent.append((D.g_task[gi], gi, int(r.fail), sum(pool) / len(pool)))
    return ent


def section_S3(D, E5, E10m, E10x, md, csvs):
    md.append("\n## S3. Replicate reference: an episode scored by the failure fraction of other rollouts of its scene\n")
    md.append("Same-task AUROC % (failure vs success of the same task, any scene; ties 0.5; pair-weighted over tasks), "
              "score = failure fraction of m rollouts from the pool (exact average over all m-subsets, hypergeometric; "
              "rep_analysis A2). Only episodes whose pool has >= m members. 'all' = the whole pool. [init] / [task] 95 % "
              f"bootstrap. Rows with r10 matched episodes are the re-plan-10 analogue of the r{R5} rows above them.\n")
    by_seed10 = {g: {r.seed: r for r in d.values()} for g, d in E10x.items()}
    pools = [
        (f"r{R5} episodes", E5, f"other r{R5} rollouts of the scene", lambda g, r: [x.fail for u, x in E5[g].items() if u != r.uid], (1, 2)),
        ("r10 matched episodes", E10m, "other r10 matched rollouts (same seeds as r5)", lambda g, r: [x.fail for u, x in E10m[g].items() if u != r.uid], (1, 2)),
        (f"r{R5} episodes", E5, f"r10 rollouts with noise seeds {OTHER_SEEDS}", lambda g, r: [by_seed10[g][s].fail for s in OTHER_SEEDS if s in by_seed10.get(g, {})], (1, 2, "all")),
        ("r10 matched episodes", E10m, f"r10 rollouts with noise seeds {OTHER_SEEDS}", lambda g, r: [by_seed10[g][s].fail for s in OTHER_SEEDS if s in by_seed10.get(g, {}) and s != r.seed], (1, 2, "all")),
        (f"r{R5} episodes", E5, "r10 exact replicates except the same noise seed", lambda g, r: [x.fail for x in E10x[g].values() if x.seed != r.seed], (1, 2, "all")),
        ("r10 matched episodes", E10m, "r10 exact replicates except itself", lambda g, r: [x.fail for x in E10x[g].values() if x.uid != r.uid], (1, 2, "all")),
    ]
    rows, out = [], []
    for lab, Es, plab, pool_of, ms in pools:
        for m in ms:
            if m == "all":
                ent = _all_entries(D, Es, pool_of)
                if not ent:
                    continue
                R = RP.score_auroc(D, ent)
                auc, P, ci_ = R["auc"], R["n_pairs"], R["ci"]
                ne, ni = R["n_eps"], R["n_inits"]
            else:
                ent = _ref_entries(D, Es, pool_of, m)
                if not ent:
                    continue
                R = RA.ref_auroc(D, ent, m)
                auc, P, ci_ = R["auc"], int(R["P"]), R["ci"]
                ne, ni = R["n_eps"], R["n_inits"]
            rows.append([lab, plab, m, ne, ni, P, pct(auc), fmt_ci(ci_["init"], 100, 1), fmt_ci(ci_["task"], 100, 1)])
            out.append(dict(scored=lab, pool=plab, m=str(m), n_episodes=ne, n_inits=ni, n_pairs=P, auroc=auc,
                            init_lo=ci_["init"][0], init_hi=ci_["init"][1], task_lo=ci_["task"][0], task_hi=ci_["task"][1]))
    # reproduction: r10 exact, all scenes, m = 1 == results/rep_pi0 P3 SmolVLA replicate_reference_m1
    ent = _ref_entries(D, D.E, lambda g, r: [x.fail for x in D.E[g].values() if x.uid != r.uid], 1)
    R = RA.ref_auroc(D, ent, 1)
    p3 = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_P3_level_table.csv")
    ref = float(p3[(p3.policy == "SmolVLA") & (p3.stat == "replicate_reference_m1")].value.iloc[0])
    assert abs(R["auc"] - ref) < 1e-9, (R["auc"], ref)
    md.append(RC.fmt_table(rows, ["episodes scored", "pool", "m", "episodes", "scenes", "same-task pairs", "AUROC %",
                                  "[init]", "[task]"]) if rows else "\nNothing computable yet.\n")
    md.append(f"\nReference: r10 exact replicates scored by m = 1 other exact replicate, all 500 scenes: {pct(R['auc'])} "
              f"{fmt_ci(R['ci']['init'], 100, 1)} (= results/rep_pi0 P3 SmolVLA {100 * ref:.2f}, asserted).\n")
    out.append(dict(scored="reference r10 exact all scenes", pool="other exact replicates", m="1", n_episodes=R["n_eps"],
                    n_inits=R["n_inits"], n_pairs=int(R["P"]), auroc=R["auc"], init_lo=R["ci"]["init"][0],
                    init_hi=R["ci"]["init"][1]))
    csvs["S3_reference_auroc"] = pd.DataFrame(out)


def section_S4(D, E5, E10m, E10x, md, csvs):
    md.append(f"\n## S4. Cross-setting: r{R5} outcome against r10 outcomes of the same scene\n")
    md.append("Pooled pairwise ICC (A1 definition) of the pairs (r5 rollout, r10 rollout) of one scene: (i) same noise "
              "seed (one pair per r5 rollout), (ii) different noise seed (r5 rollout x every r10 exact replicate with "
              "another seed). Task rate = over the episodes entering the pairs (r5 rollouts + those r10 rollouts), "
              "recomputed per resample. Reference: ICC among the r10 exact replicates of the same scenes (different noise "
              "by construction). If re-planning every 5 steps changed nothing about how the scene determines success, "
              "(ii) would equal the reference. Disagreement: share of (scene, seed) with r5 outcome != r10 outcome of the "
              "same noise seed; of (r5, r10 other-seed) pairs; and of pairs of r10 exact replicates (mean over scenes). "
              "Differences paired per scene.\n")
    gis, A = [], defaultdict(list)
    for g in sorted(E5, key=lambda g: D.gix[g]):
        r5s = list(E5[g].values())
        by10 = {x.seed: x for x in E10x[g].values()}
        same = [(r.fail, by10[r.seed].fail) for r in r5s if r.seed in by10]
        diff = [(r.fail, x.fail) for r in r5s for s, x in by10.items() if s != r.seed]
        y10 = [x.fail for x in by10.values()]
        among = list(combinations(y10, 2))
        if not same or not diff or not among:
            continue
        gis.append(D.gix[g])
        for nm, pa, NK in (("s", same, (len(r5s) + len(same), sum(r.fail for r in r5s) + sum(b for _, b in same))),
                           ("d", diff, (len(r5s) + len(y10), sum(r.fail for r in r5s) + sum(y10))),
                           ("a", among, (len(y10), sum(y10)))):
            A[nm + "P"].append(len(pa)); A[nm + "YY"].append(sum(a * b for a, b in pa)); A[nm + "Y"].append(sum(a + b for a, b in pa))
            A[nm + "N"].append(NK[0]); A[nm + "K"].append(NK[1]); A[nm + "dis"].append(np.mean([a != b for a, b in pa]))
    A = {k: np.array(v, float) for k, v in A.items()}
    gis = np.array(gis, int)
    rows, drows, out = [], [], []
    if len(gis):
        for lab, m in groups_rows(D, gis):
            if not m.any():
                continue
            g_, t_ = gis[m], D.g_task[gis[m]]
            S, Dn, Am = [tuple(A[p + k][m] for k in ("P", "YY", "Y", "N", "K")) for p in ("s", "d", "a")]
            i_s, i_a, d_s = PA.icc_diff(D, g_, t_, S, Am)
            i_d, _, d_d = PA.icc_diff(D, g_, t_, Dn, Am)
            tk = lab in [g for g, _ in PA.GROUPS] and len(set(t_)) > 1
            cs, cd = cell(d_s, 1, 3, True), cell(d_d, 1, 3, True)
            vs, vd, va = wstat(D, g_, A["sdis"][m]), wstat(D, g_, A["ddis"][m]), wstat(D, g_, A["adis"][m])
            ds, dd = wstat(D, g_, A["sdis"][m] - A["adis"][m]), wstat(D, g_, A["ddis"][m] - A["adis"][m])
            cds, cdd = cell(ds, signed=True), cell(dd, signed=True)
            if not tk:
                cs[-1] = cd[-1] = cds[-1] = cdd[-1] = "-"
            rows.append([lab, len(g_), int(S[0].sum()), f3(i_s[0]), fmt_ci(i_s[1]), int(Dn[0].sum()), f3(i_d[0]),
                         fmt_ci(i_d[1]), f3(i_a[0]), fmt_ci(i_a[1])] + cs[:2] + cd)
            drows.append([lab, len(g_)] + cell(vs, task=False) + cell(vd, task=False) + cell(va, task=False) + cds + cdd)
            out.append(dict(scope=lab, scenes=len(g_), same_pairs=int(S[0].sum()), diff_pairs=int(Dn[0].sum()),
                            icc_same_noise=i_s[0], icc_same_noise_init_lo=i_s[1][0], icc_same_noise_init_hi=i_s[1][1],
                            icc_diff_noise=i_d[0], icc_diff_noise_init_lo=i_d[1][0], icc_diff_noise_init_hi=i_d[1][1],
                            icc_r10_among=i_a[0], icc_r10_among_init_lo=i_a[1][0], icc_r10_among_init_hi=i_a[1][1],
                            **rec_of("icc_same_minus_among", d_s), **rec_of("icc_diff_minus_among", d_d),
                            **rec_of("disagree_same_noise", vs), **rec_of("disagree_diff_noise", vd),
                            **rec_of("disagree_r10_among", va), **rec_of("disagree_same_minus_among", ds),
                            **rec_of("disagree_diff_minus_among", dd)))
        md.append(RC.fmt_table(rows, ["scope", "scenes", "same-noise pairs", "ICC (i) same noise", "[init]",
                                      "diff-noise pairs", "ICC (ii) different noise", "[init]", "ICC among r10 exact",
                                      "[init]", "(i) - among", "[init]", "(ii) - among", "[init]", "[task]"]))
        md.append("\nDisagreement (% of pairs with different outcomes, mean over scenes):\n\n")
        md.append(RC.fmt_table(drows, ["scope", "scenes", f"r{R5} vs r10 same noise %", "[init]",
                                       f"r{R5} vs r10 other noise %", "[init]", "r10 vs r10 (exact replicates) %", "[init]",
                                       "same noise - r10 among (points)", "[init]", "[task]",
                                       "other noise - r10 among (points)", "[init]", "[task]"]))
    else:
        md.append("\nNothing computable yet.\n")
    csvs["S4_cross_setting"] = pd.DataFrame(out)


def section_S5(D, E5, E10m, E10x, series5, md, csvs):
    md.append("\n## S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on matched pairs\n")
    md.append(f"Score = running max up to the cutoff of the cumulative chunk-overlap error (r{R5}: overlap of chunk k-1 "
              f"steps {R5}-49 with chunk k steps 0-{49 - R5}, rep_features.chunk_scores(r = {R5}); r10: r = 10, = "
              "results/rep calls.npz). Same-task AUROC: all (failure, success still running at the cutoff) pairs of a "
              "task, pair-weighted over tasks (rep_pi0_analysis P3 definition). Matched pairs: every (failed, "
              "successful) pair of rollouts of ONE scene within the set (rep_analysis A4; share of pairs in which the "
              "failing rollout's score is higher, ties 0.5; the successful one still running at the cutoff). Cutoff q "
              "= ceil(q x 500 / r) calls. [init] 95 % bootstrap over scenes within task.\n")
    Dall = {**D.series}
    ser = {**{u: {"stac_single": s} for u, s in series5.items()}, **{u: {"stac_single": v["stac_single"]} for u, v in Dall.items()}}
    sets = [(f"r{R5}", E5, R5), ("r10 matched (same cells and seeds)", E10m, 10),
            ("r10 exact (same scenes)", {g: E10x[g] for g in E5}, 10), ("r10 exact (all 500 scenes; reference)", D.E, 10)]
    rows, out = [], []
    for lab, E, r in sets:
        sh = Shim(D, E, r, ser, lab)
        cuts = [("q=0.25", RA.cut_of(0.25, sh))] + ([("130 steps", RA.cut_of(130, sh))] if r != 10 else [])
        for cname, c in cuts:
            ent = [(D.g_task[D.gix[g]], D.gix[g], int(x.fail), float(np.max(ser[x.uid]["stac_single"][:c])))
                   for g, d in E.items() for x in d.values() if x.fail or x.n_calls >= c]
            R = RP.score_auroc(D, ent) if ent else dict(auc=np.nan, n_pairs=0, n_eps=0, n_inits=0, ci={"init": (np.nan,) * 2})
            rows.append([lab, "same-task", f"{cname} ({c} calls = {c * r} steps)", R["n_eps"], R["n_inits"], R["n_pairs"],
                         pct(R["auc"]), fmt_ci(R["ci"]["init"], 100, 1)])
            out.append(dict(set=lab, kind="same_task", cutoff=cname, cut_calls=c, cut_steps=c * r, n_episodes=R["n_eps"],
                            n_inits=R["n_inits"], n_pairs=R["n_pairs"], value=R["auc"], init_lo=R["ci"]["init"][0],
                            init_hi=R["ci"]["init"][1]))
            if lab.endswith("reference)") and cname == "q=0.25":
                p3 = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_P3_level_table.csv")
                ref = float(p3[(p3.policy == "SmolVLA") & (p3.stat == "stac_single_q025_same_task")].value.iloc[0])
                assert abs(R["auc"] - ref) < 1e-9, (R["auc"], ref)
        P = RA.build_pairs(sh, "E")
        st = RA.pair_stats(sh, P, sh.wsets())
        for q in (0.25, 0.50):
            x = next((y for y in st if y["detector"] == "stac_single" and y["window"] == RA.wname(q) and y["fail_type"] == "ALL"), None)
            c = RA.cut_of(q, sh)
            if x is None or not x["n_pairs"]:
                rows.append([lab, "matched pairs", f"q={q:.2f} ({c} calls = {c * r} steps)", "-", 0, 0, "-", "-"])
                out.append(dict(set=lab, kind="matched_pairs", cutoff=f"q={q:.2f}", cut_calls=c, cut_steps=c * r, n_pairs=0))
                continue
            rows.append([lab, "matched pairs", f"q={q:.2f} ({c} calls = {c * r} steps)", "-", x["n_inits"], x["n_pairs"],
                         pct(x["share"]), fmt_ci((x["init_lo"], x["init_hi"]), 100, 1)])
            out.append(dict(set=lab, kind="matched_pairs", cutoff=f"q={q:.2f}", cut_calls=c, cut_steps=c * r,
                            n_inits=x["n_inits"], n_pairs=x["n_pairs"], value=x["share"], init_lo=x["init_lo"],
                            init_hi=x["init_hi"]))
            if lab.endswith("reference)") and q == 0.25:
                a4 = pd.read_csv(RC.OUT / "A4_matched_pairs.csv")
                ref = float(a4[(a4.detector == "stac_single") & (a4.window == "q=0.25") & (a4.fail_type == "ALL") & (a4.pairs == "E")].share.iloc[0])
                assert abs(x["share"] - ref) < 1e-9, (x["share"], ref)
    md.append(RC.fmt_table(rows, ["rollout set", "statistic", "cutoff", "episodes", "scenes", "pairs", "AUROC / share %",
                                  "[init]"]))
    md.append("\nReference rows (r10 exact, all 500 scenes) reproduce results/rep_pi0 P3 SmolVLA STAC-Single same-task "
              "q = 0.25 and results/rep A4 matched STAC-Single q = 0.25 (asserted).\n")
    csvs["S5_stac_single"] = pd.DataFrame(out)


# ===================================================================================================== main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    plan, meta, recs, ok, t_cache = cache_c5(args.workers)
    D = RA.Data(args.n_boot)
    rows5, chks = load_c5(D, ok)
    series5 = {u: s for u, (_, s) in rows5.items()}
    rows5r = {u: r for u, (r, _) in rows5.items()}
    E5, E10m, E10x, missing = build_sets(D, rows5)
    n_planned = len(plan)
    partial = len(recs) < n_planned
    md = [f"# Campaign 5: SmolVLA re-planning every {R5} env steps vs every 10 (LIBERO-10){' -- CODE-PATH TEST' if TEST else ''}\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M:%S')} by scripts/replan_analysis.py (n_boot {args.n_boot}). "
          + (f"**PARTIAL DATA: {len(rows5)} of {n_planned} planned episodes used** "
             f"({len(recs)} finished records, {sum(1 for r in recs if r.get('error'))} with error); numbers change "
             "as the campaign proceeds.\n" if partial else f"Complete campaign: {len(rows5)} of {n_planned} planned episodes used.\n")
          + (f"\nCODE-PATH TEST: REPLAN_C5={C5}, REPLAN_R={R5}, seeds {SEEDS5}. Not a result.\n" if TEST else "")
          + f"\nr10 side: results/rep (episodes.csv built {time.strftime('%Y-%m-%d %H:%M', time.localtime((RC.OUT / 'episodes.csv').stat().st_mtime))}; "
          f"campaigns 1 + 2, complete). Scenes: 500 LIBERO-10 cells; r{R5} noise seeds {SEEDS5}.\n"]
    csvs = {}
    section_S0(D, plan, meta, recs, ok, rows5, chks, missing, md, csvs)
    section_S1(D, E5, E10m, E10x, md, csvs)
    section_S2(D, E5, E10m, E10x, md, csvs)
    section_S3(D, E5, E10m, E10x, md, csvs)
    section_S4(D, E5, E10m, E10x, md, csvs)
    section_S5(D, E5, E10m, E10x, series5, md, csvs)
    files = []
    for k, df in csvs.items():
        p = OUT / f"{k}.csv"
        df.to_csv(p, index=False)
        files.append(str(p.relative_to(RC.RUN)) if p.is_relative_to(RC.RUN) else str(p))
    md.append(f"\nFiles: {', '.join(files)}; per-episode cache {CACHE}. Cache step {t_cache:.0f} s, total "
              f"{time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"wrote {OUT / 'summary.md'} ({len(rows5)} r{R5} episodes used of {n_planned} planned; {time.time() - t0:.0f} s)")
    _ = rows5r


if __name__ == "__main__":
    main()
