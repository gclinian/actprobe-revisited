"""[exp-T7] Campaign 7 (SmolVLA, LIBERO-10, Gaussian pixel noise sd 2 on every policy image) against the clean re-plan-10
rollouts of the same scenes: N0-N5 -> results/sensor/summary.md + one csv per table.

  python scripts/sensor_analysis.py [--n-boot 2000] [--workers 3]      (analysis env: source env.sh; CPU only)
  driver: bash scripts/sensor_pipeline.sh  (lock, nice 5, log logs/sensor/)

Data (only FINISHED episodes without error = LAST record of a key in episodes.jsonl; runs on partial data):
  noisy = data/smolvla_nominal/campaign7 (preset sensor_l10): 500 cells x noise seeds 0, 2, 3; every episode starts
          from the scene of the campaign-1 seed-0 episode of its cell (checked per episode in step 1).
  clean = the existing replicates via rep_analysis.Data (results/rep/episodes.csv + calls.npz; campaign 1 seeds 0 / 1,
          campaign 2 seeds 2-5; complete). "clean matched" = the clean episodes of the SAME cells and noise seeds as
          the noisy episodes used; "clean exact" = all exact replicates E of the cell (seeds 0, 2-5, + seed 1 in the
          five LIVING_ROOM tasks).
Step 1 (cached, incremental, results/sensor/cache/<stem>.npz): per noisy episode the per-call chunk-overlap error tce
  (ownaudit_extra.feats on chunks_env, = rep_dataset / perturb_analysis), the scene check against the campaign-1 seed-0
  file of its cell, the comparison with the clean episode of the same cell and noise seed (first-call chunk, first
  call whose executed actions differ by > 0.05 / > 0.2 in env action units, max over the call's executed steps and the
  7 dimensions, as review_controls_diverge.py), and the realised image-noise statistics stored in the episode.
Statistics:
  N1 failure rate (mean over scenes of the scene's failure fraction), noisy vs clean matched / clean exact, paired.
  N2 same noise seed: share of (cell, seed) whose noisy outcome differs from the clean outcome with the same seed;
     flips S->F (clean success, noisy failure) and F->S; next to (i) the stored references: clean re-run floor
     (results/perturb S1 (a)) and 0.1 mm displacement (results/perturb S2), (ii) the fresh-noise-seed value recomputed
     on the same scenes: per noisy rollout, mean over the clean exact replicates with OTHER seeds of [clean outcome of
     its seed != replicate outcome] (paired difference noisy - fresh); and the results/perturb definition (clean seed 0
     vs seeds 2-5) on the same scenes. By scene type over the clean exact replicates: never-fail (k = 0), mixed,
     always-fail (k = n). First divergence call (thr 0.05 and 0.2): median, quartiles, never, at call 0.
  N3 within-scene outcome correlation = pooled pairwise ICC (rep_analysis A1) among the noisy rollouts of a scene,
     next to clean matched (same seeds) and clean exact on the same scenes; differences with the same resamples.
  N4 cross: pooled pairwise ICC of (noisy rollout, clean rollout of the scene) with (i) the same and (ii) OTHER noise
     seeds, next to the ICC among clean exact replicates; replicate reference (rep_analysis A2): same-task AUROC of a
     noisy episode scored by the failure fraction of m clean rollouts of its scene with other seeds (m = 1, 2, 4,
     all), next to the clean matched episode scored by the same pool.
  N5 STAC-Single same-task AUROC at q = 0.25 (13 calls) among noisy rollouts and matched pairs (failed x successful
     noisy rollouts of one scene) at q = 0.25 / 0.50, next to clean matched / exact.
Bootstrap: rep_analysis.Data weights (seed 20261118): [init] = scenes resampled within task, [task] = tasks; 95 %.
Reproduction checks (asserted): clean exact on all 500 scenes reproduces results/rep A1 pooled ICC, results/rep_pi0
  P3 SmolVLA STAC-Single same-task q = 0.25 and replicate reference m = 1, results/rep A4 matched STAC-Single q = 0.25.
Env overrides for code-path tests only: SENSOR_C7 (campaign dir), SENSOR_OUT (output dir), SENSOR_SEEDS, SENSOR_TEST=1.
"""
from __future__ import annotations

import argparse
import json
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
import rep_pi0_analysis as RP  # noqa: E402
import perturb_analysis as PA  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

C7 = Path(os.environ.get("SENSOR_C7", RC.RUN / "data/smolvla_nominal/campaign7"))
C1, C2 = RC.CAMP[1], RC.CAMP[2]
OUT = Path(os.environ.get("SENSOR_OUT", RC.RUN / "results/sensor"))
CACHE = OUT / "cache"
SEEDS7 = [int(s) for s in os.environ.get("SENSOR_SEEDS", "0,2,3").split(",")]
TEST = os.environ.get("SENSOR_TEST", "0") == "1"
CACHE_VERSION = 2
THR = (0.05, 0.2)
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


def div_calls(A, B):
    n = min(len(A["action"]), len(B["action"]))
    d = np.abs(A["action"][:n].astype(np.float64) - B["action"][:n]).max(1)
    calls = n // 10 + (1 if n % 10 else 0)
    dc = np.array([d[10 * c:10 * c + 10].max() for c in range(calls)])
    out = {}
    for thr in THR:
        w = np.flatnonzero(dc > thr)
        out[f"div_call_{thr}"] = int(w[0]) if len(w) else -1
    out["first_exec_diff"] = float(dc[0]) if len(dc) else np.nan
    out["actions_identical"] = bool(len(A["action"]) == len(B["action"]) and np.array_equal(A["action"], B["action"]))
    return out


