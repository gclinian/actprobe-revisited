"""[exp-E3] Feature store of the own-rollout screening harness: per episode and policy call, DEPLOYABLE signals only.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_features.py [--workers 4]

Input: data/smolvla_nominal/campaign{1,2}_valid through src/method_own/valid.py (gpu == "1" asserted per record).
Output (cache/e3/, not in git; incremental, an episode file is rebuilt when VERSION changes):
  features/c<camp>/<stem>.npz   per-episode arrays (below) + meta_json (outcome inside: read through the guarded store)
  hs/c<camp>/<stem>.npy         (n_calls, 2880) float16 hidden state per call
  features/index.json           uid -> campaign, stem, suite, task, seed, init  (no outcome)
Which recorded array each feature uses (K = n_calls, policy call k starts at step 10 k):
  chunks_env (K, 6, 50, 7) -- rows 0 executed (requested instruction, noise eps0), 1 empty instruction, 2-5 requested
      instruction with fresh noise. Via scripts/ownaudit_extra.feats (imported, the audited code):
      tce, acm, samp_var, stac_energy, stac_multi, instr_gap  (definitions in that file's docstring)
      plus here: tce_dim (K,7) per-dimension TCE; samp_var_dim (K,7) per-dimension variance over rows {0,2,3,4,5}
      (mean over the horizon); samp_var_exec (K,) the same over the 10 executed steps only; disp_pair (K,) mean
      pairwise Euclidean distance between the 5 sampled chunks of call k (flattened 350-d).
  action (T, 7) executed actions (float32; = row 0 of the chunks): exec_jerk (K,) mean over the 10 actions of call k
      of ||a_t - 2 a_{t-1} + a_{t-2}||^2 (arm dims 0-5; actions before step 0 = the first action);
      exec_jump (K,) ||a_{10k} - a_{10k-1}|| (arm dims, 0 at k = 0); grip_cmd_now (K,) mean gripper command of the
      chunk executed from call k; grip_cmd_prev (K,) mean gripper command of steps 10(k-1)..10k-1 (0 at k = 0).
  call_state (K, 8) the proprioceptive state fed to the policy at call k (eef pos 3, eef axis-angle 3, gripper qpos 2;
      = eef / grip of step 10k-1, checked): state; width = qpos0 - qpos1.
  eef (T, 3): eef_speed (K,) mean |d eef| over steps 10(k-1)..10k-1; eef_dz (K,) eef z - z at call 0.
  grip (T, 2), action[:, 6], eef: ev (K, len(EV_FEATS)) proprioceptive grasp events (src/method_own/events.py), row k
      from steps <= 10k-1 only; steps arrays s_cmd, s_width, s_eef kept for threshold sweeps.
  emb (K, 2, 4, 960) pooled prefix outputs: hs = row 0, [agent-view, wrist, language] (2880-d), = ownaudit hs_of.
None of these reads sim_state, obj_pos, obj_quat, touch*, cond, env_done or fixture data. Scene identity for the
replicate protocol (flagged privileged, never a feature): scene_md5 = md5 of sim_state_after_init[1:] rounded 1e-8
(as ownaudit_extra), scene_fixture_pos, scene_obj0 = obj_pos_f32[0].
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import ownaudit_extra as OX  # noqa: E402  (feats(); no side effects on import)
from method_own import valid as VD  # noqa: E402
from method_own import events as EVP  # noqa: E402

VERSION = 4
OUT = RUN / "cache/e3"
LIMIT_CALLS = {"libero_10": 50, "libero_spatial": 22, "libero_goal": 30, "libero_object": 28}
S_ROWS = [0, 2, 3, 4, 5]


def stem(rec):
    return Path(rec["file"]).name[:-4]


def fpath(rec):
    return OUT / "features" / f"c{rec['campaign']}" / (stem(rec) + ".npz")


def hpath(rec):
    return OUT / "hs" / f"c{rec['campaign']}" / (stem(rec) + ".npy")


def extra_chunk(Ch, action):
    C_ = Ch.astype(np.float32)
    K, B, H, D = C_.shape
    S = C_[:, S_ROWS]
    c0 = C_[:, 0]
    tce_dim = np.zeros((K, D))
    if K > 1:
        tce_dim[1:] = ((c0[:-1, 10:] - c0[1:, :H - 10]).astype(np.float64) ** 2).mean(1)
    svd = S.astype(np.float64).var(1).mean(1)                      # (K, D)
    sve = S[:, :, :10].astype(np.float64).var(1).mean((1, 2))
    X = S.reshape(K, len(S_ROWS), -1).astype(np.float64)
    iu = np.triu_indices(len(S_ROWS), 1)
    dp = np.array([np.linalg.norm(x[:, None] - x[None], axis=-1)[iu].mean() for x in X])
    a = np.asarray(action, np.float64)
    T = len(a)
    ap = np.concatenate([a[:1], a[:1], a])                         # a_{-2}, a_{-1} := a_0
    j2 = ((ap[2:, :6] - 2 * ap[1:-1, :6] + ap[:-2, :6]) ** 2).sum(1)   # (T,)
    jerk = np.array([j2[10 * k:min(T, 10 * k + 10)].mean() for k in range(K)])
    jump = np.array([0.0] + [float(np.linalg.norm(a[10 * k, :6] - a[10 * k - 1, :6])) for k in range(1, K)])
    gnow = np.array([a[10 * k:min(T, 10 * k + 10), 6].mean() for k in range(K)])
    gprev = np.array([0.0] + [a[10 * (k - 1):10 * k, 6].mean() for k in range(1, K)])
    return dict(tce_dim=tce_dim, samp_var_dim=svd, samp_var_exec=sve, disp_pair=dp, exec_jerk=jerk, exec_jump=jump,
                grip_cmd_now=gnow, grip_cmd_prev=gprev)


def one(rec):
    try:
        out, hout = fpath(rec), hpath(rec)
        if out.exists() and hout.exists():
            with np.load(out) as z:
                if int(z["version"]) == VERSION:
                    return rec["uid"], None
        with VD.load_episode(rec) as z:
            m = json.loads(str(z["meta_json"]))
            ch = np.asarray(z["chunks_env"])
            action = np.asarray(z["action"], np.float32)
            grip = np.asarray(z["grip"], np.float32)
            eef = np.asarray(z["eef"], np.float32)
            cs = np.asarray(z["call_state"], np.float32)
            emb = np.asarray(z["emb"])
            sa = np.asarray(z["sim_state_after_init"], np.float64)
            fix = np.asarray(z["fixture_pos"], np.float64)
            obj0 = np.asarray(z["obj_pos_f32"][0], np.float32)
            n_calls = len(z["call_t"])
        K, T = n_calls, len(action)
        assert K == int(rec["n_calls"]) and T == int(rec["T"]), rec["key"]
        assert ch.shape[:2] == (K, 6) and emb.shape[:3] == (K, 2, 4)
        for k in range(1, K):   # call_state[k] = proprio after step 10k-1
            assert np.array_equal(cs[k, :3], eef[10 * k - 1]) and np.array_equal(cs[k, 6:], grip[10 * k - 1]), rec["key"]
        f = OX.feats(ch)
        arr = {k: np.asarray(v, np.float64) for k, v in f.items()}
        arr.update(extra_chunk(ch, action))
        arr["state"] = cs.astype(np.float64)
        arr["width"] = (cs[:, 6] - cs[:, 7]).astype(np.float64)
        sp = np.concatenate([[0.0], np.linalg.norm(np.diff(eef, axis=0), axis=1)])
        arr["eef_speed"] = np.array([0.0] + [sp[10 * (k - 1):10 * k].mean() for k in range(1, K)])
        arr["eef_dz"] = (cs[:, 2] - cs[0, 2]).astype(np.float64)
        att = EVP.attempts(action, grip, eef)
        arr["ev"] = EVP.call_features(att, action, grip, eef, K)
        arr["s_cmd"] = action[:, 6].astype(np.float32)
        arr["s_width"] = (grip[:, 0] - grip[:, 1]).astype(np.float32)
        arr["s_eef"] = eef.astype(np.float32)
        label = int(not bool(rec["success"]))
        lim = LIMIT_CALLS[rec["bench"]]
        assert K <= lim and (label == 0 or K == lim), (rec["key"], K, lim, label)
        meta = dict(uid=rec["uid"], campaign=int(rec["campaign"]), suite=rec["bench"], task=rec["task"],
                    task_idx=int(rec["task_id"]), seed=int(rec["seed"]), init=int(rec["init"]), label=label,
                    n_calls=K, T=T, max_steps=int(m["max_steps"]), limit_calls=lim, instruction=m["instruction"],
                    gpu=str(rec["gpu"]), source_dir=rec["source_dir"], rerun_of_gpu0=bool(rec["rerun_of_gpu0"]),
                    attempts=att)
        hs = emb[:, 0, :3].reshape(K, -1).astype(np.float16)
        out.parent.mkdir(parents=True, exist_ok=True)
        hout.parent.mkdir(parents=True, exist_ok=True)
        tmp = hout.with_name(hout.name + ".tmp.npy")
        np.save(tmp, hs)
        os.replace(tmp, hout)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, version=np.array(VERSION), meta_json=np.array(json.dumps(meta)),
                 scene_md5=np.array(hashlib.md5(np.round(sa[1:], 8).tobytes()).hexdigest()),
                 scene_fixture_pos=fix, scene_obj0=obj0, **arr)
        os.replace(tmp, out)
        return rec["uid"], None
    except Exception:
        return rec["uid"], traceback.format_exc()[-1500:]


def split_privileged(recs):
    """Per-episode copies of the PRIVILEGED labels (cache/e3/labels/*.jsonl from scripts/e3_labels.py), so that the
    guarded store can serve them one episode at a time (a locked episode's label is never read by a screening run)."""
    lab = {}
    for c in (1, 2):
        for kind in ("labels", "anomalies"):
            p = OUT / "labels" / f"{kind}_c{c}.jsonl"
            if not p.exists():
                continue
            for line in open(p):
                x = json.loads(line)
                lab.setdefault(x["key"], {})["label" if kind == "labels" else "anomalies"] = x
    n = 0
    for r in recs:
        if r["uid"] in lab and "label" in lab[r["uid"]] and "anomalies" in lab[r["uid"]]:
            p = OUT / "priv" / f"c{r['campaign']}" / (stem(r) + ".json")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(lab[r["uid"]]))
            n += 1
    print(f"privileged labels split: {n} of {len(recs)} episodes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    recs = VD.records(1) + VD.records(2)
    for r in recs:
        VD.episode_path(r)
    errs = []
    with Pool(max(1, min(4, a.workers))) as pool:
        for i, (uid, err) in enumerate(pool.imap_unordered(one, recs, chunksize=8)):
            if err:
                errs.append((uid, err))
            if (i + 1) % 500 == 0:
                print(f"  {i + 1}/{len(recs)} ({time.time() - t0:.0f}s)", flush=True)
    idx = [dict(uid=r["uid"], campaign=int(r["campaign"]), stem=stem(r), suite=r["bench"], task=r["task"],
                seed=int(r["seed"]), init=int(r["init"])) for r in recs if fpath(r).exists()]
    info = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), version=VERSION, n=len(idx),
                valid_sets={c: {k: v for k, v in VD.valid_info(c).items() if k != "missing_keys"} for c in (1, 2)},
                errors=len(errs))
    (OUT / "features").mkdir(parents=True, exist_ok=True)
    (OUT / "features/index.json").write_text(json.dumps(dict(info=info, episodes=idx)) + "\n")
    split_privileged(recs)
    for uid, e in errs[:5]:
        print("ERROR", uid, e)
    print(f"features: {len(idx)} episodes, {len(errs)} errors, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
