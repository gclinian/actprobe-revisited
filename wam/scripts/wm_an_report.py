"""[exp-an] Per-campaign reports for a harness campaign analysed by scripts/wm_an_campaign.sh.

Usage: python scripts/wm_an_report.py <tag> --stage completeness|policy|indomain-check|summary [--campaign-dir DIR]
  <tag> = campaign stem; feature sets <tag>_env7 (PRIMARY), <tag>_raw10, <tag>_env6 (sensitivity) must exist.
  completeness   : keys present vs plan.jsonl -> results/an/<tag>/completeness.json (status label "complete, n of N"
                   / "partial, n of N" / "completeness unknown").
  policy         : success per task, failures, env steps, calls (all / executed / monitoring-only), end reasons
                   -> results/an/<tag>/policy_summary.csv.
  indomain-check : pre-registered rule (JOURNAL 2026-11-20 15:10 task text, do not change): in-domain training only if
                   the primary set has >= 30 failures; prints the protocols to run ("B", "B A" if the set is a
                   complete cohort of 50 episodes per task) or "skip" and writes results/an/<tag>_env7/indomain_status.json.
  failure-cases  : results/an/<tag>/failure_cases.{csv,md}: every failed episode of the primary set (any number >= 1)
                   with, per detector (transferred ActProbe from pi0_bundled / pi0_released / smolvla_lw [+ c3B_env7 for c3A], source and
                   target normalisation; STAC-Single), the first alarm (call and env step) under (a) the source's own
                   alpha-0.15 threshold (zero-shot; STAC: median of the source set's protocol-B seen STAC thresholds)
                   and (b) thresholds calibrated on a random half of the target's successes (alpha 0.15, 20 halves;
                   median first alarm, share of halves that alarm), and the percentile rank of its q = 0.25 window max
                   among the SUCCESSFUL episodes of the same task (100 = above all; ties count half). Over the source
                   models: median first alarm (no alarm = infinity) and the number of models that alarm.
  summary        : results/an/<tag>/summary.md (status, completeness, policy summary, feature-set geometry, signal
                   analysis incl. channel decomposition, transfer into the campaign, in-domain tables incl. earliness).
Every AUROC / F1 / T-det cell of a set with one outcome class or < 15 failures says "n/a (k failures)".
"""
import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

MIN_FAIL_TRAIN = 30   # pre-registered, do not change


def primary(stem):
    """Primary feature set of a stem: <stem>_env7 for campaign stems; the tag itself for a reference set whose primary
    tag has no suffix (e.g. pi05_lw, sensitivity set pi05_lw_env6)."""
    return f"{stem}_env7" if (C.feature_dir(f"{stem}_env7") / "meta.json").exists() else stem


def stem_tags(stem):
    p = primary(stem)
    if p == stem:
        return [t for t in [stem, f"{stem}_env6", f"{stem}_ov8"] if (C.feature_dir(t) / "meta.json").exists()]
    return [f"{stem}_{sp}" for sp in SPACES + ["ov8"] if (C.feature_dir(f"{stem}_{sp}") / "meta.json").exists()]


SPACES = ["env7", "raw10", "env6"]


def rows_of(tag):
    out = []
    for p in sorted((C.feature_dir(tag) / "metrics_logs").glob("task_*.jsonl")):
        out += C.read_jsonl(p)
    return out


def completeness(stem):
    m = C.load_feature_meta(primary(stem))
    c = m.get("counts", {})
    res = dict(tag=stem, status=C.status_label(m), n_present=m.get("n_present"), n_planned=m.get("n_planned"),
               complete=m.get("complete"), n_missing=c.get("n_missing"), n_error_records_skipped=c.get("n_error_records_skipped"),
               n_unparsable_lines=c.get("n_unparsable_lines"), by_task_id=c.get("by_task_id"), origin=m.get("origin"),
               checked=time.strftime("%Y-%m-%d %H:%M %Z"))
    C.dump(C.RES / stem / "completeness.json", res)
    print(f"{stem}: {res['status']} (missing {res['n_missing']}, error records {res['n_error_records_skipped']})")
    return res