def cache_one(args):
    rec, c1file, reffile = args
    out = CACHE / (_stem(rec) + ".npz")
    try:
        src = C7 / rec["file"]
        sig = f"{CACHE_VERSION}|{src.stat().st_size}|{src.stat().st_mtime_ns}|{reffile}"
        if out.exists():
            with np.load(out, allow_pickle=False) as z:
                if str(z["sig"]) == sig:
                    return rec["key"], None
        import ownaudit_extra as OX
        keys = ["chunks_env", "chunks", "emb", "action", "call_t", "call_state", "sim_state_after_init",
                "sim_state_settled", "fixture_pos", "fixture_quat", "model_body_pos", "model_body_quat", "meta_json"]
        import t7_finite
        with np.load(src, allow_pickle=False) as a:
            A = {k: a[k] for k in keys}
            ns = {k: a[k] for k in ("img_noise_stats", "image_noise_sd", "image_noise_seed") if k in a.files}
            nonfin = t7_finite.nonfinite_arrays(a)
        tce = OX.feats(np.asarray(A["chunks_env"]))["tce"]
        chk = dict(meta_replan=int(json.loads(str(A["meta_json"]))["replan"]), nonfinite=nonfin)
        with np.load(C1 / c1file, allow_pickle=False) as b:
            B = {k: b[k] for k in keys}
        sc = {k: _mad(A[k], B[k]) for k in ["sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
                                            "model_body_pos", "model_body_quat"]}
        sc["call_state0"] = _mad(A["call_state"][0], B["call_state"][0])
        chk["scene"] = sc
        chk["scene_identical"] = all(v == 0.0 for v in sc.values())
        if "img_noise_stats" in ns:
            st = ns["img_noise_stats"]
            chk["noise"] = dict(sd_meta=float(ns["image_noise_sd"]), seed=int(ns["image_noise_seed"]),
                                realised_sd=[float(st[:, c, 1].mean()) for c in (0, 1)],
                                realised_mean=[float(st[:, c, 0].mean()) for c in (0, 1)])
        if reffile is not None:
            with np.load(reffile, allow_pickle=False) as b:
                Rf = {k: b[k] for k in ["chunks", "emb", "action", "meta_json"]}
            mr = json.loads(str(Rf["meta_json"]))
            c0 = A["chunks"][0].astype(np.float64); r0 = Rf["chunks"][0].astype(np.float64)
            chk["clean"] = dict(noise_seed_equal=mr["noise_seed"] == json.loads(str(A["meta_json"]))["noise_seed"],
                                chunk0_maxabs=float(np.abs(c0 - r0).max()), chunk0_row0_meanabs=float(np.abs(c0[0] - r0[0]).mean()),
                                emb0_maxabs=_mad(A["emb"][0], Rf["emb"][0]), **div_calls(A, Rf))
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, sig=np.array(sig), tce=tce, chk=np.array(json.dumps(chk)))
        os.replace(tmp, out)
        return rec["key"], None
    except Exception as e:  # noqa: BLE001
        return rec["key"], f"{type(e).__name__}: {e}"


def cache_c7(workers):
    plan = RC.load_json_lines(C7 / "plan.jsonl") if (C7 / "plan.jsonl").exists() else []
    meta = json.load(open(C7 / "meta.json")) if (C7 / "meta.json").exists() else {}
    recs = list({r["key"]: r for r in RC.load_json_lines(C7 / "episodes.jsonl")}.values()) \
        if (C7 / "episodes.jsonl").exists() else []
    ok = [r for r in recs if not r.get("error") and r["bench"] == RC.BENCH and int(r["seed"]) in SEEDS7]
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


def load_c7(ok):
    rows, chks = {}, {}
    for r in ok:
        with np.load(CACHE / (_stem(r) + ".npz"), allow_pickle=False) as z:
            tce, chk = np.asarray(z["tce"]), json.loads(str(z["chk"]))
        uid = "c7|" + r["key"]
        rows[uid] = (Row(uid=uid, task=r["task"], init=int(r["init"]), seed=int(r["seed"]), fail=int(not r["success"]),
                         n_calls=int(r["n_calls"]), type="failure" if not r["success"] else "success", t_event=None,
                         campaign=7, T=int(r["T"])), np.cumsum(tce.astype(np.float64)))
        chks[uid] = chk
    return rows, chks


# ===================================================================================================== containers
class Shim:
    def __init__(self, D, E, replan, series, name):
        self.inits, self.g_task, self.W, self.B, self.tasks = D.inits, D.g_task, D.W, D.B, D.tasks
        self.E, self.replan, self.series, self.name = E, replan, series, name
        self.limit_calls = RA.LIMIT_STEPS // replan
        self.avail = ["stac_single"]
        self.policy, self.by_g = "smolvla", {}

    def wsets(self):
        return {"init": self.W["init"], "task": self.W["task"]}


def build_sets(D, rows7):
    E7 = defaultdict(dict)
    for uid, (r, _) in rows7.items():
        E7[(r.task, r.init)][uid] = r
    Em, Ex, missing = defaultdict(dict), defaultdict(dict), []
    for g, d in E7.items():
        for r in d.values():
            rc = D.by_g[g].get(r.seed)
            if rc is None or rc.in_E != 1:
                missing.append(r.uid)
                continue
            Em[g][rc.uid] = rc
        Ex[g] = dict(D.E[g])
    return E7, Em, Ex, missing


def within_pairs(D, E, gis):
    out = defaultdict(list)
    for gi in gis:
        ys = [r.fail for r in E.get(D.inits[gi], {}).values()]
        pa = list(combinations(ys, 2))
        out["P"].append(len(pa)); out["YY"].append(sum(a * b for a, b in pa)); out["Y"].append(sum(a + b for a, b in pa))
        out["N"].append(len(ys)); out["K"].append(sum(ys))
    return tuple(np.array(out[k], float) for k in ("P", "YY", "Y", "N", "K"))


def scene_type(D, g):
    ys = [r.fail for r in D.E[g].values()]
    k = sum(ys)
    return "never-fail" if k == 0 else ("always-fail" if k == len(ys) else "mixed")


TYPES = ["never-fail", "mixed", "always-fail"]


def groups_rows(D, gis, with_types=False):
    t = D.g_task[np.asarray(gis, int)] if len(gis) else np.array([], int)
    res = [(g, np.array([PA.in_group(D, tt, ex) for tt in t], bool)) for g, ex in PA.GROUPS]
    if with_types:
        ty = np.array([scene_type(D, D.inits[gi]) for gi in gis])
        res += [(f"scene type: {x}", ty == x) for x in TYPES]
    res += [(RC.short_task(D.tasks[ti]), t == ti) for ti in range(len(D.tasks))]
    return res


