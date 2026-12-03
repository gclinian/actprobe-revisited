"""[exp-R9S] DIAGNOSTIC, NOT part of Q55: the harness's same-task still-running AUROC of two trivial label-free scores,
(i) 'number of calls elapsed' s_k = k and (ii) 'episode still running at call c' s_k = 1 for every call the episode has
(the episode is running at each of its own calls), at q = .25 / .50, per suite and protocol, computed with
src/method_own/metrics.pair_sums / stat on the development parts (as the screen). Expected 50 by construction: the window
is calls 0..min(L, c)-1, every failure runs to the step limit and every at-risk success has L >= c, so all windows end at
the same call. Output: scratch/r9/length_diag.json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import r9_screen as R9  # noqa: E402

MO, PR, ST = R9.MO, R9.PR, R9.ST


def main():
    lock, devd, rows, eps, inE = R9.load()
    d0 = ST.denied_count()
    scores = {"calls_elapsed": lambda e: np.arange(e["n_calls"], dtype=float),
              "still_running": lambda e: np.ones(e["n_calls"])}
    out = {}
    for nm, fn in scores.items():
        out[nm] = {}
        for prot in PR.PROTOCOLS:
            for s in R9.SUITES:
                ids = [u for u, r in rows.items() if r["suite"] == s and r["campaign"] == 1]
                parts = [[u for u in ids if rows[u][f"part_{prot}"] == j] for j in (0, 1)]
                for q in MO.QS:
                    bl, (up, pp) = MO.pair_sums([([fn(eps[u]) for u in p], [eps[u] for u in p]) for p in parts], q)
                    st = MO.stat(bl, "all")
                    out[nm][f"{prot}|{s}|q{int(q * 100)}"] = dict(auroc=st["value"], pairs=st["pairs"],
                                                                   pooled_q25=(100 * up / pp if q == 0.25 and pp else None))
    allv = [v["auroc"] for d in out.values() for v in d.values()]
    res = dict(diag=out, all_equal_50=bool(all(abs(x - 50.0) < 1e-12 for x in allv)), min=min(allv), max=max(allv),
               denied=ST.denied_count() - d0)
    (RUN / "scratch/r9/length_diag.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "diag"}, indent=1))
    pooled = {k: round(v["pooled_q25"], 2) for k, v in out["calls_elapsed"].items() if v["pooled_q25"] is not None}
    print("pooled (paper) AUROC q.25 of calls_elapsed, for contrast:", json.dumps(pooled))
    assert res["denied"] == 0


if __name__ == "__main__":
    main()
