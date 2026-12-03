"""ReachTarget (round 3): external-grounding baseline with PRIVILEGED object positions.

Per call c, the requested-instruction chunk (row 0, the executed one) is un-normalized with the policy's own action
statistics, its first 3 dims (OSC_POSE end-effector position deltas) are integrated into a predicted end-effector path
p_h = p_c + alpha * sum_{j<h} a_j[0:3] (h = 1..H; alpha in metres per unit action per step, fitted per policy by least
squares through the origin on the executed steps), and scored against the TRUE simulator object positions at call time:
    reach_wrong = m_req - min_{o in others} m_o,   m_i = min_{h<=H} dist(p_h, object i)
(higher = heading for a wrong object). `others` = features.episode_objects (same set as features.label_episode).
NaN if the requested subject is not a movable object in the scene (req_subj_in_scene False). No gate, no knowledge of
the training distribution. Variants H in {10, 25, 50} x {xy, 3d}; pre-specified primary: H=50, xy.

Usage: python -m vlafd.reach_target --tag pi05   (pi05 -> data/main, smolvla -> data/smolvla)
Writes results/round3/reach_target_<tag>_{auroc,conformal,per_task,episodes}.csv and _meta.json.
"""
from __future__ import annotations

import argparse
import glob
import json
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from vlafd.analyze import episode_stat
from vlafd.features import episode_objects, load_episodes
from vlafd.metrics import auroc, conformal_threshold
from vlafd.summarize import boot_ci

POLICIES = {
    "pi05": dict(data="data/main", ckpt="models/pi05_libero_finetuned_v044", replan=5),
    "smolvla": dict(data="data/smolvla", ckpt="cache/hf/hub/models--lerobot--smolvla_libero/snapshots/*", replan=10),
}
HS = (10, 25, 50)
PRIMARY = "ReachTarget[H=50,xy]"
COMBO = "ReachTarget OR-gate (rank-avg w/ TrueScene+LLM7B x InvTrain)"
REFS = ["LowUncondGap", "InvTrain", "Oracle x InvTrain", "TrueScene+LLM7B x InvTrain", "TrueScene+LLM7B x LowGap",
        "Oracle (gate only)", "SampleDiversity"]
CONF_DETS = [PRIMARY, "Oracle x InvTrain", "TrueScene+LLM7B x InvTrain", COMBO]
SETTINGS = ["mixed", "novel(CF+para)", "withinCF/all", "withinCF/object", "withinCF/spatial", "withinCF/long"]
TARGETS = ("outcome_strict", "ground")


def rt_name(H, mode):
    return f"ReachTarget[H={H},{mode}]"


def rt_key(H, mode):
    return f"reach_wrong_H{H}_{mode}"


def ckpt_dir(tag):
    c = sorted(glob.glob(POLICIES[tag]["ckpt"]))
    assert len(c) == 1, c
    return Path(c[0])


def load_action_stats(tag):
    """(mean, std, info) of the action un-normalizer; asserts the ACTION mode is MEAN_STD (inverse: x * std + mean,
    as lerobot.processor.normalize_processor)."""
    from safetensors.numpy import load_file

    d = ckpt_dir(tag)
    post = json.load(open(d / "policy_postprocessor.json"))
    st = [s for s in post["steps"] if s["registry_name"] == "unnormalizer_processor"][0]
    mode = st["config"]["norm_map"]["ACTION"]
    cfg_mode = json.load(open(d / "config.json")).get("normalization_mapping", {}).get("ACTION")
    assert mode == "MEAN_STD" and cfg_mode in (None, "MEAN_STD"), (mode, cfg_mode)
    S = load_file(str(d / st["state_file"]))
    mean, std = S["action.mean"].astype(np.float64), S["action.std"].astype(np.float64)
    return mean, std, dict(ckpt=str(d), state_file=st["state_file"], mode=mode, config_mode=cfg_mode,
                           mean=mean.tolist(), std=std.tolist())


