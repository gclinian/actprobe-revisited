"""[exp-P2F] Q59 self-test: the evaluation path of scripts/q59_eval.py (evaluate_cell) must reproduce the round-7
evaluation's SmolVLA LIBERO-10 numbers (token 928f258, results/method_own/eval/RESULT.json) from the stored scores
(results/method_own/eval/scores: stac_single, actprobe_ens, all_gbt) before anything is evaluated on pi0. No pi0
outcome is read (the pi0 store is only checked for the fields the metrics need).

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/q59_selftest.py

Compared (both protocols, LIBERO-10 cell, view 'all'): frontier level, points, differences vs every reference row
(primary / at 5 % / at 10 %, scene and task intervals); panel run25 / run50 / paper with their scene / task intervals
and the differences between rows. Not compared, with the reason: paper_prior (its task prior falls back to the pooled
training failure rate of ALL four suites for unseen tasks) and fpr / tpr / far_* (the round-7 panel calibrates the
alarm threshold on the validation successes of all four suites; a LIBERO-10-only evaluation calibrates on
LIBERO-10's) -- both are printed for information.
Output: results/method_own/q59/selftest.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

import q59_eval as Q  # noqa: E402
from q59_eval import E  # noqa: E402

SKIP = ("paper_prior", "fpr", "tpr", "far_sd", "far_max", "n_tasks_far", "PP")


def compare(mine, ref, path=""):
    md, n, miss = 0.0, 0, []
    if isinstance(mine, dict):
        for k, v in mine.items():
            if any(s in k for s in SKIP):
                continue
            if k not in ref:
                miss.append(path + "/" + k)
                continue
            a, b, c = compare(v, ref[k], path + "/" + k)
            md, n, miss = max(md, a), n + b, miss + c
    elif isinstance(mine, (list, tuple)):
        for j, (v, r) in enumerate(zip(mine, ref)):
            a, b, c = compare(v, r, f"{path}[{j}]")
            md, n, miss = max(md, a), n + b, miss + c
    elif isinstance(mine, (int, float)) and not isinstance(mine, bool):
        if not (isinstance(mine, float) and np.isnan(mine)):
            md, n = abs(float(mine) - float(ref)), 1
    return md, n, miss


def main():
    t0 = time.time()
    eps_all = Q.load_eps("smolvla")
    ref = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    allf = E.build_folds()
    sd = RUN / "results/method_own/eval/scores"
    saved = {"stac_single": E.load_scores(sd / "stac_single.npz"), "actprobe": E.load_scores(sd / "actprobe_ens.npz"),
             "all_gbt": E.load_scores(sd / "all_gbt.npz")}
    out = {}
    for prot in ("unseen", "seen"):
        folds = {f: {g: [i for i in allf[f][g] if i in eps_all] for g in ("train", "val", "test")}
                 for f in allf if f.startswith(prot)}
        rows = {r: {f: {i: S[f][i] for i in folds[f]["val"] + folds[f]["test"]} for f in folds} for r, S in saved.items()}
        st = Q.stac_rows(folds, eps_all)
        dst = max(float(np.max(np.abs(st[f][i] - rows["stac_single"][f][i]))) for f in folds for i in st[f])
        res, _ = Q.evaluate_cell(rows, folds, eps_all, prot=prot, suite="libero_10", si=0)
        res = Q.jsonable(res)
        rf = {r: ref["frontier"][prot]["all"][r]["libero_10"] for r in list(rows) + ["gate_timer"]}
        rp = {r: ref["panel"][r][prot]["all"]["libero_10"] for r in rows}
        cf = compare(res["frontier"], rf)
        cp = compare(res["panel"], rp)
        info = {r: dict(fpr_q59=res["panel"][r]["fpr"], fpr_round7=rp[r]["fpr"]) for r in rows}
        out[prot] = dict(frontier=dict(numbers=cf[1], max_abs_diff=cf[0], missing=cf[2][:10]),
                         panel=dict(numbers=cp[1], max_abs_diff=cp[0], missing=cp[2][:10]),
                         stac_variant_vs_saved_max_abs_diff=dst, fpr_information=info)
        print(f"{prot}: frontier {cf[1]} numbers max |diff| {cf[0]:.3g} (missing {len(cf[2])}); panel {cp[1]} numbers "
              f"max |diff| {cp[0]:.3g} (missing {len(cp[2])}); STAC variant vs saved {dst:.3g}; FAR info {info}", flush=True)
    # pi0 store: fields the metrics need (no outcome-dependent quantity is computed)
    p = Q.load_eps("pi0")
    need = ("uid", "task", "scene", "label", "n_calls", "length", "limit_calls", "tce", "acm", "campaign", "suite", "gpu")
    out["pi0_store_fields"] = dict(n=len(p), all_fields=all(all(k in e for k in need) for e in p.values()),
                                   limit_calls=sorted({e["limit_calls"] for e in p.values()}),
                                   max_n_calls=max(e["n_calls"] for e in p.values()))
    ok = all(out[pr]["frontier"]["max_abs_diff"] < 1e-9 and out[pr]["panel"]["max_abs_diff"] < 1e-9 and
             not out[pr]["frontier"]["missing"] and out[pr]["stac_variant_vs_saved_max_abs_diff"] == 0 for pr in ("unseen", "seen"))
    out["ok"] = ok
    out["seconds"] = round(time.time() - t0, 1)
    (Q.OUT / "selftest.json").write_text(json.dumps(Q.jsonable(out), indent=1) + "\n")
    print("SELFTEST", "ok" if ok else "FAILED", out["pi0_store_fields"])
    assert ok


if __name__ == "__main__":
    main()
