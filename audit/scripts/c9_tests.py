"""[exp-C9P] Renderer-free / policy-free tests of the campaign-9 pieces. CPU only (CUDA_VISIBLE_DEVICES="").

  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python scripts/c9_tests.py inject   [--n 3]    state injection
  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python scripts/c9_tests.py plan                 plan / LOCK / scenes
  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python scripts/c9_tests.py queue                claim / retry logic
  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python scripts/c9_tests.py schema               dummy record
  source env.sh;         CUDA_VISIBLE_DEVICES="" python scripts/c9_tests.py loader               existing loader on it
  source env_rollout.sh; python scripts/c9_tests.py worker                                       STOP / LOCK / guard paths
Each prints PASS / FAIL lines and writes results/method_own/c9_tests_<name>.json.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
C9 = RUN / "data/smolvla_nominal/campaign9"
OUT = RUN / "results/method_own"
TMP = RUN / "scratch/c9/tests"
RESULTS = []


def check(name, ok, **kw):
    RESULTS.append(dict(test=name, ok=bool(ok), **kw))
    print(("PASS " if ok else "FAIL ") + name + (" " + json.dumps(kw, default=str) if kw else ""), flush=True)


def save(name):
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(dict(created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), tests=RESULTS,
                   all_ok=all(r["ok"] for r in RESULTS)), open(OUT / f"c9_tests_{name}.json", "w"), indent=1, default=str)
    print(f"{sum(r['ok'] for r in RESULTS)}/{len(RESULTS)} passed -> {OUT / f'c9_tests_{name}.json'}")


# ------------------------------------------------------------------ state injection
def t_inject(n):
    from aprollout import c9_simenv as E
    E.enable_nogl()
    import numpy as np
    from aprollout import c9_scene as C
    from aprollout import c9_rollout as CR
    from aprollout import nominal_specs as NS
    from aprollout import rollout_nominal as RN
    from vlafd import rollout as R
    EnvRec, _ = CR.make_classes()
    for sp in NS.nominal_specs("libero_10"):
        name = sp["task_name"]
        st = np.load(C9 / "scenes" / f"{name}.npy")
        mz = np.load(C9 / "scenes" / f"{name}_meta.npz")
        fxn = [str(x) for x in mz["fixture_names"]]
        env = E.make_env(sp["bddl"], initialization_noise=None)  # worker-like env (no robot init noise)
        env.seed(0); env.reset()
        envr = EnvRec(env)
        tr = R.SceneTracker(envr)
        bids = [tr.obj_bid.get(o, 0) for o in tr.objects]
        rows = [0, 500, 600][:n] + list(range(1, max(0, n - 3) + 1))
        worst = dict(state=0.0, fix=0.0, body=0.0, settle_ab=0.0, drawn_vs_scene=0.0)
        for r in rows:
            fx = dict(fx_names=fxn, fx_pos=mz["fixture_pos"][r], fx_quat=mz["fixture_quat"][r])
            out = []
            for rs, extra in [(11, 0), (987654, 3)]:  # two reset seeds and two env histories
                for _ in range(extra):
                    env.reset()
                envr.begin(rs, bids); envr.scene = fx
                envr.reset()
                envr.set_init_state(st[r])
                ep = envr.ep
                worst["state"] = max(worst["state"], float(np.abs(ep["state_after_init"] - st[r]).max()))
                if fxn:
                    worst["fix"] = max(worst["fix"], float(np.abs(ep["after_reset"]["fixture_pos"] - fx["fx_pos"]).max()),
                                       float(np.abs(ep["after_reset"]["fixture_quat"] - fx["fx_quat"]).max()))
                    worst["drawn_vs_scene"] = max(worst["drawn_vs_scene"],
                                                  float(np.abs(envr.c9["fixture_pos_reset_drawn"] - fx["fx_pos"]).max()))
                worst["body"] = max(worst["body"], float(np.abs(ep["after_reset"]["model_body_pos"] - mz["model_body_pos"][r]).max()),
                                    float(np.abs(ep["after_reset"]["model_body_quat"] - mz["model_body_quat"][r]).max()))
                for _ in range(RN.SETTLE):
                    envr.step(C.DUMMY)
                out.append(np.array(env.get_sim_state(), np.float64))
                assert "obj_xpos_t0" in envr.c9
            worst["settle_ab"] = max(worst["settle_ab"], float(np.abs(out[0] - out[1]).max()))
        envr.scene = None
        env.close()
        check(f"inject {name[:40]}: state after set_init_state == scene row; fixtures and every model body pose == "
              f"sampler's; state after the 10 settle steps identical for two reset seeds / env histories",
              worst["state"] == 0 and worst["fix"] == 0 and worst["body"] == 0 and worst["settle_ab"] == 0,
              rows=rows, max_abs=worst, gl_libs=E.gl_libs_loaded())
    save("inject")


# ------------------------------------------------------------------ plan / LOCK / scenes
def t_plan():
    import numpy as np
    from collections import Counter
    from aprollout import c9_rollout as CR
    from aprollout import c9_scene as C
    plan = [json.loads(l) for l in open(C9 / "plan.jsonl") if l.strip()]
    units = [json.loads(l) for l in open(C9 / "units.jsonl") if l.strip()]
    lock = json.load(open(C9 / "LOCK.json"))
    cnt = Counter((p["scene_split"], p["seed"]) for p in plan)
    check("plan counts: train seed 0 = 5000, test seed 0 = 1000, test seed 1 = 1000, total 7000",
          cnt == Counter({("train", 0): 5000, ("test", 0): 1000, ("test", 1): 1000}) and len(plan) == 7000, counts=dict((f"{k[0]}|{k[1]}", v) for k, v in cnt.items()))
    per_task = Counter((p["task_name"], p["scene_split"]) for p in plan)
    check("per task: 500 train episodes, 200 test episodes (100 scenes x 2 seeds)",
          all(v == (500 if s == "train" else 200) for (t, s), v in per_task.items()) and len(per_task) == 20)
    check("keys unique", len({p["key"] for p in plan}) == len(plan))
    check("plan idx = position", [p["idx"] for p in plan] == list(range(len(plan))))
    ok_u = all(len(u["keys"]) == 10 and len({(plan_by[k]["task"], plan_by[k]["seed"], plan_by[k]["scene_split"]) for k in u["keys"]}) == 1
               for plan_by in [{p["key"]: p for p in plan}] for u in units)
    check("units: 700 units of 10 episodes of one task / seed / split; every key in exactly one unit",
          ok_u and len(units) == 700 and sorted(k for u in units for k in u["keys"]) == sorted(p["key"] for p in plan))
    tk = [p["key"] for p in plan if p["scene_split"] == "test"]
    check("LOCK test_keys == the plan's test keys (2000)", sorted(tk) == sorted(lock["test_keys"]) and len(tk) == 2000)
    try:
        CR.verify_lock(C9)
        check("LOCK sha256 (plan, units, 10 states + 10 meta files) match", True, n_files=len(lock["sha256"]))
    except SystemExit as e:
        check("LOCK sha256 match", False, err=str(e))
    # seeds and scenes
    allseeds = Counter()
    min_test_train, min_train_train, min_test_test, bad_rows = [], [], [], 0
    for name in sorted({p["task_name"] for p in plan}):
        mz = np.load(C9 / "scenes" / f"{name}_meta.npz")
        st = np.load(C9 / "scenes" / f"{name}.npy")
        for s, i, sd in zip(mz["split"], mz["index"], mz["seed"]):
            allseeds[int(sd)] += 1
            if C.scene_seed(name, str(s), int(i)) != int(sd):
                bad_rows += 1
        for p in plan:
            if p["task_name"] == name:
                r = p["scene_row"]
                if not (str(mz["split"][r]) == p["scene_split"] and int(mz["index"][r]) == p["scene_index"]
                        and int(mz["seed"][r]) == p["scene_seed"]):
                    bad_rows += 1
        lay = json.loads(str(mz["layout_json"]))
        from aprollout import c9_scene as C2  # noqa
        # object pose vectors from the states: free-joint qpos xyz + quat of every movable object
        diag = np.load(C9 / "scene_diag" / f"{name}.npz")
        X = np.concatenate([diag["diag_xyz"].reshape(len(st), -1), diag["diag_quat"].reshape(len(st), -1)], 1)
        tr, te = X[mz["split"] == "train"], X[mz["split"] == "test"]
        d = np.sqrt(((te[:, None, :] - tr[None, :, :]) ** 2).sum(-1))
        min_test_train.append(float(d.min()))
        dtt = np.sqrt(((tr[:, None, :] - tr[None, :, :]) ** 2).sum(-1)); np.fill_diagonal(dtt, np.inf)
        min_train_train.append(float(dtt.min()))
        dee = np.sqrt(((te[:, None, :] - te[None, :, :]) ** 2).sum(-1)); np.fill_diagonal(dee, np.inf)
        min_test_test.append(float(dee.min()))
        assert len(lay["objects"]) == diag["diag_xyz"].shape[1]
    check("scene seeds pairwise distinct over all 11,000 scenes (train / test / reserve, all tasks)",
          max(allseeds.values()) == 1 and sum(allseeds.values()) == 11000, n=sum(allseeds.values()))
    check("plan rows / seeds consistent with the scene meta files", bad_rows == 0, bad=bad_rows)
    check("test scenes distinct from every training scene (min pose distance > 0, per task)",
          min(min_test_train) > 0, min_per_task_m=min_test_train)
    check("no duplicate scene within train / within test", min(min_train_train) > 0 and min(min_test_test) > 0,
          train_min=min(min_train_train), test_min=min(min_test_test))
    check("STOP file present in the campaign directory", (C9 / "STOP").exists())
    save("plan")


# ------------------------------------------------------------------ queue
def t_queue():
    from aprollout import rollout_nominal as RN
    from aprollout.retry_queue import RetryQueue, MAX_ATTEMPTS
    camp = TMP / "queue_camp"
    shutil.rmtree(camp, ignore_errors=True); camp.mkdir(parents=True)
    units = [json.loads(l) for l in open(C9 / "units.jsonl") if l.strip()][:6] + \
            [json.loads(l) for l in open(C9 / "units.jsonl") if l.strip()][500:502]
    keys = {k for u in units for k in u["keys"]}
    plan = [p for p in (json.loads(l) for l in open(C9 / "plan.jsonl") if l.strip()) if p["key"] in keys]
    for i, u in enumerate(units):
        u["unit"] = i
    for p in plan:
        p["unit"] = next(i for i, u in enumerate(units) if p["key"] in u["keys"])
    (camp / "plan.jsonl").write_text("".join(json.dumps(p) + "\n" for p in plan))
    (camp / "units.jsonl").write_text("".join(json.dumps(u) + "\n" for u in units))
    crash_once = {plan[3]["key"]}; crash_always = {plan[17]["key"]}
    L = "testlaunch1"
    ws = [RetryQueue(camp, f"w{i}", L) for i in range(3)]
    runs, claimed_units = [], []
    active = list(ws)
    nerr = {}
    while active:
        for q in list(active):
            u, todo = q.next_unit()
            if u is None:
                active.remove(q); continue
            if not u.get("retry"):
                claimed_units.append((q.worker, u["unit"]))
            for k in todo:
                q.start(k)
                bad = k in crash_always or (k in crash_once and nerr.get(k, 0) == 0)
                if bad:
                    nerr[k] = nerr.get(k, 0) + 1
                q.finish(dict(**q.items[k], worker=q.worker, launch=L, error="Traceback: simulated" if bad else None,
                              success=None if bad else True))
                runs.append(k)
    recs = RN.read_jsonl(camp / "episodes.jsonl")
    from collections import Counter
    c = Counter(r["key"] for r in recs)
    check("queue: every unit claimed by exactly one worker in the main pass",
          sorted(u for _, u in claimed_units) == list(range(len(units))))
    check("queue: every key run once, except the crashed ones",
          all(c[k] == 1 for k in keys - crash_once - crash_always) and c[next(iter(crash_once))] == 2
          and c[next(iter(crash_always))] == MAX_ATTEMPTS, crash_once=c[next(iter(crash_once))],
          crash_always=c[next(iter(crash_always))], max_attempts=MAX_ATTEMPTS)
    r = subprocess.run([sys.executable, str(RUN / "scripts/t7_campaign_done.py"), str(camp)], capture_output=True, text=True)
    check("t7_campaign_done.py: complete (crash-exhausted key counted as exhausted)", r.returncode == 0, out=r.stdout.strip())
    # resume with a new launch: nothing re-run
    q = RetryQueue(camp, "w0", "testlaunch2")
    u, todo = q.next_unit()
    check("resume (new launch id): nothing left to run", u is None)
    # orphan: a start without a finish in launch 3 is recorded as crashed by recover_orphans
    # (a key that is already finished is never an orphan, by design: use a not-yet-run key)
    newit = dict(plan[0], key=plan[0]["key"] + "_orphantest", idx=len(plan))
    with open(camp / "plan.jsonl", "a") as fh:
        fh.write(json.dumps(newit) + "\n")
    q3 = RetryQueue(camp, "w9", "testlaunch3")
    extra = dict(type="start", key=newit["key"], worker="w9", launch="testlaunch3", pid=1, t=time.time())
    RN.append_jsonl(camp / "claims.jsonl", extra)
    n0 = len(RN.read_jsonl(camp / "episodes.jsonl"))
    q3.recover_orphans()
    n1 = RN.read_jsonl(camp / "episodes.jsonl")
    check("orphaned start recorded as crashed (process_died)", len(n1) == n0 + 1 and n1[-1]["crash_kind"] == "process_died")
    save("queue")


# ------------------------------------------------------------------ schema of a dummy record
def dummy_record():
    """a campaign-9 record built from a real campaign-1 GPU-1 LIBERO-10 episode (KITCHEN_SCENE3, seed 0, init 0) as
    the 'rollout_nominal.run_one output', real first frames of the same scene from campaign 4 (delta 0), passed
    through c9_rollout.augment_record. Only used for schema / size tests; not data."""
    import numpy as np
    from aprollout import c9_rollout as CR
    src = RUN / "data/smolvla_nominal/campaign1_gpu1/episodes/libero_10/nom_long__KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it__seed0__init0.npz"
    c4 = RUN / "data/smolvla_nominal/campaign4_gpu1/episodes/libero_10/nom_long__KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it__seed0__init0__pert0um.npz"
    plan = [json.loads(l) for l in open(C9 / "plan.jsonl") if l.strip()]
    it = next(p for p in plan if p["task_name"].startswith("KITCHEN_SCENE3") and p["scene_split"] == "train")
    d = TMP / "dummy_camp" / "episodes" / "libero_10"
    shutil.rmtree(TMP / "dummy_camp", ignore_errors=True); d.mkdir(parents=True)
    out = d / src.name.replace("__init0", f"__init{it['init']}")
    shutil.copy(src, out)
    with np.load(out) as z:
        meta = json.loads(str(z["meta_json"])); meta["key"] = it["key"]
        arrs = {k: z[k] for k in z.files}; arrs["meta_json"] = np.array(json.dumps(meta))
        row = np.array(z["sim_state_after_init"], np.float64)
        fx = dict(fx_names=[str(x) for x in z["fixture_names"]], fx_pos=np.array(z["fixture_pos"]), fx_quat=np.array(z["fixture_quat"]))
        c9 = dict(obj_xpos_t0=np.array(z["obj_pos_f32"][0], np.float64), obj_xquat_t0=np.array(z["obj_quat"][0], np.float64),
                  fixture_pos_reset_drawn=np.array(z["fixture_pos"]), fixture_quat_reset_drawn=np.array(z["fixture_quat"]))
    np.savez_compressed(out, **arrs)
    with np.load(c4) as z:
        img, wrist = np.array(z["first_img_agentview"]), np.array(z["first_img_wrist"])
    info = CR.augment_record(out, it, row, fx, c9, img, wrist, dict(host="test", note="dummy record"))
    return src, out, it, info


def t_schema():
    import numpy as np
    src, out, it, info = dummy_record()
    with np.load(src) as a, np.load(out) as b:
        ka, kb = set(a.files), set(b.files)
        same = all(a[k].dtype == b[k].dtype and a[k].ndim == b[k].ndim for k in ka if k != "meta_json")
        ma, mb = json.loads(str(a["meta_json"])), json.loads(str(b["meta_json"]))
        extra = sorted(kb - ka)
        check("schema: every campaign-1 array present with the same dtype / ndim", ka <= kb and same, extra=extra)
        check("schema: every campaign-1 meta_json key present", set(ma) <= set(mb), extra_meta=sorted(set(mb) - set(ma)))
        check("schema: first frames uint8 (256, 256, 3) x 2; t0 state float64 == sim_state_settled",
              b["first_img_agentview"].dtype == np.uint8 and b["first_img_agentview"].shape == (256, 256, 3)
              and b["first_img_wrist"].shape == (256, 256, 3)
              and np.array_equal(b["c9_sim_state_t0"], np.asarray(b["sim_state_settled"], np.float64)))
        sz_a, sz_b = src.stat().st_size, out.stat().st_size
        # frames alone, compressed as in the npz
        import io
        buf = io.BytesIO(); np.savez_compressed(buf, a=b["first_img_agentview"], w=b["first_img_wrist"])
        check("size of the dummy record measured", True, src_bytes=sz_a, c9_bytes=sz_b, added_bytes=sz_b - sz_a,
              frames_only_compressed_bytes=len(buf.getvalue()), T=int(len(b["action"])))
    save("schema")


def t_loader():
    """run the episode reader of scripts/rep_dataset.py (one()) on the dummy record (analysis env)."""
    import numpy as np
    sys.path.insert(0, str(RUN / "scripts"))
    import rep_dataset as RD
    import rep_common as RC
    out = TMP / "dummy_camp" / "episodes" / "libero_10"
    f = sorted(out.glob("*.npz"))[0]
    with np.load(f) as z:
        meta = json.loads(str(z["meta_json"]))
    RC.CAMP["c9dummy"] = TMP / "dummy_camp"
    RC.CACHE = TMP / "loader_cache"
    rec = dict(key=meta["key"], file=f"episodes/libero_10/{f.name}", task=meta["task"], seed=meta["seed"], init=meta["init"])
    k, err = RD.one(("c9dummy", rec))
    check("existing loader scripts/rep_dataset.py:one() reads the dummy campaign-9 record", err is None, err=err)
    save("loader")


# ------------------------------------------------------------------ worker STOP / LOCK / guard paths
def t_worker():
    env = dict(os.environ)
    py = str(RUN / "env_rollout/bin/python")
    base = [py, "-m", "aprollout.c9_rollout", "worker", "--worker", "wtest", "--launch", "c9test"]
    # 1) STOP present in campaign 9 -> exit 0 before anything (even with CUDA_VISIBLE_DEVICES=1 nothing is loaded)
    e1 = dict(env, CUDA_VISIBLE_DEVICES="1", MUJOCO_EGL_DEVICE_ID="1", PYTHONPATH=str(RUN / "src"))
    t = time.time()
    r = subprocess.run(base + ["--campaign", str(C9)], capture_output=True, text=True, env=e1, cwd=RUN)
    check("worker: STOP file -> exit 0 before loading anything", r.returncode == 0 and "STOP file found -> exiting before" in r.stdout,
          rc=r.returncode, out=r.stdout.strip()[-200:], wall_s=round(time.time() - t, 2))
    # 2) temp campaign (smoke plan copy, no STOP) with CUDA_VISIBLE_DEVICES="" -> LOCK ok, gpu guard refuses (97)
    camp = TMP / "worker_camp"
    shutil.rmtree(camp, ignore_errors=True); camp.mkdir(parents=True)
    r0 = subprocess.run([py, "-m", "aprollout.c9_rollout", "plan", "--campaign", str(camp), "--preset", "smoke_c9"],
                        capture_output=True, text=True, env=dict(env, CUDA_VISIBLE_DEVICES="", PYTHONPATH=str(RUN / "src")), cwd=RUN)
    e2 = dict(env, CUDA_VISIBLE_DEVICES="", PYTHONPATH=str(RUN / "src"), C9_TEST_STOP_AFTER_GUARD="1")
    e2.pop("MUJOCO_EGL_DEVICE_ID", None)
    r = subprocess.run(base + ["--campaign", str(camp)], capture_output=True, text=True, env=e2, cwd=RUN)
    check("worker: CUDA_VISIBLE_DEVICES='' -> gpuguard refuses (exit 97) before the policy",
          r0.returncode == 0 and r.returncode == 97 and "REFUSED" in r.stderr, rc=r.returncode, err=r.stderr.strip()[-200:])
    # 3) LOCK mismatch: tamper the copied scene reference -> refuse (SystemExit message)
    plan = [json.loads(l) for l in open(camp / "plan.jsonl") if l.strip()]
    fake = TMP / "fake_states.npy"
    import numpy as np
    np.save(fake, np.zeros((1100, 3)))
    plan[0]["states_file"] = str(fake.relative_to(RUN))
    (camp / "plan.jsonl").write_text("".join(json.dumps(p) + "\n" for p in plan))
    r = subprocess.run(base + ["--campaign", str(camp)], capture_output=True, text=True, env=e2, cwd=RUN)
    check("worker: states file not in LOCK.json -> refused before the guard",
          r.returncode != 0 and "REFUSED: sha256 differs" in (r.stderr + r.stdout), rc=r.returncode,
          err=(r.stderr + r.stdout).strip()[-200:])
    save("worker")


if __name__ == "__main__":
    cmd = sys.argv[1]
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3
    {"inject": lambda: t_inject(n), "plan": t_plan, "queue": t_queue, "schema": t_schema, "loader": t_loader,
     "worker": t_worker}[cmd]()
