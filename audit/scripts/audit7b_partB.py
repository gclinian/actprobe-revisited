"""[exp-Audit7b] Part B: re-derive every row of results/gpu0_rerun/drafts_patchlist_A.md from the rebuilt result
files under results/ (old values from results_before_gpu0_rerun/), and check that paper/A/draft.md prints the
rebuilt value at the place of the row (matched by text, not by line number).

Own code: reads the CSV / JSON / MD result files directly with pandas / json / re; no project analysis code is
imported or run. Output: scratch/audit7b/partB_rows_patch.csv (one row per patch-list row) and a printout.

  env/bin/python scripts/audit7b_partB.py
"""
import csv
import glob
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

RUN = Path(__file__).resolve().parents[1]
NEW, OLD = RUN / "results", RUN / "results_before_gpu0_rerun"
PL = RUN / "results/gpu0_rerun/drafts_patchlist_A.md"
DRAFT = (RUN / "paper/A/draft.md").read_text().splitlines()
OUT = RUN / "scratch/audit7b/partB_rows_patch.csv"


def nm(s):  # normalise minus signs / spaces / thousands separators for comparison
    return s.replace("−", "-").replace("–", "-").replace(" ", " ").replace(",", "")


def f1(x):
    return f"{x:.1f}"


def s1(x):
    r = f"{x:+.1f}"
    return "-0.0" if r == "-0.0" else r


def ci(lo, hi):
    return f"[{s1(lo)}, {s1(hi)}]"


def ci_u(lo, hi):  # unsigned interval (levels)
    return f"[{f1(lo)}, {f1(hi)}]"


# ------------------------------------------------------------------ patch list rows
rows = []
for ln, line in enumerate(PL.read_text().splitlines(), 1):
    if 9 <= ln <= 208:
        c = [x.strip() for x in line.strip().strip("|").split(" | ")]
        assert len(c) == 7, (ln, c)
        rows.append(dict(pl=ln, n=ln - 8, line=c[0], text=c[1], loc=c[2], old=c[3], new=c[4], changed=c[5], reword=c[6]))
assert len(rows) == 200
R = {r["pl"]: r for r in rows}

# ------------------------------------------------------------------ sources
_cache = {}


def csvf(base, rel):
    k = (str(base), rel)
    if k not in _cache:
        _cache[k] = pd.read_csv(base / rel)
    return _cache[k]


def MS(bm, prot, det, win, sub, pool, col="mean", base=NEW):
    d = csvf(base, "own/audit/metrics_summary.csv")
    x = d[(d.benchmark == bm) & (d.protocol == prot) & (d.detector == det) & (d.window == win) & (d.subset == sub) & (d.pooling == pool)]
    assert len(x) == 1, (bm, prot, det, win, sub, pool, len(x))
    v = x.iloc[0][col]
    return float(v) * (100 if col in ("mean", "value", "ens", "seed0", "seed1", "seed2") else 1)


def POOL(bm, det, prot="seen", base=NEW):
    return MS(bm, prot, det, "q025", "all", "pooled", base=base)


def SAME(bm, det, prot="seen", base=NEW):
    return MS(bm, prot, det, "q025", "atrisk", "within", base=base)


def FAILRATE(bm, base=NEW):
    nf = MS(bm, "seen", "task_prior", "q025", "all", "pooled", "n_fail", base)
    ns = MS(bm, "seen", "task_prior", "q025", "all", "pooled", "n_succ", base)
    return 100 * nf / (nf + ns), nf, ns


def DEC(det, stat, q, contrast, base=NEW):
    d = csvf(base, "rep_decomp/decomp_smolvla.csv")
    x = d[(d.detector == det) & (d.stat == stat) & (np.isclose(d.q, q)) & (d.contrast == contrast)]
    assert len(x) == 1, (det, stat, q, contrast, len(x))
    return x.iloc[0]


def BOOT(prot, metric, det, base=NEW, bm="all40"):
    d = csvf(base, "own/audit/bootstrap.csv")
    x = d[(d.benchmark == bm) & (d.protocol == prot) & (d.metric == metric) & (d.seedset.astype(str) == "ens") & (d.kind == "diff") & (d.detector == det)]
    assert len(x) == 1, (prot, metric, det, len(x))
    r = x.iloc[0]
    return 100 * r.point, 100 * r.ep_lo, 100 * r.ep_hi, 100 * r.task_lo, 100 * r.task_hi


def TWIN(setting, base=NEW):
    d = csvf(base, "own/twins.csv")
    x = d[(d.setting == setting) & (d.detector == "stac_single") & (d.seed.astype(str) == "det") & (d.window == "q025")]
    assert len(x) == 1
    return 100 * float(x.iloc[0].T1_atrisk), int(x.iloc[0].n_disc_atrisk)


def REPEAT(scope, base=NEW):
    d = csvf(base, "own/repeatability.csv")
    x = d[d.scope == scope]
    x = x[x.twin_auroc.notna()]
    assert len(x) >= 1, scope
    return 100 * float(x.iloc[0].twin_auroc)


def A2(score, base=NEW):
    d = csvf(base, "rep/A2_reference_auroc.csv")
    return 100 * float(d[d.score == score].iloc[0].auroc)


def MP(window, det, stat, base=NEW):
    d = csvf(base, "rep_probes/matched_pairs.csv")
    x = d[(d.window == window) & (d.detector == det) & (d.stat == stat) & (d.fail_type == "ALL")]
    assert len(x) == 1
    r = x.iloc[0]
    return 100 * r.share, 100 * r.init_lo, 100 * r.init_hi, int(r.n_pairs)


def PD(window, det, stat="seed_mean", base=NEW):
    d = csvf(base, "rep_probes/paired_diff.csv")
    x = d[(d.window == window) & (d.detector == det) & (d.stat == stat) & (d.fail_type == "ALL")]
    assert len(x) == 1
    r = x.iloc[0]
    return 100 * r.diff_vs_stac_single, 100 * r.init_lo, 100 * r.init_hi, 100 * r.task_lo, 100 * r.task_hi


def ALT(det, third, col, prot="seen", base=NEW):
    d = csvf(base, "own/audit/alarms_thirds.csv")
    x = d[(d.benchmark == "all40") & (d.protocol == prot) & (d.detector == det) & (d.third == third)]
    return 100 * float(x.iloc[0][col])


def ALG(det, prot, col, base=NEW):
    d = csvf(base, "own/audit/alarms_agg.csv")
    x = d[(d.benchmark == "all40") & (d.protocol == prot) & (d.detector == det)]
    v = float(x.iloc[0][col])
    return v if col.startswith("fpr") else 100 * v


def SEL(setting, rule, budget=0.1, base=NEW):
    d = csvf(base, "opvalue_own/selected.csv")
    x = d[(d.setting == setting) & (d.rule == rule) & (np.isclose(d.budget, budget)) & (d.val_split == "val_loo")]
    assert len(x) in (1, 3), (setting, rule, len(x))
    saved, lost = 100 * x.test_fail_saved.values, 100 * x.test_succ_lost.values
    return saved.mean(), lost.mean(), (saved.std(ddof=1) if len(x) == 3 else 0.0), (saved.std(ddof=0) if len(x) == 3 else 0.0)


