"""[exp-C10P] Analysis of campaign 10 (direction D17, branching; rule DR-B1, prediction Q51). WRITTEN AND TESTED ON
SYNTHETIC DATA ONLY (scripts/c10_tests.py analyze); not run on campaign-10 data by [exp-C10P].

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/c10_analyze.py                         complete campaign only (refused otherwise)
  nice -n 15 python -B scripts/c10_analyze.py --partial               any state; every table labelled "PARTIAL: n of N"
  options: --campaign DIR (default data/smolvla_nominal/campaign10), --out DIR (default results/method_own/c10_branch)

m = 12 extension (data/smolvla_nominal/campaign10_m12, scripts/c10m12_launch.sh; continuations 4-11 of the same
base rollouts and branch calls; option --extension DIR, default that directory; --no-extension): read when it holds
finished episodes at a branch time ("extended"; an extended branch time must be complete unless --partial, then
labelled "PARTIAL extension q = ...: n of N"). Per extended branch time a separate block per_q[q]["m12"]: records
merged per (base_key, branch_q) with campaign 10's (cont_index 0-11), share of failing among ALL available
prefix-identical continuations (a base enters with >= 1, as at m = 4; the number of bases with fewer than 12 and the
distribution of counts are reported), matched-pair ceiling / monitors / differences as at m = 4, split half with
halves FIXED by continuation-index parity (even {0,2,..,10} / odd {1,3,..,11}; pairs with 12 counted on both bases),
A_m for m = 1..12; per-base m = 12 shares in c10_base_shares_m12.csv. The m = 4 outputs (every key of the m = 4
JSON, c10_base_shares.csv, every line of the m = 4 report in order) are unchanged by the extension (tested).
Registered blocks: DR-B1 (q .25, m = 4), DR-B2 (q .50, m = 4: state / ceiling at both / extend), DR-B3 (each extended
branch time, m = 12; tie-break input = Q53 (b) on the m = 12 shares read from c10_regress.py's JSON, --regress, default
<out>/c10_q53.json: run c10_regress.py first), and "what the rules say": status per branch time (from m = 12 where
extended, else m = 4) and the actions in DR-B1 + DR-B2 + DR-B3's order. Pair accounting per task (planned, entering
each ceiling, dropped because a base has no prefix-identical continuation, pending) at m = 4 and m = 12.

Inputs: <campaign>/plan.jsonl + episodes.jsonl (last record per key; crashed records count as missing), the valid base
records (src/method_own/valid.py: gpu == "1" asserted; outcome / length must equal the plan's), and the saved
per-call monitor scores of the evaluation run (results/method_own/eval/scores/{stac_single,all_gbt}.npz, format of
scripts/e3_eval.py save_scores / load_scores): for each base rollout the score of the SEEN fold whose test part holds
it (campaign 1) or its scene (campaign-2 replicates) = e3_eval's replicate-panel convention. No model is fitted.

Definitions (per branch time q):
  * replay fidelity: share of finished episodes whose replayed prefix is identical to the base record (record field
    c10_prefix_identical: chunks, env-space chunks, actions, proprio state through the branch call, sim state), and
    the share with identical executed actions only (c10_prefix_actions_identical; the quantity of Q51 (a)).
  * control fidelity: share of controls whose whole episode equals the base record, and with the same outcome.
  * share of failing continuations per base rollout: over its finished continuations with an identical prefix
    (primary) / over all finished continuations.
  * ceiling (matched pairs inside a scene): AUROC over the scene's (failing base, succeeding base) pair of the shares,
    ties 1/2; pairs where both bases have >= 1 counted continuation. Bootstrap (src/method_own/metrics.py Boot / stat,
    2,000 draws, seed 20261118): 'scene' = scenes resampled within task, 'task' = tasks resampled.
  * same-task AUROC over base rollouts: all (failing base, succeeding base) pairs of the same task (metrics.stat 'all').
  * monitors on the SAME pairs at the SAME branch step: score = running max of the per-call score over calls
    0 .. c-1, c = min(L, max(1, ceil(q * 50))) (metrics.cut / window: q .25 -> calls 0-12, q .50 -> calls 0-24, i.e.
    exactly the calls BEFORE the branch call: the information the ceiling conditions on contains the monitor's).
  * DR-B1 (q = .25, primary shares): d = ceiling - STAC-Single (matched pairs), task-level interval; the three cases'
    conditions are printed as numbers.
  * Q51 (a)-(e) values against the registered ranges (inside / outside).
  * attenuation by m = 4 (split-half): on pairs whose two bases have 4 counted continuations: A_half = mean of the
    matched-pair AUROCs computed from continuations {0,1} and from {2,3}; A_4 = from all four; r_half = Pearson
    correlation over pairs of the within-pair share differences (fail - succ) of the two halves (= reliability of a
    2-continuation difference under the assumptions below); R_4 = 2 r_half / (1 + r_half) (Spearman-Brown);
    A_inf = Phi(Phi^-1(A_4) / sqrt(R_4)) (binormal disattenuation); consistency: A_4 predicted from A_half,
    Phi(Phi^-1(A_half) sqrt(R_4 / r_half)), against the observed A_4. Also A_m for m = 1..4 (mean over all subsets of
    size m of the continuation indices, same subset for both bases of a pair).
    Assumptions: continuations are exchangeable, independent draws given the state at the branch call; the
    within-pair difference of shares = true difference + independent error (classical measurement error, error
    variance not depending on the true value: violated by binomial errors, whose variance is p(1-p)/m); the
    difference is approximately normal (binormal AUROC) -- it is discrete (steps of 1/m), so A_inf is a model-based
    extrapolation, not an unbiased estimate. Reported with task-level intervals.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import itertools
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
from method_own import metrics as MO  # noqa: E402

SCORES = RUN / "results/method_own/eval/scores"
FOLDS = RUN / "results/own/audit/folds/all40"
MONITORS = {"stac_single": "STAC-Single", "all_gbt": "all_gbt"}
LIMIT_CALLS = 50
Q51 = dict(a=(90.0, 100.0), b=(62.0, 75.0), c=(80.0, 92.0), d=(45.0, 90.0), e=(-3.0, 3.0))


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


# ------------------------------------------------------------------ inputs
def load_scores(path):
    """= scripts/e3_eval.py load_scores (same file format: keys, fold, off, values)."""
    z = np.load(path, allow_pickle=False)
    out = defaultdict(dict)
    off, vals = z["off"], z["values"]
    for j, (k, f) in enumerate(zip(z["keys"], z["fold"])):
        out[str(f)][str(k)] = np.asarray(vals[off[j]:off[j + 1]], float)
    return dict(out)


def seen_fold_scores(name, base_recs):
    """{uid: per-call score} from the seen fold whose test part holds the episode (campaign 1) or its scene
    (campaign 2) -- e3_eval.replicate_panel / c2_of_test convention. Asserts exactly one fold per episode."""
    S = load_scores(SCORES / f"{name}.npz")
    out = {}
    for k in range(5):
        f = f"seen_{k}"
        test = set(json.loads((FOLDS / f"{f}.json").read_text())["test"])
        test_scenes = {u.rsplit("|seed", 1)[0] + "|init" + u.rsplit("|init", 1)[1] for u in test}
        for uid, r in base_recs.items():
            scene = f"{r['task']}|init{r['init']}"
            mine = (uid in test) if r["campaign"] == 1 else (scene in test_scenes)
            if mine:
                assert uid not in out, (name, uid, "in two seen folds")
                assert uid in S[f], (name, uid, f, "no saved score")
                out[uid] = S[f][uid]
    missing = [u for u in base_recs if u not in out]
    assert not missing, (name, len(missing), missing[:3])
    for uid, s in out.items():
        assert len(s) == base_recs[uid]["n_calls"], (name, uid)
    return out


def window_score(s, q):
    ep = dict(length=len(s), limit_calls=LIMIT_CALLS)
    c = MO.cut([ep], q)[0]
    return float(MO.window([s], c)[0]), int(c[0])


def base_records(keys):
    from method_own import valid as V
    out = {}
    for c in (1, 2):
        for r in V.records(c):
            if r["key"] in keys:
                out[r["key"]] = r
    return out


# ------------------------------------------------------------------ statistics
def cmpv(a, b):
    return 1.0 if a > b else (0.5 if a == b else 0.0)


def pair_blocks(pairs):
    """pairs: list of (task, scene, v_fail, v_succ) -> metrics.stat blocks with the matched pairs on the diagonal."""
    by = defaultdict(list)
    for t, g, vf, vs in pairs:
        by[t].append((g, cmpv(vf, vs)))
    blocks = []
    for t, lst in by.items():
        scenes = [g for g, _ in lst]
        blocks.append(dict(task=t, scenes=scenes, U=np.diag([c for _, c in lst]), N=np.eye(len(lst))))
    return blocks


def same_task_blocks(bases):
    """bases: list of (task, scene, label (1 = fail), v)."""
    by = defaultdict(list)
    for t, g, y, v in bases:
        by[t].append((g, y, v))
    blocks = []
    for t, lst in by.items():
        scenes = sorted({g for g, _, _ in lst})
        ix = {g: j for j, g in enumerate(scenes)}
        G = len(scenes)
        U, N = np.zeros((G, G)), np.zeros((G, G))
        F = [(ix[g], v) for g, y, v in lst if y == 1]
        S = [(ix[g], v) for g, y, v in lst if y == 0]
        if not F or not S:
            continue
        for gf, vf in F:
            for gs, vs in S:
                U[gf, gs] += cmpv(vf, vs)
                N[gf, gs] += 1
        blocks.append(dict(task=t, scenes=scenes, U=U, N=N))
    return blocks


def summarize(st):
    out = dict(value=st["value"], pairs=st["pairs"])
    if "boot_scene" in st:
        out["scene_ci"] = MO.interval(st["boot_scene"])
        out["task_ci"] = MO.interval(st["boot_task"])
    return out


def split_half(pairs4, boot_fn=None, halves=((0, 1), (2, 3)), M=4,
               names=("A_01", "A_23", "A_4", "R_4", "A_4_predicted")):
    """pairs4: list of (task, scene, outcomes_fail[M], outcomes_succ[M]) with outcomes 1 = fail (positions = the
    continuation indices 0..M-1). Halves are FIXED by continuation index (m = 4: {0,1} / {2,3}; m = 12: even / odd
    index), never by outcome. Returns point estimates (and per-draw arrays when boot_fn(weights) is given)."""
    if not pairs4:
        return dict(n_pairs=0)
    F = np.array([p[2] for p in pairs4], float)
    S = np.array([p[3] for p in pairs4], float)

    def auc(sf, ss, w):
        c = np.where(sf > ss, 1.0, np.where(sf == ss, 0.5, 0.0))
        return 100 * float((w * c).sum() / w.sum())

    def corr(x, y, w):
        w = w / w.sum()
        mx, my = (w * x).sum(), (w * y).sum()
        vx, vy = (w * (x - mx) ** 2).sum(), (w * (y - my) ** 2).sum()
        return float((w * (x - mx) * (y - my)).sum() / math.sqrt(vx * vy)) if vx > 0 and vy > 0 else math.nan

    hA, hB = list(halves[0]), list(halves[1])

    def est(w):
        h1f, h1s = F[:, hA].mean(1), S[:, hA].mean(1)
        h2f, h2s = F[:, hB].mean(1), S[:, hB].mean(1)
        a01, a23 = auc(h1f, h1s, w), auc(h2f, h2s, w)
        a4 = auc(F.mean(1), S.mean(1), w)
        r = corr(h1f - h1s, h2f - h2s, w)
        R4 = 2 * r / (1 + r) if np.isfinite(r) and r > -1 else math.nan
        ok = np.isfinite(R4) and R4 > 0 and 0 < a4 < 100
        ainf = 100 * float(norm.cdf(norm.ppf(a4 / 100) / math.sqrt(R4))) if ok else math.nan
        ah = (a01 + a23) / 2
        okp = np.isfinite(r) and r > 0 and 0 < ah < 100 and np.isfinite(R4) and R4 > 0
        a4_pred = 100 * float(norm.cdf(norm.ppf(ah / 100) * math.sqrt(R4 / r))) if okp else math.nan
        return {names[0]: a01, names[1]: a23, "A_half": ah, names[2]: a4, "r_half": r, names[3]: R4,
                "A_inf_binormal": ainf, names[4]: a4_pred}

    w1 = np.ones(len(pairs4))
    out = dict(n_pairs=len(pairs4), **est(w1))
    am = {}
    for m in range(1, M + 1):
        vals = [auc(F[:, list(s)].mean(1), S[:, list(s)].mean(1), w1) for s in itertools.combinations(range(M), m)]
        am[m] = float(np.mean(vals))
    out["A_m_subset_mean"] = am
    if boot_fn is not None:
        for lvl, W in boot_fn().items():
            draws = [est(W[b]) for b in range(W.shape[0]) if W[b].sum() > 0]
            for k in ("A_half", names[2], "r_half", "A_inf_binormal"):
                out[f"{k}_{lvl}_ci"] = MO.interval([d[k] for d in draws])
    return out


def pairs_block(bases, kind, M=4, sh_kw=None):
    """matched-pair statistics of one share kind ('pi' = prefix-identical continuations, 'all'); M = the number of
    continuation indices (4 in campaign 10, 12 with the extension). A base enters when it has >= 1 counted
    continuation (share defined); the split half uses pairs whose two bases have all M counted."""
    by_scene = defaultdict(dict)
    for bk, b in bases.items():
        by_scene[b["scene"]][b["role"]] = b
    pairs = [(d["fail"]["task"], g, d["fail"], d["succ"]) for g, d in sorted(by_scene.items())
             if "fail" in d and "succ" in d and np.isfinite(d["fail"][f"share_{kind}"]) and
             np.isfinite(d["succ"][f"share_{kind}"])]
    K = dict(n_pairs=len(pairs), n_pairs_planned=len(by_scene), n_tasks=len({p[0] for p in pairs}))
    if not pairs:
        return K
    boot = MO.Boot({g: t for t, g, _, _ in pairs})
    sts = {}
    for name, key in [("ceiling", f"share_{kind}")] + [(m, m) for m in MONITORS]:
        st = MO.stat(pair_blocks([(t, g, f[key], s[key]) for t, g, f, s in pairs]), "within", boot)
        sts[name] = st
        K[name] = summarize(st)
    for m in MONITORS:
        d = sts["ceiling"]["boot_task"] - sts[m]["boot_task"]
        ds = sts["ceiling"]["boot_scene"] - sts[m]["boot_scene"]
        K[f"ceiling_minus_{m}"] = dict(value=K["ceiling"]["value"] - K[m]["value"], task_ci=MO.interval(d),
                                       scene_ci=MO.interval(ds))
    d = sts["all_gbt"]["boot_task"] - sts["stac_single"]["boot_task"]
    K["all_gbt_minus_stac_single"] = dict(value=K["all_gbt"]["value"] - K["stac_single"]["value"],
                                          task_ci=MO.interval(d),
                                          scene_ci=MO.interval(sts["all_gbt"]["boot_scene"] - sts["stac_single"]["boot_scene"]))
    with np.errstate(divide="ignore", invalid="ignore"):
        rt = 100 * (sts["stac_single"]["boot_task"] - 50) / (sts["ceiling"]["boot_task"] - 50)
        rt = np.where(sts["ceiling"]["boot_task"] > 50, rt, np.nan)
    cv = K["ceiling"]["value"]
    K["ratio_above_chance_stac_over_ceiling"] = dict(
        value=100 * (K["stac_single"]["value"] - 50) / (cv - 50) if cv > 50 else math.nan,
        task_ci=MO.interval(rt), n_task_draws_ceiling_le_50=int(np.sum(sts["ceiling"]["boot_task"] <= 50)))
    # same-task over base rollouts (bases with a share)
    bl = [(b["task"], b["scene"], b["y"], b) for b in bases.values() if np.isfinite(b[f"share_{kind}"])]
    bt2 = MO.Boot({b[1]: b[0] for b in bl})
    for name, key in [("ceiling", f"share_{kind}")] + [(m, m) for m in MONITORS]:
        st = MO.stat(same_task_blocks([(t, g, y, b[key]) for t, g, y, b in bl]), "all", bt2)
        K[f"same_task_{name}"] = summarize(st)
    # split half (pairs whose two bases have all M continuations counted)
    p4 = [(t, g, [f[f"out_{kind}"][i] for i in range(M)], [s[f"out_{kind}"][i] for i in range(M)])
          for t, g, f, s in pairs if len(f[f"out_{kind}"]) == M and len(s[f"out_{kind}"]) == M]
    if p4:
        b4 = MO.Boot({g: t for t, g, _, _ in p4})
        six = [b4.six[g] for _, g, _, _ in p4]
        K["split_half"] = split_half(p4, lambda: {"scene": b4.Wi[:, six], "task": b4.Wt[:, six]}, **(sh_kw or {}))
    else:
        K["split_half"] = dict(n_pairs=0)
    return K


def pair_accounting(bases):
    """per task: planned pairs; pairs entering each ceiling ('pi' / 'all'); pairs dropped because a base has finished
    continuations but none with an identical prefix (listed); pairs with a base without any finished continuation."""
    by_scene = defaultdict(dict)
    for bk, b in bases.items():
        by_scene[b["scene"]][b["role"]] = dict(b, base_key=bk)
    out = {}
    for g, d in sorted(by_scene.items()):
        t = next(iter(d.values()))["task"]
        a = out.setdefault(t, dict(planned=0, enter_pi=0, enter_all=0, dropped_no_identical=[], pending=0))
        a["planned"] += 1
        if "fail" not in d or "succ" not in d:
            continue
        both = (d["fail"], d["succ"])
        a["enter_pi"] += int(all(len(b["out_pi"]) > 0 for b in both))
        a["enter_all"] += int(all(len(b["out_all"]) > 0 for b in both))
        if any(len(b["out_all"]) == 0 for b in both):
            a["pending"] += 1
        elif any(len(b["out_pi"]) == 0 for b in both):
            a["dropped_no_identical"].append(dict(scene=g, bases=[
                dict(role=b["role"], base_key=b["base_key"], n_finished=len(b["out_all"]), n_identical=len(b["out_pi"]))
                for b in both if len(b["out_pi"]) == 0]))
    return out


EVEN, ODD = tuple(range(0, 12, 2)), tuple(range(1, 12, 2))


def load_extension(ext_dir, c10_plan, partial):
    """records of the m = 12 extension (continuations 4-11) per branch time. A branch time is 'extended' when at
    least one of its extension episodes finished; an extended branch time must be complete unless partial."""
    ext_dir = Path(ext_dir)
    if not (ext_dir / "plan.jsonl").exists():
        return None
    plan = jl(ext_dir / "plan.jsonl")
    ref = {(it["base_key"], it["branch_q"]) for it in c10_plan if not it["control"]}
    assert all((it["base_key"], it["branch_q"]) in ref and 4 <= it["cont_index"] <= 11 for it in plan), \
        "extension items do not match campaign 10's base rollouts / indices 4-11"
    last = {}
    if (ext_dir / "episodes.jsonl").exists():
        for r in jl(ext_dir / "episodes.jsonl"):
            last[r["key"]] = r
    done = {k: r for k, r in last.items() if not r.get("error") and r.get("success") is not None}
    info, qs = {}, []
    for q in sorted({it["branch_q"] for it in plan}):
        its = [it for it in plan if it["branch_q"] == q]
        n = sum(1 for it in its if it["key"] in done)
        info[q] = dict(n_planned=len(its), n_finished=n,
                       label="" if n == len(its) else f"PARTIAL extension q = {q}: {n} of {len(its)}")
        if n > 0:
            if n < len(its) and not partial:
                print(f"[c10_analyze] REFUSED: extension {ext_dir} incomplete at q = {q} ({n} of {len(its)}); use --partial",
                      file=sys.stderr)
                sys.exit(2)
            qs.append(q)
    return dict(dir=str(ext_dir), plan=plan, done=done, info=info, qs_with_data=qs)


def m12_block(q, bases, ext):
    """bases at q with continuations 0-3 (campaign 10) + 4-11 (extension) merged; ceiling over all counted ones
    (share of failing among the prefix-identical continuations available; a base needs >= 1, as at m = 4)."""
    import copy
    b12 = copy.deepcopy(bases)
    fin = []
    for it in ext["plan"]:
        if it["branch_q"] != q or it["key"] not in ext["done"]:
            continue
        r = ext["done"][it["key"]]
        fin.append(r)
        b = b12[it["base_key"]]
        o = int(not r["success"])
        b["out_all"][it["cont_index"]] = o
        if r.get("c10_prefix_identical"):
            b["out_pi"][it["cont_index"]] = o
    rows = []
    for bk, b in b12.items():
        for kind in ("pi", "all"):
            d = b[f"out_{kind}"]
            b[f"share_{kind}"] = (sum(d.values()) / len(d)) if d else math.nan
        rows.append(dict(q=q, m=12, base_key=bk, task=b["task"], scene=b["scene"], role=b["role"],
                         n_cont_prefix_identical=len(b["out_pi"]), n_fail_prefix_identical=sum(b["out_pi"].values()),
                         n_cont_all=len(b["out_all"]), n_fail_all=sum(b["out_all"].values()),
                         share_prefix_identical=b["share_pi"], share_all=b["share_all"],
                         stac_single_window=b["stac_single"], all_gbt_window=b["all_gbt"], monitor_calls=b["cut"]))
    n_pi = Counter(len(b["out_pi"]) for b in b12.values())
    kw = dict(halves=(EVEN, ODD), M=12, names=("A_even", "A_odd", "A_12", "R_12", "A_12_predicted"))
    out = dict(label=ext["info"][q]["label"], n_ext_planned=ext["info"][q]["n_planned"], n_ext_finished=len(fin),
               ext_prefix_identical=sum(bool(r.get("c10_prefix_identical")) for r in fin),
               n_bases=len(b12), n_bases_lt12_identical=sum(1 for b in b12.values() if len(b["out_pi"]) < 12),
               n_identical_distribution={int(k): v for k, v in sorted(n_pi.items())},
               min_continuations_per_base=1,
               pairs_pi=pairs_block(b12, "pi", M=12, sh_kw=kw), pairs_all=pairs_block(b12, "all", M=12, sh_kw=kw),
               pair_accounting=pair_accounting(b12))
    return out, rows


def status_of(d, ci):
    """thresholds of DR-B1 / DR-B2 / DR-B3: 'state' (d >= 8 and task-CI lower > 0), 'at ceiling' (d < 4 and upper < 8),
    'in between' otherwise; None when not computable (no usable pair)."""
    if d is None or ci is None or not (np.isfinite(d) and np.all(np.isfinite(ci))):
        return None
    if d >= 8 and ci[0] > 0:
        return "state"
    if d < 4 and ci[1] < 8:
        return "at ceiling"
    return "in between"


def rules(st4, st12, tiebreak):
    """mechanical reading of DR-B1 + DR-B2 + DR-B3 (registered wording). st4 / st12: {q: status or None} (st12 only for
    extended branch times); tiebreak: {q: dict(value, task_ci) of Q53 (b) on the m = 12 shares}."""
    Q = (0.25, 0.5)
    name = {0.25: "q = .25", 0.5: "q = .50"}
    eff = {q: (st12[q] if q in st12 else st4.get(q)) for q in Q}
    src = {q: ("m = 12 (DR-B3)" if q in st12 else "m = 4") for q in Q}
    act = []
    missing = [q for q in Q if eff[q] is None]
    if missing:
        act.append("not decidable: no usable matched pairs at " + ", ".join(name[q] for q in missing))
        return dict(status={str(q): v for q, v in eff.items()}, source={str(q): v for q, v in src.items()}, actions=act)
    if eff[0.25] == "state":
        act.append("q = .25: the information is in the state -> next direction is a branch-supervised monitor, and "
                   "campaign 9's budget goes to its training data (DR-B1" + (", DR-B3)" if 0.25 in st12 else ")"))
    if eff[0.5] == "state":
        act.append("q = .50: a branch-supervised monitor is pursued for the mid-episode regime, whatever q = .25 says (DR-B2"
                   + (", DR-B3)" if 0.5 in st12 else ")"))
    if eff[0.25] == eff[0.5] == "at ceiling":
        act.append("at the ceiling at BOTH branch times: run-time monitors are at the ceiling inside a scene and the search "
                   "for better ones ends (DR-B2" + (", m = 12 at an extended branch time, DR-B3)" if st12 else ")"))
    else:
        if eff[0.25] == "at ceiling":
            act.append("q = .25: run-time monitors are at the ceiling in the first quarter: no further screening of run-time "
                       "monitors there (DR-B1" + (", DR-B3)" if 0.25 in st12 else ")"))
        if eff[0.5] == "at ceiling":
            act.append("q = .50: at the ceiling there (" + ("DR-B3" if 0.5 in st12 else "DR-B2 needs both branch times") + ")")
    undecided = [q for q in Q if eff[q] == "in between" and q not in st12]
    tb50 = tiebreak.get(0.5)
    tb50_known = bool(tb50 and tb50.get("value") is not None and np.isfinite(tb50["value"]))
    tb50_met = tb50_known and bool(tb50["value"] >= 4 and tb50["task_ci"][0] > 0)
    q50_still = 0.5 in st12 and eff[0.5] == "in between"
    if undecided == [0.25] and q50_still and tb50_met:
        act.append("q = .25 in between, but q = .50 decided for the branch-supervised direction (tie-break): q = .25 is not "
                   "extended (DR-B3)")
        undecided = []
    elif undecided == [0.25] and q50_still and not tb50_known:
        act.append("q = .25 in between: whether q = .25 is extended depends on q = .50's tie-break (extended only if q = .50 "
                   "did not decide for the branch-supervised direction) (DR-B3)")
        undecided = []
    if len(undecided) == 2:
        act.append("both branch times in between after m = 4: extend q = .50 first (scripts/c10m12_launch.sh --q 50), then "
                   "q = .25 only if q = .50 did not decide for the branch-supervised direction (DR-B3)")
    elif undecided == [0.25] and eff[0.5] == "state":
        act.append("q = .25 in between, but q = .50 decided for the branch-supervised direction: q = .25 is not extended "
                   "(DR-B3)")
    elif undecided:
        q = undecided[0]
        act.append(f"{name[q]} in between: m = 12 continuations at {name[q]} before deciding (scripts/c10m12_launch.sh "
                   f"--q {int(q * 100)}) (DR-B1 / DR-B2 / DR-B3)")
    for q in Q:
        if q in st12 and eff[q] == "in between":
            tb = tiebreak.get(q)
            if not tb or tb.get("value") is None or not np.isfinite(tb["value"]):
                act.append(f"{name[q]} still in between after 12: tie-break input (Q53 (b) on the m = 12 shares) missing: "
                           f"run scripts/c10_regress.py, then this script (DR-B3)")
                continue
            met = bool(tb["value"] >= 4 and tb["task_ci"][0] > 0)
            act.append(f"{name[q]} still in between after 12 -> no further continuations; tie-break Q53 (b): privileged "
                       f"state regression - STAC-Single = {tb['value']:.1f}, task CI [{tb['task_ci'][0]:.1f}, "
                       f"{tb['task_ci'][1]:.1f}] -> " + (
                           "at least 4 with the interval excluding zero: the branch-supervised monitor is the next "
                           "direction (DR-B3)" if met else
                           "not (>= 4 with the interval excluding zero): campaign 9 (D16) runs as prepared and run-time "
                           "monitors inside a scene are not screened further (DR-B3)"))
    return dict(status={str(q): v for q, v in eff.items()}, source={str(q): v for q, v in src.items()}, actions=act)


# ------------------------------------------------------------------ main analysis
def synthetic_monitor_scores(name, base_recs):
    """TEST ONLY (--synthetic-monitors): per-call random-walk scores, deterministic in (name, uid)."""
    import zlib
    out = {}
    for uid, r in base_recs.items():
        g = np.random.default_rng(zlib.crc32(f"{name}|{uid}".encode()))
        out[uid] = np.cumsum(np.abs(g.normal(0.0, 1.0, int(r["n_calls"]))))
    return out


def analyze(camp: Path, partial: bool, synthetic_monitors: bool = False, ext_dir=None, regress_json=None):
    plan = jl(camp / "plan.jsonl")
    N = len(plan)
    last = {}
    if (camp / "episodes.jsonl").exists():
        for r in jl(camp / "episodes.jsonl"):
            last[r["key"]] = r
    done = {k: r for k, r in last.items() if not r.get("error") and r.get("success") is not None}
    n_done = sum(1 for it in plan if it["key"] in done)
    complete = n_done == N
    if not complete and not partial:
        print(f"[c10_analyze] REFUSED: campaign incomplete ({n_done} of {N} planned episodes finished without error); "
              f"use --partial for a labelled partial analysis", file=sys.stderr)
        sys.exit(2)
    label = "" if complete else f"PARTIAL: {n_done} of {N}"
    base_keys = sorted({it["base_key"] for it in plan})
    brec = base_records(set(base_keys))
    assert len(brec) == len(base_keys), "base records missing from the valid sets"
    for it in plan:
        b = brec[it["base_key"]]
        assert bool(b["success"]) == bool(it["base_success"]) and int(b["T"]) == int(it["base_T"]), it["base_key"]
    mfun = synthetic_monitor_scores if synthetic_monitors else seen_fold_scores
    mon = {m: mfun(m, {k: brec[k] for k in base_keys}) for m in MONITORS}
    R = dict(label=label, n_planned=N, n_finished=n_done, complete=complete, synthetic_monitors=synthetic_monitors,
             synthetic_records=any(r.get("synthetic") for r in last.values()),
             n_crashed_last=sum(1 for it in plan if it["key"] in last and last[it["key"]].get("error")), per_q={})
    rows_csv, rows_csv_m12 = [], []
    ext = load_extension(ext_dir, plan, partial) if ext_dir is not None else None
    for q in sorted({it["branch_q"] for it in plan}):
        its = [it for it in plan if it["branch_q"] == q]
        cont = [it for it in its if not it["control"]]
        ctl = [it for it in its if it["control"]]
        fin_c = [done[it["key"]] for it in cont if it["key"] in done]
        fin_k = [done[it["key"]] for it in ctl if it["key"] in done]
        fin_all = fin_c + fin_k
        Rq = dict(n_cont_planned=len(cont), n_cont_finished=len(fin_c), n_ctl_planned=len(ctl), n_ctl_finished=len(fin_k))
        share = lambda xs, f: (100 * sum(bool(f(x)) for x in xs) / len(xs)) if xs else math.nan  # noqa: E731
        Rq["replay"] = dict(
            prefix_identical_cont=share(fin_c, lambda r: r.get("c10_prefix_identical")),
            prefix_actions_identical_cont=share(fin_c, lambda r: r.get("c10_prefix_actions_identical")),
            prefix_identical_all=share(fin_all, lambda r: r.get("c10_prefix_identical")),
            prefix_actions_identical_all=share(fin_all, lambda r: r.get("c10_prefix_actions_identical")),
            scene_identical_all=share(fin_all, lambda r: r.get("c10_scene_identical")),
            n=len(fin_all),
            first_diff_call=dict(Counter(r.get("c10_prefix_first_diff_call") for r in fin_all
                                         if r.get("c10_prefix_first_diff_call") is not None)))
        Rq["control"] = dict(n=len(fin_k), full_identical=share(fin_k, lambda r: r.get("c10_full_identical")),
                             same_outcome=share(fin_k, lambda r: bool(r["success"]) == bool(r["base_success"])),
                             prefix_identical=share(fin_k, lambda r: r.get("c10_prefix_identical")))
        # per-base shares
        bases = {}
        for it in cont:
            b = bases.setdefault(it["base_key"], dict(task=it["task"], scene=it["scene"], role=it["pair_role"],
                                                      y=int(not it["base_success"]), out_pi={}, out_all={}))
            r = done.get(it["key"])
            if r is None:
                continue
            o = int(not r["success"])
            b["out_all"][it["cont_index"]] = o
            if r.get("c10_prefix_identical"):
                b["out_pi"][it["cont_index"]] = o
        for bk, b in bases.items():
            for m in MONITORS:
                b[m], b["cut"] = window_score(mon[m][bk], q)
            for kind in ("pi", "all"):
                d = b[f"out_{kind}"]
                b[f"share_{kind}"] = (sum(d.values()) / len(d)) if d else math.nan
            rows_csv.append(dict(q=q, base_key=bk, task=b["task"], scene=b["scene"], role=b["role"],
                                 n_cont_prefix_identical=len(b["out_pi"]), n_fail_prefix_identical=sum(b["out_pi"].values()),
                                 n_cont_all=len(b["out_all"]), n_fail_all=sum(b["out_all"].values()),
                                 share_prefix_identical=b["share_pi"], share_all=b["share_all"],
                                 stac_single_window=b["stac_single"], all_gbt_window=b["all_gbt"], monitor_calls=b["cut"]))
        Rq["share_distribution"] = {
            kind: {role: dict(Counter(round(b[f"share_{kind}"], 4) for b in bases.values() if b["role"] == role and
                                      np.isfinite(b[f"share_{kind}"]))) for role in ("fail", "succ")}
            for kind in ("pi", "all")}
        for kind in ("pi", "all"):
            Rq[f"pairs_{kind}"] = pairs_block(bases, kind)
        Rq["pair_accounting"] = pair_accounting(bases)
        if ext is not None and q in ext["qs_with_data"]:
            Rq["m12"], rows12 = m12_block(q, bases, ext)
            rows_csv_m12.extend(rows12)
        R["per_q"][str(q)] = Rq
    # registered quantities
    q25, q50 = R["per_q"].get("0.25", {}), R["per_q"].get("0.5", {})
    P25, P50 = q25.get("pairs_pi", {}), q50.get("pairs_pi", {})

    def io(v, rng):
        return "n/a" if v is None or not np.isfinite(v) else ("inside" if rng[0] <= v <= rng[1] else "outside")
    reg = {}
    va = q25.get("replay", {}).get("prefix_actions_identical_all", math.nan)
    reg["Q51a"] = dict(what="share of q=.25 replays (continuations + controls) with executed actions identical to the "
                            "record before step 130", value=va, range=Q51["a"], status=io(va, Q51["a"]))
    for part, P, qq in (("Q51b", P25, ".25"), ("Q51c", P50, ".50")):
        v = P.get("ceiling", {}).get("value", math.nan)
        reg[part] = dict(what=f"ceiling (matched pairs, m = 4, prefix-identical continuations) at q = {qq}", value=v,
                         task_ci=P.get("ceiling", {}).get("task_ci"), range=Q51[part[-1]], status=io(v, Q51[part[-1]]))
    v = P25.get("ratio_above_chance_stac_over_ceiling", {}).get("value", math.nan)
    reg["Q51d"] = dict(what="100 (STAC-Single - 50) / (ceiling - 50), same pairs, q = .25", value=v,
                       task_ci=P25.get("ratio_above_chance_stac_over_ceiling", {}).get("task_ci"), range=Q51["d"],
                       status=io(v, Q51["d"]))
    for qq, P in ((".25", P25), (".50", P50)):
        v = P.get("all_gbt_minus_stac_single", {}).get("value", math.nan)
        reg[f"Q51e_q{qq}"] = dict(what=f"all_gbt - STAC-Single, same pairs, q = {qq}", value=v,
                                  task_ci=P.get("all_gbt_minus_stac_single", {}).get("task_ci"), range=Q51["e"],
                                  status=io(v, Q51["e"]))
    reg["Q51e_both"] = dict(status="n/a" if "n/a" in (reg["Q51e_q.25"]["status"], reg["Q51e_q.50"]["status"]) else
                            ("inside" if reg["Q51e_q.25"]["status"] == reg["Q51e_q.50"]["status"] == "inside" else "outside"))
    d = P25.get("ceiling_minus_stac_single", {})
    dv, ci = d.get("value", math.nan), d.get("task_ci", (math.nan, math.nan))
    reg["DR-B1"] = dict(d=dv, task_ci=ci,
                        case1=dict(rule="d >= 8 and task-CI lower > 0", d_ge_8=bool(dv >= 8), lower_gt_0=bool(ci[0] > 0),
                                   met=bool(dv >= 8 and ci[0] > 0)),
                        case2=dict(rule="d < 4 and task-CI upper < 8", d_lt_4=bool(dv < 4), upper_lt_8=bool(ci[1] < 8),
                                   met=bool(dv < 4 and ci[1] < 8)),
                        case3=dict(rule="neither case 1 nor case 2", met=bool(not (dv >= 8 and ci[0] > 0) and
                                                                             not (dv < 4 and ci[1] < 8))))
    if not (np.isfinite(dv) and np.all(np.isfinite(ci))):  # no pairs at q = .25: no case can be decided
        for c_ in ("case1", "case2", "case3"):
            reg["DR-B1"][c_]["met"] = None
    # DR-B2 (q = .50, m = 4), DR-B3 (extended branch times, m = 12) and the combined reading (new keys only)
    st4 = {}
    for q, P in ((0.25, P25), (0.5, P50)):
        dd = P.get("ceiling_minus_stac_single", {})
        st4[q] = status_of(dd.get("value", math.nan), dd.get("task_ci", (math.nan, math.nan)))
    d = P50.get("ceiling_minus_stac_single", {})
    dv5, ci5 = d.get("value", math.nan), d.get("task_ci", (math.nan, math.nan))
    ok5 = bool(np.isfinite(dv5) and np.all(np.isfinite(ci5)))
    both_known = st4[0.25] is not None and st4[0.5] is not None
    reg["DR-B2"] = dict(
        d=dv5, task_ci=ci5, status_q25=st4[0.25], status_q50=st4[0.5],
        case_state=dict(rule="q = .50: d >= 8 and task-CI lower > 0", met=bool(dv5 >= 8 and ci5[0] > 0) if ok5 else None),
        case_ceiling_both=dict(rule="d < 4 and task-CI upper < 8 at BOTH branch times",
                               met=(st4[0.25] == st4[0.5] == "at ceiling") if both_known else None),
        case_extend=dict(rule="otherwise: m = 12 at the branch time(s) that are undecided",
                         met=(st4[0.5] != "state" and not (st4[0.25] == st4[0.5] == "at ceiling")) if both_known else None))
    st12, tb = {}, {}
    if regress_json is not None and Path(regress_json).exists():
        RJ = json.load(open(regress_json)).get("results", {})
        for q in (0.25, 0.5):
            x = RJ.get(str(q), {}).get("m12", {}).get("dr_b3_tiebreak")
            if x:
                tb[q] = x
    reg["DR-B3"] = {}
    for q in (ext["qs_with_data"] if ext else []):
        dd = R["per_q"][str(q)]["m12"]["pairs_pi"].get("ceiling_minus_stac_single", {})
        st12[q] = status_of(dd.get("value", math.nan), dd.get("task_ci", (math.nan, math.nan)))
        reg["DR-B3"][str(q)] = dict(d=dd.get("value", math.nan), task_ci=dd.get("task_ci", (math.nan, math.nan)),
                                    status=st12[q], label=R["per_q"][str(q)]["m12"]["label"], tiebreak=tb.get(q))
    reg["rules"] = rules(st4, st12, tb)
    R["extension"] = None if ext is None else dict(dir=ext["dir"], info={str(k): v for k, v in ext["info"].items()},
                                                   qs_with_data=ext["qs_with_data"])
    R["registered"] = reg
    R["_rows_csv_m12"] = rows_csv_m12  # popped by main() (written to c10_base_shares_m12.csv)
    return R, rows_csv



def reference_within(q):
    """STAC-Single / all_gbt matched-pair AUROC over ALL matched pairs of E (valid replicates), as the evaluation's
    replicate panel ('within', view all): a check of the score reading against results/method_own/eval/RESULT.json."""
    from method_own import repset as RS
    from method_own import store as ST
    idx, _ = ST.index()
    eps = [ST.episode(x["uid"]) for x in idx if x["suite"] == "libero_10"]
    inE, _ = RS.in_E(eps)
    E = [e for e in eps if inE[e["uid"]]]
    recs = {e["uid"]: dict(campaign=e["campaign"], task=e["task"], init=e["init"], n_calls=e["n_calls"]) for e in E}
    out = {}
    for m in MONITORS:
        sc = seen_fold_scores(m, recs)
        units = [([sc[e["uid"]] for e in E], [dict(e, label=e["label"]) for e in E])]
        bl, _ = MO.pair_sums(units, q)
        out[m] = MO.stat(bl, "within")["value"]
    return out


def fmt(x, nd=1):
    if x is None:
        return "n/a"
    if isinstance(x, (tuple, list)) and len(x) == 2:
        return f"[{fmt(x[0], nd)}, {fmt(x[1], nd)}]"
    try:
        return "n/a" if not np.isfinite(x) else f"{x:.{nd}f}"
    except TypeError:
        return str(x)


def write_md_additions(R, lab):
    """sections added for DR-B2 / DR-B3 / the combined reading / pair accounting / the m = 12 extension (they come
    after the DR-B1 table, so every line of the m = 4 report keeps its place)."""
    reg = R["registered"]
    L = []
    b = reg.get("DR-B2")
    if b:
        L += [f"{lab}DR-B2 at q = .50 (matched pairs still running at step 250, prefix-identical continuations, m = 4): "
              f"d = ceiling - STAC-Single = {fmt(b['d'])}, task CI {fmt(b['task_ci'])}; status q = .25: {b['status_q25']}, "
              f"q = .50: {b['status_q50']}", "",
              "| case | condition | condition met |", "|---|---|---|",
              f"| state | {b['case_state']['rule']} | {b['case_state']['met']} |",
              f"| ceiling at both | {b['case_ceiling_both']['rule']} | {b['case_ceiling_both']['met']} |",
              f"| extend | {b['case_extend']['rule']} | {b['case_extend']['met']} |", ""]
    for q, x in reg.get("DR-B3", {}).items():
        lb = (x["label"] + " -- ") if x["label"] else ""
        L += [f"{lab}{lb}DR-B3 at q = {q} (m = 12, prefix-identical continuations): d = {fmt(x['d'])}, task CI "
              f"{fmt(x['task_ci'])}, status {x['status']}; tie-break input (Q53 (b), m = 12 shares): "
              + ("missing" if not x["tiebreak"] else f"{fmt(x['tiebreak']['value'])} {fmt(x['tiebreak']['task_ci'])}"), ""]
    ru = reg.get("rules")
    if ru:
        L += [f"{lab}what the rules say (DR-B1 + DR-B2 + DR-B3; status per branch time: state / at ceiling / in between)", "",
              "| branch time | status | from |", "|---|---|---|"]
        for q in ("0.25", "0.5"):
            L.append(f"| q = {q} | {ru['status'][q]} | {ru['source'][q]} |")
        L += [""] + [f"- {a}" for a in ru["actions"]] + [""]
    for q, Rq in R["per_q"].items():
        acc = Rq.get("pair_accounting", {})
        if acc:
            L += [f"{lab}pairs per task at q = {q} (m = 4): planned / entering the ceiling (prefix-identical; all) / "
                  f"dropped because a base has no prefix-identical continuation / with a base not yet run", "",
                  "| task | planned | enter (pi) | enter (all) | dropped | pending | dropped pairs (scene: role, finished, identical) |",
                  "|---|---|---|---|---|---|---|"]
            for t, a in acc.items():
                dl = "; ".join(f"{d['scene'].rsplit('|', 1)[-1]}: " + ", ".join(f"{x['role']} {x['n_finished']}/{x['n_identical']}"
                                                                             for x in d["bases"]) for d in a["dropped_no_identical"])
                L.append(f"| {t.split('/', 1)[-1][:45]} | {a['planned']} | {a['enter_pi']} | {a['enter_all']} | "
                         f"{len(a['dropped_no_identical'])} | {a['pending']} | {dl} |")
            L.append("")
        M = Rq.get("m12")
        if not M:
            continue
        lb = (M["label"] + " -- ") if M["label"] else ""
        L += [f"## {lab}{lb}q = {q}, m = 12 (continuations 0-3 of campaign 10 + 4-11 of the extension)", "",
              f"extension episodes finished {M['n_ext_finished']} of {M['n_ext_planned']}, prefix identical "
              f"{M['ext_prefix_identical']}; bases {M['n_bases']}, with fewer than 12 prefix-identical continuations "
              f"{M['n_bases_lt12_identical']} (distribution {json.dumps(M['n_identical_distribution'])}); a base enters with "
              f">= {M['min_continuations_per_base']} counted continuation", ""]
        for kind, nm in (("pi", "prefix-identical continuations"), ("all", "all finished continuations")):
            K = M[f"pairs_{kind}"]
            L += [f"### {lab}{lb}m = 12 matched pairs, shares from {nm} (q = {q}): {K.get('n_pairs', 0)} of "
                  f"{K.get('n_pairs_planned', 0)} pairs, tasks {K.get('n_tasks', 0)}", ""]
            if not K.get("n_pairs"):
                continue
            L += ["| row | matched-pair AUROC | scene CI | task CI |", "|---|---|---|---|"]
            for name in ("ceiling", "stac_single", "all_gbt"):
                x = K[name]
                L.append(f"| {name} | {fmt(x['value'])} | {fmt(x.get('scene_ci'))} | {fmt(x.get('task_ci'))} |")
            x = K["ceiling_minus_stac_single"]
            L.append(f"| ceiling - STAC-Single | {fmt(x['value'])} | {fmt(x.get('scene_ci'))} | {fmt(x.get('task_ci'))} |")
            sh = K["split_half"]
            L += ["", f"{lab}{lb}m = 12 split half (halves = even / odd continuation index; pairs with 12 counted on both "
                  f"bases: {sh.get('n_pairs', 0)})", ""]
            if sh.get("n_pairs"):
                L += ["| quantity | value | task CI |", "|---|---|---|"]
                for k in ("A_even", "A_odd", "A_half", "A_12", "r_half", "R_12", "A_inf_binormal", "A_12_predicted"):
                    L.append(f"| {k} | {fmt(sh[k], 3 if k in ('r_half', 'R_12') else 1)} | {fmt(sh.get(f'{k}_task_ci'), 3 if k == 'r_half' else 1)} |")
            L.append("")
        acc = M.get("pair_accounting", {})
        L += [f"{lab}{lb}pairs per task at q = {q}, m = 12: planned / enter (pi) / enter (all) / dropped", "",
              "| task | planned | enter (pi) | enter (all) | dropped |", "|---|---|---|---|---|"]
        for t, a in acc.items():
            L.append(f"| {t.split('/', 1)[-1][:45]} | {a['planned']} | {a['enter_pi']} | {a['enter_all']} | {len(a['dropped_no_identical'])} |")
        L.append("")
    return L


def write_md(R, path):
    lab = (R["label"] + " -- ") if R["label"] else ""
    L = [f"# Campaign 10 (branching) analysis", ""]
    if R.get("synthetic_records") or R.get("synthetic_monitors"):
        L += ["**TEST OUTPUT ON SYNTHETIC DATA: " + ", ".join(x for x, f in (("synthetic episode records", R.get("synthetic_records")),
              ("synthetic monitor scores", R.get("synthetic_monitors"))) if f) + ". Not a result.**", ""]
    L += [
         f"{R['n_finished']} of {R['n_planned']} planned episodes finished without error"
         + (f"; {R['n_crashed_last']} with a crashed last record" if R["n_crashed_last"] else "") + ".", ""]
    for q, Rq in R["per_q"].items():
        L += [f"## {lab}q = {q}", "", f"### {lab}replay and control fidelity (q = {q})", "",
              "| quantity | value |", "|---|---|"]
        rp, ct = Rq["replay"], Rq["control"]
        L += [f"| continuations finished / planned | {Rq['n_cont_finished']} / {Rq['n_cont_planned']} |",
              f"| controls finished / planned | {Rq['n_ctl_finished']} / {Rq['n_ctl_planned']} |",
              f"| prefix identical (continuations), % | {fmt(rp['prefix_identical_cont'])} |",
              f"| prefix actions identical (continuations), % | {fmt(rp['prefix_actions_identical_cont'])} |",
              f"| prefix identical (continuations + controls), % | {fmt(rp['prefix_identical_all'])} |",
              f"| prefix actions identical (continuations + controls), % | {fmt(rp['prefix_actions_identical_all'])} |",
              f"| scene identical, % | {fmt(rp['scene_identical_all'])} |",
              f"| first differing call (count) | {json.dumps(rp['first_diff_call'])} |",
              f"| controls: whole episode identical, % | {fmt(ct['full_identical'])} |",
              f"| controls: same outcome as the base, % | {fmt(ct['same_outcome'])} |", ""]
        for kind, nm in (("pi", "prefix-identical continuations"), ("all", "all finished continuations")):
            K = Rq.get(f"pairs_{kind}", {})
            L += [f"### {lab}matched pairs inside a scene, shares from {nm} (q = {q})", "",
                  f"pairs used {K.get('n_pairs', 0)} of {K.get('n_pairs_planned', 0)} planned, tasks {K.get('n_tasks', 0)}", ""]
            if not K.get("n_pairs"):
                continue
            L += ["| row | matched-pair AUROC | scene CI | task CI | same-task AUROC over bases [task CI] |", "|---|---|---|---|---|"]
            for name, lbl in (("ceiling", "ceiling (share of failing continuations)"), ("stac_single", "STAC-Single"),
                              ("all_gbt", "all_gbt")):
                x, y = K[name], K[f"same_task_{name}"]
                L.append(f"| {lbl} | {fmt(x['value'])} | {fmt(x.get('scene_ci'))} | {fmt(x.get('task_ci'))} | "
                         f"{fmt(y['value'])} {fmt(y.get('task_ci'))} |")
            L += ["", "| difference | value | scene CI | task CI |", "|---|---|---|---|"]
            for k, lbl in (("ceiling_minus_stac_single", "ceiling - STAC-Single"), ("ceiling_minus_all_gbt", "ceiling - all_gbt"),
                           ("all_gbt_minus_stac_single", "all_gbt - STAC-Single")):
                x = K[k]
                L.append(f"| {lbl} | {fmt(x['value'])} | {fmt(x.get('scene_ci'))} | {fmt(x.get('task_ci'))} |")
            x = K["ratio_above_chance_stac_over_ceiling"]
            L.append(f"| 100 (STAC - 50) / (ceiling - 50) | {fmt(x['value'])} | | {fmt(x.get('task_ci'))} "
                     f"(task draws with ceiling <= 50: {x['n_task_draws_ceiling_le_50']}) |")
            sh = K["split_half"]
            L += ["", f"{lab}split half (pairs with 4 counted continuations on both bases: {sh.get('n_pairs', 0)})", ""]
            if sh.get("n_pairs"):
                L += ["| quantity | value | task CI |", "|---|---|---|"]
                for k in ("A_01", "A_23", "A_half", "A_4", "r_half", "R_4", "A_inf_binormal", "A_4_predicted"):
                    L.append(f"| {k} | {fmt(sh[k], 3 if k in ('r_half', 'R_4') else 1)} | {fmt(sh.get(f'{k}_task_ci'), 3 if k == 'r_half' else 1)} |")
                L.append(f"| A_m (m = 1, 2, 3, 4), subset means | {', '.join(fmt(v) for v in sh['A_m_subset_mean'].values())} | |")
            L.append("")
    reg = R["registered"]
    L += [f"## {lab}registered quantities (values; ranges as registered in predictions.tsv)", "",
          "| part | quantity | value | task CI | registered range | inside / outside |", "|---|---|---|---|---|---|"]
    for k in ("Q51a", "Q51b", "Q51c", "Q51d", "Q51e_q.25", "Q51e_q.50"):
        x = reg[k]
        L.append(f"| {k} | {x['what']} | {fmt(x['value'])} | {fmt(x.get('task_ci'))} | {x['range'][0]:g} to {x['range'][1]:g} | {x['status']} |")
    L.append(f"| Q51e | both branch times | | | | {reg['Q51e_both']['status']} |")
    b = reg["DR-B1"]
    L += ["", f"{lab}DR-B1 at q = .25 (matched pairs, prefix-identical continuations): d = ceiling - STAC-Single = "
          f"{fmt(b['d'])}, task CI {fmt(b['task_ci'])}", "",
          "| case | condition | numbers | condition met |", "|---|---|---|---|",
          f"| 1 | {b['case1']['rule']} | d = {fmt(b['d'])}, lower = {fmt(b['task_ci'][0])} | {b['case1']['met']} |",
          f"| 2 | {b['case2']['rule']} | d = {fmt(b['d'])}, upper = {fmt(b['task_ci'][1])} | {b['case2']['met']} |",
          f"| 3 | {b['case3']['rule']} | | {b['case3']['met']} |", ""]
    L += write_md_additions(R, lab)
    if "reference_within" in R:
        L += ["Score reading check (all matched pairs of E, as the evaluation's replicate panel): "
              + ", ".join(f"q {q}: " + ", ".join(f"{m} {fmt(v, 2)}" for m, v in d.items()) for q, d in R["reference_within"].items()), ""]
    Path(path).write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", default=str(RUN / "data/smolvla_nominal/campaign10"))
    ap.add_argument("--out", default=str(RUN / "results/method_own/c10_branch"))
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--no-reference", action="store_true", help="skip the score-reading check on all matched pairs of E")
    ap.add_argument("--synthetic-monitors", action="store_true", help="TEST ONLY: random monitor scores instead of the saved ones")
    ap.add_argument("--extension", default=str(RUN / "data/smolvla_nominal/campaign10_m12"),
                    help="m = 12 extension directory (read when it exists and holds data for a branch time)")
    ap.add_argument("--no-extension", action="store_true")
    ap.add_argument("--regress", default=None, help="c10_regress.py JSON for the DR-B3 tie-break (default <out>/c10_q53.json)")
    a = ap.parse_args()
    out = Path(a.out)
    R, rows = analyze(Path(a.campaign), a.partial, a.synthetic_monitors,
                      ext_dir=None if a.no_extension else Path(a.extension),
                      regress_json=Path(a.regress) if a.regress else out / "c10_q53.json")
    rows12 = R.pop("_rows_csv_m12", [])
    if not a.no_reference:
        R["reference_within"] = {str(q): reference_within(q) for q in (0.25, 0.5)}
    out.mkdir(parents=True, exist_ok=True)
    R["created"] = os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip()
    R["campaign"] = str(a.campaign)
    json.dump(R, open(out / "c10_analysis.json", "w"), indent=1, default=float)
    import csv
    with open(out / "c10_base_shares.csv", "w", newline="") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    if rows12:  # m = 12 shares of extended branch times (separate file: the m = 4 file is unchanged)
        with open(out / "c10_base_shares_m12.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows12[0]))
            w.writeheader()
            w.writerows(rows12)
    write_md(R, out / "c10_analysis.md")
    print((out / "c10_analysis.md").read_text())


if __name__ == "__main__":
    main()
