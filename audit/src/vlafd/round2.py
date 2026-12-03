"""Round-2 analysis: better gates (LLM judge size, DecodedDefault) and per-observation self-normalization
(GroundingZ) of the cond-uncond gap, for one policy. Writes results/round2/<tag>/.

Inputs: rollout logs (data/<policy>), first-frame thumbnails (retrieval gate), the decode profiles from
vlafd.decode_default (40 training instructions + request + empty at the first observation), LLM thresholds.
Usage: python -m vlafd.round2 --data data/main --tag pi05 --decode data/decode_pi05.npz
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd.analyze import add_embedding_scores, add_semantic_gate, build_table, episode_stat
from vlafd.metrics import auroc, conformal_threshold
from vlafd.semantic_gate import SemanticGate
from vlafd.summarize import boot_ci

LLM7 = "Qwen/Qwen2.5-7B-Instruct"


def add_llm_gate(df, series, tau, cache, model, prefix):
    """Same gate logic as analyze.add_semantic_gate, for another judge model; adds <prefix>_p, <prefix>_novel
    (retrieved set) and <prefix>_novel_true (true scene training instruction)."""
    g = SemanticGate(cache, model=model)
    instr_of = dict(zip(df.key, df.req_instr))
    train_of = dict(zip(df.key, df.train_instr))
    for key in df.key:
        s = series[key]
        sc = s["sc"]
        K = len(sc["t"])
        req = instr_of[key]
        ps = [g.p_same(req, t) for t in s.get("retrieved_set", [])]
        pmax = max(ps) if ps else 0.0
        sc[f"{prefix}_p"] = np.full(K, pmax)
        sc[f"{prefix}_novel"] = np.full(K, float(pmax < tau))
        tr = train_of.get(key)
        p_true = g.p_same(req, tr) if isinstance(tr, str) else 0.0
        sc[f"{prefix}_p_true"] = np.full(K, p_true)
        sc[f"{prefix}_novel_true"] = np.full(K, float(p_true < tau))
    g.save()
    release_gpu(g)


def release_gpu(g):
    """Free the judge's GPU memory (the decode job needs it)."""
    if getattr(g, "model", None) is not None:
        import gc

        import torch
        g.model = None
        gc.collect()
        torch.cuda.empty_cache()


def add_label_strict(df):
    """Strict outcome label (round 2; features.label_episode's `label` is left unchanged):
    success only if label=='success' and the first engaged object is not a non-requested one (ground!='wrong');
    wrong_task if label=='wrong_task' or (label=='success' and ground=='wrong'); otherwise other_fail."""
    succ = (df.label == "success") & (df.ground != "wrong")
    wrong = (df.label == "wrong_task") | ((df.label == "success") & (df.ground == "wrong"))
    df["label_strict"] = np.where(succ, "success", np.where(wrong, "wrong_task", "other_fail"))
    return df


def add_inv_train(df, series):
    """[exploratory r2] invariance test against the scene's trained instruction: per call, d_req_train = distance between
    the requested-instruction chunk (row 0) and the chunk of the logged row whose task string equals the episode's
    train_instr (from sc['d_rows_req'], K x n_shared). 0 by construction if train_instr == request (nominal, Goal);
    NaN if train_instr is not among the logged rows. Returns a per-episode availability table."""
    instr_of = dict(zip(df.key, df.req_instr))
    train_of = dict(zip(df.key, df.train_instr))
    info = []
    for key in df.key:
        sc = series[key]["sc"]
        K = len(sc["t"])
        tr, req = train_of.get(key), instr_of[key]
        rows = list(sc["row_tasks"])
        if isinstance(tr, str) and tr == req:
            v, how = np.zeros(K), "train==req"
        elif isinstance(tr, str) and tr in rows[1:]:
            j = rows.index(tr, 1)
            v, how = np.asarray(sc["d_rows_req"][:, j], float), f"row{j}"
        else:
            v, how = np.full(K, np.nan), "not_logged"
        sc["d_req_train"] = v
        info.append(dict(key=key, inv_train_source=how))
    return pd.DataFrame(info)