def OPB(setting, label, budget, base=NEW):
    d = csvf(base, "opvalue_own/bootstrap.csv")
    x = d[(d.setting == setting) & (d.label == label) & (np.isclose(d.budget, budget))]
    assert len(x) == 1, (setting, label, budget, len(x))
    r = x.iloc[0]
    return 100 * r.d_saved, 100 * r.group_saved_mean_lo, 100 * r.group_saved_mean_hi, 100 * r.task_saved_mean_lo, 100 * r.task_saved_mean_hi


def A6(h, j, col, base=NEW):
    d = csvf(base, "rep/A6_gate.csv")
    return 100 * float(d[(d.h == h) & (d.j == j)].iloc[0][col])


def EPIS(base=NEW):
    return csvf(base, "rep/episodes.csv")


def share_lost(q, base=NEW):
    """1 - (b - 50) / (a - 50) for STAC-Single (deterministic) and the four probes (seed mean)."""
    out = {}
    for det, stat in (("stac_single", "deterministic"), ("full", "seed_mean"), ("feat_only", "seed_mean"),
                      ("safe_mlp", "seed_mean"), ("safe_lstm", "seed_mean")):
        a = DEC(det, stat, q, "a", base).auroc
        b = DEC(det, stat, q, "b", base).auroc
        out[det] = 100 * (1 - (b - 50) / (a - 50))
    return out


def rng_pct(d):
    v = list(d.values())
    return f"{round(min(v))}–{round(max(v))} %"


def acct(base=NEW):
    """own re-implementation of the accounting model: per-task counts of the seen folds (task_prior episodes.json),
    rho = full same-task seed mean (atrisk within), pooled AUROC of logit(p_g) + d x under a binormal model."""
    nf, ns = Counter(), Counter()
    for fo in sorted(glob.glob(str(base / "own/audit/baselines/all40/seen_*"))):
        for e in json.load(open(fo + "/task_prior/episodes.json")):
            (nf if e["label"] == 1 else ns)[e["task_id"]] += 1
    tasks = sorted(set(nf) | set(ns))
    NF = np.array([nf[t] for t in tasks], float)
    NS = np.array([ns[t] for t in tasks], float)
    rho = SAME("all40", "full", base=base) / 100
    p = (NF + 0.5) / (NF + NS + 1.0)
    b = np.log(p / (1 - p))
    diff = b[:, None] - b[None, :]
    w = NF[:, None] * NS[None, :]
    d = math.sqrt(2) * norm.ppf(rho)
    a = norm.cdf((diff + d * d) / (d * math.sqrt(2)))
    return 100 * float((w * a).sum() / w.sum()), rho, POOL("all40", "full", base=base)


def md_scene_types(base=NEW):
    t = (base / "rep_decomp/summary.md").read_text()
    m = re.search(r"always (\d+), mixed (\d+), never (\d+)", t)
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def md_pre_rep(base=NEW):
    t = (base / "pre/summary.md").read_text()
    m = re.search(r"replicate reference m = 1 ([\d.]+)", t)
    return float(m.group(1))


def md_repgate_refused(base=NEW):
    t = (base / "opvalue_own/summary.md").read_text()
    m = re.search(r"\| libero_10 \| pooled \| 500 \| 10 \| \d+ \| \d+ \| ([\d.]+) \|", t)
    return float(m.group(1))


def md_types_before(block, base=NEW):
    t = (base / "opvalue_own/summary_types.md").read_text().splitlines()
    i = next(k for k, l in enumerate(t) if l.startswith(block))
    for l in t[i:i + 15]:
        if l.startswith("| ALL |"):
            return float([x.strip() for x in l.strip().strip("|").split("|")][7])
    raise KeyError(block)


def task_range(base=NEW):
    d = json.load(open(base / "own/task_stats_v3.json"))
    fr = [100 * (1 - v["n_success"] / v["n"]) for v in d.values()]
    return min(fr), max(fr), len(fr)


def twin_id(base=NEW):
    c = json.load(open(base / "own/twin_identity.json"))["counts"]
    return c["pairs"], c["pairs_shifted"], c["pairs_exact"]


# ------------------------------------------------------------------ the checks
# each check: patch-file line -> (derived new (string, patch-list format), derived old or None,
#                                 draft anchor (substring of the current draft line), expected substrings in the
#                                 draft window (anchor line +- 1), note)
C = {}


def add(pl, new, old, anchor, expect, note="", status=None):
    C[pl] = dict(new=new, old=old, anchor=anchor, expect=expect if isinstance(expect, list) else [expect], note=note,
                 status=status)


def both(fn):
    return fn(NEW), fn(OLD)


# abstract
n4000 = lambda b: int(MS("all40", "seen", "task_prior", "q025", "all", "pooled", "n_fail", b) + MS("all40", "seen", "task_prior", "q025", "all", "pooled", "n_succ", b))
add(9, str(n4000(NEW)), str(n4000(OLD)), "The pattern replicates when the probe is trained on", "4,000 own rollouts")
dP = lambda b: POOL("all40", "full", base=b) - POOL("all40", "stac_single", base=b)
dS = lambda b: SAME("all40", "full", base=b) - SAME("all40", "stac_single", base=b)
dSr = lambda b: round(SAME("all40", "full", base=b), 1) - round(SAME("all40", "stac_single", base=b), 1)
add(10, s1(dP(NEW)), s1(dP(OLD)), "(+6.5 points pooled", "+6.5 points pooled")
add(11, f"{dS(NEW):+.2f} ({s1(dSr(NEW))})", f"{dS(OLD):+.2f} ({s1(dSr(OLD))})", "(+6.5 points pooled", "−1.6 same-task",
    note="exact difference of seed means -1.67 (prints -1.7); draft prints -1.6 = difference of the rounded table cells 69.9 - 71.5 (the draft's convention, documented in the patch list)",
    status="off-by-one-last-digit")
sl25 = lambda b: rng_pct(share_lost(0.25, b))
sl50 = lambda b: rng_pct(share_lost(0.5, b))
add(12, sl25(NEW), sl25(OLD), "about half (46–59 %) of the above-chance part", "about half (46–59 %)", note="re-worded to 'about half'")
add(13, sl50(NEW), sl50(OLD), "a fifth to a quarter (19–26 %) at its middle", "a fifth to a quarter (19–26 %)", note="re-worded")
ab = lambda b, q: f"{f1(DEC('stac_single', 'deterministic', q, 'a', b).auroc)} → {f1(DEC('stac_single', 'deterministic', q, 'b', b).auroc)}"
add(14, ab(NEW, .25), ab(OLD, .25), "(the consistency score: 70.9 → 60.7)", "70.9 → 60.7")
add(15, ab(NEW, .5), ab(OLD, .5), "at its middle (84.3 → 75.5)", "84.3 → 75.5")
# contribution 7
add(16, f"{s1(dP(NEW))} / {dS(NEW):+.2f} ({s1(dSr(NEW))})", f"{s1(dP(OLD))} / {dS(OLD):+.2f} ({s1(dSr(OLD))})",
    "ActProbe is 6.5 points above the training-free score on the pooled metric and 1.6 below it", ["6.5 points above", "1.6 below"],
    note="-1.6 = rounded operands (exact -1.67)", status="off-by-one-last-digit")