def _tk(lab, t_):
    return (lab in [g for g, _ in PA.GROUPS] or lab.startswith("scene type")) and len(set(t_)) > 1


# ===================================================================================================== sections
def section_N0(D, plan, meta, recs, rows7, chks, missing, md, csvs):
    md.append("\n## N0. Status and per-episode checks\n")
    fin = Counter(int(r["seed"]) for r in recs if not r.get("error"))
    err = [r for r in recs if r.get("error")]
    pl = Counter(int(p["seed"]) for p in plan)
    sc_ok = sum(c["scene_identical"] for c in chks.values())
    cl = [c["clean"] for c in chks.values() if "clean" in c]
    ns = [c["noise"] for c in chks.values() if "noise" in c]
    worst = {}
    for c in chks.values():
        for k, v in c["scene"].items():
            worst[k] = max(worst.get(k, 0.0), v)
    md.append(f"Campaign: {C7.relative_to(RC.RUN) if C7.is_relative_to(RC.RUN) else C7} (preset {meta.get('preset')}, "
              f"image noise sd {meta.get('image_noise_sd')}). Finished without error (last record of the key) per noise "
              "seed: " + ", ".join(f"seed {s} {fin.get(s, 0)}/{pl.get(s, 0)}" for s in sorted(pl)) +
              f"; last record with error: {len(err)}. **Episodes used: {len(rows7)}** (seeds {SEEDS7}; "
              f"{len({(r.task, r.init) for r, _ in rows7.values()})} scenes).\n")
    nf = [u for u, c in chks.items() if c.get("nonfinite")]
    md.append(f"\n- **Episodes with any non-finite recorded float array (must be 0): {len(nf)} of {len(chks)}**"
              + (f" -- e.g. {nf[0]}: {chks[nf[0]]['nonfinite']}" if nf else "") + " (img_noise_corr exempt: NaN by "
              "definition at call 0; scripts/t7_finite.py).\n")
    print(f"non-finite check: {len(nf)} of {len(chks)} campaign-7 episodes with a non-finite recorded value", flush=True)
    md.append(f"\n- Scene identical to the campaign-1 seed-0 episode of the cell (sim state after set_init_state and "
              f"after the settle steps, fixture pos / quat, model body pos / quat, first proprio state; exact): "
              f"{sc_ok} / {len(chks)}. Largest |difference|: " + ", ".join(f"{k} {v:.3g}" for k, v in worst.items()) + ".\n"
              f"- Clean episode with the same cell and noise seed found: {len(cl)} / {len(chks)} (noise seed equal: "
              f"{sum(x['noise_seed_equal'] for x in cl)}). First-call chunk (6 rows, normalised) bit-identical to it: "
              f"{sum(x['chunk0_maxabs'] == 0 for x in cl)}; max |difference| median "
              f"{np.median([x['chunk0_maxabs'] for x in cl]) if cl else np.nan:.3g}, range "
              f"[{min((x['chunk0_maxabs'] for x in cl), default=np.nan):.3g}, {max((x['chunk0_maxabs'] for x in cl), default=np.nan):.3g}]; "
              f"whole-episode executed actions bit-identical: {sum(x['actions_identical'] for x in cl)}.\n"
              f"- Realised image noise (noisy - clean, per call, mean over calls): episodes with noise statistics "
              f"{len(ns)}; sd agent view {np.mean([x['realised_sd'][0] for x in ns]) if ns else np.nan:.4f}, wrist "
              f"{np.mean([x['realised_sd'][1] for x in ns]) if ns else np.nan:.4f}; mean "
              f"{np.mean([x['realised_mean'][0] for x in ns]) if ns else np.nan:+.4f} / {np.mean([x['realised_mean'][1] for x in ns]) if ns else np.nan:+.4f}.\n"
              f"- Noisy episodes without a matching clean exact replicate of the same seed: {len(missing)}.\n")
    csvs["N0_status"] = pd.DataFrame([dict(uid=u, scene_identical=c["scene_identical"],
                                           **{f"scene_{k}": v for k, v in c["scene"].items()},
                                           **{f"clean_{k}": v for k, v in c.get("clean", {}).items()},
                                           **{f"noise_{k}": (json.dumps(v) if isinstance(v, list) else v) for k, v in c.get("noise", {}).items()})
                                      for u, c in chks.items()])


def section_N1(D, E7, Em, Ex, md, csvs):
    md.append("\n## N1. Failure rate, noisy vs clean (same scenes)\n")
    md.append("Mean over scenes of the scene's failure fraction (scene weight 1). clean matched = the same cells and "
              "noise seeds as the noisy rollouts; clean exact = all exact replicates of the same scenes. Differences "
              "paired per scene. [init] = 95 % bootstrap over scenes within task; [task] = over tasks.\n")
    gis = np.array([D.gix[g] for g in sorted(E7, key=lambda g: D.gix[g]) if Em.get(g)], int)
    if not len(gis):
        md.append("\nNo noisy episode yet.\n"); return
    fn = np.array([np.mean([r.fail for r in E7[D.inits[g]].values()]) for g in gis])
    fm = np.array([np.mean([r.fail for r in Em[D.inits[g]].values()]) for g in gis])
    fx = np.array([np.mean([r.fail for r in Ex[D.inits[g]].values()]) for g in gis])
    nn = np.array([len(E7[D.inits[g]]) for g in gis])
    rows, out = [], []
    for lab, m in groups_rows(D, gis):
        if not m.any():
            continue
        tk = _tk(lab, D.g_task[gis[m]])
        vn, vm, vx = wstat(D, gis[m], fn[m]), wstat(D, gis[m], fm[m]), wstat(D, gis[m], fx[m])
        dm, dx = wstat(D, gis[m], fn[m] - fm[m]), wstat(D, gis[m], fn[m] - fx[m])
        c_dm, c_dx = cell(dm, signed=True), cell(dx, signed=True)
        if not tk:
            c_dm[-1] = c_dx[-1] = "-"
        rows.append([lab, int(m.sum()), int(nn[m].sum())] + cell(vn, task=False) + cell(vm, task=False) + c_dm
                    + cell(vx, task=False) + c_dx)
        out.append(dict(scope=lab, scenes=int(m.sum()), noisy_episodes=int(nn[m].sum()), **rec_of("fail_noisy", vn),
                        **rec_of("fail_clean_matched", vm), **rec_of("diff_noisy_minus_clean_matched", dm),
                        **rec_of("fail_clean_exact", vx), **rec_of("diff_noisy_minus_clean_exact", dx)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", "noisy episodes", "fail % noisy", "[init]", "fail % clean matched",
                                  "[init]", "noisy - clean matched (points)", "[init]", "[task]", "fail % clean exact",
                                  "[init]", "noisy - clean exact (points)", "[init]", "[task]"]))
    csvs["N1_failure_rate"] = pd.DataFrame(out)


