"""[exp-C9P] Campaign 9 (direction D16, amortised rehearsal): SmolVLA on the ten LIBERO-10 tasks in NEW scenes sampled
from each task's own placement distribution (scripts/c9_sample_scenes.py, aprollout/c9_scene.py).

Same episode loop, policy, policy seeding, recording and npz / episodes.jsonl schema as campaign 1
(aprollout.rollout_nominal: run_one, EnvRecorder, ScorerRecorder, Queue; vlafd.rollout.run_episode unchanged:
env.reset -> set_init_state -> 10 dummy settle steps -> policy loop, replan 10, 4 extra noise rows, max 500 steps),
with these differences (rollout_nominal.py itself is NOT modified; this module subclasses / wraps it):
  * initial state: row `scene_row` of <campaign>/scenes/<task_name>.npy (plan field states_file) instead of a
    benchmark init-state file; the scene's fixture poses (<task_name>_meta.npz) are written into the model right after
    the episode's env.reset() (C9EnvRecorder.reset), so the scene does not depend on the reset seed / env history;
    fixture_pos / fixture_quat / model_body_pos / model_body_quat / sim_state_after_reset in the npz are recorded AFTER
    that (= the episode's actual scene); the reset's own fixture draw is kept as c9_fixture_pos_reset_drawn / _quat.
  * plan field init = 10000 + train index / 20000 + test index (never 0..49, so keys never collide with benchmark
    init numbers); key = rollout_nominal.episode_key(task, seed, init) = "<task>|seed<s>|init<init>";
    noise seed = rollout_nominal.noise_seed(task, seed, init) (crc32 of "seed|init|task", as campaign 1);
    reset seed = rollout_nominal.reset_seed(task, seed, init) (irrelevant for the scene, recorded).
  * extra npz arrays: first_img_agentview / first_img_wrist (uint8 256x256x3, both camera views exactly as fed to
    the policy at its first call, i.e. flipped [::-1, ::-1]; savez_compressed), c9_sim_state_t0 (float64 state at
    the first policy observation = after the 10 settle steps; equal to sim_state_settled), c9_scene_state (the
    states-file row), c9_obj_xpos_t0 / c9_obj_xquat_t0 (float64 world poses of SceneTracker.objects at t = 0),
    c9_fixture_* ; meta_json gets init_file = states file, scene fields, provenance (GPU name / UUID).
  * checks per episode (asserted; the episode is recorded as crashed otherwise): sim state after set_init_state ==
    scene row exactly; fixture body poses == scene's; first images present.
  * queue = aprollout.retry_queue.RetryQueue (crashed episodes re-run at the end, at most 3 attempts per key).
  * order of the worker: STOP file -> exit 0 BEFORE anything is loaded; LOCK check (sha256 of plan, units and every
    states / meta file against LOCK.json; a smoke campaign checks the states against campaign 9's LOCK) -> exit 4 on
    mismatch; gpuguard.assert_gpu1() (CUDA and EGL on GPU 1 only, exit 97 otherwise); only then the policy is loaded.
  * gpu recorded exactly as rollout_nominal: episodes.jsonl `gpu` = CUDA_VISIBLE_DEVICES, meta_json `gpu` =
    torch.cuda.get_device_name(0); plus provenance gpu_name / gpu_uuid (as rollout_perturb).

Usage:
  python -m aprollout.c9_rollout plan   --campaign data/smolvla_nominal/campaign9 --preset campaign9
  python -m aprollout.c9_rollout plan   --campaign data/smolvla_nominal/_smoke_c9 --preset smoke_c9
  python -m aprollout.c9_rollout worker --campaign data/smolvla_nominal/campaign9 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import sys
import time
import traceback
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("RUN_DIR", SRC.parents[1]))
C9_DIR = RUN_DIR / "data/smolvla_nominal/campaign9"  # owner of the scenes and of LOCK.json
PRESETS = ["campaign9", "smoke_c9"]
BENCH = "libero_10"
TRAIN_SEEDS = [0]
TEST_SEEDS = [0, 1]
UNIT = 10
SMOKE = [(2, "train", [0, 1]), (0, "train", [0, 1])]  # (task_id, split, scene indices): KITCHEN_SCENE3, LIVING_ROOM_SCENE2 basket


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def states_rel(task_name: str) -> str:
    return f"data/smolvla_nominal/campaign9/scenes/{task_name}.npy"


def meta_rel(task_name: str) -> str:
    return f"data/smolvla_nominal/campaign9/scenes/{task_name}_meta.npz"


# ------------------------------------------------------------------ plan
def build_plan(preset: str):
    from aprollout import c9_scene as C
    from aprollout import nominal_specs as NS
    from aprollout import rollout_nominal as RN
    specs = NS.nominal_specs(BENCH)
    row0 = {}
    off = 0
    for s in C.SPLIT_ORDER:
        row0[s] = off; off += C.SPLITS[s]
    if preset == "campaign9":
        groups = [(sp["task_id"], "train", seed, list(range(b0, b0 + UNIT)))
                  for seed in TRAIN_SEEDS for b0 in range(0, C.SPLITS["train"], UNIT) for sp in specs]
        groups += [(sp["task_id"], "test", seed, list(range(b0, b0 + UNIT)))
                   for seed in TEST_SEEDS for b0 in range(0, C.SPLITS["test"], UNIT) for sp in specs]
    elif preset == "smoke_c9":
        groups = [(tid, split, 0, idx) for tid, split, idx in SMOKE]
    else:
        raise ValueError(preset)
    items, units = [], []
    for tid, split, seed, idxs in groups:
        sp = specs[tid]
        u = dict(unit=len(units), bench=BENCH, task_id=tid, task=sp["task"], seed=seed, split=split,
                 inits=[C.scene_init(split, i) for i in idxs], keys=[])
        for i in idxs:
            init = C.scene_init(split, i)
            k = RN.episode_key(sp["task"], seed, init)
            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=BENCH, task_id=tid, task=sp["task"],
                              seed=seed, init=init, task_name=sp["task_name"], scene_split=split, scene_index=i,
                              scene_seed=C.scene_seed(sp["task_name"], split, i), scene_row=row0[split] + i,
                              states_file=states_rel(sp["task_name"]), scene_meta_file=meta_rel(sp["task_name"])))
            u["keys"].append(k)
        units.append(u)
    return items, units


def software_info() -> dict:
    """rollout_nominal.software_info (versions, md5 of its sources, HF commits) + md5 of the campaign-9 sources."""
    from aprollout import rollout_nominal as RN
    sw = RN.software_info()
    for p in [SRC / "c9_rollout.py", SRC / "c9_scene.py", SRC / "retry_queue.py", SRC / "rollout_perturb.py"]:
        sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    return sw


def lock_entries(items) -> dict:
    files = sorted({it["states_file"] for it in items} | {it["scene_meta_file"] for it in items})
    return {f: sha256(RUN_DIR / f) for f in files}


def cmd_plan(args):
    if os.environ.get("CUDA_VISIBLE_DEVICES") == "":  # CPU-only plan: make sure robosuite cannot load a GL backend
        from aprollout import c9_simenv as E
        E.enable_nogl()
    from aprollout import c9_scene as C
    from aprollout import nominal_specs as NS
    from aprollout import rollout_nominal as RN
    camp = Path(args.campaign)
    items, units = build_plan(args.preset)
    for f in sorted({it["states_file"] for it in items}):
        n = np.load(RUN_DIR / f, mmap_mode="r").shape[0]
        assert n == sum(C.SPLITS.values()), (f, n)
    camp.mkdir(parents=True, exist_ok=True)
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=RN.POLICY, hf_repo="lerobot/smolvla_libero", replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX,
                n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN, settle_steps=RN.SETTLE, camera=RN.CAMERA,
                row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS, order=[BENCH],
                seeds=dict(train=TRAIN_SEEDS, test=TEST_SEEDS) if args.preset == "campaign9" else [0],
                n_init=None, unit_size=UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout / campaign 1), init = plan field",
                reset_seed="np.random.seed(crc32(f'reset|{seed}|{init}|{task}') % 2**31) right before env.reset(); the "
                           "scene does not depend on it (fixtures and state are installed afterwards)",
                c9=dict(
                    scenes="data/smolvla_nominal/campaign9/scenes/<task_name>.npy rows (train 0..499, test 500..599, "
                           "reserve 600..1099) + <task_name>_meta.npz (fixture poses per row); sampler "
                           "scripts/c9_sample_scenes.py, definition aprollout/c9_scene.py",
                    init_field="init = 10000 + train index | 20000 + test index (30000 + reserve index, not planned)",
                    scene_seed="crc32(f'c9scene|{task_name}|{split}|{index}') % 2**31",
                    install="after env.reset(): model body_pos / body_quat of every fixture root := scene's; then "
                            "LIBERO set_init_state(scene row); settle steps unchanged",
                    frames="first_img_agentview / first_img_wrist uint8 as fed to the policy at its first call",
                    order="campaign9: all training units (scene blocks of 10, round robin over the 10 tasks, seed 0), "
                          "then test units seed 0, then test units seed 1" if args.preset == "campaign9" else "smoke",
                    lock="LOCK.json of data/smolvla_nominal/campaign9 (sha256 of plan, units, states and meta files)"),
                retry="crashed episodes are re-run at the end of the queue (aprollout.retry_queue, at most 3 attempts "
                      "per key; the last record of a key counts)",
                software=sw, sw_id=RN.sw_id(sw))
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        verify_lock(camp, items)
        print("LOCK.json matches")
        return
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    if args.preset == "campaign9":
        lock = dict(created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), preset=args.preset,
                    n_episodes=len(items), n_train=sum(it["scene_split"] == "train" for it in items),
                    n_test=sum(it["scene_split"] == "test" for it in items),
                    sha256={"plan.jsonl": sha256(camp / "plan.jsonl"), "units.jsonl": sha256(camp / "units.jsonl"),
                            **lock_entries(items)},
                    test_keys=[it["key"] for it in items if it["scene_split"] == "test"],
                    test_scenes=sorted({f"{it['task_name']}|test{it['scene_index']}" for it in items
                                        if it["scene_split"] == "test"}),
                    rule="test scenes (plan field scene_split == 'test') are evaluation data under DR-A1: their "
                         "episodes are never read during development",
                    paths="sha256 keys: plan.jsonl / units.jsonl relative to this directory, others relative to the run dir")
        json.dump(lock, open(camp / "LOCK.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}")


def verify_lock(camp: Path, items=None) -> dict:
    """campaign9: plan/units/states/meta hashes == LOCK.json; smoke: states/meta hashes == campaign 9's LOCK.json."""
    lock = json.load(open(C9_DIR / "LOCK.json"))
    if items is None:
        items = [json.loads(l) for l in open(camp / "plan.jsonl") if l.strip()]
    bad = []
    if camp.resolve() == C9_DIR.resolve():
        for f in ["plan.jsonl", "units.jsonl"]:
            if sha256(camp / f) != lock["sha256"][f]:
                bad.append(f)
    for f, h in lock_entries(items).items():
        if lock["sha256"].get(f) != h:
            bad.append(f)
    if bad:
        raise SystemExit(f"[c9_rollout] REFUSED: sha256 differs from {C9_DIR / 'LOCK.json'} for {bad}")
    return lock


