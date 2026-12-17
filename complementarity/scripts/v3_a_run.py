"""v3 item Y3 (EXPLORATORY phase 3): analysis A, Cross-seed Score Replacement (RQ2).
Specification: docs/plan/PLAN_1223_V3.md sections 5 and 7. Library: comp.v3 (loader), comp.v3_peer (statistic).

Stored test-fold scores only: no inference, no training, CPU only. For every cross-scene pair (failure i, success j;
same task and test fold, different scenes, both eligible, each scene with >= 2 eligible runs) and training seed:
Own = h(s_i, s_j); Peer = mean over the other eligible runs k of i's scene and l of j's scene of h(s_k, s_l);
PeerIncl = the same mean with i and j included. Pair value = seed mean; statistic = pair mean; 95% intervals from the
2,000 shared resamples of comp.pairs.boot_weights() (scenes within task; cross-scene pair weight w_i * w_j), computed
directly on every difference.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_run.py --small   # one task, fold 0,
                                                                       # seed 0, 100 resamples -> $COMP_WORK/v3/v3_a/
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_run.py           # full run
Outputs ($COMP_WORK/out/final_1223_v3/A/): contrasts.csv, readings.csv, cutoff_difference.csv (NOT pre-specified,
added after verification), anchors.csv, peer_by_pair.csv.gz, episode_index.csv, coverage.csv, example_two_scenes.csv, comparators_check.json, timing.json, manifest.json
(checks.md is written by hand from these files).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import data as CD, pairing as PG, pairs as CP, v3, v3_peer as VP  # noqa: E402

MON = ("M4", "M6", "M7")
EXTRA = ("safe_lstm", "stac_single")
EXTRA_LABEL = {"safe_lstm": "SAFE-LSTM", "stac_single": "STAC-Single"}
CUTS = (13, 25, 1)
EXACT = 1e-9
STATUS = {
    "main13": "exploratory; main analysis (spec section 5, main cutoff c = 13)",
    "main25": "exploratory; sensitivity cutoff c = 25 (spec section 5)",
    "main1": "exploratory; start control c = 1 (call-0 score), never used to choose the cutoff (spec section 5)",
    "sens": "exploratory; descriptive sensitivity listed in spec section 5",
    "np": "exploratory; descriptive, NOT pre-specified (requested by the task, not in spec section 5)",
    "comp": "exploratory; descriptive comparator on the same pairs (spec section 5)",
    "official": "earlier result copied from official_table.csv (context, not recomputed here)",
}
CONTRASTS = [("K = R(M7) - R(M4)", "R(M7)", "R(M4)"), ("R(M7) - R(M6)", "R(M7)", "R(M6)"),
             ("R(M6) - R(M4)", "R(M6)", "R(M4)"), ("Own(M7) - Own(M4)", "Own(M7)", "Own(M4)"),
             ("Own(M7) - Own(M6)", "Own(M7)", "Own(M6)"), ("Own(M6) - Own(M4)", "Own(M6)", "Own(M4)"),
             ("Peer(M7) - Peer(M4)", "Peer(M7)", "Peer(M4)"), ("Peer(M7) - Peer(M6)", "Peer(M7)", "Peer(M6)"),
             ("Peer(M6) - Peer(M4)", "Peer(M6)", "Peer(M4)")]


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def repo() -> Path:
    return Path(os.environ["COMP_REPO"])


# ----------------------------------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, small: bool):
        self.small = small
        self.ep = v3.episodes()
        self.keys = self.ep.key.to_numpy()
        self.noise = self.ep.noise_seed.to_numpy()
        W = v3.boot_weights()
        self.W = {k: v[:100] for k, v in W.items()} if small else W
        self.monitors = MON if small else MON + EXTRA
        self.seeds = (0,) if small else (0, 1, 2)
        self._sc = {}

    def scores(self, name: str, c: int):
        """(S, N) scores and tie tolerance. MON: comp.v3 test-fold scores (c = 1: call-0 score of the c = 13 run).
        EXTRA: comp.data per-call scores, running max over calls 0..c-1."""
        if (name, c) not in self._sc:
            if name in MON:
                x = v3.call0(name) if c == 1 else v3.oof(name, c)
                tol = v3.TOL
            else:
                ss = [None] if name in CD.DETERMINISTIC else list(CD.SEEDS)
                x = np.stack([np.array([CD.score_at(name, c, s)[k] for k in self.keys], float) for s in ss])
                tol = CD.tie_tol(name)
            if self.small:
                x = x[list(self.seeds)] if x.shape[0] == 3 else x
            self._sc[(name, c)] = (x, tol)
        return self._sc[(name, c)]


class Pop:
    """One population of analysis A: PairTable, donor counts, per-pair values of every monitor."""

    def __init__(self, ctx: Ctx, c: int, mask=None, all_elig_only=False, restrict=None):
        T, df, ds = v3.cross_pairs_A(c, mask, all_elig_only)
        if restrict is not None:
            sel = restrict(T)
            T, df, ds = T.subset(sel), df[sel], ds[sel]
        self.T, self.df, self.ds, self.c = T, df, ds, c
        keep = v3.eligible(c) & (np.ones(len(ctx.ep), bool) if mask is None else np.asarray(mask, bool))
        self.members = VP.scene_members(ctx.ep.g.to_numpy(), keep, v3.N_SCENES)
        self.vals = {}
        for m in ctx.monitors:
            x, tol = ctx.scores(m, c)
            self.vals[m] = VP.peer_values(x, T.f_idx, T.s_idx, T.gf, T.gs, self.members, tol, noise=ctx.noise)
            assert np.array_equal(self.vals[m]["n_f"], df) and np.array_equal(self.vals[m]["n_s"], ds), \
                "donor counts differ from comp.v3.cross_pairs_A"


def quantities(ctx: Ctx, pop: Pop, sel=None, a=None, seed=None, peer_key="peer", monitors=MON) -> dict:
    T = pop.T if sel is None else pop.T.subset(sel)

    def take(arr):
        x = arr if sel is None else arr[:, sel]
        return x[[seed]] if seed is not None else x

    V = {}
    for m in monitors:
        pv = pop.vals[m]
        V[f"Own({m})"] = take(pv["own"])
        V[f"Peer({m})"] = take(pv[peer_key])
        V[f"PeerIncl({m})"] = take(pv["peer_incl"])
    E = VP.estimate_many(V, T, ctx.W, a)
    for m in monitors:
        E[f"R({m})"] = E[f"Own({m})"] - E[f"Peer({m})"]
    if all(m in monitors for m in MON):
        for name, x, y in CONTRASTS:
            E[name] = E[x] - E[y]
    return E


def rows_of(E: dict, c: int, population: str, label: str, status: str, note: str = "") -> list:
    out = []
    for q, e in E.items():
        lo, hi = e.ci("init", 0.95)
        tlo, thi = e.ci("task", 0.95)
        ps = e.per_seed or []
        out.append(dict(c=c, population=population, population_label=label, quantity=q, value=e.point, lo95=lo,
                        hi95=hi, value_pts=100 * e.point, lo95_pts=100 * lo, hi95_pts=100 * hi,
                        task_lo95=tlo, task_hi95=thi,
                        seed0=ps[0] if len(ps) > 0 else np.nan, seed1=ps[1] if len(ps) > 1 else np.nan,
                        seed2=ps[2] if len(ps) > 2 else np.nan, pairs=e.n_pairs, scenes=e.n_scenes, tasks=e.n_tasks,
                        ref=ref_of(q), direction=direction_of(q, lo, hi), near_zero_003=near_of(q, lo, hi),
                        status=status, note=note))
    return out


def ref_of(q: str) -> float:
    """Reference of the direction column: 0.5 for an AUROC-type level (Own, Peer, PeerIncl, official AUROC), 0 for
    R, K and every difference."""
    return 0.0 if (" - " in q or q.startswith("R(") or q.startswith("K")) else 0.5


def direction_of(q: str, lo: float, hi: float) -> str:
    r = ref_of(q)
    d = VP.direction(lo - r, hi - r)
    return d if r == 0.0 else {"positive": "above 0.5", "negative": "below 0.5"}.get(d, d)


def near_of(q: str, lo: float, hi: float):
    """'close to 0' (whole 95% interval inside +-0.03); only defined for R, K and differences."""
    return VP.near_zero(lo, hi) if ref_of(q) == 0.0 else np.nan


# ----------------------------------------------------------------------------------------------------------------
def official() -> pd.DataFrame:
    return pd.read_csv(repo() / "complementarity/results/09_phase2_summary/official_table.csv").drop_duplicates("id") \
        .set_index("id")


def anchors(ctx: Ctx) -> pd.DataFrame:
    """Own on the FULL cross-scene pair set of comp.pairing (before the donor requirement) vs official_table.csv."""
    off = official()
    rows = []
    ids = {"Own(M4)": "M4", "Own(M6)": "M6", "Own(M7)": "M7", "Own(M6) - Own(M4)": "M6mM4",
           "Own(M7) - Own(M6)": "M7mM6", "Own(M7) - Own(M4)": "M7mM4"}
    for c in (13, 25):
        T = v3.pair_table(c).pairing("cross")
        V = {}
        for m in MON:
            x, tol = v3.oof(m, c), v3.TOL
            V[f"Own({m})"] = np.stack([CP.compare_scores(s[T.f_idx], s[T.s_idx], tol) for s in x])
            assert np.array_equal(V[f"Own({m})"], v3.pair_values(x, T)), "Own differs from comp.v3.pair_values"
        E = VP.estimate_many(V, T, v3.boot_weights(), None, ("init",))
        E["Own(M6) - Own(M4)"] = E["Own(M6)"] - E["Own(M4)"]
        E["Own(M7) - Own(M6)"] = E["Own(M7)"] - E["Own(M6)"]
        E["Own(M7) - Own(M4)"] = E["Own(M7)"] - E["Own(M4)"]
        for q, suf in ids.items():
            oid = f"A-{c}-cr-{suf}"
            o = off.loc[oid]
            lo, hi = E[q].ci("init", 0.95)
            for fld, mine, ref in (("point", E[q].point, o.point), ("lo95", lo, o.lo95), ("hi95", hi, o.hi95)):
                rows.append(dict(c=c, official_id=oid, quantity=q, field=fld, ours=mine, official=float(ref),
                                 abs_diff=abs(mine - float(ref)), ok=abs(mine - float(ref)) <= EXACT))
            for fld, mine, ref in (("n_pairs", E[q].n_pairs, o.n_pairs), ("n_scenes", E[q].n_scenes, o.n_scenes),
                                   ("n_tasks", E[q].n_tasks, o.n_tasks)):
                rows.append(dict(c=c, official_id=oid, quantity=q, field=fld, ours=mine, official=int(ref),
                                 abs_diff=abs(mine - int(ref)), ok=mine == int(ref)))
    return pd.DataFrame(rows)


def comparators_check(ctx: Ctx) -> dict:
    """SAFE-LSTM / STAC-Single on the same episodes: folds identical to the monitors' folds? same time rule?"""
    rg, fold = CD._learned("safe_lstm")
    f_safe = np.array([int(str(fold[k]).split("_")[-1]) for k in ctx.keys])
    same_fold = bool(np.array_equal(f_safe, ctx.ep.fold.to_numpy()))
    tf = {f"{g}-c{c}": bool(np.array_equal(v3._score_file(g, c)["test_fold"], f_safe)) for g in MON for c in (13, 25)}
    inE = ctx.ep.in_E.to_numpy() == 1
    nc = ctx.ep.n_calls.to_numpy()
    pc_s = CD.per_call("safe_lstm", 0)
    pc_t = CD.per_call("stac_single")
    len_s = np.array([len(pc_s[k]) for k in ctx.keys])
    len_t = np.array([len(pc_t[k]) for k in ctx.keys])
    fin = {}
    for det in EXTRA:
        for c in CUTS:
            ss = [None] if det in CD.DETERMINISTIC else list(CD.SEEDS)
            fin[f"{det}-c{c}"] = bool(all(np.isfinite(list(CD.score_at(det, c, s).values())).all() for s in ss))
    st1 = np.array([CD.score_at("stac_single", 1)[k] for k in ctx.keys])
    return dict(safe_lstm_fold_equals_monitor_fold=same_fold, monitor_score_file_test_fold_equals_safe_fold=tf,
                per_call_length_equals_n_calls_safe_lstm_in_E=bool(np.array_equal(len_s[inE], nc[inE])),
                per_call_length_equals_n_calls_stac_single_in_E=bool(np.array_equal(len_t[inE], nc[inE])),
                finite_scores=fin, stac_single_c1_distinct_values_in_E=int(len(np.unique(st1[inE]))),
                stac_single_c1_min_max_in_E=[float(st1[inE].min()), float(st1[inE].max())],
                time_rule="running max over calls 0..c-1 (comp.data.score_at), the same rule as the monitors' score",
                safe_lstm_scores="comp.data 'safe_lstm' (TF32-emulated main-row scores of the phase-1 RQ1), 3 training "
                                 "seeds, tolerance 1e-6", stac_single_scores="training-free, tolerance 0")


