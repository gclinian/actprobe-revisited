"""V4 diagnostics, track S: Visual Swap pair decomposition (docs/plan/PLAN_1223_V4_DIAG.md section 2).

EXPLORATORY and POST HOC: proposed after the V3 and V4 results were seen. Independent re-implementation of the
supplement's appendix program (complementarity/scripts/v4_diag_swap_handoff.py); no code is shared with it.

Input: audit/results/final_1223_v3/B/swap_by_pair.csv (one row per receiver pair (F, S) and cutoff; matched / reversed
are already averaged over the four-run combinations of the pair and over the three training seeds), cutoff c = 25.

Per pair p:  D_p = matched_p - reversed_p;  kept_p = n_combos_low_mismatch_p > 0;
             Dlow_p = low_mismatch_matched_p - low_mismatch_reversed_p (defined only for kept pairs).
Rows (every pair has equal weight):
  A         mean of D_p over all 510 pairs
  B         mean of D_p over the kept pairs
  C         mean of Dlow_p over the kept pairs
  excluded  mean of D_p over the pairs that are not kept
  B - A, C - B, C - A.
Resampling, statistic per resample = sum_p w_p x_p / sum_p w_p within each group (own denominators), w_p = weight of
the pair's scene in that resample, the same weights for all groups:
  (i)  supplement: numpy default_rng(20261217); tasks in sorted order; within a task the scenes of the 73 swap scenes,
       ordered by the scene index as a STRING (the supplement sorts (task, g) with g read from the csv as text);
       per task one call rng.multinomial(n_scenes_task, ones/n, size=2000). Only the generator calls are the same as
       the supplement's; the statistics are computed here per pair.
  (ii) official sensitivity: comp.pairs.boot_weights()["init"] (seed 20261118, all 500 scenes resampled within task,
       2,000 resamples); column = scene index g, as in comp.v3_swap.boot_weighted. A resample in which a group has
       zero total weight gives NaN and is dropped from the percentile (comp.pairs.percentile_ci); the count is
       reported.
Intervals: 95% percentile (numpy linear percentile, 2.5 and 97.5).

Outputs ($COMP_WORK/out/final_1223_v4/diagnostics/): swap_decomposition.csv; swap/by_task.csv, swap/loto.csv,
swap/checks.json, swap/manifest.json. swap/handoff_output.txt is written by running the handoff program separately.

Run (on a server, repository root of the mirror):
  source complementarity/env.sh && nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_swap.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

C = 25
N_BOOT = 2000
SEED_SUPP = 20261217
IN_PAIRS = "audit/results/final_1223_v3/B/swap_by_pair.csv"
IN_MAIN = "audit/results/final_1223_v3/main_table.csv"
HANDOFF = "complementarity/scripts/v4_diag_swap_handoff.py"
SUPPLEMENT = {  # numbers printed in the supplement (plan section 2), points
    "A": 22.61, "B": 11.00, "C": 9.26, "excluded": 43.37, "B-A": -11.61, "C-B": -1.74,
    "B-A_lo": -18.56, "B-A_hi": -5.66, "C-B_lo": -4.34, "C-B_hi": 0.64,
}
STATUS = "exploratory, post hoc (after the V3 and V4 results)"


def repo() -> Path:
    return Path(os.environ.get("COMP_REPO", Path(__file__).resolve().parents[2]))


def out_dir(arg: str | None = None) -> Path:
    """Default $COMP_WORK/out/final_1223_v4/diagnostics; --out only for a scratch test run."""
    p = Path(arg) if arg else Path(os.environ["COMP_WORK"]) / "out" / "final_1223_v4" / "diagnostics"
    (p / "swap").mkdir(parents=True, exist_ok=True)
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------
def load_pairs() -> pd.DataFrame:
    df = pd.read_csv(repo() / IN_PAIRS, dtype={"g": str})
    df = df[df.cutoff == C].reset_index(drop=True)
    df["g_int"] = df.g.astype(int)
    df["D"] = df.matched - df.reversed
    df["kept"] = df.n_combos_low_mismatch > 0
    df["Dlow"] = np.where(df.kept, df.low_mismatch_matched - df.low_mismatch_reversed, np.nan)
    assert not df.duplicated(["F", "S"]).any()
    assert df.loc[df.kept, ["low_mismatch_matched", "low_mismatch_reversed"]].notna().all().all()
    assert df.loc[~df.kept, ["low_mismatch_matched", "low_mismatch_reversed"]].isna().all().all()
    return df


def group_defs(df: pd.DataFrame) -> dict:
    """name -> (value column, boolean mask). Masked-out pairs contribute neither to numerator nor denominator."""
    allm = np.ones(len(df), bool)
    k = df.kept.to_numpy()
    return {"A": ("D", allm), "B": ("D", k), "C": ("Dlow", k), "excluded": ("D", ~k)}


def ratio_stats(df: pd.DataFrame, Wp: np.ndarray | None) -> dict:
    """Group means with pair weights Wp (R, n_pairs); Wp None = point estimate (all weights 1).
    Returns name -> (R,) array (or float for the point)."""
    out = {}
    for name, (col, m) in group_defs(df).items():
        x = np.where(m, df[col].fillna(0.0).to_numpy(), 0.0)
        a = m.astype(float)
        if Wp is None:
            out[name] = float(df.loc[m, col].mean())
        else:
            num = Wp @ x
            den = Wp @ a
            with np.errstate(invalid="ignore", divide="ignore"):
                out[name] = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
    out["B-A"] = out["B"] - out["A"]
    out["C-B"] = out["C"] - out["B"]
    out["C-A"] = out["C"] - out["A"]
    return out


def supplement_weights(df: pd.DataFrame) -> np.ndarray:
    """(N_BOOT, n_pairs) pair weights from the supplement's generator calls (see module docstring)."""
    rng = np.random.default_rng(SEED_SUPP)
    scenes = df[["task", "g"]].drop_duplicates()
    Wp = np.zeros((N_BOOT, len(df)))
    for task in sorted(scenes.task.unique()):
        gs = sorted(scenes.loc[scenes.task == task, "g"].tolist())      # string order, as the supplement
        n = len(gs)
        Ws = rng.multinomial(n, np.ones(n) / n, size=N_BOOT)            # (N_BOOT, n) scene multiplicities
        col = {g: i for i, g in enumerate(gs)}
        idx = np.flatnonzero((df.task == task).to_numpy())
        Wp[:, idx] = Ws[:, [col[g] for g in df.g.iloc[idx]]]
    return Wp