def policy(stem):
    R = rows_of(primary(stem))
    df = pd.DataFrame([dict(task=f"task_{r['task_id']}", success=bool(r["success"]), length_env=r.get("length_env"),
                            calls=r["length"], exec_calls=r.get("n_exec_calls", r["length"]),
                            shadow_calls=r.get("n_shadow_calls", 0), end_reason=r.get("end_reason"),
                            first_success_step=r.get("first_success_step", -1), max_steps=r.get("max_steps", -1))
                       for r in R])
    # truncation to the 520-step limit of the LeRobot arms (Light-WAM runs 700): first_success_step is the 0-based
    # index of the env step after which success was first observed (record: n_env_steps = first_success_step + 1 for
    # a success), so an episode succeeds within 520 steps iff 0 <= first_success_step < 520.
    trunc = bool((df.max_steps > 520).any())
    if trunc:
        df["success_520"] = df.success & (df.first_success_step >= 0) & (df.first_success_step < 520)
    out = []
    for t, d in [("ALL", df)] + sorted(df.groupby("task"), key=lambda x: int(x[0].split("_")[1])):
        s_, f_ = d[d.success], d[~d.success]
        out.append(dict(task=t, n=len(d), n_success=len(s_), n_fail=len(f_), success_pct=100 * len(s_) / len(d),
                        env_steps_mean=d.length_env.mean(), env_steps_succ_median=s_.length_env.median() if len(s_) else np.nan,
                        env_steps_fail_median=f_.length_env.median() if len(f_) else np.nan,
                        calls_mean=d.calls.mean(), exec_calls_mean=d.exec_calls.mean(), shadow_calls_mean=d.shadow_calls.mean(),
                        end_reasons=" ".join(f"{k}:{v}" for k, v in sorted(Counter(d.end_reason).items())),
                        **({} if not trunc else dict(success_pct_at_520=100 * d.success_520.mean(),
                                                     n_fail_at_520=int((~d.success_520).sum())))))
    P = pd.DataFrame(out)
    P.to_csv(C.RES / stem / "policy_summary.csv", index=False, float_format="%.4g")
    print(P.round(1).to_string(index=False))
    return P


def indomain_check(stem):
    tag = primary(stem)
    m = C.load_feature_meta(tag)
    nf = m["n_fail"]
    if nf < MIN_FAIL_TRAIN:
        msg = f"in-domain training skipped: n failures {nf} < {MIN_FAIL_TRAIN}"
        C.dump(C.RES / tag / "indomain_status.json", dict(trained=False, message=msg, n_fail=nf,
                                                           checked=time.strftime("%Y-%m-%d %H:%M %Z")))
        print(msg, file=sys.stderr)
        print("skip")
        return
    # protocol A only on a SINGLE-SEED campaign cohort of 50 episodes per task (its own seed, e.g. seed 1 for c3Bs1);
    # a multi-seed campaign set (c3B2 = seeds 0 + 1) runs protocol B only (its seed-0 cohort IS c3B's protocol A)
    seeds = C.seeds_of(tag)
    per_task = Counter(int(r["task_id"]) for r in rows_of(tag))
    prots = ["B"] + (["A"] if m.get("complete") is True and len(seeds) == 1 and len(per_task) == 10
                     and set(per_task.values()) == {50} else [])
    C.dump(C.RES / tag / "indomain_status.json", dict(trained=True, protocols=prots, n_fail=nf,
                                                       message=f"in-domain training: protocols {' '.join(prots)} "
                                                               f"({nf} failures, {C.status_label(m)})",
                                                       checked=time.strftime("%Y-%m-%d %H:%M %Z")))
    print(" ".join(prots))


def pct_rank(v, ref):
    ref = np.asarray(ref, float)
    if not len(ref):
        return np.nan
    return float(100 * ((ref < v).sum() + 0.5 * (ref == v).sum()) / len(ref))


# Extra transfer sources per campaign stem (P17: arm B's trained detectors applied unchanged to arm A's monitoring
# stream). Only arm A: arm B is never a source for itself or for c3B2 / c3Bs1 (they share its scenes or episodes).
EXTRA_SOURCES = {"c3A": ["c3B_env7"], "c3As1": ["c3B_env7"], "c3A2": ["c3B_env7"]}


def transfer_sources(stem):     # fmtcheck_<stem> = synthetic format test of <stem>
    return ["pi0_bundled", "pi0_released", "smolvla_lw"] + EXTRA_SOURCES.get(stem.removeprefix("fmtcheck_"), [])


