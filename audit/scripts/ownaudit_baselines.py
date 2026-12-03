"""F-audit A3 (deterministic detectors, items 1-5, 7c, 8) on every fold of one setting; test and val scored.

Per-call scores (one value per policy call k; action features in real action units = chunks_env):
  task_prior   (n_fail_g + 1) / (n_g + 2) of the task in the TRAIN split (as cv_baselines.py); tasks absent from
               train (unseen protocol) get the global train failure rate (unsmoothed). Constant.
  step_index   k (0-based, as cv_baselines.py).
  tce          TCE_k (row-0 chunks, overlap of 40 steps; 0 at k = 0) -- = ActProbe chunk_mse.
  stac_single  cumsum_k TCE (as cv_baselines.py stac_cumsum).
  acm          sign * ACM_k (ACM = RMS of the 10 executed actions of row 0); sign in {+1,-1} = the one with the higher
               pooled AUROC of the q=0.25 window-max score (cohort T_g) on the TRAIN split (ties -> +1), as acm_cal.
  samp_var     mean over the 50x7 chunk of the variance over the 5 requested-instruction rows (0, 2-5).
  samp_var_cum cumsum_k samp_var.
  stac_multi   cumsum_k of the mean over the 25 sample pairs (i of call k-1, j of call k; rows 0, 2-5) of
               mean((C_{k-1,i}[10:] - C_{k,j}[:40])^2)  (our simple multi-sample STAC, not the STAC paper's MMD).
  stac_energy  cumsum_k of the energy distance D_k between the 5 same-instruction samples of call k-1 (steps 10:50,
               flattened 280-d) and of call k (steps 0:40): 2 mean||X_i-Y_j|| - mean_{i!=i'}||X_i-X_i'||
               - mean_{j!=j'}||Y_j-Y_j'||; 0 at k = 0 (hyperparameter-free MMD-type STAC with B = 5 samples; the STAC
               paper uses RBF-MMD or KDE-KL with B = 32-256). Definition shared with F-types.
  instr_gap    sign * MSE(row 0 chunk, row 1 chunk) (requested vs empty instruction); sign from TRAIN as acm.
  hs0_logreg   as scripts/hs_baselines.py: hidden states z-scored with the repo's fit_norm on ALL calls of the TRAIN
               split (pi05_robocasa lib.splits.fit_norm / apply_norm), LogisticRegression(C=1.0, max_iter=5000) on
               the first-call vector, y = failure; P(failure) constant over the episode. Hidden state = row 0's
               concatenated [agent-view, wrist, language] mean-pooled prefix outputs (2880-d).
  init_knn     seen folds only: failure rate (pooled over episodes) of the 5 TRAIN initial states of the same task
               whose initial object positions (all movable objects, flattened xyz, at the first policy step) are
               nearest (Euclidean); fewer if the task has < 5 train initial states. Constant. A train initial state's
               position = mean over its twins (twins share the LIBERO init state, but fixture placement depends on
               the reset seed, so objects resting in/against a fixture can settle differently: 17 of 2,000 pairs
               differ by > 1e-4 m, max 3.3 cm; counted in meta.json).
Task identification (seen folds): multinomial LogisticRegression(C=1.0, max_iter=5000) on the normed first-call
hidden state -> task, trained on TRAIN, accuracy on test (as hs_baselines.py D4a).
Usage: python scripts/ownaudit_baselines.py --setting S
Out: results/own/audit/baselines/<S>/<fold>/<det>/{scores.npz,episodes.json,val_scores.npz,val_episodes.json,
     meta.json}; results/own/audit/taskid_<S>.json
"""
import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

O.single_threads()
ap = argparse.ArgumentParser()
ap.add_argument("--setting", required=True)
a = ap.parse_args()
S_ = a.setting
sys.path.insert(0, str(O.RUN / "third_party/actprobe/benchmarks/pi05_robocasa/code"))
import numpy as np  # noqa: E402
import sklearn  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