GATE_KEYS = {"Oracle": "oracle_novel", "TrueScene+LLM7B": "llm7_novel_true", "TrueScene+LLM1.5B": "sem_novel_truescene",
             "Retrieval+LLM7B": "llm7_novel", "Retrieval+LLM1.5B": "sem_novel", "Retrieval+string": "gate_novel",
             "DecodedDefault+string": "dd_novel"}


def gate_table(df, series):
    """Fraction of episodes flagged 'novel' by every available gate, by kind x suite (goal = nominal LIBERO-Goal)."""
    grp = np.where((df.kind == "nominal") & (df.suite == "goal"), "goal-nominal", df.kind)
    rows = []
    for gname, gk in GATE_KEYS.items():
        vals = np.array([float(np.asarray(series[k]["sc"][gk], float)[0]) if gk in series[k]["sc"] else np.nan
                         for k in df.key])
        for (g_, su), idx in pd.Series(range(len(df))).groupby([grp, df.suite.values]):
            v = vals[idx.values]
            ok = np.isfinite(v)
            rows.append(dict(gate=gname, gate_key=gk, group=g_, suite=su, n=int(len(v)), n_finite=int(ok.sum()),
                             frac_novel=float(v[ok].mean()) if ok.any() else np.nan))
        for g_ in np.unique(grp):
            v = vals[grp == g_]
            ok = np.isfinite(v)
            rows.append(dict(gate=gname, gate_key=gk, group=g_, suite="all", n=int(len(v)), n_finite=int(ok.sum()),
                             frac_novel=float(v[ok].mean()) if ok.any() else np.nan))
    return pd.DataFrame(rows)


def load_decode(path):
    """Read a decode file, v1 or v2 (see vlafd.decode_default). Returns (dec, dreq, train_list):
    dec[key] = (n_noise, 41) distances to the empty row for rows [requested, 40 training instructions] (v1 layout,
    consumed by add_decode); dreq[key] = (n_noise, 40) distances of the training rows to the requested row (v2 only,
    else empty dict); train_list = the 40 training instructions in row order.
    v2: chunks (42, 50, 7) or (n_noise, 42, 50, 7) float16, rows [requested, "", 40 training]; the distances are
    recomputed from the chunks with vlafd.features.chunk_dist (float32), as in v1."""
    from vlafd.features import chunk_dist

    raw = dict(np.load(path))
    rows = json.load(open(str(path).replace(".npz", "_instructions.json")))
    if not raw:
        return {}, {}, (rows[2:] if rows and rows[0] == "<REQUESTED>" else rows)
    v = next(iter(raw.values()))
    if v.ndim == 2 and v.shape[-1] == 41:  # v1
        assert len(rows) == 40
        return raw, {}, rows
    assert rows[:2] == ["<REQUESTED>", ""] and len(rows) == 42, rows[:3]
    dec, dreq = {}, {}
    for key, C in raw.items():
        C = C.astype(np.float32)
        if C.ndim == 3:
            C = C[None]
        de = np.stack([chunk_dist(C[j], C[j, 1][None]) for j in range(len(C))])  # (n_noise, 42)
        dr = np.stack([chunk_dist(C[j], C[j, 0][None]) for j in range(len(C))])
        dec[key] = de[:, [0] + list(range(2, 42))]
        dreq[key] = dr[:, 2:]
    return dec, dreq, rows[2:]


def add_decode_req_dist(df, series, dreq, train_list):
    """STUB (later rounds: invariance test against *retrieved* instructions): stores, per decoded episode,
    series[key]['dec_d_req'] = {training instruction: d(a_instr, a_requested)} at the first observation (mean over noise
    repetitions). No detector uses it yet."""
    n = 0
    for key in df.key:
        if key in dreq:
            series[key]["dec_d_req"] = dict(zip(train_list, dreq[key].astype(np.float64).mean(0)))
            n += 1
    return n


