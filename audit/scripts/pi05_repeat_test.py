"""[exp-P5] Validation (e) and (c'): is a repeated pi0.5 call bit-reproducible? (GPU, rollout env, ONE process)

  CUDA_VISIBLE_DEVICES=1 MUJOCO_EGL_DEVICE_ID=1 python scripts/pi05_repeat_test.py <out.json> [n_repeat=4]

For a few validation cells (noise seed 0): the scene is set up exactly as the campaign worker does it (fresh env,
env.seed(0), env.reset(), EnvRecorder with the cell's reset seed, R.run_episode up to the FIRST policy call), then at
the first call the scorer is called n_repeat times in this process with a fresh generator seeded with the cell's noise
seed each time (lean 2-row batch, the campaign's batch), and once with the sibling run's 7-row batch
[requested, '', its CF alternative, 4 noise samples] (its layout for long_nominal_s0).
Reported: max |diff| between in-process repeats (normalised chunk units), repeat vs the logged first chunk of the
validation episode (fp16, other process), 7-row row 0 vs the sibling's logged first chunk row 0, state / image equality
with the logged first-call state. No episode is run beyond the first call; nothing is written except <out.json>.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_SIBLING_ROOT = _os.environ.get("ACTPROBE_SIBLING_ROOT", _os.path.join(_os.path.dirname(_AUDIT_ROOT), "vla-language-failure-detection"))  # [release] the earlier (sibling) run's directory

import json
import sys
from pathlib import Path

import numpy as np
import torch

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from vlafd import rollout as R  # noqa: E402
from vlafd import specs as S  # noqa: E402
from aprollout import nominal_specs as NS  # noqa: E402
from aprollout.rollout_nominal import EnvRecorder, ep_filename, episode_key, noise_seed, reset_seed  # noqa: E402

SIB = Path(_SIBLING_ROOT + "/data/main/long_nominal_s0")
VAL = RUN / "data/pi05_nominal/_validate"
CELLS = [(0, 0), (3, 1), (6, 0)]   # (task_id, init): LIVING_ROOM_SCENE2 (no fixtures), KITCHEN_SCENE4 (2 fixtures), LIVING_ROOM_SCENE6


class Stop(Exception):
    pass


def main():
    out_path = Path(sys.argv[1])
    n_rep = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    from vlafd.policy import Pi05Scorer  # noqa: E402
    sib = {json.loads(l)["key"]: json.loads(l) for l in open(SIB / "episodes.jsonl")}
    specs = NS.nominal_specs("libero_10")
    s = Pi05Scorer(n_alt_max=0, n_samples=0, record_attn=False)
    res = []
    for tid, init in CELLS:
        sp = specs[tid]
        task = sp["task"]
        key = episode_key(task, 0, init)
        rec = dict(key=key, task_id=tid, init=init)
        env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / sp["bddl"]), camera_heights=256, camera_widths=256)
        env.seed(0)
        init_states = torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False)
        env.reset()
        envr = EnvRecorder(env)
        tracker = R.SceneTracker(envr)
        for _ in range(init % 10):   # reset_index = init % 10 + 1: dummy hard resets first (as the worker)
            env.reset()
        envr.begin(reset_seed(task, 0, init), [tracker.obj_bid.get(o, 0) for o in tracker.objects])
        got = {}

        def scorer(img, wrist, state, requested, alternatives, gen):
            ns = noise_seed(task, 0, init)
            outs = []
            for _ in range(n_rep):
                outs.append(s(img, wrist, state, requested, [], torch.Generator().manual_seed(ns))["chunks"])
            got["lean"] = np.stack(outs)
            got["state"] = np.asarray(state, np.float64)
            got["img"], got["wrist"] = img.copy(), wrist.copy()
            sk = key
            if sk in sib:
                alt = sib[sk]["candidates"][1]["instruction"]
                s.n_samples, s.n_alt_max = 4, 3
                try:
                    o7 = s(img, wrist, state, requested, [alt], torch.Generator().manual_seed(ns))
                    o7b = s(img, wrist, state, requested, [alt], torch.Generator().manual_seed(ns))
                finally:
                    s.n_samples, s.n_alt_max = 0, 0
                got["seven"], got["seven_b"], got["seven_tasks"] = o7["chunks"], o7b["chunks"], o7["tasks"]
            raise Stop

        import io
        try:
            R.run_episode(envr, tracker, scorer, sp, init_states[init], torch.Generator().manual_seed(0), 5, io.BytesIO())
        except Stop:
            pass
        env.close()
        L = got["lean"].astype(np.float64)
        rec["in_process_repeat_maxabs"] = [float(np.abs(L[i] - L[0]).max()) for i in range(1, n_rep)]
        rec["in_process_repeat_row0_maxabs"] = [float(np.abs(L[i, 0] - L[0, 0]).max()) for i in range(1, n_rep)]
        rec["in_process_bit_identical"] = bool(all(np.array_equal(got["lean"][i], got["lean"][0]) for i in range(n_rep)))
        vr = {json.loads(l)["key"]: json.loads(l) for l in open(VAL / "episodes.jsonl")}
        if key in vr and not vr[key].get("error"):
            with np.load(VAL / vr[key]["file"]) as z:
                c0 = z["chunks"][0].astype(np.float64)
                rec["state_vs_logged_call_state0"] = float(np.abs(got["state"] - z["call_state"][0]).max())
                rec["fresh_process_vs_logged_chunk0_maxabs"] = [float(np.abs(L[i].astype(np.float16).astype(np.float64) - c0).max())
                                                                for i in range(n_rep)]
                rec["fresh_process_vs_logged_row0_maxabs"] = [float(np.abs(L[i, 0].astype(np.float16).astype(np.float64) - c0[0]).max())
                                                              for i in range(n_rep)]
        if "seven" in got:
            with np.load(SIB / sib[key]["file"]) as z:
                sc = z["chunks"][0].astype(np.float64)
                st = [str(t) for t in z["tasks"]]
            rec["sibling_tasks_equal"] = st == list(got["seven_tasks"])
            rec["seven_row_vs_sibling_row0_maxabs"] = float(np.abs(got["seven"][0].astype(np.float16).astype(np.float64) - sc[0]).max())
            rec["seven_row_vs_sibling_all_rows_maxabs"] = float(np.abs(got["seven"].astype(np.float16).astype(np.float64) - sc).max())
            rec["seven_row_repeat_maxabs"] = float(np.abs(got["seven"].astype(np.float64) - got["seven_b"].astype(np.float64)).max())
            rec["lean_row0_vs_seven_row0_maxabs"] = float(np.abs(L[0, 0] - got["seven"][0].astype(np.float64)).max())
            rec["lean_row0_vs_sibling_row0_maxabs"] = float(np.abs(L[0, 0].astype(np.float16).astype(np.float64) - sc[0]).max())
        rec["chunk_row0_absmean"] = float(np.abs(L[0, 0]).mean())
        print(json.dumps(rec), flush=True)
        res.append(rec)
    out_path.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
