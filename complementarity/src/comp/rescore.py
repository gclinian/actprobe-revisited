"""Calibration scores (W1): per-call scores of EVERY all40 seen-fold model (5 folds x 3 training seeds) on all 3,000
LIBERO-10 episodes of results/rep, plus the part (train / val / test) of every (fold, episode).

Why: score fusion (pre-registration 4.4) converts each detector score into a percentile of a calibration distribution
taken from the fold model's VALIDATION part. The cache of parts 1-3 (results/rep_probes/cache) holds, per episode,
only the scores of the model whose TEST part contains the episode's scene.

Everything is read from the run directory of parts 1-3 (ACTPROBE_AUDIT_ROOT, read-only); nothing is written there.
The numeric paths are those of audit/scripts/rep_probes.py and audit/scripts/rep_probes_tf32check.py, used for ALL
parts (train, val, test) so that calibration and test scores are comparable:
  ActProbe (full, feat_only): official _table1_core.loader / predict on CPU, batch 64, fp32, masks of ownaudit_train.py;
    input [ACM, TCE] (results/rep/calls.npz) z-scored with the model's stored train-part statistics (+1e-7 as in the
    official CachedDataset), t/100 column, instruction embedding by task.
  SAFE-MLP: repo safe_mlp.score_episodes on CPU (fp32, per episode; score = running sum of sigmoid outputs).
  SAFE-LSTM: CPU emulation of the GPU arithmetic of the audit (input GEMM operands rounded to TF32, round to nearest
    with ties away; everything else fp32), copied from rep_probes_tf32check.lstm_manual.
  Hidden states: row-0 [agent-view, wrist, language] pooled prefix vectors (float16 as stored, 2880-d); campaign 1
    from the audit shard <suite>_emb_req.npy, campaign 2 from the raw campaign files (as rep_probes.score_safe).

Part codes: 0 = train, 1 = val, 2 = test (PART_NAMES). Campaign-1 LIBERO-10 episodes are listed in the fold files;
campaign-2 episodes inherit the part of their (task, init) scene, after checking that every listed seed of a scene is
in the same part.
"""
from __future__ import annotations

import json
import os
import pickle
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

PART_NAMES = ["train", "val", "test"]
N_FOLDS = 5
SEEDS = [0, 1, 2]
SETTING = "all40"
D_IN = 2880
# detector id -> (family, variant name in the runs/ tree, name of the parts 1-3 cache used for the check)
DETECTORS = {
    "actprobe_full": ("actprobe", "full", "full"),
    "actprobe_feat_only": ("actprobe", "feat_only", "feat_only"),
    "safe_mlp": ("safe", "safe_mlp", "safe_mlp"),
    "safe_lstm": ("safe", "safe_lstm", "safe_lstm_tf32emu"),
}
VARIANTS = {"full": (True, True, True), "feat_only": (True, False, False)}


def audit_root() -> Path:
    r = os.environ.get("ACTPROBE_AUDIT_ROOT")
    if not r:
        raise SystemExit("ACTPROBE_AUDIT_ROOT is not set (source complementarity/env.sh)")
    return Path(r)


def work_root() -> Path:
    return Path(os.environ["COMP_WORK"])


def paths():
    R = audit_root()
    aud = R / "results/own/audit"
    return dict(root=R, aud=aud, ds=aud / "dataset", folds=aud / "folds" / SETTING, runs=aud / "runs" / SETTING,
                rep=R / "results/rep", cache=R / "results/rep_probes/cache",
                # VALID sets only (episodes re-run on a healthy GPU); the plain campaign1 / campaign2 directories hold
                # the original episodes, partly produced on the faulty GPU, and must not be read
                camp={1: R / "data/smolvla_nominal/campaign1_valid", 2: R / "data/smolvla_nominal/campaign2_valid"},
                actprobe=R / "third_party/actprobe")


def run_dir(fold: int, variant: str, seed: int) -> Path:
    return paths()["runs"] / f"seen_{fold}" / variant / f"seed{seed}"


