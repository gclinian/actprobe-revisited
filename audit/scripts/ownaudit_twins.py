"""F-twin: matched-pair analysis on twin rollouts (same task, same LIBERO initial state, noise seeds 0 / 1).

Scores = the SEEN-protocol test scores of results/own/audit (every episode is tested exactly once over the 5 seen
folds; twins share fold and part, so both twins of a pair are scored by the same model). Windows / running max /
at-risk / tie rule = experiment C's (cv_lib via ownaudit_lib): episode score = max of per-call scores over the first
min(L, c) calls, c = ceil(q T_g) (first_call: c = 1), at risk = L >= c; ties: exact for deterministic detectors,
|a - b| <= 1e-6 counts 0.5 for neural probes (pairwise version of C's 1e-6 snapping). All comparisons are made
inside one (task, seen fold) -> never across models.
  T1  twin-discordant AUROC: over discordant pairs (one failure, one success) -- 'atrisk' = pairs whose successful
      twin is still running at c; 'all' = all discordant pairs (success scored up to min(L, c), shows the clock);
      value = share with score(fail) > score(succ), ties 0.5.
  T2  like-for-like reference: the failures of T1 (atrisk) against at-risk successes of the SAME task and fold from
      OTHER initial states; 'fw' = mean over failures of the per-failure AUROC (each failure weighted once, as in
      T1), 'pw' = pooled over (failure, success) pairs. T2 - T1 is computed on the failures that have >= 1
      comparison success (T1 recomputed on that subset = T1_sub).
  T3  near misses: successes only, same task and fold, at risk: successful twin of a discordant pair (positive) vs
      members of both-succeed pairs (negative), pairs pooled over (task, fold).
  T4  same-task run-level AUROC of failures of both-fail pairs and of failures of discordant pairs, each against the
      at-risk successes of OTHER initial states (same task and fold), pairs pooled; difference FF - discordant.
  T5  first-call sanity: T1 at the first call + share of discordant pairs with exactly equal first-call scores;
      identity of twins (init state, settled simulator state before the first call, proprio state, first-call
      hidden state, fixture / model body positions) from the raw campaign files.
Bootstrap (2000, percentile 95 %): 'pair' = twin pairs resampled with replacement, stratified by outcome pattern
(FF / FS / SS), every episode of a pair gets the pair's multiplicity, comparisons weighted by the product;
'task' = tasks resampled with replacement, every within-task quantity of a task weighted by its multiplicity (as C's
task-cluster bootstrap for within-task pairs). Same resamples for all detectors / windows of a setting.
Detectors: all deterministic ones; trained probes (seeds 0-2 -> mean ± sd of point estimates; seed ensemble with
bootstrap) when all 5 seen folds exist. stac_single = cumsum TCE (the lead's `stac_cumsum`).
Usage: python -B scripts/ownaudit_twins.py [--n-boot 2000] [--workers 4]
Out: results/own/twins.md, twins.csv, twins_bootstrap.csv, twin_pairs.csv, twin_identity.json
"""
import argparse
import csv
import hashlib
import json
import math
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import ownaudit_lib  # noqa: E402
import ownaudit_twinlib as TL  # noqa: E402

L = ownaudit_lib.install()
import numpy as np  # noqa: E402

OUT = O.RUN / "results/own"
WINDOWS = ["first_call", "q005", "q010", "q015", "q025", "q035", "q050"]
DET_DETS = ["stac_single", "stac_energy", "stac_multi", "samp_var_cum", "samp_var", "tce", "acm", "instr_gap",
            "step_index", "task_prior", "hs0_logreg", "init_knn"]
PROBE_DETS = ["full", "feat_lang", "feat_only", "lang_only", "safe_mlp", "safe_lstm"]
L.PROBES = list(dict.fromkeys(L.PROBES + ["feat_lang"]))   # feat_lang: only used if its runs exist
TOL = 1e-6


def cmp(a, b, tol):
    d = a - b
    return np.where(d > tol, 1.0, np.where(d >= -tol, 0.5, 0.0))