# ----------------------------------------------------------------------------------------------------------------
def coverage(ctx: Ctx) -> pd.DataFrame:
    rows = []
    ns = ctx.noise
    variants = [("main", None, False), ("noise_seed_1_removed", ns != 1, False), ("all_E_members_eligible", None, True)]
    for c in CUTS:
        for var, mask, ae in variants:
            if c == 1 and var != "main":
                continue
            Tall = v3.pair_table(c) if mask is None else v3.pair_table_from(mask, c)
            Tfull = Tall.pairing("cross")
            TA, df, ds = v3.cross_pairs_A(c, mask, ae)
            sc = v3.scene_counts(c, mask).set_index("g")
            nel, alle = sc.n_elig.to_dict(), sc.all_elig.to_dict()
            okf = np.array([nel[g] >= 2 for g in Tfull.gf]); oks = np.array([nel[g] >= 2 for g in Tfull.gs])
            aef = np.array([alle[g] for g in Tfull.gf]); aes = np.array([alle[g] for g in Tfull.gs])
            keep = okf & oks & ((aef & aes) if ae else True)
            assert keep.sum() == len(TA)
            for t in ["ALL"] + sorted(set(Tfull.task.tolist())):
                mt = np.ones(len(Tfull), bool) if t == "ALL" else (Tfull.task == t)
                ex = Tall.info["excluded"]
                tasks_here = list(ex) if t == "ALL" else [t]
                base = dict(kind="attrition", c=c, population=var, task=t)
                rows.append(dict(base, step="0a_same_task_cross_scene_excluded_different_test_fold",
                                 n_pairs=sum(ex[x]["excluded_diff_fold"] for x in tasks_here)))
                rows.append(dict(base, step="0b_same_task_same_fold_cross_scene_excluded_success_not_running_at_c",
                                 n_pairs=sum(ex[x]["excluded_not_running_cross"] for x in tasks_here)))
                sub = Tfull.subset(mt)
                rows.append(dict(base, step="1_cross_scene_pairs_comp_pairing", n_pairs=sub.n_pairs,
                                 n_scenes=sub.n_scenes, n_tasks=sub.n_tasks))
                rows.append(dict(base, step="2a_dropped_failure_scene_lt2_eligible", n_pairs=int((mt & ~okf & oks).sum())))
                rows.append(dict(base, step="2b_dropped_success_scene_lt2_eligible", n_pairs=int((mt & okf & ~oks).sum())))
                rows.append(dict(base, step="2c_dropped_both_scenes_lt2_eligible", n_pairs=int((mt & ~okf & ~oks).sum())))
                if ae:
                    rows.append(dict(base, step="2d_dropped_scene_not_all_E_members_eligible",
                                     n_pairs=int((mt & okf & oks & ~(aef & aes)).sum())))
                s2 = Tfull.subset(mt & keep)
                rows.append(dict(base, step="3_population_A", n_pairs=s2.n_pairs, n_scenes=s2.n_scenes,
                                 n_tasks=s2.n_tasks,
                                 n_fail_scenes=len(set(s2.gf.tolist())), n_success_scenes=len(set(s2.gs.tolist())),
                                 mean_donors_fail=float(df[(TA.task == t) if t != "ALL" else slice(None)].mean())
                                 if s2.n_pairs else np.nan,
                                 mean_donors_success=float(ds[(TA.task == t) if t != "ALL" else slice(None)].mean())
                                 if s2.n_pairs else np.nan))
            for side, d in (("fail", df), ("success", ds)):
                for k, n in zip(*np.unique(d, return_counts=True)):
                    rows.append(dict(kind="donors", c=c, population=var, task="ALL", step=f"donors_{side}_side",
                                     n_donors=int(k), n_pairs=int(n)))
    return pd.DataFrame(rows)


