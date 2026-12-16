"""X3-prep (EXPLORATORY, addendum C): checks of the pi0.5 images, features, time order and pairs. No monitor is trained
or scored here, and no outcome enters any check except the label counts and the pair construction.

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py frames-vs-probe   # images vs inventory pilot
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py frames-check      # every frame file
  export CUDA_VISIBLE_DEVICES=<i>                                                               # from gpu_status.sh
  $COMP_PY -B complementarity/scripts/p5_selftest.py feats-recompute                            # 20 random episodes
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py timeorder         # >= 30 episodes
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_selftest.py pairs             # PairSets, bootstrap
Outputs: $COMP_WORK/out/08_second_policy/<name>.json (and .csv).

frames-vs-probe  the 20 episodes of the inventory replay pilot were rendered during the inventory on the rollout host
                 (server B, GPU 1, RTX 3090) into $COMP_WORK/pi05_probe/frames, and 197 of their 199 checked calls gave
                 the recorded pi0.5 embedding bit for bit. The full render may run on another GPU model; this compares
                 its images of the same 20 episodes with the probe images, pixel by pixel (phase-1 render-noise bound:
                 at most 2 grey levels).
frames-check     every frame file: key, n = min(n_calls, 50), call_idx, call_t = 5 i, shapes, no black image; manifest.
feats-recompute  re-encodes the images of 20 random episodes (default_rng(20261216)) with the same encoder and compares
                 with the stored features (max abs difference, bit-identical count).
timeorder        addendum B1 for pi0.5 on 40 random episodes (default_rng(20261216)): call_t every 5 steps; the first
                 k = min(5, T - 5 t) steps of A_t equal the recorded actions; the rest of A_t is the plan as issued (not
                 the actions executed later); P_t equals the observation of env.step(action[5 t - 1]); P_t is not the
                 state after the call's first action; frames / features carry the episode's call_t; cached A, P equal
                 the raw files (after the data set is built).
pairs            comp.pairs.PairSet objects of pi0.5 at c' = 26, 50, 25, 49 (comp.p5_data.build_pairs): counts per task,
                 scene and fold against the inventory; gi in comp.pairs.cells(); the phase-1 bootstrap runs on them
                 (checked with SYNTHETIC per-pair values only: constant 0.5 and fixed random numbers); the phase-2
                 pairing table (comp.pairing.build_pair_table on comp.p5_data.episode_frame()) gives the same
                 within-scene pairs and the cross-scene / same-task counts.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comp import p5_data as PD  # noqa: E402

WORK = Path(os.environ["COMP_WORK"])
OUT = WORK / "out/08_second_policy"
PROBE = WORK / "pi05_probe/frames"
SAMPLE_SEED = 20261216


def dump(name: str, res: dict):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


# ----------------------------------------------------------------------------------------------------------------
def cmd_frames_vs_probe(a):
    rows = []
    for p in sorted(PROBE.glob("*.npz")):
        if ".tmp" in p.name:
            continue
        q = PD.frames_dir() / p.name
        if not q.exists():
            rows.append(dict(stem=p.stem, present=False))
            continue
        with np.load(p) as x, np.load(q) as y:
            r = dict(stem=p.stem, present=True, n_probe=len(x["call_idx"]), n_full=len(y["call_idx"]),
                     call_t_equal=bool(np.array_equal(x["call_t"], y["call_t"])))
            for cam in ("agent", "wrist"):
                d = np.abs(x[cam].astype(np.int16) - y[cam].astype(np.int16))
                r[f"{cam}_maxdiff"] = int(d.max())
                r[f"{cam}_pixels_diff"] = int((d.max(-1) > 0).sum())
                r[f"{cam}_calls_diff"] = int((d.reshape(len(d), -1).max(1) > 0).sum())
                r[f"{cam}_bitidentical"] = bool(d.max() == 0)
            r["pixels_per_cam"] = int(np.prod(x["agent"].shape[:3]))
        rows.append(r)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / f"frames_vs_probe{a.tag}.csv", index=False)
    pr = df[df.present]
    res = dict(n_probe_episodes=len(df), n_compared=len(pr),
               n_calls_compared=int(pr.n_probe.sum()) if len(pr) else 0,
               all_call_t_equal=bool(pr.call_t_equal.all()) if len(pr) else None,
               episodes_bitidentical_both=int((pr.agent_bitidentical & pr.wrist_bitidentical).sum()) if len(pr) else 0,
               agent_maxdiff=int(pr.agent_maxdiff.max()) if len(pr) else None,
               wrist_maxdiff=int(pr.wrist_maxdiff.max()) if len(pr) else None,
               calls_with_any_diff=int((pr.agent_calls_diff + pr.wrist_calls_diff).sum()) if len(pr) else None,
               pixels_diff_total=int((pr.agent_pixels_diff + pr.wrist_pixels_diff).sum()) if len(pr) else None,
               pixels_total=int(2 * pr.pixels_per_cam.sum()) if len(pr) else None,
               render_noise_bound=2,
               note="probe = inventory render on server B GPU 1 (the rollout host and GPU); full = scripts/p5_render.py")
    res["within_render_noise"] = bool(len(pr) == len(df) and res["agent_maxdiff"] <= 2 and res["wrist_maxdiff"] <= 2)
    dump(f"frames_vs_probe{a.tag}", res)


# ----------------------------------------------------------------------------------------------------------------
def cmd_frames_check(a):
    e = PD.episodes()
    man = {m["key"]: m for m in PD.read_jsonl(PD.frames_dir() / "manifest.jsonl") if m.get("status") == "done"}
    bad, n_calls, nbytes = [], 0, 0
    for r in e.itertuples():
        p = PD.frames_dir() / f"{r.stem}.npz"
        if not p.exists():
            bad.append((r.key, "missing"))
            continue
        n = min(r.n_calls, PD.T_MAX)
        with np.load(p, allow_pickle=False) as z:
            ok = (str(z["key"]) == r.key and z["agent"].shape == (n, 256, 256, 3) and z["wrist"].shape == (n, 256, 256, 3)
                  and z["agent"].dtype == np.uint8 and np.array_equal(z["call_idx"], np.arange(n))
                  and np.array_equal(z["call_t"], np.arange(n) * PD.REPLAN)
                  and (z["agent"].reshape(n, -1).max(1) > 0).all() and (z["wrist"].reshape(n, -1).max(1) > 0).all())
        if not ok:
            bad.append((r.key, "content"))
        if r.key not in man:
            bad.append((r.key, "no manifest line"))
        n_calls += n
        nbytes += p.stat().st_size
    m = [man[k] for k in e.key if k in man and not man[k].get("recovered")]
    res = dict(n_episodes=len(e), n_bad=len(bad), bad=bad[:30], calls=n_calls,
               calls_expected=int(np.minimum(e.n_calls, PD.T_MAX).sum()), images=2 * n_calls, frames_bytes=nbytes,
               manifest_episodes=len(m),
               settle_err_max=max(x["settle_err"] for x in m) if m else None,
               n_anchored_total=sum(x["n_anchored"] for x in m) if m else None,
               track_qpos_err_max=max(x["track_qpos_err_max"] for x in m) if m else None,
               pos_err_max=max(x["pos_err_max"] for x in m) if m else None,
               grip_err_max=max(x["grip_err_max"] for x in m) if m else None,
               rot_err_max=max(x["rot_err_max"] for x in m) if m else None,
               sample_substeps=sorted({s for x in m for s in x["sample_substeps"]}) if m else None,
               errors_jsonl_lines=len(PD.read_jsonl(PD.frames_dir() / "errors.jsonl")))
    res["pass"] = bool(not bad and res["calls"] == res["calls_expected"])
    dump("frames_check", res)


# ----------------------------------------------------------------------------------------------------------------
def cmd_feats_recompute(a):
    import torch
    from comp.vision import load_encoder

    assert os.environ.get("CUDA_VISIBLE_DEVICES"), "set CUDA_VISIBLE_DEVICES (tools/gpu_status.sh)"
    e = PD.episodes()
    rng = np.random.default_rng(SAMPLE_SEED)
    idx = np.sort(rng.choice(len(e), size=a.n, replace=False))
    enc = load_encoder(PD.FEAT_TAG)
    gpu = torch.cuda.get_device_name(0)
    rows = []
    for i in idx:
        r = e.iloc[i]
        with np.load(PD.frames_dir() / f"{r.stem}.npz") as fr, np.load(PD.feats_dir() / f"{r.stem}.npz") as ft:
            row = dict(key=r.key, n=len(fr["call_idx"]), call_t_equal=bool(np.array_equal(fr["call_t"], ft["call_t"])),
                       encoder=str(ft["encoder"]))
            for cam in ("agent", "wrist"):
                cls, pm = enc.encode(fr[cam], batch_size=128)
                for part, new in (("cls", cls), ("pm", pm)):
                    old = ft[f"{cam}_{part}"].astype(np.float32)
                    new16 = new.astype(np.float16).astype(np.float32)
                    row[f"{cam}_{part}_maxdiff_f16"] = float(np.abs(old - new16).max())
                    row[f"{cam}_{part}_bitidentical_f16"] = bool(np.array_equal(old, new16))
                    row[f"{cam}_{part}_maxdiff_vs_f32"] = float(np.abs(old - new).max())
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "feats_recompute.csv", index=False)
    md = [c for c in df.columns if c.endswith("_maxdiff_f16")]
    bi = [c for c in df.columns if c.endswith("_bitidentical_f16")]
    res = dict(n_episodes=len(df), calls=int(df.n.sum()), gpu=gpu.replace("NVIDIA ", "").replace("GeForce ", ""),
               sample_seed=SAMPLE_SEED, maxdiff_f16=float(df[md].max().max()),
               maxdiff_vs_float32=float(df[[c for c in df.columns if c.endswith("_vs_f32")]].max().max()),
               episodes_all_parts_bitidentical=int(df[bi].all(axis=1).sum()), call_t_equal=bool(df.call_t_equal.all()),
               encoders=sorted(set(df.encoder)))
    dump("feats_recompute", res)


# ----------------------------------------------------------------------------------------------------------------
def cmd_timeorder(a):
    e = PD.episodes()
    rng = np.random.default_rng(SAMPLE_SEED)
    idx = np.sort(rng.choice(len(e), size=a.n, replace=False))
    have_ds = PD.dataset_path().exists()
    ds = np.load(PD.dataset_path(), allow_pickle=False) if have_ds else None
    dkey = {k: i for i, k in enumerate(ds["keys"])} if have_ds else {}
    rows, plan_rows = [], []
    for i in idx:
        r = e.iloc[i]
        with np.load(r.path, allow_pickle=False) as z:
            ct, ch, act, cs = z["call_t"], z["chunks_env"], z["action"], z["call_state"]
            eef, grip, quat = z["eef"], z["grip"], z["eef_quat"]
            meta = json.loads(str(z["meta_json"]))
        n, T = len(ct), len(act)
        row = dict(key=r.key, n_calls=n, T=T, call_t_every5=bool(np.array_equal(ct, np.arange(n) * 5)),
                   replan=int(meta.get("replan", -1)), executed_k=[])
        exe = 0.0
        ks = []
        for t in range(n):
            lo = int(ct[t])
            hi = int(ct[t + 1]) if t + 1 < n else T
            k = hi - lo
            ks.append(k)
            exe = max(exe, float(np.abs(ch[t, 0, :k].astype(np.float64) - act[lo:hi]).max()))
            # the rest of the plan vs what was executed at those steps (issued by later calls)
            m = min(50, T - lo)
            if m > k:
                plan_rows.append(float(np.abs(ch[t, 0, k:m].astype(np.float64) - act[lo + k:lo + m]).max()))
        row["exec_maxdiff"] = exe
        row["k_values"] = sorted(set(ks))
        row["k_lt5_not_last"] = int(sum(1 for t, k in enumerate(ks) if k != 5 and t != n - 1))
        # P_t (t >= 1) = observation returned by env.step(action[5 t - 1])  (per-step arrays recorded after env.step)
        j = ct[1:] - 1
        row["P_pos_vs_obs_maxdiff"] = float(np.abs(cs[1:, :3] - eef[j]).max())
        row["P_grip_vs_obs_maxdiff"] = float(np.abs(cs[1:, 6:8] - grip[j]).max())
        from comp.render import quat2axisangle
        aa = np.stack([quat2axisangle(q) for q in quat[j]])
        row["P_rot_vs_obs_maxdiff"] = float(np.abs(cs[1:, 3:6] - aa).max())
        # the state after the call's first executed action (not known at the call)
        jj = ct[1:]
        jj = jj[jj < T]
        row["P_pos_vs_after_first_action_median"] = float(np.median(np.linalg.norm(cs[1:1 + len(jj), :3] - eef[jj], axis=1)))
        fp = PD.frames_dir() / f"{r.stem}.npz"
        if fp.exists():
            with np.load(fp) as f:
                row["frames_call_t_equal"] = bool(np.array_equal(f["call_t"], ct[:len(f["call_t"])]))
        fe = PD.feats_dir() / f"{r.stem}.npz"
        if fe.exists():
            with np.load(fe) as f:
                row["feats_call_t_equal"] = bool(np.array_equal(f["call_t"], ct[:len(f["call_t"])]))
        if have_ds:
            q = dkey[r.key]
            L = int(ds["L"][q])
            row["dataset_A_bitequal"] = bool(np.array_equal(ds["A"][q, :L], ch[:L, 0].reshape(L, -1))
                                             and not ds["A"][q, L:].any())
            row["dataset_P_bitequal"] = bool(np.array_equal(ds["P"][q, :L], cs[:L]) and not ds["P"][q, L:].any())
        rows.append(row)
    df = pd.DataFrame(rows)
    df.drop(columns=["executed_k"]).to_csv(OUT / "timeorder_episodes.csv", index=False)
    pr = np.array(plan_rows)
    man = {m["key"]: m for m in PD.read_jsonl(PD.frames_dir() / "manifest.jsonl") if m.get("status") == "done"}
    m = [x for x in man.values() if not x.get("recovered")]
    res = dict(
        n_episodes=len(df), n_calls=int(df.n_calls.sum()), sample_seed=SAMPLE_SEED,
        call_t_every5=int(df.call_t_every5.sum()), replan_values=sorted(set(df.replan)),
        exec_first_k_maxdiff=float(df.exec_maxdiff.max()),
        executed_steps_per_call=sorted({k for ks in df.k_values for k in ks}),
        calls_with_k_ne5_that_are_not_the_last=int(df.k_lt5_not_last.sum()),
        plan_after_k_vs_later_executed=dict(n_calls=len(pr), n_within_1e3=int((pr <= 1e-3).sum()),
                                            min_maxdiff=float(pr.min()), median_maxdiff=float(np.median(pr))),
        P_pos_vs_obs_maxdiff=float(df.P_pos_vs_obs_maxdiff.max()),
        P_grip_vs_obs_maxdiff=float(df.P_grip_vs_obs_maxdiff.max()),
        P_rot_vs_obs_maxdiff=float(df.P_rot_vs_obs_maxdiff.max()),
        P_pos_vs_after_first_action_median_m=float(df.P_pos_vs_after_first_action_median.median()),
        frames_call_t_equal=int(df.get("frames_call_t_equal", pd.Series(dtype=bool)).fillna(False).sum()),
        feats_call_t_equal=int(df.get("feats_call_t_equal", pd.Series(dtype=bool)).fillna(False).sum()),
        dataset_A_bitequal=int(df.get("dataset_A_bitequal", pd.Series(dtype=bool)).fillna(False).sum()),
        dataset_P_bitequal=int(df.get("dataset_P_bitequal", pd.Series(dtype=bool)).fillna(False).sum()),
        render_all_episodes=dict(n=len(m), pos_err_max=max((x["pos_err_max"] for x in m), default=None),
                                 grip_err_max=max((x["grip_err_max"] for x in m), default=None),
                                 rot_err_max=max((x["rot_err_max"] for x in m), default=None),
                                 n_anchored_total=sum(x["n_anchored"] for x in m),
                                 sample_substeps=sorted({s for x in m for s in x["sample_substeps"]})))
    dump("timeorder", res)


# ----------------------------------------------------------------------------------------------------------------
def cmd_pairs(a):
    from comp import pairs as CP

    e = PD.episodes()
    cl, g_task, tasks = CP.cells()
    inv = json.loads((Path(os.environ["COMP_ROOT"]) / "results/08_second_policy/inventory.json").read_text()) \
        if (Path(os.environ["COMP_ROOT"]) / "results/08_second_policy/inventory.json").exists() else None
    res = dict(n_episodes=len(e), n_fail=int(e.fail.sum()), n_success=int(e.success.sum()),
               scenes=int(e.cell_id.nunique()), episodes_per_scene=sorted(set(e.groupby("cell_id").size())),
               fold_scenes={int(k): int(v) for k, v in e.drop_duplicates("cell_id").fold.value_counts().sort_index().items()},
               fold_episodes={int(k): int(v) for k, v in e.fold.value_counts().sort_index().items()},
               cells_match_comp_pairs=bool(all(cl[g] == (t, i) for g, t, i in zip(e.cell_id, e.task, e.init))),
               pairs={}, tasks_sorted_equal_smolvla=None)
    ds_tasks = np.load(WORK / "rq3/dataset.npz", allow_pickle=False)["tasks"].astype(str).tolist()
    res["tasks_sorted_equal_smolvla"] = bool(ds_tasks == list(tasks))
    W = CP.boot_weights()
    rows, ok = [], True
    for c in PD.CUTOFFS:
        P = PD.build_pairs(c)
        exp = PD.EXPECTED_PAIRS[c]
        got = (P.n_pairs, P.n_cells, P.n_tasks)
        ok &= got == exp
        gi_ok = bool(np.all((P.gi >= 0) & (P.gi < len(cl))) and all(cl[g] == (t, i) for g, t, i in zip(P.gi, P.task, P.init)))
        kf = e.set_index("key")
        lab_ok = bool((kf.loc[list(P.f_key), "fail"] == 1).all() and (kf.loc[list(P.s_key), "fail"] == 0).all()
                      and (kf.loc[list(P.s_key), "n_calls"] >= c).all())
        same_cell = bool(np.array_equal(kf.loc[list(P.f_key), "cell_id"].to_numpy(), P.gi)
                         and np.array_equal(kf.loc[list(P.s_key), "cell_id"].to_numpy(), P.gi))
        # bootstrap mechanics on SYNTHETIC per-pair values only (no monitor score)
        st_half = CP.bootstrap(np.full(len(P), 0.5), P)
        rv = np.random.default_rng(0).random(len(P))
        st_rand = CP.bootstrap(rv, P)
        bt = CP.bootstrap_distribution(rv, P, "init")
        N_ = np.bincount(P.gi, minlength=len(cl)).astype(float)
        S_ = np.bincount(P.gi, weights=rv, minlength=len(cl))
        manual = (W["init"] @ S_) / (W["init"] @ N_)
        fold_counts = {int(f): int(sum(kf.loc[k, "fold"] == f for k in P.f_key)) for f in range(5)}
        res["pairs"][f"c{c}"] = dict(
            n_pairs=P.n_pairs, n_scenes=P.n_cells, n_tasks=P.n_tasks, expected=list(exp), match=got == exp,
            aligned_smolvla_c=PD.SMOL_OF[c], env_steps=PD.REPLAN * c, gi_valid=gi_ok, labels_and_running_ok=lab_ok,
            pair_in_one_scene=same_cell, pairs_per_fold=fold_counts,
            synthetic_constant_half=dict(point=st_half.point, ci95_init=st_half.ci[("init", 0.95)],
                                         ci95_task=st_half.ci[("task", 0.95)]),
            synthetic_random_manual_vs_library_maxdiff=float(np.nanmax(np.abs(manual - bt))),
            synthetic_random_nan_resamples=int(np.isnan(bt).sum()),
            inventory_match=(inv["pi05_pairs"][f"c{c}"]["n_pairs"] == P.n_pairs
                             and inv["pi05_pairs"][f"c{c}"]["n_scenes"] == P.n_cells) if inv else None)
        for t in range(10):
            m = np.array([tasks.index(x) == t for x in P.task]) if len(P) else np.zeros(0, bool)
            rows.append(dict(cutoff=c, task_id=t, task=tasks[t], n_pairs=int(m.sum()), n_scenes=int(len(set(P.gi[m])))))
        P.table().to_csv(OUT / f"pairs_c{c}.csv", index=False)
        # cross-scene / same-task pairs (addendum A2) with the phase-2 library on the pi0.5 episode frame
        from comp import pairing as PG
        T = PG.build_pair_table(PD.episode_frame(), c, n_scenes_total=len(cl))
        Wt = T.pairing("within")
        res["pairs"][f"c{c}"]["pairing_library"] = dict(
            within=Wt.n_pairs, cross=T.pairing("cross").n_pairs, same_task=T.pairing("same_task").n_pairs,
            within_equals_build_pairs=bool(Wt.n_pairs == P.n_pairs
                                           and np.array_equal(Wt.f_key.astype(str), P.f_key.astype(str))
                                           and np.array_equal(Wt.s_key.astype(str), P.s_key.astype(str))
                                           and np.array_equal(Wt.gf, P.gi) and np.array_equal(Wt.gs, P.gi)))
    Pc = PD.common_pairs(26, 50)
    res["common_26_50"] = dict(n_pairs=Pc.n_pairs, n_scenes=Pc.n_cells)
    res["all_match_inventory"] = bool(ok)
    pd.DataFrame(rows).to_csv(OUT / "p5_pairs_by_task.csv", index=False)
    dump("pairs_check", res)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["frames-vs-probe", "frames-check", "feats-recompute", "timeorder", "pairs"])
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--tag", default="", help="suffix of the output name (frames-vs-probe)")
    a = ap.parse_args()
    if a.n is None:
        a.n = {"feats-recompute": 20, "timeorder": 40}.get(a.cmd, 0)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    {"frames-vs-probe": cmd_frames_vs_probe, "frames-check": cmd_frames_check, "feats-recompute": cmd_feats_recompute,
     "timeorder": cmd_timeorder, "pairs": cmd_pairs}[a.cmd](a)
    print(f"done in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