def seen_scores(b, det, seed):
    sc_all, eps_all = {}, {}
    for f in L.folds(b, "seen"):
        sc, eps = L.load_scores(b, f, det, seed)
        for s, e in zip(sc, eps):
            sc_all[e["audit_id"]] = s
            eps_all[e["audit_id"]] = (e, f)
    return sc_all, eps_all


class Setting:
    def __init__(self, b, n_boot, seed):
        self.b = b
        m = L.meta(b)
        em = m["episodes"]
        self.Tg = m["cohort_T_g"]
        by_g = defaultdict(list)
        for aid, e in em.items():
            by_g[e["group"]].append(aid)
        self.groups = sorted(g for g, v in by_g.items() if len(v) == 2)
        self.gix = {g: i for i, g in enumerate(self.groups)}
        G = len(self.groups)
        self.em = em
        strata = TL.twin_strata()
        self.exact = {g: strata[g]["exact"] for g in self.groups}
        self.pairs = {}
        for g in self.groups:
            a, c = by_g[g]
            la, lc = em[a]["label"], em[c]["label"]
            pat = "".join(sorted(("F" if la else "S") + ("F" if lc else "S")))
            self.pairs[g] = dict(ids=sorted([a, c], key=lambda x: em[x]["seed"]), pat=pat, task=em[a]["task"])
        tasks = sorted({p["task"] for p in self.pairs.values()})
        self.tasks = tasks
        tix = {t: i for i, t in enumerate(tasks)}
        self.g_task = np.array([tix[self.pairs[g]["task"]] for g in self.groups])
        rng = np.random.default_rng(seed)
        Wg = np.zeros((n_boot, G))
        pats = np.array([self.pairs[g]["pat"] for g in self.groups])
        for p in sorted(set(pats)):
            idx = np.where(pats == p)[0]
            Wg[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
        mt = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=n_boot).astype(float)
        # weights: kind -> (left weights per group, right weights per group)
        self.W = {"pair": (Wg, Wg), "task": (mt[:, self.g_task], np.ones((n_boot, G)))}
        self.n_boot = n_boot

    def window(self, sc, eps, w):
        cut, raw = L.cut_for([eps[a][0] for a in eps], w, self.b)
        ids = list(eps)
        v = {a: float(sc[a][:c].max()) for a, c in zip(ids, cut)}
        risk = {a: bool(eps[a][0]["length"] >= r) for a, r in zip(ids, raw)}
        fold = {a: eps[a][1] for a in ids}
        return v, risk, fold

    def stats(self, v, risk, fold, tol, boot):
        """Point estimates (+ bootstrap arrays if boot) of T1..T4 for one detector / seed / window."""
        em, P = self.em, self.pairs
        out, bt = {}, {}
        disc = [g for g in self.groups if P[g]["pat"] == "FS"]
        fs = {}
        for g in disc:
            a, c = P[g]["ids"]
            f, s = (a, c) if em[a]["label"] == 1 else (c, a)
            fs[g] = (f, s)
        gi = np.array([self.gix[g] for g in disc], int)
        x = np.array([float(cmp(v[fs[g][0]], v[fs[g][1]], tol)) for g in disc])
        ar = np.array([risk[fs[g][1]] for g in disc], bool)
        eq = np.array([v[fs[g][0]] == v[fs[g][1]] for g in disc], bool)
        out["n_disc"] = len(disc)
        out["n_disc_atrisk"] = int(ar.sum())
        out["share_equal_exact"] = float(eq.mean()) if len(eq) else np.nan
        ex = np.array([self.exact[g] for g in disc], bool)
        for sname, sm in [("ex", ex), ("sh", ~ex)]:
            out[f"share_equal_exact_{sname}"] = float(eq[sm].mean()) if sm.sum() else np.nan
            out[f"n_disc_atrisk_{sname}"] = int((ar & sm).sum())
        strata_masks = [("T1_atrisk_exact", ar & ex), ("T1_atrisk_shifted", ar & ~ex)]
        for name, m in [("T1_atrisk", ar), ("T1_all", np.ones(len(disc), bool))] + strata_masks:
            out[name] = float(x[m].mean()) if m.sum() else np.nan
            if boot:
                bt[name] = {k: (Wl[:, gi[m]] * x[m]).sum(1) / np.maximum(Wl[:, gi[m]].sum(1), 1e-12)
                            for k, (Wl, Wr) in self.W.items()} if m.sum() else None
        # blocks per (task, fold)
        blocks = defaultdict(lambda: dict(Fd=[], Ff=[], Sd=[], Ss=[], S=[]))
        for g in self.groups:
            for aid in P[g]["ids"]:
                key = (P[g]["task"], fold[aid])
                e = em[aid]
                if e["label"] == 1:
                    if P[g]["pat"] == "FF":
                        blocks[key]["Ff"].append((aid, g))
                    elif risk[P[g]["ids"][0] if P[g]["ids"][1] == aid else P[g]["ids"][1]]:
                        blocks[key]["Fd"].append((aid, g))      # T1-atrisk failures
                    blocks[key].setdefault("Fd_all", []).append((aid, g)) if P[g]["pat"] == "FS" else None
                elif risk[aid]:
                    blocks[key]["S"].append((aid, g))
                    (blocks[key]["Sd"] if P[g]["pat"] == "FS" else blocks[key]["Ss"]).append((aid, g))
        B = self.n_boot
        acc = defaultdict(lambda: dict(U=0., Pn=0., bU={k: np.zeros(B) for k in self.W},
                                       bP={k: np.zeros(B) for k in self.W}))
        # T2 failure-weighted accumulators
        t2 = dict(num=0., den=0., t1=0., bnum={k: np.zeros(B) for k in self.W}, bden={k: np.zeros(B) for k in self.W},
                  bt1={k: np.zeros(B) for k in self.W}, n_f=0)

        def mat(Fl, Sl, exclude_own):
            vf = np.array([v[a] for a, _ in Fl])
            vs = np.array([v[a] for a, _ in Sl])
            M = cmp(vf[:, None], vs[None, :], tol)
            valid = np.ones_like(M)
            if exclude_own:
                gf = np.array([g for _, g in Fl])
                gs = np.array([g for _, g in Sl])
                valid = (gf[:, None] != gs[None, :]).astype(float)
            return M * valid, valid, np.array([self.gix[g] for _, g in Fl]), np.array([self.gix[g] for _, g in Sl])

        def add(name, M, valid, il, ir):
            a = acc[name]
            a["U"] += M.sum()
            a["Pn"] += valid.sum()
            if boot:
                for k, (Wl, Wr) in self.W.items():
                    a["bU"][k] += ((Wl[:, il] @ M) * Wr[:, ir]).sum(1)
                    a["bP"][k] += ((Wl[:, il] @ valid) * Wr[:, ir]).sum(1)

        for key, bl in blocks.items():
            if bl["S"] and bl["Fd"]:
                M, valid, il, ir = mat(bl["Fd"], bl["S"], True)
                add("T2_pw", M, valid, il, ir)
                U_f, P_f = M.sum(1), valid.sum(1)
                ok = P_f > 0
                xf = np.array([float(cmp(v[a], v[fs[g][1]], tol)) for a, g in bl["Fd"]])
                t2["num"] += (U_f[ok] / P_f[ok]).sum()
                t2["den"] += ok.sum()
                t2["t1"] += xf[ok].sum()
                t2["n_f"] += int(ok.sum())
                if boot:
                    for k, (Wl, Wr) in self.W.items():
                        Ub = Wr[:, ir] @ M.T          # (B, nF)
                        Pb = Wr[:, ir] @ valid.T
                        okb = Pb > 0
                        aucb = np.where(okb, Ub / np.where(okb, Pb, 1), 0.)
                        wf = Wl[:, il] * okb
                        t2["bnum"][k] += (wf * aucb).sum(1)
                        t2["bden"][k] += wf.sum(1)
                        t2["bt1"][k] += (wf * xf[None, :]).sum(1)
            if bl["Sd"] and bl["Ss"]:
                M, valid, il, ir = mat(bl["Sd"], bl["Ss"], False)
                add("T3", M, valid, il, ir)
            if bl["S"] and bl["Ff"]:
                M, valid, il, ir = mat(bl["Ff"], bl["S"], True)
                add("T4_FF", M, valid, il, ir)
            fda = bl.get("Fd_all", [])
            if bl["S"] and fda:
                M, valid, il, ir = mat(fda, bl["S"], True)
                add("T4_disc", M, valid, il, ir)
        for name in ["T2_pw", "T3", "T4_FF", "T4_disc"]:
            a = acc[name]
            out[name] = a["U"] / a["Pn"] if a["Pn"] else np.nan
            out[f"n_{name}"] = a["Pn"]
            if boot:
                bt[name] = {k: np.where(a["bP"][k] > 0, a["bU"][k] / np.maximum(a["bP"][k], 1e-12), np.nan)
                            for k in self.W} if a["Pn"] else None
        out["T2_fw"] = t2["num"] / t2["den"] if t2["den"] else np.nan
        out["T1_sub"] = t2["t1"] / t2["den"] if t2["den"] else np.nan
        out["T2_fw-T1_sub"] = out["T2_fw"] - out["T1_sub"]
        out["n_T2_failures"] = t2["n_f"]
        out["T4_FF-T4_disc"] = out["T4_FF"] - out["T4_disc"]
        if boot:
            for k in self.W:
                d = np.maximum(t2["bden"][k], 1e-12)
                bt.setdefault("T2_fw", {})[k] = np.where(t2["bden"][k] > 0, t2["bnum"][k] / d, np.nan)
                bt.setdefault("T1_sub", {})[k] = np.where(t2["bden"][k] > 0, t2["bt1"][k] / d, np.nan)
                bt.setdefault("T2_fw-T1_sub", {})[k] = bt["T2_fw"][k] - bt["T1_sub"][k]
                if bt.get("T4_FF") and bt.get("T4_disc"):
                    bt.setdefault("T4_FF-T4_disc", {})[k] = bt["T4_FF"][k] - bt["T4_disc"][k]
        return out, bt