def official_weights(df: pd.DataFrame) -> tuple:
    """(N_BOOT, n_pairs) pair weights from comp.pairs.boot_weights()['init'] (columns = scene index g), and a check
    that g indexes the cell (task, init) of the pair in comp.pairs.cells()."""
    from comp import pairs as CP
    cl, _, _ = CP.cells()
    bad = [(t, i, g) for t, i, g in zip(df.task, df.init, df.g_int) if cl[g] != (t, int(i))]
    W = CP.boot_weights()["init"]
    assert W.shape == (N_BOOT, len(cl)) and CP.BOOT_SEED == 20261118 and CP.N_BOOT == N_BOOT
    return W[:, df.g_int.to_numpy()], dict(n_pairs_g_not_matching_cell=len(bad), n_cells=len(cl))


def pct(v: np.ndarray) -> tuple:
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


# ----------------------------------------------------------------------------------------------------------------
QUANT = {
    "A": "D = Matched - Reversed, all receiver pairs, all eligible four-run combinations (row A)",
    "B": "D, receiver pairs with n_combos_low_mismatch > 0, all eligible combinations (row B)",
    "C": "D, receiver pairs with n_combos_low_mismatch > 0, low-mismatch combinations only (row C)",
    "excluded": "D, receiver pairs with n_combos_low_mismatch = 0, all eligible combinations (excluded group)",
    "B-A": "B - A (change of the receiver pairs, combinations unchanged)",
    "C-B": "C - B (same receiver pairs, low-mismatch combinations only)",
    "C-A": "C - A (whole step from A to C)",
}
IDS = {"A": "VD-SWAP-A", "B": "VD-SWAP-B", "C": "VD-SWAP-C", "excluded": "VD-SWAP-EXCL", "B-A": "VD-SWAP-B-A",
       "C-B": "VD-SWAP-C-B", "C-A": "VD-SWAP-C-A"}