# ------------------------------------------------------------------ recorders / run_one
def make_classes():
    from aprollout import c9_scene as C
    from aprollout import rollout_nominal as RN
    from aprollout import rollout_perturb as RP

    class C9EnvRecorder(RN.EnvRecorder):
        """EnvRecorder + scene installation after the reset + t = 0 poses."""

        def __init__(self, env):
            super().__init__(env)
            self.scene = None  # dict(fx_names, fx_pos, fx_quat) set by run_one before every episode
            self.c9 = None

        def begin(self, reset_seed, obj_bids):
            super().begin(reset_seed, obj_bids)
            self.c9 = {}

        def reset(self):
            ret = super().reset()  # seeds np.random, LIBERO reset, records after_reset (reset's own fixture draw)
            if self.ep is not None and self.scene is not None:
                drawn = self.ep["after_reset"]
                self.c9["fixture_pos_reset_drawn"] = drawn["fixture_pos"]
                self.c9["fixture_quat_reset_drawn"] = drawn["fixture_quat"]
                C.impose_fixtures(self._env, self.scene["fx_names"], self.scene["fx_pos"], self.scene["fx_quat"])
                inner = self._inner()
                m = inner.sim.model
                fx = sorted(inner.fixtures_dict.keys())
                fb = [m.body_name2id(inner.fixtures_dict[k].root_body) for k in fx]
                self.ep["after_reset"] = dict(  # same fields as rollout_nominal.EnvRecorder.reset, now = actual scene
                    fixture_names=np.array(fx, dtype=str),
                    fixture_pos=np.array([m.body_pos[b] for b in fb], np.float64).reshape(-1, 3),
                    fixture_quat=np.array([m.body_quat[b] for b in fb], np.float64).reshape(-1, 4),
                    body_names=drawn["body_names"],
                    model_body_pos=np.array(m.body_pos, np.float64), model_body_quat=np.array(m.body_quat, np.float64),
                    model_xml_zlib=drawn["model_xml_zlib"],
                    sim_state_after_reset=np.asarray(self._env.get_sim_state(), np.float64).copy())
            return ret

        def step(self, action):
            ret = super().step(action)
            if self.ep is not None and self.c9 is not None and len(self.ep["steps"]) == RN.SETTLE:
                d = self._inner().sim.data
                self.c9["obj_xpos_t0"] = np.array([d.body_xpos[b] for b in self.obj_bids], np.float64).reshape(-1, 3)
                self.c9["obj_xquat_t0"] = np.array([d.body_xquat[b] for b in self.obj_bids], np.float64).reshape(-1, 4)
            return ret

    return C9EnvRecorder, RP.FirstImageScorerRecorder