# ---------------------------------------------------------------------------------------------------------------
# episodes and parts
def load_l10():
    """The 3,000 LIBERO-10 episodes of results/rep/episodes.csv (row order kept) with raw [ACM, TCE] per call."""
    import pandas as pd
    P = paths()
    eps_df = pd.read_csv(P["rep"] / "episodes.csv")
    z = np.load(P["rep"] / "calls.npz", allow_pickle=False)
    pos = {str(k): i for i, k in enumerate(z["keys"])}
    off, acm, tce = z["off"], z["acm"], z["tce"]
    tab = json.loads((P["ds"] / "audit_eps.json").read_text())
    instr = defaultdict(set)
    for r in tab:
        if r["suite"] == "libero_10":
            instr[r["task_id"]].add(r["instruction"])
    assert all(len(v) == 1 for v in instr.values())
    instr = {t: next(iter(v)) for t, v in instr.items()}
    out = []
    for r in eps_df.itertuples():
        i = pos[r.key]
        lo, hi = int(off[i]), int(off[i + 1])
        assert hi - lo == r.n_calls, r.key
        out.append(dict(key=r.key, audit_id=r.key, campaign=int(r.campaign), task_id=r.task, task=r.task,
                        init=int(r.init), seed=int(r.seed), group=r.group, label=int(r.fail), length=int(r.n_calls),
                        in_E=int(r.in_E), instruction=instr[r.task], suite="libero_10",
                        raw=np.stack([acm[lo:hi], tce[lo:hi]], 1).astype(np.float32)))
    assert len(out) == 3000 and len({e["key"] for e in out}) == 3000
    return out


def fold_parts(eps):
    """part (N_FOLDS, N) int8 codes and a report. Campaign-1 episodes: from the fold file; campaign 2: the part of the
    (task, init) scene. Checks: every listed seed of a scene in one part; each scene in exactly one test fold."""
    P = paths()
    pc = {n: i for i, n in enumerate(PART_NAMES)}
    part = np.full((N_FOLDS, len(eps)), -1, np.int8)
    rep = dict(listed_explicitly=0, inherited=0, scenes=len({e["group"] for e in eps}))
    by_group_listed = defaultdict(set)
    for k in range(N_FOLDS):
        fx = json.loads((P["folds"] / f"seen_{k}.json").read_text())
        where = {i: p for p in PART_NAMES for i in fx[p]}
        gpart = defaultdict(set)
        for e in eps:
            if e["key"] in where:
                gpart[e["group"]].add(where[e["key"]])
        bad = {g: v for g, v in gpart.items() if len(v) != 1}
        assert not bad, (k, list(bad.items())[:3])
        for j, e in enumerate(eps):
            if e["key"] in where:
                part[k, j] = pc[where[e["key"]]]
                by_group_listed[e["group"]].add(e["key"])
            else:
                assert e["group"] in gpart, (k, e["key"], "scene not listed at all")
                part[k, j] = pc[next(iter(gpart[e["group"]]))]
    assert (part >= 0).all()
    listed = set().union(*by_group_listed.values())
    rep["listed_explicitly"] = sum(e["key"] in listed for e in eps)
    rep["inherited"] = len(eps) - rep["listed_explicitly"]
    rep["listed_by_campaign"] = {c: sum(e["key"] in listed for e in eps if e["campaign"] == c) for c in (1, 2)}
    # every scene: same part for all its episodes (listed and inherited), one test fold
    groups = defaultdict(list)
    for j, e in enumerate(eps):
        groups[e["group"]].append(j)
    for k in range(N_FOLDS):
        for g, js in groups.items():
            assert len(set(part[k, js].tolist())) == 1, (k, g)
    ntest = (part == pc["test"]).sum(0)
    assert (ntest == 1).all(), "every episode must be in exactly one test fold"
    test_fold = np.argmax(part == pc["test"], axis=0).astype(np.int8)
    rep["all_seeds_of_a_scene_in_one_part"] = True
    rep["each_episode_in_exactly_one_test_fold"] = True
    return part, test_fold, rep


