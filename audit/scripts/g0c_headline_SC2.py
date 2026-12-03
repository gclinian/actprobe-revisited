"""[exp-G0C] Headline numbers of stage S-C2 (retrained probes on own rollouts, replicate analyses, SmolVLA scene
decomposition with π0 pending), before -> after with both interval types and a DR1 column:
A7 / Table F1, A10 / B1 (scene decomposition), B2, A14 / Tables D4 and D5, B10, and the verdict quantities of the
registered predictions Q4, Q13, Q18, Q19, Q21. Writes results/gpu0_rerun/headline_S-C2.md.
  python scripts/g0c_headline_SC2.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]
DR1 (predictions.tsv): (2) changed = differs at the draft's printed precision (1 decimal for AUROC points unless
stated); (3) a claim changes if an interval of a DIFFERENCE moves between excluding and including zero, the sign of a
difference (= order of the two detectors / conditions) reverses, or a registered verdict flips (section 3)."""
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

IDS = ["A7", "A10", "A14", "B1", "B2", "B10"]
_c = {}


def rd(p):
    p = Path(p)
    if p not in _c:
        with open(p) as fh:
            skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
        _c[p] = pd.read_csv(p, skiprows=skip)
    return _c[p]


def pick(df, flt):
    m = pd.Series(True, index=df.index)
    for k, v in flt.items():
        m &= df[k].isin(v) if isinstance(v, list) else (df[k].astype(str) == str(v))
    return df[m]


def zs(lo, hi):
    if pd.isna(lo) or pd.isna(hi):
        return "n/a"
    return "excl0+" if lo > 0 else ("excl0-" if hi < 0 else "incl0")


