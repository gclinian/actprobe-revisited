"""pi0.5 (LeRobot port, lerobot/pi05_libero_finetuned_v044) nominal-LIBERO-10 rollouts ([exp-P5], campaign 6).

Built exactly like the pi0 lean campaign (aprollout.rollout_pi0, preset pi0_l10_lean -> data/pi0_nominal/campaign3b):
the plan (cells, keys, units, order, seeds, reset seed of noise seed 0, reset_index), the environment handling, the
queue, the lean recorder and the per-episode record layout are the SAME code (imported from rollout_pi0 /
rollout_nominal, which are NOT modified). Only the policy differs:
  * scorer = vlafd.policy.Pi05Scorer(n_alt_max=0, n_samples=0, record_attn=False) -> TWO rows per call:
      0 requested instruction, noise eps0 (EXECUTED) | 1 empty instruction '', noise eps0
    (the sibling run's wrapper; prompt 'Task: <instruction>, State: <discretised state>;\\nAction: ' built by the
    LeRobot pi05 preprocessor; the state is ALSO continuous input only through that text -- see policy.py)
  * replan 5 (the sibling run's pi0.5 setting, 89-96 % on LIBERO-10 tasks there), chunk 50, 10 flow-matching steps,
    dtype bfloat16 (checkpoint config), image resolution 224 (env renders 256, resized inside the policy),
    1 empty camera (masked image slot 512:768 of the prefix; drop_empty_cameras=False = reference behaviour)
  * emb (K, 1, 4, 2048) float16, row 0 only: mean over PaliGemma Gemma-2B last_hidden_state (prefix pass) of
    [agent-view image tokens 0:256, wrist image tokens 256:512, instruction tokens (after the 'Task: ' prefix,
    zeros for ''), all valid language tokens (whole prompt incl. 'Task:' / state / 'Action:')]
  * per call noise torch.randn(1 + 0, 50, 32) from the episode generator (seed crc32(f'{seed}|{init}|{task}'))
Presets:
  pi05_l10_lean  libero_10, 10 tasks x 50 inits x noise seeds 0, 1, 2 (1,500 episodes), seed by seed, every episode on
                 the scene of the SmolVLA campaign-1 seed-0 episode of its cell (= pi0_l10_lean plan, byte-identical)
  pi05_validate  libero_10, 10 tasks x inits 0, 1, noise seed 0 (20 episodes, = pi0_validate plan), lean
  subset         selected keys of another pi0.5 campaign's plan (crash re-runs): --src <campaign> --keys k1,k2
Usage:
  python -m aprollout.rollout_pi05 plan   --campaign data/pi05_nominal/campaign6 --preset pi05_l10_lean
  python -m aprollout.rollout_pi05 worker --campaign data/pi05_nominal/campaign6 --worker w0 --launch <id>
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
from aprollout import rollout_pi0 as P0
from aprollout.rollout_nominal import (EnvRecorder, Queue, check_goal, ep_filename, episode_key, md5, noise_seed,
                                       reset_seed)
from aprollout.rollout_pi0 import LeanScorerRecorder, sha256

# ---- fixed for the whole campaign (do NOT change: it changes the executed actions) ----
POLICY = "pi05"
HF_REPO = "lerobot/pi05_libero_finetuned_v044"
REPLAN = 5
DTYPE = "bfloat16"
N_ALT_MAX = 0
N_SAMPLES = 0  # lean: 2 rows
RECORD_ATTN = False
SETTLE = RN.SETTLE
ROW_LAYOUT = list(P0.ROW_LAYOUT[:2])
CAMERA = RN.CAMERA
N_INIT, UNIT = RN.N_INIT, RN.UNIT
RESET_FROM = P0.RESET_FROM  # 0
MODE = "lean"
EMB_DEF = ("emb (K, 1, 4, 2048) float16: row 0 (requested instruction) only; vectors = mean over PaliGemma Gemma-2B "
           "last_hidden_state (prefix pass that fills the KV cache) of [agent-view image tokens 0:256, wrist image "
           "tokens 256:512, instruction tokens after the 'Task: ' prefix (zeros for ''), all valid language tokens "
           "of the pi0.5 prompt 'Task: ..., State: <discretised>;\\nAction: ']; prefix also holds a masked empty "
           "camera at 512:768")
PRESETS = {"pi05_l10_lean": "pi0_l10_lean", "pi05_validate": "pi0_validate", "subset": "subset"}  # -> pi0 plan builder
NONDET_NOTE = ("bf16 inference is MOSTLY but not always bit-reproducible (validation 2026-11-19, results/rep_pi05/"
               "validation.md (e)): a repeated first call was bit-identical in-process and across processes (3/3 cells); "
               "a full re-run of 2 keys was bit-identical for one episode and, for the other, identical for 51 calls, then "
               "call 52 differed by 0.016 (normalised) on identical inputs and the trajectory diverged (same outcome). A "
               "re-run of a key is therefore not guaranteed to reproduce it; every difference counts as execution-time "
               "variation; the replicates of a cell are the noise seeds 0, 1, 2 (+ re-runs of crashed keys)")

SRC = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("RUN_DIR", SRC.parents[1]))
CKPT = RUN_DIR / "models/pi05_libero_finetuned_v044"
TOKENIZER = RUN_DIR / "models/paligemma_tokenizer/tokenizer.model"


def ckpt_info(full_hash: bool) -> dict:
    w = CKPT / "model.safetensors"
    st = w.stat()
    small = {p.name: sha256(p) for p in sorted(CKPT.iterdir()) if p.is_file() and p.name != "model.safetensors"}
    cfg = json.load(open(CKPT / "config.json"))
    return dict(path=str(CKPT), resolved=str(CKPT.resolve()), weights_bytes=st.st_size, weights_mtime=st.st_mtime,
                weights_sha256=sha256(w) if full_hash else None, small_files_sha256=small,
                tokenizer=str(TOKENIZER.resolve()), tokenizer_sha256=sha256(TOKENIZER),
                dtype=cfg["dtype"], chunk_size=cfg["chunk_size"], n_action_steps=cfg["n_action_steps"],
                num_inference_steps=cfg["num_inference_steps"], image_resolution=cfg["image_resolution"],
                empty_cameras=cfg.get("empty_cameras"), normalization_mapping=cfg["normalization_mapping"],
                tokenizer_max_length=cfg["tokenizer_max_length"])


def software_info() -> dict:
    vers = {}
    for d in ["torch", "lerobot", "mujoco", "robosuite", "hf-libero", "transformers", "numpy", "huggingface-hub",
              "sentencepiece", "safetensors"]:
        try:
            vers[d] = im.version(d)
        except Exception:
            vers[d] = None
    files = {str(p.relative_to(RUN_DIR)): md5(p) for p in
             [SRC / "rollout_pi05.py", SRC / "rollout_pi0.py", SRC / "rollout_nominal.py", SRC / "nominal_specs.py",
              RUN_DIR / "src/vlafd/rollout.py", RUN_DIR / "src/vlafd/policy.py", RUN_DIR / "src/vlafd/specs.py"]}
    return dict(versions=vers, src_md5=files, vla_cf_commit="8280a500a01f7f7d45efe202cb416ca362aa8c1a",
                python=sys.version.split()[0], src_note="no git repo in run dir: code identified by md5")


def sw_id(sw: dict) -> str:
    return hashlib.md5(json.dumps(sw, sort_keys=True).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ plan
# [exp-P5] 2026-11-19 campaign 9: the campaign-6 cells with NEW noise seeds 3, 4, 5 (additive preset; the presets above
# are unchanged). Same units / order (seed by seed, init-block-major across tasks), same reset seed of noise seed 0 and
# reset_index = init % 10 + 1 -> every episode starts from the scene of the campaign-6 episodes of its cell.
SEED_PRESETS = {"pi05_l10_lean_s345": [3, 4, 5]}
PRESETS.update({k: None for k in SEED_PRESETS})


def build_plan_seeds(seeds):
    """= rollout_pi0.build_plan('pi0_l10_lean') with the noise seeds as a parameter (that branch, copied)."""
    specs = NS.all_specs()
    items, units = [], []
    bench = "libero_10"
    for seed in seeds:
        for b0 in range(0, N_INIT, UNIT):
            for sp in specs[bench]:
                u = dict(unit=len(units), bench=bench, task_id=sp["task_id"], task=sp["task"], seed=seed,
                         inits=list(range(b0, b0 + UNIT)), keys=[])
                for init in u["inits"]:
                    k = episode_key(sp["task"], seed, init)
                    items.append(P0._item(len(items), k, u["unit"], bench, sp, seed, init, b0))
                    u["keys"].append(k)
                units.append(u)
    assert all(x["reset_index"] == x["init"] % UNIT + 1 and x["reset_seed_from_seed"] == RESET_FROM for x in items)
    return items, units


def build_plan(preset: str, src_campaign: str | None = None, keys: list[str] | None = None):
    if preset in SEED_PRESETS:
        return build_plan_seeds(SEED_PRESETS[preset])
    return P0.build_plan(PRESETS[preset], src_campaign, keys)


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    keys = args.keys.split(",") if args.keys else None
    if getattr(args, "keys_file", None):  # [exp-G0P] long key lists (argv strings are limited to 128 KiB)
        assert keys is None, "--keys and --keys-file are exclusive"
        keys = [l.strip() for l in open(args.keys_file) if l.strip()]
    items, units = build_plan(args.preset, args.src, keys)
    if args.preset == "subset":
        sm = json.load(open(Path(args.src) / "meta.json"))
        assert sm["policy"] == POLICY and sm.get("mode") == MODE, (sm["policy"], sm.get("mode"))
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=POLICY, hf_repo=HF_REPO, replan=REPLAN, n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES,
                record_attn=RECORD_ATTN, settle_steps=SETTLE, camera=CAMERA, row_layout=ROW_LAYOUT, emb=EMB_DEF,
                mode=MODE, emb_rows=[0], noise_note="per call torch.randn(1 + n_samples, 50, 32) from the episode generator",
                dtype=DTYPE, max_steps=dict(NS.MAX_STEPS), order=["libero_10"], seeds=sorted({x["seed"] for x in items}),
                n_init=N_INIT, unit_size=UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout, = rollout_nominal)",
                reset_seed_from_seed=RESET_FROM,
                reset_seed=(f"np.random.seed(crc32(f'reset|{RESET_FROM}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() for EVERY seed (reset seed of noise seed {RESET_FROM}: same scene)"),
                reset_index=("plan field reset_index = init % 10 + 1 (same rule as rollout_nominal topup_l10): 1-based "
                             "index of the seeded hard reset since env creation; worker recreates the env / does dummy "
                             "hard resets to reach it (LIBERO placement = f(reset seed, reset index))"),
                same_scene_as="data/smolvla_nominal/campaign1 seed-0 episode of the same (task, init)",
                plan_builder=(f"aprollout.rollout_pi05.build_plan_seeds({SEED_PRESETS[args.preset]}) (campaign-6 cells, new noise "
                              f"seeds, same reset path)" if args.preset in SEED_PRESETS else
                              f"aprollout.rollout_pi0.build_plan('{PRESETS[args.preset]}') (same cells as pi0 campaign3b)"),
                nondeterminism=NONDET_NOTE,
                checkpoint=ckpt_info(full_hash=True), software=sw, sw_id=sw_id(sw))
    if args.preset == "subset":
        meta.update(subset_of=str(args.src), subset_keys=keys)
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["policy", "replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera",
                  "mode", "dtype"]:
            assert old_meta[k] == meta[k], (k, old_meta[k], meta[k])
        assert old_meta["checkpoint"]["weights_sha256"] == meta["checkpoint"]["weights_sha256"], "checkpoint changed"
        if old_meta.get("sw_id") != meta["sw_id"]:
            print(f"NOTE: software id changed {old_meta.get('sw_id')} -> {meta['sw_id']} (recorded per episode)")
            if not args.dry:
                old_meta.setdefault("sw_history", []).append(dict(time=meta["created"], sw_id=meta["sw_id"], software=sw))
                json.dump(old_meta, open(camp / "meta.json", "w"), indent=1)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    assert not args.dry, "dry plan check on a campaign without plan.jsonl"
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}  (weights sha256 "
          f"{meta['checkpoint']['weights_sha256']})")


# ------------------------------------------------------------------ worker
SOFTWARE, SW_ID = None, None


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from, reset_index) -> dict:
    """= rollout_pi0.run_one (lean mode) with the pi0.5 constants."""
    task = spec["task"]
    gen = torch.Generator().manual_seed(noise_seed(task, seed, init))
    rs = reset_seed(task, reset_from, init)
    envr.begin(rs, [tracker.obj_bid.get(o, 0) for o in tracker.objects])
    scorer.calls = []
    buf = io.BytesIO()
    info = R.run_episode(envr, tracker, scorer, spec, init_states[init], gen, REPLAN, buf)
    buf.seek(0)
    with np.load(buf, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    ep = envr.ep
    T = info["T"]
    assert ep["n_reset"] == 1 and len(ep["steps"]) == SETTLE + T, (ep["n_reset"], len(ep["steps"]), T)
    assert len(scorer.calls) == info["n_calls"] == len(arrs["call_t"])
    assert arrs["chunks"].shape[1] == 2, arrs["chunks"].shape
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
                   max_steps=spec["max_steps"], settle_steps=SETTLE, replan=REPLAN, n_samples=N_SAMPLES,
                   n_alt_max=N_ALT_MAX, row_layout=ROW_LAYOUT, policy=POLICY, hf_repo=HF_REPO,
                   camera=CAMERA, emb=EMB_DEF, mode=MODE, dtype=DTYPE, chunk_size=int(arrs["chunks"].shape[2]),
                   num_inference_steps=int(scorer.s.cfg.num_inference_steps),
                   step_alignment="per-step arrays index policy steps t=0..T-1, recorded AFTER env.step(action[t])",
                   sim_state_layout="env.get_sim_state() = MjSimState.flatten() = [time, qpos, qvel]",
                   nondeterminism=NONDET_NOTE,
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
    global SOFTWARE, SW_ID
    from gpuguard import assert_gpu1  # [exp-G0P] GPU 0 is broken (DECISIONS.md 2026-11-19): refuse anything but GPU 1
    assert_gpu1()
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    for k, v in dict(policy=POLICY, replan=REPLAN, n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES, record_attn=RECORD_ATTN,
                     row_layout=ROW_LAYOUT, camera=CAMERA, reset_seed_from_seed=RESET_FROM, mode=MODE,
                     dtype=DTYPE).items():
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
    from vlafd.policy import CKPT as PCKPT, Pi05Scorer  # noqa: E402
    assert Path(PCKPT).resolve() == CKPT.resolve(), (PCKPT, CKPT)

    torch.manual_seed(0); np.random.seed(0)
    specs = {sp["task"]: sp for b in NS.BENCHMARKS for sp in NS.nominal_specs(b)}
    base = Pi05Scorer(n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES, record_attn=RECORD_ATTN)
    assert base.share_images and not base.drop_empty_cameras
    scorer = LeanScorerRecorder(base)
    cfg = scorer.s.cfg
    qdt = scorer.s.policy.model.paligemma_with_expert.paligemma.model.language_model.layers[0].self_attn.q_proj.weight.dtype
    assert cfg.chunk_size == 50 and cfg.num_inference_steps == 10 and \
        str(cfg.dtype).replace("torch.", "") == DTYPE and qdt == getattr(torch, DTYPE), \
        (cfg.chunk_size, cfg.num_inference_steps, cfg.dtype, qdt)
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES")
    print(f"[{time.strftime('%H:%M:%S')}] worker {args.worker} pid {os.getpid()} launch {args.launch} GPU {gpu} "
          f"EGL {os.environ.get('MUJOCO_EGL_DEVICE_ID')} sw {SW_ID} pi05 replan {REPLAN} chunk {cfg.chunk_size} "
          f"steps {cfg.num_inference_steps} dtype {cfg.dtype} mode {MODE} rows {len(ROW_LAYOUT)} ready "
          f"(cuda alloc {torch.cuda.memory_allocated() / 2 ** 20:.0f} MiB)", flush=True)
    env = envr = tracker = None
    cur_task = None
    n_done = 0
    n_resets = 0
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
                    env.close()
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
                while n_resets < reset_index - 1:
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
    p.add_argument("--preset", default="pi05_l10_lean", choices=list(PRESETS))
    p.add_argument("--src", default=None, help="subset: source campaign dir"); p.add_argument("--keys", default=None)
    p.add_argument("--keys-file", dest="keys_file", default=None, help="subset: file with one key per line")
    p.add_argument("--dry", action="store_true", help="check an existing plan only, never write")
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
