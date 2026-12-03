"""[exp-V3] C2: like-for-like decision comparison over ALL FIVE attempts of every LIBERO-10 scene.

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_decision.py

Inputs and operating points = results/rep_decision (scripts/rep_decision.py, imported unchanged): same episodes (set E,
seeds 0, 2, 3, 4, 5 of the 500 scenes), same audit seen folds, same train / val parts (DECISION episodes = seeds 3-5 of
the part's scenes), same grids, same per-fold validation selection at the 10 % and 5 % budgets, same thresholds
(calibrated on val decision episodes). Nothing is re-selected here. Selection is re-run with the imported code and must
reproduce results/rep_decision/main.csv (test saved / lost of R1, R1b, R3, R4, per-fold mode) exactly.

Attempts of a test scene, in time order: 1 = seed 0, 2 = seed 2, 3-5 = seeds 3, 4, 5.
  (i)  MONITOR on all five attempts: the selected R1b (task gate + STAC-Single OR timer) or R1 (STAC-Single alone)
       parameters of the scene's test fold, applied to every attempt (the task gate refuses all five attempts of a
       gated task).
  (ii) HISTORY RULE: attempts 1-2 run under the same monitor as in (i); attempts 3-5 under the selected R3 parameters
       (replicate gate on the two earlier outcomes, then task gate + STAC-Single OR timer). Extra row: attempts 3-5
       under R4 (per-history-count STAC threshold OR timer).
       How the two history attempts are charged: they are executed under the monitor exactly as in (i); a history
       failure the monitor stops early saves its remaining time, a history success the monitor stops counts as a lost
       success; both enter the denominators. History outcome k for the gate of attempts 3-5:
         (ii-a) k = true outcomes of attempts 1-2 (= rep_decision's k; assumes the outcome of an attempt stopped by
                the monitor is known: optimistic);
         (ii-b) k = attempts 1-2 that did NOT end in an observed success (failed, or stopped by the monitor; a stopped
                success counts as a failure; deployable).
       R3 / R4 thresholds stay those selected and calibrated with the true k on val (only the test-time gate input
       changes in ii-b).
Metrics over all attempts of the 500 test scenes (2,500 episodes; each scene is a test scene exactly once):
  failing time saved % = sum over failures of (L - min(a, L)) / sum over failures of L (L = policy calls; a = abort
  call, 0 = refused); successes lost % = successes with a <= L / successes (v1 / v2 definitions).
Intervals: rep_analysis bootstrap (2,000; scenes within task [init]; tasks [task]); differences (ii) - (i) paired on
common resamples.
"""
from __future__ import annotations

import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import rep_common as RC  # noqa: E402
import rep_decision as RD  # noqa: E402
import opv_analysis2 as V2  # noqa: E402
from opv_analysis import INF, counts  # noqa: E402

ALL_SEEDS = [0, 2, 3, 4, 5]
BUDGETS = [0.10, 0.05]


