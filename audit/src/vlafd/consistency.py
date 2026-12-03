"""Round 3: semantic-behavioural consistency test at the first policy call, from the decode-v2 chunks.

The policy should be invariant exactly where the semantics are:
  novel branch      InvScene = -min_{j in S(scene)} d_j   (high = the new request is treated like a trained task of the scene)
                    InvRetr  = -min_{j in R} d_j          (R = pixel-retrieved instruction set, round2.prepare)
  equivalent branch EqDist   = d_{j*}, j* = argmax_{j in S(scene)} P(same | request, l_j)  (7B judge, cache only)
with d_j = features.chunk_dist(chunk[requested], chunk[training instruction j]) at the first observation, same noise
(decode v2 file: rows [requested, "", 40 training instructions]; mean over noise repetitions if n_noise > 1).

S(scene) (metadata regime): LIBERO-Object / LIBERO-Spatial layouts -> {train_instr}; LIBERO-Goal scene -> the 10
LIBERO-Goal instructions; LIBERO-10 scenes -> LIBERO-10 instructions whose BDDL file has the same scene prefix
(e.g. LIVING_ROOM_SCENE2). CF-Long tasks inherit the scene of their source (specs.LONG_ALT; 07/08/10 -> Goal scene).

Evaluation (k=1 only; targets outcome_strict and ground) on the episodes with a decode entry and a finite value of every
detector (common episode set), via round2.auroc_table / round2.early_conformal.
Writes results/round3/consistency_<out_tag>_{auroc,conformal,episodes}.csv and _meta.json.
Usage: python -m vlafd.consistency --tag pi05 --decode data/decode2_pi05.npz [--tau7 X] [--judge p|sym] [--out_tag T]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from vlafd import round2 as R2
from vlafd import specs as S
from vlafd.semantic_gate import SemanticGate

POLICIES = {"pi05": "data/main", "smolvla": "data/smolvla", "pi0": "data/pi0"}
SCENE_PREFIX = re.compile(r"^([A-Z_]+_SCENE\d+)_")


# ------------------------------------------------------------------------------------------------ scene -> S(scene)
def scene_instruction_sets(df):
    """scene id (df.scene, as built by analyze.build_table) -> sorted list of trained instructions S(scene).
    Raises if an Object/Spatial scene's train_instr does not match its BDDL file."""
    goal = sorted(S.lang_from_fname(f) for f in os.listdir(S.BDDL_ROOT / "libero_goal") if f.endswith(".bddl"))
    l10 = sorted(f for f in os.listdir(S.BDDL_ROOT / "libero_10") if f.endswith(".bddl"))
    out = {}
    for scene, g in df.groupby("scene"):
        if scene == "libero_goal_scene":
            out[scene] = goal
            continue
        folder, fname = scene.split("/", 1)
        if folder in ("libero_object", "libero_spatial"):
            tr = set(g.train_instr.dropna())
            assert tr == {S.lang_from_fname(fname)}, (scene, tr)
            out[scene] = sorted(tr)
        elif folder == "libero_10":
            pre = SCENE_PREFIX.match(fname).group(1)
            out[scene] = sorted(S.lang_from_fname(f) for f in l10 if SCENE_PREFIX.match(f).group(1) == pre)
        else:
            raise ValueError(f"unknown scene {scene}")
    return out


def scene_label(scene):
    if scene == "libero_goal_scene":
        return "LIBERO-Goal scene"
    folder, fname = scene.split("/", 1)
    if folder == "libero_10":
        return f"libero_10/{SCENE_PREFIX.match(fname).group(1)}"
    return scene.replace(".bddl", "")


