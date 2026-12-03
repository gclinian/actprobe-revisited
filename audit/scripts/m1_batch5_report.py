"""[exp-M1] Report of the development screen batch 5 (prediction Q44; protocol v3; not on test).

Reads stored out-of-fold development scores (scratch/m1/v3_scores/<variant>/<B>.pkl from scripts/m1_screen_v3.py
--store-scores; v1 = stack_shrunk from scratch/m0/v3_scores/stack_shrunk, same protocol, same cache, same units) and
the panel task statistics of the decision value (results/method/m1_screen_v3/<variant>/taskstats.json;
results/method/screen_v3/stack_shrunk/taskstats.json). All AUROCs recomputed here from the scores with the panel's
own functions (src/method/panel_v2.auroc: pairs inside one inner held-out part; at-risk, within task, q .25):
  same-task AUROC q .25 of the EVIDENCE (index 1) and of the COMPOSED pooled score (index 0);
  paper metric (pooled / all / q .25) of the composed score -- task x task concordance matrices
  (scripts/m_ablation_report.paper_mats), re-weighted per draw;
  decision value at 10 % (panel rule gate + timer + alarm on the evidence) -- per-task saved / total.
Intervals: paired task-level bootstrap with the panel's seeded per-setting task draws (2,000; the same draws for
every row, as m_ablation_report.py); means over settings combine the settings' draws per draw index.
Usage: python -B scripts/m1_batch5_report.py --commit HASH
Out:   results/method/m1_batch5.md, results/method/m1_batch5.csv
"""
import argparse
import csv
import json
import os
import pickle
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

from method import data_v3 as DV  # noqa: E402

DV.enter_screening_mode()
from method import panel_v2 as P  # noqa: E402

P.D = DV
import m_ablation_report as AR  # noqa: E402  (paper_mats; its module level only sets the same screening mode)

SC1 = RUN / "scratch/m1/v3_scores"
SC0 = RUN / "scratch/m0/v3_scores"
TS1 = RUN / "results/method/m1_screen_v3"
TS0 = RUN / "results/method/screen_v3"
PI05 = ["pi05_robocasa", "pi05_robocasa_multistage"]
SRC = {"ref_stac": (SC1, TS1), "m1_lv2_noclock": (SC1, TS1), "m1_lv2_clock": (SC1, TS1), "m1_hs_pca_gbt": (SC1, TS1),
       "m1_lv2_hs_noclock": (SC1, TS1), "stack_shrunk": (SC0, TS0)}


