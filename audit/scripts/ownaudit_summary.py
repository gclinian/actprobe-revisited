"""F-audit A6: results/own/audit/summary.md from metrics_summary.csv, bootstrap.csv, alarms_*.csv, sanity.md,
taskid_*.json, counts and run results (format of results/audit_CV/summary.md, scripts/cv_summary.py).
Usage: python -B scripts/ownaudit_summary.py
"""
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import ownaudit_lib  # noqa: E402

L = ownaudit_lib.install()
sys.path.insert(0, str(O.RUN / "src"))
from apdata import common as AC  # noqa: E402

DETS = ownaudit_lib.PROBES + ownaudit_lib.BASELINES
NAMES = {"full": "ActProbe full", "feat_only": "ActProbe action-only", "lang_only": "ActProbe embedding-only",
         "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM", "task_prior": "task prior", "step_index": "step index",
         "tce": "TCE (raw)", "stac_single": "STAC-Single (cumsum TCE)", "acm": "ACM (signed)",
         "samp_var": "sample variance", "samp_var_cum": "sample variance cumsum", "stac_multi": "STAC multi-sample",
         "stac_energy": "STAC energy (B=5)", "instr_gap": "instruction gap (signed)",
         "hs0_logreg": "first-call hidden-state LR", "init_knn": "init-state k-NN (seen only)"}