# ---------------------------------------------------------------------------------------------------------------
# ActProbe
def score_actprobe(eps, variants, log=print, stop=None):
    """{variant: array (N_FOLDS, len(SEEDS), n_calls) float64}; also returns norm checks."""
    P = paths()
    REPO = P["actprobe"]
    sys.path[:0] = [str(REPO / "benchmarks/pi0_libero/code"), str(REPO), str(REPO / "scripts")]
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    import _table1_core as core
    from lib import splits

    from lib.methods import actprobe
    emb_all = pickle.load(open(P["ds"] / "instr_emb.pkl", "rb"))
    embeddings = {e["task_id"]: np.asarray(emb_all[e["instruction"]], np.float32) for e in eps}
    base = core.CachedDataset

    class MaskedDataset(base):
        """copy of audit/scripts/ownaudit_train.py MaskedDataset (official z-scoring + t/100, then masks)."""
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
    # train-part statistics recomputed (official fit_norm over the fold's train part, all40, audit inputs)
    tab = json.loads((P["ds"] / "audit_eps.json").read_text())
    c = np.load(P["ds"] / "audit_calls.npz", allow_pickle=False)
    coff, cacm, ctce = c["call_off"], c["acm_e"], c["tce_e"]
    raw_of = {}
    for i, r in enumerate(tab):
        lo, hi = int(coff[i]), int(coff[i + 1])
        raw_of[r["audit_id"]] = np.stack([cacm[lo:hi], ctce[lo:hi]], 1).astype(np.float32)
    # campaign-1 inputs of results/rep equal the audit inputs bit for bit
    mx, n1 = 0.0, 0
    for e in eps:
        if e["campaign"] == 1:
            mx = max(mx, float(np.abs(raw_of[e["key"]] - e["raw"]).max()))
            n1 += 1
    assert mx == 0.0, mx
    checks = dict(raw_c1_vs_audit=dict(episodes=n1, max_abs_diff=mx), norm={})
    stats = {}
    for k in range(N_FOLDS):
        fx = json.loads((P["folds"] / f"seen_{k}.json").read_text())
        stats[k] = splits.fit_norm([dict(raw=raw_of[i]) for i in fx["train"]], key="raw")
    out = {}
    ncalls = sum(e["length"] for e in eps)
    for var in variants:
        MaskedDataset.keep = VARIANTS[var]
        arr = np.full((N_FOLDS, len(SEEDS), ncalls), np.nan)
        t0 = time.time()
        for k in range(N_FOLDS):
            for si, s in enumerate(SEEDS):
                if stop and stop():
                    raise SystemExit("STOP file found")
                ck = torch.load(run_dir(k, var, s) / "model.pt", map_location="cpu", weights_only=False)
                assert ck["variant"] == var and ck["fold"] == f"seen_{k}" and ck["seed"] == s
                assert tuple(ck["keep"]) == VARIANTS[var]
                nm = np.array(ck["norm_mean"], np.float32)
                ns = np.array(ck["norm_std"], np.float32)
                eq = bool(np.array_equal(nm, stats[k][0]) and np.array_equal(ns, stats[k][1]))
                assert eq, (k, var, s)
                checks["norm"][f"seen_{k}/{var}/seed{s}"] = eq
                model = actprobe.ActProbeNet()
                model.load_state_dict(ck["model_state_dict"])
                model.eval()
                preds = core.predict(model, core.loader(eps, embeddings, nm, ns, "pi0_libero"))
                pos = 0
                for p, e in zip(preds, eps):
                    assert p["length"] == e["length"] and p["task_id"] == e["task_id"]
                    arr[k, si, pos:pos + e["length"]] = np.asarray(p["scores"], np.float64)
                    pos += e["length"]
                log(f"actprobe {var} seen_{k} seed{s} done ({time.time() - t0:.0f}s)")
        assert np.isfinite(arr).all()
        out[var] = arr
    core.CachedDataset = base
    return out, checks