# ------------------------------------------------------------------------------------------------ scores
def add_consistency_scores(df, series, dreq, train_list, Sets, judge, sym=False):
    """Per-call keys (constant over calls; NaN without a decode entry): d_scene_min, d_retr_min, d_train_dec, eq_dist.
    Returns (per-episode info table, missing-judge-pair table)."""
    idx = {t: i for i, t in enumerate(train_list)}
    rows, miss = [], []
    for r in df.itertuples():
        sc = series[r.key]["sc"]
        K = len(sc["t"])
        Sset = Sets[r.scene]
        R = list(series[r.key].get("retrieved_set", []))
        info = dict(key=r.key, scene_S=scene_label(r.scene), n_S=len(Sset), req_in_S=r.req_instr in Sset,
                    n_R=len(R), n_R_not_in_40=sum(t not in idx for t in R), has_decode=r.key in dreq)
        # equivalent branch: j* by judge probability (cache only; missing pairs are counted, never guessed)
        if r.req_instr in Sset:
            jstar, how = r.req_instr, "req_in_S"
        elif len(Sset) == 1:
            jstar, how = Sset[0], "single_S"
        else:
            ps = {l: judge.cached(r.req_instr, l, sym=sym) for l in Sset}
            m = [l for l, p in ps.items() if p is None]
            for l in m:
                miss.append(dict(key=r.key, kind=r.kind, suite=r.suite, scene_S=info["scene_S"], request=r.req_instr,
                                 instr=l))
            if m:
                jstar, how = None, f"missing_{len(m)}_of_{len(Sset)}"
            else:
                jstar = max(Sset, key=lambda l: ps[l])
                how = f"argmax_p={ps[jstar]:.4g}"
        info.update(eq_jstar=jstar, eq_jstar_how=how)
        if r.key in dreq:
            d = dreq[r.key].astype(np.float64).mean(0)  # (40,)
            dS = np.array([d[idx[t]] for t in Sset])
            dR = np.array([d[idx[t]] for t in R if t in idx])
            info.update(d_scene_min=float(dS.min()), scene_argmin=Sset[int(np.argmin(dS))],
                        d_retr_min=float(dR.min()) if len(dR) else np.nan,
                        d_train_dec=float(d[idx[r.train_instr]]) if r.train_instr in idx else np.nan,
                        eq_dist=float(d[idx[jstar]]) if jstar is not None else np.nan)
        else:
            info.update(d_scene_min=np.nan, scene_argmin=None, d_retr_min=np.nan, d_train_dec=np.nan, eq_dist=np.nan)
        for k_ in ["d_scene_min", "d_retr_min", "d_train_dec", "eq_dist"]:
            sc[k_] = np.full(K, info[k_])
        info["d_req_train_logged_c1"] = float(np.asarray(sc["d_req_train"], float)[0])
        rows.append(info)
    return pd.DataFrame(rows), pd.DataFrame(miss, columns=["key", "kind", "suite", "scene_S", "request", "instr"])


def detectors(base):
    g = R2.gated
    inv_scene = lambda sc: -sc["d_scene_min"]  # noqa: E731
    inv_retr = lambda sc: -sc["d_retr_min"]  # noqa: E731
    inv_train = lambda sc: -sc["d_req_train"]  # noqa: E731
    low_gap = lambda sc: -sc["d_req_empty"]  # noqa: E731
    return {
        "InvScene": inv_scene,
        "InvRetr": inv_retr,
        "InvTrain": base["InvTrain"],
        "InvTrain[decode noise]": lambda sc: -sc["d_train_dec"],  # diagnostic: InvTrain recomputed from the decode chunks
        "LowUncondGap": base["LowUncondGap"],
        "Oracle x InvScene": g("oracle_novel", inv_scene),
        "TrueScene+LLM7B x InvScene": g("llm7_novel_true", inv_scene),
        "Retrieval+LLM7B x InvRetr": g("llm7_novel", inv_retr),
        "TrueScene+LLM7B x InvTrain": g("llm7_novel_true", inv_train),
        "Retrieval+LLM7B x LowGap": g("llm7_novel", low_gap),
        "Oracle x InvTrain": g("oracle_novel", inv_train),
    }


def agreement(info):
    """-InvScene (decode) vs logged first-call d_req_train on CF episodes, single-instruction scenes (|S|=1), per suite;
    plus decode d(train_instr) vs logged for all CF episodes (pure noise / re-simulation check)."""
    out = []
    for name, col, sel in [("single_S: d_scene_min vs logged", "d_scene_min", lambda x: x.n_S == 1),
                           ("all CF: d_train_dec vs logged", "d_train_dec", lambda x: x.n_S >= 1)]:
        x = info[(info.kind == "cf") & sel(info) & info.has_decode]
        for su, g in list(x.groupby("suite")) + [("all", x)]:
            a, b = g[col].values, g.d_req_train_logged_c1.values
            ok = np.isfinite(a) & np.isfinite(b)
            a, b = a[ok], b[ok]
            if len(a) < 3:
                out.append(dict(check=name, suite=su, n=int(len(a))))
                continue
            out.append(dict(check=name, suite=su, n=int(len(a)), pearson=float(stats.pearsonr(a, b)[0]),
                            spearman=float(stats.spearmanr(a, b)[0]), median_abs_diff=float(np.median(np.abs(a - b))),
                            median_logged=float(np.median(b)), median_decode=float(np.median(a)),
                            frac_argmin_not_train=float(np.mean(g.scene_argmin.values[ok] != g.train_instr.values[ok]))))
    return pd.DataFrame(out)


