"""Check a campaign directory written by aprollout.rollout_nominal.

  python -m aprollout.validate_campaign --campaign data/smolvla_nominal/validate [--replay 2] [--out json]

Per finished episode: file loads; array shapes consistent (T steps, K calls, B=6 rows, n_obj objects); success flag
== env's own success flag (`done` of env.step) at every step; per-call time; file size.
--replay N: for the first N episodes, rebuild the env, seed np.random with the logged reset seed, reset, set the init
state, settle, re-execute the LOGGED actions open loop (no policy) and compare fixture poses / sim states / success.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from aprollout.rollout_nominal import N_SAMPLES, SETTLE, read_jsonl


def check_file(camp: Path, rec: dict) -> dict:
    z = np.load(camp / rec["file"], allow_pickle=False)
    m = json.loads(str(z["meta_json"]))
    T, K = len(z["action"]), len(z["call_t"])
    B = 2 + N_SAMPLES
    n_obj = len(z["objects"])
    nq = z["sim_state"].shape[1]
    exp = {"action": (T, 7), "eef": (T, 3), "eef_quat": (T, 4), "grip": (T, 2), "obj_pos": (T, n_obj, 3),
           "obj_pos_f32": (T, n_obj, 3), "obj_quat": (T, n_obj, 4), "touch": (T, n_obj), "touch_l": (T, n_obj),
           "touch_r": (T, n_obj), "cond": (T, 1), "env_done": (T,), "sim_state": (T, nq),
           "sim_state_settled": (nq,), "sim_state_after_init": (nq,), "chunks": (K, B, 50, 7),
           "chunks_env": (K, B, 50, 7), "emb": (K, 2, 4, 960), "call_state": (K, 8), "infer_ms": (K,),
           "tasks": (B,), "fixture_pos": (len(z["fixture_names"]), 3), "fixture_quat": (len(z["fixture_names"]), 4),
           "model_body_pos": (len(z["body_names"]), 3), "model_body_quat": (len(z["body_names"]), 4)}
    bad = {k: (z[k].shape, v) for k, v in exp.items() if z[k].shape != v}
    ct = z["call_t"]
    calls_ok = bool(np.array_equal(ct, np.arange(0, T, 10)))
    succ = bool(z["cond"][:, 0].any())
    env_succ = bool(z["env_done"].any())
    # object pos from SceneTracker (float16) vs our float32 copy; eef quaternion unit norm
    pos_d = float(np.nanmax(np.abs(z["obj_pos"].astype(np.float32) - z["obj_pos_f32"]))) if n_obj else 0.0
    qn = float(np.abs(np.linalg.norm(z["obj_quat"], axis=-1) - 1).max()) if n_obj else 0.0
    # env-space chunk row 0 vs executed actions of the first `replan` steps of each call
    ex = np.stack([z["action"][t:t + 10] for t in ct[:-1]]) if K > 1 else None
    exd = float(np.abs(z["chunks_env"][:-1, 0, :10].astype(np.float32) - ex).max()) if ex is not None else 0.0
    return dict(key=rec["key"], bench=rec["bench"], T=T, max_steps=m["max_steps"], K=K, n_obj=n_obj, nq=nq,
                n_fix=len(z["fixture_names"]), shapes_ok=not bad, bad=bad, call_t_ok=calls_ok,
                success=succ, env_success=env_succ, rec_success=rec.get("success"),
                step_mismatch=int((z["cond"][:, 0] != z["env_done"]).sum()),
                ended_ok=(succ and z["cond"][-1, 0] and not z["cond"][:-1, 0].any()) or (not succ and T == m["max_steps"]),
                median_call_ms=float(np.median(z["infer_ms"])), mean_call_ms=float(np.mean(z["infer_ms"])),
                wall_s=rec.get("wall_s"), MB=(camp / rec["file"]).stat().st_size / 1e6,
                objpos16_vs_32=pos_d, quat_norm_err=qn, chunk_env_vs_action=exd,
                tasks=[str(t) for t in z["tasks"]])


def replay(camp: Path, rec: dict) -> dict:
    import torch
    from vlafd import rollout as R
    from vlafd import specs as S

    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv

    z = np.load(camp / rec["file"], allow_pickle=False)
    m = json.loads(str(z["meta_json"]))
    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / m["bddl"]), camera_heights=256, camera_widths=256)
    env.seed(123)
    env.reset()
    env.reset()  # different RNG history than the worker on purpose
    np.random.seed(m["reset_seed"])
    env.reset()
    mm = env.env.sim.model
    fix_d = float(np.abs(np.array(mm.body_pos) - z["model_body_pos"]).max())
    fixq_d = float(np.abs(np.array(mm.body_quat) - z["model_body_quat"]).max())
    # the seeded reset does not fully determine fixture placement (e.g. the microwave in KITCHEN_SCENE6 depends on
    # the env's reset history) -> inject the LOGGED body poses, as an offline replay would
    mm.body_pos[:] = z["model_body_pos"]; mm.body_quat[:] = z["model_body_quat"]
    init_states = torch.load(S.INIT_ROOT / m["init_file"], weights_only=False)
    env.set_init_state(init_states[m["init"]])
    d_init = float(np.abs(env.get_sim_state() - z["sim_state_after_init"]).max())
    for _ in range(SETTLE):
        env.step(R.DUMMY)
    d_settle = float(np.abs(env.get_sim_state() - z["sim_state_settled"]).max())
    sims, dones = [], []
    for a in z["action"].astype(np.float64):
        _, _, done, _ = env.step(a.tolist())
        sims.append(env.get_sim_state().astype(np.float32)); dones.append(bool(done))
    env.close()
    sims = np.stack(sims)
    dd = np.abs(sims - z["sim_state"])
    return dict(key=rec["key"], body_pos_maxdiff=fix_d, body_quat_maxdiff=fixq_d, init_state_maxdiff=d_init,
                settled_state_maxdiff=d_settle, simstate_maxdiff_first10=float(dd[:10].max()),
                simstate_maxdiff_all=float(dd.max()), done_equal=bool(np.array_equal(np.array(dones), z["env_done"])),
                replay_success=bool(any(dones)), logged_success=bool(z["env_done"].any()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--replay", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    camp = Path(args.campaign)
    recs = list({r["key"]: r for r in read_jsonl(camp / "episodes.jsonl")}.values())
    rows, errs = [], []
    for r in recs:
        if r.get("error"):
            errs.append(dict(key=r["key"], error=r["error"].strip().splitlines()[-1]))
            continue
        rows.append(check_file(camp, r))
    hdr = f"{'bench':15s} {'task (key)':58s} {'T':>4s}/{'max':>4s} {'K':>3s} succ env rec mism shapes callt end {'ms/call':>7s} {'wall':>6s} {'MB':>5s}"
    print(hdr)
    for x in rows:
        print(f"{x['bench']:15s} {x['key'][:58]:58s} {x['T']:4d}/{x['max_steps']:4d} {x['K']:3d} {int(x['success']):4d} "
              f"{int(x['env_success']):3d} {int(bool(x['rec_success'])):3d} {x['step_mismatch']:4d} {str(x['shapes_ok']):6s} "
              f"{str(x['call_t_ok']):5s} {str(x['ended_ok']):5s} {x['median_call_ms']:7.0f} {x['wall_s']:6.1f} {x['MB']:5.2f}")
    for x in rows:
        if x["bad"]:
            print("BAD SHAPES", x["key"], x["bad"])
    print("max |obj_pos f16 - f32|", max((x["objpos16_vs_32"] for x in rows), default=None),
          "| max quat-norm err", max((x["quat_norm_err"] for x in rows), default=None),
          "| max |chunks_env row0 - executed action|", max((x["chunk_env_vs_action"] for x in rows), default=None))
    print("row layout (tasks of first file):", rows[0]["tasks"] if rows else None)
    print("errors:", errs)
    rep = []
    for r in [r for r in recs if not r.get("error")][: args.replay]:
        rep.append(replay(camp, r))
        print("REPLAY", json.dumps(rep[-1]))
    if args.out:
        json.dump(dict(rows=rows, errors=errs, replay=rep), open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