# ---------------------------------------------------------------------------------------------------------------
# SAFE
def tf32(a):
    """round float32 to TF32 (10 mantissa bits), round to nearest, ties away (rep_probes_tf32check.tf32)."""
    a = np.ascontiguousarray(a, np.float32)
    b = a.view(np.uint32).astype(np.uint64)
    b = ((b + 0x1000) & 0xFFFFE000).astype(np.uint32)
    return b.view(np.float32)


def lstm_tf32emu(x, sd):
    """SAFE-LSTM forward with the TF32-emulated input GEMM (copy of rep_probes_tf32check.lstm_manual, emu=True).
    sd: state dict tensors converted to numpy beforehand (prepare_lstm)."""
    Wih_r, Whh, b, W, bb = sd
    H = Whh.shape[1]
    xg = (tf32(x) @ Wih_r.T).astype(np.float32)
    h = np.zeros(H, np.float32)
    c = np.zeros(H, np.float32)
    hs = []
    sig = lambda v: 1 / (1 + np.exp(-v))  # noqa: E731
    for t in range(len(x)):
        g = xg[t] + h @ Whh.T + b
        i, f, gg, o = sig(g[:H]), sig(g[H:2 * H]), np.tanh(g[2 * H:3 * H]), sig(g[3 * H:])
        c = (f * c + i * gg).astype(np.float32)
        h = (o * np.tanh(c)).astype(np.float32)
        hs.append(h)
    hs = np.stack(hs)
    return sig((hs @ W.T + bb)[:, 0]).astype(np.float64)


def prepare_lstm(sd):
    Wih = tf32(sd["rnn.weight_ih_l0"].numpy())
    Whh = np.asarray(sd["rnn.weight_hh_l0"].numpy(), np.float32)
    b = (sd["rnn.bias_ih_l0"].numpy() + sd["rnn.bias_hh_l0"].numpy()).astype(np.float32)
    return Wih, Whh, b, sd["fc.weight"].numpy(), sd["fc.bias"].numpy()


def campaign_files():
    P = paths()
    f = {}
    for camp in (1, 2):
        recs = {}
        with open(P["camp"][camp] / "episodes.jsonl") as fh:   # same rule as apdata.common.read_records
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                recs[r["key"]] = r
        for r in recs.values():
            if r.get("error") or r.get("success") is None or not r.get("file"):
                continue
            if r["bench"] == "libero_10":
                assert str(r.get("gpu")) == "1", (r["key"], r.get("gpu"))   # valid-set episodes only
                f[r["key"]] = P["camp"][camp] / r["file"]
    return f


def load_hidden(eps, log=print):
    """(n_calls, 2880) float16 hidden states of the 3,000 episodes, row order = eps order. Campaign 1 from the audit
    shard, campaign 2 from the raw campaign files; campaign-1 raw files are checked against the shard on a sample."""
    P = paths()
    tab = {r["audit_id"]: r for r in json.loads((P["ds"] / "audit_eps.json").read_text())}
    shard = np.load(P["ds"] / "libero_10_emb_req.npy", mmap_mode="r")
    files = campaign_files()
    ncalls = sum(e["length"] for e in eps)
    H = np.empty((ncalls, D_IN), np.float16)
    pos, t0 = 0, time.time()
    chk = dict(c1_rawfile_vs_shard_episodes=0, c1_rawfile_vs_shard_max_abs_diff=0.0)
    for j, e in enumerate(eps):
        L = e["length"]
        if e["campaign"] == 1:
            r = tab[e["key"]]
            assert r["suite"] == "libero_10" and r["hs_hi"] - r["hs_lo"] == L
            x = np.asarray(shard[r["hs_lo"]:r["hs_hi"]]).reshape(L, -1)
            if j % 10 == 0:   # sample check: the raw campaign file gives the same vectors
                with np.load(files[e["key"]], allow_pickle=False) as z:
                    y = np.asarray(z["emb"])[:, 0, :3].astype(np.float16).reshape(L, -1)
                d = float(np.abs(x.astype(np.float32) - y.astype(np.float32)).max())
                chk["c1_rawfile_vs_shard_episodes"] += 1
                chk["c1_rawfile_vs_shard_max_abs_diff"] = max(chk["c1_rawfile_vs_shard_max_abs_diff"], d)
        else:
            with np.load(files[e["key"]], allow_pickle=False) as z:
                em = np.asarray(z["emb"])
                mj = json.loads(str(z["meta_json"]))
            assert em.shape[0] == L, (e["key"], em.shape, "n_calls differs from results/rep")
            assert mj.get("instruction") == e["instruction"], e["key"]
            x = em[:, 0, :3].astype(np.float16).reshape(L, -1)
        H[pos:pos + L] = x
        pos += L
        if (j + 1) % 500 == 0:
            log(f"  hidden states {j + 1}/{len(eps)} ({time.time() - t0:.0f}s)")
    assert pos == ncalls and np.isfinite(H.astype(np.float32)).all()
    assert chk["c1_rawfile_vs_shard_max_abs_diff"] == 0.0, chk
    return H, chk