def gpu_info():
    try:
        import torch
        pr = torch.cuda.get_device_properties(0)
        return pr.name, str(pr.uuid)
    except Exception:
        return None, None


def augment_record(out_path: Path, it: dict, scene_row: np.ndarray, scene_fx: dict, c9: dict, first_img, first_wrist,
                   prov: dict):
    """add the campaign-9 arrays / meta fields to the npz written by rollout_nominal.run_one (atomic rewrite)."""
    from aprollout import rollout_nominal as RN
    with np.load(out_path, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    meta_ep = json.loads(str(arrs["meta_json"]))
    assert meta_ep["key"] == it["key"], (meta_ep["key"], it["key"])
    d_init = float(np.abs(np.asarray(arrs["sim_state_after_init"], np.float64) - scene_row).max())
    d_fx = float(np.abs(np.asarray(arrs["fixture_pos"], np.float64) - scene_fx["fx_pos"]).max()) if len(scene_fx["fx_names"]) else 0.0
    d_fq = float(np.abs(np.asarray(arrs["fixture_quat"], np.float64) - scene_fx["fx_quat"]).max()) if len(scene_fx["fx_names"]) else 0.0
    assert d_init == 0.0, f"sim state after set_init_state differs from the scene row by {d_init}"
    assert d_fx == 0.0 and d_fq == 0.0, f"fixture poses differ from the scene's by {d_fx} / {d_fq}"
    assert first_img is not None and first_wrist is not None and first_img.dtype == np.uint8
    meta_ep.update(init_file=it["states_file"], c9_scene_split=it["scene_split"], c9_scene_index=it["scene_index"],
                   c9_scene_seed=it["scene_seed"], c9_scene_row=it["scene_row"], c9_scene_meta_file=it["scene_meta_file"],
                   c9_check=dict(state_after_init_vs_scene=d_init, fixture_pos=d_fx, fixture_quat=d_fq),
                   provenance=prov)
    arrs.update(meta_json=np.array(json.dumps(meta_ep)),
                first_img_agentview=np.asarray(first_img, np.uint8), first_img_wrist=np.asarray(first_wrist, np.uint8),
                c9_sim_state_t0=np.asarray(arrs["sim_state_settled"], np.float64),
                c9_scene_state=np.asarray(scene_row, np.float64),
                c9_obj_xpos_t0=c9["obj_xpos_t0"], c9_obj_xquat_t0=c9["obj_xquat_t0"],
                c9_fixture_pos=np.asarray(scene_fx["fx_pos"], np.float64).reshape(-1, 3),
                c9_fixture_quat=np.asarray(scene_fx["fx_quat"], np.float64).reshape(-1, 4),
                c9_fixture_pos_reset_drawn=np.asarray(c9["fixture_pos_reset_drawn"], np.float64).reshape(-1, 3),
                c9_fixture_quat_reset_drawn=np.asarray(c9["fixture_quat_reset_drawn"], np.float64).reshape(-1, 4))
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, out_path)
    return dict(c9_state_after_init_diff=d_init, c9_fixture_diff=max(d_fx, d_fq))


