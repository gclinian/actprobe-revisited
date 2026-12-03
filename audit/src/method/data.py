"""[exp-M0] Data layer of the screening harness.

* Episodes: scratch/m0/cache/<B>.pkl, built by scripts/m_build_cache.py with experiment C's own loader
  (scripts/cv_common.load_benchmark): per episode audit_id, task_id, label, length, raw2 = the paper's two per-call
  features [ACM, TCE] exactly as cv_train.py fed them, rawall = all released per-call features (10; OpenVLA 6),
  emb_key (instruction-embedding key: task for LIBERO / GR00T, instruction for pi0.5) and the 1024-d embeddings.
* Folds: results/audit_CV/folds/<B>/<fold>.json, the train / val / test lists exactly as cv_train.py used them
  (C.build_partition reads the same files).
* Screening split (never touches the fold's test part):
    seen   fit = the fold's train part, dev = the fold's val part (task-stratified episodes; ActProbe used this part
           for checkpoint selection, which favours its reference row slightly).
    unseen the fold's val part shares every task with its train part (70/30 per task and outcome), so it is NOT
           task-disjoint. dev = all train+val episodes of the tasks of unseen group (k+1) mod G (one of the other
           held-out-task groups, all of whose tasks are training tasks of fold k); fit = train+val episodes of the
           remaining G-2 groups. dev tasks are disjoint from fit tasks and from the fold's test tasks (asserted).
           Trained references (ActProbe, action-only, instruction-only, round-3 models) were trained on fit + dev
           tasks and have no score on this dev split without retraining: reported as missing.
  dev is further cut into two halves A / B, stratified by (task, outcome), for everything that needs calibration
  or parameter choice on held-out data (alarm thresholds, decision-rule parameters): chosen on one half,
  evaluated on the other, both directions, counts summed.
* Saved reference scores: load_saved() reads ActProbe-family / round-3 runs through one resolver that prefers the
  GPU-0 re-run (valid tree, then the re-run directory) and otherwise the original, and returns a provenance record
  for every run; a reference number is "valid" only if all its runs are valid (GPU 1 / CPU / re-run), else
  "provisional" (some run is still a GPU-0 original).
"""
import csv
import json
import math
import os
import pickle
import random
from functools import lru_cache
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
CV = RUN / "results/audit_CV"
RL = RUN / "results/runlevel"
G0 = RUN / "results/gpu0_rerun"
CACHE = RUN / "scratch/m0/cache"
SETTINGS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
SHORT = {"pi0_libero": "pi0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "pi0.5-S",
         "pi05_robocasa_multistage": "pi0.5-L"}
UNSEEN_GROUPS = {"pi0_libero": 5, "openvla_libero": 5, "groot_robocasa": 6, "pi05_robocasa": 6,
                 "pi05_robocasa_multistage": 5}
PROTOCOLS = ["seen", "unseen"]
C_PROBES = ["full", "feat_lang", "feat_only", "lang_only"]           # experiment C trainings (re-run group J2)
RL_MODELS = ["ev_bal2", "ev_bal10", "ev_res2", "ev_res10", "ev_pool10"]  # experiment E trainings (group J6)
C_BASELINES = ["task_prior", "lang_logreg", "lang_knn", "step_index", "stac_cumsum", "tce", "acm", "tce_cal",
               "acm_cal"]
SEEDS = [0, 1, 2]
HALF_SEED = 20261120


# ------------------------------------------------------------------------------------------------ episodes
@lru_cache(None)
def cache(b):
    with open(CACHE / f"{b}.pkl", "rb") as f:
        return pickle.load(f)


def episodes(b, ids):
    E = cache(b)["episodes"]
    return [E[i] for i in ids]


def embedding(b, key):
    return cache(b)["emb"][key]


def cohort_T_g(b):
    return cache(b)["cohort_T_g"]


def n_features(b):
    return cache(b)["n_all"]


# --------------------------------------------------------------------------------------------------- folds
def folds(b, protocol):
    n = 5 if protocol == "seen" else UNSEEN_GROUPS[b]
    return [f"{protocol}_{k}" for k in range(n)]


@lru_cache(None)
def meta(b):
    return json.loads((CV / "folds" / b / "folds_meta.json").read_text())


@lru_cache(None)
def read_fold(b, fold):
    return json.loads((CV / "folds" / b / f"{fold}.json").read_text())


def _halves(ids, task, label, seed):
    """Two halves of ids stratified by (task, outcome); deterministic."""
    strata = {}
    for i in sorted(ids):
        strata.setdefault((task[i], label[i]), []).append(i)
    rng = random.Random(seed)
    A, B = [], []
    flip = 0
    for k in sorted(strata):
        g = strata[k]
        rng.shuffle(g)
        for j, i in enumerate(g):
            ((A if (j + flip) % 2 == 0 else B)).append(i)
        flip += len(g) % 2          # alternate which half gets the odd member, so the halves stay balanced
    return sorted(A), sorted(B)