DIFF_SHOW = [("full - task_prior", ["PAPER"]), ("full - stac_single", ["PAPER", "RUN"]),
             ("safe_mlp - stac_single", ["PAPER", "RUN"]), ("safe_lstm - stac_single", ["PAPER", "RUN"]),
             ("samp_var_cum - stac_single", ["PAPER", "RUN"]), ("stac_multi - stac_single", ["PAPER", "RUN"]),
             ("stac_energy - stac_single", ["PAPER", "RUN"]), ("full - feat_only", ["PAPER", "RUN"]),
             ("hs0_logreg - init_knn", ["FIRST_W"])]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def isn(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def main():
    global DETS
    interim_tf = "--training-free" in sys.argv
    if interim_tf:
        DETS = list(ownaudit_lib.BASELINES)
        L.BENCHMARKS = [x for x in L.BENCHMARKS if "@" not in x]   # virtual settings carry only probes of their own
    ms = {}
    for r in csv.DictReader((O.AUD / "metrics_summary.csv").open()):
        ms[(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])] = r
    bs = list(csv.DictReader((O.AUD / "bootstrap.csv").open())) if (O.AUD / "bootstrap.csv").exists() else []
    al = list(csv.DictReader((O.AUD / "alarms_agg.csv").open())) if (O.AUD / "alarms_agg.csv").exists() else []
    th = list(csv.DictReader((O.AUD / "alarms_thirds.csv").open())) if (O.AUD / "alarms_thirds.csv").exists() else []
    info = json.loads((O.DS / "audit_info.json").read_text())
    sets = L.BENCHMARKS
    bc = O.AUD / "bootstrap_check.txt"
    NBOOT = bc.read_text().split()[0].replace("n_boot=", "") + " resamples" if bc.exists() else "n/a"
    recs, crashed = AC.read_records(AC.CAMPAIGN)

    def val(b, p, d, w, s, pool):
        r = ms.get((b, p, d, w, s, pool))
        if r is None:
            return float("nan"), float("nan"), float("nan"), None
        return num(r["mean"]), num(r["sd"]), num(r["ens"]), r

    def fmt(b, p, d, w, s, pool, with_ens=True, with_sd=True):
        m, sd, e, r = val(b, p, d, w, s, pool)
        if isn(m):
            return "n/a"
        if d in L.PROBES:
            out = f"{100*m:.1f}" + (f" ± {100*sd:.1f}" if with_sd and not isn(sd) else "")
            if with_ens and not isn(e):
                out += f" ({100*e:.1f})"
            if r and r["complete"] != "True":
                out += "*"
            return out
        return f"{100*m:.1f}"

    res = list((O.AUD / "runs").glob("*/*/*/seed*/result.json"))
    secs = [json.loads(p.read_text())["train_seconds"] for p in res]
    tsp = O.AUD / "train_settings.json"
    trained = json.loads(tsp.read_text())["train"] if tsp.exists() else [x for x in sets if "@" not in x]
    res = [p for p in res if p.parts[-5] in trained]
    secs = [json.loads(p.read_text())["train_seconds"] for p in res]
    n_exp = len([x for x in trained if x in sets]) * 10 * 3 * len(L.PROBES)
    interim = info["n_episodes"] < 4000
    LIMITS = ", ".join(f"{b}: {v['n_calls_limit']}" for b, v in info["limits"].items())
    out = ["# Experiment F-audit (own SmolVLA nominal-LIBERO rollouts) -- summary" +
           (" (training-free detectors only)" if interim_tf else ""), "",
           ("**INTERIM** -- " if interim else "") +
           f"Data: {info['n_episodes']} of 4,000 planned episodes (dataset built {info['built']}; campaign had "
           f"{len(recs)} finished records when this summary was written, {time.strftime('%Y-%m-%d %H:%M')}). "
           f"Twin pairs (both noise seeds of one initial state): {info['twins'].get('pairs', 0)}. "
           "Counts per suite / task: counts.md. Repeatability: ../repeatability.md.",
           f"Runs: {len(res)} / {n_exp} probe trainings (ActProbe 3 variants + SAFE-MLP + SAFE-LSTM, 3 seeds, "
           f"trained settings {trained} x 10 folds; queue trimmed by the lead at 10:00: the other suites are evaluated with the "
           f"all40-trained probes, columns / sections `all40@<suite>` = 'all40-trained, evaluated on <suite>'; deterministic "
           f"detectors there = the suite's own); summed train time {sum(secs)/3600:.1f} GPU-process-h.",
           "AUROC x100 (failure = positive). Every pair is formed inside one test fold and one model seed; folds "
           "aggregated by pair counts (experiment C's code: cv_lib / cv_metrics). Probes: mean ± sd (ddof=1) over "
           "model seeds 0-2, seed ensemble in parentheses (* = some fold missing). Deterministic detectors: one value. "
           "PAPER = pooled / all episodes / c = ceil(0.25 T_g); RUN = same window, same-task pairs, episodes still "
           "running at the cutoff (L >= c), probe ties within 1e-6 = 0.5. T_g = the suite's step limit in policy calls "
           f"({LIMITS}); failures always run to "
           "the limit. Settings = suites with >= 20 failures and >= 20 successes + all40. Seen protocol: 5 folds over "
           "(task, initial state) groups (twins together), stratified by task and the group's outcome pattern; "
           "unseen: 2 held-out tasks per suite fold (all40: 8 = union). Generated by scripts/ownaudit_summary.py.", "",
           "Feature space and detector notes: action features in real action units (chunks_env = the actions sent to "
           "env.step; the normalised space is also stored, not used). Rows of the logged chunks: 0 = requested "
           "instruction, noise eps0 (executed); 1 = empty instruction, same eps0; 2-5 = requested instruction with "
           "fresh noise eps1..eps4 drawn per call from the episode's generator (src/aprollout/rollout_nominal.py "
           "ROW_LAYOUT, src/vlafd/policy_smolvla.py). `stac_multi` = cumsum of the mean squared distance over the 25 "
           "sample pairs (previous call [10:] vs current call [:40]) -- our simple multi-sample version of STAC, not "
           "the paper's statistic. `stac_energy` = cumsum of the energy distance between the 5 samples of the previous "
           "call ([10:50], 280-d) and of the current call ([0:40]): a hyperparameter-free MMD-type version of STAC "
           "with B = 5 samples (the STAC paper uses an RBF-kernel MMD or KDE-KL with B = 32-256). Hidden state "
           "(SAFE, first-call LR) = row 0's concatenated mean-pooled prefix outputs [agent-view image tokens, wrist "
           "image tokens, language tokens] (2880-d): no logged vector pools the whole prefix (the 4th duplicates the "
           "language vector); SAFE trained with the repo code, input_dim 1024 -> 2880 patched. Signs of `acm` and "
           "`instr_gap` from the train split. `init_knn`: failure rate of the 5 nearest TRAIN initial states of the "
           "same task (initial positions of all movable objects); seen only.", ""]
    cells = [(b, p) for b in sets for p in L.PROTOCOLS]
    for title, key in [("PAPER (pooled / all / q=0.25)", ("q025", "all", "pooled")),
                       ("RUN (within / atrisk / q=0.25)", ("q025", "atrisk", "within")),
                       ("FIRST CALL pooled (c = 1)", ("first_call", "all", "pooled")),
                       ("FIRST CALL same-task (c = 1, within / all)", ("first_call", "all", "within"))]:
        for mode in ["mean", "ens"]:
            out += [f"## Cross-setting table: {title}, probes = {'seed mean' if mode == 'mean' else 'seed ensemble'}",
                    "", "| detector | " + " | ".join(f"{O.SHORT.get(b, b)} {p}" for b, p in cells) + " |",  # all40@x = all40-trained on x
                    "|---|" + "---|" * len(cells)]
            for d in DETS:
                vals = []
                for b, p in cells:
                    m, sd, e, r = val(b, p, d, *key)
                    vals.append(e if (mode == "ens" and d in L.PROBES) else m)
                out.append(f"| {d} | " + " | ".join("n/a" if isn(v) else f"{100*v:.1f}" for v in vals) + " |")
            out.append("")
    # pair counts
    out += ["## Pairs / tasks contributing (q = 0.25 window)", "",
            "| setting | protocol | test n_fail / n_succ | PAPER pairs | of which same-task | RUN n_fail / n_succ | "
            "RUN pairs | tasks contributing (task-fold units) |", "|---|---|---|---|---|---|---|---|"]
    for b, p in cells:
        r = ms.get((b, p, "task_prior", "q025", "all", "pooled"))
        r2 = ms.get((b, p, "task_prior", "q025", "atrisk", "within"))
        if r and r2:
            out.append(f"| {b} | {p} | {r['n_fail']} / {r['n_succ']} | {int(num(r['n_pairs']))} | "
                       f"{int(num(r['n_within_pairs']))} | {r2['n_fail']} / {r2['n_succ']} | {int(num(r2['n_pairs']))} | "
                       f"{r2['n_tasks_within']} ({r2['n_task_folds_within']}) |")
    out.append("")
    # task identification
    out += ["## Task identification from the first-call hidden state (seen folds; multinomial LR)", ""]
    for b in sets:
        p = O.AUD / f"taskid_{b}.json"
        if p.exists():
            j = json.loads(p.read_text())
            out.append(f"- {b}: accuracy {100*j['acc_pooled']:.1f} % ({j['n_correct']}/{j['n_test']}), "
                       f"{j['n_tasks']} tasks, chance {100*j['chance']:.1f} %, majority {100*j['majority_baseline']:.1f} %")
    out.append("")
    sweep_w = [w for w in L.WINDOWS if w != "official_q25"]
    for b in sets:
        for p in L.PROTOCOLS:
            out += [f"## {b} / {p}" + (f" ({O.label(b)}; deterministic detectors = the suite's own)" if "@" in b else ""), ""]
            out += ["| detector | PAPER | RUN | first call pooled | first call same-task | pooled atrisk q25 | "
                    "within all q25 | official_q25 pooled (test-fold T_g) |", "|---|---|---|---|---|---|---|---|"]
            for d in DETS:
                out.append(f"| {d} | {fmt(b,p,d,'q025','all','pooled')} | {fmt(b,p,d,'q025','atrisk','within')} | "
                           f"{fmt(b,p,d,'first_call','all','pooled')} | {fmt(b,p,d,'first_call','all','within')} | "
                           f"{fmt(b,p,d,'q025','atrisk','pooled')} | {fmt(b,p,d,'q025','all','within')} | "
                           f"{fmt(b,p,d,'official_q25','all','pooled')} |")
            sw_d = ["full", "feat_only", "safe_mlp", "safe_lstm", "stac_single", "stac_energy", "stac_multi",
                    "samp_var_cum", "tce", "hs0_logreg", "init_knn"]
            out += ["", "RUN (within / atrisk) by window (q = fraction of T_g; k = fixed number of calls):", "",
                    "| detector | " + " | ".join(sweep_w) + " |", "|---|" + "---|" * len(sweep_w)]
            for d in sw_d:
                out.append(f"| {d} | " + " | ".join(fmt(b, p, d, w, "atrisk", "within", True, False) for w in sweep_w) + " |")
            pr = []
            for w in sweep_w:
                rr = ms.get((b, p, "task_prior", w, "atrisk", "within"))
                pr.append(f"{int(num(rr['n_pairs']))}/{rr['n_tasks_within']}" if rr else "")
            out.append("| same-task pairs / tasks | " + " | ".join(pr) + " |")
            out += ["", "PAPER (pooled / all) by window:", "",
                    "| detector | " + " | ".join(sweep_w) + " |", "|---|" + "---|" * len(sweep_w)]
            for d in ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm", "task_prior", "step_index"] + sw_d[4:]:
                out.append(f"| {d} | " + " | ".join(fmt(b, p, d, w, "all", "pooled", True, False) for w in sweep_w) + " |")
            out.append("")
            rows = [x for x in bs if x["benchmark"] == b and x["protocol"] == p and x["kind"] == "diff"]
            if rows:
                mets = ["PAPER", "RUN", "RUN_q10", "RUN_q50", "FIRST_W"]
                out += [f"Paired differences (point [episode/group 95 %] [task-cluster 95 %]), x100, {NBOOT}:", "",
                        "| difference | scores | " + " | ".join(mets) + " |", "|---|---|" + "---|" * len(mets)]
                for dn, _ in DIFF_SHOW:
                    for ss in ["ens", "0"]:
                        cs = []
                        for m in mets:
                            x = next((y for y in rows if y["detector"] == dn and y["seedset"] == ss and y["metric"] == m), None)
                            cs.append("" if x is None else f"{100*num(x['point']):+.1f} [{100*num(x['ep_lo']):+.1f}, "
                                      f"{100*num(x['ep_hi']):+.1f}] [{100*num(x['task_lo']):+.1f}, {100*num(x['task_hi']):+.1f}]")
                        if any(cs):
                            out.append(f"| {dn} | {'ensemble' if ss == 'ens' else 'seed 0'} | " + " | ".join(cs) + " |")
                out.append("")
            arows = [x for x in al if x["benchmark"] == b and x["protocol"] == p]
            if arows:
                out += ["Alarms at alpha = 0.15 (global conformal threshold from validation successes; mean over folds; "
                        "probes mean ± sd over seeds):", "",
                        "| detector | FPR % | TPR % | F1 | T-det | r(alarm rate, fail rate) Pearson/Spearman, units | "
                        "same-task informedness x100 | HV |", "|---|---|---|---|---|---|---|---|"]

                def a_(x, m, sc=1., nd=1):
                    mu, sd = num(x[m + "_mean"]), num(x[m + "_sd"])
                    if isn(mu):
                        return "n/a"
                    return f"{sc*mu:.{nd}f}" + ("" if isn(sd) else f" ± {sc*sd:.{nd}f}")
                for x in arows:
                    out.append(f"| {x['detector']} | {a_(x,'fpr015')} | {a_(x,'tpr015')} | {a_(x,'f1015')} | "
                               f"{a_(x,'tdet015',1,3)} | {a_(x,'pearson_units',1,2)} / {a_(x,'spearman_units',1,2)} | "
                               f"{a_(x,'informedness_within',100,1)} | {a_(x,'hypervolume',1,3)} |")
                out.append("")
            trows = [x for x in th if x["benchmark"] == b and x["protocol"] == p]
            if trows:
                out += ["Alarms by thirds of tasks sorted by failure rate (false-alarm rate on successes / detection "
                        "rate on failures, %, summed over folds and seeds; task failure-rate range in brackets):", "",
                        "| detector | easy third | middle third | hard third |", "|---|---|---|---|"]
                for d in sorted({x["detector"] for x in trows}, key=lambda s: [x["detector"] for x in trows].index(s)):
                    cs = []
                    for k in ["easy", "middle", "hard"]:
                        x = next((y for y in trows if y["detector"] == d and y["third"] == k), None)
                        cs.append("" if x is None else f"{100*num(x['false_alarm_rate']):.1f} / "
                                  f"{100*num(x['detection_rate']):.1f} [{num(x['fail_rate_lo']):.2f}-{num(x['fail_rate_hi']):.2f}]")
                    out.append(f"| {d} | " + " | ".join(cs) + " |")
                out.append("")
    sp = O.AUD / "sanity.md"
    if sp.exists():
        out += ["## Sanity checks (copy of sanity.md)", ""] + sp.read_text().splitlines()[1:]
    if interim_tf:
        out = [x for x in out if not any(x.startswith(f"| {d} |") for d in L.PROBES)
               and not any(x.startswith(f"| {d} - ") for d in L.PROBES)]
        out.insert(2, "Learned probes (ActProbe, SAFE) are NOT in this interim file: their GPU trainings were stopped "
                      "(lead's decision) and run once on the complete campaign.")
    (O.AUD / ("summary_interim.md" if interim_tf else "summary.md")).write_text("\n".join(out) + "\n")
    print("summary written", len(out), "lines")


if __name__ == "__main__":
    main()
