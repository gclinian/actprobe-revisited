"""[exp-an] Stage 4: report tables from the csv files of several feature sets.

Top of results/an/summary.md (paste-ready): Table 1 = protocol B (cross-validated), pair-pooled AUROCs with the
[init] bootstrap interval of the differences, F1 / T-det / hypervolume as mean ± std over the 15 runs, early share
pooled over runs; Table 2 = protocol A (paper-style runs), mean ± std over the 3 runs; Table 3 = earliness in
physical time at alpha = 0.15 for ActProbe, STAC-Single and the clock (timer) baseline. Feature sets without chunk
overlap (meta tce_defined = false) print "TCE undefined (no overlap)" for every TCE-based number.
Detailed per-protocol sections follow.

Usage: python scripts/wm_an_summary.py <tag> [<tag> ...] [--out PATH]   ->  results/an/summary.md
Tags without in-domain results (e.g. campaign sets with < 30 failures) get one row per table saying why
("n/a (k failures)" or the reason in results/an/<tag>/indomain_status.json). Table 4 = channel decomposition.
Values: mean +- population std over runs (protocol A: 3 split seeds, model seed 0; Afixed: the 3 released
partitions; B: 5 folds x 3 model seeds), as the paper reports. Protocol B also gets the pair-pooled value
(sum U / sum pairs over folds and seeds, pairs within a fold) with group-bootstrap 95 % intervals
([init] = (task, init) groups resampled within task; [task] = tasks resampled), 2,000 draws.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

PROT_TITLE = {"A": "Protocol A (paper): 50 episodes per task (noise seed 0), official split_allseen / split_unseen "
                   "seeds 0-2, model seed 0",
              "Afixed": "Protocol A, released fixed partitions (pi0 only): artifacts/table1/partitions/pi0_libero, "
                        "official recipe",
              "B": "Protocol B (cross-validated, all episodes): 5 folds of (task, init) groups x model seeds 0-2"}


def ms(agg, kind, det, metric, q=0.25, subset="all", scale=1.0, nd=1):
    r = agg[(agg.kind == kind) & (agg.detector == det) & (agg.metric == metric) & (agg.q == q) & (agg.subset == subset)]
    if not len(r):
        return "n/a"
    r = r.iloc[0]
    if not np.isfinite(r.mean_runs):
        return "n/a"
    s = f"{scale * r.mean_runs:.{nd}f} ± {scale * r.std_runs_pop:.{nd}f}"
    if r.n_runs < r.n_runs_total:
        s += f" ({int(r.n_runs)}/{int(r.n_runs_total)} runs)"
    return s


def boot(b, kind, det, metric, subset="all"):
    r = b[(b.kind == kind) & (b.detector == det) & (b.metric == metric) & (b.subset == subset)]
    if not len(r):
        return "n/a"
    r = r.iloc[0]
    sg = "+" if r.kind_of_row == "diff" else ""
    return (f"{r.point:{sg}.1f} [{r.init_lo:{sg}.1f}, {r.init_hi:{sg}.1f}] "
            f"[{r.task_lo:{sg}.1f}, {r.task_hi:{sg}.1f}]")


TCE_UNDEF = "TCE undefined (no overlap)"
TCE_DETS = {"stac", "tce_runmax", "tce_only"}


def tce_ok(tag):
    m = C.load_feature_meta(tag)
    return bool(m.get("tce_defined", m["H"] > m["s"]))


def pp(b, kind, det, metric, subset="all", interval=False):
    r = b[(b.kind == kind) & (b.detector == det) & (b.metric == metric) & (b.subset == subset) & (b.q == 0.25)]
    if not len(r) or not np.isfinite(r.iloc[0].point):
        return "n/a"
    r = r.iloc[0]
    if not interval:
        return f"{r.point:.1f}"
    return f"{r.point:+.1f} [{r.init_lo:+.1f}, {r.init_hi:+.1f}]"


def tl(t, prot, kind, det, col, nd=2, scale=1.0):
    r = t[(t.protocol == prot) & (t.kind == kind) & (t.detector == det) & (t.task == "ALL")]
    if not len(r) or col not in r or not np.isfinite(r.iloc[0][col]):
        return "n/a"
    return f"{scale * r.iloc[0][col]:.{nd}f}"


def status_line(tags):
    return "Data-set status: " + "; ".join(f"{t}: {C.status_label(C.load_feature_meta(t))}" for t in tags) + "."


def untrained_reason(t):
    """Why a feature set has no in-domain results (campaign script writes indomain_status.json)."""
    m = C.load_feature_meta(t)
    na = C.na_cell(m)
    if na:
        return na
    if C.indomain_state(t) == "stale":
        return "stale (in-domain results of an earlier cohort; re-run the campaign)"
    p = C.RES / t / "indomain_status.json"
    if p.exists():
        import json
        return json.loads(p.read_text()).get("message", "not trained")
    return "no in-domain results"


def top_tables(tags, data, extra=True):
    L = []
    hdr = ["data set", "split", "success %", "failures", "ActProbe", "lookup table", "STAC-Single",
           "ActProbe − lookup [init 95 %]", "same-task ActProbe", "same-task STAC",
           "same-task ActProbe − STAC [init 95 %]", "F1@0.15", "T-det@0.15", "alarmed before median success %",
           "false alarms on successes %", "hypervolume"]
    for prot, title in [("B", "Table 1 — protocol B (5-fold CV over (task, init) groups, all episodes, model seeds "
                              "0-2): AUROCs pair-pooled over folds and seeds (pairs within a fold), q = 0.25; "
                              "differences with the 95 % group-bootstrap interval ((task, init) groups resampled "
                              "within task, 2,000 draws); F1 / T-det / hypervolume mean ± std over the 15 runs; "
                              "early share and false-alarm rate (whole episode, successes) pooled over runs"),
                        ("A", "Table 2 — protocol A (paper protocol: 50 episodes per task, noise seed 0, official "
                              "split_allseen / split_unseen seeds 0-2, model seed 0): mean ± std over the 3 runs; "
                              "differences = pair-pooled over the 3 runs with the [init] bootstrap interval "
                              "(indicative: runs share episodes)")]:
        L += [f"**{title}.** {status_line(tags)}", "", "| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
        for t in tags:
            m = C.load_feature_meta(t)
            if data[t] is None or not (data[t]["agg"].protocol == prot).any():
                why = untrained_reason(t) if data[t] is None else f"protocol {prot} not run"
                L.append("| " + " | ".join([t, "-", f"{100 * m['success_rate']:.1f}", str(m["n_fail"])] +
                                           [why] * (len(hdr) - 4)) + " |")
                continue
            agg, b, tq = data[t]["agg"], data[t]["boot"], data[t]["tl"]
            agg, b = agg[agg.protocol == prot], b[b.protocol == prot]
            ok = tce_ok(t)
            for kind in [k for k in ["seen", "allseen", "unseen"] if (agg.kind == k).any()]:
                n, nf = cohort_counts(t, prot, kind)
                if prot == "B":
                    ap, lk, st = pp(b, kind, "actprobe", "auroc"), pp(b, kind, "task_prior", "auroc"), pp(b, kind, "stac", "auroc")
                    sap, sst = pp(b, kind, "actprobe", "auroc_same_task"), pp(b, kind, "stac", "auroc_same_task")
                else:
                    ap, lk, st = (ms(agg, kind, d, "auroc") for d in ["actprobe", "task_prior", "stac"])
                    sap, sst = ms(agg, kind, "actprobe", "auroc_same_task"), ms(agg, kind, "stac", "auroc_same_task")
                d1 = pp(b, kind, "actprobe - task_prior", "auroc", interval=True)
                d2 = pp(b, kind, "actprobe - stac", "auroc_same_task", interval=True)
                if not ok:
                    st = sst = d2 = TCE_UNDEF
                L.append("| " + " | ".join([
                    t, kind, f"{100 * (1 - nf / n):.1f}", str(nf), ap, lk, st, d1, sap, sst, d2,
                    ms(agg, kind, "actprobe", "f1_a015"), ms(agg, kind, "actprobe", "tdet_a015", nd=3),
                    tl(tq, prot, kind, "actprobe", "share_fail_before_medsucc", 1, 100),
                    tl(tq, prot, kind, "actprobe", "false_alarm_rate_any", 1, 100),
                    ms(agg, kind, "actprobe", "hypervolume", nd=3)]) + " |")
        L.append("")
    # earliness table
    L += ["**Table 3 — earliness in physical time** (control rate 20 Hz; detector call k is issued at env step k·s). "
          "Left block: the official alpha = 0.15 threshold (validation successes' EARLY-WINDOW maxima): share of "
          "failures alarmed (whole episode), first alarm (s) and lead before the episode end (s, fraction) of alarmed "
          "failures, share of failures alarmed before the median env length of successful episodes of the same task "
          "(undetected = not alarmed) next to the false-alarm rate on successes (any alarm in the whole episode). Right "
          "block: threshold calibrated for 15 % false alarms over the WHOLE episode (validation successes' "
          "full-episode maxima). `clock` = pure timer (score = call index, same calibrations). Pooled over the runs of "
          "the protocol. pi0: env length not released, approximated as calls·s. " + status_line(tags), "",
          "| data set | protocol | split | s | median success length (s) | detector | failures alarmed % | "
          "first alarm (s) | lead (s) | lead (frac.) | alarmed before median success % | false alarms % | "
          "full-ep. thr.: failures alarmed % | full-ep. thr.: alarmed before median success % | full-ep. thr.: "
          "false alarms % | full-ep. thr.: first alarm (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in tags:
        if data[t] is None:
            L.append(f"| {t} | - | - | {C.load_feature_meta(t)['s']} | | | " + " | ".join([untrained_reason(t)] * 10) + " |")
            continue
        tq = data[t]["tl"]
        ok = tce_ok(t)
        for prot in ["B", "A"]:
            for kind in [k for k in ["seen", "allseen", "unseen"] if ((tq.protocol == prot) & (tq.kind == k)).any()]:
                for det in ["actprobe", "stac", "clock"]:
                    r = tq[(tq.protocol == prot) & (tq.kind == kind) & (tq.detector == det) & (tq.task == "ALL")]
                    if not len(r):
                        continue
                    r = r.iloc[0]
                    if det == "stac" and not ok:
                        L.append(f"| {t} | {prot} | {kind} | {int(r.s)} | | {det} | " + " | ".join([TCE_UNDEF] * 10) + " |")
                        continue
                    med = tq[(tq.protocol == prot) & (tq.kind == kind) & (tq.detector == det) & (tq.task != "ALL")]
                    f = lambda x, sc=100, nd=1: "n/a" if x is None or not np.isfinite(x) else f"{sc * x:.{nd}f}"  # noqa: E731
                    r = r.reindex(r.index.union(["full_share_fail_alarmed_any", "full_share_fail_before_medsucc",
                                                 "full_false_alarm_rate_any", "full_first_alarm_s_mean"]))
                    L.append(f"| {t} | {prot} | {kind} | {int(r.s)} | {np.nanmedian(med.med_succ_env) / 20:.1f} | {det} | "
                             f"{f(r.share_fail_alarmed_any)} | {f(r.first_alarm_s_mean, 1, 2)} | {f(r.lead_s_mean, 1, 2)} | "
                             f"{f(r.lead_frac_mean, 1, 2)} | {f(r.share_fail_before_medsucc)} | {f(r.false_alarm_rate_any)} | "
                             f"{f(r.full_share_fail_alarmed_any)} | {f(r.full_share_fail_before_medsucc)} | "
                             f"{f(r.full_false_alarm_rate_any)} | {f(r.full_first_alarm_s_mean, 1, 2)} |")
    L += ["", "(median success length column = median over tasks of the per-task median.)", ""]
    if extra:
        L += channel_table(tags)
        L += direction_table(tags)
        L += disagreement_table(tags)
        L += window_table(tags)
    return L


def direction_table(tags):
    """Table 5: direction of the two signals (signals.csv section 'direction', all episodes)."""
    L = ["**Table 5 — direction of the detector's signals** (signals.csv, all episodes): median over episodes of the "
         "episode-mean signal inside (i) the early window (first ceil(0.25 x longest episode of the task) calls) and "
         "(ii) the calls issued before the task's median success length (so that the stalled tail of failures does not "
         "enter); ratio failures / successes (> 1: higher in failures); pooled and same-task AUROC of the "
         "episode-window mean, failure positive (< 50: lower in failures). AUROCs 'n/a (k failures)' with < 15 "
         "failures. " + status_line(tags), "",
         "| data set | space | signal | window | median failures | median successes | ratio F/S | AUROC pooled | "
         "AUROC same-task |", "|---|---|---|---|---|---|---|---|---|"]
    for t in tags:
        p = C.RES / t / "signals.csv"
        m = C.load_feature_meta(t)
        if not p.exists():
            L.append(f"| {t} | {m.get('space', 'env7')} | - | - | no signals.csv | | | | |")
            continue
        S = pd.read_csv(p)
        S = S[(S.section == "direction") & (S.cohort == "all")] if "section" in S else S.iloc[:0]
        if not len(S):
            L.append(f"| {t} | {m.get('space', 'env7')} | - | - | re-run wm_an_signals.py | | | | |")
            continue
        sigs = ["tce", "acm"] if m.get("space", "env7") != "env6" else ["tce"]
        if not tce_ok(t):
            L.append(f"| {t} | {m.get('space', 'env7')} | tce | - | {TCE_UNDEF} | | | | |")
            sigs = [x for x in sigs if x != "tce"]
        for sig in sigs:
            for win in ["early", "before_med_succ"]:
                r = S[(S.signal == sig) & (S.window == win)]
                if not len(r):
                    continue
                r = r.iloc[0]
                f = lambda x, nd=4: "n/a" if not np.isfinite(x) else f"{x:.{nd}f}"  # noqa: E731
                note = r.get("note") if isinstance(r.get("note"), str) else None
                a1 = note or f(r.get("auroc_pooled", np.nan), 1)
                a2 = note or f(r.get("auroc_same_task", np.nan), 1)
                L.append(f"| {t} | {m.get('space', 'env7')} | {sig.upper()} | "
                         f"{'early (q = 0.25)' if win == 'early' else 'before median success'} | {f(r.median_fail)} | "
                         f"{f(r.median_succ)} | {f(r.ratio, 2)} | {a1} | {a2} |")
    L.append("")
    return L


def window_table(tags):
    """Table 7: pooled early AUROC under the official and the label-free window (scripts/wm_an_window_check.py)."""
    import wm_an_window_check as W
    have = [t for t in tags if (C.RES / t / "window_check.csv").exists() and C.indomain_state(t) == "current"]
    if not have:
        return []
    D = pd.concat([pd.read_csv(C.RES / t / "window_check.csv") for t in have])
    L = W.md_table(D, "Table 7 — pooled early AUROC under the official and the label-free window. " + status_line(have))
    return L + ["", "The official early window is ceil(0.25 x the longest episode of the task in the evaluated test "
                "set); failed episodes run to the step limit, so a task's window is longer whenever the test set holds a "
                "failure of that task, and scores that grow with time (STAC-Single, the clock, ActProbe through its "
                "clock input) are raised for every episode of such a task. The label-free window uses the longest "
                "TRAINING episode of the task instead. Same-task AUROCs are not affected by this leak (only tasks with "
                "a test failure contribute pairs, and they share one window).", ""]


def disagreement_table(tags):
    """Table 6: relative disagreement of consecutive chunks (scripts/wm_an_disagreement.py, disagreement.csv)."""
    stems = []
    for t in tags:
        st = t[:-5] if t.endswith(("_env7", "_env6")) and not t.startswith("smolvla_lw") else t
        st = st[:-4] if st.endswith("_ov8") and not st.startswith("smolvla_lw") else st
        if st not in stems and (C.RES / st / "disagreement.csv").exists():
            stems.append(st)
    L = ["**Table 6 — how much consecutive chunks disagree** (scripts/wm_an_disagreement.py): r = sqrt(TCE) / ACM = "
         "RMS difference of two consecutive chunks over their overlap divided by the RMS of the executed actions, per "
         "call k >= 1, median per episode, then median [IQR] over episodes. `full` = whole overlap; `first 8` = "
         "overlap positions 0-7 only (the horizon of Cosmos3's overlap; env6 = the comparable column); s = env steps "
         "between the two compared predictions. Failures with < 15 episodes are marked (descriptive). " +
         status_line([t for t in tags if (C.feature_dir(t) / "meta.json").exists()]), "",
         "| policy (set) | s steps apart | H / overlap | episodes | r full env7 | r full env6 | r first 8 env6 "
         "(comparable) | r first 8 env7 |", "|---|---|---|---|---|---|---|---|"]
    for st in stems:
        D = pd.read_csv(C.RES / st / "disagreement.csv")
        for pair in ["all"] + [p_ for p_ in D.pair.unique() if p_ != "all"]:
            for out in ["success", "failure"]:
                d = D[(D.pair == pair) & (D.outcome == out)]
                if not len(d):
                    continue

                def cell(meas, sp):
                    r = d[(d.measure == meas) & (d.space == sp)]
                    if not len(r) or not np.isfinite(r.iloc[0]["median"]):
                        return "not available" if not bool(d.chunks_available.iloc[0]) else "n/a"
                    r = r.iloc[0]
                    return f"{r['median']:.3f} [{r.q25:.3f}, {r.q75:.3f}]"
                n = int(d.n_episodes.max())
                lab = f"{n} {out}" + (" (< 15)" if out == "failure" and n < 15 else "")
                name = f"{d.tag.iloc[0]}" + ("" if pair == "all" else f", pairs {pair}")
                L.append(f"| {name} | {int(d.s_steps_apart.iloc[0])} | {int(d.H.iloc[0])} / {int(d.overlap.iloc[0])} | "
                         f"{lab} | {cell('r_full', 'env7')} | {cell('r_full', 'env6')} | {cell('r_ov8', 'env6')} | "
                         f"{cell('r_ov8', 'env7')} |")
    has_pairs = any((pd.read_csv(C.RES / st / "disagreement.csv").pair != "all").any() for st in stems)
    L += ([""] if not has_pairs else []) + ([] if not has_pairs else ["", "Cosmos3 arm A (stride-8 monitoring stream, 16 executed steps): every call k compares prev[8:16] of the "
          "call issued 8 env steps earlier with cur[0:8], two predictions of the same env steps 8k..8k+7; at a "
          "monitoring call (pair exec->mon) prev is the executed chunk whose second half is being executed during "
          "those steps, at an executed call (pair mon->exec) prev is the unexecuted monitoring prediction.", ""])
    return L


def channel_table(tags):
    """Table 4: channel decomposition (from signals.csv, cohort all, pooled over calls)."""
    L = ["**Table 4 — channel decomposition of the detector's two signals** (signals.csv, all episodes, pooled over "
         "calls; TCE over calls k >= 1): share of TCE (squared overlap differences) and of ACM (squared executed "
         "actions) in the translation / rotation / gripper dimensions, and gripper sign flips inside the overlap "
         "(share of compared overlap steps; share of calls with >= 1 flip). " + status_line(tags), "",
         "| data set | space | outcome | TCE trans | TCE rot | TCE grip | ACM trans | ACM rot | ACM grip | "
         "grip flips per overlap step | calls with a grip flip |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in tags:
        p = C.RES / t / "signals.csv"
        m = C.load_feature_meta(t)
        if not p.exists():
            L.append(f"| {t} | {m.get('space', 'env7')} | - | " + " | ".join(["no signals.csv"] * 8) + " |")
            continue
        S = pd.read_csv(p)
        S = S[(S.section == "channels") & (S.cohort == "all")]
        if "value" not in S or S.value.isna().all():
            note = S.note.dropna().iloc[0] if "note" in S and S.note.notna().any() else "not available"
            L.append(f"| {t} | {m.get('space', 'env7')} | - | " + " | ".join([note] * 8) + " |")
            continue
        S = S[(S.pooling == "pooled") & (S.decile.isna() if "decile" in S else True)]
        for out in ["failure", "success"]:
            R = S[S.outcome == out]
            if not len(R):
                continue
            g = lambda sig: (lambda v: f"{v.iloc[0]:.3f}" if len(v) else "-")(R[R.signal == sig].value)  # noqa: E731
            tce = [g(f"tce_share_{x}") if tce_ok(t) else TCE_UNDEF for x in ["trans", "rot", "grip"]]
            L.append(f"| {t} | {m.get('space', 'env7')} | {out} | " + " | ".join(
                tce + [g(f"acm_share_{x}") for x in ["trans", "rot", "grip"]] +
                [g("grip_flip_step_share"), g("grip_flip_call_share")]) + " |")
    L.append("")
    return L


def cohort_counts(tag, prot, kind):
    f = pd.read_csv(C.RES / tag / f"folds_{prot}.csv")
    r = f[f.kind == kind].iloc[0]
    n = r.n_train + r.n_val + r.n_test
    nf = r.fail_train + r.fail_val + r.fail_test
    return n, nf


def load_data(tags):
    data = {}
    for t in tags:
        p = C.RES / t
        if (p / "metrics_agg.csv").exists() and C.indomain_state(t) == "current":
            data[t] = dict(agg=pd.read_csv(p / "metrics_agg.csv"), boot=pd.read_csv(p / "bootstrap.csv"),
                           tl=pd.read_csv(p / "timeliness_agg.csv"))
        else:
            data[t] = None
    return data


def main():
    tags = sys.argv[1:]
    assert tags, __doc__
    L = ["# Analysis pipeline summary", "",
         f"Generated by `scripts/wm_an_summary.py {' '.join(tags)}` on {time.strftime('%Y-%m-%d %H:%M %Z')}. "
         "AUROC x100, failure positive. Early AUROC = official `_table1_core.score` (max score within the first "
         "ceil(0.25 x longest test episode of the task) calls). Same-task AUROC = sum U / sum pairs over "
         "failure-success pairs of the same task within one test set. F1 / T-det at alpha = 0.15: "
         "`lib_shared.metrics.f1_at_alpha` (taskmax, q = 0.25) and `detection_metrics`. Hypervolume of the 20-alpha "
         "(T-det, F1/100) front w.r.t. (1, 0), range 0-1. Values: mean ± population std over runs.", ""]
    out = C.RES / "summary.md"
    if "--out" in tags:
        k = tags.index("--out")
        out = Path(tags[k + 1])
        tags = tags[:k] + tags[k + 2:]
    absent = []
    if "--absent" in tags:
        k = tags.index("--absent")
        absent = tags[k + 1:]
        tags = tags[:k]
    if absent:
        L += [f"Sets without data yet (no rows below): {', '.join(absent)}.", ""]
    data = load_data(tags)
    L += top_tables(tags, data)
    L += ["---", "", "# Detail per protocol", ""]
    for prot in ["A", "Afixed", "B"]:
        have = [t for t in tags if data[t] is not None and (data[t]["agg"].protocol == prot).any()]
        if not have:
            continue
        L += [f"## {PROT_TITLE[prot]}", ""]
        hdr = ["data set", "split", "episodes", "success %", "failures", "ActProbe AUROC", "lookup table",
               "STAC-Single", "same-task ActProbe", "same-task STAC", "F1@0.15", "T-det@0.15", "hypervolume"]
        L += ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
        for t in have:
            agg = data[t]["agg"]
            agg = agg[agg.protocol == prot]
            for kind in [k for k in ["allseen", "seen", "unseen"] if (agg.kind == k).any()]:
                n, nf = cohort_counts(t, prot, kind)
                L.append("| " + " | ".join([
                    t, kind, str(n), f"{100 * (1 - nf / n):.1f}", str(nf),
                    ms(agg, kind, "actprobe", "auroc"), ms(agg, kind, "task_prior", "auroc"),
                    (ms(agg, kind, "stac", "auroc") if tce_ok(t) else TCE_UNDEF), ms(agg, kind, "actprobe", "auroc_same_task"),
                    (ms(agg, kind, "stac", "auroc_same_task") if tce_ok(t) else TCE_UNDEF), ms(agg, kind, "actprobe", "f1_a015"),
                    ms(agg, kind, "actprobe", "tdet_a015", nd=3), ms(agg, kind, "actprobe", "hypervolume", nd=3)])
                    + " |")
        L.append("")
        # pair-pooled + bootstrap
        L += [f"Pair-pooled over {'folds and model seeds' if prot == 'B' else 'runs'} (sum U / sum pairs, pairs within "
              "one test set) with 95 % group-bootstrap intervals [init] [task], q = 0.25"
              + ("" if prot == "B" else " (protocol A runs re-use episodes across splits; intervals indicative)") + ":",
              ""]
        hdr2 = ["data set", "split", "ActProbe", "lookup table", "STAC-Single", "ActProbe − lookup",
                "ActProbe − STAC", "same-task ActProbe", "same-task STAC", "same-task ActProbe − STAC",
                "same-task ActProbe (at-risk)"]
        L += ["| " + " | ".join(hdr2) + " |", "|" + "---|" * len(hdr2)]
        for t in have:
            b = data[t]["boot"]
            b = b[b.protocol == prot]
            for kind in [k for k in ["allseen", "seen", "unseen"] if (b.kind == k).any()]:
                L.append("| " + " | ".join([
                    t, kind, boot(b, kind, "actprobe", "auroc"), boot(b, kind, "task_prior", "auroc"),
                    (boot(b, kind, "stac", "auroc") if tce_ok(t) else TCE_UNDEF), boot(b, kind, "actprobe - task_prior", "auroc"),
                    (boot(b, kind, "actprobe - stac", "auroc") if tce_ok(t) else TCE_UNDEF), boot(b, kind, "actprobe", "auroc_same_task"),
                    (boot(b, kind, "stac", "auroc_same_task") if tce_ok(t) else TCE_UNDEF), (boot(b, kind, "actprobe - stac", "auroc_same_task") if tce_ok(t) else TCE_UNDEF),
                    boot(b, kind, "actprobe", "auroc_same_task", "atrisk")]) + " |")
        if prot == "B":
            L += ["", "Concatenated out-of-fold AUROC (all test predictions of a model seed pooled across folds, mean "
                      "over seeds), q = 0.25 / 0.5 / 1.0:", "",
                  "| data set | split | detector | q=0.25 | q=0.5 | q=1.0 |", "|---|---|---|---|---|---|"]
            for t in have:
                agg = data[t]["agg"]
                agg = agg[(agg.protocol == "B") & (agg.metric == "auroc") & (agg.subset == "all")]
                for kind in ["seen", "unseen"]:
                    for det in ["actprobe", "task_prior", "stac"]:
                        v = [agg[(agg.kind == kind) & (agg.detector == det) & (agg.q == q)].oof_concat
                             for q in C.QS]
                        L.append(f"| {t} | {kind} | {det} | " + " | ".join(
                            f"{x.iloc[0]:.1f}" if len(x) else "n/a" for x in v) + " |")
        L.append("")
        # all detectors
        L += [f"All detectors ({prot}): early AUROC q = 0.25 / same-task AUROC q = 0.25 (mean ± std over runs)", ""]
        kinds = []
        for t in have:
            a = data[t]["agg"]
            kinds += [(t, k) for k in ["allseen", "seen", "unseen"] if ((a.protocol == prot) & (a.kind == k)).any()]
        L += ["| detector | " + " | ".join(f"{t} {k}" for t, k in kinds) + " |", "|---|" + "---|" * len(kinds)]
        for det in C.DETECTORS:
            cells = []
            for t, k in kinds:
                a = data[t]["agg"]
                a = a[a.protocol == prot]
                cells.append(TCE_UNDEF if (det in TCE_DETS and not tce_ok(t)) else
                             f"{ms(a, k, det, 'auroc')} / {ms(a, k, det, 'auroc_same_task')}")
            L.append(f"| {det} | " + " | ".join(cells) + " |")
        L.append("")
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