def add_decode(df, series, dec, train_list, margin=None):
    """GroundingZ (pre-registered, round 2) + DecodedDefault gate (pre-registered B1) from decode profiles."""
    instr_of = dict(zip(df.key, df.req_instr))
    train_of = dict(zip(df.key, df.train_instr))
    info = []
    for key in df.key:
        sc = series[key]["sc"]
        K = len(sc["t"])
        if key not in dec:  # no decode entry: excluded (NaN) from every decode-based detector
            for n in ["gz", "grank", "dec_req", "dec_med", "gz_logged"]:
                sc[n] = np.full(K, np.nan)
            continue
        v = dec[key].astype(np.float64).mean(0)
        dreq, prof = v[0], v[1:]
        keep = np.array([t != instr_of[key] for t in train_list])
        p = prof[keep]
        med = np.median(p)
        mad = 1.4826 * np.median(np.abs(p - med))
        sc["gz"] = np.full(K, (dreq - med) / (mad + 1e-3))
        sc["grank"] = np.full(K, float(np.mean(p < dreq)))
        sc["dec_req"] = np.full(K, dreq)
        sc["dec_med"] = np.full(K, med)
        # logged first-call gap normalized by the decode profile (variant: uses the executed-noise gap)
        sc["gz_logged"] = np.full(K, (sc["d_req_empty"][0] - med) / (mad + 1e-3))
        tr = train_of.get(key)
        order = np.argsort(prof)
        rank_train = int(np.flatnonzero(np.array(train_list)[order] == tr)[0]) + 1 if tr in train_list else np.nan
        gap_to_min = float(prof[train_list.index(tr)] - prof.min()) if tr in train_list else np.nan
        series[key]["dec_prof"] = prof
        info.append(dict(key=key, rank_train=rank_train, gap_train_to_min=gap_to_min,
                         argmin_instr=train_list[int(np.argmin(prof))]))
    return pd.DataFrame(info)


def decoded_default_gate(df, series, info, train_list, cover=0.95):
    """B1 as pre-registered: D = {i: d_i <= min + m}; m = smallest margin with the training instruction in D for
    `cover` of nominal bank episodes (label-free). Gate novel iff request not in D (string match)."""
    bank = df[df.in_bank & (df.kind == "nominal") & (df.suite != "goal")]
    have = set(info.key) if len(info) else set()
    g = info.set_index("key").loc[[k for k in bank.key if k in have]] if have else info
    gaps = g.gap_train_to_min.values if len(g) else np.array([])
    n_cal = int(np.isfinite(gaps).sum())
    if n_cal == 0:
        # no decoded nominal bank episode: the margin cannot be calibrated -> the gate is unavailable (no dd_novel key,
        # so every detector that uses it is omitted instead of being filled with a constant)
        print("DecodedDefault gate: no decoded nominal bank episodes -> margin not calibrated, gate omitted")
        return np.nan, np.nan, 0
    m = float(np.nanquantile(gaps, cover))
    instr_of = dict(zip(df.key, df.req_instr))
    sizes = []
    for key in df.key:
        sc = series[key]["sc"]
        K = len(sc["t"])
        prof = series[key].get("dec_prof")
        if prof is None:
            sc["dd_novel"] = np.full(K, np.nan)
            continue
        D = {train_list[i] for i in np.flatnonzero(prof <= prof.min() + m)}
        sizes.append(len(D))
        sc["dd_novel"] = np.full(K, float(instr_of[key] not in D))
    return m, (float(np.mean(sizes)) if sizes else np.nan), n_cal


def gated(gate_key, score):
    """score if the gate says novel, -1e3 if it says seen. A NaN gate or a NaN score (e.g. no decode entry) gives NaN,
    i.e. the episode is excluded. A missing gate key raises KeyError; detectors_r2 omits such detectors beforehand."""
    def f(sc):
        g = np.asarray(sc[gate_key], float)
        s = np.asarray(score(sc), float)
        out = np.where(g > 0, s, -1e3)
        return np.where(np.isfinite(g) & np.isfinite(s), out, np.nan)
    return f


