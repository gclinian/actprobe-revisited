"""[exp-V3] C6: divergence of the displaced episode from the delta = 0 episode of the same scene (same noise seed 0).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_diverge.py [--workers 3]

Pairs: for each scene and delta in {0.1, 1, 3, 10 mm}: campaign-4 episode at delta vs the campaign-4 delta = 0 episode;
and the campaign-4 delta = 0 re-run vs the campaign-1 seed-0 recording (only the 23 pairs whose executed actions are
not bit-identical, results/perturb S1; the 477 identical pairs never diverge).
Definitions (both episodes re-plan every 10 env steps, call c executes env steps 10c .. 10c+9 after the first
observation; `call_t` asserted equal on the common calls):
  executed-action difference of call c = max over the executed steps of the call (common length) and the 7 action
    dimensions of |a1 - a2|, in ENV ACTION UNITS (`action`, float32: the LIBERO controller input, normalised to about
    [-1, 1] per dimension, gripper +-1). Divergence call (thr) = first call with difference > thr, thr = 0.05 and 0.2;
    'never' if no call of the common length exceeds thr. Secondary: the same in the POLICY's normalised units (row 0 =
    executed sample of the stored chunk `chunks`, float16, steps 0..9 of each call).
  EEF divergence step = first step index t (env step t+1 after the first observation) with |eef1 - eef2| > 1 cm
    (Euclidean, `eef`), 'never' if none on the common length.
  first-chunk difference = (a) max |a1 - a2| over the 10 executed actions of call 0 (env units, float32; primary);
    (b) max over the whole 50-step predicted chunk of call 0 (`chunks_env` row 0, float16; secondary).
  outcome flip = outcome of the delta episode != outcome of the delta = 0 episode.
  flip rate vs first-chunk difference: tertiles of (a) within each delta and pooled over delta > 0 (pooled cut points);
  vs divergence call (thr 0.05): call 0 / calls 1-9 / calls >= 10 / never (fixed split, chosen before looking at
  outcomes: call 0 = the first chunk already differs by more than thr).
  scene type = k4 = failures among the four other-noise exact replicates (seeds 2-5) of the original scene: 0 =
  never-fail, 1 / 2 / 3 = mixed, 4 = always-fail. Fresh-noise flip rate of a scene = mean over seeds 2-5 of [delta = 0
  re-run outcome != replicate outcome] (= results/perturb S2 'fresh noise'); note that the same four replicates define
  the type, so within a type this reference is determined by the type and the delta = 0 outcome.
Intervals: rep_analysis bootstrap over scenes within task (2,000) [init], ratios of sums over the scenes in the cell.
"""
from __future__ import annotations

import argparse
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402

THR = [0.05, 0.2]
EEF_TOL = 0.01
POS_LEVELS = [100, 1000, 3000, 10000]


def load(path):
    with np.load(path, allow_pickle=False) as z:
        return dict(action=np.asarray(z["action"], np.float32), eef=np.asarray(z["eef"], np.float64),
                    call_t=np.asarray(z["call_t"]), chunk_env0=np.asarray(z["chunks_env"][0, 0], np.float32),
                    chunks_raw=np.asarray(z["chunks"][:, 0, :10], np.float32))


def compare(A, B):
    n = min(len(A["action"]), len(B["action"]))
    nc = min(len(A["call_t"]), len(B["call_t"]))
    assert np.array_equal(A["call_t"][:nc], B["call_t"][:nc])
    d = np.abs(A["action"][:n] - B["action"][:n]).max(1)
    calls = n // 10 + (1 if n % 10 else 0)
    dc = np.array([d[10 * c:10 * c + 10].max() for c in range(calls)])
    out = {}
    for thr in THR:
        w = np.flatnonzero(dc > thr)
        out[f"div_call_{thr}"] = int(w[0]) if len(w) else -1
        dr = np.abs(A["chunks_raw"][:nc] - B["chunks_raw"][:nc]).max((1, 2))
        w = np.flatnonzero(dr > thr)
        out[f"div_call_raw_{thr}"] = int(w[0]) if len(w) else -1
    de = np.linalg.norm(A["eef"][:n] - B["eef"][:n], axis=1)
    w = np.flatnonzero(de > EEF_TOL)
    out["eef_step"] = int(w[0]) if len(w) else -1
    out["first_exec_diff"] = float(dc[0])
    out["first_chunk_diff"] = float(np.abs(A["chunk_env0"] - B["chunk_env0"]).max())
    out["common_calls"] = int(calls)
    out["identical"] = bool(len(A["action"]) == len(B["action"]) and np.array_equal(A["action"], B["action"]))
    return out


