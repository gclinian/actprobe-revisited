"""[exp-C10P] Campaign 10 (direction D17, "branching"): replay a valid GPU-1 SmolVLA LIBERO-10 rollout (campaign 1 /
campaign 2, exact-replicate set E) with its own noise stream up to a branch call, then continue with a FRESH noise
stream; m = 4 continuations per base rollout and branch time (q = .25, .50), plus no-reseed fidelity controls.

Noise mechanics (established from the code; see results/method_own/c10_prepare.md section 1):
  * the ONLY random stream of an episode after its seeded hard reset is the per-episode torch.Generator
    `gen = torch.Generator().manual_seed(noise_seed(task, seed, init))` created in aprollout.rollout_nominal.run_one
    (noise_seed = crc32(f"{seed}|{init}|{task}") % 2**31) and passed unchanged to every policy call by
    vlafd.rollout.run_episode; vlafd.policy_smolvla.SmolVLAScorer.__call__ draws
    eps = torch.randn(1 + 4, 50, 32, generator=gen) once per call (row 0 = executed, rows 1-4 = the extra samples)
    and passes it as `noise` to SmolVLAPolicy.predict_action_chunk (lerobot sample_actions uses the given noise and
    draws nothing itself; policy.reset() before every call: no queue / history carried between calls);
  * np.random is seeded right before env.reset() (EnvRecorder.reset, reset seed) and consumed only by the reset
    (fixture / property samplers); nothing consumes np.random, python random or torch's global RNG during
    set_init_state, the settle steps and the policy steps (renderer-free probe, all 10 tasks,
    scratch/c10/c10_probe_rng.json; checked again per episode at run time: c10_rng_* fields below).
  => Branch = from policy call `branch_call` on, the scorer is handed a NEW generator
     torch.Generator().manual_seed(branch_seed) instead of the episode's own; nothing else changes (same scene, same
     reset seed / reset index, same policy settings, same recording). Calls 0 .. branch_call-1 consume the base
     rollout's own stream exactly as in the original episode.
  * The policy is called whenever the replan queue (10 actions) is empty, i.e. at env steps t = 0, 10, 20, ... (the
    queue is refilled with the first 10 actions of the executed chunk). branch_call = ceil(q * max_steps / 10),
    branch_step = 10 * branch_call: the first policy call at or after step q * max_steps (suite step limit,
    LIBERO-10: 500 -> q .25: call 13, step 130; q .50: call 25, step 250). At that boundary the queue is empty, so no
    queued action of the base rollout is discarded or re-drawn.
  * branch_seed = crc32(f"c10branch|{base_key}|q{100 q}|cont{i}") % 2**31 (deterministic in base key, branch time and
    continuation index); a control (control = True) has branch_seed None: the generator is never swapped (plain
    replay through the whole episode; its outcome / actions should equal the base record).

Per episode the worker
  1. recreates the base rollout's scene exactly as campaigns 1 / 2 did: fresh OffScreenRenderEnv, env.seed(seed),
     env.reset(), EnvRecorder + SceneTracker (aprollout.rollout_nominal / vlafd.rollout, unchanged), reset_index - 1
     dummy hard resets, then aprollout.rollout_nominal.run_one (seeded reset with the base's reset seed, base init
     state, 10 settle steps, policy loop, replan 10, 4 extra noise rows, npz schema of campaigns 1 / 2);
  2. compares the replayed prefix with the base record (compare_prefix: chunks, env-space chunks, executed actions,
     proprio state fed to the policy, sim state; first differing call, max abs differences) and the scene
     (compare_scene); a diverged prefix is NOT aborted: the episode runs to the end and is marked
     (c10_prefix_identical = False);
  3. rewrites the npz atomically with meta_json key = the campaign-10 key and the c10_* fields / arrays.
Worker order: STOP file -> exit 0 before anything is imported / loaded; LOCK check (sha256 of plan, units and of
every base record file against LOCK.json) -> exit 4; gpuguard.assert_gpu1() (exit 97); only then torch / the policy.

Usage:
  python -m aprollout.c10_branch worker --campaign data/smolvla_nominal/campaign10 --worker w0 --launch <id>
(plans are written by scripts/c10_plan.py)
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
import zlib
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("RUN_DIR", SRC.parents[1]))
C10_DIR = RUN_DIR / "data/smolvla_nominal/campaign10"  # owner of LOCK.json
BENCH = "libero_10"
QS = (0.25, 0.50)
M_CONT = 4
REPLAN = 10          # = aprollout.rollout_nominal.REPLAN (asserted in the worker)
MAX_STEPS = 500      # LIBERO-10 step limit (= aprollout.nominal_specs.MAX_STEPS['libero_10'], asserted in the worker)
PRESETS = ("campaign10", "smoke_c10")
EXIT_LOCK = 4


# ------------------------------------------------------------------ definitions (pure, unit-tested)
def branch_point(q: float, max_steps: int = MAX_STEPS, replan: int = REPLAN) -> tuple[int, int]:
    """(branch_call, branch_step): the first policy call at or after env step q * max_steps. Policy calls happen at
    t = replan * k (run_episode refills the queue with `replan` actions when it is empty)."""
    c = int(math.ceil(round(q * max_steps, 9) / replan))
    return c, replan * c


def branch_seed(base_key: str, q: float, cont: int) -> int:
    return zlib.crc32(f"c10branch|{base_key}|q{int(round(100 * q))}|cont{int(cont)}".encode()) % (2 ** 31)


def c10_key(base_key: str, q: float, cont, control: bool) -> str:
    return f"{base_key}|c10q{int(round(100 * q))}|" + ("control" if control else f"cont{int(cont)}")


def running_at(T: int, branch_step: int) -> bool:
    """The base rollout is still running at the branch step = the policy is called at branch_step = T > branch_step
    (an episode that ends at T stops before the call at step T)."""
    return int(T) > int(branch_step)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _first_diff_call(per_call_equal: np.ndarray):
    bad = np.flatnonzero(~np.asarray(per_call_equal, bool))
    return int(bad[0]) if len(bad) else None


def _maxabs(a, b):
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    if a.size == 0:
        return 0.0
    d = np.abs(a - b)
    d = np.where(np.isnan(a) & np.isnan(b), 0.0, d)
    return float(np.nanmax(d)) if d.size else 0.0


def compare_prefix(base: dict, rep: dict, branch_call: int, branch_step: int, replan: int = REPLAN) -> dict:
    """Replayed prefix vs base record. Arrays (npz names): chunks / chunks_env (n_calls, 6, 50, 7), action (T, 7),
    call_state (n_calls, 8), sim_state (T, D). Prefix = calls 0 .. branch_call-1 (their chunks), env steps
    0 .. branch_step-1 (executed actions, sim states) and the proprio state fed to the policy at calls
    0 .. branch_call (the observation AT the branch call included: it is the state the continuation starts from).
    Identity = exact equality (float16 / float32 as recorded, NaN == NaN)."""
    c, s = int(branch_call), int(branch_step)
    nb, nr = len(base["call_t"]), len(rep["call_t"])
    Tb, Tr = len(base["action"]), len(rep["action"])
    out = dict(c10_prefix_calls=c, c10_prefix_steps=s, c10_base_n_calls=nb, c10_rep_n_calls=nr)
    ok_len = nb > c and nr > c and Tb >= s and Tr >= s
    cc = min(c, nb, nr)
    eq_call = np.ones(cc, bool)
    for name in ("chunks", "chunks_env"):
        a, b = np.asarray(base[name][:cc]), np.asarray(rep[name][:cc])
        e = np.array([np.array_equal(a[k], b[k], equal_nan=True) for k in range(cc)], bool)
        out[f"c10_prefix_{name}_identical"] = bool(e.all() and cc == c)
        out[f"c10_prefix_{name}_maxabs"] = _maxabs(a, b)
        eq_call &= e
    ss = min(s, Tb, Tr)
    a, b = np.asarray(base["action"][:ss]), np.asarray(rep["action"][:ss])
    e_step = np.array([np.array_equal(a[t], b[t], equal_nan=True) for t in range(ss)], bool)
    out["c10_prefix_actions_identical"] = bool(e_step.all() and ss == s)
    out["c10_prefix_action_maxabs"] = _maxabs(a, b)
    out["c10_prefix_first_diff_step"] = None if e_step.all() else int(np.flatnonzero(~e_step)[0])
    a, b = np.asarray(base["sim_state"][:ss]), np.asarray(rep["sim_state"][:ss])
    e_sim = np.array([np.array_equal(a[t], b[t], equal_nan=True) for t in range(ss)], bool)
    out["c10_prefix_sim_identical"] = bool(e_sim.all() and ss == s)
    out["c10_prefix_sim_maxabs"] = _maxabs(a, b)
    ks = min(c + 1, nb, nr)
    a, b = np.asarray(base["call_state"][:ks]), np.asarray(rep["call_state"][:ks])
    e_cs = np.array([np.array_equal(a[k], b[k], equal_nan=True) for k in range(ks)], bool)
    out["c10_prefix_call_state_identical"] = bool(e_cs.all() and ks == c + 1)
    out["c10_state_at_branch_identical"] = bool(ks == c + 1 and np.array_equal(a[c], b[c], equal_nan=True)) \
        if ks == c + 1 else False
    out["c10_prefix_call_state_maxabs"] = _maxabs(a, b)
    # first differing policy call over all criteria (a step t belongs to call t // replan)
    firsts = [_first_diff_call(eq_call), _first_diff_call(e_cs)]
    if not e_step.all():
        firsts.append(int(np.flatnonzero(~e_step)[0]) // replan)
    if not e_sim.all():
        firsts.append(int(np.flatnonzero(~e_sim)[0]) // replan)
    firsts = [f for f in firsts if f is not None]
    out["c10_prefix_first_diff_call"] = min(firsts) if firsts else None
    out["c10_prefix_identical"] = bool(ok_len and out["c10_prefix_chunks_identical"] and
                                       out["c10_prefix_chunks_env_identical"] and out["c10_prefix_actions_identical"]
                                       and out["c10_prefix_sim_identical"] and out["c10_prefix_call_state_identical"])
    out["c10_prefix_length_ok"] = bool(ok_len)
    return out


def compare_full(base: dict, rep: dict) -> dict:
    """Whole-episode comparison (controls): same length, every chunk / action / sim state equal."""
    nb, nr = len(base["call_t"]), len(rep["call_t"])
    Tb, Tr = len(base["action"]), len(rep["action"])
    same_len = nb == nr and Tb == Tr
    n = min(nb, nr)
    e = np.array([np.array_equal(np.asarray(base["chunks"][k]), np.asarray(rep["chunks"][k]), equal_nan=True) and
                  np.array_equal(np.asarray(base["chunks_env"][k]), np.asarray(rep["chunks_env"][k]), equal_nan=True)
                  for k in range(n)], bool)
    T = min(Tb, Tr)
    a_b, a_r = np.asarray(base["action"][:T]), np.asarray(rep["action"][:T])
    s_b, s_r = np.asarray(base["sim_state"][:T]), np.asarray(rep["sim_state"][:T])
    ea = np.array_equal(a_b, a_r, equal_nan=True)
    es = np.array_equal(s_b, s_r, equal_nan=True)
    firsts = [_first_diff_call(e)]
    for x, y, ok in ((a_b, a_r, ea), (s_b, s_r, es)):
        if not ok:
            st = np.array([np.array_equal(x[t], y[t], equal_nan=True) for t in range(T)], bool)
            firsts.append(int(np.flatnonzero(~st)[0]) // REPLAN)
    firsts = [f for f in firsts if f is not None]
    first = min(firsts) if firsts else None
    if first is None and not same_len:
        first = n
    return dict(c10_full_identical=bool(same_len and e.all() and ea and es), c10_full_same_length=bool(same_len),
                c10_full_first_diff_call=first, c10_full_chunks_identical=bool(same_len and e.all()),
                c10_full_actions_identical=bool(same_len and ea), c10_full_sim_identical=bool(same_len and es))


SCENE_ARRAYS = ("sim_state_after_reset", "sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
                "model_body_pos", "model_body_quat")


def compare_scene(base: dict, rep: dict) -> dict:
    out, ok = {}, True
    for k in SCENE_ARRAYS:
        a, b = np.asarray(base[k]), np.asarray(rep[k])
        same = a.shape == b.shape and np.array_equal(a, b, equal_nan=True)
        out[f"c10_scene_{k}_maxabs"] = _maxabs(a, b) if a.shape == b.shape else float("inf")
        ok &= bool(same)
    same_names = [str(x) for x in np.asarray(base["fixture_names"])] == [str(x) for x in np.asarray(rep["fixture_names"])] \
        and [str(x) for x in np.asarray(base["body_names"])] == [str(x) for x in np.asarray(rep["body_names"])]
    out["c10_scene_identical"] = bool(ok and same_names)
    return out


def gen_state_md5(gen) -> str:
    return hashlib.md5(gen.get_state().numpy().tobytes()).hexdigest()


# ------------------------------------------------------------------ plan / LOCK helpers
def read_jsonl(p: Path) -> list[dict]:
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def lock_files(items) -> list[str]:
    """base record files (relative to RUN_DIR) the plan depends on."""
    return sorted({it["base_file"] for it in items})


def verify_lock(camp: Path, items=None, check_files: bool = True) -> dict:
    """campaign10: sha256 of plan.jsonl / units.jsonl == LOCK.json and every base file's sha256 == LOCK.json;
    smoke: every plan item must be an item of campaign 10's plan (same fields apart from idx / unit) and the base
    files must match campaign 10's LOCK. Raises SystemExit (code EXIT_LOCK) on mismatch."""
    camp = Path(camp)
    lock_p = C10_DIR / "LOCK.json"
    if not lock_p.exists():
        print(f"[c10_branch] REFUSED: {lock_p} missing", file=sys.stderr)
        raise SystemExit(EXIT_LOCK)
    lock = json.load(open(lock_p))
    if items is None:
        items = read_jsonl(camp / "plan.jsonl")
    bad = []
    if camp.resolve() == C10_DIR.resolve():
        for f in ("plan.jsonl", "units.jsonl"):
            if not (camp / f).exists() or sha256(camp / f) != lock["sha256"][f]:
                bad.append(f)
        if len(items) != lock["n_episodes"]:
            bad.append(f"n_episodes {len(items)} != {lock['n_episodes']}")
    else:
        main = {it["key"]: it for it in read_jsonl(C10_DIR / "plan.jsonl")}
        strip = lambda d: {k: v for k, v in d.items() if k not in ("idx", "unit")}  # noqa: E731
        for it in items:
            if it["key"] not in main or strip(main[it["key"]]) != strip(it):
                bad.append(f"item {it['key']} not in campaign 10's plan")
    if check_files:
        for f in lock_files(items):
            h = lock.get("base_sha256", {}).get(f)
            p = RUN_DIR / f
            if h is None or not p.exists() or sha256(p) != h:
                bad.append(f)
    if bad:
        print(f"[c10_branch] REFUSED: plan / base files differ from {lock_p}: {bad[:10]}{' ...' if len(bad) > 10 else ''}",
              file=sys.stderr)
        raise SystemExit(EXIT_LOCK)
    return lock


