"""[exp-C10P] Renderer-free / policy-free tests of the campaign-10 pieces. CPU only (CUDA_VISIBLE_DEVICES="").

  source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""
  python -B scripts/c10_tests.py plan      plan / LOCK / selection invariants / water filling / smoke subset
  python -B scripts/c10_tests.py prefix    compare_prefix / compare_full / compare_scene on synthetic + real arrays
  python -B scripts/c10_tests.py seeds     branch point, branch-seed derivation, generator swap (C10ScorerRecorder
                                           around a stand-in scorer that draws noise exactly as SmolVLAScorer)
  python -B scripts/c10_tests.py replay    the worker's episode function run_branch_episode with a renderer-free env
                                           (fake camera images) and a stand-in policy that replays the base record's
                                           actions while it is fed the base noise stream: real scene construction,
                                           physics, recording, prefix check, npz rewrite (<= 4 processes, nice 15)
  python -B scripts/c10_tests.py check     scripts/c10_check_episodes.py on the replay outputs
  python -B scripts/c10_tests.py queue     RetryQueue claim / retry / orphan logic on a campaign-10 plan copy
  python -B scripts/c10_tests.py worker    STOP-first exit, guard refusal (CUDA_VISIBLE_DEVICES=""), LOCK refusal
  source env.sh; python -B scripts/c10_tests.py loader    existing readers on a campaign-10 record
Each prints PASS / FAIL lines and writes results/method_own/c10_tests_<name>.json.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
C10 = RUN / "data/smolvla_nominal/campaign10"
SMOKE = RUN / "data/smolvla_nominal/_smoke_c10"
OUT = RUN / "results/method_own"
TMP = RUN / "scratch/c10/tests"
RESULTS = []


def check(name, ok, **kw):
    RESULTS.append(dict(test=name, ok=bool(ok), **kw))
    print(("PASS " if ok else "FAIL ") + name + (" " + json.dumps(kw, default=str)[:500] if kw else ""), flush=True)


def save(name):
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(dict(created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), tests=RESULTS,
                   all_ok=all(r["ok"] for r in RESULTS)), open(OUT / f"c10_tests_{name}.json", "w"), indent=1, default=str)
    print(f"{sum(r['ok'] for r in RESULTS)}/{len(RESULTS)} passed -> {OUT / f'c10_tests_{name}.json'}")


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


# ------------------------------------------------------------------ plan
def t_plan():
    import numpy as np
    from aprollout import c10_branch as CB
    import c10_plan as P
    plan, units = jl(C10 / "plan.jsonl"), jl(C10 / "units.jsonl")
    lock = json.load(open(C10 / "LOCK.json"))
    keys = [it["key"] for it in plan]
    check("plan keys unique", len(keys) == len(set(keys)), n=len(keys))
    check("idx = 0..N-1 in order", [it["idx"] for it in plan] == list(range(len(plan))))
    ukeys = [k for u in units for k in u["keys"]]
    check("units cover the plan exactly once, in plan order", ukeys == keys)
    check("unit field of every item == its unit", all(plan[keys.index(k)]["unit"] == u["unit"] for u in units[:50] for k in u["keys"]))
    one_base = all(len({plan[keys.index(k)]["base_key"] for k in u["keys"]}) == 1 and
                   len({plan[keys.index(k)]["branch_q"] for k in u["keys"]}) == 1 for u in units)
    check("unit = one base rollout x one branch time", one_base)
    rows, info = P.load_base_table()
    rowk = {r["key"]: r for r in rows}
    ok_e = all(rowk[it["base_key"]]["inE"] for it in plan)
    check("every base rollout is in the exact-replicate set E (repset.in_E)", ok_e, n_inE=info["n_inE"])
    ok_run = all(CB.running_at(it["base_T"], it["branch_step"]) and it["base_n_calls"] > it["branch_call"] for it in plan)
    check("every base rollout is still running at its branch step (T > branch_step, n_calls > branch_call)", ok_run)
    ok_out = all(rowk[it["base_key"]]["success"] == it["base_success"] and rowk[it["base_key"]]["T"] == it["base_T"]
                 for it in plan)
    check("base outcome / length in the plan == valid records", ok_out)
    per = {}
    for it in plan:
        per.setdefault((it["scene"], it["branch_q"]), {}).setdefault(it["pair_role"], set()).add(it["base_key"])
    pair_ok = all(set(d) == {"fail", "succ"} and len(d["fail"]) == 1 and len(d["succ"]) == 1 for d in per.values())
    roles_ok = all((it["pair_role"] == "fail") == (not it["base_success"]) for it in plan)
    check("per scene and q exactly one failing and one succeeding base", pair_ok and roles_ok, n_scene_q=len(per))
    same_scene = all(rowk[it["base_key"]]["scene"] == it["scene"] for it in plan)
    check("base key's scene == plan scene", same_scene)
    for q in CB.QS:
        its = [it for it in plan if it["branch_q"] == q]
        conts = {}
        for it in its:
            if not it["control"]:
                conts.setdefault(it["base_key"], []).append(it["cont_index"])
        check(f"q={q}: every base has continuations 0..3", all(sorted(v) == [0, 1, 2, 3] for v in conts.values()),
              n_base=len(conts))
        bc, bs = CB.branch_point(q)
        check(f"q={q}: branch_call / branch_step = {bc} / {bs} on every item",
              all(it["branch_call"] == bc and it["branch_step"] == bs for it in its))
    # mixed scenes not selected at q must lack a running pair there (all qualifying scenes selected: <= 200)
    sel, stats, X = P.select(rows)
    for q in CB.QS:
        bc, bs = CB.branch_point(q)
        miss = [g for g in X["mixed"] if g not in sel[q]]
        lack = all(not (any(CB.running_at(rowk[k]["T"], bs) and not rowk[k]["success"] for k in X["by_scene"][g]) and
                        any(CB.running_at(rowk[k]["T"], bs) and rowk[k]["success"] for k in X["by_scene"][g])) for g in miss)
        check(f"q={q}: every mixed scene not selected has no running fail/success pair", lack and
              stats[q]["qualifying"] <= P.N_SCENES, n_dropped=len(miss))
    bseeds = [it["branch_seed"] for it in plan if not it["control"]]
    check("branch seeds distinct over all continuations", len(set(bseeds)) == len(bseeds), n=len(bseeds))
    check("branch seed == crc32 rule on every continuation",
          all(it["branch_seed"] == CB.branch_seed(it["base_key"], it["branch_q"], it["cont_index"]) for it in plan if not it["control"]))
    ctl = [it for it in plan if it["control"]]
    cb = {}
    for it in ctl:
        cb.setdefault(it["base_key"], []).append(it["branch_q"])
    check("controls: 40 bases x one per branch time, branch_seed None, cont_index None",
          len(cb) == 40 and all(sorted(v) == [0.25, 0.5] for v in cb.values()) and
          all(it["branch_seed"] is None and it["cont_index"] is None for it in ctl), n_ctl=len(ctl))
    check("LOCK: sha256 plan / units", lock["sha256"]["plan.jsonl"] == CB.sha256(C10 / "plan.jsonl") and
          lock["sha256"]["units.jsonl"] == CB.sha256(C10 / "units.jsonl"))
    check("LOCK: base keys == plan's base keys; selection seed", sorted({it["base_key"] for it in plan}) == lock["base_keys"]
          and lock["selection_seed"] == P.SELECTION_SEED)
    try:
        CB.verify_lock(C10)
        ok = True
    except SystemExit:
        ok = False
    check("LOCK: verify_lock (plan, units, every base file sha256)", ok, n_files=len(lock["base_sha256"]))
    st = (C10 / "STOP").stat().st_mtime
    check("STOP exists and is older than every other file of the campaign",
          (C10 / "STOP").exists() and all(st < (C10 / f).stat().st_mtime for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json")))
    # determinism: two fresh builds identical to the file
    items2, units2, *_ = P.build_plan(rows)
    check("plan regenerated from the seed == plan.jsonl", [json.dumps(x) for x in items2] == (C10 / "plan.jsonl").read_text().splitlines())
    # water filling
    wf = P.water_fill({"a": 50, "b": 5, "c": 30, "d": 0}, 60, ["c", "a", "b", "d"])
    check("water_fill: equal quotas capped by availability, remainder in given order", wf == {"a": 27, "b": 5, "c": 28, "d": 0}, got=wf)
    wf2 = P.water_fill({t: 30 for t in "abcdefghij"}, 200, list("abcdefghij"))
    check("water_fill: 10 x 30 available, 200 -> 20 each", all(v == 20 for v in wf2.values()))
    sm = jl(SMOKE / "plan.jsonl")
    try:
        CB.verify_lock(SMOKE)
        ok = True
    except SystemExit:
        ok = False
    check("smoke plan: 2 bases x {control, cont0, cont1} at q .25, items from campaign 10's plan (verify_lock)", ok and
          len(sm) == 6 and len({it["base_key"] for it in sm}) == 2 and sum(it["control"] for it in sm) == 2 and
          all(it["branch_q"] == 0.25 for it in sm) and (SMOKE / "STOP").exists())
    save("plan")


# ------------------------------------------------------------------ prefix comparison
def t_prefix():
    import numpy as np
    from aprollout import c10_branch as CB
    plan = jl(C10 / "plan.jsonl")
    it = next(x for x in plan if not x["base_success"])
    base = CB.load_arrays(RUN / it["base_file"])
    c, s = 13, 130
    rep = {k: np.array(v, copy=True) for k, v in base.items()}
    r = CB.compare_prefix(base, rep, c, s)
    check("real base vs itself: prefix identical, no first diff", r["c10_prefix_identical"] and r["c10_prefix_first_diff_call"] is None
          and r["c10_state_at_branch_identical"])
    check("real base vs itself: full identical", CB.compare_full(base, rep)["c10_full_identical"])
    check("real base vs itself: scene identical", CB.compare_scene(base, rep)["c10_scene_identical"])
    # difference after the branch only -> prefix identical, full not
    rep2 = {k: np.array(v, copy=True) for k, v in base.items()}
    rep2["chunks"][20, 0, 3, 2] += np.float16(0.5)
    rep2["action"][200, 1] += 0.1
    r = CB.compare_prefix(base, rep2, c, s)
    f = CB.compare_full(base, rep2)
    check("change after the branch: prefix identical, full not, full first diff call 20",
          r["c10_prefix_identical"] and not f["c10_full_identical"] and f["c10_full_first_diff_call"] == 20)
    for label, mod, exp_call in [("chunk of call 7", lambda d: d["chunks"].__setitem__((7, 2, 0, 0), d["chunks"][7, 2, 0, 0] + np.float16(0.25)), 7),
                                 ("env chunk of call 3", lambda d: d["chunks_env"].__setitem__((3, 0, 49, 6), -d["chunks_env"][3, 0, 49, 6] + np.float16(1)), 3),
                                 ("action at step 95", lambda d: d["action"].__setitem__((95, 0), d["action"][95, 0] + 1e-6), 9),
                                 ("sim state at step 129", lambda d: d["sim_state"].__setitem__((129, 5), d["sim_state"][129, 5] + 1e-4), 12),
                                 ("proprio state at the branch call", lambda d: d["call_state"].__setitem__((13, 0), d["call_state"][13, 0] + 1e-5), 13)]:
        d = {k: np.array(v, copy=True) for k, v in base.items()}
        mod(d)
        r = CB.compare_prefix(base, d, c, s)
        check(f"diverged {label}: prefix not identical, first diff call {exp_call}",
              (not r["c10_prefix_identical"]) and r["c10_prefix_first_diff_call"] == exp_call,
              got=r["c10_prefix_first_diff_call"], chunk_maxabs=r["c10_prefix_chunks_maxabs"],
              action_maxabs=r["c10_prefix_action_maxabs"])
    d = {k: np.array(v, copy=True) for k, v in base.items()}
    for k in ("chunks", "chunks_env", "call_state", "call_t"):
        d[k] = d[k][:10]
    for k in ("action", "sim_state"):
        d[k] = d[k][:100]
    r = CB.compare_prefix(base, d, c, s)
    check("replay ended before the branch: prefix not identical, length flag false",
          (not r["c10_prefix_identical"]) and not r["c10_prefix_length_ok"])
    d = {k: np.array(v, copy=True) for k, v in base.items()}
    d["chunks"] = d["chunks"].copy(); d["chunks"][2, 1, 0, 0] = np.nan
    b2 = {k: np.array(v, copy=True) for k, v in base.items()}
    b2["chunks"][2, 1, 0, 0] = np.nan
    check("NaN at the same place counts as equal", CB.compare_prefix(b2, d, c, s)["c10_prefix_identical"])
    d = {k: np.array(v, copy=True) for k, v in base.items()}
    d["model_body_pos"][3, 0] += 1e-9
    check("scene: body pose differing by 1e-9 -> not identical", not CB.compare_scene(base, d)["c10_scene_identical"])
    # q .50 on a longer base
    r = CB.compare_prefix(base, base, 25, 250)
    check("q .50 branch on the base itself: identical", r["c10_prefix_identical"] and r["c10_prefix_calls"] == 25)
    save("prefix")


# ------------------------------------------------------------------ stand-in scorer (noise drawn exactly as SmolVLAScorer)
class StandIn:
    """Policy stand-in with SmolVLAScorer's interface. Draws eps = torch.randn(5, 50, 32, generator=gen) per call
    (exactly the real scorer's consumption of the episode generator). Output: while the generator handed in is in
    the state the base rollout's own stream has at this call, the base record's chunks / executed actions of this call
    (a replay); otherwise base actions + 0.05 * eps[0] (a policy whose output depends on its noise)."""
    device = "cpu"

    def __init__(self, base, noise_seed):
        import torch
        self.torch = torch
        self.base = base
        self.k = 0
        g = torch.Generator().manual_seed(int(noise_seed))
        self.base_md5 = []
        for _ in range(80):
            self.base_md5.append(hashlib.md5(g.get_state().numpy().tobytes()).hexdigest())
            torch.randn(5, 50, 32, generator=g)
        self.n_base_calls = len(base["call_t"])
        self.on_base = []

    def __call__(self, img, wrist, state, requested, alternatives, gen):
        import numpy as np
        torch = self.torch
        k = self.k
        self.k += 1
        on = hashlib.md5(gen.get_state().numpy().tobytes()).hexdigest() == self.base_md5[k] and k < self.n_base_calls
        self.on_base.append(on)
        eps = torch.randn(5, 50, 32, generator=gen)
        kb = min(k, self.n_base_calls - 1)
        ch = np.asarray(self.base["chunks"][kb], np.float32).copy()
        ce = np.asarray(self.base["chunks_env"][kb], np.float32).copy()
        A = np.asarray(self.base["action"], np.float32)
        idx = np.minimum(np.arange(10 * k, 10 * k + 50), len(A) - 1)
        a = A[idx].copy()
        if not on:
            dlt = 0.05 * eps[0, :, :7].numpy()
            a = np.clip(a + dlt, -1, 1).astype(np.float32)
            ch = ch + dlt[None]
            ce = ce + dlt[None]
        self._post = ce
        return dict(chunks=ch, executed=a, tasks=[requested, ""] + [requested] * 4, n_shared=2,
                    attn=np.zeros(1, np.float16), emb=np.zeros((2, 4, 960), np.float16))

    def post(self, t):
        return self.torch.from_numpy(self._post)


def t_seeds():
    import numpy as np
    import torch
    from aprollout import c10_branch as CB
    check("branch_point(.25) = (13, 130), (.50) = (25, 250) for the LIBERO-10 limit 500",
          CB.branch_point(0.25) == (13, 130) and CB.branch_point(0.5) == (25, 250))
    check("branch_point on other limits (220 -> .25: call 6 step 60; 300 -> .5: 15/150; 280 -> .25: 7/70)",
          CB.branch_point(0.25, 220) == (6, 60) and CB.branch_point(0.5, 300) == (15, 150) and CB.branch_point(0.25, 280) == (7, 70))
    plan = jl(C10 / "plan.jsonl")
    bks = sorted({it["base_key"] for it in plan})
    allseeds = [CB.branch_seed(b, q, i) for b in bks for q in CB.QS for i in range(12)]
    check("branch seeds distinct over all base keys x q x index 0..11 (m = 12 extension included)",
          len(set(allseeds)) == len(allseeds), n=len(allseeds))
    check("branch seed deterministic and depends on each argument",
          CB.branch_seed(bks[0], 0.25, 0) == CB.branch_seed(bks[0], 0.25, 0) and
          len({CB.branch_seed(bks[0], 0.25, 0), CB.branch_seed(bks[1], 0.25, 0), CB.branch_seed(bks[0], 0.5, 0),
               CB.branch_seed(bks[0], 0.25, 1)}) == 4)
    base_noise = {it["base_noise_seed"] for it in plan}
    check("no branch seed equals a base noise seed", not (set(allseeds) & base_noise))
    check("keys: control / continuation format", CB.c10_key("t|seed0|init3", 0.25, None, True) == "t|seed0|init3|c10q25|control"
          and CB.c10_key("t|seed0|init3", 0.5, 2, False) == "t|seed0|init3|c10q50|cont2")
    # generator swap through the real recorder classes (rollout_nominal.ScorerRecorder + C10ScorerRecorder)
    it = next(x for x in plan if not x["control"] and x["branch_q"] == 0.25)
    base = CB.load_arrays(RUN / it["base_file"])
    Rec = CB.make_scorer_class()
    img = np.zeros((256, 256, 3), np.uint8)

    def run(seed, n=20, swap_after=None):
        inner = StandIn(base, it["base_noise_seed"])
        sc = Rec(inner)
        sc.calls = []
        sc.configure(13, seed)
        gen = torch.Generator().manual_seed(it["base_noise_seed"])  # as rollout_nominal.run_one
        outs = [sc(img, img, np.zeros(8), "x", [], gen) for _ in range(n)]
        return sc, inner, outs

    sc_c, in_c, out_c = run(None)
    check("control: generator never swapped; stand-in saw the base stream at every call", not any(sc_c.gen_swapped) and all(in_c.on_base))
    sc_a, in_a, out_a = run(CB.branch_seed(it["base_key"], 0.25, 0))
    sc_b, in_b, out_b = run(CB.branch_seed(it["base_key"], 0.25, 1))
    check("continuation: swapped exactly from call 13", sc_a.gen_swapped == [False] * 13 + [True] * 7)
    check("continuation: base stream before call 13, not after", in_a.on_base == [True] * 13 + [False] * 7)
    pre_same = all(np.array_equal(out_a[k]["executed"], out_c[k]["executed"]) for k in range(13))
    post_diff = all(not np.array_equal(out_a[k]["executed"], out_b[k]["executed"]) for k in range(13, 20))
    check("continuations: calls 0-12 equal to the control's; two continuations differ at every call >= 13", pre_same and post_diff)
    g = torch.Generator().manual_seed(CB.branch_seed(it["base_key"], 0.25, 0))
    exp = []
    for _ in range(7):
        exp.append(hashlib.md5(g.get_state().numpy().tobytes()).hexdigest())
        torch.randn(5, 50, 32, generator=g)
    check("continuation: generator states from call 13 == fresh manual_seed(branch_seed) stream", sc_a.gen_md5[13:] == exp)
    check("control: generator states == base stream", sc_c.gen_md5 == in_c.base_md5[:20])
    check("RNG audit counters 0 (stand-in consumes only the generator)", all(v == 0 for v in sc_a.audit.values()), **sc_a.audit)
    # the audit sees a policy that consumes torch's global RNG / np.random
    class Leaky(StandIn):
        def __call__(self, *a):
            torch.rand(1); np.random.rand()
            return super().__call__(*a)
    sc = Rec(Leaky(base, it["base_noise_seed"])); sc.calls = []; sc.configure(13, None)
    gen = torch.Generator().manual_seed(it["base_noise_seed"])
    for _ in range(3):
        sc(img, img, np.zeros(8), "x", [], gen)
    check("RNG audit detects a policy consuming torch global RNG / np.random",
          sc.audit["torch_cpu_changed_in_call"] == 3 and sc.audit["np_changed_in_call"] == 3, **sc.audit)
    save("seeds")


# ------------------------------------------------------------------ renderer-free replay through run_branch_episode
REPLAY = TMP / "replay_camp"


class FakeCam:
    """Renderer-free ControlEnv + zero camera images in every observation (run_episode reads them; the stand-in
    ignores them). Everything else is forwarded."""

    def __init__(self, env):
        import numpy as np
        self._e = env
        self._img = np.zeros((256, 256, 3), np.uint8)

    def __getattr__(self, n):
        return getattr(self._e, n)

    def _obs(self, o):
        o = dict(o)
        o["agentview_image"] = self._img
        o["robot0_eye_in_hand_image"] = self._img
        return o

    def reset(self):
        return self._obs(self._e.reset())

    def set_init_state(self, s):
        return self._obs(self._e.set_init_state(s))

    def step(self, a):
        o, r, d, i = self._e.step(a)
        return self._obs(o), r, d, i


def replay_items():
    plan = jl(C10 / "plan.jsonl")
    sm = {it["base_key"] for it in jl(SMOKE / "plan.jsonl")}
    picks = list(sorted(sm))
    crit = [lambda it: it["reset_index_source"] == "reconstructed" and "KITCHEN_SCENE4" in it["task"],
            lambda it: it["reset_index_source"] == "rerun_extra",
            lambda it: it["reset_index_source"] == "plan" and "KITCHEN_SCENE8" in it["task"],
            lambda it: it["reset_index_source"] == "plan" and "KITCHEN_SCENE6" in it["task"] and it["base_success"],
            lambda it: it["seed"] == 1]
    for cr in crit:
        x = next((it for it in plan if it["control"] and cr(it) and it["base_key"] not in picks), None)
        if x is None:
            x = next((it for it in plan if cr(it) and it["base_key"] not in picks), None)
        if x is not None:
            picks.append(x["base_key"])
    items = []
    for bk in picks:
        sub = [it for it in plan if it["base_key"] == bk and it["branch_q"] == 0.25 and (it["cont_index"] in (0, 1))]
        ctl = [it for it in plan if it["base_key"] == bk and it["control"]][:1]
        items += ctl + sub
    q50 = next(it for it in plan if it["branch_q"] == 0.5 and it["cont_index"] == 0 and it["base_key"] == picks[-1])
    items.append(q50)
    return items


def replay_one(keys):
    """runs in a subprocess (renderer-free env must be enabled before robosuite is imported)."""
    from aprollout import c9_simenv as E
    E.enable_nogl()
    import torch
    from aprollout import c10_branch as CB
    from aprollout import nominal_specs as NS
    from aprollout import rollout_nominal as RN
    from vlafd import specs as S
    sw = RN.software_info(); RN.SOFTWARE, RN.SW_ID = sw, RN.sw_id(sw)
    plan = {it["key"]: it for it in jl(REPLAY / "plan.jsonl")}
    specs = {sp["task"]: sp for sp in NS.nominal_specs("libero_10")}
    Rec = CB.make_scorer_class()
    torch.manual_seed(0)
    import numpy as np
    np.random.seed(0)
    (REPLAY / "episodes/libero_10").mkdir(parents=True, exist_ok=True)
    for key in keys:
        it = plan[key]
        spec = specs[it["task"]]
        base = CB.load_arrays(RUN / it["base_file"])
        scorer = Rec(StandIn(base, it["base_noise_seed"]))
        init_states = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
        out = REPLAY / "episodes/libero_10" / RN.ep_filename(key)
        t0 = time.time()
        rec = dict(**it, file=f"episodes/libero_10/{RN.ep_filename(key)}", worker="test", gpu="", launch="c10test",
                   pid=os.getpid(), sw_id=RN.SW_ID, t_start=t0)
        err, info = None, {}
        try:
            info = CB.run_branch_episode(it, spec, base, lambda sp: FakeCam(E.make_env(sp["bddl"], initialization_noise=None)),
                                         scorer, init_states, out, dict(test="renderer-free stand-in"))
        except Exception:
            import traceback
            err = traceback.format_exc()
        rec.update(info, error=err, wall_s=time.time() - t0, t_end=time.time())
        with open(REPLAY / f"episodes.part{os.getpid()}.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{key[-70:]} T={info.get('T')} succ={info.get('success')} base={it['base_success']} "
              f"prefix={info.get('c10_prefix_identical')} full={info.get('c10_full_identical')} "
              f"scene={info.get('c10_scene_identical')} wall={time.time() - t0:.1f}s" + (f" ERR {err[-300:]}" if err else ""),
              flush=True)


def t_replay():
    if REPLAY.exists():
        shutil.rmtree(REPLAY)
    REPLAY.mkdir(parents=True)
    items = replay_items()
    (REPLAY / "plan.jsonl").write_text("\n".join(json.dumps(dict(it, idx=i)) for i, it in enumerate(items)) + "\n")
    keys = [it["key"] for it in items]
    nproc = 4
    chunks = [keys[i::nproc] for i in range(nproc)]
    t0 = time.time()
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    env.pop("MUJOCO_EGL_DEVICE_ID", None)
    procs = [subprocess.Popen(["nice", "-n", "15", sys.executable, "-B", __file__, "replay_one"] + ch, env=env,
                              stdout=open(TMP / f"replay_w{i}.log", "w"), stderr=subprocess.STDOUT, cwd=RUN)
             for i, ch in enumerate(chunks) if ch]
    rcs = [p.wait() for p in procs]
    recs = []
    for p in sorted(REPLAY.glob("episodes.part*.jsonl")):
        recs += jl(p)
    with open(REPLAY / "episodes.jsonl", "w") as f:
        for r in sorted(recs, key=lambda r: r["idx"]):
            f.write(json.dumps(r) + "\n")
    check("replay subprocesses exit 0", all(rc == 0 for rc in rcs), rcs=rcs, wall_s=round(time.time() - t0, 1))
    by = {r["key"]: r for r in recs}
    check("every replay episode finished without error", len(by) == len(items) and all(not r["error"] for r in recs),
          n=len(by), errors=[r["key"][-50:] for r in recs if r["error"]])
    for it in items:
        r = by.get(it["key"], {})
        tag = it["key"].split("/", 1)[1][-58:] + f" (ri {it['reset_index']} {it['reset_index_source']})"
        check(f"{tag}: scene identical to base record (renderer-free env, same reset seed / index)",
              r.get("c10_scene_identical"), **{k: v for k, v in r.items() if k.startswith("c10_scene_") and k.endswith("maxabs") and v})
        check(f"{tag}: replayed prefix identical (actions, chunks, proprio state, sim state)", r.get("c10_prefix_identical"),
              first=r.get("c10_prefix_first_diff_call"), sim=r.get("c10_prefix_sim_maxabs"), cs=r.get("c10_prefix_call_state_maxabs"))
        if it["control"]:
            check(f"{tag}: control: whole episode == base record and same outcome", r.get("c10_full_identical") and
                  r.get("success") == it["base_success"], T=r.get("T"), base_T=it["base_T"], first=r.get("c10_full_first_diff_call"))
        else:
            check(f"{tag}: continuation differs from the base after the branch", r.get("c10_full_identical") is False and
                  r.get("c10_gen_swap_as_planned"), first=r.get("c10_full_first_diff_call"))
    save("replay")


def t_check():
    r = subprocess.run([sys.executable, "-B", str(RUN / "scripts/c10_check_episodes.py"), str(REPLAY)],
                       capture_output=True, text=True, cwd=RUN, env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
    print(r.stdout[-3000:])
    res = json.load(open(REPLAY / "c10_check.json"))
    check("scripts/c10_check_episodes.py on the renderer-free replay outputs: all checks pass, exit 0",
          r.returncode == 0 and res["all_ok"], n_checks=res["n_checks"], n_pass=res["n_pass"])
    # and it detects a broken record: control whose actions were changed after the branch
    bad = TMP / "replay_bad"
    if bad.exists():
        shutil.rmtree(bad)
    shutil.copytree(REPLAY, bad)
    import numpy as np
    recs = jl(bad / "episodes.jsonl")
    ctl = next(r for r in recs if r["control"])
    cont = [r for r in recs if not r["control"] and r["branch_q"] == 0.25]
    p = bad / ctl["file"]
    with np.load(p) as z:
        a = {k: z[k] for k in z.files}
    a["action"][200 if len(a["action"]) > 200 else -1, 0] += 0.01
    np.savez_compressed(p, **a)
    p2 = bad / cont[1]["file"]  # make cont1's npz a copy of cont0's (continuations identical)
    shutil.copy(bad / cont[0]["file"], p2)
    r2 = subprocess.run([sys.executable, "-B", str(RUN / "scripts/c10_check_episodes.py"), str(bad)],
                        capture_output=True, text=True, cwd=RUN, env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
    fails = [l for l in r2.stdout.splitlines() if l.startswith("FAIL")]
    check("check script flags a modified control and two identical continuations (exit 1)", r2.returncode == 1 and
          any("control == base record" in l for l in fails) and any("continuations differ" in l for l in fails),
          n_fail=len(fails), first=fails[:3])
    shutil.rmtree(bad)
    save("check")


# ------------------------------------------------------------------ queue
def t_queue():
    from aprollout import rollout_nominal as RN
    from aprollout import retry_queue as RQ
    camp = TMP / "queue_camp"
    if camp.exists():
        shutil.rmtree(camp)
    camp.mkdir(parents=True)
    units = jl(C10 / "units.jsonl")[:6]
    keys = [k for u in units for k in u["keys"]]
    plan = [it for it in jl(C10 / "plan.jsonl") if it["key"] in set(keys)]
    (camp / "plan.jsonl").write_text("\n".join(json.dumps(x) for x in plan) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    qs = [RQ.RetryQueue(camp, f"w{i}", "L1") for i in range(3)]
    claimed = []
    for q in qs:
        u, todo = q.next_unit()
        claimed.append(u["unit"])
    check("3 workers claim 3 different units in order", claimed == [0, 1, 2], claimed=claimed)
    u, todo = qs[0].next_unit()
    check("a worker continues its own unfinished unit", u["unit"] == 0 and todo == units[0]["keys"])
    # w0 finishes unit 0 with one crash; w1 dies in its first episode (orphan)
    for i, k in enumerate(units[0]["keys"]):
        qs[0].start(k)
        qs[0].finish(dict(qs[0].items[k], error="boom" if i == 1 else None, success=None if i == 1 else True, worker="w0", launch="L1"))
    qs[1].start(units[1]["keys"][0])
    q1b = RQ.RetryQueue(camp, "w1", "L1")
    q1b.recover_orphans()
    last = {r["key"]: r for r in RN.read_jsonl(camp / "episodes.jsonl")}
    check("orphan recorded as crashed (process_died)", last[units[1]["keys"][0]].get("crash_kind") == "process_died")
    u, todo = qs[0].next_unit()
    check("after its unit: next unclaimed unit (3)", u["unit"] == 3, got=u["unit"])
    # finish everything else; the retry pass then hands out the two crashed keys (each once) as one-key units
    retried = []
    for q in qs:
        while True:
            u, todo = q.next_unit()
            if u is None:
                break
            if u.get("retry"):
                retried += todo
                break
            for k in todo:
                q.start(k)
                q.finish(dict(q.items[k], error=None, success=True, worker=q.worker, launch="L1"))
    crashed = {units[0]["keys"][1], units[1]["keys"][0]}
    check("retry pass returns each crashed key once, as one-key units, to different workers", sorted(retried) == sorted(crashed),
          retried=[k[-30:] for k in retried])
    u, todo = RQ.RetryQueue(camp, "w3", "L1").next_unit()
    check("while both retries are claimed and unfinished, a 4th worker gets nothing", u is None)
    save("queue")


# ------------------------------------------------------------------ worker paths
def t_worker():
    py = str(RUN / "env_rollout/bin/python")
    base = [py, "-B", "-m", "aprollout.c10_branch", "worker", "--worker", "wtest", "--launch", "c10test"]
    env0 = dict(os.environ, PYTHONPATH=str(RUN / "src"))
    # 1) STOP present (campaign 10 itself) -> exit 0 before anything is imported, even with CUDA_VISIBLE_DEVICES=1
    e1 = dict(env0, CUDA_VISIBLE_DEVICES="1", MUJOCO_EGL_DEVICE_ID="1")
    t = time.time()
    r = subprocess.run(base + ["--campaign", str(C10)], capture_output=True, text=True, env=e1, cwd=RUN)
    check("worker: STOP file -> exit 0 before loading anything", r.returncode == 0 and
          "STOP file found -> exiting before loading anything" in r.stdout, rc=r.returncode, wall_s=round(time.time() - t, 2))
    # module import itself pulls no torch / robosuite / mujoco
    r = subprocess.run([py, "-B", "-c", "import sys; import aprollout.c10_branch; "
                        "print([m for m in ('torch','robosuite','mujoco','libero','lerobot') if m in sys.modules])"],
                       capture_output=True, text=True, env=dict(env0, CUDA_VISIBLE_DEVICES=""), cwd=RUN)
    check("importing aprollout.c10_branch loads no torch / robosuite / mujoco / libero / lerobot", r.stdout.strip() == "[]",
          out=r.stdout.strip())
    # 2) smoke plan copy without STOP, CUDA_VISIBLE_DEVICES="" -> LOCK ok, guard refuses (97)
    camp = TMP / "worker_camp"
    if camp.exists():
        shutil.rmtree(camp)
    camp.mkdir(parents=True)
    for f in ("plan.jsonl", "units.jsonl", "meta.json"):
        shutil.copy(SMOKE / f, camp / f)
    r = subprocess.run(base + ["--campaign", str(camp)], capture_output=True, text=True,
                       env=dict(env0, CUDA_VISIBLE_DEVICES=""), cwd=RUN)
    check('worker: CUDA_VISIBLE_DEVICES="" -> gpuguard refuses with exit 97 (after the LOCK check passed)',
          r.returncode == 97 and "REFUSED" in r.stderr, rc=r.returncode, err=r.stderr.strip()[-200:])
    e2 = {k: v for k, v in env0.items() if k != "CUDA_VISIBLE_DEVICES"}
    r = subprocess.run(base + ["--campaign", str(camp)], capture_output=True, text=True, env=e2, cwd=RUN)
    check("worker: CUDA_VISIBLE_DEVICES unset -> gpuguard refuses with exit 97", r.returncode == 97, rc=r.returncode)
    # 3) tampered plan copy -> LOCK refusal (exit 4) before the guard
    it = jl(camp / "plan.jsonl")
    it[1]["branch_seed"] += 1
    (camp / "plan.jsonl").write_text("\n".join(json.dumps(x) for x in it) + "\n")
    r = subprocess.run(base + ["--campaign", str(camp)], capture_output=True, text=True,
                       env=dict(env0, CUDA_VISIBLE_DEVICES="1", MUJOCO_EGL_DEVICE_ID="1"), cwd=RUN)
    check("worker: plan item not in campaign 10's plan -> LOCK refusal exit 4 (guard never reached)",
          r.returncode == 4 and "REFUSED" in r.stderr, rc=r.returncode, err=r.stderr.strip()[-200:])
    # 4) verify_lock on a tampered copy of campaign 10 itself (C10_DIR redirected in-process)
    from aprollout import c10_branch as CB
    cc = TMP / "c10_copy"
    if cc.exists():
        shutil.rmtree(cc)
    cc.mkdir(parents=True)
    for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json"):
        shutil.copy(C10 / f, cc / f)
    old = CB.C10_DIR
    CB.C10_DIR = cc
    try:
        CB.verify_lock(cc, check_files=False)
        ok_clean = True
    except SystemExit:
        ok_clean = False
    lines = (cc / "plan.jsonl").read_text().splitlines()
    lines[5] = lines[5].replace('"cont_index": 1', '"cont_index": 2')
    (cc / "plan.jsonl").write_text("\n".join(lines) + "\n")
    try:
        CB.verify_lock(cc, check_files=False)
        ok_t = False
    except SystemExit as e:
        ok_t = e.code == CB.EXIT_LOCK
    CB.C10_DIR = old
    check("verify_lock: untouched copy passes, one edited plan line -> refused (exit 4)", ok_clean and ok_t)
    shutil.rmtree(cc)
    # 5) shell guard
    r = subprocess.run(["bash", "-c", f"export CUDA_VISIBLE_DEVICES=''; source {RUN}/scripts/gpu1_guard.sh; echo passed"],
                       capture_output=True, text=True)
    check('scripts/gpu1_guard.sh with CUDA_VISIBLE_DEVICES="" -> exit 97', r.returncode == 97 and "passed" not in r.stdout,
          rc=r.returncode)
    shutil.rmtree(camp)
    save("worker")


# ------------------------------------------------------------------ existing readers (analysis env)
def t_loader():
    import numpy as np
    import rep_common as RC
    import rep_dataset as RD
    import e3_features as E3F
    from method_own import valid as VD
    recs = jl(REPLAY / "episodes.jsonl")
    r = next(x for x in recs if x["control"])
    RC.CAMP["c10test"] = REPLAY
    RC.CACHE = TMP / "loader_cache"
    k, err = RD.one(("c10test", dict(key=r["key"], file=r["file"], task=r["task"], seed=r["seed"], init=r["init"])))
    check("scripts/rep_dataset.py:one() reads a campaign-10 record", err is None, err=err)
    # e3_features.one (the feature code of STAC-Single / all_gbt): reader redirected to the test record
    outdir = TMP / "e3f_cache"
    if outdir.exists():
        shutil.rmtree(outdir)
    E3F.OUT = outdir
    VD.load_episode = lambda rec: np.load(REPLAY / rec["file"], allow_pickle=False)
    E3F.VD.load_episode = VD.load_episode
    res = {}
    for x in [r] + [y for y in recs if y["base_key"] == r["base_key"] and not y["control"]][:1]:
        rec = dict(x, uid=x["key"], campaign=10, bench="libero_10", source_dir="scratch", rerun_of_gpu0=False,
                   gpu="1")
        uid, e = E3F.one(rec)
        res[x["key"]] = e
    check("scripts/e3_features.py:one() computes the per-call features of campaign-10 records", all(e is None for e in res.values()),
          errs={k[-40:]: (e or "")[-300:] for k, e in res.items()})
    # control's STAC-Single (cumsum tce) equals the base's STAC-Single from the feature store
    from method_own import store as ST
    with np.load(E3F.fpath(dict(r, campaign=10))) as z:
        tce = np.asarray(z["tce"], float)
    eb = ST.episode(r["base_key"])
    check("control's STAC-Single per call == the base's (feature store)", np.array_equal(np.cumsum(tce), np.cumsum(eb["tce"])))
    save("loader")


# ------------------------------------------------------------------ launcher / smoke refusal paths
def t_launch():
    L = str(RUN / "scripts/c10_launch.sh")
    fake_done = TMP / "FAKE_RERUNS_DONE"
    fake_done.write_text("test file of scripts/c10_tests.py launch (not the real marker)\n")
    cp = TMP / "launch_camp"
    if cp.exists():
        shutil.rmtree(cp)
    cp.mkdir(parents=True)
    for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json", "STOP"):
        shutil.copy(C10 / f, cp / f)
    env = {k: v for k, v in os.environ.items() if not k.startswith("C10_")}

    def run(args=(), **kw):
        e = dict(env, **kw)
        return subprocess.run(["bash", L, *args], capture_output=True, text=True, env=e, cwd=RUN, timeout=900)

    real_done = (RUN / "results/gpu0_rerun/RERUNS_DONE").exists()
    r = run()
    check("real call: refused because results/gpu0_rerun/RERUNS_DONE does not exist (exit 2)",
          (not real_done) and r.returncode == 2 and "RERUNS_DONE" in r.stderr, rc=r.returncode, err=r.stderr.strip()[-160:])
    r = run(["9"])
    check("9 workers -> refused", r.returncode == 2 and "workers must be" in r.stderr)
    r = run(C10_CAMP=str(cp), C10_RERUNS_DONE=str(fake_done))
    check("test overrides without C10_DRYRUN=1 are ignored (still refused on the real RERUNS_DONE)",
          r.returncode == 2 and "RERUNS_DONE" in r.stderr)
    dry = dict(C10_DRYRUN="1", C10_CAMP=str(cp), C10_RERUNS_DONE=str(fake_done), C10_SESSION="ap-c10p-test-sess")
    r = run(**dry)
    check("dry run, STOP present -> refused", r.returncode == 2 and "STOP exists" in r.stderr, err=r.stderr.strip()[-120:])
    (cp / "STOP").unlink()
    lines = (cp / "plan.jsonl").read_text().splitlines()
    orig = list(lines)
    lines[3] = lines[3].replace('"cont_index": 3', '"cont_index": 2')
    (cp / "plan.jsonl").write_text("\n".join(lines) + "\n")
    r = run(**dry)
    check("dry run, edited plan line -> refused (hash vs LOCK)", r.returncode == 2 and "hashes do not match" in r.stderr,
          err=r.stderr.strip()[-160:])
    (cp / "plan.jsonl").write_text("\n".join(orig) + "\n")
    subprocess.run(["tmux", "new-session", "-d", "-s", "ap-c10p-test-sess", "sleep 120"], check=True)
    try:
        r = run(**dry)
    finally:
        subprocess.run(["tmux", "kill-session", "-t", "ap-c10p-test-sess"])
    check("dry run, tmux session exists -> refused", r.returncode == 2 and "already exists" in r.stderr, err=r.stderr.strip()[-120:])
    r = run(**dry, MIN_FREE_MIB="999999")
    check("dry run, MIN_FREE_MIB above GPU 1's free memory -> refused", r.returncode == 2 and "MiB free <" in r.stderr,
          err=r.stderr.strip()[-160:])
    r = run(["7"], **dry)
    ses = subprocess.run(["tmux", "has-session", "-t", "ap-roll-campaign10"], capture_output=True).returncode == 0
    ses2 = subprocess.run(["tmux", "has-session", "-t", "ap-c10p-test-sess"], capture_output=True).returncode == 0
    check("dry run, all checks pass -> prints 7 tmux commands, starts nothing", r.returncode == 0 and
          "DRY RUN: all checks passed" in r.stdout and r.stdout.count("t7_worker_loop.sh") == 7 and not ses and not ses2
          and not (cp / "launches.txt").exists(), out=r.stdout.strip()[-600:], err=r.stderr.strip()[-200:])
    (TMP / "launch_dryrun_stdout.txt").write_text(r.stdout + "\n--- stderr\n" + r.stderr)
    # smoke script: real call refused without RERUNS_DONE; its STOP stays
    r = subprocess.run(["bash", str(RUN / "scripts/c10_smoke.sh")], capture_output=True, text=True, env=env, cwd=RUN)
    check("c10_smoke.sh: refused without RERUNS_DONE (exit 2), _smoke_c10/STOP still present",
          r.returncode == 2 and "RERUNS_DONE" in r.stderr and (SMOKE / "STOP").exists(), rc=r.returncode)
    # smoke script on a scratch copy with tmux replaced by echo: shows the exact command it would start
    sc = TMP / "smoke_copy"
    if sc.exists():
        shutil.rmtree(sc)
    shutil.copytree(SMOKE, sc)
    txt = (RUN / "scripts/c10_smoke.sh").read_text()
    txt = txt.replace("CAMP=$RUN/data/smolvla_nominal/_smoke_c10", f"CAMP={sc}")
    txt = txt.replace("tmux new-session -d -s $SESS -n w0", "echo TMUXCMD")
    txt = txt.replace('>> $RUN/JOURNAL.md', '>> /dev/null')
    (TMP / "c10_smoke_echo.sh").write_text(txt)
    r = subprocess.run(["bash", str(TMP / "c10_smoke_echo.sh")], capture_output=True, text=True,
                       env=dict(env, C10_SMOKE_WITHOUT_RERUNS_DONE="1"), cwd=RUN)
    cmd = next((l for l in r.stdout.splitlines() if l.startswith("TMUXCMD")), "")
    syn = subprocess.run(["bash", "-n", "-c", cmd[len("TMUXCMD "):]], capture_output=True, text=True)
    check("c10_smoke.sh (copy, tmux -> echo): checks pass, STOP removed only in the copy, command parses",
          r.returncode == 0 and "t7_worker_loop.sh" in cmd and "c10_check_episodes.py" in cmd and syn.returncode == 0
          and not (sc / "STOP").exists() and (SMOKE / "STOP").exists(), cmd=cmd[-400:], err=r.stderr[-300:])
    (TMP / "smoke_echo_stdout.txt").write_text(r.stdout + "\n--- stderr\n" + r.stderr)
    shutil.rmtree(sc)
    shutil.rmtree(cp)
    fake_done.unlink()
    save("launch")


# ------------------------------------------------------------------ analysis on synthetic data (analysis env)
def synth_campaign(d, model, seed=0, keep=1.0, p_prefix=0.95):
    """synthetic campaign dir: campaign 10's real plan + synthetic records (flag synthetic = True).
    model: 'latent' (p_fail = Phi(z), z ~ N(1.0, 1) for failing bases, N(-0.2, 1) for succeeding),
    'copy' (every continuation has the base's outcome), 'coin' (p_fail = .5 for every base)."""
    import numpy as np
    from scipy.stats import norm
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    plan = jl(C10 / "plan.jsonl")
    shutil.copy(C10 / "plan.jsonl", d / "plan.jsonl")
    g = np.random.default_rng(seed)
    pz = {}
    recs = []
    for it in plan:
        if keep < 1.0 and g.random() > keep:
            continue
        bk = (it["base_key"], it["branch_q"])
        if bk not in pz:
            z = g.normal(1.0 if not it["base_success"] else -0.2, 1.0)
            pz[bk] = float(norm.cdf(z))
        r = dict(it, synthetic=True, error=None, T=500, file="none")
        if it["control"]:
            r.update(success=it["base_success"], c10_prefix_identical=True, c10_prefix_actions_identical=True,
                     c10_scene_identical=True, c10_full_identical=True, c10_prefix_first_diff_call=None)
        else:
            pf = {"latent": pz[bk], "copy": float(not it["base_success"]), "coin": 0.5}[model]
            ok = bool(g.random() < p_prefix)
            r.update(success=bool(g.random() >= pf), c10_prefix_identical=ok, c10_prefix_actions_identical=ok,
                     c10_scene_identical=True, c10_full_identical=False,
                     c10_prefix_first_diff_call=None if ok else int(g.integers(1, it["branch_call"])))
        recs.append(r)
    with open(d / "episodes.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return plan, recs


def run_an(d, *extra):
    py = str(RUN / "env/bin/python")
    return subprocess.run([py, "-B", str(RUN / "scripts/c10_analyze.py"), "--campaign", str(d), "--out", str(d / "out"),
                           "--synthetic-monitors", *extra], capture_output=True, text=True, cwd=RUN,
                          env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))


def t_analyze():
    import numpy as np
    from scipy.stats import norm
    import c10_analyze as A
    base = TMP / "an"
    # A) latent model, complete, with the score-reading check
    dA = base / "latent"
    plan, recs = synth_campaign(dA, "latent", seed=1)
    r = run_an(dA)
    check("analysis on a complete synthetic campaign: exit 0, synthetic banner, no PARTIAL label",
          r.returncode == 0 and "SYNTHETIC DATA" in r.stdout and "PARTIAL" not in r.stdout, err=r.stderr[-400:])
    R = json.load(open(dA / "out/c10_analysis.json"))
    # independent recomputation of the ceiling at q .25 (prefix-identical continuations)
    sh = {}
    for x in recs:
        if x["control"] or not x["c10_prefix_identical"] or x["branch_q"] != 0.25:
            continue
        sh.setdefault(x["base_key"], []).append(int(not x["success"]))
    pairs = {}
    for it in plan:
        if it["branch_q"] == 0.25 and not it["control"]:
            pairs.setdefault(it["scene"], {})[it["pair_role"]] = it["base_key"]
    cs = []
    for g, dd in pairs.items():
        if dd["fail"] in sh and dd["succ"] in sh:
            a, b = np.mean(sh[dd["fail"]]), np.mean(sh[dd["succ"]])
            cs.append(1.0 if a > b else 0.5 if a == b else 0.0)
    v = R["per_q"]["0.25"]["pairs_pi"]["ceiling"]["value"]
    check("ceiling (q .25) == independent mean of pair comparisons", abs(v - 100 * np.mean(cs)) < 1e-9 and
          R["per_q"]["0.25"]["pairs_pi"]["n_pairs"] == len(cs), value=v, indep=100 * np.mean(cs), n=len(cs))
    q25 = [x for x in recs if x["branch_q"] == 0.25]
    va = 100 * np.mean([x["c10_prefix_actions_identical"] for x in q25])
    check("Q51a value == independent share over q .25 replays", abs(R["registered"]["Q51a"]["value"] - va) < 1e-9)
    ci = R["per_q"]["0.25"]["pairs_pi"]["ceiling"]["task_ci"]
    check("intervals present and contain the point", ci[0] <= v <= ci[1], ci=ci)
    res = json.load(open(RUN / "results/method_own/eval/RESULT.json"))["replicate"]
    ref = R["reference_within"]
    ok = all(abs(ref[str(q)][m] - res[m]["all"][f"within{int(q * 100)}"]) < 1e-9 for q in (0.25, 0.5) for m in ("stac_single", "all_gbt"))
    check("score reading: STAC-Single / all_gbt on all matched pairs of E == the evaluation's replicate panel (RESULT.json)",
          ok, ref=ref)
    b = R["registered"]["DR-B1"]
    check("DR-B1 block: exactly one of the three cases met", sum(b[c]["met"] for c in ("case1", "case2", "case3")) == 1)
    md = (dA / "out/c10_analysis.md").read_text()
    bad = [w for w in ("refuted", "confirmed", "supported", "verdict", "holds", "fails") if w in md.lower()]
    check("no verdict words in the output", not bad, found=bad)
    check("per-base CSV has one row per base and q", len(open(dA / "out/c10_base_shares.csv").read().splitlines()) - 1 ==
          len({(it["base_key"], it["branch_q"]) for it in plan if not it["control"]}))
    # B) continuations copy the base outcome -> ceiling 100
    dB = base / "copy"
    synth_campaign(dB, "copy", seed=2, p_prefix=1.0)
    r = run_an(dB, "--no-reference")
    RB = json.load(open(dB / "out/c10_analysis.json"))
    check("continuations = base outcome -> ceiling 100 at both q", r.returncode == 0 and
          all(RB["per_q"][q]["pairs_pi"]["ceiling"]["value"] == 100.0 for q in ("0.25", "0.5")))
    # C) coin flips -> ceiling near 50. (First version of this test: ONE seed, "task CI contains 50": failed with
    #    56.6 [52.3, 61.2], a ~2 SE deviation under the null (SE ~ 3.1 points for 188 pairs); a single-seed interval
    #    test fails in ~5 % of seeds by design. Replaced by a coverage test over 20 seeds, in process.)
    vals, cov_t, cov_s = [], 0, 0
    for sd in range(20):
        dC = base / "coin"
        synth_campaign(dC, "coin", seed=100 + sd)
        Rc, _ = A.analyze(dC, False, synthetic_monitors=True)
        x = Rc["per_q"]["0.25"]["pairs_pi"]["ceiling"]
        vals.append(x["value"])
        cov_t += x["task_ci"][0] <= 50 <= x["task_ci"][1]
        cov_s += x["scene_ci"][0] <= 50 <= x["scene_ci"][1]
    m, se = float(np.mean(vals)), float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    check("outcomes independent of the base (p = .5), 20 seeds: mean ceiling within 2.5 SE of 50, scene-CI coverage >= 16/20",
          abs(m - 50) < 2.5 * se and cov_s >= 16, mean=round(m, 2), se=round(se, 2), sd_single=round(se * math.sqrt(20), 2),
          coverage_task=cov_t, coverage_scene=cov_s)
    # D) partial: refused without --partial, labelled with it
    dD = base / "partial"
    _, rD = synth_campaign(dD, "latent", seed=4, keep=0.7)
    r = run_an(dD, "--no-reference")
    check("incomplete campaign without --partial -> refused (exit 2)", r.returncode == 2 and "REFUSED" in r.stderr)
    r = run_an(dD, "--no-reference", "--partial")
    heads = [l for l in (dD / "out/c10_analysis.md").read_text().splitlines() if l.startswith("##") or l.startswith("split half")
             or l.startswith("PARTIAL") or l.startswith("DR-B1")]
    lab = f"PARTIAL: {len(rD)} of {len(jl(C10 / 'plan.jsonl'))}"
    check("--partial: every table heading labelled 'PARTIAL: n of N'", r.returncode == 0 and heads and
          all(lab in h for h in heads), label=lab, unlabelled=[h for h in heads if lab not in h][:3])
    # E) split-half estimator, large synthetic sample with known truth
    out = []
    g = np.random.default_rng(7)
    for mu in (0.6, 1.2, 2.0):
        n = 20000
        pf, ps = norm.cdf(g.normal(mu, 1, n)), norm.cdf(g.normal(0, 1, n))
        F = (g.random((n, 4)) < pf[:, None]).astype(int)
        S = (g.random((n, 4)) < ps[:, None]).astype(int)
        truth = 100 * norm.cdf(mu / math.sqrt(2))
        sh = A.split_half([("t", f"t|init{i}", F[i].tolist(), S[i].tolist()) for i in range(n)])
        out.append(dict(mu=mu, truth=truth, A_half=sh["A_half"], A_4=sh["A_4"], A_inf=sh["A_inf_binormal"],
                        A_4_pred=sh["A_4_predicted"], r_half=sh["r_half"], A_m=sh["A_m_subset_mean"]))
    mono = all(o["A_half"] < o["A_4"] < o["truth"] for o in out)
    check("split half on 20,000 synthetic pairs: A_half < A_4 < true ceiling (attenuation visible)", mono,
          rows=[{k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items() if k != "A_m"} for o in out])
    err = [o["A_inf"] - o["truth"] for o in out]
    err4 = [o["A_4"] - o["truth"] for o in out]
    check("split half: binormal A_inf closer to the truth than A_4 in every setting (bias recorded)",
          all(abs(e) < abs(e4) for e, e4 in zip(err, err4)), A_inf_minus_truth=[round(e, 2) for e in err],
          A_4_minus_truth=[round(e, 2) for e in err4])
    import math as _m  # noqa: F401
    save("analyze")


# ------------------------------------------------------------------ Q53 preparation: features / regression / m = 12 plan
def t_features():
    py = str(RUN / "env_rollout/bin/python")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    env.pop("MUJOCO_EGL_DEVICE_ID", None)
    for q in ("0.25", "0.5"):
        r = subprocess.run(["nice", "-n", "15", py, "-B", str(RUN / "scripts/c10_features.py"), "--q", q, "--check"],
                           capture_output=True, text=True, env=env, cwd=RUN)
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]
        d = json.loads(line[-1]) if line else {}
        check(f"q={q}: (b) features of the truncated episode == row c-1 of the full episode (all bases)", d.get("b_causal"), **d)
        check(f"q={q}: (c) features unchanged when every step after the branch step is overwritten", d.get("c_ignores_later_steps"))
        check(f"q={q}: sub-goal predicates from stored states: full goal false at the branch step for every base, true at "
              f"the last step of every successful base", d.get("full_goal_true_at_branch") == 0 and
              d.get("full_goal_true_at_success_end") == d.get("n_success") and d.get("n_success", 0) > 0)
        import numpy as np
        z = np.load(RUN / f"cache/c10/c10_features_q{int(float(q) * 100)}.npz")
        m = json.loads(str(z["meta_json"]))
        check(f"q={q}: reconstruction of the stored state (lag-corrected object positions) <= 2e-7", float(z["recon_maxabs"].max()) <= 2e-7,
              max=float(z["recon_maxabs"].max()), n_a=z["Xa"].shape[1], n_b=z["Xb"].shape[1], n_c=z["Xc"].shape[1],
              hs=list(z["H"].shape), n=len(m["bases"]))
    save("features")


Q53T = TMP / "q53"


def t_q53():
    import numpy as np
    py = str(RUN / "env/bin/python")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    if Q53T.exists():
        shutil.rmtree(Q53T)
    Q53T.mkdir(parents=True)
    jobs = [("planted", k) for k in range(3)] + [("noise", k) for k in range(10)]
    running, done = [], []
    t0 = time.time()
    while jobs or running:
        while jobs and len(running) < 4:
            mode, k = jobs.pop(0)
            p = subprocess.Popen(["nice", "-n", "15", py, "-B", str(RUN / "scripts/c10_regress.py"), "--synthetic", mode,
                                  "--seed", str(k), "--out", str(Q53T)], stdout=open(Q53T / f"{mode}_{k}.log", "w"),
                                 stderr=subprocess.STDOUT, env=env, cwd=RUN)
            running.append((mode, k, p))
        time.sleep(5)
        for x in list(running):
            if x[2].poll() is not None:
                running.remove(x); done.append((x[0], x[1], x[2].returncode))
    check("13 synthetic regression runs (3 planted, 10 noise seeds; both branch times) exit 0", all(rc == 0 for *_, rc in done),
          rcs=done, wall_s=round(time.time() - t0))
    R = {}
    for mode, k, _ in done:
        R[(mode, k)] = json.load(open(Q53T / f"c10_q53_SYNTHETIC_{mode}_s{k}.json"))["results"]
    md = "".join(open(f).read() for f in Q53T.glob("*.md"))
    check("every synthetic table heading carries the SYNTHETIC label", all("SYNTHETIC" in l for l in md.splitlines()
          if l.startswith("## ") or l.startswith("### ")))
    rows = ["stac_single", "ceiling"] + [f"{w}|{t}" for w in ("a", "a+b", "a+c", "a+b+c") for t in ("share", "outcome")]
    summ = {}
    for mode in ("planted", "noise"):
        for q in ("0.25", "0.5"):
            vals = {r: [R[(m, k)][q]["pairs"][r]["value"] for (m, k) in R if m == mode] for r in rows}
            summ[f"{mode}_q{q}"] = {r: round(float(np.mean(v)), 2) for r, v in vals.items()}
    pl = [R[(m, k)][q] for (m, k) in R if m == "planted" for q in ("0.25", "0.5")]
    gain_c = [x["pairs"]["a+c|share"]["value"] - x["pairs"]["a|share"]["value"] for x in pl]
    gain_bc = [x["pairs"]["a+b+c|share"]["value"] - x["pairs"]["a|share"]["value"] for x in pl]
    gain_b = [x["pairs"]["a+b|share"]["value"] - x["pairs"]["a|share"]["value"] for x in pl]
    check("planted signal in c: a+c (share-trained) above a in every run (3 seeds x 2 q), mean gain >= 4",
          all(g > 0 for g in gain_c) and np.mean(gain_c) >= 4, gains=[round(g, 1) for g in gain_c],
          gains_abc=[round(g, 1) for g in gain_bc])
    check("planted signal not in b: a+b - a within 3 points on average", abs(np.mean(gain_b)) <= 3,
          gains=[round(g, 1) for g in gain_b])
    check("planted: ceiling (the noisy share itself) above every model on average",
          all(summ[f"planted_q{q}"]["ceiling"] > max(v for k_, v in summ[f"planted_q{q}"].items() if k_ != "ceiling")
              for q in ("0.25", "0.5")), means=summ)
    nz = [R[(m, k)][q] for (m, k) in R if m == "noise" for q in ("0.25", "0.5")]
    cov = {}
    for r in rows:
        v = np.array([x["pairs"][r]["value"] for x in nz])
        ct = sum(x["pairs"][r]["task_ci"][0] <= 50 <= x["pairs"][r]["task_ci"][1] for x in nz)
        cs = sum(x["pairs"][r]["scene_ci"][0] <= 50 <= x["pairs"][r]["scene_ci"][1] for x in nz)
        cov[r] = dict(mean=round(float(v.mean()), 2), se=round(float(v.std(ddof=1) / math.sqrt(len(v))), 2),
                      task_cov=f"{ct}/{len(nz)}", scene_cov=f"{cs}/{len(nz)}")
    ok = all(abs(c["mean"] - 50) <= 2.5 * max(c["se"], 0.5) for c in cov.values())
    check("noise target (10 seeds x 2 q): every row's mean AUROC within 2.5 SE of 50", ok, coverage=cov)
    ok2 = all(int(c["scene_cov"].split("/")[0]) >= 16 for c in cov.values())
    check("noise target: scene-level interval covers 50 in >= 16 of 20 runs for every row", ok2)
    json.dump(dict(planted_means=summ, noise_coverage=cov), open(OUT / "c10_tests_q53_SYNTHETIC_summary.json", "w"), indent=1)
    # real mode: refused without campaign data; --partial on the empty campaign is labelled and fits nothing
    r = subprocess.run([py, "-B", str(RUN / "scripts/c10_regress.py"), "--out", str(Q53T / "real")], capture_output=True,
                       text=True, env=env, cwd=RUN)
    check("real mode on the (empty) campaign 10 without --partial -> refused (exit 2)", r.returncode == 2 and "REFUSED" in r.stderr)
    r = subprocess.run([py, "-B", str(RUN / "scripts/c10_regress.py"), "--partial", "--out", str(Q53T / "real")],
                       capture_output=True, text=True, env=env, cwd=RUN)
    heads = [l for l in r.stdout.splitlines() if l.startswith("## ")]
    check("--partial on the empty campaign: every heading 'PARTIAL: 0 of 2696', no model fitted", r.returncode == 0 and heads
          and all("PARTIAL: 0 of 2696" in h for h in heads), heads=heads)
    shutil.rmtree(Q53T / "real")
    save("q53")


def t_m12():
    from aprollout import c10_branch as CB
    from aprollout import c10_branch_m12 as M
    py = str(RUN / "env_rollout/bin/python")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="", PYTHONPATH=str(RUN / "src"))
    c10 = jl(C10 / "plan.jsonl")
    for q, n_exp in ((0.25, 376 * 8), (0.5, 278 * 8)):
        d = TMP / f"campaign10b_q{int(q * 100)}_TEST"
        if d.exists():
            shutil.rmtree(d)
        r = subprocess.run([py, "-B", str(RUN / "scripts/c10_plan_m12.py"), "--q", str(q), "--campaign", str(d)],
                           capture_output=True, text=True, env=env, cwd=RUN)
        plan = jl(d / "plan.jsonl")
        st = (d / "STOP").stat().st_mtime
        check(f"q={q}: extension written ({n_exp} = bases x 8), STOP first", r.returncode == 0 and len(plan) == n_exp and
              all(st < (d / f).stat().st_mtime for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json")), err=r.stderr[-300:])
        b10 = {it["base_key"] for it in c10 if it["branch_q"] == q and not it["control"]}
        check(f"q={q}: same base rollouts, indices 4-11 each, keys unique", {it["base_key"] for it in plan} == b10 and
              all(sorted(it2["cont_index"] for it2 in plan if it2["base_key"] == bk) == list(range(4, 12)) for bk in list(b10)[:50])
              and len({it["key"] for it in plan}) == len(plan))
        s_ext = {it["branch_seed"] for it in plan}
        s_c10 = {it["branch_seed"] for it in c10 if not it["control"]}
        check(f"q={q}: branch seeds by the same derivation, distinct, disjoint from campaign 10's",
              all(it["branch_seed"] == CB.branch_seed(it["base_key"], q, it["cont_index"]) for it in plan) and
              len(s_ext) == len(plan) and not (s_ext & s_c10))
        try:
            M.verify_lock_m12(d); ok = True
        except SystemExit:
            ok = False
        check(f"q={q}: verify_lock_m12 passes on the written extension", ok)
        r = subprocess.run([py, "-B", str(RUN / "scripts/c10_plan_m12.py"), "--q", str(q), "--campaign", str(d), "--check"],
                           capture_output=True, text=True, env=env, cwd=RUN)
        check(f"q={q}: --check regenerates the identical plan", r.returncode == 0 and "matches" in r.stdout)
        # worker paths with the extension module
        w = [py, "-B", "-m", "aprollout.c10_branch_m12", "worker", "--campaign", str(d), "--worker", "wt", "--launch", "t"]
        r = subprocess.run(w, capture_output=True, text=True, env=dict(env, CUDA_VISIBLE_DEVICES="1", MUJOCO_EGL_DEVICE_ID="1"), cwd=RUN)
        check(f"q={q}: m12 worker with STOP -> exit 0 before loading anything", r.returncode == 0 and "before loading anything" in r.stdout)
        (d / "STOP").unlink()
        r = subprocess.run(w, capture_output=True, text=True, env=env, cwd=RUN)
        check(f"q={q}: m12 worker without STOP, CUDA_VISIBLE_DEVICES='' -> LOCK passes, gpuguard exit 97", r.returncode == 97,
              rc=r.returncode, err=r.stderr[-200:])
        lines = (d / "plan.jsonl").read_text().splitlines()
        lines[0] = lines[0].replace('"cont_index": 4', '"cont_index": 3')
        (d / "plan.jsonl").write_text("\n".join(lines) + "\n")
        r = subprocess.run(w, capture_output=True, text=True, env=dict(env, CUDA_VISIBLE_DEVICES="1", MUJOCO_EGL_DEVICE_ID="1"), cwd=RUN)
        check(f"q={q}: edited extension plan -> LOCK refusal exit 4 before the guard", r.returncode == 4)
        shutil.rmtree(d)
        check(f"q={q}: temporary extension directory deleted; data/smolvla_nominal/campaign10b_q{int(q * 100)} not created",
              not d.exists() and not (RUN / f"data/smolvla_nominal/campaign10b_q{int(q * 100)}").exists())
    try:
        CB.verify_lock(C10); ok = True
    except SystemExit:
        ok = False
    # (until 13:54 on 2026-11-21 this also required campaign10/STOP; it was removed for the launch of campaign 10)
    check("campaign 10 unchanged (verify_lock)", ok, campaign10_STOP_present=(C10 / "STOP").exists())
    save("m12")


def t_q53_recheck():
    """re-evaluation of the saved synthetic runs of t_q53 with the corrected noise check (results of the first
    evaluation: results/method_own/c10_tests_q53_firstrun.json, 6/9). Correction: in the noise world p differs between
    bases and the synthetic labels are drawn from p, so the share ('ceiling' row) is informative BY CONSTRUCTION
    (it is the state-determined part no feature reads); the chance check applies to STAC-Single and the 8 model rows
    only. The planted 'not in b' check is kept unchanged (it failed: a genuine property, see the report)."""
    import numpy as np
    R = {}
    for f in sorted(Q53T.glob("c10_q53_SYNTHETIC_*.json")):
        d = json.load(open(f))
        R[(d["synthetic"], d["seed"])] = d["results"]
    models = ["stac_single"] + [f"{w}|{t}" for w in ("a", "a+b", "a+c", "a+b+c") for t in ("share", "outcome")]
    pl = [R[k][q] for k in R if k[0] == "planted" for q in ("0.25", "0.5")]
    gain_c = [x["pairs"]["a+c|share"]["value"] - x["pairs"]["a|share"]["value"] for x in pl]
    gain_b = [x["pairs"]["a+b|share"]["value"] - x["pairs"]["a|share"]["value"] for x in pl]
    check("planted signal in c: a+c above a in all 6 runs, mean gain >= 4", all(g > 0 for g in gain_c) and np.mean(gain_c) >= 4,
          mean=round(float(np.mean(gain_c)), 2), gains=[round(g, 1) for g in gain_c])
    check("planted signal not in b: a+b - a within 3 points on average (unchanged check)", abs(np.mean(gain_b)) <= 3,
          mean=round(float(np.mean(gain_b)), 2), gains=[round(g, 1) for g in gain_b])
    nz = [R[k][q] for k in R if k[0] == "noise" for q in ("0.25", "0.5")]
    cov = {}
    for r in models + ["ceiling"]:
        v = np.array([x["pairs"][r]["value"] for x in nz])
        cov[r] = dict(mean=round(float(v.mean()), 2), se=round(float(v.std(ddof=1) / math.sqrt(len(v))), 2),
                      task_cov=int(sum(x["pairs"][r]["task_ci"][0] <= 50 <= x["pairs"][r]["task_ci"][1] for x in nz)),
                      scene_cov=int(sum(x["pairs"][r]["scene_ci"][0] <= 50 <= x["pairs"][r]["scene_ci"][1] for x in nz)))
    check("noise (20 runs): STAC-Single and every model row within 2.5 SE of 50", all(abs(cov[r]["mean"] - 50) <= 2.5 * cov[r]["se"] for r in models),
          **{r: cov[r] for r in models})
    check("noise: scene-level interval covers 50 in >= 16 of 20 runs for STAC-Single and every model row",
          all(cov[r]["scene_cov"] >= 16 for r in models), task_cov={r: cov[r]["task_cov"] for r in models})
    check("noise: the share itself is informative (p varies between bases; labels drawn from p): ceiling row > 55 on average",
          cov["ceiling"]["mean"] > 55, ceiling=cov["ceiling"])
    save("q53_recheck")


def t_m12_launch():
    """the extension directory data/smolvla_nominal/campaign10_m12 (--q both) and scripts/c10m12_launch.sh."""
    from aprollout import c10_branch as CB
    from aprollout import c10_branch_m12 as M
    M12 = RUN / "data/smolvla_nominal/campaign10_m12"
    plan = jl(M12 / "plan.jsonl")
    c10 = jl(C10 / "plan.jsonl")
    st = (M12 / "STOP").stat().st_mtime
    check("campaign10_m12: STOP first, 3,008 q .25 + 2,224 q .50 episodes, q .25 units first",
          all(st < (M12 / f).stat().st_mtime for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json")) and
          sum(it["branch_q"] == 0.25 for it in plan) == 3008 and sum(it["branch_q"] == 0.5 for it in plan) == 2224 and
          plan[0]["branch_q"] == 0.25 and plan[-1]["branch_q"] == 0.5 and [it["idx"] for it in plan] == list(range(len(plan))))
    s_m = [it["branch_seed"] for it in plan]
    s_c = {it["branch_seed"] for it in c10 if not it["control"]}
    check("seeds: crc32 rule for i = 4..11, all distinct, none equal to campaign 10's (i = 0..3)",
          all(it["branch_seed"] == CB.branch_seed(it["base_key"], it["branch_q"], it["cont_index"]) and 4 <= it["cont_index"] <= 11
              for it in plan) and len(set(s_m)) == len(s_m) and not (set(s_m) & s_c), n=len(s_m))
    same = all({k: v for k, v in it.items() if k not in M.VARYING} ==
               {k: v for k, v in ref.items() if k not in M.VARYING}
               for it, ref in zip(plan[:8], [next(x for x in c10 if x["base_key"] == plan[0]["base_key"] and x["branch_q"] == 0.25 and x["cont_index"] == 0)] * 8))
    check("items = campaign 10's cont-0 item with only key / idx / unit / cont_index / branch_seed changed", same)
    try:
        M.verify_lock_m12(M12); ok = True
    except SystemExit:
        ok = False
    check("verify_lock_m12 on campaign10_m12", ok)
    # queue restricted to one branch time (scratch copy; claims written only there)
    qd = TMP / "m12_queue"
    if qd.exists():
        shutil.rmtree(qd)
    qd.mkdir(parents=True)
    for f in ("plan.jsonl", "units.jsonl"):
        shutil.copy(M12 / f, qd / f)
    for qs, want in (({0.25}, 0.25), ({0.5}, 0.5)):
        Q = M.restricted_queue_class(qs)(qd, f"w{want}", f"L{want}")
        got = set()
        for _ in range(5):
            u, todo = Q.next_unit()
            got |= {Q.items[k]["branch_q"] for k in todo}
        check(f"worker filter C10M12_Q={want}: only units of q = {want} are claimed", got == {want}, got=sorted(got))
    shutil.rmtree(qd)
    os.environ["C10M12_Q"] = "0.5"
    a = M.q_filter()
    os.environ["C10M12_Q"] = ""
    b = M.q_filter()
    os.environ.pop("C10M12_Q")
    check("q_filter: '0.5' -> {0.5}, '' -> all", a == {0.5} and b is None)
    # launcher
    L = str(RUN / "scripts/c10m12_launch.sh")
    env = {k: v for k, v in os.environ.items() if not k.startswith("C10M12_")}
    cp = TMP / "m12_launch_camp"
    if cp.exists():
        shutil.rmtree(cp)
    cp.mkdir(parents=True)
    for f in ("plan.jsonl", "units.jsonl", "meta.json", "LOCK.json", "STOP"):
        shutil.copy(M12 / f, cp / f)
    fake_done = TMP / "FAKE_RERUNS_DONE_m12"
    fake_done.write_text("test file\n")

    def run(args, **kw):
        return subprocess.run(["bash", L, *args], capture_output=True, text=True, env=dict(env, **kw), cwd=RUN, timeout=900)
    r = run(["--q", "25"])
    check("real call: refused (STOP present in campaign10_m12; RERUNS_DONE exists)", r.returncode == 2 and "STOP exists" in r.stderr,
          err=r.stderr.strip()[-150:])
    r = run(["--q", "75"]); check("--q 75 -> refused", r.returncode == 2 and "--q must be" in r.stderr)
    r = run([]); check("no --q -> refused", r.returncode == 2 and "--q must be" in r.stderr)
    r = run(["--q", "both", "9"]); check("9 workers -> refused", r.returncode == 2 and "workers must be" in r.stderr)
    r = run(["--q", "25"], C10M12_CAMP=str(cp), C10M12_RERUNS_DONE=str(fake_done))
    check("test overrides ignored without dry run (refused on the real directory's STOP)", r.returncode == 2 and "STOP exists" in r.stderr and
          str(cp) not in r.stderr)
    dry = dict(C10M12_DRYRUN="1", C10M12_CAMP=str(cp), C10M12_RERUNS_DONE=str(fake_done), C10M12_SESSION="ap-c10p-m12test-sess")
    r = run(["--q", "25"], **dict(dry, C10M12_RERUNS_DONE=str(TMP / "does_not_exist")))
    check("dry run, no RERUNS_DONE -> refused", r.returncode == 2 and "does_not_exist does not exist" in r.stderr, err=r.stderr.strip()[-150:])
    r = run(["--q", "25"], **dry); check("dry run, STOP present -> refused", r.returncode == 2 and "STOP exists" in r.stderr)
    (cp / "STOP").unlink()
    lines = (cp / "plan.jsonl").read_text().splitlines()
    orig = list(lines)
    lines[2] = lines[2].replace('"cont_index": 6', '"cont_index": 7')
    (cp / "plan.jsonl").write_text("\n".join(lines) + "\n")
    r = run(["--q", "25"], **dry); check("dry run, edited plan line -> refused (hash)", r.returncode == 2 and "hashes do not match" in r.stderr)
    (cp / "plan.jsonl").write_text("\n".join(orig) + "\n")
    r = run(["--q", "25"], **dry)
    check("dry run, campaign 10's session ap-roll-campaign10 running -> refused", r.returncode == 2 and "campaign 10 is still running" in r.stderr,
          err=r.stderr.strip()[-150:])
    dry2 = dict(dry, C10M12_C10SESSION="ap-c10p-nonexistent-c10")
    subprocess.run(["tmux", "new-session", "-d", "-s", "ap-c10p-m12test-sess", "sleep 120"], check=True)
    try:
        r = run(["--q", "25"], **dry2)
    finally:
        subprocess.run(["tmux", "kill-session", "-t", "ap-c10p-m12test-sess"])
    check("dry run, extension session exists -> refused", r.returncode == 2 and "already exists" in r.stderr)
    r = run(["--q", "25"], **dict(dry2, MIN_FREE_MIB="999999"))
    check("dry run, MIN_FREE_MIB above free -> refused", r.returncode == 2 and "MiB free <" in r.stderr)
    out = {}
    for q, n in (("25", 3008), ("50", 2224), ("both", 5232)):
        r = run(["--q", q, "7"], **dry2)
        ok = (r.returncode == 0 and "DRY RUN: all checks passed" in r.stdout and r.stdout.count("t7_worker_loop.sh") == 7 and
              f"({n} episodes" in r.stdout and ("C10M12_Q=" + {"25": "0.25", "50": "0.5", "both": ""}[q] + " ") in r.stdout)
        disk = [l for l in r.stdout.splitlines() if "projected extension" in l]
        out[q] = disk[0] if disk else r.stderr.strip()[-200:]
        check(f"dry run --q {q}: all checks pass, 7 workers with C10M12_Q set, {n} episodes, nothing started", ok and
              subprocess.run(["tmux", "has-session", "-t", "ap-roll-campaign10m12"], capture_output=True).returncode != 0, disk=out[q])
        (TMP / f"m12_dryrun_{q}.txt").write_text(r.stdout + "\n--- stderr\n" + r.stderr)
    shutil.rmtree(cp); fake_done.unlink()
    check("campaign10_m12 untouched by the tests (STOP present, no launches.txt, LOCK verifies)",
          (M12 / "STOP").exists() and not (M12 / "launches.txt").exists())
    save("m12_launch")


# ------------------------------------------------------------------ DR-B2 / DR-B3 / extension reading (analysis env)
DRB = TMP / "drb" / "out"   # a directory named out: never selected by scripts/git_select.py


def stac_windows_synth():
    """synthetic STAC-Single windows per (base, q) exactly as c10_analyze.py --synthetic-monitors computes them."""
    import c10_analyze as A
    plan = jl(C10 / "plan.jsonl")
    recs = {it["base_key"]: dict(n_calls=it["base_n_calls"]) for it in plan}
    sc = A.synthetic_monitor_scores("stac_single", recs)
    return {(it["base_key"], it["branch_q"]): A.window_score(sc[it["base_key"]], it["branch_q"])[0] for it in plan}


def fixture_outcomes(plan, models, seed, p_prefix=1.0, sw=None):
    """per (base, q) the failure probability of its continuations by the model of its branch time:
    copy = the base's own outcome (ceiling 100); mirror = in every pair the base with the higher synthetic STAC fails
    all its continuations, the other none (ceiling == STAC pair by pair: d = 0); mirror6 = mirror, except that on
    exactly ceil(6 % of the pairs) pairs where STAC ranks wrongly the base outcome is copied (d = 100 k / n, 6 <= d < 8);
    coin = 0.5."""
    import numpy as np
    sw = sw or stac_windows_synth()
    g = np.random.default_rng(seed)
    by = {}
    for it in plan:
        if not it["control"]:
            by.setdefault((it["scene"], it["branch_q"]), {})[it["pair_role"]] = it["base_key"]
    pf = {}
    for q in (0.25, 0.5):
        pairs = sorted((sc, d) for (sc, qq), d in by.items() if qq == q)
        mdl = models[q]
        wrong = [sc for sc, d in pairs if sw[(d["fail"], q)] < sw[(d["succ"], q)]]
        k = math.ceil(0.06 * len(pairs))
        flip = set(wrong[:k]) if mdl == "mirror6" else set()
        for sc, d in pairs:
            f, s_ = d["fail"], d["succ"]
            if mdl == "copy" or sc in flip:
                pf[(f, q)], pf[(s_, q)] = 1.0, 0.0
            elif mdl in ("mirror", "mirror6"):
                hi = f if sw[(f, q)] > sw[(s_, q)] else s_
                pf[(f, q)], pf[(s_, q)] = float(hi == f), float(hi == s_)
            else:
                pf[(f, q)] = pf[(s_, q)] = 0.5
    return pf, g, sw


def write_fixture(d, items, pf, g, p_prefix=1.0):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d / "plan.jsonl").write_text("".join(json.dumps(it) + "\n" for it in items))
    recs = []
    for it in items:
        r = dict(it, synthetic=True, error=None, T=500, file="none")
        if it["control"]:
            r.update(success=it["base_success"], c10_prefix_identical=True, c10_prefix_actions_identical=True,
                     c10_scene_identical=True, c10_full_identical=True, c10_prefix_first_diff_call=None)
        else:
            ok = bool(g.random() < p_prefix)
            r.update(success=bool(g.random() >= pf[(it["base_key"], it["branch_q"])]), c10_prefix_identical=ok,
                     c10_prefix_actions_identical=ok, c10_scene_identical=True, c10_full_identical=False,
                     c10_prefix_first_diff_call=None if ok else 6)
        recs.append(r)
    (d / "episodes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    return recs


def run_analyze(script, camp, out, *extra):
    r = subprocess.run([str(RUN / "env/bin/python"), "-B", str(script), "--campaign", str(camp), "--out", str(out),
                        "--synthetic-monitors", "--no-reference", *extra], capture_output=True, text=True, cwd=RUN,
                       env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
    return r


def subset(a, b, path=""):
    """every key / value of a is in b (recursive); returns the first difference or None."""
    if isinstance(a, dict):
        if not isinstance(b, dict):
            return path
        for k, v in a.items():
            if k in ("created", "campaign"):
                continue
            if k not in b:
                return f"{path}/{k} missing"
            x = subset(v, b[k], f"{path}/{k}")
            if x:
                return x
        return None
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return None
    return None if a == b else f"{path}: {a!r} != {b!r}"


def subsequence(old, new):
    it = iter(new)
    return all(any(l == x for x in it) for l in old)


def t_drb():
    import numpy as np
    import c10_analyze as A
    from aprollout import c10_branch_m12 as M
    NEW = RUN / "scripts/c10_analyze.py"
    OLD = RUN / "scratch/c10/tests/old/c10_analyze_42329d2.py"
    if DRB.exists():
        shutil.rmtree(DRB)
    DRB.mkdir(parents=True)
    plan = jl(C10 / "plan.jsonl")
    # --- pure rule logic
    st = A.status_of
    check("status_of thresholds: (8, lower 0.1) state; (8, lower 0) in between; (3.9, upper 7.9) at ceiling; "
          "(3.9, upper 8) in between; NaN None",
          st(8, (0.1, 12)) == "state" and st(8, (0.0, 12)) == "in between" and st(3.9, (-2, 7.9)) == "at ceiling"
          and st(3.9, (-2, 8.0)) == "in between" and st(float("nan"), (0, 1)) is None)
    R = A.rules
    a = R({0.25: "in between", 0.5: "in between"}, {}, {})["actions"]
    check("rules: both in between after m = 4 -> extend q = .50 first, q = .25 only if q = .50 does not decide for the "
          "branch-supervised direction", len(a) == 1 and "extend q = .50 first" in a[0], actions=a)
    a = R({0.25: "in between", 0.5: "state"}, {}, {})["actions"]
    check("rules: q .50 state, q .25 in between -> branch-supervised (DR-B2) and q .25 not extended (DR-B3)",
          any("mid-episode" in x for x in a) and any("not extended" in x for x in a), actions=a)
    a = R({0.25: "state", 0.5: "in between"}, {}, {})["actions"]
    check("rules: q .25 state, q .50 in between -> DR-B1 branch-supervised, m = 12 at q .50",
          any("DR-B1" in x and "branch-supervised" in x for x in a) and any("--q 50" in x for x in a), actions=a)
    a = R({0.25: "at ceiling", 0.5: "at ceiling"}, {}, {})["actions"]
    check("rules: at ceiling at both (m = 4) -> search ends (DR-B2)", any("BOTH" in x and "DR-B2)" in x for x in a), actions=a)
    a = R({0.25: "at ceiling", 0.5: "in between"}, {0.5: "at ceiling"}, {})["actions"]
    check("rules: ceiling at both reached with m = 4 at q .25 and m = 12 at q .50 (DR-B3)", any("BOTH" in x and "DR-B3" in x for x in a), actions=a)
    a1 = R({0.25: "at ceiling", 0.5: "in between"}, {0.5: "in between"}, {0.5: dict(value=5.0, task_ci=(0.5, 9.0))})["actions"]
    a2 = R({0.25: "at ceiling", 0.5: "in between"}, {0.5: "in between"}, {0.5: dict(value=5.0, task_ci=(-0.5, 9.0))})["actions"]
    a3 = R({0.25: "at ceiling", 0.5: "in between"}, {0.5: "in between"}, {})["actions"]
    check("rules: still in between after 12 -> tie-break: met -> branch-supervised; not met -> campaign 9; missing -> asks for c10_regress",
          any("branch-supervised monitor is the next direction" in x for x in a1) and any("campaign 9 (D16) runs" in x for x in a2)
          and any("missing" in x for x in a3), a1=a1[-1][-90:], a2=a2[-1][-90:])
    t_met = {0.5: dict(value=5.0, task_ci=(0.5, 9.0))}
    t_not = {0.5: dict(value=5.0, task_ci=(-0.5, 9.0))}
    b1 = R({0.25: "in between", 0.5: "in between"}, {0.5: "in between"}, t_met)["actions"]
    b2 = R({0.25: "in between", 0.5: "in between"}, {0.5: "in between"}, t_not)["actions"]
    b3 = R({0.25: "in between", 0.5: "in between"}, {0.5: "in between"}, {})["actions"]
    check("rules: both undecided, q .50 extended and still in between: q .25 not extended if the q .50 tie-break decides for "
          "the branch-supervised direction, extended if not, conditional while the tie-break is missing",
          any("not extended" in x for x in b1) and not any("--q 25" in x for x in b1) and any("--q 25" in x for x in b2)
          and any("depends on q = .50's tie-break" in x for x in b3) and not any("--q 25" in x for x in b3), b1=b1, b2=b2, b3=b3)
    a = R({0.25: None, 0.5: "state"}, {}, {})["actions"]
    check("rules: no usable pairs at a branch time -> not decidable", a == ["not decidable: no usable matched pairs at q = .25"])
    # --- end-to-end fixtures for the three DR-B2 outcomes (synthetic records and monitors)
    sw = stac_windows_synth()
    cases = {"state": {0.25: "mirror6", 0.5: "copy"}, "ceiling_both": {0.25: "mirror", 0.5: "mirror"},
             "extend_both": {0.25: "mirror6", 0.5: "mirror6"}}
    res = {}
    for name, models in cases.items():
        pf, g, _ = fixture_outcomes(plan, models, 1, sw=sw)
        d = DRB / f"fx_{name}"
        write_fixture(d, plan, pf, g)
        r = run_analyze(NEW, d, d / "out_new", "--no-extension")
        res[name] = json.load(open(d / "out_new/c10_analysis.json")) if r.returncode == 0 else None
        if r.returncode:
            print(r.stderr[-800:])
    b = {k: (v["registered"]["DR-B2"] if v else None) for k, v in res.items()}
    check("fixture q .50 copy (ceiling 100 vs synthetic STAC): DR-B2 case 'state' met, others not", b["state"] and
          b["state"]["case_state"]["met"] is True and b["state"]["case_ceiling_both"]["met"] is False and
          b["state"]["case_extend"]["met"] is False, d=b["state"] and b["state"]["d"])
    check("fixture mirror at both (ceiling == STAC pair by pair, d = 0): 'ceiling at both' met",
          b["ceiling_both"] and b["ceiling_both"]["case_ceiling_both"]["met"] is True and b["ceiling_both"]["d"] == 0.0 and
          res["ceiling_both"]["registered"]["DR-B1"]["case2"]["met"] is True, d=b["ceiling_both"] and b["ceiling_both"]["d"])
    a = res["extend_both"]["registered"]["rules"]["actions"] if res["extend_both"] else []
    check("fixture mirror6 at both (6 <= d < 8): 'extend' met, rules line: extend q = .50 first",
          b["extend_both"] and b["extend_both"]["case_extend"]["met"] is True and 6 <= b["extend_both"]["d"] < 8 and
          any("extend q = .50 first" in x for x in a), d=b["extend_both"] and b["extend_both"]["d"], actions=a)
    md = (DRB / "fx_state/out_new/c10_analysis.md").read_text()
    check("md: DR-B2 table, 'what the rules say' and the pair accounting per task are written",
          "DR-B2 at q = .50" in md and "what the rules say" in md and "pairs per task at q = 0.25 (m = 4)" in md)
    # --- unchanged m = 4: old script (commit 42329d2) vs new, same fixture, no extension data
    allsame = True
    for name in cases:
        d = DRB / f"fx_{name}"
        r0 = run_analyze(OLD, d, d / "out_old")
        r1 = run_analyze(NEW, d, d / "out_new_default")  # default --extension (the real, empty campaign10_m12)
        o, n1, n2 = (json.load(open(d / x / "c10_analysis.json")) for x in ("out_old", "out_new", "out_new_default"))
        diff1, diff2 = subset(o, n1), subset(o, n2)
        csv_same = all((d / "out_old/c10_base_shares.csv").read_text() == (d / x / "c10_base_shares.csv").read_text()
                       for x in ("out_new", "out_new_default"))
        mdo = (d / "out_old/c10_analysis.md").read_text().splitlines()
        md_ok = all(subsequence(mdo, (d / x / "c10_analysis.md").read_text().splitlines()) for x in ("out_new", "out_new_default"))
        ok = r0.returncode == 0 and r1.returncode == 0 and diff1 is None and diff2 is None and csv_same and md_ok
        allsame &= ok
        check(f"unchanged m = 4 ({name}): every value of the old script's JSON identical in the new one (with and without "
              f"the default extension dir), CSV identical, old md lines in order", ok, d1=diff1, d2=diff2, csv=csv_same, md=md_ok)
    # --- extension at one branch time only (q .50), some extension replays diverged (bases with < 12)
    pf, g, _ = fixture_outcomes(plan, cases["extend_both"], 1, sw=sw)
    base_fx = DRB / "fx_extend_both"
    ext_items = M.expected_items(0.5, plan)
    pf12, g12, _ = fixture_outcomes(plan, {0.25: "coin", 0.5: "coin"}, 7, sw=sw)  # coin: non-trivial m = 12 ceiling
    ed = DRB / "fx_ext_q50"
    erecs = write_fixture(ed, ext_items, pf12, g12, p_prefix=0.9)
    r = run_analyze(NEW, base_fx, base_fx / "out_ext", "--extension", str(ed))
    E = json.load(open(base_fx / "out_ext/c10_analysis.json")) if r.returncode == 0 else {}
    if r.returncode:
        print(r.stderr[-1500:])
    n4 = json.load(open(base_fx / "out_new/c10_analysis.json"))
    check("extension at q .50 only: m = 4 results identical to the run without extension, m12 block only at q .50",
          r.returncode == 0 and subset(n4["per_q"], E["per_q"]) is None and "m12" in E["per_q"]["0.5"] and
          "m12" not in E["per_q"]["0.25"] and (base_fx / "out_ext/c10_base_shares.csv").read_text() ==
          (base_fx / "out_new/c10_base_shares.csv").read_text(), diff=subset(n4["per_q"], E["per_q"]))
    m12 = E["per_q"]["0.5"]["m12"]
    c4 = {}
    for x in jl(base_fx / "episodes.jsonl"):
        if x["branch_q"] == 0.5 and not x["control"] and x["c10_prefix_identical"]:
            c4.setdefault(x["base_key"], []).append(int(not x["success"]))
    for x in erecs:
        if x["c10_prefix_identical"]:
            c4.setdefault(x["base_key"], []).append(int(not x["success"]))
    lt12 = sum(1 for it in {it["base_key"] for it in plan if it["branch_q"] == 0.5 and not it["control"]} if len(c4.get(it, [])) < 12)
    check("m = 12: bases with fewer than 12 prefix-identical continuations counted correctly; minimum 1 per base",
          m12["n_bases_lt12_identical"] == lt12 and m12["min_continuations_per_base"] == 1 and lt12 > 0, lt12=lt12,
          dist=m12["n_identical_distribution"])
    pairs = {}
    for it in plan:
        if it["branch_q"] == 0.5 and not it["control"]:
            pairs.setdefault(it["scene"], {})[it["pair_role"]] = it["base_key"]
    cs = []
    for sc, dd in pairs.items():
        if dd["fail"] in c4 and dd["succ"] in c4:
            a_, b_ = np.mean(c4[dd["fail"]]), np.mean(c4[dd["succ"]])
            cs.append(1.0 if a_ > b_ else 0.5 if a_ == b_ else 0.0)
    v = m12["pairs_pi"]["ceiling"]["value"]
    check("m = 12 ceiling == independent recomputation (share of failing among all available prefix-identical of 12)",
          abs(v - 100 * np.mean(cs)) < 1e-9 and m12["pairs_pi"]["n_pairs"] == len(cs), value=round(v, 3), n=len(cs))
    n12 = sum(1 for sc, dd in pairs.items() if len(c4.get(dd["fail"], [])) == 12 and len(c4.get(dd["succ"], [])) == 12)
    sh = m12["pairs_pi"]["split_half"]
    check("m = 12 split half: halves even / odd continuation index, pairs with 12 counted on both bases", sh["n_pairs"] == n12
          and "A_even" in sh and "A_odd" in sh and "A_12" in sh and len(sh["A_m_subset_mean"]) == 12, n=n12)
    # split half halves are fixed by index parity: direct check on a toy input
    toy = [("t", "t|init0", [1, 0] * 6, [0, 0] * 6), ("t", "t|init1", [1] * 12, [0] * 12)]
    x = A.split_half(toy, halves=(A.EVEN, A.ODD), M=12, names=("A_even", "A_odd", "A_12", "R_12", "A_12_predicted"))
    check("split half m = 12 on a toy pair: even half sees all failures (A_even 100), odd half none for pair 0 (A_odd 75)",
          x["A_even"] == 100.0 and x["A_odd"] == 75.0, A_even=x["A_even"], A_odd=x["A_odd"])
    ru = E["registered"]["rules"]
    check("rules line uses m = 12 at the extended branch time and m = 4 at the other; DR-B3 block present at q .50 only",
          ru["source"]["0.5"].startswith("m = 12") and ru["source"]["0.25"] == "m = 4" and list(E["registered"]["DR-B3"]) == ["0.5"],
          status=ru["status"], actions=ru["actions"])
    # partial extension: refused without --partial, labelled with it
    pd = DRB / "fx_ext_q50_partial"
    write_fixture(pd, ext_items, pf12, g12, p_prefix=0.9)
    lines = (pd / "episodes.jsonl").read_text().splitlines()
    (pd / "episodes.jsonl").write_text("\n".join(lines[: len(lines) // 2]) + "\n")
    r = run_analyze(NEW, base_fx, base_fx / "out_ext_partial", "--extension", str(pd))
    r2 = run_analyze(NEW, base_fx, base_fx / "out_ext_partial", "--extension", str(pd), "--partial")
    md = (base_fx / "out_ext_partial/c10_analysis.md").read_text() if r2.returncode == 0 else ""
    check("partial extension: refused without --partial (exit 2); with it every m = 12 heading labelled 'PARTIAL extension'",
          r.returncode == 2 and "extension" in r.stderr and r2.returncode == 0 and
          all("PARTIAL extension q = 0.5" in l for l in md.splitlines() if "m = 12" in l and l.startswith("#")))
    # --- c10_regress: merged shares, unchanged m = 4
    import c10_regress as RG
    RG.C10, RG.EXT = base_fx, ed
    nf, nn, _ = RG.real_targets(0.5, False)
    e = RG.extension_targets(0.5, False, nf, nn)
    ok = e is not None and all(e[1].get(k, 0) == len(v) and e[0].get(k, 0) == sum(v) for k, v in c4.items())
    check("c10_regress.extension_targets: merged m = 12 counts per base == independent counts", ok)
    RG.EXT = DRB / "does_not_exist"
    check("c10_regress.extension_targets: no extension directory -> None", RG.extension_targets(0.5, False, nf, nn) is None)
    save("drb")


def t_drb_regress():
    """c10_regress.py old (42329d2) vs new on the fixture without extension (q .50 only), and new with the q .50
    extension fixture: m = 4 results identical, m12 block and tie-break present. Outputs in a directory named out
    (real recorded labels and STAC-Single enter these runs: nothing of them is printed)."""
    d, ed = DRB / "fx_extend_both", DRB / "fx_ext_q50"
    py = str(RUN / "env/bin/python")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    wrap = DRB / "run_old_regress.py"
    wrap.write_text(f"""import sys
sys.path.insert(0, "{RUN}/scripts"); sys.path.insert(0, "{RUN}/src")
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("old_regress", "{RUN}/scratch/c10/tests/old/c10_regress_42329d2.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.C10 = Path("{d}")
sys.argv = ["x", "--qs", "0.5", "--out", "{d}/rg_old"]
m.main()
""")
    t0 = time.time()
    r0 = subprocess.run(["nice", "-n", "15", py, "-B", str(wrap)], capture_output=True, text=True, env=env, cwd=RUN)
    r1 = subprocess.run(["nice", "-n", "15", py, "-B", str(RUN / "scripts/c10_regress.py"), "--campaign", str(d), "--no-extension",
                         "--qs", "0.5", "--out", str(d / "rg_new")], capture_output=True, text=True, env=env, cwd=RUN)
    r2 = subprocess.run(["nice", "-n", "15", py, "-B", str(RUN / "scripts/c10_regress.py"), "--campaign", str(d), "--extension", str(ed),
                         "--qs", "0.5", "--out", str(d / "rg_ext")], capture_output=True, text=True, env=env, cwd=RUN)
    check("three regression runs exit 0", r0.returncode == r1.returncode == r2.returncode == 0, wall_s=round(time.time() - t0),
          errs=[x.stderr[-300:] for x in (r0, r1, r2) if x.returncode])
    o, n, x = (json.load(open(d / k / "c10_q53.json")) for k in ("rg_old", "rg_new", "rg_ext"))
    d1 = subset(o["results"], n["results"])
    d2 = subset(o["results"], x["results"])
    check("c10_regress m = 4 results: old (42329d2) == new without extension == new with extension; Q53 block identical",
          d1 is None and d2 is None and subset(o["q53"], n["q53"]) is None and subset(o["q53"], x["q53"]) is None, d1=d1, d2=d2)
    m = x["results"]["0.5"].get("m12", {})
    check("with the extension: m12 block (rows, pairs, DR-B3 tie-break with value / task CI / met) at q .50",
          bool(m) and m.get("pairs", {}).get("n_pairs", 0) > 0 and set(m.get("dr_b3_tiebreak") or {}) >= {"value", "task_ci", "met"}
          and "m12" not in n["results"]["0.5"])
    save("drb_regress")


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "replay_one":
        replay_one(sys.argv[2:])
    else:
        assert os.environ.get("CUDA_VISIBLE_DEVICES") == "", 'run with CUDA_VISIBLE_DEVICES=""'
        TMP.mkdir(parents=True, exist_ok=True)
        dict(plan=t_plan, prefix=t_prefix, seeds=t_seeds, replay=t_replay, check=t_check, queue=t_queue,
             worker=t_worker, loader=t_loader, launch=t_launch, analyze=t_analyze, features=t_features,
             q53=t_q53, m12=t_m12, q53_recheck=t_q53_recheck, m12_launch=t_m12_launch,
             drb=t_drb, drb_regress=t_drb_regress)[what]()