def job(args):
    gi, files, c1file = args
    E = {um: load(CC.C4 / f) for um, f in files.items()}
    res = []
    for um in POS_LEVELS:
        res.append(dict(gi=gi, pair=f"{um}", **compare(E[um], E[0])))
    res.append(dict(gi=gi, pair="rerun_vs_c1", **compare(E[0], load(CC.C1 / c1file))))
    return res


def rate(D, gi_list, num, mask):
    """ratio of sums over scenes in mask (one entry per scene), point + [init] CI."""
    G = len(D.inits)
    n = np.zeros(G)
    d = np.zeros(G)
    np.add.at(n, gi_list[mask], num[mask])
    np.add.at(d, gi_list[mask], 1.0)
    if d.sum() == 0:
        return np.nan, (np.nan, np.nan), (np.nan, np.nan), 0
    pt, ci_i, ci_t = CC.boot_ratio(D, n, d)
    return pt, ci_i, ci_t, int(d.sum())


def q(v):
    v = np.asarray(v, float)
    return f"{np.median(v):.0f} [{np.percentile(v, 25):.0f}, {np.percentile(v, 75):.0f}]" if len(v) else "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    D = RA.Data(RC.N_BOOT)
    c4 = CC.load_c4(D)
    c1 = CC.c1_seed0(D)
    files = {}
    for r in c4.itertuples():
        files.setdefault(int(r.gi), {})[int(r.um)] = r.file
    jobs = [(gi, files[gi], c1[gi]["file"]) for gi in sorted(files)]
    rows = []
    with Pool(a.workers) as p:
        for res in p.imap_unordered(job, jobs, chunksize=4):
            rows += res
    R = pd.DataFrame(rows)
    print(f"compared {len(R)} pairs ({time.time() - t0:.0f} s)", flush=True)
    y = {(int(r.gi), int(r.um)): int(r.fail) for r in c4.itertuples()}
    yc1 = {gi: int(not r["success"]) for gi, r in c1.items()}
    R["y_a"] = [y[(g, int(p))] if p != "rerun_vs_c1" else y[(g, 0)] for g, p in zip(R.gi, R.pair)]
    R["y_b"] = [y[(g, 0)] if p != "rerun_vs_c1" else yc1[g] for g, p in zip(R.gi, R.pair)]
    R["flip"] = (R.y_a != R.y_b).astype(int)
    k4 = np.array([sum(int(D.by_g[g][s].fail) for s in CC.REP_SEEDS) for g in D.inits])
    R["k4"] = k4[R.gi.to_numpy()]
    fresh = np.array([np.mean([int(D.by_g[g][s].fail) != y[(gi, 0)] for s in CC.REP_SEEDS]) for gi, g in enumerate(D.inits)])
    R["fresh"] = fresh[R.gi.to_numpy()]
    CC.write_csv(R, "C6_pairs")
    md = ["## C6. Divergence under displacement\n",
          "Each campaign-4 episode at delta > 0 against the delta = 0 episode of the same scene (same noise seed 0), "
          "500 scenes per delta; and the delta = 0 re-run against the campaign-1 recording. Divergence call = first "
          "policy call (0-based; call c executes env steps 10c..10c+9 after the first observation) whose executed "
          "actions differ by more than thr in env action units (LIBERO controller input, about [-1, 1] per dimension; "
          "max over steps of the call and the 7 dimensions); EEF step = first step after the first observation with "
          "end-effector positions more than 1 cm apart (index t = env step t+1 after the first observation). 'never' = "
          "no exceedance on the common length (counted, not in the quantiles). First-chunk difference (a) = max |Δ| of "
          "the 10 executed actions of call 0 (env units, float32); (b) = max |Δ| over the whole 50-step predicted chunk "
          "of call 0 (float16 storage). Script scripts/review_controls_diverge.py.\n"]
    # reproduction: S1 numbers for the re-run vs c1
    rc = R[R.pair == "rerun_vs_c1"]
    nid = rc[~rc.identical]
    md.append(f"**Reproduction (results/perturb S1).** Bit-identical executed actions, re-run vs campaign-1 recording: "
              f"{int(rc.identical.sum())} of {len(rc)} (S1: 477 of 500); outcome flips {int(rc.flip.sum())} (S1: 1).\n")
    # distribution table
    trows, tcsv = [], []
    for p in [str(u) for u in POS_LEVELS] + ["rerun_vs_c1 (23 non-identical)"]:
        sub = nid if p.startswith("rerun") else R[R.pair == p]
        lab = CC.lname(int(p)) if p[0].isdigit() else "0 re-run vs c1 (23 non-identical)"
        r = [lab, len(sub)]
        rec = dict(pair=lab, n=len(sub))
        for thr in THR:
            v = sub[f"div_call_{thr}"]
            r += [q(v[v >= 0]), int((v < 0).sum()), int((v == 0).sum())]
            rec.update({f"div_call_{thr}_median": float(np.median(v[v >= 0])) if (v >= 0).any() else np.nan,
                        f"div_call_{thr}_q25": float(np.percentile(v[v >= 0], 25)) if (v >= 0).any() else np.nan,
                        f"div_call_{thr}_q75": float(np.percentile(v[v >= 0], 75)) if (v >= 0).any() else np.nan,
                        f"div_call_{thr}_never": int((v < 0).sum()), f"div_call_{thr}_at_call0": int((v == 0).sum())})
        v = sub["div_call_raw_0.05"]
        r += [q(v[v >= 0]), int((v < 0).sum())]
        v = sub.eef_step
        r += [q(v[v >= 0]), int((v < 0).sum())]
        fe, fc = sub.first_exec_diff, sub.first_chunk_diff
        r += [f"{np.median(fe):.4f} [{np.percentile(fe, 25):.4f}, {np.percentile(fe, 75):.4f}]",
              f"{np.median(fc):.4f} [{np.percentile(fc, 25):.4f}, {np.percentile(fc, 75):.4f}]",
              f"{100 * sub.flip.mean():.1f} ({int(sub.flip.sum())})"]
        rec.update(eef_step_median=float(np.median(v[v >= 0])) if (v >= 0).any() else np.nan, eef_never=int((v < 0).sum()),
                   first_exec_diff_median=float(np.median(fe)), first_exec_diff_q25=float(np.percentile(fe, 25)),
                   first_exec_diff_q75=float(np.percentile(fe, 75)), first_chunk_diff_median=float(np.median(fc)),
                   flips=int(sub.flip.sum()), flip_rate=float(sub.flip.mean()))
        trows.append(r)
        tcsv.append(rec)
    CC.write_csv(pd.DataFrame(tcsv), "C6_divergence_summary")
    md.append("\n**Divergence per delta** (median [q25, q75] over pairs that diverge; never = count; at call 0 = "
              "count already diverged in the first call).\n")
    md.append(CC.table(trows, ["pair", "pairs", "div. call thr 0.05", "never", "at call 0", "div. call thr 0.2", "never",
                               "at call 0", "div. call 0.05, policy-normalised units", "never", "EEF > 1 cm: step",
                               "never", "first-chunk Δ (a) executed", "first-chunk Δ (b) 50-step chunk",
                               "outcome flips % (n)"]))
    # flip rate vs first-chunk tertiles
    G = len(D.inits)
    frows, fcsv = [], []
    pos = R[R.pair.isin([str(u) for u in POS_LEVELS])].copy()
    cuts_pooled = np.percentile(pos.first_exec_diff, [100 / 3, 200 / 3])
    for p in [str(u) for u in POS_LEVELS] + ["pooled"]:
        sub = pos if p == "pooled" else pos[pos.pair == p]
        cuts = cuts_pooled if p == "pooled" else np.percentile(sub.first_exec_diff, [100 / 3, 200 / 3])
        tert = np.digitize(sub.first_exec_diff, cuts, right=True)
        for tt in range(3):
            m = tert == tt
            pt, ci, cit, n = rate_pairs(D, sub.gi.to_numpy(), sub.flip.to_numpy(float), m)
            lo = sub.first_exec_diff[m].min()
            hi = sub.first_exec_diff[m].max()
            frows.append([CC.lname(int(p)) if p != "pooled" else "pooled delta > 0", f"T{tt + 1} ({lo:.4f}-{hi:.4f})", n,
                          f"{CC.f1(pt)} {CC.fci(ci)}"])
            fcsv.append(dict(level=p, split="first_exec_diff_tertile", group=f"T{tt + 1}", lo=lo, hi=hi, n=n, flip=pt,
                             init_lo=ci[0], init_hi=ci[1], task_lo=cit[0], task_hi=cit[1]))
    md.append("\n**Outcome-flip rate by tertile of the first-chunk difference (a)** (tertiles within each delta; pooled = "
              "cut points over all delta > 0 pairs), % [init]:\n")
    md.append(CC.table(frows, ["delta", "tertile (range of Δ)", "pairs", "flip rate %"]))
    tp = np.digitize(pos.first_exec_diff, cuts_pooled, right=True)
    comp = pd.crosstab(tp, pos.pair)
    md.append("\nComposition of the pooled tertiles by delta (pairs): " + "; ".join(
        f"T{int(t) + 1}: " + ", ".join(f"{CC.lname(int(u))} {int(comp.loc[t, str(u)]) if str(u) in comp.columns else 0}"
                                      for u in POS_LEVELS) for t in comp.index) + ".\n")
    # flip vs divergence call
    drows = []
    for p in [str(u) for u in POS_LEVELS] + ["pooled"]:
        sub = pos if p == "pooled" else pos[pos.pair == p]
        v = sub["div_call_0.05"].to_numpy()
        grp = np.where(v < 0, 3, np.where(v == 0, 0, np.where(v < 10, 1, 2)))
        r = [CC.lname(int(p)) if p != "pooled" else "pooled delta > 0"]
        for gg, nm in enumerate(["call 0", "calls 1-9", "calls >= 10", "never"]):
            m = grp == gg
            pt, ci, cit, n = rate_pairs(D, sub.gi.to_numpy(), sub.flip.to_numpy(float), m)
            r.append(f"{CC.f1(pt)} {CC.fci(ci)} (n={n})")
            fcsv.append(dict(level=p, split="div_call_0.05", group=nm, n=n, flip=pt, init_lo=ci[0], init_hi=ci[1],
                             task_lo=cit[0], task_hi=cit[1]))
        drows.append(r)
    md.append("\n**Outcome-flip rate by divergence call (thr 0.05)**, % [init] (n pairs):\n")
    md.append(CC.table(drows, ["delta", "call 0", "calls 1-9", "calls >= 10", "never"]))
    v = pos["div_call_0.05"].to_numpy()
    grp = np.where(v < 0, 3, np.where(v == 0, 0, np.where(v < 10, 1, 2)))
    comp = pd.crosstab(grp, pos.pair)
    md.append("\nComposition of the pooled divergence-call groups by delta (pairs): " + "; ".join(
        f"{['call 0', 'calls 1-9', 'calls >= 10', 'never'][int(g)]}: " + ", ".join(
            f"{CC.lname(int(u))} {int(comp.loc[g, str(u)]) if str(u) in comp.columns else 0}" for u in POS_LEVELS)
        for g in comp.index) + ".\n")
    # re-run vs c1
    md.append("\nRe-run vs campaign-1 recording, the 23 non-identical pairs: divergence call (thr 0.05) values " +
              ", ".join(str(int(x)) for x in sorted(nid["div_call_0.05"])) + f"; outcome flips {int(nid.flip.sum())}.\n")
    # by scene type
    srows = []
    types = [("never-fail (k4 = 0)", [0]), ("mixed k4 = 1", [1]), ("mixed k4 = 2", [2]), ("mixed k4 = 3", [3]),
             ("always-fail (k4 = 4)", [4])]
    for nm, ks in types:
        r = [nm]
        sub0 = R[(R.pair == "100") & R.k4.isin(ks)]
        r.append(len(sub0))
        pt, ci, cit, n = rate_pairs(D, sub0.gi.to_numpy(), sub0.fresh.to_numpy(float), np.ones(len(sub0), bool))
        r.append(f"{CC.f1(pt)} {CC.fci(ci)}")
        fcsv.append(dict(level="fresh noise (delta 0 vs seeds 2-5)", split="scene_type", group=nm, n=n, flip=pt,
                         init_lo=ci[0], init_hi=ci[1], task_lo=cit[0], task_hi=cit[1]))
        for p in [str(u) for u in POS_LEVELS]:
            sub = R[(R.pair == p) & R.k4.isin(ks)]
            pt, ci, cit, n = rate_pairs(D, sub.gi.to_numpy(), sub.flip.to_numpy(float), np.ones(len(sub), bool))
            r.append(f"{CC.f1(pt)} {CC.fci(ci)}")
            fcsv.append(dict(level=p, split="scene_type", group=nm, n=n, flip=pt, init_lo=ci[0], init_hi=ci[1],
                             task_lo=cit[0], task_hi=cit[1]))
        srows.append(r)
    CC.write_csv(pd.DataFrame(fcsv), "C6_flip_rates")
    md.append("\n**Outcome-flip rate by scene type** (k4 = failures among the seeds 2-5 replicates of the original "
              "scene), % [init]; fresh noise = mean over seeds 2-5 of [delta = 0 outcome != replicate outcome] "
              "(the same four replicates define the type).\n")
    md.append(CC.table(srows, ["scene type", "scenes", "fresh noise"] + [CC.lname(u) for u in POS_LEVELS]))
    CC.write_fragment("C6", "\n".join(md))
    print(f"C6 done in {time.time() - t0:.0f} s")


def rate_pairs(D, gi, val, mask):
    G = len(D.inits)
    n = np.zeros(G)
    d = np.zeros(G)
    np.add.at(n, gi[mask], val[mask])
    np.add.at(d, gi[mask], 1.0)
    if d.sum() == 0:
        return np.nan, (np.nan, np.nan), (np.nan, np.nan), 0
    pt, ci_i, ci_t = CC.boot_ratio(D, n, d)
    return pt, ci_i, ci_t, int(d.sum())


if __name__ == "__main__":
    main()