def load_arrays(p: Path) -> dict:
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


# ------------------------------------------------------------------ recorder (needs torch; imported lazily)
def make_scorer_class():
    import torch
    from aprollout import rollout_nominal as RN

    def _h_torch():
        return hashlib.md5(torch.random.get_rng_state().numpy().tobytes()).hexdigest()

    def _h_cuda():
        try:
            return hashlib.md5(torch.cuda.get_rng_state().numpy().tobytes()).hexdigest() if torch.cuda.is_available() else ""
        except Exception:
            return ""

    def _h_np():
        st = np.random.get_state()
        return hashlib.md5(st[1].tobytes() + str(st[2:]).encode()).hexdigest()

    class C10ScorerRecorder(RN.ScorerRecorder):
        """rollout_nominal.ScorerRecorder (observes the scorer; unchanged) + the branch: from call `branch_call` on
        the scorer gets the fresh generator instead of the episode's own. Also audits the other RNGs per call."""

        def configure(self, branch_call: int, seed):
            self.branch_call = int(branch_call)
            self.branch_seed = seed
            self.gen_branch = None if seed is None else torch.Generator().manual_seed(int(seed))
            self.gen_md5, self.gen_swapped = [], []
            self.audit = dict(torch_cpu_changed_in_call=0, torch_cuda_changed_in_call=0, np_changed_in_call=0,
                              np_changed_between_calls=0)
            self._np_last = None

        def __call__(self, img, wrist, state, requested, alternatives, gen):
            k = len(self.calls)  # index of this policy call (run_one resets .calls before the episode)
            g = gen if (self.gen_branch is None or k < self.branch_call) else self.gen_branch
            self.gen_md5.append(gen_state_md5(g))
            self.gen_swapped.append(g is not gen)
            h0 = (_h_torch(), _h_cuda(), _h_np())
            if self._np_last is not None and h0[2] != self._np_last:
                self.audit["np_changed_between_calls"] += 1
            out = super().__call__(img, wrist, state, requested, alternatives, g)
            h1 = (_h_torch(), _h_cuda(), _h_np())
            self.audit["torch_cpu_changed_in_call"] += int(h0[0] != h1[0])
            self.audit["torch_cuda_changed_in_call"] += int(h0[1] != h1[1])
            self.audit["np_changed_in_call"] += int(h0[2] != h1[2])
            self._np_last = h1[2]
            return out

    return C10ScorerRecorder


