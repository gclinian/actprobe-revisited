"""[exp-Audit7b] Part B, step 2b: check the sampled draft numbers (scripts/audit7b_partB_sample.py) against the rebuilt
files. Pool = 25 uncovered numbers (< 30), so the sample is the whole pool; 4 numbers of Section 3 (own-rollout
sentence edited in the same pass, outside the patch list's scope) are added. Writes scratch/audit7b/partB_rows_sample.csv.

  env/bin/python scripts/audit7b_partB_sample_check.py
"""
import csv
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
__file__2 = RUN / "scripts/audit7b_partB.py"
src = __file__2.read_text().split("# ------------------------------------------------------------------ the checks")[0]
g = {"__file__": str(__file__2)}
exec(src, g)
NEW, POOL, SAME, FAILRATE, DEC, BOOT, share_lost, EPIS = (g[k] for k in ("NEW", "POOL", "SAME", "FAILRATE", "DEC", "BOOT", "share_lost", "EPIS"))
D = (RUN / "paper/A/draft.md").read_text().splitlines()

# failed-episode lengths (policy calls) and task count, all 4,000 campaign-1 episodes (seen folds, every episode once)
eps = []
for fo in sorted(glob.glob(str(NEW / "own/audit/baselines/all40/seen_*"))):
    eps += json.load(open(fo + "/task_prior/episodes.json"))
assert len(eps) == 4000
fl = [e["length"] for e in eps if e["label"] == 1]
ntask = len({e["task_id"] for e in eps})