def stored_refs():
    s1 = pd.read_csv(RC.RUN / "results/perturb/S1_rerun_floor.csv")
    s1 = s1[s1["stat"] == "(a) same outcome"].iloc[0]
    s2 = pd.read_csv(RC.RUN / "results/perturb/S2_same_noise.csv")
    s2 = s2[s2.level_um == 100].iloc[0]
    return dict(floor=(1 - s1.share, 1 - s1.share_init_hi, 1 - s1.share_init_lo),
                disp01=(s2.dis_vs_level0, s2.dis_vs_level0_init_lo, s2.dis_vs_level0_init_hi),
                fresh_perturb=(s2.fresh_noise_level0_vs_s2_5, s2.fresh_noise_level0_vs_s2_5_init_lo,
                               s2.fresh_noise_level0_vs_s2_5_init_hi))


def section_N2(D, E7, Ex, chks, md, csvs):
    md.append("\n## N2. Same noise seed: noisy outcome against the clean outcome with the same noise seed\n")
    ref = stored_refs()
    md.append("Per scene: disagreement = mean over its noisy rollouts of [noisy outcome != clean outcome of the same "
              "cell and noise seed]; fresh noise = mean over its noisy rollouts of the mean over the clean exact "
              "replicates with OTHER seeds of [clean outcome of the rollout's seed != replicate outcome] (what a fresh "
              "noise seed does on the same scenes); paired difference = disagreement - fresh noise (points). 'perturb "
              "definition' = clean seed 0 vs clean seeds 2-5 (results/perturb S2 'fresh noise', 18.5 % on all 500 "
              "scenes) on the same scenes. Flips: S->F = clean success, noisy failure. Scene type over the clean exact "
              "replicates. Stored references (all 500 scenes, noise seed 0, from results/perturb csv): clean re-run "
              f"floor {pct(ref['floor'][0])} % {fmt_ci(ref['floor'][1:], 100, 1)}; 0.1 mm displacement "
              f"{pct(ref['disp01'][0])} % {fmt_ci(ref['disp01'][1:], 100, 1)}; fresh noise seed (perturb definition) "
              f"{pct(ref['fresh_perturb'][0])} % {fmt_ci(ref['fresh_perturb'][1:], 100, 1)}.\n")
    gis, A = [], defaultdict(list)
    per_ep = []
    for g in sorted(E7, key=lambda g: D.gix[g]):
        byc = {x.seed: x for x in Ex[g].values()}
        dis, fr, sf, fs, n = [], [], 0, 0, 0
        for r in E7[g].values():
            if r.seed not in byc:
                continue
            yc = byc[r.seed].fail
            others = [x.fail for s, x in byc.items() if s != r.seed]
            if not others:
                continue
            n += 1
            dis.append(r.fail != yc); fr.append(np.mean([yc != o for o in others]))
            sf += int(yc == 0 and r.fail == 1); fs += int(yc == 1 and r.fail == 0)
            c = chks[r.uid].get("clean", {})
            per_ep.append(dict(uid=r.uid, gi=D.gix[g], seed=r.seed, type=scene_type(D, g), clean_fail=yc, noisy_fail=r.fail,
                               **{k: c.get(k) for k in ("div_call_0.05", "div_call_0.2", "first_exec_diff", "chunk0_maxabs")}))
        if not n:
            continue
        gis.append(D.gix[g])
        A["dis"].append(np.mean(dis)); A["fresh"].append(np.mean(fr)); A["sf"].append(sf); A["fs"].append(fs); A["n"].append(n)
        A["nS"].append(sum(1 for r in E7[g].values() if r.seed in byc and byc[r.seed].fail == 0))
        A["nF"].append(sum(1 for r in E7[g].values() if r.seed in byc and byc[r.seed].fail == 1))
        p0 = [x.fail for s, x in byc.items() if s in (2, 3, 4, 5)]
        A["pert"].append(np.mean([byc[0].fail != v for v in p0]) if 0 in byc and p0 else np.nan)
    if not gis:
        md.append("\nNothing computable yet.\n"); return
    A = {k: np.array(v, float) for k, v in A.items()}
    gis = np.array(gis, int)
    rows, out = [], []
    for lab, m in groups_rows(D, gis, with_types=True):
        if not m.any():
            continue
        tk = _tk(lab, D.g_task[gis[m]])
        vd, vf = wstat(D, gis[m], A["dis"][m]), wstat(D, gis[m], A["fresh"][m])
        vdd = wstat(D, gis[m], A["dis"][m] - A["fresh"][m])
        pm = m & np.isfinite(A["pert"])
        vp = wstat(D, gis[pm], A["pert"][pm]) if pm.any() else (np.nan, (np.nan,) * 2, (np.nan,) * 2)
        cd, cdd = cell(vd), cell(vdd, signed=True)
        if not tk:
            cd[-1] = cdd[-1] = "-"
        sf, fs, nS, nF = int(A["sf"][m].sum()), int(A["fs"][m].sum()), int(A["nS"][m].sum()), int(A["nF"][m].sum())
        rows.append([lab, int(m.sum()), int(A["n"][m].sum())] + cd + [f"{sf} / {fs}",
                    f"{pct(sf / nS) if nS else '-'} / {pct(fs / nF) if nF else '-'}"] + cell(vf, task=False) + cdd
                    + cell(vp, task=False))
        out.append(dict(scope=lab, scenes=int(m.sum()), pairs=int(A["n"][m].sum()), **rec_of("disagree", vd),
                        flips_SF=sf, flips_FS=fs, clean_successes=nS, clean_failures=nF,
                        **rec_of("fresh_noise_same_scenes", vf), **rec_of("disagree_minus_fresh", vdd),
                        **rec_of("fresh_perturb_definition", vp)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", "(cell, seed) pairs", "disagree noisy vs clean same seed %", "[init]",
                                  "[task]", "flips S->F / F->S", "S->F % of clean succ. / F->S % of clean fail.",
                                  "fresh noise (same scenes) %", "[init]", "disagree - fresh (points)", "[init]", "[task]",
                                  "perturb definition (s0 vs s2-5) %", "[init]"]))
    md.append(f"\nReferences (stored, all 500 scenes): re-run floor {pct(ref['floor'][0])} %, 0.1 mm displacement "
              f"{pct(ref['disp01'][0])} %, fresh noise seed {pct(ref['fresh_perturb'][0])} %.\n")
    csvs["N2_same_noise"] = pd.DataFrame(out)
    # divergence
    pe = pd.DataFrame(per_ep)
    drows, dout = [], []
    for lab, sub in [("all", pe)] + [(f"scene type: {t}", pe[pe.type == t]) for t in TYPES] + \
                    [("outcome same", pe[pe.clean_fail == pe.noisy_fail]), ("outcome flipped", pe[pe.clean_fail != pe.noisy_fail])]:
        if not len(sub) or sub["div_call_0.05"].isna().all():
            continue
        r = [lab, len(sub)]
        rec = dict(subset=lab, n=len(sub))
        for thr in THR:
            v = sub[f"div_call_{thr}"].astype(float).values
            d = v[v >= 0]
            r += [f"{np.median(d):.0f} ({np.percentile(d, 25):.0f}, {np.percentile(d, 75):.0f})" if len(d) else "-",
                  int((v < 0).sum()), int((v == 0).sum())]
            rec.update({f"div_{thr}_median": float(np.median(d)) if len(d) else np.nan,
                        f"div_{thr}_q25": float(np.percentile(d, 25)) if len(d) else np.nan,
                        f"div_{thr}_q75": float(np.percentile(d, 75)) if len(d) else np.nan,
                        f"div_{thr}_never": int((v < 0).sum()), f"div_{thr}_at_call0": int((v == 0).sum())})
        fe = sub.first_exec_diff.astype(float)
        r += [f"{fe.median():.3f} ({fe.quantile(.25):.3f}, {fe.quantile(.75):.3f})"]
        rec.update(first_exec_diff_median=float(fe.median()))
        drows.append(r); dout.append(rec)
    md.append("\nFirst policy call (0-based; call c executes env steps 10c..10c+9) at which the executed actions differ "
              "from the clean rollout with the same noise seed by more than thr (max over the call's steps and the 7 "
              "action dimensions, env action units, common length), median (quartiles) over the pairs that diverge; "
              "never = no call of the common length exceeds thr. Last column: difference of the first call's 10 "
              "executed actions.\n\n")
    md.append(RC.fmt_table(drows, ["subset", "pairs", "div. call thr 0.05", "never", "at call 0", "div. call thr 0.2",
                                   "never", "at call 0", "first-call executed difference"]))
    csvs["N2_divergence"] = pd.DataFrame(dout)
    csvs["N2_per_episode"] = pe