pd2 = lambda b: f"{s1(BOOT('seen', 'PAPER', 'full - stac_single', b)[0])} / {s1(BOOT('seen', 'RUN', 'full - stac_single', b)[0])}"
add(17, pd2(NEW), pd2(OLD), "(seed means; +6.7 and −1.0 as paired differences", "+6.7 and −1.0")
lp = lambda b: f"{f1(POOL('all40', 'lang_only', base=b))} vs {f1(POOL('all40', 'task_prior', base=b))}"
add(18, lp(NEW), lp(OLD), "its instruction-only variant equals the lookup", "equals the lookup", note="no number printed at this place")
hs = lambda b: f"{f1(SAME('all40', 'safe_mlp', base=b))}, {f1(SAME('all40', 'safe_lstm', base=b))} vs {f1(SAME('all40', 'stac_single', base=b))}"
add(19, hs(NEW), hs(OLD), "hidden-state probes are not above the training-free score among same-task", "not above", note="claim (both below) holds; no number printed")
# contribution 8
add(20, sl25(NEW), sl25(OLD), "scene, about half (46–59 %) of the above-chance part", "about half (46–59 %)")
add(21, ab(NEW, .25), ab(OLD, .25), "inside a scene in the first quarter of the episode (consistency score: 70.9 → 60.7)", "70.9 → 60.7")
add(22, sl50(NEW), sl50(OLD), "a fifth to a quarter (19–26 %) at", "a fifth to a quarter (19–26 %)")
add(23, ab(NEW, .5), ab(OLD, .5), "mid-episode (84.3 → 75.5)", "84.3 → 75.5")
dv = lambda b, c, q=.25: DEC("stac_single", "deterministic", q, c, b).auroc
add(24, f1(dv(NEW, "e")), f1(dv(OLD, "e")), "Failures in scenes that always fail are separated at 80", "separated at 80")
add(25, f1(dv(NEW, "d")), f1(dv(OLD, "d")), "both outcomes at 65", "both outcomes at 65")
add(26, f"{f1(dv(NEW, 'g'))}–{f1(dv(NEW, 'g', .5))}", f"{f1(dv(OLD, 'g'))}–{f1(dv(OLD, 'g', .5))}", "than those of safe scenes (58–68)", "(58–68)")
# 7.1
f40 = lambda b: f"{int(FAILRATE('all40', b)[1])} of {int(FAILRATE('all40', b)[1] + FAILRATE('all40', b)[2])}"
add(27, f40(NEW), f40(OLD), "4,000 episodes, of which 722", "4,000 episodes, of which 722")
for pl, bm, lab in ((28, "libero_10", "LIBERO-10"), (29, "libero_spatial", "Spatial"), (30, "libero_goal", "Goal"), (31, "libero_object", "Object")):
    add(pl, f1(FAILRATE(bm)[0]), f1(FAILRATE(bm, OLD)[0]), "fail (LIBERO-10", f"{lab} {f1(FAILRATE(bm)[0])} %")
tr = lambda b: f"{round(task_range(b)[0])}–{round(task_range(b)[1])} %"
add(32, tr(NEW), tr(OLD), "fail (LIBERO-10", "per task 0–95 %", note="own/task_stats_v3.json: 40 tasks")
ti = lambda b: " / ".join(map(str, twin_id(b)))
add(33, ti(NEW), ti(OLD), "2,000 pairs; fixture placement is re-drawn", ["2,000 pairs", "1,250 pairs", "so 750 pairs"])
inE = lambda b: f"{int(EPIS(b).in_E.sum())} / {int(EPIS(b)[EPIS(b).in_E == True].fail.sum())}"  # noqa: E712
add(34, inE(NEW), inE(OLD), "six in the living-room tasks (2,750 episodes", "(2,750 episodes, 902 failures)")
add(35, "pending", None, "has the same outcome in 499", "[pending re-run: campaign-4 re-run floor", status="pending")
add(36, "pending", None, "bit-identical actions in 477", "[pending re-run: campaign-4 re-run floor, 499 / 490 / 477 and the 23]", status="pending")
succ = lambda bm, b: 100 - FAILRATE(bm, b)[0]
add(37, f1(succ("libero_spatial", NEW)), f1(succ("libero_spatial", OLD)), "It succeeds in", "78.6 / 93.0 / 87.4 / 68.8 %")
add(38, f1(succ("libero_object", NEW)), f1(succ("libero_object", OLD)), "It succeeds in", "78.6 / 93.0 / 87.4 / 68.8 %")
add(39, f1(succ("libero_goal", NEW)), f1(succ("libero_goal", OLD)), "It succeeds in", "78.6 / 93.0 / 87.4 / 68.8 %")
add(40, f1(succ("libero_10", NEW)), f1(succ("libero_10", OLD)), "It succeeds in", "78.6 / 93.0 / 87.4 / 68.8 %")
SU = ("libero_spatial", "libero_object", "libero_goal", "libero_10")
msucc = lambda b: np.mean([succ(s, b) for s in SU])
add(41, f1(msucc(NEW)), f1(msucc(OLD)), "(1,000 episodes per suite; mean", "mean 82.0", note=f"exact mean {msucc(NEW):.3f}")
pub = dict(libero_spatial=90, libero_object=96, libero_goal=92, libero_10=71)
w3 = lambda b: f1(max(pub[s] - succ(s, b) for s in ("libero_object", "libero_goal", "libero_10")))
add(42, w3(NEW), w3(OLD), "within 4.6 points on three suites", "within 4.6 points on three suites")
add(43, f1(90 - succ("libero_spatial", NEW)), f1(90 - succ("libero_spatial", OLD)), "11.4 points", "11.4 points")
add(44, f1(87.3 - msucc(NEW)), f1(87.3 - msucc(OLD)), "lower on LIBERO-Spatial, 5 points lower on average", "5 points lower on average")
add(45, f"yes ({f1(71 - succ('libero_10', NEW))})", f"yes ({f1(71 - succ('libero_10', OLD))})", "is within three points of the published value", "within three points")
add(46, f1(FAILRATE("libero_10")[0]), f1(FAILRATE("libero_10", OLD)[0]), "SmolVLA's failure rate on LIBERO-10 is", "31.2 % in the first")
add(47, f1(100 * EPIS(NEW)[EPIS(NEW).in_E == True].fail.mean()), f1(100 * EPIS(OLD)[EPIS(OLD).in_E == True].fail.mean()),  # noqa: E712
    "campaign (two seeds), 32.8 % over the 2,750 exact replicates", "32.8 % over the 2,750")
s0 = lambda b: f1(100 * EPIS(b)[(EPIS(b).campaign == 1) & (EPIS(b).seed == 0)].fail.mean())
add(48, s0(NEW), s0(OLD), "29.2 % for noise seed 0 alone", "29.2 % for noise seed 0 alone",
    note="rebuilt campaign-1 seed-0 recording = 29.2 (old 29.4); the old range 29.2-29.4 collapsed to one value; the campaign-4 re-run's own 29.2 is pending (marker at L633 names 'the re-run's 29.2 %', which no longer appears as a separate number in the sentence)")
