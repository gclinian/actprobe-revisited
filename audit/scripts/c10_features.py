"""[exp-C10P] Per-rollout features of campaign-10 base rollouts at a branch call c (Q53). CPU only, renderer-free.

  source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/c10_features.py --q 0.25      -> cache/c10/c10_features_q25.npz (+ _q50 for --q 0.5)
  nice -n 15 python -B scripts/c10_features.py --q 0.25 --check   causality / reconstruction checks only

Base rollouts = the continuation units of data/smolvla_nominal/campaign10/plan.jsonl at that branch time (376 at
q .25, 278 at q .50); records = the VALID GPU-1 records (method_own.valid / method_own.store; gpu == "1" asserted
there). Branch call c = 13 (q .25) / 25 (q .50); branch step 10 c. Only calls 0 .. c-1 and env steps 0 .. 10 c - 1 are
used: per-call arrays are cut to [:c] and per-step arrays to [:10 c] BEFORE any feature is computed (checked).

(a) STAC-Single at the branch: running max over calls 0 .. c-1 of the evaluation's saved per-call STAC-Single score
    (seen fold, results/method_own/eval/scores/stac_single.npz; = scripts/c10_analyze.py window_score).
(b) deployable feature set of all_gbt (src/method_own/variants.py AllGBT: FX.matrix(e, ("stac", "disp", "prop", "ev",
    "time")) + 8 hidden-state PCA components + 4 hidden-state dynamics), the row of call c - 1 of the truncated
    episode: 46 columns here (groups: stac = action-chunk / temporal-chunk-error statistics 9, disp = dispersion of the
    5 sampled chunks 10, prop = proprioception 8, ev = proprioceptive grasp events 18, time 1) + the hidden states of
    calls 0 .. c-1 (n, c, 2880) for the fold-internal PCA (8) + hs_dyn (4) done by scripts/c10_regress.py exactly as
    HsBase (mu / sd / PCA fitted on the training rollouts' calls only) -> 58 columns in the model.
(c) PRIVILEGED simulator state at step s = 10 c - 1 (the last step before the branch call; the branch call observes
    the state after it), 93 columns, from the record's per-step arrays and from a renderer-free LIBERO env of the
    task into which the record's compiled model body poses and its sim state at s are written (set_state_from_flattened
    + forward; nothing is simulated forward): see SLOT / ART / EEF / OTH / GOAL. Reconstruction is checked per rollout:
    the recorded obj_pos_f32[s] (body_xpos after env.step) lags the recorded qpos by one physics substep (positions
    are computed before mj_step integrates; |difference| = |v| x 0.002 s, measured), so the check compares it with the
    reconstructed position moved back by v x 0.002 s. Features use the reconstructed (qpos-consistent) positions.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
C10 = RUN / "data/smolvla_nominal/campaign10"
OUT = RUN / "cache/c10"
GROUPS_B = ("stac", "disp", "prop", "ev", "time")
DT = 0.05  # control period (control_freq 20)
TASKS = None  # filled from nominal_specs order


def bases_at(q: float, plan_path: Path = C10 / "plan.jsonl") -> list[dict]:
    seen, out = set(), []
    for l in open(plan_path):
        it = json.loads(l)
        if it["branch_q"] != q or it["control"] or it["base_key"] in seen:
            continue
        seen.add(it["base_key"])
        out.append(dict(base_key=it["base_key"], task=it["task"], task_id=it["task_id"], scene=it["scene"],
                        role=it["pair_role"], success=bool(it["base_success"]), T=it["base_T"],
                        n_calls=it["base_n_calls"], base_file=it["base_file"], campaign=it["base_campaign"],
                        init=it["init"], branch_call=it["branch_call"], branch_step=it["branch_step"]))
    return out


# ------------------------------------------------------------------ (a)
def feat_a(bases, c):
    import c10_analyze as A
    recs = {b["base_key"]: dict(campaign=b["campaign"], task=b["task"], init=b["init"], n_calls=b["n_calls"]) for b in bases}
    sc = A.seen_fold_scores("stac_single", recs)
    q = c / 50
    v = []
    for b in bases:
        w, cut = A.window_score(sc[b["base_key"]], q)
        assert cut == c, (cut, c)
        v.append(w)
    return np.array(v)[:, None], ["stac_single_window"]


# ------------------------------------------------------------------ (b)
PER_STEP = ("s_cmd", "s_width", "s_eef")


def truncate(e: dict, c: int) -> dict:
    """episode dict of the feature store cut to calls 0 .. c-1 / steps 0 .. 10 c - 1 (nothing later survives)."""
    K = e["n_calls"]
    out = {}
    for k, v in e.items():
        if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == K and k not in PER_STEP:
            out[k] = v[:c]
        elif k in PER_STEP:
            out[k] = v[:10 * c]
        else:
            out[k] = v
    out["n_calls"] = c
    out["length"] = c
    out.pop("label", None)
    out.pop("attempts", None)
    return out


def feat_b(bases, c):
    from method_own import featx as FX
    from method_own import store as ST
    X, H = [], []
    for b in bases:
        e = ST.episode(b["base_key"])
        et = truncate(e, c)
        M = FX.matrix(et, GROUPS_B)
        assert M.shape[0] == c
        X.append(M[c - 1])
        H.append(ST.hidden(b["base_key"])[:c].astype(np.float16))
    return np.array(X), FX.names(GROUPS_B), np.stack(H)


def check_b_causal(bases, c, n=20):
    """row c-1 of the truncated episode == row c-1 of the full episode (featx rows are causal) -> True/False."""
    from method_own import featx as FX
    from method_own import store as ST
    ok = True
    for b in bases[:n]:
        e = ST.episode(b["base_key"])
        a = FX.matrix(truncate(e, c), GROUPS_B)[c - 1]
        f = FX.matrix(e, GROUPS_B)[c - 1]
        ok &= bool(np.allclose(a, f, equal_nan=True, rtol=0, atol=1e-12))
    return ok


# ------------------------------------------------------------------ (c)
SLOT = ["present", "px", "py", "pz", "vx", "vy", "vz", "ang_speed", "dz0", "dx0", "dy0", "disp0", "lifted",
        "d_eef", "rel_eef_x", "rel_eef_y", "rel_eef_z", "d_goal", "to_goal_x", "to_goal_y", "to_goal_z", "dxy_goal",
        "touch", "touch_l", "touch_r", "grasp", "touch_steps10", "subgoal", "tilt"]
ART = ["art_present", "art_qpos", "art_subgoal"]
EEF = ["eef_x", "eef_y", "eef_z", "eef_vx", "eef_vy", "eef_vz", "eef_speed10", "eef_qw", "eef_qx", "eef_qy", "eef_qz",
       "grip_width", "grip_q0", "grip_q1", "grip_dwidth10"]
OTH = ["oth_maxdisp0", "oth_n_disp2cm", "oth_touch_any", "oth_maxspeed"]
GOAL = ["n_subgoals_true", "frac_subgoals_true", "full_goal"]


def names_c(tasks):
    return ([f"s1_{n}" for n in SLOT] + [f"s2_{n}" for n in SLOT] + ART + EEF + OTH + GOAL +
            [f"task_{i}" for i in range(len(tasks))])


def goal_roles(goal: list[str]):
    """goal objects (first argument of in / on, in goal order, <= 2) with their target; articulated predicates."""
    slots, art = [], None
    for g in goal:
        tok = g.split()
        if tok[0] in ("in", "on") and len(tok) == 3:
            if tok[1] not in [s[0] for s in slots]:
                slots.append((tok[1], tok[2], g))
        elif tok[0] in ("turnon", "turnoff", "open", "close") and len(tok) == 2:
            art = (tok[1], g)
    assert len(slots) <= 2
    return slots, art


def tilt(qwxyz):
    w, x, y, z = qwxyz
    zz = 1 - 2 * (x * x + y * y)  # z-component of the body z-axis in world
    return float(math.acos(max(-1.0, min(1.0, zz))))


class Recon:
    """renderer-free env of one task; writes a record's model body poses + a sim state and forwards."""

    def __init__(self, spec):
        from aprollout import c9_simenv as E
        self.env = E.make_env(spec["bddl"], initialization_noise=None)
        self.env.seed(0)
        self.env.reset()
        self.inner = self.env.env
        self.m = self.inner.sim.model
        self.spec = spec

    def load(self, z, state):
        m = self.m
        names = [m.body_id2name(i) or "" for i in range(m.nbody)]
        assert names == [str(x) for x in z["body_names"]], "body names differ from the record"
        m.body_pos[:] = np.asarray(z["model_body_pos"], np.float64)
        m.body_quat[:] = np.asarray(z["model_body_quat"], np.float64)
        self.inner.sim.set_state_from_flattened(np.asarray(state, np.float64))
        self.inner.sim.forward()

    def pos(self, name):
        return np.array(self.inner.object_states_dict[name].get_geom_state()["pos"], np.float64)

    def pred(self, g):
        try:
            return float(bool(self.inner._eval_predicate(g.split())))
        except Exception:
            return float("nan")

    def qvel6(self, obj):
        m = self.m
        bid = self.inner.obj_body_id[obj]
        j = int(m.body_jntadr[bid])
        if j < 0 or int(m.jnt_type[j]) != 0:  # 0 = free joint
            return np.full(6, np.nan)
        d = int(m.jnt_dofadr[j])
        return np.array(self.inner.sim.data.qvel[d:d + 6], np.float64)

    def joint_q(self, name):
        st = self.inner.object_states_dict[name]
        if getattr(st, "object_state_type", "") == "site":
            st = self.inner.object_states_dict[st.parent_name]
        try:
            q = st.get_joint_state()
            return float(q[0]) if len(q) else float("nan")
        except Exception:
            return float("nan")