class SceneStore:
    def __init__(self):
        self.cache = {}

    def get(self, it):
        f = it["states_file"]
        if f not in self.cache:
            st = np.load(RUN_DIR / f, allow_pickle=False)
            mz = np.load(RUN_DIR / it["scene_meta_file"], allow_pickle=False)
            self.cache[f] = (st, dict(names=[str(x) for x in mz["fixture_names"]], pos=mz["fixture_pos"],
                                      quat=mz["fixture_quat"], split=mz["split"], index=mz["index"], seed=mz["seed"]))
        st, m = self.cache[f]
        r = it["scene_row"]
        assert str(m["split"][r]) == it["scene_split"] and int(m["index"][r]) == it["scene_index"] and \
            int(m["seed"][r]) == it["scene_seed"], ("scene row does not match the plan", it["key"])
        return np.array(st[r], np.float64), dict(fx_names=m["names"], fx_pos=np.array(m["pos"][r]),
                                                 fx_quat=np.array(m["quat"][r]))


# ------------------------------------------------------------------ worker
def cmd_worker(args):
    camp = Path(args.campaign)
    if (camp / "STOP").exists():  # before anything is imported / loaded (no CUDA, no EGL, no policy)
        print(f"[{time.strftime('%H:%M:%S')}] STOP file found -> exiting before loading anything", flush=True)
        return 0
    meta = json.load(open(camp / "meta.json"))
    assert meta["preset"] in PRESETS, meta["preset"]
    verify_lock(camp)
    sys.path.insert(0, str(RUN_DIR / "src"))
    from gpuguard import assert_gpu1
    assert_gpu1()  # CUDA_VISIBLE_DEVICES=1, MUJOCO_EGL_DEVICE_ID=1, GPU numbering verified; exit 97 otherwise
    if os.environ.get("C9_TEST_STOP_AFTER_GUARD") == "1":  # unit-test hook (scripts/c9_tests.py worker): never load
        print("C9_TEST_STOP_AFTER_GUARD: guard passed -> exiting before the policy is loaded", flush=True)
        return 5
    import torch
    from aprollout import rollout_nominal as RN
    from aprollout import nominal_specs as NS
    from aprollout.retry_queue import RetryQueue
    from vlafd import rollout as R
    from vlafd import specs as S
    for k, v in dict(replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX, n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN,
                     row_layout=RN.ROW_LAYOUT, camera=RN.CAMERA).items():
        assert meta[k] == v, f"campaign {k}={meta[k]} but code has {v}"
    RN.SOFTWARE = software_info(); RN.SW_ID = RN.sw_id(RN.SOFTWARE)
    EnvRec, ScorerRec = make_classes()
    q = RetryQueue(camp, args.worker, args.launch)
    q.recover_orphans()
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    from vlafd.policy_smolvla import SmolVLAScorer  # noqa: E402

    torch.manual_seed(0); np.random.seed(0)
    specs = {sp["task"]: sp for sp in NS.nominal_specs(BENCH)}
    scorer = ScorerRec(SmolVLAScorer(n_alt_max=RN.N_ALT_MAX, n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN))
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES")
    gname, guuid = gpu_info()
    proc = dict(start_time=time.time(), start_str=time.strftime("%Y-%m-%d %H:%M:%S"), n_episodes=0)
    print(f"[{time.strftime('%H:%M:%S')}] c9 worker {args.worker} pid {os.getpid()} launch {args.launch} GPU {gpu} "
          f"({gname} {guuid}) EGL {os.environ.get('MUJOCO_EGL_DEVICE_ID')} sw {RN.SW_ID} ready", flush=True)
    store = SceneStore()
    env = envr = tracker = None
    cur_task = None
    n_done = 0
    while True:
        if (camp / "STOP").exists():
            print(f"[{time.strftime('%H:%M:%S')}] STOP file found -> exiting", flush=True)
            break
        unit, todo = q.next_unit()
        if unit is None:
            print(f"[{time.strftime('%H:%M:%S')}] queue empty -> exiting", flush=True)
            break
        spec = specs[unit["task"]]
        (camp / "episodes" / BENCH).mkdir(parents=True, exist_ok=True)
        print(f"[{time.strftime('%H:%M:%S')}] unit {unit['unit']} {spec['task']} seed{unit['seed']} "
              f"inits {unit['inits'][0]}-{unit['inits'][-1]} ({len(todo)} to do)", flush=True)
        for key in todo:
            if (camp / "STOP").exists():
                break
            it = q.items[key]
            seed, init = it["seed"], it["init"]
            q.start(key)
            t0 = time.time()
            out_path = camp / "episodes" / BENCH / RN.ep_filename(key)
            rec = dict(**it, file=f"episodes/{BENCH}/{RN.ep_filename(key)}", worker=args.worker, gpu=gpu,
                       launch=args.launch, pid=os.getpid(), sw_id=RN.SW_ID, t_start=t0)
            err, info = None, {}
            try:
                if cur_task != spec["task"] or env is None:
                    if env is not None:
                        env.close()
                    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=RN.CAMERA,
                                             camera_widths=RN.CAMERA)
                    env.seed(seed)
                    env.reset()
                    envr = EnvRec(env)
                    tracker = R.SceneTracker(envr)
                    ok, gs = RN.check_goal(envr, spec)
                    assert ok, f"spec goal {spec['candidates'][0]['goal']} != env goal_state {gs}"
                    cur_task = spec["task"]
                row, fx = store.get(it)
                envr.scene = fx
                scorer.first_img = scorer.first_wrist = None
                prov = dict(host=socket.gethostname(), proc_pid=os.getpid(), proc_start=proc["start_str"],
                            proc_episode_index=proc["n_episodes"], cuda_visible_devices=gpu,
                            egl_device=os.environ.get("MUJOCO_EGL_DEVICE_ID"), gpu_name=gname, gpu_uuid=guuid)
                proc["n_episodes"] += 1
                try:
                    info = RN.run_one(envr, tracker, scorer, spec, {init: row}, seed, init, out_path)
                finally:
                    envr.scene = None
                info.update(augment_record(out_path, it, row, fx, envr.c9, scorer.first_img, scorer.first_wrist, prov))
                info.update(gpu_name=gname, gpu_uuid=guuid, file_bytes=out_path.stat().st_size)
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
                  f"succ={info.get('success')} env={info.get('env_success')} calls={info.get('n_calls')} "
                  f"{info.get('file_bytes', 0) / 1e6:.2f}MB wall={time.time() - t0:.1f}s"
                  + (f" ERROR {err.strip().splitlines()[-1]}" if err else ""), flush=True)
            if err and ("CUDA" in err or "EGL" in err or "out of memory" in err):
                print("fatal-looking error -> exit 3 (wrapper restarts the worker)", flush=True)
                sys.exit(3)
    if env is not None:
        env.close()
    print(f"[{time.strftime('%H:%M:%S')}] c9 worker {args.worker} finished {n_done} episodes this process", flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--campaign", required=True)
    p.add_argument("--preset", required=True, choices=PRESETS)
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    if args.cmd == "plan":
        cmd_plan(args)
    else:
        sys.exit(cmd_worker(args) or 0)


if __name__ == "__main__":
    main()