# fixture shift between the twins (campaign-1 seeds 0 / 1 of one initial state) from the feature store (valid sets)
def fixture_median():
    idx = json.loads((RUN / "cache/e3/features/index.json").read_text())["episodes"]
    by = {}
    for r in idx:
        if r["campaign"] != 1:
            continue
        with np.load(RUN / "cache/e3/features" / f"c{r['campaign']}" / f"{r['stem']}.npz", allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            assert m["gpu"] == "1"
            fx = np.asarray(z["scene_fixture_pos"], float) if "scene_fixture_pos" in z.files else None
        by.setdefault((m["task"], int(m["init"])), {})[int(m["seed"])] = fx
    d = []
    for k, v in by.items():
        if 0 in v and 1 in v and v[0] is not None and v[0].size and v[0].shape == v[1].shape:
            d.append(float(np.abs(v[0] - v[1]).max()))
        elif 0 in v and 1 in v:
            d.append(0.0)
    d = np.array(d)
    sh = d[d > 0]
    return len(d), len(sh), float(np.median(sh)) if len(sh) else float("nan")


npairs, nshift, med = fixture_median()
fb = BOOT("seen", "RUN", "feat_only - stac_single")
sl25, sl50 = share_lost(0.25), share_lost(0.5)
n_scenes = int(DEC("stac_single", "deterministic", .25, "a").n_scenes)
c2 = int((EPIS(NEW).campaign == 2).sum())
inE = int(EPIS(NEW).in_E.sum())
nsuite = {s: int(FAILRATE(s)[1] + FAILRATE(s)[2]) for s in ("libero_10", "libero_spatial", "libero_goal", "libero_object")}
msucc = np.mean([100 - FAILRATE(s)[0] for s in nsuite])

S = [  # id, line, printed, derived, source, match
    ("S01", 50, "40 LIBERO tasks", f"{ntask} tasks", "own/audit/baselines/all40/seen_*/task_prior/episodes.json distinct task_id", ntask == 40),
    ("S02", 120, "4,000 own rollouts", f"{len(eps)}", "same, episodes over the five seen test folds", len(eps) == 4000),
    ("S03", 120, "40 LIBERO tasks", f"{ntask}", "same", ntask == 40),
    ("S04", 129, "separated at 80", f"{DEC('stac_single', 'deterministic', .25, 'e').auroc:.1f}", "rep_decomp/decomp_smolvla.csv stac det q .25 (e)", round(DEC('stac_single', 'deterministic', .25, 'e').auroc) == 80),
    ("S05", 130, "(58–68) low end", f"{DEC('stac_single', 'deterministic', .25, 'g').auroc:.1f}", "decomp stac (g) q .25", round(DEC('stac_single', 'deterministic', .25, 'g').auroc) == 58),
    ("S06", 130, "both outcomes at 65", f"{DEC('stac_single', 'deterministic', .25, 'd').auroc:.1f}", "decomp stac (d) q .25", round(DEC('stac_single', 'deterministic', .25, 'd').auroc) == 65),
    ("S07", 130, "(58–68) high end", f"{DEC('stac_single', 'deterministic', .5, 'g').auroc:.1f}", "decomp stac (g) q .50", round(DEC('stac_single', 'deterministic', .5, 'g').auroc) == 68),
    ("S08", 602, "(22–50 policy calls) failed episodes run to the step limit", f"failed-episode lengths {min(fl)}–{max(fl)} calls", "own/audit/baselines/all40/seen_*/task_prior/episodes.json length, label 1", (min(fl), max(fl)) == (22, 50)),
    ("S09", 603, "median of 1.3 cm in 1,250 pairs", f"{nshift} shifted of {npairs} twin pairs, median max |fixture diff| {100 * med:.2f} cm", "cache/e3/features c1 (valid-set store) scene_fixture_pos, seeds 0 vs 1", nshift == 1250 and round(100 * med, 1) == 1.3),
    ("S10", 605, "(2,000 episodes) second campaign", f"{c2}", "rep/episodes.csv campaign 2 rows", c2 == 2000),
    ("S11", 616, "1,000 episodes per suite", f"{sorted(set(nsuite.values()))}", "metrics_summary task_prior n_fail + n_succ per suite", set(nsuite.values()) == {1000}),
    ("S12", 618, "5 points lower on average", f"{87.3 - msucc:.2f}", "87.3 - mean suite success", round(87.3 - msucc) == 5),
    ("S13", 629, "2,750 exact replicates", f"{inE}", "rep/episodes.csv in_E", inE == 2750),
    ("S14", 639, "all 4,000 episodes", f"{len(eps)}", "baselines episodes", len(eps) == 4000),
    ("S15", 680, "5 points above the task prior", f"{POOL('all40', 'full') - POOL('all40', 'task_prior'):+.2f}", "metrics_summary all40 seen pooled full mean - task_prior", round(POOL('all40', 'full') - POOL('all40', 'task_prior')) == 5),
    ("S16", 680, "at 70", f"{SAME('all40', 'full'):.2f}", "metrics_summary all40 seen full atrisk within mean", round(SAME('all40', 'full')) == 70),
    ("S17", 685, "loses 16 points", f"{POOL('all40', 'full') - POOL('all40', 'full', 'unseen'):.2f}", "metrics_summary full pooled seen - unseen", round(POOL('all40', 'full') - POOL('all40', 'full', 'unseen')) == 16),
    ("S18", 692, "+0.2 (task hi)", f"{fb[4]:+.2f}", "own/audit/bootstrap.csv ens diff feat_only - stac_single RUN seen task_hi", f"{fb[4]:+.1f}" == "+0.2"),
    ("S19", 692, "+0.4 (episode hi)", f"{fb[2]:+.2f}", "same, ep_hi", f"{fb[2]:+.1f}" == "+0.4"),
    ("S20", 692, "−2.5 (point)", f"{fb[0]:+.2f}", "same, point", f"{fb[0]:+.1f}" == "-2.5"),
    ("S21", 692, "−5.3 (episode lo)", f"{fb[1]:+.2f}", "same, ep_lo", f"{fb[1]:+.1f}" == "-5.3"),
    ("S22", 692, "−5.4 (task lo)", f"{fb[3]:+.2f}", "same, task_lo", f"{fb[3]:+.1f}" == "-5.4"),
    ("S23", 708, "500 scenes", f"{n_scenes}", "decomp stac (a) n_scenes", n_scenes == 500),
    ("S24", 718, "(188 of the 500)", f"{n_scenes}", "decomp stac (a) n_scenes", n_scenes == 500),
    ("S25", 862, "40 LIBERO tasks", f"{ntask}", "baselines episodes", ntask == 40),
    ("S26", 223, "Section 3: about half (46–59 %) low end", f"{min(sl25.values()):.1f}", "decomp a, b of 5 detectors, q .25", round(min(sl25.values())) == 46),
    ("S27", 223, "Section 3: (46–59 %) high end", f"{max(sl25.values()):.1f}", "same", round(max(sl25.values())) == 59),
    ("S28", 225, "Section 3: a fifth to a quarter (19–26 %) low end", f"{min(sl50.values()):.1f}", "same, q .50", round(min(sl50.values())) == 19),
    ("S29", 225, "Section 3: (19–26 %) high end", f"{max(sl50.values()):.1f}", "same, q .50", round(max(sl50.values())) == 26),
]
with open(RUN / "scratch/audit7b/partB_rows_sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["sid", "line", "printed", "derived", "source", "match"])
    for s in S:
        w.writerow(s)
        print(s)
print("matches:", sum(s[5] for s in S), "of", len(S))
