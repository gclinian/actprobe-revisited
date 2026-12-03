"""[exp-an] Feature statistics of two arms side by side, SUCCESSFUL episodes only (P17 context: arm B's detectors applied
to arm A's monitoring stream).

Usage: python scripts/wm_an_stream_compare.py [A_STEM B_STEM] [--out-dir DIR] [--quiet]     (default c3A c3B)
Out:   results/an/<A_STEM>/vs_<B_STEM>_stream.{csv,md}   (or DIR/ with --out-dir; --quiet prints no values)

Rows (successes only; per episode the mean of the signal over the window, then the median over episodes):
  TCE  = official chunk_mse over calls k >= 1, ACM = official action_norm over all calls (as wm_an_signals.py);
  windows: `whole` episode, `early` = the first min(L, ceil(0.25 * longest episode of the task)) calls (L = calls of
  the episode; the `direction` window of wm_an_signals.py). Both are asserted equal to the arm's signals.csv
  (`ratio` rows: whole episode; `direction` rows, window early) to 1e-6 relative.
  r = relative disagreement sqrt(TCE_k) / ACM_k, r_full env7, from <stem>/disagreement.csv (Table 6: per episode the
  median over calls k >= 1, median over successful episodes; whole episode only, no early-window r is computed).
  ratio = A / B.
Arm-A monitoring stream split by the pair type of call k (from the rollout files' `call_executed`; the feature
rows do not carry it): `exec->mon` = TCE_k compares the tail of the executed chunk (call k-1) with the head of the
monitoring chunk (call k); `mon->exec` = tail of the monitoring chunk (call k-1) vs head of the next executed chunk
(call k). Per episode the mean of TCE_k over the calls of that pair type (inside the window), median over
successes; r per pair type from disagreement.csv. Arm B has one pair type (every call executed: exec->exec).
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an import sources  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def pair_types(e, s):
    """Pair type of every call k >= 1 from the rollout file, or None when the source has no call_executed."""
    src = Path(e["source"])
    src = src if src.is_absolute() else C.RUN / src
    with np.load(sources.npz_path(src, e["key"]), allow_pickle=False) as z:
        if "call_executed" not in z.files:
            return None
        ex = np.asarray(z["call_executed"], bool)
        ct = np.asarray(z["call_t"])
    assert len(ex) == len(e["raw"]), (e["key"], len(ex), len(e["raw"]))
    assert np.array_equal(ct, np.arange(len(ct)) * s), e["key"]
    return np.array([None] + ["exec->mon" if ex[k - 1] and not ex[k] else "mon->exec" if (not ex[k - 1]) and ex[k]
                              else "exec->exec" if ex[k - 1] and ex[k] else "mon->mon" for k in range(1, len(ex))],
                    dtype=object)


def episode_stats(stem):
    tag = f"{stem}_env7"
    m = C.load_feature_meta(tag)
    s = int(m["s"])
    eps = load_cohort(tag)
    tmax = {}
    for e in eps:
        tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
    rows, monitor = [], int(m.get("monitor_stride", 0) or 0) > 0
    for e in eps:
        if e["label"] != 0:
            continue
        L = e["length"]
        cut = {"whole": L, "early": min(L, max(1, math.ceil(0.25 * tmax[e["task_id"]])))}
        pt = pair_types(e, s) if monitor else None
        for win, c in cut.items():
            tce = e["raw"][1:c, 1].astype(float)
            r = dict(key=e["key"], task=e["task_id"], window=win, tce=float(tce.mean()) if len(tce) else np.nan,
                     acm=float(e["raw"][:c, 0].astype(float).mean()))
            if pt is not None:
                for p in ["exec->mon", "mon->exec"]:
                    sel = pt[1:c] == p
                    r[f"tce_{p}"] = float(tce[sel].mean()) if sel.any() else np.nan
            rows.append(r)
    return tag, m, pd.DataFrame(rows)


def check_against_signals(tag, D):
    S = pd.read_csv(C.RES / tag / "signals.csv")
    S = S[S.cohort == "all"]        # multi-seed sets also carry `seed0` cohort rows
    for sig in ["tce", "acm"]:
        whole = S[(S.section == "ratio") & (S.signal == f"episode_mean_{sig}") & (S.task == "ALL")].median_succ
        early = S[(S.section == "direction") & (S.signal == sig) & (S.task == "ALL") & (S.window == "early")].median_succ
        for win, ref in [("whole", whole), ("early", early)]:
            assert len(ref) == 1, (tag, sig, win)
            v = float(np.nanmedian(D[D.window == win][sig]))
            assert abs(v - float(ref.iloc[0])) <= 1e-6 * max(1.0, abs(float(ref.iloc[0]))), (tag, sig, win, v, ref.iloc[0])


def r_of(stem, pair="all"):
    D = pd.read_csv(C.RES / stem / "disagreement.csv")
    v = D[(D.outcome == "success") & (D.measure == "r_full") & (D.space == "env7") & (D.pair == pair)]
    return (float(v["median"].iloc[0]), int(v.n_episodes.iloc[0])) if len(v) else (np.nan, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stems", nargs="*", default=["c3A", "c3B"])
    ap.add_argument("--out-dir")
    ap.add_argument("--quiet", action="store_true", help="print no values (tests on partial registered data)")
    a = ap.parse_args()
    sa, sb = a.stems
    ta, ma, DA = episode_stats(sa)
    tb, mb, DB = episode_stats(sb)
    check_against_signals(ta, DA)
    check_against_signals(tb, DB)
    rows = []
    for sig in ["tce", "acm"]:
        for win in ["whole", "early"]:
            va, vb = DA[DA.window == win][sig], DB[DB.window == win][sig]
            A, B = float(np.nanmedian(va)), float(np.nanmedian(vb))
            rows.append(dict(quantity=f"episode-mean {sig.upper()}", window=win, pair="all", value_a=A, value_b=B,
                             ratio_a_over_b=A / B if B else np.nan, n_succ_a=int(va.notna().sum()),
                             n_succ_b=int(vb.notna().sum())))
    (ra, na), (rb, nb) = r_of(sa), r_of(sb)
    rows.append(dict(quantity="r = sqrt(TCE)/ACM (r_full env7, Table 6)", window="whole", pair="all", value_a=ra,
                     value_b=rb, ratio_a_over_b=ra / rb if rb else np.nan, n_succ_a=na, n_succ_b=nb))
    split = [c for c in DA.columns if c.startswith("tce_")]
    if split:
        for p in ["exec->mon", "mon->exec"]:
            for win in ["whole", "early"]:
                va = DA[DA.window == win][f"tce_{p}"]
                B = float(np.nanmedian(DB[DB.window == win]["tce"]))
                A = float(np.nanmedian(va)) if va.notna().any() else np.nan
                rows.append(dict(quantity="episode-mean TCE", window=win, pair=f"arm A {p} vs arm B all",
                                 value_a=A, value_b=B, ratio_a_over_b=A / B if B else np.nan,
                                 n_succ_a=int(va.notna().sum()), n_succ_b=int(DB[DB.window == win]["tce"].notna().sum())))
            rp, npp = r_of(sa, p)
            rows.append(dict(quantity="r = sqrt(TCE)/ACM (r_full env7, Table 6)", window="whole",
                             pair=f"arm A {p} vs arm B all", value_a=rp, value_b=rb,
                             ratio_a_over_b=rp / rb if rb else np.nan, n_succ_a=npp, n_succ_b=nb))
    R = pd.DataFrame(rows)
    R.insert(0, "set_b", tb)
    R.insert(0, "set_a", ta)
    R["status_a"], R["status_b"] = C.status_label(ma), C.status_label(mb)
    out = Path(a.out_dir) if a.out_dir else C.RES / sa
    out.mkdir(parents=True, exist_ok=True)
    R.to_csv(out / f"vs_{sb}_stream.csv", index=False, float_format="%.10g")
    f = lambda v: "n/a" if not np.isfinite(v) else f"{v:.4g}"  # noqa: E731
    L = [f"# Feature statistics, successful episodes: {ta} ({C.status_label(ma)}) vs {tb} ({C.status_label(mb)})", "",
         "Per episode the mean of the signal over the window (TCE over calls k >= 1, ACM over all calls; `early` = "
         "first min(L, ceil(0.25 x longest episode of the task)) calls), median over successful episodes; r from "
         "Table 6 (disagreement.csv, whole episode). Values equal the arms' signals.csv (asserted). "
         + ("Arm-A pair types from the rollout files' call_executed: exec->mon = executed-chunk tail vs monitoring-"
            "chunk head, mon->exec = monitoring-chunk tail vs next executed-chunk head. " if split else
            "No pair-type split (the A set has no monitoring stream). ")
         + f"Generated by `scripts/wm_an_stream_compare.py {sa} {sb}`.", "",
         "| quantity | window | pair | A | B | A / B | successes A | successes B |", "|---|---|---|---|---|---|---|---|"]
    for r in R.itertuples():
        L.append(f"| {r.quantity} | {r.window} | {r.pair} | {f(r.value_a)} | {f(r.value_b)} | {f(r.ratio_a_over_b)} | "
                 f"{r.n_succ_a} | {r.n_succ_b} |")
    (out / f"vs_{sb}_stream.md").write_text("\n".join(L) + "\n")
    if a.quiet:
        print(f"wrote {out}/vs_{sb}_stream.{{csv,md}}: {len(R)} rows, columns {list(R.columns)}; "
              f"signals.csv cross-check passed for both arms")
    else:
        print("\n".join(L))


if __name__ == "__main__":
    main()