def detectors_r2(avail=None):
    """name -> per-call score fn. `avail`: per-call keys present for every episode; a detector whose inputs are not all
    available is omitted (returned in the second value) instead of being evaluated on a fill value."""
    low_gap = lambda sc: -sc["d_req_empty"]  # noqa: E731
    low_gz = lambda sc: -sc["gz"]  # noqa: E731
    low_rank = lambda sc: -sc["grank"]  # noqa: E731
    d = {
        "LowUncondGap": (low_gap, ["d_req_empty"]),
        "LowGroundingZ [pre-reg. r2]": (low_gz, ["gz"]),
        "LowGroundingRank [r2 secondary]": (low_rank, ["grank"]),
        "LowGroundingZ (logged gap) [r2 variant]": (lambda sc: -sc["gz_logged"], ["gz_logged"]),
        "LowDecodeGap (decode noise, unnormalized)": (lambda sc: -sc["dec_req"], ["dec_req"]),
        "SampleDiversity": (lambda sc: sc["sample_std"], ["sample_std"]),
        "EmbeddingkNN-OOD": (lambda sc: sc["emb_knn_ood"], ["emb_knn_ood"]),
        "AltAmbiguity": (lambda sc: -sc["d_req_alt_min"], ["d_req_alt_min"]),
        "InvTrain": (lambda sc: -sc["d_req_train"], ["d_req_train"]),  # [exploratory r2]
    }
    inv_train = lambda sc: -sc["d_req_train"]  # noqa: E731
    for gname, gk in [("Oracle", "oracle_novel"), ("TrueScene+LLM7B", "llm7_novel_true"),
                      ("TrueScene+LLM1.5B", "sem_novel_truescene")]:
        d[f"{gname} x InvTrain"] = (gated(gk, inv_train), [gk, "d_req_train"])  # [exploratory r2]
    gates = {
        "Oracle": "oracle_novel",
        "TrueScene+LLM7B": "llm7_novel_true",
        "TrueScene+LLM1.5B": "sem_novel_truescene",
        "Retrieval+LLM7B": "llm7_novel",
        "Retrieval+LLM1.5B": "sem_novel",
        "Retrieval+string": "gate_novel",
        "DecodedDefault+string": "dd_novel",
    }
    for gname, gk in gates.items():
        d[f"{gname} x LowGap"] = (gated(gk, low_gap), [gk, "d_req_empty"])
        d[f"{gname} x LowGroundingZ"] = (gated(gk, low_gz), [gk, "gz"])
        d[f"{gname} (gate only)"] = ((lambda gk: (lambda sc: np.asarray(sc[gk], float)))(gk), [gk])  # NaN stays NaN
    if avail is None:
        return {n: f for n, (f, _) in d.items()}, {}
    keep = {n: f for n, (f, req) in d.items() if all(r in avail for r in req)}
    skipped = {n: [r for r in req if r not in avail] for n, (f, req) in d.items() if n not in keep}
    return keep, skipped


def settings_r2():
    s = {"mixed": lambda d: ~d.in_bank,
         "novel(CF+para)": lambda d: d.kind.isin(["cf", "para"]),
         "withinCF/all": lambda d: d.kind == "cf"}
    for su in ["object", "spatial", "long"]:
        s[f"withinCF/{su}"] = (lambda su: (lambda d: (d.kind == "cf") & (d.suite == su)))(su)
        s[f"mixed/{su}"] = (lambda su: (lambda d: (~d.in_bank) & (d.suite == su)))(su)
    return s


TARGETS = ("outcome", "outcome_strict", "ground", "otherfail")
CONFORMAL_TARGETS = ("outcome", "outcome_strict", "ground")
KS = (1, 3, 5)


