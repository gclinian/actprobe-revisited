"""[exp-R9S] Sanity: the D19 scores use no label. The screen fits every D19 variant on LABEL-STRIPPED fit episodes (a label
access would raise). Here each D19 variant is fitted again with the labels present but PERMUTED across the fit part,
and the scores are compared with the saved screen scores (scratch/r9/scores/<name>.pkl): identical -> no label used.
Development protocol, lock guard on.  Output: scratch/r9/sanity_d19.json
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

E, PR, ST, VR, V9 = R9.E, R9.PR, R9.ST, R9.VR, R9.V9


def main():
    lock, devd, rows, eps, inE = R9.load()
    d0 = ST.denied_count()
    twin = E.make_twin(eps, inE)
    out = {}
    for name in [n for n in V9.R9_VARIANTS if n.startswith("d19")]:
        saved = R9.loadsc(name)["scores"]
        mx = 0.0
        for prot in PR.PROTOCOLS:
            for j in (0, 1):
                fit = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] != j and r["campaign"] == 1]
                tgt = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] == j]
                perm = np.random.default_rng(5 + j).permutation([e["label"] for e in fit])
                fitp = [dict(e, label=int(p)) for e, p in zip(fit, perm)]
                v = VR.make(name)
                ctx = R9.Ctx(prot, j, twin, inE)
                v.fit(fitp, ctx)
                for e, s in zip(tgt, v.score([E.strip(e) for e in tgt], ctx)):
                    mx = max(mx, float(np.max(np.abs(np.asarray(s) - saved[prot][e["uid"]]))))
        out[name] = mx
    res = dict(max_abs_diff_permuted_labels_vs_stripped=out, denied=ST.denied_count() - d0,
               summary="fitted on label-stripped fit episodes in the screen (no KeyError); refitted with permuted labels: "
                       "max |score difference| " + ", ".join(f"{k} {v:.3g}" for k, v in out.items()))
    (RUN / "scratch/r9/sanity_d19.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    assert res["denied"] == 0


if __name__ == "__main__":
    main()