from lib import splits as SPL  # noqa: E402  (pi05_robocasa: fit_norm / apply_norm used by hs_*)

meta = O.read_meta(S_)
T_g = meta["cohort_T_g"]
index_all = O.episodes(with_init=True)
index = {i: index_all[i] for i in meta["episodes"]}
parts = O.hidden_states()
for e in index.values():
    e["raw_hs"] = O.hs_of(e, parts)
    assert e["raw_hs"].shape == (e["length"], 2880) and np.isfinite(e["raw_hs"]).all()
OUT = O.AUD / "baselines" / S_
notes = []


def dump(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, indent=1) + "\n")


def save(d, eps, scores, prefix=""):
    d.mkdir(parents=True, exist_ok=True)
    for s, e in zip(scores, eps):
        assert s.shape == (e["length"],) and np.isfinite(s).all(), (d, e["audit_id"])
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                                       for j, s in enumerate(scores)})
    dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                             length=int(e["length"])) for e in eps])


def q25_window_max(eps, scores):
    return np.array([float(s[:min(e["length"], max(1, math.ceil(0.25 * T_g[e["task_id"]])))].max())
                     for e, s in zip(eps, scores)])


def fit_lr(X, y, tag):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", ConvergenceWarning)
        m = LogisticRegression(C=1.0, max_iter=5000).fit(X, y)
    if any(issubclass(x.category, ConvergenceWarning) for x in w):
        notes.append(f"{tag}: ConvergenceWarning")
    notes.append(f"{tag}: n_iter={int(np.max(m.n_iter_))}")
    return m


