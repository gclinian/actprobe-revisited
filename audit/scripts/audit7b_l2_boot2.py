"""[exp-Audit7b] Extra own task-level bootstraps (same-task q .25) for the differences that carry Q47 verdict words:
all_gbt - ActProbe seed mean (seen, unseen), ActProbe (ens / seed mean) - STAC-Single (seen), all_gbt - ActProbe ens
unseen; independent per-suite task draws and draws coupled across suites (as e3_eval). 20 x 2,000 draws.
Output: scratch/audit7b/l2_boot2.json and stdout."""
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import audit7b_l2 as A  # noqa: E402

E = A.records()
for e in E.values():
    A.LIMIT[e["suite"]] = max(A.LIMIT.get(e["suite"], 0), e["L"])
folds = {f: json.loads((RUN / f"results/own/audit/folds/all40/{f}.json").read_text())
         for f in [f"{p}_{k}" for p in ("seen", "unseen") for k in range(5)]}
EV = RUN / "results/method_own/eval"
rows = {n: A.load_npz_scores(EV / "scores" / f"{fn}.npz") for n, fn in
        [("all_gbt", "all_gbt"), ("stac_single", "stac_single"), ("actprobe", "actprobe_ens")]}
seeds = A.seed_scores("full", folds)
R = json.load(open(EV / "RESULT.json"))["panel"]


def st_draws(sums, W):
    """mean4 same-task AUROC per draw; W: {suite: (B, n_tasks)} task multiplicities over sorted tasks."""
    acc = 0
    for s in A.SUITES:
        tasks = sorted(sums[s])
        U = np.array([sums[s][t][0] for t in tasks])
        N = np.array([sums[s][t][1] for t in tasks])
        acc = acc + 100 * (W[s] @ U) / (W[s] @ N)
    return acc / len(A.SUITES)


out = {}
for prot in ("seen", "unseen"):
    S = {r: A.same_task_sums(rows[r], folds, prot, E, 0.25, r == "actprobe") for r in rows}
    Ss = [A.same_task_sums(seeds[k], folds, prot, E, 0.25, True) for k in (0, 1, 2)]
    tasks = {s: sorted(S["stac_single"][s]) for s in A.SUITES}
    assert all(sorted(x[s]) == tasks[s] for x in list(S.values()) + Ss for s in A.SUITES)
    combos = {
        "all_gbt - actprobe_seedmean": ("all_gbt", "SM", "d_actprobe_seedmean_run25"),
        "all_gbt - actprobe(ens)": ("all_gbt", "actprobe", "d_actprobe_run25"),
        "actprobe(ens) - stac_single": ("actprobe", "stac_single", None),
        "actprobe_seedmean - stac_single": ("SM", "stac_single", None),
    }
    for nm, (a, b, key) in combos.items():
        for coupled in (False, True):
            ends = []
            for rep in range(20):
                rng = np.random.default_rng(9100 + rep + (500 if coupled else 0) + (50 if prot == "unseen" else 0))
                if coupled:
                    w = A.task_draws(10, 2000, rng)
                    W = {s: w for s in A.SUITES}
                else:
                    W = {s: A.task_draws(len(tasks[s]), 2000, rng) for s in A.SUITES}

                def val(r):
                    if r == "SM":
                        return np.mean([st_draws(x, W) for x in Ss], 0)
                    return st_draws(S[r], W)
                ends.append(A.pct(val(a) - val(b)))
            ends = np.array(ends)
            if a == "all_gbt":
                file_ci = R["all_gbt"][prot]["all"]["mean4"][key + "_task_ci"]
            elif a == "actprobe":
                file_ci = R["actprobe"][prot]["all"]["mean4"]["d_stac_single_run25_task_ci"]
            else:
                file_ci = R["actprobe_seedmean"][prot]["all"]["mean4"]["d_stac_single_run25_task_ci"]
            k = f"{nm} {prot} | {'coupled' if coupled else 'independent'}"
            out[k] = dict(file=file_ci, lo=float(ends[:, 0].mean()), lo_sd=float(ends[:, 0].std(ddof=1)),
                          hi=float(ends[:, 1].mean()), hi_sd=float(ends[:, 1].std(ddof=1)))
            o = out[k]
            print(f"{k}: file [{file_ci[0]:+.2f}, {file_ci[1]:+.2f}]  own [{o['lo']:+.2f} +- {o['lo_sd']:.2f}, "
                  f"{o['hi']:+.2f} +- {o['hi_sd']:.2f}]")
(RUN / "scratch/audit7b/l2_boot2.json").write_text(json.dumps(out, indent=1))