def section_N3(D, E7, Em, Ex, md, csvs):
    md.append("\n## N3. Within-scene outcome correlation among the noisy rollouts of a scene (pooled pairwise ICC)\n")
    md.append("rep_analysis A1 pairwise ICC (task rate of the same set, recomputed per resample) on the scenes with >= 2 "
              "noisy rollouts; clean matched (same seeds) / clean exact on the SAME scenes; differences use the same "
              "resamples. Reference: clean exact on all 500 scenes (= results/rep A1 pooled, asserted).\n")
    gis = np.array([D.gix[g] for g in sorted(E7, key=lambda g: D.gix[g]) if len(E7[g]) >= 2], int)
    allg = np.arange(len(D.inits))
    ref = PA.icc_pairs(D, allg, D.g_task[allg], *within_pairs(D, D.E, allg))
    a1 = pd.read_csv(RC.OUT / "A1_icc.csv")
    a1p = float(a1[a1.task == "pooled"].icc_pair.iloc[0])
    assert abs(ref[0] - a1p) < 1e-9, (ref[0], a1p)
    rows, out = [], []
    for lab, m in (groups_rows(D, gis) if len(gis) else []):
        if not m.any():
            continue
        g_, t_ = gis[m], D.g_task[gis[m]]
        An = within_pairs(D, E7, g_)
        if An[0].sum() == 0:
            continue
        Am, Ax = within_pairs(D, Em, g_), within_pairs(D, Ex, g_)
        i_n, im, dm = PA.icc_diff(D, g_, t_, An, Am)
        _, ix, dx = PA.icc_diff(D, g_, t_, An, Ax)
        tk = _tk(lab, t_)
        c_dm, c_dx = cell(dm, 1, 3, True), cell(dx, 1, 3, True)
        if not tk:
            c_dm[-1] = c_dx[-1] = "-"
        rows.append([lab, len(g_), int(An[3].sum()), int(An[0].sum()), f3(i_n[0]), fmt_ci(i_n[1]),
                     fmt_ci(i_n[2]) if tk else "-", f3(im[0]), fmt_ci(im[1])] + c_dm + [f3(ix[0]), fmt_ci(ix[1])] + c_dx)
        out.append(dict(scope=lab, scenes=len(g_), noisy_episodes=int(An[3].sum()), noisy_pairs=int(An[0].sum()),
                        icc_noisy=i_n[0], icc_noisy_init_lo=i_n[1][0], icc_noisy_init_hi=i_n[1][1],
                        icc_noisy_task_lo=i_n[2][0], icc_noisy_task_hi=i_n[2][1], icc_clean_matched=im[0],
                        icc_clean_matched_init_lo=im[1][0], icc_clean_matched_init_hi=im[1][1],
                        **rec_of("diff_noisy_minus_clean_matched", dm), icc_clean_exact=ix[0],
                        icc_clean_exact_init_lo=ix[1][0], icc_clean_exact_init_hi=ix[1][1],
                        **rec_of("diff_noisy_minus_clean_exact", dx)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", "noisy episodes", "noisy pairs", "ICC noisy", "[init]", "[task]",
                                  "ICC clean matched (same seeds)", "[init]", "noisy - clean matched", "[init]", "[task]",
                                  "ICC clean exact", "[init]", "noisy - clean exact", "[init]", "[task]"])
              if rows else "\nNo scene has >= 2 finished noisy rollouts yet: not computable.\n")
    md.append(f"\nReference: clean exact replicates, all 500 scenes: {f3(ref[0])} {fmt_ci(ref[1])} [task] {fmt_ci(ref[2])} "
              f"(results/rep/A1_icc.csv pooled: {a1p:.6f}).\n")
    out.append(dict(scope="reference clean exact all 500 scenes", scenes=500, icc_clean_exact=ref[0],
                    icc_clean_exact_init_lo=ref[1][0], icc_clean_exact_init_hi=ref[1][1]))
    csvs["N3_icc"] = pd.DataFrame(out)