def stac_sources(stem):
    return ["pi0_released", "smolvla_lw"] + EXTRA_SOURCES.get(stem.removeprefix("fmtcheck_"), [])


def failure_cases(stem):
    from lib_shared import metrics
    from wm_an.dataset import load_cohort
    from wm_an.detectors import free_scores
    import wm_an_transfer as T
    tag = primary(stem)
    m = C.load_feature_meta(tag)
    s = int(m["s"])
    eps = load_cohort(tag, seeds=None)
    E = {e["audit_id"]: e for e in eps}
    fails = [e for e in eps if e["label"] == 1]
    rows = []
    fm = lambda v: "none" if not np.isfinite(v) else f"{v:.0f}"  # noqa: E731
    if not fails:
        print(f"{tag}: no failures; no case table")
    # transferred ActProbe
    for src in transfer_sources(stem):
        p = C.DATA_AN / "transfer" / f"{src}__{tag}_episodes.csv.gz"
        if not p.exists():
            continue
        D = pd.read_csv(p)
        for norm, Dn in D.groupby("norm"):
            succ = Dn[Dn.label == 0]
            for f in fails:
                Df = Dn[Dn.audit_id == f["audit_id"]]
                if not len(Df):
                    continue
                za = np.where(Df.det_zs >= 0, Df.det_zs, np.inf)
                ranks = [pct_rank(r.w25, succ[(succ.task_id == f["task_id"]) & (succ.model == r.model)].w25)
                         for r in Df.itertuples()]
                b = Df.det_dh_median.to_numpy(float) if "det_dh_median" in Df else np.full(len(Df), np.nan)
                rows.append(dict(key=f["key"], task=f["task_id"], init=f["init"], length_calls=f["length"],
                                 length_env=f["length_env"], detector=f"actprobe from {src}", norm=norm,
                                 n_models=len(Df), a_first_call=float(np.median(za)),
                                 a_first_step=float(np.median(za)) * s, a_models_alarm=int(np.isfinite(za).sum()),
                                 b_first_call=float(np.median(b)) if len(b) else np.nan,
                                 b_first_step=float(np.median(b)) * s if len(b) else np.nan,
                                 b_share_alarm=float(Df.dh_alarm_share.mean()) if "dh_alarm_share" in Df else np.nan,
                                 pct_rank_window_max=float(np.nanmedian(ranks)) if ranks else np.nan))
    # STAC-Single
    sc = free_scores("stac", eps, eps)
    pr = [dict(scores=x, length=e["length"], label=e["label"], task_id=e["task_id"]) for x, e in zip(sc, eps)]
    tm = {}
    for p_ in pr:
        tm[p_["task_id"]] = max(tm.get(p_["task_id"], 0), p_["length"])
    w = np.array([metrics.quantile_max(p_["scores"], p_["length"], metrics.task_max_cutoff(tm[p_["task_id"]], .25,
                                                                                           p_["length"])) for p_ in pr])
    y = np.array([e["label"] for e in eps])
    groups = np.array([e["group"] for e in eps])
    taus_a = {}
    for src in stac_sources(stem):
        mp = C.RES / src / "metrics.csv"
        if mp.exists():
            M = pd.read_csv(mp)
            v = M[(M.protocol == "B") & (M.kind == "seen") & (M.detector == "stac") & (M.metric == "tau_a015")].value
            if len(v):
                taus_a[src] = float(v.median())
    taus_b = [metrics.fcp_tau(w[T.halves(groups, y, rep)[0]], C.ALPHA) for rep in range(T.N_REP)] \
        if (y == 0).sum() >= 2 else []
    for j, e in enumerate(eps):
        if e["label"] != 1:
            continue
        rank = pct_rank(w[j], w[(y == 0) & (np.array([x["task_id"] for x in eps]) == e["task_id"])])
        bb = [metrics.detect_step(pr[j]["scores"], t, max_step=e["length"]) for t in taus_b]
        bb = np.array([np.inf if x is None else x for x in bb], float)
        for src, ta in (taus_a.items() if taus_a else [("none", np.nan)]):
            d0 = metrics.detect_step(pr[j]["scores"], ta, max_step=e["length"]) if np.isfinite(ta) else None
            a = np.inf if d0 is None else float(d0)
            rows.append(dict(key=e["key"], task=e["task_id"], init=e["init"], length_calls=e["length"],
                             length_env=e["length_env"], detector=f"stac (a: threshold of {src})", norm="-",
                             n_models=1, a_first_call=a, a_first_step=a * s, a_models_alarm=int(np.isfinite(a)),
                             b_first_call=float(np.median(bb)) if len(bb) else np.nan,
                             b_first_step=float(np.median(bb)) * s if len(bb) else np.nan,
                             b_share_alarm=float(np.isfinite(bb).mean()) if len(bb) else np.nan,
                             pct_rank_window_max=rank))
    R = pd.DataFrame(rows)
    out = C.RES / stem
    R.to_csv(out / "failure_cases.csv", index=False, float_format="%.6g")
    # share of the target's SUCCESSFUL episodes with an alarm at the source's own alpha-0.15 threshold (zero-shot):
    # any time in the episode / inside the q = 0.25 window (window max >= tau); ActProbe: mean ± std over the source
    # models (from the transfer csv, columns zs_false_alarm_any / zs_false_alarm_window); STAC: the median of the
    # source's protocol-B seen STAC thresholds, applied to STAC-Single on the target
    sa = []
    for src in transfer_sources(stem):
        p = C.RES / "transfer" / f"{src}__{tag}.csv"
        if not p.exists():
            continue
        D = pd.read_csv(p, keep_default_na=False, na_values=[""])
        D = D[D.detector == "actprobe"]
        if "inputs" in D:
            D = D[D["inputs"].fillna("full") == "full"]
        for norm, g in D.groupby("norm"):
            sa.append(dict(detector="actprobe", source=src, norm=norm, n_models=int(g.model.nunique()),
                           share_succ_alarm_window_mean=float(g.zs_false_alarm_window.mean()),
                           share_succ_alarm_window_std=float(g.zs_false_alarm_window.std(ddof=0)),
                           share_succ_alarm_any_mean=float(g.zs_false_alarm_any.mean()),
                           share_succ_alarm_any_std=float(g.zs_false_alarm_any.std(ddof=0)),
                           tau=float(g.zs_tau.median()), n_succ=int(g.n_dst.iloc[0] - g.n_fail_dst.iloc[0])))
    succ_idx = np.where(y == 0)[0]
    for src, ta in taus_a.items():
        anyal = [metrics.detect_step(pr[j]["scores"], ta, max_step=eps[j]["length"]) is not None for j in succ_idx]
        sa.append(dict(detector="stac", source=src, norm="-", n_models=1,
                       share_succ_alarm_window_mean=float((w[succ_idx] >= ta).mean()) if len(succ_idx) else np.nan,
                       share_succ_alarm_window_std=np.nan,
                       share_succ_alarm_any_mean=float(np.mean(anyal)) if len(succ_idx) else np.nan,
                       share_succ_alarm_any_std=np.nan, tau=ta, n_succ=len(succ_idx)))
    SA = pd.DataFrame(sa)
    SA.to_csv(out / "success_alarms.csv", index=False, float_format="%.10g")
    st = C.status_label(m)
    L = [f"# Failure cases of {tag} ({st})", "",
         f"{len(fails)} failed episode(s) of {m['n_episodes']}. Detector call k is issued at env step k·s (s = {s}). "
         "(a) = the source's own alpha-0.15 threshold (zero-shot, as shipped; for STAC the median of the source set's "
         "protocol-B seen STAC thresholds); (b) = alpha-0.15 thresholds calibrated on a random half of the target's "
         "successes (20 halves). First alarm = median over source models (and halves); 'none' = no alarm in the "
         "episode. Rank = percentile of the episode's q = 0.25 window maximum among the target's successful "
         "episodes of the same task (100 = higher than all; median over models). Generated by "
         f"`scripts/wm_an_report.py {stem} --stage failure-cases`.", ""]
    if len(R):
        L += ["| key | task | length (calls / env steps) | detector | norm | (a) first alarm call / step | (a) models "
              "alarming | (b) first alarm call / step | (b) share of halves alarming | rank among same-task successes |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in R.itertuples():
            L.append(f"| {r.key} | {r.task} | {r.length_calls} / {r.length_env} | {r.detector} | {r.norm} | "
                     f"{fm(r.a_first_call)} / {fm(r.a_first_step)} | {r.a_models_alarm}/{r.n_models} | "
                     f"{fm(r.b_first_call)} / {fm(r.b_first_step)} | "
                     f"{'n/a' if not np.isfinite(r.b_share_alarm) else f'{r.b_share_alarm:.2f}'} | "
                     f"{'n/a' if not np.isfinite(r.pct_rank_window_max) else f'{r.pct_rank_window_max:.0f}'} |")
    if len(SA):
        fp = lambda v: "n/a" if not np.isfinite(v) else f"{100 * v:.1f}"  # noqa: E731
        L += ["", f"**Share of {tag}'s successful episodes with an alarm** at the source's own alpha-0.15 threshold "
              "(zero-shot; % of successes; ActProbe mean ± std over the source models, STAC-Single at the median of the "
              "source's protocol-B seen STAC thresholds). Window = q = 0.25 early window (window max >= threshold); any "
              "= any call of the episode. File: success_alarms.csv.", "",
              "| detector | source | norm | models | successes | in early window | at any time |", "|---|---|---|---|---|---|---|"]
        for r in SA.itertuples():
            sd = lambda m_, s_: fp(m_) + ("" if not np.isfinite(s_) else f" ± {100 * s_:.1f}")  # noqa: E731
            L.append(f"| {r.detector} | {r.source} | {r.norm} | {r.n_models} | {r.n_succ} | "
                     f"{sd(r.share_succ_alarm_window_mean, r.share_succ_alarm_window_std)} | "
                     f"{sd(r.share_succ_alarm_any_mean, r.share_succ_alarm_any_std)} |")
    (out / "failure_cases.md").write_text("\n".join(L) + "\n")
    if os.environ.get("WM_AN_QUIET") == "1":
        print(f"failure cases: {len(R)} rows, success alarms: {len(SA)} rows (values not printed)")
        return
    print("\n".join(L))


def md_table(df):
    cols = list(df.columns)
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        L.append("| " + " | ".join("" if (isinstance(v, float) and not np.isfinite(v)) else
                                   (f"{v:.3g}" if isinstance(v, float) else str(v)) for v in r) + " |")
    return L


def summary(stem):
    import wm_an_summary as S
    import wm_an_transfer as T
    tags = stem_tags(stem)
    m7 = C.load_feature_meta(primary(stem))
    st = C.status_label(m7)
    sup = C.superseded(stem)
    L = ([f"> **{sup}**", ""] if sup else []) + [f"# Campaign analysis: {stem} ({st})", "",
         f"Generated by `scripts/wm_an_report.py {stem} --stage summary` (run by `scripts/wm_an_campaign.sh`) on "
         f"{time.strftime('%Y-%m-%d %H:%M %Z')}. Source: `{m7.get('origin')}`. Policy: {m7.get('policy')}. "
         "PRIMARY feature space = env7 (all 7 env-space dimensions, the paper's definition); raw10 and env6 are "
         "sensitivity sets (JOURNAL 2026-11-20 15:10).", ""]
    comp = json.loads((C.RES / stem / "completeness.json").read_text())
    L += [f"## Completeness ({st})", "", f"- keys present {comp['n_present']} of planned {comp['n_planned']}; missing "
          f"{comp['n_missing']}; error records skipped {comp['n_error_records_skipped']}; unparsable lines "
          f"{comp['n_unparsable_lines']}", f"- per task: {comp['by_task_id']}", ""]
    P = pd.read_csv(C.RES / stem / "policy_summary.csv")
    L += [f"## Policy summary ({st})", ""] + md_table(P) + [""]
    pt = P[P.task != "ALL"]
    if len(pt) and pt.n.min() != pt.n.max():
        L += [f"**Unequal task counts** ({pt.n.min()}-{pt.n.max()} episodes per task, failures "
              f"{pt.n_fail.min()}-{pt.n_fail.max()}): every POOLED number (pooled AUROC of every detector, the lookup "
              "table, F1 / T-det / earliness shares, the pooled-call statistics of the signal analysis, transfer pooled "
              "AUROC) sees the cohort's task mix, so tasks with more episodes and tasks with many failures weigh more, "
              "and the lookup table's advantage depends on how different the task failure rates are; the SAME-TASK "
              "AUROCs compare failures and successes only within a task (pairs summed over tasks), so they do not "
              "depend on the task mix, although tasks with more failure-success pairs still contribute more pairs. "
              "Protocol-B folds keep all noise seeds of one (task, init) scene together and stratify by task and "
              "outcome.", ""]
    if "success_pct_at_520" in P:
        L += ["Success is reported at the policy's own step limit and truncated to 520 env steps (success at 520 iff "
              "0 <= first_success_step < 520; first_success_step = 0-based index of the step after which success was "
              "first observed).", ""]
    fc = C.RES / stem / "failure_cases.md"
    if fc.exists():
        L += [f"## Failure cases ({st})", ""] + fc.read_text().splitlines()[2:] + [""]
    G = pd.DataFrame([dict(set=t, space=(mm := C.load_feature_meta(t)).get("space"), H=mm["H"],
                           executed_steps=mm.get("executed_steps", mm["s"]), monitor_stride=mm.get("monitor_stride", 0),
                           detector_stride_s=mm["s"], overlap=mm["overlap"], tce_defined=mm["tce_defined"],
                           share_calls_executed=mm.get("share_calls_executed", 1.0), episodes=mm["n_episodes"],
                           failures=mm["n_fail"]) for t in tags])
    L += [f"## Feature sets ({st})", ""] + md_table(G) + [""]
    # signal analysis
    L += [f"## Signal analysis ({st})", ""]
    for t in tags:
        p = C.RES / t / "signals.csv"
        if not p.exists():
            L += [f"- {t}: no signals.csv"]
            continue
        Sg = pd.read_csv(p)
        Sg = Sg[Sg.cohort == "all"]
        A = Sg[Sg.section == "auroc"]
        if "value" in A and A.value.notna().any():
            pv = A.pivot_table(index="signal", columns=["pooling", "q"], values="value").round(1)
            pv.columns = [f"{a} q={b}" for a, b in pv.columns]
            L += [f"Single-signal AUROCs, {t}:", ""] + md_table(pv.reset_index()) + [""]
        else:
            note = A.note.dropna().iloc[0] if "note" in A and A.note.notna().any() else "n/a"
            L += [f"- {t}: single-signal AUROCs {note}"]
        if not C.load_feature_meta(t)["tce_defined"]:
            L += [f"- {t}: TCE undefined (no overlap)"]
    L += [""] + S.channel_table(tags) + S.direction_table(tags) + S.disagreement_table(tags)
    # transfer
    L += [f"## Transfer into {stem} ({st})", "", "Detectors trained on the VLA sets applied to every campaign episode "
          "(see results/an/summary_transfer.md for definitions). Clock caveat: the clock input is call index / 100, "
          "the campaign's detector stride s differs from the sources'.", ""]
    L += T.transfer_tables(dst_filter=set(tags))
    L += [""]
    # in-domain
    L += [f"## In-domain ActProbe ({st})", ""]
    sp = C.RES / primary(stem) / "indomain_status.json"
    L += [json.loads(sp.read_text())["message"] if sp.exists() else "in-domain status unknown", ""]
    data = S.load_data([primary(stem)])
    if data[primary(stem)] is not None:
        L += S.top_tables([primary(stem)], data, extra=False)
        ps = C.RES / primary(stem) / "per_seed.md"
        if ps.exists() and C.indomain_state(primary(stem)) == "current" and len(C.seeds_of(primary(stem))) > 1:
            L += ["", f"### Per noise seed, same out-of-fold predictions ({st})", ""] + ps.read_text().splitlines() + [""]
        wc = C.RES / primary(stem) / "window_check.md"
        if wc.exists() and C.indomain_state(primary(stem)) == "current":
            L += ["", f"### Official vs label-free early window ({st})", ""] + wc.read_text().splitlines() + [""]
    (C.RES / stem / "summary.md").write_text("\n".join(L) + "\n")
    print(f"wrote {C.RES / stem / 'summary.md'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--stage", required=True,
                    choices=["completeness", "policy", "indomain-check", "failure-cases", "summary"])
    a = ap.parse_args()
    (C.RES / a.tag).mkdir(parents=True, exist_ok=True)
    {"completeness": completeness, "policy": policy, "indomain-check": indomain_check, "failure-cases": failure_cases,
     "summary": summary}[a.stage](a.tag)


if __name__ == "__main__":
    main()
