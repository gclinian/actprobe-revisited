"""[exp-B5] Learned probes (ActProbe full / feat_only / lang_only, SAFE-MLP, SAFE-LSTM; all40 SEEN-fold models of
results/own/audit, trained on campaign 1 only) on the exact-replicate set E of LIBERO-10 (scripts/rep_common.py), and
the A4 matched-pair analysis of results/rep/summary.md repeated with them.

  python -B scripts/rep_probes.py score --family actprobe     (CPU, 1 thread; own process: package `lib` of pi0_libero)
  python -B scripts/rep_probes.py score --family safe         (CPU, 1 thread; own process: package `lib` of pi05_robocasa)
  python -B scripts/rep_probes_tf32check.py --score-all   (after score --family safe)
  python -B scripts/rep_probes.py analyze [--n-boot 2000]
  (driver: scripts/rep_probes.sh)

Model choice. The all40 seen folds (scripts/ownaudit_folds.py) put both campaign-1 seeds of a (task, init) cell in the
same part of every fold (checked again here). The model of ANY episode of a cell (campaign 1 or 2) = the seen_k model
whose TEST part contains the cell: the cell's episodes were never in its training / validation data.

Inputs (the audit pipeline's, reused):
  ActProbe: raw = [ACM, TCE] per call in real action units (results/rep/calls.npz acm / tce = ownaudit_extra.feats on
    chunks_env, asserted bit-identical to results/own/audit/dataset/audit_calls.npz for campaign 1, re-asserted here
    against ownaudit_common.episodes()['raw']); t/100 column, z-scoring with the fold model's stored norm_mean /
    norm_std (= official splits.fit_norm of the fold's TRAIN part; recomputed here and asserted equal); instruction
    embedding = results/own/audit/dataset/instr_emb.pkl keyed by task_id (campaign-2 instruction strings asserted equal
    to campaign 1's); official _table1_core.loader / predict (batch 64) with the masks of scripts/ownaudit_train.py
    (MaskedDataset, copied: full keeps all, feat_only zeroes t/100 and the embedding, lang_only zeroes ACM / TCE / t).
  SAFE: hidden state per call = emb[:, 0, :3] of the campaign file (row 0, [agent-view, wrist, language] mean-pooled
    prefix outputs) cast to float16 and concatenated (2880-d) exactly as apdata.features / own_build_dataset ->
    <suite>_emb_req.npy (for campaign 1 the raw-file vectors are asserted bit-identical to the shard); z-scoring with
    the model's stored norm_mean / norm_std (= repo fit_norm over the fold's train part, recomputed and asserted);
    no PCA (the audit SAFE models take the 2880-d input directly); repo score_episodes on CPU.
  SAFE-LSTM main rows use the TF32-emulated scores of scripts/rep_probes_tf32check.py (the stored audit scores were
    computed on GPU with the cuDNN input GEMM in TF32; plain CPU fp32 differs by up to ~2e-3) -> cache
    scores_safe_lstm_tf32emu.npz; the CPU fp32 scores (scores_safe_lstm.npz) are the row 'safe_lstm_fp32'.
Reproduction check: every campaign-1 LIBERO-10 episode (E part = seed 0 + LIVING_ROOM seed 1; also the other seed-1
episodes) is scored and compared with the stored audit test scores of the same model and seed (max |diff|).
Cache: results/rep_probes/cache/scores_<det>.npz (keys, off, seed0/1/2 per-call float64), repro_<family>.json.

Analysis (A4 of results/rep/summary.md, reusing scripts/rep_analysis.py: Data, build_pairs(D, 'E'), cut_of, the same
bootstrap weights D.W = rep_common.boot_weights(g_task, 2000, 20261118)): every (failed, successful) pair of exact
replicates of one initial state; successful rollout still running at the cutoff (n_calls >= c); value = 1 if the
failing rollout's running max of per-call scores over calls 0..c-1 is higher, 0.5 tie, 0 lower. Tie rule: probes
|diff| <= 1e-6 (as ownaudit_twins.py); STAC-Single / tce: exact equality (A4's rule; the 1e-6 rule is also reported).
Seed mean = mean over the 3 training seeds of the per-pair values (identical to the mean of the 3 seed shares, since
all seeds share pairs and weights); the bootstrap recomputes the seed mean per resample. Seed ensemble = mean of the 3
seeds' per-call scores, then the same statistic. Differences = probe minus STAC-Single per pair, same resamples.
Outputs: results/rep_probes/summary.md, matched_pairs.csv, paired_diff.csv, by_type.csv.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import rep_common as RC  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = RC.RUN / "results/rep_probes"
CACHE = OUT / "cache"
SETTING = "all40"
SEEDS = [0, 1, 2]
ACTPROBE = ["full", "feat_only", "lang_only"]
SAFE = ["safe_mlp", "safe_lstm"]
PROBES = ["full", "feat_only", "safe_mlp", "safe_lstm", "safe_lstm_fp32", "lang_only"]
# safe_lstm = TF32-emulated input GEMM (scripts/rep_probes_tf32check.py; reproduces the stored GPU audit scores),
# safe_lstm_fp32 = plain CPU fp32 scoring (cache scores_safe_lstm.npz from score --family safe) as a sensitivity row
CACHE_NAME = {"safe_lstm": "safe_lstm_tf32emu", "safe_lstm_fp32": "safe_lstm"}
VARIANTS = {"full": (True, True, True), "feat_only": (True, False, False), "lang_only": (False, False, True)}
TOL = 1e-6
D_IN = 2880


def run_dir(fold, det, seed):
    return O.AUD / "runs" / SETTING / fold / det / f"seed{seed}"


# ===================================================================================================================
def fold_map():
    """{group: seen fold whose TEST part holds the cell}; asserts cells are never split across parts."""
    meta = O.read_meta(SETTING)
    em = meta["episodes"]
    groups = defaultdict(list)
    for i, m in em.items():
        groups[m["group"]].append(i)
    test_of = defaultdict(set)
    for k in range(O.N_SEEN):
        fx = O.read_fold(SETTING, f"seen_{k}")
        part = {i: p for p in fx for i in fx[p]}
        for g, ids in groups.items():
            assert len({part[i] for i in ids}) == 1, (k, g)
        for i in fx["test"]:
            test_of[em[i]["group"]].add(k)
    assert all(len(v) == 1 for v in test_of.values()) and len(test_of) == len(groups)
    return {g: f"seen_{next(iter(v))}" for g, v in test_of.items()}, meta


def episode_set():
    """E (in_E = 1) plus all campaign-1 LIBERO-10 episodes (for the reproduction check), with fold and raw features."""
    eps = pd.read_csv(RC.OUT / "episodes.csv")
    sel = eps[(eps.in_E == 1) | (eps.campaign == 1)].reset_index(drop=True)
    fm, meta = fold_map()
    z = np.load(RC.OUT / "calls.npz", allow_pickle=False)
    pos = {str(k): i for i, k in enumerate(z["keys"])}
    tab = {r["audit_id"]: r for r in O.load_eps_table()}
    out = []
    for r in sel.itertuples():
        i = pos[r.key]
        lo, hi = int(z["off"][i]), int(z["off"][i + 1])
        assert hi - lo == r.n_calls
        raw = np.stack([z["acm"][lo:hi], z["tce"][lo:hi]], 1).astype(np.float32)
        g = RC.group_id(r.task, r.init)
        c1 = tab.get(r.key)
        out.append(dict(key=r.key, audit_id=r.key, campaign=int(r.campaign), seed=int(r.seed), init=int(r.init),
                        task_id=r.task, group=g, fold=fm[g], label=int(r.fail), length=int(r.n_calls), raw=raw,
                        in_E=int(r.in_E), file=None, suite="libero_10",
                        hs_lo=c1["hs_lo"] if c1 else None, hs_hi=c1["hs_hi"] if c1 else None,
                        instruction=None))
    instr = {}
    for r in tab.values():
        if r["suite"] == "libero_10":
            instr.setdefault(r["task_id"], set()).add(r["instruction"])
    assert all(len(v) == 1 for v in instr.values())
    instr = {t: next(iter(v)) for t, v in instr.items()}
    for e in out:
        e["instruction"] = instr[e["task_id"]]
    return out, meta, instr


def campaign_files():
    f = {}
    for camp in (1, 2):
        from apdata import common as AC  # noqa: E402
        ok, _ = AC.read_records(RC.CAMP[camp])
        for r in ok:
            if r["bench"] == RC.BENCH:
                f[r["key"]] = RC.CAMP[camp] / r["file"]
    return f


def check_raw_c1(eps):
    """campaign-1 raw == audit raw (bit-identical)."""
    idx = O.episodes()
    mx, n = 0.0, 0
    for e in eps:
        if e["campaign"] == 1:
            a = idx[e["key"]]
            assert a["length"] == e["length"] and a["label"] == e["label"] and a["task_id"] == e["task_id"]
            mx = max(mx, float(np.abs(a["raw"] - e["raw"]).max()))
            n += 1
    assert mx == 0.0, mx
    return dict(episodes=n, max_abs_diff=mx)


def save_cache(det, eps, scores):
    """scores: {seed: [per-call arrays aligned with eps]}"""
    CACHE.mkdir(parents=True, exist_ok=True)
    off = np.concatenate([[0], np.cumsum([e["length"] for e in eps])]).astype(np.int64)
    arr = {f"seed{s}": np.concatenate([np.asarray(x, np.float64) for x in scores[s]]) for s in scores}
    for s in scores:
        assert len(arr[f"seed{s}"]) == off[-1] and np.isfinite(arr[f"seed{s}"]).all()
    tmp = CACHE / f"scores_{det}.tmp.npz"
    np.savez_compressed(tmp, keys=np.array([e["key"] for e in eps], dtype=str), off=off,
                        fold=np.array([e["fold"] for e in eps], dtype=str), **arr)
    os.replace(tmp, CACHE / f"scores_{det}.npz")


def stored_scores(fold, det, seed):
    d = run_dir(fold, det, seed)
    em = json.loads((d / "episodes.json").read_text())
    z = np.load(d / "scores.npz")
    assert [x["audit_id"] for x in em] == O.read_fold(SETTING, fold)["test"]
    return {x["audit_id"]: z[f"episode_{j}"] for j, x in enumerate(em)}


def repro(eps, det, sc):
    """max |mine - stored| over campaign-1 episodes, split E / not E."""
    res = {}
    for s in SEEDS:
        st = {}
        for f in sorted({e["fold"] for e in eps}):
            st.update(stored_scores(f, det, s))
        mE, mN, nE, nN = 0.0, 0.0, 0, 0
        for e, x in zip(eps, sc[s]):
            if e["campaign"] != 1:
                continue
            ref = st[e["key"]]
            assert len(ref) == len(x)
            d = float(np.abs(np.asarray(x, np.float64) - ref).max())
            if e["in_E"]:
                mE, nE = max(mE, d), nE + 1
            else:
                mN, nN = max(mN, d), nN + 1
        res[f"seed{s}"] = dict(c1_in_E_episodes=nE, c1_in_E_max_abs_diff=mE, c1_notE_episodes=nN, c1_notE_max_abs_diff=mN)
    res["max_abs_diff_all_seeds_E"] = max(v["c1_in_E_max_abs_diff"] for k, v in res.items() if k.startswith("seed"))
    res["max_abs_diff_all_seeds_all_c1"] = max(max(v["c1_in_E_max_abs_diff"], v["c1_notE_max_abs_diff"])
                                               for k, v in res.items() if k.startswith("seed"))
    return res


# ===================================================================================================================
def score_actprobe():
    import cv_common as C
    C.setup_paths("pi0_libero")
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    import _table1_core as core
    from lib import splits
    from lib.methods import actprobe

    eps, meta, instr = episode_set()
    chk = dict(raw_c1=check_raw_c1(eps))
    emb_all = pickle.load(open(O.DS / "instr_emb.pkl", "rb"))
    embeddings = {t: np.asarray(emb_all[s], np.float32) for t, s in instr.items()}
    # the training embeddings dict covers all 40 tasks; only the L10 entries are used here
    base = core.CachedDataset

    class MaskedDataset(base):
        """copy of scripts/ownaudit_train.py MaskedDataset (official z-scoring + t/100, then masks)."""
        keep = (True, True, True)

        def __init__(self, *args, **kw):
            super().__init__(*args, **kw)
            kf, kt, kl = self.keep
            if kf and kt and kl:
                return
            new = []
            for x, lang, length, label, task in self.items:
                x = x.clone()
                if not kf:
                    x[:, 0:2] = 0.
                if not kt:
                    x[:, 2] = 0.
                if not kl:
                    lang = torch.zeros_like(lang)
                new.append((x, lang, length, label, task))
            self.items = new

    core.CachedDataset = MaskedDataset
    # norm stats: recompute official fit_norm on each fold's train part
    idx = O.episodes()
    normchk = {}
    stats = {}
    for k in range(O.N_SEEN):
        f = f"seen_{k}"
        part, _ = O.build_partition(SETTING, f, {i: idx[i] for i in meta["episodes"]})
        m, s = splits.fit_norm(part["train"], key="raw")
        stats[f] = (m, s)
    by_fold = defaultdict(list)
    for j, e in enumerate(eps):
        by_fold[e["fold"]].append(j)
    for det in ACTPROBE:
        MaskedDataset.keep = VARIANTS[det]
        sc = {s: [None] * len(eps) for s in SEEDS}
        for f in sorted(by_fold):
            js = by_fold[f]
            sub = [eps[j] for j in js]
            for s in SEEDS:
                ck = torch.load(run_dir(f, det, s) / "model.pt", map_location="cpu", weights_only=False)
                assert ck["variant"] == det and ck["fold"] == f and ck["seed"] == s and tuple(ck["keep"]) == VARIANTS[det]
                nm = np.array(ck["norm_mean"], np.float32)
                ns = np.array(ck["norm_std"], np.float32)
                assert np.array_equal(nm, stats[f][0]) and np.array_equal(ns, stats[f][1]), (f, det, s)
                normchk[f"{f}/{det}/seed{s}"] = "stored norm == fit_norm(train part)"
                model = actprobe.ActProbeNet()
                model.load_state_dict(ck["model_state_dict"])
                model.eval()
                preds = core.predict(model, core.loader(sub, embeddings, nm, ns, "pi0_libero"))
                for j, p, e in zip(js, preds, sub):
                    assert p["length"] == e["length"] and p["task_id"] == e["task_id"]
                    sc[s][j] = np.asarray(p["scores"], np.float64)
        save_cache(det, eps, sc)
        chk[det] = repro(eps, det, sc)
        print(det, json.dumps(chk[det]), flush=True)
    chk["norm_checks"] = len(normchk)
    chk["n_episodes_scored"] = len(eps)
    chk["n_in_E"] = sum(e["in_E"] for e in eps)
    chk["fold_counts_E"] = dict(Counter(e["fold"] for e in eps if e["in_E"]))
    RC.atomic_write_text(CACHE / "repro_actprobe.json", json.dumps(chk, indent=1))


def score_safe():
    import hs_common as H
    H.setup_paths("pi05_robocasa")
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    from lib import splits as S
    from lib.methods import safe_mlp, safe_lstm

    eps, meta, instr = episode_set()
    chk = dict(raw_c1=check_raw_c1(eps))
    files = campaign_files()
    parts = O.hidden_states()
    t0 = time.time()
    hs_c1_maxdiff, n_c1, instr_bad, first_eq = 0.0, 0, 0, Counter()
    for j, e in enumerate(eps):
        with np.load(files[e["key"]], allow_pickle=False) as z:
            emb = np.asarray(z["emb"])
            mj = json.loads(str(z["meta_json"]))
        assert emb.shape[0] == e["length"], (e["key"], emb.shape)
        x = emb[:, 0, :3].astype(np.float16).astype(np.float32).reshape(emb.shape[0], -1)
        ins = mj.get("instruction")
        if ins != e["instruction"]:
            instr_bad += 1
        if e["campaign"] == 1:
            ref = O.hs_of(e, parts)
            hs_c1_maxdiff = max(hs_c1_maxdiff, float(np.abs(ref - x).max()))
            n_c1 += 1
            e["raw_hs"] = ref
        else:
            e["raw_hs"] = x
        if (j + 1) % 500 == 0:
            print(f"  hs {j + 1}/{len(eps)} ({time.time() - t0:.0f}s)", flush=True)
    assert hs_c1_maxdiff == 0.0, hs_c1_maxdiff
    assert instr_bad == 0, instr_bad
    chk["hs_c1_rawfile_vs_shard"] = dict(episodes=n_c1, max_abs_diff=hs_c1_maxdiff)
    chk["instruction_strings"] = dict(episodes=len(eps), mismatches=instr_bad)
    # first-call hidden-state identity among the E replicates of a cell
    byg = defaultdict(list)
    for e in eps:
        if e["in_E"]:
            byg[e["group"]].append(e)
    nid, nmax = 0, 0.0
    for g, es in byg.items():
        h0 = [e["raw_hs"][0] for e in es]
        d = max(float(np.abs(h - h0[0]).max()) for h in h0)
        nid += d == 0.0
        nmax = max(nmax, d)
    chk["first_call_hs_identical_cells"] = dict(cells=len(byg), identical=nid, max_abs_diff=nmax)
    print("first-call hs:", chk["first_call_hs_identical_cells"], flush=True)
    # norm stats recomputed per fold from the audit train part (as ownaudit_hs_train.py)
    idx = O.episodes()
    stats = {}
    for k in range(O.N_SEEN):
        f = f"seen_{k}"
        index = {i: idx[i] for i in meta["episodes"]}
        part, _ = O.build_partition(SETTING, f, index)
        for e in part["train"]:
            e["raw_hs"] = O.hs_of(e, parts)
        stats[f] = S.fit_norm(part["train"], key="raw_hs")
        for e in part["train"]:
            del e["raw_hs"]
        print(f"  norm {f} done ({time.time() - t0:.0f}s)", flush=True)
    by_fold = defaultdict(list)
    for j, e in enumerate(eps):
        by_fold[e["fold"]].append(j)
    for det in SAFE:
        sc = {s: [None] * len(eps) for s in SEEDS}
        for f in sorted(by_fold):
            js = by_fold[f]
            sub = [eps[j] for j in js]
            for s in SEEDS:
                ck = torch.load(run_dir(f, det, s) / "model.pt", map_location="cpu", weights_only=False)
                nm, ns = ck["norm_mean"], ck["norm_std"]
                assert np.array_equal(nm, stats[f][0]) and np.array_equal(ns, stats[f][1]), (f, det, s)
                S.apply_norm(sub, nm, ns, "raw_hs", "normed_hs")
                if det == "safe_mlp":
                    model = safe_mlp.SafeMLP(input_dim=D_IN, hidden=256)
                    model.load_state_dict(ck["model_state_dict"])
                    model.eval()
                    r = safe_mlp.score_episodes(model, sub, "cpu")
                else:
                    model = safe_lstm.SafeLSTM(input_dim=D_IN, hidden=256)
                    model.load_state_dict(ck["model_state_dict"])
                    model.eval()
                    r = safe_lstm.score_episodes(model, sub, "cpu")
                for j, rr, e in zip(js, r, sub):
                    assert rr["length"] == e["length"]
                    sc[s][j] = np.asarray(rr["scores"], np.float64)
        save_cache(det, eps, sc)
        chk[det] = repro(eps, det, sc)
        print(det, json.dumps(chk[det]), f"({time.time() - t0:.0f}s)", flush=True)
    chk["n_episodes_scored"] = len(eps)
    RC.atomic_write_text(CACHE / "repro_safe.json", json.dumps(chk, indent=1))


# ===================================================================================================================
def load_cache(det):
    z = np.load(CACHE / f"scores_{CACHE_NAME.get(det, det)}.npz", allow_pickle=False)
    off = z["off"]
    arr = {s: z[f"seed{s}"] for s in SEEDS}   # decompress once
    out = {}
    for i, k in enumerate(z["keys"]):
        lo, hi = int(off[i]), int(off[i + 1])
        out[str(k)] = {s: arr[s][lo:hi] for s in SEEDS}
        out[str(k)]["ens"] = np.mean([out[str(k)][s] for s in SEEDS], axis=0)
    return out


def rmax_at(series, c):
    return float(np.max(series[:c]))


def boot_stat(D, gi, xs, W):
    """xs (n,) per-pair values -> point, init / task percentile CIs (pair-weighted ratio, as rep_analysis.pair_stats)."""
    G = len(D.inits)
    S_ = np.bincount(gi, weights=xs, minlength=G)
    N_ = np.bincount(gi, minlength=G).astype(float)
    out = dict(point=float(xs.mean()))
    for k, Wk in W.items():
        num, den = Wk @ S_, Wk @ N_
        bt = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
        out[f"{k}_lo"], out[f"{k}_hi"] = RC.ci(bt)
    return out, N_


def cmp(a, b, tol):
    d = a - b
    return np.where(d > tol, 1.0, np.where(d >= -tol, 0.5, 0.0))


def analyze(n_boot):
    import rep_analysis as RA
    t0 = time.time()
    D = RA.Data(n_boot)
    W = D.wsets()
    P = RA.build_pairs(D, "E")
    A4 = {(r["detector"], r["window"], r["fail_type"]): r for r in RA.pair_stats(D, P, W)}
    sc = {d: load_cache(d) for d in PROBES}
    for d in PROBES:
        miss = [k for p in P for k in (p["f"], p["s"]) if k not in sc[d]]
        assert not miss, (d, miss[:3])
    gi_all = np.array([p["gi"] for p in P])
    Ls = np.array([p["Ls"] for p in P])
    types = np.array([p["ftype"] for p in P])
    windows = [("first call", 1)] + [(RA.wname(w), RA.cut_of(w, D)) for w in RA.QS + RA.STEP_WINDOWS]
    rows, drows, trows = [], [], []
    repro_a4 = 0.0
    tol_effect = {}
    n_ties = Counter()
    for wn, c in windows:
        ok = Ls >= c
        Pm = [p for p, o in zip(P, ok) if o]
        gi = gi_all[ok]
        tp_m = types[ok]
        vals = {}
        # deterministic: A4 rule (exact ties) + 1e-6 rule for information
        for det in ["stac_single", "tce"]:
            a = np.array([rmax_at(D.series[p["f"]][det], c) for p in Pm])
            b = np.array([rmax_at(D.series[p["s"]][det], c) for p in Pm])
            vals[det] = np.where(a > b, 1.0, np.where(a == b, 0.5, 0.0))
            tol_effect[(det, wn)] = float(np.abs(cmp(a, b, TOL) - vals[det]).sum())
        for det in PROBES:
            for s in SEEDS + ["ens"]:
                a = np.array([rmax_at(sc[det][p["f"]][s], c) for p in Pm])
                b = np.array([rmax_at(sc[det][p["s"]][s], c) for p in Pm])
                vals[(det, s)] = cmp(a, b, TOL)
                n_ties[(det, s, wn)] = int((np.abs(a - b) <= TOL).sum())
            vals[(det, "mean")] = np.mean([vals[(det, s)] for s in SEEDS], axis=0)
        for tp in ["ALL"] + sorted(set(tp_m)):
            m = np.ones(len(Pm), bool) if tp == "ALL" else (tp_m == tp)
            if not m.sum():
                continue
            npair, ninit = int(m.sum()), len(set(gi[m]))
            ntask = len({D.g_task[g] for g in set(gi[m])})
            base = dict(window=wn, cut_calls=c, cut_steps=c * D.replan, fail_type=tp, n_pairs=npair, n_inits=ninit,
                        n_tasks=ntask)
            for det in ["stac_single", "tce"]:
                st, _ = boot_stat(D, gi[m], vals[det][m], W)
                rows.append(dict(base, detector=det, stat="deterministic", share=st["point"], sd_seeds=np.nan,
                                 init_lo=st["init_lo"], init_hi=st["init_hi"], task_lo=st["task_lo"], task_hi=st["task_hi"],
                                 n_ties=int((vals[det][m] == 0.5).sum())))
                ref = A4.get((det, wn, tp))
                if ref is not None and ref.get("n_pairs"):
                    assert ref["n_pairs"] == npair, (det, wn, tp, ref["n_pairs"], npair)
                    repro_a4 = max(repro_a4, abs(ref["share"] - st["point"]), abs(ref["init_lo"] - st["init_lo"]),
                                   abs(ref["init_hi"] - st["init_hi"]), abs(ref["task_lo"] - st["task_lo"]),
                                   abs(ref["task_hi"] - st["task_hi"]))
            for det in PROBES:
                per_seed = [float(vals[(det, s)][m].mean()) for s in SEEDS]
                for stat in ["mean", "ens"]:
                    st, _ = boot_stat(D, gi[m], vals[(det, stat)][m], W)
                    rows.append(dict(base, detector=det, stat="seed_mean" if stat == "mean" else "seed_ensemble",
                                     share=st["point"], sd_seeds=float(np.std(per_seed, ddof=1)) if stat == "mean" else np.nan,
                                     seed0=per_seed[0], seed1=per_seed[1], seed2=per_seed[2],
                                     init_lo=st["init_lo"], init_hi=st["init_hi"], task_lo=st["task_lo"],
                                     task_hi=st["task_hi"],
                                     n_ties=(n_ties[(det, stat, wn)] if stat == "ens" and tp == "ALL" else np.nan)))
                    if tp == "ALL":
                        dd = vals[(det, stat)][m] - vals["stac_single"][m]
                        st2, _ = boot_stat(D, gi[m], dd, W)
                        drows.append(dict(base, detector=det, stat="seed_mean" if stat == "mean" else "seed_ensemble",
                                          diff_vs_stac_single=st2["point"], init_lo=st2["init_lo"], init_hi=st2["init_hi"],
                                          task_lo=st2["task_lo"], task_hi=st2["task_hi"]))
            if tp == "ALL":
                dd = vals["tce"][m] - vals["stac_single"][m]
                st2, _ = boot_stat(D, gi[m], dd, W)
                drows.append(dict(base, detector="tce", stat="deterministic", diff_vs_stac_single=st2["point"],
                                  init_lo=st2["init_lo"], init_hi=st2["init_hi"], task_lo=st2["task_lo"],
                                  task_hi=st2["task_hi"]))
    assert repro_a4 < 1e-12, repro_a4
    mp = pd.DataFrame(rows)
    pdiff = pd.DataFrame(drows)
    OUT.mkdir(parents=True, exist_ok=True)
    mp[mp.fail_type == "ALL"].to_csv(OUT / "matched_pairs.csv", index=False)
    mp[mp.fail_type != "ALL"].to_csv(OUT / "by_type.csv", index=False)
    pdiff.to_csv(OUT / "paired_diff.csv", index=False)
    write_md(D, P, mp, pdiff, repro_a4, tol_effect, n_ties, windows, t0)


def f3(x, d=3):
    return "-" if x is None or not np.isfinite(x) else f"{x:.{d}f}"


def ci(lo, hi, scale=1.0, d=3):
    return "-" if not np.isfinite(lo) else f"[{lo * scale:.{d}f}, {hi * scale:.{d}f}]"


def write_md(D, P, mp, pdiff, repro_a4, tol_effect, n_ties, windows, t0):
    ra = json.loads((CACHE / "repro_actprobe.json").read_text())
    rs = json.loads((CACHE / "repro_safe.json").read_text())
    NAMES = {"full": "ActProbe full", "feat_only": "ActProbe feat_only", "safe_mlp": "SAFE-MLP",
             "safe_lstm": "SAFE-LSTM", "safe_lstm_fp32": "SAFE-LSTM (CPU fp32, sensitivity)", "lang_only": "ActProbe lang_only (sanity)", "stac_single": "STAC-Single",
             "tce": "tce"}
    md = ["# B5: learned probes on the exact-replicate matched pairs (A4 repeated)", "",
          f"Generated by scripts/rep_probes.py ({time.strftime('%Y-%m-%d %H:%M')}). CPU only. Data: set E of "
          "results/rep (LIBERO-10, exact replicates of one scene: campaign-1 seed 0, campaign-2 seeds 2-5, plus "
          "campaign-1 seed 1 in the five LIVING_ROOM tasks).", "",
          "## Definitions", "",
          "- Models: the all40 SEEN-fold probes of results/own/audit (trained on campaign 1 only; 3 training seeds per "
          "fold). Both campaign-1 seeds of a (task, init) cell are always in the same part of every seen fold (checked: "
          "2,000 cells, each in exactly one test fold, never split across train / val / test); every episode of a cell "
          "(campaign 1 or 2) is scored by the fold model whose TEST part contains the cell, so no scored episode's cell "
          "was in that model's training or validation data. LIBERO-10: 100 cells per test fold.",
          "- Inputs = the audit pipeline's: ActProbe [ACM, TCE] per call (real action units) + t/100 + Qwen3 "
          "instruction embedding (by task), z-scored with the fold's train-part statistics (stored in model.pt, "
          "recomputed and asserted equal), official loader / predict and the ownaudit_train.py masks; SAFE: row-0 "
          "[agent-view, wrist, language] mean-pooled prefix vectors (2880-d, float16 as stored), z-scored with the fold's "
          "train-part statistics (stored, recomputed and asserted equal), no PCA, repo score_episodes on CPU.",
          "- Pairs (A4): every (failed, successful) pair of E replicates of one initial state; successful rollout still "
          "running at the cutoff (n_calls >= c). Cutoff q: c = ceil(q x 500 / 10) calls; 'S steps': c = ceil(S / 10); "
          "'first call': c = 1. Score = running max of the per-call score over calls 0..c-1. Value per pair = 1 if the "
          "failing rollout's score is higher, 0.5 tie, 0 lower. Ties: probes |diff| <= 1e-6; STAC-Single / tce exact "
          "equality (A4's rule).",
          "- Probe rows: seed mean = mean over training seeds 0-2 (± sd over the 3 seed shares, ddof 1); intervals are for "
          "the seed mean (recomputed per bootstrap resample). Ensemble = mean of the 3 seeds' per-call scores, then the "
          "same statistic (as results/own/twins.md).",
          "- 95 % percentile bootstrap, 2,000 resamples, the SAME resamples as results/rep A4 (rep_analysis.Data, seed "
          "20261118): [init] = initial states resampled within task, [task] = tasks resampled; pair-weighted.",
          "- Differences: per pair, probe value minus STAC-Single value (points = x 100), same pairs and resamples.", ""]
    md += ["## Checks", "",
           f"- STAC-Single and tce recomputed here reproduce results/rep A4 (results/rep/A4_matched_pairs.csv, E pairs) "
           f"for every window and failure type: same pair counts, max |diff| of share and interval ends {repro_a4:.1e}. "
           f"Pairs: {len(P)} in total; at q = 0.25: "
           + ", ".join(f"{int(r.n_pairs)} pairs / {int(r.n_inits)} inits / {int(r.n_tasks)} tasks, STAC-Single {r.share:.3f}"
                       for r in mp[(mp.detector == 'stac_single') & (mp.window == 'q=0.25') & (mp.fail_type == 'ALL')].itertuples()) + ".",
           "- 1e-6 tie rule instead of exact ties for STAC-Single / tce changes the summed pair values by: "
           + ", ".join(f"{d} {w}: {v:g}" for (d, w), v in tol_effect.items() if v) + (" (nothing else changes)." if any(tol_effect.values()) else "none (0 in every window)."),
           f"- Campaign-1 raw ACM / TCE of the scored episodes equal the audit inputs bit for bit "
           f"({ra['raw_c1']['episodes']} episodes, max |diff| {ra['raw_c1']['max_abs_diff']}); campaign-1 hidden states "
           f"read from the raw campaign files equal the audit shard bit for bit ({rs['hs_c1_rawfile_vs_shard']['episodes']} "
           f"episodes, max |diff| {rs['hs_c1_rawfile_vs_shard']['max_abs_diff']}), so campaign-2 hidden states come from the "
           f"same code path; instruction strings of all {rs['instruction_strings']['episodes']} scored episodes equal "
           f"campaign 1's ({rs['instruction_strings']['mismatches']} mismatches).",
           "- Reproduction of the stored audit TEST scores (same model, same seed) on campaign-1 episodes, max |diff| over "
           "the 3 seeds (E part = 500 seed-0 + 250 LIVING_ROOM seed-1 episodes; all = 1,000 campaign-1 LIBERO-10 "
           "episodes):", ""]
    rr = []
    tf = json.loads((CACHE / "tf32check.json").read_text())
    for d in ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm", "safe_lstm_fp32"]:
        x = tf["tf32emu_repro"] if d == "safe_lstm" else (ra if d in ACTPROBE else rs)[d.replace("_fp32", "")]
        rr.append([NAMES[d], f"{x['max_abs_diff_all_seeds_E']:.2e}", f"{x['max_abs_diff_all_seeds_all_c1']:.2e}",
                   " / ".join(f"{x[f'seed{s}']['c1_in_E_max_abs_diff']:.1e}" for s in SEEDS)])
    md.append(RC.fmt_table(rr, ["detector", "max |diff| c1 in E", "max |diff| all c1 L10", "E per seed 0 / 1 / 2"]))
    md += ["- ActProbe: the audit scored the test folds on CPU (model moved to CPU after training); remaining differences "
           "are float32 rounding from a different batch composition / padding length (batch 64, official loader).",
           "- SAFE-MLP: the audit scored on GPU (RTX 3090, fp32 cuBLAS); the cumulative score reaches ~50 where one "
           "float32 ulp is 3.8e-6, so 1.1e-5 = about 3 ulp of the cumsum (per-step g within 4.4e-6).",
           "- SAFE-LSTM: the audit scored on GPU, where cuDNN runs the LSTM input GEMM (x W_ih^T) in TF32 by default "
           "(torch.backends.cudnn.allow_tf32 = True); plain CPU fp32 scoring differs from the stored scores by up to "
           f"{rs['safe_lstm']['max_abs_diff_all_seeds_all_c1']:.1e}. CPU emulation of that GPU arithmetic "
           "(scripts/rep_probes_tf32check.py: operands of the input GEMM rounded to TF32, round-to-nearest-away, "
           "recurrent GEMM and the rest fp32) reproduces the stored scores to the value in the SAFE-LSTM row; the "
           "variant search is documented in that script. Main SAFE-LSTM rows = TF32-emulated scores; the CPU fp32 "
           "scores are kept as a sensitivity row 'SAFE-LSTM (CPU fp32)'.",
           f"- TF32-emulation check over all 5 folds x 3 seeds ({tf['n_episodes']} model-episode scorings of "
           f"campaign-1 LIBERO-10 test episodes): max |emulated - stored| {tf['max']['tf32_vs_stored']:.1e}, "
           f"max |manual fp32 - torch CPU| {tf['max']['fp32_vs_torchcpu']:.1e}, max |torch CPU fp32 - stored| "
           f"{tf['max']['torchcpu_vs_stored']:.1e}."]
    fc = rs["first_call_hs_identical_cells"]
    md += [f"- First-call hidden state (2880-d) identical across all E replicates of a cell in {fc['identical']} of "
           f"{fc['cells']} cells (max |diff| {fc['max_abs_diff']:g}). The two exceptions are campaign-2 episodes "
           "(KITCHEN_SCENE6 mug/microwave init 23 seed 2; KITCHEN_SCENE8 moka pots init 8 seed 3) whose first-call "
           "simulator state (sim_state_settled) and proprio state equal their replicates' but whose stored float16 "
           "prefix vectors differ by a few float16 ulps (image parts <= 0.004, language part <= 0.078): the policy "
           "forward pass itself (GPU) was not bit-reproducible there.", ""]
    # main table
    order = ["stac_single", "tce", "full", "feat_only", "safe_mlp", "safe_lstm", "safe_lstm_fp32", "lang_only"]

    def table(wsel, tp="ALL"):
        out = []
        for wn, c in windows:
            if wsel and wn not in wsel:
                continue
            for d in order:
                if d in ("stac_single", "tce"):
                    r = mp[(mp.detector == d) & (mp.window == wn) & (mp.fail_type == tp)]
                    if not len(r):
                        continue
                    r = r.iloc[0]
                    dr = pdiff[(pdiff.detector == d) & (pdiff.window == wn)] if tp == "ALL" else []
                    dtxt = "" if d == "stac_single" or not len(dr) else \
                        f"{100 * dr.iloc[0].diff_vs_stac_single:+.1f} {ci(dr.iloc[0].init_lo, dr.iloc[0].init_hi, 100, 1)} {ci(dr.iloc[0].task_lo, dr.iloc[0].task_hi, 100, 1)}"
                    out.append([wn, c, NAMES[d], f3(r.share), ci(r.init_lo, r.init_hi), ci(r.task_lo, r.task_hi), "", "", "", dtxt, "",
                                f"{int(r.n_pairs)} / {int(r.n_inits)} / {int(r.n_tasks)}"])
                    continue
                r = mp[(mp.detector == d) & (mp.window == wn) & (mp.fail_type == tp) & (mp.stat == "seed_mean")]
                e = mp[(mp.detector == d) & (mp.window == wn) & (mp.fail_type == tp) & (mp.stat == "seed_ensemble")]
                if not len(r):
                    continue
                r, e = r.iloc[0], e.iloc[0]
                row = [wn, c, NAMES[d], f"{r.share:.3f} ± {r.sd_seeds:.3f}", ci(r.init_lo, r.init_hi), ci(r.task_lo, r.task_hi),
                       f3(e.share), ci(e.init_lo, e.init_hi), ci(e.task_lo, e.task_hi)]
                if tp == "ALL":
                    dm = pdiff[(pdiff.detector == d) & (pdiff.window == wn) & (pdiff.stat == "seed_mean")].iloc[0]
                    de = pdiff[(pdiff.detector == d) & (pdiff.window == wn) & (pdiff.stat == "seed_ensemble")].iloc[0]
                    row += [f"{100 * dm.diff_vs_stac_single:+.1f} {ci(dm.init_lo, dm.init_hi, 100, 1)} {ci(dm.task_lo, dm.task_hi, 100, 1)}",
                            f"{100 * de.diff_vs_stac_single:+.1f} {ci(de.init_lo, de.init_hi, 100, 1)} {ci(de.task_lo, de.task_hi, 100, 1)}"]
                else:
                    row += ["", ""]
                row.append(f"{int(r.n_pairs)} / {int(r.n_inits)} / {int(r.n_tasks)}")
                out.append(row)
        return out

    hdr = ["cutoff", "calls", "detector", "share (seed mean ± sd)", "[init]", "[task]", "ensemble", "ens [init]",
           "ens [task]", "seed mean - STAC-Single, points [init] [task]", "ensemble - STAC-Single, points [init] [task]",
           "pairs / inits / tasks"]
    md += ["## Main table: q = 0.25 and q = 0.50", "",
           "Share of matched pairs in which the failing replicate scores higher (0.5 = no separation inside the scene). "
           "STAC-Single / tce are deterministic (one value; the 'seed mean' column holds it).", "",
           RC.fmt_table(table(["q=0.25", "q=0.50"]), hdr),
           "## All cutoffs (incl. the first-call row)", "",
           "'first call' = c = 1: only the first policy call is scored. All pairs are at risk at c = 1.", "",
           RC.fmt_table(table(None), hdr)]
    # ties at first call
    md += ["First-call row, explanation. Hidden-state probes (SAFE): the first-call input is identical across the E "
           "replicates of a cell in 498 / 500 cells (see Checks), so all pairs tie except where it is not; the only "
           "affected pairs are in KITCHEN_SCENE8 moka pots init 8 (seed 3 fails, seed 2 succeeds; the other affected cell, "
           "KITCHEN_SCENE6 init 23, has no failure): SAFE-MLP ensemble 0.9999854 vs 0.9999847 (|diff| 6.8e-7 <= 1e-6, "
           "tie), SAFE-LSTM 0.19993 vs 0.19193 (failing higher) -> SAFE-LSTM 1,189 ties + 1 pair valued 1. ActProbe "
           "full / feat_only: TCE is 0 at the first call, but ACM of the first executed chunk depends on the policy "
           "noise, so the first-call score differs between replicates (not 0.5 by construction); feat_only has the "
           "same share for all 3 seeds (at call 0 its input is ACM alone, the time column and embedding being masked; "
           "the 3 seeds' functions of ACM order the 1,190 pairs the same way). STAC-Single / tce = 0 at call 0 -> all ties. lang_only: no varying input -> all ties.", "",
           ]
    md += ["Pairs with |diff| <= 1e-6 (ties) for the ensembled probe score, per window: "
           + "; ".join(f"{NAMES[d]}: " + ", ".join(f"{wn} {n_ties[(d, 'ens', wn)]}" for wn, _ in windows[:2] + windows[4:5])
                       for d in ["full", "feat_only", "safe_mlp", "safe_lstm", "safe_lstm_fp32", "lang_only"]) + ".", ""]
    # by type
    md += ["## By failure type of the failing rollout (q = 0.25, q = 0.50; types with >= 60 pairs at that cutoff)", "",
           "Failure types = results/rep labels used by A4 (results/own/labels_v3.jsonl for campaign 1, "
           "results/rep/labels_c2.jsonl for campaign 2). Probe cells = seed mean ± sd, ensemble in the second column; "
           "intervals for the seed mean.", ""]
    for wn in ["q=0.25", "q=0.50"]:
        bt = mp[(mp.window == wn) & (mp.fail_type != "ALL") & (mp.detector == "stac_single")]
        tps = [r.fail_type for r in bt.sort_values("n_pairs", ascending=False).itertuples() if r.n_pairs >= 60]
        md.append(f"**{wn}** (types: " + ", ".join(f"{t} {int(bt[bt.fail_type == t].n_pairs.iloc[0])} pairs / "
                                                    f"{int(bt[bt.fail_type == t].n_inits.iloc[0])} inits / {int(bt[bt.fail_type == t].n_tasks.iloc[0])} tasks" for t in tps) + ")\n")
        for t in tps:
            md.append(f"\n*{t}*\n\n" + RC.fmt_table([r[2:9] for r in table([wn], t)],
                                                     ["detector", "share (seed mean ± sd)", "[init]", "[task]", "ensemble",
                                                      "ens [init]", "ens [task]"]))
    md += ["", "## Files", "", "- results/rep_probes/matched_pairs.csv: all windows, all detectors (fail_type ALL); "
           "columns share, sd_seeds, seed0-2, init/task CI, n_pairs / n_inits / n_tasks.",
           "- results/rep_probes/paired_diff.csv: probe (seed mean / ensemble) and tce minus STAC-Single, per pair, all "
           "windows (fractions; x 100 = points).",
           "- results/rep_probes/by_type.csv: as matched_pairs.csv per failure type (all types, all windows).",
           "- results/rep_probes/cache/scores_<det>.npz: per-call scores of every E episode and every campaign-1 "
           "LIBERO-10 episode, seeds 0-2 (keys / off / fold); repro_actprobe.json, repro_safe.json: checks.",
           f"\nAnalysis wall time {time.time() - t0:.0f} s."]
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md) + "\n")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["score", "analyze"])
    ap.add_argument("--family", choices=["actprobe", "safe"])
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    a = ap.parse_args()
    sys.path.insert(0, str(RC.RUN / "src"))
    if a.cmd == "score":
        score_actprobe() if a.family == "actprobe" else score_safe()
    else:
        analyze(a.n_boot)


if __name__ == "__main__":
    main()
