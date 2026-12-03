"""[exp-P2F] Q61 (predictions.tsv, registered at 94de98e): false-alarm rates at the 15 % target with (i) the registered
threshold (validation successes of all four suites pooled) and (ii) a threshold per suite (that suite's validation
successes). No fit: saved per-call scores of the round-7 evaluation (results/method_own/eval/scores, token 928f258;
protocols seen R and unseen R) and of Q58 (results/method_own/q58/scores; unseen C and T).

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/q61_far_definition.py

Registered definition (scripts/e3_eval.panel, lines 512-518): for suite s, one calibration / target pair per fold f:
calibration = ALL validation episodes of fold f (folds[f]['val'], four suites), target = fold f's test episodes of
suite s; metrics.alarms: per pair tau = split-conformal (repo fcp_tau, alpha .15) on the q = .25 window maxima
(window = ceil(.25 x the suite's step limit in calls)) of the calibration SUCCESSES; alarm on a target episode iff its
window maximum >= tau; fpr = alarms on target successes / target successes, pooled over the five folds' pairs (episode
count); far_sd / far_max over tasks with >= 5 target successes. Four-suite mean ('mean4', e3_eval.panel lines
549-553) = arithmetic mean of the four suites' values (not pooled over episodes). The same mean is used for (ii).
(ii) differs only in calibration = fold f's validation episodes of suite s.
Per fold: the same with the single pair of fold f.
Output: results/method_own/q61_far_definition.{md,json}.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

import q58_eval as Q  # noqa: E402  (CPU, 1 thread; e3_eval imported as Q.E)
from q58_eval import E  # noqa: E402

MO = E.MO
SUITES = E.SUITES
KEYS = ("fpr", "tpr", "far_sd", "far_max", "n_tasks_far")
NAMES = dict(actprobe="ActProbe (ens)", all_gbt="all_gbt", stac_single="STAC-Single", all_stack="all_stack",
             safe_mlp="SAFE-MLP (ens)", safe_lstm="SAFE-LSTM (ens)")


def restrict(S, folds):
    return {f: {i: S[f][i] for i in folds[f]["val"] + folds[f]["test"]} for f in folds}


def far_cells(S, folds, eps_all, mode):
    out = {}
    for s in SUITES:
        pairs = []
        for f in folds:
            te = [i for i in folds[f]["test"] if eps_all[i]["suite"] == s]
            va = folds[f]["val"] if mode == "pooled" else [i for i in folds[f]["val"] if eps_all[i]["suite"] == s]
            pairs.append((f, (([S[f][i] for i in va], [eps_all[i] for i in va]), ([S[f][i] for i in te], [eps_all[i] for i in te]))))
        c = MO.alarms([p for _, p in pairs])
        c["per_fold"] = {f: MO.alarms([p])["fpr"] for f, p in pairs}
        c["per_fold_far_sd"] = {f: MO.alarms([p])["far_sd"] for f, p in pairs}
        out[s] = c
    out["mean4"] = {k: float(np.mean([out[s][k] for s in SUITES])) for k in ("fpr", "tpr", "far_sd", "far_max")}
    out["mean4"]["per_fold"] = {f: float(np.mean([out[s]["per_fold"][f] for s in SUITES])) for f in folds}
    return out


def main():
    t0 = time.time()
    eps_all = Q.load_eps()
    allf = E.build_folds()
    ref = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    ref58 = json.loads((Q.OUT / "RESULT_q58.json").read_text())
    sd = RUN / "results/method_own/eval/scores"
    files = dict(actprobe="actprobe_ens.npz", all_gbt="all_gbt.npz", stac_single="stac_single.npz", all_stack="all_stack.npz",
                 safe_mlp="safe_mlp_ens.npz", safe_lstm="safe_lstm_ens.npz")
    saved = {r: E.load_scores(sd / fn) for r, fn in files.items()}
    cases = {}
    for prot in ("unseen", "seen"):
        folds = {f: allf[f] for f in allf if f.startswith(prot)}
        cases[f"{prot}/R"] = (folds, {r: restrict(S, folds) for r, S in saved.items()})
    for p in ("C", "T"):
        folds = Q.folds_of(p)
        sq = Q.OUT / "scores"
        rows = {"all_gbt": Q.gbt_rows(p, folds), "actprobe": restrict(E.load_scores(sq / f"actprobe_ens_{p}.npz"), folds),
                "stac_single": restrict(E.load_scores(sq / f"stac_single_{p}.npz"), folds)}
        cases[f"unseen/{p}"] = (folds, rows)
    res, maxd, n = {}, 0.0, 0
    for case, (folds, rows) in cases.items():
        prot, P = case.split("/")
        res[case] = {}
        for row, S in rows.items():
            pooled = far_cells(S, folds, eps_all, "pooled")
            per = far_cells(S, folds, eps_all, "per_suite")
            res[case][row] = dict(pooled=pooled, per_suite=per)
            # reproduction of the registered numbers
            if P == "R":
                rp = ref["panel"][row][prot]["all"]
            else:
                rp = ref58[P]["panel"][row]
            for s in SUITES + ["mean4"]:
                for k in (KEYS if s != "mean4" else ("fpr", "tpr", "far_sd", "far_max")):
                    a, b = pooled[s][k], rp[s][k]
                    if isinstance(a, float) and math.isnan(a):
                        assert isinstance(b, float) and math.isnan(b)
                        continue
                    maxd, n = max(maxd, abs(float(a) - float(b))), n + 1
        Q.log(f"q61: {case} done")
    Q.log(f"q61: reproduction of the registered (pooled-threshold) numbers: {n} numbers, max |diff| {maxd:.3g}")
    u = res["unseen/R"]
    v = lambda row: u[row]["per_suite"]["mean4"]["fpr"]  # noqa: E731
    parts = [
        dict(part="a", what="ActProbe (ens), unseen R, per-suite threshold, four-suite mean FAR", value=v("actprobe"),
             range="[15, 28]", inside=15 <= v("actprobe") <= 28),
        dict(part="b", what="all_gbt, same", value=v("all_gbt"), range="[8, 20]", inside=8 <= v("all_gbt") <= 20),
        dict(part="c", what="STAC-Single, same", value=v("stac_single"), range="[10, 20]", inside=10 <= v("stac_single") <= 20),
        dict(part="d", what="ActProbe - STAC-Single, same (21.4 under the pooled threshold)",
             value=v("actprobe") - v("stac_single"), range="< 10", inside=(v("actprobe") - v("stac_single")) < 10)]
    se = res["seen/R"]
    mv = {row: se[row]["per_suite"]["mean4"]["fpr"] - se[row]["pooled"]["mean4"]["fpr"] for row in se}
    main3 = ("actprobe", "all_gbt", "stac_single")
    parts.append(dict(part="e", what="seen R: per-suite minus pooled four-suite mean FAR, every detector",
                      value={r: mv[r] for r in mv}, range="|move| < 5 for every detector",
                      inside_main3=all(abs(mv[r]) < 5 for r in main3), inside_all_saved=all(abs(x) < 5 for x in mv.values()),
                      inside=all(abs(mv[r]) < 5 for r in main3)))
    J = dict(meta=dict(date=time.strftime("%Y-%m-%d %H:%M"), head=Q.head(), seconds=round(time.time() - t0, 1),
                       reproduction=dict(numbers=n, max_abs_diff=maxd),
                       mean4="arithmetic mean of the four suites' rates (e3_eval.panel 'mean4'), used for both definitions"),
             results=res, q61=parts)
    (RUN / "results/method_own/q61_far_definition.json").write_text(json.dumps(Q.jsonable(J), indent=1) + "\n")
    Q.log("q61: written results/method_own/q61_far_definition.json")


if __name__ == "__main__":
    main()