def main():
    t0 = time.time()
    assert V2.selftest_loo()
    D, EP, _ = RD.load_all(RC.N_BOOT, False)
    meta, parts_c1 = RD.read_folds()
    scp = RD.scene_parts(meta, parts_c1)
    by_scene = defaultdict(dict)
    for u, e in EP.items():
        if e["in_E"] and e["seed"] in ALL_SEEDS:
            by_scene[(e["task"], e["init"])][e["seed"]] = u
    assert len(by_scene) == 500 and all(sorted(v) == ALL_SEEDS for v in by_scene.values())
    for sc, d in by_scene.items():
        gi = D.gix[sc]
        ys = {s: EP[d[s]]["y"] for s in d}
        k = ys[0] + ys[2]
        for s in ALL_SEEDS:
            EP[d[s]]["scene"] = gi
            if s in RD.DEC_SEEDS:
                EP[d[s]]["k"] = k
                EP[d[s]]["k5"] = sum(ys.values()) - ys[s]
    parts = {f: {g: [by_scene[sc][s] for sc in sorted(scp[f][g]) for s in RD.DEC_SEEDS] for g in ["train", "val", "test"]}
             for f in RD.FOLDS}
    S = RD.DecSetting("dec", parts, EP, ["stac"])
    # ------------------------------------------------ selection exactly as rep_decision (per-fold mode)
    FAMS = [("R1", "R1", "stac"), ("R1b", "R1b", "stac"), ("R3", "R3", "stac")]
    SEL = {}
    for name, kind, det in FAMS:
        EV = RD.eval_family(S, RD.v2_family(S, name, det, kind))
        rows_pf = {f: [RD.v2_row(S, x, f, f) for x in EV] for f in S.folds}
        for f in S.folds:
            for i, r in enumerate(rows_pf[f]):
                r["_i"] = i
        for B in BUDGETS:
            ch = {}
            for f in S.folds:
                sel = V2.select2(rows_pf[f], B, "val_loo")[(f, name, "det")]
                ch[f] = None if sel is None else EV[sel["_i"]]["spec"]
            SEL[(name, B)] = dict(kind="v2", chosen=ch)
    HT = {(f, s): S.hist_table("stac", "k", 3, f, s) for f in S.folds for s in RD.SPL}
    for B in BUDGETS:
        SEL[("R4", B)] = dict(kind="hist", chosen={f: RD.select_hist(HT[(f, "val_loo")], B)[0] for f in S.folds})
    print(f"selection done ({time.time() - t0:.0f} s)", flush=True)

    # ------------------------------------------------ setting whose test parts hold ALL FIVE attempts
    parts5 = {f: {"train": parts[f]["train"], "val": parts[f]["val"],
                  "test": [by_scene[sc][s] for sc in sorted(scp[f]["test"]) for s in ALL_SEEDS]} for f in RD.FOLDS}
    S5 = RD.DecSetting("all5", parts5, EP, ["stac"])

    def ab(Sx, name, B, f, ktest=None):
        sel = SEL[(name, B)]
        ch = sel["chosen"][f]
        tg = Sx.tg(f, "test")
        if ktest is not None:
            tg["k"] = ktest
        if ch is None:
            return np.full(len(tg["ids"]), INF)
        if sel["kind"] == "v2":
            return Sx.aborts(ch, f, "test")
        return Sx.hist_aborts("stac", "k", 3, ch[0], ch[1], f, "test")

    # reproduction vs results/rep_decision/main.csv
    ref = {(r["rule"], float(r["budget"])): r for r in pd.read_csv(RC.RUN / "results/rep_decision/main.csv").to_dict("records")
           if r["mode"] == "perfold"}
    repro = []
    for (name, B) in SEL:
        tot = {}
        for f in S.folds:
            tg = S.tg(f, "test")
            c = counts(ab(S, name, B, f), tg["y"], tg["L"])
            for kk, v in c.items():
                tot[kk] = tot.get(kk, 0) + v
        r = ref[(name, B)]
        ok = all(abs(tot[kk] - float(r["test_" + kk])) < 1e-9 for kk in ["n_succ", "n_succ_lost", "n_fail", "fail_time_total",
                                                                       "fail_time_saved"])
        repro.append(dict(rule=name, budget=B, saved=100 * tot["fail_time_saved"] / tot["fail_time_total"],
                          lost=100 * tot["n_succ_lost"] / tot["n_succ"], ref_saved=100 * float(r["eval_saved"]),
                          ref_lost=100 * float(r["eval_lost"]), exact=ok))
    assert all(x["exact"] for x in repro), repro

    # ------------------------------------------------ per-episode abort arrays over all five attempts
    G = len(D.inits)
    rec = []
    consist = dict(n=0, bad=0)
    for f in S5.folds:
        tg5 = S5.tg(f, "test")
        ids = tg5["ids"]
        seed = np.array([EP[u]["seed"] for u in ids])
        y = tg5["y"]
        L = tg5["L"]
        scene = np.array([EP[u]["scene"] for u in ids])
        ktrue = np.array([EP[u].get("k", -1) for u in ids])
        A = {}
        for B in BUDGETS:
            for mon in ("R1b", "R1"):
                A[(mon, B)] = ab(S5, mon, B, f)
            for rule in ("R3", "R4"):
                A[(rule, B, "a")] = ab(S5, rule, B, f, ktest=ktrue.copy())
            # consistency: decision-episode rows equal the rep_decision setting's arrays (same order of scenes)
            tg = S.tg(f, "test")
            dec_idx = np.flatnonzero(np.isin(seed, RD.DEC_SEEDS))
            assert [ids[i] for i in dec_idx] == list(tg["ids"])
            for nm in ("R1b", "R1", "R3", "R4"):
                key = (nm, B) if nm in ("R1b", "R1") else (nm, B, "a")
                consist["n"] += 1
                if not np.array_equal(A[key][dec_idx], ab(S, nm, B, f)):
                    consist["bad"] += 1
        for i, u in enumerate(ids):
            rec.append(dict(fold=f, uid=u, seed=int(seed[i]), y=int(y[i]), L=float(L[i]), scene=int(scene[i]),
                            k=int(ktrue[i]), **{"a_" + "_".join(str(x) for x in kk): float(v[i]) for kk, v in A.items()}))
    E = pd.DataFrame(rec)
    assert len(E) == 2500 and E.scene.nunique() == 500
    # observed-history k (ii-b) per scene and monitor/budget: attempts 1-2 not ending in an observed success
    for B in BUDGETS:
        for mon in ("R1b", "R1"):
            a = E[f"a_{mon}_{B}"]
            nonsucc = ((E.y == 1) | (a <= E.L)).astype(int)
            kobs = nonsucc.where(E.seed.isin([0, 2]), 0).groupby(E.scene).transform("sum")
            E[f"kobs_{mon}_{B}"] = kobs
    # R3 / R4 with k_obs: recompute per fold with the test k replaced
    for B in BUDGETS:
        for mon in ("R1b", "R1"):
            for rule in ("R3", "R4"):
                col = np.full(len(E), np.nan)
                for f in S5.folds:
                    tg5 = S5.tg(f, "test")
                    m = (E.fold == f).to_numpy()
                    sub = E[m]
                    assert list(sub.uid) == list(tg5["ids"])
                    kt = np.where(sub.seed.isin(RD.DEC_SEEDS), sub[f"kobs_{mon}_{B}"], -1)
                    col[m] = ab(S5, rule, B, f, ktest=kt)
                E[f"a_{rule}_{B}_b_{mon}"] = col
    # restore true k in S5 (not used further)
    # ------------------------------------------------ metrics
    y = E.y.to_numpy()
    L = E.L.to_numpy()
    sc = E.scene.to_numpy()
    hist = E.seed.isin([0, 2]).to_numpy()

    def per_scene(a, mask=None):
        m = np.ones(len(a), bool) if mask is None else mask
        lost = np.bincount(sc[m], weights=((a[m] <= L[m]) & (y[m] == 0)).astype(float), minlength=G)
        nsucc = np.bincount(sc[m], weights=(y[m] == 0).astype(float), minlength=G)
        saved = np.bincount(sc[m], weights=np.where(y[m] == 1, L[m] - np.minimum(a[m], L[m]), 0.0), minlength=G)
        ftot = np.bincount(sc[m], weights=np.where(y[m] == 1, L[m], 0.0), minlength=G)
        return dict(saved=saved, ftot=ftot, lost=lost, nsucc=nsucc)

    def combo(B, mon, rule, var):
        a = E[f"a_{mon}_{B}"].to_numpy().copy()
        if rule is not None:
            col = f"a_{rule}_{B}_a" if var == "a" else f"a_{rule}_{B}_b_{mon}"
            a[~hist] = E[col].to_numpy()[~hist]
        return a

    rows, out, drows = [], [], []
    for B in BUDGETS:
        for mon in ("R1b", "R1"):
            base = combo(B, mon, None, None)
            P0 = per_scene(base)
            r0 = (CC.boot_ratio(D, P0["saved"], P0["ftot"]), CC.boot_ratio(D, P0["lost"], P0["nsucc"]))
            variants = [("(i) monitor on all 5", None, None)] + [(f"(ii-{v}) {mon} on 1-2, {rule} on 3-5", rule, v)
                                                                for rule in ("R3", "R4") for v in ("a", "b")]
            for lab, rule, var in variants:
                a = combo(B, mon, rule, var)
                P = per_scene(a)
                sv = CC.boot_ratio(D, P["saved"], P["ftot"])
                ls = CC.boot_ratio(D, P["lost"], P["nsucc"])
                Ph = per_scene(a, hist)
                Pd = per_scene(a, ~hist)
                rows.append([f"{int(100 * B)} %", mon, lab, f"{CC.f1(sv[0])} {CC.fci(sv[1])}", f"{CC.f1(ls[0])} {CC.fci(ls[1])}",
                             f"{CC.f1(Ph['saved'].sum() / Ph['ftot'].sum())} / {CC.f1(Ph['lost'].sum() / Ph['nsucc'].sum())}",
                             f"{CC.f1(Pd['saved'].sum() / Pd['ftot'].sum())} / {CC.f1(Pd['lost'].sum() / Pd['nsucc'].sum())}",
                             f"{int(P['nsucc'].sum())} / {int(round(P['ftot'].sum() / 50))}"])
                o = dict(budget=B, monitor=mon, variant=lab, rule_3_5=rule or mon, k_input=var or "-",
                         saved=sv[0], saved_init_lo=sv[1][0], saved_init_hi=sv[1][1], saved_task_lo=sv[2][0], saved_task_hi=sv[2][1],
                         lost=ls[0], lost_init_lo=ls[1][0], lost_init_hi=ls[1][1], lost_task_lo=ls[2][0], lost_task_hi=ls[2][1],
                         saved_attempts12=Ph["saved"].sum() / Ph["ftot"].sum(), lost_attempts12=Ph["lost"].sum() / Ph["nsucc"].sum(),
                         saved_attempts345=Pd["saved"].sum() / Pd["ftot"].sum(), lost_attempts345=Pd["lost"].sum() / Pd["nsucc"].sum(),
                         n_succ=int(P["nsucc"].sum()), fail_time_total=P["ftot"].sum())
                if rule is not None:
                    ds = CC.boot_ratio_diff(D, P["saved"], P["ftot"], P0["saved"], P0["ftot"])
                    dl = CC.boot_ratio_diff(D, P["lost"], P["nsucc"], P0["lost"], P0["nsucc"])
                    o.update(d_saved=ds[0], d_saved_init_lo=ds[1][0], d_saved_init_hi=ds[1][1], d_saved_task_lo=ds[2][0],
                             d_saved_task_hi=ds[2][1], d_lost=dl[0], d_lost_init_lo=dl[1][0], d_lost_init_hi=dl[1][1],
                             d_lost_task_lo=dl[2][0], d_lost_task_hi=dl[2][1])
                    drows.append([f"{int(100 * B)} %", mon, lab.split(") ")[0] + ")", rule,
                                  f"{CC.f1(ds[0], signed=True)} {CC.fci(ds[1], signed=True)} {CC.fci(ds[2], signed=True)}",
                                  f"{CC.f1(dl[0], signed=True)} {CC.fci(dl[1], signed=True)} {CC.fci(dl[2], signed=True)}"])
                out.append(o)
    CC.write_csv(pd.DataFrame(out), "C2_all_five_attempts")
    # history k_obs vs k
    kchk = {}
    for B in BUDGETS:
        for mon in ("R1b", "R1"):
            d = E[E.seed == 3]
            kchk[f"{mon}_{int(100 * B)}"] = int((d[f"kobs_{mon}_{B}"] != d.k).sum())
    # charged reference from rep_decision
    chg = [[f"{int(100 * B)} %", n, f"{100 * float(ref[(n, B)]['charged_saved']):.1f}", f"{100 * float(ref[(n, B)]['charged_lost']):.1f}",
            f"{100 * float(ref[(n, B)]['eval_saved']):.1f}", f"{100 * float(ref[(n, B)]['eval_lost']):.1f}"]
           for B in BUDGETS for n in ("R1", "R1b", "R3", "R4")]
    md = ["## C2. Like-for-like decision comparison over all five attempts of a scene\n",
          "Inputs, folds, grids, per-fold validation selection and thresholds of results/rep_decision (imported "
          "unchanged from scripts/rep_decision.py; nothing re-selected). Attempts in time order: 1 = seed 0, 2 = seed 2, "
          "3-5 = seeds 3, 4, 5; all 2,500 attempts of the 500 test scenes (each scene is a test scene once). "
          "(i) the monitor (R1b = task gate + STAC-Single OR timer; R1 = STAC-Single alone) on all five attempts. "
          "(ii) the same monitor on attempts 1-2, then on attempts 3-5 the selected R3 (replicate gate on the two "
          "earlier outcomes, then task gate + STAC-Single OR timer) or, extra row, R4 (per-history-count STAC threshold "
          "OR timer). **Charging of the two history attempts:** they are executed under the monitor exactly as in (i): "
          "a history failure stopped by the monitor saves its remaining time, a history success stopped by the "
          "monitor is a lost success, and both are in the denominators. History count used by the gate of attempts 3-5: "
          "(ii-a) true outcomes of attempts 1-2 (rep_decision's k; optimistic when the monitor stopped a history "
          "attempt, whose outcome would then be unknown); (ii-b) observed non-successes of attempts 1-2 (failed or "
          "stopped; deployable). Thresholds of R3 / R4 are those calibrated with the true k. Metrics: failing time "
          "saved % = sum over failures of (L - min(a, L)) / sum of L; successes lost % = successes with a <= L / "
          "successes. Intervals: 95 % bootstrap over scenes within task [init] (and over tasks [task] in the "
          "differences / csv). Script scripts/review_controls_decision.py.\n",
          "**Reproduction.** Re-running rep_decision's selection with its own code gives exactly its per-fold test "
          "counts: " + "; ".join(f"{x['rule']} {int(100 * x['budget'])} %: {x['saved']:.1f} / {x['lost']:.1f} (main.csv "
                                   f"{x['ref_saved']:.1f} / {x['ref_lost']:.1f})" for x in repro) +
          f". Abort arrays of the decision attempts in the five-attempt setting equal those of the rep_decision setting "
          f"in {consist['n'] - consist['bad']} of {consist['n']} (fold x rule x budget) checks. Scenes whose observed "
          f"history count differs from the true one (ii-b vs ii-a): " + ", ".join(f"{k}: {v}" for k, v in kchk.items()) + ".\n",
          "\n**All five attempts** (point [init]); last columns: attempts 1-2 only and 3-5 only (saved / lost %), and "
          "successes / failures over all five attempts.\n",
          CC.table(rows, ["budget", "monitor", "rule", "failing time saved %", "successes lost %",
                          "attempts 1-2: saved / lost", "attempts 3-5: saved / lost", "successes / failures"]),
          "\n**Difference (ii) - (i)**, percentage points, point [init] [task] (paired):\n",
          CC.table(drows, ["budget", "monitor", "variant", "rule on 3-5", "Δ failing time saved", "Δ successes lost"]),
          "\nFor comparison, rep_decision's charged rows (history attempts executed but NEVER stopped, monitor rules "
          "charged with history attempts they do not need) and evaluated rows (decision attempts only), saved / lost %:\n",
          CC.table(chg, ["budget", "rule", "charged saved", "charged lost", "evaluated saved", "evaluated lost"])]
    CC.write_fragment("C2", "\n".join(md))
    CC.jdump(dict(repro=repro, consist=consist, kobs_vs_k=kchk), "C2_checks")
    print(f"C2 done in {time.time() - t0:.0f} s; consistency {consist}; kobs != k {kchk}")


if __name__ == "__main__":
    main()
