"""pi0 (LeRobot port, lerobot/pi0_libero_finetuned_v044) nominal-LIBERO rollouts ([exp-P0]).

Same environment handling, recording, episode keys, seeding formulas and queue as aprollout.rollout_nominal (whose
helpers are IMPORTED unchanged: EnvRecorder, ScorerRecorder, Queue, seeds, keys, file names, jsonl/flock helpers);
rollout_nominal.py itself is not modified and its presets / SmolVLA path are untouched. Differences:
  * scorer = vlafd.policy_pi0.Pi0Scorer(n_alt_max=0, n_samples=4, record_attn=False): rows
      0 requested eps0 (EXECUTED) | 1 '' eps0 | 2..5 requested eps1..eps4  (same layout as SmolVLA campaign)
  * replan 5 (the sibling run's setting for pi0, S/src/vlafd/reach_target.py POLICIES['pi0']; = vlafd.rollout default),
    chunk 50, 10 flow-matching (Euler) denoising steps, dtype bfloat16 (checkpoint config, as the sibling used it;
    vision tower float32 weights under bf16 autocast)
  * emb (per call, (2, 4, 2048) float16): rows 0 (requested) and 1 (empty instruction); each = mean over prefix tokens
    of the PaliGemma (Gemma-2B) language model last_hidden_state (output of its final RMSNorm, the prefix pass that
    fills the KV cache) for [agent-view image tokens 0:256, wrist image tokens 256:512, task-instruction tokens
    (without BOS and the trailing newline; zero vector for the empty instruction), all valid language tokens
    (BOS + task + '\\n')]. NOTE: SmolVLA's emb is (2, 4, 960) with vectors 2 and 3 identical (both = language mean);
    for pi0 vector 3 is the analogue of SmolVLA's vector 2.
LEAN mode (meta 'mode' = 'lean'; preset pi0_l10_lean; added 2026-11-18 for speed): n_samples = 0 -> TWO rows per call
  (0 requested eps0 = EXECUTED, 1 '' eps0; the scorer's shared-noise logic is unchanged, a single-row batch would need
  a scorer change), chunks / chunks_env (K, 2, 50, 7); emb stored for row 0 only: (K, 1, 4, 2048) (both rows would be
  ~3.2 MB per 500-step episode; row 0 only ~2.0 MB). The per-call noise draw is torch.randn(1 + n_samples, 50, 32) from
  the episode generator, so with n_samples = 0 the noise of calls >= 1 differs from the 6-row mode (same seed formula).
  Executed row 0 is asserted == post-processed chunk row 0 at every call. Everything else as in the 6-row mode.
Presets:
  pi0_l10_lean  = pi0_l10 cells / order, LEAN mode (campaign3b).
  pi0_l10       libero_10, 10 tasks x 50 inits x noise seeds 0, 1, 2 (1,500 episodes), ALL with the reset seed of
                noise seed 0 and reset_index = init % 10 + 1 (as topup_l10) -> every episode replicates the scene of
                the SmolVLA campaign-1 seed-0 episode of the same (task, init).
  pi0_validate  libero_10, 10 tasks x inits 0, 1, noise seed 0 (20 episodes; one unit per task), same reset rule.
  subset        selected keys of another campaign's plan (each its own unit; fields incl. reset_index kept), for
                determinism re-runs:  plan --preset subset --from <campaign> --keys k1,k2 --campaign <new dir>
Usage:
  python -m aprollout.rollout_pi0 plan   --campaign data/pi0_nominal/campaign3 --preset pi0_l10
  python -m aprollout.rollout_pi0 worker --campaign data/pi0_nominal/campaign3 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as im
import io
import json
import os
import socket
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import torch

from vlafd import rollout as R
from vlafd import specs as S
from aprollout import nominal_specs as NS
from aprollout import rollout_nominal as RN
from aprollout.rollout_nominal import (EnvRecorder, Queue, ScorerRecorder, check_goal, ep_filename, episode_key, md5,
                                       noise_seed, reset_seed)

# ---- fixed for the whole campaign (do NOT change: it changes the executed actions) ----
POLICY = "pi0"
HF_REPO = "lerobot/pi0_libero_finetuned_v044"
REPLAN = 5
N_ALT_MAX = 0
N_SAMPLES = RN.N_SAMPLES  # 4 (ScorerRecorder asserts the row layout with RN.N_SAMPLES)
RECORD_ATTN = False
SETTLE = RN.SETTLE  # 10 dummy steps inside vlafd.rollout.run_episode
ROW_LAYOUT = RN.ROW_LAYOUT
CAMERA = RN.CAMERA  # 256 (env render); pi0 resizes with padding to 224x224 internally
EMB_DEF = ("emb (K, 2, 4, 2048) float16: rows [0 requested, 1 empty instruction]; vectors = mean over PaliGemma "
           "Gemma-2B last_hidden_state (after final RMSNorm, prefix pass) of [agent-view image tokens 0:256, wrist "
           "image tokens 256:512, task tokens without BOS and trailing newline (zeros for ''), all valid language "
           "tokens BOS+task+newline]")
N_INIT, UNIT = RN.N_INIT, RN.UNIT
PI0_SEEDS = [0, 1, 2]
RESET_FROM = 0  # reset (fixture) seed of noise seed 0 for every episode -> exact replicates of the seed-0 scene
PRESETS = ["pi0_l10", "pi0_l10_lean", "pi0_validate", "subset"]
# ---- [exp-D0] pi0 diagnosis presets (2026-11-19): 10 tasks x inits 0-9 x noise seed 0 (= the campaign3b cells, same
# keys / reset seeds / reset_index), lean recording, each ONE factor changed against pi0_l10_lean. The factor is stored
# in meta['diag'] and read back by the worker; campaigns without meta['diag'] run exactly as before.
DIAG_PRESETS = {
    "pi0_diag_replan50": dict(replan=50),        # execute the whole 50-step chunk (checkpoint n_action_steps)
    "pi0_diag_replan10": dict(replan=10),
    "pi0_diag_fp32": dict(dtype="float32"),      # float32 weights / inference instead of the config's bfloat16
    "pi0_diag_single": dict(single=True),        # batch = requested row only (no empty-instruction row)
    "pi0_diag_steps520": dict(max_steps_l10=520),  # LeRobot / openpi step limit for libero_10
}
PRESETS += list(DIAG_PRESETS)
EMB_DEF_LEAN = EMB_DEF.replace("emb (K, 2, 4, 2048) float16: rows [0 requested, 1 empty instruction]",
                               "emb (K, 1, 4, 2048) float16: row 0 (requested instruction) only")
MODES = {"full": dict(n_samples=N_SAMPLES, row_layout=ROW_LAYOUT, emb_rows=[0, 1], emb=EMB_DEF),
         "lean": dict(n_samples=0, row_layout=ROW_LAYOUT[:2], emb_rows=[0], emb=EMB_DEF_LEAN),
         "single": dict(n_samples=0, row_layout=ROW_LAYOUT[:1], emb_rows=[0], emb=EMB_DEF_LEAN)}
MODE = "full"  # set by cmd_worker from the campaign meta
# effective run settings; cmd_worker overrides them from meta['diag'] (diagnosis presets only)
RUN = dict(replan=REPLAN, dtype="bfloat16", max_steps_l10=None)


class LeanScorerRecorder:
    """ScorerRecorder for the lean mode (rows: requested eps0 EXECUTED, '' eps0); emb kept for row 0 only; asserts that
    the post-processed row-0 chunk equals the executed chunk at every call."""

    def __init__(self, scorer):
        self.s = scorer
        self.calls = []

    def __call__(self, img, wrist, state, requested, alternatives, gen):
        assert len(list(alternatives)) == 0, "nominal campaign: no alternative rows"
        out = self.s(img, wrist, state, requested, alternatives, gen)
        exp = [requested, ""] if getattr(self.s, "include_empty", True) else [requested]
        assert list(out["tasks"]) == exp and out["n_shared"] == len(exp), out["tasks"]
        ch = torch.from_numpy(np.ascontiguousarray(out["chunks"]))
        env_ch = self.s.post(ch.clone().to(self.s.device)).float().cpu().numpy()
        d = float(np.abs(env_ch[0] - out["executed"]).max())
        assert d <= 1e-6, f"row 0 chunk != executed chunk (max abs diff {d})"
        out["emb"] = np.ascontiguousarray(out["emb"][:1])
        self.calls.append(dict(state=np.asarray(state, np.float32).copy(), chunks_env=env_ch.astype(np.float16),
                               post_row0_maxdiff=d))
        return out

SRC = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("RUN_DIR", SRC.parents[1]))
CKPT = RUN_DIR / "models/pi0_libero_finetuned_v044"


# ------------------------------------------------------------------ software / checkpoint identity
def sha256(p: Path, bs: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(bs)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def ckpt_info(full_hash: bool) -> dict:
    w = CKPT / "model.safetensors"
    st = w.stat()
    small = {p.name: sha256(p) for p in sorted(CKPT.iterdir()) if p.is_file() and p.name != "model.safetensors"}
    tok = RUN_DIR / "models/paligemma_tokenizer/tokenizer.model"
    cfg = json.load(open(CKPT / "config.json"))
    return dict(path=str(CKPT), resolved=str(CKPT.resolve()), weights_bytes=st.st_size, weights_mtime=st.st_mtime,
                weights_sha256=sha256(w) if full_hash else None, small_files_sha256=small,
                tokenizer=str(tok.resolve()), tokenizer_sha256=sha256(tok),
                dtype=cfg["dtype"], chunk_size=cfg["chunk_size"], n_action_steps=cfg["n_action_steps"],
                num_inference_steps=cfg["num_inference_steps"], image_resolution=cfg["image_resolution"],
                normalization_mapping=cfg["normalization_mapping"], tokenizer_max_length=cfg["tokenizer_max_length"])


def software_info() -> dict:
    vers = {}
    for d in ["torch", "lerobot", "mujoco", "robosuite", "hf-libero", "transformers", "numpy", "huggingface-hub",
              "sentencepiece", "safetensors"]:
        try:
            vers[d] = im.version(d)
        except Exception:
            vers[d] = None
    files = {str(p.relative_to(RUN_DIR)): md5(p) for p in
             [SRC / "rollout_pi0.py", SRC / "rollout_nominal.py", SRC / "nominal_specs.py",
              RUN_DIR / "src/vlafd/rollout.py", RUN_DIR / "src/vlafd/policy_pi0.py", RUN_DIR / "src/vlafd/policy.py",
              RUN_DIR / "src/vlafd/specs.py"]}
    return dict(versions=vers, src_md5=files, vla_cf_commit="8280a500a01f7f7d45efe202cb416ca362aa8c1a",
                python=sys.version.split()[0], src_note="no git repo in run dir: code identified by md5")


def sw_id(sw: dict) -> str:
    return hashlib.md5(json.dumps(sw, sort_keys=True).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ plan
def _item(idx, key, unit, bench, sp, seed, init, b0):
    return dict(idx=idx, key=key, unit=unit, bench=bench, task_id=sp["task_id"], task=sp["task"], seed=seed, init=init,
                reset_seed_from_seed=RESET_FROM, reset_index=init - b0 + 1)


def build_plan(preset: str, src_campaign: str | None = None, keys: list[str] | None = None):
    specs = NS.all_specs()
    items, units = [], []
    bench = "libero_10"
    if preset in ("pi0_l10", "pi0_l10_lean"):
        # same unit structure / order as topup_l10: seed by seed, init-block-major across tasks
        for seed in PI0_SEEDS:
            for b0 in range(0, N_INIT, UNIT):
                for sp in specs[bench]:
                    u = dict(unit=len(units), bench=bench, task_id=sp["task_id"], task=sp["task"], seed=seed,
                             inits=list(range(b0, b0 + UNIT)), keys=[])
                    for init in u["inits"]:
                        k = episode_key(sp["task"], seed, init)
                        items.append(_item(len(items), k, u["unit"], bench, sp, seed, init, b0))
                        u["keys"].append(k)
                    units.append(u)
    elif preset in DIAG_PRESETS:
        # one unit per task: noise seed 0, inits 0-9 (same keys, reset seed and reset_index as in campaign3b)
        for sp in specs[bench]:
            u = dict(unit=len(units), bench=bench, task_id=sp["task_id"], task=sp["task"], seed=0,
                     inits=list(range(0, UNIT)), keys=[])
            for init in u["inits"]:
                k = episode_key(sp["task"], 0, init)
                items.append(_item(len(items), k, u["unit"], bench, sp, 0, init, 0))
                u["keys"].append(k)
            units.append(u)
    elif preset == "pi0_validate":
        for sp in specs[bench]:
            u = dict(unit=len(units), bench=bench, task_id=sp["task_id"], task=sp["task"], seed=0, inits=[0, 1], keys=[])
            for init in u["inits"]:
                k = episode_key(sp["task"], 0, init)
                items.append(_item(len(items), k, u["unit"], bench, sp, 0, init, 0))
                u["keys"].append(k)
            units.append(u)
    elif preset == "subset":
        src = {x["key"]: x for x in RN.read_jsonl(Path(src_campaign) / "plan.jsonl")}
        for k in keys:
            x = dict(src[k])
            x.update(idx=len(items), unit=len(units))
            items.append(x)
            units.append(dict(unit=len(units), bench=x["bench"], task_id=x["task_id"], task=x["task"], seed=x["seed"],
                              inits=[x["init"]], keys=[k]))
    else:
        raise ValueError(preset)
    assert all(x["reset_index"] == x["init"] % UNIT + 1 for x in items)
    return items, units


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    keys = args.keys.split(",") if args.keys else None
    if getattr(args, "keys_file", None):  # [exp-G0P] long key lists (argv strings are limited to 128 KiB)
        assert keys is None, "--keys and --keys-file are exclusive"
        keys = [l.strip() for l in open(args.keys_file) if l.strip()]
    items, units = build_plan(args.preset, args.src, keys)
    diag = None
    if args.preset == "subset":  # a re-run inherits the recording mode of its source campaign
        mode = json.load(open(Path(args.src) / "meta.json")).get("mode", "full")
        _sm = json.load(open(Path(args.src) / "meta.json"))
        if "diag" in _sm:  # [exp-G0P] subset of a diagnosis campaign: inherits its one changed factor (GPU-1 re-runs)
            diag = dict(_sm["diag"])
            assert diag == DIAG_PRESETS[_sm.get("diag_preset", _sm["preset"])], (diag, _sm["preset"])
    elif args.preset in DIAG_PRESETS:
        diag = dict(DIAG_PRESETS[args.preset])
        mode = "single" if diag.get("single") else "lean"
    else:
        mode = "lean" if args.preset == "pi0_l10_lean" else "full"
    M = MODES[mode]
    sw = software_info()
    max_steps = dict(NS.MAX_STEPS)
    if diag and diag.get("max_steps_l10"):
        max_steps["libero_10"] = diag["max_steps_l10"]
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=POLICY, hf_repo=HF_REPO, replan=(diag or {}).get("replan", REPLAN), n_alt_max=N_ALT_MAX,
                n_samples=M["n_samples"],
                record_attn=RECORD_ATTN, settle_steps=SETTLE, camera=CAMERA, row_layout=M["row_layout"], emb=M["emb"],
                **({} if mode == "full" else dict(mode=mode, emb_rows=M["emb_rows"],
                                                  noise_note="per call torch.randn(1 + n_samples, 50, 32) from the "
                                                             "episode generator")),
                max_steps=max_steps, order=["libero_10"], seeds=sorted({x["seed"] for x in items}),
                n_init=N_INIT, unit_size=UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout, = rollout_nominal)",
                reset_seed_from_seed=RESET_FROM,
                reset_seed=(f"np.random.seed(crc32(f'reset|{RESET_FROM}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() for EVERY seed (reset seed of noise seed {RESET_FROM}: same scene)"),
                reset_index=("plan field reset_index = init % 10 + 1 (same rule as rollout_nominal topup_l10): 1-based "
                             "index of the seeded hard reset since env creation; worker recreates the env / does dummy "
                             "hard resets to reach it (LIBERO placement = f(reset seed, reset index))"),
                same_scene_as="data/smolvla_nominal/campaign1 seed-0 episode of the same (task, init)",
                checkpoint=ckpt_info(full_hash=True), software=sw, sw_id=sw_id(sw))
    if args.preset == "subset":
        meta.update(subset_of=str(args.src), subset_keys=keys)
    if diag is not None:
        if args.preset == "subset":
            meta.update(diag_preset=_sm.get("diag_preset", _sm["preset"]))
        meta.update(diag=diag, dtype=diag.get("dtype", "bfloat16"),
                    diag_note="[exp-D0] pi0 diagnosis: ONE factor changed against pi0_l10_lean (campaign3b); "
                              "baseline = campaign3b episodes of the same keys")
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["policy", "replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera"]:
            assert old_meta[k] == meta[k], (k, old_meta[k], meta[k])
        assert old_meta["checkpoint"]["weights_sha256"] == meta["checkpoint"]["weights_sha256"], "checkpoint changed"
        if old_meta.get("sw_id") != meta["sw_id"]:
            print(f"NOTE: software id changed {old_meta.get('sw_id')} -> {meta['sw_id']} (recorded per episode)")
            old_meta.setdefault("sw_history", []).append(dict(time=meta["created"], sw_id=meta["sw_id"], software=sw))
            json.dump(old_meta, open(camp / "meta.json", "w"), indent=1)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}  (weights sha256 "
          f"{meta['checkpoint']['weights_sha256']})")


# ------------------------------------------------------------------ worker
SOFTWARE, SW_ID = None, None


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from, reset_index) -> dict:
    """= rollout_nominal.run_one with pi0 constants (replan 5, policy pi0) and GPU-memory fields."""
    task = spec["task"]
    gen = torch.Generator().manual_seed(noise_seed(task, seed, init))
    rs = reset_seed(task, reset_from, init)
    envr.begin(rs, [tracker.obj_bid.get(o, 0) for o in tracker.objects])
    scorer.calls = []
    buf = io.BytesIO()
    if RUN["max_steps_l10"] is not None:  # diagnosis preset steps520 only
        assert spec["benchmark"] == "libero_10"
        spec = dict(spec, max_steps=RUN["max_steps_l10"])
    info = R.run_episode(envr, tracker, scorer, spec, init_states[init], gen, RUN["replan"], buf)
    buf.seek(0)
    with np.load(buf, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    ep = envr.ep
    T = info["T"]
    assert ep["n_reset"] == 1 and len(ep["steps"]) == SETTLE + T, (ep["n_reset"], len(ep["steps"]), T)
    assert len(scorer.calls) == info["n_calls"] == len(arrs["call_t"])
    pol = ep["steps"][SETTLE:]
    sim = np.stack([s[0] for s in pol])
    env_done = np.array([s[4] for s in pol], bool)
    cond0 = arrs["cond"][:, 0]
    missing = [o for o in tracker.objects if o not in tracker.obj_bid]
    obj_quat = np.stack([s[2] for s in pol]); obj_pos32 = np.stack([s[3] for s in pol])
    if missing:
        for k, o in enumerate(tracker.objects):
            if o in missing:
                obj_quat[:, k] = np.nan; obj_pos32[:, k] = np.nan
    success = info["end_reason"] == "requested_goal"
    env_success = bool(env_done.any())
    mismatch = int((cond0 != env_done).sum())
    env_check_final = bool(envr._env.check_success())
    meta_ep = dict(key=episode_key(task, seed, init), bench=spec["benchmark"], suite=spec["suite"], task=task,
                   task_id=spec["task_id"], task_name=spec["task_name"], bddl=spec["bddl"], init_file=spec["init_file"],
                   instruction=spec["candidates"][0]["instruction"], goal=spec["candidates"][0]["goal"],
                   seed=seed, init=init, noise_seed=noise_seed(task, seed, init), reset_seed=rs,
                   reset_seed_from_seed=reset_from, reset_index=reset_index,
                   max_steps=spec["max_steps"], settle_steps=SETTLE, replan=RUN["replan"], n_samples=MODES[MODE]["n_samples"],
                   n_alt_max=N_ALT_MAX, row_layout=MODES[MODE]["row_layout"], policy=POLICY, hf_repo=HF_REPO,
                   camera=CAMERA, emb=MODES[MODE]["emb"], **({} if MODE == "full" else dict(mode=MODE)), dtype=RUN["dtype"], chunk_size=int(arrs["chunks"].shape[2]),
                   num_inference_steps=int(scorer.s.cfg.num_inference_steps),
                   step_alignment="per-step arrays index policy steps t=0..T-1, recorded AFTER env.step(action[t])",
                   sim_state_layout="env.get_sim_state() = MjSimState.flatten() = [time, qpos, qvel]",
                   sw=SOFTWARE, sw_id=SW_ID, host=socket.gethostname(),
                   gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
    arrs.update(
        sim_state=sim.astype(np.float32), sim_state_settled=ep["steps"][SETTLE - 1][0],
        sim_state_after_init=ep["state_after_init"], eef_quat=np.stack([s[1] for s in pol]), obj_quat=obj_quat,
        obj_pos_f32=obj_pos32, env_done=env_done, call_state=np.stack([c["state"] for c in scorer.calls]),
        chunks_env=np.stack([c["chunks_env"] for c in scorer.calls]), meta_json=np.array(json.dumps(meta_ep)),
        **ep["after_reset"])
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, out_path)
    gpu_mem = {}
    if torch.cuda.is_available():
        gpu_mem = dict(cuda_max_alloc_mb=torch.cuda.max_memory_allocated() / 2 ** 20,
                       cuda_max_reserved_mb=torch.cuda.max_memory_reserved() / 2 ** 20)
    return dict(reset_seed=rs, noise_seed=noise_seed(task, seed, init), T=T, end_reason=info["end_reason"],
                success=success, env_success=env_success, env_check_final=env_check_final,
                cond_env_mismatch_steps=mismatch, n_calls=info["n_calls"], mean_infer_ms=info["mean_infer_ms"],
                median_infer_ms=float(np.median(arrs["infer_ms"])),
                post_row0_maxdiff=max(c["post_row0_maxdiff"] for c in scorer.calls),
                n_fixtures=len(ep["after_reset"]["fixture_names"]), file_bytes=out_path.stat().st_size, **gpu_mem)


def cmd_worker(args):
    global SOFTWARE, SW_ID, MODE
    from gpuguard import assert_gpu1  # [exp-G0P] GPU 0 is broken (DECISIONS.md 2026-11-19): refuse anything but GPU 1
    assert_gpu1()
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    MODE = meta.get("mode", "full")
    M = MODES[MODE]
    diag = meta.get("diag")
    if diag is not None:  # [exp-D0] diagnosis campaign: one factor changed
        assert diag == DIAG_PRESETS[meta.get("diag_preset", meta["preset"])], (diag, meta["preset"])
        assert (MODE == "single") == bool(diag.get("single")), (MODE, diag)
        RUN.update(replan=diag.get("replan", REPLAN), dtype=diag.get("dtype", "bfloat16"),
                   max_steps_l10=diag.get("max_steps_l10"))
    else:
        assert MODE != "single"
    for k, v in dict(policy=POLICY, replan=RUN["replan"], n_alt_max=N_ALT_MAX, n_samples=M["n_samples"], record_attn=RECORD_ATTN,
                     row_layout=M["row_layout"], camera=CAMERA, reset_seed_from_seed=RESET_FROM).items():
        assert meta[k] == v, f"campaign {k}={meta[k]} but code has {v}"
    ck = ckpt_info(full_hash=False)
    assert ck["weights_bytes"] == meta["checkpoint"]["weights_bytes"] and \
        ck["weights_mtime"] == meta["checkpoint"]["weights_mtime"] and \
        ck["small_files_sha256"] == meta["checkpoint"]["small_files_sha256"] and \
        ck["tokenizer_sha256"] == meta["checkpoint"]["tokenizer_sha256"], "checkpoint differs from plan-time checkpoint"
    SOFTWARE = software_info(); SW_ID = sw_id(SOFTWARE)
    q = Queue(camp, args.worker, args.launch)
    q.recover_orphans()
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    from vlafd.policy_pi0 import CKPT as PCKPT, Pi0Scorer  # noqa: E402
    assert Path(PCKPT).resolve() == CKPT.resolve(), (PCKPT, CKPT)

    torch.manual_seed(0); np.random.seed(0)
    specs = {sp["task"]: sp for b in NS.BENCHMARKS for sp in NS.nominal_specs(b)}
    if diag is None:
        base = Pi0Scorer(n_alt_max=N_ALT_MAX, n_samples=M["n_samples"], record_attn=RECORD_ATTN)
    else:
        base = Pi0Scorer(n_alt_max=N_ALT_MAX, n_samples=M["n_samples"], record_attn=RECORD_ATTN,
                         include_empty=(MODE != "single"), dtype=diag.get("dtype"))
    scorer = ScorerRecorder(base) if MODE == "full" else LeanScorerRecorder(base)
    cfg = scorer.s.cfg
    qdt = scorer.s.policy.model.paligemma_with_expert.paligemma.model.language_model.layers[0].self_attn.q_proj.weight.dtype
    edt = getattr(torch, RUN["dtype"])
    assert cfg.chunk_size == 50 and cfg.num_inference_steps == 10 and \
        str(cfg.dtype).replace("torch.", "") == RUN["dtype"] and qdt == edt, \
        (cfg.chunk_size, cfg.num_inference_steps, cfg.dtype, qdt)
    if RUN["dtype"] == "float32":  # every parameter float32 (no bf16 left anywhere)
        dts = {p.dtype for p in scorer.s.policy.parameters()}
        assert dts == {torch.float32}, dts
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES")
    print(f"[{time.strftime('%H:%M:%S')}] worker {args.worker} pid {os.getpid()} launch {args.launch} GPU {gpu} "
          f"EGL {os.environ.get('MUJOCO_EGL_DEVICE_ID')} sw {SW_ID} pi0 replan {RUN['replan']} chunk {cfg.chunk_size} "
          f"steps {cfg.num_inference_steps} dtype {cfg.dtype} mode {MODE} rows {len(M['row_layout'])} ready "
          f"(cuda alloc {torch.cuda.memory_allocated() / 2 ** 20:.0f} MiB)", flush=True)
    env = envr = tracker = None
    cur_task = None
    n_done = 0
    n_resets = 0  # seeded episode resets on the current env since its creation
    while True:
        if (camp / "STOP").exists():
            print(f"[{time.strftime('%H:%M:%S')}] STOP file found -> exiting", flush=True)
            break
        unit, todo = q.next_unit()
        if unit is None:
            print(f"[{time.strftime('%H:%M:%S')}] queue empty -> exiting", flush=True)
            break
        spec = specs[unit["task"]]
        (camp / "episodes" / spec["benchmark"]).mkdir(parents=True, exist_ok=True)
        print(f"[{time.strftime('%H:%M:%S')}] unit {unit['unit']} {spec['task']} seed{unit['seed']} "
              f"inits {unit['inits'][0]}-{unit['inits'][-1]} ({len(todo)} to do)", flush=True)
        for key in todo:
            if (camp / "STOP").exists():
                break
            it = q.items[key]
            seed, init = it["seed"], it["init"]
            reset_from, reset_index = it["reset_seed_from_seed"], it["reset_index"]
            assert reset_from == RESET_FROM and reset_index == init % UNIT + 1, (key, reset_from, reset_index)
            q.start(key)
            t0 = time.time()
            rec = dict(**it, file=f"episodes/{spec['benchmark']}/{ep_filename(key)}", worker=args.worker, gpu=gpu,
                       launch=args.launch, pid=os.getpid(), sw_id=SW_ID, t_start=t0)
            err, info = None, {}
            n_dummy, recreated = 0, False
            try:
                if env is not None and cur_task == spec["task"] and n_resets >= reset_index:
                    env.close()  # reset index cannot go back: start from a fresh env
                    env = envr = tracker = None; cur_task = None; recreated = True
                if cur_task != spec["task"] or env is None:
                    if env is not None:
                        env.close()
                    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=CAMERA,
                                             camera_widths=CAMERA)
                    env.seed(seed)
                    init_states = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
                    assert len(init_states) == N_INIT, len(init_states)
                    env.reset()
                    envr = EnvRecorder(env)
                    tracker = R.SceneTracker(envr)
                    ok, gs = check_goal(envr, spec)
                    assert ok, f"spec goal {spec['candidates'][0]['goal']} != env goal_state {gs}"
                    cur_task = spec["task"]
                    n_resets = 0
                while n_resets < reset_index - 1:  # dummy hard resets (np.random is re-seeded before the real one)
                    env.reset(); n_resets += 1; n_dummy += 1
                assert n_resets == reset_index - 1, (n_resets, reset_index)
                info = run_one(envr, tracker, scorer, spec, init_states, seed, init,
                               camp / "episodes" / spec["benchmark"] / ep_filename(key), reset_from, reset_index)
                n_resets += 1
                info.update(n_dummy_resets=n_dummy, env_recreated_for_reset_index=recreated)
            except Exception:
                err = traceback.format_exc()
                try:
                    if env is not None:
                        env.close()
                except Exception:
                    pass
                env = envr = tracker = None; cur_task = None
            rec.update(info, error=err, wall_s=time.time() - t0, t_end=time.time())
            if err:
                rec["success"] = None
                rec["crash_kind"] = "exception"
            q.finish(rec)
            n_done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {key} -> {info.get('end_reason')} T={info.get('T')} "
                  f"succ={info.get('success')} env={info.get('env_success')} mism={info.get('cond_env_mismatch_steps')} "
                  f"calls={info.get('n_calls')} infer={info.get('median_infer_ms', 0):.0f}ms "
                  f"{info.get('file_bytes', 0) / 1e6:.2f}MB wall={time.time() - t0:.1f}s "
                  f"peak_reserved={info.get('cuda_max_reserved_mb', 0):.0f}MiB dummy={n_dummy}"
                  + (f" ERROR {err.strip().splitlines()[-1]}" if err else ""), flush=True)
            if err and ("CUDA" in err or "EGL" in err or "out of memory" in err):
                print("fatal-looking error -> exit 3", flush=True)
                sys.exit(3)
    if env is not None:
        env.close()
    print(f"[{time.strftime('%H:%M:%S')}] worker {args.worker} finished {n_done} episodes this process", flush=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--campaign", required=True)
    p.add_argument("--preset", default="pi0_l10", choices=PRESETS)
    p.add_argument("--src", default=None, help="subset: source campaign dir"); p.add_argument("--keys", default=None)
    p.add_argument("--keys-file", dest="keys_file", default=None, help="subset: file with one key per line")
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
