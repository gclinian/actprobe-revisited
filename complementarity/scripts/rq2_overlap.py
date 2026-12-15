"""RQ2 part A (error overlap, pre-registration 4.2) and part B (oracle and permutation reference, 4.3).

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES= nice -n 10 $COMP_PY -B complementarity/scripts/rq2_overlap.py      # ~1 min, CPU only

Writes to $COMP_WORK/out/02_rq2/ (fetch with tools/fetch_results.sh 02_rq2):
  overlap_cells.csv        A1: four cells (counts over pairs without ties, ties listed separately) and tie-split
                           shares, accuracies, disagreement, |a-b| bound, independence value, phi; per seed combination,
                           the seed mean (kind = seed_mean) and, for learned x learned, all 9 combinations (kind = cross9)
  disagreement.csv         A2: cross-detector disagreement, same-architecture cross-seed floor, their difference with
                           bootstrap intervals (init 95 / 97.5 %, task 95 %), the 4.2 verdict; phi with intervals
  noise_floor.csv          A2: disagreement and phi between two training seeds of one architecture, per seed pair
  overlap_per_task.csv     A3: per task
  overlap_by_type.csv      A3: by failure type of the failing rollout (labels of part 2)
  type_coverage.json       A3: how many failing episodes of the pairs carry a label, type counts
  oracle.csv               B1/B2/B3: oracle and both-wrong share, accuracies, independence expectations, permutation
                           references within task (B2, descriptive) and within scene (B3, exploratory)
  pair_judgements_c{13,25}.csv  per-pair values of every detector / seed (input of rq2_cases.py and the audit)
  overlap_meta.json        tie rules, seeds, checks

Definitions. "Right" on a pair = the failing rollout scores higher (pair value 1); value 0.5 = tie (STAC-Single:
exact equality; learned: |diff| <= 1e-6). Counts of the four cells use pairs where neither detector ties; tied pairs
are counted separately. Shares, disagreement, oracle and phi split a tie as a fair coin (value 0.5 = right with
probability 1/2), so accuracy = same-scene AUROC and every share is a pair-weighted mean that comp.pairs.bootstrap
can resample. Learned x deterministic: one row per training seed; learned x learned: same seed index (3 rows) for
the main numbers, the 9 combinations as a sensitivity row. Noise floor: disagreement between two seeds of the same
architecture, mean over the seed pairs (0,1), (0,2), (1,2).
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from comp import data as CD
from comp import fusion as FU
from comp import pairs as CP

PAIRS = [("stac_single", "safe_lstm"), ("actprobe_full", "safe_lstm"), ("stac_single", "actprobe_full")]
FLOORS = {"safe_lstm": [(0, 1), (0, 2), (1, 2)], "actprobe_full": [(0, 1), (0, 2), (1, 2)]}
CUTS = (13, 25)
PERM_SEED = 20261215
N_PERM = 2000
TYPES_SHOWN = {"grasp_fail": "missed grasp", "lost_object": "dropped object", "stall": "stalled motion"}


def out_dir() -> Path:
    d = Path(os.environ["COMP_WORK"]) / "out" / "02_rq2"
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_types() -> dict:
    """{episode key: failure type} (labels of part 2, comp.fusion.failure_labels)."""
    return {k: v["type"] for k, v in FU.failure_labels().items()}


def combos(a: str, b: str, all9: bool = False) -> list:
    sa = [0] if a == "stac_single" else list(FU.SEEDS)
    sb = [0] if b == "stac_single" else list(FU.SEEDS)
    if a in FU.LEARNED and b in FU.LEARNED and not all9:
        return [(s, s) for s in FU.SEEDS]
    return list(itertools.product(sa, sb))


def ci_cols(st: CP.Stat, prefix: str = "") -> dict:
    out = {f"{prefix}point": st.point}
    for (sc, lv), (lo, hi) in st.ci.items():
        suf = "" if lv == 0.95 else "_975"
        out[f"{prefix}{sc}_lo{suf}"] = lo
        out[f"{prefix}{sc}_hi{suf}"] = hi
    return out


def summary_row(va: np.ndarray, vb: np.ndarray) -> dict:
    """Point quantities of one (a, b) combination on a set of pairs."""
    p = FU.overlap_parts(va, vb)
    a, b = float(np.mean(va)), float(np.mean(vb))
    ab = float(np.mean(va * vb))
    d = float(np.mean(FU.disagreement(va, vb)))
    return dict(**FU.overlap_counts(va, vb),
                **{f"share_{k}": float(v.mean()) for k, v in p.items()},
                acc_a=a, acc_b=b, disagreement=d, bound_abs_diff=abs(a - b), indep_disagreement=a * (1 - b) + b * (1 - a),
                oracle=1 - float(p["both_wrong"].mean()), indep_oracle=1 - (1 - a) * (1 - b),
                indep_both_wrong=(1 - a) * (1 - b), phi=float(FU.phi_from_moments(a, b, ab)))


def phi_stat(pairs_list: list, P: CP.PairSet, schemes=CP.SCHEMES) -> dict:
    """Seed-mean phi over the (va, vb) combinations with bootstrap intervals (same resamples as comp.pairs)."""
    out = {}
    pts = [float(FU.phi_from_moments(va.mean(), vb.mean(), (va * vb).mean())) for va, vb in pairs_list]
    out["phi_point"] = float(np.mean(pts))
    for sc in schemes:
        bts = []
        for va, vb in pairs_list:
            M = CP.bootstrap_distribution(np.stack([va, vb, va * vb]), P, sc)
            bts.append(FU.phi_from_moments(M[0], M[1], M[2]))
        bt = np.mean(bts, axis=0)
        for lv in CP.LEVELS:
            lo, hi = CP.percentile_ci(bt, lv)
            suf = "" if lv == 0.95 else "_975"
            out[f"phi_{sc}_lo{suf}"], out[f"phi_{sc}_hi{suf}"] = lo, hi
    return out


def floor_values(V: dict, det: str) -> np.ndarray:
    return np.mean([FU.disagreement(V[det][s], V[det][t]) for s, t in FLOORS[det]], axis=0)


def cross_values(V: dict, a: str, b: str, all9: bool = False) -> np.ndarray:
    return np.mean([FU.disagreement(V[a][sa], V[b][sb]) for sa, sb in combos(a, b, all9)], axis=0)


def mean_parts(V, a, b, cmb):
    """Seed-mean per-pair both-wrong and oracle arrays over combinations."""
    bw = np.mean([FU.overlap_parts(V[a][sa], V[b][sb])["both_wrong"] for sa, sb in cmb], axis=0)
    return bw, 1 - bw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n-perm", type=int, default=N_PERM)
    args = ap.parse_args()
    t0 = time.time()
    od = out_dir()
    types = load_types()
    meta = dict(tie_rules={"stac_single": "exact (tol 0)", "safe_lstm": "|diff| <= 1e-6", "actprobe_full": "|diff| <= 1e-6"},
                tie_split="value 0.5 counted as right with probability 1/2 in shares, disagreement, oracle, phi",
                perm_seed=PERM_SEED, n_perm=args.n_perm, boot_seed=CP.BOOT_SEED, n_boot=CP.N_BOOT,
                score_source={"stac_single": "results/rep/calls.npz via comp.data (cumsum tce)",
                              "learned": "$COMP_WORK/calib/scores_<det>_allfolds.npz, model of the test fold"},
                checks={})
    rows_cells, rows_dis, rows_floor, rows_task, rows_type, rows_or = [], [], [], [], [], []
    coverage = {}
    for c in CUTS:
        P = CP.build_pairs(c)
        V = {d: CP.pair_value_matrix(FU.as_dicts(FU.test_scores(d, c)), P, FU.TOL_RAW[d]) for d in FU.DETS}
        # check: the npz test scores give the same pair judgements as the cache of parts 1-3 (comp.data)
        for d in FU.LEARNED:
            Vc = CP.pair_value_matrix(CD.scores_at(d, c), P, FU.TOL_RAW[d])
            meta["checks"][f"c{c}_{d}_pair_values_npz_vs_cache_changed"] = int((Vc != V[d]).sum())
        Vs = CP.pair_value_matrix(CD.score_at("stac_single", c), P, 0.0)
        meta["checks"][f"c{c}_stac_pair_values_vs_comp_data_changed"] = int((Vs != V["stac_single"]).sum())
        # where do the ties come from? (both episodes' score at c equal to their first-call score, i.e. the running
        # max never rose after call 0, and the first calls of exact replicates see the same observation)
        pos = {k: i for i, k in enumerate(FU.meta()["keys"])}
        fi = np.array([pos[k] for k in P.f_key])
        si = np.array([pos[k] for k in P.s_key])
        for d in FU.DETS:
            T, T0 = FU.test_scores(d, c), FU.test_scores(d, 1)
            tol = FU.TOL_RAW[d]
            for s in range(T.shape[0]):
                tie = V[d][s] == 0.5
                at0 = (np.abs(T[s, fi] - T0[s, fi]) <= tol) & (np.abs(T[s, si] - T0[s, si]) <= tol)
                meta["checks"][f"c{c}_{d}_seed{s}_ties"] = dict(
                    n_ties=int(tie.sum()), n_ties_both_scores_equal_first_call=int((tie & at0).sum()),
                    n_pairs_first_call_scores_equal=int((np.abs(T0[s, fi] - T0[s, si]) <= tol).sum()))
        # per-pair table
        tab = P.table()
        tab["fail_type"] = [types.get(k, "") for k in P.f_key]
        for d in FU.DETS:
            for s in range(V[d].shape[0]):
                tab[d if d == "stac_single" else f"{d}__seed{s}"] = V[d][s]
        tab.to_csv(od / f"pair_judgements_c{c}.csv", index=False)

        # failure-type coverage
        fkeys = sorted(set(P.f_key))
        cov = dict(n_failing_episodes_in_pairs=len(fkeys), n_with_label=sum(k in types for k in fkeys),
                   n_pairs=P.n_pairs, n_pairs_with_label=int(sum(k in types for k in P.f_key)),
                   type_counts_failing_episodes=pd.Series([types[k] for k in fkeys if k in types]).value_counts().to_dict(),
                   type_counts_pairs=pd.Series([types[k] for k in P.f_key if k in types]).value_counts().to_dict())
        coverage[f"c{c}"] = cov
        ftype = np.array([types.get(k, "unlabelled") for k in P.f_key], dtype=object)

        # A2 noise floors (per seed pair)
        for det in FU.LEARNED:
            for s, t in FLOORS[det]:
                st = CP.bootstrap(FU.disagreement(V[det][s], V[det][t]), P)
                r = summary_row(V[det][s], V[det][t])
                rows_floor.append(dict(c=c, detector=FU.LABEL[det], seed_a=s, seed_b=t, **r,
                                       **ci_cols(st, "dis_"), **phi_stat([(V[det][s], V[det][t])], P)))
            st = CP.bootstrap(floor_values(V, det), P)
            rows_floor.append(dict(c=c, detector=FU.LABEL[det], seed_a="mean", seed_b="mean",
                                   disagreement=st.point, **ci_cols(st, "dis_"),
                                   **phi_stat([(V[det][s], V[det][t]) for s, t in FLOORS[det]], P)))

        for a, b in PAIRS:
            name = f"{FU.LABEL[a]} x {FU.LABEL[b]}"
            # A1 per combination, seed mean, and the 9-combination sensitivity
            main = combos(a, b)
            rs = []
            for sa, sb in main:
                r = summary_row(V[a][sa], V[b][sb])
                rs.append(r)
                rows_cells.append(dict(c=c, pair=name, kind="per_seed", seed_a=sa if a in FU.LEARNED else "",
                                       seed_b=sb, **r))
            mean_r = {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}
            rows_cells.append(dict(c=c, pair=name, kind="seed_mean", seed_a="mean" if a in FU.LEARNED else "",
                                   seed_b="mean", **mean_r))
            if a in FU.LEARNED:
                r9 = [summary_row(V[a][sa], V[b][sb]) for sa, sb in combos(a, b, all9=True)]
                rows_cells.append(dict(c=c, pair=name, kind="cross9_mean", seed_a="all", seed_b="all",
                                       **{k: float(np.mean([r[k] for r in r9])) for k in r9[0]}))

            # A2 disagreement minus the floor(s)
            dc = cross_values(V, a, b)
            st_c = CP.bootstrap(dc, P)
            ph = phi_stat([(V[a][sa], V[b][sb]) for sa, sb in main], P)
            floors = [f for f in (a, b) if f in FU.LEARNED]
            for fdet in floors:
                for variant, dcv in [("same_seed_index" if a in FU.LEARNED else "per_seed_mean", dc)] + (
                        [("cross9", cross_values(V, a, b, all9=True))] if a in FU.LEARNED else []):
                    df_ = floor_values(V, fdet)
                    st_f = CP.bootstrap(df_, P)
                    st_d = CP.bootstrap(dcv - df_, P)
                    verdict = ("exceeds cross-seed disagreement (lower end > 0)" if st_d.lo("init") > 0
                               else "not shown to exceed cross-seed disagreement (lower end <= 0)")
                    rows_dis.append(dict(c=c, pair=name, combos=variant, floor_of=FU.LABEL[fdet],
                                         acc_a=mean_r["acc_a"], acc_b=mean_r["acc_b"],
                                         bound_abs_diff=mean_r["bound_abs_diff"],
                                         indep_disagreement=mean_r["indep_disagreement"],
                                         **ci_cols(CP.bootstrap(dcv, P), "cross_"), **ci_cols(st_f, "floor_"),
                                         **ci_cols(st_d, "diff_"), verdict_4_2=verdict,
                                         n_pairs=P.n_pairs, n_cells=P.n_cells, n_tasks=P.n_tasks, **ph))
                    if variant == "cross9":
                        continue
                    # sensitivity: only pairs on which no seed of either detector (nor of the floor) ties
                    notie = np.ones(P.n_pairs, bool)
                    for d in {a, b, fdet}:
                        notie &= (V[d] != 0.5).all(0)
                    Q = P.subset(notie)
                    subV = {d: V[d][:, notie] for d in FU.DETS}
                    dcq, dfq = cross_values(subV, a, b), floor_values(subV, fdet)
                    st_dq = CP.bootstrap(dcq - dfq, Q)
                    rows_dis.append(dict(c=c, pair=name, combos="no_tie_pairs (sensitivity)", floor_of=FU.LABEL[fdet],
                                         acc_a=float(subV[a].mean()), acc_b=float(subV[b].mean()),
                                         bound_abs_diff=float(np.mean([abs(subV[a][sa].mean() - subV[b][sb].mean())
                                                                       for sa, sb in main])),
                                         indep_disagreement=float(np.mean([
                                             subV[a][sa].mean() * (1 - subV[b][sb].mean()) +
                                             subV[b][sb].mean() * (1 - subV[a][sa].mean()) for sa, sb in main])),
                                         **ci_cols(CP.bootstrap(dcq, Q), "cross_"),
                                         **ci_cols(CP.bootstrap(dfq, Q), "floor_"), **ci_cols(st_dq, "diff_"),
                                         verdict_4_2=("exceeds cross-seed disagreement (lower end > 0)"
                                                      if st_dq.lo("init") > 0 else
                                                      "not shown to exceed cross-seed disagreement (lower end <= 0)"),
                                         n_pairs=Q.n_pairs, n_cells=Q.n_cells, n_tasks=Q.n_tasks,
                                         **phi_stat([(subV[a][sa], subV[b][sb]) for sa, sb in main], Q)))

            # B1/B2/B3 oracle and permutation references (permute the judgements of detector b)
            bw, orc = mean_parts(V, a, b, main)
            st_o, st_bw = CP.bootstrap(orc, P), CP.bootstrap(bw, P)
            ref = {}
            for scope, groups in [("task", P.task), ("scene", P.gi)]:
                perms = FU.within_group_permutations(groups, args.n_perm, PERM_SEED)
                o_ref = np.zeros(args.n_perm)
                for sa, sb in main:
                    vb_perm = V[b][sb][perms]                       # (n_perm, n)
                    o_ref += 1 - ((1 - V[a][sa])[None, :] * (1 - vb_perm)).mean(1)
                o_ref /= len(main)
                # per-group accuracy is preserved by construction (assert)
                for g in np.unique(groups)[:5]:
                    m = groups == g
                    assert np.allclose(V[b][main[0][1]][perms[0]][m].mean(), V[b][main[0][1]][m].mean())
                ref[scope] = o_ref
            r = dict(c=c, pair=name, n_pairs=P.n_pairs, n_cells=P.n_cells, acc_a=mean_r["acc_a"],
                     acc_b=mean_r["acc_b"], **ci_cols(st_o, "oracle_"), **ci_cols(st_bw, "both_wrong_"),
                     indep_oracle=mean_r["indep_oracle"], indep_both_wrong=mean_r["indep_both_wrong"],
                     oracle_minus_best_single=st_o.point - max(mean_r["acc_a"], mean_r["acc_b"]))
            for scope, o_ref in ref.items():
                lab = "B2_within_task_descriptive" if scope == "task" else "B3_within_scene_exploratory"
                r[f"{lab}_oracle_mean"] = float(o_ref.mean())
                r[f"{lab}_oracle_p025"] = float(np.percentile(o_ref, 2.5))
                r[f"{lab}_oracle_p975"] = float(np.percentile(o_ref, 97.5))
                r[f"{lab}_both_wrong_mean"] = float(1 - o_ref.mean())
                r[f"{lab}_both_wrong_p025"] = float(np.percentile(1 - o_ref, 2.5))
                r[f"{lab}_both_wrong_p975"] = float(np.percentile(1 - o_ref, 97.5))
                r[f"{lab}_share_ref_oracle_ge_observed"] = float((o_ref >= st_o.point - 1e-12).mean())
            rows_or.append(r)
            # reference distributions for the figure (small)
            pd.DataFrame({"perm": np.arange(args.n_perm), "oracle_within_task": ref["task"],
                          "oracle_within_scene": ref["scene"]}).to_csv(
                od / f"perm_reference_c{c}_{a}_x_{b}.csv", index=False, float_format="%.6f")

            # A3 per task and by failure type
            for label, groups, rows in [("task", P.task, rows_task), ("fail_type", ftype, rows_type)]:
                for g in sorted(set(groups.tolist())):
                    m = groups == g
                    Q = P.subset(m)
                    sub = {d: V[d][:, m] for d in FU.DETS}
                    rr = [summary_row(sub[a][sa], sub[b][sb]) for sa, sb in main]
                    mr = {k: float(np.mean([x[k] for x in rr])) for k in rr[0]}
                    row = dict(c=c, pair=name, **{label: g}, n_cells=Q.n_cells, n_tasks=Q.n_tasks, **mr)
                    if label == "fail_type":
                        row["shown_as"] = TYPES_SHOWN.get(g, "")
                    for fdet in [f for f in (a, b) if f in FU.LEARNED]:
                        dv = cross_values(sub, a, b) - floor_values(sub, fdet)
                        stt = CP.bootstrap(dv, Q, schemes=("init",))
                        key = "safe" if fdet == "safe_lstm" else "actprobe"
                        row[f"floor_{key}"] = float(floor_values(sub, fdet).mean())
                        row[f"diff_vs_floor_{key}_point"] = stt.point
                        row[f"diff_vs_floor_{key}_init_lo"] = stt.lo("init")
                        row[f"diff_vs_floor_{key}_init_hi"] = stt.hi("init")
                    sto = CP.bootstrap(mean_parts(sub, a, b, main)[1], Q, schemes=("init",))
                    row.update(oracle_init_lo=sto.lo("init"), oracle_init_hi=sto.hi("init"))
                    rows.append(row)
        print(f"c={c} done ({time.time() - t0:.0f} s)", flush=True)

    pd.DataFrame(rows_cells).to_csv(od / "overlap_cells.csv", index=False)
    pd.DataFrame(rows_dis).to_csv(od / "disagreement.csv", index=False)
    pd.DataFrame(rows_floor).to_csv(od / "noise_floor.csv", index=False)
    pd.DataFrame(rows_task).to_csv(od / "overlap_per_task.csv", index=False)
    pd.DataFrame(rows_type).to_csv(od / "overlap_by_type.csv", index=False)
    pd.DataFrame(rows_or).to_csv(od / "oracle.csv", index=False)
    with open(od / "type_coverage.json", "w") as f:
        json.dump(coverage, f, indent=1)
    meta["runtime_s"] = round(time.time() - t0, 1)
    with open(od / "overlap_meta.json", "w") as f:
        json.dump(meta, f, indent=1)
    print(json.dumps(meta["checks"], indent=1))
    print(f"wrote {od} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