def feat_c_one(rc: Recon, z: dict, c: int, task_index: int, n_tasks: int):
    """z: the record's arrays ALREADY cut to steps 0 .. s (s = 10 c - 1) and calls 0 .. c-1; returns (vector, check)."""
    s = 10 * c - 1
    T = len(z["action"])
    assert T == s + 1, (T, s)
    goal = rc.spec["candidates"][0]["goal"]
    slots, art = goal_roles(goal)
    objs = [str(o) for o in z["objects"]]
    oi = {o: k for k, o in enumerate(objs)}
    # t = 0 (settled state, before the first action)
    rc.load(z, z["sim_state_settled"])
    p0 = {o: rc.pos(o) for o in objs}
    # step s
    rc.load(z, z["sim_state"][s])
    # recorded body_xpos lags the recorded qpos by one physics substep (mj_step computes positions before it integrates;
    # measured: |difference| = |v| x 0.002 s exactly), so compare with the reconstructed position moved back by v dt_sim
    lag = []
    for k, o in enumerate(objs):
        v6 = rc.qvel6(o)
        back = rc.pos(o) - (np.nan_to_num(v6[:3]) * 0.002)
        lag.append(np.abs(back - np.asarray(z["obj_pos_f32"][s, k], np.float64)))
    chk = float(np.nanmax(np.array(lag)))
    eef = np.asarray(z["eef"][s], np.float64)
    touch, tl, tr = (np.asarray(z[k]) for k in ("touch", "touch_l", "touch_r"))
    v = []
    for j in range(2):
        if j >= len(slots):
            v += [0.0] + [np.nan] * (len(SLOT) - 1)
            continue
        o, tgt, g = slots[j]
        k = oi[o]
        p = rc.pos(o)
        qv = rc.qvel6(o)
        d0 = p - p0[o]
        gp = rc.pos(tgt)
        quat = np.asarray(z["obj_quat"][s, k], np.float64)  # (w, x, y, z) from MuJoCo body_xquat
        v += [1.0, *p, *qv[:3], float(np.linalg.norm(qv[3:])), d0[2], d0[0], d0[1], float(np.linalg.norm(d0)),
              float(d0[2] > 0.02), float(np.linalg.norm(eef - p)), *(p - eef), float(np.linalg.norm(gp - p)), *(gp - p),
              float(np.linalg.norm((gp - p)[:2])), float(touch[s, k]), float(tl[s, k]), float(tr[s, k]),
              float(tl[s, k] and tr[s, k]), float(touch[max(0, s - 9):s + 1, k].sum()), rc.pred(g), tilt(quat)]
    if art is None:
        v += [0.0, np.nan, np.nan]
    else:
        v += [1.0, rc.joint_q(art[0]), rc.pred(art[1])]
    E = np.asarray(z["eef"], np.float64)
    G = np.asarray(z["grip"], np.float64)
    ve = (E[s] - E[s - 1]) / DT
    sp10 = float(np.mean(np.linalg.norm(np.diff(E[s - 10:s + 1], axis=0), axis=1)) / DT)
    eq = np.asarray(z["eef_quat"][s], np.float64)  # robosuite obs order (x, y, z, w)
    wdt = G[:, 0] - G[:, 1]
    v += [*E[s], *ve, sp10, eq[3], eq[0], eq[1], eq[2], wdt[s], G[s, 0], G[s, 1], wdt[s] - wdt[s - 10]]
    goal_objs = {sl[0] for sl in slots}
    oth = [o for o in objs if o not in goal_objs]
    if oth:
        dsp = [float(np.linalg.norm(rc.pos(o) - p0[o])) for o in oth]
        spd = [float(np.linalg.norm(rc.qvel6(o)[:3])) for o in oth]
        v += [max(dsp), float(sum(d > 0.02 for d in dsp)), float(any(touch[s, oi[o]] for o in oth)), float(np.nanmax(spd))]
    else:
        v += [0.0, 0.0, 0.0, 0.0]
    sg = [rc.pred(g) for g in goal]
    v += [float(np.nansum(sg)), float(np.nansum(sg)) / len(goal), float(np.asarray(z["cond"])[s, 0])]
    oh = np.zeros(n_tasks)
    oh[task_index] = 1
    v += list(oh)
    return np.array(v, np.float64), chk


