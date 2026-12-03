"""[exp-C9P] Checks of finished campaign-9 episodes (smoke or campaign; read only, CPU).

  env_rollout/bin/python scripts/c9_check_episodes.py data/smolvla_nominal/_smoke_c9 [--max 50]
  -> results/method_own/c9_check_<dirname>.json, exit 0 = all checks pass on every checked episode

Per episode (last record of each key, at most --max, plan order):
  record : no error; gpu == "1" (CUDA_VISIBLE_DEVICES as rollout_nominal records it); provenance gpu_uuid = GPU 1's
  schema : every array of a campaign-1 GPU-1 LIBERO-10 episode present with the same dtype / ndim; campaign-9 extras
           (first_img_agentview / first_img_wrist uint8 256x256x3, c9_sim_state_t0, c9_scene_state, c9_obj_xpos_t0,
           c9_obj_xquat_t0, c9_fixture_*) present; every campaign-1 meta_json key present
  scene  : sim_state_after_init == states-file row (exact); fixture_pos / quat == scene meta (exact);
           c9_sim_state_t0 == sim_state_settled; noise seed == crc32(f'{seed}|{init}|{task}')
  frames : not constant (sd > 1 grey level)
  physics: free-joint xyz at t = 0 (after the 10 settle steps) vs the renderer-free diagnostics of the sampler for the
           same scene (scene_diag xyz_first_obs) -> max |difference| reported (0 = the rendering env and the
           renderer-free env give the same physics)
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import json
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

RUN = Path(_AUDIT_ROOT)
GPU1_UUID = "GPU-88f40f8b-6dfd-c84b-b9c4-2339a84f5d29"
REF = RUN / "data/smolvla_nominal/campaign1_gpu1/episodes/libero_10/nom_long__KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it__seed0__init0.npz"
EXTRA = ["first_img_agentview", "first_img_wrist", "c9_sim_state_t0", "c9_scene_state", "c9_obj_xpos_t0",
         "c9_obj_xquat_t0", "c9_fixture_pos", "c9_fixture_quat", "c9_fixture_pos_reset_drawn", "c9_fixture_quat_reset_drawn"]


def main():
    camp = Path(sys.argv[1])
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 9
    plan = [json.loads(l) for l in open(camp / "plan.jsonl") if l.strip()]
    last = {}
    if (camp / "episodes.jsonl").exists():
        for l in open(camp / "episodes.jsonl"):
            if l.strip():
                r = json.loads(l); last[r["key"]] = r
    with np.load(REF) as z:
        ref = {k: (z[k].dtype, z[k].ndim) for k in z.files}
        ref_meta = set(json.loads(str(z["meta_json"])))
    out, fails = [], Counter()
    cache = {}
    for it in plan:
        if len(out) >= mx:
            break
        r = last.get(it["key"])
        if r is None:
            continue
        c = dict(key=it["key"])
        c["no_error"] = not r.get("error")
        if not c["no_error"]:
            out.append(c); fails["no_error"] += 1; continue
        c["gpu_is_1"] = str(r.get("gpu")) == "1" and r.get("gpu_uuid") == GPU1_UUID
        with np.load(camp / r["file"], allow_pickle=False) as z:
            meta = json.loads(str(z["meta_json"]))
            c["schema_c1_arrays"] = all(k in z.files and z[k].dtype == dt and z[k].ndim == nd for k, (dt, nd) in ref.items()
                                        if k != "meta_json")
            c["schema_c9_extras"] = all(k in z.files for k in EXTRA) and z["first_img_agentview"].dtype == np.uint8 and \
                z["first_img_agentview"].shape == (256, 256, 3) and z["first_img_wrist"].shape == (256, 256, 3)
            c["schema_meta"] = ref_meta <= set(meta)
            f = it["states_file"]
            if f not in cache:
                fp = RUN / f
                cache[f] = (np.load(fp), np.load(RUN / it["scene_meta_file"]),
                            np.load(fp.parent.parent / "scene_diag" / (fp.stem + ".npz")))
            st, mz, dg = cache[f]
            row = it["scene_row"]
            c["state_after_init_eq_scene"] = bool(np.array_equal(np.asarray(z["sim_state_after_init"], np.float64), st[row]))
            c["fixtures_eq_scene"] = bool(np.array_equal(z["fixture_pos"], mz["fixture_pos"][row]) and
                                          np.array_equal(z["fixture_quat"], mz["fixture_quat"][row]))
            c["t0_eq_settled"] = bool(np.array_equal(z["c9_sim_state_t0"], np.asarray(z["sim_state_settled"], np.float64)))
            c["noise_seed"] = meta["noise_seed"] == zlib.crc32(f"{it['seed']}|{it['init']}|{it['task']}".encode()) % 2 ** 31
            c["frames_not_constant"] = bool(z["first_img_agentview"].std() > 1 and z["first_img_wrist"].std() > 1)
            lay = json.loads(str(dg["layout_json"]))
            nq = lay["nq"]
            # free-joint xyz of the movable objects at t = 0 from the recorded state, vs renderer-free diagnostics
            q0 = np.asarray(z["c9_sim_state_t0"], np.float64)[1:1 + nq]
            from_diag = dg["diag_xyz_first_obs"][row]
            qadr = qadr_from(st[row], dg["diag_xyz"][row], nq)
            xyz0 = np.array([q0[a:a + 3] for a in qadr]) if qadr is not None else None
            c["physics_t0_vs_rendererfree_max_abs_m"] = float(np.abs(xyz0 - from_diag).max()) if xyz0 is not None else None
        for k, v in c.items():
            if isinstance(v, bool) and not v:
                fails[k] += 1
        out.append(c)
    res = dict(campaign=str(camp), n_planned=len(plan), n_checked=len(out), failures=dict(fails),
               physics_t0_max_abs_m=max([c.get("physics_t0_vs_rendererfree_max_abs_m") or 0 for c in out] + [0]),
               episodes=out)
    p = RUN / "results/method_own" / f"c9_check_{camp.name}.json"
    json.dump(res, open(p, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "episodes"}))
    sys.exit(0 if out and not fails else 1)


def qadr_from(state, xyz_row, nq):
    """free-joint qpos address of each movable object: position of its xyz (sampler diagnostics) in the state's qpos."""
    q = np.asarray(state, np.float64)[1:1 + nq]
    adr = []
    for k in range(len(xyz_row)):
        hit = [a for a in range(nq - 2) if np.array_equal(q[a:a + 3], xyz_row[k])]
        if not hit:
            return None
        adr.append(hit[0])
    return adr


if __name__ == "__main__":
    main()
