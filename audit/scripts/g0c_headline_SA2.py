"""[exp-G0C] Headline number A11 of stage S-A part 2 (run-level evidence models E, step A07, valid tree J6):
composed detector minus ActProbe on the paper metric (pooled score rebuilt) and the false-alarm spread over tasks
(ActProbe vs evidence model, seen / unseen), before -> after with both interval types and a DR1 column.
  python scripts/g0c_headline_SA2.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0b_headline as H  # noqa: E402

SHORT = {"pi0_libero": "π0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "π0.5-S",
         "pi05_robocasa_multistage": "π0.5-L"}


def rd(p):
    with open(p) as fh:
        skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
    return pd.read_csv(p, skiprows=skip)


def zs(lo, hi):
    return "excl0+" if lo > 0 else ("excl0-" if hi < 0 else "incl0")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(RUN / "results"))
    ap.add_argument("--before", default=str(RUN / "results_before_gpu0_rerun"))
    ap.add_argument("--out", default=str(RUN / "results/gpu0_rerun/headline_S-A_part2.md"))
    a = ap.parse_args()
    A, B = Path(a.after), Path(a.before)
    rows, flags, comp = [], [], []

    def row(n, fb, fa, why):
        rows.append(f"| {n} | {fb} | {fa} | {'**yes** (' + '; '.join(why) + ')' if why else 'no'} |")
        if why:
            flags.append(f"{n}: {fb} -> {fa} ({'; '.join(why)})")

    for c in [c for c in json.loads(H.SPEC.read_text())["components"] if c["id"] == "A11"]:
        vb, eb = H.evaluate(B, c); H._cache.clear()
        va, ea = H.evaluate(A, c); H._cache.clear()
        rb, ra = H.rnd(vb, c.get("digits")) or eb, H.rnd(va, c.get("digits")) or ea
        ch = (eb is not None) or (ea is not None) or not H.same_str(rb, ra)
        comp.append(f"| A11 | {c['component']} | {c['before']} | {rb} | {ra} | {'**yes**' if ch else 'no'} | `{c['file']}` |")
        if ch:
            flags.append(f"A11 {c['component']}: {rb} -> {ra}")
    # composed detector - ActProbe, paper metric, seed ensemble, per setting, both intervals
    for det in ("comp_ev_bal2 - full", "comp_ev_res2 - full", "ev_bal10 - full", "comp_ev_bal2 - stac_cumsum"):
        for prot in ("seen", "unseen"):
            bb, aa = [rd(R / "runlevel/bootstrap.csv") for R in (B, A)]
            sel = lambda d: d[(d.protocol == prot) & (d.metric == "PAPER") & (d.seedset == "ens") & (d.kind == "diff") & (d.detector == det)].set_index("benchmark")  # noqa: E731
            sb, sa = sel(bb), sel(aa)
            for bm in sb.index.union(sa.index):
                if bm not in sb.index or bm not in sa.index:
                    row(f"{det}, {prot}, PAPER, {SHORT.get(bm, bm)}", "present" if bm in sb.index else "absent",
                        "present" if bm in sa.index else "absent", ["row on one side only"])
                    continue
                f = lambda r: f"{100 * r.point:+.1f} [{100 * r.ep_lo:+.1f}, {100 * r.ep_hi:+.1f}] [task {100 * r.task_lo:+.1f}, {100 * r.task_hi:+.1f}]"  # noqa: E731
                rb_, ra_ = sb.loc[bm], sa.loc[bm]
                why = []
                if round(100 * rb_.point, 1) != round(100 * ra_.point, 1):
                    why.append("value at printed precision")
                if np.sign(round(100 * rb_.point, 1)) != np.sign(round(100 * ra_.point, 1)):
                    why.append("SIGN / ORDER reverses")
                for t in ("ep", "task"):
                    zb, za = zs(rb_[f"{t}_lo"], rb_[f"{t}_hi"]), zs(ra_[f"{t}_lo"], ra_[f"{t}_hi"])
                    if zb != za:
                        why.append(f"{t} interval {zb} -> {za}")
                row(f"{det}, {prot}, PAPER, {SHORT.get(bm, bm)} (ens) [episode] [task]", f(rb_), f(ra_), why)
    # false-alarm spread per setting
    ab, aa = rd(B / "runlevel/alarms_agg.csv"), rd(A / "runlevel/alarms_agg.csv")
    for prot in ("seen", "unseen"):
        for det in ("full", "ev_bal10"):
            sb = ab[(ab.protocol == prot) & (ab.detector == det)].set_index("benchmark")
            sa = aa[(aa.protocol == prot) & (aa.detector == det)].set_index("benchmark")
            for bm in sb.index:
                vb = sb.loc[bm, "far_sd_mean"]
                va = sa.loc[bm, "far_sd_mean"] if bm in sa.index else np.nan
                row(f"false-alarm spread (sd over tasks, mean over seeds), {det}, {prot}, {SHORT.get(bm, bm)}", f"{vb:.1f}",
                    f"{va:.1f}", [] if round(vb, 1) == round(va, 1) else ["value at printed precision"])
    L = ["# Stage S-A part 2: headline number A11 (run-level evidence models E, step A07, valid tree J6)", "",
         f"before = `{B}`, after = `{A}` ({pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0c_headline_SA2.py`). Points x100; "
         "[episode] = bootstrap over episodes within task, [task] = over tasks (2,000 draws). 'changed (DR1)': differs at "
         "the printed precision; for differences also a sign reversal or an interval moving across zero.", "",
         f"**DR1 flags: {len(flags)}.**", "", "| id | component | draft | before | after | changed (DR1) | file |",
         "|---|---|---|---|---|---|---|"] + comp + ["", "| quantity | before | after | changed (DR1) |", "|---|---|---|---|"] + rows + \
        ["", "## DR1 flags", ""] + [f"- {x}" for x in flags]
    Path(a.out).write_text("\n".join(L) + "\n")
    print(f"wrote {a.out}: {len(comp)} components, {len(rows)} rows, DR1 flags {len(flags)}")


if __name__ == "__main__":
    main()
