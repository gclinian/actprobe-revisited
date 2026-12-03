"""[exp-an] ONE command that renders every cross-policy output from the saved results (no computation of new
numbers, no training): results/an/summary.md (Tables 1-7), results/an/summary_transfer.md (transfer, task-prior
ablation, failure-rate correlations), results/an/report_table.csv, the per-campaign results/an/<stem>/summary.md, and
figures/F1-F8 (F8 + results/an/transfer_matrix.{csv,md} via scripts/wm_an_matrix.py, which computes only missing or
stale transfer pairs). Called by scripts/wm_an_campaign.sh as its last step, so the outputs never depend on which arm was
analysed last.

Usage: python scripts/wm_an_final.py [--no-figures]
Sets: pi0_released, smolvla_lw (+ sensitivity sets smolvla_lw_env6, _ov8, _ov8_env6, _ovfar), and the campaign
stems smS, lwL, c3A, c3B (primary <stem>_env7, sensitivity <stem>_env6 / <stem>_ov8 when present); a stem without data
is listed as "no data yet". In-domain numbers are shown only when their cohort stamp matches the current feature set.

report_table.csv: one row per (set, protocol / kind) with the values exactly as in the tables:
  B seen / B unseen: AUROCs pair-pooled over folds x seeds (Table 1); A allseen / A unseen: mean over the 3 runs
  (Table 2); differences with the 95 % [init] group-bootstrap interval; label-free-window difference from
  window_check.csv (seen / allseen only); F1, T-det, hypervolume = mean over runs; early share / false-alarm share at the
  official and at the 15 %-full-episode threshold from timeliness_agg.csv (ActProbe and clock); bundled-pi0 transfer
  (mean over the 3 checkpoints) and STAC-Single on all episodes from results/an/transfer/pi0_bundled__<set>.csv.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

PI05 = C.pi05_reference()   # pi05_full once complete and analysed, else the 597-episode subset pi05_lw
VLA = ["pi0_released", "smolvla_lw", PI05]
VLA_SENS = ["smolvla_lw_env6", "smolvla_lw_ov8", "smolvla_lw_ov8_env6", "smolvla_lw_ovfar", f"{PI05}_env6"]
# reference sets that get a per-set results/an/<tag>/summary.md (a superseded pi05_lw keeps its own, with a header)
REF_STEMS = [PI05] + (["pi05_lw"] if PI05 != "pi05_lw" else [])
STEMS = ["smS", "lwL", "c3A", "c3B"]   # always listed ("no data yet" when absent); c3B = arm B seed 0 ONLY
OPTIONAL_STEMS = ["c3B2", "c3A2"]               # own labelled series "arm B, two noise seeds", only once it exists
SUMMARY_ONLY_STEMS = ["c3Bs1", "c3As1"]          # per-campaign summary only (seed 1 alone; not a cross-set series)
PY = sys.executable


def exists(t):
    return (C.feature_dir(t) / "meta.json").exists()


def tag_lists():
    main_, sens, absent, stems = [t for t in VLA if exists(t)], [t for t in VLA_SENS if exists(t)], [], []
    for st in STEMS:
        if exists(f"{st}_env7"):
            main_.append(f"{st}_env7")
            stems.append(st)
            sens += [f"{st}_{x}" for x in ["env6", "ov8"] if exists(f"{st}_{x}")]
        else:
            absent.append(st)
    for st in OPTIONAL_STEMS:
        if exists(f"{st}_env7"):
            main_.append(f"{st}_env7")
            stems.append(st)
            sens += [f"{st}_{x}" for x in ["env6", "ov8"] if exists(f"{st}_{x}")]
    return main_, sens, absent, stems


def report_table(sets, roles):
    rows = []
    for t in sets:
        m = C.load_feature_meta(t)
        base = dict(set=t, role=roles[t], status=C.status_label(m), n_episodes_set=m["n_episodes"],
                    n_failures_set=m["n_fail"], success_pct_set=100 * m["success_rate"])
        tr = {}
        p = C.RES / "transfer" / f"pi0_bundled__{t}.csv"
        if p.exists():
            T = pd.read_csv(p)
            T["inputs"] = T["inputs"].fillna("full") if "inputs" in T else "full"
            for inp, norm, key in [("full", "src", "src"), ("full", "dst", "dst"), ("no action features", "-", "noact"),
                                   ("action only (mean emb)", "src", "actonly_src"),
                                   ("action only (mean emb)", "dst", "actonly_dst")]:
                g = T[(T.detector == "actprobe") & (T.inputs == inp) & (T.norm.fillna("-") == norm)]
                for c, cc in [("auroc_q025", "pooled"), ("same_task_q025", "same_task")]:
                    tr[f"pi0_bundled_{key}_{cc}"] = float(g[c].mean()) if len(g) and c in g else np.nan
            r0 = T.iloc[0]
            for k in ["ref_all_stac_auroc_q025", "ref_all_stac_same_task_q025", "ref_crossfit_lookup_auroc",
                      "rate_spearman", "rate_pearson"]:
                tr[k.replace("ref_", "")] = float(r0[k]) if k in T and pd.notna(r0[k]) else np.nan
            tr["transfer_note"] = r0.get("note") if isinstance(r0.get("note"), str) else ""
        if C.indomain_state(t) != "current" or not (C.RES / t / "metrics_agg.csv").exists():
            st = C.indomain_state(t)
            rows.append(dict(base, protocol="-", kind="-", note="stale in-domain results" if st == "stale" else
                             (json.loads((C.RES / t / "indomain_status.json").read_text()).get("message")
                              if (C.RES / t / "indomain_status.json").exists() else "no in-domain results"), **tr))
            continue
        A = pd.read_csv(C.RES / t / "metrics_agg.csv")
        B = pd.read_csv(C.RES / t / "bootstrap.csv")
        TL = pd.read_csv(C.RES / t / "timeliness_agg.csv")
        WC = pd.read_csv(C.RES / t / "window_check.csv") if (C.RES / t / "window_check.csv").exists() else None
        for prot in ["B", "A"]:
            for kind in (["seen", "unseen"] if prot == "B" else ["allseen", "unseen"]):
                a = A[(A.protocol == prot) & (A.kind == kind)]
                if not len(a):
                    continue
                b = B[(B.protocol == prot) & (B.kind == kind) & (B.q == 0.25)]
                f = pd.read_csv(C.RES / t / f"folds_{prot}.csv")
                f = f[f.kind == kind].iloc[0]
                n, nf = f.n_train + f.n_val + f.n_test, f.fail_train + f.fail_val + f.fail_test
                r = dict(base, protocol=prot, kind=kind, n_episodes=n, n_failures=nf, success_pct=100 * (1 - nf / n),
                         auroc_convention="pair-pooled over folds x seeds" if prot == "B" else "mean over runs")

                def agg(det, met, sub="all", col=None):
                    x = a[(a.detector == det) & (a.metric == met) & (a.q == 0.25) & (a.subset == sub)]
                    return float(x[col or "mean_runs"].iloc[0]) if len(x) else np.nan

                def bt(det, met, sub="all", col="point"):
                    x = b[(b.detector == det) & (b.metric == met) & (b.subset == sub)]
                    return float(x[col].iloc[0]) if len(x) else np.nan
                for det, name in [("actprobe", "actprobe"), ("task_prior", "lookup"), ("stac", "stac")]:
                    r[f"{name}_auroc"] = bt(det, "auroc") if prot == "B" else agg(det, "auroc")
                    r[f"{name}_same_task"] = bt(det, "auroc_same_task") if prot == "B" else agg(det, "auroc_same_task")
                for k, (d, met) in {"actprobe_minus_lookup": ("actprobe - task_prior", "auroc"),
                                    "same_task_actprobe_minus_stac": ("actprobe - stac", "auroc_same_task")}.items():
                    r[k], r[f"{k}_lo"], r[f"{k}_hi"] = bt(d, met), bt(d, met, col="init_lo"), bt(d, met, col="init_hi")
                if WC is not None:
                    w = WC[(WC.protocol == prot) & (WC.kind == kind) & (WC.window == "train")]
                    if len(w):
                        w = w.iloc[0]
                        r.update(labelfree_actprobe_auroc=w.actprobe_pooled, labelfree_lookup_auroc=w.task_prior_pooled,
                                 labelfree_actprobe_minus_lookup=w.actprobe_minus_lookup,
                                 labelfree_actprobe_minus_lookup_lo=w.actprobe_minus_lookup_lo,
                                 labelfree_actprobe_minus_lookup_hi=w.actprobe_minus_lookup_hi)
                for k in ["f1_a015", "tdet_a015", "hypervolume"]:
                    r[k] = agg("actprobe", k)
                for det in ["actprobe", "clock"]:
                    x = TL[(TL.protocol == prot) & (TL.kind == kind) & (TL.detector == det) & (TL.task == "ALL")]
                    if len(x):
                        x = x.iloc[0]
                        r[f"{det}_early_share_official"] = x.share_fail_before_medsucc
                        r[f"{det}_fa_official"] = x.false_alarm_rate_any
                        r[f"{det}_early_share_full15"] = x.get("full_share_fail_before_medsucc", np.nan)
                        r[f"{det}_fa_full15"] = x.get("full_false_alarm_rate_any", np.nan)
                rows.append(dict(r, **tr))
    R = pd.DataFrame(rows)
    R.to_csv(C.RES / "report_table.csv", index=False, float_format="%.6g")
    return R


def window_check_cross(tags):
    """results/an/window_check.{csv,md} + window_check_folds.csv for EVERY set with current in-domain predictions:
    per-set window checks that are missing or older than the set's cohort stamp are (re)computed from the saved
    predictions (scripts/wm_an_window_check.py), then the per-set files are concatenated."""
    import wm_an_window_check as W
    have = []
    for t in tags:
        if C.indomain_state(t) != "current" or not ((C.PRED / t / "B").exists() or (C.PRED / t / "A").exists()):
            continue
        p = C.RES / t / "window_check.csv"
        if (not p.exists() or p.stat().st_mtime < (C.RES / t / "indomain_cohort.json").stat().st_mtime
                or "actprobe_pooled" not in pd.read_csv(p, nrows=1)):
            if t.endswith("_ovfar"):
                continue      # training-free only: no ActProbe to check
            subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_window_check.py"), t], check=True,
                           stdout=subprocess.DEVNULL)
        if p.exists():
            have.append(t)
    if not have:
        return
    A = pd.concat([pd.read_csv(C.RES / t / "window_check.csv") for t in have])
    A.to_csv(C.RES / "window_check.csv", index=False, float_format="%.6g")
    (C.RES / "window_check.md").write_text("\n".join(W.md_table(A, "Window check, all sets with current in-domain "
                                                                  "predictions")) + "\n")
    pd.concat([pd.read_csv(C.RES / t / "window_check_folds.csv").assign(tag=t) for t in have
               if (C.RES / t / "window_check_folds.csv").exists()]).to_csv(C.RES / "window_check_folds.csv", index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args()
    # one final render at a time (campaign scripts of different arms and the pi0.5 chain all end here); the lock is
    # inherited by the subprocesses (matrix, transfers) through the environment
    with C.FileLock("final"):
        run(a)


def run(a):
    main_, sens, absent, stems = tag_lists()
    tags = main_ + sens
    absent_names = [f"{s} (Cosmos3-Edge arm B)" if s == "c3B" else s for s in absent]
    subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_summary.py"), *tags,
                    *(["--absent", *absent_names] if absent else [])], check=True, stdout=subprocess.DEVNULL)
    import wm_an_transfer as T
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        T.write_summary()
    for st in REF_STEMS:       # per-set report of the reference sets (renders from the feature set; no training)
        if exists(st):
            for stage in ["completeness", "policy", "indomain-check"]:
                subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_report.py"), st, "--stage", stage],
                               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if st in main_ or st == "pi05_lw":
                stems = stems + [st]
    for st in stems + [x for x in SUMMARY_ONLY_STEMS if exists(f"{x}_env7")]:
        if (C.RES / st / "completeness.json").exists() and (C.RES / st / "policy_summary.csv").exists():
            subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_report.py"), st, "--stage", "summary"],
                           check=True, stdout=subprocess.DEVNULL)
    # cross-policy transfer matrix: computes only missing / stale pairs (e.g. a new arm with trained models), renders
    # results/an/transfer_matrix.{csv,md} and figures/F8_transfer_matrix
    subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_matrix.py"), "--compute-missing"], check=True,
                   stdout=subprocess.DEVNULL)
    with contextlib.redirect_stdout(io.StringIO()):
        T.write_summary()       # again: the matrix may have added transfer pairs
    window_check_cross(main_ + sens)
    roles = {t: "main" for t in main_}
    roles.update({t: "sensitivity" for t in sens})
    R = report_table(main_ + sens, roles)
    if not a.no_figures:
        subprocess.run([PY, "-W", "ignore", str(C.REPO / "scripts/wm_an_figures.py"), "pi0_released", "smolvla_lw",
                        PI05, "c3A", "c3B", "smS", "lwL",
                        *[x for x in OPTIONAL_STEMS if exists(f"{x}_env7")], "--out", str(C.REPO / "figures")], check=True,
                       stdout=subprocess.DEVNULL)
    print(f"rendered: results/an/summary.md ({len(tags)} sets; no data yet: {', '.join(absent) or 'none'}), "
          f"results/an/summary_transfer.md, results/an/report_table.csv ({len(R)} rows), "
          + ", ".join(f"results/an/{s}/summary.md" for s in stems) + ", results/an/transfer_matrix.{csv,md}" + ("" if a.no_figures else ", figures/F1-F8"))


if __name__ == "__main__":
    main()