def safe_norm_stats(k, log=print):
    """official fit_norm (float32 mean / std + 1e-8) over the all40 TRAIN part of fold k, hidden states of the shard."""
    P = paths()
    tab = {r["audit_id"]: r for r in json.loads((P["ds"] / "audit_eps.json").read_text())}
    fx = json.loads((P["folds"] / f"seen_{k}.json").read_text())
    shards = {}
    xs = []
    for i in fx["train"]:
        r = tab[i]
        if r["suite"] not in shards:
            shards[r["suite"]] = np.load(P["ds"] / f"{r['suite']}_emb_req.npy", mmap_mode="r")
        x = np.asarray(shards[r["suite"]][r["hs_lo"]:r["hs_hi"]], np.float32)
        xs.append(x.reshape(x.shape[0], -1))
    arr = np.concatenate(xs, axis=0)
    mean = arr.mean(0).astype(np.float32)
    std = (arr.std(0) + 1e-8).astype(np.float32)
    return mean, std


def score_safe_fold(k, eps, H, dets, check_norm=True, log=print):
    """{det: (len(SEEDS), n_calls) float64} for fold k; dets subset of ['safe_mlp', 'safe_lstm']."""
    P = paths()
    REPO = P["actprobe"]
    if str(REPO / "benchmarks/pi05_robocasa/code") not in sys.path:
        sys.path[:0] = [str(REPO / "benchmarks/pi05_robocasa/code"), str(REPO), str(REPO / "scripts")]
    import torch
    torch.set_num_threads(1)
    from lib.methods import safe_mlp
    ncalls = H.shape[0]
    stats = safe_norm_stats(k, log) if check_norm else None
    out, norm = {}, {}
    t0 = time.time()
    for det in dets:
        arr = np.full((len(SEEDS), ncalls), np.nan)
        for si, s in enumerate(SEEDS):
            ck = torch.load(run_dir(k, det, s) / "model.pt", map_location="cpu", weights_only=False)
            nm, ns = ck["norm_mean"], ck["norm_std"]
            if stats is not None:
                eq = bool(np.array_equal(nm, stats[0]) and np.array_equal(ns, stats[1]))
                assert eq, (k, det, s)
                norm[f"seen_{k}/{det}/seed{s}"] = eq
            if det == "safe_mlp":
                model = safe_mlp.SafeMLP(input_dim=D_IN, hidden=256)
                model.load_state_dict(ck["model_state_dict"])
                model.eval()
            else:
                sd = prepare_lstm(ck["model_state_dict"])
            pos = 0
            for e in eps:
                L = e["length"]
                x = ((H[pos:pos + L].astype(np.float32) - nm) / ns).astype(np.float32)
                if det == "safe_mlp":
                    r = safe_mlp.score_episodes(model, [dict(normed_hs=x, length=L, label=e["label"],
                                                             task_id=e["task_id"])], "cpu")[0]
                    sc = np.asarray(r["scores"], np.float64)
                else:
                    sc = lstm_tf32emu(x, sd)
                assert len(sc) == L
                arr[si, pos:pos + L] = sc
                pos += L
            log(f"{det} seen_{k} seed{s} done ({time.time() - t0:.0f}s)")
        assert np.isfinite(arr).all()
        out[det] = arr
    return out, norm


