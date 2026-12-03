"""[exp-V1] Scene decomposition of the same-task at-risk AUROC on the exact-replicate set E (SmolVLA LIBERO-10), for
every detector with per-episode scores on all of E; pi0 block; first-call table of the released-data audit.

  python -B scripts/rep_decomp.py [--n-boot 2000]          (CPU only; analysis env: source env.sh)
  (driver: scripts/rep_decomp.sh)

Definitions are taken from the pipeline, not re-invented:
  * E, scene (= LIBERO-10 (task, init)), labels, per-call series, cutoffs: scripts/rep_analysis.py (Data, cut_of;
    q = 0.25 -> 13 SmolVLA calls / 25 pi0 calls, q = 0.50 -> 25 / 50).
  * Episode score at cutoff c = max over calls 0..c-1 of the detector's series (running max; for cumulative
    detectors the series is the cumulative sum, as Data.series). This is rep_pi0_analysis.level_row / rep_probes.rmax_at.
  * At risk: successes with n_calls >= c; failures always enter (every failure runs to the step limit; asserted).
  * Pair value: 1 if the failing (or, for (g)/(h), the 'positive') episode's score is higher, 0.5 tie, 0 lower.
    Ties: exact equality for training-free scores (A4 rule), |diff| <= 1e-6 for learned probes (rep_probes.TOL),
    pre-execution predictions rounded to 1e-10 then exact (pre_eval.py).
  * Learned probes: per-call scores of results/rep_probes/cache/scores_<det>.npz (fold model whose test part holds the
    scene); 'seed mean' = mean over the 3 training seeds of the per-pair values (B5 convention, the main statistic);
    'seed ensemble' = per-call mean of the 3 seeds, then the statistic (csv only). SAFE-LSTM = TF32-emulated scores
    (rep_probes main row); CPU fp32 = sensitivity row (csv only). Every scene is scored by ONE of 5 fold models
    (seen_0..4). Main probe rows ('seed_mean'): pairs between scenes only when both scenes are scored by the same
    fold model (as audit_CV and pre_eval: AUROC never across models); within-scene pairs are unaffected. Rows
    '*_allfolds': every same-task pair, scores of different fold models compared directly (the lang_only sanity probe,
    constant inside a task for one model, is not 50 there). STAC-Single / tce are also given on the probes' pair set
    ('deterministic_probe_fold_pairs') for a like-for-like comparison.
  * Pre-execution predictors (results/pre/main/preds_seed{0..4}.npz, held-out-scene predictions, signal a / b): pairs
    only inside one task AND one outer test fold (pre_eval.py: scores of different fold models are never compared);
    value averaged over the 5 fold seeds (point and inside every bootstrap replicate).
Scene types (from ALL E replicates of the scene, not only the at-risk ones): never-fail k = 0, always-fail k = n,
mixed 0 < k < n. Mixed split for (g): low = k/n < 0.5, high = k/n >= 0.5 (choice of this script).
Contrasts (all inside one task; F = failure, S = at-risk success):
  a  all F x S pairs                       b  F x S of the same scene (= A4 matched pairs)
  c  F x S of different scenes             b-c
  d  F of mixed scenes x S of OTHER scenes e  F of always-fail scenes x S of other scenes   e-d
  f  F of mixed x S of OTHER mixed scenes  f-b
  g  S of mixed scenes (positive) x S of never-fail scenes; g_low / g_high by the mixed scene's failure fraction
  h  F of always-fail scenes (positive) x F of mixed scenes
  i  per task a / b / c; b scene-weighted (mean over scenes of the scene's share) and task-weighted (mean over tasks)
Bootstrap (2000; the pipeline's resamples D.W = rep_common.boot_weights(g_task, 2000, 20261118)):
  [init] scenes resampled within task; a pair of two DIFFERENT scenes g, h gets weight w_g * w_h, a pair inside one
         scene gets w_g (A4 / pair_stats convention: a scene drawn twice contributes its own pairs twice; pairs
         between two copies of one scene are NOT counted, they would be within-scene pairs labelled 'between').
  [task] tasks resampled; every pair of task t gets the multiplicity m_t (linear).
  Differences are computed inside every bootstrap replicate. Percentile 95 %.
  Reproduction rows use the pipeline's own conventions: rep_pi0_analysis.score_auroc (all same-task pairs: w_f * w_s
  for every pair incl. the w_g^2 of same-scene pairs, task m_t^2) and pre_eval.auc_point_boot (w_f * w_s, task m_t).
Out: results/rep_decomp/summary.md + csv files (see the summary's file list).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import g0b_pending as GP  # noqa: E402  [exp-G0B] G0B_PI0_PENDING=1: pi0 parts written as "not yet re-run"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = RC.RUN / "results/rep_decomp"
PROBE_CACHE = RC.RUN / "results/rep_probes/cache"
PRE_DIR = RC.RUN / "results/pre/main"
QS = [0.25, 0.50]
TOL_PROBE = 1e-6
SEEDS = [0, 1, 2]
TF_DETS = ["stac_single", "tce", "stac_energy", "samp_var", "samp_var_cum"]   # rep_analysis.DETS
EXTRA_DETS = {"acm": "rmax", "stac_multi": "cumsum"}                          # not pipeline detectors (csv only)
PROBES = {"full": "full", "feat_only": "feat_only", "safe_mlp": "safe_mlp", "safe_lstm": "safe_lstm_tf32emu",
          "safe_lstm_fp32": "safe_lstm", "lang_only": "lang_only"}
NAMES = {"stac_single": "STAC-Single (cumulative tce)", "tce": "tce (per call, running max)",
         "stac_energy": "STAC energy distance (cumulative)", "samp_var": "sample variance (running max)",
         "samp_var_cum": "sample variance (cumulative)", "acm": "acm chunk magnitude (running max; extra)",
         "stac_multi": "stac_multi (cumulative; extra)", "full": "ActProbe full", "feat_only": "ActProbe action-only (feat_only)",
         "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM (TF32-emulated, main)",
         "safe_lstm_fp32": "SAFE-LSTM (CPU fp32, sensitivity)", "lang_only": "ActProbe lang_only (sanity)"}
CONTRASTS = ["a", "b", "c", "d", "e", "f", "g", "g_low", "g_high", "h", "b_scene_w", "b_task_w"]
DIFFS = [("b-c", "b", "c"), ("e-d", "e", "d"), ("f-b", "f", "b")]
LABEL = {"a": "(a) all same-task pairs", "b": "(b) inside one scene (matched pairs)", "c": "(c) between scenes",
         "b-c": "(b)-(c)", "d": "(d) F mixed x S other scenes", "e": "(e) F always-fail x S other scenes",
         "e-d": "(e)-(d)", "f": "(f) F mixed x S other mixed scenes", "f-b": "(f)-(b)",
         "g": "(g) S mixed vs S never-fail", "g_low": "(g) S mixed low (k/n<0.5) vs S never-fail",
         "g_high": "(g) S mixed high (k/n>=0.5) vs S never-fail", "h": "(h) F always-fail vs F mixed",
         "b_scene_w": "(i) (b) scene-weighted", "b_task_w": "(i) (b) task-weighted",
         "a_pipeline": "(a) pipeline bootstrap convention"}


def cmp(a, b, tol):
    d = a[:, None] - b[None, :]
    if tol == 0:
        return np.where(d > 0, 1.0, np.where(d == 0, 0.5, 0.0))
    return np.where(d > tol, 1.0, np.where(d >= -tol, 0.5, 0.0))


def agg(M, ga, gb, G):
    """Sum a (na, nb) pair matrix into (G, G) by the local scene index of rows / columns."""
    U = np.zeros((G, G))
    np.add.at(U, (ga[:, None], gb[None, :]), M)
    return U


class Decomp:
    """Scene-level pair sums for one data set (policy) and one cutoff."""

    def __init__(self, D, c):
        self.D, self.c = D, c
        self.B = D.B
        self.Wi, self.Wt = D.W["init"], D.W["task"]
        self.tasks = []
        for ti, t in enumerate(D.tasks):
            gl = [gi for gi, g in enumerate(D.inits) if g[0] == t]
            eps = [r for gi in gl for r in D.E.get(D.inits[gi], {}).values()]
            if not eps:
                continue
            loc = {gi: j for j, gi in enumerate(gl)}
            n = D.n[gl]
            k = D.k[gl]
            typ = np.where(k == 0, "never", np.where(k == n, "always", "mixed"))
            frac = np.where(n > 0, k / np.maximum(n, 1), np.nan)
            F = [r for r in eps if r.fail == 1]
            assert all(int(r.n_calls) >= c for r in F), "a failure ends before the cutoff"
            S = [r for r in eps if r.fail == 0 and int(r.n_calls) >= c]
            self.tasks.append(dict(t=t, ti=ti, gl=np.array(gl), G=len(gl), typ=typ, frac=frac, n=n, k=k,
                                   F=F, S=S, gF=np.array([loc[D.gix[(r.task, r.init)]] for r in F], int),
                                   gS=np.array([loc[D.gix[(r.task, r.init)]] for r in S], int)))

    # ---------------------------------------------------------------------------------------------------------
    def sums(self, score, tol, block=None):
        """score: dict uid -> float. block: optional (G_all,) array; pairs only between scenes of the same block.
        Returns per task dict of (U, N) scene matrices for FS, SS, FF."""
        out = []
        for T in self.tasks:
            G = T["G"]
            sf = np.array([score[r.uid] for r in T["F"]], float)
            ss = np.array([score[r.uid] for r in T["S"]], float)
            gF, gS = T["gF"], T["gS"]
            res = {}
            for kind, (a, ga, b, gb) in {"FS": (sf, gF, ss, gS), "SS": (ss, gS, ss, gS), "FF": (sf, gF, sf, gF)}.items():
                if len(a) and len(b):
                    U = agg(cmp(a, b, tol), ga, gb, G)
                    N = agg(np.ones((len(a), len(b))), ga, gb, G)
                else:
                    U = np.zeros((G, G))
                    N = np.zeros((G, G))
                if block is not None:
                    bl = block[T["gl"]]
                    same = (bl[:, None] == bl[None, :]).astype(float)
                    U, N = U * same, N * same
                res[kind] = (U, N)
            out.append(res)
        return out

    def masks(self, T):
        typ, frac = T["typ"], T["frac"]
        G = T["G"]
        off = 1.0 - np.eye(G)
        mix = typ == "mixed"
        alw = typ == "always"
        nev = typ == "never"
        low = mix & (frac < 0.5)
        high = mix & (frac >= 0.5)
        o = lambda r, cl: np.outer(r, cl).astype(float)   # noqa: E731
        allg = np.ones(G, bool)
        return {
            "a": ("FS", None, np.ones((G, G))),
            "b": ("FS", None, np.eye(G)),
            "c": ("FS", None, off),
            "d": ("FS", None, o(mix, allg) * off),
            "e": ("FS", None, o(alw, allg) * off),
            "f": ("FS", None, o(mix, mix) * off),
            "g": ("SS", None, o(mix, nev)),
            "g_low": ("SS", None, o(low, nev)),
            "g_high": ("SS", None, o(high, nev)),
            "h": ("FF", None, o(alw, mix)),
        }

    def stats(self, sums_list, conv="mine"):
        """sums_list: list over variants (seeds) of self.sums(...) outputs. The statistic = mean over variants of the
        ratio. Returns dict contrast -> dict(point, pairs, n_scenes, init (B,), task (B,), per_task)."""
        B = self.B
        res = {}
        for name in ["a", "b", "c", "d", "e", "f", "g", "g_low", "g_high", "h", "a_pipeline", "a_pre"]:
            pts, bis, bts, npairs, nsc = [], [], [], [], []
            per_task = defaultdict(list)
            for sums in sums_list:
                num_p = den_p = 0.0
                num_i = np.zeros(B)
                den_i = np.zeros(B)
                num_t = np.zeros(B)
                den_t = np.zeros(B)
                scenes = set()
                for T, S in zip(self.tasks, sums):
                    mk = self.masks(T)
                    base = "a" if name in ("a_pipeline", "a_pre") else name
                    kind, _, M = mk[base]
                    U, N = S[kind]
                    Um, Nm = U * M, N * M
                    u, nn = Um.sum(), Nm.sum()
                    if nn == 0:
                        per_task[T["ti"]].append((np.nan, 0, np.full(B, np.nan)))
                        continue
                    W = self.Wi[:, T["gl"]]
                    mt = self.Wt[:, T["gl"][0]]
                    if name in ("a_pipeline", "a_pre"):
                        bu = ((W @ Um) * W).sum(1)
                        bn = ((W @ Nm) * W).sum(1)
                        tw = mt ** 2 if name == "a_pipeline" else mt
                    else:
                        dU, dN = np.diag(Um), np.diag(Nm)
                        Uo, No = Um - np.diag(dU), Nm - np.diag(dN)
                        bu = W @ dU + ((W @ Uo) * W).sum(1)
                        bn = W @ dN + ((W @ No) * W).sum(1)
                        tw = mt
                    num_p += u
                    den_p += nn
                    num_i += bu
                    den_i += bn
                    num_t += tw * u
                    den_t += tw * nn
                    rows_, cols_ = np.nonzero(Nm)
                    scenes |= {(T["ti"], int(x)) for x in np.concatenate([rows_, cols_])}
                    per_task[T["ti"]].append((u / nn, nn, np.where(bn > 0, bu / np.maximum(bn, 1e-12), np.nan)))
                if den_p == 0:
                    pts.append(np.nan)
                    bis.append(np.full(B, np.nan))
                    bts.append(np.full(B, np.nan))
                    npairs.append(0)
                    nsc.append(0)
                    continue
                pts.append(num_p / den_p)
                bis.append(np.where(den_i > 0, num_i / np.maximum(den_i, 1e-12), np.nan))
                bts.append(np.where(den_t > 0, num_t / np.maximum(den_t, 1e-12), np.nan))
                npairs.append(den_p)
                nsc.append(len(scenes))
            pt = {ti: (float(np.mean([x[0] for x in v])), float(np.mean([x[1] for x in v])),
                       np.mean([x[2] for x in v], 0)) for ti, v in per_task.items()}
            res[name] = dict(point=float(np.mean(pts)), pairs=float(np.mean(npairs)), n_scenes=int(np.max(nsc)),
                             init=np.mean(bis, 0), task=np.mean(bts, 0), per_task=pt)
        # (i) scene-weighted and task-weighted b
        sw_p, sw_i, sw_t, tw_p, tw_i, tw_t = [], [], [], [], [], []
        for sums in sums_list:
            v, gg, tt = [], [], []
            for T, S in zip(self.tasks, sums):
                U, N = S["FS"]
                d = np.diag(N)
                for j in np.flatnonzero(d > 0):
                    v.append(U[j, j] / d[j])
                    gg.append(T["gl"][j])
                    tt.append(T["ti"])
            v, gg = np.array(v), np.array(gg)
            Wg = self.Wi[:, gg]
            Wtg = self.Wt[:, gg]
            sw_p.append(v.mean())
            sw_i.append((Wg @ v) / np.maximum(Wg.sum(1), 1e-12))
            sw_t.append((Wtg @ v) / np.maximum(Wtg.sum(1), 1e-12))
        pb = res["b"]["per_task"]
        tis = sorted(pb)
        tw_p = float(np.mean([pb[ti][0] for ti in tis]))
        Mi = np.stack([pb[ti][2] for ti in tis], 1)              # (B, T) per-task init-bootstrap ratios
        tw_i = np.nanmean(Mi, 1)
        mt = np.stack([self.Wt[:, self.tasks[[T["ti"] for T in self.tasks].index(ti)]["gl"][0]] for ti in tis], 1)
        pv = np.array([pb[ti][0] for ti in tis])
        tw_t = (mt @ pv) / np.maximum(mt.sum(1), 1e-12)
        res["b_scene_w"] = dict(point=float(np.mean(sw_p)), pairs=res["b"]["pairs"], n_scenes=res["b"]["n_scenes"],
                                init=np.mean(sw_i, 0), task=np.mean(sw_t, 0), per_task={})
        res["b_task_w"] = dict(point=tw_p, pairs=res["b"]["pairs"], n_scenes=res["b"]["n_scenes"], init=tw_i,
                               task=tw_t, per_task={})
        for nm, x, y in DIFFS:
            res[nm] = dict(point=res[x]["point"] - res[y]["point"], pairs=np.nan, n_scenes=0,
                           init=res[x]["init"] - res[y]["init"], task=res[x]["task"] - res[y]["task"], per_task={})
        return res

    def scene_counts(self, block=None):
        c = Counter()
        for T in self.tasks:
            c.update(T["typ"].tolist())
        return dict(c)


# ======================================================================================================== scores
def rmax(series, c):
    return float(np.max(series[:c]))


def tf_scores(D, det, c):
    out = {}
    for uid, s in D.series.items():
        if det in s:
            out[uid] = rmax(s[det], c)
        else:
            raw = D.f[uid][det]
            out[uid] = rmax(np.cumsum(raw) if EXTRA_DETS[det] == "cumsum" else raw, c)
    return out


def load_probe(det):
    z = np.load(PROBE_CACHE / f"scores_{PROBES[det]}.npz", allow_pickle=False)
    off = z["off"]
    arr = {s: z[f"seed{s}"] for s in SEEDS}
    out = {}
    for i, k in enumerate(z["keys"]):
        lo, hi = int(off[i]), int(off[i + 1])
        out[str(k)] = {s: arr[s][lo:hi] for s in SEEDS}
        out[str(k)]["ens"] = np.mean([out[str(k)][s] for s in SEEDS], axis=0)
        out[str(k)]["fold"] = str(z["fold"][i])
    return out


def probe_blocks(D, P):
    """(G_all,) int array: index of the fold model that scores the scene (-1: scene not in E). Asserts one model per
    scene."""
    block = np.full(len(D.inits), -1)
    names = sorted({v["fold"] for v in P.values()})
    for g, d in D.E.items():
        fs = {P[uid]["fold"] for uid in d}
        assert len(fs) == 1, (g, fs)
        block[D.gix[g]] = names.index(fs.pop())
    return block


def row_of(policy, det, stat, q, c, replan, name, r):
    lo, hi = RC.ci(r["init"])
    tlo, thi = RC.ci(r["task"])
    return dict(policy=policy, detector=det, stat=stat, q=q, cut_calls=c, cut_steps=c * replan, contrast=name,
                label=LABEL.get(name, name), auroc=100 * r["point"], init_lo=100 * lo, init_hi=100 * hi,
                task_lo=100 * tlo, task_hi=100 * thi, n_pairs=r["pairs"], n_scenes=r["n_scenes"])


def per_task_rows(policy, det, stat, q, c, D, res):
    rows = []
    for name in ("a", "b", "c"):
        for ti, (p, nn, bt) in sorted(res[name]["per_task"].items()):
            lo, hi = RC.ci(bt)
            rows.append(dict(policy=policy, detector=det, stat=stat, q=q, cut_calls=c, contrast=name,
                             task=D.tasks[ti], auroc=100 * p if nn else np.nan, init_lo=100 * lo, init_hi=100 * hi,
                             n_pairs=nn))
    return rows


# ======================================================================================================== main parts
def run_policy(D, policy, dets, probe_sets, pre, log):
    rows, trows = [], []
    for q in QS:
        c = RA.cut_of(q, D)
        X = Decomp(D, c)
        log(f"{policy} q={q}: c={c} calls, scenes {X.scene_counts()}")
        pblock = probe_blocks(D, next(iter(probe_sets.values()))) if probe_sets else None
        for det in dets:
            sc = tf_scores(D, det, c)
            res = X.stats([X.sums(sc, 0.0)])
            for name, r in res.items():
                if name == "a_pre":
                    continue
                rows.append(row_of(policy, det, "deterministic", q, c, D.replan, name, r))
            trows += per_task_rows(policy, det, "deterministic", q, c, D, res)
            if pblock is not None and det in ("stac_single", "tce"):
                # the same pair set as the probes' same-fold-model rows (pairs only between scenes of one fold model)
                res = X.stats([X.sums(sc, 0.0, block=pblock)])
                for name, r in res.items():
                    if name not in ("a_pre", "a_pipeline"):
                        rows.append(row_of(policy, det, "deterministic_probe_fold_pairs", q, c, D.replan, name, r))
                trows += per_task_rows(policy, det, "deterministic_probe_fold_pairs", q, c, D, res)
        for det, P in probe_sets.items():
            sc = {s: {uid: rmax(v[s], c) for uid, v in P.items()} for s in SEEDS + ["ens"]}
            assert np.array_equal(probe_blocks(D, P), pblock)
            # main: pairs only between scenes scored by the SAME fold model (as audit_CV / pre_eval: never across
            # models); '_allfolds': every same-task pair, scores of different fold models compared directly
            for stat, blk in (("seed_mean", pblock), ("seed_mean_allfolds", None)):
                res = X.stats([X.sums(sc[s], TOL_PROBE, block=blk) for s in SEEDS])
                for name, r in res.items():
                    if name not in ("a_pre", "a_pipeline"):
                        rows.append(row_of(policy, det, stat, q, c, D.replan, name, r))
                trows += per_task_rows(policy, det, stat, q, c, D, res)
            for stat, blk in (("seed_ensemble", pblock), ("seed_ensemble_allfolds", None)):
                res = X.stats([X.sums(sc["ens"], TOL_PROBE, block=blk)])
                for name, r in res.items():
                    if name not in ("a_pre", "a_pipeline"):
                        rows.append(row_of(policy, det, stat, q, c, D.replan, name, r))
            log(f"  {det} q={q} done")
        if pre is not None:
            for (sig, model), (scs, folds) in pre.items():
                sl = [X.sums(s, 0.0, block=f) for s, f in zip(scs, folds)]
                res = X.stats(sl)
                for name, r in res.items():
                    if name != "a_pipeline":
                        rows.append(row_of(policy, f"pre_{sig}_{model}", "fold_seed_mean", q, c, D.replan, name, r))
            log(f"  pre-execution predictors q={q} done")
    return pd.DataFrame(rows), pd.DataFrame(trows)


def load_pre(D):
    """{(signal, model): ([score dict per fold seed], [block array (G_all,) per fold seed])}; scores rounded to 1e-10
    as pre_eval.py."""
    out = defaultdict(lambda: ([], []))
    for R in range(5):
        z = np.load(PRE_DIR / f"preds_seed{R}.npz", allow_pickle=False)
        keys = [str(k) for k in z["keys"]]
        key2uid = {r.key: r.uid for r in D.eps.itertuples()}
        uids = [key2uid[k] for k in keys]
        fold = z["fold"]
        block = np.full(len(D.inits), -1)
        ep = D.eps.set_index("uid")
        for uid, f in zip(uids, fold):
            gi = D.gix[(ep.at[uid, "task"], int(ep.at[uid, "init"]))]
            assert block[gi] in (-1, f)
            block[gi] = f
        for k in z.files:
            if k.startswith("pred__"):
                _, sig, model = k.split("__")
                v = np.round(z[k], 10)
                out[(sig, model)][0].append(dict(zip(uids, v.astype(float))))
                out[(sig, model)][1].append(block.copy())
    return dict(out)


# ======================================================================================================== checks
def reproduction(D, df_s, probe_df, pre_df, pi0_df, Dp, log):
    chk = {}
    # 1) all same-task pairs, pipeline convention vs results/rep_pi0/campaign_P3_level_table.csv (SmolVLA row)
    p3 = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_P3_level_table.csv")
    ref = p3[(p3.policy == "SmolVLA") & (p3.stat == "stac_single_q025_same_task")].iloc[0]
    mine = df_s[(df_s.detector == "stac_single") & (df_s.q == 0.25) & (df_s.contrast == "a_pipeline")].iloc[0]
    chk["a_smolvla_q025"] = dict(ref=float(ref.value), ref_ci=[float(ref.init_lo), float(ref.init_hi)],
                                 ref_pairs=int(ref.n_pairs), mine=mine.auroc / 100,
                                 mine_ci=[mine.init_lo / 100, mine.init_hi / 100], mine_pairs=mine.n_pairs,
                                 max_abs_diff=float(max(abs(ref.value - mine.auroc / 100),
                                                        abs(ref.init_lo - mine.init_lo / 100),
                                                        abs(ref.init_hi - mine.init_hi / 100))))
    assert int(ref.n_pairs) == int(mine.n_pairs) and chk["a_smolvla_q025"]["max_abs_diff"] < 1e-12, chk["a_smolvla_q025"]
    # 2) matched pairs (b) of every training-free detector vs results/rep/A4_matched_pairs.csv
    a4 = pd.read_csv(RC.OUT / "A4_matched_pairs.csv")
    a4 = a4[(a4.pairs == "E") & (a4.fail_type == "ALL")]
    md, n = 0.0, 0
    for r in df_s[(df_s.contrast == "b") & (df_s.stat == "deterministic") & df_s.detector.isin(TF_DETS)].itertuples():
        x = a4[(a4.detector == r.detector) & (a4.window == f"q={r.q:.2f}")].iloc[0]
        assert int(x.n_pairs) == int(r.n_pairs), (r.detector, r.q)
        md = max(md, abs(x.share - r.auroc / 100), abs(x.init_lo - r.init_lo / 100), abs(x.init_hi - r.init_hi / 100),
                 abs(x.task_lo - r.task_lo / 100), abs(x.task_hi - r.task_hi / 100))
        n += 1
    chk["b_A4"] = dict(cells=n, max_abs_diff=md)
    assert md < 1e-12, md
    # 3) probes (b) vs results/rep_probes/matched_pairs.csv
    mp = pd.read_csv(RC.RUN / "results/rep_probes/matched_pairs.csv")
    md, n = 0.0, 0
    for r in probe_df[(probe_df.contrast == "b")].itertuples():
        x = mp[(mp.detector == r.detector) & (mp.window == f"q={r.q:.2f}") & (mp.stat == r.stat)]
        if not len(x):
            continue
        x = x.iloc[0]
        assert int(x.n_pairs) == int(r.n_pairs), (r.detector, r.q, r.stat)
        md = max(md, abs(x.share - r.auroc / 100), abs(x.init_lo - r.init_lo / 100), abs(x.init_hi - r.init_hi / 100),
                 abs(x.task_lo - r.task_lo / 100), abs(x.task_hi - r.task_hi / 100))
        n += 1
    chk["b_rep_probes"] = dict(cells=n, max_abs_diff=md)
    assert n > 0 and md < 1e-9, md
    # 4) pre-execution: (a) at q = 0.25 (every success is at risk at 13 calls -> all episodes = pre_eval's set)
    pm = pd.read_csv(PRE_DIR / "metrics.csv")
    pm = pm[pm.subset == "all"]
    md, n = 0.0, 0
    for r in pre_df[(pre_df.contrast == "a_pre") & (pre_df.q == 0.25)].itertuples():
        _, sig, model = r.detector.split("_", 2)
        x = pm[(pm.signal == sig) & (pm.model == model)].iloc[0]
        md = max(md, abs(x.auroc - r.auroc / 100), abs(x.init_lo - r.init_lo / 100), abs(x.init_hi - r.init_hi / 100),
                 abs(x.task_lo - r.task_lo / 100), abs(x.task_hi - r.task_hi / 100), abs(x.n_pairs - r.n_pairs) / 1e6)
        n += 1
    chk["a_pre_eval"] = dict(cells=n, max_abs_diff=md)
    assert n > 0 and md < 1e-9, md
    # 5) pi0: (a) q=0.25 vs P3 level table, (b) vs campaign_A4_matched_pairs.csv
    if Dp is None:   # [exp-G0B] pi0 pending: no pi0 input, no pi0 check
        chk["pi0"] = dict(status=GP.PENDING_TEXT)
        log("reproduction: " + json.dumps(chk, default=float))
        return chk
    ref = p3[(p3.policy == "pi0") & (p3.stat == "stac_single_q025_same_task")].iloc[0]
    mine = pi0_df[(pi0_df.detector == "stac_single") & (pi0_df.q == 0.25) & (pi0_df.contrast == "a_pipeline")].iloc[0]
    d1 = max(abs(ref.value - mine.auroc / 100), abs(ref.init_lo - mine.init_lo / 100), abs(ref.init_hi - mine.init_hi / 100))
    assert int(ref.n_pairs) == int(mine.n_pairs) and d1 < 1e-12, (ref, mine)
    a4p = pd.read_csv(RC.RUN / "results/rep_pi0/campaign_A4_matched_pairs.csv")
    a4p = a4p[(a4p.fail_type == "ALL")]
    md, n = d1, 1
    for r in pi0_df[(pi0_df.contrast == "b") & (pi0_df.stat == "deterministic") & pi0_df.detector.isin(TF_DETS)].itertuples():
        x = a4p[(a4p.detector == r.detector) & (a4p.window == f"q={r.q:.2f}")]
        if not len(x):
            continue
        x = x.iloc[0]
        assert int(x.n_pairs) == int(r.n_pairs), (r.detector, r.q)
        md = max(md, abs(x.share - r.auroc / 100), abs(x.init_lo - r.init_lo / 100), abs(x.init_hi - r.init_hi / 100))
        n += 1
    chk["pi0"] = dict(cells=n, max_abs_diff=md, a_ref=float(ref.value), a_pairs=int(ref.n_pairs))
    assert md < 1e-12, md
    log("reproduction: " + json.dumps(chk, default=float))
    return chk


# ======================================================================================================== audit
def audit_first_call():
    s = pd.read_csv(RC.RUN / "results/audit_CV/metrics_summary.csv")
    f = s[(s.window == "first_call") & (s.subset == "all") & (s.pooling == "within")].copy()
    lg = pd.read_csv(RC.RUN / "results/audit_CV/metrics_long.csv")
    lg = lg[(lg.window == "first_call") & (lg.subset == "all") & (lg.pooling == "within") & (lg.fold != "ALL")
            & (lg.seed.astype(str) != "ens")]     # probes: seeds 0-2 pooled; baselines: 'det'
    rows = []
    for r in f.itertuples():
        x = lg[(lg.benchmark == r.benchmark) & (lg.protocol == r.protocol) & (lg.detector == r.detector)]
        gs = x.groupby("fold")[["U", "n_pairs"]].sum()
        gs = gs[gs.n_pairs > 0]
        per_fold = gs.U / gs.n_pairs
        rows.append(dict(benchmark=r.benchmark, protocol=r.protocol, detector=r.detector,
                         auroc_seed_mean=100 * r.mean, sd_seeds=100 * r.sd if np.isfinite(r.sd) else np.nan,
                         auroc_ens=100 * r.ens if np.isfinite(r.ens) else np.nan, n_pairs=int(r.n_pairs),
                         n_fail=int(r.n_fail), n_succ=int(r.n_succ), n_tasks_within=int(r.n_tasks_within),
                         fold_min=100 * per_fold.min() if len(per_fold) else np.nan,
                         fold_max=100 * per_fold.max() if len(per_fold) else np.nan, n_folds=len(per_fold)))
    # pair count of the at-risk q = 0.25 within-task metric, for comparison with the review's '26,786 pairs'
    q25 = s[(s.window == "q025") & (s.subset == "atrisk") & (s.pooling == "within")][["benchmark", "protocol", "detector", "n_pairs"]]
    return pd.DataFrame(rows), q25


# ======================================================================================================== markdown
def get(df, det, stat, q, cn):
    x = df[(df.detector == det) & (df.stat == stat) & (df.q == q) & (df.contrast == cn)]
    return x.iloc[0].to_dict() if len(x) else None


def reading(df_s, df_p, au):
    """Plain reading: numbers only, generated from the tables."""
    S = lambda det, stat, q, cn: get(df_s, det, stat, q, cn)   # noqa: E731
    P = lambda det, q, cn: get(df_p, det, "deterministic", q, cn)   # noqa: E731
    v = lambda r: f"{r['auroc']:.1f}"   # noqa: E731
    vc = lambda r: fmt(r)   # noqa: E731
    vd = lambda r: fmtd(r)   # noqa: E731
    st = "deterministic"
    L = []
    L.append(f"- STAC-Single, q = 0.25: all same-task pairs {v(S('stac_single', st, 0.25, 'a'))}; pairs inside one "
             f"scene {vc(S('stac_single', st, 0.25, 'b'))}; pairs between scenes {vc(S('stac_single', st, 0.25, 'c'))}; "
             f"(b)-(c) {vd(S('stac_single', st, 0.25, 'b-c'))}. At q = 0.50: {v(S('stac_single', st, 0.5, 'a'))} / "
             f"{v(S('stac_single', st, 0.5, 'b'))} / {v(S('stac_single', st, 0.5, 'c'))}, (b)-(c) "
             f"{vd(S('stac_single', st, 0.5, 'b-c'))}. Within-scene pairs are "
             f"{100 * S('stac_single', st, 0.25, 'b')['n_pairs'] / S('stac_single', st, 0.25, 'a')['n_pairs']:.1f} % "
             f"of all same-task pairs at q = 0.25, so (a) and (c) are practically the same number.")
    L.append(f"- Failures of mixed scenes against successes of other mixed scenes (f) give "
             f"{vc(S('stac_single', st, 0.25, 'f'))} at q = 0.25 and {vc(S('stac_single', st, 0.5, 'f'))} at q = 0.50; "
             f"(f)-(b) {vd(S('stac_single', st, 0.25, 'f-b'))} / {vd(S('stac_single', st, 0.5, 'f-b'))}. Failures of "
             f"always-fail scenes against other scenes' successes (e) give {v(S('stac_single', st, 0.25, 'e'))} / "
             f"{v(S('stac_single', st, 0.5, 'e'))}, failures of mixed scenes (d) {v(S('stac_single', st, 0.25, 'd'))} / "
             f"{v(S('stac_single', st, 0.5, 'd'))}; (e)-(d) {vd(S('stac_single', st, 0.25, 'e-d'))} / "
             f"{vd(S('stac_single', st, 0.5, 'e-d'))}.")
    L.append(f"- Successes of mixed scenes score higher than successes of never-fail scenes (g): STAC-Single "
             f"{vc(S('stac_single', st, 0.25, 'g'))} at q = 0.25, {vc(S('stac_single', st, 0.5, 'g'))} at q = 0.50 "
             f"(low / high failure fraction at q = 0.50: {v(S('stac_single', st, 0.5, 'g_low'))} / "
             f"{v(S('stac_single', st, 0.5, 'g_high'))}). Failures of always-fail scenes score higher than failures "
             f"of mixed scenes (h): {vc(S('stac_single', st, 0.25, 'h'))} / {vc(S('stac_single', st, 0.5, 'h'))}.")
    L.append(f"- Matched pairs (b) re-weighted: scene-weighted {v(S('stac_single', st, 0.25, 'b_scene_w'))} / "
             f"{v(S('stac_single', st, 0.5, 'b_scene_w'))}, task-weighted {v(S('stac_single', st, 0.25, 'b_task_w'))} / "
             f"{v(S('stac_single', st, 0.5, 'b_task_w'))} (pair-weighted {v(S('stac_single', st, 0.25, 'b'))} / {v(S('stac_single', st, 0.5, 'b'))}).")
    rows = []
    for det in ["full", "feat_only", "safe_mlp", "safe_lstm"]:
        rows.append(f"{NAMES[det]} (b) {v(S(det, 'seed_mean', 0.25, 'b'))} / {v(S(det, 'seed_mean', 0.5, 'b'))}, "
                    f"(c) {v(S(det, 'seed_mean', 0.25, 'c'))} / {v(S(det, 'seed_mean', 0.5, 'c'))}, (b)-(c) "
                    f"{S(det, 'seed_mean', 0.25, 'b-c')['auroc']:+.1f} / {S(det, 'seed_mean', 0.5, 'b-c')['auroc']:+.1f}, "
                    f"(g) {v(S(det, 'seed_mean', 0.25, 'g'))} / {v(S(det, 'seed_mean', 0.5, 'g'))}")
    sp = "deterministic_probe_fold_pairs"
    L.append("- Learned probes on same-fold-model pairs (q = 0.25 / 0.50): " + "; ".join(rows) + ". STAC-Single on "
             f"the same pair set: (b) {v(S('stac_single', sp, 0.25, 'b'))} / {v(S('stac_single', sp, 0.5, 'b'))}, (c) "
             f"{v(S('stac_single', sp, 0.25, 'c'))} / {v(S('stac_single', sp, 0.5, 'c'))}, (b)-(c) "
             f"{S('stac_single', sp, 0.25, 'b-c')['auroc']:+.1f} / {S('stac_single', sp, 0.5, 'b-c')['auroc']:+.1f}, (g) "
             f"{v(S('stac_single', sp, 0.25, 'g'))} / {v(S('stac_single', sp, 0.5, 'g'))}.")
    lo = S("lang_only", "seed_mean_allfolds", 0.25, "a")
    lo2 = S("lang_only", "seed_mean", 0.25, "a")
    L.append(f"- Sanity probe lang_only, all same-task pairs at q = 0.25: {vc(lo)} when scores of different fold models "
             f"are compared, {vc(lo2)} on same-fold-model pairs.")
    rows = []
    for m in ["M2", "M3", "M3+plan", "M4w", "M6t"]:
        rows.append(f"{m} (a) {v(S('pre_b_' + m, 'fold_seed_mean', 0.25, 'a'))}, (c) "
                    f"{v(S('pre_b_' + m, 'fold_seed_mean', 0.25, 'c'))}, (g) {v(S('pre_b_' + m, 'fold_seed_mean', 0.25, 'g'))}")
    L.append("- Pre-execution predictors (signal b, all successes): " + "; ".join(rows) + ".")
    if GP.PENDING:   # [exp-G0B]
        L.append(f"- {GP.PENDING_TEXT}.")
    else:
     L.append(f"- pi0 STAC-Single: (a) {v(P('stac_single', 0.25, 'a'))} / {v(P('stac_single', 0.5, 'a'))}, (b) "
             f"{v(P('stac_single', 0.25, 'b'))} / {v(P('stac_single', 0.5, 'b'))}, (c) {v(P('stac_single', 0.25, 'c'))} / "
             f"{v(P('stac_single', 0.5, 'c'))}, (b)-(c) {vd(P('stac_single', 0.25, 'b-c'))} / "
             f"{vd(P('stac_single', 0.5, 'b-c'))}, (g) {vc(P('stac_single', 0.25, 'g'))} / {vc(P('stac_single', 0.5, 'g'))} "
             "(q = 0.25 / 0.50 = 25 / 50 calls).")
    g = au[au.benchmark == "groot_robocasa"].set_index(["protocol", "detector"])
    L.append(f"- Released data, first call: GR00T within-task AUROC seen / unseen: acm {g.loc[('seen', 'acm')].auroc_seed_mean:.1f} / "
             f"{g.loc[('unseen', 'acm')].auroc_seed_mean:.1f}, ActProbe action-only {g.loc[('seen', 'feat_only')].auroc_seed_mean:.1f} / "
             f"{g.loc[('unseen', 'feat_only')].auroc_seed_mean:.1f}, ActProbe full {g.loc[('seen', 'full')].auroc_seed_mean:.1f} / "
             f"{g.loc[('unseen', 'full')].auroc_seed_mean:.1f}, tce / stac_cumsum / lang_only 50.0; "
             f"{int(g.loc[('seen', 'full')].n_pairs)} / {int(g.loc[('unseen', 'full')].n_pairs)} pairs.")
    o = au[au.benchmark != "groot_robocasa"]
    hi = o[o.auroc_seed_mean > 53.0]
    L.append(f"- Other settings at the first call: seed-mean values {o.auroc_seed_mean.min():.1f}-{o.auroc_seed_mean.max():.1f}; "
             "above 53: " + (", ".join(f"{r.benchmark} {r.protocol} {r.detector} {r.auroc_seed_mean:.1f}" for r in hi.itertuples())
                             or "none") + ".")
    return L


def fmt(r, d=1):
    if r is None or not np.isfinite(r["auroc"]):
        return "-"
    return f"{r['auroc']:.{d}f} [{r['init_lo']:.{d}f}, {r['init_hi']:.{d}f}]"


def fmtd(r, d=1):
    if r is None or not np.isfinite(r["auroc"]):
        return "-"
    return f"{r['auroc']:+.{d}f} [{r['init_lo']:+.{d}f}, {r['init_hi']:+.{d}f}]"


def block_table(df, det, stat, contrasts, show_task=False):
    lk = {(r["q"], r["contrast"]): r for r in df[(df.detector == det) & (df.stat == stat)].to_dict("records")}
    qs = sorted({q for q, _ in lk})
    hdr = ["row"]
    for q in qs:
        c = next(r["cut_calls"] for (qq, _), r in lk.items() if qq == q)
        hdr += [f"q={q:.2f} ({c} calls) AUROC [init]"] + (["[task]"] if show_task else []) + ["pairs / scenes"]
    rows = []
    for name in contrasts:
        row = [LABEL[name]]
        for q in qs:
            r = lk.get((q, name))
            isd = "-" in name and name not in ("g_low", "g_high")
            row.append((fmtd if isd else fmt)(r))
            if show_task:
                row.append("-" if r is None or not np.isfinite(r["task_lo"]) else
                           (f"[{r['task_lo']:+.1f}, {r['task_hi']:+.1f}]" if isd else f"[{r['task_lo']:.1f}, {r['task_hi']:.1f}]"))
            row.append("" if isd or r is None else f"{int(round(r['n_pairs']))} / {r['n_scenes']}")
        rows.append(row)
    return RC.fmt_table(rows, hdr)


MAIN_ROWS = ["a", "b", "c", "b-c", "d", "e", "e-d", "f", "f-b", "g", "g_low", "g_high", "h", "b_scene_w", "b_task_w"]


def per_task_table(tdf, det, stat):
    rows = []
    x = tdf[(tdf.detector == det) & (tdf.stat == stat)]
    for t in sorted(x.task.unique()):
        row = [RC.short_task(t)]
        for q in QS:
            for cn in ("a", "b", "c"):
                r = x[(x.task == t) & (x.q == q) & (x.contrast == cn)]
                if not len(r) or not r.iloc[0].n_pairs:
                    row.append("- (0)")
                else:
                    r = r.iloc[0]
                    row.append(f"{r.auroc:.1f} [{r.init_lo:.1f}, {r.init_hi:.1f}] ({int(round(r.n_pairs))})")
        rows.append(row)
    return RC.fmt_table(rows, ["task"] + [f"q={q:.2f} {c}" for q in QS for c in ("a", "b", "c")])


def write_md(df_s, tdf_s, df_p, chk, audit, q25, pre_models_md, scenes, scenes_p, rev, t0, data_status, audit_df):
    md = ["# Scene decomposition of the same-task at-risk AUROC (exact replicates, LIBERO-10)", "",
          f"Generated by `scripts/rep_decomp.py` ({time.strftime('%Y-%m-%d %H:%M')}; CPU only, {time.time() - t0:.0f} s). "
          "Inputs read-only: results/rep (episodes.csv, calls.npz, labels), results/rep_probes/cache, results/pre/main, "
          "results/rep_pi0, results/audit_CV. All AUROC values x100; [init] = 95 % bootstrap over scenes within task "
          "(2,000 resamples, the pipeline's resamples); [task] = over tasks (csv, and in the STAC-Single block). "
          "Definitions and conventions: docstring of scripts/rep_decomp.py.", "",
          "## Data status", ""] + data_status + ["",
          "## Reproduction check", "",
          f"- (a) STAC-Single, q = 0.25, all same-task pairs: **{100 * chk['a_smolvla_q025']['mine']:.1f}** "
          f"[{100 * chk['a_smolvla_q025']['mine_ci'][0]:.1f}, {100 * chk['a_smolvla_q025']['mine_ci'][1]:.1f}], "
          f"{int(chk['a_smolvla_q025']['mine_pairs'])} pairs; pipeline (results/rep_pi0/campaign_P3_level_table.csv) "
          f"{100 * chk['a_smolvla_q025']['ref']:.1f}, {chk['a_smolvla_q025']['ref_pairs']} pairs; max |diff| of point and "
          f"interval {chk['a_smolvla_q025']['max_abs_diff']:.1e} (with the pipeline's bootstrap convention, row "
          "'a_pipeline' in the csv).",
          f"- (b) matched pairs: every training-free detector at q = 0.25 / 0.50 equals results/rep/A4_matched_pairs.csv "
          f"({chk['b_A4']['cells']} cells, point and both intervals, max |diff| {chk['b_A4']['max_abs_diff']:.1e}, same "
          f"pair counts); STAC-Single 60.5 (1,190 pairs) and 74.7 (815 pairs). Learned probes (seed mean and ensemble) "
          f"equal results/rep_probes/matched_pairs.csv ({chk['b_rep_probes']['cells']} cells, max |diff| "
          f"{chk['b_rep_probes']['max_abs_diff']:.1e}).",
          f"- Pre-execution predictors: (a) equals results/pre/main/metrics.csv same-task AUROC, both intervals and the "
          f"mean pair count for all {chk['a_pre_eval']['cells']} signal x model rows (max |diff| "
          f"{chk['a_pre_eval']['max_abs_diff']:.1e}; pre_eval's bootstrap convention, row 'a_pre').",
          (f"- {GP.PENDING_TEXT}." if GP.PENDING else   # [exp-G0B]
           f"- pi0: (a) q = 0.25 and (b) of every available detector equal results/rep_pi0 (P3 level table, "
           f"campaign_A4_matched_pairs.csv; {chk['pi0']['cells']} cells, max |diff| {chk['pi0']['max_abs_diff']:.1e})."),
          "", "**Reviewer's values** (scratch/review_r5/rep_decomp.py, rep_decomp_ci.py, quoted in "
          "scratch/draft_review_r5.md) against this script (point estimates; the reviewer's intervals use other "
          "resamples, B = 1,000, and count pairs between two bootstrap copies of the same scene as 'between-scene', so "
          "intervals are compared only roughly). Rows marked 'script output' are not in the review text; they were printed by "
          "re-running the reviewer's scripts read-only (outputs in scratch/v1/reviewer_rep_decomp*.out), which also "
          "reproduced every quoted value. Sign convention: the review reports between - within, this script (b) - (c).", "", rev, ""]
    md += ["Scene types in E (SmolVLA): " + ", ".join(f"{k} {v}" for k, v in sorted(scenes.items())) +
           ". pi0 campaign: " + ", ".join(f"{k} {v}" for k, v in sorted(scenes_p.items())) + ".", ""]
    md += ["## Plain reading (numbers only; AUROC [init])", ""] + reading(df_s, df_p, audit_df) + [""]
    # blocks
    md += ["## SmolVLA, training-free scores", ""]
    for det in TF_DETS:
        md += [f"### {NAMES[det]}", "", block_table(df_s, det, "deterministic", MAIN_ROWS, show_task=(det == "stac_single")), ""]
    md += ["Extra training-free series of calls.npz that the pipeline does not use as detectors (definitions mine: acm "
           "running max, stac_multi cumulative) are in decomp_smolvla.csv only.", ""]
    md += ["## SmolVLA, learned probes (seed mean over 3 training seeds; ensemble in the csv)", "",
           "Every scene is scored by the one fold model (of 5) whose test part contains it. Main rows: a pair of two "
           "different scenes enters only if both are scored by the same fold model (the convention of audit_CV and "
           "pre_eval: no AUROC across models); within-scene pairs (b) are all kept, so (b) equals B5. This keeps about "
           "a fifth of the between-scene pairs. For a like-for-like comparison STAC-Single and tce are first shown on "
           "exactly this pair set. Rows over all same-task pairs (scores of different fold models compared directly) "
           "follow in the comparison table below; they are not used for reading because the sanity probe lang_only "
           "(constant inside a task for one model) moves away from 50 there.", ""]
    for det in ["stac_single", "tce"]:
        md += [f"### {NAMES[det]} on the probes' pair set (same fold model)", "",
               block_table(df_s, det, "deterministic_probe_fold_pairs", MAIN_ROWS), ""]
    for det in ["full", "feat_only", "safe_mlp", "safe_lstm"]:
        md += [f"### {NAMES[det]}", "", block_table(df_s, det, "seed_mean", MAIN_ROWS), ""]
    rows = []
    for det in ["full", "feat_only", "safe_mlp", "safe_lstm", "safe_lstm_fp32", "lang_only"]:
        for q in QS:
            row = [NAMES[det], f"{q:.2f}"]
            for cn in ("a", "c", "b-c", "g", "h"):
                for stat in ("seed_mean", "seed_mean_allfolds"):
                    r = get(df_s, det, stat, q, cn)
                    row.append((fmtd if cn == "b-c" else fmt)(r))
            rows.append(row)
    md += ["### Probes: same-fold-model pairs vs all pairs (seed mean; [init])", "",
           RC.fmt_table(rows, ["probe", "q"] + [f"{LABEL[cn]} {s}" for cn in ("a", "c", "b-c", "g", "h")
                                                 for s in ("same fold", "all folds")]), ""]
    md += ["## SmolVLA, pre-execution predictors (scene-level scores; held-out-scene predictions)", "",
           "Pairs only inside one task and one outer test fold (pre_eval.py), mean over 5 fold seeds; no running max "
           "(one score per episode, fixed before execution). The q column only changes which successes are at risk "
           "(q = 0.25: all successes, = pre_eval's set). Models with F-pose / F-hidden only give identical scores to all "
           "replicates of a scene, so (b) = 50 by construction. Signal b (all replicates as training rows); signal a "
           "in the csv.", ""]
    md += pre_models_md
    md += ["## Per task (STAC-Single; (a), (b), (c) with [init] intervals and pair counts)", "",
           per_task_table(tdf_s, "stac_single", "deterministic"), "",
           "Per-task tables for every detector: decomp_smolvla_per_task.csv.", ""]
    md += ["## Second policy: pi0 (campaign group, 3 seeds per scene, re-plan every 5 steps)", ""]
    if GP.PENDING:   # [exp-G0B]
        md += [f"**{GP.PENDING_TEXT}.**", ""]
    for det in [d for d in TF_DETS if d in df_p.detector.unique()]:
        md += [f"### {NAMES[det]}", "", block_table(df_p, det, "deterministic", MAIN_ROWS, show_task=(det == "stac_single")), ""]
    md += ["## Released data (audit_CV): within-task AUROC at the first policy call", "",
           "From results/audit_CV/metrics_summary.csv (window first_call, subset all, pooling within: failure x success "
           "pairs of one task inside one test fold, c = 1 call; probes: mean of 3 seeds, sd over seeds, seed ensemble) "
           "and metrics_long.csv (range over test folds of the pair-weighted fold value, seeds pooled). No intervals "
           "are stored for this window; none are computed here. Detectors: full / feat_lang / feat_only / lang_only = "
           "ActProbe variants (feat = per-call ACM + TCE (+ t)); acm = raw action-chunk magnitude, tce = raw chunk "
           "overlap error (0 at the first call: no previous chunk), *_cal = sign chosen on training data; stac_cumsum, "
           "step_index, task_prior, lang_* = baselines.", ""]
    md += audit
    md += ["", "## Files", "",
           "- results/rep_decomp/decomp_smolvla.csv: every detector x stat x q x contrast (a-h, differences, (i) "
           "weightings, a_pipeline / a_pre reproduction rows), AUROC, [init], [task], pairs, scenes.",
           "- results/rep_decomp/decomp_smolvla_per_task.csv: (a), (b), (c) per task for every detector.",
           "- results/rep_decomp/decomp_pi0.csv, decomp_pi0_per_task.csv: the same for pi0 (campaign group).",
           "- results/rep_decomp/audit_first_call.csv: first-call within-task table, all settings and detectors.",
           "- results/rep_decomp/reproduction.json: reproduction checks.",
           "- results/rep_decomp/reviewer_compare.csv: reviewer's quoted values vs this script."]
    return md


REVIEW = [  # (label, q, contrast, reviewer point, reviewer CI or None)  from scratch/draft_review_r5.md l.144-153
    ("all same-task", 0.25, "a", 71.1, None), ("all same-task", 0.50, "a", 84.6, None),
    ("inside one scene", 0.25, "b", 60.5, (56.1, 65.1)), ("inside one scene", 0.50, "b", 74.7, (69.7, 79.6)),
    ("between scenes", 0.25, "c", 71.2, None), ("between scenes", 0.50, "c", 84.7, None),
    ("F mixed x S other scenes", 0.25, "d", 65.0, None), ("F mixed x S other scenes", 0.50, "d", 81.0, None),
    ("F always-fail x S other scenes", 0.25, "e", 80.0, None), ("F always-fail x S other scenes", 0.50, "e", 89.0, None),
    ("F mixed x S other mixed", 0.25, "f", 60.6, None), ("F mixed x S other mixed", 0.50, "f", 73.1, None),
    ("S mixed vs S never-fail", 0.25, "g", 58.1, (51.0, 64.9)), ("S mixed vs S never-fail", 0.50, "g", 67.8, (60.3, 75.4)),
    # not in the review's table; printed by re-running scratch/review_r5/rep_decomp.py (scratch/v1/reviewer_rep_decomp.out)
    ("F always-fail vs F mixed (script output)", 0.25, "h", 64.2, None), ("F always-fail vs F mixed (script output)", 0.50, "h", 65.0, None),
    ("within, scene-weighted (script output)", 0.25, "b_scene_w", 60.0, None), ("within, scene-weighted (script output)", 0.50, "b_scene_w", 73.1, None),
    ("within, task-weighted (script output)", 0.25, "b_task_w", 63.3, None), ("within, task-weighted (script output)", 0.50, "b_task_w", 77.2, None),
]
REVIEW_DIFF = [("between - within", 0.25, "c-b", 10.7, (5.6, 15.8)), ("between - within", 0.50, "c-b", 10.0, (5.0, 14.4)),
               ("(d) - within", 0.25, "d-b", 4.5, (-0.1, 9.4)), ("(d) - within", 0.50, "d-b", 6.2, (1.2, 10.7)),
               ("(e) - (d)", 0.25, "e-d", 15.0, (7.3, 22.4)), ("(e) - (d)", 0.50, "e-d", 8.0, (2.6, 13.5))]


def reviewer_compare(df_s, Xs):
    st = df_s[(df_s.detector == "stac_single") & (df_s.stat == "deterministic")]
    rows = []
    for lab, q, cn, v, ci in REVIEW:
        r = st[(st.q == q) & (st.contrast == cn)].iloc[0]
        rows.append(dict(item=lab, q=q, reviewer=v, reviewer_ci=ci, mine=float(r.auroc),
                         mine_ci=(round(r.init_lo, 1), round(r.init_hi, 1)), mine_pairs=int(round(r.n_pairs))))
    for lab, q, cn, v, ci in REVIEW_DIFF:
        x, y = cn.split("-")
        bx, by = Xs[(q, x)], Xs[(q, y)]
        p = 100 * (bx["point"] - by["point"])
        lo, hi = RC.ci(100 * (bx["init"] - by["init"]))
        rows.append(dict(item=lab, q=q, reviewer=v, reviewer_ci=ci, mine=float(p), mine_ci=(round(lo, 1), round(hi, 1)),
                         mine_pairs=np.nan))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    logs = []

    def log(s):
        s = f"[{time.strftime('%H:%M:%S')}] {s}"
        print(s, flush=True)
        logs.append(s)

    D = RA.Data(a.n_boot)
    log(f"SmolVLA E: {sum(len(v) for v in D.E.values())} episodes, {int(D.k.sum())} failures; detectors avail {D.avail}")
    assert all(d in D.avail for d in TF_DETS)
    # extra series availability
    extra = [d for d in EXTRA_DETS if all(np.all(np.isfinite(D.f[k][d])) for k in D.f)] if all(
        d in next(iter(D.f.values())) for d in EXTRA_DETS) else []
    if not extra:   # load_smolvla keeps only tce / samp_var / stac_energy: add acm, stac_multi from calls.npz
        z = np.load(RC.OUT / "calls.npz", allow_pickle=False)
        for i, k in enumerate(z["keys"]):
            if str(k) in D.f:
                lo, hi = int(z["off"][i]), int(z["off"][i + 1])
                for d in EXTRA_DETS:
                    D.f[str(k)][d] = z[d][lo:hi]
        extra = [d for d in EXTRA_DETS if all(np.all(np.isfinite(D.f[k][d])) for k in D.f)]
    probes = {}
    status = []
    Ekeys = {r.uid for g in D.E.values() for r in g.values()}
    for det in PROBES:
        P = load_probe(det)
        miss = [k for k in Ekeys if k not in P]
        lens_ok = all(len(P[k][0]) == len(D.series[k]["tce"]) for k in Ekeys if k in P)
        status.append(f"- {NAMES[det]}: per-call scores for {len(Ekeys) - len(miss)} of {len(Ekeys)} E episodes "
                      f"(results/rep_probes/cache/scores_{PROBES[det]}.npz; 3 training seeds; call counts equal to "
                      f"calls.npz: {lens_ok}).")
        assert not miss and lens_ok
        probes[det] = {k: P[k] for k in Ekeys}
    pre = load_pre(D)
    nm = len({m for _, m in pre})
    status = [f"- SmolVLA E: {len(Ekeys)} episodes, {int(D.k.sum())} failures, {len(D.inits)} scenes, 10 tasks; all "
              f"training-free detectors of the pipeline ({', '.join(TF_DETS)}) available for every episode; every "
              "failure runs to the step limit (50 calls), so failures are never excluded by the cutoff."] + status + [
              f"- Pre-execution predictors: held-out-scene predictions for all {len(Ekeys)} E episodes, 5 fold seeds, "
              f"{nm} model variants x 2 training signals (results/pre/main/preds_seed*.npz).",
              "- Per-episode scores on ALL of E were available for every requested detector family (training-free, "
              "the four learned probes, the pre-execution predictors); no table had to fall back to pair-level results "
              "and nothing was retrained. Not available: the sample-based scores for pi0 (see below)."]
    log("loaded probes and pre-execution predictions")
    df_s, tdf_s = run_policy(D, "smolvla", TF_DETS + extra, probes, pre, log)
    # pi0
    if GP.PENDING:   # [exp-G0B] pi0 not yet re-run: no pi0 input; explicit pending rows instead
        Dp = None
        status.append(f"- {GP.PENDING_TEXT}.")
        df_p = pd.DataFrame([dict(policy="pi0", detector="(pending)", stat="-", status=GP.PENDING_TEXT)])
        tdf_p = df_p.copy()
    else:
     Dp = RA.Data(a.n_boot, policy="pi0", group="campaign")
     pdets = [d for d in TF_DETS if d in Dp.avail]
     na = [d for d in TF_DETS if d not in Dp.avail]
     log(f"pi0 campaign: {sum(len(v) for v in Dp.E.values())} episodes, {int(Dp.k.sum())} failures; avail {Dp.avail}")
     status.append(f"- pi0 (results/rep_pi0, group campaign): {sum(len(v) for v in Dp.E.values())} episodes, "
                   f"{int(Dp.k.sum())} failures, {int((Dp.n > 0).sum())} scenes x {Counter(Dp.n.tolist())} replicates; "
                   f"detectors available on every episode: {', '.join(pdets)}; n/a (lean recording without noise "
                   f"samples): {', '.join(na)}.")
     df_p, tdf_p = run_policy(Dp, "pi0", pdets, {}, None, log)
    # reproduction
    probe_df = df_s[df_s.detector.isin(PROBES)]
    pre_df = df_s[df_s.detector.str.startswith("pre_")]
    chk = reproduction(D, df_s, probe_df, pre_df, df_p, Dp, log)
    # reviewer comparison: needs bootstrap arrays of STAC-Single
    Xs = {}
    for q in QS:
        X = Decomp(D, RA.cut_of(q, D))
        res = X.stats([X.sums(tf_scores(D, "stac_single", X.c), 0.0)])
        for k in ("b", "c", "d", "e"):
            Xs[(q, k)] = res[k]
    rc = reviewer_compare(df_s, Xs)
    rev = RC.fmt_table([[r.item, f"{r.q:.2f}", f"{r.reviewer}" + (f" [{r.reviewer_ci[0]}, {r.reviewer_ci[1]}]" if isinstance(r.reviewer_ci, tuple) else ""),
                         f"{r.mine:.1f} [{r.mine_ci[0]}, {r.mine_ci[1]}]" + (f" ({int(r.mine_pairs)})" if np.isfinite(r.mine_pairs) else "")]
                        for r in rc.itertuples()], ["item", "q", "reviewer", "this script [init] (pairs)"])
    # pre-execution md blocks
    pre_md = []
    for model in ["M2", "M3", "M3+plan", "M4w", "M4w+plan", "M6t"]:
        det = f"pre_b_{model}"
        pre_md += [f"### pre-execution {model} (signal b)", "",
                   block_table(df_s, det, "fold_seed_mean", ["a", "b", "c", "b-c", "d", "e", "f", "g", "g_low", "g_high", "h"]), ""]
    # audit
    au, q25 = audit_first_call()
    au.to_csv(OUT / "audit_first_call.csv", index=False)
    arow = []
    for (b, p), x in au.groupby(["benchmark", "protocol"], sort=False):
        lk = {r.detector: r for r in x.itertuples()}
        def cell(d):
            r = lk.get(d)
            if r is None:
                return "-"
            s = f"{r.auroc_seed_mean:.1f}"
            if np.isfinite(r.sd_seeds) and r.sd_seeds > 0:
                s += f" (sd {r.sd_seeds:.1f}, ens {r.auroc_ens:.1f})"
            return s
        n = int(x.n_pairs.iloc[0])
        n25 = q25[(q25.benchmark == b) & (q25.protocol == p) & (q25.detector == "full")].n_pairs
        arow.append([b, p, f"{n} ({int(n25.iloc[0]) if len(n25) else '-'})"] + [cell(d) for d in
                    ["full", "feat_only", "feat_lang", "lang_only", "acm", "acm_cal", "tce", "stac_cumsum", "lang_logreg"]])
    audit_md = [RC.fmt_table(arow, ["setting", "protocol", "pairs at first call (pairs at q=0.25 at risk)", "ActProbe full",
                                    "action-only (feat_only)", "feat_lang", "lang_only", "acm (raw)", "acm_cal", "tce",
                                    "stac_cumsum", "lang_logreg"])]
    g = au[(au.benchmark == "groot_robocasa")]
    audit_md += ["", "GR00T fold range of the first-call value (min-max over test folds): " + "; ".join(
        f"{r.protocol} {r.detector} {r.fold_min:.1f}-{r.fold_max:.1f} ({r.n_folds} folds)"
        for r in g[g.detector.isin(["full", "feat_only", "acm"])].itertuples())]
    scenes = Decomp(D, 13).scene_counts()
    scenes_p = {"not yet re-run": 0} if Dp is None else Decomp(Dp, 25).scene_counts()   # [exp-G0B]
    md = write_md(df_s, tdf_s, df_p, chk, audit_md, q25, pre_md, scenes, scenes_p, rev, t0, status, au)
    df_s.to_csv(OUT / "decomp_smolvla.csv", index=False)
    tdf_s.to_csv(OUT / "decomp_smolvla_per_task.csv", index=False)
    df_p.to_csv(OUT / "decomp_pi0.csv", index=False)
    tdf_p.to_csv(OUT / "decomp_pi0_per_task.csv", index=False)
    rc.to_csv(OUT / "reviewer_compare.csv", index=False)
    RC.atomic_write_text(OUT / "reproduction.json", json.dumps(chk, indent=1, default=float))
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md) + "\n")
    log(f"done ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
