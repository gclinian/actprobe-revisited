"""v3 item Y4 (EXPLORATORY phase 3), analysis B, CPU part: Outcome-controlled Visual Swap
(docs/plan/PLAN_1223_V3.md section 6). Reads the inference caches of v3_b_infer.py and the stored phase-1 files;
trains nothing, runs no model. Writes small tables to $COMP_WORK/out/final_1223_v3/B/.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_analyze.py

Outputs: coverage.csv, coverage_excluded.csv, repro.csv, wiring.csv, swap_scores.csv.gz, episode_index.csv,
swap_by_pair.csv, contrasts.csv, by_task.csv, example_scene.csv, checks.md, manifest.json.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, v3, v3_swap as VS  # noqa: E402

STATUS = "exploratory (phase 3, proposed 2026-12-17 after the phase-1 results were seen)"
STATUS_SENS = "exploratory; descriptive sensitivity"
EXPECTED = {13: dict(scenes=106, pairs=816, tasks=9, quads=2508), 25: dict(scenes=73, pairs=510, tasks=9, quads=1412)}
REPRO_TOL, REPRO_SOFT = 1e-6, 1e-4
NEAR0 = 0.03
POLICY = "SmolVLA x LIBERO-10"


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def taipei() -> str:
    return subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                          env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def work() -> Path:
    return Path(os.environ["COMP_WORK"])


def cache() -> Path:
    return work() / "v3" / "B"


def out_dir() -> Path:
    p = work() / "out" / "final_1223_v3" / "B"
    p.mkdir(parents=True, exist_ok=True)
    return p


def swap_dir() -> Path:
    return v3.rq3_root() / "runs" / "main" / "swap"


def official() -> pd.DataFrame:
    o = pd.read_csv(Path(os.environ["COMP_REPO"]) / "complementarity" / "results" / "09_phase2_summary" /
                    "official_table.csv")
    return o.drop_duplicates("id").set_index("id")


# ----------------------------------------------------------------------------------------------------------------
def est_row(e, c, monitor, population, quantity, source, status=STATUS, note=""):
    lo, hi = e.ci("init", 0.95)
    lot, hit = e.ci("task", 0.95) if "task" in e.dist else (np.nan, np.nan)
    ps = e.per_seed if e.per_seed is not None else [np.nan] * 3
    return dict(cutoff=c, monitor=monitor, population=population, quantity=quantity, value=e.point,
                value_pts=100 * e.point, lo95=lo, hi95=hi, lo95_pts=100 * lo, hi95_pts=100 * hi,
                lo95_taskboot=lot, hi95_taskboot=hit,
                seed0=ps[0] if len(ps) > 0 else np.nan, seed1=ps[1] if len(ps) > 1 else np.nan,
                seed2=ps[2] if len(ps) > 2 else np.nan, pairs=e.n_pairs, scenes=e.n_scenes, tasks=e.n_tasks,
                interval="95% percentile, 2,000 shared resamples (scenes within task, seed 20261118)",
                status=status, source=source, note=note)


def custom_row(point, dist, T, c, monitor, population, quantity, source, status=STATUS_SENS, note=""):
    lo, hi = VS.ci95(dist)
    return dict(cutoff=c, monitor=monitor, population=population, quantity=quantity, value=point,
                value_pts=100 * point, lo95=lo, hi95=hi, lo95_pts=100 * lo, hi95_pts=100 * hi,
                lo95_taskboot=np.nan, hi95_taskboot=np.nan, seed0=np.nan, seed1=np.nan, seed2=np.nan,
                pairs=T.n_pairs, scenes=T.n_scenes, tasks=T.n_tasks,
                interval="95% percentile, 2,000 shared resamples (scenes within task, seed 20261118)",
                status=status, source=source, note=note)


def condition_ests(V: dict, T) -> dict:
    """Est of the four conditions and the contrasts (all on the same resamples)."""
    e = {k: v3.estimate(V[k], T) for k in VS.CONDS}
    e["delta_donor_outcome"] = e["matched"] - e["reversed"]
    e["original_minus_matched"] = e["original"] - e["matched"]
    e["original_minus_reversed"] = e["original"] - e["reversed"]
    return e


QUANTS = ("original", "matched", "reversed", "shared", "delta_donor_outcome", "original_minus_matched",
          "original_minus_reversed")


def subset_V(V: dict, m: np.ndarray) -> dict:
    return {k: (v[:, m] if v.ndim == 2 else v[m]) for k, v in V.items()}


# ----------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-hash-vis", action="store_true")
    a = ap.parse_args()
    t_start = time.time()
    started = taipei()
    out = out_dir()
    ep = v3.episodes()
    N = len(ep)
    fail = ep.fail.to_numpy()
    O = official()
    d = RD.load_dataset()
    rows_c, checks, repro, wiring, coverage, excluded = [], {}, [], [], [], []
    by_pair_all, by_task_rows, score_rows_all = [], [], []
    readings = {}
    for c in (13, 25):
        log(f"cutoff {c}")
        pop = VS.population(c)
        T, runs, Bsc = pop["T"], pop["runs"], pop["scenes"]
        chk = checks.setdefault(c, {})
        # ---------------- coverage
        sc = v3.scene_counts(c)
        Tw = v3.pair_table(c).pairing("within")
        wi = pd.DataFrame(dict(g=Tw.gf, task=Tw.task.astype(str))).groupby(["task", "g"]).size().rename("n_wp")
        wi = wi.reset_index()
        for t in sorted(ep.task.unique()):
            sct = sc[sc.task == t]
            bt = Bsc[Bsc.task == t]
            wt = wi[wi.task == t]
            coverage.append(dict(cutoff=c, task=t, scenes_total=len(sct), scenes_within=len(wt),
                                 pairs_within=int(wt.n_wp.sum()), scenes_B=len(bt), pairs_B=int(bt.n_pairs.sum()),
                                 quads_B=int(bt.n_quad.sum()), ordered_receiver_donor_B=int(bt.n_ordered.sum()),
                                 eligible_runs_B=int(bt.n_elig.sum()),
                                 scenes_no_within_pair=int(len(sct) - len(wt)),
                                 status="in B" if len(bt) else "task excluded: no scene with >= 2 eligible failures "
                                 "and >= 2 eligible successes"))
        tot = dict(cutoff=c, task="ALL", scenes_total=len(sc), scenes_within=wi.g.nunique(),
                   pairs_within=Tw.n_pairs, scenes_B=len(Bsc), pairs_B=int(Bsc.n_pairs.sum()),
                   quads_B=int(Bsc.n_quad.sum()), ordered_receiver_donor_B=int(Bsc.n_ordered.sum()),
                   eligible_runs_B=int(Bsc.n_elig.sum()), scenes_no_within_pair=int(len(sc) - wi.g.nunique()),
                   status=f"expected {EXPECTED[c]['scenes']} / {EXPECTED[c]['pairs']} / {EXPECTED[c]['tasks']} "
                   f"tasks / {EXPECTED[c]['quads']}")
        coverage.append(tot)
        chk["coverage"] = dict(scenes=len(Bsc), pairs=int(Bsc.n_pairs.sum()), tasks=int(Bsc.task.nunique()),
                               quads=int(Bsc.n_quad.sum()), expected=EXPECTED[c],
                               ok=(len(Bsc), int(Bsc.n_pairs.sum()), int(Bsc.task.nunique()),
                                   int(Bsc.n_quad.sum())) == tuple(EXPECTED[c].values()))
        bset = set(Bsc.g.tolist())
        e0 = ep.groupby("g").first()
        for g_, n_wp in zip(wi.g, wi.n_wp):
            if g_ in bset:
                continue
            r = sc.set_index("g").loc[g_]
            reason = ("fewer than 2 eligible failures and fewer than 2 eligible successes" if r.n_F < 2 and r.n_S < 2
                      else "fewer than 2 eligible failures" if r.n_F < 2 else "fewer than 2 eligible successes")
            excluded.append(dict(cutoff=c, g=int(g_), task=r.task, init=int(e0.loc[g_, "init"]), fold=int(r.fold),
                                 n_eligible_failures=int(r.n_F), n_eligible_successes=int(r.n_S),
                                 within_pairs_lost=int(n_wp), reason=reason))
        # ---------------- inference caches
        Z = {}
        for g in ("M7", "M6"):
            with np.load(cache() / f"swap_{g}_c{c}.npz", allow_pickle=False) as z:
                Z[g] = {k: z[k] for k in z.files}
        p1 = dict(np.load(cache() / f"p1swap_M7_c{c}.npz", allow_pickle=False))
        # ---------------- 1. reproduction check s(i, i)
        Tb = T
        for g in ("M7", "M6"):
            nat = Z[g]["natural"]
            st = v3.oof(g, c)
            assert np.isfinite(nat).all()
            diff = np.abs(nat - st)
            pv_new, pv_old = v3.pair_values(nat, Tw), v3.pair_values(st, Tw)
            pb_new, pb_old = v3.pair_values(nat, Tb), v3.pair_values(st, Tb)
            au_new, au_old = pv_new.mean(), pv_old.mean()
            per = {f"maxabs_f{f}_s{s}": float(diff[s, ep.fold.to_numpy() == f].max()) for f in range(5)
                   for s in range(3)}
            r = dict(cutoff=c, monitor=g, n_scores=int(nat.size), max_abs_diff=float(diff.max()),
                     mean_abs_diff=float(diff.mean()), n_above_tol=int((diff > REPRO_TOL).sum()),
                     within_pair_values_changed=int((pv_new != pv_old).sum()),
                     within_pair_values_total=int(pv_new.size),
                     B_pair_values_changed=int((pb_new != pb_old).sum()), B_pair_values_total=int(pb_new.size),
                     within_auroc_recomputed=float(au_new), within_auroc_stored=float(au_old),
                     identity_donor_vs_natural_maxabs=float(np.abs(Z[g]["identity"] - nat).max()), **per)
            r["pass"] = ("pass (<= 1e-6)" if r["max_abs_diff"] <= REPRO_TOL else
                         "deviation (< 1e-4, AUROC within 0.001)" if r["max_abs_diff"] < REPRO_SOFT and
                         abs(au_new - au_old) <= 1e-3 else "FAIL")
            repro.append(r)
            chk[f"repro_{g}"] = r
            if r["pass"] == "FAIL":
                raise SystemExit(f"STOP: s(i, i) does not reproduce the stored scores ({g}, c={c}): {r}")
        # ---------------- 2. wiring acceptance: phase-1 random swap re-scored with the phase-1 donors
        nat7 = Z["M7"]["natural"]
        Mo = v3.pair_values(nat7, Tw).mean(0)
        deltas, maxdiff, donor_ok = [], 0.0, True
        for r_ in range(p1["score"].shape[0]):
            with np.load(swap_dir() / f"lstm-M7-c{c}-r{r_:02d}.npz", allow_pickle=False) as z:
                maxdiff = max(maxdiff, float(np.abs(z["score"] - p1["score"][r_]).max()))
                donor_ok &= bool(np.array_equal(z["donor"], p1["donor"][r_]))
            deltas.append(v3.pair_values(p1["score"][r_], Tw).mean(0) - Mo)
        Dsw = np.mean(deltas, axis=0)
        e_sw = v3.estimate(Dsw, Tw)
        oid = f"G-swap-{c}"
        lo, hi = e_sw.ci()
        wr = dict(cutoff=c, id=oid, n_repeats=len(deltas), point=e_sw.point, lo95=lo, hi95=hi,
                  official_point=float(O.loc[oid, "point"]), official_lo95=float(O.loc[oid, "lo95"]),
                  official_hi95=float(O.loc[oid, "hi95"]), swapped_scores_vs_phase1_files_maxabs=maxdiff,
                  donors_identical_to_phase1=donor_ok, pairs=Tw.n_pairs, scenes=Tw.n_scenes, tasks=Tw.n_tasks)
        wr["max_abs_diff_vs_official"] = max(abs(wr["point"] - wr["official_point"]), abs(lo - wr["official_lo95"]),
                                             abs(hi - wr["official_hi95"]))
        wiring.append(wr)
        chk["wiring"] = wr
        # ---------------- 4. scores s(i, j) and matrices
        mats = {}
        for g in ("M7", "M6"):
            df = pd.DataFrame(dict(seed=Z[g]["seed"], receiver=Z[g]["receiver"], donor=Z[g]["donor"],
                                   score=Z[g]["score"]))
            assert len(df) == 3 * (int(Bsc.n_ordered.sum()) + int(Bsc.n_elig.sum())), (g, c, len(df))
            mats[g] = VS.scene_matrices(df, runs, 3)
            # s(i, i) in the matrices = recomputed natural score
            for gg, r in runs.items():
                assert np.array_equal(np.stack([np.diag(mats[g][gg][s]) for s in range(3)]), Z[g]["natural"][:, r])
            df.insert(0, "monitor", g)
            df.insert(0, "cutoff", c)
            score_rows_all.append(df)
        # ---------------- 5. conditions
        V7 = VS.all_conditions(mats["M7"], runs, T, fail)
        V6 = VS.all_conditions(mats["M6"], runs, T, fail)
        E7 = condition_ests(V7, T)
        E6 = condition_ests(V6, T)
        src = "audit/results/final_1223_v3/B/contrasts.csv"
        for q in QUANTS:
            rows_c.append(est_row(E7[q], c, "M7", "B", q, src))
        for q in QUANTS:
            rows_c.append(est_row(E6[q], c, "M6 (wiring control)", "B", q, src))
        nat_v = {g: v3.pair_values(v3.oof(g, c), T) for g in v3.GROUPS}
        En = {g: v3.estimate(nat_v[g], T) for g in v3.GROUPS}
        for g in v3.GROUPS:
            rows_c.append(est_row(En[g], c, g, "B", "natural_within_auroc", src))
        rows_c.append(est_row(En["M7"] - En["M4"], c, "M7 - M4", "B", "natural_within_auroc_diff", src))
        rows_c.append(est_row(En["M7"] - En["M6"], c, "M7 - M6", "B", "natural_within_auroc_diff", src))
        rows_c.append(est_row(En["M6"] - En["M4"], c, "M6 - M4", "B", "natural_within_auroc_diff", src))
        rows_c.append(est_row(E7["original"] - En["M7"], c, "M7", "B", "original_recomputed_minus_stored", src,
                              note="Original from the recomputed s(i, i) minus the natural AUROC of the stored scores"))
        # phase-1 random swap restricted to B (stored phase-1 files; and the re-scored version)
        with np.load(swap_dir() / f"lstm-M7-c{c}-orig.npz", allow_pickle=False) as z:
            p1o = np.asarray(z["score"], float)
        Mo_b = v3.pair_values(p1o, T).mean(0)
        dl = []
        r_ = 0
        while (swap_dir() / f"lstm-M7-c{c}-r{r_:02d}.npz").exists():
            with np.load(swap_dir() / f"lstm-M7-c{c}-r{r_:02d}.npz", allow_pickle=False) as z:
                dl.append(v3.pair_values(np.asarray(z["score"], float), T).mean(0) - Mo_b)
            r_ += 1
        p1_b = np.mean(dl, axis=0)
        rows_c.append(est_row(v3.estimate(p1_b, T), c, "M7", "B", "phase1_random_swap_minus_original", src,
                              note="phase-1 stored swap files (20 repeats), restricted to the B pairs"))
        dl2 = [v3.pair_values(p1["score"][k], T).mean(0) - v3.pair_values(nat7, T).mean(0)
               for k in range(p1["score"].shape[0])]
        rows_c.append(est_row(v3.estimate(np.mean(dl2, axis=0), T), c, "M7", "B",
                              "phase1_random_swap_minus_original_rescored", src,
                              note="same, from this item's re-scoring with the phase-1 donors"))
        # ---------------- 6. sensitivities (descriptive)
        V7m = {k: V7[k].mean(0) for k in VS.CONDS}
        V7m["delta_donor_outcome"] = V7m["matched"] - V7m["reversed"]
        V7m["original_minus_matched"] = V7m["original"] - V7m["matched"]
        V7m["original_minus_reversed"] = V7m["original"] - V7m["reversed"]
        # consistency: boot_weighted with equal weights == comp.pairing route
        pt, dist = VS.boot_weighted(V7m["delta_donor_outcome"], T)
        chk["boot_weighted_equals_estimate"] = float(max(abs(pt - E7["delta_donor_outcome"].point),
                                                          np.abs(dist - E7["delta_donor_outcome"].dist["init"]).max()))
        se = VS.scene_equal_weights(T)
        for q in QUANTS:
            pt, dist = VS.boot_weighted(V7m[q], T, se)
            rows_c.append(custom_row(pt, dist, T, c, "M7", "B scene-equal", q, src))
            pt, dist = VS.boot_weighted(V7m[q], T, None, task_equal=True)
            rows_c.append(custom_row(pt, dist, T, c, "M7", "B task-equal", q, src))
        # descriptive: resamples in which a task has no B scene (the resample matrix draws from all scenes of a task,
        # not only the B scenes); boot_weighted(task_equal=True) skips such a task in that resample
        Wi = v3.boot_weights()["init"]
        gB = T.gf.astype(int)
        zero = np.stack([Wi[:, np.unique(gB[T.task.astype(str) == t])].sum(1) == 0
                         for t in sorted(set(T.task.astype(str)))], axis=1)       # (B, n_tasks)
        chk["task_equal_zero_weight"] = dict(resamples_with_a_skipped_task=int(zero.any(1).sum()),
                                             n_resamples=int(zero.shape[0]),
                                             max_tasks_skipped=int(zero.sum(1).max()),
                                             mean_tasks_skipped=float(zero.sum(1).mean()))
        # descriptive (not pre-specified): sign of the per-pair D (seed mean, and per training seed)
        dpp = V7m["delta_donor_outcome"]
        sg = dict(seed_mean=dict(positive=int((dpp > 0).sum()), zero=int((dpp == 0).sum()),
                                 negative=int((dpp < 0).sum())))
        for s in range(3):
            ds = V7["matched"][s] - V7["reversed"][s]
            sg[f"seed{s}"] = dict(positive=int((ds > 0).sum()), zero=int((ds == 0).sum()), negative=int((ds < 0).sum()))
        chk["D_pair_sign"] = sg
        tasks = sorted(set(T.task.astype(str)))
        for t in tasks:
            m = T.task.astype(str) != t
            Tm = T.subset(m)
            Em = condition_ests(subset_V(V7, m), Tm)
            for q in QUANTS:
                rows_c.append(est_row(Em[q], c, "M7", f"B without {t}", q, src, STATUS_SENS))
        for s in range(3):
            Es = condition_ests({k: V7[k][s:s + 1] for k in VS.CONDS}, T)
            for q in QUANTS:
                rows_c.append(est_row(Es[q], c, "M7", f"B training seed {s}", q, src, STATUS_SENS))
        for t in tasks:
            m = T.task.astype(str) == t
            by_task_rows.append(dict(cutoff=c, task=t, pairs=int(m.sum()), scenes=len(set(T.gf[m].tolist())),
                                     **{q: float(V7m[q][m].mean()) for q in QUANTS},
                                     natural_M4=float(nat_v["M4"][:, m].mean()),
                                     natural_M7=float(nat_v["M7"][:, m].mean()), status=STATUS_SENS))
        # ---------------- 8. mismatch check
        stats = dict(np.load(cache() / f"stats_M7_c{c}.npz", allow_pickle=False))
        stats6 = dict(np.load(cache() / f"stats_M6_c{c}.npz", allow_pickle=False))
        same = all(np.array_equal(stats[f"sd_{sl}_f{f}_s0"], stats[f"sd_{sl}_f{f}_s{s}"]) and
                   np.array_equal(stats[f"sd_{sl}_f{f}_s0"], stats6[f"sd_{sl}_f{f}_s{s}"])
                   for f in range(5) for s in range(3) for sl in ("A", "P"))
        chk["stats_identical_across_seeds_and_M6_M7"] = bool(same)
        V0 = np.load(RD.vis_path("dinov3_vitb16"), mmap_mode="r")
        chk["call0_frame_maxabs_within_B_scenes"] = float(max(
            np.abs(np.asarray(V0[r, 0], np.float32) - np.asarray(V0[r[0], 0], np.float32)[None]).max()
            for r in runs.values()))
        chk["sd_floor_dims"] = {sl: int(sum((stats[f"sd_{sl}_f{f}_s0"] <= 1e-6).sum() for f in range(5)))
                                for sl in ("A", "P")}
        pos = {}
        for gg, r in runs.items():
            for p, i in enumerate(r.tolist()):
                pos[i] = p
        mis = {k: np.full(T.n_pairs, np.nan) for k in ("A_matched", "A_reversed", "P_matched", "P_reversed")}
        per_combo = {}
        dmats = {}
        for gg, r in runs.items():
            f = int(ep.fold.iloc[r[0]])
            sel = np.flatnonzero(T.gf == gg)
            pairs = [(pos[int(x)], pos[int(y)]) for x, y in zip(T.f_idx[sel], T.s_idx[sel])]
            res = {}
            for sl, X in (("A", d.A), ("P", d.P)):
                # the sd is identical over training seeds (checked above); average the distances over seeds anyway
                dm = np.mean([VS.seq_distance(X, stats[f"sd_{sl}_f{f}_s{s}"], r, c) for s in range(3)], axis=0)
                dmats[(gg, sl)] = dm
                res[sl] = VS.pair_mismatch(dm, fail[r], pairs)
                mis[f"{sl}_matched"][sel] = res[sl]["matched"]
                mis[f"{sl}_reversed"][sel] = res[sl]["reversed"]
            per_combo[gg] = {p: (np.abs(res["A"]["per_combo"][p]) + np.abs(res["P"]["per_combo"][p])) / 2.0
                             for p in pairs}
        for sl in ("A", "P"):
            em = v3.estimate(mis[f"{sl}_matched"], T)
            er = v3.estimate(mis[f"{sl}_reversed"], T)
            rows_c.append(est_row(em, c, "-", "B", f"mismatch_{sl}_matched", src))
            rows_c.append(est_row(er, c, "-", "B", f"mismatch_{sl}_reversed", src))
            rows_c.append(est_row(er - em, c, "-", "B", f"mismatch_{sl}_reversed_minus_matched", src))
        allg = np.concatenate([v.ravel() for pc in per_combo.values() for v in pc.values()])
        med = float(np.median(allg))
        chk["low_mismatch_median_g"] = med
        chk["n_combos"] = int(len(allg))
        masks = {gg: {p: v <= med for p, v in pc.items()} for gg, pc in per_combo.items()}
        VL = VS.all_conditions(mats["M7"], runs, T, fail, masks)
        keep = np.isfinite(VL["matched"][0])
        TL = T.subset(keep)
        EL = condition_ests(subset_V(VL, keep), TL)
        att = (f"retained {int(sum(v.sum() for pc in masks.values() for v in pc.values()))} of {len(allg)} four-run "
               f"combinations (g <= median {med:.4g}); pairs {TL.n_pairs} of {T.n_pairs} (lost {T.n_pairs - TL.n_pairs}),"
               f" scenes {TL.n_scenes} of {T.n_scenes} (lost {T.n_scenes - TL.n_scenes}), tasks {TL.n_tasks} of "
               f"{T.n_tasks}")
        chk["low_mismatch_attrition"] = att
        for q in QUANTS:
            rows_c.append(est_row(EL[q], c, "M7", "B low-mismatch half", q, src, STATUS_SENS, note=att))
        for sl in ("A", "P"):
            mm = {k: np.full(T.n_pairs, np.nan) for k in ("m", "r")}
            for gg, r in runs.items():
                sel = np.flatnonzero(T.gf == gg)
                pairs = [(pos[int(x)], pos[int(y)]) for x, y in zip(T.f_idx[sel], T.s_idx[sel])]
                res = VS.pair_mismatch(dmats[(gg, sl)], fail[r], pairs, masks[gg])
                mm["m"][sel], mm["r"][sel] = res["matched"], res["reversed"]
            em = v3.estimate(mm["m"][keep], TL)
            er = v3.estimate(mm["r"][keep], TL)
            rows_c.append(est_row(er - em, c, "-", "B low-mismatch half", f"mismatch_{sl}_reversed_minus_matched", src,
                                  STATUS_SENS, note=att))
        # ---------------- 7. self-checks
        # (2) M6 wiring control
        m6diff = 0.0
        for gg, r in runs.items():
            M = mats["M6"][gg]
            m6diff = max(m6diff, float(np.abs(M - np.stack([np.diag(M[s]) for s in range(3)])[:, :, None]).max()))
        D6 = V6["matched"] - V6["reversed"]
        # descriptive (not pre-specified): share of swapped scores s(i, j), j != i, equal to s(i, i) within 1e-6
        eq, tot = 0, 0
        for gg, M in mats["M7"].items():
            dg = np.stack([np.diag(M[s]) for s in range(3)])[:, :, None]
            off = ~np.eye(M.shape[1], dtype=bool)[None].repeat(3, 0)
            eq += int((np.abs(M - dg) <= v3.TOL)[off].sum())
            tot += int(off.sum())
        chk["share_swapped_equal_natural_M7"] = dict(equal=eq, total=tot, share=eq / tot)
        chk["check2_M6"] = dict(max_abs_s_ij_minus_s_ii=m6diff, max_abs_D_pair=float(np.abs(D6).max()),
                                D=E6["delta_donor_outcome"].point)
        br = dict(np.load(cache() / f"demo_m6broken_c{c}.npz", allow_pickle=False))
        act = br["active"]
        chk["check2_can_fail"] = dict(
            description="M6 with a deliberately wrong wiring (its second image slot fed with the swapped current-image "
                        "sequence, as for M7), round-1 donors",
            max_abs_s_change=float(np.abs(br["score"][:, act] - br["natural"][:, act]).max()),
            n_scores_changed=int((np.abs(br["score"][:, act] - br["natural"][:, act]) > 0).sum()),
            n_scores=int(act.sum() * 3))
        # (3) exchanging F' and S'
        VR = VS.all_conditions(mats["M7"], runs, T, fail, variant="swap_roles")
        DR = VR["matched"] - VR["reversed"]
        D7 = V7["matched"] - V7["reversed"]
        VB = VS.all_conditions(mats["M7"], runs, T, fail, variant="bug_reversed")
        VBR = VS.all_conditions(mats["M7"], runs, T, fail, variant="bug_reversed+swap_roles")
        DB = VB["matched"] - VB["reversed"]
        DBR = VBR["matched"] - VBR["reversed"]
        chk["check3"] = dict(max_abs_D_plus_Dswapped=float(np.abs(D7 + DR).max()), D=float(D7.mean()),
                             D_swapped=float(DR.mean()))
        chk["check3_can_fail"] = dict(description="deliberately wrong Reversed = h(s(F,S'), s(S,S')): D + D_swapped",
                                      max_abs_D_plus_Dswapped=float(np.abs(DB + DBR).max()),
                                      mean_D_plus_Dswapped=float((DB + DBR).mean()))
        # (4) synthetic scorers (no model, no inference; kept apart from the real scores)
        actm = d.A[:, :c].astype(np.float64).mean(axis=(1, 2))
        syn = {}
        for name, fn in (("actions_only_receiver", lambda i, j: actm[i]),
                         ("donor_outcome_label", lambda i, j: float(fail[j])),
                         ("BUG_actions_of_donor", lambda i, j: actm[j]),
                         ("BUG_receiver_outcome_label", lambda i, j: float(fail[i]))):
            sm = {gg: np.array([[[fn(i, j) for j in r] for i in r]]) for gg, r in runs.items()}
            Vs = VS.all_conditions(sm, runs, T, fail)
            Ds = Vs["matched"] - Vs["reversed"]
            syn[name] = dict(D=float(Ds.mean()), D_min_pair=float(Ds.min()), D_max_pair=float(Ds.max()),
                             original=float(Vs["original"].mean()))
        chk["check4_synthetic"] = syn
        # ---------------- per-pair table
        ee = ep.set_index("row")
        bp = pd.DataFrame(dict(cutoff=c, F=T.f_idx, S=T.s_idx, g=T.gf, task=T.task.astype(str), fold=T.fold,
                               init=ee.loc[T.f_idx, "init"].to_numpy()))
        nF = Bsc.set_index("g").n_F
        nS = Bsc.set_index("g").n_S
        bp["n_other_failures"] = nF.loc[T.gf].to_numpy() - 1
        bp["n_other_successes"] = nS.loc[T.gf].to_numpy() - 1
        bp["n_combos"] = V7["n_combo"]
        for k in VS.CONDS:
            bp[k] = V7[k].mean(0)
        bp["delta_donor_outcome"] = bp.matched - bp.reversed
        for k in VS.CONDS:
            bp[f"M6_{k}"] = V6[k].mean(0)
        for g in v3.GROUPS:
            bp[f"natural_{g}"] = nat_v[g].mean(0)
        bp["phase1_swap_delta"] = p1_b
        for k, v in mis.items():
            bp[f"mismatch_{k}"] = v
        bp["n_combos_low_mismatch"] = VL["n_combo"]
        for k in ("matched", "reversed"):
            bp[f"low_mismatch_{k}"] = VL[k].mean(0)
        by_pair_all.append(bp)
        # ---------------- readings (specification section 6 table), applied mechanically
        D = E7["delta_donor_outcome"]
        Dlo, Dhi = D.ci()
        lowlo = EL["delta_donor_outcome"].ci()[0]
        loto = [r_["value"] for r_ in rows_c if r_["cutoff"] == c and r_["population"].startswith("B without")
                and r_["quantity"] == "delta_donor_outcome"]
        seedp = D.per_seed
        m74 = En["M7"] - En["M4"]
        row1 = Dlo > 0 and lowlo > 0 and min(loto) > 0 and min(seedp) > 0
        row2 = (Dlo >= -NEAR0 and Dhi <= NEAR0 and E7["original_minus_matched"].ci()[0] > 0 and
                E7["original_minus_reversed"].ci()[0] > 0)
        row3 = row1 and m74.ci()[0] <= 0
        mis_alt = {sl: next(r_ for r_ in rows_c if r_["cutoff"] == c and r_["population"] == "B" and
                            r_["quantity"] == f"mismatch_{sl}_reversed_minus_matched") for sl in ("A", "P")}
        readings[c] = dict(D=(D.point, Dlo, Dhi), low_mismatch_D_lo=lowlo, loto_min=min(loto), loto_max=max(loto),
                           seeds=seedp, M7mM4_B=(m74.point, *m74.ci()), row1=row1, row2=row2, row3=row3,
                           om_lo=E7["original_minus_matched"].ci()[0], or_lo=E7["original_minus_reversed"].ci()[0],
                           mismatch_alt={sl: (r_["value"], r_["lo95"], r_["hi95"],
                                              not (r_["lo95"] <= 0 <= r_["hi95"])) for sl, r_ in mis_alt.items()},
                           applies=("row 3" if row3 else "row 1" if row1 else "row 2" if row2 else "row 4"))
        # ---------------- worked example (c = 25: one scene with two failures and two successes)
        if c == 25:
            cand = Bsc[(Bsc.n_F == 2) & (Bsc.n_S == 2)].sort_values("g")
            # rule: the lowest scene index among the scenes with exactly two eligible failures and two eligible
            # successes whose seed-mean D is not 0. The condition "seed-mean D != 0" was added AFTER the first
            # candidate (g = 37) had been seen: no swap changed its scores, so it would not illustrate the conditions.
            # This affects only which scene illustrates the method, not any result.
            Dg = pd.Series(V7m["delta_donor_outcome"]).groupby(T.gf).mean()
            cand = cand[cand.g.map(lambda x: abs(Dg.loc[x]) > 0)]
            gx = int(cand.g.iloc[0])
            chk["example_scene"] = dict(g=gx, rule="lowest g with n_F = n_S = 2 at c = 25 and seed-mean D != 0 "
                                                   "(the condition D != 0 was added after the first candidate, "
                                                   "g = 37, had been seen to have no score change under any swap)")
            example(out, gx, runs[gx], mats["M7"][gx], fail, ep, c)
    # ---------------- write
    pd.DataFrame(coverage).to_csv(out / "coverage.csv", index=False)
    pd.DataFrame(excluded).to_csv(out / "coverage_excluded.csv", index=False)
    pd.DataFrame(repro).to_csv(out / "repro.csv", index=False)
    pd.DataFrame(wiring).to_csv(out / "wiring.csv", index=False)
    pd.DataFrame(rows_c).to_csv(out / "contrasts.csv", index=False)
    pd.DataFrame(by_task_rows).to_csv(out / "by_task.csv", index=False)
    pd.concat(by_pair_all).to_csv(out / "swap_by_pair.csv", index=False)
    pd.concat(score_rows_all).to_csv(out / "swap_scores.csv.gz", index=False, compression="gzip")
    ep[["row", "key", "task", "init", "g", "fold", "fail", "n_calls", "in_E"]].to_csv(out / "episode_index.csv",
                                                                                      index=False)
    write_checks(out, checks, readings)
    t_total = time.time() - t_start
    manifest(out, a, started, t_total)
    log(f"analysis {t_total:.1f} s; with input hashing {time.time() - t_start:.1f} s")


def example(out, g, r, M, fail, ep, c):
    rows = []
    lab = {1: "failure", 0: "success"}
    for s in range(3):
        for a, i in enumerate(r):
            for b, j in enumerate(r):
                rows.append(dict(section="score", cutoff=c, scene_g=g, task=ep.task.iloc[i], init=int(ep.init.iloc[i]),
                                 seed=s, receiver=int(i), receiver_label=lab[int(fail[i])], donor=int(j),
                                 donor_label=lab[int(fail[j])], F="", S="", F_prime="", S_prime="",
                                 quantity="s(receiver, donor)" + (" natural" if i == j else ""), value=M[s, a, b],
                                 formula=""))
    F = [k for k in range(len(r)) if fail[r[k]] == 1]
    S = [k for k in range(len(r)) if fail[r[k]] == 0]
    h = lambda x, y: float(v3.h(np.array([x]), np.array([y]))[0])  # noqa: E731
    for s in range(3):
        for f in F:
            for s_ in S:
                fp = [k for k in F if k != f][0]
                sp = [k for k in S if k != s_][0]
                vals = dict(
                    original=(h(M[s, f, f], M[s, s_, s_]), "h(s(F,F), s(S,S))"),
                    matched=(h(M[s, f, fp], M[s, s_, sp]), "h(s(F,F'), s(S,S'))"),
                    reversed=(h(M[s, f, sp], M[s, s_, fp]), "h(s(F,S'), s(S,F'))"),
                    shared=((h(M[s, f, fp], M[s, s_, fp]) + h(M[s, f, sp], M[s, s_, sp])) / 2,
                            "[h(s(F,F'), s(S,F')) + h(s(F,S'), s(S,S'))] / 2"))
                vals["delta_donor_outcome"] = (vals["matched"][0] - vals["reversed"][0], "matched - reversed")
                for q, (v, fm) in vals.items():
                    rows.append(dict(section="condition", cutoff=c, scene_g=g, task=ep.task.iloc[r[0]],
                                     init=int(ep.init.iloc[r[0]]), seed=s, receiver="", receiver_label="", donor="",
                                     donor_label="", F=int(r[f]), S=int(r[s_]), F_prime=int(r[fp]),
                                     S_prime=int(r[sp]), quantity=q, value=v, formula=fm))
    pd.DataFrame(rows).to_csv(out / "example_scene.csv", index=False)


def fmt(x, p=4):
    return f"{x:+.{p}f}" if isinstance(x, float) else str(x)


def write_checks(out, checks, readings):
    L = ["# B self-checks and readings (v3 Y4, exploratory)", "",
         "Generated by complementarity/scripts/v3_b_analyze.py. Status: exploratory (phase 3). Policy " + POLICY +
         "; monitors M7 (A + P + V0 + Vt) and M6 (A + P + V0, Vt slot filled with V0); frozen phase-1 checkpoints "
         "(selected configuration of every test fold and training seed); running max over calls 0..c-1; "
         "tie tolerance 1e-6.", ""]
    for c in (13, 25):
        k = checks[c]
        L += [f"## c = {c}", ""]
        cv = k["coverage"]
        L.append(f"- Coverage: {cv['scenes']} scenes / {cv['pairs']} pairs / {cv['tasks']} tasks / {cv['quads']} "
                 f"four-run combinations; expected {cv['expected']}; match = {cv['ok']}.")
        for g in ("M7", "M6"):
            r = k[f"repro_{g}"]
            L.append(f"- Check 1 ({g}): s(i, i) vs stored 'score' over {r['n_scores']} test scores: max |diff| = "
                     f"{r['max_abs_diff']:.3g}, {r['n_above_tol']} above 1e-6; within-scene pair values changed "
                     f"{r['within_pair_values_changed']} of {r['within_pair_values_total']} (B: "
                     f"{r['B_pair_values_changed']} of {r['B_pair_values_total']}); within-scene AUROC recomputed "
                     f"{r['within_auroc_recomputed']:.6f} vs stored {r['within_auroc_stored']:.6f}; identity donor vs "
                     f"natural max |diff| = {r['identity_donor_vs_natural_maxabs']:.3g}. Result: {r['pass']}.")
        w = k["wiring"]
        L.append(f"- Wiring acceptance ({w['id']}): re-scored {w['point']:+.4f} [{w['lo95']:+.4f}, {w['hi95']:+.4f}] "
                 f"vs official {w['official_point']:+.4f} [{w['official_lo95']:+.4f}, {w['official_hi95']:+.4f}]; "
                 f"max |diff| {w['max_abs_diff_vs_official']:.3g}; swapped scores vs phase-1 files max |diff| "
                 f"{w['swapped_scores_vs_phase1_files_maxabs']:.3g}; donors identical: "
                 f"{w['donors_identical_to_phase1']}.")
        m6 = k["check2_M6"]
        L.append(f"- Check 2 (M6 wiring control): max |s_M6(i, j) - s_M6(i, i)| = {m6['max_abs_s_ij_minus_s_ii']:.3g};"
                 f" max |D| over pairs and seeds = {m6['max_abs_D_pair']:.3g}; D = {m6['D']:.3g}.")
        cf = k["check2_can_fail"]
        L.append(f"  - Can fail: {cf['description']}: {cf['n_scores_changed']} of {cf['n_scores']} scores change, "
                 f"max |change| = {cf['max_abs_s_change']:.3g}.")
        c3 = k["check3"]
        L.append(f"- Check 3 (exchange F' and S'): max |D + D_swapped| over pairs and seeds = "
                 f"{c3['max_abs_D_plus_Dswapped']:.3g} (pair-mean D = {c3['D']:+.4f}, swapped {c3['D_swapped']:+.4f}).")
        c3f = k["check3_can_fail"]
        L.append(f"  - Can fail: {c3f['description']}: max |D + D_swapped| = {c3f['max_abs_D_plus_Dswapped']:.3g}.")
        for name, v in k["check4_synthetic"].items():
            L.append(f"- Check 4 synthetic scorer '{name}': D = {v['D']:+.4f} (pair range {v['D_min_pair']:+.3f} to "
                     f"{v['D_max_pair']:+.3f}), Original = {v['original']:.4f}.")
        L.append("  - Expected: actions_only_receiver D = 0; donor_outcome_label D = 1. The two BUG scorers show that the "
                 "check can fail (a scorer that reads the donor's actions gives D != 0; one that reads the receiver's "
                 "label gives D = 0, not 1).")
        L.append(f"- Normalisation statistics identical over training seeds and between M6 and M7 (same training "
                 f"fold): {k['stats_identical_across_seeds_and_M6_M7']}; dimensions at the sd floor (1e-6), summed "
                 f"over folds: {k['sd_floor_dims']}.")
        L.append(f"- Call-0 image features shared by all eligible runs of a B scene: max |V(i, 0) - V(j, 0)| = "
                 f"{k['call0_frame_maxabs_within_B_scenes']:.3g} (0 = receiver and donor share the call-0 frame).")
        se_ = k["share_swapped_equal_natural_M7"]
        L.append(f"- Descriptive (not pre-specified): M7 swapped scores s(i, j), j != i, equal to s(i, i) within 1e-6: "
                 f"{se_['equal']} of {se_['total']} ({se_['share']:.3f}); for these receiver-donor combinations the "
                 f"swap leaves the score unchanged.")
        if "example_scene" in k:
            L.append(f"- Worked example (example_scene.csv): scene g = {k['example_scene']['g']}; rule: "
                     f"{k['example_scene']['rule']}.")
        sg = k["D_pair_sign"]
        L.append("- Descriptive (not pre-specified): sign of the per-pair D = Matched - Reversed, pairs positive / zero "
                 "/ negative: seed mean " + "{positive} / {zero} / {negative}".format(**sg["seed_mean"]) + "; " +
                 "; ".join(f"training seed {s} " + "{positive} / {zero} / {negative}".format(**sg[f"seed{s}"])
                           for s in range(3)) + ". Only the pooled D is the pre-specified quantity.")
        tz = k["task_equal_zero_weight"]
        L.append(f"- Task-equal sensitivity (descriptive): in {tz['resamples_with_a_skipped_task']} of "
                 f"{tz['n_resamples']} resamples (scheme 'init') at least one task has no B scene and is skipped in "
                 f"that resample (at most {tz['max_tasks_skipped']} tasks, mean {tz['mean_tasks_skipped']:.3f}); the "
                 f"resample matrix draws from all scenes of a task, not only the B scenes.")
        L.append(f"- Low-mismatch split: {k['low_mismatch_attrition']}.")
        L.append(f"- boot_weighted (equal weights) vs comp.pairing estimate: max |diff| = "
                 f"{k['boot_weighted_equals_estimate']:.3g}.")
        L.append("")
    L += ["## Readings (specification section 6 table, thresholds as written; diagnostic focus c = 25)", ""]
    for c in (25, 13):
        r = readings[c]
        L.append(f"- c = {c}: D = {r['D'][0]:+.4f} [{r['D'][1]:+.4f}, {r['D'][2]:+.4f}]; low-mismatch D lower bound "
                 f"{r['low_mismatch_D_lo']:+.4f}; leave-one-task-out D from {r['loto_min']:+.4f} to "
                 f"{r['loto_max']:+.4f}; per training seed {', '.join(f'{x:+.4f}' for x in r['seeds'])}; "
                 f"Original - Matched lower bound {r['om_lo']:+.4f}; Original - Reversed lower bound "
                 f"{r['or_lo']:+.4f}; natural M7 - M4 on B {r['M7mM4_B'][0]:+.4f} [{r['M7mM4_B'][1]:+.4f}, "
                 f"{r['M7mM4_B'][2]:+.4f}]. Row 1: {r['row1']}; row 2: {r['row2']}; row 3: {r['row3']} -> "
                 f"{r['applies']}" + (" (the reading is applied at c = 25; c = 13 shown for completeness)"
                                      if c == 13 else ""))
        for sl, (v, lo, hi, ex) in r["mismatch_alt"].items():
            L.append(f"  - mismatch {sl}: Reversed - Matched = {v:+.4f} [{lo:+.4f}, {hi:+.4f}]; interval excludes 0: "
                     f"{ex}" + (" -> 'different degree of mismatch' is listed as an alternative explanation" if ex
                                else ""))
    (out / "checks.md").write_text("\n".join(L) + "\n")


def manifest(out, a, started, t_total):
    import torch
    repo = Path(os.environ["COMP_REPO"])
    g = lambda *x: subprocess.run(["git", "-C", str(repo), *x], capture_output=True, text=True).stdout.strip()  # noqa
    files = {}
    for name, p in v3.input_files().items():
        files[name] = dict(sha256=sha256(p), bytes=p.stat().st_size)
    vp = RD.vis_path("dinov3_vitb16")
    files["rq3/vis_dinov3_vitb16.npy"] = dict(sha256=None if a.no_hash_vis else sha256(vp), bytes=vp.stat().st_size)
    for c in (13, 25):
        for r in ["orig"] + [f"r{k:02d}" for k in range(20)]:
            p = swap_dir() / f"lstm-M7-c{c}-{r}.npz"
            files[f"rq3/runs/main/swap/{p.name}"] = dict(sha256=sha256(p), bytes=p.stat().st_size)
    meta = json.loads((cache() / "infer_meta.json").read_text())
    ck = {}
    for mid in meta["checkpoints"]:
        p = v3.rq3_root() / "runs" / "main" / "models" / f"{mid}.pt"
        ck[f"rq3/runs/main/models/{mid}.pt"] = sha256(p)
    caches = {f"v3/B/{p.name}": sha256(p) for p in sorted(cache().glob("*.npz"))}
    m = dict(item="Y4 v3_b (analysis B, outcome-controlled visual swap)", status=STATUS,
             spec="docs/plan/PLAN_1223_V3.md section 6", git_head=g("rev-parse", "HEAD"),
             python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, torch=torch.__version__,
             paths_note="names relative to COMP_WORK (rq3/..., v3/...) or to the audit root",
             inputs=files, checkpoints=ck, n_checkpoints=len(ck), caches=caches,
             inference=dict((k, meta[k]) for k in meta if k != "checkpoints"),
             boot_seed=CP.BOOT_SEED, n_boot=CP.N_BOOT, tol=v3.TOL,
             commands=["source <mirror>/complementarity/env.sh",
                       "export CUDA_VISIBLE_DEVICES=<gpu picked by complementarity/tools/gpu_status.sh>",
                       "nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_infer.py",
                       "CUDA_VISIBLE_DEVICES='' nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_analyze.py",
                       "locally: bash complementarity/tools/fetch_v3.sh B"],
             analysis_started_taipei=started, analysis_finished_taipei=taipei(), analysis_seconds=t_total)
    (out / "manifest.json").write_text(json.dumps(m, indent=1))


if __name__ == "__main__":
    main()
