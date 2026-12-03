"""[exp-C4] Step 1: pre-execution feature arrays for every finished episode used by the pre-execution predictors.

  python scripts/pre_features.py [--workers 4]          (analysis env: source env.sh; CPU only)

Episodes: LIBERO-10 = the rows of results/rep/episodes.csv (campaign 1 seeds 0/1 + finished campaign 2 seeds 2-5; built
by scripts/rep_pipeline.sh, which must run first); the other three suites = finished campaign-1 records (seeds 0/1).
Per episode (cache results/pre/feat_cache/c<campaign>/<stem>.npz, incremental) from the stored episode file only
(no simulator):
  scene   obj_pos_f32[0], obj_quat[0] (wxyz) of the movable objects (state at the first policy step: the settled
          initial scene; objects are untouched by the first 1-step action, identical across exact replicates -
          asserted below), fixture_pos / fixture_quat, gripper start = call_state[0] (proprio fed to the FIRST call:
          eef xyz, axis-angle, 2 finger qpos), goal predicates (meta_json['goal']) with their reference resolved from
          names: object name -> object position; '<object>_..._region' -> that object's position (proxy for the
          region); region site whose parent chain has no joint -> static world position from the stored model XML
          (model_xml_zlib); '<fixture>_..._region' under a jointed part (drawers) or bare fixture name -> fixture body
          position (proxy); else undefined.
  hidden  emb[0, 0, :3] -> 2880-d (row 0 = requested instruction; [agent-view, wrist, language] pooled prefix).
  plan    chunks_env[0] (6 rows x 50 steps x 7): see plan_features().
Outputs: results/pre/episodes.csv, results/pre/features.npz, results/pre/feature_names.json, results/pre/
         feature_checks.json (assertions: exact replicates identical in F-pose and F-hidden, different in F-plan).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
import xml.etree.ElementTree as ET
import zlib
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_common as PC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from apdata import common as AC  # noqa: E402

VERSION = 3
ART = {"turnon", "turnoff", "open", "close"}
PLACE = {"in", "on"}


def cache_path(camp, file):
    return PC.CACHE / f"c{camp}" / (AC.stem(file) + ".npz")


def site_static_pos(root, parent, name):
    """World position of a site from the model XML if no body in its parent chain has a joint and all bodies use
    pos/quat only; else None."""
    s = None
    for e in root.iter("site"):
        if e.get("name") == name:
            s = e
            break
    if s is None:
        return None, "no_site"
    p = np.array([float(v) for v in (s.get("pos") or "0 0 0").split()])
    b = parent[s]
    while b.tag == "body":
        if any(c.tag in ("joint", "freejoint") for c in b):
            return None, "jointed"
        if set(b.attrib) - {"name", "pos", "quat"}:
            return None, "attr"
        R = PC.quat_wxyz_to_R([float(v) for v in (b.get("quat") or "1 0 0 0").split()])
        p = R @ p + np.array([float(v) for v in (b.get("pos") or "0 0 0").split()])
        b = parent[b]
    return p, "site_static"


def resolve(ref, objs, obj_pos, fixs, fix_pos, root, parent):
    if ref in objs:
        return obj_pos[objs.index(ref)], "object"
    for i, o in enumerate(objs):
        if ref.startswith(o + "_"):
            return obj_pos[i], "object_region_proxy"
    p, how = site_static_pos(root, parent, ref)
    if p is not None:
        return p, how
    if ref in fixs:
        return fix_pos[fixs.index(ref)], "fixture"
    for i, f in enumerate(fixs):
        if ref.startswith(f + "_"):
            return fix_pos[i], "fixture_proxy"
    return None, "undefined"


def one(args):
    camp, file = args
    out = cache_path(camp, file)
    try:
        with np.load(PC.CAMP[camp] / file, allow_pickle=False) as z:
            meta = json.loads(str(z["meta_json"]))
            objs = [str(o) for o in z["objects"]]
            fixs = [str(f) for f in z["fixture_names"]]
            obj_pos = np.asarray(z["obj_pos_f32"][0], np.float64)
            obj_quat = np.asarray(z["obj_quat"][0], np.float64)
            fix_pos = np.asarray(z["fixture_pos"], np.float64).reshape(-1, 3)
            fix_quat = np.asarray(z["fixture_quat"], np.float64).reshape(-1, 4)
            cs0 = np.asarray(z["call_state"][0], np.float64)
            emb = np.asarray(z["emb"][0, 0, :3]).reshape(-1)          # float16 as stored
            chunk0 = np.asarray(z["chunks_env"][0])                   # float16 (6, 50, 7)
            eef9 = np.asarray(z["eef"][min(9, len(z["eef"]) - 1)], np.float64)
            root = ET.fromstring(zlib.decompress(z["model_xml_zlib"].tobytes()).decode())
        parent = {c: p for p in root.iter() for c in p}
        xml_fix = 0.0   # fixture body '<fixture>_main' position in the stored XML vs fixture_pos (the XML is post-reset)
        for fname, fp in zip(fixs, fix_pos):
            b = [e for e in root.iter("body") if e.get("name") == fname + "_main"]
            xml_fix = max(xml_fix, float(np.abs(np.array([float(v) for v in b[0].get("pos").split()]) - fp).max())
                          if b else np.inf)
        goal = []
        for g in meta["goal"]:
            tok = g.split()
            pred, a = tok[0], tok[1:]
            if pred in PLACE:
                assert a[0] in objs, (g, objs)
                rp, how = resolve(a[1], objs, obj_pos, fixs, fix_pos, root, parent)
                goal.append(dict(pred=pred, moved=a[0], ref=a[1], ref_how=how,
                                 ref_pos=None if rp is None else [float(v) for v in rp]))
            elif pred in ART:
                rp, how = resolve(a[0], objs, obj_pos, fixs, fix_pos, root, parent)
                goal.append(dict(pred=pred, moved=None, ref=a[0], ref_how=how,
                                 ref_pos=None if rp is None else [float(v) for v in rp]))
            else:
                goal.append(dict(pred=pred, moved=None, ref=" ".join(a), ref_how="unknown_predicate", ref_pos=None))
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, objs=np.array(objs, dtype=str), fixs=np.array(fixs, dtype=str), obj_pos=obj_pos,
                 obj_quat=obj_quat, fix_pos=fix_pos, fix_quat=fix_quat, cs0=cs0, emb=emb, chunk0=chunk0, eef9=eef9,
                 goal_json=np.array(json.dumps(goal)), xml_fix=np.array(xml_fix), instruction=np.array(meta["instruction"]),
                 version=np.array(VERSION))
        os.replace(tmp, out)
        return file, None
    except Exception:
        return file, traceback.format_exc().strip().splitlines()[-1]


# ----------------------------------------------------------------------------------------------- features
def pose_task_features(c):
    """Per-task F-pose (dimension fixed within a task): objects xyz + heading sin/cos + tilt, fixtures xyz + heading
    sin/cos, gripper start xyz + rotation matrix (9) + finger qpos (2)."""
    v, n = [], []
    for i, o in enumerate(c["objs"]):
        sh, chh, tl = PC.heading_tilt(PC.quat_wxyz_to_R(c["obj_quat"][i]))
        v += list(c["obj_pos"][i]) + [sh, chh, tl]
        n += [f"{o}_{k}" for k in ["x", "y", "z", "hsin", "hcos", "tilt"]]
    for i, f in enumerate(c["fixs"]):
        sh, chh, _ = PC.heading_tilt(PC.quat_wxyz_to_R(c["fix_quat"][i]))
        v += list(c["fix_pos"][i]) + [sh, chh]
        n += [f"{f}_{k}" for k in ["x", "y", "z", "hsin", "hcos"]]
    cs = c["cs0"]
    v += list(cs[:3]) + list(PC.axisangle_to_R(cs[3:6]).ravel()) + list(cs[6:8])
    n += ["grip_x", "grip_y", "grip_z"] + [f"grip_R{i}{j}" for i in range(3) for j in range(3)] + ["finger_l", "finger_r"]
    return np.array(v, np.float64), n


GENERIC = ["g_d_grip_tgt_mean", "g_d_grip_tgt_min", "g_dxy_grip_tgt_mean", "g_dz_grip_tgt_mean",
           "g_dxy_tgt_goal_mean", "g_dxy_tgt_goal_max", "g_d3_tgt_goal_mean", "g_dxy_grip_goal_mean",
           "g_dxy_tgt_nn_mean", "g_dxy_tgt_nn_min", "g_n10_tgt_mean", "g_dxy_tgt_nnfix_mean", "g_dxy_tgt_pair",
           "g_tgt_hsin", "g_tgt_hcos", "g_tgt_tilt"]


def targets_of(c, goal):
    objs = list(c["objs"])
    moved = [g["moved"] for g in goal if g["moved"] is not None]
    moved = list(dict.fromkeys(moved))
    if moved:
        return [c["obj_pos"][objs.index(m)] for m in moved], moved
    art = [np.array(g["ref_pos"]) for g in goal if g["pred"] in ART and g["ref_pos"] is not None]
    return art, []


def generic_features(c, goal):
    objs = list(c["objs"])
    nan = np.nan
    grip = c["cs0"][:3]
    tg, moved = targets_of(c, goal)
    f = dict.fromkeys(GENERIC, nan)
    if tg:
        T = np.stack(tg)
        d3 = np.linalg.norm(T - grip, axis=1)
        f["g_d_grip_tgt_mean"], f["g_d_grip_tgt_min"] = d3.mean(), d3.min()
        f["g_dxy_grip_tgt_mean"] = np.linalg.norm(T[:, :2] - grip[:2], axis=1).mean()
        f["g_dz_grip_tgt_mean"] = (grip[2] - T[:, 2]).mean()
        nn, n10, nnf = [], [], []
        for k, t in enumerate(T):
            excl = {objs.index(moved[k])} if moved else set()
            others = [i for i in range(len(objs)) if i not in excl]
            if others:
                d = np.linalg.norm(c["obj_pos"][others, :2] - t[:2], axis=1)
                if not moved:   # articulated fixture target: objects are all 'others'
                    pass
                nn.append(d.min())
                n10.append(float((d < 0.10).sum()))
            if len(c["fixs"]):
                nnf.append(np.linalg.norm(c["fix_pos"][:, :2] - t[:2], axis=1).min())
        if nn:
            f["g_dxy_tgt_nn_mean"], f["g_dxy_tgt_nn_min"], f["g_n10_tgt_mean"] = np.mean(nn), np.min(nn), np.mean(n10)
        if nnf:
            f["g_dxy_tgt_nnfix_mean"] = np.mean(nnf)
        if len(T) >= 2:
            f["g_dxy_tgt_pair"] = np.linalg.norm(T[0, :2] - T[1, :2])
    pg = [(c["obj_pos"][objs.index(g["moved"])], np.array(g["ref_pos"])) for g in goal
          if g["moved"] is not None and g["ref_pos"] is not None]
    if pg:
        dxy = [np.linalg.norm(a[:2] - b[:2]) for a, b in pg]
        f["g_dxy_tgt_goal_mean"], f["g_dxy_tgt_goal_max"] = np.mean(dxy), np.max(dxy)
        f["g_d3_tgt_goal_mean"] = np.mean([np.linalg.norm(a - b) for a, b in pg])
    refs = [np.array(g["ref_pos"]) for g in goal if g["ref_pos"] is not None and g["moved"] is not None]
    if refs:
        f["g_dxy_grip_goal_mean"] = np.mean([np.linalg.norm(r[:2] - grip[:2]) for r in refs])
    if moved:
        sh, chh, tl = PC.heading_tilt(PC.quat_wxyz_to_R(c["obj_quat"][objs.index(moved[0])]))
        f["g_tgt_hsin"], f["g_tgt_hcos"], f["g_tgt_tilt"] = sh, chh, tl
    return np.array([f[k] for k in GENERIC], np.float64)


PLAN = ["p_samp_var", "p_samp_var_pos", "p_samp_var_rot", "p_samp_var_grip", "p_instr_gap", "p_instr_gap_mean",
        "p_disp10", "p_disp50", "p_dir_x", "p_dir_y", "p_dir_z", "p_cos_tgt", "p_dir_agree", "p_rot50", "p_acm10",
        "p_grip_close_frac", "p_grip_first_close", "p_grip_switches", "p_grip_close_any_S"]
S_ROWS = [0, 2, 3, 4, 5]   # requested-instruction rows (row 0 = executed); row 1 = empty instruction


def plan_features(c, goal):
    C = np.asarray(c["chunk0"], np.float64)
    assert C.shape == (6, 50, 7), C.shape
    S = C[S_ROWS]
    v = S.var(axis=0)
    f = {"p_samp_var": v.mean(), "p_samp_var_pos": v[:, :3].mean(), "p_samp_var_rot": v[:, 3:6].mean(),
         "p_samp_var_grip": v[:, 6].mean(),
         "p_instr_gap": ((C[0] - C[1]) ** 2).mean(), "p_instr_gap_mean": ((S.mean(0) - C[1]) ** 2).mean()}
    d10, d50 = C[0, :10, :3].sum(0), C[0, :, :3].sum(0)
    f["p_disp10"], f["p_disp50"] = np.linalg.norm(d10), np.linalg.norm(d50)
    u = d50 / (np.linalg.norm(d50) + 1e-12)
    f["p_dir_x"], f["p_dir_y"], f["p_dir_z"] = u
    tg, _ = targets_of(c, goal)
    if tg:
        w = np.mean(tg, axis=0) - c["cs0"][:3]
        f["p_cos_tgt"] = float(u @ (w / (np.linalg.norm(w) + 1e-12)))
    else:
        f["p_cos_tgt"] = np.nan
    D = S[:, :, :3].sum(1)
    D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-12)
    m = D.mean(0)
    f["p_dir_agree"] = float(np.linalg.norm(m))    # 1 = all five samples point the same way
    f["p_rot50"] = np.linalg.norm(C[0, :, 3:6].sum(0))
    f["p_acm10"] = float(np.sqrt((C[0, :10] ** 2).mean()))
    g = C[0, :, 6]
    cl = g > 0
    f["p_grip_close_frac"] = cl.mean()
    f["p_grip_first_close"] = (np.argmax(cl) if cl.any() else 50) / 50.0
    f["p_grip_switches"] = float((np.diff(np.sign(g)) != 0).sum())
    f["p_grip_close_any_S"] = float(np.mean([(S[i, :, 6] > 0).any() for i in range(len(S_ROWS))]))
    return np.array([f[k] for k in PLAN], np.float64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    PC.OUT.mkdir(parents=True, exist_ok=True)
    # ------------------------------------------------------------------ episode list
    rep = pd.read_csv(PC.REP / "episodes.csv")
    c1, _ = AC.read_records(PC.CAMP[1])
    c2, _ = AC.read_records(PC.CAMP[2])
    rec = {(1, r["key"]): r for r in c1}
    rec.update({(2, r["key"]): r for r in c2})
    rows = []
    for r in rep.itertuples():
        R = rec[(int(r.campaign), r.key)]
        assert int(not R["success"]) == int(r.fail), r.key
        rows.append(dict(key=r.key, campaign=int(r.campaign), bench="libero_10", task=r.task, init=int(r.init),
                         seed=int(r.seed), fail=int(r.fail), exact_twin=int(r.exact_twin), in_E=int(r.in_E),
                         T=int(R["T"]), file=R["file"]))
    twins = pd.read_csv(PC.RUN / "results/own/twin_pairs.csv")
    tw = {(t.task, int(t.init)): int(t.exact_twin) for t in twins.itertuples()}
    for R in c1:
        if R["bench"] == "libero_10":
            continue
        et = tw[(R["task"], int(R["init"]))]
        rows.append(dict(key=R["key"], campaign=1, bench=R["bench"], task=R["task"], init=int(R["init"]),
                         seed=int(R["seed"]), fail=int(not R["success"]), exact_twin=et,
                         in_E=int(int(R["seed"]) == 0 or et == 1), T=int(R["T"]), file=R["file"]))
    df = pd.DataFrame(rows).sort_values(["bench", "task", "init", "seed"]).reset_index(drop=True)
    df["group"] = [PC.group_id(t, i) for t, i in zip(df.task, df.init)]
    for b, sub in df.groupby("bench"):   # every failure runs to the suite's step limit (refused failure saves it)
        lim = sub["T"].max()
        assert set(sub.loc[sub.fail == 1, "T"]) <= {lim}, (b, set(sub.loc[sub.fail == 1, "T"]), lim)
    todo = [(c, f) for c, f in zip(df.campaign, df.file) if not cache_path(c, f).exists()]
    print(f"[{time.strftime('%H:%M:%S')}] {len(df)} episodes ({dict(Counter(df.bench))}), {len(todo)} to extract",
          flush=True)
    errs = []
    if todo:
        with Pool(max(1, min(4, a.workers))) as pool:
            for f, e in pool.imap_unordered(one, todo, chunksize=8):
                if e:
                    errs.append((f, e))
    assert not errs, errs[:5]
    # ------------------------------------------------------------------ assemble
    H, P, G, pose_flat, pose_off = [], [], [], [], [0]
    pose_names, goal_info, frame_cos = {}, {}, []
    S_dims = {}
    xml_fix_max = 0.0
    for r in df.itertuples():
        with np.load(cache_path(r.campaign, r.file), allow_pickle=False) as z:
            assert int(z["version"]) == VERSION
            c = {k: z[k] for k in z.files}
        c["objs"] = [str(o) for o in c["objs"]]
        c["fixs"] = [str(f) for f in c["fixs"]]
        goal = json.loads(str(c["goal_json"]))
        pv, pn = pose_task_features(c)
        if r.task in pose_names:
            assert pose_names[r.task] == pn, r.task
        else:
            pose_names[r.task] = pn
            goal_info[r.task] = dict(instruction=str(c["instruction"]), goal=[
                dict(pred=g["pred"], moved=g["moved"], ref=g["ref"], ref_how=g["ref_how"]) for g in goal],
                objects=c["objs"], fixtures=c["fixs"])
        pose_flat.append(pv)
        pose_off.append(pose_off[-1] + len(pv))
        H.append(np.asarray(c["emb"], np.float16))
        G.append(generic_features(c, goal))
        P.append(plan_features(c, goal))
        d10 = np.asarray(c["chunk0"], np.float64)[0, :10, :3].sum(0)
        dd = c["eef9"] - c["cs0"][:3]
        frame_cos.append(float(d10 @ dd / (np.linalg.norm(d10) * np.linalg.norm(dd) + 1e-12)))
        S_dims[r.task] = len(pv)
        xml_fix_max = max(xml_fix_max, float(c["xml_fix"]))
    H = np.stack(H)
    G = np.stack(G)
    P = np.stack(P)
    pose_flat = np.concatenate(pose_flat)
    assert np.isfinite(P[:, [i for i, n in enumerate(PLAN) if n != "p_cos_tgt"]]).all()
    assert np.isfinite(pose_flat).all() and np.isfinite(H.astype(np.float32)).all()
    # ------------------------------------------------------------------ checks: exact replicates
    off = np.array(pose_off)
    checks = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), n_episodes=len(df), per_bench=dict(Counter(df.bench)),
                  xml_fixture_body_vs_fixture_pos_maxabs=xml_fix_max)
    assert xml_fix_max < 1e-5, xml_fix_max
    n_grp, n_pairs, pose_bad, hid_bad, plan_same, plan_mind = 0, 0, 0, 0, 0, np.inf
    hid_list = []
    rep_sets = defaultdict(list)
    for i, r in enumerate(df.itertuples()):
        if r.in_E:
            rep_sets[r.group].append(i)
    for g, idx in rep_sets.items():
        if len(idx) < 2:
            continue
        n_grp += 1
        i0 = idx[0]
        for j in idx[1:]:
            n_pairs += 1
            if not np.array_equal(pose_flat[off[i0]:off[i0 + 1]], pose_flat[off[j]:off[j + 1]]):
                pose_bad += 1
            if not np.array_equal(H[i0], H[j]):
                hid_bad += 1
                hid_list.append(dict(group=g, key=df.key[j], vs=df.key[i0],
                                     n_dims_diff=int((H[i0] != H[j]).sum()),
                                     l2=float(np.linalg.norm(H[i0].astype(np.float32) - H[j].astype(np.float32)))))
            dP = np.nanmax(np.abs(P[i0] - P[j]))
            plan_mind = min(plan_mind, float(dP))
            if dP == 0:
                plan_same += 1
    checks["exact_replicates"] = dict(groups_with_ge2=n_grp, pairs_vs_first=n_pairs, pose_not_identical=pose_bad,
                                      hidden_not_identical=hid_bad, plan_identical=plan_same,
                                      plan_min_maxabsdiff=plan_mind)
    # F-hidden: the first call is a GPU forward pass of the same observation; a non-identical replicate is accepted
    # only if it is rare (<= 1 % of pairs) and tiny against the scene-to-scene spread (L2 < 0.1 x the median distance
    # of a seed-0 initial state to its nearest other initial state of the same task); listed in feature_checks.json.
    for h in hid_list:
        t = df.task[df.key == h["key"]].iloc[0]
        s0 = np.flatnonzero(((df.task == t) & (df.seed == 0)).values)
        X = H[s0].astype(np.float32)
        Dm = np.linalg.norm(X[:, None] - X[None], axis=2)
        np.fill_diagonal(Dm, np.inf)
        h["task_median_nn_init_l2"] = float(np.median(Dm.min(1)))
        h["ratio"] = h["l2"] / h["task_median_nn_init_l2"]
    checks["exact_replicates"]["hidden_not_identical_list"] = hid_list
    print(json.dumps(checks["exact_replicates"]), flush=True)
    assert pose_bad == 0, checks["exact_replicates"]
    assert hid_bad <= 0.01 * n_pairs and all(h["ratio"] < 0.1 for h in hid_list), checks["exact_replicates"]
    assert plan_same == 0, checks["exact_replicates"]
    # shifted seed-1 twins: how often does F-pose differ (fixture shift) -- informative only
    nd, nt = 0, 0
    for g, sub in df[(df.exact_twin == 0)].groupby("group"):
        if len(sub) < 2 or not ((sub.seed == 0).any() and (sub.seed == 1).any()):
            continue
        i0, i1 = sub.index[sub.seed == 0][0], sub.index[sub.seed == 1][0]
        nt += 1
        nd += int(not np.array_equal(pose_flat[off[i0]:off[i0 + 1]], pose_flat[off[i1]:off[i1 + 1]]))
    checks["shifted_seed1_vs_seed0_pose_differs"] = dict(pairs=nt, differ=nd)
    fc = np.array(frame_cos)
    checks["frame_check_cos_plan10_vs_eef_disp10"] = dict(median=float(np.median(fc)), q10=float(np.percentile(fc, 10)),
                                                          frac_gt_0_5=float((fc > 0.5).mean()),
                                                          note="diagnostic only (uses eef after 10 executed steps): "
                                                               "action xyz axes = world axes if median ~ 1")
    gen_def = {}
    for t, sub in df.groupby("task"):
        Gi = G[sub.index]
        gen_def[t] = [n for k, n in enumerate(GENERIC) if np.isfinite(Gi[:, k]).all()]
        undefined = [n for k, n in enumerate(GENERIC) if not np.isfinite(Gi[:, k]).any()]
        partial = [n for k, n in enumerate(GENERIC) if np.isfinite(Gi[:, k]).any() and not np.isfinite(Gi[:, k]).all()]
        assert not partial, (t, partial)
        goal_info[t]["generic_undefined"] = undefined
        goal_info[t]["p_cos_tgt_defined"] = bool(np.isfinite(P[sub.index, PLAN.index("p_cos_tgt")]).all())
    checks["goal_resolution"] = goal_info
    df.drop(columns=["file"]).to_csv(PC.OUT / "episodes.csv.tmp", index=False)
    os.replace(PC.OUT / "episodes.csv.tmp", PC.OUT / "episodes.csv")
    tmp = PC.OUT / "features.tmp.npz"
    np.savez(tmp, keys=np.array(df.key, dtype=str), hidden=H, generic=G, plan=P, pose_flat=pose_flat, pose_off=off)
    os.replace(tmp, PC.OUT / "features.npz")
    PC.atomic_write_text(PC.OUT / "feature_names.json", json.dumps(dict(generic=GENERIC, plan=PLAN, pose=pose_names),
                                                                   indent=1))
    PC.atomic_write_text(PC.OUT / "feature_checks.json", json.dumps(checks, indent=1, default=float))
    print(json.dumps({k: v for k, v in checks.items() if k != "goal_resolution"}, indent=1, default=float))
    print(f"[{time.strftime('%H:%M:%S')}] features: {len(df)} episodes; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