add(49, f1(REPEAT("libero_10")), f1(REPEAT("libero_10", OLD)), "predicts an outcome with 71.5 on the twins", "71.5 on the twins")
add(50, f1(A2("E_m1")), f1(A2("E_m1", OLD)), "included), 74.0 on the exact replicates", "74.0 on the exact replicates")
add(51, f1(md_pre_rep()), f1(md_pre_rep(OLD)), "72.7 when pairs are restricted to one test fold", "72.7 when pairs")
add(52, f1(A2("E_shifted_tasks_m1")), f1(A2("E_shifted_tasks_m1", OLD)), "76.1 on the five tasks with a fixture-shifted rollout", "76.1 on the five tasks")
add(53, "pending", None, "and 73.7 for the plain re-run", "[pending re-run: campaign-4 re-run floor, the 73.7", status="pending")
# Table F0
F0 = {"all40": ("| All 40 tasks |", 54), "libero_10": ("| LIBERO-10 |", 60), "libero_spatial": ("| LIBERO-Spatial |", 66),
      "libero_goal": ("| LIBERO-Goal |", 72), "libero_object": ("| LIBERO-Object |", 78)}
for bm, (anc, pl0) in F0.items():
    scope = "all" if bm == "all40" else bm
    add(pl0, f1(FAILRATE(bm)[0]), f1(FAILRATE(bm, OLD)[0]), anc + " " + f1(FAILRATE(bm)[0]), f"{anc} {f1(FAILRATE(bm)[0])} % |")
    add(pl0 + 1, f1(POOL(bm, "task_prior")), f1(POOL(bm, "task_prior", base=OLD)), anc + " " + f1(FAILRATE(bm)[0]), f"% | {f1(POOL(bm, 'task_prior'))} |")
    add(pl0 + 2, f"{f1(POOL(bm, 'stac_single'))} / {f1(SAME(bm, 'stac_single'))}", f"{f1(POOL(bm, 'stac_single', base=OLD))} / {f1(SAME(bm, 'stac_single', base=OLD))}",
        anc + " " + f1(FAILRATE(bm)[0]), f"| {f1(POOL(bm, 'stac_single'))} / {f1(SAME(bm, 'stac_single'))} |")
    add(pl0 + 3, f1(REPEAT(scope)), f1(REPEAT(scope, OLD)), anc + " " + f1(FAILRATE(bm)[0]), f"| {f1(REPEAT(scope))} |")
    add(pl0 + 4, f1(SAME(bm, "hs0_logreg")), f1(SAME(bm, "hs0_logreg", base=OLD)), anc + " " + f1(FAILRATE(bm)[0]), f"| {f1(SAME(bm, 'hs0_logreg'))} |")
    tw, twn = TWIN(bm)
    two, twno = TWIN(bm, OLD)
    add(pl0 + 5, f"{f1(tw)} ({twn} pairs)", f"{f1(two)} ({twno} pairs)", anc + " " + f1(FAILRATE(bm)[0]), f"| {f1(tw)}")
add(84, f"{f1(POOL('all40', 'task_prior'))} / {f1(POOL('all40', 'stac_single'))}", f"{f1(POOL('all40', 'task_prior', base=OLD))} / {f1(POOL('all40', 'stac_single', base=OLD))}",
    "table of task failure rates scores 82.1 on the pooled metric", ["82.1 on the pooled", "80.4"])
nwp = lambda b, p="seen": int(MS("all40", p, "stac_single", "q025", "atrisk", "within", "n_within_pairs", b))
add(85, f"{f1(SAME('all40', 'stac_single'))} ({nwp(NEW)} pairs)", f"{f1(SAME('all40', 'stac_single', base=OLD))} ({nwp(OLD)} pairs)",
    "which 71.5 remains among still-running rollouts", "71.5 remains among still-running rollouts of the same task (8,600 pairs)")
sr = lambda b: f"{round(min(SAME(s, 'stac_single', base=b) for s in SU))}–{round(max(SAME(s, 'stac_single', base=b) for s in SU))}"
add(86, sr(NEW), sr(OLD), "it differs by suite from 62 to 80", "from 62 to 80")
en = lambda b: f"{f1(POOL('all40', 'stac_energy', base=b))} / {f1(SAME('all40', 'stac_energy', base=b))}; {f1(POOL('all40', 'samp_var_cum', base=b))} / {f1(SAME('all40', 'samp_var_cum', base=b))}"
add(87, en(NEW), en(OLD), "energy-distance STAC", ["energy-distance STAC 79.3 / 70.7", "cumulated sample variance 71.4 / 64.6"])
fc = lambda b: f"{f1(SAME('all40', 'hs0_logreg', base=b))}, {f1(SAME('all40', 'init_knn', base=b))}"
add(88, fc(NEW), fc(OLD), "call are near chance within task (hidden state", "(hidden state 53.7, initial object poses 55.0)")
fp = lambda b: f"{round(min(POOL('all40', d, base=b) for d in ('hs0_logreg', 'init_knn')))}–{round(max(POOL('all40', d, base=b) for d in ('hs0_logreg', 'init_knn')))}"
add(89, fp(NEW), fp(OLD), "although their pooled values are", "74–78", note=f"hs0 pooled {POOL('all40', 'hs0_logreg'):.2f}, init_knn {POOL('all40', 'init_knn'):.2f}")
add(90, str(nwp(NEW)), str(nwp(OLD)), "Seen: five folds over initial states, 8,600 same-task pairs", "8,600 same-task pairs")
add(91, str(nwp(NEW, "unseen")), str(nwp(OLD, "unseen")), "once (eight tasks per fold), 43,428 same-task pairs", "43,428 same-task pairs")
# Table F1
F1R = [(92, "| Task prior |", "task_prior", "seen"), (93, "| ActProbe, instruction only |", "lang_only", "seen"),
       (94, "| ActProbe, instruction only |", "lang_only", "unseen"), (95, "| ActProbe (full) |", "full", "seen"),
       (96, "| ActProbe (full) |", "full", "unseen"), (97, "| ActProbe, action features only |", "feat_only", "seen"),
       (98, "| ActProbe, action features only |", "feat_only", "unseen"), (99, "| SAFE-MLP (hidden states) |", "safe_mlp", "seen"),
       (100, "| SAFE-MLP (hidden states) |", "safe_mlp", "unseen"), (101, "| SAFE-LSTM (hidden states) |", "safe_lstm", "seen"),
       (102, "| SAFE-LSTM (hidden states) |", "safe_lstm", "unseen"), (103, "| STAC-Single (no training) |", "stac_single", "seen"),
       (104, "| STAC-Single (no training) |", "stac_single", "unseen")]
for pl, anc, det, prot in F1R:
    v = lambda b: f"{f1(POOL('all40', det, prot, b))} / {f1(SAME('all40', det, prot, b))}"
    add(pl, v(NEW), v(OLD), anc, (anc + " " + v(NEW)) if prot == "seen" else ("| " + v(NEW) + " |"))
