"""SmolVLA nominal-LIBERO rollout campaign (round 2, [exp-R2]).

Reuses the copied rollout code unchanged: vlafd.rollout.run_episode (env loop, settle steps, replanning, termination,
SceneTracker contacts/positions/predicates, the npz fields it writes) and vlafd.policy_smolvla.SmolVLAScorer (row
layout, shared noise, `emb` hook). Extra logging is done by thin proxies that only OBSERVE:
  * EnvRecorder wraps the LIBERO env: seeds numpy's global RNG per episode right before env.reset() (LIBERO samples
    fixture poses from np.random at every hard reset -> resets become a function of the episode key instead of the
    worker's history), records fixture / all body poses + compiled model XML after reset, the state after
    set_init_state, and per policy step the full sim state, eef quaternion, object quaternions, float32 object
    positions and the env's own success flag (the `done` returned by env.step == env._check_success()).
  * ScorerRecorder wraps the scorer: asserts the fixed row layout, records the proprio state fed to the policy and
    the un-normalised (env-space) chunks of all rows (post-processor applied to a copy; row 0 checked == executed).
The executed actions are exactly those of vlafd.rollout.run_episode with --policy smolvla --no_attn --replan 10
--n_alt_max 0 --n_samples 4 (rows: requested eps0 [executed], '' eps0, requested eps1..eps4).

Campaign = a directory with plan.jsonl (ordered episode list), units.jsonl (work units = 10 consecutive init states of
one task and seed), claims.jsonl, episodes.jsonl (one record per finished OR crashed episode), meta.json, episodes/*.npz.
Workers pull units from the shared queue under an flock; finished/crashed keys are never re-run; units claimed by a
previous launch but not finished are re-run on resume (launch id). Touch <campaign>/STOP for a graceful stop.

Usage:
  python -m aprollout.rollout_nominal plan   --campaign data/smolvla_nominal/campaign1 [--preset campaign|validate]
  python -m aprollout.rollout_nominal worker --campaign data/smolvla_nominal/campaign1 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import importlib.metadata as im
import io
import json
import os
import socket
import sys
import time
import traceback
import zlib
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import torch

from vlafd import rollout as R
from vlafd import specs as S
from aprollout import nominal_specs as NS

# ---- fixed for the whole campaign (do NOT change: it changes the executed actions) ----
POLICY = "smolvla"
REPLAN = 10
N_ALT_MAX = 0
N_SAMPLES = 4
RECORD_ATTN = False
SETTLE = 10  # dummy steps inside vlafd.rollout.run_episode
ROW_LAYOUT = ["requested instruction, noise eps0 (EXECUTED)", "empty instruction '', noise eps0"] + \
             [f"requested instruction, noise eps{i}" for i in range(1, N_SAMPLES + 1)]
CAMERA = 256
# ---- campaign definition ----
CAMPAIGN_ORDER = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
SEEDS = [0, 1]
TOPUP_L10_SEEDS = [2, 3, 4, 5]  # preset topup_l10 (campaign2): libero_10 only, extra noise seeds
TOPUP_L10_RESET_FROM = 0  # topup_l10: reset (fixture) seed taken from noise seed 0 -> exact replicates of the seed-0 scene
N_INIT = 50
UNIT = 10  # init states per work unit

SRC = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("RUN_DIR", SRC.parents[1]))


# ------------------------------------------------------------------ helpers
def episode_key(task: str, seed: int, init: int) -> str:
    return f"{task}|seed{seed}|init{init}"  # same convention as vlafd.rollout


def noise_seed(task: str, seed: int, init: int) -> int:
    return zlib.crc32(f"{seed}|{init}|{task}".encode()) % (2 ** 31)  # identical to vlafd.rollout.main


def reset_seed(task: str, seed: int, init: int) -> int:
    return zlib.crc32(f"reset|{seed}|{init}|{task}".encode()) % (2 ** 31)


def md5(p: Path) -> str:
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def software_info() -> dict:
    vers = {}
    for d in ["torch", "lerobot", "mujoco", "robosuite", "hf-libero", "transformers", "numpy", "huggingface-hub"]:
        try:
            vers[d] = im.version(d)
        except Exception:
            vers[d] = None
    files = {str(p.relative_to(RUN_DIR)): md5(p) for p in
             [SRC / "rollout_nominal.py", SRC / "nominal_specs.py", RUN_DIR / "src/vlafd/rollout.py",
              RUN_DIR / "src/vlafd/policy_smolvla.py", RUN_DIR / "src/vlafd/specs.py"]}
    hf = {}
    for repo in ["models--lerobot--smolvla_libero", "models--HuggingFaceTB--SmolVLM2-500M-Video-Instruct"]:
        ref = Path(os.environ.get("HF_HOME", RUN_DIR / "cache/hf")) / "hub" / repo / "refs/main"
        hf[repo] = ref.read_text().strip() if ref.exists() else None
    return dict(versions=vers, src_md5=files, hf_commits=hf, vla_cf_commit="8280a500a01f7f7d45efe202cb416ca362aa8c1a",
                python=sys.version.split()[0], src_note="no git repo in run dir: code identified by md5")


def sw_id(sw: dict) -> str:
    return hashlib.md5(json.dumps(sw, sort_keys=True).encode()).hexdigest()[:12]


@contextmanager
def locked(campaign: Path):
    with open(campaign / ".lock", "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def read_jsonl(p: Path) -> list[dict]:
    out = []
    if p.exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def append_jsonl(p: Path, rec: dict):
    with open(p, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


# ------------------------------------------------------------------ proxies (observe only)
class EnvRecorder:
    def __init__(self, env):
        self._env = env
        self.reset_seed = None
        self.ep = None

    def __getattr__(self, name):  # SceneTracker uses env.env; everything else forwards as well
        return getattr(self._env, name)

    def begin(self, reset_seed: int, obj_bids: list[int]):
        self.reset_seed = reset_seed
        self.obj_bids = list(obj_bids)
        self.ep = dict(n_reset=0, steps=[], after_reset=None, state_after_init=None)

    def _inner(self):
        return self._env.env

    def reset(self):
        if self.reset_seed is not None:
            np.random.seed(self.reset_seed)
        ret = self._env.reset()
        if self.ep is not None:
            inner = self._inner()
            m = inner.sim.model
            fx = sorted(inner.fixtures_dict.keys())
            fb = [m.body_name2id(inner.fixtures_dict[k].root_body) for k in fx]
            self.ep["n_reset"] += 1
            self.ep["after_reset"] = dict(
                fixture_names=np.array(fx, dtype=str),
                fixture_pos=np.array([m.body_pos[b] for b in fb], np.float64).reshape(-1, 3),
                fixture_quat=np.array([m.body_quat[b] for b in fb], np.float64).reshape(-1, 4),
                body_names=np.array([m.body_id2name(i) or "" for i in range(m.nbody)], dtype=str),
                model_body_pos=np.array(m.body_pos, np.float64), model_body_quat=np.array(m.body_quat, np.float64),
                model_xml_zlib=np.frombuffer(zlib.compress(m.get_xml().encode(), 6), np.uint8),
                sim_state_after_reset=np.asarray(self._env.get_sim_state(), np.float64).copy())
        return ret

    def set_init_state(self, init_state):
        obs = self._env.set_init_state(init_state)
        if self.ep is not None:
            self.ep["state_after_init"] = np.asarray(self._env.get_sim_state(), np.float64).copy()
        return obs

    def step(self, action):
        obs, rew, done, info = self._env.step(action)
        if self.ep is not None:
            d = self._inner().sim.data
            self.ep["steps"].append((np.asarray(self._env.get_sim_state(), np.float64).copy(),
                                     np.asarray(obs["robot0_eef_quat"], np.float32).copy(),
                                     np.array([d.body_xquat[b] for b in self.obj_bids], np.float32).reshape(-1, 4),
                                     np.array([d.body_xpos[b] for b in self.obj_bids], np.float32).reshape(-1, 3),
                                     bool(done)))
        return obs, rew, done, info


class ScorerRecorder:
    def __init__(self, scorer):
        self.s = scorer
        self.calls = []

    def __call__(self, img, wrist, state, requested, alternatives, gen):
        assert len(list(alternatives)) == 0, "nominal campaign: no alternative rows"
        out = self.s(img, wrist, state, requested, alternatives, gen)
        assert list(out["tasks"]) == [requested, ""] + [requested] * N_SAMPLES and out["n_shared"] == 2, out["tasks"]
        ch = torch.from_numpy(np.ascontiguousarray(out["chunks"]))  # (B, 50, 7) normalised, float32 copy
        env_ch = self.s.post(ch.clone().to(self.s.device)).float().cpu().numpy()
        self.calls.append(dict(state=np.asarray(state, np.float32).copy(), chunks_env=env_ch.astype(np.float16),
                               post_row0_maxdiff=float(np.abs(env_ch[0] - out["executed"]).max())))
        return out


# ------------------------------------------------------------------ plan
def build_plan(preset: str) -> tuple[list[dict], list[dict]]:
    specs = NS.all_specs()
    items, units = [], []
    if preset in ("campaign", "topup_l10"):
        # topup_l10: same unit structure, libero_10 only, ordered seed by seed (early stop leaves complete seeds)
        seeds, benches = (SEEDS, CAMPAIGN_ORDER) if preset == "campaign" else (TOPUP_L10_SEEDS, ["libero_10"])
        for seed in seeds:
            for bench in benches:
                for b0 in range(0, N_INIT, UNIT):
                    for sp in specs[bench]:
                        u = dict(unit=len(units), bench=bench, task_id=sp["task_id"], task=sp["task"], seed=seed,
                                 inits=list(range(b0, b0 + UNIT)), keys=[])
                        for init in u["inits"]:
                            k = episode_key(sp["task"], seed, init)
                            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=bench, task_id=sp["task_id"],
                                              task=sp["task"], seed=seed, init=init,
                                              **({} if preset == "campaign" else
                                                 dict(reset_seed_from_seed=TOPUP_L10_RESET_FROM,
                                                      reset_index=init - b0 + 1))))
                            u["keys"].append(k)
                        units.append(u)
    elif preset == "validate":
        # 2 episodes per suite: task 0 / init 0 and task 9 / init 1, seed 0 (one unit per episode)
        for bench in CAMPAIGN_ORDER:
            for tid, init in [(0, 0), (9, 1)]:
                sp = specs[bench][tid]
                k = episode_key(sp["task"], 0, init)
                units.append(dict(unit=len(units), bench=bench, task_id=tid, task=sp["task"], seed=0, inits=[init], keys=[k]))
                items.append(dict(idx=len(items), key=k, unit=units[-1]["unit"], bench=bench, task_id=tid,
                                  task=sp["task"], seed=0, init=init))
    else:
        raise ValueError(preset)
    return items, units


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    items, units = build_plan(args.preset)
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=POLICY, hf_repo="lerobot/smolvla_libero", replan=REPLAN, n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES,
                record_attn=RECORD_ATTN, settle_steps=SETTLE, camera=CAMERA, row_layout=ROW_LAYOUT,
                max_steps=NS.MAX_STEPS, order=["libero_10"] if args.preset == "topup_l10" else CAMPAIGN_ORDER,
                seeds={"campaign": SEEDS, "topup_l10": TOPUP_L10_SEEDS}.get(args.preset, [0]),
                n_init=N_INIT, unit_size=UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout)",
                reset_seed="np.random.seed(crc32(f'reset|{seed}|{init}|{task}') % 2**31) right before env.reset()",
                software=sw, sw_id=sw_id(sw))
    if args.preset == "topup_l10":
        meta["reset_seed_from_seed"] = TOPUP_L10_RESET_FROM
        meta["reset_seed"] = (f"np.random.seed(crc32(f'reset|{TOPUP_L10_RESET_FROM}|{{init}}|{{task}}') % 2**31) right "
                              f"before env.reset() (reset seed of noise seed {TOPUP_L10_RESET_FROM}: same scene)")
        meta["reset_index"] = (
            "plan field reset_index = init % 10 + 1 = 1-based index of the episode's seeded hard reset since env "
            "creation (after the constructor reset and the worker's env.reset()). LIBERO appends one property sampler "
            "per hard reset to object_property_initializers, which all draw from np.random before the placement "
            "sampler, so fixture placement = f(reset seed, reset index). Campaign1 had reset index init % 10 + 1 for "
            "all libero_10 episodes; the worker recreates the env and/or performs dummy hard resets to reach it.")
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera"]:
            assert old_meta[k] == meta[k], (k, old_meta[k], meta[k])
        if old_meta.get("sw_id") != meta["sw_id"]:
            print(f"NOTE: software id changed {old_meta.get('sw_id')} -> {meta['sw_id']} (recorded per episode)")
            hist = old_meta.setdefault("sw_history", [])
            hist.append(dict(time=meta["created"], sw_id=meta["sw_id"], software=sw))
            json.dump(old_meta, open(camp / "meta.json", "w"), indent=1)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}")


# ------------------------------------------------------------------ worker
class Queue:
    def __init__(self, camp: Path, worker: str, launch: str):
        self.camp, self.worker, self.launch = camp, worker, launch
        self.units = read_jsonl(camp / "units.jsonl")
        self.items = {x["key"]: x for x in read_jsonl(camp / "plan.jsonl")}

    def _done(self):
        return {r["key"] for r in read_jsonl(self.camp / "episodes.jsonl")}

    def recover_orphans(self):
        """Episodes this worker name started in this launch but never finished => the process died in them:
        record them as crashed (skipped, not retried)."""
        with locked(self.camp):
            done = self._done()
            for c in read_jsonl(self.camp / "claims.jsonl"):
                if c.get("type") == "start" and c["launch"] == self.launch and c["worker"] == self.worker \
                        and c["key"] not in done:
                    it = self.items[c["key"]]
                    append_jsonl(self.camp / "episodes.jsonl", dict(
                        **it, success=None, error=f"worker process died during this episode (pid {c['pid']}); "
                                                  f"see worker log", worker=self.worker, launch=self.launch,
                        t_end=time.time(), crash_kind="process_died"))
                    done.add(c["key"])
                    print(f"[{time.strftime('%H:%M:%S')}] recorded orphaned episode as crashed: {c['key']}", flush=True)

    def next_unit(self):
        with locked(self.camp):
            done = self._done()
            claims = [c for c in read_jsonl(self.camp / "claims.jsonl") if c.get("type") == "unit"]
            mine = [c["unit"] for c in claims if c["launch"] == self.launch and c["worker"] == self.worker]
            taken = {c["unit"] for c in claims if c["launch"] == self.launch}
            # 1) continue own unfinished unit (after a worker restart); 2) first unclaimed unfinished unit in order
            for u in [self.units[i] for i in mine] + self.units:
                todo = [k for k in u["keys"] if k not in done]
                if not todo:
                    continue
                if u["unit"] in mine or u["unit"] not in taken:
                    if u["unit"] not in mine:
                        append_jsonl(self.camp / "claims.jsonl", dict(type="unit", unit=u["unit"], worker=self.worker,
                                                                      launch=self.launch, pid=os.getpid(), t=time.time()))
                    return u, todo
        return None, []

    def start(self, key):
        with locked(self.camp):
            append_jsonl(self.camp / "claims.jsonl", dict(type="start", key=key, worker=self.worker, launch=self.launch,
                                                          pid=os.getpid(), t=time.time()))

    def finish(self, rec):
        with locked(self.camp):
            append_jsonl(self.camp / "episodes.jsonl", rec)


def ep_filename(key: str) -> str:
    return key.replace("/", "__").replace("|", "__") + ".npz"


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from=None,
            reset_index=None) -> dict:
    task = spec["task"]
    gen = torch.Generator().manual_seed(noise_seed(task, seed, init))
    rs = reset_seed(task, seed if reset_from is None else reset_from, init)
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
    pol = ep["steps"][SETTLE:]
    sim = np.stack([s[0] for s in pol])
    env_done = np.array([s[4] for s in pol], bool)
    cond0 = arrs["cond"][:, 0]
    missing = [o for o in tracker.objects if o not in tracker.obj_bid]
    obj_quat = np.stack([s[2] for s in pol]); obj_pos32 = np.stack([s[3] for s in pol])
    if missing:  # objects without a resolvable root body: NaN like SceneTracker.positions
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
                   **({} if reset_from is None else dict(reset_seed_from_seed=reset_from)),
                   **({} if reset_index is None else dict(reset_index=reset_index)),
                   max_steps=spec["max_steps"], settle_steps=SETTLE, replan=REPLAN, n_samples=N_SAMPLES,
                   n_alt_max=N_ALT_MAX, row_layout=ROW_LAYOUT, policy=POLICY, camera=CAMERA,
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
    extra = {} if reset_from is None else dict(reset_seed=rs, noise_seed=noise_seed(task, seed, init))
    return dict(**extra, T=T, end_reason=info["end_reason"], success=success, env_success=env_success,
                env_check_final=env_check_final, cond_env_mismatch_steps=mismatch, n_calls=info["n_calls"],
                mean_infer_ms=info["mean_infer_ms"], median_infer_ms=float(np.median(arrs["infer_ms"])),
                post_row0_maxdiff=max(c["post_row0_maxdiff"] for c in scorer.calls), n_fixtures=len(ep["after_reset"]["fixture_names"]),
                file_bytes=out_path.stat().st_size)


SOFTWARE, SW_ID = None, None


def check_goal(envr, spec):
    gs = [" ".join(str(t).lower() for t in g) for g in envr.env.parsed_problem["goal_state"]]
    return gs == spec["candidates"][0]["goal"], gs


def cmd_worker(args):
    global SOFTWARE, SW_ID
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    for k, v in dict(replan=REPLAN, n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES, record_attn=RECORD_ATTN,
                     row_layout=ROW_LAYOUT, camera=CAMERA).items():
        assert meta[k] == v, f"campaign {k}={meta[k]} but code has {v}"
    SOFTWARE = software_info(); SW_ID = sw_id(SOFTWARE)
    q = Queue(camp, args.worker, args.launch)
    q.recover_orphans()
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    from vlafd.policy_smolvla import SmolVLAScorer  # noqa: E402

    torch.manual_seed(0); np.random.seed(0)
    specs = {sp["task"]: sp for b in NS.BENCHMARKS for sp in NS.nominal_specs(b)}
    scorer = ScorerRecorder(SmolVLAScorer(n_alt_max=N_ALT_MAX, n_samples=N_SAMPLES, record_attn=RECORD_ATTN))
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES")
    print(f"[{time.strftime('%H:%M:%S')}] worker {args.worker} pid {os.getpid()} launch {args.launch} GPU {gpu} "
          f"EGL {os.environ.get('MUJOCO_EGL_DEVICE_ID')} sw {SW_ID} ready", flush=True)
    env = envr = tracker = None
    cur_task = None
    n_done = 0
    n_resets = 0  # seeded episode resets on the current env since its creation (used only with plan field reset_index)
    while True:
        if (camp / "STOP").exists():
            print(f"[{time.strftime('%H:%M:%S')}] STOP file found -> exiting", flush=True)
            break
        unit, todo = q.next_unit()
        if unit is None:
            print(f"[{time.strftime('%H:%M:%S')}] queue empty -> exiting", flush=True)
            break
        spec = specs[unit["task"]]
        out_dir = camp / "episodes" / spec["benchmark"]
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"[{time.strftime('%H:%M:%S')}] unit {unit['unit']} {spec['task']} seed{unit['seed']} "
              f"inits {unit['inits'][0]}-{unit['inits'][-1]} ({len(todo)} to do)", flush=True)
        for key in todo:
            if (camp / "STOP").exists():
                break
            it = q.items[key]
            seed, init = it["seed"], it["init"]
            reset_from = it.get("reset_seed_from_seed")  # None (old presets) = reset seed of the episode's own seed
            assert reset_from == meta.get("reset_seed_from_seed"), (key, reset_from, meta.get("reset_seed_from_seed"))
            q.start(key)
            t0 = time.time()
            rec = dict(**it, file=f"episodes/{spec['benchmark']}/{ep_filename(key)}", worker=args.worker, gpu=gpu,
                       launch=args.launch, pid=os.getpid(), sw_id=SW_ID, t_start=t0)
            err, info = None, {}
            reset_index = it.get("reset_index")  # None (old presets) = whatever the env history gives
            n_dummy, recreated = 0, False
            try:
                if reset_index is not None and env is not None and cur_task == spec["task"] and n_resets >= reset_index:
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
                if reset_index is not None:
                    while n_resets < reset_index - 1:  # dummy hard resets (np.random is re-seeded before the real one)
                        env.reset(); n_resets += 1; n_dummy += 1
                    assert n_resets == reset_index - 1, (n_resets, reset_index)
                info = run_one(envr, tracker, scorer, spec, init_states, seed, init,
                               camp / "episodes" / spec["benchmark"] / ep_filename(key), reset_from=reset_from,
                               reset_index=reset_index)
                n_resets += 1
                if reset_index is not None:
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
                  f"{info.get('file_bytes', 0) / 1e6:.2f}MB wall={time.time() - t0:.1f}s"
                  + (f" ERROR {err.strip().splitlines()[-1]}" if err else ""), flush=True)
            if err and ("CUDA" in err or "EGL" in err or "out of memory" in err):
                print("fatal-looking error -> exit 3 (wrapper restarts the worker)", flush=True)
                sys.exit(3)
    if env is not None:
        env.close()
    print(f"[{time.strftime('%H:%M:%S')}] worker {args.worker} finished {n_done} episodes this process", flush=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--campaign", required=True)
    p.add_argument("--preset", default="campaign", choices=["campaign", "validate", "topup_l10"])
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
