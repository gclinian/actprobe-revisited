"""[exp-T7] Campaign 8 (replicates of the 3 mm displaced scenes) analysis: D0-D4 -> results/perturb_rep/summary.md + csv.

  python scripts/perturb_rep_analysis.py [--n-boot 2000]      (analysis env: source env.sh; CPU only)
  driver: bash scripts/perturb_rep_pipeline.sh  (lock, nice 5, log logs/perturb_rep/)

Rollouts (only FINISHED episodes without error = LAST record of a key; runs on partial data):
  displaced = rollouts of the displaced scene: campaign 4 level 3 mm (noise seed 0; all 500 cells) + campaign 8
              (data/smolvla_nominal/campaign8, noise seeds 2, 3; same displacement, asserted at plan and run time);
  original  = the clean exact replicates E of the undisplaced scene (rep_analysis.Data: seeds 0, 2-5, + 1 in the five
              LIVING_ROOM tasks; complete). "original same seeds" = the original rollouts with the seeds of the
              displaced rollouts of the scene (0, 2, 3).
Statistics (pooled pairwise ICC = rep_analysis A1 definition, task rate of the episodes entering the pairs,
recomputed in every bootstrap resample; [init] = scenes within task, [task] = tasks; 95 % percentile):
  D1 within-scene ICC among the displaced rollouts of a scene (scenes with >= 2), next to the original scene on the
     same seeds and on all exact replicates (same scenes); differences with the same resamples.
  D2 cross ICC of pairs (displaced rollout, original rollout of the same cell) with (ii) a DIFFERENT noise seed (all
     cross pairs) and (i) the same noise seed; next to the ICC among original exact replicates.
  D3 latent correlation of the two scene failure probabilities = ICC_cross(different seed) / sqrt(ICC_within displaced
     x ICC_within original), on the scenes with >= 2 displaced rollouts; within original = all exact replicates (main)
     or the same seeds (variant). The whole chain is recomputed in every resample (resamples with a non-positive
     product are dropped from the interval and counted).
  D4 replicate reference both ways (rep_analysis A2: score = failure fraction of m rollouts of the other scene version,
     exact average over m-subsets; same-task AUROC pair-weighted over tasks): displaced episode scored by m original
     rollouts with other seeds (m = 1, 2, 4); original episode scored by m displaced rollouts with other seeds (m = 1, 2);
     within-version references (original by original, displaced by displaced).
Reproduction checks (asserted): original exact on all 500 scenes reproduces results/rep A1 pooled ICC; the 3 mm seed-0
  episode scored by m = 1 seed 2-5 replicates reproduces results/perturb S4 (3 mm, m = 1).
Env overrides for code-path tests only: PREP_C4 (campaign-4 dir), PREP_C8 (campaign-8 dir), PREP_OUT (output dir), PREP_TEST=1.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict, namedtuple
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import perturb_analysis as PA  # noqa: E402
import sensor_analysis as SA  # noqa: E402  (within_pairs, groups_rows, ref_rows, _tk; importing has no side effects)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

C4 = Path(os.environ.get("PREP_C4", RC.RUN / "data/smolvla_nominal/campaign4"))
C8 = Path(os.environ.get("PREP_C8", RC.RUN / "data/smolvla_nominal/campaign8"))
OUT = Path(os.environ.get("PREP_OUT", RC.RUN / "results/perturb_rep"))
TEST = os.environ.get("PREP_TEST", "0") == "1"
LEVEL_UM = 3000
f3, pct, fmt_ci = RA.f3, RA.pct, RA.fmt_ci
wstat, cell, rec_of = PA.wstat, PA.cell, PA.rec_of
Row = namedtuple("Row", "uid task init seed fail n_calls type t_event campaign T")


def last_ok(p):
    if not Path(p).exists():
        return [], []
    recs = list({r["key"]: r for r in RC.load_json_lines(p)}.values())
    return recs, [r for r in recs if not r.get("error")]


def load_displaced():
    _, ok4 = last_ok(C4 / "episodes.jsonl")
    ok4 = [r for r in ok4 if r["perturb_um"] == LEVEL_UM]
    recs8, ok8 = last_ok(C8 / "episodes.jsonl")
    Ed = defaultdict(dict)
    for camp, rs in ((4, ok4), (8, ok8)):
        for r in rs:
            assert r["perturb_um"] == LEVEL_UM and r["reset_seed_from_seed"] == 0, r["key"]
            if camp == 8:
                assert r.get("dxdy_equal_c4") is True, r["key"]
            uid = f"c{camp}|{r['key']}"
            Ed[(r["task"], int(r["init"]))][uid] = Row(uid=uid, task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                                                       fail=int(not r["success"]), n_calls=int(r["n_calls"]),
                                                       type=None, t_event=None, campaign=camp, T=int(r["T"]))
    for g, d in Ed.items():
        seeds = [r.seed for r in d.values()]
        assert len(seeds) == len(set(seeds)), (g, seeds)
    return Ed, recs8, ok8, ok4


def same_seed_sets(D, Ed):
    Es = defaultdict(dict)
    for g, d in Ed.items():
        for r in d.values():
            x = D.by_g[g].get(r.seed)
            if x is not None and x.in_E == 1:
                Es[g][x.uid] = x
    return Es


def nonfinite_scan(ok8, ok4):
    """non-finite recorded float arrays per episode file (campaign 8 + campaign-4 3 mm), cached by size / mtime."""
    import t7_finite
    cp = OUT / "cache" / "nonfinite.json"
    cache = json.loads(cp.read_text()) if cp.exists() else {}
    res = {}
    for camp, root, rs in ((8, C8, ok8), (4, C4, ok4)):
        for r in rs:
            f = root / r["file"]
            st = f.stat()
            sig = f"{f}|{st.st_size}|{st.st_mtime_ns}"
            if sig not in cache:
                with np.load(f, allow_pickle=False) as z:
                    cache[sig] = t7_finite.nonfinite_arrays(z)
            res[f"c{camp}|{r['key']}"] = cache[sig]
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps(cache))
    return res


def section_D0(D, Ed, recs8, ok8, ok4, md, csvs):
    md.append("\n## D0. Data status\n")
    nf = nonfinite_scan(ok8, ok4)
    bad = {k: v for k, v in nf.items() if v}
    n8 = sum(1 for k in bad if k.startswith("c8|"))
    print(f"non-finite check: {n8} of {len(ok8)} campaign-8 episodes (and {len(bad) - n8} of {len(ok4)} campaign-4 3 mm) "
          "with a non-finite recorded value", flush=True)
    md.append(f"**Episodes with any non-finite recorded float array (must be 0): campaign 8 {n8} of {len(ok8)}; campaign-4 "
              f"3 mm {len(bad) - n8} of {len(ok4)}**" + (f" -- e.g. {next(iter(bad))}: {next(iter(bad.values()))}" if bad else "") + ".\n")
    plan = RC.load_json_lines(C8 / "plan.jsonl") if (C8 / "plan.jsonl").exists() else []
    fin = Counter(int(r["seed"]) for r in ok8)
    pl = Counter(int(p["seed"]) for p in plan)
    n_d = Counter(len(d) for d in Ed.values())
    meta = json.load(open(C8 / "meta.json")) if (C8 / "meta.json").exists() else {}
    md.append(f"Campaign 8: {C8.relative_to(RC.RUN) if C8.is_relative_to(RC.RUN) else C8} (preset {meta.get('preset')}). "
              f"Planned {len(plan)}; finished without error (last record) per seed: "
              + (", ".join(f"seed {s} {fin.get(s, 0)}/{pl.get(s, 0)}" for s in sorted(pl)) or "none")
              + f"; last record with error: {sum(1 for r in recs8 if r.get('error'))}. Campaign-4 3 mm episodes used: "
              f"{len(ok4)}. **Displaced rollouts used: {len(ok4) + len(ok8)}** ({len(ok8)} from campaign 8). Scenes by "
              f"number of displaced rollouts: " + ", ".join(f"{k}: {v}" for k, v in sorted(n_d.items())) + ". "
              f"Displacement equality with campaign 4 asserted per campaign-8 record (dxdy_equal_c4): {len(ok8)} / {len(ok8)}.\n")
    csvs["D0_status"] = pd.DataFrame([dict(planned=len(plan), c8_used=len(ok8), c4_used=len(ok4),
                                           **{f"scenes_with_{k}": v for k, v in n_d.items()})])


def icc_block(D, g_, t_, A, B):
    return PA.icc_diff(D, g_, t_, A, B)


def section_D1(D, Ed, Es, md, csvs):
    md.append("\n## D1. Within-scene outcome correlation among the rollouts of a displaced scene\n")
    md.append("Pooled pairwise ICC among the displaced rollouts of a scene (campaign 4 seed 0 + campaign 8 seeds 2, 3; "
              "scenes with >= 2), next to the ORIGINAL scene's rollouts on the same seeds and on all exact replicates, "
              "same scenes, same resamples. Reference: original, all 500 scenes (= results/rep A1, asserted).\n")
    allg = np.arange(len(D.inits))
    ref = PA.icc_pairs(D, allg, D.g_task[allg], *SA.within_pairs(D, D.E, allg))
    a1 = pd.read_csv(RC.OUT / "A1_icc.csv")
    a1p = float(a1[a1.task == "pooled"].icc_pair.iloc[0])
    assert abs(ref[0] - a1p) < 1e-9, (ref[0], a1p)
    gis = np.array([D.gix[g] for g in sorted(Ed, key=lambda g: D.gix[g]) if len(Ed[g]) >= 2], int)
    rows, out = [], []
    for lab, m in (SA.groups_rows(D, gis) if len(gis) else []):
        if not m.any():
            continue
        g_, t_ = gis[m], D.g_task[gis[m]]
        Ad, As, Ax = SA.within_pairs(D, Ed, g_), SA.within_pairs(D, Es, g_), SA.within_pairs(D, D.E, g_)
        i_d, i_s, d_s = icc_block(D, g_, t_, Ad, As)
        _, i_x, d_x = icc_block(D, g_, t_, Ad, Ax)
        tk = SA._tk(lab, t_)
        c_s, c_x = cell(d_s, 1, 3, True), cell(d_x, 1, 3, True)
        if not tk:
            c_s[-1] = c_x[-1] = "-"
        rows.append([lab, len(g_), int(Ad[3].sum()), int(Ad[0].sum()), f3(i_d[0]), fmt_ci(i_d[1]), fmt_ci(i_d[2]) if tk else "-",
                     f3(i_s[0]), fmt_ci(i_s[1])] + c_s + [f3(i_x[0]), fmt_ci(i_x[1])] + c_x)
        out.append(dict(scope=lab, scenes=len(g_), displaced_episodes=int(Ad[3].sum()), displaced_pairs=int(Ad[0].sum()),
                        icc_displaced=i_d[0], icc_displaced_init_lo=i_d[1][0], icc_displaced_init_hi=i_d[1][1],
                        icc_displaced_task_lo=i_d[2][0], icc_displaced_task_hi=i_d[2][1],
                        icc_original_same_seeds=i_s[0], icc_original_same_seeds_init_lo=i_s[1][0],
                        icc_original_same_seeds_init_hi=i_s[1][1], **rec_of("diff_displaced_minus_original_same_seeds", d_s),
                        icc_original_exact=i_x[0], icc_original_exact_init_lo=i_x[1][0], icc_original_exact_init_hi=i_x[1][1],
                        **rec_of("diff_displaced_minus_original_exact", d_x)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", "displaced episodes", "displaced pairs", "ICC displaced", "[init]",
                                  "[task]", "ICC original, same seeds", "[init]", "displaced - original same seeds",
                                  "[init]", "[task]", "ICC original, all exact", "[init]", "displaced - original exact",
                                  "[init]", "[task]"])
              if rows else "\nNo displaced scene has >= 2 finished rollouts yet (campaign 8 not started or empty): not computable.\n")
    md.append(f"\nReference: original exact replicates, all 500 scenes: {f3(ref[0])} {fmt_ci(ref[1])} (results/rep A1 "
              f"pooled {a1p:.6f}).\n")
    csvs["D1_within"] = pd.DataFrame(out)


def cross_arrays(D, Ed):
    gis, A = [], defaultdict(list)
    for g in sorted(Ed, key=lambda g: D.gix[g]):
        rd = list(Ed[g].values())
        byo = {x.seed: x for x in D.E[g].values()}
        same = [(r.fail, byo[r.seed].fail) for r in rd if r.seed in byo]
        diff = [(r.fail, x.fail) for r in rd for s, x in byo.items() if s != r.seed]
        yo = [x.fail for x in byo.values()]
        among = list(combinations(yo, 2))
        ydw = [r.fail for r in rd]
        dpairs = list(combinations(ydw, 2))
        if not diff or not among:
            continue
        gis.append(D.gix[g])
        for nm, pa, NK in (("s", same, (len(rd) + len(same), sum(ydw) + sum(b for _, b in same))),
                           ("d", diff, (len(rd) + len(yo), sum(ydw) + sum(yo))),
                           ("a", among, (len(yo), sum(yo))),
                           ("w", dpairs, (len(rd), sum(ydw)))):
            A[nm + "P"].append(len(pa)); A[nm + "YY"].append(sum(a * b for a, b in pa)); A[nm + "Y"].append(sum(a + b for a, b in pa))
            A[nm + "N"].append(NK[0]); A[nm + "K"].append(NK[1])
            A[nm + "dis"].append(np.mean([a != b for a, b in pa]) if pa else np.nan)
        A["nd"].append(len(rd))
    return np.array(gis, int), {k: np.array(v, float) for k, v in A.items()}


def section_D2_D3(D, Ed, Es, md, csvs):
    md.append("\n## D2. Displaced rollout against original rollouts of the same cell\n")
    md.append("Pooled pairwise ICC of pairs (displaced rollout, original rollout): (ii) DIFFERENT noise seed = every "
              "displaced rollout x every original exact replicate with another seed; (i) same noise seed (seeds 0, 2, 3 "
              "where both exist). Task rate over the episodes entering the pairs, per resample. Reference: ICC among the "
              "original exact replicates of the same scenes. Disagreement = share of pairs with different outcomes, "
              "mean over scenes.\n")
    gis, A = cross_arrays(D, Ed)
    rows, drows, out = [], [], []
    for lab, m in (SA.groups_rows(D, gis) if len(gis) else []):
        if not m.any():
            continue
        g_, t_ = gis[m], D.g_task[gis[m]]
        S, Dn, Am = [tuple(A[p + k][m] for k in ("P", "YY", "Y", "N", "K")) for p in ("s", "d", "a")]
        i_d, i_a, d_d = PA.icc_diff(D, g_, t_, Dn, Am)
        has_s = S[0].sum() > 0
        i_s, _, d_s = PA.icc_diff(D, g_, t_, S, Am) if has_s else ((np.nan, (np.nan,) * 2, (np.nan,) * 2),) * 3
        tk = SA._tk(lab, t_)
        cd, cs = cell(d_d, 1, 3, True), cell(d_s, 1, 3, True)
        if not tk:
            cd[-1] = cs[-1] = "-"
        vd, vs, va = wstat(D, g_, A["ddis"][m]), wstat(D, g_, A["sdis"][m]), wstat(D, g_, A["adis"][m])
        dd = wstat(D, g_, A["ddis"][m] - A["adis"][m])
        cdd = cell(dd, signed=True)
        if not tk:
            cdd[-1] = "-"
        rows.append([lab, len(g_), int(Dn[0].sum()), f3(i_d[0]), fmt_ci(i_d[1]), fmt_ci(i_d[2]) if tk else "-",
                     int(S[0].sum()), f3(i_s[0]), fmt_ci(i_s[1]), f3(i_a[0]), fmt_ci(i_a[1])] + cd)
        drows.append([lab, len(g_)] + cell(vd, task=False) + cell(vs, task=False) + cell(va, task=False) + cdd)
        out.append(dict(scope=lab, scenes=len(g_), diff_pairs=int(Dn[0].sum()), same_pairs=int(S[0].sum()),
                        icc_cross_diff_seed=i_d[0], icc_cross_diff_seed_init_lo=i_d[1][0], icc_cross_diff_seed_init_hi=i_d[1][1],
                        icc_cross_diff_seed_task_lo=i_d[2][0], icc_cross_diff_seed_task_hi=i_d[2][1],
                        icc_cross_same_seed=i_s[0], icc_cross_same_seed_init_lo=i_s[1][0], icc_cross_same_seed_init_hi=i_s[1][1],
                        icc_original_among=i_a[0], icc_original_among_init_lo=i_a[1][0], icc_original_among_init_hi=i_a[1][1],
                        **rec_of("icc_diff_seed_minus_among", d_d), **rec_of("disagree_diff_seed", vd),
                        **rec_of("disagree_same_seed", vs), **rec_of("disagree_original_among", va),
                        **rec_of("disagree_diff_seed_minus_among", dd)))
    md.append(RC.fmt_table(rows, ["scope", "scenes", "diff-seed pairs", "ICC (ii) different seed", "[init]", "[task]",
                                  "same-seed pairs", "ICC (i) same seed", "[init]", "ICC among original", "[init]",
                                  "(ii) - among", "[init]", "[task]"]) if rows else "\nNothing computable.\n")
    if drows:
        md.append("\nDisagreement (%):\n\n" + RC.fmt_table(drows, ["scope", "scenes", "displaced vs original, diff. seed %",
                                                                     "[init]", "same seed %", "[init]",
                                                                     "original vs original %", "[init]",
                                                                     "diff. seed - among (points)", "[init]", "[task]"]))
    # reproduction: perturb S3 3 mm pooled cross ICC uses seeds 2-5 only (centring level ep + seeds 2-5)
    s3 = pd.read_csv(RC.RUN / "results/perturb/S3_different_noise.csv")
    s3 = s3[(s3.level == "3000") & (s3.group == "pooled")]
    if len(s3):
        y_of = {D.gix[g]: r.fail for g, d in Ed.items() for r in d.values() if r.campaign == 4}
        AA = PA._S3_scene_arrays(D, sorted(y_of), y_of)
        ic = PA.icc_pairs(D, AA["gi"], AA["t"], AA["Pc"], AA["YYc"], AA["Yc"], AA["N"], AA["K"])
        assert TEST or abs(ic[0] - float(s3.icc_cross.iloc[0])) < 1e-9, (ic[0], float(s3.icc_cross.iloc[0]))
        md.append(f"\nReproduction: the campaign-4 3 mm episodes against seeds 2-5 with the results/perturb S3 definition "
                  f"give {f3(ic[0])} (= results/perturb S3 3 mm pooled ICC cross {float(s3.icc_cross.iloc[0]):.3f}, asserted unless PREP_TEST).\n")
    csvs["D2_cross"] = pd.DataFrame(out)

    # ---------------- D3
    md.append("\n## D3. Latent correlation of the two scene failure probabilities\n")
    md.append("rho = ICC_cross (different seed, D2 (ii)) / sqrt(ICC_within displaced (D1) x ICC_within original); main: "
              "original within = all exact replicates; variant: original on the same seeds as the displaced rollouts. "
              "Scenes with >= 2 displaced rollouts. All three ICCs (own task-rate centring each) are recomputed in every "
              "resample and the ratio is formed per resample; resamples with a non-positive product are excluded from "
              "the interval and counted.\n")
    m2 = A["nd"] >= 2 if len(gis) else np.array([], bool)
    rows3, out3 = [], []
    if len(gis) and m2.any():
        for lab, m in SA.groups_rows(D, gis[m2]):
            if not m.any():
                continue
            g_ = gis[m2][m]
            t_ = D.g_task[g_]
            sel = np.flatnonzero(m2)[m]
            Dn = tuple(A["d" + k][sel] for k in ("P", "YY", "Y", "N", "K"))
            Wd = tuple(A["w" + k][sel] for k in ("P", "YY", "Y", "N", "K"))
            for vname, Eo in (("original all exact", D.E), ("original same seeds", Es)):
                Wo = SA.within_pairs(D, Eo, g_)
                if Wo[0].sum() == 0 or Wd[0].sum() == 0:
                    continue
                c, dd, oo = (PA.icc_pairs(D, g_, t_, *x) for x in (Dn, Wd, Wo))
                pt = c[0] / np.sqrt(dd[0] * oo[0]) if dd[0] * oo[0] > 0 else np.nan
                ci, nbad = {}, {}
                for k in ("init", "task"):
                    w = D.W[k][:, g_]
                    cv, dv, ov = c[3](w), dd[3](w), oo[3](w)
                    prod = dv * ov
                    ok = np.isfinite(prod) & (prod > 0) & np.isfinite(cv)
                    nbad[k] = int((~ok).sum())
                    ci[k] = RC.ci(np.where(ok, cv / np.sqrt(np.where(ok, prod, 1.0)), np.nan))
                tk = SA._tk(lab, t_)
                rows3.append([lab, vname, len(g_), f3(c[0]), f3(dd[0]), f3(oo[0]), f3(pt), fmt_ci(ci["init"]),
                              fmt_ci(ci["task"]) if tk else "-", f"{nbad['init']} / {nbad['task'] if tk else '-'}"])
                out3.append(dict(scope=lab, variant=vname, scenes=len(g_), icc_cross=c[0], icc_within_displaced=dd[0],
                                 icc_within_original=oo[0], rho=pt, rho_init_lo=ci["init"][0], rho_init_hi=ci["init"][1],
                                 rho_task_lo=ci["task"][0], rho_task_hi=ci["task"][1], dropped_init=nbad["init"],
                                 dropped_task=nbad["task"]))
    md.append(RC.fmt_table(rows3, ["scope", "original within", "scenes", "ICC cross (diff. seed)", "ICC within displaced",
                                   "ICC within original", "rho", "[init]", "[task]", "resamples dropped init / task"])
              if rows3 else "\nNot computable yet (needs scenes with >= 2 displaced rollouts, i.e. campaign 8).\n")
    csvs["D3_latent"] = pd.DataFrame(out3)


def section_D4(D, Ed, md, csvs):
    md.append("\n## D4. Replicate reference both ways\n")
    md.append("Same-task AUROC % of an episode scored by the failure fraction of m rollouts of the OTHER scene version "
              "with other noise seeds (exact average over m-subsets, rep_analysis A2; ties 0.5; pair-weighted over "
              "tasks). Only episodes whose pool has >= m members. Within-version rows for reference.\n")
    Eo = {g: D.E[g] for g in Ed}
    pools = [("displaced episodes", Ed, "original exact replicates, other seeds",
              lambda g, r: [x.fail for x in D.E[g].values() if x.seed != r.seed]),
             ("original episodes (exact replicates)", Eo, "displaced rollouts, other seeds",
              lambda g, r: [x.fail for x in Ed[g].values() if x.seed != r.seed]),
             ("original episodes (exact replicates)", Eo, "original exact replicates, other seeds",
              lambda g, r: [x.fail for x in D.E[g].values() if x.seed != r.seed]),
             ("displaced episodes", Ed, "displaced rollouts, other seeds",
              lambda g, r: [x.fail for x in Ed[g].values() if x.seed != r.seed])]
    rows, out = SA.ref_rows(D, pools, ms_all=(1, 2, 4))
    md.append(RC.fmt_table(rows, ["episodes scored", "pool", "m", "episodes", "scenes", "same-task pairs", "AUROC %",
                                  "[init]", "[task]"]) if rows else "\nNothing computable.\n")
    # reproduction of results/perturb S4 (3 mm, m = 1): seed-0 displaced episode scored by seeds 2-5
    s4 = pd.read_csv(RC.RUN / "results/perturb/S4_replicate_reference.csv")
    s4 = s4[(s4.level == "3 mm") & (s4.m == 1)]
    ent = []
    for g, d in Ed.items():
        for r in d.values():
            if r.campaign != 4:
                continue
            rr = [D.by_g[g][s] for s in (2, 3, 4, 5) if s in D.by_g[g]]
            ent.append((D.g_task[D.gix[g]], D.gix[g], r.fail, stats.hypergeom(len(rr), sum(x.fail for x in rr), 1).pmf(np.arange(2))))
    R = RA.ref_auroc(D, ent, 1)
    if len(s4) and not TEST:
        assert abs(R["auc"] - float(s4.auroc.iloc[0])) < 1e-9, (R["auc"], float(s4.auroc.iloc[0]))
    md.append(f"\nReproduction: campaign-4 3 mm episodes scored by m = 1 of the seed 2-5 replicates: {pct(R['auc'])} "
              f"(= results/perturb S4 3 mm m = 1 {100 * float(s4.auroc.iloc[0]):.1f}, asserted).\n")
    csvs["D4_replicate_reference"] = pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    D = RA.Data(args.n_boot)
    Ed, recs8, ok8, ok4 = load_displaced()
    Es = same_seed_sets(D, Ed)
    plan = RC.load_json_lines(C8 / "plan.jsonl") if (C8 / "plan.jsonl").exists() else []
    md = [f"# Campaign 8: replicates of the 3 mm displaced scenes (SmolVLA, LIBERO-10){' -- CODE-PATH TEST' if TEST else ''}\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M:%S')} by scripts/perturb_rep_analysis.py (n_boot {args.n_boot}). "
          + (f"**PARTIAL DATA: {len(ok8)} of {len(plan)} planned campaign-8 episodes used** (plus {len(ok4)} campaign-4 "
             f"3 mm episodes); numbers change as the campaign proceeds.\n" if len(ok8) < len(plan) or not plan
             else f"Complete campaign 8: {len(ok8)} of {len(plan)} episodes used (plus {len(ok4)} campaign-4 3 mm).\n")
          + (f"\nCODE-PATH TEST: PREP_C8={C8}. Not a result.\n" if TEST else "")
          + "\nOriginal side: results/rep (campaigns 1 + 2, complete). No interpretation in this file.\n"]
    csvs = {}
    section_D0(D, Ed, recs8, ok8, ok4, md, csvs)
    section_D1(D, Ed, Es, md, csvs)
    section_D2_D3(D, Ed, Es, md, csvs)
    section_D4(D, Ed, md, csvs)
    files = []
    for k, df in csvs.items():
        p = OUT / f"{k}.csv"
        df.to_csv(p, index=False)
        files.append(str(p.relative_to(RC.RUN)) if p.is_relative_to(RC.RUN) else str(p))
    md.append(f"\nFiles: {', '.join(files)}. Total {time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"wrote {OUT / 'summary.md'} ({len(ok8)} campaign-8 + {len(ok4)} campaign-4 episodes; {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