add(105, f"{s1(dP(NEW))} / {dS(NEW):+.2f} ({s1(dSr(NEW))})", f"{s1(dP(OLD))} / {dS(OLD):+.2f} ({s1(dSr(OLD))})",
    "6.5 points above the training-free score on the pooled metric and 1.6 below it among same-task rollouts", ["6.5 points above", "1.6 below"],
    note="-1.6 = rounded operands (exact -1.67)", status="off-by-one-last-digit")
add(106, f"{f1(POOL('all40', 'lang_only'))} against {f1(POOL('all40', 'task_prior'))}", f"{f1(POOL('all40', 'lang_only', base=OLD))} against {f1(POOL('all40', 'task_prior', base=OLD))}",
    "instruction-only variant is the lookup table (81.5 against 82.1)", "(81.5 against 82.1)")
mx = lambda b: s1(max(SAME("all40", d, base=b) for d in ("full", "feat_only", "safe_mlp", "safe_lstm")) - SAME("all40", "stac_single", base=b))
add(107, mx(NEW), mx(OLD), "no learned probe, on actions or on hidden", "no learned probe", note="claim holds (max probe - STAC < 0); no number printed")
lift = lambda b: f"{f1(SAME('all40', 'full', base=b))}; {s1(POOL('all40', 'full', base=b) - POOL('all40', 'task_prior', base=b))}"
add(108, lift(NEW), lift(OLD), "signal: at 70 it is large enough to lift the full probe 5 points above the task prior", ["at 70", "5 points above the task prior"])
am = lambda b: (lambda x: f"{f1(x[0])} at {x[1]:.3f}, observed {f1(x[2])}")(acct(b))
add(109, am(NEW), am(OLD), "the accounting model predicts (85.9", ["85.9 from the task failure rates and a same-task AUROC of 0.699", "86.9"],
    note="own re-implementation of the binormal accounting model on the seen-fold task_prior episodes")
lo18 = lambda b: f"{f1(POOL('all40', 'full', 'seen', b) - POOL('all40', 'full', 'unseen', b))} ({f1(POOL('all40', 'full', 'seen', b))} → {f1(POOL('all40', 'full', 'unseen', b))})"
add(110, lo18(NEW), lo18(OLD), "loses 16 points on the pooled metric (86.9 →", ["loses 16 points", "(86.9 →", "70.6)"])
st = lambda b: f"{f1(SAME('all40', 'full', 'seen', b))} → {f1(SAME('all40', 'full', 'unseen', b))}"
add(111, st(NEW), st(OLD), "while its same-task score does not move (69.9 → 70.8)", "(69.9 → 70.8)")
fo = lambda b: f"{f1(POOL('all40', 'feat_only', 'unseen', b) - POOL('all40', 'full', 'unseen', b))} ({f1(POOL('all40', 'feat_only', 'unseen', b))})"
add(112, fo(NEW), fo(OLD), "its action-only variant is 7.3 points higher (77.9)", "7.3 points higher (77.9)")
add(113, f1(POOL("all40", "lang_only", "unseen")), f1(POOL("all40", "lang_only", "unseen", OLD)), "chance (48.6)", "chance (48.6)")
hu = lambda b: (f"{round(min(POOL('all40', d, 'unseen', b) for d in ('safe_mlp', 'safe_lstm')))}–{round(max(POOL('all40', d, 'unseen', b) for d in ('safe_mlp', 'safe_lstm')))} pooled, "
                f"{round(min(SAME('all40', d, 'unseen', b) for d in ('safe_mlp', 'safe_lstm')))}–{round(max(SAME('all40', d, 'unseen', b) for d in ('safe_mlp', 'safe_lstm')))} same-task")
add(114, hu(NEW), hu(OLD), "The hidden-state probes drop to", "drop to 63–67 pooled and 61–63 among same-task")
bt = lambda b, p, m: (lambda x: f"{s1(x[0])} {ci(x[1], x[2])} {ci(x[3], x[4])}")(BOOT(p, m, "full - stac_single", b))
add(115, bt(NEW, "seen", "PAPER"), bt(OLD, "seen", "PAPER"), "on seen tasks ActProbe − STAC-Single is", ["+6.7 [+5.1, +8.4]", "[+2.8, +11.2]"])
add(116, bt(NEW, "seen", "RUN"), bt(OLD, "seen", "RUN"), "on the pooled metric and −1.0", "−1.0 [−3.4, +1.6] [−3.0, +0.7]", note="re-worded: both intervals include zero ('deficit is not resolved')")
add(117, bt(NEW, "unseen", "PAPER"), bt(OLD, "unseen", "PAPER"), "differences are −9.1", "−9.1 [−11.2, −6.9] [−15.8, −1.9]")
bt2 = lambda b: (lambda x: f"{s1(x[0])} {ci(x[1], x[2])} {ci(x[3], x[4])}")(BOOT("unseen", "RUN", "full - stac_single", b))
add(118, bt2(NEW), bt2(OLD), "differences are −9.1", "and −1.4 [−4.2, +1.2]")
th = lambda b, col: f"{f1(ALT('full', 'easy', col, base=b))} / {f1(ALT('full', 'hard', col, base=b))}"
add(119, th(NEW, "false_alarm_rate"), th(OLD, "false_alarm_rate"), "probe stops 1.7 % of the successes of the easiest third", ["stops 1.7 %", "and 51.6 % of the hardest third"])
add(120, th(NEW, "detection_rate"), th(OLD, "detection_rate"), "(detection 22.6 % and 88.2 %)", "(detection 22.6 % and 88.2 %)")
fpr = lambda b, ds: " / ".join(f1(ALG(d, "unseen", "fpr015_mean", b)) for d in ds)
add(121, fpr(NEW, ("full", "safe_mlp", "safe_lstm")), fpr(OLD, ("full", "safe_mlp", "safe_lstm")), "On unseen tasks it stops 34.8 % of all successes", ["stops 34.8 %", "30.3 % and 27.4 %"])
add(122, fpr(NEW, ("lang_only", "stac_single", "feat_only")), fpr(OLD, ("lang_only", "stac_single", "feat_only")), "the instruction-only probe 29.9 %", ["probe 29.9 %", "15.3 % for the training-free score and 15.3 % for the action-only"])
inf = lambda b, d: f"{f1(ALG(d, 'seen', 'informedness_within_mean', b))} / {f1(ALG(d, 'unseen', 'informedness_within_mean', b))}"
add(123, inf(NEW, "stac_single"), inf(OLD, "stac_single"), "probe. Same-task informedness is highest", "(28.3 and 28.4")
add(124, inf(NEW, "full"), inf(OLD, "full"), "20.4 and 14.5 for the full probe", "20.4 and 14.5 for the full probe")
add(125, inE(NEW), inE(OLD), "state) of LIBERO-10: 2,750 episodes", "2,750 episodes, 902 failures")
mp = lambda b, w: (lambda x: f"{f1(x[0])} {ci_u(x[1], x[2])}, {x[3]} pairs")(MP(w, "stac_single", "deterministic", b))
add(126, mp(NEW, "q=0.25"), mp(OLD, "q=0.25"), "consistency score ranks the failing rollout higher in", "60.7 % [56.1, 65.0] of the 1,190 matched pairs")
add(127, mp(NEW, "q=0.50"), mp(OLD, "q=0.50"), "first quarter of the episode and in 75.5 %", "75.5 % [70.8, 80.0] of the 815 pairs")
pdq = lambda b, det: (lambda x, y: f"{s1(x[0])} {ci(x[1], x[2])} / {s1(y[0])}")(PD("q=0.25", det, base=b), PD("q=0.50", det, base=b))
add(128, pdq(NEW, "full"), pdq(OLD, "full"), "probe is reliably above it there: ActProbe", "ActProbe −1.5 [−4.6, +1.7] / −1.5 points")
pdf = lambda b, det: (lambda x, y: f"{s1(x[0])} {ci(x[1], x[2])} {ci(x[3], x[4])} / {s1(y[0])} {ci(y[1], y[2])} {ci(y[3], y[4])}")(PD("q=0.25", det, base=b), PD("q=0.50", det, base=b))
add(129, pdf(NEW, "feat_only"), pdf(OLD, "feat_only"), "probe is reliably above it there: ActProbe", "its action-only variant −2.3 / −0.7")