taskid = dict(setting=S_, sklearn=sklearn.__version__, folds={})
t0 = time.time()
for fold in O.fold_names(S_):
    part, fx = O.build_partition(S_, fold, index)
    tr = part["train"]
    ytr = np.array([e["label"] for e in tr])
    rates_n = {}
    for e in tr:
        n, f = rates_n.get(e["task_id"], (0, 0))
        rates_n[e["task_id"]] = (n + 1, f + int(e["label"]))
    prior = {t: (f + 1) / (n + 2) for t, (n, f) in rates_n.items()}
    global_rate = float(ytr.mean())
    signs, sign_auc = {}, {}
    for name in ["acm", "instr_gap"]:
        raw = [e[name] for e in tr]
        ap_ = roc_auc_score(ytr, q25_window_max(tr, raw))
        an_ = roc_auc_score(ytr, q25_window_max(tr, [-r for r in raw]))
        signs[name] = 1 if ap_ >= an_ else -1
        sign_auc[name] = dict(plus=ap_, minus=an_)
    # hidden-state normalisation (repo fit_norm on all calls of train), first-call LR
    nm, ns = SPL.fit_norm(tr, key="raw_hs")
    for g in ["train", "val", "test"]:
        SPL.apply_norm(part[g], nm, ns, "raw_hs", "normed_hs")
    X0 = lambda eps: np.stack([e["normed_hs"][0] for e in eps]).astype(np.float64)  # noqa: E731
    lr0 = fit_lr(X0(tr), ytr, f"{fold} hs0")
    # init_knn gallery: train initial states per task
    gal = {}
    twin_diff = []
    if fold.startswith("seen"):
        by_g = {}
        for e in tr:
            by_g.setdefault((e["task_id"], e["group"]), []).append(e)
        for (t, g), es in by_g.items():
            P0 = np.stack([x["init_obj_pos"].ravel() for x in es])
            dmax = float(np.abs(P0 - P0[0]).max())
            if dmax > 1e-4:   # same LIBERO init state, but fixture placement (reset seed) differs -> objects resting
                twin_diff.append((g, dmax))   # in/against a fixture settle elsewhere; gallery uses the twins' mean
            gal.setdefault(t, []).append((g, P0.mean(0), [x["label"] for x in es]))

    def knn(e):
        G = gal[e["task_id"]]
        P = np.stack([p for _, p, _ in G])
        d = np.linalg.norm(P - e["init_obj_pos"].ravel()[None], axis=1)
        o = np.argsort(d, kind="stable")[:5]
        labs = [lab for j in o for lab in G[j][2]]
        return float(np.mean(labs))

    def all_dets(eps):
        const = lambda vals: [np.full(e["length"], v, dtype=np.float64) for e, v in zip(eps, vals)]  # noqa: E731
        det = dict(
            task_prior=const([prior.get(e["task_id"], global_rate) for e in eps]),
            step_index=[np.arange(e["length"], dtype=np.float64) for e in eps],
            tce=[e["tce"].copy() for e in eps],
            stac_single=[np.cumsum(e["tce"]) for e in eps],
            acm=[signs["acm"] * e["acm"] for e in eps],
            samp_var=[e["samp_var"].copy() for e in eps],
            samp_var_cum=[np.cumsum(e["samp_var"]) for e in eps],
            stac_multi=[np.cumsum(e["stac_multi"]) for e in eps],
            stac_energy=[np.cumsum(e["stac_energy"]) for e in eps],
            instr_gap=[signs["instr_gap"] * e["instr_gap"] for e in eps],
            hs0_logreg=const(lr0.predict_proba(X0(eps))[:, 1]))
        for e, s in zip(eps, det["tce"]):
            assert np.array_equal(s.astype(np.float32), e["raw"][:, 1]), "tce != ActProbe raw column"
        if fold.startswith("seen"):
            det["init_knn"] = const([knn(e) for e in eps])
        return det

    dt, dv = all_dets(part["test"]), all_dets(part["val"])
    for name in dt:
        d = OUT / fold / name
        save(d, part["test"], dt[name])
        save(d, part["val"], dv[name], prefix="val_")
        dump(d / "meta.json", dict(detector=name, fold=fold, setting=S_, fold_md5=O.sha_file(O.FOLDS / S_ / f"{fold}.json"),
                                   sign=signs.get(name), sign_train_auc=sign_auc.get(name),
                                   global_train_rate=global_rate if name == "task_prior" else None,
                                   init_knn_train_groups_twin_pos_diff_gt_1em4=(len(twin_diff), max([d for _, d in twin_diff], default=0.0))
                                   if name == "init_knn" else None))
    if fold.startswith("seen"):
        ttr = np.array([e["task_id"] for e in tr])
        te = part["test"]
        tte = np.array([e["task_id"] for e in te])
        m = fit_lr(X0(tr), ttr, f"{fold} taskid")
        pred = m.predict(X0(te))
        taskid["folds"][fold] = dict(n_test=len(te), n_correct=int((pred == tte).sum()), acc=float((pred == tte).mean()),
                                     n_tasks=len(set(ttr)),
                                     per_task_acc={t: float((pred[tte == t] == t).mean()) for t in sorted(set(tte))})
    for g in ["train", "val", "test"]:
        for e in part[g]:
            e.pop("normed_hs", None)
    print(f"{S_} {fold}: {len(dt)} detectors; signs acm={signs['acm']:+d} instr_gap={signs['instr_gap']:+d} "
          f"({time.time() - t0:.0f}s)", flush=True)

nc = sum(v["n_correct"] for v in taskid["folds"].values())
nt = sum(v["n_test"] for v in taskid["folds"].values())
tasks = [e["task_id"] for e in index.values()]
taskid.update(acc_pooled=nc / nt, n_correct=nc, n_test=nt, n_tasks=len(set(tasks)), chance=1 / len(set(tasks)),
              majority_baseline=max(tasks.count(t) for t in set(tasks)) / len(tasks), notes=notes)
(O.AUD / f"taskid_{S_}.json").write_text(json.dumps(taskid, indent=1) + "\n")
print(f"{S_}: task id from first-call hidden state acc={nc / nt:.4f} ({nc}/{nt}); convergence warnings:",
      [n for n in notes if "Warning" in n])
print("BASELINES_DONE", S_)
