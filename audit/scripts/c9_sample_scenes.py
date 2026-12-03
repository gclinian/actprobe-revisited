"""[exp-C9P] Campaign-9 scene sampler + per-scene diagnostics (CPU only, no renderer, no policy).

  CUDA_VISIBLE_DEVICES="" python scripts/c9_sample_scenes.py sample --out data/smolvla_nominal/campaign9 [--tasks 0-9] [--workers 4]
  CUDA_VISIBLE_DEVICES="" python scripts/c9_sample_scenes.py bench  --out data/smolvla_nominal/campaign9 [--tasks 0-9] [--workers 4]

Procedure (see aprollout/c9_scene.py for the rationale): per LIBERO-10 task (canonical order, nominal_specs) and scene
(split in train 500 / test 100 / reserve 500, index), scene_seed = crc32(f"c9scene|{task_name}|{split}|{index}") % 2**31;
on a FRESH renderer-free LIBERO env with robosuite's default robot init noise (or one reused env when the task's env
has no property sampler, which makes a seeded hard reset history-independent; checked per task):
    np.random.seed(scene_seed); env.reset(); state = env.get_sim_state(); fixture poses = model body_pos / body_quat.
Outputs (sample):
  <out>/scenes/<task_name>.npy        float64 (1100, 1 + nq + nv): rows train 0..499, test 0..99, reserve 0..499
                                      (= the benchmark's init-state layout: env.get_sim_state() rows)
  <out>/scenes/<task_name>_meta.npz   split, index, seed, init (plan field), fixture names / pos / quat per row,
                                      model_body_pos / quat per row, sampler description (json)
  <out>/scene_diag/<task_name>.npz    diagnostics in a rollout-like env (initialization_noise None like the workers):
                                      env.reset() with an unrelated seed, install_scene, read-back differences
                                      (state, fixture body poses, all model body poses), object poses at the state,
                                      penetration depth per object, object xyz after env step 10 (first policy obs)
                                      and 50 (rest) of dummy actions
  bench: the same diagnostics for the task's 50 benchmark init states (fixtures from a reset seeded with the reset
  seed of the campaign-1 noise-seed-0 episode, i.e. as in a benchmark rollout; only the reset index differs)
  -> <out>/scene_diag/<task_name>__bench.npz
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
CHUNK = 110


def _init_worker():
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from aprollout import c9_simenv as E
    E.enable_nogl()


def _specs():
    from aprollout import nominal_specs as NS
    return NS.nominal_specs("libero_10")


def _scenes(task_name):
    from aprollout import c9_scene as C
    out = []
    for split in C.SPLIT_ORDER:
        for i in range(C.SPLITS[split]):
            out.append(dict(split=split, index=i, seed=C.scene_seed(task_name, split, i), init=C.scene_init(split, i)))
    return out


def _diag(env_chk, layout, state, fx, seed_reset):
    """install a scene in the rollout-like env and measure it."""
    import numpy as np
    from aprollout import c9_scene as C
    np.random.seed(seed_reset)
    env_chk.reset()
    e = C.inner(env_chk)
    if fx is None:  # benchmark state: fixtures as drawn by this reset
        fxi = C.fixture_info(env_chk)
        fx = (fxi["names"], fxi["pos"], fxi["quat"])
        env_chk.set_init_state(np.asarray(state, np.float64))
    else:
        C.install_scene(env_chk, state, *fx)
    got = np.asarray(env_chk.get_sim_state(), np.float64)
    fxa = C.fixture_info(env_chk)
    pose = C.poses_from_state(state, layout)
    pen = C.penetration(env_chk, layout)
    bp = np.array(e.sim.model.body_pos, np.float64); bq = np.array(e.sim.model.body_quat, np.float64)
    sd = C.settle_diag(env_chk, layout)
    return dict(readback_state=float(np.abs(got - state).max()),
                readback_fix_pos=float(np.abs(fxa["pos"] - np.asarray(fx[1])).max()) if len(fx[0]) else 0.0,
                readback_fix_quat=float(np.abs(fxa["quat"] - np.asarray(fx[2])).max()) if len(fx[0]) else 0.0,
                xyz=pose["xyz"], yaw=pose["yaw"], quat=pose["quat"], art=pose["art"], robot=pose["robot"], pen=pen,
                xyz_first_obs=sd["xyz_first_obs"], xyz_rest=sd["xyz_rest"], fix_pos=np.asarray(fx[1]),
                fix_quat=np.asarray(fx[2]), model_body_pos=bp, model_body_quat=bq)


def job_sample(args):
    tid, lo, hi, out = args
    import numpy as np
    from aprollout import c9_simenv as E
    from aprollout import c9_scene as C
    sp = _specs()[tid]
    name = sp["task_name"]
    scenes = _scenes(name)[lo:hi]
    t0 = time.time()
    env_s = E.make_env(sp["bddl"], initialization_noise=C.INIT_NOISE)
    reuse = not C.has_property_samplers(env_s)
    env_c = E.make_env(sp["bddl"], initialization_noise=None)  # rollout-like (workers: OffScreenRenderEnv, noise None)
    layout = C.object_layout(env_c)
    rows, diags = [], []
    for k, sc in enumerate(scenes):
        if not reuse and k > 0:
            env_s.close(); env_s = E.make_env(sp["bddl"], initialization_noise=C.INIT_NOISE)
        r = C.sample_scene(env_s, sc["seed"])
        rows.append(r)
        d = _diag(env_c, layout, r["state"], (r["fixture_names"], r["fixture_pos"], r["fixture_quat"]),
                  seed_reset=(sc["seed"] + 7919) % (2 ** 31))
        # every model body pose of the rollout-like env after install_scene == the sampling env's (nothing else differs)
        d["readback_body_pos"] = float(np.abs(d["model_body_pos"] - r["model_body_pos"]).max())
        d["readback_body_quat"] = float(np.abs(d["model_body_quat"] - r["model_body_quat"]).max())
        diags.append(d)
    # determinism: LAST scene of the job again on a FRESH env (for a reused env it was sampled after many resets)
    env_f = E.make_env(sp["bddl"], initialization_noise=C.INIT_NOISE)
    r0 = C.sample_scene(env_f, scenes[-1]["seed"])
    det = dict(state=float(np.abs(r0["state"] - rows[-1]["state"]).max()),
               body_pos=float(np.abs(r0["model_body_pos"] - rows[-1]["model_body_pos"]).max()))
    env_f.close(); env_s.close(); env_c.close()
    part = Path(out) / "_parts" / f"{name}__{lo:05d}.npz"
    part.parent.mkdir(parents=True, exist_ok=True)
    D = {k: np.stack([d[k] for d in diags]) for k in diags[0]}
    np.savez_compressed(part, states=np.stack([r["state"] for r in rows]),
                        fixture_pos=np.stack([r["fixture_pos"] for r in rows]),
                        fixture_quat=np.stack([r["fixture_quat"] for r in rows]),
                        fixture_names=np.array(rows[0]["fixture_names"], dtype=str),
                        model_body_pos=np.stack([r["model_body_pos"] for r in rows]),
                        model_body_quat=np.stack([r["model_body_quat"] for r in rows]),
                        split=np.array([s["split"] for s in scenes]), index=np.array([s["index"] for s in scenes]),
                        seed=np.array([s["seed"] for s in scenes], np.int64), init=np.array([s["init"] for s in scenes]),
                        reuse_env=np.array(reuse), det_state=np.array(det["state"]), det_body_pos=np.array(det["body_pos"]),
                        layout_json=np.array(json.dumps(dict(
                            objects=[o["name"] for o in layout["objects"]], skipped=layout["skipped"],
                            articulated=[a["name"] for a in layout["articulated"]], robot=[r["name"] for r in layout["robot"]],
                            nq=layout["nq"], nv=layout["nv"]))),
                        **{f"diag_{k}": v for k, v in D.items()})
    return f"{name} [{lo},{hi}) reuse_env={reuse} det={det} {time.time() - t0:.0f}s"


def job_bench(args):
    tid, out = args
    import numpy as np
    import torch
    from aprollout import c9_simenv as E
    from aprollout import c9_scene as C
    from aprollout import rollout_nominal as RN
    from vlafd import specs as S
    sp = _specs()[tid]
    name = sp["task_name"]
    st = np.asarray(torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False), np.float64)
    env_c = E.make_env(sp["bddl"], initialization_noise=None)
    layout = C.object_layout(env_c)
    diags = [_diag(env_c, layout, st[i], None, seed_reset=RN.reset_seed(sp["task"], 0, i)) for i in range(len(st))]
    env_c.close()
    D = {k: np.stack([d[k] for d in diags]) for k in diags[0]}
    p = Path(out) / "scene_diag" / f"{name}__bench.npz"
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p, states=st, layout_json=np.array(json.dumps(dict(
        objects=[o["name"] for o in layout["objects"]], skipped=layout["skipped"],
        articulated=[a["name"] for a in layout["articulated"]], robot=[r["name"] for r in layout["robot"]],
        nq=layout["nq"], nv=layout["nv"]))), **{f"diag_{k}": v for k, v in D.items()})
    return f"{name} bench {len(st)} states"


def merge(out: Path, specs, tids):
    import numpy as np
    from aprollout import c9_scene as C
    for tid in tids:
        name = specs[tid]["task_name"]
        parts = sorted((out / "_parts").glob(f"{name}__*.npz"))
        Z = [dict(np.load(p, allow_pickle=False)) for p in parts]
        cat = lambda k: np.concatenate([z[k] for z in Z])  # noqa: E731
        n = sum(C.SPLITS.values())
        states = cat("states")
        assert states.shape[0] == n, (name, states.shape)
        sc = _scenes(name)
        assert [s["seed"] for s in sc] == cat("seed").tolist() and [s["split"] for s in sc] == cat("split").tolist()
        (out / "scenes").mkdir(parents=True, exist_ok=True)
        (out / "scene_diag").mkdir(parents=True, exist_ok=True)
        np.save(out / "scenes" / f"{name}.npy", states)
        sampler = dict(
            procedure="fresh LIBERO ControlEnv (no renderer, use_camera_obs False) per scene, or one reused env when "
                      "the task has no property sampler; initialization_noise='default'; np.random.seed(scene_seed); "
                      "env.reset(); state = env.get_sim_state(); fixture poses = model body_pos/quat of fixture roots",
            scene_seed="crc32(f'c9scene|{task_name}|{split}|{index}') % 2**31", splits=C.SPLITS,
            row_order=C.SPLIT_ORDER, init_offset=C.INIT_OFFSET, reuse_env=bool(Z[0]["reuse_env"]),
            determinism_max_abs=dict(state=max(float(z["det_state"]) for z in Z),
                                     body_pos=max(float(z["det_body_pos"]) for z in Z)),
            created=time.strftime("%Y-%m-%d %H:%M:%S"))
        np.savez_compressed(out / "scenes" / f"{name}_meta.npz", split=cat("split"), index=cat("index"), seed=cat("seed"),
                            init=cat("init"), fixture_names=Z[0]["fixture_names"], fixture_pos=cat("fixture_pos"),
                            fixture_quat=cat("fixture_quat"), model_body_pos=cat("model_body_pos"),
                            model_body_quat=cat("model_body_quat"), sampler_json=np.array(json.dumps(sampler)),
                            layout_json=Z[0]["layout_json"])
        diag = {k: cat(k) for k in Z[0] if k.startswith("diag_")}
        np.savez_compressed(out / "scene_diag" / f"{name}.npz", split=cat("split"), index=cat("index"),
                            seed=cat("seed"), layout_json=Z[0]["layout_json"], **diag)
        print(f"merged {name}: {states.shape}, reuse_env={sampler['reuse_env']}, determinism {sampler['determinism_max_abs']}")


def parse_tasks(s):
    out = []
    for p in s.split(","):
        a, _, b = p.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def smoke(tid, n):
    """quick timing / sanity run of job_sample on the first n scenes of one task (writes into scratch/c9)."""
    out = RUN / "scratch/c9/smoke_sampler"
    print(job_sample((tid, 0, n, str(out))))
    import numpy as np
    z = np.load(sorted((out / "_parts").glob("*.npz"))[-1])
    for k in ["diag_readback_state", "diag_readback_fix_pos", "diag_readback_body_pos", "diag_readback_body_quat", "diag_pen"]:
        print(k, np.asarray(z[k]).max())


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        _init_worker(); smoke(int(sys.argv[2]), int(sys.argv[3])); return
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sample", "bench", "merge"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--tasks", default="0-9")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert a.workers <= 4, "at most 4 worker processes (lead's rule)"
    _init_worker()
    out = Path(a.out)
    tids = parse_tasks(a.tasks)
    specs = _specs()
    from aprollout import c9_scene as C
    n = sum(C.SPLITS.values())
    ctx = mp.get_context("spawn")
    if a.cmd == "sample":
        jobs = [(t, lo, min(lo + CHUNK, n), str(out)) for t in tids for lo in range(0, n, CHUNK)]
        with ctx.Pool(a.workers, initializer=_init_worker) as pool:
            for msg in pool.imap_unordered(job_sample, jobs):
                print(time.strftime("%H:%M:%S"), msg, flush=True)
        merge(out, specs, tids)
    elif a.cmd == "merge":
        merge(out, specs, tids)
    else:
        with ctx.Pool(a.workers, initializer=_init_worker) as pool:
            for msg in pool.imap_unordered(job_bench, [(t, str(out)) for t in tids]):
                print(time.strftime("%H:%M:%S"), msg, flush=True)


if __name__ == "__main__":
    main()