def excl(b):
    out = []
    d = csvf(b, "rep_probes/paired_diff.csv")
    for w in ("q=0.25", "q=0.50"):
        for det in ("full", "feat_only", "safe_mlp", "safe_lstm", "lang_only"):
            x = PD(w, det, base=b)
            if x[1] > 0 or x[2] < 0:
                out.append(f"{det} {w} {s1(x[0])}")
    return "; ".join(out)


add(130, excl(NEW), excl(OLD), "No learned", "No learned", status="match",
    note="claim holds: every seed-mean probe difference whose scene interval excludes zero is negative. The patch list's list covers the four probes quoted in the sentence; it omits the instruction-only probe (lang_only q .25 -10.7, q .50 -25.5, also excluding zero, old -10.5 / -24.7), which the sentence does not quote")
add(131, pdf(NEW, "safe_mlp"), pdf(OLD, "safe_mlp"), "SAFE-MLP −3.4 / −4.7", "SAFE-MLP −3.4 / −4.7")
add(132, "pending", None, "after a sweep of twelve configurations", "[pending re-run: SAFE-MLP sweep values]", status="pending")
add(133, pdf(NEW, "safe_lstm"), pdf(OLD, "safe_lstm"), "SAFE-LSTM −2.9 / −6.1", "SAFE-LSTM −2.9 / −6.1")
add(134, "pending", None, "+2.0 [−2.9, +6.8])", "[pending re-run: SAFE-MLP sweep values]", status="pending")
add(135, str(md_scene_types()[1]), str(md_scene_types(OLD)[1]), "Matched pairs exist only in scenes with both outcomes (188 of the", "(188 of the")
add(136, " / ".join(map(str, md_scene_types()[::-1])), " / ".join(map(str, md_scene_types(OLD)[::-1])), "scenes: 244 never fail", "244 never fail, 188 mixed, 68 always fail")
F7 = [("a", "| (a) all same-task pairs"), ("b", "| (b) inside one scene"), ("c", "| (c) between scenes"), ("b-c", "| (b) − (c)"),
      ("d", "| (d) failures of mixed scenes against successes of other scenes"), ("e", "| (e) failures of always-fail"),
      ("f", "| (f) failures of mixed scenes against successes of other mixed"), ("g", "| (g) *successes*"), ("h", "| (h) failures of always-fail scenes against failures")]
pl = 137
for con, anc in F7:
    for q in (.25, .5):
        r = DEC("stac_single", "deterministic", q, con)
        ro = DEC("stac_single", "deterministic", q, con, OLD)
        fm = (lambda r: f"{s1(r.auroc)} {ci(r.init_lo, r.init_hi)}") if con == "b-c" else (lambda r: f"{f1(r.auroc)} {ci_u(r.init_lo, r.init_hi)}")
        add(pl, fm(r), fm(ro), anc, f"| {fm(r)} |" if q == .25 else f"| {fm(r)} |")
        pl += 1
ac = lambda b, q: f"{f1(dv(b, 'a', q) - 50)} → {f1(dv(b, 'b', q) - 50)}"
add(155, ac(NEW, .25), ac(OLD, .25), "Half of the above-chance part of the same-task AUROC is gone", "(20.9 → 10.7")
add(156, ac(NEW, .5), ac(OLD, .5), "points) and a quarter at mid-episode (34.3 → 25.5)", "(34.3 → 25.5)",
    note=f"share lost at q .50 = {100 * (1 - (dv(NEW, 'b', .5) - 50) / (dv(NEW, 'a', .5) - 50)):.1f} %: 'a quarter' fits (old 'three tenths')")