C10_REC_FIELDS = ("base_key", "base_campaign", "base_file", "base_success", "base_T", "branch_q", "branch_step",
                  "branch_call", "cont_index", "branch_seed", "control", "pair_role", "scene")


def augment_record(out_path: Path, it: dict, base: dict, scorer_info: dict, prov: dict) -> dict:
    """Add the campaign-10 fields to the npz written by rollout_nominal.run_one (atomic rewrite); returns the
    episodes.jsonl fields. base = arrays of the base record."""
    rep = load_arrays(out_path)
    meta_ep = json.loads(str(rep["meta_json"]))
    assert meta_ep["key"] == it["base_key"], (meta_ep["key"], it["base_key"])
    bmeta = json.loads(str(base["meta_json"]))
    assert meta_ep["noise_seed"] == bmeta["noise_seed"] == it["base_noise_seed"], "noise seed differs from the base"
    assert meta_ep["reset_seed"] == bmeta["reset_seed"] == it["base_reset_seed"], "reset seed differs from the base"
    pre = compare_prefix(base, rep, it["branch_call"], it["branch_step"])
    full = compare_full(base, rep)
    scn = compare_scene(base, rep)
    gm = list(scorer_info["gen_md5"])
    sw = np.array(scorer_info["gen_swapped"], bool)
    c = it["branch_call"]
    swap_ok = bool((not sw[:c].any()) and (sw[c:].all() if not it["control"] else not sw.any()))
    fields = dict({k: it[k] for k in C10_REC_FIELDS}, **pre, **full, **scn,
                  c10_gen_swap_as_planned=swap_ok, c10_n_calls_swapped=int(sw.sum()),
                  **{f"c10_rng_{k}": v for k, v in scorer_info["audit"].items()})
    base_success = bool(it["base_success"])
    meta_ep.update(key=it["key"], c10=dict(fields, base_noise_seed=it["base_noise_seed"],
                                           base_reset_seed=it["base_reset_seed"], reset_index=it["reset_index"],
                                           reset_index_source=it["reset_index_source"],
                                           base_record_success=base_success),
                   provenance=prov)
    rep.update(meta_json=np.array(json.dumps(meta_ep)), c10_gen_state_md5=np.array(gm, dtype=str),
               c10_gen_swapped=sw)
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **rep)
    os.replace(tmp, out_path)
    return fields