def example(ctx: Ctx, pop: Pop) -> pd.DataFrame:
    """The first pair (PairTable order) of the main c = 13 population, worked out in full."""
    T, p = pop.T, 0
    i, j, gi, gj = int(T.f_idx[p]), int(T.s_idx[p]), int(T.gf[p]), int(T.gs[p])
    ep = ctx.ep
    rows = []
    el = v3.eligible(13)
    for scene, role_side in ((gi, "scene of i (failure)"), (gj, "scene of j (success)")):
        for r in np.flatnonzero(ep.g.to_numpy() == scene):
            e = ep.iloc[r]
            role = "i" if r == i else ("j" if r == j else ("donor" if el[r] else "not eligible (not in E)"))
            d = dict(row_type="run", scene_side=role_side, scene=scene, row=int(r), key=e.key, task=e.task,
                     init=int(e.init), noise_seed=int(e.noise_seed), fail=int(e.fail), n_calls=int(e.n_calls),
                     in_E=int(e.in_E), eligible=bool(el[r]), role=role)
            for m in MON:
                x, _ = ctx.scores(m, 13)
                for s in range(x.shape[0]):
                    d[f"score_{m}_seed{s}"] = float(x[s, r])
            rows.append(d)
    A = [int(r) for r in pop.members[gi] if r >= 0]
    B = [int(r) for r in pop.members[gj] if r >= 0]
    for m in MON:
        x, tol = ctx.scores(m, 13)
        own_s, peer_s, incl_s = [], [], []
        for s in range(x.shape[0]):
            ps = pc = is_ = ic = 0.0
            for k in A:
                for l in B:
                    hv = float(CP.compare_scores(x[s, k], x[s, l], tol))
                    inp = (k != i) and (l != j)
                    rows.append(dict(row_type="comparison", monitor=m, seed=s, k_row=k, l_row=l, s_k=float(x[s, k]),
                                     s_l=float(x[s, l]), h=hv, in_peer=inp, in_peerincl=True))
                    is_ += hv; ic += 1
                    if inp:
                        ps += hv; pc += 1
            own = float(CP.compare_scores(x[s, i], x[s, j], tol))
            own_s.append(own); peer_s.append(ps / pc); incl_s.append(is_ / ic)
            rows.append(dict(row_type="summary", monitor=m, seed=s, own=own, peer_sum=ps, peer_count=pc,
                             peer=ps / pc, peerincl_sum=is_, peerincl_count=ic, peerincl=is_ / ic, R=own - ps / pc))
        rows.append(dict(row_type="summary", monitor=m, seed="mean", own=np.mean(own_s), peer=np.mean(peer_s),
                         peerincl=np.mean(incl_s), R=np.mean(own_s) - np.mean(peer_s)))
        for k, arr in (("own", own_s), ("peer", peer_s), ("peer_incl", incl_s)):
            assert np.allclose(pop.vals[m][k][:, p], arr, atol=0, rtol=0), "example differs from the vectorised value"
    return pd.DataFrame(rows)