def cut_record(z: dict, c: int) -> dict:
    """record arrays cut to calls 0 .. c-1 and steps 0 .. 10 c - 1 (static arrays kept)."""
    K, T = len(z["call_t"]), len(z["action"])
    s1 = 10 * c
    out = {}
    for k, v in z.items():
        if k in ("call_t", "chunks", "chunks_env", "attn", "emb", "infer_ms", "call_state"):
            out[k] = v[:c]
        elif isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T and k not in ("objects", "body_names",
                                                                                         "fixture_names"):
            out[k] = v[:s1]
        else:
            out[k] = v
    return out


def feat_c(bases, c, specs):
    from method_own import valid as V
    tasks = [sp["task"] for sp in specs]
    recs = {}
    for cc in (1, 2):
        for r in V.records(cc):
            recs[r["key"]] = r
    X, chks, by_task = [], [], {}
    for b in bases:
        by_task.setdefault(b["task"], []).append(b)
    rows = {}
    for t, lst in by_task.items():
        sp = next(s for s in specs if s["task"] == t)
        rc = Recon(sp)
        for b in lst:
            with V.load_episode(recs[b["base_key"]]) as zz:
                z = {k: zz[k] for k in zz.files}
            zc = cut_record(z, c)
            rows[b["base_key"]], ck = feat_c_one(rc, zc, c, tasks.index(t), len(tasks))
            chks.append((b["base_key"], ck))
        rc.env.close()
    X = np.stack([rows[b["base_key"]] for b in bases])
    ck = dict(chks)
    return X, names_c(tasks), np.array([ck[b["base_key"]] for b in bases])  # in base order


