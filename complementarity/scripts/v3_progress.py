"""v3 follow-up (NOT pre-specified; proposed after the v3 results were seen; descriptive only): progress checks and
excludable gains. Specification: docs/plan/PLAN_1223_V3.md section 10 (items (b), (a), (c), (d)). Library:
comp.v3_progress. Stored scores and proprioception only: no training, no rollout, no image, no inference, CPU only.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py   # unit tests first
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py --small # 100 resamples,
                                                       # anchors reported but not enforced -> $COMP_WORK/v3/progress_pg_impl/small/
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py         # full run
  locally: bash complementarity/tools/fetch_v3.sh progress

Order inside the full run: for every item the anchors (every ALL row of (b), the pooled reproduction and the M6
control of (a), the A rows of (c)) are computed and checked first; an item whose anchor fails stops with an error
before any of its new statistics is computed.

Outputs ($COMP_WORK/out/final_1223_v3/progress/): progress_matched.csv, progress_by_pair.csv.gz, b_donor_progress.csv,
b_donor_progress_by_quad.csv.gz, a_motion_row.csv, bounds.csv, progress_table.csv, checks.md, manifest.json
(unit_tests.json is written by v3_progress_tests.py into the same folder).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import data as CD, pairing as PG, pairs as CP, rq3_data as RD, v3, v3_peer as VP, v3_swap as VS  # noqa: E402
from comp import v3_progress as PR  # noqa: E402

EXACT = 1e-9
PV_TOL = 1e-12
LABEL = {"M4": "M4 (LSTM, A + P)", "M6": "M6 (LSTM, A + P + V0)", "M7": "M7 (LSTM, A + P + V0 + Vt)",
         "STAC": "STAC-Single", "SAFE": "SAFE-LSTM", "ACTPROBE": "ActProbe (full)",
         "MOTION": "motion score -m_path", "MOTIONL5": "motion score -m_last5"}
SRC = {"M4": "M4", "M6": "M6", "M7": "M7", "STAC": "stac_single", "SAFE": "safe_lstm", "ACTPROBE": "actprobe_full"}
SCORES_B = ("M4", "M6", "M7", "STAC", "SAFE", "ACTPROBE", "MOTION", "MOTIONL5")
MON6 = ("M4", "M6", "M7", "STAC", "SAFE", "ACTPROBE")
SCORES_C = ("M4", "M6", "M7", "STAC", "SAFE", "MOTION", "MOTIONL5")
A_NAME = {"M4": "M4", "M6": "M6", "M7": "M7", "STAC": "stac_single", "SAFE": "safe_lstm"}
DIFFS_B = (("M7mM4", "M7", "M4"), ("M7mM6", "M7", "M6"), ("M6mM4", "M6", "M4"))
V3DIR = "audit/results/final_1223_v3"
OUTREL = f"{V3DIR}/progress"
OFF = "complementarity/results/09_phase2_summary/official_table.csv"
AUROC_MAIN = "complementarity/results/03_rq3_novision/auroc_main.csv"
LABEL_TMP = "pg_impl"


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def taipei() -> str:
    return subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                          env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def repo() -> Path:
    return Path(os.environ["COMP_REPO"])


def official() -> pd.DataFrame:
    return pd.read_csv(repo() / OFF).drop_duplicates("id").set_index("id")


# ----------------------------------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, small: bool):
        self.small = small
        self.ep = v3.episodes()
        self.keys = self.ep.key.to_numpy().astype(str)
        self.d = RD.load_dataset()
        assert np.array_equal(self.d.keys.astype(str), self.keys), "dataset.npz order differs from comp.v3.episodes()"
        W = v3.boot_weights()
        self.W = {k: (v[:100] if small else v) for k, v in W.items()}
        self.motion, self.sigma, self.sigma_tab = {}, {}, {}
        for c in PR.CUTOFFS:
            ms = PR.path_stats(self.d, c)
            self.motion[c] = ms
            el = v3.eligible(c)
            sp, tp = PR.sigma_task_fold(ms["path"], self.ep.task.to_numpy(), self.ep.fold.to_numpy(), el)
            sl, tl = PR.sigma_task_fold(ms["last5"], self.ep.task.to_numpy(), self.ep.fold.to_numpy(), el)
            self.sigma[c] = dict(path=sp, last5=sl)
            tp.insert(0, "stat", "m_path")
            tl.insert(0, "stat", "m_last5")
            tp.insert(0, "c", c)
            tl.insert(0, "c", c)
            self.sigma_tab[c] = pd.concat([tp, tl], ignore_index=True)
        self._sc = {}

    def scores(self, name: str, c: int):
        """(S, N) scores in comp.v3 row order and the tie tolerance."""
        if (name, c) not in self._sc:
            if name in ("M4", "M6", "M7"):
                x, tol = v3.oof(name, c), v3.TOL
            elif name == "MOTION":
                x, tol = -self.motion[c]["path"][None, :], 0.0
            elif name == "MOTIONL5":
                x, tol = -self.motion[c]["last5"][None, :], 0.0
            else:
                det = SRC[name]
                ss = [None] if det in CD.DETERMINISTIC else list(CD.SEEDS)
                x = np.stack([np.array([d[k] for k in self.keys], float)
                              for d in (CD.score_at(det, c, s) for s in ss)])
                tol = CD.tie_tol(det)
            self._sc[(name, c)] = (np.asarray(x, float), float(tol))
        return self._sc[(name, c)]


def sigma_check(ctx: Ctx, c: int) -> dict:
    """Spec 10.3: sigma uses only scenes outside the test fold of the scene; checked scene by scene."""
    ep = ctx.ep
    el = v3.eligible(c)
    task, fold, g = ep.task.to_numpy().astype(str), ep.fold.to_numpy(), ep.g.to_numpy()
    n_checked = 0
    for stat in ("path", "last5"):
        m, sig = ctx.motion[c][stat], ctx.sigma[c][stat]
        for sc in np.unique(g):
            rows = np.flatnonzero(g == sc)
            t, f = task[rows[0]], fold[rows[0]]
            use = (task == t) & (fold != f) & el
            assert sc not in set(g[use].tolist()), "sigma uses the scene itself"
            assert not np.any(fold[use] == f), "sigma uses a scene of the same test fold"
            sd = float(np.std(m[use], ddof=1))
            assert np.all(sig[rows] == sd), "sigma differs from the direct recomputation"
            n_checked += 1
    return dict(c=c, scenes_checked_per_stat=n_checked // 2, ok=True,
                rule="for every scene: the runs used are of the same task, eligible at c, in E, and none is in the "
                     "scene's test fold (so the scene itself is excluded); sd recomputed and equal")


# ----------------------------------------------------------------------------------------------------------------
# (b)
def b_prepare(ctx: Ctx, c: int) -> dict:
    T = v3.pair_table(c).pairing("within")
    P = CP.build_pairs(c)
    assert np.array_equal(T.f_key.astype(str), P.f_key.astype(str)) and np.array_equal(T.s_key.astype(str),
                                                                                         P.s_key.astype(str))
    ms, sg = ctx.motion[c], ctx.sigma[c]
    gp = PR.gap(ms["path"], sg["path"], T.f_idx, T.s_idx)
    gl = PR.gap(ms["last5"], sg["last5"], T.f_idx, T.s_idx)
    sets, thr = PR.pair_sets(gp, gl)
    assert sets["NEAR"].sum() >= len(T) / 2, "NEAR has fewer than half of the pairs"
    vals = {}
    for s in SCORES_B:
        x, tol = ctx.scores(s, c)
        vals[s] = PG.pair_values_seeds(x, T, tol)
    return dict(T=T, P=P, gp=gp, gl=gl, sets=sets, thr=thr, vals=vals)


def b_anchors(ctx: Ctx, c: int, B: dict) -> pd.DataFrame:
    """Every ALL row against the stored value (point and bounds <= 1e-9; counts exact) and the pair values of
    STAC-Single, SAFE-LSTM, ActProbe against complementarity/results/00_foundation/pair_values_c{c}.csv (<= 1e-12)."""
    off = official()
    am = pd.read_csv(repo() / AUROC_MAIN)
    T, vals = B["T"], B["vals"]
    gi = T.gf
    X = B["sets"]["ALL"]
    rows = []
    ref = {"M4": ("official", f"A-{c}-wi-M4"), "M6": ("official", f"A-{c}-wi-M6"), "M7": ("official", f"A-{c}-wi-M7"),
           "STAC": ("official", f"G-stac-{c}"), "MOTION": ("official", f"E-{c}-path"),
           "MOTIONL5": ("official", f"E-{c}-last5"), "SAFE": ("auroc_main", "safe_lstm"),
           "ACTPROBE": ("auroc_main", "actprobe_full")}
    st = {}
    for s in SCORES_B:
        st[s] = PR.subset_stat(vals[s].mean(0), gi, X, ctx.W["init"])
        kind, rid = ref[s]
        if kind == "official":
            o = off.loc[rid]
            refv = (float(o.point), float(o.lo95), float(o.hi95))
            refn = (int(o.n_pairs), int(o.n_scenes), int(o.n_tasks))
            src, sel = OFF, f"id={rid}"
        else:
            o = am[(am.run == "reference") & (am.group == rid) & (am.c == c)]
            assert len(o) == 1
            o = o.iloc[0]
            refv = (float(o.point), float(o.init_lo), float(o.init_hi))
            refn = (int(o.n_pairs), int(o.n_cells), int(o.n_tasks))
            src, sel = AUROC_MAIN, f"run=reference; group={rid}; c={c}"
        mine = (st[s]["point"], st[s]["lo"], st[s]["hi"])
        for fld, a, b in zip(("point", "lo95", "hi95"), mine, refv):
            rows.append(dict(item="b", c=c, anchor=f"ALL {s}", field=fld, stored=b, recomputed=a,
                             abs_diff=abs(a - b), tol=EXACT, ok=abs(a - b) <= EXACT, source=src, selector=sel))
        for fld, a, b in zip(("n_pairs", "n_scenes", "n_tasks"), (T.n_pairs, T.n_scenes, T.n_tasks), refn):
            rows.append(dict(item="b", c=c, anchor=f"ALL {s}", field=fld, stored=b, recomputed=a, abs_diff=abs(a - b),
                             tol=0, ok=a == b, source=src, selector=sel))
    for nm, a, b in DIFFS_B:
        dd = PR.diff_stat(st[a], st[b])
        rid = f"A-{c}-wi-{nm}"
        o = off.loc[rid]
        for fld, x, y in zip(("point", "lo95", "hi95"), (dd["point"], dd["lo"], dd["hi"]),
                             (float(o.point), float(o.lo95), float(o.hi95))):
            rows.append(dict(item="b", c=c, anchor=f"ALL {a} - {b}", field=fld, stored=y, recomputed=x,
                             abs_diff=abs(x - y), tol=EXACT, ok=abs(x - y) <= EXACT, source=OFF, selector=f"id={rid}"))
    # identity with comp.pairs.bootstrap_distribution on ALL
    for s in ("M7", "STAC"):
        ref_bt = CP.bootstrap_distribution(vals[s].mean(0), B["P"], "init")
        mx = float(np.nanmax(np.abs(ref_bt[:len(st[s]["dist"])] - st[s]["dist"]))) if not ctx.small else float(
            np.nanmax(np.abs(ref_bt[:100] - st[s]["dist"])))
        rows.append(dict(item="b", c=c, anchor=f"ALL {s}: subset_dist == comp.pairs.bootstrap_distribution",
                         field="max abs over resamples", stored=0.0, recomputed=mx, abs_diff=mx, tol=1e-12,
                         ok=mx <= 1e-12, source="comp.pairs", selector="bootstrap_distribution(values, pairs, 'init')"))
    # pair values against the foundation table
    pv = pd.read_csv(repo() / f"complementarity/results/00_foundation/pair_values_c{c}.csv")
    ids = [CP.pair_id(f, s) for f, s in zip(T.f_key, T.s_key)]
    same_order = bool(pv.pair_id.tolist() == ids)
    rows.append(dict(item="b", c=c, anchor="pair order = pair_values_c{c}.csv pair_id".format(c=c), field="equal",
                     stored=1, recomputed=int(same_order), abs_diff=0 if same_order else 1, tol=0, ok=same_order,
                     source=f"complementarity/results/00_foundation/pair_values_c{c}.csv", selector="pair_id"))
    for s, col in (("STAC", "stac_single"), ("SAFE", "safe_lstm"), ("ACTPROBE", "actprobe_full")):
        if s == "STAC":
            pairs = [(col, vals[s][0])]
        else:
            pairs = [(f"{col}__seed{k}", vals[s][k]) for k in range(3)] + [(f"{col}__mean", vals[s].mean(0))]
        for cn, mine in pairs:
            mx = float(np.max(np.abs(pv[cn].to_numpy(float) - mine)))
            rows.append(dict(item="b", c=c, anchor=f"pair values {s}", field=cn, stored=0.0, recomputed=mx,
                             abs_diff=mx, tol=PV_TOL, ok=mx <= PV_TOL,
                             source=f"complementarity/results/00_foundation/pair_values_c{c}.csv", selector=f"column={cn}"))
    B["all_stats"] = st
    return pd.DataFrame(rows)


def b_stats(ctx: Ctx, c: int, B: dict) -> tuple:
    T, vals, sets = B["T"], B["vals"], B["sets"]
    gi = T.gf
    rows, st = [], {}
    cnt = {}
    for k, X in sets.items():
        sub = T.subset(X)
        cnt[k] = (sub.n_pairs, sub.n_scenes, sub.n_tasks)
    thr_of = {"NEAR": B["thr"]["median_g_path"], "FAR": B["thr"]["median_g_path"],
              "NEAR3": B["thr"]["quantile13_g_path"], "NEARL5": B["thr"]["median_g_last5"], "ALL": np.nan}
    for s in SCORES_B:
        v = vals[s].mean(0)
        for k, X in sets.items():
            st[(s, k)] = r = PR.subset_stat(v, gi, X, ctx.W["init"])
            rows.append(dict(c=c, row_type="auroc", score=s, score_label=LABEL[s], set=k, set_label=PR.SET_LABEL[k],
                             quantity="AUROC", value=r["point"], lo95=r["lo"], hi95=r["hi"],
                             value_pts=100 * r["point"], lo95_pts=100 * r["lo"], hi95_pts=100 * r["hi"],
                             n_drop=r["n_drop"], pairs=cnt[k][0], scenes=cnt[k][1], tasks=cnt[k][2],
                             threshold=thr_of[k], reading=PR.word_level(r["lo"], r["hi"]), task=""))
        r = st[(s, "NEARmALL")] = PR.diff_stat(st[(s, "NEAR")], st[(s, "ALL")])
        rows.append(dict(c=c, row_type="near_minus_all", score=s, score_label=LABEL[s], set="NEAR - ALL",
                         set_label="NEAR minus ALL, per resample on the same weights", quantity="AUROC(NEAR) - AUROC(ALL)",
                         value=r["point"], lo95=r["lo"], hi95=r["hi"], value_pts=100 * r["point"],
                         lo95_pts=100 * r["lo"], hi95_pts=100 * r["hi"], n_drop=r["n_drop"], pairs=cnt["NEAR"][0],
                         scenes=cnt["NEAR"][1], tasks=cnt["NEAR"][2], threshold=np.nan,
                         reading=PR.word_diff(r["lo"], r["hi"]), task=""))
    for k in ("ALL", "NEAR"):
        for nm, a, b in DIFFS_B:
            r = st[(nm, k)] = PR.diff_stat(st[(a, k)], st[(b, k)])
            rows.append(dict(c=c, row_type="monitor_difference", score=nm, score_label=f"{a} - {b}", set=k,
                             set_label=PR.SET_LABEL[k], quantity=f"AUROC({a}) - AUROC({b})", value=r["point"],
                             lo95=r["lo"], hi95=r["hi"], value_pts=100 * r["point"], lo95_pts=100 * r["lo"],
                             hi95_pts=100 * r["hi"], n_drop=r["n_drop"], pairs=cnt[k][0], scenes=cnt[k][1],
                             tasks=cnt[k][2], threshold=thr_of[k], reading=PR.word_diff(r["lo"], r["hi"]), task=""))
    tk = T.task.astype(str)
    for k, X in sets.items():
        for t in sorted(set(tk.tolist())):
            m = X & (tk == t)
            rows.append(dict(c=c, row_type="task_count", score="", score_label="", set=k, set_label=PR.SET_LABEL[k],
                             quantity="pairs and scenes of the task in the set", value=np.nan, lo95=np.nan,
                             hi95=np.nan, value_pts=np.nan, lo95_pts=np.nan, hi95_pts=np.nan, n_drop=np.nan,
                             pairs=int(m.sum()), scenes=len(set(T.gf[m].tolist())), tasks=1 if m.any() else 0,
                             threshold=thr_of[k], reading="", task=t))
    return pd.DataFrame(rows), st, cnt


def b_by_pair(ctx: Ctx, c: int, B: dict) -> pd.DataFrame:
    T = B["T"]
    ms, sg = ctx.motion[c], ctx.sigma[c]
    d = pd.DataFrame(dict(c=c, pair=np.arange(len(T)), f_row=T.f_idx, s_row=T.s_idx, f_key=T.f_key.astype(str),
                          s_key=T.s_key.astype(str), task=T.task.astype(str), scene=T.gf, fold=T.fold.astype(int),
                          m_path_F=ms["path"][T.f_idx], m_path_S=ms["path"][T.s_idx], sigma_path=sg["path"][T.f_idx],
                          g_path=B["gp"], m_last5_F=ms["last5"][T.f_idx], m_last5_S=ms["last5"][T.s_idx],
                          sigma_last5=sg["last5"][T.f_idx], g_last5=B["gl"]))
    for k in ("NEAR", "FAR", "NEAR3", "NEARL5"):
        d[f"in_{k}"] = B["sets"][k].astype(int)
    for s in SCORES_B:
        d[f"v_{s}"] = B["vals"][s].mean(0)
    return d


def b_readings(st25: dict, st13: dict) -> dict:
    """Ordered steps 0-7 of spec 10.3, applied mechanically at c = 25 (c = 13 only listed)."""
    out = dict(cutoff=25, steps={})
    mo = st25[("MOTION", "NEAR")]
    s0 = bool(mo["lo"] > 0.5)
    out["step0"] = dict(applies=s0, evidence=f"-m_path on NEAR: {mo['point']:.4f} [{mo['lo']:.4f}, {mo['hi']:.4f}]",
                        sentence=("all NEAR sentences carry the note 'NEAR does not fully remove the discriminating "
                                  "power of motion' and say only 'pairs with a smaller motion gap'") if s0 else
                        "not triggered")
    per = {}
    for s in MON6:
        r = st25[(s, "NEAR")]
        cls = PR.step_class(r["lo"], r["hi"])
        d = st25[(s, "NEARmALL")]
        cls3 = PR.step_class(st25[(s, "NEAR3")]["lo"], st25[(s, "NEAR3")]["hi"])
        clsl5 = PR.step_class(st25[(s, "NEARL5")]["lo"], st25[(s, "NEARL5")]["hi"])
        per[s] = dict(step=cls, near=[r["point"], r["lo"], r["hi"]], all=[st25[(s, "ALL")]["point"],
                                                                          st25[(s, "ALL")]["lo"],
                                                                          st25[(s, "ALL")]["hi"]],
                      near_minus_all=[d["point"], d["lo"], d["hi"]], step4=bool(d["hi"] < 0),
                      class_near3=cls3, class_nearl5=clsl5, step7=bool(len({cls, cls3, clsl5}) > 1),
                      c13_class_near=PR.step_class(st13[(s, "NEAR")]["lo"], st13[(s, "NEAR")]["hi"]))
    out["monitors"] = per
    out["step5"] = bool(all(per[s]["step"] == 3 for s in MON6))
    out["step6"] = {nm: dict(value=[st25[(nm, "NEAR")]["point"], st25[(nm, "NEAR")]["lo"], st25[(nm, "NEAR")]["hi"]],
                             word=PR.word_diff(st25[(nm, "NEAR")]["lo"], st25[(nm, "NEAR")]["hi"]))
                    for nm, _, _ in DIFFS_B}
    return out


# ----------------------------------------------------------------------------------------------------------------
# (a)
def a_item(ctx: Ctx) -> tuple:
    rp = repo()
    sc = pd.read_csv(rp / V3DIR / "B/swap_scores.csv.gz")
    ei = pd.read_csv(rp / V3DIR / "B/episode_index.csv")
    assert np.array_equal(ei.key.astype(str).to_numpy(), ctx.keys) and np.array_equal(ei.row.to_numpy(),
                                                                                        np.arange(len(ctx.keys)))
    sbp = pd.read_csv(rp / V3DIR / "B/swap_by_pair.csv")
    ct = pd.read_csv(rp / V3DIR / "B/contrasts.csv")
    cov = pd.read_csv(rp / V3DIR / "B/coverage.csv")
    fail = ctx.ep.fail.to_numpy()
    task = ctx.ep.task.to_numpy().astype(str)
    anchors, quad_frames, bins_rows, info = [], [], [], {}
    for c in PR.CUTOFFS:
        pop = VS.population(c)
        T, runs = pop["T"], pop["runs"]
        mats = {}
        for mon in ("M7", "M6"):
            s = sc[(sc.cutoff == c) & (sc.monitor == mon)][["seed", "receiver", "donor", "score"]]
            mats[mon] = VS.scene_matrices(s, runs, 3)
        Q = {}
        for mon in ("M7", "M6"):
            parts = []
            for g in np.unique(T.gf):
                g = int(g)
                sel = np.flatnonzero(T.gf == g)
                pos = {int(r): p for p, r in enumerate(runs[g].tolist())}
                pl = [(pos[int(a)], pos[int(b)]) for a, b in zip(T.f_idx[sel], T.s_idx[sel])]
                q = PR.scene_quads(mats[mon][g], fail[runs[g]], pl, v3.TOL)
                rr = runs[g]
                parts.append(pd.DataFrame(dict(
                    c=c, monitor=mon, pair=sel[q["pair"]], F=rr[q["f"]], S=rr[q["s"]], Fp=rr[q["fp"]], Sp=rr[q["sp"]],
                    scene=g, task=task[rr[q["f"]]],
                    matched_s0=q["matched"][0], matched_s1=q["matched"][1], matched_s2=q["matched"][2],
                    reversed_s0=q["reversed"][0], reversed_s1=q["reversed"][1], reversed_s2=q["reversed"][2])))
            df = pd.concat(parts, ignore_index=True)
            df["matched"] = df[["matched_s0", "matched_s1", "matched_s2"]].mean(1)
            df["reversed"] = df[["reversed_s0", "reversed_s1", "reversed_s2"]].mean(1)
            df["d_q"] = ((df.matched_s0 - df.reversed_s0) + (df.matched_s1 - df.reversed_s1) +
                         (df.matched_s2 - df.reversed_s2)) / 3.0
            Q[mon] = df
        q7 = Q["M7"]
        # ---- anchors before any bin is formed
        n_quads = len(q7)
        exp_q = int(cov[(cov.cutoff == c) & (cov.task == "ALL")].quads_B.iloc[0])
        anchors.append(dict(item="a", c=c, anchor="number of four-run combinations = B/coverage.csv quads_B (task ALL)",
                            field="count", stored=exp_q, recomputed=n_quads, abs_diff=abs(n_quads - exp_q), tol=0,
                            ok=n_quads == exp_q, source=f"{V3DIR}/B/coverage.csv", selector=f"cutoff={c}; task=ALL; column=quads_B"))
        per_pair = q7.groupby("pair")[["matched", "reversed", "d_q"]].mean().sort_index()
        assert np.array_equal(per_pair.index.to_numpy(), np.arange(T.n_pairs))
        bp = sbp[sbp.cutoff == c].reset_index(drop=True)
        assert len(bp) == T.n_pairs and np.array_equal(bp.F.to_numpy(), T.f_idx) and np.array_equal(bp.S.to_numpy(),
                                                                                                       T.s_idx)
        for col in ("matched", "reversed"):
            mx = float(np.max(np.abs(per_pair[col].to_numpy() - bp[col].to_numpy())))
            anchors.append(dict(item="a", c=c, anchor=f"per-pair {col} = B/swap_by_pair.csv", field=f"max abs ({len(bp)} pairs)",
                                stored=0.0, recomputed=mx, abs_diff=mx, tol=EXACT, ok=mx <= EXACT,
                                source=f"{V3DIR}/B/swap_by_pair.csv", selector=f"cutoff={c}; column={col}"))
        Dp = float(per_pair.d_q.mean())
        ref = ct[(ct.cutoff == c) & (ct.monitor == "M7") & (ct.population == "B") &
                 (ct.quantity == "delta_donor_outcome")]
        assert len(ref) == 1
        refD = float(ref.value.iloc[0])
        anchors.append(dict(item="a", c=c, anchor="pooled D (M7) = B/contrasts.csv", field="point", stored=refD,
                            recomputed=Dp, abs_diff=abs(Dp - refD), tol=EXACT, ok=abs(Dp - refD) <= EXACT,
                            source=f"{V3DIR}/B/contrasts.csv",
                            selector=f"cutoff={c}; monitor=M7; population=B; quantity=delta_donor_outcome"))
        # ---- gap and bins (label-free; the same bins for M7 and M6)
        m, sg = ctx.motion[c]["path"], ctx.sigma[c]["path"]
        for mon in ("M7", "M6"):
            df = Q[mon]
            df["g_q"] = PR.gap(m, sg, df.Fp.to_numpy(), df.Sp.to_numpy())
            df["signed_q"] = (m[df.Sp.to_numpy()] - m[df.Fp.to_numpy()]) / sg[df.Fp.to_numpy()]
        assert np.array_equal(Q["M7"].g_q.to_numpy(), Q["M6"].g_q.to_numpy())
        b, q1, q2 = PR.tertile_bins(Q["M7"].g_q.to_numpy())
        for mon in ("M7", "M6"):
            Q[mon]["bin"] = b
        # M6 control first: D exactly 0 in every bin (and pooled)
        m6max = 0.0
        for k in (1, 2, 3):
            v, _ = PR.two_level_mean(Q["M6"].pair.to_numpy(), Q["M6"].d_q.to_numpy(), b == k)
            m6max = max(m6max, abs(v))
        v6, _ = PR.two_level_mean(Q["M6"].pair.to_numpy(), Q["M6"].d_q.to_numpy(), np.ones(len(b), bool))
        m6max = max(m6max, abs(v6))
        anchors.append(dict(item="a", c=c, anchor="M6 control: D in T1, T2, T3 and pooled", field="max abs D",
                            stored=0.0, recomputed=m6max, abs_diff=m6max, tol=0.0, ok=m6max == 0.0,
                            source="b_donor_progress.csv", selector=f"c={c}; monitor=M6"))
        bad = [a for a in anchors if a["c"] == c and not a["ok"]]
        if bad and not ctx.small:
            raise SystemExit(f"(a) anchor failed at c={c}: {bad}; stop (a) (spec 10.4)")
        for mon in ("M7", "M6"):
            df = Q[mon]
            for k, lab in ((1, "T1"), (2, "T2"), (3, "T3"), (0, "ALL")):
                sel = np.ones(len(df), bool) if k == 0 else (df.bin.to_numpy() == k)
                D, npair = PR.two_level_mean(df.pair.to_numpy(), df.d_q.to_numpy(), sel)
                mg, _ = PR.two_level_mean(df.pair.to_numpy(), df.g_q.to_numpy(), sel)
                msg, _ = PR.two_level_mean(df.pair.to_numpy(), df.signed_q.to_numpy(), sel)
                Mt, _ = PR.two_level_mean(df.pair.to_numpy(), df.matched.to_numpy(), sel)
                Rv, _ = PR.two_level_mean(df.pair.to_numpy(), df.reversed.to_numpy(), sel)
                gsel = df.g_q.to_numpy()[sel]
                bins_rows.append(dict(c=c, monitor=mon, bin=lab, D=D, D_pts=100 * D, matched=Mt, reversed=Rv,
                                      mean_g=mg, mean_signed=msg, n_quads=int(sel.sum()), n_pairs=npair,
                                      n_scenes=int(df.scene[sel].nunique()), n_tasks=int(df.task[sel].nunique()),
                                      q1=q1, q2=q2, g_min=float(gsel.min()), g_max=float(gsel.max()),
                                      note="point estimates only (spec 10.4 step 4); M6 = wiring control" if mon == "M6"
                                      else "point estimates only (spec 10.4 step 4)"))
            quad_frames.append(df)
        info[c] = dict(q1=q1, q2=q2, n_quads=n_quads, n_pairs=T.n_pairs)
    return pd.DataFrame(bins_rows), pd.concat(quad_frames, ignore_index=True), pd.DataFrame(anchors), info


def a_reading(bins: pd.DataFrame) -> dict:
    """Ordered rows 1-4 of spec 10.4 at c = 25, first match wins."""
    r = bins[(bins.c == 25) & (bins.monitor == "M7") & bins.bin.isin(["T1", "T2", "T3"])].set_index("bin")
    D = [float(r.loc[k, "D"]) for k in ("T1", "T2", "T3")]
    sc = [int(r.loc[k, "n_scenes"]) for k in ("T1", "T2", "T3")]
    if min(sc) < 20:
        row, sent = 1, "only the counts and the three values are listed; no reading"
    elif max(D) - min(D) <= 0.05:
        row, sent = 2, ("no variation of D with the donors' motion gap was seen (no interval, description only)")
    elif D[0] < D[1] < D[2] and D[2] > 0 and D[0] <= D[2] / 2:
        row, sent = 3, ("D is larger in the combinations whose two donor runs differ more in motion. This agrees with "
                        "both 'progress difference in the frames' and 'outcome cues in the frames'; the binning cannot "
                        "separate the two")
    else:
        row, sent = 4, "the three values and their direction are listed; no reading"
    if D[0] < D[1] < D[2]:
        direction = "increasing"
    elif D[0] > D[1] > D[2]:
        direction = "decreasing"
    else:
        direction = "not monotone"
    return dict(cutoff=25, row=row, sentence=sent, D=D, scenes=sc, range=max(D) - min(D), direction=direction)


# ----------------------------------------------------------------------------------------------------------------
# (c)
def c_item(ctx: Ctx) -> tuple:
    act = pd.read_csv(repo() / V3DIR / "A/contrasts.csv")
    rows, anchors, E_all = [], [], {}
    ep = ctx.ep
    for c in PR.CUTOFFS:
        TA, df, ds = v3.cross_pairs_A(c)
        members = VP.scene_members(ep.g.to_numpy(), v3.eligible(c), v3.N_SCENES)
        V = {}
        for s in SCORES_C:
            x, tol = ctx.scores(s, c)
            pv = VP.peer_values(x, TA.f_idx, TA.s_idx, TA.gf, TA.gs, members, tol)
            assert np.array_equal(pv["n_f"], df) and np.array_equal(pv["n_s"], ds)
            V[f"Own({s})"], V[f"Peer({s})"], V[f"PeerIncl({s})"] = pv["own"], pv["peer"], pv["peer_incl"]
        E = VP.estimate_many(V, TA, {"init": ctx.W["init"]}, None, ("init",))
        for s in SCORES_C:
            E[f"R({s})"] = E[f"Own({s})"] - E[f"Peer({s})"]
        # anchors first
        for s in ("M4", "M6", "M7", "STAC", "SAFE"):
            for q in ("Own", "Peer", "PeerIncl", "R"):
                qa = f"{q}({A_NAME[s]})"
                r = act[(act.c.astype(str) == str(c)) & (act.population == "main") & (act.quantity == qa)]
                assert len(r) == 1, (c, qa, len(r))
                r = r.iloc[0]
                e = E[f"{q}({s})"]
                lo, hi = e.ci("init", 0.95)
                for fld, a, b in (("point", e.point, float(r.value)), ("lo95", lo, float(r.lo95)),
                                  ("hi95", hi, float(r.hi95))):
                    anchors.append(dict(item="c", c=c, anchor=qa, field=fld, stored=b, recomputed=a, abs_diff=abs(a - b),
                                        tol=EXACT, ok=abs(a - b) <= EXACT, source=f"{V3DIR}/A/contrasts.csv",
                                        selector=f"c={c}; population=main; quantity={qa}",
                                        required=(s in ("M4", "STAC")) or qa == "R(M7)"))
                for fld, a, b in (("pairs", e.n_pairs, int(float(r.pairs))), ("scenes", e.n_scenes, int(float(r.scenes))),
                                  ("tasks", e.n_tasks, int(float(r.tasks)))):
                    anchors.append(dict(item="c", c=c, anchor=qa, field=fld, stored=b, recomputed=a, abs_diff=abs(a - b),
                                        tol=0, ok=a == b, source=f"{V3DIR}/A/contrasts.csv",
                                        selector=f"c={c}; population=main; quantity={qa}",
                                        required=(s in ("M4", "STAC")) or qa == "R(M7)"))
        bad = [a for a in anchors if a["c"] == c and not a["ok"]]
        if bad and not ctx.small:
            raise SystemExit(f"(c) anchor failed at c={c}: {bad[:3]}; stop (c) (spec 10.5)")
        for ref in ("MOTION", "MOTIONL5"):
            for m in ("M4", "M7"):
                E[f"R({m}) - R({ref})"] = E[f"R({m})"] - E[f"R({ref})"]
        for k, e in E.items():
            lo, hi = e.ci("init", 0.95)
            nd = int((~np.isfinite(e.dist["init"])).sum())
            lvl = not (k.startswith("R(") or " - " in k)
            rows.append(dict(c=c, quantity=k, value=e.point, lo95=lo, hi95=hi, value_pts=100 * e.point,
                             lo95_pts=100 * lo, hi95_pts=100 * hi, n_drop=nd, pairs=e.n_pairs, scenes=e.n_scenes,
                             tasks=e.n_tasks, reading=PR.word_level(lo, hi) if lvl else PR.word_diff(lo, hi),
                             score_kind=("motion (tolerance 0)" if "MOTION" in k and " - " not in k else
                                         "difference" if " - " in k else "stored score (as analysis A)")))
        E_all[c] = E
    return pd.DataFrame(rows), pd.DataFrame(anchors), E_all


# ----------------------------------------------------------------------------------------------------------------
# progress_table
COLS = ["id", "block", "quantity", "unit", "policy", "monitors", "inputs", "cutoff_calls", "cutoff_env_steps",
        "pairing_or_population", "scoring", "fold_use", "n_pairs", "n_scenes", "n_tasks", "value", "lo95", "hi95",
        "value_pts", "lo_pts", "hi_pts", "interval", "status", "reading", "source_file", "source_selector", "note"]
UNIT = {"level": "AUROC (0-1)", "diff": "difference in AUROC (0-1)", "count": "count", "dist": "standardised distance",
        "distdiff": "difference in standardised distance", "check": "absolute difference"}
SMOL = "SmolVLA (LIBERO-10)"
RM = "running max over calls 0..c-1"
RM_MOTION = "motion score -m over calls 0..c-1 (no running max needed; tie tolerance 0)"
OOF = ("test-fold scores only (each episode scored by the model whose test fold contains its scene); mean of 3 "
       "training seeds; motion score: no training")
INT_B = ("95% percentile bootstrap, 2,000 resamples (seed 20261118): whole scenes resampled within task; subset "
         "statistic with membership fixed on the original sample; resamples with zero subset weight dropped")
INT_A = ("95% percentile bootstrap, 2,000 resamples (seed 20261118): whole scenes resampled within task; cross-scene "
         "pair weight = product of the two scenes' counts; shared by all A quantities")
NONE = "none (point estimate)"
POP_B = "same-scene pairs of comp.pairs.build_pairs(c)"
POP_BQ = "four-run combinations of analysis B (scenes with >= 2 eligible failures and >= 2 eligible successes)"
POP_A = ("population A: failure i x success j, same task, same test fold, different initial states, both eligible, "
         "each initial state >= 2 eligible runs")


class PTable:
    def __init__(self):
        self.rows = []
        self.ids = set()

    def add(self, id, block, quantity, kind, value, lo=None, hi=None, n=(None, None, None), base=None,
            source_file="", selector="", note="", status=PR.STATUS, reading=None, interval=None):
        assert id.startswith("PG-") and id not in self.ids, id
        self.ids.add(id)
        auroc = kind in ("level", "diff")

        def p(x):
            return "" if x is None or not auroc else round(100 * float(x), 1)
        if reading is None:
            if lo is None:
                reading = "point estimate only"
            elif kind == "level":
                reading = PR.word_level(lo, hi)
            else:
                reading = PR.word_diff(lo, hi)
        if interval is None:
            interval = "" if kind == "count" else (NONE if lo is None else (base or {}).get("interval", ""))
        r = dict(base or {})
        r.update(id=id, block=block, quantity=quantity, unit=UNIT[kind], n_pairs=n[0], n_scenes=n[1], n_tasks=n[2],
                 value=value, lo95=lo, hi95=hi, value_pts=p(value), lo_pts=p(lo), hi_pts=p(hi), interval=interval,
                 status=status, reading=reading, source_file=source_file, source_selector=selector, note=note)
        self.rows.append(r)

    def write(self, path: Path):
        def s(x):
            if x is None:
                return ""
            if isinstance(x, (bool, np.bool_)):
                return str(bool(x))
            if isinstance(x, (int, np.integer)):
                return str(int(x))
            if isinstance(x, (float, np.floating)):
                if not np.isfinite(x):
                    return ""
                return repr(float(x))
            return str(x)
        with open(path, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLS)
            for r in self.rows:
                w.writerow([s(r.get(c, "")) for c in COLS])


def build_table(pm: pd.DataFrame, bins: pd.DataFrame, cm: pd.DataFrame, bounds: list) -> PTable:
    T = PTable()
    PM = f"{OUTREL}/progress_matched.csv"
    for c in PR.CUTOFFS:
        base = dict(policy=SMOL, cutoff_calls=c, cutoff_env_steps=10 * c, pairing_or_population=POP_B, fold_use=OOF,
                    interval=INT_B)
        sub = pm[(pm.c == c)]
        for st in PR.SETS:
            r = sub[(sub.row_type == "auroc") & (sub.score == "M7") & (sub.set == st)].iloc[0]
            for fld, nm in (("pairs", "NPAIRS"), ("scenes", "NSCENES"), ("tasks", "NTASKS")):
                T.add(f"PG-b-c{c}-{st}-{nm}", "PG-b (progress-matched pairs)", f"{fld} in set {st} ({PR.SET_LABEL[st]})",
                      "count", int(r[fld]), base=dict(base, monitors="all scores", inputs="n/a", scoring="n/a"),
                      source_file=PM, selector=f"c={c}; row_type=auroc; score=M7; set={st}; column={fld}",
                      note="the same for every score (no score lacks a pair)")
        for s in SCORES_B:
            b2 = dict(base, monitors=LABEL[s], inputs=LABEL[s], scoring=RM_MOTION if "MOTION" in s else RM)
            for st in PR.SETS:
                r = sub[(sub.row_type == "auroc") & (sub.score == s) & (sub.set == st)].iloc[0]
                T.add(f"PG-b-c{c}-{s}-{st}", "PG-b (progress-matched pairs)",
                      f"same-scene AUROC of {LABEL[s]} on {PR.SET_LABEL[st]}", "level", float(r.value), float(r.lo95),
                      float(r.hi95), (int(r.pairs), int(r.scenes), int(r.tasks)), b2, PM,
                      f"c={c}; row_type=auroc; score={s}; set={st}", note=f"dropped resamples: {int(r.n_drop)}")
            r = sub[(sub.row_type == "near_minus_all") & (sub.score == s)].iloc[0]
            T.add(f"PG-b-c{c}-{s}-NEARmALL", "PG-b (progress-matched pairs)",
                  f"AUROC on NEAR minus AUROC on ALL, {LABEL[s]} (per resample, same weights)", "diff", float(r.value),
                  float(r.lo95), float(r.hi95), (int(r.pairs), int(r.scenes), int(r.tasks)), b2, PM,
                  f"c={c}; row_type=near_minus_all; score={s}",
                  note=f"counts are those of NEAR; dropped resamples: {int(r.n_drop)}")
        for st in ("ALL", "NEAR"):
            for nm, a, b in DIFFS_B:
                r = sub[(sub.row_type == "monitor_difference") & (sub.score == nm) & (sub.set == st)].iloc[0]
                T.add(f"PG-b-c{c}-{st}-{nm}", "PG-b (progress-matched pairs)",
                      f"{a} - {b} same-scene AUROC on {PR.SET_LABEL[st]}", "diff", float(r.value), float(r.lo95),
                      float(r.hi95), (int(r.pairs), int(r.scenes), int(r.tasks)),
                      dict(base, monitors=f"{LABEL[a]} minus {LABEL[b]}", inputs=f"{a} minus {b}", scoring=RM), PM,
                      f"c={c}; row_type=monitor_difference; score={nm}; set={st}",
                      note=("ALL reproduces the official within-scene difference" if st == "ALL" else
                            "post-hoc subset; not a predictive gain of images") + f"; dropped resamples: {int(r.n_drop)}")
    BD = f"{OUTREL}/b_donor_progress.csv"
    for c in PR.CUTOFFS:
        base = dict(policy=SMOL, cutoff_calls=c, cutoff_env_steps=10 * c, pairing_or_population=POP_BQ,
                    monitors="M7 (LSTM, A + P + V0 + Vt), frozen phase-1 checkpoints",
                    inputs="Vt of calls 1..c-1 from a donor run of the same scene (stored B scores)", scoring=RM,
                    fold_use="test-fold checkpoint of the receiver (stored B scores); mean of 3 training seeds")
        for lab in ("T1", "T2", "T3", "ALL"):
            r = bins[(bins.c == c) & (bins.monitor == "M7") & (bins.bin == lab)].iloc[0]
            n = (int(r.n_pairs), int(r.n_scenes), int(r.n_tasks))
            what = "all combinations (pooled; reproduces B)" if lab == "ALL" else f"donor-gap bin {lab}"
            T.add(f"PG-a-c{c}-{lab}-D", "PG-a (donor-progress bins of B)",
                  f"D = Matched - Reversed (M7), {what}; mean over pairs of the mean over the pair's combinations",
                  "diff", float(r.D), n=n, base=base, source_file=BD, selector=f"c={c}; monitor=M7; bin={lab}; column=D",
                  note="point estimate only (spec 10.4)")
            for col, nm, kind, q in (("mean_g", "MEANG", "dist", "mean donor gap g = |m(F') - m(S')| / sigma"),
                                     ("mean_signed", "MEANSIGNED", "distdiff",
                                      "mean signed donor gap (m(S') - m(F')) / sigma")):
                T.add(f"PG-a-c{c}-{lab}-{nm}", "PG-a (donor-progress bins of B)", f"{q}, {what} (two-level mean)", kind,
                      float(r[col]), n=n, base=base, source_file=BD, selector=f"c={c}; monitor=M7; bin={lab}; column={col}")
            for col, nm in (("n_quads", "NQUADS"), ("n_pairs", "NPAIRS"), ("n_scenes", "NSCENES"), ("n_tasks", "NTASKS")):
                T.add(f"PG-a-c{c}-{lab}-{nm}", "PG-a (donor-progress bins of B)", f"{col.replace('n_', '')} in {what}",
                      "count", int(r[col]), base=base, source_file=BD, selector=f"c={c}; monitor=M7; bin={lab}; column={col}")
        m6 = bins[(bins.c == c) & (bins.monitor == "M6")]
        T.add(f"PG-a-c{c}-M6-MAXABSD", "PG-a (donor-progress bins of B)",
              "M6 wiring control: largest |D| over T1, T2, T3 and pooled (must be exactly 0)", "check",
              float(np.abs(m6.D.to_numpy()).max()), base=dict(base, monitors="M6 (LSTM, A + P + V0)"), source_file=BD,
              selector=f"c={c}; monitor=M6; bin=T1,T2,T3,ALL (four rows); column=D; value = max of |D| over the four rows",
              reading="point estimate only")
    AM = f"{OUTREL}/a_motion_row.csv"
    for c in PR.CUTOFFS:
        base = dict(policy=SMOL, cutoff_calls=c, cutoff_env_steps=10 * c, pairing_or_population=POP_A, fold_use=OOF,
                    interval=INT_A)
        sub = cm[cm.c == c]
        r0 = sub.iloc[0]
        for fld, nm in (("pairs", "NPAIRS"), ("scenes", "NSCENES"), ("tasks", "NTASKS")):
            T.add(f"PG-c-c{c}-{nm}", "PG-c (motion-score row of A)", f"{fld} of population A", "count", int(r0[fld]),
                  base=dict(base, monitors="all", inputs="n/a", scoring="n/a"), source_file=AM,
                  selector=f"c={c}; quantity={r0.quantity}; column={fld}")
        for s in SCORES_C:
            b2 = dict(base, monitors=LABEL[s], inputs=LABEL[s], scoring=RM_MOTION if "MOTION" in s else RM)
            for q, nm in (("Own", "OWN"), ("Peer", "PEER"), ("PeerIncl", "PEERINCL"), ("R", "R")):
                r = sub[sub.quantity == f"{q}({s})"].iloc[0]
                T.add(f"PG-c-c{c}-{nm}-{s}", "PG-c (motion-score row of A)",
                      f"{q} of {LABEL[s]}" + (" (R = Own - Peer)" if q == "R" else ""),
                      "diff" if q == "R" else "level", float(r.value), float(r.lo95), float(r.hi95),
                      (int(r.pairs), int(r.scenes), int(r.tasks)), b2, AM, f"c={c}; quantity={q}({s})",
                      note=("recomputed; equals A/contrasts.csv population main" if "MOTION" not in s else
                            "new row (spec 10.5)"))
        for ref in ("MOTION", "MOTIONL5"):
            for m in ("M4", "M7"):
                q = f"R({m}) - R({ref})"
                r = sub[sub.quantity == q].iloc[0]
                T.add(f"PG-c-c{c}-R{m}mR{ref}", "PG-c (motion-score row of A)",
                      f"R({m}) - R({LABEL[ref]}) on the same resamples", "diff", float(r.value), float(r.lo95),
                      float(r.hi95), (int(r.pairs), int(r.scenes), int(r.tasks)),
                      dict(base, monitors=f"{LABEL[m]} minus {LABEL[ref]}", inputs="n/a",
                           scoring=f"{m}: {RM}; {LABEL[ref]}: {RM_MOTION}"), AM,
                      f"c={c}; quantity={q}", note="not a contrast of A; K = R(M7) - R(M4) stays the only main contrast")
    BO = f"{OUTREL}/bounds.csv"
    for b in bounds:
        cid = b["source_id"]
        st = f"{PR.STATUS}; source status: {b['source_status']}"
        base = dict(policy=b["policy"], monitors=b["monitor_or_score"], inputs=b["monitor_or_score"],
                    cutoff_calls=b["cutoff_calls"], cutoff_env_steps=10 * b["cutoff_calls"],
                    pairing_or_population=b["pairing"], scoring=RM,
                    fold_use="test-fold scores only (official table)", interval=b["source_interval"])
        n = (b["n_pairs"], b["n_scenes"], b["n_tasks"])
        inc = "included" if b["included"] else f"excluded: {b['exclusion_reason']}"
        T.add(f"PG-d-{cid}-VALUE", "PG-d (excludable gains)", f"{b['monitor_or_score']}: value and 95% CI (copied)",
              "diff", b["value"], b["lo95"], b["hi95"], n, base, OFF, f"id={cid}", status=st,
              reading=b["source_reading"], note=f"source reading copied verbatim; {inc}" +
              (f"; {b['duplicate_note']}" if b["duplicate_note"] else ""))
        if not b["included"]:
            continue
        T.add(f"PG-d-{cid}-X", "PG-d (excludable gains)", "X = upper bound of the 95% CI of the source row", "diff",
              b["X"], n=n, base=dict(base, interval=NONE), source_file=BO, selector=f"source_id={cid}; column=X",
              status=st, reading="point estimate only",
              note=f"reaches delta = 0.03 with the {b['wording_bound']}: {b['reaches_delta']}")
        if b["X975"] is not None:
            T.add(f"PG-d-{cid}-X975", "PG-d (excludable gains)",
                  "upper bound of the 97.5% CI (phase-1 primary; used for the wording)", "diff", b["X975"], n=n,
                  base=dict(base, interval=NONE), source_file=BO, selector=f"source_id={cid}; column=X975",
                  status=st, reading="point estimate only",
                  note=f"phase-1 file {b['source_975_file']} ({b['source_975_selector']}); agrees with the note column "
                       f"of the official table; reaches delta: {b['reaches_delta']}")
        for fld, nm in (("n_pairs", "NPAIRS"), ("n_scenes", "NSCENES")):
            T.add(f"PG-d-{cid}-{nm}", "PG-d (excludable gains)", f"{fld.replace('n_', '')} of the source row", "count",
                  b[fld], base=dict(base, interval=""), source_file=OFF, selector=f"id={cid}; column={fld}", status=st)
    return T


# ----------------------------------------------------------------------------------------------------------------
def checks_md(out: Path, an: pd.DataFrame, sigc: list, cnts: dict, pm: pd.DataFrame, bins: pd.DataFrame,
              ut: dict | None, small: bool, cm: pd.DataFrame | None = None) -> str:
    L = ["# v3 補充分析（第 10 節）的檢查紀錄", "",
         "地位：not pre-specified；在看過 v3 結果之後才提出；只作描述。本檔由 `complementarity/scripts/v3_progress.py` "
         "產生（單元測試由 `v3_progress_tests.py` 產生 `unit_tests.json`）。", ""]
    if small:
        L += ["**這是 --small 試跑（100 次重抽），錨點與數字不能用。**", ""]
    L += ["## 1. 單元測試", ""]
    if ut is None:
        L += ["（找不到 `unit_tests.json`：先執行 `v3_progress_tests.py`。）", ""]
    else:
        L += [f"共 {len(ut['tests'])} 項，全部通過：{ut['all_passed']}。", "", "| 測試 | 結果 | 說明 |", "|---|---|---|"]
        for t in ut["tests"]:
            L.append(f"| {t['name']} | {'通過' if t['passed'] else '未通過'} | {t['detail']} |")
        L.append("")
    L += ["## 2. 動作量統計量與 σ", "",
          "- `comp.v3_progress.path_stats` 是 `complementarity/scripts/ou_diag.py` 中 `path_stats` 的逐字複本；"
          "兩者在 3,000 筆、c = 13 與 25 的 path、last5、k 完全相同（見上表 `path_stats_identity`）。",
          "- σ 只用測試折以外的場景：對每一個場景，重新列出用到的執行，確認它們與該場景同任務、在 c 合格、屬於 E，"
          "而且沒有任何一筆屬於該場景的測試折（因此也不含該場景本身），再重算樣本標準差（ddof = 1），與程式用的值完全相同。", ""]
    for s in sigc:
        L.append(f"  - c = {s['c']}：m_path 與 m_last5 各檢查 {s['scenes_checked_per_stat']} 個場景，通過 = {s['ok']}。")
    L += ["", "## 3. 錨點（新統計量之前先檢查）", "",
          "| 項目 | c | 錨點 | 欄 | 既有值 | 重算值 | 絕對差 | 容差 | 通過 |", "|---|---|---|---|---|---|---|---|---|"]
    for r in an.itertuples():
        def f(x):
            return f"{x:.12g}" if isinstance(x, (float, np.floating)) else str(x)
        L.append(f"| {r.item} | {r.c} | {r.anchor} | {r.field} | {f(r.stored)} | {f(r.recomputed)} | {f(r.abs_diff)} | "
                 f"{r.tol:g} | {'是' if r.ok else '否'} |")
    L += ["", f"全部錨點通過：{bool(an.ok.all())}。", "", "## 4. 各集合的配對數（(b)）", "",
          "| c | 集合 | 配對 | 場景 | 任務 | 門檻 |", "|---|---|---|---|---|---|"]
    for c in PR.CUTOFFS:
        for st in PR.SETS:
            r = pm[(pm.c == c) & (pm.row_type == "auroc") & (pm.score == "M7") & (pm.set == st)].iloc[0]
            th = "" if not np.isfinite(r.threshold) else f"{r.threshold:.6g}"
            L.append(f"| {c} | {st} | {int(r.pairs)} | {int(r.scenes)} | {int(r.tasks)} | {th} |")
    L += ["", "每個任務在各集合的配對數（各任務的場景數見 `progress_matched.csv` 中 row_type = task_count 的列）：", ""]
    for c in PR.CUTOFFS:
        t = pm[(pm.c == c) & (pm.row_type == "task_count")]
        piv = t.pivot(index="task", columns="set", values="pairs")[list(PR.SETS)]
        L += [f"c = {c}（配對數）：", "", "| 任務 | " + " | ".join(PR.SETS) + " |", "|---" * (len(PR.SETS) + 1) + "|"]
        for task, rr in piv.iterrows():
            L.append(f"| {task.split('/')[-1]} | " + " | ".join(str(int(x)) for x in rr.to_numpy()) + " |")
        L.append("")
    nd = pm[pm.row_type != "task_count"].n_drop
    L += ["## 5. 剔除的重抽", "",
          f"(b) 所有子集統計量中，子集在某次重抽沒有權重而剔除的次數：最多 {int(nd.max())} 次（共 {len(nd)} 列，"
          f"{int((nd > 0).sum())} 列有剔除）。"
          + ("" if cm is None else f"(c) 的 {len(cm)} 列中，剔除次數最多 {int(cm.n_drop.max())} 次（`a_motion_row.csv` 的 `n_drop`）。"),
          "",
          "## 6. (a) 的 M6 對照與合併重現", ""]
    for c in PR.CUTOFFS:
        m6 = bins[(bins.c == c) & (bins.monitor == "M6")]
        L.append(f"- c = {c}：M6 在 T1、T2、T3 與合併的 D = " + "、".join(f"{x:g}" for x in m6.D.to_numpy())
                 + "（必須恰好是 0）。")
    L.append("- 合併三箱後，每一對的 Matched、Reversed 與 `B/swap_by_pair.csv` 一致，D 與 `B/contrasts.csv` 一致（見第 3 節）。")
    L.append("")
    return "\n".join(L)


def manifest(out: Path, args, timing: dict, readings: dict, deviations: list) -> dict:
    rp = repo()
    inputs = {k: v for k, v in v3.input_files().items()}
    inputs["<audit root>/results/rep/calls.npz"] = CD._rep() / "calls.npz"
    for det in ("safe_lstm", "actprobe_full"):
        inputs[f"<audit root>/results/rep_probes/cache/scores_{CD.LEARNED_CACHE[det]}.npz"] = \
            CD._cache() / f"scores_{CD.LEARNED_CACHE[det]}.npz"
    for f in (OFF, AUROC_MAIN, "complementarity/results/00_foundation/pair_values_c13.csv",
              "complementarity/results/00_foundation/pair_values_c25.csv",
              "complementarity/results/02_rq2/fusion_diff.csv", "complementarity/results/03_rq3_vision/delta_vision_main.csv",
              f"{V3DIR}/A/contrasts.csv", f"{V3DIR}/B/swap_scores.csv.gz", f"{V3DIR}/B/episode_index.csv",
              f"{V3DIR}/B/swap_by_pair.csv", f"{V3DIR}/B/contrasts.csv", f"{V3DIR}/B/coverage.csv",
              "complementarity/scripts/ou_diag.py"):
        inputs[f] = rp / f
    files = {k: dict(sha256=sha256(Path(p)), bytes=Path(p).stat().st_size) for k, p in inputs.items()}
    head = subprocess.run(["git", "-C", str(rp), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    code = {f: sha256(rp / f) for f in ("complementarity/src/comp/v3_progress.py", "complementarity/scripts/v3_progress.py",
                                        "complementarity/scripts/v3_progress_tests.py")}
    outs = {f.name: dict(sha256=sha256(f), bytes=f.stat().st_size) for f in sorted(out.iterdir())
            if f.is_file() and f.name != "manifest.json"}
    return dict(item="v3 section 10 follow-up: (b) progress-matched pairs, (a) donor-progress bins of B, (c) motion-score "
                     "row of A, (d) excludable gains", status=PR.STATUS, spec="docs/plan/PLAN_1223_V3.md section 10",
                git_commit_of_code=head, code_sha256=code, python=platform.python_version(), numpy=np.__version__,
                pandas=pd.__version__, host_role="one lab server, CPU only (no GPU visible)", inputs=files,
                outputs=outs, bootstrap=dict(source="comp.pairs.boot_weights()['init']", seed=CP.BOOT_SEED,
                                             n=int(CP.N_BOOT)),
                timing=timing, readings_applied=readings, deviations_from_specification=deviations,
                commands=["source <mirror>/complementarity/env.sh",
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py',
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py --small',
                          'CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py',
                          "locally: bash complementarity/tools/fetch_v3.sh progress"],
                argv=sys.argv[1:])


DEVIATIONS = [
    "(b) step 6 and the tables: the differences M7 - M4, M7 - M6, M6 - M4 are also listed on ALL (they reproduce the "
    "official within-scene rows and serve as anchors); the reading rules are applied only to NEAR as written.",
    "(b) reading words: AUROC levels are written 'above 0.5' / 'below 0.5' / 'cannot be distinguished from 0.5', "
    "differences 'above 0' / 'below 0' / 'cannot be distinguished from 0' (the words of 10.2 in English).",
    "(b) the sets NEAR3 and NEAR-L5 get AUROC rows for every score but no NEAR3 - ALL or NEAR-L5 - ALL rows (10.3 asks "
    "for NEAR - ALL only); FAR is listed next to NEAR only.",
    "(b) progress_table.csv rows without an interval (counts) carry the reading 'point estimate only' (instruction of "
    "the task; main_table.csv leaves it blank for counts).",
    "(a) besides D, the bin rows also list the two-level means of Matched and Reversed (same averaging as D) and the "
    "smallest and largest g of the bin; the pooled row (bin ALL) reproduces B. M6 rows are the wiring control.",
    "(c) the differences R(M4) - R(motion) and R(M7) - R(motion) are listed for both motion scores (-m_path main, "
    "-m_last5 sensitivity); 10.5 names them for 'the motion score' without saying which.",
    "(c) the anchors were checked for Own, Peer, PeerIncl and R of M4, M6, M7, STAC-Single and SAFE-LSTM (10.5 requires "
    "M4, STAC-Single and R(M7)); the rows of M6, M7 and SAFE-LSTM are recomputed values equal to A/contrasts.csv.",
    "(d) X is printed with the rounding of the other intervals (points with one decimal); for the two phase-1 primaries "
    "the 97.5% bound is checked against the note column of the official table at its three printed decimals.",
    "Process: before the full run, the --small trial (100 resamples; anchors computed but not enforced; scratch output) "
    "printed the (b) reading summary of its 100-resample statistics to the server log, i.e. some new statistics were "
    "seen before the full anchor check. In that trial every anchor point estimate already matched (only interval "
    "bounds differed, as expected with 100 resamples). No definition, threshold, set or rule was changed afterwards; "
    "the print was removed (commit a45d4ec) and the full run checked every anchor before computing the new statistics.",
    "Report macros: the macro file of 10.7 (docs/report/v3_progress_numbers.tex) is not produced by this script; it is "
    "generated from progress_table.csv in the report step that follows (this step does not change docs/report/).",
    "(d) bounds_rows also has a branch for a source row with lo95 > 0 (marked not included: the interval excludes 0), a "
    "case 10.6 does not mention; none of the seven candidates triggers it.",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true", help="100 resamples, anchors not enforced; scratch output")
    args = ap.parse_args()
    t_all = time.time()
    timing = dict(start_taipei=taipei())
    cw = Path(os.environ["COMP_WORK"])
    out = (cw / "v3" / f"progress_{LABEL_TMP}" / "small") if args.small else (cw / "out" / "final_1223_v3" / "progress")
    out.mkdir(parents=True, exist_ok=True)
    ctx = Ctx(args.small)
    timing["load_s"] = round(time.time() - t_all, 2)
    sigc = [sigma_check(ctx, c) for c in PR.CUTOFFS]
    sig_tab = pd.concat([ctx.sigma_tab[c] for c in PR.CUTOFFS], ignore_index=True)
    # ---------------- (b): anchors first
    t0 = time.time()
    Bp = {c: b_prepare(ctx, c) for c in PR.CUTOFFS}
    an_b = pd.concat([b_anchors(ctx, c, Bp[c]) for c in PR.CUTOFFS], ignore_index=True)
    log(f"(b) anchors: all ok = {bool(an_b.ok.all())}; max abs diff (values) = "
        f"{an_b[an_b.field.isin(['point', 'lo95', 'hi95'])].abs_diff.max():.2e}")
    if not an_b.ok.all() and not args.small:
        print(an_b[~an_b.ok].to_string())
        raise SystemExit("(b) anchor failed: stop (b) (spec 10.3)")
    pms, sts, cnts = [], {}, {}
    for c in PR.CUTOFFS:
        df, sts[c], cnts[c] = b_stats(ctx, c, Bp[c])
        pms.append(df)
    pm = pd.concat(pms, ignore_index=True)
    pm.to_csv(out / "progress_matched.csv", index=False)
    pb = pd.concat([b_by_pair(ctx, c, Bp[c]) for c in PR.CUTOFFS], ignore_index=True)
    pb.to_csv(out / "progress_by_pair.csv.gz", index=False, float_format="%.12g", compression="gzip")
    rb = b_readings(sts[25], sts[13])
    timing["b_s"] = round(time.time() - t0, 2)
    log(f"(b) done in {timing['b_s']} s")
    # ---------------- (a)
    t0 = time.time()
    bins, quads, an_a, ainfo = a_item(ctx)
    bins.to_csv(out / "b_donor_progress.csv", index=False)
    quads.to_csv(out / "b_donor_progress_by_quad.csv.gz", index=False, float_format="%.12g", compression="gzip")
    ra = a_reading(bins)
    timing["a_s"] = round(time.time() - t0, 2)
    log(f"(a) anchors ok = {bool(an_a.ok.all())}; done in {timing['a_s']} s")
    # ---------------- (c)
    t0 = time.time()
    cm, an_c, _ = c_item(ctx)
    cm.to_csv(out / "a_motion_row.csv", index=False)
    timing["c_s"] = round(time.time() - t0, 2)
    log(f"(c) anchors ok = {bool(an_c.ok.all())}; done in {timing['c_s']} s")
    # ---------------- (d)
    bounds = PR.bounds_rows(repo())
    pd.DataFrame(bounds).to_csv(out / "bounds.csv", index=False)
    rc = {}
    cm25 = cm[cm.c == 25].set_index("quantity")
    cm13 = cm[cm.c == 13].set_index("quantity")
    for c, cc in ((13, cm13), (25, cm25)):
        rc[c] = {q: dict(value=[float(cc.loc[q, "value"]), float(cc.loc[q, "lo95"]), float(cc.loc[q, "hi95"])],
                         word=cc.loc[q, "reading"])
                 for q in ("R(MOTION)", "R(MOTIONL5)", "R(M4) - R(MOTION)", "R(M7) - R(MOTION)")}
    readings = dict(b=rb, a=ra, c=rc, d=[dict(source_id=b["source_id"], included=b["included"], X=b["X"],
                                              X975=b["X975"], reaches_delta=b["reaches_delta"]) for b in bounds])
    # ---------------- table, checks, manifest
    T = build_table(pm, bins, cm, bounds)
    T.write(out / "progress_table.csv")
    an = pd.concat([an_b, an_a, an_c.drop(columns=["required"])], ignore_index=True)
    sig_tab.to_csv(cw / "v3" / f"progress_{LABEL_TMP}_sigma.csv", index=False) if not args.small else None
    utp = out / "unit_tests.json"
    ut = json.loads(utp.read_text()) if utp.exists() else None
    (out / "checks.md").write_text(checks_md(out, an, sigc, cnts, pm, bins, ut, args.small, cm))
    timing["total_s"] = round(time.time() - t_all, 2)
    timing["end_taipei"] = taipei()
    (out / "manifest.json").write_text(json.dumps(manifest(out, args, timing, readings, DEVIATIONS), indent=1,
                                                  default=lambda x: x.item() if hasattr(x, "item") else str(x)))
    log(f"done in {timing['total_s']} s -> {out.name}")


if __name__ == "__main__":
    main()