def peer_by_pair(ctx: Ctx, pops: dict) -> pd.DataFrame:
    out = []
    ep = ctx.ep
    for c in CUTS:
        P = pops[c]
        T = P.T
        d = pd.DataFrame(dict(c=c, pair=np.arange(len(T)), f_row=T.f_idx, s_row=T.s_idx, task=T.task.astype(str),
                              fold=T.fold.astype(int), init_f=ep.init.to_numpy()[T.f_idx],
                              init_s=ep.init.to_numpy()[T.s_idx], noise_f=ctx.noise[T.f_idx],
                              noise_s=ctx.noise[T.s_idx], donors_f=P.df, donors_s=P.ds))
        for m in ctx.monitors:
            for k, col in (("own", "own"), ("peer", "peer"), ("peer_incl", "peerincl")):
                d[f"{col}_{m}"] = P.vals[m][k].mean(0)
        out.append(d)
    return pd.concat(out, ignore_index=True)


# ----------------------------------------------------------------------------------------------------------------
def analysis(ctx: Ctx, timing: dict):
    rows = []
    pops = {}
    off = official()
    for c in CUTS:
        t0 = time.time()
        P = Pop(ctx, c)
        pops[c] = P
        st = STATUS[f"main{c}"]
        E = quantities(ctx, P, monitors=ctx.monitors)
        main_rows = rows_of({k: v for k, v in E.items() if not any(x in k for x in EXTRA)}, c, "main",
                            "all pairs of population A", st)
        rows += main_rows
        rows += rows_of({k: v for k, v in E.items() if any(x in k for x in EXTRA)}, c, "main",
                        "all pairs of population A; comparator monitors", STATUS["comp"],
                        "SAFE-LSTM: comp.data safe_lstm, 3 training seeds, tol 1e-6; STAC-Single: training-free, tol 0")
        for s in (0, 1, 2):
            rows += rows_of(quantities(ctx, P, seed=s), c, f"training_seed_{s}", f"training seed {s} only",
                            STATUS["sens"])
        if c != 1:
            for t in sorted(set(P.T.task.tolist())):
                rows += rows_of(quantities(ctx, P, sel=P.T.task != t), c, f"loo_task:{t}", f"task {t} left out",
                                STATUS["sens"])
            Pa = Pop(ctx, c, all_elig_only=True)
            rows += rows_of(quantities(ctx, Pa), c, "all_E_members_eligible",
                            "only scenes all of whose E members are eligible at c", STATUS["sens"])
            Pn = Pop(ctx, c, mask=ctx.noise != 1)
            rows += rows_of(quantities(ctx, Pn), c, "noise_seeds_0_2_3_4_5",
                            "noise seed 1 removed as run and as donor", STATUS["sens"])
            same = ctx.noise[P.T.f_idx] == ctx.noise[P.T.s_idx]
            rows += rows_of(quantities(ctx, P, sel=same), c, "pairs_same_noise_seed",
                            "pairs whose two runs have the same noise seed", STATUS["sens"])
            rows += rows_of(quantities(ctx, P, sel=~same), c, "pairs_different_noise_seed",
                            "pairs whose two runs have different noise seeds", STATUS["sens"])
            cs, cd = P.vals["M4"]["cnt_same"], P.vals["M4"]["cnt_diff"]
            rows += rows_of(quantities(ctx, P, sel=cs > 0, peer_key="peer_same"), c, "donors_same_noise_seed",
                            "Peer over donor combinations (k, l) with equal noise seeds; pairs with >= 1 such combination",
                            STATUS["np"])
            rows += rows_of(quantities(ctx, P, sel=cd > 0, peer_key="peer_diff"), c, "donors_different_noise_seed",
                            "Peer over donor combinations (k, l) with different noise seeds; pairs with >= 1 such "
                            "combination", STATUS["np"])
            both = (cs > 0) & (cd > 0)
            Tb = P.T.subset(both)
            V = {}
            for m in MON:
                V[f"PeerSameSeed({m})"] = P.vals[m]["peer_same"][:, both]
                V[f"PeerDiffSeed({m})"] = P.vals[m]["peer_diff"][:, both]
            Eb = VP.estimate_many(V, Tb, ctx.W)
            for m in MON:
                Eb[f"PeerSameSeed({m}) - PeerDiffSeed({m})"] = Eb[f"PeerSameSeed({m})"] - Eb[f"PeerDiffSeed({m})"]
            rows += rows_of(Eb, c, "donors_both_kinds",
                            "pairs with donor combinations of both kinds; Peer split by donor noise seed",
                            STATUS["np"])
            for kind in ("scene", "task"):
                rows += rows_of(quantities(ctx, P, a=VP.pair_weights(P.T, kind)), c, f"weight_{kind}_equal",
                                f"{kind}-equal weighting of the pairs" if kind == "task" else
                                "every (failure scene, success scene) combination equal weight", STATUS["np"])
            for oid in (f"A-{c}-wi-M7mM4", f"A-{c}-wi-M7mM6", f"A-{c}-wi-M4", f"A-{c}-wi-M6", f"A-{c}-wi-M7",
                        f"A-{c}-cr-M7mM4"):
                o = off.loc[oid]
                rows.append(dict(c=c, population="official_" + ("within_scene" if "-wi-" in oid else "cross_scene_full"),
                                 population_label=f"official_table.csv {oid} ({o.pairing}, all pairs of comp.pairing)",
                                 quantity=o.monitor_or_score.split(" (")[0].split(" =")[0] + (
                                     " within-scene" if "-wi-" in oid else " cross-scene (full set)"),
                                 value=o.point, lo95=o.lo95, hi95=o.hi95, value_pts=100 * o.point,
                                 lo95_pts=100 * o.lo95, hi95_pts=100 * o.hi95, pairs=o.n_pairs, scenes=o.n_scenes,
                                 tasks=o.n_tasks, status=STATUS["official"], note=oid))
                q = rows[-1]["quantity"]
                rows[-1].update(ref=ref_of(q), direction=direction_of(q, o.lo95, o.hi95),
                                near_zero_003=near_of(q, o.lo95, o.hi95))
        timing[f"analysis_c{c}_s"] = round(time.time() - t0, 2)
        log(f"c={c}: {timing[f'analysis_c{c}_s']} s")
    return pd.DataFrame(rows), pops