bc = lambda b, det: (lambda r: f"{s1(r.auroc)} {ci(r.init_lo, r.init_hi)} {ci(r.task_lo, r.task_hi)}")(DEC(det, "seed_mean", .25, "b-c", b))
add(157, bc(NEW, "full"), bc(OLD, "full"), "scored by one fold model ((b) − (c) in the first quarter", "−11.5 for ActProbe")
add(158, bc(NEW, "feat_only"), bc(OLD, "feat_only"), "scored by one fold model ((b) − (c) in the first quarter", "−12.3 for its action-only")
add(159, bc(NEW, "safe_mlp"), bc(OLD, "safe_mlp"), "variant, −6.6 for SAFE-MLP", "−6.6 for SAFE-MLP")
add(160, bc(NEW, "safe_lstm"), bc(OLD, "safe_lstm"), "variant, −6.6 for SAFE-MLP", "−10.7 for SAFE-LSTM")
add(161, sl25(NEW), sl25(OLD), "share of the above-chance part lost: 46–59 % in the first", "46–59 % in the first")
add(162, sl50(NEW), sl50(OLD), "quarter, 19–26 % at mid-episode", "19–26 % at mid-episode")
bc50 = lambda b: (lambda r: f"{s1(r.auroc)} {ci(r.init_lo, r.init_hi)} {ci(r.task_lo, r.task_hi)}")(DEC("safe_mlp", "seed_mean", .5, "b-c", b))
add(163, bc50(NEW), bc50(OLD), "where the difference for SAFE-MLP no longer excludes zero", "SAFE-MLP no longer excludes zero")
fb = lambda b: (lambda r: f"{s1(r.auroc)} {ci(r.init_lo, r.init_hi)}")(DEC("stac_single", "deterministic", .25, "f-b", b))
add(164, fb(NEW), fb(OLD), "((f) against (b):", "((f) against (b): −0.6 [−5.7, +4.2])")
add(165, f"{round(dv(NEW, 'e'))} against {round(dv(NEW, 'd'))}", f"{round(dv(OLD, 'e'))} against {round(dv(OLD, 'd'))}", "detector separates far better (80 against 65)", "(80 against 65)")
add(166, f"{round(dv(NEW, 'g'))} / {round(dv(NEW, 'g', .5))}", f"{round(dv(OLD, 'g'))} / {round(dv(OLD, 'g', .5))}", "(58 in the first quarter, 68 at the middle", "(58 in the first quarter, 68 at the middle")
add(167, f"{round(dv(NEW, 'g_high'))} / {round(dv(NEW, 'g_high', .5))}", f"{round(dv(OLD, 'g_high'))} / {round(dv(OLD, 'g_high', .5))}", "73 when the scene fails at least half", ["61 /", "73 when the scene"])
add(168, f"{round(dv(NEW, 'h'))}–{round(dv(NEW, 'h', .5))}", f"{round(dv(OLD, 'h'))}–{round(dv(OLD, 'h', .5))}", "rollouts of mixed scenes (64–65)", "(64–65)")
add(169, f1(MP("q=0.25", "stac_single", "deterministic")[0]), f1(MP("q=0.25", "stac_single", "deterministic", OLD)[0]), "the 60.7 % of the matched pairs", "the 60.7 % of the matched pairs")
add(170, "pending", None, "only 42 % of the episodes", "[pending re-run: π0 checkpoint]", status="pending")
add(171, "pending", None, "((b) − (c) = −4.2", "[pending re-run: π0 checkpoint]", status="pending")
add(172, "pending", None, "row (g) 52.0 and 59.9", "[pending re-run: π0 checkpoint]", status="pending")
# Table D4
D4 = [(173, "| Gate + timer (no detector) |", "all40", "gate+timer"), (174, "| Gate + timer (no detector) |", "libero_10", "gate+timer"),
      (175, "| STAC-Single alone |", "all40", "stac_cumsum_global"), (176, "| STAC-Single alone |", "libero_10", "stac_cumsum_global"),
      (177, "| Gate + STAC-Single OR timer |", "all40", "gate+stac_cumsum_global OR timer"), (178, "| Gate + STAC-Single OR timer |", "libero_10", "gate+stac_cumsum_global OR timer"),
      (179, "| Replicate start gate alone |", "all40", "rep_gate"), (181, "| Replicate start gate, then gate + STAC-Single OR timer |", "all40", "rep+gate+stac_cumsum_global OR timer"),
      (182, "| Start gate on the first-call hidden state |", "all40", "hs0_logreg_global"), (183, "| Start gate on the first-call hidden state |", "libero_10", "hs0_logreg_global"),
      (184, "| ActProbe (full) alone |", "all40", "full_global"), (185, "| ActProbe (full) alone |", "libero_10", "full_global"),
      (186, "| Gate + ActProbe OR timer |", "all40", "gate+full_global OR timer"), (187, "| Gate + ActProbe OR timer |", "libero_10", "gate+full_global OR timer"),
      (188, "| Gate + action-only probe OR timer |", "all40", "gate+feat_only_global OR timer"), (189, "| Gate + SAFE-LSTM OR timer |", "all40", "gate+safe_lstm_global OR timer")]
for pl, anc, st_, rule in D4:
    def dfmt(b, st_=st_, rule=rule):
        m, l, sd1, sd0 = SEL(st_, rule, base=b)
        d = csvf(b, "opvalue_own/selected.csv")
        nseed = len(d[(d.setting == st_) & (d.rule == rule) & (np.isclose(d.budget, .1)) & (d.val_split == "val_loo")])
        return (f"{f1(m)} ± {f1(sd1)} ({f1(l)})" if nseed == 3 else f"{f1(m)} ({f1(l)})"), sd0
    nv, sd0 = dfmt(NEW)
    add(pl, nv, dfmt(OLD)[0], anc, (" " + nv.split(" (")[0]) if True else "", note=f"sd ddof=1 (ddof=0: {sd0:.2f})" if "±" in nv else "")
    C[pl]["expect"] = [nv]
add(180, f1(md_repgate_refused()), f1(md_repgate_refused(OLD)), "| Replicate start gate alone |", "(14.5 % refused)")
ob = lambda b, s, lab, bud: (lambda x: f"{s1(x[0])} {ci(x[1], x[2])} {ci(x[3], x[4])}")(OPB(s, lab, bud, b))
add(190, ob(NEW, "all40", "(6)-(3)", .1), ob(OLD, "all40", "(6)-(3)", .1), "over the detector-free rule on all 40 tasks", ["+9.9 points", "([+6.6, +13.1]; task-cluster [−3.1, +25.4]"],
    note="re-worded: 'so over tasks the gain is not resolved'")
add(191, ob(NEW, "libero_10", "(6)-(3)", .1), ob(OLD, "libero_10", "(6)-(3)", .1), "over the detector-free rule on all 40 tasks", "+19.5 on LIBERO-10")
rg = lambda b: (lambda x: f"{round(x[0])} % at {round(x[1])} %")(SEL("all40", "rep_gate", base=b))
add(192, rg(NEW), rg(OLD), "A start gate on the outcome of the twin avoids", "avoids 66 % of the failing-attempt time at 8 % refused")
add(193, f"{round(SEL('all40', 'hs0_logreg_global')[0])} %", f"{round(SEL('all40', 'hs0_logreg_global', base=OLD)[0])} %", "against 34 % for the first-call probe", "against 34 % for the first-call")
a6 = lambda b, h, j, fc_, sc_: f"{f1(A6(h, j, fc_, b))} % at {f1(A6(h, j, sc_, b))} %"
add(194, a6(NEW, 1, 1, "ft_eval", "sr_eval"), a6(OLD, 1, 1, "ft_eval", "sr_eval"), "refusing a scene after one failed attempt avoids", ["avoids 66.3 % of", "at 11.6 % refused"])
add(195, a6(NEW, 2, 2, "ft_eval", "sr_eval"), a6(OLD, 2, 2, "ft_eval", "sr_eval"), "after two failed attempts 52.5 %", "after two failed attempts 52.5 % at 4.6 %")
add(196, f"{a6(NEW, 1, 1, 'ft_charged', 'sr_charged')} and {a6(NEW, 2, 2, 'ft_charged', 'sr_charged')}", f"{a6(OLD, 1, 1, 'ft_charged', 'sr_charged')} and {a6(OLD, 2, 2, 'ft_charged', 'sr_charged')}",
    "history attempts charged as executed these become", "54.1 % at 9.2 % and 32.4 % at 2.7 %")
l10 = lambda b: (lambda g, s: f"{f1(g[0])} %; {f1(s[0])} % at {f1(s[1])} %")(SEL("libero_10", "gate+timer", base=b), SEL("libero_10", "stac_cumsum_global", base=b))
add(197, l10(NEW), l10(OLD), "suite where the task gate and the timer together reach", "reach 30.5 % and the monitor alone 50.1 % at 8.1 %")
add(198, ob(NEW, "all40", "(full)-(5)", .1), ob(OLD, "all40", "(full)-(5)", .1), "alone under one threshold ActProbe saves", ["saves 8.0 points more", "([+6.6, +9.4]; over tasks [+3.2, +12.0])"])
add(199, f"{round(SEL('all40', 'lang_only_global')[0])} %", f"{round(SEL('all40', 'lang_only_global', base=OLD)[0])} %", "while its instruction-only variant alone saves", "alone saves 46 %")
add(200, ob(NEW, "all40", "(g+full|T)-(6)", .1), ob(OLD, "all40", "(g+full|T)-(6)", .1), "timer made explicit the difference is", "+2.6 ([+1.1, +4.2]; over tasks [−2.5, +9.5]) at the 10 % budget")
add(201, ob(NEW, "all40", "(g+full|T)-(6)", .05), ob(OLD, "all40", "(g+full|T)-(6)", .05), "timer made explicit the difference is", ["+4.7", "([+2.7, +6.9]; over tasks [−4.4, +14.9]) at 5 %"],
    note="re-worded: 'over tasks it is resolved at neither budget'")
