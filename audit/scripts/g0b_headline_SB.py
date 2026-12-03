"""[exp-G0B] Headline numbers that stage S-B makes final (results/rep, SmolVLA LIBERO-10 replicates), before -> after
with both intervals, plus the DR1 checks that can be read from them. Writes results/gpu0_rerun/headline_S-B.md.
  python scripts/g0b_headline_SB.py [--after results] [--before results_before_gpu0_rerun]
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)


def rd(p):
    with open(p) as fh:
        skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
    return pd.read_csv(p, skiprows=skip)


def iv(lo, hi, s=1, d=1):
    return f"[{lo * s:.{d}f}, {hi * s:.{d}f}]"


def sets(root):
    e = rd(root / "rep/episodes.csv")
    E = e[e.in_E == 1]
    g = E.groupby("group").agg(n=("fail", "size"), k=("fail", "sum"))
    return dict(episodes=len(E), failures=int(E.fail.sum()), scenes=len(g), never=int((g.k == 0).sum()),
                always=int((g.k == g.n).sum()), mixed=int(((g.k > 0) & (g.k < g.n)).sum()),
                fail_c1=int(e[(e.campaign == 1)].fail.sum()), n_c1=int((e.campaign == 1).sum()),
                fail_c2=int(e[(e.campaign == 2)].fail.sum()), n_c2=int((e.campaign == 2).sum()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(RUN / "results"))
    ap.add_argument("--before", default=str(RUN / "results_before_gpu0_rerun"))
    a = ap.parse_args()
    A, B = Path(a.after), Path(a.before)
    rows, dr1 = [], []

    def row(name, fb, fa, drp, changed=None):
        rows.append(f"| {name} | {fb} | {fa} | {'**yes**' if changed else 'no'} |")

    # B3: pooled pairwise ICC of the exact replicates
    ib, ia = [rd(x / "rep/A1_icc.csv") for x in (B, A)]
    pb, pa = [x[x.task == "pooled"].iloc[0] for x in (ib, ia)]
    f = lambda r: f"{r.icc_pair:.3f} {iv(r.icc_pair_init_lo, r.icc_pair_init_hi, 1, 3)} [task {iv(r.icc_pair_task_lo, r.icc_pair_task_hi, 1, 3)}] ({int(r.n_inits)} scenes, {int(r.n_episodes)} eps, {int(r.n_fail)} fail)"   # noqa: E731
    row("B3 within-scene outcome correlation (pooled pairwise ICC, exact replicates E) [init] [task]", f(pb), f(pa), 2,
        round(pb.icc_pair, 2) != round(pa.icc_pair, 2))
    g3a = 0.45 <= pa.icc_pair <= 0.51
    # B3: replicate reference m = 1..4
    rb, ra = [rd(x / "rep/A2_reference_auroc.csv") for x in (B, A)]
    for m in (1, 2, 3, 4):
        xb, xa = [r[r.score == f"E_m{m}"].iloc[0] for r in (rb, ra)]
        f = lambda r: f"{100 * r.auroc:.1f} {iv(r.init_lo, r.init_hi, 100)} [task {iv(r.task_lo, r.task_hi, 100)}] ({int(r.n_pairs)} pairs)"   # noqa: E731
        row(f"B3 replicate reference, m = {m} other rollouts, AUROC %", f(xb), f(xa), 0,
            round(100 * xb.auroc) != round(100 * xa.auroc))
    # B2: matched pairs STAC-Single q = .25 / .50
    mb, ma = [rd(x / "rep/A4_matched_pairs.csv") for x in (B, A)]
    sel = lambda d, q, det="stac_single": d[(d.detector == det) & (d.window == f"q={q:.2f}") & (d.fail_type == "ALL") & (d.pairs == "E")].iloc[0]   # noqa: E731
    for q in (0.25, 0.50):
        xb, xa = sel(mb, q), sel(ma, q)
        f = lambda r: f"{100 * r.share:.1f} {iv(r.init_lo, r.init_hi, 100)} [task {iv(r.task_lo, r.task_hi, 100)}] ({int(r.n_pairs)} pairs / {int(r.n_inits)} scenes)"   # noqa: E731
        row(f"B2 matched pairs, STAC-Single, q = {q:.2f}, share %", f(xb), f(xa), 1,
            round(100 * xb.share, 1) != round(100 * xa.share, 1))
        if q == 0.25:
            g3b = 58.5 <= 100 * xa.share <= 62.5
    # order of the training-free detectors on matched pairs (DR1 part 3)
    for q in (0.25, 0.50):
        ob = mb[(mb.window == f"q={q:.2f}") & (mb.fail_type == "ALL") & (mb.pairs == "E")].sort_values("share", ascending=False)
        oa = ma[(ma.window == f"q={q:.2f}") & (ma.fail_type == "ALL") & (ma.pairs == "E")].sort_values("share", ascending=False)
        lb, la = list(ob.detector), list(oa.detector)
        flips = [(x, y) for i, x in enumerate(lb) for y in lb[i + 1:] if x in la and y in la and la.index(x) > la.index(y)]
        dr1.append(f"- Order of the detectors on matched pairs, q = {q:.2f} (by share): before {', '.join(f'{d} {100 * s:.1f}' for d, s in zip(ob.detector, ob.share))}; "
                   f"after {', '.join(f'{d} {100 * s:.1f}' for d, s in zip(oa.detector, oa.share))}; reversed pairs: {flips or 'none'}.")
    # set sizes
    sb, sa = sets(B), sets(A)
    for k, lab in [("episodes", "episodes in E (exact replicates)"), ("failures", "failures in E"), ("scenes", "scenes"),
                   ("never", "scenes never failing"), ("mixed", "scenes mixed"), ("always", "scenes always failing"),
                   ("n_c1", "campaign-1 LIBERO-10 episodes (seeds 0, 1)"), ("fail_c1", "campaign-1 LIBERO-10 failures"),
                   ("n_c2", "campaign-2 episodes (seeds 2-5)"), ("fail_c2", "campaign-2 failures")]:
        row(f"set size: {lab}", sb[k], sa[k], 0, sb[k] != sa[k])
    L = ["# Stage S-B: headline numbers made final (SmolVLA LIBERO-10 replicates, results/rep)", "",
         f"before = `{B}`, after = `{A}` (stage S-B, {pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0b_headline_SB.py`). "
         "AUROC / share x100; [init] = bootstrap over scenes within task, [task] = over tasks. 'changed (DR1)' = differs at "
         "the precision printed in the draft (ICC 2 decimals, replicate reference integers, matched pairs 1 decimal, "
         "counts exact).", "",
         "| quantity | before | after | changed (DR1) |", "|---|---|---|---|"] + rows
    L += ["", "## Registered prediction G3 (parts readable after S-B)", "",
          f"- within-scene ICC in 0.45-0.51: after {pa.icc_pair:.3f} -> {'holds' if g3a else '**FAILS**'}",
          f"- STAC-Single matched pairs q = .25 in 58.5-62.5: after {100 * sel(ma, 0.25).share:.1f} -> {'holds' if g3b else '**FAILS**'}",
          "- same-task minus within-scene AUROC of STAC-Single (rep_decomp) and the verdicts Q4-Q21, Q23, Q25, Q26: not "
          "readable before stage S-C2 (rep_decomp) and the verdict re-examination.", "",
          "## Other DR1 checks on results/rep", ""] + dr1
    out = RUN / "results/gpu0_rerun/headline_S-B.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