def _ref_entries(D, E_scored, pool_of, m):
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


def ref_rows(D, pools, ms_all=(1, 2, 4, "all")):
    rows, out = [], []
    for lab, Es, plab, pool_of in pools:
        for m in ms_all:
            if m == "all":
                ent = _all_entries(D, Es, pool_of)
                if not ent:
                    continue
                R = RP.score_auroc(D, ent)
                auc, P, ci_, ne, ni = R["auc"], R["n_pairs"], R["ci"], R["n_eps"], R["n_inits"]
            else:
                ent = _ref_entries(D, Es, pool_of, m)
                if not ent:
                    continue
                R = RA.ref_auroc(D, ent, m)
                auc, P, ci_, ne, ni = R["auc"], int(R["P"]), R["ci"], R["n_eps"], R["n_inits"]
            rows.append([lab, plab, m, ne, ni, P, pct(auc), fmt_ci(ci_["init"], 100, 1), fmt_ci(ci_["task"], 100, 1)])
            out.append(dict(scored=lab, pool=plab, m=str(m), n_episodes=ne, n_inits=ni, n_pairs=P, auroc=auc,
                            init_lo=ci_["init"][0], init_hi=ci_["init"][1], task_lo=ci_["task"][0], task_hi=ci_["task"][1]))
    return rows, out