STATS = ["T1_atrisk", "T1_atrisk_exact", "T1_atrisk_shifted", "T1_all", "T2_fw", "T1_sub", "T2_fw-T1_sub", "T2_pw", "T3", "T4_FF", "T4_disc",
         "T4_FF-T4_disc", "share_equal_exact_ex", "share_equal_exact_sh", "share_equal_exact"]
COUNTS = ["n_disc", "n_disc_atrisk", "n_disc_atrisk_ex", "n_disc_atrisk_sh", "n_T2_failures", "n_T2_pw", "n_T3", "n_T4_FF", "n_T4_disc"]


def ci(x):
    if x is None:
        return np.nan, np.nan, 0
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if not len(x):
        return np.nan, np.nan, 0
    return float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)), len(x)


def run_setting(args):
    b, n_boot = args
    t0 = time.time()
    S = Setting(b, n_boot, 7000 + L.BENCHMARKS.index(b))
    rows, brows, used = [], [], []
    jobs = [(d, "det", "det") for d in DET_DETS] + \
           [(d, s, "probe") for d in PROBE_DETS for s in [0, 1, 2, "ens"]]
    for det, seed, kind in jobs:
        fl = L.folds(b, "seen")
        if not all(L.available(b, f, det, None if kind == "det" else seed) for f in fl):
            continue
        sc, eps = seen_scores(b, det, seed)
        assert set(eps) == set(S.em), (b, det, seed)
        used.append(f"{det}/{seed}")
        tol = TOL if kind == "probe" else 0.0
        boot = seed in ("det", "ens")
        for w in WINDOWS:
            v, risk, fold = S.window(sc, eps, w)
            out, bt = S.stats(v, risk, fold, tol, boot)
            rows.append(dict(setting=b, detector=det, seed=seed, window=w, **{k: out[k] for k in STATS + COUNTS}))
            if boot:
                for st in [x for x in STATS if not x.startswith("share_")]:
                    if st not in bt or bt[st] is None:
                        continue
                    r = dict(setting=b, detector=det, seed=seed, window=w, stat=st, point=out[st])
                    for k in ["pair", "task"]:
                        lo, hi, n = ci(bt[st].get(k) if isinstance(bt[st], dict) else None)
                        r.update({f"{k}_lo": lo, f"{k}_hi": hi, f"{k}_n": n})
                    brows.append(r)
    pc = defaultdict(int)
    for g in S.groups:
        pc[S.pairs[g]["pat"]] += 1
    print(f"{b}: {len(S.groups)} twin pairs {dict(pc)}, detectors {len(used)} ({time.time() - t0:.0f}s)", flush=True)
    return rows, brows, dict(setting=b, n_pairs=len(S.groups), patterns=dict(pc), n_tasks=len(S.tasks), used=used)


