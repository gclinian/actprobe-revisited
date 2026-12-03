"""Campaign 7 ("sensor noise", [exp-T7]): SmolVLA on LIBERO-10 with Gaussian pixel noise on every policy image.

Exactly ONE setting differs from the clean re-plan-10 rollouts (campaign 1 seed 0 / campaign 2 preset topup_l10):
every image the policy receives (agent view AND wrist camera, at every policy call) gets independent Gaussian pixel
noise of standard deviation IMAGE_NOISE_SD grey levels (0-255 scale), added to the uint8 image exactly as
vlafd.rollout.run_episode hands it to the scorer (after the 180-degree flip, before any float conversion /
normalisation / resizing in vlafd.policy_smolvla.SmolVLAScorer and LeRobot's pre-processor):
    noisy = clip(rint(img.astype(float64) + N(0, sd^2) i.i.d. per pixel and colour channel), 0, 255).astype(uint8)
Draw order per call: agent view (256 x 256 x 3), then wrist (256 x 256 x 3), from ONE numpy Generator per episode:
    image_noise_seed = crc32(f'{SALT}|{seed}|{init}|{task}') % 2**31,  rng = np.random.default_rng(image_noise_seed)
(seed = the episode's policy noise seed 0 / 2 / 3). This stream is separate from the policy's flow-noise stream (the
torch.Generator seeded with crc32(f'{seed}|{init}|{task}'), untouched: the scorer draws its eps from it exactly as in
the clean episode, one fixed-size draw per call) and from the simulator (np.random global state, MuJoCo); nothing else
reads it. With sd = 0 the code path is the same (zeros are drawn and added) and the images are bit-identical.
Everything else is campaign 2: model, rows (6-row layout), re-plan 10, settle steps, step limit, camera, noise seed of
the episode's own seed, reset seed of noise seed 0 and reset index init % 10 + 1 (=> the scene of the campaign-1
seed-0 episode of the cell), worker / env handling, npz layout (no images stored, as in the clean campaigns).
Added per episode (small, no images): npz `image_noise_sd`, `image_noise_seed`, `img_noise_stats` (calls x 2 cameras
x [mean, sd, fraction clipped, max |diff|] of the realised difference noisy - clean, int), `img_noise_corr` (calls x
[corr(agent diff, previous call's agent diff), same for wrist, corr(agent diff, wrist diff)]), `flow_eps_md5` (md5 of
the flow-noise tensor drawn by the scorer at each call, computed on a clone of the generator and checked against the
generator state after the call); meta_json and the episodes.jsonl record get image_noise_sd / image_noise_seed /
image_noise_salt. Validation presets (DIAG) additionally store the clean call-0 images and the noise fields of the
first 3 calls.

Reuse: the worker IS aprollout.rollout_nominal.cmd_worker; this module swaps in a ScorerRecorder subclass (the noise),
wraps run_one (checks, extra arrays) and uses aprollout.retry_queue.RetryQueue (crashed episodes are re-run at the
end). rollout_nominal.py / rollout_perturb.py / rollout_replan.py are NOT modified.

Presets:
  sensor_l10           campaign 7: 500 cells x noise seeds 0, 2, 3 (order: all cells of seed 0, then 2, then 3), sd 2
  sensor0_validate     (a) the 6 LIVING_ROOM campaign-2 episodes of rollout_replan.VAL10, sd 0 (must be bit-identical)
  sensor_validate      (b)-(e) the 20 cells of rollout_replan.VAL5 (2 per task, seeds 0 / 2 / 3), sd 2, DIAG
  sensor0_validate_c   (c) 3 of those cells with sd 0, DIAG (flow-noise identity, clean first chunk)
  sensor_validate_rerun (d) 2 of those noisy episodes again (separate process), DIAG

Usage:
  python -m aprollout.rollout_sensor plan   --campaign data/smolvla_nominal/campaign7 --preset sensor_l10
  python -m aprollout.rollout_sensor worker --campaign data/smolvla_nominal/campaign7 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import time
import zlib
from pathlib import Path

import numpy as np
import torch

from aprollout import nominal_specs as NS
from aprollout import rollout_nominal as RN
from aprollout import rollout_replan as RRP
from aprollout.retry_queue import RetryQueue

BENCH = "libero_10"
SEEDS = [0, 2, 3]
RESET_FROM = 0
SALT = "c7-sensor-gauss-v1"
IMAGE_NOISE_SD = 2.0
N_DIAG_CALLS = 3
VAL_C = [(0, 0, 2), (1, 2, 15), (2, 3, 28)]           # (task_id, seed, init) subset of VAL5 for (c), sd 0
VAL_RERUN = [(0, 0, 2), (8, 3, 6)]                      # (d): one LIVING_ROOM, one KITCHEN cell of VAL5
SD_OF = {"sensor_l10": IMAGE_NOISE_SD, "sensor0_validate": 0.0, "sensor_validate": IMAGE_NOISE_SD,
         "sensor0_validate_c": 0.0, "sensor_validate_rerun": IMAGE_NOISE_SD}
DIAG_OF = {"sensor_l10": False, "sensor0_validate": False, "sensor_validate": True, "sensor0_validate_c": True,
           "sensor_validate_rerun": True}
PRESETS = list(SD_OF)


def image_noise_seed(task: str, seed: int, init: int) -> int:
    return zlib.crc32(f"{SALT}|{seed}|{init}|{task}".encode()) % (2 ** 31)


def _groups(preset):
    """list of (task_id, seed, [inits]) in plan order; each group = one work unit."""
    if preset == "sensor_l10":
        return [(tid, seed, list(range(b0, b0 + RN.UNIT))) for seed in SEEDS
                for b0 in range(0, RN.N_INIT, RN.UNIT) for tid in range(10)]
    if preset == "sensor0_validate":
        return [(tid, seed, [init]) for tid, seed, init in RRP.VAL10]
    if preset == "sensor_validate":
        return [(tid, seed, inits) for tid, seed, inits in RRP.VAL5]
    if preset == "sensor0_validate_c":
        v5 = {(t, s): i for t, s, i in RRP.VAL5}
        assert all(init in v5[(t, s)] for t, s, init in VAL_C)
        return [(t, s, [i]) for t, s, i in VAL_C]
    if preset == "sensor_validate_rerun":
        v5 = {(t, s): i for t, s, i in RRP.VAL5}
        assert all(init in v5[(t, s)] for t, s, init in VAL_RERUN)
        return [(t, s, [i]) for t, s, i in VAL_RERUN]
    raise ValueError(preset)


def build_plan(preset):
    specs = NS.all_specs()[BENCH]
    sd = SD_OF[preset]
    items, units = [], []
    for tid, seed, inits in _groups(preset):
        sp = specs[tid]
        u = dict(unit=len(units), bench=BENCH, task_id=tid, task=sp["task"], seed=seed, inits=list(inits), keys=[])
        for init in inits:
            k = RN.episode_key(sp["task"], seed, init)
            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=BENCH, task_id=tid, task=sp["task"],
                              seed=seed, init=init, reset_seed_from_seed=RESET_FROM, reset_index=init % RN.UNIT + 1,
                              image_noise_sd=sd, image_noise_seed=image_noise_seed(sp["task"], seed, init)))
            u["keys"].append(k)
        units.append(u)
    return items, units


_ORIG_SOFTWARE_INFO = RN.software_info


def software_info() -> dict:
    sw = _ORIG_SOFTWARE_INFO()
    for p in [Path(__file__).resolve(), Path(RRP.__file__).resolve(), Path(__file__).resolve().parent / "retry_queue.py"]:
        sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    return sw


NOISE_RULE = ("noisy = clip(rint(img.astype(float64) + N(0, sd^2) i.i.d. per pixel and colour channel), 0, 255)"
              ".astype(uint8), applied to the flipped uint8 agent-view and wrist images handed to the scorer at EVERY "
              "policy call (before any conversion / normalisation / resizing in the policy wrapper); draw order per "
              "call: agent view, then wrist; rng = np.random.default_rng(image_noise_seed), image_noise_seed = "
              f"crc32(f'{SALT}|{{seed}}|{{init}}|{{task}}') % 2**31 (seed = policy noise seed); separate from the "
              "policy flow-noise torch.Generator and from the simulator")


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    items, units = build_plan(args.preset)
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=RN.POLICY, hf_repo="lerobot/smolvla_libero", replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX,
                n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN, settle_steps=RN.SETTLE, camera=RN.CAMERA,
                row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS, order=[BENCH],
                seeds=list(dict.fromkeys(s for _, s, _ in _groups(args.preset))),
                n_init=RN.N_INIT, unit_size=RN.UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout)",
                reset_seed_from_seed=RESET_FROM,
                reset_seed=(f"np.random.seed(crc32(f'reset|{RESET_FROM}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() (reset seed of noise seed {RESET_FROM}: same scene as campaign-1 seed 0)"),
                reset_index="plan field reset_index = init % 10 + 1 (same rule as topup_l10 / campaign 1 libero_10)",
                image_noise_sd=SD_OF[args.preset], image_noise_salt=SALT, image_noise_rule=NOISE_RULE,
                image_noise_seed="per plan item / episode record: crc32(f'" + SALT + "|{seed}|{init}|{task}') % 2**31",
                diag=DIAG_OF[args.preset], images_stored=False,
                retry=("crashed episodes are re-run at the end of the queue (aprollout.retry_queue, at most "
                       "3 attempts per key; the last record of a key counts)"),
                note=("Only setting that differs from campaign 2 (topup_l10, re-plan 10): Gaussian pixel noise on every "
                      "policy image"),
                software=sw, sw_id=RN.sw_id(sw))
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera",
                  "reset_seed_from_seed", "preset", "image_noise_sd", "image_noise_salt", "diag"]:
            assert old_meta[k] == meta[k], (k, old_meta[k], meta[k])
        if old_meta.get("sw_id") != meta["sw_id"]:
            print(f"NOTE: software id changed {old_meta.get('sw_id')} -> {meta['sw_id']} (recorded per episode)")
            old_meta.setdefault("sw_history", []).append(dict(time=meta["created"], sw_id=meta["sw_id"], software=sw))
            json.dump(old_meta, open(camp / "meta.json", "w"), indent=1)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units (image noise sd {SD_OF[args.preset]}) -> {camp}")


# ------------------------------------------------------------------ the noise
def _corr(a, b):
    a = a.ravel().astype(np.float64); b = b.ravel().astype(np.float64)
    sa, sb = a.std(), b.std()
    if sa == 0 or sb == 0:
        return np.nan
    return float(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))


class NoisyScorerRecorder(RN.ScorerRecorder):
    """rollout_nominal.ScorerRecorder with Gaussian pixel noise added to both images before the policy sees them."""

    def __init__(self, scorer):
        super().__init__(scorer)
        self.ncfg = None

    def begin_episode(self, sd: float, seed: int, diag: bool):
        self.ncfg = dict(sd=float(sd), seed=int(seed), diag=bool(diag))
        self.rng = np.random.default_rng(int(seed))
        self.log = []
        self.prev = None
        self.diag_fields, self.diag_clean0 = [], None

    def _noisy(self, img):
        img = np.asarray(img)
        assert img.dtype == np.uint8 and img.shape == (RN.CAMERA, RN.CAMERA, 3), (img.dtype, img.shape)
        z = self.rng.normal(0.0, self.ncfg["sd"], size=img.shape)
        v = np.rint(img.astype(np.float64) + z)
        clipped = (v < 0) | (v > 255)
        out = np.ascontiguousarray(np.clip(v, 0, 255).astype(np.uint8))
        return out, clipped

    def __call__(self, img, wrist, state, requested, alternatives, gen):
        assert self.ncfg is not None, "begin_episode() not called"
        na, ca = self._noisy(img)
        nw, cw = self._noisy(wrist)
        da = na.astype(np.int16) - np.asarray(img).astype(np.int16)
        dw = nw.astype(np.int16) - np.asarray(wrist).astype(np.int16)
        # flow noise the scorer is about to draw (clone of its generator; the scorer's own generator is not touched)
        g2 = torch.Generator()
        g2.set_state(gen.get_state())
        eps = torch.randn(1 + RN.N_SAMPLES, self.s.cfg.chunk_size, self.s.cfg.max_action_dim, generator=g2)
        eps_md5 = hashlib.md5(eps.numpy().tobytes()).hexdigest()
        if self.ncfg["diag"]:
            if not self.log:
                self.diag_clean0 = (np.array(img, np.uint8, copy=True), np.array(wrist, np.uint8, copy=True))
            if len(self.log) < N_DIAG_CALLS:
                self.diag_fields.append(np.stack([da, dw]).astype(np.int8))
        st = [[float(d.mean()), float(d.std()), float(c.mean()), float(np.abs(d).max())] for d, c in ((da, ca), (dw, cw))]
        cr = [_corr(self.prev[0], da) if self.prev is not None else np.nan,
              _corr(self.prev[1], dw) if self.prev is not None else np.nan, _corr(da, dw)]
        self.prev = (da, dw)
        out = super().__call__(na, nw, state, requested, alternatives, gen)
        assert torch.equal(gen.get_state(), g2.get_state()), "scorer drew a different amount of flow noise than expected"
        self.log.append(dict(stats=st, corr=cr, eps_md5=eps_md5))
        return out


_PLAN_BY_FILE: dict = {}
_META: dict = {}
_ORIG_RUN_ONE = RN.run_one


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from=None, reset_index=None):
    it = _PLAN_BY_FILE[out_path.name]
    sd = float(_META["image_noise_sd"])
    ns = image_noise_seed(spec["task"], seed, init)
    assert (it["task"], it["init"], it["seed"], it["reset_seed_from_seed"], it["reset_index"]) == \
           (spec["task"], init, seed, reset_from, reset_index) and reset_from == RESET_FROM, it
    assert it["image_noise_sd"] == sd and it["image_noise_seed"] == ns, (it, sd, ns)
    assert isinstance(scorer, NoisyScorerRecorder)
    scorer.begin_episode(sd, ns, bool(_META["diag"]))
    try:
        info = _ORIG_RUN_ONE(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=reset_from,
                             reset_index=reset_index)
    finally:
        cfg, scorer.ncfg = scorer.ncfg, None
    log = scorer.log
    assert len(log) == info["n_calls"], (len(log), info["n_calls"])
    with np.load(out_path, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    meta_ep = json.loads(str(arrs["meta_json"]))
    assert meta_ep["key"] == it["key"] and meta_ep["replan"] == RN.REPLAN == 10
    meta_ep.update(image_noise_sd=sd, image_noise_seed=ns, image_noise_salt=SALT, image_noise_rule=NOISE_RULE,
                   campaign_variant="sensor noise (campaign 7)")
    stats = np.array([x["stats"] for x in log], np.float64)  # (calls, 2, 4)
    corr = np.array([x["corr"] for x in log], np.float64)    # (calls, 3)
    arrs.update(meta_json=np.array(json.dumps(meta_ep)), image_noise_sd=np.array(sd), image_noise_seed=np.array(ns),
                img_noise_stats=stats, img_noise_corr=corr, flow_eps_md5=np.array([x["eps_md5"] for x in log]))
    if cfg["diag"]:
        arrs.update(diag_clean_img0_agentview=scorer.diag_clean0[0], diag_clean_img0_wrist=scorer.diag_clean0[1],
                    diag_noise_fields=np.stack(scorer.diag_fields))
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, out_path)
    info.update(image_noise_sd=sd, image_noise_seed=ns, image_noise_salt=SALT,
                img_noise_realised_sd=[float(stats[:, 0, 1].mean()), float(stats[:, 1, 1].mean())],
                flow_eps_md5_call0=log[0]["eps_md5"], file_bytes=out_path.stat().st_size)
    return info


def cmd_worker(args):
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    assert meta["preset"] in PRESETS, meta["preset"]
    assert meta["replan"] == RN.REPLAN == 10 and meta["image_noise_sd"] == SD_OF[meta["preset"]], meta
    _META.update(meta)
    _PLAN_BY_FILE.update({RN.ep_filename(x["key"]): x for x in RN.read_jsonl(camp / "plan.jsonl")})
    RN.ScorerRecorder = NoisyScorerRecorder
    RN.run_one = run_one
    RN.software_info = software_info
    RN.Queue = RetryQueue
    print(f"[{time.strftime('%H:%M:%S')}] rollout_sensor: preset {meta['preset']}, image noise sd {meta['image_noise_sd']}, "
          f"diag {meta['diag']}", flush=True)
    RN.cmd_worker(args)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--campaign", required=True)
    p.add_argument("--preset", required=True, choices=PRESETS)
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
