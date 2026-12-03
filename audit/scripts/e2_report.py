"""[exp-E2] Report of the E2 test run (reads results/method_safe/eval/*.csv; computes nothing new from scores).
Usage: python -B scripts/e2_report.py [<eval_dir>]  -> <eval_dir>/../e2_report.md (results/method_safe/e2_report.md)"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
ED = Path(sys.argv[1]) if len(sys.argv) > 1 else RUN / "results/method_safe/eval"
cells = pd.read_csv(ED / "e2_cells.csv")
diff = pd.read_csv(ED / "e2_diffs.csv")
far = pd.read_csv(ED / "e2_far_per_task.csv")
secs = pd.read_csv(ED / "e2_seconds.csv")
meta = json.load(open(ED / "e2_run_meta.json"))
cfg = json.load(open(RUN / meta["config"])) if not Path(meta["config"]).is_absolute() else json.load(open(meta["config"]))
prov = cells.provenance.iloc[0]
P = lambda x: "" if pd.isna(x) else f"{100 * x:.1f}"  # noqa: E731

NAMES = {
    "stack_shrunk_hs|composed": "**stack_shrunk_hs + prior (FROZEN METHOD)**",
    "stack_shrunk_hs|evidence": "stack_shrunk_hs, evidence alone",
    "stack_shrunk|composed": "stack_shrunk (no hidden states) + prior",
    "stack_shrunk|evidence": "stack_shrunk (no hidden states), evidence alone",
    "stack_lstm_target|composed": "VARIANT: stack shrunk to SAFE-LSTM + prior",
    "stack_lstm_target|evidence": "VARIANT: stack shrunk to SAFE-LSTM, evidence alone",
    "safe_lstm": "SAFE-LSTM (round 4, SAFE's code)",
    "safe_mlp": "SAFE-MLP (round 4, SAFE's sweep + selection)",
    "mahala": "Mahalanobis (round 4, SAFE's sweep + selection)",
    "consistency (STAC-Single)": "consistency score (STAC-Single)",
    "lookup table": "lookup table (train failure rate)",
    "lookup + STAC (round 4 composed)": "lookup table + STAC-Single (round 4 composed)",
}
order = list(NAMES)
main = cells[cells.row.isin(order)]
m = main.groupby(["row", "split"]).agg(["mean", "std"]).reset_index() if False else None
cols = ["paper", "run_q25", "run_q50", "same_task_safecut", "fcp_far", "fcp_far_task_sd", "fcp_far_task_max"]
g = main.groupby(["row", "split"])[cols]
mu, sd = g.mean(), g.std()

L = [f"# E2: the shrunk-stack method on SAFE's own benchmark (pi0-FAST, LIBERO-10) -- {prov}", "",
     f"Run: scripts/e2_eval.py, commit {meta['commit']}, config `{meta['config']}` (sha256 "
     f"{meta['config_sha256'][:16]}), total {meta['seconds_total']:.0f} s, bootstrap {meta['nb']} draws. "
     "SAFE's three seeds; test = SAFE's val_seen (7 seen tasks, 140 rollouts) and val_unseen (3 unseen tasks, 150 "
     "rollouts); every method row fitted on SAFE's train split only (210 rollouts). Values in %.", "",
     f"Hidden-state member chosen in development (train-only): `{cfg['hs_choice']['member']}` "
     f"({', '.join(f'{k} {100*v:.1f}' for k, v in cfg['hs_choice']['dev_means'].items())}; mean cross-fitted "
     "same-task AUROC q .25).", "",
     "## 1. Main table (seed means +- sd over the 3 seeds)", "",
     "| detector | SAFE metric seen | SAFE metric unseen | same-task q .25 seen / unseen | q .50 seen / unseen | "
     "same-task @ SAFE cut seen / unseen | FCP false alarms seen / unseen | per-task FA sd seen / unseen | worst task seen / unseen |",
     "|---|---|---|---|---|---|---|---|---|"]


def v(r, sp, c, s=False):
    try:
        x = (sd if s else mu).loc[(r, sp), c]
    except KeyError:
        return ""
    return P(x)


for r in order:
    if r not in set(main.row):
        continue
    L.append(f"| {NAMES[r]} | {v(r, 'val_seen', 'paper')} +- {v(r, 'val_seen', 'paper', True)} | "
             f"{v(r, 'val_unseen', 'paper')} +- {v(r, 'val_unseen', 'paper', True)} | "
             f"{v(r, 'val_seen', 'run_q25')} / {v(r, 'val_unseen', 'run_q25')} | "
             f"{v(r, 'val_seen', 'run_q50')} / {v(r, 'val_unseen', 'run_q50')} | "
             f"{v(r, 'val_seen', 'same_task_safecut')} / {v(r, 'val_unseen', 'same_task_safecut')} | "
             f"{v(r, 'val_seen', 'fcp_far')} / {v(r, 'val_unseen', 'fcp_far')} | "
             f"{v(r, 'val_seen', 'fcp_far_task_sd')} / {v(r, 'val_unseen', 'fcp_far_task_sd')} | "
             f"{v(r, 'val_seen', 'fcp_far_task_max')} / {v(r, 'val_unseen', 'fcp_far_task_max')} |")
L += ["", "Same-task metrics are identical for 'evidence' and 'composed' up to ties (the prior is constant within a "
      "task). FCP = SAFE's functional conformal alarm at alpha 0.2 calibrated on val_seen successes (SAFE's / round 4's "
      "procedure, the same for every row; in-sample on seen tasks); per-task FA sd over tasks with >= 5 successes; "
      "worst task = highest per-task false-alarm rate (mean over seeds of the per-seed maximum).", "",
      "## 2. Differences to SAFE-LSTM and SAFE-MLP (bootstrap 95 % intervals; seed mean and per seed)", ""]
MET = {"paper": "SAFE metric", "run_q25": "same-task q .25", "run_q50": "same-task q .50",
       "same_task_safecut": "same-task @ SAFE cut"}
for ref in [x for x in ["safe_lstm", "safe_mlp", "consistency (STAC-Single)"] if x in set(diff.ref)]:
    L += [f"### minus {NAMES[ref]}", "", "| row | metric | split | seed mean [rollouts] [tasks] | seed 0 | seed 1 | seed 2 |",
          "|---|---|---|---|---|---|---|"]
    for r in [x for x in order if "|" in x]:
        for k in MET:
            for sp in ["val_seen", "val_unseen"]:
                d = diff[(diff.row == r) & (diff.ref == ref) & (diff.metric == k) & (diff.split == sp)]
                if d.empty:
                    continue
                def f(seed, by):
                    q = d[(d.seed == seed) & (d.bootstrap_over == by)]
                    return q.iloc[0] if len(q) else None
                a, b = f("mean", "rollout"), f("mean", "task")
                per = []
                for s in ["0", "1", "2"]:
                    q = f(s, "rollout")
                    per.append(f"{100*q['diff']:+.1f} [{100*q.lo:+.1f}, {100*q.hi:+.1f}]" if q is not None else "")
                L.append(f"| {NAMES[r]} | {MET[k]} | {sp} | {100*a['diff']:+.1f} [{100*a.lo:+.1f}, {100*a.hi:+.1f}] "
                         f"[{100*b.lo:+.1f}, {100*b.hi:+.1f}] | " + " | ".join(per) + " |")
    L.append("")

# per-seed table for the main rows
L += ["## 3. Per seed (SAFE metric / same-task q .25)", "", "| detector | split | seed 0 | seed 1 | seed 2 |", "|---|---|---|---|---|"]
for r in order:
    for sp in ["val_seen", "val_unseen"]:
        q = main[(main.row == r) & (main.split == sp)].sort_values("seed")
        if q.empty:
            continue
        L.append(f"| {NAMES[r]} | {sp} | " + " | ".join(f"{P(a)} / {P(b)}" for a, b in zip(q.paper, q.run_q25)) + " |")

# diagnostic member rows
mem = cells[cells.row.str.contains("::member::")]
if len(mem):
    L += ["", "## 4. Diagnostic: members of the frozen stacks alone (full-train fits; not separately frozen methods)", "",
          "| stack :: member | SAFE metric seen / unseen | same-task q .25 seen / unseen | q .50 seen / unseen |", "|---|---|---|---|"]
    gm = mem.groupby(["row", "split"])[["paper", "run_q25", "run_q50"]].mean()
    for r in sorted(set(mem.row)):
        def w(sp, c):
            try:
                return P(gm.loc[(r, sp), c])
            except KeyError:
                return ""
        L.append(f"| {r} | {w('val_seen', 'paper')} / {w('val_unseen', 'paper')} | {w('val_seen', 'run_q25')} / "
                 f"{w('val_unseen', 'run_q25')} | {w('val_seen', 'run_q50')} / {w('val_unseen', 'run_q50')} |")

# stack weights
L += ["", "## 5. Fitted stacks (train split): ridge penalty and weights per seed / protocol", "",
      "| row | seed | protocol | lambda | weights (members in config order) | seconds |", "|---|---|---|---|---|---|"]
for r, spec in cfg["method_rows"].items():
    for s in [0, 1, 2]:
        for p in ["seen", "unseen"]:
            fp = ED / "scores" / f"fit_{r}_s{s}_{p}.json"
            if fp.exists():
                fi = json.load(open(fp))
                sec = secs[(secs.row == r) & (secs.seed == s) & (secs.protocol == p)].seconds
                L.append(f"| {r} ({'+'.join(spec['members'])}) | {s} | {p} | {fi['lam']:g} | "
                         f"{', '.join(f'{x:.3f}' for x in fi['w'])} | {sec.iloc[0]:.0f} |")

# Q33
def dd(r, ref, k, sp):
    d = diff[(diff.row == r) & (diff.ref == ref) & (diff.metric == k) & (diff.split == sp) & (diff.seed == "mean")]
    a = d[d.bootstrap_over == "rollout"].iloc[0]
    b = d[d.bootstrap_over == "task"].iloc[0]
    return f"{100*a['diff']:+.2f} [rollouts {100*a.lo:+.1f}, {100*a.hi:+.1f}] [tasks {100*b.lo:+.1f}, {100*b.hi:+.1f}]"


R = "stack_shrunk_hs|composed"
if R in set(diff.row) and "safe_lstm" in set(diff.ref):
    L += ["", "## 6. Q33 laid out (numbers only; verdict by the lead)", "",
          "Q33: 'With hidden states added: composed score within +-1.5 of SAFE-LSTM on SAFE's metric on seen tasks "
          "(92.7) and not above it on unseen tasks (83.7); same-task metric 1-4 points above SAFE-LSTM.'", "",
          f"- (a) SAFE metric, seen: method {v(R, 'val_seen', 'paper')} vs SAFE-LSTM {v('safe_lstm', 'val_seen', 'paper')}; "
          f"difference {dd(R, 'safe_lstm', 'paper', 'val_seen')}",
          f"- (b) SAFE metric, unseen: method {v(R, 'val_unseen', 'paper')} vs SAFE-LSTM {v('safe_lstm', 'val_unseen', 'paper')}; "
          f"difference {dd(R, 'safe_lstm', 'paper', 'val_unseen')}",
          f"- (c) same-task still-running AUROC q .25: seen {dd(R, 'safe_lstm', 'run_q25', 'val_seen')}; "
          f"unseen {dd(R, 'safe_lstm', 'run_q25', 'val_unseen')}",
          f"- (c') q .50: seen {dd(R, 'safe_lstm', 'run_q50', 'val_seen')}; unseen {dd(R, 'safe_lstm', 'run_q50', 'val_unseen')}",
          f"- (c'') same-task at SAFE's cut (round 4's same-task number): seen {dd(R, 'safe_lstm', 'same_task_safecut', 'val_seen')}; "
          f"unseen {dd(R, 'safe_lstm', 'same_task_safecut', 'val_unseen')}"]
pc = cells[cells.row == "safe_lstm"][["seed", "split", "n", "n_fail", "pairs_q25", "pairs_q50"]]
L += ["", "## 7. Notes", "",
      "- Same-task pairs per seed (failure-success pairs inside one task, still running at the cut): "
      + "; ".join(f"s{int(r.seed)} {r.split}: q .25 {int(r.pairs_q25)}, q .50 {int(r.pairs_q50)}" for r in pc.itertuples())
      + ". The q .50 cells rest on 23-528 pairs; per-seed same-task intervals are wide.",
      "- Hidden-state member: chosen by the registered train-only rule (results/method_safe/dev/e2_dev.md). Its configuration "
      "(Mahalanobis on pre_logits mean, cumsum false; SAFE's default is cumsum true) is the one SAFE's selection rule picked "
      "in round 4 on val_seen of these seeds, i.e. one test-informed hyper-parameter enters the frozen method through it. "
      "The same holds for the SAFE-LSTM member of the variant row (`encoded` features, matched to the published row) and "
      "for SAFE-MLP's configuration. No E2 choice was made on test data.",
      "- FCP rows calibrate on val_seen successes (SAFE's procedure): on seen tasks this is in-sample for every row.",
      "- 'stack_lstm_target' is a variant (shrinkage target SAFE-LSTM), not the frozen method."]
(ED.parent / "e2_report.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