def unnorm_check(paths, mean, std, n_calls=200, seed=0):
    """First `replan` un-normalized actions of row 0 vs logged action[t_c:t_c+replan] (replan = diff of call_t)."""
    R = np.random.default_rng(seed)
    cand = []
    for p in paths:
        cand.append(p)
    R.shuffle(cand)
    diffs, per_call, n, used_eps = [], [], 0, 0
    for p in cand:
        z = np.load(p)
        ct = np.asarray(z["call_t"])
        A = z["action"].astype(np.float64)
        C = z["chunks"][:, 0].astype(np.float64) * std + mean
        cs = R.choice(len(ct), min(5, len(ct)), replace=False)
        used_eps += 1
        for c in cs:
            t = int(ct[c])
            rp = int(ct[c + 1] - ct[c]) if c + 1 < len(ct) else min(int(np.median(np.diff(ct))) if len(ct) > 1 else 1, len(A) - t)
            d = np.abs(C[c, :rp] - A[t:t + rp])
            diffs.append(d.ravel()); per_call.append(d.max()); n += 1
        if n >= n_calls:
            break
    d = np.concatenate(diffs)
    d_pos = np.concatenate([x.reshape(-1, 7)[:, :3].ravel() for x in diffs])
    return dict(n_calls=n, n_episodes=used_eps, max_abs_diff=float(d.max()), median_abs_diff=float(np.median(d)),
                p99_abs_diff=float(np.quantile(d, 0.99)), median_per_call_max=float(np.median(per_call)),
                max_abs_diff_pos_dims=float(d_pos.max()))


def fit_alpha(paths):
    """alpha (m per unit action per step): LSQ through the origin of eef[t_c+rp-1] - eef[t_c-1] on sum of executed
    action[t_c:t_c+rp, 0:3], all 3 axes stacked, over calls with t_c >= 1 and a full replan window."""
    X, Y = [], []
    for p in paths:
        z = np.load(p)
        ct = np.asarray(z["call_t"])
        A, E = z["action"].astype(np.float64), z["eef"].astype(np.float64)
        for c in range(len(ct) - 1):
            t, rp = int(ct[c]), int(ct[c + 1] - ct[c])
            if t < 1 or t + rp - 1 >= len(E):
                continue
            X.append(A[t:t + rp, :3].sum(0)); Y.append(E[t + rp - 1] - E[t - 1])
    X, Y = np.array(X), np.array(Y)
    x, y = X.ravel(), Y.ravel()
    a = float(x @ y / (x @ x))
    res = y - a * x
    r2 = 1 - (res @ res) / ((y - y.mean()) @ (y - y.mean()))
    r2_unc = 1 - (res @ res) / (y @ y)
    per_axis = [float(X[:, j] @ Y[:, j] / (X[:, j] @ X[:, j])) for j in range(3)]
    r2_axis = [float(1 - ((Y[:, j] - per_axis[j] * X[:, j]) ** 2).sum() / ((Y[:, j] - Y[:, j].mean()) ** 2).sum())
               for j in range(3)]
    return dict(alpha=a, r2=float(r2), r2_uncentered=float(r2_unc), n_calls=int(len(X)), n_points=int(len(x)),
                alpha_per_axis_diag=per_axis, r2_per_axis_diag=r2_axis)