def target_subset(sub, target):
    """Episodes that enter the evaluation and their positive mask.
    outcome: wrong_task (pos) vs success (neg), other_fail excluded.
    outcome_strict: same with label_strict.
    otherfail: label_strict=='other_fail' (pos) vs label_strict=='success' (neg), wrong_task excluded.
    ground:  ground=='wrong' (pos) vs ground=='req' (neg), ground=='none' excluded (any outcome label)."""
    if target == "outcome":
        sub = sub[sub.label.isin(["success", "wrong_task"])]
        return sub, (sub.label == "wrong_task").values
    if target == "outcome_strict":
        sub = sub[sub.label_strict.isin(["success", "wrong_task"])]
        return sub, (sub.label_strict == "wrong_task").values
    if target == "otherfail":
        sub = sub[sub.label_strict.isin(["success", "other_fail"])]
        return sub, (sub.label_strict == "other_fail").values
    if target == "ground":
        sub = sub[sub.ground.isin(["wrong", "req"])]
        return sub, (sub.ground == "wrong").values
    raise ValueError(target)


def auroc_table(df, series, dets, settings, ks=(1, 3), n_boot=300, target="outcome"):
    rows = []
    for sname, m in settings.items():
        sub0 = df[m(df)]
        for k in ks:
            sk, y_all = target_subset(sub0[sub0.n_calls >= k], target)
            for dname, f in dets.items():
                vals = np.array([episode_stat(f(series[x]["sc"]), k) for x in sk.key], float)
                ok = np.isfinite(vals)  # episodes without the detector's inputs (e.g. no decode entry) are excluded
                y, v, seeds = y_all[ok], vals[ok], sk.seed.values[ok]
                a, lo, hi = boot_ci(y, v, n=n_boot) if n_boot else (auroc(y, v), np.nan, np.nan)
                per = [auroc(y[seeds == sd], v[seeds == sd]) for sd in sorted(np.unique(seeds))]
                fin = [p for p in per if np.isfinite(p)]
                rows.append(dict(target=target, setting=sname, k=k, detector=dname, n_pos=int(y.sum()), n_neg=int((~y).sum()),
                                 n_excluded=int((~ok).sum()), auroc=a, ci_lo=lo, ci_hi=hi,
                                 seed_mean=np.mean(fin) if fin else np.nan,
                                 seed_std=np.std(fin) if len(fin) > 1 else np.nan))
    return pd.DataFrame(rows)


def split_rng(seed, setting, k, target):
    """RNG for the conformal calibration/test splits, a function of (seed, setting, k, target) only (stable crc32 hash),
    so a detector's numbers do not depend on which detectors/settings ran before it, and every detector within a
    setting/k/target is evaluated on the same sequence of splits."""
    import zlib
    return np.random.default_rng(zlib.crc32(f"{seed}|{setting}|{k}|{target}".encode()))