@lru_cache(None)
def screening_split(b, fold):
    """dict(fit, dev, devA, devB, train, val, test (ids), fit_tasks, dev_tasks, test_tasks, val_task_disjoint, kind)."""
    fx = read_fold(b, fold)
    m = meta(b)["episodes"]
    task = {i: m[i]["task"] for i in m}
    lab = {i: int(m[i]["label"]) for i in m}
    tr, va, te = list(fx["train"]), list(fx["val"]), list(fx["test"])
    prot, k = fold.split("_")
    k = int(k)
    val_disjoint = not ({task[i] for i in va} & {task[i] for i in tr})
    if prot == "seen":
        fit, dev = tr, va
        kind = "seen: fit = fold train part, dev = fold val part"
    else:
        G = UNSEEN_GROUPS[b]
        groups = meta(b)["unseen_groups"]
        dev_t = set(groups[f"unseen_{(k + 1) % G}"])
        test_t = set(groups[f"unseen_{k}"])
        assert test_t == {task[i] for i in te}
        rest = tr + va
        dev = sorted(i for i in rest if task[i] in dev_t)
        fit = sorted(i for i in rest if task[i] not in dev_t)
        kind = (f"unseen: dev = train+val episodes of the tasks of unseen group {(k + 1) % G}; fit = train+val "
                f"episodes of the other {G - 2} training groups")
    fit_t, dev_t2, test_t2 = ({task[i] for i in s} for s in (fit, dev, te))
    assert not (set(fit) & set(dev)) and not ((set(fit) | set(dev)) & set(te))
    assert set(fit) | set(dev) == set(tr) | set(va)
    if prot == "unseen":
        assert not (fit_t & dev_t2) and not (dev_t2 & test_t2) and not (fit_t & test_t2)
    assert len({lab[i] for i in fit}) == 2 and len({lab[i] for i in dev}) == 2, (b, fold, "one outcome only")
    seed = HALF_SEED + 100 * (prot == "unseen") + k
    devA, devB = _halves(dev, task, lab, seed)
    return dict(fit=sorted(fit), dev=sorted(dev), devA=devA, devB=devB, train=sorted(tr), val=sorted(va),
                test=sorted(te), fit_tasks=sorted(fit_t), dev_tasks=sorted(dev_t2), test_tasks=sorted(test_t2),
                val_task_disjoint=val_disjoint, kind=kind)


def step_limit(b, ids):
    """Largest episode length among the given (fit) episodes = the setting's observable step limit."""
    return int(max(cache(b)["episodes"][i]["length"] for i in ids))


# --------------------------------------------------------------------------------- saved scores, provenance
@lru_cache(None)
def inventory():
    """{(group, rel_job): device} of experiment C (J2) and E (J6) trainings, from results/gpu0_rerun/inventory_jobs.csv."""
    out = {}
    with (G0 / "inventory_jobs.csv").open() as f:
        for r in csv.DictReader(f):
            if r["group"] in ("J2", "J6"):
                out[(r["group"], r["job"])] = r["device"]
    return out


def _complete(d):
    return (d / "result.json").exists() and not (d / ".lock").exists()


def resolve_run(b, fold, det, seed, prefer_valid=True):
    """Directory of one training run + provenance. prefer_valid=False returns the original (for the verification)."""
    if det in C_PROBES:
        grp, orig_root, job = "J2", CV / "runs", f"{b}/{fold}/{det}/seed{seed}"
    elif det in RL_MODELS:
        grp, orig_root, job = "J6", RL / "runs", f"runs/{b}/{fold}/{det}/seed{seed}"
    else:
        raise KeyError(det)
    rel = Path(b) / fold / det / f"seed{seed}"
    orig = orig_root / rel
    dev = inventory().get((grp, job))
    if dev is None:
        raise KeyError(f"not in inventory: {grp} {job}")
    if prefer_valid:
        # the valid tree (v2) links GPU-0 originals as placeholders while their re-run is missing: only a link that
        # resolves into gpu0_rerun/jobs/ (or the re-run directory itself) counts as a re-run
        for d in [G0 / "valid" / grp / "runs" / rel, G0 / "jobs" / grp / "runs" / rel]:
            if _complete(d):
                real = os.path.realpath(d)
                if "/gpu0_rerun/jobs/" in real:
                    return Path(real), dict(group=grp, job=job, source="rerun", valid=True, path=str(real))
    assert _complete(orig), orig
    return orig, dict(group=grp, job=job, source=f"original-{dev}", valid=(dev != "GPU0"), path=str(orig))


def _load_dir(d, prefix, key="scores"):
    eps = json.loads((d / f"{prefix}episodes.json").read_text())
    z = np.load(d / f"{prefix}{key}.npz")
    sc = [np.asarray(z[f"episode_{j}"], dtype=np.float64) for j in range(len(eps))]
    for s, e in zip(sc, eps):
        assert len(s) == e["length"], d
    return sc, eps


