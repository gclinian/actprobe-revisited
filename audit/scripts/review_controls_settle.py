"""[exp-V3] C4 (simulator state at the first policy observation) and C5 (robustness of the replicate statistics).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_settle.py
  (needs scratch/v3/settle_extract.npz from scripts/review_controls_settle_extract.py)

C4 definitions (positions = free-joint qpos of every movable object, metres; see the extract script):
  env steps are counted from LIBERO set_init_state: settle steps = env steps 1..10, first policy observation = state
  after env step 10 (`first_obs`), policy index t = env step 11 + t.
  REST position = position at env step 50 (policy index t = 39). Stability check: max distance of the object from its
  rest position over env steps 26..50 (policy indices 15..39) and |z(env step 50) - z(env step 100)|; objects with a
  gripper-finger contact (`touch`) before env step 50 are counted separately.
  height above rest at first observation   dz0 = z(first_obs) - z(rest)
  horizontal settle displacement           dxy_obs  = |xy(first_obs) - xy(after_init)|,
                                           dxy_rest = |xy(rest) - xy(after_init)|
  init-file offset                         z(init file) - z(rest) (init file row = state handed to set_init_state)
  settling time of a scene = env steps after the first observation until EVERY object is within 1 cm (3-D) of its
  rest position for good (up to env step 50): 0 = already at the first observation; objects with a finger contact
  before env step 50 are left out of this scene statistic.
  ABNORMAL RESET: some object WITHOUT a gripper-finger contact before env step 50 has dxy_rest > 2 cm (it ends more than
  2 cm horizontally from its initial x, y; objects pushed by the robot are listed but not counted).
  Also reported with dxy_obs (displacement already present at the first observation).
  Scene type over E (results/rep/episodes.csv in_E = 1, 5-6 exact replicates): never-fail (0 failures), mixed,
  always-fail (all failed).
C5: pooled within-task pairwise ICC (A1 definition, rep_analysis.icc_all) and the replicate reference AUROC m = 1 and
  m = 4 (A2 definition, rep_analysis.ref_auroc with hypergeometric m-subsets of the OTHER exact replicates) on
  (i) all 500 scenes (must reproduce 0.479 / 74.0 / 84.6 and their intervals), (ii) without the abnormal-reset scenes,
  (iii) without the three basket tasks, (iv) without both. Intervals: bootstrap over the kept scenes within task
  (review_controls_common.subset_weights: rep_common.boot_weights on the kept scenes, same seed; for (i) identical to
  results/rep), and over tasks [task].
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402

T_REST = 39          # policy index of env step 50
T_STAB0 = 15         # policy index of env step 26
T_LATE = 89          # env step 100
TOL_SETTLE = 0.01
TOL_ABN = 0.02


def scene_types(D):
    frac = {}
    for gi, g in enumerate(D.inits):
        ys = [r.fail for r in D.E[g].values()]
        frac[gi] = (np.mean(ys), len(ys), int(sum(ys)))
    typ = {gi: ("never-fail" if f == 0 else "always-fail" if f == 1 else "mixed") for gi, (f, _, _) in frac.items()}
    return frac, typ


def analyse_src(z, src, D):
    m = z["src"] == src
    task, init, obj = z["task"][m], z["init"][m], z["obj"][m]
    st, fo, ai, fi, tch = z["steps"][m], z["first_obs"][m], z["after_init"][m], z["init_file"][m], z["touch"][m]
    rest = st[:, T_REST]
    rows = []
    for i in range(len(task)):
        win = st[i, T_STAB0:T_REST + 1]
        rows.append(dict(src=src, task=task[i], init=int(init[i]), gi=D.gix[(task[i], int(init[i]))], obj=obj[i],
                         z_init_file=fi[i, 2], z_after_init=ai[i, 2], z_first_obs=fo[i, 2], z_rest=rest[i, 2],
                         dz0=fo[i, 2] - rest[i, 2], init_minus_rest=fi[i, 2] - rest[i, 2],
                         dxy_obs=float(np.hypot(*(fo[i, :2] - ai[i, :2]))),
                         dxy_rest=float(np.hypot(*(rest[i, :2] - ai[i, :2]))),
                         stab_max=float(np.linalg.norm(win - rest[i], axis=1).max()),
                         dz_50_100=float(st[i, T_LATE, 2] - rest[i, 2]),
                         zmin100_minus_rest=float(np.nanmin(st[i, :, 2]) - rest[i, 2]),
                         touched_before_rest=bool(tch[i, :T_REST + 1].any()),
                         d_first_obs=float(np.linalg.norm(fo[i] - rest[i])),
                         d_steps=np.linalg.norm(st[i, :T_REST + 1] - rest[i], axis=1)))
    return rows


def settle_time(objrows):
    """env steps after the first observation until every (untouched) object stays within 1 cm of rest."""
    ok = [r for r in objrows if not r["touched_before_rest"]]
    if not ok:
        return np.nan, len(objrows)
    d = np.stack([np.concatenate([[r["d_first_obs"]], r["d_steps"]]) for r in ok])  # index 0 = first obs, j = j steps later
    bad = (d >= TOL_SETTLE).any(0)
    if not bad.any():
        return 0, len(objrows) - len(ok)
    last = int(np.flatnonzero(bad)[-1])
    return last + 1, len(objrows) - len(ok)


def section_C4(D, z, md, csvs):
    frac, typ = scene_types(D)
    out = {}
    for src in ("c4", "c1"):
        out[src] = analyse_src(z, src, D)
    # agreement between the sources
    key = lambda r: (r["task"], r["init"], r["obj"])  # noqa: E731
    A = {key(r): r for r in out["c4"]}
    B = {key(r): r for r in out["c1"]}
    assert set(A) == set(B)
    agree = {f: max(abs(A[k][f] - B[k][f]) for k in A) for f in ("z_init_file", "z_after_init", "z_first_obs", "z_rest",
                                                                  "dz0", "dxy_obs", "dxy_rest")}
    rows4 = out["c4"]
    # per task x object table
    by = defaultdict(list)
    for r in rows4:
        by[(r["task"], r["obj"])].append(r)
    trow, tcsv = [], []
    for (t, o), L in sorted(by.items()):
        dz0 = np.array([r["dz0"] for r in L])
        imr = np.array([r["init_minus_rest"] for r in L])
        dxo = np.array([r["dxy_obs"] for r in L])
        dxr = np.array([r["dxy_rest"] for r in L])
        stab = np.array([r["stab_max"] for r in L])
        tch = sum(r["touched_before_rest"] for r in L)
        trow.append([RC.short_task(t)[:40], o, len(L), f"{np.median(dz0):+.3f} [{dz0.min():+.3f}, {dz0.max():+.3f}]",
                     f"{np.median(imr):+.3f}", f"{1000 * np.median(dxo):.1f} / {1000 * dxo.max():.1f}",
                     f"{1000 * np.median(dxr):.1f} / {1000 * dxr.max():.1f}", f"{1000 * np.median(stab):.1f} / {1000 * stab.max():.1f}",
                     tch])
        tcsv.append(dict(task=t, obj=o, scenes=len(L), dz0_median=np.median(dz0), dz0_min=dz0.min(), dz0_max=dz0.max(),
                         n_dz0_gt_1cm=int((dz0 > 0.01).sum()), init_minus_rest_median=np.median(imr),
                         init_minus_rest_min=imr.min(), init_minus_rest_max=imr.max(),
                         dxy_obs_median=np.median(dxo), dxy_obs_max=dxo.max(), dxy_rest_median=np.median(dxr),
                         dxy_rest_max=dxr.max(), stab_max_median=np.median(stab), stab_max_max=stab.max(),
                         n_touched_before_rest=tch))
    csvs["C4_objects_by_task"] = pd.DataFrame(tcsv)
    # per object-episode rows (both sources)
    csvs["C4_objects_episodes"] = pd.DataFrame([{k: v for k, v in r.items() if k != "d_steps"} for s in out for r in out[s]])
    # per scene: settling time, abnormal flags
    sc = defaultdict(list)
    for r in rows4:
        sc[r["gi"]].append(r)
    srows = []
    for gi, L in sorted(sc.items()):
        stime, nex = settle_time(L)
        ab_rest = [r for r in L if r["dxy_rest"] > TOL_ABN and not r["touched_before_rest"]]
        ab_touch = [r for r in L if r["dxy_rest"] > TOL_ABN and r["touched_before_rest"]]
        ab_obs = [r for r in L if r["dxy_obs"] > TOL_ABN]
        f, n, k = frac[gi]
        srows.append(dict(gi=gi, task=D.inits[gi][0], init=D.inits[gi][1], settle_steps_1cm=stime, n_obj_excluded_touch=nex,
                          max_dz0=max(r["dz0"] for r in L), n_obj_airborne_1cm=sum(r["dz0"] > 0.01 for r in L),
                          abnormal_rest=bool(ab_rest), abnormal_obs=bool(ab_obs),
                          abnormal_objects=";".join(f"{r['obj']}:{100 * r['dxy_rest']:.1f}cm" for r in ab_rest),
                          moved_by_robot=";".join(f"{r['obj']}:{100 * r['dxy_rest']:.1f}cm" for r in ab_touch),
                          abnormal_obs_objects=";".join(f"{r['obj']}:{100 * r['dxy_obs']:.1f}cm" for r in ab_obs),
                          E_n=n, E_fail=k, E_fail_frac=f, scene_type=typ[gi]))
    S = pd.DataFrame(srows)
    csvs["C4_scenes"] = S
    # settling time per task
    st_rows = []
    for t in D.tasks:
        s = S[S.task == t]
        v = s.settle_steps_1cm.to_numpy(float)
        st_rows.append([RC.short_task(t)[:40], len(s), int((s.max_dz0 > 0.01).sum()),
                        f"{np.nanmedian(v):.0f}", f"{np.nanmax(v):.0f}", int(np.isnan(v).sum()), int(s.n_obj_excluded_touch.sum()),
                        int(s.abnormal_rest.sum()), int(s.abnormal_obs.sum())])
    # abnormal list
    ab = S[S.abnormal_rest | S.abnormal_obs | (S.moved_by_robot != "")]
    alist = [[RC.short_task(r.task)[:40], r.init, r.abnormal_objects or "-", r.abnormal_obs_objects or "-",
              r.moved_by_robot or "-", f"{r.E_fail}/{r.E_n}", r.scene_type,
              "yes" if r.abnormal_rest else "no"] for r in ab.itertuples()]
    cnt = Counter((r.scene_type, bool(r.abnormal_rest)) for r in S.itertuples())
    allt = Counter(S.scene_type)
    trows = [[ty, allt[ty], cnt[(ty, True)], f1(cnt[(ty, True)] / allt[ty])] for ty in ("never-fail", "mixed", "always-fail")]
    # init-file check
    imr = np.array([r["init_minus_rest"] for r in rows4])
    dz0 = np.array([r["dz0"] for r in rows4])
    launched = [r for r in rows4 if r["dz0"] > 0.01]
    lt = Counter((r["task"], r["obj"]) for r in launched)
    ini_eq = float(np.abs(z["init_file"] - z["after_init"]).max())
    ini_eq_c4 = float(np.nanmax(np.abs(z["init_file"][z["src"] == "c4"] - z["state_in"][z["src"] == "c4"])))
    # stability of the rest definition
    unt = [r for r in rows4 if not r["touched_before_rest"]]
    stab = np.array([r["stab_max"] for r in unt])
    late = np.array([abs(r["dz_50_100"]) for r in unt])
    zmin = np.array([r["zmin100_minus_rest"] for r in unt])
    md.append("## C4. Simulator state at the first policy observation\n")
    md.append(
        "Sources: the 500 campaign-4 delta = 0 episodes and the 500 campaign-1 seed-0 episodes (same scenes), every movable "
        "object (free-joint qpos; 2,000 object-episodes per source); LIBERO's own init-state files "
        "(third_party/VLA-CF/libero/libero/init_files/libero_10/*.pruned_init, md5-identical to the installed package). "
        "Env steps are counted from LIBERO `set_init_state`: settle steps = env steps 1-10 (zero action), first policy "
        "observation = state after env step 10, policy step t = env step 11 + t. REST = position at env step 50. "
        "dz0 = z(first observation) - z(rest); dxy = horizontal distance from the position right after set_init_state "
        "(obs = at the first observation, rest = at env step 50); init - rest = z in the init file minus z at rest. "
        "Settling time = env steps after the first observation until every object stays within 1 cm (3-D) of its rest "
        "position (0 = already at the first observation; objects with a gripper-finger contact before env step 50 left "
        "out). Abnormal reset = some object without a finger contact before env step 50 has dxy(rest) > 2 cm. Script scripts/review_controls_settle.py.\n")
    md.append(f"**Checks.** (a) The two sources agree: largest |difference| over all 2,000 object pairs: " +
              ", ".join(f"{k} {v:.1e} m" for k, v in agree.items()) + ". "
              f"(b) Init file vs simulator after set_init_state: max |difference| of the object positions {ini_eq:.1e} m "
              f"(1,000 episodes); campaign-4 recorded set_init_state input vs the init file: {ini_eq_c4:.1e} m. "
              f"(c) Rest definition (objects without finger contact before env step 50: {len(unt)} of {len(rows4)}): "
              f"max distance from rest over env steps 26-50: median {1000 * np.median(stab):.2f} mm, "
              f"{int((stab > 0.01).sum())} objects > 1 cm, max {1000 * stab.max():.1f} mm; |z(100) - z(50)| > 1 cm in "
              f"{int((late > 0.01).sum())} (robot interaction after env step 50 not excluded here); "
              f"min z over env steps 11-110 minus z(rest): median {1000 * np.median(zmin):.2f} mm, "
              f"< -1 cm in {int((zmin < -0.01).sum())}.\n")
    md.append("**Objects above rest at the first observation** (campaign 4, delta = 0; dz0 > 1 cm): "
              f"{len(launched)} object-episodes in {len({r['gi'] for r in launched})} scenes; by (task, object): " +
              "; ".join(f"{RC.short_task(t)} {o}: {n}/50, dz0 {min(r['dz0'] for r in launched if (r['task'], r['obj']) == (t, o)):.3f}-"
                        f"{max(r['dz0'] for r in launched if (r['task'], r['obj']) == (t, o)):.3f} m"
                        for (t, o), n in sorted(lt.items())) + ".\n")
    md.append("Per task and object (campaign 4, delta = 0, 50 scenes each). dz0 median [min, max] m; init - rest median m; "
              "dxy median / max mm; rest stability = max distance from rest over env steps 26-50, median / max mm; "
              "touched = scenes with a finger contact on the object before env step 50.\n")
    md.append(CC.table(trow, ["task", "object", "scenes", "dz0 (m)", "init - rest z (m)", "dxy obs (mm)", "dxy rest (mm)",
                              "rest stability (mm)", "touched"]))
    md.append("\nPer task: settling time (env steps after the first observation until every object is within 1 cm of "
              "rest for good) and abnormal resets.\n")
    md.append(CC.table(st_rows, ["task", "scenes", "scenes with an object > 1 cm above rest at first obs",
                                 "settling time median", "max", "scenes without value", "objects left out (touch)",
                                 "abnormal resets (dxy rest > 2 cm)", "dxy obs > 2 cm"]))
    md.append(f"\n**Abnormal resets** ({int(S.abnormal_rest.sum())} scenes with an object that has no finger contact "
              f"before env step 50 and dxy(rest) > 2 cm; {int(S.abnormal_obs.sum())} scenes with dxy(first observation) > 2 cm). "
              f"Failures over E = failed / exact replicates.\n")
    md.append(CC.table(alist, ["task", "init", "objects dxy(rest), no finger contact before env step 50",
                               "objects dxy(first obs)", "dxy(rest) > 2 cm WITH a finger contact before env step 50 (robot, not counted)",
                               "failures over E", "scene type", "counted as abnormal reset"]))
    md.append("\nBy scene type (all 500 scenes; abnormal = dxy(rest) > 2 cm):\n")
    md.append(CC.table(trows, ["scene type over E", "scenes", "abnormal resets", "%"]))
    orig = []
    for (t, o), n in sorted(lt.items()):
        L = [r for r in launched if (r["task"], r["obj"]) == (t, o)]
        v = np.array([r["init_minus_rest"] for r in L])
        dx = np.array([r["dxy_rest"] for r in L])
        orig.append(f"{RC.short_task(t)} {o} ({n} scenes): init - rest z {v.min():+.3f} to {v.max():+.3f} m, "
                    f"dxy(rest) {1000 * dx.min():.1f}-{1000 * dx.max():.1f} mm")
    below = [r for r in rows4 if r["init_minus_rest"] < -0.01]
    bl = Counter((RC.short_task(r["task"]), r["obj"]) for r in below)
    md.append("\n**Origin.** Objects above rest at the first observation, with their init-file height relative to rest: "
              + "; ".join(orig) + ". Objects whose init-file height is more than 1 cm BELOW their rest height "
              f"({len(below)} object-episodes): " + "; ".join(f"{k[0]} {k[1]}: {v}" for k, v in sorted(bl.items())) +
              f". Init - rest z over all objects: min {imr.min():+.3f}, max {imr.max():+.3f} m. The state right after "
              f"set_init_state equals the init-file row (check b), and the 10 settle steps are zero actions as in the "
              f"standard LIBERO evaluation loop, so an evaluation with these init files, this simulator build "
              f"(mujoco 3.8.1, robosuite 1.4.0, hf-libero 0.1.5 per the episode metadata) and 10 settle steps starts "
              f"from the same state; whether other MuJoCo / robosuite versions resolve the initial overlap in the same "
              f"way was not tested here.\n")
    return S, dict(agree=agree, n_launched=len(launched), n_abn_rest=int(S.abnormal_rest.sum()),
                   n_abn_obs=int(S.abnormal_obs.sum()))


def f1(x):
    return f"{100 * x:.1f}"


# ======================================================================================================== C5
def section_C5(D, S, md, csvs):
    T = len(D.tasks)
    n2 = np.where(D.n >= 2, D.n, 0)
    k2 = np.where(D.n >= 2, D.k, 0)
    abn = np.zeros(len(D.inits), bool)
    abn[S[S.abnormal_rest].gi.to_numpy(int)] = True
    basket_t = [i for i, t in enumerate(D.tasks) if "basket" in t]
    assert len(basket_t) == 3, basket_t
    basket = np.isin(D.g_task, basket_t)
    variants = [("(i) all 500 scenes", np.ones(len(D.inits), bool)), ("(ii) without abnormal-reset scenes", ~abn),
                ("(iii) without the 3 basket tasks", ~basket), ("(iv) without both", ~abn & ~basket)]
    rows, out = [], []
    for lab, keep in variants:
        W = D.W if keep.all() else CC.subset_weights(D, keep)
        nn_, kk_ = np.where(keep, n2, 0), np.where(keep, k2, 0)
        pt = RA.icc_all(np.ones((1, len(nn_))), nn_, kk_, D.g_task, T)["pair"]["pooled"][0]
        bi = RA.icc_all(W["init"], nn_, kk_, D.g_task, T)["pair"]["pooled"]
        bt = RA.icc_all(W["task"], nn_, kk_, D.g_task, T)["pair"]["pooled"]
        rec = dict(variant=lab, scenes=int(keep.sum()), tasks=len(np.unique(D.g_task[keep])), episodes=int(nn_.sum()),
                   failures=int(kk_.sum()), icc=pt, icc_init=RC.ci(bi), icc_task=RC.ci(bt))
        # A2 reference AUROC m = 1, 4 with the variant's weights
        saveW = D.W
        D.W = W
        try:
            for m in (1, 4):
                ent = []
                for gi, g in enumerate(D.inits):
                    if not keep[gi] or D.n[gi] < m + 1:
                        continue
                    for r in D.E[g].values():
                        ent.append((D.g_task[gi], gi, int(r.fail), stats.hypergeom(D.n[gi] - 1, D.k[gi] - r.fail, m).pmf(np.arange(m + 1))))
                R = RA.ref_auroc(D, ent, m)
                rec[f"auc_m{m}"] = R["auc"]
                rec[f"auc_m{m}_init"] = R["ci"]["init"]
                rec[f"auc_m{m}_task"] = R["ci"]["task"]
                rec[f"pairs_m{m}"] = int(R["P"])
        finally:
            D.W = saveW
        out.append(rec)
        rows.append([lab, rec["scenes"], rec["tasks"], rec["episodes"], rec["failures"], f"{pt:.3f}", CC.fci(rec["icc_init"], 3, 1),
                     CC.fci(rec["icc_task"], 3, 1), CC.f1(rec["auc_m1"]), CC.fci(rec["auc_m1_init"]), CC.fci(rec["auc_m1_task"]),
                     CC.f1(rec["auc_m4"]), CC.fci(rec["auc_m4_init"]), CC.fci(rec["auc_m4_task"])])
    flat = []
    for r in out:
        d = {k: v for k, v in r.items() if not isinstance(v, tuple)}
        for k, v in r.items():
            if isinstance(v, tuple):
                d[k + "_lo"], d[k + "_hi"] = v
        flat.append(d)
    csvs["C5_robustness"] = pd.DataFrame(flat)
    ok = abs(out[0]["icc"] - 0.479) < 5e-4 and abs(100 * out[0]["auc_m1"] - 74.0) < 0.05 and abs(100 * out[0]["auc_m4"] - 84.6) < 0.05
    md.append("\n## C5. Robustness of the replicate statistics to the reset artefacts\n")
    md.append("Pooled within-task pairwise ICC (A1 definition) and replicate reference AUROC with m = 1 and m = 4 other "
              "exact replicates (A2 definition: same-task AUROC, exact average over m-subsets, pair-weighted over "
              "tasks) on four scene sets. E = seeds 0, 2-5 plus seed 1 in the LIVING_ROOM tasks (pipeline in_E). "
              f"Abnormal-reset scenes = C4 list ({int(abn.sum())} scenes, dxy(rest) > 2 cm); basket tasks = "
              + ", ".join(RC.short_task(D.tasks[t]) for t in basket_t) +
              ". [init] = bootstrap over the kept scenes within task (2,000; for (i) the resamples of results/rep), "
              "[task] = tasks resampled.\n")
    md.append(f"Reproduction (i) vs results/rep/summary.md A1 / A2 (0.479 [0.415, 0.529] [0.412, 0.556]; 74.0 [70.8, 76.5] "
              f"[69.4, 78.7]; 84.6 [81.1, 86.7] [79.8, 89.4]): {'reproduced' if ok else 'NOT reproduced'}.\n")
    md.append(CC.table(rows, ["scene set", "scenes", "tasks", "episodes", "failures", "pooled ICC", "[init]", "[task]",
                              "AUROC m=1 %", "[init]", "[task]", "AUROC m=4 %", "[init]", "[task]"]))
    return out, ok


def main():
    t0 = __import__("time").time()
    D = RA.Data(RC.N_BOOT)
    z = dict(np.load(CC.SCR / "settle_extract.npz", allow_pickle=False))
    md, csvs = [], {}
    S, info4 = section_C4(D, z, md, csvs)
    md5 = []
    out5, ok5 = section_C5(D, S, md5, csvs)
    for k, df in csvs.items():
        CC.write_csv(df, k)
    CC.write_fragment("C4", "\n".join(md))
    CC.write_fragment("C5", "\n".join(md5))
    CC.jdump(dict(C4=info4, C5_repro_ok=ok5, C5=[{k: v for k, v in r.items()} for r in out5]), "C4C5_info")
    print(f"C4/C5 done in {__import__('time').time() - t0:.0f} s; C5 reproduction {'ok' if ok5 else 'FAILED'}; {info4}")


if __name__ == "__main__":
    main()