def readings(ct: pd.DataFrame) -> pd.DataFrame:
    """Mechanical application of the reading table of spec section 5 (c = 13 main, c = 25 sensitivity)."""
    def g(c, pop, q):
        r = ct[(ct.c == c) & (ct.population == pop) & (ct.quantity == q)]
        assert len(r) == 1, (c, pop, q, len(r))
        return r.iloc[0]
    out = []
    for c in (13, 25):
        for m in MON:
            P, R = g(c, "main", f"Peer({m})"), g(c, "main", f"R({m})")
            ok = bool(P.lo95 > 0.5 and VP.near_zero(R.lo95, R.hi95))
            out.append(dict(c=c, row=1, subject=m, condition="Peer lower bound > 0.5 and the R interval within +-0.03",
                            evidence=f"Peer lo95 = {P.lo95:.4f}; R = {R.value:.4f} [{R.lo95:.4f}, {R.hi95:.4f}]",
                            applies=ok))
        K = g(c, "main", "K = R(M7) - R(M4)")
        for m in ("M4", "M7", "M6"):
            R = g(c, "main", f"R({m})")
            ok = bool(R.direction == "positive" and K.direction == "indistinguishable")
            out.append(dict(c=c, row=2, subject=m, condition="R positive and K indistinguishable",
                            evidence=f"R({m}) = {R.value:.4f} [{R.lo95:.4f}, {R.hi95:.4f}] ({R.direction}); "
                                     f"K = {K.value:.4f} [{K.lo95:.4f}, {K.hi95:.4f}] ({K.direction})", applies=ok))
        O = g(c, "main", "Own(M7) - Own(M4)")
        Wi = ct[(ct.c == c) & (ct.population == "official_within_scene") & (ct.note == f"A-{c}-wi-M7mM4")].iloc[0]
        ok = bool(K.direction == "positive" and (O.lo95 <= 0 or Wi.lo95 <= 0))
        out.append(dict(c=c, row=3, subject="K", condition="K positive, but Own(M7) - Own(M4) or within-scene M7 - M4 "
                                                            "not positive (lower bound <= 0)",
                        evidence=f"K ({K.direction}); Own(M7)-Own(M4) = {O.value:.4f} [{O.lo95:.4f}, {O.hi95:.4f}]; "
                                 f"within-scene M7-M4 = {Wi.value:.4f} [{Wi.lo95:.4f}, {Wi.hi95:.4f}]", applies=ok))
    # row 4: direction of the point estimate changes with the cutoff, the task left out or a few scenes
    for q in ["K = R(M7) - R(M4)", "R(M4)", "R(M6)", "R(M7)", "R(M7) - R(M6)", "R(M6) - R(M4)"]:
        sub = ct[(ct.quantity == q) & ct.c.isin([13, 25]) &
                 (ct.population.str.startswith("loo_task:") | ct.population.isin(["main", "all_E_members_eligible"]))]
        signs = np.sign(sub.value.to_numpy())
        main_signs = {c: float(np.sign(g(c, "main", q).value)) for c in (13, 25)}
        flips_c = main_signs[13] != main_signs[25]
        flips_other = {c: sorted(sub[(sub.c == c) & (np.sign(sub.value) != main_signs[c])].population.tolist())
                       for c in (13, 25)}
        out.append(dict(c="13 and 25", row=4, subject=q,
                        condition="direction of the point estimate changes with the cutoff, the task left out or "
                                  "the scene subset (all E members eligible)",
                        evidence=f"main sign c=13 {main_signs[13]:+.0f}, c=25 {main_signs[25]:+.0f}; populations "
                                 f"with the other sign: c=13 {flips_other[13] or 'none'}; c=25 "
                                 f"{flips_other[25] or 'none'}; zero point estimates: {int((signs == 0).sum())}",
                        applies=bool(flips_c or flips_other[13] or flips_other[25])))
    return pd.DataFrame(out)