def build(q: float, bases=None):
    from aprollout import c9_simenv as E
    E.enable_nogl()
    from aprollout import nominal_specs as NS
    specs = NS.nominal_specs("libero_10")
    bases = bases or bases_at(q)
    c = bases[0]["branch_call"]
    assert all(b["branch_call"] == c and b["T"] > b["branch_step"] for b in bases)
    t0 = time.time()
    Xa, na = feat_a(bases, c)
    Xb, nb, H = feat_b(bases, c)
    Xc, nc, chk = feat_c(bases, c, specs)
    return dict(bases=bases, c=c, Xa=Xa, names_a=na, Xb=Xb, names_b=nb, H=H, Xc=Xc, names_c=nc, recon_maxabs=chk,
                wall_s=time.time() - t0)


def save(F, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = dict(bases=F["bases"], c=F["c"], names_a=F["names_a"], names_b=F["names_b"], names_c=F["names_c"],
                created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), wall_s=F["wall_s"])
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, meta_json=np.array(json.dumps(meta)), Xa=F["Xa"], Xb=F["Xb"], Xc=F["Xc"], H=F["H"],
                        recon_maxabs=F["recon_maxabs"])
    os.replace(tmp, path)


def load(path):
    z = np.load(path, allow_pickle=False)
    meta = json.loads(str(z["meta_json"]))
    return dict(meta, Xa=z["Xa"], Xb=z["Xb"], Xc=z["Xc"], H=z["H"], recon_maxabs=z["recon_maxabs"])


