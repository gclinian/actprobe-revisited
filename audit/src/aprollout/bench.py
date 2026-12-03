"""Timing micro-benchmark for the copied sibling SmolVLA scorer + LIBERO env (does not modify src/vlafd).

Measures, on one real observation of a LIBERO scene:
  * per-call scorer time vs. row layout (default sibling layout, --n_alt_max 0 layout, and a
    "requested + N noise samples only" layout that drops the hard-coded empty-instruction row),
  * per-step cost of env.step (physics + 2 x 256^2 EGL renders) and of the SceneTracker bookkeeping,
  * env.get_sim_state() size (what a full per-step sim-state log would cost).
Usage: python -m aprollout.bench --suite spatial --task 0 --out logs/rollout/bench.json
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import torch

from vlafd import rollout as R
from vlafd import specs as S


class MinRowsMixin:
    """rows = [requested (eps0, executed), requested x N (eps1..epsN)] -- no '' row, no alternatives."""

    @torch.no_grad()
    def call_min(self, img, wrist, state, requested, n_noise, gen):
        tasks = [requested] * (1 + n_noise)
        B = len(tasks)
        im = torch.from_numpy(img).permute(2, 0, 1).float().div(255.0)
        wr = torch.from_numpy(wrist).permute(2, 0, 1).float().div(255.0)
        batch = {
            "observation.images.image": im[None].expand(B, -1, -1, -1).contiguous(),
            "observation.images.image2": wr[None].expand(B, -1, -1, -1).contiguous(),
            "observation.state": torch.from_numpy(np.asarray(state, dtype=np.float32))[None].expand(B, -1).contiguous(),
            "task": tasks,
        }
        b = self.pre(batch)
        self.policy.reset()
        ch, ad = self.cfg.chunk_size, self.cfg.max_action_dim
        noise = torch.randn(B, ch, ad, generator=gen).to(self.device)
        acts = self.policy.predict_action_chunk(b, noise=noise)
        executed = self.post(acts[:1].clone())
        return acts.float().cpu().numpy(), executed.float().cpu().numpy()[0]


def timeit(fn, n):
    torch.cuda.synchronize()
    ts = []
    for _ in range(n):
        t0 = time.time(); fn(); torch.cuda.synchronize(); ts.append((time.time() - t0) * 1000)
    return dict(median_ms=float(np.median(ts)), mean_ms=float(np.mean(ts)), min_ms=float(np.min(ts)), n=n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="spatial")
    ap.add_argument("--task", type=int, default=0)
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv
    from vlafd.policy_smolvla import SmolVLAScorer

    class Scorer(MinRowsMixin, SmolVLAScorer):
        pass

    spec = S.nominal_specs(args.suite)[args.task]
    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=256, camera_widths=256)
    env.seed(0)
    init_states = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
    env.reset()
    tracker = R.SceneTracker(env)
    env.reset(); obs = env.set_init_state(init_states[0])
    for _ in range(10):
        obs, _, _, _ = env.step(R.DUMMY)
    img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
    wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"][::-1, ::-1])
    state = np.concatenate([obs["robot0_eef_pos"], R.quat2axisangle(obs["robot0_eef_quat"]), obs["robot0_gripper_qpos"]])

    t0 = time.time()
    sc = Scorer(n_alt_max=3, n_samples=4, record_attn=False)
    res = dict(suite=args.suite, task=spec["task"], scorer_init_s=time.time() - t0,
               gpu=torch.cuda.get_device_name(0), rows={})
    req = spec["candidates"][0]["instruction"]
    alts = [c["instruction"] for c in spec["candidates"][1:]]
    gen = torch.Generator().manual_seed(0)
    sc(img, wrist, state, req, alts, gen)  # warm-up
    res["n_cam_tokens"] = list(sc._ncam_tok)
    torch.cuda.reset_peak_memory_stats()

    # sibling layouts: [req, '', alts[:n_alt_max], req x n_samples]
    for n_alt, n_s in [(3, 4), (0, 4), (0, 0), (0, 8), (0, 16)]:
        sc.n_alt_max, sc.n_samples = n_alt, n_s
        B = 2 + min(n_alt, len(alts)) + n_s
        res["rows"][f"sibling_alt{n_alt}_s{n_s}_B{B}"] = timeit(lambda: sc(img, wrist, state, req, alts, gen), args.reps)
    # minimal layout: [req, req x N]
    for N in [0, 1, 2, 4, 8, 16]:
        res["rows"][f"min_N{N}_B{1 + N}"] = timeit(lambda: sc.call_min(img, wrist, state, req, N, gen), args.reps)
    res["peak_cuda_alloc_MiB_upto_B17"] = torch.cuda.max_memory_allocated() / 2**20
    res["cuda_reserved_MiB"] = torch.cuda.memory_reserved() / 2**20

    # determinism of the executed chunk for the same generator seed
    a1 = sc.call_min(img, wrist, state, req, 4, torch.Generator().manual_seed(123))[0]
    a2 = sc.call_min(img, wrist, state, req, 4, torch.Generator().manual_seed(123))[0]
    res["same_seed_max_abs_diff"] = float(np.abs(a1 - a2).max())
    # does the batch composition change row 0? (B=1 vs B=5 with same eps0)
    sc.n_alt_max, sc.n_samples = 3, 4
    o8 = sc(img, wrist, state, req, alts, torch.Generator().manual_seed(7))["chunks"][0]
    sc.n_alt_max, sc.n_samples = 0, 0
    o2 = sc(img, wrist, state, req, alts, torch.Generator().manual_seed(7))["chunks"][0]
    res["row0_diff_B8_vs_B2_same_eps0"] = float(np.abs(o8 - o2).max())

    # simulator costs
    rng = np.random.default_rng(0)
    acts = [np.r_[rng.normal(0, 0.2, 6), -1.0].tolist() for _ in range(100)]
    t0 = time.time()
    for a in acts:
        env.step(a)
    res["env_step_ms"] = (time.time() - t0) * 10
    t0 = time.time()
    for _ in range(100):
        tracker.contacts(); tracker.positions()
        [all(tracker.holds(p) for p in c["goal"]) for c in spec["candidates"]]
    res["tracker_ms_per_step"] = (time.time() - t0) * 10
    t0 = time.time()
    for _ in range(100):
        st = env.get_sim_state()
    res["get_sim_state_ms"] = (time.time() - t0) * 10
    res["sim_state_len"] = int(np.asarray(st).size)
    env.close()
    json.dump(res, open(args.out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