def cutoff_difference(ctx: Ctx, pops: dict) -> pd.DataFrame:
    """NOT pre-specified (added after the verification of Y3): direct estimate of the cutoff difference X(25) - X(13)
    on the pairs present in population A at BOTH cutoffs (spec section 7: a change over time needs a direct estimate
    on the sample eligible at both cutoffs). Per pair, the c = 13 values use the c = 13 scores and donor sets and the
    c = 25 values the c = 25 scores and donor sets; both are averaged over the 3 training seeds, and every difference
    is computed on the same 2,000 shared resamples (cross-scene pair weight w_i * w_j)."""
    P13, P25 = pops[13], pops[25]
    pos = {(int(f), int(s)): n for n, (f, s) in enumerate(zip(P13.T.f_idx, P13.T.s_idx))}
    idx13 = np.array([pos[(int(f), int(s))] for f, s in zip(P25.T.f_idx, P25.T.s_idx)])  # KeyError = not common
    T = P25.T
    T13 = P13.T.subset(idx13)
    for fld in ("f_idx", "s_idx", "gf", "gs", "task", "fold"):
        assert np.array_equal(getattr(T13, fld), getattr(T, fld)), f"common pairs differ in {fld}"
    V = {}
    for m in MON:
        for k, lab in (("own", "Own"), ("peer", "Peer")):
            V[f"{lab}({m}) c13"] = P13.vals[m][k][:, idx13]
            V[f"{lab}({m}) c25"] = P25.vals[m][k]
    E = VP.estimate_many(V, T, ctx.W)
    D = {}
    for m in MON:
        for c in (13, 25):
            E[f"R({m}) c{c}"] = E[f"Own({m}) c{c}"] - E[f"Peer({m}) c{c}"]
        for lab in ("Own", "Peer", "R"):
            D[f"{lab}({m}) c25 - c13"] = E[f"{lab}({m}) c25"] - E[f"{lab}({m}) c13"]
    for c in (13, 25):
        E[f"K c{c}"] = E[f"R(M7) c{c}"] - E[f"R(M4) c{c}"]
    D["K c25 - c13"] = E["K c25"] - E["K c13"]
    st = ("exploratory; descriptive, NOT pre-specified (added after verification; spec section 7: direct estimate of "
          "the cutoff difference on the pairs present at both cutoffs)")
    lab = "pairs of population A present at both c = 13 and c = 25"
    rows = rows_of({k: v for k, v in E.items()}, "13 and 25", "common_pairs_13_25", lab, st,
                   "level at one cutoff on the common pairs")
    rows += rows_of(D, "25 minus 13", "common_pairs_13_25", lab, st, "direct cutoff difference on the common pairs")
    return pd.DataFrame(rows)  # ref_of(): 0.5 for the Own/Peer levels, 0 for R, K and every difference


