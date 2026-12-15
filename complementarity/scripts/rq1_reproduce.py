"""W0 reproduction gate: recompute the same-scene table of part 2 (audit/results/rep_probes) with comp.pairs.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/rq1_reproduce.py [--out $COMP_WORK/out/00_foundation]

Recomputes the q = 0.25 (c = 13) and q = 0.50 (c = 25) rows of STAC-Single, tce, ActProbe full / feat_only,
SAFE-MLP, SAFE-LSTM (plus the sensitivity rows SAFE-LSTM CPU fp32 and ActProbe lang_only) and their differences to
STAC-Single, and compares every number with the published CSVs audit/results/rep_probes/matched_pairs.csv and
paired_diff.csv (full precision). Gate (pre-registration section 6): pair / cell / task counts identical and every
AUROC and interval end within 0.001.

Outputs (CPU only, a few seconds; reads ACTPROBE_AUDIT_ROOT, writes only --out):
  gate.json                    gate verdict, max |diff|, checks
  reproduction.csv             every compared number: mine, published, |diff|
  table_c13_c25.csv            the recomputed table incl. 97.5 % intervals (Holm-ready)
  pairs_c13.csv, pairs_c25.csv, pairs_c13_and_c25.csv   reproducible pair lists (task, init, failing / successful key)
  pair_values_c13.csv, pair_values_c25.csv              per-pair values of every detector and seed (for RQ2)
  per_task_c13.csv, per_task_c25.csv                    per-task share of every detector (seed mean)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from comp import data as CD
from comp import pairs as CP

TOL_GATE = 1e-3
WINDOWS = {13: "q=0.25", 25: "q=0.50"}
PUB_NAME = {"stac_single": "stac_single", "tce": "tce", "actprobe_full": "full", "actprobe_feat_only": "feat_only",
            "safe_mlp": "safe_mlp", "safe_lstm": "safe_lstm", "safe_lstm_fp32": "safe_lstm_fp32",
            "actprobe_lang_only": "lang_only"}
GATE_DETS = ["stac_single", "tce", "actprobe_full", "actprobe_feat_only", "safe_mlp", "safe_lstm"]
EXTRA_DETS = ["safe_lstm_fp32", "actprobe_lang_only"]
EXPECTED = {13: (1190, 188, 10), 25: (815, 151, 10)}


def repo_root() -> Path:
    return Path(os.environ.get("COMP_REPO", Path(__file__).resolve().parents[2]))


def checks(out: dict):
    """Independent checks of the building blocks against the code of part 2 (read-only imports)."""
    # 1. bootstrap weights equal to rep_common.boot_weights (pure function; import does not write anything)
    sys.path.insert(0, str(repo_root() / "audit" / "scripts"))
    import rep_common as RC  # noqa: E402
    cl, g_task, tasks = CP.cells()
    Wref = RC.boot_weights(g_task, CP.N_BOOT, CP.BOOT_SEED)
    W = CP.boot_weights()
    out["boot_weights_equal_rep_common"] = bool(all(np.array_equal(W[k], Wref[k]) for k in W))
    # 2. cell list equal to the twin table used by rep_analysis.Data (results/own/twin_pairs.csv, libero_10)
    tw = pd.read_csv(CD.audit_root() / "results/own/twin_pairs.csv")
    tw = tw[tw.suite == "libero_10"]
    out["cells_equal_twin_table"] = sorted(zip(tw.task, tw.init.astype(int))) == cl
    # 3. failing episodes shorter than the cutoff (score then = max over all their calls)
    P = CP.all_pairs()
    out["failing_shorter_than_cutoff"] = {str(c): int(((P.Lf < c) & (P.Ls >= c)).sum()) for c in WINDOWS}
    # 4. folds consistent across learned caches; every E episode has a fold
    fo = CD.folds()
    out["episodes_with_fold"] = len(fo)
    out["fold_counts_E"] = pd.Series([fo[k] for k in CD.episodes_E().key]).value_counts().sort_index().to_dict()
    # 5. the copy of the published table in the run directory equals the repository copy
    same = {}
    for f in ["matched_pairs.csv", "paired_diff.csv"]:
        a = (repo_root() / "audit/results/rep_probes" / f).read_bytes()
        b = (CD.audit_root() / "results/rep_probes" / f).read_bytes()
        same[f] = a == b
    out["published_csv_repo_equals_run_dir"] = same


def compute(c: int):
    """Rows of the recomputed table at cutoff c, and the per-pair value table."""
    pairs = CP.build_pairs(c)
    rows, pv = [], pairs.table()
    stac = CD.score_at("stac_single", c)
    for det in GATE_DETS + EXTRA_DETS:
        tol = CD.tie_tol(det)
        if det in CD.DETERMINISTIC:
            st = CP.evaluate(det, pairs)
            rows.append(dict(cutoff=c, detector=det, stat="deterministic", **st.row()))
            pv[det] = st.values
            if det != "stac_single":
                d = CP.difference(det, "stac_single", pairs)
                rows.append(dict(cutoff=c, detector=det, stat="deterministic_minus_stac_single", **d.row()))
            continue
        seeds = [CD.score_at(det, c, s) for s in CD.SEEDS]
        st = CP.evaluate(seeds, pairs, tol)
        rows.append(dict(cutoff=c, detector=det, stat="seed_mean", **st.row()))
        M = CP.pair_value_matrix(seeds, pairs, tol)
        for s in CD.SEEDS:
            pv[f"{det}__seed{s}"] = M[s]
        pv[f"{det}__mean"] = M.mean(0)
        d = CP.difference(seeds, stac, pairs, tol_a=tol, tol_b=0.0)
        rows.append(dict(cutoff=c, detector=det, stat="seed_mean_minus_stac_single", **d.row()))
        ens = CD.score_at(det, c, "ens")
        st = CP.evaluate(ens, pairs, tol)
        rows.append(dict(cutoff=c, detector=det, stat="seed_ensemble", **st.row()))
        pv[f"{det}__ens"] = st.values
        d = CP.difference(ens, stac, pairs, tol_a=tol, tol_b=0.0)
        rows.append(dict(cutoff=c, detector=det, stat="seed_ensemble_minus_stac_single", **d.row()))
    return pairs, pd.DataFrame(rows), pv


def compare(tab: pd.DataFrame, root: Path) -> pd.DataFrame:
    mp = pd.read_csv(root / "audit/results/rep_probes/matched_pairs.csv")
    pdf = pd.read_csv(root / "audit/results/rep_probes/paired_diff.csv")
    mp = mp[mp.fail_type == "ALL"]
    pdf = pdf[pdf.fail_type == "ALL"]
    out = []
    for r in tab.itertuples():
        w = WINDOWS[r.cutoff]
        pub = PUB_NAME[r.detector]
        if r.stat.endswith("_minus_stac_single"):
            stat = r.stat.replace("_minus_stac_single", "")
            ref = pdf[(pdf.window == w) & (pdf.detector == pub) & (pdf.stat == stat)]
            pt = "diff_vs_stac_single"
        else:
            stat = r.stat
            ref = mp[(mp.window == w) & (mp.detector == pub) & (mp.stat == stat)]
            pt = "share"
        assert len(ref) == 1, (r.cutoff, r.detector, r.stat, len(ref))
        ref = ref.iloc[0]
        q = [("point", pt), ("init_lo", "init_lo"), ("init_hi", "init_hi"), ("task_lo", "task_lo"),
             ("task_hi", "task_hi")]
        if stat == "seed_mean" and not r.stat.endswith("_minus_stac_single"):
            q += [("seed0", "seed0"), ("seed1", "seed1"), ("seed2", "seed2"), ("sd_seeds", "sd_seeds")]
        for mine_col, pub_col in q:
            mine, p = float(getattr(r, mine_col)), float(ref[pub_col])
            out.append(dict(cutoff=r.cutoff, detector=r.detector, stat=r.stat, quantity=mine_col, mine=mine,
                            published=p, abs_diff=abs(mine - p), kind="value"))
        for mine_col, pub_col in [("n_pairs", "n_pairs"), ("n_cells", "n_inits"), ("n_tasks", "n_tasks")]:
            mine, p = int(getattr(r, mine_col)), int(ref[pub_col])
            out.append(dict(cutoff=r.cutoff, detector=r.detector, stat=r.stat, quantity=mine_col, mine=mine,
                            published=p, abs_diff=abs(mine - p), kind="count"))
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(os.environ.get("COMP_WORK", "complementarity/work"),
                                                  "out", "00_foundation"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    chk = {}
    checks(chk)
    tabs, pvs, pairsets = [], {}, {}
    for c in WINDOWS:
        P, tab, pv = compute(c)
        tabs.append(tab)
        pvs[c] = pv
        pairsets[c] = P
    tab = pd.concat(tabs, ignore_index=True)
    cmp = compare(tab, repo_root())
    vals = cmp[cmp.kind == "value"]
    cnt = cmp[cmp.kind == "count"]
    gate_vals = vals[vals.detector.isin(GATE_DETS)]
    counts_ok = {str(c): [pairsets[c].n_pairs, pairsets[c].n_cells, pairsets[c].n_tasks] == list(EXPECTED[c])
                 for c in WINDOWS}
    gate = dict(
        gate_pass=bool(cnt.abs_diff.max() == 0 and all(counts_ok.values()) and gate_vals.abs_diff.max() <= TOL_GATE),
        tolerance=TOL_GATE,
        counts={str(c): dict(pairs=pairsets[c].n_pairs, cells=pairsets[c].n_cells, tasks=pairsets[c].n_tasks,
                             expected=list(EXPECTED[c]), equal_expected=counts_ok[str(c)]) for c in WINDOWS},
        max_abs_diff_gate_detectors=float(gate_vals.abs_diff.max()),
        max_abs_diff_all_rows=float(vals.abs_diff.max()),
        max_abs_count_diff=int(cnt.abs_diff.max()),
        n_compared_values=int(len(vals)),
        n_compared_counts=int(len(cnt)),
        checks=chk,
        common_pairs_c13_c25=CP.common_pairs(13, 25).n_pairs,
        wall_seconds=round(time.time() - t0, 1),
    )
    (out / "gate.json").write_text(json.dumps(gate, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))
    cmp.to_csv(out / "reproduction.csv", index=False)
    tab.to_csv(out / "table_c13_c25.csv", index=False)
    for c, P in pairsets.items():
        P.table()[["pair_id", "task", "init", "fail_key", "success_key", "fail_n_calls", "success_n_calls"]].to_csv(
            out / f"pairs_c{c}.csv", index=False)
        pvs[c].to_csv(out / f"pair_values_c{c}.csv", index=False)
        cols = [x for x in pvs[c].columns if x in CD.DETERMINISTIC or x.endswith("__mean")]
        pt = []
        for col in cols:
            d = CP.per_task(pvs[c][col].to_numpy(), P)
            d.insert(0, "detector", col.replace("__mean", ""))
            pt.append(d)
        pd.concat(pt).to_csv(out / f"per_task_c{c}.csv", index=False)
    CP.common_pairs(13, 25).table()[["pair_id", "task", "init", "fail_key", "success_key", "fail_n_calls",
                                     "success_n_calls"]].to_csv(out / "pairs_c13_and_c25.csv", index=False)
    print(json.dumps({k: v for k, v in gate.items() if k != "checks"}, indent=1))
    print(json.dumps(chk, indent=1, default=str))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