def section_N4(D, E7, Em, Ex, md, csvs):
    md.append("\n## N4. Noisy outcome against clean outcomes of the same scene\n")
    md.append("Pooled pairwise ICC (A1 definition) of the pairs (noisy rollout, clean rollout of one scene): (i) same "
              "noise seed, (ii) OTHER noise seeds (noisy rollout x every clean exact replicate with another seed); task "
              "rate over the episodes entering the pairs, recomputed per resample. Reference: ICC among the clean exact "
              "replicates of the same scenes (clean vs clean, different noise by construction). If the image noise "
              "changed nothing about how the scene determines success, (ii) would equal the reference.\n")
    gis, A = [], defaultdict(list)
    for g in sorted(E7, key=lambda g: D.gix[g]):
        rn = list(E7[g].values())
        byc = {x.seed: x for x in Ex[g].values()}
        same = [(r.fail, byc[r.seed].fail) for r in rn if r.seed in byc]
        diff = [(r.fail, x.fail) for r in rn for s, x in byc.items() if s != r.seed]
        yc = [x.fail for x in byc.values()]
        among = list(combinations(yc, 2))
        if not same or not diff or not among:
            continue
        gis.append(D.gix[g])
        for nm, pa, NK in (("s", same, (len(rn) + len(same), sum(r.fail for r in rn) + sum(b for _, b in same))),
                           ("d", diff, (len(rn) + len(yc), sum(r.fail for r in rn) + sum(yc))),
                           ("a", among, (len(yc), sum(yc)))):
            A[nm + "P"].append(len(pa)); A[nm + "YY"].append(sum(a * b for a, b in pa)); A[nm + "Y"].append(sum(a + b for a, b in pa))
            A[nm + "N"].append(NK[0]); A[nm + "K"].append(NK[1]); A[nm + "dis"].append(np.mean([a != b for a, b in pa]))
    A = {k: np.array(v, float) for k, v in A.items()}
    gis = np.array(gis, int)
    rows, drows, out = [], [], []
    for lab, m in (groups_rows(D, gis) if len(gis) else []):
        if not m.any():
            continue
        g_, t_ = gis[m], D.g_task[gis[m]]
        S, Dn, Am = [tuple(A[p + k][m] for k in ("P", "YY", "Y", "N", "K")) for p in ("s", "d", "a")]
        i_s, i_a, d_s = PA.icc_diff(D, g_, t_, S, Am)
        i_d, _, d_d = PA.icc_diff(D, g_, t_, Dn, Am)
        tk = _tk(lab, t_)
        cs, cd = cell(d_s, 1, 3, True), cell(d_d, 1, 3, True)
        vs, vd, va = wstat(D, g_, A["sdis"][m]), wstat(D, g_, A["ddis"][m]), wstat(D, g_, A["adis"][m])
        dd = wstat(D, g_, A["ddis"][m] - A["adis"][m])
        cdd = cell(dd, signed=True)
        if not tk:
            cs[-1] = cd[-1] = cdd[-1] = "-"
        rows.append([lab, len(g_), int(S[0].sum()), f3(i_s[0]), fmt_ci(i_s[1]), int(Dn[0].sum()), f3(i_d[0]),
                     fmt_ci(i_d[1]), f3(i_a[0]), fmt_ci(i_a[1])] + cs[:2] + cd)
        drows.append([lab, len(g_)] + cell(vs, task=False) + cell(vd, task=False) + cell(va, task=False) + cdd)
        out.append(dict(scope=lab, scenes=len(g_), same_pairs=int(S[0].sum()), diff_pairs=int(Dn[0].sum()),
                        icc_same_noise=i_s[0], icc_same_noise_init_lo=i_s[1][0], icc_same_noise_init_hi=i_s[1][1],
                        icc_other_noise=i_d[0], icc_other_noise_init_lo=i_d[1][0], icc_other_noise_init_hi=i_d[1][1],
                        icc_clean_among=i_a[0], icc_clean_among_init_lo=i_a[1][0], icc_clean_among_init_hi=i_a[1][1],
                        **rec_of("icc_same_minus_among", d_s), **rec_of("icc_other_minus_among", d_d),
                        **rec_of("disagree_same_noise", vs), **rec_of("disagree_other_noise", vd),
                        **rec_of("disagree_clean_among", va), **rec_of("disagree_other_minus_among", dd)))
    if rows:
        md.append(RC.fmt_table(rows, ["scope", "scenes", "same-noise pairs", "ICC (i) same noise", "[init]",
                                      "other-noise pairs", "ICC (ii) other noise", "[init]", "ICC clean vs clean",
                                      "[init]", "(i) - clean", "[init]", "(ii) - clean", "[init]", "[task]"]))
        md.append("\nDisagreement (% of pairs with different outcomes, mean over scenes):\n\n")
        md.append(RC.fmt_table(drows, ["scope", "scenes", "noisy vs clean same noise %", "[init]",
                                       "noisy vs clean other noise %", "[init]", "clean vs clean %", "[init]",
                                       "other noise - clean (points)", "[init]", "[task]"]))
    else:
        md.append("\nNothing computable yet.\n")
    csvs["N4_cross"] = pd.DataFrame(out)
    # replicate reference
    md.append("\nReplicate reference: same-task AUROC % (ties 0.5, pair-weighted over tasks) of an episode scored by "
              "the failure fraction of m clean rollouts of its scene with OTHER noise seeds (clean exact replicates; "
              "exact average over m-subsets, rep_analysis A2); clean matched episodes scored by the identical pool for "
              "comparison (stored clean values on all 500 scenes: m = 1 73.7-74.0, m = 4 84.1-84.6).\n\n")
    pools = [("noisy episodes", E7, "clean exact replicates, other seeds",
              lambda g, r: [x.fail for x in Ex[g].values() if x.seed != r.seed]),
             ("clean matched episodes", Em, "clean exact replicates, other seeds",
              lambda g, r: [x.fail for x in Ex[g].values() if x.seed != r.seed])]
    rr, ro = ref_rows(D, pools)
    ent = _ref_entries(D, D.E, lambda g, r: [x.fail for x in D.E[g].values() if x.uid != r.uid], 1)
    R = RA.ref_auroc(D, ent, 1)
    p3 = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_P3_level_table.csv")
    refv = float(p3[(p3.policy == "SmolVLA") & (p3.stat == "replicate_reference_m1")].value.iloc[0])
    assert abs(R["auc"] - refv) < 1e-9, (R["auc"], refv)
    ent4 = _ref_entries(D, D.E, lambda g, r: [x.fail for x in D.E[g].values() if x.uid != r.uid], 4)
    R4 = RA.ref_auroc(D, ent4, 4)
    md.append(RC.fmt_table(rr, ["episodes scored", "pool", "m", "episodes", "scenes", "same-task pairs", "AUROC %",
                                "[init]", "[task]"]) if rr else "Nothing computable yet.\n")
    md.append(f"\nReference, clean exact replicates on all 500 scenes scored by other exact replicates: m = 1 "
              f"{pct(R['auc'])} {fmt_ci(R['ci']['init'], 100, 1)} (= results/rep_pi0 P3 {100 * refv:.2f}, asserted); m = 4 "
              f"{pct(R4['auc'])} {fmt_ci(R4['ci']['init'], 100, 1)}.\n")
    ro += [dict(scored="reference clean exact all scenes", pool="other exact replicates", m="1", n_episodes=R["n_eps"],
                n_inits=R["n_inits"], n_pairs=int(R["P"]), auroc=R["auc"], init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1]),
           dict(scored="reference clean exact all scenes", pool="other exact replicates", m="4", n_episodes=R4["n_eps"],
                n_inits=R4["n_inits"], n_pairs=int(R4["P"]), auroc=R4["auc"], init_lo=R4["ci"]["init"][0], init_hi=R4["ci"]["init"][1])]
    csvs["N4_replicate_reference"] = pd.DataFrame(ro)