def counts(df: pd.DataFrame, name: str) -> tuple:
    m = {"A": np.ones(len(df), bool), "B": df.kept.to_numpy(), "C": df.kept.to_numpy(),
         "excluded": ~df.kept.to_numpy()}
    if name in m:
        s = df[m[name]]
        return len(s), s.g.nunique(), int(s.n_combos.sum() if name != "C" else s.n_combos_low_mismatch.sum())
    return None


def parse_handoff(path: Path) -> dict | None:
    if not path.exists():
        return None
    nums = [float(x) for x in re.findall(r"-?\d+\.\d+|-?\d+", "\n".join(path.read_text().splitlines()[1:]))]
    if len(nums) != 18:
        return dict(error=f"expected 18 numbers, found {len(nums)}")
    names = ["A", "B", "C", "excluded", "B-A", "C-B"]
    return {"point": dict(zip(names, nums[0:6])), "lo": dict(zip(names, nums[6:12])), "hi": dict(zip(names, nums[12:18]))}


def main():
    import argparse
    from datetime import datetime
    from zoneinfo import ZoneInfo
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="output folder (default: the official diagnostics folder)")
    ap.add_argument("--handoff-output", default=None, help="printed output of the handoff program "
                    "(default: <out>/swap/handoff_output.txt)")
    args = ap.parse_args()
    t0 = time.time()
    started = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M")
    out = out_dir(args.out)
    hpath = Path(args.handoff_output) if args.handoff_output else out / "swap" / "handoff_output.txt"
    df = load_pairs()
    pt = ratio_stats(df, None)
    Ws = supplement_weights(df)
    Wo, gchk = official_weights(df)
    bs = ratio_stats(df, Ws)
    bo = ratio_stats(df, Wo)

    rows = []
    for k in ("A", "B", "C", "excluded", "B-A", "C-B", "C-A"):
        lo, hi = pct(bs[k])
        loo, hio = pct(bo[k])
        nan_s, nan_o = int((~np.isfinite(bs[k])).sum()), int((~np.isfinite(bo[k])).sum())
        cnt = counts(df, k)
        if cnt is None:
            parts = k.split("-")
            c1, c2 = counts(df, parts[0]), counts(df, parts[1])
            n_p, n_s, nc = f"{c1[0]} vs {c2[0]}", f"{c1[1]} vs {c2[1]}", f"{c1[2]} vs {c2[2]}"
        else:
            n_p, n_s, nc = cnt
        note = [STATUS, "values on the 0-1 scale (points = x 100)",
                "lo95/hi95: supplement resampling (seed 20261217, the 73 swap scenes within task, 2,000 resamples, "
                "shared weights, own denominators)",
                "lo95_official/hi95_official: comp.pairs.boot_weights() (seed 20261118, all scenes within task, "
                "2,000 resamples), sensitivity only"]
        if nan_s or nan_o:
            note.append(f"resamples dropped for zero weight: supplement {nan_s}, official {nan_o}")
        if k in ("A", "C"):
            note.append("official V3 interval and reading of this row stay those of V3 main_table.csv "
                        f"({'B-c25-D' if k == 'A' else 'B-c25-LOWMIS-D'})")
        if k == "excluded":
            note.append("descriptive; these pairs have no low-mismatch combination")
        if k in ("B-A", "C-B", "C-A"):
            note.append("not a causal decomposition; the order of the steps is a choice")
        rows.append(dict(id=IDS[k], quantity=QUANT[k], n_pairs=n_p, n_scenes=n_s, combos=nc, value=pt[k], lo95=lo,
                         hi95=hi, lo95_official=loo, hi95_official=hio, note="; ".join(note)))
    tab = pd.DataFrame(rows)
    tab.to_csv(out / "swap_decomposition.csv", index=False, float_format="%.17g")

    # ---- by task (descriptive)
    bt = []
    for task, s in df.groupby("task", sort=True):
        k = s.kept.to_numpy()
        bt.append(dict(task=task, n_pairs=len(s), n_scenes=s.g.nunique(), n_pairs_kept=int(k.sum()),
                       n_scenes_kept=s[k].g.nunique(), n_pairs_excluded=int((~k).sum()),
                       n_scenes_with_excluded=s[~k].g.nunique(), D_all=s.D.mean(),
                       D_kept=s.D[k].mean() if k.any() else np.nan,
                       Dlow_kept=s.Dlow[k].mean() if k.any() else np.nan,
                       D_excluded=s.D[~k].mean() if (~k).any() else np.nan))
    pd.DataFrame(bt).to_csv(out / "swap" / "by_task.csv", index=False, float_format="%.17g")

    # ---- leave one task out (points)
    lo_rows = []
    for task in sorted(df.task.unique()):
        s = df[df.task != task].reset_index(drop=True)
        p = ratio_stats(s, None)
        lo_rows.append(dict(task_left_out=task, n_pairs=len(s), n_pairs_kept=int(s.kept.sum()),
                            n_scenes=s.g.nunique(), n_scenes_kept=s[s.kept].g.nunique(),
                            **{k: p[k] for k in ("A", "B", "C", "excluded", "B-A", "C-B", "C-A")}))
    loto = pd.DataFrame(lo_rows)
    loto.to_csv(out / "swap" / "loto.csv", index=False, float_format="%.17g")

    # ---- checks
    chk = dict(status=STATUS, n_pairs=len(df), n_scenes=df.g.nunique(), n_tasks=df.task.nunique(),
               n_pairs_kept=int(df.kept.sum()), n_scenes_kept=df[df.kept].g.nunique(),
               n_pairs_excluded=int((~df.kept).sum()), official_scene_mapping=gchk)
    # (1) the handoff program's printed output (3 decimals, points)
    ho = parse_handoff(hpath)
    hc = dict(available=ho is not None and "error" not in (ho or {}))
    if hc["available"]:
        mine = {"point": {k: 100 * pt[k] for k in ho["point"]},
                "lo": {k: 100 * pct(bs[k])[0] for k in ho["lo"]},
                "hi": {k: 100 * pct(bs[k])[1] for k in ho["hi"]}}
        for part in ("point", "lo", "hi"):
            hc[part] = {k: dict(handoff=ho[part][k], this=mine[part][k],
                                equal_at_3_decimals=bool(round(mine[part][k], 3) == ho[part][k]),
                                equal_at_2_decimals=bool(round(mine[part][k], 2) == round(ho[part][k], 2)))
                        for k in ho[part]}
        hc["all_points_equal_at_printed_precision"] = all(v["equal_at_3_decimals"] for v in hc["point"].values())
        hc["all_intervals_equal_at_2_decimals"] = all(v["equal_at_2_decimals"] for p in ("lo", "hi")
                                                       for v in hc[p].values())
        hc["note"] = ("the handoff program prints points rounded to 3 decimals; 'exact' agreement of the points can "
                      "only be checked at that printed precision")
    else:
        hc["detail"] = ho
    chk["handoff_vs_this"] = hc
    # (1b) the supplement's own scene-sum route, recomputed here as an algebra check (not the handoff code): group
    # sums per scene, then weighted ratios with the supplement weights
    sc = df.groupby(["task", "g"], sort=True)
    agg = pd.DataFrame(dict(n=sc.size(), sD=sc.D.sum(), m=sc.kept.sum(),
                            sDk=sc.apply(lambda s: s.D[s.kept].sum(), include_groups=False),
                            sL=sc.Dlow.sum(min_count=0)))
    chk["scene_sum_route_point_maxabs"] = float(max(
        abs(agg.sD.sum() / agg.n.sum() - pt["A"]), abs(agg.sDk.sum() / agg.m.sum() - pt["B"]),
        abs(agg.sL.sum() / agg.m.sum() - pt["C"])))
    # (2) supplement numbers (2 decimals, points)
    sup = {}
    for k in ("A", "B", "C", "excluded", "B-A", "C-B"):
        sup[k] = dict(supplement=SUPPLEMENT[k], this=100 * pt[k], equal_at_2_decimals=bool(
            round(100 * pt[k], 2) == SUPPLEMENT[k]))
    for k in ("B-A", "C-B"):
        l, h = pct(bs[k])
        sup[k + "_lo"] = dict(supplement=SUPPLEMENT[k + "_lo"], this=100 * l,
                              equal_at_2_decimals=bool(round(100 * l, 2) == SUPPLEMENT[k + "_lo"]))
        sup[k + "_hi"] = dict(supplement=SUPPLEMENT[k + "_hi"], this=100 * h,
                              equal_at_2_decimals=bool(round(100 * h, 2) == SUPPLEMENT[k + "_hi"]))
    sup["counts"] = dict(supplement="510 pairs / 73 scenes; 327 pairs / 56 scenes",
                         this=f"{len(df)} pairs / {df.g.nunique()} scenes; {int(df.kept.sum())} pairs / "
                              f"{df[df.kept].g.nunique()} scenes",
                         equal=bool(len(df) == 510 and df.g.nunique() == 73 and df.kept.sum() == 327
                                    and df[df.kept].g.nunique() == 56))
    sup["all_equal"] = all(v.get("equal_at_2_decimals", v.get("equal", False)) for v in sup.values()
                           if isinstance(v, dict))
    chk["supplement_numbers"] = sup
    # (3) official V3 rows
    mt = pd.read_csv(repo() / IN_MAIN).drop_duplicates("id").set_index("id")
    off = {}
    for k, rid in (("A", "B-c25-D"), ("C", "B-c25-LOWMIS-D")):
        r = mt.loc[rid]
        lo_o, hi_o = pct(bo[k])
        off[k] = dict(official_id=rid, official_value=float(r.value), this=pt[k],
                      abs_diff=abs(float(r.value) - pt[k]), official_n_pairs=int(r.n_pairs),
                      this_n_pairs=counts(df, k)[0], official_n_scenes=int(r.n_scenes),
                      this_n_scenes=counts(df, k)[1], official_lo95=float(r.lo95), official_hi95=float(r.hi95),
                      this_official_resampling_lo95=lo_o, this_official_resampling_hi95=hi_o,
                      interval_abs_diff=max(abs(lo_o - float(r.lo95)), abs(hi_o - float(r.hi95))),
                      official_interval=str(r.interval), official_reading=str(r.reading),
                      official_weighting="pair-equal mean per training seed, then the mean over 3 seeds "
                                         "(comp.v3.estimate); the per-pair csv values are seed means, so the two "
                                         "are the same linear statistic")
    chk["official_v3_rows"] = off
    chk["nan_resamples"] = {k: dict(supplement=int((~np.isfinite(bs[k])).sum()),
                                    official=int((~np.isfinite(bo[k])).sum())) for k in bs}
    chk["seconds"] = round(time.time() - t0, 2)
    (out / "swap" / "checks.json").write_text(json.dumps(chk, indent=2, default=float) + "\n")

    # ---- manifest
    def git(*a):
        return subprocess.run(["git", "-C", str(repo()), *a], capture_output=True, text=True).stdout.strip()
    man = dict(
        script="complementarity/scripts/v4_diag_swap.py", commit=git("rev-parse", "HEAD"),
        worktree_clean_for_scripts=git("status", "--porcelain", "--", "complementarity/scripts",
                                       "complementarity/src") == "",
        status=STATUS, plan="docs/plan/PLAN_1223_V4_DIAG.md section 2",
        started_taipei=started,
        inputs={p: sha256(repo() / p) for p in (IN_PAIRS, IN_MAIN, HANDOFF)},
        inputs_other=["comp.pairs.cells() and comp.pairs.boot_weights() (episodes.csv of the original run directory, "
                      "read only)"],
        outputs=["swap_decomposition.csv", "swap/by_task.csv", "swap/loto.csv", "swap/checks.json",
                 "swap/manifest.json", "swap/handoff_output.txt"],
        handoff_output_sha256=sha256(hpath) if hpath.exists() else None,
        python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
        resampling=dict(supplement=dict(seed=SEED_SUPP, n=N_BOOT, unit="73 swap scenes within task"),
                        official=dict(seed=20261118, n=N_BOOT, unit="500 scenes within task",
                                      source="comp.pairs.boot_weights()['init']")),
    )
    (out / "swap" / "manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    print(tab[["id", "n_pairs", "n_scenes", "value", "lo95", "hi95", "lo95_official", "hi95_official"]]
          .to_string(index=False))
    print(json.dumps(dict(handoff=hc.get("all_points_equal_at_printed_precision"),
                          handoff_ci=hc.get("all_intervals_equal_at_2_decimals"), supplement=sup["all_equal"],
                          official={k: (v["abs_diff"], v["interval_abs_diff"]) for k, v in off.items()}), indent=1))


if __name__ == "__main__":
    main()