# ----------------------------------------------------------------------------------------------------------------
def manifest(args, out: Path) -> dict:
    files = {}
    cw = Path(os.environ["COMP_WORK"])
    inputs = dict(v3.input_files())
    inputs["<audit root>/results/rep/calls.npz"] = CD._rep() / "calls.npz"
    inputs[f"<audit root>/results/rep_probes/cache/scores_{CD.LEARNED_CACHE['safe_lstm']}.npz"] = \
        CD._cache() / f"scores_{CD.LEARNED_CACHE['safe_lstm']}.npz"
    inputs["complementarity/results/09_phase2_summary/official_table.csv"] = \
        repo() / "complementarity/results/09_phase2_summary/official_table.csv"
    for name, p in inputs.items():
        p = Path(p)
        files[name] = dict(sha256=sha256(p), bytes=p.stat().st_size)
    head = subprocess.run(["git", "-C", str(repo()), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    outs = {f.name: dict(sha256=sha256(f), bytes=f.stat().st_size) for f in sorted(out.iterdir())
            if f.is_file() and f.name != "manifest.json"}
    return dict(item="v3 Y3 analysis A (exploratory)", spec="docs/plan/PLAN_1223_V3.md sections 5, 7",
                git_head=head, python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                host_role="one lab server (CPU only)", inputs=files, outputs=outs,
                bootstrap=dict(source="comp.pairs.boot_weights()", seed=CP.BOOT_SEED, n=CP.N_BOOT),
                commands=["source <mirror>/complementarity/env.sh",
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_tests.py',
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_run.py --small',
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_run.py',
                          "locally: bash complementarity/tools/fetch_v3.sh A"],
                argv=sys.argv[1:])


def small_run(ctx: Ctx, timing: dict):
    """One task, test fold 0, training seed 0, 100 resamples, c = 13 (timing and plumbing only)."""
    t0 = time.time()
    T, _, _ = v3.cross_pairs_A(13)
    task0 = sorted(set(T.task.tolist()))[0]
    P = Pop(ctx, 13, restrict=lambda T: (T.task == task0) & (T.fold == 0))
    t1 = time.time()
    E = quantities(ctx, P)
    t2 = time.time()
    r = pd.DataFrame(rows_of(E, 13, f"small:{task0}:fold0:seed0:B100", "small validation slice", "timing only"))
    d = Path(os.environ["COMP_WORK"]) / "v3" / "v3_a"
    d.mkdir(parents=True, exist_ok=True)
    r.to_csv(d / "small_contrasts.csv", index=False)
    timing.update(small_task=task0, small_pairs=len(P.T), small_values_s=round(t1 - t0, 3),
                  small_estimate_s=round(t2 - t1, 3))
    (d / "small_timing.json").write_text(json.dumps(timing, indent=1))
    log(f"small slice {task0} fold 0: {len(P.T)} pairs, values {t1 - t0:.2f} s, estimates {t2 - t1:.2f} s")
    print(r[["quantity", "value", "lo95", "hi95", "pairs", "scenes"]].to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true")
    args = ap.parse_args()
    t_all = time.time()
    timing = dict(start_local=time.strftime("%Y-%m-%d %H:%M:%S"))
    ctx = Ctx(args.small)
    if args.small:
        small_run(ctx, timing)
        return
    out = Path(os.environ["COMP_WORK"]) / "out" / "final_1223_v3" / "A"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    an = anchors(ctx)
    an.to_csv(out / "anchors.csv", index=False)
    timing["anchors_s"] = round(time.time() - t0, 2)
    log(f"anchors: all ok = {bool(an.ok.all())}, max abs diff = {an[an.field.isin(['point','lo95','hi95'])].abs_diff.max():.2e}")
    if not an.ok.all():
        print(an[~an.ok].to_string())
        raise SystemExit("anchor failed: stop (spec section 3)")
    t0 = time.time()
    cc = comparators_check(ctx)
    (out / "comparators_check.json").write_text(json.dumps(cc, indent=1))
    timing["comparators_check_s"] = round(time.time() - t0, 2)
    ok_cmp = cc["safe_lstm_fold_equals_monitor_fold"] and all(cc["monitor_score_file_test_fold_equals_safe_fold"].values())
    if not ok_cmp:
        raise SystemExit("SAFE-LSTM folds differ from the monitors' folds: comparator rows would be invalid")
    ct, pops = analysis(ctx, timing)
    ct.to_csv(out / "contrasts.csv", index=False)
    rd = readings(ct)
    rd.to_csv(out / "readings.csv", index=False)
    cdiff = cutoff_difference(ctx, pops)
    cdiff.to_csv(out / "cutoff_difference.csv", index=False)
    log(f"cutoff difference on {int(cdiff.pairs.iloc[0])} common pairs written")
    t0 = time.time()
    pb = peer_by_pair(ctx, pops)
    pb.to_csv(out / "peer_by_pair.csv.gz", index=False, float_format="%.10g", compression="gzip")
    ctx.ep[["row", "key", "task", "init", "noise_seed", "campaign", "fold", "g", "fail", "n_calls", "in_E"]] \
        .to_csv(out / "episode_index.csv", index=False)
    cov = coverage(ctx)
    cov.to_csv(out / "coverage.csv", index=False)
    ex = example(ctx, pops[13])
    ex.to_csv(out / "example_two_scenes.csv", index=False, float_format="%.10g")
    timing["tables_s"] = round(time.time() - t0, 2)
    # cross-checks against the foundation tables
    fa = pd.read_csv(repo() / "audit/results/final_1223_v3/foundation/population_A.csv")
    xc = {}
    for c in CUTS:
        for var in ("main", "noise_seed_1_removed", "all_E_members_eligible"):
            r = fa[(fa.c == c) & (fa.variant == var)]
            if not len(r):
                continue
            cv = cov[(cov.kind == "attrition") & (cov.c == c) & (cov.population == var) & (cov.task == "ALL") &
                     (cov.step == "3_population_A")]
            if len(cv):
                xc[f"c{c}-{var}"] = bool(int(cv.n_pairs.iloc[0]) == int(r.pairs.iloc[0]) and
                                         int(cv.n_scenes.iloc[0]) == int(r.scenes.iloc[0]))
    timing["total_s"] = round(time.time() - t_all, 2)
    timing["end_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    timing["foundation_population_match"] = xc
    (out / "timing.json").write_text(json.dumps(timing, indent=1))
    (out / "manifest.json").write_text(json.dumps(manifest(args, out), indent=1, default=str))
    log(f"done in {timing['total_s']} s; foundation population match: {xc}")


if __name__ == "__main__":
    main()
