"""C3: non-learned detectors on every experiment-C fold (same test episodes as the trainings; val scored too).

Detectors (per-step scores; constant-over-time ones are constant arrays):
  task_prior  : (n_fail_g + 1) / (n_g + 2) of the task in the TRAIN split; tasks absent from train get the global
                train failure rate (unsmoothed).
  lang_logreg : StandardScaler + LogisticRegression(C=1, l2) on the embedding, fit on TRAIN (as round 1);
                evaluated once per distinct embedding key.
  lang_knn    : softmax(cos/0.05)-weighted train failure rate of the train embedding keys (as round 1).
  step_index  : t.
  stac_cumsum : cumsum(chunk_mse) (lib.methods.stac.score_episodes(variant='cumsum') where the benchmark has it,
                asserted equal to the manual cumsum).
  tce, acm    : raw chunk_mse, raw action_norm.
  tce_cal, acm_cal : sign * raw, sign in {+1,-1} = the one with the higher pooled AUROC of the q=0.25 window-max
                score (cohort T_g window) on the TRAIN split of the fold (ties -> +1).
Usage: python -B scripts/cv_baselines.py --benchmark B
Out:   results/audit_CV/baselines/<B>/<fold>/<det>/{scores.npz,episodes.json,val_scores.npz,val_episodes.json,meta.json}
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
a = ap.parse_args()
B = a.benchmark
C.setup_paths(B)
import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

episodes, embeddings, index, EMB_KEY, setting = C.load_benchmark(B)
try:
    from lib.methods import stac
except ImportError:
    stac = None
_full_key = "raw_full" if B == "openvla_libero" else "raw10"
meta = C.read_meta(B)
T_g = meta["cohort_T_g"]
OUT = C.CV / "baselines" / B


def dump(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, indent=1) + "\n")


def save(d, eps, scores, prefix=""):
    d.mkdir(parents=True, exist_ok=True)
    for s, e in zip(scores, eps):
        assert s.shape == (e["length"],) and np.isfinite(s).all()
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                                       for j, s in enumerate(scores)})
    dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                             length=int(e["length"])) for e in eps])


def q25_window_max(eps, scores):
    out = []
    for e, s in zip(eps, scores):
        c = min(e["length"], max(1, math.ceil(0.25 * T_g[e["task_id"]])))
        out.append(float(s[:c].max()))
    return np.array(out)


for fold in C.fold_names(B):
    part, fx = C.build_partition(B, fold, index)
    tr = part["train"]
    rates_n = {}
    for e in tr:
        n, f = rates_n.get(e["task_id"], (0, 0))
        rates_n[e["task_id"]] = (n + 1, f + int(e["label"]))
    prior = {t: (f + 1) / (n + 2) for t, (n, f) in rates_n.items()}
    global_rate = float(np.mean([int(e["label"]) for e in tr]))
    Xtr = np.stack([np.asarray(embeddings[EMB_KEY(e)], dtype=np.float64) for e in tr])
    ytr = np.array([int(e["label"]) for e in tr])
    sc = StandardScaler().fit(Xtr)
    lr = LogisticRegression(penalty="l2", C=1.0, max_iter=2000).fit(sc.transform(Xtr), ytr)
    key_rate = {}
    for e in tr:
        key_rate.setdefault(EMB_KEY(e), []).append(int(e["label"]))
    key_rate = {k: float(np.mean(v)) for k, v in key_rate.items()}
    kkeys = sorted(key_rate)
    E = np.stack([np.asarray(embeddings[k], dtype=np.float64) for k in kkeys])
    E = E / np.linalg.norm(E, axis=1, keepdims=True)
    R = np.array([key_rate[k] for k in kkeys])

    def lang_scores(eps):
        ukeys = sorted({EMB_KEY(e) for e in eps})
        Xu = np.stack([np.asarray(embeddings[k], dtype=np.float64) for k in ukeys])
        pu = dict(zip(ukeys, lr.predict_proba(sc.transform(Xu))[:, 1]))
        Q = Xu / np.linalg.norm(Xu, axis=1, keepdims=True)
        s = Q @ E.T / 0.05
        w = np.exp(s - s.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        ku = dict(zip(ukeys, w @ R))
        return [pu[EMB_KEY(e)] for e in eps], [ku[EMB_KEY(e)] for e in eps]

    def stac_scores(eps):
        cums = [np.cumsum(e["raw"][:, 1].astype(np.float32)) for e in eps]
        if stac is not None:
            rep = stac.score_episodes([dict(e, raw=e[_full_key]) for e in eps], variant="cumsum")
            for r_, c_ in zip(rep, cums):
                np.testing.assert_array_equal(r_["scores"], c_)
            cums = [r_["scores"] for r_ in rep]
        return [c.astype(np.float64) for c in cums]

    # sign calibration on TRAIN
    signs, sign_auc = {}, {}
    for name, col in [("tce", 1), ("acm", 0)]:
        raw = [e["raw"][:, col].astype(np.float64) for e in tr]
        ap_ = roc_auc_score(ytr, q25_window_max(tr, raw))
        an_ = roc_auc_score(ytr, q25_window_max(tr, [-r for r in raw]))
        signs[name] = 1 if ap_ >= an_ else -1
        sign_auc[name] = dict(plus=ap_, minus=an_)

    def all_dets(eps):
        T = [e["length"] for e in eps]
        const = lambda vals: [np.full(t, v, dtype=np.float64) for t, v in zip(T, vals)]  # noqa: E731
        lg, kn = lang_scores(eps)
        det = dict(
            task_prior=const([prior.get(e["task_id"], global_rate) for e in eps]),
            lang_logreg=const(lg), lang_knn=const(kn),
            step_index=[np.arange(t, dtype=np.float64) for t in T],
            stac_cumsum=stac_scores(eps),
            tce=[e["raw"][:, 1].astype(np.float64) for e in eps],
            acm=[e["raw"][:, 0].astype(np.float64) for e in eps])
        det["tce_cal"] = [signs["tce"] * s for s in det["tce"]]
        det["acm_cal"] = [signs["acm"] * s for s in det["acm"]]
        return det

    dt, dv = all_dets(part["test"]), all_dets(part["val"])
    for name in dt:
        d = OUT / fold / name
        save(d, part["test"], dt[name])
        save(d, part["val"], dv[name], prefix="val_")
        dump(d / "meta.json", dict(detector=name, fold=fold, benchmark=B,
                                   sign=signs.get(name.replace("_cal", "")) if name.endswith("_cal") else None,
                                   sign_train_auc=sign_auc.get(name.replace("_cal", "")) if name.endswith("_cal") else None,
                                   stac_source=("lib.methods.stac (asserted = manual cumsum)" if stac is not None
                                                else "manual cumsum(chunk_mse)") if name == "stac_cumsum" else None,
                                   global_train_rate=global_rate if name == "task_prior" else None))
    print(f"{B} {fold}: {len(dt)} detectors; signs tce={signs['tce']:+d} acm={signs['acm']:+d} "
          f"(train q25 AUC tce +{sign_auc['tce']['plus']:.3f}/-{sign_auc['tce']['minus']:.3f}, "
          f"acm +{sign_auc['acm']['plus']:.3f}/-{sign_auc['acm']['minus']:.3f})", flush=True)
print("BASELINES_DONE", B)
