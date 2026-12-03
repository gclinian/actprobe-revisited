"""[exp-Q50] Feasibility of the fixed calibration-cell rules on ActProbe's released data (counts only: no score is
read, no standardised number is computed). For every (setting, protocol, fold, role, task) cell and k in {5, 10, 20}:
number of successes, number of calibration episodes under the rule (k if >= k + 5 successes, else all but 5), and for
cells with <= 5 successes whether the pooled rule is defined (some other task of the same (setting, fold, role) has
calibration episodes).

  nice -n 15 env/bin/python -B scripts/q50_feasibility.py
Out: results/method/q50_feasibility.json (and a printed table)
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import sys  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402

KS = (5, 10, 20)


def main():
    out = dict(cells={}, summary={}, episodes={})
    for b in L.SETTINGS:
        recd = L.records(b)
        for prot in L.PROTOCOLS:
            R = L.roles_full(b, prot)
            succ = L.success_cells(b, prot, R, recd)
            # episodes and successes per cell
            ne = Counter()
            for f, fx in R.items():
                for role in ("val", "test"):
                    for i in fx[role]:
                        ne[(b, f, role, recd[i]["task_id"])] += 1
            for role in ("val", "test"):
                keys = [k for k in succ if k[2] == role]
                e_ = np.array([ne[k] for k in keys])
                s_ = np.array([len(succ[k]) for k in keys])
                out["episodes"][f"{b}|{prot}|{role}"] = dict(
                    n_folds=len(R), n_cells=len(keys), eps_median=float(np.median(e_)), eps_min=int(e_.min()),
                    eps_max=int(e_.max()), succ_median=float(np.median(s_)), succ_min=int(s_.min()), succ_max=int(s_.max()))
            for k in KS:
                plan = L.cell_plan(succ, k)
                for role in ("val", "test"):
                    keys = [c for c in plan if c[2] == role]
                    kinds = Counter(plan[c]["kind"] for c in keys)
                    imp = [c for c in keys if not plan[c]["possible"]]
                    groups_none = sorted({c[1] for c in keys
                                          if all(plan[o]["n_cal"] == 0 for o in keys if o[1] == c[1])})
                    n_cal = np.array([plan[c]["n_cal"] for c in keys])
                    out["summary"][f"{b}|{prot}|{role}|k{k}"] = dict(
                        n_cells=len(keys), full_k=kinds["full_k"], all_but_5=kinds["all_but_5"],
                        pooled_other_tasks=kinds["pooled_other_tasks"], pooled_rule_undefined=len(imp),
                        folds_without_any_calibration=groups_none, n_cal_median=float(np.median(n_cal)),
                        n_cal_mean=float(n_cal.mean()), n_removed=int(n_cal.sum()))
                    for c in keys:
                        out["cells"][f"k{k}|{'|'.join(map(str, c))}"] = plan[c]
    p = L.RUN / "results/method/q50_feasibility.json"
    p.write_text(json.dumps(out, indent=1))
    print("setting | prot | role | k | cells | full k | all-but-5 | pooled | pooled UNDEFINED | folds w/o any calibration "
          "| mean n_cal | removed")
    for key, v in out["summary"].items():
        b, prot, role, k = key.split("|")
        print(f"{L.SHORT[b]} | {prot} | {role} | {k} | {v['n_cells']} | {v['full_k']} | {v['all_but_5']} | "
              f"{v['pooled_other_tasks']} | {v['pooled_rule_undefined']} | {','.join(v['folds_without_any_calibration']) or '-'}"
              f" | {v['n_cal_mean']:.1f} | {v['n_removed']}")


if __name__ == "__main__":
    main()
