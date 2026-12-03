"""Run pi0.5 rollouts on nominal LIBERO / LIBERO-CF scenes and log per-call scores + per-step labels.

Usage: python -m vlafd.rollout --suite object --kind cf --seed 0 --inits 0-9 --out data/run1
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
import traceback
import zlib
from pathlib import Path

import numpy as np
import torch

from vlafd import specs as S

DUMMY = [0.0] * 6 + [-1.0]


def quat2axisangle(quat):
    quat = np.array(quat, dtype=np.float64)
    quat[3] = np.clip(quat[3], -1.0, 1.0)
    den = np.sqrt(1.0 - quat[3] * quat[3])
    if math.isclose(den, 0.0):
        return np.zeros(3)
    return (quat[:3] * 2.0 * math.acos(quat[3])) / den


def write_libero_config():
    cfg_dir = Path(os.environ["LIBERO_CONFIG_PATH"])
    cfg_dir.mkdir(parents=True, exist_ok=True)
    root = S.LIBERO_CF_ROOT
    (cfg_dir / "config.yaml").write_text(
        f"benchmark_root: {root}\nbddl_files: {root / 'bddl_files'}\ninit_states: {root / 'init_files'}\n"
        f"datasets: {S.RUN_DIR / 'cache/libero_datasets'}\nassets: {root / 'assets'}\n")


class SceneTracker:
    """Contacts between gripper and movable objects; object positions; predicate evaluation."""

    def __init__(self, env):
        self.env = env
        inner = env.env
        self.model = inner.sim.model
        self.objects = sorted(inner.objects_dict.keys())
        self.obj_root = {o: self._resolve_root(o) for o in self.objects}
        self.root_to_obj = {v: k for k, v in self.obj_root.items() if v is not None}
        self.obj_bid = {o: self.model.body_name2id(r) for o, r in self.obj_root.items() if r is not None}

    def _bname(self, bid):
        return self.model.body_id2name(int(bid)) or ""

    def _root(self, bid):
        parent = int(self.model.body_parentid[bid])
        while parent > 0:
            bid = parent
            parent = int(self.model.body_parentid[bid])
        return bid

    def _resolve_root(self, inst):
        try:
            self.model.body_name2id(inst)
            return inst
        except Exception:
            pass
        from collections import Counter
        roots = [self._root(b) for b in range(self.model.nbody) if self._bname(b).startswith(inst)]
        if not roots:
            return None
        return self._bname(Counter(roots).most_common(1)[0][0])

    def contacts(self):
        """Return (set of objects touched by any gripper body, set touched by left finger, right finger)."""
        data = self.env.env.sim.data
        anyc, left, right = set(), set(), set()
        for i in range(int(data.ncon)):
            c = data.contact[i]
            b1, b2 = int(self.model.geom_bodyid[c.geom1]), int(self.model.geom_bodyid[c.geom2])
            for ba, bb in ((b1, b2), (b2, b1)):
                na = self._bname(ba).lower()
                if ("gripper" in na) or ("finger" in na) or ("hand" in na):
                    rn = self._bname(self._root(bb))
                    o = self.root_to_obj.get(rn)
                    if o is not None:
                        anyc.add(o)
                        if "left" in na or "finger1" in na:
                            left.add(o)
                        if "right" in na or "finger2" in na:
                            right.add(o)
        return anyc, left, right

    def positions(self):
        xp = self.env.env.sim.data.body_xpos
        return np.stack([xp[self.obj_bid[o]] if o in self.obj_bid else np.full(3, np.nan) for o in self.objects])

    def holds(self, pred: str) -> bool:
        toks = pred.split()
        try:
            return bool(self.env.env._eval_predicate(toks))
        except Exception:
            return False


FLIP = os.environ.get("VLAFD_NOFLIP", "0") != "1"


def run_episode(env, tracker, scorer, spec, init_state, gen, replan, save_path):
    cands = spec["candidates"]
    req = cands[0]
    alt_instr = [c["instruction"] for c in cands[1:]]
    req_set = set(req["goal"])
    term_alts = [i for i, c in enumerate(cands) if i > 0 and not set(c["goal"]).issubset(req_set)]

    env.reset()
    obs = env.set_init_state(init_state)
    for _ in range(10):
        obs, _, _, _ = env.step(DUMMY)

    calls = {"t": [], "chunks": [], "attn": [], "emb": [], "infer_ms": []}
    steps = {"action": [], "eef": [], "grip": [], "obj_pos": [], "touch": [], "touch_l": [], "touch_r": [], "cond": []}
    queue = []
    t = 0
    outcome_step = {"requested": None, **{f"alt{i}": None for i in range(1, len(cands))}}
    obj_index = {o: k for k, o in enumerate(tracker.objects)}
    end_reason = "max_steps"
    while t < spec["max_steps"]:
        if not queue:
            if FLIP:
                img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
                wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"][::-1, ::-1])
            else:
                img = np.ascontiguousarray(obs["agentview_image"])
                wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"])
            state = np.concatenate([obs["robot0_eef_pos"], quat2axisangle(obs["robot0_eef_quat"]), obs["robot0_gripper_qpos"]])
            t0 = time.time()
            out = scorer(img, wrist, state, req["instruction"], alt_instr, gen)
            calls["infer_ms"].append((time.time() - t0) * 1000)
            calls["t"].append(t)
            calls["chunks"].append(out["chunks"].astype(np.float16))
            calls["attn"].append(out.get("attn", np.zeros(1)).astype(np.float16))
            calls["emb"].append(out["emb"])
            if "tasks" not in calls:
                calls["tasks"] = out["tasks"]
                calls["n_shared"] = out["n_shared"]
            queue = list(out["executed"][:replan])
        a = np.asarray(queue.pop(0), dtype=np.float64)
        obs, _, _, _ = env.step(a.tolist())
        anyc, l, r = tracker.contacts()
        tv = np.zeros(len(tracker.objects), bool); tl = tv.copy(); tr = tv.copy()
        for o in anyc: tv[obj_index[o]] = True
        for o in l: tl[obj_index[o]] = True
        for o in r: tr[obj_index[o]] = True
        cond = np.array([all(tracker.holds(p) for p in c["goal"]) for c in cands], bool)
        steps["action"].append(a.astype(np.float32)); steps["eef"].append(np.asarray(obs["robot0_eef_pos"], np.float32))
        steps["grip"].append(np.asarray(obs["robot0_gripper_qpos"], np.float32)); steps["obj_pos"].append(tracker.positions().astype(np.float32))
        steps["touch"].append(tv); steps["touch_l"].append(tl); steps["touch_r"].append(tr); steps["cond"].append(cond)
        if cond[0] and outcome_step["requested"] is None:
            outcome_step["requested"] = t
        for i in range(1, len(cands)):
            if cond[i] and outcome_step[f"alt{i}"] is None:
                outcome_step[f"alt{i}"] = t
        t += 1
        if cond[0]:
            end_reason = "requested_goal"
            break
        if any(cond[i] for i in term_alts):
            end_reason = "alt_goal"
            break

    np.savez_compressed(
        save_path,
        call_t=np.array(calls["t"]), chunks=np.stack(calls["chunks"]), attn=np.stack(calls["attn"]),
        emb=np.stack(calls["emb"]), infer_ms=np.array(calls["infer_ms"]),
        action=np.stack(steps["action"]), eef=np.stack(steps["eef"]), grip=np.stack(steps["grip"]),
        obj_pos=np.stack(steps["obj_pos"]).astype(np.float16), touch=np.stack(steps["touch"]),
        touch_l=np.stack(steps["touch_l"]), touch_r=np.stack(steps["touch_r"]), cond=np.stack(steps["cond"]),
        objects=np.array(tracker.objects), tasks=np.array(calls["tasks"]), n_shared=calls["n_shared"],
    )
    return dict(T=t, end_reason=end_reason, outcome_step=outcome_step, n_calls=len(calls["t"]),
                mean_infer_ms=float(np.mean(calls["infer_ms"])))


def parse_range(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True, choices=["object", "spatial", "long", "goal"])
    ap.add_argument("--kind", required=True, choices=["cf", "nominal", "para", "para2"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--inits", default="0-9")
    ap.add_argument("--tasks", default=None, help="comma list of task indices within the suite/kind")
    ap.add_argument("--out", required=True)
    ap.add_argument("--replan", type=int, default=5)
    ap.add_argument("--n_samples", type=int, default=4)
    ap.add_argument("--n_alt_max", type=int, default=3,
                    help="max alternative instructions scored per call (rows: requested, '', alternatives, noise samples); "
                         "para2 goal needs 10 (all trained LIBERO-Goal instructions)")
    ap.add_argument("--no_attn", action="store_true")
    ap.add_argument("--policy", default="pi05", choices=["pi05", "smolvla", "pi0"])
    args = ap.parse_args()

    write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    if args.policy == "pi05":
        from vlafd.policy import Pi05Scorer as Scorer  # noqa: E402
    elif args.policy == "pi0":
        from vlafd.policy_pi0 import Pi0Scorer as Scorer  # noqa: E402
    else:
        from vlafd.policy_smolvla import SmolVLAScorer as Scorer  # noqa: E402

    out_dir = Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
    specs = S.SPEC_FNS[args.kind](args.suite)
    if args.tasks:
        specs = [specs[int(i)] for i in args.tasks.split(",")]
    inits = parse_range(args.inits)
    torch.manual_seed(args.seed); np.random.seed(args.seed)
    n_alt = max((len(sp["candidates"]) - 1 for sp in specs), default=0)
    if n_alt > args.n_alt_max:
        print(f"WARNING: specs have up to {n_alt} alternatives but --n_alt_max {args.n_alt_max}: only the first "
              f"{args.n_alt_max} are scored (all are still used for labels/termination)", flush=True)
    scorer = Scorer(n_alt_max=args.n_alt_max, n_samples=args.n_samples, record_attn=not args.no_attn)
    summary_f = open(out_dir / "episodes.jsonl", "a")
    done_keys = set()
    if (out_dir / "episodes.jsonl").exists():
        for line in open(out_dir / "episodes.jsonl"):
            try:
                done_keys.add(json.loads(line)["key"])
            except Exception:
                pass
    for spec in specs:
        bddl = str(S.BDDL_ROOT / spec["bddl"])
        env = OffScreenRenderEnv(bddl_file_name=bddl, camera_heights=256, camera_widths=256)
        env.seed(args.seed)
        init_states = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
        env.reset()
        tracker = SceneTracker(env)
        for idx in inits:
            key = f"{spec['task']}|seed{args.seed}|init{idx}"
            if key in done_keys:
                continue
            gen = torch.Generator().manual_seed(zlib.crc32(f"{args.seed}|{idx}|{spec['task']}".encode()) % (2**31))
            fname = key.replace("/", "__").replace("|", "__") + ".npz"
            t0 = time.time()
            try:
                info = run_episode(env, tracker, scorer, spec, init_states[idx % len(init_states)], gen, args.replan,
                                   out_dir / fname)
                err = None
            except Exception as e:  # keep going; record failure
                info, err = {}, traceback.format_exc()
            rec = dict(key=key, file=fname, kind=spec["kind"], suite=spec["suite"], task=spec["task"], seed=args.seed,
                       init=idx, candidates=spec["candidates"], wall_s=time.time() - t0, error=err, **info)
            summary_f.write(json.dumps(rec) + "\n"); summary_f.flush()
            print(f"[{time.strftime('%H:%M:%S')}] {key} -> {info.get('end_reason')} T={info.get('T')} "
                  f"calls={info.get('n_calls')} infer={info.get('mean_infer_ms', 0):.0f}ms wall={time.time()-t0:.1f}s"
                  + (f" ERROR {err.splitlines()[-1]}" if err else ""), flush=True)
        env.close()


if __name__ == "__main__":
    main()
