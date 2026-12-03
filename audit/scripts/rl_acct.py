"""E9 (lead's addition 3, prediction Q7): accounting-model value for every composed detector.
counts() and pooled() are taken from scripts/acct_model.py (lead's script; its function definitions are extracted
with ast and executed WITHOUT its top-level code, which would write results/accounting/). Model value =
pooled(n_fail_g, n_succ_g, rho) with rho = the detector's own observed RUN (within / atrisk / q = 0.25) of the same
setting; compared to its observed PAPER (pooled / all / q = 0.25). Seen protocol only (the model assumes the
per-task failure rates are known, which is the seen-task prior b_g; on unseen folds comp_* has no task prior).
Q7: |observed PAPER - model| <= 2 points. Seed mean (as acct_model.py) and seed ensemble.
Usage: python -B scripts/rl_acct.py      Out: results/runlevel/acct_q7.csv
"""
import ast
import csv
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_common as R  # noqa: E402

src = (R.RUN / "scripts/acct_model.py").read_text()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
        or (isinstance(n, ast.FunctionDef) and n.name in ("counts", "pooled"))
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "R" for t in n.targets))]
ns = {}
os.chdir(R.RUN)              # acct_model.counts() uses the relative path 'results/audit_CV/'
exec(compile(ast.Module(body=keep, type_ignores=[]), "acct_model.py[counts,pooled]", "exec"), ns)
counts, pooled = ns["counts"], ns["pooled"]

ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
      for r in csv.DictReader((R.RL / "metrics_summary.csv").open())}
DETS = R.COMP + ["full", "feat_only", "stac_cumsum", "task_prior"] + list(R.EV_MODELS)
rows = []
for b in R.BENCHMARKS:
    nf, ns_ = counts(b)
    for det in DETS:
        for field in ["mean", "ens"]:
            rr = ms.get((b, "seen", det, "q025", "atrisk", "within"))
            pp = ms.get((b, "seen", det, "q025", "all", "pooled"))
            if rr is None or pp is None:
                continue
            f = "value" if rr["value"] not in ("", "nan") else field
            if f == "value" and field == "ens":
                continue
            run, pap = float(rr[f]), float(pp[f])
            if math.isnan(run):
                continue
            model = pooled(nf, ns_, max(run, 0.5))
            rows.append(dict(benchmark=b, detector=det, scores=("det" if f == "value" else field), run=run,
                             paper_observed=pap, model=model, diff=pap - model, q7_within_2=abs(pap - model) <= 0.02,
                             n_tasks=len(nf), n_fail=int(nf.sum()), n_succ=int(ns_.sum())))
with (R.RL / "acct_q7.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {R.RL / 'acct_q7.csv'} ({len(rows)} rows)")