def section_N5(D, E7, Em, Ex, series7, md, csvs):
    md.append("\n## N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on matched pairs\n")
    md.append("Score = running max up to the cutoff of the cumulative chunk-overlap error (ownaudit_extra.feats tce, = "
              "results/rep calls.npz). Same-task AUROC: all (failure, success still running at the cutoff) pairs of a "
              "task, pair-weighted over tasks (rep_pi0_analysis P3). Matched pairs: every (failed, successful) pair of "
              "rollouts of ONE scene within the set (rep_analysis A4, ties 0.5). q = 0.25 -> 13 calls = 130 steps; "
              "q = 0.50 -> 25 calls. [init] 95 % bootstrap. Stored clean values (all 500 scenes): same-task 71.1, "
              "matched pairs 60.5 (q = 0.25).\n")
    ser = {**{u: {"stac_single": s} for u, s in series7.items()}, **{u: {"stac_single": v["stac_single"]} for u, v in D.series.items()}}
    sets = [("noisy", E7), ("clean matched (same cells and seeds)", Em), ("clean exact (same scenes)", {g: Ex[g] for g in E7}),
            ("clean exact (all 500 scenes; reference)", D.E)]
    rows, out = [], []
    for lab, E in sets:
        sh = Shim(D, E, 10, ser, lab)
        c = RA.cut_of(0.25, sh)
        ent = [(D.g_task[D.gix[g]], D.gix[g], int(x.fail), float(np.max(ser[x.uid]["stac_single"][:c])))
               for g, d in E.items() for x in d.values() if x.fail or x.n_calls >= c]
        R = RP.score_auroc(D, ent) if ent else dict(auc=np.nan, n_pairs=0, n_eps=0, n_inits=0, ci={"init": (np.nan,) * 2})
        rows.append([lab, "same-task", f"q=0.25 ({c} calls)", R["n_eps"], R["n_inits"], R["n_pairs"], pct(R["auc"]),
                     fmt_ci(R["ci"]["init"], 100, 1)])
        out.append(dict(set=lab, kind="same_task", cutoff="q=0.25", cut_calls=c, n_episodes=R["n_eps"], n_inits=R["n_inits"],
                        n_pairs=R["n_pairs"], value=R["auc"], init_lo=R["ci"]["init"][0], init_hi=R["ci"]["init"][1]))
        if lab.endswith("reference)"):
            p3 = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_P3_level_table.csv")
            refv = float(p3[(p3.policy == "SmolVLA") & (p3.stat == "stac_single_q025_same_task")].value.iloc[0])
            assert abs(R["auc"] - refv) < 1e-9, (R["auc"], refv)
        P = RA.build_pairs(sh, "E")
        st = RA.pair_stats(sh, P, sh.wsets())
        for q in (0.25, 0.50):
            x = next((y for y in st if y["detector"] == "stac_single" and y["window"] == RA.wname(q) and y["fail_type"] == "ALL"), None)
            c = RA.cut_of(q, sh)
            if x is None or not x["n_pairs"]:
                rows.append([lab, "matched pairs", f"q={q:.2f} ({c} calls)", "-", 0, 0, "-", "-"])
                out.append(dict(set=lab, kind="matched_pairs", cutoff=f"q={q:.2f}", cut_calls=c, n_pairs=0))
                continue
            rows.append([lab, "matched pairs", f"q={q:.2f} ({c} calls)", "-", x["n_inits"], x["n_pairs"], pct(x["share"]),
                         fmt_ci((x["init_lo"], x["init_hi"]), 100, 1)])
            out.append(dict(set=lab, kind="matched_pairs", cutoff=f"q={q:.2f}", cut_calls=c, n_inits=x["n_inits"],
                            n_pairs=x["n_pairs"], value=x["share"], init_lo=x["init_lo"], init_hi=x["init_hi"]))
            if lab.endswith("reference)") and q == 0.25:
                a4 = pd.read_csv(RC.OUT / "A4_matched_pairs.csv")
                refv = float(a4[(a4.detector == "stac_single") & (a4.window == "q=0.25") & (a4.fail_type == "ALL") & (a4.pairs == "E")].share.iloc[0])
                assert abs(x["share"] - refv) < 1e-9, (x["share"], refv)
    md.append(RC.fmt_table(rows, ["rollout set", "statistic", "cutoff", "episodes", "scenes", "pairs", "AUROC / share %", "[init]"]))
    md.append("\nReference rows reproduce results/rep_pi0 P3 and results/rep A4 (asserted).\n")
    csvs["N5_stac_single"] = pd.DataFrame(out)


def consistency(D, rows7, chks):
    """tce series of noisy episodes whose actions are bit-identical to the clean episode must equal the clean series."""
    n = bad = 0
    for u, (r, s) in rows7.items():
        if chks[u].get("clean", {}).get("actions_identical"):
            rc = D.by_g[(r.task, r.init)].get(r.seed)
            if rc is None:
                continue
            n += 1
            ref = D.series[rc.uid]["stac_single"]
            bad += not (len(ref) == len(s) and np.array_equal(np.asarray(ref, np.float64), s))
    return n, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    plan, meta, recs, ok, t_cache = cache_c7(args.workers)
    D = RA.Data(args.n_boot)
    rows7, chks = load_c7(ok)
    series7 = {u: s for u, (_, s) in rows7.items()}
    E7, Em, Ex, missing = build_sets(D, rows7)
    n_planned = len(plan)
    partial = len(rows7) < n_planned or not n_planned
    md = [f"# Campaign 7: SmolVLA with Gaussian image noise (sd {meta.get('image_noise_sd')} grey levels) vs clean (LIBERO-10)"
          f"{' -- CODE-PATH TEST' if TEST else ''}\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M:%S')} by scripts/sensor_analysis.py (n_boot {args.n_boot}). "
          + (f"**PARTIAL DATA: {len(rows7)} of {n_planned} planned episodes used** ({len(recs)} keys with a record, "
             f"{sum(1 for r in recs if r.get('error'))} of them with an error as last record); numbers change as the "
             "campaign proceeds.\n" if partial else f"Complete campaign: {len(rows7)} of {n_planned} planned episodes used.\n")
          + (f"\nCODE-PATH TEST: SENSOR_C7={C7}, seeds {SEEDS7}. Not a result.\n" if TEST else "")
          + f"\nClean side: results/rep (episodes.csv built {time.strftime('%Y-%m-%d %H:%M', time.localtime((RC.OUT / 'episodes.csv').stat().st_mtime))}; "
          "campaigns 1 + 2, complete). No interpretation in this file.\n"]
    if rows7:
        n_id, bad = consistency(D, rows7, chks)
        assert bad == 0, f"{bad} of {n_id} action-identical episodes have a different STAC series than the clean one"
        md.append(f"Check: {n_id} noisy episodes have executed actions bit-identical to the clean episode with the same "
                  f"seed; their STAC series equal the clean series exactly ({bad} differ).\n")
    csvs = {}
    section_N0(D, plan, meta, recs, rows7, chks, missing, md, csvs)
    section_N1(D, E7, Em, Ex, md, csvs)
    section_N2(D, E7, Ex, chks, md, csvs)
    section_N3(D, E7, Em, Ex, md, csvs)
    section_N4(D, E7, Em, Ex, md, csvs)
    section_N5(D, E7, Em, Ex, series7, md, csvs)
    files = []
    for k, df in csvs.items():
        p = OUT / f"{k}.csv"
        df.to_csv(p, index=False)
        files.append(str(p.relative_to(RC.RUN)) if p.is_relative_to(RC.RUN) else str(p))
    md.append(f"\nFiles: {', '.join(files)}; per-episode cache {CACHE}. Cache step {t_cache:.0f} s, total {time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"wrote {OUT / 'summary.md'} ({len(rows7)} noisy episodes used of {n_planned} planned; {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