def _check_ids(b, fold, split, eps):
    fx = read_fold(b, fold)
    want = fx["test"] if split == "test" else fx["val"]
    assert [e["audit_id"] for e in eps] == list(want) or sorted(e["audit_id"] for e in eps) == sorted(want), \
        (b, fold, split)


def load_saved(b, fold, det, seed, split, prefer_valid=True, key="scores"):
    """Saved per-step scores of a reference detector on the fold's 'val' or 'test' part.
    det: C probe / E model (seed 0-2 or 'ens' = per-step mean of the three seeds), C baseline (seed ignored),
    'comp_ev_res10' / 'comp_ev_res2' (round 3's composed detector = sigmoid(b_g + f), recomputed from the run's logits
    and train-split offsets; identical rule to scripts/rl_derive.py for ev_res*).
    Returns (scores list, episode records, list of provenance records)."""
    prefix = "" if split == "test" else "val_"
    if det.startswith("comp_ev_res"):
        base = det[5:]
        seeds = SEEDS if seed == "ens" else [seed]
        parts, provs = [], []
        for s in seeds:
            d, p = resolve_run(b, fold, base, s, prefer_valid)
            f, eps = _load_dir(d, prefix, "logits")
            res = json.loads((d / "result.json").read_text())
            off, glob = res["offsets"], res["global_logit"]
            unseen = fold.startswith("unseen")
            sc = [1 / (1 + np.exp(-((glob if unseen else off.get(e["task_id"], glob)) + z))) for e, z in zip(eps, f)]
            parts.append((sc, eps))
            provs.append(p)
        eps = parts[0][1]
        sc = [np.mean([p[0][j] for p in parts], axis=0) for j in range(len(eps))]
        _check_ids(b, fold, split, eps)
        return sc, eps, provs
    if det in C_PROBES or det in RL_MODELS:
        seeds = SEEDS if seed == "ens" else [seed]
        parts, provs = [], []
        for s in seeds:
            d, p = resolve_run(b, fold, det, s, prefer_valid)
            parts.append(_load_dir(d, prefix, key))
            provs.append(p)
        ids = [e["audit_id"] for e in parts[0][1]]
        for sc_, eps_ in parts[1:]:
            assert [e["audit_id"] for e in eps_] == ids
        eps = parts[0][1]
        sc = parts[0][0] if len(parts) == 1 else [np.mean([p[0][j] for p in parts], axis=0) for j in range(len(eps))]
        _check_ids(b, fold, split, eps)
        return sc, eps, provs
    if det in C_BASELINES:
        d = CV / "baselines" / b / fold / det
        sc, eps = _load_dir(d, prefix)
        _check_ids(b, fold, split, eps)
        return sc, eps, [dict(group="baseline", job=f"{b}/{fold}/{det}", source="CPU", valid=True, path=str(d))]
    raise KeyError(det)


def provenance_summary(provs):
    """'valid' if every run is valid, else 'provisional (n of m runs GPU-0 originals)'."""
    n = len(provs)
    bad = sum(not p["valid"] for p in provs)
    srcs = {}
    for p in provs:
        srcs[p["source"]] = srcs.get(p["source"], 0) + 1
    return dict(valid=bad == 0, n_runs=n, n_gpu0=bad, sources=srcs,
                flag="valid" if bad == 0 else f"provisional ({bad}/{n} runs GPU-0 originals)")


def logit(p):
    return math.log(p / (1 - p))


def setting_status(group, b):
    """results/gpu0_rerun/valid/<group>/STATUS.json 'complete' of the benchmark (None if there is no STATUS file)."""
    p = G0 / "valid" / group / "STATUS.json"
    if not p.exists():
        return None
    st = json.loads(p.read_text())
    return bool(st.get("benchmarks", {}).get(b, {}).get("complete", False))


def cell_flag(provs, b):
    """Flag of a reference cell (lead's rule 2026-11-20): PROVISIONAL if any run read is a GPU-0 original, or if the
    re-run group's STATUS.json marks the benchmark incomplete; else valid."""
    ps = provenance_summary(provs)
    groups = sorted({p["group"] for p in provs if p["group"] in ("J2", "J6")})
    status = {g: setting_status(g, b) for g in groups}
    incomplete = [g for g, s in status.items() if s is False]
    prov = (not ps["valid"]) or bool(incomplete)
    why = []
    if not ps["valid"]:
        why.append(f"{ps['n_gpu0']}/{ps['n_runs']} run-loads are GPU-0 originals")
    if incomplete:
        why.append("STATUS.json complete=false for " + ",".join(incomplete))
    return dict(ps, status=status, provisional=prov, flag=("PROVISIONAL: " + "; ".join(why)) if prov else "valid")
