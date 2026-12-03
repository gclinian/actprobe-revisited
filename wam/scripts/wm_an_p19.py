"""[exp-an] Collect the quantities named in prediction P19 into one table (values only, nothing judged).

Usage: python scripts/wm_an_p19.py [--two c3A2] [--one c3As1] [--seed0 c3A] [--src-b c3B_env7]
Out:   results/an/<two>/p19_quantities.{csv,md}; every row names the file and column it was read from.
Items (P19's letters):
  (a) rollouts: success % and failures of seed 1 (<one>/policy_summary.csv) and both seeds (<two>/...), the
      seed-against-seed table (results/an/paired/<seed0>__<one>.csv, task ALL);
  (b) signals of the monitoring stream, both seeds (<two>_env7/signals.csv, cohort all, `direction` rows): early
      window ratio of the medians (failures / successes) and same-task AUROC of TCE; ACM same-task (early); TCE
      same-task before the median success length;
  (c) label-free detectors, same-task (and pooled) AUROC at q = 0.25 with group intervals (<two>/label_free.csv);
      shipped pi0 with the action inputs zeroed (transfer csv, inputs = "no action features", pooled, mean over the
      3 checkpoints);
  (d) arm B's ActProbe at its own alpha = 0.15 thresholds (transfer csv <src_b>__<two>_env7.csv, norm src, mean ± std
      over the 15 models): share of failures alarmed at any time (zs_det_rate) and inside the early window
      (zs_fail_alarm_window), share of successes alarmed at any time (zs_false_alarm_any) and in the early window
      (zs_false_alarm_window), first alarm (zs_tdet = first alarm / episode length, failures, 1 if none;
      zs_first_alarm_s = seconds, alarmed failures);
  (e) in-domain protocol B on <two> (only if trained): <two>_env7/bootstrap.csv (B seen, q = 0.25, subset all) for
      ActProbe, lookup table, STAC-Single and ActProbe - STAC-Single, <two>_env7/window_check.csv (official and
      label-free `train` window), <two>_env7/per_seed.csv.
Failure-dependent cells are "n/a (k failures)" below 15 failures, as everywhere.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--two", default="c3A2")
    ap.add_argument("--one", default="c3As1")
    ap.add_argument("--seed0", default="c3A")
    ap.add_argument("--src-b", default="c3B_env7")
    a = ap.parse_args()
    two, one = a.two, a.one
    t2 = f"{two}_env7"
    m2 = C.load_feature_meta(t2)
    na2 = C.na_cell(m2)
    rows = []

    def add(item, quantity, value, spread="", file="", column="", note=""):
        rows.append(dict(item=item, quantity=quantity, value=value, spread=spread, file=file, column=column, note=note))

    # (a)
    for st in [one, two]:
        p = C.RES / st / "policy_summary.csv"
        if p.exists():
            P = pd.read_csv(p)
            r = P[P.task == "ALL"].iloc[0]
            add("a", f"{st}: success %", float(r.success_pct), file=str(p.relative_to(C.REPO)), column="success_pct (task ALL)")
            add("a", f"{st}: failures", int(r.n_fail), file=str(p.relative_to(C.REPO)), column="n_fail (task ALL)")
    p = C.RES / "paired" / f"{a.seed0}__{one}.csv"
    if p.exists():
        P = pd.read_csv(p)
        r = P[P.task == "ALL"].iloc[0]
        f = str(p.relative_to(C.REPO))
        add("a", f"scenes failed in {a.seed0} (seed 0)", int(r.n_fail_x), file=f, column="n_fail_x")
        add("a", "of these, failed again in seed 1", int(r.both_fail), file=f, column="both_fail")
        add("a", "share of seed-0 failures failing again", float(r.share_x_fail_fail_again_in_y), file=f,
            column="share_x_fail_fail_again_in_y")
        add("a", "success % seed 0 - seed 1 (paired)", float(r.diff_x_minus_y), f"[{r.diff_lo_init:+.1f}, {r.diff_hi_init:+.1f}] init",
            file=f, column="diff_x_minus_y, diff_lo_init, diff_hi_init")
    # (b)
    p = C.RES / t2 / "signals.csv"
    if p.exists():
        S = pd.read_csv(p)
        S = S[(S.cohort == "all") & (S.section == "direction") & (S.task == "ALL")]
        f = str(p.relative_to(C.REPO))
        for sig, win, what in [("tce", "early", "TCE early"), ("acm", "early", "ACM early"),
                               ("tce", "before_med_succ", "TCE before the median success length")]:
            r = S[(S.signal == sig) & (S.window == win)]
            if not len(r):
                continue
            r = r.iloc[0]
            if sig == "tce" and win == "early":
                add("b", "TCE early: ratio of the medians failures / successes", float(r.ratio), file=f,
                    column="direction, signal tce, window early: ratio")
            note = r.get("note") if isinstance(r.get("note"), str) else ""
            add("b", f"{what}: same-task AUROC", np.nan if note else float(r.auroc_same_task), file=f,
                column=f"direction, signal {sig}, window {win}: auroc_same_task", note=note)
    # (c)
    p = C.RES / two / "label_free.csv"
    if p.exists():
        Lf = pd.read_csv(p)
        f = str(p.relative_to(C.REPO))
        if "note" in Lf and Lf.note.notna().all() and "metric" not in Lf:
            add("c", "label-free detectors", np.nan, file=f, note=str(Lf.note.iloc[0]))
        else:
            for r in Lf[Lf.metric.notna()].itertuples():
                sd = "" if not np.isfinite(r.std_over_models) else f"± {r.std_over_models:.1f} (models); "
                add("c", f"{r.name}: {r.metric}", float(r.point),
                    f"{sd}[{r.init_lo:.1f}, {r.init_hi:.1f}] init, [{r.task_lo:.1f}, {r.task_hi:.1f}] task", file=f,
                    column=f"name / metric = {r.name} / {r.metric}: point, init_lo..task_hi")
    p = C.RES / "transfer" / f"pi0_bundled__{t2}.csv"
    if p.exists():
        T = pd.read_csv(p, keep_default_na=False, na_values=[""])
        f = str(p.relative_to(C.REPO))
        if "inputs" in T and (T["inputs"] == "no action features").any():
            g = T[T["inputs"] == "no action features"]
            add("c", "shipped pi0, action inputs zeroed: pooled AUROC", float(g.auroc_q025.mean()),
                f"± {g.auroc_q025.std(ddof=0):.1f} (3 checkpoints)", file=f, column="inputs = no action features: auroc_q025")
            g = T[(T.detector == "actprobe") & (T["inputs"].fillna("full") == "full") & (T.norm == "src")]
            add("c", "shipped pi0, unchanged: pooled AUROC", float(g.auroc_q025.mean()),
                f"± {g.auroc_q025.std(ddof=0):.1f} (3 checkpoints)", file=f, column="inputs full, norm src: auroc_q025")
        else:
            add("c", "shipped pi0, action inputs zeroed", np.nan, file=f, note=na2 or "ablation not computed")
    # (d)
    p = C.RES / "transfer" / f"{a.src_b}__{t2}.csv"
    if p.exists():
        T = pd.read_csv(p, keep_default_na=False, na_values=[""])
        T = T[(T.detector == "actprobe") & (T.norm == "src")]
        if "inputs" in T:
            T = T[T["inputs"].fillna("full") == "full"]
        f = str(p.relative_to(C.REPO))
        for col, what, scale in [("zs_det_rate", "failures alarmed at any time", 100),
                                 ("zs_fail_alarm_window", "failures alarmed in the early window", 100),
                                 ("zs_false_alarm_any", "successes alarmed at any time", 100),
                                 ("zs_false_alarm_window", "successes alarmed in the early window", 100),
                                 ("zs_tdet", "T-det (first alarm / length, failures; 1 if none)", 1),
                                 ("zs_first_alarm_s", "first alarm, seconds (alarmed failures)", 1)]:
            if col in T and T[col].notna().any():
                add("d", f"arm-B ActProbe at its alpha-0.15 thresholds: {what}" + (" (%)" if scale == 100 else ""),
                    float(scale * T[col].mean()), f"± {scale * T[col].std(ddof=0):.{1 if scale == 100 else 3}f} (15 models)",
                    file=f, column=f"norm src: {col}")
            else:
                add("d", f"arm-B ActProbe: {what}", np.nan, file=f, column=col, note=na2 or "not computed")
    # (e)
    st = C.RES / t2 / "indomain_status.json"
    trained = st.exists() and json.loads(st.read_text()).get("trained") and C.indomain_state(t2) == "current"
    if not trained:
        add("e", "in-domain protocol B", np.nan, file=str(st.relative_to(C.REPO)) if st.exists() else "",
            note=json.loads(st.read_text()).get("message", "") if st.exists() else "not run")
    else:
        B = pd.read_csv(C.RES / t2 / "bootstrap.csv")
        B = B[(B.protocol == "B") & (B.kind == "seen") & (B.q == 0.25) & (B.subset == "all")]
        f = f"results/an/{t2}/bootstrap.csv"
        for det in ["actprobe", "task_prior", "stac", "actprobe - stac", "actprobe - task_prior"]:
            for met in ["auroc", "auroc_same_task"]:
                r = B[(B.detector == det) & (B.metric == met)]
                if len(r):
                    r = r.iloc[0]
                    add("e", f"in-domain B seen, official window: {det}, {met}", float(r.point),
                        f"[{r.init_lo:.1f}, {r.init_hi:.1f}] init, [{r.task_lo:.1f}, {r.task_hi:.1f}] task", file=f,
                        column=f"detector {det}, metric {met}: point, init_lo..task_hi")
        p = C.RES / t2 / "window_check.csv"
        if p.exists():
            W = pd.read_csv(p)
            W = W[(W.protocol == "B") & (W.kind == "seen")]
            for r in W.itertuples():
                add("e", f"in-domain B seen, window {r.window}: ActProbe same-task", float(r.actprobe_same_task),
                    file=f"results/an/{t2}/window_check.csv", column=f"window {r.window}: actprobe_same_task")
                add("e", f"in-domain B seen, window {r.window}: same-task ActProbe - STAC", float(r.same_task_actprobe_minus_stac),
                    f"[{r.same_task_actprobe_minus_stac_lo:.1f}, {r.same_task_actprobe_minus_stac_hi:.1f}]",
                    file=f"results/an/{t2}/window_check.csv",
                    column=f"window {r.window}: same_task_actprobe_minus_stac(_lo, _hi)")
        p = C.RES / t2 / "per_seed.csv"
        if p.exists():
            add("e", "per-seed evaluation of the same out-of-fold predictions", np.nan, file=f"results/an/{t2}/per_seed.md",
                note="see file (seen / unseen x detector x seed subset)")
    R = pd.DataFrame(rows)
    out = C.RES / two
    R.to_csv(out / "p19_quantities.csv", index=False, float_format="%.10g")
    fv = lambda v: "" if not isinstance(v, (int, float, np.floating, np.integer)) or not np.isfinite(v) else (  # noqa: E731
        f"{v:.1f}" if isinstance(v, (float, np.floating)) and abs(v) >= 1.5 else f"{v:.3g}")
    L = [f"# P19 quantities ({t2}: {C.status_label(m2)}; nothing judged)", "",
         "Collected by `scripts/wm_an_p19.py` from the files named in each row (see its docstring for definitions).", "",
         "| item | quantity | value | spread / interval | file | column | note |", "|---|---|---|---|---|---|---|"]
    for r in R.itertuples():
        L.append(f"| {r.item} | {r.quantity} | {fv(r.value)} | {r.spread} | {r.file} | {r.column} | {r.note} |")
    (out / "p19_quantities.md").write_text("\n".join(L) + "\n")
    print(f"wrote {out}/p19_quantities.{{csv,md}} ({len(R)} rows)")


if __name__ == "__main__":
    main()