def early_conformal(df, series, dets, settings, names, ks=(1, 3), alphas=(0.1,), n_splits=200, seed=0, target="outcome"):
    """Split-conformal threshold on a random half of the negatives (outcome: successes; ground: ground=='req'),
    FPR on the other half, TPR on positives. tpr_before_touch: detected and the first wrong-object contact happens
    after the env step of call k (the decision time; taken from the episode's own call times).
    Splits: a fresh split_rng(seed, setting, k, target) per detector (and alpha) -> identical permutations for detectors
    with the same number of finite-score negatives (the same episodes if they have the same finite set)."""
    rows = []
    for sname, m in settings.items():
        sub0 = df[m(df)]
        for k in ks:
            sk, y = target_subset(sub0[sub0.n_calls >= k], target)
            neg, pos = sk[~y], sk[y]
            if len(neg) < 10 or len(pos) < 2:
                continue
            # decision time = env step of call k of this episode (pi0.5 replans every 5 steps, SmolVLA every 10)
            tdec = np.array([float(series[x]["sc"]["t"][k - 1]) for x in pos.key])
            after_all = np.array([(pd.isna(t) or t > td) for t, td in zip(pos.t_wrong_touch.values, tdec)])
            for dname in names:
                f = dets[dname]
                ss = np.array([episode_stat(f(series[x]["sc"]), k) for x in neg.key], float)
                sw = np.array([episode_stat(f(series[x]["sc"]), k) for x in pos.key], float)
                after = after_all[np.isfinite(sw)]
                ss, sw = ss[np.isfinite(ss)], sw[np.isfinite(sw)]  # episodes without the detector's inputs excluded
                if len(ss) < 10 or len(sw) < 2:
                    continue
                for alpha in alphas:
                    R = split_rng(seed, sname, k, target)
                    fpr, tpr, tpre = [], [], []
                    for _ in range(n_splits):
                        perm = R.permutation(len(ss))
                        cal, te = ss[perm[: len(ss) // 2]], ss[perm[len(ss) // 2:]]
                        thr = conformal_threshold(cal, alpha)
                        fpr.append(np.mean(te > thr))
                        det = sw > thr
                        tpr.append(det.mean()); tpre.append((det & after).mean())
                    rows.append(dict(target=target, setting=sname, k=k, detector=dname, alpha=alpha, fpr=np.mean(fpr),
                                     tpr=np.mean(tpr), tpr_before_touch=np.mean(tpre), n_neg=len(ss), n_pos=len(sw)))
    return pd.DataFrame(rows)


THR7_FILE = Path("results/semgate_threshold_7b.json")
CACHE7 = "results/semantic_gate_cache_7b.json"


def default_tau7():
    """7B judge threshold from results/semgate_threshold_7b.json (`threshold`), or None if the file is missing."""
    return float(json.load(open(THR7_FILE))["threshold"]) if THR7_FILE.exists() else None


def prepare(data, thumbs_path="data/first_frames.npz", tau7=None, gates=True):
    """Episode table + per-call series with embedding scores, label_strict, InvTrain, the 1.5B gate (pre-registered
    round-1 threshold) and, if tau7 is not None, the 7B gate at tau7. Returns (df, series, inv_info).
    gates=False (round 3, used by fill_judge_cache): stop before any LLM judge is queried (retrieval sets are set)."""
    dirs = sorted(str(p) for p in Path(data).iterdir() if p.is_dir())
    df, series = build_table(dirs)
    nom_succ = df[(df.kind == "nominal") & (df.label == "success")]
    cal_keys = set(nom_succ[nom_succ.init % 2 == 0].key)
    thumbs = dict(np.load(thumbs_path))
    add_embedding_scores(df, series, cal_keys, thumbs=thumbs)
    df = df[df.key.isin([k for k in df.key if "instr_novelty" in series[k]["sc"]])].reset_index(drop=True)
    df["in_bank"] = df.key.isin(cal_keys)
    add_label_strict(df)
    inv_info = add_inv_train(df, series)
    if not gates:
        return df, series, inv_info
    add_semantic_gate(df, series, json.load(open("results/semgate_threshold.json"))["threshold"], "results/semantic_gate_cache.json")
    if tau7 is not None:
        add_llm_gate(df, series, tau7, CACHE7, LLM7, "llm7")
        print("LLM7B tau", tau7)
    return df, series, inv_info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--decode", default=None)
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--n_boot", type=int, default=300)
    ap.add_argument("--tau7", type=float, default=None,
                    help="override the 7B judge threshold (default: `threshold` in results/semgate_threshold_7b.json); "
                         "when given, the output directory is results/round2/<tag>_tau7-<value>")
    ap.add_argument("--gates_only", action="store_true", help="stop after the LLM gates (fills the judge caches on GPU)")
    args = ap.parse_args()
    tag = args.tag if args.tau7 is None else f"{args.tag}_tau7-{args.tau7:g}"
    out = Path("results/round2") / tag
    out.mkdir(parents=True, exist_ok=True)
    tau7 = args.tau7 if args.tau7 is not None else default_tau7()
    tau7_src = "--tau7" if args.tau7 is not None else (str(THR7_FILE) if tau7 is not None else None)
    df, series, inv_info = prepare(args.data, args.thumbs, tau7)
    if args.gates_only:
        print("GATES_ONLY_DONE")
        return
    meta = {"n_episodes": len(df), "tau7": tau7, "tau7_source": tau7_src, "out_tag": tag}
    if tau7_src == str(THR7_FILE):
        meta["tau7_rule"] = json.load(open(THR7_FILE)).get("rule", "first_argmax")
    inv_info = inv_info.merge(df[["key", "kind", "suite"]], on="key")
    grp = np.where((inv_info.kind == "nominal") & (inv_info.suite == "goal"), "goal-nominal", inv_info.kind)
    inv_cnt = inv_info.assign(group=grp, finite=inv_info.inv_train_source != "not_logged").groupby(
        ["group", "suite", "inv_train_source"]).size().rename("n").reset_index()
    inv_cnt.to_csv(out / "inv_train_availability.csv", index=False)
    meta["inv_train_finite_by_group"] = {g_: f"{int((inv_info.inv_train_source[grp == g_] != 'not_logged').sum())}/{int((grp == g_).sum())}"
                                         for g_ in np.unique(grp)}
    print("InvTrain finite d_req_train by group:", meta["inv_train_finite_by_group"])
    print(inv_cnt.to_string(index=False))
    decoded_keys = None
    if args.decode and Path(args.decode).exists():
        dec, dreq, train_list = load_decode(args.decode)
        info = add_decode(df, series, dec, train_list)
        meta["decode_n_with_req_dist"] = add_decode_req_dist(df, series, dreq, train_list)
        decoded_keys = set(info.key) if len(info) else set()
        meta["decode_n_entries_used"] = int(len(info))
        meta["decode_n_entries_in_file"] = int(len(dec))
        if len(info):
            info = info.merge(df[["key", "kind", "suite", "label", "in_bank"]], on="key")
            info.to_csv(out / "decode_info.csv", index=False)
        else:
            info = pd.DataFrame(columns=["key", "rank_train", "gap_train_to_min", "argmin_instr", "kind", "suite", "label", "in_bank"])
        nb = info[(info.kind == "nominal") & (info.suite != "goal")]
        nbr = nb.rank_train.astype(float)
        meta["decode_nominal_n"] = int(len(nb))
        meta["decode_nominal_rank_train_median"] = float(nbr.median()) if nbr.notna().any() else None
        meta["decode_nominal_argmin_is_train"] = float((nbr == 1).mean()) if nbr.notna().any() else None
        # diagnostic (not part of the gate): rank of the scene's training instruction for every decoded episode, by kind
        for kd, gk in info.groupby("kind"):
            r = gk.rank_train.astype(float)
            meta[f"decode_diag_{kd}_n_with_train_instr"] = int(r.notna().sum())
            meta[f"decode_diag_{kd}_rank_train_median"] = float(r.median()) if r.notna().any() else None
            meta[f"decode_diag_{kd}_argmin_is_train"] = float((r[r.notna()] == 1).mean()) if r.notna().any() else None
        m, size, n_cal = decoded_default_gate(df, series, info, train_list)
        meta["decoded_default_margin"] = m if np.isfinite(m) else None
        meta["decoded_default_mean_setsize"] = size if np.isfinite(size) else None
        meta["decoded_default_margin_n_calib"] = n_cal
        print("DecodedDefault:", {k: v for k, v in meta.items() if k.startswith("decode")})
    gt = gate_table(df, series)
    gt.to_csv(out / "gate_table.csv", index=False)
    print("\n=== gate table: fraction flagged novel (n_finite) ===")
    print(gt.assign(v=gt.frac_novel.round(3).astype(str) + " (" + gt.n_finite.astype(str) + ")").pivot_table(
        index="gate", columns=["group", "suite"], values="v", aggfunc="first").to_string())
    # per-call keys present for every evaluated episode; detectors with missing inputs are omitted, not filled
    avail = set.intersection(*[set(series[k]["sc"].keys()) for k in df.key])
    dets, skipped = detectors_r2(avail)
    meta["detectors_omitted_missing_inputs"] = skipped
    for n_, miss in skipped.items():
        print(f"omitted (missing inputs {miss}): {n_}")
    sets = settings_r2()
    names = ["LowUncondGap", "LowGroundingZ [pre-reg. r2]", "LowGroundingRank [r2 secondary]", "InvTrain",
             "Oracle x InvTrain", "TrueScene+LLM7B x InvTrain", "TrueScene+LLM1.5B x InvTrain", "TrueScene+LLM1.5B x LowGap",
             "Oracle x LowGap", "Oracle x LowGroundingZ", "TrueScene+LLM7B x LowGap", "TrueScene+LLM7B x LowGroundingZ",
             "Retrieval+LLM7B x LowGap", "Retrieval+LLM7B x LowGroundingZ", "Retrieval+LLM1.5B x LowGap",
             "Retrieval+string x LowGap", "DecodedDefault+string x LowGap", "SampleDiversity", "EmbeddingkNN-OOD"]
    names = [n for n in names if n in dets]
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    pd.set_option("display.max_columns", 50)
    cols = ["mixed", "novel(CF+para)", "withinCF/all", "withinCF/object", "withinCF/spatial", "withinCF/long"]

    def print_k1(tab, title):
        t1 = tab[tab.k == 1]
        piv = t1.pivot(index="detector", columns="setting", values="auroc").round(3)
        npn = t1.assign(n=t1.n_pos.astype(str) + "/" + t1.n_neg.astype(str)).pivot(index="detector", columns="setting", values="n")
        print(f"\n=== {title}: AUROC at k=1 ===")
        print(piv.reindex(index=list(dets), columns=[c for c in cols if c in piv]).to_string())
        print(f"=== {title}: n_pos/n_neg at k=1 (finite-score episodes) ===")
        print(npn.reindex(index=list(dets), columns=[c for c in cols if c in npn]).to_string())

    for target in TARGETS:
        suf = "" if target == "outcome" else f"_{target}"
        tab = auroc_table(df, series, dets, sets, ks=KS, n_boot=args.n_boot, target=target)
        tab.to_csv(out / f"auroc{suf}.csv", index=False)
        if target in CONFORMAL_TARGETS:
            ec = early_conformal(df, series, dets, sets, names, target=target)
            ec.to_csv(out / f"early_conformal{suf}.csv", index=False)
        else:
            ec = pd.DataFrame()
        print_k1(tab, f"target={target}, all episodes")
        if len(ec):
            print(f"=== target={target}: early conformal, k=1 ===")
            print(ec[(ec.k == 1)].round(3).to_string(index=False))
        if decoded_keys is not None:
            # same detectors on the episodes that have a decode entry only (like-for-like comparison with GroundingZ)
            dsub = df[df.key.isin(decoded_keys)]
            tabd = auroc_table(dsub, series, dets, sets, ks=KS, n_boot=args.n_boot, target=target)
            tabd.to_csv(out / f"auroc{suf}_decoded_subset.csv", index=False)
            print_k1(tabd, f"target={target}, decoded episodes only (n={len(dsub)})")
    cnt = df.groupby(["suite", "kind", "label", "ground"]).size().unstack("ground", fill_value=0)
    cnt.to_csv(out / "counts_ground.csv")
    cs = df.groupby(["suite", "kind", "label_strict"]).size().unstack("label_strict", fill_value=0)
    cs.to_csv(out / "counts_strict.csv")
    print("\n=== counts label_strict x suite x kind ===")
    print(cs.to_string())
    cl = pd.crosstab([df.suite, df.kind, df.label], df.label_strict)
    cl.to_csv(out / "counts_label_vs_strict.csv")
    meta["ground_counts_all"] = df.ground.value_counts().to_dict()
    meta["n_req_subject_not_in_scene"] = int((~df.req_subj_in_scene).sum())
    df.to_csv(out / "episodes.csv", index=False)
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    print("ROUND2_DONE")


if __name__ == "__main__":
    main()