def episode_reach(z, rec, mean, std, alpha):
    """Per-call reach_wrong for all variants + diagnostics. Returns (dict name -> (K,) array, info)."""
    objects, req_subj, dest, others = episode_objects(rec, z)
    K = len(z["call_t"])
    out = {rt_key(H, m): np.full(K, np.nan) for H in HS for m in ("xy", "3d")}
    out["reach_mreq_H50_xy"] = np.full(K, np.nan)
    out["reach_mothers_H50_xy"] = np.full(K, np.nan)
    out["reach_argmin_other_H50_xy"] = np.array([None] * K, dtype=object)
    info = dict(req_subj=req_subj, n_others=len(others), others=";".join(objects[k] for k in others),
                dest=";".join(sorted(dest)))
    if req_subj not in objects:
        info["nan_reason"] = "req_subj_not_movable"
        return out, info
    if not others:
        info["nan_reason"] = "no_others"
        return out, info
    k_req = objects.index(req_subj)
    ct = np.asarray(z["call_t"])
    E = z["eef"].astype(np.float64)
    P = z["obj_pos"].astype(np.float64)
    C = z["chunks"][:, 0].astype(np.float64) * std + mean  # (K, 50, 7) raw actions
    oth = np.array(others)
    for c in range(K):
        t = int(ct[c])
        ti = t - 1 if t >= 1 else 0
        path = E[ti] + alpha * np.cumsum(C[c, :, :3], 0)  # (50, 3): p_h, h = 1..50
        obj = P[ti]  # (n_obj, 3)
        for m, dims in (("xy", slice(0, 2)), ("3d", slice(0, 3))):
            D = np.linalg.norm(path[:, None, dims] - obj[None, :, dims], axis=-1)  # (50, n_obj)
            for H in HS:
                mi = D[:H].min(0)
                mo = mi[oth]
                if not np.isfinite(mi[k_req]) or not np.isfinite(mo).any():
                    continue
                out[rt_key(H, m)][c] = mi[k_req] - np.nanmin(mo)
                if H == 50 and m == "xy":
                    out["reach_mreq_H50_xy"][c] = mi[k_req]
                    out["reach_mothers_H50_xy"][c] = np.nanmin(mo)
                    out["reach_argmin_other_H50_xy"][c] = objects[int(oth[np.nanargmin(mo)])]
    info["nan_reason"] = "" if np.isfinite(out[rt_key(50, "xy")]).any() else "nan_positions"
    return out, info


def add_reach_target(df, series, recs, mean, std, alpha):
    """Adds per-call ReachTarget scores to series[key]['sc'] for every episode of df; returns per-episode info."""
    rows = []
    for key in df.key:
        r = recs[key]
        z = np.load(r["path"])
        out, info = episode_reach(z, r, mean, std, alpha)
        sc = series[key]["sc"]
        assert len(sc["t"]) == len(z["call_t"])
        sc.update(out)
        rows.append(dict(key=key, **info))
    return pd.DataFrame(rows)


def reach_dets():
    return {rt_name(H, m): (lambda kk: (lambda sc: sc[kk]))(rt_key(H, m)) for H in HS for m in ("xy", "3d")}


def pct_rank(v):
    return rankdata(v, method="average") / len(v)


def episode_scores(sk, series, dets, k):
    """Episode-level scores (mean of the first k calls) for every detector + the rank-average combination (ranks within
    the evaluated set; NaN unless both parts are finite)."""
    S = {n: np.array([episode_stat(f(series[x]["sc"]), k) for x in sk.key], float) for n, f in dets.items()}
    a, b = S[PRIMARY], S["TrueScene+LLM7B x InvTrain"]
    ok = np.isfinite(a) & np.isfinite(b)
    comb = np.full(len(a), np.nan)
    if ok.any():
        comb[ok] = 0.5 * (pct_rank(a[ok]) + pct_rank(b[ok]))
    S[COMBO] = comb
    return S