def load(v, b):
    p = SRC[v][0] / v / f"{b}.pkl"
    if not p.exists():
        return None
    with open(p, "rb") as f:
        st = pickle.load(f)
    return {prot: {k: {i: (np.asarray(s, float), np.asarray(e, float)) for i, (s, e) in d.items()} for k, d in st[prot].items()}
            for prot in st}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    draws, ev_identical = {}, {}
    for b in DV.SETTINGS:
        tasks = sorted({e["task_id"] for e in DV.cache(b)["episodes"].values()})
        dr = P._draws(b, tasks)
        W = np.vstack([np.ones(len(tasks)), np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(P.N_BOOT)])]).astype(float)
        for v in SRC:
            st = load(v, b)
            if st is None:
                continue
            tsp = SRC[v][1] / v / "taskstats.json"
            tsj = json.loads(tsp.read_text()).get(b, {}) if tsp.exists() else {}
            for prot in DV.PROTOCOLS:
                po = st[prot]
                for which, nm in ((1, "run25"), (0, "run25_composed")):
                    tr = P.auroc(b, prot, po, which)["task_run25"]
                    Uv = np.array([tr.get(t, [0, 0])[0] for t in tasks])
                    Pv = np.array([tr.get(t, [0, 0])[1] for t in tasks])
                    with np.errstate(invalid="ignore", divide="ignore"):
                        draws[(v, b, prot, nm)] = 100 * (W @ Uv) / (W @ Pv)
                U, Pm = AR.paper_mats(b, prot, po, tasks)
                with np.errstate(invalid="ignore", divide="ignore"):
                    draws[(v, b, prot, "paper")] = 100 * np.einsum("di,ij,dj->d", W, U, W) / np.einsum("di,ij,dj->d", W, Pm, W)
                td = tsj.get(prot, {}).get("task_dec10")
                if td is not None:
                    Sv = np.array([td.get(t, [0, 0, 0, 0])[0] for t in tasks])
                    Fv = np.array([td.get(t, [0, 0, 0, 0])[1] for t in tasks])
                    with np.errstate(invalid="ignore", divide="ignore"):
                        draws[(v, b, prot, "dec10")] = 100 * (W @ Sv) / (W @ Fv)
        # the clock must not change the evidence: max |difference| of the evidence arrays
        s1, s2 = load("m1_lv2_noclock", b), load("m1_lv2_clock", b)
        if s1 is not None and s2 is not None:
            ev_identical[b] = max(float(np.max(np.abs(s1[p][k][i][1] - s2[p][k][i][1]))) for p in s1 for k in s1[p] for i in s1[p][k])

    rows = []

    def diff(v, ref, cells, m):
        if not all((v, b, p, m) in draws and (ref, b, p, m) in draws for b, p in cells):
            return None
        d = np.mean([draws[(v, b, p, m)] - draws[(ref, b, p, m)] for b, p in cells], 0)
        lo, hi = P.interval(d[1:])
        return float(d[0]), lo, hi

    def absval(v, cells, m):
        if not all((v, b, p, m) in draws for b, p in cells):
            return None
        return float(np.mean([draws[(v, b, p, m)][0] for b, p in cells]))

    f3 = lambda x: "n/a" if x is None else f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]" + ("" if (x[1] > 0 or x[2] < 0) else " ·")  # noqa: E731
    f1 = lambda x: "n/a" if x is None else f"{x:.1f}"  # noqa: E731
    seen = [(b, "seen") for b in DV.SETTINGS]
    unseen = [(b, "unseen") for b in DV.SETTINGS]
    L = ["# DEVELOPMENT DATA (protocol v3; not on test) — batch 5 of the method round: levels_v2, prediction Q44", "",
         f"Commit {a.commit} (screen launched at 099224e). `scripts/m1_screen_v3.py` (copy of m_screen_v3.py: lock = test episodes "
         "of seen / unseen fold 4, inner 2-fold cross-fitting over the unlocked training episodes of outer folds 0-3) and "
         "`scripts/m1_batch5_report.py`. Values x100 / %. Δ = row − reference, [task 95 %] = paired task-level bootstrap "
         "(2,000 panel draws, the same for every row); `·` = interval includes 0. v1 = `stack_shrunk` (its stored "
         "development scores of commit e4c84ea, same units). Variants: `m1_lv2_noclock` = levels_v2 without the clock, "
         "`m1_lv2_clock` = with the clock (the frozen levels_v2 if (c) excludes the hidden-state member), "
         "`m1_hs_pca_gbt` = hidden-state member alone, `m1_lv2_hs_noclock` = levels_v2 (no clock) + hidden-state member "
         "(pi0.5 settings only). Development fits use the unit's fit part (the 'train + validation' rule of levels_v2 is an "
         "evaluation-time rule: on development data there is no separate validation split).", ""]
    # absolute table
    L += ["## Absolute values (means of the five settings)", "",
          "| variant | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen same-task of composed | seen dec10 | unseen dec10 |",
          "|---|---|---|---|---|---|---|---|"]
    for v in ("ref_stac", "stack_shrunk", "m1_lv2_noclock", "m1_lv2_clock"):
        L.append(f"| {v} | {f1(absval(v, seen, 'run25'))} | {f1(absval(v, unseen, 'run25'))} | {f1(absval(v, seen, 'paper'))} | "
                 f"{f1(absval(v, unseen, 'paper'))} | {f1(absval(v, seen, 'run25_composed'))} | {f1(absval(v, seen, 'dec10'))} | {f1(absval(v, unseen, 'dec10'))} |")
    L.append("")
    # (a)
    L += ["## (a) levels_v2 without the clock against v1 (`stack_shrunk`) and against STAC-Single", "",
          "| comparison | seen same-task q .25 | unseen same-task q .25 | seen paper (composed) | unseen paper (composed) | seen dec10 | unseen dec10 |",
          "|---|---|---|---|---|---|---|"]
    for v, ref in (("m1_lv2_noclock", "stack_shrunk"), ("m1_lv2_noclock", "ref_stac"), ("stack_shrunk", "ref_stac")):
        cs = []
        for cells, m in ((seen, "run25"), (unseen, "run25"), (seen, "paper"), (unseen, "paper"), (seen, "dec10"), (unseen, "dec10")):
            x = diff(v, ref, cells, m)
            cs.append(f3(x))
            if x:
                rows.append(dict(part="a", row=v, reference=ref, cells=cells[0][1] + " mean", metric=m, diff=x[0], lo=x[1], hi=x[2]))
        L.append(f"| {v} − {ref} | " + " | ".join(cs) + " |")
    L += ["", "Per setting (same-task q .25 of the evidence, Δ [task 95 %]):", "",
          "| comparison | " + " | ".join(f"{DV.SHORT[b]} {p}" for p in DV.PROTOCOLS for b in DV.SETTINGS) + " |",
          "|---|" + "---|" * 10]
    for v, ref in (("m1_lv2_noclock", "stack_shrunk"), ("m1_lv2_noclock", "ref_stac")):
        cs = []
        for p in DV.PROTOCOLS:
            for b in DV.SETTINGS:
                x = diff(v, ref, [(b, p)], "run25")
                cs.append(f3(x))
                if x:
                    rows.append(dict(part="a", row=v, reference=ref, cells=f"{b} {p}", metric="run25", diff=x[0], lo=x[1], hi=x[2]))
        L.append(f"| {v} − {ref} | " + " | ".join(cs) + " |")
    L += ["", "Per setting (paper metric of the composed score):", "",
          "| comparison | " + " | ".join(f"{DV.SHORT[b]} {p}" for p in DV.PROTOCOLS for b in DV.SETTINGS) + " |",
          "|---|" + "---|" * 10]
    for v, ref in (("m1_lv2_noclock", "stack_shrunk"), ("m1_lv2_noclock", "ref_stac")):
        cs = []
        for p in DV.PROTOCOLS:
            for b in DV.SETTINGS:
                x = diff(v, ref, [(b, p)], "paper")
                cs.append(f3(x))
                if x:
                    rows.append(dict(part="a", row=v, reference=ref, cells=f"{b} {p}", metric="paper", diff=x[0], lo=x[1], hi=x[2]))
        L.append(f"| {v} − {ref} | " + " | ".join(cs) + " |")
    # (b)
    L += ["", "## (b) the clock term: `m1_lv2_clock` − `m1_lv2_noclock` (same evidence, same seeds)", "",
          "Evidence arrays identical? max |Δ evidence| per setting: " + ", ".join(f"{DV.SHORT[b]} {x:.2g}" for b, x in ev_identical.items())
          + " (so the same-task metric of the evidence, the alarms and the decision rule are unchanged by construction; "
          "the clock enters the pooled score only).", "",
          "| metric | " + " | ".join(f"{DV.SHORT[b]}" for b in DV.SETTINGS) + " | mean |", "|---|" + "---|" * 6]
    for p in DV.PROTOCOLS:
        for m, mt in (("paper", "paper metric (composed)"), ("run25_composed", "same-task q .25 of the composed score"),
                      ("run25", "same-task q .25 of the evidence")):
            cs = []
            for b in DV.SETTINGS:
                x = diff("m1_lv2_clock", "m1_lv2_noclock", [(b, p)], m)
                cs.append(f3(x))
                if x:
                    rows.append(dict(part="b", row="m1_lv2_clock", reference="m1_lv2_noclock", cells=f"{b} {p}", metric=m, diff=x[0], lo=x[1], hi=x[2]))
            x = diff("m1_lv2_clock", "m1_lv2_noclock", [(b, p) for b in DV.SETTINGS], m)
            if x:
                rows.append(dict(part="b", row="m1_lv2_clock", reference="m1_lv2_noclock", cells=f"{p} mean", metric=m, diff=x[0], lo=x[1], hi=x[2]))
            L.append(f"| {p}: {mt} | " + " | ".join(cs) + f" | {f3(x)} |")
    # gamma
    gam = {}
    mp = TS1 / "m1_lv2_clock" / "metrics.json"
    if mp.exists():
        mj = json.loads(mp.read_text())
        for s in mj["settings"]:
            for u, info in s.get("info", {}).items():
                gam.setdefault((s["setting"], u.split("_")[0]), []).append(float(info.get("g", float("nan"))))
    if gam:
        L += ["", "Fitted clock coefficient gamma (per unit of t / m_g, logit scale), median [min, max] over the development units: "
              + "; ".join(f"{DV.SHORT[b]} {p} {np.median(v):.2f} [{np.min(v):.2f}, {np.max(v):.2f}]" for (b, p), v in sorted(gam.items())), ""]
    # (c)
    L += ["", "## (c) hidden-state member on the two pi0.5 settings: `m1_lv2_hs_noclock` − `m1_lv2_noclock` (same-task q .25 of the evidence)", "",
          "Decision rule (journal, fixed before any (c) result): include the member on the two pi0.5 settings iff the lower end of the "
          "task-level interval of the gain, mean over the FOUR pi0.5 cells, is > 0.", "",
          "| cells | Δ same-task q .25 [task 95 %] | Δ paper (composed) | Δ dec10 |", "|---|---|---|---|"]
    groups = [(f"{DV.SHORT[b]} {p}", [(b, p)]) for p in DV.PROTOCOLS for b in PI05] + [
        ("seen mean (2)", [(b, "seen") for b in PI05]), ("unseen mean (2)", [(b, "unseen") for b in PI05]),
        ("FOUR-cell mean (decides)", [(b, p) for b in PI05 for p in DV.PROTOCOLS])]
    dec = None
    for gname, cells in groups:
        x = diff("m1_lv2_hs_noclock", "m1_lv2_noclock", cells, "run25")
        y = diff("m1_lv2_hs_noclock", "m1_lv2_noclock", cells, "paper")
        z = diff("m1_lv2_hs_noclock", "m1_lv2_noclock", cells, "dec10")
        for m, xx in (("run25", x), ("paper", y), ("dec10", z)):
            if xx:
                rows.append(dict(part="c", row="m1_lv2_hs_noclock", reference="m1_lv2_noclock", cells=gname, metric=m, diff=xx[0], lo=xx[1], hi=xx[2]))
        L.append(f"| {gname} | {f3(x)} | {f3(y)} | {f3(z)} |")
        if gname.startswith("FOUR") and x:
            dec = x
    L += ["", "Hidden-state member alone (`m1_hs_pca_gbt`) against STAC-Single, same-task q .25: " + "; ".join(
        f"{g} {f3(diff('m1_hs_pca_gbt', 'ref_stac', c, 'run25'))}" for g, c in groups), ""]
    if dec is not None:
        inc = dec[1] > 0
        L += [f"**Decision (c): {'INCLUDE' if inc else 'do NOT include'} the hidden-state member** — four-cell gain {dec[0]:+.2f} "
              f"[{dec[1]:+.2f}, {dec[2]:+.2f}] (lower end {'>' if inc else '<='} 0).", ""]
    # Q44 dev parts
    xa = diff("m1_lv2_clock", "m1_lv2_noclock", seen, "paper")
    xs = diff("m1_lv2_clock", "m1_lv2_noclock", seen, "run25_composed")
    xe = diff("m1_lv2_clock", "m1_lv2_noclock", seen, "run25")
    xc_s = diff("m1_lv2_noclock", "stack_shrunk", seen, "run25")
    xc_u = diff("m1_lv2_noclock", "stack_shrunk", unseen, "run25")
    L += ["## Q44 development parts laid out as numbers (the lead writes the verdict)", "",
          f"(a) clock term, composed paper metric, seen mean: {f3(xa)} (registered +0.5 to +3); same-task metric: evidence {f3(xe)} "
          f"(identical by construction), composed score {f3(xs)} (registered |change| < 0.3)",
          f"(b) hidden-state member, same-task q .25 on the pi0.5 cells: four-cell {f3(dec)}; per cell "
          + "; ".join(f"{g} {f3(diff('m1_lv2_hs_noclock', 'm1_lv2_noclock', c, 'run25'))}" for g, c in groups[:4])
          + " (registered between -1 and +2 with a task-level interval including 0)",
          f"(c) levels_v2 without the clock − stack_shrunk, development same-task mean: seen {f3(xc_s)}, unseen {f3(xc_u)} (registered within +-1)", ""]
    (RUN / "results/method/m1_batch5.md").write_text("\n".join(L) + "\n")
    with (RUN / "results/method/m1_batch5.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote results/method/m1_batch5.md")


if __name__ == "__main__":
    main()