# ---------------------------------------------------------------------------------------------------------------
# output, checks, counts
def offsets(eps):
    return np.concatenate([[0], np.cumsum([e["length"] for e in eps])]).astype(np.int64)


def save_allfolds(path, det, eps, part, test_fold, scores, extra_meta):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    meta = dict(detector=det, part_names=PART_NAMES, folds=[f"seen_{k}" for k in range(N_FOLDS)], seeds=SEEDS,
                layout="scores[fold, seed, off[i]:off[i+1]] = per-call scores of episode i (keys[i]) by the model of "
                       "fold `fold`, training seed SEEDS[seed]; part[fold, i] in {0 train, 1 val, 2 test}", **extra_meta)
    with open(tmp, "wb") as fh:
        np.savez_compressed(fh, keys=np.array([e["key"] for e in eps], dtype=str), off=offsets(eps),
                            campaign=np.array([e["campaign"] for e in eps], np.int8),
                            seed=np.array([e["seed"] for e in eps], np.int8),
                            label=np.array([e["label"] for e in eps], np.int8),
                            n_calls=np.array([e["length"] for e in eps], np.int16),
                            in_E=np.array([e["in_E"] for e in eps], np.int8),
                            group=np.array([e["group"] for e in eps], dtype=str),
                            part=part, test_fold=test_fold, scores=scores,
                            meta_json=np.array(json.dumps(meta)))
    os.replace(tmp, path)


def load_allfolds(path):
    z = np.load(path, allow_pickle=False)
    return {k: z[k] for k in z.files}


def check_vs_cache(det, eps, test_fold, scores):
    """max |score of the episode's test-fold model - parts 1-3 cache|, per seed and campaign."""
    P = paths()
    cname = DETECTORS[det][2]
    z = np.load(P["cache"] / f"scores_{cname}.npz", allow_pickle=False)
    cpos = {str(k): i for i, k in enumerate(z["keys"])}
    coff = z["off"]
    cfold = z["fold"]
    off = offsets(eps)
    rows = []
    fold_mismatch = 0
    for si, s in enumerate(SEEDS):
        cs = z[f"seed{s}"]
        mx = {1: 0.0, 2: 0.0}
        n = {1: 0, 2: 0}
        for i, e in enumerate(eps):
            ci = cpos[e["key"]]
            if si == 0 and str(cfold[ci]) != f"seen_{test_fold[i]}":
                fold_mismatch += 1
            ref = cs[coff[ci]:coff[ci + 1]]
            mine = scores[test_fold[i], si, off[i]:off[i + 1]]
            assert len(ref) == len(mine)
            mx[e["campaign"]] = max(mx[e["campaign"]], float(np.abs(mine - ref).max()))
            n[e["campaign"]] += 1
        for c in (1, 2):
            rows.append(dict(detector=det, reference=f"scores_{cname}.npz", seed=s, campaign=c, episodes=n[c],
                             max_abs_diff=mx[c]))
    assert fold_mismatch == 0, fold_mismatch
    return rows