def run_branch_episode(it: dict, spec: dict, base: dict, make_env, scorer, init_states, out_path: Path,
                       prov: dict) -> dict:
    """One campaign-10 episode (used by the worker with the rendering env and by scripts/c10_tests.py with a
    renderer-free env and a stand-in policy). The scene is built exactly as aprollout.rollout_nominal.cmd_worker
    built the base's: new env, env.seed(seed), env.reset(), EnvRecorder + SceneTracker, reset_index - 1 dummy hard
    resets (unseeded; only their count matters: LIBERO appends one property sampler per hard reset), then run_one
    (np.random.seed(reset seed) right before the episode's env.reset())."""
    from aprollout import rollout_nominal as RN
    from vlafd import rollout as R
    env = make_env(spec)
    try:
        env.seed(it["seed"])
        env.reset()
        envr = RN.EnvRecorder(env)
        tracker = R.SceneTracker(envr)
        ok, gs = RN.check_goal(envr, spec)
        assert ok, f"spec goal {spec['candidates'][0]['goal']} != env goal_state {gs}"
        for _ in range(int(it["reset_index"]) - 1):
            env.reset()
        scorer.configure(it["branch_call"], None if it["control"] else it["branch_seed"])
        prov = dict(prov, n_dummy_resets=int(it["reset_index"]) - 1, env_fresh=True)
        info = RN.run_one(envr, tracker, scorer, spec, init_states, it["seed"], it["init"], out_path,
                          reset_from=it.get("reset_seed_from_seed"), reset_index=it["reset_index"])
        info.update(augment_record(out_path, it, base, dict(gen_md5=scorer.gen_md5, gen_swapped=scorer.gen_swapped,
                                                             audit=scorer.audit), prov))
        info["file_bytes"] = out_path.stat().st_size
        return info
    finally:
        try:
            env.close()
        except Exception:
            pass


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
    if os.environ.get("C10_TEST_STOP_AFTER_GUARD") == "1":  # unit-test hook: never load anything
        print("C10_TEST_STOP_AFTER_GUARD: guard passed -> exiting before the policy is loaded", flush=True)
        return 5
    import socket
    import traceback
    import torch
    from aprollout import nominal_specs as NS
    from aprollout import rollout_nominal as RN
    from aprollout.retry_queue import RetryQueue
    from vlafd import rollout as R
    from vlafd import specs as S
    assert RN.REPLAN == REPLAN and NS.MAX_STEPS[BENCH] == MAX_STEPS
    for k, v in dict(replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX, n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN,
                     row_layout=RN.ROW_LAYOUT, camera=RN.CAMERA, settle_steps=RN.SETTLE).items():
        assert meta[k] == v, f"campaign {k}={meta[k]} but code has {v}"
    sw = RN.software_info()
    for p in [SRC / "c10_branch.py", SRC / "retry_queue.py"]:
        sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    RN.SOFTWARE, RN.SW_ID = sw, RN.sw_id(sw)
    q = RetryQueue(camp, args.worker, args.launch)
    q.recover_orphans()
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv  # noqa: E402
    from vlafd.policy_smolvla import SmolVLAScorer  # noqa: E402

    torch.manual_seed(0); np.random.seed(0)
    specs = {sp["task"]: sp for sp in NS.nominal_specs(BENCH)}
    Scorer = make_scorer_class()
    scorer = Scorer(SmolVLAScorer(n_alt_max=RN.N_ALT_MAX, n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN))
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES")
    try:
        pr = torch.cuda.get_device_properties(0)
        gname, guuid = pr.name, str(pr.uuid)
    except Exception:
        gname = guuid = None
    proc = dict(start_str=time.strftime("%Y-%m-%d %H:%M:%S"), n_episodes=0)
    print(f"[{time.strftime('%H:%M:%S')}] c10 worker {args.worker} pid {os.getpid()} launch {args.launch} GPU {gpu} "
          f"({gname} {guuid}) EGL {os.environ.get('MUJOCO_EGL_DEVICE_ID')} sw {RN.SW_ID} ready", flush=True)
    lock = json.load(open(C10_DIR / "LOCK.json"))
    init_cache = {}

    def make_env(spec):  # the rollout workers' env (renders on EGL device 1), as rollout_nominal.cmd_worker
        return OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=RN.CAMERA,
                                  camera_widths=RN.CAMERA)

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
        print(f"[{time.strftime('%H:%M:%S')}] unit {unit['unit']} {len(todo)} to do", flush=True)
        for key in todo:
            if (camp / "STOP").exists():
                break
            it = q.items[key]
            q.start(key)
            t0 = time.time()
            out_path = camp / "episodes" / BENCH / RN.ep_filename(key)
            rec = dict(**it, file=f"episodes/{BENCH}/{RN.ep_filename(key)}", worker=args.worker, gpu=gpu,
                       launch=args.launch, pid=os.getpid(), sw_id=RN.SW_ID, t_start=t0)
            err, info = None, {}
            try:
                bp = RUN_DIR / it["base_file"]
                assert sha256(bp) == lock["base_sha256"][it["base_file"]], "base file hash differs from LOCK"
                base = load_arrays(bp)
                if spec["init_file"] not in init_cache:
                    init_cache[spec["init_file"]] = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
                prov = dict(host=socket.gethostname(), proc_pid=os.getpid(), proc_start=proc["start_str"],
                            proc_episode_index=proc["n_episodes"], cuda_visible_devices=gpu,
                            egl_device=os.environ.get("MUJOCO_EGL_DEVICE_ID"), gpu_name=gname, gpu_uuid=guuid)
                proc["n_episodes"] += 1
                info = run_branch_episode(it, spec, base, make_env, scorer, init_cache[spec["init_file"]], out_path, prov)
                info.update(gpu_name=gname, gpu_uuid=guuid)
            except Exception:
                err = traceback.format_exc()
            rec.update(info, error=err, wall_s=time.time() - t0, t_end=time.time())
            if err:
                rec["success"] = None
                rec["crash_kind"] = "exception"
            q.finish(rec)
            n_done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {key} -> {info.get('end_reason')} T={info.get('T')} "
                  f"succ={info.get('success')} prefix_identical={info.get('c10_prefix_identical')} "
                  f"first_diff={info.get('c10_prefix_first_diff_call')} scene={info.get('c10_scene_identical')} "
                  f"{info.get('file_bytes', 0) / 1e6:.2f}MB wall={time.time() - t0:.1f}s"
                  + (f" ERROR {err.strip().splitlines()[-1]}" if err else ""), flush=True)
            if err and ("CUDA" in err or "EGL" in err or "out of memory" in err):
                print("fatal-looking error -> exit 3 (wrapper restarts the worker)", flush=True)
                sys.exit(3)
    print(f"[{time.strftime('%H:%M:%S')}] c10 worker {args.worker} finished {n_done} episodes this process", flush=True)
    return 0


def main():
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    sys.exit(cmd_worker(args) or 0)


if __name__ == "__main__":
    main()
