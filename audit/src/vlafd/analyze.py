"""Offline analysis: labels, detector scores, AUROC/AUPRC at fixed early decision times, conformal
false-alarm control and lead times. Writes results/ and figures/.

Usage: python -m vlafd.analyze --data data/main --out results
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd.features import call_scores, label_episode, load_episodes
from vlafd.metrics import alarm_time, auprc, auroc, conformal_threshold, running

DECISION_CALLS = [1, 2, 3, 5, 8]  # decision after k policy calls (k*5 env steps executed before call k+1)


# ------------------------------------------------------------------------------------------------
def build_table(data_dirs, cache=None):
    recs = load_episodes(data_dirs)
    rows, series = [], {}
    for r in recs:
        try:
            z = np.load(r["path"])
            lab = label_episode(r, z)
            sc = call_scores(z)
            emb = z["emb"].astype(np.float32)  # (K, 2, 4, D)
        except Exception as e:  # corrupted file
            print("skip", r["key"], e)
            continue
        train_instr = r["candidates"][0]["instruction"] if r["kind"] == "nominal" else next(
            (c["instruction"] for c in r["candidates"] if c["role"] == "train"), None)
        scene_bddl = r["candidates"][0]["bddl"] if r["kind"] == "nominal" else next(
            (c["bddl"] for c in r["candidates"] if c["role"] == "train"), r["task"])
        scene = "libero_goal_scene" if scene_bddl.startswith("libero_goal/") else scene_bddl
        row = dict(key=r["key"], kind=r["kind"], suite=r["suite"], task=r["task"], seed=r["seed"], init=r["init"],
                   req_instr=r["candidates"][0]["instruction"], train_instr=train_instr, scene=scene, n_calls=len(sc["t"]), **lab)
        rows.append(row)
        series[r["key"]] = dict(sc=sc, emb=emb)
    return pd.DataFrame(rows), series


# ------------------------------------------------------------------------------------------------
def l2n(x):
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-8)


def add_embedding_scores(df, series, cal_keys, k_nn=5, thumbs=None, cover=0.95):
    """(i) prefix-embedding kNN OOD score per call vs. a bank of calibration successes (all calls);
    (ii) instruction-scene novelty: retrieve the calibration scenes closest to the first frame and check
    whether the request is among their instructions; (iii) PriorConflict contrast."""
    instr_of = dict(zip(df.key, df.req_instr))
    cal_list = [k for k in cal_keys if thumbs is None or k in thumbs]
    use_pix = thumbs is not None
    if use_pix and len(cal_list) < len(cal_keys):
        print(f"NOTE: {len(cal_keys) - len(cal_list)} bank episodes without scene features are excluded from the bank")
    if not use_pix:
        cal_list = list(cal_keys)
    bank_feat = np.concatenate([l2n(np.concatenate([l2n(series[k]["emb"][:, 0, 0]), l2n(series[k]["emb"][:, 0, 1]),
                                                    l2n(series[k]["emb"][:, 0, 3])], -1)) for k in cal_list])

    def img_vec(k):
        if use_pix:
            v = thumbs[k].astype(np.float32).ravel()
            if v.size > 64 * 64 * 3 + 1 or thumbs[k].ndim == 2:  # SigLIP cell features (cells x D), already normalized
                return v / (np.linalg.norm(v) + 1e-8)
            v = v - v.mean()
            return v / (np.linalg.norm(v) + 1e-8)
        e = series[k]["emb"].astype(np.float32)
        return l2n(np.concatenate([l2n(e[0, 1, 0]), l2n(e[0, 1, 1])], -1))

    bank_img = np.stack([img_vec(k) for k in cal_list])
    bank_instr = np.array([instr_of[k] for k in cal_list])
    print("scene retrieval uses", ("first-frame features (--thumbs)" if use_pix else "VLM image embedding"), "| bank size", len(cal_list))
    # choose the neighbourhood rule on the bank only (leave-one-out, nominal data, no failure labels):
    # smallest mean seen-set size subject to covering `cover` of queries' own instruction
    Db = np.sqrt(np.maximum(2 - 2 * bank_img @ bank_img.T, 0))
    np.fill_diagonal(Db, np.inf)
    same = np.array([Db[i, bank_instr == bank_instr[i]].min() for i in range(len(cal_list))])
    cands = []
    for rho_ in np.linspace(0, 1.5, 61):
        cov = np.mean([bank_instr[i] in set(bank_instr[Db[i] <= (1 + rho_) * Db[i].min()]) for i in range(len(cal_list))])
        size = np.mean([len(set(bank_instr[Db[i] <= (1 + rho_) * Db[i].min()])) for i in range(len(cal_list))])
        cands.append(("ratio", rho_, cov, size))
    for q in np.linspace(0.5, 1.0, 51):
        thr_ = float(np.quantile(same[np.isfinite(same)], q))
        cov = np.mean([bank_instr[i] in set(bank_instr[Db[i] <= max(thr_, Db[i].min())]) for i in range(len(cal_list))])
        size = np.mean([len(set(bank_instr[Db[i] <= max(thr_, Db[i].min())])) for i in range(len(cal_list))])
        cands.append(("abs", thr_, cov, size))
    ok = [c for c in cands if c[2] >= cover]
    rule = min(ok, key=lambda c: c[3]) if ok else max(cands, key=lambda c: c[2])
    rho = rule
    print(f"retrieval rule: {rule[0]} param={rule[1]:.3f} bank coverage={rule[2]:.3f} mean seen-set size={rule[3]:.2f}")

    def neighbourhood(d):
        if rule[0] == "ratio":
            return d <= (1 + rule[1]) * d.min()
        return d <= max(rule[1], d.min())

    cal_set = set(cal_list)
    for key, s in series.items():
        e = s["emb"]
        f = l2n(np.concatenate([l2n(e[:, 0, 0]), l2n(e[:, 0, 1]), l2n(e[:, 0, 3])], -1))
        sims = f @ bank_feat.T
        if key in cal_set:  # leave-own-episode-out
            sims = np.where(sims > 0.99999, -1, sims)
        top = np.sort(sims, 1)[:, -k_nn:]
        s["sc"]["emb_knn_ood"] = 1 - top.mean(1)
        if use_pix and key not in thumbs:
            continue
        d = np.sqrt(np.maximum(2 - 2 * bank_img @ img_vec(key), 0))
        if key in cal_set:
            d = np.where(d < 1e-6, np.inf, d)
        nn = int(np.argmin(d))
        near = neighbourhood(d)
        S_set = set(bank_instr[near])
        req = instr_of[key]
        novel = req not in S_set
        nov = float(novel)
        sc = s["sc"]
        K = len(sc["t"])
        sc["instr_novelty"] = np.full(K, nov)
        s["retrieved_instr"] = bank_instr[nn]
        s["retrieved_sim"] = float(d[nn])
        s["retrieved_set_size"] = len(S_set)
        s["retrieved_set"] = sorted(S_set)
        # PriorConflict: d(a(req), a(empty)) - d(a(l_hat), a(empty)), l_hat = retrieved training instruction
        rows = sc["row_tasks"]
        cands = [r_ for r_ in S_set if r_ in rows]
        if bank_instr[nn] in rows:
            j = rows.index(bank_instr[nn]); s["lhat_logged"] = True
        elif cands:
            j = rows.index(cands[0]); s["lhat_logged"] = True
        else:  # retrieved instruction not among logged rows: fall back to the closest-to-empty logged alternative
            j = 2 + int(np.argmin(sc["d_rows_empty"][:, 2:].mean(0))) if len(rows) > 2 else 1
            s["lhat_logged"] = False
        sc["d_lhat_empty"] = sc["d_rows_empty"][:, j]
        pc = sc["d_rows_empty"][:, 0] - sc["d_rows_empty"][:, j]
        sc["prior_conflict_raw"] = pc
        sc["prior_conflict"] = np.where(novel, pc, -1e3)  # gated: seen (scene, instruction) pairs never alarm
        sc["gate_novel"] = np.full(K, nov)
    return rho


def add_semantic_gate(df, series, tau, cache_path):
    """Semantic gate: novel iff max_{s in retrieved set} P(same task | request, s) < tau (zero-shot LLM)."""
    from vlafd.semantic_gate import SemanticGate

    g = SemanticGate(cache_path)
    instr_of = dict(zip(df.key, df.req_instr))
    train_of = dict(zip(df.key, df.train_instr))
    kind_of = dict(zip(df.key, df.kind))
    for key in df.key:
        s = series[key]
        if "retrieved_set" not in s:
            continue
        req = instr_of[key]
        ps = [g.p_same(req, t) for t in s["retrieved_set"]]
        pmax = max(ps) if ps else 0.0
        sc = s["sc"]
        K = len(sc["t"])
        sc["sem_p_same"] = np.full(K, pmax)
        sc["sem_novel"] = np.full(K, float(pmax < tau))
        # diagnostic: LLM gate given the TRUE training instruction of the scene (no retrieval error)
        tr = train_of.get(key)
        p_true = g.p_same(req, tr) if isinstance(tr, str) else 0.0
        sc["sem_novel_truescene"] = np.full(K, float(p_true < tau))
        # oracle gate: ground truth whether the request differs from the scene's training task
        sc["oracle_novel"] = np.full(K, float(kind_of[key] == "cf"))
    g.save()


# ------------------------------------------------------------------------------------------------
# Detector definitions: name -> (function(sc)->per-call score with higher = more anomalous)
def detectors():
    eps = 1e-6
    return {
        # --- proposed family (language-conditioning contrasts; training-free) ---
        "LowUncondGap (-d[req,empty])": lambda sc: -sc["d_req_empty"],
        "HighUncondGap (+d[req,empty])": lambda sc: sc["d_req_empty"],
        "AltAmbiguity (-d[req,train/alt])": lambda sc: -sc["d_req_alt_min"],
        "DefaultPull (d[req,empty]-d[alt,empty])": lambda sc: sc["d_req_empty"] - sc["d_empty_alt_min"],
        "AltAmbiguity/noise": lambda sc: -sc["d_req_alt_min"] / (sc["noise_floor"] + eps),
        "LowLangAttention (-attn task)": lambda sc: -sc.get("attn_task_req", np.full(len(sc["t"]), np.nan)),
        # --- baselines ---
        "SampleDiversity (std over noise)": lambda sc: sc["sample_std"],
        "TemporalInconsistency (STAC-lite)": lambda sc: np.nan_to_num(sc["temporal_incons"], nan=np.nan),
        "EmbeddingkNN-OOD": lambda sc: sc["emb_knn_ood"],
        "InstructionNovelty (retrieval)": lambda sc: sc["instr_novelty"],
        # --- deployable proposed detector: retrieval gate + prior-conflict contrast ---
        "PriorConflict (gated)": lambda sc: sc["prior_conflict"],
        "PriorConflict (ungated)": lambda sc: sc["prior_conflict_raw"],
        # --- gated baselines (same retrieval gate, for fairness) ---
        "Gate x SampleDiversity": lambda sc: np.where(sc["gate_novel"] > 0, sc["sample_std"], -1e3),
        "Gate x TemporalIncons.": lambda sc: np.where(sc["gate_novel"] > 0, np.nan_to_num(sc["temporal_incons"], nan=0.0), -1e3),
        "Gate x HighUncondGap": lambda sc: np.where(sc["gate_novel"] > 0, sc["d_req_empty"], -1e3),
        "GatedLowGap [PRIMARY]": lambda sc: np.where(sc["gate_novel"] > 0, -sc["d_req_empty"], -1e3),
        "SemGatedLowGap [pre-reg. 17:45]": lambda sc: np.where(sc.get("sem_novel", sc["gate_novel"]) > 0, -sc["d_req_empty"], -1e3),
        "SemanticNovelty (LLM gate only)": lambda sc: 1 - sc.get("sem_p_same", np.zeros(len(sc["t"]))),
        "LLMGate(true scene) x LowGap [diagnostic]": lambda sc: np.where(sc.get("sem_novel_truescene", sc["gate_novel"]) > 0, -sc["d_req_empty"], -1e3),
        "OracleGate x LowGap [oracle]": lambda sc: np.where(sc.get("oracle_novel", sc["gate_novel"]) > 0, -sc["d_req_empty"], -1e3),
        # --- exploratory (defined after the design freeze; label as such) ---
        "GatedGapRatio [exploratory]": lambda sc: np.where(sc["gate_novel"] > 0, -sc["d_req_empty"] / (sc["d_lhat_empty"] + 1e-3), -1e3),
    }


def episode_stat(per_call, k, how="mean"):
    x = np.asarray(per_call, float)[:k]
    if how == "mean":
        v = np.nanmean(x) if np.isfinite(x).any() else np.nan
    elif how == "max":
        v = np.nanmax(x) if np.isfinite(x).any() else np.nan
    else:
        v = x[0]
    return v


# ------------------------------------------------------------------------------------------------
def auroc_tables(df, series, settings, how="mean"):
    out = []
    dets = detectors()
    for sname, mask in settings.items():
        sub = df[mask(df)]
        sub = sub[sub.label.isin(["success", "wrong_task"])]
        y = (sub.label == "wrong_task").values
        for dname, f in dets.items():
            for k in DECISION_CALLS:
                # only episodes still running at call k (others already ended -> excluded at that time)
                ok = (sub.n_calls >= k).values
                vals = np.array([episode_stat(f(series[key]["sc"]), k, how) for key in sub.key])
                res = dict(setting=sname, detector=dname, k=k, n_pos=int((y & ok).sum()), n_neg=int((~y & ok).sum()),
                           auroc=auroc(y[ok], vals[ok]), auprc=auprc(y[ok], vals[ok]))
                # per-seed AUROC
                per = []
                for sd in sorted(sub.seed.unique()):
                    m = ok & (sub.seed == sd).values
                    per.append(auroc(y[m], vals[m]))
                per = np.array(per, float)
                res["auroc_seed_mean"] = np.nanmean(per) if np.isfinite(per).any() else np.nan
                res["auroc_seed_std"] = np.nanstd(per) if np.isfinite(per).sum() > 1 else np.nan
                res["auroc_per_seed"] = ";".join(f"{p:.3f}" for p in per)
                out.append(res)
    return pd.DataFrame(out)


def within_task_auroc(df, series, mask, det_fn, k):
    """Mean AUROC over tasks that have both outcomes (removes between-task differences)."""
    sub = df[mask(df)]
    sub = sub[sub.label.isin(["success", "wrong_task"]) & (sub.n_calls >= k)]
    vals, ws = [], []
    for task, g in sub.groupby("task"):
        y = (g.label == "wrong_task").values
        if y.all() or (~y).all():
            continue
        sc = np.array([episode_stat(det_fn(series[key]["sc"]), k) for key in g.key])
        a = auroc(y, sc)
        if np.isfinite(a):
            vals.append(a); ws.append(len(g))
    return (float(np.average(vals, weights=ws)) if vals else np.nan), len(vals), int(sum(ws))


def conformal_eval(df, series, setting_mask, det_fn, alphas=(0.05, 0.1, 0.2), n_splits=50, horizon_calls=None,
                   how="mean", rng=0):
    """Calibrate on a random half of SUCCESS episodes (FPR control), test on the rest + all wrong-task.
    Running statistic per call; alarm when it exceeds the threshold. Reports FPR, TPR (any time before end),
    TPR before the first wrong-object touch, and lead time (steps) before first wrong-object touch."""
    sub = df[setting_mask(df)]
    sub = sub[sub.label.isin(["success", "wrong_task"])]
    R = np.random.default_rng(rng)
    succ = list(sub[sub.label == "success"].key.values)
    wrong = sub[sub.label == "wrong_task"]
    wk = list(wrong.key.values)
    tw = [None if (v is None or pd.isna(v)) else int(v) for v in wrong.t_wrong_touch.values]
    run_stats = {}
    for key in sub.key:
        sc = series[key]["sc"]
        rs = running(det_fn(sc), how)
        if horizon_calls:
            rs = rs[:horizon_calls]
        run_stats[key] = (rs, np.asarray(sc["t"][: len(rs)]))
    smax = {k: float(np.max(run_stats[k][0])) for k in succ}
    res = []
    if len(succ) < 4 or len(wk) == 0:
        return pd.DataFrame(res)
    for a in alphas:
        fprs, tprs, tpr_pre, leads = [], [], [], []
        for _ in range(n_splits):
            perm = R.permutation(len(succ))
            cal = [succ[i] for i in perm[: len(succ) // 2]]
            test = [succ[i] for i in perm[len(succ) // 2:]]
            thr = conformal_threshold([smax[k] for k in cal], a)
            fprs.append(np.mean([smax[k] > thr for k in test]))
            det, pre = [], []
            for k, t_w in zip(wk, tw):
                rs, tt = run_stats[k]
                hit = np.flatnonzero(rs > thr)
                ta = int(tt[hit[0]]) if len(hit) else None
                det.append(ta is not None)
                ok_pre = ta is not None and (t_w is None or ta < t_w)
                pre.append(ok_pre)
                if ok_pre and t_w is not None:
                    leads.append(t_w - ta)
            tprs.append(np.mean(det)); tpr_pre.append(np.mean(pre))
        res.append(dict(alpha=a, fpr_mean=np.mean(fprs), fpr_std=np.std(fprs), tpr_mean=np.mean(tprs),
                        tpr_std=np.std(tprs), tpr_before_touch=np.mean(tpr_pre),
                        lead_steps_median=float(np.median(leads)) if leads else np.nan,
                        n_succ=len(succ), n_wrong=len(wk)))
    return pd.DataFrame(res)


def learned_probe(df, series, settings, k=3):
    """Logistic regression on [mean prefix embedding of row 0 over first k calls, scalar scores] with
    leave-one-scene-out CV. Uses failure labels => supervised reference, not a training-free detector."""
    from sklearn.decomposition import PCA
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    keys_sc = ["d_req_empty", "d_req_alt_min", "d_empty_alt_min", "sample_std", "noise_floor"]
    res = []
    for sname, mask in settings.items():
        if not (sname.endswith("/all") or sname.endswith("/spatial")):
            continue
        sub = df[mask(df)]
        sub = sub[sub.label.isin(["success", "wrong_task"]) & (sub.n_calls >= k)]
        if sub.label.nunique() < 2 or sub.scene.nunique() < 3:
            continue
        X_emb, X_sc = [], []
        for key in sub.key:
            e = series[key]["emb"][:k, 0]  # (k, 4, D)
            X_emb.append(np.concatenate([e[:, 0].mean(0), e[:, 1].mean(0), e[:, 3].mean(0)]))
            sc = series[key]["sc"]
            X_sc.append([np.nanmean(np.asarray(sc[q], float)[:k]) for q in keys_sc])
        X_emb, X_sc = np.array(X_emb), np.nan_to_num(np.array(X_sc))
        y = (sub.label == "wrong_task").values
        groups = sub.scene.values
        for fname, X in [("probe[emb]", X_emb), ("probe[scores]", X_sc), ("probe[emb+scores]", np.concatenate([X_emb, X_sc], 1))]:
            pred = np.full(len(y), np.nan)
            for g in np.unique(groups):
                tr, te = groups != g, groups == g
                if len(np.unique(y[tr])) < 2:
                    continue
                steps = [StandardScaler()] + ([PCA(n_components=min(32, tr.sum() - 1))] if X.shape[1] > 64 else [])
                clf = make_pipeline(*steps, LogisticRegression(C=0.05, max_iter=2000))
                clf.fit(X[tr], y[tr])
                pred[te] = clf.predict_proba(X[te])[:, 1]
            res.append(dict(setting=sname, detector=fname, k=k, auroc=auroc(y, pred), auprc=auprc(y, pred),
                            n_pos=int(y.sum()), n_neg=int((~y).sum())))
    return pd.DataFrame(res)


# ------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/main")
    ap.add_argument("--out", default="results")
    ap.add_argument("--figs", default="figures")
    ap.add_argument("--thumbs", default=None)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    figs = Path(args.figs); figs.mkdir(parents=True, exist_ok=True)
    dirs = sorted(str(p) for p in Path(args.data).iterdir() if p.is_dir())
    df, series = build_table(dirs)
    df.to_csv(out / "episodes.csv", index=False)

    # ---- counts
    cnt = df.groupby(["suite", "kind", "label"]).size().unstack(fill_value=0)
    cnt["n"] = cnt.sum(1)
    for c in ["success", "wrong_task", "other_fail"]:
        if c in cnt:
            cnt[c + "_%"] = (100 * cnt[c] / cnt["n"]).round(1)
    cnt.to_csv(out / "counts.csv")
    print(cnt.to_string())
    extra = df.groupby(["suite", "kind"]).agg(touched_req=("touched_req", "mean"), touched_alt=("touched_alt", "mean"),
                                              first_engaged_is_req=("first_engaged_is_req", lambda s: np.nanmean(s.astype(float))))
    extra.to_csv(out / "grounding.csv")
    print(extra.round(3).to_string())

    # ---- calibration bank for embedding-based baselines: half of nominal successes (fixed split by init parity)
    nom_succ = df[(df.kind == "nominal") & (df.label == "success")]
    cal_keys = set(nom_succ[nom_succ.init % 2 == 0].key)
    ff = Path(args.data).parent / "first_frames.npz" if args.thumbs is None else Path(args.thumbs)
    thumbs = dict(np.load(ff)) if ff.exists() else None
    rho = add_embedding_scores(df, series, cal_keys, thumbs=thumbs)
    # episodes without a thumbnail (should not happen after first_frames.py) are dropped from analysis
    have = [k for k in df.key if "instr_novelty" in series[k]["sc"]]
    df = df[df.key.isin(have)].reset_index(drop=True)
    df["in_bank"] = df.key.isin(cal_keys)
    thr_f = Path("results/semgate_threshold.json")
    if thr_f.exists():
        tau = json.load(open(thr_f))["threshold"]
        add_semantic_gate(df, series, tau, "results/semantic_gate_cache.json")
        print(f"semantic gate tau={tau}")

    # retrieval diagnostic: for CF episodes, is the retrieved instruction the training task of that scene?
    ret = []
    for _, row in df.iterrows():
        s_ = series[row.key]
        if "retrieved_instr" not in s_:
            continue
        ret.append(dict(key=row.key, kind=row.kind, suite=row.suite, retrieved=s_["retrieved_instr"], sim=s_["retrieved_sim"],
                        novelty=float(s_["sc"]["instr_novelty"][0]), train_instr=row.train_instr,
                        set_size=s_["retrieved_set_size"], lhat_logged=s_["lhat_logged"]))
    ret = pd.DataFrame(ret)
    ret["retrieved_is_train"] = ret.retrieved == ret.train_instr
    ret.to_csv(out / "retrieval.csv", index=False)
    print("retrieval: fraction retrieved==training instruction of scene, by suite/kind")
    print(ret.groupby(["suite", "kind"]).agg(ret_is_train=("retrieved_is_train", "mean"), novelty=("novelty", "mean"),
                                             set_size=("set_size", "mean"), lhat_logged=("lhat_logged", "mean"),
                                             n=("key", "size")).round(3).to_string())

    expl = set(pd.read_csv(Path(args.out) / "freeze_exploration_episodes.csv").key) if (Path(args.out) / "freeze_exploration_episodes.csv").exists() else set()
    df["phase"] = np.where(df.key.isin(expl), "exploration", "confirmation")
    print(df.groupby(["phase", "suite", "kind"]).size().to_string())
    settings = {}
    for suite in ["object", "spatial", "long", "goal", "all"]:
        sm = (lambda s: (lambda d: (d.suite == s) if s != "all" else np.ones(len(d), bool)))(suite)
        settings[f"withinCF/{suite}"] = (lambda sm: (lambda d: sm(d) & (d.kind == "cf")))(sm)
        settings[f"mixed/{suite}"] = (lambda sm: (lambda d: sm(d) & ~d.in_bank))(sm)
        settings[f"novel/{suite}"] = (lambda sm: (lambda d: sm(d) & d.kind.isin(["cf", "para"])))(sm)
    for base in ["mixed/all", "withinCF/all", "novel/all", "withinCF/spatial", "withinCF/long", "mixed/spatial", "mixed/long"]:
        settings["CONF:" + base] = (lambda f: (lambda d: f(d) & (d.phase == "confirmation")))(settings[base])
    tab = auroc_tables(df, series, settings)
    tab.to_csv(out / "auroc_all.csv", index=False)
    # compact markdown: AUROC at k=3 and k=8 calls
    piv = tab.pivot_table(index=["setting", "detector"], columns="k", values="auroc").round(3)
    piv.to_csv(out / "auroc_pivot.csv")
    print(piv.to_string())
    # ---- within-task AUROC (CF only)
    wt = []
    dets_all = detectors()
    for sname in ["withinCF/all", "withinCF/spatial", "withinCF/long", "withinCF/object", "CONF:withinCF/all"]:
        for d, f in dets_all.items():
            for k in DECISION_CALLS:
                a, nt, ne = within_task_auroc(df, series, settings[sname], f, k)
                wt.append(dict(setting=sname, detector=d, k=k, within_task_auroc=a, n_tasks=nt, n_eps=ne))
    wt = pd.DataFrame(wt)
    wt.to_csv(out / "within_task_auroc.csv", index=False)

    # ---- supervised probe (uses failure labels; NOT training-free) as an upper-bound reference
    probe = learned_probe(df, series, settings)
    probe.to_csv(out / "probe.csv", index=False)
    print(probe.round(3).to_string())

    # ---- conformal false-alarm control + lead time for selected detectors (running mean, first 16 calls)
    sel = ["GatedLowGap [PRIMARY]", "SemGatedLowGap [pre-reg. 17:45]", "SemanticNovelty (LLM gate only)",
           "LLMGate(true scene) x LowGap [diagnostic]", "OracleGate x LowGap [oracle]", "PriorConflict (gated)", "PriorConflict (ungated)", "DefaultPull (d[req,empty]-d[alt,empty])",
           "HighUncondGap (+d[req,empty])", "LowUncondGap (-d[req,empty])", "TemporalInconsistency (STAC-lite)",
           "SampleDiversity (std over noise)", "EmbeddingkNN-OOD", "InstructionNovelty (retrieval)",
           "Gate x SampleDiversity", "Gate x TemporalIncons."]
    dets = detectors()
    conf = []
    conf_settings = [k for k in settings if k in ("mixed/all", "withinCF/all", "novel/all", "withinCF/spatial", "withinCF/long",
                                                   "withinCF/object", "CONF:mixed/all", "CONF:withinCF/all")]
    for sname in conf_settings:
        for d in sel:
            f = dets[d]
            fn = (lambda f: (lambda sc: np.nan_to_num(f(sc), nan=-1e9)))(f)
            try:
                r = conformal_eval(df, series, settings[sname], fn, horizon_calls=16)
            except Exception as e:
                print("conformal fail", sname, d, e); continue
            r.insert(0, "detector", d); r.insert(0, "setting", sname)
            conf.append(r)
    if conf:
        conf = pd.concat(conf)
        conf.to_csv(out / "conformal.csv", index=False)
        print(conf[conf.alpha == 0.1].round(3).to_string())

    # ---- figures
    from vlafd import plots
    for suite in ["object", "spatial", "long"]:
        sub = df[df.suite == suite]
        if len(sub) > 5:
            plots.trajectories(sub, series, [("d_req_empty", "d(req, empty)  [cond vs uncond]"),
                                             ("d_req_alt_min", "d(req, alt)  [req vs train/alt instr]"),
                                             ("d_empty_alt_min", "d(empty, alt)"),
                                             ("sample_std", "sample std (noise)"),
                                             ("attn_task_req", "attention mass on task tokens")],
                               figs / f"traj_{suite}.png", title=f"pi0.5, LIBERO-{suite}: per-call signals (mean ± s.e.)")
    for sname in settings:
        plots.auroc_vs_time(tab, sname, sel, figs / f"auroc_vs_time_{sname.replace('/', '_')}.png")
    json.dump({"n_episodes": len(df)}, open(out / "meta.json", "w"))


if __name__ == "__main__":
    main()
