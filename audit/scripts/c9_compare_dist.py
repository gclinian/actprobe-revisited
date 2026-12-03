"""[exp-C9P] Is the campaign-9 sampler's scene distribution the benchmark's? (CPU only, reads files only)

  OMP_NUM_THREADS=1 python scripts/c9_compare_dist.py --camp data/smolvla_nominal/campaign9 --outdir results/method_own [--perm-lr 200 --perm-gb 100]

Inputs: <camp>/scene_diag/<task>.npz (sampler diagnostics; the 1,000 rows of splits train + reserve are compared, the
test split is not used here) and <camp>/scene_diag/<task>__bench.npz (the 50 benchmark init states, same diagnostics),
both from scripts/c9_sample_scenes.py. Benchmark-rollout fixture poses: fixture_pos / fixture_quat recorded after the
seeded reset of the campaign-1 LIBERO-10 episodes (data/smolvla_nominal/campaign1_gpu1 + the campaign-1 episodes whose
last record ran on GPU 1; pre-policy quantities).

Per task:
  coordinates: per movable object x, y, z (free-joint qpos at the state) and yaw (atan2 of the free-joint quaternion,
    wrapped around the pooled circular mean), every non-robot hinge / slide joint (articulated objects), the 7 robot
    arm joints, and per fixture x, y, yaw (benchmark: campaign-1 rollouts; sampled: sampler draw).
    Benchmark vs sampled: min, max, mean, sd, two-sample KS statistic and p-value (scipy.stats.ks_2samp, exact/asymp
    auto); a coordinate that is constant in both samples is reported as 'const equal' / 'const DIFFERENT'.
  classifier 2-sample test on the object poses (x, y, z, cos yaw, sin yaw of every movable object + articulated joints;
    zero-variance columns dropped): out-of-fold AUROC, stratified 5-fold (shuffle, seed 0), class_weight balanced,
    (a) logistic regression (standardised), (b) small boosted trees (HistGradientBoosting, 100 iterations, depth 3).
    Permutation interval: the labels are permuted --perm-* times (seed 1) and the whole CV repeated; reported =
    observed AUROC, 2.5 / 97.5 % quantiles of the permutation AUROCs, p = (1 + #perm >= observed) / (1 + n_perm).
    The same logistic test on the 7 robot joints separately.
  state checks (rollout-like env, dummy actions; see c9_sample_scenes.py): penetration depth per object at the state;
    dz0 = z(first policy observation = env step 10) - z(rest = env step 50); IN THE AIR = dz0 > 1 cm;
    dz_state = z(state) - z(rest); horizontal settle drift dxy = |xy(rest) - xy(state)| > 2 cm ('abnormal reset').
  verdict: 'indistinguishable' if no coordinate has KS p < 0.05 / (number of non-constant coordinates of the task),
    no constant coordinate differs, and both object-pose classifiers have permutation p >= 0.05; otherwise
    'different in: ...'.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import glob
import json
import math
import multiprocessing as mp
import os
from pathlib import Path

import numpy as np

RUN = Path(_AUDIT_ROOT)


def wrap(a, ref):
    return (a - ref + np.pi) % (2 * np.pi) - np.pi


def circ_mean(a):
    return math.atan2(np.sin(a).mean(), np.cos(a).mean())


def yaw_q(q):
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def load_bench_fixtures(task_name):
    """fixture poses of the campaign-1 LIBERO-10 episodes of a task recorded on GPU 1 (pre-policy, after reset)."""
    out = {}
    for camp in ["campaign1_gpu1", "campaign1"]:
        d = RUN / "data/smolvla_nominal" / camp
        last = {}
        for l in open(d / "episodes.jsonl"):
            if l.strip():
                r = json.loads(l); last[r["key"]] = r
        for k, r in last.items():
            if r.get("bench") != "libero_10" or task_name not in k or k in out or str(r.get("gpu")) != "1" or r.get("error"):
                continue
            with np.load(d / r["file"], allow_pickle=False) as z:
                out[k] = (list(z["fixture_names"]), np.array(z["fixture_pos"]), np.array(z["fixture_quat"]))
    return out


def cv_auc(X, y, model, seed=0):
    from sklearn.model_selection import StratifiedKFold
    from sklearn.metrics import roc_auc_score
    p = np.zeros(len(y))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y):
        m = model()
        m.fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
    return float(roc_auc_score(y, p))


def lr_model():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, class_weight="balanced"))


def gb_model():
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_iter=100, max_depth=3, learning_rate=0.1, class_weight="balanced",
                                          random_state=0)


def perm_test(X, y, model, n_perm, seed=1):
    obs = cv_auc(X, y, model)
    rng = np.random.default_rng(seed)
    null = np.array([cv_auc(X, rng.permutation(y), model) for _ in range(n_perm)])
    return dict(auc=obs, lo=float(np.quantile(null, 0.025)), hi=float(np.quantile(null, 0.975)),
                p=float((1 + (null >= obs).sum()) / (1 + n_perm)), n_perm=n_perm)


def task_job(args):
    name, camp, n_lr, n_gb = args
    from scipy import stats
    S = np.load(Path(camp) / "scene_diag" / f"{name}.npz", allow_pickle=False)
    B = np.load(Path(camp) / "scene_diag" / f"{name}__bench.npz", allow_pickle=False)
    lay = json.loads(str(S["layout_json"]))
    assert lay == json.loads(str(B["layout_json"])), "layout differs"
    keep = np.isin(S["split"], ["train", "reserve"])
    s = {k[5:]: S[k][keep] for k in S.files if k.startswith("diag_")}
    b = {k[5:]: B[k] for k in B.files if k.startswith("diag_")}
    objs, arts = lay["objects"], lay["articulated"]
    rows = []

    def coord(group, nm, cb, cs, unit):
        r = dict(task=name, group=group, coord=nm, unit=unit, n_bench=len(cb), n_samp=len(cs),
                 bench_min=float(cb.min()), bench_max=float(cb.max()), bench_mean=float(cb.mean()), bench_sd=float(cb.std(ddof=1)),
                 samp_min=float(cs.min()), samp_max=float(cs.max()), samp_mean=float(cs.mean()), samp_sd=float(cs.std(ddof=1)))
        if np.ptp(cb) < 1e-9 and np.ptp(cs) < 1e-9:
            r.update(ks=np.nan, ks_p=np.nan, status="const equal" if abs(cb.mean() - cs.mean()) < 1e-9 else "const DIFFERENT")
        else:
            t = stats.ks_2samp(cb, cs)
            r.update(ks=float(t.statistic), ks_p=float(t.pvalue), status="tested")
        rows.append(r)

    for i, o in enumerate(objs):
        for j, ax in enumerate("xyz"):
            coord("object", f"{o}.{ax}", b["xyz"][:, i, j], s["xyz"][:, i, j], "m")
        ref = circ_mean(np.concatenate([b["yaw"][:, i], s["yaw"][:, i]]))
        coord("object", f"{o}.yaw", np.degrees(wrap(b["yaw"][:, i], ref)), np.degrees(wrap(s["yaw"][:, i], ref)), "deg")
    for i, a in enumerate(arts):
        coord("articulated", a, b["art"][:, i], s["art"][:, i], "qpos")
    for i, a in enumerate(lay["robot"]):
        coord("robot", a, b["robot"][:, i], s["robot"][:, i], "rad")
    # fixtures: benchmark rollouts (campaign 1) vs sampler
    bf = load_bench_fixtures(name)
    fx_note = f"benchmark fixture poses from {len(bf)} campaign-1 episodes (GPU 1)"
    if bf:
        names_b = {tuple(v[0]) for v in bf.values()}
        assert len(names_b) == 1
        fnames = list(next(iter(names_b)))
        fp = np.stack([v[1] for v in bf.values()]); fq = np.stack([v[2] for v in bf.values()])
        sp, sq = s["fix_pos"], s["fix_quat"]
        for i, f in enumerate(fnames):
            for j, ax in enumerate("xy"):
                coord("fixture", f"{f}.{ax}", fp[:, i, j], sp[:, i, j], "m")
            coord("fixture", f"{f}.z", fp[:, i, 2], sp[:, i, 2], "m")
            ref = circ_mean(np.concatenate([yaw_q(fq[:, i]), yaw_q(sq[:, i])]))
            coord("fixture", f"{f}.yaw", np.degrees(wrap(yaw_q(fq[:, i]), ref)), np.degrees(wrap(yaw_q(sq[:, i]), ref)), "deg")
    else:
        fnames = []
    # classifier on object poses
    def feats(d):
        cols = []
        for i in range(len(objs)):
            cols += [d["xyz"][:, i, 0], d["xyz"][:, i, 1], d["xyz"][:, i, 2], np.cos(d["yaw"][:, i]), np.sin(d["yaw"][:, i])]
        for i in range(len(arts)):
            cols.append(d["art"][:, i])
        return np.stack(cols, 1)
    X = np.concatenate([feats(b), feats(s)]); y = np.r_[np.ones(len(b["xyz"])), np.zeros(len(s["xyz"]))].astype(int)
    X = X[:, X.std(0) > 1e-9]
    lr = perm_test(X, y, lr_model, n_lr)
    gb = perm_test(X, y, gb_model, n_gb)
    Xr = np.concatenate([b["robot"], s["robot"]])
    rlr = perm_test(Xr, y, lr_model, n_lr)
    # state checks
    def checks(d):
        dz0 = d["xyz_first_obs"][:, :, 2] - d["xyz_rest"][:, :, 2]
        dzs = d["xyz"][:, :, 2] - d["xyz_rest"][:, :, 2]
        dxy = np.linalg.norm(d["xyz_rest"][:, :, :2] - d["xyz"][:, :, :2], axis=2)
        return dz0, dzs, dxy, d["pen"]
    cb, cs = checks(b), checks(s)
    inair = []
    for i, o in enumerate(objs):
        inair.append(dict(task=name, obj=o,
                          bench_inair_frac=float((cb[0][:, i] > 0.01).mean()), samp_inair_frac=float((cs[0][:, i] > 0.01).mean()),
                          bench_dz0_median=float(np.median(cb[0][:, i])), samp_dz0_median=float(np.median(cs[0][:, i])),
                          bench_dz0_max=float(cb[0][:, i].max()), samp_dz0_max=float(cs[0][:, i].max()),
                          bench_dzstate_median=float(np.median(cb[1][:, i])), samp_dzstate_median=float(np.median(cs[1][:, i])),
                          bench_pen_median=float(np.median(cb[3][:, i])), samp_pen_median=float(np.median(cs[3][:, i])),
                          bench_pen_max=float(cb[3][:, i].max()), samp_pen_max=float(cs[3][:, i].max()),
                          bench_dxy_gt2cm_frac=float((cb[2][:, i] > 0.02).mean()), samp_dxy_gt2cm_frac=float((cs[2][:, i] > 0.02).mean())))
    tested = [r for r in rows if r["status"] == "tested"]
    m = len(tested)
    thr = 0.05 / max(m, 1)
    bad = [r["coord"] for r in tested if r["ks_p"] < thr] + [r["coord"] + " (const)" for r in rows if r["status"] == "const DIFFERENT"]
    worst = min(tested, key=lambda r: r["ks_p"]) if tested else None
    clf_bad = [nm for nm, t in [("LR", lr), ("GBT", gb)] if t["p"] < 0.05]
    verdict = "indistinguishable" if not bad and not clf_bad else \
        "different in: " + ", ".join(bad + [f"object-pose classifier {c}" for c in clf_bad])
    summ = dict(task=name, n_objects=len(objs), objects=objs, articulated=arts, fixtures=fnames, n_coords_tested=m,
                bonferroni_threshold=thr, worst_coord=worst["coord"] if worst else None,
                worst_ks=worst["ks"] if worst else None, worst_ks_p=worst["ks_p"] if worst else None,
                n_coords_below_thr=len([r for r in tested if r["ks_p"] < thr]),
                n_const_different=len([r for r in rows if r["status"] == "const DIFFERENT"]),
                clf_lr=lr, clf_gbt=gb, clf_robot_lr=rlr,
                bench_states_with_inair=float((cb[0] > 0.01).any(1).mean()), samp_states_with_inair=float((cs[0] > 0.01).any(1).mean()),
                bench_states_pen_gt5mm=float((cb[3] > 0.005).any(1).mean()), samp_states_pen_gt5mm=float((cs[3] > 0.005).any(1).mean()),
                bench_states_dxy_gt2cm=float((cb[2] > 0.02).any(1).mean()), samp_states_dxy_gt2cm=float((cs[2] > 0.02).any(1).mean()),
                readback_state_max=float(np.max(S["diag_readback_state"])), readback_bench_max=float(np.max(B["diag_readback_state"])),
                readback_body_pos_max=float(np.max(S["diag_readback_body_pos"])) if "diag_readback_body_pos" in S.files else None,
                readback_fix_pos_max=float(np.max(S["diag_readback_fix_pos"])),
                fixture_note=fx_note, verdict=verdict)
    return summ, rows, inair


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--camp", default=str(RUN / "data/smolvla_nominal/campaign9"))
    ap.add_argument("--outdir", default=str(RUN / "results/method_own"))
    ap.add_argument("--prefix", default="c9_dist")
    ap.add_argument("--perm-lr", type=int, default=200)
    ap.add_argument("--perm-gb", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--tasks", default="")
    a = ap.parse_args()
    assert a.workers <= 4
    import pandas as pd
    names = sorted(Path(p).name[:-len("__bench.npz")] for p in glob.glob(f"{a.camp}/scene_diag/*__bench.npz"))
    if a.tasks:
        names = [n for n in names if any(t in n for t in a.tasks.split(","))]
    names = [n for n in names if (Path(a.camp) / "scene_diag" / f"{n}.npz").exists()]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        res = pool.map(task_job, [(n, a.camp, a.perm_lr, a.perm_gb) for n in names])
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([r for _, rows, _ in res for r in rows]).to_csv(out / f"{a.prefix}_coords.csv", index=False)
    pd.DataFrame([r for _, _, ia in res for r in ia]).to_csv(out / f"{a.prefix}_state_checks.csv", index=False)
    json.dump([s for s, _, _ in res], open(out / f"{a.prefix}_tasks.json", "w"), indent=1)
    for s, _, _ in res:
        print(f"{s['task'][:50]:50s} n_obj {s['n_objects']} worst {s['worst_coord']} p={s['worst_ks_p']:.3g} | "
              f"LR {s['clf_lr']['auc']:.3f} [{s['clf_lr']['lo']:.3f},{s['clf_lr']['hi']:.3f}] p={s['clf_lr']['p']:.3f} | "
              f"GBT {s['clf_gbt']['auc']:.3f} [{s['clf_gbt']['lo']:.3f},{s['clf_gbt']['hi']:.3f}] p={s['clf_gbt']['p']:.3f} | "
              f"robot {s['clf_robot_lr']['auc']:.3f} p={s['clf_robot_lr']['p']:.3f} | in-air {s['bench_states_with_inair']:.2f} vs "
              f"{s['samp_states_with_inair']:.2f} | {s['verdict']}")


if __name__ == "__main__":
    main()