# ---------------------------------------------------------------- identity (T5) + twin_pairs.csv
def ident_one(args):
    f = args
    with np.load(O.RUN / "data/smolvla_nominal/campaign1" / f, allow_pickle=False) as z:
        return dict(settled=np.asarray(z["sim_state_settled"], np.float64), after_init=np.asarray(z["sim_state_after_init"], np.float64),
                    state0=np.asarray(z["call_state"][0], np.float64), emb0=np.asarray(z["emb"][0], np.float32),
                    fix=np.asarray(z["fixture_pos"], np.float64), body=np.asarray(z["model_body_pos"], np.float64))


def identity_and_pairs(workers):
    tab = O.load_eps_table()
    recs = {}
    sys.path.insert(0, str(O.RUN / "src"))
    from apdata import common as AC
    for r in AC.read_records(AC.CAMPAIGN)[0]:
        recs[r["key"]] = r["file"]
    by_g = defaultdict(dict)
    for r in tab:
        by_g[(r["suite"], r["task_id"], r["init"])][r["seed"]] = r
    pairs = [(k, d[0], d[1]) for k, d in sorted(by_g.items()) if 0 in d and 1 in d]
    strata = TL.twin_strata()
    with open(OUT / "twin_pairs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["suite", "task", "init", "id_seed0", "id_seed1", "fail_seed0", "fail_seed1", "pattern",
                    "len_calls_seed0", "len_calls_seed1", "fixture_disp_max_m", "object_disp_max_m_first_step",
                    "exact_twin"])
        for (s, t, i), a, c in pairs:
            sv = strata[a["group"]]
            w.writerow([s, t, i, a["audit_id"], c["audit_id"], a["label"], c["label"],
                        "".join(sorted(("F" if a["label"] else "S") + ("F" if c["label"] else "S"))), a["length"], c["length"],
                        f"{sv['fix_disp']:.6g}", f"{sv['obj_disp']:.6g}", int(sv["exact"])])
    files = sorted({recs[x["audit_id"]] for _, a, c in pairs for x in (a, c)})
    with Pool(min(workers, 3)) as pool:
        loaded = dict(zip(files, pool.map(ident_one, files, chunksize=16)))
    cnt = defaultdict(int)
    mx = defaultdict(float)
    emb_d = defaultdict(list)
    for _, a, c in pairs:
        A, C_ = loaded[recs[a["audit_id"]]], loaded[recs[c["audit_id"]]]
        cnt["pairs"] += 1
        for k, tol in [("after_init", 0), ("settled", 0), ("state0", 0), ("fix", 0), ("body", 0)]:
            if A[k].size == 0 and C_[k].size == 0:
                d = 0.0
            elif A[k].shape == C_[k].shape:
                d = float(np.abs(A[k][1:] - C_[k][1:]).max() if k in ("after_init", "settled") else np.abs(A[k] - C_[k]).max())
            else:
                d = float("inf")
            mx[k] = max(mx[k], d)
            cnt[f"identical_{k}"] += d == 0
        d = float(np.abs(A["emb0"][0] - C_["emb0"][0]).max())
        mx["emb0_row0"] = max(mx["emb0_row0"], d)
        cnt["identical_emb0_row0"] += d == 0
        sk = "exact" if strata[a["group"]]["exact"] else "shifted"
        cnt[f"pairs_{sk}"] += 1
        cnt[f"identical_emb0_row0_{sk}"] += d == 0
        mx[f"emb0_row0_{sk}"] = max(mx[f"emb0_row0_{sk}"], d)
        emb_d[sk].append(d)
        cnt["identical_md5_init"] += a["init_state_md5"] == c["init_state_md5"]
    res = dict(counts=dict(cnt), max_abs_diff=dict(mx),
               emb0_row0_median_abs_diff={k: float(np.median(v)) for k, v in emb_d.items()}, notes=(
        "after_init = sim_state_after_init (state set from the LIBERO init file), settled = sim state after the 10 "
        "settle steps = state at the first policy call (time entry excluded), state0 = proprio state fed to the "
        "policy at call 0, fix = fixture positions after reset, body = all model body positions after reset, "
        "emb0_row0 = first-call hidden states (4 x 960) of row 0"))
    (OUT / "twin_identity.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def fmt(x, nd=1, sc=100, sign=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{sc * x:+.{nd}f}" if sign else f"{sc * x:.{nd}f}"


def write_md(rows, brows, meta, ident, n_boot):
    B = {(r["setting"], r["detector"], str(r["seed"]), r["window"], r["stat"]): r for r in brows}
    R = defaultdict(dict)
    for r in rows:
        R[(r["setting"], r["detector"], r["window"])][str(r["seed"])] = r

    def cell(b, d, w, st, sign=False):
        dd = R.get((b, d, w), {})
        if "det" in dd:
            r = dd["det"]
            bb = B.get((b, d, "det", w, st))
        elif "ens" in dd:
            vals = [dd[s][st] for s in ["0", "1", "2"] if s in dd]
            r = dd["ens"]
            bb = B.get((b, d, "ens", w, st))
            m = np.nanmean(vals) if vals else np.nan
            sd = np.nanstd(vals, ddof=1) if len(vals) > 1 else np.nan
            base = f"{fmt(m, sign=sign)} ± {fmt(sd)} (ens {fmt(r[st], sign=sign)}"
            if bb:
                base += f" [{fmt(bb['pair_lo'], sign=sign)}, {fmt(bb['pair_hi'], sign=sign)}] [{fmt(bb['task_lo'], sign=sign)}, {fmt(bb['task_hi'], sign=sign)}]"
            return base + ")"
        else:
            return ""
        s = fmt(r[st], sign=sign)
        if bb:
            s += f" [{fmt(bb['pair_lo'], sign=sign)}, {fmt(bb['pair_hi'], sign=sign)}] [{fmt(bb['task_lo'], sign=sign)}, {fmt(bb['task_hi'], sign=sign)}]"
        return s

    md = ["# F-twin: matched-pair analysis on twin rollouts", "",
          f"Generated {time.strftime('%Y-%m-%d %H:%M')} by scripts/ownaudit_twins.py (definitions in its docstring). "
          f"Data: results/own/audit/dataset ({json.loads((O.DS / 'audit_info.json').read_text())['n_episodes']} episodes). "
          "Scores: seen-protocol test scores (each episode once; twins in the same fold and model). AUROC x100, failure "
          f"= positive. Intervals: 95 % percentile bootstrap, {n_boot} resamples, [over twin pairs (stratified by "
          "outcome pattern)] [over tasks]. Probes: mean ± sd over seeds 0-2 of the point estimate, seed ensemble with "
          "intervals in parentheses. Ties: exact for deterministic detectors, 1e-6 for neural probes. "
          "`stac_single` = STAC-Single = cumsum TCE (the lead's `stac_cumsum`).", "",
          "## Contents", ""]
    for m in meta:
        md.append(f"- {m['setting']}: {m['n_pairs']} twin pairs {m['patterns']}, {m['n_tasks']} tasks; detectors: "
                  + ", ".join(m["used"]))
    c, mx = ident["counts"], ident["max_abs_diff"]
    md += ["", "## T5 identity of twins (raw campaign files)", "",
           f"Of {c.get('pairs', 0)} twin pairs: identical init state (md5 of sim_state_after_init) {c.get('identical_md5_init', 0)}, "
           f"identical sim_state_after_init {c.get('identical_after_init', 0)} (max |diff| {mx.get('after_init', float('nan')):.3g}); "
           f"identical settled simulator state at the first policy call {c.get('identical_settled', 0)} (max |diff| {mx.get('settled', float('nan')):.3g}); "
           f"identical proprio state at call 0 {c.get('identical_state0', 0)} (max |diff| {mx.get('state0', float('nan')):.3g}); "
           f"identical fixture positions {c.get('identical_fix', 0)} (max |diff| {mx.get('fix', float('nan')):.3g}); "
           f"identical model body positions {c.get('identical_body', 0)} (max |diff| {mx.get('body', float('nan')):.3g}); "
           f"identical first-call hidden state of row 0 {c.get('identical_emb0_row0', 0)} (max |diff| {mx.get('emb0_row0', float('nan')):.3g}). "
           f"By stratum: exact twins {c.get('pairs_exact', 0)} pairs, identical first-call hidden state "
           f"{c.get('identical_emb0_row0_exact', 0)}, max |diff| {mx.get('emb0_row0_exact', float('nan')):.3g}; "
           f"fixture-shifted {c.get('pairs_shifted', 0)} pairs, identical {c.get('identical_emb0_row0_shifted', 0)}, "
           f"max |diff| {mx.get('emb0_row0_shifted', float('nan')):.3g}, median |diff| "
           f"{ident.get('emb0_row0_median_abs_diff', {}).get('shifted', float('nan')):.3g}. "
           + ident["notes"] + ".", ""]
    dets_order = PROBE_DETS + DET_DETS
    for b in [m["setting"] for m in meta]:
        dets = [d for d in dets_order if any(k[0] == b and k[1] == d for k in R)]
        r0 = R.get((b, "stac_single", "q025"), {}).get("det")
        md += [f"## {b}" + (f" ({O.label(b)}; deterministic detectors = the suite's own)" if "@" in b else ""), ""]
        if r0:
            md.append(f"Pairs at q = 0.25: discordant {r0['n_disc']} (at risk {r0['n_disc_atrisk']}); T2 failures with "
                      f">= 1 comparison success {r0['n_T2_failures']}, T2 pairs {int(r0['n_T2_pw'])}; T3 pairs {int(r0['n_T3'])}; "
                      f"T4 pairs FF {int(r0['n_T4_FF'])}, discordant {int(r0['n_T4_disc'])}.")
            md.append("")
        md += ["### q = 0.25", "", "| detector | T1 at-risk | T1 all | T2 (fw) | T1 on T2 subset | T2 - T1 | T2 (pw) | T3 near misses | T4 FF | T4 discordant | T4 FF - disc |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for d in dets:
            md.append(f"| {d} | {cell(b, d, 'q025', 'T1_atrisk')} | {cell(b, d, 'q025', 'T1_all')} | {cell(b, d, 'q025', 'T2_fw')} | "
                      f"{cell(b, d, 'q025', 'T1_sub')} | {cell(b, d, 'q025', 'T2_fw-T1_sub', True)} | {cell(b, d, 'q025', 'T2_pw')} | "
                      f"{cell(b, d, 'q025', 'T3')} | {cell(b, d, 'q025', 'T4_FF')} | {cell(b, d, 'q025', 'T4_disc')} | "
                      f"{cell(b, d, 'q025', 'T4_FF-T4_disc', True)} |")
        md += ["", "### T1 at-risk by window (point; at-risk discordant pairs in the last row)", "",
               "| detector | " + " | ".join(WINDOWS) + " |", "|---|" + "---|" * len(WINDOWS)]
        for d in dets:
            vals = []
            for w in WINDOWS:
                dd = R.get((b, d, w), {})
                r = dd.get("det") or dd.get("ens")
                if r is None:
                    vals.append("")
                elif "det" in dd:
                    vals.append(fmt(r["T1_atrisk"]))
                else:
                    vs = [dd[s]["T1_atrisk"] for s in ["0", "1", "2"] if s in dd]
                    vals.append(f"{fmt(np.nanmean(vs))} (ens {fmt(r['T1_atrisk'])})")
            md.append(f"| {d} | " + " | ".join(vals) + " |")
        cnts = [str(R.get((b, "stac_single", w), {}).get("det", {}).get("n_disc_atrisk", "")) for w in WINDOWS]
        md.append("| at-risk discordant pairs | " + " | ".join(cnts) + " |")
        md += ["", "### STAC-Single by window: T1 / T2 / T2 - T1 / T3 / T4 FF / T4 disc", "",
               "| window | T1 at-risk | T1 all | T2 (fw) | T2 - T1 | T3 | T4 FF | T4 disc |", "|---|---|---|---|---|---|---|---|"]
        for w in WINDOWS:
            md.append(f"| {w} | {cell(b, 'stac_single', w, 'T1_atrisk')} | {cell(b, 'stac_single', w, 'T1_all')} | "
                      f"{cell(b, 'stac_single', w, 'T2_fw')} | {cell(b, 'stac_single', w, 'T2_fw-T1_sub', True)} | "
                      f"{cell(b, 'stac_single', w, 'T3')} | {cell(b, 'stac_single', w, 'T4_FF')} | {cell(b, 'stac_single', w, 'T4_disc')} |")
        md += ["", "### S2: T1 at-risk by twin stratum (exact twins = identical fixtures and first-step object positions; "
               "fixture-shifted = the rest)", "", "| detector | window | pooled | exact twins | fixture-shifted |", "|---|---|---|---|---|"]
        for d in dets:
            for w in ["first_call", "q025"]:
                if R.get((b, d, w)):
                    md.append(f"| {d} | {w} | {cell(b, d, w, 'T1_atrisk')} | {cell(b, d, w, 'T1_atrisk_exact')} | "
                              f"{cell(b, d, w, 'T1_atrisk_shifted')} |")
        r1 = R.get((b, "stac_single", "q025"), {}).get("det")
        if r1:
            md.append(f"| at-risk discordant pairs (q = 0.25) | | {r1['n_disc_atrisk']} | {r1['n_disc_atrisk_ex']} | {r1['n_disc_atrisk_sh']} |")
        md += ["", "### T5 first call on discordant twins: T1 (all pairs at c = 1 are at risk) / share of pairs with exactly equal first-call scores", "",
               "| detector | T1 first call | equal-score share (all) | exact twins | fixture-shifted |", "|---|---|---|---|---|"]
        for d in dets:
            dd = R.get((b, d, "first_call"), {})
            r = dd.get("det") or dd.get("ens")
            if r:
                md.append(f"| {d} | {cell(b, d, 'first_call', 'T1_atrisk')} | {fmt(r['share_equal_exact'])} % | "
                          f"{fmt(r['share_equal_exact_ex'])} % | {fmt(r['share_equal_exact_sh'])} % |")
        md.append("")
    md += ["## T6 outcome-only repeatability", "", "See results/own/repeatability.md (ICC and twin-outcome same-task "
           "AUROC per suite, written by scripts/ownaudit_repeat.py in the same pipeline).", ""]
    (OUT / "twins.md").write_text("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    # baselines must belong to the current fold files
    for b in L.BENCHMARKS:
        for f in L.folds(b, "seen"):
            md5 = O.sha_file(O.FOLDS / b / f"{f}.json")
            p = O.AUD / "baselines" / b / f / "stac_single" / "meta.json"
            if not p.exists() or json.loads(p.read_text()).get("fold_md5") != md5:
                raise SystemExit(f"baselines of {b}/{f} missing or stale -- wait for BASELINES_DONE")
    ident = identity_and_pairs(a.workers)
    with Pool(min(a.workers, 4)) as pool:
        res = pool.map(run_setting, [(b, a.n_boot) for b in L.BENCHMARKS])
    rows = [r for x in res for r in x[0]]
    brows = [r for x in res for r in x[1]]
    meta = [x[2] for x in res]
    for name, rr in [("twins.csv", rows), ("twins_bootstrap.csv", brows)]:
        with open(OUT / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)
    write_md(rows, brows, meta, ident, a.n_boot)
    print("twins written:", len(rows), "rows,", len(brows), "bootstrap rows")


if __name__ == "__main__":
    main()
