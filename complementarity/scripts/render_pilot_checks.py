"""W2a pilot checks of the image restoration (comp.render). Results go to $COMP_WORK/out/01_rendering/.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py align        # CPU: (a) index alignment, (c) scene identity
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>                # GPU steps below (tools/gpu_status.sh)
  $COMP_PY -B complementarity/scripts/render_frames.py --set pilot --workers 4   # the 100 pilot frame files
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py live         # (b) live open-loop equivalence
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py throughput   # (e) frames per second, 1 / 4 / 8 workers
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py sheets       # (d) contact sheets (from the frame files)
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py summary      # gates + estimate -> summary.json / .md
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py drift --tag <label>      # CPU: is the replay exact on this host?
  $COMP_PY -B complementarity/scripts/render_pilot_checks.py hostcheck --tag <label>  # GPU: re-render the 100 pilot
                                                     # episodes here and compare with the frame files

Pilot set: comp.render.pilot_episodes() = initial states 0-4 of the 10 LIBERO-10 tasks (50 scenes), noise seeds 1 and 2.

(a) Index alignment. For every call i < min(n_calls, 25): the 8-d proprioception reproduced by the renderer (guarded
    replay, the observation returned by env.step) versus the recorded call_state (also for anchor="always"); and, for comparison, the
    end-effector position / gripper opening of the PLAIN restored recorded states sim_state[call_t-2], [call_t-1],
    [call_t] (written into the simulator + mj_forward). Also the data-level identity eef[call_t-1] == call_state.
(b) Live equivalence. Environment built as the rollout did, the logged initial state, the recorded actions replayed
    open loop with nothing re-anchored (a separate plain loop; it shares make_env / load_scene with the renderer,
    so it is NOT independent of the scene loading, only of the anchoring logic); the images handed to the policy at every call are
    compared with the frame files, and the replayed states with the recorded ones. Images of anchor="always" and of
    plain restoration (sim_state[call_t-1] + mj_forward) are compared too, to show what those methods would give.
(c) Scene identity. Fixture / body positions of the restored scene versus the logged ones; tracked object positions
    of restored states versus obj_pos_f32; displacement a fresh reset would have given without the logged poses.
(d) Contact sheets: 6 episodes, both cameras at calls 0, 6, 12, 18, 24.
(e) Throughput with 1, 4 and 8 worker processes; time and disk estimate for the 3,000 episodes.
Host checks (added after the independent audit found that the replay is exact only on some hosts):
  drift      CPU only (no renderer): replay the pilot episodes (or --set l10) on this host and record per episode
             n_anchored and the max |replayed - recorded| qpos; tells whether render_frames.py would accept them.
  hostcheck  GPU: re-render the pilot episodes on this host / GPU and compare with the frame files (rendered on the
             rollout host); per episode the image differences next to n_anchored, so it shows whether the
             render_frames.py guard (refuse settle_err != 0, n_anchored > 0 or qpos drift > 1e-6) removes every
             episode whose images differ.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from comp import render as R

OUT = Path(os.environ.get("COMP_WORK", "")) / "out/01_rendering"
FRAMES = Path(os.environ.get("COMP_WORK", "")) / "frames"
SHEET_CALLS = [0, 6, 12, 18, 24]


def load(ep) -> dict:
    with np.load(ep["path"], allow_pickle=False) as zf:
        return {k: zf[k] for k in zf.files}


def meta(z) -> dict:
    return json.loads(str(z["meta_json"]))


def short(task: str) -> str:
    return task.split("/", 1)[-1]


def dump_json(p: Path, obj):
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=float))
    os.replace(tmp, p)


def obj_body_ids(model, objects) -> list[int]:
    """Root body of each tracked object (same rule as vlafd.rollout.SceneTracker._resolve_root)."""
    names = [model.body_id2name(i) or "" for i in range(model.nbody)]
    parent = np.array(model.body_parentid)

    def root(b):
        while parent[b] > 0:
            b = parent[b]
        return b

    out = []
    for o in objects:
        if o in names:
            out.append(names.index(o))
            continue
        roots = [root(b) for b in range(model.nbody) if names[b].startswith(o)]
        out.append(Counter(roots).most_common(1)[0][0] if roots else -1)
    return out


# ------------------------------------------------------------------ (a) + (c): CPU
def _align_one(ep) -> tuple[list[dict], dict]:
    z = load(ep)
    m = meta(z)
    r = _align_one.cache.get(m["bddl"])
    if r is None:
        for old in _align_one.cache.values():
            old.close()
        _align_one.cache.clear()
        r = _align_one.cache[m["bddl"]] = R.EpisodeRenderer(m["bddl"], cameras=False)
    # (c) scene identity, on a fresh hard reset BEFORE the logged poses are written: what a reset alone would give
    r.env.reset()
    mdl = r.sim.model
    fresh_pos = np.array(mdl.body_pos).copy()
    alw = r.render_episode(z, images=False, anchor="always")
    out = r.render_episode(z, images=False)  # load_scene inside writes the logged poses, then the guarded replay
    mdl = r.sim.model
    S = np.asarray(z["sim_state"], np.float64)
    ct = np.asarray(z["call_t"], int)
    cs = np.asarray(z["call_state"], np.float64)
    eef, grip = np.asarray(z["eef"], np.float64), np.asarray(z["grip"], np.float64)
    settled = np.asarray(z["sim_state_settled"], np.float64)

    def rec_state(t):  # recorded state after policy step t (t = -1: after the settle steps)
        return settled if t == -1 else (S[t] if 0 <= t < len(S) else None)

    rows = []
    for i in range(out["diag"]["n"]):
        t = int(ct[i])
        row = dict(key=ep["key"], task_id=ep["task_id"], init=ep["init"], seed=ep["seed"], call=i, call_t=t,
                   repro_pos=float(np.abs(out["obs_state"][i, :3] - cs[i, :3]).max()),
                   repro_rot=float(np.abs(out["obs_state"][i, 3:6] - cs[i, 3:6]).max()),
                   repro_grip=float(np.abs(out["obs_state"][i, 6:8] - cs[i, 6:8]).max()),
                   always_pos=float(np.abs(alw["obs_state"][i, :3] - cs[i, :3]).max()),
                   always_grip=float(np.abs(alw["obs_state"][i, 6:8] - cs[i, 6:8]).max()),
                   sample_substep=int(out["sample_substep"][i]))
        row["data_eef_eq"] = float(np.abs(eef[t - 1] - cs[i, :3]).max()) if t >= 1 else np.nan
        row["data_grip_eq"] = float(np.abs(grip[t - 1] - cs[i, 6:8]).max()) if t >= 1 else np.nan
        for off, name in ((-2, "m2"), (-1, "m1"), (0, "p0")):
            # offsets relative to call_t: m2 = sim_state[call_t-2], m1 = sim_state[call_t-1], p0 = sim_state[call_t]
            x = rec_state(t + off)
            if x is None:
                row[f"plain_{name}_pos"] = np.nan
                row[f"plain_{name}_grip"] = np.nan
                continue
            p, g = r.fk(x)
            row[f"plain_{name}_pos"] = float(np.abs(p - cs[i, :3]).max())
            row[f"plain_{name}_grip"] = float(np.abs(g - cs[i, 6:8]).max())
        # robot speed around the call: end-effector displacement over the env step that produced the observation
        if t >= 2:
            row["eef_step_motion"] = float(np.linalg.norm(eef[t - 1] - eef[t - 2]))
        elif t == 0:
            row["eef_step_motion"] = 0.0
        else:
            row["eef_step_motion"] = np.nan
        rows.append(row)
    # (c) scene identity after load_scene (replay finished; model poses are static)
    names = [str(x) for x in z["body_names"]]
    fx = [str(x) for x in z["fixture_names"]]
    inner = r.env.env
    fid = [mdl.body_name2id(inner.fixtures_dict[k].root_body) for k in fx]
    fix_model = float(np.abs(np.array([mdl.body_pos[b] for b in fid]) - z["fixture_pos"]).max()) if fx else 0.0
    body_model = float(np.abs(np.array(mdl.body_pos) - z["model_body_pos"]).max())
    bq_model = float(np.abs(np.array(mdl.body_quat) - z["model_body_quat"]).max())
    # world positions of fixture roots after restoring a state (xpos), vs logged fixture_pos (parents are the world)
    r.set_state(S[0])
    r.sim.forward()
    xpos = np.array(r.sim.data.body_xpos)
    fix_world = float(np.abs(np.array([xpos[b] for b in fid]) - z["fixture_pos"]).max()) if fx else 0.0
    # tracked objects: restored recorded states at the call steps vs obj_pos_f32 recorded with them
    objs = [str(o) for o in z["objects"]]
    bids = obj_body_ids(mdl, objs)
    opos = np.asarray(z["obj_pos_f32"], np.float64)
    # obj_pos_f32[t] was read from data.body_xpos right after env.step, i.e. the kinematics computed at the start of
    # the last physics sub-step (MuJoCo does not recompute kinematics after integrating). Objects at rest match
    # exactly; an object in motion differs by one sub-step of motion. Step 0 is reported separately because in some
    # scenes objects are still falling after the 10 settle steps.
    # For every (call step, object): err = |restored - recorded| and the distance the object moves in one physics
    # sub-step (|linear velocity of its free joint| * dt, from the recorded qvel). At rest both must be ~0.
    obj_err, obj_err_t0, n_obj, n_exact, n_explained, worst_unexpl = 0.0, 0.0, 0, 0, 0, 0.0
    dt = float(mdl.opt.timestep)
    dof = [int(mdl.jnt_dofadr[mdl.body_jntadr[b]]) if b >= 0 and mdl.body_jntnum[b] > 0 and
           int(mdl.jnt_type[mdl.body_jntadr[b]]) == 0 else -1 for b in bids]
    for t in [int(x) for x in ct[: out["diag"]["n"]] if x < len(S)]:
        r.set_state(S[t])
        r.sim.forward()
        xp = np.array(r.sim.data.body_xpos)
        qv = np.array(r.sim.data.qvel)
        for k, b in enumerate(bids):
            if b >= 0 and np.isfinite(opos[t, k]).all():
                e = float(np.abs(xp[b] - opos[t, k]).max())
                step = float(np.linalg.norm(qv[dof[k]:dof[k] + 3]) * dt) if dof[k] >= 0 else 0.0
                n_obj += 1
                n_exact += e <= 1e-5
                ok = e <= 1e-5 or e <= 2 * step + 1e-5
                n_explained += ok
                if not ok:
                    worst_unexpl = max(worst_unexpl, e)
                if t == 0:
                    obj_err_t0 = max(obj_err_t0, e)
                else:
                    obj_err = max(obj_err, e)
    fresh = float(np.abs(fresh_pos - z["model_body_pos"]).max())
    fresh_fix = float(np.abs(np.array([fresh_pos[b] for b in fid]) - z["fixture_pos"]).max()) if fx else 0.0
    scene = dict(key=ep["key"], task_id=ep["task_id"], init=ep["init"], seed=ep["seed"], n_fixtures=len(fx),
                 n_bodies=len(names), n_objects=len(objs), fixture_pos_model_err=fix_model,
                 fixture_pos_world_err=fix_world, body_pos_err=body_model, body_quat_err=bq_model,
                 obj_pos_err=obj_err, obj_pos_err_step0=obj_err_t0, n_obj_checks=n_obj, n_obj_exact=n_exact,
                 n_obj_explained=n_explained, obj_err_unexplained_max=worst_unexpl, fresh_reset_body_disp=fresh, fresh_reset_fixture_disp=fresh_fix,
                 settle_err=out["diag"]["settle_err"], n_anchored=out["diag"]["n_anchored"],
                 track_qpos_err_max=out["diag"]["track_qpos_err_max"],
                 always_onestep_qpos_err_max=float(alw["track"][1:].max()) if len(alw["track"]) > 1 else 0.0,
                 always_onestep_qpos_err_median=float(np.median(alw["track"][1:])) if len(alw["track"]) > 1 else 0.0)
    return rows, scene


_align_one.cache = {}


def _align_worker(ep):
    try:
        return _align_one(ep)
    except Exception:
        import traceback

        return None, dict(key=ep["key"], error=traceback.format_exc())


def cmd_align(args):
    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    eps = R.pilot_episodes()
    rows, scenes = [], []
    t0 = time.time()
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for k, (rr, sc) in enumerate(pool.imap_unordered(_align_worker, eps)):
            if rr is None:
                raise RuntimeError(sc["error"])
            rows += rr
            scenes.append(sc)
            if (k + 1) % 20 == 0:
                print(f"[{time.strftime('%H:%M:%S')}] {k + 1}/{len(eps)} episodes ({time.time() - t0:.0f} s)", flush=True)
    calls = pd.DataFrame(rows).sort_values(["task_id", "init", "seed", "call"])
    calls.to_csv(OUT / "align_calls.csv", index=False, float_format="%.3e")
    sc = pd.DataFrame(scenes).sort_values(["task_id", "init", "seed"])
    sc.to_csv(OUT / "scene_identity.csv", index=False, float_format="%.3e")
    # summary
    mov = calls["eef_step_motion"] > args.moving
    s = dict(n_episodes=len(sc), n_calls=len(calls), n_moving_calls=int(mov.sum()), moving_threshold_m=args.moving,
             repro_pos_max=calls.repro_pos.max(), repro_grip_max=calls.repro_grip.max(), repro_rot_max=calls.repro_rot.max(),
             data_eef_eq_max=calls.data_eef_eq.max(), data_grip_eq_max=calls.data_grip_eq.max(),
             sample_substeps=dict(Counter(calls.sample_substep.astype(int))))
    for name in ("m2", "m1", "p0"):
        s[f"plain_{name}_pos_max"] = calls[f"plain_{name}_pos"].max()
        s[f"plain_{name}_pos_median"] = calls[f"plain_{name}_pos"].median()
        s[f"plain_{name}_pos_min_moving"] = calls.loc[mov, f"plain_{name}_pos"].min()
        s[f"plain_{name}_pos_median_moving"] = calls.loc[mov, f"plain_{name}_pos"].median()
        s[f"plain_{name}_frac_le_1e-4"] = float((calls[f"plain_{name}_pos"] <= 1e-4).mean())
        s[f"plain_{name}_grip_max"] = calls[f"plain_{name}_grip"].max()
    s["ratio_min_moving_neighbor_over_repro"] = float(
        (calls.loc[mov, ["plain_m2_pos", "plain_m1_pos", "plain_p0_pos"]].min(axis=1) /
         calls.loc[mov, "repro_pos"].clip(lower=1e-9)).min())
    s["always_pos_max"] = calls.always_pos.max()
    s["always_grip_max"] = calls.always_grip.max()
    s["gate_a_repro_pos_le_1e-4"] = bool(calls.repro_pos.max() <= 1e-4)
    s["gate_a_repro_grip_le_1e-4"] = bool(calls.repro_grip.max() <= 1e-4)
    ratio = (calls.loc[mov, ["plain_m2_pos", "plain_m1_pos", "plain_p0_pos"]].min(axis=1) /
             calls.loc[mov, "repro_pos"].clip(lower=1e-9))
    s["ratio_moving_neighbor_over_repro_median"] = float(ratio.median())
    s["n_moving_calls_ratio_lt_10"] = int((ratio < 10).sum())
    s["gate_a_neighbors_larger_when_moving"] = bool((ratio > 1).all())
    s["repro_pos_quantiles"] = {q: float(calls.repro_pos.quantile(q)) for q in (0.5, 0.99, 0.999)}
    s["repro_grip_quantiles"] = {q: float(calls.repro_grip.quantile(q)) for q in (0.5, 0.99, 0.999)}
    s["scene"] = dict(fixture_pos_model_err_max=sc.fixture_pos_model_err.max(),
                      fixture_pos_world_err_max=sc.fixture_pos_world_err.max(), body_pos_err_max=sc.body_pos_err.max(),
                      body_quat_err_max=sc.body_quat_err.max(), obj_pos_err_max=sc.obj_pos_err.max(), obj_pos_err_step0_max=sc.obj_pos_err_step0.max(),
                      n_obj_checks=int(sc.n_obj_checks.sum()), n_obj_exact=int(sc.n_obj_exact.sum()),
                      n_obj_explained_by_substep_motion=int(sc.n_obj_explained.sum()),
                      obj_err_unexplained_max=sc.obj_err_unexplained_max.max(),
                      fresh_reset_body_disp_median=sc.fresh_reset_body_disp.median(),
                      fresh_reset_body_disp_max=sc.fresh_reset_body_disp.max(),
                      fresh_reset_fixture_disp_max=sc.fresh_reset_fixture_disp.max(),
                      n_episodes_with_fixtures=int((sc.n_fixtures > 0).sum()),
                      settle_err_max=sc.settle_err.max(), n_anchored_total=int(sc.n_anchored.sum()),
                      track_qpos_err_max=sc.track_qpos_err_max.max(),
                      always_onestep_qpos_err_max=sc.always_onestep_qpos_err_max.max(),
                      always_onestep_qpos_err_median=sc.always_onestep_qpos_err_median.median())
    dump_json(OUT / "align_summary.json", s)
    print(json.dumps(s, indent=1, default=float))


# ------------------------------------------------------------------ (b) live equivalence: GPU
LIVE_EPISODES = [(0, 0, 1), (0, 3, 2), (2, 1, 1), (2, 4, 2), (5, 2, 1), (5, 0, 2), (8, 3, 1), (8, 1, 2)]  # task, init, seed


def cmd_live(args):
    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    eps = {(e["task_id"], e["init"], e["seed"]): e for e in R.pilot_episodes()}
    rows, srows = [], []
    for tid, init, seed in LIVE_EPISODES:
        ep = eps[(tid, init, seed)]
        z = load(ep)
        m = meta(z)
        fr_p = FRAMES / f"{ep['stem']}.npz"
        assert fr_p.exists(), f"render the pilot first: {fr_p}"
        with np.load(fr_p) as f:
            fa, fw, fct = f["agent"], f["wrist"], f["call_t"]
        n = len(fct)
        t0 = time.time()
        # environment as the rollout built it (vlafd.rollout / aprollout.rollout_nominal): OffScreenRenderEnv 256x256,
        # env.seed(seed), env.reset(); logged fixture / body poses (instead of re-drawing them from the seeded reset);
        # set_init_state(logged state after set_init_state); 10 settle steps; then the recorded actions, open loop.
        env = R.make_env(m["bddl"], cameras=True)
        env.seed(seed)
        R.load_scene(env, z)
        obs = None
        for _ in range(R.SETTLE):
            obs, _, _, _ = env.step(R.DUMMY)
        S = np.asarray(z["sim_state"], np.float64)
        A = np.asarray(z["action"], np.float64)
        ct = [int(x) for x in fct]
        sim = env.env.sim
        nq = sim.model.nq
        settle_err = float(np.abs(np.asarray(sim.get_state().flatten())[1:] - z["sim_state_settled"][1:]).max())
        live_imgs = {}
        state_err = []
        for t in range(ct[-1] + 1):
            if t in ct:
                live_imgs[t] = R.policy_images(obs)
            if t == ct[-1]:
                break
            env.env.done = False
            obs, _, _, _ = env.step(A[t].tolist())
            x = np.asarray(sim.get_state().flatten(), np.float64)
            state_err.append(float(np.abs(x[1:1 + nq] - S[t, 1:1 + nq]).max()))
        state_err = np.array(state_err)
        # plain restoration of the recorded state sim_state[call_t-1] (no re-simulation), images via the same sensors
        R.load_scene(env, z)
        plain = {}
        for t in ct:
            x = np.asarray(z["sim_state_settled"], np.float64) if t == 0 else S[t - 1]
            sim = env.env.sim
            sim.set_state_from_flattened(x)
            sim.forward()
            env.env._post_process()
            o = env.env._get_observations(force_update=True)
            plain[t] = R.policy_images(o)
        env.close()
        r = R.EpisodeRenderer(m["bddl"], cameras=True)
        alw = r.render_episode(z, anchor="always")
        r.close()
        for i, t in enumerate(ct):
            la, lw = live_imgs[t]
            pa, pw = plain[t]
            aa, aw = alw["agent"][i], alw["wrist"][i]
            se = float(state_err[:t].max()) if t > 0 else 0.0
            rows.append(dict(key=ep["key"], task_id=tid, init=init, seed=seed, call=i, call_t=t,
                             state_err_before_call=se,
                             agent_maxdiff=int(np.abs(la.astype(int) - fa[i]).max()),
                             agent_meandiff=float(np.abs(la.astype(int) - fa[i]).mean()),
                             agent_frac_diff=float((la != fa[i]).any(-1).mean()),
                             wrist_maxdiff=int(np.abs(lw.astype(int) - fw[i]).max()),
                             wrist_meandiff=float(np.abs(lw.astype(int) - fw[i]).mean()),
                             wrist_frac_diff=float((lw != fw[i]).any(-1).mean()),
                             always_agent_maxdiff=int(np.abs(la.astype(int) - aa).max()),
                             always_agent_meandiff=float(np.abs(la.astype(int) - aa).mean()),
                             always_agent_frac_diff=float((la != aa).any(-1).mean()),
                             always_wrist_maxdiff=int(np.abs(lw.astype(int) - aw).max()),
                             always_wrist_meandiff=float(np.abs(lw.astype(int) - aw).mean()),
                             always_wrist_frac_diff=float((lw != aw).any(-1).mean()),
                             plain_agent_maxdiff=int(np.abs(la.astype(int) - pa).max()),
                             plain_agent_meandiff=float(np.abs(la.astype(int) - pa).mean()),
                             plain_wrist_maxdiff=int(np.abs(lw.astype(int) - pw).max()),
                             plain_wrist_meandiff=float(np.abs(lw.astype(int) - pw).mean())))
        first_dev = {thr: (int(np.argmax(state_err > thr)) if (state_err > thr).any() else None) for thr in (1e-9, 1e-6, 1e-4)}
        srows.append(dict(key=ep["key"], task_id=tid, init=init, seed=seed, n_calls=n, steps=len(state_err),
                          settle_err=settle_err, state_err_max=float(state_err.max()),
                          first_step_err_gt_1e9=first_dev[1e-9], first_step_err_gt_1e6=first_dev[1e-6],
                          first_step_err_gt_1e4=first_dev[1e-4], wall_s=time.time() - t0))
        print(f"[{time.strftime('%H:%M:%S')}] {ep['key']}: state err max {state_err.max():.2e}, "
              f"agent maxdiff {max(r['agent_maxdiff'] for r in rows[-n:])}, "
              f"wrist maxdiff {max(r['wrist_maxdiff'] for r in rows[-n:])}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "live_calls.csv", index=False, float_format="%.4g")
    sd = pd.DataFrame(srows)
    sd.to_csv(OUT / "live_episodes.csv", index=False, float_format="%.4g")
    s = dict(n_episodes=len(sd), n_tasks=int(sd.task_id.nunique()), n_calls=len(df),
             settle_err_max=sd.settle_err.max(), open_loop_state_err_max=sd.state_err_max.max(),
             agent_maxdiff_max=int(df.agent_maxdiff.max()), wrist_maxdiff_max=int(df.wrist_maxdiff.max()),
             agent_meandiff_max=df.agent_meandiff.max(), wrist_meandiff_max=df.wrist_meandiff.max(),
             agent_frac_diff_max=df.agent_frac_diff.max(), wrist_frac_diff_max=df.wrist_frac_diff.max(),
             n_calls_identical=int(((df.agent_maxdiff == 0) & (df.wrist_maxdiff == 0)).sum()),
             always_agent_maxdiff_max=int(df.always_agent_maxdiff.max()),
             always_wrist_maxdiff_max=int(df.always_wrist_maxdiff.max()),
             always_agent_meandiff_max=df.always_agent_meandiff.max(),
             always_wrist_meandiff_max=df.always_wrist_meandiff.max(),
             always_agent_frac_diff_max=df.always_agent_frac_diff.max(),
             always_wrist_frac_diff_max=df.always_wrist_frac_diff.max(),
             plain_agent_maxdiff_max=int(df.plain_agent_maxdiff.max()), plain_wrist_maxdiff_max=int(df.plain_wrist_maxdiff.max()),
             plain_agent_meandiff_median=df.plain_agent_meandiff.median(),
             plain_wrist_meandiff_median=df.plain_wrist_meandiff.median(),
             plain_agent_meandiff_max=df.plain_agent_meandiff.max(),
             plain_wrist_meandiff_max=df.plain_wrist_meandiff.max())
    dump_json(OUT / "live_summary.json", s)
    print(json.dumps(s, indent=1, default=float))


# ------------------------------------------------------------------ (d) contact sheets
def cmd_sheets(args):
    from PIL import Image, ImageDraw, ImageFont
    import matplotlib

    OUT.mkdir(parents=True, exist_ok=True)
    eps = [e for e in R.pilot_episodes() if e["n_calls"] >= 25]
    rng = np.random.default_rng(20261215)
    pick, used = [], set()
    # 3 successes and 3 failures from 6 different tasks
    for want in (1, 0, 1, 0, 1, 0):
        cand = [e for e in eps if e["success"] == want and e["task_id"] not in used]
        e = cand[int(rng.integers(len(cand)))]
        pick.append(e)
        used.add(e["task_id"])
    fp = Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"
    f1, f2 = ImageFont.truetype(str(fp), 15), ImageFont.truetype(str(fp), 13)
    sz = 192
    index = []
    for k, e in enumerate(pick):
        with np.load(FRAMES / f"{e['stem']}.npz") as f:
            ag, wr, ct = f["agent"], f["wrist"], f["call_t"]
        W, H = 64 + sz * len(SHEET_CALLS), 46 + 2 * sz + 20
        img = Image.new("RGB", (W, H), "white")
        dr = ImageDraw.Draw(img)
        lab = "SUCCESS" if e["success"] else "FAILURE"
        dr.text((6, 4), f"{short(e['task'])}", fill=(0, 0, 0), font=f1)
        dr.text((6, 24), f"init {e['init']}  seed {e['seed']}  outcome: {lab}  ({e['n_calls']} calls)",
                fill=(0, 120, 0) if e["success"] else (200, 0, 0), font=f2)
        for j, c in enumerate(SHEET_CALLS):
            x = 64 + j * sz
            dr.text((x + 4, H - 18), f"call {c} (step {int(ct[c])})", fill=(0, 0, 0), font=f2)
            img.paste(Image.fromarray(ag[c]).resize((sz, sz), Image.BILINEAR), (x, 46))
            img.paste(Image.fromarray(wr[c]).resize((sz, sz), Image.BILINEAR), (x, 46 + sz))
        dr.text((4, 46 + sz // 2), "agent", fill=(0, 0, 0), font=f2)
        dr.text((4, 46 + sz + sz // 2), "wrist", fill=(0, 0, 0), font=f2)
        name = f"sheet_{k + 1}_task{e['task_id']}_init{e['init']}_seed{e['seed']}.png"
        img.save(OUT / name, optimize=True)
        index.append(dict(png=name, key=e["key"], task=short(e["task"]), success=e["success"],
                          kb=(OUT / name).stat().st_size / 1e3))
        print(index[-1])
    dump_json(OUT / "sheets_index.json", index)


# ------------------------------------------------------------------ (e) throughput: GPU
def _tp_work(ep):
    import comp.render as RR

    t0 = time.time()
    with np.load(ep["path"], allow_pickle=False) as zf:
        z = {k: zf[k] for k in zf.files}
    m = meta(z)
    r = _tp_work.cache.get(m["bddl"])
    if r is None:
        for old in _tp_work.cache.values():
            old.close()
        _tp_work.cache.clear()
        r = _tp_work.cache[m["bddl"]] = RR.EpisodeRenderer(m["bddl"], cameras=True)
    out = r.render_episode(z)
    tmp = Path(os.environ["COMP_WORK"]) / "cache/tmp" / f"tp_{os.getpid()}.npz"
    np.savez_compressed(tmp, agent=out["agent"], wrist=out["wrist"], call_idx=out["call_idx"], call_t=out["call_t"],
                        key=np.array(ep["key"]))
    nb = tmp.stat().st_size
    tmp.unlink()
    return dict(n=int(out["diag"]["n"]), bytes=nb, s=time.time() - t0)


_tp_work.cache = {}


def cmd_throughput(args):
    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    eps = R.pilot_episodes()
    rows = []
    for w in args.worker_counts:
        k = args.per_worker * w
        # a slice that spans several tasks like the real job (the list is sorted by task)
        sel = [eps[(j * 7) % len(eps)] for j in range(k)]
        sel.sort(key=lambda e: (e["task_id"], e["init"], e["seed"]))
        t0 = time.time()
        with mp.get_context("spawn").Pool(w, initializer=R.write_libero_config) as pool:
            res = list(pool.imap_unordered(_tp_work, sel))
        el = time.time() - t0
        n = sum(r["n"] for r in res)
        rows.append(dict(workers=w, episodes=len(sel), calls=n, images=2 * n, wall_s=el, calls_per_s=n / el,
                         images_per_s=2 * n / el, calls_per_s_per_worker=n / el / w,
                         images_per_s_per_worker=2 * n / el / w, mean_episode_s=float(np.mean([r["s"] for r in res])),
                         bytes_per_call=sum(r["bytes"] for r in res) / n))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(OUT / "throughput.csv", index=False, float_format="%.4g")


# ------------------------------------------------------------------ re-render check on another host / GPU
def cmd_crossgpu(args):
    """Re-render pilot episodes in memory on the current host / GPU and compare with the frame files (which were
    rendered on the GPU named in crossgpu_<tag>.json of the pilot). Run this on the host picked for the full job."""
    import subprocess

    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    gpu = subprocess.run(["nvidia-smi", "-i", os.environ["CUDA_VISIBLE_DEVICES"], "--query-gpu=name",
                          "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    eps = {(e["task_id"], e["init"], e["seed"]): e for e in R.pilot_episodes()}
    rows = []
    r, cur = None, None
    for tid, init, seed in LIVE_EPISODES[: args.n_cross]:
        ep = eps[(tid, init, seed)]
        z = load(ep)
        m = meta(z)
        if cur != m["bddl"]:
            if r is not None:
                r.close()
            r, cur = R.EpisodeRenderer(m["bddl"], cameras=True), m["bddl"]
        out = r.render_episode(z)
        with np.load(FRAMES / f"{ep['stem']}.npz") as f:
            fa, fw = f["agent"], f["wrist"]
        for cam, a, b in (("agent", out["agent"], fa), ("wrist", out["wrist"], fw)):
            d = np.abs(a.astype(int) - b)
            rows.append(dict(key=ep["key"], camera=cam, maxdiff=int(d.max()), meandiff=float(d.mean()),
                             frac_diff=float((d > 0).any(-1).mean())))
    if r is not None:
        r.close()
    df = pd.DataFrame(rows)
    res = dict(gpu=gpu, n_episodes=args.n_cross, maxdiff=int(df.maxdiff.max()), meandiff_max=df.meandiff.max(),
               frac_diff_max=df.frac_diff.max(), identical=bool((df.maxdiff == 0).all()))
    dump_json(OUT / f"crossgpu_{args.tag}.json", res)
    print(json.dumps(res, indent=1, default=float))


# ------------------------------------------------------------------ host checks (after the audit)
def _drift_work(ep):
    import comp.render as RR

    try:
        with np.load(ep["path"], allow_pickle=False) as zf:
            z = {k: zf[k] for k in zf.files}
        m = meta(z)
        r = _drift_work.cache.get(m["bddl"])
        if r is None:
            for old in _drift_work.cache.values():
                old.close()
            _drift_work.cache.clear()
            r = _drift_work.cache[m["bddl"]] = RR.EpisodeRenderer(m["bddl"], cameras=False)
        d = r.render_episode(z, images=False)["diag"]
        return dict(key=ep["key"], task_id=ep["task_id"], init=ep["init"], seed=ep["seed"], n=d["n"],
                    settle_err=d["settle_err"], n_anchored=d["n_anchored"], first_anchored=d["first_anchored"],
                    track_qpos_err_max=d["track_qpos_err_max"], pos_err_max=d["pos_err_max"],
                    grip_err_max=d["grip_err_max"])
    except Exception:
        import traceback

        return dict(key=ep["key"], error=traceback.format_exc())


_drift_work.cache = {}


def _accept(r, exact_tol):
    return bool(r["settle_err"] == 0 and r["n_anchored"] == 0 and r["track_qpos_err_max"] <= exact_tol)


def cmd_drift(args):
    """CPU only. No GPU variables needed (ControlEnv without renderer)."""
    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    eps = R.pilot_episodes() if args.set == "pilot" else R.l10_episodes()
    if args.limit:
        eps = eps[: args.limit]
    t0 = time.time()
    with mp.get_context("spawn").Pool(args.workers, initializer=R.write_libero_config) as pool:
        rows = list(pool.imap(_drift_work, eps, chunksize=1))
    errs = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    df = pd.DataFrame(rows)
    df["accepted"] = [_accept(r, args.exact_tol) for r in rows]
    df.to_csv(OUT / f"drift_{args.tag}.csv", index=False, float_format="%.4g")
    res = dict(tag=args.tag, set=args.set, n_episodes=len(df), n_errors=len(errs), wall_s=time.time() - t0,
               exact_tol=args.exact_tol, settle_err_max=float(df.settle_err.max()),
               n_episodes_settle_exact=int((df.settle_err == 0).sum()),
               n_episodes_anchored=int((df.n_anchored > 0).sum()), n_anchors_total=int(df.n_anchored.sum()),
               track_qpos_err_max=float(df.track_qpos_err_max.max()),
               track_qpos_err_max_accepted=float(df.track_qpos_err_max[df.accepted].max()) if df.accepted.any() else None,
               n_accepted=int(df.accepted.sum()), pos_err_max=float(df.pos_err_max.max()),
             n_not_anchored=int((df.n_anchored == 0).sum()),
             track_qpos_err_max_not_anchored=float(df.track_qpos_err_max[df.n_anchored == 0].max())
             if (df.n_anchored == 0).any() else None,
               cpu_model=_cpu_model())
    dump_json(OUT / f"drift_{args.tag}.json", res)
    print(json.dumps(res, indent=1, default=float))
    for e in errs:
        print("ERROR", e["key"], e["error"].strip().splitlines()[-1])


def _cpu_model() -> str:
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return ""


def _hostcheck_work(ep):
    import comp.render as RR

    try:
        with np.load(ep["path"], allow_pickle=False) as zf:
            z = {k: zf[k] for k in zf.files}
        m = meta(z)
        r = _hostcheck_work.cache.get(m["bddl"])
        if r is None:
            for old in _hostcheck_work.cache.values():
                old.close()
            _hostcheck_work.cache.clear()
            r = _hostcheck_work.cache[m["bddl"]] = RR.EpisodeRenderer(m["bddl"], cameras=True)
        out = r.render_episode(z)
        d = out["diag"]
        with np.load(FRAMES / f"{ep['stem']}.npz") as f:
            fa, fw = f["agent"], f["wrist"]
        row = dict(key=ep["key"], task_id=ep["task_id"], init=ep["init"], seed=ep["seed"], n=d["n"],
                   settle_err=d["settle_err"], n_anchored=d["n_anchored"],
                   track_qpos_err_max=d["track_qpos_err_max"], pos_err_max=d["pos_err_max"])
        for cam, a, b in (("agent", out["agent"], fa), ("wrist", out["wrist"], fw)):
            dd = np.abs(a.astype(np.int16) - b.astype(np.int16))
            row[f"{cam}_maxdiff"] = int(dd.max())
            row[f"{cam}_meandiff"] = float(dd.mean())
            row[f"{cam}_frac_px_diff"] = float((dd > 0).any(-1).mean())
            row[f"{cam}_calls_over2"] = int((dd.reshape(len(dd), -1).max(1) > 2).sum())
        return row
    except Exception:
        import traceback

        return dict(key=ep["key"], error=traceback.format_exc())


_hostcheck_work.cache = {}


def cmd_hostcheck(args):
    """GPU. Re-render the pilot episodes on this host and GPU and compare with the stored frame files."""
    import subprocess

    OUT.mkdir(parents=True, exist_ok=True)
    R.write_libero_config()
    gpu = subprocess.run(["nvidia-smi", "-i", os.environ["CUDA_VISIBLE_DEVICES"], "--query-gpu=name",
                          "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    eps = R.pilot_episodes()
    if args.limit:
        eps = eps[: args.limit]
    t0 = time.time()
    with mp.get_context("spawn").Pool(args.workers, initializer=R.write_libero_config) as pool:
        rows = list(pool.imap(_hostcheck_work, eps, chunksize=1))
    errs = [r for r in rows if "error" in r]
    df = pd.DataFrame([r for r in rows if "error" not in r])
    df["accepted"] = [_accept(r, args.exact_tol) for r in df.to_dict("records")]
    df["maxdiff"] = df[["agent_maxdiff", "wrist_maxdiff"]].max(1)
    df.to_csv(OUT / f"hostcheck_{args.tag}.csv", index=False, float_format="%.4g")
    acc, rej = df[df.accepted], df[~df.accepted]
    res = dict(tag=args.tag, gpu=gpu, cpu_model=_cpu_model(), n_episodes=len(df), n_errors=len(errs),
               wall_s=time.time() - t0, exact_tol=args.exact_tol, noise_levels=args.noise,
               n_accepted=len(acc), n_refused=len(rej),
               accepted_maxdiff=int(acc.maxdiff.max()) if len(acc) else None,
               accepted_meandiff_max=float(acc[["agent_meandiff", "wrist_meandiff"]].max().max()) if len(acc) else None,
               accepted_frac_px_diff_max=float(acc[["agent_frac_px_diff", "wrist_frac_px_diff"]].max().max()) if len(acc) else None,
               accepted_episodes_over_noise=int((acc.maxdiff > args.noise).sum()),
               refused_maxdiff=int(rej.maxdiff.max()) if len(rej) else None,
               refused_episodes_over_noise=int((rej.maxdiff > args.noise).sum()),
               n_anchors_total=int(df.n_anchored.sum()), pos_err_max=float(df.pos_err_max.max()),
               settle_err_max=float(df.settle_err.max()), n_settle_exact=int((df.settle_err == 0).sum()),
               not_anchored_maxdiff=int(df.maxdiff[df.n_anchored == 0].max()) if (df.n_anchored == 0).any() else None)
    res["guard_ok"] = bool(res["accepted_episodes_over_noise"] == 0)
    dump_json(OUT / f"hostcheck_{args.tag}.json", res)
    print(json.dumps(res, indent=1, default=float))
    for e in errs:
        print("ERROR", e["key"], e["error"].strip().splitlines()[-1])


# ------------------------------------------------------------------ summary + estimate
def cmd_summary(args):
    eps = R.l10_episodes()
    total_calls = int(sum(min(e["n_calls"], R.N_CALLS_MAX) for e in eps))
    man = [json.loads(l) for l in open(FRAMES / "manifest.jsonl") if l.strip()]
    pilot_keys = {e["key"] for e in R.pilot_episodes()}
    pm = [m for m in man if m["key"] in pilot_keys and not m.get("recovered")]
    pilot_bytes = sum(m["bytes"] for m in pm)
    pilot_calls = sum(m["n"] for m in pm)
    tp = pd.read_csv(OUT / "throughput.csv")
    est = dict(l10_episodes=len(eps), total_calls=total_calls, total_images=2 * total_calls,
               pilot_episodes_in_manifest=len(pm), pilot_calls=pilot_calls, pilot_bytes=pilot_bytes,
               bytes_per_call=pilot_bytes / max(pilot_calls, 1),
               disk_estimate_gb=total_calls * pilot_bytes / max(pilot_calls, 1) / 1e9, disk_budget_gb=40)
    for _, r in tp.iterrows():
        est[f"hours_with_{int(r.workers)}_workers"] = total_calls / r.calls_per_s / 3600
    est["pilot_manifest_pos_err_max"] = max(m["pos_err_max"] for m in pm) if pm else None
    est["pilot_manifest_grip_err_max"] = max(m["grip_err_max"] for m in pm) if pm else None
    est["pilot_sample_substeps"] = sorted({s for m in pm for s in m["sample_substeps"]})
    dump_json(OUT / "estimate.json", est)
    print(json.dumps(est, indent=1, default=float))
    # objects still falling at the first policy call: per task, episodes of noise seed 0 in which a tracked object
    # moves more than 1 cm between policy steps 0 and 9 (recorded obj_pos_f32)
    rows = []
    for e in eps:
        if e["seed"] != 0:
            continue
        with np.load(e["path"]) as zf:
            o = zf["obj_pos_f32"]
            objs = [str(x) for x in zf["objects"]]
        d = np.nanmax(np.abs(o[9] - o[0]), axis=1)
        rows.append(dict(task_id=e["task_id"], task=short(e["task"]), moving=int((d > 0.01).any()),
                         objects=";".join(objs[k] for k in np.flatnonzero(d > 0.01))))
    df = pd.DataFrame(rows)
    g = df.groupby(["task_id", "task"]).agg(episodes=("moving", "size"), with_falling_object=("moving", "sum"),
                                            objects=("objects", lambda x: ";".join(sorted({o for v in x for o in v.split(";") if o})))).reset_index()
    g.to_csv(OUT / "settling_objects.csv", index=False)
    print(g.to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["align", "live", "sheets", "throughput", "crossgpu", "summary", "drift",
                                    "hostcheck"])
    ap.add_argument("--tag", default="pilot_gpu", help="crossgpu / drift / hostcheck: label in the output file name "
                                                       "(use 'serverA_gpu1' style labels, never host names)")
    ap.add_argument("--set", default="pilot", choices=["pilot", "l10"], help="drift: episodes to replay")
    ap.add_argument("--limit", type=int, default=0, help="drift / hostcheck: only the first N episodes")
    ap.add_argument("--exact_tol", type=float, default=1e-6, help="drift / hostcheck: render_frames.py guard")
    ap.add_argument("--noise", type=int, default=2, help="hostcheck: max grey-level difference counted as noise")
    ap.add_argument("--n_cross", type=int, default=4, help="crossgpu: number of episodes")
    ap.add_argument("--workers", type=int, default=8, help="CPU processes for align")
    ap.add_argument("--moving", type=float, default=1e-3,
                    help="a call counts as 'robot moving' if the end effector moved more than this (m) over the env "
                         "step that produced the observation")
    ap.add_argument("--worker_counts", type=int, nargs="+", default=[1, 4, 8])
    ap.add_argument("--per_worker", type=int, default=3)
    args = ap.parse_args()
    if args.cmd in ("live", "throughput", "crossgpu", "hostcheck"):
        assert os.environ.get("CUDA_VISIBLE_DEVICES") not in (None, "") and \
            os.environ.get("MUJOCO_EGL_DEVICE_ID") == os.environ["CUDA_VISIBLE_DEVICES"], "set the GPU variables"
    dict(align=cmd_align, live=cmd_live, sheets=cmd_sheets, throughput=cmd_throughput, crossgpu=cmd_crossgpu,
         summary=cmd_summary, drift=cmd_drift, hostcheck=cmd_hostcheck)[args.cmd](args)


if __name__ == "__main__":
    main()
