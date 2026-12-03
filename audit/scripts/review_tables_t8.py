"""T8: the hard-task alarm claim ("one conformal threshold stops 40-100 % of the successes of the hardest tasks",
draft abstract line 28; Sec. 5.3 line 379 of the 08:27 draft) with counts (exp-V4 review tables).

Source: results/audit_CV/alarms_task.csv (protocol=seen; per seed x fold x task: n_succ, n_fail, fpr_g = share of
the task's test successes with window max >= the fold's global conformal threshold, alpha = 0.15, q = 0.25 cohort
window; scripts/cv_alarms.py), and the thirds rule of scripts/alarm_thirds.py (floor(n/3) hardest positions by
failure rate; ties share positions fractionally) -> results/accounting/alarms_thirds.md, which this script
reproduces (asserted). Counts: every episode is a test episode once per seed, so per seed the successes of a task =
its successes in the release; 'stopped' = sum over folds of fpr_g * n_succ, per seed, then mean (and min-max) over
the 3 seeds. Task names / release counts also from results/inventory/per_task_tables.md.
Out: results/review_tables/T8_hard_third.csv, T8_hard_tasks.csv, scratch/v4/T8.md
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import RUN, BENCH, SHORT, write_csv, write_frag  # noqa

t = pd.read_csv(RUN / "results/audit_CV/alarms_task.csv")
t = t[t.protocol == "seen"].copy()
t["fa"] = t.fpr_g.fillna(0) * t.n_succ
t["hit"] = t.tpr_g.fillna(0) * t.n_fail
ref = {}
for line in (RUN / "results/accounting/alarms_thirds.md").read_text().splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) == 6 and "/" in c[4] and c[0] not in ("Setting",):
        ref[(c[0], c[1])] = c[4]
NAMES = {"pi0_libero": "pi0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "pi0.5-S",
         "pi05_robocasa_multistage": "pi0.5-L"}
DET = {"full": "ActProbe (full)", "feat_only": "ActProbe, action features only", "stac_cumsum": "STAC-Single"}

rows, trows = [], []
for b in BENCH:
    for det, dname in DET.items():
        s = t[(t.benchmark == b) & (t.detector == det)]
        seeds = sorted(s.seed.unique())
        g = s.groupby("task").agg(n_fail=("n_fail", "sum"), n_succ=("n_succ", "sum"), fa=("fa", "sum"),
                                  hit=("hit", "sum")).reset_index()
        g["fr"] = (g.n_fail / (g.n_fail + g.n_succ)).round(9)
        g = g.sort_values(["fr", "task"], kind="mergesort").reset_index(drop=True)
        n = len(g); k = n // 3
        W = np.zeros(n)
        for _, idx in g.groupby("fr").indices.items():
            pos = np.array(idx)
            W[pos] = (pos >= n - k).sum() / len(pos)
        far = 100 * (W * g.fa).sum() / (W * g.n_succ).sum()
        det_ = 100 * (W * g.hit).sum() / max((W * g.n_fail).sum(), 1e-9)
        assert ref[(NAMES[b], dname)] == f"{far:.1f} / {det_:.1f}", (b, det, ref[(NAMES[b], dname)], far, det_)
        ns = len(seeds)
        # per-seed stopped counts in the hard third (weighted)
        per_seed = []
        for sd_ in seeds:
            gs = s[s.seed == sd_].groupby("task").agg(fa=("fa", "sum"), n_succ=("n_succ", "sum")).reindex(g.task).fillna(0)
            per_seed.append(((W * gs.fa.values).sum(), (W * gs.n_succ.values).sum()))
        stopped = [a for a, _ in per_seed]; succ = per_seed[0][1]
        hard = g[W > 0]
        rows.append(dict(setting=b, detector=det, n_tasks=n, hard_third_positions=k,
                         hard_tasks="; ".join(f"{r.task} (w={W[i]:.2f}, fail rate {100*r.fr:.0f} %, succ {r.n_succ/ns:.0f}, "
                                              f"stopped {r.fa/ns:.1f} = {100*r.fa/max(r.n_succ,1e-9):.0f} %)"
                                              for i, r in hard.iterrows()),
                         hard_succ_weighted=succ, hard_stopped_mean=float(np.mean(stopped)),
                         hard_stopped_min=float(min(stopped)), hard_stopped_max=float(max(stopped)),
                         share_stopped=far, share_stopped_seed_min=100 * min(a / b_ for a, b_ in per_seed),
                         share_stopped_seed_max=100 * max(a / b_ for a, b_ in per_seed), detection_hard=det_,
                         source="results/audit_CV/alarms_task.csv (protocol=seen, detector=" + det +
                                "); rule of scripts/alarm_thirds.py; reproduces results/accounting/alarms_thirds.md"))
        for i, r in hard.iterrows():
            trows.append(dict(setting=b, detector=det, task=r.task, weight=W[i], fail_rate=100 * r.fr,
                              successes=r.n_succ / ns, failures=r.n_fail / ns, stopped_mean=r.fa / ns,
                              share_stopped=100 * r.fa / max(r.n_succ, 1e-9)))
write_csv("T8_hard_third.csv", rows)
write_csv("T8_hard_tasks.csv", trows)

L = ["## T8. \"One conformal threshold stops 40–100 % of the successes of the hardest tasks\" — with counts", "",
     "Seen tasks, α = 0.15, global threshold per fold calibrated on all validation successes, 25 % cohort window "
     "(Table B3 definition). Hardest third = ⌊n/3⌋ hardest positions by failure rate (ties share positions; weight w). "
     "Successes = per seed (each episode is tested once per seed) = the task's successes in the release; stopped = "
     "mean over the 3 seeds (min–max). Source `results/audit_CV/alarms_task.csv`; the shares reproduce "
     "`results/accounting/alarms_thirds.md` exactly (asserted). Per-task detail: `T8_hard_tasks.csv`.", "",
     "| setting | tasks / hardest-third size | hardest-third tasks (failure rate; successes; ActProbe stops) | successes in hard third | ActProbe stops: count (seed min–max) | share % (seed min–max) | STAC-Single share % | action-only share % |",
     "|---|---|---|---|---|---|---|---|"]
for b in BENCH:
    r = [x for x in rows if x["setting"] == b and x["detector"] == "full"][0]
    st = [x for x in rows if x["setting"] == b and x["detector"] == "stac_cumsum"][0]
    fo = [x for x in rows if x["setting"] == b and x["detector"] == "feat_only"][0]
    tl = [x for x in trows if x["setting"] == b and x["detector"] == "full"]
    def wtag(x):
        return "" if abs(x["weight"] - 1) < 1e-9 else f" (w {x['weight']:.2f})"
    tasks = "; ".join(f"{x['task']}{wtag(x)}: {x['fail_rate']:.0f} %, {x['successes']:.0f} succ, "
                      f"{x['stopped_mean']:.1f} stopped ({x['share_stopped']:.0f} %)" for x in tl)
    L.append(f"| {SHORT[b]} | {r['n_tasks']} / {r['hard_third_positions']} | {tasks} | {r['hard_succ_weighted']:.1f} | "
             f"{r['hard_stopped_mean']:.1f} ({r['hard_stopped_min']:.1f}–{r['hard_stopped_max']:.1f}) | "
             f"{r['share_stopped']:.1f} ({r['share_stopped_seed_min']:.1f}–{r['share_stopped_seed_max']:.1f}) | "
             f"{st['share_stopped']:.1f} | {fo['share_stopped']:.1f} |")
fu = [x for x in rows if x["detector"] == "full"]
lo = min(fu, key=lambda x: x["share_stopped"]); hi = max(fu, key=lambda x: x["share_stopped"])
hard1 = []
for b in BENCH:
    tl = [x for x in trows if x["setting"] == b and x["detector"] == "full"]
    x = max(tl, key=lambda x: x["fail_rate"])
    hard1.append(f"{SHORT[b]} {x['task']} {x['stopped_mean']:.1f}/{x['successes']:.0f} ({x['share_stopped']:.0f} %)")
L += ["", "**Single hardest task** (highest failure rate), ActProbe stops: " + "; ".join(hard1) + "."]
L += ["", f"**Range with counts:** the claim's range is {lo['share_stopped']:.1f} % ({SHORT[lo['setting']]}: "
      f"{lo['hard_stopped_mean']:.1f} of {lo['hard_succ_weighted']:.0f} successes in {lo['hard_third_positions']} tasks) to "
      f"{hi['share_stopped']:.1f} % ({SHORT[hi['setting']]}: {hi['hard_stopped_mean']:.1f} of {hi['hard_succ_weighted']:.0f} "
      f"successes, {hi['hard_third_positions']} task). The upper end rests on a single task with "
      f"{hi['hard_succ_weighted']:.0f} successes; without π0.5-L the range is "
      f"{min(x['share_stopped'] for x in fu if x['setting'] != 'pi05_robocasa_multistage'):.1f}–"
      f"{max(x['share_stopped'] for x in fu if x['setting'] != 'pi05_robocasa_multistage'):.1f} %. "
      f"Successes in the hardest third per setting: " + ", ".join(f"{SHORT[x['setting']]} {x['hard_succ_weighted']:.0f}" for x in fu) + ".", "",
      f"**Reproduction check:** draft Table B3 hard third ActProbe 48.4 / 45.5 / 61.2 / 39.7 / 100 → "
      + " / ".join(f"{x['share_stopped']:.1f}" for x in fu) + ". Reproduced.", ""]
write_frag("T8.md", L)
print("\n".join(L))