def eq_describe(info):
    """EqDist distribution (median, IQR) by kind / suite / outcome."""
    rows = []
    x = info[info.has_decode]
    for (kd, su, lab), g in x.groupby(["kind", "suite", "label_strict"]):
        v = g.eq_dist.values
        f = v[np.isfinite(v)]
        rows.append(dict(kind=kd, suite=su, label_strict=lab, n=int(len(v)), n_finite=int(len(f)),
                         median=float(np.median(f)) if len(f) else np.nan,
                         q25=float(np.quantile(f, 0.25)) if len(f) else np.nan,
                         q75=float(np.quantile(f, 0.75)) if len(f) else np.nan,
                         max=float(f.max()) if len(f) else np.nan))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, choices=list(POLICIES))
    ap.add_argument("--decode", required=True, help="decode v2 file (copy it first if it is still being written)")
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--tau7", type=float, default=None, help="override tau7 (default: results/semgate_threshold_7b.json)")
    ap.add_argument("--judge", choices=["p", "sym"], default="p", help="EqDist argmax: one-order P(same|req,l) or symmetric")
    ap.add_argument("--n_boot", type=int, default=300)
    ap.add_argument("--out_tag", default=None, help="output name (default <tag>, or <tag>_tau7-<v> with --tau7)")
    args = ap.parse_args()
    tau7 = args.tau7 if args.tau7 is not None else R2.default_tau7()
    out_tag = args.out_tag or (args.tag if args.tau7 is None else f"{args.tag}_tau7-{args.tau7:g}")
    out = Path("results/round3")
    out.mkdir(parents=True, exist_ok=True)
    pre = out / f"consistency_{out_tag}"

    df, series, _ = R2.prepare(POLICIES[args.tag], args.thumbs, tau7)
    Sets = scene_instruction_sets(df)
    print("\n=== scene -> S(scene) ===")
    for sc_, Sl in sorted(Sets.items(), key=lambda kv: scene_label(kv[0])):
        sub = df[df.scene == sc_]
        kinds = ",".join(f"{k}:{n}" for k, n in sub.groupby(["kind", "suite"]).size().items())
        print(f"{scene_label(sc_)}  |S|={len(Sl)}  episodes[{kinds}]")
        for l in Sl:
            print(f"      - {l}")

    dec, dreq, train_list = R2.load_decode(args.decode)
    assert len(train_list) == 40, len(train_list)
    for Sl in Sets.values():
        assert set(Sl) <= set(train_list), set(Sl) - set(train_list)
    judge = SemanticGate(R2.CACHE7, model=R2.LLM7)  # used only through .cached() (never loads the model)
    info, miss = add_consistency_scores(df, series, dreq, train_list, Sets, judge, sym=args.judge == "sym")
    info = info.merge(df[["key", "kind", "suite", "task", "seed", "init", "req_instr", "train_instr", "label_strict",
                          "ground", "in_bank", "n_calls"]], on="key")
    info.to_csv(f"{pre}_episodes.csv", index=False)

    meta = dict(tag=args.tag, out_tag=out_tag, decode=args.decode, tau7=tau7,
                tau7_source="--tau7" if args.tau7 is not None else str(R2.THR7_FILE), judge=args.judge,
                n_episodes=int(len(df)), n_decode_entries_in_file=int(len(dec)),
                n_decode_entries_matched=int(info.has_decode.sum()))
    meta["partial"] = bool(meta["n_decode_entries_matched"] < len(df))
    meta["decode_coverage_by_kind_suite"] = {f"{k}/{s}": f"{int(g.has_decode.sum())}/{len(g)}"
                                             for (k, s), g in info.groupby(["kind", "suite"])}
    meta["scene_sets"] = {scene_label(k): v for k, v in Sets.items()}
    meta["n_R_not_in_40_total"] = int(info.n_R_not_in_40.sum())
    # missing judge pairs (EqDist only; the gate pairs are checked by prepare in cache-only mode)
    meta["eq_missing_pairs_unique"] = int(len(miss.drop_duplicates(["request", "instr"]))) if len(miss) else 0
    meta["eq_missing_episodes"] = int(miss.key.nunique()) if len(miss) else 0
    meta["eq_missing_by_kind_suite_scene"] = [
        dict(kind=k, suite=s, scene_S=sl, n_episodes=int(g.key.nunique()),
             n_pairs_unique=int(len(g.drop_duplicates(["request", "instr"]))), n_requests=int(g.request.nunique()))
        for (k, s, sl), g in miss.groupby(["kind", "suite", "scene_S"])] if len(miss) else []
    miss.to_csv(f"{pre}_missing_judge_pairs.csv", index=False)
    meta["eq_jstar_how_counts"] = info.eq_jstar_how.str.replace(r"=.*", "", regex=True).str.replace(
        r"missing_\d+_of_\d+", "missing", regex=True).value_counts().to_dict()
    meta["eq_needed_episodes_by_kind"] = info[(~info.req_in_S) & (info.n_S > 1)].groupby("kind").size().to_dict()
    print("\n=== decode coverage ===", meta["decode_coverage_by_kind_suite"], "partial:", meta["partial"])
    print("EqDist j* source:", meta["eq_jstar_how_counts"])
    print("missing judge pairs (unique):", meta["eq_missing_pairs_unique"], "episodes:", meta["eq_missing_episodes"])
    for r in meta["eq_missing_by_kind_suite_scene"]:
        print("   ", r)

    ag = agreement(info)
    ag.to_csv(f"{pre}_agreement.csv", index=False)
    meta["agreement"] = ag.to_dict("records")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    pd.set_option("display.max_rows", 500)
    print("\n=== agreement: decode first-call distance vs logged d_req_train (call 1), CF ===")
    print(ag.round(4).to_string(index=False))

    eq = eq_describe(info)
    eq.to_csv(f"{pre}_eqdist.csv", index=False)
    meta["eqdist"] = eq.to_dict("records")
    print("\n=== EqDist (descriptive) ===")
    print(eq.round(4).to_string(index=False))

    # ---- evaluation on the common episode set (decode entry and every detector finite at k=1)
    base, _ = R2.detectors_r2()
    dets = detectors(base)
    from vlafd.analyze import episode_stat
    fin = np.array([all(np.isfinite(episode_stat(f(series[k]["sc"]), 1)) for f in dets.values()) for k in df.key])
    dsub = df[fin & df.key.isin(set(info.key[info.has_decode]))].reset_index(drop=True)
    meta["n_eval_common"] = int(len(dsub))
    meta["n_decoded_dropped_nonfinite"] = int(info.has_decode.sum() - len(dsub))
    print(f"\ncommon evaluation set: {len(dsub)} episodes ({meta['n_decoded_dropped_nonfinite']} decoded episodes dropped "
          f"for a non-finite detector)")
    sets = R2.settings_r2()
    tabs, ecs = [], []
    for target in ["outcome_strict", "ground"]:
        tab = R2.auroc_table(dsub, series, dets, sets, ks=(1,), n_boot=args.n_boot, target=target)
        tabs.append(tab)
        ecs.append(R2.early_conformal(dsub, series, dets, sets, list(dets), ks=(1,), alphas=(0.1,), target=target))
    tab = pd.concat(tabs, ignore_index=True)
    ec = pd.concat(ecs, ignore_index=True)
    tab["partial"] = meta["partial"]
    ec["partial"] = meta["partial"]
    tab.to_csv(f"{pre}_auroc.csv", index=False)
    ec.to_csv(f"{pre}_conformal.csv", index=False)
    cols = ["mixed", "novel(CF+para)", "withinCF/all", "withinCF/object", "withinCF/spatial", "withinCF/long"]
    for target in ["outcome_strict", "ground"]:
        t = tab[tab.target == target]
        t = t.assign(v=t.auroc.map(lambda v: f"{v:.3f}") + " (" + t.n_pos.astype(str) + "/" + t.n_neg.astype(str) + ")")
        piv = t.pivot(index="detector", columns="setting", values="v")
        print(f"\n=== {'PARTIAL DATA ' if meta['partial'] else ''}AUROC k=1 target={target} (n_pos/n_neg) ===")
        print(piv.reindex(index=list(dets), columns=[c for c in cols if c in piv]).to_string())
        e = ec[ec.target == target]
        if len(e):
            print(f"--- conformal k=1 a=0.1 target={target} ---")
            print(e[e.setting.isin(["mixed", "novel(CF+para)", "withinCF/all"])][
                ["setting", "detector", "fpr", "tpr", "tpr_before_touch", "n_neg", "n_pos"]].round(3).to_string(index=False))
    json.dump(meta, open(f"{pre}_meta.json", "w"), indent=1, default=str)
    print("CONSISTENCY_DONE", pre)


if __name__ == "__main__":
    main()
