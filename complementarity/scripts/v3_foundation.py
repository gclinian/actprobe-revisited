"""v3 item Y1 (EXPLORATORY phase 3): lock the data and the baselines (docs/plan/PLAN_1223_V3.md sections 3, 5, 6).

Reads only stored files (score files, dataset, splits, swap files of the phase-1 run, checkpoints' metadata); runs no
inference, trains nothing. CPU only. Writes small tables to $COMP_WORK/out/final_1223_v3/foundation/.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_foundation.py [--no-hash-vis]

Outputs: manifest.json, acceptance.csv, baselines.csv, population_B.csv, population_B_scenes.csv, population_B_rules.csv,
population_A.csv, population_A_donors.csv, structure_*.csv, checkpoints.csv, call0_check.csv, timing.json.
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
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, rq3_train as RT, v3  # noqa: E402

EXACT = 1e-9          # acceptance tolerance against official_table.csv
TEAM_B = {13: dict(scenes=106, pairs=816, tasks=9, quads=2508, ordered=2890),
          25: dict(scenes=73, pairs=510, tasks=9, quads=1412, ordered=1760)}
OFFICIAL_N = {13: dict(cross_pairs=26062, cross_scenes=480), 25: dict(cross_pairs=15713, cross_scenes=376)}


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


def out_dir() -> Path:
    p = Path(os.environ["COMP_WORK"]) / "out" / "final_1223_v3" / "foundation"
    p.mkdir(parents=True, exist_ok=True)
    return p


def swap_dir() -> Path:
    return v3.rq3_root() / "runs" / "main" / "swap"


def models_dir() -> Path:
    return v3.rq3_root() / "runs" / "main" / "models"


# ----------------------------------------------------------------------------------------------------------------
def manifest(a, extra_files: dict) -> dict:
    import torch
    g = lambda *x: subprocess.run(["git", "-C", str(repo()), *x], capture_output=True, text=True,  # noqa: E731
                                  check=True).stdout.strip()
    head = g("rev-parse", "HEAD")
    commits = []
    for line in g("log", "--format=%H%x09%s", "7d653bc..HEAD").splitlines():
        sha, subj = line.split("\t", 1)
        files = g("diff-tree", "--no-commit-id", "--name-status", "-r", sha).splitlines()
        commits.append(dict(commit=sha[:12], subject=subj, files=files))
    changed = g("diff", "--name-status", "7d653bc", "HEAD").splitlines()
    files = {}
    for name, p in {**v3.input_files(), **extra_files}.items():
        if name.endswith("vis_dinov3_vitb16.npy") and a.no_hash_vis:
            files[name] = dict(sha256=None, bytes=p.stat().st_size)
            continue
        files[name] = dict(sha256=sha256(p), bytes=p.stat().st_size)
    return dict(item="Y1 v3_foundation", status="exploratory (phase 3)", spec="docs/plan/PLAN_1223_V3.md",
                git_head=head, base_commit="7d653bc", commits_since_base=commits, files_changed_since_base=changed,
                python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, torch=torch.__version__,
                paths_note="names relative to COMP_WORK (rq3/...) or to the audit root (<audit root>/...)",
                inputs=files, boot_seed=CP.BOOT_SEED, n_boot=CP.N_BOOT, tol=v3.TOL,
                created_taipei=subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                                              env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip())


# ----------------------------------------------------------------------------------------------------------------
def official() -> pd.DataFrame:
    o = pd.read_csv(repo() / "complementarity" / "results" / "09_phase2_summary" / "official_table.csv")
    return o.drop_duplicates("id").set_index("id")


def acc_row(rows, item, expected, measured, source, tol=EXACT):
    if expected is None or (isinstance(expected, float) and np.isnan(expected)):
        d, ok = np.nan, None
    else:
        d = abs(float(measured) - float(expected))
        ok = bool(d <= tol)
    rows.append(dict(item=item, expected=expected, measured=measured, abs_diff=d, source=source, ok=ok))


def baselines(acc: list) -> pd.DataFrame:
    """Within- and cross-scene AUROC of M4, M6, M7 and the three differences; compared with official_table.csv."""
    O = official()
    rows = []
    for c in v3.CUTOFFS:
        T = v3.pair_table(c)
        for pg, tag in (("within", "wi"), ("cross", "cr")):
            Tp = T.pairing(pg)
            est = {g: v3.estimate(v3.pair_values(v3.oof(g, c), Tp), Tp) for g in v3.GROUPS}
            # independent route for within-scene: comp.pairs.evaluate on {key: score} dicts
            if pg == "within":
                P = CP.build_pairs(c)
                keys = v3.episodes().key.to_numpy()
                for g in v3.GROUPS:
                    s = v3.oof(g, c)
                    st = CP.evaluate([dict(zip(keys, s[i])) for i in range(3)], P, tol=v3.TOL)
                    assert abs(st.point - est[g].point) < 1e-12 and abs(st.lo() - est[g].ci()[0]) < 1e-12, g
            q = dict(M4=est["M4"], M6=est["M6"], M7=est["M7"], M6mM4=est["M6"] - est["M4"],
                     M7mM6=est["M7"] - est["M6"], M7mM4=est["M7"] - est["M4"])
            for name, e in q.items():
                lo, hi = e.ci("init", 0.95)
                oid = f"A-{c}-{tag}-{name}"
                r = dict(id=oid, c=c, pairing=pg, quantity=name, point=e.point, lo95=lo, hi95=hi,
                         n_pairs=Tp.n_pairs, n_scenes=Tp.n_scenes, n_tasks=Tp.n_tasks,
                         seed0=e.per_seed[0], seed1=e.per_seed[1], seed2=e.per_seed[2])
                rows.append(r)
                o = O.loc[oid]
                for fld in ("point", "lo95", "hi95"):
                    acc_row(acc, f"{oid} {fld}", float(o[fld]), r[fld], f"official_table.csv id {oid}")
                if name == "M4":
                    for fld in ("n_pairs", "n_scenes", "n_tasks"):
                        acc_row(acc, f"{oid} {fld}", int(o[fld]), r[fld], f"official_table.csv id {oid}", 0)
    return pd.DataFrame(rows)


def swap_repro(acc: list) -> pd.DataFrame:
    """Phase-1 random visual swap from the stored per-episode swapped scores (rq3_eval.py swap logic)."""
    O = official()
    rows = []
    keys = v3.episodes().key.to_numpy()
    for c in v3.CUTOFFS:
        P = CP.build_pairs(c)
        with np.load(swap_dir() / f"lstm-M7-c{c}-orig.npz", allow_pickle=False) as z:
            assert np.array_equal(z["keys"].astype(str), keys)
            orig = np.asarray(z["score"], float)
        stored = v3.oof("M7", c)
        Tw = v3.pair_table(c).pairing("within")
        Mo = v3.pair_values(orig, Tw).mean(0)
        deltas, n_rep = [], 0
        while (swap_dir() / f"lstm-M7-c{c}-r{n_rep:02d}.npz").exists():
            with np.load(swap_dir() / f"lstm-M7-c{c}-r{n_rep:02d}.npz", allow_pickle=False) as z:
                assert np.array_equal(z["keys"].astype(str), keys)
                sw = np.asarray(z["score"], float)
            deltas.append(v3.pair_values(sw, Tw).mean(0) - Mo)
            n_rep += 1
        D = np.mean(deltas, axis=0)
        st = CP.bootstrap(D, P)                                     # route of rq3_eval.py swap
        e = v3.estimate(D, Tw)                                      # route of comp.pairing (same resamples)
        assert abs(st.point - e.point) < 1e-12 and abs(st.lo() - e.ci()[0]) < 1e-12
        # pairs-on-stored-score swap delta (orig re-scored vs stored test score differ by < 1e-6)
        Ms = v3.pair_values(stored, Tw).mean(0)
        oid = f"G-swap-{c}"
        r = dict(id=oid, c=c, n_repeats=n_rep, point=st.point, lo95=st.lo(), hi95=st.hi(), n_pairs=P.n_pairs,
                 n_scenes=P.n_cells, n_tasks=P.n_tasks, auroc_orig_rescored=float(Mo.mean()),
                 auroc_stored=float(Ms.mean()), orig_vs_stored_maxabs=float(np.abs(orig - stored).max()),
                 pairvalue_orig_vs_stored_ndiff=int((v3.pair_values(orig, Tw) != v3.pair_values(stored, Tw)).sum()))
        rows.append(r)
        o = O.loc[oid]
        for fld in ("point", "lo95", "hi95"):
            acc_row(acc, f"{oid} {fld}", float(o[fld]), r[fld], f"official_table.csv id {oid}")
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------------------------
def population_B(acc: list):
    ep = v3.episodes()
    tasks_all = sorted(ep.task.unique())
    summ, scenes, rules = [], [], []
    for c in v3.CUTOFFS:
        B = v3.scenes_B(c)
        P = CP.build_pairs(c)
        sc_all = v3.scene_counts(c)
        # rule P: counts from the pairs file (task, init, fail_key, success_key de-duplicated), as the team did
        pt = P.table()
        cnt = pt.groupby("cell").agg(nF=("fail_key", "nunique"), nS=("success_key", "nunique")).reset_index()
        cntB = cnt[(cnt.nF >= 2) & (cnt.nS >= 2)]
        nE = sc_all.set_index("g").n_E
        nel = sc_all.set_index("g").n_elig
        cand = {
            "Q1 ordered (F,S,F',S'), F'!=F, S'!=S: sum nF nS (nF-1)(nS-1)": int(B.n_quad.sum()),
            "Q2 unordered {F,F'} x {S,S'}: sum C(nF,2) C(nS,2)":
                int((B.n_F * (B.n_F - 1) // 2 * B.n_S * (B.n_S - 1) // 2).sum()),
            "Q3 (F,S) x unordered donors: sum nF nS (nF-1)(nS-1) / 2": int(B.n_quad.sum() // 2),
            "O1 ordered (receiver, donor), both eligible, B scenes: sum n_el (n_el-1)": int(B.n_ordered.sum()),
            "O2 ordered (receiver, donor) over all E members of B scenes: sum n_E (n_E-1)":
                int(sum(nE[g] * (nE[g] - 1) for g in B.g)),
            "O3 ordered (receiver, donor), receivers and donors among the scene's eligible F and S of B pairs, "
            "donor of the other or same outcome: sum (nF+nS)(nF+nS-1)": int(((B.n_F + B.n_S) * (B.n_F + B.n_S - 1)).sum()),
            "O4 receiver-donor combos used by Matched + Reversed: sum 2 nF nS (nF-1+nS-1)... per pair (F,S): F gets "
            "nF-1 + nS-1 donors, S gets nS-1 + nF-1: sum nF nS 2(nF+nS-2)": int((B.n_pairs * 2 * (B.n_F + B.n_S - 2)).sum()),
            "O5 distinct (receiver, donor) of different outcome only: sum 2 nF nS": int((2 * B.n_F * B.n_S).sum()),
            "O6 distinct (receiver, donor) needed (F<-F', F<-S', S<-S', S<-F'), = O1 when every eligible run is "
            "an F or S": int((B.n_F * (B.n_F - 1) + B.n_S * (B.n_S - 1) + 2 * B.n_F * B.n_S).sum()),
            "O7 ordered (receiver, donor) over eligible runs of ALL scenes with a within-scene pair":
                int(sum(nel[g] * (nel[g] - 1) for g in sorted(set(P.gi.tolist())))),
            "O8 ordered (receiver, donor) over E members of ALL scenes with a within-scene pair":
                int(sum(nE[g] * (nE[g] - 1) for g in sorted(set(P.gi.tolist())))),
        }
        for k, v in cand.items():
            rules.append(dict(c=c, rule=k, value=v))
        r = dict(c=c, scenes=len(B), pairs=int(B.n_pairs.sum()), tasks=B.task.nunique(), quads=int(B.n_quad.sum()),
                 ordered_receiver_donor=int(B.n_ordered.sum()),
                 scenes_rule_pairsfile=len(cntB), pairs_rule_pairsfile=int((cntB.nF * cntB.nS).sum()),
                 all_scenes=P.n_cells, all_pairs=P.n_pairs,
                 excluded_tasks="; ".join(t.split("/")[-1] for t in tasks_all if t not in set(B.task)),
                 excluded_scenes_with_pairs=P.n_cells - len(B),
                 excluded_pairs=P.n_pairs - int(B.n_pairs.sum()), folds=B.fold.nunique())
        summ.append(r)
        t = TEAM_B[c]
        acc_row(acc, f"B c={c} scenes (>=2 eligible F and >=2 eligible S)", t["scenes"], r["scenes"],
                "PLAN_1223_V3 section 6 (team count)", 0)
        acc_row(acc, f"B c={c} pairs", t["pairs"], r["pairs"], "PLAN_1223_V3 section 6", 0)
        acc_row(acc, f"B c={c} tasks", t["tasks"], r["tasks"], "PLAN_1223_V3 section 6", 0)
        acc_row(acc, f"B c={c} four-run combinations (rule Q1)", t["quads"], r["quads"], "PLAN_1223_V3 section 6", 0)
        acc_row(acc, f"B c={c} ordered (receiver, donor) of different eligible runs (rule O1)", t["ordered"],
                r["ordered_receiver_donor"], "team plan section 6 (estimate, not in PLAN_1223_V3)", 0)
        Bs = B.merge(ep.groupby("g").agg(init=("init", "first")).reset_index(), on="g")
        Bs["c"] = c
        Bs["in_B"] = True
        # scenes with a within-scene pair that are NOT in B (excluded: fewer than 2 eligible F or fewer than 2 S)
        Xs = sc_all[sc_all.g.isin(sorted(set(P.gi.tolist()) - set(B.g.tolist())))].copy()
        Xs = Xs.merge(ep.groupby("g").agg(init=("init", "first")).reset_index(), on="g")
        Xs["c"], Xs["in_B"] = c, False
        Xs["n_pairs"] = Xs.n_F * Xs.n_S
        Xs["n_quad"] = Xs.n_F * Xs.n_S * (Xs.n_F - 1) * (Xs.n_S - 1)
        Xs["n_ordered"] = Xs.n_elig * (Xs.n_elig - 1)
        cols = ["c", "in_B", "g", "task", "init", "fold", "n_E", "n_elig", "n_F", "n_S", "n_pairs", "n_quad",
                "n_ordered"]
        scenes.append(pd.concat([Bs[cols], Xs[cols]]))
    sc = pd.concat(scenes)
    sc["task"] = sc.task.str.split("/").str[-1]
    return pd.DataFrame(summ), sc, pd.DataFrame(rules)


def population_B_by_task(scenes: pd.DataFrame) -> pd.DataFrame:
    """Per cutoff and task: scenes / pairs with a within-scene pair, and how many are in B."""
    rows = []
    for (c, t), d in scenes.groupby(["c", "task"]):
        b = d[d.in_B]
        rows.append(dict(c=c, task=t, scenes_within=len(d), pairs_within=int(d.n_pairs.sum()), scenes_B=len(b),
                         pairs_B=int(b.n_pairs.sum()), quads_B=int(b.n_quad.sum()),
                         ordered_B=int(b.n_ordered.sum())))
    return pd.DataFrame(rows)


def population_A(acc: list):
    ep = v3.episodes()
    variants = {"main": (None, False), "noise_seed_1_removed": (ep.noise_seed.to_numpy() != 1, False),
                "all_E_members_eligible": (None, True)}
    rows, dons = [], []
    for c in (1,) + v3.CUTOFFS:             # c = 1: population of the call-0 row of analysis A
        Tc = v3.pair_table(c).pairing("cross")
        if c in OFFICIAL_N:
            acc_row(acc, f"cross-scene pairs c={c}", OFFICIAL_N[c]["cross_pairs"], Tc.n_pairs,
                    f"official_table.csv id A-{c}-cr-M4", 0)
            acc_row(acc, f"cross-scene scenes c={c}", OFFICIAL_N[c]["cross_scenes"], Tc.n_scenes,
                    f"official_table.csv id A-{c}-cr-M4", 0)
        for name, (mask, allel) in variants.items():
            if c == 1 and name != "main":
                continue
            TA, df_, ds_ = v3.cross_pairs_A(c, mask, allel)
            base = (Tc if mask is None else v3.pair_table_from(mask, c).pairing("cross"))
            sc = v3.scene_counts(c, mask).set_index("g")
            lowf = np.array([sc.n_elig[x] < 2 for x in base.gf.tolist()])
            lows = np.array([sc.n_elig[x] < 2 for x in base.gs.tolist()])
            notall = np.array([(not sc.all_elig[a]) or (not sc.all_elig[b])
                               for a, b in zip(base.gf.tolist(), base.gs.tolist())]) if allel else np.zeros(len(lowf), bool)
            rows.append(dict(c=c, variant=name, base_pairs=base.n_pairs, base_scenes=base.n_scenes,
                             pairs=TA.n_pairs, scenes=TA.n_scenes, tasks=TA.n_tasks,
                             fail_scenes=len(set(TA.gf.tolist())), success_scenes=len(set(TA.gs.tolist())),
                             dropped=base.n_pairs - TA.n_pairs,
                             dropped_fail_scene_lt2=int((lowf & ~lows).sum()),
                             dropped_success_scene_lt2=int((lows & ~lowf).sum()),
                             dropped_both_lt2=int((lowf & lows).sum()),
                             dropped_not_all_eligible_only=int((notall & ~lowf & ~lows).sum()),
                             scenes_lt2_eligible=int((sc.n_elig < 2).sum()),
                             scenes_lt2_eligible_with_1=int((sc.n_elig == 1).sum()),
                             mean_donors_fail=float(df_.mean()), mean_donors_success=float(ds_.mean()),
                             mean_donor_combos=float((df_ * ds_).mean()),
                             total_peer_comparisons=int((df_ * ds_).sum())))
            for side, arr in (("fail", df_), ("success", ds_), ("product", df_ * ds_)):
                vc = pd.Series(arr).value_counts().sort_index()
                for k, n in vc.items():
                    dons.append(dict(c=c, variant=name, side=side, n_donors=int(k), n_pairs=int(n)))
    return pd.DataFrame(rows), pd.DataFrame(dons)


# ----------------------------------------------------------------------------------------------------------------
def structure(acc: list) -> dict:
    ep = v3.episodes()
    E = ep[ep.in_E == 1]
    out = {}
    # a. set E
    nE = E.groupby("g").size()
    acc_row(acc, "E episodes", 2750, len(E), "PLAN_1223_V3 section 3", 0)
    acc_row(acc, "E failures", 902, int(E.fail.sum()), "PLAN_1223_V3 section 3", 0)
    acc_row(acc, "E initial states (scenes)", 500, E.g.nunique(), "PLAN_1223_V3 section 3", 0)
    acc_row(acc, "scenes with 5 E episodes", 250, int((nE == 5).sum()), "PLAN_1223_V3 section 3", 0)
    acc_row(acc, "scenes with 6 E episodes", 250, int((nE == 6).sum()), "PLAN_1223_V3 section 3", 0)
    X = ep[ep.in_E == 0]
    acc_row(acc, "episodes excluded from E", 250, len(X), "PLAN_1223_V3 section 3", 0)
    acc_row(acc, "excluded episodes with noise seed 1", 250, int((X.noise_seed == 1).sum()),
            "PLAN_1223_V3 section 3", 0)
    # measured from the files themselves (np.load of field 'seeds'), not through the asserting loader comp.v3
    n_seed_ok = 0
    for grp in v3.GROUPS:
        for c in v3.CUTOFFS:
            with np.load(v3.score_path(grp, c), allow_pickle=False) as z:
                n_seed_ok += int(np.asarray(z["seeds"]).tolist() == list(v3.SEEDS))
    acc_row(acc, "score files (of 6) whose training seeds are 0,1,2", 6, n_seed_ok,
            "field 'seeds' of the six score files lstm-{M4,M6,M7}-c{13,25}.npz", 0)
    # seeds per scene
    pat = E.groupby("g").noise_seed.apply(lambda s: ",".join(map(str, sorted(s)))).value_counts()
    out["structure_seeds_per_scene"] = pat.rename_axis("noise_seeds_in_E").reset_index(name="n_scenes")
    # campaign x noise seed (all 3,000)
    out["structure_campaign_by_seed"] = pd.crosstab(ep.noise_seed, ep.campaign).add_prefix("campaign_").reset_index()
    # failure rate by noise seed
    fr = []
    for s, gdf in ep.groupby("noise_seed"):
        e_ = gdf[gdf.in_E == 1]
        fr.append(dict(noise_seed=s, n_all=len(gdf), fail_all=int(gdf.fail.sum()), rate_all=gdf.fail.mean(),
                       n_E=len(e_), fail_E=int(e_.fail.sum()), rate_E=e_.fail.mean() if len(e_) else np.nan,
                       campaigns=",".join(map(str, sorted(gdf.campaign.unique())))))
    out["structure_failrate_by_seed"] = pd.DataFrame(fr)
    # n_calls of failures and successes
    rows = []
    for c in v3.CUTOFFS:
        rows.append(dict(c=c, E_failures=int(E.fail.sum()),
                         E_failures_ncalls_lt_c=int(((E.fail == 1) & (E.n_calls < c)).sum()),
                         E_failures_ncalls_eq_50=int(((E.fail == 1) & (E.n_calls == 50)).sum()),
                         E_failures_ncalls_min=int(E[E.fail == 1].n_calls.min()),
                         E_successes=int((E.fail == 0).sum()),
                         E_successes_ncalls_lt_c=int(((E.fail == 0) & (E.n_calls < c)).sum()),
                         eligible=int(v3.eligible(c).sum()),
                         eligible_failures=int((v3.eligible(c) & (ep.fail.to_numpy() == 1)).sum())))
    out["structure_ncalls"] = pd.DataFrame(rows)
    # outcome mix per scene (E and eligible at c)
    mix = []
    for lab, c in (("E", None), ("eligible c=13", 13), ("eligible c=25", 25)):
        sc = v3.scene_counts(c or 1)
        nF, nS = (sc.n_F, sc.n_S)
        if c is None:
            g = E.groupby("g")
            nF = g.fail.sum().reindex(sc.g).to_numpy()
            nS = (g.size() - g.fail.sum()).reindex(sc.g).to_numpy()
        nF, nS = np.asarray(nF), np.asarray(nS)
        mix.append(dict(set=lab, scenes=len(sc), only_failures=int(((nF > 0) & (nS == 0)).sum()),
                        only_successes=int(((nS > 0) & (nF == 0)).sum()), mixed=int(((nF > 0) & (nS > 0)).sum()),
                        empty=int(((nF == 0) & (nS == 0)).sum()),
                        ge2F_ge2S=int(((nF >= 2) & (nS >= 2)).sum())))
    out["structure_scene_mix"] = pd.DataFrame(mix)
    # failure rate by task (E)
    out["structure_task"] = (E.groupby("task").agg(n_E=("fail", "size"), fail_E=("fail", "sum"),
                                                   rate_E=("fail", "mean")).reset_index()
                             .assign(task=lambda d: d.task.str.split("/").str[-1]))
    return out


# ----------------------------------------------------------------------------------------------------------------
def checkpoints() -> tuple:
    import torch
    md = models_dir()
    rows = []
    n_pt_total = len(list(md.glob("*.pt")))
    for g in v3.GROUPS:
        for c in v3.CUTOFFS:
            cfgs = v3.config(g, c)
            zf = v3._score_file(g, c)
            for f in range(RD.N_FOLDS):
                for si, s in enumerate(v3.SEEDS):
                    cfg = str(cfgs[f, si])
                    sel, meta, _ = RT.select_config(md, "lstm", g, c, f, s)
                    mid = RT.model_id("lstm", g, c, f, s, cfg)
                    pt, nz = md / f"{mid}.pt", md / f"{mid}.npz"
                    r = dict(group=g, c=c, fold=f, train_seed=s, config=cfg, reselected_config=sel,
                             weight_file=f"rq3/runs/main/models/{mid}.pt", weight_exists=pt.exists(),
                             weight_bytes=pt.stat().st_size if pt.exists() else np.nan,
                             result_file_exists=nz.exists(), val_loss=meta["val_loss"],
                             best_epoch=meta.get("best_epoch"), n_params=meta.get("n_params"),
                             device=meta.get("device"), gpu_model=meta.get("host_gpu"), vis=meta.get("vis"),
                             slots=json.dumps(meta.get("slots")))
                    with np.load(nz, allow_pickle=False) as z:
                        pc = z["percall"]
                    r["percall_vs_scorefile_maxabs"] = float(np.nanmax(np.abs(pc - zf["percall_allfolds"][f, si])))
                    r["percall_nan_pattern_equal"] = bool(np.array_equal(np.isnan(pc),
                                                                         np.isnan(zf["percall_allfolds"][f, si])))
                    if pt.exists():
                        ck = torch.load(pt, map_location="cpu", weights_only=False)
                        sd = ck["state_dict"]
                        r["norm_buffers"] = ",".join(sorted(k for k in sd if k.startswith(("mu_", "sd_"))))
                        r["dims"] = json.dumps(ck["dims"])
                        r["n_params_state"] = int(sum(v.numel() for k, v in sd.items()
                                                      if not k.startswith(("mu_", "sd_"))))
                    rows.append(r)
    vis = RD.vis_path("dinov3_vitb16")
    V = np.load(vis, mmap_mode="r")
    d = RD.load_dataset()
    short = np.flatnonzero(d.L < RD.T_MAX)
    zero_beyond = all(not np.any(np.asarray(V[i, d.L[i]:])) for i in short)
    nonzero_within = all(np.any(np.asarray(V[i, :d.L[i]]), axis=1).all() for i in short[:200])
    run = json.loads((v3.rq3_root() / "runs" / "main" / "run.json").read_text())
    feat = dict(file="rq3/vis_dinov3_vitb16.npy", shape=list(V.shape), dtype=str(V.dtype),
                episodes_with_L_lt_25=int(len(short)), zero_beyond_L=bool(zero_beyond),
                nonzero_within_L_first200_short=bool(nonzero_within), run_json=run,
                n_pt_files_in_models_dir=n_pt_total)
    return pd.DataFrame(rows), feat


# ----------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-hash-vis", action="store_true", help="skip sha256 of the 460 MB image-feature file")
    a = ap.parse_args()
    t0 = time.time()
    tm = {}
    out = out_dir()
    acc = []
    ep = v3.episodes()                       # all order / fold / split assertions
    tm["episodes_s"] = time.time() - t0
    log(f"episodes ok: {len(ep)} rows")
    st = structure(acc)
    for k, v in st.items():
        v.to_csv(out / f"{k}.csv", index=False)
    t1 = time.time()
    bl = baselines(acc)
    bl.to_csv(out / "baselines.csv", index=False)
    tm["baselines_s"] = time.time() - t1
    log("baselines done")
    t1 = time.time()
    sw = swap_repro(acc)
    sw.to_csv(out / "swap_repro.csv", index=False)
    tm["swap_s"] = time.time() - t1
    log("swap done")
    pb, pbs, pbr = population_B(acc)
    pb.to_csv(out / "population_B.csv", index=False)
    pbs.to_csv(out / "population_B_scenes.csv", index=False)
    pbr.to_csv(out / "population_B_rules.csv", index=False)
    population_B_by_task(pbs).to_csv(out / "population_B_by_task.csv", index=False)
    pa, pad = population_A(acc)
    pa.to_csv(out / "population_A.csv", index=False)
    pad.to_csv(out / "population_A_donors.csv", index=False)
    log("populations done")
    c0 = pd.DataFrame([v3.call0_check(g) for g in v3.GROUPS])
    c0.to_csv(out / "call0_check.csv", index=False)
    t1 = time.time()
    ck, feat = checkpoints()
    ck.to_csv(out / "checkpoints.csv", index=False)
    (out / "image_features.json").write_text(json.dumps(feat, indent=1, default=str))
    tm["checkpoints_s"] = time.time() - t1
    log("checkpoints done")
    A = pd.DataFrame(acc)
    A.to_csv(out / "acceptance.csv", index=False)
    extra = {f"rq3/runs/main/swap/lstm-M7-c{c}-{r}.npz": swap_dir() / f"lstm-M7-c{c}-{r}.npz"
             for c in v3.CUTOFFS for r in ["orig"] + [f"r{i:02d}" for i in range(20)]}
    extra["rq3/vis_dinov3_vitb16.npy"] = RD.vis_path("dinov3_vitb16")
    t1 = time.time()
    (out / "manifest.json").write_text(json.dumps(manifest(a, extra), indent=1, default=str))
    tm["manifest_s"] = time.time() - t1
    tm["total_s"] = time.time() - t0
    (out / "timing.json").write_text(json.dumps(tm, indent=1))
    bad = A[A.ok == False]  # noqa: E712
    log(f"acceptance: {int((A.ok == True).sum())} ok, {len(bad)} not ok, {int(A.ok.isna().sum())} without expected")  # noqa: E712
    if len(bad):
        print(bad.to_string())
    print(pb.to_string())
    print(pa.to_string())
    print(json.dumps(tm))


if __name__ == "__main__":
    main()
