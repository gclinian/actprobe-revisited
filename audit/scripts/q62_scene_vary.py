"""[exp-Q62] Item 5 inputs for Q62b (CPU only, renderer-free LIBERO env, no policy, no rollout):

(1) What the benchmark's initial scenes vary, per suite and task:
    objects    the 50 benchmark init states (<task>.pruned_init, torch.load as LIBERO does): per movable object the sd of
               its xyz over the 50 states (mm) and of its yaw (deg); articulated joints' sd
    fixtures   not in the init state (drawn by the rollout's own reset): taken from the campaign-1 rollouts' recorded
               scene arrays (feature store, scene_fixture_pos of noise seed 0 over the 50 inits): per fixture the sd of
               its position (mm); and the seed-0 / seed-1 displacement of the same init (max |d|, mm)
(2) Campaign-9 scene sampler on the other suites (CPU dry check): aprollout.c9_scene.sample_scene on a fresh ControlEnv
    with initialization_noise="default", 5 scenes (seeds = c9_scene.scene_seed(task, "reserve", 9000 + i)) for the FIRST
    task of each suite: does it run, and what varies across the 5 sampled scenes (objects, fixtures)
(3) Campaign 10's measured rate (read-only: data/smolvla_nominal/campaign10/episodes.jsonl, launches.txt): finished
    episodes, wall span, episodes per hour, env steps per hour; campaign-1 mean env steps per episode per suite.
Output: scratch/q62/scene_vary.json
  source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/q62_scene_vary.py
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["MUJOCO_GL"] = "disable"

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from multiprocessing import get_context  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]


def suite_job(bench):
    from aprollout import c9_simenv as SE
    SE.enable_nogl()
    import torch
    from aprollout import c9_scene as C
    from aprollout import nominal_specs as NS
    from vlafd import specs as S
    out = {}
    specs = NS.nominal_specs(bench)
    for k, sp in enumerate(specs):
        st = np.asarray(torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False), np.float64)
        env = SE.make_env(sp["bddl"], initialization_noise=None)
        lay = C.object_layout(env)
        P = [C.poses_from_state(st[i], lay) for i in range(len(st))]
        xyz = np.stack([p["xyz"] for p in P])          # (N, n_obj, 3)
        yaw = np.stack([p["yaw"] for p in P])
        art = np.stack([p["art"] for p in P]) if len(lay["articulated"]) else np.zeros((len(st), 0))
        obj = {o["name"]: dict(xyz_sd_mm=(1000 * xyz[:, j].std(0)).round(2).tolist(),
                               xy_sd_mm=float(1000 * np.sqrt(xyz[:, j, 0].var() + xyz[:, j, 1].var())),
                               yaw_sd_deg=float(np.degrees(np.std(np.unwrap(yaw[:, j])))))
               for j, o in enumerate(lay["objects"])}
        rec = dict(n_states=int(len(st)), objects=obj,
                   articulated={a["name"]: float(art[:, j].std()) for j, a in enumerate(lay["articulated"])},
                   max_obj_xy_sd_mm=max([v["xy_sd_mm"] for v in obj.values()] + [0.0]))
        if k == 0:                                     # sampler dry check on the first task of the suite
            t0 = time.time()
            rows = []
            for i in range(5):
                e2 = SE.make_env(sp["bddl"], initialization_noise=C.INIT_NOISE)
                r = C.sample_scene(e2, C.scene_seed(sp["task_name"], "reserve", 9000 + i))
                e2.close()
                rows.append(dict(xyz=C.poses_from_state(r["state"], lay)["xyz"], fix=np.asarray(r["fixture_pos"]),
                                 names=list(r["fixture_names"])))
            sx = np.stack([r["xyz"] for r in rows])
            fx = np.stack([r["fix"] for r in rows]) if rows[0]["fix"].size else None
            rec["sampler_dry"] = dict(ok=True, n=5, seconds=round(time.time() - t0, 1),
                                      obj_xy_sd_mm=float(1000 * np.sqrt(sx[:, :, 0].var(0) + sx[:, :, 1].var(0)).max()),
                                      fixtures=rows[0]["names"],
                                      fix_pos_sd_mm=(float(1000 * fx.std(0).max()) if fx is not None else None))
        env.close()
        out[sp["task"]] = rec
    return bench, out


def fixtures_from_store():
    from method_own import store as ST
    ST.set_lock([], name="none (q62: scene arrays only)")
    idx, _ = ST.index()
    by = defaultdict(dict)
    steps = defaultdict(list)
    for r in idx:
        if int(r["campaign"]) != 1:
            continue
        e = ST.episode(r["uid"])
        by[e["task"]][(e["init"], e["seed"])] = np.asarray(e["scene_fixture_pos"], np.float64)
        steps[e["suite"]].append(int(e["T"]))
    out = {}
    for t, d in by.items():
        s0 = [d[(i, 0)] for i in range(50) if (i, 0) in d]
        A = np.stack(s0) if s0[0].size else None
        disp = [float(np.abs(d[(i, 0)] - d[(i, 1)]).max()) if d[(i, 0)].size else 0.0 for i in range(50)]
        out[t] = dict(n_fixture_coords=int(s0[0].size), fix_pos_sd_mm_max=(float(1000 * A.std(0).max()) if A is not None else None),
                      seed_disp_mm_median=1000 * float(np.median(disp)), seed_disp_mm_max=1000 * float(np.max(disp)))
    ST._CACHE.clear()
    return out, {s: dict(mean_steps=float(np.mean(v)), n=len(v)) for s, v in steps.items()}


def c10_rate():
    D = RUN / "data/smolvla_nominal/campaign10"
    recs = [json.loads(x) for x in open(D / "episodes.jsonl") if x.strip()]
    ok = [r for r in recs if not r.get("error")]
    tend = np.array([r["t_end"] for r in ok])
    wall = np.array([r.get("wall_s", math.nan) for r in ok])
    T = np.array([r.get("T", r.get("n_steps", math.nan)) for r in ok], float)
    t_first = float(np.min(tend - wall))
    span_h = (float(tend.max()) - t_first) / 3600
    return dict(n_records=len(recs), n_ok=len(ok), span_h=span_h, episodes_per_h=len(ok) / span_h,
                env_steps_per_h=float(np.nansum(T)) / span_h, mean_T=float(np.nanmean(T)), mean_wall_s=float(np.nanmean(wall)),
                workers=open(D / "launches.txt").read().strip().splitlines()[-1], keys_example=sorted(ok[0].keys())[:80],
                replay_note="campaign-10 episodes re-run their base rollout from step 0 to the branch call (replayed "
                            "prefix) and continue with a new noise stream; campaign-9 episodes have no replay")


def main():
    t0 = time.time()
    fx, steps = fixtures_from_store()
    with get_context("spawn").Pool(4) as pool:
        res = dict(pool.map(suite_job, SUITES))
    out = dict(date=time.strftime("%Y-%m-%d %H:%M"), objects_and_sampler=res, fixtures=fx, c1_steps=steps,
               c10=c10_rate(), seconds=round(time.time() - t0, 1))
    (RUN / "scratch/q62").mkdir(parents=True, exist_ok=True)
    (RUN / "scratch/q62/scene_vary.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "objects_and_sampler"}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