add(202, f"{round(md_types_before('### (P) full alone'))} %", f"{round(md_types_before('### (P) full alone', OLD))} %", "ActProbe's stops precede the failure event", "45 % of")
add(203, f"{round(md_types_before('### (5) STAC-Single alone'))} %", f"{round(md_types_before('### (5) STAC-Single alone', OLD))} %", "against 26 % for the consistency score", "against 26 % for the consistency score")
add(204, f"within 3: yes ({f1(71 - succ('libero_10', NEW))}); about 5 below: 5 ({f1(87.3 - msucc(NEW))})", f"within 3: yes ({f1(71 - succ('libero_10', OLD))}); about 5 below: 5 ({f1(87.3 - msucc(OLD))})",
    "three points of its published success rate on LIBERO-10 and five points below", ["three points of its published", "five points below it"])
add(205, "pending", None, "a weak π0 checkpoint on the same scenes", "[pending re-run: π0 checkpoint (−4.2)", status="pending")
bcs = lambda b: (lambda r: f"{s1(r.auroc)} {ci(r.init_lo, r.init_hi)}")(DEC("stac_single", "deterministic", .25, "b-c", b))
add(206, bcs(NEW), bcs(OLD), "−10.3 points; for π0.5 it cannot be resolved", "−10.3 points", note="draft prints -10.3 (patch new); the patch-list text column still says -10.7 (old)")
add(207, "pending", None, "for π0.5 it cannot be resolved with 158 matched pairs", "π0.5 matched pairs (158)]", status="pending")
add(208, "pending", None, "which was also swept", "[pending re-run: SAFE-MLP sweep]", status="pending")
assert set(C) == set(R), sorted(set(R) - set(C))


# ------------------------------------------------------------------ compare
REGIONS_OLD = [(0, 66, "abstract"), (100, 130, "contrib"), (580, 637, "7.1"), (638, 697, "7.2"), (698, 760, "7.3"),
               (850, 900, "8.1"), (1000, 1100, "9")]
REGIONS_NEW = {"abstract": (35, 66), "contrib": (92, 133), "7.1": (593, 637), "7.2": (638, 701), "7.3": (702, 756),
               "8.1": (757, 902), "9": (1016, 1054)}


def region(old_line):
    return next(r for lo, hi, r in REGIONS_OLD if lo <= old_line <= hi)


def find(anchor, reg=None):
    lo, hi = REGIONS_NEW[reg] if reg else (1, len(DRAFT))
    hits = [i for i, l in enumerate(DRAFT) if anchor in l and lo <= i + 1 <= hi]
    return hits


def window(i, table=False):
    return DRAFT[i] if table else " ".join(DRAFT[max(0, i - 1):i + 2])


def canon(s):
    s = nm(s).replace("**", "")
    s = re.sub(r"\s+", " ", s)
    return s


out = []
for pl in sorted(C):
    r, c = R[pl], C[pl]
    reg = region(int(r["line"]))
    hits = find(c["anchor"], reg)
    if not hits:  # try normalised search
        lo, hi = REGIONS_NEW[reg]
        hits = [i for i, l in enumerate(DRAFT) if canon(c["anchor"]) in canon(l) and lo <= i + 1 <= hi]
    tb = c["anchor"].startswith("|")
    dl = hits[0] + 1 if hits else None
    win = window(hits[0], tb) if hits else ""
    if len(hits) > 1:  # pick the hit whose window holds all expected strings
        ok_h = [h for h in hits if all(canon(e) in canon(window(h, tb)) for e in c["expect"])]
        if ok_h:
            dl, win = ok_h[0] + 1, window(ok_h[0], tb)
    draft_ok = bool(hits) and all(canon(e) in canon(win) for e in c["expect"])
    if c["status"] == "pending":
        if hits and not draft_ok:  # the marker closes the sentence: look up to 3 lines further
            win = " ".join(DRAFT[hits[0]:hits[0] + 4])
            draft_ok = all(canon(e) in canon(win) for e in c["expect"])
        status = "not-checked" if draft_ok else "wrong"
        note = ("pending re-run (" + r["reword"].replace("pending: ", "") + "); marker present in the draft" if draft_ok
                else "pending re-run; MARKER MISSING at this place")
        out.append(dict(pl=pl, n=r["n"], dl=dl, reg=reg, text=r["text"], loc=r["loc"], pnew=r["new"], dnew="pending", dold="", pold=r["old"],
                        patch_ok="", draft_ok=draft_ok, status=status, note=note, expect=" ‖ ".join(c["expect"])))
        continue
    patch_ok = canon(c["new"]) == canon(r["new"])
    pold_ok = c["old"] is None or canon(c["old"]) == canon(r["old"])
    if c["status"] == "match" and draft_ok:
        status, patch_ok = "match", True
    elif c["status"]:
        status = c["status"] if (patch_ok and draft_ok) else "wrong"
    else:
        status = "match" if (patch_ok and draft_ok) else "wrong"
    note = c["note"]
    if not patch_ok:
        note = (note + "; " if note else "") + f"patch-list 'new' {r['new']!r} != derived {c['new']!r}"
    if not draft_ok:
        note = (note + "; " if note else "") + f"draft does not print expected {c['expect']} at the anchor line {dl}"
    if not pold_ok:
        note = (note + "; " if note else "") + f"(old column: patch {r['old']!r}, derived from snapshot {c['old']!r})"
    out.append(dict(pl=pl, n=r["n"], dl=dl, reg=reg, text=r["text"], loc=r["loc"], pnew=r["new"], dnew=c["new"], dold=c["old"], pold=r["old"],
                    patch_ok=patch_ok, pold_ok=pold_ok, draft_ok=draft_ok, status=status, note=note, expect=" ‖ ".join(c["expect"])))

with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["pl", "n", "dl", "reg", "text", "loc", "pnew", "dnew", "dold", "pold", "patch_ok", "pold_ok", "draft_ok", "status", "note", "expect"])
    w.writeheader()
    for o in out:
        w.writerow(o)
cnt = Counter(o["status"] for o in out)
print("statuses:", dict(cnt))
for o in out:
    if o["status"] != "match" or not o.get("pold_ok", True):
        print(f"row {o['n']:3d} (pl {o['pl']}) draft L{o['dl']}: {o['status']}: {o['text'][:60]!r} | patch new {o['pnew']!r} | derived {o['dnew']!r} | old p/d {o['pold']!r}/{o['dold']!r} | {o['note']}")