def checks(q):
    """causality of (b); reconstruction of (c); predicate evaluation from stored states (full goal false at s for
    every running base, true at the last step of every successful base)."""
    from aprollout import c9_simenv as E
    E.enable_nogl()
    from aprollout import nominal_specs as NS
    from method_own import valid as V
    specs = NS.nominal_specs("libero_10")
    bases = bases_at(q)
    c = bases[0]["branch_call"]
    out = dict(q=q, c=c, b_causal=check_b_causal(bases, c, n=len(bases)))
    recs = {r["key"]: r for cc in (1, 2) for r in V.records(cc)}
    full_s, full_end, n_succ = [], [], 0
    # (c) computed from records cut at s vs from the full record must be identical (no later step can enter)
    diffs = []
    for t in sorted({b["task"] for b in bases}):
        sp = next(s for s in specs if s["task"] == t)
        rc = Recon(sp)
        goal = sp["candidates"][0]["goal"]
        for b in [x for x in bases if x["task"] == t]:
            with V.load_episode(recs[b["base_key"]]) as zz:
                z = {k: zz[k] for k in zz.files}
            zc = cut_record(z, c)
            v1, _ = feat_c_one(rc, zc, c, 0, 10)
            # same arrays but with every step after s overwritten by garbage: features must not change
            zg = {k: (np.array(v, copy=True) if isinstance(v, np.ndarray) else v) for k, v in z.items()}
            for k in ("sim_state", "obj_pos_f32", "obj_quat", "eef", "eef_quat", "grip", "touch", "touch_l", "touch_r", "cond", "action"):
                zg[k][10 * c:] = zg[k][10 * c:][::-1] if zg[k].dtype == bool else zg[k][10 * c:] * 0 + 7
            v2, _ = feat_c_one(rc, cut_record(zg, c), c, 0, 10)
            diffs.append(bool(np.array_equal(v1, v2, equal_nan=True)))
            rc.load(z, z["sim_state"][10 * c - 1])
            full_s.append(all(rc.pred(g) == 1.0 for g in goal))
            if b["success"]:
                n_succ += 1
                rc.load(z, z["sim_state"][-1])
                full_end.append(all(rc.pred(g) == 1.0 for g in goal))
        rc.env.close()
    out.update(c_ignores_later_steps=all(diffs), n=len(diffs), full_goal_true_at_branch=int(sum(full_s)),
               full_goal_true_at_success_end=int(sum(full_end)), n_success=n_succ)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", type=float, required=True, choices=[0.25, 0.5])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    assert os.environ.get("CUDA_VISIBLE_DEVICES") == ""
    if a.check:
        print(json.dumps(checks(a.q)))
        return
    F = build(a.q)
    p = OUT / f"c10_features_q{int(a.q * 100)}.npz"
    save(F, p)
    print(f"{len(F['bases'])} bases, c = {F['c']}: (a) {F['Xa'].shape[1]}, (b) {F['Xb'].shape[1]} + hs {F['H'].shape}, "
          f"(c) {F['Xc'].shape[1]}; reconstruction max abs {F['recon_maxabs'].max():.2e}; {F['wall_s']:.0f} s -> {p}")


if __name__ == "__main__":
    main()