def eval_tables(df, series, dets, settings, ks=(1, 3, 5), n_boot=300, targets=TARGETS, conf_k=(1,), conf_alpha=0.1,
                conf_settings=("mixed", "withinCF/all"), n_splits=200, seed=0):
    """AUROC rows (same columns/logic as round2.auroc_table) and early-conformal rows (same logic as
    round2.early_conformal, splits from round2.split_rng) for per-call detectors + the episode-level combination."""
    from vlafd.round2 import split_rng, target_subset

    rows, crows = [], []
    for target in targets:
        for sname in SETTINGS:
            m = settings[sname]
            sub0 = df[m(df)]
            for k in ks:
                sk, y_all = target_subset(sub0[sub0.n_calls >= k], target)
                S = episode_scores(sk, series, dets, k)
                for dname, vals in S.items():
                    ok = np.isfinite(vals)
                    y, v, seeds = y_all[ok], vals[ok], sk.seed.values[ok]
                    a, lo, hi = boot_ci(y, v, n=n_boot) if n_boot else (auroc(y, v), np.nan, np.nan)
                    per = [auroc(y[seeds == sd], v[seeds == sd]) for sd in sorted(np.unique(seeds))]
                    fin = [p for p in per if np.isfinite(p)]
                    rows.append(dict(target=target, setting=sname, k=k, detector=dname, n_pos=int(y.sum()),
                                     n_neg=int((~y).sum()), n_excluded=int((~ok).sum()), auroc=a, ci_lo=lo, ci_hi=hi,
                                     seed_mean=np.mean(fin) if fin else np.nan,
                                     seed_std=np.std(fin) if len(fin) > 1 else np.nan))
                if k not in conf_k or sname not in conf_settings:
                    continue
                neg_m = ~y_all
                if neg_m.sum() < 10 or y_all.sum() < 2:
                    continue
                pos = sk[y_all]
                tdec = np.array([float(series[x]["sc"]["t"][k - 1]) for x in pos.key])
                after_all = np.array([(pd.isna(t) or t > td) for t, td in zip(pos.t_wrong_touch.values, tdec)])
                for dname in CONF_DETS:
                    vals = S[dname]
                    ss, sw = vals[neg_m], vals[y_all]
                    after = after_all[np.isfinite(sw)]
                    ss, sw = ss[np.isfinite(ss)], sw[np.isfinite(sw)]
                    if len(ss) < 10 or len(sw) < 2:
                        continue
                    R = split_rng(seed, sname, k, target)
                    fpr, tpr, tpre = [], [], []
                    for _ in range(n_splits):
                        perm = R.permutation(len(ss))
                        cal, te = ss[perm[: len(ss) // 2]], ss[perm[len(ss) // 2:]]
                        thr = conformal_threshold(cal, conf_alpha)
                        fpr.append(np.mean(te > thr))
                        det = sw > thr
                        tpr.append(det.mean()); tpre.append((det & after).mean())
                    crows.append(dict(target=target, setting=sname, k=k, detector=dname, alpha=conf_alpha,
                                      fpr=np.mean(fpr), tpr=np.mean(tpr), tpr_before_touch=np.mean(tpre),
                                      n_neg=len(ss), n_pos=len(sw)))
    return pd.DataFrame(rows), pd.DataFrame(crows)


def per_task_table(df, series, dets, k=1, targets=TARGETS):
    """Within-CF per-task AUROC (no CI) for ReachTarget primary + references."""
    from vlafd.round2 import target_subset

    rows = []
    names = [PRIMARY, rt_name(50, "3d"), "InvTrain", "LowUncondGap", "TrueScene+LLM7B x InvTrain"]
    for target in targets:
        for (su, task), g in df[df.kind == "cf"].groupby(["suite", "task"]):
            sk, y = target_subset(g[g.n_calls >= k], target)
            for n in names:
                v = np.array([episode_stat(dets[n](series[x]["sc"]), k) for x in sk.key], float)
                ok = np.isfinite(v)
                rows.append(dict(target=target, suite=su, task=task, k=k, detector=n, n_pos=int(y[ok].sum()),
                                 n_neg=int((~y[ok]).sum()), auroc=auroc(y[ok], v[ok]) if ok.any() else np.nan))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, choices=list(POLICIES))
    ap.add_argument("--n_boot", type=int, default=300)
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    args = ap.parse_args()
    from vlafd import round2 as R2

    t0 = time.time()
    P = POLICIES[args.tag]
    out = Path("results/round3")
    out.mkdir(parents=True, exist_ok=True)
    pre = f"reach_target_{args.tag}"
    mean, std, stats_info = load_action_stats(args.tag)
    dirs = sorted(str(p) for p in Path(P["data"]).iterdir() if p.is_dir())
    recs = {r["key"]: r for r in load_episodes(dirs)}
    paths = sorted(r["path"] for r in recs.values())
    chk = unnorm_check(paths, mean, std)
    print("UNNORM CHECK", json.dumps(chk), flush=True)
    meta = dict(tag=args.tag, data=P["data"], action_stats=stats_info, unnorm_check=chk)
    if not chk["max_abs_diff"] <= 1e-2:
        json.dump(meta, open(out / f"{pre}_meta.json", "w"), indent=1)
        raise SystemExit(f"UNNORM CHECK FAILED: max |diff| {chk['max_abs_diff']:.3g} > 1e-2; stopping")
    fit = fit_alpha(paths)
    print("ALPHA FIT", json.dumps(fit), flush=True)
    meta["alpha_fit"] = fit
    alpha = fit["alpha"]

    df, series, _ = R2.prepare(P["data"], args.thumbs, R2.default_tau7())
    # labels unchanged by the features.episode_objects refactor: compare with the round-2 episode table
    ref = pd.read_csv(Path("results/round2") / args.tag / "episodes.csv")
    mm = df[["key", "label", "ground", "label_strict"]].merge(ref[["key", "label", "ground", "label_strict"]], on="key",
                                                              suffixes=("", "_r2"))
    meta["label_check"] = dict(n_matched=int(len(mm)), n_df=int(len(df)), n_ref=int(len(ref)),
                               n_label_diff=int((mm.label != mm.label_r2).sum() + (mm.ground != mm.ground_r2).sum()
                                                + (mm.label_strict != mm.label_strict_r2).sum()))
    print("LABEL CHECK", meta["label_check"], flush=True)

    info = add_reach_target(df, series, recs, mean, std, alpha)
    info = info.merge(df[["key", "kind", "suite", "task", "seed", "init", "label_strict", "ground", "req_subj_in_scene",
                          "first_engaged", "n_calls"]], on="key")
    nan_ep = ~np.array([np.isfinite(series[k]["sc"][rt_key(50, "xy")]).any() for k in info.key])
    info["rt_nan"] = nan_ep
    assert (info.rt_nan == (info.nan_reason != "")).all()
    # NaN iff req subject not movable, modulo the no_others / nan_positions cases (reported)
    meta["nan_by_suite_kind"] = {f"{su}/{kd}": f"{int(g.rt_nan.sum())}/{len(g)}"
                                 for (su, kd), g in info.groupby(["suite", "kind"])}
    meta["nan_reason_counts"] = info[info.rt_nan].groupby(["suite", "kind", "nan_reason"]).size().rename("n").reset_index().to_dict("records")
    meta["nan_consistent_with_req_subj_in_scene"] = bool(((~info.req_subj_in_scene) == (info.nan_reason == "req_subj_not_movable")).all())
    print("NaN episodes by suite/kind:", meta["nan_by_suite_kind"], flush=True)

    avail = set.intersection(*[set(series[k]["sc"].keys()) for k in df.key])
    dets_all, skipped = R2.detectors_r2(avail)
    missing = [n for n in REFS if n not in dets_all]
    assert not missing, (missing, skipped)
    dets = {**reach_dets(), **{n: dets_all[n] for n in REFS}}
    sets = R2.settings_r2()
    dfe = df[df.key.isin(set(info.key[~info.rt_nan]))].reset_index(drop=True)  # like-for-like: finite ReachTarget
    meta["n_episodes_total"], meta["n_episodes_evaluated"] = int(len(df)), int(len(dfe))

    # consistency: our evaluation loop == round2.auroc_table / round2.early_conformal for per-call detectors
    chk_set = {"withinCF/all": sets["withinCF/all"]}
    ta = R2.auroc_table(dfe, series, {n: dets[n] for n in [PRIMARY, "InvTrain"]}, chk_set, ks=(1,), n_boot=50,
                        target="outcome_strict")
    tb, _ = eval_tables(dfe, series, dets, {s: sets[s] for s in SETTINGS}, ks=(1,), n_boot=50,
                        targets=("outcome_strict",), conf_k=())
    tb = tb[(tb.setting == "withinCF/all") & tb.detector.isin([PRIMARY, "InvTrain"])]
    mt = ta.merge(tb, on=["setting", "k", "detector"], suffixes=("", "_mine"))
    meta["eval_loop_matches_round2_auroc_table"] = bool(np.allclose(mt.auroc, mt.auroc_mine) and np.allclose(mt.ci_lo, mt.ci_lo_mine))
    ca = R2.early_conformal(dfe, series, dets, {"mixed": sets["mixed"]}, ["Oracle x InvTrain", PRIMARY], ks=(1,),
                            target="outcome_strict")
    # Task A stability check: one detector alone, on all episodes, reproduces the full round-2 run's row
    cs = R2.early_conformal(df, series, dets_all, {"mixed": sets["mixed"]}, ["TrueScene+LLM7B x LowGap"], ks=(1,),
                            target="outcome_strict")
    r2c = pd.read_csv(Path("results/round2") / args.tag / "early_conformal_outcome_strict.csv")
    r2c = r2c[(r2c.setting == "mixed") & (r2c.k == 1) & (r2c.detector == "TrueScene+LLM7B x LowGap")]
    meta["taskA_single_detector_rerun_matches_file"] = bool(len(r2c) == 1 and np.isclose(cs.fpr.iloc[0], r2c.fpr.iloc[0])
                                                            and np.isclose(cs.tpr.iloc[0], r2c.tpr.iloc[0]))

    tab, conf = eval_tables(dfe, series, dets, {s: sets[s] for s in SETTINGS}, ks=(1, 3, 5), n_boot=args.n_boot)
    cm = ca.merge(conf[(conf.target == "outcome_strict") & (conf.setting == "mixed")], on=["setting", "k", "detector"],
                  suffixes=("", "_mine"))
    meta["conformal_loop_matches_round2"] = bool(len(cm) == 2 and np.allclose(cm.tpr, cm.tpr_mine) and np.allclose(cm.fpr, cm.fpr_mine))
    print("consistency:", {k: meta[k] for k in meta if "matches" in k}, flush=True)
    tab.to_csv(out / f"{pre}_auroc.csv", index=False)
    conf.to_csv(out / f"{pre}_conformal.csv", index=False)
    pt = per_task_table(dfe, series, dets)
    pt.to_csv(out / f"{pre}_per_task.csv", index=False)
    # per-episode scores (k=1 and k=3) for error analysis
    ep = info.copy()
    for k in (1, 3):
        for n in [PRIMARY, rt_name(50, "3d"), "InvTrain", "TrueScene+LLM7B x InvTrain"]:
            ep[f"{n}@k{k}"] = [episode_stat(dets[n](series[x]["sc"]), k) for x in ep.key]
    ep["m_req_call0"] = [series[x]["sc"]["reach_mreq_H50_xy"][0] for x in ep.key]
    ep["m_others_call0"] = [series[x]["sc"]["reach_mothers_H50_xy"][0] for x in ep.key]
    ep["nearest_other_call0"] = [series[x]["sc"]["reach_argmin_other_H50_xy"][0] for x in ep.key]
    ep.to_csv(out / f"{pre}_episodes.csv", index=False)
    meta["primary"] = PRIMARY
    meta["runtime_s"] = time.time() - t0
    json.dump(meta, open(out / f"{pre}_meta.json", "w"), indent=1, default=str)

    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
    for target in TARGETS:
        for k in (1, 3):
            t = tab[(tab.target == target) & (tab.k == k)]
            cell = t.assign(c=t.auroc.map("{:.3f}".format) + " [" + t.ci_lo.map("{:.2f}".format) + "," + t.ci_hi.map("{:.2f}".format)
                            + "] " + t.n_pos.astype(str) + "/" + t.n_neg.astype(str))
            print(f"\n=== {args.tag} target={target} k={k} ===")
            print(cell.pivot(index="detector", columns="setting", values="c").reindex(
                index=list(dets) + [COMBO], columns=SETTINGS).to_string())
    print("\n=== early conformal k=1 alpha=0.1 ===")
    print(conf.round(3).to_string(index=False))
    print("REACH_TARGET_DONE", flush=True)


if __name__ == "__main__":
    main()