def check_vs_stored_val(det, eps, part, scores):
    """campaign-1 validation episodes: max |mine - val_scores.npz stored at training time| (informative: the stored
    validation scores come from the training device)."""
    variant = DETECTORS[det][1]
    pos = {e["key"]: i for i, e in enumerate(eps)}
    off = offsets(eps)
    rows = []
    for k in range(N_FOLDS):
        for si, s in enumerate(SEEDS):
            d = run_dir(k, variant, s)
            em = json.loads((d / "val_episodes.json").read_text())
            z = np.load(d / "val_scores.npz")
            mx, n = 0.0, 0
            for j, x in enumerate(em):
                i = pos.get(x["audit_id"])
                if i is None:
                    continue
                assert part[k, i] == 1
                ref = z[f"episode_{j}"]
                mine = scores[k, si, off[i]:off[i + 1]]
                assert len(ref) == len(mine)
                mx, n = max(mx, float(np.abs(mine - ref).max())), n + 1
            rows.append(dict(detector=det, fold=f"seen_{k}", seed=s, c1_val_episodes=n, max_abs_diff=mx))
    return rows


def counts(eps, part, cuts=(13, 25)):
    """per fold and part: scenes, episodes (all / E), and per cutoff the episodes still running (n_calls >= c)."""
    rows = []
    L = np.array([e["length"] for e in eps])
    inE = np.array([e["in_E"] for e in eps]) == 1
    lab = np.array([e["label"] for e in eps])
    camp = np.array([e["campaign"] for e in eps])
    grp = np.array([e["group"] for e in eps])
    for k in range(N_FOLDS):
        for pi, pn in enumerate(PART_NAMES):
            m = part[k] == pi
            r = dict(fold=f"seen_{k}", part=pn, scenes=len(set(grp[m])), episodes=int(m.sum()),
                     episodes_c1=int((m & (camp == 1)).sum()), episodes_c2=int((m & (camp == 2)).sum()),
                     episodes_E=int((m & inE).sum()), failures=int((m & (lab == 1)).sum()))
            for c in cuts:
                mc = m & (L >= c)
                r[f"running_c{c}"] = int(mc.sum())
                r[f"running_c{c}_fail"] = int((mc & (lab == 1)).sum())
                r[f"running_c{c}_success"] = int((mc & (lab == 0)).sum())
                r[f"running_c{c}_E"] = int((mc & inE).sum())
                r[f"running_c{c}_scenes"] = len(set(grp[mc]))
            rows.append(r)
    return rows


def pair_effect_vs_cache(det, eps, test_fold, scores, cuts=(13, 25), tol=1e-6):
    """Effect of the remaining test-fold differences on the same-scene matched pairs (pre-registration 1-2: every
    (failed, successful) pair of E replicates of one scene, successful one running at c; running max over calls
    0..c-1; tie if |diff| <= 1e-6). Returns per seed and cutoff: pairs, pairs whose value differs, share (cache, new)."""
    P = paths()
    z = np.load(P["cache"] / f"scores_{DETECTORS[det][2]}.npz", allow_pickle=False)
    cpos = {str(k): i for i, k in enumerate(z["keys"])}
    coff = z["off"]
    off = offsets(eps)
    byg = defaultdict(list)
    for i, e in enumerate(eps):
        if e["in_E"]:
            byg[e["group"]].append(i)
    rows = []
    for si, s in enumerate(SEEDS):
        cs = z[f"seed{s}"]
        for c in cuts:
            def mx_cache(i):
                ci = cpos[eps[i]["key"]]
                return float(cs[coff[ci]:coff[ci] + c].max())

            def mx_new(i):
                return float(scores[test_fold[i], si, off[i]:off[i] + c].max())

            va, vb = [], []
            for g, js in byg.items():
                F = [i for i in js if eps[i]["label"] == 1]
                S = [i for i in js if eps[i]["label"] == 0 and eps[i]["length"] >= c]
                for f in F:
                    for t in S:
                        for fn, out in ((mx_cache, va), (mx_new, vb)):
                            d = fn(f) - fn(t)
                            out.append(1.0 if d > tol else (0.5 if d >= -tol else 0.0))
            va, vb = np.array(va), np.array(vb)
            rows.append(dict(detector=det, seed=s, cutoff_calls=c, pairs=len(va), pairs_value_changed=int((va != vb).sum()),
                             share_cache=float(va.mean()), share_allfolds=float(vb.mean()),
                             share_abs_diff=float(abs(va.mean() - vb.mean()))))
    return rows