class T:
    def __init__(self, A, B):
        self.A, self.B, self.rows, self.flags = A, B, [], []

    def add(self, name, fb, fa, why):
        ch = bool(why)
        self.rows.append(f"| {name} | {fb} | {fa} | {'**yes** (' + '; '.join(why) + ')' if ch else 'no'} |")
        if ch:
            self.flags.append(f"{name}: {fb} -> {fa} ({'; '.join(why)})")

    def sel(self, title, f, flt, val, ivs=(), scale=100.0, d=1, diff=False, label=None, keys=None):
        """one output row per matching row (keys = columns identifying the row on both sides)."""
        try:
            b, a = pick(rd(self.B / f), flt), pick(rd(self.A / f), flt)
        except FileNotFoundError as e:
            self.add(f"{title}", "?", f"file missing: {Path(e.filename).name}", ["missing"])
            return
        keys = keys or [k for k, v in flt.items() if isinstance(v, list)]
        if not keys:
            b, a = b.assign(_k=0), a.assign(_k=0)
            keys = ["_k"]
        m = b.merge(a, on=keys, how="outer", suffixes=("_b", "_a"), indicator=True)
        if len(m) == 0:
            self.add(title, "no row", "no row", ["no row matches"])
        for _, r in m.iterrows():
            nm = title + ("" if keys == ["_k"] else " " + (label(r) if label else " ".join(str(r[k]) for k in keys)))
            if r["_merge"] != "both":
                self.add(nm, "present" if r["_merge"] == "left_only" else "absent",
                         "present" if r["_merge"] == "right_only" else "absent", ["row on one side only"])
                continue

            def fm(s):
                x = r[val + s] * scale
                t = f"{x:+.{d}f}" if diff else f"{x:.{d}f}"
                for nmv, (lo, hi) in ivs:
                    t += f" [{nmv + ' ' if nmv else ''}{r[lo + s] * scale:+.{d}f}, {r[hi + s] * scale:+.{d}f}]" if diff else \
                         f" [{nmv + ' ' if nmv else ''}{r[lo + s] * scale:.{d}f}, {r[hi + s] * scale:.{d}f}]"
                return t
            why = []
            vb, va = r[val + "_b"] * scale, r[val + "_a"] * scale
            if pd.isna(vb) != pd.isna(va) or (not pd.isna(vb) and round(vb, d) != round(va, d)):
                why.append("value at printed precision")
            if diff and not pd.isna(vb) and not pd.isna(va) and np.sign(round(vb, d)) != np.sign(round(va, d)) \
                    and round(vb, d) != 0 and round(va, d) != 0:
                why.append("SIGN / ORDER reverses")
            if diff:
                for nmv, (lo, hi) in ivs:
                    zb, za = zs(r[lo + "_b"], r[hi + "_b"]), zs(r[lo + "_a"], r[hi + "_a"])
                    if zb != za:
                        why.append(f"{nmv or 'interval'} {zb} -> {za}")
            self.add(nm, fm("_b"), fm("_a"), why)

    def val(self, f, flt, col, scale=100.0, root=None):
        d = pick(rd((root or self.A) / f), flt)
        if len(d) != 1:
            raise ValueError(f"{f} {flt}: {len(d)} rows")
        return float(d[col].iloc[0]) * scale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(RUN / "results"))
    ap.add_argument("--before", default=str(RUN / "results_before_gpu0_rerun"))
    ap.add_argument("--out", default=str(RUN / "results/gpu0_rerun/headline_S-C2.md"))
    a = ap.parse_args()
    A, B = Path(a.after), Path(a.before)
    t = T(A, B)
    sec = {}

    def section(name):
        sec[name] = len(t.rows)

    # ---------------------------------------------------------------- 1. spec components
    comp = []
    for c in [c for c in json.loads(H.SPEC.read_text())["components"] if c["id"] in IDS]:
        vb, eb = H.evaluate(B, c); H._cache.clear()
        va, ea = H.evaluate(A, c); H._cache.clear()
        rb, ra = H.rnd(vb, c.get("digits")) or eb, H.rnd(va, c.get("digits")) or ea
        ch = (eb is not None) or (ea is not None) or not H.same_str(rb, ra)
        comp.append(f"| {c['id']} | {c['component'][:95]} | {c['before']} | {rb} | {ra} | {'**yes**' if ch else 'no'} | `{c['file']}` |")
        if ch:
            t.flags.append(f"{c['id']} {c['component'][:80]}: {rb} -> {ra}")

    E = ("episode", ("ep_lo", "ep_hi"))
    TK = ("task", ("task_lo", "task_hi"))
    I_ = ("init", ("init_lo", "init_hi"))
    # ---------------------------------------------------------------- 2. A7 / Table F1
    section("A7 / Table F1 (all 40 tasks; seed means; paper metric = q025 all pooled, same-task = q025 atrisk within)")
    dets = ["task_prior", "lang_only", "full", "feat_only", "safe_mlp", "safe_lstm", "stac_single"]
    for prot in ("seen", "unseen"):
        for (sub, pool, mname) in (("all", "pooled", "paper"), ("atrisk", "within", "same-task")):
            t.sel(f"F1 {prot} {mname}:", "own/audit/metrics_summary.csv",
                  dict(benchmark="all40", protocol=prot, detector=dets, window="q025", subset=sub, pooling=pool), "mean")
    for prot in ("seen", "unseen"):
        for met in ("PAPER", "RUN"):
            t.sel(f"F1 paired {prot} {met} (seed ensemble) [episode] [task]:", "own/audit/bootstrap.csv",
                  dict(benchmark="all40", protocol=prot, metric=met, seedset="ens", kind="diff",
                       detector=["full - stac_single", "full - task_prior", "feat_only - stac_single",
                                 "safe_mlp - stac_single", "safe_lstm - stac_single", "full - feat_only"]),
                  "point", [E, TK], diff=True)
    # A7 seed-mean differences (the abstract's +6.7 / -1.7)
    for prot in ("seen",):
        for (sub, pool, mname) in (("all", "pooled", "pooled"), ("atrisk", "within", "same-task")):
            fl = lambda det: dict(benchmark="all40", protocol=prot, detector=det, window="q025", subset=sub, pooling=pool)  # noqa: E731
            vb = t.val("own/audit/metrics_summary.csv", fl("full"), "mean", root=B) - t.val("own/audit/metrics_summary.csv", fl("stac_single"), "mean", root=B)
            try:
                va = t.val("own/audit/metrics_summary.csv", fl("full"), "mean") - t.val("own/audit/metrics_summary.csv", fl("stac_single"), "mean")
            except Exception as e:  # noqa: BLE001
                va = np.nan; print("A7", e)
            why = [] if round(vb, 1) == round(va, 1) else ["value at printed precision"]
            if not np.isnan(va) and np.sign(round(vb, 1)) != np.sign(round(va, 1)):
                why.append("SIGN reverses")
            t.add(f"A7 ActProbe − STAC-Single, {prot}, {mname}, seed means", f"{vb:+.2f}", f"{va:+.2f}", why)
    # twin pairs (Q13 / Table F twin rows): T1_atrisk at q025, all40
    section("Twin pairs (Q13; Table F twin rows): discordant twins at risk, all40")
    t.sel("twins all40 T1_atrisk:", "own/twins.csv",
          dict(setting="all40", window=["q025", "first_call"], detector=["stac_single", "full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"],
               seed=["det", "mean", "ens"]), "T1_atrisk", keys=["window", "detector", "seed"])
    # ---------------------------------------------------------------- 3. A10 / B1
    section("A10 / B1 scene decomposition (SmolVLA, LIBERO-10), AUROC x100 with [init] [task] intervals")
    dd = ["stac_single", "full", "feat_only", "safe_mlp", "safe_lstm", "lang_only"]
    t.sel("decomp:", "rep_decomp/decomp_smolvla.csv",
          dict(policy="smolvla", detector=dd, stat=["deterministic", "seed_mean"], q=[0.25, 0.5],
               contrast=["a", "b", "c", "d", "e", "g"]), "auroc", [I_, TK], scale=1.0, keys=["detector", "stat", "q", "contrast"])
    t.sel("decomp differences:", "rep_decomp/decomp_smolvla.csv",
          dict(policy="smolvla", detector=dd, stat=["deterministic", "seed_mean"], q=[0.25, 0.5], contrast=["b-c", "e-d", "f-b"]),
          "auroc", [I_, TK], scale=1.0, diff=True, keys=["detector", "stat", "q", "contrast"])
    # ---------------------------------------------------------------- 4. B2 / Q18
    section("B2 / Q18 learned probes minus STAC-Single on matched pairs (inside one scene)")
    t.sel("B2 probes − STAC-Single:", "rep_probes/paired_diff.csv",
          dict(window=["q=0.25", "q=0.50"], fail_type="ALL", stat=["seed_mean", "seed_ensemble"],
               detector=["full", "feat_only", "safe_mlp", "safe_lstm", "lang_only"]),
          "diff_vs_stac_single", [I_, TK], diff=True, keys=["window", "detector", "stat"])
    t.sel("B2 matched-pair AUROC:", "rep_probes/matched_pairs.csv",
          dict(window=["q=0.25", "q=0.50"], fail_type="ALL", stat=["deterministic", "seed_mean"],
               detector=["stac_single", "full", "feat_only", "safe_mlp", "safe_lstm"]),
          "share", [I_, TK], keys=["window", "detector", "stat"])
    # ---------------------------------------------------------------- 5. A14 / D4, D5, Q19
    section("A14 / Table D4 decision value on own rollouts (test, seed means; % of failing-attempt time saved / successes lost)")
    D4R = ["gate+timer", "stac_cumsum_global", "gate+stac_cumsum_global OR timer", "rep_gate",
           "rep+gate+stac_cumsum_global OR timer", "hs0_logreg_global", "full_global", "gate+full_global OR timer",
           "gate+feat_only_global OR timer", "gate+safe_lstm_global OR timer"]
    for col, nm_ in (("test_fail_saved", "time saved %"), ("test_succ_lost", "successes lost %")):
        t.sel(f"D4 {nm_}:", "opvalue_own/selected.csv", dict(setting=["all40", "libero_10"], budget=0.1, val_split="val_loo", rule=D4R),
              col, keys=["setting", "rule", "seed"])
    t.sel("D4 paired differences, time saved (seed mean) [group] [task]:", "opvalue_own/bootstrap.csv",
          dict(setting=["all40", "libero_10"], budget=0.1, label=["(6)-(3)", "(R3)-(3)", "(R6)-(6)", "(R6)-(R3)", "(g+full|T)-(6)",
                                                                   "(full)-(5)", "(g+feat_only|T)-(6)", "(g+safe_lstm|T)-(6)", "(g+safe_mlp|T)-(6)",
                                                                   "(full)-(feat_only)"]),
          "d_saved", [("group", ("group_saved_mean_lo", "group_saved_mean_hi")), ("task", ("task_saved_mean_lo", "task_saved_mean_hi"))],
          diff=True, keys=["setting", "label"])
    import re

    def repgate(R):
        m = re.search(r"^\| libero_10 \| pooled \| 500 \| 10 \| (\d+) \| (\d+) \| ([0-9.]+) \| ([0-9.]+) \|", (R / "opvalue_own/summary.md").read_text(), re.M)
        return (float(m.group(3)), f"{m.group(3)} % of {m.group(1)} successes refused, failure time saved {m.group(4)} % ({m.group(2)} failures)")
    (vb, tb_), (va, ta_) = repgate(B), repgate(A)
    t.add("A14 / D4 libero_10: replicate gate alone (pooled, 500 scenes; the spec's regex pins the old counts 687 / 313)", tb_, ta_,
          [] if round(vb, 1) == round(va, 1) else ["value at printed precision"])
    section("Table D5 / Q19 (history + monitor; rep_decision diffs, per-fold, [init] [task])")
    t.sel("D5 diffs saved:", "rep_decision/diffs.csv", dict(pair=["R4 - R1b", "R3 - R1b", "R4 - R1", "R2 - R0", "R4_P - R4", "R3_P - R3"],
                                                            budget=[0.05, 0.1], mode="perfold"),
          "eval_d_saved", [("init", ("eval_d_saved_init_lo", "eval_d_saved_init_hi")), ("task", ("eval_d_saved_task_lo", "eval_d_saved_task_hi"))],
          diff=True, keys=["pair", "budget"])
    t.sel("D5 diffs saved, charged:", "rep_decision/diffs.csv", dict(pair=["R4 - R1b", "R3 - R1b", "R4 - R1"], budget=[0.05, 0.1], mode="perfold"),
          "charged_d_saved", [("init", ("charged_d_saved_init_lo", "charged_d_saved_init_hi")),
                              ("task", ("charged_d_saved_task_lo", "charged_d_saved_task_hi"))], diff=True, keys=["pair", "budget"])
    # ---------------------------------------------------------------- 6. Q21 tube
    section("Q21 replicate-referenced tube score minus STAC-Single (matched pairs) and decision gain")
    t.sel("tube − STAC:", "rep_tube/matched_pairs_diff_vs_stac.csv",
          dict(window=["q=0.25", "q=0.50"], fail_type="ALL", score=["tube_all_hold", "tube_all_path", "comb_stac+tube_all_hold", "comb_stac+tube_all_path"]),
          "diff", [("init", ("diff_init_lo", "diff_init_hi")), ("task", ("diff_task_lo", "diff_task_hi"))], diff=True, keys=["window", "score"])
    t.sel("tube decision:", "rep_tube/decision_diffs.csv", dict(pair=["T1 - R3", "T1 - R4", "T3 - R3", "T4 - T3"], budget=0.1), "d_saved",
          [("init", ("d_saved_init_lo", "d_saved_init_hi")), ("task", ("d_saved_task_lo", "d_saved_task_hi"))], diff=True, keys=["pair"])
    # ---------------------------------------------------------------- 7. B10
    section("B10 event-conditioned analysis (failed grasp attempt)")
    t.sel("B10 A base rates (% successes with the event):", "own/event_conditioned_A_base_rates.csv",
          dict(anomaly=["failed grasp attempt", "failed grasp attempt; post-grasp re-closures excluded"], suite="ALL"),
          "% succ with", scale=1.0, keys=["anomaly"])
    t.sel("B10 B AUROC after the event (task pairing):", "own/event_conditioned_B_auroc.csv",
          dict(population=["first_failed_grasp", "first_failed_grasp_excl_post_grasp"], pairing="task", k=[1, 2, 3]),
          "auroc_x100", [("", ("ci_lo", "ci_hi"))], scale=1.0, keys=["population", "score", "k"])
    for col, nm_, dif in (("excess_pp", "alarm before the event beyond chance (points)", True),
                          ("pct_before_event_and_timer", "before event %", False),
                          ("pct_event_to_timer", "event to timer %", False), ("pct_not_before_timer", "not before timer %", False)):
        t.sel(f"B10 D timing, {nm_}:", "own/event_conditioned_D_timing.csv", dict(), col,
              [("", ("excess_ci_lo", "excess_ci_hi"))] if dif else (), scale=1.0, diff=dif, keys=["variant", "failures"])

    # ---------------------------------------------------------------- 8. registered verdicts
    V = []

    def q(label, fn, rule):
        try:
            vb, vbtxt = fn(B)
        except Exception as e:  # noqa: BLE001
            vb, vbtxt = None, f"error {type(e).__name__}: {e}"[:120]
        try:
            va, vatxt = fn(A)
        except Exception as e:  # noqa: BLE001
            va, vatxt = None, f"error {type(e).__name__}: {e}"[:120]
        flip = (vb is None) or (va is None) or (vb != va)
        V.append(f"| {label} | {rule} | {vbtxt} → {'holds' if vb else 'fails' if vb is not None else '?'} | "
                 f"{vatxt} → {'holds' if va else 'fails' if va is not None else '?'} | {'**FLIPS**' if flip else 'no'} |")
        if flip:
            t.flags.append(f"VERDICT {label}: {vbtxt} -> {vatxt}")

    def ms(R, det, sub, pool, prot="seen"):
        return t.val("own/audit/metrics_summary.csv", dict(benchmark="all40", protocol=prot, detector=det, window="q025", subset=sub,
                                                           pooling=pool), "mean", root=R)

    def bt(R, det, met, prot="seen"):
        d = pick(rd(R / "own/audit/bootstrap.csv"), dict(benchmark="all40", protocol=prot, metric=met, seedset="ens", kind="diff", detector=det))
        r = d.iloc[0]
        return 100 * r.point, 100 * r.ep_lo, 100 * r.ep_hi, 100 * r.task_lo, 100 * r.task_hi

    q("Q4 (a) prior within 3 points of the full probe, paper metric (seed ensemble; seed-mean value in brackets)",
      lambda R: (abs(bt(R, "full - task_prior", "PAPER")[0]) <= 3,
                 "full − prior {:+.1f} [{:+.1f}, {:+.1f}] [task {:+.1f}, {:+.1f}]".format(*bt(R, "full - task_prior", "PAPER"))
                 + f" (seed means {ms(R, 'full', 'all', 'pooled') - ms(R, 'task_prior', 'all', 'pooled'):+.1f})"), "|diff| <= 3")
    q("Q4 (b) ActProbe − STAC-Single within ±3 among same-task rollouts (seed ensemble)",
      lambda R: (abs(bt(R, "full - stac_single", "RUN")[0]) <= 3, "{:+.1f} [{:+.1f}, {:+.1f}] [task {:+.1f}, {:+.1f}]".format(*bt(R, "full - stac_single", "RUN"))),
      "|diff| <= 3")

    def tw(R, det, seed, win="q025"):
        d = pick(rd(R / "own/twins.csv"), dict(setting="all40", detector=det, window=win))
        if seed == "mean":
            d = d[d.seed.astype(str).isin(["0", "1", "2"])]
            if len(d) != 3:
                raise ValueError(f"twins {det} {win}: {len(d)} seed rows")
            return 100 * d.T1_atrisk.mean()
        d = d[d.seed.astype(str) == seed]
        if len(d) != 1:
            raise ValueError(f"twins {det} {win} {seed}: {len(d)} rows")
        return 100 * float(d.T1_atrisk.iloc[0])
    PR = ["full", "feat_only", "safe_mlp", "safe_lstm"]

    def q13a(R):
        st = tw(R, "stac_single", "det")
        mm = {d_: tw(R, d_, "mean") - st for d_ in PR}
        ee = {d_: tw(R, d_, "ens") - st for d_ in PR}
        bm, be = max(mm, key=mm.get), max(ee, key=ee.get)
        return mm[bm] <= 5, f"STAC {st:.1f}; best seed mean {bm} {mm[bm]:+.1f}; best ensemble {be} {ee[be]:+.1f}"
    q("Q13 (a) twin pairs (discordant, at risk, q025): no learned probe more than 5 above STAC-Single (seed means)", q13a, "max <= +5")
    for d_ in ("safe_mlp", "safe_lstm"):
        q(f"Q13 (b) SAFE's first call 50 ± 5: {d_} (seed mean, first_call)",
          lambda R, d_=d_: ((lambda v: (abs(v - 50) <= 5, f"{v:.1f}"))(tw(R, d_, "mean", "first_call"))), "|x - 50| <= 5")

    def pdiff(R, w):
        d = pick(rd(R / "rep_probes/paired_diff.csv"), dict(window=w, fail_type="ALL", stat="seed_mean"))
        d = d[d.detector.isin(["full", "feat_only", "safe_mlp", "safe_lstm", "lang_only"])]
        return 100 * d.diff_vs_stac_single.max(), d.loc[d.diff_vs_stac_single.idxmax(), "detector"]
    q("Q18 matched pairs: no learned probe more than 4 above STAC-Single at q = .25",
      lambda R: ((lambda m: (m[0] <= 4, f"best {m[1]} {m[0]:+.1f}"))(pdiff(R, "q=0.25"))), "max <= +4")
    q("Q18 (±5 at q = .50)", lambda R: ((lambda m: (abs(m[0]) <= 5, f"best {m[1]} {m[0]:+.1f}"))(pdiff(R, "q=0.50"))), "|max| <= 5")

    def d5(R, pair="R3 - R1b", b=0.1, col="eval_d_saved"):
        d = pick(rd(R / "rep_decision/diffs.csv"), dict(pair=pair, budget=b, mode="perfold")).iloc[0]
        return 100 * d[col], 100 * d[col + "_init_lo"], 100 * d[col + "_init_hi"]
    q("Q19 (a) replicate gate + monitor at least 10 points above the monitor (R3 − R1b, 10 %, per-fold, uncharged)",
      lambda R: ((lambda x: (x[0] >= 10, "{:+.1f} [{:+.1f}, {:+.1f}]".format(*x)))(d5(R))), ">= +10")
    q("Q19 (a') same, charged (round 5: like-for-like)", lambda R: ((lambda x: (x[0] >= 10, "{:+.1f} [{:+.1f}, {:+.1f}]".format(*x)))(d5(R, col="charged_d_saved"))),
      ">= +10 (reported, round 5)")

    def q19b(R):
        o = 100 * pick(rd(R / "rep_decision/main.csv"), dict(rule="R1", budget=0.1, mode="perfold")).eval_saved.iloc[0]
        k0 = 100 * pick(rd(R / "rep_decision/by_k.csv"), dict(rule="R1", budget=0.1, mode="perfold", group="k", value=0)).fail_saved.iloc[0]
        return o - k0 >= 10, f"overall {o:.1f} − clean-history (k = 0) {k0:.1f} = {o - k0:.1f}"
    q("Q19 (b) monitor (R1, 10 %) at least 10 points weaker in clean-history scenes", q19b, ">= 10")

    def tube(R, w):
        d = pick(rd(R / "rep_tube/matched_pairs_diff_vs_stac.csv"), dict(window=w, fail_type="ALL"))
        d = d[d.score == "tube_all_hold"]
        return 100 * float(d["diff"].iloc[0]), "tube_all_hold"
    q("Q21 tube (tube_all_hold) at least 5 above STAC-Single at q = .25", lambda R: ((lambda m: (m[0] >= 5, f"{m[0]:+.1f}"))(tube(R, "q=0.25"))), ">= +5")
    q("Q21 tube (tube_all_hold) at least 8 above STAC-Single at q = .50", lambda R: ((lambda m: (m[0] >= 8, f"{m[0]:+.1f}"))(tube(R, "q=0.50"))), ">= +8")
    q("Q21 decision gain at least 5 (T3 − R3, 10 %)",
      lambda R: ((lambda x: (x >= 5, f"{x:+.1f}"))(100 * pick(rd(R / "rep_tube/decision_diffs.csv"), dict(pair="T3 - R3", budget=0.1)).d_saved.iloc[0])), ">= +5")

    # ---------------------------------------------------------------- write
    names = list(sec)
    L = ["# Stage S-C2: headline numbers (retrained probes J7, replicate analyses, SmolVLA scene decomposition; π0 parts pending)", "",
         f"before = `{B}`, after = `{A}` ({pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0c_headline_SC2.py`). AUROC and "
         "differences in points (x100). Intervals: [episode]/[init] = bootstrap over episodes / initial states within task, "
         "[task] = over tasks, 2,000 draws, as in the original pipelines. 'changed (DR1)': see the docstring; verdicts in "
         "section 3 are evaluated with the registered thresholds on the quantity the round reports used.", "",
         f"**DR1 flags: {len(t.flags)}** (listed at the end; most are changes at printed precision, expected: the probes were "
         "retrained on the valid rollouts, J7, and campaign 1 / 2 outcomes differ in 12 of 2,930 re-run keys).", "",
         f"**Claim-level changes under DR1 (3)** (sign / order reversal, interval moving across zero, verdict flip): "
         f"{len([x for x in t.flags if ('SIGN' in x or 'excl0' in x or 'VERDICT' in x)])}", ""] + [
         f"- {x}" for x in t.flags if ('SIGN' in x or 'excl0' in x or 'VERDICT' in x)] + ["",
         "## 1. Headline components (locators of `scripts/g0b_headline_spec.json`)", "",
         "| id | component | draft | before | after | changed (DR1) | file |", "|---|---|---|---|---|---|---|"] + comp + ["", "## 2. Rows with intervals", ""]
    for i, n in enumerate(names):
        end = sec[names[i + 1]] if i + 1 < len(names) else len(t.rows)
        L += [f"### {n}", "", "| quantity | before | after | changed (DR1) |", "|---|---|---|---|"] + t.rows[sec[n]:end] + [""]
    L += ["## 3. Registered predictions (verdict-relevant quantities)", "",
          "| prediction part | rule | before | after | verdict flips |", "|---|---|---|---|---|"] + V + [
          "", "## DR1 flags", ""] + [f"- {x}" for x in t.flags]
    Path(a.out).write_text("\n".join(L) + "\n")
    print(f"wrote {a.out}: {len(comp)} components, {len(t.rows)} rows, {len(V)} verdict rows, DR1 flags {len(t.flags)}")


if __name__ == "__main__":
    main()
